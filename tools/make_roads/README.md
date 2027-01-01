# 지하차도 갈림목·터널 길
`apply_map.mjs`가 `map_data.js`에 `// [갈림목]` 표시가 붙은 도로 줄과 `ROAD_ISLANDS`(화단)를 넣는다. 다시 돌려도 됨.

    node tools/make_roads/apply_map.mjs
- 좌표는 브이월드 기준. `geo.mjs`가 raw ↔ 위경도를 바꾼다(`vworld_bg.js`의 `VWORLD_SHIFT`를 읽음)
- 맵 에디터로 저장하면 표시 주석이 사라진다. 그 뒤에는 이 도구가 멈추니 에디터로 고친다
- `make_sambu`·`make_haengdang`·`make_civic`의 적용 도구를 다시 돌리면 성동지하차도 옆길이 예전 모양으로 돌아갈 수 있다 → 그 뒤 이 도구를 다시 돌린다
- `clip_haengdang.mjs`: 행당1동 블록 GLB 바닥이 새 옆길 위로 나온 조각을 자른다. 블록 GLB를 다시 뽑으면 한 번 더

## 도로 줄에 쓰는 값
- 옆길: `oneway`, `nodeA/nodeB`(본선에 붙는 자리), `swL/swR`(쪽마다 보도 폭, 숫자 또는 [A끝, B끝])
- 터널: `bore: "이름"`, `boreStyle: "concrete|stone|relief|arch"`. 나머지(높이·입구·굴 안)는 `road_tunnels.js`가 만든다.
  같은 이름으로 이어진 토막은 한 터널, 나란한 일방통행 두 줄은 쌍굴. 입구는 산이 막 높아지기 시작하는 자리에 둔다
