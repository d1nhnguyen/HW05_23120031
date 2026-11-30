"""Khảo sát endpoint của workflow 1: gọi thật bằng curl, in lệnh và output."""
import json, os, subprocess, sys, time, datetime

BACKEND = "/home/npdinh/study/Homeworks/eshop-sut-main/backend"
HERE = os.path.dirname(os.path.abspath(__file__))
B = "http://localhost:3000"
env = dict(os.environ, B=B)
proc = None
MAXLEN = 700


def out(s=""):
    print(s, flush=True)


def sec(title):
    out("\n" + "=" * 8 + " " + title + " " + "=" * 8)


def sh(cmd, show=True, limit=MAXLEN):
    """Chạy lệnh shell, in lệnh và output thật. Trả về stdout."""
    r = subprocess.run(["bash", "-c", cmd], env=env, capture_output=True, text=True)
    text = (r.stdout + r.stderr).rstrip("\n")
    if show:
        out("$ " + cmd)
        if len(text) > limit:
            out(text[:limit] + f"\n... [cắt bớt, tổng {len(text)} ký tự]")
        else:
            out(text)
        out()
    return r.stdout


def curl(args, limit=MAXLEN):
    """curl có in mã trạng thái và thời gian."""
    return sh("curl -s " + args + " -w '\\n[HTTP %{http_code}] [%{time_total}s]\\n'", limit=limit)


def body(text):
    return text.rsplit("\n[HTTP", 1)[0]


def start():
    global proc
    log = open(os.path.join(HERE, "backend.log"), "a")
    proc = subprocess.Popen(["node", "server.js"], cwd=BACKEND, stdout=log, stderr=log)
    for _ in range(50):
        if subprocess.run(["curl", "-s", "-o", "/dev/null", B + "/api/products"]).returncode == 0:
            break
        time.sleep(0.2)
    out(f"[backend bật: cd backend && node server.js, PID {proc.pid}, {datetime.datetime.now().isoformat(timespec='seconds')}]")


def stop():
    proc.terminate()
    proc.wait()
    out(f"[backend tắt, PID {proc.pid}]")


def login(email, pw, var):
    t = sh(f"curl -s -X POST $B/api/login -H 'Content-Type: application/json' -d '{{\"email\":\"{email}\",\"password\":\"{pw}\"}}'", show=False)
    env[var] = json.loads(t)["token"]


def rss():
    return sh(f"ps -o pid,rss,vsz,etime,args -p {proc.pid}")


JH = "-H 'Content-Type: application/json'"
AUTH = "-H \"Authorization: Bearer $TOKEN\""
ADM = "-H \"Authorization: Bearer $ADMIN\""

start()

sec("3. TRẠNG THÁI DỮ LIỆU BAN ĐẦU")
login("admin@eshop.com", "Admin123!", "ADMIN")
curl("$B/api/products", limit=1500)
sh("curl -s $B/api/products | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d), [p[\"id\"] for p in d])'")
curl(f"$B/api/admin/users {ADM}")
curl(f"$B/api/admin/orders {ADM}")
rss()

sec("1.1 POST /api/login")
curl(f"-X POST $B/api/login {JH} -d '{{\"email\":\"test@eshop.com\",\"password\":\"Test1234!\"}}'")
curl(f"-X POST $B/api/login {JH} -d '{{\"email\":\"khongco@eshop.com\",\"password\":\"x\"}}'")
curl(f"-X POST $B/api/login {JH} -d '{{}}'")
curl(f"-X POST $B/api/login {JH} -d '{{\"email\":\"test@eshop.com\"'", limit=300)
curl(f"-X POST $B/api/login -d 'email=test@eshop.com&password=Test1234!'", limit=300)
login("test@eshop.com", "Test1234!", "TOKEN")
sh("echo \"$TOKEN\" | cut -d. -f2 | base64 -d 2>/dev/null; echo")

sec("1.2 GET /api/products?search=")
curl("\"$B/api/products?search=iPhone\"")
curl("\"$B/api/products?search=iphone\"")
curl("\"$B/api/products?search=Pro\"", limit=900)
curl("\"$B/api/products?search=khongcosanpham\"")
curl("\"$B/api/products?search=\"", limit=200)
curl("-G $B/api/products --data-urlencode 'search=Bàn phím'")
curl("-G $B/api/products --data-urlencode 'search=bàn phím'")
curl("-G $B/api/products --data-urlencode 'search=Điện'")
curl("\"$B/api/products?search=Bàn phím\"", limit=300)
curl("-G $B/api/products --data-urlencode \"search=a'b\"")
curl("-G $B/api/products --data-urlencode \"search=%\"", limit=200)

