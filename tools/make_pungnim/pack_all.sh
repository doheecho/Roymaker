#!/bin/bash
# pack_all.sh 출력폴더: 땅·상가동·어린이집·휘트니스센터 GLB를 압축해 models/에 넣는다
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in danji:풍림아이원단지 상가동:풍림아이원상가동 아이원어린이집:아이원어린이집 풍림휘트니스센터:풍림휘트니스센터; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb"); done; rm "$ND/_p.mjs"
