# 논골사거리 상가(홍일빌딩 + 성산교회 건물)
금호파크힐스 동쪽 두 건물과 뒤 담장을 `models/place_논골상가.glb` 하나로 만든다(place id 26, 태권도장 자리는 모델 없는 id 25).

- `layout.mjs` 건물 외곽·벽산아파트 후문길·땅 높이 / `ground.json` 손대기 전 게임 땅 높이(2 raw 격자)
- `signs.js` 간판·벽 무늬 그림(크롬 캔버스) / `build.mjs` GLB / `sign_slots.json` 간판마다 그림 칸과 위치(build가 씀)
- `apply_map.mjs` map_data.js에 도로·"논골 후문길 n" 지형·place 25·26을 넣는다(여러 번 돌려도 같음)
- `make_editor.py` 저장소 루트의 `nongol_sign_editor.html`(간판 이미지 넣기)

```
npm i three playwright-core sharp esbuild @fontsource/…   # signs.js·build.mjs 위쪽에 적힌 글꼴
NODE_MODULES=…/node_modules node tools/make_nongol/build.mjs
NODE_MODULES=…/node_modules python3 tools/make_nongol/make_editor.py   # 반드시 최적화 전 GLB로
node tools/make_nongol/apply_map.mjs
```
주의
- `build.mjs`를 다시 돌리면 편집기로 넣은 간판 이미지는 사라진다. 편집기에서 "GLB 받기"로 받은 파일을 `models/`에 덮어쓰면 된다.
- 지형 조각은 `walls:false`여야 한다(벽이 있으면 비탈에 틈이 생긴다). 이름이 "논골 후문길"로 시작하는 조각은 `neighborhood3d.js`의 `FIXED_SHAPE_RE`가 파크힐스 비탈 보정에서 뺀다.
