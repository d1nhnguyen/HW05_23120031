# Kết quả Load test

- **Plan:** [`test-plans/23120031_Load_20261201.jmx`](../test-plans/23120031_Load_20261201.jmx), thiết kế ở [báo cáo plan Load](05_plan_load.md).
- **Lượt chạy:** chính thức, một lần duy nhất, 16:16:52–16:23:53 ngày 01/12/2026, do sinh viên tự chạy trên terminal.
- **Kết quả ngắn:** 179 979 mẫu, **0 lỗi**. Trong 300 giây giữ 1000 người dùng ảo, backend phục vụ **498,9 request/giây**; p95 của bước chậm nhất (checkout) là **28 ms**, p99 là 39 ms.
- **File `.jtl` là bản thô nguyên vẹn** do JMeter ghi; không bị sửa, lọc hay cắt. Lượt chạy không bị lặp lại.

## 1. Lượt chạy

Lệnh, đúng như trong [báo cáo plan Load](05_plan_load.md), không có `FORCE=1`:

```
REPORT_DIR=reports/23120031_Load_20261201 MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Load_20261201 results/23120031_Load_20261201
```

Script reset backend, seed 3500 tài khoản và 200 sản phẩm, bật ghi tài nguyên, rồi chạy JMeter 5.6.3 ở chế độ dòng lệnh với heap 2 GB.

| File | Nội dung |
|---|---|
| [`results/23120031_Load_20261201.jtl`](../results/23120031_Load_20261201.jtl) | Log thô, 179 979 mẫu, 25 218 909 byte |
| [`reports/23120031_Load_20261201/`](../reports/23120031_Load_20261201/index.html) | HTML report do JMeter sinh |
| `results/23120031_Load_20261201.console.log` | Output của JMeter trên terminal |
| `results/23120031_Load_20261201.jmeter.log` | Log của JMeter |
| `results/23120031_Load_20261201.monitor.csv` | Tài nguyên mỗi giây |
| `results/23120031_Load_20261201.meta.json` | Thông tin lượt chạy |
| `results/23120031_Load_20261201.gc.log`, `.backend.log` | Log GC của JMeter, log của backend |
| `results/23120031_Load_20261201.hinh_dang.txt`, `.so_lieu.md`, `.so_lieu.json` | Kết quả của hai script phân tích (sinh sau khi chạy) |

Mã băm SHA-256 của `.jtl`, lấy trước và sau khi phân tích, giống nhau:

```
fd6cf1d4ef303231003687f2f7fcb32ed517338cae7a78a879159cd2b3ece4b9  results/23120031_Load_20261201.jtl
```

Nội dung `meta.json`:

```json
{"plan": "23120031_Load_20261201", "jmeter_args": "", "accounts": 3500, "heap": "2g",
 "started": "2026-12-01T16:16:51+07:00", "ended": "2026-12-01T16:23:59+07:00", "wall_s": 428,
 "node_pid": 16661, "node_alive_after": true, "orders_in_db_after": 35520,
 "jmeter_log_errors": 0, "jmeter_oom": 0,
 "mem_avail_before_mb": 11348, "listen_overflows": 0, "syn_retrans": 0,
 "thermal_throttle_events": "709",
 "power_profile": "balanced", "ac_online": "1",
 "governor": "powersave",
 "epp": "balance_performance",
 "no_turbo": "0", "hostname": "home"}
```

| Trường | Giá trị | Ý nghĩa |
|---|---|---|
| `started`, `ended`, `wall_s` | 16:16:51, 16:23:59, 428 giây | Thời gian của tiến trình JMeter, gồm cả khởi động JVM và sinh HTML report sau khi test kết thúc |
| `accounts`, `heap` | 3500, 2g | Số tài khoản đã seed, heap của JMeter |
| `node_alive_after` | true | Backend còn sống sau khi chạy |
| `orders_in_db_after` | 35520 | Số đơn hàng đọc từ `GET /api/admin/orders` ngay sau khi chạy |
| `jmeter_log_errors`, `jmeter_oom` | 0, 0 | Log của JMeter không có dòng `ERROR`, không có `OutOfMemoryError` |
| `mem_avail_before_mb` | 11348 | RAM khả dụng trước khi chạy |
| `listen_overflows`, `syn_retrans` | 0, 0 | Hàng chờ nhận kết nối không tràn lần nào; không gói SYN nào phải gửi lại |
| `thermal_throttle_events` | 709 | Số lần CPU bị hạ xung do nhiệt trong lúc tiến trình JMeter chạy (xem mục 6) |
| `power_profile`, `ac_online`, `governor`, `epp`, `no_turbo` | balanced, 1, powersave, balance_performance, 0 | Chế độ nguồn, giống đợt dò điểm gãy |
| `hostname` | home | |

