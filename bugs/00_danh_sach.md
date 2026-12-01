# Danh sách lỗi và vấn đề hiệu năng (bản nháp issue)

- **Chưa có issue nào được tạo trên GitHub.** Mỗi file `BUG-*.md` và `PERF-*.md` trong thư mục này là một bản nháp dán được ngay; sinh viên tự tạo issue bằng tay và tự chụp ảnh.
- **Nguồn:** báo cáo 01 tới 17. Chỉ đưa vào thứ đã quan sát được trên hệ thống đang chạy.
- **Tái hiện:** ngày 01/12/2026, 23:12–23:15, trên backend vừa reset, bằng [`scripts/bugs/tai_hien.sh`](../scripts/bugs/tai_hien.sh); lệnh và output thật ở [`evidence/bugs/`](../evidence/bugs/). Sau khi chạy, backend đã được tắt.
- **Phiên bản SUT:** bản phát cho môn học, không có lịch sử git nên **không có mã commit**; các bản nháp ghi phiên bản trong README của SUT (2.0, 2026-05-14) và SHA-256 của `backend/server.js`.

## 1. Lỗi chức năng và bảo mật

| Mã | Tóm tắt | FR trong README của SUT | Loại | Bằng chứng trước đó | Tái hiện 01/12 | Mức độ đề xuất | Bản nháp |
|---|---|---|---|---|---|---|---|
| BUG-01 | Khóa tài khoản: bộ đếm tăng 2, khóa sau 2 lần sai, khóa 180 giây | FR-02 | Lỗi chức năng | `report/01` mục 2 | **Được** | Trung bình | [BUG-01](BUG-01_khoa_tai_khoan.md) |
| BUG-02 | Response của login chứa mật khẩu dạng rõ; mật khẩu lưu dạng rõ | SEC-01 | Bảo mật | `report/01` mục 1.1 | **Được** | Cao | [BUG-02](BUG-02_mat_khau_dang_ro.md) |
| BUG-03 | SQL injection ở tìm kiếm; đọc được email và mật khẩu mọi tài khoản không cần đăng nhập | SEC-05, FR-05 | Bảo mật | `report/01` mục 1.2 (chỉ lỗi 500) | **Được**; phần `UNION` đọc bảng `users` là mới | Nghiêm trọng | [BUG-03](BUG-03_sql_injection_tim_kiem.md) |
| BUG-04 | `POST/PUT/DELETE /api/products` không cần token | FR-12, SEC-02, SEC-03 | Bảo mật | `scripts/seed.py`, `report/02` (chỉ POST) | **Được**; PUT và DELETE là mới | Nghiêm trọng | [BUG-04](BUG-04_products_khong_can_token.md) |
| BUG-05 | Checkout ghi nhận `total_amount` của client (đơn 30 triệu với tổng 1 ₫) | FR-08 | Lỗi chức năng | `report/01` mục 1.5 | **Được** | Nghiêm trọng | [BUG-05](BUG-05_checkout_nhan_total_cua_client.md) |
| BUG-06 | Giỏ hàng không bị xóa sau checkout thành công | FR-08 | Lỗi chức năng | `report/01` mục 1.5 | **Được** | Trung bình | [BUG-06](BUG-06_gio_hang_khong_xoa_sau_checkout.md) |
| BUG-07 | Thêm cùng sản phẩm tạo dòng mới, không tăng số lượng | FR-07 | Lỗi chức năng | `report/01` mục 1.4 | **Được** (tầng API) | Thấp tới trung bình | [BUG-07](BUG-07_gio_hang_khong_cong_don.md) |
| BUG-08 | Đăng ký trùng email tạo hai tài khoản | FR-01 | Lỗi chức năng | `report/01` mục 3.2 | **Được** | Trung bình | [BUG-08](BUG-08_dang_ky_trung_email.md) |

## 2. Vấn đề hiệu năng

README của SUT không có yêu cầu hiệu năng; hai mục này đối chiếu với tiêu chí tự đặt của bài, và mỗi bản nháp ghi rõ điều đó. Chúng không tái hiện bằng `curl` mà bằng các lượt JMeter đã chạy; số lấy từ `.jtl`.

