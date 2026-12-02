# Kịch bản video thuyết trình (~10 phút, dưới 10 phút)

> **Bản cập nhật:** dùng lab thật `lab/` (Elgg rút gọn, `127.0.0.1`), payload **48/250**, kiểm thử **27/27 PASS**.
> Kịch bản nói chi tiết theo từng slide: [`docs/slide_presentation_script.md`](slide_presentation_script.md).
> Hướng dẫn thao tác từng bước + lời thoại: [`docs/lab_report.md`](lab_report.md).
>
> **Trung thực:** toàn bộ demo chạy trên lab cục bộ với tài khoản giả lập; **không** tấn công hệ thống thật.
> Video đặt **unlisted** trên YouTube. Nhóm 3: Quang (23001927), Tài (23001927), Minh Quang (23001916).

| Mốc | Người | Màn hình | Thao tác | Lời thoại (tóm tắt) | Kết quả |
|---|---|---|---|---|---|
| 00:00–00:35 | Quang | Slide 1 | Mở slide tiêu đề | "Nhóm em gồm 3 thành viên. Đề tài: tái hiện Self-Propagation XSS Worm qua Brief Description 250 ký tự. Demo chạy trên lab cục bộ, tài khoản giả, không tấn công hệ thống thật." | Nắm đề tài + phạm vi |
| 00:35–01:25 | Tài | Slide 2 | Chỉ sơ đồ 4 bước | "Stored XSS là OWASP A03/CWE-79: nhập payload, server lưu, render không encode, trình duyệt thực thi. Điểm chí tử là thiếu output encoding." | Hiểu Stored XSS |
| 01:25–02:30 | Minh Quang | Slide 3 | Chỉ bảng XSS thường vs worm; hộp Samy | "Worm tự nhân bản: ghi lại chính nó vào hồ sơ nạn nhân. Năm 2005, Samy worm trên MySpace lây hơn 1 triệu hồ sơ trong chưa đầy 24 giờ. Lab mô phỏng đúng 3 hành vi: kết bạn, đổi About me, ghi lại payload." | Phân biệt XSS vs worm |
| 02:30–03:25 | Tài | Slide 4 + terminal | Chạy `python3 payload/check_length.py --file payload/lab_payload.txt` | "Self-contained worm hơn 1000 ký tự, không vừa 250. Nhóm chỉ lưu con trỏ `<script src=...>` dài 48 ký tự; toàn bộ logic nằm ở `x.js`." | Terminal in `48/250 PASS` |
| 03:25–04:10 | Tài | Slide 5 | Chỉ sơ đồ 3 thành phần | "Trình duyệt nạn nhân, app Elgg lab cổng 5000, web server attacker cổng 8000. Script tải cross-origin nhưng chạy same-origin nên đọc được token và gửi cookie." | Hiểu kiến trúc |
| 04:10–05:00 | Quang | Slide 6 + terminal | Chạy `python3 lab/run_lab.py` | "Demo 5 bước: chạy lab, Samy dán payload, Alice mở profile Samy, worm chạy, Boby mở profile Alice và bị lây." | Hai server chạy |
| 05:00–05:45 | Tài | Trình duyệt | Đăng nhập `samy` → Edit profile → dán payload → Save | "Payload chỉ 48 trên 250. DevTools Elements cho thấy thẻ script nằm trong Brief — đây là sink XSS." | Bộ đếm `48/250`; DOM có `<script>` |
| 05:45–06:40 | Quang | Trình duyệt + DevTools | Đăng nhập `alice`, mở `/profile/samy`, mở Network/Console | "Alice chỉ cần xem hồ sơ Samy. Trình duyệt tải `x.js`, rồi gửi 2 POST bằng phiên Alice. HttpOnly không cứu được vì trình duyệt tự gửi cookie same-origin." | `GET /x.js` + 2 POST; Console là Alice |
| 06:40–07:20 | Quang | Hồ sơ Alice + `/lab/state` | Chỉ About me, Brief; mở `/lab/state` | "About me đã đổi thành 'Tài khoản này đã bị Hack bởi 23001927'. Brief trông trống nhưng chứa lại payload. Alice đã kết bạn Samy." | Alice bị nhiễm |
| 07:20–08:00 | Minh Quang | Trình duyệt | Đăng nhập `boby`, mở `/profile/alice`; mở `/lab/state` | "Boby không mở hồ sơ Samy, chỉ mở hồ sơ Alice nhưng vẫn bị lây. Đây là self-propagation: Samy → Alice → Boby." | Boby bị nhiễm |
| 08:00–08:40 | Tài | Slide 8 | Chỉ code `x.js` | "Bốn khối: đọc token, tái tạo payload từ `currentScript.src`, gửi 2 POST bằng fetch, redirect. Worm không đọc cookie nhưng trình duyệt tự gửi cookie same-origin." | Hiểu code worm |
| 08:40–09:20 | Minh Quang | Slide 9 | Chỉ bảng đối chiếu + phòng chống | "Lab dùng đúng chuỗi: render không encode → thực thi → đọc token + POST → tự nhân bản. Samy/MySpace và Elgg thật cũng cùng cơ chế. Phòng chống: output encoding, sanitization, CSP, anti-CSRF + SameSite. HttpOnly không đủ." | Hiểu đối chiếu + phòng chống |
| 09:20–09:50 | Quang | Slide 10 + terminal | Chỉ phân công, khai báo AI; chạy `python3 lab/test_lab.py` | "Kết quả 27/27 PASS. Phân công: Quang tổng hợp/lab/demo, Tài Stored XSS/payload/web server, Minh Quang sơ đồ/slide/phòng chống. AI mức 2 — đồng sáng tạo; nhóm kiểm chứng và chịu trách nhiệm. Cảm ơn thầy và các bạn." | `27/27 PASS`; kết thúc |

---

## Ghi chú quay dựng

- **Chuẩn bị trước:** `python3 lab/run_lab.py`; mở sẵn `http://127.0.0.1:5000/`, DevTools Network/Console, `/lab/state`, và file payload trong clipboard.
- **Payload:** `<script src=http://127.0.0.1:8000/x.js></script>`.
- **Ảnh cần chụp:** form Edit profile có `48/250`; DevTools Elements có `<script>`; Network có `GET /x.js` + 2 POST; hồ sơ Alice; hồ sơ Boby; `/lab/state`; terminal `27/27 PASS`.
- **Reset khi quay lại:** mở `http://127.0.0.1:5000/lab/reset`.
- **Không dựng cảnh** tấn công hệ thống thật. Nếu quá giờ, rút gọn slide 2 và slide 5; giữ nguyên demo bước 2–4.
- **Khai báo AI** phải khớp slide 10 và `docs/lab_report.md`.
