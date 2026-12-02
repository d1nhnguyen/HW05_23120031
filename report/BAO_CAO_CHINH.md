# HW05 – Performance Testing: báo cáo chính

- **Sinh viên:** 23120031. **Repo bài làm:** https://github.com/d1nhnguyen/HW05_23120031
- **SUT:** backend EShop (Node.js + Express + SQLite), `d1nhnguyen/eshop-sut` commit `85af3ba`, chạy local ở cổng 3000.
- **Workflow được phân công (lựa chọn 1):** đăng nhập → tìm kiếm → xem chi tiết → thêm vào giỏ → đặt hàng.
- **Công cụ:** Apache JMeter 5.6.3, chế độ dòng lệnh, **không dùng plugin**.
- **Video demo (YouTube unlisted):** https://youtu.be/o-azgN8YThE (27 phút 54 giây; xem mục 3.8 để biết video quay lượt chạy nào)
- **Báo cáo này ghép từ 23 báo cáo từng bước** (`report/00` tới `report/22`). Mỗi con số ở đây có nguồn ở báo cáo được dẫn, và ở đó có lệnh để tính lại từ `.jtl` thô. Ai làm gì trong bài: [AI_AUDIT.md](AI_AUDIT.md).

## 1. Tóm tắt

| Câu hỏi | Trả lời | Nguồn |
|---|---|---|
| Hệ thống chịu tải ổn định tới đâu? | **2000 người dùng ảo, 996 request/giây, giữ 15 phút, 0 lỗi trên 958 000 mẫu.** Ở mức này p95 login là 45 ms | [17](17_ket_qua_soak_2000VU.md) |
| Điểm gãy ở đâu? | **2600 người dùng ảo:** p95 login vượt 1 giây ở cả bốn lần đo cắm sạc (1033, 3808, 4350, 3687 ms). Khoảng 2200–2400 chưa xác định | [04](04_do_diem_gay.md), [09](09_ket_qua_stress.md), [14](14_ket_qua_spike_vuot_nguong_cam_sac.md), [20](20_thi_nghiem_wal_ket_qua.md) |
| Hỏng theo kiểu nào? | Chậm đi chứ không từ chối: request chờ 3–5 giây vẫn trả 200. Lỗi duy nhất là không mở được kết nối ở login (30 lỗi trên 650 055 mẫu ở Stress). Backend không chết, không trả 5xx, dữ liệu vẫn đúng | [09](09_ket_qua_stress.md) |
| Có hồi phục sau đột biến không? | Có. Đỉnh 1800 VU: không quá tải. Đỉnh 2600 VU: quá tải chấm dứt trong vòng 5 giây sau khi tải rút | [10](10_ket_qua_spike.md), [14](14_ket_qua_spike_vuot_nguong_cam_sac.md) |
| Bộ nhớ? | RSS của backend tăng tuyến tính khi giữ tải (khoảng 8 MB/phút ở 2000 VU, lên 283 MB), **chưa thấy trần**; về khoảng 100 MB sau khi hết tải. Chưa chứng minh là rò rỉ | [15](15_ket_qua_soak.md), [17](17_ket_qua_soak_2000VU.md) |
| Nguyên nhân gãy? | **Chi phí fsync của mỗi lệnh ghi SQLite.** Một thí nghiệm đối chứng (bật WAL, đổi đúng một file) làm hệ thống không sụp tới 3000 VU, p95 login 5–7 ms. Một cặp lượt chạy; tiêu chí ghi trước | [19](19_thi_nghiem_wal_ke_hoach.md), [20](20_thi_nghiem_wal_ket_qua.md) |
| AI phân tích sai gì? | 6 nhận định sai hoặc quá tự tin, nặng nhất là kết luận "không thiếu năng lực trung bình" từ một phép tính thiếu một nửa số lệnh ghi | [18](18_task2_phan_tich_AI.md) |
| Bug tìm được? | 4 issue mới (#116–#119), 5 lỗi đã có issue từ bài trước được xác nhận lại ở tầng API | [bugs/00_danh_sach.md](../bugs/00_danh_sach.md) |

**Điều phải đọc cùng mọi con số:** JMeter và backend chạy trên cùng một laptop; mỗi mức tải thường chỉ có một lượt; nguồn điện, nhiệt và phần mềm khác trên máy đã làm lệch kết quả nhiều lần (mục 6).

## 2. Môi trường và cách làm

| | | Nguồn |
|---|---|---|
| Máy | Dell Latitude 3520, hostname `home`, i5-1135G7 (4 nhân, 8 luồng), 16 GB RAM, không swap, Ubuntu 24.04.5, kernel 7.0.0-44 | [00](00_hardware.md) |
| Phần mềm | Java 21, Node v22.23.4, JMeter 5.6.3 (heap 2 GB) | [00](00_hardware.md) |
| Dữ liệu | 3500 tài khoản luồng chính, 20 tài khoản cho nhánh đăng nhập sai, 23 từ khóa, 97 dòng đặt hàng, 205 sản phẩm; nạp lại sau mỗi lần reset backend | [02](02_du_lieu_test.md) |
| Workflow | Hai Test Fragment nạp bằng Include Controller; CSV Data Set; nghỉ ngẫu nhiên 1–3 giây trước mỗi request (khoảng 0,5 request/giây mỗi người dùng ảo); mỗi vòng mở một kết nối TCP mới; assertion cho cả mã trả về lẫn nội dung | [03](03_workflow_baseline.md) |
| Nhánh đăng nhập sai | 2 thread, 20 tài khoản riêng; 401 và 403 là kết quả mong đợi. SUT khóa sau **2** lần sai trong **180** giây, khác đặc tả (issue #33, #34) | [01](01_khao_sat_endpoint.md) |
| Chạy và ghi | `scripts/run_scenario.sh`: reset, seed, chạy JMeter, ghi tài nguyên mỗi giây, ghi `meta.json`; dừng nếu máy không cắm sạc | |
| Phân tích | `scripts/analyze_run.py` và `scripts/load_shape.py`, từ `.jtl` thô theo cửa sổ giữ tải. **Không dùng percentile của HTML report** | [09](09_ket_qua_stress.md) mục 3.5 |

Năm test plan, mỗi plan một listener khác nhau:

| Plan | Hình dạng tải | Listener |
|---|---|---|
| `23120031_Baseline_20261130.jmx` | 1 thread, kiểm workflow | View Results Tree |
| `23120031_Load_20261201.jmx` | 1000 VU, ramp 120 giây, tổng 420 giây | Aggregate Report |
| `23120031_Stress_20261201.jmx` | Sáu Thread Group lệch Startup delay: 1000 → 3000 VU, mỗi bậc thêm 400, giữ 90 giây | Summary Report |
| `23120031_Spike_20261201.jmx` | Nền 200 VU; thêm 1600 VU trong 10 giây, giữ 60 giây | Response Time Graph |
| `23120031_Soak_20261201.jmx` | 1500 VU (đổi được), giữ 15 phút | Graph Results |

Tiêu chí, khai trước khi chạy ([04](04_do_diem_gay.md) mục 1.3): **suy giảm** khi p95 của một bước từ 5 lần mức ở 50 VU, hoặc throughput mỗi người dùng giảm trên 10%; **gãy** khi lỗi của một bước từ 1%, hoặc p95 từ 1 giây, hoặc thêm người dùng mà throughput tăng dưới 5%. Ngưỡng 1 giây là tự đặt; tài liệu của SUT không có yêu cầu hiệu năng nào.

## 3. Task 1: kết quả

### 3.1 Dò điểm gãy

19 lượt ngắn từ 50 tới 2900 VU ([04](04_do_diem_gay.md)): ổn định tới 1800 VU (khoảng 900 request/giây); 2000–2400 VU không ổn định (có lượt sạch, có lượt gãy); từ 2600 VU lượt nào cũng gãy. Login chậm trước, checkout chậm sau.

### 3.2 Load (1000 VU), 01/12/2026

| | |
|---|---|
| Mẫu / lỗi | 179 979 / 0 |
| Throughput khi giữ tải | 498,9 request/giây (lý tưởng 500) |
| p95 login / search / chi tiết / cart / checkout khi giữ tải | 23 / 21 / 22 / 5 / 28 ms |
| Đơn trong DB so với checkout thành công | Bằng nhau |

Nguồn: [08](08_ket_qua_load.md). Hệ thống không làm chậm vòng lặp của người dùng ở mức này.

**Lượt Load quay video, 02/12/2026.** Lượt chính thức ngày 01/12 chỉ có ảnh chụp, nên plan Load được chạy lại (không sửa plan) để quay video. Có hai lượt: lượt đầu hợp lệ nhưng hình trong video bị đen do OBS; lượt thứ hai (`Video2`) là lượt xuất hiện trong video demo. Cả hai có phần mềm quay màn hình chạy; lượt chính thức thì không.

| | Chính thức 01/12 | `Load_Video` 02/12 (hình bị đen) | `Load_Video2` 02/12 (trong video) |
|---|---|---|---|
| Mẫu / lỗi | 179 979 / 0 | 180 018 / 0 | 179 717 / 0 |
| Throughput khi giữ tải (request/giây) | 498,9 | 499,1 | 498,0 |
| p95 login / search / chi tiết / cart / checkout (ms) | 23 / 21 / 22 / 5 / 28 | 28 / 26 / 26 / 5 / 31 | 26 / 24 / 25 / 5 / 30 |
| Đơn trong DB so với checkout thành công | Bằng nhau | 35 515 = 35 515 | 35 473 = 35 473 |
| Hình dạng tải | Khớp thiết kế | Khớp thiết kế | Khớp thiết kế |

Cùng cách tính với báo cáo 08 (cửa sổ giây 120–420, mốc `Running the test!`, nearest-rank). Theo cách tính của báo cáo 18 (cửa sổ `[122, 418)`, mốc mẫu đầu, nội suy), lượt `Video2` cho 25 / 23 / 24 / 5 / 29 ms. Hai lượt quay video có p95 cao hơn lượt chính thức 1,07–1,24 lần ở bốn endpoint, nằm trong độ lệch 1,12–1,33 lần đã đo giữa các lượt cùng code ở 1000 VU (báo cáo 21, mục 4.1); **lượt chính thức vẫn là lượt 01/12.** File: `results/23120031_Load_Video_20261202.*`, `results/23120031_Load_Video2_20261202.*`.

### 3.3 Stress (1000 → 3000 VU), 01/12/2026

| Bậc | Request/giây | p95 login | p95 checkout | Lỗi | Kết luận |
|---|---|---|---|---|---|
| 1000 | 499,3 | 19 ms | 26 ms | 0 | Ổn |
| 1400 | 699,1 | 23 ms | 24 ms | 0 | Ổn |
| 1800 | 899,0 | 18 ms | 15 ms | 0 | Ổn |
| 2200 | 1095,8 | 41 ms | 23 ms | 0 | Bắt đầu suy giảm (login vượt 25 ms) |
| **2600** | **1269,5** | **1033 ms** | 55 ms | 0 | **Gãy** theo p95 ≥ 1 giây |
| 3000 | 1138,9 (giảm 10,3%) | 4933 ms | 2757 ms | 28 / 19 435 login | Sụp |

Nguồn: [09](09_ket_qua_stress.md); cửa sổ giữ 90 giây của từng bậc, mốc `Running the test!`. 650 055 mẫu, 30 lỗi, tất cả là không mở được kết nối TCP trong 5 giây ở login. Con số 1033 ms nhạy với mốc cửa sổ: hệ thống chỉ sụp ở 15 giây cuối của bậc; cửa sổ dừng trước lúc sụp cho 511 ms, cửa sổ lệch muộn 1,7 giây cho 2016 ms ([09](09_ket_qua_stress.md) mục 4.0, [18](18_task2_phan_tich_AI.md) mục 7).

### 3.4 Spike (200 → 1800 → 200 VU), 01/12/2026

| | |
|---|---|
| JMeter khởi động 1600 thread | Trong 9,6 giây |
| Mẫu / lỗi | 75 919 / 0 |
| Throughput ở đỉnh | 894,4 request/giây |
| p95 login ở đỉnh | 43 ms |
| Hồi phục | p95 về mức trước đột biến trong vòng 5 giây |

Nguồn: [10](10_ket_qua_spike.md). Có một lần khựng khoảng 1 giây ở đỉnh.

**Lượt bổ sung, đỉnh 2600 VU** ([14](14_ket_qua_spike_vuot_nguong_cam_sac.md)): 1098,2 request/giây, 0 lỗi, p95 login 3808 ms và checkout 1673 ms (quá tải). Quá tải chấm dứt trong vòng 5 giây sau khi tải rút; sau đó p95 về cỡ chục ms nhưng chưa trùng hẳn mức trước đột biến (login 12 so với 7 ms).

### 3.5 Soak (endurance)

| | 1500 VU ([15](15_ket_qua_soak.md)) | 2000 VU ([17](17_ket_qua_soak_2000VU.md)) |
|---|---|---|
| Throughput trong 15 phút giữ tải | 748,6 request/giây | 996,4 request/giây |
| Mẫu / lỗi | 719 640 / 0 | 958 000 / 0 |
| p95 login / checkout | 21 / 22 ms | 45 / 27 ms |
| p95 login: 3 phút đầu → 3 phút cuối | 25 → 23 ms | 45 → 50 ms |
| RSS của backend | 127 → 234 MB, +5,79 MB/phút | 160 → 280 MB (lớn nhất 283), +7,99 MB/phút |
| RSS sau khi hết tải | 92 MB | 100 MB |

- Dự đoán ghi trước cho lượt 2000 VU ("sẽ có ít nhất một phút gãy", tin khoảng 60%) **sai**: không phút nào gãy ([16](16_plan_soak_2000VU.md), [17](17_ket_qua_soak_2000VU.md)).
- Ở 2000 VU có hai đợt login chậm ngắn (299 lần từ 500 ms ở giây 720–722, lâu nhất 1029 ms), tự hết.
- Mức tăng RSS đi theo lượng việc: khoảng 0,64–0,68 kB mỗi vòng workflow ở cả ba lượt Soak.

### 3.6 Ngưỡng chịu tải

| | Mức | Bằng chứng |
|---|---|---|
| **Đầu dưới, đã chứng minh giữ được** | **2000 VU, 996 request/giây, 15 phút, 0 lỗi** | Soak 2000 VU |
| Mức thoải mái | 1500–1800 VU: p95 mọi bước không quá 23 ms | Soak 1500 VU, Stress bậc 1800 |
| **Đầu trên, đã thấy gãy** | **2600 VU** | Stress, Spike vượt ngưỡng, đợt dò, lượt đối chứng |
| Chưa xác định | 2200–2400 VU | 2200 sạch ở Stress, gãy ở đợt dò và ở lượt đối chứng |
| **Bộ nhớ** | 283 MB và vẫn tăng khoảng 8 MB/phút; **chưa thấy trần** | Soak 2000 VU |

Hai đầu không cùng loại bằng chứng: đầu dưới là 15 phút giữ tải, đầu trên là các lần giữ 60–120 giây.

### 3.7 Hai lượt hỏng vì chạy bằng pin

Hai lượt bổ sung ngày 01/12 vô tình chạy khi máy không cắm sạc ([12](12_ket_qua_spike_vuot_nguong.md), [13](13_ket_qua_soak_pin.md)). Kết quả được giữ nguyên, đổi tên thêm hậu tố `_pin`, và chạy lại khi cắm sạc. Cùng 1500 VU: p95 login 2693 ms khi dùng pin, 21 ms khi cắm sạc. Từ đó `run_scenario.sh` dừng nếu máy không cắm sạc.

### 3.8 Video demo

https://youtu.be/o-azgN8YThE, một video dài 27 phút 54 giây, hình giữ nguyên tốc độ, gồm ba phần:

| Phần | Lượt chạy được quay | Có phải lượt chính thức? | Số liệu của lượt đó ở |
|---|---|---|---|
| Spike | Lượt chính thức 01/12 | **Có** | Mục 3.4, [báo cáo 10](10_ket_qua_spike.md) |
| Stress | **Lượt đối chứng 02/12**, cùng plan | **Không.** Lượt Stress chính thức 01/12 không được quay video | [Báo cáo 20](20_thi_nghiem_wal_ket_qua.md): sụp từ giây 517, p95 login ở bậc 2600 là 3687 ms, 46 lỗi. Xấu hơn lượt chính thức ở mục 3.3 |
| Load | **Lượt quay lại 02/12** (`Load_Video2`), cùng plan | **Không** | Bảng ngay dưới mục 3.2 |

Người xem video vì vậy sẽ thấy ở phần Stress và Load các con số khác với lượt chính thức trong báo cáo này; chúng thuộc các lượt ghi ở bảng trên.

Cách làm video (theo nội dung do phiên AI rà soát soạn, sinh viên duyệt): kịch bản thuyết minh do phiên AI rà soát soạn; **sinh viên đọc bằng giọng của mình**, thu bằng điện thoại; phiên AI rà soát ghép lời vào hình bằng `ffmpeg`, dùng nhận dạng giọng nói (faster-whisper) để xác định vị trí từng câu. Phiên executor không tham gia làm video và chưa xem video.

## 4. Nguyên nhân gãy: thí nghiệm WAL

Giả thuyết đến từ Task 2: mỗi vòng workflow có **hai** lệnh ghi SQLite (một `UPDATE users` ẩn trong login, một `INSERT orders` ở checkout), và backend không đặt `PRAGMA` nào nên mỗi lệnh ghi là một transaction có fsync. Đo riêng: 438–497 lệnh ghi mỗi giây; nhu cầu ở 2600 VU là khoảng 512.

Thí nghiệm ([19](19_thi_nghiem_wal_ke_hoach.md), [20](20_thi_nghiem_wal_ket_qua.md)): cùng plan Stress, cùng buổi, hai bản backend khác nhau đúng một chỗ (bản thứ hai bật `journal_mode = WAL` và `synchronous = NORMAL`). Tiêu chí bác bỏ và script đánh giá được commit 17 phút trước lượt đầu.

| Bậc | Request/giây, gốc → WAL | p95 login, gốc → WAL | Lỗi |
|---|---|---|---|
| 2200 | 1092,0 → 1099,7 | 115,7 → 4 ms | 0 → 0 |
| 2600 | 1102,1 → 1298,3 | 3687 → 5 ms | 0 → 0 |
| 3000 | 1074,0 → 1498,7 | 5382 → 7 ms | 46 → 0 |

**Theo tiêu chí ghi trước: giả thuyết được ủng hộ.** Giới hạn: một cặp lượt; cả hai lượt có phần mềm quay màn hình (khác kế hoạch); lượt đối chứng xấu hơn lượt Stress chính thức; bản vá đổi hai thiết lập cùng lúc; plan dừng ở 3000 VU nên chưa biết điểm gãy mới. WAL + NORMAL đổi cả độ bền dữ liệu, nên đây là kết luận về nguyên nhân, không phải khuyến nghị cấu hình.

Quan sát thêm, ngoài tiêu chí: WAL làm nhanh cả endpoint chỉ đọc ở tải thấp (p95 search ở 1000 VU: 22 → 3 ms), và đợt nhiễu chu kỳ biến mất.

## 5. Task 2: AI phân tích sai gì và vì sao

Một phiên AI riêng (Claude Code, `claude-fable-5-2`) nhận ba file `.jtl`, ba `statistics.json` và các test plan, **không có mã nguồn backend, không có số liệu tài nguyên, không có các lượt bổ sung**, với một prompt duy nhất. Một phiên AI khác rà soát bản phân tích đó bằng cách tính lại từ `.jtl` và đối chiếu mã nguồn. Chi tiết: [18](18_task2_phan_tich_AI.md); nguyên văn hai bản ở `task2/`.

**Số liệu AI tính đều đúng** (một chỗ lệch 1 đơn vị). AI cũng tự tránh được bẫy percentile của HTML report và bẫy tỉ lệ lỗi. Sai ở phần diễn giải:

| # | AI viết | Thực tế | Vì sao sai |
|---|---|---|---|
| S1 | "Hệ thống sụp vì tải đến theo cục chứ không phải vì thiếu năng lực trung bình" | Phép tính thiếu một nửa số lệnh ghi: login cũng ghi vào SQLite. Thí nghiệm WAL sau đó cho thấy nâng năng lực ghi thì hết sụp | Không có mã nguồn; lệnh ghi của login không lộ ra ở thời gian phản hồi vì server trả kết quả trước khi ghi xong |
| S2 | "Server hoàn thành tối đa 600–720 checkout mỗi giây" là năng lực | 720 là hàng đợi xả ra sau một đợt khựng, không phải tốc độ duy trì | Lấy giá trị đỉnh làm năng lực |
| S3 | Login hỏng trước "vì là request duy nhất đi qua kết nối mới" | Chưa có bằng chứng; mã nguồn cho một cách giải thích khác (login chạy 2 lệnh SQL) | Viết giả thuyết thành khẳng định |
| S4 | "Checkout là nơi hàng đợi hình thành" | Ở bậc 2600, p95 checkout là 43 ms trong khi login là 511 ms | Gộp hai giai đoạn trước và sau khi sụp |
| S5, S6 | Hai chỗ không thống nhất và lệch 1 đơn vị | | Sơ suất |

Ba nhóm nguyên nhân theo đề:

- **Chất lượng prompt:** không cấp mã nguồn, số liệu tài nguyên và các lượt bổ sung. Đây là thiếu sót có chủ ý của cách thiết kế Task 2.
- **Giới hạn của model:** viết giả thuyết thành khẳng định; lấy giá trị đỉnh làm năng lực. Phiên executor của chính bài này cũng mắc lỗi cùng loại (viết chu kỳ gửi lại SYN là "1 giây và 3 giây" theo kiến thức chung, trong khi máy gửi lại mỗi giây; đã sửa ở báo cáo 04 và 14).
- **Đặc tính của endpoint:** login có lệnh ghi ẩn và trả kết quả trước khi ghi xong; checkout thì chờ ghi xong, nên trông như endpoint ghi duy nhất.

Trong 14 đề xuất tối ưu của AI: 9 khả thi (trong đó bật WAL là đúng chỗ và lợi ích lớn nhất), 2 không áp dụng được vì giả định sai về code, 1 không có tác dụng trong bài test, 1 không cần thiết, 1 ngoài phạm vi.

**Bản rà soát cũng có lỗi:** phiên executor phát hiện 9 chỗ không khớp với dữ liệu khi đưa nó vào repo, và bản rà soát được sửa bốn lần ([18](18_task2_phan_tich_AI.md) mục 10). Sinh viên rà soát và đồng ý với các nhận định S1–S4.

## 6. Task 3: kiểm thử hiệu năng liên tục

Đề xuất, không triển khai ([21](21_task3_kiem_thu_hieu_nang_lien_tuc.md)):

| | |
|---|---|
| Kích hoạt | Pull request và push vào nhánh chính; lịch hằng đêm |
| Khi nào chạy | Chỉ khi đổi `backend/server.js`, `database.js`, `package.json`, `package-lock.json` |
| Tầng 1, mỗi commit backend | Một cặp A/B cùng phiên trên máy đo riêng: commit baseline rồi commit ứng viên, mỗi lượt 1000 VU khoảng 2,5 phút |
| Tầng 2 | Load, Stress, Spike mỗi đêm và ngay khi `database.js` đổi (khoảng 44 phút); Soak hằng tuần |
| Quy tắc | p95 từng endpoint lệch từ 1,5 lần **và** từ 10 ms. Chậm đi: cảnh báo hồi quy. Nhanh lên: thông báo cải thiện, cập nhật số tham chiếu |
| Kết luận hồi quy | Cần một cặp A/B thứ hai, trừ khi chậm đi từ 10 lần. Chỉ cảnh báo, chưa chặn merge |

Ngưỡng rút từ dữ liệu của repo: ba lượt cùng code ở 1000 VU cho p95 lệch nhau 1,12–1,33 lần (tới 1,5 lần giữa các cửa sổ 86 giây). Quy tắc được thử trên 54 trường hợp: không báo sai trên 32 cặp cùng code ở 1000 VU; **báo sai 6 trên 10 cặp cùng code từ 2200 VU trở lên**, nên bậc tải cao không được dùng để cảnh báo; bỏ sót 2 trên 12 ở cặp khác code (đều ở 1800 VU). Script so cặp A/B (`task3/so_baseline.py`) đã chạy thử trên bốn cặp có sẵn. Cỡ mẫu rất nhỏ: ba lượt cùng code, một cặp khác code.

Các nguồn báo động giả đã thật sự xảy ra trong bài và cách mô hình xử lý: chạy bằng pin, phần mềm quay màn hình, hạ xung vì nhiệt, đợt nhiễu chu kỳ, percentile của HTML report, tỉ lệ lỗi không phản ánh mức hỏng, khác mốc cửa sổ, và độ lệch lớn giữa các lượt cùng code khi sát điểm gãy.

## 7. Bug và vấn đề hiệu năng

Chi tiết và ảnh chụp trang GitHub: [bugs/00_danh_sach.md](../bugs/00_danh_sach.md), `bugs/screenshots_github/`.

| Issue | Mã | Nội dung | Mức độ |
|---|---|---|---|
| [#116](https://github.com/d1nhnguyen/eshop-sut/issues/116) | BUG-70, SEC-01 | Response của login chứa mật khẩu dạng rõ; mật khẩu lưu dạng rõ | Major |
| [#117](https://github.com/d1nhnguyen/eshop-sut/issues/117) | BUG-71, SEC-05 | SQL injection ở tìm kiếm: đọc được email và mật khẩu mọi tài khoản không cần đăng nhập | Critical |
| [#118](https://github.com/d1nhnguyen/eshop-sut/issues/118) | BUG-72, FR-12 | `POST/PUT/DELETE /api/products` không yêu cầu token | Critical |
| [#119](https://github.com/d1nhnguyen/eshop-sut/issues/119) | BUG-73, PERF | Từ 2600 người dùng đồng thời, login chờ nhiều giây dù CPU backend chưa đầy; có bình luận bổ sung về thí nghiệm WAL | Major |

Năm lỗi khác được tái hiện ở tầng API nhưng đã có issue từ các bài trước, nên không tạo lại ([bugs/da_biet.md](../bugs/da_biet.md)): khóa tài khoản sai đặc tả (#33, #34), checkout nhận `total_amount` của client (#5), giỏ không xóa sau checkout (#4), thêm cùng sản phẩm tạo dòng mới (#54), đăng ký trùng email (#20). 13 hành vi mà đặc tả không quy định được ghi là quan sát, không gọi là lỗi ([bugs/quan_sat.md](../bugs/quan_sat.md)).

## 8. Agent Skill

[`.claude/skills/eshop-perf-test/SKILL.md`](../.claude/skills/eshop-perf-test/SKILL.md) đóng gói quy trình của bài cho một nhóm endpoint bất kỳ của EShop, trỏ tới các script có sẵn. **Skill chưa được chạy thử trên nhóm endpoint nào và không có video demo** ([22](22_agent_skill.md)).

## 9. Giới hạn chung và việc chưa làm

| Nội dung | Tình trạng |
|---|---|
| JMeter và backend cùng một laptop | Mọi ngưỡng là của cấu hình này |
| Số lượt chạy | Mỗi mức tải thường một lượt; 2000–2600 VU đã cho kết quả khác nhau giữa các lượt cùng code |
| Điều kiện máy | Nguồn điện, hạ xung vì nhiệt và phần mềm quay màn hình đều đã làm lệch kết quả ít nhất một lần |
| Vì sao login chậm trước checkout | Chưa xác định |
| Điểm gãy của bản WAL | Chưa biết; plan dừng ở 3000 VU |
| RSS khi giữ tải lâu hơn 15 phút | Chưa biết |
| Ảnh report view Graph Results của plan Soak | Chưa có |
| Agent Skill | Chưa chạy thử; **không có video demo** |
| Video của hai lượt chạy bằng pin | Đã bị xóa nhầm; còn các khung hình đã cắt |

## 10. Danh mục báo cáo từng bước

| Bước | Báo cáo |
|---|---|
| Cấu hình máy | [00](00_hardware.md) |
| Khảo sát endpoint | [01](01_khao_sat_endpoint.md) |
| Dữ liệu test | [02](02_du_lieu_test.md) |
| Workflow và baseline | [03](03_workflow_baseline.md) |
| Dò điểm gãy | [04](04_do_diem_gay.md) |
| Plan Load, Stress, Spike, Soak | [05](05_plan_load.md), [06](06_plan_stress.md), [07](07_plan_spike.md), [11](11_plan_soak.md) |
| Kết quả Load, Stress, Spike | [08](08_ket_qua_load.md), [09](09_ket_qua_stress.md), [10](10_ket_qua_spike.md) |
| Hai lượt chạy bằng pin | [12](12_ket_qua_spike_vuot_nguong.md), [13](13_ket_qua_soak_pin.md) |
| Spike vượt ngưỡng, Soak 1500 VU, Soak 2000 VU | [14](14_ket_qua_spike_vuot_nguong_cam_sac.md), [15](15_ket_qua_soak.md), [16](16_plan_soak_2000VU.md), [17](17_ket_qua_soak_2000VU.md) |
| Task 2 | [18](18_task2_phan_tich_AI.md) |
| Thí nghiệm WAL | [19](19_thi_nghiem_wal_ke_hoach.md), [20](20_thi_nghiem_wal_ket_qua.md) |
| Task 3 | [21](21_task3_kiem_thu_hieu_nang_lien_tuc.md) |
| Agent Skill | [22](22_agent_skill.md) |
| Ai làm gì, lỗi của AI | [AI_AUDIT.md](AI_AUDIT.md) |
