# Plan Load

- **File:** [`test-plans/23120031_Load_20261201.jmx`](../test-plans/23120031_Load_20261201.jmx)
- **Trạng thái:** đã viết và chạy thử thu nhỏ. **Lượt chính thức chưa chạy.**
- **Đổi tên ngày 01/12/2026:** plan được đổi từ `23120031_Load_20261130` sang `23120031_Load_20261201` trước lượt chạy chính thức, để ngày trong tên trùng ngày chạy. Lượt chạy thử thu nhỏ trong báo cáo này chạy ngày 30/11 khi plan còn mang tên cũ, nên các file bằng chứng của nó (`.meta.json`, `.run.log`, `.jmeter.log` trong `evidence/hinh_dang_tai/`) vẫn ghi tên cũ. Nội dung plan không đổi; khác biệt duy nhất là thuộc tính `testname`.
- **Căn cứ:** tham số ở [mục 7 của báo cáo dò điểm gãy](04_do_diem_gay.md), đã được duyệt.

## 1. Thiết kế

| | Giá trị | Lý do |
|---|---|---|
| Số người dùng ảo | 1000 (đổi bằng `-Jvu`) | Khoảng 500 request/giây, bằng 55% mức ổn định cao nhất đo được (1800 VU). Ở 950 VU khi dò: 0 lỗi, p95 lớn nhất 29 ms |
| Ramp-up | 120 giây | Khoảng 8 người dùng mới mỗi giây |
| Giữ | 300 giây | |
| Tổng thời lượng | 420 giây | |
| Nhánh đăng nhập sai | 2 thread suốt lượt chạy | Dùng 20 tài khoản riêng |
| Think-time | 1–3 giây | Nằm trong fragment, giống mọi kịch bản |
| Listener | **Aggregate Report** | Có p90, p95, p99 để đối chiếu thời gian đáp ứng |
| Số tài khoản | N = 3500 | Dùng chung cho cả ba kịch bản |
| Heap JMeter | 2 GB | Dùng chung cho cả ba kịch bản |

Cây test plan:

```
23120031_Load_20261201
├─ Thread Group "Luồng chính"     1000 thread, ramp-up 120 s, duration 420 s → Include fragment_workflow.jmx
├─ Thread Group "Đăng nhập sai"   2 thread, duration 420 s                   → Include fragment_lockout.jmx
└─ Aggregate Report
```

Plan chỉ dùng thành phần gốc của JMeter 5.6.3. Workflow, CSV, think-time và assertion không được chép vào plan; chúng nằm trong hai file fragment đã mô tả ở [báo cáo baseline](03_workflow_baseline.md).

## 2. Công cụ dùng chung cho ba kịch bản

| File | Vai trò |
|---|---|
| [`scripts/run_scenario.sh`](../scripts/run_scenario.sh) | Reset, seed, bật ghi tài nguyên, chạy JMeter dòng lệnh, ghi thông tin lượt chạy (chế độ nguồn, bộ đếm TCP, số đơn hàng trong DB). Từ chối ghi đè kết quả đã có nếu không đặt `FORCE=1` |
| [`scripts/load_shape.py`](../scripts/load_shape.py) | Đọc số thread hoạt động theo thời gian từ `.jtl` và so với lịch thiết kế |
| [`scripts/monitor.py`](../scripts/monitor.py) | Có thêm cột `cpu_throttle`: số lần CPU bị hạ xung do nhiệt trong từng giây |

Lệnh cho lượt chính thức (chưa chạy):

```
REPORT_DIR=reports/23120031_Load_20261201 MIN_AVAIL=6000 \
  scripts/run_scenario.sh 23120031_Load_20261201 results/23120031_Load_20261201
```

## 3. Chạy thử thu nhỏ

Số người dùng ảo chia cho 20 (50 thay cho 1000); thời gian giữ nguyên, để kiểm đúng lịch.

```
scripts/run_scenario.sh 23120031_Load_20261201 evidence/hinh_dang_tai/Load_thu_nho -Jvu=50
python3 scripts/load_shape.py evidence/hinh_dang_tai/Load_thu_nho.jtl \
  --jmeter-log evidence/hinh_dang_tai/Load_thu_nho.jmeter.log \
  --group "Luồng chính:0:120:420:50" --group "Đăng nhập sai:0:1:420:2"
```

Kết quả: 9435 mẫu, 0 lỗi, chạy 423 giây. Số đơn hàng trong DB sau khi chạy (1782) bằng số mẫu checkout thành công trong `.jtl` (1782).

### 3.1 Cách đọc hình dạng tải từ `.jtl`

- **Số thread hoạt động** lấy từ cột `grpThreads` (của từng Thread Group) và `allThreads` (cả plan) trong `.jtl`. Tên Thread Group là phần đầu của cột `threadName`.
- **"Đo được"** là giá trị `grpThreads` lớn nhất của các mẫu bắt đầu trong từng khoảng 10 giây.
- **"Thiết kế"** tính từ lịch: thread thứ i của một nhóm bắt đầu ở `delay + i × ramp / threads` và dừng ở `delay + duration`.
- **Mốc 0** là lúc JMeter bắt đầu test, đọc ở dòng `Running the test!` của `jmeter.log`.
- **Dung sai khai báo trước:** 2 thread và 1 giây.

