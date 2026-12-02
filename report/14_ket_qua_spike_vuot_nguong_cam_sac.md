# Kết quả lượt bổ sung Spike vượt ngưỡng (đỉnh 2600 VU), chạy khi cắm sạc

- **Đây là lượt bổ sung, không thay cho lượt Spike chính thức.** Kết quả chính thức của kịch bản Spike là lượt đỉnh 1800 VU ở [báo cáo 10](10_ket_qua_spike.md). Thiết kế và các dự đoán ghi trước khi chạy nằm ở [báo cáo plan Spike, mục 3](07_plan_spike.md).
- **Đây là lượt chạy lại của [báo cáo 12](12_ket_qua_spike_vuot_nguong.md)**, lượt đã chạy nhầm bằng pin lúc 20:44. Cùng plan, cùng lệnh, cùng mức tải; khác ở nguồn điện. Bảng so hai lượt ở mục 7.
- **Plan:** [`test-plans/23120031_Spike_20261201.jmx`](../test-plans/23120031_Spike_20261201.jmx), không sửa, chạy với `-JburstVu=2400`.
- **Lượt chạy:** một lần, 21:39:11–21:43:24 ngày 01/12/2026, do sinh viên tự chạy trên terminal, có phần mềm quay màn hình chạy suốt lượt. `meta.json` ghi `ac_online: 1`, `epp: balance_performance`.
- **File `.jtl` là bản thô nguyên vẹn**, không sửa, không lọc, không cắt.

## 0. Tóm tắt

| Câu hỏi | Trả lời |
|---|---|
| Sau giây 130, p95 của login và checkout có về lại mức trước đột biến trong 120 giây không? | **Có, và gần như tức thời.** Mẫu cuối cùng mất từ 1 giây trở lên kết thúc ở giây 129,9. Trong khoảng 5 giây đầu tiên sau giây 130, p95 login là 30 ms và checkout 23 ms (ở đỉnh: 3808 và 1673 ms). Tính cả 114 giây sau khi tải rút hết, p95 login là 12 ms (trước đột biến: 7 ms) và checkout 29 ms (trước: 13 ms): về cỡ chục ms, nhưng **chưa trùng hẳn** với mức trước đột biến (mục 4) |
| Hệ thống có quá tải ở đỉnh 2600 VU không? | **Có theo tiêu chí p95 ≥ 1 giây** ([báo cáo dò, mục 1.3](04_do_diem_gay.md)): p95 login 3808 ms, checkout 1673 ms. **Không có lỗi nào** (0 trên 90 456 mẫu) |
| JMeter có khởi động kịp 2400 thread trong 10 giây không? | Có: 9,6 giây |
| Kết quả xấu ở lượt chạy bằng pin có phải chỉ do pin không? | **Không.** Khi cắm sạc, cùng mức tải vẫn cho p95 login trên 1 giây. Nhưng pin làm kết quả xấu hơn rõ: 789 lỗi so với 0, p95 login 8095 so với 3808 ms, throughput 885 so với 1098 request/giây (mục 7) |

## 1. Lượt chạy

Lệnh, đúng như đã ghi ở báo cáo plan Spike, không có `FORCE=1` và không có `ALLOW_BATTERY=1`:

```
REPORT_DIR=reports/23120031_Spike_20261201_vuot_nguong MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Spike_20261201 results/23120031_Spike_20261201_vuot_nguong -JburstVu=2400
```

| File | Nội dung |
|---|---|
| [`results/23120031_Spike_20261201_vuot_nguong.jtl`](../results/23120031_Spike_20261201_vuot_nguong.jtl) | Log thô, 90 456 mẫu, 12 569 197 byte |
| [`reports/23120031_Spike_20261201_vuot_nguong/`](../reports/23120031_Spike_20261201_vuot_nguong/index.html) | HTML report do JMeter sinh |
| `results/23120031_Spike_20261201_vuot_nguong.console.log`, `.jmeter.log`, `.gc.log`, `.backend.log` | Log của JMeter và của backend |
| `results/23120031_Spike_20261201_vuot_nguong.monitor.csv`, `.meta.json` | Tài nguyên mỗi giây, thông tin lượt chạy |
| `results/23120031_Spike_20261201_vuot_nguong.hinh_dang.txt`, `.so_lieu.md`, `.so_lieu.json` | Kết quả của hai script phân tích (sinh sau khi chạy) |

SHA-256 của `.jtl`, giống nhau trước và sau khi phân tích:

```
c354355bf21d6d94fce30800c489b28b36edd912f20c7b11a2cd7e74eed62513  results/23120031_Spike_20261201_vuot_nguong.jtl
```

Nội dung `meta.json`:

```json
{"plan": "23120031_Spike_20261201", "jmeter_args": "-JburstVu=2400", "accounts": 3500, "heap": "2g",
 "started": "2026-12-01T21:39:10+07:00", "ended": "2026-12-01T21:43:28+07:00", "wall_s": 258,
 "node_pid": 21533, "node_alive_after": true, "orders_in_db_after": 17152,
 "jmeter_log_errors": 0, "jmeter_oom": 0,
 "mem_avail_before_mb": 11657, "listen_overflows": 4792, "syn_retrans": 4341,
 "thermal_throttle_events": "1394",
 "power_profile": "balanced", "ac_online": "1",
 "governor": "powersave",
 "epp": "balance_performance",
 "no_turbo": "0", "hostname": "home",
 "ac_online_at_start": "1", "epp_at_start": "balance_performance", "allow_battery": "0"}
```

- **Nguồn điện:** cắm sạc cả lúc bắt đầu (`ac_online_at_start`) lẫn lúc kết thúc (`ac_online`); `epp` là `balance_performance` như ba lượt chính thức.
- Backend còn sống sau khi chạy; log của JMeter không có dòng `ERROR` và không có `OutOfMemoryError`; RAM khả dụng trước khi chạy 11 657 MB.
- **Hàng chờ nhận kết nối tràn 4792 lần, 4341 gói SYN phải gửi lại,** dù không request nào thất bại.
- **CPU bị hạ xung do nhiệt 1394 lần** trong cả lượt (gồm cả lúc sinh HTML report); nhiệt độ cao nhất 95 °C.

### 1.1 Điều kiện máy so với các lượt khác

