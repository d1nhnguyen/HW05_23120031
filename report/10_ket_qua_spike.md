# Kết quả Spike test

- **Plan:** [`test-plans/23120031_Spike_20261201.jmx`](../test-plans/23120031_Spike_20261201.jmx), thiết kế ở [báo cáo plan Spike](07_plan_spike.md).
- **Lượt chạy:** chính thức, một lần duy nhất, 17:37:38–17:41:49 ngày 01/12/2026, do sinh viên tự chạy trên terminal và quay video màn hình.
- **Kết quả ngắn:** 75 919 mẫu, **0 lỗi**. Hệ thống **chịu được đột biến** từ 200 lên 1800 người dùng ảo trong 10 giây: trong 60 giây ở đỉnh nó phục vụ 894,4 request/giây với p95 của login là 43 ms. Khi đột biến rút đi, thời gian đáp ứng về mức trước đột biến trong vòng 5 giây.
- **JMeter khởi động được 1600 thread trong 10 giây:** thread thứ 1 ở giây 60,7 và thread thứ 1600 ở giây 70,3, tức 9,6 giây.
- **Một điểm bất thường:** có một đợt kẹt dài khoảng 1 giây ở giây 109–110, giữa giai đoạn đỉnh, làm 480 mẫu mất từ 200 tới 903 ms (mục 3.3).
- **File `.jtl` là bản thô nguyên vẹn** do JMeter ghi; không bị sửa, lọc hay cắt. Lượt chạy không bị lặp lại.

## 1. Lượt chạy

Lệnh, đúng như trong [báo cáo plan Spike](07_plan_spike.md), không có `FORCE=1`:

```
REPORT_DIR=reports/23120031_Spike_20261201 MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Spike_20261201 results/23120031_Spike_20261201
```

| File | Nội dung |
|---|---|
| [`results/23120031_Spike_20261201.jtl`](../results/23120031_Spike_20261201.jtl) | Log thô, 75 919 mẫu, 10 383 634 byte |
| [`reports/23120031_Spike_20261201/`](../reports/23120031_Spike_20261201/index.html) | HTML report do JMeter sinh |
| `results/23120031_Spike_20261201.console.log`, `.jmeter.log`, `.gc.log`, `.backend.log` | Log của JMeter và của backend |
| `results/23120031_Spike_20261201.monitor.csv` | Tài nguyên mỗi giây |
| `results/23120031_Spike_20261201.meta.json` | Thông tin lượt chạy |
| `results/23120031_Spike_20261201.hinh_dang.txt`, `.so_lieu.md`, `.so_lieu.json` | Kết quả của hai script phân tích (sinh sau khi chạy) |

Mã băm SHA-256 của `.jtl`, lấy trước và sau khi phân tích, giống nhau:

```
1dcb1901020e499570af76cf73dd705d7eb380f79d0b6d52c0ca71ee5f2fd152  results/23120031_Spike_20261201.jtl
```

Nội dung `meta.json`:

```json
{"plan": "23120031_Spike_20261201", "jmeter_args": "", "accounts": 3500, "heap": "2g",
 "started": "2026-12-01T17:37:37+07:00", "ended": "2026-12-01T17:41:53+07:00", "wall_s": 256,
 "node_pid": 33260, "node_alive_after": true, "orders_in_db_after": 14417,
 "jmeter_log_errors": 0, "jmeter_oom": 0,
 "mem_avail_before_mb": 11222, "listen_overflows": 0, "syn_retrans": 0,
 "thermal_throttle_events": "701",
 "power_profile": "balanced", "ac_online": "1",
 "governor": "powersave",
 "epp": "balance_performance",
 "no_turbo": "0", "hostname": "home"}
```

| Trường | Giá trị | Ý nghĩa |
|---|---|---|
| `started`, `ended`, `wall_s` | 17:37:37, 17:41:53, 256 giây | Thời gian của tiến trình JMeter, gồm cả khởi động JVM và sinh HTML report |
| `accounts`, `heap` | 3500, 2g | Số tài khoản đã seed, heap của JMeter |
| `node_alive_after` | true | Backend còn sống sau khi chạy |
| `orders_in_db_after` | 14417 | Số đơn hàng đọc từ `GET /api/admin/orders` ngay sau khi chạy |
| `jmeter_log_errors`, `jmeter_oom` | 0, 0 | Log của JMeter không có dòng `ERROR`, không có `OutOfMemoryError` |
| `mem_avail_before_mb` | 11222 | RAM khả dụng trước khi chạy |
| `listen_overflows`, `syn_retrans` | 0, 0 | Hàng chờ nhận kết nối không tràn lần nào; không gói SYN nào phải gửi lại |
| `thermal_throttle_events` | 701 | Số lần CPU bị hạ xung do nhiệt trong lúc tiến trình JMeter chạy |
| `power_profile`, `ac_online`, `governor`, `epp`, `no_turbo` | balanced, 1, powersave, balance_performance, 0 | Chế độ nguồn, giống ba lượt trước |
| `hostname` | home | |

**Khác với Load và Stress ở một điều kiện:** lượt này có phần mềm quay màn hình chạy suốt. Các tiến trình ngoài `node` và `java` dùng trung bình 0,45–0,78 lõi trong lượt chạy (mục 6), so với 0,12–0,38 lõi ở lượt Stress.

## 2. Hình dạng tải thực tế

```
python3 scripts/load_shape.py results/23120031_Spike_20261201.jtl \
  --jmeter-log results/23120031_Spike_20261201.jmeter.log \
  --group "Nền:0:20:250:200" --group "Đột biến:60:10:70:1600" --group "Đăng nhập sai:0:1:250:2"
```

