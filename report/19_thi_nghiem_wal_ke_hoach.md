# Thí nghiệm WAL: kế hoạch, tiêu chí bác bỏ và dự đoán

- **Trạng thái: hai lượt đủ tải đã chạy ngày 02/12/2026 (08:48 và 09:16); kết quả ở [báo cáo 20](20_thi_nghiem_wal_ket_qua.md).** File này được viết và commit trước khi chạy (commit `5f6c19a`), để tiêu chí và dự đoán không bị sửa theo kết quả. Từ dòng dưới trở đi nội dung được giữ nguyên như lúc đó.
- **Mục đích:** kiểm giả thuyết ở mục S1 của [báo cáo 18](18_task2_phan_tich_AI.md): hệ thống sụp ở 2600 VU vì chạm trần ghi của SQLite.
- **Ai làm gì:** phiên executor (Claude Code, session `bfeefbea-0d4e-4976-b89f-e5037f552cdf`) chuẩn bị bản vá, sửa script, chạy thử quy mô nhỏ, viết kế hoạch này và sẽ phân tích kết quả. **Hai lượt đủ tải do sinh viên tự chạy.**

## 1. Giả thuyết

**H:** ở 2600 VU, backend sụp vì số lệnh ghi SQLite cần làm mỗi giây vượt quá số lệnh ghi mà cấu hình mặc định (mỗi lệnh ghi một transaction có fsync) làm được.

Điều giả thuyết dự đoán: nếu bỏ fsync theo từng lệnh ghi (bật WAL và `synchronous = NORMAL`), giữ nguyên mọi thứ khác, thì bậc 2600 VU của cùng bài Stress không còn sụp.

Căn cứ đã có (báo cáo 18, mục 4):

- Mỗi vòng workflow có 2 lệnh ghi (một `UPDATE` ở login, một `INSERT` ở checkout): khoảng 440 lệnh/giây ở 2200 VU, khoảng 512 ở 2600 VU.
- Đo riêng trên ổ đĩa của máy: 438–497 lệnh ghi/giây với cấu hình mặc định, 12.400–22.100 với WAL + NORMAL.

Điều giả thuyết chưa giải thích được: ở bậc 2600 của lượt chính thức, backend vẫn trả khoảng 509 login và checkout mỗi giây trong 80 giây với p95 checkout 43 ms.

## 2. Thiết kế

Hai lượt, khác nhau ở **đúng một điều:** backend.

| | Lượt đối chứng | Lượt WAL |
|---|---|---|
| Backend | Bản gốc `eshop-sut-main` (commit `85af3ba`), không sửa | Bản sao `~/study/Homeworks/eshop-sut-wal`, áp [`backend_wal.patch`](../task2/thi_nghiem_wal/backend_wal.patch) |
| Test plan | `test-plans/23120031_Stress_20261201.jmx`, không sửa | Cùng file |
| Dữ liệu | Reset rồi seed 3500 tài khoản, 200 sản phẩm | Như đối chứng |
| File kết quả | `results/23120031_Stress_DoiChung_20261202.*` | `results/23120031_Stress_WAL_20261202.*` |
| HTML report | `reports/23120031_Stress_DoiChung_20261202/` | `reports/23120031_Stress_WAL_20261202/` |
| Điều kiện máy | Cắm sạc, power profile `balanced`, `epp` là `balance_performance`, **không** bật phần mềm quay màn hình (lượt Stress chính thức không có), không mở ứng dụng nặng | Như đối chứng |

Kết quả ngày 01/12 không bị ghi đè: tên khác, và `run_scenario.sh` dừng nếu file kết quả hoặc thư mục report đã tồn tại.

### 2.1 Bản vá

Thay đổi duy nhất so với backend gốc, trong `backend/database.js`, ngay sau khi mở kết nối:

```diff
--- a/backend/database.js
+++ b/backend/database.js
@@ -10,6 +10,18 @@
     }
 });
 
+// [Thí nghiệm WAL, HW05 23120031] Thay đổi duy nhất so với bản gốc: bật WAL và synchronous = NORMAL
+// ngay sau khi mở kết nối, rồi in lại hai giá trị đọc được để lượt chạy ghi nhận.
+db.serialize(() => {
+    db.run('PRAGMA journal_mode = WAL');
+    db.run('PRAGMA synchronous = NORMAL');
+    db.get('PRAGMA journal_mode', (e1, r1) => {
+        db.get('PRAGMA synchronous', (e2, r2) => {
+            console.log('PRAGMA journal_mode=' + (r1 && r1.journal_mode) + ' synchronous=' + (r2 && r2.synchronous));
+        });
+    });
+});
+
 function initDatabase() {
     db.serialize(() => {
         db.run('DROP TABLE IF EXISTS coupon_usage');
```

