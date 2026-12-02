# Phân tích kết quả kiểm thử hiệu năng (Load, Stress, Spike)

Backend: Node.js + Express + SQLite, chạy trên laptop, JMeter 5.6.3 cùng máy.
Workflow: đăng nhập → tìm sản phẩm → xem chi tiết → thêm giỏ → thanh toán, think-time 1–3 giây trước mỗi request.

## 0. Tóm tắt

- **Vùng ổn định:** tới 2200 người dùng ảo (VU), khoảng 1097 request/giây, không lỗi, p95 mọi endpoint dưới 45 ms.
- **Điểm gãy:** nằm giữa 2200 và 2600 VU. Ở 2600 VU hệ thống còn trả đủ request nhưng login xấu dần (p95 511 ms) và tự sụp sau khoảng 80 giây giữ tải, trước khi bậc 3000 bắt đầu. Ở 3000 VU, trung vị login là 1347 ms và checkout là 1493 ms.
- **Nút cổ chai:** checkout là endpoint đắt nhất ở mọi mức tải và là nơi hàng đợi hình thành khi quá tải. Login là nơi người dùng thấy hỏng đầu tiên, vì mỗi vòng mở một kết nối TCP mới và kết nối mới bị xếp sau khi server bận.
- **Tỉ lệ lỗi không phản ánh mức độ hỏng:** cả bài Stress chỉ có 30 lỗi (0,005%), vì request chậm 3–5 giây vẫn trả 200. Phải đánh giá bằng thời gian phản hồi.
- **Spike 200 → 1800 VU trong 10 giây:** không lỗi, có một lần khựng 2 giây (max 903 ms), hồi phục về mức nền ngay trong giây đầu sau khi đột biến kết thúc.
- **Cảnh báo về `statistics.json`:** các cột median, p90, p95, p99 chỉ tính trên 20.000 mẫu cuối của mỗi nhãn, không phải cả lượt chạy. Ở bài Stress nó ghi trung vị login 1343 ms trong khi trung vị thật của cả lượt là 6 ms. Mọi percentile trong báo cáo này được tính lại từ `.jtl`.

## 1. Nguồn số liệu và cách tính

| Ký hiệu | File |
|---|---|
| JTL-Load, JTL-Stress, JTL-Spike | `23120031_{Load,Stress,Spike}_20261201.jtl` |
| JSON-Load, JSON-Stress, JSON-Spike | `23120031_{Load,Stress,Spike}_20261201.statistics.json` |
| JMX | `23120031_*.jmx`, `fragment_workflow.jmx`, `fragment_lockout.jmx` |

Cách tính, áp dụng cho mọi bảng trừ khi ghi khác:

- **Thời gian phản hồi** là cột `elapsed` (ms) của JTL. Với login, `elapsed` gồm cả thời gian mở kết nối TCP (cột `Connect`).
- **Trung bình** là trung bình cộng của `elapsed`. **Percentile** tính trên dãy `elapsed` đã sắp xếp, vị trí `p × (n + 1) / 100`, nội suy tuyến tính giữa hai phần tử kề. Đây là công thức JMeter dùng cho HTML report.
- **Throughput** = số mẫu ÷ (`max(timeStamp + elapsed)` − `min(timeStamp)`), tính riêng cho từng nhãn. Cách này cho ra đúng giá trị `throughput` trong JSON.
- **Tỉ lệ lỗi** = số dòng có `success = false` ÷ số mẫu.
- **Trục thời gian `t`** = (`timeStamp` − `timeStamp` nhỏ nhất của file) ÷ 1000, đơn vị giây. Mẫu đầu tiên xuất hiện sau think-time đầu, nên `t` chậm hơn đồng hồ của test plan khoảng 1 giây.
- **Cửa sổ ổn định** của một bậc tải bỏ phần ramp-up và 2 giây cuối. Mỗi bảng ghi rõ cửa sổ `[a, b)` đã dùng; throughput trong cửa sổ = số mẫu có `t` trong cửa sổ ÷ (b − a).
- **Số VU** lấy từ cột `allThreads`, đối chiếu với cấu hình Thread Group trong JMX.

Đối chiếu JTL với JSON: số mẫu, số lỗi, trung bình, min, max và throughput khớp nhau ở cả ba bài. Riêng percentile thì không. Khi tính percentile chỉ trên 20.000 dòng cuối của mỗi nhãn trong JTL, kết quả trùng với JSON tới từng chữ số thập phân (ví dụ login của Stress: 1343 / 4468 / 4922 / 5530,97). Đó là cửa sổ trượt mặc định của report generator (`jmeter.reportgenerator.statistic_window = 20000`). Hệ quả:

| Chỉ số | JSON ghi | Tính trên cả JTL |
|---|---|---|
| Stress, login, trung vị | 1343 ms | 6 ms |
| Stress, checkout, trung vị | 1635 ms | 8 ms |
| Stress, search, p99 | 1792,9 ms | 93 ms |
| Load, Total, p90 / p95 / p99 | 6 / 8 / 13 ms | 11 / 20 / 36 ms |
| Spike, Total, p90 / p95 / p99 | 10 / 14 / 28 ms | 17 / 28 / 88,8 ms |

Ở Spike, 20.000 mẫu cuối rơi trọn vào pha hồi phục, nên dòng Total của JSON không chứa đợt đột biến. Từng nhãn của Spike có dưới 20.000 mẫu nên percentile theo nhãn trong JSON-Spike vẫn đúng.

Cấu hình tải lấy từ JMX:

| Bài | Cấu hình |
|---|---|
| Load | 1000 VU, ramp-up 120 giây, tổng 420 giây |
| Stress | Bậc thang 1000 → 1400 → 1800 → 2200 → 2600 → 3000 VU, mỗi bậc 120 giây (ramp 30 giây, giữ 90 giây), tổng 720 giây |
| Spike | Nền 200 VU suốt 250 giây; thêm 1600 VU từ giây 60 trong 10 giây, giữ tới giây 130 |

Cả ba bài có thêm 2 thread đăng nhập sai mật khẩu (nhãn `01x`). Kết nối: `same_user_on_next_iteration = false`, nên mỗi vòng lặp mở kết nối TCP mới ở bước login và dùng lại (keep-alive) cho 4 request sau. Trong JTL chỉ login có `Connect > 0`. Timeout kết nối 5 giây, timeout phản hồi 30 giây. Với think-time trung bình 2 giây, throughput lý tưởng ≈ số VU ÷ 2 request/giây.

## 2. Kết quả từng bài

### 2.1. Load test (1000 VU)

Cả lượt chạy, nguồn JTL-Load, 179.979 mẫu, 419,2 giây:

| Endpoint | Mẫu | Lỗi | TB (ms) | Trung vị | p90 | p95 | p99 | Max | Throughput (/s) |
|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 36.303 | 0 | 5,25 | 3 | 13 | 23 | 38 | 71 | 86,64 |
| 01x login sai mật khẩu | 428 | 0 | 4,92 | 2,5 | 11 | 19,6 | 40 | 52 | 1,03 |
| 02 GET /api/products?search= | 36.109 | 0 | 4,28 | 2 | 11 | 20 | 36 | 67 | 86,41 |
| 03 GET /api/products/{id} | 35.909 | 0 | 4,39 | 2 | 11 | 21 | 36 | 65 | 86,43 |
| 04 POST /api/cart | 35.710 | 0 | 1,42 | 1 | 2 | 4 | 12 | 36 | 86,17 |
| 05 POST /api/checkout | 35.520 | 0 | 7,87 | 5 | 17 | 28 | 38 | 70 | 86,22 |
| Tổng | 179.979 | 0 | 4,64 | 2 | 11 | 20 | 36 | 71 | 429,38 |

- Tỉ lệ lỗi 0%. Mã trả về: 200 cho toàn bộ luồng chính; `01x` nhận 69 lần 401 và 359 lần 403, đều là kết quả mong đợi theo assertion trong `fragment_lockout.jmx`.
- Throughput 429,38/giây là trung bình cả lượt, gồm 120 giây ramp-up. Trong cửa sổ giữ tải `[122, 418)` có 147.949 mẫu, tức 499,8 request/giây, mỗi endpoint 99,7–99,8/giây. Con số này bằng mức lý tưởng 1000 ÷ 2 = 500, nghĩa là server không làm chậm vòng lặp của người dùng.
- Percentile trong cửa sổ giữ tải gần như trùng bảng trên (tổng: trung vị 2, p95 20, p99 36 ms).
- Thứ tự chi phí: checkout đắt nhất (trung vị 5 ms), login 3 ms, hai endpoint đọc 2 ms, cart 1 ms.

Nhiễu có chu kỳ: chia cửa sổ `[120, 410)` thành 29 khoảng 10 giây, có 11 khoảng p95 tổng lên 20–36 ms (bắt đầu ở t = 150, 160, 190, 200, 210, 250, 260, 300, 310, 350, 360), 18 khoảng còn lại p95 chỉ 8–11 ms. Gộp lại: nhóm yên tĩnh có trung vị 2, p95 8, p99 13 ms (90.194 mẫu); nhóm nhiễu có trung vị 3, p95 31, p99 42 ms (54.746 mẫu). Đợt nhiễu lặp lại khoảng 50 giây một lần, kéo dài khoảng 20 giây, ảnh hưởng mọi endpoint như nhau. Mức nhiễu tương tự cũng xuất hiện ở 200 VU trong bài Spike (các khoảng 10 giây bắt đầu ở t = 40, 140 và 160 có p95 28–29 ms, các khoảng khác 7–12 ms), nên nó không do tải gây ra. Dữ liệu không cho biết nguồn gốc (tiến trình nền trên laptop, GC, checkpoint của SQLite đều có thể). p95 = 20 ms của cả lượt chủ yếu do các đợt này tạo ra.

