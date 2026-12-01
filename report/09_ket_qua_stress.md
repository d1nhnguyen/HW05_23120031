# Kết quả Stress test

- **Plan:** [`test-plans/23120031_Stress_20261201.jmx`](../test-plans/23120031_Stress_20261201.jmx), thiết kế ở [báo cáo plan Stress](06_plan_stress.md).
- **Lượt chạy:** chính thức, một lần duy nhất, 16:35:14–16:47:18 ngày 01/12/2026, do sinh viên tự chạy trên terminal.
- **Kết quả ngắn:** 650 055 mẫu, 30 lỗi. Bốn bậc đầu (1000 tới 2200 VU) chạy sạch. **Hệ thống gãy ở bậc 5 (2600 VU)** theo tiêu chí p95 ≥ 1 giây, và sụp hẳn ở bậc 6 (3000 VU), nơi throughput giảm 10% dù số người dùng tăng 15%. Backend không chết và không trả mã lỗi 5xx nào.
- **File `.jtl` là bản thô nguyên vẹn** do JMeter ghi (86,8 MB); không bị sửa, lọc hay cắt. Lượt chạy không bị lặp lại.

## 1. Lượt chạy

Lệnh, đúng như trong [báo cáo plan Stress](06_plan_stress.md), không có `FORCE=1`:

```
REPORT_DIR=reports/23120031_Stress_20261201 MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Stress_20261201 results/23120031_Stress_20261201
```

| File | Nội dung |
|---|---|
| [`results/23120031_Stress_20261201.jtl`](../results/23120031_Stress_20261201.jtl) | Log thô, 650 055 mẫu, 86 827 011 byte |
| [`reports/23120031_Stress_20261201/`](../reports/23120031_Stress_20261201/index.html) | HTML report do JMeter sinh (xem lưu ý ở mục 3.5) |
| `results/23120031_Stress_20261201.console.log`, `.jmeter.log`, `.gc.log`, `.backend.log` | Log của JMeter và của backend |
| `results/23120031_Stress_20261201.monitor.csv` | Tài nguyên mỗi giây |
| `results/23120031_Stress_20261201.meta.json` | Thông tin lượt chạy |
| `results/23120031_Stress_20261201.hinh_dang.txt`, `.so_lieu.md`, `.so_lieu.json` | Kết quả của hai script phân tích (sinh sau khi chạy) |

File `.jtl` nhỏ hơn 95 MB nên được commit ở dạng thô. Mã băm SHA-256, lấy trước và sau khi phân tích, giống nhau:

```
b99c1a849e2e2d31800deeca99f88dc2d7c5c56f7ccc1ac8ee9b8182a8cf8ddc  results/23120031_Stress_20261201.jtl
```

Nội dung `meta.json`:

```json
{"plan": "23120031_Stress_20261201", "jmeter_args": "", "accounts": 3500, "heap": "2g",
 "started": "2026-12-01T16:35:13+07:00", "ended": "2026-12-01T16:47:34+07:00", "wall_s": 741,
 "node_pid": 23293, "node_alive_after": true, "orders_in_db_after": 129495,
 "jmeter_log_errors": 0, "jmeter_oom": 0,
 "mem_avail_before_mb": 11350, "listen_overflows": 27405, "syn_retrans": 23482,
 "thermal_throttle_events": "3462",
 "power_profile": "balanced", "ac_online": "1",
 "governor": "powersave",
 "epp": "balance_performance",
 "no_turbo": "0", "hostname": "home"}
```

| Trường | Giá trị | Ý nghĩa |
|---|---|---|
| `started`, `ended`, `wall_s` | 16:35:13, 16:47:34, 741 giây | Thời gian của tiến trình JMeter, gồm cả khởi động JVM và sinh HTML report |
| `accounts`, `heap` | 3500, 2g | Số tài khoản đã seed, heap của JMeter |
| `node_alive_after` | true | Backend còn sống sau khi chạy |
| `orders_in_db_after` | 129495 | Số đơn hàng đọc từ `GET /api/admin/orders` ngay sau khi chạy |
| `jmeter_log_errors`, `jmeter_oom` | 0, 0 | Log của JMeter không có dòng `ERROR`, không có `OutOfMemoryError` |
| `mem_avail_before_mb` | 11350 | RAM khả dụng trước khi chạy |
| `listen_overflows`, `syn_retrans` | 27405, 23482 | Số lần hàng chờ nhận kết nối của máy chủ bị tràn, và số gói SYN phải gửi lại, trong lượt chạy |
| `thermal_throttle_events` | 3462 | Số lần CPU bị hạ xung do nhiệt trong lúc tiến trình JMeter chạy (mục 7) |
| `power_profile`, `ac_online`, `governor`, `epp`, `no_turbo` | balanced, 1, powersave, balance_performance, 0 | Chế độ nguồn, giống đợt dò và lượt Load |
| `hostname` | home | |

## 2. Hình dạng tải thực tế

```
python3 scripts/load_shape.py results/23120031_Stress_20261201.jtl \
  --jmeter-log results/23120031_Stress_20261201.jmeter.log \
  --group "Bậc 1:0:30:720:1000" --group "Bậc 2:120:30:600:400" --group "Bậc 3:240:30:480:400" \
  --group "Bậc 4:360:30:360:400" --group "Bậc 5:480:30:240:400" --group "Bậc 6:600:30:120:400" \
  --group "Đăng nhập sai:0:1:720:2"
```

Mốc 0 là dòng `Running the test!` của log (16:35:14,835).

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Bậc 1                 1000                   0.3                   30.2                717.9
  Bậc 2                  400                 121.2                  151.2                718.4
  Bậc 3                  400                 241.5                  271.4                719.4
  Bậc 4                  400                 361.9                  391.8                719.4
  Bậc 5                  400                 482.2                  512.2                719.4
  Bậc 6                  400                 602.5                  632.4                720.5
  Đăng nhập sai            2                   2.7                    3.2                722.4
