# Thí nghiệm WAL: kết quả

- **Kế hoạch, tiêu chí và dự đoán** đã được commit trước khi chạy ở [báo cáo 19](19_thi_nghiem_wal_ke_hoach.md) (commit `5f6c19a`, 08:31 ngày 02/12/2026, 17 phút trước lượt đối chứng). Báo cáo này áp đúng các tiêu chí đó, không sửa.
- **Hai lượt đủ tải do sinh viên tự chạy** ngày 02/12/2026, cắm sạc: đối chứng 08:48:06–09:00:09, WAL 09:16:13–09:28:15. Phiên executor phân tích.
- **Không sửa, không lọc, không cắt `.jtl`.** Cả hai file được commit ở dạng thô (84,1 MB và 92,4 MB, dưới ngưỡng 95 MB).

## 0. Kết quả

**Theo tiêu chí ghi trước: giả thuyết được ỦNG HỘ.** Lượt đối chứng sụp ở bậc 2600 VU; lượt WAL không sụp ở bậc nào, và p95 login của nó ở bậc 2600 là 5 ms.

| Điều kiện của tiêu chí "ủng hộ" | Kết quả | Đạt? |
|---|---|---|
| Đối chứng sụp ở bậc 2600 (`t` trong `[512, 600)`) | Sụp từ `t = 517`; giây xấu nhất `t = 566`, trung vị login 4526 ms | Có |
| WAL không sụp ở bậc 2600 | Không sụp; giây xấu nhất `t = 585`, trung vị login 2 ms | Có |
| p95 login của WAL trong `[512, 592)` dưới 100 ms | 5 ms (đối chứng: 3687 ms) | Có |

Output nguyên văn của script đánh giá: [`task2/thi_nghiem_wal/danh_gia.out.txt`](../task2/thi_nghiem_wal/danh_gia.out.txt).

Ba điều đi kèm kết luận này:

- **Nó là kết quả của một cặp lượt chạy.** Mức chênh rất lớn (p95 login 3687 so với 5 ms; 46 lỗi so với 0), nhưng chưa có lượt lặp lại.
- **Nó cho biết bỏ fsync theo từng lệnh ghi thì hết sụp tới 3000 VU.** Nó chưa cho biết điểm gãy mới ở đâu, vì plan chỉ lên tới 3000 VU.
- **Lượt đối chứng không lặp lại y nguyên lượt Stress chính thức ngày 01/12:** nó sụp sớm hơn (mục 5). Cả hai lượt hôm nay đều có phần mềm quay màn hình chạy, khác với kế hoạch.

## 1. Hai lượt chạy

| | Đối chứng | WAL |
|---|---|---|
| Lệnh | `REPORT_DIR=reports/23120031_Stress_DoiChung_20261202 MIN_AVAIL=6000 scripts/run_scenario.sh 23120031_Stress_20261201 results/23120031_Stress_DoiChung_20261202` | Như bên trái, thêm `SUT_DIR=$HOME/study/Homeworks/eshop-sut-wal` và đổi `DoiChung` thành `WAL` |
| Plan | `test-plans/23120031_Stress_20261201.jmx`, không sửa | Cùng file |
| `sut_dir` trong `meta.json` | `/home/npdinh/study/Homeworks/eshop-sut-main` | `/home/npdinh/study/Homeworks/eshop-sut-wal` |
| `journal_mode` đọc từ file DB | `delete` | **`wal`** |
| `synchronous` | Backend không in; mặc định của thư viện là 2 (FULL) | **1 (NORMAL)**, backend tự in lúc khởi động |
| File `-wal` | Không | Có (4,2 MB sau lượt chạy; file DB 16,4 MB) |
| Mốc `Running the test!` | 08:48:06,274 | 09:16:13,007 |
| Nguồn điện, `epp`, power profile | Cắm sạc, `balance_performance`, `balanced` | Như đối chứng |
| Nhiệt độ CPU lúc bắt đầu ghi tài nguyên | 53–55 °C | 53–54 °C |
| Khoảng nghỉ giữa hai lượt | | 15 phút 45 giây sau khi lượt đối chứng kết thúc |
| Phần mềm quay màn hình | **Có** (khác kế hoạch) | **Có** |
| CPU của các tiến trình khác, trung bình cả lượt | 0,43 lõi | 0,44 lõi |
| Số mẫu / kích thước `.jtl` | 628 575 / 84 109 880 byte | 696 925 / 92 445 275 byte |
| SHA-256 của `.jtl` (trước và sau phân tích giống nhau) | `b9be6201aeb828d979e265b3789cd78bf9b6a242e285faa86149f81eeccefcab` | `cddaec817b8ac12fd4364ba81a4162d01cf809c7252a27071c00e20a0cf8f407` |
| Backend còn sống sau khi chạy; log JMeter có `ERROR` hay `OutOfMemoryError` | Còn sống; không | Còn sống; không |

