# Rà soát bản phân tích của AI (Task 2)

## Phiên AI được rà soát

| Mục | Giá trị |
|---|---|
| Công cụ | Claude Code, model `claude-fable-5-2` |
| Session ID | `011c9f54-5aec-4013-984f-51baef93521a` |
| Thời gian | 02/12/2026, 01:35 đến 01:43 (giờ Việt Nam) |
| Thư mục làm việc | `~/hw05_task2_input` (chỉ có 3 `.jtl`, 3 `statistics.json`, 3 plan, 2 fragment) |
| Số lượt người dùng nhắn | 1 (prompt gốc, không sửa, không nhắc thêm) |
| Đầu ra | `phan_tich_AI.md`, 281 dòng, sha256 `ece17b1d7c43a38cccee071795e55e6fd1434c308205f7c1d5478e26667276ca` |
| Truy cập ngoài thư mục | Không có lệnh nào đọc repo bài làm, mã nguồn backend hay ghi nhớ của phiên khác. Có một lệnh đọc lại file kết quả do chính phiên đó sinh ra trong thư mục `tool-results` của nó |

Phiên này không có mã nguồn backend, không có số liệu CPU/RAM, không có kết quả Soak và hai lượt Spike bổ sung.

## Cách rà soát

- Tính lại mọi bảng và mọi con số trong bản phân tích từ `.jtl` thô bằng `kiem_load_spike.py` và `kiem_stress.py` (kết quả trong hai file `.out.txt`). Mốc `t = 0` là mẫu đầu tiên của file, cùng công thức percentile mà AI ghi.
- Đối chiếu từng nhận định về backend và từng đề xuất tối ưu với mã nguồn thật: `eshop-sut-main/backend/server.js` và `database.js`, commit `85af3ba`.
- Đo tốc độ ghi SQLite trên chính ổ đĩa này bằng `do_sqlite.js`: 3000 lệnh `INSERT` vào bảng `orders`, mỗi lệnh một transaction, cùng thư viện `sqlite3` của backend.
- Kiểm tra cấu hình nhân Linux liên quan: `net.ipv4.tcp_syn_linear_timeouts = 4`, `net.core.somaxconn = 4096`.

## Kết quả 1: số liệu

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

AI tự phát hiện và tránh được các bẫy mà các phiên trước từng mắc hoặc phải được nhắc:

- Percentile của HTML report chỉ tính trên 20.000 mẫu cuối.
- Tỉ lệ lỗi 0,005% không phản ánh mức hỏng của bậc 3000.
- Hệ thống sụp trước khi bậc 3000 bắt đầu, lúc vẫn còn 2602 thread.
- Ở bậc 2600 thời gian `Connect` vẫn dưới 2 ms, nên login chậm ở bậc này không phải do gửi lại SYN. Phiên executor trước đây từng kết luận ngược lại.

AI cũng tìm ra một điều mà cả hai phiên trước bỏ sót: đợt nhiễu lặp lại khoảng 50 giây một lần trong bài Load. Đối chiếu với `23120031_Load_20261201.monitor.csv` (AI không có file này): trong 11 khoảng nhiễu `iowait` là 3,3–5,7% (trung bình 4,55%) so với 2,4–3,0% (trung bình 2,62%) ở 18 khoảng còn lại; số lệnh ghi của tiến trình Node là 2411–2742 mỗi giây (trung bình 2559) so với 2642–2801 (trung bình 2729). `iowait` tách hẳn hai nhóm, còn số lệnh ghi thì chồng lên nhau. Hai số này nghiêng về phía ổ đĩa, nhưng chưa đủ để kết luận. Cách tính nằm trong `kiem_nhieu_load.py`.

## Kết quả 2: nhận định sai hoặc quá tự tin

