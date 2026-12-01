# Các quan sát không xếp là lỗi

README của SUT không quy định các hành vi dưới đây, nên chúng chỉ được ghi là **quan sát**, không soạn thành issue. Tất cả đã được tái hiện trên backend vừa reset ngày 01/12/2026; lệnh và output ở [`evidence/bugs/QS_quan_sat.log`](../evidence/bugs/QS_quan_sat.log) trừ khi ghi khác.

| Mã | Quan sát | Vì sao không gọi là lỗi | Ghi chú |
|---|---|---|---|
| QS-1 | `GET /api/products/999999` trả HTTP 200 với body `{}` | README (FR-06) và `api_specification.md` không nói mã trả về khi không tìm thấy | Thông lệ REST là 404. Ảnh hưởng tới kiểm thử: assertion chỉ kiểm mã 200 sẽ không phát hiện id sai. Ở tầng giao diện đã có issue #64 |
| QS-2 | `price` là số ở id lẻ (`30000000`) và là chuỗi ở id chẵn (`"28000000"`) | README không quy định kiểu dữ liệu của `price` trong API | Ví dụ trong `api_specification.md` dùng số (`"price": 100000`), nhưng đó là body gửi lên, không phải cam kết về response |
| QS-3 | `POST /api/login` không có `Content-Type: application/json` trả HTTP 500, trang HTML có stack trace và đường dẫn file trên máy chủ | README không quy định cách xử lý request sai định dạng | Lộ thông tin nội bộ; có thể đề xuất như một cải tiến bảo mật |
| QS-4 | `POST /api/cart` nhận sản phẩm không tồn tại, giá âm, số lượng âm và cả body `{}`, đều trả 200 | FR-06 chỉ quy định **ô nhập** số lượng trên giao diện ("chỉ nhận số nguyên dương"); không có yêu cầu cho API | Ở tầng giao diện đã có issue #61 (ô Số lượng nhận 0, số âm, chữ) và #6 (số tiền thanh toán âm); quan sát này cho thấy API cũng không chặn |
| QS-5 | Payload của JWT chỉ có `id`, `role`, `iat`; không có `exp` | FR-02 không yêu cầu token có thời hạn | "Token không bao giờ hết hạn" **chỉ là suy ra** từ payload; chưa thử dùng một token sau thời gian dài |
| QS-6 | `POST /api/checkout` khi giỏ trống vẫn tạo đơn | FR-08 không nói rõ trường hợp giỏ trống | Cùng gốc với issue #5 (backend không đọc giỏ khi checkout). Ở tầng giao diện đã có issue #48 |
| QS-7 | Tìm kiếm có phân biệt hoa thường với chữ có dấu: `BÀN PHÍM` không ra kết quả, `bàn phím` thì ra | FR-05 chỉ nói "tìm theo tên sản phẩm" | Bằng chứng: [`report/01_khao_sat_endpoint.md`](../report/01_khao_sat_endpoint.md) mục 1.2; không tái hiện lại hôm nay |
| QS-8 | Khi tài khoản bị khóa, thông báo nói rõ "Tài khoản đã bị khóa" và mã đổi từ 401 sang 403 | FR-02 ghi "trả về thông báo lỗi phù hợp; không để lộ chi tiết nguyên nhân": câu này không đủ rõ để khẳng định thông báo khóa là vi phạm | Bằng chứng: `evidence/bugs/da_biet_issue33-34_khoa_tai_khoan.log`. Issue #94 ghi nhận ở giao diện web điều ngược lại: thông báo luôn chung chung, không phân biệt trạng thái khóa |
| QS-9 | Bộ đếm đăng nhập sai không về 0 khi hết thời gian khóa; sau đó sai một lần là bị khóa lại | FR-02 nói "3 lần trở lên liên tiếp" nhưng không nói bộ đếm phải làm gì khi hết khóa | Chưa có trong issue #33 và #34; ghi ở [da_biet.md](da_biet.md) như một chi tiết mới có thể bình luận vào #34 |
| QS-10 | Mọi dữ liệu (tài khoản, đơn hàng, giỏ hàng) mất khi backend khởi động lại; token cấp trước đó vẫn dùng được | Đây là bản SUT dành cho kiểm thử, nạp lại seed mỗi lần bật | Bằng chứng: `report/01_khao_sat_endpoint.md` mục 3.2 |
| QS-11 | Ở 2000 VU có hai đợt login chậm ngắn (299 lần ≥ 500 ms ở giây 720–722, 14 lần ở giây 987,9) | Không có yêu cầu hiệu năng; chưa rõ nguyên nhân; một lượt chạy | Bằng chứng: [`report/17_ket_qua_soak_2000VU.md`](../report/17_ket_qua_soak_2000VU.md) mục 3.2 |
| QS-12 | p95 trong HTML report của JMeter chỉ tính trên 20 000 mẫu cuối của mỗi sampler | Là hành vi của công cụ đo, không phải của SUT | Dùng cho Task 2; bằng chứng: `report/09_ket_qua_stress.md` mục 3.5 |

