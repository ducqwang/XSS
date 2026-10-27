#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_length.py — Kiểm tra độ dài payload Brief Description (giới hạn 250 ký tự).

CÁCH CHẠY:
    python payload/check_length.py
    python payload/check_length.py --file payload/brief_description.txt --limit 250

Script đọc file payload, bỏ ký tự xuống dòng ở cuối, đếm SỐ KÝ TỰ thực tế,
so với giới hạn và in kết quả PASS/FAIL. Không thực hiện hành vi tấn công nào.
"""

import argparse
import os
import sys

# Ép stdout/stderr dùng UTF-8 để in được tiếng Việt trên Windows console (cp1252).
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

EXPLANATION = """\
VÌ SAO THAM CHIẾU FILE JS NGOÀI GIÚP GIẢM ĐỘ DÀI PAYLOAD?
  - Self-contained worm phải nhét TOÀN BỘ mã JS vào trường hồ sơ -> thường
    trên 1000 ký tự, vượt xa giới hạn 250.
  - Link-based worm chỉ đặt MỘT con trỏ <script src=...> trong hồ sơ; toàn bộ
    logic nằm trong file w.js đặt trên web server ngoài.
  - Nhờ đó trường Brief Description chỉ còn vài chục ký tự, dễ lọt giới hạn 250.
  - Rút gọn thêm: bỏ dấu nháy quanh URL, dùng IP + cổng ngắn + tên file ngắn (w.js).

LƯU Ý (ba giới hạn khác nhau — xem docs/architecture.md mục 2.1):
  - 250 ký tự là giới hạn ĐỘ DÀI TRƯỜNG dữ liệu (chuỗi lưu trong hồ sơ).
  - File w.js ngoài KHÔNG bị giới hạn này (tải qua request HTTP riêng).
  - Việc mã CÓ CHẠY hay không do CSP/encoding/Same-Origin quyết định, không
    liên quan độ dài.

GIẢ ĐỊNH CÁCH ĐẾM: script đếm theo SỐ ĐIỂM MÃ Unicode (len() của Python) sau
khi bỏ ký tự xuống dòng ở cuối file; giữ nguyên khoảng trắng/ký tự bên trong.
Nếu ứng dụng lab đếm theo byte hoặc theo đơn vị khác, cần kiểm lại trên app thật.
"""


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Kiểm tra độ dài payload <= giới hạn.")
    default_file = os.path.join(os.path.dirname(__file__), "brief_description.txt")
    parser.add_argument("--file", default=default_file, help="Đường dẫn file payload")
    parser.add_argument("--limit", type=int, default=250, help="Giới hạn ký tự (mặc định 250)")
    parser.add_argument("--quiet", action="store_true", help="Chỉ in PASS/FAIL")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])

    if not os.path.isfile(args.file):
        sys.stderr.write("[LỖI] Không tìm thấy file payload: %s\n" % args.file)
        return 2

    with open(args.file, "r", encoding="utf-8") as fh:
        raw = fh.read()

    # Payload thực tế = nội dung sau khi bỏ ký tự xuống dòng ở cuối file.
    payload = raw.rstrip("\r\n")
    length = len(payload)
    ok = length <= args.limit

    if not args.quiet:
        sys.stdout.write("Payload : %s\n" % payload)
        sys.stdout.write("Độ dài  : %d ký tự\n" % length)
        sys.stdout.write("Giới hạn: %d ký tự\n" % args.limit)
        sys.stdout.write("\n" + EXPLANATION + "\n")

    sys.stdout.write(
        "[%s] Độ dài %d/%d ký tự\n" % ("PASS" if ok else "FAIL", length, args.limit)
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
