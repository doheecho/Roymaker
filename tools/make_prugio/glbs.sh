#!/bin/bash
# glbs.sh 원본GLB폴더: 101~109동을 warp.json대로 늘이고 줄여 models/place_신당푸르지오10N동.glb로 (높이·디자인은 그대로)
H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"; cp "$H/warp.mjs" "$ND/_w.mjs"; T=$(mktemp -d)
for k in 101 102 103 104 105 106 107 108 109; do w=$(python3 -c "import json;print(json.dumps(json.load(open('$H/warp.json'))['$k']))"); (cd "$ND" && node _w.mjs "$1/$k.glb" "$T/$k.glb" "$w" && node _p.mjs "$T/$k.glb" "$H/../../models/place_신당푸르지오$k동.glb" 2>&1 | tail -1); done; rm -r "$T" "$ND/_p.mjs" "$ND/_w.mjs"
