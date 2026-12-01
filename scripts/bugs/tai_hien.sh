#!/usr/bin/env bash
# Tái hiện các lỗi ứng viên trên một backend VỪA RESET, bằng curl tối thiểu.
# Dùng:  scripts/bugs/tai_hien.sh        (tự reset backend lúc đầu, tự tắt lúc cuối; chạy khoảng 3,5 phút)
# Mỗi lỗi ghi lệnh và output thật vào một file riêng trong evidence/bugs/.
# Mỗi lỗi dùng tài khoản riêng do script tự đăng ký, để các lỗi không ảnh hưởng nhau.
set -u
cd "$(dirname "$0")/../.."
B=http://localhost:3000
OUT=evidence/bugs
mkdir -p "$OUT"
J='Content-Type: application/json'
PW='Bug12345!'

# x <mô tả lệnh như sẽ dán vào issue> -- <lệnh thật>: in lệnh, chạy, in output
LOG=/dev/null
say() { printf '%s\n' "$*" >>"$LOG"; }
run() { # run "<lệnh hiển thị>" ; lệnh thật được eval từ chính chuỗi đó
  say "\$ $1"
  eval "$1" >>"$LOG" 2>&1
  say ""
}
c='curl -s -w "\n[HTTP %{http_code}]\n"'
start() { LOG="$OUT/$1.log"; : >"$LOG"; say "# $2"; say "# Thời điểm: $(date -Iseconds). Backend vừa reset ở đầu script (2 user, 5 sản phẩm, 0 đơn hàng)."; say ""; }
reg() { curl -s -X POST $B/api/register -H "$J" -d "{\"name\":\"$1\",\"email\":\"$2\",\"password\":\"$PW\"}" >/dev/null; }
tok() { curl -s -X POST $B/api/login -H "$J" -d "{\"email\":\"$1\",\"password\":\"$2\"}" | python3 -c 'import json,sys;print(json.load(sys.stdin)["token"])'; }
users() { # in login_attempts và locked_until của các email khớp mẫu
  curl -s $B/api/admin/users -H "Authorization: Bearer $ADMIN" | python3 -c '
import json,sys
for u in json.load(sys.stdin):
    if sys.argv[1] in u["email"]: print("   ", u["id"], u["email"], "login_attempts=", u["login_attempts"], "locked_until=", u["locked_until"])' "$1" >>"$LOG"
  say "    now(UTC)= $(date -u +%Y-%m-%dT%H:%M:%SZ)"; say ""
}

scripts/sut.sh reset
ADMIN=$(tok admin@eshop.com 'Admin123!')
export ADMIN B J PW

# ---------- BUG-01 (phần 1): khóa tài khoản; phần chờ 35 giây và 185 giây nằm ở cuối script ----------
start da_biet_issue33-34_khoa_tai_khoan "FR-02: bộ đếm đăng nhập sai, ngưỡng khóa và thời gian khóa"
reg "Bug01 A" bug01a@test.local; reg "Bug01 B" bug01b@test.local
say "## Hai tài khoản mới đăng ký (mật khẩu đúng là $PW)"; users bug01
say "## Sai mật khẩu lần 1"
run "$c -X POST $B/api/login -H '$J' -d '{\"email\":\"bug01a@test.local\",\"password\":\"sai\"}'"
users bug01a
say "## Sai mật khẩu lần 2"
run "$c -X POST $B/api/login -H '$J' -d '{\"email\":\"bug01a@test.local\",\"password\":\"sai\"}'"
T_LOCK=$(date +%s)
users bug01a
say "## Đăng nhập ĐÚNG mật khẩu ngay sau lần sai thứ 2 (README: phải sai từ 3 lần mới khóa)"
run "$c -o /dev/null -X POST $B/api/login -H '$J' -d '{\"email\":\"bug01a@test.local\",\"password\":\"$PW\"}'"
run "curl -s -X POST $B/api/login -H '$J' -d '{\"email\":\"bug01a@test.local\",\"password\":\"$PW\"}'"
# tài khoản B: khóa cùng lúc, để thử "sai 1 lần sau khi hết khóa" ở cuối script
curl -s -o /dev/null -X POST $B/api/login -H "$J" -d '{"email":"bug01b@test.local","password":"sai"}'
curl -s -o /dev/null -X POST $B/api/login -H "$J" -d '{"email":"bug01b@test.local","password":"sai"}'
LOG01=$LOG