| Lượt chạy | Giờ chạy (01/12) | `ac_online` | `epp` | Xung nhịp CPU trung bình dưới tải | Khoảng 10%–90% | Xung nhịp cao nhất | Nhiệt độ cao nhất | Hạ xung do nhiệt (cả lượt) |
|---|---|---|---|---|---|---|---|---|
| Stress, bậc 5 (2600 VU) | 16:35 | 1 | `balance_performance` | 2956 MHz | 1910–3521 | 3698 | 84 °C | 3462 |
| Spike chính thức, đỉnh 1800 VU | 17:37 | 1 | `balance_performance` | 2751 MHz | 1275–3484 | 3800 | 96 °C | 701 |
| Spike vượt ngưỡng chạy bằng pin, đỉnh 2600 VU | 20:44 | 0 | `balance_power` | 1869 MHz | 1167–2684 | 2806 | 66 °C | 0 |
| **Lượt này, đỉnh 2600 VU** | 21:39 | **1** | **`balance_performance`** | **3044 MHz** | 2408–3603 | 3801 | 95 °C | 1394 |

Xung nhịp tính từ cột `cpu_mhz` của `monitor.csv` trong giai đoạn đỉnh. Ở cùng mức 2600 VU, lượt này chạy ở 3044 MHz, gần với bậc 5 của Stress (2956 MHz); lượt chạy bằng pin chỉ ở 1869 MHz, bằng 61%.

## 2. Hình dạng tải thực tế

```
python3 scripts/load_shape.py results/23120031_Spike_20261201_vuot_nguong.jtl \
  --jmeter-log results/23120031_Spike_20261201_vuot_nguong.jmeter.log \
  --group "Nền:0:20:250:200" --group "Đột biến:60:10:70:2400" --group "Đăng nhập sai:0:1:250:2"
```

Mốc 0 là dòng `Running the test!` của log (21:39:11,828). Mẫu đầu tiên của `.jtl` bắt đầu 1,7 giây sau mốc này.

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Nền                    200                   0.3                   20.2                247.5
  Đột biến              2400                  60.7                   70.3                128.2
  Đăng nhập sai            2                   2.8                    3.3                252.4

Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |            Nền |       Đột biến |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |       98 / 100 |          0 / 0 |          2 / 2 |            102 |           100 |        100 |     20.4 |
      10-20 |      198 / 199 |          0 / 0 |          2 / 2 |            201 |           200 |        200 |     69.4 |
      20-30 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |     99.6 |
      30-40 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.5 |
      40-50 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.0 |
      50-60 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.1 |
      60-70 |      200 / 200 |    2322 / 2377 |          2 / 2 |           2579 |          2524 |       2524 |    535.9 |
      70-80 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |   1233.1 |
      80-90 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |   1177.5 |
     90-100 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |   1178.3 |
    100-110 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |   1044.9 |
    110-120 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |    999.5 |
    120-130 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |    960.1 |
    130-140 |      200 / 200 |       1845 / 0 |          2 / 2 |            202 |          2047 |       2047 |    310.1 |
    140-150 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.2 |
    150-160 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.9 |
    160-170 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.0 |
    170-180 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.7 |
    180-190 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.9 |
    190-200 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.2 |
    200-210 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.7 |
    210-220 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.0 |
    220-230 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.3 |
    230-240 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.7 |
    240-250 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.5 |
    250-260 |         48 / 0 |          0 / 0 |          2 / 0 |              0 |            50 |         50 |      5.1 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

Script báo hình dạng tải khớp thiết kế ở mọi khoảng 10 giây, với dung sai đã khai (2 thread, 1 giây).

**JMeter khởi động được 2400 thread trong 10 giây.** Theo các dòng `Thread started` của nhóm Đột biến:

| | Lịch | Thực tế |
|---|---|---|
| Thread thứ 1 | giây 60,0 | 21:40:12,541, tức giây 60,7 |
| Thread thứ 1200 | giây 65,0 | 21:40:17,337, tức giây 65,5 |
| Thread thứ 2400 | giây 70,0 | 21:40:22,137, tức giây 70,3 |
| Thời gian từ thread 1 tới thread 2400 | 10,0 giây | 9,60 giây (250 thread/giây) |

- **Cả nhóm bắt đầu trễ 0,7 giây** so với lịch, bằng lượt chính thức (lượt chạy bằng pin trễ 1,3 giây).
- **Khi đột biến kết thúc,** thread đầu tiên của nhóm dừng ở giây 128,2; nhóm còn 2111 mẫu bắt đầu sau giây 130, và mẫu cuối cùng của nhóm kết thúc ở giây **132,8** (lượt chạy bằng pin: 135,1).

## 3. Số liệu theo giai đoạn

```
python3 scripts/analyze_run.py results/23120031_Spike_20261201_vuot_nguong --series 5 \
  --window "Trước đột biến:20:60" --window "Tăng đột biến:60:70" --window "Trong đột biến:70:130" \
  --window "Sau đột biến:130:250" --window "Sau khi tải rút hết:136:250"
```

Các cửa sổ giống hệt lượt chạy bằng pin để so được từng giai đoạn. Một mẫu thuộc giai đoạn nếu nó bắt đầu trong giai đoạn đó; percentile theo nearest-rank trên cột `elapsed`; tỉ lệ lỗi tính trên số mẫu của chính sampler. Thời gian tính bằng ms.

| Giai đoạn | Giây | VU | Request/giây (5 bước) | Lỗi |
|---|---|---|---|---|
| Trước đột biến | 20–60 | 200 | 99,3 | 0 / 3973 |
| Tăng đột biến | 60–70 | 200 → 2600 | 535,0 | 0 / 5350 |
| Trong đột biến | 70–130 | 2600 | **1098,2** | **0** / 65 892 |
| Sau đột biến | 130–250 | 200 (còn mẫu của nhóm đột biến tới giây 132,8) | 117,4 | 0 / 14 083 |
| Sau khi tải rút hết | 136–250 | 200 | 99,9 | 0 / 11 392 |

**Throughput ở đỉnh là 1098,2 request/giây,** bằng 0,422 request/giây mỗi người dùng ảo. Mức ở 50 VU là 0,495, nên throughput theo đầu người giảm 15%, vượt ngưỡng 10% của tiêu chí "suy giảm".

