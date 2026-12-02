# Dò điểm gãy của backend

Bước này chạy workflow đã commit ở các mức tải tăng dần để tìm điểm gãy và chọn tham số cho Load, Stress, Spike. Ba plan đó chưa được viết.

- **Thời gian chạy:** 14:07–15:14 ngày 30/11/2026, 19 lượt, trên máy mô tả ở [00_hardware.md](00_hardware.md). JMeter và backend chạy chung máy.
- **Kết luận ngắn:** backend chạy ổn tới 1800 người dùng ảo (khoảng 900 request/giây). Từ 2000 tới 2400 là vùng không ổn định: có lượt chạy sạch, có lượt sụp. Từ 2600 trở lên lượt nào cũng sụp. Login là bước gãy trước, checkout gãy sau.
- **Điều chưa kết luận được:** vì sao request đầu tiên trên một kết nối mới phải chờ lâu trong khi CPU của backend chưa đầy (mục 6.3).
- **Bản sửa ngày 30/11, 15:30:** mục 6.2 và 6.3 được viết lại sau khi tách thời gian login thành phần mở kết nối và phần sau khi đã kết nối. Bản trước quy login chậm cho việc gửi lại gói SYN; số liệu cho thấy đó là hệ quả đến sau, không phải nguyên nhân ban đầu. Mục 3.4 (chế độ nguồn) là mục mới.

## 1. Cách dò

### 1.1 Công cụ

| File | Vai trò |
|---|---|
| [`test-plans/23120031_Probe_20261130.jmx`](../test-plans/23120031_Probe_20261130.jmx) | Plan dò: nạp hai fragment đã commit, số người dùng ảo truyền qua `-Jvu` |
| [`scripts/probe.sh`](../scripts/probe.sh) | Chạy lần lượt các mức, mỗi mức một lượt JMeter riêng |
| [`scripts/monitor.py`](../scripts/monitor.py) | Ghi tài nguyên mỗi giây từ `/proc` |
| [`scripts/analyze_probe.py`](../scripts/analyze_probe.py) | Tính số liệu từng mức từ `.jtl` và file ghi tài nguyên |
| [`scripts/probe_timeseries.py`](../scripts/probe_timeseries.py) | Chuỗi thời gian mỗi 15 giây và phân bố thời gian mở kết nối |

Plan dò không phải một trong ba kịch bản nộp. Nó dùng đúng workflow, think-time 1–3 giây và assertion của [baseline](03_workflow_baseline.md), cộng 2 thread đăng nhập sai cố định ở mọi mức.

### 1.2 Mỗi mức

| | Giá trị |
|---|---|
| Ramp-up | 60 giây |
| Giữ | 120 giây; **mọi số liệu trong báo cáo chỉ tính trong 120 giây này** |
| Trước mỗi mức | `sut.sh reset` rồi `seed.py`, để mức nào cũng bắt đầu từ cùng một trạng thái |
| Heap JMeter | `-Xms1g -Xmx1g` tới 950 VU; `-Xms2g -Xmx2g` từ 800 VU của đợt 3000 tài khoản trở lên |

Kết quả của từng mức nằm ở `results/do_diem_gay/<mức>/`: `result.jtl.gz`, `monitor.csv`, `jmeter.log`, `gc.log`, `backend.log`, `meta.json`. File `.jtl` của đợt dò được nén; mã băm của bản chưa nén ghi ở [`sha256_jtl_truoc_khi_nen.txt`](../results/do_diem_gay/sha256_jtl_truoc_khi_nen.txt).

### 1.3 Tiêu chí, chốt trước khi chạy

Tính theo từng bước, với mẫu số là số mẫu của chính bước đó.

| Trạng thái | Điều kiện (chỉ cần một) |
|---|---|
| Bắt đầu suy giảm | p95 của một bước ≥ 5 lần p95 của chính nó ở mức 50 VU; hoặc throughput trên mỗi VU giảm hơn 10% so với mức 50 VU |
| Gãy | Tỉ lệ lỗi của một bước ≥ 1%; hoặc p95 của một bước ≥ 1 giây; hoặc tăng VU mà throughput tăng dưới 5% |

**Ngưỡng p95 ≥ 1 giây là mức tự đặt cho bài này, không phải yêu cầu của SUT.** Tài liệu của SUT không nêu yêu cầu nào về thời gian đáp ứng.

### 1.4 Cách tính

Lệnh sinh ra toàn bộ bảng số liệu ([`bang_so_lieu.md`](../results/do_diem_gay/bang_so_lieu.md)):

```
python3 scripts/analyze_probe.py results/do_diem_gay/<mức>... --json results/do_diem_gay/so_lieu.json
```

- **Cửa sổ đo:** các mẫu có `timeStamp` trong khoảng từ giây 60 tới giây 180, tính từ `timeStamp` nhỏ nhất của file.
- **Throughput của một bước:** số mẫu của bước đó trong cửa sổ, chia cho 120.
- **Trung vị, p95, p99:** phương pháp nearest-rank trên cột `elapsed` của mọi mẫu trong cửa sổ, kể cả mẫu lỗi.
- **Tỉ lệ lỗi của một bước:** số mẫu `success=false` chia cho số mẫu của chính bước đó.
- **Tài nguyên:** trung bình và lớn nhất của các dòng `monitor.csv` trong cùng cửa sổ.

Một con số được kiểm lại bằng cách độc lập với script, chỉ dùng `awk` và `sort` (p95 của checkout ở lượt 2000 VU lặp lại):

```
$ J=results/do_diem_gay/pha2_vu2000/result.jtl; T0=$(tail -n +2 $J | cut -d, -f1 | sort -n | head -1)
$ awk -F, -v t0=$T0 'NR>1 && $3 ~ /^05 / && $1>=t0+60000 && $1<t0+180000 {print $2}' $J | sort -n \
    | awk '{a[NR]=$1} END {k=int(0.95*NR); if (k<0.95*NR) k++; printf "n=%d  rank=%d  p95=%d ms  throughput=%.1f/s\n", NR, k, a[k], NR/120}'
n=23916  rank=22721  p95=19 ms  throughput=199.3/s
```

Script cho cùng kết quả: 23916 mẫu, p95 19 ms, 199,3 request/giây. (Lệnh trên chạy trước khi nén file; với file `.gz` cần `zcat` trước.)

### 1.5 Thứ tự chạy

Các mức không chạy theo thứ tự tăng dần một mạch, vì điểm gãy nằm ngoài phạm vi dự kiến ban đầu.

