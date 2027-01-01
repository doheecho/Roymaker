#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 모델은 압축해 models/에, 간판은 편집기에서 다시 열 수 있게 그대로. 로고를 넣은 뒤에는 signs를 붙이지 않는다(덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in apt:힐스테이트서울숲리버 danji:힐스테이트서울숲리버단지 near:금호스포츠센터일대 west:금호로서쪽주택 hill:응봉산; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb") 2>&1 | grep "MB$"; done; rm "$ND/_p.mjs"
[ "$2" = signs ] && cp "$O/signs.glb" "$M/place_힐스테이트서울숲리버간판.glb"; true
