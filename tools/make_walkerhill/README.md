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
- `tools/make_rivers.py`·`make_riverside`·`make_grandpark`을 다시 돌리면 옛 물가·자전거길·천호대로 동쪽이 되살아난다. 그 뒤에 `apply_east.py`를 한 번 더 돌린다.
- 옮기지 않은 곳: 한강 남쪽(천호·강동), 강변북로 z 2640 남쪽(올림픽대교 쪽)과 z -2800 북쪽(구리암사대교 쪽).

## 어림한 곳
로드뷰가 없어 위성 윤곽만 보고 만든 것: 애스톤하우스, 피자힐, 빌라, 포레스트파크, 서쪽 벽돌집. 건물 높이는 로드뷰 눈대중이다.