## 2. Hình dạng tải thực tế

Lệnh, với lịch ở quy mô đầy đủ:

```
python3 scripts/load_shape.py results/23120031_Load_20261201.jtl \
  --jmeter-log results/23120031_Load_20261201.jmeter.log \
  --group "Luồng chính:0:120:420:1000" --group "Đăng nhập sai:0:1:420:2"
```

Số thread lấy từ cột `grpThreads` và `allThreads` của `.jtl`; mốc 0 là dòng `Running the test!` của log (16:16:52,208). Cách đọc mô tả ở [báo cáo plan Load, mục 3.1](05_plan_load.md).

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Luồng chính           1000                   0.2                  120.1                417.5
  Đăng nhập sai            2                   1.3                    1.8                419.7

Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |    Luồng chính |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |        81 / 83 |          2 / 2 |             85 |            83 |         83 |     17.5 |
      10-20 |      165 / 166 |          2 / 2 |            168 |           167 |        167 |     60.1 |
      40-50 |      415 / 416 |          2 / 2 |            418 |           417 |        417 |    184.3 |
      50-60 |      499 / 500 |          2 / 2 |            502 |           501 |        501 |    224.5 |
    100-110 |      915 / 916 |          2 / 2 |            918 |           917 |        917 |    434.7 |
    110-120 |     999 / 1000 |          2 / 2 |           1002 |          1001 |       1001 |    472.1 |
    120-130 |    1000 / 1000 |          2 / 2 |           1002 |          1002 |       1002 |    503.1 |
    130-140 |    1000 / 1000 |          2 / 2 |           1002 |          1002 |       1002 |    503.8 |
    260-270 |    1000 / 1000 |          2 / 2 |           1002 |          1002 |       1002 |    497.2 |
    270-280 |    1000 / 1000 |          2 / 2 |           1002 |          1002 |       1002 |    501.4 |
    400-410 |    1000 / 1000 |          2 / 2 |           1002 |          1002 |       1002 |    499.9 |
    410-420 |    1000 / 1000 |          2 / 2 |           1002 |          1002 |       1002 |    502.1 |
    420-430 |        426 / 0 |          0 / 0 |              0 |           426 |        426 |     43.0 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

(Lược bớt các dòng giữa; bảng đầy đủ 43 dòng ở `results/23120031_Load_20261201.hinh_dang.txt`.)

- **Ramp-up đúng lịch ở quy mô thật:** thread thứ 1000 khởi động ở giây 120,1 (lịch: 119,9). Số thread đo được bám sát lịch ở mọi khoảng 10 giây, lệch nhiều nhất 2 thread.
- **Giữ đủ 1000 thread** (1002 kể cả nhánh đăng nhập sai) từ giây 120 tới giây 420.
- **Dừng đúng lúc:** thread đầu tiên kết thúc ở giây 417,5; mẫu cuối cùng bắt đầu ở giây 421,3. Có 430 mẫu bắt đầu trong 1,3 giây sau giây 420, là các thread hoàn tất bước đang dở. 430 mẫu này nằm ngoài cửa sổ "giữ tải" ở mục 3 nhưng có mặt trong số liệu "cả lượt".
- **Rủi ro nêu ở báo cáo plan đã được giải tỏa:** JMeter khởi động kịp 1000 thread trong 120 giây.

## 3. Số liệu theo sampler

Lệnh:

```
python3 scripts/analyze_run.py results/23120031_Load_20261201 --window "Ramp-up:0:120" --window "Giữ tải:120:420"
```

Cách tính: một mẫu thuộc cửa sổ nếu nó bắt đầu trong cửa sổ đó; percentile theo nearest-rank trên cột `elapsed`, tính cả mẫu lỗi; tỉ lệ lỗi tính trên số mẫu của chính sampler. Thời gian tính bằng ms.

### 3.1 Giai đoạn giữ tải (giây 120–420, 300 giây, 1000 VU)

