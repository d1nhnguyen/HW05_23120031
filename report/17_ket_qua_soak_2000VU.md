# Kết quả lượt Soak bổ sung ở 2000 VU (giữ 15 phút), chạy khi cắm sạc

- **Đây là lượt bổ sung, không thay cho lượt Soak 1500 VU** ở [báo cáo 15](15_ket_qua_soak.md).
- **Câu hỏi, định nghĩa và dự đoán đã được ghi và commit trước khi chạy** ở [báo cáo 16](16_plan_soak_2000VU.md) (commit `20de438`, 22:40); báo cáo này so kết quả với chúng ở mục 6.
- **Plan:** [`test-plans/23120031_Soak_20261201.jmx`](../test-plans/23120031_Soak_20261201.jmx), không sửa, chạy với `-Jvu=2000`.
- **Lượt chạy:** một lần, 22:42:29–22:59:31 ngày 01/12/2026, do sinh viên tự chạy trên terminal, có phần mềm quay màn hình chạy suốt lượt. `meta.json` ghi `ac_online: 1`, `epp: balance_performance`.
- **File `.jtl` không bị sửa, lọc hay cắt.** Bản thô nặng 135 MB nên repo giữ bản nén `.jtl.gz` (mục 1).

## 0. Tóm tắt

| Câu hỏi của báo cáo 16 | Trả lời |
|---|---|
| 1. 2000 VU có giữ được 15 phút không? | **Có.** Không phút nào trong 15 phút giữ tải chạm tiêu chí "gãy". 996,4 request/giây, **0 lỗi trên 958 000 mẫu.** p95 login theo từng phút từ 32 tới 101 ms, p95 checkout từ 21 tới 35 ms; ngưỡng gãy là 1000 ms |
| 2. Nếu sụp thì ở phút thứ mấy, có tự hồi phục không? | **Không sụp,** nên câu hỏi này không được trả lời. Có một lần khựng khoảng 2 giây ở giây 720–722 (phút giữ tải thứ 11): 299 lần login mất từ 500 ms trở lên, 21 lần trên 1 giây, lâu nhất 1029 ms. Một đợt nhỏ hơn ở giây 987,9 (phút thứ 15): 14 lần login mất 505–523 ms. Cả hai tự hết và không làm phút nào thành phút gãy |
| 3. RSS cuối lượt? | **280 MB ở giây 1020,** lớn nhất 283 MB một giây sau đó. Tăng đều +7,99 MB mỗi phút (R² = 0,998), không đi ngang. Sau khi hết tải về 100 MB trong khoảng 15 giây |

**Dự đoán chính của tôi (Claude) sai:** tôi đã đoán với mức tin khoảng 60% rằng sẽ có ít nhất một phút gãy. Các dự đoán về lỗi, throughput và RSS thì đúng (mục 6).

**Mức endurance đã chứng minh tăng từ 748,6 lên 996,4 request/giây** (2000 VU, 199,3 vòng workflow mỗi giây, 15 phút, 0 lỗi).

**Ngưỡng endurance, ghi cả hai đầu:**

| | Mức tải | Bằng chứng |
|---|---|---|
| Đầu dưới: đã chứng minh giữ được | **2000 VU, 996 request/giây, 15 phút, 0 lỗi** | Lượt này |
| Đầu trên: đã thấy gãy | **2600 VU** (p95 login ≥ 1 giây) | Stress bậc 5: p95 login 1033 ms sau khoảng 75 giây giữ ([báo cáo 09](09_ket_qua_stress.md)); Spike vượt ngưỡng cắm sạc: p95 login 3808 ms từ 10–15 giây sau khi lên đủ ([báo cáo 14](14_ket_qua_spike_vuot_nguong_cam_sac.md)); đợt dò: 4350 ms |
| Khoảng giữa: 2200–2400 VU | Chưa có bài soak | 2200 VU sạch trong 90 giây ở Stress nhưng gãy ở đợt dò; 2400 VU chỉ có một lượt dò 120 giây (p95 login 583 ms) |
| Bộ nhớ | **RSS của backend lên 283 MB và vẫn đang tăng khoảng 8 MB mỗi phút khi lượt chạy kết thúc; chưa thấy trần** | Mục 4 |

Ngưỡng endurance thật vì vậy nằm đâu đó từ 2000 tới dưới 2600 VU; các lượt đã chạy không thu hẹp được hơn. Hai đầu không cùng loại bằng chứng: đầu dưới là 15 phút giữ tải, đầu trên là các lần giữ 60–120 giây.

Hai điều kèm theo:

- **Hệ thống ở 2000 VU đã "suy giảm" theo tiêu chí của [báo cáo dò, mục 1.3](04_do_diem_gay.md):** p95 login 45 ms, vượt ngưỡng 25 ms. Nó không gãy, nhưng không còn thoải mái như ở 1500 VU (p95 login 21 ms).
- **Đây là kết quả của một lượt.** Ở đợt dò, 2000 VU đã cho một lượt sạch và một lượt gãy. Lượt này thêm một lượt sạch, dài hơn nhiều; nó không chứng minh rằng lượt nào ở 2000 VU cũng sạch.

## 1. Lượt chạy

Lệnh, đúng như trong báo cáo 16, không có `FORCE=1` và không có `ALLOW_BATTERY=1`:

```
D=$(date +%Y%m%d)
REPORT_DIR=reports/23120031_Soak_2000VU_$D MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Soak_20261201 results/23120031_Soak_2000VU_$D -Jvu=2000
```

Ngày chạy thật là 01/12/2026, nên tên kết quả là `23120031_Soak_2000VU_20261201`. Các file của lượt 1500 VU (`23120031_Soak_20261201.*`) không bị đụng tới.

| File | Nội dung |
|---|---|
| [`results/23120031_Soak_2000VU_20261201.jtl.gz`](../results/23120031_Soak_2000VU_20261201.jtl.gz) | Log thô nén bằng gzip, 10 650 493 byte |
| `results/23120031_Soak_2000VU_20261201.jtl` | Log thô, 958 000 mẫu, 135 327 733 byte. **Không nằm trong repo** (trong `.gitignore`); còn nguyên trên đĩa của sinh viên |
| [`reports/23120031_Soak_2000VU_20261201/`](../reports/23120031_Soak_2000VU_20261201/index.html) | HTML report do JMeter sinh |
| `results/23120031_Soak_2000VU_20261201.console.log`, `.jmeter.log`, `.gc.log`, `.backend.log` | Log của JMeter và của backend |
| `results/23120031_Soak_2000VU_20261201.monitor.csv`, `.meta.json` | Tài nguyên mỗi giây, thông tin lượt chạy |
| `results/23120031_Soak_2000VU_20261201.hinh_dang.txt`, `.so_lieu.md`, `.so_lieu.json` | Kết quả của hai script phân tích |

