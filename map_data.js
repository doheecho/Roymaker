// python optimize_glb.py models/Community_north.glb

// ── 동네 데이터: 건물(PLACES)·도로(ROAD_SEGMENTS)·가로수(TREES)·공원(PARKS)·길 중간 신호등(CROSSWALKS) ──
// 이 파일은 map_editor.html에서 통째로 고쳐 쓰라고 일부러 따로 뺀 파일이다. map_editor에서
// "내보내기"를 누르면 이 파일 전체를 대체할 수 있는 텍스트가 나오니, 그걸 복사해서 이 파일
// 내용을 전부 지우고 그대로 붙여넣으면 된다(GitHub 웹 편집기 기준: 이 파일을 열고 Ctrl+A로
// 전체 선택한 뒤 붙여넣기) — neighborhood3d.js는 건드릴 필요가 없다.

// ── 동네 생김새: 실제 금호파크힐스 단지 주변(카카오맵 위성사진 기준)을 간단한 박스 매싱으로 재현 ──
// 좌표는 지도 스크린샷에서 번호별 위치를 눈대중으로 읽어 축척(약 1.6m/px)을 적용해 환산한 값이라
// 정밀한 실측은 아니고, 건물 간 상대적인 배치만 실제 동네와 비슷하게 맞췄다.
// 0번(우리집)은 층수·유형 정보가 비어 있어서 주변 금호파크힐스 동과 같은 15층 아파트로 가정했다.
//
// 2026-11-21 갱신: img/base_naver_map.png(113동 기준 축척 0.728 raw/px — buildMapGround 주석 참고)
// 위에서 101~117동(+우리집)과 몇몇 핵심 시설(파리바게뜨·금호고등학교·금호119안전센터·복합문화센터·
// 롯데마트행당점)의 번호/이름표를 직접 찾아 x,z를 다시 재서 정확히 맞췄고, 101~116동은 각 동 건물
// 윤곽(방향성이 뚜렷한 영역)의 긴 변 각도를 재서 각 .glb 모델의 기본 가로/세로(모델 자체의
// 바운딩박스) 방향과 비교해 rotationDeg까지 새로 구했다 — 건물 간 미세한 측정 오차는 있을 수 있다.
// 신금호두산위브·행당한진타운·행당대림아파트·극동미라주·금호동벽산아파트는 이 지도 사진 범위 밖이거나
// 이름표를 찾지 못해 좌표를 그대로 뒀다(다른/더 넓은 지도 사진이 있으면 같은 방식으로 다시 맞출 수 있다).
//
// 2026-11-21 밤 갱신: 101~116동(+우리집)의 .glb를 전부 새로 만든 모델(place_금파힐NNN.glb)로
// 바꾸면서, 모델 자체의 가로·세로가 많이 달라져 rotationDeg의 기준(모델 기본 긴 변이 x축인지
// z축인지)이 104·112·116동에서 뒤집혀 그 세 동만 rotationDeg를 다시 구했다(나머지는 기준이
// 그대로라 값도 그대로 둠). 102·106·107·108동과 103·104·105동은 각각 하나의 모델로 합쳐져서
// (Community_south.glb → 107 자리, Community_north.glb → 104 자리) 그 자리에만 모델을 붙였다.
// 102·103·105·106·108동은 건물 모델은 없어졌지만(model 필드 없음) 라벨은 그대로 남겨 각자
// 원래 위치(지도에서 처음 잰 좌표)에 이름표만 떠 있게 했다.
//
// 2026-11-22 갱신: Community_south·north.glb의 자리(x,z)와 각도(rotationDeg)는 이렇게 구했다 —
// three.js로 모델을 불러와 그 안의 이름 붙은 노드(KumhoParkHills_NNN_UpperOnly/GroundUp)마다
// 바운딩박스 중심을 재서 "모델 안에서 그 동이 어디 있는지"(로컬 좌표)를 얻고, 이 동들이 각자
// 단독 모델이었을 때 실측해 뒀던 원래 좌표(위 102~108 라인의 역사적인 x,z — 지금 라벨만 남은
// 102·103·105·106·108동 값과 같다)를 "실제 좌표"로 놓고, 여러 동 쌍의 로컬↔실제 벡터 사이
// 각도 차이를 평균해 rotationDeg를, 각 동의 "실제 좌표 - 회전시킨 로컬 좌표" 평균을 내서
// 모델이 들어갈 x,z를 구했다(Community_south는 102·106·107·108 네 동, Community_north는
// 103·104·105 세 동 평균 — 둘 다 세 쌍 안팎의 추정치가 서로 ±10° 안쪽으로 맞아떨어져서
// 믿을 만했다). 높이(세로 치수)가 15층 건물의 실제 높이(약 45~58m)와 맞아떨어지는 걸로 봐서
// scaleRatio 보정은 필요 없었다(기본 1).
export const PLACES = [
  { id: 0, name: "우리집", floors: 20, type: "아파트", x: -0.2, z: 1.3, home: true },
  { id: 1, name: "", floors: 15, type: "아파트", x: -392.8, z: 75.6, model: "models/place_금파힐101.glb", rotationDeg: -7.3, scaleRatio: 1.3 },
  { id: 5, name: "금호파크힐스 105동·이마트24", floors: 15, type: "아파트", x: -121.1, z: -124.9, rotationDeg: 0 },
  { id: 17, name: "", floors: 6, type: "카페", x: 38.4, z: -162.2, diagonal: true, model: "models/place_남광빌딩.glb", rotationDeg: 0, scaleRatio: 1.2 },
  { id: 18, name: "대현교회", floors: 4, type: "기타", x: -240.1, z: -120.3, church: true, model: "models/place_대현교회.glb", rotationDeg: 20.8 },
  { id: 19, name: "금호고등학교", floors: 5, type: "학교", x: -62.9, z: 198.9, y: -15, model: "models/place_금호고등학교.glb", rotationDeg: -2, scaleRatio: 1.8 },
  { id: 20, name: "금호파크힐스 117동", floors: 15, type: "아파트", x: 57.8, z: 277.1, y: -2, model: "models/place_금파힐117.glb", rotationDeg: -12.6, scaleRatio: 1.3 },
  { id: 21, name: "금호119안전센터", floors: 2, type: "기타", x: 12.2, z: 80.6, model: "models/place_금호119안전센터1.glb", rotationDeg: -1.9, scaleRatio: 1.5 },
  { id: 22, name: "성동구립금호도서관", floors: 4, type: "도서관", x: 92.5, z: 78.6, y: 1, model: "models/place_library.glb", rotationDeg: 0, scaleRatio: 1.5 },
  { id: 24, name: "성동아이사랑복합문화센터", floors: 5, type: "기타", x: 147.1, z: 262.6, y: -1.5, model: "models/place_성동아이사랑복합문화센터.glb", rotationDeg: -9.2, scaleRatio: 1.3 },
  { id: 25, name: "태비KTS태권스쿨", floors: 4, type: "학원", x: 117.4, z: -98, y: -1, model: "models/place_성산교회.glb", rotationDeg: 0, scaleRatio: 1.5 },
  { id: 26, name: "NEW웰빙마트", floors: 4, type: "중형마트", x: 106.6, z: -153.5, diagonal: true, model: "models/place_홍일빌딩.glb", rotationDeg: -4.6, scaleRatio: 1.5 },
  { id: 27, name: "롯데마트행당점", floors: 3, type: "대형마트", x: 608.4, z: -375.3 }, // 건물은 id 636(한진타운 GLB) 안에 있다
  { id: 28, name: "", floors: 2, type: "카페", x: 50.4, z: -229.9, diagonal: true }, // 건물은 id 638(금북초 블록 GLB) 안에 있다
  { id: 29, name: "아담리즈수학·CU", floors: 3, type: "편의점", x: -80.9, z: -233.3 }, // 건물은 id 638(금북초 블록 GLB) 안에 있다
  { id: 30, name: "", floors: 4, type: "식당", x: -32.6, z: -228.3 }, // 건물은 id 638(금북초 블록 GLB) 안에 있다
  { id: 31, name: "신금호두산위브 101동", floors: 15, type: "아파트", x: -271.1, z: -201.1 }, // 건물은 id 638(금북초 블록 GLB) 안에 있다
  { id: 32, name: "신금호두산위브 102동", floors: 15, type: "아파트", x: -220.7, z: -224.7 }, // 건물은 id 638(금북초 블록 GLB) 안에 있다
  { id: 33, name: "신금호두산위브 103동", floors: 15, type: "아파트", x: -262.1, z: -272.7 }, // 건물은 id 638(금북초 블록 GLB) 안에 있다
  { id: 34, name: "신금호두산위브 104동", floors: 15, type: "아파트", x: -162.5, z: -250.1 }, // 건물은 id 638(금북초 블록 GLB) 안에 있다
  { id: 66, name: "금북초등학교", floors: 5, type: "학교", x: -119, z: -454 }, // 건물은 id 638(금북초 블록 GLB) 안에 있다
  { id: 67, name: "대현산배수지공원", floors: 1, type: "공원", x: -309.1, z: -475.9 },
  { id: 75, name: "", floors: 1, type: "아파트", x: 159.5, z: -27.2, model: "models/place_금호동벽산501.glb", rotationDeg: -1.4, scaleRatio: 1.5, stopId: "04582" },
  { id: 76, name: "", floors: 15, type: "아파트", x: 246.8, z: -0.5, model: "models/place_금호동벽산502.glb", rotationDeg: -1.4, scaleRatio: 1.5 },
  { id: 77, name: "", floors: 15, type: "아파트", x: 171.6, z: 66.2, model: "models/place_금호동벽산503.glb", scaleRatio: 1.5 },
  { id: 78, name: "", floors: 15, type: "아파트", x: 305.7, z: 92.9, model: "models/place_금호동벽산505.glb", rotationDeg: -1.3, scaleRatio: 1.8 },
  { id: 200, name: "신금호역", floors: 1, type: "지하철역", x: -505.7, z: 19, model: "models/place_신금호역5.glb", rotationDeg: -45, station: "신금호", line: "5호선" },
  { id: 201, name: "금파힐후문", floors: 1, type: "기타", x: -56, z: -168.7, model: "models/place_금파힐후문.glb", scaleRatio: 1.5 },
  { id: 202, name: "정문", floors: 1, type: "기타", x: -367.2, z: 133.4, model: "models/asset_금파힐정문.glb", rotationDeg: -53.9, scaleRatio: 1.5 },
  { id: 203, name: "", floors: 3, type: "기타", x: -444.5, z: 65, model: "models/place_조형선외과동물병원.glb", rotationDeg: -45.2, scaleRatio: 1.5 },
  { id: 204, name: "", floors: 3, type: "기타", x: -477.9, z: 31.7, model: "models/place_라쿵푸마라탕.glb", rotationDeg: 2.4, scaleRatio: 1.4 },
  { id: 205, name: "설내옥", floors: 3, type: "식당", x: -455, z: 150, model: "models/place_설내옥블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 207, name: "", floors: 4, type: "식당", x: -589, z: 38.6, model: "models/place_KFC블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 208, name: "", floors: 4, type: "편의점", x: -545.9, z: 49.1, model: "models/place_신금호역남동블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 209, name: "홈플러스익스프레스", floors: 5, type: "중형마트", x: -456.2, z: 12.9, model: "models/place_홈플러스익스프레스.glb", rotationDeg: 15.7, scaleRatio: 1.3 },
  { id: 210, name: "", floors: 5, type: "기타", x: -630, z: -72, model: "models/place_금호파출소블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 211, name: "신금호역", floors: 1, type: "지하철역", x: -585.8, z: 19, model: "models/place_신금호역5.glb", rotationDeg: 166.5, station: "신금호", line: "5호선" },
  { id: 212, name: "", floors: 15, type: "기타", x: -550.68, z: -113.52, model: "models/place_신금호역3번출구블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 217, name: "금호1가동 주민센터", floors: 5, type: "아파트", x: -353.6, z: -73.6, model: "models/place_금호1가동주민센터.glb", rotationDeg: 31.6, scaleRatio: 1.5 },
  { id: 68, name: "극동미라주", floors: 15, type: "아파트", x: -100, z: -632 }, // 이름표·추억 이벤트 자리(건물은 단지 GLB 639)
  { id: 218, name: "GS25", floors: 3, type: "편의점", x: -31.4, z: -584.2 }, // 건물은 극동미라주 단지 GLB(639) 안에 있다
  { id: 225, name: "금호초등학교", floors: 5, type: "학교", x: -561.6, z: 336.6, y: 0.5, model: "models/place_금호초등학교2.glb", rotationDeg: 2.5, scaleRatio: 1.7 },
  { id: 227, name: "성동중앙교회", floors: 5, type: "기타", x: 41.3, z: 213.1, y: 1, model: "models/place_성동중앙교회.glb", rotationDeg: -1.3, scaleRatio: 2 },
  { id: 231, name: "", floors: 1, type: "버스정류장", x: 48.9, z: -551.1, model: "models/asset_버스정류장.glb", rotationDeg: -61.9, stopId: "04560" },
  { id: 232, name: "", floors: 1, type: "버스정류장", x: 64.2, z: -280.3, model: "models/asset_버스정류장.glb", rotationDeg: 89.9, stopId: "04672" },
  { id: 234, name: "", floors: 1, type: "버스정류장", x: -44.4, z: -777.7, model: "models/asset_버스정류장.glb", rotationDeg: -94.4, stopId: "04276" },
  { id: 235, name: "", floors: 15, type: "버스정류장", x: 94.7, z: -251.6, model: "models/asset_버스정류장.glb", rotationDeg: -92, stopId: "04846" },
  { id: 236, name: "", floors: 1, type: "버스정류장", x: -94.5, z: -179, model: "models/asset_버스정류장.glb", rotationDeg: -179.2, stopId: "04515" },
  { id: 237, name: "성동구보건소 금호분소", floors: 5, type: "보건소", x: -393.1, z: 14.9, model: "models/place_성동구보건소금호분소.glb", rotationDeg: -1.9, scaleRatio: 1.5 },
  { id: 238, name: "", floors: 15, type: "아파트", x: -111.3, z: 329, model: "models/place_금호센트럴자이104.glb", rotationDeg: 12.1, scaleRatio: 1.3 },
  { id: 239, name: "", floors: 15, type: "아파트", x: -200.8, z: 305.1, model: "models/place_금호센트럴자이103.glb", rotationDeg: -107.9, scaleRatio: 1.3 },
  { id: 240, name: "", floors: 15, type: "아파트", x: -278, z: 280.2, model: "models/place_금호센트럴자이102.glb", rotationDeg: 4.8, scaleRatio: 1.3 },
  { id: 241, name: "", floors: 15, type: "아파트", x: -362.1, z: 259.2, model: "models/place_금호센트럴자이101.glb", scaleRatio: 1.3 },
  { id: 242, name: "구립성동청소년독서실", floors: 5, type: "도서관", x: 305.7, z: -213.7 }, // 건물은 id 636(한진타운 GLB) 안에 있다
  { id: 245, name: "", floors: 15, type: "아파트", x: -193.9, z: -9.8, model: "models/place_금호파크힐스 (2).glb", rotationDeg: -0.4, scaleRatio: 1.5, terrain: "baked" },
  { id: 246, name: "", floors: 1, type: "버스정류장", x: -264.7, z: -108, model: "models/asset_버스정류장.glb", rotationDeg: -103, stopId: "04509" },
  { id: 253, name: "논골새싹어린이공원", floors: 1, type: "공원", x: 124.8, z: -399.3 },
  { id: 254, name: "신금호공원", floors: 1, type: "공원", x: -198.7, z: 167.8 },
  { id: 256, name: "", floors: 1, type: "버스정류장", x: 94, z: 262.2, y: 1, model: "models/asset_버스정류장.glb", rotationDeg: 112.5, stopId: "04677" },
  { id: 257, name: "", floors: 1, type: "버스정류장", x: 87.9, z: 335.9, y: 1, model: "models/asset_버스정류장.glb", rotationDeg: -37.4, stopId: "04602" },
  { id: 258, name: "", floors: 1, type: "버스정류장", x: 154, z: 359.4, y: 1, model: "models/asset_버스정류장.glb", rotationDeg: -77.8, stopId: "04775" },
  { id: 259, name: "", floors: 1, type: "버스정류장", x: -72.1, z: 243.5, y: -1, model: "models/asset_버스정류장.glb", rotationDeg: -23.1, stopId: "04651" },
  { id: 260, name: "", floors: 1, type: "버스정류장", x: -120.4, z: 261.5, model: "models/asset_버스정류장.glb", rotationDeg: 158.5, stopId: "04814" },
  { id: 261, name: "", floors: 1, type: "버스정류장", x: -339, z: 165, model: "models/asset_버스정류장.glb", rotationDeg: -20.4, stopId: "04879" },
  { id: 262, name: "", floors: 1, type: "버스정류장", x: -500.4, z: -7.2, model: "models/asset_버스정류장.glb", rotationDeg: 177.1, stopId: "04504" },
  { id: 263, name: "", floors: 1, type: "버스정류장", x: -303, z: -106.2, model: "models/asset_버스정류장.glb", rotationDeg: 66.3, stopId: "04828" },
  { id: 264, name: "금호1가동주민센터", floors: 1, type: "버스정류장", x: -495.9, z: -42.1, model: "models/asset_버스정류장.glb", rotationDeg: -2.9, stopId: "04811" },
  { id: 266, name: "구립금일어린이집", floors: 5, type: "기타", x: 89.9, z: 127.7, model: "models/place_구립금일어린이집.glb", rotationDeg: -7.3, scaleRatio: 1.3 },
  { id: 267, name: "", floors: 3, type: "기타", x: 17.4, z: 101, y: 0.5, model: "models/place_삼화페인트.glb", rotationDeg: 9.4, scaleRatio: 1.8 },
  { id: 268, name: "", floors: 15, type: "상가", x: -548, z: 175, model: "models/place_무수막길서쪽블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 643, name: "", floors: 5, type: "상가", x: -618, z: 200, model: "models/place_금호산길동쪽블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 662, name: "", floors: 5, type: "상가", x: -672, z: 200, model: "models/place_금호산길서쪽블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 269, name: "114동", floors: 15, type: "아파트", x: -16.1, z: -702.9, model: "models/place_풍림아이원114.glb", rotationDeg: -34, scaleRatio: 1.2 },
  { id: 270, name: "신금호두산위브 105동", floors: 15, type: "아파트", x: -126, z: -317 }, // 건물은 id 638(금북초 블록 GLB) 안에 있다
  { id: 275, name: "", floors: 4, type: "식당", x: -634, z: -3.2, model: "models/place_메가커피블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 276, name: "금호새마을금고", floors: 10, type: "기타", x: -655.8, z: 107.9, model: "models/place_새마을금고블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 277, name: "", floors: 5, type: "중형마트", x: 163.4, z: -142, y: 0.5, model: "models/place_벽산하이마트.glb", scaleRatio: 1.5 },
  { id: 278, name: "", floors: 15, type: "기타", x: 181.5, z: -108.7, model: "models/place_성동공유센터.glb", rotationDeg: -10.9, scaleRatio: 1.5 },
  { id: 287, name: "", floors: 1, type: "버스정류장", x: 36.5, z: -513.6, model: "models/asset_버스정류장.glb", rotationDeg: 113.8, stopId: "04669" },
  { id: 288, name: "", floors: 1, type: "버스정류장", x: -75, z: -770.1, model: "models/asset_버스정류장.glb", rotationDeg: 87.5, stopId: "04658" },
  { id: 289, name: "", floors: 15, type: "버스정류장", x: 156.9, z: 528.5, model: "models/asset_버스정류장.glb", rotationDeg: 98.4, stopId: "04150" },
  { id: 290, name: "", floors: 1, type: "버스정류장", x: -599.3, z: 24.1, model: "models/asset_버스정류장.glb", rotationDeg: -115.8, stopId: "04674" },
  { id: 291, name: "", floors: 1, type: "버스정류장", x: -642.4, z: 304.5, model: "models/asset_버스정류장.glb", rotationDeg: -90.1, stopId: "04741" },
  { id: 292, name: "", floors: 1, type: "버스정류장", x: -642.7, z: 401.1, model: "models/asset_버스정류장.glb", rotationDeg: -90.1, stopId: "04667" },
  { id: 293, name: "", floors: 1, type: "버스정류장", x: -657.7, z: 419.3, model: "models/asset_버스정류장.glb", rotationDeg: 89.9, stopId: "04551" },
  { id: 294, name: "", floors: 1, type: "버스정류장", x: -588, z: -62, model: "models/asset_버스정류장.glb", rotationDeg: 87, stopId: "04536" },
  { id: 295, name: "", floors: 1, type: "버스정류장", x: -560.7, z: -293.2, model: "models/asset_버스정류장.glb", rotationDeg: -77.8, stopId: "04143" },
  { id: 296, name: "", floors: 1, type: "버스정류장", x: -595.5, z: -197.3, model: "models/asset_버스정류장.glb", rotationDeg: 87, stopId: "04146" },
  { id: 297, name: "", floors: 1, type: "버스정류장", x: -670.4, z: -379.1, model: "models/asset_버스정류장.glb", rotationDeg: -160.2, stopId: "04529" },
  { id: 298, name: "", floors: 1, type: "버스정류장", x: -962.2, z: 94.1, model: "models/asset_버스정류장.glb", rotationDeg: -101.2, stopId: "02518" },
  { id: 299, name: "", floors: 1, type: "버스정류장", x: -888.6, z: -264.6, model: "models/asset_버스정류장.glb", rotationDeg: -143.5, stopId: "04514" },
  { id: 300, name: "", floors: 1, type: "버스정류장", x: -908.5, z: -268.8, model: "models/asset_버스정류장.glb", rotationDeg: 41, stopId: "04691" },
  { id: 301, name: "", floors: 1, type: "버스정류장", x: -808.7, z: -368.7, model: "models/asset_버스정류장.glb", rotationDeg: -150.5, stopId: "04522" },
  { id: 302, name: "", floors: 1, type: "버스정류장", x: -803.9, z: -387.4, model: "models/asset_버스정류장.glb", rotationDeg: 18.3, stopId: "04684" },
  { id: 303, name: "극동아파트", floors: 1, type: "버스정류장", x: -29.2, z: -610.8, model: "models/asset_버스정류장.glb", rotationDeg: 129.5, stopId: "04275" },
  { id: 304, name: "", floors: 1, type: "버스정류장", x: 94.4, z: -354.7, model: "models/asset_버스정류장.glb", rotationDeg: -90.1, stopId: "04278" },
  { id: 310, name: "", floors: 1, type: "버스정류장", x: -67, z: -1072.4, model: "models/asset_버스정류장.glb", rotationDeg: 83.5, stopId: "04289" },
  { id: 311, name: "", floors: 1, type: "버스정류장", x: -68.4, z: -1056.5, model: "models/asset_버스정류장.glb", rotationDeg: 86.3, stopId: "04603" },
  { id: 312, name: "", floors: 1, type: "버스정류장", x: -79.6, z: -215.6, model: "models/asset_버스정류장.glb", rotationDeg: 0.8, stopId: "04827" },
  { id: 313, name: "", floors: 1, type: "버스정류장", x: -557.3, z: -168.9, model: "models/asset_버스정류장.glb", rotationDeg: -93, stopId: "04145" },
  { id: 314, name: "", floors: 1, type: "버스정류장", x: -508.4, z: 69.7, model: "models/asset_버스정류장.glb", rotationDeg: 134.9, stopId: "04812" },
  { id: 315, name: "", floors: 1, type: "버스정류장", x: -523.8, z: 54.3, model: "models/asset_버스정류장.glb", rotationDeg: 134.9, stopId: "04115" },
  { id: 316, name: "", floors: 15, type: "버스정류장", x: -313, z: 174.3, model: "models/asset_버스정류장.glb", rotationDeg: -18.9, stopId: "04147" },
  { id: 317, name: "", floors: 1, type: "버스정류장", x: -190.9, z: 239.1, model: "models/asset_버스정류장.glb", rotationDeg: 167.3, stopId: "04148" },
  { id: 318, name: "", floors: 1, type: "버스정류장", x: 139.2, z: 300.3, model: "models/asset_버스정류장.glb", rotationDeg: -73.9, stopId: "04539" },
  { id: 319, name: "", floors: 1, type: "버스정류장", x: 247.3, z: 435.2, model: "models/asset_버스정류장.glb", rotationDeg: 155.6, stopId: "04815" },
  { id: 320, name: "", floors: 1, type: "버스정류장", x: 301.2, z: 521.7, model: "models/asset_버스정류장.glb", rotationDeg: 89.2, stopId: "04816" },
  { id: 322, name: "", floors: 1, type: "버스정류장", x: 438.3, z: 477.9, model: "models/asset_버스정류장.glb", rotationDeg: -89.9, stopId: "04817" },
  { id: 323, name: "", floors: 1, type: "버스정류장", x: 423.4, z: 519, model: "models/asset_버스정류장.glb", rotationDeg: 90.1, stopId: "04774" },
  { id: 324, name: "", floors: 1, type: "버스정류장", x: 423.1, z: 395.1, model: "models/asset_버스정류장.glb", rotationDeg: 90.1, stopId: "04773" },
  { id: 325, name: "", floors: 1, type: "버스정류장", x: 436.1, z: 329.2, model: "models/asset_버스정류장.glb", rotationDeg: -72.7, stopId: "04818" },
  { id: 326, name: "", floors: 1, type: "버스정류장", x: 358.3, z: 255.3, model: "models/asset_버스정류장.glb", rotationDeg: 57.3, stopId: "04772" },
  { id: 327, name: "", floors: 1, type: "버스정류장", x: 296.7, z: 18.3, model: "models/asset_버스정류장.glb", rotationDeg: -87.2, stopId: "04819" },
  { id: 328, name: "", floors: 1, type: "버스정류장", x: 281.8, z: 20.7, model: "models/asset_버스정류장.glb", rotationDeg: 95.6, stopId: "04771" },
  { id: 329, name: "", floors: 1, type: "버스정류장", x: 167, z: -88.6, model: "models/asset_버스정류장.glb", rotationDeg: -26.4, stopId: "04820" },
  { id: 330, name: "", floors: 1, type: "버스정류장", x: 171.1, z: -69.8, model: "models/asset_버스정류장.glb", rotationDeg: 153.6, stopId: "04770" },
  { id: 331, name: "", floors: 1, type: "버스정류장", x: 347.2, z: -12.2, model: "models/asset_버스정류장.glb", rotationDeg: 155.7, stopId: "04680" },
  { id: 332, name: "", floors: 1, type: "버스정류장", x: 359.4, z: -23.2, model: "models/asset_버스정류장.glb", rotationDeg: -24.3, stopId: "04582" },
  { id: 333, name: "", floors: 1, type: "버스정류장", x: 632.2, z: 309.6, model: "models/asset_버스정류장.glb", rotationDeg: -171.9, stopId: "04686" },
  { id: 334, name: "", floors: 1, type: "버스정류장", x: 650.5, z: 286.9, model: "models/asset_버스정류장.glb", rotationDeg: 26.1, stopId: "04575" },
  { id: 335, name: "", floors: 1, type: "버스정류장", x: 759.2, z: 265.3, model: "models/asset_버스정류장.glb", rotationDeg: 127.9, stopId: "04696" },
  { id: 336, name: "새 건물", floors: 15, type: "아파트", x: 551.3, z: 224.4 },
  { id: 337, name: "", floors: 15, type: "버스정류장", x: 767, z: 252.9, model: "models/asset_버스정류장.glb", rotationDeg: -50.6, stopId: "04567" },
  { id: 338, name: "", floors: 1, type: "버스정류장", x: 821, z: 323.9, model: "models/asset_버스정류장.glb", rotationDeg: 163.2, stopId: "04699" },
  { id: 339, name: "", floors: 1, type: "버스정류장", x: 827.5, z: 310.1, model: "models/asset_버스정류장.glb", rotationDeg: -13.6, stopId: "04559" },
  { id: 340, name: "", floors: 1, type: "버스정류장", x: 926.6, z: 297.6, model: "models/asset_버스정류장.glb", rotationDeg: 152.2, stopId: "04702" },
  { id: 341, name: "", floors: 1, type: "버스정류장", x: 952.6, z: 300.1, model: "models/asset_버스정류장.glb", rotationDeg: -50.3, stopId: "04553" },
  { id: 342, name: "", floors: 1, type: "버스정류장", x: 1025.6, z: 359.6, model: "models/asset_버스정류장.glb", rotationDeg: -131.1, stopId: "04740" },
  { id: 343, name: "", floors: 1, type: "버스정류장", x: 1014.9, z: 349.1, model: "models/asset_버스정류장.glb", rotationDeg: 48.9, stopId: "04545" },
  { id: 344, name: "", floors: 15, type: "버스정류장", x: 1035.5, z: 19.7, model: "models/asset_버스정류장.glb", rotationDeg: -133.2, stopId: "04743" },
  { id: 345, name: "", floors: 15, type: "버스정류장", x: 1021.2, z: 5.7, model: "models/asset_버스정류장.glb", rotationDeg: 38.6, stopId: "04538" },
  { id: 346, name: "", floors: 15, type: "버스정류장", x: 1171.7, z: -37.4, model: "models/asset_버스정류장.glb", rotationDeg: -152.3, stopId: "04745" },
  { id: 347, name: "", floors: 15, type: "버스정류장", x: 1165.8, z: -52.2, model: "models/asset_버스정류장.glb", rotationDeg: 32.3, stopId: "04531" },
  { id: 348, name: "", floors: 1, type: "버스정류장", x: 1306.3, z: -154.5, model: "models/asset_버스정류장.glb", rotationDeg: -135.3, stopId: "04748" },
  { id: 349, name: "", floors: 1, type: "버스정류장", x: 1296.9, z: -166.3, model: "models/asset_버스정류장.glb", rotationDeg: 44.7, stopId: "04524" },
  { id: 350, name: "무학여고", floors: 1, type: "버스정류장", x: 1326.6, z: -505.6, model: "models/asset_버스정류장.glb", rotationDeg: 93.4, stopId: "04516" },
  { id: 351, name: "", floors: 1, type: "버스정류장", x: 1359.2, z: -547.6, model: "models/asset_버스정류장.glb", rotationDeg: -86.6, stopId: "04584" },
  { id: 355, name: "", floors: 1, type: "버스정류장", x: 1322, z: -582.8, model: "models/asset_버스정류장.glb", rotationDeg: 93.4, stopId: "04132" },
  { id: 356, name: "", floors: 1, type: "버스정류장", x: 1340.3, z: -279, model: "models/asset_버스정류장.glb", rotationDeg: 93.4, stopId: "04272" },
  { id: 357, name: "", floors: 1, type: "버스정류장", x: 1338.1, z: -315.9, model: "models/asset_버스정류장.glb", rotationDeg: 93.4, stopId: "04780" },
  { id: 358, name: "", floors: 1, type: "버스정류장", x: 1388.3, z: -63.8, model: "models/asset_버스정류장.glb", rotationDeg: -86.5, stopId: "04140" },
  { id: 359, name: "응봉동주민센터", floors: 1, type: "버스정류장", x: 1246.4, z: 139.3, model: "models/asset_버스정류장.glb", rotationDeg: 60.4, stopId: "04139" },
  { id: 360, name: "", floors: 1, type: "버스정류장", x: 1238.4, z: 215.3, model: "models/asset_버스정류장.glb", rotationDeg: -122.1, stopId: "04138" },
  { id: 361, name: "", floors: 1, type: "버스정류장", x: 1387.4, z: 87.2, model: "models/asset_버스정류장.glb", rotationDeg: 104.3, stopId: "04701" },
  { id: 362, name: "", floors: 15, type: "버스정류장", x: -657.2, z: -546.8, model: "models/asset_버스정류장.glb", rotationDeg: -69, stopId: "02256" },
  { id: 363, name: "새 건물", floors: 15, type: "버스정류장", x: -734.7, z: -705.9, model: "models/asset_버스정류장.glb", rotationDeg: 95.8, stopId: "02255" },
  { id: 364, name: "", floors: 15, type: "버스정류장", x: -830.1, z: -944.7, model: "models/asset_버스정류장.glb", rotationDeg: -16.8, stopId: "02213" },
  { id: 365, name: "", floors: 15, type: "버스정류장", x: -805.3, z: -901.3, model: "models/asset_버스정류장.glb", rotationDeg: 162.8, stopId: "02214" },
  { id: 367, name: "행현초등학교", floors: 5, type: "학교", x: 692.1, z: -564.3, y: -5, model: "models/place_행현초등학교.glb", rotationDeg: 2.2, scaleRatio: 1.3 },
  { id: 368, name: "", floors: 15, type: "아파트", x: 1.4, z: -668.6, model: "models/place_풍림아이원113.glb", rotationDeg: 7.4, scaleRatio: 1.2 },
  { id: 369, name: "", floors: 15, type: "아파트", x: 52.1, z: -648, model: "models/place_풍림아이원112.glb", scaleRatio: 1.2 },
  { id: 370, name: "", floors: 15, type: "아파트", x: 93.5, z: -687.4, model: "models/place_풍림아이원110.glb", scaleRatio: 1.2 },
  { id: 371, name: "", floors: 15, type: "아파트", x: 145.3, z: -763.9, model: "models/place_풍림아이원106.glb", rotationDeg: 1.2, scaleRatio: 1.2 },
  { id: 372, name: "", floors: 15, type: "아파트", x: 117.1, z: -648, model: "models/place_풍림아이원109.glb", rotationDeg: 2.3, scaleRatio: 1.2 },
  { id: 373, name: "", floors: 15, type: "아파트", x: 174.1, z: -682.8, model: "models/place_풍림아이원108.glb", rotationDeg: -11, scaleRatio: 1.2 },
  { id: 374, name: "", floors: 15, type: "아파트", x: -21.5, z: -781.8, model: "models/place_풍림아이원115.glb", rotationDeg: 3.5, scaleRatio: 1.2 },
  { id: 375, name: "", floors: 15, type: "아파트", x: 42.3, z: -758.2, model: "models/place_풍림아이원111.glb" },
  { id: 376, name: "", floors: 15, type: "아파트", x: 210.4, z: -722.7, model: "models/place_풍림아이원107.glb", scaleRatio: 1.2 },
  { id: 377, name: "섬진강민물장어", floors: 3, type: "식당", x: -7274.8, z: -9076.1, model: "models/place_섬진강민물장어.glb", rotationDeg: -114.8, scaleRatio: 1.5 },
  { id: 380, name: "강동이스트센트럴타워", floors: 36, type: "아파트", x: 14893.1, z: 3101.2, model: "models/place_강동ect.glb", scaleRatio: 2 },
  { id: 381, name: "왕십리역", floors: 15, type: "대형마트", x: 1943.9, z: -1220.7, model: "models/place_왕십리역_비트플렉스.glb", rotationDeg: 0.1, scaleRatio: 1.5, terrain: "baked" },
  { id: 382, name: "서울성동경찰서", floors: 5, type: "기타", x: 1676, z: -1231.9, model: "models/place_서울성동경찰서.glb", rotationDeg: 8.7, scaleRatio: 1.5 },
  { id: 383, name: "", floors: 1, type: "지하철역", x: 1616.3, z: -1179, model: "models/place_왕십리역3.glb", rotationDeg: -3.4, scaleRatio: 1.5, station: "왕십리" },
  { id: 384, name: "", floors: 1, type: "지하철역", x: 831, z: -1685, model: "models/place_상왕십리역2.glb", rotationDeg: 89.9, station: "상왕십리", line: "2호선" },
  { id: 385, name: "금호119안전센터", floors: 1, type: "버스정류장", x: 52.3, z: 28.2, model: "models/asset_버스정류장.glb", rotationDeg: 81.5, stopId: "04596" },
  { id: 386, name: "", floors: 1, type: "버스정류장", x: 81.3, z: 66.4, model: "models/asset_버스정류장.glb", rotationDeg: -93.4, stopId: "04546" },
  { id: 387, name: "", floors: 1, type: "버스정류장", x: 61.8, z: -117.1, model: "models/asset_버스정류장.glb", rotationDeg: 84.5, stopId: "04591" },
  { id: 389, name: "", floors: 1, type: "버스정류장", x: 92.6, z: -144.1, model: "models/asset_버스정류장.glb", rotationDeg: -95.6, stopId: "04554" },
  { id: 390, name: "", floors: 1, type: "버스정류장", x: 156.1, z: -184, model: "models/asset_버스정류장.glb", rotationDeg: -178.8, stopId: "04523" },
  { id: 391, name: "", floors: 1, type: "버스정류장", x: 184, z: -190.5, model: "models/asset_버스정류장.glb", rotationDeg: -172.5, stopId: "04586" },
  { id: 392, name: "", floors: 1, type: "버스정류장", x: 199, z: -192, model: "models/asset_버스정류장.glb", rotationDeg: -168.1, stopId: "04277" },
  { id: 393, name: "한진아파트후문", floors: 1, type: "버스정류장", x: 377.2, z: -255.7, model: "models/asset_버스정류장.glb", rotationDeg: -149.5, stopId: "04530" },
  { id: 394, name: "대림아파트후문", floors: 1, type: "버스정류장", x: 358.2, z: -291.6, model: "models/asset_버스정류장.glb", rotationDeg: 30.5, stopId: "04698" },
  { id: 395, name: "행당역", floors: 1, type: "버스정류장", x: 632.4, z: -411.6, model: "models/asset_버스정류장.glb", rotationDeg: -148.1, stopId: "04279" },
  { id: 396, name: "행당역", floors: 1, type: "버스정류장", x: 610.5, z: -444.5, model: "models/asset_버스정류장.glb", rotationDeg: 31.9, stopId: "04280" },
  { id: 397, name: "행당역.대림아파트정문", floors: 1, type: "버스정류장", x: 588.4, z: -431.5, model: "models/asset_버스정류장.glb", rotationDeg: 31.8, stopId: "04589" },
  { id: 401, name: "행당2동주민센터", floors: 1, type: "버스정류장", x: 868.6, z: -560.4, model: "models/asset_버스정류장.glb", rotationDeg: -158.6, stopId: "04544" },
  { id: 403, name: "행당2동주민센터", floors: 1, type: "버스정류장", x: 860.9, z: -584.2, model: "models/asset_버스정류장.glb", rotationDeg: 21.4, stopId: "04685" },
  { id: 404, name: "무학중학교.무학여고", floors: 1, type: "버스정류장", x: 1203.4, z: -636.4, model: "models/asset_버스정류장.glb", rotationDeg: -168.3, stopId: "04552" },
  { id: 405, name: "무학중학교", floors: 1, type: "버스정류장", x: 1198.4, z: -660.9, model: "models/asset_버스정류장.glb", rotationDeg: 11.7, stopId: "04281" },
  { id: 406, name: "무학중학교.무학여고", floors: 1, type: "버스정류장", x: 1227.3, z: -666.9, model: "models/asset_버스정류장.glb", rotationDeg: 11.7, stopId: "04679" },
  { id: 407, name: "", floors: 1, type: "버스정류장", x: 1651.6, z: -1138.7, model: "models/asset_버스정류장.glb", rotationDeg: -175.2, stopId: "04753" },
  { id: 408, name: "", floors: 1, type: "버스정류장", x: 1703.4, z: -1143.1, model: "models/asset_버스정류장.glb", rotationDeg: -175.2, stopId: "04301" },
  { id: 409, name: "", floors: 1, type: "버스정류장", x: 1870.4, z: -1241.4, model: "models/asset_버스정류장.glb", rotationDeg: -82.9, stopId: "04510" },
  { id: 410, name: "", floors: 1, type: "버스정류장", x: 1623.6, z: -1537.7, model: "models/asset_버스정류장.glb", rotationDeg: 81.1, stopId: "04671" },
  { id: 411, name: "", floors: 1, type: "버스정류장", x: 1674.5, z: -1685.7, model: "models/asset_버스정류장.glb", rotationDeg: -96.4, stopId: "04574" },
  { id: 412, name: "", floors: 1, type: "버스정류장", x: 1489.8, z: -2051.3, model: "models/asset_버스정류장.glb", rotationDeg: -8, stopId: "04585" },
  { id: 413, name: "", floors: 1, type: "버스정류장", x: 1229.4, z: -2088, model: "models/asset_버스정류장.glb", rotationDeg: -8, stopId: "04588" },
  { id: 414, name: "", floors: 1, type: "버스정류장", x: 852.4, z: -2141.3, model: "models/asset_버스정류장.glb", rotationDeg: -8, stopId: "04829" },
  { id: 415, name: "", floors: 1, type: "버스정류장", x: 700.8, z: -2169.6, model: "models/asset_버스정류장.glb", rotationDeg: -11.5, stopId: "04830" },
  { id: 416, name: "", floors: 1, type: "버스정류장", x: 392.6, z: -2232.6, model: "models/asset_버스정류장.glb", rotationDeg: -11.5, stopId: "04831" },
  { id: 417, name: "", floors: 1, type: "버스정류장", x: 230.2, z: -2298.9, model: "models/asset_버스정류장.glb", rotationDeg: -90.6, stopId: "04832" },
  { id: 418, name: "", floors: 1, type: "버스정류장", x: 250.6, z: -2546.5, model: "models/asset_버스정류장.glb", rotationDeg: -107.9, stopId: "04833" },
  { id: 419, name: "", floors: 1, type: "버스정류장", x: 343.5, z: -2697.1, model: "models/asset_버스정류장.glb", rotationDeg: 161.1, stopId: "04834" },
  { id: 420, name: "", floors: 1, type: "버스정류장", x: 606.5, z: -2607, model: "models/asset_버스정류장.glb", rotationDeg: 161.1, stopId: "04844" },
  { id: 421, name: "", floors: 1, type: "버스정류장", x: 1360, z: -2833.3, model: "models/asset_버스정류장.glb", rotationDeg: -137.5, stopId: "04595" },
  { id: 422, name: "", floors: 1, type: "버스정류장", x: 1734.2, z: -3019.3, model: "models/asset_버스정류장.glb", rotationDeg: -175.5, stopId: "04600" },
  { id: 423, name: "", floors: 1, type: "버스정류장", x: 1837.9, z: -2740.1, model: "models/asset_버스정류장.glb", rotationDeg: 77.8, stopId: "04120" },
  { id: 424, name: "", floors: 1, type: "버스정류장", x: 1707, z: -2133.1, model: "models/asset_버스정류장.glb", rotationDeg: 77.8, stopId: "04668" },
  { id: 425, name: "", floors: 15, type: "아파트", x: 918.2, z: -2528, model: "models/place_청계벽산106.glb", rotationDeg: -2.4, scaleRatio: 1.5 },
  { id: 426, name: "청계벽산아파트 107동", floors: 15, type: "아파트", x: 1036.2, z: -2555.5, model: "models/place_청계벽산107.glb", rotationDeg: -2.4, scaleRatio: 1.5 },
  { id: 427, name: "", floors: 15, type: "아파트", x: 925.6, z: -2358, model: "models/place_청계벽산101.glb", rotationDeg: -1.2, scaleRatio: 1.5 },
  { id: 428, name: "", floors: 15, type: "아파트", x: 1041.7, z: -2382.8, model: "models/place_청계벽산102.glb", rotationDeg: -2.4, scaleRatio: 1.5 },
  { id: 429, name: "", floors: 15, type: "아파트", x: 919.9, z: -2438.3, model: "models/place_청계벽산103.glb", rotationDeg: -2.4, scaleRatio: 1.5 },
  { id: 430, name: "", floors: 15, type: "아파트", x: 1052.7, z: -2467.3, model: "models/place_청계벽산105.glb", rotationDeg: -2.4, scaleRatio: 1.5 },
  { id: 431, name: "", floors: 15, type: "아파트", x: 1164.4, z: -2442.6, model: "models/place_청계벽산108.glb", rotationDeg: -2.4, scaleRatio: 1.5 },
  { id: 433, name: "금호2,3가동주민센터", floors: 5, type: "기타", x: -432, z: 229.5, y: 1, model: "models/place_금호2,3가동주민센터.glb", rotationDeg: -51.9, scaleRatio: 1.5 },
  { id: 434, name: "", floors: 1, type: "버스정류장", x: -12.7, z: -1167.1, model: "models/asset_버스정류장.glb", rotationDeg: -111.4, stopId: "04290" },
  { id: 435, name: "", floors: 1, type: "버스정류장", x: 17.8, z: -1362.1, model: "models/asset_버스정류장.glb", rotationDeg: -78.8, stopId: "02260" },
  { id: 436, name: "", floors: 1, type: "버스정류장", x: -16.4, z: -1684, model: "models/asset_버스정류장.glb", rotationDeg: 118.1, stopId: "02258" },
  { id: 437, name: "", floors: 1, type: "버스정류장", x: 17.9, z: -1680.6, model: "models/asset_버스정류장.glb", rotationDeg: -70.7, stopId: "02261" },
  { id: 438, name: "신당래미안하이베르.금호베스트빌", floors: 1, type: "버스정류장", x: -12.3, z: -1266.1, model: "models/asset_버스정류장.glb", rotationDeg: 79.8, stopId: "02259" },
  { id: 439, name: "신당파인힐하나유보라", floors: 1, type: "버스정류장", x: 83.5, z: -1821.4, model: "models/asset_버스정류장.glb", rotationDeg: 176.7, stopId: "02252" },
  { id: 440, name: "", floors: 1, type: "버스정류장", x: 365.8, z: -1802.2, model: "models/asset_버스정류장.glb", rotationDeg: 169.3, stopId: "04105" },
  { id: 441, name: "", floors: 1, type: "버스정류장", x: 817.9, z: -1809.4, model: "models/asset_버스정류장.glb", rotationDeg: -90.4, stopId: "04105" },
  { id: 442, name: "", floors: 1, type: "버스정류장", x: 842.5, z: -2475.4, model: "models/asset_버스정류장.glb", rotationDeg: -93.7, stopId: "04106" },
  { id: 443, name: "동아제약앞", floors: 1, type: "버스정류장", x: 884.7, z: -3130, model: "models/asset_버스정류장.glb", rotationDeg: -93.7, stopId: "06185" },
  { id: 444, name: "", floors: 1, type: "버스정류장", x: 859.6, z: -3129.1, model: "models/asset_버스정류장.glb", rotationDeg: 86.3, stopId: "06184" },
  { id: 445, name: "", floors: 1, type: "버스정류장", x: 838.4, z: -2800.6, model: "models/asset_버스정류장.glb", rotationDeg: 86.3, stopId: "06310" },
  { id: 446, name: "", floors: 1, type: "버스정류장", x: 809.5, z: -2351.2, model: "models/asset_버스정류장.glb", rotationDeg: 86.3, stopId: "04107" },
  { id: 447, name: "", floors: 1, type: "버스정류장", x: 518.2, z: -2206.9, model: "models/asset_버스정류장.glb", rotationDeg: -11.5, stopId: "04273" },
  { id: 448, name: "", floors: 1, type: "버스정류장", x: 49, z: -2302.8, model: "models/asset_버스정류장.glb", rotationDeg: -11.6, stopId: "04304" },
  { id: 449, name: "", floors: 1, type: "버스정류장", x: -108.5, z: -2168.4, model: "models/asset_버스정류장.glb", rotationDeg: 91.9, stopId: "02257" },
  { id: 450, name: "", floors: 1, type: "버스정류장", x: 917.4, z: 758.6, model: "models/asset_버스정류장.glb", rotationDeg: 34.6, stopId: "04142" },
  { id: 451, name: "", floors: 1, type: "버스정류장", x: 878.3, z: 823.8, model: "models/asset_버스정류장.glb", rotationDeg: -150.5, stopId: "04141" },
  { id: 452, name: "", floors: 1, type: "버스정류장", x: 363.2, z: 1146.8, model: "models/asset_버스정류장.glb", rotationDeg: -167.6, stopId: "04159" },
  { id: 453, name: "", floors: 1, type: "버스정류장", x: 396.6, z: 1099.4, model: "models/asset_버스정류장.glb", rotationDeg: 22.9, stopId: "04160" },
  { id: 454, name: "", floors: 1, type: "버스정류장", x: -348.5, z: 1113.8, model: "models/asset_버스정류장.glb", rotationDeg: -144.3, stopId: "04153" },
  { id: 455, name: "", floors: 1, type: "버스정류장", x: -244.3, z: 1081.7, model: "models/asset_버스정류장.glb", rotationDeg: -3.7, stopId: "04154" },
  { id: 456, name: "", floors: 1, type: "버스정류장", x: -598.1, z: 1293.2, model: "models/asset_버스정류장.glb", rotationDeg: -144.3, stopId: "04157" },
  { id: 457, name: "", floors: 1, type: "버스정류장", x: -822.7, z: 1430.3, model: "models/asset_버스정류장.glb", rotationDeg: 44.6, stopId: "04158" },
  { id: 458, name: "", floors: 1, type: "버스정류장", x: -982.4, z: 1639.1, model: "models/asset_버스정류장.glb", rotationDeg: -139.6, stopId: "04163" },
  { id: 459, name: "", floors: 1, type: "버스정류장", x: -1279.1, z: 1873.1, model: "models/asset_버스정류장.glb", rotationDeg: -150.7, stopId: "04161" },
  { id: 460, name: "옥수삼성아파트.래미안옥수", floors: 1, type: "버스정류장", x: -1293.8, z: 1846.9, model: "models/asset_버스정류장.glb", rotationDeg: 29.3, stopId: "04162" },
  { id: 461, name: "", floors: 1, type: "버스정류장", x: -1783.7, z: 2363.1, model: "models/asset_버스정류장.glb", rotationDeg: -89.4, stopId: "04169" },
  { id: 462, name: "", floors: 1, type: "버스정류장", x: -1813.7, z: 2363.4, model: "models/asset_버스정류장.glb", rotationDeg: 90.6, stopId: "04170" },
  { id: 463, name: "", floors: 1, type: "버스정류장", x: -1590.3, z: 2952.7, model: "models/asset_버스정류장.glb", rotationDeg: -91.4, stopId: "03211" },
  { id: 464, name: "", floors: 1, type: "버스정류장", x: -1621.2, z: 2937.9, model: "models/asset_버스정류장.glb", rotationDeg: 88.6, stopId: "03210" },
  { id: 465, name: "", floors: 1, type: "버스정류장", x: -2134.3, z: 3604, model: "models/asset_버스정류장.glb", rotationDeg: -150.3, stopId: "03213" },
  { id: 466, name: "", floors: 1, type: "버스정류장", x: -2149.2, z: 3577.9, model: "models/asset_버스정류장.glb", rotationDeg: 29.7, stopId: "03212" },
  { id: 467, name: "", floors: 1, type: "버스정류장", x: -2190.5, z: 3773.1, model: "models/asset_버스정류장.glb", rotationDeg: -58.5, stopId: "03166" },
  { id: 468, name: "", floors: 1, type: "버스정류장", x: -1187.7, z: 5203.9, model: "models/asset_버스정류장.glb", rotationDeg: -53.3, stopId: "23531" },
  { id: 469, name: "", floors: 1, type: "버스정류장", x: -617.2, z: 6665.6, model: "models/asset_버스정류장.glb", rotationDeg: -78.6 },
  { id: 470, name: "", floors: 1, type: "버스정류장", x: -485.6, z: 7189.3, model: "models/asset_버스정류장.glb", rotationDeg: -75.9, stopId: "22016" },
  { id: 471, name: "", floors: 1, type: "버스정류장", x: -558.2, z: 7064.7, model: "models/asset_버스정류장.glb", rotationDeg: 104.1, stopId: "22015" },
  { id: 472, name: "", floors: 1, type: "버스정류장", x: -212.5, z: 7488, model: "models/asset_버스정류장.glb", rotationDeg: -158.8, stopId: "23117" },
  { id: 473, name: "", floors: 1, type: "버스정류장", x: 850.9, z: 7076.3, model: "models/asset_버스정류장.glb", rotationDeg: -158.8, stopId: "23118" },
  { id: 474, name: "", floors: 1, type: "버스정류장", x: 1144.5, z: 7683.8, model: "models/asset_버스정류장.glb", rotationDeg: 110.5, stopId: "23119" },
  { id: 475, name: "", floors: 1, type: "버스정류장", x: 1288.3, z: 8068.8, model: "models/asset_버스정류장.glb", rotationDeg: 110.5, stopId: "23431" },
  { id: 476, name: "", floors: 1, type: "버스정류장", x: 1032.5, z: 8296.6, model: "models/asset_버스정류장.glb", rotationDeg: 20.6, stopId: "23120" },
  { id: 477, name: "", floors: 1, type: "버스정류장", x: 273.7, z: 8582.3, model: "models/asset_버스정류장.glb", rotationDeg: 20.6, stopId: "23121" },
  { id: 478, name: "", floors: 1, type: "버스정류장", x: -51.4, z: 8367.9, model: "models/asset_버스정류장.glb", rotationDeg: -69.5, stopId: "22014" },
  { id: 479, name: "", floors: 15, type: "아파트", x: 1295.6, z: -720.6, model: "models/place_금돈옥.glb", scaleRatio: 1.5 },
  { id: 484, name: "래미안신당하이베르", floors: 15, type: "아파트", x: -224, z: -1138, noLabel: true, model: "models/place_신당하이베르_05.glb" },
  { id: 490, name: "래미안신당하이베르", floors: 20, type: "아파트", x: -55, z: -1271, noLabel: true, model: "models/place_신당하이베르_11.glb" },
  { id: 491, name: "래미안신당하이베르", floors: 20, type: "아파트", x: -65, z: -1211, noLabel: true, model: "models/place_신당하이베르_12.glb" },
  { id: 493, name: "래미안신당하이베르", floors: 20, type: "아파트", x: -136, z: -1219, model: "models/place_신당하이베르_14.glb" },
  { id: 494, name: "래미안신당하이베르", floors: 20, type: "아파트", x: -158, z: -1133, noLabel: true, model: "models/place_신당하이베르_15.glb" },
  { id: 495, name: "", floors: 15, type: "아파트", x: -349, z: -1036, noLabel: true, model: "models/place_신당판상_01.glb" },
  { id: 496, name: "", floors: 15, type: "아파트", x: -230, z: -1035, noLabel: true, model: "models/place_신당판상_02.glb" },
  { id: 497, name: "", floors: 15, type: "아파트", x: -163, z: -966, noLabel: true, model: "models/place_신당판상_03.glb", rotationDeg: -90 },
  { id: 498, name: "", floors: 15, type: "아파트", x: -431, z: -969, noLabel: true, model: "models/place_신당판상_04.glb" },
  { id: 499, name: "", floors: 15, type: "아파트", x: -375, z: -931, noLabel: true, model: "models/place_신당판상_05.glb", rotationDeg: -90 },
  { id: 500, name: "", floors: 15, type: "아파트", x: -288, z: -970, noLabel: true, model: "models/place_신당판상_06.glb", rotationDeg: -90 },
  { id: 501, name: "", floors: 15, type: "아파트", x: -219, z: -934, noLabel: true, model: "models/place_신당판상_07.glb" },
  { id: 502, name: "", floors: 15, type: "아파트", x: -338, z: -895, noLabel: true, model: "models/place_신당판상_08.glb" },
  { id: 503, name: "", floors: 15, type: "아파트", x: -280, z: -877, noLabel: true, model: "models/place_신당판상_09.glb", rotationDeg: -90 },
  { id: 504, name: "", floors: 15, type: "아파트", x: -498, z: -915, noLabel: true, model: "models/place_신당판상_10.glb", rotationDeg: -90 },
  { id: 505, name: "", floors: 15, type: "아파트", x: -560, z: -970, noLabel: true, model: "models/place_신당판상_11.glb", rotationDeg: -90 },
  { id: 506, name: "", floors: 15, type: "아파트", x: -430, z: -864, noLabel: true, model: "models/place_신당판상_12.glb" },
  { id: 514, name: "새 건물", floors: 15, type: "아파트", x: 676.5, z: -1791.6, model: "models/place_센트라스129.glb", rotationDeg: -18.9, scaleRatio: 1.5 },
  { id: 515, name: "새 건물", floors: 15, type: "아파트", x: -16.8, z: -2163, model: "models/place_센트라스101.glb", rotationDeg: -0.1, scaleRatio: 1.5 },
  { id: 516, name: "새 건물", floors: 15, type: "아파트", x: 51.6, z: -1901.7, model: "models/place_센트라스127.glb", rotationDeg: -1.9, scaleRatio: 1.5 },
  { id: 517, name: "새 건물", floors: 15, type: "아파트", x: 29.3, z: -1983.2, model: "models/place_왕십리교회.glb", rotationDeg: -17.7, scaleRatio: 1.5 },
  { id: 518, name: "새 건물", floors: 15, type: "아파트", x: -338.4, z: -1996.6, model: "models/place_황학아크로타워.glb", rotationDeg: 11.2, scaleRatio: 1.5 },
  { id: 519, name: "새 건물", floors: 15, type: "아파트", x: -363.9, z: -1863.9, model: "models/place_신당역하나은행.glb", rotationDeg: -11.9, scaleRatio: 1.5 },
  { id: 520, name: "새 건물", floors: 15, type: "아파트", x: -175.9, z: -1673.3, model: "models/place_성동고등학교.glb", rotationDeg: 0.4, scaleRatio: 1.3 },
  { id: 521, name: "새 건물", floors: 15, type: "아파트", x: 47.3, z: -1325.2, model: "models/place_무학동체육관.glb", rotationDeg: 0.4, scaleRatio: 1.5 },
  { id: 522, name: "새 건물", floors: 15, type: "아파트", x: -12.4, z: -911.9, model: "models/place_왕도교회.glb", rotationDeg: 0.4, scaleRatio: 1.5 },
  { id: 523, name: "DDP", floors: 15, type: "상가", x: -1925.7, z: -2153.2, model: "models/place_DDP.glb", rotationDeg: -2.1, scaleRatio: 1.5 },
  { id: 524, name: "", floors: 15, type: "상가", x: -2123.9, z: -2423.5, model: "models/place_두타몰.glb", rotationDeg: -5.1, scaleRatio: 1.3 },
  { id: 525, name: "", floors: 15, type: "상가", x: -2227.1, z: -2453.9, model: "models/place_동현아.glb", rotationDeg: -4, scaleRatio: 1.3 },
  { id: 526, name: "", floors: 15, type: "상가", x: -2018.2, z: -2867.9, model: "models/place_흥인지문.glb", rotationDeg: 20.4, scaleRatio: 1.5 },
  { id: 527, name: "충무아트센터", floors: 15, type: "아파트", x: -1307.9, z: -1969.8, model: "models/place_충무아트센터.glb", scaleRatio: 1.5 },
  { id: 528, name: "", floors: 15, type: "식당", x: 1662.9, z: -1116.8, model: "models/place_스시도쿠.glb", rotationDeg: 4.2, scaleRatio: 1.5 },
  { id: 529, name: "", floors: 15, type: "식당", x: 1840.8, z: -1024.8, model: "models/place_서울숲삼부101.glb", scaleRatio: 1.4 },
  { id: 530, name: "", floors: 15, type: "식당", x: 1843, z: -947.6, model: "models/place_서울숲삼부102.glb", rotationDeg: 5.2, scaleRatio: 1.4 },
  { id: 531, name: "", floors: 15, type: "식당", x: 1914.5, z: -910.1, model: "models/place_서울숲삼부103.glb", rotationDeg: -83.9, scaleRatio: 1.4 },
  { id: 532, name: "", floors: 15, type: "식당", x: 1857.5, z: -866.9, model: "models/place_서울숲삼부104.glb", rotationDeg: -1.8, scaleRatio: 1.4 },
  { id: 533, name: "", floors: 15, type: "식당", x: 1925.4, z: -832.4, model: "models/place_서울숲삼부105.glb", rotationDeg: -1.8, scaleRatio: 1.4 },
  { id: 534, name: "", floors: 15, type: "식당", x: 1726.4, z: -995.8, model: "models/place_서울숲삼부107.glb", rotationDeg: -1.8, scaleRatio: 1.4 },
  { id: 535, name: "", floors: 15, type: "식당", x: 1748.9, z: -1064.2, model: "models/place_서울숲삼부106.glb", rotationDeg: -1.8, scaleRatio: 1.4 },
  { id: 536, name: "", floors: 15, type: "식당", x: 1695.5, z: -1088.8, model: "models/place_블루라군.glb", rotationDeg: -1.8, scaleRatio: 1.4 },
  { id: 537, name: "", floors: 15, type: "식당", x: 1883, z: -818.7, model: "models/place_서울숲삼부상가.glb" },
  { id: 538, name: "숭례문", floors: 15, type: "기타", x: -6728.9, z: -947.2, model: "models/place_숭례문.glb", rotationDeg: -93.6, scaleRatio: 1.5 },
  { id: 539, name: "광화문", floors: 15, type: "", x: -6531.7, z: -3687, model: "models/valued/place_경복궁_광화문.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 540, name: "근정전", floors: 15, type: "", x: -6526.1, z: -4145.9, model: "models/valued/place_경복궁_근정전.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 541, name: "금남시장", floors: 15, type: "상가", x: -255.4, z: 1034.5, model: "models/place_금남시장.glb", rotationDeg: -2.6 },
  { id: 542, name: "장충체육관", floors: 5, type: "기타", x: -2407.1, z: -656.1, model: "models/place_장충체육관.glb", scaleRatio: 1.5 },
  { id: 543, name: "대한민국역사박물관", floors: 15, type: "박물관", x: -6395, z: -3331.9, model: "models/place_대한민국역사박물관.glb", rotationDeg: 1, scaleRatio: 1.7 },
  { id: 544, name: "남평화상가", floors: 15, type: "아파트", x: -1846.9, z: -2482.2, model: "models/place_남평화상가.glb", scaleRatio: 1.5 },
  { id: 545, name: "남평화상가", floors: 15, type: "아파트", x: -2235.2, z: -2769.3, model: "models/place_동대문종합시장.glb", rotationDeg: 2.2, scaleRatio: 1.2 },
  { id: 546, name: "평화시장", floors: 15, type: "아파트", x: -2477.8, z: -2561.1, model: "models/place_평화시장.glb", rotationDeg: 1.1, scaleRatio: 1.7 },
  { id: 547, name: "광화문교보빌딩", floors: 15, type: "상가", x: -6389.6, z: -2818.9, model: "models/place_광화문교보빌딩.glb", scaleRatio: 1.5 },
  { id: 548, name: "KT광화문빌딩", floors: 15, type: "상가", x: -6391.2, z: -3038.3, model: "models/place_kt광화문빌딩.glb", scaleRatio: 1.7 },
  { id: 549, name: "정부서울청사", floors: 15, type: "상가", x: -6744.7, z: -3390.2, model: "models/place_정부서울청사본관별관.glb", rotationDeg: 2.5, scaleRatio: 1.8 },
  { id: 550, name: "주한미국대사관", floors: 15, type: "상가", x: -6392.9, z: -3212.2, model: "models/place_주한미국대사관.glb", rotationDeg: 1.2, scaleRatio: 1.4 },
  { id: 551, name: "세종문화회관", floors: 15, type: "상가", x: -6714.7, z: -3082.7, model: "models/place_세종문화회관.glb", rotationDeg: 0.9, scaleRatio: 1.6 },
  { id: 552, name: "이순신장군동상", floors: 15, type: "기타", x: -6532, z: -2838, model: "models/place_이순신장군동상.glb", rotationDeg: 1.2, scaleRatio: 1.5 },
  { id: 553, name: "세종대왕동상", floors: 15, type: "기타", x: -6535, z: -3136, model: "models/place_세종대왕동상.glb", rotationDeg: 1.2, scaleRatio: 1.5 },
  { id: 554, name: "광화문역", floors: 1, type: "지하철역", x: -6593.2, z: -2956.6, model: "models/place_신금호역5.glb", station: "광화문", line: "5호선" },
  { id: 555, name: "종각역", floors: 1, type: "지하철역", x: -5665.4, z: -2680.4, model: "models/place_신금호역5.glb", station: "종각", line: "1호선" },
  { id: 556, name: "종로3가역", floors: 1, type: "지하철역", x: -4413.6, z: -2729.2, model: "models/place_신금호역5.glb", station: "종로3가", line: "1호선" },
  { id: 557, name: "을지로4가역", floors: 1, type: "지하철역", x: -3578.7, z: -2072, model: "models/place_신금호역5.glb", station: "을지로4가", line: "2호선" },
  { id: 558, name: "동대문역사문화공원역", floors: 1, type: "지하철역", x: -2361, z: -1688.2, model: "models/place_신금호역5.glb", rotationDeg: 77.2, station: "동대문역사문화공원", line: "4호선" },
  { id: 559, name: "정부서울청사", floors: 15, type: "상가", x: -6638.3, z: -2846.1, model: "models/place_현대해상광화문.glb", rotationDeg: 3.4, scaleRatio: 1.3 },
  { id: 560, name: "종로5가역", floors: 1, type: "지하철역", x: -3065.9, z: -2834.3, model: "models/place_왕십리역3.glb", rotationDeg: -84.7, station: "종로5가", line: "1호선" },
  { id: 561, name: "시청역", floors: 1, type: "지하철역", x: -6472.3, z: -1808.6, model: "models/place_왕십리역3.glb", rotationDeg: -94.3, station: "시청", line: "1호선" },
  { id: 562, name: "을지로입구역", floors: 1, type: "지하철역", x: -5823.7, z: -1976.7, model: "models/place_상왕십리역2.glb", rotationDeg: -178.8, station: "을지로입구", line: "2호선" },
  { id: 563, name: "을지로3가역", floors: 1, type: "지하철역", x: -4558.7, z: -2018.2, model: "models/place_상왕십리역2.glb", rotationDeg: -177.1, station: "을지로3가", line: "2호선" },
  { id: 564, name: "신당역", floors: 1, type: "지하철역", x: -621.4, z: -1914.7, model: "models/place_상왕십리역2.glb", rotationDeg: -176.4, station: "신당", line: "2호선" },
  { id: 565, name: "강남역", floors: 1, type: "지하철역", x: 471.7, z: 9840.9, model: "models/place_상왕십리역2.glb", rotationDeg: 109.6, station: "강남", line: "2호선" },
  { id: 566, name: "경복궁역", floors: 1, type: "지하철역", x: -6975, z: -3696.7, model: "models/place_왕십리역3.glb", rotationDeg: -5.9, station: "경복궁", line: "3호선" },
  { id: 567, name: "안국역", floors: 1, type: "지하철역", x: -5362.2, z: -3779.3, model: "models/place_왕십리역3.glb", rotationDeg: -149.4, station: "안국", line: "3호선" },
  { id: 568, name: "을지로3가역", floors: 1, type: "지하철역", x: -4348.2, z: -2029.1, model: "models/place_왕십리역3.glb", rotationDeg: -176.6, station: "을지로3가", line: "3호선" },
  { id: 569, name: "충무로역", floors: 1, type: "지하철역", x: -4104.3, z: -1138.1, model: "models/place_왕십리역3.glb", rotationDeg: -163.8, station: "충무로", line: "3호선" },
  { id: 570, name: "동대입구역", floors: 1, type: "지하철역", x: -2591.1, z: -763.4, model: "models/place_왕십리역3.glb", rotationDeg: -175.7, station: "동대입구", line: "3호선" },
  { id: 571, name: "약수역", floors: 1, type: "지하철역", x: -1812, z: 16.7, model: "models/place_왕십리역3.glb", rotationDeg: -56.9, station: "약수", line: "3호선" },
  { id: 572, name: "금호역", floors: 1, type: "지하철역", x: -1176.8, z: 1119.9, model: "models/place_왕십리역3.glb", rotationDeg: 111.7, station: "금호", line: "3호선" },
  { id: 573, name: "옥수역", floors: 1, type: "지하철역", x: -952.8, z: 2261.7, model: "models/place_옥수역_출구.glb", rotationDeg: 25, terrain: "baked", station: "옥수", line: "3호선" },
  { id: 660, name: "옥수역", floors: 6, type: "기타", x: -912, z: 2296, noLabel: true, model: "models/place_옥수역_3호선.glb", rotationDeg: 0, terrain: "baked" },
  { id: 661, name: "옥수역", floors: 3, type: "기타", x: -912, z: 2296, noLabel: true, model: "models/place_옥수역_경의중앙선.glb", rotationDeg: 0, terrain: "baked" },
  { id: 574, name: "압구정역", floors: 1, type: "지하철역", x: 563.4, z: 4885.4, model: "models/place_왕십리역3.glb", rotationDeg: 94.7, station: "압구정", line: "3호선" },
  { id: 575, name: "동대문역", floors: 1, type: "지하철역", x: -2028.2, z: -2827.8, model: "models/place_왕십리역3.glb", rotationDeg: -67.8, station: "동대문", line: "4호선" },
  { id: 576, name: "청구역", floors: 1, type: "지하철역", x: -1430.6, z: -971.3, model: "models/place_신금호역5.glb", rotationDeg: -114.6, station: "청구", line: "5호선" },
  { id: 577, name: "행당역", floors: 1, type: "지하철역", x: 712.4, z: -458.5, model: "models/place_행당역4.glb", rotationDeg: -148, station: "행당", line: "5호선" },
  { id: 578, name: "마장역", floors: 1, type: "지하철역", x: 2608.4, z: -2020.4, model: "models/place_신금호역5.glb", rotationDeg: -141.2, station: "마장", line: "5호선" },
  { id: 579, name: "약수역", floors: 1, type: "지하철역", x: -1926.9, z: 112.1, model: "models/place_왕십리역3.glb", rotationDeg: -114.6, station: "약수", line: "6호선" },
  { id: 580, name: "신당역", floors: 1, type: "지하철역", x: -1093.2, z: -1992.3, model: "models/place_왕십리역3.glb", rotationDeg: -88, station: "신당", line: "6호선" },
  { id: 581, name: "강남구청역", floors: 1, type: "지하철역", x: 2346.7, z: 6499.8, model: "models/place_왕십리역3.glb", rotationDeg: -158.8, station: "강남구청", line: "7호선" },
  { id: 582, name: "학동역", floors: 1, type: "지하철역", x: 1006, z: 7018.9, model: "models/place_왕십리역3.glb", rotationDeg: -158.8, station: "학동", line: "7호선" },
  { id: 583, name: "논현역", floors: 1, type: "지하철역", x: -400.4, z: 7563.2, model: "models/place_왕십리역3.glb", rotationDeg: -159.3, station: "논현", line: "7호선" },
  { id: 584, name: "반포역", floors: 1, type: "지하철역", x: -1658, z: 8038.3, model: "models/place_왕십리역3.glb", rotationDeg: -159.3, station: "반포", line: "7호선" },
  { id: 585, name: "신논현역", floors: 1, type: "지하철역", x: 155.9, z: 8661.4, model: "models/place_왕십리역3.glb", rotationDeg: -159.4, station: "신논현", line: "9호선" },
  { id: 586, name: "언주역", floors: 1, type: "지하철역", x: 1427.2, z: 8182.8, model: "models/place_왕십리역3.glb", rotationDeg: -159.4, station: "언주", line: "9호선" },
  { id: 587, name: "선정릉역", floors: 1, type: "지하철역", x: 2660.8, z: 7718.4, model: "models/place_왕십리역3.glb", rotationDeg: -159.4, station: "선정릉", line: "9호선" },
  { id: 588, name: "삼성중앙역", floors: 1, type: "지하철역", x: 3931.4, z: 7240.2, model: "models/place_왕십리역3.glb", rotationDeg: -159.4, station: "삼성중앙", line: "9호선" },
  { id: 589, name: "용두역", floors: 1, type: "지하철역", x: 1896, z: -3368.8, model: "models/place_상왕십리역2.glb", rotationDeg: 87.5, station: "용두", line: "2호선" },
  { id: 590, name: "신사역", floors: 1, type: "지하철역", x: -650.2, z: 6708.6, model: "models/place_왕십리역3.glb", rotationDeg: 104.1, station: "신사", line: "신분당선" },
  { id: 591, name: "논현역", floors: 1, type: "지하철역", x: -337.6, z: 7724.2, model: "models/place_왕십리역3.glb", rotationDeg: 110.5, station: "논현", line: "신분당선" },
  { id: 592, name: "신논현역", floors: 1, type: "지하철역", x: 66.9, z: 8800.8, model: "models/place_왕십리역3.glb", rotationDeg: 111.3, station: "신논현", line: "신분당선" },
  { id: 593, name: "흥례문", floors: 3, type: "", x: -6535.1, z: -3878.8, model: "models/valued/place_경복궁_흥례문.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 594, name: "근정문", floors: 3, type: "", x: -6530.8, z: -4004.9, model: "models/valued/place_경복궁_근정문.glb", rotationDeg: -0.6, scaleRatio: 1.6 },
  { id: 595, name: "", floors: 3, type: "", x: -6589.5, z: -4101.1, model: "models/place_경복궁_근정문행각좌.glb", rotationDeg: -0.6, scaleRatio: 1.7 },
  { id: 596, name: "", floors: 3, type: "", x: -6469.9, z: -4100.2, model: "models/place_경복궁_근정문행각우.glb", rotationDeg: -0.6, scaleRatio: 1.7 },
  { id: 597, name: "수정전", floors: 3, type: "", x: -6657.2, z: -4228.1, model: "models/place_경복궁_수정전.glb", rotationDeg: -90.6, scaleRatio: 1.5 },
  { id: 598, name: "사정전", floors: 3, type: "", x: -6518.6, z: -4242, model: "models/place_경복궁_사정전.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 599, name: "용성문", floors: 3, type: "", x: -6605.1, z: -3803.4, model: "models/valued/place_경복궁_용성문.glb", rotationDeg: -90.5, scaleRatio: 1.5 },
  { id: 600, name: "유화문", floors: 3, type: "", x: -6611.9, z: -3974.5, model: "models/valued/place_경복궁_유화문.glb", rotationDeg: -90.6, scaleRatio: 1.6 },
  { id: 601, name: "경회루", floors: 3, type: "", x: -6660, z: -4359.5, model: "models/place_경복궁_경회루.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 602, name: "협생문", floors: 3, type: "", x: -6484.4, z: -3796.2, model: "models/place_경복궁_협생문.glb", rotationDeg: -89.6, scaleRatio: 1.5 },
  { id: 603, name: "동십자각", floors: 3, type: "", x: -6214.9, z: -3730.5, model: "models/place_경복궁_동십자각.glb", rotationDeg: 0.7, scaleRatio: 1.5 },
  { id: 604, name: "건춘문", floors: 3, type: "", x: -6199.6, z: -4090.3, model: "models/valued/place_경복궁_건춘문.glb", rotationDeg: 0, scaleRatio: 1.5 },
  { id: 605, name: "경회루", floors: 3, type: "", x: -6013.3, z: -4244.3, model: "models/place_국립현대미술관.glb", rotationDeg: -3.5, scaleRatio: 1.5 },
  { id: 606, name: "서울시청", floors: 15, type: "기타", x: -6362.5, z: -2001.1, model: "models/place_서울시청.glb", rotationDeg: -1.8, scaleRatio: 1.4 },
  { id: 607, name: "강녕전", floors: 3, type: "", x: -6514.9, z: -4324.4, model: "models/place_경복궁_강녕전.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 608, name: "만춘전", floors: 3, type: "", x: -6472.8, z: -4243, model: "models/place_경복궁_만춘전.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 609, name: "천추전", floors: 3, type: "", x: -6563, z: -4243.2, model: "models/place_경복궁_천추전.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 612, name: "융문루", floors: 3, type: "", x: -6622.9, z: -4079, model: "models/place_경복궁_융문루.glb", rotationDeg: -0.6, scaleRatio: 1.6 },
  { id: 613, name: "향오문", floors: 3, type: "", x: -6517.5, z: -4269.6, model: "models/valued/place_경복궁_향오문.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 614, name: "사정문", floors: 3, type: "", x: -6527.7, z: -4205.9, model: "models/place_경복궁_사정문.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 615, name: "사정문행각", floors: 3, type: "", x: -6527.7, z: -4205.7, model: "models/place_경복궁_사정문행각.glb", rotationDeg: -0.6, scaleRatio: 1.7 },
  { id: 616, name: "흥례문서행각", floors: 3, type: "", x: -6539.2, z: -3936.1, model: "models/place_경복궁_흥례문서행각.glb", rotationDeg: 179.4, scaleRatio: 1.7 },
  { id: 617, name: "기별청", floors: 3, type: "", x: -6611.6, z: -3994.1, model: "models/place_경복궁_기별청.glb", rotationDeg: -0.6, scaleRatio: 1.7 },
  { id: 618, name: "서행각", floors: 3, type: "", x: -6595.7, z: -4303.4, model: "models/place_경복궁_서행각.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 619, name: "연소당", floors: 3, type: "", x: -6319.2, z: -4249.6, model: "models/place_경복궁_연소당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 620, name: "청심당", floors: 3, type: "", x: -6480.9, z: -4269.1, model: "models/place_경복궁_청심당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 621, name: "", floors: 3, type: "", x: -6529, z: -3936.8, model: "models/place_경복궁_흥례문동행각.glb", rotationDeg: 179.4, scaleRatio: 1.7 },
  { id: 622, name: "응지당", floors: 3, type: "", x: -6562.8, z: -4338.7, model: "models/place_경복궁_응지당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 623, name: "흥안당", floors: 3, type: "", x: -6445.6, z: -4293.8, model: "models/place_경복궁_흥안당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 624, name: "연생전", floors: 3, type: "", x: -6469.5, z: -4298.8, model: "models/place_경복궁_연생전.glb", rotationDeg: -90.6, scaleRatio: 1.5 },
  { id: 625, name: "연길당", floors: 3, type: "", x: -6469.8, z: -4337.5, model: "models/place_경복궁_연길당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 626, name: "수경당", floors: 3, type: "", x: -6446.4, z: -4236.6, model: "models/place_경복궁_수경당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 627, name: "계광당", floors: 3, type: "", x: -6392.5, z: -4181.4, model: "models/place_경복궁_계광당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 628, name: "협선당", floors: 3, type: "", x: -6374.5, z: -4121.1, model: "models/place_경복궁_협선당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 629, name: "용신당", floors: 3, type: "", x: -6596.3, z: -4235.7, model: "models/place_경복궁_용신당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 630, name: "사정전동행각", floors: 3, type: "", x: -6286.8, z: -4083.6, model: "models/place_경복궁_사정전동행각.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 631, name: "건순당", floors: 3, type: "", x: -6553.9, z: -4269.9, model: "models/place_경복궁_건순당.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 632, name: "양의문", floors: 3, type: "", x: -6512.8, z: -4351.9, model: "models/place_경복궁_양의문.glb", rotationDeg: -0.6, scaleRatio: 1.5 },
  { id: 633, name: "신세계백화점 본점", floors: 15, type: "대형마트", x: -5988.1, z: -1036.9, model: "models/place_신세계백화점본점.glb", scaleRatio: 1.6 },
  { id: 634, name: "롯데백화점 본점", floors: 15, type: "대형마트", x: -5948, z: -1754.2, model: "models/place_롯데백화점본점_웨스틴조선.glb", scaleRatio: 1.6 },
  { id: 635, name: "서울역", floors: 15, type: "기타", x: -7235.9, z: -80.3, model: "models/place_서울역.glb", rotationDeg: 0, scaleRatio: 1.56, terrain: "baked" },
  { id: 636, name: "행당한진타운", floors: 1, type: "기타", x: 516.5, y: -15.02, z: -251.7, model: "models/place_행당한진타운.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" },
  { id: 637, name: "행당대림아파트", floors: 1, type: "기타", x: 373.85, y: -20, z: -600.4, model: "models/place_행당대림아파트.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" }, // 단지 전체(37개 동·상가 4채·유치원·교회·길·지하 1층)
  { id: 638, name: "", floors: 1, type: "기타", x: -110, y: -20.98, z: -380, model: "models/place_금북초블록.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" }, // 금북초·주택가·신금호두산위브·금화신금호·본향교회까지 한 블록
  { id: 639, name: "", floors: 1, type: "기타", x: -130, y: 0.37, z: -805, model: "models/place_극동미라주아파트.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" }, // 단지 전체(4개 동·상가 3채·어린이공원·지하주차장 입구),
  { id: 640, name: "", floors: 5, type: "기타", x: -541.29, z: -216.63, model: "models/place_신금호교회블록.glb", rotationDeg: 0, terrain: "baked" },
  { id: 641, name: "응봉역", floors: 1, type: "지하철역", x: 1479, y: 0.3, z: 670, model: "models/place_응봉역.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked", station: "응봉", line: "경의중앙선" }, // 역사·승강장·1·2번 출구·서쪽 길·공영주차장까지 한 덩어리
  { id: 642, name: "한남역", floors: 1, type: "지하철역", x: -1942.86, y: -6.2, z: 4302.77, model: "models/place_한남역.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked", station: "한남", line: "경의중앙선" }, // 승강장 2면·서빙고로 밑 통로·1번 출구·독서당로6길 마당까지 한 덩어리
];

// 2026-11-21 갱신: 금호파크힐스 단지 주변(위 네 상수로 폭을 정하던 구간 중 old raw 기준
// x:-460~160, z:-260~300 범위)은 img/base_naver_map.png에서 도로 색(건물·공원·하천보다
// 밝은 회백색) 영역을 직접 뽑아 거리변환(distance transform)으로 중심선을 다시 스냅하고
// 그 자리의 실제 폭을 재서 width에 숫자로 직접 박아 넣었다 — 그래서 이 구간 segment들은
// ROAD_MAJOR 같은 상수 대신 raw 숫자를 쓴다. 범위 밖(행당한진타운·행당대림아파트 등 이
// 지도 사진에 없는 구역)은 기존 값 그대로 뒀다.
//
// curve(선택, raw [x,z]): 있으면 a→curve(2차 베지어 제어점)→b로 휘어진 도로가 된다 — 없으면
// 완전한 직선(map_editor.html에서 그림판 곡선 도구처럼 가운데 손잡이를 당겨서 만든다).
// neighborhood3d.js는 이 곡선을 짧은 직선 여러 개로 잘게 쪼개 그린다.
//
// 도로마다 고를 수 있는 것(전부 선택 — map_editor.html의 도로 패널에서 고른다):
//   kind: "walk" = 보행용 도로(아파트 단지 안 길 등 — 베이지 블록, 차선·차 없음),
//         "school" = 어린이 보호구역(붉은 포장 + "어린이 보호구역"·"30" 글씨, 차가 천천히). 없으면 일반 자동차 도로.
//   lanes: 왕복 차로 수(1·2·4·6·8). 없으면 폭으로 자동 — 6m 미만 1 · 6~12m 2 · 12~17m 4 · 17~23m 6 · 23m 이상 8
//          (실제 도시 도로의 차로 하나 폭 3.0~3.5m 기준, road_markings.js의 autoLaneCount).
//   swStyle: 보도블록 무늬 "red"(붉은 벽돌)·"beige"(베이지 블록)·"twotone"(회색·붉은 투톤). 없으면 회색 블록.
//   crosswalkA/B·signalA/B·joinA/B: 교차로 끝(A/B)별 횡단보도·신호등 켜고 끄기, 자동 잇기 막기(교차로를 지운 곳).
export const ROAD_SEGMENTS = [
  { a: [79.4, -384.6], b: [79.2, -252.4], width: 25, sidewalk: 10, railing: true, lanes: 6 },
  { a: [-582, -29], b: [-563.3, -10.2], width: 30, sidewalk: 10 },
  { a: [-624.4, 58.7], b: [-597.9, 4], width: 9, sidewalk: 7, crosswalkB: true },
  { a: [-191, -196.6], b: [-281.8, -111.9], width: 30, curve: [-275.5, -178], sidewalk: 10 },
  { a: [-393.5, -19.3], b: [-470, -23.3], width: 30, sidewalk: 15 },
  { a: [-470, -23.3], b: [-582, -29], width: 27, sidewalk: 5.5, lanes: 8 },
  { a: [79.1, -199.5], b: [171.0, -205.5], width: 30, sidewalk: 10 },
  { a: [123.8, -189.9], b: [156.1, -85.6], width: 10, curve: [128.3, -108.4], sidewalk: 10 },
  { a: [79.1, -199.5], b: [77.6, -126.1], width: 25, curve: [78.6, -162], sidewalk: 15, lanes: 6 },
  { a: [95.5, -96.5], b: [98, -5.9], width: 10, sidewalk: 5 },
  { a: [109.6, 37.6], b: [112.6, 110], width: 10, curve: [125.3, 55.7], sidewalk: 5 },
  { a: [76.1, 198.4], b: [146.8, 402.9], width: 25, curve: [123.8, 263.5], sidewalk: 15, lanes: 6 },
  { a: [156.1, -85.6], b: [265.6, -31.3], width: 10, sidewalk: 10 },
  { a: [148.2, -89.2], b: [114.7, -11.3], width: 10.7, curve: [112, -48.7], sidewalk: 5 },
  { a: [114.7, -11.3], b: [136.9, 43.6], width: 10.3, curve: [120, 24.1], sidewalk: 5 },
  { a: [136.9, 43.6], b: [127.5, 154.6], width: 12.1, sidewalk: 5, lanes: 2 },
  { a: [70.9, -57.8], b: [49.5, -58], width: 10, sidewalk: 12, lanes: 2 },
  { a: [413.6, 43.9], b: [428.2, 108.2], width: 10, sidewalk: 10 },
  { a: [428.2, 108.2], b: [480.4, 171.4], width: 10, sidewalk: 10 },
  { a: [521.3, 239.4], b: [556.6, 288], width: 10, curve: [537.3, 265.8], sidewalk: 10 },
  { a: [-522.7, 170.3], b: [-497.3, 210], width: 9, sidewalk: 4, kind: "school" },
  { a: [-497.3, 210], b: [-483.6, 227.3], width: 9, sidewalk: 4, kind: "school" },
  { a: [76.1, 198.4], b: [62.5, 81.2], width: 25, curve: [55.5, 152], sidewalk: 15, lanes: 6, signalB: false },
  { a: [-483.6, 227.3], b: [-467.2, 212.7], width: 7, sidewalk: 2.4, lanes: 1, kind: "school" },
  { a: [-467.2, 212.7], b: [-400.5, 153.3], width: 7, sidewalk: 2.4, lanes: 1 },
  { a: [-400.5, 153.3], b: [-159.1, 228.2], width: 30, curve: [-311, 209], sidewalk: 13 },
  { a: [-159.1, 228.2], b: [7.4, 301.6], width: 30, curve: [-59, 264.3], sidewalk: 10 },
  { a: [35.7, 318.1], b: [146.8, 402.9], width: 30, sidewalk: 10 },
  { a: [-393.5, -19.3], b: [-281.8, -111.9], width: 30, curve: [-309.1, -35.6], sidewalk: 17 },
  { a: [79.4, -384.6], b: [61.6, -482.5], width: 25, curve: [76.5, -436], sidewalk: 10, railing: true, lanes: 6 },
  { a: [-53.7, -821.8], b: [-60.3, -738.6], width: 25, curve: [-61.9, -776.5], sidewalk: 10, lanes: 6 },
  { a: [-60.3, -738.6], b: [-35.2, -644.9], width: 25, curve: [-58.0, -684.0], sidewalk: 10, lanes: 6, crosswalkA: false, signalA: false, crosswalkB: false, signalB: false },
  { a: [-35.2, -644.9], b: [-17.5, -620.2], width: 25, curve: [-27.5, -631.7], sidewalk: 10, lanes: 6, crosswalkA: false, signalA: false },
  { a: [-54.1, -1005.7], b: [-50.9, -887.2], width: 25, curve: [-49.7, -948.9], sidewalk: 10, lanes: 6 },
  { a: [-649.9, 284.9], b: [-649, 273], width: 9, curve: [-649.5, 278.9], sidewalk: 3.8, kind: "school", signalA: false, signalB: false },
  { a: [-649, 273], b: [-643.6, 135.4], width: 9, curve: [-644, 199.8], sidewalk: 3.8, kind: "school", signalA: false },
  { a: [-649.9, 284.9], b: [-650.3, 456.6], width: 10, sidewalk: 10, kind: "school", signalB: false },
  { a: [95.5, -96.5], b: [77.6, -126.1], width: 10, curve: [98.4, -110.1], sidewalk: 5 },
  { a: [-400.5, 153.3], b: [-374.6, 136.9], width: 18, sidewalk: 12, lanes: 2 },
  { a: [-577.3, -258], b: [-577.3, -172], width: 30, sidewalk: 9 },
  { a: [-577.3, -172], b: [-573.3, -129.6], width: 24, sidewalk: 9, lanes: 6 },
  { a: [-577.3, -258], b: [-606.2, -382.3], width: 30, curve: [-577.6, -318], sidewalk: 9 },
  { a: [-641.2, -469], b: [-714.7, -614.3], width: 30, curve: [-691.8, -537.2], sidewalk: 5 },
  { a: [-727, -833.4], b: [-787.7, -915.3], width: 30, curve: [-724.8, -898.2] },
  { a: [-932.1, -897.3], b: [-787.7, -915.3], width: 30, curve: [-894.2, -962.6] },
  { a: [-932.1, -897.3], b: [-1129.4, -849.5], width: 30, curve: [-1037.2, -799.8] },
  { a: [-483.6, 227.3], b: [-479.3, 355.1], width: 15, curve: [-479.6, 282.4], sidewalk: 5, kind: "school" },
  { a: [-479.3, 355.1], b: [-436.1, 470.6], width: 15, curve: [-475.4, 430.5], sidewalk: 5, kind: "school" },
  { a: [-406.9, 492.9], b: [-337.1, 546.3], width: 15, curve: [-346.2, 528.3], sidewalk: 5 },
  { a: [-668.2, -34.9], b: [-676.2, 20.1], width: 8, curve: [-672.1, -1.5], sidewalk: 1.2 },
  { a: [-676.2, 20.1], b: [-703.7, 68.6], width: 8, curve: [-702.4, 54.6], sidewalk: 1.2 },
  { a: [-705.2, 106.1], b: [-701.0, 135.7], width: 8, sidewalk: 1.2 },
  { a: [-701, 135.7], b: [-690.5, 200.1], width: 6, curve: [-695.9, 169.5], sidewalk: 1.1 },
  { a: [-690.5, 200.1], b: [-680.9, 235.3], width: 6, curve: [-687.7, 218.9], sidewalk: 1.1 },
  { a: [-680.9, 235.3], b: [-667.5, 272.3], width: 6, curve: [-674.1, 256.7], sidewalk: 1.1, kind: "school", lanes: 1, signalB: false },
  { a: [98, -5.9], b: [109.6, 37.6], width: 10, curve: [101.6, 22.3], sidewalk: 5 },
  { a: [112.6, 110], b: [107, 178.5], width: 10, sidewalk: 5 },
  { a: [117.8, 212.9], b: [107, 178.5], width: 10, curve: [94.8, 191.2], sidewalk: 5 },
  { a: [117.8, 212.9], b: [128.5, 318.5], width: 10, curve: [140.2, 260.5], sidewalk: 5 },
  { a: [177.7, 545], b: [146.8, 402.9], width: 25, sidewalk: 10, lanes: 6 },
  { a: [-341, 334], b: [-483.6, 227.3], width: 15, curve: [-422.1, 305.8], kind: "school" },
  { a: [-238, 342.6], b: [-341, 334], width: 15, curve: [-293.4, 330.5] },
  { a: [-182.5, 442.1], b: [-238, 342.6], width: 15, curve: [-147.2, 359.8] },
  { a: [-216.5, 546.3], b: [-182.5, 442.1], width: 15 },
  { a: [-668.2, -34.9], b: [-621.5, -29.9], width: 5, curve: [-639.5, -33.2], sidewalk: 1.5, lanes: 1 },
  { a: [-621.5, -29.9], b: [-597.9, 4], width: 5, curve: [-603.2, -20.9], sidewalk: 1.5, lanes: 1 },
  { a: [-703.7, 68.6], b: [-633.1, 82.7], width: 5, curve: [-664.0, 74.8], sidewalk: 1.5, lanes: 1 },
  { a: [-701.0, 135.7], b: [-643.6, 135.4], width: 5, curve: [-674.0, 135.8], sidewalk: 1.5, lanes: 1 },
  { a: [-522.7, 170.3], b: [-448.1, 105.5], width: 5, curve: [-487.6, 136.4], sidewalk: 1.5 },
  { a: [-705.2, 106.1], b: [-703.7, 68.6], width: 8, sidewalk: 1.2 },
  { a: [-573.8, 202.3], b: [-497.3, 210], width: 6, sidewalk: 1.1, kind: "school", lanes: 1 },
  { a: [-649.9, 284.9], b: [-631.5, 277], width: 6, curve: [-636, 285], sidewalk: 1.1, kind: "school", lanes: 1, signalA: false },
  { a: [-631.5, 277], b: [-596, 213.5], width: 6, sidewalk: 1.1, kind: "school", lanes: 1 },
  { a: [-780.1, 290.4], b: [-667.5, 272.3], width: 8, sidewalk: 2.5, signalB: false },
  { a: [-667.5, 272.3], b: [-649, 273], width: 6, sidewalk: 1.1, kind: "school", lanes: 1, signalA: false, signalB: false },
  { a: [-18, -865.5], b: [132.4, -828.6], width: 15, curve: [45.8, -779.5], sidewalk: 10 },
  { a: [-18, -865.5], b: [-50.9, -887.2], width: 15, curve: [-39.6, -889.1], sidewalk: 10 },
  { a: [132.4, -828.6], b: [231.2, -903.1], width: 15, curve: [159.5, -838.5], sidewalk: 10 },
  { a: [231.2, -903.1], b: [385.4, -992.4], width: 15, curve: [299.4, -957.9], sidewalk: 10 },
  { a: [77.6, -126.1], b: [70.9, -57.8], width: 25, curve: [73.9, -88], sidewalk: 10, lanes: 6, signalB: false },
  { a: [70.9, -57.8], b: [67.2, 28], width: 25, sidewalk: 10, lanes: 6, signalA: false },
  { a: [-50.9, -887.2], b: [-53.7, -821.8], width: 25, curve: [-51.5, -855.2], sidewalk: 10, lanes: 6 },
  { a: [-633.1, 82.7], b: [-624.4, 58.7], width: 9, curve: [-629.4, 69.6], sidewalk: 7 },
  { a: [-643.6, 135.4], b: [-633.1, 82.7], width: 9, curve: [-641.2, 108.5], sidewalk: 7 },
  { a: [-643.6, 135.4], b: [-545.1, 137], width: 6, curve: [-592, 144], sidewalk: 2.5 },
  { a: [79.1, -199.5], b: [-11.2, -198.5], width: 30, sidewalk: 10, signalA: false },
  { a: [7.4, 301.6], b: [9.6, 218.1], width: 5, sidewalk: 5, lanes: 1 },
  { a: [7.4, 301.6], b: [32, 316.2], width: 30, curve: [20.3, 308.9], sidewalk: 10 },
  { a: [35, 224.9], b: [9.6, 218.1], width: 5, curve: [13.9, 215.7], sidewalk: 5, lanes: 1 },
  { a: [-448.1, 105.5], b: [-400.5, 153.3], width: 22, sidewalk: 6, lanes: 4 },
  { a: [-563.3, -10.2], b: [-547.9, 5.2], width: 30, sidewalk: 15 },
  { a: [-436.1, 470.6], b: [-649.3, 472.4], width: 10, curve: [-601.2, 480.7], sidewalk: 5, kind: "school", signalA: false, signalB: false },
  { a: [-436.1, 470.6], b: [-406.9, 492.9], width: 15, sidewalk: 5 },
  { a: [-650.3, 456.6], b: [-649.3, 472.4], width: 10, sidewalk: 10, kind: "school" },
  { a: [-547.9, 5.2], b: [-565, 4.8], width: 20, sidewalk: 10 },
  { a: [-597.9, 4], b: [-588.2, -16.1], width: 20, sidewalk: 10 },
  { a: [-547.9, 5.2], b: [-448.1, 105.5], width: 22, curve: [-495, 52.3], sidewalk: 6, lanes: 4 },
  { a: [-565, 4.8], b: [-563.3, -10.2], width: 15, sidewalk: 15 },
  { a: [-565, 4.8], b: [-597.9, 4], width: 20, sidewalk: 10, lanes: 4 },
  { a: [-522.7, 170.3], b: [-545.1, 137], width: 9, curve: [-538.6, 155.8], sidewalk: 4 },
  { a: [-565, 4.8], b: [-561.4, 94.7], width: 8, curve: [-572.4, 37.8], sidewalk: 3.5, kind: "school" },
  { a: [-545.1, 137], b: [-561.4, 94.7], width: 8, curve: [-559, 106.7], sidewalk: 3.5, kind: "school" },
  { a: [-54.3, -198.4], b: [-55.3, -169.2], width: 15, sidewalk: 10, lanes: 2 },
  { a: [-11.2, -198.5], b: [-54.3, -198.4], width: 30, sidewalk: 10 },
  { a: [-54.3, -198.4], b: [-191, -196.6], width: 30, sidewalk: 15 },
  { a: [14.7, 59.3], b: [66.3, 62.9], width: 10 },
  { a: [62.5, 81.2], b: [66.3, 62.9], width: 25, sidewalk: 10, lanes: 6, signalA: false },
  { a: [-596, 213.5], b: [-573.8, 202.3], width: 6, curve: [-589.5, 201], sidewalk: 1.1, kind: "school", lanes: 1 },
  { a: [66.3, 62.9], b: [67.2, 28], width: 25, curve: [67.2, 46.1], sidewalk: 10, lanes: 6 },
  { a: [-649.3, 472.4], b: [-663.4, 708.1], width: 10, curve: [-647.9, 504.5], sidewalk: 10, kind: "school" },
  { a: [-588.2, -16.1], b: [-563.3, -10.2], width: 10, curve: [-576.4, -13.5], sidewalk: 10, crosswalkB: true },
  { a: [-588.2, -16.1], b: [-582, -29], width: 20, sidewalk: 10 },
  { a: [-668.2, -34.9], b: [-659.8, -68.9], width: 8, curve: [-670.4, -54.4], sidewalk: 1.2 },
  { a: [-659.8, -68.9], b: [-637.4, -99.5], width: 8, sidewalk: 1.2 },
  { a: [-637.4, -99.5], b: [-573.3, -129.6], width: 8, curve: [-630.3, -109.2], sidewalk: 1.2 },
  { a: [-573.3, -129.6], b: [-574, -52], width: 22, sidewalk: 8.5 },
  { a: [-574, -52], b: [-582, -29], width: 22, sidewalk: 8.5 },
  { a: [796.2, -534.5], b: [867.3, -573.3], width: 20, curve: [822.4, -556], sidewalk: 10, lanes: 4 },
  { a: [-822.1, -368.7], b: [-720.9, -373.9], width: 10, curve: [-785.3, -398.2], sidewalk: 5 },
  { a: [-720.9, -373.9], b: [-675.3, -385.1], width: 10, curve: [-701, -371.6], sidewalk: 5 },
  { a: [-675.3, -385.1], b: [-606.2, -382.3], width: 10, curve: [-661.8, -392.4], sidewalk: 5 },
  { a: [-606.2, -382.3], b: [-641.2, -469], width: 30, curve: [-620.7, -421.8], sidewalk: 10 },
  { a: [-822.1, -368.7], b: [-866.4, -315.8], width: 10, curve: [-866.2, -351.7], sidewalk: 5 },
  { a: [-894.6, -269.5], b: [-866.4, -315.8], width: 10, curve: [-872.6, -285.1], sidewalk: 5 },
  { a: [-921.9, -230.1], b: [-894.6, -269.5], width: 10, curve: [-917.1, -256.3], sidewalk: 5 },
  { a: [-921.9, -230.1], b: [-938.3, -107.6], width: 10, curve: [-938.6, -173.8], sidewalk: 5 },
  { a: [-938.3, -107.6], b: [-954.1, -41.3], width: 10, curve: [-937.6, -63.9], sidewalk: 5 },
  { a: [-954.1, -41.3], b: [-972.5, 27.7], width: 10, curve: [-977.7, -12], sidewalk: 5 },
  { a: [-972.5, 27.7], b: [-975.4, 110.5], width: 10, curve: [-961.6, 82.7], sidewalk: 5 },
  { a: [413.6, 43.9], b: [376.2, -11.2], width: 10, curve: [416.8, 5.6], sidewalk: 10 },
  { a: [480.4, 171.4], b: [521.3, 239.4], width: 10, curve: [500.9, 178.9], sidewalk: 10 },
  { a: [569.6, 352.3], b: [556.6, 288], width: 10, curve: [546, 289.3], sidewalk: 10 },
  { a: [638.9, 300.9], b: [556.6, 288], width: 10, curve: [600.6, 308.5], sidewalk: 10 },
  { a: [569.6, 352.3], b: [587, 433.5], width: 10, curve: [593.5, 403.9], sidewalk: 10 },
  { a: [587, 433.5], b: [605.8, 506.1], width: 10, curve: [577.1, 471.2], sidewalk: 10 },
  { a: [605.8, 506.1], b: [656.3, 546.7], width: 10, curve: [626.9, 541], sidewalk: 10 },
  { a: [638.9, 300.9], b: [752.9, 245.1], width: 10, sidewalk: 10 },
  { a: [895.2, 224.4], b: [827.8, 208.4], width: 10, curve: [828.2, 209.2], sidewalk: 10 },
  { a: [895.2, 224.4], b: [912.8, 235.5], width: 10, sidewalk: 10 },
  { a: [956.8, 263.1], b: [1039.9, 275.8], width: 10, curve: [986, 282], sidewalk: 10 },
  { a: [289.1, 14], b: [265.6, -31.3], width: 10, curve: [293.6, -22.4], sidewalk: 10 },
  { a: [312, 56.6], b: [289.1, 14], width: 10, curve: [288.6, 40.8], sidewalk: 10 },
  { a: [353.7, 123.9], b: [312, 56.6], width: 10, curve: [346.9, 88.6], sidewalk: 10 },
  { a: [146.8, 402.9], b: [232, 420], width: 10, sidewalk: 5 },
  { a: [232, 420], b: [289.6, 446.1], width: 10, sidewalk: 5 },
  { a: [289.6, 446.1], b: [309.1, 492.4], width: 10, curve: [310.3, 456.9], sidewalk: 5 },
  { a: [309.1, 492.4], b: [308.4, 544.9], width: 10, sidewalk: 5 },
  { a: [430.9, 539.8], b: [430.5, 353.6], width: 10, sidewalk: 5 },
  { a: [430.5, 353.6], b: [396.3, 300.4], width: 10, curve: [436.2, 319.2], sidewalk: 5 },
  { a: [396.3, 300.4], b: [370.2, 284.5], width: 10, sidewalk: 5 },
  { a: [370.2, 284.5], b: [369, 253.2], width: 10, curve: [347.2, 281.6], sidewalk: 5 },
  { a: [369, 253.2], b: [374, 186.8], width: 10, curve: [384, 241.9], sidewalk: 5 },
  { a: [374, 186.8], b: [353.7, 123.9], width: 10, sidewalk: 5 },
  { a: [308.4, 544.9], b: [430.9, 539.8], width: 10, sidewalk: 5 },
  { a: [790.3, 293.1], b: [752.9, 245.1], width: 10, sidewalk: 5 },
  { a: [752.9, 245.1], b: [827.8, 208.4], width: 10, sidewalk: 10 },
  { a: [867.6, 318.9], b: [790.3, 293.1], width: 10, curve: [812.1, 325.8], sidewalk: 5 },
  { a: [886.4, 290.6], b: [867.6, 318.9], width: 10, sidewalk: 5 },
  { a: [906.3, 284.8], b: [886.4, 290.6], width: 10, sidewalk: 5 },
  { a: [959.3, 324], b: [906.3, 284.8], width: 10, curve: [940, 285.6], sidewalk: 5 },
  { a: [1013.9, 360.5], b: [959.3, 324], width: 10, curve: [974.7, 359.5], sidewalk: 5 },
  { a: [1013.9, 360.5], b: [1039.9, 275.8], width: 10, curve: [1039.6, 340.2], sidewalk: 5 },
  { a: [1039.9, 275.8], b: [1032.1, 187.7], width: 10, curve: [1040.2, 239], sidewalk: 5 },
  { a: [1032.1, 187.7], b: [985.8, 82.3], width: 10, curve: [1027.4, 120.8], sidewalk: 5 },
  { a: [985.8, 82.3], b: [1000.8, 46], width: 10, curve: [991.5, 62.2], sidewalk: 5 },
  { a: [985.8, 82.3], b: [930, 146.2], width: 10, curve: [941.5, 102.6], sidewalk: 5, lanes: 1 },
  { a: [912.8, 235.5], b: [930, 146.2], width: 10, sidewalk: 5, lanes: 1 },
  { a: [912.8, 235.5], b: [956.8, 263.1], width: 10, sidewalk: 10 },
  { a: [1094, -17.2], b: [1170.7, -45.2], width: 10, curve: [1127.3, -20.8], sidewalk: 5 },
  { a: [1170.7, -45.2], b: [1257.5, -116.7], width: 10, curve: [1227.6, -72.4], sidewalk: 5 },
  { a: [1257.5, -116.7], b: [1361.4, -219.5], width: 10, sidewalk: 5 },
  { a: [1336.9, -823.7], b: [1333.9, -676.2], width: 30, sidewalk: 15 },
  { a: [1361.4, -219.5], b: [1372, -44.1], width: 30, sidewalk: 15 },
  { a: [1066.9, 622.4], b: [1177, 309.4], width: 30, sidewalk: 15 },
  { a: [1177, 309.4], b: [1252.6, 163.8], width: 30, curve: [1199.3, 233.7], sidewalk: 15 },
  { a: [1000.8, 46], b: [1094, -17.2], width: 10, curve: [1029.8, -4.3], sidewalk: 5 },
  { a: [1252.6, 163.8], b: [1372, -44.1], width: 30, curve: [1300.1, 79.8], sidewalk: 15 },
  { a: [919, -590.2], b: [1046.5, -616.6], width: 20, sidewalk: 10, lanes: 4 },
  { a: [1333.9, -676.2], b: [1361.4, -219.5], width: 30, sidewalk: 15 },
  { a: [1411.8, 112.2], b: [1372, -44.1], width: 30, sidewalk: 10 },
  { a: [-6987.8, -9469.6], b: [-6316.1, -9829.6], width: 30, sidewalk: 15 },
  { a: [-7172.2, -9231.8], b: [-7084.5, -9373.8], width: 30, sidewalk: 15 },
  { a: [-6987.8, -9469.6], b: [-7084.5, -9373.8], width: 30, curve: [-7029.1, -9436.9], sidewalk: 15 },
  { a: [-7338.7, -9098.5], b: [-7699.9, -8954.3], width: 30, sidewalk: 15 },
  { a: [-7338.7, -9098.5], b: [-7314.6, -9110.5], width: 30, sidewalk: 15 },
  { a: [-6048.6, -9923.5], b: [-4496.4, -9912.7], width: 30, sidewalk: 15 },
  { a: [-6316.1, -9829.6], b: [-6048.6, -9923.5], width: 30, curve: [-6170.3, -9920.1], sidewalk: 15 },
  { a: [-4224.2, -9820.7], b: [-3921.2, -9633.5], width: 25, sidewalk: 10 },
  { a: [-4224.2, -9820.7], b: [-4496.4, -9912.7], width: 30, curve: [-4352.8, -9906.1], sidewalk: 15 },
  { a: [867.3, -573.3], b: [867.3, -573.3], width: 6 },
  { a: [867.3, -573.3], b: [919, -590.2], width: 20, curve: [890.6, -582.3], sidewalk: 10, lanes: 4 },
  { a: [-54.1, -1005.7], b: [-14, -1200.6], width: 25, curve: [-58.6, -1112], sidewalk: 10, lanes: 6 },
  { a: [-14, -1200.6], b: [-9.1, -1400.4], width: 25, curve: [25.7, -1315.9], sidewalk: 10, lanes: 6 },
  { a: [-9.1, -1400.4], b: [3, -1579.2], width: 25, curve: [-41.1, -1501.9], sidewalk: 10, lanes: 6 },
  { a: [3, -1579.2], b: [-26.1, -1725.6], width: 25, curve: [31.7, -1655.2], sidewalk: 10, lanes: 6 },
  { a: [-26.1, -1725.6], b: [-82.7, -1846.1], width: 25, sidewalk: 10, lanes: 6 },
  { a: [-82.7, -1846.1], b: [-98.5, -2317.7], width: 25, sidewalk: 15 },
  { a: [251.4, -1826.7], b: [-82.7, -1846.1], width: 25, sidewalk: 15 },
  { a: [251.4, -1826.7], b: [434.2, -1800], width: 25, curve: [346, -1828.7], sidewalk: 15 },
  { a: [434.2, -1800], b: [804.3, -1668], width: 25, curve: [631.3, -1750.5], sidewalk: 15 },
  { a: [1003.6, -1557.3], b: [1267.3, -1397.1], width: 25, curve: [1155, -1473.6], sidewalk: 15 },
  { a: [807.9, -2132.4], b: [804.3, -1668], width: 20, sidewalk: 10 },
  { a: [804.3, -1668], b: [1003.6, -1557.3], width: 25, curve: [908.3, -1618.6], sidewalk: 15 },
  { a: [807.9, -2132.4], b: [827.8, -2441.3], width: 20, sidewalk: 10, lanes: 6 },
  { a: [1336.9, -823.7], b: [1413.7, -1006.5], width: 30, curve: [1340.5, -928], sidewalk: 15 },
  { a: [1413.7, -1006.5], b: [1544.8, -1147.2], width: 30, sidewalk: 15 },
  { a: [1544.8, -1147.2], b: [1870, -1174.7], width: 30, sidewalk: 15 },
  { a: [1870, -1174.7], b: [1854.3, -1271.3], width: 15, sidewalk: 5 },
  { a: [1854.3, -1271.3], b: [1837.7, -1318.9], width: 15 },
  { a: [1837.7, -1318.9], b: [1820.9, -1422.8], width: 15 },
  { a: [1606.2, -1328.4], b: [1544.8, -1147.2], width: 30, sidewalk: 15, lanes: 6 },
  { a: [1606.2, -1328.4], b: [1653.2, -1630.1], width: 25, sidewalk: 15, lanes: 6 },
  { a: [1653.2, -1630.1], b: [1695.2, -2007.1], width: 25, sidewalk: 15, lanes: 6 },
  { a: [1695.2, -2007.1], b: [1894.2, -2930], width: 25, sidewalk: 15, lanes: 6 },
  { a: [1894.2, -2930], b: [1897, -2993.9], width: 25, sidewalk: 15, lanes: 6 },
  { a: [1271.4, -2765.8], b: [1423.4, -2904.9], width: 15, sidewalk: 10 },
  { a: [1423.4, -2904.9], b: [1633.7, -3010.9], width: 15, curve: [1501.1, -2974.9], sidewalk: 10 },
  { a: [1633.7, -3010.9], b: [1713.8, -3027.1], width: 15, sidewalk: 10 },
  { a: [1713.8, -3027.1], b: [1894.2, -2930], width: 15, curve: [1835.6, -3046.5], sidewalk: 10 },
  { a: [1271.4, -2765.8], b: [975.3, -2611.3], width: 15, curve: [1149.2, -2648.9], sidewalk: 10 },
  { a: [975.3, -2611.3], b: [838.9, -2613.2], width: 15, curve: [863.4, -2602.2], sidewalk: 10 },
  { a: [839.9, -2629.4], b: [844.2, -2696.7], width: 20, sidewalk: 10, lanes: 6 },
  { a: [838.9, -2613.2], b: [839.9, -2629.4], width: 20, sidewalk: 10, lanes: 6 },
  { a: [838.9, -2613.2], b: [687.3, -2650.1], width: 15, curve: [763.7, -2618.4], sidewalk: 10 },
  { a: [687.3, -2650.1], b: [667.1, -2657.3], width: 6 },
  { a: [-117.4, -2884.8], b: [299.1, -2722.9], width: 15, sidewalk: 10 },
  { a: [-117.4, -2884.8], b: [-119.1, -2935.7], width: 25, sidewalk: 15 },
  { a: [667.1, -2657.3], b: [646.1, -2604], width: 15, sidewalk: 10 },
  { a: [667.1, -2657.3], b: [310.7, -2783.5], width: 15, sidewalk: 10 },
  { a: [299.1, -2722.9], b: [646.1, -2604], width: 15, sidewalk: 10 },
  { a: [646.1, -2604], b: [835.7, -2564.3], width: 15, curve: [745.4, -2560.8], sidewalk: 10 },
  { a: [835.7, -2564.3], b: [838.9, -2613.2], width: 20, sidewalk: 10, lanes: 6 },
  { a: [807.9, -2132.4], b: [219.7, -2252.6], width: 25, sidewalk: 10, lanes: 6 },
  { a: [-98.5, -2317.7], b: [-117.4, -2884.8], width: 25, sidewalk: 15 },
  { a: [-82.7, -1846.1], b: [-332.7, -1905.1], width: 25, sidewalk: 15 },
  { a: [-332.7, -1905.1], b: [-627.9, -1931.8], width: 25, curve: [-476.2, -1942], sidewalk: 15 },
  { a: [-627.9, -1931.8], b: [-1011, -1890.5], width: 25, curve: [-778.9, -1924.5], sidewalk: 15 },
  { a: [-1209.5, -1495.8], b: [-1142, -1665.9], width: 25, curve: [-1166.4, -1587.5], sidewalk: 10 },
  { a: [-1209.5, -1495.8], b: [-1439.4, -994], width: 25, sidewalk: 15 },
  { a: [-1439.4, -994], b: [-1358.1, -956.1], width: 25, sidewalk: 15 },
  { a: [-1439.4, -994], b: [-1875, -43.3], width: 25, sidewalk: 15 },
  { a: [-1637.4, -1798.4], b: [-1110.8, -1875.2], width: 25, sidewalk: 15 },
  { a: [-2267.5, -1985.2], b: [-1932.6, -1858.2], width: 20, sidewalk: 10 },
  { a: [-1932.6, -1858.2], b: [-1637.4, -1798.4], width: 20, curve: [-1798.8, -1794.3], sidewalk: 10 },
  { a: [-2347.6, -1668.1], b: [-1637.4, -1798.4], width: 20, curve: [-1871.2, -1771.3], sidewalk: 10 },
  { a: [-2267.5, -1985.2], b: [-2347.6, -1668.1], width: 25, sidewalk: 10 },
  { a: [807.9, -2132.4], b: [1441.4, -2042.9], width: 25, sidewalk: 10, lanes: 6 },
  { a: [219.7, -2252.6], b: [221.4, -2409.9], width: 15, sidewalk: 10 },
  { a: [219.7, -2252.6], b: [-98.5, -2317.7], width: 25, sidewalk: 10, lanes: 6 },
  { a: [221.4, -2409.9], b: [259.4, -2595.1], width: 15, sidewalk: 10 },
  { a: [259.4, -2595.1], b: [299.1, -2722.9], width: 15, sidewalk: 10 },
  { a: [299.1, -2722.9], b: [310.7, -2783.5], width: 15, sidewalk: 10 },
  { a: [310.7, -2783.5], b: [-119.1, -2935.7], width: 15, sidewalk: 10 },
  { a: [2062.3, -1065.3], b: [2002.6, -1428.7], width: 15 },
  { a: [2002.6, -1428.7], b: [1972.7, -1546], width: 15, curve: [2004.6, -1483.3] },
  { a: [1972.7, -1546], b: [1954.1, -1840.4], width: 15, curve: [1899.4, -1694.8], sidewalk: 10 },
  { a: [1954.1, -1840.4], b: [2178.9, -1846], width: 15, sidewalk: 10 },
  { a: [1695.2, -2007.1], b: [1988.9, -1962.1], width: 25, sidewalk: 10, lanes: 6 },
  { a: [1954.1, -1840.4], b: [1988.9, -1962.1], width: 15, sidewalk: 10 },
  { a: [1988.9, -1962.1], b: [2190.2, -1931.3], width: 25, sidewalk: 10, lanes: 6 },
  { a: [2178.9, -1846], b: [2190.2, -1931.3], width: 15, sidewalk: 10 },
  { a: [2178.9, -1846], b: [2413.5, -1851.8], width: 15, sidewalk: 10 },
  { a: [2190.2, -1931.3], b: [2414.3, -1897], width: 25, sidewalk: 10, lanes: 6 },
  { a: [2414.3, -1897], b: [2974.8, -2342.1], width: 20, curve: [2410.3, -1870.2], sidewalk: 10, lanes: 6 },
  { a: [2974.8, -2342.1], b: [2692.6, -2690.6], width: 25, curve: [2913.8, -2589.8], sidewalk: 10 },
  { a: [2974.8, -2342.1], b: [3274.4, -2592.5], width: 20, curve: [3128.7, -2477.5], sidewalk: 10, railing: true, lanes: 6, bridge: true },
  { a: [2692.6, -2690.6], b: [2483.1, -2825.7], width: 25, sidewalk: 10 },
  { a: [1897, -2993.9], b: [2250.1, -2969.6], width: 15, sidewalk: 10 },
  { a: [1897, -2993.9], b: [1972.7, -4714.4], width: 25, sidewalk: 15, lanes: 6 },
  { a: [2250.1, -2969.6], b: [2483.1, -2825.7], width: 15, curve: [2390.9, -2954.3], sidewalk: 10 },
  { a: [-7293.4, -9082.3], b: [-7314.6, -9110.5], width: 10, sidewalk: 5 },
  { a: [-7314.6, -9110.5], b: [-7255.5, -9148.3], width: 30, curve: [-7283.2, -9127.2], sidewalk: 15 },
  { a: [-7230.9, -9111.5], b: [-7255.5, -9148.3], width: 10, sidewalk: 5 },
  { a: [-7255.5, -9148.3], b: [-7172.2, -9231.8], width: 30, curve: [-7208.8, -9183.8], sidewalk: 15 },
  { a: [79.2, -252.4], b: [79.1, -199.5], width: 25, sidewalk: 10, lanes: 6 },
  { a: [61.6, -482.5], b: [44.0, -527.5], width: 25, curve: [54.1, -506.3], sidewalk: 10, lanes: 6 },
  { a: [29.7, -554.8], b: [-17.5, -620.2], width: 25, curve: [10, -589.1], sidewalk: 10, lanes: 6 },
  { a: [44.0, -527.5], b: [29.7, -554.8], width: 25, curve: [37.5, -541.4], sidewalk: 10, lanes: 6 },
  { a: [827.8, -2441.3], b: [977.5, -2478.7], width: 5, sidewalk: 10 },
  { a: [827.8, -2441.3], b: [835.7, -2564.3], width: 20, sidewalk: 10, lanes: 6 },
  { a: [1111.6, -2545.7], b: [971.2, -2515], width: 5, sidewalk: 10 },
  { a: [977.5, -2478.7], b: [971.2, -2515], width: 5, sidewalk: 10 },
  { a: [971.2, -2515], b: [888.3, -2496.9], width: 5, sidewalk: 10 },
  { a: [977.5, -2478.7], b: [987.4, -2420.3], width: 5, sidewalk: 10 },
  { a: [868.2, -2389.8], b: [987.4, -2420.3], width: 5, sidewalk: 10 },
  { a: [987.4, -2420.3], b: [1116.2, -2453.3], width: 6 },
  { a: [868.2, -2389.8], b: [860, -2370.6], width: 5, curve: [862.5, -2383.2], sidewalk: 10 },
  { a: [860, -2370.6], b: [853.2, -2319.6], width: 5, sidewalk: 10 },
  { a: [853.2, -2319.6], b: [1115.5, -2376.5], width: 5, sidewalk: 10 },
  { a: [1115.5, -2376.5], b: [1109.9, -2417.2], width: 5, sidewalk: 10 },
  { a: [1109.9, -2417.2], b: [992.1, -2392.3], width: 5, sidewalk: 10 },
  { a: [987.4, -2420.3], b: [992.1, -2392.3], width: 5, sidewalk: 10 },
  { a: [992.1, -2392.3], b: [888, -2370.3], width: 5, sidewalk: 10 },
  { a: [1111.6, -2545.7], b: [1130.4, -2456.9], width: 5, sidewalk: 10 },
  { a: [1116.2, -2453.3], b: [1124.2, -2418.8], width: 5, sidewalk: 10 },
  { a: [1116.2, -2453.3], b: [1130.4, -2456.9], width: 6 },
  { a: [1109.9, -2417.2], b: [1124.2, -2418.8], width: 5, sidewalk: 10 },
  { a: [1124.2, -2418.8], b: [1147.3, -2413.6], width: 5, sidewalk: 10 },
  { a: [1147.3, -2413.6], b: [1228.4, -2432.8], width: 5, sidewalk: 10 },
  { a: [1228.4, -2432.8], b: [1204.9, -2520.3], width: 5, sidewalk: 10 },
  { a: [1111.6, -2545.7], b: [1136.9, -2578.2], width: 5, sidewalk: 10 },
  { a: [1136.9, -2578.2], b: [1165.2, -2547.6], width: 5, sidewalk: 10 },
  { a: [1165.2, -2547.6], b: [1240.7, -2533], width: 5, curve: [1208.9, -2571.9], sidewalk: 10 },
  { a: [1204.9, -2520.3], b: [1240.7, -2533], width: 5, sidewalk: 10 },
  { a: [1240.7, -2533], b: [1260.9, -2484.5], width: 5, sidewalk: 10 },
  { a: [1260.9, -2484.5], b: [1274.9, -2448.4], width: 5, sidewalk: 10 },
  { a: [1228.4, -2432.8], b: [1274.9, -2448.4], width: 5, sidewalk: 10 },
  { a: [-663.4, 708.1], b: [-638.5, 748.4], width: 10, curve: [-663.5, 726.8], sidewalk: 10 },
  { a: [-638.5, 748.4], b: [-621.6, 811.9], width: 10, curve: [-615.2, 765], sidewalk: 10 },
  { a: [-621.6, 811.9], b: [-641.4, 1075.6], width: 10, sidewalk: 10 },
  { a: [-869.5, 1076], b: [-641.4, 1075.6], width: 20, sidewalk: 10 },
  { a: [-869.5, 1076], b: [-1212.5, 969.7], width: 20, curve: [-1060.4, 1078.6], sidewalk: 10 },
  { a: [-1212.5, 969.7], b: [-1037.7, 1651.4], width: 50, curve: [-1051.3, 1280.3], sidewalk: 20 },
  { a: [-1037.7, 1651.4], b: [-1038.1, 1666.8], width: 50, sidewalk: 20 },
  { a: [50.8, 4033.8], b: [418.7, 4522.2], width: 50, curve: [200, 4313.5], sidewalk: 20 },
  { a: [418.7, 4522.2], b: [572.7, 4755.7], width: 50, curve: [531.6, 4595.8], sidewalk: 20 },
  { a: [586, 5143], b: [583.3, 5272.8], width: 50, sidewalk: 20 },
  { a: [582, 5288.8], b: [539.1, 6038], width: 30, sidewalk: 15 },
  { a: [1066.9, 622.4], b: [844.4, 822.4], width: 30, curve: [1020.7, 729.4], sidewalk: 15 },
  { a: [844.4, 822.4], b: [493.5, 1060.8], width: 30, sidewalk: 15 },
  { a: [493.5, 1060.8], b: [308.5, 1135.3], width: 30, curve: [398.7, 1136], sidewalk: 15 },
  { a: [177.7, 545], b: [228.9, 713.3], width: 25, curve: [187, 619.4], sidewalk: 10, lanes: 6 },
  { a: [228.9, 713.3], b: [250.4, 879.6], width: 25, curve: [258.3, 785.6], sidewalk: 10, lanes: 6 },
  { a: [250.4, 879.6], b: [210.2, 1128.9], width: 25, curve: [240.4, 1004.6], sidewalk: 10, lanes: 6 },
  { a: [308.5, 1135.3], b: [210.2, 1128.9], width: 30, sidewalk: 15 },
  { a: [210.2, 1128.9], b: [131, 1373.7], width: 25, curve: [180.4, 1251.7], sidewalk: 10, lanes: 6 },
  { a: [210.2, 1128.9], b: [-344.9, 1092.7], width: 30, sidewalk: 15 },
  { a: [-641.4, 1075.6], b: [-344.9, 1092.7], width: 20, sidewalk: 10 },
  { a: [-344.9, 1092.7], b: [-708.4, 1354.1], width: 25, sidewalk: 10 },
  { a: [-708.4, 1354.1], b: [-918.8, 1565.3], width: 25, curve: [-813.1, 1424.6], sidewalk: 10 },
  { a: [-918.8, 1565.3], b: [-1038.1, 1666.8], width: 25, sidewalk: 10 },
  { a: [-1038.1, 1666.8], b: [-1211, 1814], width: 25, sidewalk: 10 },
  { a: [-1211, 1814], b: [-1473.9, 1940.3], width: 25, curve: [-1343.3, 1901.5], sidewalk: 10 },
  { a: [-1473.9, 1940.3], b: [-1683.8, 2111.6], width: 25, curve: [-1585.9, 1988.9], sidewalk: 10 },
  { a: [-1683.8, 2111.6], b: [-1796, 2396.7], width: 25, curve: [-1816.8, 2249.3], sidewalk: 10 },
  { a: [-1796, 2396.7], b: [-1623.7, 2846.7], width: 25, sidewalk: 10 },
  { a: [-1700.5, 3129.1], b: [-1623.7, 2846.7], width: 25, curve: [-1562.7, 3011.4], sidewalk: 10 },
  { a: [131, 1373.7], b: [-4.9, 1738.4], width: 25, sidewalk: 10, lanes: 6 },
  { a: [1411.8, 112.2], b: [1426.4, 170], width: 30, sidewalk: 10 },
  { a: [1426.4, 170], b: [1437.8, 215], width: 30, sidewalk: 10 },
  { a: [1437.8, 215], b: [1548.1, 650], width: 30, sidewalk: 4, elevA: 0, elevB: 20, railGap: "R:382.4-388.2" }, // 응봉교: 응봉역 선로 위를 넘는다(railGap = 2번 출구로 드나드는 난간 틈)
  { a: [1548.1, 650], b: [1672.5, 1141.2], width: 30, sidewalk: 4, elevA: 20, elevB: 0 }, // 응봉교
  { a: [1426.4, 170], b: [1400, 222], width: 10, curve: [1385, 181], sidewalk: 3 }, // 고산자로 옆길 → 응봉역 서쪽 길
  { a: [1400, 222], b: [1437.5, 375], width: 10, sidewalk: 3 },
  { a: [1437.5, 375], b: [1475, 528], width: 10, sidewalk: 3 },
  { a: [1475, 528], b: [1477.8, 547.9], width: 10, sidewalk: 0, townGate: true }, // 응봉역 서쪽 길 북쪽 끝
  { a: [1672.5, 1141.2], b: [1700.4, 1515.1], width: 30, curve: [1731.3, 1304.1], sidewalk: 10 },
  { a: [1700.4, 1515.1], b: [1324.9, 4405.3], width: 30, sidewalk: 10, railing: true, bridge: true },
  { a: [1870, -1174.7], b: [1882.1, -1121.9], width: 15 },
  { a: [1882.1, -1121.9], b: [1908, -1078.7], width: 15 },
  { a: [1908, -1078.7], b: [1923.3, -1042.7], width: 15 },
  { a: [1923.3, -1042.7], b: [1936.6, -960.7], width: 15 },
  { a: [-886.2, 5680.9], b: [572.7, 4755.7], width: 25, sidewalk: 10 },
  { a: [572.7, 4755.7], b: [586, 5143], width: 50, curve: [612.6, 4909.4], sidewalk: 20 },
  { a: [572.7, 4755.7], b: [861.6, 4565.3], width: 25, sidewalk: 10 },
  { a: [861.6, 4565.3], b: [1324.9, 4405.3], width: 25, curve: [974.1, 4441], sidewalk: 10 },
  { a: [-1115.7, 5329.6], b: [-1672.8, 4580.6], width: 64, lanes: 12, sidewalk: 4.5, railing: true, swStyle: "red", girder: "green", bridge: true, elevB: 27.3 }, // 한남대교
  { a: [-1672.8, 4580.6], b: [-1765.3, 4456.2], width: 73, lanes: 12, girder: "green", bridge: true, elevA: 27.3, elevB: 29.1, noWall: "LR" }, // 한남대교(강변북로 램프가 붙는 자리)
  { a: [-1765.3, 4456.2], b: [-1822.0, 4380.0], width: 73, lanes: 12, girder: "green", bridge: true, elevA: 29.1, elevB: 23.8 }, // 한남대교 북단
  { a: [-1700.5, 3129.1], b: [-1776.6, 3297.3], width: 25, curve: [-1772.8, 3203.4], sidewalk: 10 },
  { a: [-1776.6, 3297.3], b: [-1954.6, 3484.4], width: 25, curve: [-1823.7, 3431.4], sidewalk: 10 },
  { a: [-1954.6, 3484.4], b: [-2278, 3668.5], width: 25, sidewalk: 10 },
  { a: [-2278, 3668.5], b: [-2577.5, 3179.5], width: 35, curve: [-2530, 2379.1], sidewalk: 15 },
  { a: [-1115.7, 5329.6], b: [-886.2, 5680.9], width: 35, sidewalk: 15 },
  { a: [-886.2, 5680.9], b: [-725.8, 6229.9], width: 35, sidewalk: 15 },
  { a: [-725.8, 6229.9], b: [-636.8, 6669.6], width: 35, sidewalk: 10 },
  { a: [-636.8, 6669.6], b: [-491.8, 7246.8], width: 35, sidewalk: 10 },
  { a: [-491.8, 7246.8], b: [-385, 7533.3], width: 35, sidewalk: 10 },
  { a: [-385, 7533.3], b: [45.6, 8684.2], width: 35, sidewalk: 10 },
  { a: [45.6, 8684.2], b: [484.2, 9808.9], width: 35, sidewalk: 10 },
  { a: [484.2, 9808.9], b: [578.8, 10074.2], width: 35, sidewalk: 10 },
  { a: [-1724, 8039.2], b: [-385, 7533.3], width: 35, sidewalk: 10 },
  { a: [-385, 7533.3], b: [916.1, 7029.6], width: 35, sidewalk: 10 },
  { a: [916.1, 7029.6], b: [1350.7, 8192.9], width: 25, sidewalk: 10 },
  { a: [916.1, 7029.6], b: [2362.8, 6469.5], width: 35, sidewalk: 10 },
  { a: [45.6, 8684.2], b: [1350.7, 8192.9], width: 25, sidewalk: 10 },
  { a: [1350.7, 8192.9], b: [2051.2, 10067.9], width: 25, sidewalk: 10 },
  { a: [1350.7, 8192.9], b: [4028.5, 7184.9], width: 25, sidewalk: 10 },
  { a: [1046.5, -616.6], b: [1039.4, -720.2], width: 10, sidewalk: 5, lanes: 1 },
  { a: [1046.5, -616.6], b: [1333.9, -676.2], width: 20, sidewalk: 10, lanes: 4 },
  { a: [1039.4, -720.2], b: [1011.1, -792.1], width: 10, sidewalk: 5, lanes: 1 },
  { a: [837.4, -845], b: [954, -937], width: 10, curve: [882.8, -911.9], sidewalk: 5, lanes: 1 },
  { a: [1035.9, -968.1], b: [954, -937], width: 10, sidewalk: 5, lanes: 1 },
  { a: [1035.9, -968.1], b: [1164.6, -832.9], width: 10, sidewalk: 5, lanes: 1 },
  { a: [1035.9, -968.1], b: [1110.7, -1049.9], width: 10, sidewalk: 5, lanes: 1 },
  { a: [986.9, -853.5], b: [870.5, -812.3], width: 10, sidewalk: 5, lanes: 1 },
  { a: [986.9, -853.5], b: [954, -937], width: 10, sidewalk: 5, lanes: 1 },
  { a: [1011.1, -792.1], b: [901.5, -751], width: 10, sidewalk: 5, lanes: 1 },
  { a: [1011.1, -792.1], b: [986.9, -853.5], width: 10, sidewalk: 5, lanes: 1 },
  { a: [837.4, -845], b: [870.5, -812.3], width: 10, sidewalk: 5, lanes: 1 },
  { a: [870.5, -812.3], b: [901.5, -751], width: 10, sidewalk: 5, lanes: 1 },
  { a: [919, -590.2], b: [901.5, -751], width: 10, curve: [846.9, -663.6], sidewalk: 5, lanes: 1 },
  { a: [1441.4, -2042.9], b: [1373.1, -1551.9], width: 10, sidewalk: 5 },
  { a: [1441.4, -2042.9], b: [1695.2, -2007.1], width: 25, sidewalk: 10, lanes: 6 },
  { a: [1373.1, -1551.9], b: [1331.1, -1484.7], width: 10, curve: [1358.6, -1512.4], sidewalk: 5 },
  { a: [1331.1, -1484.7], b: [1267.3, -1397.1], width: 10, sidewalk: 5 },
  { a: [1267.3, -1397.1], b: [1544.8, -1147.2], width: 25, curve: [1468.3, -1260.5], sidewalk: 15 },
  { a: [3274.4, -2592.5], b: [3395.1, -2673.9], width: 20, sidewalk: 10, lanes: 4 },
  { a: [-2267.5, -1985.2], b: [-2004.2, -2461.6], width: 30, sidewalk: 10 },
  { a: [-2004.2, -2461.6], b: [-2010, -2617.6], width: 30, sidewalk: 10 },
  { a: [-2011.9, -2670.5], b: [-2094.9, -2908.7], width: 30, curve: [-2022.7, -2804.9], sidewalk: 10 },
  { a: [-2094.9, -2908.7], b: [-2584.8, -3569.2], width: 20, sidewalk: 10 },
  { a: [-2347.6, -1668.1], b: [-2983.3, -1483.8], width: 30, sidewalk: 10 },
  { a: [-1279.9, -919.6], b: [-1083.3, -1375.8], width: 15, sidewalk: 10 },
  { a: [-1279.9, -919.6], b: [-1129.4, -849.5], width: 25, sidewalk: 15 },
  { a: [-1358.1, -956.1], b: [-1139.5, -1429.3], width: 15, sidewalk: 10 },
  { a: [-1358.1, -956.1], b: [-1279.9, -919.6], width: 25, sidewalk: 15 },
  { a: [-1209.5, -1495.8], b: [-1139.5, -1429.3], width: 20, sidewalk: 10 },
  { a: [-1083.3, -1375.8], b: [-572.1, -889.7], width: 20, sidewalk: 10 },
  { a: [-1139.5, -1429.3], b: [-1044.7, -1634.7], width: 15, sidewalk: 10 },
  { a: [-1139.5, -1429.3], b: [-1083.3, -1375.8], width: 20, sidewalk: 10 },
  { a: [-1083.3, -1375.8], b: [-973.8, -1612], width: 15, sidewalk: 10 },
  { a: [-1023.6, -1794.7], b: [-622.9, -1657.2], width: 15, sidewalk: 10 },
  { a: [-1023.6, -1794.7], b: [-1044.7, -1634.7], width: 15, sidewalk: 10 },
  { a: [-1023.6, -1794.7], b: [-1011, -1890.5], width: 15, sidewalk: 10 },
  { a: [-1011, -1890.5], b: [-1110.8, -1875.2], width: 25, curve: [-1059.1, -1883.4], sidewalk: 15 },
  { a: [-1142, -1665.9], b: [-1044.7, -1634.7], width: 15, sidewalk: 10 },
  { a: [-1044.7, -1634.7], b: [-973.8, -1612], width: 15, sidewalk: 10 },
  { a: [-973.8, -1612], b: [-684, -1519.3], width: 15, sidewalk: 10 },
  { a: [-1142, -1665.9], b: [-1110.8, -1875.2], width: 25, curve: [-1104.4, -1786.3], sidewalk: 10 },
  { a: [-572.1, -889.7], b: [-553.4, -754.5], width: 15, curve: [-460.3, -776.4], sidewalk: 10 },
  { a: [-553.4, -754.5], b: [-614.7, -713.7], width: 15, curve: [-623.7, -778.5], sidewalk: 10 },
  { a: [-614.7, -713.7], b: [-714.7, -614.3], width: 15, curve: [-602.1, -614.5], sidewalk: 10 },
  { a: [-714.7, -614.3], b: [-727, -833.4], width: 30, curve: [-745, -716.1], sidewalk: 5 },
  { a: [-2010, -2617.6], b: [-1389.2, -2618.6], width: 15, sidewalk: 5 },
  { a: [-2010, -2617.6], b: [-2011.9, -2670.5], width: 30, sidewalk: 10 },
  { a: [-1389.2, -2618.6], b: [-1150, -2623.6], width: 15, sidewalk: 5 },
  { a: [-1150, -2623.6], b: [-913.1, -2708.6], width: 15, curve: [-1021.1, -2645.1], sidewalk: 5 },
  { a: [-913.1, -2708.6], b: [-708.7, -2843.7], width: 15, sidewalk: 5 },
  { a: [-646.4, -2884.9], b: [-293.2, -2985.9], width: 15, curve: [-462.4, -2997.9], sidewalk: 5 },
  { a: [-293.2, -2985.9], b: [-119.1, -2935.7], width: 15, curve: [-197.2, -2972.5], sidewalk: 5 },
  { a: [-2011.9, -2670.5], b: [-1608.8, -2674], width: 15, sidewalk: 5 },
  { a: [-1608.8, -2674], b: [-1152.7, -2684.4], width: 15, sidewalk: 5 },
  { a: [-1152.7, -2684.4], b: [-903.4, -2789.6], width: 15, curve: [-1015.4, -2712.5], sidewalk: 5 },
  { a: [-903.4, -2789.6], b: [-745.1, -2896.7], width: 15, sidewalk: 5 },
  { a: [-745.1, -2896.7], b: [-654.9, -2961], width: 15, sidewalk: 5 },
  { a: [-654.9, -2961], b: [-315.8, -3061.5], width: 15, curve: [-466.6, -3074.2], sidewalk: 5 },
  { a: [-315.8, -3061.5], b: [-117.6, -3023], width: 15, curve: [-209.2, -3054.5], sidewalk: 5 },
  { a: [-117.6, -3023], b: [338.7, -2864.9], width: 15, sidewalk: 5 },
  { a: [657.8, -2754.4], b: [844.2, -2696.7], width: 15, curve: [801.4, -2697.7], sidewalk: 5 },
  { a: [844.2, -2696.7], b: [887.9, -3374.9], width: 20, sidewalk: 10, lanes: 6 },
  { a: [310.7, -2783.5], b: [338.7, -2864.9], width: 15, sidewalk: 10 },
  { a: [338.7, -2864.9], b: [657.8, -2754.4], width: 15, sidewalk: 5 },
  { a: [338.7, -2864.9], b: [356.3, -2915.9], width: 15, sidewalk: 10 },
  { a: [-119.1, -2935.7], b: [-125.1, -3206.2], width: 25, sidewalk: 15 },
  { a: [-708.7, -2843.7], b: [-745.1, -2896.7], width: 15, sidewalk: 5 },
  { a: [-708.7, -2843.7], b: [-646.4, -2884.9], width: 15, sidewalk: 5 },
  { a: [-1150, -2623.6], b: [-1152.7, -2684.4], width: 30, sidewalk: 10 },
  { a: [-1150, -2623.6], b: [-1142.5, -2340], width: 30, sidewalk: 10 },
  { a: [-1142.5, -2340], b: [-1110.8, -1875.2], width: 30, curve: [-1112, -2112.6], sidewalk: 10 },
  { a: [-2094.9, -2908.7], b: [-2273.3, -2872.7], width: 25, curve: [-2168.5, -2875.2], sidewalk: 10 },
  { a: [-2273.3, -2872.7], b: [-3082.4, -2849.4], width: 25, sidewalk: 10 },
  { a: [-3082.4, -2849.4], b: [-4014.6, -2778.5], width: 25, sidewalk: 10 },
  { a: [-4014.6, -2778.5], b: [-5044.7, -2709.6], width: 25, sidewalk: 10 },
  { a: [-5044.7, -2709.6], b: [-5692.4, -2704.4], width: 25, sidewalk: 10 },
  { a: [-7127.2, -2692.8], b: [-7327.6, -2622.9], width: 25, curve: [-7230.2, -2701.6], sidewalk: 15 },
  { a: [-7327.6, -2622.9], b: [-7511.2, -2458.8], width: 25, sidewalk: 15 },
  { a: [-7511.2, -2458.8], b: [-7702.3, -2250.9], width: 25, curve: [-7589.1, -2389.4], sidewalk: 15 },
  { a: [-6497, -2697.9], b: [-6490.2, -2933.8], width: 25, curve: [-6491.9, -2816.4], sidewalk: 15 },
  { a: [-6497, -2697.9], b: [-6603.3, -2697], width: 25, sidewalk: 15 },
  { a: [-6501.7, -3481.4], b: [-6636.6, -3618], width: 25, curve: [-6538.1, -3568.3], sidewalk: 15, signalB: false },
  { a: [-6732.9, -3653.9], b: [-6894.6, -3670.7], width: 25, sidewalk: 15 },
  { a: [-7369.5, -3720.1], b: [-7703.3, -3588.6], width: 25, curve: [-7596.1, -3735.4], sidewalk: 15 },
  { a: [-6501.7, -3481.4], b: [-6314.3, -3662.3], width: 25, curve: [-6517, -3622.2], sidewalk: 15 },
  { a: [-6314.3, -3662.3], b: [-6171.7, -3695.5], width: 25, curve: [-6244.6, -3687.2], sidewalk: 15 },
  { a: [-5887.4, -3667.8], b: [-5692, -3643.2], width: 25, curve: [-5797.8, -3625.1], sidewalk: 15 },
  { a: [-5692.4, -2704.4], b: [-5700, -3316.4], width: 20, curve: [-5685.1, -3025.8], sidewalk: 15 },
  { a: [-5692.4, -2704.4], b: [-6290.6, -2699.6], width: 25, sidewalk: 15 },
  { a: [-5700, -3316.4], b: [-5692, -3643.2], width: 20, curve: [-5713.3, -3499.8], sidewalk: 15 },
  { a: [-5692, -3643.2], b: [-5499.6, -3718.2], width: 25, curve: [-5601.7, -3658.5], sidewalk: 10 },
  { a: [-5499.6, -3718.2], b: [-5156.5, -3921.4], width: 25, sidewalk: 10 },
  { a: [-5156.5, -3921.4], b: [-4941.2, -3954], width: 25, curve: [-5040.5, -3961], sidewalk: 10 },
  { a: [-4941.2, -3954], b: [-4719.3, -3948.4], width: 25, sidewalk: 10 },
  { a: [-1875, -43.3], b: [-2051.1, -340.7], width: 20, sidewalk: 10 },
  { a: [-1875, -43.3], b: [-1957.7, 137.3], width: 25, sidewalk: 15 },
  { a: [-2051.1, -340.7], b: [-2103.7, -460], width: 20, sidewalk: 10 },
  { a: [-2103.7, -460], b: [-2287.7, -664.2], width: 20, curve: [-2177.6, -584.3], sidewalk: 10 },
  { a: [-2287.7, -664.2], b: [-2550.6, -781.5], width: 20, curve: [-2399, -763.3], sidewalk: 10 },
  { a: [-2550.6, -781.5], b: [-2795.3, -763.3], width: 20, sidewalk: 10 },
  { a: [-2795.3, -763.3], b: [-2947, -927.1], width: 20, curve: [-2950, -746.1], sidewalk: 10 },
  { a: [-2947, -927.1], b: [-2983.3, -1483.8], width: 20, sidewalk: 10 },
  { a: [-2983.3, -1483.8], b: [-4258.2, -1114.3], width: 30, sidewalk: 10 },
  { a: [-2983.3, -1483.8], b: [-2998.2, -1739.9], width: 20, sidewalk: 10 },
  { a: [-2998.2, -1739.9], b: [-3026.5, -2131.9], width: 20, sidewalk: 10 },
  { a: [-3063.3, -2642.7], b: [-3082.4, -2849.4], width: 20, sidewalk: 10 },
  { a: [-3082.4, -2849.4], b: [-3041.6, -3748.8], width: 20, sidewalk: 10 },
  { a: [-3041.6, -3748.8], b: [-3051.1, -4356.1], width: 20, sidewalk: 10 },
  { a: [-2010, -2617.6], b: [-2430.2, -2595.3], width: 15, sidewalk: 10 },
  { a: [-2430.2, -2595.3], b: [-3059.4, -2588.3], width: 15, sidewalk: 10 },
  { a: [-2011.9, -2670.5], b: [-2262.1, -2663], width: 15, sidewalk: 10 },
  { a: [-2262.1, -2663], b: [-2414, -2649.5], width: 15, sidewalk: 10 },
  { a: [-2414, -2649.5], b: [-3063.3, -2642.7], width: 15, sidewalk: 10 },
  { a: [-3059.4, -2588.3], b: [-3063.3, -2642.7], width: 20, sidewalk: 10 },
  { a: [-1212.5, 969.7], b: [-1511.2, 514.7], width: 50, sidewalk: 10 },
  { a: [-1875, -43.3], b: [-1511.2, 514.7], width: 30, sidewalk: 10 },
  { a: [-6306.3, -3140.7], b: [-6490, -3138], width: 15, sidewalk: 10, signalB: false },
  { a: [-6490, -3138], b: [-6498.6, -3423.4], width: 25, curve: [-6491.7, -3281.5], sidewalk: 15, signalA: false },
  { a: [-6306.3, -3140.7], b: [-6312.8, -3429.4], width: 15, sidewalk: 10 },
  { a: [-6498.6, -3423.4], b: [-6312.8, -3429.4], width: 20, sidewalk: 15 },
  { a: [-6498.6, -3423.4], b: [-6501.7, -3481.4], width: 25, sidewalk: 15 },
  { a: [-6312.8, -3429.4], b: [-6200, -3421.8], width: 15, sidewalk: 10 },
  { a: [-6200, -3421.8], b: [-6160.8, -3324.3], width: 15, sidewalk: 10 },
  { a: [-6160.8, -3324.3], b: [-6121.6, -3221.9], width: 15, curve: [-6135.8, -3268.7], sidewalk: 10 },
  { a: [-6121.6, -3221.9], b: [-6095.5, -3102.6], width: 15, curve: [-6102, -3167.2], sidewalk: 10 },
  { a: [-6306.3, -3140.7], b: [-6209.3, -3097.7], width: 15, curve: [-6267.6, -3096.9], sidewalk: 10 },
  { a: [-6209.3, -3097.7], b: [-6095.5, -3102.6], width: 15, sidewalk: 10 },
  { a: [-6290.6, -2699.6], b: [-6298.3, -2916.9], width: 15, sidewalk: 10 },
  { a: [-6313.9, -2699.4], b: [-6497, -2697.9], width: 25, sidewalk: 15 },
  { a: [-6290.6, -2699.6], b: [-6313.9, -2699.4], width: 25, sidewalk: 15 },
  { a: [-6490.2, -2933.8], b: [-6490, -3138], width: 25, curve: [-6488.8, -3036.3], sidewalk: 15, signalB: false },
  { a: [-6299, -2936.5], b: [-6306.3, -3140.7], width: 15, sidewalk: 10 },
  { a: [-6298.3, -2916.9], b: [-6299, -2936.5], width: 15, curve: [-6298.6, -2913.6], sidewalk: 10 },
  { a: [-6299, -2936.5], b: [-6490.2, -2933.8], width: 15, sidewalk: 15 },
  { a: [-6171.7, -3695.5], b: [-6168, -4108.4], width: 25, sidewalk: 10 },
  { a: [-6171.7, -3695.5], b: [-5887.4, -3667.8], width: 25, curve: [-6035.1, -3711], sidewalk: 15 },
  { a: [-6168, -4108.4], b: [-6115.4, -4419.6], width: 25, curve: [-6168.1, -4271.2], sidewalk: 20 },
  { a: [-6115.4, -4419.6], b: [-6074.7, -4690], width: 25, curve: [-6073.5, -4542.8], sidewalk: 10 },
  { a: [-6074.7, -4690], b: [-6226.7, -5011.9], width: 25, curve: [-6063.3, -4969.4], sidewalk: 10 },
  { a: [-6226.7, -5011.9], b: [-6479.2, -5053.7], width: 25, sidewalk: 10 },
  { a: [-6479.2, -5053.7], b: [-6809.4, -5049], width: 25, curve: [-6680.2, -5077.7], sidewalk: 10 },
  { a: [-6809.4, -5049], b: [-6986.5, -5001.1], width: 25, sidewalk: 10 },
  { a: [-6986.5, -5001.1], b: [-6966.2, -4302.3], width: 15, sidewalk: 10 },
  { a: [-6966.2, -4302.3], b: [-6894.6, -3670.7], width: 15, sidewalk: 10 },
  { a: [-6894.6, -3670.7], b: [-7369.5, -3720.1], width: 25, sidewalk: 15 },
  { a: [-6894.6, -3670.7], b: [-6864.6, -3383.7], width: 15, sidewalk: 10 },
  { a: [-6792.7, -2695.5], b: [-7127.2, -2692.8], width: 25, sidewalk: 15 },
  { a: [-6497, -2697.9], b: [-6498.3, -1925.9], width: 50, sidewalk: 20 },
  { a: [-6498.3, -1925.9], b: [-6504.1, -1788.7], width: 50, curve: [-6497.8, -1856.7], sidewalk: 20 },
  { a: [-6573.7, -1471.2], b: [-6722.1, -1017.7], width: 50, sidewalk: 20 },
  { a: [-6722.1, -1017.7], b: [-6841.7, -908.8], width: 50, curve: [-6820.2, -1041], sidewalk: 20 },
  { a: [-6841.7, -908.8], b: [-6913.5, -732.9], width: 50, curve: [-6844.1, -812.5], sidewalk: 20 },
  { a: [-6913.5, -732.9], b: [-7027.2, -576.1], width: 50, sidewalk: 20 },
  { a: [-7027.2, -576.1], b: [-7103.8, -342.8], width: 50, curve: [-7106.2, -487], sidewalk: 20 },
  { a: [-7103.8, -342.8], b: [-7143, -262], width: 50, sidewalk: 20 },
  { a: [-7143, -262], b: [-7157, -170], width: 50, sidewalk: 20 },
  { a: [-7157, -170], b: [-7156, 20], width: 50, sidewalk: 20 },
  { a: [-7156, 20], b: [-7151, 250], width: 50, sidewalk: 20 },
  { a: [-7151, 250], b: [-7166, 430], width: 50, sidewalk: 20 },
  { a: [-7166, 430], b: [-7196, 620], width: 50, sidewalk: 20 },
  { a: [-7196, 620], b: [-7220, 820], width: 50, sidewalk: 20 },
  { a: [-7220, 820], b: [-7238, 1020], width: 50, sidewalk: 20 },
  { a: [-7238, 1020], b: [-7238, 1290], width: 50, sidewalk: 20 },
  { a: [-5927.5, -1277.3], b: [-6196.8, -1155.3], width: 25, curve: [-6072.9, -1175.6], sidewalk: 10 },
  { a: [-6196.8, -1155.3], b: [-6470.8, -1088.3], width: 25, sidewalk: 10 },
  { a: [-6470.8, -1088.3], b: [-6722.1, -1017.7], width: 25, curve: [-6656.2, -1003.9], sidewalk: 10 },
  { a: [-5927.5, -1277.3], b: [-6282.9, -1759.6], width: 25, sidewalk: 10 },
  { a: [-6282.9, -1759.6], b: [-6316.1, -1776.3], width: 25, curve: [-6297.4, -1769.4], sidewalk: 10 },
  { a: [-6504.1, -1788.7], b: [-6573.7, -1471.2], width: 50, curve: [-6519.3, -1626.3], sidewalk: 20 },
  { a: [-6229.1, -1980.9], b: [-6316.1, -1776.3], width: 15, sidewalk: 10 },
  { a: [-6316.1, -1776.3], b: [-6504.1, -1788.7], width: 25, curve: [-6383.1, -1801.3], sidewalk: 10 },
  { a: [-6229.1, -1980.9], b: [-5060, -2004.9], width: 15, sidewalk: 10 },
  { a: [-5060, -2004.9], b: [-4362.4, -2040.8], width: 15, sidewalk: 10 },
  { a: [-4362.4, -2040.8], b: [-3600.2, -2086.2], width: 15, sidewalk: 10 },
  { a: [-3600.2, -2086.2], b: [-3026.5, -2131.9], width: 15, sidewalk: 10 },
  { a: [-3026.5, -2131.9], b: [-3059.4, -2588.3], width: 20, sidewalk: 10 },
  { a: [-3026.5, -2131.9], b: [-2878.6, -2128.1], width: 20, curve: [-2941.2, -2133.4], sidewalk: 10 },
  { a: [-2878.6, -2128.1], b: [-2267.5, -1985.2], width: 20, sidewalk: 10 },
  { a: [-6738.6, -2950.1], b: [-6603.3, -2697], width: 15, sidewalk: 10 },
  { a: [-6603.3, -2697], b: [-6792.7, -2695.5], width: 25, sidewalk: 15 },
  { a: [-6738.6, -2950.1], b: [-6819.3, -2950.3], width: 15, sidewalk: 10 },
  { a: [-6819.3, -2950.3], b: [-6792.7, -2695.5], width: 15, sidewalk: 10 },
  { a: [-6738.6, -2950.1], b: [-6607.9, -2955.6], width: 15, sidewalk: 10 },
  { a: [-6864.6, -3383.7], b: [-6610.7, -3400.2], width: 25, sidewalk: 10 },
  { a: [-6864.6, -3383.7], b: [-6819.3, -2950.3], width: 15, sidewalk: 10 },
  { a: [-6610.7, -3400.2], b: [-6498.6, -3423.4], width: 25, sidewalk: 10 },
  { a: [-6610.7, -3400.2], b: [-6604.2, -3525.4], width: 15, sidewalk: 10 },
  { a: [-6604.2, -3525.4], b: [-6636.6, -3618], width: 15, curve: [-6606.5, -3574.8], sidewalk: 10 },
  { a: [-6636.6, -3618], b: [-6732.9, -3653.9], width: 25, curve: [-6679, -3639.4], sidewalk: 15, signalA: false },
  { a: [-2094.9, -2908.7], b: [-1928.3, -2959.8], width: 30, curve: [-2014.4, -2939.5], sidewalk: 10 },
  { a: [-1928.3, -2959.8], b: [-1605.4, -3048.3], width: 30, sidewalk: 10 },
  { a: [-1605.4, -3048.3], b: [-1189.9, -3213.6], width: 30, sidewalk: 10 },
  { a: [-1152.7, -2684.4], b: [-1189.9, -3213.6], width: 25, sidewalk: 10 },
  { a: [-1189.9, -3213.6], b: [-1175.7, -3219.3], width: 30, sidewalk: 10 },
  { a: [-6531, -3700], b: [-6535, -3878], width: 9, kind: "palace" },
  { a: [-6535, -3878], b: [-6530, -4010], width: 9, kind: "palace" },
  { a: [-6530, -4010], b: [-6524, -4146], width: 9, kind: "palace" },
  // 행당로(한진타운 앞) — 단지 GLB 둘레에 나란히
  { a: [171.0, -205.5], b: [229.4, -220.2], width: 26, curve: [202.9, -211.6], sidewalk: 6, lanes: 6 },
  { a: [229.4, -220.2], b: [282.6, -238.6], width: 26, curve: [255.8, -228.7], sidewalk: 6, lanes: 6 },
  { a: [282.6, -238.6], b: [329.4, -257.8], width: 26, curve: [309.3, -248.5], sidewalk: 6, lanes: 6 },
  { a: [329.4, -257.8], b: [361.6, -274.4], width: 26, curve: [349.5, -267.1], sidewalk: 6, lanes: 6 },
  { a: [361.6, -274.4], b: [395.2, -297.5], width: 26, curve: [373.8, -281.6], sidewalk: 6, lanes: 6 },
  { a: [395.2, -297.5], b: [433.9, -324.5], width: 26, curve: [416.6, -313.5], sidewalk: 6, lanes: 6 },
  { a: [433.9, -324.5], b: [479.3, -351.2], width: 26, curve: [451.3, -335.4], sidewalk: 6, lanes: 6 },
  { a: [479.3, -351.2], b: [545.6, -388.6], width: 26, curve: [512.4, -369.9], sidewalk: 6, lanes: 6 },
  { a: [566.8, -400.9], b: [591.2, -414.4], width: 26, curve: [579.0, -407.7], sidewalk: 6, lanes: 6 },
  { a: [591.2, -414.4], b: [646.8, -447.3], width: 26, curve: [619.2, -430.1], sidewalk: 6, lanes: 6 },
  { a: [646.8, -447.3], b: [701.9, -481.6], width: 26, curve: [674.4, -464.4], sidewalk: 6, lanes: 6 },
  { a: [701.9, -481.6], b: [746.2, -507.7], width: 26, curve: [729.5, -498.8], sidewalk: 6, lanes: 6 },
  { a: [746.2, -507.7], b: [796.2, -534.5], width: 26, curve: [762.8, -516.6], sidewalk: 6, lanes: 6 },
  { a: [566.8, -400.9], b: [575.1, -386.4], width: 13, sidewalk: 0, townGate: true }, // 단지 입구
  { a: [329.4, -257.8], b: [332.6, -235.8], width: 12, sidewalk: 0, townGate: true }, // 단지 입구
  // 행당로6길 — 한진타운을 남쪽 언덕으로 감아 도는 길(높이는 hanjin_ground.js)
  { a: [171.0, -205.5], b: [183.8, -150.1], width: 10, curve: [179.5, -168.5], sidewalk: 4 },
  { a: [183.8, -150.1], b: [195.6, -117.7], width: 10, curve: [188.1, -131.6], sidewalk: 4 },
  { a: [195.6, -117.7], b: [209.2, -96.6], width: 10, curve: [203.1, -103.8], sidewalk: 4 },
  { a: [209.2, -96.6], b: [225.8, -82.4], width: 10, curve: [215.3, -89.4], sidewalk: 4 },
  { a: [225.8, -82.4], b: [256.6, -66.7], width: 10, curve: [236.3, -75.5], sidewalk: 4 },
  { a: [256.6, -66.7], b: [294.0, -46.7], width: 10, curve: [276.9, -58.0], sidewalk: 4 },
  { a: [294.0, -46.7], b: [376.2, -11.2], width: 10, curve: [311.1, -35.3], sidewalk: 4 },
  { a: [376.2, -11.2], b: [410.3, -3.5], width: 10, curve: [400.9, -4.5], sidewalk: 4 },
  { a: [410.3, -3.5], b: [446.0, -7.9], width: 10, curve: [419.7, -2.5], sidewalk: 4 },
  { a: [446.0, -7.9], b: [485.9, -17.3], width: 10, curve: [472.3, -13.2], sidewalk: 4 },
  { a: [485.9, -17.3], b: [527.8, -31.9], width: 10, curve: [499.6, -21.4], sidewalk: 4 },
  { a: [527.8, -31.9], b: [584.2, -53.0], width: 10, curve: [556.0, -42.5], sidewalk: 4 },
  { a: [584.2, -53.0], b: [640.6, -74.0], width: 10, curve: [612.4, -63.5], sidewalk: 4 },
  { a: [640.6, -74.0], b: [676.5, -85.5], width: 10, curve: [668.8, -84.6], sidewalk: 4 },
  { a: [676.5, -85.5], b: [699.6, -83.5], width: 10, curve: [684.2, -86.5], sidewalk: 4 },
  { a: [699.6, -83.5], b: [722.8, -80.8], width: 10, curve: [715.1, -80.5], sidewalk: 4 },
  { a: [722.8, -80.8], b: [754.2, -90.2], width: 10, curve: [730.6, -81.1], sidewalk: 4 },
  { a: [754.2, -90.2], b: [801.4, -108.2], width: 10, curve: [777.8, -99.2], sidewalk: 4 },
  { a: [801.4, -108.2], b: [848.6, -126.3], width: 10, curve: [825.0, -117.3], sidewalk: 4 },
  { a: [848.6, -126.3], b: [881.2, -133.7], width: 10, curve: [872.2, -135.3], sidewalk: 4 },
  { a: [881.2, -133.7], b: [906.0, -121.8], width: 10, curve: [890.2, -132.2], sidewalk: 4 },
  { a: [906.0, -121.8], b: [929.0, -108.3], width: 10, curve: [921.9, -111.4], sidewalk: 4 },
  { a: [929.0, -108.3], b: [945.5, -104.0], width: 10, curve: [936.2, -105.1], sidewalk: 4 },
  { a: [945.5, -104.0], b: [965.8, -104.2], width: 10, curve: [954.9, -102.9], sidewalk: 4 },
  { a: [965.8, -104.2], b: [982.8, -107.3], width: 10, curve: [976.8, -105.4], sidewalk: 4 },
  { a: [982.8, -107.3], b: [995.4, -113.4], width: 10, curve: [988.8, -109.3], sidewalk: 4 },
  { a: [995.4, -113.4], b: [1017.3, -133.6], width: 10, curve: [1002.0, -117.6], sidewalk: 4 },
  { a: [1017.3, -133.6], b: [1042.9, -163.6], width: 10, curve: [1032.5, -149.7], sidewalk: 4 },
  { a: [1042.9, -163.6], b: [1057.3, -187.8], width: 10, curve: [1053.3, -177.6], sidewalk: 4 },
  { a: [1057.3, -187.8], b: [1061.7, -215.3], width: 10, curve: [1061.3, -198.0], sidewalk: 4 },
  { a: [1061.7, -215.3], b: [1060.9, -242.0], width: 10, curve: [1062.0, -232.6], sidewalk: 4 },
  { a: [1060.9, -242.0], b: [1057.8, -257.2], width: 10, curve: [1059.9, -251.4], sidewalk: 4 },
  { a: [1057.8, -257.2], b: [1050.3, -268.4], width: 10, curve: [1055.7, -263.0], sidewalk: 4 },
  { a: [1050.3, -268.4], b: [1022.6, -285.3], width: 10, curve: [1044.9, -273.7], sidewalk: 4 },
  { a: [1022.6, -285.3], b: [988.8, -311.8], width: 10, curve: [1000.2, -296.8], sidewalk: 4 },
  { a: [988.8, -311.8], b: [972.8, -331.1], width: 10, curve: [977.4, -326.8], sidewalk: 4 },
  { a: [972.8, -331.1], b: [953.6, -340.4], width: 10, curve: [968.2, -335.3], sidewalk: 4 },
  { a: [953.6, -340.4], b: [934.0, -348.9], width: 10, curve: [939.0, -345.5], sidewalk: 4 },
  { a: [934.0, -348.9], b: [926.6, -356.2], width: 10, curve: [929.1, -352.4], sidewalk: 4 },
  { a: [926.6, -356.2], b: [920.7, -372.1], width: 10, curve: [924.1, -360.1], sidewalk: 4 },
  { a: [920.7, -372.1], b: [914.3, -389.5], width: 10, curve: [917.3, -384.1], sidewalk: 4 },
  { a: [914.3, -389.5], b: [892.4, -411.7], width: 10, curve: [911.2, -394.9], sidewalk: 4 },
  { a: [892.4, -411.7], b: [868.7, -434.6], width: 10, curve: [873.6, -428.5], sidewalk: 4 },
  { a: [868.7, -434.6], b: [859.7, -449.2], width: 10, curve: [863.9, -440.7], sidewalk: 4 },
  { a: [859.7, -449.2], b: [851.2, -472.8], width: 10, curve: [855.6, -457.7], sidewalk: 4 },
  { a: [851.2, -472.8], b: [843.2, -494.8], width: 10, curve: [846.8, -487.9], sidewalk: 4 },
  { a: [843.2, -494.8], b: [831.7, -509.3], width: 10, curve: [839.6, -501.7], sidewalk: 4 },
  { a: [831.7, -509.3], b: [796.2, -534.5], width: 10, curve: [823.8, -516.8], sidewalk: 4 },
  // 난계로4길 → 행당로9길 — 행당대림아파트 뒤를 감아 도는 길(단지 GLB 둘레와 나란히)
  { a: [-17.6, -619.4], b: [58.4, -617.7], width: 11, curve: [36.2, -617.5], sidewalk: 4 },
  { a: [58.4, -617.7], b: [102.7, -618.2], width: 11, curve: [80.5, -617.9], sidewalk: 4 },
  { a: [102.7, -618.2], b: [135.6, -620.8], width: 11, curve: [124.9, -618.4], sidewalk: 4 },
  { a: [135.6, -620.8], b: [159.1, -629.5], width: 11, curve: [146.3, -623.3], sidewalk: 4 },
  { a: [159.1, -629.5], b: [193.9, -653.7], width: 11, curve: [171.8, -635.7], sidewalk: 4 },
  { a: [193.9, -653.7], b: [225.6, -682.1], width: 11, curve: [216.0, -671.6], sidewalk: 4 },
  { a: [225.6, -682.1], b: [243.2, -706.2], width: 11, curve: [235.3, -692.5], sidewalk: 4 },
  { a: [243.2, -706.2], b: [261.3, -749.8], width: 11, curve: [251.1, -719.8], sidewalk: 4 },
  { a: [261.3, -749.8], b: [280.4, -796.4], width: 11, curve: [271.4, -779.7], sidewalk: 4 },
  { a: [280.4, -796.4], b: [309.8, -839.4], width: 11, curve: [289.4, -813.1], sidewalk: 4 },
  { a: [309.8, -839.4], b: [346.7, -883.8], width: 11, curve: [330.2, -865.6], sidewalk: 4 },
  { a: [346.7, -883.8], b: [379.7, -920.2], width: 11, curve: [363.2, -902.0], sidewalk: 4 },
  { a: [379.7, -920.2], b: [402.5, -943.1], width: 11, curve: [396.2, -938.4], sidewalk: 4 },
  { a: [402.5, -943.1], b: [415.9, -951.0], width: 11, curve: [408.8, -947.8], sidewalk: 4 },
  { a: [415.9, -951.0], b: [441.7, -957.5], width: 11, curve: [423.1, -954.2], sidewalk: 4 },
  { a: [441.7, -957.5], b: [466.2, -962.9], width: 11, curve: [460.3, -960.8], sidewalk: 4 },
  { a: [466.2, -962.9], b: [489.0, -973.6], width: 11, curve: [472.1, -964.9], sidewalk: 4 },
  { a: [489.0, -973.6], b: [522.8, -990.9], width: 11, curve: [505.9, -982.2], sidewalk: 4 },
  { a: [522.8, -990.9], b: [548.8, -1001.7], width: 11, curve: [539.6, -999.6], sidewalk: 4 },
  { a: [548.8, -1001.7], b: [569.0, -1003.6], width: 11, curve: [558.0, -1003.7], sidewalk: 4 },
  { a: [569.0, -1003.6], b: [602.1, -1001.6], width: 11, curve: [580.0, -1003.4], sidewalk: 4 },
  { a: [602.1, -1001.6], b: [636.4, -996.6], width: 11, curve: [624.2, -999.7], sidewalk: 4 },
  { a: [636.4, -996.6], b: [659.2, -986.8], width: 11, curve: [648.6, -993.4], sidewalk: 4 },
  { a: [659.2, -986.8], b: [676.2, -971.4], width: 11, curve: [669.8, -980.2], sidewalk: 4 },
  { a: [676.2, -971.4], b: [684.3, -956.7], width: 11, curve: [682.6, -962.6], sidewalk: 4 },
  { a: [684.3, -956.7], b: [686.2, -946.2], width: 11, curve: [686.1, -950.8], sidewalk: 4 },
  { a: [686.2, -946.2], b: [683.3, -933.0], width: 11, curve: [686.3, -941.6], sidewalk: 4 },
  { a: [683.3, -933.0], b: [673.5, -918.1], width: 11, curve: [680.3, -924.3], sidewalk: 4 },
  { a: [673.5, -918.1], b: [652.7, -904.8], width: 11, curve: [666.8, -911.9], sidewalk: 4 },
  { a: [652.7, -904.8], b: [633.8, -894.1], width: 11, curve: [638.7, -897.7], sidewalk: 4 },
  { a: [633.8, -894.1], b: [626.1, -885.3], width: 11, curve: [628.9, -890.5], sidewalk: 4 },
  { a: [626.1, -885.3], b: [623.4, -872.6], width: 11, curve: [623.3, -880.1], sidewalk: 4 },
  { a: [623.4, -872.6], b: [626.9, -856.4], width: 11, curve: [623.4, -865.1], sidewalk: 4 },
  { a: [626.9, -856.4], b: [642.9, -827.6], width: 11, curve: [630.4, -847.7], sidewalk: 4 },
  { a: [642.9, -827.6], b: [663.7, -782.3], width: 11, curve: [655.3, -807.5], sidewalk: 4 },
  { a: [663.7, -782.3], b: [677.7, -752.3], width: 11, curve: [672.0, -757.1], sidewalk: 4 },
  { a: [677.7, -752.3], b: [701.2, -741.7], width: 11, curve: [683.4, -747.6], sidewalk: 4 },
  { a: [701.2, -741.7], b: [722.6, -733.1], width: 11, curve: [718.9, -735.8], sidewalk: 4 },
  { a: [722.6, -733.1], b: [729.9, -725.5], width: 11, curve: [726.3, -730.4], sidewalk: 4 },
  { a: [729.9, -725.5], b: [735.3, -713.2], width: 11, curve: [733.5, -720.5], sidewalk: 4 },
  { a: [735.3, -713.2], b: [735.4, -695.7], width: 11, curve: [737.1, -705.9], sidewalk: 4 },
  { a: [735.4, -695.7], b: [734.0, -681.2], width: 11, curve: [733.7, -685.5], sidewalk: 4 },
  { a: [734.0, -681.2], b: [739.8, -660.7], width: 11, curve: [734.3, -677.0], sidewalk: 4 },
  { a: [739.8, -660.7], b: [750.3, -625.5], width: 11, curve: [745.3, -644.4], sidewalk: 4 },
  { a: [750.3, -625.5], b: [765.3, -568.7], width: 11, curve: [755.3, -606.6], sidewalk: 4 },
  { a: [385.4, -992.4], b: [415.9, -951.0], width: 10, sidewalk: 4 },
  { a: [44.0, -527.5], b: [62.5, -536.7], width: 14, sidewalk: 0, townGate: true }, // 행당대림아파트 서쪽 입구
  { a: [-60.3, -738.6], b: [-87.1, -737.5], width: 22, sidewalk: 0, townGate: true }, // 극동미라주 102·103동 입구
  { a: [-35.2, -644.9], b: [-60.5, -630.3], width: 24, sidewalk: 0, townGate: true }, // 극동미라주 101동 입구
  { a: [329.4, -257.8], b: [329.2, -281.6], width: 22, sidewalk: 0, townGate: true }, // 행당대림아파트 남쪽 입구
  { a: [545.6, -388.6], b: [538.2, -401.7], width: 22, sidewalk: 0, townGate: true }, // 행당대림아파트 정문
  { a: [545.6, -388.6], b: [566.8, -400.9], width: 26, sidewalk: 6, lanes: 6 }, // 행당로 — 대림 정문과 한진 입구 사이
  // 금북초 블록 안 길(땅 높이는 geumbuk_ground_data.js) — 행당로1길, 북문 앞길, 두산위브 진입로, 행당로5길·3길
  { a: [-54.3, -198.4], b: [-58.69, -219], width: 7, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-58.69, -219], b: [-62.75, -238], width: 7, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-62.75, -238], b: [-66.16, -254], width: 7, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-66.16, -254], b: [-70, -272], width: 7, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-70, -272], b: [-70, -290], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-70, -290], b: [-65.5, -314], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-65.5, -314], b: [-58, -350], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-58, -350], b: [-48, -385], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-48, -385], b: [-40, -421], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-40, -421], b: [-33.5, -442], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-33.5, -442], b: [-20.5, -461], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-20.5, -461], b: [-5, -467.5], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-5, -467.5], b: [25.7, -470.5], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [25.7, -470.5], b: [42, -474], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [42, -474], b: [56, -479], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [56, -479], b: [61.6, -482.5], width: 7, sidewalk: 0, kind: "school", lanes: 1, paving: "block", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [29.7, -554.8], b: [16, -550], width: 9, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [16, -550], b: [5, -549.5], width: 9, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [5, -549.5], b: [-26, -549.8], width: 9, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-26, -549.8], b: [-68, -548.2], width: 9, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-68, -548.2], b: [-110, -547.8], width: 9, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-110, -547.8], b: [-150, -547.8], width: 9, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-150, -547.8], b: [-184, -547.8], width: 9, sidewalk: 0, kind: "school", lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-191, -196.6], b: [-184, -215], width: 9, sidewalk: 0, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-184, -215], b: [-188, -226], width: 9, sidewalk: 0, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-188, -226], b: [-196, -240], width: 9, sidewalk: 0, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-196, -240], b: [-203, -250], width: 9, sidewalk: 0, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-203, -250], b: [-214, -266], width: 9, sidewalk: 0, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-214, -266], b: [-225, -284], width: 9, sidewalk: 0, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-225, -284], b: [-216, -300], width: 9, sidewalk: 0, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-216, -300], b: [-203, -310], width: 9, sidewalk: 0, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-203, -310], b: [-184, -323], width: 9, sidewalk: 0, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [42, -474], b: [48, -448], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [48, -448], b: [54, -413], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [54, -413], b: [54.5, -394], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [54.5, -394], b: [51, -376], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [51, -376], b: [48, -348], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [48, -348], b: [45.5, -322], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [45.5, -322], b: [42.5, -280], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [42.5, -280], b: [41, -254.5], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [41, -254.5], b: [12, -253], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [12, -253], b: [-17.7, -252], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-17.7, -252], b: [-26, -250.5], width: 6.5, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-17.7, -252], b: [-18.6, -268], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-18.6, -268], b: [-5.6, -300], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-5.6, -300], b: [6, -326], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [6, -326], b: [10, -352], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [10, -352], b: [11, -378], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [51, -376], b: [28, -377], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [28, -377], b: [11, -378], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [11, -378], b: [1, -382], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [1, -382], b: [-11, -401], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-11, -401], b: [-26, -412.5], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  { a: [-26, -412.5], b: [-40, -421], width: 6, sidewalk: 0, lanes: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },
  // ── 한남역 둘레(카카오맵 스카이뷰에서 딴 선): 한남대교 북단 고가, 서빙고로, 장문로, 강변북로, 한강 쪽 램프 2개 ──
  { a: [-1822.0, 4380.0], b: [-2062.0, 4050.0], width: 64, curve: [-1934.0, 4243.0], lanes: 12, sidewalk: 4.5, railing: true, swStyle: "red", girder: "green", elevA: 31.1, elevB: 12.2 }, // 한남대교 북단 고가: 강변북로·선로·서빙고로 위
  { a: [-2062.0, 4050.0], b: [-2165.0, 3868.0], width: 56, lanes: 10, sidewalk: 4.5, railing: true, swStyle: "red", girder: "green", elevA: 12.2, elevB: 10.1 }, // 한남대교 북단 내리막
  { a: [-2165.0, 3868.0], b: [-2278.0, 3668.5], width: 44, lanes: 8, sidewalk: 4.5, railing: true, swStyle: "red", girder: "green", elevA: 10.1 }, // 한남대로 진입 경사로
  { a: [-2989.0, 5162.0], b: [-2903.7, 5008.2], width: 30, curve: [-2950.1, 5082.9], lanes: 8, sidewalk: 3 }, // 서빙고로
  { a: [-2903.7, 5008.2], b: [-2786.3, 4872.1], width: 30, curve: [-2850.7, 4935.3], lanes: 8, sidewalk: 3 }, // 서빙고로
  { a: [-2786.3, 4872.1], b: [-2657.9, 4751.9], width: 30, lanes: 8, sidewalk: 3 }, // 서빙고로
  { a: [-2657.9, 4751.9], b: [-2522.1, 4633.8], width: 30, curve: [-2592.0, 4690.5], lanes: 8, sidewalk: 3 }, // 서빙고로
  { a: [-2522.1, 4633.8], b: [-2385.9, 4522.3], width: 30, curve: [-2455.0, 4576.7], lanes: 8, sidewalk: 3 }, // 서빙고로
  { a: [-2385.9, 4522.3], b: [-2227.7, 4414.3], width: 25, curve: [-2308.5, 4465.4], lanes: 6, sidewalk: 3 }, // 서빙고로(한남역 앞)
  { a: [-2227.7, 4414.3], b: [-2206.4, 4403.3], width: 25, lanes: 6, sidewalk: 3, noPier: true, railGap: "L:3.5-8" }, // 서빙고로: 한남역 지하 통로 위(밑으로 통로가 지난다)
  { a: [-2206.4, 4403.3], b: [-1979.7, 4284.5], width: 25, curve: [-2093.6, 4342.8], lanes: 6, sidewalk: 3 }, // 서빙고로(한남역 앞)
  { a: [-1979.7, 4284.5], b: [-1831.3, 4171.8], width: 20, curve: [-1893.2, 4245.0], lanes: 4 }, // 서빙고로(한남대교 동쪽 강변길)
  { a: [-1831.3, 4171.8], b: [-1719.8, 4021.5], width: 20, curve: [-1763.6, 4105.5], lanes: 4 }, // 서빙고로(한남대교 동쪽 강변길)
  { a: [-1719.8, 4021.5], b: [-1639.4, 3851.6], width: 20, curve: [-1676.3, 3938.2], lanes: 4 }, // 서빙고로(한남대교 동쪽 강변길)
  { a: [-1639.4, 3851.6], b: [-1564.9, 3679.1], width: 20, lanes: 4 }, // 서빙고로(한남대교 동쪽 강변길)
  { a: [-1564.9, 3679.1], b: [-1489.3, 3507.0], width: 20, lanes: 4 }, // 서빙고로(한남대교 동쪽 강변길)
  { a: [-1489.3, 3507.0], b: [-1411.2, 3336.0], width: 20, lanes: 4 }, // 서빙고로(한남대교 동쪽 강변길)
  { a: [-1411.2, 3336.0], b: [-1333.7, 3164.7], width: 20, curve: [-1370.4, 3251.2], lanes: 4 }, // 서빙고로(한남대교 동쪽 강변길)
  { a: [-1333.7, 3164.7], b: [-1261.7, 2991.0], width: 20, lanes: 4 }, // 서빙고로(한남대교 동쪽 강변길)
  { a: [-2385.9, 4522.3], b: [-2377.6, 4299.5], width: 24, curve: [-2387.4, 4409.9], lanes: 6, sidewalk: 5 }, // 장문로
  { a: [-2377.6, 4299.5], b: [-2294.1, 4133.7], width: 18, curve: [-2322.7, 4223.1], lanes: 4, sidewalk: 5 }, // 장문로
  { a: [-2294.1, 4133.7], b: [-2336.9, 3956.7], width: 18, curve: [-2279.2, 4036.4], lanes: 4, sidewalk: 5 }, // 장문로
  { a: [-2336.9, 3956.7], b: [-2409.7, 3792.4], width: 18, curve: [-2411.5, 3887.6], lanes: 4, sidewalk: 5 }, // 장문로
  { a: [-2409.7, 3792.4], b: [-2278.0, 3668.5], width: 18, curve: [-2372.8, 3703.3], lanes: 4, sidewalk: 5 }, // 장문로
  { a: [-1166.0, 2993.0], b: [-1265.5, 3207.2], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-1265.5, 3207.2], b: [-1362.2, 3422.6], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-1362.2, 3422.6], b: [-1462.0, 3641.0], width: 27, curve: [-1409.3, 3533.1], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-1462.0, 3641.0], b: [-1564.5, 3853.8], width: 27, curve: [-1516.2, 3746.0], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-1564.5, 3853.8], b: [-1674.0, 4062.6], width: 27, curve: [-1610.9, 3962.7], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-1674.0, 4062.6], b: [-1826.6, 4242.4], width: 27, curve: [-1742.2, 4159.4], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-1826.6, 4242.4], b: [-2017.2, 4387.8], width: 27, curve: [-1914.6, 4324.6], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-2017.2, 4387.8], b: [-2214.6, 4517.3], width: 27, curve: [-2116.9, 4451.0], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-2214.6, 4517.3], b: [-2409.3, 4650.9], width: 27, curve: [-2313.1, 4582.6], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-2409.3, 4650.9], b: [-2586.6, 4806.8], width: 27, curve: [-2500.8, 4725.6], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-2586.6, 4806.8], b: [-2758.6, 4974.4], width: 27, curve: [-2675.3, 4887.9], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-2758.6, 4974.4], b: [-2903.5, 5160.4], width: 27, curve: [-2839.5, 5060.7], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-2876.0, 5180.0], b: [-2717.0, 4979.9], width: 27, curve: [-2807.0, 5071.5], kind: "expressway", oneway: 1, lanes: 5, elevA: 12.6, elevB: 12.7 }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-2717.0, 4979.9], b: [-2532.4, 4802.6], width: 27, curve: [-2627.1, 4888.8], kind: "expressway", oneway: 1, lanes: 5, elevA: 12.7, elevB: 12.4 }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-2532.4, 4802.6], b: [-2335.4, 4639.5], width: 27, curve: [-2440.1, 4713.5], kind: "expressway", oneway: 1, lanes: 5, elevA: 12.4, elevB: 11.3 }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-2335.4, 4639.5], b: [-2062.9, 4457.0], width: 27, curve: [-2199.8, 4547.4], kind: "expressway", oneway: 1, lanes: 5, elevA: 11.3, elevB: 12.4, noWall: "R" }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-2062.9, 4457.0], b: [-1843.7, 4303.4], width: 27, curve: [-1947.1, 4388.9], kind: "expressway", oneway: 1, lanes: 5, elevA: 12.4 }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-1843.7, 4303.4], b: [-1661.1, 4102.6], width: 27, curve: [-1740.9, 4213.5], kind: "expressway", oneway: 1, lanes: 5, elevB: 7.0 }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-1661.1, 4102.6], b: [-1555.4, 3914.7], width: 27, curve: [-1598.8, 4014.1], kind: "expressway", oneway: 1, lanes: 5, elevA: 7.0, elevB: 7.0, noWall: "R" }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-1555.4, 3914.7], b: [-1447.3, 3687.1], width: 27, curve: [-1503.9, 3799.7], kind: "expressway", oneway: 1, lanes: 5, elevA: 7.0, elevB: 7.0 }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-1447.3, 3687.1], b: [-1342.7, 3462.3], width: 27, curve: [-1391.3, 3576.4], kind: "expressway", oneway: 1, lanes: 5, elevA: 7.0, elevB: 7.0 }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-1342.7, 3462.3], b: [-1239.8, 3232.2], width: 27, kind: "expressway", oneway: 1, lanes: 5, elevA: 7.0, elevB: 7.0 }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-1239.8, 3232.2], b: [-1135.4, 3007.3], width: 27, kind: "expressway", oneway: 1, lanes: 5, elevA: 7.0, elevB: 7.0 }, // 강변북로(동쪽 방향, 강 위 고가)
  { a: [-2315.9, 4649.4], b: [-2249.6, 4604.6], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 14.0, elevB: 14.8, nodeA: [-2335.4, 4639.5], noWall: "L" }, // 램프
  { a: [-2249.6, 4604.6], b: [-2183.4, 4560.0], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 14.8, elevB: 13.2, noWall: "L" }, // 램프
  { a: [-2183.4, 4560.0], b: [-2113.6, 4513.4], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 13.2, elevB: 13.2, noWall: "L" }, // 램프
  { a: [-2113.6, 4513.4], b: [-2046.9, 4469.4], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 13.2, elevB: 13.3, noWall: "L" }, // 램프
  { a: [-2046.9, 4469.4], b: [-1986.3, 4430.8], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 13.3, elevB: 15.9 }, // 램프
  { a: [-1986.3, 4430.8], b: [-1920.6, 4403.8], width: 11, curve: [-1955.9, 4410.6], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 15.9, elevB: 21.1 }, // 램프
  { a: [-1920.6, 4403.8], b: [-1850.3, 4420.7], width: 11, curve: [-1881.5, 4397.6], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 21.1, elevB: 24.0 }, // 램프
  { a: [-1850.3, 4420.7], b: [-1808.5, 4478.0], width: 11, curve: [-1825.4, 4445.7], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 24.0, elevB: 26.7 }, // 램프
  { a: [-1808.5, 4478.0], b: [-1762.4, 4532.9], width: 11, curve: [-1788.0, 4507.5], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 26.7, elevB: 29.6 }, // 램프
  { a: [-1762.4, 4532.9], b: [-1706.5, 4600.7], width: 11, curve: [-1733.5, 4566.0], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 29.6, elevB: 28.6, nodeB: [-1672.8, 4580.6], noWall: "L" }, // 램프
  { a: [-1643.9, 4554.1], b: [-1682.0, 4497.6], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 28.7, elevB: 29.3, nodeA: [-1672.8, 4580.6], noWall: "L" }, // 램프
  { a: [-1682.0, 4497.6], b: [-1724.2, 4439.0], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 29.3, elevB: 30.0, noWall: "L" }, // 램프
  { a: [-1724.2, 4439.0], b: [-1763.9, 4374.8], width: 11, curve: [-1749.4, 4409.8], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 30.0, elevB: 27.0 }, // 램프
  { a: [-1763.9, 4374.8], b: [-1768.6, 4300.5], width: 11, curve: [-1776.8, 4338.2], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 27.0, elevB: 23.9 }, // 램프
  { a: [-1768.6, 4300.5], b: [-1735.0, 4232.9], width: 11, curve: [-1757.6, 4264.2], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 23.9, elevB: 18.1 }, // 램프
  { a: [-1735.0, 4232.9], b: [-1692.9, 4174.3], width: 11, curve: [-1714.7, 4203.1], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 18.1, elevB: 10.4 }, // 램프
  { a: [-1692.9, 4174.3], b: [-1646.1, 4114.1], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 10.4, elevB: 7.5 }, // 램프
  { a: [-1646.1, 4114.1], b: [-1612.9, 4064.0], width: 11, curve: [-1628.2, 4089.9], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 7.5, elevB: 7.3, noWall: "L" }, // 램프
  { a: [-1612.9, 4064.0], b: [-1582.3, 4012.2], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 7.3, elevB: 7.0, nodeB: [-1555.4, 3914.7], noWall: "L" }, // 램프
  { a: [-1038.1, 1666.8], b: [-1030.8, 1738], width: 36, sidewalk: 8, lanes: 6 },
  { a: [-1030.8, 1738], b: [-1048.4, 1838.8], width: 14, curve: [-1059.9, 1788.5], sidewalk: 3, railing: true, oneway: 1, lanes: 2 },
  { a: [-1048.4, 1838.8], b: [-1044.3, 1915.7], width: 14, sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -25.6, deckB: -26 },
  { a: [-1044.3, 1915.7], b: [-1037, 1992.7], width: 14, curve: [-1041.7, 1954.3], sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -26, deckB: -26.5 },
  { a: [-1037, 1992.7], b: [-1024.4, 2070.1], width: 14, curve: [-1032.5, 2031.3], sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -26.5, deckB: -26.9 },
  { a: [-1024.4, 2070.1], b: [-1003.9, 2145.7], width: 14, curve: [-1015.8, 2108.8], sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -26.9, deckB: -27 },
  { a: [-1003.9, 2145.7], b: [-977, 2220], width: 14, curve: [-993, 2182.3], sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", railGap: "R:73.3-76.9", deckA: -27, deckB: -27 },
  { a: [-977, 2220], b: [-942.7, 2289.5], width: 14, sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -27, deckB: -27 },
  { a: [-942.7, 2289.5], b: [-906.5, 2356.4], width: 14, curve: [-923.6, 2323.8], sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -27, deckB: -27 },
  { a: [-906.5, 2356.4], b: [-871.1, 2423.9], width: 14, sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -27, deckB: -27 },
  { a: [-871.1, 2423.9], b: [-721.9, 2708.5], width: 14, sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -27, deckB: -29.8 },
  { a: [-721.9, 2708.5], b: [-570.1, 2992.4], width: 14, curve: [-647.9, 2851.3], sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -29.8, deckB: -32.7 },
  { a: [-570.1, 2992.4], b: [-413.5, 3273.3], width: 14, sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -32.7, deckB: -35.5 },
  { a: [-413.5, 3273.3], b: [-255.4, 3553.3], width: 14, sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -35.5, deckB: -38.3 },
  { a: [-255.4, 3553.3], b: [-95.7, 3832.3], width: 14, sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -38.3, deckB: -41.1 },
  { a: [-95.7, 3832.3], b: [50.8, 4033.8], width: 14, curve: [-57.4, 3886.6], sidewalk: 3, railing: true, oneway: 1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -41.1, deckB: -43.2 },
  { a: [-1030.8, 1738], b: [-999.4, 1837.1], width: 14, curve: [-986.4, 1787.5], sidewalk: 3, railing: true, oneway: -1, lanes: 2 },
  { a: [-999.4, 1837.1], b: [-995.4, 1912.3], width: 14, sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -25.6, deckB: -26 },
  { a: [-995.4, 1912.3], b: [-988.4, 1986.8], width: 14, curve: [-992.9, 1949.7], sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -26, deckB: -26.5 },
  { a: [-988.4, 1986.8], b: [-976.5, 2059.7], width: 14, curve: [-984, 2023.9], sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -26.5, deckB: -26.9 },
  { a: [-976.5, 2059.7], b: [-957.2, 2131], width: 14, curve: [-968.6, 2095.3], sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -26.9, deckB: -27 },
  { a: [-957.2, 2131], b: [-932.4, 2199.7], width: 14, curve: [-946.2, 2167.4], sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", railGap: "L:68.1-71.3", deckA: -27, deckB: -27 },
  { a: [-932.4, 2199.7], b: [-899.3, 2266.8], width: 14, sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -27, deckB: -27 },
  { a: [-899.3, 2266.8], b: [-863.1, 2333.8], width: 14, curve: [-881.3, 2299], sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -27, deckB: -27 },
  { a: [-863.1, 2333.8], b: [-827.7, 2401.2], width: 14, sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -27, deckB: -27 },
  { a: [-827.7, 2401.2], b: [-678.5, 2685.8], width: 14, sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -27, deckB: -29.8 },
  { a: [-678.5, 2685.8], b: [-527.2, 2968.8], width: 14, curve: [-604.6, 2828.4], sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -29.8, deckB: -32.7 },
  { a: [-527.2, 2968.8], b: [-370.8, 3249.3], width: 14, sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -32.7, deckB: -35.5 },
  { a: [-370.8, 3249.3], b: [-212.8, 3529.1], width: 14, sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -35.5, deckB: -38.3 },
  { a: [-212.8, 3529.1], b: [-53.2, 3807.9], width: 14, sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -38.3, deckB: -41.1 },
  { a: [-53.2, 3807.9], b: [50.8, 4033.8], width: 14, curve: [-27.7, 3869.6], sidewalk: 3, railing: true, oneway: -1, lanes: 2, bridge: true, girder: "#3f88bd", deckA: -41.1, deckB: -43.2 },
  { a: [-1200, 2330], b: [-1067.1, 2297], width: 14, curve: [-1134, 2311.7], sidewalk: 4, lanes: 4 },
  { a: [-1067.1, 2297], b: [-995.6, 2289.5], width: 18, curve: [-1031.4, 2292.2], sidewalk: 4, lanes: 4 },
  { a: [-995.6, 2289.5], b: [-924.6, 2278.1], width: 18, curve: [-959.8, 2285.4], sidewalk: 4, lanes: 4 },
  { a: [-924.6, 2278.1], b: [-855.5, 2258.2], width: 18, curve: [-890.4, 2266.9], sidewalk: 4, lanes: 4 },
  { a: [-855.5, 2258.2], b: [-783.8, 2253.5], width: 18, curve: [-819.8, 2253.9], sidewalk: 4, lanes: 4 },
  { a: [-783.8, 2253.5], b: [-711.9, 2252.2], width: 18, sidewalk: 4, lanes: 4 },
  { a: [-711.9, 2252.2], b: [-640, 2250], width: 18, sidewalk: 4, lanes: 4 },
  { a: [-262, 1960], b: [-343.7, 2047.9], width: 26, curve: [-300.8, 2005.8], sidewalk: 4, lanes: 6 },
  { a: [-343.7, 2047.9], b: [-434.2, 2126.4], width: 26, curve: [-385.5, 2091.1], sidewalk: 4, lanes: 6 },
  { a: [-434.2, 2126.4], b: [-535.3, 2190.9], width: 26, curve: [-483.3, 2161], sidewalk: 4, lanes: 6 },
  { a: [-535.3, 2190.9], b: [-640, 2250], width: 26, curve: [-588.1, 2219.2], sidewalk: 4, lanes: 6 },
  { a: [-640, 2250], b: [-721, 2306.4], width: 26, curve: [-679.6, 2279.1], sidewalk: 4, lanes: 6 },
  { a: [-721, 2306.4], b: [-806, 2356.9], width: 26, sidewalk: 4, lanes: 6 },
  { a: [-806, 2356.9], b: [-884.1, 2417.7], width: 26, curve: [-847, 2384.8], sidewalk: 4, lanes: 6 },
  { a: [-884.1, 2417.7], b: [-949, 2492.1], width: 26, curve: [-920.7, 2451.2], sidewalk: 4, lanes: 6 },
  { a: [-949, 2492.1], b: [-998.8, 2577.5], width: 26, curve: [-976.7, 2533.2], sidewalk: 4, lanes: 6 },
  { a: [-998.8, 2577.5], b: [-1039.9, 2667.5], width: 26, curve: [-1021.3, 2621.6], sidewalk: 4, lanes: 6 },
  { a: [-1039.9, 2667.5], b: [-1075, 2760], width: 26, curve: [-1058.4, 2713.4], sidewalk: 4, lanes: 6 },
  { a: [-1067.1, 2297], b: [-1089.6, 2196], width: 10, curve: [-1074.8, 2245.7], sidewalk: 3, lanes: 2 },
  { a: [-1089.6, 2196], b: [-1144.5, 2108.5], width: 10, curve: [-1111.7, 2149], sidewalk: 3, lanes: 2 },
  { a: [-1144.5, 2108.5], b: [-1197.7, 2019.7], width: 10, curve: [-1173.8, 2065.6], sidewalk: 3, lanes: 2 },
  { a: [-1197.7, 2019.7], b: [-1211.6, 1917.6], width: 10, curve: [-1214.2, 1970.1], sidewalk: 3, lanes: 2 },
  { a: [-1211.6, 1917.6], b: [-1211, 1814], width: 10, curve: [-1213.2, 1865.8], sidewalk: 3, lanes: 2 },
  { a: [-268, 2085], b: [-376.4, 2180.3], width: 22, curve: [-320.4, 2134.6], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-376.4, 2180.3], b: [-487.8, 2272.2], width: 22, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-487.8, 2272.2], b: [-601.5, 2361.2], width: 22, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-601.5, 2361.2], b: [-715.6, 2449.6], width: 22, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-715.6, 2449.6], b: [-824.7, 2543.9], width: 22, curve: [-774.1, 2492.3], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-824.7, 2543.9], b: [-924.8, 2648], width: 22, curve: [-876.8, 2594], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-924.8, 2648], b: [-1012.6, 2762.3], width: 22, curve: [-973.2, 2701.8], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-1012.6, 2762.3], b: [-1080, 2890], width: 22, curve: [-1048.2, 2825.2], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-238, 2110], b: [-345.1, 2202.9], width: 22, curve: [-289.3, 2159], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-345.1, 2202.9], b: [-454.7, 2292.8], width: 22, curve: [-400.8, 2246.7], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-454.7, 2292.8], b: [-563.7, 2383.5], width: 22, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-563.7, 2383.5], b: [-670.8, 2476.5], width: 22, curve: [-618.3, 2428.8], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-670.8, 2476.5], b: [-778.1, 2569], width: 22, curve: [-723.4, 2524], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-778.1, 2569], b: [-879.4, 2668.2], width: 22, curve: [-832.5, 2614.8], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-879.4, 2668.2], b: [-970.7, 2776.5], width: 22, curve: [-927.8, 2720.1], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-970.7, 2776.5], b: [-1040, 2900], width: 22, curve: [-1011, 2835], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -46 },
  { a: [-1075, 2760], b: [-1261.7, 2991], width: 20, lanes: 4 },
  { a: [-1080, 2890], b: [-1166, 2993], width: 24, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, deckA: -46, deckB: -43.1 },
  { a: [-1040, 2900], b: [-1135.4, 3007.3], width: 24, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 7, deckA: -46, deckB: -43.1 },
  // ── 철도교각 주변 도로망 (네이버 지도·카카오맵 기준: 한남~서빙고~동작대교 북단 철교~이촌~용산삼각선 철교~남영~서울역, 응봉~옥수 강변) ──
  // 1) 서빙고로(한남역 서측 끝 → 서빙고고가차도 → 반포대교 북단 → 서빙고역 → 동작대교 북단 교차로 → 국립한글박물관 → 이촌역 → 파크타워)
  { a: [-2989.0, 5162.0], b: [-3120, 5355], width: 28, curve: [-3060, 5260], lanes: 6, sidewalk: 3, railing: true, elevA: 0, elevB: 8 }, // 서빙고고가차도 동측 오르막
  { a: [-3120, 5355], b: [-3275, 5560], width: 28, curve: [-3200, 5460], lanes: 6, sidewalk: 3, railing: true, elevA: 8, elevB: 8 }, // 서빙고고가차도 본선
  { a: [-3275, 5560], b: [-3460, 5715], width: 28, curve: [-3365, 5645], lanes: 6, sidewalk: 3, railing: true, elevA: 8, elevB: 0 }, // 서빙고고가차도 서측 내리막
  { a: [-3460, 5715], b: [-3730, 5865], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(오산고 남측)
  { a: [-3730, 5865], b: [-4060, 5975], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(서빙고동주민센터 앞)
  { a: [-4060, 5975], b: [-4235, 6000], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(반포대교 북단 교차로)
  { a: [-4235, 6000], b: [-4460, 6020], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로
  { a: [-4460, 6020], b: [-4786, 6015], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(서빙고역 북측)
  { a: [-4786, 6015], b: [-5240, 6005], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(장교숙소5단지 앞)
  { a: [-5240, 6005], b: [-5695, 5995], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(동작대교 북단 교차로)
  { a: [-5695, 5995], b: [-6050, 5935], width: 28, curve: [-5870, 5990], lanes: 6, sidewalk: 4 }, // 서빙고로(국립한글박물관 앞)
  { a: [-6050, 5935], b: [-6520, 5735], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(국립중앙박물관 남측)
  { a: [-6520, 5735], b: [-6960, 5535], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(이촌역 북측)
  { a: [-6960, 5535], b: [-7330, 5395], width: 28, curve: [-7150, 5455], lanes: 6, sidewalk: 4 }, // 서빙고로(파크타워 앞)
  { a: [-7330, 5395], b: [-7690, 5140], width: 28, curve: [-7520, 5290], lanes: 6, sidewalk: 4 }, // 서빙고로(서측 끝)
  // 2) 강변북로 서측 연장(한남역 서측 끝 → 반포대교 북단 IC → 동작대교 북단 IC → 이촌 한강변)
  { a: [-2903.5, 5160.4], b: [-3090, 5440], width: 27, curve: [-3005, 5300], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-3090, 5440], b: [-3300, 5675], width: 27, curve: [-3195, 5570], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-3300, 5675], b: [-3620, 5895], width: 27, curve: [-3460, 5795], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-3620, 5895], b: [-4040, 6075], width: 27, curve: [-3830, 5995], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-4040, 6075], b: [-4480, 6280], width: 27, curve: [-4260, 6175], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(반포대교 북단)
  { a: [-4480, 6280], b: [-4950, 6505], width: 27, curve: [-4715, 6405], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서빙고 남측)
  { a: [-4950, 6505], b: [-5420, 6585], width: 27, curve: [-5185, 6565], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(신동아 남측)
  { a: [-5420, 6585], b: [-5860, 6600], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동작대교 북단 IC)
  { a: [-5860, 6600], b: [-6420, 6595], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(강촌 남측)
  { a: [-6420, 6595], b: [-7020, 6460], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(이촌 한강변)
  { a: [-7020, 6460], b: [-7650, 6180], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(이촌 서측)
  { a: [-7640, 6212], b: [-7010, 6492], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동쪽 방향)
  { a: [-7010, 6492], b: [-6415, 6628], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동쪽 방향)
  { a: [-6415, 6628], b: [-5860, 6632], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동쪽 방향)
  { a: [-5860, 6632], b: [-5420, 6618], width: 27, kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동작대교 북단 IC)
  { a: [-5420, 6618], b: [-4940, 6538], width: 27, curve: [-5180, 6598], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동쪽 방향)
  { a: [-4940, 6538], b: [-4465, 6312], width: 27, curve: [-4705, 6435], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동쪽 방향)
  { a: [-4465, 6312], b: [-4025, 6105], width: 27, curve: [-4245, 6205], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동쪽 방향)
  { a: [-4025, 6105], b: [-3600, 5925], width: 27, curve: [-3815, 6025], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동쪽 방향)
  { a: [-3600, 5925], b: [-3275, 5702], width: 27, curve: [-3440, 5825], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(동쪽 방향)
  { a: [-3275, 5702], b: [-3065, 5462], width: 27, curve: [-3170, 5592], kind: "expressway", oneway: 1, lanes: 5, elevA: 0, elevB: 5 }, // 강변북로(동쪽 고가 진입)
  { a: [-3065, 5462], b: [-2876.0, 5180.0], width: 27, curve: [-2975, 5320], kind: "expressway", oneway: 1, lanes: 5, elevA: 5, elevB: 12.6 }, // 강변북로(한남역 동쪽 고가 접속)
  // 3) 동작대교 북단 · 동작대로 · 램프 (동작대교 북단 철교 교각 아래 통과!)
  { a: [-5695, 6670], b: [-5695, 6365], width: 32, lanes: 6, sidewalk: 4, railing: true, bridge: true, elevA: 10, elevB: 5 }, // 동작대교 북단(강변북로 상부)
  { a: [-5695, 6365], b: [-5695, 6160], width: 30, lanes: 6, sidewalk: 4, elevA: 5, elevB: 0 }, // 동작대로 북단 내리막
  { a: [-5695, 6160], b: [-5695, 5995], width: 28, lanes: 6, sidewalk: 4 }, // 동작대로(동작대교 북단 철교 교각 아래 통과 → 서빙고로 교차로)
  { a: [-5695, 5995], b: [-5690, 5740], width: 18, lanes: 4, sidewalk: 4 }, // 용산가족공원 서측 진입로
  { a: [-5695, 6465], b: [-5450, 6575], width: 11, curve: [-5620, 6555], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 6, elevB: 0 }, // 동작대교→강변북로 동측 램프
  { a: [-5850, 6585], b: [-5695, 6465], width: 11, curve: [-5755, 6560], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 0, elevB: 6 }, // 강변북로→동작대교 서측 램프
  // 4) 반포대교 북단 · 녹사평대로 (서빙고~보광동 북상 간선)
  { a: [-4040, 6490], b: [-4155, 6135], width: 32, lanes: 6, sidewalk: 4, railing: true, bridge: true, elevA: 10, elevB: 5 }, // 반포대교 북단
  { a: [-4155, 6135], b: [-4235, 6000], width: 28, lanes: 6, sidewalk: 4, elevA: 5, elevB: 0 }, // 반포대교 북단 접속(서빙고로 교차로)
  { a: [-4235, 6000], b: [-4360, 5630], width: 24, curve: [-4305, 5815], lanes: 6, sidewalk: 4 }, // 녹사평대로(서빙고초 동측)
  { a: [-4360, 5630], b: [-4475, 5140], width: 24, lanes: 6, sidewalk: 4 }, // 녹사평대로(한강중 동측)
  { a: [-4475, 5140], b: [-4545, 4420], width: 24, lanes: 6, sidewalk: 4 }, // 녹사평대로(용산공원 동측)
  // 5) 이촌로 · 서빙고역·이촌역 주변 생활가로 & 이촌 한강변 자전거길
  { a: [-5390, 6395], b: [-5695, 6365], width: 18, lanes: 4, sidewalk: 4 }, // 이촌로(신동아~동작대교 북단)
  { a: [-5695, 6365], b: [-6140, 6330], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(강촌아파트 남측)
  { a: [-6140, 6330], b: [-6520, 6145], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로
  { a: [-6520, 6145], b: [-6895, 5965], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(이촌1동주민센터 남측)
  { a: [-6895, 5965], b: [-7265, 5810], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(한강대우아파트 남측)
  { a: [-7265, 5810], b: [-7650, 5690], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-5390, 6395], b: [-5390, 6125], width: 14, lanes: 2, sidewalk: 3 }, // 신동아아파트 서측로
  { a: [-5390, 6125], b: [-4786, 6125], width: 14, lanes: 2, sidewalk: 3 }, // 서빙고역 남측 접근로
  { a: [-6140, 6330], b: [-6055, 6035], width: 14, lanes: 2, sidewalk: 3 }, // 강촌아파트 동측로
  { a: [-6895, 5965], b: [-6965, 5660], width: 16, lanes: 4, sidewalk: 4 }, // 이촌역 남측 접근로
  { a: [-7265, 5810], b: [-7335, 5535], width: 14, lanes: 2, sidewalk: 3 }, // 한강대우아파트 동측로
  { a: [-5620, 6655], b: [-6160, 6645], width: 5, kind: "bike", bikeStyle: "bikewalk" }, // 이촌 한강공원 자전거길
  { a: [-6160, 6645], b: [-6780, 6560], width: 5, kind: "bike", bikeStyle: "bikewalk" }, // 이촌 한강공원 자전거길
  { a: [-6780, 6560], b: [-7480, 6290], width: 5, kind: "bike", bikeStyle: "bikewalk" }, // 이촌 한강공원 자전거길
  // 6) 한강대로 · 삼각지고가도로 · 청파로 · 용리단길 (용산삼각선 한강대로 철교 & 남영역~서울역)
  { a: [-7238, 1290], b: [-7205, 1780], width: 44, lanes: 8, sidewalk: 5 }, // 한강대로(서울역 남단~숙대입구)
  { a: [-7205, 1780], b: [-7080, 2360], width: 44, lanes: 8, sidewalk: 5 }, // 한강대로(숙대입구~남영동)
  { a: [-7080, 2360], b: [-6945, 2970], width: 44, lanes: 8, sidewalk: 5 }, // 한강대로(남영동~삼각지 북측)
  { a: [-6945, 2970], b: [-6930, 3260], width: 46, lanes: 10, sidewalk: 5 }, // 한강대로(삼각지역 사거리)
  { a: [-6930, 3260], b: [-7195, 3630], width: 44, lanes: 8, sidewalk: 5 }, // 한강대로(용산소방서 앞)
  { a: [-7195, 3630], b: [-7445, 3960], width: 44, lanes: 8, sidewalk: 5 }, // 한강대로(용리단길 앞)
  { a: [-7445, 3960], b: [-7655, 4240], width: 44, lanes: 8, sidewalk: 5 }, // 한강대로(신용산역 사거리)
  { a: [-7695, 2980], b: [-7485, 3075], width: 24, lanes: 6, sidewalk: 3, railing: true, elevA: 0, elevB: 11 }, // 삼각지고가도로 서측 오르막
  { a: [-7485, 3075], b: [-7235, 3175], width: 24, lanes: 6, sidewalk: 3, railing: true, elevA: 11, elevB: 11 }, // 삼각지고가도로(경부선 철도 상부 통과)
  { a: [-7235, 3175], b: [-6930, 3260], width: 24, lanes: 6, sidewalk: 3, railing: true, elevA: 11, elevB: 0 }, // 삼각지고가도로 동측 내리막(삼각지역)
  { a: [-6930, 3260], b: [-6720, 3380], width: 26, lanes: 6, sidewalk: 4 }, // 이태원로(삼각지역 동측)
  { a: [-7195, 3630], b: [-7415, 3660], width: 18, lanes: 4, sidewalk: 3 }, // 한강대로23길(용산소방서 남측)
  { a: [-7415, 3660], b: [-7545, 3685], width: 18, lanes: 4, sidewalk: 3 }, // 한강대로23길(용산삼각선 한강대로 철교 교각 아래 통과!)
  { a: [-7545, 3685], b: [-7670, 3760], width: 18, lanes: 4, sidewalk: 3 }, // 한강대로23길 서측
  { a: [-7670, 3760], b: [-7490, 3360], width: 18, lanes: 4, sidewalk: 3 }, // 청파로(용산 철교 서측)
  { a: [-7490, 3360], b: [-7420, 2940], width: 18, lanes: 4, sidewalk: 3 }, // 청파로(삼각지고가 하부 통과)
  { a: [-7420, 2940], b: [-7380, 2410], width: 18, lanes: 4, sidewalk: 3 }, // 청파로(남영역 서측)
  { a: [-7380, 2410], b: [-7400, 1800], width: 18, lanes: 4, sidewalk: 3 }, // 청파로(신광여고 동측)
  { a: [-7400, 1800], b: [-7450, 1290], width: 18, lanes: 4, sidewalk: 3 }, // 청파로(서울역 서남측)
  { a: [-7285, 2410], b: [-7080, 2360], width: 14, lanes: 2, sidewalk: 3 }, // 남영역 동측 접근로(한강대로77길)
  { a: [-7380, 2410], b: [-7590, 2540], width: 14, lanes: 2, sidewalk: 3 }, // 남영역 서측 연결로(원효로)
  { a: [-7090, 3485], b: [-6905, 3630], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길(한강대로52길)
  { a: [-7195, 3630], b: [-6990, 3810], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길(한강대로48길)
  { a: [-7325, 3800], b: [-7110, 3990], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길(한강대로42길)
  { a: [-7445, 3960], b: [-7235, 4150], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길(한강대로40길)
  { a: [-6905, 3630], b: [-7235, 4150], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길 종단 골목
  // 7) 옥수역 동측 강변북로 연장 · 용비교 · 동부간선도로 · 고산자로 · 중랑천 자전거길
  { a: [-268, 2085], b: [-60, 1965], width: 22, curve: [-170, 2020], kind: "expressway", oneway: 1, lanes: 4 }, // 강변북로(옥수 동측 WB)
  { a: [-60, 1965], b: [220, 1925], width: 22, curve: [80, 1930], kind: "expressway", oneway: 1, lanes: 4 }, // 강변북로(응봉산 남측 WB)
  { a: [220, 1925], b: [560, 1980], width: 22, curve: [390, 1935], kind: "expressway", oneway: 1, lanes: 4 }, // 강변북로(성수JC 서측 WB)
  { a: [560, 1980], b: [920, 2110], width: 22, curve: [740, 2040], kind: "expressway", oneway: 1, lanes: 4 }, // 강변북로(성수JC WB)
  { a: [920, 2110], b: [1255, 1775], width: 22, curve: [1120, 1960], kind: "expressway", oneway: 1, lanes: 4 }, // 동부간선도로(성수JC→중랑천)
  { a: [1255, 1775], b: [1580, 1290], width: 22, curve: [1425, 1530], kind: "expressway", oneway: 1, lanes: 4 }, // 동부간선도로(응봉교 남단)
  { a: [1580, 1290], b: [1940, 910], width: 22, curve: [1755, 1085], kind: "expressway", oneway: 1, lanes: 4 }, // 동부간선도로(응봉체육공원 맞은편)
  { a: [1940, 910], b: [2300, 620], width: 22, curve: [2120, 750], kind: "expressway", oneway: 1, lanes: 4 }, // 동부간선도로(중랑천 남안)
  { a: [2320, 646], b: [1962, 936], width: 22, curve: [2140, 775], kind: "expressway", oneway: 1, lanes: 4 }, // 동부간선도로(남하)
  { a: [1962, 936], b: [1605, 1315], width: 22, curve: [1780, 1110], kind: "expressway", oneway: 1, lanes: 4 }, // 동부간선도로(남하)
  { a: [1605, 1315], b: [1282, 1800], width: 22, curve: [1450, 1555], kind: "expressway", oneway: 1, lanes: 4 }, // 동부간선도로(남하)
  { a: [1282, 1800], b: [935, 2142], width: 22, curve: [1142, 1988], kind: "expressway", oneway: 1, lanes: 4 }, // 강변북로(성수JC EB)
  { a: [935, 2142], b: [555, 2012], width: 22, curve: [740, 2072], kind: "expressway", oneway: 1, lanes: 4 }, // 강변북로(성수JC 서측 EB)
  { a: [555, 2012], b: [220, 1956], width: 22, curve: [390, 1966], kind: "expressway", oneway: 1, lanes: 4 }, // 강변북로(응봉산 남측 EB)
  { a: [220, 1956], b: [-45, 1994], width: 22, curve: [85, 1960], kind: "expressway", oneway: 1, lanes: 4 }, // 강변북로(옥수 동측 EB)
  { a: [-45, 1994], b: [-238, 2110], width: 22, curve: [-148, 2048], kind: "expressway", oneway: 1, lanes: 4 }, // 강변북로(옥수역 동측 접속 EB)
  { a: [-262, 1960], b: [-60, 1790], width: 24, curve: [-165, 1870], lanes: 6, sidewalk: 4 }, // 두무개길·독서당로(옥수~응봉산 남측)
  { a: [-60, 1790], b: [180, 1650], width: 24, lanes: 6, sidewalk: 4 }, // 독서당로(서울숲푸르지오 남측)
  { a: [180, 1650], b: [470, 1530], width: 24, lanes: 6, sidewalk: 4 }, // 독서당로(응봉산 아래)
  { a: [470, 1530], b: [755, 1405], width: 24, lanes: 6, sidewalk: 4 }, // 독서당로(용비교 서단)
  { a: [755, 1405], b: [1040, 1515], width: 24, lanes: 6, sidewalk: 4, bridge: true, railing: true, elevA: 0, elevB: 8 }, // 용비교(중랑천 서측)
  { a: [1040, 1515], b: [1330, 1630], width: 24, lanes: 6, sidewalk: 4, bridge: true, railing: true, elevA: 8, elevB: 0 }, // 용비교(중랑천 동측 성수동 접속)
  { a: [1477.8, 547.9], b: [1630, 445], width: 20, lanes: 4, sidewalk: 4 }, // 고산자로(응봉역 북측)
  { a: [1630, 445], b: [1845, 315], width: 20, lanes: 4, sidewalk: 4 }, // 고산자로(서울숲한신더휴 남측)
  { a: [1845, 315], b: [2025, 160], width: 20, lanes: 4, sidewalk: 4 }, // 고산자로(성동소방서 앞)
  { a: [2025, 160], b: [2115, -50], width: 20, lanes: 4, sidewalk: 4 }, // 고산자로(왕십리 남측)
  { a: [2115, -50], b: [2135, -300], width: 20, lanes: 4, sidewalk: 4 }, // 고산자로
  { a: [1560, 740], b: [1760, 560], width: 5, kind: "bike", bikeStyle: "bikewalk" }, // 중랑천 응봉체육공원 자전거길
  { a: [1760, 560], b: [2000, 420], width: 5, kind: "bike", bikeStyle: "bikewalk" }, // 중랑천 응봉체육공원 자전거길
  { a: [2000, 420], b: [2240, 320], width: 5, kind: "bike", bikeStyle: "bikewalk" }, // 중랑천 자전거길
];

// ── 가로수(TREES) ──
// 금호파크힐스 단지 내부(동 사이 공터)에 심을 나무 자리 — 위성사진에서 건물·도로가 아닌 어두운
// 녹지로 보이는 자리를 건물 중심/도로 중심선에서 충분히 떨어뜨려 골라낸 좌표들(raw 단위, PLACES와
// 같은 기준). map_editor.html에서 "나무 추가/삭제"로 점 하나씩 더하고 뺄 수 있다.
export const TREES = [[-428.9, -212.3], [-429.2, -186.8], [-411.9, -141.8], [-429.4, -49.5], [-427.4, -38.9], [-417.1, 18.3], [-429.1, 37.8], [-416.2, 71.5], [-403.2, 193.1], [-387.7, 197.9], [-392.7, 170.9], [-392.5, -205.2], [-394.5, -131.6], [-387.3, -87.5], [-390.5, -66.9], [-400.9, -39], [-396.3, 28.7], [-372.6, 37], [-412.7, 203], [-360.2, -180.8], [-377.1, -144], [-375, -112.3], [-378.4, -90.3], [-360.7, 31.3], [-368.3, 38.4], [-337, -192.7], [-345, -170.8], [-310.5, -36], [-336.8, 72.5], [-329.9, -206.7], [-315.4, -178], [-321.2, -139.3], [-316, 21.7], [-284.1, 3.3], [-285.5, 24.3], [-282, 56.7], [-268.6, 155], [-417.5, 219.5], [-259.8, -65.5], [-273, 54.5], [-211.2, 168.3], [-387.4, 241.3], [-240, -60.2], [-243.1, -12], [-350.5, 59.7], [-238.8, 65.9], [-237.1, 157.8], [-228.3, 147], [-248.4, 174.5], [-262.5, 139.5], [-189.6, -174.3], [-207.1, -24.5], [-200.6, 186.8], [-173.1, -174.7], [-191.8, 9], [-247, 142.9], [-188.8, -117.7], [-160.1, -174], [-147.5, -173.6], [-155.8, 195.8], [-132.9, -173.6], [-125.9, 26.2], [-135.8, 47.5], [-137.4, 63.9], [-137.7, 160.4], [-170.3, 176.8], [-222.1, 181.7], [-121.1, -173.2], [-170.3, 156.4], [-114.5, -13.3], [-149.3, 176.9], [-175.2, 192.6], [-17.4, -155.1], [-264.3, 170], [-156.7, 145.4], [-138.3, 196.3], [-101, -168.6], [-22.5, -27.7], [-65.9, 93.5], [-33.2, -153.5], [-506.1, -304.1], [-53.3, -42], [-186.7, 170.8], [-10.8, -34.5], [-40.9, 10.9], [-206.7, 153.8], [3.8, -145.7], [-84.5, -164.3], [23.2, -17.4], [30.4, -22.9], [1.4, -38.7], [46.5, -157.7], [27.9, 4.8], [24.9, -34.2], [-189.2, 148.1], [-213, 140], [-228.9, 165.2], [728.8, -4.0], [791.7, -80.4], [615.8, 14.1], [487.5, 54.3], [805.9, -68.9], [600.4, -30.4], [584.9, -12.8], [681.2, -40.1], [877.6, -68.9], [725.8, 5.1], [562.9, -23.2], [716.8, -64.3], [495.4, 25.4], [683.5, -6.8], [729.8, -37.4], [675.3, -60.3], [478.9, 8.0], [759.5, -68.1], [622.9, -51.6], [812.1, -92.1], [602.9, 19.6], [685.0, -15.1], [742.7, -20.4], [521.9, 18.6], [631.8, -17.8], [504.2, 13.0], [606.0, -39.9], [811.3, -77.7], [877.0, -86.2], [708.7, -27.8], [752.2, -67.5], [654.7, -53.2], [637.0, -54.0], [867.3, -110.1], [753.5, -59.1], [842.2, -66.4], [547.2, 37.0], [878.2, -56.9], [694.8, -64.4], [574.4, 35.2], [691.6, -51.5], [642.9, -48.8], [505.4, 54.9], [672.8, -37.5], [620.7, 0.3], [487.6, 16.9], [486.2, 2.7], [656.6, -33.4], [833.1, -88.6], [697.1, -25.8], [807.3, -28.9], [558.0, 42.0], [804.0, -89.9], [661.5, -8.8], [487.4, 36.9], [772.8, -72.5], [560.3, -9.7], [552.3, -7.8], [868.9, -84.6], [615.1, -36.4], [866.9, -94.3], [788.4, -52.6], [662.2, 1.7], [593.8, 15.6], [768.4, -31.2], [735.1, 2.7], [615.0, -27.6], [582.2, 31.0], [709.1, -40.4], [621.4, 21.1], [731.1, -59.1], [803.6, -37.0], [862.4, -61.0], [839.6, -77.5], [844.8, -109.3], [579.6, -24.5], [561.2, 6.0], [555.8, 17.8], [817.1, -57.1], [823.1, -29.8], [820.2, -99.7], [532.9, 21.8], [802.3, -78.8], [842.0, -53.6], [543.7, 30.7], [833.9, -98.3], [688.6, -31.7], [757.2, -34.5], [826.7, -47.1], [847.0, -46.0], [-5610, 6220], [-5560, 6280], [-5510, 6340], [-5470, 6220], [-5590, 6380], [-5620, 5880], [-5550, 5810], [-5470, 5760], [-5600, 5690], [-5490, 5620], [-5780, 5850], [-5830, 5760], [-5920, 5810], [-5960, 5710], [-6120, 5780], [-6250, 5710], [-5150, 5860], [-4950, 5780], [-4850, 5650], [-4780, 5820], [-6920, 4420], [-7040, 4460], [-7150, 4390], [-7220, 4490], [-7080, 4560], [1690, 520], [1760, 470], [1840, 430], [1920, 380], [1990, 340], [1740, 610], [1830, 560], [1920, 500], [920, 1360], [990, 1320], [1050, 1280], [880, 1410], [-560, 1880], [-500, 1920], [-440, 1860], [-590, 1950]];

// ── 공원(PARKS) ──
// 바닥을 초록색 잔디로 칠한 네모난 구역 — x,z(중심), w(가로),d(세로)는 raw 단위, rotationDeg는
// 건물과 같은 방식(월드 기준, 0이면 가로=x축·세로=z축 그대로)으로 돌아간다. map_editor.html에서
// "공원 추가/삭제"로 다룬다.
export const PARKS = [
  { id: 7, name: "금옥소공원", pts: [[-403.5, 166.5], [-446, 201], [-420, 229], [-394, 202]] },
  { id: 2, x: -203.9, z: 165.8, w: 140, d: 70, rotationDeg: -4.1 },
  { id: 3, x: -485.4, z: -283.1, w: 20, d: 20, rotationDeg: 0 },
  { id: 4, name: "광화문광장", pts: [[-6524.3, -2724.9], [-6514.2, -3177.8], [-6524.3, -3394.2], [-6587, -3394.2], [-6609.2, -3374], [-6657.8, -3367.9], [-6653.7, -3194], [-6605.2, -3187.9], [-6599.1, -2955.4], [-6582.9, -2724.9]] },
  { id: 5, pts: [[-6463.1, -3269.8], [-6322.6, -3272.5], [-6325.9, -3395.6], [-6348.2, -3411.4], [-6469.1, -3397.3]] },
  { id: 6, name: "대현산배수지공원", pts: [[-535.66, -286.83], [-530.38, -256.29], [-520.59, -230.52], [-512.68, -212.67], [-511.92, -159.14], [-506.46, -121.46], [-497.98, -97.67], [-485.18, -59.99], [-483.67, -43.14], [-400.4, -45.2], [-373.7, -52.5], [-380.2, -70], [-343.4, -91.2], [-333.2, -83.8], [-292.7, -155.6], [-317.6, -289.1], [-186, -368.3], [-188.7, -395.9], [-192.4, -436.4], [-193.3, -586.4], [-187.8, -724.5], [-246.7, -784.3], [-394, -765], [-421.6, -579], [-452, -560.6], [-457.5, -510], [-453.8, -438.2], [-507.2, -345.2], [-555, -331.4], [-540, -300]] },
  { id: 8, name: "용산가족공원", pts: [[-5815, 5450], [-5420, 5450], [-5420, 5940], [-5665, 5940], [-5670, 5720], [-5835, 5720]] },
  { id: 9, name: "용산공원 반환부지", pts: [[-5080, 5450], [-4720, 5450], [-4720, 5920], [-5080, 5940]] },
  { id: 10, name: "용산어린이정원", pts: [[-7300, 4720], [-6520, 4880], [-6520, 5660], [-6950, 5480], [-7300, 5200]] },
  { id: 11, name: "동작대교 북단 녹지공원", pts: [[-5640, 6145], [-5425, 6145], [-5425, 6435], [-5640, 6435]] },
  { id: 12, name: "왜고개성지 녹지", pts: [[-7260, 4260], [-6800, 4120], [-6750, 4620], [-7320, 4620]] },
  { id: 13, name: "응봉체육공원", pts: [[1565, 555], [1760, 410], [2025, 255], [2160, 345], [1985, 515], [1750, 675], [1605, 760]] },
  { id: 14, name: "용비쉼터정원", pts: [[825, 1365], [1110, 1185], [1165, 1265], [1065, 1385], [885, 1415]] },
  { id: 15, name: "달맞이근린공원", pts: [[-655, 1790], [-415, 1755], [-345, 1895], [-560, 2065], [-685, 1985]] },
];

// 길 중간 횡단보도·신호등 — x,z(raw)는 도로 위 자리(가장 가까운 도로에 붙는다), signal: false면 신호등 없이 횡단보도만.
// 교차로 끝의 횡단보도·신호등은 여기가 아니라 ROAD_SEGMENTS의 crosswalkA/B·signalA/B로 켜고 끈다.
// map_editor.html의 "🚦 신호등 추가"로 다룬다.
export const CROSSWALKS = [
];

// 울타리 — a·b(raw 좌표 m)를 잇는 토막, type은 fence_types.js의 종류, base: false면 아래 돌 기단 없이.
// map_editor.html의 "🧱 울타리 추가"로 다룬다(종류는 fence_types.js에 계속 추가할 수 있다).
export const FENCES = [
  { a: [-2011.5, -2966], b: [-2017.6, -3041.2], type: "hanyang_wall", innerSide: 1 },
  { a: [-2017.6, -3041.2], b: [-2050.3, -3098.2], type: "hanyang_wall", innerSide: 1 },
  { a: [-2050.3, -3098.2], b: [-2088, -3155.3], type: "hanyang_wall", innerSide: 1 },
  { a: [-2088, -3155.3], b: [-2096.4, -3177.1], type: "hanyang_wall", innerSide: 1 },
  { a: [-2096.4, -3177.1], b: [-2089.2, -3326.4], type: "hanyang_wall", innerSide: 1 },
  { a: [-2089.2, -3326.4], b: [-2078.2, -3405.2], type: "hanyang_wall", innerSide: 1 },
  { a: [-2078.2, -3405.2], b: [-2080.7, -3509.6], type: "hanyang_wall", innerSide: 1 },
  { a: [-2080.7, -3509.6], b: [-2095.2, -3587.2], type: "hanyang_wall", innerSide: 1 },
  { a: [-2095.2, -3587.2], b: [-2100.1, -3664.9], type: "hanyang_wall", innerSide: 1 },
  { a: [-2100.1, -3664.9], b: [-2119.5, -3753.4], type: "hanyang_wall", innerSide: 1 },
  { a: [-2119.5, -3753.4], b: [-2141.3, -3811.7], type: "hanyang_wall", innerSide: 1 },
  { a: [-2141.3, -3811.7], b: [-2140.1, -3876], type: "hanyang_wall", innerSide: 1 },
  { a: [-2140.1, -3876], b: [-2165.6, -3941.5], type: "hanyang_wall", innerSide: 1 },
  { a: [-2165.6, -3941.5], b: [-2191.1, -3999.8], type: "hanyang_wall", innerSide: 1 },
  { a: [-2191.1, -3999.8], b: [-2189.9, -4075], type: "hanyang_wall", innerSide: 1 },
  { a: [-2189.9, -4075], b: [-2240.8, -4158.7], type: "hanyang_wall", innerSide: 1 },
  { a: [-2240.8, -4158.7], b: [-2231.1, -4278.8], type: "hanyang_wall", innerSide: 1 },
  { a: [-2231.1, -4278.8], b: [-2183.8, -4351.6], type: "hanyang_wall", innerSide: 1 },
  { a: [-6202.6, -4060.4], b: [-6205.3, -3794.1], type: "gyeongbok_wall" },
  { a: [-6205.3, -3794.1], b: [-6239, -3713.6], type: "gyeongbok_wall" },
  { a: [-6239, -3713.6], b: [-6321.7, -3690.7], type: "gyeongbok_wall" },
  { a: [-6321.7, -3690.7], b: [-6418.7, -3688.7], type: "gyeongbok_wall" },
  { a: [-6646.6, -3691.4], b: [-6842.8, -3695.3], type: "gyeongbok_wall" },
  { a: [-6842.8, -3695.3], b: [-6881.8, -3716.7], type: "gyeongbok_wall" },
  { a: [-6881.8, -3716.7], b: [-6949.3, -4303.7], type: "gyeongbok_wall" },
  { a: [-6949.3, -4303.7], b: [-6967.7, -4953.8], type: "gyeongbok_wall" },
  { a: [-6967.7, -4953.8], b: [-6956.9, -4985.6], type: "gyeongbok_wall" },
  { a: [-6956.9, -4985.6], b: [-6801.4, -5027.8], type: "gyeongbok_wall" },
  { a: [-6734, -5039.2], b: [-6602.9, -5042.7], type: "gyeongbok_wall" },
  { a: [-6602.9, -5042.7], b: [-6452, -5025.8], type: "gyeongbok_wall" },
  { a: [-6452, -5025.8], b: [-6230.9, -4990.6], type: "gyeongbok_wall" },
  { a: [-6230.9, -4990.6], b: [-6176.5, -4965.7], type: "gyeongbok_wall" },
  { a: [-6176.5, -4965.7], b: [-6135.1, -4919.3], type: "gyeongbok_wall" },
  { a: [-6135.1, -4919.3], b: [-6107.6, -4838.5], type: "gyeongbok_wall" },
  { a: [-6107.6, -4838.5], b: [-6096.4, -4730.5], type: "gyeongbok_wall" },
  { a: [-6096.4, -4730.5], b: [-6099.5, -4612.8], type: "gyeongbok_wall" },
  { a: [-6099.5, -4612.8], b: [-6124, -4507.9], type: "gyeongbok_wall" },
  { a: [-6124, -4507.9], b: [-6140.9, -4437], type: "gyeongbok_wall" },
  { a: [-6140.9, -4437], b: [-6180, -4314], type: "gyeongbok_wall" },
  { a: [-6180, -4314], b: [-6196.8, -4199.1], type: "gyeongbok_wall" },
  { a: [-6196.8, -4199.1], b: [-6203.3, -4121.7], type: "gyeongbok_wall" },
  { a: [-6801.4, -5027.8], b: [-6734, -5039.2], type: "gyeongbok_wall" },
  { a: [-2320.1, 4454.7], b: [-2300.2, 4439.6], type: "rail_sound" },
  { a: [-2300.2, 4439.6], b: [-2279.8, 4425.1], type: "rail_sound" },
  { a: [-2279.8, 4425.1], b: [-2258.7, 4411.8], type: "rail_sound" },
  { a: [-2258.7, 4411.8], b: [-2236.8, 4399.8], type: "rail_sound" },
  { a: [-2215.5, 4388.7], b: [-2194.0, 4377.3], type: "rail_sound" },
  { a: [-2194.0, 4377.3], b: [-2172.5, 4365.8], type: "rail_sound" },
  { a: [-2172.5, 4365.8], b: [-2151.0, 4354.3], type: "rail_sound" },
  { a: [-2151.0, 4354.3], b: [-2129.5, 4343.0], type: "rail_sound" },
  { a: [-2129.5, 4343.0], b: [-2107.9, 4331.7], type: "rail_sound" },
  { a: [-2107.9, 4331.7], b: [-2086.3, 4320.4], type: "rail_sound" },
  { a: [-2086.3, 4320.4], b: [-2064.7, 4309.2], type: "rail_sound" },
  { a: [-2064.7, 4309.2], b: [-2043.1, 4298.1], type: "rail_sound" },
  { a: [-2043.1, 4298.1], b: [-2021.5, 4286.9], type: "rail_sound" },
  { a: [-2021.5, 4286.9], b: [-1999.9, 4275.7], type: "rail_sound" },
  { a: [-1999.9, 4275.7], b: [-1978.2, 4264.5], type: "rail_sound" },
  { a: [-1978.2, 4264.5], b: [-1956.6, 4253.3], type: "rail_sound" },
  { a: [-5355, 6102], b: [-5120, 6100], type: "rail_sound" }, // 신동아아파트 북측 철도 방음벽
  { a: [-5120, 6100], b: [-4910, 6097], type: "rail_sound" }, // 신동아아파트 북측 철도 방음벽
  { a: [-6480, 5810], b: [-6210, 5915], type: "rail_sound" }, // 강촌아파트 북측 철도 방음벽
  { a: [-6210, 5915], b: [-5940, 6015], type: "rail_sound" }, // 강촌아파트 북측 철도 방음벽
  { a: [-7600, 5495], b: [-7345, 5500], type: "rail_sound" }, // 한강대우아파트 북측 철도 방음벽
  { a: [-7345, 5500], b: [-7120, 5572], type: "rail_sound" }, // 한강대우아파트 북측 철도 방음벽
];

// 지형 높이(단차) — 바깥 도로보다 높은 단지(지금은 금호파크힐스)를 표현한다. map_editor.html의 "⛰ 지형 높이"로 다룬다.
// TERRAIN_ZONES: 높이가 있는 구역의 외곽선(poly: [x, z] raw 꼭짓점들). 구역 밖은 높이 0(평평), 경계에는 옹벽이 선다.
// TERRAIN_POINTS: 구역 안의 높이 점 — h는 바깥 도로(=0) 기준 "층"(1층 = 3m), 점 사이는 부드럽게 이어진다.
//   출입구(도로가 구역 경계를 지나는 곳)에 h: 0인 점을 두면 옹벽 없이 경사로가 된다.
//   (2026-11-25 초안: 공개 고도·단지 배치를 바탕으로 한 추정치 — 정문=0층 기준, 체감에 맞게 ±0.5~1층씩 고치면 된다)
// 지형 단차 켜기/끄기 — false면 게임은 지금까지처럼 평지로 그리고(아래 구역·높이 점 데이터는 그대로 남음),
// 금호파크힐스 단지 높이·단차 설정은 place_금파힐통합.glb 자체 바닥면을 직접 사용하도록 전체 삭제했다.
export const TERRAIN_ENABLED = false;
export const TERRAIN_ZONES = [
];
export const TERRAIN_POINTS = [
];

// 평지·경사 구역 — 실제 지형(GameMap.glb)이 담지 못하는 단차(학교 운동장 같은 평지, 교문 진입로 같은 경사로)를 덮어쓴다.
// map_editor.html의 "⛰ 평지·경사 구역"으로 다룬다. pts: [x, z(, h)] raw 좌표 꼭짓점, h: 높이(우리집 기준 raw m — 에디터
// "위치+고도 뽑기"와 같은 기준). 꼭짓점 h가 없으면 구역 h, 둘 다 없으면 그 자리 실제 지형 높이. walls: false면 옹벽 없음.
// 가장자리에서 안팎 높이가 다르면 게임이 옹벽을 세우고, 캐릭터는 옹벽을 못 넘어 경사로로만 오르내린다.
export const TERRAIN_SHAPES = [
  { name: "구역 3", h: 40.1, pts: [[-7705.8, -9038.8, 42.3], [-7705.7, -9320.2, 42.3], [-7442, -9324.3, 42.3], [-7322.3, -9353.4, 43], [-7228.4, -9378.5, 43.6], [-7146.1, -9198.2, 43.6], [-7183.4, -9120.2, 43.6], [-7199, -9076.8, 43.6], [-7225.9, -9049.9, 43.6], [-7705.8, -8907.9, 42.3]] },
  { name: "구역 6", h: -22.9, pts: [[666.5, -484.9, -22.7], [769.3, -546.3, -24.4], [704.6, -643.6, -24.4], [643.7, -606, -24], [685.6, -538.9], [650.5, -518.8]] },
  { name: "구역 12", h: 0.05, walls: false, pts: [[-342.6, 124.7, 0.05], [-335.8, 134.1, -0.3], [-324.6, 147.7, 0.05], [-323.6, 111.4, 0.05], [-329.9, 57.3, 0.05], [-364.3, 77.8, 3.2], [-358.3, 103, 0.05]] },
  { name: "구역 14", h: 1.1, pts: [[-283.7, 122.8, -9.7], [-285, 150.3, -9.7], [-324.6, 147.9, -9.7], [-335.8, 134.1, -1.9], [-353.6, 146.4, -2.5], [-332.5, 154.4, -3.7], [-274.8, 173.4, -4.4], [-205, 192.1, -6.5], [-140.8, 208.3, -9.7], [-137, 136.3, -9.7], [-3.9, 144.7, -9.7], [-22.1, 116.9, -9.7], [-139.8, 110.4, -9.7], [-144.1, 114.8, -9.7], [-147.7, 130.9, -9.7]] },
  { name: "구역 16", h: -9.7, pts: [[-140.8, 208.3, -9.7], [0.7, 269.6, -17], [6.5, 211.3, -12], [-3.9, 144.7, -9.7], [-137, 136.3, -9.7]] },
  { name: "왕십리역 터(평지)", h: -39.3, pts: [[1992.2, -873.4], [2064.8, -885.1], [2054.6, -948.6], [2091.3, -954.5], [2073.1, -1067], [2053.9, -1063.9], [1991.3, -1450.4], [1984.1, -1464], [1979, -1480.9], [1974.5, -1497.9], [1970.4, -1515], [1890, -1502], [1901, -1434.3], [1832.7, -1423.2], [1856.7, -1274.7], [1866, -1276.1], [1891.6, -1117.5], [1903, -1098.6], [1916.4, -1080.1], [1925.8, -1063.9], [1931.7, -1044.1], [1942.6, -976.3], [1956.1, -977], [1958.9, -959.7], [1968.8, -934.7], [1977.7, -915.4], [1984.7, -872.1]] },
  { name: "왕십리역 육교 계단 터(평지)", h: -39.3, pts: [[1860.8, -1125.3], [1873.8, -1127.4], [1877.8, -1102.6], [1864.8, -1100.5]] },
  { name: "왕십리역 동쪽 길 1", pts: [[1970.4, -1515, -31.1], [1979, -1480.9, -28.7], [2004.1, -1485, -28.7], [1998.5, -1519.6, -31.1]] },
  { name: "왕십리역 동쪽 길 2", pts: [[1979, -1480.9, -28.7], [1984.1, -1464, -27.5], [2006.9, -1467.7, -27.5], [2004.1, -1485, -28.7]] },
  { name: "왕십리역 동쪽 길 3", pts: [[1984.1, -1464, -27.5], [1991.3, -1450.4, -26.5], [2009.2, -1453.3, -26.5], [2006.9, -1467.7, -27.5]] },
  { name: "왕십리역 동쪽 길 4", pts: [[1991.3, -1450.4, -26.5], [2035.7, -1176.4, -28.9], [2053.6, -1179.3, -28.9], [2009.2, -1453.3, -26.5]] },
  { name: "왕십리역 동쪽 길 5", pts: [[2035.7, -1176.4, -28.9], [2042.7, -1133.1, -31.6], [2060.6, -1136, -31.6], [2053.6, -1179.3, -28.9]] },
  { name: "왕십리역 동쪽 길 6", pts: [[2042.7, -1133.1, -31.6], [2053.9, -1063.9, -37.4], [2071.8, -1066.8, -37.4], [2060.6, -1136, -31.6]] },
  { name: "왕십리역 동쪽 비탈 1", walls: false, pts: [[1998.5, -1519.6, -31.1], [2009.2, -1453.3, -26.5], [2047.3, -1459.4], [2036.6, -1525.8]] },
  { name: "왕십리역 동쪽 비탈 2", walls: false, pts: [[2009.2, -1453.3, -26.5], [2053.6, -1179.3, -28.9], [2091.7, -1185.4], [2047.3, -1459.4]] },
  { name: "왕십리역 동쪽 비탈 3", walls: false, pts: [[2053.6, -1179.3, -28.9], [2060.6, -1136, -31.6], [2098.7, -1142.2], [2091.7, -1185.4]] },
  { name: "왕십리역 동쪽 비탈 4", walls: false, pts: [[2060.6, -1136, -31.6], [2071.8, -1066.8, -37.4], [2109.9, -1073], [2098.7, -1142.2]] },
  { name: "왕십리역 북쪽 내리막", pts: [[1938.1, -1663.7], [1970.4, -1515, -31.1], [1998.5, -1519.6, -31.1], [1974.2, -1669.6]] },
  { name: "왕십리역 북쪽 비탈", walls: false, pts: [[1974.2, -1669.6], [1998.5, -1519.6, -31.1], [2036.6, -1525.8]] },
  { name: "서울역 터(평지)", h: -33.6, pts: [[-7469.9, -303.4], [-7590, -303.4], [-7590, -142.7], [-7599.4, -120.9], [-7599.4, 431.4], [-7469.9, 431.4], [-7376.3, 431.4], [-7376.3, 75.7], [-7237.5, 67.1], [-7220.3, 47.6], [-7200, 19.5], [-7198.5, 5.5], [-7207.8, -17.9], [-7210.9, -80.3], [-7212.2, -381.4], [-7256.2, -381.4], [-7256.2, -333], [-7298.3, -333]] },
  { name: "서울역 선로 터", h: -36.8, pts: [[-7362.7, -751.1], [-7367.3, -641.9], [-7379.8, -548.3], [-7395.4, -485.9], [-7404.8, -454.7], [-7436, -407.9], [-7443.8, -386.1], [-7454.7, -348.6], [-7478.1, -314.3], [-7478.1, -267.5], [-7476.5, 75.7], [-7476.5, 437.6], [-7495.2, 443.9], [-7495.2, 590.5], [-7482.8, 746.5], [-7483.6, 762.1], [-7452.4, 938.4], [-7418.8, 941.5], [-7389.2, 1011.7], [-7367.3, 1074.1], [-7354.1, 1136.5], [-7350.2, 1222.3], [-7286.1, 1222.3], [-7284.7, 855.7], [-7280.8, 793.3], [-7274.5, 746.5], [-7267.5, 699.7], [-7254.2, 621.7], [-7244.1, 574.9], [-7233.9, 528.1], [-7213.7, 434.5], [-7207.4, 387.7], [-7199.6, 247.3], [-7237.1, 244.2], [-7237.1, 46.1], [-7288.6, 44.5], [-7288.6, -329.9], [-7303.2, -333], [-7303.2, -392.3], [-7302, -548.3], [-7304.2, -641.9], [-7305.7, -751.1]] },
  { name: "응봉역 터(평지)", h: -46.6, pts: [[1517.2, 669.8], [1478.4, 648.3], [1497.0, 614.7], [1501.9, 599.3], [1504.8, 572.8], [1490.7, 544.2], [1467.3, 543.9], [1462.4, 577.4], [1443.5, 605.0], [1378.1, 722.8], [1358.4, 769.9], [1334.7, 825.6], [1321.8, 863.7], [1322.3, 884.0], [1299.7, 933.0], [1278.9, 972.2], [1326.0, 998.4], [1352.0, 971.1], [1504.3, 693.1]] },
  { name: "한남역 큰길·선로 터(평지)", h: -43.1, pts: [[-2913.0, 5166.3], [-2873.6, 5098.1], [-2823.0, 5023.2], [-2793.6, 4988.4], [-2749.1, 4943.6], [-2642.4, 4854.7], [-2475.4, 4708.1], [-2351.3, 4629.5], [-2106.6, 4465.2], [-2059.9, 4434.5], [-1965.7, 4374.5], [-1942.8, 4358.6], [-1897.9, 4325.3], [-1854.5, 4290.2], [-1833.5, 4271.8], [-1813.1, 4252.7], [-1793.2, 4233.0], [-1755.1, 4192.2], [-1737.0, 4171.0], [-1684.7, 4105.5], [-1667.9, 4083.1], [-1652.0, 4060.2], [-1637.2, 4036.5], [-1610.2, 3987.6], [-1585.2, 3937.7], [-1502.9, 3760.3], [-1440.6, 3635.3], [-1416.4, 3585.0], [-1256.8, 3228.0], [-1151.0, 3000.0], [-1279.8, 2983.7], [-1322.4, 3087.5], [-1366.2, 3190.9], [-1389.0, 3242.2], [-1459.9, 3394.9], [-1517.7, 3522.8], [-1574.1, 3651.3], [-1663.2, 3857.4], [-1686.1, 3908.7], [-1710.4, 3959.3], [-1735.6, 4009.4], [-1749.1, 4034.1], [-1763.6, 4058.1], [-1779.5, 4081.2], [-1796.6, 4103.4], [-1814.8, 4124.9], [-1853.0, 4166.0], [-1872.9, 4185.8], [-1893.3, 4205.0], [-1914.6, 4223.2], [-1937.5, 4239.5], [-1961.9, 4253.4], [-2136.3, 4343.8], [-2260.1, 4409.9], [-2283.8, 4424.9], [-2351.7, 4474.8], [-2374.9, 4490.4], [-2399.0, 4504.9], [-2422.4, 4520.4], [-2466.0, 4555.7], [-2573.8, 4645.6], [-2616.4, 4682.1], [-2658.2, 4719.6], [-2781.6, 4834.2], [-2821.4, 4873.8], [-2859.5, 4915.0], [-2878.0, 4936.1], [-2895.9, 4957.7], [-2912.9, 4980.1], [-2928.9, 5003.1], [-2943.8, 5026.9], [-2957.8, 5051.2], [-3010.1, 5150.6]] }, // 서빙고로·선로·강변북로(서쪽 방향)가 지나는 강변 평지
  { name: "한남역 강변 둔치", h: -50.1, pts: [[-1151.0, 3000.0], [-1258.7, 3232.3], [-1415.5, 3583.0], [-1443.3, 3640.7], [-1500.5, 3755.3], [-1581.3, 3929.5], [-1609.8, 3986.8], [-1625.0, 4015.1], [-1641.0, 4042.8], [-1658.3, 4069.6], [-1677.1, 4095.5], [-1716.6, 4145.9], [-1736.8, 4170.8], [-1757.7, 4195.0], [-1779.3, 4218.6], [-1801.6, 4241.5], [-1824.7, 4263.7], [-1848.5, 4285.1], [-1873.0, 4305.6], [-1923.7, 4344.8], [-1949.7, 4363.5], [-1976.2, 4381.4], [-2057.3, 4432.8], [-2110.8, 4468.0], [-2351.9, 4629.9], [-2255.4, 4568.7], [-2152.5, 4513.4], [-2049.5, 4447.0], [-1965.3, 4398.2], [-1895.1, 4340.0], [-1829.5, 4293.1], [-1773.4, 4262.3], [-1750.0, 4243.5], [-1671.4, 4152.7], [-1612.2, 4063.8], [-1578.5, 4007.8], [-1520.8, 3883.9], [-1421.3, 3694.2], [-1282.1, 3415.8], [-1217.8, 3296.4], [-1137.0, 3135.1], [-1082.7, 3031.8]] }, // 강변북로(동쪽 방향) 고가 밑
  { name: "한남역 장문로 입구", walls: false, pts: [[-2404.6, 4509.8, -43.1], [-2403.9, 4394.8], [-2365.9, 4394.1], [-2366.6, 4510.8, -43.1]] },
  { name: "한남역 지하 통로·1번 출구 마당", h: -49.5, pts: [[-2237.0, 4350.9], [-2216.9, 4390.0], [-2219.7, 4391.5], [-2204.3, 4421.3], [-2189.4, 4413.6], [-2186.5, 4419.2], [-2201.5, 4426.9], [-2194.1, 4441.2], [-2179.1, 4433.5], [-2176.3, 4439.1], [-2191.2, 4446.8], [-2190.9, 4447.3], [-2199.7, 4451.8], [-2228.4, 4396.0], [-2233.1, 4398.4], [-2253.2, 4359.2]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-354.3, 1971.7], [-381.2, 1999.3], [-354.4, 2031.7, -47], [-326.8, 2003.5, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-381.2, 1999.3], [-409.4, 2026.8], [-383.1, 2059.5, -47], [-354.4, 2031.7, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-409.4, 2026.8], [-440.1, 2054], [-413.5, 2086.5, -47], [-383.1, 2059.5, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-440.1, 2054], [-473.1, 2079.3], [-446.2, 2111.5, -47], [-413.5, 2086.5, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-473.1, 2079.3], [-507, 2102.5], [-479.9, 2134.6, -47], [-446.2, 2111.5, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-507, 2102.5], [-542, 2124.8], [-514.6, 2156.7, -47], [-479.9, 2134.6, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-542, 2124.8], [-578.5, 2146.3], [-550.8, 2177.8, -47], [-514.6, 2156.7, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-578.5, 2146.3], [-616.2, 2167.2], [-588, 2198.3, -47], [-550.8, 2177.8, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-616.2, 2167.2], [-652.1, 2187.2], [-624, 2218.4, -47], [-588, 2198.3, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-652.1, 2187.2], [-684.5, 2206.8], [-657.1, 2238.7, -47], [-624, 2218.4, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-684.5, 2206.8], [-713.2, 2227.3], [-687.7, 2260.6, -47], [-657.1, 2238.7, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-1044.8, 2535.7], [-1065.4, 2576.1], [-1031.4, 2600.8, -47], [-1011.9, 2561.8, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-1065.4, 2576.1], [-1084.1, 2617.4], [-1049, 2640.6, -47], [-1031.4, 2600.8, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-1084.1, 2617.4], [-1102.9, 2661.5], [-1066.2, 2682, -47], [-1049, 2640.6, -47]] },
  { name: "옥수역 두무개길 비탈", walls: false, pts: [[-1102.9, 2661.5], [-1117, 2699.2], [-1080.4, 2719.7, -47], [-1066.2, 2682, -47]] },
  { name: "옥수역 동쪽 선로 터", h: -45, pts: [[153.2, 1674.9], [105.7, 1699.6], [119.4, 1725.2], [166.5, 1700.7]] },
  { name: "옥수역 동쪽 선로 터", h: -45, pts: [[105.7, 1699.6], [58.7, 1726.5], [74, 1751.1], [119.4, 1725.2]] },
  { name: "옥수역 동쪽 선로 터", h: -47, pts: [[58.7, 1726.5], [13.8, 1758], [31.7, 1780.8], [74, 1751.1]] },
  { name: "옥수역 동쪽 선로 터", h: -47, pts: [[13.8, 1758], [-27.6, 1792.4], [-8.7, 1814.4], [31.7, 1780.8]] },
  { name: "옥수역 동쪽 선로 터", h: -47, pts: [[-27.6, 1792.4], [-68, 1825.8], [-50.5, 1849], [-8.7, 1814.4]] },
  { name: "옥수역 동쪽 선로 터", h: -47, pts: [[-68, 1825.8], [-111.8, 1855.2], [-95.1, 1879], [-50.5, 1849]] },
  { name: "옥수역 동쪽 선로 터", h: -47, pts: [[-111.8, 1855.2], [-153.6, 1892.8], [-132.4, 1912.5], [-95.1, 1879]] },
  { name: "옥수역 동쪽 선로 터", h: -47, pts: [[-153.6, 1892.8], [-189.2, 1932.7], [-167.7, 1952.1], [-132.4, 1912.5]] },
  { name: "옥수역 동쪽 선로 터", h: -47, pts: [[-189.2, 1932.7], [-225.8, 1969.6], [-206.1, 1990.8], [-167.7, 1952.1]] },
  { name: "옥수역 동쪽 선로 터", h: -47, pts: [[-225.8, 1969.6], [-265.1, 2004.9], [-246, 2026.7], [-206.1, 1990.8]] },
  { name: "옥수역 동쪽 선로 터", h: -47, pts: [[-265.1, 2004.9], [-305.2, 2040.2], [-285.9, 2061.8], [-246, 2026.7]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-326.8, 2003.5], [-354.4, 2031.7], [-262.2, 2143.2], [-229.3, 2116.6]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-354.4, 2031.7], [-383.1, 2059.5], [-294.6, 2169.2], [-262.2, 2143.2]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-383.1, 2059.5], [-413.5, 2086.5], [-326.7, 2192.9], [-294.6, 2169.2]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-413.5, 2086.5], [-446.2, 2111.5], [-358.7, 2215.8], [-326.7, 2192.9]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-446.2, 2111.5], [-479.9, 2134.6], [-390.3, 2240.3], [-358.7, 2215.8]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-479.9, 2134.6], [-514.6, 2156.7], [-421.2, 2265.4], [-390.3, 2240.3]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-514.6, 2156.7], [-550.8, 2177.8], [-451.9, 2290.2], [-421.2, 2265.4]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-550.8, 2177.8], [-588, 2198.3], [-480.9, 2316.5], [-451.9, 2290.2]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-588, 2198.3], [-624, 2218.4], [-510.9, 2343.9], [-480.9, 2316.5]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-624, 2218.4], [-657.1, 2238.7], [-542.7, 2372], [-510.9, 2343.9]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-657.1, 2238.7], [-687.7, 2260.6], [-647.6, 2313.1], [-615.6, 2287.1]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-687.7, 2260.6], [-722.7, 2285.1], [-681.9, 2338.8], [-647.6, 2313.1]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-722.7, 2285.1], [-759.6, 2307.3], [-716, 2364.7], [-681.9, 2338.8]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-759.6, 2307.3], [-799.9, 2330.4], [-750.5, 2391.5], [-716, 2364.7]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-799.9, 2330.4], [-837.3, 2355.7], [-784, 2419.2], [-750.5, 2391.5]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-837.3, 2355.7], [-869.8, 2380.6], [-816.7, 2446.2], [-784, 2419.2]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-869.8, 2380.6], [-902.7, 2409], [-850.1, 2473.3], [-816.7, 2446.2]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-902.7, 2409], [-933.5, 2441.2], [-883.4, 2500.9], [-850.1, 2473.3]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-933.5, 2441.2], [-965.1, 2482.2], [-916.8, 2531.3], [-883.4, 2500.9]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-965.1, 2482.2], [-989.9, 2521.5], [-852.3, 2645.2], [-829.3, 2620.2]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-989.9, 2521.5], [-1011.9, 2561.8], [-870.6, 2673.7], [-852.3, 2645.2]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-1011.9, 2561.8], [-1031.4, 2600.8], [-887.3, 2705.7], [-870.6, 2673.7]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-1031.4, 2600.8], [-1049, 2640.6], [-908.6, 2733.7], [-887.3, 2705.7]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-1049, 2640.6], [-1066.2, 2682], [-927.3, 2759.8], [-908.6, 2733.7]] },
  { name: "옥수역 강변 터", h: -47, pts: [[-1066.2, 2682], [-1080.4, 2719.7], [-948.9, 2793.3], [-927.3, 2759.8]] },
  { name: "옥수역 북쪽 길", pts: [[-1046.5, 2069.5, -44.4], [-1035, 2116.5, -45.1], [-948.3, 2092.4, -44.7], [-958.4, 2051.2, -44.2]] },
  { name: "옥수역 북쪽 길", pts: [[-1035, 2116.5, -45.1], [-1021.4, 2161.7, -45.9], [-935.7, 2134.2, -45.4], [-948.3, 2092.4, -44.7]] },
  { name: "옥수역 북쪽 길", pts: [[-1021.4, 2161.7, -45.9], [-1005.7, 2206.9, -46.6], [-921.7, 2174.8, -46.1], [-935.7, 2134.2, -45.4]] },
  { name: "옥수역 북쪽 길", pts: [[-1005.7, 2206.9, -46.6], [-985.2, 2252.3, -47], [-904.7, 2212.2, -46.7], [-921.7, 2174.8, -46.1]] },
  { name: "옥수역 사거리 터(평지)", h: -47, pts: [[-1012, 2228], [-640, 2226], [-632, 2256], [-700, 2300], [-797, 2358], [-850, 2396], [-905, 2446], [-962, 2424], [-1010, 2330]] },
  { name: "옥수역 밑 한강 둔치", h: -55.5, pts: [[-609.1, 2294.6], [-641.6, 2320.9], [-579.9, 2401.7], [-542.7, 2372]] },
  { name: "옥수역 밑 한강 둔치", h: -55.5, pts: [[-641.6, 2320.9], [-675.9, 2346.6], [-613.8, 2428.4], [-579.9, 2401.7]] },
  { name: "옥수역 밑 한강 둔치", h: -55.5, pts: [[-675.9, 2346.6], [-710.1, 2372.6], [-647.4, 2455.1], [-613.8, 2428.4]] },
  { name: "옥수역 밑 한강 둔치", h: -55.5, pts: [[-710.1, 2372.6], [-744.3, 2399.2], [-679, 2480.2], [-647.4, 2455.1]] },
  { name: "옥수역 밑 한강 둔치", h: -55.5, pts: [[-744.3, 2399.2], [-777.6, 2426.8], [-709.4, 2508.2], [-679, 2480.2]] },
  { name: "옥수역 밑 한강 둔치", h: -55.5, pts: [[-777.6, 2426.8], [-810.5, 2453.9], [-741.1, 2539.7], [-709.4, 2508.2]] },
  { name: "옥수역 밑 한강 둔치", h: -55.5, pts: [[-810.5, 2453.9], [-843.9, 2480.9], [-766.8, 2575.3], [-741.1, 2539.7]] },
  { name: "옥수역 밑 한강 둔치", h: -55.5, pts: [[-843.9, 2480.9], [-877.1, 2508.5], [-800.2, 2600.2], [-766.8, 2575.3]] },
  { name: "옥수역 밑 한강 둔치", h: -55.5, pts: [[-877.1, 2508.5], [-909.9, 2538.3], [-829.3, 2620.2], [-800.2, 2600.2]] },
  { name: "옥수역 서쪽 길·선로 터", pts: [[-1080.4, 2719.7, -47], [-1275, 2984.3, -43.1], [-1151, 3000, -43.1], [-948.9, 2793.3, -47]] },
  { name: "옥수역 서쪽 길·선로 터", pts: [[-948.9, 2793.3, -47], [-1151, 3000, -43.1], [-1082.7, 3031.8, -50.1]] },
  { name: "옥수역 서쪽 비탈", walls: false, pts: [[-1080.4, 2719.7, -47], [-1117, 2699.2], [-1312, 2950], [-1275, 2984.3, -43.1]] },
  { name: "옥수역 동쪽 끝 비탈", walls: false, pts: [[-258.7, 1944.7], [-326.8, 2003.5, -47], [-299.7, 2035, -47], [-231.6, 1976.2, -47]] },
  { name: "옥수역 동쪽 끝 비탈", walls: false, pts: [[-286.1, 1912.9], [-354.3, 1971.7], [-326.8, 2003.5, -47], [-258.7, 1944.7]] },
  { name: "옥수역 동쪽 끝 비탈", walls: false, pts: [[-212, 1998.9, -47], [-280.1, 2057.7, -47], [-229.3, 2116.6, -47], [-161.1, 2057.8]] },
  { name: "옥수역 둔치 자전거길", pts: [[-615.6, 2287.1, -47], [-639.3, 2306.6, -47], [-633.2, 2314.4, -47], [-609.1, 2294.6, -47]] },
  { name: "옥수역 둔치 자전거길", pts: [[-639.3, 2306.6, -47], [-668, 2328.3, -49.8], [-662.1, 2336.3, -49.8], [-633.2, 2314.4, -47]] },
  { name: "옥수역 둔치 자전거길", pts: [[-668, 2328.3, -49.8], [-697.4, 2350.6, -52.7], [-691.4, 2358.5, -52.7], [-662.1, 2336.3, -49.8]] },
  { name: "옥수역 둔치 자전거길", pts: [[-697.4, 2350.6, -52.7], [-726.8, 2372.9, -55.5], [-720.7, 2380.7, -55.5], [-691.4, 2358.5, -52.7]] },
  { name: "옥수역 둔치 자전거길", pts: [[-726.8, 2372.9, -55.5], [-765.1, 2403.5, -55.5], [-758.8, 2411.1, -55.5], [-720.7, 2380.7, -55.5]] },
  { name: "옥수역 둔치 자전거길", pts: [[-765.1, 2403.5, -55.5], [-916.8, 2531.3, -55.5], [-909.9, 2538.3, -55.5], [-758.8, 2411.1, -55.5]] },
];

