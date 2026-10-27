# Kịch bản video thuyết trình (mục tiêu ~9 phút, dưới 10 phút)

> **Trung thực:** demo trong video là **mô hình mô phỏng cục bộ** + kiểm thử HTTP server trên localhost,
> **không** phải khai thác Stored XSS trên hệ thống thật. Người quay **không** được nói/hàm ý rằng đã tấn công
> thành công một ứng dụng thật. Mọi thao tác đều chạy thật trên máy nhóm và quay lại màn hình.
>
> Video đặt **unlisted** trên YouTube. Thành viên:
> - **Quang** — Nguyễn Đức Quang (23001918), nhóm trưởng: mở đầu, tổng hợp, demo.
> - **Tài** — Nguyễn Văn Tài (23001927): Stored XSS, giới hạn payload, web server.
> - **M.Quang** — Hà Minh Quang (23001916): sơ đồ, minh chứng, phòng chống, kết luận.

| Mốc | Người | Mở gì trên màn hình | Thao tác | Lời thoại (tiếng Việt) | Kết quả dự kiến |
|---|---|---|---|---|---|
| 00:00–00:40 | Quang | Slide 1 | Hiện slide giới thiệu | "Xin chào thầy và các bạn. Nhóm em gồm 3 thành viên: em là Quang nhóm trưởng, bạn Tài và bạn Minh Quang. Hôm nay nhóm trình bày đề tài XSS Worm tự lan truyền qua trường Brief Description giới hạn 250 ký tự. Em xin nói trước: phần demo của nhóm là mô phỏng an toàn trong môi trường cục bộ, không tấn công hệ thống thật." | Khán giả nắm đề tài, nhóm, phạm vi |
| 00:40–01:40 | Tài | Slide 2 + sơ đồ luồng | Chỉ vào sơ đồ input→storage→display | "XSS cho phép chèn JavaScript chạy trong trình duyệt nạn nhân. Với Stored XSS, mã được lưu trong máy chủ — ở đây là trường mô tả hồ sơ — rồi hiển thị lại cho người khác mà không được mã hóa, nên trình duyệt thực thi nó." | Hiểu Stored XSS & luồng dữ liệu |
| 01:40–02:40 | M.Quang | Slide 3 + sequence diagram | Chỉ chu trình lây lan | "Điểm biến một XSS thành worm là khả năng tự nhân bản: khi chạy, mã tự ghi lại chính nó vào hồ sơ nạn nhân, nên người xem tiếp theo lại bị lây. Trong bài, worm làm 3 việc: tự kết bạn với attacker, đổi About me, và ghi lại payload vào Brief Description." | Phân biệt XSS thường vs worm |
| 02:40–03:50 | Tài | Slide 4 + terminal | Chạy `python payload/check_length.py` | "Trường Brief Description chỉ cho 250 ký tự nên không thể chứa cả worm. Giải pháp là chỉ đặt một đường dẫn tới file JavaScript bên ngoài. Như các bạn thấy, payload chỉ 47 trên 250 ký tự — kết quả PASS." | Terminal in `[PASS] 47/250` |
| 03:50–04:50 | Tài → M.Quang | Slide 5 + sơ đồ kiến trúc | Chỉ 3 thành phần | "Kiến trúc gồm trình duyệt nạn nhân, ứng dụng web, và web server host file w.js. Cần phân biệt ba giới hạn: 250 ký tự chỉ áp cho chuỗi trong hồ sơ; file ngoài dài tùy ý; còn mã có chạy được hay không do CSP, encoding và Same-Origin quyết định." | Hiểu vai trò JS ngoài |
| 04:50–06:00 | Quang | Slide 6 + terminal | Chạy `node webroot/w.js` | "Vì nhóm chưa xác nhận được ứng dụng lab thật, chúng em xây mô hình mô phỏng trên dữ liệu người dùng giả lập. Chạy mô hình, các bạn thấy log từng bước: kết bạn với Samy, đổi About me thành 'Tài khoản này đã bị Hack bởi 23001918', và ghi lại payload. Lưu ý mô hình chỉ in log, không gửi request thật." | Log mô phỏng đủ 3 hành vi |
| 06:00–07:10 | Quang → Tài | Slide 7 + terminal | Chạy `python tests/run_all.py` | "Toàn bộ kiểm thử cục bộ gom vào một lệnh. Kết quả 12 trên 12 PASS: cú pháp, độ dài payload, mô phỏng, và HTTP server. Đáng chú ý là server trả đúng Content-Type, khớp nội dung file, và chặn được truy cập file ngoài thư mục — thử path traversal đều trả 404." | Terminal in `12/12 PASS` |
| 07:10–08:00 | M.Quang | Slide 8 | Chỉ bảng trạng thái | "Nhóm em muốn trung thực về giới hạn: các ca khai thác trên ứng dụng thật hiện đang BLOCKED vì chưa có môi trường lab được xác nhận. Nhóm không tuyên bố đã tấn công thành công hệ thống thật. Các thông số như IP, endpoint vẫn là placeholder." | Khán giả hiểu rõ phạm vi |
| 08:00–09:00 | M.Quang | Slide 9 | Chỉ bảng phòng chống + hộp HttpOnly | "Về phòng chống: quan trọng nhất là mã hóa output (chống CWE-79) để thẻ script thành văn bản vô hại. Kết hợp sanitization, CSP chặn JS ngoài, và anti-CSRF + SameSite chặn request sửa hồ sơ (CWE-352). Một điểm dễ nhầm: cookie HttpOnly KHÔNG chặn được worm này, vì nó không đọc cookie mà chạy cùng origin và để trình duyệt tự đính cookie vào request." | Hiểu biện pháp theo lớp + điểm HttpOnly |
| 09:00–09:40 | Quang | Slide 10 | Hiện phân công + khai báo AI | "Kết lại, nhóm đã mô phỏng an toàn cơ chế worm và phân tích phòng chống. Phân công: em làm tổng hợp và mã, bạn Tài phần kỹ thuật Stored XSS và web server, bạn Minh Quang phần sơ đồ và phòng chống. Về AI: nhóm dùng ở mức đồng sáng tạo — ý tưởng và phạm vi do nhóm quyết định, AI hỗ trợ soạn thảo, nhóm kiểm thử và chịu trách nhiệm. Em cảm ơn thầy và các bạn đã lắng nghe." | Tổng kết, phân công, khai báo AI |

---

## Ghi chú quay dựng
- **Chừa ~5–10 giây** đệm giữa các mốc để chuyển cảnh/giải thích; nếu tổng vượt, rút gọn slide 2 và 5.
- **Thao tác terminal nên chuẩn bị trước** (mở sẵn thư mục `D:\Computer Security`) để chạy gọn, tránh gõ sai khi quay.
- **Ba lệnh demo đã xác minh chạy được** (xem `docs/demo_guide.md`): `check_length.py`, `node webroot/w.js`, `tests/run_all.py`, và khởi động `exploit.py`.
- **Không dựng cảnh** mô tả việc đăng nhập nạn nhân, sửa hồ sơ thật hay lan truyền thật — các phần đó chỉ nói ở dạng khái niệm kèm sơ đồ.
- **Phần khai báo AI** phải khớp mục khai báo trong slide 10 và đề bài.md (mức 2 — đồng sáng tạo).