Đây là số liệu chính của kịch bản.

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 29925 | 99.8 | 5.3 | 3 | 13 | 23 | 39 | 70 | 0 | 0.00 | 200: 29925 |
| 02 GET /api/products?search= | 29937 | 99.8 | 4.4 | 2 | 11 | 21 | 36 | 58 | 0 | 0.00 | 200: 29937 |
| 03 GET /api/products/{id} | 29953 | 99.8 | 4.5 | 2 | 12 | 22 | 37 | 60 | 0 | 0.00 | 200: 29953 |
| 04 POST /api/cart | 29937 | 99.8 | 1.4 | 1 | 3 | 5 | 12 | 32 | 0 | 0.00 | 200: 29937 |
| 05 POST /api/checkout | 29931 | 99.8 | 7.8 | 5 | 17 | 28 | 39 | 70 | 0 | 0.00 | 200: 29931 |
| 01x POST /api/login (sai mật khẩu) | 303 | 1.0 | 5.3 | 2 | 17 | 24 | 42 | 52 | 0 | 0.00 | 401: 29, 403: 274 |

- **Throughput:** 149 683 mẫu của năm bước trong 300 giây, tức **498,9 request/giây**, hay 99,75 vòng workflow mỗi giây. Mỗi bước nhận 99,8 request/giây.
- **Tỉ lệ lỗi: 0% ở cả năm bước** và ở nhánh đăng nhập sai. Không có mẫu lỗi nào để phân loại.
- **Bước chậm nhất là checkout:** trung vị 5 ms, p95 28 ms, p99 39 ms. Login đứng thứ hai (p95 23 ms). Cart nhanh nhất (p95 5 ms).
- **Không sampler nào có mẫu vượt 70 ms.**
- **Throughput ổn định suốt 300 giây.** Tính theo từng khoảng 30 giây, mười giá trị nằm trong khoảng 496,6–502,2 request/giây.

### 3.2 Cả lượt chạy (gồm cả ramp-up)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 36303 | 86.2 | 5.2 | 3 | 13 | 23 | 38 | 71 | 0 | 0.00 | 200: 36303 |
| 02 GET /api/products?search= | 36109 | 85.7 | 4.3 | 2 | 11 | 20 | 36 | 67 | 0 | 0.00 | 200: 36109 |
| 03 GET /api/products/{id} | 35909 | 85.2 | 4.4 | 2 | 11 | 21 | 36 | 65 | 0 | 0.00 | 200: 35909 |
| 04 POST /api/cart | 35710 | 84.8 | 1.4 | 1 | 2 | 4 | 12 | 36 | 0 | 0.00 | 200: 35710 |
| 05 POST /api/checkout | 35520 | 84.3 | 7.9 | 5 | 17 | 28 | 38 | 70 | 0 | 0.00 | 200: 35520 |
| 01x POST /api/login (sai mật khẩu) | 428 | 1.0 | 4.9 | 2 | 11 | 19 | 35 | 52 | 0 | 0.00 | 401: 69, 403: 359 |

Giai đoạn ramp-up (giây 0–120): 29 438 mẫu của năm bước, 0 lỗi, p95 lớn nhất 27 ms (checkout). Bảng đầy đủ của giai đoạn này ở `results/23120031_Load_20261201.so_lieu.md`.

### 3.3 Nhánh đăng nhập sai

428 mẫu trong cả lượt: 69 lần nhận 401 và 359 lần nhận 403, tất cả `success=true`.

Con số 69 khớp với hành vi khóa đã khảo sát: 20 tài khoản, mỗi tài khoản nhận 401 ở hai lần sai đầu (40 lần), rồi bị khóa 180 giây; khi hết khóa, lần sai kế tiếp lại nhận 401 và khóa lại (29 lần trong phần còn lại của lượt chạy). Mọi lần khác trong lúc đang khóa nhận 403.

### 3.4 Đối chiếu với HTML report

`reports/23120031_Load_20261201/statistics.json` do JMeter sinh, cho cả lượt chạy:

| Sampler | Mẫu | Lỗi | TB | Trung vị | p90 | p95 | p99 | Max |
|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 36303 | 0 | 5,25 | 3 | 12 | 22 | 39 | 71 |
| 02 GET /api/products?search= | 36109 | 0 | 4,28 | 2 | 10 | 20 | 36 | 67 |
| 03 GET /api/products/{id} | 35909 | 0 | 4,39 | 2 | 11 | 21 | 37 | 65 |
| 04 POST /api/cart | 35710 | 0 | 1,42 | 1 | 3 | 4 | 12 | 36 |
| 05 POST /api/checkout | 35520 | 0 | 7,87 | 5 | 16 | 28 | 39 | 70 |
| 01x POST /api/login (sai mật khẩu) | 428 | 0 | 4,92 | 2 | 11 | 20 | 40 | 52 |
| Total | 179979 | 0 | 4,64 | 2 | 6 | 8 | 13 | 71 |

- **Số mẫu, số lỗi, trung bình, trung vị và giá trị lớn nhất trùng khớp** với bảng ở mục 3.2.
- **Percentile của năm bước trong workflow lệch nhau nhiều nhất 1 ms** (ví dụ p95 của login: 22 trong HTML report, 23 theo script). Nguyên nhân, xác định ở [báo cáo Stress, mục 3.5](09_ket_qua_stress.md): HTML report tính percentile trên 20 000 mẫu gần nhất của mỗi sampler chứ không trên cả lượt. Với lượt Load, tải ổn định nên hai cách tính gần như trùng nhau. Riêng nhánh đăng nhập sai lệch nhiều hơn ở p99 (40 so với 35): nhánh này chỉ có 428 mẫu, nên chỉ 4–5 mẫu nằm trên mốc p99 và kết quả phụ thuộc mạnh vào cách nội suy.
- **Throughput trong HTML report (429,4 request/giây cho Total) là của cả lượt, gồm ramp-up**, nên thấp hơn 498,9 của giai đoạn giữ tải.

### 3.5 Report view của plan: Aggregate Report

Listener của plan Load là Aggregate Report. Ảnh dưới do sinh viên chụp trong giao diện JMeter 5.6.3 lúc 18:10 ngày 01/12/2026: mở plan, nạp file `.jtl` chính thức vào listener qua ô Filename. Không có test nào được chạy trong GUI (đồng hồ chạy ở góc phải hiện `00:00:00`, bộ đếm thread `0/0`), và plan được đóng mà không lưu; `git status` xác nhận các file `.jmx` không đổi.

![Aggregate Report của lượt Load, nạp từ file .jtl chính thức](../evidence/load/04_aggregate_report_gui.png)

Số trong ảnh so với số tính từ `.jtl` (mục 3.2, cả lượt):

| Sampler | Mẫu (ảnh / script) | Median | 90% Line | 95% Line | 99% Line | Maximum | Error % |
|---|---|---|---|---|---|---|---|
| 01 login | 36303 / 36303 | 3 / 3 | 13 / 13 | 23 / 23 | 38 / 38 | 71 / 71 | 0,00% / 0 lỗi |
| 02 search | 36109 / 36109 | 2 / 2 | 11 / 11 | 20 / 20 | 36 / 36 | 67 / 67 | 0,00% / 0 lỗi |
| 03 detail | 35909 / 35909 | 2 / 2 | 11 / 11 | 21 / 21 | 36 / 36 | 65 / 65 | 0,00% / 0 lỗi |
| 04 cart | 35710 / 35710 | 1 / 1 | 2 / 2 | 4 / 4 | 12 / 12 | 36 / 36 | 0,00% / 0 lỗi |
| 05 checkout | 35520 / 35520 | 5 / 5 | 17 / 17 | 28 / 28 | 38 / 38 | 70 / 70 | 0,00% / 0 lỗi |
| 01x login sai | 428 / 428 | 2 / 2 | 11 / 11 | 19 / 19 | 35 / 35 | 52 / 52 | 0,00% / 0 lỗi |

- **Mọi ô ở bảng trên trùng khớp.** Percentile của Aggregate Report trong GUI bằng đúng kết quả nearest-rank của script, khác với HTML report vốn lệch 1 ms ở vài ô (mục 3.4).
- **Cột Average trong ảnh là số nguyên** (5, 4, 4, 1, 7, 4): JMeter bỏ phần thập phân. Script cho 5,2 / 4,3 / 4,4 / 1,4 / 7,9 / 4,9.

**Cách đọc cột Throughput:**

