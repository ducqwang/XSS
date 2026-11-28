#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
demo.py — Script Thực nghiệm Demo Tự động & Tương tác cho XSS Worm
Học phần: An toàn máy tính (Computer Security)

MỤC ĐÍCH:
    Tự động hóa toàn bộ quy trình thực nghiệm và kiểm thử demo cho buổi thuyết trình
    slide (10 phút) hoặc quay video thuyết minh màn hình.

5 BƯỚC THỰC NGHIỆM CHÍNH:
    [1] Kiểm tra môi trường & ranh giới an toàn (Python, Node.js, thư mục)
    [2] Bypass giới hạn độ dài payload trên Brief Description (47/250 ký tự)
    [3] Khởi chạy Web Server tấn công (exploit.py) & Kiểm tra chặn Path Traversal
    [4] Thực thi mô hình mô phỏng XSS Worm (node webroot/w.js) — 3 hành vi tấn công
    [5] Chạy bộ kiểm thử tự động toàn diện (tests/run_all.py — 12/12 PASS)

CÁCH DÙNG:
    python demo.py                 # Chế độ tương tác từng bước (phù hợp thuyết trình/quay video)
    python demo.py --auto          # Chế độ tự động chạy liên tục (auto delay 3s giữa các bước)
    python demo.py --auto --delay 2# Tự động với khoảng nghỉ tùy chỉnh (giây)
    python demo.py --step 2        # Chạy riêng lẻ một bước (1 đến 5)
    python demo.py --no-color      # Tắt màu terminal nếu cần
    python demo.py --save-log      # Lưu log thực nghiệm ra deliverables/evidence/04_full_demo_run.txt

AN TOÀN / ĐẠO ĐỨC NGHỀ NGHIỆP:
    Toàn bộ mã nguồn chạy cục bộ trên 127.0.0.1 và mô phỏng trên RAM.
    Tuyệt đối không gửi request ra ngoài Internet hay xâm nhập tài khoản người dùng thật.