**Hình dạng tải** (`load_shape.py`, cùng lệnh với báo cáo 09): 3002 thread ở cả hai lượt; các cửa sổ giữ tải khớp thiết kế. Script báo 14 khoảng lệch ở lượt đối chứng và 15 ở lượt WAL, tất cả nằm trong lúc ramp-up của các bậc 2 tới 6. Nguyên nhân giống lượt chính thức (12 khoảng lệch, báo cáo 09 mục 2): mỗi bậc khởi động trễ 1,3–2,7 giây so với lịch, vượt dung sai 1 giây. Thời điểm khởi động thread của hai lượt hôm nay lệch nhau không quá 0,1 giây.

**Máy sinh tải:** quãng nghỉ thực tế giữa các mẫu trung bình 1993–1999 ms ở mọi bậc của cả hai lượt (cấu hình 2000 ms), dài nhất vượt cấu hình 35 ms. JMeter có 68 và 74 lần GC dừng. Tải gửi đi vì vậy giống nhau; khác biệt nằm ở phía backend.

## 2. Số liệu theo bậc

Bảng dùng cho tiêu chí, từ `danh_gia.py`: mốc `t = 0` là mẫu đầu tiên của `.jtl`, percentile nội suy theo công thức của JMeter. Mỗi ô ghi trung vị / p95 / p99 (ms).

| Bậc (VU) | Cửa sổ `t` | Request/giây, đối chứng → WAL | Login, đối chứng | Login, WAL | Checkout, đối chứng | Checkout, WAL | Lỗi, đối chứng → WAL |
|---|---|---|---|---|---|---|---|
| 1000 | `[32, 118)` | 499,3 → 499,4 | 2 / 25 / 38 | 2 / 5 / 8 | 4 / 29 / 37 | 1 / 4 / 6 | 0 → 0 |
| 1400 | `[152, 238)` | 698,2 → 698,9 | 2 / 27 / 50,89 | 1 / 5 / 8 | 4 / 29 / 47 | 1 / 4 / 7 | 0 → 0 |
| 1800 | `[272, 358)` | 898,2 → 901,5 | 3 / 14 / 26 | 1 / 5 / 8 | 4 / 13 / 20 | 1 / 4 / 7 | 0 → 0 |
| 2200 | `[392, 478)` | 1092,0 → 1099,7 | 11 / 115,7 / 349,34 | 1 / 4 / 9 | 10 / 35 / 127 | 1 / 3 / 7 | 0 → 0 |
| **2600** | `[512, 592)` | **1102,1 → 1298,3** | 692 / **3687** / 4418,84 | 1 / **5** / 14 | 165 / 1720,3 / 2072,26 | 1 / 4 / 11 | 0 → 0 |
| **3000** | `[632, 718)` | **1074,0 → 1498,7** | 1323 / 5382,35 / 6175 | 1 / 7 / 28 | 1893 / 3316 / 3674 | 1 / 5 / 14,44 | 46 → 0 |

