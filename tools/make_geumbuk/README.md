# 금북초 블록 — 학교·골목·가게 간판 (2027-01-02)

모델 3개: `place_금북초블록.glb`(638, 학교·두산위브), `place_금북초골목.glb`(6381, 행당로1·3·5길 집과 가게), `place_금북초간판.glb`(6382, 간판·차양 글씨·문 표식).
자리는 카카오맵 일반지도 윤곽을 `tools/basemap.py`의 `kakao()`로 바꾼 값이다(브이월드와 같은 식). 기준 지도와 차이는 대체로 1~2m.

- `layout.py` 길(R1 1길, R3 3길, R5 5길, R5M 이음길, NB 북문길), 새로 짓는 구역 `E`, 옛 모델 이동장 `fwd`, **`RIG`: 운동장·트랙·농구장·교사동은 휘지 않게 통째로 옮기는 자리**
- `ground.py` 높이(raw). **`FLAT`: 운동장·교사동·농구장·주차장은 모두 21.0 평지**(저장소 주인 요청). `FRONT_H`: 행당로 보도와 만나는 앞줄 높이(게임에서 잰 값)
- `alley.py` 골목 집 목록 `LIST`(윤곽, 층수, 벽, 지붕, 문 쪽), 바닥, 계단, 전봇대. `shops.py` 가게 앞면. `art.py` 간판 그림(사진·받은 그림 폴더가 있어야 돈다). `tex.py` 외벽 무늬

- **행당로1길 파란 벽화는 저장소 주인이 넣은 원래 벽면(`스윗메르헨_SouthAnnex_LittlePrinceBlueMural`)을 그대로 옮겨 쓴다. 다시 그리거나 빼지 말 것**(`warp_json.py` 마지막 줄)

## 다시 만들기 (순서)
1. `python3 art.py 사진폴더 그림폴더 미리보기.png`
2. `python3 warp_json.py warp.json` → `node warp.mjs 옛블록.glb camp.glb warp.json 두산로고.webp` (옛 블록은 커밋 1a9545c의 `models/place_금북초블록.glb`. 지금 것을 다시 넣으면 두 번 옮겨진다)
3. `python3 build.py 출력폴더 그림폴더` → `alley.glb`, `signs.glb`, `place.json`(장소 y)
4. `python3 emit.py` → `geumbuk_ground_data.js`, 세 GLB를 `../make_byeoksan/pack.mjs`로 압축해 `models/`에. `map_data.js`의 `ver`를 올리고 6381·6382의 `y`를 `place.json` 값으로
5. 도로·아이들 자리는 `apply.py`가 넣었다(처음 한 번만). 길을 바꾸면 `map_data.js`의 그 줄을 `layout.py`와 같게 고친다

점검: 트랙·잔디 높이는 층마다 한 값이어야 하고(21.04, 21.11), 걷는 바닥은 21.0이어야 한다.