Mốc 0 là dòng `Running the test!` của log (17:37:38,663).

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Nền                    200                   0.3                   20.2                247.4
  Đột biến              1600                  60.7                   70.3                128.1
  Đăng nhập sai            2                   2.2                    2.7                251.0

Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |            Nền |       Đột biến |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |       98 / 100 |          0 / 0 |          2 / 2 |            102 |           100 |        100 |     20.5 |
      10-20 |      198 / 199 |          0 / 0 |          2 / 2 |            201 |           200 |        200 |     70.5 |
      20-30 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.7 |
      30-40 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |     98.3 |
      40-50 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.2 |
      50-60 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.2 |
      60-70 |      200 / 200 |    1547 / 1585 |          2 / 2 |           1787 |          1749 |       1749 |    392.7 |
      70-80 |      200 / 200 |    1600 / 1600 |          2 / 2 |           1802 |          1802 |       1802 |    888.6 |
      80-90 |      200 / 200 |    1600 / 1600 |          2 / 2 |           1802 |          1802 |       1802 |    904.6 |
     90-100 |      200 / 200 |    1600 / 1600 |          2 / 2 |           1802 |          1802 |       1802 |    897.9 |
    100-110 |      200 / 200 |    1600 / 1600 |          2 / 2 |           1802 |          1802 |       1802 |    897.7 |
    110-120 |      200 / 200 |    1600 / 1600 |          2 / 2 |           1802 |          1802 |       1802 |    886.2 |
    120-130 |      200 / 200 |    1600 / 1600 |          2 / 2 |           1802 |          1802 |       1802 |    897.3 |
    130-140 |      200 / 200 |       1110 / 0 |          2 / 2 |            202 |          1312 |       1312 |    219.2 |
    140-150 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.0 |
    150-160 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.5 |
    160-170 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.4 |
    170-180 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.1 |
    180-190 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.5 |
    190-200 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    102.0 |
    200-210 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.8 |
    210-220 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.7 |
    220-230 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |     99.4 |
    230-240 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.6 |
    240-250 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.1 |
    250-260 |         60 / 0 |          0 / 0 |          2 / 0 |              0 |            62 |         62 |      6.2 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

Script báo hình dạng tải khớp thiết kế ở mọi khoảng 10 giây, với dung sai đã khai (2 thread, 1 giây).

### 2.1 JMeter có khởi động được 1600 thread trong 10 giây không

**Có.** Các dòng `Thread started` của nhóm Đột biến trong `jmeter.log`:

```
2026-12-01 17:38:39,385 INFO o.a.j.t.JMeterThread: Thread started: Đột biến 2-1
2026-12-01 17:38:39,392 INFO o.a.j.t.JMeterThread: Thread started: Đột biến 2-2
2026-12-01 17:38:44,179 INFO o.a.j.t.JMeterThread: Thread started: Đột biến 2-800
2026-12-01 17:38:48,973 INFO o.a.j.t.JMeterThread: Thread started: Đột biến 2-1599
2026-12-01 17:38:48,980 INFO o.a.j.t.JMeterThread: Thread started: Đột biến 2-1600
```

| | Lịch | Thực tế |
|---|---|---|
| Thread thứ 1 | giây 60,0 | 17:38:39,385, tức giây **60,7** |
| Thread thứ 800 | giây 65,0 | 17:38:44,179, tức giây 65,5 |
| Thread thứ 1600 | giây 70,0 (chính xác: 69,99) | 17:38:48,980, tức giây **70,3** |
| Thời gian từ thread 1 tới thread 1600 | 9,99 giây | **9,60 giây** |
| Tốc độ khởi động | 160 thread/giây | 167 thread/giây |

- **Cả nhóm bắt đầu trễ 0,7 giây** so với lịch, vì JMeter khởi động nhóm này 0,72 giây sau mốc 0 (17:37:39,385) rồi mới đếm 60 giây Startup delay.
- **Khoảng cách giữa các thread đều:** thread thứ 800 khởi động đúng giữa chừng (4,79 giây sau thread đầu).
- **Rủi ro chính nêu ở báo cáo plan đã được giải tỏa.** Đây là tốc độ khởi động thread cao nhất trong cả bài (trước đó cao nhất là 48 thread/giây).
- **Số thread đọc từ `.jtl` theo từng giây** bám theo lịch với độ trễ khoảng 0,5–0,7 giây: ở giây 64–65 đo được 714 thread của nhóm (lịch 785), ở giây 69–70 đo được 1547 (lịch 1585), và từ giây 70–71 là đủ 1600.

### 2.2 Lúc đột biến kết thúc

- Thread đầu tiên của nhóm Đột biến kết thúc ở giây 128,1 (sớm hơn lịch 1,9 giây: một thread không bắt đầu quãng nghỉ mới nếu quãng nghỉ đó vượt quá giờ dừng). Mẫu cuối cùng của nhóm kết thúc ở giây 132,2.
- Nhóm này còn 1192 mẫu bắt đầu sau giây 130: 774 mẫu ở giây 130, 406 ở giây 131, 12 ở giây 132. Đó là các thread hoàn tất bước đang dở.
- **Tải vì vậy rơi về nền trong khoảng 2,2 giây sau giây 130**, không phải tức thời. Điều này ảnh hưởng tới cách đọc khoảng 130–135 ở mục 4.

## 3. Số liệu theo ba giai đoạn

```
python3 scripts/analyze_run.py results/23120031_Spike_20261201 --series 5 \
  --window "Trước đột biến:20:60" --window "Tăng đột biến:60:70" \
  --window "Trong đột biến:70:130" --window "Sau đột biến:130:250"
```

Một mẫu thuộc giai đoạn nếu nó bắt đầu trong giai đoạn đó; percentile theo nearest-rank trên cột `elapsed`, tính cả mẫu lỗi; tỉ lệ lỗi tính trên số mẫu của chính sampler. Thời gian tính bằng ms.

| Giai đoạn | Giây | VU | Request/giây (5 bước) | Vòng/giây | Lỗi |
|---|---|---|---|---|---|
| Trước đột biến | 20–60 | 200 | 99,1 | 19,90 | 0 / 3963 |
| Tăng đột biến | 60–70 | 200 → 1800 | 391,8 | 142,90 | 0 / 3918 |
| Trong đột biến | 70–130 | 1800 | **894,4** | 178,70 | 0 / 53 666 |
| Sau đột biến | 130–250 | 200 | 109,8 | 21,84 | 0 / 13 176 |

