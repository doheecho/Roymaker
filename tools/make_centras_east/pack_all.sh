#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 땅·상가·새 건물 GLB는 압축, 간판 GLB는 편집기에서 다시 열 수 있게 그대로(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
# 남쪽 GLB 3개까지 넣으려면 SO=morph_s.py가 만든 폴더, 동 16개는 glbs.sh
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}
cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in danji:센트라스동쪽단지 shops:센트라스동쪽상가 samsung:삼성교회 dosun:도선고등학교 kkot:꽃재교회; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb"); done
[ -n "$SO" ] && for k in 센트라스129 센트라스153타워 베스티안병원; do (cd "$ND" && node _p.mjs "$SO/$k.glb" "$M/place_$k.glb"); done
rm "$ND/_p.mjs"; [ "$2" = signs ] && cp "$O/signs.glb" "$M/place_센트라스동쪽간판.glb"; true