| Đợt | Giờ | N tài khoản | Mức (VU) | Lý do |
|---|---|---|---|---|
| pha1 | 14:07–14:30 | 1000 | 50, 100, 200, 400, 600, 800, 950 | Kế hoạch ban đầu. Mức cao nhất là 950 vì số thread phải nhỏ hơn N |
| pha1b | 14:30–14:44 | 3000 | 800, 1500, 2000, 2900 | 950 VU không gãy. Mức 800 chạy lại để đo ảnh hưởng của việc tăng N |
| pha2 | 14:46–14:57 | 3000 | 1650, 1800, 2000 | Chen giữa 1500 và 2000; lặp lại 2000 vì lượt đầu bị nhiễu |
| cuoi | 14:57–15:00 | 1000 | 50 | Kiểm tra số đo có trôi theo thời gian không |
| pha3 | 15:00–15:11 | 3000 | 2200, 2400, 2600 | Lượt 2000 lặp lại chạy sạch, nên điểm gãy nằm giữa 2000 và 2900 |
| cuoi2 | 15:11–15:14 | 1000 | 50 | Kiểm tra trôi lần cuối |

## 2. Kết quả theo mức

Sắp theo số người dùng ảo. "Request/giây" là tổng của năm bước trong workflow.

| VU | Đợt | Request/giây | Request/giây mỗi VU | p95 lớn nhất (ms) | Bước có p95 lớn nhất | Lỗi cao nhất của một bước | Đánh giá |
|---|---|---|---|---|---|---|---|
| 50 | pha1 | 24,8 | 0,495 | 14 | checkout | 0% | Ổn |
| 100 | pha1 | 49,7 | 0,497 | 14 | checkout | 0% | Ổn |
| 200 | pha1 | 99,8 | 0,499 | 14 | checkout | 0% | Ổn |
| 400 | pha1 | 199,4 | 0,498 | 26 | checkout | 0% | Ổn |
| 600 | pha1 | 299,4 | 0,499 | 26 | checkout | 0% | Ổn |
| 800 | pha1 | 399,4 | 0,499 | 27 | checkout | 0% | Ổn |
| 800 | pha1b | 399,3 | 0,499 | 31 | checkout | 0% | Ổn |
| 950 | pha1 | 473,9 | 0,499 | 29 | checkout | 0% | Ổn |
| 1500 | pha1b | 746,4 | 0,498 | 37 | login | 0% | Ổn |
| 1650 | pha2 | 823,5 | 0,499 | 42 | login | 0% | Ổn |
| 1800 | pha2 | 896,4 | 0,498 | 21 | login | 0% | Ổn |
| 2000 | pha1b | 941,0 | 0,470 | 2563 | login | 0% | **Gãy** (p95 ≥ 1 giây), lượt bị nhiễu |
| 2000 | pha2 | 997,2 | 0,499 | 25 | login | 0% | Ổn |
| 2200 | pha3 | 1030,2 | 0,468 | 2339 | login | 0% | **Gãy** (p95 ≥ 1 giây; throughput chỉ tăng 3,3% so với 2000) |
| 2400 | pha3 | 1179,2 | 0,491 | 583 | login | 0% | Suy giảm, chưa gãy |
| 2600 | pha3 | 1088,1 | 0,419 | 4350 | login | 0% | **Gãy** (p95 ≥ 1 giây; throughput thấp hơn mức 2400) |
| 2900 | pha1b | 1032,2 | 0,356 | 5637 | login | 1,72% | **Gãy** (cả ba điều kiện) |

Tới 1800 VU, throughput tăng đúng tỉ lệ với số người dùng (0,498–0,499 request/giây mỗi VU) và không có lỗi nào.

### 2.1 Trung vị theo bước (ms)

| VU (đợt) | 01 login | 02 search | 03 detail | 04 cart | 05 checkout | 01x login sai |
|---|---|---|---|---|---|---|
| 50 (pha1) | 3 | 3 | 2 | 2 | 12 | 3 |
| 200 (pha1) | 3 | 2 | 2 | 2 | 8 | 2 |
| 800 (pha1) | 2 | 2 | 2 | 1 | 6 | 2 |
| 950 (pha1) | 2 | 2 | 2 | 1 | 5 | 2 |
| 1500 (pha1b) | 3 | 2 | 2 | 1 | 5 | 4 |
| 1800 (pha2) | 3 | 2 | 3 | 1 | 5 | 4 |
| 2000 (pha2) | 4 | 3 | 3 | 1 | 6 | 5 |
| 2000 (pha1b, nhiễu) | 9 | 4 | 4 | 1 | 10 | 4 |
| 2200 (pha3) | 32 | 5 | 6 | 4 | 18 | 13 |
| 2400 (pha3) | 27 | 11 | 12 | 4 | 15 | 23 |
| 2600 (pha3) | 550 | 4 | 4 | 6 | 123 | 63 |
| 2900 (pha1b) | 1300 | 1 | 1 | 18 | 1645 | 5 |

### 2.2 p95 theo bước (ms)

| VU (đợt) | 01 login | 02 search | 03 detail | 04 cart | 05 checkout | 01x login sai |
|---|---|---|---|---|---|---|
| 50 (pha1) | 5 | 6 | 5 | 3 | 14 | 4 |
| 200 (pha1) | 9 | 7 | 7 | 2 | 14 | 6 |
| 800 (pha1) | 19 | 17 | 18 | 3 | 27 | 16 |
| 950 (pha1) | 25 | 22 | 24 | 4 | 29 | 23 |
| 1500 (pha1b) | 37 | 22 | 24 | 9 | 27 | 48 |
| 1800 (pha2) | 21 | 15 | 15 | 6 | 17 | 18 |
| 2000 (pha2) | 25 | 16 | 17 | 7 | 19 | 27 |
| 2000 (pha1b, nhiễu) | 2563 | 136 | 162 | 110 | 839 | 2585 |
| 2200 (pha3) | 2339 | 67 | 119 | 125 | 886 | 2794 |
| 2400 (pha3) | 583 | 48 | 51 | 20 | 56 | 617 |
| 2600 (pha3) | 4350 | 87 | 180 | 416 | 2401 | 4704 |
| 2900 (pha1b) | 5637 | 46 | 476 | 736 | 3803 | 6691 |

### 2.3 p99 theo bước (ms)

