# Plan Stress

- **File:** [`test-plans/23120031_Stress_20261201.jmx`](../test-plans/23120031_Stress_20261201.jmx)
- **Trạng thái:** đã viết và chạy thử thu nhỏ. **Lượt chính thức chưa chạy.**
- **Đổi tên ngày 01/12/2026:** plan được đổi từ `23120031_Stress_20261130` sang `23120031_Stress_20261201` trước lượt chạy chính thức, để ngày trong tên trùng ngày chạy. Lượt chạy thử thu nhỏ trong báo cáo này chạy ngày 30/11 khi plan còn mang tên cũ, nên các file bằng chứng của nó (`.meta.json`, `.run.log`, `.jmeter.log` trong `evidence/hinh_dang_tai/`) vẫn ghi tên cũ. Nội dung plan không đổi; khác biệt duy nhất là thuộc tính `testname`.
- **Căn cứ:** tham số ở [mục 7 của báo cáo dò điểm gãy](04_do_diem_gay.md), đã được duyệt.

## 1. Thiết kế

Tải tăng theo sáu bậc, mỗi bậc dài 120 giây (ramp-up 30 giây, giữ 90 giây), tổng 720 giây.

| Bậc | Thread Group | Thread thêm vào | Startup delay | Thời lượng của nhóm | Tổng VU sau bậc | Vùng theo kết quả dò |
|---|---|---|---|---|---|---|
| 1 | Bậc 1 | 1000 (`-Jbase`) | 0 giây | 720 giây | 1000 | Ổn định |
| 2 | Bậc 2 | 400 (`-Jstep`) | 120 giây | 600 giây | 1400 | Ổn định |
| 3 | Bậc 3 | 400 | 240 giây | 480 giây | 1800 | Ổn định (mức cao nhất chạy sạch) |
| 4 | Bậc 4 | 400 | 360 giây | 360 giây | 2200 | Mép: gãy khi dò |
| 5 | Bậc 5 | 400 | 480 giây | 240 giây | 2600 | Gãy khi dò |
| 6 | Bậc 6 | 400 | 600 giây | 120 giây | 3000 | Vượt mức cao nhất đã dò (2900) |

- **Bậc thang dựng bằng thành phần gốc:** sáu Thread Group lệch Startup delay, không dùng plugin. Nhóm nào cũng chạy tới hết lượt, nên số người dùng chỉ tăng, không giảm.
- **Các nhóm không chép workflow:** cả sáu cùng nạp `fragment_workflow.jmx` bằng Include Controller.
- **Tài khoản không trùng giữa các nhóm:** CSV trong fragment ở chế độ "All threads", nên sáu nhóm rút từ một hàng chung. Số thread lớn nhất (3000) nhỏ hơn số tài khoản (3500).
- **Mỗi bậc trùng một mức đã dò** (trừ bậc 6), nên kết quả từng bậc so được với [bảng ở mục 2 của báo cáo dò](04_do_diem_gay.md).
- **Thời gian giữ mỗi bậc là 90 giây**, ngắn hơn 120 giây của đợt dò. Khi dò, mức 2600 VU sụp sau khoảng 45 giây giữ, nên 90 giây đủ để thấy; nhưng một bậc không sụp trong 90 giây chưa chắc là ổn định.
- **Khác với đợt dò ở một điểm quan trọng:** ở đây trạng thái tích lũy từ bậc trước sang bậc sau (đơn hàng, giỏ hàng, và cả hàng chờ nếu đã sụp), còn đợt dò reset trước mỗi mức. Hệ thống đã sụp ở bậc 4 sẽ bước vào bậc 5 trong tình trạng đã sụp.

| | Giá trị |
|---|---|
| Nhánh đăng nhập sai | 2 thread suốt lượt chạy |
| Think-time | 1–3 giây, trong fragment |
| Listener | **Summary Report**: nhẹ, cho throughput và tỉ lệ lỗi khi tải rất cao |
| Số tài khoản, heap JMeter | N = 3500, 2 GB |

Cây test plan:

```
23120031_Stress_20261201
├─ Thread Group "Bậc 1"   1000 thread, delay   0 s, ramp-up 30 s, duration 720 s → Include fragment_workflow.jmx
├─ Thread Group "Bậc 2"    400 thread, delay 120 s, ramp-up 30 s, duration 600 s → Include fragment_workflow.jmx
├─ Thread Group "Bậc 3"    400 thread, delay 240 s, ramp-up 30 s, duration 480 s → Include fragment_workflow.jmx
├─ Thread Group "Bậc 4"    400 thread, delay 360 s, ramp-up 30 s, duration 360 s → Include fragment_workflow.jmx
├─ Thread Group "Bậc 5"    400 thread, delay 480 s, ramp-up 30 s, duration 240 s → Include fragment_workflow.jmx
├─ Thread Group "Bậc 6"    400 thread, delay 600 s, ramp-up 30 s, duration 120 s → Include fragment_workflow.jmx
├─ Thread Group "Đăng nhập sai"   2 thread, duration 720 s                       → Include fragment_lockout.jmx
└─ Summary Report
```

