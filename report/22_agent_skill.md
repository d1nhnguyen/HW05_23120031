# Agent Skill: kiểm thử hiệu năng cho một nhóm endpoint của EShop

- **File:** [`.claude/skills/eshop-perf-test/SKILL.md`](../.claude/skills/eshop-perf-test/SKILL.md), 114 dòng.
- **Trạng thái: CHƯA CHẠY THỬ.** Skill chưa được dùng trên nhóm endpoint nào, kể cả nhóm của bài này (nó được viết sau khi bài đã làm xong, từ chính quy trình của bài). **Không có video demo.**
- **Ai viết:** phiên executor (Claude Code, session `bfeefbea-0d4e-4976-b89f-e5037f552cdf`) soạn theo prompt do phiên AI rà soát soạn và sinh viên duyệt.

## 1. Skill làm gì

Nó đóng gói quy trình đã dùng cho workflow login → search → chi tiết → cart → checkout thành bảy bước, để áp lại cho một nhóm endpoint bất kỳ của backend EShop:

| Bước | Nội dung | Script và mẫu có sẵn mà skill trỏ tới |
|---|---|---|
| 1 | Khảo sát route trong `server.js` và bug đã biết trên `d1nhnguyen/eshop-sut`; ghi mỗi bug ảnh hưởng gì tới thiết kế test | `scripts/sut.sh`, `scripts/seed.py`, `scripts/verify_data.py`; mẫu `report/01`, `bugs/da_biet.md` |
| 2 | Sinh plan JMeter từ Test Fragment, không plugin, đặt tên `{MSSV}_{Kịch bản}_{YYYYMMDD}`; chứng minh hình dạng tải ở quy mô 1/20 | `test-plans/fragment_*.jmx`, `scripts/load_shape.py`, `scripts/verify_baseline.py` |
| 3 | Dò điểm gãy với tiêu chí khai trước bằng số; viết kế hoạch và dự đoán, commit trước khi chạy | `scripts/probe.sh`, `scripts/analyze_probe.py`; mẫu `report/04` |
| 4 | Chạy qua `run_scenario.sh` với kiểm tra điều kiện (cắm sạc, không ghi đè, chọn SUT qua `SUT_DIR`) | `scripts/run_scenario.sh`, `scripts/monitor.py`, `scripts/sut_pragma.js` |
| 5 | Phân tích từ `.jtl` thô theo cửa sổ giữ tải; không dùng percentile của HTML report | `scripts/analyze_run.py`, `scripts/load_shape.py` |
| 6 | Kiểm hợp lệ và so cặp A/B theo hai chiều (hồi quy, cải thiện) | `task3/so_baseline.py`, `task3/do_lech_va_thu_quy_tac.py`; mẫu `report/19`, `task2/thi_nghiem_wal/danh_gia.py` |
| 7 | Viết báo cáo có mục giới hạn, tự kiểm 12 bẫy đọc sai đã gặp trong bài | Bảng bẫy trong `SKILL.md`, mỗi dòng dẫn tới báo cáo nơi nó xảy ra |

Skill không chứa mã mới: mọi script nó gọi đã có trong repo và đã chạy trong bài. Khi viết skill, phiên executor đã kiểm rằng 17 đường dẫn file mà skill trỏ tới đều tồn tại.

Bảy nguyên tắc đặt ở đầu skill, rút từ những việc đã xảy ra trong bài:

- **Lượt đủ tải do người dùng tự bấm;** skill chỉ tự chạy lượt thử nhỏ.
- Không sửa, lọc hay cắt `.jtl`; kết quả xấu thì báo nguyên trạng.
- Không dùng percentile của HTML report để kết luận.
- Ghi tiêu chí và dự đoán trước khi chạy.
- Mỗi con số phải tính lại được từ một file trong repo.
- Không tạo hay bình luận GitHub issue nếu người dùng không yêu cầu trong phiên đó.
- Không suy ra tác giả của nội dung người dùng dán sang.

## 2. Cách gọi

Trong Claude Code, mở phiên ở gốc repo này (nơi có thư mục `.claude/skills/`). Skill được nạp khi yêu cầu khớp phần mô tả của nó, hoặc gọi thẳng:

```
/eshop-perf-test
```

rồi nêu nhóm endpoint, ví dụ: "kiểm thử hiệu năng cho nhóm quản lý đơn hàng: `GET /api/orders/my-orders`, `GET /api/orders/:id`, `PUT /api/orders/:id/cancel`".

Điều kiện để skill chạy được: mã nguồn SUT ở `../../eshop-sut-main` (hoặc đặt `SUT_DIR`), JMeter 5.6.3, Node, Python 3, và `gh` đã đăng nhập để đọc danh sách issue.

## 3. Chưa kiểm

| Nội dung | Tình trạng |
|---|---|
| Skill có được Claude Code nạp đúng từ đường dẫn này không | **Có, ở mức được liệt kê:** ngày 02/12/2026 phiên executor thấy `eshop-perf-test` xuất hiện trong danh sách skill khả dụng của phiên, kèm đúng phần mô tả. Skill **chưa được gọi** lần nào |
| Skill có dẫn tới kết quả đúng trên một nhóm endpoint khác không | **Chưa dùng thử trên nhóm endpoint nào** |
| Các bước 2 và 3 cho endpoint không thuộc workflow của bài | Chưa thử. `seed.py`, các file CSV và hai fragment hiện chỉ phục vụ workflow login → checkout; nhóm endpoint khác cần fragment và dữ liệu mới, skill chỉ nói phải làm, không làm sẵn |
| Video demo skill | **Không có** |
| Đánh giá của người dùng về skill | Chưa có |

## 4. Giới hạn biết trước

- Skill tổng quát hóa từ **một** workflow. Các ngưỡng và con số nó nhắc (lệch 1,33 lần ở 1000 VU, 7 lần sát điểm gãy) là của workflow đó, trên một máy.
- Nó giả định cấu trúc repo này (`scripts/`, `test-plans/`, `task3/`). Dùng ở repo khác thì phải chép các script theo.
- Nó dài 114 dòng và bảng bẫy dẫn tới các báo cáo của bài; nếu các báo cáo đó không có mặt thì các dẫn chiếu mất tác dụng.