### 2.2. Stress test (1000 → 3000 VU)

Cả lượt chạy, nguồn JTL-Stress, 650.055 mẫu, 721,7 giây:

| Endpoint | Mẫu | Lỗi | TB (ms) | Trung vị | p90 | p95 | p99 | Max | Throughput (/s) |
|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 131.149 | 30 (0,023%) | 427,14 | 6 | 1602 | 3469,5 | 4895 | 6094 | 181,73 |
| 01x login sai mật khẩu | 666 | 0 | 167,84 | 4 | 73,2 | 373 | 5096 | 5804 | 0,93 |
| 02 GET /api/products?search= | 129.621 | 0 | 14,78 | 3 | 21 | 31 | 93 | 3117 | 180,24 |
| 03 GET /api/products/{id} | 129.583 | 0 | 23,14 | 3 | 23 | 35 | 612 | 3179 | 180,57 |
| 04 POST /api/cart | 129.541 | 0 | 24,74 | 1 | 18 | 139 | 550,6 | 1507 | 180,93 |
| 05 POST /api/checkout | 129.495 | 0 | 264,93 | 8 | 1277 | 2140 | 2714 | 3160 | 181,22 |
| Tổng | 650.055 | 30 (0,005%) | 151,61 | 4 | 79 | 1031 | 3494 | 6094 | 900,76 |

Bảng này trộn sáu mức tải rất khác nhau nên chỉ dùng để đối chiếu với JSON. Bảng có ý nghĩa là bảng theo bậc dưới đây. Mỗi ô ghi trung vị / p95 / p99 (ms) trong cửa sổ ổn định của bậc.

| Bậc (VU) | Cửa sổ t (s) | Throughput thực / lý tưởng (/s) | Login | Search | Chi tiết | Cart | Checkout | Lỗi |
|---|---|---|---|---|---|---|---|---|
| 1000 | [32, 118) | 500,4 / 500 | 2 / 20 / 36 | 1 / 17 / 31 | 1 / 18 / 33 | 1 / 3 / 10 | 4 / 26 / 36 | 0 |
| 1400 | [152, 238) | 700,6 / 700 | 2 / 23 / 41,8 | 1 / 19 / 37 | 1 / 22 / 38 | 1 / 5 / 12 | 4 / 25 / 38 | 0 |
| 1800 | [272, 358) | 900,1 / 900 | 3 / 18 / 102 | 2 / 13 / 34 | 2 / 14 / 37 | 1 / 6 / 15 | 4 / 15 / 38 | 0 |
| 2200 | [392, 478) | 1096,8 / 1100 | 5 / 42,7 / 94 | 4 / 21 / 34 | 4 / 22 / 36 | 1 / 9 / 15 | 6 / 23 / 35 | 0 |
| 2600 | [512, 592) | 1279,5 / 1300 | 32 / 511 / 732 | 11 / 39 / 60 | 11 / 41,1 / 64 | 4 / 17 / 26 | 14 / 43 / 63 | 0 |
| 3000 | [632, 718) | 1125,0 / 1500 | 1347 / 4942 / 5538 | 1 / 54 / 1876 | 1 / 122,2 / 2273,5 | 8 / 599 / 990 | 1493 / 2761 / 3016 | 28 |

Cửa sổ bậc 2600 dừng ở t = 592 vì từ t ≈ 593 hệ thống đã bắt đầu sụp (xem mục 3.2).

Lỗi: cả 30 lỗi đều ở login, đều là `ConnectTimeoutException` với `elapsed` = `Connect` = 5005–5006 ms, tức hết timeout kết nối 5 giây. Chúng rơi vào ba thời điểm: t = 609,8 (2 lỗi), t = 649,3–649,5 (20 lỗi), t = 703,5 (8 lỗi), đều sau khi vượt 2600 VU. Không có mã 4xx hay 5xx nào từ server ở luồng chính.

Throughput cao nhất trong một khoảng 10 giây là 1330,7 request/giây (t = 640–650), nhưng đó là một đợt dồn cục chứ không phải mức duy trì được. Mức duy trì cao nhất đo được là 1279,5/giây ở 2600 VU, và mức duy trì cao nhất mà thời gian phản hồi còn tốt là 1096,8/giây ở 2200 VU.

### 2.3. Spike test (200 → 1800 → 200 VU)

Cả lượt chạy, nguồn JTL-Spike, 75.919 mẫu, 249,1 giây:

