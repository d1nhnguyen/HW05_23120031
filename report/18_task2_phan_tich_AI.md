# Task 2: bản phân tích của AI và bản rà soát

- **Bản phân tích của AI (nguyên văn, không sửa):** [`task2/phan_tich_AI_goc.md`](../task2/phan_tich_AI_goc.md), 281 dòng, sha256 `ece17b1d7c43a38cccee071795e55e6fd1434c308205f7c1d5478e26667276ca`.
- **Bản rà soát (nguyên văn):** [`task2/ra_soat/ra_soat.md`](../task2/ra_soat/ra_soat.md), sha256 `782023fa83a1d3e486b131272b4d5a7f759bfce89a561f518f4b779e7f294753` (bản đã sửa bốn lần ngày 02/12/2026, xem mục 10), kèm script và output ở [`task2/ra_soat/`](../task2/ra_soat/).
- **Ai làm gì:** bản phân tích do một phiên AI viết (mục 1); bản rà soát do một phiên AI khác viết và chạy (mục 3); sinh viên chạy prompt, chuyển kết quả giữa các phiên, và đồng ý với các nhận định S1–S4 của bản rà soát (mục 11).
- **Báo cáo này** tóm lại hai file trên. Mọi con số ở các mục 3 tới 6 và mục 9 lấy từ `ra_soat.md`, giữ nguyên; mục 7 đặt chúng cạnh số của các báo cáo 09, 14 và 17 ở những chỗ khác nhau.

## 0. Tóm tắt

| Câu hỏi | Trả lời |
|---|---|
| Số liệu AI tính có đúng không? | Có. Mọi bảng tính lại từ `.jtl` đều khớp, trừ một chỗ lệch 1 đơn vị (440 so với 441) |
| AI sai ở đâu? | 6 nhận định (S1–S6). Nặng nhất là S1: AI kết luận hệ thống "không thiếu năng lực trung bình" dựa trên một phép tính thiếu một nửa số lệnh ghi, vì không biết login cũng ghi vào SQLite |
| AI thiếu gì? | 5 điểm (T1–T5), đều do không được cấp lượt chạy bổ sung, số liệu tài nguyên hoặc mã nguồn |
| Đề xuất tối ưu có dùng được không? | 14 đề xuất con: 9 khả thi (1 đúng chỗ và lợi ích lớn, 8 lợi ích nhỏ hoặc có điều kiện), 2 không áp dụng được vì giả định sai về code, 1 không có tác dụng trong bài test, 1 không cần thiết, 1 ngoài phạm vi |
| AI làm được gì tốt? | Tự phát hiện percentile của HTML report chỉ tính trên 20.000 mẫu cuối; tự thấy tỉ lệ lỗi không phản ánh mức hỏng; tìm ra đợt nhiễu chu kỳ khoảng 50 giây ở bài Load mà các phiên trước bỏ sót |

## 1. Phiên AI

| Mục | Giá trị |
|---|---|
| Công cụ | Claude Code, phiên bản 2.1.333 |
| Model | `claude-fable-5-2` |
| Session ID | `011c9f54-5aec-4013-984f-51baef93521a` |
| Thời gian | 02/12/2026, 01:35 đến 01:43 (giờ Việt Nam) |
| Thư mục làm việc | `~/hw05_task2_input` |
| Đầu vào trong thư mục | 3 file `.jtl` thô, 3 file `statistics.json` (lấy từ HTML report), 3 plan `.jmx`, 2 fragment `.jmx` của Load, Stress, Spike chính thức. Ba file `.jtl` trùng từng byte với `results/` của repo này |
| Không được cấp | Mã nguồn backend; số liệu CPU, RAM, ổ đĩa (`monitor.csv`); kết quả Soak và hai lượt Spike bổ sung; các báo cáo 00–17 |
| Số lượt người dùng nhắn | 1 (prompt gốc, không sửa, không nhắc thêm) |
| Lệnh AI đã chạy | 15 lệnh Bash, 1 lệnh Write |
| Truy cập ngoài thư mục | Không có lệnh nào đọc repo bài làm, mã nguồn backend hay ghi nhớ của phiên khác. Có một lệnh đọc lại file kết quả do chính phiên đó sinh ra trong thư mục `tool-results` của nó |
| Đầu ra | `phan_tich_AI.md`, chép nguyên văn thành `task2/phan_tich_AI_goc.md` |
| Log phiên | `~/.claude/projects/-home-npdinh-hw05-task2-input/011c9f54-5aec-4013-984f-51baef93521a.jsonl` (ngoài repo) |

Prompt nguyên văn, lấy từ log phiên (lượt nhắn duy nhất của người dùng, lúc 01:35:11):

```
Thư mục này chứa kết quả ba bài test hiệu năng JMeter (Load, Stress, Spike) trên backend của một trang thương mại điện tử demo (Node.js + Express + SQLite, chạy trên laptop, JMeter và backend cùng máy). Mỗi bài có file .jtl thô, file statistics.json lấy từ HTML report của JMeter, và test plan .jmx. Cả ba bài chạy cùng một workflow: đăng nhập → tìm sản phẩm → xem chi tiết → thêm vào giỏ → thanh toán.

Hãy:
1. Phân tích kết quả từng bài: throughput, thời gian phản hồi (trung bình, trung vị, p90, p95, p99), tỉ lệ lỗi, theo từng endpoint.
2. Nhận xét hệ thống chịu tải tới đâu, điểm gãy ở đâu, endpoint nào là nút cổ chai, và hệ thống có hồi phục sau đột biến không.
3. Đề xuất ngưỡng hiệu năng (SLA) cho từng endpoint, có lý do.
4. Đề xuất các tối ưu cụ thể cho backend, xếp theo mức ưu tiên.

Viết toàn bộ phân tích vào file phan_tich_AI.md trong thư mục này. Mọi con số phải ghi rõ lấy từ file nào và tính như thế nào.
```

## 2. AI kết luận gì

Tóm lược; nội dung đầy đủ ở [`task2/phan_tich_AI_goc.md`](../task2/phan_tich_AI_goc.md).

