# Danh sách lỗi và vấn đề hiệu năng của HW05

- **Repo bài làm (public):** https://github.com/d1nhnguyen/HW05_23120031. Repo issue dùng chung của SUT: https://github.com/d1nhnguyen/eshop-sut/issues?q=label%3AHW05

- **Bốn issue mới đã được tạo ngày 02/12/2026** trên `d1nhnguyen/eshop-sut`: #116, #117, #118, #119, nhãn `HW05` và `bug`, dưới tài khoản `d1nhnguyen`. Theo yêu cầu của sinh viên, Claude tạo nhãn, tạo issue và đính ảnh bằng `gh` ([`scripts/bugs/tao_issue.sh`](../scripts/bugs/tao_issue.sh), cùng cách với HW03); ảnh terminal và ảnh biểu đồ do sinh viên tự chụp. **Chưa bình luận vào issue cũ nào** (#34, #5, #4, #54). Ngày 02/12/2026, theo quyết định của sinh viên, phiên executor đăng một bình luận vào issue #119 (BUG-73) về kết quả thí nghiệm WAL: [nội dung](binh_luan/issue_119_thi_nghiem_wal.md), [bình luận trên GitHub](https://github.com/d1nhnguyen/eshop-sut/issues/119#issuecomment-7333300798). Phần chính của bình luận do phiên AI rà soát soạn (Claude Code, session `9678d568-ad82-4f09-86df-41b7e2be214e`), không phải sinh viên viết. Phiên executor (Claude Code, session `bfeefbea-0d4e-4976-b89f-e5037f552cdf`) thêm đoạn giải thích 3687 và 1033 ms cùng hai đường dẫn, rồi đăng bằng `gh`. Sinh viên quyết định đăng và chọn cho thêm hai phần đó. (Bản trước của dòng này ghi sai rằng phần chính do sinh viên viết; sửa ngày 02/12/2026.)
- **Ảnh chụp trang GitHub:** [`screenshots_github/`](screenshots_github/) gồm danh sách lọc theo nhãn `HW05` và trang của từng issue.
- **Nguồn:** báo cáo 01 tới 17; chỉ đưa vào thứ đã quan sát được trên hệ thống đang chạy.
- **Tái hiện:** ngày 01/12/2026, 23:12–23:15, trên backend vừa reset, bằng [`scripts/bugs/tai_hien.sh`](../scripts/bugs/tai_hien.sh); lệnh và output thật ở [`evidence/bugs/`](../evidence/bugs/).
- **Đối chiếu với repo chung:** `d1nhnguyen/eshop-sut` có 115 issue (tới `[GUI] [BUG-69]`). Mười ứng viên ban đầu được đối chiếu với danh sách đó, đọc nội dung các issue có vẻ trùng, và tìm theo từ khóa trong toàn bộ tiêu đề lẫn nội dung.
- **Phiên bản SUT:** `d1nhnguyen/eshop-sut` commit `85af3ba`. Bản `eshop-sut-main` chạy local không có thư mục `.git`, nhưng `backend/server.js` và `backend/database.js` trùng từng byte với commit này (blob `34f55a2` và `bd11e99`, so bằng `git hash-object`). Bản danh sách trước ghi "không có mã commit"; điều đó sai và đã được sửa.

## 1. Issue mới đã tạo (4)

Đánh số nối tiếp từ BUG-70; nhãn `HW05` và `bug`.

