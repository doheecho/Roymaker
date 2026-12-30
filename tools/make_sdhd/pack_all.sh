#!/bin/bash
# pack_all.sh 출력폴더: 땅 GLB 압축
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"; (cd "$ND" && node _p.mjs "$O/danji.glb" "$H/../../models/place_신당현대단지.glb" | tail -1; node _p.mjs "$O/school.glb" "$H/../../models/place_금호중학교.glb" | tail -1); rm "$ND/_p.mjs"
