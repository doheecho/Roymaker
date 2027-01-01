#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 건물 GLB는 압축, 간판 GLB는 편집기에서 다시 열 수 있게 그대로(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in hana:신당파인힐하나유보라단지 mall:신당파인힐하나유보라상가 houses:난계로415번지주택 kcc:신당KCC스위첸단지; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep MB; done
rm "$ND/_p.mjs"; [ "$2" = signs ] && cp "$O/signs.glb" "$M/place_신당KCC하나유보라간판.glb"; true
