---
name: eshop-perf-test
description: Kiểm thử hiệu năng một nhóm endpoint của backend EShop bằng JMeter không plugin, theo quy trình của HW05 (khảo sát route và bug đã biết, sinh plan từ fragment, chạy qua run_scenario.sh, phân tích từ .jtl thô, so cặp A/B, viết báo cáo có mục giới hạn). Dùng khi người dùng muốn đo tải, tìm điểm gãy, hoặc so hai bản backend cho một workflow EShop.
---

# Kiểm thử hiệu năng một nhóm endpoint của EShop

Skill này đóng gói quy trình đã dùng trong repo `d1nhnguyen/HW05_23120031` cho workflow login → search → chi tiết → cart → checkout, để áp lại cho một nhóm endpoint khác. Nó **trỏ tới các script có sẵn trong repo; không viết lại chúng.** Chạy mọi lệnh từ gốc repo.

**Trạng thái:** skill được viết từ kinh nghiệm của một workflow. Nó **chưa được dùng thử** trên nhóm endpoint nào khác; xem `report/22_agent_skill.md`.

## Nguyên tắc không được phá

1. **Lượt đủ tải do người dùng tự bấm.** Bạn chuẩn bị plan, lệnh và báo cáo kế hoạch, rồi dừng và đưa lệnh. Bạn chỉ tự chạy lượt thử nhỏ (không quá 100 VU, 1–2 phút) và các lệnh đọc dữ liệu.
2. **Không sửa, không lọc, không cắt `.jtl`.** Ghi SHA-256 trước và sau khi phân tích. Kết quả xấu thì báo nguyên trạng, không tự chạy lại, không dùng `FORCE=1`.
3. **Không dùng percentile của HTML report để kết luận.** Nó chỉ tính trên 20 000 mẫu cuối của mỗi sampler. Mọi percentile tính lại từ `.jtl` thô theo cửa sổ khai báo.
4. **Ghi tiêu chí và dự đoán trước khi chạy,** commit trước lượt chạy. Sau khi có kết quả không sửa tiêu chí; nếu phải điều chỉnh thì ghi rõ là điều chỉnh sau khi nhìn dữ liệu.
5. **Mỗi con số trong báo cáo phải tính lại được** từ một file trong repo bằng một lệnh ghi trong báo cáo. Phán đoán thì ghi là phán đoán.
6. **Không tạo, không bình luận GitHub issue** trừ khi người dùng yêu cầu trong chính phiên đó.
7. **Không suy ra tác giả.** Nội dung người dùng dán sang mặc định là "AI soạn, sinh viên rà soát và duyệt"; chỉ ghi "sinh viên viết" khi người dùng nói rõ.

## Bước 1. Khảo sát nhóm endpoint và bug đã biết

- Hỏi người dùng nhóm endpoint và thứ tự gọi (workflow). Đọc `README.md` và `api_specification.md` của SUT để lấy yêu cầu (FR, SEC) liên quan.
- Đọc route trong `backend/server.js` của SUT: mỗi endpoint chạy những lệnh SQL nào, có ghi DB không, **có lệnh ghi nào không được chờ trước khi trả response không** (như `UPDATE users` trong login), có giữ trạng thái trong bộ nhớ tiến trình không.
- Gọi thử từng endpoint bằng `curl` trên backend vừa reset (`scripts/sut.sh reset`): trường hợp đúng, trường hợp lỗi, mã trả về, định dạng lỗi. Ghi lệnh và output thật. Mẫu: `report/01_khao_sat_endpoint.md`, `scripts/khao_sat/`.
- Liệt kê bug đã biết: `gh issue list -R d1nhnguyen/eshop-sut --state all --limit 200`, đọc nội dung các issue liên quan tới nhóm endpoint. Với mỗi bug, ghi nó ảnh hưởng gì tới thiết kế test (assertion nào bị vô hiệu, trạng thái nào tích lũy, dữ liệu nào phải reset). Mẫu: `bugs/da_biet.md`.
- Xác định dữ liệu test cần có và cách reset. Backend nạp lại seed mỗi lần khởi động; `scripts/seed.py` nạp tài khoản và sản phẩm. Nếu nhóm endpoint cần dữ liệu khác, mở rộng `seed.py` và kiểm bằng `scripts/verify_data.py`.

Kết quả của bước này: một báo cáo khảo sát, và bảng "đặc điểm ảnh hưởng tới thiết kế test" cho từng endpoint.

## Bước 2. Sinh test plan từ fragment

