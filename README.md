# HW05 – Performance Testing (23120031)

Kiểm thử hiệu năng backend API của EShop ([ttbhanh/eshop-sut](https://github.com/ttbhanh/eshop-sut)) bằng **Apache JMeter**.

## Workflow được phân công (lựa chọn 1)

Đăng nhập → tìm kiếm sản phẩm → xem chi tiết → thêm vào giỏ → đặt hàng

| Nhóm endpoint | Endpoint |
|---|---|
| Auth-heavy | `POST /api/login` |
| Read-heavy | `GET /api/products?search=`, `GET /api/products/:id` |
| Transactional | `POST /api/cart`, `POST /api/checkout` |

Backend chạy tại `http://localhost:3000`.

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `test-plans/` | 3 test plan: `23120031_Load_YYYYMMDD.jmx`, `23120031_Stress_YYYYMMDD.jmx`, `23120031_Spike_YYYYMMDD.jmx` |
| `data/` | File CSV đầu vào (tài khoản, từ khóa tìm kiếm, sản phẩm, thông tin đặt hàng) |
| `results/` | Log thô `.jtl` của từng lần chạy |
| `reports/` | Thư mục HTML report của từng kịch bản |
| `evidence/screenshots/` | Ảnh chụp JMeter + resource monitor của từng lần chạy |
| `evidence/hardware/` | Ảnh screenfetch và bảng cấu hình máy |
| `report/` | Báo cáo chính, AI Critique (Markdown + PDF) |
| `ai/` | AI Audit Report và log tương tác AI |
| `bugs/` | Bug report và ảnh chụp GitHub Issues |
| `scripts/` | Script bật/reset SUT, reset lockout, chạy JMeter |
| `git_commit_log.txt` | Git commit log (xuất trước khi nộp) |

## Test summary

Chưa chạy. Phần này được điền sau khi có kết quả thật.

| Mục | Kết quả |
|---|---|
| Kịch bản đã chạy | – |
| Nhóm endpoint đã phủ | – |
| Ngưỡng endurance (RPS ổn định tối đa, trần bộ nhớ) | – |
| Số bug / performance issue | – |
| Video demo (YouTube unlisted) | – |

## Bảng tự đánh giá

| No. | Criteria | Grade | Self-Assessed Grade |
|---|---|---|---|
| 1 | Task 1 — Load testing | 30 | |
| 2 | Task 1 — Stress testing | 20 | |
| 3 | Task 1 — Spike testing | 20 | |
| 4 | Task 2 — AI analysis + misinterpretation hunt | 10 | |
| 5 | Task 3 — Continuous Performance Testing proposal (G9.6) | 10 | |
| 6 | Agent Skills | 10 | |
| | **Total** | **100** | |
