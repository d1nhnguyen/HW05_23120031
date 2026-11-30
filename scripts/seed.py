#!/usr/bin/env python3
"""Nạp dữ liệu test cho HW05 vào backend EShop và sinh các file CSV cho JMeter.

Dùng:  python3 scripts/seed.py N
       N = số tài khoản cho luồng chính (mỗi người dùng ảo một tài khoản).

Việc script làm, theo đúng thứ tự (tuần tự, không song song, để id không đổi giữa các lần chạy):
  1. Kiểm tra backend đang ở trạng thái gốc; nếu không thì dừng và báo lỗi.
  2. Đăng ký N tài khoản luồng chính        -> data/users.csv
  3. Đăng ký tài khoản nhánh đăng nhập sai  -> data/lockout_users.csv
  4. Nạp thêm sản phẩm qua POST /api/products; lấy id từ response
  5. Sinh dữ liệu đặt hàng từ các id thật   -> data/orders.csv

data/search.csv được viết tay và script này không đụng tới.

Mã thoát: 0 thành công; 2 backend không phản hồi; 3 backend không ở trạng thái gốc
(đã seed rồi mà chưa reset); 4 một lệnh gọi API trả kết quả ngoài mong đợi.

Chỉ dùng thư viện chuẩn của Python.
"""
import argparse
import csv
import json
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")

ADMIN = {"email": "admin@eshop.com", "password": "Admin123!"}
SEED_PRODUCTS = 5          # số sản phẩm gốc do backend tự nạp khi bật
USER_PREFIX = "hw05_"      # mọi tài khoản do script tạo đều mang tiền tố này
WRONG_PASSWORD = "SaiMatKhau!"
ORDER_ROWS = 97            # 97 dòng đơn hàng và 23 từ khóa: hai số không có ước chung

