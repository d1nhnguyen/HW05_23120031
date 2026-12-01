# Kết quả lượt bổ sung CHẠY BẰNG PIN: Spike vượt ngưỡng (đỉnh 2600 VU)

> **Lượt này chạy khi máy không cắm sạc.** `meta.json` ghi `ac_online: 0` và `epp: balance_power`; ở cùng mức tải, CPU chạy ở khoảng 63% xung nhịp của lượt cắm sạc. **Các số đo thời gian đáp ứng, tỉ lệ lỗi và thời điểm sụp của lượt này không so được với đợt dò, Load, Stress hay Spike chính thức, và không được dùng để kết luận về ngưỡng gãy của hệ thống.** Mọi file của lượt này mang hậu tố `_pin`.

- **Đây là lượt bổ sung, không thay cho lượt Spike chính thức.** Kết quả chính thức của kịch bản Spike là lượt đỉnh 1800 VU ở [báo cáo 10](10_ket_qua_spike.md). Thiết kế và các dự đoán ghi trước khi chạy nằm ở [báo cáo plan Spike, mục 3](07_plan_spike.md).
- **Plan:** [`test-plans/23120031_Spike_20261201.jmx`](../test-plans/23120031_Spike_20261201.jmx), không sửa, chạy với `-JburstVu=2400`.
- **Lượt chạy:** một lần duy nhất, 20:44:19–20:48:33 ngày 01/12/2026, do sinh viên tự chạy trên terminal, có phần mềm quay màn hình chạy suốt lượt.
- **Kết quả không bị xóa hay sửa.** File `.jtl` là bản thô nguyên vẹn; chỉ tên file được đổi (mục 1).
- **Video của lượt này đã bị xóa nhầm** sau khi các khung hình ở mục 9 được cắt ra. Tám ảnh đó là phần còn lại của video.
- **Lượt chạy lại khi cắm sạc**, với tên kết quả không có hậu tố, đã được thực hiện lúc 21:39 cùng ngày: [báo cáo 14](14_ket_qua_spike_vuot_nguong_cam_sac.md), có bảng so hai lượt ở mục 7.1. Các chỗ bên dưới ghi "chưa có lượt đối chứng khi cắm sạc" là viết trước lượt đó và được giữ nguyên.

## 0. Kết luận nào còn dùng được

### 0.1 Điều kiện của lượt này so với ba lượt chính thức

| Lượt chạy | Giờ chạy (01/12) | `ac_online` | `epp` | Xung nhịp CPU trung bình dưới tải | Khoảng 10%–90% | Xung nhịp cao nhất | Nhiệt độ cao nhất | Hạ xung do nhiệt |
|---|---|---|---|---|---|---|---|---|
| Load, giữ 1000 VU | 16:16 | 1 | `balance_performance` | 1857 MHz | 986–3123 | 3801 | 87 °C | 709 lần |
| Stress, bậc 2 (1400 VU) | 16:35 | 1 | `balance_performance` | 2540 MHz | 1285–3581 | 3800 | 93 °C | (cả lượt: 3462) |
| Stress, bậc 3 (1800 VU) | 16:35 | 1 | `balance_performance` | 2840 MHz | 1848–3482 | 3731 | 95 °C | |
| Stress, bậc 5 (2600 VU) | 16:35 | 1 | `balance_performance` | 2956 MHz | 1910–3521 | 3698 | 84 °C | |
| Spike, đỉnh 1800 VU | 17:37 | 1 | `balance_performance` | 2751 MHz | 1275–3484 | 3800 | 96 °C | 701 lần |
| **Spike vượt ngưỡng, đỉnh 2600 VU** | 20:44 | **0** | **`balance_power`** | **1869 MHz** | 1167–2684 | 2806 | 66 °C | 0 |
| **Soak, giữ 1500 VU** | 20:58 | **0** | **`balance_power`** | **1434 MHz** | 1059–2178 | 2791 | 67 °C | 0 |

- **`ac_online` và `epp`** lấy từ `meta.json` của từng lượt. **Xung nhịp** tính từ cột `cpu_mhz` của `monitor.csv` (trung bình của 8 CPU logic, mỗi giây một mẫu), chỉ lấy các giây trong giai đoạn giữ tải nêu ở cột đầu.
- **So ở cùng mức tải:** ở 2600 VU, CPU chạy trung bình 1869 MHz khi dùng pin so với 2956 MHz khi cắm sạc (bằng 63%). Ở 1500 VU, 1434 MHz khi dùng pin so với 2540–2840 MHz ở hai bậc 1400 và 1800 VU của Stress (bằng 50–56%).
- **Trần xung nhịp cũng thấp hơn:** khi dùng pin, CPU không vượt quá khoảng 2800 MHz; khi cắm sạc nó lên tới 3800 MHz.
- **Xung nhịp trung bình phụ thuộc cả mức tải**, vì governor tăng xung theo tải; đó là lý do lượt Load (1000 VU, cắm sạc) chỉ ở 1857 MHz. Vì vậy phải so ở cùng mức tải như trên, không so hai con số của hai mức tải khác nhau.
- Hai lượt dùng pin không ghi nhận lần hạ xung do nhiệt nào và máy mát hơn nhiều: CPU không bị giới hạn bởi nhiệt mà bởi chính sách tiết kiệm điện.

### 0.2 Còn dùng được

Các kết luận dưới đây không phụ thuộc vào việc CPU chạy nhanh hay chậm, hoặc chỉ so hai giai đoạn của cùng lượt chạy này:

| Kết luận | Vì sao còn dùng được | Mục |
|---|---|---|
| Sau khi tải rút về 200 VU, hệ thống trở lại mức trước đột biến, và không để lại mẫu chậm nào sau khi nhóm đột biến rút xong | So giai đoạn trước và sau đột biến của cùng một lượt, cùng điều kiện nguồn. Đây là kết luận **định tính**: hệ thống đã sụp thì hồi phục khi tải rút đi | 4 |
| JMeter khởi động được 2400 thread trong 9,6 giây | Là khả năng của máy sinh tải, đo trực tiếp từ log; và đây là điều kiện bất lợi hơn (CPU chậm hơn) mà vẫn đạt | 2 |
| Số đơn hàng trong DB bằng số checkout thành công, kể cả khi có 789 lần login thất bại | Là kiểm tra tính đúng đắn, không phải số đo thời gian | 5 |
| Lỗi hết thời gian chờ kết nối không làm khóa tài khoản | Là quan sát về hành vi chức năng | 8 |
| Lỗi duy nhất xuất hiện là hết thời gian chờ kết nối ở login; backend không trả mã 5xx và không chết | Kiểu hỏng giống đợt dò và Stress; riêng **số lượng** lỗi thì không dùng được | 3.4 |