// 교차로 구역 — 신금호역 교차로처럼 도로 여러 개가 넓게 모이는 복잡한 다지 교차로를 하나의 구역으로 묶는다.
// map_editor.html의 "⭕ 교차로 구역"으로 원형(8각형) 생성 후 꼭짓점을 끌어 원하는 모양으로 조절할 수 있다.
export const INTERSECTION_ZONES = [
  { name: "신금호역 교차로", sidewalk: 10, pts: [[-534.4, -5.9], [-559.2, 16.2], [-572.8, 15.5], [-595.7, 14.4], [-607, 13], [-598.5, -14], [-597.5, -21], [-591, -34], [-586.5, -47.1], [-563.2, -46.4], [-533.5, -41.6]] },
];

// 아파트 단지(지상) 구역 — map_editor.html의 "🅿️ 아파트 단지"로 다룬다.
// 구역 내부에서 기존 건물·도로·공원·울타리를 피해 주차선·주차 차량·조경수·화단·보안등·벤치를 InstancedMesh로 자동 생성한다.
export const APT_COMPLEXES = [
  { name: "구축아파트 단지 1", style: "oldapt", pts: [[1166.1, -1438.5], [947.1, -1550.7], [1010, -1651.8], [1293, -1496.7], [1235.4, -1390.1]] },
  { name: "구축아파트 단지 2", style: "oldapt", seed: 2, pts: [[2021.7, -1979.3], [2331.7, -1932.8], [2387.1, -2015.8], [2108.4, -2162.5]] },
  { name: "구축아파트 단지 3", style: "oldapt", seed: 3, pts: [[1904.7, -2072], [2020.7, -2041.8], [2077.4, -2161.5], [2018.4, -2187], [1964.6, -2262.7], [1925.9, -2193.9], [1903.4, -2138.4]] },
  { name: "구축아파트 단지 4", style: "villa", seed: 4, pts: [[2006.3, -1928.6], [1976.7, -1859.3], [1975.7, -1865.8], [2157.1, -1865.3], [2164.2, -1901.1]] },
  { name: "신동아아파트(서빙고)", style: "oldapt", seed: 5, pts: [[-5360, 6155], [-4760, 6155], [-4760, 6390], [-5360, 6390]] },
  { name: "강촌아파트(이촌)", style: "oldapt", seed: 6, pts: [[-6490, 5880], [-6075, 6060], [-6155, 6300], [-6535, 6115]] },
  { name: "한강대우아파트(이촌)", style: "oldapt", seed: 7, pts: [[-7615, 5545], [-7350, 5560], [-7295, 5785], [-7615, 5675]] },
  { name: "파크타워아파트(이촌)", style: "oldapt", seed: 8, pts: [[-7390, 5130], [-7185, 5130], [-7185, 5340], [-7360, 5330]] },
  { name: "서울숲한신더휴아파트", style: "oldapt", seed: 9, pts: [[1485, -145], [1935, -145], [1955, 165], [1745, 325], [1515, 395], [1465, 165]] },
  { name: "응봉대림1차아파트", style: "oldapt", seed: 10, pts: [[1075, 325], [1355, 325], [1395, 625], [1125, 665]] },
  { name: "서울숲푸르지오아파트", style: "oldapt", seed: 11, pts: [[-350, 1440], [30, 1400], [10, 1690], [-285, 1810]] },
  { name: "옥수하이츠아파트", style: "oldapt", seed: 12, pts: [[-1320, 2380], [-1045, 2360], [-1075, 2730], [-1350, 2710]] },
  { name: "옥수삼성아파트", style: "oldapt", seed: 13, pts: [[-1485, 1955], [-1225, 1955], [-1210, 2275], [-1485, 2275]] },
];

