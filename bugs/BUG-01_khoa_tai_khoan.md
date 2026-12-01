<!-- Bản nháp issue. Dán phần từ dòng "Tiêu đề" trở xuống vào GitHub; sinh viên tự tạo issue bằng tay. -->

**Tiêu đề:** [FR-02] Khóa tài khoản sai đặc tả: bộ đếm tăng 2 mỗi lần sai, khóa sau 2 lần sai, khóa 180 giây thay vì 30 giây

**Loại:** Lỗi chức năng · **Yêu cầu liên quan:** FR-02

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

1. Đăng ký một tài khoản mới (`POST /api/register`), ví dụ `bug01a@test.local` / `Bug12345!`.
2. Đăng nhập sai mật khẩu lần 1:
   ```
   curl -s -X POST http://localhost:3000/api/login -H 'Content-Type: application/json' -d '{"email":"bug01a@test.local","password":"sai"}'
   ```
3. Xem `login_attempts` của tài khoản qua `GET /api/admin/users` (token admin).
4. Đăng nhập sai mật khẩu lần 2 (cùng lệnh), xem lại `login_attempts` và `locked_until`.
5. Đăng nhập với mật khẩu **đúng** ngay sau đó, rồi lặp lại ở giây 35, 170 và 186.
6. (Tài khoản thứ hai) Bị khóa như trên, chờ hết khóa mà không đăng nhập, rồi sai **một** lần.

## Kết quả mong đợi

Trích nguyên văn README của SUT, FR-02:

> - Sau mỗi lần đăng nhập sai, hệ thống tăng bộ đếm lên **đúng 1 đơn vị**.
> - Nếu đăng nhập sai từ **3 lần trở lên** liên tiếp, tài khoản bị tạm khóa **30 giây** (môi trường demo).

Tức là: sau 2 lần sai bộ đếm là 2 và tài khoản chưa bị khóa; nếu bị khóa thì sau 30 giây đăng nhập lại được.

## Kết quả thực tế

| Bước | Thực tế |
|---|---|
| Sau lần sai 1 | HTTP 401; `login_attempts = 2` |
| Sau lần sai 2 | HTTP 401; `login_attempts = 4`; `locked_until` = thời điểm sai + 180 giây (`16:12:38` → `16:15:38.378Z`) |
| Đúng mật khẩu, ngay sau đó | **HTTP 403** `{"error":"Tài khoản đã bị khóa. Vui lòng thử lại sau."}` |
| Đúng mật khẩu, giây 35 | **HTTP 403** |
| Đúng mật khẩu, giây 170 | **HTTP 403** |
| Đúng mật khẩu, giây 186 | HTTP 200; `login_attempts = 0` |
| Tài khoản thứ hai: sai 1 lần sau khi hết khóa | HTTP 401; `login_attempts` 4 → 6; bị khóa lại 180 giây; đăng nhập đúng ngay sau đó nhận 403 |

Ba điểm lệch so với FR-02: bộ đếm tăng 2 (không phải 1); khóa sau 2 lần sai (không phải 3); khóa 180 giây (không phải 30). Ngoài ra bộ đếm không về 0 khi hết khóa, nên sau đó chỉ một lần sai là bị khóa lại; README chỉ nói "3 lần trở lên liên tiếp" và không nói rõ trường hợp này.

## Mức độ nghiêm trọng

**Trung bình.** Người dùng thật gõ nhầm mật khẩu hai lần bị khóa 3 phút, lâu gấp 6 lần đặc tả, và mật khẩu đúng cũng bị từ chối trong thời gian đó. Không mất dữ liệu, không lộ thông tin. Ảnh hưởng tới kiểm thử hiệu năng: đề bài gọi đây là "3-fail lockout" nhưng thực tế là 2 lần sai, và thời gian khóa dài hơn nhiều kịch bản ngắn.

## Bằng chứng

- Lệnh và output đầy đủ của lần tái hiện ngày 01/12/2026: [`evidence/bugs/BUG-01_khoa_tai_khoan.log`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/evidence/bugs/BUG-01_khoa_tai_khoan.log)
- Script tái hiện: [`scripts/bugs/tai_hien.sh`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/scripts/bugs/tai_hien.sh)
- Lần quan sát đầu tiên (30/11/2026): [`report/01_khao_sat_endpoint.md`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/01_khao_sat_endpoint.md), mục 2.

## Ảnh cần đính kèm (sinh viên tự chụp)

1. Terminal: lệnh sai lần 2 và dòng `login_attempts= 4 locked_until= ...`.
2. Terminal: lệnh đăng nhập đúng mật khẩu ở giây 35 trả `[HTTP 403]`.
3. (Tùy chọn) Trang đăng nhập của frontend web hiện thông báo khóa sau 2 lần sai.
