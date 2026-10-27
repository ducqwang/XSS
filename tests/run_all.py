#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
run_all.py — Bộ kiểm thử cục bộ tự động cho project (chỉ dùng thư viện chuẩn).

Chạy toàn bộ kiểm tra có thể thực hiện mà KHÔNG cần ứng dụng lab thật:
  - Cú pháp Python (py_compile) và JavaScript (node --check)
  - check_length.py: PASS / FAIL / file thiếu (kiểm tra exit code)
  - Mô phỏng w.js (node) + nhánh input không hợp lệ (không ném lỗi)
  - w.js không chứa lời gọi mạng thực
  - HTTP server cục bộ (127.0.0.1): 200 + Content-Type, khớp nội dung đĩa,
    404 cho đường dẫn lạ, chặn path traversal

CÁCH CHẠY:
    python tests/run_all.py
Thoát với mã 0 nếu tất cả PASS, khác 0 nếu có kiểm tra thất bại.
AN TOÀN: chỉ thao tác trên localhost và dữ liệu giả lập, không gọi ra Internet.
"""

import os
import socket
import subprocess
import sys
import time
import urllib.request
import urllib.error

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
RESULTS = []  # (name, ok, detail)


def record(name, ok, detail=""):
    RESULTS.append((name, ok, detail))
    status = "PASS" if ok else "FAIL"
    print("[%s] %s%s" % (status, name, (" — " + detail) if detail else ""))


def run(cmd, **kw):
    kw.setdefault("cwd", ROOT)
    kw.setdefault("capture_output", True)
    kw.setdefault("text", True)
    kw.setdefault("encoding", "utf-8")
    return subprocess.run(cmd, **kw)


def have_node():
    try:
        return run(["node", "--version"]).returncode == 0
    except FileNotFoundError:
        return False


def free_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def http_get(url):
    """Trả (status, headers, body_bytes). Dùng cho localhost, không theo redirect ngoài."""
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()


# ---------------------------------------------------------------- Python syntax
def test_python_syntax():
    r = run([PY, "-m", "py_compile", "exploit.py", "payload/check_length.py", "tests/run_all.py"])
    record("Cú pháp Python (py_compile)", r.returncode == 0, r.stderr.strip()[:200])


# ---------------------------------------------------------------- JS syntax
def test_js_syntax(node_ok):
    if not node_ok:
        record("Cú pháp JS (node --check)", False, "BỎ QUA: không có Node.js")
        return
    r = run(["node", "--check", "webroot/w.js"])
    record("Cú pháp JS (node --check)", r.returncode == 0, r.stderr.strip()[:200])


# ---------------------------------------------------------------- check_length
def test_check_length():
    r = run([PY, "payload/check_length.py", "--quiet"])
    record("check_length PASS (exit 0)", r.returncode == 0 and "PASS" in r.stdout, r.stdout.strip())

    r = run([PY, "payload/check_length.py", "--quiet", "--limit", "40"])
    record("check_length FAIL khi limit=40 (exit 1)", r.returncode == 1 and "FAIL" in r.stdout, r.stdout.strip())

    r = run([PY, "payload/check_length.py", "--quiet", "--file", "payload/__nope__.txt"])
    record("check_length file thiếu (exit 2)", r.returncode == 2)


# ---------------------------------------------------------------- w.js sim
def test_wjs_sim(node_ok):
    if not node_ok:
        record("Mô phỏng w.js", False, "BỎ QUA: không có Node.js")
        return
    r = run(["node", "webroot/w.js"])
    out = r.stdout
    need = [
        "kết bạn: 'alice' -> 'samy'",
        "Tài khoản này đã bị Hack bởi 23001918",
        "self-propagation",
        "KẾT THÚC DEMO",
    ]
    missing = [s for s in need if s not in out]
    record("Mô phỏng w.js có đủ các bước", not missing,
           "thiếu: %s" % missing if missing else "đủ kết bạn/About me/Brief/kết thúc")


def test_wjs_invalid_input(node_ok):
    if not node_ok:
        record("w.js xử lý input không hợp lệ", False, "BỎ QUA: không có Node.js")
        return
    snippet = ("global.window={};require('./webroot/w.js');"
               "global.window.wjsDemo.simulateWormOnVictim('ghost','samy');"
               "console.log('NOTHROW');")
    r = run(["node", "-e", snippet])
    ok = r.returncode == 0 and "NOTHROW" in r.stdout and "LỖI MÔ PHỎNG" in r.stdout
    record("w.js victim không tồn tại → không ném lỗi", ok, r.stderr.strip()[:150])


def test_wjs_no_network():
    with open(os.path.join(ROOT, "webroot", "w.js"), "r", encoding="utf-8") as fh:
        src = fh.read()
    # Dấu hiệu gọi mạng THỰC (có dấu mở ngoặc / tham chiếu module net)
    bad = []
    for sig in ["fetch(", "XMLHttpRequest(", "new XMLHttpRequest",
                "http.request(", "https.request(", "require('http", 'require("http',
                "require('net", 'require("net']:
        if sig in src:
            bad.append(sig)
    record("w.js KHÔNG gọi mạng thực", not bad, "khớp: %s" % bad if bad else "sạch")


# ---------------------------------------------------------------- HTTP server
def test_http_server():
    port = free_port()
    proc = subprocess.Popen(
        [PY, "exploit.py", "--port", str(port), "--bind", "127.0.0.1"],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
    )
    base = "http://127.0.0.1:%d" % port
    try:
        # Chờ server sẵn sàng (tối đa ~5s)
        ready = False
        for _ in range(50):
            try:
                st, _h, _b = http_get(base + "/w.js")
                ready = True
                break
            except Exception:
                time.sleep(0.1)
        if not ready:
            record("HTTP server khởi động", False, "không phản hồi sau 5s")
            return

        st, hdr, body = http_get(base + "/w.js")
        ctype = hdr.get("Content-Type", hdr.get("Content-type", ""))
        record("Server trả w.js 200 + Content-Type JS",
               st == 200 and "javascript" in ctype.lower(),
               "status=%s ctype=%s" % (st, ctype))

        with open(os.path.join(ROOT, "webroot", "w.js"), "rb") as fh:
            disk = fh.read()
        record("Nội dung trả về khớp đĩa (byte-for-byte)", body == disk,
               "len http=%d disk=%d" % (len(body), len(disk)))

        st, _h, _b = http_get(base + "/khong-ton-tai.js")
        record("Đường dẫn lạ trả 404", st == 404, "status=%s" % st)

        codes = []
        for p in ["/../exploit.py", "/..%2f..%2fexploit.py", "/%2e%2e/exploit.py"]:
            try:
                st, _h, _b = http_get(base + p)
            except Exception as e:
                st = "ERR:%s" % e
            codes.append((p, st))
        blocked = all(c == 404 for _p, c in codes)
        record("Chặn path traversal (ngoài webroot → 404)", blocked, str(codes))
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


def main():
    print("=" * 64)
    print("RUN_ALL — kiểm thử cục bộ (localhost + dữ liệu giả lập)")
    print("Python: %s" % sys.version.split()[0])
    node_ok = have_node()
    print("Node.js: %s" % ("có" if node_ok else "KHÔNG có"))
    print("=" * 64)

    test_python_syntax()
    test_js_syntax(node_ok)
    test_check_length()
    test_wjs_sim(node_ok)
    test_wjs_invalid_input(node_ok)
    test_wjs_no_network()
    test_http_server()

    print("=" * 64)
    passed = sum(1 for _n, ok, _d in RESULTS if ok)
    total = len(RESULTS)
    print("TỔNG: %d/%d PASS" % (passed, total))
    failed = [n for n, ok, _d in RESULTS if not ok]
    if failed:
        print("THẤT BẠI: %s" % failed)
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