// 강(물) — map_editor.html의 "💧 강 추가"로 다룬다. 고도 구역처럼 수면이 차지할 영역을
// 다각형(pts)으로 그린다. 꼭짓점의 세 번째 값은 그 자리 고수부지(둔치) 폭이다(없으면 bankWidth).
// depth=주변 땅보다 몇 m 아래, waterDrop=고수부지보다 수면이 더 낮은 턱.
// 게임이 이 다각형에서 강바닥·고수부지(옹벽으로 도시 지면과 분리)·수면을 자동으로 만든다.
// ROAD_SEGMENTS에 bridge: true를 주면 그 도로는 이 강을 가로지르는 다리로 다룬다
// (교각 자동 생성, 도로·차선 높이가 강 쪽으로 안 꺼짐).
// 한강·중랑천·청계천 등 지도에 나오는 하천은 river_data.js(tools/make_rivers.py 자동 생성)가 따로 깔아 준다 —
// 여기 WATERS는 그 위에 손으로 더 그리고 싶은 물만 넣는다(2026-12-07 손으로 그린 강 1~3은 자동 하천으로 바꿈).
export const WATERS = [
];

// 자동 주택가 구역 — map_editor.html의 "🏘️ 자동 주택가 구역"으로 다룬다. 게임은 이 다각형 안에만 실제 성동구 주택가처럼
// 필로티 빌라(4·5층)·다가구·단독·연립·골목길·전봇대·주차 차·주택가 콘크리트 바닥을 자동으로 채운다(그 밖은 비워 둔다).
// style: "town" = 주택가(shops: 큰길가 상가·1층 가게 섞기, apts: 5층 소규모 아파트 섞기)
//        "oldapt" = 15층 구축 대단지(apt_complexes.js 단지 생성기) / "empty" = 비우기(다른 구역 안에 구멍)
export const FILL_ZONES = [
  { name: "주택가 1", style: "town", shops: true, apts: true, offices: "few", floors: [4, 7], pts: [[-1335.9, -973.1], [-1282.9, -946.2], [-1204.2, -1124.8], [-1135.6, -1091], [-1076.3, -1227.1], [-1005.6, -1190.3], [-965, -1287.8], [-584.8, -930.2], [-576.9, -942.6], [-613, -1008], [-448.3, -1031.7], [-526.2, -1144.5], [-485.3, -1203.2], [-487.9, -1247.8], [-497.1, -1259.6], [-329.3, -1325.1], [-242.8, -1306.8], [-134.1, -1335.6], [-149.8, -1472.6], [-151.1, -1490.9], [-44.9, -1481.8], [-41, -1528.9], [-346.4, -1584], [-294, -1797.6], [-421.1, -1827.8], [-527.3, -1835.6], [-716, -1827.8], [-1014.8, -1780.6], [-1094.8, -1795], [-1014.8, -1754.4], [-1031.9, -1653.5], [-1118.4, -1438.5], [-1191.8, -1278.6], [-1253.4, -1155.4]] },
  { name: "사무 구역 2", style: "office", floors: [5, 9], pts: [[-1329.4, -1177.3], [-1279.8, -1156.6], [-1064.5, -1626.9], [-1029.6, -1856.9], [-1090.6, -1851.5], [-1103.7, -1723.4], [-1116.8, -1674.9]] },
  { name: "사무 구역 3", style: "office", floors: [10, 20], pts: [[-953.8, -1924], [-973.5, -2062.9], [-1093.9, -2052.6], [-1087.4, -1908.7]] },
  { name: "주택가 4", style: "town", shops: true, apts: true, offices: "some", floors: [5, 15], pts: [[-1175.8, -2693.5], [-1208.3, -3181.1], [-1600.3, -3027.5], [-1841.6, -2961.5], [-1829.8, -2916.2], [-1869.2, -2839.3], [-1953.9, -2689.6]] },
  { name: "신금호역 3번출구 블록(자동 채움 비움)", style: "empty", pts: [[-556.33, -120.66], [-506.64, -120.67], [-498.92, -97.67], [-486.31, -59.99], [-487.43, -40.16], [-556.31, -40.15]] },
  { name: "신금호교회 블록(자동 채움 비움)", style: "empty", pts: [[-556.36, -286.03], [-539.8, -286.04], [-533.77, -256.29], [-522.47, -229.53], [-514.19, -212.67], [-513.43, -159.13], [-507.4, -120.67], [-556.33, -120.66]] },
  { name: "옥수역 자리", style: "empty", pts: [[-1060, 2050], [-945, 2050], [-885, 2205], [-630, 2205], [-270, 1930], [-215, 2100], [-600, 2470], [-800, 2650], [-1010, 2900], [-1130, 2860], [-1000, 2560], [-1015, 2330], [-1010, 2230]] },
  { name: "용산소방서·베르디움 오피스 구역", style: "office", floors: [10, 20], pts: [[-7350, 3220], [-7020, 3295], [-7220, 3600], [-7465, 3585]] },
  { name: "용리단길 상가·주택가", style: "town", shops: true, apts: false, offices: "some", floors: [3, 6], pts: [[-7160, 3660], [-6890, 3440], [-6825, 3895], [-7225, 4245], [-7415, 4000]] },
  { name: "남영동·숙대입구 상가·주택가", style: "town", shops: true, apts: true, offices: "some", floors: [4, 10], pts: [[-7265, 1640], [-6930, 1640], [-6865, 2660], [-7265, 2660]] },
  { name: "청파동 주택가", style: "town", shops: true, apts: true, offices: "few", floors: [4, 7], pts: [[-7685, 1520], [-7425, 1520], [-7415, 2650], [-7685, 2650]] },
  { name: "이촌1동 상가·주택가", style: "town", shops: true, apts: true, offices: "few", floors: [4, 8], pts: [[-7295, 5570], [-6990, 5665], [-6890, 5940], [-7255, 5790]] },
  { name: "보광·서빙고동 주택가", style: "town", shops: true, apts: true, offices: "few", floors: [4, 7], pts: [[-4290, 5420], [-3680, 5140], [-3160, 5180], [-3620, 5750], [-4195, 5930]] },
];

