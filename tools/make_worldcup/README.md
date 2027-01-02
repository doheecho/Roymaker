# 서울월드컵경기장·평화의공원 만들기

동쪽 불광천, 서쪽 증산로, 북쪽 풋살장, 남쪽 난지연못·평화의공원까지. 자리는 **브이월드 영상**에 맞췄다(1m = 1.56 raw). 코드의 px는 처음 쓴 그림의 눈금이고 `px.py`의 `F_`가 브이월드 자리로 옮긴다. 도로 중심선·물가·산책로는 브이월드 위에서 다시 땄다(2027-01-02).

| 파일 | 하는 일 |
|---|---|
| `px.py` | 그림 px → raw, 만들기 전 땅(`natural.npz`, **다시 뽑지 말 것**) |
| `roads.py` | 도로 중심선·높이(증산로, 월드컵터널, 월드컵지하차도, 강변북로, 내부순환로와 나들목, 가양대교·성산대교 북단, 월드컵로, 농수산시장로, 성산로 …) |
| `layout.py` | 부지·연못·물길 모양, 땅 높이 격자 `T` |
| `ground.py` | 바닥 구역(재질)과 시설 자리 |
| `mk.py`, `kit2.py` | 모양 만들기 도구, 나무(규칙대로), 차, 등, 난간 |
| `stadium.py` `land.py` `north.py` `park.py` `trees.py` `signs.py` | 모델 → `build/*.glb` |
| `apply_map.py 버전 [roads]` | `map_data.js`·`worldcup_ground_data.js`·`hanjin_ground.js`·버전 글자에 넣기(`[월드컵경기장]` 줄을 새로 쓴다). 다시 돌려도 된다 |

순서: `bash build.sh` → `NODE_DIR=… bash pack_all.sh` → `apply_site.py`의 `GV` 올리기 → `python3 apply_map.py 새버전`.
main과 부딪히면 main의 `map_data.js`·`hanjin_ground.js`·`index.html`·`neighborhood3d.js`를 받고 `apply_map.py`만 다시 돌린다.

- 모델 원점 = 경기장 한가운데(raw −17488.9, −2386.5), y = raw 높이 / 1.56
- 물: `PONDS`의 난지연못(수면 −44)과 불광천·홍제천(토막마다 수면이 조금씩 낮아진다)
- 번호: PLACES 6300~6333, PARKS 6360~6397