Lệnh cho lượt chính thức (chưa chạy):

```
REPORT_DIR=reports/23120031_Stress_20261201 MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Stress_20261201 results/23120031_Stress_20261201
```

## 2. Chạy thử thu nhỏ

Số người dùng ảo chia cho 20 (bậc 1 là 50, mỗi bậc sau thêm 20); thời gian giữ nguyên. Cách đọc hình dạng tải từ `.jtl` mô tả ở [báo cáo plan Load, mục 3.1](05_plan_load.md).

```
scripts/run_scenario.sh 23120031_Stress_20261201 evidence/hinh_dang_tai/Stress_thu_nho -Jbase=50 -Jstep=20
python3 scripts/load_shape.py evidence/hinh_dang_tai/Stress_thu_nho.jtl \
  --jmeter-log evidence/hinh_dang_tai/Stress_thu_nho.jmeter.log \
  --group "Bậc 1:0:30:720:50" --group "Bậc 2:120:30:600:20" --group "Bậc 3:240:30:480:20" \
  --group "Bậc 4:360:30:360:20" --group "Bậc 5:480:30:240:20" --group "Bậc 6:600:30:120:20" \
  --group "Đăng nhập sai:0:1:720:2"
```

Kết quả: 35496 mẫu, 0 lỗi, chạy 723 giây. Số đơn hàng trong DB sau khi chạy (6890) bằng số mẫu checkout thành công trong `.jtl` (6890).

Thời điểm khởi động của từng nhóm, theo log của JMeter:

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Bậc 1                   50                   0.2                   29.6                717.5
  Bậc 2                   20                 120.3                  148.8                718.1
  Bậc 3                   20                 240.4                  268.9                718.3
  Bậc 4                   20                 360.4                  388.9                717.9
  Bậc 5                   20                 480.5                  509.0                718.0
  Bậc 6                   20                 600.5                  629.0                718.0
  Đăng nhập sai            2                   0.5                    1.0                719.7
```

Số thread hoạt động đọc từ `.jtl`, quanh các thời điểm chuyển bậc (bảng đầy đủ 73 dòng ở [`Stress_thu_nho.hinh_dang.txt`](../evidence/hinh_dang_tai/Stress_thu_nho.hinh_dang.txt)):

```
Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |          Bậc 1 |          Bậc 2 |          Bậc 3 |          Bậc 4 |          Bậc 5 |          Bậc 6 |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |        17 / 17 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             19 |            19 |         19 |      4.4 |
      10-20 |        33 / 34 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             36 |            35 |         35 |     11.9 |
      20-30 |        50 / 50 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             52 |            52 |         52 |     20.5 |
      30-40 |        50 / 50 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             52 |            52 |         52 |     26.4 |
    110-120 |        50 / 50 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             52 |            52 |         52 |     26.0 |
    120-130 |        50 / 50 |          7 / 7 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             59 |            59 |         59 |     27.5 |
    130-140 |        50 / 50 |        14 / 14 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             66 |            66 |         66 |     30.9 |
    140-150 |        50 / 50 |        20 / 20 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             72 |            72 |         72 |     33.9 |
    150-160 |        50 / 50 |        20 / 20 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             72 |            72 |         72 |     36.0 |
    230-240 |        50 / 50 |        20 / 20 |          0 / 0 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             72 |            72 |         72 |     36.1 |
    240-250 |        50 / 50 |        20 / 20 |          7 / 7 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             79 |            79 |         79 |     36.4 |
    250-260 |        50 / 50 |        20 / 20 |        13 / 14 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             86 |            85 |         86 |     41.5 |
    260-270 |        50 / 50 |        20 / 20 |        20 / 20 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             92 |            92 |         92 |     44.2 |
    270-280 |        50 / 50 |        20 / 20 |        20 / 20 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             92 |            92 |         92 |     45.3 |
    350-360 |        50 / 50 |        20 / 20 |        20 / 20 |          0 / 0 |          0 / 0 |          0 / 0 |          2 / 2 |             92 |            92 |         92 |     47.3 |
    360-370 |        50 / 50 |        20 / 20 |        20 / 20 |          7 / 7 |          0 / 0 |          0 / 0 |          2 / 2 |             99 |            99 |         99 |     46.6 |
    370-380 |        50 / 50 |        20 / 20 |        20 / 20 |        13 / 14 |          0 / 0 |          0 / 0 |          2 / 2 |            106 |           105 |        106 |     50.8 |
    380-390 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |          0 / 0 |          0 / 0 |          2 / 2 |            112 |           112 |        112 |     53.3 |
    390-400 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |          0 / 0 |          0 / 0 |          2 / 2 |            112 |           112 |        112 |     56.2 |
    470-480 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |          0 / 0 |          0 / 0 |          2 / 2 |            112 |           112 |        112 |     56.8 |
    480-490 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |          7 / 7 |          0 / 0 |          2 / 2 |            119 |           119 |        119 |     57.6 |
    490-500 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |        13 / 14 |          0 / 0 |          2 / 2 |            126 |           125 |        126 |     60.0 |
    500-510 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |          0 / 0 |          2 / 2 |            132 |           132 |        132 |     64.7 |
    510-520 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |          0 / 0 |          2 / 2 |            132 |           132 |        132 |     66.7 |
    590-600 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |          0 / 0 |          2 / 2 |            132 |           132 |        132 |     66.2 |
    600-610 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |          6 / 7 |          2 / 2 |            139 |           138 |        139 |     67.2 |
    610-620 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |        13 / 14 |          2 / 2 |            146 |           145 |        145 |     69.8 |
    620-630 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |          2 / 2 |            152 |           152 |        152 |     73.6 |
    630-640 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |          2 / 2 |            152 |           152 |        152 |     75.8 |
    710-720 |        50 / 50 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |        20 / 20 |          2 / 2 |            152 |           152 |        152 |     75.4 |
    720-730 |          8 / 0 |          3 / 0 |          5 / 0 |          6 / 0 |          5 / 0 |          4 / 0 |          0 / 0 |              0 |            31 |         31 |      3.1 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