| VU (đợt) | 01 login | 02 search | 03 detail | 04 cart | 05 checkout | 01x login sai |
|---|---|---|---|---|---|---|
| 50 (pha1) | 13 | 13 | 11 | 4 | 17 | 8 |
| 950 (pha1) | 39 | 36 | 37 | 13 | 39 | 37 |
| 1500 (pha1b) | 206 | 58 | 59 | 24 | 65 | 183 |
| 1800 (pha2) | 55 | 32 | 35 | 13 | 35 | 38 |
| 2000 (pha2) | 53 | 26 | 27 | 12 | 29 | 95 |
| 2000 (pha1b, nhiễu) | 3321 | 405 | 656 | 302 | 1136 | 3096 |
| 2200 (pha3) | 3353 | 450 | 710 | 344 | 1375 | 3471 |
| 2400 (pha3) | 925 | 81 | 86 | 34 | 94 | 881 |
| 2600 (pha3) | 5216 | 1170 | 1630 | 792 | 2724 | 5482 |
| 2900 (pha1b) | 6574 | 1143 | 2336 | 1266 | 4265 | 7204 |

Bảng đầy đủ cho cả 19 lượt, gồm throughput theo từng bước, nằm ở [`bang_so_lieu.md`](../results/do_diem_gay/bang_so_lieu.md).

### 2.4 Tỉ lệ lỗi và loại lỗi

Trong cả 19 lượt chỉ có một bước của một mức có lỗi:

| VU (đợt) | Bước | Lỗi / mẫu của bước | Tỉ lệ | Loại lỗi |
|---|---|---|---|---|
| 2900 (pha1b) | 01 login | 434 / 25254 | 1,72% | `org.apache.http.conn.ConnectTimeoutException`: không mở được kết nối TCP trong 5 giây |

- **Mọi mức khác: 0 lỗi ở cả năm bước và ở nhánh đăng nhập sai.**
- **Lỗi là hết thời gian chờ kết nối, không phải lỗi do backend trả về.** Không có mã 4xx hay 5xx nào ngoài 401 và 403 mong đợi của nhánh đăng nhập sai. Giá trị 5 giây là `connect timeout` đặt trong fragment.
- **Vì lỗi ở login làm bỏ phần còn lại của vòng**, 434 vòng đó không có mẫu ở bước 02–05. Tỉ lệ lỗi của các bước sau vì vậy là 0% trên số mẫu ít hơn.
- **Backend chậm đi trước khi từ chối:** các mức 2000 (nhiễu), 2200 và 2600 đạt điều kiện "gãy" về p95 mà không có lỗi nào.

Nhánh đăng nhập sai nhận đúng 401 và 403 ở mọi mức, tất cả `success=true`.

### 2.5 Số đơn hàng trong DB khớp với log

Sau mỗi lượt, `probe.sh` đọc số đơn hàng qua `GET /api/admin/orders` và so với số mẫu checkout thành công trong toàn bộ `.jtl`. Hai con số bằng nhau ở cả 19 lượt, ví dụ 754 = 754 ở 50 VU, 30138 = 30138 ở 2000 VU, 33545 = 33545 ở 2900 VU. Workflow vì vậy chạy đúng cả khi có hàng nghìn thread, và không lượt nào có request "thành công" mà không tạo đơn.

## 3. Tài nguyên

### 3.1 Backend (`node`)

"CPU luồng chính" là CPU của riêng vòng lặp sự kiện, tính theo % của một lõi; trần của nó là 100.

| VU (đợt) | CPU tiến trình TB / max (%) | CPU luồng chính TB / max (%) | RSS đầu → cuối cửa sổ (MB) | Ghi đĩa TB (kB/giây) | Lời gọi ghi TB (/giây) |
|---|---|---|---|---|---|
| 50 (pha1) | 7,2 / 15 | 5,3 / 9 | 81 → 84 | 160 | 154 |
| 200 (pha1) | 22,2 / 35 | 16,1 / 20 | 102 → 104 | 641 | 591 |
| 800 (pha1) | 43,0 / 53 | 32,1 / 38 | 109 → 116 | 2574 | 2175 |
| 950 (pha1) | 44,0 / 52 | 32,7 / 37 | 110 → 132 | 3063 | 2498 |
| 1500 (pha1b) | 52,3 / 84 | 38,2 / 61 | 120 → 160 | 4812 | 3727 |
| 1800 (pha2) | 51,5 / 70 | 37,1 / 49 | 133 → 168 | 5795 | 4437 |
| 2000 (pha2) | 54,6 / 62 | 39,3 / 43 | 146 → 173 | 6449 | 4786 |
| 2200 (pha3) | 60,2 / 102 | 43,4 / 68 | 157 → 186 | 6713 | 4627 |
| 2400 (pha3) | 62,6 / 77 | 44,9 / 54 | 160 → 184 | 7616 | 5052 |
| 2600 (pha3) | 54,9 / 103 | 39,7 / 77 | 163 → 210 | 6940 | 4754 |
| 2900 (pha1b) | 55,0 / 134 | 39,5 / 94 | 167 → 208 | 6574 | 4604 |

- **CPU của luồng chính không chạm trần tính theo trung bình.** Giá trị trung bình cao nhất là 44,9% (ở 2400 VU). Ở các mức đã gãy nó còn thấp hơn (39,5–43,4%), nhưng có những giây lên tới 68–94%.
- **Lời gọi ghi đi ngang ở khoảng 4600–5050 lần/giây** từ 2000 VU trở lên, dù số người dùng tăng thêm 45%. Lượng ghi đĩa lớn nhất là 7,6 MB/giây.
- **RSS tăng trong lúc chạy:** ở 2600 VU từ 163 lên 210 MB trong 120 giây. Hai phút là quá ngắn để kết luận về rò rỉ bộ nhớ; đây là việc của bài soak.
- **Backend không chết ở mức nào,** và `backend.log` không có dòng lỗi nào.

**Không dùng CPU% để ngoại suy sức chịu tải.** Xung nhịp trung bình của CPU đi từ khoảng 800 MHz ở 50 VU lên khoảng 2900 MHz ở các mức cao (mục 3.2), nên cùng một phần trăm ở hai mức không ứng với cùng một lượng việc.

### 3.2 JMeter (`java`) và toàn máy

"CPU tiến trình khác" là CPU toàn máy trừ đi `node` và `java`, tính theo % của một lõi.

