<!-- Bản nháp issue. Dán phần từ dòng "Tiêu đề" trở xuống vào GitHub; sinh viên tự tạo issue bằng tay. -->

**Tiêu đề:** [FR-01] Đăng ký cho phép trùng email: cùng một email tạo được hai tài khoản

**Loại:** Lỗi chức năng · **Yêu cầu liên quan:** FR-01

## Môi trường

| | |
|---|---|
| SUT | EShop backend (`eshop-sut-main/backend`), bật bằng `node server.js`, cổng 3000 |
| Phiên bản SUT | Bản phát cho môn học, không có lịch sử git nên không có mã commit. README của SUT ghi "Phiên bản: 2.0 — Cập nhật: 2026-05-14"; `backend/package.json` ghi `1.0.0`. SHA-256 của `backend/server.js`: `47573ce5a6bf9a894748d2bb56cc8d1659ad7acd033fdd6db6b3e4d9473eb487` |
| Node.js | v22.23.4 (express ^5.2.1, sqlite3 ^6.0.1, jsonwebtoken ^9.0.3) |
| Hệ điều hành | Ubuntu 24.04.5 LTS, kernel 7.0.0-44, máy `home` (Dell Latitude 3520) |
| Dữ liệu | Backend vừa khởi động lại: 2 user, 5 sản phẩm, 0 đơn hàng |
| Công cụ | `curl` trên chính máy chạy backend |

## Các bước tái hiện

1. Gửi hai lần, chỉ khác trường `name`:
   ```
   curl -s -X POST http://localhost:3000/api/register -H 'Content-Type: application/json' -d '{"name":"Bug08 lan 1","email":"bug08@test.local","password":"Bug12345!"}'
   curl -s -X POST http://localhost:3000/api/register -H 'Content-Type: application/json' -d '{"name":"Bug08 lan 2","email":"bug08@test.local","password":"Bug12345!"}'
   ```
2. Xem danh sách người dùng qua `GET /api/admin/users` (token admin).

## Kết quả mong đợi

Trích nguyên văn README của SUT, FR-01:

> - Email phải có định dạng hợp lệ (`user@domain.com`) và là duy nhất trong hệ thống.

Lần đăng ký thứ hai phải bị từ chối.

## Kết quả thực tế

```
{"message":"User registered successfully","id":8}
[HTTP 200]
{"message":"User registered successfully","id":9}
[HTTP 200]

    8 bug08@test.local login_attempts= 0 locked_until= None
    9 bug08@test.local login_attempts= 0 locked_until= None
```

Hai bản ghi, id 8 và 9, cùng email.

## Mức độ nghiêm trọng

**Trung bình.** Vi phạm trực tiếp FR-01. Hai tài khoản cùng email khiến đăng nhập, đặt lại mật khẩu và khóa tài khoản không còn xác định được đang tác động lên bản ghi nào; phần đó chưa được thử ở đây. Với kiểm thử hiệu năng, script nạp dữ liệu phải tự chặn chạy hai lần.

## Bằng chứng

- Lệnh và output đầy đủ của lần tái hiện ngày 01/12/2026: [`evidence/bugs/BUG-08_dang_ky_trung_email.log`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/evidence/bugs/BUG-08_dang_ky_trung_email.log)
- Script tái hiện: [`scripts/bugs/tai_hien.sh`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/scripts/bugs/tai_hien.sh)
- Lần quan sát đầu tiên (30/11/2026): [`report/01_khao_sat_endpoint.md`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/01_khao_sat_endpoint.md), mục 3.2.

## Ảnh cần đính kèm (sinh viên tự chụp)

1. Terminal: hai lệnh đăng ký cùng email, cả hai trả 200 với hai id khác nhau.
2. (Tùy chọn) Trang Quản lý người dùng của Web Admin hiện hai dòng cùng email.
