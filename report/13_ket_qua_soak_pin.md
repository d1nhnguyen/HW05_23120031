# Kết quả lượt bổ sung CHẠY BẰNG PIN: Soak (1500 VU, 15 phút)

> **Lượt này chạy khi máy không cắm sạc.** `meta.json` ghi `ac_online: 0` và `epp: balance_power`; CPU chạy ở khoảng một nửa xung nhịp so với các bậc tải tương đương của lượt Stress cắm sạc. **Các số đo thời gian đáp ứng và throughput của lượt này không so được với các lượt trước, và không được dùng để kết luận về sức chịu tải của hệ thống.** Kết luận duy nhất còn dùng được là dạng đường tăng bộ nhớ của backend theo thời gian. Mọi file của lượt này mang hậu tố `_pin`.

- **Plan:** [`test-plans/23120031_Soak_20261201.jmx`](../test-plans/23120031_Soak_20261201.jmx), thiết kế ở [báo cáo plan Soak](11_plan_soak.md).
- **Lượt chạy:** một lần duy nhất, 20:59:00–21:16:02 ngày 01/12/2026, do sinh viên tự chạy trên terminal, có phần mềm quay màn hình chạy suốt lượt. Lượt này bắt đầu 10 phút sau khi lượt Spike vượt ngưỡng (cũng chạy bằng pin, [báo cáo 12](12_ket_qua_spike_vuot_nguong.md)) kết thúc.
- **Kết quả không bị xóa hay sửa.** File `.jtl` là bản thô nguyên vẹn (654 684 mẫu, 93,2 MB); chỉ tên file được đổi (mục 1).
- **Video của lượt này đã bị xóa nhầm** sau khi các khung hình ở mục 8 được cắt ra.
- **Lượt Soak chạy lại khi cắm sạc**, với tên kết quả không có hậu tố, đã được thực hiện lúc 21:57 cùng ngày: [báo cáo 15](15_ket_qua_soak.md), có bảng so hai lượt ở mục 6. Đó là lượt endurance chính thức của bài. Các chỗ bên dưới ghi "chờ lượt cắm sạc" là viết trước lượt đó và được giữ nguyên.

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

Ở lượt này, luồng chính của `node` dùng trung bình 62,1% một lõi để phục vụ 1500 VU. Khi cắm sạc, hai bậc 1400 và 1800 VU của Stress chỉ cần 34,0% và 38,8%. Cùng một lượng việc chiếm gần gấp đôi thời gian CPU.

### 0.2 Còn dùng được: RSS của backend theo thời gian

Đây là câu hỏi thứ nhất của [báo cáo plan Soak](11_plan_soak.md). Số liệu ở mục 3.

| Kết luận | Vì sao còn dùng được |
|---|---|
| Trong 15 phút giữ tải cố định, RSS của `node` **tăng gần như tuyến tính và không ổn định lại**: từ 151 lên 236 MB | Lượng bộ nhớ backend cấp phát phụ thuộc vào số request nó xử lý, không phụ thuộc trực tiếp vào xung nhịp CPU. Dạng của đường tăng là điều rút ra được |
| Không có lần nào RSS giảm trong lúc giữ tải | Như trên |
| Khi hết tải, RSS **giảm về 92 MB trong khoảng 25 giây**, thấp hơn cả lúc bắt đầu | Phần bộ nhớ tăng thêm là bộ nhớ thu hồi được, không phải bộ nhớ bị giữ lại vĩnh viễn |
| Số đơn hàng trong DB bằng số checkout thành công (130 252) | Là kiểm tra tính đúng đắn |
| JMeter giữ được 1500 thread trong 17 phút và gửi đúng nhịp | Là khả năng của máy sinh tải, trong điều kiện bất lợi hơn |

**Giới hạn của chính kết luận này:** độ dốc cụ thể (5,55 MB mỗi phút) là của lượt này, khi backend xử lý 135 vòng mỗi giây thay vì khoảng 150 như thiết kế. Con số đó cần được đo lại ở lượt cắm sạc. Điều dùng được là **dạng** của đường (tăng đều, không đi ngang, thu hồi được sau khi hết tải), không phải giá trị độ dốc.

### 0.3 Không dùng được: thời gian đáp ứng và ngưỡng gãy

Đây là câu hỏi thứ hai của báo cáo plan (p95 đầu so với cuối lượt). **Lượt này không trả lời được câu hỏi đó.**

