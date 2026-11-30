# Dò điểm gãy của backend

Bước này chạy workflow đã commit ở các mức tải tăng dần để tìm điểm gãy và chọn tham số cho Load, Stress, Spike. Ba plan đó chưa được viết.

- **Thời gian chạy:** 14:07–15:14 ngày 30/11/2026, 19 lượt, trên máy mô tả ở [00_hardware.md](00_hardware.md). JMeter và backend chạy chung máy.
- **Kết luận ngắn:** backend chạy ổn tới 1800 người dùng ảo (khoảng 900 request/giây). Từ 2000 tới 2400 là vùng không ổn định: có lượt chạy sạch, có lượt sụp. Từ 2600 trở lên lượt nào cũng sụp. Login là bước gãy trước, checkout gãy sau.
- **Điều chưa kết luận được:** vì sao backend ngừng nhận kết nối kịp trong khi CPU của nó chưa đầy (mục 6.3).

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
| Ổn định | tới 1800 | tới khoảng 900 | 14 lượt, 0 lỗi, p95 lớn nhất 42 ms. Hai lượt (1500 và 1650) vẫn ổn dù có tiến trình khác chiếm trung bình 0,75–0,93 lõi |
| Không ổn định | 2000–2400 | khoảng 940–1180 | 2000: một lượt sạch, một lượt gãy. 2200: gãy. 2400: không gãy nhưng p95 login 583 ms |
| Gãy | từ 2600 | khoảng 1030–1090 | 2600 và 2900 đều sụp trong vòng 45 giây đầu của giai đoạn giữ |

**Điểm gãy theo tiêu chí đã chốt là 2200 VU:** đây là mức thấp nhất đạt điều kiện "gãy" mà không có lượt nào chạy sạch. Mức 2000 đạt điều kiện ở một trong hai lượt.

Ba điểm phải nói rõ về kết luận này:

- **Kết quả trong vùng 2000–2400 không đơn điệu:** 2200 gãy nhưng 2400 không. Mỗi mức trong vùng này chỉ chạy một lần (riêng 2000 chạy hai lần), nên không thể nói xác suất sụp ở từng mức là bao nhiêu.
- **Sụp rồi thì không tự hồi phục** trong phần còn lại của lượt chạy, và throughput khi đã sụp (khoảng 180–200 vòng/giây) thấp hơn throughput tốt nhất đạt được trước đó (236–254 vòng/giây). Xem chuỗi thời gian ở mục 6.2.
- **Tiêu chí "bắt đầu suy giảm" theo p95 hóa ra quá nhạy.** p95 của login ở 50 VU chỉ là 5 ms, nên ngưỡng 5 lần là 25 ms, và nó bị chạm ngay từ 950 VU (25 ms), khi hệ thống còn hoàn toàn khỏe. Điều kiện thứ hai (throughput mỗi VU giảm hơn 10%) chỉ bị chạm ở 2600 VU. Tôi không dùng tiêu chí p95 này để kết luận.

Trần throughput quan sát được là khoảng **1000–1200 request/giây** (200–236 vòng/giây giữ được trong 120 giây; 254 vòng/giây chỉ giữ được vài chục giây ở mức 2600 trước khi sụp).

### 6.2 Bước nào gãy trước

**Login gãy trước, checkout gãy thứ hai; ba bước còn lại gần như không bị ảnh hưởng ở trung vị.**

Chuỗi thời gian của lượt 2600 VU, mỗi dòng 15 giây (lệnh: `python3 scripts/probe_timeseries.py results/do_diem_gay/pha3_vu2600`; output đầy đủ của bảy mức ở [`chuoi_thoi_gian.txt`](../results/do_diem_gay/chuoi_thoi_gian.txt)):

