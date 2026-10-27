# Yêu cầu thực hiện

Thực hiện lại bài tấn công Self-Propagation XSS worm nhưng không được sử dụng trường About me trên profile của nạn nhân, mà phải sử dụng trường Brief Description có giới hạn độ dài (tối đa 250 ký tự). Do giới hạn độ dài, trường Brief Description sẽ không đủ để chứa toàn bộ mã của Self-contained XSS worm như trong bài giảng. Sinh viên chỉ có thể chèn vào đường dẫn URL tới một file js chứa nội dung XSS worm đặt trên một web server bên ngoài.

Các công việc cụ thể cần thực hiện gồm

- Khai thác lỗi Stored XSS trên trường Brief Description của hồ sơ cá nhân (Profile).

- Tối ưu hóa/Rút gọn độ dài payload (Payload Length Restriction Bypass).

- Dựng Web Server cá nhân (hoặc dùng Netcat/Python HTTP Server) để host file .js.

- Viết file .js thực thi hành động tấn công (ví dụ: tự động sửa profile của nạn nhân, tự động kết bạn).

Một số gợi ý hướng dẫn

- Chạy python3 -m http.server 8000 để tạo 1 web server với thư mục hiện tại là homepage. File js sẽ đặt ở trong thư mục đó.

- Dùng thẻ \<script\>…\</script\> hoặc \<img src=x onerror=...\> để tham chiếu tới file js trên web server đã dựng.

- File js phải thực hiện các tấn công sau:

  - Tự động để nạn nhân kết bạn với tài khoản tấn công

  - Sửa trường Brief Description của nạn nhân thành đúng đoạn payload ban đầu

  - Thay đổi trường About me của nạn nhân với nội dung “Tài khoản này đã bị Hack bởi \<MSV\>” trong đó MSV là mã sinh viên của 1 thành viên nhóm thực hiện

Nhiệm vụ của sinh viên là ghi lại video màn hình và thuyết minh toàn bộ quá trình tấn công, gồm các bước

- Cách xác khai thác lỗi trên trường Brief Description bị giới hạn độ dài

- Cách tạo web server chứa file worm js

- Nội dung file worm js

- Quá trình thực hiện tấn công

Sinh viên cũng cần làm một file thuyết trình dạng powerpoint, cho 10 phút trình bày, mô tả lại

- Phân công công việc của các thành viên trong nhóm

- Trình bày lại các bước thực hiện kèm theo sơ đồ

- Cần có ảnh chụp màn hình đối với các bước thực hiện

Video cần được upload lên youtube, đặt ở chế độ **unlisted** (không công khai). Sinh viên nộp file chương trình exploit.py, file thuyết trình và đường link video theo form nộp bài sẽ thông báo trên trang Classroom.

**Lưu ý**: Sinh viên được sử dụng AI hỗ trợ quá trình thực hiện, song phải nêu rõ trong video và tài liệu thuyết trình những nội dung nào sử dụng AI và mức độ áp dụng. Các mức độ áp dụng được phân loại cần làm rõ gồm:

- Dùng AI để tranh luận và phản biện để tìm ra giải pháp, sau đó sinh viên tự triển khai.

- AI đóng vai trò đồng sáng tạo nội dung từng phần theo thiết kế của sinh viên, sinh viên biên tập lại, chỉnh sửa và chịu trách nhiệm nội dung. Cần làm rõ ý tưởng của sinh viên là gì, AI thực hiện những phần nào.

- AI tạo sinh thiết kế và triển khai theo yêu cầu prompt của sinh viên. Sinh viên đóng vai trò người viết prompt và ghép nối lại sản phẩm cuối.

