#!/bin/bash
# 모델 → 압축 → models/ : NODE_DIR=@gltf-transform이 든 폴더 ./pack.sh 출력폴더
set -e; cd "$(dirname "$0")"; cp ../make_lottetower/pack.mjs "$NODE_DIR/_pack.mjs"; for f in "$1"/*.glb; do n=$(basename "$f" .glb); node "$NODE_DIR/_pack.mjs" "$f" "../../models/place_서강대_$n.glb" 2>/dev/null | grep MB$; done; rm "$NODE_DIR/_pack.mjs"
