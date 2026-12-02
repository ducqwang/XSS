# Kịch bản thuyết trình 10 phút — Self-Propagation XSS Worm

> **Học phần:** An toàn máy tính  
> **Đề tài:** Tái hiện Self-Propagation XSS Worm qua trường *Brief Description* (giới hạn 250 ký tự)  
> **Nhóm 3:** Nguyễn Đức Quang (23001927, nhóm trưởng) · Nguyễn Văn Tài (23001927) · Hà Minh Quang (23001916)  
> **Slide LaTeX:** `deliverables/slides_xss_worm.tex`  
> **Nguyên tắc:** toàn bộ demo chạy trên lab cục bộ `127.0.0.1`, tài khoản giả lập; không tấn công hệ thống thật.

---

## I. Phân công và thời lượng

| Thành viên | Slide | Nội dung | Thời lượng |
|---|---|---|---:|
| **Nguyễn Đức Quang** | 1, 6, 7, 10 | Mở đầu, kịch bản demo, kết quả demo, tổng kết & khai báo AI | **3:10** |
| **Nguyễn Văn Tài** | 2, 4, 5, 8 | Stored XSS, payload 48/250, kiến trúc, giải thích `x.js` | **3:25** |
| **Hà Minh Quang** | 3, 9, 10 | Worm & Samy/MySpace, đối chiếu thực tế, phòng chống | **3:05** |
| **Tổng** | 10 slide | Đã gồm thời gian chuyển cảnh; đệm ~20 giây | **~9:40 → 10:00** |

**Quy tắc chuyển cảnh:** mỗi người kết thúc bằng một câu nối tự nhiên, giới thiệu tên người tiếp theo.
Không đọc slide; chỉ nói ý chính, tay chỉ vào sơ đồ/ảnh.

---

## II. Lời thoại chi tiết

### Slide 1 — Mở đầu (0:00–0:35) · Quang

**Trên màn hình:** tiêu đề, tên 3 thành viên, hộp phạm vi an toàn màu xanh.

> "Kính thưa thầy và các bạn. Nhóm em gồm ba thành viên: em là Nguyễn Đức Quang, cùng hai bạn
> Nguyễn Văn Tài và Hà Minh Quang. Đề tài của nhóm là **tái hiện Self-Propagation XSS Worm** qua
> trường **Brief Description** bị giới hạn 250 ký tự.
>
> Toàn bộ demo chạy trên lab cục bộ `127.0.0.1` với tài khoản giả lập; nhóm không tấn công hệ thống
> thật. Mời bạn Tài trình bày cơ chế Stored XSS."

---

### Slide 2 — Stored XSS (0:35–1:25) · Tài

**Trên màn hình:** sơ đồ 4 bước Nhập → Lưu → Hiển thị → Thực thi; nhãn OWASP A03 · CWE-79.

> "Stored XSS là lỗi **OWASP A03 Injection**, mã **CWE-79**. Dữ liệu đi qua bốn bước:
>
> Một, kẻ tấn công nhập payload vào một trường người dùng — ở đây là Brief Description.
> Hai, server lưu nguyên văn payload vào kho dữ liệu.
> Ba, khi người khác xem hồ sơ, server lấy dữ liệu ra và render thẳng ra HTML mà **không mã hoá output**.
> Bốn, trình duyệt nạn nhân hiểu đó là script hợp lệ và thực thi trong phiên đăng nhập của nạn nhân.
>
> Khác với Reflected XSS chỉ ảnh hưởng qua URL, Stored XSS nằm sẵn trên server nên **mọi người xem đều
> bị**. Điểm chí tử nằm ở bước ba: thiếu output encoding. Mời bạn Minh Quang nói tiếp vì sao nó thành worm."

---

### Slide 3 — Từ XSS đến worm & sự kiện Samy/MySpace (1:25–2:30) · Minh Quang

**Trên màn hình:** bảng XSS thường vs XSS Worm; hộp sự kiện Samy 2005; 3 hành vi của worm.

> "XSS thường chỉ gây hại một lần. **XSS Worm** khác ở chỗ **tự nhân bản**: sau khi chạy, nó ghi lại
> chính nó vào hồ sơ nạn nhân, nên người xem tiếp theo lại bị lây. Về bản chất, đây là **XSS (CWE-79)**
> cộng với **CSRF (CWE-352)** — dùng chính phiên của nạn nhân để gửi request thay đổi dữ liệu.
>
> Trong thực tế, năm 2005, **Samy Kamkar** phát tán worm trên **MySpace** — một số bạn có thể nhớ nhầm
> thành 'NetSpace', nhưng tên đúng là MySpace. Worm lây **hơn 1 triệu hồ sơ trong chưa đầy 24 giờ**, tự
> kết bạn với Samy và chèn dòng 'Samy is my hero'. Cơ chế đúng như bài của nhóm: tự kết bạn, sửa hồ sơ,
> và chép lại payload.
>
> Trong lab, worm làm đúng **ba việc**: tự kết bạn với Samy, đổi About me thành 'Tài khoản này đã bị Hack
> bởi 23001927', và ghi lại payload vào Brief Description để lan tiếp."

