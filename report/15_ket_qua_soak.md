# Kết quả Soak (1500 VU, giữ 15 phút), chạy khi cắm sạc

- **Đây là bài endurance của đề bài.** Plan: [`test-plans/23120031_Soak_20261201.jmx`](../test-plans/23120031_Soak_20261201.jmx), thiết kế và hai câu hỏi ở [báo cáo plan Soak](11_plan_soak.md).
- **Đây là lượt chạy lại của [báo cáo 13](13_ket_qua_soak_pin.md)**, lượt đã chạy nhầm bằng pin lúc 20:59. Cùng plan, cùng lệnh, cùng mức tải; khác ở nguồn điện. Bảng so hai lượt ở mục 6.
- **Lượt chạy:** một lần, 21:57:13–22:14:15 ngày 01/12/2026, do sinh viên tự chạy trên terminal, có phần mềm quay màn hình chạy suốt lượt. `meta.json` ghi `ac_online: 1`, `epp: balance_performance`.
- **File `.jtl` không bị sửa, lọc hay cắt.** Bản thô nặng 101 MB nên repo giữ bản nén `.jtl.gz` (mục 1).

## 0. Tóm tắt

| Câu hỏi của báo cáo plan | Trả lời |
|---|---|
| 1. RSS của backend có ổn định lại sau một lúc, hay tăng suốt lượt chạy? | **Tăng suốt, gần như tuyến tính:** từ 127 lên 234 MB trong 15 phút giữ tải, +5,79 MB mỗi phút (R² = 0,986), phút nào cũng tăng. Không đi ngang. Khi hết tải, RSS giảm về 92 MB trong khoảng 13 giây |
| 2. Thời gian đáp ứng có xấu dần khi giữ tải lâu không? | **Không.** p95 của 3 phút đầu so với 3 phút cuối: login 25 → 23 ms, search 21 → 20, detail 21 → 21, cart 6 → 6, checkout 25 → 24 |

**Ngưỡng endurance đo được:** hệ thống giữ **748,6 request/giây (1500 VU, 149,7 vòng workflow mỗi giây) trong 15 phút, 0 lỗi trên 719 640 mẫu,** p95 của mọi bước không quá 22 ms và không mẫu nào quá 405 ms. **Bộ nhớ lớn nhất của backend là 234 MB,** đạt ở giây cuối của giai đoạn giữ tải; đó là giá trị lớn nhất đã thấy, không phải một trần mà hệ thống tự dừng lại.

**Cập nhật sau khi viết báo cáo này:** một lượt Soak bổ sung ở 2000 VU, chạy lúc 22:42 cùng ngày, giữ được 996,4 request/giây trong 15 phút với 0 lỗi ([báo cáo 17](17_ket_qua_soak_2000VU.md)). Phần còn lại của báo cáo này được giữ như đã viết.

Hai điều con số này **không** nói:

- Nó không phải "throughput ổn định tối đa". Bài soak chỉ chạy một mức tải. Mức cao nhất đã thấy ổn định là 1800 VU (khoảng 900 request/giây), nhưng mức đó mới chỉ được giữ 90–120 giây ở đợt dò và lượt Stress.
- Nó không cho biết RSS sẽ dừng ở đâu nếu giữ tải lâu hơn 15 phút.

## 1. Lượt chạy

Lệnh, đúng như trong báo cáo plan Soak, không có `FORCE=1` và không có `ALLOW_BATTERY=1`:

```
REPORT_DIR=reports/23120031_Soak_20261201 MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Soak_20261201 results/23120031_Soak_20261201
```

| File | Nội dung |
|---|---|
| [`results/23120031_Soak_20261201.jtl.gz`](../results/23120031_Soak_20261201.jtl.gz) | Log thô nén bằng gzip, 7 725 451 byte |
| `results/23120031_Soak_20261201.jtl` | Log thô, 719 640 mẫu, 101 273 423 byte. **Không nằm trong repo** (trong `.gitignore`); còn nguyên trên đĩa của sinh viên |
| [`reports/23120031_Soak_20261201/`](../reports/23120031_Soak_20261201/index.html) | HTML report do JMeter sinh |
| `results/23120031_Soak_20261201.console.log`, `.jmeter.log`, `.gc.log`, `.backend.log` | Log của JMeter và của backend |
| `results/23120031_Soak_20261201.monitor.csv`, `.meta.json` | Tài nguyên mỗi giây, thông tin lượt chạy |
| `results/23120031_Soak_20261201.hinh_dang.txt`, `.so_lieu.md`, `.so_lieu.json` | Kết quả của hai script phân tích |

**Vì sao chỉ commit bản nén:** bản thô nặng 101,3 MB, vượt ngưỡng 95 MB đã đặt và vượt giới hạn 100 MB mỗi file của GitHub. Theo quy tắc đã ghi trước ở báo cáo plan Soak: ghi SHA-256 của bản thô, commit bản `.jtl.gz`, giữ bản thô trên đĩa.

```
f073bb964a1e6519a787f3d0ded4ef18cbf00dadfc8d5733e180048ee7c066a5  results/23120031_Soak_20261201.jtl      (bản thô; giống nhau trước và sau khi phân tích)
e7d13c8cd1130e011d574f44cb53524a083595ba32b59cdbc6d5ae26ebe4a02c  results/23120031_Soak_20261201.jtl.gz   (gzip -k -n -9)
f073bb964a1e6519a787f3d0ded4ef18cbf00dadfc8d5733e180048ee7c066a5  zcat results/23120031_Soak_20261201.jtl.gz | sha256sum
```

