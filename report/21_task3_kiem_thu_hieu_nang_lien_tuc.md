# Task 3: đề xuất mô hình kiểm thử hiệu năng liên tục cho backend EShop

- **Đây là đề xuất.** Không có gì được triển khai, không có workflow nào từng chạy, và không có file nào được thêm vào repo `d1nhnguyen/eshop-sut`.
- **Mọi ngưỡng đều rút từ dữ liệu của repo này** bằng [`task3/do_lech_va_thu_quy_tac.py`](../task3/do_lech_va_thu_quy_tac.py); output ở [`task3/do_lech_va_thu_quy_tac.out.txt`](../task3/do_lech_va_thu_quy_tac.out.txt). Chỗ nào là phán đoán thì ghi là phán đoán.
- **Cỡ mẫu rất nhỏ:** chỉ có ba lượt chạy trên cùng một code (backend gốc) ở 1000 VU, và một cặp lượt khác code. Các ngưỡng dưới đây là điểm xuất phát, phải được đo lại khi có thêm lượt chạy.
- **Ai viết:** phiên executor (Claude Code, session `bfeefbea-0d4e-4976-b89f-e5037f552cdf`) soạn theo yêu cầu do sinh viên chuyển tới. Mục 9 để trống cho sinh viên quyết định.

## 0. Tóm tắt mô hình

| Câu hỏi của đề | Đề xuất |
|---|---|
| Sự kiện nào kích hoạt? | Pull request và push vào nhánh chính của repo SUT; lịch hằng đêm; chạy tay |
| Khi nào chạy test? | Chỉ khi commit đổi `backend/server.js`, `backend/database.js`, `backend/package.json` hoặc `package-lock.json`. Tài liệu và frontend: không chạy |
| Chạy gì? | **Tầng 1** (mỗi commit backend): một lượt ngắn 1000 VU, khoảng 2,5 phút. **Tầng 2** (hằng đêm): Load, Stress, Spike, khoảng 44 phút; hằng tuần thêm Soak |
| Báo hồi quy p95 thế nào? | So p95 từng endpoint ở cửa sổ giữ tải 1000 VU với baseline của nhánh chính, tính từ `.jtl` thô. Hai phương án ngưỡng ở mục 4; sinh viên chọn ở mục 9 |
| Cần mấy lượt mới kết luận? | Một lượt đủ để cho **đạt**. Để kết luận **hồi quy** cần ba lượt: lượt báo nghi ngờ, rồi một cặp A/B chạy cùng phiên |
| Bậc tải cao (từ 2200 VU) có dùng để chặn không? | **Không.** Dữ liệu cho thấy hai lượt cùng code lệch nhau tới 7 lần ở đó (mục 4.2) |

## 1. Theo dõi commit của SUT

| Sự kiện | Dùng để | Ghi chú |
|---|---|---|
| `pull_request` vào nhánh chính | Tầng 1, trước khi merge | Kết quả hiện ngay trên PR |
| `push` vào nhánh chính | Tầng 1, và cập nhật dải baseline nếu đạt | Bắt cả commit đẩy thẳng không qua PR |
| `schedule`, hằng đêm | Tầng 2 trên commit mới nhất của nhánh chính | Chỉ chạy nếu nhánh chính có commit backend mới từ lần chạy đầy đủ trước |
| `workflow_dispatch`, hoặc nhãn `perf-full` trên PR | Tầng 2 theo yêu cầu | Cho thay đổi lớn về đường ghi DB, như bản vá WAL |

Hiện trạng: repo `d1nhnguyen/eshop-sut` chỉ có hai commit (`2f9bf2b` và `85af3ba`, cùng ngày 15/05/2026), nên chưa có lịch sử commit nào để thử mô hình trên đó. "Commit khác code" duy nhất có dữ liệu là bản vá WAL ở [báo cáo 19](19_thi_nghiem_wal_ke_hoach.md).

File minh họa [`task3/perf.yml.example`](../task3/perf.yml.example) viết các sự kiện này theo cú pháp GitHub Actions. **Nó chưa từng chạy** và không nằm trong `.github/workflows`.

## 2. Quyết định có chạy test hay không

### 2.1 Theo file thay đổi

| File thay đổi | Chạy? | Lý do |
|---|---|---|
| `backend/server.js` | Tầng 1 | Chứa mọi route của workflow. Lệnh `UPDATE` ẩn trong login, thứ quyết định một nửa số lệnh ghi, nằm ở đây ([báo cáo 18](18_task2_phan_tich_AI.md), S1) |
| `backend/database.js` | Tầng 1, và **đề nghị tầng 2** | Một thay đổi 12 dòng ở file này (bật WAL) đổi p95 login ở 2600 VU từ 3687 xuống 5 ms ([báo cáo 20](20_thi_nghiem_wal_ket_qua.md)) |
| `backend/package.json`, `package-lock.json` | Tầng 1 | Đổi phiên bản `sqlite3` hay `express` có thể đổi hành vi dưới tải; chưa có dữ liệu nào trong repo về trường hợp này (phán đoán) |
| `README.md`, `api_specification.md`, `PROJECT_GUIDE.md`, `setup_guide.md` | Không | Không ảnh hưởng tới backend đang chạy |
| `frontend-web/`, `frontend-admin/`, `frontend-mobile/` | Không | Test hiệu năng của bài này gọi thẳng API, không qua frontend |
| File khác trong `backend/` (ví dụ `test_profile.js`) | Tầng 1 | Mặc định an toàn: thà chạy thừa một lượt 2,5 phút |

Một điểm phải nói rõ: quy tắc theo đường dẫn file **không bắt được thay đổi ngoài repo**, như nâng phiên bản Node hay đổi máy chạy. Lượt hằng đêm của tầng 2 là lưới đỡ cho các trường hợp đó.

### 2.2 Phân tầng, với thời lượng thật

