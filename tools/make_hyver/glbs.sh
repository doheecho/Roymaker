#!/bin/bash
# glbs.sh 받은GLB폴더 [동…]: 101~115·201동 GLB(파일 이름 101.glb …)를 모양 그대로 압축해 models/에 넣는다
G=$(cd "$1" && pwd); shift; H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
for k in ${@:-$(seq 101 115) 201}; do (cd "$ND" && node _p.mjs "$G/$k.glb" "$H/../../models/place_래미안신당하이베르$k.glb"); done; rm "$ND/_p.mjs"
