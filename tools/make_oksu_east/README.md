# 옥수역 동쪽 블록 — 옥수현대(101~108) · 옥수어울림(101~103·105~107) · 옥수강변풍림아이원(101~105) · 동인샤인빌 · 이테크빌 · 미타사·독서당로40·42길 주택가

- 자리는 기준 지도(`tools/basemap.py`) 그대로. `px.py`가 카카오 스카이뷰 사진 px ↔ raw를 좌표를 아는 화면과 맞대어 잡았다(네이버 위성과도 2m 안). 3호선 선로·옥수역·동호대교도 2027-01-02에 `tools/make_oksu/align_line3.mjs`로 기준 지도에 맞췄다(최대 4.5m). `make_oksu/apply_map.mjs`를 다시 돌리면 그 뒤에 사람이 고친 길이 지워지니 쓰지 않는다
- `layout.py` 길·부지·동·집 자리와 높이 · `ground.py` 바닥 구역·계단·옹벽 · `natural.json` 만들기 전 지형(다시 뽑지 않는다) · `btex.py` 외벽·간판 그림 · `tower.py` 동 GLB(로고 자리 `logos.json`) · `houses.py` 집·한옥·상가·문주 · `build.py` 땅·집·상가·간판 GLB(간판 자리 `shop_slots.json`)
- 순서: `python3 tower.py 출력폴더 [동…]` → `python3 build.py 출력폴더` → `NODE_DIR=gltf-transform폴더 ./pack_all.sh 출력폴더 [signs]` → `python3 apply_map.py 버전`(다시 돌려도 됨)
- 간판은 `models/place_옥수동쪽간판.glb` 하나(62곳)이고 `oksu_sign_editor.html`에서 이미지로 바꾼다. 바꾼 뒤에는 `pack_all.sh`에 `signs`를 붙이지 않는다. 편집기는 `make_editor.py`
- `station_shop.mjs`: `place_옥수역_3호선.glb`에 들어 있던 어림 상가(어울림 상가 자리)를 떼고, 역 옆 보도를 독서당로40길 가장자리에서 끊는다. 옥수역을 `tools/make_oksu/build_oksu.mjs`로 다시 뽑으면 이것도 다시 돌린다
- `apply_map.py`가 함께 고치는 것: 동호대교 동쪽 차도 네 토막(기준 지도 쪽으로 3~4.5m 서쪽), 옛 좁은 길 세 토막 삭제, 정류장 1806 자리, 블록 안 나무 정리
- 장소 번호 5200~5241, 땅 둘레 구역값 -43000대
- 어림: 단 높이와 일부 층수(현대 103·106·107·108동 13층, 풍림 13~15층, 이테크빌 13층, 동인샤인빌 12층), 건물 뒷면, 주택가 안쪽 집. 추측한 상호는 `btex.py`의 `NAMES`·`SHOPN`