```
035e06961cf9e81f26ea79fa973eed4d2a98c9b0587cdb507664df3c32537c2d  results/23120031_Soak_2000VU_20261201.jtl      (bản thô; băm trước khi phân tích và sau khi phân tích giống nhau)
135a32efe1f368bf89626c1e9beed30beaf2386d656b083b56e11613b0d87138  results/23120031_Soak_2000VU_20261201.jtl.gz   (gzip -k -n -9)
035e06961cf9e81f26ea79fa973eed4d2a98c9b0587cdb507664df3c32537c2d  zcat results/23120031_Soak_2000VU_20261201.jtl.gz | sha256sum
```

Để chạy lại phân tích từ repo: `gunzip -k results/23120031_Soak_2000VU_20261201.jtl.gz` rồi dùng các lệnh ở mục 2 và 3.

Nội dung `meta.json`:

```json
{"plan": "23120031_Soak_20261201", "jmeter_args": "-Jvu=2000", "accounts": 3500, "heap": "2g",
 "started": "2026-12-01T22:42:28+07:00", "ended": "2026-12-01T22:59:57+07:00", "wall_s": 1049,
 "node_pid": 31972, "node_alive_after": true, "orders_in_db_after": 190618,
 "jmeter_log_errors": 0, "jmeter_oom": 0,
 "mem_avail_before_mb": 11589, "listen_overflows": 0, "syn_retrans": 2,
 "thermal_throttle_events": "3182",
 "power_profile": "balanced", "ac_online": "1",
 "governor": "powersave",
 "epp": "balance_performance",
 "no_turbo": "0", "hostname": "home",
 "ac_online_at_start": "1", "epp_at_start": "balance_performance", "allow_battery": "0"}
```

- **Cắm sạc cả lúc bắt đầu lẫn lúc kết thúc;** `jmeter_args` ghi `-Jvu=2000`.
- Backend còn sống sau khi chạy; log của JMeter không có dòng `ERROR` và không có `OutOfMemoryError`.
- **Hàng chờ nhận kết nối không tràn lần nào;** 2 gói SYN gửi lại trong cả lượt.
- **`thermal_throttle_events` là 3182 cho cả lượt, nhưng chỉ 86 lần rơi vào 15 phút giữ tải.** Phần còn lại thuộc hai phút ramp-up (506 lần; phút đầu CPU ở 95 °C) và phút sau khi hết tải, khi JMeter sinh HTML report.

## 2. Hình dạng tải thực tế

```
python3 scripts/load_shape.py results/23120031_Soak_2000VU_20261201.jtl \
  --jmeter-log results/23120031_Soak_2000VU_20261201.jmeter.log \
  --group "Luồng chính:0:120:1020:2000" --group "Đăng nhập sai:0:1:1020:2"
```

Mốc 0 là dòng `Running the test!` của log (22:42:29,229). Mẫu đầu tiên của `.jtl` bắt đầu 2,1 giây sau mốc này.

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Luồng chính           2000                   0.3                  120.2               1017.4
  Đăng nhập sai            2                   2.5                    3.0               1021.1

Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |    Luồng chính |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
      80-90 |    1496 / 1499 |          2 / 2 |           1501 |          1498 |       1498 |    696.5 |
    100-110 |    1829 / 1832 |          2 / 2 |           1834 |          1831 |       1831 |    866.3 |
    110-120 |    1996 / 1999 |          2 / 2 |           2001 |          1998 |       1998 |    948.6 |
   990-1000 |    2000 / 2000 |          2 / 2 |           2002 |          2002 |       2002 |   1000.4 |
  1000-1010 |    2000 / 2000 |          2 / 2 |           2002 |          2002 |       2002 |    996.4 |
  1010-1020 |    2000 / 2000 |          2 / 2 |           2002 |          2002 |       2002 |    993.5 |
  1020-1030 |       1428 / 0 |          2 / 0 |              0 |          1430 |       1430 |    146.6 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

(Lược bớt các dòng giữa; bảng đầy đủ ở `results/23120031_Soak_2000VU_20261201.hinh_dang.txt`.)

**JMeter giữ được 2002 thread trong 17 phút,** điều báo cáo 16 ghi là chưa kiểm chứng. Thread thứ 2000 khởi động ở giây 120,2. Quãng nghỉ thực tế giữa các mẫu trung bình 1998 ms (cấu hình 2000 ms), dài nhất vượt cấu hình 19 ms. Có 89 lần GC dừng, lần lâu nhất 40 ms. RSS của `java` lớn nhất 2146 MB; RAM khả dụng không xuống dưới 9089 MB.

## 3. Câu hỏi 1 và 2: có giữ được không, có sụp không

```
python3 scripts/analyze_run.py results/23120031_Soak_2000VU_20261201 --series 60 \
  --window "Giữ tải (cả 15 phút):120:1020" \
  --window "3 phút đầu của giữ tải:120:300" --window "3 phút cuối của giữ tải:840:1020"
```

Một mẫu thuộc cửa sổ nếu nó bắt đầu trong cửa sổ đó; percentile theo nearest-rank trên cột `elapsed`; tỉ lệ lỗi tính trên số mẫu của chính sampler. Thời gian tính bằng ms.

Cả 15 phút giữ tải (giây 120–1020):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 179353 | 199.3 | 14.3 | 7 | 30 | 45 | 118 | 1029 | 0 | 0.00 | 200: 179353 |
| 02 GET /api/products?search= | 179347 | 199.3 | 7.7 | 5 | 18 | 24 | 43 | 256 | 0 | 0.00 | 200: 179347 |
| 03 GET /api/products/{id} | 179339 | 199.3 | 8.1 | 5 | 19 | 25 | 45 | 263 | 0 | 0.00 | 200: 179339 |
| 04 POST /api/cart | 179342 | 199.3 | 2.9 | 1 | 7 | 10 | 18 | 131 | 0 | 0.00 | 200: 179342 |
| 05 POST /api/checkout | 179371 | 199.3 | 10.3 | 7 | 21 | 27 | 46 | 253 | 0 | 0.00 | 200: 179371 |
| 01x POST /api/login (sai mật khẩu) | 902 | 1.0 | 13.2 | 6 | 26 | 41 | 110 | 781 | 0 | 0.00 | 401: 100, 403: 802 |

