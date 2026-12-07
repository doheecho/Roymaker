# 서울 간선 도로축 자동 추적 (map_wide.webp → ROAD_SEGMENTS)

지도 그림의 주황(고속화도로)·노랑(간선도로) 색을 골라 뼈대(skeleton)를 만들고, 경유점(routes.py)을 따라
최단 경로로 내부순환로·북부간선·강변북로·올림픽대로·동부간선(상·하행 일방통행) 등을 추적한 뒤
약 250m 구간으로 잘라 map_data.js에 넣을 줄(segments.txt)을 만든다.

순서(작업 폴더에 orange.npy·yellow.npy·sk_main.npy 등 마스크와 하천 kind.npy가 있어야 함):
  python3 run_named.py     # → named_paths.json
  python3 leftovers.py     # → generic_paths.json
  python3 gen_segments.py  # → segments.txt (map_data.js ROAD_SEGMENTS 끝에 붙인다)
