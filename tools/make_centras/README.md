# 센트라스 서쪽 (101~110·127·128·131동, 통합 상가, 단지 땅, 왕십리교회 자리)
- 텐즈힐 1·2단지 도구(`../make_tenshill`, `../make_tenshill2`)를 잘라 다시 쓴다. `px.py` 스카이뷰 px→raw, `layout.py` 둘레 길·동 자리·상가 벽선, `ground.py` 단 높이·계단·산책로·주차장 길, `btex.py` 간판·외벽 무늬, `build.py` 단지 땅과 간판 GLB, `mall.py` 통합 상가 GLB
- 순서: `python3 build.py 출력폴더` → `pack_all.sh 출력폴더` → `python3 apply_map.py`(map_data.js·glb_walks.js의 `[센트라스]` 줄과 centras_ground_data.js) → 버전 문자열 올리기 → `node tools/make_skyview.cjs`
- 동 GLB: `glbs.py 받은GLB폴더`. 107~110·127·128·131은 GLB에 붙어 있던 하단 상가를 빼고(`layout.POD`) 아파트 부분만 쓴다. 스카이뷰 지붕 크기에 맞춰 가로·세로만 조정(`layout.STRETCH`). 107~110·127동과 106동 서쪽·북쪽 날개는 부분별로 남북 위치를 더 맞춘다(`layout.WARP` → `warp.json`·`foot2.json`, WARP를 바꾸면 foot2.json을 지우고 다시 돌린다). 스카이뷰는 정사영이라 지붕 자리가 곧 건물 자리다
- 단 높이(raw, 1m = 1.56): 101~103동 마당 = 북서 상가 지붕 -30.9, 난계로 -39.5~-41, 연결도로 -39.5(서)~-34.9(동), 남서 상가 1층 -33.2(왕십리로 쪽)·-38~-39(연결도로 쪽), 왕십리로길 쪽 1층 D -39.5 / C -38.5 / B -36.7 / A -35
- 난계로는 게임 길이 실제보다 동쪽에 있어 서쪽으로 옮겼다(교차로 두 곳은 그대로). 단지 안에는 차 길이 없고 행인 길만 있다(`glb_walks.js`의 `place_센트라스단지.glb`)
- **간판 GLB(`models/place_센트라스간판.glb`)는 사용자가 로고를 넣어 올리는 파일이다.** `pack_all.sh`에 `signs`를 붙이면 덮어쓴다. 편집기: 저장소의 `centras_sign_editor.html`(다시 만들기 `make_editor.py`)
