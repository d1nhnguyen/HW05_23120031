#!/usr/bin/env bash
# Điều khiển backend EShop (SUT) cho bài test hiệu năng HW05.
#   scripts/sut.sh start    bật backend ở cổng 3000 và chờ tới khi seed nạp xong
#   scripts/sut.sh stop     dừng đúng tiến trình do `start` bật (không killall node)
#   scripts/sut.sh reset    stop rồi start; backend nạp lại seed mỗi lần bật nên DB về trạng thái gốc
#   scripts/sut.sh status   xem tiến trình, cổng, RSS và số bản ghi hiện có
# Biến môi trường:
#   SUT_DIR        thư mục eshop-sut (mặc định: ../../eshop-sut-main tính từ gốc repo)
#   SUT_STATE_DIR  nơi ghi PID và log backend (mặc định ${TMPDIR:-/tmp}/eshop-sut-hw05-<uid>)
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SUT_DIR="${SUT_DIR:-$ROOT/../../eshop-sut-main}"
STATE_DIR="${SUT_STATE_DIR:-${TMPDIR:-/tmp}/eshop-sut-hw05-$(id -u)}"
PORT=3000
API="http://localhost:$PORT/api"
PID_FILE="$STATE_DIR/backend.pid"
LOG_FILE="$STATE_DIR/backend.log"

die() { echo "sut.sh: $*" >&2; exit 1; }

pid_of() { cat "$PID_FILE" 2>/dev/null; }

# PID còn sống và đúng là tiến trình chạy trong thư mục backend của SUT
# (tránh dừng nhầm khi PID đã bị hệ điều hành cấp lại cho tiến trình khác)
is_ours() {
  local pid; pid="$(pid_of)"
  [ -n "$pid" ] && [ "$(readlink "/proc/$pid/cwd" 2>/dev/null)" = "$BACKEND_DIR" ]
}

port_busy() { lsof -ti "tcp:$PORT" -sTCP:LISTEN > /dev/null 2>&1; }

# Sẵn sàng = seed đã nạp xong: có đúng 5 sản phẩm gốc và tài khoản admin đăng nhập được.
# Chỉ chờ cổng mở là chưa đủ, vì backend mở cổng trong lúc database.js còn đang tạo bảng.
seed_ready() {
  local n code
  n="$(curl -s --max-time 2 "$API/products" 2>/dev/null | grep -o '"id":' | wc -l)"
  [ "$n" = "5" ] || return 1
  code="$(curl -s -o /dev/null -w '%{http_code}' --max-time 2 -X POST "$API/login" \
    -H 'Content-Type: application/json' \
    -d '{"email":"admin@eshop.com","password":"Admin123!"}' 2>/dev/null)"
  [ "$code" = "200" ]
}

wait_ready() {
  local i
  for i in $(seq 1 100); do
    seed_ready && return 0
    sleep 0.2
  done
  return 1
}

start_backend() {
  if is_ours; then echo "backend: đang chạy (PID $(pid_of))"; return 0; fi
  port_busy && die "cổng $PORT đang bị tiến trình khác dùng, không bật backend"
  ( cd "$BACKEND_DIR" && exec setsid nohup node server.js > "$LOG_FILE" 2>&1 < /dev/null ) &
  echo $! > "$PID_FILE"
  if wait_ready; then
    echo "backend: đã bật, PID $(pid_of), cổng $PORT, log $LOG_FILE"
  else
    die "backend không sẵn sàng sau 20 giây – xem $LOG_FILE"
  fi
}

stop_backend() {
  local pid i
  pid="$(pid_of)"
  if ! is_ours; then
    [ -n "$pid" ] && echo "backend: PID $pid không còn là tiến trình của SUT, bỏ qua"
    rm -f "$PID_FILE"
    echo "backend: không chạy"
    return 0
  fi
  kill -TERM -- "-$pid" 2>/dev/null
  for i in $(seq 1 50); do
    kill -0 -- "-$pid" 2>/dev/null || break
    sleep 0.1
  done
  kill -0 -- "-$pid" 2>/dev/null && kill -KILL -- "-$pid" 2>/dev/null
  rm -f "$PID_FILE"
  echo "backend: đã dừng (PID $pid)"
}

status_backend() {
  if ! is_ours; then
    echo "backend: không chạy"
    port_busy && echo "lưu ý: cổng $PORT đang bị một tiến trình khác dùng"
    return 0
  fi
  local pid; pid="$(pid_of)"
  echo "backend: chạy, PID $pid, cổng $PORT, RSS $(ps -o rss= -p "$pid" | tr -d ' ') kB"
  echo "sản phẩm trong DB: $(curl -s --max-time 2 "$API/products" | grep -o '"id":' | wc -l)"
}

[ -d "$SUT_DIR/backend" ] || die "không thấy SUT ở $SUT_DIR (đặt biến SUT_DIR)"
BACKEND_DIR="$(cd "$SUT_DIR/backend" && pwd -P)"
mkdir -p "$STATE_DIR"

case "${1:-}" in
  start)
    start_backend
    ;;
  stop)
    stop_backend
    ;;
  reset)
    stop_backend
    port_busy && die "cổng $PORT vẫn bị tiến trình khác dùng, không reset"
    start_backend
    echo "reset: dữ liệu đã về seed (2 user, 5 sản phẩm, 0 đơn hàng)"
    ;;
  status)
    status_backend
    ;;
  *)
    die "dùng: scripts/sut.sh start|stop|reset|status"
    ;;
esac