| Chủ đề | Kết luận của AI | Mục trong file gốc |
|---|---|---|
| Vùng ổn định | Tới 2200 VU, khoảng 1097 request/giây, không lỗi, p95 mọi endpoint dưới 45 ms. Mức an toàn đề xuất: 1800 VU | 0, 3.1 |
| Điểm gãy | Giữa 2200 và 2600 VU. Ở 2600 VU login xấu dần (p95 511 ms) và hệ thống tự sụp sau khoảng 80 giây giữ tải, trước khi bậc 3000 bắt đầu | 0, 3.2 |
| Cơ chế sụp | Người dùng ảo bị đồng bộ thành làn sóng chu kỳ khoảng 13,5 giây. "Hệ thống sụp vì tải đến theo cục chứ không phải vì thiếu năng lực trung bình" | 3.2 |
| Nút cổ chai | Checkout đắt nhất và "là nơi hàng đợi hình thành"; login "hỏng đầu tiên từ góc nhìn người dùng" vì đi qua kết nối mới | 0, 3.3 |
| Hồi phục sau đột biến | Có, gần như tức thì, với đỉnh 1800 VU. AI tự ghi giới hạn: chưa biết hệ thống có thoát khỏi trạng thái sụp không | 3.4 |
| Cảnh báo về công cụ | Percentile trong `statistics.json` chỉ tính trên 20.000 mẫu cuối của mỗi nhãn; mọi percentile được tính lại từ `.jtl` | 0, 1 |
| Nhiễu chu kỳ | Ở bài Load, khoảng 50 giây một lần p95 tổng lên 20–36 ms; không do tải gây ra; nguồn gốc không rõ | 2.1 |
| SLA | Phạm vi 1800 VU; p95 login ≤ 100 ms, search và chi tiết ≤ 60 ms, cart ≤ 25 ms, checkout ≤ 75 ms; thêm ngưỡng cho đột biến, hồi phục và thời gian mở kết nối | 4 |
| Tối ưu | Sáu nhóm ưu tiên: đường ghi của checkout (WAL, prepared statement, transaction, worker thread); từ chối sớm khi quá tải; nhiều tiến trình; nhận kết nối; cache cho endpoint đọc; tìm nguồn nhiễu | 5 |

AI ghi rõ ở mục 3.3, 3.5 và 5 rằng nó không có mã nguồn backend và không có số liệu tài nguyên, nên các nguyên nhân bên trong server là giả thuyết.

## 3. Đối chiếu số liệu

**Ai viết bản rà soát.** `ra_soat.md`, các script `kiem_*.py`, `lib.py`, `do_sqlite.js` và các file output do một **phiên AI rà soát** viết và chạy, không phải sinh viên viết:

| Vai | Ai | Việc đã làm trong Task 2 |
|---|---|---|
| Phiên AI phân tích | Claude Code, `claude-fable-5-2`, session `011c9f54-5aec-4013-984f-51baef93521a` | Viết `phan_tich_AI.md` từ một prompt, chỉ có `.jtl`, `statistics.json` và test plan (mục 1) |
| Phiên AI rà soát | Claude Code, `claude-fable-5-2`, session `9678d568-ad82-4f09-86df-41b7e2be214e` | Viết `ra_soat.md`; viết và chạy các script kiểm; đo SQLite; sửa `ra_soat.md` bốn lần |
| Phiên executor | Claude Code, `claude-fable-5-2`, session `bfeefbea-0d4e-4976-b89f-e5037f552cdf` (phiên viết các báo cáo 00–17) | Chép hai bản vào repo, chạy lại script, đối chiếu với dữ liệu repo, phát hiện chín chỗ cần sửa trong bản rà soát (mục 10), viết báo cáo này |
| Sinh viên | 23120031 | Chạy prompt Task 2; chuyển kết quả giữa các phiên; duyệt cách xử lý các chỗ không khớp; rà soát và đồng ý với các nhận định S1–S4 (mục 11) |

Ba phiên AI dùng cùng một model. Phiên phân tích không thấy repo; phiên rà soát và phiên executor thấy repo và mã nguồn.

Cách rà soát (theo `ra_soat.md`):

- Tính lại mọi bảng và mọi con số từ `.jtl` thô bằng [`kiem_load_spike.py`](../task2/ra_soat/kiem_load_spike.py) và [`kiem_stress.py`](../task2/ra_soat/kiem_stress.py), cùng mốc thời gian và cùng công thức percentile mà AI ghi.
- Đối chiếu từng nhận định về backend với mã nguồn thật: `eshop-sut-main/backend/server.js` và `database.js`, commit `85af3ba`.
- Đo tốc độ ghi SQLite trên ổ đĩa của máy bằng [`do_sqlite.js`](../task2/ra_soat/do_sqlite.js): 3000 lệnh `INSERT`, mỗi lệnh một transaction. Script được chạy bốn lần; output ở [`do_sqlite.out.txt`](../task2/ra_soat/do_sqlite.out.txt) (lần đầu) và [`do_sqlite.out2.txt`](../task2/ra_soat/do_sqlite.out2.txt) (ba lần lặp lại).
- So các khoảng nhiễu của bài Load với số liệu tài nguyên bằng [`kiem_nhieu_load.py`](../task2/ra_soat/kiem_nhieu_load.py).
- Kiểm cấu hình nhân Linux: `net.ipv4.tcp_syn_linear_timeouts = 4`, `net.core.somaxconn = 4096`.

**Kiểm lại khi đưa vào repo (02/12/2026):** ba script Python được chạy lại từ repo (`lib.py` sửa một dòng đường dẫn); output giống hệt `kiem_load_spike.out.txt`, `kiem_stress.out.txt` và `kiem_nhieu_load.out.txt`, không khác dòng nào. `do_sqlite.js` được phiên executor chạy lại một lần từ repo (02/12/2026, 08:15, máy cắm sạc, backend tắt); output ở [`do_sqlite.out3.txt`](../task2/ra_soat/do_sqlite.out3.txt). Kết quả lần đo này nằm ngoài hai khoảng mà bản rà soát ghi lúc đó, và bản rà soát đã được cập nhật theo (mục 10, dòng 9):