Giải nén bản `.gz` cho lại đúng bản thô (dòng thứ ba). Để chạy lại phân tích từ repo: `gunzip -k results/23120031_Soak_20261201.jtl.gz` rồi dùng các lệnh ở mục 2 và 4.

Nội dung `meta.json`:

```json
{"plan": "23120031_Soak_20261201", "jmeter_args": "", "accounts": 3500, "heap": "2g",
 "started": "2026-12-01T21:57:12+07:00", "ended": "2026-12-01T22:14:35+07:00", "wall_s": 1043,
 "node_pid": 24807, "node_alive_after": true, "orders_in_db_after": 143130,
 "jmeter_log_errors": 0, "jmeter_oom": 0,
 "mem_avail_before_mb": 11678, "listen_overflows": 0, "syn_retrans": 2,
 "thermal_throttle_events": "2417",
 "power_profile": "balanced", "ac_online": "1",
 "governor": "powersave",
 "epp": "balance_performance",
 "no_turbo": "0", "hostname": "home",
 "ac_online_at_start": "1", "epp_at_start": "balance_performance", "allow_battery": "0"}
```

- **Nguồn điện:** cắm sạc cả lúc bắt đầu lẫn lúc kết thúc; `epp` là `balance_performance` như ba lượt chính thức.
- Backend còn sống sau khi chạy; log của JMeter không có dòng `ERROR` và không có `OutOfMemoryError`; RAM khả dụng trước khi chạy 11 678 MB.
- **Hàng chờ nhận kết nối không tràn lần nào;** 2 gói SYN gửi lại trong cả lượt.
- **`thermal_throttle_events` là 2417 cho cả lượt, nhưng chỉ 137 lần rơi vào 15 phút giữ tải** (theo `monitor.csv`). Phần lớn còn lại thuộc phút đầu, khi máy còn nóng (93 °C) sau lượt Spike trước đó, và phút sau khi hết tải, khi JMeter sinh HTML report.

### 1.1 Điều kiện máy so với các lượt khác

| Lượt chạy | Giờ chạy (01/12) | `ac_online` | `epp` | Xung nhịp CPU trung bình dưới tải | Khoảng 10%–90% | Xung nhịp cao nhất | Nhiệt độ cao nhất dưới tải |
|---|---|---|---|---|---|---|---|
| Stress, bậc 2 (1400 VU) | 16:35 | 1 | `balance_performance` | 2540 MHz | 1285–3581 | 3800 | 93 °C |
| Stress, bậc 3 (1800 VU) | 16:35 | 1 | `balance_performance` | 2840 MHz | 1848–3482 | 3731 | 95 °C |
| Soak chạy bằng pin, 1500 VU | 20:59 | 0 | `balance_power` | 1434 MHz | 1059–2178 | 2791 | 67 °C |
| **Lượt này, 1500 VU** | 21:57 | **1** | **`balance_performance`** | **3351 MHz** | 2467–3800 | 3801 | 88 °C |

Xung nhịp tính từ cột `cpu_mhz` của `monitor.csv` trong giai đoạn giữ tải. Lượt chạy bằng pin chỉ ở 43% xung nhịp của lượt này.

## 2. Hình dạng tải thực tế

```
python3 scripts/load_shape.py results/23120031_Soak_20261201.jtl \
  --jmeter-log results/23120031_Soak_20261201.jmeter.log \
  --group "Luồng chính:0:120:1020:1500" --group "Đăng nhập sai:0:1:1020:2"
```

Mốc 0 là dòng `Running the test!` của log (21:57:13,177). Mẫu đầu tiên của `.jtl` bắt đầu 1,5 giây sau mốc này.

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Luồng chính           1500                   0.3                  120.2               1017.6
  Đăng nhập sai            2                   1.9                    2.4               1020.9

Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |    Luồng chính |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |      122 / 124 |          2 / 2 |            126 |           124 |        124 |     24.5 |
      70-80 |      997 / 999 |          2 / 2 |           1001 |           999 |        999 |    459.3 |
    100-110 |    1372 / 1374 |          2 / 2 |           1376 |          1374 |       1374 |    651.3 |
    110-120 |    1497 / 1499 |          2 / 2 |           1501 |          1499 |       1499 |    708.4 |
    120-130 |    1500 / 1500 |          2 / 2 |           1502 |          1502 |       1502 |    749.5 |
    960-970 |    1500 / 1500 |          2 / 2 |           1502 |          1502 |       1502 |    747.5 |
  1000-1010 |    1500 / 1500 |          2 / 2 |           1502 |          1502 |       1502 |    753.2 |
  1010-1020 |    1500 / 1500 |          2 / 2 |           1502 |          1502 |       1502 |    750.3 |
  1020-1030 |        866 / 0 |          2 / 0 |              0 |           868 |        868 |     91.3 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

(Lược bớt các dòng giữa; bảng đầy đủ ở `results/23120031_Soak_20261201.hinh_dang.txt`.)

Hình dạng tải khớp thiết kế ở mọi khoảng 10 giây: thread thứ 1500 khởi động ở giây 120,2; 1500 thread được giữ tới giây 1020; mẫu cuối cùng kết thúc ở giây 1021,8. Quãng nghỉ thực tế giữa các mẫu trung bình 1999 ms (cấu hình 2000 ms), dài nhất vượt cấu hình 15 ms. JMeter có 70 lần GC dừng, lần lâu nhất 25 ms; RSS của `java` lớn nhất 2001 MB; RAM khả dụng không xuống dưới 9341 MB.

## 3. Câu hỏi 1: RSS của backend theo thời gian

Số liệu từ cột `node_rss_kb` của `results/23120031_Soak_20261201.monitor.csv`, mỗi giây một mẫu, 1047 mẫu.

