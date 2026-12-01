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
| `test-plans/` | Test plan: `23120031_{Baseline,Load,Stress,Spike}_YYYYMMDD.jmx`, và hai file dùng chung `fragment_workflow.jmx`, `fragment_lockout.jmx` |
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

## Cách chạy

Cần Apache JMeter 5.6.3 (không cần plugin), Node.js, Python 3 và mã nguồn SUT. Mặc định SUT nằm ở `../../eshop-sut-main` tính từ gốc repo; đặt biến `SUT_DIR` nếu ở chỗ khác.

```
scripts/sut.sh reset                 # bật backend với dữ liệu gốc
python3 scripts/seed.py 1000         # nạp tài khoản và sản phẩm test
jmeter -n -t test-plans/23120031_Baseline_20261130.jmx -l results/baseline.jtl -e -o reports/baseline
```

Mỗi file test plan nạp workflow từ `fragment_workflow.jmx` và `fragment_lockout.jmx` bằng Include Controller, nên hai file này phải nằm cùng thư mục với test plan. Dữ liệu test mất khi backend khởi động lại, nên phải chạy `reset` rồi `seed.py` trước mỗi lần chạy test.

## Báo cáo theo từng bước

| Bước | Báo cáo |
|---|---|
| Cấu hình máy | [report/00_hardware.md](report/00_hardware.md) |
| Khảo sát endpoint | [report/01_khao_sat_endpoint.md](report/01_khao_sat_endpoint.md) |
| Dữ liệu test | [report/02_du_lieu_test.md](report/02_du_lieu_test.md) |
| Workflow và baseline | [report/03_workflow_baseline.md](report/03_workflow_baseline.md) |
| Dò điểm gãy | [report/04_do_diem_gay.md](report/04_do_diem_gay.md) |
| Plan Load | [report/05_plan_load.md](report/05_plan_load.md) |
| Plan Stress | [report/06_plan_stress.md](report/06_plan_stress.md) |
| Plan Spike | [report/07_plan_spike.md](report/07_plan_spike.md) |
| Kết quả Load | [report/08_ket_qua_load.md](report/08_ket_qua_load.md) |
| Kết quả Stress | [report/09_ket_qua_stress.md](report/09_ket_qua_stress.md) |
| Kết quả Spike | [report/10_ket_qua_spike.md](report/10_ket_qua_spike.md) |
| Plan Soak | [report/11_plan_soak.md](report/11_plan_soak.md) |
| Lượt bổ sung chạy bằng pin: Spike vượt ngưỡng (không so được với các lượt cắm sạc) | [report/12_ket_qua_spike_vuot_nguong.md](report/12_ket_qua_spike_vuot_nguong.md) |
| Lượt bổ sung chạy bằng pin: Soak (chỉ dùng được phần RSS theo thời gian) | [report/13_ket_qua_soak_pin.md](report/13_ket_qua_soak_pin.md) |
| Lượt bổ sung Spike vượt ngưỡng (đỉnh 2600 VU), chạy khi cắm sạc, có bảng so với lượt chạy bằng pin | [report/14_ket_qua_spike_vuot_nguong_cam_sac.md](report/14_ket_qua_spike_vuot_nguong_cam_sac.md) |
| Kết quả Soak (endurance, cắm sạc), có bảng so với lượt chạy bằng pin | [report/15_ket_qua_soak.md](report/15_ket_qua_soak.md) |
| Lượt Soak bổ sung ở 2000 VU: câu hỏi, dự đoán, lệnh chạy (viết trước khi chạy) | [report/16_plan_soak_2000VU.md](report/16_plan_soak_2000VU.md) |
| Kết quả lượt Soak bổ sung ở 2000 VU, so với dự đoán | [report/17_ket_qua_soak_2000VU.md](report/17_ket_qua_soak_2000VU.md) |

## Test summary

Đang cập nhật theo từng lượt chạy chính thức.

| Mục | Kết quả |
|---|---|
| Kịch bản đã chạy | Load (01/12/2026): 1000 VU, 498,9 request/giây khi giữ tải, 0 lỗi, p95 checkout 28 ms. Stress (01/12/2026): bậc thang 1000 → 3000 VU, ổn tới 2200 VU, gãy ở 2600 VU (p95 login 1033 ms), throughput cao nhất 1269,5 request/giây, 30 lỗi hết thời gian chờ kết nối. Spike (01/12/2026): 200 → 1800 VU trong 10 giây, 894,4 request/giây ở đỉnh, 0 lỗi, p95 login 43 ms, hồi phục trong vòng 5 giây. Lượt bổ sung Spike vượt ngưỡng (01/12/2026, cắm sạc): 200 → 2600 VU trong 10 giây, 1098,2 request/giây ở đỉnh, 0 lỗi, p95 login 3808 ms (quá tải), hết quá tải trong vòng 5 giây sau khi tải rút |
| Nhóm endpoint đã phủ | – |
| Ngưỡng endurance (RPS ổn định tối đa, trần bộ nhớ) | Soak (01/12/2026, cắm sạc): 748,6 request/giây (1500 VU) giữ 15 phút, 0 lỗi trên 719 640 mẫu, p95 mọi bước ≤ 22 ms và không đổi giữa 3 phút đầu và 3 phút cuối. RSS của backend tăng đều 127 → 234 MB (+5,79 MB/phút), không đi ngang; về 92 MB sau khi hết tải. Lượt bổ sung ở 2000 VU (01/12/2026, cắm sạc): **996,4 request/giây giữ 15 phút, 0 lỗi trên 958 000 mẫu**, không phút nào chạm tiêu chí gãy; p95 login 45 ms (đã vượt ngưỡng "suy giảm" 25 ms), một lần khựng 2 giây (max 1029 ms). RSS tăng đều 160 → 280 MB (+7,99 MB/phút), lớn nhất 283 MB, không đi ngang; về 100 MB sau khi hết tải. Đây là mức cao nhất đã chứng minh, chưa phải mức tối đa: chưa chạy soak trên 2000 VU, và mỗi mức chỉ có một lượt ([báo cáo 15](report/15_ket_qua_soak.md), [báo cáo 17](report/17_ket_qua_soak_2000VU.md)) |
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
