# 강변 만들기 — 중랑천(j), 한강(h)

카카오맵 화면(레벨 3, 1px = 0.85m)을 이어 붙여 물가·둔치·길·산책로를 재고 게임 자료로 바꾼다.

1. `src/frames.py` 찍을 자리 → 카카오맵 캡처 → `src/mosaic.py` 이어 붙이기 → `src/org.py` 자동차전용도로 색 가리기
2. `src/main_j.py` 동부간선도로, `src/sect_j.py` 물·둔치 폭, `src/roads_j.py` 다리·나란한 길·램프(화면 번호와 화면 속 자리로 적은 길잡이점), `src/paths_j.py` 산책로
3. `src/build_j.py` 높이 풀기 + 도로·강 조각, `src/park_j.py` 자전거길·보행로·운동장
4. `python3 apply.py j` → `map_data.js`(줄 끝 `// [중랑천]`)·`river_data.js`(`"jn":1`)·`riverside_data.js`. 여러 번 돌려도 된다.
5. `node edge_terrain.mjs` 지형 GLB 바깥(북쪽 중랑천·동쪽 한강 서울시계) 땅

- **중랑천 자리는 `tools/warp_jungnang`에서 브이월드 기준으로 옮겼다(2027-01-02).** `src/build_j.py`를 다시 돌리면 15m 남쪽 옛 자리로 돌아간다.
- 캡처 그림은 저장소에 넣지 않는다. 3~4번은 그림 없이도 다시 돌릴 수 있다(`src/*.npz`, `*.pkl`, `dem.json.gz`, `g0.json.gz` = 손대기 전 게임 자료, 풀어서 쓴다).
- `placed_*.json`은 지우지 말 것: 맵 에디터로 저장하면 주석이 사라져 이 좌표로 옛 줄을 찾는다.
- `make_rivers.py`로 `river_data.js`를 다시 만들면 `apply.py j`(그리고 h)를 한 번 더 돌린다.
- 높이(raw): 둔치 = 물 + 1, 동부간선도로 = 물 + 2.75, 건너는 다리 = 간선도로 + 7.2 이상.

## 한강 (2026-12-28)
`src/go_h.sh` = build_h.py → park_h.py → apply.py h. 순서와 자료:
1. `nav.py`·`ext_h.py`: 저장소의 네이버 지도 그림을 이어 붙인 `hx.png`(1px = 4.68raw, 동쪽 바깥은 카카오맵 캡처). `org_h.py`: 고속화도로 색 가림.
2. `main_h.py`: 강변북로(NE1/NW1/N2/N3)·올림픽대로(S) 가운데 선. `roads_h.py`: 다리·램프·나들목·공원 자리(지도 px). `side_h.py`: 나란한 길과 다리를 도시 길에 잇는 점.
3. `build_h.py`: 높이 풀기(다리 = 본선 + 7.6 이상, 본선 = 땅 + 0.7), 램프 붙이기, 나들목(본선 밑 땅깎기 `nd:1` 조각), 여의도 경사로, 서쪽·서울시계 바깥 둔치/물 조각.
4. `park_h.py`: 자전거길·보행로·주차장·운동장.
- 그대로 둔 것: 서빙고~성수의 강변북로, 반포·한남·동호·성수대교 본체.
- 높이는 `dem.json`(게임에서 뽑은 땅 높이)을 쓴다. 땅을 바꾸면 다시 뽑아야 한다.
- `apply.py`는 끝에서 `tools/make_walkerhill/apply_east.py`를 돌려 워커힐 둘레(강변북로 올림픽대교~구리)의 브이월드 자리를 다시 입힌다.
