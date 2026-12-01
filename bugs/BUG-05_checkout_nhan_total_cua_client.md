<!-- Bản nháp issue. Dán phần từ dòng "Tiêu đề" trở xuống vào GitHub; sinh viên tự tạo issue bằng tay. -->

**Tiêu đề:** [FR-08] Checkout ghi nhận total_amount do client gửi: đặt được đơn 30 000 000 ₫ với tổng tiền 1 ₫

**Loại:** Lỗi chức năng (nghiệp vụ thanh toán) · **Yêu cầu liên quan:** FR-08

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

1. Thêm 1 sản phẩm giá 30 000 000 vào giỏ:
   ```
   curl -s -X POST http://localhost:3000/api/cart -H 'Content-Type: application/json' -H "Authorization: Bearer $T" -d '{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":1}'
   ```
2. Đặt hàng với `total_amount` bằng 1:
   ```
   curl -s -X POST http://localhost:3000/api/checkout -H 'Content-Type: application/json' -H "Authorization: Bearer $T" -d '{"total_amount":1,"shipping_address":"123 Le Loi, TP.HCM"}'
   ```
3. Xem đơn vừa tạo: `curl -s http://localhost:3000/api/orders/my-orders -H "Authorization: Bearer $T"`

## Kết quả mong đợi

Trích nguyên văn README của SUT, FR-08:

> - **Tổng tiền thanh toán** được tính tự động từ giỏ hàng và không cho phép người dùng chỉnh sửa trực tiếp.
> - Backend phải tự tính lại tổng tiền; không chấp nhận giá trị `total_amount` do client gửi lên.

Đơn hàng phải có `total_amount` là 30 000 000 (tính từ giỏ), hoặc request bị từ chối.

## Kết quả thực tế

```
{"message":"Checkout successful","orderId":1}
[HTTP 200]

[{"id":1,"user_id":6,"total_amount":1,"status":"pending","shipping_address":"123 Le Loi, TP.HCM","created_at":"2026-12-01 16:12:38"}]
```

Đơn hàng được lưu với `total_amount: 1`. Ở lần khảo sát ngày 30/11, backend cũng nhận `total_amount` là `null` (body `{}`) và là chuỗi `"abc"`, đều trả 200 và đều được ghi vào bảng `orders`.

## Mức độ nghiêm trọng

**Nghiêm trọng.** Người mua tự quyết định số tiền phải trả cho bất kỳ đơn nào bằng cách sửa một trường trong request. Vi phạm trực tiếp FR-08. Doanh thu trên Dashboard (FR-13) cộng từ chính trường này nên cũng sai theo.

## Bằng chứng

- Lệnh và output đầy đủ của lần tái hiện ngày 01/12/2026: [`evidence/bugs/BUG-05_checkout_nhan_total_cua_client.log`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/evidence/bugs/BUG-05_checkout_nhan_total_cua_client.log)
- Script tái hiện: [`scripts/bugs/tai_hien.sh`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/scripts/bugs/tai_hien.sh)
- Lần quan sát đầu tiên (30/11/2026): [`report/01_khao_sat_endpoint.md`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/01_khao_sat_endpoint.md), mục 1.5.
- Trong các bài test hiệu năng, số đơn trong DB luôn bằng số checkout thành công (ví dụ 190 618 = 190 618 ở [`report/17`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/17_ket_qua_soak_2000VU.md)); lỗi này là về **giá trị** của đơn, không phải số lượng đơn.

## Ảnh cần đính kèm (sinh viên tự chụp)

1. Terminal: lệnh checkout với `"total_amount":1` trả 200, và output `my-orders` có `"total_amount":1`.
2. (Tùy chọn) Trang quản lý đơn hàng của Web Admin hiện đơn với tổng tiền 1 ₫.
