#!/bin/bash
# run.sh 출력폴더 [버전]: 동상 → 모델 → 압축 → 게임에 넣기(다시 돌려도 된다). NODE_DIR = node_modules(@gltf-transform·meshoptimizer)가 있는 폴더
set -e; O=$(realpath -m "$1"); H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; M="$H/../../models"; cd "$H"; [ -f statues.npz ] || python3 sculpt.py; python3 build.py "$O"; cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"
for p in ground:효창공원 stadium:효창운동장 museum:백범김구기념관 memorial:효창공원묘역 forest:효창공원나무; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb"); done; rm "$ND/_p.mjs"; python3 apply_map.py $2
