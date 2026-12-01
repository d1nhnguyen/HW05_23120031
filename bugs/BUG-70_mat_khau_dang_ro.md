<!-- Bản nháp issue cho repo d1nhnguyen/eshop-sut. Đã đối chiếu với 115 issue có sẵn ngày 01/12/2026: chưa có issue nào về nội dung này. Sinh viên tự tạo issue bằng tay. -->

**Tiêu đề:** [API] [BUG-70] [SEC-01] Mật khẩu được lưu và trả về ở dạng rõ: response của POST /api/login chứa trường password

**Nhãn:** `HW05` (repo `d1nhnguyen/eshop-sut` chưa có nhãn này; cần tạo trước), `bug`

**Người báo:** 23120031 · **Ngày:** 2026-12-01 · **Thành phần:** Backend – `POST /api/login`, bảng `users` · **Mức độ / Ưu tiên:** Major / Cao · **Tái hiện được:** Luôn luôn

**Loại:** Lỗi bảo mật · **Yêu cầu liên quan:** SEC-01 (mục 9 README của SUT)

## Môi trường

| | |
|---|---|
| SUT | EShop backend (`eshop-sut-main/backend`), bật bằng `node server.js`, cổng 3000 |
| Phiên bản SUT | `d1nhnguyen/eshop-sut`, commit `85af3ba` (bản `eshop-sut-main` chạy local; `backend/server.js` và `backend/database.js` trùng từng byte với commit này: blob `34f55a2` và `bd11e99`) |
| Node.js | v22.23.4 (express ^5.2.1, sqlite3 ^6.0.1, jsonwebtoken ^9.0.3) |
| Hệ điều hành | Ubuntu 24.04.5 LTS, kernel 7.0.0-44, máy `home` (Dell Latitude 3520) |
| Dữ liệu | Backend vừa khởi động lại: 2 user, 5 sản phẩm, 0 đơn hàng |
| Công cụ | `curl` trên chính máy chạy backend |

## Các bước tái hiện

1. Đăng ký tài khoản `bug70@test.local` / `Bug12345!`.
2. Đăng nhập:
   ```
   curl -s -X POST http://localhost:3000/api/login -H 'Content-Type: application/json' -d '{"email":"bug70@test.local","password":"Bug12345!"}'
   ```
3. Đọc trường `user.password` trong response.

## Kết quả mong đợi

Trích nguyên văn README của SUT, bảng Yêu cầu Bảo mật:

> | SEC-01 | Mật khẩu **không** được lưu dưới dạng plaintext. |

Response của đăng nhập không được chứa mật khẩu, và giá trị lưu trong CSDL phải là dạng đã băm.

## Kết quả thực tế

```
{"message":"Login successful","token":"eyJ...","user":{"id":3,"name":"Bug 70","email":"bug70@test.local","password":"Bug12345!","role":"user","login_attempts":0,"locked_until":null,"reset_token":null,"shipping_address":null,"phone":null}}
[HTTP 200]
```

Trường `user.password` đúng bằng mật khẩu vừa gõ. Giá trị trong cột `password` của bảng `users` cũng ở dạng rõ: nó đọc được trực tiếp qua lỗi SQL injection ở BUG-71 (`admin@eshop.com` → `Admin123!`). Response còn trả cả `reset_token`, `login_attempts`, `locked_until`.

## Mức độ nghiêm trọng

**Major / Cao.** Vi phạm trực tiếp SEC-01. Mật khẩu dạng rõ đi qua mạng trong mỗi lần đăng nhập và nằm trong CSDL; kết hợp với BUG-71, người không đăng nhập đọc được mật khẩu của mọi tài khoản, kể cả admin. Chưa xếp "nghiêm trọng" riêng cho lỗi này vì tự nó chỉ trả mật khẩu cho chính người vừa nhập đúng mật khẩu.

## Bằng chứng

- Lệnh và output đầy đủ của lần tái hiện ngày 01/12/2026: [`evidence/bugs/BUG-70_mat_khau_dang_ro.log`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/evidence/bugs/BUG-70_mat_khau_dang_ro.log) (lần đó dùng tài khoản `bug02@test.local`; ảnh chụp ngày 02/12 dùng `bug70@test.local`, kết quả như nhau)
- Script tái hiện: [`scripts/bugs/tai_hien.sh`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/scripts/bugs/tai_hien.sh)
- Lần quan sát đầu tiên (30/11/2026): [`report/01_khao_sat_endpoint.md`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/01_khao_sat_endpoint.md), mục 1.1.

## Ảnh cần đính kèm (sinh viên tự chụp)

Ảnh sinh viên đã chụp ngày 02/12/2026, kéo vào issue theo thứ tự: `evidence/bugs/BUG-70_01_login_tra_mat_khau.png`. Danh sách dưới đây là gợi ý ban đầu.

1. Terminal: lệnh đăng nhập và response có `"password":"Bug12345!"`.
2. (Tùy chọn) Tab Network của trình duyệt khi đăng nhập ở frontend web, phần Response của `/api/login`.
