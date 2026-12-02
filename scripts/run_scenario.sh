#!/usr/bin/env bash
# Chạy một test plan JMeter ở chế độ dòng lệnh, kèm ghi tài nguyên và thông tin lượt chạy.
#
# Dùng:  scripts/run_scenario.sh <tên plan, không có .jmx> <tiền tố file kết quả> [tham số -J...]
#   ví dụ (chính thức):  REPORT_DIR=reports/23120031_Load_20261201 \
#                        scripts/run_scenario.sh 23120031_Load_20261201 results/23120031_Load_20261201
#   ví dụ (thu nhỏ):     scripts/run_scenario.sh 23120031_Load_20261201 evidence/hinh_dang_tai/Load_thu_nho -Jvu=50
#
# Sinh ra: <tiền tố>.jtl, .jmeter.log, .console.log, .gc.log, .monitor.csv, .backend.log, .meta.json
# Output của JMeter (các dòng summary mỗi 30 giây) hiện trực tiếp trên terminal trong lúc chạy và được lưu vào .console.log.
# Biến môi trường:
#   N           số tài khoản seed (mặc định 3500)
#   HEAPSZ      heap của JMeter (mặc định 2g)
#   REPORT_DIR  nếu đặt, sinh HTML report vào thư mục này
#   MIN_AVAIL   RAM khả dụng tối thiểu (MB) để được chạy (mặc định 3000)
#   FORCE=1     cho phép ghi đè kết quả đã có
#   ALLOW_BATTERY=1  cho phép chạy khi máy không cắm sạc (mặc định: dừng)
#   SUT_DIR     thư mục SUT cần test (mặc định: ../../eshop-sut-main tính từ gốc repo, tức backend gốc).
#               Dùng cho thí nghiệm WAL: SUT_DIR=$HOME/study/Homeworks/eshop-sut-wal
#               Đường dẫn SUT và chế độ ghi của SQLite (journal_mode, synchronous) được ghi vào meta.json.
#
# Vì sao phải cắm sạc: khi dùng pin, hệ điều hành chuyển sang ưu tiên tiết kiệm điện
# (energy_performance_preference = balance_power) và CPU chạy ở xung nhịp thấp hơn nhiều.
# Hai lượt chạy ngày 01/12/2026 (Spike vượt ngưỡng và Soak) đã vô tình chạy bằng pin và cho kết quả
# không so được với các lượt cắm sạc; xem report/12 và report/13.
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
[ $# -ge 2 ] || { echo "dùng: scripts/run_scenario.sh <tên plan> <tiền tố kết quả> [-J...]" >&2; exit 2; }
PLAN="$1"; OUT="$2"; shift 2
N="${N:-3500}"; HEAPSZ="${HEAPSZ:-2g}"; MIN_AVAIL="${MIN_AVAIL:-3000}"
STATE_DIR="${SUT_STATE_DIR:-${TMPDIR:-/tmp}/eshop-sut-hw05-$(id -u)}"
# sut.sh đọc cùng biến SUT_DIR này; export để mọi lệnh con dùng đúng một SUT
export SUT_DIR="${SUT_DIR:-$ROOT/../../eshop-sut-main}"
[ -d "$SUT_DIR/backend" ] || { echo "không thấy SUT ở $SUT_DIR" >&2; exit 2; }
SUT_DIR="$(cd "$SUT_DIR" && pwd -P)"
JMX="test-plans/$PLAN.jmx"
[ -f "$JMX" ] || { echo "không thấy $JMX" >&2; exit 2; }

# Kiểm tra nguồn điện TRƯỚC mọi việc khác: không reset, không seed, không tạo file nào nếu máy đang dùng pin.
AC_ONLINE_FILE="${AC_ONLINE_FILE:-/sys/class/power_supply/AC/online}"
EPP_FILE=/sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference
AC_NOW="$(cat "$AC_ONLINE_FILE" 2>/dev/null || echo '?')"
EPP_NOW="$(cat "$EPP_FILE" 2>/dev/null || echo '?')"
if [ "$AC_NOW" != 1 ]; then
  if [ "${ALLOW_BATTERY:-0}" != 1 ]; then
    echo "DỪNG: máy không cắm sạc (ac_online = $AC_NOW, đọc từ $AC_ONLINE_FILE; epp = $EPP_NOW)." >&2
    echo "      Kết quả chạy bằng pin không so được với các lượt cắm sạc. Cắm sạc rồi chạy lại," >&2
    echo "      hoặc đặt ALLOW_BATTERY=1 nếu cố ý chạy bằng pin (khi đó hãy đặt hậu tố _pin cho tên kết quả)." >&2
    exit 3
  fi
  echo "CẢNH BÁO: chạy khi không cắm sạc theo ALLOW_BATTERY=1 (ac_online = $AC_NOW, epp = $EPP_NOW)."
fi
echo "nguồn điện: ac_online = $AC_NOW, epp = $EPP_NOW"
echo "SUT: $SUT_DIR"
if [ -e "$OUT.jtl" ] && [ "${FORCE:-0}" != 1 ]; then
  echo "DỪNG: $OUT.jtl đã tồn tại. Đặt FORCE=1 nếu thật sự muốn ghi đè." >&2; exit 3
fi
if [ -n "${REPORT_DIR:-}" ] && [ -e "$REPORT_DIR" ] && [ "${FORCE:-0}" != 1 ]; then
  echo "DỪNG: $REPORT_DIR đã tồn tại. Đặt FORCE=1 nếu thật sự muốn ghi đè." >&2; exit 3
fi
A=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo)
if [ "$A" -lt "$MIN_AVAIL" ]; then echo "DỪNG: RAM khả dụng $A MB < $MIN_AVAIL MB" >&2; exit 3; fi
mkdir -p "$(dirname "$OUT")"
for ext in jtl jmeter.log console.log gc.log monitor.csv backend.log meta.json SAFETY_STOP; do : > /dev/null; [ -e "$OUT.$ext" ] && mv -f "$OUT.$ext" "$OUT.$ext.cu"; done
if [ -n "${REPORT_DIR:-}" ] && [ -e "$REPORT_DIR" ]; then mv "$REPORT_DIR" "$REPORT_DIR.cu.$(date +%s)"; fi