| Con số hoặc nhận định | Vì sao không dùng được |
|---|---|
| p95 và p99 của mọi sampler (ví dụ p95 login 2693 ms trong cả 15 phút) | CPU chạy ở khoảng một nửa xung nhịp. Ở các lượt cắm sạc, 1400–1800 VU cho p95 login 18–23 ms |
| Nhận định "hệ thống quá tải ở 1500 VU" | Theo tiêu chí p95 ≥ 1 giây thì lượt này "gãy" ngay từ phút giữ tải đầu tiên. Đó là ngưỡng của máy khi dùng pin; nó **không** thay cho kết luận "ổn định tới 1800 VU" của đợt dò và lượt Stress |
| So p95 của 3 phút đầu với 3 phút cuối | Hệ thống ở trạng thái quá tải suốt lượt, nên khác biệt giữa đầu và cuối là dao động của một hệ thống đang quá tải, không phải ảnh hưởng của thời gian chạy lên một hệ thống khỏe. Số liệu vẫn được ghi ở mục 4 |
| Throughput 676,8 request/giây | Thấp hơn khoảng 750 của thiết kế vì người dùng ảo bị giữ lại bởi thời gian đáp ứng dài |
| 4488 lần tràn hàng chờ nhận kết nối | Hệ quả của việc quá tải khi dùng pin |
| "Ngưỡng endurance" của đề bài (throughput ổn định tối đa, trần bộ nhớ) | **Chưa có.** Phải lấy từ lượt chạy lại khi cắm sạc |

## 1. Lượt chạy

Lệnh đã chạy, đúng như trong [báo cáo plan Soak](11_plan_soak.md), không có `FORCE=1`:

```
REPORT_DIR=reports/23120031_Soak_20261201 MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Soak_20261201 results/23120031_Soak_20261201
```

Sau khi phát hiện lượt này chạy bằng pin, toàn bộ file kết quả, thư mục HTML report và thư mục bằng chứng được đổi tên thêm hậu tố `_pin`, để tên không hậu tố dành cho lượt chạy lại khi cắm sạc. Nội dung các file do lượt chạy sinh ra không đổi; các file `.hinh_dang.txt` và `.so_lieu.*` (do script phân tích sinh) được sinh lại sau khi đổi tên.

| | Trước khi đổi tên | Sau khi đổi tên |
|---|---|---|
| File kết quả | `results/23120031_Soak_20261201.*` | `results/23120031_Soak_20261201_pin.*` |
| HTML report | `reports/23120031_Soak_20261201/` | `reports/23120031_Soak_20261201_pin/` |
| Bằng chứng | (chưa có) | `evidence/soak_pin/` |
| SHA-256 của `.jtl` | `816df90c86ee3c6c360ed9165987de3e31673446396fc884ddaa9e5d3bf14672` | `816df90c86ee3c6c360ed9165987de3e31673446396fc884ddaa9e5d3bf14672` |

| File | Nội dung |
|---|---|
| [`results/23120031_Soak_20261201_pin.jtl`](../results/23120031_Soak_20261201_pin.jtl) | Log thô, 654 684 mẫu, 93 239 617 byte |
| [`reports/23120031_Soak_20261201_pin/`](../reports/23120031_Soak_20261201_pin/index.html) | HTML report do JMeter sinh |
| `results/23120031_Soak_20261201_pin.console.log`, `.jmeter.log`, `.gc.log`, `.backend.log` | Log của JMeter và của backend |
| `results/23120031_Soak_20261201_pin.monitor.csv`, `.meta.json` | Tài nguyên mỗi giây, thông tin lượt chạy |
| `results/23120031_Soak_20261201_pin.hinh_dang.txt`, `.so_lieu.md`, `.so_lieu.json` | Kết quả của hai script phân tích |

File `.jtl` nặng 93,2 MB, dưới ngưỡng 95 MB, nên được commit ở dạng thô. (Dự kiến ban đầu là 96–101 MB; thực tế ít mẫu hơn vì hệ thống chạy chậm.)

Nội dung `meta.json`:

```json
{"plan": "23120031_Soak_20261201", "jmeter_args": "", "accounts": 3500, "heap": "2g",
 "started": "2026-12-01T20:58:58+07:00", "ended": "2026-12-01T21:16:25+07:00", "wall_s": 1047,
 "node_pid": 14437, "node_alive_after": true, "orders_in_db_after": 130252,
 "jmeter_log_errors": 0, "jmeter_oom": 0,
 "mem_avail_before_mb": 11838, "listen_overflows": 4488, "syn_retrans": 3094,
 "thermal_throttle_events": "0",
 "power_profile": "balanced", "ac_online": "0",
 "governor": "powersave",
 "epp": "balance_power",
 "no_turbo": "0", "hostname": "home"}
```