| Mã | Tiêu đề | Yêu cầu | Loại | Mức độ / Ưu tiên | Tái hiện 01/12 | Bản nháp |
|---|---|---|---|---|---|---|
| BUG-70 ([#116](https://github.com/d1nhnguyen/eshop-sut/issues/116)) | `[API] [BUG-70] [SEC-01]` Mật khẩu được lưu và trả về ở dạng rõ: response của `POST /api/login` chứa trường `password` | SEC-01 | Bảo mật | Major / Cao | Được | [BUG-70](BUG-70_mat_khau_dang_ro.md) |
| BUG-71 ([#117](https://github.com/d1nhnguyen/eshop-sut/issues/117)) | `[API] [BUG-71] [SEC-05]` SQL injection ở `GET /api/products?search=`: đọc được email và mật khẩu của mọi tài khoản mà không cần đăng nhập | SEC-05, FR-05 | Bảo mật | Critical / Cao | Được | [BUG-71](BUG-71_sql_injection_tim_kiem.md) |
| BUG-72 ([#118](https://github.com/d1nhnguyen/eshop-sut/issues/118)) | `[API] [BUG-72] [FR-12]` `POST/PUT/DELETE /api/products` không yêu cầu token | FR-12, SEC-02, SEC-03 | Bảo mật | Critical / Cao | Được | [BUG-72](BUG-72_products_khong_can_token.md) |
| BUG-73 ([#119](https://github.com/d1nhnguyen/eshop-sut/issues/119)) | `[PERF] [BUG-73]` Từ 2600 người dùng đồng thời, login chờ nhiều giây (p95 1–5 giây) dù CPU của backend chưa đầy; ở 3000 người dùng throughput giảm và có lỗi không mở được kết nối | Không có yêu cầu hiệu năng trong README; tiêu chí tự đặt | Hiệu năng | Major / Trung bình | Bằng các lượt JMeter; số từ `.jtl` | [BUG-73](BUG-73_PERF_qua_tai_tu_2600VU.md) |

**Kết quả tìm trùng cho bốn mục này** (tìm trong tiêu đề và nội dung của cả 115 issue):

| Mục | Từ khóa đã tìm | Issue khớp từ khóa | Kết luận |
|---|---|---|---|
| BUG-70 | `plaintext`, `dạng rõ`, `SEC-01`, `băm`, `hash`, `bcrypt`, trường `"password"` | #17, #18, #19, #20, #22, #23 chỉ khớp vì body mẫu của `POST /api/register` có trường `"password"`; #92 `[GUI] [BUG-46]` là ô Mật khẩu hiển thị rõ ký tự trên form (FR-22) | **Chưa có.** Không issue nào nói về mật khẩu trong response của API hay trong CSDL |
| BUG-71 | `SQL`, `injection`, `SEC-05`, `UNION`, `SQLITE`, `nối chuỗi`, `parameterized` | #66 `[GUI] [BUG-20] [FR-05]`: từ khóa tìm kiếm được render như HTML (SEC-04, phía trình duyệt) | **Chưa có.** #66 là lỗi hiển thị HTML ở giao diện, khác với lỗi SQL ở backend; nên dẫn chéo #66 trong issue mới |
| BUG-72 | `SEC-02`, `SEC-03`, `FR-12`, `token`, `Authorization`, `Unauthorized`, `không cần đăng nhập` | #47 (trang Thanh toán của Web dùng được khi chưa đăng nhập), #49, #90: không liên quan tới `/api/products` | **Chưa có.** Các issue FR-15 (#24–#29) đều gửi kèm token admin và nói về kiểm tra dữ liệu, không nói về việc thiếu xác thực |
| BUG-73 | `hiệu năng`, `performance`, `JMeter`, `p95`, `throughput`, `timeout`, `tải` | 11 issue khớp chữ "tải" theo nghĩa "tải trang" hoặc "đang tải" (#48, #58, #62, #65, #68, #70, #82, #85, #105, #106, #109) | **Chưa có.** Repo chưa có issue hiệu năng nào |

## 2. Đã có issue: không tạo lại (5)

Chi tiết, điều mới có thể bình luận, và ảnh hưởng tới thiết kế test hiệu năng ở [da_biet.md](da_biet.md).

| Ứng viên ban đầu | Issue đã có | Điều mới từ lượt 01/12 (để bình luận) |
|---|---|---|
| Khóa tài khoản: bộ đếm tăng 2, khóa sau 2 lần sai, 180 giây (FR-02) | **#33**, **#34**; ở Web: #94 | Bộ đếm không về 0 khi hết khóa: sau đó sai một lần là bị khóa lại → bình luận vào #34 |
| Checkout ghi nhận `total_amount` của client (FR-08) | **#5**; liên quan #6, #48 | Bước tái hiện bằng `curl`; nhận cả `null` và chuỗi `"abc"`; không đọc giỏ → bình luận vào #5 |
| Giỏ hàng không bị xóa sau checkout (FR-08) | **#4** | Lỗi ở backend; giỏ trong RAM không bao giờ được xóa, 3005 dòng sau 3000 lần thêm → bình luận vào #4 |
| Thêm cùng sản phẩm tạo dòng mới (FR-07) | **#54** | Backend cũng lưu thành dòng riêng, không chỉ giao diện → bình luận vào #54 |
| Đăng ký trùng email (FR-01) | **#20**, **#45**, **#112** | Không có gì mới |

Kiểm sơ bộ của sinh viên (BUG-01 ↔ #33, #34; BUG-05 ↔ #5; BUG-06 ↔ #4; BUG-07 ↔ #54; BUG-08 ↔ #20, #45, #112) đúng ở cả năm mục. Hai bổ sung sau khi đọc nội dung: #94 cũng nói về thời gian khóa 180 giây (ở Web), và #6, #48 liên quan tới cùng gốc với #5.

## 3. Quan sát, không soạn thành issue (13)

Ở [quan_sat.md](quan_sat.md): 12 hành vi mà README không quy định (QS-1 tới QS-12), và **QS-13**, trước đây là bản nháp PERF-02 (RSS tăng tuyến tính khi giữ tải), được chuyển sang đây với nguyên số liệu vì chưa chứng minh được là lỗi.

## 4. Ứng viên bị loại

| Ứng viên | Nguồn | Lý do loại |
|---|---|---|
| Tìm kiếm quét cả bảng `products` (`LIKE '%...%'`) nên chậm khi danh mục lớn | **Chỉ suy ra từ đọc mã nguồn** | Chưa đo được: với 205 sản phẩm, p95 của search là 17–24 ms ở 1500–2000 VU |
| Nhánh trả 500 của `POST /api/checkout` khi lệnh ghi DB lỗi | **Chỉ suy ra từ đọc mã nguồn** | Không tìm được đầu vào nào kích hoạt; không lượt tải nào ghi nhận mã 500 |
| Giỏ hàng tích lũy trong RAM gây rò rỉ bộ nhớ | Giả thuyết ở `report/01` mục 4.3 | Không chứng minh được: sau bài soak RSS về 92–100 MB dù giỏ còn nguyên |
| Token không bao giờ hết hạn | Suy ra từ payload không có `exp` | Chưa thử dùng token sau thời gian dài; README không yêu cầu thời hạn. Ghi ở QS-5 |
| 789 lỗi hết thời gian chờ kết nối ở lượt Spike chạy bằng pin | `report/12` | Điều kiện đo không hợp lệ (máy dùng pin); lượt chạy lại khi cắm sạc không có lỗi nào |

Không ứng viên nào bị loại vì không tái hiện được.

## 5. Việc còn lại

1. (Tùy chọn) Bình luận vào #34, #5, #4, #54 theo cột "Điều mới" ở mục 2; chưa làm.
2. Ghi việc Claude tạo issue vào AI Audit Report.

## 6. Ảnh chụp trang GitHub Issues

Chụp ngày 02/12/2026 từ `github.com/d1nhnguyen/eshop-sut`; file gốc ở [`screenshots_github/`](screenshots_github/).

**Danh sách issue lọc theo nhãn `HW05`:**

![Danh sách issue nhãn HW05](screenshots_github/danh_sach_nhan_HW05.png)

**Issue #116 (BUG-70):**

![Issue #116](screenshots_github/issue_116.png)

**Issue #117 (BUG-71):**

![Issue #117](screenshots_github/issue_117.png)

**Issue #118 (BUG-72):**

![Issue #118](screenshots_github/issue_118.png)

**Issue #119 (BUG-73):**

![Issue #119](screenshots_github/issue_119.png)
