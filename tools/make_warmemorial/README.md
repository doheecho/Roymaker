# 전쟁기념관·삼각지 블록

전쟁기념관 전체(본관·회랑·평화의광장·6·25전쟁 조형물·형제의 상·야외전시장·어린이박물관·로얄파크컨벤션), 한강대로 동쪽 상가 줄, 삼각지 남동쪽 동네(대구탕골목~국방레스텔·삼각맨션), 용산파크자이·월드마크·베르디움프렌즈·용산초·몽탄 줄.

- **위치 기준은 브이월드**다. 카카오 좌표(EPSG:5181) → Web Mercator → `vworld_bg.js`와 같은 식(`VWORLD_SHIFT` 포함)으로 raw를 정했다(`layout.py`의 `F_`).
  게임 땅 위성 그림·용산역 철길·이 블록 밖 길은 예전 자리(이 일대에서 약 54m 서쪽) 그대로라, 길은 블록 밖 첫 마디까지 비스듬히 잇고 철길과의 틈은 풀밭(`WBANK`)으로 메웠다.
- `houses.json` 건물 313채(그림 px 윤곽·층수·종류·이름·지붕색), `trees.json` 스카이뷰에서 뽑은 나무 자리, `natural.json` 새 길까지 놓은 게임 땅 높이(길을 바꾸면 게임에서 다시 뽑아야 한다)

## 다시 만들기
1. `python3 build.py 출력폴더` (numpy·shapely·scipy·Pillow 필요, `tools/make_bongwan`·`make_xi`의 도구를 함께 쓴다)
2. `NODE_DIR=… ./pack_all.sh 출력폴더 signs` — 간판에 로고를 넣은 뒤에는 `signs`를 빼고 돌린다
3. `python3 apply_map.py 버전` — 도로·장소·채움 구역·땅 자료·버전. 여러 번 돌려도 된다. 모델을 바꿨으면 `apply_site.py`의 `GV`를 올린다
4. `NODE_MODULES=… python3 make_editor.py 출력폴더` — `warmemorial_sign_editor.html`

main과 `map_data.js`가 충돌하면 main 것을 받고 3번을 다시 돌린다.
