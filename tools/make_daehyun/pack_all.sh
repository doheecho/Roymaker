#!/bin/bash
# pack_all.sh 출력폴더: GLB를 압축해 models/에 넣는다
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
(cd "$ND"; for p in "park_북:대현산배수지공원북" "park_남:대현산배수지공원남" "mono:대현산모노레일" "car:모노레일차량"; do f=place_; [ "${p%%:*}" = car ] && f=asset_; node _p.mjs "$O/${p%%:*}.glb" "$M/$f${p#*:}.glb"; done); rm "$ND/_p.mjs"
