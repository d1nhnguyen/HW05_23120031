# Plan Spike

- **File:** [`test-plans/23120031_Spike_20261201.jmx`](../test-plans/23120031_Spike_20261201.jmx)
- **Trạng thái:** đã viết và chạy thử thu nhỏ. **Lượt chính thức chưa chạy.**
- **Đổi tên ngày 01/12/2026:** plan được đổi từ `23120031_Spike_20261130` sang `23120031_Spike_20261201` trước lượt chạy chính thức, để ngày trong tên trùng ngày chạy. Lượt chạy thử thu nhỏ trong báo cáo này chạy ngày 30/11 khi plan còn mang tên cũ, nên các file bằng chứng của nó (`.meta.json`, `.run.log`, `.jmeter.log` trong `evidence/hinh_dang_tai/`) vẫn ghi tên cũ. Nội dung plan không đổi; khác biệt duy nhất là thuộc tính `testname`.
- **Căn cứ:** tham số ở [mục 7 của báo cáo dò điểm gãy](04_do_diem_gay.md), đã được duyệt.

## 1. Thiết kế

Một nhóm nền chạy suốt và một nhóm đột biến bật lên rồi tắt hẳn.

| Giai đoạn | Thời gian (giây) | Người dùng ảo | Mục đích |
|---|---|---|---|
| Nền, trước đột biến | 0–60 | 200 (ramp-up trong 20 giây đầu) | Mốc so sánh khi hệ thống bình thường |
| Tăng đột biến | 60–70 | 200 → 1800 | Thêm 1600 VU trong 10 giây (160 thread mỗi giây) |
| Giữ đỉnh | 70–130 | 1800 | 60 giây ở đỉnh |
| Rơi về nền | 130 | 1800 → 200 | Nhóm đột biến dừng cùng lúc |
| Hồi phục | 130–250 | 200 | Quan sát 120 giây sau đột biến |

- **Đỉnh 1800 VU là mức cao nhất chạy sạch khi dò** với ramp-up 60 giây (0 lỗi, p95 lớn nhất 21 ms). Nếu ở kịch bản này hệ thống gãy, khác biệt duy nhất so với lượt dò đó là tốc độ tăng tải: 10 giây thay vì 60 giây.
- **Tốc độ tăng là điểm thử chính.** Trong 10 giây đột biến có 160 người dùng mới mỗi giây cùng đăng nhập, tức 160 kết nối mới mỗi giây cộng với nền. Khi dò, backend bắt đầu chậm ở khâu kết nối mới khi tải đạt khoảng 240–250 kết nối mỗi giây ([báo cáo dò, mục 6.3](04_do_diem_gay.md)).
- **Tải rơi đột ngột, không giảm dần.** Thread Group gốc của JMeter dừng mọi thread khi hết thời lượng. Với kịch bản spike điều này phù hợp.
- **Giai đoạn hồi phục cho biết hệ thống có tự trở lại bình thường không.** Khi dò, hệ thống đã sụp không tự hồi phục khi tải còn nguyên; ở đây tải rút về 200 VU nên câu hỏi là nó hồi phục trong bao lâu.

| | Giá trị |
|---|---|
| Nhánh đăng nhập sai | 2 thread suốt lượt chạy |
| Think-time | 1–3 giây, trong fragment |
| Listener | **Response Time Graph**: thấy được đột biến và quá trình hồi phục theo thời gian |
| Số tài khoản, heap JMeter | N = 3500, 2 GB |

Cây test plan:

```
23120031_Spike_20261201
├─ Thread Group "Nền"        200 thread, delay  0 s, ramp-up 20 s, duration 250 s → Include fragment_workflow.jmx
├─ Thread Group "Đột biến"  1600 thread, delay 60 s, ramp-up 10 s, duration  70 s → Include fragment_workflow.jmx
├─ Thread Group "Đăng nhập sai"   2 thread, duration 250 s                        → Include fragment_lockout.jmx
└─ Response Time Graph
```