| Cấu hình | Bản rà soát trước lần đo lại (`out.txt`, `out2.txt`) | Lần đo lại từ repo (`out3.txt`) | Bản rà soát hiện tại (cả ba file) |
|---|---|---|---|
| Mặc định | 438–495 lệnh ghi/giây, tám lần đo | 454 và 497 | **438–497 lệnh ghi/giây, mười lần đo** |
| WAL + NORMAL | 14.500–22.100 lệnh ghi/giây, bốn lần đo | 12 382 | **12.400–22.100 lệnh ghi/giây, năm lần đo, dao động mạnh giữa các lần** |

Hai điều rút ra không đổi: tốc độ ghi mặc định dưới 500 lệnh/giây, và WAL nhanh hơn hàng chục lần. Vì số đo WAL dao động từ 12 nghìn tới 22 nghìn giữa các lần, không nên đọc nó chính xác hơn mức "trên mười nghìn".

Toàn bộ số liệu tính lại đều khớp, trừ một chỗ lệch 1 đơn vị.

| Nhóm số liệu | Kết quả đối chiếu |
|---|---|
| Ba bảng cả lượt chạy (số mẫu, lỗi, trung bình, trung vị, p90, p95, p99, max, throughput) | Khớp toàn bộ |
| Bảng theo bậc của Stress (6 bậc, 5 endpoint, trung vị/p95/p99, throughput) | Khớp toàn bộ |
| Bảng theo pha của Spike | Khớp toàn bộ |
| Percentile trong `statistics.json` chỉ tính trên 20.000 mẫu cuối | Đúng. Tính lại trên 20.000 dòng cuối ra đúng 1343 / 4468 / 4922 / 5530,97 cho login của Stress |
| 30 lỗi ở ba thời điểm t = 609,8; 649,3–649,5; 703,5, đều là `ConnectTimeoutException` 5005–5006 ms | Khớp |
| Throughput cao nhất trong 10 giây: 1330,7/giây ở t = 640 | Khớp |
| Tỉ lệ login trên 500 ms ở bậc 2600: 5,11%; nửa đầu 2,91%; nửa sau 7,31% | Khớp |
| Trung vị login ở t = 594 là 1549 ms, t = 595 là 3086 ms; `Connect` trên 900 ms đầu tiên ở t = 596,05 | Khớp |
| Số lần `Connect` trên 900 ms trước t = 598 | AI ghi 440, tính lại ra 441 |
| Cụm `Connect` 1/2/3/4 giây: 3546, 3202, 2885, 1150 | 3546, 3200, 2885, 1149 khi làm tròn tới giây; lệch do cách chia khoảng |
| 30 trong 86 giây có không quá 5 lượt login hoàn thành; checkout hoàn thành tối đa 720/giây | Khớp |
| Hệ số biến thiên số login mỗi giây: 0,06–0,10; 0,11; 0,75 | 0,06–0,10; 0,10; 0,75 |
| Khoảng nghỉ giữa hai request của một thread: 999–3023 ms | Khớp |
| Load: 11 trong 29 khoảng 10 giây có p95 từ 20 ms trở lên | Khớp, đúng cả danh sách mốc thời gian |
| Spike: 711 mẫu trên 100 ms, 691 mẫu ở t = 105–110 | Khớp |

Bốn bẫy AI tự tránh được, trong khi các phiên trước từng mắc hoặc phải được nhắc:

- Percentile của HTML report chỉ tính trên 20.000 mẫu cuối.
- Tỉ lệ lỗi 0,005% không phản ánh mức hỏng của bậc 3000.
- Hệ thống sụp trước khi bậc 3000 bắt đầu, lúc vẫn còn 2602 thread.
- Ở bậc 2600 thời gian `Connect` vẫn dưới 2 ms, nên login chậm ở bậc này không phải do gửi lại SYN. Phiên executor trước đây từng kết luận ngược lại (đã sửa ở báo cáo 04).

Một điều AI tìm ra mà các phiên trước bỏ sót: đợt nhiễu lặp lại khoảng 50 giây một lần trong bài Load. Bản rà soát đối chiếu với `23120031_Load_20261201.monitor.csv` (AI không có file này), cách tính trong `kiem_nhieu_load.py`:

| | 11 khoảng nhiễu | 18 khoảng còn lại |
|---|---|---|
| `iowait` | 3,3–5,7% (trung bình 4,55%) | 2,4–3,0% (trung bình 2,62%) |
| Số lệnh ghi của tiến trình Node mỗi giây | 2411–2742 (trung bình 2559) | 2642–2801 (trung bình 2729) |

`iowait` tách hẳn hai nhóm, còn **số lệnh ghi thì chồng lên nhau** (2642–2742 thuộc cả hai nhóm). Hai số này nghiêng về phía ổ đĩa, nhưng chưa đủ để kết luận.

## 4. Nhận định sai hoặc quá tự tin (S1–S6)

