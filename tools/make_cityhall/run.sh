#!/bin/bash
# NODE_DIR=노드폴더 ./run.sh 버전   (노드폴더: @gltf-transform/core·extensions·functions, meshoptimizer / 파이썬: shapely)
set -e; H="$(cd "$(dirname "$0")" && pwd)"; ND=$(realpath "${NODE_DIR:-$H/../..}"); cp "$H/build.mjs" "$ND/_b.mjs"; trap 'rm -f "$ND/_b.mjs"' EXIT
python3 "$H/layout.py"; (cd "$ND" && node _b.mjs "$H" "$H/../../models/place_서울시청.glb"); python3 "$H/apply_map.py" "$1"
