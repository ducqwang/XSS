# Checklist sản phẩm nộp bài (đối chiếu đề bài.md)

> Ký hiệu trạng thái: ✅ **Hoàn thành (repo)** · 🟡 **Hoàn thành mức mô phỏng** · 👤 **Việc người phải làm** · ⛔ **BLOCKED (thiếu môi trường)**.
> Ngày cập nhật: 2026-10-27.

## A. Sản phẩm bắt buộc theo đề bài.md

| # | Yêu cầu đề bài | Sản phẩm trong repo | Vị trí | Trạng thái | Ghi chú |
|---|---|---|---|---|---|
| 1 | File `exploit.py` | HTTP server cục bộ host file js | [exploit.py](../exploit.py) | ✅ | Chỉ host tĩnh, có chặn path traversal; không tự tấn công |
| 2 | File worm `.js` | Mô hình mô phỏng worm | [webroot/w.js](../webroot/w.js) | 🟡 | Mô phỏng trên dữ liệu giả; không gửi request/lan truyền thật |
| 3 | Payload Brief Description ≤250 ký tự | Payload mẫu 47/250 | [payload/brief_description.txt](../payload/brief_description.txt) | ✅ | IP là placeholder, cần thay khi có lab |
| 4 | File thuyết trình PowerPoint (10') | Dàn ý 10 slide (+ PPTX nếu tạo được) | [docs/slide_outline.md](slide_outline.md), `deliverables/computer_security_midterm.pptx` | ✅/👤 | Xem mục C về PPTX |
| 5 | Video thuyết minh (<10') unlisted | Kịch bản video 3 thành viên | [docs/video_script.md](video_script.md) | 👤 | Nhóm phải quay & upload unlisted |
| 6 | Khai thác Stored XSS trên Brief Description | — | — | ⛔ | Cần ứng dụng lab thật (T2–T5) |
| 7 | Worm tự kết bạn / sửa About me / ghi lại Brief (thật) | Mô phỏng 3 hành vi | [webroot/w.js](../webroot/w.js) | 🟡/⛔ | Mô phỏng ✅; thực thi trên app thật ⛔ |
| 8 | Khai báo mức độ dùng AI | Có trong slide 10 + video + tài liệu này | mục D | ✅ | Mức 2 — đồng sáng tạo |

## B. Tài liệu hỗ trợ (đã có)

| Tài liệu | Vị trí | Trạng thái |
|---|---|---|
| Script thực nghiệm demo toàn diện | [demo.py](../demo.py), [demo.ps1](../demo.ps1) | ✅ (5/5 bước) |
| Kiến trúc & cơ chế | [docs/architecture.md](architecture.md) | ✅ |
| Danh sách ca kiểm thử | [docs/test_cases.md](test_cases.md) | ✅ |
| Báo cáo kiểm thử | [docs/test_report.md](test_report.md) | ✅ |
| Dàn ý slide | [docs/slide_outline.md](slide_outline.md) | ✅ |
| Kịch bản thuyết trình slide (3 người) | [docs/slide_presentation_script.md](slide_presentation_script.md) | ✅ |
| Kịch bản video | [docs/video_script.md](video_script.md) | ✅ |
| Hướng dẫn demo | [docs/demo_guide.md](demo_guide.md) | ✅ |
| Bộ kiểm thử tự động | [tests/run_all.py](../tests/run_all.py) | ✅ (12/12 PASS) |
| Minh chứng log văn bản | [deliverables/evidence/](../deliverables/evidence/) | ✅ |

## C. File PowerPoint (.pptx)
- Vị trí: `deliverables/computer_security_midterm.pptx` — ✅ **đã tạo** (10 slide, python-pptx, mở lại kiểm tra OK).
- ⚠️ **Hạn chế QA:** môi trường tạo file **không có LibreOffice** nên **chưa render được ảnh để QA trực quan**. Nhóm **phải mở bằng PowerPoint** để kiểm bố cục/tràn chữ trước khi dùng.
- Việc nhóm cần làm: kiểm bố cục, chỉnh thương hiệu trường/môn nếu cần, và **chèn ảnh chụp màn hình thật** (từ demo) vào các slide 4/6/7.

## D. Khai báo sử dụng AI (mức 2 — đồng sáng tạo)
"AI đóng vai trò đồng sáng tạo nội dung từng phần theo thiết kế của sinh viên; sinh viên biên tập lại, chỉnh sửa và chịu trách nhiệm nội dung."
- **Ý tưởng, phạm vi an toàn, phân công, quyết định kỹ thuật:** do nhóm.
- **AI hỗ trợ:** soạn khung tài liệu, viết mã mô phỏng/kiểm thử theo yêu cầu, dựng dàn ý slide/kịch bản.
- **Nhóm:** chạy kiểm thử, kiểm chứng kết quả, biên tập và chịu trách nhiệm cuối cùng.

## E. Việc NHÓM phải tự làm trước khi nộp (👤)
1. **Xác nhận môi trường lab** được giảng viên cho phép (ứng dụng mục tiêu, cách tạo tài khoản giả lập) để gỡ các ca ⛔.
2. **Chụp màn hình thật** theo danh sách trong [demo_guide.md](demo_guide.md) mục 6, chèn vào slide/báo cáo.
3. **Quay video** theo [video_script.md](video_script.md), kiểm thời lượng < 10 phút, upload YouTube **unlisted**.
4. **Kiểm tra lại tên + MSV** của 3 thành viên cho khớp hồ sơ lớp.
5. **Đối chiếu form nộp** trên Classroom (nộp `exploit.py` + file thuyết trình + link video).
6. (Nếu chạy khai thác thật trong lab) chỉ làm trong **VM cô lập, tài khoản giả lập**; cập nhật lại `test_report.md` với trạng thái mới.
7. **Rà lại nội dung khai báo AI** cho đúng với thực tế công việc của nhóm.
