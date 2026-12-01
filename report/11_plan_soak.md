# Plan Soak

- **File:** [`test-plans/23120031_Soak_20261201.jmx`](../test-plans/23120031_Soak_20261201.jmx)
- **Trạng thái:** đã viết, chạy thử thu nhỏ, và **đã chạy lượt chính thức khi cắm sạc lúc 21:57 ngày 01/12/2026; kết quả ở [báo cáo 15](15_ket_qua_soak.md).** Phần dưới đây được giữ như đã viết trước khi chạy.
- **Lượt chạy bằng pin:** plan này đã được chạy một lần lúc 20:59 ngày 01/12/2026 khi máy dùng pin (`ac_online: 0`, `epp: balance_power`). Kết quả đó được giữ nguyên với hậu tố `_pin` và mô tả ở [báo cáo 13](13_ket_qua_soak_pin.md); nó chỉ trả lời được câu hỏi về dạng đường tăng RSS, không trả lời được câu hỏi về p95. Từ ngày 01/12, `scripts/run_scenario.sh` dừng ngay nếu máy không cắm sạc.
- **Căn cứ:** tham số ở [mục 7 của báo cáo dò điểm gãy](04_do_diem_gay.md), đã được duyệt.
- **Vai trò:** đây là bài endurance của đề bài, chạy bổ sung sau ba kịch bản Load, Stress, Spike.

## 1. Hai câu hỏi cần trả lời

1. **RSS của backend theo thời gian** (từ `monitor.csv`): có ổn định lại sau một lúc, hay tăng tuyến tính suốt lượt chạy?
2. **p95 ở đầu lượt so với cuối lượt:** thời gian đáp ứng có xấu dần khi giữ tải lâu không?

Vì sao hai câu hỏi này còn mở:

- **RSS tăng ở cả ba lượt chính thức, nhưng không lượt nào đủ dài để kết luận.** Load: 112 → 153 MB trong 5 phút giữ tải. Stress: 109 → 257 MB trong 12 phút, nhưng mức tải cũng tăng dần nên không tách được ảnh hưởng của thời gian. Sau khi hết tải, RSS giảm về khoảng 100 MB ở Stress và 94 MB ở Spike, nên chưa có dấu hiệu rò rỉ; nhưng chưa có lượt nào giữ một mức tải cố định đủ lâu.
- **Giỏ hàng trong RAM không bao giờ bị xóa** ([khảo sát, mục 4.3](01_khao_sat_endpoint.md)), và bảng `orders` lớn dần. Trong 15 phút ở 1500 VU sẽ có khoảng 135 000 đơn hàng và chừng đó dòng giỏ hàng.
- **Mọi mức tải cố định đã đo đều chỉ giữ 90 tới 300 giây.** Ở lượt Stress, bậc 2600 VU mất 75 giây mới sụp. Chưa biết 1500 VU có giữ được 15 phút hay không.

## 2. Thiết kế

| | Giá trị | Lý do |
|---|---|---|
| Số người dùng ảo | 1500 (đổi bằng `-Jvu`) | Khoảng 750 request/giây, bằng 83% mức ổn định cao nhất (1800 VU). Mức 1500 chạy sạch khi dò (120 giây) và nằm giữa bậc 2 và bậc 3 của Stress, cả hai đều sạch |
| Ramp-up | 120 giây (đổi bằng `-Jramp`) | 12,5 người dùng mới mỗi giây, như Load |
| Giữ | 900 giây (15 phút) | Đề bài yêu cầu khoảng 10–15 phút tải ổn định |
| Tổng thời lượng | 1020 giây (đổi bằng `-Jduration`) | 17 phút |
| Nhánh đăng nhập sai | 2 thread suốt lượt chạy | Như ba kịch bản kia |
| Think-time, CSV, assertion | Trong hai fragment | Không chép lại vào plan |
| Listener | **Graph Results** | Vẽ trung bình, trung vị và throughput theo thời gian, hợp với câu hỏi "có đổi theo thời gian không". Khác với listener của bốn plan kia |
| Số tài khoản, heap JMeter | N = 3500, 2 GB | Như ba kịch bản kia |

Cây test plan:

```
23120031_Soak_20261201
├─ Thread Group "Luồng chính"     1500 thread, ramp-up 120 s, duration 1020 s → Include fragment_workflow.jmx
├─ Thread Group "Đăng nhập sai"   2 thread, duration 1020 s                    → Include fragment_lockout.jmx
└─ Graph Results
```

Plan được tạo từ plan Load: khác nhau ở tên, số người dùng mặc định, thời lượng (nay đọc từ property) và listener. Không dùng plugin.

**Trong 15 phút giữ tải, mỗi tài khoản sẽ được dùng lại nhiều lần.** Có khoảng 150 vòng mỗi giây và 3500 tài khoản, nên danh sách tài khoản quay hết một lượt sau khoảng 23 giây. Hai thread không dùng chung một tài khoản cùng lúc (số thread nhỏ hơn số tài khoản), nhưng giỏ hàng của mỗi tài khoản sẽ dài dần: khoảng 39 dòng mỗi tài khoản khi kết thúc. Đây chính là trạng thái tích lũy mà bài soak cần quan sát.

## 3. Lệnh cho lượt chính thức (chưa chạy)

```
REPORT_DIR=reports/23120031_Soak_20261201 MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Soak_20261201 results/23120031_Soak_20261201
```

