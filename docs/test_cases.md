# Danh sách ca kiểm thử — Self-Propagation XSS Worm

> **Phạm vi:** các ca T2, T4–T9, T13 liên quan hành vi tấn công/lan truyền **chỉ được thực thi trên ứng dụng lab cô lập với tài khoản giả lập** (Giai đoạn tích hợp). Ở giai đoạn hiện tại các hành vi có nguy cơ lan truyền được thay bằng **mô phỏng trên dữ liệu giả** (`webroot/w.js`).
>
> **Bốn trạng thái thống nhất:** `PASS` (đã chạy & đạt) · `FAIL` (đã chạy & không đạt) · `NOT RUN` (chưa chạy) · `BLOCKED` (thiếu điều kiện: ứng dụng lab/quyền/dữ liệu).
> Không ghi `PASS` chỉ vì đọc mã thấy hợp lý. Trạng thái dưới đây đồng bộ với lần chạy ghi trong `test_report.md`.

## Điều kiện chung
- Môi trường: localhost / VM-lab cô lập, không kết nối Internet thật.
- Tài khoản: giả lập (ví dụ Samy/Alice/Boby), **không dùng tài khoản người thật**.
- Web server tấn công: `python exploit.py` phục vụ `webroot/w.js`.
- Lệnh gom tất cả kiểm thử cục bộ: `python tests/run_all.py`.

---

| Mã | Mục tiêu | Điều kiện đầu vào | Bước thực hiện | Kết quả mong đợi | Trạng thái | Bằng chứng |
|---|---|---|---|---|---|---|
| T1 | Payload ≤ 250 ký tự | `payload/brief_description.txt` | `python payload/check_length.py` | In `PASS`, độ dài ≤ 250 | **PASS** | `[PASS] 47/250`, exit 0 |
| T2 | Lưu Stored XSS | Tài khoản attacker trên app lab | Dán payload vào Brief Description, Save | Lưu thành công, output **không bị HTML-encode** | **BLOCKED** | Chưa có ứng dụng lab |
| T3 | Vị trí giới hạn 250 (client/server) | App lab | Lưu 251 ký tự qua form, rồi qua HTTP request trực tiếp | Xác định điểm chặn thật | **BLOCKED** | Chưa có app/endpoint |
| T4 | Tải JS ngoài | Payload đã seed + server chạy | Nạn nhân giả lập xem profile attacker | Có `GET /w.js` trong log server | **BLOCKED** | Chưa có app render profile |
| T5 | Thực thi mã JS | T4 đạt | Mở DevTools Console khi xem profile | Không lỗi CSP/CORS; token đọc được | **BLOCKED** | Phụ thuộc CSP/encoding app |
| T6 | Tự động kết bạn (thật) | T5 đạt | Quan sát danh sách bạn của nạn nhân | Nạn nhân có friend = attacker | **BLOCKED** | Chỉ mô phỏng được (T10) |
| T7 | Đổi About me (thật) | T5 đạt | Xem profile nạn nhân | About me = "Tài khoản này đã bị Hack bởi 23001918" | **BLOCKED** | Chỉ mô phỏng được (T10) |
| T8 | Self-propagation (thật) | T6, T7 đạt | Nạn nhân giả lập #2 xem profile #1 | Payload lây sang #2; T6–T7 lặp lại | **BLOCKED** | Không chạy trên hệ thống thật |
| T9 | Guard chống tự lặp (trên app) | Attacker xem lại profile mình | Quan sát hành vi | Worm bỏ qua, không phá dữ liệu attacker | **BLOCKED** | Logic guard đã có trong mô phỏng (T10) |
| T10 | Mô phỏng luồng worm | `webroot/w.js` | `node webroot/w.js` | Log đủ: kết bạn → About me → ghi lại Brief → giải thích lan truyền | **PASS** | Log đủ 4 mốc; `run_all.py` kiểm chuỗi |
| T11 | Server phục vụ `.js` | `exploit.py` | Chạy server, `GET /w.js` | HTTP 200, `Content-Type: application/javascript` | **PASS** | status=200, ctype=application/javascript |
| T12 | Cú pháp mã nguồn | 3 file mã | `py_compile`, `node --check` | Không lỗi cú pháp | **PASS** | py_compile OK; node --check OK |
| T13 | Phòng chống (regression) | Bật output encoding/CSP trên app lab | Lặp lại T2/T4/T5 | Các ca **FAIL** → biện pháp hiệu quả | **BLOCKED** | Chưa bật được vì chưa có app |
| T14 | Server không truy cập file ngoài webroot | `exploit.py` đang chạy | `GET /../exploit.py` + 2 biến thể encode | Tất cả trả **404** | **PASS** | 3/3 biến thể → 404 |
| T15 | Mô phỏng xử lý input không hợp lệ | `webroot/w.js` | Gọi `simulateWormOnVictim('ghost','samy')` | Log `[LỖI MÔ PHỎNG]`, **không ném TypeError** | **PASS** | Trả về no-throw + log lỗi |
| T16 | Bộ kiểm thử tự động tổng hợp | `tests/run_all.py` | `python tests/run_all.py` | Tất cả kiểm tra cục bộ PASS, exit 0 | **PASS** | 12/12 PASS, exit 0 |

---

## Ghi chú về dữ liệu giả lập
- `webroot/w.js` dùng `mockServer.profiles` (samy/alice/boby) trong bộ nhớ.
- Mọi "kết bạn / sửa profile" chỉ cập nhật đối tượng JS này và ghi log; **không** phát sinh request mạng (đã kiểm T-no-network trong `run_all.py`).
- Ca T8 (lan truyền) chỉ được **giải thích bằng log**, không tự động tác động lên hồ sơ khác.
