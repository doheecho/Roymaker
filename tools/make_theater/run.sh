#!/bin/bash
# run.sh 출력폴더 [버전] [signs]: 모델 → 압축 → 게임에 넣기(다시 돌려도 된다). NODE_DIR = node_modules(@gltf-transform·meshoptimizer)가 있는 폴더
# 간판 GLB에 로고·포스터 그림을 넣은 뒤에는 signs를 붙이지 않는다(덮어쓰면 사라진다)
set -e; O=$(realpath -m "$1"); H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; M="$H/../../models"; cd "$H"; python3 build.py "$O"; cp ../make_byeoksan/pack.mjs "$ND/_p.mjs"
for p in danji:국립극장단지 hall:국립극장 forest:국립극장숲; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb"); done; rm "$ND/_p.mjs"
if [ "$3" = signs ] || [ ! -f "$M/place_국립극장간판.glb" ]; then cp "$O/signs.glb" "$M/place_국립극장간판.glb"; fi; python3 -c "import base64,sys; open('../../theater_sign_editor.html','w',encoding='utf8').write(open('editor.html',encoding='utf8').read().replace('/*GLB*/', base64.b64encode(open(sys.argv[1],'rb').read()).decode()))" "$O/signs.glb"; python3 apply_map.py $2
