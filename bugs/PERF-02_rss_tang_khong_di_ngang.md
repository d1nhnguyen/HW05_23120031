<!-- Bản nháp issue. Dán phần từ dòng "Tiêu đề" trở xuống vào GitHub; sinh viên tự tạo issue bằng tay. -->

**Tiêu đề:** [Hiệu năng] Bộ nhớ (RSS) của backend tăng tuyến tính suốt thời gian giữ tải, không đi ngang trong 15 phút: 283 MB ở 2000 người dùng và vẫn tăng khoảng 8 MB/phút

**Loại:** Vấn đề hiệu năng (rủi ro về độ bền; **chưa chứng minh là rò rỉ bộ nhớ**) · **Yêu cầu liên quan:** README của SUT không có yêu cầu nào về bộ nhớ hay thời gian chạy liên tục

## Môi trường và điều kiện đo

| | |
|---|---|
| SUT | EShop backend (`eshop-sut-main/backend`), `node server.js`, cổng 3000, SQLite. Bản phát cho môn học, không có mã commit; README ghi "Phiên bản: 2.0 — Cập nhật: 2026-05-14"; SHA-256 của `backend/server.js`: `47573ce5a6bf9a894748d2bb56cc8d1659ad7acd033fdd6db6b3e4d9473eb487` |
| Node.js / hệ điều hành | v22.23.4 / Ubuntu 24.04.5 LTS, kernel 7.0.0-44 |
| Máy | Một laptop Dell Latitude 3520 (i5-1135G7, 4 nhân 8 luồng, 16 GB RAM, không swap) chạy **cả backend lẫn JMeter**; cắm sạc (`ac_online: 1`, `epp: balance_performance`) |
| Công cụ | Apache JMeter 5.6.3, chế độ dòng lệnh, không plugin, heap 2 GB |
| Workflow | login → tìm kiếm → chi tiết → thêm giỏ → checkout; nghỉ ngẫu nhiên 1–3 giây trước mỗi request (khoảng 0,5 request/giây mỗi người dùng ảo); mỗi vòng mở một kết nối TCP mới ở bước login |
| Dữ liệu | Backend reset trước mỗi lượt, rồi nạp 3500 tài khoản và 200 sản phẩm |
| Cách tính | Percentile nearest-rank trên cột `elapsed` của `.jtl`, tính cả mẫu lỗi; một mẫu thuộc cửa sổ nếu nó bắt đầu trong cửa sổ; giây 0 là dòng `Running the test!` của log JMeter |

## Các bước tái hiện

1. Soak 1500 VU, giữ 15 phút:
   ```
   REPORT_DIR=reports/23120031_Soak_20261201 MIN_AVAIL=6000 scripts/run_scenario.sh 23120031_Soak_20261201 results/23120031_Soak_20261201
   ```
2. Soak 2000 VU, giữ 15 phút: cùng plan, thêm `-Jvu=2000` và tên kết quả `results/23120031_Soak_2000VU_<ngày>`.
3. Đọc cột `node_rss_kb` của file `.monitor.csv` (script `scripts/monitor.py` ghi RSS của tiến trình `node` mỗi giây từ `/proc`).

## Kết quả mong đợi

README của SUT không quy định. Mong đợi tự đặt cho bài endurance: dưới một mức tải cố định, bộ nhớ của tiến trình tăng trong giai đoạn đầu rồi **ổn định quanh một mức**.

## Kết quả thực tế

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
- **Giỏ hàng trong RAM không bao giờ bị xóa** (xem issue về FR-08), nhưng số liệu này **không** cho thấy đó là nguyên nhân.

## Mức độ nghiêm trọng

**Thấp.** Trong mọi lượt đã chạy không có lỗi nào do bộ nhớ; RAM khả dụng của máy không xuống dưới 9 GB. Đây là rủi ro cần một bài soak dài hơn (vài giờ) để xác nhận hoặc loại bỏ, chưa phải một lỗi đã chứng minh.

## Bằng chứng

- Tài nguyên mỗi giây: [`results/23120031_Soak_20261201.monitor.csv`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/results/23120031_Soak_20261201.monitor.csv), [`results/23120031_Soak_2000VU_20261201.monitor.csv`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/results/23120031_Soak_2000VU_20261201.monitor.csv), [`results/23120031_Soak_20261201_pin.monitor.csv`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/results/23120031_Soak_20261201_pin.monitor.csv)
- `.jtl`: [`results/23120031_Soak_20261201.jtl.gz`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/results/23120031_Soak_20261201.jtl.gz), [`results/23120031_Soak_2000VU_20261201.jtl.gz`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/results/23120031_Soak_2000VU_20261201.jtl.gz)
- Báo cáo: [15 Soak 1500 VU](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/15_ket_qua_soak.md) mục 3, [17 Soak 2000 VU](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/17_ket_qua_soak_2000VU.md) mục 4, [13 Soak chạy bằng pin](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/13_ket_qua_soak_pin.md) mục 3

## Ảnh cần đính kèm (sinh viên tự chụp)

1. Các khung hình `htop` của lượt 2000 VU cho thấy cột RES tăng dần: `evidence/soak_2000VU/02…07` (167M → 190M → 226M → 244M → 263M → 279M).
2. (Nên có) Một biểu đồ RSS theo thời gian vẽ từ `monitor.csv` của lượt 2000 VU.
