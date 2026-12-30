#!/bin/bash
# glbs.sh 받은GLB폴더 [동…]: 1~10동·상가(sg) GLB를 warp.json 값으로 늘여 맞춘 뒤 압축해 models/에 넣는다. 늘인 GLB는 WARP 폴더에 남는다(foot.json 계산용)
G=$(cd "$1" && pwd); shift; H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; W=${WARP:-/home/claude/work/hd/warp}; mkdir -p "$W"; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"; cp "$H/warp.mjs" "$ND/_w.mjs"
for k in ${@:-$(seq 1 10) sg}; do n=$k; [ $k = sg ] && n=상가; v=$(python3 -c "import json;print(json.dumps(json.load(open('$H/warp.json'))['$k']))"); (cd "$ND" && node _w.mjs "$G/$k.glb" "$W/$k.glb" "$v" && node _p.mjs "$W/$k.glb" "$H/../../models/place_신당현대$n.glb" | tail -1); done; rm "$ND/_p.mjs" "$ND/_w.mjs"