## QS-13: RSS của backend tăng tuyến tính khi giữ tải, không đi ngang trong 15 phút

Mục này trước đây là bản nháp issue PERF-02; được chuyển về đây vì **chưa chứng minh được là lỗi**: bộ nhớ thu hồi được sau khi hết tải, và README của SUT không có yêu cầu nào về bộ nhớ hay thời gian chạy liên tục. Số liệu giữ nguyên.

**Điều kiện đo:** một laptop Dell Latitude 3520 (i5-1135G7, 16 GB RAM) chạy cả backend lẫn JMeter 5.6.3; SUT `d1nhnguyen/eshop-sut` commit `85af3ba`, Node v22.23.4; workflow login → tìm kiếm → chi tiết → thêm giỏ → checkout với quãng nghỉ 1–3 giây; backend reset rồi nạp 3500 tài khoản và 200 sản phẩm trước mỗi lượt. RSS đọc từ `/proc` mỗi giây bằng `scripts/monitor.py` (cột `node_rss_kb` của `.monitor.csv`).

| Lượt (01/12/2026) | Vòng workflow mỗi giây | RSS đầu → cuối 15 phút giữ tải | Độ dốc (R²) | RSS tăng thêm mỗi vòng | RSS sau khi hết tải |
|---|---|---|---|---|---|
| Soak 1500 VU, chạy bằng pin | 135,1 | 151 → 236 MB | +5,55 MB/phút (0,992) | 0,68 kB | 92 MB sau khoảng 25 giây |
| Soak 1500 VU, cắm sạc | 149,7 | 127 → 234 MB | +5,79 MB/phút (0,986) | 0,64 kB | 92 MB sau khoảng 13 giây |
| Soak 2000 VU, cắm sạc | 199,3 | 160 → 280 MB (lớn nhất 283) | +7,99 MB/phút (0,998) | 0,67 kB | 100 MB sau khoảng 15 giây |

- **Phút nào trong 15 phút giữ tải RSS cũng tăng,** ở cả ba lượt. Không có đợt thu hồi nào khi đang có tải (lần giảm lớn nhất giữa hai giây liền nhau: 0,3–0,6 MB).
- **Độ dốc không giảm ở lượt 2000 VU:** 8,25 → 7,57 → 8,45 MB/phút qua ba đoạn 5 phút.
- **Mức tăng tỉ lệ với lượng việc:** khoảng 0,64–0,68 kB mỗi vòng workflow ở cả ba lượt.
- **Bộ nhớ được trả lại sau khi hết tải:** RSS về 92–100 MB, thấp hơn mức lúc backend vừa bật (109 MB), dù backend đang giữ 143 000–191 000 đơn hàng và chừng đó dòng giỏ hàng trong RAM.

Cách đọc, để không phóng đại:

- **Đây không phải bằng chứng của rò rỉ bộ nhớ.** Bộ nhớ thu hồi được khi hết tải.
- **Điều quan sát được là:** chừng nào tải còn, RSS còn tăng, và trong 15 phút chưa thấy trần. Không biết nếu giữ tải nhiều giờ thì backend có tự thu hồi hay tiếp tục tăng; không ngoại suy đường thẳng.
- **RSS là số đo của hệ điều hành,** không tách được heap đang dùng với bộ nhớ đã cấp nhưng chưa trả; chưa có số liệu về heap của Node.
- **Giỏ hàng trong RAM không bao giờ bị xóa** (issue #4), nhưng số liệu này **không** cho thấy đó là nguyên nhân.

**Nếu sau này muốn nâng thành issue:** cần một bài soak dài hơn (vài giờ) để biết RSS có đi ngang, có được thu hồi dưới tải, hay tiếp tục tăng; và cần số liệu heap của Node để tách bộ nhớ đang dùng với bộ nhớ đã cấp.

**Bằng chứng:** `results/23120031_Soak_20261201.monitor.csv`, `results/23120031_Soak_2000VU_20261201.monitor.csv`, `results/23120031_Soak_20261201_pin.monitor.csv`; báo cáo [13](../report/13_ket_qua_soak_pin.md) mục 3, [15](../report/15_ket_qua_soak.md) mục 3, [17](../report/17_ket_qua_soak_2000VU.md) mục 4. Khung hình `htop` của lượt 2000 VU cho thấy cột RES tăng dần: `evidence/soak_2000VU/02…07` (167M → 190M → 226M → 244M → 263M → 279M).
