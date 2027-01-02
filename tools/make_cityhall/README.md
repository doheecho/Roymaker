# 서울시청·서울광장 둘레
> ⚠ 2027-01-02에 도심을 브이월드 자리로 옮겼다. 여기 좌표는 **옛 자리** — 지도 자료를 다시 적용하기 전에 `tools/warp_downtown/README.md`를 읽는다.

카카오 스카이뷰 캡처를 맵 에디터의 네이버 위성에 겹쳐 맞춘 뒤 도로·보도·광장 자리를 읽었다(변환식은 `layout.py` 맨 위).

    NODE_DIR=노드폴더 ./run.sh 버전      # layout.py → build.mjs(GLB) → apply_map.py(map_data.js). 다시 돌려도 된다

- `layout.py` 도로·땅 높이·화단·시청역 출구 자리. `road(...)`를 고치고 run.sh를 돌리면 바닥판도 길에 맞춰 다시 잘린다
- `source_서울시청.glb` 고치기 전 사용자 GLB(지우지 않는다). `build.mjs`는 광장 묶음을 옮기고 바닥판만 새로 만든다. 신청사·도서관 디자인은 그대로
- `plaza_trees.json` 광장 나무의 원래 자리(`LIST=1 node build.mjs`로 뽑은 것)
- 표시: 도로 `[시청]`, 땅 `서울시청 터`·`서울시청 둘레 …`, 장소 606(시청)·561(시청역)
