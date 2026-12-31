#!/bin/bash
# run.sh 출력폴더 [버전]: 사용자 GLB 비율 맞추기 → 블록 만들기 → 압축 → 게임에 넣기. NODE_DIR = node_modules가 있는 폴더(@gltf-transform·meshoptimizer)
set -e; O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; M="$H/../../models"; cd "$H"
cp refit.mjs "$ND/_r.mjs"; cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"; read -r A B < <(python3 -c "from layout import *; print(MK['sy']/MK['s'], ','.join(str(GT[k]/GT['s']) for k in ('sy','sz')))")
(cd "$ND" && node _r.mjs "$H/source_동대문종합시장.glb" market 1 $A 1 "$O/market.glb" && node _r.mjs "$H/source_흥인지문.glb" gate 1 ${B%,*} ${B#*,} "$O/gate.glb"); python3 build.py "$O"
(cd "$ND" && node _p.mjs "$O/market.glb" "$M/place_동대문종합시장.glb" && node _p.mjs "$O/gate.glb" "$M/place_흥인지문.glb" && node _p.mjs "$O/danji.glb" "$M/place_동대문종합시장블록.glb"); rm "$ND"/_[rp].mjs; [ -f apply_map.py ] && python3 apply_map.py $2
