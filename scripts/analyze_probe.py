#!/usr/bin/env python3
"""Tính số liệu của các mức dò điểm gãy từ file .jtl và file ghi tài nguyên.

Dùng:  python3 scripts/analyze_probe.py <thư mục mức>... [--ramp 60] [--hold 120] [--detail]

Mỗi thư mục mức chứa: result.jtl (hoặc result.jtl.gz), monitor.csv, meta.json.

Cách tính (áp dụng cho từng mức):
  - Cửa sổ đo: các mẫu có timeStamp trong [t0 + ramp, t0 + ramp + hold), với t0 là timeStamp nhỏ nhất của file.
    Giai đoạn ramp-up bị loại.
  - Throughput của một bước = số mẫu của bước đó trong cửa sổ / hold (request/giây).
  - Trung vị, p95, p99: phương pháp nearest-rank trên cột elapsed (ms) của mọi mẫu trong cửa sổ, kể cả mẫu lỗi.
    Phần tử thứ ceil(p/100 * n) của dãy đã sắp tăng dần.
  - Tỉ lệ lỗi của một bước = số mẫu success=false / số mẫu của chính bước đó.
  - Quãng nghỉ thực tế: trên từng thread của luồng chính, khoảng trống giữa lúc một mẫu kết thúc
    (timeStamp + elapsed) và mẫu kế tiếp bắt đầu. Cấu hình là 1000-3000 ms, trung bình 2000 ms.
    Quãng nghỉ dài hơn cấu hình nghĩa là thread của JMeter bị trễ (máy sinh tải quá tải).
  - Tài nguyên: trung bình và lớn nhất của các dòng monitor.csv có ts_ms trong cùng cửa sổ.

Chỉ dùng thư viện chuẩn.
"""
import argparse
import collections
import csv
import gzip
import json
import math
import os
import statistics
import sys

STEPS = [
    "01 POST /api/login",
    "02 GET /api/products?search=",
    "03 GET /api/products/{id}",
    "04 POST /api/cart",
    "05 POST /api/checkout",
]
LOCK = "01x POST /api/login (sai mật khẩu)"
NCPU = 8  # số CPU logic của máy đã chạy đợt dò (report/00_hardware.md)
SHORT = {STEPS[0]: "01 login", STEPS[1]: "02 search", STEPS[2]: "03 detail", STEPS[3]: "04 cart",
         STEPS[4]: "05 checkout", LOCK: "01x login sai"}


def pctl(sorted_vals, p):
    if not sorted_vals:
        return None
    return sorted_vals[max(0, math.ceil(p / 100 * len(sorted_vals)) - 1)]


def open_jtl(d):
    p = os.path.join(d, "result.jtl")
    if os.path.exists(p):
        return open(p, encoding="utf-8", newline="")
    return gzip.open(p + ".gz", "rt", encoding="utf-8", newline="")