| Phút | Giây | Giai đoạn | RSS đầu phút (MB) | RSS cuối phút (MB) | Thay đổi (MB) |
|---|---|---|---|---|---|
| 1 | 0–60 | ramp-up | 109 | 109 | 0 |
| 2 | 60–120 | ramp-up | 109 | 127 | +18 |
| 3 | 120–180 | giữ tải | 127 | 154 | +28 |
| 4 | 180–240 | giữ tải | 154 | 162 | +8 |
| 5 | 240–300 | giữ tải | 162 | 169 | +7 |
| 6 | 300–360 | giữ tải | 172 | 177 | +5 |
| 7 | 360–420 | giữ tải | 177 | 179 | +2 |
| 8 | 420–480 | giữ tải | 179 | 188 | +9 |
| 9 | 480–540 | giữ tải | 188 | 192 | +4 |
| 10 | 540–600 | giữ tải | 192 | 199 | +7 |
| 11 | 600–660 | giữ tải | 199 | 203 | +4 |
| 12 | 660–720 | giữ tải | 203 | 208 | +5 |
| 13 | 720–780 | giữ tải | 208 | 214 | +6 |
| 14 | 780–840 | giữ tải | 214 | 219 | +6 |
| 15 | 840–900 | giữ tải | 219 | 224 | +5 |
| 16 | 900–960 | giữ tải | 224 | 231 | +7 |
| 17 | 960–1020 | giữ tải | 231 | 234 | +2 |
| 18 | 1020–1044 | sau khi hết tải | 234 | 92 | −141 |

Hồi quy tuyến tính của RSS theo thời gian, trên các mẫu từng giây:

| Đoạn | Độ dốc | R² | RSS đầu → cuối |
|---|---|---|---|
| Cả 15 phút giữ tải (giây 120–1020) | **+5,79 MB/phút** | 0,986 | 127 → 234 MB |
| 5 phút đầu (120–420) | +7,50 MB/phút | 0,884 | 127 → 179 MB |
| 5 phút giữa (420–720) | +5,80 MB/phút | 0,979 | 179 → 208 MB |
| 5 phút cuối (720–1020) | +5,51 MB/phút | 0,980 | 208 → 234 MB |

**Trả lời: RSS tăng gần như tuyến tính suốt 15 phút; nó không ổn định lại.**

- **Phút nào trong 15 phút giữ tải RSS cũng tăng,** từ 2 tới 28 MB. Riêng phút giữ tải đầu tiên tăng 28 MB; 14 phút còn lại tăng 2–9 MB mỗi phút.
- **Không có đợt thu hồi bộ nhớ nào khi đang giữ tải:** lần giảm lớn nhất giữa hai giây liền nhau là 0,6 MB.
- **Độ dốc giảm nhẹ rồi gần như giữ nguyên:** 7,50 → 5,80 → 5,51 MB mỗi phút qua ba đoạn 5 phút. Đoạn đầu cao hơn chủ yếu vì cú tăng 28 MB của phút đầu. Giữa đoạn giữa và đoạn cuối, độ dốc chỉ giảm 5%: **không có dấu hiệu đường tăng sắp đi ngang.**
- **Giá trị lớn nhất là 233,7 MB,** đạt ở giây 1020,9, tức ngay lúc hết tải.
- **Sau khi hết tải,** RSS giữ 234 MB thêm khoảng 11 giây, rồi giảm xuống 146 MB ở giây 1031,9 và 92 MB ở giây 1032,9, và ở 92 MB cho tới khi backend bị tắt (giây 1044). Mức 92 MB thấp hơn 109 MB lúc backend vừa bật và nạp xong dữ liệu.

Cách đọc:

- **Số liệu này không cho thấy rò rỉ bộ nhớ.** Nếu bộ nhớ bị giữ lại vĩnh viễn thì RSS đã không về dưới mức ban đầu. Trong lượt này backend đã tạo 143 130 đơn hàng và giữ chừng đó dòng giỏ hàng trong RAM (giỏ hàng không bao giờ bị xóa, [khảo sát mục 4.3](01_khao_sat_endpoint.md)), mà RSS sau cùng vẫn là 92 MB.
- **Nhưng bộ nhớ cũng không ổn định dưới tải.** Chừng nào tải còn giữ, RSS còn tăng khoảng 5,5–5,8 MB mỗi phút, và backend không tự thu hồi trong lúc đó. Lượt này không cho biết đường tăng dừng ở đâu: có thể tới một lúc nào đó backend sẽ tự thu hồi, có thể không.
- **Không ngoại suy:** kéo dài đường thẳng ra nhiều giờ là không có cơ sở, vì chưa quan sát được gì ngoài 15 phút và vì phần bộ nhớ này thu hồi được.
- **RSS là số đo của hệ điều hành.** Nó không tách được bộ nhớ đang dùng thật với bộ nhớ đã cấp nhưng chưa trả lại; lượt này không có số liệu về heap của Node.

Cùng hiện tượng ở các lượt cắm sạc khác:

| Lượt | Thời gian dưới tải | RSS đầu → cuối | Sau khi hết tải |
|---|---|---|---|
| Load, giữ 1000 VU | 5 phút | 112 → 153 MB | 152 MB sau 60 giây (chưa giảm) |
| Stress, 1000 → 3000 VU | 12 phút | 109 → 257 MB | 100 MB sau 22 giây |
| Spike, đỉnh 1800 VU | 1 phút ở đỉnh | 112 → 160 MB | 94 MB sau 120 giây ở nền |
| Spike vượt ngưỡng (cắm sạc), đỉnh 2600 VU | 1 phút ở đỉnh | 122 → 180 MB | 86–102 MB sau 10 giây ở nền |
| **Soak, giữ 1500 VU** | **15 phút** | **127 → 234 MB** | **92 MB sau 13 giây** |

