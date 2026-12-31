#!/bin/bash
# run.sh 출력폴더 [버전]: 본관 맞추기 → 단지 만들기 → 압축 → 게임에 넣기. NODE_DIR = node_modules가 있는 폴더(@gltf-transform·meshoptimizer)
set -e; O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; M="$H/../../models"; cd "$H"
cp flat.mjs "$ND/_f.mjs"; cp refit.mjs "$ND/_r.mjs"; cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"
(cd "$ND" && node _f.mjs "$H/source_DDP.glb" "$O/ddp_raw.glb" > /dev/null); python3 refit.py "$O/ddp_raw.glb" "$O"; (cd "$ND" && node _r.mjs "$O/ddp_raw.glb" "$O/refit.json" "$O/ddp.glb"); python3 build.py "$O"
(cd "$ND" && node _p.mjs "$O/ddp.glb" "$M/place_DDP.glb" && node _p.mjs "$O/danji.glb" "$M/place_DDP단지.glb"); rm "$ND"/_[frp].mjs; python3 apply_map.py $2