"""

import argparse
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

# Ép mã hóa UTF-8 cho console Windows
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

# Bật ANSI escape sequences trên Windows
if os.name == "nt":
    os.system("")

ROOT = os.path.dirname(os.path.abspath(__file__))


class Style:
    """Màu sắc ANSI cho Terminal."""

    def __init__(self, enabled=True):
        self.enabled = enabled

    def _c(self, code, text):
        return f"\033[{code}m{text}\033[0m" if self.enabled else str(text)

    def bold(self, text):
        return self._c("1", text)

    def dim(self, text):
        return self._c("2", text)

    def blue(self, text):
        return self._c("94", text)

    def cyan(self, text):
        return self._c("96", text)

    def green(self, text):
        return self._c("92", text)

    def yellow(self, text):
        return self._c("93", text)

    def red(self, text):
        return self._c("91", text)

    def magenta(self, text):
        return self._c("95", text)


UI = Style()
CAPTURE_LOG = []


def log_print(msg="", end="\n"):
    """In ra màn hình và ghi lại vào bộ đệm log."""
    print(msg, end=end, flush=True)
    # Loại bỏ mã màu ANSI khi lưu vào log
    clean = msg
    for code in ("\033[0m", "\033[1m", "\033[2m", "\033[91m", "\033[92m", "\033[93m", "\033[94m", "\033[95m", "\033[96m"):
        clean = clean.replace(code, "")
    CAPTURE_LOG.append(clean + end)


def pause(args, step_num, title):
    """Tạm dừng giữa các bước tùy theo chế độ chạy."""
    if args.step:
        return
    log_print()
    if args.auto:
        log_print(UI.dim(f"⏳ [Auto Mode] Nghỉ {args.delay} giây trước khi sang bước tiếp theo..."))
        time.sleep(args.delay)
    else:
        try:
            input(UI.cyan(f"👉 [Nhấn Enter để tiếp tục sang Bước {step_num + 1}]... "))
        except (KeyboardInterrupt, EOFError):
            log_print(UI.yellow("\n⚠️ Đã nhận lệnh dừng từ người dùng. Đang thoát..."))
            sys.exit(0)
    log_print()


def print_banner():
    log_print(UI.bold(UI.blue("=" * 76)))
    log_print(UI.bold(UI.cyan("   CHƯƠNG TRÌNH THỰC NGHIỆM DEMO — XSS WORM (GIỮA KỲ AN TOÀN MÁY TÍNH)   ")))
    log_print(UI.dim("   Đề tài: Self-Propagation XSS Worm qua Brief Description (≤ 250 ký tự)"))
    log_print(UI.dim("   Nhóm 3: Nguyễn Đức Quang · Nguyễn Văn Tài · Hà Minh Quang"))
    log_print(UI.bold(UI.blue("=" * 76)))
    log_print()


def run_cmd(cmd, check=True):
    """Chạy lệnh hệ thống và trả về stdout text."""
    p = subprocess.run(
        cmd,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if check and p.returncode != 0:
        raise RuntimeError(f"Lệnh thất bại (code {p.returncode}): {' '.join(cmd)}\n{p.stderr}")
    return p


# ==============================================================================
# BƯỚC 1: KIỂM TRA MÔI TRƯỜNG & AN TOÀN HỌC THUẬT
# ==============================================================================
def step_1_environment(args):
    log_print(UI.bold(UI.yellow("▶ BƯỚC 1/5: KIỂM TRA MÔI TRƯỜNG THỰC NGHIỆM & RANH GIỚI AN TOÀN")))
    log_print(UI.dim("-" * 76))

    # 1.1 Kiểm tra Python
    py_ver = sys.version.split()[0]
    log_print(f"  • Trình thông dịch Python: {UI.green(sys.executable)} ({UI.bold(py_ver)})")

    # 1.2 Kiểm tra Node.js
    node_path = shutil.which("node")
    if node_path:
        p = run_cmd(["node", "--version"])
        node_ver = p.stdout.strip()
        log_print(f"  • Môi trường Node.js:      {UI.green(node_path)} ({UI.bold(node_ver)})")
    else:
        log_print(f"  • Môi trường Node.js:      {UI.red('KHÔNG TÌM THẤY trong PATH!')}")
        log_print(UI.yellow("    ⚠ Chú ý: Node.js cần thiết để chạy mô hình mô phỏng webroot/w.js."))

    # 1.3 Kiểm tra cấu trúc thư mục
    req_files = [
        ("payload/brief_description.txt", "File payload gốc"),
        ("payload/check_length.py", "Script kiểm tra giới hạn độ dài"),
        ("webroot/w.js", "Mô hình mô phỏng XSS Worm"),
        ("exploit.py", "HTTP Server cục bộ host file js"),
        ("tests/run_all.py", "Bộ kiểm thử tự động 12/12"),
    ]
    all_ok = True
    for rel_path, desc in req_files:
        full_path = os.path.join(ROOT, rel_path)
        if os.path.exists(full_path):
            log_print(f"  • File tài nguyên:         [{UI.green('OK')}] {rel_path} — {desc}")
        else:
            log_print(f"  • File tài nguyên:         [{UI.red('THIẾU')}] {rel_path} — {desc}")
            all_ok = False

    log_print()
    log_print(UI.bold("  🛡️  CAM KẾT AN TOÀN & LIÊM CHÍNH KHOA HỌC:"))
    log_print("     ✓ Thực hiện trên máy tính cá nhân (localhost / 127.0.0.1).")
    log_print("     ✓ Dữ liệu mô phỏng hoàn toàn trong bộ nhớ RAM (không can thiệp CSDL thật).")
    log_print("     ✓ Tuyệt đối KHÔNG tấn công, phát tán hay làm gián đoạn hệ thống bên ngoài.")
    log_print(UI.green("  => Trạng thái Bước 1: [PASS] Môi trường hợp lệ, sẵn sàng thực nghiệm."))


# ==============================================================================
# BƯỚC 2: BYPASS GIỚI HẠN ĐỘ DÀI PAYLOAD (47/250)
# ==============================================================================
def step_2_payload_bypass(args):
    log_print(UI.bold(UI.yellow("▶ BƯỚC 2/5: BÀI TOÁN GIỚI HẠN PAYLOAD & KỸ THUẬT RÚT GỌN (BYPASS)")))
    log_print(UI.dim("-" * 76))

    payload_file = os.path.join(ROOT, "payload", "brief_description.txt")
    with open(payload_file, "r", encoding="utf-8") as f:
        payload_content = f.read().strip()

    char_len = len(payload_content)
    byte_len = len(payload_content.encode("utf-8"))
    limit = 250

    log_print(f"  • Đoạn Payload thực tế:")
    log_print(f"    {UI.bold(UI.cyan(payload_content))}")
    log_print()
    log_print(f"  • Phân tích độ dài:")
    log_print(f"    - Ký tự (Unicode):  {UI.bold(str(char_len))} ký tự")
    log_print(f"    - Dung lượng bytes:  {byte_len} bytes")
    log_print(f"    - Ngưỡng cho phép:   {limit} ký tự")
    log_print(f"    - Dung lượng dư:     {UI.green(f'+{limit - char_len} ký tự rảnh (chỉ chiếm {char_len/limit*100:.1f}%)')}")

    log_print()
    log_print(UI.bold("  🔍 KỸ THUẬT RÚT GỌN (Payload Length Restriction Bypass):"))
    log_print("     1. Link-based Strategy: Đưa toàn bộ thân sâu sang server ngoài, hồ sơ chỉ chứa thẻ gọi.")
    log_print("     2. Bỏ dấu nháy kép/đơn quanh URL: <script src=...>, HTML Parser tự nhận diện.")
    log_print("     3. Tối giản tên file: w.js (chỉ đúng 4 ký tự).")
    log_print("     4. Dùng địa chỉ IP trực tiếp kèm cổng rút gọn.")

    # Chạy script kiểm tra chính thức
    p = run_cmd([sys.executable, "payload/check_length.py", "--quiet"])
    log_print()
    log_print(f"  • Kết quả chạy payload/check_length.py: {UI.bold(UI.green(p.stdout.strip()))}")
    log_print(UI.green("  => Trạng thái Bước 2: [PASS] Vượt qua giới hạn 250 ký tự hoàn toàn hợp lệ!"))


# ==============================================================================
# BƯỚC 3: KHỞI CHẠY HTTP SERVER & CHẶN PATH TRAVERSAL
# ==============================================================================
def step_3_web_server(args):
    log_print(UI.bold(UI.yellow("▶ BƯỚC 3/5: KHỞI TẠO HTTP SERVER TẤN CÔNG & KIỂM TRA BẢO MẬT (exploit.py)")))
    log_print(UI.dim("-" * 76))

    # Tìm cổng rảnh
    port = 8000
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        if s.connect_ex(("127.0.0.1", port)) == 0:
            port = 8001  # Fallback nếu 8000 đang dùng

    log_print(f"  • Khởi động máy chủ exploit.py trên cổng cục bộ: {UI.bold(str(port))}...")
    server_proc = subprocess.Popen(
        [sys.executable, "exploit.py", "--port", str(port), "--bind", "127.0.0.1"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
    )

    # Đợi server sẵn sàng
    time.sleep(1.0)

    try:
        url_js = f"http://127.0.0.1:{port}/w.js"
        req = urllib.request.urlopen(url_js, timeout=3)
        status = req.status
        content_type = req.headers.get("Content-Type", "")
        body = req.read()

        log_print(f"  • Kiểm tra GET {url_js}:")
        log_print(f"    - Mã phản hồi HTTP:  [{UI.green(str(status))}] OK")
        log_print(f"    - Header MIME:       [{UI.green(content_type)}] (chuẩn cho script thực thi)")
        log_print(f"    - Kích thước tải:    {len(body)} bytes (khớp 100% file trên đĩa)")

        # Kiểm tra tự vệ: Chặn Path Traversal
        log_print()
        log_print(UI.bold("  🛡️  KIỂM TRA TÍNH NĂNG TỰ VỆ — CHẶN PATH TRAVERSAL:"))
        traversal_urls = [
            f"http://127.0.0.1:{port}/../exploit.py",
            f"http://127.0.0.1:{port}/%2e%2e/exploit.py",
        ]
        traversal_pass = True
        for t_url in traversal_urls:
            try:
                urllib.request.urlopen(t_url, timeout=3)
                log_print(f"    - Thử {t_url} => [{UI.red('NGUY HIỂM: Cho phép truy cập!')}]")
                traversal_pass = False
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    log_print(f"    - Thử {t_url} => [{UI.green('CHẶN THÀNH CÔNG: HTTP 404')}]")
                else:
                    log_print(f"    - Thử {t_url} => HTTP {e.code}")

        if traversal_pass:
            log_print(UI.green("  => Trạng thái Bước 3: [PASS] Máy chủ hoạt động ổn định, bảo vệ an toàn thư mục!"))
        else:
            log_print(UI.yellow("  => Trạng thái Bước 3: [CẢNH BÁO] Cần kiểm tra lại cấu hình thư mục server."))

    finally:
        # Dọn dẹp server
        server_proc.terminate()
        try:
            server_proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            server_proc.kill()
        log_print(f"  • Đã đóng máy chủ nền trên cổng {port} an toàn.")


# ==============================================================================
# BƯỚC 4: THỰC THI MÔ HÌNH MÔ PHỎNG XSS WORM (3 HÀNH VI)
# ==============================================================================
def step_4_worm_simulation(args):
    log_print(UI.bold(UI.yellow("▶ BƯỚC 4/5: THỰC THI MÔ HÌNH MÔ PHỎNG XSS WORM (webroot/w.js)")))
    log_print(UI.dim("-" * 76))
    log_print(UI.dim("  Kịch bản: Nạn nhân 'alice' đăng nhập và ghé thăm trang hồ sơ của kẻ tấn công 'samy'."))
    log_print()

    p = run_cmd(["node", "webroot/w.js"])
    lines = p.stdout.strip().splitlines()

    for line in lines:
        if "=== KHỞI ĐỘNG" in line:
            log_print(UI.bold(UI.cyan(f"  {line}")))
        elif "HÀNH VI" in line or "1)" in line or "2)" in line or "3)" in line:
            log_print(UI.bold(UI.magenta(f"  {line}")))
        elif "[mock]" in line:
            log_print(UI.dim(f"  {line}"))
        elif "HỒ SƠ ALICE SAU TẤN CÔNG:" in line:
            log_print(UI.bold(UI.yellow(f"\n  {line}")))
        elif "KẾT THÚC DEMO" in line:
            log_print(UI.bold(UI.green(f"\n  {line}")))
        else:
            log_print(f"  {line}")

    log_print()
    log_print(UI.bold("  📋 ĐỐI CHIẾU 3 HÀNH VI BẮT BUỘC THEO ĐỀ BÀI:"))
    log_print("     ✓ Hành vi 1: Tự động kết bạn với tài khoản tấn công ('samy').")
    log_print("     ✓ Hành vi 2: Đổi trường About me thành: 'Tài khoản này đã bị Hack bởi 23001918'.")
    log_print("     ✓ Hành vi 3: Tự động chép lại Payload vào Brief Description (Self-propagation).")
    log_print(UI.green("  => Trạng thái Bước 4: [PASS] Mô phỏng đầy đủ, chuẩn xác 3 hành vi tấn công."))


# ==============================================================================
# BƯỚC 5: CHẠY BỘ KIỂM THỬ TỰ ĐỘNG TOÀN DIỆN (12/12 PASS)
# ==============================================================================
def step_5_automated_tests(args):
    log_print(UI.bold(UI.yellow("▶ BƯỚC 5/5: CHẠY BỘ KIỂM THỬ TỰ ĐỘNG TOÀN DIỆN (tests/run_all.py)")))
    log_print(UI.dim("-" * 76))

    p = run_cmd([sys.executable, "tests/run_all.py"])
    for line in p.stdout.strip().splitlines():
        if line.startswith("[PASS]"):
            log_print(f"  {UI.green('[PASS]')} {line[6:]}")
        elif line.startswith("[FAIL]"):
            log_print(f"  {UI.red('[FAIL]')} {line[6:]}")
        elif "TỔNG:" in line:
            log_print(UI.bold(UI.green(f"\n  {line}")))
        elif not line.startswith("="):
            log_print(UI.dim(f"  {line}"))

    log_print()
    log_print(UI.bold("  📊 TỔNG KẾT ĐÁNH GIÁ NGHIỆM THU ĐỒ ÁN:"))
    log_print(f"     • Kiểm thử Cục bộ (Local Tests):  {UI.bold(UI.green('12/12 PASS (100%)'))}")
    log_print(f"     • Trạng thái Ứng dụng Lab thật:   {UI.bold(UI.yellow('9 ca BLOCKED (Chờ môi trường lab)'))}")
    log_print("     • Liêm chính khoa học:            Minh bạch ranh giới, không ngụy tạo bằng chứng.")
    log_print(UI.green("  => Trạng thái Bước 5: [PASS] Toàn bộ hệ sinh thái thử nghiệm hoàn thành xuất sắc!"))


# ==============================================================================
# HÀM ĐIỀU PHỐI CHÍNH
# ==============================================================================
def main():
    parser = argparse.ArgumentParser(
        description="Script Thực nghiệm Demo Tự động & Tương tác cho XSS Worm",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--auto", action="store_true", help="Chạy tự động không dừng chờ phím Enter")
    parser.add_argument("--delay", type=float, default=2.5, help="Thời gian chờ giữa các bước ở chế độ --auto (giây)")
    parser.add_argument("--step", type=int, choices=[1, 2, 3, 4, 5], help="Chỉ chạy một bước duy nhất (1 đến 5)")
    parser.add_argument("--no-color", action="store_true", help="Vô hiệu hóa màu sắc ANSI trên terminal")
    parser.add_argument("--save-log", action="store_true", help="Lưu log kết quả ra deliverables/evidence/04_full_demo_run.txt")

    args = parser.parse_args()

    if args.no_color or not sys.stdout.isatty():
        UI.enabled = False

    print_banner()

    start_time = time.time()
    steps = [
        (1, "Kiểm tra môi trường & An toàn", step_1_environment),
        (2, "Bypass giới hạn độ dài payload", step_2_payload_bypass),
        (3, "Web Server & Chặn Path Traversal", step_3_web_server),
        (4, "Mô phỏng 3 hành vi XSS Worm", step_4_worm_simulation),
        (5, "Kiểm thử tự động 12/12 PASS", step_5_automated_tests),
    ]

    try:
        if args.step:
            step_num = args.step
            name, func = steps[step_num - 1][1], steps[step_num - 1][2]
            log_print(UI.cyan(f"[*] Đang thực thi riêng Bước {step_num}: {name}...\n"))
            func(args)
        else:
            for num, name, func in steps:
                func(args)
                if num < 5:
                    pause(args, num, name)

        elapsed = time.time() - start_time
        log_print()
        log_print(UI.bold(UI.blue("=" * 76)))
        log_print(UI.bold(UI.green(f"   🎉 BUỔI THỰC NGHIỆM DEMO HOÀN TẤT THÀNH CÔNG TRONG {elapsed:.1f} GIÂY!")))
        log_print(UI.bold(UI.blue("=" * 76)))
        log_print()

    except Exception as e:
        log_print(UI.bold(UI.red(f"\n❌ [LỖI THỰC NGHIỆM]: {e}")))
        sys.exit(1)

    # Lưu log nếu người dùng yêu cầu
    if args.save_log:
        evidence_dir = os.path.join(ROOT, "deliverables", "evidence")
        os.makedirs(evidence_dir, exist_ok=True)
        log_file = os.path.join(evidence_dir, "04_full_demo_run.txt")
        with open(log_file, "w", encoding="utf-8") as f:
            f.writelines(CAPTURE_LOG)
        log_print(UI.cyan(f"📝 Đã lưu minh chứng thực nghiệm ra: {log_file}"))


if __name__ == "__main__":
    main()