### 3.1 Trước đột biến (giây 20–60, 200 VU)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 793 | 19.8 | 2.9 | 2 | 5 | 7 | 12 | 14 | 0 | 0.00 | 200: 793 |
| 02 GET /api/products?search= | 801 | 20.0 | 2.0 | 2 | 3 | 5 | 10 | 12 | 0 | 0.00 | 200: 801 |
| 03 GET /api/products/{id} | 798 | 19.9 | 2.0 | 1 | 4 | 6 | 11 | 16 | 0 | 0.00 | 200: 798 |
| 04 POST /api/cart | 792 | 19.8 | 1.5 | 1 | 2 | 3 | 3 | 5 | 0 | 0.00 | 200: 792 |
| 05 POST /api/checkout | 789 | 19.7 | 7.2 | 6 | 12 | 13 | 18 | 23 | 0 | 0.00 | 200: 789 |
| 01x POST /api/login (sai mật khẩu) | 39 | 1.0 | 2.5 | 2 | 4 | 7 | 8 | 8 | 0 | 0.00 | 401: 25, 403: 14 |

### 3.2 Tăng đột biến (giây 60–70)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 2020 | 202.0 | 3.7 | 2 | 9 | 14 | 27 | 37 | 0 | 0.00 | 200: 2020 |
| 02 GET /api/products?search= | 1524 | 152.4 | 2.3 | 1 | 6 | 9 | 18 | 24 | 0 | 0.00 | 200: 1524 |
| 03 GET /api/products/{id} | 1021 | 102.1 | 2.6 | 1 | 7 | 9 | 16 | 26 | 0 | 0.00 | 200: 1021 |
| 04 POST /api/cart | 527 | 52.7 | 1.5 | 1 | 3 | 5 | 7 | 10 | 0 | 0.00 | 200: 527 |
| 05 POST /api/checkout | 258 | 25.8 | 6.9 | 5 | 12 | 15 | 18 | 24 | 0 | 0.00 | 200: 258 |
| 01x POST /api/login (sai mật khẩu) | 9 | 0.9 | 3.7 | 1 | 15 | 15 | 15 | 15 | 0 | 0.00 | 403: 9 |

**Trong 10 giây tăng tải, login chưa chậm:** p95 14 ms với 202 lần login mỗi giây. Riêng 5 giây dồn dập nhất (65–70) có 270 lần login mỗi giây và p95 vẫn chỉ 18 ms. Ở lượt chạy bằng pin, p95 login của giai đoạn này đã là 324 ms.

### 3.3 Trong đột biến (giây 70–130, 2600 VU)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 13748 | 229.1 | 1153.2 | 590 | 3255 | 3808 | 4675 | 5065 | 0 | 0.00 | 200: 13748 |
| 02 GET /api/products?search= | 12374 | 206.2 | 59.5 | 10 | 128 | 372 | 865 | 2308 | 0 | 0.00 | 200: 12374 |
| 03 GET /api/products/{id} | 12875 | 214.6 | 99.2 | 10 | 305 | 712 | 1387 | 2355 | 0 | 0.00 | 200: 12875 |
| 04 POST /api/cart | 13336 | 222.3 | 61.5 | 8 | 207 | 333 | 553 | 1183 | 0 | 0.00 | 200: 13336 |
| 05 POST /api/checkout | 13559 | 226.0 | 409.4 | 58 | 1268 | 1673 | 2015 | 2371 | 0 | 0.00 | 200: 13559 |
| 01x POST /api/login (sai mật khẩu) | 42 | 0.7 | 849.4 | 120 | 3346 | 4605 | 4932 | 4932 | 0 | 0.00 | 403: 42 |

- **Login:** trung vị 590 ms, p95 3808 ms, p99 4675 ms, lớn nhất 5065 ms. Không lỗi.
- **Checkout:** trung vị 58 ms, p95 1673 ms, p99 2015 ms. Không lỗi.
- **Search, detail, cart:** trung vị 8–10 ms (trước đột biến: 1–2 ms), p95 333–712 ms.
- **Theo tiêu chí đã khai ở [báo cáo dò, mục 1.3](04_do_diem_gay.md):** p95 của login và checkout đều vượt 1 giây, tức hệ thống "gãy" theo tiêu chí thời gian đáp ứng; tiêu chí tỉ lệ lỗi (≥ 1%) thì không chạm.

Thời gian mở kết nối TCP của login trong giai đoạn đỉnh:

| < 10 ms | 10–899 ms | 900–1199 ms | 1200–2899 ms | 2900–3299 ms | ≥ 3300 ms |
|---|---|---|---|---|---|
| 11 091 | 2 | 1341 | 943 | 371 | 0 |

**2655 trên 13 748 lần login (19,3%) mất từ 900 ms trở lên chỉ để mở kết nối:** dấu hiệu gói SYN bị bỏ rồi gửi lại. Nhân Linux của máy này gửi lại SYN **mỗi giây một lần** (`net.ipv4.tcp_syn_linear_timeouts = 4`), và bảng trên có đúng ba cụm tương ứng: 1341 lần ở khoảng 1 giây (900–1199 ms), 943 lần ở khoảng 2 giây (nằm trong cột 1200–2899 ms; kiểm lại từ `.jtl`, cả 943 lần đều trong 2000–2249 ms) và 371 lần ở khoảng 3 giây (2900–3299 ms). Không lần nào chờ tới giới hạn 5 giây, nên không có lỗi hết thời gian chờ kết nối. Ở lượt chạy bằng pin, 46% số lần login rơi vào nhóm này và 789 lần vượt 5 giây.

> **Sửa ngày 02/12/2026:** bản trước của đoạn này ghi SYN được gửi lại "sau khoảng 1 giây và 3 giây". Câu đó sai: nó được viết theo kiến thức chung về lịch gửi lại tăng dần của TCP mà không kiểm cấu hình của máy. Sau khi đối chiếu `sysctl net.ipv4.tcp_syn_linear_timeouts` (bằng 4) và cụm 2 giây trong chính bảng trên, đoạn này được sửa như hiện tại. Các con số trong bảng không đổi.

### 3.4 Lỗi

**Không có mẫu lỗi nào trong cả lượt** (0 trên 90 456). Nhánh đăng nhập sai nhận 60 lần 401 và 167 lần 403, tất cả là kết quả mong đợi và được đánh dấu thành công. Không có mã 5xx.

### 3.5 Sau đột biến

