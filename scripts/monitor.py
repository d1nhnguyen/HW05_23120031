#!/usr/bin/env python3
"""Ghi tài nguyên của backend (node) và JMeter (java) mỗi giây vào một file CSV.

Dùng:  python3 scripts/monitor.py --node-pid <PID> --out <file.csv> [--min-avail-mb 1000] [--flag <file>]

Đọc trực tiếp từ /proc (chỉ chạy trên Linux), chỉ dùng thư viện chuẩn.
Tiến trình java của JMeter được tìm theo dòng lệnh có "ApacheJMeter.jar", nên script có thể bật trước JMeter.
Dừng bằng SIGTERM hoặc SIGINT.

Cột trong CSV:
  ts_ms              thời điểm lấy mẫu (epoch ms, cùng hệ với cột timeStamp của .jtl)
  node_cpu           CPU của cả tiến trình node, % của một lõi (có thể vượt 100 vì có luồng phụ)
  node_main_cpu      CPU của riêng luồng chính (vòng lặp sự kiện) của node, % của một lõi; trần là 100
  node_rss_kb        bộ nhớ thường trú của node
  node_write_kb      số kB node đã ghi xuống thiết bị lưu trữ trong khoảng lấy mẫu (write_bytes của /proc/<pid>/io)
  node_syscw         số lời gọi hệ thống ghi của node trong khoảng lấy mẫu
  java_cpu           CPU của tiến trình java (JMeter), % của một lõi
  java_rss_kb        bộ nhớ thường trú của java
  java_threads       số luồng của java
  sys_busy           CPU toàn máy đang bận (không tính idle và iowait), % của tất cả các lõi
  sys_iowait         CPU toàn máy đang chờ I/O, % của tất cả các lõi
  mem_avail_mb       MemAvailable của /proc/meminfo
  cpu_mhz            xung nhịp trung bình của các lõi lúc lấy mẫu
  cpu_temp_c         nhiệt độ gói CPU (x86_pkg_temp), để nhận biết hạ xung do nóng
  cpu_throttle       số lần gói CPU bị hạ xung do nhiệt trong khoảng lấy mẫu (package_throttle_count của cpu0)

Giới hạn an toàn: nếu mem_avail_mb xuống dưới --min-avail-mb, script ghi file --flag
và gửi SIGTERM cho tiến trình java để dừng lượt chạy trước khi hệ điều hành phải kết thúc tiến trình.
"""
import argparse
import glob
import os
import signal
import sys
import time

TICK = os.sysconf("SC_CLK_TCK")
NCPU = os.cpu_count()
running = True


def stop(*_):
    global running
    running = False


def proc_ticks(path):
    """utime + stime (tick) từ một file stat của /proc."""
    with open(path) as f:
        data = f.read()
    fields = data[data.rindex(")") + 2:].split()
    return int(fields[11]) + int(fields[12])


