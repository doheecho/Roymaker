# 청계천(청계광장~중랑천) 만들기
> ⚠ 2027-01-02에 도심을 브이월드 자리로 옮겼다. 여기 좌표는 **옛 자리** — 지도 자료를 다시 적용하기 전에 `tools/warp_downtown/README.md`를 읽는다.

자리 `s` = 청계광장에서 하류로 잰 실제 거리(m), `u` = 물길 가운데에서 옆으로 잰 거리(raw, + = 남쪽). 실제 1m = 1.5613 raw.

처음 한 번: `ln -s <node_modules가 있는 곳> node_modules` (three·sharp·@gltf-transform·meshoptimizer). 커밋할 때는 빼 둔다.

1. `python3 layout.py` → `layout.json`, `out_pieces.json` (물·산책로·화단·길가 땅, 다리·계단·경사로 자리)
2. `python3 apply_river.py` → `river_data.js`의 청계천 줄, `cheonggye_data.js`
3. `python3 roads.py` → `map_data.js`의 종로·청계천로·남북 길, `out_roads.json`, `out_bridges.json`
4. `python3 places.py` → 길에 맞춰 옮긴 건물·정류장
5. `node build_walk.mjs [이름]` → `place_청계광장.glb`, `place_청계천산책로01~26.glb`
6. `node build_bridges.mjs [다리 이름]` → `place_청계천_○○교.glb` 21개
7. `python3 apply_places.py` → 장소 줄(1200~1226 산책로, 1240~1260 다리)

여러 번 돌려도 된다. 다리·계단·경사로 자리를 바꾸면 1번부터, 모양만 바꾸면 5·6번만 돌린다.

- **`out_roads.json`은 지우지 않는다.** 맵에디터로 저장하면 `// [청계천]` 표시가 사라져서, 지난번에 넣은 도로를 이 파일의 좌표로 찾아 지운다. 맵에디터에서 옮긴 도로는 못 찾아 겹칠 수 있으니 `roads.py`의 `NS`에도 옮겨 적는다.
- `make_rivers.py`로 `river_data.js`를 다시 만들면 2번을 한 번 더 돌린다.
- `dem.json`은 청계천을 넣기 전 원래 땅 높이(`__nbDebug.rawTerrainY`)다.
- 찻길 다리는 상판·보도를 게임 도로가 그리고(`bridge·noPier·noWall:"LR"·deckA·deckB`), GLB는 옆면·난간·기둥·지붕만 만든다. 걷는 다리는 상판까지 GLB다.
- 도로 속성 `bikeLane: "L"|"R"` = a→b로 볼 때 그쪽 보도에 빨간 자전거길.
