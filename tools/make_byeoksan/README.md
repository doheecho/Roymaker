# 금호동 벽산아파트 구역 (독서당로·대현산장미원·독서당공원 포함)

> **주의(2027-01-02):** 이 폴더의 좌표는 옛 자리다. 게임 안 단지는 기준 지도(브이월드) 자리로 옮겼으니, 다시 돌리기 전에 [`tools/warp_geumho/README.md`](../warp_geumho/README.md)를 읽는다.
- `px.py` 지도 px → 게임 raw(`R` 네이버 캡처, `K` 카카오맵 캡처 1px=0.33m), `layout.py` 도로·블록·동 자리, `ground.py` 단 높이·주차장·빈 땅, `btex.py` 무늬·간판 글자, `build.py` 땅 GLB(남문 고가 옹벽·기둥 `flyover` 포함) + `park.py`(장미원·독서당공원) + `mall.py`(하이피아) + `west_shops.py`(금호힐·새마을금고·금호연풍교회·트리니엘) + 가게 간판 모음
- 순서: `python3 build.py 출력폴더 [danji park mall shops 중 일부]` → `pack_all.sh 출력폴더` → `python3 apply_map.py`(map_data.js의 `// [벽산]` 줄과 byeoksan_ground_data.js를 다시 쓴다. 여러 번 돌려도 된다. 약 2분 반) → 게임 파일의 버전 문자열 올리기
- 길은 GLB에 없고 map_data.js ROAD_SEGMENTS에 있다. 단지 길 높이는 layout.py `NEW`, 둘레 산비탈·독서당로 쪽 길은 `NAT`(원래 지형을 따라감). 맵 에디터에서 길만 옮기면 땅 높이가 어긋나니 여기서 고친다.
- 남문 고가는 `EL`(게임의 다리 도로, deckA/deckB). 밑의 두 차로는 `55길 고가 밑 차로`·`55길 남쪽 차로`.
- 동 자리는 `BB`(카카오맵 윤곽 px). 동 GLB를 바꾸면 foot.json을 지우고 다시 돌린다(`tris()`가 읽는 f32는 GLB 삼각형 좌표를 float32로 편 파일).
- 가게 간판은 `models/place_벽산상가간판.glb` 하나에 모아 두었다. 로고 이미지는 저장소의 `byeoksan_sign_editor.html`에서 넣고 받은 GLB로 덮어쓴다(이 파일은 압축하지 않는다). 편집기 다시 만들기: `NODE_MODULES=… python3 make_editor.py 출력폴더`