| VU (đợt) | CPU java TB / max (%) | RSS java max (MB) | iowait TB / max (%) | RAM khả dụng min (MB) | Xung nhịp TB (MHz) | Nhiệt độ max (°C) | CPU tiến trình khác TB / max | Hàng chờ accept tràn (lần) |
|---|---|---|---|---|---|---|---|---|
| 50 (pha1) | 6,7 / 26 | 377 | 0,4 / 0,8 | 9302 | 799 | 79 | 11 / 64 | chưa ghi |
| 950 (pha1) | 19,1 / 52 | 1210 | 3,6 / 6,1 | 8355 | 1733 | 79 | 14 / 84 | chưa ghi |
| 1500 (pha1b) | 23,2 / 44 | 2083 | 4,2 / 6,9 | 5307 | 2904 | 92 | 93 / 364 | chưa ghi |
| 1650 (pha2) | 24,2 / 43 | 2113 | 4,4 / 5,4 | 5906 | 2885 | 94 | 75 / 347 | 0 |
| 1800 (pha2) | 22,7 / 40 | 2213 | 4,9 / 6,8 | 6859 | 2626 | 90 | 20 / 288 | 0 |
| 2000 (pha1b) | 27,2 / 57 | 2224 | 5,0 / 10,0 | 5199 | 2853 | 90 | 90 / 431 | chưa ghi |
| 2000 (pha2) | 24,1 / 47 | 2248 | 5,3 / 6,5 | 7692 | 2861 | 87 | 13 / 44 | 0 |
| 2200 (pha3) | 28,0 / 66 | 2284 | 5,5 / 10,2 | 7301 | 2951 | 97 | 54 / 203 | 2220 |
| 2400 (pha3) | 29,4 / 61 | 2336 | 6,2 / 8,4 | 7435 | 3047 | 95 | 23 / 114 | 37 |
| 2600 (pha3) | 26,4 / 67 | 2338 | 6,1 / 11,0 | 7429 | 2824 | 88 | 19 / 150 | 13546 |
| 2900 (pha1b) | 28,7 / 82 | 2521 | 5,8 / 11,0 | 5159 | 2989 | 97 | 57 / 367 | chưa ghi |

- **RAM khả dụng không bao giờ xuống dưới 5,1 GB;** giới hạn an toàn 1 GB không bị chạm.
- **iowait là % của cả 8 lõi.** Mức 6% tương đương một luồng chờ đĩa khoảng nửa thời gian.
- **Nhiệt độ CPU lên tới 87–97 °C ở các mức từ 1500 VU.** Báo cáo này không đo được CPU có bị hạ xung do nóng trong những khoảnh khắc ngắn hay không.
- **Bộ đếm tràn hàng chờ accept** (`ListenOverflows` của nhân Linux, lấy trước và sau mỗi mức) chỉ được thêm vào từ pha 2, nên các mức trước đó ghi "chưa ghi".

### 3.3 Backend chạm trần hay JMeter chạm trần

Quãng nghỉ thực tế giữa các mẫu trên từng thread, tính từ `.jtl`. Cấu hình là 1000–3000 ms, trung bình 2000 ms. Nếu JMeter quá tải, thread của nó bị trễ và quãng nghỉ dài ra.

| VU (đợt) | Số quãng nghỉ | Trung bình (ms) | p95 (ms) | Max (ms) |
|---|---|---|---|---|
| 50 (pha1) | 2923 | 2012 | 2911 | 3001 |
| 950 (pha1) | 55912 | 1996 | 2900 | 3000 |
| 2000 (pha2) | 117662 | 1998 | 2898 | 3008 |
| 2600 (pha3) | 127975 | 1995 | 2896 | 3009 |
| 2900 (pha1b) | 120962 | 1997 | 2896 | 3018 |

**JMeter không phải nút cổ chai ở bất kỳ mức nào:**

- Quãng nghỉ trung bình là 1994–2012 ms ở mọi mức, lớn nhất vượt cấu hình không quá 23 ms.
- `java` dùng trung bình dưới 30% của một lõi.
- Lần dừng GC lâu nhất là 61 ms (ở 2900 VU), với 36 lần dừng trong cả lượt.
- `jmeter.log` không có dòng `ERROR` nào và không có `OutOfMemoryError`.

Giới hạn của phép kiểm này: nó cho thấy JMeter gửi đúng nhịp, nhưng **không loại trừ được việc JMeter và backend tranh nhau tài nguyên của cùng một máy** (bộ nhớ đệm CPU, xung nhịp, nhiệt). Một máy sinh tải riêng mới loại trừ được điều đó.

### 3.4 Chế độ nguồn của máy

Đọc lúc 15:24 ngày 30/11/2026, **sau** khi đợt dò kết thúc (15:14). Trạng thái này không được ghi lại trong lúc chạy; tôi giả định nó không đổi trong buổi, và giả định đó chưa được kiểm chứng.

| Thông số | Giá trị | Lệnh |
|---|---|---|
| Nguồn điện | Cắm sạc (AC online = 1), pin đầy 100% | `cat /sys/class/power_supply/AC/online`, `.../BAT0/status`, `.../BAT0/capacity` |
| Hồ sơ nguồn của hệ điều hành | `balanced` (cân bằng); máy có sẵn `performance` nhưng không dùng | `powerprofilesctl get` |
| Trình điều khiển xung nhịp | `intel_pstate`, trạng thái `active` | `cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_driver` |
| Governor (cả 8 CPU) | `powersave` | `cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor` |
| Ưu tiên năng lượng/hiệu năng | `balance_performance` | `cat .../cpufreq/energy_performance_preference` |
| Turbo | Bật (`no_turbo` = 0), `max_perf_pct` = 100 | `cat /sys/devices/system/cpu/intel_pstate/no_turbo` |
| Số lần hạ xung do nhiệt từ lúc bật máy | Lõi 0: 9550; cả gói CPU: 24327 (máy đã bật 5 giờ 38 phút) | `cat /sys/devices/system/cpu/cpu0/thermal_throttle/{core,package}_throttle_count` |

Ý nghĩa đối với kết quả:

- **Máy không chạy ở chế độ hiệu năng cao.** Với governor `powersave` của `intel_pstate`, xung nhịp tăng theo tải; đó là lý do xung nhịp trung bình đi từ khoảng 800 MHz ở 50 VU lên khoảng 2900 MHz ở tải cao (mục 3.2), và là lý do CPU% không so được giữa các mức.
- **Thời gian đáp ứng ở tải thấp bị kéo dài bởi chính chế độ này.** Trung vị checkout là 12 ms ở 50 VU nhưng chỉ 5 ms ở 1800 VU, tức hệ thống trả lời nhanh hơn khi bận hơn. Ngưỡng "5 lần p95 ở 50 VU" vì vậy dựa trên một mốc đã bị ảnh hưởng.
- **CPU của máy này có bị hạ xung do nhiệt:** bộ đếm khác 0. Hai bộ đếm cộng dồn từ lúc bật máy và không được lấy trước, sau từng mức, nên **không biết bao nhiêu lần trong số đó xảy ra trong đợt dò**. Nhiệt độ ghi được tới 97 °C ở các mức cao cho thấy khả năng này có thật.
- Điểm gãy tìm được là của máy này ở chế độ nguồn này. Ở hồ sơ `performance` con số có thể khác.

