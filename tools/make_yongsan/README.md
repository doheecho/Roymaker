# 용산역 만들기

1. `CTX=/tmp/ctx.glb node tools/make_yongsan/build_yongsan.mjs` → `models/place_용산역_*.glb`, `models/place_용산선_터널.glb`, `sign_slots.json`
2. `node tools/make_yongsan/apply_map.mjs` → `map_data.js`(장소·도로·선로·땅·채움·나무), `railway.js`(역 선로 자리표). 다시 돌려도 된다
3. `NODE_MODULES=… python3 tools/make_yongsan/make_editor.py /tmp/ctx.glb` → `yongsan_sign_editor.html`(간판 편집기)
4. `node tools/make_yongsan/make_trains.mjs` → `trains/line1.glb`, `trains/maum.glb`

- 자리 값은 모두 `layout.mjs`에 있다: `at(s, u)` — s = 선로를 따라 서울역 쪽 +, u = 광장 쪽 +, 높이 0 = 땅(-47.5)
- **주의: 1번을 다시 돌리면 `place_용산역_간판.glb`가 처음 간판으로 돌아간다.** 간판 이미지를 바꿔 둔 뒤라면 그 파일은 따로 지켜 둔다