Backend còn sống sau khi chạy; log của JMeter không có dòng `ERROR` và không có `OutOfMemoryError`; RAM khả dụng trước khi chạy 11 838 MB; `thermal_throttle_events` bằng 0; hostname `home`.

## 2. Hình dạng tải thực tế

```
python3 scripts/load_shape.py results/23120031_Soak_20261201_pin.jtl \
  --jmeter-log results/23120031_Soak_20261201_pin.jmeter.log \
  --group "Luồng chính:0:120:1020:1500" --group "Đăng nhập sai:0:1:1020:2"
```

Mốc 0 là dòng `Running the test!` của log (20:59:00,415).

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Luồng chính           1500                   0.4                  120.3               1017.6
  Đăng nhập sai            2                   2.5                    3.0               1022.0

Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |    Luồng chính |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |      121 / 124 |          2 / 2 |            126 |           123 |        123 |     25.2 |
      10-20 |      246 / 249 |          2 / 2 |            251 |           248 |        248 |     87.1 |
    100-110 |    1371 / 1374 |          2 / 2 |           1376 |          1373 |       1373 |    646.6 |
    110-120 |    1500 / 1499 |          2 / 2 |           1501 |          1502 |       1502 |    701.9 |
    120-130 |    1500 / 1500 |          2 / 2 |           1502 |          1502 |       1502 |    705.7 |
    130-140 |    1500 / 1500 |          2 / 2 |           1502 |          1502 |       1502 |    726.3 |
  1000-1010 |    1500 / 1500 |          2 / 2 |           1502 |          1502 |       1502 |    690.7 |
  1010-1020 |    1500 / 1500 |          2 / 2 |           1502 |          1502 |       1502 |    680.1 |
  1020-1030 |       1071 / 0 |          1 / 0 |              0 |          1072 |       1073 |    106.1 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

(Lược bớt các dòng giữa; bảng đầy đủ 104 dòng ở `results/23120031_Soak_20261201_pin.hinh_dang.txt`.)

Hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread, 1 giây): thread thứ 1500 khởi động ở giây 120,3; 1500 thread được giữ tới giây 1020; mẫu cuối cùng kết thúc ở giây 1022,5. Quãng nghỉ thực tế giữa các mẫu trung bình 1999 ms (cấu hình 2000 ms), dài nhất vượt cấu hình 59 ms. JMeter có 68 lần GC dừng, lần lâu nhất 68 ms; RSS của `java` lớn nhất 2038 MB.

## 3. RSS của backend theo thời gian (kết luận còn dùng được)

Số liệu từ cột `node_rss_kb` của `results/23120031_Soak_20261201_pin.monitor.csv`, mỗi giây một mẫu, 1050 mẫu.

| Phút | Giây | Giai đoạn | RSS đầu phút (MB) | RSS cuối phút (MB) | Thay đổi (MB) |
|---|---|---|---|---|---|
| 1 | 0–60 | ramp-up | 107 | 120 | +12 |
| 2 | 60–120 | ramp-up | 120 | 150 | +31 |
| 3 | 120–180 | giữ tải | 151 | 161 | +10 |
| 4 | 180–240 | giữ tải | 161 | 166 | +5 |
| 5 | 240–300 | giữ tải | 166 | 171 | +5 |
| 6 | 300–360 | giữ tải | 171 | 181 | +10 |
| 7 | 360–420 | giữ tải | 181 | 189 | +8 |
| 8 | 420–480 | giữ tải | 189 | 191 | +2 |
| 9 | 480–540 | giữ tải | 191 | 198 | +7 |
| 10 | 540–600 | giữ tải | 198 | 204 | +6 |
| 11 | 600–660 | giữ tải | 204 | 209 | +5 |
| 12 | 660–720 | giữ tải | 209 | 213 | +5 |
| 13 | 720–780 | giữ tải | 213 | 218 | +4 |
| 14 | 780–840 | giữ tải | 218 | 222 | +5 |
| 15 | 840–900 | giữ tải | 222 | 227 | +4 |
| 16 | 900–960 | giữ tải | 228 | 233 | +5 |
| 17 | 960–1020 | giữ tải | 233 | 236 | +3 |
| 18 | 1020–1080 | sau khi hết tải | 236 | 92 | -144 |

Hồi quy tuyến tính của RSS theo thời gian, trên các mẫu từng giây:

| Đoạn | Độ dốc | R² | RSS đầu → cuối |
|---|---|---|---|
| Cả 15 phút giữ tải (giây 120–1020) | **+5,55 MB/phút** | 0,992 | 151 → 236 MB |
| 5 phút đầu (120–420) | +6,49 MB/phút | 0,965 | 151 → 189 MB |
| 5 phút giữa (420–720) | +5,63 MB/phút | 0,984 | 189 → 213 MB |
| 5 phút cuối (720–1020) | +4,56 MB/phút | 0,979 | 213 → 236 MB |