| | Đối chứng | WAL |
|---|---|---|
| Sụp ở bậc 2600 (ít nhất 3 giây liên tiếp có trung vị login ≥ 1000 ms) | **Có, từ `t = 517`** | Không |
| Sụp ở bậc 3000 | Có, từ `t = 604` | Không |
| Giây có trung vị login cao nhất trong `[512, 720)` | 6393 ms (`t = 684`) | 2 ms |
| Lần mở kết nối mất từ 900 ms trở lên | 15 485 lần, lần đầu ở `t = 519,62` | 0 |
| Hàng chờ nhận kết nối tràn / gói SYN gửi lại (`meta.json`) | 34 115 / 31 629 | 0 / 0 |
| Lỗi cả lượt | 46, đều là không mở được kết nối ở login | 0 |
| Mẫu trên 100 ms cả lượt | 88 356 | 70 |
| Mẫu chậm nhất | 6754 ms | 171 ms |
| Đơn trong DB so với checkout thành công | 125 141 = 125 141 | 138 027 = 138 027 |

Throughput của lượt WAL bám mức lý tưởng (số VU chia 2) ở mọi bậc, kể cả 3000 VU: 1498,7 so với 1500. Lượt đối chứng dừng ở khoảng 1100 request/giây từ bậc 2200 trở đi.

Số liệu đầy đủ theo từng sampler và chuỗi 15 giây (mốc `Running the test!`, percentile nearest-rank, như các báo cáo 08–17) ở `results/23120031_Stress_DoiChung_20261202.so_lieu.md` và `results/23120031_Stress_WAL_20261202.so_lieu.md`. Theo cách tính đó, ở cửa sổ giữ bậc 5 (giây 510–600): p95 login 3707 ms (đối chứng) và 5 ms (WAL); ở bậc 6 (630–720): 5376 ms và 7 ms.

## 3. Điều thí nghiệm cho thấy thêm

Bốn quan sát dưới đây không thuộc tiêu chí đã ghi trước. Chúng được nhìn thấy sau khi có kết quả, nên có giá trị gợi ý, không có giá trị kiểm chứng như mục 0.

**3.1 WAL làm nhanh cả ở mức tải thấp, và cả các endpoint chỉ đọc.**

| Bậc 1000 VU, cửa sổ giữ 30–120 | p95 đối chứng | p95 WAL |
|---|---|---|
| 01 login | 25 ms | 5 ms |
| 02 search (chỉ đọc) | 22 ms | 3 ms |
| 03 chi tiết (chỉ đọc) | 23 ms | 3 ms |
| 04 cart (không chạm DB) | 4 ms | 2 ms |
| 05 checkout | 29 ms | 4 ms |

Hai endpoint chỉ đọc nhanh lên ngang với hai endpoint ghi. Điều này hợp với cách hiểu rằng ở cấu hình mặc định, lệnh đọc phải chờ lệnh ghi đang fsync; nhưng thí nghiệm không đo trực tiếp cơ chế đó.

**3.2 Đợt nhiễu chu kỳ không còn ở lượt WAL.** Chia các cửa sổ giữ tải của bậc 1 tới 4 thành 36 khoảng 10 giây, tính p95 của mọi mẫu:

| | Đối chứng | WAL |
|---|---|---|
| p95 theo khoảng 10 giây, thấp nhất – cao nhất | 6–173 ms | 3–4 ms |
| Số khoảng có p95 từ 20 ms trở lên | 15 / 36 | 0 / 36 |
| Chín khoảng của bậc 1000 VU | 31, 10, 6, 28, 27, 7, 7, 31, 16 ms | 4, 3, 4, 4, 4, 4, 4, 4, 4 ms |

Đây là đợt nhiễu mà AI tìm ra ở bài Load và bản rà soát thấy đi kèm `iowait` cao hơn (báo cáo 18, mục 3). Việc nó biến mất khi đổi cách ghi của SQLite là bằng chứng mạnh hơn rằng nguồn nhiễu nằm ở đường ghi xuống đĩa. Nó chưa cho biết vì sao nhiễu có chu kỳ.

**3.3 Tài nguyên đổi đúng hướng đã dự đoán.**