### 0.3 Không dùng được

| Con số hoặc nhận định | Vì sao không dùng được |
|---|---|
| p95, p99 và trung vị của mọi sampler ở giai đoạn đỉnh (ví dụ p95 login 8095 ms) | CPU chạy ở 63% xung nhịp so với lượt cắm sạc ở cùng mức tải; không biết phần nào của độ chậm là do tải |
| Tỉ lệ lỗi 6,95% và con số 789 lỗi | Như trên |
| "Hệ thống sụp ngay khi đột biến lên đủ" như một nhận định về ngưỡng gãy | Thời điểm sụp phụ thuộc sức xử lý của CPU. Không được dùng để nói 2600 VU sụp sớm hơn so với đợt dò hay Stress |
| Throughput 885,1 request/giây ở đỉnh | Là sức phục vụ của máy khi dùng pin |
| Việc dự đoán "login chậm ngay lúc đột biến ập vào vì số kết nối mới vượt trần" có vẻ được xác nhận | Hiện tượng khớp với dự đoán, nhưng CPU chậm hơn cũng đủ để gây ra nó. Lượt này **không xác nhận và không bác bỏ** dự đoán |
| Mọi so sánh số liệu với đợt dò, Stress và Spike chính thức (mục 7) | Khác điều kiện nguồn; mục 7 được giữ lại để thấy mức chênh, không để rút kết luận |
| Con số "5–10 giây" của thời gian hồi phục | Về định tính thì dùng được (mục 0.2); con số cụ thể là của máy khi dùng pin |

Các mục từ 1 trở đi được giữ như đã viết lúc phân tích, để số liệu của lượt này vẫn được ghi lại đầy đủ. **Đọc chúng theo phân loại ở mục 0.2 và 0.3.**

## 1. Lượt chạy

Lệnh, đúng như đã ghi trước ở báo cáo plan Spike, không có `FORCE=1`:

```
REPORT_DIR=reports/23120031_Spike_20261201_vuot_nguong MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Spike_20261201 results/23120031_Spike_20261201_vuot_nguong -JburstVu=2400
```

Lệnh trên là lệnh đã được chạy, với tên kết quả ban đầu. **Sau khi phát hiện lượt này chạy bằng pin, toàn bộ file kết quả, thư mục HTML report và thư mục bằng chứng được đổi tên thêm hậu tố `_pin`**, để tên không hậu tố dành cho lượt chạy lại khi cắm sạc. Nội dung các file do lượt chạy sinh ra không đổi; các file `.hinh_dang.txt` và `.so_lieu.*` (do script phân tích sinh) được sinh lại sau khi đổi tên.

| | Trước khi đổi tên | Sau khi đổi tên |
|---|---|---|
| File kết quả | `results/23120031_Spike_20261201_vuot_nguong.*` | `results/23120031_Spike_20261201_vuot_nguong_pin.*` |
| HTML report | `reports/23120031_Spike_20261201_vuot_nguong/` | `reports/23120031_Spike_20261201_vuot_nguong_pin/` |
| Bằng chứng | `evidence/spike_vuot_nguong/` | `evidence/spike_vuot_nguong_pin/` |
| SHA-256 của `.jtl` | `017b844a629165f48bf0c786dfe8c94361e6c54389052aa8b4abf505aed88978` | `017b844a629165f48bf0c786dfe8c94361e6c54389052aa8b4abf505aed88978` |

| File | Nội dung |
|---|---|
| [`results/23120031_Spike_20261201_vuot_nguong_pin.jtl`](../results/23120031_Spike_20261201_vuot_nguong_pin.jtl) | Log thô, 77 247 mẫu, 10 941 643 byte |
| [`reports/23120031_Spike_20261201_vuot_nguong_pin/`](../reports/23120031_Spike_20261201_vuot_nguong_pin/index.html) | HTML report do JMeter sinh |
| `results/23120031_Spike_20261201_vuot_nguong_pin.console.log`, `.jmeter.log`, `.gc.log`, `.backend.log` | Log của JMeter và của backend |
| `results/23120031_Spike_20261201_vuot_nguong_pin.monitor.csv`, `.meta.json` | Tài nguyên mỗi giây, thông tin lượt chạy |
| `results/23120031_Spike_20261201_vuot_nguong_pin.hinh_dang.txt`, `.so_lieu.md`, `.so_lieu.json` | Kết quả của hai script phân tích (sinh sau khi chạy) |

Mã băm SHA-256 của `.jtl` giống nhau ở cả ba thời điểm: trước khi phân tích, sau khi phân tích, và sau khi đổi tên.

```
017b844a629165f48bf0c786dfe8c94361e6c54389052aa8b4abf505aed88978  results/23120031_Spike_20261201_vuot_nguong_pin.jtl
```

Nội dung `meta.json`:

```json
{"plan": "23120031_Spike_20261201", "jmeter_args": "-JburstVu=2400", "accounts": 3500, "heap": "2g",
 "started": "2026-12-01T20:44:16+07:00", "ended": "2026-12-01T20:48:37+07:00", "wall_s": 261,
 "node_pid": 8313, "node_alive_after": true, "orders_in_db_after": 14426,
 "jmeter_log_errors": 0, "jmeter_oom": 0,
 "mem_avail_before_mb": 12057, "listen_overflows": 20384, "syn_retrans": 13637,
 "thermal_throttle_events": "0",
 "power_profile": "balanced", "ac_online": "0",
 "governor": "powersave",
 "epp": "balance_power",
 "no_turbo": "0", "hostname": "home"}
```

### 1.1 Điều kiện máy khác với các lượt trước

| | Load, Stress, Spike chính thức | Lượt này |
|---|---|---|
| Nguồn điện (`ac_online`) | 1: cắm sạc | **0: dùng pin** |
| Ưu tiên năng lượng/hiệu năng (`epp`) | `balance_performance` | **`balance_power`** |
| Hồ sơ nguồn, governor, turbo | `balanced`, `powersave`, bật | Như cũ |
| Số lần hạ xung do nhiệt | 701 tới 3462 | 0 |
| Nhiệt độ CPU cao nhất | 89–96 °C | 66 °C |
| Xung nhịp CPU trung bình ở giai đoạn đỉnh | 2751 MHz (Spike chính thức) | **1869 MHz** |
| Phần mềm quay màn hình | Có ở Spike chính thức, không ở Load và Stress | Có |
| Thời gian máy đã bật lúc bắt đầu | 20 phút trở lên | Khoảng 9 phút (bật lúc 20:35:14) |