# ---------- BUG-02: mật khẩu dạng rõ trong response ----------
start BUG-70_mat_khau_dang_ro "SEC-01: mật khẩu không được lưu dưới dạng plaintext"
reg "Bug02" bug02@test.local
run "$c -X POST $B/api/login -H '$J' -d '{\"email\":\"bug02@test.local\",\"password\":\"$PW\"}'"
say "## Trường password trong response:"
run "curl -s -X POST $B/api/login -H '$J' -d '{\"email\":\"bug02@test.local\",\"password\":\"$PW\"}' | python3 -c 'import json,sys; print(json.load(sys.stdin)[\"user\"][\"password\"])'"

# ---------- BUG-03: SQL injection ở tìm kiếm ----------
start BUG-71_sql_injection_tim_kiem "SEC-05: truy vấn phải dùng Parameterized Query (GET /api/products?search=)"
say "## Đối chứng: từ khóa không khớp sản phẩm nào"
run "$c -G $B/api/products --data-urlencode 'search=zzz'"
say "## Một dấu nháy đơn làm hỏng câu SQL; thông báo lỗi của SQLite lộ ra ngoài"
run "$c -G $B/api/products --data-urlencode \"search=a'b\""
say "## Điều kiện luôn đúng: từ khóa không khớp gì nhưng trả về mọi sản phẩm (chỉ in id và tên)"
run "curl -s -G $B/api/products --data-urlencode \"search=zzz' OR '1'='1' --\" | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d), \"sản phẩm:\", [(p[\"id\"],p[\"name\"]) for p in d])'"
say "## UNION đọc bảng users qua endpoint công khai, không cần token (cột name = email, cột price = mật khẩu, cột description = role)"
run "$c -G $B/api/products --data-urlencode \"search=zzz' UNION SELECT id,email,password,role,null,null FROM users --\""

# ---------- BUG-04: API sản phẩm không yêu cầu token ----------
start BUG-72_products_khong_can_token "FR-12 / SEC-02 / SEC-03: POST/PUT/DELETE /api/products phải yêu cầu token admin"
say "## Đối chứng: một API admin khác có kiểm tra token"
run "$c $B/api/admin/users"
say "## Thêm sản phẩm, KHÔNG gửi header Authorization"
run "$c -X POST $B/api/products -H '$J' -d '{\"name\":\"BUG-04 khong token\",\"price\":1,\"description\":\"x\",\"imageUrl\":\"\",\"category_id\":1}'"
PID4=$(curl -s -G $B/api/products --data-urlencode 'search=BUG-04' | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d[0]["id"] if d else "")')
run "$c $B/api/products/$PID4"
say "## Sửa sản phẩm đó, KHÔNG gửi token"
run "$c -X PUT $B/api/products/$PID4 -H '$J' -d '{\"name\":\"BUG-04 da sua\",\"price\":2,\"description\":\"y\",\"imageUrl\":\"\",\"category_id\":1}'"
run "$c $B/api/products/$PID4"
say "## Xóa sản phẩm đó, KHÔNG gửi token"
run "$c -X DELETE $B/api/products/$PID4"
run "$c $B/api/products/$PID4"

