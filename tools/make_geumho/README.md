# 금호초등학교 · 열린금호교육문화관 블록
금호초(본관·원형 강당·병설유치원), 열린금호교육문화관, 금호산길 상가 건물, 성덕주택·성덕빌라, 무지개 계단을 `models/place_금호초열린금호.glb` 하나로 만든다(place id 225, 원점 raw (-561.6, 336.6)).

- `layout.mjs` 자리·높이(raw), 둘레 도로, 바닥 구역 / `natural.json` 손대기 전 게임 땅 높이
- `kit.mjs` 형태 도구와 GLB 쓰기 / `signs.js` 간판·무늬 그림 / `build.mjs` 모델 / `sign_slots.json` 간판 자리(build가 씀)
- `apply_map.mjs` 게임에 넣기: `geumho_ground_data.js`(땅 높이, hanjin_ground.js가 읽음), `map_data.js`의 `[금호초블록]` 줄
- `trim_north.mjs` 무수막길 서쪽 블록 GLB에서 학교 부지와 겹치는 옛 화단·축대 잘라내기(한 번 했음. 그 GLB를 새로 만들면 다시)
- `make_editor.py` 저장소 루트의 `geumho_sign_editor.html`

```
export NODE_MODULES=…/node_modules        # three playwright-core sharp esbuild @fontsource/… (kit.mjs 참고)
node tools/make_geumho/build.mjs
python3 tools/make_geumho/make_editor.py  # 반드시 최적화 전 GLB로
node tools/make_geumho/apply_map.mjs      # layout.mjs를 고쳤을 때
```
`build.mjs`를 다시 돌리면 편집기로 넣은 간판 이미지는 사라진다. 높이는 거리뷰 사진 눈대중이다.
