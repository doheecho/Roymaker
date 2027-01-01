#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 조각마다 압축해 models/에, 간판은 편집기에서 다시 열 수 있게 그대로. 로고를 넣은 뒤에는 signs를 붙이지 않는다(덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요(gltf-transform이 든 폴더)"; exit 1; }; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
L="land:응봉동일대땅 aion:아이온수영장성동점 jumin:응봉동주민센터 nosun:응봉노선상가 paris:응봉파리바게뜨상가 gwanghui:광희중학교 eungbong:서울응봉초등학교 south:응봉동주택가 east:응봉교동쪽주택가"
for n in 1 2 3 5 6 7 8 9 10 11; do L="$L d$n:응봉대림1차${n}동"; done
for p in $L; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep "MB$"; done; rm "$ND/_p.mjs"
[ "$2" = signs ] && cp "$O/signs.glb" "$M/place_응봉동간판.glb"; true