Năm bước của workflow cộng lại: 896 752 mẫu, **996,4 request/giây, 0 lỗi;** 199,28 vòng mỗi giây; 0,498 request/giây mỗi người dùng ảo (mức ở 50 VU: 0,495).

### 3.1 Từng phút so với tiêu chí "gãy"

| Phút giữ tải | Giây | Request/giây | p95 login | p99 login | Max login | p95 checkout | Lỗi | Gãy? |
|---|---|---|---|---|---|---|---|---|
| 1 | 120–180 | 996 | 62 | 113 | 226 | 35 | 0 | Không |
| 2 | 180–240 | 997 | 33 | 71 | 168 | 22 | 0 | Không |
| 3 | 240–300 | 1000 | 39 | 114 | 191 | 22 | 0 | Không |
| 4 | 300–360 | 994 | 39 | 79 | 205 | 26 | 0 | Không |
| 5 | 360–420 | 995 | 35 | 75 | 116 | 24 | 0 | Không |
| 6 | 420–480 | 996 | 63 | 112 | 175 | 31 | 0 | Không |
| 7 | 480–540 | 997 | 50 | 108 | 197 | 26 | 0 | Không |
| 8 | 540–600 | 996 | 38 | 100 | 221 | 25 | 0 | Không |
| 9 | 600–660 | 996 | 44 | 127 | 218 | 27 | 0 | Không |
| 10 | 660–720 | 997 | 39 | 76 | 138 | 25 | 0 | Không |
| **11** | 720–780 | 993 | **101** | **739** | **1029** | 33 | 0 | Không |
| 12 | 780–840 | 998 | 32 | 75 | 163 | 21 | 0 | Không |
| 13 | 840–900 | 998 | 49 | 126 | 227 | 29 | 0 | Không |
| 14 | 900–960 | 997 | 32 | 73 | 168 | 22 | 0 | Không |
| 15 | 960–1020 | 996 | 72 | 297 | 523 | 31 | 0 | Không |

**Không phút nào là phút gãy** (p95 login hoặc checkout ≥ 1000 ms, hoặc lỗi ≥ 1%). Phút xấu nhất là phút 11, với p95 login 101 ms, bằng một phần mười ngưỡng. Throughput giữ ở 993–1000 request/giây suốt 15 phút. Không lần login nào mất từ 900 ms trở lên để mở kết nối.

### 3.2 Lần khựng ở giây 720–722

| | |
|---|---|
| Mẫu mất từ 500 ms trở lên trong cả lượt | 377, trong đó 375 là login và 2 là login sai mật khẩu |
| Bắt đầu trong giây 720–722 | 299 mẫu (31 + 197 + 71) |
| Mất từ 1 giây trở lên | 21 mẫu, tất cả là login bắt đầu ở giây 720,9–721,0; lâu nhất 1029 ms |
| Đợt thứ hai, trong giai đoạn giữ tải | **14 lần login bắt đầu ở giây 987,87–987,92** (22:58:57), mất 505–523 ms, xong trước giây 988,5. Theo mốc 0 là mẫu đầu tiên của `.jtl` (muộn hơn 2,1 giây) thì đó là giây 985,76–985,80 |
| Ngoài giai đoạn giữ tải | 64 mẫu ở giây 1020, lúc JMeter dừng 2000 thread |
| Search, detail, cart, checkout | Không mẫu nào tới 500 ms trong cả lượt (lớn nhất 263 ms) |

- **Chỉ login bị ảnh hưởng.** Login là bước duy nhất mở kết nối TCP mới; bốn bước còn lại dùng lại kết nối đó.
- **Trong hai giây đó,** CPU của luồng chính `node` giảm từ 46% xuống 40% rồi 30%, iowait của máy tăng từ 5,5% lên 8,8% (giá trị cao nhất của giai đoạn giữ tải), số lời gọi ghi của `node` giảm từ khoảng 4580 xuống 3824 mỗi giây. Backend làm ít việc hơn trong lúc request đang chờ, giống mô tả ở đợt dò và lượt Stress, nhưng ở đây chỉ kéo dài 2 giây.
- **JMeter có một lần GC dừng 26 ms** ở cùng giây đó; 26 ms không giải thích được độ trễ 500–1029 ms.
- **Đợt thứ hai (giây 987,9) nhỏ hơn nhưng cùng dạng:** chỉ login bị ảnh hưởng, thời gian mở kết nối vẫn dưới 2 ms (thời gian chờ nằm sau khi kết nối đã mở), và trong giây đó số lời gọi ghi của `node` giảm từ khoảng 4700 xuống 3569, CPU luồng chính từ 47% xuống 42%, iowait tăng từ 5,1% lên 6,4–6,9%. Đợt này là nguồn của giá trị max 523 ms và p99 297 ms ở phút 15 (bảng 3.1).
- **Nguyên nhân của cả hai đợt chưa được xác định.**
- **Đợt đầu tự hết khi tải còn nguyên:** phút 12 là phút tốt nhất của cả lượt (p95 login 32 ms). Đây là một quan sát về một lần khựng 2 giây, không phải câu trả lời cho câu hỏi "hệ thống đã sụp có tự hồi phục không".
- **Con số `Max: 1029` trên terminal** (ảnh 06 ở mục 8) là lần khựng này.

### 3.3 So với ngưỡng "suy giảm"

| Bước | p95 ở 50 VU | Ngưỡng suy giảm (gấp 5) | p95 ở 2000 VU, cả 15 phút | Vượt? |
|---|---|---|---|---|
| Login | 5 | 25 | **45** | **Có** |
| Search | 6 | 30 | 24 | Không |
| Detail | 5 | 25 | **25** | **Chạm ngưỡng** |
| Cart | 3 | 15 | 10 | Không |
| Checkout | 14 | 70 | 27 | Không |

Theo tiêu chí đã khai, hệ thống ở 2000 VU **suy giảm nhưng không gãy**. Throughput theo đầu người không giảm (0,498).

### 3.4 Đầu lượt so với cuối lượt

