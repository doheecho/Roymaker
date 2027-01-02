#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 묶음마다 압축(모양은 줄이지 않는다). signs를 붙이면 간판 GLB도 덮어쓴다(로고를 넣은 뒤에는 붙이지 않는다 — 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요(gltf-transform이 든 폴더)"; exit 1; }
cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in land: street:_나무와길 museum:_본관 gallery:_회랑 monument:_광장 exhibits:_야외전시장 west:_서쪽 strip:_한강대로 tri:_삼각지동쪽 mong:_용산초 towers:_아파트; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_전쟁기념관${p##*:}.glb" 2>&1 | grep MB); done; rm "$ND/_p.mjs"
[ "$2" = signs ] && cp "$O/signs.glb" "$M/place_전쟁기념관_간판.glb"; true