Throughput của giai đoạn "sau đột biến" (109,8) cao hơn "trước đột biến" (99,1) vì nó gồm 1192 mẫu cuối của nhóm Đột biến ở giây 130–132. Từ giây 135 trở đi throughput là 97–104 request/giây.

### 3.1 Trước đột biến (giây 20–60, 200 VU)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 796 | 19.9 | 3.5 | 3 | 6 | 9 | 26 | 42 | 0 | 0.00 | 200: 796 |
| 02 GET /api/products?search= | 793 | 19.8 | 2.9 | 2 | 5 | 9 | 22 | 37 | 0 | 0.00 | 200: 793 |
| 03 GET /api/products/{id} | 791 | 19.8 | 2.6 | 2 | 5 | 9 | 22 | 29 | 0 | 0.00 | 200: 791 |
| 04 POST /api/cart | 798 | 19.9 | 1.7 | 2 | 2 | 3 | 4 | 11 | 0 | 0.00 | 200: 798 |
| 05 POST /api/checkout | 785 | 19.6 | 9.4 | 7 | 16 | 28 | 32 | 62 | 0 | 0.00 | 200: 785 |
| 01x POST /api/login (sai mật khẩu) | 41 | 1.0 | 4.4 | 3 | 8 | 12 | 37 | 37 | 0 | 0.00 | 401: 23, 403: 18 |

### 3.2 Trong đột biến (giây 70–130, 1800 VU)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 10722 | 178.7 | 19.5 | 5 | 29 | 43 | 512 | 903 | 0 | 0.00 | 200: 10722 |
| 02 GET /api/products?search= | 10749 | 179.2 | 9.8 | 3 | 21 | 31 | 153 | 463 | 0 | 0.00 | 200: 10749 |
| 03 GET /api/products/{id} | 10781 | 179.7 | 10.6 | 4 | 23 | 33 | 176 | 477 | 0 | 0.00 | 200: 10781 |
| 04 POST /api/cart | 10783 | 179.7 | 3.8 | 1 | 6 | 11 | 57 | 297 | 0 | 0.00 | 200: 10783 |
| 05 POST /api/checkout | 10631 | 177.2 | 12.9 | 6 | 25 | 34 | 180 | 474 | 0 | 0.00 | 200: 10631 |
| 01x POST /api/login (sai mật khẩu) | 57 | 0.9 | 24.3 | 5 | 27 | 54 | 592 | 592 | 0 | 0.00 | 403: 57 |

- **Throughput 894,4 request/giây, 0 lỗi.**
- **p95 tăng so với trước đột biến nhưng vẫn thấp:** login 43 ms (trước: 9 ms), search 31 ms (9 ms), detail 33 ms (9 ms), cart 11 ms (3 ms), checkout 34 ms (28 ms).
- **p99 tăng mạnh hơn nhiều:** login 512 ms (trước: 26 ms), checkout 180 ms (32 ms). Gần như toàn bộ phần tăng này đến từ một đợt kẹt khoảng 1 giây, mô tả ở mục 3.3.

Mười giây tăng đột biến (giây 60–70) không gây chậm: p95 của login là 8 ms, của checkout 14 ms, 0 lỗi trên 3918 mẫu.

### 3.3 Đợt kẹt ở giây 109–110

Giây ở mục này tính từ dòng `Running the test!` của log, như mọi chỗ khác trong báo cáo. Theo giờ đồng hồ, đợt kẹt là 17:39:28,3–17:39:29,6. Nếu lấy mốc 0 là mẫu đầu tiên của `.jtl` (muộn hơn 2,0 giây), cùng đợt kẹt này rơi vào giây 107–109.

Toàn bộ 480 mẫu mất từ 200 ms trở lên trong cả lượt chạy đều bắt đầu trong khoảng giây 109,6–110,7 và kết thúc trước giây 110,9. Ngoài khoảng đó không mẫu nào tới 200 ms.

| Giây | p95 login / lớn nhất | p95 checkout / lớn nhất | CPU luồng chính `node` | iowait | Lời gọi ghi của `node` |
|---|---|---|---|---|---|
| 107 | 37 / 53 | 36 / 53 | 41% | 6,1% | 4231 |
| 108 | 55 / 64 | 42 / 49 | 41% | 5,9% | 4077 |
| **109** | **878 / 903** | **426 / 474** | **30%** | **9,8%** | **3339** |
| **110** | **669 / 698** | **238 / 269** | 38% | 7,0% | 4208 |
| 111 | 16 / 22 | 16 / 27 | 39% | 5,1% | 4344 |
| 112 | 15 / 26 | 16 / 24 | 38% | 4,8% | 4086 |

- **Trong giây 109, backend làm ít việc hơn:** CPU luồng chính giảm từ 41% xuống 30% và số lời gọi ghi giảm, trong khi iowait của máy tăng từ 5,9% lên 9,8%, mức cao nhất của cả lượt.
- **Cả năm bước đều bị ảnh hưởng cùng lúc**, kể cả cart vốn không đụng tới DB (lớn nhất 297 ms).
- **Đợt kẹt đến 39 giây sau khi đột biến lên đủ**, không phải lúc tải tăng, nên không quy được cho độ đột ngột.
- **Không giải thích được bằng GC của JMeter:** JMeter có một lần GC dừng 24 ms lúc 17:39:29,255 (giây 110,6), nằm trong đợt kẹt. Nhưng 24 ms không tạo ra được các mẫu 200–903 ms, và đợt kẹt bắt đầu từ giây 109,6, trước lần GC đó một giây. Quãng nghỉ giữa các mẫu của JMeter trong giai đoạn này vẫn đúng cấu hình (mục 6).
- **Nguyên nhân chưa xác định.** iowait tăng gợi ý một lần chờ đĩa, và lượt này có phần mềm quay màn hình cùng ghi đĩa; nhưng số liệu không đủ để khẳng định.

