#!/bin/bash
# pack_all.sh 출력폴더 [이름 일부]: GLB의 반복 무늬를 512px로 줄이고 meshopt로 압축해 models/place_*.glb로 넣는다. 서울숲길간판은 편집기에서 다시 열 수 있게 그대로
O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"; cp "$H/slim.mjs" "$ND/_s.mjs"; cd "$ND"
for f in "$O"/*$2*.glb; do n=$(basename "$f" .glb); if [ "$n" = 서울숲길간판 ]; then cp "$f" "$M/place_$n.glb"; else node _s.mjs "$f" _t.glb && node _p.mjs _t.glb "$M/place_$n.glb" 2>&1 | grep -q MB || echo "실패 $n"; fi; done; rm -f _p.mjs _s.mjs _t.glb