| Mã | Tóm tắt | Endpoint / FR | Loại | Bằng chứng | Mức độ đề xuất | Bản nháp |
|---|---|---|---|---|---|---|
| PERF-01 | Từ 2600 VU, p95 login 1–5 giây dù CPU backend dưới 50%; ở 3000 VU throughput giảm 10% và có lỗi không mở được kết nối | `POST /api/login` (FR-02), `POST /api/checkout` (FR-08) | Hiệu năng | `.jtl` của Stress và Spike vượt ngưỡng; `report/04`, `09`, `14` | Trung bình | [PERF-01](PERF-01_qua_tai_tu_2600VU.md) |
| PERF-02 | RSS của backend tăng tuyến tính khi giữ tải, không đi ngang trong 15 phút (283 MB ở 2000 VU, +8 MB/phút); **chưa chứng minh là rò rỉ** | Cả workflow | Hiệu năng (rủi ro) | `monitor.csv` của ba lượt Soak; `report/13`, `15`, `17` | Thấp | [PERF-02](PERF-02_rss_tang_khong_di_ngang.md) |

PERF-02 là mục yếu nhất về bằng chứng: bộ nhớ thu hồi được sau khi hết tải. Nếu chỉ muốn nộp các issue chắc chắn, có thể bỏ mục này hoặc chuyển nó sang phần quan sát.

## 3. Quan sát, không soạn thành issue

12 hành vi mà README không quy định, ở [quan_sat.md](quan_sat.md): id không tồn tại trả 200 `{}`; `price` lúc là số lúc là chuỗi; lỗi 500 lộ stack trace; giỏ hàng nhận số lượng âm; JWT không có `exp`; checkout khi giỏ trống; và các mục khác.

## 4. Ứng viên bị loại

| Ứng viên | Nguồn | Lý do loại |
|---|---|---|
| Tìm kiếm quét cả bảng `products` (`LIKE '%...%'`) nên chậm khi danh mục lớn | **Chỉ suy ra từ đọc mã nguồn** | Chưa đo được: với 205 sản phẩm, p95 của search là 17–24 ms ở 1500–2000 VU. Không có số liệu nào cho thấy đây là vấn đề |
| Nhánh trả 500 của `POST /api/checkout` khi lệnh ghi DB lỗi | **Chỉ suy ra từ đọc mã nguồn** | Không tìm được đầu vào nào kích hoạt; không lượt tải nào ghi nhận mã 500 |
| Giỏ hàng tích lũy trong RAM gây rò rỉ bộ nhớ | Giả thuyết ở `report/01` mục 4.3 | Không chứng minh được: sau bài soak RSS về 92–100 MB dù giỏ còn nguyên. Hành vi "giỏ không bị xóa" đã nằm ở BUG-06 |
| Token không bao giờ hết hạn | Suy ra từ payload không có `exp` | Chưa thử dùng token sau thời gian dài; README cũng không yêu cầu thời hạn. Ghi ở QS-5 |
| Lỗi hết thời gian chờ kết nối ở lượt Spike chạy bằng pin (789 lỗi) | `report/12` | Điều kiện đo không hợp lệ (máy dùng pin); lượt chạy lại khi cắm sạc không có lỗi nào |

Không có ứng viên nào ở mục 1 bị loại vì không tái hiện được: cả 8 đều tái hiện ở lần chạy ngày 01/12.

## 5. Việc sinh viên cần làm

1. Đọc từng bản nháp, sửa lời cho đúng ý mình, quyết định có giữ PERF-02 hay không.
2. Chạy lại lệnh trong bản nháp (hoặc `scripts/bugs/tai_hien.sh`) và **tự chụp ảnh** theo mục "Ảnh cần đính kèm" của từng file.
3. Tạo issue bằng tay trên GitHub, rồi chụp ảnh danh sách issue lưu vào thư mục này.
4. Cập nhật dòng "Số bug / performance issue" trong README sau khi đã tạo issue.
