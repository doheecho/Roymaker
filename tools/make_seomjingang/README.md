# 섬진강민물장어 (평창문화로 108)
`layout.mjs`(자리·땅 높이·주차된 차) → `build.mjs`+`art.js`(GLB, 간판·창문 그림) → `apply_map.mjs`(평창문화로 선형·터·가게 자리, 다시 돌려도 됨)

    NODE_MODULES=…/node_modules node tools/make_seomjingang/build.mjs     # 필요한 패키지는 build.mjs 위쪽
    node tools/make_seomjingang/apply_map.mjs
- 모델은 m 단위, 배율 1.56. X = 가게를 바라볼 때 오른쪽, Z = 길 쪽, 원점 = 본 건물 앞벽 가운데
- `ground.json`: 손대기 전 땅 높이(8 raw 격자). 다시 뽑지 말 것
- `car_*.webp`: models/car_*.glb의 그림을 풀어 둔 것
- 간판 글자는 `art.js`의 `signs()`에서 고친다
- 셔터는 달지 않는다(neighborhood3d.js `NO_SHUTTER_IDS`)
