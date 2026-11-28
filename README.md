# Self-Propagation XSS Worm — Bài tập giữa kỳ An toàn máy tính

Nghiên cứu và **mô phỏng an toàn** cơ chế một *Self-Propagation XSS Worm* khai thác lỗ hổng **Stored XSS** trên trường **Brief Description** (giới hạn 250 ký tự) của hồ sơ người dùng, sử dụng kỹ thuật tham chiếu JavaScript bên ngoài (*link-based worm*).

> ⚠️ **Phạm vi & an toàn.** Đây là bài tập học thuật. Mã trong repo **chỉ mô phỏng cục bộ trên dữ liệu giả lập** và **host tĩnh trên localhost** — **không** tấn công hệ thống thật, **không** gửi request sửa hồ sơ/kết bạn của người dùng thật, **không** tự lan truyền. Phần khai thác trên ứng dụng lab thật **chưa thực hiện** (xem trạng thái `BLOCKED` trong tài liệu). Không được dùng cho mục đích tấn công; mọi thử nghiệm thật chỉ làm trong VM cô lập, tài khoản giả lập, khi được giảng viên cho phép.

Yêu cầu gốc của giảng viên: xem [đề bài.md](đề%20bài.md).

## Nhóm 3
| Thành viên | MSV | Vai trò |
|---|---|---|
| Nguyễn Đức Quang | 23001918 | Nhóm trưởng — tổng hợp, mã, mở đầu & demo |
| Nguyễn Văn Tài | 23001927 | Stored XSS, giới hạn payload, web server |
| Hà Minh Quang | 23001916 | Sơ đồ, slide, phòng chống, kết luận |

**Khai báo sử dụng AI (Mức 2 — đồng sáng tạo):** AI hỗ trợ soạn khung tài liệu, mã mô phỏng/kiểm thử và dàn ý theo thiết kế của nhóm; ý tưởng, phạm vi an toàn, phân công và kiểm thử do nhóm quyết định; nhóm biên tập, kiểm chứng và chịu trách nhiệm cuối cùng.

## Cấu trúc thư mục
```
XSS/
├── đề bài.md                  # Yêu cầu gốc của giảng viên
├── demo.py                    # Script thực nghiệm demo tự động/tương tác (5 bước)
├── demo.ps1                   # Wrapper PowerShell chạy nhanh demo
├── exploit.py                 # HTTP server cục bộ host w.js (chỉ host tĩnh, chặn path traversal)
├── webroot/
│   └── w.js                   # Mô hình MÔ PHỎNG worm trên dữ liệu giả lập (không gọi mạng)
├── payload/
│   ├── brief_description.txt   # Payload link-based minh họa (47/250 ký tự)
│   └── check_length.py         # Kiểm tra độ dài payload ≤ 250
├── tests/
│   └── run_all.py              # Bộ kiểm thử cục bộ tự động (12/12 PASS)
├── docs/
│   ├── architecture.md         # Kiến trúc, cơ chế, OWASP/CWE, phòng chống, sơ đồ Mermaid
│   ├── test_cases.md           # 16 ca kiểm thử (PASS/FAIL/NOT RUN/BLOCKED)
│   ├── test_report.md          # Báo cáo kiểm thử (kết quả thật + hạn chế)
│   ├── slide_outline.md        # Dàn ý 10 slide
│   ├── slide_presentation_script.md # Kịch bản thuyết trình slide chi tiết (chia đều 3 người)
│   ├── video_script.md         # Kịch bản video < 10 phút
│   ├── demo_guide.md           # Hướng dẫn chạy demo (PowerShell, đã xác minh)
│   └── submission_checklist.md # Checklist nộp bài
└── deliverables/
    ├── computer_security_midterm.pptx   # PowerPoint 10 slide
    └── evidence/                        # Log văn bản thật của các lần chạy
```

## Yêu cầu môi trường
- **Python 3** (đã test 3.11.9) và **Node.js** (đã test v18.20.8) trong PATH.
- Không cần cài thêm thư viện (chỉ dùng thư viện chuẩn).

## Chạy nhanh (Windows PowerShell)
```powershell
# 1) Kiểm tra độ dài payload (≤ 250)
python payload/check_length.py

# 2) Chạy mô hình mô phỏng worm (trên dữ liệu giả lập, chỉ ghi log)
node webroot/w.js

# 3) Host file w.js trên localhost (Ctrl+C để dừng)
python exploit.py --port 8000 --bind 127.0.0.1
#   → mở http://127.0.0.1:8000/w.js

# 4) Chạy toàn bộ kiểm thử cục bộ
python tests/run_all.py
```
Chi tiết từng bước + xử lý lỗi: [docs/demo_guide.md](docs/demo_guide.md).

## Kết quả kiểm thử cục bộ
`python tests/run_all.py` → **12/12 PASS**: cú pháp Python/JS, độ dài payload (47/250), mô phỏng worm đủ các bước, HTTP server (200 + `Content-Type` + khớp đĩa + 404 + **chặn path traversal**), và **w.js không gọi mạng thực**.

Các ca khai thác trên ứng dụng web thật (Stored XSS, kết bạn/sửa hồ sơ/lan truyền) ở trạng thái **BLOCKED** do chưa có/chưa xác nhận ứng dụng lab. Chi tiết: [docs/test_report.md](docs/test_report.md).

## Tóm tắt kỹ thuật
- **Lỗ hổng:** Stored XSS — OWASP **A03:2021 Injection**, **CWE-79**. Worm = XSS (CWE-79) + **CSRF (CWE-352)**.
- **Vượt giới hạn 250 ký tự:** không nhúng toàn bộ mã; chỉ đặt con trỏ `<script src=...>` tới file `w.js` ngoài.
- **Phòng chống:** output encoding · sanitization · Content Security Policy · anti-CSRF + `SameSite`. Lưu ý: `HttpOnly` **không đủ** vì worm chạy same-origin, trình duyệt tự đính cookie vào request.

Phân tích đầy đủ + sơ đồ: [docs/architecture.md](docs/architecture.md).

## Ghi chú
- File PowerPoint chưa được QA trực quan bằng công cụ render trong môi trường tạo — nên **mở bằng PowerPoint để kiểm bố cục** trước khi dùng.
- IP `10.0.2.5` trong payload là **placeholder** minh họa, cần thay bằng IP server lab khi có môi trường.