| Endpoint | Mẫu | Lỗi | TB (ms) | Trung vị | p90 | p95 | p99 | Max | Throughput (/s) |
|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 15.837 | 0 | 14,39 | 3 | 22 | 36 | 371,9 | 903 | 63,71 |
| 01x login sai mật khẩu | 243 | 0 | 8,52 | 3 | 10 | 21,8 | 209,7 | 592 | 0,98 |
| 02 GET /api/products?search= | 15.504 | 0 | 7,59 | 2 | 16 | 26 | 65 | 463 | 62,67 |
| 03 GET /api/products/{id} | 15.134 | 0 | 8,32 | 2 | 18 | 28 | 82 | 477 | 61,64 |
| 04 POST /api/cart | 14.784 | 0 | 3,25 | 1 | 5 | 9 | 34,1 | 297 | 60,70 |
| 05 POST /api/checkout | 14.417 | 0 | 11,92 | 6 | 23 | 31 | 84,8 | 474 | 59,63 |
| Tổng | 75.919 | 0 | 9,13 | 3 | 17 | 28 | 88,8 | 903 | 304,77 |

Theo pha, mỗi ô ghi trung vị / p95 / p99 (ms):

| Pha | Cửa sổ t (s) | Throughput (/s) | Login | Search | Chi tiết | Cart | Checkout | Tổng |
|---|---|---|---|---|---|---|---|---|
| Nền trước đột biến, 200 VU | [22, 58) | 100,2 | 3 / 9 / 26 | 2 / 10 / 22 | 2 / 9 / 22,8 | 2 / 3 / 4,9 | 7 / 29 / 33,8 | 2 / 13 / 30 |
| Ramp đột biến | [58, 72) | 533,4 | 2 / 11 / 24 | 1 / 9 / 18 | 1 / 10 / 21 | 1 / 5 / 8,3 | 5 / 15 / 20,8 | 2 / 10 / 20 |
| Giữ đỉnh, 1800 VU | [72, 128) | 896,4 | 5 / 44 / 563,2 | 3 / 32 / 175 | 4 / 35 / 184 | 1 / 11 / 62,7 | 6 / 35 / 190,6 | 4 / 34 / 188,1 |
| Hồi phục, 200 VU | [140, 248) | 101,0 | 3 / 9 / 25,5 | 2 / 8 / 23 | 2 / 9 / 22,3 | 2 / 2 / 3 | 7 / 28 / 34 | 2 / 13 / 29 |

- Tỉ lệ lỗi 0% ở mọi pha. `01x` nhận 60 lần 401 và 183 lần 403.
- Throughput ở đỉnh là 896,4/giây, bằng mức lý tưởng 1800 ÷ 2 = 900.
- Người dùng nền (thread group `Nền`) trong lúc có đột biến, cửa sổ `[58, 130)`: trung vị 3, p95 29, p99 110,9, max 878 ms, so với 2 / 13 / 30 / 62 ms trước đó.

## 3. Nhận xét

### 3.1. Hệ thống chịu tải tới đâu

Từ 1000 tới 2200 VU, throughput thực bám sát mức lý tưởng (lệch dưới 0,3%), không có lỗi, trung vị mọi endpoint từ 1 tới 6 ms và p95 dưới 45 ms. p99 của login lên khoảng 100 ms từ bậc 1800, các endpoint khác giữ p99 dưới 40 ms. Bài Load ở 1000 VU chạy 300 giây không có dấu hiệu xấu dần theo thời gian: khoảng 10 giây đầu và cuối của pha giữ tải cho cùng p95 (8–11 ms ngoài các đợt nhiễu). Bài Spike xác nhận mức 1800 VU chịu được cả khi tải tới đột ngột.

Như vậy mức an toàn là 1800 VU (900 request/giây, 180/giây mỗi endpoint), mức 2200 VU (1097 request/giây) vẫn sạch nhưng đã sát mép: trung vị các endpoint tăng gấp 2–4 lần so với bậc 1000, là dấu hiệu hàng đợi bắt đầu hình thành.

### 3.2. Điểm gãy

Điểm gãy nằm giữa 2200 và 2600 VU, tức giữa khoảng 1100 và 1300 request/giây.

Ở 2600 VU, nhìn bề ngoài hệ thống vẫn chạy: throughput 1279,5/giây (thiếu 1,6% so với lý tưởng), không lỗi, bốn endpoint sau login có p95 dưới 45 ms. Nhưng login đã hỏng: p95 từ 42,7 ms lên 511 ms, và 5,11% lượt login mất hơn 500 ms. Tình trạng xấu dần trong lúc giữ tải: tỉ lệ login trên 500 ms là 2,91% trong 40 giây đầu `[512, 552)` và 7,31% trong 40 giây sau `[552, 592)`. Ở độ phân giải 1 giây thấy các đợt chậm của login lặp lại khoảng 11 giây một lần (t = 571–573, 581–585, 592–595), mỗi đợt trung vị login lên 370–680 ms.

