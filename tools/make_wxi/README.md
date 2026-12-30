# 왕십리자이 (단지 땅·단차·옹벽·101동 상가·주차장 입구·배롱소공원·둘레 도로 + 앞으로 넣을 땅 정비)
- `px.py` 카카오 스카이뷰 px → raw, `layout.py` 둘레 길·동 자리·단 높이·앞으로 넣을 땅(PADS_), `ground.py` 단·단지 길·계단·주차장 입구·배롱소공원, `btex.py` 무늬·글자, `build.py` 땅 GLB와 간판 GLB
- 순서: `python3 build.py 출력폴더` → `NODE_DIR=… ./pack_all.sh 출력폴더` → `python3 apply_map.py`(map_data.js `// [왕십리자이]` 줄, town_lanes.js `wxi` 줄, wxi_ground_data.js를 다시 쓴다) → 버전 문자열 올리기
- 동 GLB: `NODE_DIR=… python3 glbs.py 받은GLB폴더 [101 …]` — 모양은 그대로, 가로·세로만 스카이뷰 길이에 맞춘다(`fit.json`, 높이 배율 1.5). 101동만 `clip101.mjs`로 원본 아래쪽 상가 자리를 잘라 내고 새 상가(danji.glb)로 바꿨다. 정문 GLB는 받은 그대로
- 단 높이(raw, 우리집 = 0): 정문 회전교차로 5.0 / 102·103 4.6 / 104 3.4 / 101 앞마당 2.4 / 101 상가 옥상 7.1 / 상가 바닥 -3.6 / 아랫마당(105·106·107) -3.6 / 배롱소공원 -6.2 / 무학봉길 쪽 주차장 입구 -13.4
- `natural.json`: 이 단지를 넣기 전 게임 땅 높이(다시 뽑지 않는다). 난계로·무학봉길 높이는 원래 게임 값을 그대로 쓴다
- **풍림과 함께 쓰는 길(무학봉7길·왕십리자이 앞·무학봉길 동쪽)은 이제 이 폴더가 만든다.** `make_pungnim/apply_map.py`는 그 길과 왕도교회(522)를 건너뛴다
- 앞으로 넣을 땅: 어울림소공원(PARKS 2945, `fine: true` = 비탈에 맞춰 잔디를 잘게 깐다)·무학봉 비탈(2946), 하왕십리금호베스트빌·왕십리KCC스위첸 터(GROUND_ZONES 흙바닥). 단지를 만들 때 해당 줄과 `layout.py`의 PADS_를 지우고 바꾼다
- **간판 GLB(`models/place_왕십리자이간판.glb`)는 사용자가 로고를 넣어 올리는 파일이다.** `pack_all.sh`에 `signs`를 붙이면 덮어쓴다. 편집기: 저장소 맨 위 `wxi_sign_editor.html`(다시 만들기: `NODE_MODULES=… python3 make_editor.py 출력폴더`)
