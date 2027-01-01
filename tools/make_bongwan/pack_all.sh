#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 건물 묶음마다 압축(모양은 줄이지 않는다), 간판 GLB는 그대로 복사(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요(gltf-transform이 든 폴더)"; exit 1; }
cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in land: small:_골목 con:_공사장 kcci:_상공회의소 shin:_신한은행부영 main:_본관태평로빌딩 bt:_부영태평빌딩 seo:_서소문로 west:_서쪽; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_삼성본관일대${p##*:}.glb" 2>&1 | grep MB); done; rm "$ND/_p.mjs"
[ "$2" = signs ] && cp "$O/signs.glb" "$M/place_삼성본관일대간판.glb"; true
