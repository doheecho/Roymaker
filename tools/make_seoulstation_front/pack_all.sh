#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 땅·건물 GLB는 압축, 간판 GLB는 편집기에서 다시 열 수 있게 그대로(이미지를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H}
cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in gate:숭례문 cen:환승센터 sev:세브란스그랜드센트럴 north:숭례문남쪽 west:세종대로서쪽 toe:메트로타워남산 huam:후암로; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_서울역앞_${p##*:}.glb" 2>&1 | grep MB); done; rm "$ND/_p.mjs"
cp "$O/midstop.glb" "$M/asset_중앙차로정류장.glb"
[ "$2" = signs ] && cp "$O/signs.glb" "$M/place_서울역앞_간판.glb"; true
