# 연세대 신촌캠퍼스 (세브란스 포함)

정문~백양로~언더우드관~대우관, 공학관·과학관, 도서관, 노천극장, 청송대, 국제학사·법현학사까지 교정 전체와 세브란스 덩어리.

- **좌표**: 배치 숫자(px)는 카카오 좌표 0.375 m 눈금(`frame.py`). 게임 자리는 `tools/basemap.py`의 `kakao()`로 구한다(브이월드 기준). 모델 1 m = raw 1.56, 높이는 raw로 재고 모델에는 /1.56
- `blds.py` 건물 윤곽·층수·겉모습(**건물을 고치려면 여기**), `ground.py` 부지·길·포장·녹지·땅 높이, `mk.py` 무늬·벽·지붕·나무 부품, `build.py` 건물과 시설, `apply_map.py` 게임 반영
- `ground_polys.json` 길·포장·운동장 윤곽, `trees.json` 스카이뷰에서 뽑은 나무 자리, `natural.json` 만들기 전 게임 땅 높이, `roads_px.json` 성산로(다시 뽑지 않는다). 지도·스카이뷰 그림은 저장소에 넣지 않았다
- 부품은 `../make_thehill`의 `mesh.py`·`bld.py`, 간판 편집기 틀은 `../make_theater/editor.html`을 함께 쓴다

```
python3 build.py 출력폴더 [묶음…]                     # numpy shapely scipy pillow mapbox_earcut. 묶음: land trees quad west lib east dorm hosp signs
NODE_DIR=… ./pack_all.sh 출력폴더 [signs]              # signs를 붙이면 간판 GLB와 yonsei_sign_editor.html도 새로 만든다(넣어 둔 로고가 지워진다)
python3 apply_map.py 버전 [모델판]                     # 다시 돌려도 된다. 모델을 바꿨으면 모델판(a1…)을 올린다
```
main과 `map_data.js`가 충돌하면 main 것을 받고 `apply_map.py`를 다시 돌린다.

- 번호: 6000~6008 모델, 6020~6046 이름표. 꼬리표 `// [연세대]`. 땅 자료 `yonsei_ground_data.js`
- 성산로(연희동~이대 앞) 14토막을 실제 폭(56, 중앙버스차로 8차로)으로 넓히고 정문 서쪽의 끊긴 곳을 이었다. 정류장은 넓어진 보도·버스차로에 맞춰 옮겼다

## 어림한 것
- 층수·층 높이, 로드뷰가 안 닿는 뒷면, 독수리 기둥과 언더우드 동상의 모양(단순한 모양), 정문 돌기둥, 정확한 단차(90 m 격자 표고를 고르게 한 것)
- 백양로 지하(백양누리)와 지하주차장 안은 없다. 세브란스는 덩어리와 창만 있다
- 학교·병원 로고 도안은 넣지 않았다(글자만)
- 연세로 굴다리는 게임에서 철길 건널목으로 나온다(원래 있던 길과 철길이 같은 높이라서)