# ---------- BUG-05 và BUG-06: checkout ----------
start da_biet_issue5_checkout_nhan_total_cua_client "FR-08: backend phải tự tính lại tổng tiền, không chấp nhận total_amount do client gửi"
reg "Bug05" bug05@test.local; T5=$(tok bug05@test.local "$PW"); export T5
say "## \$T5 là token của bug05@test.local (tài khoản mới, giỏ trống)"
say "## Thêm 1 iPhone 15 Pro Max giá 30 000 000 vào giỏ"
run "$c -X POST $B/api/cart -H '$J' -H \"Authorization: Bearer \$T5\" -d '{\"id\":1,\"name\":\"iPhone 15 Pro Max\",\"price\":30000000,\"quantity\":1}'"
run "$c $B/api/cart -H \"Authorization: Bearer \$T5\""
say "## Đặt hàng với total_amount = 1"
run "$c -X POST $B/api/checkout -H '$J' -H \"Authorization: Bearer \$T5\" -d '{\"total_amount\":1,\"shipping_address\":\"123 Le Loi, TP.HCM\"}'"
say "## Đơn hàng được ghi nhận với tổng tiền nào?"
run "$c $B/api/orders/my-orders -H \"Authorization: Bearer \$T5\""

start da_biet_issue4_gio_hang_khong_xoa_sau_checkout "FR-08: sau thanh toán thành công, giỏ hàng được xóa"
say "## Tiếp tục với tài khoản bug05@test.local, ngay sau lần checkout thành công ở BUG-05"
run "$c $B/api/cart -H \"Authorization: Bearer \$T5\""
say "## Checkout lần nữa mà không thêm gì vào giỏ: tạo thêm một đơn hàng"
run "$c -X POST $B/api/checkout -H '$J' -H \"Authorization: Bearer \$T5\" -d '{\"total_amount\":30000000,\"shipping_address\":\"123 Le Loi, TP.HCM\"}'"
run "$c $B/api/cart -H \"Authorization: Bearer \$T5\""

# ---------- BUG-07: thêm cùng sản phẩm tạo dòng mới ----------
start da_biet_issue54_gio_hang_khong_cong_don "FR-07: thêm cùng một sản phẩm vào giỏ sẽ tăng số lượng, không tạo dòng mới"
reg "Bug07" bug07@test.local; T7=$(tok bug07@test.local "$PW"); export T7
say "## \$T7 là token của bug07@test.local (tài khoản mới, giỏ trống)"
run "$c $B/api/cart -H \"Authorization: Bearer \$T7\""
say "## Thêm cùng một sản phẩm (id 1) hai lần, mỗi lần số lượng 1"
run "$c -X POST $B/api/cart -H '$J' -H \"Authorization: Bearer \$T7\" -d '{\"id\":1,\"name\":\"iPhone 15 Pro Max\",\"price\":30000000,\"quantity\":1}'"
run "$c -X POST $B/api/cart -H '$J' -H \"Authorization: Bearer \$T7\" -d '{\"id\":1,\"name\":\"iPhone 15 Pro Max\",\"price\":30000000,\"quantity\":1}'"
run "$c $B/api/cart -H \"Authorization: Bearer \$T7\""

# ---------- BUG-08: đăng ký trùng email ----------
start da_biet_issue20_dang_ky_trung_email "FR-01: email phải là duy nhất trong hệ thống"
run "$c -X POST $B/api/register -H '$J' -d '{\"name\":\"Bug08 lan 1\",\"email\":\"bug08@test.local\",\"password\":\"$PW\"}'"
run "$c -X POST $B/api/register -H '$J' -d '{\"name\":\"Bug08 lan 2\",\"email\":\"bug08@test.local\",\"password\":\"$PW\"}'"
say "## Danh sách người dùng (qua API admin), lọc theo email đó:"
users bug08

