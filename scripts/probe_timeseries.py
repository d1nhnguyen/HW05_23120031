#!/usr/bin/env python3
"""In chuỗi thời gian (mỗi 15 giây) của một mức dò, ghép .jtl với file ghi tài nguyên,
và phân bố thời gian mở kết nối (cột Connect) của bước login.

Dùng:  python3 scripts/probe_timeseries.py <thư mục mức>...

Trục thời gian tính từ timeStamp nhỏ nhất của .jtl. Ramp-up là 0-60 giây, giai đoạn giữ là 60-180 giây.
Trung vị và p95 tính bằng nearest-rank trên các mẫu bắt đầu trong từng khoảng 15 giây.
"CPU khác" = CPU toàn máy (sys_busy x 8 lõi) trừ CPU của node và java, tính bằng % của một lõi.
"""
import csv
import gzip
import math
import os
import statistics
import sys

NCPU = 8


def pctl(v, q):
    v = sorted(v)
    return v[max(0, math.ceil(q / 100 * len(v)) - 1)] if v else "-"


def load(d):
    p = os.path.join(d, "result.jtl")
    f = open(p, encoding="utf-8", newline="") if os.path.exists(p) else gzip.open(p + ".gz", "rt", encoding="utf-8", newline="")
    with f:
        rows = list(csv.DictReader(f))
    with open(os.path.join(d, "monitor.csv"), newline="") as f:
        mon = list(csv.DictReader(f))
    return rows, mon


for d in sys.argv[1:]:
    d = d.rstrip("/")
    rows, mon = load(d)
    t0 = min(int(r["timeStamp"]) for r in rows)
    print(f"===== {os.path.basename(d)}")
    print("  Thời gian tính bằng ms. 'sau kết nối' = elapsed - Connect. 'SYN lại' = % mẫu login có Connect >= 900 ms.")
    print("  giây  vòng/s | login: trung vị  sau kết nối TV/p95  SYN lại % | login sai sau kết nối TV | "
          "search TV/p95/p99 | detail p95 | cart TV/p95/p99 | checkout TV/p95 | "
          "CPU luồng chính TB/max | CPU khác | lời gọi ghi/s | iowait %")
    for k in range(0, 180, 15):
        w = [r for r in rows if t0 + k * 1000 <= int(r["timeStamp"]) < t0 + (k + 15) * 1000]
        m = [r for r in mon if t0 + k * 1000 <= int(r["ts_ms"]) < t0 + (k + 15) * 1000
             and r["node_main_cpu"] != "" and r["java_cpu"] != ""]

        def el(prefix):
            return [int(r["elapsed"]) for r in w if r["label"].startswith(prefix)]

        login = [r for r in w if r["label"].startswith("01 ")]
        post = [int(r["elapsed"]) - int(r["Connect"]) for r in login]
        xpost = [int(r["elapsed"]) - int(r["Connect"]) for r in w if r["label"].startswith("01x")]
        syn = 100 * sum(int(r["Connect"]) >= 900 for r in login) / len(login) if login else 0
        s2, s3, s4, s5 = el("02"), el("03"), el("04"), el("05")
        mc = [float(r["node_main_cpu"]) for r in m]
        other = [float(r["sys_busy"]) * NCPU - float(r["node_cpu"]) - float(r["java_cpu"]) for r in m]
        print(f"  {k:4d} {len(login) / 15:7.1f} | {pctl(el('01 '), 50):>15} {str(pctl(post, 50)) + '/' + str(pctl(post, 95)):>19} {syn:>10.1f} | "
              f"{pctl(xpost, 50):>24} | {str(pctl(s2, 50)) + '/' + str(pctl(s2, 95)) + '/' + str(pctl(s2, 99)):>17} | {pctl(s3, 95):>10} | "
              f"{str(pctl(s4, 50)) + '/' + str(pctl(s4, 95)) + '/' + str(pctl(s4, 99)):>15} | {str(pctl(s5, 50)) + '/' + str(pctl(s5, 95)):>15} | "
              f"{statistics.mean(mc):>17.0f}/{max(mc):<4.0f} | {statistics.mean(other):>8.0f} | "
              f"{statistics.mean(float(r['node_syscw']) for r in m):>13.0f} | {statistics.mean(float(r['sys_iowait']) for r in m):>7.1f}")

    hold = [r for r in rows if t0 + 60000 <= int(r["timeStamp"]) < t0 + 180000 and r["label"].startswith("01 ")]
    edges = [(0, 10), (10, 900), (900, 1200), (1200, 2900), (2900, 3300), (3300, 5000), (5000, 10 ** 9)]
    names = ["< 10 ms", "10-899 ms", "900-1199 ms", "1200-2899 ms", "2900-3299 ms", "3300-4999 ms", ">= 5000 ms"]
    con = [int(r["Connect"]) for r in hold]
    print("  Phân bố thời gian mở kết nối của login trong giai đoạn giữ (số mẫu):")
    print("    " + "; ".join(f"{n}: {sum(a <= c < b for c in con)}" for n, (a, b) in zip(names, edges)))
    srv = [int(r["elapsed"]) - int(r["Connect"]) for r in hold if r["success"] == "true"]
    print(f"    login, phần còn lại sau khi đã kết nối (elapsed - Connect): trung vị {pctl(srv, 50)} ms, p95 {pctl(srv, 95)} ms")
    tot_el, tot_con = sum(int(r["elapsed"]) for r in hold), sum(con)
    fast = [int(r["elapsed"]) - int(r["Connect"]) for r in hold if int(r["Connect"]) < 10]
    print(f"    login trong giai đoạn giữ: tổng elapsed {tot_el / 1000:.0f} giây, trong đó Connect {tot_con / 1000:.0f} giây "
          f"({100 * tot_con / tot_el:.0f}%); mẫu có Connect >= 900 ms: {sum(c >= 900 for c in con)} / {len(con)} "
          f"({100 * sum(c >= 900 for c in con) / len(con):.1f}%)")
    print(f"    trong {len(fast)} mẫu login mở kết nối dưới 10 ms: sau kết nối trung vị {pctl(fast, 50)} ms, p95 {pctl(fast, 95)} ms; "
          f"{sum(x >= 1000 for x in fast)} mẫu mất từ 1 giây trở lên")
    reused = [int(r["Connect"]) for r in rows if r["label"][:2] in ("02", "03", "04", "05")]
    print(f"    các bước 02-05: {sum(c > 0 for c in reused)} / {len(reused)} mẫu có Connect > 0 (dùng lại kết nối của login)")
    print()
