#!/bin/bash
# 정문 문주(place_힐스테이트서울숲리버정문.glb)는 저장소 주인이 올린 GLB다 — 여기서 만들지 않는다
# pack_all.sh 출력폴더 [signs]: 조각마다 압축해 models/에, 간판은 편집기에서 다시 열 수 있게 그대로. 로고를 넣은 뒤에는 signs를 붙이지 않는다(덮어쓰면 로고가 사라진다)
O=$1; H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"
L="danji:힐스테이트서울숲리버단지 shops:힐스테이트서울숲리버상가 clock:힐스테이트서울숲리버시계탑 ramp103:힐스테이트서울숲리버103동주차장 academy:독서당인문아카데미 sports:금호스포츠센터 pump:금호빗물펌프장 corner:독서당로모퉁이 midas:리버마이다스빌 church:금호제일감리교회 vet:성동구보훈회관 west:금호로서쪽주택 hill:응봉산"
for n in $(seq 101 115); do L="$L t$n:힐스테이트서울숲리버${n}동"; done
for p in $L; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep "MB$"; done; rm "$ND/_p.mjs"
[ "$2" = signs ] && cp "$O/signs.glb" "$M/place_힐스테이트서울숲리버간판.glb"; true