Từ các lượt chạy sau, `monitor.py` ghi thêm số lần hạ xung do nhiệt theo từng giây, và script chạy ghi lại chế độ nguồn vào thông tin của từng lượt.

## 4. Số đo có trôi theo thời gian không

Mức 50 VU được chạy ba lần với cùng cấu hình, ở đầu, giữa và cuối đợt dò.

| Lượt | Giờ bắt đầu | Request/giây | Trung vị login / checkout (ms) | p95 login / checkout (ms) | CPU luồng chính TB (%) |
|---|---|---|---|---|---|
| pha1 | 14:07 | 24,8 | 3 / 12 | 5 / 14 | 5,3 |
| cuoi | 14:57 | 25,0 | 3 / 12 | 5 / 14 | 5,0 |
| cuoi2 | 15:11 | 25,1 | 3 / 12 | 6 / 14 | 5,2 |

Ba lượt cách nhau tới 64 phút cho cùng throughput, cùng trung vị và p95 lệch nhau không quá 1 ms. **Ở tải thấp, số đo không trôi theo thời gian.**

Phép kiểm này không nói gì về tải cao: ở 50 VU máy chạy mát (xung nhịp khoảng 800 MHz), trong khi các mức từ 1500 VU đẩy nhiệt độ lên 87–97 °C. Ảnh hưởng của nhiệt ở tải cao chưa được đo.

## 5. Ảnh hưởng của số tài khoản

Login tra bảng `users` theo email, và bảng này không có chỉ mục cho cột đó. Vì vậy mức 800 VU được chạy với cả hai giá trị N.

| N | Request/giây | p95 login (ms) | p95 search (ms) | p95 checkout (ms) |
|---|---|---|---|---|
| 1000 (pha1) | 399,4 | 19 | 17 | 27 |
| 3000 (pha1b) | 399,3 | 25 | 23 | 31 |

Throughput không đổi. p95 của login tăng 6 ms, nhưng p95 của search cũng tăng 6 ms dù search không đụng tới bảng `users`. Vậy chênh lệch này **không quy được cho số tài khoản**; nó nằm trong dao động giữa hai lượt chạy. Các mức với N = 1000 và N = 3000 được coi là so sánh được với nhau.

## 6. Điểm gãy

### 6.1 Kết luận

| Vùng | Số người dùng ảo | Request/giây | Bằng chứng |
|---|---|---|---|
| Ổn định | tới 1800 | tới khoảng 900 | 13 lượt, 0 lỗi, p95 lớn nhất 42 ms. Hai lượt (1500 và 1650) vẫn ổn dù có tiến trình khác chiếm trung bình 0,75–0,93 lõi |
| Không ổn định | 2000–2400 | khoảng 940–1180 | 2000: một lượt sạch, một lượt gãy. 2200: gãy. 2400: không gãy nhưng p95 login 583 ms |
| Gãy | từ 2600 | khoảng 1030–1090 | 2600 và 2900 đều sụp trong vòng 45 giây đầu của giai đoạn giữ |

**Điểm gãy theo tiêu chí đã chốt là 2200 VU:** đây là mức thấp nhất đạt điều kiện "gãy" mà không có lượt nào chạy sạch. Mức 2000 đạt điều kiện ở một trong hai lượt.

Ba điểm phải nói rõ về kết luận này:

- **Kết quả trong vùng 2000–2400 không đơn điệu:** 2200 gãy nhưng 2400 không. Mỗi mức trong vùng này chỉ chạy một lần (riêng 2000 chạy hai lần), nên không thể nói xác suất sụp ở từng mức là bao nhiêu.
- **Sụp rồi thì không tự hồi phục** trong phần còn lại của lượt chạy, và throughput khi đã sụp (khoảng 180–200 vòng/giây) thấp hơn throughput tốt nhất đạt được trước đó (236–254 vòng/giây). Xem chuỗi thời gian ở mục 6.2.
- **Tiêu chí "bắt đầu suy giảm" theo p95 hóa ra quá nhạy.** p95 của login ở 50 VU chỉ là 5 ms, nên ngưỡng 5 lần là 25 ms, và nó bị chạm ngay từ 950 VU (25 ms), khi hệ thống còn hoàn toàn khỏe. Điều kiện thứ hai (throughput mỗi VU giảm hơn 10%) chỉ bị chạm ở 2600 VU. Tôi không dùng tiêu chí p95 này để kết luận.

Trần throughput quan sát được là khoảng **1000–1200 request/giây** (200–236 vòng/giây giữ được trong 120 giây; 254 vòng/giây chỉ giữ được vài chục giây ở mức 2600 trước khi sụp).

### 6.2 Bước nào gãy trước

**Login gãy trước, checkout gãy thứ hai.** Search, detail và cart giữ được trung vị thấp, nhưng đuôi phân bố (p95, p99) của chúng cũng xấu đi rõ rệt khi hệ thống sụp.

Chuỗi thời gian của lượt 2600 VU, mỗi dòng 15 giây (lệnh: `python3 scripts/probe_timeseries.py results/do_diem_gay/pha3_vu2600`; output đầy đủ của bảy mức ở [`chuoi_thoi_gian.txt`](../results/do_diem_gay/chuoi_thoi_gian.txt)). "Sau kết nối" là `elapsed − Connect`. "SYN lại" là tỉ lệ mẫu login có `Connect` từ 900 ms trở lên.

