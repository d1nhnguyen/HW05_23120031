# Lượt Soak bổ sung ở 2000 VU: câu hỏi, dự đoán và lệnh chạy

- **Trạng thái: đã chạy lúc 22:42 ngày 01/12/2026; kết quả và phần so với dự đoán ở [báo cáo 17](17_ket_qua_soak_2000VU.md).** File này được viết và commit trước khi chạy (commit `20de438`, 22:40 cùng ngày), để dự đoán không bị sửa theo kết quả. Từ dòng dưới trở đi nội dung được giữ nguyên như lúc đó.
- **Đây là lượt bổ sung, không thay cho lượt Soak 1500 VU.** Kết quả endurance đã có là lượt 1500 VU ở [báo cáo 15](15_ket_qua_soak.md).
- **Plan:** [`test-plans/23120031_Soak_20261201.jmx`](../test-plans/23120031_Soak_20261201.jmx), không sửa, chạy với `-Jvu=2000`. Thiết kế của plan ở [báo cáo plan Soak](11_plan_soak.md).

## 1. Vì sao cần lượt này

Báo cáo 15 ghi rõ giới hạn: 748,6 request/giây ở 1500 VU là mức **đã chứng minh** giữ được 15 phút, chưa phải mức cao nhất. Mức 2000 VU là mức thấp nhất của vùng mà đợt dò gọi là "không ổn định", và chưa lần nào được giữ quá 2 phút:

| Lần đo ở 2000–2200 VU (đều cắm sạc) | Thời gian giữ | Request/giây | p95 login | Kết quả |
|---|---|---|---|---|
| Dò, 2000 VU, lượt pha1b (bị nhiễu) | 120 giây | 941,0 | 2563 ms | Gãy theo p95 ≥ 1 giây |
| Dò, 2000 VU, lượt pha2 | 120 giây | 997,2 | 25 ms | Ổn; luồng chính `node` 39,3% |
| Dò, 2200 VU | 120 giây | 1030,2 | 2339 ms | Gãy |
| Stress, bậc 4 (2200 VU) | 90 giây | 1095,8 | 41 ms | Ổn; luồng chính `node` 44,1% |
| Soak, 1500 VU | 900 giây | 748,6 | 21 ms | Ổn; luồng chính `node` 36,9% |

## 2. Câu hỏi cần trả lời

1. **2000 VU có giữ được 15 phút không?**
2. **Nếu sụp thì ở phút thứ mấy, và có tự hồi phục khi tải còn nguyên không?**
3. **RSS của backend ở cuối lượt là bao nhiêu?**

Cách đo, chốt trước khi chạy:

| Khái niệm | Định nghĩa |
|---|---|
| Mốc thời gian | Giây 0 là dòng `Running the test!` của log JMeter. Giai đoạn giữ tải là giây 120–1020; "phút giữ tải thứ k" là giây 120 + 60(k−1) tới 120 + 60k |
| Một phút "gãy" | Theo tiêu chí "gãy" của [báo cáo dò, mục 1.3](04_do_diem_gay.md): trong phút đó, p95 của login hoặc checkout ≥ 1 giây, hoặc tỉ lệ lỗi của một bước ≥ 1% |
| "Giữ được 15 phút" | Không phút nào trong 15 phút giữ tải là phút gãy |
| "Sụp ở phút thứ mấy" | Phút giữ tải đầu tiên là phút gãy. Thời điểm chính xác hơn lấy từ chuỗi 10 giây |
| "Tự hồi phục" | Sau một phút gãy, có ít nhất 2 phút liền nhau không gãy trong khi vẫn giữ 2000 VU |
| RSS cuối lượt | Cột `node_rss_kb` của `monitor.csv` ở giây 1020, kèm giá trị lớn nhất và giá trị sau khi hết tải |

