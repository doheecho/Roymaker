#!/bin/bash
# run.sh 출력폴더 [버전]: 흥인지문을 만들고 압축해(모양·무늬는 줄이지 않는다) 게임의 526번에 넣는다. NODE_DIR = node_modules가 있는 폴더
set -e; O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; cd "$H"; python3 build.py "$O"; cp ../make_byeoksan/pack.mjs "$ND/_h.mjs"; (cd "$ND" && node _h.mjs "$O/heungin.glb" "$H/../../models/place_흥인지문_정밀.glb"); rm "$ND/_h.mjs"; python3 apply_map.py ${2:-h1}
