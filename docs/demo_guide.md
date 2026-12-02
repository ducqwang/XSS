# Hướng dẫn chạy demo (Windows PowerShell)

> Tất cả lệnh dưới đây đã được **chạy và xác minh** trên Windows 11, Python 3.11.9, Node.js v18.20.8.
> Demo là **mô phỏng cục bộ** + kiểm thử HTTP server trên `127.0.0.1`; **không** tấn công hệ thống thật.

## 0. Chạy nhanh toàn bộ thực nghiệm bằng 1 lệnh (Khuyên dùng)

Dự án đã tích hợp sẵn script thực nghiệm demo tự động hóa toàn diện 5 bước:
```powershell
# Chế độ tương tác từng bước (phù hợp khi thuyết trình slide hoặc quay video có dừng giải thích)
python demo.py
# hoặc trên PowerShell:
.\demo.ps1

# Chế độ tự động chạy mượt mà từ đầu đến cuối (mỗi bước tự dừng 2 giây)
python demo.py --auto --delay 2

# Chạy riêng lẻ một bước bất kỳ (ví dụ: Bước 2 kiểm tra bypass payload 47/250)
python demo.py --step 2

# Chạy và tự động xuất file log minh chứng ra deliverables/evidence/
python demo.py --auto --save-log
```

---

## 1. Hướng dẫn chạy thủ công từng lệnh độc lập

Dành cho trường hợp muốn thao tác và quan sát chi tiết từng lệnh riêng rẽ.

### Điều kiện tiên quyết
- Windows có **Python 3** và **Node.js** trong PATH. Kiểm tra:
  ```powershell
  python --version
  node --version
  ```
  Kỳ vọng: `Python 3.11.9` (hoặc 3.x), `v18.20.8` (hoặc 18.x+).
- Mở PowerShell tại thư mục dự án:
  ```powershell
  cd "D:\Computer Security"
  ```

## 1. Kiểm tra độ dài payload (T1)
```powershell
python payload/check_length.py
```
**Kỳ vọng:** in payload, phần giải thích, và dòng cuối `[PASS] Độ dài 47/250 ký tự`.
Bản gọn (chỉ PASS/FAIL): `python payload/check_length.py --quiet`.

## 2. Chạy mô hình mô phỏng worm (T10)
```powershell
node webroot/w.js
```
**Kỳ vọng:** log các bước — "kết bạn: 'alice' -> 'samy'", "Đổi About me", "Ghi lại payload ... (self-propagation)",
kết quả hồ sơ `alice` (friends=["samy"], About me = "Tài khoản này đã bị Hack bởi 23001927", infected=true),
và dòng cuối `KẾT THÚC DEMO — không có request thật nào được gửi`.

## 3. Khởi động HTTP server host w.js (T11)
```powershell
python exploit.py --port 8000 --bind 127.0.0.1
```
**Kỳ vọng:** in `[OK] Đang phục vụ thư mục ... http://127.0.0.1:8000/` và giữ chạy (không trả prompt).
Mở trình duyệt hoặc terminal khác truy cập: `http://127.0.0.1:8000/w.js` → thấy nội dung file w.js.

### Truy cập bằng PowerShell (terminal thứ hai)
```powershell
(Invoke-WebRequest -Uri "http://127.0.0.1:8000/w.js" -UseBasicParsing).StatusCode      # 200
(Invoke-WebRequest -Uri "http://127.0.0.1:8000/w.js" -UseBasicParsing).Headers['Content-Type']  # application/javascript
```

### Dừng server
- Nếu chạy foreground: nhấn **Ctrl + C** → in `[OK] Đã dừng server.`
- Nếu chạy bằng `Start-Process` (nền): `Stop-Process -Id <PID> -Force`.

### Cách chạy server ở nền rồi kiểm tra, rồi dừng (một mạch — đã xác minh)
```powershell
$p = Start-Process -FilePath "python" -ArgumentList "exploit.py","--port","8000","--bind","127.0.0.1" -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 2
Invoke-WebRequest -Uri "http://127.0.0.1:8000/w.js" -UseBasicParsing | Select-Object StatusCode, @{n='CType';e={$_.Headers['Content-Type']}}
Stop-Process -Id $p.Id -Force
```

## 4. Chạy toàn bộ kiểm thử tự động (T16)
```powershell
python tests/run_all.py
```
**Kỳ vọng:** danh sách `[PASS] ...` và dòng cuối `TỔNG: 12/12 PASS`. Mã thoát 0.

## 5. Xử lý lỗi phổ biến
| Hiện tượng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `python: command not found` | Python không trong PATH | Cài Python 3 và chọn "Add to PATH", hoặc dùng `py` thay `python` |
| `node: command not found` | Node.js chưa cài | Cài Node.js LTS |
| Server báo `WinError 10048` / "địa chỉ đang dùng" | Cổng đang bận | Chạy lại với `--port` khác, vd `--port 8001` |
| `[LỖI] Không tìm thấy thư mục gốc` | Chạy sai thư mục | `cd "D:\Computer Security"` rồi chạy lại |
| Chữ tiếng Việt bị lỗi font trong console | Code page cũ | Các script đã ép UTF-8; nếu vẫn lỗi, chạy `chcp 65001` trước |
| `Invoke-WebRequest` lỗi kết nối | Server chưa kịp khởi động | Tăng `Start-Sleep` hoặc đợi thấy dòng `[OK] Đang phục vụ...` |

## 6. Ảnh chụp màn hình nên lưu cho báo cáo
> Chụp từ **chính mô hình/terminal chạy thật** của nhóm. Đây là **ảnh minh họa mô phỏng cục bộ**, KHÔNG phải
> ảnh khai thác trên ứng dụng lab thật — ghi chú rõ điều này dưới mỗi ảnh.

1. `python --version` + `node --version` (môi trường).
2. Kết quả `python payload/check_length.py` (dòng `[PASS] 47/250`).
3. Log `node webroot/w.js` (các bước mô phỏng + "không có request thật nào được gửi").
4. Màn hình `exploit.py` đang phục vụ (`[OK] Đang phục vụ thư mục ...`).
5. Trình duyệt mở `http://127.0.0.1:8000/w.js` hiển thị nội dung file.
6. Kết quả `python tests/run_all.py` (`12/12 PASS`).
7. (Tùy chọn) sơ đồ Mermaid trong `docs/architecture.md` render ra ảnh để chèn slide.

> Bản log văn bản thật của các lệnh trên đã được lưu sẵn trong `deliverables/evidence/` để đối chiếu
> (đó là **log văn bản**, không phải ảnh — nhóm vẫn nên tự chụp màn hình để đưa vào slide/video).