Ngoài ba câu hỏi, báo cáo kết quả sẽ ghi như các lượt trước: hình dạng tải, số liệu từng sampler, p95 của 3 phút đầu so với 3 phút cuối, số đơn hàng trong DB so với số checkout thành công, tài nguyên, trạng thái lockout. Ngưỡng "suy giảm" (p95 login ≥ 25 ms) gần như chắc chắn bị vượt ở mức tải này và sẽ được ghi riêng, không tính là gãy.

## 3. Dự đoán (của Claude, viết trước khi chạy)

Đây là dự đoán của công cụ AI hỗ trợ làm bài, dựa trên các số đo ở mục 1. Chúng có thể sai; mục đích là để so với kết quả.

| Câu hỏi | Dự đoán | Mức tin | Cơ sở |
|---|---|---|---|
| 1. Giữ được 15 phút? | **Không.** Có ít nhất một phút gãy vì p95 login ≥ 1 giây | Khoảng 60% | 2000 VU sạch ở 1 trong 2 lượt dò, mỗi lượt chỉ 120 giây; 15 phút dài gấp 7,5 lần nên có nhiều cơ hội gặp một đợt chậm hơn. Lượt này còn có phần mềm quay màn hình chiếm khoảng 0,5 lõi, điều lượt dò sạch không có |
| 2a. Nếu gãy thì khi nào? | Trong 5 phút giữ tải đầu | Thấp | Ở 2600 VU hệ thống gãy sau 45–75 giây giữ. Ở 2000 VU tải thấp hơn nên có thể muộn hơn; không có số liệu nào để ước lượng tốt hơn |
| 2b. Có tự hồi phục khi tải còn nguyên? | **Có, theo từng đợt:** các phút gãy xen với các phút không gãy, không sụp hẳn tới hết lượt | Thấp–trung bình | Ở 2600 VU hệ thống không hồi phục khi tải còn nguyên, nhưng ngay ở đó vẫn có những khoảng 5 giây gần bình thường ([báo cáo 14, mục 4](14_ket_qua_spike_vuot_nguong_cam_sac.md)). 2000 VU sát ngưỡng hơn nhiều |
| Lỗi | 0 lỗi, hoặc dưới 1% ở login | Trung bình | Ba lần đo cắm sạc ở 2600 VU đều không có lỗi; lỗi chỉ xuất hiện ở 3000 VU và khi chạy bằng pin |
| Throughput nếu không gãy | Khoảng 1000 request/giây (200 vòng mỗi giây) | Cao | 0,499 request/giây mỗi VU ở lượt dò sạch |
| 3. RSS cuối lượt | **250–290 MB** nếu không gãy; 230–270 MB nếu quá tải kéo dài. Sau khi hết tải về khoảng 90–100 MB | Trung bình | Ở hai lượt Soak 1500 VU, RSS tăng 0,64–0,68 kB mỗi vòng workflow. Với 200 vòng mỗi giây là khoảng 7,7–8,2 MB mỗi phút, tức +115 tới +125 MB trong 15 phút, cộng mức 135–165 MB ở cuối ramp-up. Nếu quá tải thì số vòng ít hơn |
| RSS có đi ngang? | Không; vẫn tăng tới giây cuối | Trung bình | Không lượt nào trước đây cho thấy RSS đi ngang dưới tải |

Điều sẽ cho thấy dự đoán sai:

- **Dự đoán 1 sai** nếu cả 15 phút đều không gãy. Khi đó mức endurance đã chứng minh tăng lên khoảng 1000 request/giây, và nhận định "2000 VU thuộc vùng không ổn định" của báo cáo dò cần được ghi chú lại.
- **Dự đoán 2b sai** nếu sau phút gãy đầu tiên hệ thống gãy liên tục tới hết lượt.
- **Dự đoán 3 sai** nếu RSS ở giây 1020 nằm ngoài khoảng đã nêu, hoặc nếu có đợt giảm RSS lớn khi tải còn nguyên.

Một lượt chạy không đủ để kết luận về một mức tải mà kết quả đã từng khác nhau giữa các lượt. Dù kết quả ra sao, báo cáo sẽ ghi đó là kết quả của một lượt.

## 4. Lệnh chạy