- **Máy chạy bằng pin, và hệ điều hành đã tự chuyển sang ưu tiên tiết kiệm điện.** Ở giai đoạn đỉnh, CPU chạy chậm hơn khoảng một phần ba so với lượt Spike chính thức (1869 so với 2751 MHz), và mát hơn nhiều.
- **Hệ quả cho cách đọc kết quả:** việc hệ thống sụp nặng ở 2600 VU trong lượt này có hai nguyên nhân có thể: mức tải, và CPU chạy chậm hơn. Với một lượt chạy, **không tách được hai nguyên nhân đó.** Các so sánh với đợt dò và lượt Stress ở mục 7 phải đọc với lưu ý này.
- **Câu hỏi chính của lượt này (hồi phục sau khi tải rút) ít bị ảnh hưởng hơn**, vì nó so hai giai đoạn của cùng một lượt chạy, trong cùng một điều kiện.
- Lúc tôi phân tích (20:51), pin còn 89% và đang xả.

Các trường còn lại của `meta.json`: backend còn sống sau khi chạy; log của JMeter không có dòng `ERROR` và không có `OutOfMemoryError`; RAM khả dụng trước khi chạy 12 057 MB; hàng chờ nhận kết nối tràn 20 384 lần và 13 637 gói SYN phải gửi lại; hostname `home`.

## 2. Hình dạng tải thực tế

```
python3 scripts/load_shape.py results/23120031_Spike_20261201_vuot_nguong_pin.jtl \
  --jmeter-log results/23120031_Spike_20261201_vuot_nguong_pin.jmeter.log \
  --group "Nền:0:20:250:200" --group "Đột biến:60:10:70:2400" --group "Đăng nhập sai:0:1:250:2"
```

Mốc 0 là dòng `Running the test!` của log (20:44:19,334).

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Nền                    200                   0.8                   20.7                248.2
  Đột biến              2400                  61.3                   70.9                128.5
  Đăng nhập sai            2                   4.5                    5.0                253.6

Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |            Nền |       Đột biến |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |       92 / 100 |          0 / 0 |          2 / 2 |            102 |            94 |         94 |     16.9 |
      10-20 |      192 / 199 |          0 / 0 |          2 / 2 |            201 |           194 |        194 |     66.9 |
      20-30 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.2 |
      30-40 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.3 |
      40-50 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.9 |
      50-60 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |     99.3 |
      60-70 |      200 / 200 |    2292 / 2377 |          2 / 2 |           2579 |          2494 |       2494 |    471.2 |
      70-80 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |    822.4 |
      80-90 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |   1012.5 |
     90-100 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |    784.1 |
    100-110 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |    835.4 |
    110-120 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |   1102.8 |
    120-130 |      200 / 200 |    2400 / 2400 |          2 / 2 |           2602 |          2602 |       2602 |    756.0 |
    130-140 |      200 / 200 |       2256 / 0 |          2 / 2 |            202 |          2458 |       2458 |    335.3 |
    140-150 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.6 |
    150-160 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.1 |
    160-170 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.8 |
    170-180 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |     99.9 |
    180-190 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |     99.8 |
    190-200 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    102.1 |
    200-210 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |     99.8 |
    210-220 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |     97.9 |
    220-230 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.9 |
    230-240 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    100.2 |
    240-250 |      200 / 200 |          0 / 0 |          2 / 2 |            202 |           202 |        202 |    101.5 |
    250-260 |        123 / 0 |          0 / 0 |          2 / 0 |              0 |           125 |        125 |     12.9 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

Script báo hình dạng tải khớp thiết kế ở mọi khoảng 10 giây, với dung sai đã khai (2 thread, 1 giây).

**JMeter khởi động được 2400 thread trong 10 giây.** Theo các dòng `Thread started` của nhóm Đột biến:

| | Lịch | Thực tế |
|---|---|---|
| Thread thứ 1 | giây 60,0 | 20:45:20,656, tức giây 61,3 |
| Thread thứ 1200 | giây 65,0 | 20:45:25,452, tức giây 66,1 |
| Thread thứ 2400 | giây 70,0 | 20:45:30,252, tức giây 70,9 |
| Thời gian từ thread 1 tới thread 2400 | 10,0 giây | 9,60 giây (250 thread/giây) |

- **Cả nhóm bắt đầu trễ 1,3 giây** so với lịch (lượt chính thức trễ 0,7 giây). Thread đầu của nhóm Nền cũng trễ hơn: giây 0,8 so với 0,3.
- **Dự đoán ghi trước khi chạy** là chưa biết JMeter có kịp 240 thread/giây không. Kết quả: kịp.
- Khi đột biến kết thúc, thread đầu tiên của nhóm dừng ở giây 128,5; nhóm còn 2535 mẫu bắt đầu sau giây 130, và mẫu cuối cùng kết thúc ở giây **135,1**. Lượt chính thức rút xong ở giây 132,2; ở đây lâu hơn vì các request đang dở mất nhiều giây mới xong.

## 3. Số liệu theo giai đoạn

```
python3 scripts/analyze_run.py results/23120031_Spike_20261201_vuot_nguong_pin --series 5 \
  --window "Trước đột biến:20:60" --window "Tăng đột biến:60:70" --window "Trong đột biến:70:130" \
  --window "Sau đột biến:130:250" --window "Sau khi tải rút hết:136:250"
```

Các cửa sổ giống lượt chính thức, cộng thêm một cửa sổ "sau khi tải rút hết" (giây 136–250) vì ở lượt này nhóm đột biến tới giây 135,1 mới rút xong. Một mẫu thuộc giai đoạn nếu nó bắt đầu trong giai đoạn đó; percentile theo nearest-rank trên cột `elapsed`, tính cả mẫu lỗi; tỉ lệ lỗi tính trên số mẫu của chính sampler. Thời gian tính bằng ms.

| Giai đoạn | Giây | VU | Request/giây (5 bước) | Lỗi |
|---|---|---|---|---|
| Trước đột biến | 20–60 | 200 | 99,5 | 0 / 3979 |
| Tăng đột biến | 60–70 | 200 → 2600 | 470,2 | 0 / 4702 |
| Trong đột biến | 70–130 | 2600 | 885,1 | **789** / 53 107 |
| Sau đột biến | 130–250 | 200 (còn mẫu của nhóm đột biến tới giây 135) | 119,2 | 0 / 14 300 |
| Sau khi tải rút hết | 136–250 | 200 | 99,6 | 0 / 11 355 |

**Ở đỉnh 2600 VU, throughput là 885,1 request/giây, thấp hơn lượt chính thức ở đỉnh 1800 VU (894,4).** Thêm 800 người dùng không làm hệ thống phục vụ được nhiều hơn.

