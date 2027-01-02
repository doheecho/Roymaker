# 서울역 앞(서울스퀘어 둘레 ~ 숭례문 ~ 후암로)
> ⚠ 2027-01-02에 도심을 브이월드 자리로 옮겼다. 여기 좌표는 **옛 자리** — 지도 자료를 다시 적용하기 전에 `tools/warp_downtown/README.md`를 읽는다.
`layout.py`(좌표식·도로·부지) → `ground.py`(건물 윤곽·바닥) → `build.py`(모델, 무늬·간판은 `btex.py`) → `pack_all.sh` → `apply_map.py`(맵·땅 자료)

    NODE_DIR=노드폴더 ./all.sh 출력폴더 [signs]                  # 한꺼번에. 다시 돌려도 된다
    NODE_MODULES=… python3 make_editor.py 출력폴더              # 간판·로고 편집기(seoulstation_sign_editor.html)
- `NODE_DIR`은 node_modules(@gltf-transform, meshoptimizer, sharp, esbuild, three)가 있는 폴더
- `signs`는 간판 GLB까지 덮어쓴다. **편집기에서 로고를 넣은 뒤에는 붙이지 않는다**
- 좌표 K = 카카오맵 일반지도 캡처(0.625m/px). raw x = -7669.02 + .97484·Kx + .00143·Ky, z = -424.4 + .00053·Kx + .97543·Ky. 실제 1m = raw 1.56
- `foot.json`(작은 건물 윤곽·찻길 영역)은 `foot.py`로 지도 캡처에서 뽑은 것. `natural.json`은 이 블록을 넣기 전 땅 높이(8 raw 격자)
- 도로는 모두 게임 도로(map_data.js의 `// [서울역앞]` 줄). 맵 에디터로 저장해 주석이 사라져도 좌표로 옛 줄을 찾는다
- 서울스퀘어·남대문경찰서는 주인 GLB(`place_서울스퀘어.glb`, 장소 767) 그대로 자리만 맞춤. 서울로7017은 `place_서울역.glb`에 들어 있는 것을 쓴다
- `busstop.py` → `models/asset_중앙차로정류장.glb`: 찻길 가운데 정류장. 도로 속성 `busway: true`(중앙버스전용차로)와 같이 쓴다(road_markings.js의 hasBusway)
