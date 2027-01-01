#!/bin/bash
# towers.sh 원본GLB폴더: HN101~106·KCC101~103.glb를 reg.json대로 놓아 models/에 저장(파일 이름은 저장소 주인이 준 그대로 "신라파인힐…")
H="$(cd "$(dirname "$0")" && pwd)"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_byeoksan/pack.mjs" "$ND/_p.mjs"; cp "$H/tower.mjs" "$ND/_w.mjs"; T=$(mktemp -d)
for k in HN101 HN102 HN103 HN104 HN105 HN106 KCC101 KCC102 KCC103; do w=$(python3 -c "import json;print(json.dumps(json.load(open('$H/reg.json'))['$k']))"); n=${k#HN}; [ "$n" = "$k" ] && o="신당KCC스위첸${k#KCC}" || o="신라파인힐하나유보라$n"
(cd "$ND" && node _w.mjs "$1/$k.glb" "$T/$k.glb" "$w" && node _p.mjs "$T/$k.glb" "$H/../../models/place_$o.glb" 2>&1 | tail -1); done; rm -r "$T" "$ND/_p.mjs" "$ND/_w.mjs"
