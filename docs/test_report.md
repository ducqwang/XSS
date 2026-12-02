# Báo cáo kiểm thử — Giai đoạn 3A (hoàn thiện mã + kiểm thử cục bộ)

> Ghi kết quả **chạy thực tế** trên repo, đối chiếu mã nguồn. Kế thừa & cập nhật từ báo cáo 2A.
> Ngày chạy: 2026-10-27.
>
> ⚠️ **QUAN TRỌNG:** **Chưa khai thác Stored XSS trên ứng dụng web thật.** Mọi kết quả chỉ về
> mã tiện ích, mô hình mô phỏng và HTTP server cục bộ. Không tuyên bố "đã khai thác thành công"
> cho tới khi kiểm thử trên ứng dụng lab phù hợp.
>
> 🆕 **Cập nhật (lab cục bộ):** Đã bổ sung `lab/app.py` (ứng dụng Elgg rút gọn có lỗ hổng cố ý),
> `webroot/x.js` (worm thật cho lab) và `lab/test_lab.py`. Kết quả: **27/27 PASS**; đã xác minh
> Stored XSS + lan truyền thật trong Chromium headless. Chi tiết: [lab_report.md](lab_report.md).

## 1. Môi trường kiểm thử thực tế
- Hệ điều hành: Windows 11 (shell: PowerShell; kiểm thử chạy qua Python/Node).
- Python: 3.11.9 · Node.js: v18.20.8 (đã xác minh bằng `--version`).
- Công cụ: `py_compile`, `node --check`, `tests/run_all.py` (stdlib: `urllib`, `socket`, `subprocess`), `curl`.
- Chỉ truy cập `127.0.0.1`; không gọi ra Internet.

## 2. File đã kiểm tra (đọc trực tiếp mã nguồn)
`exploit.py`, `webroot/w.js`, `payload/check_length.py`, `payload/brief_description.txt`,
`tests/run_all.py`, và các tài liệu trong `docs/`.

## 3. Lệnh tái lập & kết quả (bộ test tự động)
Lệnh duy nhất: `python tests/run_all.py` → **12/12 PASS, exit 0**.

| Kiểm tra trong run_all.py | Kết quả |
|---|---|
| Cú pháp Python (`py_compile` 3 file) | PASS |
| Cú pháp JS (`node --check webroot/w.js`) | PASS |
| check_length PASS (exit 0) | PASS — `[PASS] 47/250` |
| check_length FAIL khi limit=40 (exit 1) | PASS — `[FAIL] 47/40` |
| check_length file thiếu (exit 2) | PASS |
| Mô phỏng w.js đủ các bước | PASS — có kết bạn/About me/Brief/kết thúc |
| w.js victim không tồn tại → không ném lỗi | PASS — `NOTHROW` + `[LỖI MÔ PHỎNG]` |
| w.js KHÔNG gọi mạng thực | PASS — không khớp `fetch(/XMLHttpRequest/http.request/require('http'|'net')` |
| Server trả w.js 200 + Content-Type JS | PASS — `application/javascript` |
| Nội dung trả về khớp đĩa (byte-for-byte) | PASS — 8219 = 8219 byte |
| Đường dẫn lạ trả 404 | PASS |
| Chặn path traversal (ngoài webroot → 404) | PASS — 3/3 biến thể → 404 |

Các lệnh thủ công bổ trợ (đã chạy, khớp kết quả trên): `python payload/check_length.py`,
`node webroot/w.js`, `python exploit.py --help`, chạy 2 server cùng cổng → `WinError 10048`, exit 1.

## 4. Bảng tổng hợp test case (xem chi tiết ở test_cases.md)

| Trạng thái | Các ca |
|---|---|
| **PASS** (7) | T1, T10, T11, T12, T14, T15, T16 |
| **BLOCKED** (8) | T2, T3, T4, T5, T6, T7, T8, T9, T13 — *đều do thiếu ứng dụng lab* |
| **FAIL** | (không có) |
| **NOT RUN** | (không có) |

> Lưu ý: BLOCKED gồm T2–T9 và T13 (9 ca). Lý do chung: **workspace chưa có ứng dụng lab**; các ca này
> chỉ được chạy trong môi trường cô lập, trên tài khoản giả lập, khi có phê duyệt.

