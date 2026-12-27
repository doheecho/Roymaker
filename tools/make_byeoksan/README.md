# 금호동 벽산아파트 구역
- `layout.py` 도로·블록·동 자리(지도 px → raw는 `px.py`), `ground.py` 단 높이·주차장·빈 땅, `btex.py` 무늬·간판, `build.py` 땅 GLB + `mall.py`(하이피아 상가) + `west_shops.py`(금호힐·새마을금고·금호연풍교회·트리니엘)
- `python3 build.py 출력폴더` → `node pack.mjs 입력.glb ../../models/place_….glb` → `python3 apply_map.py`(map_data.js의 `// [벽산]` 줄과 byeoksan_ground_data.js를 다시 쓴다. 여러 번 돌려도 된다)
- 단지 안 길은 GLB에 없고 map_data.js ROAD_SEGMENTS에 있다. 길 높이는 layout.py의 NEW에서 정한다 — 맵 에디터에서 길을 옮기면 땅 높이가 어긋나니 여기서 고친다.
- 없는 동(302, 202·203·205~207, 101~103·105~111)은 `EMPTY` 자리에 번호만 있다. GLB가 오면 layout.py `MB`에 지도 범위를 넣고 `EMPTY`에서 뺀다.
