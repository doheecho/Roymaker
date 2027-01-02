# 응봉·금호·행당 네 단지 (신동아(응봉)·금호현대·대림2차·신동아(행당), 동 24개)

- 위치 기준은 **브이월드(실제 좌표)**: `px.py`가 스카이뷰 그림 px → 게임 raw로 바꾼다. 벽산·래미안의 틀어진 옛 길에 맞추는 보정은 넣지 않았다
- `dongs.py` 동 24개 윤곽(A 응봉신동아, H 금호현대, D 대림2차, B 행당신동아), `layout.py` 길(독서당로·59길·63길)과 부지, `ground.py` 단 높이(로드뷰와 둘레 길 높이로 추정)
- `tower.py` 동 모델, `land.py` 땅·옹벽·울타리·상가·교회·파출소, `btex.py` 무늬·간판, `apply_map.py` map_data.js·hanjin_ground.js에 넣기
- `natural.json` 작업 전 땅 높이, `keep_roads.json` 둘레 길, `old_roads.json` 걷어 낸 독서당로 옛 토막, `stops.json` 옮긴 정류장
- 2027-01-02: 벽산~금호사거리가 실제 자리로 옮겨진 main 위에서 `natural.json`·`keep_roads.json`·`old_roads.json`을 다시 뽑아 합쳤다(버전 20270327a, 모델 d). 독서당로는 57길 네거리(686.8, 938.7)에서 이어진다
- `moved.json`이 있으면 벽산·래미안 길이 실제 자리로 옮겨진 뒤의 판으로 계산한다(없으면 스카이뷰에서 딴 57길로 경계를 잡는다)

```
export NODE_DIR=node_modules가 있는 폴더
python3 tools/make_eungbong4/build.py /tmp/e4            # 뒤에 dong land shops 중 일부만 적어도 된다
tools/make_eungbong4/pack_all.sh /tmp/e4 signs           # 간판에 로고를 넣은 뒤에는 signs를 뺀다
python3 tools/make_eungbong4/apply_map.py 20270323d c    # 캐시 번호, 모델 ver
NODE_MODULES=$NODE_DIR/node_modules python3 tools/make_eungbong4/make_editor.py /tmp/e4   # eungbong4_sign_editor.html
```
장소 4480~4512, 도로 꼬리표 `// [응봉네단지]`.
- 2027-01-02: 독서당로 전 구간을 브이월드 찻길 가운데로 다시 놓고(최대 4.5m), 대림2차 앞(R_DN)은 높이도 고르게 했다. 57길 네거리 마디는 금호삼성래미안 것이라 그대로(거기서 2~4m 차이)
