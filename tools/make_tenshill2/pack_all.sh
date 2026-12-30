#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 땅·건물 GLB는 압축, 간판 GLB는 편집기에서 다시 열 수 있게 그대로(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}
cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in danji:텐즈힐2단지 후문:텐즈힐2후문 이암요양원:이암요양원 왕십리중앙교회:왕십리중앙교회 주민센터:텐즈힐2주민센터; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb"); done; rm "$ND/_p.mjs"
[ "$2" = signs ] && cp "$O/signs.glb" "$M/place_텐즈힐2간판.glb"; true