| # | AI viết | Thực tế | Mức độ | Vì sao AI sai |
|---|---|---|---|---|
| S1 | Mục 3.2: "Tải trung bình ở 3000 VU chỉ cần khoảng 300 checkout/giây, thấp hơn mức 600–720 mà server làm được. Hệ thống sụp vì tải đến theo cục chứ không phải vì thiếu năng lực trung bình." | Login cũng ghi vào SQLite: mỗi lượt đăng nhập đúng chạy một lệnh `UPDATE users` (`server.js` dòng 46–49). Mỗi vòng workflow có 2 lệnh ghi, không phải 1. Nhu cầu ghi là khoảng 440/giây ở 2200 VU, khoảng 512/giây ở 2600 VU, 600/giây ở 3000 VU. Backend không đặt `PRAGMA` nào, nên mỗi lệnh ghi là một transaction có fsync. Đo riêng trên ổ đĩa này, mười lần đo: 438–497 lệnh ghi mỗi giây. Nhu cầu ở 2200 VU (chạy sạch) chạm mép dưới của khoảng đo đó, còn nhu cầu ở 2600 VU (sụp sau 80 giây) vượt mép trên. Phần chắc chắn: phép tính của AI thiếu một nửa số lệnh ghi, nên câu "không phải vì thiếu năng lực trung bình" không có cơ sở. Phần còn là giả thuyết: hệ thống sụp vì chạm trần ghi. Giả thuyết này khớp với điểm gãy nhưng chưa được chứng minh trên backend thật (xem mục giới hạn); ở bậc 2600 backend vẫn trả khoảng 509 login và checkout mỗi giây trong 80 giây của cửa sổ `[512, 592)` với p95 checkout còn thấp, điều mà giả thuyết chưa giải thích trọn. | Tiền đề sai (chắc chắn); nguyên nhân thay thế là giả thuyết | Không có mã nguồn, và đặc tính của endpoint: lệnh ghi trong login không lộ ra ở thời gian phản hồi, vì server trả kết quả trước khi `UPDATE` xong |
| S2 | Mục 3.2 bước 3: "Server hoàn thành tối đa 600–720 checkout mỗi giây" được dùng làm năng lực của server | 720 là số checkout được trả về trong một giây ngay sau một đợt khựng, tức là hàng đợi xả ra cùng lúc. Nó không phải tốc độ duy trì được. Phép đo riêng cho thấy tốc độ ghi duy trì là dưới 500/giây | Diễn giải sai | Lấy giá trị đỉnh của một chuỗi dao động làm năng lực |
| S3 | Mục 3.3: login hỏng trước "vì là request duy nhất đi qua kết nối mới: khi server bận, kết nối mới phải chờ được accept, còn request trên kết nối keep-alive thì không" | Chưa có bằng chứng. Request trên kết nối keep-alive cũng phải chờ cùng một event loop đọc. Mã nguồn cho một cách giải thích khác: login là bước duy nhất chạy 2 lệnh SQL, gồm một `SELECT` theo cột `email` không có index và một `UPDATE`. Chưa cách nào được kiểm chứng | Quá tự tin | Viết giả thuyết thành khẳng định; không có mã nguồn |
| S4 | Mục 0 và 3.3: "checkout là nơi hàng đợi hình thành khi quá tải" | Ở bậc 2600, nơi quá tải bắt đầu, p95 checkout vẫn là 43 ms trong khi login là 511 ms. Số liệu của chính AI cho thấy hàng đợi lộ ra ở login trước. Checkout chỉ chậm từ lúc đã sụp | Mâu thuẫn nội bộ | Gộp hai giai đoạn (trước và sau khi sụp) vào một kết luận |
| S5 | Mục 0: hồi phục "ngay trong giây đầu"; bảng mục 4: "dưới 2 giây" | Hai chỗ không thống nhất. Tính lại: p95 là 25 ms ở t = 128, 9 ms ở t = 129, 7 ms ở t = 130 | Nhỏ | Sơ suất khi tóm tắt |
| S6 | Số lần `Connect` trên 900 ms trước t = 598: 440 | 441 | Không đáng kể | Khác cách lấy biên |

## Kết quả 3: phần AI thiếu

