# 동대문 현대아울렛·평화시장 일대
청계천로 ~ 장충단로 ~ 을지로 ~ 동호로 안쪽 전부. `layout.py`(좌표식·도로·블록) → `ground.py`(건물 윤곽·바닥) → `build.py`(`market.py` 평화시장·통일상가·구민회관·동화상가, `blocks.py` 현대·두타 광장·의료원·상가, `west.py` 훈련원공원·방산·공사터) → `fit.py`(기존 GLB 맞추기) → `pack_all.sh` → `apply_map.py`

    python3 build.py 출력폴더 && NODE_DIR=노드폴더 python3 fit.py 출력폴더 && NODE_DIR=노드폴더 ./pack_all.sh 출력폴더 [signs] && python3 apply_map.py
    NODE_MODULES=… python3 make_editor.py 출력폴더      # 간판 편집기(dongdaemun_sign_editor.html)
- `NODE_DIR`은 node_modules가 있는 폴더
- `signs`는 간판 GLB까지 덮어쓴다. 편집기에서 이미지를 넣은 뒤에는 붙이지 않는다
- 좌표 E = 카카오 스카이뷰 캡처(2560px)를 폭 1920으로 줄인 화면. raw x = -3124.945 + .686742·Ex − .00989·Ey, z = -2748.891 + .008188·Ex + .676616·Ey. 실제 1m = raw 1.44, 높이도 같은 배율
- 현대시티아울렛·두타몰/밀리오레·굿모닝시티·헬로apm은 새로 만들지 않고 예전 GLB(`models/place_동현아·두타몰·굿모닝시티·동대문apm.glb`)의 본체를 스카이뷰 윤곽에 맞춰 늘이거나 줄였다. 원본 파일은 지우지 않는다
- 도로는 모두 게임 도로(map_data.js의 `// [동대문]` 줄). 맵 에디터로 저장해 주석이 사라져도 좌표로 옛 줄을 찾는다. 청계천로·배오개로·동호로는 `make_cheonggyecheon` 것 그대로
- 둘레 땅 높이는 바꾸지 않고 부지 안만 GLB 바닥 밑으로 내린다(`dongdaemun_ground_data.js`)