### 3.1 Trước đột biến (giây 20–60, 200 VU)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 795 | 19.9 | 4.0 | 3 | 7 | 10 | 18 | 33 | 0 | 0.00 | 200: 795 |
| 02 GET /api/products?search= | 801 | 20.0 | 2.9 | 2 | 5 | 8 | 13 | 23 | 0 | 0.00 | 200: 801 |
| 03 GET /api/products/{id} | 796 | 19.9 | 2.8 | 2 | 5 | 9 | 17 | 23 | 0 | 0.00 | 200: 796 |
| 04 POST /api/cart | 800 | 20.0 | 2.0 | 2 | 3 | 3 | 4 | 9 | 0 | 0.00 | 200: 800 |
| 05 POST /api/checkout | 787 | 19.7 | 8.8 | 8 | 13 | 15 | 20 | 52 | 0 | 0.00 | 200: 787 |
| 01x POST /api/login (sai mật khẩu) | 38 | 0.9 | 3.7 | 3 | 7 | 8 | 11 | 11 | 0 | 0.00 | 401: 28, 403: 10 |

### 3.2 Tăng đột biến (giây 60–70)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 1863 | 186.3 | 62.4 | 10 | 232 | 324 | 477 | 501 | 0 | 0.00 | 200: 1863 |
| 02 GET /api/products?search= | 1356 | 135.6 | 12.4 | 8 | 29 | 35 | 49 | 65 | 0 | 0.00 | 200: 1356 |
| 03 GET /api/products/{id} | 860 | 86.0 | 14.8 | 12 | 34 | 39 | 52 | 63 | 0 | 0.00 | 200: 860 |
| 04 POST /api/cart | 392 | 39.2 | 6.9 | 5 | 16 | 21 | 25 | 27 | 0 | 0.00 | 200: 392 |
| 05 POST /api/checkout | 231 | 23.1 | 15.6 | 12 | 32 | 41 | 56 | 57 | 0 | 0.00 | 200: 231 |
| 01x POST /api/login (sai mật khẩu) | 10 | 1.0 | 56.8 | 5 | 185 | 244 | 244 | 244 | 0 | 0.00 | 403: 10 |

Login đã chậm ngay trong 10 giây tăng tải: p95 324 ms, so với 8 ms ở cùng giai đoạn của lượt chính thức. Chưa có lỗi và chưa có gói SYN nào phải gửi lại.

### 3.3 Trong đột biến (giây 70–130, 2600 VU)

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 11345 | 189.1 | 3320.9 | 3208 | 6435 | 8095 | 10761 | 15547 | 789 | 6.95 | 200: 10556, Non HTTP response code: org.apache.http.conn.Conne: 789 |
| 02 GET /api/products?search= | 10595 | 176.6 | 103.8 | 42 | 241 | 372 | 938 | 2347 | 0 | 0.00 | 200: 10595 |
| 03 GET /api/products/{id} | 10585 | 176.4 | 167.2 | 55 | 430 | 653 | 1918 | 2377 | 0 | 0.00 | 200: 10585 |
| 04 POST /api/cart | 10599 | 176.7 | 142.9 | 85 | 376 | 543 | 791 | 1127 | 0 | 0.00 | 200: 10599 |
| 05 POST /api/checkout | 9983 | 166.4 | 891.6 | 699 | 1947 | 2062 | 2241 | 2391 | 0 | 0.00 | 200: 9983 |
| 01x POST /api/login (sai mật khẩu) | 25 | 0.4 | 2808.5 | 3079 | 5900 | 7267 | 7720 | 7720 | 0 | 0.00 | 403: 25 |

- **Login:** trung vị 3208 ms, p95 8095 ms, p99 10 761 ms, lớn nhất 15 547 ms; 789 lỗi trên 11 345 lần (6,95%).
- **Checkout:** trung vị 699 ms, p95 2062 ms; không lỗi.
- **Search, detail, cart** không lỗi nhưng chậm rõ: trung vị 42–85 ms (trước đột biến: 2 ms), p95 372–653 ms, p99 791–1918 ms.
- **Nhánh đăng nhập sai** chỉ gửi được 25 mẫu trong 60 giây (bình thường khoảng 57) vì mỗi lần đăng nhập mất nhiều giây.

### 3.4 Lỗi

Cả lượt có **789 lỗi, cùng một loại, cùng ở bước login, tất cả trong giai đoạn đỉnh:**

| Loại lỗi | Sampler | Số mẫu | Đặc điểm |
|---|---|---|---|
| `org.apache.http.conn.ConnectTimeoutException` | 01 login | 789 | Không mở được kết nối TCP trong 5 giây; `elapsed` 5000–5070 ms |

| Giây | 70–75 | 75–80 | 90–95 | 105–110 | 115–120 | 120–125 |
|---|---|---|---|---|---|---|
| Số lỗi | 322 | 356 | 16 | 9 | 6 | 80 |

- **678 trong 789 lỗi (86%) rơi vào 10 giây đầu của giai đoạn đỉnh**, ngay sau khi 2400 người dùng mới cùng ập vào.
- **728 lỗi thuộc nhóm Đột biến, 61 lỗi thuộc nhóm Nền:** người dùng nền, vốn đang được phục vụ bình thường, cũng không đăng nhập được.
- **Không có mã 4xx hay 5xx nào** ngoài 401 và 403 mong đợi của nhánh đăng nhập sai (60 lần 401, 149 lần 403 trong cả lượt).
- **Tỉ lệ lỗi vượt ngưỡng 1% của tiêu chí "gãy"** ([báo cáo dò, mục 1.3](04_do_diem_gay.md)): 6,95% của login trong giai đoạn đỉnh; 4,65% của login tính cả lượt; 1,02% của mọi mẫu.

Phân bố thời gian mở kết nối của login trong giai đoạn đỉnh:

| < 10 ms | 10–899 ms | 900–1199 ms | 1200–2899 ms | 2900–3299 ms | 3300–4999 ms | ≥ 5000 ms (lỗi) |
|---|---|---|---|---|---|---|
| 6163 | 0 | 1456 | 1332 | 1129 | 476 | 789 |

46% số lần login (5182 trên 11 345) mất từ 900 ms trở lên chỉ để mở kết nối, và không lần nào rơi vào khoảng 10–899 ms: dấu hiệu gói SYN bị bỏ rồi gửi lại, như ở đợt dò. Bộ đếm của nhân Linux ghi 20 384 lần tràn hàng chờ nhận kết nối trong lượt này.

### 3.5 Sau đột biến