Số người dùng đổi được bằng `-JbaseVu` và `-JburstVu`. Thời lượng 70 giây của nhóm đột biến gồm 10 giây ramp-up và 60 giây giữ; thời lượng tính từ lúc nhóm bắt đầu (giây 60), nên nhóm dừng ở giây 130.

Lệnh cho lượt chính thức (chưa chạy):

```
REPORT_DIR=reports/23120031_Spike_20261201 MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Spike_20261201 results/23120031_Spike_20261201
```

## 2. Chạy thử thu nhỏ

Số người dùng ảo chia cho 20 (nền 10, đột biến 80); thời gian giữ nguyên. Cách đọc hình dạng tải từ `.jtl` mô tả ở [báo cáo plan Load, mục 3.1](05_plan_load.md).

```
scripts/run_scenario.sh 23120031_Spike_20261201 evidence/hinh_dang_tai/Spike_thu_nho -JbaseVu=10 -JburstVu=80
python3 scripts/load_shape.py evidence/hinh_dang_tai/Spike_thu_nho.jtl \
  --jmeter-log evidence/hinh_dang_tai/Spike_thu_nho.jmeter.log \
  --group "Nền:0:20:250:10" --group "Đột biến:60:10:70:80" --group "Đăng nhập sai:0:1:250:2"
```

Kết quả: 4033 mẫu, 0 lỗi, chạy 252 giây. Số đơn hàng trong DB sau khi chạy (725) bằng số mẫu checkout thành công trong `.jtl` (725).

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Nền                     10                   0.3                   18.2                248.2
  Đột biến                80                  60.3                   70.2                127.6
  Đăng nhập sai            2                   0.5                    1.0                249.0

Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |            Nền |       Đột biến |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |          5 / 5 |          0 / 0 |          2 / 2 |              7 |             7 |          7 |      2.0 |
      10-20 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      4.4 |
      20-30 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      6.3 |
      30-40 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      5.8 |
      40-50 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      5.9 |
      50-60 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      6.0 |
      60-70 |        10 / 10 |        78 / 80 |          2 / 2 |             92 |            90 |         90 |     20.9 |
      70-80 |        10 / 10 |        80 / 80 |          2 / 2 |             92 |            92 |         92 |     46.5 |
      80-90 |        10 / 10 |        80 / 80 |          2 / 2 |             92 |            92 |         92 |     46.4 |
     90-100 |        10 / 10 |        80 / 80 |          2 / 2 |             92 |            92 |         92 |     46.6 |
    100-110 |        10 / 10 |        80 / 80 |          2 / 2 |             92 |            92 |         92 |     46.8 |
    110-120 |        10 / 10 |        80 / 80 |          2 / 2 |             92 |            92 |         92 |     46.3 |
    120-130 |        10 / 10 |        80 / 80 |          2 / 2 |             92 |            92 |         92 |     46.2 |
    130-140 |        10 / 10 |         17 / 0 |          2 / 2 |             12 |            29 |         29 |      7.5 |
    140-150 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      6.1 |
    150-160 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      6.2 |
    160-170 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      5.8 |
    170-180 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      5.8 |
    180-190 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      5.8 |
    190-200 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      6.2 |
    200-210 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      6.1 |
    210-220 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      5.8 |
    220-230 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      6.0 |
    230-240 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      6.1 |
    240-250 |        10 / 10 |          0 / 0 |          2 / 2 |             12 |            12 |         12 |      5.8 |
    250-260 |          0 / 0 |          0 / 0 |          0 / 0 |              0 |             0 |          0 |      0.0 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