Thời lượng lấy từ trường `wall_s` của `meta.json` (từ lúc JMeter bắt đầu tới lúc sinh xong HTML report). Reset và seed 3500 tài khoản mất thêm 5–15 giây ở hai lượt ngày 02/12.

| Kịch bản | Lượt đã chạy | `wall_s` | `.jtl` thô | Số mẫu |
|---|---|---|---|---|
| Thử 75 VU, 2 phút | `thu_goc_75VU`, `thu_WAL_75VU` | 123 và 123 giây | 0,55 MB | 4038 và 4046 |
| Load, 1000 VU | 01/12 | 428 giây | 25,2 MB | 179 979 |
| Spike, đỉnh 1800 VU | 01/12 | 256 giây | 10,4 MB | 75 919 |
| Spike, đỉnh 2600 VU | 01/12 (cắm sạc) | 258 giây | 12,6 MB | 90 456 |
| Stress, 1000 → 3000 VU | 01/12; đối chứng 02/12; WAL 02/12 | 741, 741, 742 giây | 86,8; 84,1; 92,4 MB | 650 055; 628 575; 696 925 |
| Soak 1500 VU, 15 phút | 01/12 (cắm sạc) | 1043 giây | 101,3 MB (nén: 7,7 MB) | 719 640 |
| Soak 2000 VU, 15 phút | 01/12 | 1049 giây | 135,3 MB (nén: 10,7 MB) | 958 000 |

| Tầng | Khi nào | Nội dung | Thời lượng | Dùng để |
|---|---|---|---|---|
| **0** | Commit không đụng backend | Không chạy | 0 | |
| **1, lượt ngắn** | Mỗi commit backend | 1000 VU, ramp 30 giây, giữ 90 giây. Cùng hình dạng với bậc 1 của bài Stress. Lệnh: plan Soak với `-Jvu=1000 -Jramp=30 -Jduration=120` | Khoảng 2,5 phút (120 giây tải, cộng reset, seed và khởi động JMeter) | **Chặn merge** theo mục 3 và 4 |
| **2, đầy đủ** | Hằng đêm trên nhánh chính | Load, Stress, Spike như ba lượt chính thức | 428 + 741 + 256 = 1425 giây, cộng hai quãng nghỉ 10 phút: khoảng 44 phút | Ghi xu hướng; tìm điểm gãy; **không chặn** |
| **2+, độ bền** | Hằng tuần | Soak 1500 VU, 15 phút | Khoảng 17,5 phút | Theo dõi RSS và p95 đầu so với cuối lượt |

- **Lượt ngắn đúng cấu hình này chưa từng được chạy.** Dữ liệu gần nhất là 120 giây đầu của các lượt Stress (cùng 1000 VU, cùng ramp 30 giây): 52 800 và 52 611 mẫu, khoảng 7,0 MB.
- **Vì sao 1000 VU:** đây là mức duy nhất có ba lượt cùng code để đo độ lệch, và nó nằm xa điểm gãy (2600 VU). Mục 4.2 cho thấy càng gần điểm gãy thì hai lượt cùng code càng lệch nhau.
- **Vì sao nghỉ 10 phút giữa các lượt:** các lượt ngày 01/12 và 02/12 đều được chạy cách nhau ít nhất chừng đó để CPU nguội; đây là thói quen đã dùng, chưa đo xem cần bao lâu.

## 3. Báo hồi quy p95: so với gì, tính trên cửa sổ nào

| Thành phần | Đề xuất | Căn cứ |
|---|---|---|
| **Số đo** | p95 của `elapsed`, riêng từng endpoint (login, search, chi tiết, cart, checkout), tính từ `.jtl` thô | HTML report của JMeter chỉ tính percentile trên 20 000 mẫu cuối của mỗi sampler ([báo cáo 09](09_ket_qua_stress.md), mục 3.5) |
| **Cửa sổ** | Giây 32 tới 118 của lượt ngắn, mốc là mẫu đầu tiên của `.jtl`; mẫu thuộc cửa sổ nếu **bắt đầu** trong đó | Bỏ ramp-up 30 giây và 2 giây cuối; cùng cửa sổ với bậc 1 của Stress nên so được với dữ liệu đã có |
| **Baseline** | Dải p95 của các lượt tầng 1 **hợp lệ** gần nhất trên nhánh chính, cùng máy đo | Một lượt đơn lẻ làm baseline thì bản thân nó lệch 1,12–1,33 lần so với lượt khác cùng code (mục 4.1) |
| **Ngưỡng** | Hai phương án ở mục 4.4 | |
| **Điều kiện đi trước p95** | 0 lỗi; số đơn trong DB bằng số checkout thành công; throughput từ 99% mức lý tưởng trở lên | Bảy cửa sổ 1000 VU đã đo cho 497,8–499,5 request/giây so với lý tưởng 500, tức thấp nhất 99,56% |
| **Số lượt để kết luận** | Đạt: 1 lượt. Hồi quy: lượt nghi ngờ, rồi một cặp A/B cùng phiên (baseline trước, ứng viên sau) vẫn vượt ngưỡng | Hai lượt cùng code chạy khác ngày lệch nhau; cặp chạy cùng phiên là cách duy nhất đã cho kết quả rõ trong bài này (báo cáo 20). Số "một cặp" là phán đoán, chưa có dữ liệu về tỉ lệ báo sai của nó |

Tỉ lệ lỗi **không** được dùng làm tiêu chí duy nhất: ở bậc 3000 VU của lượt Stress chính thức, tỉ lệ lỗi cả lượt là 0,005% trong khi trung vị login là 1347 ms ([báo cáo 18](18_task2_phan_tich_AI.md), mục 3). Nó là điều kiện cần, đứng trước p95.

## 4. Ngưỡng, rút từ dữ liệu của repo

Script đọc `.jtl` thô của bốn lượt: Load 01/12, Stress 01/12 và Stress đối chứng 02/12 (cả ba trên backend gốc, commit `85af3ba`), và Stress WAL 02/12 (bản vá). Percentile theo công thức nội suy của JMeter; mốc là mẫu đầu tiên của `.jtl`.

