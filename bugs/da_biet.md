# Lỗi đã có issue trong repo chung `d1nhnguyen/eshop-sut`

- **Đối chiếu ngày 01/12/2026** với toàn bộ 115 issue của repo (`gh issue list -R d1nhnguyen/eshop-sut --state all --limit 200`, tới `[GUI] [BUG-69]`, issue #115). Nội dung của từng issue có vẻ trùng đã được đọc trước khi kết luận; với các issue chỉ có ảnh (#4, #5, #6, #45) thì chỉ đối chiếu được theo tiêu đề.
- **Không tạo và không bình luận issue nào.** Cột "Điều mới" là gợi ý để sinh viên tự bình luận vào issue cũ nếu muốn.
- **Lượt tái hiện 01/12** chạy ở tầng API bằng `curl`, trên backend vừa reset, Node v22.23.4, SUT commit `85af3ba`; lệnh và output ở `evidence/bugs/da_biet_issue*.log`.

## 1. Khóa tài khoản sai đặc tả (FR-02)

| | |
|---|---|
| Issue cũ | **#33** `[BUG-33] [FR-20]` bộ đếm tăng 2, khóa sau lần sai thứ 2 (23120031, 20/10); **#34** `[BUG-34] [FR-20]` khóa 180 giây thay vì 30 giây (23120031, 20/10); **#94** `[GUI] [BUG-48] [FR-02]` thông báo lỗi và thời gian khóa trên Web (11/11) |
| Lượt 01/12 xác nhận | Trên tài khoản mới đăng ký: `login_attempts` đi 0 → 2 → 4; sau lần sai thứ 2 `locked_until` = thời điểm sai + 180 giây; đăng nhập đúng mật khẩu nhận 403 ngay sau đó, ở giây 35 và giây 170; nhận 200 ở giây 186. Khớp hoàn toàn với #33 và #34 |
| **Điều mới so với issue cũ** | **Bộ đếm không về 0 khi hết thời gian khóa.** Tài khoản bị khóa rồi để yên 186 giây vẫn có `login_attempts = 4`; chỉ **một** lần sai sau đó đưa bộ đếm lên 6 và khóa lại 180 giây (đăng nhập đúng ngay sau đó nhận 403). #33 và #34 không nêu trường hợp này. Có thể bình luận vào **#34**. FR-02 không nói rõ bộ đếm phải làm gì khi hết khóa, nên nên ghi là chi tiết bổ sung chứ không phải một lỗi riêng |
| Điều mới thứ hai (từ các lượt tải) | Dưới tải tới 3000 VU, cơ chế khóa vẫn hoạt động đúng như mô tả ở #33/#34 cho 20 tài khoản thử; không tài khoản nào của luồng chính bị khóa nhầm qua 192 207 lần đăng nhập ([báo cáo 17](../report/17_ket_qua_soak_2000VU.md) mục 7). Lần đăng nhập thất bại vì hết thời gian chờ kết nối không làm tăng bộ đếm ([báo cáo 12](../report/12_ket_qua_spike_vuot_nguong.md) mục 8) |
| Ảnh hưởng tới thiết kế test hiệu năng | Đề bài gọi là "3-fail lockout" nhưng thực tế khóa sau 2 lần sai, 180 giây. Vì vậy: (1) luồng chính không bao giờ gửi mật khẩu sai; (2) nhánh đăng nhập sai dùng 20 tài khoản riêng (`data/lockout_users.csv`), trong một Thread Group riêng 2 thread, và 401/403 ở nhánh đó được đánh dấu là kết quả mong đợi; (3) 180 giây dài hơn nhiều giai đoạn của kịch bản, nên trạng thái khóa phải được reset giữa các lượt bằng cách khởi động lại backend và seed lại; (4) mỗi báo cáo kết quả có mục "Tình trạng lockout" đối chiếu `login_attempts` với số lần 401 trong `.jtl` |
| Log | `evidence/bugs/da_biet_issue33-34_khoa_tai_khoan.log` |

## 2. Checkout ghi nhận `total_amount` của client (FR-08)

| | |
|---|---|
| Issue cũ | **#5** `[BUG-05] [FR-08]` thanh toán sử dụng số tiền người dùng nhập mà không tính lại (19/10; nội dung chỉ có ảnh). Liên quan: **#6** số tiền thanh toán là âm; **#48** `[GUI]` đơn 0 ₫ khi giỏ trống |
| Lượt 01/12 xác nhận | Giỏ có 1 sản phẩm 30 000 000; `POST /api/checkout` với `{"total_amount":1,...}` trả 200, và `GET /api/orders/my-orders` cho thấy đơn được lưu với `"total_amount":1` |
| **Điều mới so với issue cũ** | #5 chỉ có ảnh, không có bước tái hiện ở tầng API. Có thể bình luận vào **#5**: (a) lệnh `curl` tối thiểu và output của `my-orders`; (b) backend không kiểm tra kiểu của trường này: body `{}` tạo đơn với `total_amount: null`, và chuỗi `"abc"` cũng được lưu nguyên ([báo cáo 01](../report/01_khao_sat_endpoint.md) mục 1.5); (c) backend không đọc giỏ khi checkout, nên tài khoản chưa thêm gì vào giỏ vẫn tạo được đơn |
| Ảnh hưởng tới thiết kế test hiệu năng | Checkout nhận mọi body và luôn trả 200, nên **assertion trên mã trạng thái không phát hiện được request sai**. Vì vậy: (1) test plan tự tính `total_amount` = `price` × `quantity` từ response của bước chi tiết; (2) assertion của checkout kiểm `orderId` có mặt và là số; (3) sau mỗi lượt, số đơn trong DB được so với số mẫu checkout thành công trong `.jtl` (bằng nhau ở mọi lượt, ví dụ 190 618 = 190 618). Phép so đó kiểm số lượng đơn, không kiểm giá trị đơn |
| Log | `evidence/bugs/da_biet_issue5_checkout_nhan_total_cua_client.log` |

## 3. Giỏ hàng không bị xóa sau khi thanh toán (FR-08)

| | |
|---|---|
| Issue cũ | **#4** `[BUG-04] [FR-08]` thanh toán xong không xóa sản phẩm trong giỏ hàng (19/10; nội dung chỉ có ảnh) |
| Lượt 01/12 xác nhận | Ngay sau `Checkout successful`, `GET /api/cart` vẫn trả sản phẩm; checkout lần nữa mà không thêm gì tạo thêm đơn `orderId: 2`, giỏ vẫn còn nguyên |
| **Điều mới so với issue cũ** | Có thể bình luận vào **#4**: (a) lỗi nằm ở backend, tái hiện được bằng hai lệnh `curl`, không phụ thuộc giao diện; (b) giỏ nằm trong bộ nhớ của tiến trình và **không có thao tác nào xóa nó** ngoài khởi động lại backend: sau 3000 lệnh `POST /api/cart` giỏ của một tài khoản có 3005 dòng và `GET /api/cart` trả 444 KB ([báo cáo 01](../report/01_khao_sat_endpoint.md) mục 4.3); (c) trong lượt Soak 2000 VU, 191 003 dòng giỏ tích lại trên 3500 tài khoản (khoảng 55 dòng mỗi tài khoản) |
| Ảnh hưởng tới thiết kế test hiệu năng | Giỏ là **trạng thái tích lũy** suốt lượt chạy: (1) mỗi người dùng ảo dùng một tài khoản riêng (số thread luôn nhỏ hơn 3500 tài khoản), để nhiều thread không dồn vào một giỏ; (2) backend được khởi động lại trước mỗi lượt để giỏ về rỗng; (3) đây là lý do có bài Soak: câu hỏi "giỏ tích lũy có làm tăng bộ nhớ không". Kết quả: **không chứng minh được**; RSS tăng khi giữ tải nhưng về 92–100 MB sau khi hết tải dù giỏ còn nguyên ([quan_sat.md](quan_sat.md), QS-13) |
| Log | `evidence/bugs/da_biet_issue4_gio_hang_khong_xoa_sau_checkout.log` |

## 4. Thêm cùng sản phẩm tạo dòng mới trong giỏ (FR-07)

| | |
|---|---|
| Issue cũ | **#54** `[GUI] [BUG-08] [FR-07]` thêm cùng một sản phẩm nhiều lần tạo nhiều dòng trong giỏ (23120031, 10/11; kiểm ở trang `/cart` của Web) |
| Lượt 01/12 xác nhận | Hai lệnh `POST /api/cart` giống hệt nhau cho sản phẩm id 1; `GET /api/cart` trả hai phần tử riêng, mỗi phần tử `quantity: 1` |
| **Điều mới so với issue cũ** | #54 ghi thành phần là "Web – Trang chủ, trang `/cart`". Lượt này cho thấy **backend cũng lưu thành từng dòng riêng**: `POST /api/cart` chỉ nối body vào danh sách, không gộp theo `id`. Có thể bình luận vào **#54** rằng sửa ở giao diện là chưa đủ |
| Ảnh hưởng tới thiết kế test hiệu năng | Mỗi `POST /api/cart` thêm đúng một dòng bất kể sản phẩm nào, nên chi phí của bước này không phụ thuộc việc `data/orders.csv` lặp lại sản phẩm; kích thước giỏ tăng tuyến tính theo số vòng. Bước này không chạm DB, và là bước nhanh nhất ở mọi mức tải (p95 5–10 ms ở 1500–2000 VU) |
| Log | `evidence/bugs/da_biet_issue54_gio_hang_khong_cong_don.log` |

## 5. Đăng ký trùng email (FR-01)

| | |
|---|---|
| Issue cũ | **#20** `[BUG-20] [FR-01]` API đăng ký bằng email đã tồn tại tạo tài khoản trùng (23120031, 20/10); **#45** `[BUG-45] [FR-20]` trên Mobile (21/10); **#112** `[GUI] [BUG-66] [FR-01]` trên Web (11/11) |
| Lượt 01/12 xác nhận | Hai lệnh `POST /api/register` cùng email `bug08@test.local` đều trả 200, với id 8 và 9; `GET /api/admin/users` liệt kê hai bản ghi cùng email |
| **Điều mới so với issue cũ** | **Không có.** #20 đã mô tả đúng hành vi này ở tầng API, kèm cả hệ quả khi đăng nhập. Không cần bình luận |
| Ảnh hưởng tới thiết kế test hiệu năng | Script nạp dữ liệu không được chạy hai lần trên cùng một backend, nếu không mỗi tài khoản test sẽ có hai bản ghi và đăng nhập trở nên không xác định. Vì vậy `scripts/seed.py` kiểm tra trước và dừng với mã thoát 3 nếu đã có tài khoản `hw05_`; `scripts/run_scenario.sh` luôn reset backend rồi mới seed ([báo cáo 02](../report/02_du_lieu_test.md)) |
| Log | `evidence/bugs/da_biet_issue20_dang_ky_trung_email.log` |

## 6. Các quan sát có issue liên quan ở tầng giao diện

Không phải bản nháp nào bị trùng, nhưng ghi lại để khỏi tạo trùng về sau:

| Quan sát ở tầng API ([quan_sat.md](quan_sat.md)) | Issue đã có ở tầng giao diện |
|---|---|
| QS-1: id sản phẩm không tồn tại trả 200 `{}` | #64 `[GUI] [BUG-18]` trang sản phẩm không tồn tại lộ thông báo kỹ thuật; #29 `[BUG-29]` sửa/xóa sản phẩm không tồn tại trả 200 |
| QS-4: giỏ hàng nhận số lượng âm | #61 `[GUI] [BUG-15]` ô Số lượng không kiểm tra giá trị; #6 số tiền thanh toán âm |
| QS-6: checkout khi giỏ trống vẫn tạo đơn | #48 `[GUI] [BUG-02]` tạo được đơn 0 ₫ khi giỏ trống |
| QS-8: thông báo khi tài khoản bị khóa | #94 `[GUI] [BUG-48]` |
