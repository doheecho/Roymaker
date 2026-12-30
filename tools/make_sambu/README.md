# 서울숲삼부 블록 (단지 · 왕십리역 광장 · 행당마을마당 · 왕십리로 상가)
`layout.py`(도로·터·건물 자리) → `ground.py`(바닥 구역·높이) → `build.py`+`shops.py`(danji/shops/signs.glb) → `pack_all.sh` → `apply_map.py`(맵·땅 자료, 다시 돌려도 됨)

    python3 build.py 출력폴더 && NODE_DIR=노드폴더 ./pack_all.sh 출력폴더 [signs] && python3 apply_map.py [버전]
    NODE_MODULES=… python3 make_editor.py 출력폴더      # 간판 편집기(sambu_sign_editor.html)
- `signs`는 간판 GLB까지 덮어쓴다. 편집기에서 로고를 넣은 뒤에는 붙이지 않는다
- `glbs.mjs`: 블루라군 뒤쪽 몸통(간판·앞면은 그대로)과 105동 길이 맞춤. 이미 models/에 들어 있으니 다시 돌릴 때는 원본이 필요하다
- `natural.json`: 고치기 전 땅 높이(이 값을 기준으로 다시 계산한다)
