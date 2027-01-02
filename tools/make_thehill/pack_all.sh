#!/bin/bash
# pack_all.sh 출력폴더 [signs]: 조각마다 압축해 models/에 넣는다. 간판에 로고 그림을 넣은 뒤에는 signs를 붙이지 않는다(덮어쓰면 사라진다). NODE_DIR = node_modules가 있는 폴더
O=$(realpath "$1"); H="$(cd "$(dirname "$0")" && pwd)"; M="$H/../../models"; ND=${NODE_DIR:-$H/../..}; cp "$H/pack.mjs" "$ND/_p.mjs"
L="danji:한남더힐단지 forest:한남더힐숲 art:더줌아트센터 n_embassy:말레이시아대사관 n_replace:리플레이스한남 n_shops:독서당로상가 n_dsc:서울독일학교 n_court:코트빌라 n_gil35:독서당로35길"
for n in $(seq 101 132); do L="$L t$n:한남더힐${n}동"; done
for p in $L; do (cd "$ND" && node _p.mjs "$O/${p%%:*}.glb" "$M/place_${p##*:}.glb") | grep "MB$"; done; rm "$ND/_p.mjs"
if [ "$2" = signs ] || [ ! -f "$M/place_한남더힐간판.glb" ]; then cp "$O/signs.glb" "$M/place_한남더힐간판.glb"; python3 - "$O/signs.glb" "$H" <<'P'
import sys, base64, json, re
H = sys.argv[2]; t = open(H + '/../make_theater/editor.html', encoding='utf8').read(); N = dict(s_hill="한남더힐 이름(정문·동 옆벽) — 배경이 투명한 그림 권장", s_ad="리플레이스 한남 큰 광고판", s_rep="리플레이스 한남 작은 글자", s_cafe="모퉁이 흰 건물(독서당로·29길)", s_style="STYLE CURATION", s_grap="갤러리그라페 붉은 현수막 글자", s_cap="CAPELLA", s_dsc="서울독일학교", s_char="빨간 문틀(CHARLIE'S BIG RED HOUSE)", s_play="벽돌집 현수막", s_mal="말레이시아대사관 현판", s_zoom="더줌아트센터")
t = re.sub(r'const NAME=\{.*?\};', lambda m: 'const NAME=' + json.dumps(N, ensure_ascii=False) + ';', t, count=1, flags=re.S).replace('국립극장 간판·포스터 바꾸기', '한남더힐 간판·로고 바꾸기').replace('place_국립극장간판.glb', 'place_한남더힐간판.glb'); assert '국립극장' not in t
open(H + '/../../thehill_sign_editor.html', 'w', encoding='utf8').write(t.replace('/*GLB*/', base64.b64encode(open(sys.argv[1], 'rb').read()).decode())); print('thehill_sign_editor.html')
P
fi
