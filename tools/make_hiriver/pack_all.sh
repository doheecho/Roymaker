#!/bin/bash
# pack_all.sh 출력폴더: 땅 GLB는 압축, 간판 GLB는 편집기에서 다시 열 수 있게 그대로
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; node ${PACK:-$H/../make_byeoksan/pack.mjs} $O/danji.glb $M/place_래미안금호하이리버단지.glb
# 간판 GLB는 사용자가 로고를 넣어 올린 파일이다. 간판을 새로 만들 때만 두 번째 값으로 signs를 준다(덮어쓰면 로고가 사라진다)
[ "$2" = signs ] && cp $O/signs.glb $M/place_래미안금호하이리버간판.glb; true