- Workflow nằm trong một file Test Fragment riêng, các plan nạp nó bằng Include Controller. Xem `test-plans/fragment_workflow.jmx` và `fragment_lockout.jmx` làm mẫu; tạo fragment mới cho nhóm endpoint mới, **không chép sampler vào từng plan.**
- Trong fragment: CSV Data Set (chế độ All threads), think-time Uniform Random 1–3 giây trước mỗi sampler, Response Assertion cho mã trả về **và** cho nội dung chứng tỏ request làm đúng việc (nhiều endpoint của EShop trả 200 cho cả request sai), Result Status Action Handler "Start Next Thread Loop".
- **Không dùng plugin.** Bậc thang và đột biến làm bằng nhiều Thread Group chuẩn với Startup delay. Mỗi plan một listener khác nhau.
- Đặt tên: `{MSSV}_{Kịch bản}_{YYYYMMDD}.jmx`, ngày là ngày chạy thật. Tham số đổi được qua `${__P(tên,mặc định)}` (xem plan Soak: `vu`, `ramp`, `duration`).
- Chứng minh hình dạng tải ở quy mô 1/20 trước: chạy plan thu nhỏ, rồi `python3 scripts/load_shape.py <jtl> --jmeter-log <log> --group "<tên>:<delay>:<ramp>:<duration>:<threads>" ...`.
- Chạy baseline 1 thread với View Results Tree, kiểm bằng `scripts/verify_baseline.py`.

## Bước 3. Dò điểm gãy và viết kế hoạch

- Dò bằng các lượt ngắn tăng dần (mẫu: `scripts/probe.sh`, `scripts/analyze_probe.py`, `report/04_do_diem_gay.md`). **Khai tiêu chí "suy giảm" và "gãy" bằng số trước khi dò,** và ghi rõ ngưỡng nào là tự đặt.
- Từ kết quả dò, chọn tham số cho Load (trong vùng ổn định), Stress (bậc thang qua điểm gãy), Spike (đỉnh trong vùng ổn định; thêm một lượt vượt ngưỡng nếu muốn đo hồi phục), Soak (10–15 phút ở mức ổn định).
- Viết báo cáo kế hoạch cho từng plan: câu hỏi cần trả lời, tham số và lý do, lệnh chạy, lệnh phân tích sẽ dùng, dự đoán kèm mức tin, và mục "chưa kiểm chứng". Commit trước khi người dùng chạy.

## Bước 4. Chạy

Lệnh cho người dùng (họ tự chạy lượt đủ tải):

```
REPORT_DIR=reports/<tên> MIN_AVAIL=6000 scripts/run_scenario.sh <tên plan> results/<tên> [-J...]
```

- `run_scenario.sh` tự reset, seed, ghi tài nguyên (`scripts/monitor.py`), và ghi `meta.json`. Nó **dừng nếu máy không cắm sạc** và dừng nếu file kết quả đã tồn tại.
- Để test một bản backend khác: `SUT_DIR=<thư mục>`; đường dẫn SUT và chế độ ghi của SQLite được ghi vào `meta.json`.
- Trước khi đưa lệnh, kiểm và báo cho người dùng: `ac_online` là 1, `epp` là `balance_performance`, backend đang tắt, không có JMeter nào chạy, nhiệt độ CPU gần mức của các lượt trước.
- **Giữ điều kiện giống nhau giữa các lượt cần so:** có hay không có phần mềm quay màn hình, cùng buổi, nghỉ giữa các lượt cho máy nguội. Ghi rõ điều kiện nào khác.
- Nhắc người dùng thời điểm chụp màn hình (JMeter và `htop` lọc `server.js` trong cùng khung hình), dựa vào trường `Active:` của dòng `summary +`.
- `.jtl` trên 95 MB: ghi SHA-256 của bản thô, commit bản `gzip -k -n -9`, đưa bản thô vào `.gitignore`.

## Bước 5. Phân tích từ `.jtl` thô

```
sha256sum results/<tên>.jtl
python3 scripts/load_shape.py results/<tên>.jtl --jmeter-log results/<tên>.jmeter.log --group ...
python3 scripts/analyze_run.py results/<tên> --series <giây> --window "<tên cửa sổ>:<từ>:<tới>" ...
```

- **Cửa sổ giữ tải:** bỏ ramp-up; một mẫu thuộc cửa sổ nếu nó bắt đầu trong đó. **Luôn ghi mốc thời gian** (dòng `Running the test!` hay mẫu đầu tiên của `.jtl`; hai mốc lệch khoảng 2 giây) và công thức percentile (nearest-rank hay nội suy). Cùng một bậc tải có thể cho p95 khác nhau vài lần tùy cửa sổ.
- Kiểm trước khi đọc thời gian phản hồi: hình dạng tải khớp thiết kế; quãng nghỉ thực tế giữa các mẫu đúng cấu hình (máy sinh tải không bị trễ); số bản ghi trong DB khớp số request thành công; `meta.json` (nguồn điện, hạ xung do nhiệt, tràn hàng chờ kết nối).
- Tách thời gian mở kết nối (`Connect`) khỏi phần còn lại trước khi quy nguyên nhân cho mạng.
- Nếu có video: cắt khung hình bằng `ffmpeg`, **mở xem từng ảnh trước khi đặt tên**, đối chiếu `Uptime` của `htop` với giây của test.