Để thấy ảnh hưởng của riêng đợt kẹt, bảng dưới tính lại giai đoạn 70–130 khi không tính 1716 mẫu bắt đầu trong hai giây 109–111. Đây chỉ là một phép tính phụ; số liệu chính thức là bảng ở mục 3.2, tính trên mọi mẫu.

| Sampler | p95 / p99 / lớn nhất, mọi mẫu | p95 / p99 / lớn nhất, không tính giây 109–111 |
|---|---|---|
| 01 login | 43 / 512 / 903 | 36 / 65 / 136 |
| 02 search | 31 / 153 / 463 | 27 / 43 / 84 |
| 03 detail | 33 / 176 / 477 | 29 / 47 / 88 |
| 04 cart | 11 / 57 / 297 | 9 / 18 / 44 |
| 05 checkout | 34 / 180 / 474 | 30 / 45 / 85 |

### 3.4 Sau đột biến (giây 130–250, 200 VU)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 2621 | 21.8 | 4.2 | 3 | 7 | 12 | 34 | 59 | 0 | 0.00 | 200: 2621 |
| 02 GET /api/products?search= | 2642 | 22.0 | 3.0 | 2 | 6 | 10 | 23 | 33 | 0 | 0.00 | 200: 2642 |
| 03 GET /api/products/{id} | 2630 | 21.9 | 3.0 | 2 | 7 | 11 | 23 | 37 | 0 | 0.00 | 200: 2630 |
| 04 POST /api/cart | 2639 | 22.0 | 1.7 | 2 | 2 | 3 | 8 | 14 | 0 | 0.00 | 200: 2639 |
| 05 POST /api/checkout | 2644 | 22.0 | 9.2 | 7 | 16 | 27 | 32 | 51 | 0 | 0.00 | 200: 2644 |
| 01x POST /api/login (sai mật khẩu) | 117 | 1.0 | 3.3 | 3 | 6 | 9 | 13 | 23 | 0 | 0.00 | 401: 20, 403: 97 |

p95 và p99 của mọi sampler gần bằng giai đoạn trước đột biến: login 12 ms so với 9 ms, checkout 27 ms so với 28 ms.

### 3.5 Nhánh đăng nhập sai

243 mẫu trong cả lượt: 60 lần 401 và 183 lần 403, tất cả `success=true`. Con số 60 là 20 tài khoản × 3 lần sai được tính (hai lần đầu, rồi một lần sau đợt hết khóa 180 giây).

### 3.6 Đối chiếu với HTML report

`reports/23120031_Spike_20261201/statistics.json`, cho cả lượt:

| Sampler | Mẫu | Lỗi | TB | Trung vị | p95 | p99 | Max |
|---|---|---|---|---|---|---|---|
| 01 login | 15837 | 0 | 14,4 | 3 | 36 | 372 | 903 |
| 02 search | 15504 | 0 | 7,6 | 2 | 26 | 65 | 463 |
| 03 detail | 15134 | 0 | 8,3 | 2 | 28 | 82 | 477 |
| 04 cart | 14784 | 0 | 3,3 | 1 | 9 | 34 | 297 |
| 05 checkout | 14417 | 0 | 11,9 | 6 | 31 | 85 | 474 |
| Total | 75919 | 0 | 9,1 | 2 | 14 | 28 | 903 |

Số mẫu, số lỗi, trung bình, trung vị và giá trị lớn nhất trùng với kết quả tính từ `.jtl` cho cả lượt. Percentile gần trùng (p99 của login: 372 so với 370) vì mỗi sampler có dưới 20 000 mẫu, nên cửa sổ trượt 20 000 mẫu của HTML report ([báo cáo Stress, mục 3.5](09_ket_qua_stress.md)) chứa cả lượt.

**Số liệu "cả lượt" của một bài spike trộn ba giai đoạn rất khác nhau** (200 VU, 1800 VU, rồi 200 VU), nên các con số trong HTML report không mô tả giai đoạn nào cả. Số liệu để đọc là số liệu theo giai đoạn ở mục 3.1–3.4.

### 3.7 Report view của plan: Response Time Graph

Listener của plan Spike là Response Time Graph. Ảnh dưới do sinh viên chụp trong giao diện JMeter 5.6.3 lúc 18:19 ngày 01/12/2026: mở plan, nạp file `.jtl` chính thức vào listener. Không có test nào được chạy trong GUI (đồng hồ chạy `00:00:00`, bộ đếm thread `0/0`), và plan được đóng mà không lưu; `git status` xác nhận các file `.jmx` không đổi.

![Response Time Graph của lượt Spike, nạp từ file .jtl chính thức](../evidence/spike/09_response_time_graph_gui.png)

**Cách đọc biểu đồ:**

- **Mỗi điểm là thời gian đáp ứng trung bình của một khoảng 5 giây**, không phải của một request và không phải p95. Trục ngang là giờ đồng hồ, mỗi nhãn là đầu một khoảng.
- **Đỉnh ở nhãn 17:39:25 là đợt kẹt mô tả ở mục 3.3, không phải lúc đột biến ập vào.**
  - Đợt kẹt: các mẫu chậm bắt đầu từ 17:39:28,260 tới 17:39:29,315, nằm trong khoảng 17:39:25–17:39:30 của biểu đồ. Theo mốc của báo cáo này (dòng `Running the test!`) đó là giây 109,6–110,7. Nếu lấy mốc 0 là mẫu đầu tiên của `.jtl` (muộn hơn 2,0 giây) thì cùng thời điểm đó là giây 107,6–108,6.
  - Đột biến ập vào: 17:38:39 tới 17:38:49 (mục 2.1). Ở các điểm 17:38:35, 17:38:40 và 17:38:45, đường của mọi sampler gần như nằm ngang.
