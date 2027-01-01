#!/bin/bash
# run.sh 출력폴더 [버전]: 두 산 모두 모델 → 압축 → 게임에 넣기. NODE_DIR = gltf-transform이 든 폴더
cd "$(dirname "$0")"; H="$PWD"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요"; exit 1; }; cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"
for k in mh dh; do SITEK=$k python3 build.py "$1" | grep -E "나무|재질"; done
for p in mh:무학봉공원 dh:대현산 gym:대현산체육관 park:대현산공영주차장 book:대현산숲속책쉼터; do (cd "$ND" && node _p.mjs "$1/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep MB; done; rm "$ND/_p.mjs"
for k in mh dh; do SITEK=$k python3 apply_map.py $2; done