// ── 바닥 구역: 이 다각형 안은 바닥 재질이 바뀐다 ──────────────────────
// kind "dirt"    = 흙마당(마사토). 광화문~흥례문 좌우처럼 다져진 흙바닥.
// kind "bakseok" = 박석(薄石). 근정전 조정(朝廷)에 깐 울퉁불퉁한 돌바닥 — 어도보다 밝고 거칠다.
// 가운데를 지나는 판석 길(어도)은 여기가 아니라 ROAD_SEGMENTS 에 kind:"palace" 로 넣는다.
// pts 는 PLACES 와 같은 raw 좌표다. 맵 에디터에서 그려 넣고 고칠 수 있다.
// ※ 아래 경복궁 구역은 건물 좌표에서 어림잡아 넣은 출발점이다 — 에디터에서 실제 모델에 맞춰 다듬으면 된다.
export const GROUND_ZONES = [
  { name: "광화문 앞마당", kind: "dirt", pts: [[-6600, -3700], [-6465, -3700], [-6465, -3872], [-6600, -3872]] },
  { name: "흥례문 앞마당", kind: "dirt", pts: [[-6604.4, -3886.9], [-6464.7, -3886.2], [-6461.1, -3998.9], [-6603.7, -3999.3]] },
  { name: "근정전 조정(박석)", kind: "bakseok", pts: [[-6611.4, -4013.5], [-6451.4, -4012.8], [-6448.7, -4199.7], [-6605.5, -4201.7]] },
];