```

| Bậc | Lịch bắt đầu (giây) | Thread đầu khởi động | Trễ | Thread cuối khởi động | Thời gian lên đủ | `grpThreads` lớn nhất |
|---|---|---|---|---|---|---|
| 1 | 0 | 0,3 | 0,3 | 30,2 | 29,9 giây | 1000 |
| 2 | 120 | 121,2 | 1,2 | 151,2 | 30,0 giây | 400 |
| 3 | 240 | 241,5 | 1,5 | 271,4 | 29,9 giây | 400 |
| 4 | 360 | 361,9 | 1,9 | 391,8 | 29,9 giây | 400 |
| 5 | 480 | 482,2 | 2,2 | 512,2 | 30,0 giây | 400 |
| 6 | 600 | 602,5 | 2,5 | 632,4 | 29,9 giây | 400 |

**Hình dạng tải đúng về số thread và độ dài ramp-up, nhưng các bậc 2–6 bắt đầu trễ 1,2 tới 2,5 giây so với lịch.**

- **Script kiểm báo 12 khoảng 10 giây lệch** với dung sai đã khai (2 thread, 1 giây). Cả 12 khoảng đều nằm trong lúc ramp-up của bậc 3, 4, 5 và 6 (ba khoảng mỗi bậc). Ở 11 khoảng, số thread đo được thấp hơn lịch 18–32 thread vì nhóm bắt đầu trễ; ở khoảng còn lại (giây 600–610) nó cao hơn lịch 28 thread. Với dung sai thời gian nới lên 3 giây, chỉ còn khoảng 600–610 bị báo lệch (xem dưới).
- **Độ trễ tăng dần theo từng bậc** (1,2 → 2,5 giây). Lượt thu nhỏ không có hiện tượng này (trễ 0,2–0,5 giây), nên đây là hệ quả của quy mô thật: JMeter mất thêm thời gian để chuẩn bị các nhóm thread lớn.
- **Mỗi bậc vẫn lên đủ 400 thread trong 30 giây** và giữ nguyên tới hết lượt; tổng đạt 1002, 1402, 1802, 2202, 2602, 3002 (kể cả 2 thread đăng nhập sai).
- **Hệ quả cho các cửa sổ "giữ tải" ở mục 3:** mỗi cửa sổ bắt đầu ở giây thứ 30 của bậc, nên 1,2–2,5 giây đầu của cửa sổ vẫn còn tối đa khoảng 30 thread chưa khởi động. Ảnh hưởng tới số liệu của cửa sổ 90 giây là nhỏ, nhưng có.
- **Khoảng lệch còn lại (giây 600–610, bậc 6: đo được 160, lịch 132)** không phải do JMeter khởi động sớm. Cột `grpThreads` được ghi lúc mẫu **kết thúc**; ở giai đoạn này một mẫu login kéo dài tới 5–6 giây, nên giá trị ghi lại là của vài giây sau đó. Khi thời gian đáp ứng lên hàng giây, cách đọc số thread từ `.jtl` kém chính xác đi.
- **Dừng:** thread đầu tiên kết thúc ở giây 717,9; mẫu cuối cùng kết thúc ở giây 723,4. Có 746 mẫu bắt đầu sau giây 720.

## 3. Số liệu theo từng bậc

```
python3 scripts/analyze_run.py results/23120031_Stress_20261201 --series 15 \
  --window "Bậc 1 giữ (1000 VU):30:120"  --window "Bậc 2 giữ (1400 VU):150:240" \
  --window "Bậc 3 giữ (1800 VU):270:360" --window "Bậc 4 giữ (2200 VU):390:480" \
  --window "Bậc 5 giữ (2600 VU):510:600" --window "Bậc 6 giữ (3000 VU):630:720"
