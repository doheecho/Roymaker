#!/bin/bash
# run.sh 출력폴더 [버전] [signs]: 만들기 → 압축 → 게임에 넣기. 간판에 로고를 넣은 뒤에는 signs를 빼고 돌린다(덮어쓰면 로고가 사라진다). NODE_DIR = node_modules가 있는 폴더
set -e; O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; cd "$H"; python3 build.py "$O"; cp ../make_byeoksan/pack.mjs "$NODE_DIR/_p.mjs"
for p in north:세운상가 mid:세운_청계대림상가 sam:세운_삼풍PJ south:세운_인현진양상가 alleyN:세운_골목북 alleyS:세운_골목남; do (cd "$NODE_DIR" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb"); done; rm "$NODE_DIR/_p.mjs"
[ "$3" = signs ] && cp "$O/signs.glb" "$M/place_세운_간판.glb"; python3 apply_map.py $2