- **Đường cao nhất (màu xanh lá, đỉnh khoảng 197 ms) là `01x POST /api/login (sai mật khẩu)`, nhánh chỉ có 2 thread.** Trong khoảng 5 giây đó nhánh này chỉ có 5 mẫu: 19, 27, 16, 332 và 592 ms. Hai mẫu rơi vào đợt kẹt kéo trung bình lên 197 ms. Đường này không đại diện cho người dùng của luồng chính.
- **Đường cao thứ hai (màu xanh đậm, khoảng 134 ms) là login của luồng chính.** Trung bình 134 ms che đi việc trong đợt kẹt có mẫu lên tới 903 ms, còn phần lớn mẫu khác của cùng khoảng vẫn dưới 60 ms.
- **Các gợn nhỏ khác** (ví dụ 17:38:25, 17:40:05, 17:40:20, cao nhất khoảng 20 ms ở đường checkout) là các đỉnh nhỏ đã nêu ở mục 4; chúng có cả trước và sau đột biến.

Số trên biểu đồ so với trung bình tính từ `.jtl` theo cùng các khoảng 5 giây đồng hồ:

| Khoảng 5 giây (bắt đầu) | 01 login | 01x login sai | 02 search | 03 detail | 04 cart | 05 checkout |
|---|---|---|---|---|---|---|
| 17:38:35 (ngay trước đột biến) | 2,7 | 1,3 | 1,9 | 2,0 | 1,6 | 7,1 |
| 17:38:40 (đang tăng đột biến) | 2,7 | 4,8 | 2,0 | 1,8 | 1,3 | 7,6 |
| 17:38:45 (đang tăng đột biến) | 3,1 | 3,2 | 1,8 | 2,0 | 1,2 | 5,5 |
| 17:39:20 | 12,4 | 25,5 | 9,5 | 10,3 | 2,9 | 12,7 |
| **17:39:25 (đợt kẹt)** | **134,5** | **197,2** | 46,1 | 51,2 | 22,3 | 51,6 |
| 17:39:30 | 6,1 | 2,4 | 4,6 | 4,9 | 1,6 | 7,3 |

Các giá trị này khớp với vị trí các điểm đọc được trên biểu đồ: ở 17:39:25, điểm của `01x` nằm sát vạch 200, của login giữa vạch 130 và 140, của checkout và detail ngay trên vạch 50, của search giữa 40 và 50, của cart ngay trên vạch 20. 197,2 ms là giá trị trung bình lớn nhất trong mọi khoảng và mọi sampler của cả lượt.

**Điều biểu đồ này không cho thấy:** vì là trung bình, nó làm một lượt chạy có p99 của login 512 ms ở giai đoạn đỉnh trông như gần như phẳng, trừ một điểm. Nó cũng không có số người dùng theo thời gian, nên nhìn riêng biểu đồ không biết đột biến xảy ra lúc nào. Các kết luận về ba giai đoạn lấy từ mục 3.1–3.4.

## 4. Thời gian hồi phục

Câu hỏi: sau giây 130, mất bao lâu để p95 của login và checkout về lại mức trước đột biến, tính theo từng khoảng 5 giây.

**Mốc "mức trước đột biến":** p95 của tám khoảng 5 giây trong giai đoạn 20–60.

| | p95 của từng khoảng 5 giây, giây 20–60 | Khoảng dao động | p95 của cả giai đoạn |
|---|---|---|---|
| Login | 9, 11, 5, 6, 6, 26, 11, 7 | 5–26 ms | 9 ms |
| Checkout | 14, 14, 13, 14, 14, 35, 25, 11 | 11–35 ms | 28 ms |

Ngay khi chưa có đột biến, p95 theo từng khoảng 5 giây đã dao động gấp 3–5 lần (khoảng 45–50 có một đỉnh nhỏ: 26 và 35 ms). Vì vậy "đã hồi phục" được định nghĩa là **p95 của khoảng 5 giây nằm trong khoảng dao động trước đột biến** (login ≤ 26 ms, checkout ≤ 35 ms), không phải bằng đúng một con số.

Chuỗi 5 giây quanh lúc đột biến kết thúc:

| Giây | Mẫu login | p95 login | Trong khoảng 5–26? | p95 checkout | Trong khoảng 11–35? |
|---|---|---|---|---|---|
| 115–120 (đỉnh) | 860 | 14 | Có | 12 | Có |
| 120–125 (đỉnh) | 929 | 16 | Có | 15 | Có |
| 125–130 (đỉnh) | 883 | 21 | Có | 16 | Có |
| **130–135** | 326 | **38** | **Không** | 21 | Có |
| 135–140 | 98 | 6 | Có | 8 | Có |
| 140–145 | 100 | 9 | Có | 34 | Có |
| 145–150 | 93 | 29 | Không (vượt 3 ms) | 33 | Có |
| 150–155 | 115 | 12 | Có | 32 | Có |
| 155–160 | 88 | 5 | Có | 8 | Có |

**Kết quả:**

| | Thời gian hồi phục sau giây 130 |
|---|---|
| **Login** | **Trong vòng 5 giây.** Khoảng 130–135 có p95 38 ms (vượt mốc 26 ms); khoảng 135–140 là 6 ms. Với độ phân giải 5 giây, không nói được chính xác hơn "từ 0 tới 5 giây" |
| **Checkout** | **0 giây ở độ phân giải này.** Không khoảng nào sau giây 130 có p95 vượt mốc 35 ms; khoảng 130–135 là 21 ms |

Ba điều phải nói rõ để không đọc quá kết quả này:

- **Không có gì nhiều để hồi phục.** Ở 15 giây cuối của đỉnh (giây 115–130), p95 của login đã là 14–21 ms và của checkout 12–16 ms, tức đã nằm trong khoảng dao động trước đột biến. Hệ thống không ở trạng thái quá tải khi đột biến kết thúc.
- **Khoảng 130–135 chưa phải là "sau đột biến" hoàn toàn.** Nhóm Đột biến còn 1192 mẫu bắt đầu trong giây 130–132 (mục 2.2). p95 38 ms của khoảng này là của lúc tải đang rút, không phải của nền 200 VU.
- **Sau khi hồi phục vẫn có các đỉnh nhỏ như trước đột biến.** Trong 23 khoảng 5 giây từ giây 135 tới 250, p95 của login dao động 5–29 ms và chỉ một khoảng (145–150: 29 ms) vượt mốc 26 ms, vượt 3 ms. p95 của checkout dao động 8–34 ms, không khoảng nào vượt mốc. Các đỉnh này có cùng độ lớn với đỉnh ở giây 45–50 trước đột biến, nên không quy được cho đột biến.

