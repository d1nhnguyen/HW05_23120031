# Hardware report

Cấu hình máy dùng để chạy cả JMeter lẫn backend EShop (cùng một máy). Mọi giá trị trong bảng được đọc từ máy bằng lệnh ghi ở cột bên phải, vào lúc 12:09 ngày 30/11/2026 (giờ Việt Nam).

## Ảnh screenfetch

![screenfetch trên máy home](../evidence/hardware/screenfetch.png)

File: [`evidence/hardware/screenfetch.png`](../evidence/hardware/screenfetch.png)

## Phần cứng

| Thông số | Giá trị | Lệnh |
|---|---|---|
| Hostname | `home` | `hostname` |
| Hãng, dòng máy | Dell Inc. Latitude 3520 | `cat /sys/class/dmi/id/sys_vendor /sys/class/dmi/id/product_name` |
| CPU | 11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz | `lscpu` (Model name) |
| Kiến trúc | x86_64 | `lscpu` (Architecture) |
| Số lõi vật lý | 4 (1 socket × 4 lõi) | `lscpu` (Socket(s), Core(s) per socket) |
| Số luồng (CPU logic) | 8 (2 luồng mỗi lõi) | `lscpu` (CPU(s), Thread(s) per core), `nproc` |
| Xung nhịp | tối thiểu 400 MHz, tối đa 4200 MHz | `lscpu` (CPU min MHz, CPU max MHz) |
| Cache L3 | 8 MiB | `lscpu` (L3 cache) |
| RAM | 16105676 kB (`free -h` hiển thị 15Gi) | `grep MemTotal /proc/meminfo`, `free -h` |
| Swap | 0B (không có swap) | `free -h` |
| Ổ đĩa 1 | WD Green 2.5 480GB, SSD SATA, 447.1G | `lsblk -d -o NAME,MODEL,SIZE,ROTA,TYPE,TRAN` (sda, ROTA=0) |
| Ổ đĩa 2 | BC711 NVMe SK hynix 256GB, SSD NVMe, 238.5G | `lsblk -d -o NAME,MODEL,SIZE,ROTA,TYPE,TRAN` (nvme0n1, ROTA=0) |
| Phân vùng chứa SUT và kết quả test | `/dev/sda3`, ext4, 117G, đã dùng 99G, còn 13G (90%) | `df -hT <thư mục backend của SUT>` |
| GPU | Intel TigerLake-LP GT2 [Iris Xe Graphics] | `lspci \| grep -i vga` |

## Phần mềm

| Thông số | Giá trị | Lệnh |
|---|---|---|
| Hệ điều hành | Ubuntu 24.04.5 LTS | `grep PRETTY_NAME /etc/os-release` |
| Kernel | Linux 7.0.0-44-generic x86_64 | `uname -srm` |
| Java | OpenJDK 21.0.13.1 (64-Bit Server VM, build 21.0.13.1+2-1-24.04.1-Ubuntu) | `java -version` |
| Node.js | v22.23.4 | `node -v` |
| npm | 10.9.9 | `npm -v` |
| Apache JMeter | 5.6.3 | `jmeter --version` |
| Express (backend SUT) | 5.2.1 | `node -p "require('<backend>/node_modules/express/package.json').version"` |
| sqlite3 (backend SUT) | 6.0.1 | `node -p "require('<backend>/node_modules/sqlite3/package.json').version"` |

## Ghi chú khi đọc kết quả test

- JMeter và backend chạy chung máy nên tranh nhau 8 luồng CPU và RAM.
- Lúc thu thập, RAM đang dùng 11Gi, còn khả dụng 3.9Gi (`free -h`, cột available). Con số này thay đổi theo ứng dụng đang mở; mức RAM thực tế của từng lần chạy xem ở ảnh htop của lần chạy đó.
- Máy không có swap: nếu hết RAM, tiến trình sẽ bị hệ điều hành kết thúc thay vì chậm dần.
- Ảnh screenfetch ghi RAM tổng 15728MiB, khớp với 16105676 kB trong bảng (16105676 / 1024 = 15728). Ảnh ghi đĩa 99G / 118G, còn `df -h` ghi 117G; hai công cụ làm tròn khác nhau.
