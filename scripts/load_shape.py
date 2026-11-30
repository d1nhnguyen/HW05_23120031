#!/usr/bin/env python3
"""Đọc hình dạng tải thực tế từ file .jtl và so với lịch thiết kế của test plan.

Dùng:  python3 scripts/load_shape.py <file.jtl> --group "<tên Thread Group>:<delay>:<ramp>:<duration>:<threads>" ...
       [--bucket 10] [--jmeter-log <file.jmeter.log>]

Số thread đang hoạt động được lấy từ chính .jtl, không từ log của JMeter:
  - cột grpThreads: số thread đang hoạt động của Thread Group sinh ra mẫu đó, tại lúc mẫu kết thúc;
  - cột allThreads: tổng số thread đang hoạt động của cả test plan;
  - tên Thread Group là phần đầu của cột threadName (trước " <số nhóm>-<số thread>").

Với mỗi khoảng thời gian (mặc định 10 giây), "đo được" là grpThreads lớn nhất của các mẫu bắt đầu trong khoảng đó,
"thiết kế" là số thread lớn nhất mà lịch cho phép trong cùng khoảng:
  thread thứ i (từ 0) của một nhóm bắt đầu ở  delay + i * ramp / threads  và dừng ở  delay + duration.

Mốc thời gian 0:
  - có --jmeter-log: thời điểm JMeter bắt đầu test, đọc ở dòng "Running the test!" của log. Đây là mốc mà
    Startup delay và ramp-up của test plan tính từ đó.
  - không có: timeStamp nhỏ nhất của .jtl. Mốc này muộn hơn lúc bắt đầu test khoảng 1-3 giây (thread đầu tiên
    phải qua think-time mới có mẫu đầu tiên), nên mọi sự kiện trông như sớm hơn lịch chừng đó.
Khi có --jmeter-log, script cũng in thời điểm thread đầu, thread cuối của từng nhóm khởi động và thời điểm
thread đầu tiên kết thúc, lấy từ các dòng "Thread started" / "Thread finished" của log, để đối chiếu.

Dung sai, khai báo rõ:
  - --tolerance (mặc định 2 thread): số thread đo được chỉ lấy được ở những lúc có mẫu, nên có thể thấp hơn
    lịch một hai thread khi nhóm đang ramp-up.
  - --time-tolerance (mặc định 1 giây): mỗi Thread Group được JMeter khởi động vài trăm ms sau mốc 0, nên giờ
    bắt đầu và giờ dừng thực tế của nhóm trễ hơn lịch chừng đó. Lịch thiết kế vì vậy được xét ở cả hai vị trí:
    đúng lịch và trễ đi --time-tolerance giây.
Một khoảng được đánh dấu LỆCH khi số đo được nằm ngoài khoảng [nhỏ nhất của hai vị trí - tolerance,
lớn nhất của hai vị trí + tolerance].

Mã thoát: 0 nếu mọi khoảng khớp, 1 nếu có khoảng lệch.
"""
import argparse
import collections
import csv
import gzip
import re
import sys
import time


def active(t, delay, ramp, duration, threads):
    """Số thread của một nhóm đang hoạt động tại giây t theo lịch thiết kế."""
    if t < delay or t >= delay + duration or threads <= 0:
        return 0
    if ramp <= 0:
        return threads
    return min(threads, int((t - delay) * threads / ramp) + 1)


LOG_TS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),(\d{3}) ")


def log_ms(line):
    m = LOG_TS.match(line)
    if not m:
        return None
    return int(time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))) * 1000 + int(m.group(2))


