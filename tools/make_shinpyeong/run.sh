#!/bin/bash
# run.sh 출력폴더 [버전] [signs]: 모델 → 압축 → 게임에 넣기. 다시 돌려도 된다
cd "$(dirname "$0")"; python3 build.py "$1" | tail -1; ./pack_all.sh "$1" $3 2>&1 | grep MB; python3 apply_map.py $2