## 4. Câu hỏi 2: thời gian đáp ứng đầu lượt so với cuối lượt

```
python3 scripts/analyze_run.py results/23120031_Soak_20261201 --series 60 \
  --window "Giữ tải (cả 15 phút):120:1020" \
  --window "3 phút đầu của giữ tải:120:300" --window "3 phút cuối của giữ tải:840:1020"
```

Một mẫu thuộc cửa sổ nếu nó bắt đầu trong cửa sổ đó; percentile theo nearest-rank trên cột `elapsed`; tỉ lệ lỗi tính trên số mẫu của chính sampler. Thời gian tính bằng ms.

Cả 15 phút giữ tải (giây 120–1020):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 134716 | 149.7 | 5.5 | 2 | 12 | 21 | 43 | 403 | 0 | 0.00 | 200: 134716 |
| 02 GET /api/products?search= | 134740 | 149.7 | 4.2 | 2 | 10 | 17 | 36 | 405 | 0 | 0.00 | 200: 134740 |
| 03 GET /api/products/{id} | 134769 | 149.7 | 4.4 | 2 | 10 | 18 | 38 | 398 | 0 | 0.00 | 200: 134769 |
| 04 POST /api/cart | 134750 | 149.7 | 1.4 | 1 | 3 | 5 | 13 | 167 | 0 | 0.00 | 200: 134750 |
| 05 POST /api/checkout | 134721 | 149.7 | 6.9 | 4 | 13 | 22 | 38 | 374 | 0 | 0.00 | 200: 134721 |
| 01x POST /api/login (sai mật khẩu) | 915 | 1.0 | 5.6 | 3 | 13 | 23 | 41 | 160 | 0 | 0.00 | 401: 100, 403: 815 |

Năm bước của workflow cộng lại: 673 696 mẫu, **748,6 request/giây, 0 lỗi;** 149,68 vòng mỗi giây.

3 phút đầu của giai đoạn giữ tải (giây 120–300):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 26893 | 149.4 | 6.0 | 2 | 15 | 25 | 46 | 302 | 0 | 0.00 | 200: 26893 |
| 02 GET /api/products?search= | 26918 | 149.5 | 4.7 | 2 | 11 | 21 | 39 | 271 | 0 | 0.00 | 200: 26918 |
| 03 GET /api/products/{id} | 26930 | 149.6 | 4.9 | 2 | 12 | 21 | 41 | 266 | 0 | 0.00 | 200: 26930 |
| 04 POST /api/cart | 26896 | 149.4 | 1.5 | 1 | 3 | 6 | 15 | 167 | 0 | 0.00 | 200: 26896 |
| 05 POST /api/checkout | 26887 | 149.4 | 7.4 | 4 | 15 | 25 | 42 | 258 | 0 | 0.00 | 200: 26887 |
| 01x POST /api/login (sai mật khẩu) | 182 | 1.0 | 6.2 | 3 | 13 | 24 | 49 | 160 | 0 | 0.00 | 401: 20, 403: 162 |

3 phút cuối của giai đoạn giữ tải (giây 840–1020):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 26932 | 149.6 | 5.8 | 3 | 14 | 23 | 44 | 199 | 0 | 0.00 | 200: 26932 |
| 02 GET /api/products?search= | 26904 | 149.5 | 4.5 | 2 | 11 | 20 | 37 | 141 | 0 | 0.00 | 200: 26904 |
| 03 GET /api/products/{id} | 26945 | 149.7 | 4.8 | 2 | 12 | 21 | 39 | 134 | 0 | 0.00 | 200: 26945 |
| 04 POST /api/cart | 26977 | 149.9 | 1.5 | 1 | 3 | 6 | 14 | 82 | 0 | 0.00 | 200: 26977 |
| 05 POST /api/checkout | 26927 | 149.6 | 7.3 | 5 | 15 | 24 | 39 | 124 | 0 | 0.00 | 200: 26927 |
| 01x POST /api/login (sai mật khẩu) | 188 | 1.0 | 6.4 | 3 | 17 | 26 | 49 | 56 | 0 | 0.00 | 401: 20, 403: 168 |

| Sampler | p95 đầu → cuối | p99 đầu → cuối | Trung vị đầu → cuối | Max đầu → cuối |
|---|---|---|---|---|
| 01 login | 25 → 23 | 46 → 44 | 2 → 3 | 302 → 199 |
| 02 search | 21 → 20 | 39 → 37 | 2 → 2 | 271 → 141 |
| 03 detail | 21 → 21 | 41 → 39 | 2 → 2 | 266 → 134 |
| 04 cart | 6 → 6 | 15 → 14 | 1 → 1 | 167 → 82 |
| 05 checkout | 25 → 24 | 42 → 39 | 4 → 5 | 258 → 124 |
| Request/giây | 747,4 → 748,2 | | | |

**Trả lời: thời gian đáp ứng không xấu đi sau 15 phút giữ tải.** p95 và p99 của cả năm bước ở 3 phút cuối bằng hoặc thấp hơn 3 phút đầu 0–3 ms; throughput không đổi. Trung vị của login và checkout nhích 1 ms, là bước nhỏ nhất mà đồng hồ của JMeter ghi được.