- **429,4/sec ở dòng TOTAL là trung bình của cả lượt chạy, gồm cả 120 giây ramp-up** khi số người dùng còn đang tăng từ 0. Nó bằng 179 979 mẫu chia cho khoảng thời gian từ mẫu đầu tới mẫu cuối (khoảng 419 giây).
- **Con số mô tả mức tải 1000 VU là 498,9 request/giây** của giai đoạn giữ tải (mục 3.1), không phải 429,4. Lấy 429,4 làm "throughput ở 1000 VU" là đánh giá thấp hệ thống khoảng 14%.
- **Throughput từng sampler trong ảnh (86,2–86,6/sec) cao hơn bảng ở mục 3.2 (84,3–86,2) một chút.** JMeter chia số mẫu của mỗi sampler cho khoảng thời gian riêng của sampler đó; script chia cho độ dài cả lượt (421 giây). Cả hai đều là trung bình cả lượt, và cả hai đều thấp hơn 99,8 của giai đoạn giữ tải.
- Dòng TOTAL gộp cả 428 mẫu của nhánh đăng nhập sai.

## 4. Đơn hàng trong DB

| | Số lượng |
|---|---|
| Mẫu checkout thành công trong `.jtl` (cả lượt) | 35 520 |
| Đơn hàng trong DB sau khi chạy (`orders_in_db_after`) | 35 520 |
| Chênh lệch | 0 |

Backend được reset ngay trước lượt chạy, nên cả 35 520 đơn đều do lượt này tạo. Mỗi request checkout mà JMeter ghi nhận thành công đều tạo đúng một đơn.

## 5. Máy sinh tải

| Cửa sổ | Thread luồng chính có mẫu | Số quãng nghỉ | Quãng nghỉ TB | p95 | Max | Login có `Connect` ≥ 900 ms | Login sau kết nối: trung vị / p95 |
|---|---|---|---|---|---|---|---|
| Ramp-up | 980 | 28 458 | 1992 ms | 2895 ms | 3000 ms | 0 | 2 / 19 ms |
| Giữ tải | 1000 | 148 683 | 1999 ms | 2902 ms | 3007 ms | 0 | 2 / 23 ms |

- **JMeter gửi đúng nhịp:** quãng nghỉ thực tế trung bình 1999 ms so với cấu hình trung bình 2000 ms, dài nhất vượt cấu hình 7 ms.
- **Không có dấu hiệu nghẽn ở khâu kết nối:** không mẫu login nào mất từ 900 ms trở lên để mở kết nối, và hai bộ đếm của nhân Linux đều bằng 0.
- **JMeter còn dư tài nguyên:** trong giai đoạn giữ tải `java` dùng trung bình 18,9% một lõi, RSS lớn nhất 1860 MB. Có 31 lần GC dừng, lần lâu nhất 22 ms.

## 6. Tài nguyên

| Cửa sổ | CPU `node` TB / max (% một lõi) | CPU luồng chính `node` TB / max | CPU `java` TB / max | CPU máy bận TB / max (% của 8 lõi) | iowait TB / max | RSS `node` đầu → cuối (MB) | Ghi đĩa `node` TB (kB/giây) | RAM khả dụng min (MB) | Xung nhịp TB (MHz) | Nhiệt độ max (°C) | CPU tiến trình khác TB / max (% một lõi) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Ramp-up | 31,2 / 52 | 22,9 / 38 | 35,6 / 426 | 12,7 / 54,2 | 1,9 / 6,2 | 108 → 112 | 2084 | 9921 | 1689 | 89 | 33 / 242 |
| Giữ tải | 47,4 / 59 | 34,8 / 42 | 18,9 / 33 | 11,7 / 33,7 | 3,4 / 6,6 | 112 → 153 | 4326 | 8695 | 1857 | 87 | 27 / 209 |

