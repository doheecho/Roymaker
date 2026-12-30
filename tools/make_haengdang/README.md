# 행당1동 블록 (KT 행당지사 · 성동구립도서관 · 소월아트홀 · 어린이꿈공원 · 나래타워 · 왕십리로 서쪽 상가)
`layout.py`(도로·윤곽) → `ground.py`(바닥·높이) → `build.py`(`landmarks.py` 중요한 건물, `stores.py` 가게·골목, `park.py` 공원·시설) → `pack_all.sh` → `apply_map.py`

    python3 build.py 출력폴더 && NODE_DIR=노드폴더 ./pack_all.sh 출력폴더 [signs] && python3 apply_map.py [버전]
    NODE_MODULES=… python3 make_editor.py 출력폴더      # 간판·로고 편집기(haengdang_sign_editor.html)
- `signs`는 간판 GLB까지 덮어쓴다. 편집기에서 로고를 넣은 뒤에는 붙이지 않는다
- `natural.json`: 고치기 전 땅 높이
