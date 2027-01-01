#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 건물 GLB는 압축, 간판 GLB는 편집기에서 다시 열 수 있게 그대로(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요(gltf-transform이 든 폴더)"; exit 1; }; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in land:베네치아땅 mall:베네치아메가몰 t101:황학롯데캐슬101 t102:황학롯데캐슬102 t103:황학롯데캐슬103 t104:황학롯데캐슬104 t105:황학롯데캐슬105 t106:황학롯데캐슬106; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep MB; done
rm "$ND/_p.mjs"; [ "$2" = signs ] && cp "$O/signs.glb" "$M/place_베네치아간판.glb"; true
