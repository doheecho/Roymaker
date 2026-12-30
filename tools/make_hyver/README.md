# 래미안신당하이베르 (101~115동·단지 땅·상가·간판·단지 큰길과 둘레 길)
- 텐즈힐 도구(`../make_tenshill`)와 같은 짜임. `layout.py` 길·블록·동 자리, `ground.py` 단 높이·계단·터널·비탈, `btex.py` 간판·벽 무늬, `build.py` 땅 GLB와 간판 GLB, `adj.json` 동별 [회전, 배율, dx, dz]
- 순서: `python3 build.py 출력폴더` → `pack_all.sh 출력폴더` → `python3 apply_map.py`(map_data.js의 `// [하이베르]` 줄과 hyver_ground_data.js) → 버전 문자열 올리기 → `node tools/make_skyview.cjs`
- 동 GLB: `glbs.sh 받은폴더 [동…]`. 모양은 그대로 압축만 한다. 스카이뷰 윤곽에 맞춰 배율만 0.93~1.05로 조정
- 좌표: 카카오 스카이뷰(폭 2419px) → raw: x = -568.902 + .2786·px, z = -1492.248 + .2786·py. 실제 1m = raw 1.56
- 단 높이(raw): 가운데 마당(터널 지붕, 104~111동) -12.9, 101동 -18.2, 102동 -17.5, 103동 -20.6, 112·113동 -6.6, 114동 -12.3, 115동 -13.5, 상가 1층 -30.2
- 큰길은 가운데 마당 밑을 터널로 지난다. 터널 지붕은 부지(SITE) 밖이라 지형이 아니라 GLB 윗면을 밟는다. `?fly=1`에서는 GLB 윗면 계산이 멈추므로 보행 확인은 일반 모드로 한다
- 남쪽 숲 쪽 둘레는 지형을 부지 끝 높이까지 낮춰 원래 비탈로 이어 붙인다(`apply_map.py`의 `_s`, `_T`)
- **간판 GLB(`models/place_래미안신당하이베르간판.glb`)는 사용자가 로고를 넣어 올리는 파일이다.** `pack_all.sh`에 `signs`를 붙이면 덮어쓴다. 편집기: `hyver_sign_editor.html`(다시 만들기 `make_editor.py`)
