<!-- Bản nháp issue. Dán phần từ dòng "Tiêu đề" trở xuống vào GitHub; sinh viên tự tạo issue bằng tay. -->

**Tiêu đề:** [FR-07] Thêm cùng một sản phẩm vào giỏ tạo dòng mới thay vì tăng số lượng

**Loại:** Lỗi chức năng · **Yêu cầu liên quan:** FR-07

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

`$T` là token của một tài khoản mới đăng ký, giỏ trống.

1. Gửi hai lần cùng một lệnh:
   ```
   curl -s -X POST http://localhost:3000/api/cart -H 'Content-Type: application/json' -H "Authorization: Bearer $T" -d '{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":1}'
   ```
2. Đọc giỏ: `curl -s http://localhost:3000/api/cart -H "Authorization: Bearer $T"`

## Kết quả mong đợi

Trích nguyên văn README của SUT, FR-07:

> - Thêm cùng một sản phẩm vào giỏ sẽ tăng số lượng, không tạo dòng mới.

Giỏ phải có **một** dòng cho sản phẩm id 1 với `quantity: 2`.

## Kết quả thực tế

```
[{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":1},{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":1}]
[HTTP 200]
```

Hai dòng riêng, mỗi dòng `quantity: 1`. Lỗi này được kiểm ở tầng API; giao diện web có gộp lại khi hiển thị hay không thì chưa kiểm.

## Mức độ nghiêm trọng

**Thấp tới trung bình.** Vi phạm trực tiếp FR-07, nhưng tổng số lượng sản phẩm trong giỏ vẫn đúng (1 + 1); sai ở cách biểu diễn. Mức độ thật phụ thuộc vào việc giao diện hiển thị hai dòng hay gộp lại.

## Bằng chứng

- Lệnh và output đầy đủ của lần tái hiện ngày 01/12/2026: [`evidence/bugs/BUG-07_gio_hang_khong_cong_don.log`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/evidence/bugs/BUG-07_gio_hang_khong_cong_don.log)
- Script tái hiện: [`scripts/bugs/tai_hien.sh`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/scripts/bugs/tai_hien.sh)
- Lần quan sát đầu tiên (30/11/2026): [`report/01_khao_sat_endpoint.md`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/01_khao_sat_endpoint.md), mục 1.4.

## Ảnh cần đính kèm (sinh viên tự chụp)

1. Terminal: hai lệnh `POST /api/cart` giống nhau và output `GET /api/cart` có hai dòng.
2. Trang Giỏ hàng của frontend web sau khi bấm "Thêm vào giỏ hàng" hai lần cho cùng một sản phẩm (ảnh này quyết định mức độ nghiêm trọng).