// 선로(기찻길) — pts(raw m)를 지나는 곡선, tracks=선로 수, gap=선로 간격, width=자갈 바닥 전체 폭(없으면 자동),
// fence=울타리 종류(fence_types.js, "none"이면 없음), fenceSide=both/left/right, wire: false면 전차선 없음, elev=땅에서 띄우는 높이.
// map_editor.html의 "🚆 선로 추가"로 다룬다(모양은 railway.js). 왕십리역 선로 끝에 붙이면 레일이 이어진다.
export const RAILWAYS = [
  { name: "왕십리역~응봉역 선로", pts: [[2027.9, -879.2], [2036, -770], [2041, -650], [2050, -540], [2072, -410], [2095, -290], [2102, -185], [2093, -65], [2066, 45], [2022, 138], [1965, 215], [1893, 296], [1813, 357], [1730, 415], [1647, 482], [1560.6, 566], [1488.2, 653.4]], tracks: 6, endTracks: 2, mergeLen: 330, gap: 6, fence: "rail_chain", bridgeStyle: "girder" }, // 역을 나서면 6선이 가운데 2선으로 모인다(실제처럼 복선)
  { name: "왕십리역 북쪽 선로", pts: [[1925.0, -1507.7], [1904, -1625], [1888, -1725], [1878, -1840]], tracks: 6, gap: 5.6, fence: "rail_chain" },
  { name: "서울역 북쪽 선로", pts: [[-7326.2, -751.1], [-7337, -850], [-7382, -965], [-7462, -1075], [-7580, -1180]], tracks: 3, gap: 5.6, fence: "rail_chain" },
  // 실제 경원선·경의중앙선 노선(응봉→옥수→한남→서빙고→이촌→용산삼각선→남영→서울역)을 네이버 지도 선로에 맞춰 따라가는 복선(경의중앙선·ITX-청춘·KTX가 함께 쓴다)
  { name: "서울역~한남역 선로", pts: [[-7316.9, 1222.3], [-7315, 1380], [-7312, 1600], [-7310, 1950], [-7310, 2410], [-7315, 2720], [-7335, 3040], [-7410, 3320], [-7520, 3620], [-7620, 3950], [-7660, 4350], [-7630, 4800], [-7530, 5200], [-7340, 5480], [-6975, 5602], [-6600, 5745], [-6200, 5900], [-5850, 6035], [-5550, 6090], [-5180, 6085], [-4786, 6077], [-4400, 6060], [-4000, 5970], [-3600, 5810], [-3250, 5570], [-2985.0, 5225.0], [-2900.0, 5085.0], [-2800.0, 4968.0], [-2700.0, 4866.0], [-2600.0, 4762.0], [-2500.0, 4661.0], [-2400.0, 4573.0], [-2300.0, 4498.0], [-2219.0, 4445.0]], tracks: 6, endTracks: 2, mergeLen: 420, gap: 6, fence: "rail_chain", bridgeStyle: "girder", bridgeZones: [{"name":"동작대교 북단 철교","x":-5700,"z":6070,"r":75,"elev":8.5},{"name":"용산삼각선 한강대로 철교","x":-7540,"z":3680,"r":95,"elev":8.5}] },
  { name: "옥수역~응봉역 선로", pts: [[-607.7, 2317.8], [-500, 2222], [-400, 2137], [-300, 2055], [-200, 1965], [-120, 1880], [-60, 1838], [52, 1748], [213, 1660], [420, 1585], [720, 1435], [1020, 1230], [1180, 1130], [1262, 1052], [1303.8, 986.1]], tracks: 4, endTracks: 2, mergeLen: 240, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },
  { name: "옥수역~한남역 선로", pts: [[-888.2, 2543.2], [-938, 2596], [-1000, 2680], [-1045, 2748], [-1092, 2812], [-1160, 2898], [-1240, 3000], [-1325, 3205], [-1415, 3400], [-1505, 3600], [-1600, 3820], [-1650, 3932], [-1700, 4036], [-1750, 4116], [-1801, 4178], [-1853, 4232], [-1928.8, 4295.5]], tracks: 4, endTracks: 2, mergeLen: 220, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },
  { name: "3호선 옥수역 북쪽 고가", pts: [[-1024.3, 1826], [-1022, 1879.9], [-1018.7, 1929.8], [-1013.8, 1980.1], [-1007, 2030.1], [-997.9, 2076.2]], tracks: 2, gap: 5.6, fence: "none", bridge: true, yA: -28.1 },
  { name: "3호선 동호대교 철교", pts: [[-863.4, 2385.9], [-835, 2440], [-803, 2500], [-750.9, 2600.2], [-715.9, 2667.1], [-590.1, 2904.9], [-300, 3425], [-11.5, 3929.8]], tracks: 2, gap: 5.6, fence: "none", bridge: true, bridgeStyle: "truss", bridgeColor: "#d0702c", trussFrom: 240, yB: -48.5 },
];

// 왕십리~서울역 사이 간이역(승강장 플랫폼 돌멩이 1동씩) — 응봉역·옥수역은 별도 GLB 역사가 있어 제외.
// 향후 PLACES에 같은 역의 실제 GLB 모델이 추가되면 간이 승강장은 자동으로 생략된다.
export const SIMPLE_RAIL_STATIONS = [
  { name: "한남역", station: "한남", line: "경의중앙선", color: "#77C4A3", x: -2143, z: 4390, len: 185, width: 4.8 },
  { name: "서빙고역", station: "서빙고", line: "경의중앙선", color: "#77C4A3", x: -4786, z: 6077, len: 185, width: 4.8 },
  { name: "이촌역", station: "이촌", line: "경의중앙선", color: "#77C4A3", x: -6975, z: 5602, len: 185, width: 4.8 },
  { name: "남영역", station: "남영", line: "1호선", color: "#0052A4", x: -7310, z: 2410, len: 185, width: 4.8 },
];
