#!/usr/bin/env python3
"""Tính số liệu của một lượt chạy kịch bản từ file .jtl thô, file ghi tài nguyên và meta.json.

Dùng:  python3 scripts/analyze_run.py <tiền tố kết quả> --window "<tên>:<từ giây>:<tới giây>" [--window ...]
  ví dụ: python3 scripts/analyze_run.py results/23120031_Load_20261201 --window "Giữ tải:120:420"

<tiền tố> là phần chung của các file do scripts/run_scenario.sh sinh ra:
  <tiền tố>.jtl, .jmeter.log, .monitor.csv, .meta.json, .gc.log

Script chỉ ĐỌC file .jtl; không sửa, không lọc, không ghi lại file đó.

Cách tính:
  - Mốc 0 là lúc JMeter bắt đầu test (dòng "Running the test!" của .jmeter.log), cùng mốc với lịch của test plan.
  - Một mẫu thuộc cửa sổ [từ, tới) nếu nó BẮT ĐẦU (cột timeStamp) trong khoảng đó. "Cả lượt" gồm mọi mẫu của file.
  - Throughput = số mẫu của sampler trong cửa sổ / độ dài cửa sổ (request/giây).
  - Trung vị, p90, p95, p99: nearest-rank trên cột elapsed (ms) của mọi mẫu trong cửa sổ, kể cả mẫu lỗi:
    phần tử thứ ceil(p/100 * n) của dãy sắp tăng dần.
  - Tỉ lệ lỗi của một sampler = số mẫu success=false / số mẫu của chính sampler đó.
    (Khi một bước lỗi, phần còn lại của vòng bị bỏ, nên các bước sau có ít mẫu hơn; không dùng mẫu số chung.)
  - Quãng nghỉ thực tế: trên từng thread của luồng chính, khoảng trống giữa lúc một mẫu kết thúc và mẫu kế tiếp
    bắt đầu. Cấu hình là 1000-3000 ms (trung bình 2000). Dài hơn nghĩa là thread của JMeter bị trễ.
  - Tài nguyên: các dòng .monitor.csv có ts_ms trong cùng cửa sổ.

Chỉ dùng thư viện chuẩn.
"""
import argparse
import collections
import csv
import json
import math
import os
import re
import statistics
import sys
import time

STEPS = [
    "01 POST /api/login",
    "02 GET /api/products?search=",
    "03 GET /api/products/{id}",
    "04 POST /api/cart",
    "05 POST /api/checkout",
]
LOCK = "01x POST /api/login (sai mật khẩu)"
NCPU = 8  # số CPU logic của máy chạy test (report/00_hardware.md)
LOG_TS = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d),(\d{3}) ")


def pctl(sorted_vals, p):
    if not sorted_vals:
        return None
    return sorted_vals[max(0, math.ceil(p / 100 * len(sorted_vals)) - 1)]


