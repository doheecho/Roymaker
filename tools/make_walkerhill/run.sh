#!/bin/bash
# run.sh 출력폴더 [버전] [signs]: 모델 → 압축 → 게임에 넣기(다시 돌려도 된다). NODE_DIR = node_modules(@gltf-transform·meshoptimizer·sharp)가 있는 폴더
# 간판 GLB에 로고를 넣은 뒤에는 signs를 붙이지 않는다(덮어쓰면 사라진다)
set -e; O=$(realpath -m "$1"); H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; M="$H/../../models"; cd "$H"; python3 build.py "$O"; cp pack.mjs "$ND/_wk.mjs"
for f in "$O"/*.glb; do b=$(basename "$f" .glb); [ "$b" = 워커힐간판 ] || (cd "$ND" && node _wk.mjs "$f" "$M/place_$b.glb"); done; rm "$ND/_wk.mjs"
if [ "$3" = signs ] || [ ! -f "$M/place_워커힐간판.glb" ]; then cp "$O/워커힐간판.glb" "$M/place_워커힐간판.glb"; fi
python3 -c "import base64,sys; open('../../walkerhill_sign_editor.html','w',encoding='utf8').write(open('editor.html',encoding='utf8').read().replace('/*GLB*/', base64.b64encode(open(sys.argv[1],'rb').read()).decode()))" "$O/워커힐간판.glb"; python3 apply_map.py $2; python3 apply_east.py $2