Theo cửa sổ được yêu cầu (giây 130–250):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 2761 | 23.0 | 4.2 | 3 | 8 | 13 | 33 | 323 | 0 | 0.00 | 200: 2761 |
| 02 GET /api/products?search= | 3810 | 31.8 | 3.0 | 2 | 5 | 8 | 23 | 371 | 0 | 0.00 | 200: 3810 |
| 03 GET /api/products/{id} | 2615 | 21.8 | 3.9 | 2 | 4 | 8 | 29 | 382 | 0 | 0.00 | 200: 2615 |
| 04 POST /api/cart | 2455 | 20.5 | 1.5 | 2 | 2 | 2 | 3 | 10 | 0 | 0.00 | 200: 2455 |
| 05 POST /api/checkout | 2442 | 20.4 | 10.2 | 7 | 23 | 29 | 33 | 392 | 0 | 0.00 | 200: 2442 |
| 01x POST /api/login (sai mật khẩu) | 119 | 1.0 | 4.0 | 3 | 7 | 15 | 22 | 35 | 0 | 0.00 | 401: 20, 403: 99 |

Sau khi tải rút hết (giây 136–250):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 2296 | 20.1 | 4.0 | 3 | 7 | 12 | 29 | 323 | 0 | 0.00 | 200: 2296 |
| 02 GET /api/products?search= | 2258 | 19.8 | 3.8 | 2 | 5 | 9 | 29 | 371 | 0 | 0.00 | 200: 2258 |
| 03 GET /api/products/{id} | 2238 | 19.6 | 4.2 | 2 | 5 | 9 | 30 | 382 | 0 | 0.00 | 200: 2238 |
| 04 POST /api/cart | 2274 | 19.9 | 1.5 | 2 | 2 | 2 | 3 | 9 | 0 | 0.00 | 200: 2274 |
| 05 POST /api/checkout | 2326 | 20.4 | 10.2 | 7 | 23 | 29 | 33 | 392 | 0 | 0.00 | 200: 2326 |
| 01x POST /api/login (sai mật khẩu) | 113 | 1.0 | 3.9 | 3 | 5 | 15 | 22 | 35 | 0 | 0.00 | 401: 20, 403: 93 |

| | Trước đột biến (20–60) | Sau khi tải rút hết (136–250) |
|---|---|---|
| Request/giây | 99,3 | 99,9 |
| Login: trung vị / p95 / p99 / max | 2 / 7 / 12 / 14 | 3 / 12 / 29 / 323 |
| Checkout: trung vị / p95 / p99 / max | 6 / 13 / 18 / 23 | 7 / 29 / 33 / 392 |

Khác với lượt chạy bằng pin, mẫu chậm của nhóm đột biến **không** tràn sang cửa sổ sau giây 130: mọi mẫu bắt đầu sau giây 130 đều nhanh, kể cả 2111 mẫu cuối của nhóm đột biến.

## 4. Thời gian hồi phục

**Mốc "mức trước đột biến":** p95 của tám khoảng 5 giây trong giai đoạn 20–60.

| | p95 của từng khoảng 5 giây, giây 20–60 | Khoảng dao động | p95 của cả giai đoạn |
|---|---|---|---|
| Login | 6, 8, 10, 11, 4, 5, 8, 7 | 4–11 ms | 7 ms |
| Checkout | 13, 12, 15, 12, 13, 13, 14, 13 | 12–15 ms | 13 ms |

"Đã hồi phục" theo định nghĩa của [báo cáo Spike chính thức, mục 4](10_ket_qua_spike.md) là p95 của khoảng 5 giây không vượt khoảng dao động trước đột biến.

| Giây | Mẫu của nhóm Đột biến | p95 login | p95 checkout | Không vượt khoảng trước đột biến? |
|---|---|---|---|---|
| 115–120 (đỉnh) | 4525 | 1276 | 431 | Không |
| 120–125 (đỉnh) | 5896 | 4931 | 1912 | Không |
| 125–130 (đỉnh) | 2969 | 3558 | 2242 | Không |
| **130–135** | 2111 | **30** | **23** | Không (cao hơn 2–3 lần) |
| 135–140 | 0 | 30 | 33 | Không |
| 140–145 | 0 | 19 | 33 | Không |
| **145–150** | 0 | **7** | **9** | **Có** |
| 150–155 | 0 | 9 | 212 | Login có, checkout không |
| 155–160 | 0 | 34 | 32 | Không |
| 160–165 | 0 | 19 | 32 | Không |
| 165–170 | 0 | 7 | 10 | Có |

**Kết quả, tách thành hai mức:**

| Mức | Login | Checkout |
|---|---|---|
| Hết quá tải (p95 từ hàng nghìn ms về hàng chục ms) | **Trong vòng 5 giây sau giây 130:** khoảng 125–130 là 3558 ms, khoảng 130–135 là 30 ms | **Trong vòng 5 giây:** 2242 ms → 23 ms |
| Lần đầu p95 nằm trong khoảng dao động trước đột biến | Khoảng 145–150 (15–20 giây sau giây 130) | Khoảng 145–150 |
| Giữ trong khoảng đó cho tới hết | **Không.** Trong 23 khoảng 5 giây từ giây 135 tới 250, 7 khoảng có p95 login vượt 11 ms (12 tới 34 ms) | **Không.** 8 trong 23 khoảng có p95 checkout vượt 15 ms (18 tới 33 ms, và một khoảng 212 ms) |

- **Quá tải chấm dứt ngay khi tải rút.** Mẫu cuối cùng mất từ 1 giây trở lên kết thúc ở giây 129,9. Sau giây 130 không lần login nào mất từ 900 ms trở lên để mở kết nối: hàng chờ không để lại dư âm.
- **Phần còn lại không phẳng như trước đột biến.** p95 login của 114 giây sau khi tải rút hết là 12 ms (trước: 7 ms), p95 checkout 29 ms (trước: 13 ms). Chênh lệch đến từ các đợt nhô 19–34 ms ở các khoảng 135–145, 155–165 và 210–220.
- **Một lần khựng khoảng 0,3 giây ở giây 153,8:** 28 mẫu bắt đầu trong giây 153,8–154,0 mất 124–392 ms, thuộc cả login, search, detail và checkout; đây là nguồn của các giá trị max 323–392 ms và của khoảng 150–155 (p95 checkout 212 ms). Cùng lúc, CPU của luồng chính `node` chỉ 12–15% còn iowait của máy tăng từ 0,1% lên 5,8–6,1%.
- **Không có cơ sở để quy các đợt nhô này cho đột biến.** Các đợt nhô cùng cỡ xuất hiện khi không có đột biến nào: ở lượt Spike chính thức chúng có cả trước đột biến (26 và 35 ms), và ở lượt Soak cắm sạc cùng tối ([báo cáo 15](15_ket_qua_soak.md)) p95 login luân phiên giữa khoảng 11 ms và 26–33 ms theo từng phút suốt 15 phút tải cố định. Tám khoảng 5 giây trước đột biến của lượt này tình cờ không có đợt nào, nên khoảng dao động 4–11 ms hẹp hơn dao động thật của hệ thống. Cũng không loại trừ được: với một lượt chạy, không phân biệt được hai cách giải thích.