Tại t ≈ 593–594 hệ thống tự sụp: trung vị login của các request bắt đầu ở t = 594 là 1549 ms, ở t = 595 là 3086 ms, và từ t = 596,05 xuất hiện các lần mở kết nối mất trên 900 ms (440 lần trước t = 598). Lúc đó `allThreads` vẫn là 2602. Mẫu đầu tiên của nhóm `Bậc 6` chỉ xuất hiện ở t = 602,06, nên bậc 3000 chưa bắt đầu khi hệ thống sụp. Nói cách khác, 2600 VU là mức không duy trì được, chỉ là mất khoảng 80 giây mới lộ ra.

Ở 3000 VU hệ thống không còn dùng được, dù tỉ lệ lỗi trong cửa sổ chỉ là 28 trên 19.041 lượt login:

- 58,9% lượt login và 62,4% lượt checkout mất hơn 1 giây; 46,6% và 37,1% mất hơn 2 giây.
- Throughput tụt xuống 1125/giây, thấp hơn bậc 2600, tức thêm người dùng làm giảm lượng việc hoàn thành.

Cơ chế sụp, nhìn từ chuỗi 1 giây trong khoảng t = 636–700 của JTL-Stress: toàn bộ người dùng ảo bị đồng bộ thành một làn sóng chu kỳ khoảng 13,5 giây (các đợt nghẽn bắt đầu ở t = 646, 660, 673, 687).

1. Khi server khựng, các request đang chờ được trả về gần như cùng lúc, nên các thread bước sang bước kế tiếp cùng nhau.
2. Cả đám cùng tìm kiếm (hơn 1000 request/giây, vẫn 1 ms), cùng xem chi tiết, cùng thêm giỏ, rồi cùng thanh toán: 450–800 lượt checkout bắt đầu mỗi giây trong 4 giây liền.
3. Server hoàn thành tối đa 600–720 checkout mỗi giây (đếm theo thời điểm kết thúc, cao nhất 720). Trong lúc xử lý đống checkout đó, mọi endpoint đều chậm theo: search và chi tiết lên 1–2,5 giây, cart lên 0,4–1 giây.
4. Login gần như đứng hẳn: 30 trong 86 giây của cửa sổ `[632, 718)` có không quá 5 lượt login hoàn thành. Kết nối mới không được nhận, và thời gian `Connect` dồn thành các cụm đúng 1, 2, 3, 4 giây (3546, 3202, 2885 và 1150 lượt, tính từ t ≥ 596), rồi hết timeout ở 5 giây thành 30 lỗi. Các cụm tròn giây là dấu hiệu gói SYN bị bỏ và gửi lại, tức hàng đợi chờ accept của server đã đầy.
5. Khi đống checkout xử lý xong, 1100–2000 lượt login hoàn thành trong một giây, và làn sóng lặp lại.

Độ lệch chuẩn của số lượt login bắt đầu mỗi giây đo mức đồng bộ này: ở các bậc 1000–2200 nó xấp xỉ mức ngẫu nhiên (hệ số biến thiên 0,06–0,10), ở bậc 2600 là 0,11, ở bậc 3000 là 0,75 (từ 14 tới 518 lượt mỗi giây).

Tải trung bình ở 3000 VU chỉ cần khoảng 300 checkout/giây, thấp hơn mức 600–720 mà server làm được khi dồn sức. Hệ thống sụp vì tải đến theo cục chứ không phải vì thiếu năng lực trung bình, và một khi đã đồng bộ thì think-time 1–3 giây không đủ để các thread tản ra lại.

### 3.3. Nút cổ chai

**Checkout là nút cổ chai về chi phí xử lý.** Ở mọi mức tải ổn định nó có trung vị cao nhất trong năm endpoint (4–7 ms; ở 1000 VU là 4–5 ms so với 1–3 ms của các endpoint khác) và min là 2 ms trong khi các endpoint khác có min 0 ms (JSON, cột `minResTime`). Khi quá tải, hàng đợi hình thành ở checkout, và trong lúc server xử lý checkout thì các endpoint khác bị chậm theo. Việc các endpoint chỉ đọc cũng chậm theo checkout phù hợp với giả thuyết rằng thao tác ghi SQLite chiếm luồng xử lý chung (event loop của Node hoặc một hàng đợi ghi tuần tự). Tôi không có mã nguồn backend nên đây là suy luận từ triệu chứng, cần kiểm tra lại trong code.