# 8 loại hàng x 5 hãng x 5 mẫu = 200 sản phẩm. Danh sách cố định, không ngẫu nhiên.
# Tên không chứa dấu nháy đơn (gây lỗi 500 ở tìm kiếm), dấu phẩy, nháy kép hay dấu gạch chéo ngược.
# Chữ đầu của loại hàng luôn viết hoa: data/search.csv dựa vào điều này.
# (loại hàng, category_id, giá gốc, [(hãng, [5 mẫu])...])
CATALOG = [
    ("Điện thoại", 1, 5_000_000, [
        ("Samsung", ["Galaxy A15", "Galaxy A25", "Galaxy A55", "Galaxy S23 FE", "Galaxy S24 FE"]),
        ("iPhone", ["13", "14", "14 Plus", "15 Plus", "15 Pro"]),
        ("Xiaomi", ["Redmi 13", "Redmi Note 13", "Redmi Note 13 Pro", "Poco X6", "Poco F6"]),
        ("OPPO", ["A18", "A58", "Reno11", "Reno11 Pro", "Find X7"]),
        ("Vivo", ["Y17s", "Y36", "V29e", "V30", "X100"]),
    ]),
    ("Laptop", 2, 14_000_000, [
        ("Dell", ["Inspiron 3520", "Inspiron 5430", "Vostro 3430", "Latitude 3540", "XPS 13"]),
        ("HP", ["Pavilion 14", "Pavilion 15", "Victus 15", "Envy x360", "ProBook 440"]),
        ("Lenovo", ["IdeaPad Slim 3", "IdeaPad Slim 5", "ThinkPad E14", "ThinkBook 14", "Legion 5"]),
        ("Asus", ["Vivobook 15", "Vivobook Go 14", "Zenbook 14", "TUF Gaming F15", "ROG Strix G16"]),
        ("Acer", ["Aspire 3", "Aspire 5", "Swift Go 14", "Nitro V", "Predator Helios"]),
    ]),
    ("Tai nghe", 3, 900_000, [
        ("Sony", ["WH-CH520", "WH-CH720N", "WH-1000XM4", "WH-1000XM5", "WF-C700N"]),
        ("JBL", ["Tune 520BT", "Tune 770NC", "Live 670NC", "Wave Beam", "Tour One M2"]),
        ("Sennheiser", ["HD 350BT", "HD 450BT", "Accentum", "Momentum 4", "CX Plus"]),
        ("Anker", ["Soundcore Q20i", "Soundcore Q30", "Soundcore Q45", "Soundcore P40i", "Soundcore Liberty 4"]),
        ("Samsung", ["Galaxy Buds FE", "Galaxy Buds2", "Galaxy Buds2 Pro", "Galaxy Buds3", "Galaxy Buds3 Pro"]),
    ]),
    ("Bàn phím cơ", 3, 1_200_000, [
        ("Keychron", ["K2", "K6", "K8 Pro", "V1", "Q3"]),
        ("Akko", ["3068B", "3084B", "3098B", "5075B", "MOD 007"]),
        ("Logitech", ["G413 SE", "G512", "G715", "G915 TKL", "MX Mechanical"]),
        ("Razer", ["BlackWidow V3", "BlackWidow V4", "Huntsman Mini", "Huntsman V2", "Ornata V3"]),
        ("Corsair", ["K55 Core", "K60 Pro", "K65 Plus", "K70 Core", "K100"]),
    ]),
    ("Chuột không dây", 3, 300_000, [
        ("Logitech", ["M185", "M331", "M650", "MX Anywhere 3S", "MX Master 3S"]),
        ("Razer", ["Orochi V2", "Basilisk X", "DeathAdder V3", "Viper V3", "Pro Click Mini"]),
        ("Microsoft", ["Mobile 1850", "Bluetooth Mouse", "Modern Mobile", "Arc Mouse", "Surface Mouse"]),
        ("Xiaomi", ["Mi Dual Mode", "Mi Silent", "Mi Lite", "Mi Portable 2", "Mi Wireless 3"]),
        ("Dell", ["WM126", "MS3320W", "MS5120W", "MS7421W", "MS900"]),
    ]),
    ("Màn hình", 3, 3_000_000, [
        ("Dell", ["SE2422H", "P2422H", "S2721QS", "U2424H", "U2723QE"]),
        ("LG", ["24MR400", "27MR400", "27GS75Q", "27UP850", "34WR50QC"]),
        ("Samsung", ["Essential S3", "ViewFinity S6", "Odyssey G3", "Odyssey G5", "Smart Monitor M7"]),
        ("Asus", ["VA24EHF", "VY249HF", "TUF VG249Q3A", "ProArt PA248QV", "ProArt PA278CV"]),
        ("ViewSonic", ["VA2432-H", "VA2732-H", "VX2428", "VX2758A", "VP2456"]),
    ]),
    ("Máy tính bảng", 1, 4_000_000, [
        ("Samsung", ["Galaxy Tab A9", "Galaxy Tab A9 Plus", "Galaxy Tab S9 FE", "Galaxy Tab S9", "Galaxy Tab S9 Ultra"]),
        ("iPad", ["Gen 9", "Gen 10", "mini 6", "Air 5", "Pro 11"]),
        ("Xiaomi", ["Redmi Pad SE", "Redmi Pad Pro", "Pad 6", "Pad 6S Pro", "Poco Pad"]),
        ("Lenovo", ["Tab M9", "Tab M10", "Tab M11", "Tab P11", "Tab P12"]),
        ("Huawei", ["MatePad SE", "MatePad 11", "MatePad 11.5", "MatePad Air", "MatePad Pro"]),
    ]),
    ("Sạc dự phòng", 3, 250_000, [
        ("Anker", ["PowerCore 10000", "PowerCore 20000", "Nano 10000", "MagGo 6600", "Prime 20000"]),
        ("Xiaomi", ["Redmi 10000", "Redmi 20000", "Mi 3 10000", "Mi 3 20000", "Mi 4i 20000"]),
        ("Samsung", ["EB-P3400", "EB-P4520", "EB-P5300", "EB-U2510", "EB-U3300"]),
        ("Baseus", ["Bipow 10000", "Bipow 20000", "Adaman 10000", "Adaman 20000", "Blade 20000"]),
        ("Ugreen", ["PB178 10000", "PB202 20000", "PB205 25000", "Nexode 12000", "Nexode 20000"]),
    ]),
]

