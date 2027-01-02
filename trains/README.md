# 기차 모델 (KTX-산천 · ITX-청춘 · 수인분당선 · 경의중앙선)

`trains.js`가 읽는 게임용 모델입니다. **`models/` 폴더로 옮기지 마세요** — 자동 최적화가 칸 구조를 합쳐 버려 곡선에서 꺾이지 않습니다.

모델을 바꾸려면 (예: 로고 수정)
- **자동 최적화(권장)**: 미리보기 `trains.html`에서 "GLB 저장"으로 만든 파일을 `trains/` 폴더에 올리고 `main`에 푸시(또는 GitHub 웹에서 Upload files)하면 `.github/workflows/train-glb-optimize.yml`이 자동으로 실행됩니다. 아직 최적화되지 않은 `trains/*.glb`만 `tools/make_trains.mjs --new`로 변환(원거리 LOD `Far_i` 생성·WebP·meshopt·금속값 제거)하고 `TRAIN_ASSET_VERSION` 및 `?v=` 캐시 버전까지 자동 갱신해 커밋합니다.
- **수동 최적화**:
  1. `npm install --no-save @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 sharp meshoptimizer`
  2. `node tools/make_trains.mjs --new trains` (또는 단일 파일 `node tools/make_trains.mjs 저장한파일.glb trains/ktx.glb`)
  3. `trains.js`의 `TRAIN_ASSET_VERSION`과 `neighborhood3d.js`·`index.html`의 `?v=` 올리기

운행 배치: 왕십리~서울역 복복선 바깥쪽 = 경의중앙선, 안쪽 = KTX-산천·ITX-청춘 / 왕십리역 전용선 = 수인분당선·경의중앙선 / 서울역 종착선 = KTX-산천
역 안에서 지나는 길은 `railway.js`의 `STATION_RAILS[…].routes`(역 모델의 레일을 잰 값)입니다.

- `line3.glb`(3호선 주황 전동차)는 6량 전동차 모델을 사용한다.
- `line1.glb`와 `line1_kwangwoon.glb`는 1호선 완행·급행 선로에서 번갈아 혼용 운행한다.
- `maum.glb`(ITX-마음)는 6량 편성(`ITX_Maum_6Car`)을 사용한다.

용산역(2026-12-26): 서쪽부터 10·9번 타는 곳 = KTX·ITX-마음, 6·5번 = 1호선(남영역에 선다), 4·3번 = 1호선 급행(남영역 통과), 2·1번 = 경의중앙선·ITX-청춘. 12번 KTX, 8번 ITX-마음은 서 있기만 한다(`railway.js` 자리표의 `parked`).

지하 구간에서만 다니는 열차(2027-01-02): `line9`(9호선·급행) · `sbd`(신분당선) · `arex`(공항철도) · `ui`(우이신설선, 2량) · `gyeonggang`(경강선, 4량) · `gtx`(GTX-A, 한 짝 문이라 문짝 노드가 `_Rear`만 있음). 노선과 파일의 짝은 `subway_scene.js`의 `LINE_TO_TRAIN_GLB`.
