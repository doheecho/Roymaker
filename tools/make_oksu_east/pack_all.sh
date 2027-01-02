#!/bin/bash
# pack_all.sh 출력폴더 [signs]: GLB를 압축해 models/에 넣는다. 간판 GLB는 편집기에서 다시 열 수 있게 그대로(로고를 넣은 뒤에는 signs를 붙이지 않는다 — 덮어쓰면 로고가 사라진다)
O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; [ -d "$ND/node_modules/@gltf-transform" ] || { echo "NODE_DIR를 정해 주세요(gltf-transform이 든 폴더)"; exit 1; }; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"; cp "$H/../make_sforest/slim.mjs" "$ND/_s.mjs"; cd "$ND"
p() { node _s.mjs "$1" _t.glb && node _p.mjs _t.glb "$2" 2>&1 | grep MB || true; }
for v in land1:옥수동주택가땅 land2:옥수현대아파트단지 land3:옥수어울림풍림단지 houses:옥수동주택가 mitasa:옥수미타사 hmall:옥수현대상가 umall:옥수어울림상가 S101:옥수동인샤인빌 E101:옥수이테크빌; do p "$O/${v%%:*}.glb" "$M/place_${v##*:}.glb"; done
for f in "$O"/[HUP]1[0-9][0-9].glb; do k=$(basename "$f" .glb); case $k in H*) n=옥수현대아파트;; U*) n=옥수어울림;; P*) n=옥수강변풍림아이원;; esac; p "$f" "$M/place_$n${k:1}동.glb"; done
rm _p.mjs _s.mjs _t.glb; [ "$2" = signs ] && cp "$O/signs.glb" "$M/place_옥수동쪽간판.glb"; true