- **Hai lệnh `PRAGMA`** là thay đổi được yêu cầu.
- **Hai lệnh đọc lại và một dòng `console.log`** là phần thêm để kiểm chứng: `synchronous` là thuộc tính của từng kết nối, không đọc được từ ngoài tiến trình backend, nên cách duy nhất để ghi nhận giá trị thật là để backend tự in ra lúc khởi động. Chúng chạy một lần, trước khi có tải.
- `server.js`, `package.json` và `node_modules` của bản sao trùng với bản gốc (so bằng `diff -rq`). `eshop-sut-main` không bị đụng tới.

### 2.2 Thay đổi ở script

- [`scripts/run_scenario.sh`](../scripts/run_scenario.sh) nhận biến môi trường `SUT_DIR` (mặc định vẫn là `../../eshop-sut-main`, tức backend gốc) và ghi thêm vào `meta.json` hai trường: `sut_dir` và `sqlite`.
- [`scripts/sut_pragma.js`](../scripts/sut_pragma.js) đọc chế độ ghi sau khi backend đã khởi động và seed xong: `journal_mode` đọc từ chính file `database.sqlite` của backend qua một kết nối chỉ đọc; `synchronous_backend_log` lấy từ dòng backend tự in; `synchronous_lib_default` là giá trị một kết nối mới của cùng thư viện nhận khi không đặt gì (với backend gốc, đây là giá trị nó đang dùng); `wal_file` cho biết có file `database.sqlite-wal` hay không. Số của `synchronous`: 1 là NORMAL, 2 là FULL.
- [`task2/thi_nghiem_wal/danh_gia.py`](../task2/thi_nghiem_wal/danh_gia.py) áp tiêu chí ở mục 3 lên hai lượt. Nó được viết và commit trước khi chạy.

### 2.3 Chạy thử quy mô nhỏ (đã chạy, 02/12/2026, 08:23–08:31)

Plan Soak với `-Jvu=75 -Jramp=30 -Jduration=120`, một lượt trên mỗi backend. Kết quả ở `evidence/thi_nghiem_wal/thu_*`.

| Kiểm tra | Bản WAL (`thu_WAL_75VU`) | Backend gốc (`thu_goc_75VU`) |
|---|---|---|
| `sut_dir` trong `meta.json` | `…/eshop-sut-wal` | `…/eshop-sut-main` |
| `journal_mode` đọc từ file DB | **`wal`** | `delete` |
| `synchronous` backend tự in | **1 (NORMAL)** | không in (bản gốc không đặt `PRAGMA`) |
| `synchronous` mặc định của thư viện | 2 (FULL) | 2 (FULL) |
| Có file `database.sqlite-wal` | **Có** (4,1 MB sau lượt chạy) | Không |
| Reset và seed | Chạy được: 3500 tài khoản, 200 sản phẩm | Chạy được |
| Workflow đủ 5 bước | 820 / 797 / 783 / 767 / 756 mẫu ở bước 01–05, mọi mẫu mã 200 | Đủ 5 bước |
| Lỗi | 0 trên 4046 mẫu | 0 trên 4038 mẫu |
| Checkout thành công trong `.jtl` so với đơn trong DB | 756 = 756 | 754 = 754 |
| Nhánh đăng nhập sai | 40 lần 401, 83 lần 403, đều là kết quả mong đợi | Như bản WAL |

Một quan sát từ hai lượt thử, **chưa phải kết quả:** trung vị checkout là 3 ms ở bản WAL và 11 ms ở backend gốc; bốn bước còn lại như nhau (2–3 ms). Mỗi bên chỉ có một lượt 2 phút ở 75 VU.

## 3. Tiêu chí, ghi trước bằng số

Mọi con số tính bằng `danh_gia.py`, với **mốc `t = 0` là mẫu đầu tiên của `.jtl`** (cùng mốc với báo cáo 18) và percentile theo công thức nội suy của JMeter. Một mẫu thuộc cửa sổ hay thuộc một giây nếu nó bắt đầu trong đó.

