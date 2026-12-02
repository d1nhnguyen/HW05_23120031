# HW05 – Performance Testing (23120031)

Kiểm thử hiệu năng backend API của EShop ([ttbhanh/eshop-sut](https://github.com/ttbhanh/eshop-sut)) bằng **Apache JMeter**.

**Repo bài làm (public):** https://github.com/d1nhnguyen/HW05_23120031 — chứa đầy đủ Task 1 (Load / Stress / Spike), Task 2, Task 3 và Agent Skill, kể cả các lượt chạy bổ sung không đưa vào file zip nộp bài.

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
| `test-plans/` | Test plan: `23120031_{Baseline,Probe,Load,Stress,Spike,Soak}_YYYYMMDD.jmx`, và hai file dùng chung `fragment_workflow.jmx`, `fragment_lockout.jmx` |
| `data/` | File CSV đầu vào (tài khoản, từ khóa tìm kiếm, sản phẩm, thông tin đặt hàng) |
| `results/` | Log thô `.jtl` của từng lần chạy |
| `reports/` | Thư mục HTML report của từng kịch bản |
| `evidence/screenshots/` | Ảnh chụp JMeter + resource monitor của từng lần chạy |
| `evidence/hardware/` | Ảnh screenfetch và bảng cấu hình máy |
| `report/` | Báo cáo từng bước `00`–`22`, báo cáo chính `BAO_CAO_CHINH.md`, AI Audit `AI_AUDIT.md` |
| `task2/` | Bản phân tích của AI (nguyên văn), bản rà soát và script kiểm, thí nghiệm WAL |
| `task3/` | Script đo độ lệch và thử quy tắc, script so cặp A/B, flow chart, workflow minh họa |
| `.claude/skills/eshop-perf-test/` | Agent Skill (chưa chạy thử) |
| `ai/` | `AI_Critique.md` (phiên AI rà soát soạn, sinh viên duyệt); `prompt_log.md`, nhật ký từng tương tác AI xuất từ log ba phiên. AI Audit nằm ở `report/AI_AUDIT.md` |
| `*.pdf` | Bản PDF cùng tên, nằm cạnh sáu file Markdown chính: `README`, `report/BAO_CAO_CHINH`, `report/AI_AUDIT`, `ai/AI_Critique`, `ai/prompt_log`, `bugs/00_danh_sach` (xuất bằng `scripts/dong_goi.py pdf`) |
| `bugs/` | Bug report và ảnh chụp GitHub Issues |
| `scripts/` | Script bật/reset SUT, reset lockout, chạy JMeter |
| `git_log.txt` | Git commit log, xuất bằng `git log --graph --all --stat` |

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
| Task 2: bản phân tích của AI và bản rà soát đối chiếu với `.jtl` và mã nguồn | [report/18_task2_phan_tich_AI.md](report/18_task2_phan_tich_AI.md) |
| Thí nghiệm WAL kiểm giả thuyết S1 của Task 2: kế hoạch, tiêu chí bác bỏ, dự đoán (commit trước khi chạy) | [report/19_thi_nghiem_wal_ke_hoach.md](report/19_thi_nghiem_wal_ke_hoach.md) |
| Thí nghiệm WAL: kết quả (giả thuyết được ủng hộ: bản WAL không sụp tới 3000 VU) | [report/20_thi_nghiem_wal_ket_qua.md](report/20_thi_nghiem_wal_ket_qua.md) |
| Task 3: đề xuất mô hình kiểm thử hiệu năng liên tục, ngưỡng rút từ dữ liệu các lượt đã chạy | [report/21_task3_kiem_thu_hieu_nang_lien_tuc.md](report/21_task3_kiem_thu_hieu_nang_lien_tuc.md) |
| Agent Skill kiểm thử hiệu năng cho một nhóm endpoint (chưa chạy thử, không có video demo) | [report/22_agent_skill.md](report/22_agent_skill.md) |
| Lỗi và vấn đề hiệu năng: 4 issue mới (#116 tới #119), 5 lỗi đã có issue, 13 quan sát | [bugs/00_danh_sach.md](bugs/00_danh_sach.md) |

## Test summary

Báo cáo chính: [report/BAO_CAO_CHINH.md](report/BAO_CAO_CHINH.md). AI Audit: [report/AI_AUDIT.md](report/AI_AUDIT.md).

| Mục | Kết quả |
|---|---|
| Kịch bản đã chạy | Load (01/12/2026): 1000 VU, 498,9 request/giây khi giữ tải, 0 lỗi, p95 checkout 28 ms. Stress (01/12/2026): bậc thang 1000 → 3000 VU, ổn tới 2200 VU, gãy ở 2600 VU (p95 login 1033 ms), throughput cao nhất 1269,5 request/giây, 30 lỗi hết thời gian chờ kết nối. Spike (01/12/2026): 200 → 1800 VU trong 10 giây, 894,4 request/giây ở đỉnh, 0 lỗi, p95 login 43 ms, hồi phục trong vòng 5 giây. Lượt bổ sung Spike vượt ngưỡng (01/12/2026, cắm sạc): 200 → 2600 VU trong 10 giây, 1098,2 request/giây ở đỉnh, 0 lỗi, p95 login 3808 ms (quá tải), hết quá tải trong vòng 5 giây sau khi tải rút **Bổ sung:** Spike vượt ngưỡng (01/12, cắm sạc) đã ghi ở trên; Soak 1500 VU và 2000 VU ở dòng "Ngưỡng endurance"; **thí nghiệm WAL** (02/12/2026): cùng plan Stress trên backend gốc và bản bật WAL, backend gốc sụp ở 2600 VU (p95 login 3687 ms), bản WAL không sụp tới 3000 VU (p95 login 5–7 ms, 1498,7 request/giây, 0 lỗi) ([báo cáo 20](report/20_thi_nghiem_wal_ket_qua.md)). **Task 2:** [báo cáo 18](report/18_task2_phan_tich_AI.md). **Task 3:** [báo cáo 21](report/21_task3_kiem_thu_hieu_nang_lien_tuc.md). **Agent Skill** (chưa chạy thử): [báo cáo 22](report/22_agent_skill.md) |
| Nhóm endpoint đã phủ | Cả ba nhóm của workflow 1, trong mọi kịch bản: Auth-heavy (`POST /api/login`, kèm nhánh đăng nhập sai để phủ khóa tài khoản), Read-heavy (`GET /api/products?search=`, `GET /api/products/:id`), Transactional (`POST /api/cart`, `POST /api/checkout`) |
| Ngưỡng endurance (RPS ổn định tối đa, trần bộ nhớ) | **Đầu dưới, đã chứng minh:** 2000 VU, 996,4 request/giây, giữ 15 phút, 0 lỗi trên 958 000 mẫu, không phút nào chạm tiêu chí gãy (Soak bổ sung 01/12/2026, cắm sạc, [báo cáo 17](report/17_ket_qua_soak_2000VU.md)); ở mức này p95 login là 45 ms, đã vượt ngưỡng "suy giảm" 25 ms, và có hai đợt login chậm ngắn (max 1029 ms). Trước đó: 1500 VU, 748,6 request/giây, 15 phút, 0 lỗi, p95 mọi bước ≤ 22 ms ([báo cáo 15](report/15_ket_qua_soak.md)). **Đầu trên, đã thấy gãy:** 2600 VU, p95 login ≥ 1 giây ở Stress bậc 5 (1033 ms, [báo cáo 09](report/09_ket_qua_stress.md)) và ở Spike vượt ngưỡng (3808 ms, [báo cáo 14](report/14_ket_qua_spike_vuot_nguong_cam_sac.md)). Khoảng 2200–2400 VU chưa có bài soak. **Bộ nhớ:** RSS của backend lên 283 MB ở cuối lượt 2000 VU và vẫn tăng khoảng 8 MB/phút; chưa thấy trần. Sau khi hết tải RSS về khoảng 100 MB. Mỗi mức tải chỉ có một lượt soak |
| Số bug / performance issue | **4 issue mới** trên `d1nhnguyen/eshop-sut`, nhãn `HW05`: [#116](https://github.com/d1nhnguyen/eshop-sut/issues/116) BUG-70 (SEC-01, mật khẩu dạng rõ), [#117](https://github.com/d1nhnguyen/eshop-sut/issues/117) BUG-71 (SEC-05, SQL injection ở tìm kiếm), [#118](https://github.com/d1nhnguyen/eshop-sut/issues/118) BUG-72 (FR-12, API sản phẩm không cần token), [#119](https://github.com/d1nhnguyen/eshop-sut/issues/119) BUG-73 (PERF, quá tải từ 2600 VU). 5 lỗi khác đã tái hiện nhưng đã có issue từ bài trước (#33/#34, #5, #4, #54, #20) nên không tạo lại. 13 quan sát không xếp là lỗi. Chi tiết và ảnh chụp trang issue: [bugs/00_danh_sach.md](bugs/00_danh_sach.md) |
| Video demo (YouTube unlisted) | https://youtu.be/o-azgN8YThE (27 phút 54 giây). Gồm Spike (lượt chính thức 01/12), Stress (lượt đối chứng 02/12, cùng plan; lượt chính thức không được quay) và Load (lượt quay lại 02/12, cùng plan). Thuyết minh bằng giọng sinh viên; kịch bản và việc ghép lời do phiên AI rà soát làm ([AI Audit](report/AI_AUDIT.md), mục 2). **Agent Skill không có video demo** |

## Bảng tự đánh giá

| No. | Criteria | Grade | Self-Assessed Grade | Lý do trừ điểm |
|---|---|---|---|---|
| 1 | Task 1 — Load testing | 30 | 29 | Video demo quay lượt Load chạy lại ngày 02/12 (cùng plan), không phải lượt chính thức 01/12 |
| 2 | Task 1 — Stress testing | 20 | 18 | Lượt chính thức không có video; ảnh tài nguyên bậc 5 và bậc 6 lấy từ lượt chạy ngày 02/12 |
| 3 | Task 1 — Spike testing | 20 | 20 | Không trừ |
| 4 | Task 2 — AI analysis + misinterpretation hunt | 10 | 9 | Phần rà soát và các lựa chọn chủ yếu do AI soạn, sinh viên duyệt |
| 5 | Task 3 — Continuous Performance Testing proposal (G9.6) | 10 | 9 | Phần rà soát và các lựa chọn chủ yếu do AI soạn, sinh viên duyệt |
| 6 | Agent Skills | 10 | 4 | Skill chưa được chạy thử, không có video demo |
| | **Total** | **100** | **89** | |

Mức điểm do phiên AI rà soát đề xuất, sinh viên đồng ý.
