#!/bin/bash
# glbs.sh: 사용자가 만든 신당역하나은행 GLB(신영빌딩)를 스카이뷰 지붕 크기·방향에 맞춰 늘이고 줄여 models/place_신영빌딩하나은행.glb로. 디자인·높이는 그대로
H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_prugio/warp.mjs" "$ND/_w.mjs"; cp "$H/../../models/place_신당역하나은행.glb" "$ND/_in.glb"
(cd "$ND" && node _w.mjs _in.glb _out.glb '{"pre":0,"an":0,"b":[0,0],"rot":14,"sx":[0.818,0.818],"sz":[0.909,0.909]}' && cp _out.glb "$H/../../models/place_신영빌딩하나은행.glb"); rm -f "$ND/_w.mjs" "$ND/_in.glb" "$ND/_out.glb"; ls -la "$H/../../models/place_신영빌딩하나은행.glb"