- **Không có lỗi nào trong cả lượt** (0 trên 719 640 mẫu). Nhánh đăng nhập sai nhận 140 lần 401 và 892 lần 403, tất cả là kết quả mong đợi.
- **Không lần login nào mất từ 900 ms trở lên để mở kết nối;** thời gian mở kết nối trung bình 0,11 ms.
- **Mẫu chậm nhất cả lượt là 405 ms.**
- **So với ngưỡng "suy giảm" đã khai ở [báo cáo dò, mục 1.3](04_do_diem_gay.md)** (p95 gấp 5 lần mức ở 50 VU): tính cả 15 phút, p95 của cả năm bước đều dưới ngưỡng (login 21 so với 25 ms, search 17 so với 30, detail 18 so với 25, cart 5 so với 15, checkout 22 so với 70). **Riêng login thì sát ngưỡng và có lúc chạm:** p95 của 3 phút đầu đúng bằng 25 ms, và ở các phút chậm (xem dưới) là 26–33 ms. Ngưỡng 25 ms này suy từ mức 5 ms ở 50 VU nên rất chặt; lượt Load ở 1000 VU đã cho p95 login 23 ms. Không bước nào tới gần ngưỡng "gãy" (p95 ≥ 1 giây hoặc lỗi ≥ 1%).
- **Số đơn hàng tăng từ 0 lên 143 130 và mỗi tài khoản có khoảng 41 dòng giỏ hàng khi kết thúc,** mà checkout không chậm đi: trạng thái tích lũy ở quy mô này chưa ảnh hưởng tới thời gian đáp ứng.

Chuỗi theo từng phút (đầy đủ trong `results/23120031_Soak_20261201.so_lieu.md`):

| Giây | allThreads max | Request/giây | Vòng/giây | Login: trung vị / p95 | Search: trung vị / p95 / p99 | Cart: trung vị / p95 / p99 | Checkout: trung vị / p95 | Lỗi | CPU luồng chính node TB / max | Lời gọi ghi node (/giây) |
|---|---|---|---|---|---|---|---|---|---|---|
| 0–60 | 749 | 179 | 40.9 | 3 / 13 | 2 / 10 / 25 | 1 / 3 / 8 | 5 / 26 | 0 | 19 / 30 | 980 |
| 60–120 | 1499 | 554 | 116.0 | 2 / 19 | 1 / 15 / 31 | 1 / 4 / 9 | 4 / 23 | 0 | 33 / 39 | 2863 |
| 120–180 | 1502 | 746 | 149.2 | 3 / 32 | 2 / 26 / 41 | 1 / 7 / 17 | 5 / 29 | 0 | 37 / 39 | 3743 |
| 180–240 | 1502 | 747 | 148.9 | 2 / 11 | 1 / 9 / 14 | 1 / 4 / 7 | 4 / 11 | 0 | 37 / 39 | 3889 |
| 240–300 | 1502 | 749 | 150.0 | 3 / 29 | 2 / 25 / 47 | 1 / 6 / 19 | 5 / 29 | 0 | 37 / 40 | 3764 |
| 300–360 | 1502 | 750 | 150.1 | 2 / 11 | 1 / 9 / 15 | 1 / 4 / 7 | 4 / 11 | 0 | 37 / 39 | 3886 |
| 360–420 | 1502 | 748 | 149.5 | 3 / 33 | 2 / 27 / 61 | 1 / 8 / 20 | 5 / 31 | 0 | 37 / 41 | 3742 |
| 420–480 | 1502 | 750 | 150.1 | 2 / 10 | 1 / 8 / 13 | 1 / 3 / 6 | 4 / 10 | 0 | 37 / 41 | 3886 |
| 480–540 | 1502 | 748 | 149.7 | 3 / 27 | 2 / 23 / 40 | 1 / 7 / 16 | 5 / 26 | 0 | 37 / 39 | 3757 |
| 540–600 | 1502 | 750 | 149.9 | 2 / 13 | 1 / 11 / 28 | 1 / 4 / 9 | 4 / 13 | 0 | 37 / 40 | 3872 |
| 600–660 | 1502 | 749 | 149.5 | 3 / 27 | 2 / 23 / 39 | 1 / 7 / 15 | 5 / 27 | 0 | 37 / 40 | 3761 |
| 660–720 | 1502 | 750 | 149.9 | 2 / 11 | 1 / 9 / 15 | 1 / 4 / 7 | 4 / 11 | 0 | 37 / 39 | 3912 |
| 720–780 | 1502 | 747 | 149.7 | 3 / 29 | 2 / 24 / 39 | 1 / 6 / 15 | 4 / 28 | 0 | 37 / 39 | 3771 |
| 780–840 | 1502 | 750 | 149.9 | 2 / 11 | 1 / 8 / 13 | 1 / 4 / 6 | 4 / 11 | 0 | 37 / 40 | 3969 |
| 840–900 | 1502 | 746 | 149.1 | 3 / 31 | 2 / 25 / 43 | 1 / 7 / 19 | 5 / 30 | 0 | 37 / 39 | 3730 |
| 900–960 | 1502 | 750 | 150.3 | 2 / 11 | 1 / 9 / 15 | 1 / 4 / 7 | 4 / 11 | 0 | 37 / 38 | 3838 |
| 960–1020 | 1502 | 749 | 149.5 | 3 / 26 | 2 / 23 / 38 | 1 / 6 / 14 | 4 / 27 | 0 | 37 / 40 | 3778 |
| 1020–1080 | 868 | 15 | 3.2 | 2 / 15 | 1 / 13 / 49 | 1 / 4 / 8 | 4 / 17 | 0 | 3 / 41 | 234 |

**Một hiện tượng chưa giải thích được: p95 luân phiên theo từng phút.** Trong 15 phút giữ tải, p95 login là 26–33 ms ở tám phút "lẻ" (120–180, 240–300, …, 960–1020) và 10–13 ms ở bảy phút "chẵn" xen giữa; search và checkout theo đúng nhịp đó. Chu kỳ vì vậy vào khoảng 2 phút.

