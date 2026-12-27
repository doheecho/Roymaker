#!/bin/bash
# pack_all.sh 출력폴더: 땅 GLB는 압축, 간판 GLB는 편집기에서 다시 열 수 있게 그대로
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; node ${PACK:-$H/../make_byeoksan/pack.mjs} $O/danji.glb $M/place_신금호파크자이단지.glb; cp $O/signs.glb $M/place_신금호파크자이간판.glb