---

### Slide 4 — Bài toán 250 ký tự & payload link-based (2:30–3:25) · Tài

**Trên màn hình:** payload 48 ký tự, bảng đếm ký tự, 3 mẹo rút gọn.

> "Self-contained worm thường dài trên 1.000 ký tự, không thể nhét vào 250. Nhóm dùng **link-based
> worm**: trong hồ sơ chỉ đặt một con trỏ:
>
> `<script src=http://127.0.0.1:8000/x.js></script>`
>
> Payload dài đúng **48/250 ký tự**. Toàn bộ logic nằm trong file `x.js` trên server attacker.
>
> Ba mẹo rút gọn: bỏ dấu nháy quanh URL, dùng tên file ngắn `x.js`, và dùng IP/cổng ngắn. Điều quan
> trọng: giới hạn 250 chỉ áp cho **chuỗi lưu trong hồ sơ**, không áp cho file JS được tải bằng request riêng."

---

### Slide 5 — Kiến trúc & vì sao script ngoài chạy được (3:25–4:10) · Tài

**Trên màn hình:** sơ đồ 3 thành phần: trình duyệt nạn nhân ↔ ứng dụng Elgg lab ↔ web server attacker.

> "Kiến trúc gồm ba thành phần: trình duyệt nạn nhân, ứng dụng Elgg lab ở cổng 5000, và web server của
> attacker ở cổng 8000.
>
> Khi Alice xem hồ sơ Samy, trình duyệt tải `x.js` từ cổng 8000. Theo chuẩn HTML, thẻ `<script src>`
> được phép tải **cross-origin**, nhưng khi chạy, nó chạy trong **origin của trang** — tức là cổng 5000.
> Vì vậy nó đọc được DOM, đọc được token CSRF và gửi POST kèm cookie phiên của Alice.
>
> Cần phân biệt ba tầng giới hạn: (1) độ dài trường 250 ký tự; (2) kích thước file ngoài không bị giới
> hạn; (3) việc mã có chạy hay không do CSP, output encoding và Same-Origin quyết định."

---

### Slide 6 — Kịch bản demo 5 bước (4:10–5:00) · Quang

**Trên màn hình:** 5 bước có mũi tên; lệnh `python3 lab/run_lab.py`.

> "Demo gồm năm bước.
>
> Một, chạy `python3 lab/run_lab.py` để bật app cổng 5000 và worm server cổng 8000.
> Hai, đăng nhập Samy, dán payload 48 ký tự vào Brief Description và Save.
> Ba, đăng nhập Alice, mở hồ sơ Samy. Trình duyệt tải `x.js` và worm chạy.
> Bốn, worm kết bạn với Samy, đổi About me và ghi lại payload vào Brief của Alice.
> Năm, đăng nhập Boby, mở hồ sơ Alice — Boby cũng bị lây.
>
> DevTools Network sẽ thấy `GET /x.js`, `POST /action/friends/add` và `POST /action/profile/edit`."

---

### Slide 7 — Kết quả demo (5:00–6:10) · Quang

**Trên màn hình:** ảnh hồ sơ Alice bị hack; ảnh Network; ảnh `/lab/state`.

> "Đây là kết quả trên lab. Hồ sơ Alice hiển thị About me: 'Tài khoản này đã bị Hack bởi 23001927'.
> Brief description trông trống, nhưng thực ra đang chứa lại đúng payload — đó là mầm để lây tiếp.
>
> Network có đủ ba request: tải `x.js`, kết bạn, và sửa hồ sơ. Sau đó Boby chỉ mở hồ sơ Alice cũng bị
> đổi y hệt. Đây là **self-propagation**: Boby không cần mở hồ sơ Samy.
>
> Lab đã được kiểm chứng bằng Chromium headless và bộ test end-to-end **27/27 PASS**. Nhóm không tuyên bố
> tấn công hệ thống thật; đây là kết quả trong môi trường lab cô lập."

---

### Slide 8 — Giải thích mã `x.js` (6:10–7:05) · Tài

**Trên màn hình:** 4 khối code: đọc token → tạo payload → gửi POST → redirect.

> "File `x.js` gồm bốn khối chính.
>
> Một, đọc `elgg.session.user` và `elgg.security.token` — token CSRF do chính trang nhúng.
> Hai, lấy `document.currentScript.src` để tái tạo đúng payload ban đầu, rồi ghép About me với MSV.
> Ba, gửi hai request bằng `fetch`: `POST /action/friends/add` để kết bạn, và `POST /action/profile/edit`
> để đổi About me và ghi lại payload. Fetch dùng `credentials: 'same-origin'` nên trình duyệt tự gửi
> cookie phiên.
> Bốn, tùy chọn redirect về hồ sơ nạn nhân sau 1,6 giây để dễ quay video.
>
> Điểm mấu chốt: worm **không đọc cookie**, nhưng trình duyệt vẫn tự gửi cookie same-origin. Vì vậy
> `HttpOnly` không cứu được nạn nhân."