## 5. Lỗi đã phát hiện — trước/sau khi sửa
### Lỗi #1 — `w.js` ném `TypeError` với victim/attacker không tồn tại (phát hiện ở 2A)
- **Trước:** `simulateWormOnVictim('ghost','samy')` → `TypeError: Cannot read properties of undefined (reading 'friends')`.
- **Nguyên nhân:** `addFriend` truy cập `profiles[viewer].friends` không kiểm tra hồ sơ tồn tại.
- **Sửa:** thêm guard đầu `simulateWormOnVictim` (log `[LỖI MÔ PHỎNG]`, `return`). Cục bộ, không đổi phạm vi an toàn.
- **Sau:** `node --check` OK; gọi 'ghost' không ném; `runDemo()` vẫn đúng. Đã đưa thành ca tự động T15/T16.

### Lỗi #2 — `UnicodeEncodeError` tiếng Việt trên Windows (Giai đoạn 1)
- Đã thêm `reconfigure(encoding="utf-8")` cho `check_length.py`, `exploit.py`, `run_all.py`. Xác nhận in tiếng Việt bình thường.

**Không còn lỗi cục bộ tồn đọng** ở thời điểm chạy.

## 5b. Sản phẩm trình bày (3C–3E)
- `docs/slide_outline.md` (10 slide), `docs/video_script.md` (~9 phút, 3 thành viên), `docs/demo_guide.md` (lệnh PowerShell đã xác minh), `docs/submission_checklist.md`.
- `deliverables/computer_security_midterm.pptx`: **đã tạo** bằng python-pptx (1.0.2), 10 slide, mở lại bằng python-pptx không lỗi.
  - ⚠️ **Hạn chế:** không có LibreOffice trong môi trường nên **chưa render ảnh QA trực quan**; không chạy được `validate.py` (thiếu `defusedxml`). Nhóm cần **mở bằng PowerPoint** để xác nhận bố cục/không tràn chữ.
- `deliverables/evidence/`: 4 log văn bản thật (môi trường, check_length, mô phỏng w.js, run_all).

## 6. Thay đổi tài liệu/mã ở Giai đoạn 3A
- Thêm `tests/run_all.py` (bộ kiểm thử tự động, stdlib).
- `docs/architecture.md`: thêm mục **2.1** phân biệt 3 giới hạn (trường dữ liệu / tải tài nguyên / chính sách thực thi JS).
- `payload/check_length.py`: thêm ghi chú 3 giới hạn + **giả định cách đếm** (điểm mã Unicode, bỏ newline cuối).
- `docs/test_cases.md`: thêm cột Trạng thái + Bằng chứng; thêm T14–T16.

## 7. Giả định CHƯA được xác minh
1. Ứng dụng mục tiêu (giả định SEED Elgg) — chưa xác nhận, workspace không có mã app.
2. Endpoint / tên field / biến CSRF token — giả định theo Elgg, chưa kiểm.
3. IP `10.0.2.5`, cổng 8000 trong payload — placeholder, chưa xác nhận.
4. Vị trí giới hạn 250 (client `maxlength` hay server) — chưa kiểm (T3 BLOCKED).
5. **Cách đếm ký tự của app** (điểm mã Unicode vs byte) — `check_length.py` giả định điểm mã Unicode.
6. Nhất quán placeholder: `w.js` dùng chuỗi mẫu `ATTACKER_IP:8000` (minh họa trong log); payload kiểm 250 là `brief_description.txt` (47 ký tự). Cả hai là placeholder độc lập, cần thay IP thật khi có lab.

## 8. Những nội dung chưa thể kiểm thử
- Toàn bộ chuỗi khai thác Stored XSS trên app thật (T2–T9, T13): **BLOCKED do thiếu app lab**.
- Hành vi CSP/encoding/CSRF của ứng dụng mục tiêu.
- Tính đúng của endpoint khi gửi request thật (chỉ làm trong lab cô lập, tài khoản giả lập, khi có phê duyệt).

## 9. Kết luận mức độ sẵn sàng
- **Sẵn sàng (local, đã kiểm chứng):** tài liệu, `check_length.py`, `w.js` (mô phỏng, đã vá), `exploit.py` (host tĩnh, chặn path traversal), `tests/run_all.py` — 12/12 PASS.
- **Chưa sẵn sàng:** phần khai thác thực tế — chưa có/chưa xác nhận ứng dụng lab.
- **Khuyến nghị:** xác nhận môi trường lab được giảng viên cho phép trước khi chạy T2–T9/T13. Chưa coi bất kỳ ca BLOCKED nào là đã khai thác thành công.