### 4.1 Độ lệch giữa các lượt cùng code ở 1000 VU

p95 (ms) ở cửa sổ giữ tải 1000 VU:

| Cửa sổ | Backend | Mẫu | Request/giây | Lỗi | Login | Search | Chi tiết | Cart | Checkout |
|---|---|---|---|---|---|---|---|---|---|
| Load 01/12, cả 296 giây giữ | gốc | 147 949 | 498,8 | 0 | 23 | 21 | 21 | 4 | 28 |
| Load 01/12, đoạn a (86 giây) | gốc | 42 984 | 498,8 | 0 | 23 | 21,7 | 22 | 4 | 27 |
| Load 01/12, đoạn b (86 giây) | gốc | 42 897 | 497,8 | 0 | 22 | 20 | 20 | 4 | 27 |
| Load 01/12, đoạn c (86 giây) | gốc | 43 011 | 499,1 | 0 | 29 | 25 | 27 | 6 | 31 |
| Stress 01/12, bậc 1 (86 giây) | gốc | 43 038 | 499,5 | 0 | 20 | 17 | 18 | 3 | 26 |
| Đối chứng 02/12, bậc 1 (86 giây) | gốc | 43 018 | 499,3 | 0 | 25 | 22 | 24 | 4 | 29 |
| WAL 02/12, bậc 1 (86 giây) | **WAL** | 43 030 | 499,4 | 0 | 5 | 3 | 3 | 2 | 4 |

**Bảng độ lệch giữa ba lượt cùng code** (Load cả lượt, Stress bậc 1, đối chứng bậc 1):

| Endpoint | p95 nhỏ nhất | p95 lớn nhất | Lớn / nhỏ | Chênh |
|---|---|---|---|---|
| Login | 20 | 25 | 1,25 | 5 ms |
| Search | 17 | 22 | 1,29 | 5 ms |
| Chi tiết | 18 | 24 | 1,33 | 6 ms |
| Cart | 3 | 4 | 1,33 | 1 ms |
| Checkout | 26 | 29 | 1,12 | 3 ms |

Nếu tính cả ba đoạn 86 giây của chính lượt Load (năm cửa sổ cùng độ dài, cùng code), độ lệch rộng hơn: login 20–29 ms (1,45 lần), search 17–25 (1,47), chi tiết 18–27 (1,50), cart 3–6 (2,00), checkout 26–31 (1,19).

Ba điều đọc được:

- **Cùng một code, p95 ở 1000 VU lệch nhau tới 1,33 lần giữa các lượt, và tới 1,5 lần giữa các cửa sổ 86 giây.** Mọi ngưỡng tương đối dưới 1,5 sẽ báo sai.
- **Chênh tuyệt đối thì nhỏ:** không quá 6 ms giữa ba lượt, không quá 9 ms giữa năm cửa sổ. Cart lệch 2 lần chỉ vì 3 và 6 ms.
- **Riêng trong một lượt cũng lệch:** đoạn c của lượt Load cao hơn đoạn a và b ở mọi endpoint, dù đoạn c có ít nhiễu từ tiến trình khác nhất (0,11 lõi) và mát nhất (70 °C). Đây là đợt nhiễu chu kỳ đã mô tả ở báo cáo 18.

**Một chỉ số tôi thử và loại:** trung vị của các p95 tính theo từng khoảng 10 giây, với hy vọng nó ít nhạy với đợt nhiễu. Kết quả ngược lại: giữa ba lượt cùng code nó lệch 2,00–2,38 lần ở bốn endpoint (ví dụ login: 9,75 và 20,62 ms), tệ hơn p95 của cả cửa sổ. Lý do: một cửa sổ 86 giây chỉ có 8 khoảng 10 giây, và trung vị của chúng nhảy theo việc có bao nhiêu khoảng rơi vào đợt nhiễu. Chỉ số này không được dùng.

Điều kiện máy của bảy cửa sổ (từ `monitor.csv`):

| Cửa sổ | Cắm sạc | CPU tiến trình khác (lõi) | Nhiệt độ cao nhất | Hạ xung | `iowait` |
|---|---|---|---|---|---|
| Load cả lượt giữ | Có | 0,28 | 87 °C | 120 lần | 3,3% |
| Load đoạn a / b / c | Có | 0,40 / 0,22 / 0,11 | 87 / 80 / 70 °C | 55 / 0 / 0 | 3,4 / 3,3 / 3,7% |
| Stress 01/12 bậc 1 | Có | 0,23 | 89 °C | 79 | 3,2% |
| Đối chứng 02/12 bậc 1 (có quay màn hình) | Có | 0,45 | 89 °C | 88 | 3,6% |
| WAL 02/12 bậc 1 (có quay màn hình) | Có | 0,54 | 91 °C | 50 | 0,0% |

Ở 1000 VU, lượt có phần mềm quay màn hình (đối chứng) cho p95 cao nhất trong ba lượt, nhưng vẫn trong 1,33 lần.

### 4.2 Quy tắc ban đầu Q0 và kết quả thử

**Q0, ghi ra file trước khi chạy script** ([`task3/quy_tac_ghi_truoc.md`](../task3/quy_tac_ghi_truoc.md), 10:06 ngày 02/12/2026): báo hồi quy ở một endpoint nếu p95 của ứng viên từ **1,5 lần** p95 của baseline trở lên **và** chênh từ **10 ms** trở lên; báo cho lượt nếu có ít nhất một endpoint báo.

**Tôi không mù với dữ liệu khi viết Q0.** Từ các báo cáo 08, 09 và 20 tôi đã biết p95 login ở 1000 VU của ba lượt backend gốc nằm quanh 20–25 ms và của lượt WAL là 5 ms. Tôi chưa tính độ lệch theo từng endpoint, chưa tính ba đoạn của lượt Load, và chưa thử quy tắc lên cặp nào. File ghi trước và script nằm trong cùng một commit, nên thứ tự thời gian chỉ được bảo đảm bằng dòng ghi giờ trong file, không bằng lịch sử git.

