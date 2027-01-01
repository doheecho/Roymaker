#!/bin/bash
# run.sh 출력폴더 버전 [모델판] [signs]: 모델 → 압축 → 게임에 넣기(간판 GLB는 signs를 붙일 때만 새로 쓴다)
cd "$(dirname "$0")"; python3 build.py "$1" | tail -1; ./pack_all.sh "$1" $4 2>&1 | grep MB; python3 apply_map.py "$2" "${3:-a1}"