```

Mỗi cửa sổ là 90 giây giữ tải của một bậc. Một mẫu thuộc cửa sổ nếu nó bắt đầu trong cửa sổ; percentile theo nearest-rank trên cột `elapsed`, tính cả mẫu lỗi; tỉ lệ lỗi tính trên số mẫu của chính sampler. Thời gian tính bằng ms. Bảng đầy đủ từng bậc (gồm trung bình, p90, max, mã trả về) ở `results/23120031_Stress_20261201.so_lieu.md`.

### 3.1 Throughput

| Bậc | VU | Mẫu của 5 bước | Request/giây | Request/giây mỗi VU | Thay đổi so với bậc trước | VU tăng |
|---|---|---|---|---|---|---|
| 1 | 1000 | 44 937 | 499,3 | 0,499 | – | – |
| 2 | 1400 | 62 923 | 699,1 | 0,499 | +40,0% | +40,0% |
| 3 | 1800 | 80 912 | 899,0 | 0,499 | +28,6% | +28,6% |
| 4 | 2200 | 98 626 | 1095,8 | 0,498 | +21,9% | +22,2% |
| 5 | 2600 | 114 255 | 1269,5 | 0,488 | +15,8% | +18,2% |
| 6 | 3000 | 102 497 | 1138,9 | 0,380 | **−10,3%** | +15,4% |

Throughput theo từng sampler (request/giây):

| Bậc | 01 login | 02 search | 03 detail | 04 cart | 05 checkout | 01x login sai |
|---|---|---|---|---|---|---|
| 1 (1000 VU) | 99,8 | 100,1 | 100,1 | 99,9 | 99,5 | 1,0 |
| 2 (1400 VU) | 139,7 | 139,8 | 140,1 | 140,1 | 139,4 | 1,0 |
| 3 (1800 VU) | 179,9 | 179,8 | 179,6 | 179,8 | 179,9 | 1,0 |
| 4 (2200 VU) | 219,6 | 219,1 | 219,0 | 219,2 | 218,9 | 1,0 |
| 5 (2600 VU) | 256,5 | 249,8 | 252,6 | 254,6 | 255,9 | 1,0 |
| 6 (3000 VU) | 215,9 | 223,0 | 233,8 | 233,8 | 232,4 | 0,6 |

Throughput cao nhất đạt được là **1269,5 request/giây ở bậc 5**. Ở bậc 6, thêm 400 người dùng làm throughput giảm còn 1138,9.

### 3.2 p95 theo sampler (ms)

| Bậc | 01 login | 02 search | 03 detail | 04 cart | 05 checkout | 01x login sai |
|---|---|---|---|---|---|---|
| 1 (1000 VU) | 19 | 16 | 18 | 3 | 26 | 27 |
| 2 (1400 VU) | 23 | 19 | 21 | 4 | 24 | 19 |
| 3 (1800 VU) | 18 | 12 | 14 | 6 | 15 | 25 |
| 4 (2200 VU) | 41 | 20 | 22 | 9 | 23 | 52 |
| 5 (2600 VU) | **1033** | 46 | 50 | 20 | 55 | 648 |
| 6 (3000 VU) | **4933** | 50 | 74 | 588 | **2757** | 5421 |

### 3.3 p99 theo sampler (ms)

| Bậc | 01 login | 02 search | 03 detail | 04 cart | 05 checkout | 01x login sai |
|---|---|---|---|---|---|---|
| 1 (1000 VU) | 36 | 31 | 33 | 10 | 36 | 44 |
| 2 (1400 VU) | 41 | 37 | 38 | 12 | 38 | 36 |
| 3 (1800 VU) | 99 | 33 | 36 | 14 | 37 | 257 |
| 4 (2200 VU) | 92 | 33 | 35 | 15 | 35 | 72 |
| 5 (2600 VU) | 3549 | 106 | 110 | 42 | 118 | 3413 |
| 6 (3000 VU) | 5535 | 1778 | 2202 | 981 | 3014 | 5804 |

Trung vị (ms), để thấy phần lớn request ra sao:

| Bậc | 01 login | 02 search | 03 detail | 04 cart | 05 checkout | 01x login sai |
|---|---|---|---|---|---|---|
| 1 (1000 VU) | 2 | 1 | 1 | 1 | 4 | 2 |
| 2 (1400 VU) | 2 | 1 | 1 | 1 | 4 | 2 |
| 3 (1800 VU) | 2 | 2 | 2 | 1 | 4 | 3 |
| 4 (2200 VU) | 5 | 4 | 4 | 1 | 6 | 5 |
| 5 (2600 VU) | 37 | 11 | 12 | 5 | 15 | 30 |
| 6 (3000 VU) | 1323 | 1 | 1 | 6 | 1484 | 12 |

- **Bậc 1–3:** p95 của mọi bước dưới 30 ms.
- **Bậc 4 (2200 VU):** login nhích lên (p95 41 ms, p99 92 ms), các bước khác gần như không đổi.
- **Bậc 5 (2600 VU):** login vượt 1 giây ở p95 (1033 ms) và 3,5 giây ở p99. Bốn bước còn lại chậm đi nhưng p95 vẫn dưới 60 ms.
- **Bậc 6 (3000 VU):** login và checkout có trung vị trên 1,3 giây. Search và detail giữ trung vị 1 ms nhưng p99 lên 1,8–2,2 giây; cart có p95 588 ms.

### 3.4 Tỉ lệ lỗi và loại lỗi

Số lỗi / số mẫu của chính sampler trong cửa sổ giữ tải:

| Bậc | 01 login | 02 search | 03 detail | 04 cart | 05 checkout | 01x login sai |
|---|---|---|---|---|---|---|
| 1 (1000 VU) | 0 / 8982 | 0 / 9008 | 0 / 9008 | 0 / 8987 | 0 / 8952 | 0 / 86 |
| 2 (1400 VU) | 0 / 12570 | 0 / 12586 | 0 / 12612 | 0 / 12606 | 0 / 12549 | 0 / 89 |
| 3 (1800 VU) | 0 / 16192 | 0 / 16181 | 0 / 16168 | 0 / 16180 | 0 / 16191 | 0 / 92 |
| 4 (2200 VU) | 0 / 19765 | 0 / 19723 | 0 / 19710 | 0 / 19727 | 0 / 19701 | 0 / 94 |
| 5 (2600 VU) | 0 / 23088 | 0 / 22486 | 0 / 22736 | 0 / 22916 | 0 / 23029 | 0 / 91 |
| 6 (3000 VU) | **28 / 19435 (0,14%)** | 0 / 20067 | 0 / 21043 | 0 / 21038 | 0 / 20914 | 0 / 55 |

Cả lượt chạy có **30 lỗi, tất cả cùng một loại và cùng ở bước login:**

| Loại lỗi | Sampler | Số mẫu | Thời điểm | Đặc điểm |
|---|---|---|---|---|
| `org.apache.http.conn.ConnectTimeoutException` | 01 login | 30 | 2 mẫu ở giây 600–630 (lúc bậc 6 đang ramp-up), 20 mẫu ở giây 630–660, 8 mẫu ở giây 690–720 | Không mở được kết nối TCP trong 5 giây (`connect timeout` đặt trong fragment). Cả 30 mẫu có `elapsed` 5005–5006 ms |

- **Đây là lỗi ở phía kết nối, không phải lỗi do backend trả về.** Không có mã 4xx hay 5xx nào ngoài 401 và 403 mong đợi của nhánh đăng nhập sai.
- **30 lỗi rải trên cả sáu Thread Group** (bậc 1: 12, bậc 2: 3, bậc 3: 5, bậc 4: 3, bậc 5: 4, bậc 6: 3): người dùng đã ở trong hệ thống từ đầu cũng bị ảnh hưởng như người mới vào.
- **Tỉ lệ lỗi cao nhất là 0,14%**, dưới ngưỡng 1%. Hệ thống gãy theo kiểu chậm đi chứ chưa từ chối hàng loạt.
- **Vì lỗi ở login làm bỏ phần còn lại của vòng**, 30 vòng đó không có mẫu ở bước 02–05.
- **Nhánh đăng nhập sai** nhận 100 lần 401 và 566 lần 403 trong cả lượt, tất cả `success=true`.

### 3.5 Lưu ý khi đọc HTML report của lượt này

**Các cột percentile trong HTML report không phải của cả lượt chạy.** JMeter tính percentile cho dashboard trên một cửa sổ trượt gồm 20 000 mẫu gần nhất của mỗi sampler (thuộc tính `jmeter.reportgenerator.statistic_window`, mặc định 20000, ghi trong `bin/user.properties` của JMeter). Với một lượt chạy mà tải thay đổi theo thời gian như Stress, các con số đó chỉ phản ánh giai đoạn cuối, tức lúc hệ thống đã sụp.

Kiểm chứng trên `.jtl` (trung vị / p95 / p99, ms):

| Sampler | Cả lượt, tính từ `.jtl` | 20 000 mẫu cuối, tính từ `.jtl` | HTML report |
|---|---|---|---|
| 01 login (131 149 mẫu) | 6 / 3469 / 4895 | 1343 / 4922 / 5528 | 1343 / 4922 / 5531 |
| 05 checkout (129 495 mẫu) | 8 / 2140 / 2714 | 1635 / 2767 / 3018 | 1635 / 2767 / 3020 |
| 04 cart (129 541 mẫu) | 1 / 139 / 550 | 8 / 603 / 997 | 8 / 604 / 999 |

HTML report ghi trung vị của login là 1343 ms, trong khi trung vị thật của cả lượt là 6 ms. Số mẫu, số lỗi, trung bình và giá trị lớn nhất trong HTML report thì đúng cho cả lượt (ví dụ login: 131 149 mẫu, 30 lỗi, trung bình 427,1 ms, lớn nhất 6094 ms, trùng với kết quả tính từ `.jtl`).

Ngay cả percentile "cả lượt" tính đúng cũng ít ý nghĩa với một bài stress, vì nó trộn sáu mức tải khác nhau. Số liệu để đọc là số liệu theo từng bậc ở mục 3.1–3.4.

### 3.6 Report view của plan: Summary Report

Listener của plan Stress là Summary Report. Ảnh dưới do sinh viên chụp trong giao diện JMeter 5.6.3 lúc 18:15 ngày 01/12/2026: mở plan, nạp file `.jtl` chính thức vào listener. Không có test nào được chạy trong GUI (đồng hồ chạy `00:00:00`, bộ đếm thread `0/0`), và plan được đóng mà không lưu; `git status` xác nhận các file `.jmx` không đổi. Cây bên trái của ảnh cho thấy sáu Thread Group "Bậc 1" tới "Bậc 6" và nhóm "Đăng nhập sai".

![Summary Report của lượt Stress, nạp từ file .jtl chính thức](../evidence/stress/09_summary_report_gui.png)

Số trong ảnh so với số tính từ `.jtl` cho cả lượt (`results/23120031_Stress_20261201.so_lieu.md`):

| Sampler | Mẫu (ảnh / script) | Average (ms) | Max (ms) | Error % |
|---|---|---|---|---|
| 01 login | 131149 / 131149 | 427 / 427,1 | 6094 / 6094 | 0,02% / 30 lỗi trên 131149 (0,023%) |
| 02 search | 129621 / 129621 | 14 / 14,8 | 3117 / 3117 | 0,00% / 0 lỗi |
| 03 detail | 129583 / 129583 | 23 / 23,1 | 3179 / 3179 | 0,00% / 0 lỗi |
| 04 cart | 129541 / 129541 | 24 / 24,7 | 1507 / 1507 | 0,00% / 0 lỗi |
| 05 checkout | 129495 / 129495 | 264 / 264,9 | 3160 / 3160 | 0,00% / 0 lỗi |
| 01x login sai | 666 / 666 | 167 / 167,8 | 5804 / 5804 | 0,00% / 0 lỗi |
| TOTAL | 650055 / 650055 | 151 / 151,6 | 6094 / 6094 | 0,00% / 30 lỗi trên 650055 (0,005%) |

- **Số mẫu, giá trị lớn nhất và số lỗi trùng khớp.** Cột Average trong ảnh bỏ phần thập phân (14,8 hiện là 14; 264,9 hiện là 264).
- **Dòng TOTAL ghi Error % là 0,00%** dù có 30 lỗi: 30 trên 650 055 là 0,005%, bị làm tròn về 0. Số lỗi phải đọc ở từng sampler hoặc trong `.jtl`.
- Throughput của nhánh đăng nhập sai hiện theo phút (`55.7/min`), các dòng khác theo giây.

**Cách đọc cột Average và Throughput:**

- **Cả hai đều là trung bình trộn sáu bậc tải, và không mô tả bậc nào.** Average của login là 427 ms, nhưng ở bốn bậc đầu trung vị của login là 2–5 ms, còn ở bậc 6 là 1323 ms. Không có lúc nào trong lượt chạy mà login "mất khoảng 427 ms".
- **Throughput TOTAL 900,8/sec cũng vậy:** throughput thật đi từ 499 request/giây ở bậc 1 lên 1269,5 ở bậc 5 rồi giảm còn 1138,9 ở bậc 6 (mục 3.1). 900,8 không phải sức chịu tải của hệ thống, cũng không phải throughput ở lúc nó gãy.
- **Cột Std. Dev. cho thấy điều đó ngay trong ảnh:** độ lệch chuẩn của login là 1113,99 ms, gấp 2,6 lần giá trị trung bình. Một trung bình có độ lệch lớn như vậy là trung bình của nhiều trạng thái khác nhau.
- **Summary Report không có percentile.** Với bài stress, nó chỉ dùng được để kiểm số mẫu, số lỗi và giá trị lớn nhất.
- **Mọi kết luận của báo cáo này lấy từ số liệu theo từng bậc** (mục 3.1–3.4 và mục 4), không lấy từ bảng này.

## 4. Bậc bắt đầu suy giảm và bậc gãy

Tiêu chí đã khai ở [mục 1.3 của báo cáo dò điểm gãy](04_do_diem_gay.md), trước khi có kết quả này:

| Trạng thái | Điều kiện (chỉ cần một) |
|---|---|
| Bắt đầu suy giảm | (a) p95 của một bước ≥ 5 lần p95 của chính nó ở mức 50 VU; hoặc (b) throughput trên mỗi VU giảm hơn 10% so với mức 50 VU |
| Gãy | (c) tỉ lệ lỗi của một bước ≥ 1%; hoặc (d) p95 của một bước ≥ 1 giây; hoặc (e) tăng VU mà throughput tăng dưới 5% |

Lượt Stress không có mức 50 VU, nên mốc của (a) và (b) lấy từ mức 50 VU của đợt dò: p95 là 5 / 6 / 5 / 3 / 14 ms cho login / search / detail / cart / checkout (ngưỡng 5 lần: 25 / 30 / 25 / 15 / 70 ms), và 0,495 request/giây mỗi VU (ngưỡng giảm 10%: 0,446).

| Bậc | (a) p95 ≥ 5 lần mốc | (b) request/giây mỗi VU | (c) lỗi cao nhất | (d) p95 lớn nhất | (e) throughput so với bậc trước | Kết luận |
|---|---|---|---|---|---|---|
| 1 (1000 VU) | Không | 0,499 | 0% | 26 ms | – | Ổn |
| 2 (1400 VU) | Không | 0,499 | 0% | 24 ms | +40,0% | Ổn |
| 3 (1800 VU) | Không | 0,499 | 0% | 18 ms | +28,6% | Ổn |
| 4 (2200 VU) | **Có:** login 41 ms ≥ 25 ms | 0,498 | 0% | 41 ms | +21,9% | **Bắt đầu suy giảm** |
| 5 (2600 VU) | Có: login, search, detail, cart | 0,488 | 0% | **1033 ms** (2016 ms nếu cửa sổ lệch muộn 1,7 giây; mục 4.0) | +15,8% | **Gãy** theo (d) |
| 6 (3000 VU) | Có: cả năm bước | **0,380** | 0,14% | 4933 ms | **−10,3%** | Gãy theo (d) và (e); suy giảm theo (b) |

### 4.0 Độ nhạy của p95 login ở bậc 5 theo mốc cửa sổ (bổ sung ngày 01/12)

Con số 1033 ms phụ thuộc mạnh vào việc cửa sổ 90 giây được đặt ở đâu, vì đoạn sụp nằm gọn trong 15 giây cuối của bậc:

| Cửa sổ (giây, tính từ dòng `Running the test!`) | Mẫu login | p95 login | p99 login | Trung vị |
|---|---|---|---|---|
| 508–598 | 23 065 | 675 ms | 3145 ms | 33 ms |
| 509–599 | 23 088 | 747 ms | 3455 ms | 35 ms |
| **510–600** (cửa sổ của báo cáo này) | 23 088 | **1033 ms** | 3549 ms | 37 ms |
| 511–601 | 23 070 | 1566 ms | 3549 ms | 39 ms |
| **511,7–601,7** (mốc 0 là mẫu đầu tiên của `.jtl`) | 23 067 | **2016 ms** | 3549 ms | 41 ms |
| 512,2–602,2 (bậc 5 thực tế lên đủ thread ở giây 512,2) | 23 045 | 2039 ms | 3549 ms | 42 ms |
| 515–605 | 22 837 | 2052 ms | 3553 ms | 47 ms |

- **Dịch cửa sổ 2 giây làm p95 tăng gấp đôi, từ 1033 lên khoảng 2016 ms.** Mốc 0 của báo cáo này là lúc JMeter bắt đầu test; nếu lấy mốc 0 là mẫu đầu tiên của `.jtl` (muộn hơn 1,7 giây), cùng cửa sổ "giây 510–600" sẽ cho 2016 ms. Hai con số đều đúng với mốc của mình.
- **Lý do:** trong 75 giây đầu của cửa sổ (giây 510–585), p95 của login chỉ là 449 ms trên 19 135 mẫu. Trong 15 giây cuối (giây 585–600), nó là 3604 ms trên 3953 mẫu. 15 giây cuối đóng góp khoảng 17% số mẫu, nên mốc p95 của cả cửa sổ nằm đúng ở ranh giới giữa hai đoạn: thêm hay bớt một hai giây của đoạn sụp là đủ để đẩy nó qua lại giữa vài trăm và vài nghìn mili giây.
- **Kết luận "gãy ở bậc 5" không đổi** với các mốc từ 510 trở đi, nhưng với cửa sổ sớm hơn 1–2 giây (508–598, 509–599) p95 lại dưới 1 giây. Vì vậy kết luận này nên được đọc cùng với chuỗi thời gian ở mục 4.1: hệ thống sụp ở giây 585–600 của lượt chạy, khi đang ở 2600 VU. Một con số p95 cho cả bậc không mô tả được một bậc có hai trạng thái.
- p99 (3549 ms) và trung vị (37–42 ms) ổn định hơn nhiều trước việc dịch cửa sổ.

- **Bậc bắt đầu suy giảm: bậc 4 (2200 VU)**, theo điều kiện (a).
- **Bậc gãy: bậc 5 (2600 VU)**, theo điều kiện (d): p95 của login là 1033 ms.
- **Điều kiện (c) không bị chạm ở bậc nào;** tỉ lệ lỗi cao nhất là 0,14%.

Hai điểm phải nói rõ về cách áp dụng tiêu chí:

- **Điều kiện (a) đã được ghi nhận là quá nhạy** ngay ở báo cáo dò: mốc p95 của login ở 50 VU chỉ là 5 ms, nên ngưỡng là 25 ms. Ở bậc 4, login có p95 41 ms và p99 92 ms; đó là một thay đổi đo được, nhưng người dùng khó nhận ra. Nếu chỉ xét điều kiện (b), hệ thống chỉ "suy giảm" ở bậc 6.
- **Ngưỡng 1 giây của điều kiện (d) là mức tự đặt cho bài này**, không phải yêu cầu của SUT.

### 4.1 Diễn biến từ cuối bậc 4 tới hết lượt

Mỗi dòng 15 giây. "Sau kết nối" là `elapsed − Connect`.

| Giây | allThreads max | Request/giây | Vòng/giây | Login: trung vị / p95 | Login sau kết nối: trung vị / p95 | Login có Connect ≥ 900 ms (%) | Search: trung vị / p95 / p99 | Cart: trung vị / p95 / p99 | Checkout: trung vị / p95 | Lỗi | CPU luồng chính node TB / max | Lời gọi ghi node (/giây) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 465–480 | 2202 | 1093 | 220.0 | 7 / 43 | 6 / 43 | 0.0 | 4 / 24 / 42 | 1 / 9 / 20 | 7 / 27 | 0 | 43 / 46 | 5045 |
| 480–495 | 2373 | 1125 | 228.3 | 10 / 83 | 10 / 83 | 0.0 | 6 / 36 / 52 | 2 / 14 / 24 | 9 / 39 | 0 | 44 / 47 | 4938 |
| 495–510 | 2573 | 1223 | 249.7 | 13 / 71 | 13 / 71 | 0.0 | 8 / 29 / 42 | 3 / 12 / 19 | 11 / 31 | 0 | 47 / 50 | 5208 |
| 510–525 | 2602 | 1285 | 258.8 | 21 / 208 | 21 / 207 | 0.0 | 11 / 35 / 60 | 4 / 15 / 23 | 13 / 36 | 0 | 48 / 52 | 5420 |
| 525–540 | 2602 | 1281 | 254.1 | 30 / 262 | 30 / 262 | 0.0 | 11 / 35 / 47 | 4 / 15 / 21 | 14 / 38 | 0 | 48 / 51 | 5382 |
| 540–555 | 2602 | 1276 | 254.9 | 35 / 650 | 35 / 650 | 0.0 | 11 / 44 / 76 | 4 / 19 / 32 | 14 / 53 | 0 | 48 / 53 | 5436 |
| 555–570 | 2602 | 1280 | 258.4 | 49 / 395 | 49 / 395 | 0.0 | 12 / 37 / 52 | 5 / 16 / 24 | 15 / 41 | 0 | 49 / 53 | 5379 |
| 570–585 | 2602 | 1278 | 249.4 | 43 / 667 | 43 / 667 | 0.0 | 13 / 44 / 63 | 5 / 19 / 27 | 16 / 48 | 0 | 49 / 54 | 5347 |
| 585–600 | 2625 | 1218 | 263.5 | 280 / 3604 | 280 / 3136 | 11.8 | 11 / 117 / 151 | 5 / 44 / 62 | 19 / 124 | 0 | 44 / 52 | 5313 |
| 600–615 | 2793 | 1020 | 218.3 | 1510 / 5080 | 749 / 5058 | 32.8 | 13 / 569 / 1026 | 20 / 435 / 521 | 187 / 1165 | 2 | 36 / 50 | 4419 |
| 615–630 | 2970 | 1110 | 252.0 | 491 / 4018 | 181 / 4018 | 28.6 | 2 / 33 / 1119 | 3 / 506 / 690 | 747 / 1643 | 0 | 44 / 68 | 4959 |
| 630–645 | 3002 | 1171 | 215.5 | 1253 / 4808 | 262 / 4808 | 34.7 | 1 / 28 / 1293 | 4 / 658 / 1065 | 1299 / 2511 | 0 | 41 / 75 | 5028 |
| 645–660 | 3002 | 1125 | 207.0 | 1458 / 4978 | 361 / 4918 | 42.7 | 9 / 99 / 1409 | 6 / 600 / 968 | 1481 / 2642 | 20 | 40 / 68 | 4582 |
| 660–675 | 3002 | 1162 | 203.5 | 1159 / 4796 | 87 / 4796 | 37.1 | 1 / 5 / 1673 | 1 / 491 / 895 | 1474 / 2755 | 0 | 41 / 75 | 5041 |
| 675–690 | 3002 | 1181 | 210.1 | 1201 / 5143 | 44 / 5143 | 38.8 | 1 / 4 / 1486 | 12 / 415 / 811 | 1048 / 2575 | 0 | 41 / 75 | 5334 |
| 690–705 | 3002 | 1123 | 227.7 | 2093 / 4972 | 154 / 4972 | 34.0 | 4 / 54 / 2223 | 12 / 698 / 1103 | 2018 / 2915 | 0 | 39 / 91 | 4973 |
| 705–720 | 3002 | 1071 | 231.9 | 2271 / 4850 | 233 / 4805 | 48.9 | 1 / 41 / 2303 | 2 / 591 / 1033 | 1842 / 2976 | 8 | 37 / 76 | 5207 |
| 720–735 | 2370 | 50 | 36.3 | 2076 / 3110 | 30 / 220 | 96.3 | 1009 / 1941 / 1941 | 907 / 1154 / 1154 | 1829 / 2070 | 0 | 8 / 66 | 1602 |

- **Bậc 5 không sụp ngay mà xấu dần.** Trong 75 giây đầu của giai đoạn giữ (giây 510–585), trung vị login đi từ 21 lên 49 ms và p95 dao động 208–667 ms, trong khi throughput vẫn đạt khoảng 1280 request/giây và chưa có gói SYN nào phải gửi lại.
- **Điểm sụp là giây 585–600, 15 giây trước khi bậc 6 bắt đầu:** p95 của login nhảy lên 3604 ms và 11,8% mẫu login mất từ 900 ms trở lên để mở kết nối. Vậy hệ thống sụp ở 2600 VU, không phải do 400 người dùng của bậc 6.
- **Login chậm đi trước khi có gửi lại SYN**, giống đợt dò: ở giây 510–585 thời gian chậm của login nằm hoàn toàn ở phần sau khi đã kết nối.
- **Bậc 6 bước vào một hệ thống đã sụp.** Từ giây 600, checkout có trung vị 187 ms rồi trên 1 giây; 29–49% mẫu login phải gửi lại SYN; throughput dao động quanh 1070–1180 request/giây.
- **Hệ thống không hồi phục** cho tới khi test kết thúc.

## 5. Đơn hàng trong DB

| | Số lượng |
|---|---|
| Mẫu checkout thành công trong `.jtl` (cả lượt) | 129 495 |
| Đơn hàng trong DB sau khi chạy (`orders_in_db_after`) | 129 495 |
| Đếm lại trực tiếp trong file SQLite sau khi chạy | 129 495 |
| Chênh lệch | 0 |

Ngay cả khi đã sụp, mỗi request checkout mà JMeter ghi nhận thành công đều tạo đúng một đơn, và không có đơn nào được tạo mà JMeter không ghi nhận. Trong giai đoạn sụp không có request checkout nào bị lỗi; chúng chỉ chậm (tới 3,2 giây).

## 6. Tình trạng lockout sau lượt chạy và cách reset

### 6.1 Tình trạng

Luồng chính dùng mật khẩu đúng nên không gây khóa. Chỉ nhánh đăng nhập sai (2 thread, 20 tài khoản riêng) gây khóa, theo thiết kế.

Trạng thái đọc trực tiếp từ file `database.sqlite` do lượt chạy để lại, ở chế độ chỉ đọc, lúc 16:50:30 (backend đã tắt):

```
$ sqlite3 -readonly .../backend/database.sqlite "select count(*) as orders from orders; select count(*) as lock_accounts_locked from users where email like 'hw05_lock%' and locked_until is not null; select email, login_attempts, locked_until from users where email like 'hw05_lock%' order by email limit 3; select count(*) as main_accounts_touched from users where email like 'hw05_user%' and (login_attempts<>0 or locked_until is not null);"
129495
20
hw05_lock01@test.local|10|2026-12-01T09:48:32.054Z
hw05_lock02@test.local|10|2026-12-01T09:48:33.802Z
hw05_lock03@test.local|10|2026-12-01T09:48:33.309Z
0
```

| | Kết quả |
|---|---|
| Tài khoản nhánh đăng nhập sai có `locked_until` | 20 / 20 |
| `login_attempts` của các tài khoản đó | 10 ở cả 20 tài khoản |
| Thời điểm hết khóa (`locked_until`) | 16:48:17 tới 16:48:50 giờ Việt Nam (lưu ở dạng UTC) |
| Tài khoản luồng chính có bộ đếm khác 0 hoặc bị khóa | 0 / 3500 |
| Tài khoản seed gốc (`admin`, `test`) | Không bị ảnh hưởng |

- **Bộ đếm 10 khớp với `.jtl`:** mỗi lần sai được tính cộng 2, nên 10 nghĩa là 5 lần sai được tính cho mỗi tài khoản: hai lần đầu, rồi thêm một lần sau mỗi đợt hết khóa 180 giây; trong 720 giây có ba đợt như vậy. 20 tài khoản × 5 lần = 100, đúng bằng 100 lần 401 trong `.jtl`. 566 lần còn lại rơi vào lúc đang khóa và nhận 403.
- **Lúc đọc (16:50:30), thời hạn khóa đã qua** khoảng 2 phút, nên về mặt hiệu lực 20 tài khoản không còn bị khóa. Nhưng bộ đếm vẫn là 10: hết thời gian khóa không đưa bộ đếm về 0 ([khảo sát, mục 2.2](01_khao_sat_endpoint.md)), nên chỉ một lần sai nữa là khóa lại ngay.
- **Không tài khoản luồng chính nào bị khóa**, dù lượt chạy có 131 149 lần đăng nhập. Việc tách tài khoản của hai nhánh hoạt động đúng như thiết kế.

### 6.2 Cách reset

Reset bằng cách khởi động lại backend rồi seed lại. Backend nạp lại dữ liệu gốc mỗi lần bật, nên cách này xóa trạng thái khóa, đơn hàng và giỏ hàng cùng lúc.

```
$ scripts/sut.sh reset && python3 scripts/seed.py 3500 | tail -1
backend: không chạy
backend: đã bật, PID 30326, cổng 3000, log /tmp/eshop-sut-hw05-1000/backend.log
reset: dữ liệu đã về seed (2 user, 5 sản phẩm, 0 đơn hàng)
xong. data/search.csv là file viết tay, không bị thay đổi.
```

Kiểm chứng sau khi reset, qua API:

```
users: 3522 | tài khoản nhánh đăng nhập sai: 20 | đang khóa: 0 | login_attempts khác 0: 0
orders: 0
hw05_lock01 đăng nhập đúng mật khẩu: HTTP 200
```

| | Trước reset | Sau reset |
|---|---|---|
| Tài khoản nhánh đăng nhập sai có `locked_until` | 20 | 0 |
| Tài khoản có `login_attempts` khác 0 | 20 | 0 |
| Đơn hàng | 129 495 | 0 |
| `hw05_lock01` đăng nhập đúng mật khẩu | – | 200 |

Toàn bộ lệnh và output ở [`evidence/stress/reset_lockout.log`](../evidence/stress/reset_lockout.log). Sau khi kiểm chứng, backend đã được tắt lại.

- **Không cần làm bước này bằng tay trước mỗi lượt:** `scripts/run_scenario.sh` luôn reset và seed trước khi chạy JMeter, nên lượt Spike sẽ bắt đầu từ trạng thái sạch.
- **Hai cách khác** đã nêu trong kế hoạch nhưng không dùng: chờ 180 giây (không đưa bộ đếm về 0), hoặc sửa trực tiếp bảng `users` trong SQLite.
- **Giới hạn của bằng chứng "trước reset":** không có lệnh gọi API nào cho thấy một tài khoản bị từ chối với mật khẩu đúng ngay sau lượt chạy, vì script chạy tắt backend khi xong và mỗi lần bật lại là mất trạng thái. Bằng chứng về việc khóa là 566 lần 403 trong `.jtl` và nội dung file SQLite.

## 7. Tài nguyên

| Cửa sổ | CPU `node` TB / max (% một lõi) | CPU luồng chính `node` TB / max | CPU `java` TB / max | CPU máy bận TB / max (% của 8 lõi) | iowait TB / max | RSS `node` đầu → cuối (MB) | Ghi đĩa `node` TB (kB/giây) | Lời gọi ghi `node` TB (/giây) | Xung nhịp TB (MHz) | Nhiệt độ max (°C) | Hạ xung do nhiệt (lần) | CPU tiến trình khác TB / max (% một lõi) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bậc 1 (1000 VU) | 40,2 / 51 | 29,1 / 36 | 29,7 / 121 | 11,6 / 44,2 | 3,2 / 6,3 | 109 → 141 | 5852 | 2679 | 2136 | 89 | 109 | 23 / 280 |
| Bậc 2 (1400 VU) | 46,8 / 60 | 34,0 / 45 | 24,6 / 39 | 13,6 / 40,3 | 3,9 / 6,2 | 142 → 149 | 4656 | 3631 | 2540 | 93 | 264 | 38 / 232 |
| Bậc 3 (1800 VU) | 53,5 / 71 | 38,8 / 52 | 26,6 / 46 | 14,8 / 42,1 | 4,3 / 6,4 | 167 → 182 | 7493 | 4484 | 2840 | 95 | 505 | 38 / 231 |
| Bậc 4 (2200 VU) | 61,4 / 76 | 44,1 / 54 | 29,3 / 57 | 14,5 / 24,8 | 5,2 / 6,7 | 189 → 206 | 7044 | 5091 | 2869 | 90 | 130 | 25 / 89 |
| Bậc 5 (2600 VU) | 66,7 / 84 | 47,6 / 54 | 31,9 / 63 | 14,3 / 23,7 | 6,1 / 9,1 | 217 → 235 | 8223 | 5379 | 2956 | 84 | 19 | 16 / 82 |
| Bậc 6 (3000 VU) | 55,3 / 141 | 40,0 / 91 | 26,2 / 70 | 11,6 / 27,8 | 5,7 / 11,0 | 249 → 256 | 7062 | 5027 | 2736 | 91 | 155 | 12 / 34 |

- **Backend gãy khi CPU của nó chưa đầy.** Ở bậc 5, luồng chính của `node` dùng trung bình 47,6% một lõi, cao nhất 54%; máy bận trung bình 14,3% của 8 lõi.
- **Khi đã sụp (bậc 6), CPU và lượng ghi của `node` giảm** so với bậc 5: CPU luồng chính 40,0% so với 47,6%, lời gọi ghi 5027 so với 5379 mỗi giây. Backend làm ít việc hơn dù có nhiều người dùng hơn.
- **Lời gọi ghi đạt đỉnh khoảng 5400 lần/giây ở bậc 5**, cao hơn mức trần 4600–5050 quan sát được khi dò.
- **RSS của `node` tăng liên tục từ 109 lên 257 MB** trong 12 phút. Trong 22 giây sau khi test kết thúc, nó giảm về 100 MB. Bộ nhớ vì vậy được giải phóng khi hết tải; số liệu này không cho thấy rò rỉ, nhưng cho thấy bộ nhớ dùng tăng theo thời gian chạy dưới tải.
- **JMeter không phải nút cổ chai:** quãng nghỉ thực tế giữa các mẫu trung bình 1994–2000 ms ở cả sáu bậc (cấu hình 2000 ms), dài nhất vượt cấu hình 23 ms. `java` dùng trung bình 25–32% một lõi, RSS lớn nhất 2494 MB; 70 lần GC dừng, lần lâu nhất 44 ms. RAM khả dụng không xuống dưới 8150 MB.
- **Nhiễu thấp ở các bậc quyết định:** tiến trình khác chỉ chiếm trung bình 0,16 lõi ở bậc 5 và 0,12 lõi ở bậc 6. Việc sụp ở cuối bậc 5 không trùng với một đợt nhiễu nào.
- **Hạ xung do nhiệt:** 1841 lần trong 723 giây của test theo `monitor.csv`, nhiệt độ cao nhất 95 °C. Số lần nhiều nhất rơi vào bậc 3 (505 lần), là bậc chạy sạch; bậc 5, nơi hệ thống gãy, chỉ có 19 lần. Số liệu này không ủng hộ giả thuyết rằng hạ xung do nhiệt gây ra việc gãy.
- **Hàng chờ nhận kết nối tràn 27 405 lần** trong cả lượt, và 23 482 gói SYN phải gửi lại. Các cửa sổ giữ tải của bậc 1–4 không có mẫu login nào mất từ 900 ms trở lên để mở kết nối; bậc 5 có 468 mẫu, bậc 6 có 7663 mẫu.

## 8. So với đợt dò điểm gãy

| Mức | Dò (30/11, reset trước mỗi mức, giữ 120 giây) | Stress (01/12, tích lũy qua các bậc, giữ 90 giây) |
|---|---|---|
| 1800 VU | Ổn: 896 request/giây, p95 lớn nhất 21 ms | Ổn: 899 request/giây, p95 lớn nhất 18 ms |
| 2200 VU | Gãy: p95 login 2339 ms (có nhiễu 0,54 lõi) | Ổn theo (d): p95 login 41 ms |
| 2600 VU | Gãy: p95 login 4350 ms, sụp sau khoảng 45 giây giữ | Gãy: p95 login 1033 ms, sụp sau khoảng 75 giây giữ |
| 2900 / 3000 VU | Gãy: 1032 request/giây, lỗi login 1,72% | Gãy: 1139 request/giây, lỗi login 0,14% |

- **Hai lần đo độc lập đều cho thấy hệ thống gãy ở 2600 VU**, với cùng thứ tự: login trước, checkout sau.
- **Mức 2200 VU cho kết quả khác nhau:** gãy khi dò, sạch ở đây. Điều này khớp với nhận định của báo cáo dò rằng 2000–2400 VU là vùng không ổn định, nơi kết quả phụ thuộc vào từng lượt chạy. Lượt Stress này không đủ để nói 2200 VU là an toàn.
- **Throughput cao nhất ở đây (1269,5 request/giây) cao hơn mọi mức khi dò** (cao nhất 1179,2). Hai ngày đo khác nhau, sau một lần khởi động lại máy; không rõ phần nào của chênh lệch là do điều kiện máy.

## 9. Ảnh chụp màn hình

Do sinh viên tự chụp trong lúc chạy; terminal chạy JMeter và `htop` lọc theo `server.js` nằm trong cùng khung hình. Thời điểm lấy từ tên file gốc; "giây" tính từ lúc JMeter bắt đầu test.

| Ảnh | Thời điểm | Giây | Ứng với |
|---|---|---|---|
| [`01_16-36-36_bac1_giu_1000VU.png`](../evidence/stress/01_16-36-36_bac1_giu_1000VU.png) | 16:36:36 | 81 | Bậc 1, đang giữ 1000 VU |
| [`02_16-37-20_bac2_dang_ramp.png`](../evidence/stress/02_16-37-20_bac2_dang_ramp.png) | 16:37:20 | 125 | Bậc 2, đang ramp-up |
| [`03_16-38-29_bac2_giu_1400VU.png`](../evidence/stress/03_16-38-29_bac2_giu_1400VU.png) | 16:38:29 | 194 | Bậc 2, đang giữ 1400 VU |
| [`04_16-40-08_bac3_giu_1800VU.png`](../evidence/stress/04_16-40-08_bac3_giu_1800VU.png) | 16:40:08 | 293 | Bậc 3, đang giữ 1800 VU |
| [`05_16-42-08_bac4_giu_2200VU.png`](../evidence/stress/05_16-42-08_bac4_giu_2200VU.png) | 16:42:08 | 413 | Bậc 4, đang giữ 2200 VU |
| [`06_16-45-23_vua_het_bac5_2600VU.png`](../evidence/stress/06_16-45-23_vua_het_bac5_2600VU.png) | 16:45:23 | 608 | 8 giây sau khi bậc 5 kết thúc. Terminal hiện các dòng `summary` của bậc 5 (`Active: 2602`, tới 1279,7 request/giây, `Max` tới 832 ms); `node server.js` (PID 23293) dùng 60,4% CPU, RES 234M |
| [`07_16-47-20_vua_ket_thuc.png`](../evidence/stress/07_16-47-20_vua_ket_thuc.png) | 16:47:20 | 725 | 2 giây sau khi test kết thúc. Terminal hiện toàn bộ bậc 6 (`Active: 3002`, `Avg` 346–1087 ms, lỗi 2 + 20 + 8) và dòng tổng `summary = 650055 ... Err: 30`; `node server.js` dùng 63,3% CPU, RES 256M |
| [`08_16-47-44_sau_khi_xong.png`](../evidence/stress/08_16-47-44_sau_khi_xong.png) | 16:47:44 | – | Sau khi script chạy xong |

- **Không có ảnh nào chụp trong 90 giây giữ tải của bậc 5 và bậc 6.** Ảnh 06 và 07 chụp ngay sau từng bậc và vẫn hiện các dòng `summary` của bậc đó trên terminal.
- **Số trên ảnh khớp với file ghi tài nguyên:** PID 23293 trùng `node_pid` trong `meta.json`; RES 234M ở giây 608 và 256M ở giây 725 trùng với RSS trong `monitor.csv` (235 MB ở giây 600, 257 MB ở giây 720).

## 10. Giới hạn và việc còn lại

| Nội dung | Tình trạng |
|---|---|
| Report view "Summary Report" của plan | Đã có (mục 3.6), chụp trong GUI bằng cách nạp `.jtl` chính thức, không chạy lại test |
| Chỉ một lượt chạy | Không có lượt thứ hai. Ở vùng 2000–2400 VU kết quả đã từng khác nhau giữa các lượt (mục 8) |
| Mỗi bậc chỉ giữ 90 giây | Bậc 5 mất 75 giây mới sụp. Một bậc chạy sạch trong 90 giây (như bậc 4) chưa chắc ổn định nếu giữ lâu hơn |
| Trạng thái tích lũy qua các bậc | Đơn hàng, giỏ hàng và bộ nhớ của backend tăng dần từ bậc 1 tới bậc 6. Không tách được ảnh hưởng của mức tải khỏi ảnh hưởng của thời gian chạy |
| Các bậc 2–6 bắt đầu trễ 1,2–2,5 giây | Đã mô tả ở mục 2; ảnh hưởng nhỏ tới cửa sổ giữ tải |
| Nguyên nhân gốc của việc gãy | Chưa xác định. Lượt này lặp lại các dấu hiệu của đợt dò (login chậm ở phần sau kết nối, rồi mới tràn hàng chờ; CPU chưa đầy) nhưng không thêm bằng chứng mới về nguyên nhân |
| JMeter và backend chạy chung một máy | Số đo là của cấu hình này |
| Think-time 1–3 giây, 205 sản phẩm, 3500 tài khoản | Kết quả chỉ đúng cho cấu hình này |
