<!-- Bản nháp issue. Dán phần từ dòng "Tiêu đề" trở xuống vào GitHub; sinh viên tự tạo issue bằng tay. -->

**Tiêu đề:** [FR-08] Giỏ hàng không bị xóa sau khi thanh toán thành công

**Loại:** Lỗi chức năng · **Yêu cầu liên quan:** FR-08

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

`$T` là token của một tài khoản mới đăng ký.

1. Thêm 1 sản phẩm vào giỏ (`POST /api/cart`, như BUG-05).
2. Đặt hàng: `POST /api/checkout`, nhận `{"message":"Checkout successful","orderId":1}`.
3. Đọc giỏ: `curl -s http://localhost:3000/api/cart -H "Authorization: Bearer $T"`
4. Đặt hàng lần nữa mà không thêm gì vào giỏ, rồi đọc giỏ lại.

## Kết quả mong đợi

Trích nguyên văn README của SUT, FR-08:

> - Sau thanh toán thành công, giỏ hàng được xóa.

Bước 3 phải trả `[]`.

## Kết quả thực tế

```
$ curl -s http://localhost:3000/api/cart -H "Authorization: Bearer $T"      (ngay sau checkout thành công)
[{"id":1,"name":"iPhone 15 Pro Max","price":30000000,"quantity":1}]
[HTTP 200]
```

Giỏ còn nguyên. Lần checkout thứ hai tạo thêm đơn `orderId: 2`, và giỏ vẫn còn nguyên sau đó.

Số liệu từ các bài test tải: trong lượt Soak 2000 VU, 191 003 lệnh `POST /api/cart` và 190 618 lần checkout thành công chạy trên 3500 tài khoản; giỏ không bao giờ được xóa nên mỗi tài khoản kết thúc với khoảng 55 dòng giỏ.

## Mức độ nghiêm trọng

**Trung bình.** Vi phạm trực tiếp FR-08. Người dùng thấy lại hàng đã mua trong giỏ và có thể đặt trùng đơn. Giỏ nằm trong bộ nhớ của tiến trình và chỉ mất khi backend khởi động lại. Ảnh hưởng của việc tích lũy này lên bộ nhớ **chưa được chứng minh**: sau bài soak, RSS của backend vẫn về khoảng 100 MB dù đang giữ 191 003 dòng giỏ.

## Bằng chứng

- Lệnh và output đầy đủ của lần tái hiện ngày 01/12/2026: [`evidence/bugs/BUG-06_gio_hang_khong_xoa_sau_checkout.log`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/evidence/bugs/BUG-06_gio_hang_khong_xoa_sau_checkout.log)
- Script tái hiện: [`scripts/bugs/tai_hien.sh`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/scripts/bugs/tai_hien.sh)
- Lần quan sát đầu tiên (30/11/2026): [`report/01_khao_sat_endpoint.md`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/01_khao_sat_endpoint.md), mục 1.5.

## Ảnh cần đính kèm (sinh viên tự chụp)

1. Terminal: response `Checkout successful` và ngay sau đó `GET /api/cart` vẫn trả sản phẩm.
2. (Tùy chọn) Trang Giỏ hàng của frontend web sau khi đặt hàng xong.