def analyze(d, ramp, hold):
    with open_jtl(d) as f:
        rows = list(csv.DictReader(f))
    meta = {}
    mp = os.path.join(d, "meta.json")
    if os.path.exists(mp):
        with open(mp) as f:
            meta = json.load(f)
    t0 = min(int(r["timeStamp"]) for r in rows)
    lo, hi = t0 + ramp * 1000, t0 + (ramp + hold) * 1000
    win = [r for r in rows if lo <= int(r["timeStamp"]) < hi]

    res = {"dir": d, "meta": meta, "t0": t0, "total_samples": len(rows), "window_samples": len(win), "steps": {}}
    by = collections.defaultdict(list)
    for r in win:
        by[r["label"]].append(r)
    for label in STEPS + [LOCK]:
        rs = by.get(label, [])
        el = sorted(int(r["elapsed"]) for r in rs)
        errs = [r for r in rs if r["success"] != "true"]
        types = collections.Counter(
            (r["responseCode"][:60], (r["failureMessage"] or r["responseMessage"])[:90]) for r in errs)
        codes = collections.Counter(r["responseCode"][:40] for r in rs)
        res["steps"][label] = {
            "n": len(rs), "rps": len(rs) / hold,
            "median": pctl(el, 50), "p95": pctl(el, 95), "p99": pctl(el, 99), "max": el[-1] if el else None,
            "errors": len(errs), "err_pct": (len(errs) / len(rs) * 100) if rs else 0.0,
            "error_types": [[c, m, n] for (c, m), n in types.most_common(6)],
            "codes": dict(codes),
            "connect_avg": statistics.mean(int(r["Connect"]) for r in rs) if rs else None,
        }
    main = [r for r in win if r["label"] in STEPS]
    res["main_rps"] = len(main) / hold
    res["iter_per_s"] = res["steps"][STEPS[0]]["n"] / hold
    res["orders_per_s"] = sum(r["success"] == "true" for r in by.get(STEPS[4], [])) / hold
    res["active_threads_max"] = max((int(r["allThreads"]) for r in win), default=0)

    # Quãng nghỉ thực tế giữa các mẫu trên từng thread của luồng chính
    per_thread = collections.defaultdict(list)
    for r in main:
        per_thread[r["threadName"]].append((int(r["timeStamp"]), int(r["elapsed"])))
    gaps = []
    for seq in per_thread.values():
        seq.sort()
        for (t1, e1), (t2, _) in zip(seq, seq[1:]):
            gaps.append(t2 - (t1 + e1))
    gaps.sort()
    res["gap"] = {"n": len(gaps), "mean": statistics.mean(gaps) if gaps else None,
                  "median": pctl(gaps, 50), "p95": pctl(gaps, 95), "p99": pctl(gaps, 99),
                  "max": gaps[-1] if gaps else None}
    res["main_threads_seen"] = len(per_thread)

    # Tài nguyên trong cùng cửa sổ
    mon = []
    mpath = os.path.join(d, "monitor.csv")
    if os.path.exists(mpath):
        with open(mpath, newline="") as f:
            mon = [r for r in csv.DictReader(f) if lo <= int(r["ts_ms"]) < hi]

    def col(name):
        return [float(r[name]) for r in mon if r.get(name) not in (None, "")]

    def stat(name):
        v = col(name)
        return {"avg": statistics.mean(v), "max": max(v), "min": min(v)} if v else None

    r = {k: stat(k) for k in ("node_cpu", "node_main_cpu", "node_rss_kb", "node_write_kb", "node_syscw", "java_cpu",
                              "java_rss_kb", "java_threads", "sys_busy", "sys_iowait", "mem_avail_mb", "cpu_mhz",
                              "cpu_temp_c")}
    # CPU của các tiến trình khác trên máy (không phải node, không phải java), % của một lõi.
    # Dùng để nhận ra mức bị nhiễu: sys_busy tính trên tất cả các lõi nên nhân với số lõi.
    other = [float(x["sys_busy"]) * NCPU - float(x["node_cpu"]) - float(x["java_cpu"])
             for x in mon if x.get("sys_busy") and x.get("node_cpu") and x.get("java_cpu")]
    r["other_cpu"] = {"avg": statistics.mean(other), "max": max(other), "min": min(other)} if other else None
    rss = col("node_rss_kb")
    r["node_rss_first_kb"] = rss[0] if rss else None
    r["node_rss_last_kb"] = rss[-1] if rss else None
    r["monitor_rows"] = len(mon)
    r["node_alive_rows"] = len(col("node_cpu"))
    res["res"] = r
    return res


def f(v, nd=0):
    if v is None:
        return "-"
    return f"{v:.{nd}f}"