| Cửa sổ giữ bậc 5 (2600 VU) → bậc 6 (3000 VU) | Đối chứng | WAL |
|---|---|---|
| CPU luồng chính `node`, trung bình (% một lõi) | 43,8 → 40,4 | 58,1 → 66,4 |
| CPU luồng chính `node`, cao nhất | 83 → 94 | 65 → 75 |
| `iowait` trung bình (% của 8 lõi) | 5,6 → 5,9 | 0,1 → 0,1 |
| Ghi đĩa của `node` (kB/giây) | 7128 → 7335 | 2190 → 2531 |
| Lời gọi ghi của `node` (/giây) | 4818 → 4970 | 4243 → 4653 |
| Nhiệt độ cao nhất (°C) | 95 → 96 | 86 → 85 |
| Số lần hạ xung do nhiệt | 138 → 511 | 9 → 0 |
| Xung nhịp trung bình (MHz) | 2793 → 2780 | 2609 → 2700 |
| RSS `node` đầu → cuối bậc 6 (MB) | 249 → 271 | 241 → 260 |

- Ở lượt đối chứng, luồng chính của `node` dùng **ít** CPU hơn khi tải tăng từ 2600 lên 3000 VU: nó chờ chứ không bận. Ở lượt WAL, nó dùng nhiều hơn theo tải. Đây là nghịch lý "request chờ trong khi CPU chưa đầy" đã ghi từ báo cáo 04, và WAL làm nó biến mất.
- `iowait` giảm từ khoảng 5,6% xuống 0,1%.
- **Lượt WAL mát hơn và ít bị hạ xung hơn** dù làm nhiều việc hơn. Đây là một khác biệt về điều kiện giữa hai lượt mà thí nghiệm không kiểm soát; mục 5 bàn về nó.

**3.4 Giới hạn kế tiếp có lẽ là luồng chính của `node`, nhưng chưa đo.** Ở 3000 VU của lượt WAL, luồng chính dùng trung bình 66,4% một lõi, cao nhất 75%. Đó là mức cao nhất từng thấy ở một lượt không quá tải. Plan không lên cao hơn 3000 VU nên không biết nó chạm trần ở đâu.

## 4. So với dự đoán của Claude

| Câu hỏi (báo cáo 19, mục 4) | Dự đoán và mức tin | Kết quả | Đúng? |
|---|---|---|---|
| Đối chứng sụp ở bậc 2600? | Có, khoảng 60% | Có, từ `t = 517` | Đúng |
| Thí nghiệm rơi vào "không kết luận được"? | Có, khoảng 40% | Không | Phần bù của dòng trên |
| WAL sụp ở bậc 2600? | Không, khoảng 70% | Không | Đúng |
| p95 login của WAL trong `[512, 592)` dưới 100 ms? | Có, khoảng 50% | 5 ms | Đúng |
| WAL sụp ở bậc 3000? | Không, khoảng 50% | Không | Đúng |
| Kết quả chung | "Ủng hộ" hoặc "ủng hộ một phần": khoảng 40% | "Ủng hộ" | Rơi vào nhóm được cho 40% |
| CPU luồng chính `node` ở bậc 2600 cao hơn đối chứng | Có | 58,1% so với 43,8% | Đúng |
| `iowait` thấp hơn | Có | 0,1% so với 5,6% | Đúng |

Các dự đoán đúng hướng nhưng **thiếu tự tin và sai về độ lớn**:

- Tôi cho hai câu hỏi về p95 dưới 100 ms và về bậc 3000 mỗi câu 50%. Kết quả không sát ngưỡng chút nào: p95 login là 5 ms ở 2600 VU và 7 ms ở 3000 VU.
- Tôi viết rằng nếu trần ghi là nguyên nhân duy nhất thì p95 phải "về gần mức của bậc 2200 (42,7 ms)". Nó về thấp hơn mức đó gần mười lần, vì mức 42,7 ms tự nó đã là hệ quả của đường ghi (mục 3.1). Tôi đã coi số đo ở vùng "ổn định" là mức nền của backend, trong khi nó cũng đang bị fsync kéo chậm.
- Lý do chính khiến tôi dè dặt là số liệu "backend vẫn trả 509 lệnh ghi mỗi giây với checkout còn nhanh". Thí nghiệm cho thấy lý do đó không đủ để nghi ngờ giả thuyết; nhưng nó vẫn chưa được giải thích (mục 5).

