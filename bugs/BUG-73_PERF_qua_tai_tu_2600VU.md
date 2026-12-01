<!-- Bản nháp issue cho repo d1nhnguyen/eshop-sut. Đã đối chiếu với 115 issue có sẵn ngày 01/12/2026: chưa có issue nào về nội dung này. Sinh viên tự tạo issue bằng tay. -->

**Tiêu đề:** [PERF] [BUG-73] Từ 2600 người dùng đồng thời, login chờ nhiều giây (p95 1–5 giây) dù CPU của backend chưa đầy; ở 3000 người dùng throughput giảm và có lỗi không mở được kết nối

**Nhãn:** `HW05` (repo `d1nhnguyen/eshop-sut` chưa có nhãn này; cần tạo trước)

**Người báo:** 23120031 · **Ngày:** 2026-12-01 · **Thành phần:** Backend – `POST /api/login`, `POST /api/checkout` dưới tải · **Mức độ / Ưu tiên:** Major / Trung bình · **Tái hiện được:** ở mọi lượt cắm sạc đã chạy từ 2600 VU trở lên (3 lượt ở 2600 VU, 1 lượt ở 2900, 1 lượt ở 3000)

**Loại:** Vấn đề hiệu năng · **Yêu cầu liên quan:** README của SUT **không có** yêu cầu hiệu năng nào; đối chiếu với tiêu chí tự đặt của bài kiểm thử (xem "Kết quả mong đợi"). Endpoint: `POST /api/login` (FR-02), `POST /api/checkout` (FR-08)

## Môi trường và điều kiện đo

| | |
|---|---|
| SUT | EShop backend, `d1nhnguyen/eshop-sut` commit `85af3ba` (bản `eshop-sut-main` chạy local; `backend/server.js` và `backend/database.js` trùng từng byte với commit này), `node server.js`, cổng 3000, SQLite |
| Node.js / hệ điều hành | v22.23.4 / Ubuntu 24.04.5 LTS, kernel 7.0.0-44 |
| Máy | Một laptop Dell Latitude 3520 (i5-1135G7, 4 nhân 8 luồng, 16 GB RAM, không swap) chạy **cả backend lẫn JMeter**; cắm sạc (`ac_online: 1`, `epp: balance_performance`) |
| Công cụ | Apache JMeter 5.6.3, chế độ dòng lệnh, không plugin, heap 2 GB |
| Workflow | login → tìm kiếm → chi tiết → thêm giỏ → checkout; nghỉ ngẫu nhiên 1–3 giây trước mỗi request (khoảng 0,5 request/giây mỗi người dùng ảo); mỗi vòng mở một kết nối TCP mới ở bước login |
| Dữ liệu | Backend reset trước mỗi lượt, rồi nạp 3500 tài khoản và 200 sản phẩm |
| Cách tính | Percentile nearest-rank trên cột `elapsed` của `.jtl`, tính cả mẫu lỗi; một mẫu thuộc cửa sổ nếu nó bắt đầu trong cửa sổ; giây 0 là dòng `Running the test!` của log JMeter |

## Các bước tái hiện

Mỗi lượt mất 4–13 phút và phải chạy khi máy cắm sạc.

1. Stress, bậc thang 1000 → 3000 VU, mỗi bậc thêm 400 VU, giữ 90 giây:
   ```
   REPORT_DIR=reports/23120031_Stress_20261201 MIN_AVAIL=6000 scripts/run_scenario.sh 23120031_Stress_20261201 results/23120031_Stress_20261201
   ```
2. Spike 200 → 2600 VU trong 10 giây, giữ 60 giây:
   ```
   REPORT_DIR=reports/23120031_Spike_20261201_vuot_nguong MIN_AVAIL=6000 scripts/run_scenario.sh 23120031_Spike_20261201 results/23120031_Spike_20261201_vuot_nguong -JburstVu=2400
   ```
3. Phân tích bằng `scripts/analyze_run.py` với các cửa sổ ghi trong báo cáo 09 và 14.

## Kết quả mong đợi

README của SUT không quy định thời gian đáp ứng, throughput hay số người dùng đồng thời. Tiêu chí dưới đây là **tự đặt** cho bài này, khai trước khi chạy ở [báo cáo dò, mục 1.3](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/04_do_diem_gay.md):

- "Gãy" khi p95 của một bước ≥ 1 giây, hoặc tỉ lệ lỗi của một bước ≥ 1%, hoặc thêm người dùng mà throughput tăng dưới 5%.
- Mức so sánh: ở 2000 VU hệ thống giữ 996 request/giây trong 15 phút với p95 login 45 ms và 0 lỗi.

Mong đợi hợp lý: khi tải vượt sức phục vụ, thời gian đáp ứng tăng dần tương ứng với mức quá tải, và backend dùng hết CPU của nó trước khi request phải chờ nhiều giây.

## Kết quả thực tế

Số liệu từ `.jtl` thô, giai đoạn giữ tải của từng mức:

| Lượt (01/12/2026, cắm sạc) | VU | Request/giây | Login: trung vị / p95 / p99 (ms) | Checkout: p95 (ms) | Lỗi | CPU luồng chính `node` |
|---|---|---|---|---|---|---|
| Soak bổ sung (15 phút) | 2000 | 996,4 | 7 / 45 / 118 | 27 | 0 | 46,2% |
| Stress bậc 4 (90 giây) | 2200 | 1095,8 | 5 / 41 / 92 | 23 | 0 | 44,1% |
| **Stress bậc 5** (90 giây) | **2600** | 1269,5 | 37 / **1033** / 3549 | 55 | 0 | 47,6% |
| **Spike vượt ngưỡng** (60 giây) | **2600** | 1098,2 | 590 / **3808** / 4675 | **1673** | 0 | 43,7% |
| **Stress bậc 6** (90 giây) | **3000** | **1138,9** (giảm 10,3% dù thêm 400 VU) | 1323 / **4933** / 5535 | **2757** | 28 / 19 435 login (0,14%) | 40,0% |

