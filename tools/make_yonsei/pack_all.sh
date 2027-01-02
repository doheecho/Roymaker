#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 묶음마다 압축해 models/에 넣는다(모양은 줄이지 않는다). 간판에 로고를 넣은 뒤에는 signs를 붙이지 않는다
O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/../make_thehill/pack.mjs" "$ND/_p.mjs"
for p in land: trees:_나무 quad:_석조관 west:_공학과학관 lib:_도서관 east:_학생회관대강당 dorm:_기숙사 hosp:_세브란스; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_연세대${p##*:}.glb") | grep "MB$"; done; rm "$ND/_p.mjs"
if [ "$2" = signs ]; then cp "$O/signs.glb" "$M/place_연세대_간판.glb"; python3 - "$O/signs.glb" "$H" <<'P'
import sys, base64, json, re
H = sys.argv[2]; t = open(H + '/../make_theater/editor.html', encoding='utf8').read(); N = dict(s_gate='정문 이름벽(학교 로고·글자) — 배경이 투명한 그림 권장', s_lib='중앙도서관', s_ysl='학술정보관', s_eng='공학원', s_hall='대강당', s_biz='경영관', s_sev='세브란스병원', s_can='연세암병원', s_100='백주년기념관', pyl='건물 번호 안내판 모음(한 장)')
N['s_100'] = '백주년기념관'; t = re.sub(r'const NAME=\{.*?\};', lambda m: 'const NAME=' + json.dumps(N, ensure_ascii=False) + ';', t, count=1, flags=re.S).replace('국립극장 간판·포스터 바꾸기', '연세대 간판·로고 바꾸기').replace('place_국립극장간판.glb', 'place_연세대_간판.glb'); assert '국립극장' not in t
open(H + '/../../yonsei_sign_editor.html', 'w', encoding='utf8').write(t.replace('/*GLB*/', base64.b64encode(open(sys.argv[1], 'rb').read()).decode())); print('yonsei_sign_editor.html')
P
fi
