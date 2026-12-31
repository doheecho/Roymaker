#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 건물 GLB는 압축, 간판 GLB는 편집기에서 다시 열 수 있게 그대로(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in land:성동고일대땅 school:성동고등학교본관 sindang:신당초등학교 boh:중구보훈회관 north:성동고북쪽상가 west:신당동주택가서쪽 south:신당동주택가남쪽 east:신당동주택가동쪽; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep MB; done
rm "$ND/_p.mjs"; [ "$2" = signs ] && cp "$O/signs.glb" "$M/place_성동고일대간판.glb"; true