**Trả lời câu hỏi: RSS tăng gần như tuyến tính; nó không ổn định lại trong 15 phút.**

- **Đường thẳng khớp rất sát:** R² = 0,992 cho cả 15 phút. Phút nào trong 15 phút giữ tải RSS cũng tăng, từ 2 tới 10 MB.
- **Không có lần nào RSS giảm quá 3 MB trong một giây** khi đang giữ tải: không thấy đợt thu hồi bộ nhớ lớn nào.
- **Độ dốc giảm dần nhưng chưa về 0:** 6,49 → 5,63 → 4,56 MB mỗi phút qua ba đoạn 5 phút, tức giảm khoảng 30% từ đoạn đầu tới đoạn cuối. Đây có thể là dấu hiệu đường tăng đang chậm lại, nhưng 15 phút chưa đủ để biết nó có đi ngang hay không.
- **Sau khi hết tải, RSS giảm từ 236 xuống 92 MB trong khoảng 25 giây**, thấp hơn mức 107 MB lúc backend vừa bật. Bộ nhớ tăng thêm vì vậy được thu hồi khi hết tải.

Cách đọc:

- **Số liệu này không cho thấy rò rỉ bộ nhớ.** Nếu bộ nhớ bị giữ lại vĩnh viễn thì RSS đã không về dưới mức ban đầu. Trong lượt này backend đã tạo 130 252 đơn hàng và giữ chừng đó dòng giỏ hàng trong RAM (giỏ hàng không bao giờ bị xóa, [khảo sát mục 4.3](01_khao_sat_endpoint.md)), mà RSS sau cùng vẫn là 92 MB; phần giỏ hàng tích lũy vì vậy nhỏ so với 85 MB tăng thêm lúc giữ tải.
- **Nhưng nó cũng không cho thấy bộ nhớ ổn định dưới tải.** Chừng nào tải còn giữ, RSS còn tăng. Lượt này không cho biết nó sẽ dừng ở đâu.
- **Trần bộ nhớ quan sát được là 236 MB**, đạt ở giây cuối cùng của giai đoạn giữ tải. Đó là giá trị lớn nhất đã thấy, không phải một trần mà hệ thống tự dừng lại.
- **Không ngoại suy:** kéo dài đường thẳng 5,55 MB/phút ra nhiều giờ là không có cơ sở, vì độ dốc đang giảm và vì bộ nhớ này thu hồi được.

So với các lượt cắm sạc (chỉ để thấy cùng một hiện tượng, không so độ dốc):

| Lượt | Thời gian dưới tải | RSS đầu → cuối | Sau khi hết tải |
|---|---|---|---|
| Load, giữ 1000 VU | 5 phút | 112 → 153 MB | 152 MB sau 60 giây (chưa giảm) |
| Stress, 1000 → 3000 VU | 12 phút | 109 → 257 MB | 100 MB sau 22 giây |
| Spike, đỉnh 1800 VU | 1 phút ở đỉnh | 112 → 160 MB | 94 MB sau 120 giây ở nền |
| Soak (pin), giữ 1500 VU | 15 phút | 151 → 236 MB | 92 MB sau 25 giây |

Ở cả bốn lượt, RSS tăng khi có tải. Ở ba lượt nó giảm mạnh sau khi hết tải; riêng lượt Load chưa thấy giảm trong 60 giây quan sát được.

## 4. Thời gian đáp ứng (không dùng được để kết luận; ghi lại cho đầy đủ)

```
python3 scripts/analyze_run.py results/23120031_Soak_20261201_pin --series 60 \
  --window "Giữ tải (cả 15 phút):120:1020" \
  --window "3 phút đầu của giữ tải:120:300" --window "3 phút cuối của giữ tải:840:1020"
```

**Mọi con số ở mục này là của máy khi dùng pin (mục 0.3).** Thời gian tính bằng ms.

Cả 15 phút giữ tải:

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 121606 | 135.1 | 870.1 | 554 | 2253 | 2693 | 3822 | 5538 | 0 | 0.00 | 200: 121606 |
| 02 GET /api/products?search= | 121834 | 135.4 | 33.2 | 11 | 88 | 146 | 344 | 844 | 0 | 0.00 | 200: 121834 |
| 03 GET /api/products/{id} | 122024 | 135.6 | 40.3 | 11 | 110 | 175 | 427 | 958 | 0 | 0.00 | 200: 122024 |
| 04 POST /api/cart | 122018 | 135.6 | 25.2 | 9 | 71 | 106 | 192 | 374 | 0 | 0.00 | 200: 122018 |
| 05 POST /api/checkout | 121605 | 135.1 | 117.2 | 50 | 339 | 448 | 651 | 857 | 0 | 0.00 | 200: 121605 |
| 01x POST /api/login (sai mật khẩu) | 711 | 0.8 | 548.5 | 40 | 1888 | 2466 | 3465 | 4113 | 0 | 0.00 | 401: 96, 403: 615 |