| Sự kiện | Lịch (giây) | Đo được |
|---|---|---|
| Nền lên đủ 10 thread | 18 | Thread cuối khởi động ở giây 18,2 |
| Đột biến bắt đầu | 60 | Thread đầu khởi động ở giây 60,3 |
| Đột biến lên đủ 80 thread | 69,9 | Thread cuối khởi động ở giây 70,2 |
| Đỉnh | 70–130 | 92 thread (10 + 80 + 2) ở cả sáu khoảng 10 giây |
| Đột biến dừng | 130 | Mẫu cuối của nhóm bắt đầu ở giây 130,4; thread đầu tiên kết thúc ở giây 127,6 |
| Sau đột biến | 130–250 | 12 thread (10 + 2) ở mọi khoảng từ giây 140 |
| Kết thúc | 250 | Mẫu cuối kết thúc ở giây 249,8 |

- **Đột biến đúng thời điểm và đúng tốc độ:** 80 thread khởi động trong 9,9 giây, bắt đầu trễ 0,3 giây so với lịch.
- **Rơi về nền trong vòng 3 giây quanh giây 130.** Thread đầu tiên của nhóm kết thúc ở giây 127,6, sớm hơn lịch 2,4 giây: một thread không bắt đầu quãng nghỉ mới nếu quãng nghỉ đó vượt quá giờ dừng. Mẫu cuối cùng bắt đầu ở giây 130,4. Ở khoảng 130–140 còn thấy 17 thread của nhóm đột biến, là các thread đang hoàn tất mẫu cuối trong 0,4 giây đầu của khoảng đó.
- **Throughput theo đúng hình dạng:** khoảng 6 mẫu/giây ở nền, khoảng 46 mẫu/giây ở đỉnh, rồi về lại khoảng 6 mẫu/giây.

## 3. Lượt bổ sung: Spike vượt ngưỡng

**Lượt này đã được chạy một lần lúc 20:44 ngày 01/12/2026, nhưng khi đó máy dùng pin** (`ac_online: 0`, `epp: balance_power`). Kết quả của lần chạy đó được giữ nguyên, đổi tên thêm hậu tố `_pin`, và mô tả ở [báo cáo 12](12_ket_qua_spike_vuot_nguong.md); nó không so được với các lượt cắm sạc. **Lượt chạy khi cắm sạc, với đúng tên kết quả ghi dưới đây, đã được thực hiện lúc 21:39 cùng ngày; kết quả ở [báo cáo 14](14_ket_qua_spike_vuot_nguong_cam_sac.md).** Từ ngày 01/12, `scripts/run_scenario.sh` dừng ngay nếu máy không cắm sạc.

Phần dưới đây là thiết kế và các dự đoán, viết trước lần chạy đầu và giữ nguyên.

**Đây là một lượt bổ sung, không thay cho lượt Spike chính thức.** Kết quả chính thức của kịch bản Spike là lượt đỉnh 1800 VU ở [báo cáo kết quả Spike](10_ket_qua_spike.md); lượt này dùng nguyên plan đó với một tham số khác.

**Câu hỏi cần trả lời:** sau giây 130, khi tải rút về 200 VU, p95 của login và checkout có về lại mức trước đột biến trong 120 giây quan sát hay không?

Vì sao cần lượt này: ở lượt chính thức, đỉnh 1800 VU nằm trong vùng ổn định, nên hệ thống không quá tải khi đột biến kết thúc và gần như không có gì để hồi phục ([báo cáo kết quả Spike, mục 4](10_ket_qua_spike.md)). Mức 2600 VU là mức hệ thống đã gãy ở cả đợt dò lẫn lượt Stress, và cả hai lần đó đều cho thấy hệ thống đã sụp thì không tự hồi phục **khi tải còn nguyên**. Chưa có số liệu nào về việc nó hồi phục ra sao khi tải được rút đi.

| | Lượt chính thức | Lượt bổ sung |
|---|---|---|
| Plan | `23120031_Spike_20261201.jmx` | Cùng file, không sửa |
| Nền | 200 VU | 200 VU |
| Nhóm đột biến | 1600 VU (mặc định) | **2400 VU** (`-JburstVu=2400`) |
| Đỉnh | 1800 VU | **2600 VU** |
| Lịch | Đột biến giây 60–70, giữ tới giây 130, quan sát tới giây 250 | Như lượt chính thức |
| File kết quả | `results/23120031_Spike_20261201.*` | `results/23120031_Spike_20261201_vuot_nguong.*` |
| HTML report | `reports/23120031_Spike_20261201/` | `reports/23120031_Spike_20261201_vuot_nguong/` |

