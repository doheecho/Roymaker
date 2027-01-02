# 남산공원 (백범광장 ~ 안중근의사기념관 ~ 남산도서관 ~ 한양도성 유적전시관 ~ N서울타워 오름길)
> ⚠ 2027-01-02에 도심을 브이월드 자리로 옮겼다. 여기 좌표는 **옛 자리** — 지도 자료를 다시 적용하기 전에 `tools/warp_downtown/README.md`를 읽는다.

`NODE_DIR=<node_modules가 있는 폴더> tools/make_namsan/run.sh <출력폴더> <버전> <모델 ver>` — 모델 → 압축 → 게임에 넣기. 다시 돌려도 된다.
출력폴더에 압축 전 원본 GLB(bb·top·climb·ahn·lib·exh)가 남는다. Noto Sans/Serif CJK 글꼴이 있어야 한다.

- `layout.py` 길·부지·성곽·오름길 자리(raw). 자리는 여기만 고친다. `natural.json`은 만들기 전 땅 높이라 지우지 않는다
- `ground.py` 걷는 바닥 높이와 재질 영역, `build.py` 땅·작은 시설·나무, `halls.py` 건물 세 동, `climb.py` 계단·전망대·팔각정
- `split_owner.mjs` 저장소 주인의 `place_남산도서관.glb`(실제로는 교육연구정보원)에서 바닥판·기념관·나무를 빼고 건물만 쓴다. 원본 파일은 고치지 않는다
- `apply_map.py` `namsanpark_ground_data.js`를 쓰고 `map_data.js`(`// [남산공원]`)·`hanjin_ground.js`·`town_lanes.js`·버전을 고친다
- 성곽은 모델이 아니라 맵 에디터의 `hanyang_wall` 30토막

주의
- `tools/make_seoulstation_front/apply_map.py`를 다시 돌리면 옛 소월로 토막 (-6364.5,17.2)→(-6235.2,108)이 되살아난다. 그 뒤에 이 도구의 `apply_map.py`를 다시 돌린다
- main과 충돌하면: `hanjin_ground.js`·`map_data.js`·`town_lanes.js`·`index.html`은 main 것을 받고 `apply_map.py <새 버전> <모델 ver>`를 다시 돌린다
- 계단이 지나는 자리의 나무는 `thin_tower_trees.mjs 원본타워.glb 새타워.glb ring.json`으로 `place_N서울타워.glb`에서 뺐다. ring.json은 `SB.buffer(2)` 바깥선 좌표. 타워 모델을 다시 뽑으면 한 번 더 돌리고 map_data.js 663의 `ver`를 올린다
- 자리는 카카오맵 캡처를 `img/editor_naver/sat_wide.webp`에 맞춘 것이다(브이월드와는 아직 겹쳐 보지 않음)
