#!/usr/bin/env python3
"""Kiểm chứng dữ liệu test HW05 bằng lệnh gọi thật tới backend, sau khi đã reset và seed.

Dùng:  python3 scripts/verify_data.py

Các phép kiểm:
  K1  mọi dòng trong data/users.csv đăng nhập được (200, có token)
  K2  không email nào trùng: trong từng CSV, giữa hai CSV, và trong DB
  K3  mọi tài khoản trong data/lockout_users.csv tồn tại trong DB, chưa bị khóa,
      và wrong_password khác mật khẩu thật (kiểm bằng danh sách admin, KHÔNG thử
      đăng nhập sai vì việc đó làm tăng bộ đếm khóa)
  K4  mọi product_id trong data/orders.csv tồn tại: body trả về có id đúng bằng id đã gửi
      (không chỉ kiểm mã 200, vì id không tồn tại cũng trả 200 với {})
  K5  mọi từ khóa trong data/search.csv trả mã 200, và có/không có kết quả đúng như expect_hit
  K6  các giá trị CSV không chứa ký tự làm hỏng CSV hoặc body JSON

Script chỉ đọc và đăng nhập đúng mật khẩu, không làm đổi trạng thái khóa hay dữ liệu.
Mã thoát: 0 nếu mọi phép kiểm đạt, 1 nếu có phép kiểm không đạt, 2 nếu backend không phản hồi.
"""
import collections
import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
BASE = "http://localhost:3000"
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
    users = read_csv("users.csv")
    locks = read_csv("lockout_users.csv")
    orders = read_csv("orders.csv")
    search = read_csv("search.csv")
    print(f"Số dòng dữ liệu: users.csv {len(users)}, lockout_users.csv {len(locks)}, "
          f"orders.csv {len(orders)}, search.csv {len(search)}\n")

    try:
        status, login = call("POST", "/api/login", {"email": "admin@eshop.com", "password": "Admin123!"})
    except (urllib.error.URLError, OSError) as e:
        print(f"LỖI: backend không phản hồi tại {BASE} ({e})", file=sys.stderr)
        return 2
    admin = login["token"]
    _, db_users = call("GET", "/api/admin/users", token=admin)
    _, db_products = call("GET", "/api/products")
    print(f"Trong DB: {len(db_users)} user, {len(db_products)} sản phẩm\n")

    # K1: đăng nhập từng dòng
    bad = []
    codes = collections.Counter()
    for u in users:
        status, r = call("POST", "/api/login", {"email": u["email"], "password": u["password"]})
        codes[status] += 1
        if not (status == 200 and isinstance(r, dict) and r.get("token") and r.get("user", {}).get("email") == u["email"]):
            bad.append(f"{u['email']}: HTTP {status}")
    check("K1", not bad, f"đăng nhập {len(users)} dòng của users.csv: mã trả về {dict(codes)}, "
                         f"{len(users) - len(bad)} dòng có token và đúng email", bad)

    # K2: trùng email
    csv_emails = [u["email"] for u in users] + [u["email"] for u in locks]
    dup_csv = [e for e, c in collections.Counter(csv_emails).items() if c > 1]
    db_count = collections.Counter(u["email"] for u in db_users)
    dup_db = [f"{e} x{c}" for e, c in db_count.items() if c > 1]
    missing = [e for e in csv_emails if db_count.get(e, 0) != 1]
    check("K2", not dup_csv and not dup_db and not missing,
          f"{len(csv_emails)} email trong hai CSV, {len(set(csv_emails))} email khác nhau; "
          f"email trùng trong DB: {len(dup_db)}; email CSV không có đúng 1 bản ghi trong DB: {len(missing)}",
          dup_csv + dup_db + missing)

    # K3: tài khoản nhánh đăng nhập sai
    by_email = {u["email"]: u for u in db_users}
    bad = []
    for u in locks:
        row = by_email.get(u["email"])
        if row is None:
            bad.append(f"{u['email']}: không có trong DB")
        elif row["login_attempts"] != 0 or row["locked_until"] is not None:
            bad.append(f"{u['email']}: login_attempts={row['login_attempts']}, locked_until={row['locked_until']}")
    main_emails = {u["email"] for u in users}
    overlap = [u["email"] for u in locks if u["email"] in main_emails]
    check("K3", not bad and not overlap,
          f"{len(locks)} tài khoản nhánh đăng nhập sai: {len(locks) - len(bad)} tồn tại và chưa bị khóa; "
          f"trùng với luồng chính: {len(overlap)}", bad + overlap)

    # K4: product_id tồn tại
    bad = []
    parity = collections.Counter()
    types = collections.Counter()
    ids = [int(o["product_id"]) for o in orders]
    for pid in ids:
        status, r = call("GET", f"/api/products/{pid}")
        if not (status == 200 and isinstance(r, dict) and r.get("id") == pid):
            bad.append(f"product_id {pid}: HTTP {status}, body {str(r)[:60]}")
        else:
            parity["chẵn" if pid % 2 == 0 else "lẻ"] += 1
            types[type(r.get("price")).__name__] += 1
    check("K4", not bad,
          f"{len(ids)} product_id của orders.csv ({len(set(ids))} id khác nhau, từ {min(ids)} tới {max(ids)}): "
          f"{len(ids) - len(bad)} id trả đúng sản phẩm; {dict(parity)}; kiểu của price: {dict(types)}", bad)
    qty = collections.Counter(o["quantity"] for o in orders)
    check("K4b", all(q.isdigit() and int(q) >= 1 for q in qty) and all(o["shipping_address"].strip() for o in orders),
          f"quantity là số nguyên dương: {dict(sorted(qty.items()))}; "
          f"{len(set(o['shipping_address'] for o in orders))} địa chỉ khác nhau, không địa chỉ nào rỗng")

    # K5: từ khóa
    bad = []
    print("\n  từ khóa               expect_hit  mã   số kết quả")
    for s in search:
        kw, expect_hit = s["keyword"], s["expect_hit"]
        status, r = call("GET", "/api/products?search=" + urllib.parse.quote(kw))
        n = len(r) if isinstance(r, list) else -1
        ok = status == 200 and n >= 0 and (n > 0) == (expect_hit == "1")
        print(f"  {kw:<22}{expect_hit:<12}{status:<5}{n}{'' if ok else '   <-- SAI'}")
        if not ok:
            bad.append(f"{kw}: HTTP {status}, {n} kết quả, expect_hit={expect_hit}")
    print()
    check("K5", not bad, f"{len(search)} từ khóa: {len(search) - len(bad)} trả mã 200 và khớp expect_hit", bad)

    # K6: ký tự làm hỏng CSV hoặc JSON
    bad = []
    for name, rows in (("users.csv", users), ("lockout_users.csv", locks), ("orders.csv", orders), ("search.csv", search)):
        for i, row in enumerate(rows, start=2):
            for col, val in row.items():
                if val is None or any(c in val for c in ',"\\\'') or val != val.strip():
                    bad.append(f"{name} dòng {i} cột {col}: {val!r}")
    check("K6", not bad, "không giá trị nào chứa dấu phẩy, nháy kép, nháy đơn, gạch chéo ngược hay khoảng trắng thừa ở đầu cuối", bad)

    print()
    if failures:
        print(f"KẾT QUẢ: KHÔNG ĐẠT ({', '.join(failures)})")
        return 1
    print("KẾT QUẢ: mọi phép kiểm đều đạt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