3 phút đầu của giai đoạn giữ tải (giây 120–300):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 35918 | 199.5 | 12.5 | 6 | 29 | 45 | 105 | 226 | 0 | 0.00 | 200: 35918 |
| 02 GET /api/products?search= | 35912 | 199.5 | 7.5 | 5 | 18 | 24 | 43 | 170 | 0 | 0.00 | 200: 35912 |
| 03 GET /api/products/{id} | 35903 | 199.5 | 7.9 | 5 | 19 | 26 | 44 | 170 | 0 | 0.00 | 200: 35903 |
| 04 POST /api/cart | 35884 | 199.4 | 2.8 | 1 | 7 | 10 | 18 | 105 | 0 | 0.00 | 200: 35884 |
| 05 POST /api/checkout | 35923 | 199.6 | 10.1 | 7 | 20 | 27 | 45 | 164 | 0 | 0.00 | 200: 35923 |
| 01x POST /api/login (sai mật khẩu) | 182 | 1.0 | 10.9 | 5 | 24 | 35 | 116 | 177 | 0 | 0.00 | 401: 20, 403: 162 |

3 phút cuối của giai đoạn giữ tải (giây 840–1020):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 35909 | 199.5 | 15.0 | 7 | 32 | 50 | 141 | 523 | 0 | 0.00 | 200: 35909 |
| 02 GET /api/products?search= | 35856 | 199.2 | 8.1 | 5 | 19 | 25 | 47 | 190 | 0 | 0.00 | 200: 35856 |
| 03 GET /api/products/{id} | 35883 | 199.3 | 8.6 | 5 | 20 | 27 | 52 | 193 | 0 | 0.00 | 200: 35883 |
| 04 POST /api/cart | 35900 | 199.4 | 3.1 | 1 | 8 | 11 | 19 | 98 | 0 | 0.00 | 200: 35900 |
| 05 POST /api/checkout | 35918 | 199.5 | 10.8 | 8 | 22 | 28 | 49 | 192 | 0 | 0.00 | 200: 35918 |
| 01x POST /api/login (sai mật khẩu) | 180 | 1.0 | 13.6 | 8 | 30 | 46 | 106 | 110 | 0 | 0.00 | 401: 20, 403: 160 |

| Sampler | p95 đầu → cuối | p99 đầu → cuối | Trung vị đầu → cuối |
|---|---|---|---|
| 01 login | 45 → 50 | 105 → 141 | 6 → 7 |
| 02 search | 24 → 25 | 43 → 47 | 5 → 5 |
| 03 detail | 26 → 27 | 44 → 52 | 5 → 5 |
| 04 cart | 10 → 11 | 18 → 19 | 1 → 1 |
| 05 checkout | 27 → 28 | 45 → 49 | 7 → 8 |
| Request/giây | 997,4 → 997,0 | | |

- **Cả năm bước đều nhích lên ở 3 phút cuối:** p95 thêm 1–5 ms, p99 thêm 1–36 ms. Ở lượt 1500 VU, cùng phép so cho kết quả bằng hoặc thấp hơn.
- **Không đủ cơ sở để gọi đó là xu hướng xấu dần.** Chuỗi p95 login theo từng phút (bảng 3.1) không tăng đều: 62, 33, 39, 39, 35, 63, 50, 38, 44, 39, 101, 32, 49, 32, 72. Hai phút tốt nhất (32 ms) nằm ở phút 12 và 14. Riêng p99 login của 3 phút cuối bị kéo lên bởi cụm mẫu chậm ở giây 987.
- **Cũng không loại trừ được.** Mức nhích nhỏ, cùng chiều ở cả năm bước, và chỉ có một lượt. Muốn biết phải giữ tải lâu hơn hoặc lặp lại.

Chuỗi theo từng phút (đầy đủ trong `results/23120031_Soak_2000VU_20261201.so_lieu.md`):

| Giây | allThreads max | Request/giây | Vòng/giây | Login: trung vị / p95 | Search: trung vị / p95 / p99 | Cart: trung vị / p95 / p99 | Checkout: trung vị / p95 | Lỗi | CPU luồng chính node TB / max | Lời gọi ghi node (/giây) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0–60 | 998 | 240 | 54.8 | 2 / 8 | 1 / 6 / 11 | 1 / 3 / 5 | 4 / 12 | 0 | 21 / 31 | 1285 |
| 60–120 | 1998 | 739 | 154.4 | 2 / 19 | 2 / 15 / 29 | 1 / 5 / 10 | 5 / 20 | 0 | 37 / 44 | 3668 |
| 120–180 | 2002 | 996 | 199.4 | 8 / 62 | 6 / 33 / 56 | 1 / 13 / 24 | 9 / 35 | 0 | 44 / 48 | 4535 |
| 180–240 | 2002 | 997 | 198.9 | 6 / 33 | 4 / 19 / 30 | 1 / 9 / 14 | 6 / 22 | 0 | 46 / 49 | 4677 |
| 240–300 | 2002 | 1000 | 200.3 | 6 / 39 | 4 / 20 / 33 | 1 / 9 / 14 | 6 / 22 | 0 | 46 / 49 | 4693 |
| 300–360 | 2002 | 994 | 198.8 | 6 / 39 | 4 / 24 / 43 | 1 / 9 / 16 | 7 / 26 | 0 | 46 / 50 | 4642 |
| 360–420 | 2002 | 995 | 198.3 | 7 / 35 | 5 / 22 / 35 | 1 / 9 / 15 | 7 / 24 | 0 | 46 / 49 | 4606 |
| 420–480 | 2002 | 996 | 199.9 | 8 / 63 | 5 / 29 / 47 | 1 / 11 / 19 | 8 / 31 | 0 | 46 / 50 | 4567 |
| 480–540 | 2002 | 997 | 199.6 | 6 / 50 | 4 / 23 / 37 | 1 / 10 / 17 | 7 / 26 | 0 | 46 / 50 | 4647 |
| 540–600 | 2002 | 996 | 198.7 | 7 / 38 | 5 / 22 / 40 | 1 / 9 / 16 | 7 / 25 | 0 | 46 / 50 | 4608 |
| 600–660 | 2002 | 996 | 199.5 | 7 / 44 | 5 / 24 / 43 | 1 / 10 / 17 | 8 / 27 | 0 | 46 / 49 | 4624 |
| 660–720 | 2002 | 997 | 199.0 | 7 / 39 | 5 / 23 / 35 | 1 / 9 / 16 | 7 / 25 | 0 | 46 / 49 | 4624 |
| 720–780 | 2002 | 993 | 199.1 | 7 / 101 | 5 / 30 / 141 | 1 / 13 / 57 | 8 / 33 | 0 | 46 / 50 | 4562 |
| 780–840 | 2002 | 998 | 199.1 | 5 / 32 | 4 / 19 / 30 | 1 / 8 / 13 | 6 / 21 | 0 | 47 / 51 | 4661 |
| 840–900 | 2002 | 998 | 199.7 | 7 / 49 | 5 / 26 / 58 | 1 / 11 / 20 | 8 / 29 | 0 | 46 / 49 | 4569 |
| 900–960 | 2002 | 997 | 199.6 | 6 / 32 | 4 / 19 / 29 | 1 / 9 / 14 | 7 / 22 | 0 | 47 / 49 | 4638 |
| 960–1020 | 2002 | 996 | 199.2 | 8 / 72 | 6 / 29 / 53 | 2 / 12 / 24 | 9 / 31 | 0 | 46 / 52 | 4511 |
| 1020–1080 | 1430 | 24 | 5.0 | 254 / 516 | 18 / 68 / 83 | 7 / 26 / 32 | 22 / 63 | 0 | 4 / 51 | 246 |

