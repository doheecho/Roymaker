#!/bin/bash
# 도로·장소만 다시 만들어 점검용 브랜치에 올린다
set -e; cd "$(dirname "$0")"; python3 solve.py | tail -2; python3 rails.py | tail -1; MAP_ONLY=1 python3 apply.py | tail -1; cd ../..; node --check map_data.js; git add -A; git commit -qm "점검용"; git push -q 2>&1 | tail -1; git rev-parse --short HEAD