Theo cửa sổ được yêu cầu (giây 130–250):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 2709 | 22.6 | 355.5 | 3 | 2060 | 2688 | 3805 | 4473 | 0 | 0.00 | 200: 2709 |
| 02 GET /api/products?search= | 2538 | 21.1 | 54.4 | 2 | 12 | 544 | 807 | 1282 | 0 | 0.00 | 200: 2538 |
| 03 GET /api/products/{id} | 2874 | 23.9 | 189.7 | 2 | 963 | 1130 | 1279 | 1366 | 0 | 0.00 | 200: 2874 |
| 04 POST /api/cart | 2871 | 23.9 | 50.2 | 2 | 215 | 312 | 493 | 613 | 0 | 0.00 | 200: 2871 |
| 05 POST /api/checkout | 3308 | 27.6 | 282.4 | 11 | 1074 | 1171 | 1293 | 1366 | 0 | 0.00 | 200: 3308 |
| 01x POST /api/login (sai mật khẩu) | 119 | 1.0 | 71.2 | 3 | 9 | 14 | 3503 | 4491 | 0 | 0.00 | 401: 20, 403: 99 |

Các con số cao ở bảng này (p95 login 2688 ms, checkout 1171 ms) **đến hoàn toàn từ 5 giây đầu**, khi 2535 mẫu cuối của nhóm đột biến còn đang hoàn tất. Không mẫu nào bắt đầu sau giây 135 mất tới 200 ms.

Sau khi tải rút hết (giây 136–250):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 2251 | 19.7 | 3.9 | 3 | 6 | 10 | 19 | 60 | 0 | 0.00 | 200: 2251 |
| 02 GET /api/products?search= | 2309 | 20.3 | 2.8 | 2 | 4 | 7 | 16 | 43 | 0 | 0.00 | 200: 2309 |
| 03 GET /api/products/{id} | 2284 | 20.0 | 2.8 | 2 | 5 | 8 | 19 | 38 | 0 | 0.00 | 200: 2284 |
| 04 POST /api/cart | 2256 | 19.8 | 1.8 | 2 | 2 | 3 | 4 | 35 | 0 | 0.00 | 200: 2256 |
| 05 POST /api/checkout | 2255 | 19.8 | 9.0 | 7 | 13 | 17 | 31 | 56 | 0 | 0.00 | 200: 2255 |
| 01x POST /api/login (sai mật khẩu) | 117 | 1.0 | 4.1 | 3 | 7 | 10 | 16 | 27 | 0 | 0.00 | 401: 20, 403: 97 |

So với trước đột biến: p95 login 10 ms (trước: 10 ms), p95 checkout 17 ms (trước: 15 ms), p99 login 19 ms (trước: 18 ms), p99 checkout 31 ms (trước: 20 ms). Throughput 99,6 request/giây (trước: 99,5).

## 4. Thời gian hồi phục

**Mốc "mức trước đột biến":** p95 của tám khoảng 5 giây trong giai đoạn 20–60.

| | p95 của từng khoảng 5 giây, giây 20–60 | Khoảng dao động | p95 của cả giai đoạn |
|---|---|---|---|
| Login | 10, 9, 12, 10, 10, 9, 6, 16 | 6–16 ms | 10 ms |
| Checkout | 16, 15, 17, 14, 15, 15, 13, 14 | 13–17 ms | 15 ms |

"Đã hồi phục" nghĩa là p95 của khoảng 5 giây nằm trong khoảng dao động trước đột biến, như ở [báo cáo Spike chính thức, mục 4](10_ket_qua_spike.md).

| Giây | Mẫu của nhóm Đột biến | Mẫu login | p95 login | p95 checkout | Trong khoảng trước đột biến? |
|---|---|---|---|---|---|
| 115–120 (đỉnh) | 4912 | 798 | 8058 | 2236 | Không |
| 120–125 (đỉnh) | 2754 | 1684 | 9803 | 1795 | Không |
| 125–130 (đỉnh) | 4229 | 237 | 8715 | 448 | Không |
| **130–135** | 2535 | 427 | **3939** | **1266** | Không |
| **135–140** | **0** | 103 | **5** | **9** | **Có** |
| 140–145 | 0 | 90 | 12 | 15 | Có |
| 145–150 | 0 | 105 | 7 | 14 | Có |
| 150–155 | 0 | 86 | 13 | 14 | Có |
| 155–160 | 0 | 112 | 11 | 17 | Có |

**Kết quả:**

| | Thời gian hồi phục |
|---|---|
| **Login** | **Trong vòng 5–10 giây sau giây 130.** Khoảng 130–135: 3939 ms. Khoảng 135–140: 5 ms |
| **Checkout** | **Trong vòng 5–10 giây sau giây 130.** Khoảng 130–135: 1266 ms. Khoảng 135–140: 9 ms |
| Tính từ lúc tải thật sự rút hết (giây 135,1) | **Không đo được độ trễ nào:** khoảng 5 giây đầu tiên không còn mẫu của nhóm đột biến đã ở mức bình thường |

- **Mẫu chậm cuối cùng kết thúc đúng lúc nhóm đột biến rút xong:** mẫu cuối cùng mất từ 1 giây trở lên kết thúc ở giây 135,1, trùng với mẫu cuối cùng của nhóm Đột biến. Sau giây 135 không mẫu nào mất tới 200 ms.
- **Hệ thống giữ ở mức bình thường suốt phần còn lại.** Trong 23 khoảng 5 giây từ giây 135 tới 250, p95 của login là 5–14 ms ở 22 khoảng và 26 ms ở một khoảng (175–180). p95 của checkout là 8–18 ms ở 21 khoảng, và 34 ms, 31 ms ở hai khoảng (175–180, 180–185).
- **Đỉnh nhỏ ở giây 175–185** vượt khoảng dao động trước đột biến của lượt này (6–16 và 13–17 ms). Ở lượt chính thức, các đỉnh cùng cỡ (26 và 35 ms) xuất hiện cả trước đột biến, nên không có cơ sở để quy đỉnh này cho đột biến.
- **Hàng chờ không để lại dư âm:** không mẫu login nào sau giây 135 mất từ 900 ms trở lên để mở kết nối.

**Điều kết quả này cho thấy, và giới hạn của nó:**

- Ở đợt dò và lượt Stress, hệ thống đã sụp thì không tự hồi phục **khi tải còn nguyên**. Lượt này cho thấy **khi tải rút đi thì nó hồi phục gần như tức thời**. Trạng thái sụp vì vậy gắn với lượng công việc đang chờ, không phải một hư hỏng kéo dài của backend.
- Độ phân giải là 5 giây, và sau giây 135 mỗi khoảng chỉ có khoảng 100 mẫu login.
- Kết quả là của một lượt chạy, với đỉnh chỉ giữ 60 giây. Không biết sau một lần sụp dài hơn (ví dụ 10 phút) hệ thống có hồi phục nhanh như vậy không.

Bộ nhớ của backend: RSS của `node` tăng từ 121 lên 181 MB trong giai đoạn đỉnh và về 120 MB khi lượt chạy kết thúc.

