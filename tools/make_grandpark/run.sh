#!/bin/bash
# run.sh 출력폴더 [버전] [signs]: 모델 → 압축 → 게임에 넣기(다시 돌려도 된다). NODE_DIR = node_modules(@gltf-transform·meshoptimizer)가 있는 폴더
# 간판 GLB를 편집기로 바꾼 뒤에는 signs를 붙이지 않는다(덮어쓰면 사라진다)
set -e; mkdir -p "$1"; O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; ND=$(realpath "${NODE_DIR:-$H/../..}"); M="$H/../../models"; cd "$H"
for p in land west east south signs; do python3 $p.py "$O"; done; cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"; P=place_어린이대공원_
for i in 1 2 3 4 5 6; do (cd "$ND" && node _p.mjs "$O/land$i.glb" "$M/${P}땅$i.glb" && node _p.mjs "$O/wood$i.glb" "$M/${P}숲$i.glb"); done
for f in "$O"/b_*.glb; do n=$(basename "$f" .glb); (cd "$ND" && node _p.mjs "$f" "$M/$P${n#b_}.glb"); done; rm "$ND/_p.mjs"
if [ "$3" = signs ] || [ ! -f "$M/${P}간판.glb" ]; then cp "$O/signs.glb" "$M/${P}간판.glb"; fi; python3 apply_map.py $2