| # | Thiếu gì | Thông tin đúng | Vì sao thiếu |
|---|---|---|---|
| T1 | Không biết hệ thống có tự thoát khỏi trạng thái sụp không (AI tự nêu ở mục 3.4) | Lượt Spike bổ sung với đỉnh 2600 VU: p95 login lên 3808 ms ở đỉnh, hết quá tải trong 5 giây sau khi tải giảm, 0 lỗi. Sau đó vẫn chưa trùng hẳn mức nền trước đột biến (p95 login 12 so với 7 ms, checkout 29 so với 13 ms, theo báo cáo 14) | Không được cấp file của lượt chạy bổ sung |
| T2 | Không biết 2200 VU có giữ được lâu hơn 90 giây không (AI tự nêu ở mục 3.5) | Soak 2000 VU trong 15 phút: 958.000 mẫu, 0 lỗi, 996 request/giây | Như trên |
| T3 | Không nói gì về bộ nhớ | RSS của Node tăng khoảng 8 MB mỗi phút trong Soak 2000 VU. Giỏ hàng nằm trong biến `userCarts` của tiến trình và không bao giờ được xóa sau checkout (`server.js` dòng 14 và 290–309) | Không có số liệu tài nguyên, không có mã nguồn |
| T4 | Không nhận ra vấn đề bảo mật đằng sau nhận xét "không có băm mật khẩu nặng" | Mật khẩu lưu và so sánh dạng văn bản thường (BUG-70) | Không có mã nguồn; prompt chỉ hỏi về hiệu năng |
| T5 | SLA không có tiêu chí cho chạy dài | Ở Soak 2000 VU, p95 login theo từng phút dao động 32–102 ms, tức chạm ngưỡng 100 ms mà AI đề xuất. Phạm vi 1800 VU mà AI chọn là hợp lý | Chỉ có ba lượt chạy ngắn |

## Kết quả 4: phân loại đề xuất tối ưu theo mã nguồn thật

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
| 5b. Thay `LIKE '%từ khóa%'` bằng FTS5 | Đoán đúng câu truy vấn, nhưng không cần thiết | `server.js` dòng 144 đúng là `LIKE '%…%'`. Bảng sản phẩm nhỏ và trung vị search là 1–2 ms. Vấn đề thật của dòng này là ghép chuỗi gây SQL injection (BUG-71), AI không thấy được |
| 6. Tìm nguồn nhiễu chu kỳ 50 giây | Hợp lý | Ý "checkpoint WAL" không áp dụng vì backend chưa bật WAL |
| Ghi nhận phụ: `total_amount` do client gửi; `/api/products/{id}` trả 200 `{}`; `price` kiểu chuỗi với id chẵn | Đúng cả ba | `server.js` dòng 299 và 159–165. Điều đầu là issue #5 đã có |

Tổng kết: 14 đề xuất con, 9 khả thi (1 đúng chỗ và lợi ích lớn, 8 lợi ích nhỏ hoặc có điều kiện), 2 không áp dụng được vì giả định sai về code, 1 không có tác dụng trong bài test, 1 không cần thiết, 1 ngoài phạm vi.

## Mốc thời gian và cửa sổ

Bản rà soát dùng cùng mốc với AI: `t = 0` là mẫu đầu tiên trong `.jtl`. Các báo cáo 08–17 dùng mốc `Running the test!`, sớm hơn khoảng 2 giây, và chia cửa sổ thô hơn. Vì vậy một số con số khác nhau dù cùng tính từ một file; cả hai đều đúng với cửa sổ của mình. Ví dụ: p95 login ở bậc 2600 là 511 ms trong `[512, 592)` (dừng trước lúc sụp) và 1033 ms trong cửa sổ 510–600 của báo cáo 09 (gồm cả đoạn sụp).

## Giới hạn của chính bản rà soát này

- Phép đo 438–497 lệnh ghi/giây làm trên một file SQLite riêng, lúc máy rảnh, không phải trên backend đang chịu tải. Nó cho thấy giả thuyết "trần ghi của SQLite" khớp với điểm gãy, chưa phải chứng minh trên hệ thống thật. Cách chứng minh: bật WAL trên một bản sao backend rồi chạy lại bài Stress.
- Nguyên nhân login hỏng trước checkout (S3) vẫn chưa xác định.
- Nguồn gốc đợt nhiễu 50 giây chưa xác định.
