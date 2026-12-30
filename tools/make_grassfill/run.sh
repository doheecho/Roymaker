#!/bin/bash
# run.sh 재온자료(논골).json 재온자료(시점).json 출력폴더 : 두 곳의 잔디 GLB (NODE_DIR = 압축 도구가 깔린 곳)
H="$(cd "$(dirname "$0")" && pwd)"; O=$3
python3 "$H/fill.py" "$1" "$O/gf_t.glb" 116 -62  90,-128,128,-42 88,-100,101,-20 100,-45,138,130
python3 "$H/fill.py" "$2" "$O/gf_s.glb" -490 -860  -530,-878,-455,-800 -545,-880,-522,-850
cp "$H/../make_byeoksan/pack.mjs" "$NODE_DIR/_p.mjs"; cd "$NODE_DIR"; node _p.mjs "$O/gf_t.glb" "$H/../../models/place_논골경사로잔디.glb" | tail -1; node _p.mjs "$O/gf_s.glb" "$H/../../models/place_시점승강장잔디.glb" | tail -1; rm _p.mjs
