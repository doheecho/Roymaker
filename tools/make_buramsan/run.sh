#!/bin/bash
# run.sh 출력폴더 [버전]: 모델 → 압축 → 게임에 넣기. NODE_DIR = gltf-transform이 든 폴더
cd "$(dirname "$0")"; H="$PWD"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요"; exit 1; }; cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"
python3 build.py "$1" | grep -E "나무|재질"
for p in park:불암산힐링타운 gal:불암산아트포레갤러리 bf:불암산나비정원 cafe:불암산카페포레스트 heal:불암산산림치유센터 kids:불암산유아숲체험장 pic:불암산피크닉장 gong:동북선공사장가림막; do (cd "$ND" && node _p.mjs "$1/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep MB; done; rm "$ND/_p.mjs"
python3 apply_map.py $2