3 phút đầu của giai đoạn giữ tải (giây 120–300):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 24846 | 138.0 | 728.2 | 298 | 2355 | 3195 | 4110 | 4922 | 0 | 0.00 | 200: 24846 |
| 02 GET /api/products?search= | 24754 | 137.5 | 32.1 | 20 | 75 | 114 | 180 | 392 | 0 | 0.00 | 200: 24754 |
| 03 GET /api/products/{id} | 24885 | 138.2 | 34.9 | 21 | 85 | 129 | 198 | 381 | 0 | 0.00 | 200: 24885 |
| 04 POST /api/cart | 25026 | 139.0 | 15.5 | 10 | 36 | 53 | 88 | 163 | 0 | 0.00 | 200: 25026 |
| 05 POST /api/checkout | 25062 | 139.2 | 47.5 | 31 | 112 | 151 | 260 | 412 | 0 | 0.00 | 200: 25062 |
| 01x POST /api/login (sai mật khẩu) | 144 | 0.8 | 515.0 | 91 | 1307 | 2782 | 3808 | 4113 | 0 | 0.00 | 401: 20, 403: 124 |

3 phút cuối của giai đoạn giữ tải (giây 840–1020):

| Sampler | Mẫu | Request/giây | TB | Trung vị | p90 | p95 | p99 | Max | Lỗi | Lỗi (%) | Mã trả về |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 01 POST /api/login | 23930 | 132.9 | 896.0 | 713 | 2050 | 2485 | 3458 | 4805 | 0 | 0.00 | 200: 23930 |
| 02 GET /api/products?search= | 24620 | 136.8 | 28.9 | 9 | 68 | 124 | 343 | 787 | 0 | 0.00 | 200: 24620 |
| 03 GET /api/products/{id} | 24542 | 136.3 | 35.6 | 8 | 95 | 179 | 408 | 798 | 0 | 0.00 | 200: 24542 |
| 04 POST /api/cart | 24309 | 135.1 | 25.4 | 8 | 76 | 110 | 189 | 308 | 0 | 0.00 | 200: 24309 |
| 05 POST /api/checkout | 23725 | 131.8 | 131.1 | 62 | 352 | 459 | 638 | 844 | 0 | 0.00 | 200: 23725 |
| 01x POST /api/login (sai mật khẩu) | 143 | 0.8 | 566.4 | 30 | 2026 | 2304 | 3154 | 3465 | 0 | 0.00 | 401: 17, 403: 126 |

| Sampler | p95 đầu → cuối | p99 đầu → cuối | Trung vị đầu → cuối |
|---|---|---|---|
| 01 login | 3195 → 2485 | 4110 → 3458 | 298 → 713 |
| 02 search | 114 → 124 | 180 → 343 | 20 → 9 |
| 03 detail | 129 → 179 | 198 → 408 | 21 → 8 |
| 04 cart | 53 → 110 | 88 → 189 | 10 → 8 |
| 05 checkout | 151 → 459 | 260 → 638 | 31 → 62 |

- **Không có lỗi nào trong cả lượt** (0 trên 654 684 mẫu). Nhánh đăng nhập sai nhận 136 lần 401 và 689 lần 403, tất cả `success=true`.
- **Login có p95 trên 1 giây ở mọi phút của giai đoạn giữ tải** (từ 1037 tới 3873 ms). Hệ thống quá tải từ đầu, không phải xấu dần theo thời gian.
- **Checkout chậm đi rõ trong khoảng 5 phút đầu** (p95 theo từng phút: 140, 78, 215, 453, 499 ms) rồi dao động trong khoảng 227–586 ms cho tới hết. p95 của login thì không tăng (3873 ms ở phút giữ tải đầu tiên, 2708 ms ở phút cuối).
- **Vì hệ thống quá tải suốt lượt, các thay đổi này không trả lời được câu hỏi "thời gian đáp ứng có xấu dần khi giữ tải lâu không"** đối với một hệ thống đang chạy trong vùng ổn định. Câu hỏi đó chờ lượt cắm sạc.

Chuỗi theo từng phút (đầy đủ trong `results/23120031_Soak_20261201_pin.so_lieu.md`):