## Bước 6. Kiểm hợp lệ và so cặp A/B

Khi so hai lượt (hai bản backend, hoặc trước và sau một thay đổi):

```
python3 task3/so_baseline.py <tiền tố lượt A> <tiền tố lượt B> [--vu 1000] [--window 32:118]
```

- Script kiểm hợp lệ (cắm sạc, `epp`, CPU của tiến trình khác, số thread), kiểm hỏng (lỗi, số bản ghi, throughput), rồi so p95 từng endpoint theo hai chiều: chậm đi là cảnh báo hồi quy, nhanh lên là thông báo cải thiện. Mã thoát ghi trong docstring.
- **So ở mức tải xa điểm gãy.** Ở sát điểm gãy, hai lượt cùng code đã lệch nhau tới 7 lần (`report/21`, mục 4.2).
- **Hai lượt cần so thì chạy cùng phiên,** A trước B sau. Hai lượt cùng code chạy khác ngày lệch nhau tới 1,33 lần ở 1000 VU.
- Để kiểm một giả thuyết về nguyên nhân: viết tiêu chí bác bỏ bằng số và script áp tiêu chí **trước** khi chạy (mẫu: `report/19`, `task2/thi_nghiem_wal/danh_gia.py`), đổi đúng một thứ giữa hai lượt, lưu diff.
- `task3/do_lech_va_thu_quy_tac.py` đo độ lệch giữa các lượt cùng code; chạy lại nó khi có thêm lượt để xem ngưỡng còn đứng không.

## Bước 7. Báo cáo

Mỗi báo cáo kết quả có, theo thứ tự: tóm tắt trả lời thẳng câu hỏi đã đặt; lệnh đã chạy và file sinh ra kèm SHA-256; hình dạng tải; số liệu theo cửa sổ; đối chiếu bản ghi trong DB; tài nguyên và máy sinh tải; so với dự đoán ghi trước; ảnh; và **mục giới hạn**.

Các bẫy đọc sai đã gặp trong bài, phải tự kiểm trước khi kết luận:

| Bẫy | Đã xảy ra ở | Cách tránh |
|---|---|---|
| Percentile của HTML report chỉ tính trên 20 000 mẫu cuối | `report/09` mục 3.5 | Tính từ `.jtl` thô |
| Tỉ lệ lỗi gần 0 trong khi hệ thống đã sụp (request chậm vẫn trả 200) | `report/09`, `report/18` | Đánh giá bằng thời gian phản hồi và throughput |
| Chạy bằng pin | `report/12`, `report/13` | `run_scenario.sh` chặn; kiểm `meta.json` |
| Phần mềm quay màn hình, tiến trình khác | `report/20` mục 5 | Giữ giống nhau giữa các lượt cần so; đo CPU của tiến trình khác |
| Hạ xung vì nhiệt | `report/14`, `report/20` | Nghỉ giữa các lượt; ghi nhiệt độ lúc bắt đầu |
| Đợt nhiễu chu kỳ làm p95 của cửa sổ ngắn nhảy | `report/18` mục 3, `report/21` mục 4.1 | Cửa sổ đủ dài; ngưỡng rộng hơn độ lệch đã đo |
| Cùng một đại lượng, khác mốc và cửa sổ | `report/09` mục 4.0, `report/18` mục 7 | Ghi mốc và cửa sổ cạnh mỗi con số |
| Lấy giá trị đỉnh làm năng lực; viết giả thuyết thành khẳng định | `report/18` S2, S3 | Tách "đo được" khỏi "suy ra"; ghi mức chắc chắn |
| Lệnh ghi ẩn không lộ ra ở thời gian phản hồi | `report/18` S1 | Đọc route ở bước 1 |
| Viết theo kiến thức chung mà không kiểm cấu hình máy (chu kỳ gửi lại SYN) | `report/14`, `report/04` | Kiểm `sysctl` và dữ liệu của chính lượt chạy |
| Kết luận rò rỉ bộ nhớ từ hai điểm đo | `report/01` mục 4.3 | Có lượt đối chứng; theo dõi RSS theo thời gian và sau khi hết tải |
| Soạn bug mà không đối chiếu repo issue chung | `bugs/00_danh_sach.md` | Bước 1 |

## Khi nào dừng lại hỏi người dùng

- Trước mọi lượt đủ tải (đưa lệnh rồi dừng).
- Khi dữ liệu mới mâu thuẫn với một báo cáo đã có: nêu cả hai con số, cửa sổ và mốc; không tự chọn.
- Khi một hành động ra ngoài repo (issue, bình luận, đẩy ảnh).
