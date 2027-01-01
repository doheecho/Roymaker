#!/bin/bash
# run_gh.sh 출력폴더 [버전]: 응봉근린공원(금호산) 모델 → 압축 → 게임에 넣기. NODE_DIR = gltf-transform이 든 폴더
cd "$(dirname "$0")"; H="$PWD"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요"; exit 1; }; cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"
SITEK=gh python3 build.py "$1" | grep -E "나무|재질|삼각형"
for p in gh:응봉근린공원 mak:금호터널입구막음; do (cd "$ND" && node _p.mjs "$1/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep MB; done; rm "$ND/_p.mjs"
[ -n "$NOMAP" ] || SITEK=gh python3 apply_map.py $2
