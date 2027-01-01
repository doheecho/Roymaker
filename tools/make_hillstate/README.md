# 힐스테이트 서울숲리버 · 금호로 삼거리 · 용비교 · 응봉산

순서: `python3 build.py 출력폴더` → `NODE_DIR=… ./pack_all.sh 출력폴더 signs` → `python3 apply_map.py 버전` → `NODE_MODULES=… python3 make_editor.py 출력폴더`

- **로고를 넣은 뒤에는 `pack_all.sh`에 `signs`를 붙이지 않는다** — 간판 GLB가 덮여 로고가 사라진다.
- 간판·로고는 `hillstate_sign_editor.html`에서 바꾸고, 받은 `place_힐스테이트서울숲리버간판.glb`를 `models/`에 덮어쓴다(압축하지 않은 GLB라야 편집기에서 다시 열린다).

| 파일 | 하는 일 |
|---|---|
| layout.py | 좌표 변환, 도로 중심선·높이, 땅 구역(SHAPES), 동 배치(T_)·바닥 높이(TH) |
| ground.py | 단지 안 단차·옹벽·정문길·주차장 경사로, 응봉산 높이·산책로·계단 |
| build.py / near.py / hill.py | GLB 만들기(아파트·단지·둘레 건물·응봉산·간판) |
| apply_map.py | map_data.js·hanjin_ground.js·hillstate_ground_data.js에 넣기(다시 돌리면 예전 줄을 지우고 새로) |
| natural.json | 손대기 전 게임 지형(다시 뽑지 말 것) |

높이(raw, 우리집=0): 삼거리·굴다리 -43.5, 뚝섬로 고가 약 -33~-36, 용비교 상판 -33, 정문 -29.4→-25, 서쪽 데크 -22.5, 동쪽 단 -18.9, 112동 -23.6, 113동 -25.2, 응봉산 꼭대기 42.

게임 쪽 규칙(neighborhood3d.js)
- 이름이 `뚝섬로 `·`금호로 `·`용비교 `·`옥수동 `으로 시작하는 땅 구역은 적어 둔 높이를 그대로 쓰고(FIXED_SHAPE_RE), 옹벽을 앞 구역에 미루지 않는다.
- 도로의 `noCrossing: true`는 선로 옆 길에 자동 철도건널목이 생겨 땅이 선로 높이로 눌리는 것을 막는다.
