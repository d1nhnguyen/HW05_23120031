#!/usr/bin/env python3
"""Kiểm chứng một lần chạy baseline (1 người dùng ảo) bằng file .jtl và dữ liệu thật trong backend.

Dùng:  python3 scripts/verify_baseline.py <file.jtl> [--loops 20] [--lockout-loops 60] [--show-order 7]

Phải chạy ngay sau khi JMeter kết thúc, khi backend còn đang bật (dữ liệu mất khi backend khởi động lại).

Vì chỉ có 1 thread và CSV đọc tuần tự, vòng thứ i dùng dòng thứ i của users.csv, search.csv và orders.csv.
Nhờ đó mỗi đơn hàng trong DB đối chiếu được với đúng một dòng CSV.

Các phép kiểm:
  B1  .jtl: mỗi bước 01-05 có đúng <loops> mẫu, 0 lỗi, mã 200
  B2  .jtl: nhánh đăng nhập sai có đúng <lockout-loops> mẫu, tất cả success=true,
      hai lượt đầu qua 20 tài khoản trả 401, các lượt sau trả 403
  B3  DB: số đơn hàng bằng số lần checkout thành công trong .jtl
  B4  DB: từng đơn hàng có user_id, shipping_address, total_amount đúng với dòng CSV tương ứng
      (total_amount = price lấy từ API x quantity trong CSV)
  B5  DB: giỏ hàng của từng tài khoản đã chạy có đúng 1 dòng, với id, name, price, quantity đúng
  B6  DB: 20 tài khoản nhánh đăng nhập sai đều đang bị khóa; không tài khoản luồng chính nào bị khóa

Mã thoát: 0 nếu mọi phép kiểm đạt, 1 nếu có phép kiểm không đạt.
"""
import argparse
import collections
import csv
import json
import os
import statistics
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
BASE = "http://localhost:3000"
STEPS = [
    "01 POST /api/login",
    "02 GET /api/products?search=",
    "03 GET /api/products/{id}",
    "04 POST /api/cart",
    "05 POST /api/checkout",
]
LOCK = "01x POST /api/login (sai mật khẩu)"
failures = []


def call(method, path, body=None, token=None):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            status, raw = resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read().decode("utf-8", "replace")
    try:
        return status, json.loads(raw)
    except ValueError:
        return status, raw


