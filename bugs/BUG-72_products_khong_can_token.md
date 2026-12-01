<!-- Bản nháp issue cho repo d1nhnguyen/eshop-sut. Đã đối chiếu với 115 issue có sẵn ngày 01/12/2026: chưa có issue nào về nội dung này. Sinh viên tự tạo issue bằng tay. -->

**Tiêu đề:** [API] [BUG-72] [FR-12] POST/PUT/DELETE /api/products không yêu cầu token: ai cũng thêm, sửa, xóa được sản phẩm

**Nhãn:** `HW05` (repo `d1nhnguyen/eshop-sut` chưa có nhãn này; cần tạo trước), `bug`

**Người báo:** 23120031 · **Ngày:** 2026-12-01 · **Thành phần:** Backend – `POST`, `PUT`, `DELETE /api/products` · **Mức độ / Ưu tiên:** Critical / Cao · **Tái hiện được:** Luôn luôn

**Loại:** Bảo mật · **Yêu cầu liên quan:** FR-12; SEC-02; SEC-03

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

Không lệnh nào dưới đây gửi header `Authorization`.

1. Đối chứng, một API admin khác: `curl -s http://localhost:3000/api/admin/users`
2. Thêm sản phẩm:
   ```
   curl -s -X POST http://localhost:3000/api/products -H 'Content-Type: application/json' -d '{"name":"BUG-72 khong token","price":1,"description":"x","imageUrl":"","category_id":1}'
   ```
3. Sửa sản phẩm vừa tạo (id trả về ở bước 2, ở đây là 6):
   ```
   curl -s -X PUT http://localhost:3000/api/products/6 -H 'Content-Type: application/json' -d '{"name":"BUG-72 da sua","price":2,"description":"y","imageUrl":"","category_id":1}'
   ```
4. Xóa: `curl -s -X DELETE http://localhost:3000/api/products/6`
5. Sau mỗi bước, đọc lại bằng `curl -s http://localhost:3000/api/products/6`.

## Kết quả mong đợi

Trích nguyên văn README của SUT, FR-12:

> - **Tất cả** các API Admin (`/api/admin/*`) và các API có tính ảnh hưởng dữ liệu (`POST/PUT/DELETE /api/products`, `/api/categories`, `/api/coupons`) đều phải yêu cầu:
>   1. Token JWT hợp lệ.
>   2. `role = 'admin'` trong Token.

Bước 2, 3, 4 phải trả 401 khi không có token, như bước 1.

## Kết quả thực tế

| Bước | Thực tế |
|---|---|
| 1 (`/api/admin/users`, không token) | HTTP 401 `{"error":"Unauthorized"}` |
| 2 (POST, không token) | **HTTP 200** `{"message":"Product created","id":6}` |
| 3 (PUT, không token) | **HTTP 200** `{"message":"Product updated"}`; đọc lại thấy tên và giá đã đổi |
| 4 (DELETE, không token) | **HTTP 200** `{"message":"Product deleted"}`; đọc lại trả `{}` |

## Mức độ nghiêm trọng

**Critical / Cao.** Bất kỳ ai gọi được API đều đổi giá, đổi tên hoặc xóa toàn bộ danh mục sản phẩm mà không cần tài khoản. Vi phạm trực tiếp FR-12, SEC-02 và SEC-03. Chưa thử `/api/categories` và `/api/coupons`; issue này chỉ khẳng định về `/api/products`.

## Bằng chứng

- Lệnh và output đầy đủ của lần tái hiện ngày 01/12/2026: [`evidence/bugs/BUG-72_products_khong_can_token.log`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/evidence/bugs/BUG-72_products_khong_can_token.log) (trong log, sản phẩm thử mang tên "BUG-04 khong token"; ảnh chụp ngày 02/12 dùng tên "BUG-72 khong token", kết quả như nhau)
- Script tái hiện: [`scripts/bugs/tai_hien.sh`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/scripts/bugs/tai_hien.sh)
- POST không token được dùng từ 30/11/2026 để nạp 200 sản phẩm test ([`scripts/seed.py`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/scripts/seed.py), mô tả ở [`report/02_du_lieu_test.md`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/02_du_lieu_test.md)). PUT và DELETE được thử lần đầu ở lần tái hiện này.

## Ảnh cần đính kèm (sinh viên tự chụp)

Ảnh sinh viên đã chụp ngày 02/12/2026, kéo vào issue theo thứ tự: `evidence/bugs/BUG-72_01_post_khong_token.png`, `evidence/bugs/BUG-72_02_put_delete_khong_token.png`. Danh sách dưới đây là gợi ý ban đầu.

1. Terminal: bước 1 trả 401 và bước 2 trả 200 trong cùng một khung hình.
2. Terminal: bước 4 (DELETE không token) trả 200.
3. (Tùy chọn) Trang chủ frontend web hiện sản phẩm "BUG-72 khong token" sau bước 2.
