# 범용 사무 건물 20종 GLB

"한국형 오피스 빌딩 3D 생성기 & GLB 추출기" HTML의 사무 빌딩(외관 6종 × 색 테마 5종)을 게임용으로 가볍게 다시 만든 것.
결과물은 `models/offices_kr.glb` 한 파일(재질 1개, 아틀라스 2048×1024 + 야간 발광 아틀라스 1024×512).

- 종류표는 저장소 루트의 `office_types.js`(게임과 같이 씀): 스타일·테마·층수(5~20)·정면 폭·깊이·1층(로비/근생/필로티)·옥상(옥탑/헬리포트/조경)
- 메시 이름 `office_<번호>`(종류표 순서), 원점 = 바닥 가운데, 정면 = +Z, 지하 기단 -6m
- 건물 이름 간판은 없다. 1층 근생 빌딩에는 CAFE·BANK 같은 업종 간판 띠만 붙는다
- 외벽은 층·2베이마다 타일로 잘라 붙이고, 타일마다 위/아래 층 그림과 좌우 뒤집기를 섞어 밤 창불이 줄지어 반복되지 않게 했다

게임(city_fill.js)은 맵 에디터 "🏢 사무 구역"(FILL_ZONES `style: "office"`, `tall: "low"|"mix"|"high"`) 안을
큰길가부터 이 20종으로 채우고, 칸(300m)마다 사무 건물 전부를 한 메시로 합쳐 그린다(그리기 호출 1번).
저장소의 GLB는 CI(glb-optimize)가 meshopt·양자화로 다시 압축한다 — 게임은 `bakeGlbGeometry`(bg_houses.js)로
노드 변환을 구워 넣어 쓰므로 압축 전·후 모두 같은 크기로 나온다.

```
cd <작업폴더> && npm i @gltf-transform/core       # Playwright(크로미움)는 따로 깔려 있어야 한다(아틀라스를 캔버스로 그림)
cp <저장소>/tools/make_offices/build_offices.mjs <작업폴더>/
node <작업폴더>/build_offices.mjs <작업폴더> <저장소>   # → <저장소>/models/offices_kr.glb
```
