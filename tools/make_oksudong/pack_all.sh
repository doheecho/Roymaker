#!/bin/bash
# pack_all.sh 굽은폴더 [signs]: GLB마다 압축해 models/에 넣는다(모양은 줄이지 않는다). signs를 붙이면 간판 GLB도 덮어쓴다(로고를 넣은 뒤에는 붙이지 않는다 — 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요(gltf-transform이 든 폴더)"; exit 1; }
cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for f in "$O"/place_옥수동_*.glb; do b=$(basename "$f"); [ "$b" = place_옥수동_간판.glb ] && continue; (cd "$ND" && node _p.mjs "$f" "$M/$b" 2>&1 | grep -iE "error|cannot"); done; rm "$ND/_p.mjs"
[ "$2" = signs ] && cp "$O/place_옥수동_간판.glb" "$M/"; true
