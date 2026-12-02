# Quy tắc Q0, ghi trước khi chạy `do_lech_va_thu_quy_tac.py`

Ghi lúc 10:06:40 ngày 02/12/2026, trước lần chạy đầu tiên của script. File này không được sửa sau khi có output.

**Q0:** so cửa sổ giữ tải 1000 VU của lượt ứng viên với cùng cửa sổ của lượt baseline. Báo **hồi quy** ở một endpoint nếu p95 của ứng viên từ 1,5 lần p95 của baseline trở lên **và** chênh từ 10 ms trở lên. Báo cho cả lượt nếu có ít nhất một endpoint báo.

Lý do chọn, trước khi thử:

- **Hệ số 1,5:** phán đoán. Đủ rộng để hai lượt cùng code không bị báo, đủ hẹp để một thay đổi làm chậm gấp rưỡi bị bắt.
- **Sàn 10 ms:** JMeter ghi `elapsed` theo từng mili giây và p95 của cart chỉ 3–4 ms, nên một bước 1 ms đã là 25–33%. Không có sàn thì cart báo liên tục.

Điều phải nói rõ: **tôi không mù với dữ liệu.** Trước khi viết quy tắc này tôi đã biết, từ các báo cáo 08, 09 và 20, rằng p95 login ở 1000 VU của ba lượt backend gốc nằm quanh 20–25 ms và của lượt WAL là 5 ms. Tôi chưa tính độ lệch theo từng endpoint, chưa tính ba đoạn 86 giây của lượt Load, và chưa thử quy tắc lên cặp nào.

Dự đoán trước khi chạy:

- Nhóm A1 (ba lượt cùng code ở 1000 VU): không báo sai.
- Nhóm A2 (ba đoạn của cùng lượt Load): không chắc; đợt nhiễu chu kỳ có thể làm p95 của các đoạn 86 giây lệch nhau nhiều.
- Nhóm A3 (Stress 01/12 so với đối chứng 02/12 ở bậc cao hơn): **sẽ báo sai ở 2200 VU trở lên**, vì báo cáo 20 đã cho thấy lượt đối chứng xấu hơn lượt chính thức dù cùng code.
- Nhóm B (đối chứng và WAL): báo đúng ở mọi bậc.
