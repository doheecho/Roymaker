#!/bin/bash
# build/*.glb 를 압축해 models/에 넣는다. NODE_DIR = gltf-transform이 든 node_modules의 윗폴더
H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요"; exit 1; }
cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for p in stadium: land:_바닥 north:_북쪽과다리 park:_평화의공원 trees_n:_나무북 trees_w:_나무서 trees_s:_나무남 signs:_이름판; do (cd "$ND" && node _p.mjs "$H/build/${p%%:*}.glb" "$M/place_월드컵경기장${p##*:}.glb" 2>&1 | grep MB); done; rm "$ND/_p.mjs"