| Giây | allThreads max | Request/giây | Vòng/giây | Login: trung vị / p95 | Login sau kết nối: trung vị / p95 | Login có Connect ≥ 900 ms (%) | Search: trung vị / p95 / p99 | Cart: trung vị / p95 / p99 | Checkout: trung vị / p95 | Lỗi | CPU luồng chính node TB / max | Lời gọi ghi node (/giây) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0–60 | 748 | 180 | 40.8 | 4 / 13 | 3 / 13 | 0.0 | 3 / 10 / 16 | 2 / 4 / 7 | 7 / 16 | 0 | 28 / 51 | 931 |
| 60–120 | 1502 | 549 | 115.2 | 16 / 160 | 15 / 159 | 0.0 | 11 / 51 / 99 | 4 / 21 / 39 | 14 / 54 | 0 | 62 / 73 | 2403 |
| 120–180 | 1502 | 676 | 137.0 | 464 / 3873 | 463 / 3861 | 0.9 | 27 / 138 / 180 | 12 / 63 / 95 | 34 / 140 | 0 | 64 / 78 | 2819 |
| 180–240 | 1502 | 725 | 141.8 | 89 / 1037 | 89 / 1036 | 0.0 | 17 / 63 / 95 | 8 / 30 / 44 | 25 / 78 | 0 | 68 / 76 | 3027 |
| 240–300 | 1502 | 675 | 135.3 | 712 / 3429 | 712 / 3429 | 0.2 | 17 / 129 / 228 | 10 / 61 / 100 | 39 / 215 | 0 | 63 / 79 | 2904 |
| 300–360 | 1502 | 675 | 139.1 | 485 / 2612 | 485 / 2536 | 2.3 | 15 / 124 / 360 | 10 / 82 / 196 | 43 / 453 | 0 | 63 / 80 | 2887 |
| 360–420 | 1502 | 664 | 133.7 | 640 / 2995 | 639 / 2767 | 3.2 | 9 / 127 / 411 | 11 / 144 / 205 | 75 / 499 | 0 | 61 / 79 | 2857 |
| 420–480 | 1502 | 706 | 134.9 | 212 / 1734 | 211 / 1734 | 0.0 | 11 / 122 / 234 | 8 / 92 / 134 | 38 / 227 | 0 | 64 / 79 | 2964 |
| 480–540 | 1502 | 668 | 134.5 | 872 / 2718 | 872 / 2490 | 2.5 | 7 / 154 / 313 | 12 / 125 / 203 | 103 / 478 | 0 | 60 / 80 | 2977 |
| 540–600 | 1502 | 675 | 141.0 | 635 / 2158 | 634 / 2042 | 2.3 | 9 / 165 / 364 | 7 / 72 / 150 | 43 / 386 | 0 | 63 / 80 | 2946 |
| 600–660 | 1502 | 661 | 130.7 | 660 / 3122 | 610 / 2937 | 3.7 | 9 / 203 / 430 | 9 / 127 / 212 | 114 / 550 | 0 | 59 / 77 | 2864 |
| 660–720 | 1502 | 668 | 130.1 | 849 / 2647 | 802 / 2501 | 3.9 | 8 / 169 / 362 | 12 / 121 / 257 | 89 / 571 | 0 | 60 / 80 | 2834 |
| 720–780 | 1502 | 678 | 132.8 | 643 / 2596 | 643 / 2424 | 1.6 | 8 / 190 / 422 | 13 / 145 / 233 | 100 / 545 | 0 | 60 / 77 | 2965 |
| 780–840 | 1502 | 661 | 137.0 | 954 / 2712 | 917 / 2572 | 3.7 | 8 / 149 / 400 | 9 / 140 / 233 | 76 / 586 | 0 | 60 / 80 | 2950 |
| 840–900 | 1502 | 662 | 136.8 | 952 / 2570 | 952 / 2387 | 2.1 | 8 / 111 / 342 | 7 / 111 / 225 | 88 / 541 | 0 | 62 / 80 | 2875 |
| 900–960 | 1502 | 691 | 131.5 | 365 / 1923 | 365 / 1923 | 0.0 | 10 / 122 / 327 | 7 / 98 / 148 | 46 / 367 | 0 | 64 / 79 | 2899 |
| 960–1020 | 1502 | 666 | 130.5 | 931 / 2708 | 931 / 2552 | 3.3 | 8 / 137 / 377 | 10 / 124 / 196 | 65 / 499 | 0 | 62 / 81 | 2887 |
| 1020–1080 | 1073 | 18 | 3.1 | 1163 / 1881 | 1162 / 1881 | 0.0 | 328 / 461 / 492 | 113 / 183 / 202 | 345 / 469 | 0 | 5 / 52 | 397 |

