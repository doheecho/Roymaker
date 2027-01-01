# 서울숲 일대 (강변북로 ~ 동부간선도로 ~ 왕십리로)

서울숲 전체, 뚝섬유수지(CNG충전소·유아숲체험원·습지생태원), 생태숲, 서울숲 아이파크 1·2차, 갤러리아포레, 아크로서울포레스트·디타워·디뮤지엄·언더스탠드에비뉴, 트리마제, 성수중·고, 체육센터 두 곳, 성수 현대아파트, 서울숲길 주택가와 가게, 둘레 도로와 지하차도·무지개터널.

- **좌표**: 배치 숫자는 작업용 좌표 k(1m = 1.55)이고, 내보낼 때 `coord.py`가 브이월드 기준 raw(1m = 1.56)로 바꾼다. `tools/basemap.py`의 `kakao()`와 0.1 raw 안에서 같다. 게임에 이미 있는 마디를 쓸 때는 `g(x, z)`.
- `layout.py` 도로 전부(높이 포함) → `ground.py` 땅 높이·부지 나누기 → `zone.py` 바닥 그물과 구역 → `land.py` 바닥
- `houses.py` 주택가·가게(간판 자리는 `SH` 목록), `towers.py` 아파트·큰 건물, `park.py` 공원 시설·나무, `struct_.py` 지하차도·터널, `bld.py`·`kit.py` 모양 도구
- `natural.json`은 만들기 전 지형, `old_roads.json`은 지운 옛 도로. 다시 뽑지 않는다
- `houses_raw.json`·`polys.json` 집·연못·산책로 윤곽, `roofs.json` 지붕색

```
NODE_DIR=…(node_modules가 든 폴더) ./all.sh /출력/폴더 20270333a     # 전부 다시. python: shapely opencv fonttools brotli mapbox_earcut scipy
NODE_MODULES=… python3 make_editor.py /출력/폴더                      # seoulsup_sign_editor.html
```

`서울숲길간판`에 로고를 넣은 뒤에는 `pack_all.sh`가 그 파일을 덮어쓰지 않게 조심한다.
원본(무늬 1024px) GLB는 출력 폴더에 남고, 게임에는 반복 무늬만 512px로 줄인 것이 들어간다.

어림한 곳: 집마다 층수·외벽·뒷면, 지도에서 윤곽을 못 딴 43채, 위치를 확인 못 한 가게 6곳(장미맨숀·프레임몬타나·나바호·포르트레·화포엠·해브어웨일), 지하차도 깊이, 위성에서 가려진 뚝도아리수정수센터(담장과 단순한 건물만).