Chuỗi thời gian quanh đột biến, mỗi dòng 5 giây (đầy đủ ở `results/23120031_Spike_20261201_vuot_nguong_pin.so_lieu.md`):

| Giây | allThreads max | Request/giây | Vòng/giây | Login: trung vị / p95 | Login sau kết nối: trung vị / p95 | Login có Connect ≥ 900 ms (%) | Search: trung vị / p95 / p99 | Cart: trung vị / p95 / p99 | Checkout: trung vị / p95 | Lỗi | CPU luồng chính node TB / max | Lời gọi ghi node (/giây) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 55–60 | 202 | 97 | 19.0 | 3 / 16 | 2 / 16 | 0.0 | 2 / 8 / 12 | 2 / 3 / 4 | 9 / 14 | 0 | 17 / 18 | 542 |
| 60–65 | 1122 | 191 | 101.2 | 4 / 12 | 3 / 12 | 0.0 | 2 / 11 / 14 | 2 / 4 / 5 | 8 / 14 | 0 | 27 / 47 | 735 |
| 65–70 | 2494 | 749 | 271.4 | 21 / 429 | 21 / 428 | 0.0 | 10 / 37 / 50 | 7 / 22 / 26 | 17 / 44 | 0 | 69 / 83 | 1582 |
| 70–75 | 2602 | 1025 | 230.8 | 5767 / 8496 | 3707 / 8455 | 34.7 | 114 / 476 / 514 | 91 / 204 / 232 | 400 / 531 | 322 | 67 / 83 | 2827 |
| 75–80 | 2602 | 619 | 249.2 | 4773 / 5930 | 1296 / 3817 | 84.6 | 141 / 504 / 588 | 101 / 222 / 248 | 220 / 508 | 356 | 38 / 43 | 3723 |
| 80–85 | 2602 | 761 | 219.6 | 881 / 2632 | 552 / 1346 | 29.0 | 8 / 43 / 64 | 5 / 20 / 31 | 36 / 80 | 0 | 70 / 94 | 2172 |
| 85–90 | 2602 | 1263 | 70.6 | 5297 / 6391 | 5297 / 6391 | 0.0 | 49 / 220 / 885 | 57 / 240 / 298 | 273 / 976 | 0 | 77 / 90 | 3082 |
| 90–95 | 2602 | 678 | 274.6 | 3460 / 5296 | 574 / 4765 | 74.3 | 1483 / 1994 / 2045 | 460 / 786 / 965 | 1577 / 2112 | 16 | 30 / 47 | 5407 |
| 95–100 | 2602 | 890 | 189.8 | 425 / 10592 | 421 / 10591 | 2.5 | 137 / 236 / 257 | 18 / 66 / 124 | 40 / 239 | 0 | 69 / 90 | 2450 |
| 100–105 | 2602 | 1079 | 63.6 | 4316 / 7333 | 4315 / 7333 | 0.0 | 224 / 1014 / 2046 | 109 / 487 / 629 | 1134 / 2067 | 0 | 59 / 70 | 3044 |
| 105–110 | 2602 | 591 | 343.0 | 1877 / 5005 | 775 / 2569 | 58.1 | 6 / 1450 / 1913 | 226 / 858 / 1006 | 1533 / 2034 | 9 | 38 / 83 | 5066 |
| 110–115 | 2602 | 1139 | 84.0 | 451 / 1077 | 428 / 1077 | 0.5 | 8 / 33 / 44 | 6 / 22 / 25 | 13 / 40 | 0 | 82 / 87 | 2528 |
| 115–120 | 2602 | 1065 | 159.6 | 4515 / 8058 | 4300 / 6036 | 31.5 | 429 / 1662 / 1975 | 159 / 724 / 1004 | 1331 / 2236 | 6 | 55 / 84 | 4569 |
| 120–125 | 2602 | 595 | 336.8 | 3114 / 9803 | 984 / 6709 | 61.5 | 94 / 136 / 159 | 366 / 811 / 852 | 991 / 1795 | 80 | 42 / 76 | 4514 |
| 125–130 | 2602 | 917 | 47.4 | 5012 / 8715 | 4983 / 6716 | 33.8 | 133 / 383 / 448 | 65 / 171 / 208 | 301 / 448 | 0 | 69 / 79 | 1460 |
| 130–135 | 2458 | 573 | 85.4 | 2185 / 3939 | 2184 / 3939 | 37.2 | 596 / 1100 / 1171 | 212 / 491 / 576 | 879 / 1266 | 0 | 43 / 65 | 4175 |
| 135–140 | 213 | 97 | 20.6 | 3 / 5 | 3 / 5 | 0.0 | 2 / 5 / 6 | 2 / 3 / 6 | 6 / 9 | 0 | 27 / 67 | 727 |
| 140–145 | 202 | 102 | 18.0 | 3 / 12 | 3 / 12 | 0.0 | 2 / 5 / 12 | 2 / 2 / 3 | 6 / 15 | 0 | 16 / 18 | 591 |

Diễn biến:

- **Giây 65–70:** login bắt đầu chậm (p95 429 ms) khi 2400 thread đang ập vào; chưa có gửi lại SYN.
- **Giây 70–75:** sụp. Trung vị login 5767 ms, 34,7% mẫu login phải gửi lại SYN, 322 lỗi trong 5 giây.
- **Giây 75–130:** hệ thống dao động mạnh thay vì ổn định ở một mức. Số vòng mới mỗi giây nhảy giữa 47 và 343, vì các thread bị kẹt ở login rồi được thả ra theo từng đợt.
- **Giây 130–135:** tải đang rút.
- **Từ giây 135:** bình thường.

## 5. Đơn hàng trong DB

| | Số lượng |
|---|---|
| Mẫu checkout thành công trong `.jtl` (cả lượt) | 14 426 |
| Đơn hàng trong DB sau khi chạy (`orders_in_db_after`) | 14 426 |
| Đếm lại trực tiếp trong file SQLite sau khi chạy | 14 426 |
| Chênh lệch | 0 |

Ngay cả khi 789 lần login thất bại, không có đơn hàng nào bị thiếu hay thừa so với số checkout mà JMeter ghi nhận thành công.

## 6. Tài nguyên và máy sinh tải