Bộ nhớ của backend cũng hồi phục: RSS của `node` tăng từ 112 lên 160 MB trong giai đoạn đỉnh, rồi giảm về 94 MB trong 120 giây sau đó.

Chuỗi thời gian đầy đủ theo từng 5 giây ở `results/23120031_Spike_20261201.so_lieu.md`. Đoạn quanh đột biến:

| Giây | allThreads max | Request/giây | Vòng/giây | Login: trung vị / p95 | Login sau kết nối: trung vị / p95 | Login có Connect ≥ 900 ms (%) | Search: trung vị / p95 / p99 | Cart: trung vị / p95 / p99 | Checkout: trung vị / p95 | Lỗi | CPU luồng chính node TB / max | Lời gọi ghi node (/giây) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 55–60 | 202 | 102 | 21.4 | 2 / 7 | 2 / 7 | 0.0 | 2 / 5 / 6 | 2 / 3 / 4 | 6 / 11 | 0 | 15 / 16 | 643 |
| 60–65 | 916 | 197 | 96.8 | 2 / 7 | 2 / 7 | 0.0 | 1 / 9 / 20 | 1 / 2 / 7 | 6 / 14 | 0 | 20 / 26 | 916 |
| 65–70 | 1749 | 587 | 189.0 | 2 / 8 | 2 / 8 | 0.0 | 1 / 5 / 10 | 1 / 3 / 5 | 5 / 14 | 0 | 39 / 44 | 2132 |
| 70–75 | 1802 | 885 | 169.0 | 3 / 16 | 3 / 16 | 0.0 | 2 / 13 / 20 | 1 / 6 / 9 | 4 / 15 | 0 | 46 / 55 | 4058 |
| 75–80 | 1802 | 890 | 189.6 | 3 / 42 | 3 / 42 | 0.0 | 2 / 17 / 37 | 1 / 6 / 11 | 4 / 18 | 0 | 42 / 45 | 4519 |
| 80–85 | 1802 | 903 | 173.0 | 3 / 16 | 2 / 16 | 0.0 | 2 / 15 / 39 | 1 / 5 / 10 | 4 / 15 | 0 | 41 / 42 | 4424 |
| 85–90 | 1802 | 904 | 183.2 | 5 / 41 | 5 / 41 | 0.0 | 3 / 32 / 43 | 1 / 11 / 25 | 6 / 33 | 0 | 41 / 42 | 4397 |
| 90–95 | 1802 | 898 | 179.8 | 9 / 73 | 9 / 73 | 0.0 | 6 / 47 / 66 | 1 / 19 / 35 | 11 / 47 | 0 | 41 / 42 | 4042 |
| 95–100 | 1802 | 896 | 183.0 | 10 / 41 | 10 / 41 | 0.0 | 8 / 31 / 42 | 1 / 13 / 19 | 11 / 36 | 0 | 41 / 44 | 4171 |
| 100–105 | 1802 | 908 | 176.2 | 10 / 42 | 10 / 42 | 0.0 | 8 / 34 / 44 | 1 / 13 / 22 | 10 / 35 | 0 | 40 / 41 | 4062 |
| 105–110 | 1802 | 885 | 175.8 | 9 / 744 | 9 / 744 | 0.0 | 6 / 251 / 412 | 1 / 134 / 288 | 10 / 270 | 0 | 38 / 41 | 3906 |
| 110–115 | 1802 | 869 | 180.4 | 6 / 507 | 6 / 507 | 0.0 | 4 / 169 / 240 | 1 / 63 / 107 | 7 / 178 | 0 | 40 / 43 | 4235 |
| 115–120 | 1802 | 902 | 172.0 | 3 / 14 | 3 / 14 | 0.0 | 2 / 10 / 14 | 1 / 5 / 6 | 4 / 12 | 0 | 41 / 42 | 4397 |
| 120–125 | 1802 | 896 | 185.8 | 3 / 16 | 3 / 16 | 0.0 | 2 / 13 / 19 | 1 / 6 / 10 | 5 / 15 | 0 | 40 / 42 | 4475 |
| 125–130 | 1802 | 897 | 176.6 | 4 / 21 | 4 / 21 | 0.0 | 2 / 13 / 22 | 1 / 6 / 11 | 5 / 16 | 0 | 41 / 44 | 4350 |
| 130–135 | 1312 | 338 | 65.2 | 4 / 38 | 3 / 38 | 0.0 | 2 / 19 / 25 | 1 / 8 / 12 | 6 / 21 | 0 | 26 / 46 | 1809 |
| 135–140 | 202 | 99 | 19.6 | 2 / 6 | 2 / 6 | 0.0 | 2 / 5 / 10 | 1 / 2 / 4 | 6 / 8 | 0 | 15 / 17 | 599 |

## 5. Đơn hàng trong DB

| | Số lượng |
|---|---|
| Mẫu checkout thành công trong `.jtl` (cả lượt) | 14 417 |
| Đơn hàng trong DB sau khi chạy (`orders_in_db_after`) | 14 417 |
| Đếm lại trực tiếp trong file SQLite sau khi chạy | 14 417 |
| Chênh lệch | 0 |

## 6. Tài nguyên và máy sinh tải

