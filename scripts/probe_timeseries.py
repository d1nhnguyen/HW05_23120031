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
    print("  giây  vòng/s | trung vị (ms): login  connect  search  cart  checkout | p95 checkout | "
          "CPU luồng chính node TB/max | CPU khác | lời gọi ghi/s | iowait %")
    for k in range(0, 180, 15):
        w = [r for r in rows if t0 + k * 1000 <= int(r["timeStamp"]) < t0 + (k + 15) * 1000]
        m = [r for r in mon if t0 + k * 1000 <= int(r["ts_ms"]) < t0 + (k + 15) * 1000
             and r["node_main_cpu"] != "" and r["java_cpu"] != ""]

        def med(prefix, col="elapsed"):
            return pctl([int(r[col]) for r in w if r["label"].startswith(prefix)], 50)

        chk = [int(r["elapsed"]) for r in w if r["label"].startswith("05")]
        mc = [float(r["node_main_cpu"]) for r in m]
        other = [float(r["sys_busy"]) * NCPU - float(r["node_cpu"]) - float(r["java_cpu"]) for r in m]
        print(f"  {k:4d} {sum(r['label'].startswith('01 ') for r in w) / 15:7.1f} | {med('01 '):>20} {med('01 ', 'Connect'):>8} "
              f"{med('02'):>7} {med('04'):>5} {med('05'):>9} | {pctl(chk, 95):>12} | "
              f"{statistics.mean(mc):>15.0f}/{max(mc):<4.0f}       | {statistics.mean(other):>8.0f} | "
              f"{statistics.mean(float(r['node_syscw']) for r in m):>13.0f} | {statistics.mean(float(r['sys_iowait']) for r in m):>7.1f}")

    hold = [r for r in rows if t0 + 60000 <= int(r["timeStamp"]) < t0 + 180000 and r["label"].startswith("01 ")]
    edges = [(0, 10), (10, 900), (900, 1200), (1200, 2900), (2900, 3300), (3300, 5000), (5000, 10 ** 9)]
    names = ["< 10 ms", "10-899 ms", "900-1199 ms", "1200-2899 ms", "2900-3299 ms", "3300-4999 ms", ">= 5000 ms"]
    con = [int(r["Connect"]) for r in hold]
    print("  Phân bố thời gian mở kết nối của login trong giai đoạn giữ (số mẫu):")
    print("    " + "; ".join(f"{n}: {sum(a <= c < b for c in con)}" for n, (a, b) in zip(names, edges)))
    srv = [int(r["elapsed"]) - int(r["Connect"]) for r in hold if r["success"] == "true"]
    print(f"    login, phần còn lại sau khi đã kết nối (elapsed - Connect): trung vị {pctl(srv, 50)} ms, p95 {pctl(srv, 95)} ms")
    reused = [int(r["Connect"]) for r in rows if r["label"][:2] in ("02", "03", "04", "05")]
    print(f"    các bước 02-05: {sum(c > 0 for c in reused)} / {len(reused)} mẫu có Connect > 0 (dùng lại kết nối của login)")
    print()