Quy tắc được thử theo cả hai chiều của mỗi cặp. Kỳ vọng: cặp cùng code thì không báo; cặp khác code thì báo hồi quy khi backend gốc là ứng viên, báo cải thiện khi WAL là ứng viên.

| Nhóm | Các cặp | Kỳ vọng | Q0 đúng | Q0 sai |
|---|---|---|---|---|
| **A1** | Ba lượt cùng code ở 1000 VU, 6 cặp có thứ tự | Không báo | **6 / 6** | 0 |
| **A2** | Ba đoạn 86 giây của cùng lượt Load, 6 cặp | Không báo | **6 / 6** | 0 |
| **A4** | Năm cửa sổ 86 giây cùng code ở 1000 VU, 20 cặp (nhóm thêm sau, xem 4.3) | Không báo | **20 / 20** | 0 |
| **A3** | Stress 01/12 và đối chứng 02/12 (cùng code) ở các bậc 1400 tới 3000 VU, 10 cặp | Không báo | 4 / 10 | **6 báo sai** |
| **B** | Đối chứng và WAL 02/12 (khác code) ở sáu bậc, 12 cặp | Báo | 10 / 12 | **2 bỏ sót** |

Hai kết quả xấu, ghi đúng như đã xảy ra:

**Báo sai ở nhóm A3 (6 trên 10).** Cùng một code, hai lượt Stress khác ngày:

| Bậc | p95 login, Stress 01/12 → đối chứng 02/12 | Lớn / nhỏ | Q0 |
|---|---|---|---|
| 1400 VU | 23 → 27 ms | 1,17 | Không báo (đúng) |
| 1800 VU | 18 → 14 ms | 1,29 | Không báo (đúng) |
| 2200 VU | 42,7 → 115,7 ms | 2,71 | **Báo sai** |
| 2600 VU | 511 → 3687 ms | 7,22 | **Báo sai** |
| 3000 VU | 4942 → 5382 ms (chi tiết: 122 → 255 ms) | 2,08 ở chi tiết | **Báo sai** |

Tôi đã dự đoán trước điều này trong file ghi trước. Không ngưỡng nào trong lưới ở mục 4.3 sửa được: hệ số 3,0 vẫn báo sai 2 trên 10. Nguyên nhân không nằm ở ngưỡng mà ở **mức tải**: từ 2200 VU trở lên, hệ thống ở sát điểm gãy và hai lượt cùng code cho kết quả khác nhau nhiều lần (lượt đối chứng có thêm phần mềm quay màn hình; [báo cáo 20](20_thi_nghiem_wal_ket_qua.md), mục 5). **Điều chỉnh: bậc từ 2200 VU trở lên không được dùng để chặn merge;** tầng 2 chỉ ghi chúng làm xu hướng.

**Bỏ sót ở nhóm B (2 trên 12), cả hai ở bậc 1800 VU.** Ở bậc đó, lượt đối chứng cho p95 login 14 ms và checkout 13 ms, lượt WAL cho 5 và 4 ms. Tỉ lệ là 2,8 lần nhưng chênh chỉ 9 ms, dưới sàn 10 ms của Q0. Đây là lỗi của sàn tuyệt đối tôi chọn. Ở bậc 1000 VU, nơi tầng 1 thật sự đo, Q0 báo đúng cả hai chiều (login 5 → 25 ms).

### 4.3 Lưới ngưỡng, và một nhóm thêm sau

Sau lần chạy đầu (output giữ ở [`do_lech_va_thu_quy_tac.lan1.out.txt`](../task3/do_lech_va_thu_quy_tac.lan1.out.txt)) tôi thấy lưới thiếu một phép so công bằng: cặp "một đoạn 86 giây của Load" với "bậc 1 của Stress" có cùng độ dài cửa sổ nhưng chưa được thử. Tôi thêm nhóm **A4** (mọi cặp giữa năm cửa sổ 86 giây cùng code) rồi chạy lại. Phần 1 và 2 của output không đổi giữa hai lần chạy. Nhóm A4 được thêm **sau khi đã thấy kết quả lần đầu**, vì tôi nghi phương án sàn 5 ms sẽ báo sai ở đó; nó đúng là báo sai.

Số trường hợp quy tắc cho kết quả đúng với kỳ vọng:

| Hệ số | Sàn | A1 (6) | A2 (6) | A4 (20) | A3 (10) | B (12) | B chỉ ở 1000 VU (2) |
|---|---|---|---|---|---|---|---|
| 1,2 | 5 ms | 4 | 2 | 12 | 4 | 12 | |
| 1,3 | 5 ms | 4 | 4 | 14 | 4 | 12 | |
| 1,5 | 0 ms | 6 | 2 | 12 | 4 | 12 | |
| 1,5 | 5 ms | 6 | 6 | **18** | 4 | 12 | 2 |
| **1,5** | **10 ms** (Q0) | 6 | 6 | 20 | 4 | **10** | 2 |
| **2,0** | **5 ms** (Q2) | 6 | 6 | 20 | 4 | 12 | 2 |
| 2,0 | 10 ms | 6 | 6 | 20 | 4 | 10 | 2 |
| 3,0 | 5 ms | 6 | 6 | 20 | 8 | 12 | 2 |

(Lưới đầy đủ 20 dòng ở file output.)