- **Nhịp "phút chậm, phút nhanh" của lượt 1500 VU không lặp lại rõ ở đây:** có những phút chậm hơn (1, 6, 7, 11, 13, 15) nhưng không luân phiên đều.
- **Dòng cuối (sau giây 1020)** gồm 1466 mẫu bắt đầu trong 2,4 giây JMeter dừng 2000 thread; 189 mẫu trong đó mất từ 100 ms trở lên (login trung vị 254 ms). Chúng nằm ngoài giai đoạn giữ tải theo định nghĩa đã chốt. Ở lượt 1500 VU các mẫu cùng loại không chậm; lượt này không tìm hiểu vì sao.

**Về HTML report:** percentile của nó tính trên 20 000 mẫu cuối của mỗi sampler ([báo cáo Stress, mục 3.5](09_ket_qua_stress.md)), ở lượt này là khoảng 100 giây cuối, gồm cả các mẫu chậm lúc dừng. Các bảng ở mục này mới là số của cả giai đoạn giữ tải.

## 4. Câu hỏi 3: RSS của backend

Số liệu từ cột `node_rss_kb` của `monitor.csv`, mỗi giây một mẫu.

| Phút | Giây | Giai đoạn | RSS đầu phút (MB) | RSS cuối phút (MB) | Thay đổi (MB) |
|---|---|---|---|---|---|
| 1 | 0–60 | ramp-up | 109 | 110 | +1 |
| 2 | 60–120 | ramp-up | 110 | 160 | +49 |
| 3 | 120–180 | giữ tải | 160 | 169 | +9 |
| 4 | 180–240 | giữ tải | 169 | 180 | +10 |
| 5 | 240–300 | giữ tải | 180 | 186 | +6 |
| 6 | 300–360 | giữ tải | 186 | 195 | +9 |
| 7 | 360–420 | giữ tải | 195 | 205 | +10 |
| 8 | 420–480 | giữ tải | 205 | 212 | +7 |
| 9 | 480–540 | giữ tải | 212 | 218 | +6 |
| 10 | 540–600 | giữ tải | 218 | 227 | +9 |
| 11 | 600–660 | giữ tải | 227 | 234 | +7 |
| 12 | 660–720 | giữ tải | 234 | 243 | +9 |
| 13 | 720–780 | giữ tải | 243 | 248 | +5 |
| 14 | 780–840 | giữ tải | 248 | 260 | +11 |
| 15 | 840–900 | giữ tải | 260 | 266 | +6 |
| 16 | 900–960 | giữ tải | 266 | 274 | +8 |
| 17 | 960–1020 | giữ tải | 274 | 280 | +6 |
| 18 | 1020–1050 | sau khi hết tải | 283 | 100 | −183 |

| Đoạn | Độ dốc | R² | RSS đầu → cuối |
|---|---|---|---|
| Cả 15 phút giữ tải (giây 120–1020) | **+7,99 MB/phút** | 0,998 | 160 → 280 MB |
| 5 phút đầu (120–420) | +8,25 MB/phút | 0,992 | 160 → 205 MB |
| 5 phút giữa (420–720) | +7,57 MB/phút | 0,990 | 205 → 243 MB |
| 5 phút cuối (720–1020) | +8,45 MB/phút | 0,986 | 243 → 280 MB |

**Trả lời: RSS ở cuối giai đoạn giữ tải là 280 MB; giá trị lớn nhất là 283,2 MB ở giây 1020,9.**

- **Đường tăng là một đường thẳng** (R² = 0,998). Phút nào trong 15 phút giữ tải RSS cũng tăng 5–11 MB.
- **Độ dốc không giảm:** đoạn cuối (8,45) còn cao hơn đoạn đầu (8,25). Không có dấu hiệu đi ngang; đây là lượt thứ ba liên tiếp cho thấy điều đó.
- **Không có đợt thu hồi nào khi đang giữ tải:** lần giảm lớn nhất giữa hai giây liền nhau là 0,3 MB.
- **Sau khi hết tải,** RSS giữ 283 MB thêm khoảng 13 giây, rồi giảm xuống 136 MB ở giây 1034,9 và 100 MB ở giây 1035,9. Mức 100 MB thấp hơn 109 MB lúc backend vừa bật, dù backend đang giữ 190 618 đơn hàng và 191 003 dòng giỏ hàng. Như ở các lượt trước: không thấy rò rỉ, nhưng dưới tải thì bộ nhớ không tự ổn định.

**Mức tăng RSS đi theo lượng việc, qua ba lượt Soak:**

| Lượt | Vòng workflow mỗi giây | Độ dốc RSS | RSS tăng thêm trên mỗi vòng | RSS lớn nhất | Sau khi hết tải |
|---|---|---|---|---|---|
| 1500 VU, chạy bằng pin | 135,1 | +5,55 MB/phút | 0,68 kB | 236 MB | 92 MB |
| 1500 VU, cắm sạc | 149,7 | +5,79 MB/phút | 0,64 kB | 234 MB | 92 MB |
| **2000 VU, cắm sạc** | **199,3** | **+7,99 MB/phút** | **0,67 kB** | **283 MB** | **100 MB** |