- **Không có xu hướng theo thời gian trong cả hai nhóm:** phút lẻ đi 32, 29, 33, 27, 27, 29, 31, 26 ms; phút chẵn đi 11, 11, 10, 13, 11, 11, 11 ms.
- **Ở các phút chậm,** iowait của máy cao hơn (trung bình 4,1–4,5% so với 3,5–3,9%) và `node` thực hiện ít lời gọi ghi hơn một chút (3730–3778 so với 3838–3969 mỗi giây). CPU của luồng chính `node` thì như nhau (37%).
- **Nguyên nhân chưa được xác định.** Số liệu gợi ý một hoạt động định kỳ liên quan tới đĩa, nhưng lượt này không có gì để chỉ ra đó là tiến trình nào (backend, hệ điều hành hay phần mềm quay màn hình).
- **Hệ quả cho phép so đầu–cuối:** cả hai cửa sổ 3 phút đều gồm hai phút chậm và một phút nhanh (120–300 và 840–1020), nên so sánh ở trên không bị nhịp này làm lệch.

**Về HTML report:** JMeter tính percentile trên 20 000 mẫu cuối của mỗi sampler ([báo cáo Stress, mục 3.5](09_ket_qua_stress.md)), ở lượt này là khoảng 134 giây cuối. Vì lượt này ổn định suốt 15 phút nên con số đó không sai lệch nhiều như ở Stress, nhưng các bảng ở mục này mới là số của cả giai đoạn.

## 5. Đơn hàng và tài nguyên

| | Số lượng |
|---|---|
| Mẫu checkout thành công trong `.jtl` (cả lượt) | 143 130 |
| Đơn hàng trong DB sau khi chạy (`orders_in_db_after`) | 143 130 |
| Đếm lại trực tiếp trong file SQLite sau khi chạy | 143 130 |
| Chênh lệch | 0 |

| Cửa sổ | CPU `node` TB / max (% một lõi) | CPU luồng chính `node` TB / max | CPU `java` TB / max | CPU máy bận TB / max (% của 8 lõi) | iowait TB / max | Lời gọi ghi `node` TB (/giây) | Ghi đĩa `node` TB (kB/giây) | RAM khả dụng min (MB) | Xung nhịp TB (MHz) | Nhiệt độ max (°C) | Hạ xung do nhiệt | CPU tiến trình khác TB / max (% một lõi) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Giữ tải (cả 15 phút) | 50,5 / 61 | 36,9 / 41 | 22,0 / 40 | 15,1 / 22,1 | 4,0 / 8,2 | 3820 | 4970 | 9341 | 3351 | 88 | 137 | 49 / 106 |
| 3 phút đầu | 50,3 / 58 | 36,7 / 40 | 22,1 / 40 | 15,2 / 22,1 | 4,1 / 7,1 | 3799 | 4835 | 9461 | 3360 | 85 | 15 | 49 / 106 |
| 3 phút cuối | 50,5 / 61 | 36,9 / 40 | 22,0 / 37 | 15,1 / 18,6 | 4,2 / 6,6 | 3782 | 5149 | 9341 | 3328 | 88 | 56 | 49 / 76 |

- **CPU, lượng ghi và xung nhịp gần như không đổi giữa đầu và cuối lượt.** Luồng chính của `node` dùng 36,9% một lõi, không lúc nào quá 41%: ở 1500 VU hệ thống còn dư sức xử lý.
- **Mức 36,9% khớp với các lượt cắm sạc trước:** bậc 1400 và 1800 VU của Stress dùng 34,0% và 38,8%.
- **Lượng ghi đĩa mỗi giây tăng nhẹ** (4835 → 5149 kB/giây) trong khi số lời gọi ghi không đổi; lượt này không tìm hiểu vì sao.
- Phần mềm quay màn hình và các tiến trình khác chiếm trung bình khoảng 0,49 lõi. Máy bận nhiều nhất 22% của 8 lõi.

## 6. Cùng tải, khác nguồn điện: lượt này so với lượt chạy bằng pin

Hai lượt dùng cùng file plan, cùng lệnh, cùng dữ liệu, cùng máy, cách nhau 58 phút.

| | Chạy bằng pin (20:59, [báo cáo 13](13_ket_qua_soak_pin.md)) | Cắm sạc (21:57, lượt này) |
|---|---|---|
| `ac_online` / `epp` | 0 / `balance_power` | 1 / `balance_performance` |
| Xung nhịp CPU trung bình khi giữ tải | 1434 MHz | 3351 MHz |
| Nhiệt độ cao nhất khi giữ tải | 67 °C | 88 °C |
| CPU của các tiến trình khác (gồm phần mềm quay màn hình) | 0,96 lõi | 0,49 lõi |
| Số mẫu cả lượt | 654 684 | 719 640 |
| **Request/giây khi giữ tải** | 676,8 | **748,6** |
| Vòng workflow mỗi giây | 135,1 | 149,7 |
| Lỗi | 0 | 0 |
| **p95 / p99 login** | 2693 / 3822 ms | **21 / 43 ms** |
| p95 / p99 search | 146 / 344 ms | 17 / 36 ms |
| p95 / p99 detail | 175 / 427 ms | 18 / 38 ms |
| p95 / p99 cart | 106 / 192 ms | 5 / 13 ms |
| **p95 / p99 checkout** | 448 / 651 ms | **22 / 38 ms** |
| Mẫu chậm nhất | 5538 ms | 405 ms |
| p95 login: 3 phút đầu → 3 phút cuối | 3195 → 2485 ms | 25 → 23 ms |
| p95 checkout: 3 phút đầu → 3 phút cuối | 151 → 459 ms | 25 → 24 ms |
| Hàng chờ nhận kết nối tràn / gói SYN gửi lại | 4488 / 3094 | 0 / 2 |
| CPU luồng chính `node` TB / max | 62,1% / 81% | 36,9% / 41% |
| Lời gọi ghi của `node` mỗi giây | 2910 | 3820 |
| **RSS `node` khi giữ tải** | 151 → 236 MB | 127 → 234 MB |
| **Độ dốc RSS (R²)** | +5,55 MB/phút (0,992) | +5,79 MB/phút (0,986) |
| Độ dốc qua ba đoạn 5 phút | 6,49 → 5,63 → 4,56 | 7,50 → 5,80 → 5,51 |
| RSS tăng thêm trên mỗi vòng workflow (độ dốc chia số vòng mỗi phút) | 0,68 kB | 0,64 kB |
| RSS sau khi hết tải | 92 MB, sau khoảng 25 giây | 92 MB, sau khoảng 13 giây |
| Đơn hàng trong DB = checkout thành công | 130 252 = 130 252 | 143 130 = 143 130 |