tcp_counter() {
  awk -v want="$1" '/^TcpExt:/ { if (!n) { for (i = 1; i <= NF; i++) h[i] = $i; n = 1 } else { for (i = 1; i <= NF; i++) if (h[i] == want) print $i } }' /proc/net/netstat
}
rd() { cat "$1" 2>/dev/null || echo "?"; }

echo "=================== $PLAN → $OUT ($(date -Iseconds)) ==================="
scripts/sut.sh reset || exit 1
python3 scripts/seed.py "$N" | tail -1 || exit 1
NODE_PID="$(cat "$STATE_DIR/backend.pid")"
# Chế độ ghi của SQLite, đọc sau khi backend đã khởi động và seed xong (xem scripts/sut_pragma.js)
PRAGMA_JSON="$(node scripts/sut_pragma.js "$SUT_DIR" "$STATE_DIR/backend.log" 2>/dev/null || echo null)"
echo "SQLite: $PRAGMA_JSON"

python3 scripts/monitor.py --node-pid "$NODE_PID" --out "$OUT.monitor.csv" --min-avail-mb 1000 --flag "$OUT.SAFETY_STOP" &
MON=$!
sleep 2
LO0=$(tcp_counter ListenOverflows); SR0=$(tcp_counter TCPSynRetrans)
TH0=$(rd /sys/devices/system/cpu/cpu0/thermal_throttle/package_throttle_count)
START=$(date +%s)
REPORT_ARGS=()
[ -n "${REPORT_DIR:-}" ] && REPORT_ARGS=(-e -o "$REPORT_DIR")
HEAP="-Xms$HEAPSZ -Xmx$HEAPSZ -XX:MaxMetaspaceSize=256m" \
JVM_ARGS="-Xlog:gc:file=$OUT.gc.log:time,uptime" \
  jmeter -n -t "$JMX" -l "$OUT.jtl" -j "$OUT.jmeter.log" "${REPORT_ARGS[@]}" "$@" 2>&1 | grep --line-buffered -v '^WARN' | tee "$OUT.console.log"
END=$(date +%s)
LO1=$(tcp_counter ListenOverflows); SR1=$(tcp_counter TCPSynRetrans)
TH1=$(rd /sys/devices/system/cpu/cpu0/thermal_throttle/package_throttle_count)
sleep 2
kill -TERM "$MON" 2>/dev/null; wait "$MON" 2>/dev/null

NODE_ALIVE=false; ORDERS=-1
if [ -n "$(readlink "/proc/$NODE_PID/cwd" 2>/dev/null)" ]; then
  NODE_ALIVE=true
  TOKEN=$(curl -s --max-time 10 -X POST http://localhost:3000/api/login -H 'Content-Type: application/json' \
    -d '{"email":"admin@eshop.com","password":"Admin123!"}' | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])' 2>/dev/null)
  ORDERS=$(curl -s --max-time 60 http://localhost:3000/api/admin/orders -H "Authorization: Bearer $TOKEN" \
    | python3 -c 'import json,sys; print(len(json.load(sys.stdin)))' 2>/dev/null || echo -1)
fi
cp "$STATE_DIR/backend.log" "$OUT.backend.log" 2>/dev/null
cat > "$OUT.meta.json" <<META
{"plan": "$PLAN", "jmeter_args": "$*", "accounts": $N, "heap": "$HEAPSZ",
 "started": "$(date -d "@$START" -Iseconds)", "ended": "$(date -d "@$END" -Iseconds)", "wall_s": $((END - START)),
 "node_pid": $NODE_PID, "node_alive_after": $NODE_ALIVE, "orders_in_db_after": $ORDERS,
 "jmeter_log_errors": $(grep -cE " ERROR " "$OUT.jmeter.log"), "jmeter_oom": $(grep -c "OutOfMemoryError" "$OUT.jmeter.log"),
 "mem_avail_before_mb": $A, "listen_overflows": $((LO1 - LO0)), "syn_retrans": $((SR1 - SR0)),
 "thermal_throttle_events": "$( [ "$TH0" != "?" ] && echo $((TH1 - TH0)) || echo "?" )",
 "power_profile": "$(powerprofilesctl get 2>/dev/null || echo '?')", "ac_online": "$(rd /sys/class/power_supply/AC/online)",
 "governor": "$(rd /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor)",
 "epp": "$(rd /sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference)",
 "no_turbo": "$(rd /sys/devices/system/cpu/intel_pstate/no_turbo)", "hostname": "$(hostname)",
 "ac_online_at_start": "$AC_NOW", "epp_at_start": "$EPP_NOW", "allow_battery": "${ALLOW_BATTERY:-0}",
 "sut_dir": "$SUT_DIR", "sqlite": $PRAGMA_JSON}
META
cat "$OUT.meta.json"
[ -e "$OUT.SAFETY_STOP" ] && echo "LƯỢT CHẠY BỊ DỪNG VÌ GIỚI HẠN AN TOÀN: $(cat "$OUT.SAFETY_STOP")"
scripts/sut.sh stop
echo "=================== xong $PLAN ($(date -Iseconds)) ==================="
