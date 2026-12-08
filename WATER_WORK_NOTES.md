# 강(물)·다리 작업 인수인계 메모 — 2026-12-07

휴대폰(Claude Code 안드로이드 앱)에서 바로 이어받으라고 남기는 메모다.
작업 위치: 워크트리 `.claude/worktrees/map-editor-game-ui`, 브랜치 `worktree-map-editor-game-ui`.

---

## 1. 지금 상태 한 줄 요약

맵에디터 강 도구(폴리곤 구역 + 꼭짓점별 고수부지 폭)와 다리 수정은 **끝났고**,
**수면 메시가 화면에 안 그려지는 버그 하나가 남았다.** 원인 후보까지 좁혀 놨다(아래 4번).

---

## 2. 끝난 것

### 강을 "폴리곤 구역"으로 전환 (사용자 요청)
한강은 구간마다 강폭이 전부 달라 "중심선 + 균일 width"로는 관리가 불가능해서,
고도 구역(TERRAIN_SHAPES)처럼 **물가 모양 그대로 다각형을 찍는 방식**으로 바꿨다.

- 데이터 형태: `{ name, pts: [[x, z, bank?], ...], depth, bankWidth, waterDrop }`
  - `pts` = 수면 영역 그 자체인 닫힌 다각형
  - **`pt[2]` = 그 꼭짓점 자리의 고수부지(둔치) 폭** — 구간마다 둔치가 넓어졌다 좁아졌다 하는 걸 표현.
    생략하면 `bankWidth`(기본값)를 쓴다. TERRAIN_SHAPES가 pt[2]에 높이를 담는 것과 같은 방식.
  - `width` 필드는 없앴다.

- `neighborhood3d.js`
  - `synthesizeWaterShapes()` 폴리곤 기반 재작성. **물은 수평** — 폴리곤 꼭짓점들의
    `rawTerrainY` 중 **최솟값**을 refH로 잡고 `waterY = refH - depth - waterDrop`,
    `bedY = waterY - WATER_BED_DROP_RAW(1.6)`.
  - `offsetPolygonOutward(poly, dists)` 추가 — 꼭짓점마다 다른 거리로 바깥으로 미는
    각이등분선 오프셋. 이걸로 고수부지 링을 만든다.
  - `buildWaterGeometry(poly, waterY)` — `ShapeUtils.triangulateShape` 후 변 중점 4분할
    재귀 세분(최대 변 6 raw m, 삼각형 상한 40000). 경계가 정확히 보존된다.
  - `buildBridgePiers()` — 중심선 거리 판정 → **point-in-polygon** 판정으로 교체.
  - 죽은 함수 `waterTangentsRaw` / `closestPointOnPolylineRaw` 삭제.

### 다리 수정 (사용자 보고: 차선 안 보임 + 차가 제대로 안 다님)
- `bridgeDeckYFn(seg, rawLen)` / `bakeRibbonDeckY(geo, subRawPts, deckY, sRawStart)` 추가.
- 도로 표면뿐 아니라 **노란 겹실선·흰 점선까지 전부 상판 높이**를 따르게 했다.
  (전에는 차선이 지형을 따라가서 강바닥으로 가라앉아 안 보였다.)
- 점선 transform에 `flat: true`를 주고, 인스턴싱할 때 지형 기울기 보정을 건너뛰게 했다.
- `vehicleSurfaceY(x, z)` 추가 — 차량이 다리 위에선 상판, 아니면 지형을 쓴다.
  (전에는 `getTerrainY`만 써서 다리 위 차가 강바닥으로 가라앉았다.)

### 맵에디터 (`map_editor.html`)
- 💧 강 도구를 **닫힌 폴리곤**으로 전환(공원 구역·아파트 단지와 같은 조작).
  첫 점(큰 원) 재클릭 또는 Enter로 완료, 최소 3점.
- CSS: `.water-band*` → `.water-poly`(파란 반투명 면) + `.water-bank`(바깥 연초록 점선 = 둔치 끝).
- 패널: "강 폭" 제거. 이름 · 깊이 · 기본 고수부지 폭 · 수면 낮춤 +
  **꼭짓점 표(번호 · x · z · 둔치폭 개별 입력 · 삭제)** 추가.
- `parseWaters` / `serializeWater`가 `pt[2]`(둔치 폭)를 읽고 쓴다.
- 도로 패널의 **🌉 다리** 체크박스는 그대로. 2D 지도에 노란 점선으로 표시된다.