| Giai đoạn | CPU `node` TB / max (% một lõi) | CPU luồng chính `node` TB / max | CPU `java` TB / max | CPU máy bận TB / max (% của 8 lõi) | iowait TB / max | RSS `node` đầu → cuối (MB) | Lời gọi ghi `node` TB (/giây) | Xung nhịp TB (MHz) | Nhiệt độ max (°C) | CPU tiến trình khác TB / max (% một lõi) |
|---|---|---|---|---|---|---|---|---|---|---|
| Trước đột biến | 23,9 / 31 | 17,7 / 21 | 40,5 / 75 | 20,7 / 31,0 | 1,0 / 1,6 | 83 → 105 | 582 | 1240 | 59 | 101 / 184 |
| Tăng đột biến | 70,5 / 112 | 48,0 / 83 | 124,8 / 243 | 36,6 / 50,9 | 1,1 / 1,9 | 70 → 111 | 1159 | 1652 | 64 | 97 / 117 |
| Trong đột biến | 79,1 / 128 | **57,9 / 94** | 68,4 / 226 | 28,9 / 54,2 | 4,8 / 9,4 | 121 → 181 | 3403 | 1869 | 66 | 83 / 113 |
| Sau đột biến | 25,4 / 85 | 18,6 / 67 | 10,7 / 75 | 16,8 / 31,5 | 1,3 / 7,8 | 181 → 120 | 740 | 1155 | 65 | 99 / 136 |

- **Luồng chính của `node` ở gần trần hơn mọi lượt trước:** trung bình 57,9% một lõi ở giai đoạn đỉnh, và trung bình theo từng 5 giây lên tới 67–82% (các khoảng 65–75, 80–90, 95–100, 110–115, 125–130), có giây đạt 94%. Ở lượt Stress, bậc 2600 VU chỉ là 47,6%. Một phần của chênh lệch này là do CPU chạy ở xung nhịp thấp hơn (mục 1.1): cùng một lượng việc chiếm nhiều phần trăm thời gian CPU hơn.
- **Số lời gọi ghi của `node` thấp hơn các lượt trước** (3403 mỗi giây ở đỉnh, so với 5379 ở bậc 2600 VU của Stress): backend làm được ít việc hơn.
- **JMeter gửi đúng nhịp:** quãng nghỉ thực tế giữa các mẫu trung bình 1987–1995 ms ở các giai đoạn chính (cấu hình 2000 ms), dài nhất vượt cấu hình 53 ms. `java` dùng trung bình 125% một lõi (cao nhất 243%) trong 10 giây khởi động 2400 thread. Có 40 lần GC dừng, lần lâu nhất 98 ms. RSS của `java` lớn nhất 2259 MB; RAM khả dụng không xuống dưới 9424 MB.
- **Phần mềm quay màn hình và các tiến trình khác chiếm trung bình 0,83–1,01 lõi** suốt lượt chạy, nhiều hơn lượt Spike chính thức (0,45–0,78 lõi).
- **Máy bận nhiều nhất 54% của 8 lõi** ở giai đoạn đỉnh; vẫn còn lõi rảnh.

## 7. So với các lần đo khác ở cùng mức tải

| | Dò, 2600 VU (30/11) | Stress, bậc 5 (2600 VU, 01/12) | Lượt này, đỉnh 2600 VU |
|---|---|---|---|
| Cách tăng tải | 60 giây từ 0 | 30 giây từ 2200 | **10 giây từ 200** |
| Nguồn điện | Cắm sạc | Cắm sạc | **Pin** |
| Request/giây | 1088,1 | 1269,5 | 885,1 |
| p95 login / checkout | 4350 / 2401 ms | 1033 / 55 ms | 8095 / 2062 ms |
| Lỗi của login | 0 | 0 | 6,95% |
| Hàng chờ kết nối tràn | 13 546 lần | (cả lượt Stress: 27 405) | 20 384 lần |
| Thời điểm sụp | Sau khoảng 45 giây giữ | Sau khoảng 75 giây giữ | **Ngay khi đột biến lên đủ** |

Và so với lượt Spike chính thức:

| | Spike chính thức (đỉnh 1800 VU) | Lượt này (đỉnh 2600 VU) |
|---|---|---|
| Request/giây ở đỉnh | 894,4 | 885,1 |
| p95 login ở đỉnh | 43 ms | 8095 ms |
| p95 login trong 10 giây tăng tải | 8 ms | 324 ms |
| Lỗi | 0 | 789 |
| Số lần login mỗi giây trong 5 giây dồn dập nhất lúc tăng tải (giây 65–70) | 189,0 | 271,4 |
| Hồi phục sau khi tải rút | Trong vòng 5 giây (hệ thống không quá tải) | Trong vòng 5–10 giây (từ trạng thái sụp) |

**Về ba dự đoán ghi trước khi chạy** ([báo cáo plan Spike, mục 3](07_plan_spike.md)):

| Dự đoán | Kết quả |
|---|---|
| Chưa biết JMeter có khởi động kịp 240 thread/giây | Kịp: 2400 thread trong 9,6 giây |
| Login sẽ chậm ngay từ lúc đột biến ập vào, vì số kết nối mới vượt mức 240–250 mỗi giây | Đúng với quan sát: p95 login 324 ms trong 10 giây tăng tải, rồi sụp ở giây 70–75 |
| Hệ thống có thể sụp trong 60 giây ở đỉnh, cũng có thể không | Sụp, và sớm hơn dự kiến |

**Các bảng ở mục này chỉ để thấy mức chênh; không rút kết luận từ chúng (mục 0.3).** Dự đoán thứ hai khớp với quan sát, nhưng lượt này còn khác các lượt trước ở chỗ máy dùng pin và có phần mềm quay màn hình. Kết quả không phân biệt được ba cách giải thích: số kết nối mới vượt trần, mức tải 2600 VU tự nó là quá tải, hay CPU chạy chậm hơn. Muốn tách phải chạy lại cùng lượt này khi cắm sạc.

## 8. Tình trạng lockout sau lượt chạy và cách reset

Trạng thái đọc từ file `database.sqlite` do lượt chạy để lại, ở chế độ chỉ đọc, lúc 20:52:38 (backend đã tắt):

```
orders|14426
lock accounts with locked_until|20
lock accounts by login_attempts|6|20
locked_until min/max|2026-12-01T13:51:05.474Z|2026-12-01T13:51:25.653Z
main accounts touched|0
```

| | Kết quả |
|---|---|
| Tài khoản nhánh đăng nhập sai có `locked_until` | 20 / 20 |
| `login_attempts` của các tài khoản đó | 6 ở cả 20 tài khoản |
| Thời điểm hết khóa | 20:51:05 tới 20:51:25 giờ Việt Nam |
| Tài khoản luồng chính có bộ đếm khác 0 hoặc bị khóa | 0 / 3500 |

- **Bộ đếm 6 khớp với `.jtl`:** 3 lần sai được tính cho mỗi tài khoản; 20 × 3 = 60, đúng bằng 60 lần 401.
- **789 lần login hết thời gian chờ không làm khóa tài khoản nào.** Các request đó không tới được backend, nên bộ đếm đăng nhập sai không bị đụng tới. Lỗi kết nối và khóa tài khoản là hai chuyện tách biệt.
- Lúc đọc, thời hạn khóa đã qua khoảng 1 phút, nhưng bộ đếm vẫn là 6.

