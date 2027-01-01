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
| ../make_real/fac.py | 로드뷰 사진대로 그린 외벽·창·벽돌·가게 앞면 무늬(서울숲푸르지오와 함께 쓴다) |
| natural.json | 손대기 전 게임 지형(다시 뽑지 말 것) |

좌표: 배치는 카카오 스카이뷰 기준(옛 좌표)으로 적고, 마지막에 `layout.F`로 옮겨 main의 금호로·독서당로(금호삼성래미안 작업에서 옮긴 길)에 맞춘다. 건물은 모양 그대로(묶음별 이동 `SHM`, 회전 `ROT`), 사이 땅만 부드럽게 줄어든다. 새 좌표 → 옛 좌표는 `Fi`. 금호로·독서당로를 다시 옮기면 `KN1`·`DNR`·`DNW`와 `natural.json`을 바꾸고 다시 돌린다.

높이(raw, 우리집=0): 삼거리·굴다리 -43.5, 뚝섬로 고가 -33.9, 용비교 상판 -33, 정문 약 -36→-28.5, 서쪽 데크 -26, 동쪽 단 -22.4, 112동 -27.1, 113동 -28.7, 응봉산 꼭대기 42.

게임 쪽 규칙(neighborhood3d.js)
- 이름이 `뚝섬로 `·`금호로 `·`용비교 `·`옥수동 `으로 시작하는 땅 구역은 적어 둔 높이를 그대로 쓰고(FIXED_SHAPE_RE), 옹벽을 앞 구역에 미루지 않는다.
- 도로의 `noCrossing: true`는 선로 옆 길에 자동 철도건널목이 생겨 땅이 선로 높이로 눌리는 것을 막는다.