| Giai đoạn | CPU `node` TB / max (% một lõi) | CPU luồng chính `node` TB / max | CPU `java` TB / max | CPU máy bận TB / max (% của 8 lõi) | iowait TB / max | RSS `node` đầu → cuối (MB) | Lời gọi ghi `node` TB (/giây) | Xung nhịp TB (MHz) | Nhiệt độ max (°C) | Hạ xung do nhiệt (lần) | CPU tiến trình khác TB / max (% một lõi) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Trước đột biến | 20,0 / 25 | 14,6 / 18 | 25,4 / 50 | 14,3 / 16,3 | 1,1 / 3,3 | 86 → 88 | 599 | 1306 | 82 | 4 | 69 / 77 |
| Tăng đột biến | 39,6 / 57 | 29,3 / 44 | 73,2 / 147 | 20,8 / 30,6 | 1,1 / 1,5 | 91 → 110 | 1524 | 2182 | 90 | 55 | 54 / 66 |
| Trong đột biến | 56,8 / 76 | 41,1 / 55 | 36,0 / 161 | 17,3 / 34,7 | 4,9 / 9,8 | 112 → 160 | 4253 | 2751 | 96 | 139 | 45 / 57 |
| Sau đột biến | 21,9 / 66 | 15,9 / 46 | 7,9 / 41 | 13,4 / 19,2 | 1,2 / 5,4 | 160 → 94 | 653 | 1101 | 80 | 1 | 78 / 88 |

- **Backend còn dư địa ở đỉnh:** luồng chính của `node` dùng trung bình 41,1% một lõi, cao nhất 55%.
- **JMeter gửi đúng nhịp:** quãng nghỉ thực tế giữa các mẫu trung bình 1990–2006 ms ở ba giai đoạn chính (cấu hình 2000 ms), dài nhất vượt cấu hình 5 ms. Trong 10 giây tăng đột biến, `java` dùng trung bình 73% một lõi (cao nhất 147%) để khởi động 1600 thread. Có 29 lần GC dừng, lần lâu nhất 38 ms. RSS của `java` lớn nhất 2251 MB.
- **Không nghẽn ở khâu kết nối:** không mẫu login nào mất từ 900 ms trở lên để mở kết nối, và cả hai bộ đếm của nhân Linux bằng 0. Ở đỉnh có khoảng 179 kết nối mới mỗi giây, dưới mức 240–250 mà đợt dò ước lượng là trần.
- **Phần mềm quay màn hình chiếm CPU suốt lượt chạy:** các tiến trình khác dùng trung bình 0,45–0,78 lõi. Đây là khác biệt về điều kiện so với Load và Stress.
- **Hạ xung do nhiệt:** 477 lần trong 251 giây của test theo `monitor.csv`, nhiệt độ cao nhất 96 °C.

## 7. So với mức 1800 VU khi tăng tải từ từ

Đỉnh 1800 VU được chọn vì đó là mức cao nhất chạy sạch khi ramp-up 60 giây, để mọi khác biệt ở đây quy được cho độ đột ngột.

| | Dò, 1800 VU (ramp-up 60 giây, 30/11) | Stress, bậc 3 (1800 VU, 01/12) | Spike, giai đoạn đỉnh (ramp-up 10 giây, 01/12) |
|---|---|---|---|
| Request/giây | 896,4 | 899,0 | 894,4 |
| p95 login / checkout | 21 / 17 ms | 18 / 15 ms | 43 / 34 ms |
| p99 login / checkout | 55 / 35 ms | 99 / 37 ms | 512 / 180 ms |
| p95 / p99 login, không tính đợt kẹt giây 109–111 | – | – | 36 / 65 ms |
| Lỗi | 0 | 0 | 0 |
| Hàng chờ kết nối tràn | 0 | – | 0 |

- **Throughput giống nhau** ở cả ba lần đo (894–899 request/giây).
- **p95 ở lượt Spike cao gấp khoảng hai lần** hai lượt kia, kể cả khi không tính đợt kẹt (36 so với 18–21 ms cho login).
- **Không quy được chênh lệch đó cho độ đột ngột.** Mười giây tăng đột biến và 15 giây ngay sau đó (giây 60–85) là lúc êm nhất của giai đoạn đỉnh (p95 login 7–42 ms); phần chậm hơn nằm ở giây 85–115, tức 15–45 giây sau khi tải đã ổn định. Lượt Spike cũng khác hai lượt kia ở chỗ có phần mềm quay màn hình. Với một lượt chạy cho mỗi điều kiện, không tách được hai yếu tố này.

**Kết luận của kịch bản:** với đỉnh 1800 VU, tăng tải trong 10 giây thay vì 60 giây không làm hệ thống gãy, không gây lỗi, và không làm tràn hàng chờ kết nối.

## 8. Tình trạng lockout sau lượt chạy và cách reset

Trạng thái đọc từ file `database.sqlite` do lượt chạy để lại, ở chế độ chỉ đọc, lúc 17:48:22 (backend đã tắt):

```
orders|14417
lock accounts with locked_until|20
lock accounts by login_attempts|6|20
locked_until min/max|2026-12-01T10:44:07.306Z|2026-12-01T10:44:25.934Z
main accounts touched|0
```

| | Kết quả |
|---|---|
| Tài khoản nhánh đăng nhập sai có `locked_until` | 20 / 20 |
| `login_attempts` của các tài khoản đó | 6 ở cả 20 tài khoản |
| Thời điểm hết khóa | 17:44:07 tới 17:44:25 giờ Việt Nam |
| Tài khoản luồng chính có bộ đếm khác 0 hoặc bị khóa | 0 / 3500 |

- **Bộ đếm 6 khớp với `.jtl`:** mỗi lần sai cộng 2, nên 6 là 3 lần sai được tính cho mỗi tài khoản; 20 × 3 = 60, đúng bằng 60 lần 401.
- **Lúc đọc, thời hạn khóa đã qua khoảng 4 phút**, nhưng bộ đếm vẫn là 6, nên chỉ một lần sai nữa là khóa lại.
- **Đột biến không gây khóa cho luồng chính:** 15 837 lần đăng nhập đúng, không tài khoản nào bị ảnh hưởng.

Reset bằng cách khởi động lại backend rồi seed lại, như ở [báo cáo Stress, mục 6.2](09_ket_qua_stress.md):