Lệnh:

```
REPORT_DIR=reports/23120031_Spike_20261201_vuot_nguong MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Spike_20261201 results/23120031_Spike_20261201_vuot_nguong -JburstVu=2400
```

Thời lượng: khoảng 4,5 phút (25 giây reset và seed, 250 giây tải, rồi sinh HTML report). Tham số `-JburstVu` được ghi lại trong trường `jmeter_args` của `meta.json`.

Điều biết trước khi chạy, ghi lại để so với kết quả:

- **Số thread lớn nhất là 2602**, nhỏ hơn số tài khoản (3500).
- **JMeter phải khởi động 240 thread mỗi giây**, cao hơn mức đã chạy thật (167 thread/giây ở lượt chính thức). Chưa biết nó có kịp không; sau khi chạy phải kiểm bằng `load_shape.py` và các dòng `Thread started` trong log.
- **Trong 10 giây đột biến sẽ có khoảng 260 kết nối mới mỗi giây** (240 của nhóm đột biến cộng 20 của nền), vượt mức 240–250 mà đợt dò ước lượng là trần nhận kết nối của backend. Dự đoán, chưa phải kết luận: login sẽ chậm ngay từ lúc đột biến ập vào, khác với lượt chính thức.
- **Đỉnh chỉ giữ 60 giây.** Ở đợt dò, 2600 VU sụp sau khoảng 45 giây giữ; ở Stress sau khoảng 75 giây. Có thể hệ thống sụp trong 60 giây này, cũng có thể không.
- **Nếu hệ thống không sụp trong lượt này** thì câu hỏi về hồi phục vẫn chưa được trả lời, và báo cáo sẽ ghi đúng như vậy.

Phân tích sau khi chạy dùng cùng các cửa sổ như lượt chính thức, để so được từng giai đoạn:

```
python3 scripts/load_shape.py results/23120031_Spike_20261201_vuot_nguong.jtl \
  --jmeter-log results/23120031_Spike_20261201_vuot_nguong.jmeter.log \
  --group "Nền:0:20:250:200" --group "Đột biến:60:10:70:2400" --group "Đăng nhập sai:0:1:250:2"

python3 scripts/analyze_run.py results/23120031_Spike_20261201_vuot_nguong --series 5 \
  --window "Trước đột biến:20:60" --window "Tăng đột biến:60:70" \
  --window "Trong đột biến:70:130" --window "Sau đột biến:130:250"
```

## 4. Chưa kiểm chứng

| Nội dung | Tình trạng |
|---|---|
| JMeter khởi động được 1600 thread trong 10 giây | **Chưa thử, và đây là rủi ro chính của plan này.** Lượt thu nhỏ chỉ khởi động 8 thread/giây; quy mô thật là 160 thread/giây. Tốc độ cao nhất đã chạy thật là 48 thread/giây (mức 2900 VU khi dò). Nếu JMeter không kịp, ramp-up thực tế sẽ dài hơn 10 giây. Sau lượt chính thức phải chạy lại `load_shape.py` trên `.jtl` thật để biết đột biến có đúng 10 giây không |
| Kết quả hiệu năng của kịch bản Spike | Chưa có; chờ lượt chính thức |
| Thời gian hồi phục | Chưa có; lượt thu nhỏ không gây quá tải nên không có gì để hồi phục |
| Mở plan và Response Time Graph trong giao diện JMeter | Chưa thử. Response Time Graph vẽ trong GUI; khi chạy dòng lệnh nó không tạo ra gì, nên hình của nó phải lấy bằng cách nạp `.jtl` vào listener trong GUI |
