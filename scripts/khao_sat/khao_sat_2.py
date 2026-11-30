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
sec("BỔ SUNG A. Body sai định dạng ở /api/login")
sh(f"curl -s -o /dev/null -X POST $B/api/login {JH} -d '{{\"email\":\"test@eshop.com\"' -w 'HTTP %{{http_code}}, Content-Type: %{{content_type}}\\n'")
sh(f"curl -s -o /dev/null -X POST $B/api/login -d 'email=test@eshop.com&password=Test1234!' -w 'HTTP %{{http_code}}, Content-Type: %{{content_type}}\\n'")
sh(f"curl -s -X POST $B/api/login -d 'email=test@eshop.com&password=Test1234!' | grep -o 'TypeError[^<]*<br>[^<]*' | head -1")

sec("BỔ SUNG B. Tìm kiếm: mã hóa URL và hoa/thường có dấu")
sh("curl -s \"$B/api/products?search=Bàn phím\" -o /dev/null -w 'HTTP %{http_code}\\n'; echo \"curl exit code: $?\"")
curl("\"$B/api/products?search=Bàn\"")
curl("-G $B/api/products --data-urlencode 'search=BÀN PHÍM'")
curl("-G $B/api/products --data-urlencode 'search=BàN PHíM'")
curl("-G $B/api/products --data-urlencode 'search=phím cơ'")
curl("-G $B/api/products --data-urlencode 'search=cao cấp'")

sec("BỔ SUNG C. Đối chứng tăng RSS: 3000 GET so với 3000 POST /api/cart")
login("test@eshop.com", "Test1234!", "TOKEN")
out("# RSS lúc mới bật:"); rss()
sh("for i in $(seq 1 3000); do curl -s -o /dev/null $B/api/products/1; done; echo done 3000 GET /api/products/1")
out("# RSS sau 3000 GET:"); rss()
sh("for i in $(seq 1 3000); do curl -s -o /dev/null $B/api/products/1; done; echo done 3000 GET /api/products/1 lan 2")
out("# RSS sau 6000 GET:"); rss()
CART = "for i in $(seq 1 3000); do curl -s -o /dev/null -X POST $B/api/cart -H 'Content-Type: application/json' -H \"Authorization: Bearer $TOKEN\" -d '{\"product_id\":1,\"quantity\":1,\"name\":\"iPhone 15 Pro Max\",\"price\":30000000}'; done; echo done 3000 POST /api/cart"
sh(CART); out("# RSS sau 3000 POST cart:"); rss()
sh(CART); out("# RSS sau 6000 POST cart:"); rss()
sh(f"curl -s $B/api/cart {AUTH} -o /dev/null -w 'GET /api/cart: HTTP %{{http_code}}, %{{size_download}} byte, %{{time_total}}s\\n'")

sec("BỔ SUNG D. Sai mật khẩu sau khi hết khóa")
curl(f"-X POST $B/api/register {JH} -d '{{\"name\":\"ks_lock3\",\"email\":\"ks_lock3@test.local\",\"password\":\"Pass1234!\"}}'")
login("admin@eshop.com", "Admin123!", "ADMIN")
ST = f"curl -s $B/api/admin/users {ADM} | python3 -c 'import json,sys; [print(u[\"email\"], \"login_attempts=\",u[\"login_attempts\"], \"locked_until=\",u[\"locked_until\"]) for u in json.load(sys.stdin) if u[\"email\"].startswith(\"ks_lock\")]'; date -u +'now(UTC)= %Y-%m-%dT%H:%M:%SZ'"
BAD = f"-X POST $B/api/login {JH} -d '{{\"email\":\"ks_lock3@test.local\",\"password\":\"SAI\"}}'"
OK = BAD.replace("SAI", "Pass1234!")
curl(BAD); curl(BAD); sh(ST)
t = time.time()
time.sleep(185)
out(f"# {time.time()-t:.0f}s sau khi bị khóa: sai mật khẩu thêm 1 lần")
curl(BAD); sh(ST)
out("# đăng nhập đúng ngay sau đó")
curl(OK, limit=120)

sec("ĐƯA VỀ TRẠNG THÁI BAN ĐẦU")
stop(); start()
sh(f"curl -s $B/api/admin/users {ADM} | python3 -c 'import json,sys; d=json.load(sys.stdin); print(\"users:\", len(d), [(u[\"email\"],u[\"login_attempts\"],u[\"locked_until\"]) for u in d])'")
sh(f"curl -s $B/api/admin/orders {ADM} | python3 -c 'import json,sys; print(\"orders:\", len(json.load(sys.stdin)))'")
sh("curl -s $B/api/products | python3 -c 'import json,sys; print(\"products:\", len(json.load(sys.stdin)))'")
stop()
sh("lsof -ti tcp:3000 -sTCP:LISTEN || echo 'cổng 3000 trống'")