def table(headers, rows):
    print("| " + " | ".join(headers) + " |")
    print("|" + "|".join("---" for _ in headers) + "|")
    for row in rows:
        print("| " + " | ".join(str(c) for c in row) + " |")
    print()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--ramp", type=int, default=60)
    ap.add_argument("--hold", type=int, default=120)
    ap.add_argument("--detail", action="store_true", help="in bảng theo từng bước cho từng mức")
    ap.add_argument("--json", default=None, help="ghi toàn bộ số liệu ra file JSON")
    args = ap.parse_args()
    results = [analyze(d.rstrip("/"), args.ramp, args.hold) for d in args.dirs]

    def name(r):
        return r["meta"].get("label") or os.path.basename(r["dir"])

    print(f"Cửa sổ đo: {args.hold} giây sau {args.ramp} giây ramp-up. Thời gian tính bằng ms.\n")
    print("### Tổng quan theo mức\n")
    table(["Mức", "VU", "Request/giây (5 bước)", "Vòng/giây", "Request/giây mỗi VU", "Lỗi cao nhất của một bước (%)",
           "p95 lớn nhất (ms)", "Bước có p95 lớn nhất"],
          [[name(r), r["meta"].get("vu", "-"), f(r["main_rps"], 1), f(r["iter_per_s"], 2),
            f(r["main_rps"] / r["meta"]["vu"], 3) if r["meta"].get("vu") else "-",
            f(max(s["err_pct"] for l, s in r["steps"].items() if l in STEPS), 2),
            f(max(s["p95"] or 0 for l, s in r["steps"].items() if l in STEPS)),
            SHORT[max(STEPS, key=lambda l: r["steps"][l]["p95"] or 0)]] for r in results])

    for metric, title in (("median", "Trung vị"), ("p95", "p95"), ("p99", "p99")):
        print(f"### {title} theo bước (ms)\n")
        table(["Mức"] + [SHORT[l] for l in STEPS + [LOCK]],
              [[name(r)] + [f(r["steps"][l][metric]) for l in STEPS + [LOCK]] for r in results])

    print("### Throughput theo bước (request/giây)\n")
    table(["Mức"] + [SHORT[l] for l in STEPS + [LOCK]],
          [[name(r)] + [f(r["steps"][l]["rps"], 1) for l in STEPS + [LOCK]] for r in results])

    print("### Tỉ lệ lỗi theo bước: số lỗi / số mẫu của bước (%)\n")
    table(["Mức"] + [SHORT[l] for l in STEPS + [LOCK]],
          [[name(r)] + [f"{r['steps'][l]['errors']}/{r['steps'][l]['n']} ({f(r['steps'][l]['err_pct'], 2)})"
                        for l in STEPS + [LOCK]] for r in results])

    print("### Loại lỗi\n")
    any_err = False
    for r in results:
        for l in STEPS + [LOCK]:
            for code, msg, n in r["steps"][l]["error_types"]:
                any_err = True
                print(f"- {name(r)} | {SHORT[l]} | {n} mẫu | mã `{code}` | {msg}")
    if not any_err:
        print("Không có mẫu lỗi nào trong cửa sổ đo của các mức này.")
    print()

    print("### Tài nguyên của backend (node)\n")
    table(["Mức", "CPU tiến trình TB / max (%)", "CPU luồng chính TB / max (%)", "RSS đầu → cuối cửa sổ (MB)",
           "RSS max (MB)", "Ghi đĩa TB (kB/giây)", "Lời gọi ghi TB (/giây)"],
          [[name(r),
            f"{f(r['res']['node_cpu']['avg'], 1)} / {f(r['res']['node_cpu']['max'], 1)}" if r["res"]["node_cpu"] else "-",
            f"{f(r['res']['node_main_cpu']['avg'], 1)} / {f(r['res']['node_main_cpu']['max'], 1)}" if r["res"]["node_main_cpu"] else "-",
            f"{f((r['res']['node_rss_first_kb'] or 0) / 1024, 0)} → {f((r['res']['node_rss_last_kb'] or 0) / 1024, 0)}",
            f(r["res"]["node_rss_kb"]["max"] / 1024, 0) if r["res"]["node_rss_kb"] else "-",
            f(r["res"]["node_write_kb"]["avg"], 0) if r["res"]["node_write_kb"] else "-",
            f(r["res"]["node_syscw"]["avg"], 0) if r["res"]["node_syscw"] else "-"] for r in results])

    print("### Tài nguyên của JMeter (java) và toàn máy\n")
    table(["Mức", "CPU java TB / max (%)", "RSS java max (MB)", "Luồng java max", "CPU máy bận TB / max (% của 8 lõi)",
           "iowait TB / max (%)", "RAM khả dụng min (MB)", "Xung nhịp TB (MHz)", "Nhiệt độ max (°C)",
           "CPU tiến trình khác TB / max (% một lõi)", "Hàng chờ accept tràn (lần)"],
          [[name(r),
            f"{f(r['res']['java_cpu']['avg'], 1)} / {f(r['res']['java_cpu']['max'], 1)}" if r["res"]["java_cpu"] else "-",
            f(r["res"]["java_rss_kb"]["max"] / 1024, 0) if r["res"]["java_rss_kb"] else "-",
            f(r["res"]["java_threads"]["max"]) if r["res"]["java_threads"] else "-",
            f"{f(r['res']['sys_busy']['avg'], 1)} / {f(r['res']['sys_busy']['max'], 1)}" if r["res"]["sys_busy"] else "-",
            f"{f(r['res']['sys_iowait']['avg'], 1)} / {f(r['res']['sys_iowait']['max'], 1)}" if r["res"]["sys_iowait"] else "-",
            f(r["res"]["mem_avail_mb"]["min"]) if r["res"]["mem_avail_mb"] else "-",
            f(r["res"]["cpu_mhz"]["avg"]) if r["res"]["cpu_mhz"] else "-",
            f(r["res"]["cpu_temp_c"]["max"]) if r["res"]["cpu_temp_c"] else "-",
            f"{f(r['res']['other_cpu']['avg'])} / {f(r['res']['other_cpu']['max'])}" if r["res"]["other_cpu"] else "-",
            r["meta"].get("listen_overflows", "chưa ghi")] for r in results])

    print("### Sức khỏe của máy sinh tải: quãng nghỉ thực tế giữa các mẫu (cấu hình 1000-3000 ms, trung bình 2000)\n")
    table(["Mức", "Số thread thấy trong cửa sổ", "Số quãng nghỉ", "Trung bình", "Trung vị", "p95", "p99", "Max",
           "Connect TB bước 01 (ms)"],
          [[name(r), r["main_threads_seen"], r["gap"]["n"], f(r["gap"]["mean"]), f(r["gap"]["median"]),
            f(r["gap"]["p95"]), f(r["gap"]["p99"]), f(r["gap"]["max"]),
            f(r["steps"][STEPS[0]]["connect_avg"], 1)] for r in results])

    if args.detail:
        for r in results:
            print(f"### Chi tiết mức {name(r)}\n")
            table(["Bước", "Mẫu", "Request/giây", "Trung vị", "p95", "p99", "Max", "Lỗi", "Lỗi (%)", "Mã trả về"],
                  [[SHORT[l], s["n"], f(s["rps"], 1), f(s["median"]), f(s["p95"]), f(s["p99"]), f(s["max"]),
                    s["errors"], f(s["err_pct"], 2), s["codes"]] for l, s in r["steps"].items()])

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fo:
            json.dump(results, fo, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