**Định nghĩa "sụp":** có ít nhất 3 giây liên tiếp mà trung vị login của các request bắt đầu trong giây đó từ 1000 ms trở lên. Xét riêng cho bậc 2600 (`t` trong `[512, 600)`) và bậc 3000 (`t` trong `[600, 720)`).

Định nghĩa này được thử trên lượt Stress chính thức ngày 01/12 trước khi dùng: nó báo sụp từ `t = 594` (trung vị login 1549, 3086, 3606, 2570, 1550, 1378 ms ở sáu giây 594–599), đúng với mô tả ở báo cáo 18; và không báo sụp ở ba đợt chậm trước đó (`t` = 571–573, 581–585, 593), nơi trung vị cao nhất là 675 ms.

| Kết quả | Điều kiện | Kết luận |
|---|---|---|
| **Ủng hộ** | Đối chứng sụp ở bậc 2600 **và** WAL không sụp ở bậc 2600 **và** p95 login của WAL trong `[512, 592)` dưới 100 ms | Giả thuyết H được ủng hộ |
| **Ủng hộ một phần** | Đối chứng sụp ở bậc 2600; WAL không sụp ở bậc 2600, nhưng p95 login của WAL trong `[512, 592)` từ 100 ms trở lên | Trần ghi là một nguyên nhân của việc sụp, nhưng còn giới hạn khác đã lộ ra ở 2600 VU |
| **Bác bỏ** | Đối chứng sụp ở bậc 2600 **và** WAL cũng sụp ở bậc 2600 | Giả thuyết H bị bác bỏ: bỏ fsync theo từng lệnh ghi không ngăn được việc sụp |
| **Không kết luận được** | Đối chứng không sụp ở bậc 2600 | Thí nghiệm không kiểm được H ở 2600 VU |

Ba chỗ tôi chỉnh so với tiêu chí được đề xuất, và lý do:

- **Thêm định nghĩa "sụp" bằng số.** Tiêu chí đề xuất dùng chữ "sụp" mà chưa nói đo bằng gì; không có định nghĩa thì sau khi có kết quả sẽ phải tự chọn. Ngưỡng 1000 ms trùng với ngưỡng "gãy" đã dùng từ báo cáo 04; yêu cầu 3 giây liên tiếp để một đợt khựng ngắn (như lần 2 giây ở Soak 2000 VU) không bị tính là sụp.
- **Thêm mức "ủng hộ một phần".** Tiêu chí đề xuất không nói gì về trường hợp WAL không sụp nhưng p95 login vẫn cao. Ngưỡng 100 ms giữ nguyên như đề xuất; nó cũng là ngưỡng SLA mà AI đề xuất cho login, và lượt chính thức cho 42,7 ms ở bậc 2200.
- **Thêm một ghi nhận phụ, không phải kết luận:** nếu đối chứng không sụp ở bậc 2600 nhưng sụp ở bậc 3000, còn WAL không sụp ở bậc nào, thì đó là bằng chứng yếu hơn rằng WAL nâng giới hạn, nhưng **không** kiểm được H ở 2600 VU. Lý do có mục này: ở lượt chính thức, hệ thống chỉ sụp 6 giây trước khi bậc 2600 kết thúc, nên một lượt lặp lại hoàn toàn có thể sụp muộn hơn vài giây và rơi sang bậc 3000.

Báo cáo kết quả sẽ ghi thêm, không dùng để phân xử: p95 login và checkout của WAL ở bậc 3000; throughput từng bậc; số lỗi; CPU luồng chính của `node`; số lời gọi ghi mỗi giây; `iowait`; RSS; kích thước file `-wal`.

## 4. Dự đoán của Claude, ghi trước khi có kết quả

Đây là dự đoán của phiên executor. Chúng có thể sai; mục đích là để so với kết quả.

