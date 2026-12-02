#!/usr/bin/env bash
# Biên dịch slide LaTeX. Chạy: bash deliverables/build_slides.sh
set -euo pipefail
cd "$(dirname "$0")"

if command -v latexmk >/dev/null 2>&1; then
  latexmk -xelatex -interaction=nonstopmode -halt-on-error slides_xss_worm.tex
elif command -v xelatex >/dev/null 2>&1; then
  xelatex -interaction=nonstopmode -halt-on-error slides_xss_worm.tex
  xelatex -interaction=nonstopmode -halt-on-error slides_xss_worm.tex
elif command -v lualatex >/dev/null 2>&1; then
  lualatex -interaction=nonstopmode -halt-on-error slides_xss_worm.tex
  lualatex -interaction=nonstopmode -halt-on-error slides_xss_worm.tex
else
  echo "Chưa có XeLaTeX/LuaLaTeX/latexmk." >&2
  echo "Cài TeX Live (gói beamer, tikz, listings, fontspec) rồi chạy lại." >&2
  exit 1
fi

echo "Xong: deliverables/slides_xss_worm.pdf"
