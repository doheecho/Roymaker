#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 모델은 압축해서 models/로, 간판 GLB는 편집기에서 다시 열 수 있게 그대로(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요(gltf-transform이 든 폴더)"; exit 1; }; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
L="land_A:응봉신동아단지 land_H:금호현대단지 land_D:응봉대림2차단지 land_B:행당신동아단지 sangaA:응봉신동아상가 police:응봉파출소 sangaH:현대종합상가 church:천성교회"
for n in 101 102 103 104; do L="$L D_A$n:응봉신동아$n"; done; for n in 101 102 103 104 105 106 107 108 109; do L="$L D_H$n:금호현대$n"; done; for n in 101 102 103; do L="$L D_D$n:응봉대림2차$n"; done; for n in 101 102 103 104 105 106 107 108; do L="$L D_B$n:행당신동아$n"; done
for p in $L; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep MB; done
rm "$ND/_p.mjs"; [ "$2" = signs ] && cp "$O/signs.glb" "$M/place_응봉네단지간판.glb"; true