```
$ scripts/sut.sh reset && python3 scripts/seed.py 3500 | tail -1
backend: đã bật, PID 38779, cổng 3000, log /tmp/eshop-sut-hw05-1000/backend.log
reset: dữ liệu đã về seed (2 user, 5 sản phẩm, 0 đơn hàng)
xong. data/search.csv là file viết tay, không bị thay đổi.
```

Sau reset, qua API:

```
users: 3522 | tài khoản nhánh đăng nhập sai: 20 | đang khóa: 0 | login_attempts khác 0: 0
orders: 0
hw05_lock01 đăng nhập đúng mật khẩu: HTTP 200
```

Toàn bộ lệnh và output ở [`evidence/spike/reset_lockout.log`](../evidence/spike/reset_lockout.log). Sau khi kiểm chứng, backend đã được tắt lại.

## 9. Ảnh cắt từ video

Sinh viên quay video toàn bộ lượt chạy (1280×720, 398,6 giây, bắt đầu quay lúc 17:37:10,8). Video không nằm trong repo. Tám khung hình dưới đây được cắt bằng `ffmpeg` và **từng ảnh đã được mở xem trước khi đặt tên**.

Cách quy đổi thời gian: mốc 0 của test (17:37:38,663) ứng với giây 27,9 của video. Giây của test ghi trong bảng được kiểm lại bằng dòng `Uptime` của `htop` trong từng khung hình; hai cách lệch nhau không quá 2 giây.

| Ảnh | Giây của video | Giây của test | `Uptime` trong ảnh | Nội dung thấy được trong ảnh |
|---|---|---|---|---|
| [`01_giay040_truoc_dot_bien_200VU.png`](../evidence/spike/01_giay040_truoc_dot_bien_200VU.png) | 67,9 | 40 | 01:58:25 | Lệnh chạy và dòng `Starting standalone test`; `Active: 202`; `node server.js` (PID 33260) 19,3% CPU, RES 103M |
| [`02_giay066_dang_tang_dot_bien.png`](../evidence/spike/02_giay066_dang_tang_dot_bien.png) | 92,9 | 66 | 01:58:51 | Đang tăng đột biến: `node` 31,2% CPU; `htop` đếm 2483 thread trên máy |
| [`03_giay072_vua_len_du_1800VU.png`](../evidence/spike/03_giay072_vua_len_du_1800VU.png) | 99,9 | 72 | 01:58:57 | Vừa lên đủ: `node` 55,1% CPU, RES 109M; các lõi CPU bận 20–34% |
| [`04_giay101_giu_dinh_1800VU.png`](../evidence/spike/04_giay101_giu_dinh_1800VU.png) | 127,9 | 101 | 01:59:26 | `Active: 1802 Started: 1802`, `Err: 0`; `node` 56,8% CPU, RES 147M |
| [`05_giay127_cuoi_giai_doan_dinh.png`](../evidence/spike/05_giay127_cuoi_giai_doan_dinh.png) | 154,9 | 127 | 01:59:52 | Dòng `summary + 26920 in 00:00:30 = 897.3/s ... Max: 903 Err: 0`; `node` 56,9% CPU, RES 159M |
| [`06_giay135_vua_roi_ve_nen.png`](../evidence/spike/06_giay135_vua_roi_ve_nen.png) | 160,9 | 135 | 02:00:00 | Số thread trên máy giảm còn 882; `node` 46,6% CPU, RES 160M |
| [`07_giay192_sau_dot_bien_200VU.png`](../evidence/spike/07_giay192_sau_dot_bien_200VU.png) | 217,9 | 192 | 02:00:57 | `Active: 202 Started: 1802 Finished: 1600`, `101.3/s`; `node` 29,2% CPU, RES 85388 kB |
| [`08_sau_khi_xong_meta_json.png`](../evidence/spike/08_sau_khi_xong_meta_json.png) | 290 | sau khi xong | 02:02:09 | Dòng tổng `summary = 75919 ... Err: 0`, nội dung `meta.json`, dòng `xong 23120031_Spike_20261201`; `htop` không còn tiến trình `server.js` |

- **Mọi khung hình đều có terminal chạy JMeter và `htop` lọc theo `server.js` trong cùng khung.**
- **Số trên ảnh khớp với file ghi tài nguyên:** PID 33260 trùng `node_pid`; RES 103M → 147M → 160M → 85M trùng với đường RSS ở mục 4 và 6 (tăng trong giai đoạn đỉnh, giảm sau đó).
- **`htop` cập nhật theo chu kỳ,** nên ở ảnh 06 (giây 135) CPU của `node` vẫn hiện 46,6% dù tải đã rút được vài giây.
- **Không có khung hình nào của đợt kẹt ở giây 109–110;** tôi không cắt ảnh ở thời điểm đó.

## 10. Giới hạn và việc còn lại

| Nội dung | Tình trạng |
|---|---|
| Report view "Response Time Graph" của plan | Đã có (mục 3.7), chụp trong GUI bằng cách nạp `.jtl` chính thức, không chạy lại test |
| Chỉ một lượt chạy | Không có lượt thứ hai. Đợt kẹt ở giây 109–110 xảy ra một lần; không biết nó có lặp lại không |
| Có phần mềm quay màn hình | Điều kiện khác với Load và Stress; so sánh ở mục 7 bị ảnh hưởng |
| Đỉnh 1800 VU nằm trong vùng ổn định | Kịch bản cho thấy hệ thống chịu được đột biến tới một mức nó vốn chịu được. Nó không cho biết điều gì xảy ra với đột biến lên 2600 VU hay hơn |
| Thời gian hồi phục | Đo được là dưới 5 giây, nhưng hệ thống không quá tải khi đột biến kết thúc, nên đây không phải thời gian hồi phục sau một lần sụp |
| Độ phân giải 5 giây | Sau giây 135 mỗi khoảng chỉ có khoảng 100 mẫu login, nên p95 của một khoảng dựa trên 5 mẫu chậm nhất và dao động mạnh |
| Nguyên nhân đợt kẹt | Chưa xác định (mục 3.3) |
| JMeter và backend chạy chung một máy | Số đo là của cấu hình này |