def read_log(path):
    """Trả (thời điểm bắt đầu test, {nhóm: (thread đầu khởi động, thread cuối khởi động, thread đầu kết thúc)}) theo epoch ms."""
    start, started, finished = None, {}, {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if start is None and "Running the test!" in line:
                start = log_ms(line)
            elif "JMeterThread: Thread started: " in line:
                g = line.rstrip("\n").split("Thread started: ", 1)[1].rsplit(" ", 1)[0]
                started.setdefault(g, []).append(log_ms(line))
            elif "JMeterThread: Thread finished: " in line:
                g = line.rstrip("\n").split("Thread finished: ", 1)[1].rsplit(" ", 1)[0]
                finished.setdefault(g, []).append(log_ms(line))
    return start, {g: (min(v), max(v), min(finished.get(g, [0])), len(v)) for g, v in started.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jtl")
    ap.add_argument("--group", action="append", required=True, help="tên:delay:ramp:duration:threads")
    ap.add_argument("--bucket", type=int, default=10)
    ap.add_argument("--tolerance", type=int, default=2)
    ap.add_argument("--jmeter-log", default=None)
    ap.add_argument("--time-tolerance", type=float, default=1.0)
    args = ap.parse_args()
    groups = []
    for g in args.group:
        name, delay, ramp, duration, threads = g.rsplit(":", 4)
        groups.append((name, int(delay), int(ramp), int(duration), int(threads)))

    opener = gzip.open if args.jtl.endswith(".gz") else open
    with opener(args.jtl, "rt", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    first_ts = min(int(r["timeStamp"]) for r in rows)
    t0, log_groups = first_ts, {}
    if args.jmeter_log:
        t0, log_groups = read_log(args.jmeter_log)
    end = max(int(r["timeStamp"]) + int(r["elapsed"]) for r in rows)
    total_s = (end - t0) / 1000

    per = collections.defaultdict(lambda: collections.defaultdict(int))   # nhóm -> khoảng -> grpThreads max
    count = collections.defaultdict(lambda: collections.defaultdict(int))  # nhóm -> khoảng -> số mẫu
    all_max = collections.defaultdict(int)
    first, last = {}, {}
    for r in rows:
        g = r["threadName"].rsplit(" ", 1)[0]
        t_end = (int(r["timeStamp"]) + int(r["elapsed"]) - t0) / 1000
        t_start = (int(r["timeStamp"]) - t0) / 1000
        # Xếp mẫu vào khoảng theo lúc mẫu BẮT ĐẦU: một mẫu bắt đầu ngay trước giờ dừng của nhóm vẫn được hoàn tất
        # sau giờ dừng vài trăm ms, và không nên bị tính sang khoảng kế tiếp.
        b = int(t_start // args.bucket)
        per[g][b] = max(per[g][b], int(r["grpThreads"]))
        count[g][b] += 1
        all_max[b] = max(all_max[b], int(r["allThreads"]))
        first[g] = min(first.get(g, 1e18), t_start)
        last[g] = max(last.get(g, 0), t_end)

    names = [g[0] for g in groups]
    print(f"File: {args.jtl}")
    if args.jmeter_log:
        print(f"Tổng số mẫu: {len(rows)}; mẫu cuối kết thúc ở giây {total_s:.1f}. Mốc 0 là lúc JMeter bắt đầu test "
              f"(dòng 'Running the test!' của {args.jmeter_log}); mẫu đầu tiên của .jtl bắt đầu {(first_ts - t0) / 1000:.1f} giây sau mốc này.\n")
        print("Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):")
        print(f"  {'nhóm':<16}{'số thread':>10}{'thread đầu khởi động':>22}{'thread cuối khởi động':>23}{'thread đầu kết thúc':>21}")
        for name, *_ in groups:
            if name in log_groups:
                a, b, c, n = log_groups[name]
                print(f"  {name:<16}{n:>10}{(a - t0) / 1000:>22.1f}{(b - t0) / 1000:>23.1f}{(c - t0) / 1000 if c else float('nan'):>21.1f}")
        print()
    else:
        print(f"Tổng số mẫu: {len(rows)}; thời lượng đo được: {total_s:.1f} giây; mốc 0 là timeStamp nhỏ nhất của file.\n")
    print("Thời điểm của từng Thread Group theo .jtl (giây):")
    print(f"  {'nhóm':<16}{'delay thiết kế':>16}{'mẫu đầu tiên':>14}{'dừng thiết kế':>15}{'mẫu cuối cùng':>15}{'thread thiết kế':>17}{'grpThreads lớn nhất':>21}")
    for name, delay, ramp, duration, threads in groups:
        mx = max(per[name].values()) if per[name] else 0
        print(f"  {name:<16}{delay:>16}{first.get(name, float('nan')):>14.1f}{delay + duration:>15}{last.get(name, float('nan')):>15.1f}{threads:>17}{mx:>21}")
    print()

    nb = int(max(g[1] + g[3] for g in groups) // args.bucket) + 1
    header = f"  {'giây':>9} |" + "".join(f" {n[:14]:>14} |" for n in names) + f" {'tổng thiết kế':>14} | {'tổng đo được':>13} | {'allThreads':>10} | {'mẫu/giây':>8} |"
    print("Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):")
    print(header)
    bad = 0
    for b in range(nb):
        lo, hi = b * args.bucket, (b + 1) * args.bucket
        cells, tot_exp, tot_obs, flag = [], 0, 0, ""
        for name, delay, ramp, duration, threads in groups:
            # lịch thiết kế được lấy mẫu mỗi 0,1 giây trong khoảng, để không bỏ sót thread khởi động giữa hai giây
            exp = max(active(lo + i / 10, delay, ramp, duration, threads) for i in range(args.bucket * 10))
            exp_late = max(active(lo + i / 10 - args.time_tolerance, delay, ramp, duration, threads)
                           for i in range(args.bucket * 10))
            obs = per[name].get(b, 0)
            tot_exp += exp
            tot_obs += obs
            if not (min(exp, exp_late) - args.tolerance <= obs <= max(exp, exp_late) + args.tolerance):
                flag = "  <-- LỆCH"
            cells.append(f" {str(obs) + ' / ' + str(exp):>14} |")
        if flag:
            bad += 1
        n = sum(count[name].get(b, 0) for name in names)
        print(f"  {str(lo) + '-' + str(hi):>9} |" + "".join(cells) + f" {tot_exp:>14} | {tot_obs:>13} | {all_max.get(b, 0):>10} | {n / args.bucket:>8.1f} |{flag}")
    print()
    if bad:
        print(f"KẾT QUẢ: {bad} khoảng LỆCH so với thiết kế (dung sai {args.tolerance} thread và {args.time_tolerance:g} giây)")
        return 1
    print(f"KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng {args.bucket} giây (dung sai {args.tolerance} thread và {args.time_tolerance:g} giây)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
