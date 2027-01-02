# 삼성본관 일대 (세종대로 – 서소문로 – 세종대로7길 – 칠패로)
> ⚠ 2027-01-02에 도심을 브이월드 자리로 옮겼다. 여기 좌표는 **옛 자리** — 지도 자료를 다시 적용하기 전에 `tools/warp_downtown/README.md`를 읽는다.

자료: 사용자가 준 카카오 로드뷰 7장(2026.09, 상공회의소·신한은행·부영·HSBC·에스원·퍼시픽타워)과 스카이뷰·범위 그림, 카카오맵 일반지도 건물 윤곽, 검색으로 본 공개 사진(삼성본관·태평로빌딩·부영태평·서소문2청사·ENA센터·유원빌딩·퍼시픽타워).

- `px.py` 지도 px → raw, `layout.py` 길·건물 바닥, `natural.json` 땅 높이, `ground.py` 바닥 구역·높이, `tex.py` 바닥 무늬, `signs.py` 간판 그림(글꼴은 `../make_xi/webfonts`, HSBC는 `webfonts/` Tinos)
- **입체 입면**: `rtex.py` 유리·돌판·실내 무늬, `relief.py` 창·창틀·띠창·유리벽·돌기둥·로비·가게·옥상 도구, `bld.py`(상공회의소·신한은행·부영), `bld3.py`(삼성본관·태평로빌딩·부영태평), `bld2.py`(나머지 건물과 골목 집), `street.py`(돌담·연못·나무·길가 시설)
- `build.py` 묶음 아홉 개(PARTS)를 GLB 하나씩으로. 묶음마다 블록 귀퉁이에 아주 작은 삼각형을 넣어 게임이 모두 같은 거리에서 함께 보이게 한다
- 모양을 줄이지 않는다(저장소 주인 요청). 무늬도 `tools/ktx2_textures.mjs`의 HIGH_QUALITY로 화질을 지킨다

```
python3 build.py 출력폴더 [묶음…]
NODE_DIR=노드폴더 ./pack_all.sh 출력폴더 signs     # 간판에 로고를 넣은 뒤에는 signs를 빼고 돌린다
python3 apply_places.py 모델판 [버전]               # 모델만 바꿨을 때(장소 3900·3901·3912~3919 줄만)
NODE_MODULES=노드폴더/node_modules python3 make_editor.py 출력폴더   # bongwan_sign_editor.html
```
`apply_map.py`(길·정류장·채움 구역까지)는 첫 판에 쓴 것이다. 그 뒤 서울시청·서울역앞 작업이 길을 고쳤으므로 다시 돌리지 않는다.

## 길을 고칠 때 (스카이뷰 배치)
- `layout.py`의 길·건물 점은 카카오 스카이뷰에 1px 안쪽으로 맞춘 것이다. 건물은 길의 보도 바깥선에서 잘리므로 모든 건물 앞에 보도가 남는다.
- 길을 바꾸면 `apply_roads.py`(도로·바닥 구역 줄만, 서울시청·서울역앞 길은 그대로) → 게임 땅 높이를 `natural.json`으로 다시 뽑기 → `build.py` → `pack_all.sh` → `apply_places.py` 순서. 첫 판용 `apply_map.py`는 쓰지 않는다.
- 서울시청 쪽 `make_cityhall/apply_map.py`는 이 블록의 예전 서소문로 첫 줄만 고치므로 다시 돌려도 지금 길에 영향이 없다.

## 간판 규칙 (저장소 주인 요청)
- **실제로 없는 간판·푯말은 만들지 않는다.** 블록 안 푯말은 삼성본관빌딩 앞 하나뿐이다(글자 대신 SAMSUNG 로고, 밝은 돌).
- 회사 로고는 주인이 준 그림 `img/*.webp`를 그대로 쓴다(`signs.py`의 `IMG`). 코드로 로고를 그리지 않는다. HSBC 로고는 그림을 받지 못해 빈 자리다.
- 골목 가게 이름은 지도에 있는 식당·가게만. 간판 무늬 한 장은 2048.
- 부영태평빌딩 미디어보드는 재질 이름이 `mediaboard`이고, 게임(`neighborhood3d.js`의 `nb_mediaboard`)이 `img/mediaboard/1~6.webp`를 무작위로 골라 20초마다 바꾼다. 그림은 `media.py`로 만든다.
- 가게·로비 안 그림 `img/in_*.webp`는 `interior.cjs`로 작은 방을 찍어 만든 것이다.
- 간판 앞을 가리는 나무: `street.py`의 `VIEW`(블록 나무), `city_fill.js`의 `SIGN_VIEW`(가로수).