- **Hệ số 1,2 và 1,3 báo sai** ngay trên các cặp cùng code ở 1000 VU, đúng như bảng độ lệch ở 4.1 dự báo.
- **(1,5 ; 5 ms) báo sai 2 trên 20 ở A4:** cặp "đoạn c của Load" và "bậc 1 của Stress" ở endpoint chi tiết, 18 và 27 ms, đúng 1,5 lần và chênh 9 ms.
- **Hai phương án không báo sai ở A1, A2, A4 và bắt đúng B ở 1000 VU:** Q0 (1,5 ; 10 ms) và Q2 (2,0 ; 5 ms). Chúng khác nhau ở chỗ Q0 bỏ sót hai trường hợp ở 1800 VU, còn Q2 thì không.
- **Không phương án nào xử lý được A3.**

### 4.4 Hai phương án ngưỡng cho tầng 1

| | **Q0: 1,5 lần và 10 ms** | **Q2: 2,0 lần và 5 ms** |
|---|---|---|
| Nguồn gốc | Ghi trước khi thử | **Chọn sau khi nhìn lưới ở 4.3** |
| Báo sai trên 32 cặp cùng code ở 1000 VU (A1, A2, A4) | 0 | 0 |
| Bắt cặp khác code ở 1000 VU | 2 / 2 | 2 / 2 |
| Bắt cặp khác code ở mọi bậc | 10 / 12 | 12 / 12 |
| Hồi quy nhỏ nhất bắt được, với baseline là p95 lớn nhất của ba lượt (login 25 ms, checkout 29 ms) | Login từ 37,5 ms; checkout từ 43,5 ms | Login từ 50 ms; checkout từ 58 ms |
| Với endpoint nhanh (cart, p95 4 ms) | Chỉ báo khi lên từ 14 ms | Báo khi lên từ 9 ms |
| Khoảng cách tới độ lệch cùng code lớn nhất đã thấy (1,50 lần, 9 ms) | Sát: tỉ lệ đã chạm 1,5, chỉ còn sàn 10 ms giữ lại, cách 1 ms | Tỉ lệ còn cách xa (1,50 so với 2,0); sàn đã bị vượt |

Nhận xét của tôi, là phán đoán:

- **Q0 nhạy hơn nhưng mỏng hơn.** Nó không báo sai trên dữ liệu hiện có chỉ nhờ 1 ms: cặp chi tiết 18 và 27 ms cách sàn đúng 1 ms. Thêm vài lượt chạy nữa nhiều khả năng sẽ có cặp vượt.
- **Q2 chắc hơn nhưng mù với hồi quy dưới 2 lần.** Một thay đổi làm p95 login từ 25 lên 45 ms sẽ lọt.
- **Q2 được chọn sau khi nhìn kết quả**, nên việc nó "đúng hết" trên chính dữ liệu đó không phải là bằng chứng độc lập.
- **So với dải baseline thay vì một lượt đơn** giúp cả hai phương án: nếu lấy p95 lớn nhất của các lượt baseline làm mốc, thì trong ba lượt cùng code, lượt bị để ra ngoài cao hơn mốc của hai lượt còn lại nhiều nhất 1,14 lần (chi tiết: 24 so với 21 ms). Con số này tính tay từ bảng 4.1, trên đúng ba lượt.

Tôi không chọn giữa Q0 và Q2; đó là câu hỏi 1 ở mục 9.

## 5. Flow chart

```mermaid
flowchart TD
    A["Commit hoặc pull request<br/>vào repo SUT"] --> B{"Có đổi file trong<br/>backend/server.js, backend/database.js,<br/>backend/package.json, package-lock.json?"}
    B -- "Không: chỉ tài liệu,<br/>frontend, ảnh" --> Z0["Không chạy test hiệu năng<br/>Ghi 'bỏ qua' vào PR"]
    B -- "Có" --> C["Tầng 1: lượt ngắn<br/>1000 VU, ramp 30 s, giữ 90 s"]
    S["Lịch hằng đêm trên nhánh chính<br/>hoặc gắn nhãn 'perf-full'"] --> T2["Tầng 2: Load + Stress + Spike<br/>hằng tuần thêm Soak 15 phút"]
    C --> D{"Lượt chạy hợp lệ?<br/>cắm sạc, epp đúng, CPU tiến trình khác<br/>dưới ngưỡng, hình dạng tải khớp"}
    D -- "Không" --> D1["Đánh dấu KHÔNG HỢP LỆ<br/>chạy lại, tối đa 2 lần<br/>không tính là hồi quy"]
    D1 --> C
    D -- "Có" --> E{"Có lỗi, hoặc số đơn trong DB<br/>khác số checkout thành công,<br/>hoặc throughput dưới 99% lý tưởng?"}
    E -- "Có" --> F["BÁO HỎNG<br/>chặn merge"]
    E -- "Không" --> G["Tính p95 từng endpoint từ .jtl thô<br/>cửa sổ giữ tải, bỏ ramp-up<br/>KHÔNG dùng số của HTML report"]
    G --> H{"Có endpoint nào<br/>p95 vượt ngưỡng<br/>so với baseline?"}
    H -- "Không" --> OK["ĐẠT<br/>lưu p95 và .jtl.gz<br/>cập nhật dải baseline nếu ở nhánh chính"]
    H -- "Có" --> I["Nghi hồi quy: chạy cặp A/B cùng phiên<br/>commit baseline rồi commit ứng viên,<br/>cùng máy, cách nhau đủ để máy nguội"]
    I --> J{"Ở cặp A/B, ứng viên<br/>vẫn vượt ngưỡng?"}
    J -- "Không" --> FA["Ghi nhận BÁO ĐỘNG GIẢ<br/>kèm điều kiện máy của hai lượt<br/>ĐẠT"]
    J -- "Có" --> R["BÁO HỒI QUY p95<br/>bình luận vào PR: endpoint, p95 trước và sau,<br/>đường dẫn .jtl và điều kiện máy"]
    T2 --> T3["So từng kịch bản với lượt đầy đủ gần nhất<br/>bậc từ 2200 VU trở lên: chỉ ghi xu hướng,<br/>không dùng để chặn"]
    T3 --> OK
```