## 5. Giới hạn và những điều khác với kế hoạch

| Nội dung | Hệ quả |
|---|---|
| **Có phần mềm quay màn hình ở cả hai lượt** | Kế hoạch ghi không bật, để giống lượt Stress chính thức. Hai lượt hôm nay cùng điều kiện với nhau (0,43 và 0,44 lõi cho các tiến trình khác), nên so sánh giữa chúng vẫn hợp lệ; nhưng lượt đối chứng không phải là bản lặp lại sạch của lượt chính thức |
| **Lượt đối chứng xấu hơn lượt chính thức 01/12** | Sụp từ `t = 517` thay vì `t = 594`; p95 login ở bậc 2200 là 115,7 ms thay vì 42,7 ms; 46 lỗi thay vì 30. Ở lượt chính thức các tiến trình khác chỉ chiếm 0,12–0,16 lõi ở hai bậc cuối. Điều này hợp với nhận định từ báo cáo 04 rằng vùng 2000–2600 VU nhạy với nhiễu trên máy, nhưng một cặp lượt không đủ để quy nguyên nhân |
| **Lượt WAL mát hơn** | Nhiệt độ cao nhất 85–86 °C so với 95–96 °C, hạ xung 9 lần so với 649 lần ở hai bậc cuối. Không tách được đây là hệ quả của WAL hay là khác biệt ngẫu nhiên giữa hai lượt. Xung nhịp trung bình của hai lượt gần nhau (2609–2700 so với 2780–2793 MHz), và mức chênh thời gian phản hồi (hàng nghìn ms so với vài ms) lớn hơn nhiều so với những gì hạ xung từng gây ra ở các lượt trước |
| Mỗi điều kiện một lượt | Chưa có lượt lặp lại |
| Thứ tự cố định: đối chứng trước, WAL sau | Không loại được ảnh hưởng của thứ tự; nếu có thì nó bất lợi cho WAL |
| Bản vá đổi hai thứ cùng lúc | Không tách được phần của `journal_mode = WAL` với phần của `synchronous = NORMAL` |
| Plan chỉ lên tới 3000 VU | **Chưa biết điểm gãy của bản WAL** |
| JMeter và backend cùng máy | Ở mức tải cao hơn, giới hạn có thể là máy sinh tải |
| Độ bền dữ liệu | Với WAL + NORMAL, vài transaction cuối có thể mất khi mất điện. Thí nghiệm trả lời câu hỏi về nguyên nhân, không phải khuyến nghị cấu hình |
| Điều giả thuyết vẫn chưa giải thích | Vì sao ở lượt chính thức backend vẫn trả khoảng 509 lệnh ghi mỗi giây trong 80 giây với checkout còn nhanh trước khi sụp; và vì sao login chậm trước checkout (S3 của báo cáo 18) |
| Thông báo "Firmware Updater" | Một thông báo của hệ điều hành hiện lúc 09:00, sau khi lượt đối chứng đã kết thúc (thấy ở ảnh `doichung_sau_khi_xong.png`) |

## 6. Ý nghĩa đối với các báo cáo trước

Không báo cáo nào bị sửa; các điểm dưới đây cần đọc cùng chúng.