Đọc bảng:

- **Thời gian đáp ứng khác nhau hơn một trăm lần ở login (p95 2693 so với 21 ms).** Ở cùng 1500 VU, máy chạy bằng pin ở trạng thái quá tải suốt lượt; máy cắm sạc phục vụ thoải mái với luồng chính `node` ở 37%. Đây là xác nhận trực tiếp cho quyết định ở báo cáo 13: số đo thời gian của lượt chạy bằng pin không dùng được để nói về sức chịu tải.
- **Throughput chỉ khác 10%,** vì người dùng ảo dành phần lớn thời gian cho quãng nghỉ 1–3 giây; thời gian đáp ứng dài chỉ kéo chậm nhịp gửi một phần.
- **Đường tăng RSS thì gần như trùng nhau:** cùng dạng tuyến tính, độ dốc 5,55 và 5,79 MB mỗi phút, cùng đạt khoảng 235 MB, cùng về 92 MB sau khi hết tải. Tính theo lượng việc, mỗi vòng workflow làm RSS tăng thêm 0,64–0,68 kB ở cả hai lượt. Đây là xác nhận cho phần báo cáo 13 đã xếp vào "còn dùng được": mức tăng bộ nhớ đi theo số request được xử lý, không theo tốc độ CPU.
- **Khác biệt duy nhất về dạng:** ở lượt chạy bằng pin độ dốc giảm 30% từ đoạn đầu tới đoạn cuối, gợi ý đường tăng đang chậm lại; ở lượt này đoạn giữa và đoạn cuối gần như bằng nhau (5,80 và 5,51). Hai lượt vì vậy không cùng ủng hộ nhận định "đường tăng sắp đi ngang".
- **Giới hạn:** mỗi điều kiện chỉ có một lượt. Hai lượt còn khác nhau ở phần CPU mà phần mềm quay màn hình chiếm (0,96 so với 0,49 lõi), nên không thể quy toàn bộ chênh lệch cho riêng nguồn điện.

So với các lượt cắm sạc khác ở mức tải gần 1500 VU, lượt này nhất quán: bậc 1400 và 1800 VU của Stress cho p95 login 18–23 ms (ở đây 21 ms).

## 7. Tình trạng lockout sau lượt chạy và cách reset

Trạng thái đọc từ file `database.sqlite` do lượt chạy để lại, ở chế độ chỉ đọc, lúc 22:21:44 (backend đã tắt):

```
orders|143130
lock accounts with locked_until|20
lock accounts by login_attempts|14|20
locked_until min/max|2026-12-01T15:16:31.977Z|2026-12-01T15:16:58.189Z
main accounts touched|0
```

| | Kết quả |
|---|---|
| Tài khoản nhánh đăng nhập sai có `locked_until` | 20 / 20 |
| `login_attempts` | 14 ở cả 20 tài khoản |
| Thời điểm hết khóa | 22:16:31 tới 22:16:58 giờ Việt Nam |
| Tài khoản luồng chính có bộ đếm khác 0 hoặc bị khóa | 0 / 3500 |

- **Bộ đếm khớp với `.jtl`:** mỗi lần sai cộng 2, nên 14 là 7 lần sai được tính; 20 × 7 = 140, đúng bằng 140 lần 401. 892 lần 403 còn lại là các lần thử khi tài khoản đang khóa, không được tính vào bộ đếm.
- **Không tài khoản luồng chính nào bị khóa** sau 144 320 lần đăng nhập.
- Lúc đọc, thời hạn khóa đã qua khoảng 5 phút, nhưng bộ đếm vẫn là 14: hết hạn khóa không đưa bộ đếm về 0 ([khảo sát endpoint](01_khao_sat_endpoint.md)).

Reset bằng cách khởi động lại backend rồi seed lại, như ở [báo cáo Stress, mục 6.2](09_ket_qua_stress.md). Sau reset, qua API:

```
users: 3522 | tài khoản nhánh đăng nhập sai: 20 | đang khóa: 0 | login_attempts khác 0: 0
orders: 0
hw05_lock01 đăng nhập đúng mật khẩu: HTTP 200
```

Toàn bộ lệnh và output ở [`evidence/soak/reset_lockout.log`](../evidence/soak/reset_lockout.log). Sau khi kiểm chứng, backend đã được tắt lại.

## 8. Ảnh cắt từ video