Bản PNG để đưa vào PDF: [`evidence/task3/flow_chart.png`](../evidence/task3/flow_chart.png), dựng từ đúng mã nguồn trên ([`task3/flow.mmd`](../task3/flow.mmd)) bằng thư viện Mermaid 10.9.1 trong Chrome không giao diện.

![Flow chart của mô hình kiểm thử hiệu năng liên tục](../evidence/task3/flow_chart.png)

## 6. Báo động giả: các trường hợp đã xảy ra trong bài này

Mỗi dòng là một việc đã thật sự làm sai lệch kết quả hoặc suýt dẫn tới kết luận sai trong bài, và cách mô hình xử lý.

| Trường hợp | Đã xảy ra thế nào | Mô hình xử lý |
|---|---|---|
| **Chạy bằng pin** | Hai lượt ngày 01/12 chạy khi máy không cắm sạc. Cùng 1500 VU: p95 login 2693 ms khi dùng pin, 21 ms khi cắm sạc ([báo cáo 13](13_ket_qua_soak_pin.md), [báo cáo 15](15_ket_qua_soak.md) mục 6). Cùng 2600 VU: 789 lỗi so với 0 ([báo cáo 12](12_ket_qua_spike_vuot_nguong.md), [báo cáo 14](14_ket_qua_spike_vuot_nguong_cam_sac.md)) | **Chặn trước khi chạy:** `run_scenario.sh` đã dừng nếu `ac_online` khác 1. `meta.json` ghi `ac_online` và `epp` lúc bắt đầu và lúc kết thúc; lượt có giá trị khác `1` / `balance_performance` bị đánh dấu không hợp lệ. Với máy đo để bàn thì mục này tự hết |
| **Phần mềm quay màn hình và tiến trình khác** | Lượt đối chứng 02/12 có quay màn hình: cùng code với lượt Stress 01/12 nhưng p95 login ở 2200 VU là 115,7 ms thay vì 42,7 ms, và sụp ở giây 517 thay vì 594 ([báo cáo 20](20_thi_nghiem_wal_ket_qua.md) mục 5). Hai lượt chạy bằng pin có 0,83–1,01 lõi bị tiến trình khác chiếm | **Đo rồi loại:** tính CPU của tiến trình khác từ `monitor.csv` trong cửa sổ đo. Bảy cửa sổ 1000 VU hợp lệ cho 0,11–0,54 lõi; hai lượt hỏng vì pin cho 0,83–1,01. Đề xuất ngưỡng không hợp lệ: trên 0,7 lõi (phán đoán, nằm giữa hai nhóm). **Giới hạn:** ở 1000 VU, lượt có quay màn hình (0,45 lõi) vẫn nằm trong độ lệch thường; chính vì thế cổng chặn đặt ở 1000 VU chứ không ở 2200 VU |
| **Hạ xung vì nhiệt** | CPU lên 95–96 °C và bị hạ xung hàng trăm lần ở các bậc cao (ví dụ 496 lần trong 60 giây đỉnh của Spike 2600 VU, báo cáo 14 mục 6; 649 lần ở hai bậc cuối của lượt đối chứng, báo cáo 20 mục 3.3) | **Ghi, và nghỉ giữa các lượt:** nhiệt độ lúc bắt đầu và số lần hạ xung được ghi cho mỗi lượt; các lượt trong một phiên cách nhau 10 phút. **Chưa có ngưỡng loại:** ở 1000 VU số lần hạ xung của bảy cửa sổ là 0–120 và không đi cùng p95 cao hơn (đoạn c của Load: 0 lần hạ xung, p95 cao nhất). Dữ liệu không đủ để đặt ngưỡng |
| **Đợt nhiễu chu kỳ** | Ở bài Load, 11 trong 29 khoảng 10 giây có p95 lên 20–36 ms, 18 khoảng còn lại 8–11 ms ([báo cáo 18](18_task2_phan_tich_AI.md) mục 3). p95 của một cửa sổ ngắn vì vậy phụ thuộc việc nó trúng bao nhiêu đợt nhiễu: đoạn c của lượt Load cho login 29 ms, đoạn b cho 22 ms | **Cửa sổ đủ dài và ngưỡng rộng hơn độ lệch đã đo:** cửa sổ 86 giây chứa ít nhất một chu kỳ nhiễu (khoảng 50 giây); ngưỡng đặt trên mức lệch 1,5 lần đã thấy giữa các cửa sổ cùng code. Chỉ số "trung vị của p95 theo 10 giây" đã được thử và loại vì lệch nhiều hơn (mục 4.1) |
| **Percentile của HTML report** | `statistics.json` ghi trung vị login của Stress là 1343 ms, trong khi trung vị thật của cả lượt là 6 ms: report chỉ tính trên 20 000 mẫu cuối của mỗi sampler ([báo cáo 09](09_ket_qua_stress.md) mục 3.5, báo cáo 18 mục 3) | **Không dùng số của HTML report để quyết định.** p95 luôn tính lại từ `.jtl` thô theo cửa sổ khai báo. HTML report chỉ để người xem biểu đồ |
| **Tỉ lệ lỗi không phản ánh mức hỏng** | Stress 01/12: 30 lỗi trên 650 055 mẫu (0,005%) trong khi hệ thống đã sụp; request chậm 3–5 giây vẫn trả 200 (báo cáo 09 mục 3.4, báo cáo 18) | **Lỗi là điều kiện cần, không phải đủ:** cổng chặn dùng p95 và throughput; "0 lỗi" chỉ là bước kiểm đầu tiên |
| **Mốc thời gian và cửa sổ khác nhau** | p95 login ở bậc 2600 là 511 hay 1033 hay 2016 ms tùy cửa sổ và mốc (báo cáo 09 mục 4.0, báo cáo 18 mục 7) | **Một định nghĩa duy nhất, viết trong mã:** mốc là mẫu đầu tiên của `.jtl`, cửa sổ `[32, 118)`, mẫu thuộc cửa sổ nếu bắt đầu trong đó. Baseline và ứng viên luôn tính bằng cùng một script |
| **Cùng code, khác ngày, sát điểm gãy** | Nhóm A3 ở mục 4.2: 6 trên 10 cặp cùng code bị quy tắc báo là thay đổi | **Không chặn ở bậc từ 2200 VU;** nghi hồi quy thì xác nhận bằng cặp A/B cùng phiên |

