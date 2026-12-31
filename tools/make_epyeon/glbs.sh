#!/bin/bash
# glbs.sh 원본GLB폴더: 101~115동을 reg.json대로(스카이뷰 지붕 크기·방향) 늘이고 줄여 models/place_청구이편한세상1NN동.glb로. 높이·디자인은 그대로
H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"; cp "$H/../make_prugio/warp.mjs" "$ND/_w.mjs"; T=$(mktemp -d)
for k in $(seq 101 115); do w=$(python3 -c "
import json,math;p=json.load(open('$H/reg.json'))['$k'];th=26 if $k<114 else 44
print(json.dumps(dict(pre=0,an=th-math.degrees(p[2]),b=[0,0],rot=th,sx=[p[3]]*2,sz=[p[4]]*2)))"); (cd "$ND" && node _w.mjs "$1/$k.glb" "$T/$k.glb" "$w" && node _p.mjs "$T/$k.glb" "$H/../../models/place_청구이편한세상$k동.glb" 2>&1 | tail -1); done; rm -r "$T" "$ND/_p.mjs" "$ND/_w.mjs"
