#!/bin/bash
# run.sh 출력폴더 [버전] [모델 ver]: 모델 → 압축 → 게임에 넣기(다시 돌려도 된다). NODE_DIR = node_modules(@gltf-transform·meshoptimizer)가 있는 폴더
set -e; O=$(realpath -m "$1"); H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; M="$H/../../models"; cd "$H"; mkdir -p "$O"; python3 build.py "$O"
cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"; cp split_owner.mjs "$ND/_s.mjs"
for p in bb:백범광장 top:위광장 climb:오름길 ahn:안중근의사기념관 lib:남산도서관 exh:유적전시관; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_남산공원_${p##*:}.glb"); done
(cd "$ND" && node _s.mjs "$M/place_남산도서관.glb" "$M/place_남산공원_교육연구정보원.glb" | tail -1); rm "$ND/_p.mjs" "$ND/_s.mjs"; python3 apply_map.py $2 $3