# ---------- Các quan sát (README không quy định) ----------
start QS_quan_sat "Các hành vi README của SUT không quy định: chỉ ghi lại là quan sát"
say "## QS-1: id sản phẩm không tồn tại trả 200 với {}"
run "$c $B/api/products/999999"
say "## QS-2: kiểu của price khác nhau giữa id lẻ và id chẵn"
run "curl -s $B/api/products/1 | python3 -c 'import json,sys; p=json.load(sys.stdin); print(p[\"id\"], repr(p[\"price\"]), type(p[\"price\"]).__name__)'"
run "curl -s $B/api/products/2 | python3 -c 'import json,sys; p=json.load(sys.stdin); print(p[\"id\"], repr(p[\"price\"]), type(p[\"price\"]).__name__)'"
say "## QS-3: login không có Content-Type trả 500 kèm stack trace và đường dẫn file trên máy chủ"
run "curl -s -o /dev/null -w 'HTTP %{http_code}, Content-Type: %{content_type}\n' -X POST $B/api/login -d 'email=test@eshop.com&password=Test1234!'"
run "curl -s -X POST $B/api/login -d 'email=test@eshop.com&password=Test1234!' | grep -o 'TypeError[^<]*<br>[^<]*' | head -1 | sed \"s#\$HOME#~#\""
say "## QS-4: giỏ hàng nhận sản phẩm không tồn tại, số lượng âm, và body bất kỳ"
run "$c -X POST $B/api/cart -H '$J' -H \"Authorization: Bearer \$T7\" -d '{\"id\":999999,\"name\":\"khong ton tai\",\"price\":-5,\"quantity\":-3}'"
run "$c -X POST $B/api/cart -H '$J' -H \"Authorization: Bearer \$T7\" -d '{}'"
run "$c $B/api/cart -H \"Authorization: Bearer \$T7\""
say "## QS-5: payload của JWT không có trường exp"
run "echo \"\$T7\" | cut -d. -f2 | python3 -c 'import sys,base64; s=sys.stdin.read().strip(); print(base64.urlsafe_b64decode(s+\"=\"*(-len(s)%4)).decode())'"
say "## QS-6: checkout khi giỏ trống vẫn tạo đơn (tài khoản mới, chưa thêm gì vào giỏ)"
reg "QS6" qs6@test.local; T6=$(tok qs6@test.local "$PW"); export T6
run "$c $B/api/cart -H \"Authorization: Bearer \$T6\""
run "$c -X POST $B/api/checkout -H '$J' -H \"Authorization: Bearer \$T6\" -d '{\"total_amount\":5000,\"shipping_address\":\"x\"}'"

# ---------- BUG-01 (phần 2): chờ 35 giây và 185 giây sau lúc khóa ----------
LOG=$LOG01
while [ $(( $(date +%s) - T_LOCK )) -lt 35 ]; do sleep 1; done
say "## $(( $(date +%s) - T_LOCK )) giây sau lần sai thứ 2: đăng nhập ĐÚNG mật khẩu (README: khóa 30 giây)"
run "$c -o /dev/null -X POST $B/api/login -H '$J' -d '{\"email\":\"bug01a@test.local\",\"password\":\"$PW\"}'"
users bug01a
while [ $(( $(date +%s) - T_LOCK )) -lt 170 ]; do sleep 1; done
say "## $(( $(date +%s) - T_LOCK )) giây sau lần sai thứ 2: đăng nhập ĐÚNG mật khẩu"
run "$c -o /dev/null -X POST $B/api/login -H '$J' -d '{\"email\":\"bug01a@test.local\",\"password\":\"$PW\"}'"
while [ $(( $(date +%s) - T_LOCK )) -lt 186 ]; do sleep 1; done
say "## $(( $(date +%s) - T_LOCK )) giây sau lần sai thứ 2: đăng nhập ĐÚNG mật khẩu"
run "$c -o /dev/null -X POST $B/api/login -H '$J' -d '{\"email\":\"bug01a@test.local\",\"password\":\"$PW\"}'"
users bug01a
say "## Tài khoản thứ hai (bug01b) bị khóa cùng lúc và KHÔNG đăng nhập lần nào trong lúc chờ. Sau khi hết khóa, sai MỘT lần:"
users bug01b
run "$c -X POST $B/api/login -H '$J' -d '{\"email\":\"bug01b@test.local\",\"password\":\"sai\"}'"
users bug01b
say "## ... rồi đăng nhập đúng mật khẩu ngay sau đó"
run "$c -X POST $B/api/login -H '$J' -d '{\"email\":\"bug01b@test.local\",\"password\":\"$PW\"}'"

scripts/sut.sh stop
ls -la "$OUT"