| Giây | Vòng/giây | Login: trung vị | Login sau kết nối: trung vị / p95 | SYN lại | Search: trung vị / p95 / p99 | Cart: trung vị / p95 / p99 | Checkout: trung vị / p95 | Lời gọi ghi/giây |
|---|---|---|---|---|---|---|---|---|
| 30 | 184,1 | 2 | 2 / 13 | 0% | 1 / 10 / 16 | 1 / 5 / 7 | 4 / 12 | 3985 |
| 45 | 246,1 | 9 | 9 / 249 | 0% | 6 / 31 / 50 | 2 / 14 / 23 | 8 / 36 | 4883 |
| 60 | 253,3 | 291 | 290 / 595 | 0% | 20 / 48 / 60 | 8 / 20 / 28 | 22 / 48 | 5121 |
| 75 | 238,5 | 592 | 592 / 2000 | 0,8% | 22 / 123 / 194 | 9 / 55 / 77 | 30 / 161 | 5025 |
| 90 | 253,7 | 985 | 798 / 3474 | 19,7% | 9 / 162 / 267 | 8 / 96 / 115 | 29 / 248 | 5119 |
| 105 | 219,9 | 211 | 26 / 4232 | 27,9% | 1 / 16 / 1396 | 3 / 559 / 742 | 678 / 1810 | 4800 |
| 120 | 181,9 | 1067 | 30 / 4620 | 35,7% | 1 / 72 / 1600 | 2 / 582 / 902 | 1306 / 2464 | 4418 |
| 135 | 177,7 | 1075 | 36 / 4789 | 37,0% | 1 / 11 / 1988 | 1 / 542 / 931 | 1385 / 2667 | 4410 |
| 150 | 184,1 | 1137 | 29 / 5152 | 34,7% | 4 / 17 / 1705 | 9 / 420 / 838 | 935 / 2581 | 4698 |
| 165 | 196,3 | 2264 | 302 / 4857 | 31,8% | 9 / 96 / 2041 | 10 / 667 / 1011 | 1740 / 2658 | 4439 |

Diễn biến theo thứ tự thời gian:

1. **Giây 60–75: login chậm đi trước, và chưa có gói SYN nào phải gửi lại.** Trung vị login nhảy từ 9 lên 291 rồi 592 ms. Gần như toàn bộ là thời gian sau khi đã kết nối (290 và 592 ms); tỉ lệ mẫu có `Connect` từ 900 ms trở lên là 0% rồi 0,8%. Lúc này checkout vẫn 22–30 ms, search 20–22 ms.
2. **Giây 90: bắt đầu có gửi lại SYN.** 19,7% mẫu login mất từ 900 ms trở lên để mở kết nối. Việc này đến sau khi login đã chậm được 30 giây.
3. **Giây 105: checkout sụp.** Trung vị checkout nhảy từ 29 lên 678 ms rồi trên 1300 ms. Throughput tụt từ khoảng 250 xuống khoảng 180 vòng/giây và không lên lại.
4. **Sau khi checkout sụp, login tách thành hai nhóm.** Trung vị phần sau kết nối quay về 26–36 ms, nhưng p95 của nó ở mức 4,2–5,2 giây, và 28–37% mẫu phải gửi lại SYN.

**Search và cart lúc sụp (giây 105–165):**

| Bước | Trung vị | p95 | p99 |
|---|---|---|---|
| 02 search | 1–9 ms | 11–96 ms | 1396–2041 ms |
| 04 cart | 1–10 ms | 420–667 ms | 742–1011 ms |

- **Trung vị gần như không đổi**, nhưng khoảng 1% request tìm kiếm mất 1,4–2 giây, và 5% request thêm giỏ mất từ 0,4 giây trở lên.
- **Cart có p95 cao hơn search** dù cart không đụng tới DB. Tôi chưa giải thích được điều này.
- Vì vậy không thể nói ba bước này "không bị ảnh hưởng": phần lớn request của chúng vẫn nhanh, nhưng một phần nhỏ bị trễ hàng trăm tới hàng nghìn mili giây.

Thứ tự login trước, checkout sau lặp lại ở mọi mức gãy: p95 của login luôn lớn nhất (2339–5637 ms), p95 của checkout đứng thứ hai (839–3803 ms).

### 6.3 Vì sao

Phần này tách điều có bằng chứng khỏi điều mới là suy luận hoặc giả thuyết.

**Có bằng chứng: phần lớn thời gian chậm của login nằm sau khi kết nối đã mở, không nằm ở việc mở kết nối.**

Thời gian login trong giai đoạn giữ, tách theo cột `Connect`:

| VU (đợt) | Tổng thời gian login (giây) | Trong đó mở kết nối | Mẫu có `Connect` ≥ 900 ms | Trong các mẫu mở kết nối dưới 10 ms: sau kết nối trung vị / p95 | Số mẫu đó mất từ 1 giây trở lên |
|---|---|---|---|---|---|
| 1800 (pha2) | 139 | 2% | 0 / 21505 | 3 / 20 ms | 0 |
| 2000 (pha2) | 182 | 1% | 0 / 23938 | 4 / 25 ms | 0 |
| 2200 (pha3) | 11516 | 20% | 1691 / 25083 (6,7%) | 24 / 2412 ms | 2910 |
| 2400 (pha3) | 3496 | 0% | 0 / 28308 | 27 / 583 ms | 219 |
| 2600 (pha3) | 32302 | 34% | 5556 / 25581 (21,7%) | 272 / 4526 ms | 5191 |
| 2900 (pha1b) | 51464 | 48% | 9841 / 25254 (39,0%) | 241 / 6012 ms | 4503 |

- **Mở kết nối chiếm từ 0% tới 48% thời gian chậm của login, tùy mức.** Ở 2400 VU nó chiếm 0%: p95 login là 583 ms mà không mẫu nào phải gửi lại SYN.
- **Ngay cả những lần login mở kết nối tức thì cũng chậm.** Ở 2600 VU, 5191 mẫu mở kết nối dưới 10 ms vẫn mất từ 1 giây trở lên mới nhận được trả lời.
- **Gửi lại SYN là hệ quả đến sau** (mục 6.2, giây 90), không phải nguyên nhân ban đầu.

**Có bằng chứng: hàng chờ nhận kết nối của máy chủ có bị tràn, ở các mức đã sụp.**

Bộ đếm `ListenOverflows` và `TCPSynRetrans` của nhân Linux, lấy trước và sau mỗi mức:

| VU | Hàng chờ accept tràn (lần) | SYN phải gửi lại |
|---|---|---|
| 1650, 1800, 2000 (pha2) | 0 | 0–8 |
| 2200 | 2220 | 2185 |
| 2400 | 37 | 37 |
| 2600 | 13546 | 12714 |

Phân bố cột `Connect` của login trong giai đoạn giữ:

| VU (đợt) | < 10 ms | 10–899 ms | 900–1199 ms | 1200–2899 ms | 2900–3299 ms | 3300–4999 ms | ≥ 5000 ms (lỗi) |
|---|---|---|---|---|---|---|---|
| 1800 (pha2) | 21505 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2000 (pha2) | 23937 | 1 | 0 | 0 | 0 | 0 | 0 |
| 2200 (pha3) | 23392 | 0 | 1205 | 486 | 0 | 0 | 0 |
| 2600 (pha3) | 20020 | 5 | 2163 | 1790 | 1478 | 125 | 0 |
| 2900 (pha1b) | 15411 | 2 | 2889 | 2360 | 2411 | 1747 | 434 |

