#!/bin/bash
# 전부 다시 만들기: NODE_DIR=… ./all.sh 출력폴더 버전
set -e; cd "$(dirname "$0")"; O=$1; for f in land houses towers park struct_; do python3 $f.py > /tmp/_$f.log || { tail -5 /tmp/_$f.log; exit 1; }; done; ./pack_all.sh "$O"; python3 apply_map.py "$2"
