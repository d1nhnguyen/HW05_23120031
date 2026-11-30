#!/usr/bin/env bash
# Dò điểm gãy: chạy plan dò ở từng mức người dùng ảo, mỗi mức một lượt JMeter riêng.
#
# Dùng:  scripts/probe.sh <nhãn đợt> <N tài khoản> <heap, ví dụ 1g> <vu> [<vu> ...]
#   ví dụ: scripts/probe.sh pha1 1000 1g 50 100 200 400 600 800 1000
#
# Với mỗi mức: reset backend, seed N tài khoản, bật ghi tài nguyên, chạy JMeter ở chế độ dòng lệnh
# (ramp-up 60 giây, giữ 120 giây), rồi ghi lại trạng thái backend sau khi chạy.
# Kết quả của mỗi mức nằm ở results/do_diem_gay/<nhãn>_vu<số>/.
#
# Điều kiện dừng, không chạy các mức cao hơn:
#   - số tài khoản N không lớn hơn số người dùng ảo (các thread sẽ dùng chung tài khoản);
#   - RAM khả dụng trước một mức dưới 3000 MB;
#   - monitor.py báo RAM khả dụng xuống dưới 1000 MB trong lúc chạy;
#   - tiến trình backend chết trong lúc chạy;
#   - JMeter báo OutOfMemoryError;
#   - tỉ lệ lỗi của một bước trong workflow vượt 20% (đã gãy rõ, không cần mức cao hơn).
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
[ $# -ge 4 ] || { echo "dùng: scripts/probe.sh <nhãn> <N> <heap> <vu>..." >&2; exit 2; }
RUN="$1"; N="$2"; HEAPSZ="$3"; shift 3
PLAN=test-plans/23120031_Probe_20261130.jmx
RAMP="${RAMP:-60}"; HOLD="${HOLD:-120}"; DURATION=$((RAMP + HOLD + 5))
STATE_DIR="${SUT_STATE_DIR:-${TMPDIR:-/tmp}/eshop-sut-hw05-$(id -u)}"
OUT_ROOT=results/do_diem_gay
mkdir -p "$OUT_ROOT"

avail_mb() { awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo; }
# Bộ đếm TCP của nhân (cộng dồn từ lúc khởi động máy): hàng chờ accept bị tràn và số lần gửi lại SYN.
# Lấy trước và sau mỗi mức để biết mức đó làm tăng bao nhiêu.
tcp_counter() {
  awk -v want="$1" '/^TcpExt:/ { if (!n) { for (i = 1; i <= NF; i++) h[i] = $i; n = 1 } else { for (i = 1; i <= NF; i++) if (h[i] == want) print $i } }' /proc/net/netstat
}

for VU in "$@"; do
  LABEL="${RUN}_vu$(printf '%04d' "$VU")"
  DIR="$OUT_ROOT/$LABEL"
  echo "=================== $LABEL ($(date -Iseconds)) ==================="
  if [ "$N" -le "$VU" ]; then echo "DỪNG: N=$N không lớn hơn VU=$VU"; exit 3; fi
  A=$(avail_mb)
  if [ "$A" -lt 3000 ]; then echo "DỪNG: RAM khả dụng $A MB < 3000 MB trước mức $VU"; exit 3; fi
  rm -rf "$DIR"; mkdir -p "$DIR"

  scripts/sut.sh reset || exit 1
  python3 scripts/seed.py "$N" | tail -1 || exit 1
  NODE_PID="$(cat "$STATE_DIR/backend.pid")"

  python3 scripts/monitor.py --node-pid "$NODE_PID" --out "$DIR/monitor.csv" --min-avail-mb 1000 --flag "$DIR/SAFETY_STOP" &
  MON=$!
  sleep 2   # vài mẫu tài nguyên khi backend chưa có tải

  LO0=$(tcp_counter ListenOverflows); SR0=$(tcp_counter TCPSynRetrans)
  START=$(date +%s)
  HEAP="-Xms$HEAPSZ -Xmx$HEAPSZ -XX:MaxMetaspaceSize=256m" \
  JVM_ARGS="-Xlog:gc:file=$DIR/gc.log:time,uptime" \
    jmeter -n -t "$PLAN" -l "$DIR/result.jtl" -j "$DIR/jmeter.log" \
      -Jvu="$VU" -Jramp="$RAMP" -Jduration="$DURATION" 2>&1 | grep -E "summary =|Err:.*[1-9][0-9]*\.[0-9]+%|end of run|Error|Exception" | tail -4
  END=$(date +%s)
  LO1=$(tcp_counter ListenOverflows); SR1=$(tcp_counter TCPSynRetrans)
  sleep 2
  kill -TERM "$MON" 2>/dev/null; wait "$MON" 2>/dev/null

  # Trạng thái backend sau khi chạy
  NODE_ALIVE=false; ORDERS=-1
  if [ "$(readlink "/proc/$NODE_PID/cwd" 2>/dev/null)" != "" ]; then
    NODE_ALIVE=true
    TOKEN=$(curl -s --max-time 10 -X POST http://localhost:3000/api/login -H 'Content-Type: application/json' \
      -d '{"email":"admin@eshop.com","password":"Admin123!"}' | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])' 2>/dev/null)
    ORDERS=$(curl -s --max-time 30 http://localhost:3000/api/admin/orders -H "Authorization: Bearer $TOKEN" \
      | python3 -c 'import json,sys; print(len(json.load(sys.stdin)))' 2>/dev/null || echo -1)
  fi
  cp "$STATE_DIR/backend.log" "$DIR/backend.log" 2>/dev/null
  OOM=$(grep -c "OutOfMemoryError" "$DIR/jmeter.log")
  JLOG_ERR=$(grep -cE " ERROR " "$DIR/jmeter.log")
  cat > "$DIR/meta.json" <<EOF
{"label": "$LABEL", "run": "$RUN", "vu": $VU, "accounts": $N, "heap": "$HEAPSZ", "ramp_s": $RAMP, "hold_s": $HOLD,
 "duration_s": $DURATION, "started": "$(date -d "@$START" -Iseconds)", "wall_s": $((END - START)),
 "node_pid": $NODE_PID, "node_alive_after": $NODE_ALIVE, "orders_in_db_after": $ORDERS,
 "jmeter_log_errors": $JLOG_ERR, "jmeter_oom": $OOM, "mem_avail_before_mb": $A,
 "listen_overflows": $((LO1 - LO0)), "syn_retrans": $((SR1 - SR0))}