HTML report của lượt này tính percentile trên 20 000 mẫu cuối của mỗi sampler ([báo cáo Stress, mục 3.5](09_ket_qua_stress.md)), tức chỉ khoảng 2,5 phút cuối.

## 5. Đơn hàng trong DB

| | Số lượng |
|---|---|
| Mẫu checkout thành công trong `.jtl` (cả lượt) | 130 252 |
| Đơn hàng trong DB sau khi chạy (`orders_in_db_after`) | 130 252 |
| Đếm lại trực tiếp trong file SQLite sau khi chạy | 130 252 |
| Chênh lệch | 0 |

## 6. Tài nguyên

| Cửa sổ | CPU `node` TB / max (% một lõi) | CPU luồng chính `node` TB / max | CPU `java` TB / max | CPU máy bận TB / max (% của 8 lõi) | iowait TB / max | Lời gọi ghi `node` TB (/giây) | RAM khả dụng min (MB) | Xung nhịp TB (MHz) | Nhiệt độ max (°C) | CPU tiến trình khác TB / max (% một lõi) |
|---|---|---|---|---|---|---|---|---|---|---|
| Giữ tải (cả 15 phút) | 83,6 / 125 | 62,1 / 81 | 36,8 / 86 | 27,1 / 45,9 | 4,0 / 9,7 | 2910 | 9443 | 1434 | 67 | 96 / 240 |
| 3 phút đầu | 87,5 / 108 | 64,8 / 79 | 38,7 / 86 | 28,3 / 45,9 | 4,1 / 7,5 | 2917 | 9599 | 1432 | 67 | 100 / 240 |
| 3 phút cuối | 84,0 / 120 | 62,4 / 81 | 36,8 / 85 | 27,1 / 39,7 | 3,8 / 8,1 | 2887 | 9443 | 1416 | 65 | 96 / 121 |

- CPU của luồng chính, lượng ghi và xung nhịp gần như không đổi giữa đầu và cuối lượt: điều kiện máy ổn định trong suốt 15 phút.
- Phần mềm quay màn hình và các tiến trình khác chiếm trung bình khoảng 0,96 lõi suốt lượt.

## 7. Tình trạng lockout sau lượt chạy và cách reset

Trạng thái đọc từ file `database.sqlite` do lượt chạy để lại, ở chế độ chỉ đọc, lúc 21:27:43 (backend đã tắt):

```
orders|130252
lock accounts with locked_until|20
lock accounts by login_attempts|12|4
lock accounts by login_attempts|14|16
locked_until min/max|2026-12-01T14:15:39.105Z|2026-12-01T14:18:58.550Z
main accounts touched|0
```

| | Kết quả |
|---|---|
| Tài khoản nhánh đăng nhập sai có `locked_until` | 20 / 20 |
| `login_attempts` | 12 ở 4 tài khoản, 14 ở 16 tài khoản |
| Thời điểm hết khóa | 21:15:39 tới 21:18:58 giờ Việt Nam |
| Tài khoản luồng chính có bộ đếm khác 0 hoặc bị khóa | 0 / 3500 |

- **Bộ đếm khớp với `.jtl`:** mỗi lần sai cộng 2, nên 12 và 14 là 6 và 7 lần sai được tính; 4 × 6 + 16 × 7 = 136, đúng bằng 136 lần 401. Trong 17 phút mỗi tài khoản trải qua bốn hoặc năm đợt hết khóa 180 giây.
- **Không tài khoản luồng chính nào bị khóa** sau hơn 130 000 lần đăng nhập.
- Lúc đọc, thời hạn khóa đã qua khoảng 9 phút, nhưng bộ đếm vẫn giữ nguyên.

Reset bằng cách khởi động lại backend rồi seed lại, như ở [báo cáo Stress, mục 6.2](09_ket_qua_stress.md). Sau reset, qua API:

```
users: 3522 | tài khoản nhánh đăng nhập sai: 20 | đang khóa: 0 | login_attempts khác 0: 0
orders: 0
hw05_lock01 đăng nhập đúng mật khẩu: HTTP 200
```

Toàn bộ lệnh và output ở [`evidence/soak_pin/reset_lockout.log`](../evidence/soak_pin/reset_lockout.log). Sau khi kiểm chứng, backend đã được tắt lại.

## 8. Ảnh cắt từ video

Sinh viên quay video toàn bộ lượt chạy (1280×720, 1134,4 giây, bắt đầu quay lúc 20:58:31,8). Bảy khung hình được cắt bằng `ffmpeg` lúc 21:20, và **từng ảnh đã được mở xem trước khi đặt tên**. **Sau đó file video đã bị xóa nhầm;** bảy ảnh này là phần còn lại của nó, và không cắt thêm được ảnh nào khác.