**Điều kết quả này cho thấy, và giới hạn của nó:**

- Ở đợt dò và lượt Stress, hệ thống đã quá tải thì không tự hồi phục **khi tải còn nguyên**. Lượt này, cũng như lượt chạy bằng pin, cho thấy **khi tải rút đi thì quá tải chấm dứt trong vòng 5 giây**. Hai lượt ở hai điều kiện nguồn cho cùng một kết luận định tính.
- Độ phân giải là 5 giây, và sau giây 135 mỗi khoảng chỉ có khoảng 100 mẫu login; p95 của 100 mẫu là giá trị lớn thứ sáu, nên dao động mạnh.
- Đỉnh chỉ giữ 60 giây. Không biết sau một lần quá tải dài hơn hệ thống có hồi phục nhanh như vậy không.

Bộ nhớ của backend: RSS của `node` tăng từ 122 lên 180 MB trong giai đoạn đỉnh, giữ 179 MB tới giây 139, rồi giảm xuống 86–102 MB trong 2 giây (giây 140–141) và ở 119–120 MB khi lượt chạy kết thúc.

Chuỗi thời gian quanh đột biến, mỗi dòng 5 giây (đầy đủ ở `results/23120031_Spike_20261201_vuot_nguong.so_lieu.md`):

| Giây | allThreads max | Request/giây | Vòng/giây | Login: trung vị / p95 | Login sau kết nối: trung vị / p95 | Login có Connect ≥ 900 ms (%) | Search: trung vị / p95 / p99 | Cart: trung vị / p95 / p99 | Checkout: trung vị / p95 | Lỗi | CPU luồng chính node TB / max | Lời gọi ghi node (/giây) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 55–60 | 202 | 98 | 18.2 | 2 / 7 | 2 / 7 | 0.0 | 2 / 6 / 11 | 2 / 3 / 3 | 6 / 13 | 0 | 13 / 15 | 578 |
| 60–65 | 1274 | 238 | 133.8 | 2 / 8 | 1 / 8 | 0.0 | 1 / 6 / 10 | 1 / 2 / 4 | 5 / 15 | 0 | 22 / 34 | 1103 |
| 65–70 | 2524 | 832 | 270.2 | 2 / 18 | 2 / 17 | 0.0 | 1 / 10 / 18 | 1 / 5 / 8 | 6 / 15 | 0 | 48 / 60 | 2567 |
| 70–75 | 2602 | 1240 | 252.8 | 427 / 715 | 427 / 715 | 0.0 | 19 / 47 / 56 | 7 / 19 / 24 | 22 / 46 | 0 | 55 / 62 | 4771 |
| 75–80 | 2602 | 1225 | 260.8 | 495 / 678 | 495 / 678 | 0.0 | 19 / 68 / 101 | 8 / 29 / 39 | 22 / 68 | 0 | 50 / 56 | 5074 |
| 80–85 | 2602 | 1268 | 231.4 | 129 / 1170 | 129 / 1170 | 0.0 | 21 / 90 / 131 | 9 / 47 / 64 | 29 / 99 | 0 | 48 / 53 | 4863 |
| 85–90 | 2602 | 1086 | 249.8 | 2136 / 3088 | 1094 / 3028 | 22.4 | 289 / 452 / 520 | 11 / 191 / 267 | 154 / 446 | 0 | 39 / 53 | 4884 |
| 90–95 | 2602 | 1116 | 216.8 | 419 / 1093 | 411 / 1000 | 4.5 | 10 / 42 / 53 | 4 / 22 / 30 | 14 / 53 | 0 | 52 / 55 | 4409 |
| 95–100 | 2602 | 1239 | 182.8 | 111 / 4742 | 111 / 4742 | 0.0 | 43 / 719 / 926 | 37 / 241 / 319 | 352 / 889 | 0 | 39 / 51 | 4507 |
| 100–105 | 2602 | 814 | 305.4 | 691 / 3008 | 596 / 2827 | 40.0 | 9 / 723 / 896 | 32 / 417 / 473 | 508 / 1018 | 0 | 39 / 58 | 4919 |
| 105–110 | 2602 | 1275 | 130.6 | 3 / 192 | 3 / 192 | 0.0 | 3 / 17 / 23 | 1 / 8 / 15 | 7 / 22 | 0 | 50 / 53 | 3947 |
| 110–115 | 2602 | 1018 | 221.4 | 3223 / 4484 | 715 / 4484 | 49.2 | 247 / 1305 / 1473 | 127 / 526 / 607 | 950 / 1477 | 0 | 26 / 40 | 5759 |
| 115–120 | 2602 | 979 | 272.8 | 166 / 1276 | 153 / 321 | 21.9 | 1 / 14 / 21 | 2 / 182 / 292 | 6 / 431 | 0 | 52 / 78 | 4351 |
| 120–125 | 2602 | 1274 | 83.0 | 3928 / 4931 | 3928 / 4931 | 0.0 | 1 / 1110 / 1902 | 1 / 332 / 514 | 573 / 1912 | 0 | 41 / 49 | 4470 |
| 125–130 | 2602 | 645 | 342.0 | 1229 / 3558 | 138 / 3558 | 50.9 | 5 / 2145 / 2308 | 436 / 1032 / 1149 | 1618 / 2242 | 0 | 34 / 85 | 5598 |
| 130–135 | 2047 | 518 | 91.6 | 2 / 30 | 2 / 30 | 0.0 | 1 / 6 / 14 | 1 / 4 / 8 | 5 / 23 | 0 | 33 / 62 | 1605 |
| 135–140 | 202 | 100 | 23.4 | 3 / 30 | 3 / 30 | 0.0 | 3 / 28 / 29 | 2 / 2 / 4 | 21 / 33 | 0 | 15 / 18 | 751 |
| 140–145 | 202 | 100 | 17.4 | 2 / 19 | 2 / 19 | 0.0 | 2 / 16 / 33 | 1 / 2 / 3 | 6 / 33 | 0 | 15 / 16 | 438 |

Diễn biến:

- **Giây 60–70 (đang tăng tải):** bình thường. Tới 270 lần login mỗi giây mà p95 chỉ 18 ms.
- **Giây 70–85:** login chậm ngay khi đủ 2600 VU: trung vị 427–495 ms, p95 dưới 1 giây ở hai khoảng đầu và 1170 ms ở khoảng 80–85. Chưa có gói SYN nào phải gửi lại; thời gian chờ nằm sau khi kết nối đã mở. Bốn bước còn lại vẫn nhanh (p95 checkout 46–99 ms). Throughput ở mức cao nhất của lượt: 1225–1268 request/giây.
- **Từ giây 85:** quá tải nặng và dao động. Bắt đầu có gửi lại SYN (22% số lần login ở khoảng 85–90); số vòng mới mỗi giây nhảy giữa 83 và 342; xen giữa là những khoảng gần như bình thường (105–110: p95 login 192 ms).
- **Giây 130–135:** tải rút, mọi mẫu mới đều nhanh.

Thứ tự này giống lượt Stress và đợt dò: login chờ sau khi kết nối trước, gửi lại SYN xuất hiện sau ([báo cáo dò, mục 6](04_do_diem_gay.md)).

## 5. Đơn hàng trong DB

| | Số lượng |
|---|---|
| Mẫu checkout thành công trong `.jtl` (cả lượt) | 17 152 |
| Đơn hàng trong DB sau khi chạy (`orders_in_db_after`) | 17 152 |
| Chênh lệch | 0 |

Con số trong DB do `run_scenario.sh` đếm ngay sau khi JMeter dừng. File SQLite của lượt này không còn để đếm lại, vì lượt Soak chạy sau đó đã khởi động lại backend.

## 6. Tài nguyên và máy sinh tải

| Giai đoạn | CPU `node` TB / max (% một lõi) | CPU luồng chính `node` TB / max | CPU `java` TB / max | CPU máy bận TB / max (% của 8 lõi) | iowait TB / max | RSS `node` đầu → cuối (MB) | Lời gọi ghi `node` TB (/giây) | Xung nhịp TB (MHz) | Nhiệt độ max (°C) | Hạ xung do nhiệt | CPU tiến trình khác TB / max (% một lõi) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Trước đột biến | 18,3 / 26 | 13,4 / 17 | 27,1 / 44 | 14,3 / 16,9 | 0,9 / 1,4 | 83 → 87 | 596 | 1174 | 83 | 1 | 69 / 78 |
| Tăng đột biến | 48,0 / 86 | 34,7 / 60 | 96,2 / 181 | 24,7 / 38,7 | 1,1 / 1,8 | 90 → 122 | 1835 | 2559 | 92 | 144 | 53 / 72 |
| Trong đột biến | 60,9 / 122 | **43,7 / 85** | 39,7 / 233 | 19,0 / 47,8 | 5,9 / 10,0 | 122 → 180 | 4796 | 3044 | 95 | 496 | 51 / 106 |
| Sau khi tải rút hết | 19,9 / 28 | 14,9 / 18 | 7,4 / 19 | 14,2 / 15,6 | 1,3 / 6,1 | 180 → 120 | 604 | 1056 | 70 | 0 | 87 / 97 |

- **Luồng chính của `node` không ở trần:** trung bình 43,7% một lõi ở giai đoạn đỉnh, dù p95 login là 3808 ms. Đây là cùng một nghịch lý đã ghi ở đợt dò và lượt Stress (bậc 2600 VU: 47,6%): request phải chờ trong khi luồng xử lý chưa bận hết. Nguyên nhân chưa được xác định.
- **iowait tăng** từ khoảng 1% lên trung bình 5,9% (cao nhất 10%) ở giai đoạn đỉnh, cùng lúc `node` ghi 4796 lần mỗi giây.
- **CPU nóng tới 95 °C và bị hạ xung 496 lần trong 60 giây đỉnh.** Xung nhịp trung bình vẫn là 3044 MHz.
- **JMeter gửi đúng nhịp:** quãng nghỉ thực tế giữa các mẫu trung bình 1998 ms ở giai đoạn đỉnh (cấu hình 2000 ms), dài nhất vượt cấu hình 34 ms. Có 37 lần GC dừng, lần lâu nhất 44 ms. RSS của `java` lớn nhất 2178 MB; RAM khả dụng không xuống dưới 9172 MB.
- **Phần mềm quay màn hình và các tiến trình khác chiếm trung bình 0,51–0,87 lõi.** Máy bận nhiều nhất 47,8% của 8 lõi; còn lõi rảnh.

## 7. So sánh

### 7.1 Cùng tải, khác nguồn điện: lượt này so với lượt chạy bằng pin

Hai lượt dùng cùng file plan, cùng lệnh, cùng dữ liệu, cùng máy, cách nhau 55 phút.

| | Chạy bằng pin (20:44, [báo cáo 12](12_ket_qua_spike_vuot_nguong.md)) | Cắm sạc (21:39, lượt này) |
|---|---|---|
| `ac_online` / `epp` | 0 / `balance_power` | 1 / `balance_performance` |
| Xung nhịp CPU trung bình ở đỉnh | 1869 MHz | 3044 MHz |
| Nhiệt độ cao nhất / số lần hạ xung do nhiệt | 66 °C / 0 | 95 °C / 1394 |
| CPU của các tiến trình khác (gồm phần mềm quay màn hình) | 0,83–1,01 lõi | 0,51–0,87 lõi |
| **Trước đột biến (200 VU):** request/giây | 99,5 | 99,3 |
| Trước đột biến: p95 login / checkout | 10 / 15 ms | 7 / 13 ms |
| **Tăng đột biến (10 giây):** p95 login | 324 ms | 14 ms |
| **Đỉnh (2600 VU):** request/giây | 885,1 | **1098,2** |
| Đỉnh: lỗi | **789** (6,95% của login) | **0** |
| Đỉnh: login trung vị / p95 / p99 / max | 3208 / 8095 / 10 761 / 15 547 ms | 590 / 3808 / 4675 / 5065 ms |
| Đỉnh: checkout trung vị / p95 | 699 / 2062 ms | 58 / 1673 ms |
| Đỉnh: p95 search / detail / cart | 372 / 653 / 543 ms | 372 / 712 / 333 ms |
| Đỉnh: login mất ≥ 900 ms để mở kết nối | 5182 / 11 345 (46%) | 2655 / 13 748 (19%) |
| Hàng chờ nhận kết nối tràn / gói SYN gửi lại (cả lượt) | 20 384 / 13 637 | 4792 / 4341 |
| Đỉnh: CPU luồng chính `node` TB / max | 57,9% / 94% | 43,7% / 85% |
| Đỉnh: lời gọi ghi của `node` mỗi giây | 3403 | 4796 |
| RSS `node` ở đỉnh | 121 → 181 MB | 122 → 180 MB |
| Nhóm đột biến rút xong | giây 135,1 | giây 132,8 |
| **Sau khi tải rút hết (136–250):** p95 login / checkout | 10 / 17 ms | 12 / 29 ms |
| Đơn hàng trong DB = checkout thành công | 14 426 = 14 426 | 17 152 = 17 152 |
| 2400 thread khởi động trong | 9,60 giây | 9,60 giây |