# 20 địa chỉ viết tay. Không có dấu phẩy (để CSV không cần bật quoted data),
# không có nháy kép hay gạch chéo ngược (để không làm hỏng body JSON).
ADDRESSES = [
    "12 Lê Lợi - Phường Bến Nghé - Quận 1 - TP.HCM",
    "227 Nguyễn Văn Cừ - Phường 4 - Quận 5 - TP.HCM",
    "45 Điện Biên Phủ - Phường 15 - Quận Bình Thạnh - TP.HCM",
    "88 Võ Văn Ngân - Phường Bình Thọ - TP Thủ Đức - TP.HCM",
    "19 Phan Xích Long - Phường 2 - Quận Phú Nhuận - TP.HCM",
    "302 Cách Mạng Tháng Tám - Phường 10 - Quận 3 - TP.HCM",
    "76 Trường Chinh - Phường Tân Hưng Thuận - Quận 12 - TP.HCM",
    "5 Hoàng Diệu - Phường 13 - Quận 4 - TP.HCM",
    "131 Tô Hiến Thành - Phường 13 - Quận 10 - TP.HCM",
    "64 Lũy Bán Bích - Phường Tân Thới Hòa - Quận Tân Phú - TP.HCM",
    "36 Tràng Tiền - Phường Tràng Tiền - Quận Hoàn Kiếm - Hà Nội",
    "144 Xuân Thủy - Phường Dịch Vọng Hậu - Quận Cầu Giấy - Hà Nội",
    "58 Giải Phóng - Phường Đồng Tâm - Quận Hai Bà Trưng - Hà Nội",
    "210 Nguyễn Văn Linh - Phường Vĩnh Trung - Quận Thanh Khê - Đà Nẵng",
    "17 Bạch Đằng - Phường Hải Châu 1 - Quận Hải Châu - Đà Nẵng",
    "93 Trần Hưng Đạo - Phường An Cư - Quận Ninh Kiều - Cần Thơ",
    "28 Lê Hồng Phong - Phường Phước Hải - TP Nha Trang - Khánh Hòa",
    "7 Phạm Ngũ Lão - Phường Hiệp Thành - TP Thủ Dầu Một - Bình Dương",
    "150 Đồng Khởi - Phường Tân Hiệp - TP Biên Hòa - Đồng Nai",
    "41 Hùng Vương - Phường Phú Nhuận - TP Huế - Thừa Thiên Huế",
]


class ApiError(Exception):
    pass


def call(base, method, path, body=None, token=None):
    """Gọi API, trả (mã trạng thái, body đã parse JSON hoặc chuỗi thô)."""
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method)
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


def expect(cond, message):
    if not cond:
        raise ApiError(message)


def product_list():
    """200 sản phẩm theo thứ tự cố định."""
    items = []
    for kind, category_id, base_price, brands in CATALOG:
        for b, (brand, models) in enumerate(brands):
            for m, model in enumerate(models):
                name = f"{kind} {brand} {model}"
                items.append({
                    "name": name,
                    "price": base_price + b * 350_000 + m * 150_000,
                    "description": f"{name} - dữ liệu test hiệu năng HW05",
                    "imageUrl": "https://placehold.co/300x300/png?text=HW05",
                    "category_id": category_id,
                })
    return items


def write_csv(filename, header, rows):
    path = os.path.join(DATA, filename)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"  ghi {os.path.relpath(path, ROOT)}: {len(rows)} dòng dữ liệu")


