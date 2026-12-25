# 기차 모델 (KTX-산천 · ITX-청춘 · 수인분당선 · 경의중앙선)

`trains.js`가 읽는 게임용 모델입니다. **`models/` 폴더로 옮기지 마세요** — 자동 최적화가 칸 구조를 합쳐 버려 곡선에서 꺾이지 않습니다.

모델을 바꾸려면 (예: 로고 수정)
1. 미리보기 `trains.html`에서 열차마다 "GLB 저장"
2. `npm install --no-save @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 sharp meshoptimizer`
3. `node tools/make_trains.mjs 저장한파일.glb trains/ktx.glb` (itx · suin · gj도 같은 방식)
4. `trains.js`의 `TRAIN_ASSET_VERSION`을 새 값으로 바꾸고, `trains.js`를 부르는 `neighborhood3d.js`와 `index.html`의 `?v=`도 올리기

운행 배치: 왕십리~서울역 복복선 바깥쪽 = 경의중앙선, 안쪽 = KTX-산천·ITX-청춘 / 왕십리역 전용선 = 수인분당선·경의중앙선 / 서울역 종착선 = KTX-산천
역 안에서 지나는 길은 `railway.js`의 `STATION_RAILS[…].routes`(역 모델의 레일을 잰 값)입니다.

- `line3.glb`(3호선 주황 전동차)는 `node tools/make_oksu/make_line3_train.mjs`가 `gj.glb`의 색을 바꿔 만든다. 로고·편성 번호 자리는 비워 두었다.
- `line1.glb`(1호선 전동차)·`maum.glb`(ITX-마음)는 `node tools/make_yongsan/make_trains.mjs`가 `gj.glb`·`itx.glb`의 색을 바꿔 만든다. 로고 자리는 비워 두었다 — 고친 GLB를 같은 이름으로 덮어쓰면 된다(`TRAIN_ASSET_VERSION`도 올리기). 1호선 급행은 `line1.glb`를 같이 쓴다.

용산역(2026-12-26): 서쪽부터 10·9번 타는 곳 = KTX·ITX-마음, 6·5번 = 1호선(남영역에 선다), 4·3번 = 1호선 급행(남영역 통과), 2·1번 = 경의중앙선·ITX-청춘. 12번 KTX, 8번 ITX-마음은 서 있기만 한다(`railway.js` 자리표의 `parked`).
