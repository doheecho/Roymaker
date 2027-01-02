#!/bin/bash
# 모델 여덟 개를 만들어 models/에 넣고 땅·도로·장소를 입힌다: NODE_DIR=node_modules가 있는 폴더 ./run.sh [버전]  (원본은 $OUT, 기본 /tmp/kookmin)
set -e; cd "$(dirname "$0")"; O=${OUT:-/tmp/kookmin}; mkdir -p $O; M=../../models; python3 campus.py $O; python3 buildings.py $O
cp ../make_lottetower/pack.mjs "$NODE_DIR/_pack.mjs"; p() { node "$NODE_DIR/_pack.mjs" $O/$1.glb "$M/place_국민대학교_$2.glb"; }
p ground 땅; p yard 시설; p trees 나무; p north 북악관조형관; p mid 국제관경영관; p west 도서관공학관; p south 복지관미래관; p east 과학관생활관; rm "$NODE_DIR/_pack.mjs"
python3 apply_map.py $1
