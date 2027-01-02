#!/bin/bash
# run.sh 출력폴더 [버전]: 모델 → 압축 → 게임에 넣기. NODE_DIR = gltf-transform이 든 폴더
cd "$(dirname "$0")"; H="$PWD"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요"; exit 1; }; cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"
python3 build.py "$1" | grep -E "나무|재질"
for p in hi:흥인지문공원땅 ih:낙산성곽길땅 ns:낙산공원땅 nb:낙산성곽북쪽땅 mus:한양도성박물관; do (cd "$ND" && node _p.mjs "$1/${p%%:*}.glb" "$M/place_${p##*:}.glb") 2>/dev/null | grep MB; done; rm "$ND/_p.mjs"
python3 apply_map.py $2