def main():
    ap = argparse.ArgumentParser(description="Nạp dữ liệu test HW05 và sinh CSV cho JMeter.")
    ap.add_argument("n", type=int, metavar="N", help="số tài khoản luồng chính")
    ap.add_argument("--lockout", type=int, default=20, help="số tài khoản nhánh đăng nhập sai (mặc định 20)")
    ap.add_argument("--base", default="http://localhost:3000", help="địa chỉ backend")
    args = ap.parse_args()
    if args.n < 1 or args.lockout < 0:
        ap.error("N phải >= 1 và --lockout phải >= 0")
    base = args.base.rstrip("/")
    products = product_list()
    names = [p["name"] for p in products]
    assert len(products) == 200 and len(set(names)) == 200, "danh mục phải có đúng 200 tên khác nhau"
    assert not any(c in n for n in names for c in "',\"\\"), "tên sản phẩm chứa ký tự cấm"
    assert not any(c in a for a in ADDRESSES for c in ",\"\\"), "địa chỉ chứa ký tự cấm"

    # 1. Backend phải đang chạy và ở trạng thái gốc
    try:
        status, existing = call(base, "GET", "/api/products")
    except (urllib.error.URLError, OSError) as e:
        print(f"LỖI: backend không phản hồi tại {base} ({e}). Chạy scripts/sut.sh start trước.", file=sys.stderr)
        return 2
    expect(status == 200 and isinstance(existing, list), f"GET /api/products trả {status}")
    status, login = call(base, "POST", "/api/login", ADMIN)
    expect(status == 200 and "token" in login, f"đăng nhập admin trả {status}")
    admin_token = login["token"]
    status, users = call(base, "GET", "/api/admin/users", token=admin_token)
    expect(status == 200 and isinstance(users, list), f"GET /api/admin/users trả {status}")
    seeded = [u["email"] for u in users if str(u.get("email", "")).startswith(USER_PREFIX)]
    if seeded or len(existing) != SEED_PRODUCTS:
        print(
            "LỖI: backend không ở trạng thái gốc, không seed.\n"
            f"  tài khoản {USER_PREFIX}* đã có: {len(seeded)}\n"
            f"  số sản phẩm: {len(existing)} (trạng thái gốc là {SEED_PRODUCTS})\n"
            "Đăng ký không chặn trùng email nên seed lần hai sẽ tạo bản ghi trùng.\n"
            "Chạy scripts/sut.sh reset rồi seed lại.",
            file=sys.stderr,
        )
        return 3
    seed_ids = [p["id"] for p in existing]

    # 2. Tài khoản luồng chính
    width = max(4, len(str(args.n)))
    user_rows = []
    for i in range(1, args.n + 1):
        email = f"{USER_PREFIX}user{i:0{width}d}@test.local"
        password = f"Hw05!Pw{i:0{width}d}"
        status, r = call(base, "POST", "/api/register", {"name": f"HW05 User {i:0{width}d}", "email": email, "password": password})
        expect(status == 200 and "id" in r, f"đăng ký {email} trả {status}: {r}")
        user_rows.append((email, password))
    print(f"đã đăng ký {len(user_rows)} tài khoản luồng chính")

    # 3. Tài khoản nhánh đăng nhập sai (mật khẩu thật khác wrong_password trong CSV)
    lock_rows = []
    for i in range(1, args.lockout + 1):
        email = f"{USER_PREFIX}lock{i:02d}@test.local"
        status, r = call(base, "POST", "/api/register", {"name": f"HW05 Lock {i:02d}", "email": email, "password": f"Hw05!Lk{i:02d}"})
        expect(status == 200 and "id" in r, f"đăng ký {email} trả {status}: {r}")
        lock_rows.append((email, WRONG_PASSWORD))
    print(f"đã đăng ký {len(lock_rows)} tài khoản nhánh đăng nhập sai")

    # 4. Sản phẩm: nạp tuần tự, id lấy từ response
    new_ids = []
    for p in products:
        status, r = call(base, "POST", "/api/products", p)
        expect(status == 200 and isinstance(r.get("id"), int), f"nạp sản phẩm {p['name']} trả {status}: {r}")
        new_ids.append(r["id"])
    print(f"đã nạp {len(new_ids)} sản phẩm, id {min(new_ids)}..{max(new_ids)}")

    # 5. Dữ liệu đặt hàng: rải đều trên toàn bộ id thật (5 gốc + 200 nạp thêm).
    # Bước nhảy 19 không có ước chung với 205 nên 97 dòng là 97 sản phẩm khác nhau,
    # gồm cả id chẵn (API trả price kiểu chuỗi) lẫn id lẻ (price kiểu số).
    all_ids = seed_ids + new_ids
    order_rows = []
    for i in range(ORDER_ROWS):
        order_rows.append((all_ids[(i * 19) % len(all_ids)], 1 + i % 3, ADDRESSES[i % len(ADDRESSES)]))

    os.makedirs(DATA, exist_ok=True)
    write_csv("users.csv", ("email", "password"), user_rows)
    write_csv("lockout_users.csv", ("email", "wrong_password"), lock_rows)
    write_csv("orders.csv", ("product_id", "quantity", "shipping_address"), order_rows)
    print("xong. data/search.csv là file viết tay, không bị thay đổi.")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ApiError as e:
        print(f"LỖI: {e}", file=sys.stderr)
        sys.exit(4)
