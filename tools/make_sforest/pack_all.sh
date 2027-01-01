#!/bin/bash
# pack_all.sh 출력폴더 [signs]: GLB를 압축해 models/에 넣는다. 간판 GLB는 편집기에서 다시 열 수 있게 그대로(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요(gltf-transform이 든 폴더)"; exit 1; }; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"; cp "$H/slim.mjs" "$ND/_s.mjs"; cd "$ND"
p() { node _s.mjs "$1" _t.glb && node _p.mjs _t.glb "$2" 2>&1 | grep MB || true; }
for v in danji1:서울숲푸르지오1차단지 danji2:서울숲푸르지오2차단지 park:달맞이근린공원; do p "$O/${v%%:*}.glb" "$M/place_${v##*:}.glb"; done
for f in "$O"/d[12][0-9][0-9].glb; do k=$(basename "$f" .glb); k=${k#d}; p "$f" "$M/place_서울숲푸르지오${k}동.glb"; done
rm _p.mjs _s.mjs _t.glb; [ "$2" = signs ] && cp "$O/signs.glb" "$M/place_서울숲푸르지오간판.glb"; true
