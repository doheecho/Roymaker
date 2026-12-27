# 강변 만들기 — 중랑천(j), 한강(h)

카카오맵 화면(레벨 3, 1px = 0.85m)을 이어 붙여 물가·둔치·길·산책로를 재고 게임 자료로 바꾼다.

1. `src/frames.py` 찍을 자리 → 카카오맵 캡처 → `src/mosaic.py` 이어 붙이기 → `src/org.py` 자동차전용도로 색 가리기
2. `src/main_j.py` 동부간선도로, `src/sect_j.py` 물·둔치 폭, `src/roads_j.py` 다리·나란한 길·램프(화면 번호와 화면 속 자리로 적은 길잡이점), `src/paths_j.py` 산책로
3. `src/build_j.py` 높이 풀기 + 도로·강 조각, `src/park_j.py` 자전거길·보행로·운동장
4. `python3 apply.py j` → `map_data.js`(줄 끝 `// [중랑천]`)·`river_data.js`(`"jn":1`)·`riverside_data.js`. 여러 번 돌려도 된다.
5. `node edge_terrain.mjs` 지형 GLB 바깥(북쪽 중랑천·동쪽 한강 서울시계) 땅

- 캡처 그림은 저장소에 넣지 않는다. 3~4번은 그림 없이도 다시 돌릴 수 있다(`src/*.npz`, `*.pkl`, `dem.json.gz`, `g0.json.gz` = 손대기 전 게임 자료, 풀어서 쓴다).
- `placed_*.json`은 지우지 말 것: 맵 에디터로 저장하면 주석이 사라져 이 좌표로 옛 줄을 찾는다.
- `make_rivers.py`로 `river_data.js`를 다시 만들면 `apply.py j`(그리고 h)를 한 번 더 돌린다.
- 높이(raw): 둔치 = 물 + 1, 동부간선도로 = 물 + 2.75, 건너는 다리 = 간선도로 + 7.2 이상.