Đọc bảng:

- **Ở 200 VU hai lượt gần như nhau.** Nguồn điện không tạo khác biệt đáng kể khi hệ thống còn dư sức.
- **Ở 2600 VU, cắm sạc cho kết quả tốt hơn rõ:** throughput cao hơn 24%, không lỗi thay vì 789 lỗi, p95 login bằng chưa tới một nửa.
- **Nhưng cắm sạc không làm hết quá tải:** p95 login vẫn là 3808 ms và 19% số lần login vẫn phải gửi lại SYN. Kết luận "2600 VU là mức quá tải" vì vậy không phải hệ quả của việc dùng pin.
- **Kết luận định tính của lượt chạy bằng pin được lặp lại:** quá tải chấm dứt ngay khi tải rút; số đơn hàng khớp; JMeter khởi động kịp 2400 thread.
- **Giới hạn:** mỗi điều kiện chỉ có một lượt. Hai lượt còn khác nhau ở phần CPU mà phần mềm quay màn hình chiếm (0,83–1,01 so với 0,51–0,87 lõi) và ở nhiệt độ máy, nên không thể quy toàn bộ chênh lệch cho riêng nguồn điện.

### 7.2 So với các lần đo cắm sạc ở cùng mức 2600 VU

| | Dò, 2600 VU (30/11) | Stress, bậc 5 (2600 VU, 01/12) | Lượt này, đỉnh 2600 VU |
|---|---|---|---|
| Cách tăng tải | 60 giây từ 0 | 30 giây từ 2200 | **10 giây từ 200** |
| Phần mềm quay màn hình | Không | Không | Có |
| Request/giây | 1088,1 | 1269,5 | 1098,2 |
| p95 login / checkout | 4350 / 2401 ms | 1033 / 55 ms | 3808 / 1673 ms |
| Lỗi của login | 0 | 0 | 0 |
| Hàng chờ kết nối tràn | 13 546 lần | (cả lượt Stress: 27 405) | 4792 lần |
| p95 login vượt 1 giây | Sau khoảng 45 giây giữ | Sau khoảng 75 giây giữ | **10–15 giây sau khi lên đủ** (khoảng 80–85) |

Ba lần đo cắm sạc ở 2600 VU đều quá tải và đều không có lỗi; throughput 1088–1270 request/giây. Lượt này quá tải sớm hơn hai lần kia. Nó cũng là lần tăng tải gấp nhất và là lần duy nhất có phần mềm quay màn hình, nên không tách được hai yếu tố đó.

### 7.3 So với lượt Spike chính thức

| | Spike chính thức (đỉnh 1800 VU) | Lượt này (đỉnh 2600 VU) |
|---|---|---|
| Request/giây ở đỉnh | 894,4 | 1098,2 |
| Request/giây mỗi VU | 0,497 | 0,422 |
| p95 login ở đỉnh | 43 ms | 3808 ms |
| p95 login trong 10 giây tăng tải | 8 ms | 14 ms |
| Lỗi | 0 | 0 |
| Số lần login mỗi giây trong 5 giây dồn dập nhất (giây 65–70) | 189,0 | 270,2 |
| Hết quá tải sau khi tải rút | Không quá tải | Trong vòng 5 giây |

Thêm 800 người dùng (44%) chỉ thêm được 23% throughput, và đổi lại p95 login tăng từ 43 lên 3808 ms.

### 7.4 Ba dự đoán ghi trước khi chạy

| Dự đoán ([báo cáo plan Spike, mục 3](07_plan_spike.md)) | Kết quả ở lượt cắm sạc |
|---|---|
| Chưa biết JMeter có khởi động kịp 240 thread/giây | Kịp: 2400 thread trong 9,6 giây |
| Login sẽ chậm ngay từ lúc đột biến ập vào, vì số kết nối mới (khoảng 260 mỗi giây) vượt mức 240–250 mà đợt dò ước lượng là trần | **Không đúng như đã viết.** Trong 10 giây tăng tải login không chậm, kể cả 5 giây có 270 kết nối mới mỗi giây (p95 18 ms). Login chỉ chậm từ giây 70, khi bốn bước còn lại của 2400 người dùng mới cũng tới nơi và tổng tải lên khoảng 1240 request/giây |
| Hệ thống có thể quá tải trong 60 giây ở đỉnh, cũng có thể không | Quá tải, từ 10–15 giây sau khi lên đủ |

Về dự đoán thứ hai: quan sát này không hợp với cách hiểu "backend có một trần 240–250 kết nối mới mỗi giây", vì 270 kết nối mỗi giây đã được phục vụ bình thường trong 5 giây khi tổng tải còn thấp. Nó hợp hơn với cách hiểu rằng giới hạn nằm ở tổng lượng việc của backend. Đây là một quan sát dài 5 giây ở một lượt chạy; chưa đủ để bác bỏ hẳn ước lượng của đợt dò. Ở lượt chạy bằng pin dự đoán này "có vẻ đúng" (p95 login 324 ms trong lúc tăng tải), và báo cáo 12 đã ghi rằng CPU chậm cũng đủ để gây ra điều đó.

## 8. Tình trạng lockout

File SQLite của lượt này đã bị thay khi lượt Soak khởi động lại backend 13 phút sau, nên **không đọc được trạng thái khóa từ DB**. Từ `.jtl`:

| | Số lượng |
|---|---|
| Mẫu của nhánh đăng nhập sai | 227, tất cả `success=true` |
| Mã 401 (sai mật khẩu, được tính vào bộ đếm) | 60 = 20 tài khoản × 3 lần |
| Mã 403 (tài khoản đang khóa) | 167 |
| Tài khoản luồng chính nhận 401 hoặc 403 | 0 trên 19 587 lần login |

Con số 60 lần 401 trùng với lượt chạy bằng pin, ở đó DB đọc được và cho `login_attempts` bằng 6 ở cả 20 tài khoản. Dữ liệu đã được reset bởi chính lượt Soak (backend khởi động lại và seed lại), và một lần nữa sau lượt Soak ([báo cáo 15, mục 7](15_ket_qua_soak.md)).

