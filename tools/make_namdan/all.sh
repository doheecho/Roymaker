#!/bin/bash
# 금파힐 남단 전체 다시 만들기: all.sh 작업폴더 (작업폴더에 @gltf-transform 묶음이 설치된 node_modules가 있어야 한다)
set -e
H=$(cd "$(dirname "$0")" && pwd); M=$H/../../models; W=$(cd "$1" && pwd); mkdir -p "$W/out"
cd "$H"; python3 layout.py > /dev/null; python3 build.py "$W/out"; python3 apply_map.py; node --check ../../map_data.js
cp fit.mjs "$W/_fit.mjs"; cp pack.mjs "$W/_pack.mjs"; cd "$W"
node _fit.mjs "$M" out "$H/fit.json"; cp out/place_남단_*.glb "$M/"; node _pack.mjs out/block.glb "$M/place_남단_블록.glb"