def read_csv(name):
    with open(os.path.join(DATA, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check(code, ok, summary, details=()):
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {code}: {summary}")
    for d in list(details)[:10]:
        print(f"         {d}")
    if not ok:
        failures.append(code)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jtl")
    ap.add_argument("--loops", type=int, default=20)
    ap.add_argument("--lockout-loops", type=int, default=60)
    ap.add_argument("--show-order", type=int, default=7, help="đơn hàng trình bày chi tiết (số thứ tự vòng, từ 1)")
    args = ap.parse_args()

    with open(args.jtl, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    users, orders, locks = read_csv("users.csv"), read_csv("orders.csv"), read_csv("lockout_users.csv")

    # ---- .jtl ----
    by_label = collections.defaultdict(list)
    for r in rows:
        by_label[r["label"]].append(r)
    start = min(int(r["timeStamp"]) for r in rows)
    end = max(int(r["timeStamp"]) + int(r["elapsed"]) for r in rows)
    print(f"File: {os.path.relpath(args.jtl, ROOT)}")
    print(f"Tổng số mẫu: {len(rows)}; thời lượng: {(end - start) / 1000:.1f} giây\n")
    print(f"  {'nhãn':<38}{'mẫu':>5}{'lỗi':>5}  {'mã trả về':<22}{'TB ms':>7}{'min':>5}{'max':>5}")
    for label in STEPS + [LOCK] + sorted(set(by_label) - set(STEPS) - {LOCK}):
        rs = by_label.get(label, [])
        if not rs:
            print(f"  {label:<38}{0:>5}")
            continue
        el = [int(r["elapsed"]) for r in rs]
        codes = dict(sorted(collections.Counter(r["responseCode"] for r in rs).items()))
        errs = sum(r["success"] != "true" for r in rs)
        print(f"  {label:<38}{len(rs):>5}{errs:>5}  {str(codes):<22}{statistics.mean(el):>7.1f}{min(el):>5}{max(el):>5}")
    print()

    bad = []
    for label in STEPS:
        rs = by_label.get(label, [])
        if len(rs) != args.loops or any(r["success"] != "true" or r["responseCode"] != "200" for r in rs):
            bad.append(f"{label}: {len(rs)} mẫu, {sum(r['success'] != 'true' for r in rs)} lỗi")
    check("B1", not bad, f"mỗi bước 01-05 có đúng {args.loops} mẫu, 0 lỗi, mã 200", bad)

    lk = sorted(by_label.get(LOCK, []), key=lambda r: int(r["timeStamp"]))
    first = [r["responseCode"] for r in lk[: 2 * len(locks)]]
    rest = [r["responseCode"] for r in lk[2 * len(locks):]]
    ok = (len(lk) == args.lockout_loops and all(r["success"] == "true" for r in lk)
          and set(first) <= {"401"} and set(rest) <= {"403"})
    check("B2", ok,
          f"nhánh đăng nhập sai: {len(lk)} mẫu, {sum(r['success'] == 'true' for r in lk)} success=true; "
          f"{len(first)} mẫu đầu (2 lượt qua {len(locks)} tài khoản): {dict(collections.Counter(first))}; "
          f"{len(rest)} mẫu sau: {dict(collections.Counter(rest))}")

    # ---- DB ----
    _, login = call("POST", "/api/login", {"email": "admin@eshop.com", "password": "Admin123!"})
    admin = login["token"]
    _, db_users = call("GET", "/api/admin/users", token=admin)
    _, db_orders = call("GET", "/api/admin/orders", token=admin)
    db_orders = sorted(db_orders, key=lambda o: o["id"])
    id_of = {u["email"]: u["id"] for u in db_users}

    ok_checkouts = sum(r["success"] == "true" for r in by_label.get(STEPS[4], []))
    check("B3", len(db_orders) == ok_checkouts,
          f"đơn hàng trong DB: {len(db_orders)}; checkout thành công trong .jtl: {ok_checkouts}")

    bad, expected = [], []
    for i in range(min(args.loops, len(db_orders))):
        u, o, d = users[i], orders[i], db_orders[i]
        _, p = call("GET", f"/api/products/{o['product_id']}")
        price = int(p["price"])
        exp = {"user_id": id_of[u["email"]], "shipping_address": o["shipping_address"],
               "total_amount": price * int(o["quantity"])}
        expected.append((u, o, p, exp, d))
        diffs = [f"{k}: DB={d[k]!r}, mong đợi={v!r}" for k, v in exp.items() if d[k] != v]
        if diffs:
            bad.append(f"đơn {d['id']} (vòng {i + 1}): " + "; ".join(diffs))
    check("B4", not bad and len(db_orders) == args.loops,
          f"{len(expected) - len(bad)}/{len(expected)} đơn hàng có user_id, shipping_address, total_amount đúng với dòng CSV tương ứng", bad)

    bad = []
    for i, (u, o, p, exp, d) in enumerate(expected):
        _, lg = call("POST", "/api/login", {"email": u["email"], "password": u["password"]})
        _, cart = call("GET", "/api/cart", token=lg["token"])
        want = [{"id": int(o["product_id"]), "name": p["name"], "price": int(p["price"]), "quantity": int(o["quantity"])}]
        if cart != want:
            bad.append(f"vòng {i + 1} ({u['email']}): giỏ={json.dumps(cart, ensure_ascii=False)[:120]}")
    check("B5", not bad, f"{len(expected) - len(bad)}/{len(expected)} giỏ hàng có đúng 1 dòng với id, name, price (kiểu số), quantity đúng", bad)

    _, db_users = call("GET", "/api/admin/users", token=admin)
    by_email = {u["email"]: u for u in db_users}
    locked = [e["email"] for e in locks if by_email[e["email"]]["locked_until"]]
    attempts = collections.Counter(by_email[e["email"]]["login_attempts"] for e in locks)
    main_locked = [u["email"] for u in db_users if "user" in u["email"] and u["email"].startswith("hw05_")
                   and (u["locked_until"] or u["login_attempts"])]
    check("B6", len(locked) == len(locks) and not main_locked,
          f"{len(locked)}/{len(locks)} tài khoản nhánh đăng nhập sai đang bị khóa, login_attempts: {dict(attempts)}; "
          f"tài khoản luồng chính bị khóa hoặc có bộ đếm khác 0: {len(main_locked)}", main_locked)

    # ---- Chi tiết một đơn ----
    k = args.show_order
    if 1 <= k <= len(expected):
        u, o, p, exp, d = expected[k - 1]
        print(f"\nChi tiết vòng {k}:")
        print(f"  users.csv  dòng {k + 1}: {u['email']},{u['password']}")
        print(f"  orders.csv dòng {k + 1}: {o['product_id']},{o['quantity']},{o['shipping_address']}")
        print(f"  GET /api/products/{o['product_id']}: name={p['name']!r}, price={p['price']!r} (kiểu {type(p['price']).__name__})")
        print(f"  mong đợi: user_id={exp['user_id']}, total_amount={int(p['price'])} x {o['quantity']} = {exp['total_amount']}")
        print(f"  đơn hàng trong DB: {json.dumps(d, ensure_ascii=False)}")

    print()
    if failures:
        print(f"KẾT QUẢ: KHÔNG ĐẠT ({', '.join(failures)})")
        return 1
    print("KẾT QUẢ: mọi phép kiểm đều đạt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
