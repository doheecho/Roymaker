# 금호센트럴자이·래미안하이리버 2단지·금호2,3가동주민센터 블록

- `layout.py` 자리·높이(raw), 새 도로 3개, `ground.py` 단지 안 바닥 구역, `build.py` 땅·옹벽·문주·주차장, `shops.py` 상가 앞면·간판 자리, `signs.py` 간판 그림(webfonts/ = OFL 글꼴)
- `jumin.py` 주민센터 건물·지하주차장 입구·앞마당(거리뷰 사진 배치)
- `merge.mjs` 기존 동 GLB(자이 101~104, 하이리버 201·202, 빌라)를 자리에 맞춰 합친다. 원본 경로 목록(json)을 세 번째 인자로 준다
- `apply_map.py` 게임에 넣기: xi_ground_data.js, map_data.js, town_lanes.js 갱신(다시 돌려도 된다)
- `ctx.mjs` + `make_editor.py` 간판 편집기 `geumhoxi_shop_editor.html`

순서: `python3 place_json.py` → `python3 build.py 출력폴더` → `node merge.mjs base.glb block.glb 목록.json` → models/에 복사 → `python3 apply_map.py`
높이: 자이 마당 0.5, 하이리버 201동 4.5 / 202동 7.0, 정문 안길 -11.3, 주민센터 앞마당 3.2, 빌라 14.0