| # | AI viết | Thực tế | Mức độ | Vì sao AI sai |
|---|---|---|---|---|
| S1 | Mục 3.2: "Tải trung bình ở 3000 VU chỉ cần khoảng 300 checkout/giây, thấp hơn mức 600–720 mà server làm được. Hệ thống sụp vì tải đến theo cục chứ không phải vì thiếu năng lực trung bình." | Xem phần tách hai mức ngay dưới bảng | Tiền đề sai (chắc chắn); nguyên nhân thay thế là giả thuyết | Không có mã nguồn, và đặc tính của endpoint: lệnh ghi trong login không lộ ra ở thời gian phản hồi, vì server trả kết quả trước khi `UPDATE` xong |
| S2 | Mục 3.2 bước 3: "Server hoàn thành tối đa 600–720 checkout mỗi giây" được dùng làm năng lực của server | 720 là số checkout được trả về trong một giây ngay sau một đợt khựng, tức là hàng đợi xả ra cùng lúc. Nó không phải tốc độ duy trì được. Phép đo riêng cho thấy tốc độ ghi duy trì là dưới 500/giây | Diễn giải sai | Lấy giá trị đỉnh của một chuỗi dao động làm năng lực |
| S3 | Mục 3.3: login hỏng trước "vì là request duy nhất đi qua kết nối mới: khi server bận, kết nối mới phải chờ được accept, còn request trên kết nối keep-alive thì không" | Chưa có bằng chứng. Request trên kết nối keep-alive cũng phải chờ cùng một event loop đọc. Mã nguồn cho một cách giải thích khác: login là bước duy nhất chạy 2 lệnh SQL, gồm một `SELECT` theo cột `email` không có index và một `UPDATE`. Chưa cách nào được kiểm chứng | Quá tự tin | Viết giả thuyết thành khẳng định; không có mã nguồn |
| S4 | Mục 0 và 3.3: "checkout là nơi hàng đợi hình thành khi quá tải" | Ở bậc 2600, nơi quá tải bắt đầu, p95 checkout vẫn là 43 ms trong khi login là 511 ms. Số liệu của chính AI cho thấy hàng đợi lộ ra ở login trước. Checkout chỉ chậm từ lúc đã sụp | Mâu thuẫn nội bộ | Gộp hai giai đoạn (trước và sau khi sụp) vào một kết luận |
| S5 | Mục 0: hồi phục "ngay trong giây đầu"; bảng mục 4: "dưới 2 giây" | Hai chỗ không thống nhất. Tính lại: p95 là 25 ms ở t = 128, 9 ms ở t = 129, 7 ms ở t = 130 | Nhỏ | Sơ suất khi tóm tắt |
| S6 | Số lần `Connect` trên 900 ms trước t = 598: 440 | 441 | Không đáng kể | Khác cách lấy biên |

**Cập nhật ngày 02/12/2026:** phần giả thuyết của S1 đã được kiểm bằng một thí nghiệm can thiệp, và theo tiêu chí ghi trước thì nó được ủng hộ: với WAL và `synchronous = NORMAL`, cùng bài Stress không sụp tới 3000 VU ([báo cáo 19](19_thi_nghiem_wal_ke_hoach.md) là kế hoạch, [báo cáo 20](20_thi_nghiem_wal_ket_qua.md) là kết quả và các giới hạn). Đoạn dưới đây được giữ như lúc viết, trước thí nghiệm.

**S1 có hai mức chắc chắn khác nhau, và không được gộp làm một.**

Phần chắc chắn: tiền đề của AI sai.

- Login cũng ghi vào SQLite: mỗi lượt đăng nhập đúng chạy một lệnh `UPDATE users` (`server.js` dòng 46–49).
- Mỗi vòng workflow vì vậy có 2 lệnh ghi, không phải 1. Nhu cầu ghi là khoảng 440/giây ở 2200 VU, khoảng 512/giây ở 2600 VU, 600/giây ở 3000 VU.
- Phép tính của AI ("chỉ cần khoảng 300 checkout/giây") thiếu một nửa số lệnh ghi, nên câu "không phải vì thiếu năng lực trung bình" không có cơ sở.

Phần còn là giả thuyết: hệ thống sụp vì chạm trần ghi của SQLite.

- Điều ủng hộ: backend không đặt `PRAGMA` nào, nên mỗi lệnh ghi là một transaction có fsync. Đo riêng trên ổ đĩa này, mười lần đo: 438–497 lệnh ghi mỗi giây. Nhu cầu ở 2200 VU (chạy sạch) chạm mép dưới của khoảng đo đó, còn nhu cầu ở 2600 VU (sụp sau 80 giây) vượt mép trên.
- Điều giả thuyết chưa giải thích trọn: ở bậc 2600 backend vẫn trả khoảng 509 login và checkout mỗi giây trong 80 giây của cửa sổ `[512, 592)` với p95 checkout còn thấp.
- Chưa được chứng minh trên backend thật (mục 9).

## 5. Phần AI thiếu (T1–T5)