| Câu hỏi | Dự đoán | Mức tin | Cơ sở |
|---|---|---|---|
| Đối chứng có sụp ở bậc 2600 (trước `t = 600`) không? | Có | Khoảng 60% | Lượt chính thức sụp ở `t = 594`, chỉ 6 giây trước khi hết bậc. Đợt dò ở 2600 VU sụp sau khoảng 45 giây; Spike vượt ngưỡng quá tải sau 10–15 giây. Điểm sụp dao động nhiều giữa các lượt |
| Thí nghiệm có rơi vào "không kết luận được" không? | Có | Khoảng 40% | Phần bù của dòng trên |
| WAL có sụp ở bậc 2600 không? | Không | Khoảng 70% | Phép đo riêng cho thấy WAL bỏ được hai bậc độ lớn chi phí của mỗi lệnh ghi; ở lượt thử, trung vị checkout giảm từ 11 xuống 3 ms. Điều làm tôi không tin hơn: ở lượt chính thức, luồng chính của `node` chỉ dùng 46–48% một lõi khi quá tải và backend vẫn trả 509 lệnh ghi mỗi giây với checkout còn nhanh, tức có thể có một giới hạn khác chưa được nhận diện |
| p95 login của WAL trong `[512, 592)` có dưới 100 ms không? | Có | Khoảng 50% | Nếu trần ghi là nguyên nhân duy nhất thì p95 phải về gần mức của bậc 2200 (42,7 ms). Nhưng ở 2600 VU backend phải xử lý khoảng 1300 request/giây trên một luồng, cao hơn mọi mức từng chạy sạch |
| WAL có sụp ở bậc 3000 không? | Không | Khoảng 50% | Không có số liệu nào về backend này ở 1500 request/giây khi không bị trần ghi |
| Kết quả chung theo mục 3 | "Ủng hộ" hoặc "ủng hộ một phần" | Khoảng 40% (bằng 60% × 70%) | |
| | "Không kết luận được" | Khoảng 40% | |
| | "Bác bỏ" | Khoảng 20% | |

Nếu giả thuyết đúng, tôi còn chờ thấy ở lượt WAL: CPU luồng chính của `node` ở bậc 2600 cao hơn lượt đối chứng (vì làm được nhiều việc hơn), và `iowait` thấp hơn.

## 5. Giới hạn, biết trước

| Giới hạn | Hệ quả |
|---|---|
| Plan chỉ lên tới 3000 VU | Nếu WAL không sụp ở bậc nào thì **chưa biết điểm gãy mới ở đâu** |
| JMeter và backend cùng máy | Khi backend nhanh hơn, giới hạn kế tiếp có thể là chính máy sinh tải hoặc CPU chung, không phải backend |
| Mỗi điều kiện một lượt | Điểm sụp ở 2600 VU đã từng khác nhau giữa các lượt (45, 75–80 giây, 10–15 giây); một cặp lượt không loại được ngẫu nhiên |
| Thứ tự hai lượt | Lượt chạy sau gặp máy nóng hơn và hệ thống file ở trạng thái khác. Đối chứng chạy trước, WAL chạy sau, nên nếu có thiệt thì thiệt cho WAL |
| Bản vá đổi hai thứ cùng lúc | Không tách được phần của `journal_mode = WAL` với phần của `synchronous = NORMAL` |
| Bản vá đổi cả độ bền dữ liệu | Với WAL + NORMAL, vài transaction cuối có thể mất khi mất điện. Thí nghiệm chỉ trả lời câu hỏi về nguyên nhân sụp; nó không nói cấu hình này nên dùng cho hệ thống thật |
| WAL có chi phí riêng | File `-wal` lớn dần và được checkpoint định kỳ; có thể tạo ra các đợt khựng kiểu khác |
| Tiêu chí dùng mốc mẫu đầu tiên của `.jtl` | Lệch khoảng 2 giây so với mốc `Running the test!` của các báo cáo 08–17 |
| Nếu H được ủng hộ | Vẫn chưa giải thích vì sao login hỏng trước checkout (S3 của báo cáo 18) |

## 6. Lệnh chạy cho sinh viên

Mỗi lượt mất khoảng 13 phút (25 giây reset và seed, 720 giây tải, rồi sinh HTML report). Chạy cả hai trong cùng một buổi, **ngày 02/12/2026** (tên file mang ngày này; nếu chạy ngày khác thì báo lại để đổi tên trong kế hoạch trước khi chạy).

**Bước 0. Vào thư mục repo và kiểm điều kiện máy.** Cần thấy `1`, `balance_performance`, `balanced`, và nhiệt độ không quá 55 °C (lượt Stress chính thức bắt đầu ở 51 °C).

```
cd ~/study/Homeworks/HW05/HW05_23120031
cat /sys/class/power_supply/AC/online
cat /sys/devices/system/cpu/cpu0/cpufreq/energy_performance_preference
powerprofilesctl get
for z in /sys/class/thermal/thermal_zone*; do [ "$(cat $z/type)" = x86_pkg_temp ] && echo "$(( $(cat $z/temp) / 1000 )) °C"; done
```