| Giây | Vòng/giây | Trung vị login (ms) | Trung vị search (ms) | Trung vị cart (ms) | Trung vị checkout (ms) | p95 checkout (ms) | Lời gọi ghi/giây |
|---|---|---|---|---|---|---|---|
| 30 | 184,1 | 2 | 1 | 1 | 4 | 12 | 3985 |
| 45 | 246,1 | 9 | 6 | 2 | 8 | 36 | 4883 |
| 60 | 253,3 | 291 | 20 | 8 | 22 | 48 | 5121 |
| 75 | 238,5 | 592 | 22 | 9 | 30 | 161 | 5025 |
| 90 | 253,7 | 985 | 9 | 8 | 29 | 248 | 5119 |
| 105 | 219,9 | 211 | 1 | 3 | 678 | 1810 | 4800 |
| 120 | 181,9 | 1067 | 1 | 2 | 1306 | 2464 | 4418 |
| 135 | 177,7 | 1075 | 1 | 1 | 1385 | 2667 | 4410 |
| 165 | 196,3 | 2264 | 9 | 10 | 1740 | 2658 | 4439 |

- **Giây 60:** trung vị login nhảy từ 9 lên 291 ms trong khi checkout vẫn 22 ms. Login gãy trước.
- **Giây 105:** trung vị checkout nhảy từ 29 lên 678 ms. Từ đây throughput tụt từ khoảng 250 xuống khoảng 180 vòng/giây và không lên lại.
- **Search và cart** giữ trung vị 1–10 ms suốt giai đoạn sụp.

Thứ tự này lặp lại ở mọi mức gãy: p95 của login luôn lớn nhất (2339–5637 ms), p95 của checkout đứng thứ hai (839–3803 ms).

### 6.3 Vì sao

Phần này tách điều có bằng chứng khỏi điều mới là giả thuyết.

**Có bằng chứng: login chậm vì khâu nhận kết nối mới, không phải vì logic đăng nhập.**

- **Login là bước duy nhất mở kết nối TCP.** Mỗi vòng là một người dùng mới với kết nối mới; các bước 02–05 dùng lại kết nối đó. Trong `.jtl`, cột `Connect` bằng 0 ở toàn bộ mẫu của bước 02–05 (ví dụ 0 trên 136768 mẫu ở 2600 VU).
- **Nhánh đăng nhập sai chậm y như login đúng.** Nó đi qua một nhánh mã khác (không tạo token, trả 401/403) nhưng cũng mở kết nối mới mỗi vòng. p95 của nó bám sát p95 của login ở mọi mức gãy: 2585 so với 2563 ms, 2794 so với 2339 ms, 4704 so với 4350 ms, 6691 so với 5637 ms.
- **Hàng chờ nhận kết nối của máy chủ bị tràn**, theo bộ đếm của nhân Linux lấy trước và sau mỗi mức:

  | VU | Hàng chờ accept tràn (lần) | SYN phải gửi lại |
  |---|---|---|
  | 1650, 1800, 2000 (pha2) | 0 | 0–8 |
  | 2200 | 2220 | 2185 |
  | 2400 | 37 | 37 |
  | 2600 | 13546 | 12714 |

- **Thời gian mở kết nối dồn quanh các mốc gửi lại SYN.** Phân bố cột `Connect` của login trong giai đoạn giữ:

  | VU (đợt) | < 10 ms | 900–1199 ms | 1200–2899 ms | 2900–3299 ms | 3300–4999 ms | ≥ 5000 ms (lỗi) |
  |---|---|---|---|---|---|---|
  | 1800 (pha2) | 21505 | 0 | 0 | 0 | 0 | 0 |
  | 2000 (pha2) | 23937 | 0 | 0 | 0 | 0 | 0 |
  | 2200 (pha3) | 23392 | 1205 | 486 | 0 | 0 | 0 |
  | 2600 (pha3) | 20020 | 2163 | 1790 | 1478 | 125 | 0 |
  | 2900 (pha1b) | 15411 | 2889 | 2360 | 2411 | 1747 | 434 |

  Gần như không có kết nối nào mất từ 10 tới 899 ms: một kết nối hoặc mở ngay, hoặc mất ít nhất khoảng 1 giây. Đó là dấu hiệu của gói SYN bị bỏ và được gửi lại sau 1 giây rồi 3 giây. 434 mẫu ở cột cuối chính là 434 lỗi hết thời gian chờ ở mục 2.4.

- **Kết nối mở được rồi vẫn phải chờ.** Phần thời gian còn lại của login sau khi đã kết nối (`elapsed − Connect`) có p95 là 4342 ms ở 2600 VU, so với 20 ms ở 1800 VU. Trong lúc đó các bước trên kết nối có sẵn có trung vị 1–10 ms.

**Có bằng chứng: checkout chạm trần ghi.**

