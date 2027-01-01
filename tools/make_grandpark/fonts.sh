#!/bin/bash
# fonts.sh 원본폴더: 간판에 쓴 글자만 남긴 글꼴(모두 OFL)을 fonts/에 만든다. 원본은 npm @fontsource/* 의 woff2를 ttf로 바꾼 것
cd "$(dirname "$0")"; mkdir -p fonts; T=$(cat west.py east.py south.py | python3 -c "import sys; print(''.join(sorted({c for c in sys.stdin.read() if 0xac00 <= ord(c) <= 0xd7a3})))")
for f in "$1"/*.ttf; do pyftsubset "$f" --text="$T ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 &'’·.,()!?:+-" --output-file=fonts/$(basename "$f"); done; du -sh fonts
