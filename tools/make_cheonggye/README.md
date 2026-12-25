# 청계벽산아파트 단지
- `python3 apply_map.py` : map_data.js, town_lanes.js, cheonggye_ground_data.js 갱신
- `python3 build.py` : models/place_청계벽산아파트.glb, place_청계벽산상가.glb 만들기(그 뒤 optimize_glb.py)
- `python3 make_editor.py 상가원본.glb editor.bundle.js` : 간판 편집기 cheonggye_shop_editor.html 만들기(최적화 전 GLB를 넣는다)
- 필요: numpy scipy shapely mapbox_earcut pillow. 간판 글꼴(Black Han Sans, Do Hyeon, Jua, Nanum Myeongjo, Gowun Batang — 구글 폰트, OFL)은 fonts/에 넣는다. 없으면 Noto로 대신 쓴다
