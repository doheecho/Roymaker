#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 땅·건물은 압축, 간판 GLB는 그대로 복사(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요(gltf-transform이 든 폴더)"; exit 1; }
cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"; (cd "$ND" && node _p.mjs "$O/land.glb" "$M/place_삼성본관일대.glb"); rm "$ND/_p.mjs"; [ "$2" = signs ] && cp "$O/signs.glb" "$M/place_삼성본관일대간판.glb"; true