Thêm từ đợt dò ngày 30/11 (cùng máy, giữ 120 giây): 2600 VU cho p95 login 4350 ms, checkout 2401 ms; 2900 VU cho p95 login 5637 ms và 1,72% lỗi.

- **Login là bước chậm trước, checkout chậm sau.** Search, chi tiết và giỏ hàng giữ p95 dưới 60 ms ở bậc 2600 VU của Stress.
- **Request chờ trong khi backend chưa bận hết:** luồng chính của `node` chỉ dùng 40–48% một lõi ở các mức quá tải; máy còn lõi rảnh.
- **Thứ tự hỏng:** login chờ sau khi kết nối đã mở; sau đó hàng chờ nhận kết nối tràn và gói SYN phải gửi lại (ở Spike 2600 VU: 19,3% số lần login mất ≥ 900 ms chỉ để mở kết nối; 4792 lần tràn hàng chờ).
- **Kiểu lỗi duy nhất:** `org.apache.http.conn.ConnectTimeoutException`, không mở được kết nối TCP trong 5 giây, tất cả ở login (30 mẫu trong cả lượt Stress). Backend không trả mã 5xx nào và không chết.
- **Khi tải còn nguyên thì không tự hồi phục; khi tải rút thì hết trong vòng 5 giây** (Spike: p95 login 3558 ms ở giây 125–130, 30 ms ở giây 130–135).
- **Dữ liệu vẫn đúng:** số đơn trong DB bằng số checkout thành công ở mọi lượt.

Điều chưa biết:

- **Nguyên nhân gốc chưa xác định.** Các giả thuyết (vòng lặp sự kiện bị chặn bởi lệnh ghi SQLite đồng bộ, đĩa, nhiễu từ JMeter chạy cùng máy) ghi ở [báo cáo dò, mục 6.3](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/04_do_diem_gay.md); chưa giả thuyết nào được kiểm chứng.
- **Ngưỡng chính xác nằm giữa 2000 và 2600 VU.** 2200 VU sạch ở Stress nhưng gãy ở đợt dò.
- **Con số p95 1033 ms của Stress bậc 5 nhạy với mốc cửa sổ:** hệ thống chỉ sụp ở 15 giây cuối của bậc; dịch cửa sổ muộn 1,7 giây cho 2016 ms ([báo cáo 09, mục 4.0](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/09_ket_qua_stress.md)).
- **Máy sinh tải và backend chung một laptop,** và CPU có lúc bị hạ xung do nhiệt. Ngưỡng tuyệt đối là của cấu hình này.

## Mức độ nghiêm trọng

**Major / Trung bình.** Vượt khoảng 2600 người dùng đồng thời, người dùng chờ nhiều giây để đăng nhập và thanh toán; ở 3000 một phần nhỏ không kết nối được. Không mất dữ liệu, không có lỗi 5xx, và hệ thống hồi phục ngay khi tải giảm. Không xếp cao hơn vì README không đặt mục tiêu tải, và ngưỡng đo được phụ thuộc vào máy thử.

## Bằng chứng

- `.jtl` thô: [`results/23120031_Stress_20261201.jtl`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/results/23120031_Stress_20261201.jtl), [`results/23120031_Spike_20261201_vuot_nguong.jtl`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/results/23120031_Spike_20261201_vuot_nguong.jtl), [`results/23120031_Soak_2000VU_20261201.jtl.gz`](https://github.com/d1nhnguyen/HW05_23120031/blob/main/results/23120031_Soak_2000VU_20261201.jtl.gz)
- Báo cáo: [09 Stress](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/09_ket_qua_stress.md), [14 Spike vượt ngưỡng](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/14_ket_qua_spike_vuot_nguong_cam_sac.md), [04 dò điểm gãy](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/04_do_diem_gay.md), [17 Soak 2000 VU](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/17_ket_qua_soak_2000VU.md)
- HTML report của JMeter: `reports/23120031_Stress_20261201/`, `reports/23120031_Spike_20261201_vuot_nguong/` (percentile trong HTML report chỉ tính trên 20 000 mẫu cuối của mỗi sampler; số trong issue này lấy từ `.jtl`)

## Ảnh cần đính kèm (sinh viên tự chụp)

Hai ảnh có sẵn trong repo, kéo thẳng vào issue:

1. `evidence/stress/09_summary_report_gui.png`: Summary Report của lượt Stress trong GUI của JMeter.
2. `evidence/spike_vuot_nguong/05_giay126_cuoi_dinh_khong_loi.png`: giây 126 của Spike vượt ngưỡng, terminal JMeter và `htop` trong cùng khung hình (`Avg: 298 ... Max: 4950`, `node` 39,6% CPU).

Ảnh nên chụp thêm:

3. Ảnh JMeter và `htop` trong cùng khung hình ở bậc 5 hoặc 6 của Stress (đã có trong `evidence/stress/`, ví dụ `06_16-45-23_vua_het_bac5_2600VU.png`).
4. Biểu đồ "Response Times Over Time" trong HTML report của lượt Stress (mở `reports/23120031_Stress_20261201/index.html`, mục Charts → Over Time).