def proc_status(pid):
    rss, threads = 0, 0
    with open(f"/proc/{pid}/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                rss = int(line.split()[1])
            elif line.startswith("Threads:"):
                threads = int(line.split()[1])
    return rss, threads


def proc_io(pid):
    wb, sc = 0, 0
    with open(f"/proc/{pid}/io") as f:
        for line in f:
            if line.startswith("write_bytes:"):
                wb = int(line.split()[1])
            elif line.startswith("syscw:"):
                sc = int(line.split()[1])
    return wb, sc


def sys_cpu():
    with open("/proc/stat") as f:
        v = [int(x) for x in f.readline().split()[1:9]]
    # user nice system idle iowait irq softirq steal
    return sum(v), v[3], v[4]


def mem_avail_mb():
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    return -1


def cpu_mhz():
    vals = []
    with open("/proc/cpuinfo") as f:
        for line in f:
            if line.startswith("cpu MHz"):
                vals.append(float(line.split(":")[1]))
    return sum(vals) / len(vals) if vals else 0.0


def find_temp_file():
    for zone in glob.glob("/sys/class/thermal/thermal_zone*"):
        try:
            with open(os.path.join(zone, "type")) as f:
                if f.read().strip() == "x86_pkg_temp":
                    return os.path.join(zone, "temp")
        except OSError:
            pass
    return None


THROTTLE_FILE = "/sys/devices/system/cpu/cpu0/thermal_throttle/package_throttle_count"


def throttle_count():
    try:
        with open(THROTTLE_FILE) as f:
            return int(f.read())
    except (OSError, ValueError):
        return None


def find_java():
    for d in glob.glob("/proc/[0-9]*"):
        try:
            with open(os.path.join(d, "cmdline"), "rb") as f:
                cmd = f.read()
        except OSError:
            continue
        if b"ApacheJMeter.jar" in cmd and cmd.split(b"\0")[0].endswith(b"java"):
            return int(os.path.basename(d))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--node-pid", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--interval", type=float, default=1.0)
    ap.add_argument("--min-avail-mb", type=int, default=1000)
    ap.add_argument("--flag", default=None, help="file được tạo khi chạm giới hạn an toàn")
    args = ap.parse_args()
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)

    temp_file = find_temp_file()
    node, java = args.node_pid, None
    prev = None
    with open(args.out, "w") as out:
        out.write("ts_ms,node_cpu,node_main_cpu,node_rss_kb,node_write_kb,node_syscw,java_cpu,java_rss_kb,"
                  "java_threads,sys_busy,sys_iowait,mem_avail_mb,cpu_mhz,cpu_temp_c,cpu_throttle\n")
        next_t = time.time()
        while running:
            now = time.time()
            cur = {"t": now}
            try:
                cur["node"] = proc_ticks(f"/proc/{node}/stat")
                cur["node_main"] = proc_ticks(f"/proc/{node}/task/{node}/stat")
                cur["node_rss"], _ = proc_status(node)
                cur["node_wb"], cur["node_sc"] = proc_io(node)
            except OSError:
                cur["node"] = None  # tiến trình node không còn
            if java is None:
                java = find_java()
            if java is not None:
                try:
                    cur["java"] = proc_ticks(f"/proc/{java}/stat")
                    cur["java_rss"], cur["java_thr"] = proc_status(java)
                except OSError:
                    java = None
            cur["sys"] = sys_cpu()
            cur["thr"] = throttle_count()
            avail = mem_avail_mb()
            temp = ""
            if temp_file:
                try:
                    with open(temp_file) as f:
                        temp = f"{int(f.read()) / 1000:.0f}"
                except OSError:
                    pass

            if prev is not None:
                dt = cur["t"] - prev["t"]

                def pct(key):
                    if cur.get(key) is None or prev.get(key) is None:
                        return ""
                    return f"{(cur[key] - prev[key]) / TICK / dt * 100:.1f}"

                def delta(key, scale=1):
                    if cur.get(key) is None or prev.get(key) is None:
                        return ""
                    return f"{(cur[key] - prev[key]) / scale:.0f}"

                total = cur["sys"][0] - prev["sys"][0]
                idle = cur["sys"][1] - prev["sys"][1]
                iow = cur["sys"][2] - prev["sys"][2]
                busy = f"{(total - idle - iow) / total * 100:.1f}" if total else ""
                iowait = f"{iow / total * 100:.1f}" if total else ""
                node_alive = cur.get("node") is not None
                out.write(",".join([
                    str(int(now * 1000)),
                    pct("node") if node_alive else "",
                    pct("node_main") if node_alive else "",
                    str(cur.get("node_rss", "")) if node_alive else "",
                    delta("node_wb", 1024) if node_alive else "",
                    delta("node_sc") if node_alive else "",
                    pct("java"),
                    str(cur.get("java_rss", "")),
                    str(cur.get("java_thr", "")),
                    busy, iowait, str(avail), f"{cpu_mhz():.0f}", temp, delta("thr"),
                ]) + "\n")
                out.flush()
            prev = cur

            if 0 <= avail < args.min_avail_mb:
                msg = f"mem_avail_mb={avail} < {args.min_avail_mb}: dừng JMeter (java pid {java})"
                print("monitor.py: " + msg, file=sys.stderr)
                if args.flag:
                    with open(args.flag, "w") as f:
                        f.write(msg + "\n")
                if java is not None:
                    try:
                        os.kill(java, signal.SIGTERM)
                    except OSError:
                        pass
                break

            next_t += args.interval
            time.sleep(max(0.0, next_t - time.time()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
