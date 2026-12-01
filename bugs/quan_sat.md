# Các quan sát không xếp là lỗi

README của SUT không quy định các hành vi dưới đây, nên chúng chỉ được ghi là **quan sát**, không soạn thành issue. Tất cả đã được tái hiện trên backend vừa reset ngày 01/12/2026; lệnh và output ở [`evidence/bugs/QS_quan_sat.log`](../evidence/bugs/QS_quan_sat.log) trừ khi ghi khác.

| Mã | Quan sát | Vì sao không gọi là lỗi | Ghi chú |
|---|---|---|---|
| QS-1 | `GET /api/products/999999` trả HTTP 200 với body `{}` | README (FR-06) và `api_specification.md` không nói mã trả về khi không tìm thấy | Thông lệ REST là 404. Ảnh hưởng tới kiểm thử: assertion chỉ kiểm mã 200 sẽ không phát hiện id sai |
| QS-2 | `price` là số ở id lẻ (`30000000`) và là chuỗi ở id chẵn (`"28000000"`) | README không quy định kiểu dữ liệu của `price` trong API | Ví dụ trong `api_specification.md` dùng số (`"price": 100000`), nhưng đó là body gửi lên, không phải cam kết về response |
| QS-3 | `POST /api/login` không có `Content-Type: application/json` trả HTTP 500, trang HTML có stack trace và đường dẫn file trên máy chủ | README không quy định cách xử lý request sai định dạng | Lộ thông tin nội bộ; có thể đề xuất như một cải tiến bảo mật |
| QS-4 | `POST /api/cart` nhận sản phẩm không tồn tại, giá âm, số lượng âm và cả body `{}`, đều trả 200 | FR-06 chỉ quy định **ô nhập** số lượng trên giao diện ("chỉ nhận số nguyên dương"); không có yêu cầu cho API | Nếu giao diện web cũng cho nhập số lượng âm thì đó là lỗi theo FR-06; chưa kiểm ở giao diện |
| QS-5 | Payload của JWT chỉ có `id`, `role`, `iat`; không có `exp` | FR-02 không yêu cầu token có thời hạn | "Token không bao giờ hết hạn" **chỉ là suy ra** từ payload; chưa thử dùng một token sau thời gian dài |
| QS-6 | `POST /api/checkout` khi giỏ trống vẫn tạo đơn | FR-08 không nói rõ trường hợp giỏ trống | Cùng gốc với BUG-05 (backend không đọc giỏ khi checkout) |
| QS-7 | Tìm kiếm có phân biệt hoa thường với chữ có dấu: `BÀN PHÍM` không ra kết quả, `bàn phím` thì ra | FR-05 chỉ nói "tìm theo tên sản phẩm" | Bằng chứng: [`report/01_khao_sat_endpoint.md`](../report/01_khao_sat_endpoint.md) mục 1.2; không tái hiện lại hôm nay |
| QS-8 | Khi tài khoản bị khóa, thông báo nói rõ "Tài khoản đã bị khóa" và mã đổi từ 401 sang 403 | FR-02 ghi "trả về thông báo lỗi phù hợp; không để lộ chi tiết nguyên nhân": câu này không đủ rõ để khẳng định thông báo khóa là vi phạm | Bằng chứng: `evidence/bugs/BUG-01_khoa_tai_khoan.log` |
| QS-9 | Bộ đếm đăng nhập sai không về 0 khi hết thời gian khóa; sau đó sai một lần là bị khóa lại | FR-02 nói "3 lần trở lên liên tiếp" nhưng không nói bộ đếm phải làm gì khi hết khóa | Đã ghi kèm trong bản nháp BUG-01 như một chi tiết, không tính là điểm lệch riêng |
| QS-10 | Mọi dữ liệu (tài khoản, đơn hàng, giỏ hàng) mất khi backend khởi động lại; token cấp trước đó vẫn dùng được | Đây là bản SUT dành cho kiểm thử, nạp lại seed mỗi lần bật | Bằng chứng: `report/01_khao_sat_endpoint.md` mục 3.2 |
| QS-11 | Ở 2000 VU có hai đợt login chậm ngắn (299 lần ≥ 500 ms ở giây 720–722, 14 lần ở giây 987,9) | Không có yêu cầu hiệu năng; chưa rõ nguyên nhân; một lượt chạy | Bằng chứng: [`report/17_ket_qua_soak_2000VU.md`](../report/17_ket_qua_soak_2000VU.md) mục 3.2 |
| QS-12 | p95 trong HTML report của JMeter chỉ tính trên 20 000 mẫu cuối của mỗi sampler | Là hành vi của công cụ đo, không phải của SUT | Dùng cho Task 2; bằng chứng: `report/09_ket_qua_stress.md` mục 3.5 |