sec("1.3 GET /api/products/:id")
curl("$B/api/products/1")
curl("$B/api/products/2")
curl("$B/api/products/999")
curl("$B/api/products/abc")
curl("$B/api/products/0")

sec("1.4 POST /api/cart")
curl(f"-X POST $B/api/cart {JH} -d '{{\"product_id\":1,\"quantity\":1}}'")
curl(f"-X POST $B/api/cart {JH} -H 'Authorization: Bearer abc.def.ghi' -d '{{\"product_id\":1,\"quantity\":1}}'")
curl(f"-X POST $B/api/cart {JH} {AUTH} -d '{{\"product_id\":1,\"quantity\":1}}'")
curl(f"-X POST $B/api/cart {JH} {AUTH} -d '{{\"product_id\":1,\"quantity\":1}}'")
curl(f"-X POST $B/api/cart {JH} {AUTH} -d '{{\"product_id\":999,\"quantity\":-5}}'")
curl(f"-X POST $B/api/cart {JH} {AUTH} -d '{{}}'")
curl(f"-X POST $B/api/cart {JH} {AUTH} -d '{{\"bat_ky\":\"gi cung duoc\"}}'")
curl(f"$B/api/cart {AUTH}")

sec("1.5 POST /api/checkout")
curl(f"-X POST $B/api/checkout {JH} -d '{{\"total_amount\":30000000,\"shipping_address\":\"1 Nguyen Hue, Q1\"}}'")
curl(f"-X POST $B/api/checkout {JH} -H 'Authorization: Bearer abc.def.ghi' -d '{{\"total_amount\":30000000,\"shipping_address\":\"1 Nguyen Hue, Q1\"}}'")
curl(f"-X POST $B/api/checkout {JH} {AUTH} -d '{{\"total_amount\":30000000,\"shipping_address\":\"1 Nguyen Hue, Q1\"}}'")
curl(f"-X POST $B/api/checkout {JH} {AUTH} -d '{{\"total_amount\":1,\"shipping_address\":\"1 Nguyen Hue, Q1\"}}'")
curl(f"-X POST $B/api/checkout {JH} {AUTH} -d '{{}}'")
curl(f"-X POST $B/api/checkout {JH} {AUTH} -d '{{\"total_amount\":\"abc\",\"shipping_address\":\"\"}}'")
out("# Giỏ hàng sau khi checkout:")
curl(f"$B/api/cart {AUTH}")
out("# Checkout khi giỏ trống (user mới đăng ký, chưa thêm gì vào giỏ):")
curl(f"-X POST $B/api/register {JH} -d '{{\"name\":\"KS Empty\",\"email\":\"ks_empty@test.local\",\"password\":\"Pass1234!\"}}'")
login("ks_empty@test.local", "Pass1234!", "TOKEN2")
curl("$B/api/cart -H \"Authorization: Bearer $TOKEN2\"")
curl(f"-X POST $B/api/checkout {JH} -H \"Authorization: Bearer $TOKEN2\" -d '{{\"total_amount\":5000,\"shipping_address\":\"x\"}}'")
curl(f"$B/api/admin/orders {ADM}", limit=1200)

sec("2. KHÓA TÀI KHOẢN")
for e in ("ks_lock1", "ks_lock2"):
    curl(f"-X POST $B/api/register {JH} -d '{{\"name\":\"{e}\",\"email\":\"{e}@test.local\",\"password\":\"Pass1234!\"}}'")
ST = f"curl -s $B/api/admin/users {ADM} | python3 -c 'import json,sys; [print(u[\"email\"], \"login_attempts=\",u[\"login_attempts\"], \"locked_until=\",u[\"locked_until\"]) for u in json.load(sys.stdin) if u[\"email\"].startswith(\"ks_lock\")]'; date -u +'now(UTC)= %Y-%m-%dT%H:%M:%SZ'"
BAD1 = f"-X POST $B/api/login {JH} -d '{{\"email\":\"ks_lock1@test.local\",\"password\":\"SAI\"}}'"
OK1 = f"-X POST $B/api/login {JH} -d '{{\"email\":\"ks_lock1@test.local\",\"password\":\"Pass1234!\"}}'"
BAD2 = BAD1.replace("ks_lock1", "ks_lock2")
OK2 = OK1.replace("ks_lock1", "ks_lock2")
sh(ST)
out("# ks_lock1: sai lần 1")
curl(BAD1); sh(ST)
out("# ks_lock1: sai lần 2")
curl(BAD1); sh(ST)
t_lock = time.time()
out("# ks_lock1: đăng nhập ĐÚNG mật khẩu ngay sau đó")
curl(OK1, limit=300)
out("# ks_lock1: sai lần 3")
curl(BAD1); sh(ST)
out("# ks_lock2: sai 1 lần rồi đăng nhập đúng")
curl(BAD2); sh(ST)
curl(OK2, limit=200); sh(ST)