Mô hình **không** xử lý được hai việc:

- **Hồi quy chỉ lộ ra ở tải cao.** Bản vá WAL làm p95 login ở 1000 VU đổi từ 25 xuống 5 ms, nên cổng 1000 VU thấy được. Nhưng một thay đổi chỉ hạ điểm gãy từ 2600 xuống 2200 VU mà không đổi gì ở 1000 VU sẽ qua tầng 1 và chỉ có thể lộ ra ở tầng 2, nơi kết quả nhiễu tới mức không chặn được. Chưa có dữ liệu nào trong repo về một thay đổi như vậy.
- **Baseline trôi dần.** Nếu mỗi commit làm chậm 10%, không commit nào vượt ngưỡng nhưng sau mười commit hệ thống chậm gấp hơn hai lần. So với một dải baseline cố định theo mốc phát hành (thay vì các lượt gần nhất) sẽ bắt được; đây là câu hỏi 2 ở mục 9.

## 7. Đánh đổi

### 7.1 Chi phí

| Hạng mục | Tầng 1, mỗi commit backend | Xác nhận A/B, mỗi lần nghi hồi quy | Tầng 2, mỗi đêm | Soak, mỗi tuần |
|---|---|---|---|---|
| Thời gian máy | Khoảng 2,5 phút | Thêm 2 lượt và một quãng nghỉ: khoảng 15 phút | Khoảng 44 phút | Khoảng 17,5 phút |
| `.jtl` thô | Khoảng 7,0 MB (đo từ 120 giây đầu của hai lượt Stress) | Khoảng 14 MB | 25,2 + 86,8 + 10,4 = 122,4 MB (ba lượt chính thức) | 101,3 MB (lượt 1500 VU) |
| `.jtl` nén gzip | Khoảng 0,6 MB (ước lượng) | Khoảng 1,2 MB | Khoảng 10 MB (ước lượng) | 7,7 MB (đã đo) |
| HTML report | Không cần | Không cần | Khoảng 3,5 MB mỗi kịch bản | 3,5 MB |

Tỉ lệ nén dùng để ước lượng là của ba file đã nén trong bài: 7,6% (Soak 1500 VU), 7,9% (Soak 2000 VU) và 8,6% (Load, nén thử khi viết báo cáo này).

- **Giới hạn 100 MB mỗi file của GitHub** đã chạm hai lần trong bài (hai lượt Soak). `.jtl` thô không nên vào git; lưu bản nén làm artifact có thời hạn, và chỉ giữ lâu dài bảng p95 của từng lượt.
- **Máy chạy là chi phí lớn nhất, và là nguồn báo động giả lớn nhất.** Toàn bộ dữ liệu của bài đến từ một laptop chạy cả JMeter lẫn backend, nơi nguồn điện, nhiệt và phần mềm khác đều đã làm lệch kết quả. Runner dùng chung của GitHub không được thử trong bài; tôi phán đoán nó còn nhiễu hơn vì là máy ảo dùng chung. Mô hình giả định **một máy đo riêng** (self-hosted runner), luôn cắm điện, không chạy gì khác, mỗi lần một lượt.
- **Một máy đo, mỗi lần một lượt** nghĩa là các PR phải xếp hàng. Với 2,5 phút mỗi lượt thì chấp nhận được; nếu nhiều PR cùng lúc và mỗi cái lại cần xác nhận A/B (15 phút) thì hàng chờ dài ra.

### 7.2 Báo động giả so với bỏ sót

| Lựa chọn | Được | Mất |
|---|---|---|
| Ngưỡng hẹp (1,2–1,3 lần) | Bắt được hồi quy nhỏ | Báo sai trên chính các cặp cùng code đã đo: 2–4 trên 6 ở A1 |
| Q0 (1,5 lần, 10 ms) | Không báo sai trên 32 cặp cùng code ở 1000 VU | Cách báo sai 1 ms; bỏ sót 2 trên 12 ở cặp khác code |
| Q2 (2,0 lần, 5 ms) | Không báo sai, không bỏ sót trên dữ liệu hiện có | Mù với hồi quy dưới 2 lần; được chọn sau khi nhìn dữ liệu |
| Xác nhận bằng cặp A/B | Loại báo động do khác ngày, khác điều kiện máy | Thêm khoảng 15 phút mỗi lần nghi ngờ; hồi quy thật bị báo chậm hơn |
| Chỉ chặn ở 1000 VU | Kết quả ổn định giữa các lượt | Không thấy hồi quy chỉ lộ ra gần điểm gãy |
| Chặn cả ở 2200 VU trở lên | Thấy được thay đổi về điểm gãy | Trên dữ liệu hiện có: 6 trên 10 cặp cùng code bị báo sai |
| Chạy tầng 2 mỗi commit thay vì mỗi đêm | Biết ngay commit nào đổi điểm gãy | 44 phút mỗi commit, 122 MB mỗi lượt |

Một hệ thống báo sai thường xuyên sẽ bị bỏ qua, và khi đó nó không còn bắt được hồi quy thật. Vì vậy tôi nghiêng về phía ít báo sai ở cổng chặn, và để phần nhạy hơn cho báo cáo xu hướng không chặn. Đây là phán đoán, không rút từ dữ liệu của bài.

## 8. Giới hạn của đề xuất này