- **Backend còn dư địa:** luồng chính của `node` dùng trung bình 34,8% một lõi, cao nhất 42%. Máy bận trung bình 11,7% của 8 lõi. Đỉnh 426% của `java` nằm ở vài giây đầu, lúc JVM khởi động.
- **RSS của `node` tăng từ 112 lên 153 MB trong 300 giây giữ tải** và không giảm lại. Theo từng phút: 112 → 125 → 126 → 130 → 143 → 153 MB. Năm phút là chưa đủ để nói đây là rò rỉ bộ nhớ hay chỉ là bộ nhớ chưa được thu hồi; bài soak 15 phút sẽ trả lời.
- **Máy có một tiến trình khác chiếm CPU** trung bình khoảng 0,27 lõi trong giai đoạn giữ tải, có lúc lên 2,1 lõi. Ở mức tải này kết quả không cho thấy bị ảnh hưởng: throughput ổn định và không có đỉnh thời gian đáp ứng nào vượt 70 ms.
- **Hạ xung do nhiệt:** `monitor.csv` ghi 411 lần trong 421 giây của test (291 lần trong ramp-up, 116 lần trong giữ tải), nhiệt độ cao nhất 89 °C. Con số 709 trong `meta.json` lớn hơn vì nó tính cả khoảng JMeter sinh HTML report sau khi test kết thúc (302 lần trong phút đó). Bộ đếm này cũng tăng trong các lượt chạy rất nhẹ ([báo cáo plan Load, mục 5](05_plan_load.md)), nên chưa thể dùng nó để kết luận CPU có bị chậm lại hay không.

## 7. So với đợt dò điểm gãy

Mức gần nhất đã dò là 950 VU (ngày 30/11, giữ 120 giây, 1000 tài khoản):

| | Dò 950 VU | Load 1000 VU (giữ tải) |
|---|---|---|
| Request/giây | 473,9 | 498,9 |
| Request/giây mỗi VU | 0,499 | 0,499 |
| p95 login / checkout | 25 / 29 ms | 23 / 28 ms |
| p99 login / checkout | 39 / 39 ms | 39 / 39 ms |
| Lỗi | 0 | 0 |
| CPU luồng chính `node` TB | 32,7% | 34,8% |

Hai lượt chạy cách nhau một ngày, sau một lần khởi động lại máy, cho kết quả nhất quán. Mức 1000 VU bằng khoảng 55% mức ổn định cao nhất đo được (1800 VU), và kịch bản Load xác nhận hệ thống hoạt động bình thường ở mức đó trong 5 phút liên tục.

## 8. Ảnh chụp màn hình

Do sinh viên tự chụp trong lúc chạy. Mỗi ảnh có terminal chạy JMeter và `htop` lọc theo `server.js` trong cùng khung hình.

| Ảnh | Thời điểm | Nội dung |
|---|---|---|
| [`01_16-19-11_vua_len_du_1000VU.png`](../evidence/load/01_16-19-11_vua_len_du_1000VU.png) | 16:19:11, giây 139 | JMeter báo `Active: 1002`; `htop` cho thấy `node server.js` (PID 16661) dùng 38,9% CPU, RES 124M |
| [`02_16-23-25_giu_tai.png`](../evidence/load/02_16-23-25_giu_tai.png) | 16:23:25, giây 393 | Các dòng `summary +` quanh 499 request/giây, `Err: 0`; `node server.js` dùng 42,0% CPU, RES 152M |
| [`03_16-24-11_sau_khi_xong.png`](../evidence/load/03_16-24-11_sau_khi_xong.png) | 16:24:11, sau khi xong | Dòng `summary = 179979 in 00:07:01 = 427.4/s ... Err: 0 (0.00%)`, nội dung `meta.json`, và dòng `xong 23120031_Load_20261201` |

Số liệu trên ảnh khớp với file ghi tài nguyên: PID 16661 trùng `node_pid` trong `meta.json`, và RES 124M rồi 152M trùng với đường tăng RSS ở mục 6.

Một ảnh thứ tư chụp lúc 16:24:36 gần như trùng với ảnh thứ ba nên không được đưa vào.

## 9. Giới hạn và việc còn lại

| Nội dung | Tình trạng |
|---|---|
| Report view "Aggregate Report" của plan | Đã có (mục 3.5), chụp trong GUI bằng cách nạp `.jtl` chính thức, không chạy lại test |
| Chỉ một lượt chạy | Không có lượt thứ hai để ước lượng dao động giữa các lần chạy; so sánh ở mục 7 là với một mức khác (950 VU) của đợt dò |
| JMeter và backend chạy chung một máy | Hai tiến trình chia nhau CPU, bộ nhớ đệm và nhiệt. Số đo là của cấu hình này, không phải của backend chạy riêng |
| Thời gian đáp ứng đo qua localhost | Không có độ trễ mạng; người dùng thật sẽ thấy thời gian dài hơn |
| RSS của backend tăng | Chưa kết luận (mục 6) |
| Think-time 1–3 giây và danh mục 205 sản phẩm | Kết quả chỉ đúng cho cấu hình này |
