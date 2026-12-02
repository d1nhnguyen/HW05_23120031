**Bổ sung ngày 02/12/2026: thí nghiệm đối chứng về nguyên nhân.**

Chạy lại cùng test plan Stress trên hai bản backend trong cùng một buổi, khác nhau đúng một chỗ: bản thứ hai bật `PRAGMA journal_mode = WAL` và `PRAGMA synchronous = NORMAL` trong `database.js`.

- Backend gốc: sụp ở bậc 2600 VU (p95 login 3687 ms), 46 lỗi ConnectTimeout ở bậc 3000 VU.
- Bản có WAL: không sụp tới 3000 VU, p95 login 5–7 ms, 0 lỗi, 1500 request/giây.

Kết quả ủng hộ nguyên nhân là chi phí fsync cho mỗi lệnh ghi SQLite (mỗi vòng workflow có 2 lệnh ghi: `UPDATE users` khi đăng nhập và `INSERT orders` khi thanh toán). Giới hạn: một cặp lượt chạy, JMeter và backend cùng máy, bản vá đổi hai thiết lập cùng lúc.

Con số 3687 ms ở đây không mâu thuẫn với 1033 ms trong phần mô tả issue: đó là hai lượt chạy khác nhau. 1033 ms là của lượt Stress ngày 01/12 (cửa sổ 510–600 giây, mốc `Running the test!`, không có phần mềm quay màn hình). 3687 ms là của lượt đối chứng ngày 02/12 (cửa sổ `[512, 592)` giây, mốc là mẫu đầu tiên của `.jtl`, có phần mềm quay màn hình ở cả hai lượt); lượt này sụp sớm hơn lượt 01/12.

Chi tiết: [report/20_thi_nghiem_wal_ket_qua.md](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/20_thi_nghiem_wal_ket_qua.md) (kết quả, giới hạn) và [report/19_thi_nghiem_wal_ke_hoach.md](https://github.com/d1nhnguyen/HW05_23120031/blob/main/report/19_thi_nghiem_wal_ke_hoach.md) (tiêu chí ghi trước khi chạy) trong repo `d1nhnguyen/HW05_23120031`.
