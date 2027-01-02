#!/bin/bash
# 서울시립대 모델을 모두 만들어 models/에 넣고 땅·길·장소를 입힌다: NODE_DIR=…(@gltf-transform, meshoptimizer, @fontsource/montserrat이 든 node_modules의 윗폴더) ./run.sh 버전 [signs]
# signs를 붙이면 간판 GLB도 새로 만든다(편집기로 넣은 로고가 지워진다 — 로고를 넣은 뒤에는 붙이지 않는다)
set -e; cd "$(dirname "$0")"; O=${OUT:-/tmp/uos}; mkdir -p $O; M=../../models; export FONT_DIR=${FONT_DIR:-$NODE_DIR/node_modules/@fontsource}
python3 blds.py $O; python3 campus.py $O; python3 signs.py $O; cp pack.mjs "$NODE_DIR/_pack.mjs"; p() { node "$NODE_DIR/_pack.mjs" $O/$1.glb "$M/place_서울시립대_$2.glb"; }
p stadium 운동장; p props 시설; for a in 서 가운데 동; do p ground_$a 땅$a; p trees_$a 나무$a; done; { [ "$2" = signs ] || [ ! -f "$M/place_서울시립대_간판.glb" ]; } && cp $O/signs.glb "$M/place_서울시립대_간판.glb"
python3 -c "import blds; [print(k, v) for k, v in blds.ALL.items()]" | while read k v; do p $k $v; done; rm "$NODE_DIR/_pack.mjs"; python3 apply_map.py $1 $O