| Báo cáo | Nhận định ở đó | Thí nghiệm này thêm gì |
|---|---|---|
| 04 (mục 6.3), 09, 14 | Nguyên nhân gốc của việc sụp "chưa xác định"; ba giả thuyết | Giả thuyết "đường ghi SQLite" được một thí nghiệm can thiệp ủng hộ |
| 18, S1 | Tiền đề của AI sai (chắc chắn); "sụp vì chạm trần ghi" là giả thuyết | Phần giả thuyết nay có bằng chứng thực nghiệm, với các giới hạn ở mục 5 |
| 18, dòng 1a của bảng đề xuất | "Khả thi, đúng chỗ, lợi ích lớn nhất", dựa trên đo riêng | Đo trên backend thật dưới tải: không sụp tới 3000 VU, 1498,7 request/giây |
| 18, AI "hệ thống sụp vì tải đến theo cục chứ không phải vì thiếu năng lực trung bình" | Bản rà soát: câu này không có cơ sở | Khi năng lực ghi được nâng lên, hệ thống không sụp dưới cùng một tải; kết luận của AI sai |
| 15, 17 (nhịp chậm–nhanh của p95), 18 (nhiễu 50 giây) | Nguồn gốc chưa rõ, nghiêng về ổ đĩa | Nhiễu không còn ở lượt WAL (mục 3.2) |
| BUG-73 (issue #119) | "Nguyên nhân gốc chưa xác định" | Có thể bổ sung kết quả này vào issue; phiên executor không tự bình luận |
| README, ngưỡng endurance | Đầu trên "2600 VU đã thấy gãy" | Vẫn đúng cho backend gốc. Bản WAL là một backend khác, không thay các con số đó |

## 7. Tình trạng lockout

Đọc từ file `database.sqlite` của từng backend sau khi chạy, ở chế độ chỉ đọc (hai backend ở hai thư mục riêng nên cả hai file còn nguyên):

| | Đối chứng | WAL |
|---|---|---|
| Đơn hàng trong DB | 125 141 | 138 027 |
| `login_attempts` của 20 tài khoản nhánh đăng nhập sai | 10 ở cả 20 tài khoản | 10 ở cả 20 tài khoản |
| Số lần 401 / 403 của nhánh đó trong `.jtl` | 100 / 544 | 100 / 608 |
| Tài khoản luồng chính có bộ đếm khác 0 hoặc bị khóa | 0 / 3500 | 0 / 3500 |

Bộ đếm 10 là 5 lần sai được tính; 20 × 5 = 100, đúng bằng số lần 401 ở cả hai lượt. Cơ chế khóa hoạt động như nhau ở hai backend. Dữ liệu được reset ở lần khởi động backend kế tiếp; phiên executor không chạy thêm lượt reset riêng.

## 8. Ảnh cắt từ video

Sinh viên quay video cả hai lượt (`~/Videos/2026-12-02 08-47-47.mp4`, 1652,3 giây, và `~/Videos/2026-12-02 09-16-01.mp4`, 761,2 giây; ngoài repo). Tám khung hình được cắt bằng `ffmpeg`, và từng ảnh đã được mở xem trước khi đặt tên. Giây của test tính từ mốc `Running the test!` và được kiểm lại bằng dòng `Uptime` của `htop` (hai ảnh bậc 5 và bậc 6 của mỗi lượt cách nhau đúng 2 phút).

| Ảnh | Lượt, giây của test | Nội dung thấy được |
|---|---|---|
| [`doichung_giay020_lenh_va_SQLite_delete.png`](../evidence/thi_nghiem_wal/doichung_giay020_lenh_va_SQLite_delete.png) | Đối chứng, 20 | Lệnh chạy; `SUT: …/eshop-sut-main`; `SQLite: {"journal_mode":"delete", …, "wal_file":false}`; `node` PID 27626 |
| [`doichung_bac5_2600VU.png`](../evidence/thi_nghiem_wal/doichung_bac5_2600VU.png) | Đối chứng, 555 (bậc 5 đang giữ) | `summary + 35258 in 00:00:30 = 1175.2/s Avg: 135 … Max: 3055 … Active: 2602`; `node` 64,7% CPU, RES 234M |
| [`doichung_bac6_3000VU.png`](../evidence/thi_nghiem_wal/doichung_bac6_3000VU.png) | Đối chứng, 675 (bậc 6 đang giữ) | `summary + 35195 in 00:00:30 = 1176.9/s Avg: 678 … Max: 5665 … Active: 3002`; `node` 41,8% CPU, RES 264M |
| [`doichung_sau_khi_xong.png`](../evidence/thi_nghiem_wal/doichung_sau_khi_xong.png) | Đối chứng, sau khi xong | `meta.json`: `listen_overflows: 34115`, `syn_retrans: 31629`, `sut_dir` là `eshop-sut-main`, `journal_mode` là `delete` |
| [`wal_giay020_lenh_va_SQLite_wal.png`](../evidence/thi_nghiem_wal/wal_giay020_lenh_va_SQLite_wal.png) | WAL, 20 | Lệnh chạy có `SUT_DIR=…/eshop-sut-wal`; `SQLite: {"journal_mode":"wal", …, "synchronous_backend_log":1, …, "wal_file":true}`; `node` PID 31578 |
| [`wal_bac5_2600VU.png`](../evidence/thi_nghiem_wal/wal_bac5_2600VU.png) | WAL, 555 (bậc 5 đang giữ) | `summary + 38098 in 00:00:30 = 1269.9/s Avg: 1 … Max: 38 … Active: 2602`; `node` 75,9% CPU, RES 225M |
| [`wal_bac6_3000VU.png`](../evidence/thi_nghiem_wal/wal_bac6_3000VU.png) | WAL, 675 (bậc 6 đang giữ) | `summary + 44028 in 00:00:30 = 1467.6/s Avg: 1 … Max: 61 … Active: 3002`; `node` 85,4% CPU, RES 252M |
| [`wal_sau_khi_xong.png`](../evidence/thi_nghiem_wal/wal_sau_khi_xong.png) | WAL, sau khi xong | `meta.json`: `listen_overflows: 0`, `syn_retrans: 0`, `sut_dir` là `eshop-sut-wal`, `journal_mode` là `wal`, `synchronous_backend_log` là 1 |

- Mọi khung hình đều có terminal chạy JMeter và `htop` lọc theo `server.js` trong cùng khung.
- **Hai ảnh `doichung_bac5` và `doichung_bac6` thuộc lượt đối chứng ngày 02/12,** không phải lượt Stress chính thức ngày 01/12. Chúng cho thấy cùng plan ở hai bậc mà lượt chính thức thiếu ảnh lúc đang giữ tải; số liệu của chúng xấu hơn lượt chính thức (mục 5).
- CPU của tiến trình `node` trong ảnh ở bậc 6: 41,8% (đối chứng) và 85,4% (WAL). Con số của `htop` gồm cả các luồng phụ; nó cho thấy cùng điều với mục 3.3.

## 9. File

| File | Nội dung |
|---|---|
| `results/23120031_Stress_DoiChung_20261202.*`, `results/23120031_Stress_WAL_20261202.*` | `.jtl` thô, log JMeter và backend, `monitor.csv`, `meta.json`, `hinh_dang.txt`, `so_lieu.md`, `so_lieu.json` |
| `reports/23120031_Stress_DoiChung_20261202/`, `reports/23120031_Stress_WAL_20261202/` | HTML report của JMeter (percentile ở đó chỉ tính trên 20 000 mẫu cuối của mỗi sampler) |
| [`task2/thi_nghiem_wal/danh_gia.py`](../task2/thi_nghiem_wal/danh_gia.py), [`danh_gia.out.txt`](../task2/thi_nghiem_wal/danh_gia.out.txt) | Script áp tiêu chí (commit trước khi chạy) và output của nó |
| [`task2/thi_nghiem_wal/backend_wal.patch`](../task2/thi_nghiem_wal/backend_wal.patch) | Thay đổi duy nhất của bản WAL |
| `evidence/thi_nghiem_wal/` | Tám khung hình ở mục 8 và hai lượt chạy thử `thu_*` |

Chạy lại phần đánh giá từ gốc repo:

```
python3 task2/thi_nghiem_wal/danh_gia.py results/23120031_Stress_DoiChung_20261202 results/23120031_Stress_WAL_20261202
```
