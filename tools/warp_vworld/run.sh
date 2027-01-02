#!/bin/bash
# 옮기기 전 파일에서 처음부터 다시 만든다(한 번 적용한 결과 위에 겹쳐 돌리지 않는다)
set -e; cd "$(dirname "$0")/../.."; git checkout -q ${OLD_REV:-19defe6} -- '*.js' 'models/place_청계천산책로*.glb'; cd tools/warp_vworld
python3 solve.py | tail -3; python3 rails.py | tail -1; python3 apply.py | tail -2 | cut -c1-400; python3 models.py 2>/dev/null | grep -c "이동 최대"; python3 gate.py 2>/dev/null | grep 접힘; python3 exits.py | tail -3; python3 newroads.py | tail -3; python3 stops.py; python3 terrain.py
