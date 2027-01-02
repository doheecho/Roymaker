# 워커힐 일대 (호텔·골프클럽·애스톤하우스·아차산로·강변북로)

다시 만들기: `NODE_DIR=<node_modules 부모 폴더> bash run.sh /tmp/wk [버전] [signs]` — 모델 → 압축 → 게임 자료까지. 여러 번 돌려도 된다.
`signs`를 붙이면 간판 GLB를 새로 덮어쓴다(에디터로 넣은 로고가 사라진다).

- `layout.py` 길·건물 윤곽·터·옹벽·땅 높이. `python3 layout.py`는 길마다 최대 기울기를 찍는다.
- `build.py` GLB 16개와 `places.json`. `mesh.py`는 그 도구.
- `apply_map.py` 땅 자료(`walkerhill_ground_data.js`)·도로·장소(번호 7630~7709)·나무·땅 무늬를 게임에 넣는다. 표시: `// [워커힐]`.
- `natural.json`(만들기 전 지형)·`old_roads.json`(지운 옛 길)은 **다시 뽑지 않는다**.
- 간판 로고는 비어 있다: `walkerhill_sign_editor.html`.

## 자리 (2027-01-02 브이월드 기준으로 옮김)
- `layout.py`·`build.py` 안의 숫자는 카카오 캡처에서 딴 **옛 좌표**다. 게임에 넣을 때 `east.py`의 `D = (-33, +27)` raw(서쪽 21m·남쪽 17m)만큼 옮겨 브이월드 자리로 간다.
- `east.py`에는 브이월드 영상에서 바로 읽은 게임 좌표가 있다: 강변북로 분리대, 천호대로·천호대교·광나루로·아차산로·광진교 중심선, 물가, 자전거길, 램프.
- `apply_east.py`가 그 길들을 놓고(`// [동쪽 큰길]`), 강변북로를 물 위 고가로 바꾸고, `river_data.js`의 물가(`"vw":1`)와 `riverside_data.js`의 산책로를 고친다. `apply_map.py` 다음에 돌린다(`run.sh`가 둘 다 돌린다).
- `base_east.json`·`base_river.json`·`base_water.json` = 고치기 전 줄. 다시 뽑지 않는다.
- `tools/make_rivers.py`·`make_riverside/apply.py`·`make_grandpark/apply_map.py`·`make_gangdong/apply_map.py`는 끝에서 `apply_east.py`를 저절로 돌린다. 그래서 다시 돌려도 이 일대의 옛 물가와 길이 되살아나지 않는다(버전을 안 주면 지금 게임의 버전을 쓴다). 되살아나는 옛 줄은 `base_east.json`·`base_ends.json`에 적힌 좌표로 지운다.
- `make_riverside/apply.py h`는 이 일대 밖(서울숲·월드컵경기장 둘레 등)에서 나중에 고친 한강 길도 옛 자리로 되돌린다. 꼭 필요할 때만 돌리고 `git diff`로 확인한다.
- `east_ends.py` = 강변북로 양쪽 끝(올림픽대교·구리암사대교 나들목)과 천호대교 원형 램프. 본선은 z 3360(잠실철교 앞)~-3600을 브이월드 분리대에 맞췄다. 램프는 `RAMPS`에 진행 방향 차례로 적고, 붙일 마디는 가까운 것을 저절로 고른다. 높이는 `ground_ends.npz`(게임에서 잰 땅) 위로 올린다.
- `"vw":1` 강 조각은 `tools/warp_jungnang`이 옮기지 않는다(`jn:1`이지만 중랑천이 아니라 한강 물).
- 옮기지 않은 곳: 한강 남쪽(게임의 올림픽대교 남단은 실제보다 북동쪽으로 약 26m, 구리암사대교 남단은 약 13m 어긋남 — 두 다리는 물 위에서 옛 남단 자리로 서서히 잇는다), 잠실철교·잠실대교, 강변북로 z 3560 남쪽.
- 만들지 않은 길: 강변북로(구리 방향) → 아차산로, 아차산로 → 강변북로(구리 방향) 고가, 올림픽대교 밑 강변 쪽 나란한 길.

## 어림한 곳
로드뷰가 없어 위성 윤곽만 보고 만든 것: 애스톤하우스, 피자힐, 빌라, 포레스트파크, 서쪽 벽돌집. 건물 높이는 로드뷰 눈대중이다.