Cột "trên mỗi vòng" là độ dốc chia cho số vòng mỗi phút, lấy 1 MB bằng 1000 kB như ở báo cáo 15. Ba lượt ở hai mức tải và hai điều kiện nguồn cho cùng một con số, khoảng 0,64–0,68 kB mỗi vòng workflow. Đây là quan sát nhất quán nhất của cả ba lượt Soak. Nó vẫn chỉ mô tả 15 phút: không lượt nào cho biết điều gì xảy ra khi RSS lớn hơn 283 MB.

## 5. Đơn hàng và tài nguyên

| | Số lượng |
|---|---|
| Mẫu checkout thành công trong `.jtl` (cả lượt) | 190 618 |
| Đơn hàng trong DB sau khi chạy (`orders_in_db_after`) | 190 618 |
| Đếm lại trực tiếp trong file SQLite sau khi chạy | 190 618 |
| Chênh lệch | 0 |

| Cửa sổ | CPU `node` TB / max (% một lõi) | CPU luồng chính `node` TB / max | CPU `java` TB / max | CPU máy bận TB / max (% của 8 lõi) | iowait TB / max | Lời gọi ghi `node` TB (/giây) | RAM khả dụng min (MB) | Xung nhịp TB (MHz) | Nhiệt độ max (°C) | Hạ xung do nhiệt | CPU tiến trình khác TB / max (% một lõi) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Giữ tải (cả 15 phút) | 64,2 / 80 | 46,2 / 52 | 29,4 / 55 | 18,1 / 24,5 | 5,0 / 8,8 | 4611 | 9089 | 2811 | 89 | 86 | 51 / 91 |
| 3 phút đầu | 63,3 / 73 | 45,7 / 49 | 29,2 / 53 | 17,9 / 24,5 | 5,0 / 7,0 | 4635 | 9251 | 2882 | 88 | 52 | 51 / 80 |
| 3 phút cuối | 64,7 / 80 | 46,4 / 52 | 29,7 / 55 | 18,3 / 24,2 | 5,0 / 7,0 | 4573 | 9089 | 2755 | 89 | 27 | 52 / 91 |

- **Luồng chính của `node` dùng 46,2% một lõi,** không giây nào quá 52%. Ở lượt dò sạch cùng mức tải là 39,3%; lượt này cao hơn, và xung nhịp trung bình thấp hơn lượt 1500 VU (2811 so với 3351 MHz).
- **Số lời gọi ghi (4611 mỗi giây) nằm trong khoảng 4600–5050** mà đợt dò ghi nhận là mức đi ngang từ 2000 VU trở lên.
- **Điều kiện máy ổn định giữa đầu và cuối lượt.** Phần mềm quay màn hình và các tiến trình khác chiếm trung bình 0,51 lõi, như ở lượt 1500 VU.

## 6. So với dự đoán và với các lần đo khác

### 6.1 Dự đoán ghi trước khi chạy ([báo cáo 16, mục 3](16_plan_soak_2000VU.md))

| Câu hỏi | Dự đoán của Claude | Kết quả | Đúng? |
|---|---|---|---|
| 1. Giữ được 15 phút? | Không; có ít nhất một phút gãy (tin khoảng 60%) | Giữ được; không phút nào gãy | **Sai** |
| 2a. Nếu gãy thì khi nào? | Trong 5 phút giữ tải đầu | Không gãy | Không áp dụng |
| 2b. Tự hồi phục khi tải còn nguyên? | Có, theo từng đợt | Không gãy. Một lần khựng 2 giây tự hết | Không áp dụng |
| Lỗi | 0, hoặc dưới 1% ở login | 0 | Đúng |
| Throughput nếu không gãy | Khoảng 1000 request/giây | 996,4 | Đúng |
| 3. RSS cuối lượt | 250–290 MB nếu không gãy | 280 MB (lớn nhất 283) | Đúng |
| RSS sau khi hết tải | Khoảng 90–100 MB | 100 MB | Đúng, ở mép trên |
| RSS có đi ngang? | Không | Không | Đúng |

**Vì sao dự đoán 1 sai:** tôi đã cho trọng số lớn vào lượt dò bị gãy ở 2000 VU và vào việc có phần mềm quay màn hình. Báo cáo dò đã ghi lượt gãy đó là lượt "bị nhiễu". Kết quả hôm nay nghiêng về cách hiểu rằng lượt gãy ấy là do nhiễu chứ không do mức tải; nhưng một lượt sạch không đủ để khẳng định, và mức tin 60% vốn đã để ngỏ khả năng này.

### 6.2 So với các lần đo cắm sạc khác

| | Soak 1500 VU ([báo cáo 15](15_ket_qua_soak.md)) | **Soak 2000 VU (lượt này)** | Dò 2000 VU, lượt sạch | Dò 2000 VU, lượt nhiễu | Stress bậc 4 (2200 VU) |
|---|---|---|---|---|---|
| Thời gian giữ | 900 giây | **900 giây** | 120 giây | 120 giây | 90 giây |
| Phần mềm quay màn hình | Có | Có | Không | Không | Không |
| Request/giây | 748,6 | **996,4** | 997,2 | 941,0 | 1095,8 |
| Lỗi | 0 | 0 | 0 | 0 | 0 |
| p95 / p99 login | 21 / 43 ms | **45 / 118 ms** | 25 / 53 ms | 2563 / 3321 ms | 41 / 92 ms |
| p95 checkout | 22 ms | 27 ms | 19 ms | 839 ms | 23 ms |
| Mẫu chậm nhất | 405 ms | 1029 ms | | | |
| CPU luồng chính `node` | 36,9% | 46,2% | 39,3% | | 44,1% |
| Lời gọi ghi `node` mỗi giây | 3820 | 4611 | 4786 | | 5091 |
| Xung nhịp trung bình | 3351 MHz | 2811 MHz | 2861 MHz | 2853 MHz | 2869 MHz |
| RSS đầu → cuối giai đoạn giữ | 127 → 234 MB | 160 → 280 MB | 146 → 173 MB | | 189 → 206 MB |
| Độ dốc RSS | +5,79 MB/phút | +7,99 MB/phút | | | |

- **Thêm 500 người dùng (33%) cho thêm 33% throughput:** hệ thống vẫn tỉ lệ thuận từ 1500 lên 2000 VU.
- **Cái giá là phần đuôi:** p95 login gấp đôi (21 → 45 ms), p99 gần gấp ba (43 → 118 ms), và xuất hiện một lần khựng trên 1 giây. p95 checkout chỉ tăng từ 22 lên 27 ms.
- **So với lượt dò sạch ở cùng 2000 VU,** throughput như nhau nhưng p95 login cao hơn (45 so với 25 ms). Lượt này dài gấp 7,5 lần và có phần mềm quay màn hình; không tách được hai yếu tố.