Sinh viên quay video toàn bộ lượt chạy (`~/Videos/2026-12-01 21-56-54.mp4`, 1280×720, 1113,9 giây, bắt đầu quay lúc 21:56:54,1). Video gốc không nằm trong repo. Bảy khung hình được cắt bằng `ffmpeg`, và **từng ảnh đã được mở xem trước khi đặt tên**.

Mốc 0 của test (21:57:13,177) ứng với giây 19,0 của video. Giây của test được kiểm lại bằng dòng `Uptime` của `htop` trong từng khung hình (mốc 0 ứng với `Uptime` 01:21:58); hai cách lệch nhau không quá 1 giây.

| Ảnh | Giây của test | `Uptime` trong ảnh | Nội dung thấy được trong ảnh |
|---|---|---|---|
| [`01_giay060_dang_ramp.png`](../evidence/soak/01_giay060_dang_ramp.png) | 60 | 01:22:58 | Lệnh chạy; dòng `nguồn điện: ac_online = 1, epp = balance_performance`; `Active: 584 Started: 584` ở dòng `summary` của giây 47; `node server.js` (PID 24807) 41,3% CPU, RES 108M |
| [`02_giay150_dau_giu_tai_1500VU.png`](../evidence/soak/02_giay150_dau_giu_tai_1500VU.png) | 150 | 01:24:28 | `summary + 21768 in 00:00:30 = 725.7/s Avg: 2 ... Max: 70 Err: 0 (0.00%) Active: 1502 Started: 1502`; `node` 51,7% CPU, RES 154M |
| [`03_giay330_phut_5.png`](../evidence/soak/03_giay330_phut_5.png) | 329–330 | 01:27:27 | Sáu dòng `summary +` liên tiếp ở 745–751 request/giây, `Avg` 3–8 ms, `Err: 0`; `node` 51,3% CPU, RES 173M |
| [`04_giay600_phut_10.png`](../evidence/soak/04_giay600_phut_10.png) | 599–600 | 01:31:57 | `summary = 393997 in 00:09:47 = 671.7/s Avg: 4 ... Max: 405 Err: 0 (0.00%)`; `node` 48,6% CPU, RES 199M |
| [`05_giay870_phut_14.png`](../evidence/soak/05_giay870_phut_14.png) | 869–870 | 01:36:27 | `summary = 596360 in 00:14:17 = 696.2/s Avg: 4`, `Err: 0`; `node` 50,3% CPU, RES 223M |
| [`06_giay1000_gan_ket_thuc.png`](../evidence/soak/06_giay1000_gan_ket_thuc.png) | 999–1000 | 01:38:37 | `summary = 686289 in 00:16:17 = 702.7/s Avg: 4 ... Max: 405 Err: 0`; `node` 50,1% CPU, RES 233M |
| [`07_sau_khi_xong_meta_json.png`](../evidence/soak/07_sau_khi_xong_meta_json.png) | sau khi xong (khoảng giây 1065) | 01:39:43 | Dòng tổng `summary = 719640 in 00:17:02 = 704.4/s Avg: 4 ... Max: 405 Err: 0 (0.00%)`; nội dung `meta.json` (có `"ac_online": "1"`, `"epp": "balance_performance"`, `"allow_battery": "0"`); dòng `xong`; `htop` không còn tiến trình `server.js` |

- **Mọi khung hình đều có terminal chạy JMeter và `htop` lọc theo `server.js` trong cùng khung.**
- **Cột RES trong sáu ảnh đầu đi 108M → 154M → 173M → 199M → 223M → 233M,** khớp với bảng RSS theo phút ở mục 3.
- **CPU của tiến trình `node` trong ảnh là 41–52%,** khớp với trung bình 50,5% của `monitor.csv` (con số của `htop` gồm cả các luồng phụ). Ở lượt chạy bằng pin, cùng cột này là 80–98%.
- **Dòng tổng 719 640 mẫu, 0 lỗi, max 405 ms** trùng với `.jtl`. Con số `704.4/s` của JMeter là trung bình cả lượt, gồm cả ramp-up và cả nhánh đăng nhập sai; 748,6 là của năm bước workflow trong giai đoạn giữ tải.
- **Ảnh 01 và 07 là bằng chứng trực tiếp rằng lượt này chạy khi cắm sạc.**

## 9. Giới hạn

| Nội dung | Tình trạng |
|---|---|
| Chỉ một mức tải | "Ngưỡng endurance" ở mục 0 là mức đã chứng minh được (1500 VU), không phải mức cao nhất hệ thống giữ được trong 15 phút. Chưa có bài soak ở 1800 VU |
| Chỉ 15 phút | Không biết RSS có đi ngang, có được thu hồi, hay tiếp tục tăng nếu giữ tải lâu hơn. Không biết thời gian đáp ứng có đổi khi bảng `orders` lớn hơn 143 000 dòng nhiều lần |
| RSS là số đo của hệ điều hành | Không có số liệu về heap của Node; không tách được bộ nhớ đang dùng với bộ nhớ đã cấp nhưng chưa trả lại |
| Nhịp 2 phút của p95 | Quan sát được, chưa giải thích được (mục 4) |
| Có phần mềm quay màn hình | Chiếm trung bình 0,49 lõi |
| Chỉ một lượt chạy khi cắm sạc | Không có lượt lặp lại |
| Bản `.jtl` thô không nằm trong repo | Có bản `.jtl.gz` và SHA-256 của bản thô (mục 1) |
| Report view Graph Results trong GUI | Chưa có ảnh. Listener này chỉ vẽ trong GUI; muốn có hình phải nạp `.jtl` vào listener trong giao diện JMeter, như đã làm cho ba kịch bản chính thức |