**Login là nơi hỏng đầu tiên từ góc nhìn người dùng.** Ở bậc 2600, p95 của login là 511 ms trong khi checkout vẫn 43 ms. Tuy vậy login không đắt (trung vị 2–3 ms khi tải thấp, tức không có băm mật khẩu nặng trên đường đi). Nó hỏng trước vì là request duy nhất đi qua kết nối mới: khi server bận, kết nối mới phải chờ được accept, còn request trên kết nối keep-alive đã mở thì không. Ở bậc 2600, `Connect` vẫn dưới 2 ms, toàn bộ độ trễ nằm ở phần sau khi kết nối xong, tức server đã nhận kết nối ở tầng TCP nhưng chưa kịp đọc request.

**Search, chi tiết và cart không phải nút cổ chai.** Ngay ở bậc 3000, hơn 93% request search và chi tiết vẫn dưới 50 ms; chúng chỉ chậm trong các giây server bị checkout chiếm.

### 3.4. Hồi phục sau đột biến

Có, và gần như tức thì. Nguồn: JTL-Spike.

- Ramp 1600 VU trong 10 giây không gây suy giảm: trong `[58, 72)` p95 tổng là 10 ms, max 48 ms.
- Trong 56 giây giữ đỉnh có đúng một lần khựng ở t = 107–108: p95 của các request bắt đầu trong hai giây đó là 745 ms và 507 ms, max 903 ms. Cả lượt chạy có 711 mẫu trên 100 ms (0,94%), trong đó 691 mẫu nằm ở t = 105–110. Sau lần khựng, p95 về lại 10–20 ms ngay ở t = 109.
- Nhóm đột biến dừng trong khoảng t = 127–130. Ở t = 130, p95 tổng đã là 7 ms. Pha hồi phục `[140, 248)` cho trung vị 2, p95 13, p99 29 ms, trùng với pha nền trước đột biến (2 / 13 / 30 ms).
- Không có lỗi, không có kết nối chậm (`Connect` lớn nhất trong pha đỉnh là 4 ms).

Giới hạn của kết luận này: đỉnh 1800 VU nằm trong vùng ổn định, nên bài Spike cho thấy hệ thống hồi phục sau một đợt tải cao mà nó chịu được. Nó chưa cho biết hệ thống có tự thoát khỏi trạng thái sụp kiểu 3000 VU hay không, vì bài Stress kết thúc khi vẫn đang ở 3000 VU.

### 3.5. Giới hạn của dữ liệu

- JMeter và backend cùng máy nên hai bên chia nhau CPU. Con số 2200–2600 VU là điểm gãy của cấu hình thử nghiệm này, không phải của backend chạy riêng. Về phía JMeter, khoảng nghỉ thực tế giữa hai request của cùng một thread luôn nằm trong 999–3023 ms ở mọi bậc (tính từ JTL-Stress: `timeStamp` kế tiếp trừ đi thời điểm kết thúc của mẫu trước), nên bộ sinh tải không bị trễ lịch và hình dạng tải là đúng như thiết kế.
- Mọi thời gian đo qua localhost, không có độ trễ mạng.
- Không có số liệu CPU, bộ nhớ hay độ trễ event loop của backend, nên các nguyên nhân bên trong server ở mục 3.3 và mục 5 là giả thuyết.
- Mỗi bậc Stress chỉ giữ 90 giây. Bậc 2600 cần khoảng 80 giây mới sụp, nên bậc 2200 "sạch trong 90 giây" chưa chắc sạch trong 10 phút.

## 4. Đề xuất ngưỡng hiệu năng (SLA)

Phạm vi áp dụng: tải tới 1800 VU đồng thời, tương đương 900 request/giây (180/giây mỗi endpoint), đo tại server như trong các bài test này. Chọn 1800 VU vì đó là mức cao nhất chạy sạch ở cả Stress lẫn Spike, và còn khoảng đệm: 2200 VU, cao hơn 22%, vẫn đạt các ngưỡng dưới đây.

Cách đặt ngưỡng: lấy giá trị xấu nhất đo được trong vùng ổn định (các bậc 1000–2200 của Stress, cả bài Load, pha đỉnh của Spike), nhân khoảng 2 lần rồi làm tròn. Hệ số 2 để các đợt nhiễu chu kỳ ở mục 2.1 không gây báo động giả, trong khi bậc 2600 vẫn bị bắt ngay.

| Endpoint | p95 | p99 | Tỉ lệ lỗi | Giá trị xấu nhất đo được trong vùng ổn định (p95 / p99) |
|---|---|---|---|---|
| POST /api/login | ≤ 100 ms | ≤ 250 ms | < 0,1% | 44 / 102 ms (Spike đỉnh; Stress bậc 1800) |
| GET /api/products?search= | ≤ 60 ms | ≤ 100 ms | < 0,1% | 32 / 37 ms (Spike đỉnh; Stress bậc 1400) |
| GET /api/products/{id} | ≤ 60 ms | ≤ 100 ms | < 0,1% | 35 / 38 ms (Spike đỉnh; Stress bậc 1400) |
| POST /api/cart | ≤ 25 ms | ≤ 50 ms | < 0,1% | 11 / 15 ms (Spike đỉnh; Stress bậc 1800) |
| POST /api/checkout | ≤ 75 ms | ≤ 150 ms | 0% | 35 / 38 ms (Spike đỉnh; Stress bậc 1400) |