Tên kết quả mang **ngày chạy thật** và mức tải. Lệnh tự lấy ngày của máy lúc chạy:

```
cd ~/study/Homeworks/HW05/HW05_23120031
D=$(date +%Y%m%d)
REPORT_DIR=reports/23120031_Soak_2000VU_$D MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Soak_20261201 results/23120031_Soak_2000VU_$D -Jvu=2000
```

| | Lượt 1500 VU (đã chạy) | Lượt này |
|---|---|---|
| Plan | `23120031_Soak_20261201.jmx` | Cùng file, không sửa |
| Số người dùng ảo | 1500 (mặc định) | **2000** (`-Jvu=2000`) |
| Ramp-up / tổng thời lượng | 120 giây / 1020 giây | Như cũ (16,7 người dùng mới mỗi giây) |
| File kết quả | `results/23120031_Soak_20261201.*` | `results/23120031_Soak_2000VU_<YYYYMMDD>.*` |
| HTML report | `reports/23120031_Soak_20261201/` | `reports/23120031_Soak_2000VU_<YYYYMMDD>/` |

- **Không đè lên lượt 1500 VU:** tên khác, và `run_scenario.sh` dừng nếu file kết quả hoặc thư mục report đã tồn tại. Không dùng `FORCE=1`.
- **Thời lượng:** khoảng 18–19 phút (25 giây reset và seed, 1020 giây tải, rồi sinh HTML report).
- **Phải cắm sạc:** script dừng ngay nếu `ac_online` khác 1. Không dùng `ALLOW_BATTERY=1`.
- **Số thread lớn nhất là 2002,** nhỏ hơn số tài khoản (3500). Heap của JMeter 2 GB như các lượt trước; lượt Stress đã chạy 3002 thread với cùng heap.
- **Tham số `-Jvu=2000` được ghi lại** trong trường `jmeter_args` của `meta.json`.
- **Điều kiện nên giữ giống lượt 1500 VU** để so được: có phần mềm quay màn hình, không mở thêm ứng dụng nặng. Lượt 1500 VU bắt đầu khi CPU còn 93 °C sau lượt trước; nên để máy nghỉ vài phút trước khi chạy lượt này.
- **File `.jtl` sẽ vượt 100 MB:** ước lượng khoảng 960 000 mẫu, tức khoảng 135 MB. Theo quy tắc đã dùng ở lượt 1500 VU: ghi SHA-256 của bản thô, commit bản `.jtl.gz`, giữ bản thô trên đĩa và thêm đường dẫn vào `.gitignore`.

Phân tích sau khi chạy (thay `<D>` bằng ngày trong tên file):

```
python3 scripts/load_shape.py results/23120031_Soak_2000VU_<D>.jtl \
  --jmeter-log results/23120031_Soak_2000VU_<D>.jmeter.log \
  --group "Luồng chính:0:120:1020:2000" --group "Đăng nhập sai:0:1:1020:2"

python3 scripts/analyze_run.py results/23120031_Soak_2000VU_<D> --series 60 \
  --window "Giữ tải (cả 15 phút):120:1020" \
  --window "3 phút đầu của giữ tải:120:300" --window "3 phút cuối của giữ tải:840:1020"
```

Nếu có phút gãy, chạy thêm `analyze_run.py` với `--series 10` để xác định thời điểm.

## 5. Chưa kiểm chứng

| Nội dung | Tình trạng |
|---|---|
| Plan Soak chạy với `-Jvu=2000` | Chưa chạy thử ở mức này. Tham số `-Jvu` đã được dùng ở lượt thu nhỏ (`-Jvu=75`); plan không có gì khác phụ thuộc vào số người dùng |
| JMeter giữ được 2002 thread trong 17 phút | Chưa thử. Đã giữ 1502 thread trong 17 phút và 3002 thread trong 2 phút. Sau khi chạy phải kiểm bằng `load_shape.py`, quãng nghỉ thực tế giữa các mẫu và log GC |
| Mọi kết quả hiệu năng ở 2000 VU trong 15 phút | Chưa có |