Gần như không có kết nối nào mất từ 10 tới 899 ms: một kết nối hoặc mở ngay, hoặc mất ít nhất khoảng 1 giây. Đây là dấu hiệu của gói SYN bị bỏ rồi gửi lại. Nhân Linux của máy này gửi lại SYN **mỗi giây một lần** (`net.ipv4.tcp_syn_linear_timeouts = 4`), nên các lần chậm dồn thành bốn cụm ở khoảng 1, 2, 3 và 4 giây: cột 900–1199 ms là cụm 1 giây, cột 1200–2899 ms là cụm 2 giây (1790 mẫu ở 2600 VU, 2360 mẫu ở 2900 VU), cột 2900–3299 ms là cụm 3 giây, cột 3300–4999 ms là cụm 4 giây. Kiểm lại từ `.jtl.gz` của ba lượt 2200, 2600 và 2900 VU: mọi lần mở kết nối từ 500 ms tới dưới 5 giây đều rơi vào đúng bốn khoảng 1000–1249, 2000–2249, 3000–3249 và 4000–4249 ms. 434 mẫu ở cột cuối chính là 434 lỗi hết thời gian chờ ở mục 2.4. Việc các mốc này đúng là do gửi lại SYN mới suy ra từ phân bố và từ bộ đếm; chưa có bắt gói tin để xác nhận.

**Có bằng chứng: checkout chạm trần ghi.**

- Checkout là bước duy nhất phải chờ một lệnh ghi SQLite xong mới trả lời. Ở baseline nó đã là bước chậm nhất (trung vị 12 ms so với 2–3 ms).
- Lời gọi ghi của `node` tăng đều theo tải tới 2000 VU rồi đi ngang ở khoảng 4600–5050 lần/giây, trùng với trần throughput.
- Khi đã sụp, số lời gọi ghi **giảm** (từ khoảng 5100 xuống 4400 lần/giây ở lượt 2600 VU) trong khi thời gian checkout tăng lên hàng giây.

**Suy luận, chưa kiểm chứng: request đầu tiên trên kết nối mới phải chờ được máy chủ nhận.**

Hai quan sát dẫn tới suy luận này:

- **Chỉ các bước mở kết nối mới chậm ở giai đoạn đầu.** Ở giây 60 của lượt 2600 VU, phần sau kết nối của login có trung vị 290 ms và của nhánh đăng nhập sai là 247 ms, trong khi search là 20 ms, cart 8 ms, checkout 22 ms. Login và đăng nhập sai là hai bước duy nhất mở kết nối TCP mới; cột `Connect` bằng 0 ở toàn bộ mẫu của bước 02–05.
- **Thời gian chờ tăng dần rồi mới tràn.** Trung vị phần sau kết nối đi 290 → 592 → 798 ms qua ba khoảng 15 giây liên tiếp, sau đó mới xuất hiện gửi lại SYN. Diễn biến này khớp với một hàng chờ dài dần cho tới khi đầy: kết nối đã được nhân Linux bắt tay xong (nên `Connect` gần 0) nhưng phải nằm chờ ứng dụng lấy ra.

Suy luận này gợi ý backend có một trần về tốc độ nhận kết nối mới, vào khoảng 240–250 kết nối/giây: lượt 2000 VU (200 kết nối/giây) chạy sạch, lượt 2400 VU (236 kết nối/giây) chập chờn và chỉ tràn 37 lần, lượt 2600 VU (246–254 kết nối/giây) tràn 13546 lần, bắt đầu sau khoảng 30 giây.

Hai điều khiến đây chưa phải kết luận:

- **Có một cách giải thích khác mà số liệu hiện có không loại trừ được.** Login và đăng nhập sai còn có chung một điểm nữa: cả hai đều truy vấn và ghi bảng `users`. Số liệu không phân biệt được "chậm vì là kết nối mới" với "chậm vì đụng tới bảng `users`".
- **Không quan sát được độ dài hàng chờ** hay việc luồng chính của `node` đang làm gì. Một lệnh định dùng để xem luồng chính đang chờ ở lời gọi hệ thống nào đã không được phép chạy.

Một phép thử phân biệt được hai cách giải thích, **chưa chạy**: chạy lại mức 2600 VU với "Same user on each iteration" bật, để login đi trên kết nối có sẵn. Nếu login hết chậm thì nguyên nhân là khâu nhận kết nối; nếu vẫn chậm thì nguyên nhân nằm ở bảng `users`.

**Chưa có bằng chứng: vì sao có trần đó khi CPU chưa đầy.**

CPU của luồng chính chỉ ở mức 40–45% trung bình và máy còn lõi rảnh. Các giả thuyết, chưa giả thuyết nào được kiểm chứng:

| Giả thuyết | Điều ủng hộ | Điều chưa có |
|---|---|---|
| Vòng lặp sự kiện bị chặn từng đợt ngắn bởi thao tác ghi SQLite | Trần throughput trùng với trần lời gọi ghi; CPU luồng chính có những giây lên 68–94%; lúc sụp, p99 của search và p95 của cart lên hàng trăm tới hàng nghìn ms trong khi trung vị vẫn 1–10 ms, đúng kiểu "phần lớn nhanh, thỉnh thoảng kẹt" | Chưa quan sát được luồng chính đang chờ gì |
| Ổ đĩa (SSD SATA) chậm đi theo từng đợt khi ghi đồng bộ dồn dập | Khi sụp, số lời gọi ghi giảm; iowait tăng theo tải | iowait chỉ là số liệu toàn máy; chưa đo thời gian của từng lệnh ghi |
| Nhiễu từ tiến trình khác, nhiệt độ CPU và chế độ nguồn | Lượt 2000 VU gãy khi có tiến trình khác chiếm trung bình 0,9 lõi (đỉnh 4,3 lõi), và chạy sạch khi không có; máy chạy ở chế độ nguồn cân bằng, nhiệt độ tới 97 °C (mục 3.4) | Lượt 2600 VU sụp dù tiến trình khác chỉ chiếm 0,19 lõi; chưa đo được CPU có bị hạ xung trong lúc chạy hay không |

### 6.4 Nhiễu ở lượt 2000 VU

Hai lượt 2000 VU có cùng cấu hình, cách nhau 16 phút:

| Lượt | CPU tiến trình khác TB / max (% một lõi) | Request/giây | p95 login (ms) | p95 checkout (ms) |
|---|---|---|---|---|
| pha1b (14:37) | 90 / 431 | 941,0 | 2563 | 839 |
| pha2 (14:53) | 13 / 44 | 997,2 | 25 | 19 |