Lý do cho từng dòng:

- **Login** có ngưỡng rộng nhất vì nó gồm cả thời gian mở kết nối và là endpoint có đuôi dài nhất ngay trong vùng ổn định (p99 = 102 ms ở bậc 1800). Nó cũng là chỉ báo sớm: bậc 2600 cho p95 = 511 ms, vượt ngưỡng 5 lần trong khi các endpoint khác chưa vượt.
- **Search và chi tiết** đo được gần như giống nhau ở mọi bậc nên dùng chung ngưỡng.
- **Cart** nhanh nhất và ổn định nhất, nên ngưỡng chặt để bắt được hồi quy nhỏ.
- **Checkout** được đặt tỉ lệ lỗi 0% vì mỗi lỗi là một đơn hàng mất, và trong vùng ổn định chưa đo được lỗi nào trên hơn 100.000 lượt.
- p99 của pha đỉnh Spike (175–563 ms) không được dùng làm cơ sở cho bảng trên, vì nó do một lần khựng 2 giây tạo ra; lần khựng đó được xử lý bằng ngưỡng riêng bên dưới.

Ngưỡng cấp hệ thống:

| Tiêu chí | Ngưỡng | Cơ sở |
|---|---|---|
| Throughput duy trì | ≥ 900 request/giây, lệch không quá 1% so với lý tưởng | Stress bậc 1800: 900,1/giây; Spike đỉnh: 896,4/giây |
| Đột biến 200 → 1800 VU trong 10 giây | 0% lỗi; không quá 1% request trên 100 ms; max ≤ 1 giây | Spike: 0 lỗi, 0,94%, max 903 ms |
| Thời gian hồi phục sau đột biến | p95 về mức nền trong ≤ 10 giây | Spike: về mức nền trong dưới 2 giây |
| Thời gian mở kết nối | p99 ≤ 10 ms; không có lần nào ≥ 1 giây | Vùng ổn định: p99 = 1 ms; lần ≥ 1 giây đầu tiên xuất hiện đúng lúc sụp (t = 596) |

Tiêu chí thời gian mở kết nối đáng đưa vào giám sát vì nó là dấu hiệu rõ nhất của trạng thái sụp và không phụ thuộc endpoint.

Hai lưu ý khi dùng các ngưỡng này:

- Đây là thời gian đo qua localhost. Với người dùng thật phải cộng thêm độ trễ mạng, hoặc đo SLA tại server.
- Không nên dùng tỉ lệ lỗi làm tiêu chí đạt hay không đạt duy nhất. Bậc 3000 VU có tỉ lệ lỗi 0,15% ở login và 0% ở các endpoint khác nhưng hoàn toàn không dùng được.

## 5. Đề xuất tối ưu cho backend, theo thứ tự ưu tiên

Tôi không có mã nguồn backend. Mỗi đề xuất ghi rõ triệu chứng làm căn cứ; phần nguyên nhân bên trong cần xác nhận trong code trước khi làm.

**Ưu tiên 1. Giảm chi phí và tách đường ghi của checkout.**
Căn cứ: checkout đắt nhất ở mọi mức tải (mục 3.3) và là nơi hàng đợi làm nghẽn cả server (mục 3.2, bước 3).
- Bật `PRAGMA journal_mode = WAL` và `synchronous = NORMAL` cho SQLite, để mỗi lần ghi không phải fsync toàn bộ và việc đọc không bị ghi chặn.
- Dùng prepared statement tạo sẵn một lần, và gói các câu lệnh của một đơn hàng trong một transaction.
- Nếu driver SQLite là loại đồng bộ chạy trên event loop, chuyển thao tác ghi sang worker thread hoặc một hàng đợi ghi riêng, để request đọc không phải chờ sau request ghi.
- Mục tiêu đo được: trung vị checkout ở 1000 VU từ 4–5 ms xuống gần mức 1–2 ms của các endpoint đọc, và số checkout hoàn thành tối đa mỗi giây vượt 720.

