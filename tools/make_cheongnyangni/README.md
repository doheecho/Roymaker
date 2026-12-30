# 청량리역 만들기

1. `CTX=/tmp/ctx.glb node tools/make_cheongnyangni/build_cheongnyangni.mjs` → `models/place_청량리역_*.glb`, `sign_slots.json`
2. `node tools/make_cheongnyangni/apply_map.mjs` → `map_data.js`(장소·땅·선로), `railway.js`(역 선로 자리표). 다시 돌려도 된다
3. `NODE_MODULES=… python3 tools/make_cheongnyangni/make_editor.py /tmp/ctx.glb` → `cheongnyangni_sign_editor.html`(간판 편집기)

- 자리 값은 `layout.mjs`에 있다: `at(s, u)` — s = 회기 쪽 +, u = 동쪽 +(광장은 -), 높이 0 = 땅(-42.4)
- 무늬는 `tools/make_yongsan/tex.mjs`를 같이 쓴다
- **주의: 1번을 다시 돌리면 `place_청량리역_간판.glb`가 처음 간판으로 돌아간다**
- 회기~창동(안내방송만 나오는 역)은 `trains.js`의 `VIRTUAL_STATIONS`에 있다
