# 무학중학교·무학여자고등학교와 둘레 주택가·상가
`layout.py`(도로·블록·높이) → `ground.py`(건물 윤곽·바닥) → `build.py`(`schools.py` 두 학교·육교, `streets.py` 상가·주택·교회·나무) → `pack_all.sh` → `apply_map.py`

    python3 build.py 출력폴더 && NODE_DIR=노드폴더 ./pack_all.sh 출력폴더 [signs] && python3 apply_map.py
    NODE_MODULES=… python3 make_editor.py 출력폴더      # 간판·로고 편집기(muhak_sign_editor.html)
- `signs`는 간판 GLB까지 덮어쓴다. 편집기에서 로고를 넣은 뒤에는 붙이지 않는다
- `natural.json`: 고치기 전 땅 높이(raw, 4 간격). `__nbDebug.rawTerrainY`는 월드 단위(raw × 0.15)를 받고 돌려주므로 뽑을 때 꼭 환산한다
- 길은 모두 게임 도로(map_data.js의 `// [무학]` 줄). 행당로는 원래 지형 높이 그대로, 행당로8길 고개·골목·행당로17길은 `ROADN`의 높이를 쓴다
- 마당 높이(raw): 무학중 -37.0, 무학여고 -41.2, 고산자로 쪽 언덕 -30.0