### 데이터 변환
사용자가 옛 형식(중심선 + width 950)으로 그려 둔 강 2개를 `_migrate_waters.js`로
폴리곤으로 변환 완료 (강1 = 6점, 강2 = 22점). **map_data.js에 이미 반영돼 있다.**

---

## 3. 안 끝난 것 — 수면이 화면에 안 그려진다

### 확인된 사실 (측정값)
- 수면 메시는 scene에 **존재**한다: 2개, 삼각형 36,864개, `visible: true`,
  바운딩박스 정상(강0: x −355~−108, z 593~829, y −10.2).
- 높이 관계는 **정확**하다: 수면 world y −10.2, 논리 `getTerrainY` −10.44
  (= 강바닥이 수면보다 1.6 raw m 아래, 설계대로).
- 강 위치에는 **지형 메시가 아예 없다**(레이캐스트 miss). 즉 수면을 가릴 땅이 없다.
- 그런데도 화면엔 회녹색 면만 보인다.
- 수면만 **불투명 형광 마젠타**로 런타임에서 바꿔도 화면은 그대로 → 안 보이는 게 맞다.
- **결정적 단서: `material.userData.waveHook === null`**
  → `onBeforeCompile`이 한 번도 실행되지 않았다 → **이 재질로 그린 적이 한 번도 없다.**

### 그래서 원인은 "색"이 아니라 "드로우가 안 됨"
유력한 후보:
1. **프러스텀 컬링** — `geometry.boundingSphere`가 이상(NaN이거나 엉뚱한 값)하면 영원히 컬링된다.
   → `geo.computeBoundingSphere()`를 명시 호출하고 `boundingSphere.radius`가 유한한지 찍어볼 것.
   → 임시로 `mesh.frustumCulled = false`로 두고 보이는지 확인하면 1분에 판별된다. **이걸 먼저 하라.**
2. `renderOrder = -1` + `transparent: true` 조합 — 지워 보고 확인.
3. 카메라 `far = 300`인데 메시가 거대해서(강2는 1800×540 world) 뭔가 걸리는 경우.

### ✅ 1차 원인 확정 + 고침: 프러스텀 컬링
`mesh.frustumCulled = false`를 넣었더니 `waveHook`이 `{vs:true, fs:true}`로 바뀌었다.
= 그 전까지는 **이 재질로 단 한 번도 그린 적이 없었다**(컬링이 통째로 걸러냄).
강이 수 km에 걸친 한 덩어리라 바운딩 구가 비정상적으로 커서 생긴 문제.
`renderOrder = -1`도 같이 제거했다. **이 수정은 커밋돼 있다.**

### ❗ 아직 남은 것: 그래도 화면은 회녹색이다
컬링을 끈 뒤 수면이 실제로 그려지는데도 스크린샷은 여전히 어두운 회녹색이다.
정점 색은 확실히 밝다(linear 0.159/0.651/0.723 = 밝은 청록), 법선도 (0,1,0)으로 똑바로 위,
emissive도 파랑인데 화면은 칙칙하다.

남은 가설 (다음 사람이 이 순서로 보면 된다):
1. **다른 지형/바닥 메시가 수면을 덮고 있다.** 레이캐스트 진단 때 "정점 수가 가장 많은 메시"
   하나만 대상으로 삼았는데 그게 실제로 보이는 바닥이 아니었을 수 있다.
   → scene의 **모든** 메시를 대상으로 수면 위에서 아래로 레이캐스트해서
     **수면보다 위에 맞는 게 있는지** 목록으로 뽑아 볼 것. (Sprite가 끼면 raycast가
     `matrixWorld` null로 터지니 `o.isMesh`인 것만 추려서 `intersectObjects(meshes, false)`로.)
2. 톤매핑/노출. `renderer.toneMapping === 0`(NoToneMapping)이라 이건 아닐 가능성이 크다.
3. 조명이 약한 시간대 — 테스트 때 `setHour(12)`로 낮을 줄 세웠는데도 어두웠으니 이것도 아닐 듯.

가장 유력한 건 1번이다. **"무엇이 수면을 덮고 있는가"를 먼저 찾아라.**

### 이미 넣어 둔 디버그 장치
- `makeWaterMaterial()` 안에 `mat.userData.waveHook = { vs, fs }` — 셰이더 주입 지점이
  three 버전 변경으로 사라졌는지 확인용. **null이면 아예 렌더링이 안 된 것.**
