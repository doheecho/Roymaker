# 워커힐 일대 (호텔·골프클럽·애스톤하우스·아차산로·강변북로)

다시 만들기: `NODE_DIR=<node_modules 부모 폴더> bash run.sh /tmp/wk [버전] [signs]` — 모델 → 압축 → 게임 자료까지. 여러 번 돌려도 된다.
`signs`를 붙이면 간판 GLB를 새로 덮어쓴다(에디터로 넣은 로고가 사라진다).

- `layout.py` 길·건물 윤곽·터·옹벽·땅 높이. `python3 layout.py`는 길마다 최대 기울기를 찍는다.
- `build.py` GLB 16개와 `places.json`. `mesh.py`는 그 도구.
- `apply_map.py` 땅 자료(`walkerhill_ground_data.js`)·도로·장소(번호 7630~7709)·나무·땅 무늬·강 자료를 게임에 넣는다. 표시: `// [워커힐]`, `// [워커힐 강변북로]`.
- `natural.json`(만들기 전 지형)·`old_roads.json`(지운 옛 길)·`express.json`(강변북로 차로 높이)은 **다시 뽑지 않는다**.
- 간판 로고는 비어 있다: `walkerhill_sign_editor.html`.
- `tools/make_rivers.py`·`make_riverside`를 다시 돌리면 강변북로 옆의 잘못된 물(만)이 되살아난다. 그 뒤에 `apply_map.py`를 한 번 더 돌린다.

## 자리
카카오 캡처를 `img/editor_naver/` 위성에 맞춰 잡았다(1m 안팎). **기준 지도(`tools/basemap.py`)로는 약 28 raw(18m) 동쪽이다.**
카카오 로드뷰 촬영 좌표로 잰 값이고, 네이버 기준으로 그린 이 일대(기존 강변북로·광장동·구리 쪽 길)가 함께 밀려 있어 워커힐만 옮기지 않았다.
옮길 때는 이 일대 전체를 함께 옮긴다.

## 어림한 곳
로드뷰가 없어 위성 윤곽만 보고 만든 것: 애스톤하우스, 피자힐, 빌라, 포레스트파크, 서쪽 벽돌집. 건물 높이는 로드뷰 눈대중이다.