Reset bằng cách khởi động lại backend rồi seed lại, như ở [báo cáo Stress, mục 6.2](09_ket_qua_stress.md). Sau reset, qua API:

```
users: 3522 | tài khoản nhánh đăng nhập sai: 20 | đang khóa: 0 | login_attempts khác 0: 0
orders: 0
hw05_lock01 đăng nhập đúng mật khẩu: HTTP 200
```

Toàn bộ lệnh và output ở [`evidence/spike_vuot_nguong_pin/reset_lockout.log`](../evidence/spike_vuot_nguong_pin/reset_lockout.log). Sau khi kiểm chứng, backend đã được tắt lại.

## 9. Ảnh cắt từ video

Sinh viên quay video toàn bộ lượt chạy (1280×720, 317,9 giây, bắt đầu quay lúc 20:43:48,6). Tám khung hình được cắt bằng `ffmpeg` lúc 20:52, và **từng ảnh đã được mở xem trước khi đặt tên**. **Sau đó file video đã bị xóa nhầm;** tám ảnh này là phần còn lại của nó, và không cắt thêm được ảnh nào khác.

Mốc 0 của test (20:44:19,334) ứng với giây 30,7 của video. Giây của test trong bảng được kiểm lại bằng dòng `Uptime` của `htop` trong từng khung hình; hai cách lệch nhau không quá 1 giây.

| Ảnh | Giây của video | Giây của test | `Uptime` trong ảnh | Nội dung thấy được trong ảnh |
|---|---|---|---|---|
| [`01_giay040_truoc_dot_bien_200VU.png`](../evidence/spike_vuot_nguong_pin/01_giay040_truoc_dot_bien_200VU.png) | 70,7 | 40 | 00:09:44 | Lệnh chạy có `-JburstVu=2400` và tên file `..._vuot_nguong`; `node server.js` (PID 8313) 21,5% CPU, RES 104M |
| [`02_giay065_dang_tang_dot_bien.png`](../evidence/spike_vuot_nguong_pin/02_giay065_dang_tang_dot_bien.png) | 96,7 | 65 | 00:10:09 | Đang tăng đột biến: `node` 78,9% CPU; các lõi CPU bận 30–49%; `Active: 202` ở dòng `summary` gần nhất |
| [`03_giay076_vua_len_du_2600VU.png`](../evidence/spike_vuot_nguong_pin/03_giay076_vua_len_du_2600VU.png) | 106,7 | 76 | 00:10:20 | `summary + 7217 ... Max: 540 ... Active: 2539`; `node` 53,7% CPU, RES 151M |
| [`04_giay100_dinh_2600VU_node_98pct.png`](../evidence/spike_vuot_nguong_pin/04_giay100_dinh_2600VU_node_98pct.png) | 130,7 | 100 | 00:10:44 | `node` **98,8% CPU**, RES 172M; tải trung bình của máy 2,76 |
| [`05_giay126_cuoi_dinh_694_loi.png`](../evidence/spike_vuot_nguong_pin/05_giay126_cuoi_dinh_694_loi.png) | 157,7 | 126 | 00:11:10 | `summary + 26062 in 00:00:30 = 868.7/s Avg: 960 ... Max: 15547 Err: 694 (2.66%) Active: 2602`; `node` 80,4% CPU, RES 181M |
| [`06_giay137_vua_roi_ve_nen.png`](../evidence/spike_vuot_nguong_pin/06_giay137_vua_roi_ve_nen.png) | 168,7 | 137 | 00:11:21 | Tổng lỗi `789 (1.26%)`; số thread trên máy giảm còn 860; `node` 23,0% CPU |
| [`07_giay192_sau_dot_bien_200VU.png`](../evidence/spike_vuot_nguong_pin/07_giay192_sau_dot_bien_200VU.png) | 222,7 | 192 | 00:12:16 | `summary + 3001 in 00:00:30 = 100.0/s Avg: 4 ... Max: 43 Err: 0 ... Active: 202 ... Finished: 2400`; `node` 21,6% CPU, RES 119M |
| [`08_sau_khi_xong_meta_json.png`](../evidence/spike_vuot_nguong_pin/08_sau_khi_xong_meta_json.png) | 300 | sau khi xong | 00:13:33 | Dòng tổng `summary = 77247 ... Err: 789 (1.02%)`, nội dung `meta.json` (có `"ac_online": "0"`), dòng `xong`; `htop` không còn tiến trình `server.js` |

- **Mọi khung hình đều có terminal chạy JMeter và `htop` lọc theo `server.js` trong cùng khung.**
- **Số trên ảnh khớp với file ghi tài nguyên và `.jtl`:** PID 8313 trùng `node_pid`; RES 104M → 172M → 181M → 119M trùng với đường RSS; ảnh 07 cho thấy sau đột biến thời gian trung bình là 4 ms và lớn nhất 43 ms trong 30 giây, không lỗi.
- **Ảnh 04 cho thấy tiến trình `node` ở 98,8% CPU.** Con số này của `htop` là của cả tiến trình, gồm cả các luồng phụ; `monitor.csv` ghi luồng chính ở cùng thời điểm (giây 98–103) là 63–75%, và cả tiến trình là 78–97%.
- **`Uptime` cho thấy máy mới bật khoảng 9 phút** khi lượt chạy bắt đầu.

## 10. Giới hạn

| Nội dung | Tình trạng |
|---|---|
| **Máy dùng pin** | Điều kiện khác mọi lượt trước (mục 0.1 và 1.1). Phân loại kết luận dùng được và không dùng được ở mục 0.2, 0.3 |
| Video đã bị xóa | Chỉ còn tám khung hình ở mục 9 |
| Có phần mềm quay màn hình | Chiếm trung bình 0,83–1,01 lõi |
| Chỉ một lượt chạy | Không có lượt lặp lại, và không có lượt đối chứng khi cắm sạc |
| Đỉnh chỉ giữ 60 giây | Kết luận về hồi phục áp dụng cho một lần sụp dài 60 giây |
| Độ phân giải 5 giây | "Hồi phục trong 5–10 giây sau giây 130" không nói được chính xác hơn; thực tế nó trùng với lúc nhóm đột biến rút xong (giây 135,1) |
| Nguyên nhân gốc của việc sụp | Chưa xác định; lượt này không thêm bằng chứng phân biệt được các giả thuyết ở [báo cáo dò, mục 6.3](04_do_diem_gay.md) |
| Report view trong GUI cho lượt này | Chưa có, và không bắt buộc: đây là lượt bổ sung; ba report view của ba kịch bản chính thức đã có ở báo cáo 08, 09, 10 |