- 수면 법선은 `computeVertexNormals()` 대신 전부 (0,1,0)으로 직접 박았다.
  (삼각분할은 (x,y) 평면에서 하는데 그 y를 z에 꽂아 쓰므로 감기가 뒤집혀 법선이 아래를
  향하던 문제가 있었다. 이건 고쳤지만 "안 그려지는" 문제와는 별개다.)

---

## 4. 사용자에게 할 말 (아직 못 전함)

사용자가 넣은 `depth` 값이 과하다:
- 강1: depth 6, waterDrop 5 → 괜찮음
- **강2: depth 50, waterDrop 10 → 도시보다 약 100 m 아래 협곡이 된다.** 한강이라기보다 캐니언.
- 보기 좋으려면 **depth 6~10, waterDrop 1~2** 정도를 권함.
- 데이터는 사용자 것이니 임의로 바꾸지 않았다. 제안만.

또 하나: 두 강 모두 캐릭터 시작 지점에서 **world 350~1500 단위 떨어져 있다**
(raw 기준 z 2357~5948). 걸어서 가기엔 아주 멀다. 비행 모드로 가야 보인다.
"아무 변화가 없다"고 느낀 이유 중 하나가 이것일 수 있다.

---

## 5. 남은 요청 → ✅ 2026-12-06 처리함

1. ✅ **버스 정류장 안내음 속도 통일** — X2~X4에서도 X1과 같은 속도(rate 1.02 고정)로 재생, 새 정류장 안내가
   시작되면 이전 안내는 끊는다. 배속을 바꿔도 안내를 끊지 않는다.
2. ✅ **고속화도로·일방통행·고가·램프** (1단계)
   - 도로 데이터: `kind: "expressway"`(차로 3.6m, 양옆 방호벽, 왕복이면 중앙분리대, 횡단보도·정지선 없음, 차가 1.35배 빠름),
     `oneway: 1 | -1`(일반 도로·고속화도로 모두 — 차 그래프·버스 경로·유턴 금지), `elevA`·`elevB`(양 끝 고가 높이 m — 상판·거더·교각,
     차는 상판 높이로, 사람은 그 밑 땅을 걷는다).
   - 맵에디터 도로 패널: 도로 종류 "🛣 고속화도로", 방향(양방향/A→B/B→A), 고가 높이 A·B. 지도에 일방통행 화살표·고가 하늘색 점선.
   - 자동 연결(connectRoads)은 고속화도로·고가와 가로지르는 길을 평면 교차로로 자르지 않는다(끝이 닿는 T자만).
   - 램프는 폭 5~7m 일방통행 1차로, 땅 쪽 끝 고가 0 / 고가 쪽 끝 고가 높이로 그린다.
   - 남은 것(다음 단계 후보): 합류 차선 테이퍼, 고가 위 표지판, 고가 밑 그늘·기둥 충돌(사람이 기둥을 통과함).
3. ✅ **학원 하원버스** — 학원 끝나고 "하원버스 타고 집으로"면 학원 앞 찻길에 하원버스가 서고 자동 탑승 →
   최단 경로로 우리집 앞까지 3D로 달려 내린 뒤 집으로. 모델 `models/bus_academy.glb`(아직 없으면 `bus_성동01.glb`로 대신).
   8분 안에 못 오면 그냥 집으로 보낸다.

---

## 6. 테스트 환경 주의 (중요 — 시간 낭비 방지)

- 로컬 서버: `python -m http.server 8787` (워크트리 루트에서)
- 검증은 playwright headless. **이 환경은 소프트웨어 렌더링이라 게임 1회 기동에 3~4분 걸린다.**
  `run_in_background: true` + 대기 루프를 쓸 것. 스크린샷 한 장 보려고 가볍게 돌리지 말 것.
- 게임 디버그 훅: `window.__nbDebug`
  (`getCharacter` `getTerrainY` `groundHeightAt` `scene` `camera` `renderer` `setFlyMode`
  `setHour` `getCars` `getBusFlowState` `getWorldHour` `getBusSpeedMultiplier` `simulateCars`)
- 맵에디터는 반드시 로컬 서버로 열 것(file://은 fetch가 깨진다).

## 7. 커밋 규칙

`.claude/CLAUDE.md`: 커밋·푸시 뒤에는 **항상 main에도 바로 합쳐서 푸시**한다.
작업 브랜치 푸시 → `git fetch origin main` → merge → `node --check` → `git push origin <branch>:main`.
사용자가 맵에디터로 main에 자주 커밋하니 **머지 전 반드시 fetch**할 것.