## 9. Ảnh cắt từ video

Sinh viên quay video toàn bộ lượt chạy (`~/Videos/2026-12-01 21-38-51.mp4`, 1280×720, 322,2 giây, bắt đầu quay lúc 21:38:51,9). Video gốc không nằm trong repo. Tám khung hình được cắt bằng `ffmpeg`, và **từng ảnh đã được mở xem trước khi đặt tên**.

Mốc 0 của test (21:39:11,828) ứng với giây 19,9 của video. Giây của test được kiểm lại bằng dòng `Uptime` của `htop` trong từng khung hình (mốc 0 ứng với `Uptime` 01:03:56); hai cách lệch nhau không quá 1 giây.

| Ảnh | Giây của test | `Uptime` trong ảnh | Nội dung thấy được trong ảnh |
|---|---|---|---|
| [`01_giay040_truoc_dot_bien_200VU.png`](../evidence/spike_vuot_nguong/01_giay040_truoc_dot_bien_200VU.png) | 40 | 01:04:36 | Lệnh chạy có `-JburstVu=2400`; dòng `nguồn điện: ac_online = 1, epp = balance_performance`; `node server.js` (PID 21533) 13,9% CPU, RES 104M |
| [`02_giay066_dang_tang_dot_bien.png`](../evidence/spike_vuot_nguong/02_giay066_dang_tang_dot_bien.png) | 66 | 01:05:02 | `summary = 3722 in 00:00:48 ... Err: 0`; `node` 46,7% CPU, RES 105M; các lõi CPU bận 16–27% |
| [`03_giay076_vua_len_du_2600VU.png`](../evidence/spike_vuot_nguong/03_giay076_vua_len_du_2600VU.png) | 75–76 | 01:05:11 | `node` 71,3% CPU, RES 152M; chưa có dòng `summary` mới |
| [`04_giay100_dinh_2600VU_khong_loi.png`](../evidence/spike_vuot_nguong/04_giay100_dinh_2600VU_khong_loi.png) | 100 | 01:05:36 | `summary + 16467 in 00:00:30 = 548.9/s Avg: 59 ... Max: 797 Err: 0 (0.00%) Active: 2602 Started: 2602`; `node` 43,7% CPU, RES 173M |
| [`05_giay126_cuoi_dinh_khong_loi.png`](../evidence/spike_vuot_nguong/05_giay126_cuoi_dinh_khong_loi.png) | 126 | 01:06:02 | `summary + 34063 in 00:00:30 = 1135.4/s Avg: 298 ... Max: 4950 Err: 0 (0.00%) Active: 2602`; `node` 39,6% CPU, RES 178M; 3277 thread trên máy |
| [`06_giay137_vua_roi_ve_nen.png`](../evidence/spike_vuot_nguong/06_giay137_vua_roi_ve_nen.png) | 137 | 01:06:13 | Số thread trên máy giảm còn 877; `node` 16,0% CPU, RES 179M |
| [`07_giay192_sau_dot_bien_200VU.png`](../evidence/spike_vuot_nguong/07_giay192_sau_dot_bien_200VU.png) | 192 | 01:07:08 | `summary + 3028 in 00:00:30 = 100.9/s Avg: 7 ... Max: 392 Err: 0 ... Active: 202 ... Finished: 2400`; `node` 20,0% CPU, RES 120M |
| [`08_sau_khi_xong_meta_json.png`](../evidence/spike_vuot_nguong/08_sau_khi_xong_meta_json.png) | sau khi xong (khoảng giây 270) | 01:08:26 | Dòng tổng `summary = 90456 in 00:04:12 = 358.3/s Avg: 269 ... Max: 5065 Err: 0 (0.00%)`; nội dung `meta.json` (có `"ac_online": "1"`, `"epp": "balance_performance"`, `"allow_battery": "0"`); dòng `xong`; `htop` không còn tiến trình `server.js` |

- **Mọi khung hình đều có terminal chạy JMeter và `htop` lọc theo `server.js` trong cùng khung.**
- **Số trên ảnh khớp với `.jtl` và file ghi tài nguyên:** PID 21533 trùng `node_pid`; RES 104M → 152M → 173M → 178M → 179M → 120M trùng với cột RSS của `monitor.csv` ở cùng giây (104, 154, 173, 178, 179, 120 MB); dòng tổng 90 456 mẫu, max 5065 ms, 0 lỗi trùng với `.jtl`; `Max: 392` ở ảnh 07 là lần khựng ở giây 153,8 (mục 4).
- **CPU của `node` trong ảnh là 40–71%,** không gần 100% như ở lượt chạy bằng pin (98,8%).
- **Ảnh 01 và 08 là bằng chứng trực tiếp rằng lượt này chạy khi cắm sạc.**

## 10. Giới hạn

| Nội dung | Tình trạng |
|---|---|
| Chỉ một lượt chạy khi cắm sạc | Không có lượt lặp lại; so sánh pin với cắm sạc là một lượt với một lượt |
| Có phần mềm quay màn hình | Chiếm trung bình 0,51–0,87 lõi; đợt dò và lượt Stress không có |
| CPU bị hạ xung do nhiệt | 496 lần trong 60 giây đỉnh, nhiệt độ tới 95 °C; không biết kết quả sẽ ra sao trên máy tản nhiệt tốt hơn |
| "Về lại mức trước đột biến" | Đúng ở mức chục ms; không đúng nếu đòi p95 của mọi khoảng 5 giây nằm trong 4–11 ms (mục 4). Không quy được phần chênh cho đột biến |
| Đỉnh chỉ giữ 60 giây | Kết luận về hồi phục áp dụng cho một lần quá tải dài 60 giây |
| Trạng thái lockout trong DB | Không đọc được (mục 8); chỉ có số liệu từ `.jtl` |
| Nguyên nhân gốc của quá tải | Chưa xác định. Lượt này thêm một quan sát (mục 7.4) nhưng không phân biệt được các giả thuyết ở [báo cáo dò, mục 6.3](04_do_diem_gay.md) |
| HTML report | Percentile trong HTML report tính trên 20 000 mẫu cuối của mỗi sampler ([báo cáo Stress, mục 3.5](09_ket_qua_stress.md)); mỗi sampler của lượt này có dưới 20 000 mẫu nên bảng tổng của nó là của cả lượt, trộn ba giai đoạn |
| Report view trong GUI cho lượt này | Chưa có, và không bắt buộc: đây là lượt bổ sung |