| Giới hạn | Hệ quả |
|---|---|
| Ba lượt cùng code | Độ lệch 1,12–1,33 lần là của ba lượt; khoảng thật có thể rộng hơn. Mọi ngưỡng cần đo lại sau 10–20 lượt tầng 1 trên máy đo thật (con số 10–20 là phán đoán) |
| Một cặp khác code | "Bắt đúng" chỉ được thử với một thay đổi rất lớn (p95 giảm 5 lần ở 1000 VU). Chưa có dữ liệu về hồi quy cỡ 1,5–2 lần |
| Lượt ngắn chưa từng chạy đúng cấu hình | Số liệu lấy từ bậc 1 của Stress, cùng hình dạng nhưng nằm trong một lượt dài hơn |
| Quy tắc Q2 chọn sau khi nhìn dữ liệu | Không có dữ liệu độc lập để kiểm |
| Ba lượt cùng code không cùng điều kiện | Một lượt có quay màn hình; cửa sổ của Load dài 296 giây, hai cửa sổ kia 86 giây |
| Xác nhận A/B chỉ dựa trên một lần đã làm | Thí nghiệm WAL; chưa biết tỉ lệ báo sai của chính cặp A/B |
| Không triển khai | Workflow minh họa chưa chạy; script `so_baseline.py` nhắc trong đó chưa được viết |
| Repo SUT chỉ có hai commit | Chưa có lịch sử nào để chạy thử mô hình |

## 9. Lựa chọn của người làm

Phần này do sinh viên quyết định. Phiên executor không trả lời thay.

| # | Câu hỏi | Các phương án và điều đã biết | Lựa chọn của sinh viên |
|---|---|---|---|
| 1 | Ngưỡng báo hồi quy ở tầng 1 | **Q0** (1,5 lần và 10 ms): ghi trước khi thử, nhạy hơn, cách báo sai 1 ms. **Q2** (2,0 lần và 5 ms): chắc hơn, mù với hồi quy dưới 2 lần, chọn sau khi nhìn dữ liệu. Hoặc một ngưỡng khác (mục 4.3, 4.4) | chưa điền |
| 2 | Baseline là gì | (a) Một lượt cố định của commit phát hành gần nhất. (b) Dải của K lượt hợp lệ gần nhất trên nhánh chính; K bằng bao nhiêu. (c) Luôn chạy cặp A/B cùng phiên cho mọi commit, gấp đôi chi phí (mục 3, cuối mục 6) | chưa điền |
| 3 | Vượt ngưỡng thì chặn merge hay chỉ cảnh báo | Chặn: an toàn hơn, nhưng mỗi báo động giả làm kẹt một PR. Cảnh báo: không kẹt, nhưng dễ bị bỏ qua (mục 7.2) | chưa điền |
| 4 | Máy đo | (a) Laptop hiện tại làm runner: không tốn thêm, nhưng đã gặp các kiểu nhiễu về nguồn điện, nhiệt và tiến trình khác ở mục 6. (b) Một máy riêng luôn cắm điện. (c) Runner dùng chung của GitHub: chưa thử, phán đoán là nhiễu hơn (mục 7.1) | chưa điền |
| 5 | Tầng 2 chạy bao lâu một lần | Mỗi đêm (44 phút, khoảng 122 MB thô), mỗi tuần, hay chỉ khi `database.js` đổi (mục 2.2, 7.1) | chưa điền |
| 6 | Có dùng bậc tải cao để chặn không | Dữ liệu: 6 trên 10 cặp cùng code bị báo sai từ 2200 VU. Phương án: không chặn (đề xuất), hoặc chặn nhưng bắt buộc cặp A/B (mục 4.2) | chưa điền |
| 7 | Ngưỡng loại lượt vì tiến trình khác | Đề xuất 0,7 lõi là phán đoán giữa 0,54 (hợp lệ) và 0,83 (hỏng vì pin). Chấp nhận, đổi, hay bỏ điều kiện này (mục 6) | chưa điền |
| 8 | Giữ `.jtl` bao lâu | Bản nén khoảng 0,6 MB mỗi lượt tầng 1, khoảng 10 MB mỗi đêm tầng 2. Giữ 30 ngày, 90 ngày, hay chỉ giữ bảng p95 (mục 7.1) | chưa điền |
| 9 | Số lượt cần để kết luận hồi quy | Đề xuất: lượt nghi ngờ cộng một cặp A/B. Phương án khác: hai cặp A/B, hoặc không cần xác nhận khi vượt ngưỡng rất xa (ví dụ từ 3 lần) (mục 3) | chưa điền |

## 10. File

| File | Nội dung |
|---|---|
| [`task3/do_lech_va_thu_quy_tac.py`](../task3/do_lech_va_thu_quy_tac.py) | Tính p95 ở cửa sổ 1000 VU của bốn lượt, độ lệch giữa các lượt cùng code, điều kiện máy, và thử quy tắc trên 54 trường hợp |
| [`task3/do_lech_va_thu_quy_tac.out.txt`](../task3/do_lech_va_thu_quy_tac.out.txt) | Output của lần chạy thứ hai (có nhóm A4); mọi con số ở mục 4 lấy từ đây |
| [`task3/do_lech_va_thu_quy_tac.lan1.out.txt`](../task3/do_lech_va_thu_quy_tac.lan1.out.txt) | Output của lần chạy đầu, trước khi thêm nhóm A4 |
| [`task3/quy_tac_ghi_truoc.md`](../task3/quy_tac_ghi_truoc.md) | Quy tắc Q0 và dự đoán, ghi trước lần chạy đầu |
| [`task3/flow.mmd`](../task3/flow.mmd), [`evidence/task3/flow_chart.png`](../evidence/task3/flow_chart.png) | Mã nguồn Mermaid của flow chart và bản PNG |
| [`task3/perf.yml.example`](../task3/perf.yml.example) | Workflow GitHub Actions minh họa; **chưa từng chạy** |

Chạy lại phần số liệu từ gốc repo (cần các file `.jtl` thô trong `results/`; mất khoảng một phút):

```
python3 task3/do_lech_va_thu_quy_tac.py | diff - task3/do_lech_va_thu_quy_tac.out.txt
```
