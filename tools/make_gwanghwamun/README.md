# 광화문광장 블록 만들기
> ⚠ 2027-01-02에 도심을 브이월드 자리로 옮겼다. 여기 좌표는 **옛 자리** — 지도 자료를 다시 적용하기 전에 `tools/warp_downtown/README.md`를 읽는다.

1. `python3 layout.py` → `layout.json`(바닥·지하차도 자리), `roads.json`(도로·땅 파기). 자리 값은 카카오맵 화면 픽셀로 적는다: `P('A4', x, y)`
2. `CTX=/tmp/ctx.glb node build.mjs` → `models/place_광화문광장블록.glb`, `models/place_광화문광장블록_간판.glb`, `sign_slots.json`, `trees.json`
3. `python3 apply_map.py` → `map_data.js`(장소·도로·땅·나무). 다시 돌려도 된다(`[광화문블록]` 줄을 새로 쓴다)
4. `NODE_MODULES=… python3 make_editor.py /tmp/ctx.glb` → `gwanghwamun_sign_editor.html`(간판 편집기)

- 도로 자리(보도 포함)는 바닥에서 비워 둔다. 도로를 옮기면 `layout.py`의 `road(...)`를 고치고 1~3을 다시 돌린다.
- `base_terrain.json`은 지하차도를 파기 전 게임 땅 높이(6 raw 격자)다. 지하차도를 넣은 뒤 다시 뽑으면 안 된다.
- **주의: 간판 이미지를 바꿔 둔 뒤 2번을 돌릴 때는 `KEEP_SIGNS=1`을 붙인다**(안 붙이면 간판이 처음 그림으로 돌아간다).
- 건물 윤곽은 카카오맵 일반지도의 건물 선(밝은 회색 차이를 키워서 읽음)과 스카이뷰에서 읽었다. 간판 글자·색·자리는 거리뷰 사진을 따른다
- 글꼴: 간판은 무료 글꼴(OFL — Black Han Sans, Do Hyeon, Jua, Yeon Sung, Gugi, Song Myung, Hahmlet, Nanum 계열, East Sea Dokdo, Noto)을 `~/.fonts`에 깔고 만든다(npm `@expo-google-fonts/*`)
- 정부기관 글씨: 정부상징체 글꼴 파일을 깔고 `GOV_FONT="글꼴 이름" node build.mjs`로 만들면 그 글꼴로 바뀐다. 지금은 Pretendard GOV(npm `pretendard-gov`)
