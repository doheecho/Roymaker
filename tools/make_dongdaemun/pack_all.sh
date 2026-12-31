#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 땅·건물 GLB는 압축, 간판 GLB는 편집기에서 다시 열 수 있게 그대로(이미지를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H}
cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in tong:평화동화상가 plaza:패션타운광장 med:국립중앙의료원 south:을지로43길상가 west:훈련원공원방산 현대시티아울렛:현대시티아울렛 두타몰밀리오레:두타몰밀리오레 굿모닝시티:굿모닝시티 헬로apm:헬로apm; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_동대문_${p##*:}.glb" 2>&1 | grep MB); done; rm "$ND/_p.mjs"
[ "$2" = signs ] && cp "$O/signs.glb" "$M/place_동대문_간판.glb"; true