Tắt phần mềm quay màn hình. Mở sẵn `htop` lọc theo `server.js` ở cửa sổ bên cạnh, như các lượt chính thức.

**Bước 1. Lượt đối chứng (backend gốc).**

```
REPORT_DIR=reports/23120031_Stress_DoiChung_20261202 MIN_AVAIL=6000 scripts/run_scenario.sh 23120031_Stress_20261201 results/23120031_Stress_DoiChung_20261202
```

Dòng thứ hai của output phải là `SUT: /home/npdinh/study/Homeworks/eshop-sut-main`, và dòng `SQLite:` phải có `"journal_mode":"delete"`.

**Bước 2. Chờ máy nguội.** Chờ ít nhất 10 phút, rồi chạy lại lệnh đọc nhiệt độ cho tới khi không quá 55 °C:

```
for z in /sys/class/thermal/thermal_zone*; do [ "$(cat $z/type)" = x86_pkg_temp ] && echo "$(( $(cat $z/temp) / 1000 )) °C"; done
```

**Bước 3. Lượt WAL (bản sao).**

```
SUT_DIR=$HOME/study/Homeworks/eshop-sut-wal REPORT_DIR=reports/23120031_Stress_WAL_20261202 MIN_AVAIL=6000 scripts/run_scenario.sh 23120031_Stress_20261201 results/23120031_Stress_WAL_20261202
```

Dòng `SUT:` phải là `…/eshop-sut-wal`, và dòng `SQLite:` phải có `"journal_mode":"wal"` và `"synchronous_backend_log":1`. Nếu không đúng, bấm Ctrl+C và báo lại; đừng chạy tiếp.

**Không dùng `FORCE=1` và không dùng `ALLOW_BATTERY=1`.** Nếu một lượt hỏng giữa chừng, đừng chạy lại đè lên: báo lại nguyên trạng.

### 6.1 Thời điểm chụp màn hình

Chụp cả terminal JMeter lẫn `htop` trong cùng khung hình. JMeter in một cặp dòng `summary +` và `summary =` mỗi 30 giây, vào giây 00 và 30 của đồng hồ máy. Dấu hiệu chắc nhất là trường `Active:` ở cuối dòng `summary +`; cột `in 00:MM:SS` của dòng `summary =` dùng để kiểm lại.

| Ảnh | Chụp khi | Lượt đối chứng, lưu thành | Lượt WAL, lưu thành |
|---|---|---|---|
| Bậc 5, đang giữ 2600 VU | Ngay sau dòng `summary +` **thứ hai** có `Active: 2602 Started: 2602`; dòng `summary =` lúc đó ghi `in 00:09:xx` (bậc 5 giữ tải từ 08:30 tới 10:00 của test) | `evidence/thi_nghiem_wal/doichung_bac5_2600VU.png` | `evidence/thi_nghiem_wal/wal_bac5_2600VU.png` |
| Bậc 6, đang giữ 3000 VU | Ngay sau dòng `summary +` **thứ hai** có `Active: 3002 Started: 3002`; dòng `summary =` lúc đó ghi `in 00:11:xx` (bậc 6 giữ tải từ 10:30 tới 12:00 của test) | `evidence/thi_nghiem_wal/doichung_bac6_3000VU.png` | `evidence/thi_nghiem_wal/wal_bac6_3000VU.png` |
| Sau khi xong | Khi hiện dòng `xong`, nội dung `meta.json` còn trên màn hình | `evidence/thi_nghiem_wal/doichung_sau_khi_xong.png` | `evidence/thi_nghiem_wal/wal_sau_khi_xong.png` |

Hai ảnh bậc 5 và bậc 6 của lượt đối chứng cũng bù cho việc lượt Stress chính thức ngày 01/12 không có ảnh lúc đang giữ tải ở hai bậc này (ảnh gần nhất của lượt đó là "vừa hết bậc 5"). Khi dùng, phải ghi rõ **ảnh thuộc lượt đối chứng ngày 02/12**, không phải lượt chính thức.

### 6.2 Sau khi chạy

Báo lại là đã chạy xong. Phiên executor sẽ chạy:

```
python3 task2/thi_nghiem_wal/danh_gia.py results/23120031_Stress_DoiChung_20261202 results/23120031_Stress_WAL_20261202
```

rồi `load_shape.py` và `analyze_run.py` như với lượt Stress chính thức, và viết báo cáo kết quả so với mục 3 và mục 4. Không sửa, không lọc, không cắt `.jtl`.
