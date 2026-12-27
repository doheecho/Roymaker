# 신금호파크자이·금호중앙교회
- `px.py` 네이버 캡처 px → raw, `layout.py` 매봉18길 등 새 길·단지 둘레·동 자리·교회 터, `ground.py` 단 높이·계단·경사로, `btex.py` 무늬·간판 글자, `build.py` 땅 GLB(옹벽·상가·문주·주차장 입구·엘리베이터탑·조경)와 간판 GLB
- 순서: `python3 build.py 출력폴더` → `pack_all.sh 출력폴더` → `python3 apply_map.py`(map_data.js의 `// [파크자이]` 줄과 xipark_ground_data.js를 다시 쓴다) → 버전 문자열 올리기
- 단 높이(raw): 서쪽 26(101·102·106·110), 가운데 22.5(103·104·105·107), 108동 18.2(= 상가 지붕), 109동 18.6. 정문 길은 금호로에서 16.6으로 올라가 가운데 단 밑 주차장으로 들어간다
- 동 GLB는 배율 1.45(지도 윤곽에 맞춤), 나머지는 1.585. 동 GLB를 바꾸면 foot.json을 지우고 다시 돌린다
- 간판 로고는 저장소의 `xipark_sign_editor.html`에서 이미지를 넣고 받은 GLB로 `models/place_신금호파크자이간판.glb`를 덮어쓴다. 편집기 다시 만들기: `NODE_MODULES=… python3 make_editor.py 출력폴더`
- **간판 GLB에는 사용자가 넣은 로고가 들어 있다.** `pack_all.sh 출력폴더`는 간판을 건드리지 않는다(`pack_all.sh 출력폴더 signs`일 때만 덮어씀)
- 교회 GLB는 실제 길이에 맞춰 가로로 1.25배 늘렸다(`church.mjs`, `layout.py`의 CK·CR). 교회 GLB를 새로 받으면 `node church.mjs 입력 출력 1.25`를 다시 돌린다