- Checkout là bước duy nhất phải chờ một lệnh ghi SQLite xong mới trả lời. Ở baseline nó đã là bước chậm nhất (trung vị 12 ms so với 2–3 ms).
- Lời gọi ghi của `node` tăng đều theo tải tới 2000 VU rồi đi ngang ở khoảng 4600–5050 lần/giây, trùng với trần throughput.
- Khi đã sụp, số lời gọi ghi **giảm** (từ khoảng 5100 xuống 4400 lần/giây ở lượt 2600 VU) trong khi thời gian checkout tăng lên hàng giây.

**Chưa có bằng chứng: vì sao backend không nhận kết nối kịp khi CPU chưa đầy.**

CPU của luồng chính chỉ ở mức 40–45% trung bình, máy còn lõi rảnh, và các request trên kết nối có sẵn vẫn được trả lời trong vài mili giây. Các giả thuyết, chưa giả thuyết nào được kiểm chứng:

| Giả thuyết | Điều ủng hộ | Điều chưa có |
|---|---|---|
| Vòng lặp sự kiện bị chặn từng đợt ngắn bởi thao tác ghi SQLite | Trần throughput trùng với trần lời gọi ghi; CPU luồng chính có những giây lên 68–94% | Chưa quan sát được luồng chính đang chờ gì |
| Ổ đĩa (SSD SATA) chậm đi theo từng đợt khi ghi đồng bộ dồn dập | Khi sụp, số lời gọi ghi giảm; iowait tăng theo tải | iowait chỉ là số liệu toàn máy; chưa đo thời gian của từng lệnh ghi |
| Nhiễu từ tiến trình khác và nhiệt độ CPU | Lượt 2000 VU gãy khi có tiến trình khác chiếm trung bình 0,9 lõi (đỉnh 4,3 lõi), và chạy sạch khi không có | Lượt 2600 VU sụp dù tiến trình khác chỉ chiếm 0,19 lõi; nhiễu không giải thích được mọi trường hợp |

Một lệnh định dùng để xem luồng chính của `node` đang chờ ở lời gọi hệ thống nào đã không được phép chạy, nên hướng kiểm chứng đó không được thực hiện.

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

Điều kiện khi chạy chính thức, rút ra từ mục 6.4: để máy yên trong lúc chạy và cần ít nhất 6 GB RAM khả dụng trước lượt Stress.

## 8. Giới hạn và những điều chưa kiểm chứng

| Nội dung | Tình trạng |
|---|---|
| Nguyên nhân gốc của việc không nhận kết nối kịp | Chưa xác định (mục 6.3) |
| Xác suất sụp ở từng mức trong vùng 2000–2400 | Chưa biết; mỗi mức chỉ chạy một lần, riêng 2000 chạy hai lần |
| Hành vi khi giữ tải lâu hơn 120 giây | Chưa thử. Một mức chạy sạch trong 2 phút có thể vẫn sụp ở phút thứ 10 |
| Ảnh hưởng của nhiệt độ và hạ xung ở tải cao | Chưa đo; chỉ ghi được nhiệt độ lớn nhất (87–97 °C) |
| JMeter và backend tranh tài nguyên trên cùng một máy | Không loại trừ được nếu không có máy sinh tải riêng |
| Rò rỉ bộ nhớ của backend | Chưa kết luận; RSS tăng trong mọi lượt nhưng mỗi lượt chỉ dài 3 phút |
| Bộ đếm tràn hàng chờ accept ở các mức trước pha 2 | Không ghi (gồm lượt 2000 nhiễu và lượt 2900) |
| Điểm gãy với think-time khác hoặc danh mục sản phẩm lớn hơn | Không thuộc phạm vi; kết quả chỉ đúng cho think-time 1–3 giây và 205 sản phẩm |
| Thời gian mở kết nối quanh 1 giây và 3 giây là do gửi lại SYN | Suy ra từ phân bố và từ bộ đếm `TCPSynRetrans`; chưa bắt gói tin để xác nhận |

## 9. Trạng thái sau bước này

Backend đã tắt. File `data/users.csv` đang ở trạng thái đã commit (1000 dòng). Nếu đề xuất N = 3500 được duyệt, `users.csv` sẽ được sinh lại và commit ở bước viết plan Load.