Mốc 0 của test (20:59:00,415) ứng với giây 28,7 của video. Giây của test trong bảng được kiểm lại bằng dòng `Uptime` của `htop` trong từng khung hình; hai cách lệch nhau không quá 2 giây.

| Ảnh | Giây của video | Giây của test | `Uptime` trong ảnh | Nội dung thấy được trong ảnh |
|---|---|---|---|---|
| [`01_giay060_dang_ramp_743VU.png`](../evidence/soak_pin/01_giay060_dang_ramp_743VU.png) | 88,7 | 60 | 00:24:44 | Lệnh chạy; `Active: 743 Started: 743`; `node server.js` (PID 14437) 64,7% CPU, RES 116M |
| [`02_giay150_dau_giu_tai_1500VU.png`](../evidence/soak_pin/02_giay150_dau_giu_tai_1500VU.png) | 178,7 | 150 | 00:26:14 | `Active: 1502 Started: 1502`, `Avg: 300`, `Max: 4185`, `Err: 0`; `node` 80,2% CPU, RES 158M |
| [`03_giay331_phut_5_node_97pct.png`](../evidence/soak_pin/03_giay331_phut_5_node_97pct.png) | 358,7 | 331 | 00:29:15 | Các dòng `summary +` quanh 636–727 request/giây, `Err: 0`; `node` **97,7% CPU**, RES 174M |
| [`04_giay600_phut_10.png`](../evidence/soak_pin/04_giay600_phut_10.png) | 628,7 | 600 | 00:33:44 | `summary = 371658 in 00:09:59 = 620.2/s Avg: 175 ... Max: 5538 Err: 0`; `node` 97,7% CPU, RES 203M |
| [`05_giay870_phut_14.png`](../evidence/soak_pin/05_giay870_phut_14.png) | 898,7 | 870 | 00:38:14 | `summary = 551903 in 00:14:29 = 634.9/s`, `Err: 0`; `node` 94,7% CPU, RES 224M |
| [`06_giay1001_gan_ket_thuc.png`](../evidence/soak_pin/06_giay1001_gan_ket_thuc.png) | 1028,7 | 1001 | 00:40:25 | `summary = 632129 in 00:16:29 = 639.0/s Avg: 204`, `Err: 0`; `node` 62,4% CPU, RES 233M |
| [`07_sau_khi_xong_meta_json.png`](../evidence/soak_pin/07_sau_khi_xong_meta_json.png) | 1115 | sau khi xong | 00:41:51 | Dòng tổng `summary = 654684 in 00:17:02 = 640.5/s Avg: 204 ... Err: 0 (0.00%)`, nội dung `meta.json` (có `"ac_online": "0"` và `"epp": "balance_power"`), dòng `xong`; `htop` không còn tiến trình `server.js` |

- **Mọi khung hình đều có terminal chạy JMeter và `htop` lọc theo `server.js` trong cùng khung.**
- **Cột RES trong sáu ảnh đầu đi 116M → 158M → 174M → 203M → 224M → 233M**, khớp với bảng RSS theo phút ở mục 3.
- **CPU của tiến trình `node` trong ảnh là 80–98%.** Con số của `htop` gồm cả các luồng phụ; `monitor.csv` ghi cả tiến trình trung bình 83,6% và riêng luồng chính 62,1%.
- **Ảnh 07 là bằng chứng trực tiếp rằng lượt này chạy bằng pin:** nội dung `meta.json` hiện trên terminal.

## 9. Giới hạn

| Nội dung | Tình trạng |
|---|---|
| **Máy dùng pin** | Chỉ kết luận về dạng đường tăng RSS còn dùng được (mục 0.2); thời gian đáp ứng, throughput và ngưỡng gãy không dùng được (mục 0.3) |
| Ngưỡng endurance của đề bài | Chưa có; chờ lượt chạy lại khi cắm sạc |
| Độ dốc của RSS | Là của lượt này (135 vòng/giây, dùng pin); cần đo lại |
| RSS có đi ngang nếu chạy lâu hơn 15 phút | Chưa biết |
| RSS là số đo của hệ điều hành | Không tách được bộ nhớ đang dùng thật với bộ nhớ đã cấp nhưng chưa trả lại; không có số liệu về heap của Node |
| Video đã bị xóa | Chỉ còn bảy khung hình ở mục 8 |
| Có phần mềm quay màn hình | Chiếm trung bình khoảng 0,96 lõi |
| Chỉ một lượt chạy | Không có lượt lặp lại |
