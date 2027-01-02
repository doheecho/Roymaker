#!/bin/bash
# 모델 다섯 개를 만들어 models/에 넣고 땅·도로·장소를 입힌다: NODE_DIR=…/node_modules가 있는 폴더 ./run.sh [버전]
set -e; cd "$(dirname "$0")"; O=${OUT:-/tmp/lottetower}; mkdir -p $O; M=../../models; for f in tower avenuel mall park; do python3 $f.py $O; done
cp pack.mjs "$NODE_DIR/_pack.mjs"; p() { node "$NODE_DIR/_pack.mjs" $O/$1.glb "$M/place_$2.glb"; }
p tower 롯데월드타워; p avenuel 롯데월드몰_에비뉴엘동; p mall 롯데월드몰_쇼핑몰동; p site 롯데월드타워_광장; p trees 롯데월드타워_나무; rm "$NODE_DIR/_pack.mjs"
python3 apply_map.py $1