| Bậc | Lịch bắt đầu (giây) | Thread đầu khởi động | Thread cuối khởi động | Tổng thread đo được khi bậc đã lên đủ | Tổng thiết kế |
|---|---|---|---|---|---|
| 1 | 0 | 0,2 | 29,6 | 52 | 50 + 2 |
| 2 | 120 | 120,3 | 148,8 | 72 | 70 + 2 |
| 3 | 240 | 240,4 | 268,9 | 92 | 90 + 2 |
| 4 | 360 | 360,4 | 388,9 | 112 | 110 + 2 |
| 5 | 480 | 480,5 | 509,0 | 132 | 130 + 2 |
| 6 | 600 | 600,5 | 629,0 | 152 | 150 + 2 |

- **Mỗi bậc bắt đầu đúng lịch**, trễ 0,2–0,5 giây, và lên đủ số thread sau 28,5–29,4 giây (lịch: 28,5 giây cho 20 thread, 29,4 giây cho 50 thread).
- **Số thread chỉ tăng:** tổng đi 52 → 72 → 92 → 112 → 132 → 152 và giữ nguyên trong từng bậc.
- **Mọi nhóm dừng cùng lúc ở giây 720:** mẫu bắt đầu muộn nhất ở giây 720,5.
- **Thời lượng của nhóm tính từ lúc nhóm bắt đầu, không từ lúc bắt đầu test.** Vì vậy các nhóm có thời lượng 720, 600, 480, 360, 240, 120 giây để cùng dừng ở giây 720. Lượt thu nhỏ xác nhận cách hiểu này.

## 3. Chưa kiểm chứng

| Nội dung | Tình trạng |
|---|---|
| Hình dạng tải ở quy mô thật (tới 3000 thread) | Chưa chạy. Bậc 1 phải khởi động 1000 thread trong 30 giây (33 thread/giây); đợt dò đã đạt 48 thread/giây ở mức 2900 VU |
| JMeter với 3000 thread | Mức cao nhất đã chạy là 2900 thread (RSS của `java` 2,5 GB, quãng nghỉ không bị trễ). 3000 thread chưa thử |
| Kết quả hiệu năng của kịch bản Stress | Chưa có; chờ lượt chính thức |
| Tài khoản không trùng giữa sáu nhóm | Dựa trên cơ chế "All threads" của CSV Data Set; lượt thu nhỏ chỉ xác nhận gián tiếp qua việc 0 lỗi và số đơn hàng khớp |
| Mở plan và Summary Report trong giao diện JMeter | Chưa thử |