## 7. Tình trạng lockout sau lượt chạy và cách reset

Trạng thái đọc từ file `database.sqlite` do lượt chạy để lại, ở chế độ chỉ đọc, lúc 23:03:23 (backend đã tắt):

```
orders|190618
lock accounts with locked_until|20
lock accounts by login_attempts|14|20
locked_until min/max|2026-12-01T16:01:38.339Z|2026-12-01T16:02:24.242Z
main accounts touched|0
```

| | Kết quả |
|---|---|
| Tài khoản nhánh đăng nhập sai có `locked_until` | 20 / 20 |
| `login_attempts` | 14 ở cả 20 tài khoản |
| Thời điểm hết khóa | 23:01:38 tới 23:02:24 giờ Việt Nam |
| Tài khoản luồng chính có bộ đếm khác 0 hoặc bị khóa | 0 / 3500 |

- **Bộ đếm khớp với `.jtl`:** 14 là 7 lần sai được tính; 20 × 7 = 140, đúng bằng 140 lần 401. Giống hệt lượt 1500 VU, vì nhánh này không phụ thuộc số người dùng của luồng chính.
- **Không tài khoản luồng chính nào bị khóa** sau 192 207 lần đăng nhập.

Reset bằng cách khởi động lại backend rồi seed lại. Sau reset, qua API:

```
users: 3522 | tài khoản nhánh đăng nhập sai: 20 | đang khóa: 0 | login_attempts khác 0: 0
orders: 0
hw05_lock01 đăng nhập đúng mật khẩu: HTTP 200
```

Toàn bộ lệnh và output ở [`evidence/soak_2000VU/reset_lockout.log`](../evidence/soak_2000VU/reset_lockout.log). Sau khi kiểm chứng, backend đã được tắt lại.

## 8. Ảnh cắt từ video

Sinh viên quay video toàn bộ lượt chạy (`~/Videos/2026-12-01 22-42-10.mp4`, 1280×720, 1131,9 giây, bắt đầu quay lúc 22:42:10,0). Video gốc không nằm trong repo. Tám khung hình được cắt bằng `ffmpeg`, và **từng ảnh đã được mở xem trước khi đặt tên**.

Mốc 0 của test (22:42:29,229) ứng với giây 19,2 của video. Giây của test được kiểm lại bằng dòng `Uptime` của `htop` trong từng khung hình (mốc 0 ứng với `Uptime` 02:07:13); hai cách lệch nhau không quá 1 giây.

| Ảnh | Giây của test | `Uptime` trong ảnh | Nội dung thấy được trong ảnh |
|---|---|---|---|
| [`01_giay060_dang_ramp.png`](../evidence/soak_2000VU/01_giay060_dang_ramp.png) | 60 | 02:08:13 | Lệnh chạy có `D=$(date +%Y%m%d)` và `-Jvu=2000`; tên kết quả `23120031_Soak_2000VU_20261201`; dòng `nguồn điện: ac_online = 1, epp = balance_performance`; `node server.js` (PID 31972) 46,0% CPU, RES 109M |
| [`02_giay150_dau_giu_tai_2000VU.png`](../evidence/soak_2000VU/02_giay150_dau_giu_tai_2000VU.png) | 150 | 02:09:43 | `summary + 26162 in 00:00:30 = 872.1/s Avg: 3 ... Max: 69 Err: 0 (0.00%) Active: 2002 Started: 2002`; `node` 61,0% CPU, RES 167M |
| [`03_giay330_phut_5.png`](../evidence/soak_2000VU/03_giay330_phut_5.png) | 330 | 02:12:43 | Sáu dòng `summary +` liên tiếp ở 994–1002 request/giây, `Avg` 5–10 ms, `Err: 0`, `Active: 2002`; `node` 64,4% CPU, RES 190M |
| [`04_giay600_phut_10.png`](../evidence/soak_2000VU/04_giay600_phut_10.png) | 601 | 02:17:14 | `summary = 508410 in 00:09:31 = 891.1/s Avg: 7 ... Max: 226 Err: 0 (0.00%)`; `node` 66,2% CPU, RES 226M |
| [`05_giay750_phut_12.png`](../evidence/soak_2000VU/05_giay750_phut_12.png) | 750 | 02:19:43 | `summary = 658046 in 00:12:01 = 913.3/s ... Max: 232 Err: 0`; `node` 63,7% CPU, RES 244M. Dòng `summary` chứa lần khựng ở giây 721 chưa được in ra ở thời điểm này |
| [`06_giay870_phut_14_max_1029ms.png`](../evidence/soak_2000VU/06_giay870_phut_14_max_1029ms.png) | 870 | 02:21:43 | `summary + 29803 in 00:00:30 = 993.5/s Avg: 20 ... Max: 1029 Err: 0 (0.00%)` (khoảng 30 giây chứa lần khựng), rồi các dòng sau đó trở lại `Avg` 5–8 ms; `summary = 777660 in 00:14:01`; `node` 62,5% CPU, RES 263M |
| [`07_giay1000_gan_ket_thuc.png`](../evidence/soak_2000VU/07_giay1000_gan_ket_thuc.png) | 1000 | 02:23:53 | `summary = 897477 in 00:16:01 = 934.4/s Avg: 8 ... Max: 1029 Err: 0`; `node` 64,8% CPU, RES 279M. Cửa sổ terminal lúc này không cuộn theo output, nên dòng `summary` mới nhất thấy được là của giây 961 |
| [`08_sau_khi_xong_meta_json.png`](../evidence/soak_2000VU/08_sau_khi_xong_meta_json.png) | sau khi xong (giây 1110) | 02:25:43 | Dòng tổng `summary = 958000 in 00:17:02 = 937.2/s Avg: 8 ... Max: 1029 Err: 0 (0.00%)`; nội dung `meta.json` (có `"jmeter_args": "-Jvu=2000"`, `"ac_online": "1"`, `"allow_battery": "0"`); dòng `xong`; `htop` không còn tiến trình `server.js` |