| # | Thiếu gì | Thông tin đúng | Vì sao thiếu |
|---|---|---|---|
| T1 | Không biết hệ thống có tự thoát khỏi trạng thái sụp không (AI tự nêu ở mục 3.4) | Lượt Spike bổ sung với đỉnh 2600 VU: p95 login lên 3808 ms ở đỉnh, hết quá tải trong 5 giây sau khi tải giảm, 0 lỗi. Sau đó vẫn chưa trùng hẳn mức nền trước đột biến (p95 login 12 so với 7 ms, checkout 29 so với 13 ms, theo [báo cáo 14](14_ket_qua_spike_vuot_nguong_cam_sac.md)) | Không được cấp file của lượt chạy bổ sung |
| T2 | Không biết 2200 VU có giữ được lâu hơn 90 giây không (AI tự nêu ở mục 3.5) | Soak 2000 VU trong 15 phút: 958.000 mẫu, 0 lỗi, 996 request/giây ([báo cáo 17](17_ket_qua_soak_2000VU.md)) | Như trên |
| T3 | Không nói gì về bộ nhớ | RSS của Node tăng khoảng 8 MB mỗi phút trong Soak 2000 VU. Giỏ hàng nằm trong biến `userCarts` của tiến trình và không bao giờ được xóa sau checkout (`server.js` dòng 14 và 290–309) | Không có số liệu tài nguyên, không có mã nguồn |
| T4 | Không nhận ra vấn đề bảo mật đằng sau nhận xét "không có băm mật khẩu nặng" | Mật khẩu lưu và so sánh dạng văn bản thường (BUG-70, issue #116) | Không có mã nguồn; prompt chỉ hỏi về hiệu năng |
| T5 | SLA không có tiêu chí cho chạy dài | Ở Soak 2000 VU, p95 login theo từng phút dao động 32–102 ms, tức chạm ngưỡng 100 ms mà AI đề xuất. Phạm vi 1800 VU mà AI chọn là hợp lý | Chỉ có ba lượt chạy ngắn |

Với T3, báo cáo 17 ghi thêm một điều cần đọc cùng: RSS về khoảng 100 MB sau khi hết tải dù giỏ hàng còn nguyên, nên chưa có bằng chứng rằng giỏ hàng là nguyên nhân của mức tăng đó.

## 6. Phân loại đề xuất tối ưu theo mã nguồn thật

| Đề xuất | Phân loại | Đối chiếu với mã nguồn |
|---|---|---|
| 1a. Bật `journal_mode = WAL`, `synchronous = NORMAL` | Khả thi, đúng chỗ, lợi ích lớn nhất | `database.js` không có lệnh `PRAGMA` nào. Đo riêng: 438–497 lệnh ghi/giây với mặc định (mười lần đo), 12.400–22.100 lệnh ghi/giây với WAL + NORMAL (năm lần đo, dao động mạnh giữa các lần); số liệu trong `do_sqlite.out.txt`, `do_sqlite.out2.txt` và `do_sqlite.out3.txt` |
| 1b. Prepared statement tạo sẵn | Khả thi, lợi ích nhỏ | Các route đang truyền chuỗi SQL vào `db.run` mỗi lần gọi |
| 1c. Gói các câu lệnh của một đơn hàng trong một transaction | Không áp dụng được | Checkout chỉ có một lệnh `INSERT` (`server.js` dòng 297–309). Nó không đọc giỏ hàng và không ghi dòng chi tiết đơn nào. AI giả định một cấu trúc không tồn tại |
| 1d. Chuyển thao tác ghi sang worker thread nếu driver đồng bộ | Không áp dụng được | Driver là `sqlite3` (node-sqlite3), vốn chạy truy vấn ngoài event loop. AI có ghi điều kiện "nếu" |
| 2. Giới hạn số request đồng thời, trả 503 sớm | Khả thi, chưa có trong code | Backend không có middleware giới hạn nào. Riêng ý "timeout để không xử lý tiếp" chỉ làm được một phần, vì lệnh SQLite đã gửi đi thì không hủy được |
| 3. Chạy nhiều tiến trình bằng `cluster` | Khả thi có điều kiện, và điều kiện AI nêu là đúng một nửa | Giỏ hàng đúng là nằm trong bộ nhớ tiến trình (`userCarts`). Bộ đếm khóa tài khoản thì nằm trong SQLite, không phải bộ nhớ. Nếu chưa bật WAL, nhiều tiến trình cùng ghi sẽ gặp `SQLITE_BUSY` và trả 500. Checkout không đọc giỏ hàng, nên workflow test vẫn chạy qua dù giỏ hàng đã hỏng |
| 4a. Tăng backlog của `listen` | Khả thi, chỉ chữa triệu chứng (AI tự nói) | `app.listen(PORT)` dùng mặc định 511 của Node; `somaxconn` của máy là 4096. Nhận định về SYN bị bỏ là đúng: nhân Linux của máy gửi lại SYN mỗi giây một lần (`tcp_syn_linear_timeouts = 4`), khớp với các cụm 1/2/3/4 giây |
| 4b. `keepAliveTimeout` dài hơn | Không có tác dụng trong bài test này | Test plan cố ý mở kết nối mới mỗi vòng; trong một vòng, think-time 1–3 giây ngắn hơn mặc định 5 giây của Node |
| 4c. Đặt nginx phía trước | Khả thi, ngoài phạm vi backend | Không kiểm chứng được bằng dữ liệu hiện có |
| 5a. Cache search và chi tiết sản phẩm | Khả thi, lợi ích nhỏ (AI tự nói) | Hai route đọc thẳng SQLite mỗi lần gọi |
| 5b. Thay `LIKE '%từ khóa%'` bằng FTS5 | Đoán đúng câu truy vấn, nhưng không cần thiết | `server.js` dòng 144 đúng là `LIKE '%…%'`. Bảng sản phẩm nhỏ và trung vị search là 1–2 ms. Vấn đề thật của dòng này là ghép chuỗi gây SQL injection (BUG-71, issue #117), AI không thấy được |
| 6. Tìm nguồn nhiễu chu kỳ 50 giây | Hợp lý | Ý "checkpoint WAL" không áp dụng vì backend chưa bật WAL |
| Ghi nhận phụ: `total_amount` do client gửi; `/api/products/{id}` trả 200 `{}`; `price` kiểu chuỗi với id chẵn | Đúng cả ba | `server.js` dòng 299 và 159–165. Điều đầu là issue #5 đã có |

Tổng kết: 14 đề xuất con, 9 khả thi (1 đúng chỗ và lợi ích lớn, 8 lợi ích nhỏ hoặc có điều kiện), 2 không áp dụng được vì giả định sai về code, 1 không có tác dụng trong bài test, 1 không cần thiết, 1 ngoài phạm vi.

Ghi chú khi đọc bảng: bảng có 12 dòng đề xuất nhưng tổng kết đếm 14, vì dòng 2 gộp ba ý của AI ở ưu tiên 2 (trả 503 sớm, đo độ trễ event loop làm tín hiệu, timeout phía server).

## 7. Khác với báo cáo trước ở đâu, vì sao

Bản rà soát dùng cùng mốc với AI: `t = 0` là mẫu đầu tiên trong `.jtl`. Các báo cáo 08–17 dùng mốc `Running the test!`, sớm hơn khoảng 2 giây, và chia cửa sổ thô hơn. Vì vậy ba con số dưới đây khác nhau dù cùng tính từ một file. **Cả hai đều đúng với cửa sổ của mình;** báo cáo 09, báo cáo 17 và issue #119 không bị sửa.

| Đại lượng | Bản rà soát và bản phân tích của AI | Báo cáo trước | Vì sao khác |
|---|---|---|---|
| p95 login ở bậc 2600 của Stress | **511 ms.** Cửa sổ `[512, 592)`, 80 giây, mốc mẫu đầu tiên của `.jtl`. AI cố ý dừng cửa sổ ở t = 592 vì từ t ≈ 593 hệ thống bắt đầu sụp | **1033 ms** ([báo cáo 09](09_ket_qua_stress.md), mục 3.2). Cửa sổ 510–600, 90 giây, mốc `Running the test!`. Cùng báo cáo, mục 4.0: 2016 ms nếu cửa sổ lệch muộn 1,7 giây | Cửa sổ của báo cáo 09 gồm cả đoạn sụp ở cuối bậc; cửa sổ của AI thì không. Báo cáo 09 mục 4.0 đã ghi rằng con số này rất nhạy với mốc cửa sổ. Cùng lý do, p95 checkout là 43 ms ở đây và 55 ms ở báo cáo 09 |
| Bậc 2600 giữ được bao lâu trước khi sụp | **Khoảng 80 giây.** AI xác định theo từng giây: trung vị login vọt lên ở t = 594–595 (mốc mẫu đầu), tính từ đầu cửa sổ t = 512 | **Khoảng 75 giây** (báo cáo 09, báo cáo 14 mục 7.2, issue #119). Xác định theo chuỗi 15 giây: đoạn sụp nằm trong khoảng 585–600 (mốc `Running the test!`), tính từ đầu cửa sổ giữ tải 510 | Độ phân giải khác nhau (1 giây so với 15 giây) và mốc lệch khoảng 2 giây. Con số 75 là mép đầu của khoảng 15 giây chứa đoạn sụp, nên thô hơn |
| p95 login theo từng phút ở Soak 2000 VU | **32–102 ms.** Các phút tính từ mốc mẫu đầu tiên của `.jtl` | **32–101 ms** ([báo cáo 17](17_ket_qua_soak_2000VU.md), mục 3.1). Các phút tính từ mốc `Running the test!`, giây 120–1020 | Mốc lệch khoảng 2 giây làm ranh giới của 15 phút dịch đi, nên các mẫu ở mép phút rơi sang phút khác. Khi đưa vào repo, cả hai khoảng đều được tính lại và đều ra đúng như ghi |

Kết luận rút ra từ ba đại lượng này không đổi theo mốc: ở 2600 VU login đã xấu rõ trước khi sụp, hệ thống sụp sau khoảng 75–80 giây giữ tải, và ở 2000 VU p95 login theo phút chạm ngưỡng 100 ms mà AI đề xuất.

## 8. Vì sao AI sai

### 8.1 Chất lượng prompt

Prompt (mục 1) chỉ cấp kết quả đo và test plan, và chỉ hỏi về hiệu năng.

| Thiếu trong prompt | Hệ quả | Mục |
|---|---|---|
| **Không cấp mã nguồn backend** | AI không biết login có lệnh `UPDATE`, nên tính thiếu một nửa số lệnh ghi | S1 |
| | AI không biết login chạy 2 lệnh SQL và cột `email` không có index, nên chỉ còn một cách giải thích (kết nối mới) và viết nó thành khẳng định | S3 |
| | AI giả định checkout có nhiều câu lệnh, và để ngỏ khả năng driver đồng bộ | 1c, 1d |
| | AI đoán đúng câu `LIKE` nhưng không thấy lỗi ghép chuỗi SQL; không thấy mật khẩu lưu dạng rõ | 5b, T4 |
| **Không cấp số liệu tài nguyên** (`monitor.csv`) | AI không nói gì về bộ nhớ; không thể thu hẹp nguồn gốc đợt nhiễu 50 giây về phía ổ đĩa | T3, mục 3 |
| **Không cấp các lượt chạy bổ sung** (Soak, Spike vượt ngưỡng) | Hai câu hỏi AI tự nêu là còn mở (hệ thống có thoát khỏi trạng thái sụp không; 2200 VU có giữ được lâu không) đã có số liệu trả lời, nhưng AI không được thấy. SLA không có tiêu chí cho chạy dài | T1, T2, T5 |
| **Chỉ hỏi về hiệu năng** | Nhận xét "không có băm mật khẩu nặng" dừng ở góc độ hiệu năng | T4 |

Một điểm của prompt có tác dụng tốt: yêu cầu "mọi con số phải ghi rõ lấy từ file nào và tính như thế nào". AI ghi công thức percentile, công thức throughput và cửa sổ của từng bảng, nhờ đó bản rà soát tính lại được và thấy toàn bộ số liệu khớp.

Đây là thiếu sót có chủ ý của cách thiết kế Task 2 (cho AI phân tích chỉ từ kết quả đo, rồi đi tìm chỗ nó hiểu sai), không phải lỗi vô ý khi viết prompt. Nó cho thấy những gì không thể rút ra chỉ từ `.jtl`.

### 8.2 Giới hạn của model

Các lỗi dưới đây không do thiếu dữ liệu: AI có đủ thông tin để viết thận trọng hơn, và ở chỗ khác trong cùng file nó đã viết thận trọng.

| Kiểu lỗi | Biểu hiện | Mục |
|---|---|---|
| **Viết giả thuyết thành khẳng định** | "Nó hỏng trước vì là request duy nhất đi qua kết nối mới" được viết như một sự thật, dù ngay đoạn trước AI ghi "tôi không có mã nguồn backend nên đây là suy luận từ triệu chứng" | S3 |
| | "Hệ thống sụp vì tải đến theo cục chứ không phải vì thiếu năng lực trung bình": một câu loại trừ nguyên nhân, dựa trên một phép tính mà AI không có cách kiểm | S1 |
| **Lấy giá trị đỉnh làm năng lực** | 720 checkout hoàn thành trong một giây, ngay sau một đợt khựng, được dùng làm "mức mà server làm được", rồi đem so với nhu cầu trung bình | S2 |
| **Gộp hai giai đoạn vào một kết luận** | "Checkout là nơi hàng đợi hình thành khi quá tải" đúng sau khi đã sụp, sai ở lúc quá tải bắt đầu; bảng của chính AI cho thấy điều đó | S4 |
| **Không thống nhất giữa tóm tắt và thân bài** | Hồi phục "ngay trong giây đầu" ở mục 0, "dưới 2 giây" ở mục 4 | S5 |

**Kiểu lỗi đầu tiên không riêng gì phiên AI của Task 2.** Phiên executor (phiên AI viết các báo cáo 00–17 của bài này) mắc đúng lỗi đó ở báo cáo 14 (và trước đó ở báo cáo 04): nó viết gói SYN được gửi lại "sau khoảng 1 giây và 3 giây". Câu đó viết theo kiến thức chung về lịch gửi lại tăng dần của TCP, không kiểm `sysctl` của máy. Máy này gửi lại SYN mỗi giây một lần (`tcp_syn_linear_timeouts = 4`), và số liệu của chính báo cáo 14 đã có một cụm ở 2 giây. Lỗi được phát hiện khi đối chiếu với bản rà soát này, và đã sửa ngày 02/12/2026 ở báo cáo 14 (commit `[Spike] Sửa mô tả chu kỳ gửi lại SYN trong báo cáo 14 theo cấu hình máy`) và báo cáo 04 (commit `[plan] Sửa mô tả chu kỳ gửi lại SYN trong báo cáo 04`). Phiên AI của Task 2 thì nhận ra đúng các cụm 1, 2, 3, 4 giây từ dữ liệu.

### 8.3 Đặc tính của endpoint

Một số lỗi đến từ chỗ hành vi của endpoint che mất thông tin, khiến số đo từ phía client không đủ để thấy điều đang xảy ra.

| Đặc tính | Vì sao nó đánh lừa phép phân tích từ `.jtl` | Mục |
|---|---|---|
| **Login có lệnh ghi ẩn** | Về nghiệp vụ, đăng nhập là thao tác đọc. Trong mã nguồn, mỗi lượt đăng nhập đúng chạy thêm một lệnh `UPDATE users` để đưa bộ đếm khóa về 0. Không có gì trong request, response hay test plan cho thấy điều đó | S1 |
| **Login trả kết quả trước khi ghi xong** | `server.js` gọi `db.run(UPDATE …)` rồi trả response ngay, không chờ lệnh ghi hoàn tất. Chi phí của lệnh ghi vì vậy không nằm trong `elapsed` của login: trung vị login chỉ 2–3 ms, và AI suy ra (hợp lý, từ số đo) rằng login không đắt | S1, S3 |
| **Checkout thì chờ ghi xong mới trả** | Response của checkout cần `orderId` của dòng vừa ghi, nên `elapsed` của nó gồm cả lệnh ghi. Checkout vì vậy trông như endpoint ghi duy nhất và đắt nhất, dẫn AI tới chỗ đặt toàn bộ vấn đề ghi vào checkout | S1, S4 |
| **Login là bước duy nhất mở kết nối mới** | Test plan mở kết nối TCP mới ở mỗi vòng, đúng ở bước login. "Đi qua kết nối mới" và "chạy 2 lệnh SQL" vì vậy luôn đi cùng nhau trong dữ liệu; từ `.jtl` không tách được hai cách giải thích | S3 |
| **Server trả 200 cả khi chậm 3–5 giây** | Tỉ lệ lỗi gần như bằng 0 ngay lúc hệ thống không dùng được. Đây là bẫy AI đã tự tránh | Mục 3 |

Điểm chung: ba đặc tính đầu là hệ quả của cách backend được viết, và chỉ lộ ra khi đọc mã nguồn. Đặc tính thứ tư là hệ quả của cách test plan được thiết kế.

## 9. Giới hạn của bản rà soát

Chép từ `ra_soat.md`:

- Phép đo 438–497 lệnh ghi/giây làm trên một file SQLite riêng, lúc máy rảnh, không phải trên backend đang chịu tải. Nó cho thấy giả thuyết "trần ghi của SQLite" khớp với điểm gãy, chưa phải chứng minh trên hệ thống thật. Cách chứng minh: bật WAL trên một bản sao backend rồi chạy lại bài Stress.
- Nguyên nhân login hỏng trước checkout (S3) vẫn chưa xác định.
- Nguồn gốc đợt nhiễu 50 giây chưa xác định.

## 10. Bản rà soát đã được sửa những gì

`ra_soat.md` trong repo là bản thứ năm. Bốn lần sửa đều xảy ra ngày 02/12/2026. **Cả chín chỗ dưới đây do phiên executor phát hiện** khi đối chiếu bản rà soát với dữ liệu trong repo lúc đưa nó vào. Phiên executor chỉ nêu chỗ không khớp; sinh viên quyết định cách xử lý và chuyển lại cho phiên AI rà soát, phiên đó sửa `ra_soat.md`, rồi file được chép lại nguyên văn vào repo sau mỗi lần sửa.

| Lần | Chỗ sửa | Trước lần sửa đó ghi | Sau lần sửa đó ghi | Phát hiện bằng cách nào |
|---|---|---|---|---|
| 1 | T1: hồi phục sau Spike 2600 VU | "về mức nền trong 5 giây" | Hết quá tải trong 5 giây, nhưng chưa trùng hẳn mức nền (p95 login 12 so với 7 ms, checkout 29 so với 13 ms) | So với báo cáo 14, mục 4 |
| 1 | S1: mức chắc chắn | Kết luận của AI "là ngược", viết như đã chắc | Tách hai mức: tiền đề của AI sai là chắc chắn; "sụp vì chạm trần ghi" là giả thuyết | Bản trước mâu thuẫn với chính mục giới hạn của nó; và báo cáo 09 cho thấy ở bậc 2600 backend vẫn trả hơn 500 login và checkout mỗi giây với p95 checkout thấp |
| 1 | Dòng "truy cập ngoài thư mục" | "Không" | Có một lệnh đọc lại file kết quả do chính phiên đó sinh ra | Đọc log phiên |
| 1 | Thêm mục "Mốc thời gian và cửa sổ" | Không có | Giải thích vì sao số khác các báo cáo 08–17 | Ba chỗ số khác báo cáo 09 và 17 (mục 7) |
| 2 | Tốc độ ghi với WAL | 12.900–22.100, "hai lần đo" | 14.500–22.100, bốn lần đo; mặc định 438–495, tám lần đo | File output lúc đó chỉ có một lần đo WAL; con số 12.900 không có trong file nào. Bản rà soát đo lặp lại và thêm `do_sqlite.out2.txt` |
| 2 | Nhiễu bài Load, đối chiếu `monitor.csv` | `iowait` 4–6% so với 3%; lệnh ghi 2410–2560 so với 2640–2800 | `iowait` 3,3–5,7% so với 2,4–3,0%; lệnh ghi 2411–2742 so với 2642–2801, có chồng lên nhau | Tính lại từ `monitor.csv` theo 11 khoảng AI liệt kê không ra số cũ. Bản rà soát thêm `kiem_nhieu_load.py` |
| 2 | S1: số login và checkout mỗi giây ở bậc 2600 | 512 "trong 80 giây" | Khoảng 509 trong cửa sổ `[512, 592)` | 512 là số của cửa sổ 90 giây ở báo cáo 09; tính lại trong cửa sổ của chính bản rà soát ra khoảng 509 |
| 3 | S1: vị trí của trần ghi so với nhu cầu | Ngưỡng 438–495 "nằm đúng giữa" 2200 VU và 2600 VU | Nhu cầu ở 2200 VU chạm mép dưới của khoảng đo, nhu cầu ở 2600 VU vượt mép trên | Nhu cầu ở 2200 VU là khoảng 440 lệnh/giây, trong khi ba trong tám lần đo cho 438, 441 và 447: nhu cầu không nằm hẳn dưới khoảng đo |
| 4 | Khoảng đo tốc độ ghi SQLite | Mặc định 438–495 (tám lần đo); WAL 14.500–22.100 (bốn lần đo) | Mặc định 438–497 (mười lần đo); WAL 12.400–22.100 (năm lần đo, dao động mạnh); dẫn thêm `do_sqlite.out3.txt` | Phiên executor chạy `do_sqlite.js` một lần từ repo: 454 và 497 với mặc định, 12 382 với WAL, đều ngoài hoặc sát mép hai khoảng cũ |

Cùng đợt đối chiếu này, chiều ngược lại cũng xảy ra: bản rà soát chỉ ra câu sai về chu kỳ gửi lại SYN trong báo cáo 14 và báo cáo 04 của phiên executor (mục 8.2); hai báo cáo đó đã được sửa.

Điều rút ra cho AI Audit: bản rà soát do AI viết cũng có lỗi số liệu và lỗi diễn đạt quá mức, cùng loại với lỗi nó chỉ ra ở bản phân tích; chúng chỉ lộ ra khi mỗi con số phải đi kèm một file tính lại được. Dòng 9 còn cho thấy một khoảng "đo được" rộng ra mỗi khi đo thêm: một khoảng báo từ vài lần đo không phải là giới hạn của đại lượng.

## 11. Ý kiến của người làm

Sinh viên đã rà soát bản rà soát và **đồng ý** với cả bốn nhận định dưới đây (ghi nhận ngày 02/12/2026). Phiên executor không nhận được lý do riêng nào của sinh viên để ghi vào đây; lập luận của từng nhận định là của phiên AI rà soát, ở mục 4.

| # | Nhận định của bản rà soát | Đồng ý / phản bác | Lý do |
|---|---|---|---|
| S1 | Tiền đề của AI sai (thiếu lệnh ghi của login); "sụp vì chạm trần ghi" là giả thuyết | sinh viên đồng ý với bản rà soát | Như bản rà soát, mục 4 |
| S2 | 720 checkout/giây là giá trị đỉnh sau một đợt khựng, không phải năng lực duy trì | sinh viên đồng ý với bản rà soát | Như bản rà soát, mục 4 |
| S3 | "Login hỏng trước vì đi qua kết nối mới" chưa có bằng chứng | sinh viên đồng ý với bản rà soát | Như bản rà soát, mục 4 |
| S4 | "Checkout là nơi hàng đợi hình thành" mâu thuẫn với số liệu của chính AI ở bậc 2600 | sinh viên đồng ý với bản rà soát | Như bản rà soát, mục 4 |

## 12. File

| File | Nội dung | Nguồn và thay đổi |
|---|---|---|
| [`task2/phan_tich_AI_goc.md`](../task2/phan_tich_AI_goc.md) | Bản phân tích của AI | Chép nguyên văn từ `~/hw05_task2_input/phan_tich_AI.md`; trùng từng byte |
| [`task2/ra_soat/ra_soat.md`](../task2/ra_soat/ra_soat.md) | Bản rà soát | Chép nguyên văn từ `~/hw05_task2_review/ra_soat.md`; trùng từng byte |
| `task2/ra_soat/kiem_load_spike.py`, `kiem_stress.py` | Tính lại số liệu từ `.jtl` | Nguyên văn |
| `task2/ra_soat/kiem_nhieu_load.py` | So khoảng nhiễu của bài Load với `monitor.csv` | Nguyên văn; nhận thư mục `results` qua tham số nên không cần sửa đường dẫn |
| `task2/ra_soat/kiem_load_spike.out.txt`, `kiem_stress.out.txt`, `kiem_nhieu_load.out.txt` | Output của lần chạy gốc | Nguyên văn |
| `task2/ra_soat/do_sqlite.out.txt`, `do_sqlite.out2.txt` | Output của bốn lần đo tốc độ ghi của phiên rà soát (một lần và ba lần) | Nguyên văn |
| `task2/ra_soat/do_sqlite.out3.txt` | Output của một lần đo lại từ repo | Do phiên executor chạy `node task2/ra_soat/do_sqlite.js` ngày 02/12/2026; bản rà soát hiện tại đã dẫn file này |
| `task2/ra_soat/lib.py` | Hàm đọc `.jtl` và tính percentile | Sửa đúng một dòng: biến `D` trỏ về `results/` của repo thay cho `/home/npdinh/hw05_task2_input/`; dòng gốc giữ trong chú thích |
| `task2/ra_soat/do_sqlite.js` | Đo tốc độ ghi SQLite | Sửa đúng một dòng: đường dẫn tới `sqlite3` lấy theo biến `SUT_DIR`, mặc định `../../eshop-sut-main` tính từ gốc repo; dòng gốc giữ trong chú thích |

Chạy lại từ gốc repo:

```
python3 task2/ra_soat/kiem_load_spike.py | diff - task2/ra_soat/kiem_load_spike.out.txt
python3 task2/ra_soat/kiem_stress.py     | diff - task2/ra_soat/kiem_stress.out.txt
python3 task2/ra_soat/kiem_nhieu_load.py results | diff - task2/ra_soat/kiem_nhieu_load.out.txt
node task2/ra_soat/do_sqlite.js          # tạo ba file bench_*.sqlite cạnh script; kết quả thay đổi theo lần đo
```