def test_start_ms(log_path):
    with open(log_path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "Running the test!" in line:
                m = LOG_TS.match(line)
                return int(time.mktime(time.strptime(m.group(1), "%Y-%m-%d %H:%M:%S"))) * 1000 + int(m.group(2))
    raise SystemExit("không thấy dòng 'Running the test!' trong " + log_path)


def f(v, nd=0):
    return "-" if v is None else f"{v:.{nd}f}"


def table(headers, rows):
    print("| " + " | ".join(headers) + " |")
    print("|" + "|".join("---" for _ in headers) + "|")
    for row in rows:
        print("| " + " | ".join(str(c) for c in row) + " |")
    print()


def sampler_stats(rows, seconds):
    by = collections.defaultdict(list)
    for r in rows:
        by[r["label"]].append(r)
    out = {}
    for label in STEPS + [LOCK] + sorted(set(by) - set(STEPS) - {LOCK}):
        rs = by.get(label, [])
        el = sorted(int(r["elapsed"]) for r in rs)
        errs = [r for r in rs if r["success"] != "true"]
        out[label] = {
            "n": len(rs), "rps": len(rs) / seconds if seconds else 0,
            "avg": statistics.mean(el) if el else None, "min": el[0] if el else None,
            "median": pctl(el, 50), "p90": pctl(el, 90), "p95": pctl(el, 95), "p99": pctl(el, 99),
            "max": el[-1] if el else None,
            "errors": len(errs), "err_pct": len(errs) / len(rs) * 100 if rs else 0.0,
            "codes": dict(sorted(collections.Counter(r["responseCode"][:50] for r in rs).items())),
            "error_types": collections.Counter(
                (r["responseCode"][:70], (r["failureMessage"] or r["responseMessage"])[:100]) for r in errs).most_common(8),
        }
    return out


def print_sampler_table(title, stats, seconds):
    print(f"### {title}\n")
    table(["Sampler", "Mẫu", "Request/giây", "TB", "Trung vị", "p90", "p95", "p99", "Max", "Lỗi", "Lỗi (%)", "Mã trả về"],
          [[label, s["n"], f(s["rps"], 1), f(s["avg"], 1), f(s["median"]), f(s["p90"]), f(s["p95"]), f(s["p99"]), f(s["max"]),
            s["errors"], f(s["err_pct"], 2), ", ".join(f"{k}: {v}" for k, v in s["codes"].items()) or "-"]
           for label, s in stats.items()])
    main = [stats[label] for label in STEPS if label in stats]
    n = sum(s["n"] for s in main)
    e = sum(s["errors"] for s in main)
    print(f"Năm bước của workflow cộng lại: {n} mẫu, {n / seconds:.1f} request/giây, {e} lỗi. "
          f"Số vòng bắt đầu (số mẫu login): {stats[STEPS[0]]['n']}, tức {stats[STEPS[0]]['n'] / seconds:.2f} vòng/giây.\n")
    errs = [(label, c, m, k) for label, s in stats.items() for (c, m), k in s["error_types"]]
    if errs:
        print("Loại lỗi:\n")
        for label, c, m, k in errs:
            print(f"- {label}: {k} mẫu, mã `{c}`, thông báo: {m}")
        print()
    else:
        print("Không có mẫu lỗi nào.\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefix")
    ap.add_argument("--window", action="append", default=[], help="tên:từ:tới (giây, tính từ lúc JMeter bắt đầu test)")
    ap.add_argument("--json", default=None)
    ap.add_argument("--series", type=int, default=0, help="in thêm chuỗi thời gian, mỗi dòng dài chừng này giây")
    args = ap.parse_args()
    P = args.prefix

    with open(P + ".jtl", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    t0 = test_start_ms(P + ".jmeter.log")
    meta = json.load(open(P + ".meta.json")) if os.path.exists(P + ".meta.json") else {}
    mon = []
    if os.path.exists(P + ".monitor.csv"):
        with open(P + ".monitor.csv", newline="") as fh:
            mon = list(csv.DictReader(fh))

    first = min(int(r["timeStamp"]) for r in rows)
    last_end = max(int(r["timeStamp"]) + int(r["elapsed"]) for r in rows)
    span = (last_end - t0) / 1000
    print(f"File: {P}.jtl — {len(rows)} mẫu, {os.path.getsize(P + '.jtl')} byte.")
    print(f"Mốc 0 (JMeter bắt đầu test): {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t0 / 1000))}. "
          f"Mẫu đầu tiên bắt đầu ở giây {(first - t0) / 1000:.1f}, mẫu cuối cùng kết thúc ở giây {span:.1f}. Thời gian tính bằng ms.\n")

    result = {"prefix": P, "samples": len(rows), "t0_ms": t0, "span_s": span, "windows": {}}

    whole = sampler_stats(rows, span)
    print_sampler_table(f"Cả lượt chạy (0 – {span:.0f} giây)", whole, span)
    result["whole"] = whole

    windows = []
    for w in args.window:
        name, a, b = w.rsplit(":", 2)
        windows.append((name, float(a), float(b)))

    for name, a, b in windows:
        wr = [r for r in rows if t0 + a * 1000 <= int(r["timeStamp"]) < t0 + b * 1000]
        st = sampler_stats(wr, b - a)
        print_sampler_table(f"{name} (giây {a:g} – {b:g}, dài {b - a:g} giây)", st, b - a)
        result["windows"][name] = st

    # ---- Số thread, quãng nghỉ, kết nối, tài nguyên theo cửa sổ
    if windows:
        print("### Máy sinh tải và kết nối theo cửa sổ\n")
        rows_out = []
        for name, a, b in windows:
            wr = [r for r in rows if t0 + a * 1000 <= int(r["timeStamp"]) < t0 + b * 1000]
            main = [r for r in wr if r["label"] in STEPS]
            per = collections.defaultdict(list)
            for r in main:
                per[r["threadName"]].append((int(r["timeStamp"]), int(r["elapsed"])))
            gaps = []
            for seq in per.values():
                seq.sort()
                gaps += [t2 - (t1 + e1) for (t1, e1), (t2, _) in zip(seq, seq[1:])]
            gaps.sort()
            login = [r for r in wr if r["label"] == STEPS[0]]
            con = [int(r["Connect"]) for r in login]
            post = sorted(int(r["elapsed"]) - int(r["Connect"]) for r in login)
            rows_out.append([name, max((int(r["allThreads"]) for r in wr), default=0), len(per), len(gaps),
                             f(statistics.mean(gaps)) if gaps else "-", f(pctl(gaps, 95)), f(gaps[-1] if gaps else None),
                             f(statistics.mean(con), 2) if con else "-", sum(c >= 900 for c in con),
                             f"{f(pctl(post, 50))} / {f(pctl(post, 95))}"])
        table(["Cửa sổ", "allThreads lớn nhất", "Thread luồng chính có mẫu", "Số quãng nghỉ", "Quãng nghỉ TB",
               "Quãng nghỉ p95", "Quãng nghỉ max", "Connect TB của login", "Login có Connect ≥ 900 ms",
               "Login sau kết nối: trung vị / p95"], rows_out)

    if mon:
        print("### Tài nguyên theo cửa sổ\n")
        cols = [("node_cpu", "CPU node TB / max (% một lõi)"), ("node_main_cpu", "CPU luồng chính node TB / max"),
                ("java_cpu", "CPU java TB / max"), ("sys_busy", "CPU máy bận TB / max (% của 8 lõi)"),
                ("sys_iowait", "iowait TB / max (%)")]
        rows_out = []
        allw = [("Cả lượt", 0.0, span)] + windows
        for name, a, b in allw:
            m = [r for r in mon if t0 + a * 1000 <= int(r["ts_ms"]) < t0 + b * 1000]

            def col(c):
                return [float(r[c]) for r in m if r.get(c) not in (None, "")]

            def am(c, nd=1):
                v = col(c)
                return f"{statistics.mean(v):.{nd}f} / {max(v):.{nd}f}" if v else "-"

            rss = col("node_rss_kb")
            jr = col("java_rss_kb")
            other = [float(r["sys_busy"]) * NCPU - float(r["node_cpu"]) - float(r["java_cpu"])
                     for r in m if r.get("sys_busy") and r.get("node_cpu") and r.get("java_cpu")]
            thr = col("cpu_throttle")
            rows_out.append([name] + [am(c) for c, _ in cols] + [
                f"{rss[0] / 1024:.0f} → {rss[-1] / 1024:.0f} (max {max(rss) / 1024:.0f})" if rss else "-",
                f"{max(jr) / 1024:.0f}" if jr else "-",
                f"{statistics.mean(col('node_write_kb')):.0f}" if col("node_write_kb") else "-",
                f"{statistics.mean(col('node_syscw')):.0f}" if col("node_syscw") else "-",
                f"{min(col('mem_avail_mb')):.0f}" if col("mem_avail_mb") else "-",
                f"{statistics.mean(col('cpu_mhz')):.0f}" if col("cpu_mhz") else "-",
                f"{max(col('cpu_temp_c')):.0f}" if col("cpu_temp_c") else "-",
                f"{sum(thr):.0f}" if thr else "-",
                f"{statistics.mean(other):.0f} / {max(other):.0f}" if other else "-"])
        table(["Cửa sổ"] + [t for _, t in cols] + ["RSS node đầu → cuối (MB)", "RSS java max (MB)", "Ghi đĩa node TB (kB/giây)",
                                                  "Lời gọi ghi node TB (/giây)", "RAM khả dụng min (MB)", "Xung nhịp TB (MHz)",
                                                  "Nhiệt độ max (°C)", "Số lần hạ xung do nhiệt",
                                                  "CPU tiến trình khác TB / max (% một lõi)"], rows_out)

    # ---- Chuỗi thời gian
    if args.series:
        step = args.series
        print(f"### Chuỗi thời gian, mỗi dòng {step} giây (mẫu xếp theo lúc bắt đầu; thời gian tính bằng ms)\n")
        buckets = collections.defaultdict(list)
        for r in rows:
            buckets[int((int(r["timeStamp"]) - t0) // (step * 1000))].append(r)
        out = []
        for b in range(0, max(buckets) + 1):
            w = buckets.get(b, [])

            def el(label):
                return sorted(int(r["elapsed"]) for r in w if r["label"] == label)

            login = [r for r in w if r["label"] == STEPS[0]]
            post = sorted(int(r["elapsed"]) - int(r["Connect"]) for r in login)
            syn = 100 * sum(int(r["Connect"]) >= 900 for r in login) / len(login) if login else 0
            l1, s2, s3, s4, s5 = (el(x) for x in STEPS)
            m = [r for r in mon if t0 + b * step * 1000 <= int(r["ts_ms"]) < t0 + (b + 1) * step * 1000 and r.get("node_main_cpu")]
            mc = [float(r["node_main_cpu"]) for r in m]
            sw = [float(r["node_syscw"]) for r in m if r.get("node_syscw")]
            out.append([f"{b * step}–{(b + 1) * step}", max((int(r["allThreads"]) for r in w), default=0),
                        f(sum(len(x) for x in (l1, s2, s3, s4, s5)) / step, 0), f(len(l1) / step, 1),
                        f"{f(pctl(l1, 50))} / {f(pctl(l1, 95))}", f"{f(pctl(post, 50))} / {f(pctl(post, 95))}", f(syn, 1),
                        f"{f(pctl(s2, 50))} / {f(pctl(s2, 95))} / {f(pctl(s2, 99))}",
                        f"{f(pctl(s4, 50))} / {f(pctl(s4, 95))} / {f(pctl(s4, 99))}",
                        f"{f(pctl(s5, 50))} / {f(pctl(s5, 95))}",
                        sum(r["success"] != "true" for r in w),
                        f"{statistics.mean(mc):.0f} / {max(mc):.0f}" if mc else "-",
                        f(statistics.mean(sw), 0) if sw else "-"])
        table(["Giây", "allThreads max", "Request/giây", "Vòng/giây", "Login: trung vị / p95", "Login sau kết nối: trung vị / p95",
               "Login có Connect ≥ 900 ms (%)", "Search: trung vị / p95 / p99", "Cart: trung vị / p95 / p99",
               "Checkout: trung vị / p95", "Lỗi", "CPU luồng chính node TB / max", "Lời gọi ghi node (/giây)"], out)

    # ---- Đối chiếu đơn hàng
    ok_checkout = sum(1 for r in rows if r["label"] == STEPS[4] and r["success"] == "true")
    print("### Đối chiếu đơn hàng\n")
    db = meta.get("orders_in_db_after")
    print(f"- Mẫu checkout thành công trong .jtl (cả lượt): {ok_checkout}")
    print(f"- Đơn hàng trong DB sau khi chạy (meta.json): {db}")
    print(f"- Chênh lệch: {None if db is None else db - ok_checkout}\n")
    result["ok_checkout"] = ok_checkout
    result["orders_in_db_after"] = db

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fo:
            json.dump(result, fo, ensure_ascii=False, indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