### 3.2 Kết quả

```
Thời điểm khởi động thread theo log của JMeter (giây, tính từ mốc 0):
  nhóm             số thread  thread đầu khởi động  thread cuối khởi động  thread đầu kết thúc
  Luồng chính             50                   0.2                  117.8                417.5
  Đăng nhập sai            2                   0.4                    0.9                419.7
Số thread hoạt động theo thời gian (mỗi ô: đo được / thiết kế đúng lịch):
       giây |    Luồng chính |  Đăng nhập sai |  tổng thiết kế |  tổng đo được | allThreads | mẫu/giây |
       0-10 |          4 / 5 |          2 / 2 |              7 |             6 |          7 |      1.8 |
      10-20 |          9 / 9 |          2 / 2 |             11 |            11 |         11 |      4.3 |
      20-30 |        13 / 13 |          2 / 2 |             15 |            15 |         15 |      6.0 |
      30-40 |        17 / 17 |          2 / 2 |             19 |            19 |         19 |      8.3 |
    100-110 |        46 / 46 |          2 / 2 |             48 |            48 |         48 |     23.7 |
    110-120 |        50 / 50 |          2 / 2 |             52 |            52 |         52 |     25.9 |
    120-130 |        50 / 50 |          2 / 2 |             52 |            52 |         52 |     25.3 |
    130-140 |        50 / 50 |          2 / 2 |             52 |            52 |         52 |     27.3 |
    140-150 |        50 / 50 |          2 / 2 |             52 |            52 |         52 |     25.1 |
    400-410 |        50 / 50 |          2 / 2 |             52 |            52 |         52 |     27.1 |
    410-420 |        50 / 50 |          2 / 2 |             52 |            52 |         52 |     25.5 |
    420-430 |          7 / 0 |          1 / 0 |              0 |             8 |          8 |      0.8 |
KẾT QUẢ: hình dạng tải khớp thiết kế ở mọi khoảng 10 giây (dung sai 2 thread và 1 giây)
```

(Bảng trên lược bớt các dòng giữa; bảng đầy đủ ở [`Load_thu_nho.hinh_dang.txt`](../evidence/hinh_dang_tai/Load_thu_nho.hinh_dang.txt).)

- **Ramp-up đúng lịch:** thread đầu khởi động ở giây 0,2, thread thứ 50 ở giây 117,8 (lịch: 0 và 117,6). Số thread đo được từ `.jtl` khớp lịch ở mọi khoảng 10 giây.
- **Giữ đúng mức:** 50 thread từ giây 110 tới giây 420.
- **Dừng đúng lúc:** mẫu cuối cùng bắt đầu ở giây 420,2. Có 7 mẫu bắt đầu trong 0,25 giây sau lịch dừng, vì Thread Group được JMeter khởi động khoảng 0,2 giây sau mốc 0 nên giờ dừng của nó cũng trễ chừng đó.

## 4. Ba chỗ sai trong cách đo ban đầu

Bản đầu của `load_shape.py` báo "lệch" ở cả Stress và Spike dù plan chạy đúng lịch. Nguyên nhân nằm ở script đo, không ở plan; đối chiếu với các dòng `Thread started` trong `jmeter.log` mới thấy.

| # | Cách đo ban đầu | Hiện tượng | Sửa |
|---|---|---|---|
| 1 | Lấy mốc 0 là `timeStamp` nhỏ nhất của `.jtl` | Mọi sự kiện trông sớm hơn lịch khoảng 2 giây: mẫu đầu tiên chỉ xuất hiện sau khi thread đầu tiên qua think-time | Lấy mốc 0 từ dòng `Running the test!` của `jmeter.log` |
| 2 | Xếp mẫu vào khoảng theo lúc mẫu kết thúc | Mẫu bắt đầu ngay trước giờ dừng bị tính sang khoảng sau | Xếp theo lúc mẫu bắt đầu |
| 3 | Tính lịch thiết kế ở từng giây nguyên | Với ramp-up nhanh (8 thread/giây ở Spike), bỏ sót thread khởi động giữa hai giây | Tính lịch mỗi 0,1 giây |

Script cũng được thử với một lịch cố tình khai sai (nhóm đột biến lệch 20 giây và 100 thread thay vì 80): nó báo 9 khoảng lệch. Vậy nó không báo "khớp" cho mọi đầu vào.

## 5. Chưa kiểm chứng

| Nội dung | Tình trạng |
|---|---|
| Hình dạng tải ở quy mô thật (1000 thread) | Chưa chạy. Lượt thu nhỏ chứng minh lịch, không chứng minh JMeter khởi động kịp 1000 thread trong 120 giây; đợt dò đã khởi động 950 thread trong 60 giây mà không trễ |
| Kết quả hiệu năng của kịch bản Load | Chưa có; chờ lượt chính thức |
| Mở plan và Aggregate Report trong giao diện JMeter | Chưa thử; mọi lượt đều chạy dòng lệnh |
| Bộ đếm hạ xung do nhiệt | Lượt thu nhỏ này ghi 155 lần dù tải rất nhẹ. Bộ đếm tăng cả khi máy gần như rảnh, nên chưa rõ nó phản ánh điều gì; cần thận trọng khi dùng nó để giải thích kết quả |