sec("4b. TRẠNG THÁI TÍCH LŨY: giỏ hàng trong RAM (chạy trong lúc chờ hết khóa)")
out("# RSS trước:")
rss()
sh("for i in $(seq 1 3000); do curl -s -o /dev/null -X POST $B/api/cart -H 'Content-Type: application/json' -H \"Authorization: Bearer $TOKEN\" -d '{\"product_id\":1,\"quantity\":1,\"name\":\"iPhone 15 Pro Max\",\"price\":30000000}'; done; echo done 3000 POST /api/cart")
sh(f"curl -s $B/api/cart {AUTH} -o /dev/null -w 'GET /api/cart: HTTP %{{http_code}}, %{{size_download}} byte, %{{time_total}}s\\n'")
sh(f"curl -s $B/api/cart {AUTH} | python3 -c 'import json,sys; print(\"so dong trong gio:\", len(json.load(sys.stdin)))'")
out("# RSS sau:")
rss()

sec("2 (tiếp). THỜI GIAN KHÓA")
for mark in (30, 60, 170, 185):
    wait = t_lock + mark - time.time()
    if wait > 0:
        time.sleep(wait)
    out(f"# ks_lock1: đăng nhập ĐÚNG mật khẩu, ~{mark}s sau lần sai thứ 2 (thực tế {time.time()-t_lock:.0f}s)")
    curl(OK1, limit=160)
sh(ST)

sec("3 (tiếp). SAU KHI KHỞI ĐỘNG LẠI BACKEND")
out("# Trước khi khởi động lại:")
sh(f"curl -s $B/api/admin/users {ADM} | python3 -c 'import json,sys; d=json.load(sys.stdin); print(\"users:\", len(d), [u[\"email\"] for u in d])'")
sh(f"curl -s $B/api/admin/orders {ADM} | python3 -c 'import json,sys; print(\"orders:\", len(json.load(sys.stdin)))'")
sh("curl -s $B/api/products | python3 -c 'import json,sys; print(\"products:\", len(json.load(sys.stdin)))'")
stop()
start()
out("# Sau khi khởi động lại (token cũ vẫn dùng):")
sh(f"curl -s $B/api/admin/users {ADM} | python3 -c 'import json,sys; d=json.load(sys.stdin); print(\"users:\", len(d), [u[\"email\"] for u in d])'")
sh(f"curl -s $B/api/admin/orders {ADM} | python3 -c 'import json,sys; print(\"orders:\", len(json.load(sys.stdin)))'")
sh("curl -s $B/api/products | python3 -c 'import json,sys; print(\"products:\", len(json.load(sys.stdin)))'")
curl(f"$B/api/cart {AUTH}")
curl(OK1)
curl(f"-X POST $B/api/login {JH} -d '{{\"email\":\"test@eshop.com\",\"password\":\"Test1234!\"}}'", limit=120)
rss()
out("# Trùng email khi đăng ký:")
for _ in range(2):
    curl(f"-X POST $B/api/register {JH} -d '{{\"name\":\"dup\",\"email\":\"ks_dup@test.local\",\"password\":\"Pass1234!\"}}'")

sec("ĐƯA VỀ TRẠNG THÁI BAN ĐẦU")
stop()
start()
sh(f"curl -s $B/api/admin/users {ADM} | python3 -c 'import json,sys; d=json.load(sys.stdin); print(\"users:\", len(d), [(u[\"email\"],u[\"login_attempts\"],u[\"locked_until\"]) for u in d])'")
sh(f"curl -s $B/api/admin/orders {ADM} | python3 -c 'import json,sys; print(\"orders:\", len(json.load(sys.stdin)))'")
sh("curl -s $B/api/products | python3 -c 'import json,sys; print(\"products:\", len(json.load(sys.stdin)))'")
stop()
sh("lsof -ti tcp:3000 -sTCP:LISTEN || echo 'cổng 3000 trống'")