**Ưu tiên 2. Từ chối sớm khi quá tải thay vì xếp hàng vô hạn.**
Căn cứ: ở 3000 VU, request chờ 3–5 giây rồi vẫn trả 200, người dùng chờ lâu và hàng đợi nuôi làn sóng đồng bộ.
- Giới hạn số checkout và login xử lý đồng thời; khi vượt thì trả 503 kèm `Retry-After` trong vài mili giây.
- Đo độ trễ event loop (`perf_hooks.monitorEventLoopDelay`) và dùng nó làm tín hiệu từ chối.
- Đặt timeout phía server cho mỗi request (ví dụ 2 giây) để không xử lý tiếp request mà client đã bỏ.
- Mục tiêu đo được: ở 3000 VU, p99 của request được phục vụ giữ dưới 500 ms, phần còn lại nhận 503 nhanh, và throughput không tụt dưới mức của bậc 2600.

**Ưu tiên 3. Chạy nhiều tiến trình để dùng hết các nhân CPU.**
Căn cứ: việc mọi endpoint chậm theo cùng lúc trong các giây nghẽn cho thấy có một luồng xử lý chung bị bão hòa.
- Dùng `cluster` của Node hoặc PM2 với số worker bằng số nhân.
- Điều kiện đi kèm: trạng thái đang giữ trong bộ nhớ tiến trình (nếu giỏ hàng và bộ đếm khóa tài khoản đang lưu như vậy) phải chuyển sang nơi dùng chung như SQLite hoặc Redis. SQLite chỉ cho một tiến trình ghi tại một thời điểm, nên phải có WAL và `busy_timeout`; nếu ghi vẫn là giới hạn thì cân nhắc PostgreSQL.
- Xếp sau ưu tiên 1 vì nếu nút cổ chai là khóa ghi của SQLite thì thêm tiến trình không giúp checkout nhanh hơn.

**Ưu tiên 4. Giảm chi phí nhận kết nối mới.**
Căn cứ: login hỏng trước tiên vì đi qua kết nối mới (mục 3.3); khi sụp, SYN bị bỏ (mục 3.2, bước 4).
- Tăng backlog của `server.listen` (mặc định của Node là 511) và `net.core.somaxconn`. Việc này chỉ giảm số lần client phải gửi lại SYN, không tăng năng lực xử lý.
- Giữ `keepAliveTimeout` đủ dài để client thật dùng lại kết nối.
- Đặt reverse proxy (nginx) phía trước để giữ kết nối với client và dùng lại một nhóm kết nối tới Node.

**Ưu tiên 5. Cache cho hai endpoint đọc.**
Căn cứ: search và chi tiết chiếm 40% số request và dùng chung luồng xử lý với checkout; mỗi mili giây tiết kiệm ở đây là năng lực trả lại cho đường ghi. Hai endpoint này đã nhanh (trung vị 1–2 ms) nên lợi ích trực tiếp nhỏ.
- Cache kết quả tìm kiếm và chi tiết sản phẩm trong bộ nhớ với TTL ngắn, xóa khi sản phẩm thay đổi.
- Kiểm tra câu truy vấn tìm kiếm: nếu là `LIKE '%từ khóa%'` thì chuyển sang FTS5 khi số sản phẩm tăng.

**Ưu tiên 6. Tìm nguồn gốc các đợt nhiễu chu kỳ 50 giây.**
Căn cứ: mục 2.1, p95 từ 8 ms lên 31 ms trong khoảng 38% thời gian giữ tải, không phụ thuộc mức tải.
- Ghi log GC (`--trace-gc`), độ trễ event loop và thời điểm checkpoint WAL trong một lượt chạy Load, rồi đối chiếu với các mốc t = 150, 200, 250, 300, 350.
- Nếu nguồn nằm ngoài backend (tiến trình nền của laptop, chính JMeter) thì đây là vấn đề của môi trường đo, không phải của backend.

**Về phương pháp đo, cho lần chạy sau:**
- Chạy JMeter trên máy khác với backend, và ghi CPU, bộ nhớ, độ trễ event loop của backend trong lúc test.
- Thêm một bậc 2400 VU và giữ mỗi bậc ít nhất 5 phút, để xác định điểm gãy chính xác hơn khoảng 2200–2600.
- Sau bậc cao nhất của Stress, thêm một pha hạ tải về 1000 VU để biết hệ thống có tự thoát khỏi trạng thái sụp không.
- Khi tạo HTML report, đặt `jmeter.reportgenerator.statistic_window` lớn hơn số mẫu của nhãn lớn nhất, hoặc tính percentile trực tiếp từ JTL.

**Ghi nhận ngoài phạm vi hiệu năng**, đọc được từ `fragment_workflow.jmx`:
- Request checkout gửi `total_amount` do client tự tính và server chấp nhận. Server nên tự tính tổng tiền từ giỏ hàng.
- Theo chú thích trong test plan: `GET /api/products/{id}` với id không tồn tại trả 200 kèm `{}` thay vì 404, và trường `price` trả kiểu chuỗi với id chẵn, kiểu số với id lẻ.
