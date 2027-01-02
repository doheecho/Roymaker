#!/bin/bash
# run.sh 출력폴더 버전: 모델 → 압축 → 게임에 넣기. NODE_DIR = gltf-transform이 든 폴더, FONT_DIR = @fontsource 폴더
set -e; cd "$(dirname "$0")"; python3 buildings.py "$1"; python3 land.py "$1"; ./pack.sh "$1"; python3 apply_map.py "$2"
