#!/bin/bash
# 한꺼번에: ./all.sh 출력폴더 [signs]  (NODE_DIR = node_modules가 있는 폴더)
cd "$(dirname "$0")"; python3 build.py "$1" | grep -v KB && python3 busstop.py "$1" >/dev/null && ./pack_all.sh "$1" $2 && python3 apply_map.py