EOF
  echo "đơn hàng trong DB sau khi chạy: $ORDERS; backend còn sống: $NODE_ALIVE; dòng ERROR trong jmeter.log: $JLOG_ERR"
  echo "hàng chờ accept bị tràn trong mức này: $((LO1 - LO0)) lần; SYN gửi lại: $((SR1 - SR0))"

  MAXERR=$(python3 scripts/analyze_probe.py "$DIR" --ramp $RAMP --hold $HOLD --json "$DIR/summary.json" > "$DIR/summary.txt" \
    && python3 -c "
import json; r=json.load(open('$DIR/summary.json'))[0]
steps=[s for l,s in r['steps'].items() if not l.startswith('01x')]
print(f\"{max(s['err_pct'] for s in steps):.2f} {r['main_rps']:.1f} {max(s['p95'] or 0 for s in steps)}\")")
  echo "lỗi cao nhất của một bước (%), request/giây, p95 lớn nhất (ms): $MAXERR"

  if [ -e "$DIR/SAFETY_STOP" ]; then echo "DỪNG: $(cat "$DIR/SAFETY_STOP")"; exit 4; fi
  if [ "$NODE_ALIVE" != true ]; then echo "DỪNG: backend đã chết ở mức $VU"; exit 4; fi
  if [ "$OOM" -gt 0 ]; then echo "DỪNG: JMeter báo OutOfMemoryError ở mức $VU"; exit 4; fi
  if python3 -c "import sys; sys.exit(0 if float('${MAXERR%% *}') > 20 else 1)"; then
    echo "DỪNG: tỉ lệ lỗi vượt 20% ở mức $VU, không chạy mức cao hơn"; exit 5
  fi
done
scripts/sut.sh stop
echo "=================== xong đợt $RUN ($(date -Iseconds)) ==================="