- **Mọi khung hình đều có terminal chạy JMeter và `htop` lọc theo `server.js` trong cùng khung.**
- **Cột RES trong bảy ảnh đầu đi 109M → 167M → 190M → 226M → 244M → 263M → 279M,** khớp với `monitor.csv` ở cùng giây (110, 167, 190, 227, 245, 263, 279 MB).
- **Dòng tổng 958 000 mẫu, 0 lỗi, max 1029 ms** trùng với `.jtl`. Con số `937.2/s` của JMeter là trung bình cả lượt, gồm cả ramp-up và nhánh đăng nhập sai; 996,4 là của năm bước workflow trong giai đoạn giữ tải.
- **CPU của tiến trình `node` trong ảnh là 61–66% khi giữ tải,** khớp với trung bình 64,2% của `monitor.csv`.

### 8.1 Ghi chú về video: terminal ngừng hiển thị dòng mới từ 22:58:30

**Hiện tượng.** Từ khoảng 22:58:30, cửa sổ terminal trong video ngừng hiện thêm dòng mới; dòng cuối cùng nhìn thấy là `summary = 897477 in 00:16:01`. Theo sinh viên, nguyên nhân là lỡ chạm bàn phím trong lúc quay. Các khung hình đã mở xem:

| Giây của test | Giờ | Terminal | `htop` |
|---|---|---|---|
| 1000 (ảnh 07) | 22:59:09 | Dừng ở dòng `00:16:01`; phần dưới trống | `node server.js` 64,8% CPU, RES 279M |
| 1066 | 23:00:15 | Vẫn dừng ở dòng `00:16:01` | **Trống** |
| 1090 | 23:00:39 | Vẫn dừng ở dòng `00:16:01` | Trống |
| 1110 (ảnh 08) | 23:00:59, 3 giây trước khi video kết thúc | Hiện đủ phần còn lại: dòng tổng `958000 in 00:17:02`, `end of run`, `meta.json`, dòng `xong`, rồi nhiều dấu nhắc lệnh trống | Trống |

- **Terminal hiển thị lại ở 20 giây cuối của video** (giữa 23:00:39 và 23:00:59), nên ảnh 08 vẫn có đủ dòng tổng và `meta.json`. Trong khoảng 22:58:30–23:00:39 thì video không cho thấy output mới.
- **`htop` trống ở các khung hình lúc 23:00 là đúng:** `run_scenario.sh` tắt backend sau khi chạy xong (`meta.json` ghi `ended: 22:59:57`, dòng `xong` ghi 23:00:01), nên bộ lọc `server.js` không còn tiến trình nào.

**Số liệu không bị ảnh hưởng.** Hai điều đã kiểm lại:

| Kiểm tra | Kết quả |
|---|---|
| `results/23120031_Soak_2000VU_20261201.console.log` | Có đủ 71 dòng `summary`, tới `summary = 958000 in 00:17:02 = 937.2/s ... Err: 0 (0.00%)`, rồi `Tidying up ... @ 2026 Dec 1 22:59:31` và `... end of run` |
| `results/23120031_Soak_2000VU_20261201.jtl` | 958 001 dòng: 1 dòng tiêu đề và **958 000 mẫu**; bản `.jtl.gz` giải nén cũng 958 001 dòng; SHA-256 không đổi (`035e0696…32537c2d`) |
| `jmeter.log` (có giờ từng dòng) | Các dòng `summary` vẫn được ghi đúng nhịp 30 giây trong lúc terminal đứng: 22:58:30,000 → 22:59:00,001 → 22:59:30,000 → 22:59:31,676 |
| Số mẫu mỗi 10 giây trong `.jtl`, giây 940–1020 | 9929–10 019 mẫu, không đổi trước và sau 22:58:30 |

JMeter vì vậy vẫn chạy và ghi kết quả bình thường; chỉ phần hiển thị trên terminal bị đứng.

**Việc này không liên quan tới đợt khựng ở giây 720–722.** Đợt khựng bắt đầu lúc 22:54:30 (giây 720,9 theo mốc `Running the test!`; giây 718,8 theo mốc mẫu đầu tiên của `.jtl`), tức **4 phút trước** khi terminal ngừng hiển thị. Ở ảnh 06 (22:56:59) terminal vẫn cuộn bình thường và đã hiện dòng `Max: 1029` của đợt khựng. **Nguyên nhân của đợt khựng vẫn chưa được xác định** (mục 3.2).

**Về 14 lần login chậm ở giây 987,9 (22:58:57; giây 985,8 theo mốc mẫu đầu tiên của `.jtl`), đã ghi ở mục 3.2:** đợt này rơi vào 27 giây sau khi terminal ngừng hiển thị. Không có số liệu nào nối hai việc với nhau: đợt này có cùng dấu hiệu phía backend như đợt ở giây 720–722 (số lời gọi ghi của `node` giảm, iowait tăng, thời gian mở kết nối vẫn dưới 2 ms), và JMeter vẫn gửi đủ mẫu. Nhưng với một lượt chạy, cũng không loại trừ được hẳn; nguyên nhân của nó cũng chưa xác định.

## 9. Giới hạn

| Nội dung | Tình trạng |
|---|---|
| Chỉ một lượt ở mức tải mà kết quả từng khác nhau giữa các lượt | Ở 2000 VU hiện có hai lượt sạch (120 giây và 900 giây) và một lượt gãy (120 giây, bị nhiễu). Không có lượt lặp lại của bài soak này |
| Câu hỏi 2 không được trả lời | Hệ thống không sụp, nên vẫn chưa biết một lần sụp ở mức tải sát ngưỡng có tự hồi phục khi tải còn nguyên không |
| Mức cao nhất giữ được 15 phút | Chưa biết. Đã chứng minh 2000 VU; chưa chạy soak ở 2200 hay 2400 VU |
| Chỉ 15 phút | Không biết RSS đi tới đâu sau mức 283 MB; không biết mức nhích 1–5 ms của p95 ở cuối lượt có phải là xu hướng |
| Hai đợt login chậm ở giây 720–722 và 987,9 | Quan sát được, chưa giải thích được (mục 3.2) |
| Có phần mềm quay màn hình | Chiếm trung bình 0,51 lõi |
| RSS là số đo của hệ điều hành | Không có số liệu về heap của Node |
| Video của lượt này | Terminal không hiện output mới từ 22:58:30 tới 23:00:39 (mục 8.1); số liệu lấy từ `.jtl`, `console.log` và `jmeter.log`, không lấy từ video |
| Bản `.jtl` thô không nằm trong repo | Có bản `.jtl.gz` và SHA-256 của bản thô (mục 1) |
| Report view Graph Results trong GUI | Chưa có ảnh cho lượt này |
