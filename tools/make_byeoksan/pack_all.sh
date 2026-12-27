#!/bin/bash
# 만든 GLB를 압축해 models/에 넣는다: pack_all.sh 출력폴더 (NODE 모듈이 있는 폴더의 pack.mjs를 쓴다). 간판 GLB는 편집기에서 다시 열 수 있게 압축하지 않는다
O=$1; M="$(cd "$(dirname "$0")/../../models" && pwd)"; P=${PACK:-$(dirname "$0")/pack.mjs}
for a in "danji place_금호벽산단지" "mall place_벽산하이피아상가" "place_금호힐 place_금호힐" "place_금호로새마을금고 place_금호로새마을금고" "place_금호연풍교회 place_금호연풍교회" "place_트리니엘 place_트리니엘" "rosepark place_대현산장미원" "dokpark place_독서당공원"; do set -- $a; node $P $O/$1.glb $M/$2.glb 2>&1 | grep MB; done
cp $O/signs.glb $M/place_벽산상가간판.glb
