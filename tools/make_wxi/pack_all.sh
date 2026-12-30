#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 단지 땅 GLB를 압축해 models/에 넣는다
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
(cd "$ND" && node _p.mjs "$O/danji.glb" "$M/place_왕십리자이단지.glb"); rm "$ND/_p.mjs"
# 간판은 편집기에서 다시 열 수 있게 그대로. 사용자가 로고를 넣은 뒤에는 signs를 붙이지 않는다(덮어쓰면 로고가 사라진다)
[ "$2" = signs ] && cp "$O/signs.glb" "$M/place_왕십리자이간판.glb"; true
