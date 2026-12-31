#!/bin/bash
# run.sh 출력폴더 [버전]: 모델 → 압축 → 게임에 넣기(간판 GLB는 덮어쓰지 않는다. 덮으려면 pack_all.sh … signs)
cd "$(dirname "$0")"; python3 build.py "$1" | tail -1; ./pack_all.sh "$1" $3 2>&1 | grep MB; python3 apply_map.py $2