Thời lượng: khoảng 18 phút (25 giây reset và seed, 1020 giây tải, rồi sinh HTML report).

**Kích thước `.jtl` dự kiến vượt ngưỡng commit.** Ước lượng khoảng 719 000 mẫu; với 134–140 byte mỗi mẫu như ở Stress và Load, file sẽ nặng khoảng 96–101 MB. Con số đó vượt ngưỡng 95 MB đã đặt, và có thể vượt giới hạn 100 MB của GitHub. Nếu đúng vậy thì theo quy tắc đã dùng: ghi SHA-256 của bản thô vào báo cáo, commit bản `.jtl.gz`, giữ bản thô trên đĩa và đưa đường dẫn của nó vào `.gitignore`.

Phân tích sau khi chạy sẽ dùng:

```
python3 scripts/load_shape.py results/23120031_Soak_20261201.jtl \
  --jmeter-log results/23120031_Soak_20261201.jmeter.log \
  --group "Luồng chính:0:120:1020:1500" --group "Đăng nhập sai:0:1:1020:2"

python3 scripts/analyze_run.py results/23120031_Soak_20261201 --series 60 \
  --window "Giữ tải (cả 15 phút):120:1020" \
  --window "3 phút đầu của giữ tải:120:300" --window "3 phút cuối của giữ tải:840:1020"
```

- **Câu hỏi 1** trả lời bằng cột `node_rss_kb` của `monitor.csv` theo từng phút, cộng với RSS sau khi hết tải.
- **Câu hỏi 2** trả lời bằng cách so p95 và p99 của từng sampler giữa 3 phút đầu và 3 phút cuối của giai đoạn giữ tải, và bằng chuỗi theo từng phút.

## 4. Chạy thử thu nhỏ

Số người dùng ảo chia cho 20 (75 thay cho 1500) và **thời gian nén còn 3 phút**: ramp-up 30 giây, tổng 180 giây.

```
scripts/run_scenario.sh 23120031_Soak_20261201 evidence/hinh_dang_tai/Soak_thu_nho -Jvu=75 -Jramp=30 -Jduration=180
python3 scripts/load_shape.py evidence/hinh_dang_tai/Soak_thu_nho.jtl \
  --jmeter-log evidence/hinh_dang_tai/Soak_thu_nho.jmeter.log \
  --group "Luồng chính:0:30:180:75" --group "Đăng nhập sai:0:1:180:2"
```

Kết quả: 6288 mẫu, 0 lỗi, chạy 183 giây. Số đơn hàng trong DB sau khi chạy (1195) bằng số mẫu checkout thành công trong `.jtl` (1195). Cách đọc hình dạng tải từ `.jtl` mô tả ở [báo cáo plan Load, mục 3.1](05_plan_load.md).

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Luồng chính             75                   0.3                   29.9                177.8
  Đăng nhập sai            2                   0.4                    0.9                179.3

Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |    Luồng chính |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |        25 / 25 |          2 / 2 |             27 |            27 |         27 |      5.5 |
      10-20 |        50 / 50 |          2 / 2 |             52 |            52 |         52 |     18.2 |
      20-30 |        75 / 75 |          2 / 2 |             77 |            77 |         77 |     31.0 |
      30-40 |        75 / 75 |          2 / 2 |             77 |            77 |         77 |     38.8 |
      40-50 |        75 / 75 |          2 / 2 |             77 |            77 |         77 |     38.6 |
    150-160 |        75 / 75 |          2 / 2 |             77 |            77 |         77 |     37.4 |
    160-170 |        75 / 75 |          2 / 2 |             77 |            77 |         77 |     38.4 |
    170-180 |        75 / 75 |          2 / 2 |             77 |            77 |         77 |     38.4 |
    180-190 |         10 / 0 |          0 / 0 |              0 |            10 |         10 |      1.0 |

KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

(Lược bớt các dòng giữa; bảng đầy đủ ở [`Soak_thu_nho.hinh_dang.txt`](../evidence/hinh_dang_tai/Soak_thu_nho.hinh_dang.txt).)

- **Ramp-up đúng lịch:** thread thứ 75 khởi động ở giây 29,9 (lịch: 29,6).
- **Giữ đủ 75 thread** (77 kể cả nhánh đăng nhập sai) từ giây 30 tới giây 180, rồi dừng; mẫu cuối kết thúc ở giây 180,4.
- **Ba property `-Jvu`, `-Jramp`, `-Jduration` hoạt động**, và plan nạp được cả hai fragment.

Khác với ba lượt thu nhỏ trước, lượt này **nén cả thời gian**, nên nó chỉ chứng minh cơ chế của plan. Lịch thật (120 giây ramp-up, 1020 giây tổng) dùng các giá trị mặc định ghi trong plan và chưa được chạy.

## 5. Chưa kiểm chứng

| Nội dung | Tình trạng |
|---|---|
| Hình dạng tải ở quy mô và thời lượng thật | Chưa chạy. Tốc độ khởi động 12,5 thread/giây thấp hơn nhiều mức đã chạy thật (167 thread/giây ở Spike) |
| JMeter giữ 1500 thread trong 17 phút | Chưa thử. Lượt dài nhất đã chạy là Stress, 12 phút, tới 3000 thread |
| Hai câu hỏi ở mục 1 | Chưa có số liệu; lượt thu nhỏ 3 phút không dùng để trả lời được |
| Mở plan và Graph Results trong giao diện JMeter | Chưa thử |