---

### Slide 9 — Đối chiếu thực tế & phòng chống (7:05–8:20) · Minh Quang

**Trên màn hình:** bảng đối chiếu lab ↔ Samy/Elgg; bảng 4 lớp phòng chống.

> "Vì sao nói kết quả này đúng ngoài thực tế? Lab dùng đúng cùng một chuỗi: render không encode, trình
> duyệt thực thi script cross-origin trong origin của trang, script đọc token và gửi request same-origin,
> rồi tự chép payload. Đây chính là chuỗi mà Samy đã khai thác trên MySpace năm 2005 và là lỗi CWE-79 đã
> được ghi nhận trên Elgg nếu thiếu output encoding.
>
> Khác biệt chỉ là môi trường: localhost, dữ liệu giả, GUID 41. Trên Elgg thật, nếu Brief Description
> không escape, payload tương tự sẽ chạy. Nhóm chỉ kiểm chứng trong lab được phép, không tấn công thật.
>
> Phòng chống gồm bốn lớp: output encoding, sanitization, CSP `script-src 'self'`, và anti-CSRF +
> SameSite. Nhấn mạnh: **HttpOnly không đủ**, vì worm không cần đọc cookie."

---

### Slide 10 — Tổng kết, phân công, khai báo AI (8:20–9:40) · Minh Quang → Quang

**Trên màn hình:** 3 khối: kết luận, bảng phân công, khai báo AI mức 2.

> **Minh Quang:** "Tóm lại, nhóm đã tái hiện thành công Self-Propagation XSS Worm trong lab, chứng minh
> bằng ảnh chụp và 27/27 test. Đối chiếu với Samy/MySpace cho thấy cơ chế là thật. Bài học lớn nhất:
> **giới hạn độ dài không phải biện pháp bảo mật**."
>
> **Quang:** "Về phân công: em phụ trách tổng hợp, lab và demo; bạn Tài phụ trách Stored XSS, payload và
> web server; bạn Minh Quang phụ trách sơ đồ, slide, phòng chống và kết luận.
>
> Về AI: nhóm dùng ở **mức 2 — đồng sáng tạo**. Ý tưởng, phạm vi an toàn, phân công và quyết định kỹ
> thuật do nhóm quyết định; AI hỗ trợ soạn khung tài liệu, mã và kiểm thử; nhóm kiểm chứng, biên tập và
> chịu trách nhiệm cuối cùng.
>
> Nhóm em xin chân thành cảm ơn thầy và các bạn đã lắng nghe."

---

## III. Q&A dự phòng (không tính thời gian trình bày)

**1. Vì sao dùng `<script src>` thay vì `<img onerror>`?**  
`<img onerror>` vẫn dùng được, nhưng để tải file JS ngoài phải viết thêm `import()` hoặc tạo element
script động, làm payload dài hơn. `<script src>` ngắn nhất (48 ký tự) và tương thích rộng.

**2. Nếu ứng dụng chặn dấu cách thì sao?**  
Có thể thay dấu cách giữa `script` và `src` bằng `/` hoặc xuống dòng; HTML parser vẫn tách thuộc tính đúng.

**3. Vì sao HttpOnly không chặn được?**  
HttpOnly chỉ chặn JavaScript đọc `document.cookie`. Worm không đọc cookie; nó chạy same-origin và để
trình duyệt tự gửi cookie kèm `fetch`.

**4. Nếu có CSP `script-src 'self'` thì sao?**  
Worm bị chặn ngay ở bước tải `x.js` từ origin khác. Đây là lý do CSP là lớp phòng chống quan trọng.

**5. Vì sao 48 ký tự vẫn đủ?**  
Vì 48 ký tự chỉ là "con trỏ". Toàn bộ logic nằm ở `x.js`, file này được tải bằng request riêng nên không
bị giới hạn 250.

**6. Đây có phải tấn công thật không?**  
Không. Đây là lab cục bộ với tài khoản giả lập. Phần đối chiếu Samy/MySpace chỉ để chứng minh cơ chế;
nhóm không tấn công hệ thống thật.

---

## IV. Checklist trước khi trình bày

- [ ] Mở sẵn slide LaTeX/PDF và terminal đã `cd` vào thư mục dự án.
- [ ] Chạy trước `python3 lab/run_lab.py`, mở `http://127.0.0.1:5000/`.
- [ ] Mở sẵn DevTools Network + Console; mở sẵn `/lab/state`.
- [ ] Chuẩn bị payload trong clipboard: `<script src=http://127.0.0.1:8000/x.js></script>`.
- [ ] Đồng hồ bấm giờ: mốc 5:00 phải xong demo lý thuyết, 8:20 bắt đầu tổng kết.
- [ ] Nếu quá giờ: bỏ phần Q&A dự phòng, rút gọn slide 5 và slide 9.