Ở lượt đầu, 60 giây đầu của giai đoạn giữ hoàn toàn ổn (khoảng 200 vòng/giây, trung vị login 4–6 ms). Suy giảm bắt đầu ở giây 120, đúng lúc CPU của các tiến trình khác tăng vọt, và không hồi phục cho tới hết lượt. Tiến trình gây nhiễu không được xác định; trên máy lúc đó có môi trường làm việc đang mở.

Điều này cho thấy mức 2000 VU chạy được khi máy yên tĩnh nhưng không còn dư địa: một đợt nhiễu ngắn là đủ làm nó sụp.

## 7. Đề xuất tham số cho ba kịch bản

Đây là đề xuất để duyệt, chưa có plan nào được viết. Think-time giữ nguyên 1–3 giây ở mọi kịch bản.

| Kịch bản | Hình dạng tải | Thời lượng | Lý do |
|---|---|---|---|
| **Load** | Ramp-up 120 giây lên **1000 VU**, giữ 300 giây | 7 phút | Khoảng 500 request/giây, bằng 55% mức ổn định cao nhất (1800 VU). Ở 950 VU: 0 lỗi, p95 lớn nhất 29 ms |
| **Stress** | Bậc thang: 1000 → 1400 → 1800 → 2200 → 2600 → **3000 VU**. Mỗi bậc ramp 30 giây, giữ 90 giây | 12 phút | Ba bậc đầu nằm trong vùng ổn định, bậc 2200 ở mép, bậc 2600 và 3000 vượt điểm gãy. Mỗi bậc trùng một mức đã dò, nên so được với kết quả ở mục 2 |
| **Spike** | Nền **200 VU** chạy suốt. Ở giây 60 thêm 1600 VU trong 10 giây (tổng **1800**), giữ 60 giây, rồi về nền và quan sát 120 giây | Khoảng 4 phút | Đỉnh 1800 là mức cao nhất chạy sạch khi tăng tải từ từ trong 60 giây. Nếu spike gãy thì nguyên nhân là độ đột ngột, không phải mức tải |
| **Soak** | Ramp-up 120 giây lên **1500 VU**, giữ 15 phút | 17 phút | Khoảng 750 request/giây, bằng 83% mức ổn định cao nhất. Mức 1500 chạy ổn trong 120 giây cả khi có nhiễu |

- **Số tài khoản:** N = 3500 cho cả bốn kịch bản. Bậc cao nhất của Stress là 3000 thread, và số thread phải nhỏ hơn N. Dùng cùng một N để trạng thái DB giống nhau giữa các kịch bản.
- **Heap JMeter:** `-Xms2g -Xmx2g` cho Stress (ở 2900 thread, `java` dùng tối đa 2,5 GB RSS). Các kịch bản còn lại cũng dùng 2 GB để cấu hình máy sinh tải giống nhau.
- **Stress dựng bằng thành phần gốc:** một Thread Group 1000 thread và năm Thread Group 400 thread với Startup delay lệch nhau, cùng nạp một fragment. CSV ở chế độ "All threads" nên các nhóm rút tài khoản từ một hàng chung.
- **Spike dựng bằng hai Thread Group:** nhóm nền chạy suốt và nhóm đột biến có Startup delay 60 giây, ramp-up 10 giây, thời lượng 60 giây.

Điều kiện khi chạy chính thức, rút ra từ mục 3.4 và 6.4: để máy yên trong lúc chạy, cắm sạc, giữ nguyên hồ sơ nguồn `balanced` như đợt dò để kết quả so được, và cần ít nhất 6 GB RAM khả dụng trước lượt Stress.

## 8. Giới hạn và những điều chưa kiểm chứng

| Nội dung | Tình trạng |
|---|---|
| Login chậm vì là kết nối mới hay vì đụng tới bảng `users` | Chưa phân biệt được; phép thử phân biệt đã nêu ở mục 6.3 nhưng chưa chạy |
| Vì sao có trần khi CPU chưa đầy | Chưa xác định (mục 6.3) |
| Chế độ nguồn và hạ xung do nhiệt trong lúc dò | Chế độ nguồn chỉ đọc sau khi dò xong; số lần hạ xung trong đợt dò không biết (mục 3.4) |
| Vì sao cart có p95 cao hơn search lúc sụp | Chưa giải thích được (mục 6.2) |
| Xác suất sụp ở từng mức trong vùng 2000–2400 | Chưa biết; mỗi mức chỉ chạy một lần, riêng 2000 chạy hai lần |
| Hành vi khi giữ tải lâu hơn 120 giây | Chưa thử. Một mức chạy sạch trong 2 phút có thể vẫn sụp ở phút thứ 10 |
| Ảnh hưởng của nhiệt độ và hạ xung ở tải cao | Chưa đo; chỉ ghi được nhiệt độ lớn nhất (87–97 °C) |
| JMeter và backend tranh tài nguyên trên cùng một máy | Không loại trừ được nếu không có máy sinh tải riêng |
| Rò rỉ bộ nhớ của backend | Chưa kết luận; RSS tăng trong mọi lượt nhưng mỗi lượt chỉ dài 3 phút |
| Bộ đếm tràn hàng chờ accept ở các mức trước pha 2 | Không ghi (gồm lượt 2000 nhiễu và lượt 2900) |
| Điểm gãy với think-time khác hoặc danh mục sản phẩm lớn hơn | Không thuộc phạm vi; kết quả chỉ đúng cho think-time 1–3 giây và 205 sản phẩm |
| Thời gian mở kết nối quanh 1, 2, 3 và 4 giây là do gửi lại SYN | Suy ra từ phân bố, từ bộ đếm `TCPSynRetrans` và từ cấu hình gửi lại mỗi giây một lần của máy (`tcp_syn_linear_timeouts = 4`); chưa bắt gói tin để xác nhận. **Sửa ngày 02/12/2026:** dòng này trước đây ghi "quanh 1 giây và 3 giây". Câu đó sai: nó được viết theo kiến thức chung về lịch gửi lại tăng dần của TCP mà không kiểm `sysctl` của máy, và bỏ qua cột 1200–2899 ms trong chính bảng ở mục 6.3. Các con số trong báo cáo không đổi |

## 9. Trạng thái sau bước này

Backend đã tắt. File `data/users.csv` đang ở trạng thái đã commit (1000 dòng). Nếu đề xuất N = 3500 được duyệt, `users.csv` sẽ được sinh lại và commit ở bước viết plan Load.
