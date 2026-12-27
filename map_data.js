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
  { id: 25, name: "국가대표태권NEW", floors: 4, type: "학원", x: 117.4, z: -98 }, // 건물은 id 26(place_논골상가.glb) 안에 있다
  { id: 26, name: "NEW웰빙마트", floors: 4, type: "중형마트", x: 106.6, z: -153.5, model: "models/place_논골상가.glb", rotationDeg: 0, terrain: "baked" },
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
  { id: 225, name: "금호초등학교", floors: 5, type: "학교", x: -561.6, z: 336.6, y: -25.40, model: "models/place_금호초열린금호.glb", rotationDeg: 0, terrain: "baked" }, // [금호초블록] 학교·열린금호교육문화관·유치원·금호산길 상가·성덕주택 — tools/make_geumho
  { id: 227, name: "성동중앙교회", floors: 5, type: "기타", x: 41.3, z: 213.1, y: 1, model: "models/place_성동중앙교회.glb", rotationDeg: -1.3, scaleRatio: 2 },
  { id: 231, name: "", floors: 1, type: "버스정류장", x: 48.9, z: -551.1, model: "models/asset_버스정류장.glb", rotationDeg: -61.9, stopId: "04560" },
  { id: 232, name: "", floors: 1, type: "버스정류장", x: 64.2, z: -280.3, model: "models/asset_버스정류장.glb", rotationDeg: 89.9, stopId: "04672" },
  { id: 234, name: "", floors: 1, type: "버스정류장", x: -44.4, z: -777.7, model: "models/asset_버스정류장.glb", rotationDeg: -94.4, stopId: "04276" },
  { id: 235, name: "", floors: 15, type: "버스정류장", x: 94.7, z: -251.6, model: "models/asset_버스정류장.glb", rotationDeg: -92, stopId: "04846" },
  { id: 236, name: "", floors: 1, type: "버스정류장", x: -94.5, z: -179, model: "models/asset_버스정류장.glb", rotationDeg: -179.2, stopId: "04515" },
  { id: 237, name: "성동구보건소 금호분소", floors: 5, type: "보건소", x: -393.1, z: 14.9, model: "models/place_성동구보건소금호분소.glb", rotationDeg: -1.9, scaleRatio: 1.5 },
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
  { id: 291, name: "", floors: 1, type: "버스정류장", x: -642.6, z: 309, model: "models/asset_버스정류장.glb", rotationDeg: -90.1, stopId: "04741" },
  { id: 292, name: "", floors: 1, type: "버스정류장", x: -642.6, z: 410, model: "models/asset_버스정류장.glb", rotationDeg: -90.1, stopId: "04667" },
  { id: 293, name: "", floors: 1, type: "버스정류장", x: -656.6, z: 419.3, model: "models/asset_버스정류장.glb", rotationDeg: 89.9, stopId: "04551" },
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
  { id: 541, name: "금남시장", floors: 15, type: "상가", x: -255.4, z: 1034.5, model: "models/place_금남시장.glb", rotationDeg: -2.6 },
  { id: 542, name: "신라호텔·장충체육관", floors: 20, type: "기타", x: -2478, y: -21.73, z: -425, model: "models/place_신라호텔_장충체육관.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" }, // 호텔 언덕 전체(본관·영빈관·면세점·주차타워·정문)와 체육관
  { id: 543, name: "대한민국역사박물관", floors: 15, type: "박물관", x: -6395, z: -3331.9, model: "models/place_대한민국역사박물관.glb", rotationDeg: 1, scaleRatio: 1.7 },
  { id: 544, name: "남평화상가", floors: 15, type: "아파트", x: -1846.9, z: -2482.2, model: "models/place_남평화상가.glb", scaleRatio: 1.5 },
  { id: 545, name: "남평화상가", floors: 15, type: "아파트", x: -2235.2, z: -2769.3, model: "models/place_동대문종합시장.glb", rotationDeg: 2.2, scaleRatio: 1.2 },
  { id: 546, name: "평화시장", floors: 15, type: "아파트", x: -2477.8, z: -2561.1, model: "models/place_평화시장.glb", rotationDeg: 1.1, scaleRatio: 1.7 },
  { id: 547, name: "광화문교보빌딩", floors: 15, type: "상가", x: -6389.6, z: -2818.9, model: "models/place_광화문교보빌딩.glb", scaleRatio: 1.5 },
  { id: 548, name: "KT광화문빌딩", floors: 15, type: "상가", x: -6391.2, z: -3038.3, model: "models/place_kt광화문빌딩.glb", scaleRatio: 1.7 },
  { id: 550, name: "주한미국대사관", floors: 15, type: "상가", x: -6392.9, z: -3212.2, model: "models/place_주한미국대사관.glb", rotationDeg: 1.2, scaleRatio: 1.4 },
  { id: 552, name: "이순신장군동상", floors: 15, type: "기타", x: -6532, z: -2815, model: "models/place_이순신장군동상.glb", rotationDeg: 1.2, scaleRatio: 1.5 },
  { id: 553, name: "세종대왕동상", floors: 15, type: "기타", x: -6543.5, z: -3158, model: "models/place_세종대왕동상.glb", rotationDeg: 1.2, scaleRatio: 1.4 },
  { id: 554, name: "광화문역", floors: 1, type: "지하철역", x: -6583.6, z: -2760.7, model: "models/place_신금호역5.glb", station: "광화문", line: "5호선" },
  { id: 555, name: "종각역", floors: 1, type: "지하철역", x: -5665.4, z: -2680.4, model: "models/place_신금호역5.glb", station: "종각", line: "1호선" },
  { id: 556, name: "종로3가역", floors: 1, type: "지하철역", x: -4413.6, z: -2729.2, model: "models/place_신금호역5.glb", station: "종로3가", line: "1호선" },
  { id: 557, name: "을지로4가역", floors: 1, type: "지하철역", x: -3578.7, z: -2072, model: "models/place_신금호역5.glb", station: "을지로4가", line: "2호선" },
  { id: 558, name: "동대문역사문화공원역", floors: 1, type: "지하철역", x: -2361, z: -1688.2, model: "models/place_신금호역5.glb", rotationDeg: 77.2, station: "동대문역사문화공원", line: "4호선" },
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
  { id: 570, name: "동대입구역", floors: 1, type: "지하철역", x: -2600, z: -746, model: "models/place_왕십리역3.glb", rotationDeg: -175.7, station: "동대입구", line: "3호선" },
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
  { id: 603, name: "동십자각", floors: 3, type: "", x: -6214.9, z: -3730.5, model: "models/place_경복궁_동십자각.glb", rotationDeg: 0.7, scaleRatio: 1.5 },
  { id: 605, name: "국립현대미술관", floors: 3, type: "", x: -6013.3, z: -4244.3, model: "models/place_국립현대미술관.glb", rotationDeg: -3.5, scaleRatio: 1.5 },
  { id: 606, name: "서울시청", floors: 15, type: "기타", x: -6362.5, z: -2001.1, model: "models/place_서울시청.glb", rotationDeg: -1.8, scaleRatio: 1.4 },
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
  { id: 663, name: "N서울타워", floors: 1, type: "기타", x: -4961.3, y: 0.53, z: 580.6, model: "models/place_N서울타워.glb", rotationDeg: 0, scaleRatio: 1.56, terrain: "baked" }, // 남산 정상 전체(케이블카 승강장·봉수대·팔각정·타워·플라자·송신탑·아래 광장·숲)
  { id: 664, name: "반얀트리 서울", floors: 20, type: "기타", x: -3201.1, z: 738.2, model: "models/place_반얀트리서울.glb", rotationDeg: 0, terrain: "baked" },
  { id: 426, name: "청계벽산아파트", floors: 1, type: "기타", x: 1061.79, z: -2469.05, y: 0.3, model: "models/place_청계벽산아파트.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" }, // 단지 전체(101~110동·주차장·놀이터·관리사무소) — tools/make_cheonggye
  { id: 665, name: "청계벽산상가", floors: 1, type: "기타", x: 1061.79, z: -2469.05, y: 0.3, noLabel: true, model: "models/place_청계벽산상가.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" }, // 상가 세 곳(위 단지와 같은 자리) — 간판 그림은 cheonggye_shop_editor.html에서 바꾼다
  { id: 666, name: "그랜드 하얏트 서울", floors: 20, type: "기타", x: -3702.8, z: 2519.5, model: "models/place_그랜드하얏트서울.glb", rotationDeg: 0, terrain: "baked" },
  { id: 670, name: "용산역", floors: 1, x: -8230, z: 4340, model: "models/place_용산역_경부선.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },
  { id: 671, name: "용산역", floors: 1, x: -8230, z: 4340, model: "models/place_용산역_광장.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },
  { id: 674, name: "용산역", floors: 1, x: -8082, z: 4442.2, model: "models/place_용산역_출구.glb", rotationDeg: 0, terrain: "baked", type: "지하철역", station: "용산", line: "1호선", exitNo: 1 },
  { id: 672, name: "용산역", floors: 1, x: -8230, z: 4340, model: "models/place_용산역_간판.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },
  { id: 673, name: "용산선 터널", floors: 1, x: -7760, z: 3190, model: "models/place_용산선_터널.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },
  { id: 675, name: "남영역", floors: 2, x: -7312, z: 2480, model: "models/place_남영역.glb", rotationDeg: 0, terrain: "baked", type: "지하철역", station: "남영", line: "1호선", exitNo: 1 },
  { id: 539, name: "광화문", floors: 3, type: "", x: -6545.3, z: -3695.4, model: "models/valued/place_경복궁_광화문.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 540, name: "근정전", floors: 3, type: "", x: -6524.3, z: -4143.4, model: "models/valued/place_경복궁_근정전.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 593, name: "흥례문", floors: 3, type: "", x: -6535.1, z: -3878.4, model: "models/valued/place_경복궁_흥례문.glb", rotationDeg: 177.25, scaleRatio: 1.62 }, // [경복궁]
  { id: 594, name: "근정문", floors: 3, type: "", x: -6528.5, z: -4014.8, model: "models/valued/place_경복궁_근정문.glb", rotationDeg: -2.75, scaleRatio: 1.743 }, // [경복궁]
  { id: 595, name: "", floors: 3, type: "", x: -6580.3, z: -4114.1, model: "models/place_경복궁_근정문행각좌.glb", rotationDeg: -2.75, scaleRatio: 1.743, y: 0, noBox: true, terrain: "baked" }, // [경복궁]
  { id: 596, name: "", floors: 3, type: "", x: -6466.3, z: -4108.6, model: "models/place_경복궁_근정문행각우.glb", rotationDeg: -2.75, scaleRatio: 1.743, y: 0, noBox: true, terrain: "baked", doorReach: 5 }, // [경복궁]
  { id: 597, name: "수정전", floors: 3, type: "", x: -6668, z: -4228.6, model: "models/place_경복궁_수정전.glb", rotationDeg: -92.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 598, name: "사정전", floors: 3, type: "", x: -6517.3, z: -4243.4, model: "models/place_경복궁_사정전.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 599, name: "용성문", floors: 3, type: "", x: -6628.9, z: -3800.2, model: "models/valued/place_경복궁_용성문.glb", rotationDeg: -92.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 600, name: "유화문", floors: 3, type: "", x: -6613.8, z: -3980.4, model: "models/valued/place_경복궁_유화문.glb", rotationDeg: 87.25, scaleRatio: 1.82 }, // [경복궁]
  { id: 601, name: "경회루", floors: 3, type: "", x: -6660, z: -4363.4, model: "models/place_경복궁_경회루.glb", rotationDeg: -2.75, scaleRatio: 1.5 }, // [경복궁] 배율은 경회루바닥면 난간 안에 들어가게 맞춤
  { id: 602, name: "협생문", floors: 3, type: "", x: -6447.7, z: -3794.8, model: "models/valued/place_경복궁_협생문.glb", rotationDeg: -92.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 604, name: "건춘문", floors: 3, type: "", x: -6204.5, z: -4080, model: "models/valued/place_경복궁_건춘문.glb", rotationDeg: 177.25, scaleRatio: 1.56 }, // [경복궁]
  { id: 607, name: "강녕전", floors: 3, type: "", x: -6514, z: -4325.9, model: "models/place_경복궁_강녕전.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 608, name: "만춘전", floors: 3, type: "", x: -6467.6, z: -4249.3, model: "models/place_경복궁_만춘전.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 609, name: "천추전", floors: 3, type: "", x: -6564.5, z: -4253.8, model: "models/place_경복궁_천추전.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 612, name: "융문루", floors: 3, type: "", x: -6431.5, z: -4087.9, model: "models/place_경복궁_융문루.glb", rotationDeg: 177.25, scaleRatio: 1.743 }, // [경복궁]
  { id: 613, name: "향오문", floors: 3, type: "", x: -6516.7, z: -4276.5, model: "models/valued/place_경복궁_향오문.glb", rotationDeg: -2.75, scaleRatio: 1.75 }, // [경복궁]
  { id: 614, name: "사정문", floors: 3, type: "", x: -6518.2, z: -4217.4, model: "models/place_경복궁_사정문.glb", rotationDeg: -2.75, scaleRatio: 1.82, doorReach: 6 }, // [경복궁]
  { id: 615, name: "사정문행각", floors: 3, type: "", x: -6518.2, z: -4217.7, model: "models/place_경복궁_사정문행각.glb", rotationDeg: -2.75, scaleRatio: 1.918, y: 0.3, noBox: true, terrain: "baked", doorReach: 3 }, // [경복궁]
  { id: 616, name: "흥례문서행각", floors: 3, type: "", x: -6538.2, z: -3937.7, model: "models/place_경복궁_흥례문서행각.glb", rotationDeg: 177.25, scaleRatio: 1.82, y: 4, noBox: true, terrain: "baked", doorReach: 4 }, // [경복궁]
  { id: 617, name: "기별청", floors: 3, type: "", x: -6612.3, z: -4004.9, model: "models/place_경복궁_기별청.glb", rotationDeg: 87.25, scaleRatio: 1.82 }, // [경복궁]
  { id: 618, name: "서행각", floors: 3, type: "", x: -6592.5, z: -4312.2, model: "models/place_경복궁_서행각.glb", rotationDeg: -2.75, scaleRatio: 1.636 }, // [경복궁]
  { id: 619, name: "연소당", floors: 3, type: "", x: -6593.5, z: -4291.4 }, // [경복궁] 이름표만(같은 행각 모델이 이미 서 있다)
  { id: 620, name: "청심당", floors: 3, type: "", x: -6473.6, z: -4274.4, model: "models/place_경복궁_청심당.glb", rotationDeg: -2.75, scaleRatio: 1.76 }, // [경복궁]
  { id: 621, name: "", floors: 3, type: "", x: -6524.7, z: -3936.4, model: "models/place_경복궁_흥례문동행각.glb", rotationDeg: 177.25, scaleRatio: 1.8, y: 4, noBox: true, terrain: "baked", doorReach: 4 }, // [경복궁]
  { id: 622, name: "응지당", floors: 3, type: "", x: -6559.6, z: -4341.3, model: "models/place_경복궁_응지당.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 623, name: "흥안당", floors: 3, type: "", x: -6434.3, z: -4309.9, model: "models/place_경복궁_흥안당.glb", rotationDeg: -2.75, scaleRatio: 1.724 }, // [경복궁]
  { id: 624, name: "연생전", floors: 3, type: "", x: -6460.1, z: -4302.5, model: "models/place_경복궁_연생전.glb", rotationDeg: -92.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 625, name: "연길당", floors: 3, type: "", x: -6465.3, z: -4334.8, model: "models/place_경복궁_연길당.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 626, name: "수경당", floors: 3, type: "", x: -6436.4, z: -4269.8 }, // [경복궁] 이름표만(같은 행각 모델이 이미 서 있다)
  { id: 627, name: "계광당", floors: 3, type: "", x: -6433.2, z: -4335.8 }, // [경복궁] 이름표만(같은 행각 모델이 이미 서 있다)
  { id: 628, name: "협선당", floors: 3, type: "", x: -6594.5, z: -4270.4 }, // [경복궁] 이름표만(같은 행각 모델이 이미 서 있다)
  { id: 629, name: "용신당", floors: 3, type: "", x: -6595.4, z: -4251.6, model: "models/place_경복궁_용신당.glb", rotationDeg: -2.75, scaleRatio: 1.609 }, // [경복궁]
  { id: 630, name: "사정전동행각", floors: 3, type: "", x: -6437.4, z: -4244.7, model: "models/place_경복궁_사정전동행각.glb", rotationDeg: -2.75, scaleRatio: 1.615, doorReach: 4 }, // [경복궁]
  { id: 631, name: "건순당", floors: 3, type: "", x: -6558.2, z: -4278.5, model: "models/place_경복궁_건순당.glb", rotationDeg: -2.75, scaleRatio: 1.681 }, // [경복궁]
  { id: 632, name: "양의문", floors: 3, type: "", x: -6512.6, z: -4357.2, model: "models/place_경복궁_양의문.glb", rotationDeg: -2.75, scaleRatio: 1.75, doorReach: 6 }, // [경복궁]
  { id: 700, name: "경성전", floors: 3, type: "", x: -6566.6, z: -4310.1, model: "models/place_경복궁_경성전.glb", rotationDeg: 87.25, scaleRatio: 1.56 }, // [경복궁]
  { id: 701, name: "보의당", floors: 3, type: "", x: -6538.3, z: -4358.9, model: "models/place_경복궁_보의당.glb", rotationDeg: 177.25, scaleRatio: 1.681 }, // [경복궁]
  { id: 702, name: "승순당", floors: 3, type: "", x: -6485.5, z: -4356.1, model: "models/place_경복궁_승순당.glb", rotationDeg: 177.25, scaleRatio: 1.751 }, // [경복궁]
  { id: 703, name: "흠경각", floors: 3, type: "", x: -6576, z: -4365.4, model: "models/place_경복궁_흠경각.glb", rotationDeg: 177.25, scaleRatio: 1.56 }, // [경복궁]
  { id: 704, name: "함원전", floors: 3, type: "", x: -6573.9, z: -4408.1, model: "models/place_경복궁_함원전.glb", rotationDeg: 177.25, scaleRatio: 1.56 }, // [경복궁]
  { id: 705, name: "함홍각", floors: 3, type: "", x: -6543.2, z: -4395.6, model: "models/place_경복궁_함홍각.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 706, name: "원길헌", floors: 3, type: "", x: -6477.1, z: -4386.5, model: "models/place_경복궁_원길헌.glb", rotationDeg: -2.75, scaleRatio: 1.65 }, // [경복궁]
  { id: 707, name: "교태전", floors: 3, type: "", x: -6510.8, z: -4397.8, model: "models/place_경복궁_교태전.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 708, name: "융무루", floors: 3, type: "", x: -6617, z: -4095.8, model: "models/place_경복궁_융무루.glb", rotationDeg: -2.75, scaleRatio: 1.743 }, // [경복궁]
  { id: 709, name: "내소주방", floors: 3, type: "", x: -6403, z: -4313.9, model: "models/place_경복궁_외소주방.glb", rotationDeg: -2.75, scaleRatio: 1.42 }, // [경복궁]
  { id: 710, name: "자경전", floors: 3, type: "", x: -6379.8, z: -4459, model: "models/place_경복궁_자경전.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 711, name: "영추문", floors: 3, type: "", x: -6927, z: -4190, model: "models/valued/place_경복궁_영추문.glb", rotationDeg: -82.1, scaleRatio: 1.56, doorsOpen: true }, // [경복궁] 문짝이 열린 채로 내보내진 모델
  { id: 712, name: "신무문", floors: 3, type: "", x: -6730, z: -5024, model: "models/valued/place_경복궁_신무문.glb", rotationDeg: -166, scaleRatio: 1.56 }, // [경복궁]
  { id: 713, name: "영제교", floors: 3, type: "", x: -6533.6, z: -3933.6, model: "models/place_경복궁_영제교.glb", rotationDeg: -2.75, scaleRatio: 1.56, y: -0.11, terrain: "baked" }, // [경복궁] 모델 상판이 원점보다 2.7m 위라 그만큼 내렸다
  { id: 714, name: "경회지", floors: 3, type: "", x: -6660, z: -4363.4, model: "models/place_경복궁_경회지.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁]
  { id: 715, name: "향원지", floors: 3, type: "", x: -6515.5, z: -4820, model: "models/place_경복궁_향원지.glb", rotationDeg: 0, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁]
  { id: 716, name: "북쪽물길", floors: 3, type: "", x: -6640, z: -4530, model: "models/place_경복궁_북쪽물길.glb", rotationDeg: 0, scaleRatio: 1.56, y: -0.31, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁]
  { id: 717, name: "향원정", floors: 3, type: "", x: -6515.5, z: -4820, model: "models/place_경복궁_향원정.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁] 섬 위(북쪽 계단이 취향교 쪽)
  { id: 718, name: "취향교", floors: 3, type: "", x: -6507, z: -4856.7, model: "models/place_경복궁_취향교.glb", rotationDeg: 164.77, scaleRatio: 1.56, y: -4.37, terrain: "baked" }, // [경복궁] 돌 교대가 있는 +Z 끝이 북쪽 물가
  { id: 719, name: "금천", floors: 3, type: "", x: -6533.6, z: -3933.6, model: "models/place_경복궁_금천.glb", rotationDeg: -2.75, scaleRatio: 1.56, y: 4, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁]
  { id: 720, name: "품계석", floors: 3, type: "", x: -6527.6, z: -4055, model: "models/place_경복궁_품계석.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁]
  { id: 721, name: "경회루바닥면", floors: 3, type: "", x: -6696.8, z: -4365.1, model: "models/place_경복궁_경회루바닥면.glb", rotationDeg: -2.75, scaleRatio: 1.33, y: -0.27, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁]
  { id: 722, name: "자선당", floors: 3, type: "", x: -6391, z: -4242.1, model: "models/place_경복궁_자선당.glb", rotationDeg: -2.75, scaleRatio: 1.5 }, // [경복궁]
  { id: 723, name: "비현각", floors: 3, type: "", x: -6329.4, z: -4239.7, model: "models/place_경복궁_비현각.glb", rotationDeg: 87.25, scaleRatio: 1.5 }, // [경복궁]
  { id: 724, name: "외소주방", floors: 3, type: "", x: -6345.3, z: -4310.9, model: "models/place_경복궁_내소주방.glb", rotationDeg: 177.25, scaleRatio: 1.65 }, // [경복궁]
  { id: 725, name: "협경당", floors: 3, type: "", x: -6348.7, z: -4457.7, model: "models/place_경복궁_협경당.glb", rotationDeg: -2.75, scaleRatio: 1.62 }, // [경복궁]
  { id: 726, name: "청연루", floors: 3, type: "", x: -6358.8, z: -4447.7, model: "models/place_경복궁_청연루.glb", rotationDeg: -2.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 727, name: "복안당", floors: 3, type: "", x: -6396.3, z: -4478.7, model: "models/place_경복궁_복안당.glb", rotationDeg: -92.75, scaleRatio: 1.56 }, // [경복궁]
  { id: 728, name: "자경전행각", floors: 3, type: "", x: -6369, z: -4431.4, model: "models/place_경복궁_자경전행각.glb", rotationDeg: -2.75, scaleRatio: 1.7 }, // [경복궁]
  { id: 729, name: "흥복전", floors: 3, type: "", x: -6515.3, z: -4529.3, model: "models/place_경복궁_흥복전.glb", rotationDeg: 0.35, scaleRatio: 1.62 }, // [경복궁]
  { id: 731, name: "동궁행각", floors: 3, type: "", x: -6362.8, z: -4217.2, model: "models/place_경복궁_동궁행각.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 732, name: "소주방행각", floors: 3, type: "", x: -6367.5, z: -4287, model: "models/place_경복궁_소주방행각.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 733, name: "교태전행각", floors: 3, type: "", x: -6574.1, z: -4362.5, model: "models/place_경복궁_교태전행각.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 734, name: "흥복전바깥행각", floors: 3, type: "", x: -6515.7, z: -4520.9, model: "models/place_경복궁_흥복전바깥행각.glb", rotationDeg: 0.35, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 735, name: "흥례문앞담", floors: 3, type: "", x: -6536.8, z: -3825.1, model: "models/place_경복궁_흥례문앞담.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 736, name: "유화문이음", floors: 3, type: "", x: -6609.6, z: -3998.8, model: "models/place_경복궁_유화문이음.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 737, name: "행각이음북", floors: 3, type: "", x: -6517.7, z: -4244.7, model: "models/place_경복궁_행각이음북.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 738, name: "계조당 터", floors: 3, type: "", x: -6394.6, z: -4003.5, model: "models/place_경복궁_터_계조당.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁] 기단 윤곽만(건물 GLB가 오면 바꾼다)
  { id: 739, name: "건청궁 터", floors: 3, type: "", x: -6503.2, z: -4963.8, model: "models/place_경복궁_터_건청궁.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁] 기단 윤곽만(건물 GLB가 오면 바꾼다)
  { id: 740, name: "집옥재 터", floors: 3, type: "", x: -6645.9, z: -4983.7, model: "models/place_경복궁_터_집옥재.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁] 기단 윤곽만(건물 GLB가 오면 바꾼다)
  { id: 741, name: "태원전 터", floors: 3, type: "", x: -6867, z: -4832.4, model: "models/place_경복궁_터_태원전.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁] 기단 윤곽만(건물 GLB가 오면 바꾼다)
  { id: 742, name: "함화당·집경당 터", floors: 3, type: "", x: -6546.9, z: -4679.6, model: "models/place_경복궁_터_함화당집경당.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁] 기단 윤곽만(건물 GLB가 오면 바꾼다)
  { id: 743, name: "장고 터", floors: 3, type: "", x: -6642.3, z: -4710, model: "models/place_경복궁_터_장고.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁] 기단 윤곽만(건물 GLB가 오면 바꾼다)
  { id: 744, name: "영훈당 터", floors: 3, type: "", x: -6464.1, z: -4683.6, model: "models/place_경복궁_터_영훈당.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁] 기단 윤곽만(건물 GLB가 오면 바꾼다)
  { id: 745, name: "생물방 터", floors: 3, type: "", x: -6328.8, z: -4353.3, model: "models/place_경복궁_터_생물방.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁] 기단 윤곽만(건물 GLB가 오면 바꾼다)
  { id: 746, name: "제수합 터", floors: 3, type: "", x: -6300.1, z: -4522.6, model: "models/place_경복궁_터_제수합.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁] 기단 윤곽만(건물 GLB가 오면 바꾼다)
  { id: 747, name: "경복궁 주차장", floors: 3, type: "", x: -6259.4, z: -3931.9, model: "models/place_경복궁_주차장.glb", rotationDeg: -2.75, scaleRatio: 1.56, noBox: true, terrain: "baked" }, // [경복궁]
  { id: 748, name: "국립고궁박물관", floors: 3, type: "", x: -6776.2, z: -3801.7 }, // [경복궁] 자리만(회색 바닥). 나중에 GLB를 넣는다
  { id: 749, name: "국립민속박물관", floors: 3, type: "", x: -6218.3, z: -4676.4 }, // [경복궁] 자리만(회색 바닥). 나중에 GLB를 넣는다
  { id: 750, name: "흥복전담", floors: 3, type: "", x: -6506.7, z: -4514.5, model: "models/place_경복궁_흥복전담.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 751, name: "소주방담", floors: 3, type: "", x: -6370.2, z: -4333.7, model: "models/place_경복궁_소주방담.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 752, name: "동궁담", floors: 3, type: "", x: -6368.3, z: -4165.4, model: "models/place_경복궁_동궁담.glb", rotationDeg: -2.75, scaleRatio: 1.56, doorReach: 1.3, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 753, name: "자경전담", floors: 3, type: "", x: -6358.3, z: -4477.3, model: "models/place_경복궁_자경전담.glb", rotationDeg: -2.75, scaleRatio: 1.56, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] tools/make_gyeongbok
  { id: 754, name: "취향교문", floors: 3, type: "", x: -6501.3, z: -4877.6, model: "models/place_경복궁_취향교문.glb", rotationDeg: 164.77, scaleRatio: 1.56, doorReach: 1.4, noLabel: true, noBox: true, terrain: "baked" }, // [경복궁] 북쪽 끝 일각문과 목책(통로가 다리 위까지 가면 물에 빠진다)
  { id: 676, name: "이촌역", floors: 1, x: -6919.1, z: 5618.4, model: "models/place_이촌역.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },
  { id: 677, name: "이촌건널목 초소", floors: 1, x: -7244, z: 5498.5, model: "models/place_이촌건널목_초소.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },
  { id: 678, name: "이촌역", floors: 1, x: -7005.8, z: 5566.5, model: "models/place_이촌역_출구.glb", rotationDeg: 0, terrain: "baked", type: "지하철역", station: "이촌", line: "경의중앙선", exitNo: 5 },
  { id: 679, name: "서빙고역", floors: 1, x: -4886.1, z: 6067.4, model: "models/place_서빙고역.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },
  { id: 680, name: "서빙고역 앞", floors: 1, x: -4663.3, z: 6009.8, model: "models/place_서빙고역앞.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },
  { id: 681, name: "서빙고역", floors: 1, x: -4801.5, z: 6019.3, model: "models/place_서빙고역_출구.glb", rotationDeg: 0, terrain: "baked", type: "지하철역", station: "서빙고", line: "경의중앙선", exitNo: 1 },
  { id: 682, name: "보광동 언덕 옹벽", floors: 1, x: -3400, z: 5622, model: "models/place_보광언덕.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },
  { id: 760, name: "광화문광장 블록", floors: 1, type: "기타", x: -6651.2, z: -3120.8, model: "models/place_광화문광장블록.glb", rotationDeg: 0, terrain: "baked", noBox: true, noLabel: true }, // [광화문블록]
  { id: 761, name: "광화문광장 블록 간판", floors: 1, type: "기타", x: -6651.2, z: -3120.8, model: "models/place_광화문광장블록_간판.glb", rotationDeg: 0, terrain: "baked", noBox: true, noLabel: true }, // [광화문블록]
  { id: 549, name: "정부서울청사", floors: 5, type: "상가", x: -6736.9, z: -3516.1, noBox: true }, // [광화문블록]
  { id: 762, name: "정부서울청사 별관", floors: 5, type: "상가", x: -6753.3, z: -3279.6, noBox: true }, // [광화문블록]
  { id: 551, name: "세종문화회관", floors: 6, type: "상가", x: -6608.4, z: -3112.2, noBox: true }, // [광화문블록]
  { id: 559, name: "현대해상 광화문사옥", floors: 5, type: "상가", x: -6608.3, z: -2838.4, noBox: true }, // [광화문블록]
  { id: 763, name: "포시즌스호텔서울", floors: 5, type: "상가", x: -6736.7, z: -2737.5, noBox: true }, // [광화문블록]
  { id: 764, name: "세종로공원", floors: 2, type: "공원", x: -6632.8, z: -3273.0, noBox: true }, // [광화문블록]
  { id: 765, name: "예술의정원", floors: 2, type: "공원", x: -6759.9, z: -2992.8, noBox: true }, // [광화문블록]
  { id: 766, name: "해치마당", floors: 1, type: "기타", x: -6528.3, z: -2963.1, noBox: true }, // [광화문블록]
  { id: 433, name: "금호센트럴자이", floors: 1, type: "기타", x: -225.1, z: 341.8, y: 0.34, model: "models/place_금호센트럴자이하이리버.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" }, // [자이블록] 101~104동 + 하이리버 201·202동 + 주민센터·금옥소공원 — tools/make_xi
  { id: 239, name: "금호센트럴자이상가", floors: 1, type: "기타", x: -225.1, z: 341.8, y: 0.34, noLabel: true, model: "models/place_금호센트럴자이상가.glb", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked" }, // [자이블록] 상가 앞면과 간판(위와 같은 자리) — 간판은 geumhoxi_shop_editor.html에서 바꾼다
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
  { a: [131.5, -189.9], b: [156.1, -85.6], width: 14, curve: [141, -136.2], sidewalk: 4, lanes: 2, swStyle: "red" },
  { a: [79.1, -199.5], b: [77.6, -126.1], width: 25, curve: [78.6, -162], sidewalk: 15, lanes: 6 },
  { a: [95.5, -96.5], b: [98, -5.9], width: 10, sidewalk: 5 },
  { a: [109.6, 37.6], b: [112.6, 110], width: 10, curve: [125.3, 55.7], sidewalk: 5 },
  { a: [76.1, 198.4], b: [146.8, 402.9], width: 25, curve: [123.8, 263.5], sidewalk: 15, lanes: 6 },
  { a: [156.1, -85.6], b: [265.6, -31.3], width: 10, sidewalk: 10 },
  { a: [151, -87.5], b: [128, -44], width: 10.7, curve: [140, -66], sidewalk: 4, signalB: false, crosswalkB: false }, { a: [128, -44], b: [114.7, -11.3], width: 10.7, curve: [116, -26], sidewalk: 4, signalA: false, crosswalkA: false },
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
  { a: [35.7, 318.1], b: [146.8, 402.9], width: 30, sidewalk: 10 },
  { a: [-393.5, -19.3], b: [-281.8, -111.9], width: 30, curve: [-309.1, -35.6], sidewalk: 17 },
  { a: [79.4, -384.6], b: [61.6, -482.5], width: 25, curve: [76.5, -436], sidewalk: 10, railing: true, lanes: 6 },
  { a: [-53.7, -821.8], b: [-60.3, -738.6], width: 25, curve: [-61.9, -776.5], sidewalk: 10, lanes: 6 },
  { a: [-60.3, -738.6], b: [-35.2, -644.9], width: 25, curve: [-58.0, -684.0], sidewalk: 10, lanes: 6, crosswalkA: false, signalA: false, crosswalkB: false, signalB: false },
  { a: [-35.2, -644.9], b: [-17.5, -620.2], width: 25, curve: [-27.5, -631.7], sidewalk: 10, lanes: 6, crosswalkA: false, signalA: false },
  { a: [-54.1, -1005.7], b: [-50.9, -887.2], width: 25, curve: [-49.7, -948.9], sidewalk: 10, lanes: 6 },
  { a: [-649.9, 284.9], b: [-649, 273], width: 9, curve: [-649.5, 278.9], sidewalk: 3.8, kind: "school", signalA: false, signalB: false },
  { a: [-649, 273], b: [-643.6, 135.4], width: 9, curve: [-644, 199.8], sidewalk: 3.8, kind: "school", signalA: false },
  { a: [95.5, -96.5], b: [77.6, -126.1], width: 10, curve: [98.4, -110.1], sidewalk: 5 },
  { a: [-400.5, 153.3], b: [-374.6, 136.9], width: 18, sidewalk: 12, lanes: 2 },
  { a: [-577.3, -258], b: [-577.3, -172], width: 30, sidewalk: 9 },
  { a: [-577.3, -172], b: [-573.3, -129.6], width: 24, sidewalk: 9, lanes: 6 },
  { a: [-577.3, -258], b: [-606.2, -382.3], width: 30, curve: [-577.6, -318], sidewalk: 9 },
  { a: [-641.2, -469], b: [-714.7, -614.3], width: 30, curve: [-691.8, -537.2], sidewalk: 5 },
  { a: [-727, -833.4], b: [-787.7, -915.3], width: 30, curve: [-724.8, -898.2] },
  { a: [-932.1, -897.3], b: [-787.7, -915.3], width: 30, curve: [-894.2, -962.6] },
  { a: [-932.1, -897.3], b: [-1129.4, -849.5], width: 30, curve: [-1037.2, -799.8] },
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
  { a: [827.8, -2441.3], b: [835.7, -2564.3], width: 20, sidewalk: 10, lanes: 6 },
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
  { a: [1411.8, 112.2], b: [1426.4, 170], width: 30, sidewalk: 10 },
  { a: [1426.4, 170], b: [1437.8, 215], width: 30, sidewalk: 10 },
  { a: [1437.8, 215], b: [1548.1, 650], width: 30, sidewalk: 4, elevA: 0, elevB: 20, railGap: "R:382.4-388.2" }, // 응봉교: 응봉역 선로 위를 넘는다(railGap = 2번 출구로 드나드는 난간 틈)
  { a: [1426.4, 170], b: [1400, 222], width: 10, curve: [1385, 181], sidewalk: 3 }, // 고산자로 옆길 → 응봉역 서쪽 길
  { a: [1400, 222], b: [1437.5, 375], width: 10, sidewalk: 3 },
  { a: [1437.5, 375], b: [1475, 528], width: 10, sidewalk: 3 },
  { a: [1475, 528], b: [1477.8, 547.9], width: 10, sidewalk: 0, townGate: true }, // 응봉역 서쪽 길 북쪽 끝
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
  { a: [-6612, -3586.5], b: [-6512, -3561], width: 46, curve: [-6565.4, -3563.5], sidewalk: 14, lanes: 10, signalA: false }, // 사직로 월대 앞(위성 폭)
  { a: [-6733.3, -3651.9], b: [-6894.6, -3670.7], width: 47, sidewalk: 7, lanes: 10 }, // 사직로(위성 폭)
  { a: [-6595.4, -3618.7], b: [-6727.9, -3685.8], width: 8, curve: [-6650.8, -3673.9], kind: "walk" }, // 사직로 북쪽 넓은 돌길(성곽 앞)
  { a: [-6729.3, -3686], b: [-6854.3, -3700.5], width: 8, kind: "walk" }, // 사직로 북쪽 넓은 돌길(성곽 앞)
  { a: [-7369.5, -3720.1], b: [-7703.3, -3588.6], width: 25, curve: [-7596.1, -3735.4], sidewalk: 15 },
  { a: [-6512, -3561], b: [-6350, -3655], width: 45, curve: [-6448.1, -3640.1], sidewalk: 14, lanes: 10, signalB: false }, // 사직로(위성 폭)
  { a: [-6350, -3655], b: [-6171.7, -3686.5], width: 45, curve: [-6261.1, -3670.5], sidewalk: 14, lanes: 10, signalA: false }, // 사직로(위성 폭)
  { a: [-5887.4, -3667.8], b: [-5692, -3643.2], width: 25, curve: [-5797.8, -3625.1], sidewalk: 15 },
  { a: [-5692.4, -2704.4], b: [-5700, -3316.4], width: 20, curve: [-5685.1, -3025.8], sidewalk: 15 },
  { a: [-5692.4, -2704.4], b: [-6290.6, -2699.6], width: 25, sidewalk: 15 },
  { a: [-5700, -3316.4], b: [-5692, -3643.2], width: 20, curve: [-5713.3, -3499.8], sidewalk: 15 },
  { a: [-5692, -3643.2], b: [-5499.6, -3718.2], width: 25, curve: [-5601.7, -3658.5], sidewalk: 10 },
  { a: [-5499.6, -3718.2], b: [-5156.5, -3921.4], width: 25, sidewalk: 10 },
  { a: [-5156.5, -3921.4], b: [-4941.2, -3954], width: 25, curve: [-5040.5, -3961], sidewalk: 10 },
  { a: [-4941.2, -3954], b: [-4719.3, -3948.4], width: 25, sidewalk: 10 },
  // ── 신라호텔·장충체육관 둘레(카카오맵에서 잰 중심선과 폭): 동호로, 장충단로 ──
  { a: [-1875, -43.3], b: [-1951.1, -174.5], width: 40, curve: [-1910.9, -110.2], sidewalk: 8, lanes: 8 }, // 동호로(장충체육관 앞)
  { a: [-1951.1, -174.5], b: [-2026, -301.8], width: 40, curve: [-1990.7, -236.8], sidewalk: 8, lanes: 8 }, // 동호로(장충체육관 앞)
  { a: [-2026, -301.8], b: [-2095.5, -436.6], width: 40, curve: [-2062.1, -368.5], sidewalk: 8, lanes: 8 }, // 동호로(장충체육관 앞)
  { a: [-2095.5, -436.6], b: [-2171.7, -562.8], width: 40, curve: [-2127.4, -503.6], sidewalk: 8, lanes: 8 }, // 동호로(장충체육관 앞)
  { a: [-2171.7, -562.8], b: [-2284.1, -663.3], width: 40, curve: [-2219.6, -622.1], sidewalk: 8, lanes: 8 }, // 동호로(장충체육관 앞)
  { a: [-2284.1, -663.3], b: [-2385.2, -727.6], width: 40, curve: [-2334, -696.6], sidewalk: 8, lanes: 8 }, // 동호로(장충체육관 앞)
  { a: [-2385.2, -727.6], b: [-2493, -777.1], width: 40, curve: [-2435.1, -762.2], sidewalk: 8, lanes: 8 }, // 동호로(장충체육관 앞)
  { a: [-2493, -777.1], b: [-2552, -786], width: 40, curve: [-2522.1, -783.5], sidewalk: 8, lanes: 8 }, // 동호로(장충체육관 앞)
  { a: [-2552, -786], b: [-2703.8, -779.7], width: 40, curve: [-2628.1, -786.1], sidewalk: 8, lanes: 8 }, // 동호로(동대입구역~퇴계로5가)
  { a: [-2703.8, -779.7], b: [-2850.5, -779.4], width: 40, curve: [-2778.1, -769.2], sidewalk: 8, lanes: 8 }, // 동호로(동대입구역~퇴계로5가)
  { a: [-2850.5, -779.4], b: [-2945.7, -885.7], width: 40, curve: [-2931.3, -801.5], sidewalk: 8, lanes: 8 }, // 동호로(동대입구역~퇴계로5가)
  { a: [-2945.7, -885.7], b: [-2960.7, -1032.7], width: 40, curve: [-2954.8, -958.7], sidewalk: 8, lanes: 8 }, // 동호로(동대입구역~퇴계로5가)
  { a: [-2960.7, -1032.7], b: [-2973.5, -1184.1], width: 40, curve: [-2968.8, -1108.2], sidewalk: 8, lanes: 8 }, // 동호로(동대입구역~퇴계로5가)
  { a: [-2973.5, -1184.1], b: [-2983, -1331.9], width: 40, sidewalk: 8, lanes: 8 }, // 동호로(동대입구역~퇴계로5가)
  { a: [-2983, -1331.9], b: [-2983.3, -1483.8], width: 40, curve: [-2986.1, -1407.8], sidewalk: 8, lanes: 8 }, // 동호로(동대입구역~퇴계로5가)
  { a: [-2552, -786], b: [-2577.6, -652.9], width: 36, curve: [-2558.8, -717.9], sidewalk: 6, lanes: 6 }, // 장충단로(신라호텔 앞)
  { a: [-2577.6, -652.9], b: [-2628.4, -526.7], width: 36, sidewalk: 6, lanes: 6 }, // 장충단로(신라호텔 앞)
  { a: [-2628.4, -526.7], b: [-2681.4, -401.4], width: 36, curve: [-2653.4, -463.4], sidewalk: 6, lanes: 6 }, // 장충단로(신라호텔 앞)
  { a: [-2681.4, -401.4], b: [-2738.1, -277.7], width: 36, sidewalk: 6, lanes: 6 }, // 장충단로(신라호텔 앞)
  { a: [-2738.1, -277.7], b: [-2803.9, -158.8], width: 36, curve: [-2766.6, -215.9], sidewalk: 6, lanes: 6 }, // 장충단로(신라호텔 앞)
  { a: [-2803.9, -158.8], b: [-2831.5, -114.7], width: 33, sidewalk: 5, lanes: 4 }, // 장충단로(남산2호터널 입구 앞, 차츰 좁아짐)
  { a: [-2831.5, -114.7], b: [-2860.2, -71.3], width: 30, sidewalk: 5, lanes: 4 }, // 장충단로(남산2호터널 입구 앞, 차츰 좁아짐)
  { a: [-2860.2, -71.3], b: [-2886.4, -31.1], width: 27, sidewalk: 5, lanes: 4 }, // 장충단로(남산2호터널 입구 앞, 차츰 좁아짐)
  { a: [-2886.4, -31.1], b: [-2915.9, 11.7], width: 24, sidewalk: 5, lanes: 4 }, // 장충단로(남산2호터널 입구 앞, 차츰 좁아짐)
  { a: [-2915.9, 11.7], b: [-2988, 222], width: 22, curve: [-2972.6, 109.2], sidewalk: 5, lanes: 4 }, // 장충단로(남산 쪽)
  { a: [-2552, -786], b: [-2568.1, -936.8], width: 34, curve: [-2565.1, -860.9], sidewalk: 7, lanes: 6 }, // 장충단로(장충동~광희동사거리)
  { a: [-2568.1, -936.8], b: [-2539.6, -1088.4], width: 34, curve: [-2568.8, -1014.9], sidewalk: 7, lanes: 6 }, // 장충단로(장충동~광희동사거리)
  { a: [-2539.6, -1088.4], b: [-2486.6, -1230.6], width: 34, curve: [-2516.4, -1160.7], sidewalk: 7, lanes: 6 }, // 장충단로(장충동~광희동사거리)
  { a: [-2486.6, -1230.6], b: [-2436.5, -1373.8], width: 34, curve: [-2457.1, -1300.7], sidewalk: 7, lanes: 6 }, // 장충단로(장충동~광희동사거리)
  { a: [-2436.5, -1373.8], b: [-2394.1, -1523.6], width: 34, curve: [-2417.7, -1449.4], sidewalk: 7, lanes: 6 }, // 장충단로(장충동~광희동사거리)
  { a: [-2394.1, -1523.6], b: [-2347.6, -1668.1], width: 34, sidewalk: 7, lanes: 6 }, // 장충단로(장충동~광희동사거리)
  { a: [-2493, -777.1], b: [-2496.2, -731.7], width: 28, sidewalk: 0, townGate: true }, // 신라호텔 진입로 입구
  { a: [-2284.1, -663.3], b: [-2296.9, -633.7], width: 16, sidewalk: 0, townGate: true }, // 신라면세점 쪽 샛길 입구
  { a: [-1875, -43.3], b: [-1957.7, 137.3], width: 25, sidewalk: 15 },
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
  { a: [-6306.3, -3140.7], b: [-6312.8, -3429.4], width: 15, sidewalk: 10 },
  { a: [-6312.8, -3429.4], b: [-6200, -3421.8], width: 15, sidewalk: 10 },
  { a: [-6200, -3421.8], b: [-6160.8, -3324.3], width: 15, sidewalk: 10 },
  { a: [-6160.8, -3324.3], b: [-6121.6, -3221.9], width: 15, curve: [-6135.8, -3268.7], sidewalk: 10 },
  { a: [-6121.6, -3221.9], b: [-6095.5, -3102.6], width: 15, curve: [-6102, -3167.2], sidewalk: 10 },
  { a: [-6306.3, -3140.7], b: [-6209.3, -3097.7], width: 15, curve: [-6267.6, -3096.9], sidewalk: 10 },
  { a: [-6209.3, -3097.7], b: [-6095.5, -3102.6], width: 15, sidewalk: 10 },
  { a: [-6290.6, -2699.6], b: [-6298.3, -2916.9], width: 15, sidewalk: 10 },
  { a: [-6290.6, -2699.6], b: [-6313.9, -2699.4], width: 25, sidewalk: 15 },
  { a: [-6299, -2936.5], b: [-6306.3, -3140.7], width: 15, sidewalk: 10 },
  { a: [-6298.3, -2916.9], b: [-6299, -2936.5], width: 15, curve: [-6298.6, -2913.6], sidewalk: 10 },
  { a: [-6171.7, -3686.5], b: [-6168.5, -4108.4], width: 27, curve: [-6178.4, -3896.7], sidewalk: 13, lanes: 6, signalB: false }, // 삼청로(위성 폭)
  { a: [-6171.7, -3686.5], b: [-5985, -3682], width: 47, curve: [-6079.2, -3696.9], sidewalk: 12, lanes: 10, signalB: false }, // 율곡로(위성 폭)
  { a: [-5985, -3682], b: [-5887.4, -3667.8], width: 36, sidewalk: 12, lanes: 8, signalA: false }, // 율곡로(위성 폭)
  { a: [-6168.5, -4108.4], b: [-6113.6, -4439.9], width: 25, curve: [-6167, -4277.7], sidewalk: 14, lanes: 6, signalA: false, signalB: false }, // 삼청로(위성 폭)
  { a: [-6113.6, -4439.9], b: [-6077.8, -4705.2], width: 22, curve: [-6075.9, -4569.5], sidewalk: 10, lanes: 4, signalA: false, signalB: false }, // 청와대로(위성 폭)
  { a: [-6077.8, -4705.2], b: [-6225.6, -5013.5], width: 24, curve: [-6045.5, -4936.1], sidewalk: 8, lanes: 4, signalA: false, signalB: false }, // 청와대로(위성 폭)
  { a: [-6225.6, -5013.5], b: [-6479.2, -5056.2], width: 21, curve: [-6353.1, -5035.8], sidewalk: 7, lanes: 4, signalA: false, signalB: false }, // 청와대로(위성 폭)
  { a: [-6479.2, -5056.2], b: [-6809.4, -5049.2], width: 22, curve: [-6645.5, -5084.2], sidewalk: 7, lanes: 4, signalA: false, signalB: false }, // 청와대로(위성 폭)
  { a: [-6809.4, -5049.2], b: [-6945, -5013], width: 24, curve: [-6878.2, -5033.8], sidewalk: 7, lanes: 4, signalA: false, signalB: false }, // 청와대로(위성 폭)
  { a: [-6945, -5013], b: [-6985.6, -4962], width: 24, curve: [-6984.5, -5002], sidewalk: 7, lanes: 4, signalA: false, signalB: false }, // 효자동 모퉁이
  { a: [-6985.6, -4962], b: [-6979.5, -4530], width: 25, curve: [-6985.5, -4744.6], sidewalk: 7, lanes: 4, signalA: false, signalB: false }, // 효자로(위성 폭)
  { a: [-6979.5, -4530], b: [-6962, -4282], width: 21, curve: [-6968.3, -4406.7], sidewalk: 7, lanes: 4, signalA: false, signalB: false }, // 효자로(위성 폭)
  { a: [-6962, -4282], b: [-6894.6, -3670.7], width: 19.5, curve: [-6928.8, -3976.5], sidewalk: 7, lanes: 4, signalA: false }, // 효자로(위성 폭)
  { a: [-6894.6, -3670.7], b: [-7088, -3690.8], width: 44, sidewalk: 12, lanes: 10, signalB: false }, // 사직로(위성 폭)
  { a: [-7088, -3690.8], b: [-7369.5, -3720.1], width: 34, sidewalk: 13, lanes: 8, signalA: false }, // 사직로(폭을 줄여 잇는 구간)(위성 폭)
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
  { a: [-6612, -3586.5], b: [-6733.3, -3651.9], width: 47, curve: [-6661.9, -3641.1], sidewalk: 7, lanes: 10, signalA: false }, // 사직로(위성 폭)
  { a: [-2094.9, -2908.7], b: [-1928.3, -2959.8], width: 30, curve: [-2014.4, -2939.5], sidewalk: 10 },
  { a: [-1928.3, -2959.8], b: [-1605.4, -3048.3], width: 30, sidewalk: 10 },
  { a: [-1605.4, -3048.3], b: [-1189.9, -3213.6], width: 30, sidewalk: 10 },
  { a: [-1152.7, -2684.4], b: [-1189.9, -3213.6], width: 25, sidewalk: 10 },
  { a: [-1189.9, -3213.6], b: [-1175.7, -3219.3], width: 30, sidewalk: 10 },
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
  // ── 철도교각 주변 도로망 (네이버 지도·카카오맵 기준: 한남~서빙고~동작대교 북단 철교~이촌~용산삼각선 철교~남영~서울역, 응봉~옥수 강변) ──
  // 1) 서빙고로(한남역 서측 끝 → 서빙고고가차도 → 반포대교 북단 → 서빙고역 → 동작대교 북단 교차로 → 국립한글박물관 → 이촌역 → 파크타워)
  // 2) 강변북로 서측 연장(한남역 서측 끝 → 반포대교 북단 IC → 동작대교 북단 IC → 이촌 한강변)
  { a: [-2903.5, 5160.4], b: [-3085, 5445], width: 27, curve: [-3000, 5305], kind: "expressway", oneway: 1, lanes: 5 }, // 강변북로(서쪽 방향)
  { a: [-3060, 5465], b: [-2876.0, 5180.0], width: 27, curve: [-2970, 5325], kind: "expressway", oneway: 1, lanes: 5, elevA: 5, elevB: 12.6 }, // 강변북로(한남역 동쪽 고가 접속)
  // 3) 동작대교 북단 · 동작대로 · 램프 (동작대교 북단 철교 교각 아래 통과!)
  { a: [-5695, 6365], b: [-5695, 6160], width: 30, lanes: 6, sidewalk: 4, elevA: 5, elevB: 0 }, // 동작대로 북단 내리막
  // 4) 반포대교 북단 · 녹사평대로 (강변북로·경의중앙선·서빙고로 위를 입체 교량으로 통과 후 녹사평대로 접속)
  { a: [-4175, 5940], b: [-4210, 5720], width: 28, lanes: 6, sidewalk: 4, railing: true, elevA: 12, elevB: 0 }, // 반포대교 북단 내리막(녹사평대로 진입)
  { a: [-4210, 5720], b: [-4245, 5350], width: 26, lanes: 6, sidewalk: 4 }, // 녹사평대로(서빙고초·한강중 동측)
  { a: [-4245, 5350], b: [-4380, 4950], width: 26, curve: [-4295, 5140], lanes: 6, sidewalk: 4 }, // 녹사평대로
  { a: [-4380, 4950], b: [-4520, 4420], width: 26, lanes: 6, sidewalk: 4 }, // 녹사평대로(용산공원 동측)
  // 5) 이촌로 · 서빙고역·이촌역 주변 생활가로 & 이촌 한강변 자전거길
  { a: [-5390, 6395], b: [-5695, 6365], width: 18, lanes: 4, sidewalk: 4 }, // 이촌로(신동아~동작대교 북단)
  { a: [-5695, 6365], b: [-6140, 6330], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(강촌아파트 남측)
  { a: [-6140, 6330], b: [-6520, 6145], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로
  { a: [-6520, 6145], b: [-6895, 5965], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(이촌1동주민센터 남측)
  { a: [-6895, 5965], b: [-7265, 5810], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(한강대우아파트 남측)
  { a: [-6140, 6330], b: [-6055, 6035], width: 14, lanes: 2, sidewalk: 3 }, // 강촌아파트 동측로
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
  { a: [-7445, 3960], b: [-7655, 4240], width: 44, lanes: 8, sidewalk: 5 }, // 한강대로(신용산역 사거리, 용산삼각선 철교 하부 통과)
  { a: [-7695, 2980], b: [-7485, 3075], width: 24, lanes: 6, sidewalk: 3, railing: true, elevA: 0, elevB: 11 }, // 삼각지고가도로 서측 오르막
  { a: [-7485, 3075], b: [-7235, 3175], width: 24, lanes: 6, sidewalk: 3, railing: true, elevA: 11, elevB: 11 }, // 삼각지고가도로(경부선 철도 상부 통과)
  { a: [-7235, 3175], b: [-6930, 3260], width: 24, lanes: 6, sidewalk: 3, railing: true, elevA: 11, elevB: 0 }, // 삼각지고가도로 동측 내리막(삼각지역)
  { a: [-6930, 3260], b: [-6720, 3380], width: 26, lanes: 6, sidewalk: 4 }, // 이태원로(삼각지역 동측)
  { a: [-7195, 3630], b: [-7415, 3660], width: 18, lanes: 4, sidewalk: 3 }, // 한강대로23길(용산소방서 남측)
  { a: [-7490, 3360], b: [-7420, 2940], width: 18, lanes: 4, sidewalk: 3 }, // 청파로(삼각지고가 하부 통과)
  { a: [-7420, 2940], b: [-7385, 2370], width: 18, lanes: 4, sidewalk: 3 }, // 청파로(남영역 서측 담쟁이 옹벽 앞)
  { a: [-7385, 2370], b: [-7400, 1800], width: 18, lanes: 4, sidewalk: 3 }, // 청파로(신광여고 동측)
  { a: [-7400, 1800], b: [-7450, 1290], width: 18, lanes: 4, sidewalk: 3 }, // 청파로(서울역 서남측)
  { a: [-7080, 2360], b: [-7272, 2341], width: 14, lanes: 2, sidewalk: 3 }, // 한강대로77길(남영역 동측 접근로)
  { a: [-7272, 2341], b: [-7350, 2341], width: 14, lanes: 2, sidewalk: 3 }, // 남영역 굴다리(한강대로77길↔청파로 하부 통과)
  { a: [-7350, 2341], b: [-7385, 2370], width: 14, lanes: 2, sidewalk: 3 }, // 남영역 굴다리 서측(청파로 접속)
  { a: [-7272, 2341], b: [-7272, 2680], width: 10, lanes: 2, sidewalk: 2 }, // 한강대로71길(남영역 1번 출구·동측 옹벽 앞)
  { a: [-7385, 2370], b: [-7590, 2530], width: 14, lanes: 2, sidewalk: 3 }, // 남영역 서측 연결로(원효로)
  { a: [-7090, 3485], b: [-6905, 3630], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길(한강대로52길)
  { a: [-7195, 3630], b: [-6990, 3810], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길(한강대로48길)
  { a: [-7325, 3800], b: [-7110, 3990], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길(한강대로42길)
  { a: [-7445, 3960], b: [-7235, 4150], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길(한강대로40길)
  { a: [-6905, 3630], b: [-7235, 4150], width: 10, lanes: 2, sidewalk: 2 }, // 용리단길 종단 골목
  // 7) 고산자로(왕십리~응봉 선로 북서측 분리) · 중랑천 자전거길
  { a: [1477.8, 547.9], b: [1610, 425], width: 18, lanes: 4, sidewalk: 3 }, // 고산자로(응봉역 북서측)
  { a: [1610, 425], b: [1795, 295], width: 18, lanes: 4, sidewalk: 3 }, // 고산자로(서울숲한신더휴 남측, 선로 북서측 분리)
  { a: [1795, 295], b: [1945, 145], width: 18, lanes: 4, sidewalk: 3 }, // 고산자로(선로 북서측 분리)
  { a: [1945, 145], b: [2020, -45], width: 18, lanes: 4, sidewalk: 3 }, // 고산자로(왕십리 남서측, 선로 서측 분리)
  { a: [2020, -45], b: [2015, -280], width: 18, lanes: 4, sidewalk: 3 }, // 고산자로(왕십리 서측)
  { a: [1560, 740], b: [1760, 560], width: 5, kind: "bike", bikeStyle: "bikewalk" }, // 중랑천 응봉체육공원 자전거길
  { a: [1760, 560], b: [2000, 420], width: 5, kind: "bike", bikeStyle: "bikewalk" }, // 중랑천 응봉체육공원 자전거길
  { a: [2000, 420], b: [2240, 320], width: 5, kind: "bike", bikeStyle: "bikewalk" }, // 중랑천 자전거길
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
  { a: [-1039.9, 2667.5], b: [-1092, 2746], width: 26, curve: [-1068, 2705], sidewalk: 4, lanes: 6 },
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
  { a: [-1092, 2746], b: [-1261.7, 2991], width: 20, lanes: 4 },
  { a: [-1080, 2890], b: [-1166, 2993], width: 24, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, deckA: -46, deckB: -43.1 },
  { a: [-1040, 2900], b: [-1135.4, 3007.3], width: 24, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 7, deckA: -46, deckB: -43.1 },
  { a: [131, 1373.7], b: [10, 1702], width: 25, curve: [52, 1580], sidewalk: 10, lanes: 6 },
  { a: [-262, 1960], b: [-168.3, 1877.3], width: 26, sidewalk: 4, lanes: 6 },
  { a: [-168.3, 1877.3], b: [-77.3, 1791.6], width: 26, curve: [-121.3, 1836], sidewalk: 4, lanes: 6 },
  { a: [-77.3, 1791.6], b: [10, 1702], width: 26, curve: [-34.4, 1746.3], sidewalk: 4, lanes: 6 },
  { a: [10, 1702], b: [105.7, 1660.3], width: 26, curve: [55.4, 1676.5], sidewalk: 4, lanes: 6 },
  { a: [105.7, 1660.3], b: [205.3, 1626.9], width: 26, sidewalk: 4, lanes: 6 },
  { a: [205.3, 1626.9], b: [297.8, 1592.8], width: 26, sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -47, deckB: -44.2 },
  { a: [297.8, 1592.8], b: [388.7, 1554.7], width: 26, curve: [343.7, 1574.9], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -44.2, deckB: -41.4 },
  { a: [388.7, 1554.7], b: [478.1, 1513.1], width: 26, curve: [433.8, 1534.7], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -41.4, deckB: -38.6 },
  { a: [478.1, 1513.1], b: [566.6, 1469.7], width: 26, curve: [521.4, 1489.4], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -38.6, deckB: -35.8 },
  { a: [566.6, 1469.7], b: [659.9, 1438.6], width: 26, curve: [611.4, 1448.4], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -35.8, deckB: -33 },
  { a: [659.9, 1438.6], b: [745.6, 1434.8], width: 26, curve: [702.5, 1429.3], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -33, deckB: -33 },
  { a: [745.6, 1434.8], b: [828.6, 1457.7], width: 26, curve: [787.8, 1443.5], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -33, deckB: -33 },
  { a: [828.6, 1457.7], b: [909.3, 1487.7], width: 26, curve: [869.5, 1471.2], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -33, deckB: -33 },
  { a: [909.3, 1487.7], b: [988.5, 1521.6], width: 26, sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -33, deckB: -33 },
  { a: [988.5, 1521.6], b: [1067.2, 1556.6], width: 26, sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -33, deckB: -33 },
  { a: [1067.2, 1556.6], b: [1146.3, 1590.9], width: 26, sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -33, deckB: -33 },
  { a: [1146.3, 1590.9], b: [1244.2, 1634], width: 26, sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -33, deckB: -35.3 },
  { a: [1244.2, 1634], b: [1290.8, 1656.1], width: 26, curve: [1267.6, 1644.7], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -35.3, deckB: -36.5 },
  { a: [1340.2, 1681.3], b: [1435.7, 1729.5], width: 26, curve: [1387.4, 1706.5], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -37.7, deckB: -40 },
  { a: [1435.7, 1729.5], b: [1546.6, 1778.7], width: 26, curve: [1490.5, 1755.5], sidewalk: 4, lanes: 6 },
  { a: [1546.6, 1778.7], b: [1660, 1822], width: 26, sidewalk: 4, lanes: 6 },
  { a: [1660, 1822], b: [1779.4, 1875.9], width: 26, curve: [1717.7, 1853.4], sidewalk: 4, lanes: 6 },
  { a: [1779.4, 1875.9], b: [1904.1, 1916.5], width: 26, sidewalk: 4, lanes: 6 },
  { a: [1904.1, 1916.5], b: [2026.2, 1964.2], width: 26, curve: [1964.4, 1942.3], sidewalk: 4, lanes: 6 },
  { a: [2026.2, 1964.2], b: [2151.1, 2004.2], width: 26, sidewalk: 4, lanes: 6 },
  { a: [2151.1, 2004.2], b: [2275.7, 2045.2], width: 26, sidewalk: 4, lanes: 6 },
  { a: [2275.7, 2045.2], b: [2400, 2087], width: 26, sidewalk: 4, lanes: 6 },
  { a: [1548.1, 650], b: [1672.5, 1141.2], width: 30, sidewalk: 4, elevA: 20, elevB: 13.8 },
  { a: [1672.5, 1141.2], b: [1700.4, 1515.1], width: 30, curve: [1731.3, 1304.1], sidewalk: 4, elevA: 13.8, elevB: 0 },
  { a: [1700.4, 1515.1], b: [1660, 1822], width: 30, sidewalk: 10, lanes: 8 },
  { a: [1660, 1822], b: [1594, 2330], width: 30, sidewalk: 4, railing: true, lanes: 8, bridge: true, elevA: 1, elevB: 1, deckA: -40, deckB: -30 },
  { a: [1594, 2330], b: [1569, 2520], width: 30, sidewalk: 4, railing: true, lanes: 8, bridge: true, elevA: 1, elevB: 1, deckA: -30, deckB: -30 },
  { a: [1569, 2520], b: [1553.1, 2642.8], width: 30, sidewalk: 4, railing: true, lanes: 8, bridge: true, elevA: 1, elevB: 1, deckA: -30, deckB: -31.1 },
  { a: [-268, 2085], b: [-170.2, 2012.6], width: 22, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -45 },
  { a: [-170.2, 2012.6], b: [-68.6, 1945.6], width: 22, curve: [-120.6, 1977.3], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [-68.6, 1945.6], b: [40.5, 1891.9], width: 22, curve: [-16.2, 1914.3], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [40.5, 1891.9], b: [159.3, 1866.7], width: 22, curve: [98.4, 1872.4], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [159.3, 1866.7], b: [280.7, 1861.4], width: 22, curve: [219.8, 1859.4], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [280.7, 1861.4], b: [401.4, 1876.2], width: 22, curve: [341.6, 1864.4], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [401.4, 1876.2], b: [520.5, 1901.4], width: 22, curve: [461.7, 1885.4], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [520.5, 1901.4], b: [643.2, 1951.1], width: 22, curve: [585.9, 1916.5], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [643.2, 1951.1], b: [759.6, 2015.3], width: 22, curve: [699.2, 1987.1], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [759.6, 2015.3], b: [879.7, 2072.4], width: 22, curve: [819.2, 2044.7], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [879.7, 2072.4], b: [999.7, 2129.8], width: 22, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [999.7, 2129.8], b: [1116.2, 2185.3], width: 22, curve: [1057.6, 2158.4], kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1116.2, 2185.3], b: [1234.3, 2237.7], width: 22, curve: [1175.6, 2210.8], kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1234.3, 2237.7], b: [1351.9, 2290.9], width: 22, curve: [1292.7, 2265.2], kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1351.9, 2290.9], b: [1470, 2343], width: 22, kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1470, 2343], b: [1491.6, 2352.1], width: 22, kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1589, 2393.2], b: [1599.8, 2397.8], width: 22, kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1707.9, 2443.4], b: [1826.3, 2495], width: 22, kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1826.3, 2495], b: [1941.5, 2553.1], width: 22, curve: [1885.7, 2520.6], kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1941.5, 2553.1], b: [2053.2, 2617.9], width: 22, curve: [1996.5, 2587], kind: "expressway", oneway: -1, lanes: 4 },
  { a: [2053.2, 2617.9], b: [2166.5, 2679.8], width: 22, curve: [2109.4, 2649.6], kind: "expressway", oneway: -1, lanes: 4 },
  { a: [2166.5, 2679.8], b: [2282.5, 2736.5], width: 22, curve: [2223.7, 2709.8], kind: "expressway", oneway: -1, lanes: 4 },
  { a: [2282.5, 2736.5], b: [2400, 2790], width: 22, kind: "expressway", oneway: -1, lanes: 4 },
  { a: [-238, 2110], b: [-136.2, 2040.8], width: 22, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -46, deckB: -45 },
  { a: [-136.2, 2040.8], b: [-35.5, 1970.3], width: 22, curve: [-87.6, 2002.9], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [-35.5, 1970.3], b: [78.3, 1923.9], width: 22, curve: [19, 1941.1], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [78.3, 1923.9], b: [199.5, 1903.4], width: 22, curve: [137.9, 1907.6], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [199.5, 1903.4], b: [322.4, 1904.2], width: 22, curve: [261, 1897.7], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [322.4, 1904.2], b: [443.2, 1927.3], width: 22, curve: [383.6, 1911.6], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [443.2, 1927.3], b: [559.8, 1966.2], width: 22, curve: [503.1, 1942.1], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [559.8, 1966.2], b: [669.5, 2022.1], width: 22, curve: [615.7, 1992.1], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [669.5, 2022.1], b: [779.3, 2077.7], width: 22, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [779.3, 2077.7], b: [889.7, 2132], width: 22, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [889.7, 2132], b: [1000.3, 2186.1], width: 22, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [1000.3, 2186.1], b: [1089.7, 2229], width: 22, curve: [1045.2, 2207], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [1116.3, 2242.3], b: [1137, 2253.4], width: 22, kind: "expressway", oneway: 1, lanes: 4, noWall: "R" },
  { a: [1230, 2303.1], b: [1343.3, 2364.7], width: 22, kind: "expressway", oneway: 1, lanes: 4 },
  { a: [1343.3, 2364.7], b: [1457.6, 2424.4], width: 22, curve: [1399.9, 2395.6], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [1457.6, 2424.4], b: [1578.6, 2468.6], width: 22, curve: [1516, 2452.1], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [1578.6, 2468.6], b: [1702.1, 2505.7], width: 22, curve: [1640.8, 2485.7], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [1702.1, 2505.7], b: [1823.7, 2548.6], width: 22, curve: [1763.2, 2526.3], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [1823.7, 2548.6], b: [1941.1, 2601.5], width: 22, curve: [1884.6, 2570.2], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [1941.1, 2601.5], b: [1961.5, 2613.7], width: 22, curve: [1951.3, 2607.7], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [2053, 2665.6], b: [2166, 2727.6], width: 22, curve: [2109.1, 2697.4], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [2166, 2727.6], b: [2282.2, 2783.6], width: 22, curve: [2223.2, 2757.5], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [2282.2, 2783.6], b: [2400, 2836], width: 22, kind: "expressway", oneway: 1, lanes: 4 },
  { a: [2598, 423.1], b: [2472.7, 444.1], width: 20, curve: [2536.5, 426.2], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2472.7, 444.1], b: [2354.1, 487.7], width: 20, curve: [2412, 463.4], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2354.1, 487.7], b: [2239, 537.8], width: 20, curve: [2296.1, 511.7], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2239, 537.8], b: [2127.2, 598.5], width: 20, curve: [2181.4, 563.4], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2127.2, 598.5], b: [2029.6, 679.9], width: 20, curve: [2074.4, 636], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2029.6, 679.9], b: [1939.6, 768.3], width: 20, curve: [1983, 721.4], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1939.6, 768.3], b: [1862.7, 869.2], width: 20, curve: [1897, 816.5], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1862.7, 869.2], b: [1792.2, 971.5], width: 20, curve: [1828, 921.6], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1792.2, 971.5], b: [1713.6, 1067.2], width: 20, curve: [1754.9, 1020.5], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1713.6, 1067.2], b: [1631.5, 1160.8], width: 20, curve: [1672.8, 1114.8], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1631.5, 1160.8], b: [1543.4, 1247.4], width: 20, curve: [1589.9, 1206], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1543.4, 1247.4], b: [1451.4, 1332], width: 20, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1451.4, 1332], b: [1360.3, 1418.5], width: 20, curve: [1405.2, 1374], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1360.3, 1418.5], b: [1274.5, 1510], width: 20, curve: [1316.3, 1463.7], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1274.5, 1510], b: [1263.9, 1521.5], width: 20, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1190, 1602], b: [1105.9, 1694.2], width: 20, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1105.9, 1694.2], b: [1016.1, 1778.5], width: 20, curve: [1063.9, 1738.7], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1016.1, 1778.5], b: [920.4, 1858.4], width: 20, curve: [969.1, 1819.1], kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2602, 452.9], b: [2481.7, 472.7], width: 20, curve: [2538.3, 456.4], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2481.7, 472.7], b: [2366.1, 515.2], width: 20, curve: [2423.4, 491.2], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2366.1, 515.2], b: [2252.4, 564.7], width: 20, curve: [2308.9, 538.9], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2252.4, 564.7], b: [2145, 622.7], width: 20, curve: [2195.8, 589.9], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2145, 622.7], b: [2051.1, 700.9], width: 20, curve: [2095.8, 657.3], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [2051.1, 700.9], b: [1963.1, 787.1], width: 20, curve: [2004.5, 742.5], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1963.1, 787.1], b: [1888.6, 884.4], width: 20, curve: [1922.7, 832.4], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1888.6, 884.4], b: [1817.7, 987.5], width: 20, curve: [1854.4, 936], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1817.7, 987.5], b: [1738.1, 1084.8], width: 20, curve: [1779.4, 1037.9], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1738.1, 1084.8], b: [1655.7, 1178.8], width: 20, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1655.7, 1178.8], b: [1566, 1267.3], width: 20, curve: [1612.9, 1225.6], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1566, 1267.3], b: [1474.4, 1351.6], width: 20, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1474.4, 1351.6], b: [1384.4, 1436.9], width: 20, curve: [1428.2, 1393.5], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1384.4, 1436.9], b: [1299.4, 1527.2], width: 20, curve: [1341.2, 1480.9], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1299.4, 1527.2], b: [1215.1, 1619], width: 20, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1215.1, 1619], b: [1131.1, 1711.1], width: 20, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1131.1, 1711.1], b: [1039.5, 1798], width: 20, curve: [1087.7, 1757.7], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1039.5, 1798], b: [939.6, 1881.6], width: 20, curve: [990.1, 1840.7], kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [920.4, 1858.4], b: [868.4, 1910.7], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44, deckB: -44.2 },
  { a: [868.4, 1910.7], b: [804.2, 1945.8], width: 11, curve: [840.3, 1935.5], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.2, deckB: -44.3 },
  { a: [804.2, 1945.8], b: [731.8, 1958], width: 11, curve: [769, 1958.3], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.3, deckB: -44.5 },
  { a: [731.8, 1958], b: [660.4, 1941.4], width: 11, curve: [694.5, 1956.9], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.5, deckB: -44.7 },
  { a: [660.4, 1941.4], b: [595.1, 1907.3], width: 11, curve: [626.8, 1926.3], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.7, deckB: -44.8 },
  { a: [595.1, 1907.3], b: [524.8, 1885.1], width: 11, curve: [560.7, 1893.9], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.8, deckB: -45, nodeB: [520.5, 1901.4], noWall: "L" },
  { a: [1006.9, 2114.7], b: [947.7, 2076.2], width: 11, curve: [976.3, 2096.9], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -45, deckB: -44.8, nodeA: [999.7, 2129.8], noWall: "L" },
  { a: [947.7, 2076.2], b: [902, 2023.4], width: 11, curve: [917, 2056.4], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.8, deckB: -44.7 },
  { a: [902, 2023.4], b: [897.8, 1954.4], width: 11, curve: [887.1, 1989.7], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.7, deckB: -44.5 },
  { a: [897.8, 1954.4], b: [938.9, 1897.7], width: 11, curve: [911.6, 1921.4], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.5, deckB: -44.3 },
  { a: [938.9, 1897.7], b: [993.3, 1852.5], width: 11, curve: [965.1, 1873.9], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.3, deckB: -44.2 },
  { a: [993.3, 1852.5], b: [1049.8, 1809.9], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.2, deckB: -44, nodeB: [1039.5, 1798], noWall: "L" },
  { a: [992.9, 2201.3], b: [924.8, 2200.3], width: 11, curve: [958.9, 2199.1], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -45, deckB: -44.9, nodeA: [1000.3, 2186.1], noWall: "L" },
  { a: [924.8, 2200.3], b: [857.2, 2208.5], width: 11, curve: [890.7, 2202.2], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -44.9, deckB: -43.2 },
  { a: [857.2, 2208.5], b: [792.4, 2229.6], width: 11, curve: [824.2, 2217], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -43.2, deckB: -41.4 },
  { a: [792.4, 2229.6], b: [726.3, 2240.5], width: 11, curve: [761, 2246.2], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -41.4, deckB: -39.6 },
  { a: [726.3, 2240.5], b: [669, 2206.5], width: 11, curve: [691.3, 2234.3], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -39.6, deckB: -37.9 },
  { a: [669, 2206.5], b: [646.5, 2143.4], width: 11, curve: [647.6, 2178.7], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -37.9, deckB: -36.1 },
  { a: [646.5, 2143.4], b: [663.2, 2078.7], width: 11, curve: [643.6, 2108], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -36.1, deckB: -34.4 },
  { a: [663.2, 2078.7], b: [711.9, 2031.5], width: 11, curve: [682.9, 2050.3], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -34.4, deckB: -34 },
  { a: [711.9, 2031.5], b: [768, 1992.7], width: 11, curve: [739.3, 2011.2], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -34, deckB: -34 },
  { a: [768, 1992.7], b: [824.2, 1954.2], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -34, deckB: -36.4 },
  { a: [824.2, 1954.2], b: [881.1, 1916.7], width: 11, curve: [852.1, 1934.5], kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -36.4, deckB: -40.2 },
  { a: [881.1, 1916.7], b: [939.6, 1881.6], width: 11, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -40.2, deckB: -44 },
  { a: [1263.9, 1521.5], b: [1227, 1561.8], width: 20, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44, noWall: "R" },
  { a: [1227, 1561.8], b: [1190, 1602], width: 20, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, elevB: 1, deckA: -44, deckB: -44 },
  { a: [1290.8, 1656.1], b: [1340.2, 1681.3], width: 26, curve: [1315.7, 1668.3], sidewalk: 4, lanes: 6, bridge: true, girder: "#8b98a3", elevA: 1, elevB: 1, deckA: -36.5, deckB: -37.7, noWall: "R" },
  { a: [1259.9, 1517.8], b: [1237.7, 1534.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1253.5, 1523.7], elevA: 1, elevB: 1, noWall: "L", nodeA: [1263.9, 1521.5], deckA: -44, deckB: -44 },
  { a: [1237.7, 1534.8], b: [1215.6, 1551.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1221.9, 1545.8], elevA: 1, elevB: 1, noWall: "L", deckA: -44, deckB: -44 },
  { a: [1215.6, 1551.8], b: [1192.1, 1582.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1206.5, 1562.4], elevA: 1, elevB: 1, deckA: -44, deckB: -43.7 },
  { a: [1192.1, 1582.8], b: [1169.2, 1614.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -43.7, deckB: -43.3 },
  { a: [1169.2, 1614.7], b: [1144.6, 1645.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1153, 1637.7], elevA: 1, elevB: 1, deckA: -43.3, deckB: -43 },
  { a: [1144.6, 1645.8], b: [1116.9, 1673.4], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -43, deckB: -42.7 },
  { a: [1116.9, 1673.4], b: [1089.3, 1699.5], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -42.7, deckB: -42.4 },
  { a: [1089.3, 1699.5], b: [1058.8, 1723.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1076, 1712.4], elevA: 1, elevB: 1, deckA: -42.4, deckB: -42 },
  { a: [1058.8, 1723.7], b: [1026, 1743.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1038.5, 1737.9], elevA: 1, elevB: 1, deckA: -42, deckB: -41.7 },
  { a: [1026, 1743.6], b: [986.2, 1745.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1013, 1746.7], elevA: 1, elevB: 1, deckA: -41.7, deckB: -41.4 },
  { a: [986.2, 1745.9], b: [949.1, 1735.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [971.9, 1746.4], elevA: 1, elevB: 1, deckA: -41.4, deckB: -41 },
  { a: [949.1, 1735.2], b: [919.5, 1714.5], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [924.4, 1725.5], elevA: 1, elevB: 1, deckA: -41, deckB: -40.7 },
  { a: [919.5, 1714.5], b: [902, 1679], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [907.8, 1694.8], elevA: 1, elevB: 1, deckA: -40.7, deckB: -40.4 },
  { a: [902, 1679], b: [905, 1639.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [897.5, 1666.3], elevA: 1, elevB: 1, deckA: -40.4, deckB: -40 },
  { a: [905, 1639.7], b: [921, 1607.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [908.9, 1616.5], elevA: 1, elevB: 1, deckA: -40, deckB: -39.7 },
  { a: [921, 1607.8], b: [952.2, 1583.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [941.1, 1588], elevA: 1, elevB: 1, deckA: -39.7, deckB: -39.4 },
  { a: [952.2, 1583.2], b: [991.6, 1578.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [967.9, 1579.5], elevA: 1, elevB: 1, deckA: -39.4, deckB: -39.1 },
  { a: [991.6, 1578.2], b: [1028.9, 1583.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1006.8, 1576.1], elevA: 1, elevB: 1, deckA: -39.1, deckB: -38.7 },
  { a: [1028.9, 1583.7], b: [1064.9, 1594.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -38.7, deckB: -38.4 },
  { a: [1064.9, 1594.9], b: [1101.4, 1608.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1081, 1599.9], elevA: 1, elevB: 1, deckA: -38.4, deckB: -38 },
  { a: [1101.4, 1608.2], b: [1139.3, 1623.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -38, deckB: -36.7 },
  { a: [1139.3, 1623.6], b: [1174.1, 1637.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -36.7, deckB: -36 },
  { a: [1174.1, 1637.7], b: [1210.2, 1650.4], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -36, deckB: -36.4 },
  { a: [1210.2, 1650.4], b: [1247.3, 1663.1], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -36.4, deckB: -36.8 },
  { a: [1247.3, 1663.1], b: [1282.5, 1676.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1274.2, 1672.4], elevA: 1, elevB: 1, deckA: -36.8, deckB: -36.5 },
  { a: [1282.5, 1676.6], b: [1310.3, 1684.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1291.9, 1680], elevA: 1, elevB: 1, noWall: "L", deckA: -36.5, deckB: -37.1 },
  { a: [1310.3, 1684.8], b: [1334.3, 1692.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1329.2, 1689.7], elevA: 1, elevB: 1, noWall: "L", nodeB: [1340.2, 1681.3], deckA: -37.1, deckB: -37.7 },
  { a: [1542.1, 2373.4], b: [1589, 2393.2], width: 22, kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1491.6, 2352.1], b: [1542.1, 2373.4], width: 22, kind: "expressway", oneway: -1, lanes: 4, noWall: "L" },
  { a: [1545.9, 2698.2], b: [1324.9, 4405.3], width: 30, sidewalk: 4, railing: true, lanes: 8, bridge: true, elevA: 1, elevB: 1, deckA: -31.6, deckB: -46.6 },
  { a: [1553.1, 2642.8], b: [1545.9, 2698.2], width: 30, sidewalk: 4, railing: true, lanes: 8, bridge: true, elevA: 1, elevB: 1, deckA: -31.1, deckB: -31.6, noWall: "LR" },
  { a: [1544.6, 2367.4], b: [1521.2, 2352.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1536.9, 2363.5], noWall: "L", nodeA: [1542.1, 2373.4], elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [1521.2, 2352.3], b: [1497.7, 2337.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1505.4, 2341.1], noWall: "L", elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [1497.7, 2337.2], b: [1473.5, 2304.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -45, deckB: -41.2 },
  { a: [1473.5, 2304.9], b: [1447.3, 2276.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -41.2, deckB: -38.5 },
  { a: [1447.3, 2276.6], b: [1417.1, 2252.1], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1428.4, 2256], elevA: 1, elevB: 1, deckA: -38.5, deckB: -36.9 },
  { a: [1417.1, 2252.1], b: [1380.4, 2238.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1397.7, 2243.9], elevA: 1, elevB: 1, deckA: -36.9, deckB: -35.8 },
  { a: [1380.4, 2238.9], b: [1343.3, 2238], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1366.6, 2233.4], elevA: 1, elevB: 1, deckA: -35.8, deckB: -37.6 },
  { a: [1343.3, 2238], b: [1305.9, 2249.5], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1311.9, 2242], elevA: 1, elevB: 1, deckA: -37.6, deckB: -37.3 },
  { a: [1305.9, 2249.5], b: [1282.9, 2280.1], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1292.5, 2264.3], elevA: 1, elevB: 1, deckA: -37.3, deckB: -37.3 },
  { a: [1282.9, 2280.1], b: [1278.6, 2317.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1274, 2291.9], elevA: 1, elevB: 1, deckA: -37.3, deckB: -37.2 },
  { a: [1278.6, 2317.7], b: [1290.3, 2353.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1281, 2347.1], elevA: 1, elevB: 1, deckA: -37.2, deckB: -37.4 },
  { a: [1290.3, 2353.6], b: [1318.7, 2382], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1304.9, 2369.6], elevA: 1, elevB: 1, deckA: -37.4, deckB: -37.7 },
  { a: [1318.7, 2382], b: [1349, 2405.5], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1331.6, 2394.5], elevA: 1, elevB: 1, deckA: -37.7, deckB: -36.9 },
  { a: [1349, 2405.5], b: [1358.6, 2411.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -36.9, deckB: -36.7 },
  { a: [1381.1, 2426.5], b: [1405.3, 2442.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1396.6, 2436.5], elevA: 1, elevB: 1, deckA: -36.2, deckB: -35.6 },
  { a: [1414, 2449.1], b: [1444.3, 2473.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -35.4, deckB: -34.7 },
  { a: [1444.3, 2473.9], b: [1472.6, 2499.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1462.8, 2489.3], elevA: 1, elevB: 1, deckA: -34.7, deckB: -34 },
  { a: [1472.6, 2499.3], b: [1493, 2532], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1480.6, 2508.6], elevA: 1, elevB: 1, deckA: -34, deckB: -33.3 },
  { a: [1493, 2532], b: [1510.6, 2566.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1504.6, 2553.3], elevA: 1, elevB: 1, deckA: -33.3, deckB: -32.6 },
  { a: [1510.6, 2566.7], b: [1522.4, 2603.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1515.4, 2578.1], elevA: 1, elevB: 1, deckA: -32.6, deckB: -31.8 },
  { a: [1522.4, 2603.8], b: [1529, 2641.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1529.8, 2630.4], elevA: 1, elevB: 1, deckA: -31.8, deckB: -31.1 },
  { a: [1529, 2641.7], b: [1530.5, 2670.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1528.8, 2651.8], elevA: 1, elevB: 1, noWall: "L", deckA: -31.1, deckB: -31.4 },
  { a: [1530.5, 2670.9], b: [1531.5, 2696.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1532.1, 2690.5], elevA: 1, elevB: 1, noWall: "L", nodeB: [1545.9, 2698.2], deckA: -31.4, deckB: -31.6 },
  { a: [1089.7, 2229], b: [1116.3, 2242.3], width: 22, curve: [1103, 2235.6], kind: "expressway", oneway: 1, lanes: 4, noWall: "R" },
  { a: [1137, 2253.4], b: [1230, 2303.1], width: 22, kind: "expressway", oneway: 1, lanes: 4 },
  { a: [1405.3, 2442.6], b: [1414, 2449.1], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1411.2, 2446.7], elevA: 1, elevB: 1, deckA: -35.6, deckB: -35.4 },
  { a: [1358.6, 2411.8], b: [1381.1, 2426.5], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -36.7, deckB: -36.2 },
  { a: [1086.8, 2234.8], b: [1110.9, 2253.1], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1096.7, 2241.1], noWall: "L", nodeA: [1089.7, 2229], elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [1110.9, 2253.1], b: [1131, 2268.4], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1125.9, 2265.6], noWall: "L", elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [1131, 2268.4], b: [1164, 2293], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1143.6, 2276.2], elevA: 1, elevB: 1, deckA: -45, deckB: -43.7 },
  { a: [1164, 2293], b: [1193.5, 2317], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -43.7, deckB: -42.6 },
  { a: [1193.5, 2317], b: [1223.8, 2338.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -42.6, deckB: -41.4 },
  { a: [1223.8, 2338.7], b: [1256.9, 2361.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -41.4, deckB: -40.2 },
  { a: [1256.9, 2361.3], b: [1289.8, 2382], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1270.4, 2370.7], elevA: 1, elevB: 1, deckA: -40.2, deckB: -39 },
  { a: [1289.8, 2382], b: [1322.6, 2401.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -39, deckB: -37.8 },
  { a: [1322.6, 2401.3], b: [1355.1, 2420.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -37.8, deckB: -36.7 },
  { a: [1355.1, 2420.9], b: [1382.1, 2432.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1364.1, 2425.5], elevA: 1, elevB: 1, noWall: "L", deckA: -36.7, deckB: -36.1 },
  { a: [1382.1, 2432.3], b: [1405.3, 2442.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1400.4, 2439.4], elevA: 1, elevB: 1, noWall: "L", nodeB: [1405.3, 2442.6], deckA: -36.1, deckB: -35.6 },
  { a: [1599.8, 2397.8], b: [1650.2, 2419.1], width: 22, kind: "expressway", oneway: -1, lanes: 4, noWall: "L" },
  { a: [1650.2, 2419.1], b: [1707.9, 2443.4], width: 22, kind: "expressway", oneway: -1, lanes: 4 },
  { a: [1560.3, 2700.1], b: [1569.4, 2671.1], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1562.9, 2688.6], elevA: 1, elevB: 1, noWall: "L", nodeA: [1545.9, 2698.2], deckA: -31.6, deckB: -31.3 },
  { a: [1569.4, 2671.1], b: [1576.9, 2646.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1576, 2652.5], elevA: 1, elevB: 1, noWall: "L", deckA: -31.3, deckB: -31.1 },
  { a: [1576.9, 2646.8], b: [1590.8, 2610.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1582.1, 2627.9], elevA: 1, elevB: 1, deckA: -31.1, deckB: -32.1 },
  { a: [1590.8, 2610.2], b: [1613.7, 2580.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1597.7, 2598.7], elevA: 1, elevB: 1, deckA: -32.1, deckB: -33.1 },
  { a: [1613.7, 2580.7], b: [1647.4, 2563.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1623.5, 2566], elevA: 1, elevB: 1, deckA: -33.1, deckB: -34.2 },
  { a: [1647.4, 2563.2], b: [1683.2, 2556.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1667.7, 2559], elevA: 1, elevB: 1, deckA: -34.2, deckB: -35 },
  { a: [1683.2, 2556.8], b: [1722.6, 2557.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1693.9, 2554.8], elevA: 1, elevB: 1, deckA: -35, deckB: -36.1 },
  { a: [1722.6, 2557.3], b: [1738.8, 2558.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1731.5, 2558], elevA: 1, elevB: 1, deckA: -36.1, deckB: -36.5 },
  { a: [1759, 2558.2], b: [1794.9, 2545], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1772.6, 2555], elevA: 1, elevB: 1, deckA: -37.1, deckB: -37.1 },
  { a: [1794.9, 2545], b: [1820.3, 2518], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1816.4, 2538.5], elevA: 1, elevB: 1, deckA: -37.1, deckB: -37 },
  { a: [1820.3, 2518], b: [1819.6, 2482.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1832, 2494.5], elevA: 1, elevB: 1, deckA: -37, deckB: -37.3 },
  { a: [1819.6, 2482.6], b: [1795.9, 2454.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1802.8, 2458.6], elevA: 1, elevB: 1, deckA: -37.3, deckB: -39.1 },
  { a: [1795.9, 2454.9], b: [1763.3, 2436.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1781.1, 2445.3], elevA: 1, elevB: 1, deckA: -39.1, deckB: -41.5 },
  { a: [1763.3, 2436.2], b: [1728.6, 2421.7], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1740.8, 2423.9], elevA: 1, elevB: 1, deckA: -41.5, deckB: -43.1 },
  { a: [1728.6, 2421.7], b: [1692.2, 2413.5], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -43.1, deckB: -44 },
  { a: [1692.2, 2413.5], b: [1655.7, 2403.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1665.9, 2407.9], elevA: 1, elevB: 1, deckA: -44, deckB: -45 },
  { a: [1655.7, 2403.9], b: [1627.1, 2397.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1646, 2401.1], noWall: "L", elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [1627.1, 2397.6], b: [1602.3, 2391.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1607.8, 2394], noWall: "L", nodeB: [1599.8, 2397.8], elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [1738.8, 2558.3], b: [1759, 2558.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1751.2, 2558.8], elevA: 1, elevB: 1, deckA: -36.5, deckB: -37.1 },
  { a: [2009.6, 2641.5], b: [2053, 2665.6], width: 22, curve: [2031.2, 2653.8], kind: "expressway", oneway: 1, lanes: 4 },
  { a: [1961.5, 2613.7], b: [2009.6, 2641.5], width: 22, curve: [1985.5, 2627.9], kind: "expressway", oneway: 1, lanes: 4, noWall: "R" },
  { a: [1683.2, 2556.8], b: [1712.8, 2562.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1694.8, 2557.1], elevA: 1, elevB: 1, noWall: "L", nodeA: [1683.2, 2556.8], deckA: -35, deckB: -35.8 },
  { a: [1712.8, 2562.3], b: [1737.7, 2567.8], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1731.9, 2567.4], elevA: 1, elevB: 1, noWall: "L", deckA: -35.8, deckB: -36.5 },
  { a: [1737.7, 2567.8], b: [1772.7, 2583.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1759.9, 2581.8], elevA: 1, elevB: 1, deckA: -36.5, deckB: -38.1 },
  { a: [1772.7, 2583.6], b: [1810.8, 2591.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -38.1, deckB: -39.4 },
  { a: [1810.8, 2591.9], b: [1846.6, 2599.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -39.4, deckB: -40.8 },
  { a: [1846.6, 2599.2], b: [1883.5, 2607.6], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -40.8, deckB: -42.2 },
  { a: [1883.5, 2607.6], b: [1919.3, 2616.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1, deckA: -42.2, deckB: -43.1 },
  { a: [1919.3, 2616.3], b: [1954.7, 2628.3], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1946.9, 2623.5], elevA: 1, elevB: 1, deckA: -43.1, deckB: -45 },
  { a: [1954.7, 2628.3], b: [1981.2, 2637.9], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1963.5, 2632.3], noWall: "L", elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [1981.2, 2637.9], b: [2006.4, 2647.2], width: 9, kind: "expressway", oneway: 1, lanes: 1, ramp: true, curve: [1998.9, 2643.5], noWall: "L", nodeB: [2009.6, 2641.5], elevA: 1, elevB: 1, deckA: -45, deckB: -45 },
  { a: [-2988, 222], b: [-3040, 354], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3040, 354], b: [-3146, 460], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3146, 460], b: [-3255.6, 571.6], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3255.6, 571.6], b: [-3357.6, 677], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3357.6, 677], b: [-3380, 710], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3380, 710], b: [-3392, 756.5], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3392, 756.5], b: [-3392, 801.4], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3392, 801.4], b: [-3368, 851.5], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3368, 851.5], b: [-3305.7, 917.1], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3305.7, 917.1], b: [-3229.7, 996.6], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3229.7, 996.6], b: [-3064, 1171], width: 22, sidewalk: 5, lanes: 4 },
  { a: [-3255.6, 571.6], b: [-3239.7, 586.1], width: 13, lanes: 2 },
  { a: [827.8, -2441.3], b: [844, -2442.7], width: 14, sidewalk: 0, townGate: true }, // 청계벽산아파트 정문
  { a: [1140.7, -2671.1], b: [1146, -2657.9], width: 11, sidewalk: 0, townGate: true }, // 청계벽산아파트 후문(청계천로)
  { a: [-3064, 1171], b: [-3012, 1240], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3012, 1240], b: [-2986, 1330], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-2986, 1330], b: [-2986, 1450], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-2986, 1450], b: [-3006, 1600], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3006, 1600], b: [-3030, 1745], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3030, 1745], b: [-3062, 1840], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3062, 1840], b: [-3120, 1918], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3120, 1918], b: [-3195, 1986], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3195, 1986], b: [-3282, 2062], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3282, 2062], b: [-3370, 2172], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3370, 2172], b: [-3450, 2268], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3450, 2268], b: [-3474, 2299], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3474, 2299], b: [-3510, 2329], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3510, 2329], b: [-3537, 2346], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3537, 2346], b: [-3590, 2366], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3590, 2366], b: [-3615, 2371], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3615, 2371], b: [-3646, 2372], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3646, 2372], b: [-3683, 2364], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3683, 2364], b: [-3717, 2356], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3717, 2356], b: [-3754, 2341], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3754, 2341], b: [-3781.6, 2325.3], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3781.6, 2325.3], b: [-3832, 2285], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3832, 2285], b: [-3905, 2222], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3905, 2222], b: [-4000, 2152], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-4000, 2152], b: [-4120, 2105], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-4120, 2105], b: [-4240, 2080], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-4240, 2080], b: [-4350, 2076], width: 22, sidewalk: 5, lanes: 4 }, // 하얏트 둘레: 소월로
  { a: [-3781.6, 2325.3], b: [-3778.8, 2376.3], width: 30, sidewalk: 3.5, lanes: 6 }, // 하얏트 둘레: 회나무로44길
  { a: [-3778.8, 2376.3], b: [-3777.8, 2404.8], width: 30, sidewalk: 3.5, lanes: 6 }, // 하얏트 둘레: 회나무로44길
  { a: [-3777.8, 2404.8], b: [-3779.5, 2430.5], width: 30, sidewalk: 3.5, lanes: 6 }, // 하얏트 둘레: 회나무로44길
  { a: [-3778.8, 2376.3], b: [-3874, 2375], width: 16, sidewalk: 3.5, lanes: 2 }, // 하얏트 둘레: 회나무로
  { a: [-3874, 2375], b: [-3935.7, 2391.1], width: 16, sidewalk: 3.5, lanes: 2 }, // 하얏트 둘레: 회나무로
  { a: [-3935.7, 2391.1], b: [-4007.6, 2411.6], width: 16, sidewalk: 3.5, lanes: 2 }, // 하얏트 둘레: 회나무로
  { a: [-3779.5, 2430.5], b: [-3800.4, 2464.7], width: 12, sidewalk: 3, lanes: 2 }, // 하얏트 둘레: 호텔 서쪽 길
  { a: [-3800.4, 2464.7], b: [-3850.1, 2505.8], width: 12, sidewalk: 3, lanes: 2 }, // 하얏트 둘레: 호텔 서쪽 길
  { a: [-3850.1, 2505.8], b: [-3884.3, 2536.6], width: 12, sidewalk: 3, lanes: 2 }, // 하얏트 둘레: 호텔 서쪽 길
  { a: [-3884.3, 2536.6], b: [-3918.6, 2570.9], width: 12, sidewalk: 3, lanes: 2 }, // 하얏트 둘레: 호텔 서쪽 길
  { a: [-3918.6, 2570.9], b: [-3952.8, 2606.8], width: 12, sidewalk: 3, lanes: 2 }, // 하얏트 둘레: 호텔 서쪽 길
  { a: [-3952.8, 2606.8], b: [-3965.8, 2622.3], width: 12, sidewalk: 3, lanes: 2 }, // 하얏트 둘레: 호텔 서쪽 길
  { a: [-3965.8, 2622.3], b: [-3977.5, 2646.2], width: 12, sidewalk: 3, lanes: 2 }, // 하얏트 둘레: 호텔 서쪽 길
  { a: [-3977.5, 2646.2], b: [-3981.9, 2673.6], width: 12, sidewalk: 3, lanes: 2 }, // 하얏트 둘레: 호텔 서쪽 길
  { a: [-3981.9, 2673.6], b: [-3981.3, 2707.9], width: 12, sidewalk: 3, lanes: 2 }, // 하얏트 둘레: 호텔 서쪽 길
  { a: [-3965.8, 2622.3], b: [-3942.5, 2635.3], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3942.5, 2635.3], b: [-3911.7, 2653.8], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3911.7, 2653.8], b: [-3874, 2677.7], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3874, 2677.7], b: [-3836.4, 2703.8], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3836.4, 2703.8], b: [-3802.1, 2734.6], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3802.1, 2734.6], b: [-3764.4, 2762], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3764.4, 2762], b: [-3726.8, 2783.9], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3726.8, 2783.9], b: [-3685.7, 2814.1], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3685.7, 2814.1], b: [-3627.4, 2796.2], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3627.4, 2796.2], b: [-3576.1, 2775.7], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3576.1, 2775.7], b: [-3521.3, 2755.8], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3521.3, 2755.8], b: [-3466.5, 2740.4], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3466.5, 2740.4], b: [-3425.4, 2714.7], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3425.4, 2714.7], b: [-3368.9, 2718.8], width: 10, lanes: 2 }, // 하얏트 둘레: 호텔 남쪽 골목
  { a: [-3590, 2366], b: [-3579.6, 2389.3], width: 11, lanes: 2 }, // 하얏트 둘레: 주차장 들머리
  // ── 한강다리·강변북로·올림픽대로 (위성지도 정밀 배치) ── 강변북로 서측~이촌~동작~반포
  { a: [-3084.7, 5445.2], b: [-3261.3, 5673.7], width: 24, kind: "expressway" },
  { a: [-3458.8, 5821.6], b: [-3757.6, 6000.9], width: 24, kind: "expressway" },
  { a: [-3757.6, 6000.9], b: [-4076.9, 6155.6], width: 24, kind: "expressway" },
  { a: [-4076.9, 6155.6], b: [-4426.8, 6320.5], width: 24, kind: "expressway" },
  { a: [-4426.8, 6320.5], b: [-4805.2, 6494.9], width: 24, kind: "expressway" },
  { a: [-4805.2, 6494.9], b: [-5202.9, 6589.3], width: 24, kind: "expressway" },
  { a: [-5202.9, 6589.3], b: [-5656.3, 6649.1], width: 24, kind: "expressway" },
  { a: [-5656.3, 6649.1], b: [-5999.7, 6654], width: 24, kind: "expressway" },
  { a: [-5999.7, 6654], b: [-6398.1, 6634.1], width: 24, kind: "expressway" },
  { a: [-6398.1, 6634.1], b: [-6796.1, 6559.5], width: 24, kind: "expressway" },
  { a: [-6796.1, 6559.5], b: [-7094.5, 6460], width: 24, kind: "expressway" },
  { a: [-7094.5, 6460], b: [-7393.6, 6340.3], width: 24, kind: "expressway" },
  { a: [-7393.6, 6340.3], b: [-7693.3, 6200.5], width: 24, kind: "expressway" },
  { a: [-7693.3, 6200.5], b: [-7943.4, 6085.4], width: 24, kind: "expressway" },
  { a: [-7943.4, 6085.4], b: [-8343.8, 5905.2], width: 24, kind: "expressway" },
  { a: [-8343.8, 5905.2], b: [-8769.3, 5721.1], width: 24, kind: "expressway" },
  { a: [-8769.3, 5721.1], b: [-9044.7, 5621.0], width: 24, kind: "expressway" },
  { a: [-9044.7, 5621.0], b: [-9258.6, 5536.4], width: 24, kind: "expressway" },
  { a: [-9258.6, 5536.4], b: [-9431.1, 5437.9], width: 24, kind: "expressway" },
  { a: [-9431.1, 5437.9], b: [-9578.5, 5300.3], width: 24, kind: "expressway" },
  { a: [-9578.5, 5300.3], b: [-9696.5, 5123.4], width: 24, kind: "expressway" },
  { a: [-9696.5, 5123.4], b: [-9785.6, 4875.9], width: 24, kind: "expressway" },
  { a: [-9785.6, 4875.9], b: [-9855.4, 4556.4], width: 24, kind: "expressway" },
  { a: [-9855.4, 4556.4], b: [-9935.6, 4275.9], width: 24, kind: "expressway" },
  { a: [-9964.4, 4284.1], b: [-9884.6, 4563.6], width: 24, kind: "expressway" },
  { a: [-9884.6, 4563.6], b: [-9814.4, 4884.1], width: 24, kind: "expressway" },
  { a: [-9814.4, 4884.1], b: [-9723.5, 5136.6], width: 24, kind: "expressway" },
  { a: [-9723.5, 5136.6], b: [-9601.5, 5319.7], width: 24, kind: "expressway" },
  { a: [-9601.5, 5319.7], b: [-9448.9, 5462.1], width: 24, kind: "expressway" },
  { a: [-9448.9, 5462.1], b: [-9271.4, 5563.6], width: 24, kind: "expressway" },
  { a: [-9271.4, 5563.6], b: [-9055.3, 5649.0], width: 24, kind: "expressway" },
  { a: [-9055.3, 5649.0], b: [-8780.7, 5748.9], width: 24, kind: "expressway" },
  { a: [-8780.7, 5748.9], b: [-8356.2, 5934.8], width: 24, kind: "expressway" },
  { a: [-8356.2, 5934.8], b: [-7956.6, 6114.6], width: 24, kind: "expressway" },
  { a: [-7956.6, 6114.6], b: [-7706.7, 6229.5], width: 24, kind: "expressway" },
  { a: [-7706.7, 6229.5], b: [-7406.4, 6369.7], width: 24, kind: "expressway" },
  { a: [-7406.4, 6369.7], b: [-7105.5, 6490], width: 24, kind: "expressway" },
  { a: [-7105.5, 6490], b: [-6803.9, 6590.5], width: 24, kind: "expressway" },
  { a: [-6803.9, 6590.5], b: [-6401.9, 6665.9], width: 24, kind: "expressway" },
  { a: [-6401.9, 6665.9], b: [-6000.3, 6686], width: 24, kind: "expressway" },
  { a: [-6000.3, 6686], b: [-5653.7, 6680.9], width: 24, kind: "expressway" },
  { a: [-5653.7, 6680.9], b: [-5197.1, 6620.7], width: 24, kind: "expressway" },
  { a: [-5197.1, 6620.7], b: [-4794.8, 6525.1], width: 24, kind: "expressway" },
  { a: [-4794.8, 6525.1], b: [-4413.2, 6349.5], width: 24, kind: "expressway" },
  { a: [-4413.2, 6349.5], b: [-4063.1, 6184.4], width: 24, kind: "expressway" },
  { a: [-4063.1, 6184.4], b: [-3742.4, 6029.1], width: 24, kind: "expressway" },
  { a: [-3742.4, 6029.1], b: [-3441.2, 5848.4], width: 24, kind: "expressway" },
  { a: [-3441.2, 5848.4], b: [-3238.7, 5696.3], width: 24, kind: "expressway" },
  { a: [-3238.7, 5696.3], b: [-3059.3, 5464.8], width: 24, kind: "expressway", elevA: 0, elevB: 5 },
  { a: [-3085, 5445], b: [-3084.7, 5445.2], width: 24, kind: "expressway" },
  { a: [-3059.3, 5464.8], b: [-3060, 5465], width: 24, kind: "expressway", elevA: 5, elevB: 5 },
  // 강변북로 동측 (서울숲 트리마제~성수2가~영동대교·청담대교 북단)
  { a: [5960, 4120], b: [5755, 4020], width: 22, kind: "expressway" },
  { a: [5755, 4020], b: [5250, 3815], width: 22, kind: "expressway" },
  { a: [5250, 3815], b: [4785, 3645], width: 22, kind: "expressway" },
  { a: [4785, 3645], b: [4480, 3535], width: 22, kind: "expressway" },
  { a: [4480, 3535], b: [4050, 3380], width: 22, kind: "expressway" },
  { a: [4050, 3380], b: [3600, 3220], width: 22, kind: "expressway" },
  { a: [3600, 3220], b: [3150, 3060], width: 22, kind: "expressway" },
  { a: [3150, 3060], b: [2750, 2915], width: 22, kind: "expressway" },
  { a: [2750, 2915], b: [2400, 2790], width: 22, kind: "expressway" },
  { a: [2400, 2836], b: [2740, 2952], width: 22, kind: "expressway" },
  { a: [2740, 2952], b: [3140, 3098], width: 22, kind: "expressway" },
  { a: [3140, 3098], b: [3590, 3258], width: 22, kind: "expressway" },
  { a: [3590, 3258], b: [4040, 3418], width: 22, kind: "expressway" },
  { a: [4040, 3418], b: [4470, 3572], width: 22, kind: "expressway" },
  { a: [4470, 3572], b: [4775, 3682], width: 22, kind: "expressway" },
  { a: [4775, 3682], b: [5240, 3852], width: 22, kind: "expressway" },
  { a: [5240, 3852], b: [5745, 4058], width: 22, kind: "expressway" },
  { a: [5745, 4058], b: [5950, 4158], width: 22, kind: "expressway" },
  // 한강대교 (노들섬 경유) 및 한강대로·IC 램프
  { a: [-8775, 5735], b: [-9070, 6425], width: 28, bridge: true, bridgeStyle: "arch", elevA: 1, elevB: 1, deckA: -38.9, deckB: -39.2 },
  { a: [-9070, 6425], b: [-9355, 7075], width: 28, bridge: true, bridgeStyle: "arch", elevA: 1, elevB: 1, deckA: -39.2, deckB: -39.5 },
  { a: [-9355, 7075], b: [-9510, 7450], width: 26, elevA: 13 },
  { a: [-9510, 7450], b: [-9750, 7950], width: 24 },
  { a: [-8520, 5835], b: [-8775, 5735], curve: [-8655, 5800], width: 10, kind: "expressway", elevB: 10 },
  { a: [-8775, 5735], b: [-9045, 5621], curve: [-8915, 5660], width: 10, kind: "expressway", elevA: 10 },
  { a: [-9055, 5649], b: [-8760, 5665], curve: [-8900, 5635], width: 10, kind: "expressway", elevB: 9 },
  { a: [-8760, 5665], b: [-8500, 5875], curve: [-8620, 5785], width: 10, kind: "expressway", elevA: 9 },
  { a: [-9067, 7238], b: [-9355, 7075], curve: [-9220, 7175], width: 10, kind: "expressway", elevB: 13 },
  { a: [-9355, 7075], b: [-9690, 6940], curve: [-9525, 6990], width: 10, kind: "expressway", elevA: 13 },
  { a: [-9680, 6975], b: [-9400, 7180], curve: [-9530, 7105], width: 10, kind: "expressway", elevB: 9 },
  { a: [-9400, 7180], b: [-9053, 7212], curve: [-9225, 7220], width: 10, kind: "expressway", elevA: 9 },
  // 동작대교 (위성 정렬·아치교) 및 북단·남단 IC
  { a: [-5695, 6365], b: [-5655, 6665], width: 32, bridge: true, elevA: 5, elevB: 10, deckA: -41.5, deckB: -36 },
  { a: [-5655, 6665], b: [-5790, 7250], width: 34, bridge: true, bridgeStyle: "arch", elevA: 1, elevB: 1, deckA: -36, deckB: -36 },
  { a: [-5790, 7250], b: [-5925, 7900], width: 34, bridge: true, bridgeStyle: "arch", elevA: 1, elevB: 1, deckA: -36, deckB: -36 },
  { a: [-5925, 7900], b: [-6035, 8580], width: 34, bridge: true, bridgeStyle: "arch", elevA: 1, elevB: 1, deckA: -36, deckB: -36.5 },
  { a: [-6035, 8580], b: [-6075, 8920], width: 30, elevA: 10, elevB: 2 },
  { a: [-6075, 8920], b: [-6020, 9220], width: 28 },
  { a: [-5360, 6620], b: [-5665, 6480], curve: [-5520, 6600], width: 10, kind: "expressway", elevB: 7 },
  { a: [-5675, 6480], b: [-5960, 6655], curve: [-5810, 6625], width: 10, kind: "expressway", elevA: 7 },
  { a: [-5960, 6685], b: [-5675, 6580], curve: [-5800, 6660], width: 10, kind: "expressway", elevB: 8 },
  { a: [-5635, 6580], b: [-5350, 6655], curve: [-5500, 6650], width: 10, kind: "expressway", elevA: 8 },
  { a: [-6380, 8620], b: [-6045, 8680], curve: [-6210, 8680], width: 10, kind: "expressway", elevB: 7 },
  { a: [-6045, 8680], b: [-5720, 8640], curve: [-5880, 8680], width: 10, kind: "expressway", elevA: 7 },
  { a: [-5720, 8605], b: [-6030, 8540], curve: [-5870, 8560], width: 10, kind: "expressway", elevB: 9 },
  { a: [-6030, 8540], b: [-6360, 8580], curve: [-6200, 8540], width: 10, kind: "expressway", elevA: 9 },
  { a: [-6650, 8660], b: [-6350, 8860], width: 22 },
  { a: [-6350, 8860], b: [-6075, 9060], width: 22 },
  { a: [-6075, 9060], b: [-5750, 9220], width: 22 },
  // 반포대교 (무지개 분수교·위성 정렬) 및 북단·남단 IC·반포대로
  { a: [-4175, 5940], b: [-4090, 6200], width: 30, bridge: true, elevA: 12, elevB: 11, deckA: -35.5, deckB: -35.5 },
  { a: [-4090, 6200], b: [-3920, 6680], width: 28, bridge: true, bridgeStyle: "rainbow", elevA: 1, elevB: 1, deckA: -35.5, deckB: -35.5 },
  { a: [-3920, 6680], b: [-3740, 7180], width: 28, bridge: true, bridgeStyle: "rainbow", elevA: 1, elevB: 1, deckA: -35.5, deckB: -35.5 },
  { a: [-3740, 7180], b: [-3555, 7700], width: 28, bridge: true, bridgeStyle: "rainbow", elevA: 1, elevB: 1, deckA: -35.5, deckB: -36 },
  { a: [-3555, 7700], b: [-3450, 8010], width: 28, elevA: 10 },
  { a: [-3450, 8010], b: [-3320, 8380], width: 28 },
  { a: [-3320, 8380], b: [-3180, 8780], width: 28 },
  { a: [-3650, 7440], b: [-3940, 7460], width: 10, bridge: true, elevA: 1, elevB: 1, deckA: -49.5, deckB: -52.5 },
  { a: [-4360, 6285], b: [-4120, 6100], curve: [-4220, 6215], width: 10, kind: "expressway", elevB: 10 },
  { a: [-4105, 6110], b: [-3810, 6035], curve: [-3970, 6045], width: 10, kind: "expressway", elevA: 10 },
  { a: [-3820, 6085], b: [-4085, 6220], curve: [-3950, 6175], width: 10, kind: "expressway", elevB: 9 },
  { a: [-4085, 6220], b: [-4340, 6335], curve: [-4220, 6300], width: 10, kind: "expressway", elevA: 9 },
  { a: [-3830, 7850], b: [-3520, 7800], curve: [-3660, 7860], width: 10, kind: "expressway", elevB: 7 },
  { a: [-3520, 7800], b: [-3270, 7490], curve: [-3360, 7670], width: 10, kind: "expressway", elevA: 7 },
  { a: [-3300, 7450], b: [-3590, 7610], curve: [-3430, 7510], width: 10, kind: "expressway", elevB: 9 },
  { a: [-3590, 7610], b: [-3860, 7815], curve: [-3740, 7695], width: 10, kind: "expressway", elevA: 9 },
  { a: [-4650, 8720], b: [-3980, 8540], width: 24 },
  { a: [-3980, 8540], b: [-3320, 8380], width: 24 },
  { a: [-3320, 8380], b: [-2650, 8210], width: 24 },
  { a: [-2650, 8210], b: [-1880, 8010], width: 24 },
  // 영동대교·동일로·영동대로 및 북단·남단 IC
  { a: [5220, 2480], b: [5010, 3040], width: 28 },
  { a: [5010, 3040], b: [4805, 3600], width: 30, elevB: 10 },
  { a: [4805, 3600], b: [4540, 4240], width: 30, bridge: true, bridgeStyle: "girder", elevA: 1, elevB: 1, deckA: -36.5, deckB: -36.5 },
  { a: [4540, 4240], b: [4265, 4870], width: 30, bridge: true, bridgeStyle: "girder", elevA: 1, elevB: 1, deckA: -36.5, deckB: -37 },
  { a: [4265, 4870], b: [4205, 5180], width: 30, elevA: 9 },
  { a: [4205, 5180], b: [4285, 5650], width: 30 },
  { a: [4285, 5650], b: [4395, 6100], width: 30 },
  { a: [4460, 3530], b: [4855, 3470], curve: [4650, 3440], width: 10, kind: "expressway", elevB: 8 },
  { a: [4855, 3470], b: [5130, 3770], curve: [5060, 3580], width: 10, kind: "expressway", elevA: 8 },
  { a: [5110, 3810], b: [4765, 3715], curve: [4940, 3800], width: 10, kind: "expressway", elevB: 9 },
  { a: [4765, 3715], b: [4450, 3570], curve: [4600, 3685], width: 10, kind: "expressway", elevA: 9 },
  { a: [3960, 4635], b: [4265, 4870], curve: [4150, 4700], width: 10, kind: "expressway", elevB: 9 },
  { a: [4265, 4870], b: [4520, 5170], curve: [4350, 5070], width: 10, kind: "expressway", elevA: 9 },
  { a: [4560, 5140], b: [4230, 5020], curve: [4370, 5120], width: 10, kind: "expressway", elevB: 6 },
  { a: [4230, 5020], b: [3940, 4680], curve: [4060, 4890], width: 10, kind: "expressway", elevA: 6 },
  // 청담대교 (복층 트러스교) 및 북단 원형 램프·남단 접속
  { a: [5960, 3620], b: [5775, 4090], width: 26, elevA: 2, elevB: 12 },
  { a: [5775, 4090], b: [5530, 4840], width: 26, bridge: true, bridgeStyle: "truss", elevA: 1, elevB: 1, deckA: -34.5, deckB: -35.5 },
  { a: [5530, 4840], b: [5295, 5580], width: 26, bridge: true, bridgeStyle: "truss", elevA: 1, elevB: 1, deckA: -35.5, deckB: -37 },
  { a: [5295, 5580], b: [5520, 6060], width: 26, elevA: 9 },
  { a: [5480, 3920], b: [5655, 4120], curve: [5530, 4070], width: 9, kind: "expressway", elevB: 6 },
  { a: [5655, 4120], b: [5775, 4090], curve: [5730, 4170], width: 9, kind: "expressway", elevA: 6, elevB: 12 },
  { a: [5775, 4090], b: [5520, 3955], curve: [5680, 3960], width: 9, kind: "expressway", elevA: 12 },
  { a: [5060, 5545], b: [5295, 5580], curve: [5180, 5590], width: 10, kind: "expressway", elevB: 9 },
  { a: [5295, 5580], b: [5580, 5970], curve: [5420, 5810], width: 10, kind: "expressway", elevA: 9 },
  // 올림픽대로 (노량진~동작~반포~한남~동호~성수~영동~청담 전 구간)
  { a: [5671.2, 6070.1], b: [5329.9, 5683.8], width: 22, kind: "expressway" },
  { a: [5329.9, 5683.8], b: [5008.3, 5482.5], width: 22, kind: "expressway" },
  { a: [5008.3, 5482.5], b: [4589.7, 5188.6], width: 22, kind: "expressway" },
  { a: [4589.7, 5188.6], b: [4276.2, 4860.1], width: 22, kind: "expressway" },
  { a: [4276.2, 4860.1], b: [4129.7, 4668.5], width: 22, kind: "expressway" },
  { a: [4129.7, 4668.5], b: [3855.8, 4506.1], width: 22, kind: "expressway" },
  { a: [3855.8, 4506.1], b: [3354.4, 4345.7], width: 22, kind: "expressway" },
  { a: [3354.4, 4345.7], b: [2754.5, 4170.7], width: 22, kind: "expressway" },
  { a: [2754.5, 4170.7], b: [2204.9, 3985.8], width: 22, kind: "expressway" },
  { a: [2204.9, 3985.8], b: [1790.1, 3840.9], width: 22, kind: "expressway" },
  { a: [1790.1, 3840.9], b: [1414.9, 3700.8], width: 22, kind: "expressway" },
  { a: [1414.9, 3700.8], b: [1169.5, 3625.7], width: 22, kind: "expressway" },
  { a: [1169.5, 3625.7], b: [823, 3515.3], width: 22, kind: "expressway" },
  { a: [823, 3515.3], b: [482.6, 3485.2], width: 22, kind: "expressway" },
  { a: [482.6, 3485.2], b: [180.8, 3618.1], width: 22, kind: "expressway" },
  { a: [180.8, 3618.1], b: [-32.6, 3881.9], width: 22, kind: "expressway" },
  { a: [-32.6, 3881.9], b: [-178, 4172.6], width: 22, kind: "expressway" },
  { a: [-178, 4172.6], b: [-441.8, 4600.8], width: 22, kind: "expressway" },
  { a: [-441.8, 4600.8], b: [-830.5, 5009.3], width: 22, kind: "expressway" },
  { a: [-830.5, 5009.3], b: [-1170.8, 5319.6], width: 22, kind: "expressway" },
  { a: [-1170.8, 5319.6], b: [-1461.2, 5660.1], width: 22, kind: "expressway" },
  { a: [-1461.2, 5660.1], b: [-1851.3, 6090.1], width: 22, kind: "expressway" },
  { a: [-1851.3, 6090.1], b: [-2271.2, 6580], width: 22, kind: "expressway" },
  { a: [-2271.2, 6580], b: [-2710.3, 7059.1], width: 22, kind: "expressway" },
  { a: [-2710.3, 7059.1], b: [-3148.8, 7407.9], width: 22, kind: "expressway" },
  { a: [-3148.8, 7407.9], b: [-3573.1, 7687.4], width: 22, kind: "expressway" },
  { a: [-3573.1, 7687.4], b: [-3828, 7847.3], width: 22, kind: "expressway" },
  { a: [-3828, 7847.3], b: [-4257.6, 8117.1], width: 22, kind: "expressway" },
  { a: [-4257.6, 8117.1], b: [-4706, 8366.2], width: 22, kind: "expressway" },
  { a: [-4706, 8366.2], b: [-5153.9, 8505.5], width: 22, kind: "expressway" },
  { a: [-5153.9, 8505.5], b: [-5602.2, 8605.2], width: 22, kind: "expressway" },
  { a: [-5602.2, 8605.2], b: [-6035, 8635], width: 22, kind: "expressway" },
  { a: [-6035, 8635], b: [-6396.7, 8605.4], width: 22, kind: "expressway" },
  { a: [-6396.7, 8605.4], b: [-6793.3, 8466.6], width: 22, kind: "expressway" },
  { a: [-6793.3, 8466.6], b: [-7192.8, 8206.8], width: 22, kind: "expressway" },
  { a: [-7192.8, 8206.8], b: [-7693, 7976.7], width: 22, kind: "expressway" },
  { a: [-7693, 7976.7], b: [-8192.7, 7676.9], width: 22, kind: "expressway" },
  { a: [-8192.7, 7676.9], b: [-8743.9, 7386.3], width: 22, kind: "expressway" },
  { a: [-8743.9, 7386.3], b: [-9052.9, 7211.8], width: 22, kind: "expressway" },
  { a: [-9052.9, 7211.8], b: [-9348.9, 7061.3], width: 22, kind: "expressway" },
  { a: [-9348.9, 7061.3], b: [-9744.4, 6901.1], width: 22, kind: "expressway" },
  { a: [-9744.4, 6901.1], b: [-10124.4, 6751.1], width: 22, kind: "expressway" },
  { a: [-10124.4, 6751.1], b: [-10429.3, 6626.1], width: 22, kind: "expressway" },
  { a: [-10429.3, 6626.1], b: [-10685.4, 6520.7], width: 22, kind: "expressway" },
  { a: [-10685.4, 6520.7], b: [-10978.2, 6450.1], width: 22, kind: "expressway" },
  { a: [-10978.2, 6450.1], b: [-11280.0, 6450.0], width: 22, kind: "expressway" },
  { a: [-11280.0, 6480.0], b: [-10981.8, 6479.9], width: 22, kind: "expressway" },
  { a: [-10981.8, 6479.9], b: [-10694.6, 6549.3], width: 22, kind: "expressway" },
  { a: [-10694.6, 6549.3], b: [-10440.7, 6653.9], width: 22, kind: "expressway" },
  { a: [-10440.7, 6653.9], b: [-10135.6, 6778.9], width: 22, kind: "expressway" },
  { a: [-10135.6, 6778.9], b: [-9755.6, 6928.9], width: 22, kind: "expressway" },
  { a: [-9755.6, 6928.9], b: [-9361.1, 7088.7], width: 22, kind: "expressway" },
  { a: [-9361.1, 7088.7], b: [-9067.1, 7238.2], width: 22, kind: "expressway" },
  { a: [-9067.1, 7238.2], b: [-8756.1, 7413.7], width: 22, kind: "expressway" },
  { a: [-8756.1, 7413.7], b: [-8207.3, 7703.1], width: 22, kind: "expressway" },
  { a: [-8207.3, 7703.1], b: [-7707, 8003.3], width: 22, kind: "expressway" },
  { a: [-7707, 8003.3], b: [-7207.2, 8233.2], width: 22, kind: "expressway" },
  { a: [-7207.2, 8233.2], b: [-6806.7, 8493.4], width: 22, kind: "expressway" },
  { a: [-6806.7, 8493.4], b: [-6403.3, 8634.6], width: 22, kind: "expressway" },
  { a: [-6403.3, 8634.6], b: [-6035, 8665], width: 22, kind: "expressway" },
  { a: [-6035, 8665], b: [-5597.8, 8634.8], width: 22, kind: "expressway" },
  { a: [-5597.8, 8634.8], b: [-5146.1, 8534.5], width: 22, kind: "expressway" },
  { a: [-5146.1, 8534.5], b: [-4694, 8393.8], width: 22, kind: "expressway" },
  { a: [-4694, 8393.8], b: [-4242.4, 8142.9], width: 22, kind: "expressway" },
  { a: [-4242.4, 8142.9], b: [-3812, 7872.7], width: 22, kind: "expressway" },
  { a: [-3812, 7872.7], b: [-3556.9, 7712.6], width: 22, kind: "expressway" },
  { a: [-3556.9, 7712.6], b: [-3131.2, 7432.1], width: 22, kind: "expressway" },
  { a: [-3131.2, 7432.1], b: [-2689.7, 7080.9], width: 22, kind: "expressway" },
  { a: [-2689.7, 7080.9], b: [-2248.8, 6600], width: 22, kind: "expressway" },
  { a: [-2248.8, 6600], b: [-1828.7, 6109.9], width: 22, kind: "expressway" },
  { a: [-1828.7, 6109.9], b: [-1438.8, 5679.9], width: 22, kind: "expressway" },
  { a: [-1438.8, 5679.9], b: [-1149.2, 5340.4], width: 22, kind: "expressway" },
  { a: [-1149.2, 5340.4], b: [-809.5, 5030.7], width: 22, kind: "expressway" },
  { a: [-809.5, 5030.7], b: [-418.2, 4619.2], width: 22, kind: "expressway" },
  { a: [-418.2, 4619.2], b: [-152, 4187.4], width: 22, kind: "expressway" },
  { a: [-152, 4187.4], b: [-7.4, 3898.1], width: 22, kind: "expressway" },
  { a: [-7.4, 3898.1], b: [199.2, 3641.9], width: 22, kind: "expressway" },
  { a: [199.2, 3641.9], b: [487.4, 3514.8], width: 22, kind: "expressway" },
  { a: [487.4, 3514.8], b: [817, 3544.7], width: 22, kind: "expressway" },
  { a: [817, 3544.7], b: [1160.5, 3654.3], width: 22, kind: "expressway" },
  { a: [1160.5, 3654.3], b: [1405.1, 3729.2], width: 22, kind: "expressway" },
  { a: [1405.1, 3729.2], b: [1779.9, 3869.1], width: 22, kind: "expressway" },
  { a: [1779.9, 3869.1], b: [2195.1, 4014.2], width: 22, kind: "expressway" },
  { a: [2195.1, 4014.2], b: [2745.5, 4199.3], width: 22, kind: "expressway" },
  { a: [2745.5, 4199.3], b: [3345.6, 4374.3], width: 22, kind: "expressway" },
  { a: [3345.6, 4374.3], b: [3844.2, 4533.9], width: 22, kind: "expressway" },
  { a: [3844.2, 4533.9], b: [4110.3, 4691.5], width: 22, kind: "expressway" },
  { a: [4110.3, 4691.5], b: [4253.8, 4879.9], width: 22, kind: "expressway" },
  { a: [4253.8, 4879.9], b: [4570.3, 5211.4], width: 22, kind: "expressway" },
  { a: [4570.3, 5211.4], b: [4991.7, 5507.5], width: 22, kind: "expressway" },
  { a: [4991.7, 5507.5], b: [5310.1, 5706.2], width: 22, kind: "expressway" },
  { a: [5310.1, 5706.2], b: [5648.8, 6089.9], width: 22, kind: "expressway" },
  // 한남·동호·성수대교 남단 IC 램프
  { a: [-1430, 5620], b: [-1120, 5380], curve: [-1310, 5600], width: 10, kind: "expressway", elevB: 5 },
  { a: [-1150, 5340], b: [-860, 5050], curve: [-960, 5220], width: 10, kind: "expressway", elevA: 6 },
  { a: [-890, 5010], b: [-1220, 5270], curve: [-1070, 5110], width: 10, kind: "expressway", elevB: 8 },
  { a: [-1220, 5270], b: [-1460, 5645], curve: [-1360, 5420], width: 10, kind: "expressway", elevA: 8 },
  { a: [-190, 4210], b: [35, 4000], curve: [-70, 4160], width: 10, kind: "expressway", elevB: 4 },
  { a: [35, 4000], b: [200, 3645], curve: [175, 3855], width: 10, kind: "expressway", elevA: 4 },
  { a: [170, 3605], b: [-55, 3840], curve: [45, 3670], width: 10, kind: "expressway", elevB: 7 },
  { a: [1065, 3595], b: [1420, 3530], curve: [1255, 3505], width: 10, kind: "expressway", elevB: 9 },
  { a: [1420, 3530], b: [1765, 3840], curve: [1625, 3620], width: 10, kind: "expressway", elevA: 9 },
  { a: [1415, 3720], b: [1545, 3640], curve: [1540, 3735], width: 9, kind: "expressway", elevA: 6, elevB: 4 },
  { a: [1545, 3640], b: [1420, 3585], curve: [1530, 3555], width: 9, kind: "expressway", elevA: 4, elevB: 8 },
  { a: [1395, 3645], b: [1225, 3615], curve: [1295, 3565], width: 9, kind: "expressway", elevA: 8, elevB: 3 },
  { a: [1225, 3615], b: [1385, 3720], curve: [1220, 3710], width: 9, kind: "expressway", elevA: 3 },
  // 주변 주요 간선도로 (이태원로·녹사평대로·뚝섬로·용산역 주변)
  { a: [-6950, 3280], b: [-6800, 3440], width: 22 },
  { a: [-6800, 3440], b: [-6200, 3425], width: 22 },
  { a: [-6200, 3425], b: [-5500, 3405], width: 22 },
  { a: [-5500, 3405], b: [-5170, 3420], width: 24 },
  { a: [-5170, 3420], b: [-4700, 3470], width: 24 },
  { a: [-4700, 3470], b: [-4100, 3470], width: 24 },
  { a: [-4100, 3470], b: [-3580, 3435], width: 24 },
  { a: [-3580, 3435], b: [-3180, 3240], width: 24 },
  { a: [-3180, 3240], b: [-2800, 2940], width: 24 },
  { a: [-2800, 2940], b: [-2600, 3350], width: 24 },
  { a: [-2600, 3350], b: [-2440, 3740], width: 24 },
  { a: [-5190, 2400], b: [-5220, 2900], width: 24 },
  { a: [-5220, 2900], b: [-5170, 3420], width: 24 },
  { a: [-5170, 3420], b: [-4950, 3650], width: 26 },
  { a: [-4950, 3650], b: [-4720, 4000], width: 26 },
  { a: [-4720, 4000], b: [-4520, 4420], width: 26 },
  { a: [2400, 2400], b: [3150, 2630], width: 22 },
  { a: [3150, 2630], b: [3950, 2860], width: 22 },
  { a: [3950, 2860], b: [4650, 3070], width: 22 },
  { a: [4650, 3070], b: [5010, 3040], width: 22 },
  { a: [5010, 3040], b: [5750, 3440], width: 22 },
  { a: [-7655, 4240], b: [-7731.7, 4350], width: 40, lanes: 8, sidewalk: 5 }, // 한강대로(신용산역 앞)
  { a: [-7731.7, 4350], b: [-7920, 4620], width: 40, lanes: 8, sidewalk: 5 }, // 한강대로(신용산역 앞)
  { a: [-7920, 4620], b: [-8030, 4772.5], width: 40, lanes: 8, sidewalk: 5 }, // 한강대로(신용산역 앞)
  { a: [-8030, 4772.5], b: [-8230, 5050], width: 40, lanes: 8, sidewalk: 5 }, // 한강대로(신용산역 앞)
  { a: [-8230, 5050], b: [-8360, 5230], width: 40, lanes: 8, sidewalk: 5 }, // 한강대로(신용산역 앞)
  { a: [-8360, 5230], b: [-8500, 5400], width: 30, lanes: 6, sidewalk: 3, railing: true, elevA: 0, elevB: 7.5 }, // 한강대로(경의중앙선 위로 넘어 한강대교로)
  { a: [-8500, 5400], b: [-8570, 5485], width: 30, lanes: 6, sidewalk: 3, railing: true, elevA: 7.5, elevB: 11.5 }, // 한강대로(경의중앙선 위로 넘어 한강대교로)
  { a: [-8570, 5485], b: [-8660, 5595], width: 30, lanes: 6, sidewalk: 3, railing: true, elevA: 11.5, elevB: 11.5 }, // 한강대로(경의중앙선 위로 넘어 한강대교로)
  { a: [-8660, 5595], b: [-8775, 5735], width: 30, lanes: 6, sidewalk: 3, railing: true, elevA: 11.5, elevB: 10 }, // 한강대로(경의중앙선 위로 넘어 한강대교로)
  { a: [-7265, 5810], b: [-7419.2, 5795.3], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-7419.2, 5795.3], b: [-7573, 5777.1], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-7573, 5777.1], b: [-7726.4, 5756.1], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-7726.4, 5756.1], b: [-7879.2, 5731.2], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-7879.2, 5731.2], b: [-8033.4, 5718.2], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-8033.4, 5718.2], b: [-8187.2, 5704.5], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-8187.2, 5704.5], b: [-8336.2, 5662.2], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-8336.2, 5662.2], b: [-8486.4, 5625], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-8486.4, 5625], b: [-8640, 5605], width: 20, lanes: 4, sidewalk: 4 }, // 이촌로(서측)
  { a: [-7828, 4258], b: [-7865, 4292], width: 36, lanes: 6, sidewalk: 4 }, // 한강대로23길(용산역 광장 앞)
  { a: [-7865, 4292], b: [-7918, 4346], width: 36, lanes: 6, sidewalk: 4 }, // 한강대로23길(용산역 광장 앞)
  { a: [-7918, 4346], b: [-7979, 4423], width: 36, lanes: 6, sidewalk: 4 }, // 한강대로23길(용산역 광장 앞)
  { a: [-7979, 4423], b: [-8039, 4502], width: 36, lanes: 6, sidewalk: 4 }, // 한강대로23길(용산역 광장 앞)
  { a: [-8039, 4502], b: [-8094, 4573], width: 36, lanes: 6, sidewalk: 4 }, // 한강대로23길(용산역 광장 앞)
  { a: [-8094, 4573], b: [-8134, 4624], width: 36, lanes: 6, sidewalk: 4 }, // 한강대로23길(용산역 광장 앞)
  { a: [-8134, 4624], b: [-8030, 4772.5], width: 22, lanes: 4, sidewalk: 4 }, // 한강대로29길
  { a: [-8039, 4502], b: [-7920, 4620], width: 18, lanes: 4, sidewalk: 3 }, // 용산역 앞 공원 북쪽 길
  { a: [-8134, 4624], b: [-8168.1, 4623.2], width: 11, lanes: 2 }, // 한강대로21나길(용산역 남쪽)
  { a: [-8168.1, 4623.2], b: [-8202.7, 4620.1], width: 11, lanes: 2 }, // 한강대로21나길(용산역 남쪽)
  { a: [-8202.7, 4620.1], b: [-8310.1, 4507], width: 11, lanes: 2 }, // 한강대로21나길(용산역 남쪽)
  { a: [-8310.1, 4507], b: [-8400, 4655], width: 11, lanes: 2, sidewalk: 2 }, // 한강대로21길
  { a: [-8400, 4655], b: [-8500, 4800], width: 11, lanes: 2, sidewalk: 2 }, // 한강대로21길
  { a: [-8500, 4800], b: [-8560, 4888], width: 11, lanes: 2, sidewalk: 2 }, // 한강대로21길
  { a: [-8560, 4888], b: [-8500, 4990], width: 11, lanes: 2, sidewalk: 2 }, // 한강대로21길
  { a: [-8500, 4990], b: [-8400, 5085], width: 11, lanes: 2, sidewalk: 2 }, // 한강대로21길
  { a: [-8400, 5085], b: [-8291, 5135], width: 11, lanes: 2, sidewalk: 2 }, // 한강대로21길
  { a: [-7731.7, 4350], b: [-7828, 4258], width: 24, lanes: 4, sidewalk: 3 }, // 새창로(신용산지하차도)
  { a: [-7828, 4258], b: [-7925, 4162], width: 24, lanes: 4, sidewalk: 3 }, // 새창로(신용산지하차도)
  { a: [-7925, 4162], b: [-8066, 4012], width: 24, lanes: 4, sidewalk: 3 }, // 새창로(신용산지하차도)
  { a: [-8066, 4012], b: [-8158, 3920], width: 24, lanes: 4, sidewalk: 3 }, // 새창로(신용산지하차도)
  { a: [-8158, 3920], b: [-8215, 3868.6], width: 24, lanes: 4, sidewalk: 3 }, // 새창로(신용산지하차도)
  { a: [-8215, 3868.6], b: [-8283.5, 3812.4], width: 24, lanes: 4, sidewalk: 4 }, // 새창로
  { a: [-8283.5, 3812.4], b: [-8360.8, 3768.7], width: 24, lanes: 4, sidewalk: 4 }, // 새창로
  { a: [-8360.8, 3768.7], b: [-8439.7, 3728], width: 24, lanes: 4, sidewalk: 4 }, // 새창로
  { a: [-8439.7, 3728], b: [-8520, 3690], width: 24, lanes: 4, sidewalk: 4 }, // 새창로
  { a: [-7490, 3360], b: [-7538.6, 3431], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-7538.6, 3431], b: [-7601.8, 3489.4], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-7601.8, 3489.4], b: [-7673.5, 3537.1], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-7673.5, 3537.1], b: [-7755.3, 3563.2], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-7755.3, 3563.2], b: [-7839.7, 3580.7], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-7839.7, 3580.7], b: [-7924.1, 3597.9], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-7924.1, 3597.9], b: [-8008.8, 3614.2], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-8008.8, 3614.2], b: [-8093.6, 3629.8], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-8093.6, 3629.8], b: [-8178.4, 3645.3], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-8178.4, 3645.3], b: [-8263.1, 3661.3], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-8263.1, 3661.3], b: [-8348.3, 3674.3], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-8348.3, 3674.3], b: [-8434.1, 3682.7], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-8434.1, 3682.7], b: [-8520, 3690], width: 22, lanes: 4, sidewalk: 3 }, // 백범로(청파로에서 서쪽으로)
  { a: [-9000, 3900], b: [-8916.3, 3865.7], width: 24, lanes: 6, sidewalk: 4 }, // 청파로(전자상가 앞)
  { a: [-8916.3, 3865.7], b: [-8828.9, 3843.6], width: 24, lanes: 6, sidewalk: 4 }, // 청파로(전자상가 앞)
  { a: [-8828.9, 3843.6], b: [-8738.6, 3846.9], width: 24, lanes: 6, sidewalk: 4 }, // 청파로(전자상가 앞)
  { a: [-8738.6, 3846.9], b: [-8648.4, 3853.9], width: 24, lanes: 6, sidewalk: 4 }, // 청파로(전자상가 앞)
  { a: [-8648.4, 3853.9], b: [-8558.4, 3863.2], width: 24, lanes: 6, sidewalk: 4 }, // 청파로(전자상가 앞)
  { a: [-8558.4, 3863.2], b: [-8469, 3877], width: 24, lanes: 6, sidewalk: 4 }, // 청파로(전자상가 앞)
  { a: [-8469, 3877], b: [-8379.9, 3892.5], width: 24, lanes: 6, sidewalk: 4 }, // 청파로(전자상가 앞)
  { a: [-8379.9, 3892.5], b: [-8290, 3884], width: 24, lanes: 6, sidewalk: 4 }, // 청파로(전자상가 앞)
  { a: [-8290, 3884], b: [-8215, 3868.6], width: 24, lanes: 6, sidewalk: 4 }, // 청파로(전자상가 앞)
  { a: [-8290, 3884], b: [-8268.5, 3907], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8268.5, 3907], b: [-8246, 3929.1], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8246, 3929.1], b: [-8221.3, 3948.6], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8221.3, 3948.6], b: [-8195.6, 3966.9], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8195.6, 3966.9], b: [-8169.9, 3985.1], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8169.9, 3985.1], b: [-8143.4, 4002.1], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8143.4, 4002.1], b: [-8120.1, 4022.8], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8120.1, 4022.8], b: [-8113.7, 4052.7], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8113.7, 4052.7], b: [-8134, 4076.2], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8134, 4076.2], b: [-8162.8, 4088.6], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8162.8, 4088.6], b: [-8192.5, 4098.9], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8192.5, 4098.9], b: [-8220.5, 4113.4], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8220.5, 4113.4], b: [-8247.7, 4129.2], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8247.7, 4129.2], b: [-8274.6, 4145.6], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8274.6, 4145.6], b: [-8301.5, 4162.1], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8301.5, 4162.1], b: [-8327.9, 4179.2], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8327.9, 4179.2], b: [-8354.7, 4195.8], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8354.7, 4195.8], b: [-8382.3, 4211], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-8382.3, 4211], b: [-8410, 4226], width: 11, lanes: 2 }, // 용산역 서쪽 진입로(고가 밑)
  { a: [-9000, 3900], b: [-8924.9, 3941.5], width: 15, lanes: 2, sidewalk: 2 }, // 청파로 고가 앞길
  { a: [-8924.9, 3941.5], b: [-8845.3, 3972.9], width: 15, lanes: 2, sidewalk: 2 }, // 청파로 고가 앞길
  { a: [-8845.3, 3972.9], b: [-8761.2, 3990], width: 15, lanes: 2, sidewalk: 2 }, // 청파로 고가 앞길
  { a: [-8761.2, 3990], b: [-8676.5, 4003.2], width: 15, lanes: 2, sidewalk: 2 }, // 청파로 고가 앞길
  { a: [-8676.5, 4003.2], b: [-8591.3, 4013.4], width: 15, lanes: 2, sidewalk: 2 }, // 청파로 고가 앞길
  { a: [-8591.3, 4013.4], b: [-8506, 4023], width: 15, lanes: 2, sidewalk: 2 }, // 청파로 고가 앞길
  { a: [-8506, 4023], b: [-8420.6, 4031.3], width: 15, lanes: 2, sidewalk: 2 }, // 청파로 고가 앞길
  { a: [-8420.6, 4031.3], b: [-8335, 4037], width: 15, lanes: 2, sidewalk: 2 }, // 청파로 고가 앞길
  { a: [-8335, 4037], b: [-8300, 4043], width: 14, lanes: 2, railing: true, girder: "green", elevA: 0, elevB: 2.2 }, // 청파로 고가(용산역 주차장으로)
  { a: [-8300, 4043], b: [-8268, 4054], width: 14, lanes: 2, railing: true, girder: "green", elevA: 2.2, elevB: 4.8 }, // 청파로 고가(용산역 주차장으로)
  { a: [-8268, 4054], b: [-8238, 4070], width: 14, lanes: 2, railing: true, girder: "green", elevA: 4.8, elevB: 7.4 }, // 청파로 고가(용산역 주차장으로)
  { a: [-8238, 4070], b: [-8210, 4091], width: 14, lanes: 2, railing: true, girder: "green", elevA: 7.4, elevB: 10 }, // 청파로 고가(용산역 주차장으로)
  { a: [-8210, 4091], b: [-8187, 4113], width: 14, lanes: 2, railing: true, girder: "green", elevA: 10, elevB: 12.2 }, // 청파로 고가(용산역 주차장으로)
  { a: [-8187, 4113], b: [-8171, 4128], width: 14, lanes: 2, railing: true, girder: "green", elevA: 12.2, elevB: 13 }, // 청파로 고가(용산역 주차장으로)
  { a: [-6544.2, -3711.4], b: [-6536.9, -3864.2], width: 12.4, kind: "palace" }, // [경복궁]
  { a: [-6535.6, -3890.2], b: [-6534, -3924.6], width: 12.4, kind: "palace" }, // [경복궁]
  { a: [-6533.1, -3942.6], b: [-6530.4, -3999.5], width: 12.4, kind: "palace" }, // [경복궁]
  { a: [-6529.1, -4025.5], b: [-6525.7, -4095.9], width: 12.4, kind: "palace" }, // [경복궁]
  { a: [-6050, 5885], b: [-6300, 5803], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(국립중앙박물관 남측)
  { a: [-6300, 5803], b: [-6520, 5728], width: 28, lanes: 6, sidewalk: 4 }, // 서빙고로(국립중앙박물관 남측)
  { a: [-6520, 5728], b: [-6789, 5625], width: 34.6, lanes: 8, sidewalk: 4, railing: true }, // 서빙고로(이촌역 동쪽)
  { a: [-6789, 5625], b: [-6838.1, 5603.3], width: 34.6, lanes: 8, sidewalk: 4, railing: true }, // 서빙고로(이촌역 동쪽)
  { a: [-6838.1, 5603.3], b: [-6946.7, 5561.2], width: 34.6, lanes: 8, sidewalk: 4, railing: true }, // 서빙고로(이촌역 동쪽)
  { a: [-6946.7, 5561.2], b: [-6964.6, 5554.3], width: 34.6, lanes: 8, sidewalk: 4, noPier: true, noWall: "LR" }, // 서빙고로: 이촌역 지하 통로 위
  { a: [-6964.6, 5554.3], b: [-7089.9, 5505.7], width: 34.6, lanes: 8, sidewalk: 4, railing: true }, // 서빙고로(이촌역 앞)
  { a: [-7089.9, 5505.7], b: [-7183, 5475], width: 34.6, lanes: 8, sidewalk: 4 }, // 서빙고로(이촌역~한강대로)
  { a: [-7183, 5475], b: [-7262, 5463], width: 34.6, lanes: 8, sidewalk: 4 }, // 서빙고로(이촌역~한강대로)
  { a: [-7262, 5463], b: [-7400, 5426], width: 34.6, lanes: 8, sidewalk: 4 }, // 서빙고로(이촌역~한강대로)
  { a: [-7400, 5426], b: [-7490, 5392], width: 34.6, lanes: 8, sidewalk: 4 }, // 서빙고로(이촌역~한강대로)
  { a: [-7490, 5392], b: [-7600, 5322], width: 34.6, lanes: 8, sidewalk: 4 }, // 서빙고로(이촌역~한강대로)
  { a: [-7600, 5322], b: [-7700, 5243], width: 34.6, lanes: 8, sidewalk: 4 }, // 서빙고로(이촌역~한강대로)
  { a: [-7700, 5243], b: [-7850, 5115], width: 30, lanes: 8, sidewalk: 4 }, // 서빙고로(한강대로 접속)
  { a: [-7850, 5115], b: [-7975, 5012], width: 30, lanes: 8, sidewalk: 4 }, // 서빙고로(한강대로 접속)
  { a: [-7975, 5012], b: [-8117, 4893], width: 30, lanes: 8, sidewalk: 4 }, // 서빙고로(한강대로 접속)
  { a: [-7183, 5475], b: [-7226, 5540], width: 16, lanes: 2, sidewalk: 2.5 }, // 이촌로51길(이촌건널목 — 차단기는 게임이 저절로 세운다)
  { a: [-7226, 5540], b: [-7304, 5531], width: 13, lanes: 2, sidewalk: 2.5 }, // 한가람아파트 서쪽 길
  { a: [-7304, 5531], b: [-7306, 5634], width: 13, lanes: 2, sidewalk: 2.5 }, // 한가람아파트 서쪽 길
  { a: [-7306, 5634], b: [-7345, 5650], width: 13, lanes: 2, sidewalk: 2.5 }, // 한가람아파트 서쪽 길
  { a: [-7345, 5650], b: [-7392, 5797], width: 13, lanes: 2, sidewalk: 2.5 }, // 한가람아파트 서쪽 길
  { a: [-7306, 5634], b: [-7180, 5654], width: 14, lanes: 2, sidewalk: 3 }, // 한가람아파트 앞길
  { a: [-7180, 5654], b: [-7110, 5678], width: 14, lanes: 2, sidewalk: 3 }, // 한가람아파트 앞길
  { a: [-7110, 5678], b: [-7040, 5706], width: 14, lanes: 2, sidewalk: 3 }, // 한가람아파트 앞길
  { a: [-7040, 5706], b: [-6868, 5785], width: 14, lanes: 2, sidewalk: 3 }, // 한가람아파트 앞길
  { a: [-6868, 5785], b: [-6790, 5815], width: 14, lanes: 2, sidewalk: 3 }, // 한가람아파트 앞길
  { a: [-6868, 5785], b: [-6895, 5965], width: 14, lanes: 2, sidewalk: 3 }, // 이촌로71길
  { a: [-7226, 5540], b: [-7185, 5546], width: 9.5, lanes: 1, oneway: -1 }, // 이촌로65가길(서쪽 일방통행)
  { a: [-7185, 5546], b: [-7140, 5558], width: 9.5, lanes: 1, oneway: -1 }, // 이촌로65가길(서쪽 일방통행)
  { a: [-7140, 5558], b: [-7122.8, 5563], width: 9.5, lanes: 1, oneway: -1 }, // 이촌로65가길(서쪽 일방통행)
  { a: [-7122.8, 5563], b: [-6996, 5612.2], width: 9.5, lanes: 1, oneway: -1 }, // 이촌로65가길(서쪽 일방통행)
  { a: [-6996, 5612.2], b: [-6988.2, 5615.2], width: 9.5, lanes: 1, oneway: -1 }, // 이촌로65가길(서쪽 일방통행)
  { a: [-6988.2, 5615.2], b: [-6970.3, 5622.1], width: 9.5, lanes: 1, oneway: -1, noPier: true, noWall: "LR" }, // 이촌로65가길: 이촌역 지하 통로 위
  { a: [-6970.3, 5622.1], b: [-6815.1, 5682.3], width: 9.5, lanes: 1, oneway: -1 }, // 이촌로65가길(서쪽 일방통행)
  { a: [-6815.1, 5682.3], b: [-6765, 5702], width: 9.5, lanes: 1, oneway: -1 }, // 이촌로65가길(서쪽 일방통행)
  { a: [-6765, 5702], b: [-6790, 5815], width: 9.5, lanes: 1, oneway: -1 }, // 이촌로65가길(서쪽 일방통행)
  { a: [-6996, 5612.2], b: [-7040, 5706], width: 10, lanes: 2, sidewalk: 1.5 }, // 이촌역 4번 출구 앞길
  { a: [-6050, 5885], b: [-5950, 5932], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(국립한글박물관 앞)
  { a: [-5950, 5932], b: [-5850, 5973], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(국립한글박물관 앞)
  { a: [-5850, 5973], b: [-5695, 6016], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(국립한글박물관 앞)
  { a: [-5695, 6016], b: [-5560, 6030], width: 42, lanes: 8, sidewalk: 4 }, // 서빙고로(용산가족공원 앞)
  { a: [-5560, 6030], b: [-5400, 6032], width: 42, lanes: 8, sidewalk: 4 }, // 서빙고로(용산가족공원 앞)
  { a: [-5400, 6032], b: [-5300, 6014], width: 54, lanes: 10, sidewalk: 4 }, // 서빙고로(서빙고역 서쪽)
  { a: [-5300, 6014], b: [-5200, 5996], width: 54, lanes: 10, sidewalk: 4 }, // 서빙고로(서빙고역 서쪽)
  { a: [-5200, 5996], b: [-5100, 5979], width: 54, lanes: 10, sidewalk: 4 }, // 서빙고로(서빙고역 서쪽)
  { a: [-5100, 5979], b: [-4900, 5966], width: 52, lanes: 10, sidewalk: 4, railing: true }, // 서빙고로(서빙고역 앞)
  { a: [-4900, 5966], b: [-4760, 5961], width: 52, lanes: 10, sidewalk: 4, railing: true }, // 서빙고로(서빙고역 앞)
  { a: [-4760, 5961], b: [-4622, 5957], width: 52, lanes: 10, sidewalk: 4, railing: true }, // 서빙고로(서빙고역 앞)
  { a: [-4622, 5957], b: [-4590, 5938], width: 22, lanes: 5, oneway: -1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 서쪽 방향(서빙고지하차도 북쪽 옆)
  { a: [-4590, 5938], b: [-4483, 5950], width: 22, lanes: 5, oneway: -1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 서쪽 방향(서빙고지하차도 북쪽 옆)
  { a: [-4483, 5950], b: [-4368, 5966], width: 22, lanes: 5, oneway: -1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 서쪽 방향(서빙고지하차도 북쪽 옆)
  { a: [-4368, 5966], b: [-4310, 5988], width: 22, lanes: 5, oneway: -1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 서쪽 방향(서빙고지하차도 북쪽 옆)
  { a: [-4622, 5957], b: [-4593, 5979], width: 17.5, lanes: 4, oneway: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 동쪽 방향(서빙고지하차도 남쪽 옆)
  { a: [-4593, 5979], b: [-4541, 5991], width: 17.5, lanes: 4, oneway: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 동쪽 방향(서빙고지하차도 남쪽 옆)
  { a: [-4541, 5991], b: [-4483, 6001], width: 17.5, lanes: 4, oneway: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 동쪽 방향(서빙고지하차도 남쪽 옆)
  { a: [-4483, 6001], b: [-4411, 6007], width: 17.5, lanes: 4, oneway: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 동쪽 방향(서빙고지하차도 남쪽 옆)
  { a: [-4411, 6007], b: [-4350, 6001], width: 17.5, lanes: 4, oneway: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 동쪽 방향(서빙고지하차도 남쪽 옆)
  { a: [-4350, 6001], b: [-4310, 5988], width: 17.5, lanes: 4, oneway: 1, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로 동쪽 방향(서빙고지하차도 남쪽 옆)
  { a: [-4310, 5988], b: [-4208, 5986], width: 40, lanes: 8, sidewalk: 4 }, // 서빙고로(서빙고북부건널목 앞)
  { a: [-4208, 5986], b: [-4100, 5968], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(반포대교 북단 밑)
  { a: [-4100, 5968], b: [-4000, 5931], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(반포대교 북단 밑)
  { a: [-4000, 5931], b: [-3900, 5886], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(반포대교 북단 밑)
  { a: [-4622, 5957], b: [-4612, 5900], width: 18, lanes: 4, sidewalk: 3.5 }, // 서빙고로51길
  { a: [-4612, 5900], b: [-4606, 5800], width: 18, lanes: 4, sidewalk: 3.5 }, // 서빙고로51길
  { a: [-4606, 5800], b: [-4609, 5700], width: 18, lanes: 4, sidewalk: 3.5 }, // 서빙고로51길
  { a: [-4609, 5700], b: [-4605, 5590], width: 18, lanes: 4, sidewalk: 3.5 }, // 서빙고로51길
  { a: [-4800, 5935], b: [-4770, 5900], width: 12, lanes: 2, sidewalk: 2 }, // 장교숙소5단지 옆길
  { a: [-4770, 5900], b: [-4722, 5845], width: 12, lanes: 2, sidewalk: 2 }, // 장교숙소5단지 옆길
  { a: [-4722, 5845], b: [-4660, 5770], width: 12, lanes: 2, sidewalk: 2 }, // 장교숙소5단지 옆길
  { a: [-4660, 5770], b: [-4609, 5700], width: 12, lanes: 2, sidewalk: 2 }, // 장교숙소5단지 옆길
  { a: [-4800, 5935], b: [-4806, 5962.8], width: 12, lanes: 2 }, // 장교숙소5단지 옆길
  { a: [-4208, 5986], b: [-4212, 6058], width: 11, lanes: 2, sidewalk: 1.8 }, // 서빙고북부건널목 길(차단기는 게임이 저절로 세운다)
  { a: [-4212, 6058], b: [-4226, 6079], width: 9, lanes: 2 }, // 서빙고로62길
  { a: [-4226, 6079], b: [-4300, 6080], width: 9, lanes: 2 }, // 서빙고로62길
  { a: [-4300, 6080], b: [-4395, 6084], width: 9, lanes: 2 }, // 서빙고로62길
  { a: [-4395, 6084], b: [-4522, 6103], width: 9, lanes: 2 }, // 서빙고로62길
  { a: [-4522, 6103], b: [-4600, 6119], width: 9, lanes: 2 }, // 서빙고로62길
  { a: [-4600, 6119], b: [-4700, 6134], width: 9, lanes: 2 }, // 서빙고로62길
  { a: [-4747.9, 6185.6], b: [-4752, 6396], width: 12, lanes: 2, sidewalk: 2 }, // 신동아아파트 가운뎃길(2번 출구 앞)
  { a: [-4752, 6396], b: [-5390, 6395], width: 16, lanes: 4, sidewalk: 3 }, // 이촌로(신동아아파트 남쪽)
  { a: [-5390, 6395], b: [-5390, 6160], width: 14, lanes: 2, sidewalk: 3 }, // 신동아아파트 서쪽 길
  { a: [-5695, 6160], b: [-5695, 6016], width: 28, lanes: 6, sidewalk: 4 }, // 동작대로(서빙고로 교차로)
  { a: [-5695, 6016], b: [-5690, 5740], width: 18, lanes: 4, sidewalk: 4 }, // 용산가족공원 옆길
  { a: [-2989, 5162], b: [-3070, 5222], width: 20, lanes: 4, sidewalk: 3, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로(오산고등학교 밑)
  { a: [-3070, 5222], b: [-3102, 5262], width: 20, lanes: 4, sidewalk: 3, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로(오산고등학교 밑)
  { a: [-3102, 5262], b: [-3136, 5335], width: 20, lanes: 4, sidewalk: 3, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로(오산고등학교 밑)
  { a: [-3136, 5335], b: [-3170, 5403], width: 20, lanes: 4, sidewalk: 3, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로(오산고등학교 밑)
  { a: [-3170, 5403], b: [-3208, 5468], width: 20, lanes: 4, sidewalk: 3, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로(오산고등학교 밑)
  { a: [-3208, 5468], b: [-3254, 5521], width: 20, lanes: 4, sidewalk: 3, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로(오산고등학교 밑)
  { a: [-3254, 5521], b: [-3300, 5561], width: 20, lanes: 4, sidewalk: 3, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고로(오산고등학교 밑)
  { a: [-3300, 5561], b: [-3400, 5622], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(보광동)
  { a: [-3400, 5622], b: [-3544, 5702], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(보광동)
  { a: [-3544, 5702], b: [-3647, 5756], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(보광동)
  { a: [-3647, 5756], b: [-3741, 5804], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(보광동)
  { a: [-3741, 5804], b: [-3850, 5860], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(보광동)
  { a: [-3850, 5860], b: [-3900, 5886], width: 32, lanes: 6, sidewalk: 4 }, // 서빙고로(보광동)
  { a: [-2989, 5162], b: [-3046, 5245], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 0, elevB: 3, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3046, 5245], b: [-3094, 5322], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 3, elevB: 7, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3094, 5322], b: [-3146, 5410], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 7, elevB: 11.5, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3146, 5410], b: [-3206, 5519], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 11.5, elevB: 12.8, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3206, 5519], b: [-3257, 5603], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 12.8, elevB: 10, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3257, 5603], b: [-3303, 5668], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 10, elevB: 6.2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3303, 5668], b: [-3348.4, 5715.8], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 6.2, elevB: 2.4, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3348.4, 5715.8], b: [-3371.8, 5734.6], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 2.4, elevB: 0.8, noWall: "L", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3371.8, 5734.6], b: [-3390, 5752], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 0.8, elevB: 0, noWall: "L", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3390, 5752], b: [-3425.3, 5788.4], width: 11, lanes: 2, oneway: 1, railing: true, elevA: 0, elevB: 0, noWall: "L", ramp: true, nodeB: [-3433.4, 5802.6], crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)
  { a: [-3261.3, 5673.7], b: [-3337.3, 5730.7], width: 24, kind: "expressway" }, // 강변북로(서쪽 방향, 서빙고고가차도 만나는 곳)
  { a: [-3337.3, 5730.7], b: [-3433.4, 5802.6], width: 24, kind: "expressway", noWall: "R" }, // 강변북로(서쪽 방향, 서빙고고가차도 만나는 곳)
  { a: [-3433.4, 5802.6], b: [-3458.8, 5821.6], width: 24, kind: "expressway" }, // 강변북로(서쪽 방향, 서빙고고가차도 만나는 곳)
  // ▼ 서울 강북 주요 간선도로망 (tools/build_gangbuk_roads.py — 위성·지도 기준 서울 강북 14개구)
  { a: [-7702.3, -2250.9], b: [-8180, -1960], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-8180, -1960], b: [-8550, -1480], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-8550, -1480], b: [-8730, -1100], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-8730, -1100], b: [-9150, -880], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-9150, -880], b: [-9600, -760], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-9600, -760], b: [-10380, -670], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-10380, -670], b: [-10950, -640], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-10950, -640], b: [-11780, -560], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-11780, -560], b: [-12180, -560], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-12180, -560], b: [-12580, -400], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-12580, -400], b: [-13250, -580], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-13250, -580], b: [-13850, -660], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-13850, -660], b: [-14450, -150], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-14450, -150], b: [-15050, 400], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-15050, 400], b: [-15600, 960], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-15600, 960], b: [-16080, 1210], width: 38, lanes: 8, sidewalk: 6 }, // 충정로·신촌로·양화로(서대문~충정로~아현~이대~신촌~홍대~합정~양화대교 북단)
  { a: [-9600, -760], b: [-9880, -80], width: 42, lanes: 8, sidewalk: 7 }, // 마포대로(아현~애오개~공덕~마포~마포대교 북단)
  { a: [-9880, -80], b: [-10150, 750], width: 42, lanes: 8, sidewalk: 7 }, // 마포대로(아현~애오개~공덕~마포~마포대교 북단)
  { a: [-10150, 750], b: [-10380, 1480], width: 42, lanes: 8, sidewalk: 7 }, // 마포대로(아현~애오개~공덕~마포~마포대교 북단)
  { a: [-10380, 1480], b: [-10720, 2000], width: 42, lanes: 8, sidewalk: 7 }, // 마포대로(아현~애오개~공덕~마포~마포대교 북단)
  { a: [-10720, 2000], b: [-11000, 2320], width: 42, lanes: 8, sidewalk: 7 }, // 마포대로(아현~애오개~공덕~마포~마포대교 북단)
  { a: [-11000, 2320], b: [-11430, 2820], width: 42, lanes: 8, sidewalk: 7 }, // 마포대로(아현~애오개~공덕~마포~마포대교 북단)
  { a: [-7695.0, 2980.0], b: [-8120, 2860], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-8120, 2860], b: [-8580, 2660], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-8580, 2660], b: [-9250, 2320], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-9250, 2320], b: [-9880, 1940], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-9880, 1940], b: [-10380, 1480], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-10380, 1480], b: [-11050, 1220], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-11050, 1220], b: [-11620, 1080], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-11620, 1080], b: [-12180, 740], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-12180, 740], b: [-12560, 320], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-12560, 320], b: [-12580, -400], width: 32, lanes: 6, sidewalk: 5 }, // 백범로(삼각지~효창공원앞~공덕~대흥~서강대~신촌로터리)
  { a: [-7590, 2530], b: [-8120, 2860], width: 26, lanes: 6, sidewalk: 5 }, // 원효로(남영 서측~효창~원효대교 북단)
  { a: [-8120, 2860], b: [-8800, 3220], width: 26, lanes: 6, sidewalk: 5 }, // 원효로(남영 서측~효창~원효대교 북단)
  { a: [-8800, 3220], b: [-9520, 3540], width: 26, lanes: 6, sidewalk: 5 }, // 원효로(남영 서측~효창~원효대교 북단)
  { a: [-9520, 3540], b: [-10100, 3810], width: 26, lanes: 6, sidewalk: 5 }, // 원효로(남영 서측~효창~원효대교 북단)
  { a: [-7450, 1290], b: [-7680, 720], width: 24, lanes: 4, sidewalk: 4 }, // 만리재로(서울역 서측~공덕오거리)
  { a: [-7680, 720], b: [-8350, 940], width: 24, lanes: 4, sidewalk: 4 }, // 만리재로(서울역 서측~공덕오거리)
  { a: [-8350, 940], b: [-9150, 1220], width: 24, lanes: 4, sidewalk: 4 }, // 만리재로(서울역 서측~공덕오거리)
  { a: [-9150, 1220], b: [-9780, 1400], width: 24, lanes: 4, sidewalk: 4 }, // 만리재로(서울역 서측~공덕오거리)
  { a: [-9780, 1400], b: [-10380, 1480], width: 24, lanes: 4, sidewalk: 4 }, // 만리재로(서울역 서측~공덕오거리)
  { a: [-10380, 1480], b: [-11000, 1600], width: 26, lanes: 6, sidewalk: 5 }, // 독막로(공덕~대흥 남측~광흥창~상수~합정)
  { a: [-11000, 1600], b: [-11800, 1380], width: 26, lanes: 6, sidewalk: 5 }, // 독막로(공덕~대흥 남측~광흥창~상수~합정)
  { a: [-11800, 1380], b: [-12500, 1150], width: 26, lanes: 6, sidewalk: 5 }, // 독막로(공덕~대흥 남측~광흥창~상수~합정)
  { a: [-12500, 1150], b: [-12900, 1120], width: 26, lanes: 6, sidewalk: 5 }, // 독막로(공덕~대흥 남측~광흥창~상수~합정)
  { a: [-12900, 1120], b: [-13740, 1120], width: 26, lanes: 6, sidewalk: 5 }, // 독막로(공덕~대흥 남측~광흥창~상수~합정)
  { a: [-13740, 1120], b: [-14320, 1180], width: 26, lanes: 6, sidewalk: 5 }, // 독막로(공덕~대흥 남측~광흥창~상수~합정)
  { a: [-14320, 1180], b: [-15040, 1140], width: 26, lanes: 6, sidewalk: 5 }, // 독막로(공덕~대흥 남측~광흥창~상수~합정)
  { a: [-15040, 1140], b: [-15600, 960], width: 26, lanes: 6, sidewalk: 5 }, // 독막로(공덕~대흥 남측~광흥창~상수~합정)
  { a: [-11000, 2320], b: [-11640, 2180], width: 22, lanes: 4, sidewalk: 4 }, // 토정로(마포~용강~광흥창 남측~상수~합정)
  { a: [-11640, 2180], b: [-12320, 1740], width: 22, lanes: 4, sidewalk: 4 }, // 토정로(마포~용강~광흥창 남측~상수~합정)
  { a: [-12320, 1740], b: [-12860, 1480], width: 22, lanes: 4, sidewalk: 4 }, // 토정로(마포~용강~광흥창 남측~상수~합정)
  { a: [-12860, 1480], b: [-13700, 1340], width: 22, lanes: 4, sidewalk: 4 }, // 토정로(마포~용강~광흥창 남측~상수~합정)
  { a: [-13700, 1340], b: [-14320, 1180], width: 22, lanes: 4, sidewalk: 4 }, // 토정로(마포~용강~광흥창 남측~상수~합정)
  { a: [-12840, 1780], b: [-12900, 1120], width: 32, lanes: 6, sidewalk: 5 }, // 서강로(서강대교 북단~광흥창~신촌로터리)
  { a: [-12900, 1120], b: [-12740, 380], width: 32, lanes: 6, sidewalk: 5 }, // 서강로(서강대교 북단~광흥창~신촌로터리)
  { a: [-12740, 380], b: [-12580, -400], width: 32, lanes: 6, sidewalk: 5 }, // 서강로(서강대교 북단~광흥창~신촌로터리)
  { a: [-8730, -1100], b: [-9250, -1480], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-9250, -1480], b: [-9700, -1820], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-9700, -1820], b: [-10700, -2420], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-10700, -2420], b: [-11600, -1880], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-11600, -1880], b: [-12180, -1620], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-12180, -1620], b: [-13120, -2180], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-13120, -2180], b: [-13980, -2250], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-13980, -2250], b: [-14863.1, -2434.7], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-14863.1, -2434.7], b: [-15080, -2480], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-15080, -2480], b: [-16120, -2100], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-16120, -2100], b: [-17056.5, -1545.7], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-17056.5, -1545.7], b: [-17100, -1520], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-17100, -1520], b: [-17820, -800], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-17820, -800], b: [-17880, -240], width: 38, lanes: 8, sidewalk: 6 }, // 성산로(충정로~금화터널~세브란스~연희IC~연남~마포구청~성산대교 북단)
  { a: [-15600, 960], b: [-15750, 340], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-15750, 340], b: [-16080, -320], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-16080, -320], b: [-16640, -1150], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-16640, -1150], b: [-17056.5, -1545.7], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-17056.5, -1545.7], b: [-17240, -1720], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-17240, -1720], b: [-17780, -2220], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-17780, -2220], b: [-18400, -2680], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-18400, -2680], b: [-19200, -3250], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-19200, -3250], b: [-20180, -3920], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-20180, -3920], b: [-21150, -4520], width: 36, lanes: 8, sidewalk: 6 }, // 월드컵로(합정~망원~마포구청~월드컵경기장~상암월드컵공원)
  { a: [-13850, -660], b: [-14380, -1520], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-14380, -1520], b: [-15050, -2450], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-15050, -2450], b: [-15477.7, -2824.2], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-15477.7, -2824.2], b: [-15850, -3150], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-15850, -3150], b: [-16950, -3880], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-16950, -3880], b: [-16998.4, -3918.7], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-16998.4, -3918.7], b: [-17018.8, -3935.0], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-17018.8, -3935.0], b: [-17950, -4680], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-17950, -4680], b: [-18495.3, -4907.2], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-18495.3, -4907.2], b: [-19150, -5180], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-19150, -5180], b: [-20054.4, -5534.2], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-20054.4, -5534.2], b: [-20350, -5650], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-20350, -5650], b: [-21250, -5880], width: 34, lanes: 6, sidewalk: 6 }, // 월드컵북로(홍대입구~연남~가좌~DMC 남측~상암DMC 서단)
  { a: [-13980, -2250], b: [-14840, -2420], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-14840, -2420], b: [-14863.1, -2434.7], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-14863.1, -2434.7], b: [-15440, -2800], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-15440, -2800], b: [-15477.7, -2824.2], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-15477.7, -2824.2], b: [-16280, -3340], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-16280, -3340], b: [-17100, -3840], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-17100, -3840], b: [-17940, -4500], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-17940, -4500], b: [-18495.3, -4907.2], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-18495.3, -4907.2], b: [-18840, -5160], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-18840, -5160], b: [-19780, -5780], width: 38, lanes: 8, sidewalk: 6 }, // 수색로(성산로 연남~가좌역~DMC역~수색역~수색교 서울 경계)
  { a: [-12580, -400], b: [-12880, -1250], width: 30, lanes: 6, sidewalk: 5 }, // 연희로(신촌~연대~연희IC~서대문구청~홍제)
  { a: [-12880, -1250], b: [-13120, -2180], width: 30, lanes: 6, sidewalk: 5 }, // 연희로(신촌~연대~연희IC~서대문구청~홍제)
  { a: [-13120, -2180], b: [-13160, -3150], width: 30, lanes: 6, sidewalk: 5 }, // 연희로(신촌~연대~연희IC~서대문구청~홍제)
  { a: [-13160, -3150], b: [-12920, -4080], width: 30, lanes: 6, sidewalk: 5 }, // 연희로(신촌~연대~연희IC~서대문구청~홍제)
  { a: [-12920, -4080], b: [-12620, -4780], width: 30, lanes: 6, sidewalk: 5 }, // 연희로(신촌~연대~연희IC~서대문구청~홍제)
  { a: [-12620, -4780], b: [-12120, -5680], width: 30, lanes: 6, sidewalk: 5 }, // 연희로(신촌~연대~연희IC~서대문구청~홍제)
  { a: [-17100, -3840], b: [-16998.4, -3918.7], width: 28, lanes: 6, sidewalk: 5 }, // 가좌로·모래내로(DMC~북가좌~명지대~서대문구청)
  { a: [-16998.4, -3918.7], b: [-16480, -4320], width: 28, lanes: 6, sidewalk: 5 }, // 가좌로·모래내로(DMC~북가좌~명지대~서대문구청)
  { a: [-16480, -4320], b: [-15500, -4400], width: 28, lanes: 6, sidewalk: 5 }, // 가좌로·모래내로(DMC~북가좌~명지대~서대문구청)
  { a: [-15500, -4400], b: [-14320, -4540], width: 28, lanes: 6, sidewalk: 5 }, // 가좌로·모래내로(DMC~북가좌~명지대~서대문구청)
  { a: [-14320, -4540], b: [-13400, -4820], width: 28, lanes: 6, sidewalk: 5 }, // 가좌로·모래내로(DMC~북가좌~명지대~서대문구청)
  { a: [-13400, -4820], b: [-12620, -4780], width: 28, lanes: 6, sidewalk: 5 }, // 가좌로·모래내로(DMC~북가좌~명지대~서대문구청)
  { a: [-17780, -2220], b: [-17540, -2960], width: 32, lanes: 6, sidewalk: 5 }, // 증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)
  { a: [-17540, -2960], b: [-17100, -3840], width: 32, lanes: 6, sidewalk: 5 }, // 증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)
  { a: [-17100, -3840], b: [-17018.8, -3935.0], width: 32, lanes: 6, sidewalk: 5 }, // 증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)
  { a: [-17018.8, -3935.0], b: [-16450, -4600], width: 32, lanes: 6, sidewalk: 5 }, // 증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)
  { a: [-16450, -4600], b: [-15950, -5250], width: 32, lanes: 6, sidewalk: 5 }, // 증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)
  { a: [-15950, -5250], b: [-15450, -6150], width: 32, lanes: 6, sidewalk: 5 }, // 증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)
  { a: [-15450, -6150], b: [-15100, -7650], width: 32, lanes: 6, sidewalk: 5 }, // 증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)
  { a: [-15100, -7650], b: [-15100, -8650], width: 32, lanes: 6, sidewalk: 5 }, // 증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)
  { a: [-15100, -8650], b: [-15150, -9650], width: 32, lanes: 6, sidewalk: 5 }, // 증산로(월드컵경기장~DMC~증산역~새절역~응암역~역촌~구산역)
  { a: [-22080, -3650], b: [-21600, -4120], width: 34, lanes: 6, sidewalk: 5 }, // 가양대로(가양대교 북단~상암DMC~수색교 서울 경계)
  { a: [-21600, -4120], b: [-21150, -4520], width: 34, lanes: 6, sidewalk: 5 }, // 가양대로(가양대교 북단~상암DMC~수색교 서울 경계)
  { a: [-21150, -4520], b: [-20450, -5180], width: 34, lanes: 6, sidewalk: 5 }, // 가양대로(가양대교 북단~상암DMC~수색교 서울 경계)
  { a: [-20450, -5180], b: [-20054.4, -5534.2], width: 34, lanes: 6, sidewalk: 5 }, // 가양대로(가양대교 북단~상암DMC~수색교 서울 경계)
  { a: [-20054.4, -5534.2], b: [-19780, -5780], width: 34, lanes: 6, sidewalk: 5 }, // 가양대로(가양대교 북단~상암DMC~수색교 서울 경계)
  { a: [-8180, -1960], b: [-8600, -2560], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-8600, -2560], b: [-9050, -3150], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-9050, -3150], b: [-9680, -3720], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-9680, -3720], b: [-10320, -4480], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-10320, -4480], b: [-10940, -5280], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-10940, -5280], b: [-11380, -5950], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-11380, -5950], b: [-11960, -6750], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-11960, -6750], b: [-12480, -7820], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-12480, -7820], b: [-13040, -8850], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-13040, -8850], b: [-13450, -9580], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-13450, -9580], b: [-14040, -10420], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-14040, -10420], b: [-14480, -11220], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-14480, -11220], b: [-14520, -12200], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-14520, -12200], b: [-14550, -13300], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-14550, -13300], b: [-14680, -14350], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-14680, -14350], b: [-15240, -15280], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-15240, -15280], b: [-15750, -15950], width: 38, lanes: 8, sidewalk: 6 }, // 통일로(서대문~독립문~무악재~홍제~녹번~불광~연신내~구파발~진관 서울 경계)
  { a: [-7703.3, -3588.6], b: [-8380, -3400], width: 36, lanes: 8, sidewalk: 6 }, // 사직로 서측 연장(사직~독립문역)
  { a: [-8380, -3400], b: [-9050, -3150], width: 36, lanes: 8, sidewalk: 6 }, // 사직로 서측 연장(사직~독립문역)
  { a: [-15100, -7650], b: [-14640, -8300], width: 30, lanes: 6, sidewalk: 5 }, // 연서로(응암~역촌~구산~연신내~진관 은평뉴타운)
  { a: [-14640, -8300], b: [-14200, -9150], width: 30, lanes: 6, sidewalk: 5 }, // 연서로(응암~역촌~구산~연신내~진관 은평뉴타운)
  { a: [-14200, -9150], b: [-14820, -9700], width: 30, lanes: 6, sidewalk: 5 }, // 연서로(응암~역촌~구산~연신내~진관 은평뉴타운)
  { a: [-14820, -9700], b: [-14920, -10450], width: 30, lanes: 6, sidewalk: 5 }, // 연서로(응암~역촌~구산~연신내~진관 은평뉴타운)
  { a: [-14920, -10450], b: [-14480, -11220], width: 30, lanes: 6, sidewalk: 5 }, // 연서로(응암~역촌~구산~연신내~진관 은평뉴타운)
  { a: [-14480, -11220], b: [-13650, -11950], width: 30, lanes: 6, sidewalk: 5 }, // 연서로(응암~역촌~구산~연신내~진관 은평뉴타운)
  { a: [-13650, -11950], b: [-13000, -12850], width: 30, lanes: 6, sidewalk: 5 }, // 연서로(응암~역촌~구산~연신내~진관 은평뉴타운)
  { a: [-13000, -12850], b: [-12750, -13850], width: 30, lanes: 6, sidewalk: 5 }, // 연서로(응암~역촌~구산~연신내~진관 은평뉴타운)
  { a: [-15450, -6150], b: [-14650, -7100], width: 28, lanes: 6, sidewalk: 5 }, // 은평로(새절~응암~은평구청~녹번역)
  { a: [-14650, -7100], b: [-13900, -7750], width: 28, lanes: 6, sidewalk: 5 }, // 은평로(새절~응암~은평구청~녹번역)
  { a: [-13900, -7750], b: [-13150, -8100], width: 28, lanes: 6, sidewalk: 5 }, // 은평로(새절~응암~은평구청~녹번역)
  { a: [-13150, -8100], b: [-12480, -7820], width: 28, lanes: 6, sidewalk: 5 }, // 은평로(새절~응암~은평구청~녹번역)
  { a: [-16200, -9200], b: [-15150, -9650], width: 30, lanes: 6, sidewalk: 5 }, // 진흥로(구산동~구산역~역촌역~불광역~구기터널 서측)
  { a: [-15150, -9650], b: [-14200, -9150], width: 30, lanes: 6, sidewalk: 5 }, // 진흥로(구산동~구산역~역촌역~불광역~구기터널 서측)
  { a: [-14200, -9150], b: [-13450, -9580], width: 30, lanes: 6, sidewalk: 5 }, // 진흥로(구산동~구산역~역촌역~불광역~구기터널 서측)
  { a: [-13450, -9580], b: [-12500, -9820], width: 30, lanes: 6, sidewalk: 5 }, // 진흥로(구산동~구산역~역촌역~불광역~구기터널 서측)
  { a: [-12500, -9820], b: [-11400, -9900], width: 30, lanes: 6, sidewalk: 5 }, // 진흥로(구산동~구산역~역촌역~불광역~구기터널 서측)
  { a: [-11400, -9900], b: [-10450, -9850], width: 30, lanes: 6, sidewalk: 5 }, // 진흥로(구산동~구산역~역촌역~불광역~구기터널 서측)
  { a: [-8950, -9350], b: [-8250, -8950], width: 26, lanes: 6, sidewalk: 5 }, // 진흥로 동측·비봉길(구기터널 동측~평창문화로)
  { a: [-8250, -8950], b: [-7699.9, -8954.3], width: 26, lanes: 6, sidewalk: 5 }, // 진흥로 동측·비봉길(구기터널 동측~평창문화로)
  { a: [-14200, -9150], b: [-15150, -9650], width: 28, lanes: 6, sidewalk: 5 }, // 서오릉로(역촌~구산~갈현~서오릉 입구 서울 경계)
  { a: [-15150, -9650], b: [-15850, -10450], width: 28, lanes: 6, sidewalk: 5 }, // 서오릉로(역촌~구산~갈현~서오릉 입구 서울 경계)
  { a: [-15850, -10450], b: [-16450, -11250], width: 28, lanes: 6, sidewalk: 5 }, // 서오릉로(역촌~구산~갈현~서오릉 입구 서울 경계)
  { a: [-16450, -11250], b: [-16750, -11750], width: 28, lanes: 6, sidewalk: 5 }, // 서오릉로(역촌~구산~갈현~서오릉 입구 서울 경계)
  { a: [-14680, -14350], b: [-13850, -14250], width: 28, lanes: 6, sidewalk: 5 }, // 진관로·은평뉴타운 간선(구파발~은평뉴타운~진관동)
  { a: [-13850, -14250], b: [-12750, -13850], width: 28, lanes: 6, sidewalk: 5 }, // 진관로·은평뉴타운 간선(구파발~은평뉴타운~진관동)
  { a: [-12750, -13850], b: [-12700, -14900], width: 28, lanes: 6, sidewalk: 5 }, // 진관로·은평뉴타운 간선(구파발~은평뉴타운~진관동)
  { a: [-12700, -14900], b: [-13650, -15500], width: 28, lanes: 6, sidewalk: 5 }, // 진관로·은평뉴타운 간선(구파발~은평뉴타운~진관동)
  { a: [-13650, -15500], b: [-15240, -15280], width: 28, lanes: 6, sidewalk: 5 }, // 진관로·은평뉴타운 간선(구파발~은평뉴타운~진관동)
  { a: [-6985.6, -4962], b: [-7280, -5450], width: 26, lanes: 6, sidewalk: 5 }, // 자하문로·세검정로(효자동~청운~부암~세검정~평창)
  { a: [-7280, -5450], b: [-7650, -6250], width: 26, lanes: 6, sidewalk: 5 }, // 자하문로·세검정로(효자동~청운~부암~세검정~평창)
  { a: [-7650, -6250], b: [-8020, -7120], width: 26, lanes: 6, sidewalk: 5 }, // 자하문로·세검정로(효자동~청운~부암~세검정~평창)
  { a: [-8020, -7120], b: [-8180, -7980], width: 26, lanes: 6, sidewalk: 5 }, // 자하문로·세검정로(효자동~청운~부암~세검정~평창)
  { a: [-8180, -7980], b: [-7699.9, -8954.3], width: 26, lanes: 6, sidewalk: 5 }, // 자하문로·세검정로(효자동~청운~부암~세검정~평창)
  { a: [-8180, -7980], b: [-8950, -7600], width: 28, lanes: 6, sidewalk: 5 }, // 세검정로 서측(세검정~홍은사거리~홍제역)
  { a: [-8950, -7600], b: [-9800, -7200], width: 28, lanes: 6, sidewalk: 5 }, // 세검정로 서측(세검정~홍은사거리~홍제역)
  { a: [-9800, -7200], b: [-10600, -6750], width: 28, lanes: 6, sidewalk: 5 }, // 세검정로 서측(세검정~홍은사거리~홍제역)
  { a: [-10600, -6750], b: [-11380, -5950], width: 28, lanes: 6, sidewalk: 5 }, // 세검정로 서측(세검정~홍은사거리~홍제역)
  { a: [-4719.3, -3948.4], b: [-4020, -3920], width: 36, lanes: 8, sidewalk: 6 }, // 율곡로 동측(창덕궁~원남동~이화사거리~흥인지문 북측)
  { a: [-4020, -3920], b: [-3450, -3880], width: 36, lanes: 8, sidewalk: 6 }, // 율곡로 동측(창덕궁~원남동~이화사거리~흥인지문 북측)
  { a: [-3450, -3880], b: [-2950, -3850], width: 36, lanes: 8, sidewalk: 6 }, // 율곡로 동측(창덕궁~원남동~이화사거리~흥인지문 북측)
  { a: [-2950, -3850], b: [-2584.8, -3569.2], width: 36, lanes: 8, sidewalk: 6 }, // 율곡로 동측(창덕궁~원남동~이화사거리~흥인지문 북측)
  { a: [-3900, -2150], b: [-3950, -3050], width: 32, lanes: 6, sidewalk: 5 }, // 창경궁로(을지로4가~종로4가~원남동~창경궁~혜화로터리)
  { a: [-3950, -3050], b: [-4020, -3920], width: 32, lanes: 6, sidewalk: 5 }, // 창경궁로(을지로4가~종로4가~원남동~창경궁~혜화로터리)
  { a: [-4020, -3920], b: [-4000, -4550], width: 32, lanes: 6, sidewalk: 5 }, // 창경궁로(을지로4가~종로4가~원남동~창경궁~혜화로터리)
  { a: [-4000, -4550], b: [-3300, -4960], width: 32, lanes: 6, sidewalk: 5 }, // 창경궁로(을지로4가~종로4가~원남동~창경궁~혜화로터리)
  { a: [-3051.1, -4356.1], b: [-3300, -4960], width: 32, lanes: 6, sidewalk: 6 }, // 대학로 북측 연장(혜화역~혜화로터리)
  { a: [-3300, -4960], b: [-2600, -5650], width: 36, lanes: 8, sidewalk: 6 }, // 동소문로(혜화로터리~한성대입구~성신여대입구~길음역~미아사거리)
  { a: [-2600, -5650], b: [-1900, -6180], width: 36, lanes: 8, sidewalk: 6 }, // 동소문로(혜화로터리~한성대입구~성신여대입구~길음역~미아사거리)
  { a: [-1900, -6180], b: [-1150, -6720], width: 36, lanes: 8, sidewalk: 6 }, // 동소문로(혜화로터리~한성대입구~성신여대입구~길음역~미아사거리)
  { a: [-1150, -6720], b: [-450, -7600], width: 36, lanes: 8, sidewalk: 6 }, // 동소문로(혜화로터리~한성대입구~성신여대입구~길음역~미아사거리)
  { a: [-450, -7600], b: [-20, -8380], width: 36, lanes: 8, sidewalk: 6 }, // 동소문로(혜화로터리~한성대입구~성신여대입구~길음역~미아사거리)
  { a: [-20, -8380], b: [620, -9350], width: 36, lanes: 8, sidewalk: 6 }, // 동소문로(혜화로터리~한성대입구~성신여대입구~길음역~미아사거리)
  { a: [620, -9350], b: [1020, -10180], width: 36, lanes: 8, sidewalk: 6 }, // 동소문로(혜화로터리~한성대입구~성신여대입구~길음역~미아사거리)
  { a: [-2600, -5650], b: [-3250, -6250], width: 24, lanes: 4, sidewalk: 4 }, // 성북로(한성대입구~성북동)
  { a: [-3250, -6250], b: [-4000, -6850], width: 24, lanes: 4, sidewalk: 4 }, // 성북로(한성대입구~성북동)
  { a: [-4000, -6850], b: [-4850, -7350], width: 24, lanes: 4, sidewalk: 4 }, // 성북로(한성대입구~성북동)
  { a: [-3921.2, -9633.5], b: [-3100, -9150], width: 28, lanes: 6, sidewalk: 5 }, // 정릉로·아리랑로(국민대~정릉~아리랑고개~성신여대입구)
  { a: [-3100, -9150], b: [-2250, -8700], width: 28, lanes: 6, sidewalk: 5 }, // 정릉로·아리랑로(국민대~정릉~아리랑고개~성신여대입구)
  { a: [-2250, -8700], b: [-1550, -8250], width: 28, lanes: 6, sidewalk: 5 }, // 정릉로·아리랑로(국민대~정릉~아리랑고개~성신여대입구)
  { a: [-1550, -8250], b: [-1000, -7650], width: 28, lanes: 6, sidewalk: 5 }, // 정릉로·아리랑로(국민대~정릉~아리랑고개~성신여대입구)
  { a: [-1000, -7650], b: [-1150, -6720], width: 28, lanes: 6, sidewalk: 5 }, // 정릉로·아리랑로(국민대~정릉~아리랑고개~성신여대입구)
  { a: [-125.1, -3206.2], b: [-450, -4150], width: 28, lanes: 6, sidewalk: 5 }, // 보문로 북측(신설동~보문역~성신여대입구)
  { a: [-450, -4150], b: [-720, -5120], width: 28, lanes: 6, sidewalk: 5 }, // 보문로 북측(신설동~보문역~성신여대입구)
  { a: [-720, -5120], b: [-950, -5950], width: 28, lanes: 6, sidewalk: 5 }, // 보문로 북측(신설동~보문역~성신여대입구)
  { a: [-950, -5950], b: [-1150, -6720], width: 28, lanes: 6, sidewalk: 5 }, // 보문로 북측(신설동~보문역~성신여대입구)
  { a: [-720, -5120], b: [680, -5600], width: 26, lanes: 6, sidewalk: 5 }, // 안암로·인촌로(보문역~안암역~고려대역~청량리)
  { a: [680, -5600], b: [1350, -6150], width: 26, lanes: 6, sidewalk: 5 }, // 안암로·인촌로(보문역~안암역~고려대역~청량리)
  { a: [1350, -6150], b: [2350, -5600], width: 26, lanes: 6, sidewalk: 5 }, // 안암로·인촌로(보문역~안암역~고려대역~청량리)
  { a: [2350, -5600], b: [3080, -4560], width: 26, lanes: 6, sidewalk: 5 }, // 안암로·인촌로(보문역~안암역~고려대역~청량리)
  { a: [1972.7, -4714.4], b: [1620, -5500], width: 36, lanes: 8, sidewalk: 6 }, // 고산자로·종암로(제기동~고려대역~종암사거리~길음·미아사거리)
  { a: [1620, -5500], b: [1350, -6150], width: 36, lanes: 8, sidewalk: 6 }, // 고산자로·종암로(제기동~고려대역~종암사거리~길음·미아사거리)
  { a: [1350, -6150], b: [1120, -7100], width: 36, lanes: 8, sidewalk: 6 }, // 고산자로·종암로(제기동~고려대역~종암사거리~길음·미아사거리)
  { a: [1120, -7100], b: [760, -8220], width: 36, lanes: 8, sidewalk: 6 }, // 고산자로·종암로(제기동~고려대역~종암사거리~길음·미아사거리)
  { a: [760, -8220], b: [780, -9150], width: 36, lanes: 8, sidewalk: 6 }, // 고산자로·종암로(제기동~고려대역~종암사거리~길음·미아사거리)
  { a: [780, -9150], b: [1020, -10180], width: 36, lanes: 8, sidewalk: 6 }, // 고산자로·종암로(제기동~고려대역~종암사거리~길음·미아사거리)
  { a: [1120, -7100], b: [1850, -7650], width: 34, lanes: 6, sidewalk: 5 }, // 화랑로 서측(종암사거리~월곡역~상월곡역~돌곶이역~석계역)
  { a: [1850, -7650], b: [2480, -8150], width: 34, lanes: 6, sidewalk: 5 }, // 화랑로 서측(종암사거리~월곡역~상월곡역~돌곶이역~석계역)
  { a: [2480, -8150], b: [3280, -8750], width: 34, lanes: 6, sidewalk: 5 }, // 화랑로 서측(종암사거리~월곡역~상월곡역~돌곶이역~석계역)
  { a: [3280, -8750], b: [4320, -9520], width: 34, lanes: 6, sidewalk: 5 }, // 화랑로 서측(종암사거리~월곡역~상월곡역~돌곶이역~석계역)
  { a: [4320, -9520], b: [4780, -9920], width: 34, lanes: 6, sidewalk: 5 }, // 화랑로 서측(종암사거리~월곡역~상월곡역~돌곶이역~석계역)
  { a: [4780, -9920], b: [5680, -10520], width: 34, lanes: 6, sidewalk: 5 }, // 화랑로 서측(종암사거리~월곡역~상월곡역~돌곶이역~석계역)
  { a: [887.9, -3374.9], b: [1550, -3650], width: 38, lanes: 8, sidewalk: 6 }, // 왕산로(용두~제기동~청량리역~시립대입구~회기~중랑교)
  { a: [1550, -3650], b: [2380, -4040], width: 38, lanes: 8, sidewalk: 6 }, // 왕산로(용두~제기동~청량리역~시립대입구~회기~중랑교)
  { a: [2380, -4040], b: [3080, -4560], width: 38, lanes: 8, sidewalk: 6 }, // 왕산로(용두~제기동~청량리역~시립대입구~회기~중랑교)
  { a: [3080, -4560], b: [3780, -5250], width: 38, lanes: 8, sidewalk: 6 }, // 왕산로(용두~제기동~청량리역~시립대입구~회기~중랑교)
  { a: [3780, -5250], b: [4450, -5980], width: 38, lanes: 8, sidewalk: 6 }, // 왕산로(용두~제기동~청량리역~시립대입구~회기~중랑교)
  { a: [4450, -5980], b: [5150, -6720], width: 38, lanes: 8, sidewalk: 6 }, // 왕산로(용두~제기동~청량리역~시립대입구~회기~중랑교)
  { a: [5150, -6720], b: [5266.1, -6825.5], width: 38, lanes: 8, sidewalk: 6 }, // 왕산로(용두~제기동~청량리역~시립대입구~회기~중랑교)
  { a: [5266.1, -6825.5], b: [5700, -7220], width: 38, lanes: 8, sidewalk: 6 }, // 왕산로(용두~제기동~청량리역~시립대입구~회기~중랑교)
  { a: [4450, -5980], b: [4950, -7080], width: 28, lanes: 6, sidewalk: 5 }, // 이문로(회기~외대앞역~신이문역~석계역)
  { a: [4950, -7080], b: [5057.6, -7327.6], width: 28, lanes: 6, sidewalk: 5 }, // 이문로(회기~외대앞역~신이문역~석계역)
  { a: [5057.6, -7327.6], b: [5480, -8300], width: 28, lanes: 6, sidewalk: 5 }, // 이문로(회기~외대앞역~신이문역~석계역)
  { a: [5480, -8300], b: [5600, -9550], width: 28, lanes: 6, sidewalk: 5 }, // 이문로(회기~외대앞역~신이문역~석계역)
  { a: [5600, -9550], b: [5680, -10520], width: 28, lanes: 6, sidewalk: 5 }, // 이문로(회기~외대앞역~신이문역~석계역)
  { a: [1020, -10180], b: [520, -11250], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [520, -11250], b: [220, -12450], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [220, -12450], b: [160, -13550], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [160, -13550], b: [200, -14480], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [200, -14480], b: [650, -15250], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [650, -15250], b: [1280, -16250], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [1280, -16250], b: [1850, -17250], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [1850, -17250], b: [2350, -18450], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [2350, -18450], b: [2650, -19520], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [2650, -19520], b: [2900, -20650], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [2900, -20650], b: [3180, -21550], width: 38, lanes: 8, sidewalk: 6 }, // 도봉로(미아사거리~미아~수유~쌍문~방학~도봉산 서울 경계)
  { a: [-20, -8380], b: [-400, -9550], width: 28, lanes: 6, sidewalk: 5 }, // 삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)
  { a: [-400, -9550], b: [-950, -10850], width: 28, lanes: 6, sidewalk: 5 }, // 삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)
  { a: [-950, -10850], b: [-1220, -11950], width: 28, lanes: 6, sidewalk: 5 }, // 삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)
  { a: [-1220, -11950], b: [-1200, -13050], width: 28, lanes: 6, sidewalk: 5 }, // 삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)
  { a: [-1200, -13050], b: [-1150, -14100], width: 28, lanes: 6, sidewalk: 5 }, // 삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)
  { a: [-1150, -14100], b: [-1220, -15100], width: 28, lanes: 6, sidewalk: 5 }, // 삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)
  { a: [-1220, -15100], b: [-1550, -16200], width: 28, lanes: 6, sidewalk: 5 }, // 삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)
  { a: [-1550, -16200], b: [-1800, -17550], width: 28, lanes: 6, sidewalk: 5 }, // 삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)
  { a: [-1800, -17550], b: [-1780, -18750], width: 28, lanes: 6, sidewalk: 5 }, // 삼양로(길음~삼양사거리~삼양~화계~가오리~4.19~솔밭공원~북한산우이)
  { a: [6120, -4620], b: [5750, -5850], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [5750, -5850], b: [5266.1, -6825.5], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [5266.1, -6825.5], b: [5120, -7120], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [5120, -7120], b: [5057.6, -7327.6], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [5057.6, -7327.6], b: [4720, -8450], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [4720, -8450], b: [4320, -9520], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [4320, -9520], b: [4050, -10850], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [4050, -10850], b: [3300, -11850], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [3300, -11850], b: [2500, -12850], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [2500, -12850], b: [1950, -13850], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [1950, -13850], b: [1580, -14900], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [1580, -14900], b: [1920, -16000], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [1920, -16000], b: [2320, -17050], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [2320, -17050], b: [2720, -18000], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [2720, -18000], b: [2701.1, -18409.6], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [2701.1, -18409.6], b: [2650, -19520], width: 28, lanes: 6, sidewalk: 5 }, // 한천로(장안~휘경~돌곶이~장위~꿈의숲~번동~창동~방학역)
  { a: [200, -14480], b: [1150, -14250], width: 28, lanes: 6, sidewalk: 5 }, // 덕릉로(수유역~번동~월계~중계역~중계본동)
  { a: [1150, -14250], b: [1950, -13850], width: 28, lanes: 6, sidewalk: 5 }, // 덕릉로(수유역~번동~월계~중계역~중계본동)
  { a: [1950, -13850], b: [2750, -13550], width: 28, lanes: 6, sidewalk: 5 }, // 덕릉로(수유역~번동~월계~중계역~중계본동)
  { a: [2750, -13550], b: [3520, -13820], width: 28, lanes: 6, sidewalk: 5 }, // 덕릉로(수유역~번동~월계~중계역~중계본동)
  { a: [3520, -13820], b: [4450, -14650], width: 28, lanes: 6, sidewalk: 5 }, // 덕릉로(수유역~번동~월계~중계역~중계본동)
  { a: [4450, -14650], b: [5450, -15450], width: 28, lanes: 6, sidewalk: 5 }, // 덕릉로(수유역~번동~월계~중계역~중계본동)
  { a: [5450, -15450], b: [6348.9, -15854.5], width: 28, lanes: 6, sidewalk: 5 }, // 덕릉로(수유역~번동~월계~중계역~중계본동)
  { a: [6348.9, -15854.5], b: [6450, -15900], width: 28, lanes: 6, sidewalk: 5 }, // 덕릉로(수유역~번동~월계~중계역~중계본동)
  { a: [6450, -15900], b: [7450, -16350], width: 28, lanes: 6, sidewalk: 5 }, // 덕릉로(수유역~번동~월계~중계역~중계본동)
  { a: [1020, -10180], b: [1850, -10550], width: 26, lanes: 6, sidewalk: 5 }, // 오패산로·월계로(미아사거리~북서울꿈의숲~월계~광운대~공릉)
  { a: [1850, -10550], b: [2650, -11200], width: 26, lanes: 6, sidewalk: 5 }, // 오패산로·월계로(미아사거리~북서울꿈의숲~월계~광운대~공릉)
  { a: [2650, -11200], b: [3300, -11850], width: 26, lanes: 6, sidewalk: 5 }, // 오패산로·월계로(미아사거리~북서울꿈의숲~월계~광운대~공릉)
  { a: [3300, -11850], b: [4250, -12450], width: 26, lanes: 6, sidewalk: 5 }, // 오패산로·월계로(미아사거리~북서울꿈의숲~월계~광운대~공릉)
  { a: [4250, -12450], b: [5050, -12750], width: 26, lanes: 6, sidewalk: 5 }, // 오패산로·월계로(미아사거리~북서울꿈의숲~월계~광운대~공릉)
  { a: [5050, -12750], b: [5850, -12550], width: 26, lanes: 6, sidewalk: 5 }, // 오패산로·월계로(미아사거리~북서울꿈의숲~월계~광운대~공릉)
  { a: [5850, -12550], b: [6620, -12150], width: 26, lanes: 6, sidewalk: 5 }, // 오패산로·월계로(미아사거리~북서울꿈의숲~월계~광운대~공릉)
  { a: [1280, -16250], b: [2150, -16600], width: 30, lanes: 6, sidewalk: 5 }, // 노해로(쌍문역~창동역~창동교~노원역~상계역~불암산)
  { a: [2150, -16600], b: [3080, -17180], width: 30, lanes: 6, sidewalk: 5 }, // 노해로(쌍문역~창동역~창동교~노원역~상계역~불암산)
  { a: [3080, -17180], b: [4020, -17420], width: 30, lanes: 6, sidewalk: 5 }, // 노해로(쌍문역~창동역~창동교~노원역~상계역~불암산)
  { a: [4020, -17420], b: [4920, -17750], width: 30, lanes: 6, sidewalk: 5 }, // 노해로(쌍문역~창동역~창동교~노원역~상계역~불암산)
  { a: [4920, -17750], b: [5950, -18050], width: 30, lanes: 6, sidewalk: 5 }, // 노해로(쌍문역~창동역~창동교~노원역~상계역~불암산)
  { a: [5950, -18050], b: [6950, -18450], width: 30, lanes: 6, sidewalk: 5 }, // 노해로(쌍문역~창동역~창동교~노원역~상계역~불암산)
  { a: [6950, -18450], b: [7522.4, -18626.1], width: 30, lanes: 6, sidewalk: 5 }, // 노해로(쌍문역~창동역~창동교~노원역~상계역~불암산)
  { a: [7522.4, -18626.1], b: [7600, -18650], width: 30, lanes: 6, sidewalk: 5 }, // 노해로(쌍문역~창동역~창동교~노원역~상계역~불암산)
  { a: [4250, -12450], b: [3950, -14200], width: 26, lanes: 6, sidewalk: 5 }, // 마들로(월계~녹천역~창동역~도봉구청~도봉산 서울 경계)
  { a: [3950, -14200], b: [3680, -15750], width: 26, lanes: 6, sidewalk: 5 }, // 마들로(월계~녹천역~창동역~도봉구청~도봉산 서울 경계)
  { a: [3680, -15750], b: [3080, -17180], width: 26, lanes: 6, sidewalk: 5 }, // 마들로(월계~녹천역~창동역~도봉구청~도봉산 서울 경계)
  { a: [3080, -17180], b: [3220, -18350], width: 26, lanes: 6, sidewalk: 5 }, // 마들로(월계~녹천역~창동역~도봉구청~도봉산 서울 경계)
  { a: [3220, -18350], b: [3360, -19650], width: 26, lanes: 6, sidewalk: 5 }, // 마들로(월계~녹천역~창동역~도봉구청~도봉산 서울 경계)
  { a: [3360, -19650], b: [3480, -21450], width: 26, lanes: 6, sidewalk: 5 }, // 마들로(월계~녹천역~창동역~도봉구청~도봉산 서울 경계)
  { a: [150, -18350], b: [1350, -18450], width: 24, lanes: 4, sidewalk: 4 }, // 방학로·해등로(방학~방학역~도봉구청 / 쌍문~녹천)
  { a: [1350, -18450], b: [2350, -18450], width: 24, lanes: 4, sidewalk: 4 }, // 방학로·해등로(방학~방학역~도봉구청 / 쌍문~녹천)
  { a: [2350, -18450], b: [2701.1, -18409.6], width: 24, lanes: 4, sidewalk: 4 }, // 방학로·해등로(방학~방학역~도봉구청 / 쌍문~녹천)
  { a: [2701.1, -18409.6], b: [3220, -18350], width: 24, lanes: 4, sidewalk: 4 }, // 방학로·해등로(방학~방학역~도봉구청 / 쌍문~녹천)
  { a: [-1220, -15100], b: [-520, -14800], width: 26, lanes: 6, sidewalk: 5 }, // 삼양로~수유 연결(가오리~수유역)
  { a: [-520, -14800], b: [200, -14480], width: 26, lanes: 6, sidewalk: 5 }, // 삼양로~수유 연결(가오리~수유역)
  { a: [5220, 2480], b: [5355.1, 2106.2], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [5355.1, 2106.2], b: [5520, 1650], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [5520, 1650], b: [5680, 1280], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [5680, 1280], b: [5960, 520], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [5960, 520], b: [6550, -780], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [6550, -780], b: [7080, -2050], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [7080, -2050], b: [7320, -3400], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [7320, -3400], b: [7420, -4650], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [7420, -4650], b: [7380, -6150], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [7380, -6150], b: [7150, -7300], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [7150, -7300], b: [7450, -8600], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [7450, -8600], b: [7280, -9850], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [7280, -9850], b: [6950, -10850], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [6950, -10850], b: [6620, -12150], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [6620, -12150], b: [6050, -13850], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [6050, -13850], b: [5450, -15450], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [5450, -15450], b: [4920, -17750], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [4920, -17750], b: [4480, -19050], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [4480, -19050], b: [4150, -20650], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [4150, -20650], b: [4180, -21550], width: 40, lanes: 8, sidewalk: 6 }, // 동일로(영동대교 북단~성수~송정~군자교~면목~중랑~중화~먹골~태릉입구~공릉~하계~중계~노원~마들~수락산 서울 경계)
  { a: [6620, -12150], b: [6750, -13650], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [6750, -13650], b: [6637.5, -14437.5], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [6637.5, -14437.5], b: [6550, -15050], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [6550, -15050], b: [6348.9, -15854.5], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [6348.9, -15854.5], b: [6150, -16650], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [6150, -16650], b: [5950, -18050], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [5950, -18050], b: [5550, -19350], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [5550, -19350], b: [4950, -20450], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [4950, -20450], b: [4897.2, -20525.5], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [4897.2, -20525.5], b: [4180, -21550], width: 32, lanes: 6, sidewalk: 5 }, // 노원로(공릉~하계~중계~상계~수락산)
  { a: [6050, -13850], b: [6637.5, -14437.5], width: 32, lanes: 6, sidewalk: 5 }, // 한글비석로(하계역~은행사거리~상계~불암산역/당고개)
  { a: [6637.5, -14437.5], b: [7050, -14850], width: 32, lanes: 6, sidewalk: 5 }, // 한글비석로(하계역~은행사거리~상계~불암산역/당고개)
  { a: [7050, -14850], b: [7450, -16350], width: 32, lanes: 6, sidewalk: 5 }, // 한글비석로(하계역~은행사거리~상계~불암산역/당고개)
  { a: [7450, -16350], b: [7600, -17850], width: 32, lanes: 6, sidewalk: 5 }, // 한글비석로(하계역~은행사거리~상계~불암산역/당고개)
  { a: [7600, -17850], b: [7522.4, -18626.1], width: 32, lanes: 6, sidewalk: 5 }, // 한글비석로(하계역~은행사거리~상계~불암산역/당고개)
  { a: [7522.4, -18626.1], b: [7450, -19350], width: 32, lanes: 6, sidewalk: 5 }, // 한글비석로(하계역~은행사거리~상계~불암산역/당고개)
  { a: [7450, -19350], b: [7380, -20250], width: 32, lanes: 6, sidewalk: 5 }, // 한글비석로(하계역~은행사거리~상계~불암산역/당고개)
  { a: [4150, -20650], b: [4897.2, -20525.5], width: 28, lanes: 6, sidewalk: 5 }, // 수락산로(수락산역~상계~불암산역)
  { a: [4897.2, -20525.5], b: [5350, -20450], width: 28, lanes: 6, sidewalk: 5 }, // 수락산로(수락산역~상계~불암산역)
  { a: [5350, -20450], b: [6500, -20300], width: 28, lanes: 6, sidewalk: 5 }, // 수락산로(수락산역~상계~불암산역)
  { a: [6500, -20300], b: [7380, -20250], width: 28, lanes: 6, sidewalk: 5 }, // 수락산로(수락산역~상계~불암산역)
  { a: [5680, -10520], b: [6950, -10850], width: 36, lanes: 8, sidewalk: 6 }, // 화랑로 동측(석계역~태릉입구역~화랑대역~육사 서울 경계)
  { a: [6950, -10850], b: [7950, -10900], width: 36, lanes: 8, sidewalk: 6 }, // 화랑로 동측(석계역~태릉입구역~화랑대역~육사 서울 경계)
  { a: [7950, -10900], b: [8950, -11050], width: 36, lanes: 8, sidewalk: 6 }, // 화랑로 동측(석계역~태릉입구역~화랑대역~육사 서울 경계)
  { a: [8950, -11050], b: [10150, -11550], width: 36, lanes: 8, sidewalk: 6 }, // 화랑로 동측(석계역~태릉입구역~화랑대역~육사 서울 경계)
  { a: [10150, -11550], b: [11050, -12300], width: 36, lanes: 8, sidewalk: 6 }, // 화랑로 동측(석계역~태릉입구역~화랑대역~육사 서울 경계)
  { a: [6950, -10850], b: [7850, -10550], width: 30, lanes: 6, sidewalk: 5 }, // 봉화산로(태릉입구~먹골~봉화산역~신내역)
  { a: [7850, -10550], b: [8850, -10450], width: 30, lanes: 6, sidewalk: 5 }, // 봉화산로(태릉입구~먹골~봉화산역~신내역)
  { a: [8850, -10450], b: [9850, -10200], width: 30, lanes: 6, sidewalk: 5 }, // 봉화산로(태릉입구~먹골~봉화산역~신내역)
  { a: [9850, -10200], b: [10720, -9750], width: 30, lanes: 6, sidewalk: 5 }, // 봉화산로(태릉입구~먹골~봉화산역~신내역)
  { a: [10750, -10720], b: [10720, -9750], width: 30, lanes: 6, sidewalk: 5 }, // 신내로(신내IC~신내역~망우로)
  { a: [10720, -9750], b: [10700, -8750], width: 30, lanes: 6, sidewalk: 5 }, // 신내로(신내IC~신내역~망우로)
  { a: [10700, -8750], b: [10650, -7650], width: 30, lanes: 6, sidewalk: 5 }, // 신내로(신내IC~신내역~망우로)
  { a: [5700, -7220], b: [6400, -7180], width: 38, lanes: 8, sidewalk: 6 }, // 망우로(중랑교~중랑역~상봉역~망우역~망우리고개 서울 경계)
  { a: [6400, -7180], b: [7150, -7300], width: 38, lanes: 8, sidewalk: 6 }, // 망우로(중랑교~중랑역~상봉역~망우역~망우리고개 서울 경계)
  { a: [7150, -7300], b: [8150, -7450], width: 38, lanes: 8, sidewalk: 6 }, // 망우로(중랑교~중랑역~상봉역~망우역~망우리고개 서울 경계)
  { a: [8150, -7450], b: [9400, -7550], width: 38, lanes: 8, sidewalk: 6 }, // 망우로(중랑교~중랑역~상봉역~망우역~망우리고개 서울 경계)
  { a: [9400, -7550], b: [9907.8, -7590.6], width: 38, lanes: 8, sidewalk: 6 }, // 망우로(중랑교~중랑역~상봉역~망우역~망우리고개 서울 경계)
  { a: [9907.8, -7590.6], b: [10650, -7650], width: 38, lanes: 8, sidewalk: 6 }, // 망우로(중랑교~중랑역~상봉역~망우역~망우리고개 서울 경계)
  { a: [10650, -7650], b: [11520, -7500], width: 38, lanes: 8, sidewalk: 6 }, // 망우로(중랑교~중랑역~상봉역~망우역~망우리고개 서울 경계)
  { a: [5750, -5850], b: [6650, -6150], width: 26, lanes: 6, sidewalk: 5 }, // 겸재로(휘경~겸재교~면목역~용마산로)
  { a: [6650, -6150], b: [7380, -6150], width: 26, lanes: 6, sidewalk: 5 }, // 겸재로(휘경~겸재교~면목역~용마산로)
  { a: [7380, -6150], b: [8900, -6150], width: 26, lanes: 6, sidewalk: 5 }, // 겸재로(휘경~겸재교~면목역~용마산로)
  { a: [8900, -6150], b: [9880, -6150], width: 26, lanes: 6, sidewalk: 5 }, // 겸재로(휘경~겸재교~면목역~용마산로)
  { a: [3080, -4560], b: [4150, -4580], width: 32, lanes: 6, sidewalk: 5 }, // 사가정로(청량리~전농~장안교~면목~사가정역)
  { a: [4150, -4580], b: [5450, -4620], width: 32, lanes: 6, sidewalk: 5 }, // 사가정로(청량리~전농~장안교~면목~사가정역)
  { a: [5450, -4620], b: [6120, -4620], width: 32, lanes: 6, sidewalk: 5 }, // 사가정로(청량리~전농~장안교~면목~사가정역)
  { a: [6120, -4620], b: [6750, -4650], width: 32, lanes: 6, sidewalk: 5 }, // 사가정로(청량리~전농~장안교~면목~사가정역)
  { a: [6750, -4650], b: [7420, -4650], width: 32, lanes: 6, sidewalk: 5 }, // 사가정로(청량리~전농~장안교~면목~사가정역)
  { a: [7420, -4650], b: [8950, -4820], width: 32, lanes: 6, sidewalk: 5 }, // 사가정로(청량리~전농~장안교~면목~사가정역)
  { a: [8950, -4820], b: [9720, -4900], width: 32, lanes: 6, sidewalk: 5 }, // 사가정로(청량리~전농~장안교~면목~사가정역)
  { a: [9720, -4900], b: [9850, -4900], width: 32, lanes: 6, sidewalk: 5 }, // 사가정로(청량리~전농~장안교~면목~사가정역)
  { a: [4180, -2120], b: [4150, -3450], width: 26, lanes: 6, sidewalk: 5 }, // 전농로(답십리역~전농사거리~시립대~회기)
  { a: [4150, -3450], b: [4150, -4580], width: 26, lanes: 6, sidewalk: 5 }, // 전농로(답십리역~전농사거리~시립대~회기)
  { a: [4150, -4580], b: [4450, -5980], width: 26, lanes: 6, sidewalk: 5 }, // 전농로(답십리역~전농사거리~시립대~회기)
  { a: [7600, -420], b: [8050, -1550], width: 28, lanes: 6, sidewalk: 5 }, // 면목로(군자역~중곡~사가정역~면목역~상봉역)
  { a: [8050, -1550], b: [8450, -2850], width: 28, lanes: 6, sidewalk: 5 }, // 면목로(군자역~중곡~사가정역~면목역~상봉역)
  { a: [8450, -2850], b: [8750, -3950], width: 28, lanes: 6, sidewalk: 5 }, // 면목로(군자역~중곡~사가정역~면목역~상봉역)
  { a: [8750, -3950], b: [8950, -4820], width: 28, lanes: 6, sidewalk: 5 }, // 면목로(군자역~중곡~사가정역~면목역~상봉역)
  { a: [8950, -4820], b: [8900, -6150], width: 28, lanes: 6, sidewalk: 5 }, // 면목로(군자역~중곡~사가정역~면목역~상봉역)
  { a: [8900, -6150], b: [8550, -7450], width: 28, lanes: 6, sidewalk: 5 }, // 면목로(군자역~중곡~사가정역~면목역~상봉역)
  { a: [8950, 280], b: [9050, -850], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [9050, -850], b: [8920, -1950], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [8920, -1950], b: [8950, -2950], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [8950, -2950], b: [9350, -3950], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [9350, -3950], b: [9720, -4900], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [9720, -4900], b: [9880, -6150], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [9880, -6150], b: [9900, -7550], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [9900, -7550], b: [9907.8, -7590.6], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [9907.8, -7590.6], b: [10150, -8850], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [10150, -8850], b: [10550, -9800], width: 30, lanes: 6, sidewalk: 5 }, // 용마산로(아차산역~용마산역~사가정 동측~망우~신내)
  { a: [3395.1, -2673.9], b: [4180, -2120], width: 42, lanes: 8, sidewalk: 7 }, // 천호대로(신답역~답십리역~장한평역~군자교~군자역~아차산역~광나루역~천호대교 북단)
  { a: [4180, -2120], b: [5550, -1350], width: 42, lanes: 8, sidewalk: 7 }, // 천호대로(신답역~답십리역~장한평역~군자교~군자역~아차산역~광나루역~천호대교 북단)
  { a: [5550, -1350], b: [6550, -780], width: 42, lanes: 8, sidewalk: 7 }, // 천호대로(신답역~답십리역~장한평역~군자교~군자역~아차산역~광나루역~천호대교 북단)
  { a: [6550, -780], b: [7600, -420], width: 42, lanes: 8, sidewalk: 7 }, // 천호대로(신답역~답십리역~장한평역~군자교~군자역~아차산역~광나루역~천호대교 북단)
  { a: [7600, -420], b: [8950, 280], width: 42, lanes: 8, sidewalk: 7 }, // 천호대로(신답역~답십리역~장한평역~군자교~군자역~아차산역~광나루역~천호대교 북단)
  { a: [8950, 280], b: [9950, 820], width: 42, lanes: 8, sidewalk: 7 }, // 천호대로(신답역~답십리역~장한평역~군자교~군자역~아차산역~광나루역~천호대교 북단)
  { a: [9950, 820], b: [10950, 1480], width: 42, lanes: 8, sidewalk: 7 }, // 천호대로(신답역~답십리역~장한평역~군자교~군자역~아차산역~광나루역~천호대교 북단)
  { a: [10950, 1480], b: [11480, 1780], width: 42, lanes: 8, sidewalk: 7 }, // 천호대로(신답역~답십리역~장한평역~군자교~군자역~아차산역~광나루역~천호대교 북단)
  { a: [3080, -4560], b: [3720, -3550], width: 28, lanes: 6, sidewalk: 5 }, // 답십리로(청량리~답십리~장안동사거리~동일로)
  { a: [3720, -3550], b: [4550, -3350], width: 28, lanes: 6, sidewalk: 5 }, // 답십리로(청량리~답십리~장안동사거리~동일로)
  { a: [4550, -3350], b: [5850, -3050], width: 28, lanes: 6, sidewalk: 5 }, // 답십리로(청량리~답십리~장안동사거리~동일로)
  { a: [5850, -3050], b: [7320, -3400], width: 28, lanes: 6, sidewalk: 5 }, // 답십리로(청량리~답십리~장안동사거리~동일로)
  { a: [5550, -1350], b: [5850, -3050], width: 28, lanes: 6, sidewalk: 5 }, // 장한로(장한평역~장안동사거리~사가정로)
  { a: [5850, -3050], b: [6120, -4620], width: 28, lanes: 6, sidewalk: 5 }, // 장한로(장한평역~장안동사거리~사가정로)
  { a: [5960.0, 3620.0], b: [6017.6, 3472.7], width: 34, lanes: 6, sidewalk: 6 }, // 능동로(청담대교 북단~건대입구역~어린이대공원역~군자역)
  { a: [6017.6, 3472.7], b: [6300, 2750], width: 34, lanes: 6, sidewalk: 6 }, // 능동로(청담대교 북단~건대입구역~어린이대공원역~군자역)
  { a: [6300, 2750], b: [6520, 2220], width: 34, lanes: 6, sidewalk: 6 }, // 능동로(청담대교 북단~건대입구역~어린이대공원역~군자역)
  { a: [6520, 2220], b: [7050, 1250], width: 34, lanes: 6, sidewalk: 6 }, // 능동로(청담대교 북단~건대입구역~어린이대공원역~군자역)
  { a: [7050, 1250], b: [7600, -420], width: 34, lanes: 6, sidewalk: 6 }, // 능동로(청담대교 북단~건대입구역~어린이대공원역~군자역)
  { a: [2400, 2087], b: [3600, 1780], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [3600, 1780], b: [4650, 1980], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [4650, 1980], b: [5355.1, 2106.2], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [5355.1, 2106.2], b: [5600, 2150], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [5600, 2150], b: [6520, 2220], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [6520, 2220], b: [7650, 2650], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [7650, 2650], b: [8580, 2750], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [8580, 2750], b: [9580, 2880], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [9580, 2880], b: [10320, 2150], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [10320, 2150], b: [10950, 1480], width: 36, lanes: 8, sidewalk: 6 }, // 아차산로(뚝섬~성수역~건대입구역~구의역~강변역~광나루역)
  { a: [4500, 1180], b: [5680, 1280], width: 32, lanes: 6, sidewalk: 5 }, // 광나루로(성수~화양사거리~어린이대공원역~구의~광나루역)
  { a: [5680, 1280], b: [7050, 1250], width: 32, lanes: 6, sidewalk: 5 }, // 광나루로(성수~화양사거리~어린이대공원역~구의~광나루역)
  { a: [7050, 1250], b: [8350, 1380], width: 32, lanes: 6, sidewalk: 5 }, // 광나루로(성수~화양사거리~어린이대공원역~구의~광나루역)
  { a: [8350, 1380], b: [8790.1, 1427.4], width: 32, lanes: 6, sidewalk: 5 }, // 광나루로(성수~화양사거리~어린이대공원역~구의~광나루역)
  { a: [8790.1, 1427.4], b: [9650, 1520], width: 32, lanes: 6, sidewalk: 5 }, // 광나루로(성수~화양사거리~어린이대공원역~구의~광나루역)
  { a: [9650, 1520], b: [10950, 1480], width: 32, lanes: 6, sidewalk: 5 }, // 광나루로(성수~화양사거리~어린이대공원역~구의~광나루역)
  { a: [8520, 4420], b: [8550, 3520], width: 32, lanes: 6, sidewalk: 5 }, // 자양로(잠실대교 북단~자양사거리~구의역~아차산역)
  { a: [8550, 3520], b: [8580, 2750], width: 32, lanes: 6, sidewalk: 5 }, // 자양로(잠실대교 북단~자양사거리~구의역~아차산역)
  { a: [8580, 2750], b: [8780, 1500], width: 32, lanes: 6, sidewalk: 5 }, // 자양로(잠실대교 북단~자양사거리~구의역~아차산역)
  { a: [8780, 1500], b: [8790.1, 1427.4], width: 32, lanes: 6, sidewalk: 5 }, // 자양로(잠실대교 북단~자양사거리~구의역~아차산역)
  { a: [8790.1, 1427.4], b: [8950, 280], width: 32, lanes: 6, sidewalk: 5 }, // 자양로(잠실대교 북단~자양사거리~구의역~아차산역)
  { a: [5750, 3440], b: [6017.6, 3472.7], width: 28, lanes: 6, sidewalk: 5 }, // 뚝섬로·구의강변로(성수 동측~자양사거리~강변역)
  { a: [6017.6, 3472.7], b: [6650, 3550], width: 28, lanes: 6, sidewalk: 5 }, // 뚝섬로·구의강변로(성수 동측~자양사거리~강변역)
  { a: [6650, 3550], b: [7650, 3620], width: 28, lanes: 6, sidewalk: 5 }, // 뚝섬로·구의강변로(성수 동측~자양사거리~강변역)
  { a: [7650, 3620], b: [8550, 3520], width: 28, lanes: 6, sidewalk: 5 }, // 뚝섬로·구의강변로(성수 동측~자양사거리~강변역)
  { a: [8550, 3520], b: [9450, 3150], width: 28, lanes: 6, sidewalk: 5 }, // 뚝섬로·구의강변로(성수 동측~자양사거리~강변역)
  { a: [9450, 3150], b: [9580, 2880], width: 28, lanes: 6, sidewalk: 5 }, // 뚝섬로·구의강변로(성수 동측~자양사거리~강변역)
  { a: [10950, 1480], b: [11650, 950], width: 24, lanes: 4, sidewalk: 4 }, // 워커힐로(광나루역~워커힐~구리시 경계)
  { a: [11650, 950], b: [12050, 150], width: 24, lanes: 4, sidewalk: 4 }, // 워커힐로(광나루역~워커힐~구리시 경계)
  { a: [12050, 150], b: [12380, -680], width: 24, lanes: 4, sidewalk: 4 }, // 워커힐로(광나루역~워커힐~구리시 경계)
  { a: [-9935.6, 4275.9], b: [-10137.5, 3842.6], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-10137.5, 3842.6], b: [-10440.5, 3429.1], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-10440.5, 3429.1], b: [-10942.8, 3137.4], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-10942.8, 3137.4], b: [-11450.0, 2849.5], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-11450.0, 2849.5], b: [-11728.8, 2390.8], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-11728.8, 2390.8], b: [-12173.2, 1967.2], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-12173.2, 1967.2], b: [-12837.4, 1805.7], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-12837.4, 1805.7], b: [-13501.1, 1725.5], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-13501.1, 1725.5], b: [-14321.5, 1915.6], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-14321.5, 1915.6], b: [-15016.7, 1885.9], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-15016.7, 1885.9], b: [-15742.5, 1587.6], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-15742.5, 1587.6], b: [-16110.5, 1229.1], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-16110.5, 1229.1], b: [-16611.0, 828.6], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-16611.0, 828.6], b: [-17410.6, 199.0], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-17410.6, 199.0], b: [-17867.8, -247.8], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-17867.8, -247.8], b: [-18048.9, -799.3], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-18048.9, -799.3], b: [-18571.8, -1092.0], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-18571.8, -1092.0], b: [-19211.3, -1591.6], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-19211.3, -1591.6], b: [-19991.4, -2151.7], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-19991.4, -2151.7], b: [-20811.4, -2771.7], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-20811.4, -2771.7], b: [-21611.6, -3351.8], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-21611.6, -3351.8], b: [-22071.9, -3662.0], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-22088.1, -3638.0], b: [-21628.4, -3328.2], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-21628.4, -3328.2], b: [-20828.6, -2748.3], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-20828.6, -2748.3], b: [-20008.6, -2128.3], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-20008.6, -2128.3], b: [-19228.7, -1568.4], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-19228.7, -1568.4], b: [-18588.2, -1068.0], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-18588.2, -1068.0], b: [-18071.1, -780.7], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-18071.1, -780.7], b: [-17892.2, -232.2], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-17892.2, -232.2], b: [-17429.4, 221.0], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-17429.4, 221.0], b: [-16629.0, 851.4], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-16629.0, 851.4], b: [-16129.5, 1250.9], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-16129.5, 1250.9], b: [-15757.5, 1612.4], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-15757.5, 1612.4], b: [-15023.3, 1914.1], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-15023.3, 1914.1], b: [-14318.5, 1944.4], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-14318.5, 1944.4], b: [-13498.9, 1754.5], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-13498.9, 1754.5], b: [-12842.6, 1834.3], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-12842.6, 1834.3], b: [-12186.8, 1992.8], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-12186.8, 1992.8], b: [-11751.2, 2409.2], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-11751.2, 2409.2], b: [-11470.0, 2870.5], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-11470.0, 2870.5], b: [-10957.2, 3162.6], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-10957.2, 3162.6], b: [-10459.5, 3450.9], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-10459.5, 3450.9], b: [-10162.5, 3857.4], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-10162.5, 3857.4], b: [-9964.4, 4284.1], width: 24, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(서측 연장: 원효~마포~서강~양화~성산~월드컵~가양대교 북단)
  { a: [-17880, -240], b: [-17400, -1080], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-17400, -1080], b: [-16520, -1720], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-16520, -1720], b: [-15500, -2260], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-15500, -2260], b: [-14680, -2780], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-14680, -2780], b: [-13950, -3580], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-13950, -3580], b: [-13200, -4520], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-13200, -4520], b: [-12450, -5520], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-12450, -5520], b: [-11820, -6480], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-11820, -6480], b: [-10950, -7140], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-10950, -7140], b: [-9750, -7320], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 서측 고가(성산대교 북단~연남~연희~홍은~홍지문터널 서측)
  { a: [-7700, -8750], b: [-6800, -9650], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [-6800, -9650], b: [-5600, -9780], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [-5600, -9780], b: [-4450, -9680], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [-4450, -9680], b: [-3300, -9350], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [-3300, -9350], b: [-2000, -8650], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [-2000, -8650], b: [-850, -8320], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [-850, -8320], b: [400, -8580], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [400, -8580], b: [1680, -8680], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [1680, -8680], b: [2120, -7820], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [2120, -7820], b: [2480, -6700], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [2480, -6700], b: [2880, -5600], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [2880, -5600], b: [3180, -4500], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [3180, -4500], b: [3360, -3520], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [3360, -3520], b: [3220, -2580], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [3220, -2580], b: [2760, -1620], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [2760, -1620], b: [2350, -750], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [2350, -750], b: [2250, 120], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [2250, 120], b: [2598, 423], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 내부순환로 동측 고가(평창~정릉~길음~월곡~하월곡~마장~성동JC)
  { a: [1680, -8680], b: [2550, -8920], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)
  { a: [2550, -8920], b: [3500, -9350], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)
  { a: [3500, -9350], b: [4580, -9880], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)
  { a: [4580, -9880], b: [5750, -10520], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)
  { a: [5750, -10520], b: [7050, -10850], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)
  { a: [7050, -10850], b: [8350, -10850], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)
  { a: [8350, -10850], b: [9650, -10950], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)
  { a: [9650, -10950], b: [10750, -10720], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)
  { a: [10750, -10720], b: [11550, -10120], width: 26, lanes: 6, kind: "expressway", elevA: 12, elevB: 12 }, // 북부간선도로 고가(하월곡~월릉~묵동~화랑대~신내IC 서울 경계)
  { a: [2598, 423], b: [3600, 620], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [3600, 620], b: [4600, 950], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [4600, 950], b: [5450, 720], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [5450, 720], b: [6080, -180], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [6080, -180], b: [6700, -1180], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [6700, -1180], b: [7180, -2380], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [7180, -2380], b: [7420, -3720], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [7420, -3720], b: [7120, -5020], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [7120, -5020], b: [6650, -6180], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [6650, -6180], b: [6320, -7450], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [6320, -7450], b: [6350, -8750], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [6350, -8750], b: [6380, -10150], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [6380, -10150], b: [6180, -11350], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [6180, -11350], b: [5680, -12450], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [5680, -12450], b: [5080, -13550], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [5080, -13550], b: [4520, -14750], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [4520, -14750], b: [4260, -15850], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [4260, -15850], b: [4020, -17050], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [4020, -17050], b: [3860, -18250], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [3860, -18250], b: [3580, -19650], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [3580, -19650], b: [3620, -20850], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [3620, -20850], b: [3880, -21550], width: 26, lanes: 6, kind: "expressway", elevA: 6, elevB: 6 }, // 동부간선도로(성동 중랑천 합류부~군자~장안~중랑~월계~창동~수락산 서울 경계)
  { a: [5950.0, 4158.0], b: [6745.9, 4433.9], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [6745.9, 4433.9], b: [7648.9, 4654.5], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [7648.9, 4654.5], b: [8524.6, 4573.7], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [8524.6, 4573.7], b: [9259.3, 4111.1], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [9259.3, 4111.1], b: [9860.9, 3459.6], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [9860.9, 3459.6], b: [10360.9, 2859.6], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [10360.9, 2859.6], b: [10930.2, 2250.3], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [10930.2, 2250.3], b: [11470.3, 1770.3], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [11470.3, 1770.3], b: [11733.3, 1445.8], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [11733.3, 1445.8], b: [11824.0, 963.8], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [11824.0, 963.8], b: [11993.7, 484.6], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [11993.7, 484.6], b: [12093.5, 165.4], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [12093.5, 165.4], b: [12263.5, -194.7], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [12263.5, -194.7], b: [12373.9, -555.8], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [12346.1, -564.2], b: [12236.5, -205.3], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [12236.5, -205.3], b: [12066.5, 154.6], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [12066.5, 154.6], b: [11966.3, 475.4], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [11966.3, 475.4], b: [11796.0, 956.2], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [11796.0, 956.2], b: [11706.7, 1434.2], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [11706.7, 1434.2], b: [11449.7, 1749.7], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [11449.7, 1749.7], b: [10909.8, 2229.7], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [10909.8, 2229.7], b: [10339.1, 2840.4], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [10339.1, 2840.4], b: [9839.1, 3440.4], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [9839.1, 3440.4], b: [9240.7, 4088.9], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [9240.7, 4088.9], b: [8515.4, 4546.3], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [8515.4, 4546.3], b: [7651.1, 4625.5], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [7651.1, 4625.5], b: [6754.1, 4406.1], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  { a: [6754.1, 4406.1], b: [5960.0, 4120.0], width: 22, lanes: 4, kind: "expressway", oneway: 1 }, // 강변북로(동측 연장: 청담대교 북단~잠실대교~올림픽대교~천호대교~광진교~구리시 경계)
  // ▲ 서울 강북 주요 간선도로망
  { a: [-6507.0, -3424.8], b: [-6512.0, -3561.0], width: 44, sidewalk: 5, lanes: 8 }, // 세종대로 // [광화문블록]
  { a: [-6506.1, -3400.4], b: [-6507.0, -3424.8], width: 44, sidewalk: 5, lanes: 8, noPier: true, noWall: "LR", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }, // 세종대로(중앙지하차도 위) // [광화문블록]
  { a: [-6496.4, -3136.7], b: [-6506.1, -3400.4], width: 44, sidewalk: 5, lanes: 8 }, // 세종대로 // [광화문블록]
  { a: [-6489.7, -2923.1], b: [-6496.4, -3136.7], width: 40, sidewalk: 5, lanes: 8 }, // 세종대로 // [광화문블록]
  { a: [-6497.0, -2697.9], b: [-6489.7, -2923.1], width: 40, sidewalk: 5, lanes: 8 }, // 세종대로 // [광화문블록]
  { a: [-6894.6, -3670.7], b: [-6869.7, -3372.4], width: 16, sidewalk: 7, lanes: 2 }, // 새문안로5길 // [광화문블록]
  { a: [-6869.7, -3372.4], b: [-6847.6, -3127.9], width: 16, sidewalk: 7, lanes: 2, curve: [-6854.9, -3213.9] }, // 새문안로5길 // [광화문블록]
  { a: [-6847.6, -3127.9], b: [-6823.5, -2946.0], width: 16, sidewalk: 7, lanes: 2, curve: [-6836.7, -3038.6] }, // 새문안로5길 // [광화문블록]
  { a: [-6823.5, -2946.0], b: [-6808.3, -2811.4], width: 15, sidewalk: 4, lanes: 2, curve: [-6813.6, -2877.5] }, // 새문안로5길 // [광화문블록]
  { a: [-6808.3, -2811.4], b: [-6792.7, -2695.5], width: 15, sidewalk: 4, lanes: 2 }, // 새문안로5길 // [광화문블록]
  { a: [-6869.7, -3372.4], b: [-6718.5, -3392.8], width: 33, sidewalk: 6, lanes: 6, signalB: false, crosswalkB: false }, // 사직로8길 // [광화문블록]
  { a: [-6718.5, -3392.8], b: [-6620.0, -3402.0], width: 12.5, lanes: 2, noLamp: true, crosswalkA: false }, // 중앙지하차도(서쪽 내리막) // [광화문블록]
  { a: [-6620.0, -3402.0], b: [-6464.1, -3416.6], width: 12.5, lanes: 2, noLamp: true }, // 중앙지하차도 // [광화문블록]
  { a: [-6464.1, -3416.6], b: [-6397.7, -3422.8], width: 12.5, lanes: 2, noLamp: true, crosswalkB: false }, // 중앙지하차도(동쪽 오르막) // [광화문블록]
  { a: [-6608.4, -3415.6], b: [-6724.6, -3404.5], width: 8, lanes: 1, oneway: 1, nodeB: [-6718.5, -3392.8], crosswalkB: false }, // 사직로8길 북쪽 옆 차로 // [광화문블록]
  { a: [-6722.3, -3380.2], b: [-6609.1, -3388.4], width: 8, lanes: 1, oneway: 1, nodeA: [-6718.5, -3392.8], crosswalkA: false }, // 사직로8길 남쪽 옆 차로 // [광화문블록]
  { a: [-6609.1, -3388.4], b: [-6608.4, -3415.6], width: 8, lanes: 1, oneway: 1, curve: [-6590.3, -3402.3], noPier: true, noWall: "LR" }, // 사직로8길 돌아 나오는 길(지하차도 위) // [광화문블록]
  { a: [-6612.0, -3586.5], b: [-6604.2, -3525.4], width: 10, sidewalk: 4, lanes: 2, oneway: 1, curve: [-6617.0, -3550.0] }, // 세종로공원 옆길 // [광화문블록]
  { a: [-6604.2, -3525.4], b: [-6608.4, -3415.6], width: 10, sidewalk: 4, lanes: 2, oneway: 1, curve: [-6605.8, -3463.9] }, // 세종로공원 옆길 // [광화문블록]
  { a: [-6393.9, -3435.4], b: [-6507.0, -3424.8], width: 8, lanes: 1, oneway: 1, nodeA: [-6397.7, -3422.8], crosswalkA: false }, // 종로1길 북쪽 옆 차로 // [광화문블록]
  { a: [-6506.1, -3400.4], b: [-6391.6, -3411.1], width: 8, lanes: 1, oneway: 1, nodeB: [-6397.7, -3422.8], crosswalkB: false }, // 종로1길 남쪽 옆 차로 // [광화문블록]
  { a: [-6397.7, -3422.8], b: [-6312.8, -3429.4], width: 33, sidewalk: 6, lanes: 6, crosswalkA: false, signalA: false }, // 종로1길(지하차도 동쪽) // [광화문블록]
  { a: [-6306.3, -3140.7], b: [-6496.4, -3136.7], width: 15, sidewalk: 10, signalB: false }, // 삼봉로 // [광화문블록]
  { a: [-6299.0, -2936.5], b: [-6489.7, -2923.1], width: 15, sidewalk: 15 }, // 종로3길 // [광화문블록]
  { a: [-6823.5, -2946.0], b: [-6735.8, -2940.9], width: 11, sidewalk: 6, lanes: 2 }, // 세종대로23길 // [광화문블록]
  { a: [-6735.8, -2940.9], b: [-6721.6, -2913.4], width: 8.4, sidewalk: 1, lanes: 1, oneway: -1 }, // 새문안로9길 // [광화문블록]
  { a: [-6721.6, -2913.4], b: [-6707.1, -2886.3], width: 8.4, sidewalk: 1, lanes: 1, oneway: -1 }, // 새문안로9길 // [광화문블록]
  { a: [-6707.1, -2886.3], b: [-6689.3, -2851.6], width: 8.4, sidewalk: 1, lanes: 1, oneway: -1 }, // 새문안로9길 // [광화문블록]
  { a: [-6689.3, -2851.6], b: [-6672.9, -2818.5], width: 8.4, sidewalk: 1, lanes: 1, oneway: -1 }, // 새문안로9길 // [광화문블록]
  { a: [-6672.9, -2818.5], b: [-6649.8, -2785.4], width: 8.4, sidewalk: 1, lanes: 1, oneway: -1 }, // 새문안로9길 // [광화문블록]
  { a: [-6649.8, -2785.4], b: [-6619.8, -2752.4], width: 8.4, sidewalk: 1, lanes: 1, oneway: -1 }, // 새문안로9길 // [광화문블록]
  { a: [-6619.8, -2752.4], b: [-6583.9, -2718.6], width: 8.4, sidewalk: 1, lanes: 1, oneway: -1 }, // 새문안로9길 // [광화문블록]
  { a: [-6583.9, -2718.6], b: [-6582.0, -2697.0], width: 8.4, sidewalk: 1, lanes: 1, oneway: -1 }, // 새문안로9길 // [광화문블록]
  { a: [-6497.0, -2697.9], b: [-6582.0, -2697.0], width: 50, sidewalk: 10, lanes: 8 }, // 새문안로 // [광화문블록]
  { a: [-6582.0, -2697.0], b: [-6792.7, -2695.5], width: 50, sidewalk: 10, lanes: 8 }, // 새문안로 // [광화문블록]
  { a: [-6792.7, -2695.5], b: [-7127.2, -2692.8], width: 42, sidewalk: 12, lanes: 8 }, // 새문안로 // [광화문블록]
  { a: [-6313.9, -2699.4], b: [-6497.0, -2697.9], width: 36, sidewalk: 12, lanes: 8 }, // 종로 // [광화문블록]
  { a: [-6853.9, -3175.6], b: [-6753.3, -3179.0], width: 10, lanes: 2 }, // 세종문화회관 뒷길(막힌 길) // [광화문블록]
  { a: [-6753.3, -3179.0], b: [-6664.4, -3184.3], width: 10, lanes: 2 }, // 세종문화회관 뒷길(막힌 길) // [광화문블록]
  { a: [-159.1, 228.2], b: [-37.1, 278.5], width: 30, curve: [-90.1, 253.1], sidewalk: 10 }, // [자이블록] 금호로(삼거리에서 둘로 나눔)
  { a: [-37.1, 278.5], b: [7.4, 301.6], width: 30, curve: [-13.2, 290], sidewalk: 10 }, // [자이블록]
  { a: [-483.6, 227.3], b: [-347.9, 334], width: 9.5, curve: [-415.6, 293.6], sidewalk: 3.5, lanes: 2, kind: "school" }, // [자이블록] 무수막18길
  { a: [-347.9, 334], b: [-275.8, 341.7], width: 9.5, curve: [-316.7, 344.2], sidewalk: 3.5, lanes: 2, kind: "school" }, // [자이블록] 무수막18길
  { a: [-275.8, 341.7], b: [-209.4, 353.7], width: 9.5, curve: [-240.7, 344.1], sidewalk: 3.5, lanes: 2, kind: "school" }, // [자이블록] 무수막18길
  { a: [-209.4, 353.7], b: [-170.2, 403.2], width: 9.5, curve: [-166.5, 368.4], sidewalk: 3.5, lanes: 2, kind: "school" }, // [자이블록] 무수막18길
  { a: [-170.2, 403.2], b: [-189.2, 476.2], width: 9.5, sidewalk: 3.5, lanes: 2, kind: "school" }, // [자이블록] 무수막18길
  { a: [-189.2, 476.2], b: [-226.4, 601.7], width: 9.5, sidewalk: 3.5, lanes: 2, kind: "school" }, // [자이블록] 무수막18길
  { a: [-37.1, 278.5], b: [-38.8, 336.9], width: 22, sidewalk: 6, lanes: 4 }, // [자이블록] 금호로 남쪽
  { a: [-38.8, 336.9], b: [-47.8, 401.3], width: 22, curve: [-40.1, 374.3], sidewalk: 6, lanes: 4 }, // [자이블록] 금호로 남쪽
  { a: [-47.8, 401.3], b: [-95.6, 490.6], width: 22, sidewalk: 6, lanes: 4 }, // [자이블록] 금호로 남쪽
  { a: [-95.6, 490.6], b: [-144.1, 609.5], width: 22, sidewalk: 6, lanes: 4 }, // [자이블록] 금호로 남쪽
  { a: [-337.1, 546.3], b: [-226.4, 601.7], width: 10, curve: [-291.9, 595.8], sidewalk: 3, lanes: 2 }, // [자이블록] 무수막길 동쪽
  { a: [-226.4, 601.7], b: [-144.1, 609.5], width: 10, sidewalk: 3, lanes: 2 }, // [자이블록] 무수막길 동쪽
  { a: [-47.8, 401.3], b: [-59.1, 395.3], width: 14, sidewalk: 0, townGate: true }, // [자이블록] 자이 정문
  { a: [-649.9, 284.9], b: [-649.8, 463.6], width: 9.5, sidewalk: 5, kind: "school", signalB: false }, // [금호초블록] 금호산길
  { a: [-649.8, 463.6], b: [-663.4, 708.1], curve: [-649.5, 504.5], width: 9.5, sidewalk: 5, kind: "school", signalA: false }, // [금호초블록] 금호산길 남쪽
  { a: [-649.8, 463.6], b: [-603.5, 465.4], width: 7, sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false }, // [금호초블록] 금호산12길 계단 아래
  { a: [-483.6, 227.3], b: [-479, 340], curve: [-480.8, 283], width: 9.5, sidewalk: 4.5, lanes: 2, kind: "school", swStyle: "red" }, // [금호초블록] 무수막길
  { a: [-479, 340], b: [-466, 430], curve: [-477.8, 394], width: 9.5, sidewalk: 4.5, lanes: 2, kind: "school", swStyle: "red" }, // [금호초블록] 무수막길
  { a: [-466, 430], b: [-441, 471], curve: [-460.7, 446.2], width: 9.5, sidewalk: 4.5, lanes: 2, kind: "school", swStyle: "red" }, // [금호초블록] 무수막길
  { a: [-441, 471], b: [-406.9, 492.9], width: 11, sidewalk: 4, lanes: 2 }, // [금호초블록] 무수막길
  { a: [-441, 471], b: [-505, 476.6], curve: [-452, 479.5], width: 6.5, sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false }, // [금호초블록] 금호산12길 계단 위
  { a: [-505, 476.6], b: [-574.5, 466.6], curve: [-543, 475], width: 6.5, sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false }, // [금호초블록] 금호산12길 계단 위
  { a: [-466, 430], b: [-412.8, 294.8], curve: [-452, 408], width: 5.5, sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false }, // [금호초블록] 무수막16길
  { a: [-441, 471], b: [-380.6, 321], curve: [-428, 448], width: 5.5, sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false }, // [금호초블록] 학교 앞 골목
];

// ── 가로수(TREES) ──
// 금호파크힐스 단지 내부(동 사이 공터)에 심을 나무 자리 — 위성사진에서 건물·도로가 아닌 어두운
// 녹지로 보이는 자리를 건물 중심/도로 중심선에서 충분히 떨어뜨려 골라낸 좌표들(raw 단위, PLACES와
// 같은 기준). map_editor.html에서 "나무 추가/삭제"로 점 하나씩 더하고 뺄 수 있다.
export const TREES = [[-428.9, -212.3], [-429.2, -186.8], [-411.9, -141.8], [-429.4, -49.5], [-427.4, -38.9], [-417.1, 18.3], [-429.1, 37.8], [-416.2, 71.5], [-392.7, 170.9], [-392.5, -205.2], [-394.5, -131.6], [-387.3, -87.5], [-390.5, -66.9], [-400.9, -39], [-396.3, 28.7], [-372.6, 37], [-360.2, -180.8], [-377.1, -144], [-375, -112.3], [-378.4, -90.3], [-360.7, 31.3], [-368.3, 38.4], [-337, -192.7], [-345, -170.8], [-310.5, -36], [-336.8, 72.5], [-329.9, -206.7], [-315.4, -178], [-321.2, -139.3], [-316, 21.7], [-284.1, 3.3], [-285.5, 24.3], [-282, 56.7], [-268.6, 155], [-259.8, -65.5], [-273, 54.5], [-211.2, 168.3], [-240, -60.2], [-243.1, -12], [-350.5, 59.7], [-238.8, 65.9], [-237.1, 157.8], [-228.3, 147], [-248.4, 174.5], [-262.5, 139.5], [-189.6, -174.3], [-207.1, -24.5], [-200.6, 186.8], [-173.1, -174.7], [-191.8, 9], [-247, 142.9], [-188.8, -117.7], [-160.1, -174], [-147.5, -173.6], [-155.8, 195.8], [-132.9, -173.6], [-125.9, 26.2], [-135.8, 47.5], [-137.4, 63.9], [-137.7, 160.4], [-170.3, 176.8], [-222.1, 181.7], [-121.1, -173.2], [-170.3, 156.4], [-114.5, -13.3], [-149.3, 176.9], [-175.2, 192.6], [-17.4, -155.1], [-264.3, 170], [-156.7, 145.4], [-138.3, 196.3], [-101, -168.6], [-22.5, -27.7], [-65.9, 93.5], [-33.2, -153.5], [-506.1, -304.1], [-53.3, -42], [-186.7, 170.8], [-10.8, -34.5], [-40.9, 10.9], [-206.7, 153.8], [3.8, -145.7], [-84.5, -164.3], [23.2, -17.4], [30.4, -22.9], [1.4, -38.7], [46.5, -157.7], [27.9, 4.8], [24.9, -34.2], [-189.2, 148.1], [-213, 140], [-228.9, 165.2], [728.8, -4], [791.7, -80.4], [615.8, 14.1], [487.5, 54.3], [805.9, -68.9], [600.4, -30.4], [584.9, -12.8], [681.2, -40.1], [877.6, -68.9], [725.8, 5.1], [562.9, -23.2], [716.8, -64.3], [495.4, 25.4], [683.5, -6.8], [729.8, -37.4], [675.3, -60.3], [478.9, 8], [759.5, -68.1], [622.9, -51.6], [812.1, -92.1], [602.9, 19.6], [685, -15.1], [742.7, -20.4], [521.9, 18.6], [631.8, -17.8], [504.2, 13], [606, -39.9], [811.3, -77.7], [877, -86.2], [708.7, -27.8], [752.2, -67.5], [654.7, -53.2], [637, -54], [867.3, -110.1], [753.5, -59.1], [842.2, -66.4], [547.2, 37], [878.2, -56.9], [694.8, -64.4], [574.4, 35.2], [691.6, -51.5], [642.9, -48.8], [505.4, 54.9], [672.8, -37.5], [620.7, 0.3], [487.6, 16.9], [486.2, 2.7], [656.6, -33.4], [833.1, -88.6], [697.1, -25.8], [807.3, -28.9], [558, 42], [804, -89.9], [661.5, -8.8], [487.4, 36.9], [772.8, -72.5], [560.3, -9.7], [552.3, -7.8], [868.9, -84.6], [615.1, -36.4], [866.9, -94.3], [788.4, -52.6], [662.2, 1.7], [593.8, 15.6], [768.4, -31.2], [735.1, 2.7], [615, -27.6], [582.2, 31], [709.1, -40.4], [621.4, 21.1], [731.1, -59.1], [803.6, -37], [862.4, -61], [839.6, -77.5], [844.8, -109.3], [579.6, -24.5], [561.2, 6], [555.8, 17.8], [817.1, -57.1], [823.1, -29.8], [820.2, -99.7], [532.9, 21.8], [802.3, -78.8], [842, -53.6], [543.7, 30.7], [833.9, -98.3], [688.6, -31.7], [757.2, -34.5], [826.7, -47.1], [847, -46], [-5610, 6220], [-5560, 6280], [-5510, 6340], [-5470, 6220], [-5590, 6380], [-5620, 5880], [-5550, 5810], [-5470, 5760], [-5600, 5690], [-5490, 5620], [-5780, 5850], [-5830, 5760], [-5920, 5810], [-5960, 5710], [-6120, 5780], [-6250, 5710], [-5150, 5860], [-4950, 5780], [-4850, 5650], [-4780, 5820], [-6920, 4420], [-7040, 4460], [-7150, 4390], [-7220, 4490], [-7080, 4560], [1690, 520], [1760, 470], [1840, 430], [1920, 380], [1990, 340], [1740, 610], [1830, 560], [1920, 500], [920, 1360], [990, 1320], [1050, 1280], [880, 1410], [-560, 1880], [-500, 1920], [-440, 1860], [-590, 1950], [-8487.6, 4399.8], [-8479.7, 4392.2], [-8471.7, 4384.6], [-8463.7, 4377], [-8455.7, 4369.5], [-8447.7, 4361.9], [-8439.8, 4354.3], [-8431.8, 4346.7], [-8423.8, 4339.2], [-8415.8, 4331.6], [-8405.1, 4326.9], [-8396.4, 4320.1], [-8389.8, 4311.1], [-8381.2, 4304.2], [-8372.5, 4297.4], [-8365.9, 4288.3], [-8357.2, 4281.5], [-8333.3, 4258.8], [-8324.6, 4251.9], [-8318, 4242.9], [-8311.4, 4233.9], [-8302.7, 4227], [-8294.1, 4220.2], [-8287.5, 4211.2], [-8278.8, 4204.3], [-8270.1, 4197.5], [-8246.2, 4174.8], [-8239.6, 4165.7], [-8230.9, 4158.9], [-8222.3, 4152], [-8215.6, 4143], [-8207, 4136.2], [-8198.3, 4129.3], [-8205.9, 4554.3], [-8190.3, 4553.3], [-8190, 4541.9], [-8149, 4544.4], [-8130.6, 4540.7], [-8131.7, 4530.7], [-8137.8, 4547.6], [-8051.3, 4432.4], [-8042.1, 4430.5], [-8033.8, 4410.2], [-8028, 4407.5], [-7984.4, 4308.2], [-7970.3, 4308.6], [-7972.1, 4268.9], [-7962.8, 4267.1], [-8075.4, 4488.4], [-7125, 5518.8], [-7111, 5524.2], [-7097, 5529.7], [-7083, 5535.1], [-7069, 5540.5], [-7055.1, 5545.9], [-7041.1, 5551.4], [-7027.1, 5556.8], [-7013.1, 5562.2], [-6943.2, 5589.3], [-6929.2, 5594.7], [-6915.2, 5600.1], [-6901.2, 5605.6], [-6873.2, 5616.4], [-6859.3, 5621.8], [-6845.3, 5627.2], [-6831.3, 5632.7], [-7127.8, 5512.2], [-7097.9, 5523.7], [-7068.1, 5535.3], [-7038.3, 5546.9], [-6918.9, 5593.1], [-6889.1, 5604.7], [-6859.2, 5616.3], [-6829.4, 5627.8], [-6799.6, 5639.4], [-7122.6, 5465.5], [-7095.3, 5478.2], [-7066.6, 5487.2], [-7039.4, 5499.9], [-7010.7, 5508.9], [-6926, 5539.5], [-6897.3, 5548.5], [-6870.1, 5561.2], [-6841.4, 5570.2], [-6814.1, 5582.9], [-6785.4, 5591.9], [-5330, 6055.1], [-5315, 6050.4], [-5300, 6050.4], [-5285, 6045.5], [-5270, 6045.3], [-5255, 6040.3], [-5240, 6040.2], [-5225, 6035.3], [-5210, 6035.1], [-5195, 6030.2], [-5180, 6030.2], [-5165, 6025.4], [-5150, 6025.4], [-5135, 6020.6], [-5120, 6020.6], [-5105, 6015.8], [-5090, 6016.6], [-5075, 6013.1], [-5060, 6014.3], [-5045, 6010.7], [-5030, 6012], [-5015, 6008.4], [-5000, 6009.7], [-4985, 6006.1], [-4970, 6007.3], [-4955, 6003.8], [-4940, 6005], [-4925, 6001.4], [-4910, 6002.7], [-4895, 5999.3], [-4880, 6001.2], [-4865, 5998.3], [-4850, 6000.2], [-4835, 5997.3], [-4820, 5999.2], [-5080, 6022.5], [-5059, 6020.8], [-5038, 6019.2], [-5017, 6017.6], [-4996, 6015.9], [-4975, 6014.3], [-4954, 6012.7], [-4933, 6011.1], [-4912, 6009.4], [-4891, 6008.2], [-4870, 6007.5], [-5540, 5999.8], [-5532, 5988.8], [-5537, 5975.8], [-5523, 5999.6], [-5515, 5988.6], [-5520, 5975.6], [-5506, 5999.4], [-5498, 5988.4], [-5503, 5975.4], [-5489, 5999.2], [-5481, 5988.2], [-5486, 5975.2], [-5472, 5999.1], [-5464, 5988.1], [-5469, 5975.1], [-5455, 5998.9], [-5447, 5987.9], [-5452, 5974.9], [-5438, 5998.7], [-5430, 5987.7], [-5435, 5974.7], [-5421, 5998.5], [-5413, 5987.5], [-5418, 5974.5], [-5404, 5998.3], [-5396, 5987.3], [-5401, 5974.3], [-5387, 5995.7], [-5379, 5984.7], [-5384, 5971.7], [-5370, 5992.2], [-5362, 5981.2], [-5367, 5968.2], [-5353, 5988.8], [-5345, 5977.8], [-5350, 5964.8], [-5336, 5985.3], [-5328, 5974.3], [-5333, 5961.3], [-5319, 5981.9], [-5311, 5970.9], [-5316, 5957.9], [-5302, 5978.4], [-5294, 5967.4], [-5299, 5954.4], [-5285, 5975.2], [-5277, 5964.2], [-5282, 5951.2], [-5268, 5971.9], [-5260, 5960.9], [-5265, 5947.9], [-5251, 5968.7], [-5243, 5957.7], [-5248, 5944.7], [-5234, 5965.5], [-5226, 5954.5], [-5231, 5941.5], [-5217, 5962.2], [-5209, 5951.2], [-5214, 5938.2], [-5200, 5959], [-5192, 5948], [-5197, 5935], [-5183, 5955.9], [-5175, 5944.9], [-5180, 5931.9], [-5166, 5952.9], [-5158, 5941.9], [-5163, 5928.9], [-5149, 5949.8], [-5141, 5938.8], [-5146, 5925.8], [-5132, 5946.8], [-5124, 5935.8], [-5129, 5922.8], [-5115, 5943.7], [-5107, 5932.7], [-5112, 5919.7], [-5098, 5940.9], [-5090, 5929.9], [-5095, 5916.9], [-5081, 5940], [-5073, 5929], [-5078, 5916], [-5064, 5939.1], [-5056, 5928.1], [-5061, 5915.1], [-5047, 5938.2], [-5039, 5927.2], [-5044, 5914.2], [-5030, 5937.3], [-5022, 5926.3], [-5027, 5913.3], [-5013, 5936.4], [-5005, 5925.4], [-5010, 5912.4], [-4996, 5935.5], [-4988, 5924.5], [-4993, 5911.5], [-4979, 5934.6], [-4971, 5923.6], [-4976, 5910.6], [-4962, 5933.8], [-4954, 5922.8], [-4959, 5909.8], [-4945, 5932.9], [-4937, 5921.9], [-4942, 5908.9], [-4928, 5932], [-4920, 5921], [-4925, 5908], [-4911, 5931.1], [-4903, 5920.1], [-4908, 5907.1], [-4894, 5930.3], [-4886, 5919.3], [-4891, 5906.3], [-4877, 5929.6], [-4869, 5918.6], [-4874, 5905.6], [-4860, 5929], [-4852, 5918], [-4857, 5905], [-4843, 5928.4], [-4835, 5917.4], [-4840, 5904.4], [-5152.8, 6147.9], [-5141, 6144.4], [-5128.9, 6146.9], [-5117, 6143.4], [-5104.9, 6145.9], [-5093, 6142.4], [-5080.9, 6144.9], [-5069.1, 6141.3], [-5056.9, 6143.8], [-5045.1, 6140.3], [-5033, 6142.8], [-5021.1, 6139.3], [-5009, 6141.8], [-4997.1, 6138.3], [-4985, 6140.7], [-4973.1, 6137.2], [-4961, 6139.7], [-4949.2, 6136.2], [-4937.2, 6135.7], [-4925.1, 6138.2], [-4913.2, 6134.7], [-4901.1, 6137.1], [-4889.2, 6133.6], [-4877.1, 6136.1], [-4865.2, 6132.6], [-4552, 6020], [-4538, 6021], [-4524, 6022], [-4510, 6022.9], [-4468, 6025.9], [-4454, 6026.9], [-4440, 6027.8], [-4426, 6028.8], [-4412, 6029.8], [-4744.1, 5994.5], [-4730.1, 5993.9], [-4716.1, 5993.3], [-4702.1, 5992.7], [-4688.1, 5992.1], [-6697.4, -3530], [-6680.9, -3531.7], [-6661.2, -3530], [-6644.7, -3520.1], [-6697.4, -3513.5], [-6664.5, -3512.8], [-6736.9, -3549.9], [-6736.9, -3470.5], [-6736.9, -3453.9], [-6736.9, -3434.1], [-6621.6, -3536.7], [-6620, -3516.8], [-6621.6, -3460.6], [-6624.9, -3437.4], [-6651.3, -3414.9], [-6680.9, -3412.6], [-6651.3, -3583], [-6677.7, -3596.2], [-6704, -3602.8], [-6733.6, -3332.5], [-6733.6, -3309.4], [-6733.6, -3269.7], [-6733.6, -3243.2], [-6815.9, -3206.8], [-6756.6, -3196.9], [-6812.6, -3035.8], [-6807.6, -3016], [-6806, -2972.9], [-6792.8, -3002.7], [-6730.2, -3039.1], [-6736.8, -3035.8], [-6786.2, -3024.2], [-6759.9, -3017.6], [-6766.5, -2982.9], [-6743.4, -2963], [-6822.5, -3167.1], [-6820.8, -3140.6], [-6819.2, -3114.2], [-6817.5, -3087.7], [-6815.9, -3061.2], [-6710.5, -3358], [-6694.1, -3351.4], [-6717.1, -3341.4], [-6651.2, -3374.5], [-6638.1, -3364.6], [-6618.3, -3371.2], [-6664.4, -3361.3], [-6717.1, -3316], [-6700.6, -3302.8], [-6710.5, -3276.3], [-6690.7, -3239.9], [-6703.9, -3220.1], [-6684.1, -3206.8], [-6713.8, -3203.5], [-6651.2, -3269.7], [-6615, -3259.8], [-6615, -3226.7], [-6615, -3196.9], [-6638, -3259.8], [-6621.6, -3322.6], [-6644.6, -3332.6], [-6695.6, -2811.9], [-6693.9, -2795.4], [-6693.3, -2778.8], [-6690.6, -2762.3], [-6761.5, -2735.8], [-6741.7, -2735.8], [-6721.9, -2735.8], [-6595.3, -3520.1], [-6593.6, -3500.3], [-6595.9, -3478.8], [-6596.3, -3450.6], [-6596.2, -3427.5], [-6592, -3377.9], [-6578.8, -3371.2], [-6595.2, -3358], [-6575.5, -3353.1], [-6601.8, -3289.6], [-6600.2, -3269.7], [-6601.8, -3249.9], [-6577.1, -3297.8], [-6572.2, -3276.3], [-6572.2, -3246.6], [-6572.8, -3226.7], [-6599.2, -3185.4], [-6578.7, -3187], [-6582, -3160.5], [-6575.4, -3144], [-6588.6, -3094.4], [-6573.8, -3087.8], [-6582, -3075.6], [-6590.2, -2979.6], [-6591.8, -2953.2], [-6590.2, -2923.4], [-6572.7, -2979.6], [-6572.7, -2949.9], [-6572.7, -2920.1], [-6548.4, -2986.2], [-6548.4, -2959.8], [-6548.4, -2930], [-6588.5, -2850.6], [-6586.9, -2841.7], [-6588.5, -2821.9], [-6586.9, -2802], [-6563.8, -2848.3], [-6564.8, -2825.2], [-6563.5, -2802], [-6564.1, -2778.9], [-6563.5, -2757.4]];

// ── 공원(PARKS) ──
// 바닥을 초록색 잔디로 칠한 네모난 구역 — x,z(중심), w(가로),d(세로)는 raw 단위, rotationDeg는
// 건물과 같은 방식(월드 기준, 0이면 가로=x축·세로=z축 그대로)으로 돌아간다. map_editor.html에서
// "공원 추가/삭제"로 다룬다.
export const PARKS = [
  { id: 2, x: -203.9, z: 165.8, w: 140, d: 70, rotationDeg: -4.1 },
  { id: 3, x: -485.4, z: -283.1, w: 20, d: 20, rotationDeg: 0 },
  { id: 4, name: "광화문광장", pts: [[-6526, -2736], [-6530, -3150], [-6536, -3385], [-6607, -3385], [-6608.4, -3253.2], [-6600.1, -3035.9], [-6598.4, -2870.4], [-6596.7, -2752.4]] },
  { id: 5, pts: [[-6463.1, -3269.8], [-6322.6, -3272.5], [-6325.9, -3395.6], [-6348.2, -3411.4], [-6469.1, -3397.3]] },
  { id: 6, name: "대현산배수지공원", pts: [[-535.66, -286.83], [-530.38, -256.29], [-520.59, -230.52], [-512.68, -212.67], [-511.92, -159.14], [-506.46, -121.46], [-497.98, -97.67], [-485.18, -59.99], [-483.67, -43.14], [-400.4, -45.2], [-373.7, -52.5], [-380.2, -70], [-343.4, -91.2], [-333.2, -83.8], [-292.7, -155.6], [-317.6, -289.1], [-186, -368.3], [-188.7, -395.9], [-192.4, -436.4], [-193.3, -586.4], [-187.8, -724.5], [-246.7, -784.3], [-394, -765], [-421.6, -579], [-452, -560.6], [-457.5, -510], [-453.8, -438.2], [-507.2, -345.2], [-555, -331.4], [-540, -300]] },
  { id: 8, name: "용산가족공원", pts: [[-5815, 5450], [-5420, 5450], [-5420, 5940], [-5665, 5940], [-5670, 5720], [-5835, 5720]] },
  { id: 9, name: "용산공원 반환부지", pts: [[-5080, 5450], [-4720, 5450], [-4720, 5822], [-4815, 5922], [-5060, 5926]] },
  { id: 10, name: "용산어린이정원", pts: [[-7300, 4720], [-6520, 4880], [-6520, 5660], [-6950, 5480], [-7300, 5200]] },
  { id: 11, name: "동작대교 북단 녹지공원", pts: [[-5640, 6145], [-5425, 6145], [-5425, 6435], [-5640, 6435]] },
  { id: 12, name: "왜고개성지 녹지", pts: [[-7260, 4260], [-6800, 4120], [-6750, 4620], [-7320, 4620]] },
  { id: 13, name: "응봉체육공원", pts: [[1565, 555], [1760, 410], [2025, 255], [2160, 345], [1985, 515], [1750, 675], [1605, 760]] },
  { id: 14, name: "용비쉼터정원", pts: [[825, 1365], [1110, 1185], [1165, 1265], [1065, 1385], [885, 1415]] },
  { id: 15, name: "달맞이근린공원", pts: [[-655, 1790], [-415, 1755], [-345, 1895], [-560, 2065], [-685, 1985]] },
  { id: 901, name: "노들섬 공원", pts: [[-9520, 6380], [-9120, 6280], [-8700, 6405], [-8720, 6540], [-9120, 6585], [-9540, 6495]] },
  { id: 902, name: "이촌 서측 한강공원", pts: [[-7700, 6190], [-8100, 6030], [-8760, 5770], [-9700, 5810], [-9700, 5865], [-8760, 5820], [-8100, 6085], [-7700, 6250]] },
  { id: 903, name: "반포 한강공원", pts: [[-4550, 7920], [-3680, 7540], [-2900, 7000], [-2820, 7080], [-3620, 7640], [-4500, 8040]] },
  { id: 960, name: "용산역 앞 공원", pts: [[-8052, 4549], [-7966, 4634], [-8024, 4724], [-8106, 4626]] },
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
  // 남산 한양도성 — N서울타워(663) 케이블카 계단 옆. 산책로가 계단 쪽
  { a: [-5165.4, 352.6], b: [-5160.4, 360.1], type: "hanyang_wall", innerSide: -1 },
  { a: [-5160.4, 360.1], b: [-5148.4, 373.6], type: "hanyang_wall", innerSide: -1 },
  { a: [-5148.4, 373.6], b: [-5129.2, 392.7], type: "hanyang_wall", innerSide: -1 },
  { a: [-5129.2, 392.7], b: [-5124.1, 399.9], type: "hanyang_wall", innerSide: -1 },
  { a: [-5124.1, 399.9], b: [-5112.0, 434.0], type: "hanyang_wall", innerSide: -1 },
  { a: [-5112.0, 434.0], b: [-5105.0, 450.7], type: "hanyang_wall", innerSide: -1 },
  { a: [-5105.0, 450.7], b: [-5091.4, 474.1], type: "hanyang_wall", innerSide: -1 },
  { a: [-5091.4, 474.1], b: [-5086.0, 481.5], type: "hanyang_wall", innerSide: -1 },
  { a: [-5086.0, 481.5], b: [-5079.9, 488.2], type: "hanyang_wall", innerSide: -1 },
  { a: [-5079.9, 488.2], b: [-5074.8, 495.6], type: "hanyang_wall", innerSide: -1 },
  { a: [-5074.8, 495.6], b: [-5066.2, 511.4], type: "hanyang_wall", innerSide: -1 },
  { a: [-5066.2, 511.4], b: [-5063.2, 520.0], type: "hanyang_wall", innerSide: -1 },
  { a: [-5063.2, 520.0], b: [-5058.2, 527.6], type: "hanyang_wall", innerSide: -1 },
  { a: [-5058.2, 527.6], b: [-5050.4, 543.8], type: "hanyang_wall", innerSide: -1 },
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
  { a: [-6480, 5810], b: [-6210, 5915], type: "rail_sound" }, // 강촌아파트 북측 철도 방음벽
  { a: [-6210, 5915], b: [-5940, 6015], type: "rail_sound" }, // 강촌아파트 북측 철도 방음벽
  { a: [-6663.3, -3703.6], b: [-6694, -3704.5], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6694, -3704.5], b: [-6782, -3709], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6782, -3709], b: [-6838, -3713], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6838, -3713], b: [-6872, -3719], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6872, -3719], b: [-6879, -3731], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6879, -3731], b: [-6886.5, -3787], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6886.5, -3787], b: [-6893.8, -3860], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6893.8, -3860], b: [-6906.3, -3953], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6906.3, -3953], b: [-6914.1, -4023.9], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6914.1, -4023.9], b: [-6923, -4110], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6923, -4110], b: [-6927, -4161.8], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6934.7, -4217.1], b: [-6938.5, -4247.9], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6938.5, -4247.9], b: [-6944.1, -4335.2], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6944.1, -4335.2], b: [-6949.7, -4467], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6949.7, -4467], b: [-6955.6, -4570], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6955.6, -4570], b: [-6958.5, -4640], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6958.5, -4640], b: [-6961, -4870], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6961, -4870], b: [-6961, -4938], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6961, -4938], b: [-6948.5, -4947], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6948.5, -4947], b: [-6943.5, -4990], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6943.5, -4990], b: [-6928.1, -4998.3], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6928.1, -4998.3], b: [-6860, -5003.5], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6860, -5003.5], b: [-6800, -5011], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6800, -5011], b: [-6759.9, -5020.7], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6704.5, -5034.5], b: [-6671, -5037], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6671, -5037], b: [-6612, -5045], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6612, -5045], b: [-6568, -5045.3], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6568, -5045.3], b: [-6530.1, -5041.8], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6530.1, -5041.8], b: [-6481, -5033], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6481, -5033], b: [-6422, -5021.5], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6422, -5021.5], b: [-6352, -5006], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6352, -5006], b: [-6299, -4999], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6299, -4999], b: [-6260, -4993], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6260, -4993], b: [-6222, -4984], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6222, -4984], b: [-6187.9, -4966.5], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6187.9, -4966.5], b: [-6162.3, -4946], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6162.3, -4946], b: [-6145.3, -4927.9], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6145.3, -4927.9], b: [-6129.9, -4906.4], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6129.9, -4906.4], b: [-6114.1, -4875], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6114.1, -4875], b: [-6103, -4835], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6103, -4835], b: [-6100.8, -4794], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6100.8, -4794], b: [-6102.2, -4706], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6102.2, -4706], b: [-6103.2, -4647], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6103.2, -4647], b: [-6109.4, -4597], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6109.4, -4597], b: [-6121, -4541], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6121, -4541], b: [-6136, -4513], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6136, -4513], b: [-6154.7, -4407.6], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6154.7, -4407.6], b: [-6180, -4406], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6180, -4406], b: [-6182, -4331], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6182, -4331], b: [-6194, -4330], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6194, -4330], b: [-6196, -4246], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6196, -4246], b: [-6197.6, -4140], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6197.6, -4140], b: [-6199.8, -4112.1], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6202.9, -4047.6], b: [-6203, -4006], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6203, -4006], b: [-6204, -3798], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6204, -3798], b: [-6225, -3768], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6225, -3768], b: [-6250, -3742], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6250, -3742], b: [-6266, -3715], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6266, -3715], b: [-6290, -3707], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6290, -3707], b: [-6330, -3704], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6330, -3704], b: [-6400, -3702], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-6400, -3702], b: [-6427, -3692.2], type: "gyeongbok_wall" }, // [경복궁]
  { a: [-7207, 5548.7], b: [-7177.7, 5554], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-7177.7, 5554], b: [-7148.6, 5562], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-7148.6, 5562], b: [-7119.8, 5570.6], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-7119.8, 5570.6], b: [-7091.5, 5581.3], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-7091.5, 5581.3], b: [-7063.2, 5592.4], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-7063.2, 5592.4], b: [-7034.9, 5603.6], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-7034.9, 5603.6], b: [-7006.6, 5614.7], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-6942.3, 5639.7], b: [-6913.6, 5650.8], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-6913.6, 5650.8], b: [-6884.8, 5662], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-6884.8, 5662], b: [-6856.1, 5673.1], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-6856.1, 5673.1], b: [-6827.4, 5684.2], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-6827.4, 5684.2], b: [-6798.5, 5695.2], type: "apt_sound" }, // 이촌역: 한가람아파트 방음벽
  { a: [-7612, 5541], b: [-7480, 5525], type: "apt_sound" }, // 이촌역: 한강대우아파트 북쪽 방음벽
  { a: [-7480, 5525], b: [-7345, 5521], type: "apt_sound" }, // 이촌역: 한강대우아파트 북쪽 방음벽
  { a: [-7345, 5521], b: [-7318, 5523], type: "apt_sound" }, // 이촌역: 한강대우아파트 북쪽 방음벽
  { a: [-5234, 6122.4], b: [-5143.2, 6140], type: "rail_chain" }, // 서빙고역: 신동아아파트 북쪽 선로 울타리
  { a: [-5143.2, 6140], b: [-5053.3, 6136.2], type: "rail_chain" }, // 서빙고역: 신동아아파트 북쪽 선로 울타리
  { a: [-5053.3, 6136.2], b: [-4963.3, 6132.3], type: "rail_chain" }, // 서빙고역: 신동아아파트 북쪽 선로 울타리
  { a: [-4963.3, 6132.3], b: [-4883.4, 6128.9], type: "rail_chain" }, // 서빙고역: 신동아아파트 북쪽 선로 울타리
  { a: [-4883.4, 6128.9], b: [-4821.5, 6126.2], type: "rail_chain" }, // 서빙고역: 신동아아파트 북쪽 선로 울타리
  { a: [-4821.5, 6126.2], b: [-4793.5, 6124.5], type: "rail_chain" }, // 서빙고역: 자재 마당 앞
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
  { name: "논골 후문길 1", pts: [[118.24,-184.52,-3.69],[116.2,-181,-3.25],[117.6,-173,-3.14],[118.72,-166.72,-3.05],[146.61,-172.26,-3.05],[143.43,-189.06,-2.94]], walls: false },
  { name: "논골 후문길 2", pts: [[143.43,-189.06,-2.94],[146.61,-172.26,-3.05],[153.87,-173.7,-2.74],[150.72,-190.37,-2.51]], walls: false },
  { name: "논골 후문길 3", pts: [[118.72,-166.72,-3.05],[119.2,-164,-2.86],[121.37,-151.35,-1.95],[149.68,-157.44,-1.95],[146.61,-172.26,-3.05]], walls: false },
  { name: "논골 후문길 4", pts: [[146.61,-172.26,-3.05],[149.68,-157.44,-1.95],[156.91,-159,-1.65],[153.87,-173.7,-2.74]], walls: false },
  { name: "논골 후문길 5", pts: [[121.37,-151.35,-1.95],[121.6,-150,-1.86],[124,-138,-1.07],[124.23,-137.02,-1],[152.76,-143.61,-1],[149.68,-157.44,-1.95]], walls: false },
  { name: "논골 후문길 6", pts: [[149.68,-157.44,-1.95],[152.76,-143.61,-1],[159.97,-145.28,-0.38],[156.91,-159,-1.65]], walls: false },
  { name: "논골 후문길 7", pts: [[124.23,-137.02,-1],[126.6,-126.8,-0.4],[128.14,-117.46,0.15],[157.31,-124.85,0.15],[152.76,-143.61,-1]], walls: false },
  { name: "논골 후문길 8", pts: [[152.76,-143.61,-1],[157.31,-124.85,0.15],[164.48,-126.67,1.29],[159.97,-145.28,-0.38]], walls: false },
  { name: "논골 후문길 9", pts: [[128.14,-117.46,0.15],[132.25,-98.89,0.85],[162.01,-107.08,0.85],[157.31,-124.85,0.15]], walls: false },
  { name: "논골 후문길 10", pts: [[157.31,-124.85,0.15],[162.01,-107.08,0.85],[169.14,-109.04,2.3],[164.48,-126.67,1.29]], walls: false },
  { name: "논골 후문길 11", pts: [[132.25,-98.89,0.85],[135.1,-86,1.16],[135.2,-84.26,1.2],[165.93,-93.26,1.2],[162.01,-107.08,0.85]], walls: false },
  { name: "논골 후문길 12", pts: [[162.01,-107.08,0.85],[165.93,-93.26,1.2],[173.03,-95.34,2.47],[169.14,-109.04,2.3]], walls: false },
  { name: "논골 후문길 13", pts: [[135.2,-84.26,1.2],[165.93,-93.26,1.2],[172.8,-94.51,1.2],[159.11,-66.92,1.2],[153.91,-71.76,1.2],[136.52,-80.81,1.2]], walls: false },
  { name: "논골 후문길 14", pts: [[165.93,-93.26,1.2],[173.03,-95.34,2.47],[174.84,-98.63,3.18],[172.8,-94.51,1.2]], walls: false },
  { name: "논골 후문길 15", pts: [[172.8,-94.51,1.2],[188.13,-86.91,5.27],[174.44,-59.31,-3.38],[159.11,-66.92,1.2]], walls: false },
  { name: "논골 후문길 16", pts: [[172.8,-94.51,1.2],[188.13,-86.91,5.27],[191.06,-92.82,7.25],[174.84,-98.63,3.18]], walls: false },
  { name: "논골 후문길 17", pts: [[136.52,-80.81,1.2],[153.91,-71.76,1.2],[146.09,-56.92,-0.3],[128.79,-66.12,-0.3]], walls: false },
  { name: "논골 후문길 18", pts: [[129.78,-84.32,-4.58],[136.52,-80.81,1.2],[128.79,-66.12,-0.3],[122.08,-69.69,-4.72]], walls: false },
  { name: "논골 후문길 19", pts: [[153.91,-71.76,1.2],[156,-59.42,-3.64],[152.8,-53.35,-3.76],[146.09,-56.92,-0.3]], walls: false },
  { name: "논골 후문길 20", pts: [[128.79,-66.12,-0.3],[146.09,-56.92,-0.3],[136.15,-38.56,-2],[119.85,-49.44,-2]], walls: false },
  { name: "논골 후문길 21", pts: [[122.08,-69.69,-4.72],[128.79,-66.12,-0.3],[119.85,-49.44,-2],[113.52,-53.65,-4.82]], walls: false },
  { name: "논골 후문길 22", pts: [[146.09,-56.92,-0.3],[152.8,-53.35,-3.76],[142.48,-34.35,-4],[136.15,-38.56,-2]], walls: false },
  { name: "논골 후문길 23", pts: [[119.85,-49.44,-2],[136.15,-38.56,-2],[129.01,-26.01,-3.5],[111.22,-34.24,-3.5]], walls: false },
  { name: "논골 후문길 24", pts: [[113.52,-53.65,-4.82],[119.85,-49.44,-2],[111.22,-34.24,-3.5],[104.32,-37.44,-4.8]], walls: false },
  { name: "논골 후문길 25", pts: [[136.15,-38.56,-2],[142.48,-34.35,-4],[135.9,-22.82,-4.09],[129.01,-26.01,-3.5]], walls: false },
  { name: "논골 후문길 26", pts: [[111.22,-34.24,-3.5],[129.01,-26.01,-3.5],[125.21,-15.17,-4.26],[106.08,-19.45,-4.58]], walls: false },
  { name: "논골 후문길 27", pts: [[104.32,-37.44,-4.8],[111.22,-34.24,-3.5],[106.08,-19.45,-4.58],[98.67,-21.11,-4.62]], walls: false },
  { name: "논골 후문길 28", pts: [[129.01,-26.01,-3.5],[135.9,-22.82,-4.09],[132.63,-13.51,-4.08],[125.21,-15.17,-4.26]], walls: false },
  { name: "논골 후문길 29", pts: [[159.11,-66.92,1.2],[174.44,-59.31,-3.38],[170.84,-52.06,-3.44],[156,-59.42,-3.64]], walls: false },
  { name: "논골 후문길 30", pts: [[153.91,-71.76,1.2],[159.11,-66.92,1.2],[156,-59.42,-3.64]], walls: false },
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
  { name: "옥수역 동쪽 길·선로 터", pts: [[-326.8, 2003.5, -47], [-263.2, 1927.7, -47], [-137.6, 2062.4, -47], [-229.3, 2116.6, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[-326.8, 2003.5, -47], [-263.2, 1927.7, -47], [-293.9, 1894.8], [-354.3, 1971.7]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[-263.2, 1927.7, -47], [-231, 1899.6, -47], [-90.5, 2027.9, -47], [-137.6, 2062.4, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[-263.2, 1927.7, -47], [-231, 1899.6, -47], [-264.3, 1869.2], [-293.9, 1894.8]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[-231, 1899.6, -47], [-194.9, 1867.7, -47], [-50.2, 1998.4, -47], [-90.5, 2027.9, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[-231, 1899.6, -47], [-194.9, 1867.7, -47], [-228.3, 1837.6], [-264.3, 1869.2]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[-194.9, 1867.7, -47], [-152, 1829, -47], [-26.8, 1984.6, -47], [-50.2, 1998.4, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[-194.9, 1867.7, -47], [-152, 1829, -47], [-180.2, 1794], [-228.3, 1837.6]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[-152, 1829, -47], [-112.4, 1791.8, -47], [5.4, 1968.9, -47], [-26.8, 1984.6, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[-152, 1829, -47], [-112.4, 1791.8, -47], [-137.3, 1754.4], [-180.2, 1794]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[-112.4, 1791.8, -47], [-83.9, 1762.8, -47], [68.4, 1943.6, -47], [5.4, 1968.9, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[-112.4, 1791.8, -47], [-83.9, 1762.8, -47], [-112.9, 1728.4], [-137.3, 1754.4]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[-83.9, 1762.8, -47], [-50.4, 1727.7, -47], [119.2, 1929.2, -47], [68.4, 1943.6, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[-83.9, 1762.8, -47], [-50.4, 1727.7, -47], [-79.3, 1693.3], [-112.9, 1728.4]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[-50.4, 1727.7, -47], [-12.8, 1688.2, -47], [47.4, 1770.8, -47], [119.2, 1929.2, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[-50.4, 1727.7, -47], [-12.8, 1688.2, -47], [-39.4, 1651.8], [-79.3, 1693.3]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[-12.8, 1688.2, -47], [34.7, 1661, -47], [86.6, 1744.8, -47], [47.4, 1770.8, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[-12.8, 1688.2, -47], [34.7, 1661, -47], [11, 1622.7], [-39.4, 1651.8]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[47.4, 1770.8, -47], [86.6, 1744.8, -47], [101.3, 1768.6], [63.9, 1793.4]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[34.7, 1661, -47], [83.7, 1642.1, -47], [176.2, 1808.1, -47], [86.6, 1744.8, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[34.7, 1661, -47], [83.7, 1642.1, -47], [61.8, 1602.8], [11, 1622.7]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[83.7, 1642.1, -47], [132.5, 1625.1, -47], [216.4, 1791.3, -47], [176.2, 1808.1, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[83.7, 1642.1, -47], [132.5, 1625.1, -47], [112.2, 1585], [61.8, 1602.8]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[176.2, 1808.1, -47], [216.4, 1791.3, -47], [230.8, 1819.9, -55], [193.2, 1838.7, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[132.5, 1625.1, -47], [180.9, 1609.1, -47], [262.4, 1786.9, -47], [216.4, 1791.3, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[132.5, 1625.1, -47], [180.9, 1609.1, -47], [162.1, 1568.1], [112.2, 1585]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[216.4, 1791.3, -47], [262.4, 1786.9, -47], [277, 1818.7, -55], [230.8, 1819.9, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[180.9, 1609.1, -47], [230.4, 1591.3, -47], [303.2, 1787.3, -47], [262.4, 1786.9, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[180.9, 1609.1, -47], [230.4, 1591.3, -47], [214.7, 1549.1], [162.1, 1568.1]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[262.4, 1786.9, -47], [303.2, 1787.3, -47], [314.3, 1817.3, -55], [277, 1818.7, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[230.4, 1591.3, -47], [277.8, 1573.8, -47], [349.3, 1792.6, -47], [303.2, 1787.3, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[230.4, 1591.3, -47], [277.8, 1573.8, -47], [263.8, 1531.1], [214.7, 1549.1]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[303.2, 1787.3, -47], [349.3, 1792.6, -47], [359.3, 1823, -55], [314.3, 1817.3, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[277.8, 1573.8, -47], [322.4, 1556.1, -47], [403.5, 1800.2, -47], [349.3, 1792.6, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[277.8, 1573.8, -47], [322.4, 1556.1, -47], [308.2, 1513.4], [263.8, 1531.1]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[349.3, 1792.6, -47], [403.5, 1800.2, -47], [415.4, 1836.2, -55], [359.3, 1823, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[322.4, 1556.1, -47], [364.5, 1538, -47], [460.5, 1792.8, -47], [403.5, 1800.2, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[322.4, 1556.1, -47], [364.5, 1538, -47], [348.7, 1495.9], [308.2, 1513.4]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[403.5, 1800.2, -47], [460.5, 1792.8, -47], [481.3, 1848, -55], [415.4, 1836.2, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[364.5, 1538, -47], [405.6, 1519.7, -47], [503.5, 1745, -47], [460.5, 1792.8, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[364.5, 1538, -47], [405.6, 1519.7, -47], [387.7, 1478.4], [348.7, 1495.9]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[460.5, 1792.8, -47], [503.5, 1745, -47], [534.2, 1815.6, -55], [481.3, 1848, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[405.6, 1519.7, -47], [448.4, 1499.8, -47], [538.6, 1698.8, -47], [503.5, 1745, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[405.6, 1519.7, -47], [448.4, 1499.8, -47], [429.8, 1458.8], [387.7, 1478.4]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[503.5, 1745, -47], [538.6, 1698.8, -47], [571.7, 1771.6, -55], [534.2, 1815.6, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[448.4, 1499.8, -47], [490.5, 1478.6, -47], [577.7, 1663, -47], [538.6, 1698.8, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[448.4, 1499.8, -47], [490.5, 1478.6, -47], [443.5, 1379.1], [429.8, 1458.8]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[538.6, 1698.8, -47], [577.7, 1663, -47], [609.3, 1729.9, -55], [571.7, 1771.6, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[490.5, 1478.6, -47], [532.6, 1457.4, -47], [614.3, 1623.2, -47], [577.7, 1663, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[490.5, 1478.6, -47], [532.6, 1457.4, -47], [484, 1358.7], [443.5, 1379.1]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[577.7, 1663, -47], [614.3, 1623.2, -47], [648.3, 1692.3, -55], [609.3, 1729.9, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[532.6, 1457.4, -47], [575.9, 1438.7, -47], [651.8, 1586.4, -47], [614.3, 1623.2, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[532.6, 1457.4, -47], [575.9, 1438.7, -47], [525.6, 1340.8], [484, 1358.7]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[614.3, 1623.2, -47], [651.8, 1586.4, -47], [687, 1654.9, -55], [648.3, 1692.3, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[575.9, 1438.7, -47], [620.7, 1422.9, -47], [690.5, 1552.5, -47], [651.8, 1586.4, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[575.9, 1438.7, -47], [620.7, 1422.9, -47], [568.6, 1326], [525.6, 1340.8]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[651.8, 1586.4, -47], [690.5, 1552.5, -47], [725.5, 1617.7, -55], [687, 1654.9, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[620.7, 1422.9, -47], [669.3, 1413.3, -47], [730.4, 1521.4, -47], [690.5, 1552.5, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[620.7, 1422.9, -47], [669.3, 1413.3, -47], [615.1, 1317.6], [568.6, 1326]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[690.5, 1552.5, -47], [730.4, 1521.4, -47], [766.8, 1585.8, -55], [725.5, 1617.7, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[669.3, 1413.3, -47], [723.1, 1411.7, -47], [771.8, 1492.1, -47], [730.4, 1521.4, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[669.3, 1413.3, -47], [723.1, 1411.7, -47], [666.1, 1317.6], [615.1, 1317.6]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[730.4, 1521.4, -47], [771.8, 1492.1, -47], [810.2, 1555.4, -55], [766.8, 1585.8, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[723.1, 1411.7, -47], [764.7, 1388.3, -47], [818.9, 1471.4, -47], [771.8, 1492.1, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[723.1, 1411.7, -47], [764.7, 1388.3, -47], [704.6, 1296.2], [666.1, 1317.6]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[771.8, 1492.1, -47], [818.9, 1471.4, -47], [854.4, 1525.9, -55], [810.2, 1555.4, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[764.7, 1388.3, -47], [804.5, 1361.7, -47], [856.4, 1437.6, -47], [818.9, 1471.4, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[764.7, 1388.3, -47], [804.5, 1361.7, -47], [742.3, 1270.9], [704.6, 1296.2]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[818.9, 1471.4, -47], [856.4, 1437.6, -47], [898.2, 1498.7, -55], [854.4, 1525.9, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[804.5, 1361.7, -47], [843.9, 1334.3, -47], [896.9, 1409.5, -47], [856.4, 1437.6, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[804.5, 1361.7, -47], [843.9, 1334.3, -47], [780.5, 1244.4], [742.3, 1270.9]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[856.4, 1437.6, -47], [896.9, 1409.5, -47], [939.6, 1469.9, -55], [898.2, 1498.7, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[843.9, 1334.3, -47], [883.1, 1306.4, -47], [934.3, 1378, -47], [896.9, 1409.5, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[843.9, 1334.3, -47], [883.1, 1306.4, -47], [819, 1217], [780.5, 1244.4]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[896.9, 1409.5, -47], [934.3, 1378, -47], [977.4, 1438.1, -55], [939.6, 1469.9, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[883.1, 1306.4, -47], [922.3, 1278.3, -47], [971.1, 1346.6, -47], [934.3, 1378, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[883.1, 1306.4, -47], [922.3, 1278.3, -47], [858.3, 1188.9], [819, 1217]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[934.3, 1378, -47], [971.1, 1346.6, -47], [1012.4, 1404.4, -55], [977.4, 1438.1, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[922.3, 1278.3, -47], [961.7, 1250.3, -47], [1007.6, 1315.8, -47], [971.1, 1346.6, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[922.3, 1278.3, -47], [961.7, 1250.3, -47], [898.6, 1160.3], [858.3, 1188.9]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[971.1, 1346.6, -47], [1007.6, 1315.8, -47], [1048.4, 1374, -55], [1012.4, 1404.4, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[961.7, 1250.3, -47], [1001.8, 1222.9, -47], [1041.7, 1282.8, -47], [1007.6, 1315.8, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[961.7, 1250.3, -47], [1001.8, 1222.9, -47], [940.8, 1131.3], [898.6, 1160.3]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[1007.6, 1315.8, -47], [1041.7, 1282.8, -47], [1081.1, 1341.9, -55], [1048.4, 1374, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[1001.8, 1222.9, -47], [1043, 1196.6, -47], [1076.3, 1251.3, -47], [1041.7, 1282.8, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[1001.8, 1222.9, -47], [1043, 1196.6, -47], [985.8, 1102.7], [940.8, 1131.3]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[1041.7, 1282.8, -47], [1076.3, 1251.3, -47], [1113.2, 1311.9, -55], [1081.1, 1341.9, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[1043, 1196.6, -47], [1084.7, 1171.9, -47], [1113, 1220.3, -47], [1076.3, 1251.3, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[1043, 1196.6, -47], [1084.7, 1171.9, -47], [1029.3, 1076.9], [985.8, 1102.7]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[1076.3, 1251.3, -47], [1113, 1220.3, -47], [1147.3, 1279, -55], [1113.2, 1311.9, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[1084.7, 1171.9, -47], [1125.9, 1147.5, -47], [1146.8, 1181.5, -47], [1113, 1220.3, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[1084.7, 1171.9, -47], [1125.9, 1147.5, -47], [1068.2, 1053.8], [1029.3, 1076.9]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[1113, 1220.3, -47], [1146.8, 1181.5, -47], [1184.1, 1242, -55], [1147.3, 1279, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[1125.9, 1147.5, -47], [1164.8, 1121.5, -47], [1183.9, 1147.1, -47], [1146.8, 1181.5, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[1125.9, 1147.5, -47], [1164.8, 1121.5, -47], [1099.1, 1033.2], [1068.2, 1053.8]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[1146.8, 1181.5, -47], [1183.9, 1147.1, -47], [1220.9, 1196.9, -55], [1184.1, 1242, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[1164.8, 1121.5, -47], [1201, 1091.8, -47], [1222.3, 1115.8, -47], [1183.9, 1147.1, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[1164.8, 1121.5, -47], [1201, 1091.8, -47], [1128, 1009.6], [1099.1, 1033.2]] },
  { name: "옥수역 동쪽 강비탈", walls: false, pts: [[1183.9, 1147.1, -47], [1222.3, 1115.8, -47], [1257.5, 1155.4, -55], [1220.9, 1196.9, -55]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[1201, 1091.8, -47], [1234.4, 1059.3, -47], [1257.9, 1081, -47], [1222.3, 1115.8, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[1201, 1091.8, -47], [1234.4, 1059.3, -47], [1153.7, 984.6], [1128, 1009.6]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[1234.4, 1059.3, -47], [1262.8, 1023.8, -47], [1289.6, 1041.2, -47], [1257.9, 1081, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[1234.4, 1059.3, -47], [1262.8, 1023.8, -47], [1170.5, 963.9], [1153.7, 984.6]] },
  { name: "옥수역 동쪽 길·선로 터", pts: [[1262.8, 1023.8, -47], [1278.9, 972.2, -46.6], [1326, 998.4, -46.6], [1289.6, 1041.2, -47]] },
  { name: "옥수역 동쪽 산비탈", walls: false, pts: [[1262.8, 1023.8, -47], [1278.9, 972.2, -46.6], [1245, 950], [1170.5, 963.9]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[820.1, 1982.5], [899.5, 2019.8], [899.8, 2184.9], [819.6, 2145.7]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[820.1, 1982.5, -45], [899.5, 2019.8, -45], [899.4, 1989.8], [820.1, 1952.5]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[819.6, 2145.7, -45], [899.8, 2184.9, -45], [899.8, 2214.9], [819.5, 2175.7]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[899.5, 2019.8], [999, 2067.8], [1000.8, 2234.1], [899.8, 2184.9]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[899.5, 2019.8, -45], [999, 2067.8, -45], [998.7, 2037.8], [899.4, 1989.8]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[899.8, 2184.9, -45], [1000.8, 2234.1, -45], [1000.9, 2246.7], [899.8, 2197.5]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[999, 2067.8], [1099.5, 2153.9], [1100.6, 2256.2], [1000.8, 2234.1]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[999, 2067.8, -45], [1099.5, 2153.9, -45], [1099.2, 2123.9], [998.7, 2037.8]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1000.8, 2234.1, -45], [1100.6, 2256.2, -45], [1100.7, 2268.8], [1000.9, 2246.7]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[1099.5, 2153.9], [1250.7, 2221.2], [1249.2, 2335.7], [1100.6, 2256.2]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1099.5, 2153.9, -45], [1250.7, 2221.2, -45], [1251.1, 2191.2], [1099.2, 2123.9]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1100.6, 2256.2, -45], [1249.2, 2335.7, -45], [1248.8, 2365.6], [1100.9, 2286.2]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[1250.7, 2221.2], [1400.2, 2288.1], [1399.8, 2417], [1249.2, 2335.7]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1250.7, 2221.2, -45], [1400.2, 2288.1, -45], [1400.3, 2258.1], [1251.1, 2191.2]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1249.2, 2335.7, -45], [1399.8, 2417, -45], [1399.8, 2447], [1248.8, 2365.6]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[1400.2, 2288.1], [1549.5, 2352.9], [1550.2, 2482.1], [1399.8, 2417]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1400.2, 2288.1, -45], [1549.5, 2352.9, -45], [1549.4, 2322.9], [1400.3, 2258.1]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1399.8, 2417, -45], [1550.2, 2482.1, -45], [1550.2, 2494.7], [1399.8, 2429.6]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[1549.5, 2352.9], [1699.8, 2416], [1700.6, 2527.1], [1550.2, 2482.1]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1549.5, 2352.9, -45], [1699.8, 2416, -45], [1699.6, 2386], [1549.4, 2322.9]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1550.2, 2482.1, -45], [1700.6, 2527.1, -45], [1700.8, 2557.1], [1550.3, 2512.1]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[1699.8, 2416], [1899.6, 2505.8], [1899.9, 2601.9], [1700.6, 2527.1]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1699.8, 2416, -45], [1899.6, 2505.8, -45], [1899.5, 2475.8], [1699.6, 2386]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1700.6, 2527.1, -45], [1899.9, 2601.9, -45], [1900, 2631.9], [1700.8, 2557.1]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[1899.6, 2505.8], [2099.8, 2619.6], [2098.4, 2713.2], [1899.9, 2601.9]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[1899.6, 2505.8, -45], [2099.8, 2619.6, -45], [2100.3, 2589.6], [1899.5, 2475.8]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[2099.8, 2619.6], [2250.4, 2697.6], [2250.9, 2791.3], [2098.4, 2713.2]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[2099.8, 2619.6, -45], [2250.4, 2697.6, -45], [2250.2, 2667.6], [2100.3, 2589.6]] },
  { name: "옥수역 동쪽 강변북로 터", h: -45, pts: [[2250.4, 2697.6], [2399.6, 2765.8], [2399.6, 2857.8], [2250.9, 2791.3]] },
  { name: "옥수역 동쪽 강변북로 비탈", walls: false, pts: [[2250.4, 2697.6, -45], [2399.6, 2765.8, -45], [2399.7, 2735.8], [2250.2, 2667.6]] },
  { name: "옥수역 동쪽 뚝섬로 터", h: -40, pts: [[1424.6, 1753], [1485.1, 1780.7], [1506.2, 1733.2], [1446.8, 1706]] },
  { name: "옥수역 동쪽 뚝섬로 비탈", walls: false, pts: [[1424.6, 1753, -40], [1485.1, 1780.7, -40], [1473, 1808.1], [1411.8, 1780.1]] },
  { name: "옥수역 동쪽 뚝섬로 비탈", walls: false, pts: [[1446.8, 1706, -40], [1506.2, 1733.2, -40], [1518.3, 1705.7], [1459.6, 1678.8]] },
  { name: "옥수역 동쪽 뚝섬로 터", h: -40, pts: [[1485.1, 1780.7], [1546.6, 1806.8], [1566, 1758.5], [1506.2, 1733.2]] },
  { name: "옥수역 동쪽 뚝섬로 비탈", walls: false, pts: [[1485.1, 1780.7, -40], [1546.6, 1806.8, -40], [1535.5, 1834.6], [1473, 1808.1]] },
  { name: "옥수역 동쪽 뚝섬로 비탈", walls: false, pts: [[1506.2, 1733.2, -40], [1566, 1758.5, -40], [1577.1, 1730.7], [1518.3, 1705.7]] },
  { name: "옥수역 동쪽 뚝섬로 터", h: -40, pts: [[1546.6, 1806.8], [1608.8, 1830.5], [1627, 1781.8], [1566, 1758.5]] },
  { name: "옥수역 동쪽 뚝섬로 비탈", walls: false, pts: [[1546.6, 1806.8, -40], [1608.8, 1830.5, -40], [1598.3, 1858.6], [1535.5, 1834.6]] },
  { name: "옥수역 동쪽 뚝섬로 비탈", walls: false, pts: [[1566, 1758.5, -40], [1627, 1781.8, -40], [1637.4, 1753.7], [1577.1, 1730.7]] },
  { name: "옥수역 동쪽 서울숲 사거리 터", h: -40, walls: false, pts: [[1708, 1822], [1701.6, 1846], [1684, 1863.6], [1660, 1870], [1636, 1863.6], [1618.4, 1846], [1612, 1822], [1618.4, 1798], [1636, 1780.4], [1660, 1774], [1684, 1780.4], [1701.6, 1798]] },
  { name: "옥수역 둔치 자전거길", pts: [[-615.6, 2287.1, -47], [-639.3, 2306.6, -47], [-633.2, 2314.4, -47], [-609.1, 2294.6, -47]] },
  { name: "옥수역 둔치 자전거길", pts: [[-639.3, 2306.6, -47], [-668, 2328.3, -49.8], [-662.1, 2336.3, -49.8], [-633.2, 2314.4, -47]] },
  { name: "옥수역 둔치 자전거길", pts: [[-668, 2328.3, -49.8], [-697.4, 2350.6, -52.7], [-691.4, 2358.5, -52.7], [-662.1, 2336.3, -49.8]] },
  { name: "옥수역 둔치 자전거길", pts: [[-697.4, 2350.6, -52.7], [-726.8, 2372.9, -55.5], [-720.7, 2380.7, -55.5], [-691.4, 2358.5, -52.7]] },
  { name: "옥수역 둔치 자전거길", pts: [[-726.8, 2372.9, -55.5], [-765.1, 2403.5, -55.5], [-758.8, 2411.1, -55.5], [-720.7, 2380.7, -55.5]] },
  { name: "옥수역 둔치 자전거길", pts: [[-765.1, 2403.5, -55.5], [-916.8, 2531.3, -55.5], [-909.9, 2538.3, -55.5], [-758.8, 2411.1, -55.5]] },
  { name: "반얀트리 골프연습장 필드", h: 46.2, walls: false, pts: [[-2998.1, 806.4], [-2956.1, 854.7], [-2876.1, 785.1], [-2910.2, 745.9], [-2974.1, 788.2]] },
  { name: "반얀트리 코트", h: 39.7, pts: [[-2899.5, 733.5], [-2814.9, 676.6], [-2779.2, 729.8], [-2863.8, 786.6]] },
  { name: "반얀트리 오아시스", h: 39.7, pts: [[-3052.9, 686.7], [-3050.8, 677], [-3025.9, 659.1], [-2981, 643.5], [-2953.4, 655.6], [-2924, 643.5], [-2894.6, 649.4], [-2870.5, 628.7], [-2839.4, 626.9], [-2792.7, 643.5], [-2803.1, 657], [-2846.3, 663.9], [-2877.4, 694.3], [-2886.9, 685.8], [-2978.2, 765.2], [-2987.8, 760.3], [-3019.3, 724.1], [-3042.5, 709.9]] },
  { name: "반얀트리 카바나 1단", h: 42.1, walls: false, pts: [[-2981.8, 755], [-2975.2, 762.6], [-2887.6, 686.5], [-2894.2, 678.9]] },
  { name: "반얀트리 카바나 2단", h: 44.5, walls: false, pts: [[-2976.7, 763.9], [-2968.2, 773.7], [-2879.1, 696.3], [-2887.6, 686.5]] },
  { name: "반얀트리 페스타 아래 마당", h: 45, walls: false, pts: [[-3045.7, 736.4], [-2990.6, 799.8], [-2967.5, 774.5], [-2987.8, 760.3], [-3019.3, 724.1], [-3030.6, 723.3]] },
  { name: "반얀트리 호텔 마당", h: 49.7, walls: false, pts: [[-3342.1, 742.7], [-3312.7, 697.8], [-3280.9, 681.2], [-3254, 644.2], [-3240.1, 648], [-3110.9, 686], [-3108.2, 713.3], [-3110.2, 732.3], [-3067.4, 742.7], [-3044.1, 735.1], [-2987.5, 797.2], [-2998.1, 806.4], [-2956.1, 854.7], [-2968.2, 865.2], [-3004.5, 833.2], [-3019, 848.1], [-3046.7, 853.9], [-3072.6, 839.4], [-3098.5, 803.2], [-3167.6, 788.3], [-3197, 801.4], [-3202.1, 829.1], [-3214.2, 851.5], [-3236.7, 847], [-3333.4, 815.2], [-3347.2, 782.4]] },
  { name: "하얏트 정원", h: 33, walls: false, pts: [[-3754.2, 2699.3], [-3697.7, 2644.5], [-3642.9, 2603.4], [-3612, 2603.4], [-3596.6, 2615.4], [-3591.5, 2629.1], [-3569.2, 2631.8], [-3549.4, 2641.1], [-3545.2, 2666.8], [-3550.7, 2679.8], [-3577.4, 2700.3], [-3578.8, 2709.9], [-3593.2, 2720.9], [-3613.7, 2718.8], [-3636, 2709.6], [-3658.3, 2694.2], [-3678.8, 2695.9], [-3699.4, 2717.5], [-3713.1, 2718.8], [-3726.8, 2713], [-3745.6, 2731.9], [-3761, 2735.3], [-3764.4, 2728.4]] },
  { name: "하얏트 분수 풀", h: 30, walls: false, pts: [[-3577.4, 2700.3], [-3550.7, 2679.8], [-3547.7, 2685.4], [-3545.7, 2688.5], [-3544.3, 2692.1], [-3543.6, 2695.8], [-3543.6, 2699.5], [-3544.4, 2703.2], [-3545.8, 2706.7], [-3547.8, 2709.9], [-3550.4, 2712.6], [-3553.5, 2714.8], [-3556.9, 2716.4], [-3560.6, 2717.3], [-3564.3, 2717.4], [-3568.1, 2716.9], [-3571.6, 2715.7], [-3574.9, 2713.8], [-3577.7, 2711.3], [-3580.1, 2708.4], [-3581.8, 2705]] },
  { name: "하얏트 테니스장", h: 30, walls: false, pts: [[-3527.1, 2658.6], [-3445.2, 2636.6], [-3432.9, 2689.4], [-3509.6, 2714]] },
  { name: "하얏트 라틴 광장", h: 40.2, walls: false, pts: [[-3733.6, 2373.6], [-3734, 2376.2], [-3735, 2378.6], [-3736.5, 2380.6], [-3738.6, 2382.2], [-3741, 2383.2], [-3743.6, 2383.5], [-3746.1, 2383.2], [-3748.5, 2382.2], [-3750.6, 2380.6], [-3752.2, 2378.6], [-3753.2, 2376.2], [-3753.5, 2373.6], [-3753.2, 2371], [-3752.2, 2368.6], [-3750.6, 2366.6], [-3748.5, 2365], [-3746.1, 2364], [-3743.6, 2363.7], [-3741, 2364], [-3738.6, 2365], [-3736.5, 2366.6], [-3735, 2368.6], [-3734, 2371]] },
  { name: "하얏트 라틴 정자", h: 42.4, walls: false, pts: [[-3745.6, 2410.6], [-3737.7, 2406.5], [-3729.5, 2410.6], [-3728.8, 2418.8], [-3736.4, 2426.3], [-3744.6, 2425]] },
  { name: "하얏트 육교 언덕", h: 51, walls: false, pts: [[-3703.5, 2398.3], [-3699.4, 2394.8], [-3693.9, 2396.9], [-3693.2, 2403.1], [-3698, 2406.5], [-3702.8, 2404.4]] },
  { name: "하얏트 돌마당", h: 31.5, walls: false, pts: [[-3702.8, 2742.8], [-3674.7, 2734.6], [-3665.8, 2754.5], [-3691.8, 2766.8], [-3700.1, 2763.4]] },
  { name: "하얏트 주차장 B", h: 35, walls: false, pts: [[-3595.9, 2522.2], [-3510.3, 2490.7], [-3469.2, 2551], [-3457.9, 2547.6], [-3443.9, 2549.6], [-3449.3, 2577.7], [-3476.7, 2600], [-3521.3, 2613.7], [-3562.4, 2620.9], [-3576.1, 2618.1], [-3597.3, 2592.1], [-3592.5, 2584.6]] },
  { name: "하얏트 주차장 A 입구", h: 38.8, walls: false, pts: [[-3560.3, 2462], [-3548.7, 2481.8], [-3535.7, 2468.8], [-3544.6, 2453.1]] },
  { name: "하얏트 로비 앞마당", h: 44, walls: false, pts: [[-3766.2, 2467.1], [-3748.7, 2454.4], [-3745.6, 2437.3], [-3726.8, 2437.3], [-3646.3, 2415], [-3581.2, 2427.7], [-3544.6, 2488.7], [-3594.9, 2509.9], [-3604.2, 2522.9], [-3604.2, 2589.7], [-3603.5, 2597.6], [-3610.3, 2604.1], [-3613.7, 2603.4], [-3642.9, 2603.4], [-3697.7, 2644.5], [-3754.2, 2699.3], [-3764.4, 2728.4], [-3788.4, 2733.9], [-3827.8, 2691.4], [-3811.7, 2668.1], [-3855.2, 2633.2], [-3840.5, 2605.1], [-3835.7, 2584.6], [-3846, 2562.7], [-3850.1, 2541.8], [-3832.9, 2522.9], [-3812.4, 2499], [-3781.6, 2466.4]] },
  { name: "세빛섬", h: -53.5, pts: [[-4220, 7420], [-4050, 7340], [-3890, 7430], [-3940, 7560], [-4160, 7550]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8800, 3925, -47.5], [-8761.1, 3922.8, -47.5], [-8799.8, 3879.9], [-8843.2, 3882.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8761.1, 3922.8, -47.5], [-8722.2, 3920.6, -47.5], [-8756.4, 3877.4], [-8799.8, 3879.9]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8722.2, 3920.6, -47.5], [-8683.3, 3918.3, -47.5], [-8713.1, 3875], [-8756.4, 3877.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8683.3, 3918.3, -47.5], [-8644.4, 3916.1, -47.5], [-8669.7, 3872.5], [-8713.1, 3875]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8644.4, 3916.1, -47.5], [-8605.6, 3913.9, -47.5], [-8626.3, 3870], [-8669.7, 3872.5]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8605.6, 3913.9, -47.5], [-8566.7, 3911.7, -47.5], [-8583, 3867.5], [-8626.3, 3870]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8566.7, 3911.7, -47.5], [-8527.8, 3909.4, -47.5], [-8539.6, 3865], [-8583, 3867.5]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8527.8, 3909.4, -47.5], [-8488.9, 3907.2, -47.5], [-8496.2, 3862.6], [-8539.6, 3865]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8488.9, 3907.2, -47.5], [-8450, 3905, -47.5], [-8452.9, 3860.1], [-8496.2, 3862.6]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8450, 3905, -47.5], [-8408, 3902, -47.5], [-8410.6, 3857.1], [-8452.9, 3860.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8408, 3902, -47.5], [-8366, 3899, -47.5], [-8368.3, 3854], [-8410.6, 3857.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8366, 3899, -47.5], [-8324, 3896, -47.5], [-8326, 3851], [-8368.3, 3854]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8324, 3896, -47.5], [-8282, 3893, -47.5], [-8283.7, 3848], [-8326, 3851]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8282, 3893, -47.5], [-8240, 3890, -47.5], [-8241.4, 3845], [-8283.7, 3848]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8240, 3890, -47.5], [-8198.9, 3890.3, -47.5], [-8198.2, 3845.3], [-8241.4, 3845]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8198.9, 3890.3, -47.5], [-8157.8, 3890.7, -47.5], [-8154.9, 3845.7], [-8198.2, 3845.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8157.8, 3890.7, -47.5], [-8116.7, 3891, -47.5], [-8111.6, 3846], [-8154.9, 3845.7]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8116.7, 3891, -47.5], [-8075.6, 3891.3, -47.5], [-8068.4, 3846.4], [-8111.6, 3846]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8075.6, 3891.3, -47.5], [-8034.4, 3891.7, -47.5], [-8025.1, 3846.7], [-8068.4, 3846.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8034.4, 3891.7, -47.5], [-7993.3, 3892, -47.5], [-7981.9, 3847.1], [-8025.1, 3846.7]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7993.3, 3892, -47.5], [-7952.2, 3892.3, -47.5], [-7938.6, 3847.4], [-7981.9, 3847.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7952.2, 3892.3, -47.5], [-7911.1, 3892.7, -47.5], [-7895.3, 3847.8], [-7938.6, 3847.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7911.1, 3892.7, -47.5], [-7870, 3893, -47.5], [-7852.1, 3848.1], [-7895.3, 3847.8]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7870, 3893, -47.5], [-7838.7, 3922.3, -47.5], [-7813.5, 3884.3], [-7852.1, 3848.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7838.7, 3922.3, -47.5], [-7807.5, 3951.5, -47.5], [-7774.9, 3920.4], [-7813.5, 3884.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7807.5, 3951.5, -47.5], [-7776.2, 3980.8, -47.5], [-7736.3, 3956.5], [-7774.9, 3920.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7776.2, 3980.8, -47.5], [-7745, 4010, -47.5], [-7697.7, 3992.7], [-7736.3, 3956.5]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7745, 4010, -47.5], [-7750, 4052.5, -47.5], [-7703.4, 4041.3], [-7697.7, 3992.7]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7750, 4052.5, -47.5], [-7755, 4095, -47.5], [-7709.1, 4090], [-7703.4, 4041.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7755, 4095, -47.5], [-7760, 4137.5, -47.5], [-7714.8, 4138.6], [-7709.1, 4090]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7760, 4137.5, -47.5], [-7765, 4180, -47.5], [-7720.5, 4187.2], [-7714.8, 4138.6]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7765, 4180, -47.5], [-7773.3, 4220, -47.5], [-7729.8, 4231.6], [-7720.5, 4187.2]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7773.3, 4220, -47.5], [-7781.7, 4260, -47.5], [-7739, 4275.9], [-7729.8, 4231.6]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7781.7, 4260, -47.5], [-7790, 4300, -47.5], [-7748.3, 4320.3], [-7739, 4275.9]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7790, 4300, -47.5], [-7816.2, 4331.3, -47.5], [-7776.2, 4353.5], [-7748.3, 4320.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7816.2, 4331.3, -47.5], [-7842.5, 4362.5, -47.5], [-7804.2, 4386.8], [-7776.2, 4353.5]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7842.5, 4362.5, -47.5], [-7868.7, 4393.8, -47.5], [-7832.1, 4420.1], [-7804.2, 4386.8]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7868.7, 4393.8, -47.5], [-7895, 4425, -47.5], [-7860.1, 4453.4], [-7832.1, 4420.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7895, 4425, -47.5], [-7922.5, 4460, -47.5], [-7887.8, 4488.7], [-7860.1, 4453.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7922.5, 4460, -47.5], [-7950, 4495, -47.5], [-7915.6, 4524.1], [-7887.8, 4488.7]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7950, 4495, -47.5], [-7977.5, 4530, -47.5], [-7943.4, 4559.4], [-7915.6, 4524.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-7977.5, 4530, -47.5], [-8005, 4565, -47.5], [-7971.1, 4594.7], [-7943.4, 4559.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8005, 4565, -47.5], [-8031.2, 4591.8, -47.5], [-8002.4, 4626.6], [-7971.1, 4594.7]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8031.2, 4591.8, -47.5], [-8057.5, 4618.5, -47.5], [-8033.6, 4658.4], [-8002.4, 4626.6]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8057.5, 4618.5, -47.5], [-8083.7, 4645.3, -47.5], [-8064.8, 4690.2], [-8033.6, 4658.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8083.7, 4645.3, -47.5], [-8110, 4672, -47.5], [-8096.1, 4722], [-8064.8, 4690.2]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8110, 4672, -47.5], [-8145, 4663, -47.5], [-8141.8, 4710.3], [-8096.1, 4722]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8145, 4663, -47.5], [-8180, 4654, -47.5], [-8187.5, 4698.5], [-8141.8, 4710.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8180, 4654, -47.5], [-8215, 4645, -47.5], [-8233.2, 4686.8], [-8187.5, 4698.5]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8215, 4645, -47.5], [-8246.2, 4625, -47.5], [-8258.6, 4670.5], [-8233.2, 4686.8]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8246.2, 4625, -47.5], [-8277.5, 4605, -47.5], [-8284, 4654.3], [-8258.6, 4670.5]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8277.5, 4605, -47.5], [-8308.7, 4585, -47.5], [-8309.4, 4638], [-8284, 4654.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8308.7, 4585, -47.5], [-8340, 4565, -47.5], [-8334.9, 4621.7], [-8309.4, 4638]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8340, 4565, -47.5], [-8369.4, 4592.4, -47.5], [-8364.8, 4649.6], [-8334.9, 4621.7]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8369.4, 4592.4, -47.5], [-8398.9, 4619.9, -47.5], [-8394.8, 4677.6], [-8364.8, 4649.6]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8398.9, 4619.9, -47.5], [-8428.3, 4647.3, -47.5], [-8424.7, 4705.5], [-8394.8, 4677.6]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8428.3, 4647.3, -47.5], [-8457.8, 4674.8, -47.5], [-8454.7, 4733.4], [-8424.7, 4705.5]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8457.8, 4674.8, -47.5], [-8487.2, 4702.2, -47.5], [-8484.6, 4761.3], [-8454.7, 4733.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8487.2, 4702.2, -47.5], [-8516.7, 4729.7, -47.5], [-8514.6, 4789.2], [-8484.6, 4761.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8516.7, 4729.7, -47.5], [-8546.1, 4757.1, -47.5], [-8544.5, 4817.1], [-8514.6, 4789.2]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8546.1, 4757.1, -47.5], [-8575.6, 4784.6, -47.5], [-8574.5, 4845], [-8544.5, 4817.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8575.6, 4784.6, -47.5], [-8605, 4812, -47.5], [-8604.4, 4873], [-8574.5, 4845]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8605, 4812, -47.5], [-8636.2, 4784, -47.5], [-8648, 4833.9], [-8604.4, 4873]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8636.2, 4784, -47.5], [-8667.5, 4756, -47.5], [-8691.6, 4794.9], [-8648, 4833.9]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8667.5, 4756, -47.5], [-8698.7, 4728, -47.5], [-8735.1, 4755.8], [-8691.6, 4794.9]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8698.7, 4728, -47.5], [-8730, 4700, -47.5], [-8778.7, 4716.8], [-8735.1, 4755.8]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8730, 4700, -47.5], [-8723.7, 4665, -47.5], [-8772, 4679.3], [-8778.7, 4716.8]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8723.7, 4665, -47.5], [-8717.5, 4630, -47.5], [-8765.3, 4641.8], [-8772, 4679.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8717.5, 4630, -47.5], [-8711.2, 4595, -47.5], [-8758.6, 4604.3], [-8765.3, 4641.8]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8711.2, 4595, -47.5], [-8705, 4560, -47.5], [-8751.9, 4566.8], [-8758.6, 4604.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8705, 4560, -47.5], [-8722.5, 4525, -47.5], [-8768.6, 4533.4], [-8751.9, 4566.8]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8722.5, 4525, -47.5], [-8740, 4490, -47.5], [-8785.3, 4500.1], [-8768.6, 4533.4]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8740, 4490, -47.5], [-8757.5, 4455, -47.5], [-8802, 4466.7], [-8785.3, 4500.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8757.5, 4455, -47.5], [-8775, 4420, -47.5], [-8818.6, 4433.3], [-8802, 4466.7]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8775, 4420, -47.5], [-8780, 4381.4, -47.5], [-8823.9, 4393.1], [-8818.6, 4433.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8780, 4381.4, -47.5], [-8785, 4342.9, -47.5], [-8829.1, 4352.9], [-8823.9, 4393.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8785, 4342.9, -47.5], [-8790, 4304.3, -47.5], [-8834.3, 4312.7], [-8829.1, 4352.9]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8790, 4304.3, -47.5], [-8795, 4265.7, -47.5], [-8839.5, 4272.5], [-8834.3, 4312.7]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8795, 4265.7, -47.5], [-8800, 4227.1, -47.5], [-8844.7, 4232.3], [-8839.5, 4272.5]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8800, 4227.1, -47.5], [-8805, 4188.6, -47.5], [-8849.9, 4192.1], [-8844.7, 4232.3]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8805, 4188.6, -47.5], [-8810, 4150, -47.5], [-8855.1, 4151.9], [-8849.9, 4192.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8810, 4150, -47.5], [-8808.3, 4112.5, -47.5], [-8853.1, 4107], [-8855.1, 4151.9]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8808.3, 4112.5, -47.5], [-8806.7, 4075, -47.5], [-8851.1, 4062.1], [-8853.1, 4107]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8806.7, 4075, -47.5], [-8805, 4037.5, -47.5], [-8849.1, 4017.2], [-8851.1, 4062.1]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8805, 4037.5, -47.5], [-8803.3, 4000, -47.5], [-8847.1, 3972.2], [-8849.1, 4017.2]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8803.3, 4000, -47.5], [-8801.7, 3962.5, -47.5], [-8845.1, 3927.3], [-8847.1, 3972.2]] },
  { name: "용산역 터 둘레 비탈", walls: false, pts: [[-8801.7, 3962.5, -47.5], [-8800, 3925, -47.5], [-8843.2, 3882.4], [-8845.1, 3927.3]] },
  { name: "용산역 터", h: -47.5, walls: false, pts: [[-8800, 3925], [-8450, 3905], [-8240, 3890], [-7870, 3893], [-7745, 4010], [-7765, 4180], [-7790, 4300], [-7895, 4425], [-8005, 4565], [-8110, 4672], [-8215, 4645], [-8340, 4565], [-8605, 4812], [-8730, 4700], [-8705, 4560], [-8775, 4420], [-8810, 4150]] },
  { name: "용산역 지하차도 동쪽 내리막", pts: [[-7816.4, 4246.3, -47.5], [-7913.4, 4150.3, -57.1], [-7936.6, 4173.7, -57.1], [-7839.6, 4269.7, -47.5]] },
  { name: "용산역 지하차도", pts: [[-7913, 4150.7, -57.1], [-8054, 4000.7, -57.1], [-8078, 4023.3, -57.1], [-7937, 4173.3, -57.1]] },
  { name: "용산역 지하차도 서쪽 내리막", pts: [[-8054.3, 4000.3, -57.1], [-8146.3, 3908.3, -47.5], [-8169.7, 3931.7, -47.5], [-8077.7, 4023.7, -57.1]] },
  { name: "남영역 터", h: -44.2, walls: false, pts: [[-7362, 2235], [-7264, 2235], [-7264, 2725], [-7362, 2725]] },
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6433.2, -4064.4, -24.6], [-6391.8, -4062.5, -24.6], [-6391.2, -4074.4, -24.15], [-6444.6, -4077, -24.1]] }, // [경복궁]
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6391.8, -4062.5, -24.6], [-6350.3, -4060.5, -24.6], [-6337.8, -4071.9, -24.17], [-6391.2, -4074.4, -24.15]] }, // [경복궁]
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6350.3, -4060.5, -24.6], [-6352.2, -4021.2, -24.6], [-6340.2, -4020.6, -24.57], [-6337.8, -4071.9, -24.17]] }, // [경복궁]
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6352.2, -4021.2, -24.6], [-6354.1, -3981.9, -24.6], [-6342.1, -3981.3, -24.74], [-6340.2, -4020.6, -24.57]] }, // [경복궁]
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6354.1, -3981.9, -24.6], [-6356, -3942.6, -24.6], [-6344.6, -3930, -25.1], [-6342.1, -3981.3, -24.74]] }, // [경복궁]
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6356, -3942.6, -24.6], [-6397.4, -3944.6, -24.6], [-6398, -3932.6, -25.08], [-6344.6, -3930, -25.1]] }, // [경복궁]
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6397.4, -3944.6, -24.6], [-6438.9, -3946.6, -24.6], [-6451.5, -3935.2, -25], [-6398, -3932.6, -25.08]] }, // [경복궁]
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6438.9, -3946.6, -24.6], [-6437, -3985.9, -24.6], [-6449, -3986.4, -24.71], [-6451.5, -3935.2, -25]] }, // [경복궁]
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6437, -3985.9, -24.6], [-6435.1, -4025.2, -24.6], [-6447.1, -4025.7, -24.53], [-6449, -3986.4, -24.71]] }, // [경복궁]
  { name: "경복궁 계조당 터 둘레 비탈", walls: false, pts: [[-6435.1, -4025.2, -24.6], [-6433.2, -4064.4, -24.6], [-6444.6, -4077, -24.1], [-6447.1, -4025.7, -24.53]] }, // [경복궁]
  { name: "경복궁 계조당 터", h: -24.6, pts: [[-6433.2, -4064.4], [-6350.3, -4060.5], [-6356, -3942.6], [-6438.9, -3946.6]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6556.1, -5028.4, -12.1], [-6518.8, -5026.7, -12.1], [-6518.3, -5038.6, -9.49], [-6567.5, -5041, -8.97]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6518.8, -5026.7, -12.1], [-6481.5, -5024.9, -12.1], [-6481, -5036.9, -9.85], [-6518.3, -5038.6, -9.49]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6481.5, -5024.9, -12.1], [-6444.3, -5023.1, -12.1], [-6431.7, -5034.5, -9.96], [-6481, -5036.9, -9.85]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6444.3, -5023.1, -12.1], [-6446.2, -4981.8, -12.1], [-6434.3, -4981.2, -11.96], [-6431.7, -5034.5, -9.96]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6446.2, -4981.8, -12.1], [-6448.2, -4940.5, -12.1], [-6436.2, -4939.9, -13.58], [-6434.3, -4981.2, -11.96]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6448.2, -4940.5, -12.1], [-6450.2, -4899.2, -12.1], [-6438.8, -4886.7, -15.02], [-6436.2, -4939.9, -13.58]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6450.2, -4899.2, -12.1], [-6487.5, -4901, -12.1], [-6488.1, -4889, -14.35], [-6438.8, -4886.7, -15.02]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6487.5, -4901, -12.1], [-6524.8, -4902.8, -12.1], [-6525.4, -4890.8, -13.89], [-6488.1, -4889, -14.35]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6524.8, -4902.8, -12.1], [-6562.1, -4904.6, -12.1], [-6574.6, -4893.2, -13.14], [-6525.4, -4890.8, -13.89]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6562.1, -4904.6, -12.1], [-6560.1, -4945.9, -12.1], [-6572.1, -4946.5, -11.77], [-6574.6, -4893.2, -13.14]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6560.1, -4945.9, -12.1], [-6558.1, -4987.2, -12.1], [-6570.1, -4987.7, -10.67], [-6572.1, -4946.5, -11.77]] }, // [경복궁]
  { name: "경복궁 건청궁 터 둘레 비탈", walls: false, pts: [[-6558.1, -4987.2, -12.1], [-6556.1, -5028.4, -12.1], [-6567.5, -5041, -8.97], [-6570.1, -4987.7, -10.67]] }, // [경복궁]
  { name: "경복궁 건청궁 터", h: -12.1, pts: [[-6556.1, -5028.4], [-6444.3, -5023.1], [-6450.2, -4899.2], [-6562.1, -4904.6]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6691.1, -5032.9, -10.5], [-6659.4, -5031.4, -10.5], [-6658.9, -5043.4, -9.1], [-6702.5, -5045.5, -9.53]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6659.4, -5031.4, -10.5], [-6627.8, -5029.9, -10.5], [-6627.2, -5041.9, -8.88], [-6658.9, -5043.4, -9.1]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6627.8, -5029.9, -10.5], [-6596.2, -5028.4, -10.5], [-6583.6, -5039.8, -8.91], [-6627.2, -5041.9, -8.88]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6596.2, -5028.4, -10.5], [-6597.7, -4997.1, -10.5], [-6585.7, -4996.5, -10.3], [-6583.6, -5039.8, -8.91]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6597.7, -4997.1, -10.5], [-6599.2, -4965.8, -10.5], [-6587.2, -4965.2, -11.11], [-6585.7, -4996.5, -10.3]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6599.2, -4965.8, -10.5], [-6600.7, -4934.5, -10.5], [-6589.3, -4921.9, -12.27], [-6587.2, -4965.2, -11.11]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6600.7, -4934.5, -10.5], [-6632.3, -4936, -10.5], [-6632.9, -4924, -11.88], [-6589.3, -4921.9, -12.27]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6632.3, -4936, -10.5], [-6663.9, -4937.5, -10.5], [-6664.5, -4925.5, -11.76], [-6632.9, -4924, -11.88]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6663.9, -4937.5, -10.5], [-6695.6, -4939, -10.5], [-6708.1, -4927.6, -11.88], [-6664.5, -4925.5, -11.76]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6695.6, -4939, -10.5], [-6694.1, -4970.3, -10.5], [-6706.1, -4970.9, -10.95], [-6708.1, -4927.6, -11.88]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6694.1, -4970.3, -10.5], [-6692.6, -5001.6, -10.5], [-6704.6, -5002.2, -10.53], [-6706.1, -4970.9, -10.95]] }, // [경복궁]
  { name: "경복궁 집옥재 터 둘레 비탈", walls: false, pts: [[-6692.6, -5001.6, -10.5], [-6691.1, -5032.9, -10.5], [-6702.5, -5045.5, -9.53], [-6704.6, -5002.2, -10.53]] }, // [경복궁]
  { name: "경복궁 집옥재 터", h: -10.5, pts: [[-6691.1, -5032.9], [-6596.2, -5028.4], [-6600.7, -4934.5], [-6695.6, -4939]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6958.4, -4866.6, -17.6], [-6925.6, -4881, -17.6], [-6929.6, -4892.4, -16.36], [-6970.7, -4874.2, -16.43]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6925.6, -4881, -17.6], [-6894.2, -4889.5, -17.6], [-6897.3, -4901.1, -16.16], [-6929.6, -4892.4, -16.36]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6894.2, -4889.5, -17.6], [-6862.7, -4898, -17.6], [-6867.9, -4909, -16.12], [-6897.3, -4901.1, -16.16]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6862.7, -4898, -17.6], [-6830.6, -4920.5, -17.6], [-6837.5, -4930.3, -15.09], [-6867.9, -4909, -16.12]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6830.6, -4920.5, -17.6], [-6798.5, -4943, -17.6], [-6790.4, -4963.3, -13.23], [-6837.5, -4930.3, -15.09]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6798.5, -4943, -17.6], [-6790.9, -4905.9, -17.6], [-6779.2, -4908.3, -14.17], [-6790.4, -4963.3, -13.23]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6790.9, -4905.9, -17.6], [-6783.4, -4868.8, -17.6], [-6771.6, -4871.2, -15.03], [-6779.2, -4908.3, -14.17]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6783.4, -4868.8, -17.6], [-6775.8, -4831.8, -17.6], [-6762.4, -4826, -16.61], [-6771.6, -4871.2, -15.03]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6775.8, -4831.8, -17.6], [-6802.6, -4815, -17.6], [-6796.3, -4804.8, -18.14], [-6762.4, -4826, -16.61]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6802.6, -4815, -17.6], [-6829.5, -4798.3, -17.6], [-6815.9, -4792.6, -18.66], [-6796.3, -4804.8, -18.14]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6829.5, -4798.3, -17.6], [-6821.2, -4761.9, -17.6], [-6806.7, -4751.9, -19.4], [-6815.9, -4792.6, -18.66]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6821.2, -4761.9, -17.6], [-6849.5, -4757.7, -17.6], [-6847.7, -4745.8, -19.89], [-6806.7, -4751.9, -19.4]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6849.5, -4757.7, -17.6], [-6877.7, -4753.6, -17.6], [-6877.1, -4741.5, -19.9], [-6847.7, -4745.8, -19.89]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6877.7, -4753.6, -17.6], [-6915.6, -4755.4, -17.6], [-6916.2, -4743.4, -19.36], [-6877.1, -4741.5, -19.9]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6915.6, -4755.4, -17.6], [-6953.6, -4757.2, -17.6], [-6965.1, -4745.7, -18.88], [-6916.2, -4743.4, -19.36]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6953.6, -4757.2, -17.6], [-6955.2, -4793.7, -17.6], [-6967.2, -4793.1, -18.14], [-6965.1, -4745.7, -18.88]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6955.2, -4793.7, -17.6], [-6956.8, -4830.1, -17.6], [-6968.8, -4829.6, -17.26], [-6967.2, -4793.1, -18.14]] }, // [경복궁]
  { name: "경복궁 태원전 터 둘레 비탈", walls: false, pts: [[-6956.8, -4830.1, -17.6], [-6958.4, -4866.6, -17.6], [-6970.7, -4874.2, -16.43], [-6968.8, -4829.6, -17.26]] }, // [경복궁]
  { name: "경복궁 태원전 터", h: -17.6, pts: [[-6958.4, -4866.6], [-6925.6, -4881], [-6862.7, -4898], [-6798.5, -4943], [-6775.8, -4831.8], [-6829.5, -4798.3], [-6821.2, -4761.9], [-6877.7, -4753.6], [-6953.6, -4757.2]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6593.9, -4720.9, -17.5], [-6561.3, -4719.3, -17.5], [-6560.7, -4731.3, -16.63], [-6605.3, -4733.5, -16.89]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6561.3, -4719.3, -17.5], [-6528.7, -4717.8, -17.5], [-6528.1, -4729.8, -16.65], [-6560.7, -4731.3, -16.63]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6528.7, -4717.8, -17.5], [-6496, -4716.2, -17.5], [-6483.5, -4727.6, -16.96], [-6528.1, -4729.8, -16.65]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6496, -4716.2, -17.5], [-6497.9, -4677.2, -17.5], [-6485.9, -4676.7, -18.04], [-6483.5, -4727.6, -16.96]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6497.9, -4677.2, -17.5], [-6499.8, -4638.3, -17.5], [-6488.4, -4625.7, -18.79], [-6485.9, -4676.7, -18.04]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6499.8, -4638.3, -17.5], [-6532.4, -4639.9, -17.5], [-6533, -4627.9, -18.48], [-6488.4, -4625.7, -18.79]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6532.4, -4639.9, -17.5], [-6565, -4641.4, -17.5], [-6565.6, -4629.4, -18.22], [-6533, -4627.9, -18.48]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6565, -4641.4, -17.5], [-6597.7, -4643, -17.5], [-6610.2, -4631.6, -17.94], [-6565.6, -4629.4, -18.22]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6597.7, -4643, -17.5], [-6595.8, -4682, -17.5], [-6607.8, -4682.5, -17.26], [-6610.2, -4631.6, -17.94]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터 둘레 비탈", walls: false, pts: [[-6595.8, -4682, -17.5], [-6593.9, -4720.9, -17.5], [-6605.3, -4733.5, -16.89], [-6607.8, -4682.5, -17.26]] }, // [경복궁]
  { name: "경복궁 함화당·집경당 터", h: -17.5, pts: [[-6593.9, -4720.9], [-6496, -4716.2], [-6499.8, -4638.3], [-6597.7, -4643]] }, // [경복궁]
  { name: "경복궁 장고 터 둘레 비탈", walls: false, pts: [[-6672.1, -4740.7, -17.4], [-6629.4, -4753.6, -17.4], [-6620.5, -4768.9, -16.37], [-6686.3, -4748.9, -17.82]] }, // [경복궁]
  { name: "경복궁 장고 터 둘레 비탈", walls: false, pts: [[-6629.4, -4753.6, -17.4], [-6621.1, -4717.2, -17.4], [-6609.4, -4719.9, -16.98], [-6620.5, -4768.9, -16.37]] }, // [경복궁]
  { name: "경복궁 장고 터 둘레 비탈", walls: false, pts: [[-6621.1, -4717.2, -17.4], [-6612.9, -4680.8, -17.4], [-6598.9, -4673.3, -17.38], [-6609.4, -4719.9, -16.98]] }, // [경복궁]
  { name: "경복궁 장고 터 둘레 비탈", walls: false, pts: [[-6612.9, -4680.8, -17.4], [-6654.7, -4664.8, -17.4], [-6663.3, -4648.6, -17.77], [-6598.9, -4673.3, -17.38]] }, // [경복궁]
  { name: "경복궁 장고 터 둘레 비탈", walls: false, pts: [[-6654.7, -4664.8, -17.4], [-6663.4, -4702.7, -17.4], [-6675.1, -4700, -17.73], [-6663.3, -4648.6, -17.77]] }, // [경복궁]
  { name: "경복궁 장고 터 둘레 비탈", walls: false, pts: [[-6663.4, -4702.7, -17.4], [-6672.1, -4740.7, -17.4], [-6686.3, -4748.9, -17.82], [-6675.1, -4700, -17.73]] }, // [경복궁]
  { name: "경복궁 장고 터", h: -17.4, pts: [[-6672.1, -4740.7], [-6629.4, -4753.6], [-6612.9, -4680.8], [-6654.7, -4664.8]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6493.4, -4730.1, -18.1], [-6461.9, -4728.6, -18.1], [-6461.3, -4740.6, -16.92], [-6504.8, -4742.7, -16.52]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6461.9, -4728.6, -18.1], [-6430.4, -4727.1, -18.1], [-6417.9, -4738.5, -17.1], [-6461.3, -4740.6, -16.92]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6430.4, -4727.1, -18.1], [-6431.9, -4697.1, -18.1], [-6419.9, -4696.5, -18.01], [-6417.9, -4738.5, -17.1]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6431.9, -4697.1, -18.1], [-6433.3, -4667.1, -18.1], [-6421.3, -4666.6, -18.59], [-6419.9, -4696.5, -18.01]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6433.3, -4667.1, -18.1], [-6434.8, -4637.2, -18.1], [-6423.3, -4624.6, -19], [-6421.3, -4666.6, -18.59]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6434.8, -4637.2, -18.1], [-6466.2, -4638.7, -18.1], [-6466.8, -4626.7, -18.93], [-6423.3, -4624.6, -19]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6466.2, -4638.7, -18.1], [-6497.7, -4640.2, -18.1], [-6510.2, -4628.8, -18.57], [-6466.8, -4626.7, -18.93]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6497.7, -4640.2, -18.1], [-6496.2, -4670.2, -18.1], [-6508.2, -4670.7, -17.97], [-6510.2, -4628.8, -18.57]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6496.2, -4670.2, -18.1], [-6494.8, -4700.1, -18.1], [-6506.8, -4700.7, -17.34], [-6508.2, -4670.7, -17.97]] }, // [경복궁]
  { name: "경복궁 영훈당 터 둘레 비탈", walls: false, pts: [[-6494.8, -4700.1, -18.1], [-6493.4, -4730.1, -18.1], [-6504.8, -4742.7, -16.52], [-6506.8, -4700.7, -17.34]] }, // [경복궁]
  { name: "경복궁 영훈당 터", h: -18.1, pts: [[-6493.4, -4730.1], [-6430.4, -4727.1], [-6434.8, -4637.2], [-6497.7, -4640.2]] }, // [경복궁]
  { name: "경복궁 제수합 터 둘레 비탈", walls: false, pts: [[-6319.6, -4534.5, -19.1], [-6279.6, -4532.6, -19.1], [-6267, -4544, -18.89], [-6331, -4547.1, -19.31]] }, // [경복궁]
  { name: "경복궁 제수합 터 둘레 비탈", walls: false, pts: [[-6279.6, -4532.6, -19.1], [-6280.7, -4510.6, -19.1], [-6269.2, -4498.1, -19.12], [-6267, -4544, -18.89]] }, // [경복궁]
  { name: "경복궁 제수합 터 둘레 비탈", walls: false, pts: [[-6280.7, -4510.6, -19.1], [-6320.6, -4512.6, -19.1], [-6333.2, -4501.1, -19.43], [-6269.2, -4498.1, -19.12]] }, // [경복궁]
  { name: "경복궁 제수합 터 둘레 비탈", walls: false, pts: [[-6320.6, -4512.6, -19.1], [-6319.6, -4534.5, -19.1], [-6331, -4547.1, -19.31], [-6333.2, -4501.1, -19.43]] }, // [경복궁]
  { name: "경복궁 제수합 터", h: -19.1, pts: [[-6319.6, -4534.5], [-6279.6, -4532.6], [-6280.7, -4510.6], [-6320.6, -4512.6]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6882, -3871.7, -24.9], [-6850.6, -3871.6, -24.9], [-6850.5, -3887.6, -24.27], [-6897.2, -3887.8, -24.25]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6850.6, -3871.6, -24.9], [-6819.3, -3871.4, -24.9], [-6819.2, -3887.4, -24.28], [-6850.5, -3887.6, -24.27]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6819.3, -3871.4, -24.9], [-6787.9, -3871.2, -24.9], [-6794.4, -3887.3, -24.28], [-6819.2, -3887.4, -24.28]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6787.9, -3871.2, -24.9], [-6775.3, -3883.6, -24.9], [-6781.5, -3900, -24.17], [-6794.4, -3887.3, -24.28]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6775.3, -3883.6, -24.9], [-6750.3, -3882.4, -24.9], [-6749.6, -3898.4, -24.19], [-6781.5, -3900, -24.17]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6750.3, -3882.4, -24.9], [-6725.4, -3881.2, -24.9], [-6708.6, -3896.5, -24.25], [-6749.6, -3898.4, -24.19]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6725.4, -3881.2, -24.9], [-6727.2, -3842.3, -24.9], [-6710.5, -3857.5, -24.57], [-6708.6, -3896.5, -24.25]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6727.2, -3842.3, -24.9], [-6699.3, -3840.9, -24.9], [-6682.5, -3856.2, -24.71], [-6710.5, -3857.5, -24.57]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6699.3, -3840.9, -24.9], [-6700.5, -3815, -24.9], [-6684.5, -3814.2, -25.06], [-6682.5, -3856.2, -24.71]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6700.5, -3815, -24.9], [-6701.8, -3789, -24.9], [-6686.5, -3772.3, -25.36], [-6684.5, -3814.2, -25.06]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6701.8, -3789, -24.9], [-6729.7, -3790.4, -24.9], [-6714.5, -3773.6, -25.29], [-6686.5, -3772.3, -25.36]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6729.7, -3790.4, -24.9], [-6731.1, -3762.4, -24.9], [-6715.3, -3756.4, -25.42], [-6714.5, -3773.6, -25.29]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6731.1, -3762.4, -24.9], [-6748.1, -3741.2, -24.9], [-6740.7, -3724.8, -25.57], [-6715.3, -3756.4, -25.42]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6748.1, -3741.2, -24.9], [-6775.1, -3742.5, -24.9], [-6775.8, -3726.5, -25.56], [-6740.7, -3724.8, -25.57]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6775.1, -3742.5, -24.9], [-6802, -3743.8, -24.9], [-6786.8, -3727, -25.56], [-6775.8, -3726.5, -25.56]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6802, -3743.8, -24.9], [-6802.8, -3727.8, -24.9], [-6787.6, -3711, -25.63], [-6786.8, -3727, -25.56]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6802.8, -3727.8, -24.9], [-6834.8, -3729.3, -24.9], [-6835.5, -3713.3, -25.62], [-6787.6, -3711, -25.63]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6834.8, -3729.3, -24.9], [-6866.7, -3730.9, -24.9], [-6872.7, -3715.1, -25.51], [-6835.5, -3713.3, -25.62]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6866.7, -3730.9, -24.9], [-6887.9, -3747.9, -24.9], [-6904.3, -3740.5, -25.12], [-6872.7, -3715.1, -25.51]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6887.9, -3747.9, -24.9], [-6886, -3789.2, -24.9], [-6901.9, -3789.9, -24.8], [-6904.3, -3740.5, -25.12]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6886, -3789.2, -24.9], [-6884, -3830.5, -24.9], [-6900, -3831.2, -24.58], [-6901.9, -3789.9, -24.8]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관 둘레 비탈", walls: false, pts: [[-6884, -3830.5, -24.9], [-6882, -3871.7, -24.9], [-6897.2, -3887.8, -24.25], [-6900, -3831.2, -24.58]] }, // [경복궁]
  { name: "경복궁 국립고궁박물관", h: -24.9, pts: [[-6882, -3871.7], [-6787.9, -3871.2], [-6775.3, -3883.6], [-6725.4, -3881.2], [-6727.2, -3842.3], [-6699.3, -3840.9], [-6701.8, -3789], [-6729.7, -3790.4], [-6731.1, -3762.4], [-6748.1, -3741.2], [-6802, -3743.8], [-6802.8, -3727.8], [-6866.7, -3730.9], [-6887.9, -3747.9]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6324.8, -4801.1, -17.6], [-6293.8, -4799.6, -17.6], [-6293, -4815.6, -13.87], [-6340, -4817.8, -14.65]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6293.8, -4799.6, -17.6], [-6262.8, -4798.1, -17.6], [-6246.1, -4813.3, -12.55], [-6293, -4815.6, -13.87]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6262.8, -4798.1, -17.6], [-6264, -4773.1, -17.6], [-6247.3, -4788.4, -13.33], [-6246.1, -4813.3, -12.55]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6264, -4773.1, -17.6], [-6230.1, -4771.5, -17.6], [-6213.3, -4786.7, -12.68], [-6247.3, -4788.4, -13.33]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6230.1, -4771.5, -17.6], [-6231.3, -4745.5, -17.6], [-6214.6, -4760.8, -13.72], [-6213.3, -4786.7, -12.68]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6231.3, -4745.5, -17.6], [-6189.9, -4743.5, -17.6], [-6189.1, -4759.5, -13.22], [-6214.6, -4760.8, -13.72]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6189.9, -4743.5, -17.6], [-6148.4, -4741.6, -17.6], [-6131.7, -4756.8, -12.89], [-6189.1, -4759.5, -13.22]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6148.4, -4741.6, -17.6], [-6149.9, -4711.6, -17.6], [-6133.1, -4726.8, -14.11], [-6131.7, -4756.8, -12.89]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6149.9, -4711.6, -17.6], [-6114.9, -4709.9, -17.6], [-6098.2, -4725.1, -14.47], [-6133.1, -4726.8, -14.11]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6114.9, -4709.9, -17.6], [-6116.6, -4674.5, -17.6], [-6100.6, -4673.7, -16.51], [-6098.2, -4725.1, -14.47]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6116.6, -4674.5, -17.6], [-6118.3, -4639, -17.6], [-6103, -4624.5, -17.85], [-6100.6, -4673.7, -16.51]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6118.3, -4639, -17.6], [-6150.5, -4635.5, -17.6], [-6134.2, -4621.2, -17.83], [-6103, -4624.5, -17.85]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6150.5, -4635.5, -17.6], [-6149.9, -4607.5, -17.6], [-6133.8, -4605.2, -18.23], [-6134.2, -4621.2, -17.83]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6149.9, -4607.5, -17.6], [-6159.3, -4577.9, -17.6], [-6145.1, -4569.7, -18.37], [-6133.8, -4605.2, -18.23]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6159.3, -4577.9, -17.6], [-6178.3, -4556.8, -17.6], [-6169.1, -4543.1, -18.29], [-6145.1, -4569.7, -18.37]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6178.3, -4556.8, -17.6], [-6213, -4544.4, -17.6], [-6210.6, -4528.3, -18.6], [-6169.1, -4543.1, -18.29]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6213, -4544.4, -17.6], [-6256.9, -4546.5, -17.6], [-6257.7, -4530.6, -18.85], [-6210.6, -4528.3, -18.6]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6256.9, -4546.5, -17.6], [-6300.9, -4548.6, -17.6], [-6301.6, -4532.7, -19.05], [-6257.7, -4530.6, -18.85]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6300.9, -4548.6, -17.6], [-6344.8, -4550.8, -17.6], [-6361.6, -4535.5, -19.55], [-6301.6, -4532.7, -19.05]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6344.8, -4550.8, -17.6], [-6342.9, -4589.4, -17.6], [-6358.9, -4590.1, -19.31], [-6361.6, -4535.5, -19.55]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6342.9, -4589.4, -17.6], [-6341.1, -4628, -17.6], [-6357.1, -4628.8, -18.83], [-6358.9, -4590.1, -19.31]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6341.1, -4628, -17.6], [-6339.2, -4666.6, -17.6], [-6354.6, -4679.9, -17.97], [-6357.1, -4628.8, -18.83]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6339.2, -4666.6, -17.6], [-6331.1, -4668.2, -17.6], [-6346.5, -4681.5, -17.87], [-6354.6, -4679.9, -17.97]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6331.1, -4668.2, -17.6], [-6329, -4712.5, -17.6], [-6345, -4713.3, -17.25], [-6346.5, -4681.5, -17.87]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6329, -4712.5, -17.6], [-6326.9, -4756.8, -17.6], [-6342.9, -4757.6, -16.26], [-6345, -4713.3, -17.25]] }, // [경복궁]
  { name: "경복궁 국립민속박물관 둘레 비탈", walls: false, pts: [[-6326.9, -4756.8, -17.6], [-6324.8, -4801.1, -17.6], [-6340, -4817.8, -14.65], [-6342.9, -4757.6, -16.26]] }, // [경복궁]
  { name: "경복궁 국립민속박물관", h: -17.6, pts: [[-6324.8, -4801.1], [-6262.8, -4798.1], [-6264, -4773.1], [-6230.1, -4771.5], [-6231.3, -4745.5], [-6148.4, -4741.6], [-6149.9, -4711.6], [-6114.9, -4709.9], [-6118.3, -4639], [-6150.5, -4635.5], [-6149.9, -4607.5], [-6159.3, -4577.9], [-6178.3, -4556.8], [-6213, -4544.4], [-6344.8, -4550.8], [-6339.2, -4666.6], [-6331.1, -4668.2]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6308.3, -4018.4, -24.9], [-6273.3, -4016.7, -24.9], [-6272.9, -4026.7, -24.43], [-6317.8, -4028.9, -24.53]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6273.3, -4016.7, -24.9], [-6238.4, -4015, -24.9], [-6237.9, -4025, -24.29], [-6272.9, -4026.7, -24.43]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6238.4, -4015, -24.9], [-6203.4, -4013.4, -24.9], [-6193, -4022.9, -24.29], [-6237.9, -4025, -24.29]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6203.4, -4013.4, -24.9], [-6205.5, -3969.1, -24.9], [-6195.6, -3968.6, -24.65], [-6193, -4022.9, -24.29]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6205.5, -3969.1, -24.9], [-6207.7, -3924.8, -24.9], [-6197.7, -3924.3, -24.86], [-6195.6, -3968.6, -24.65]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6207.7, -3924.8, -24.9], [-6209.8, -3880.5, -24.9], [-6200.2, -3871, -25.11], [-6197.7, -3924.3, -24.86]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6209.8, -3880.5, -24.9], [-6238.9, -3878.9, -24.9], [-6234.1, -3869.2, -25.25], [-6200.2, -3871, -25.11]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6238.9, -3878.9, -24.9], [-6249.5, -3866.4, -24.9], [-6239.9, -3862.3, -25.28], [-6234.1, -3869.2, -25.25]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6249.5, -3866.4, -24.9], [-6253, -3835.5, -24.9], [-6242.3, -3841.2, -25.37], [-6239.9, -3862.3, -25.28]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6253, -3835.5, -24.9], [-6227.6, -3822.3, -24.9], [-6217.3, -3828.2, -25.38], [-6242.3, -3841.2, -25.37]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6227.6, -3822.3, -24.9], [-6228.2, -3810.3, -24.9], [-6218.7, -3799.8, -25.51], [-6217.3, -3828.2, -25.38]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6228.2, -3810.3, -24.9], [-6259.2, -3811.8, -24.9], [-6259.6, -3801.8, -25.54], [-6218.7, -3799.8, -25.51]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6259.2, -3811.8, -24.9], [-6290.1, -3813.3, -24.9], [-6297.8, -3803.6, -25.54], [-6259.6, -3801.8, -25.54]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6290.1, -3813.3, -24.9], [-6298.7, -3843.7, -24.9], [-6308.5, -3841.7, -25.41], [-6297.8, -3803.6, -25.54]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6298.7, -3843.7, -24.9], [-6303.9, -3880, -24.9], [-6313.7, -3877.7, -25.28], [-6308.5, -3841.7, -25.41]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6303.9, -3880, -24.9], [-6313.6, -3908.5, -24.9], [-6323.7, -3907.1, -25.17], [-6313.7, -3877.7, -25.28]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6313.6, -3908.5, -24.9], [-6311.8, -3945.1, -24.9], [-6321.8, -3945.6, -24.96], [-6323.7, -3907.1, -25.17]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6311.8, -3945.1, -24.9], [-6310.1, -3981.8, -24.9], [-6320, -3982.2, -24.73], [-6321.8, -3945.6, -24.96]] }, // [경복궁]
  { name: "경복궁 주차장 둘레 비탈", walls: false, pts: [[-6310.1, -3981.8, -24.9], [-6308.3, -4018.4, -24.9], [-6317.8, -4028.9, -24.53], [-6320, -3982.2, -24.73]] }, // [경복궁]
  { name: "경복궁 주차장", h: -24.9, pts: [[-6308.3, -4018.4], [-6203.4, -4013.4], [-6209.8, -3880.5], [-6238.9, -3878.9], [-6249.5, -3866.4], [-6253, -3835.5], [-6227.6, -3822.3], [-6228.2, -3810.3], [-6290.1, -3813.3], [-6298.7, -3843.7], [-6303.9, -3880], [-6313.6, -3908.5]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6428.7, -4155.3, -23.06], [-6426.9, -4192.3, -23.06], [-6440.9, -4193, -23.43], [-6442.7, -4156, -23.67]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6426.9, -4192.3, -23.06], [-6425.1, -4229.2, -23.06], [-6439.1, -4229.9, -23.1], [-6440.9, -4193, -23.43]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6425.1, -4229.2, -23.06], [-6423.3, -4266.2, -23.06], [-6436.7, -4280.9, -22.64], [-6439.1, -4229.9, -23.1]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6423.3, -4266.2, -23.06], [-6381.8, -4264.2, -23.06], [-6381.1, -4278.2, -22.28], [-6436.7, -4280.9, -22.64]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6381.8, -4264.2, -23.06], [-6340.2, -4262.2, -23.06], [-6339.6, -4276.2, -22.13], [-6381.1, -4278.2, -22.28]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6340.2, -4262.2, -23.06], [-6298.7, -4260.2, -23.06], [-6284, -4273.5, -22.09], [-6339.6, -4276.2, -22.13]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6298.7, -4260.2, -23.06], [-6300.5, -4223.3, -23.06], [-6286.5, -4222.6, -22.9], [-6284, -4273.5, -22.09]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6300.5, -4223.3, -23.06], [-6302.2, -4186.3, -23.06], [-6288.3, -4185.6, -23.39], [-6286.5, -4222.6, -22.9]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6302.2, -4186.3, -23.06], [-6304, -4149.3, -23.06], [-6290, -4148.7, -23.67], [-6288.3, -4185.6, -23.39]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6304, -4149.3, -23.06], [-6305.6, -4116.9, -23.51], [-6291.6, -4116.2, -23.82], [-6290, -4148.7, -23.67]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6305.6, -4116.9, -23.51], [-6307.1, -4084.4, -23.96], [-6293.8, -4069.8, -24.19], [-6291.6, -4116.2, -23.82]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6307.1, -4084.4, -23.96], [-6348.7, -4086.4, -23.96], [-6349.4, -4072.4, -24.17], [-6293.8, -4069.8, -24.19]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6348.7, -4086.4, -23.96], [-6390.2, -4088.4, -23.96], [-6390.9, -4074.4, -24.15], [-6349.4, -4072.4, -24.17]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6390.2, -4088.4, -23.96], [-6431.8, -4090.4, -23.96], [-6446.4, -4077.1, -24.09], [-6390.9, -4074.4, -24.15]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6431.8, -4090.4, -23.96], [-6430.2, -4122.9, -23.51], [-6444.2, -4123.5, -23.82], [-6446.4, -4077.1, -24.09]] }, // [경복궁]
  { name: "경복궁 동궁 둘레 비탈", walls: false, pts: [[-6430.2, -4122.9, -23.51], [-6428.7, -4155.3, -23.06], [-6442.7, -4156, -23.67], [-6444.2, -4123.5, -23.82]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6426.2, -4283.4, -21.96], [-6424.9, -4310.3, -21.96], [-6438.9, -4311, -22.4], [-6440.9, -4270, -22.77]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6424.9, -4310.3, -21.96], [-6423.6, -4337.3, -21.96], [-6436.9, -4352, -21.87], [-6438.9, -4311, -22.4]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6423.6, -4337.3, -21.96], [-6384.8, -4335.4, -21.96], [-6384.2, -4349.4, -21.43], [-6436.9, -4352, -21.87]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6384.8, -4335.4, -21.96], [-6346.1, -4333.6, -21.96], [-6345.4, -4347.6, -21.22], [-6384.2, -4349.4, -21.43]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6346.1, -4333.6, -21.96], [-6307.3, -4331.7, -21.96], [-6292.6, -4345, -21.03], [-6345.4, -4347.6, -21.22]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6307.3, -4331.7, -21.96], [-6308.6, -4304.7, -21.96], [-6294.6, -4304.1, -21.61], [-6292.6, -4345, -21.03]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6308.6, -4304.7, -21.96], [-6309.9, -4277.8, -21.96], [-6296.5, -4263.1, -22.32], [-6294.6, -4304.1, -21.61]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6309.9, -4277.8, -21.96], [-6348.6, -4279.6, -21.96], [-6349.3, -4265.6, -22.31], [-6296.5, -4263.1, -22.32]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6348.6, -4279.6, -21.96], [-6387.4, -4281.5, -21.96], [-6388.1, -4267.5, -22.45], [-6349.3, -4265.6, -22.31]] }, // [경복궁]
  { name: "경복궁 소주방 둘레 비탈", walls: false, pts: [[-6387.4, -4281.5, -21.96], [-6426.2, -4283.4, -21.96], [-6440.9, -4270, -22.77], [-6388.1, -4267.5, -22.45]] }, // [경복궁]
  { name: "경복궁 생물방 둘레 비탈", walls: false, pts: [[-6381.1, -4336.3, -21.16], [-6379, -4381.2, -21.16], [-6392.3, -4395.9, -20.9], [-6395.8, -4322.9, -21.88]] }, // [경복궁]
  { name: "경복궁 생물방 둘레 비탈", walls: false, pts: [[-6379, -4381.2, -21.16], [-6342, -4379.4, -21.16], [-6341.3, -4393.4, -20.61], [-6392.3, -4395.9, -20.9]] }, // [경복궁]
  { name: "경복궁 생물방 둘레 비탈", walls: false, pts: [[-6342, -4379.4, -21.16], [-6305.1, -4377.7, -21.16], [-6290.4, -4391, -20.38], [-6341.3, -4393.4, -20.61]] }, // [경복궁]
  { name: "경복궁 생물방 둘레 비탈", walls: false, pts: [[-6305.1, -4377.7, -21.16], [-6307.2, -4332.7, -21.16], [-6293.9, -4318, -21.39], [-6290.4, -4391, -20.38]] }, // [경복궁]
  { name: "경복궁 생물방 둘레 비탈", walls: false, pts: [[-6307.2, -4332.7, -21.16], [-6344.2, -4334.5, -21.16], [-6344.8, -4320.5, -21.57], [-6293.9, -4318, -21.39]] }, // [경복궁]
  { name: "경복궁 생물방 둘레 비탈", walls: false, pts: [[-6344.2, -4334.5, -21.16], [-6381.1, -4336.3, -21.16], [-6395.8, -4322.9, -21.88], [-6344.8, -4320.5, -21.57]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6415.6, -4410, -20.16], [-6413.5, -4453.9, -20.16], [-6427.5, -4454.6, -20.47], [-6430.3, -4396.7, -21.22]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6413.5, -4453.9, -20.16], [-6411.4, -4497.9, -20.16], [-6424.7, -4512.5, -19.98], [-6427.5, -4454.6, -20.47]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6411.4, -4497.9, -20.16], [-6380.8, -4496.4, -20.16], [-6380.1, -4510.4, -19.79], [-6424.7, -4512.5, -19.98]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6380.8, -4496.4, -20.16], [-6350.2, -4495, -20.16], [-6349.5, -4508.9, -19.53], [-6380.1, -4510.4, -19.79]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6350.2, -4495, -20.16], [-6319.5, -4493.5, -20.16], [-6304.9, -4506.8, -19.2], [-6349.5, -4508.9, -19.53]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6319.5, -4493.5, -20.16], [-6321.6, -4449.5, -20.16], [-6307.6, -4448.9, -19.74], [-6304.9, -4506.8, -19.2]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6321.6, -4449.5, -20.16], [-6323.7, -4405.6, -20.16], [-6310.4, -4390.9, -20.5], [-6307.6, -4448.9, -19.74]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6323.7, -4405.6, -20.16], [-6354.4, -4407.1, -20.16], [-6355, -4393.1, -20.67], [-6310.4, -4390.9, -20.5]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6354.4, -4407.1, -20.16], [-6385, -4408.5, -20.16], [-6385.7, -4394.5, -20.86], [-6355, -4393.1, -20.67]] }, // [경복궁]
  { name: "경복궁 자경전 둘레 비탈", walls: false, pts: [[-6385, -4408.5, -20.16], [-6415.6, -4410, -20.16], [-6430.3, -4396.7, -21.22], [-6385.7, -4394.5, -20.86]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6628.8, -3641.3, -26.26], [-6627.6, -3665.3, -26.26], [-6649.6, -3666.4, -26.13], [-6651.9, -3618.1, -26.33]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6627.6, -3665.3, -26.26], [-6626.5, -3689.3, -26.26], [-6649.5, -3668.4, -26.12], [-6649.6, -3666.4, -26.13]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6626.5, -3689.3, -26.26], [-6643.4, -3690.1, -26.26], [-6666.5, -3669.2, -26.04], [-6649.5, -3668.4, -26.12]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6643.4, -3690.1, -26.26], [-6642.4, -3712.1, -26.26], [-6664.4, -3713.1, -25.72], [-6666.5, -3669.2, -26.04]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6642.4, -3712.1, -26.26], [-6640.5, -3752.3, -25.88], [-6662.4, -3753.3, -25.45], [-6664.4, -3713.1, -25.72]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6640.5, -3752.3, -25.88], [-6638.5, -3792.5, -25.51], [-6660.5, -3793.5, -25.27], [-6662.4, -3753.3, -25.45]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6638.5, -3792.5, -25.51], [-6636.6, -3832.7, -25.13], [-6658.6, -3833.7, -25], [-6660.5, -3793.5, -25.27]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6636.6, -3832.7, -25.13], [-6634.7, -3872.9, -24.76], [-6656.6, -3873.9, -24.66], [-6658.6, -3833.7, -25]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6634.7, -3872.9, -24.76], [-6632.9, -3908.8, -24.71], [-6654.9, -3909.9, -24.41], [-6656.6, -3873.9, -24.66]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6632.9, -3908.8, -24.71], [-6631.2, -3944.8, -24.66], [-6653.2, -3945.9, -24.27], [-6654.9, -3909.9, -24.41]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6631.2, -3944.8, -24.66], [-6629.5, -3980.8, -24.61], [-6651.5, -3981.8, -24.12], [-6653.2, -3945.9, -24.27]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6629.5, -3980.8, -24.61], [-6627.7, -4016.7, -24.56], [-6648.7, -4039.7, -23.87], [-6651.5, -3981.8, -24.12]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6627.7, -4016.7, -24.56], [-6619.8, -4016.3, -24.26], [-6640.7, -4039.4, -23.88], [-6648.7, -4039.7, -23.87]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6619.8, -4016.3, -24.26], [-6617.8, -4058.1, -24.26], [-6639.7, -4059.1, -23.79], [-6640.7, -4039.4, -23.88]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6617.8, -4058.1, -24.26], [-6615.7, -4099.8, -24.26], [-6637.7, -4100.9, -23.61], [-6639.7, -4059.1, -23.79]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6615.7, -4099.8, -24.26], [-6613.7, -4141.6, -24.26], [-6635.7, -4142.6, -23.6], [-6637.7, -4100.9, -23.61]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6613.7, -4141.6, -24.26], [-6611.7, -4183.3, -24.26], [-6633.7, -4184.4, -23.65], [-6635.7, -4142.6, -23.6]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6611.7, -4183.3, -24.26], [-6609.7, -4225.1, -24.26], [-6630.7, -4248.1, -23.95], [-6633.7, -4184.4, -23.65]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6609.7, -4225.1, -24.26], [-6603.7, -4224.8, -23.96], [-6624.7, -4247.8, -23.95], [-6630.7, -4248.1, -23.95]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6603.7, -4224.8, -23.96], [-6602.4, -4252.3, -23.81], [-6624.4, -4253.3, -24], [-6624.7, -4247.8, -23.95]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6602.4, -4252.3, -23.81], [-6601.1, -4279.7, -23.66], [-6623.1, -4280.8, -24.24], [-6624.4, -4253.3, -24]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6601.1, -4279.7, -23.66], [-6599.2, -4319.2, -23.66], [-6621.2, -4320.3, -24.46], [-6623.1, -4280.8, -24.24]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6599.2, -4319.2, -23.66], [-6597.3, -4358.7, -23.66], [-6620.3, -4337.7, -24.3], [-6621.2, -4320.3, -24.46]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6597.3, -4358.7, -23.66], [-6604.3, -4359, -23.26], [-6627.3, -4338.1, -24.28], [-6620.3, -4337.7, -24.3]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6604.3, -4359, -23.26], [-6602.7, -4392.4, -23.26], [-6624.7, -4393.5, -23.39], [-6627.3, -4338.1, -24.28]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6602.7, -4392.4, -23.26], [-6601.1, -4425.9, -23.26], [-6622, -4448.9, -21.89], [-6624.7, -4393.5, -23.39]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6601.1, -4425.9, -23.26], [-6563.6, -4424.1, -23.26], [-6562.6, -4446.1, -21.85], [-6622, -4448.9, -21.89]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6563.6, -4424.1, -23.26], [-6526.2, -4422.3, -23.26], [-6525.1, -4444.3, -21.58], [-6562.6, -4446.1, -21.85]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6526.2, -4422.3, -23.26], [-6488.7, -4420.5, -23.26], [-6487.7, -4442.5, -21.26], [-6525.1, -4444.3, -21.58]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6488.7, -4420.5, -23.26], [-6451.3, -4418.7, -23.26], [-6428.2, -4439.6, -20.64], [-6487.7, -4442.5, -21.26]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6451.3, -4418.7, -23.26], [-6452.9, -4385.3, -23.26], [-6430.9, -4384.2, -21.39], [-6428.2, -4439.6, -20.64]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6452.9, -4385.3, -23.26], [-6454.5, -4351.8, -23.26], [-6431.4, -4372.7, -21.54], [-6430.9, -4384.2, -21.39]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6454.5, -4351.8, -23.26], [-6425.5, -4350.4, -23.66], [-6402.5, -4371.3, -21.3], [-6431.4, -4372.7, -21.54]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6425.5, -4350.4, -23.66], [-6427.6, -4305.8, -23.76], [-6405.7, -4304.7, -22.17], [-6402.5, -4371.3, -21.3]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6427.6, -4305.8, -23.76], [-6429.8, -4261.2, -23.86], [-6407.8, -4260.1, -22.63], [-6405.7, -4304.7, -22.17]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6429.8, -4261.2, -23.86], [-6431.9, -4216.6, -23.96], [-6408.9, -4237.5, -22.91], [-6407.8, -4260.1, -22.63]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6431.9, -4216.6, -23.96], [-6425.9, -4216.3, -24.26], [-6402.9, -4237.2, -22.88], [-6408.9, -4237.5, -22.91]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6425.9, -4216.3, -24.26], [-6427.9, -4174.5, -24.26], [-6406, -4173.5, -23.57], [-6402.9, -4237.2, -22.88]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6427.9, -4174.5, -24.26], [-6430, -4132.8, -24.26], [-6408, -4131.7, -23.78], [-6406, -4173.5, -23.57]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6430, -4132.8, -24.26], [-6432, -4091, -24.26], [-6410, -4090, -24.02], [-6408, -4131.7, -23.78]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6432, -4091, -24.26], [-6434, -4049.3, -24.26], [-6412, -4048.2, -24.38], [-6410, -4090, -24.02]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6434, -4049.3, -24.26], [-6436, -4007.5, -24.26], [-6412.9, -4028.4, -24.53], [-6412, -4048.2, -24.38]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6436, -4007.5, -24.26], [-6430, -4007.2, -24.56], [-6406.9, -4028.1, -24.53], [-6412.9, -4028.4, -24.53]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6430, -4007.2, -24.56], [-6431.7, -3971.3, -24.61], [-6409.7, -3970.2, -24.78], [-6406.9, -4028.1, -24.53]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6431.7, -3971.3, -24.61], [-6433.4, -3935.3, -24.66], [-6411.5, -3934.2, -25.06], [-6409.7, -3970.2, -24.78]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6433.4, -3935.3, -24.66], [-6435.2, -3899.3, -24.71], [-6413.2, -3898.3, -25.38], [-6411.5, -3934.2, -25.06]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6435.2, -3899.3, -24.71], [-6436.9, -3863.4, -24.76], [-6414.9, -3862.3, -25.71], [-6413.2, -3898.3, -25.38]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6436.9, -3863.4, -24.76], [-6438.8, -3823.2, -25.13], [-6416.8, -3822.1, -25.97], [-6414.9, -3862.3, -25.71]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6438.8, -3823.2, -25.13], [-6440.7, -3783, -25.51], [-6418.8, -3781.9, -26.32], [-6416.8, -3822.1, -25.97]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6440.7, -3783, -25.51], [-6442.7, -3742.8, -25.88], [-6420.7, -3741.7, -26.64], [-6418.8, -3781.9, -26.32]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6442.7, -3742.8, -25.88], [-6444.6, -3702.6, -26.26], [-6422.6, -3701.5, -26.82], [-6420.7, -3741.7, -26.64]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6444.6, -3702.6, -26.26], [-6445.7, -3680.6, -26.26], [-6424.7, -3657.6, -27.02], [-6422.6, -3701.5, -26.82]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6445.7, -3680.6, -26.26], [-6464.6, -3681.5, -26.26], [-6443.7, -3658.5, -27.07], [-6424.7, -3657.6, -27.02]] }, // [경복궁]
  { name: "경복궁 마당 둘레 비탈", walls: false, pts: [[-6464.6, -3681.5, -26.26], [-6466.2, -3650, -26.26], [-6445.1, -3629.1, -27.21], [-6443.7, -3658.5, -27.07]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6815.3, -4467.6, -23.16], [-6770.7, -4465.9, -23.16], [-6770.1, -4483.9, -20.46], [-6832.6, -4486.2, -20.12]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6770.7, -4465.9, -23.16], [-6726.2, -4464.3, -23.16], [-6725.5, -4482.3, -20.79], [-6770.1, -4483.9, -20.46]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6726.2, -4464.3, -23.16], [-6681.6, -4462.7, -23.16], [-6680.9, -4480.7, -20.93], [-6725.5, -4482.3, -20.79]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6681.6, -4462.7, -23.16], [-6637, -4461, -23.16], [-6636.4, -4479, -21.16], [-6680.9, -4480.7, -20.93]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6637, -4461, -23.16], [-6592.5, -4459.4, -23.16], [-6573.6, -4476.7, -21.24], [-6636.4, -4479, -21.16]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6601.9, -4262.5, -23.16], [-6646, -4264.2, -23.16], [-6646.7, -4246.2, -23.94], [-6584.8, -4243.8, -23.92]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6646, -4264.2, -23.16], [-6690.2, -4265.9, -23.16], [-6690.9, -4247.9, -23.95], [-6646.7, -4246.2, -23.94]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6690.2, -4265.9, -23.16], [-6734.3, -4267.6, -23.16], [-6735, -4249.6, -23.77], [-6690.9, -4247.9, -23.95]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6734.3, -4267.6, -23.16], [-6778.4, -4269.3, -23.16], [-6779.1, -4251.3, -23.39], [-6735, -4249.6, -23.77]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6778.4, -4269.3, -23.16], [-6822.5, -4271, -23.16], [-6841.2, -4253.7, -22.86], [-6779.1, -4251.3, -23.39]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6822.5, -4271, -23.16], [-6821.1, -4310.3, -23.16], [-6839.1, -4311, -22.87], [-6841.2, -4253.7, -22.86]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6821.1, -4310.3, -23.16], [-6819.6, -4349.6, -23.16], [-6837.6, -4350.3, -22.4], [-6839.1, -4311, -22.87]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6819.6, -4349.6, -23.16], [-6818.2, -4388.9, -23.16], [-6836.2, -4389.6, -21.84], [-6837.6, -4350.3, -22.4]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6818.2, -4388.9, -23.16], [-6816.7, -4428.3, -23.16], [-6834.7, -4428.9, -21], [-6836.2, -4389.6, -21.84]] }, // [경복궁]
  { name: "경복궁 경회지 둘레 비탈", walls: false, pts: [[-6816.7, -4428.3, -23.16], [-6815.3, -4467.6, -23.16], [-6832.6, -4486.2, -20.12], [-6834.7, -4428.9, -21]] }, // [경복궁]
  { name: "경복궁 경회지 둑", h: -23.156, pts: [[-6815.3, -4467.6], [-6592.5, -4459.4], [-6601.9, -4262.5], [-6822.5, -4271]] }, // [경복궁]
  { name: "경복궁 광화문 앞", h: -26.256, pts: [[-6642.4, -3712.1], [-6444.6, -3702.6], [-6445.7, -3680.6], [-6464.6, -3681.5], [-6466.2, -3650], [-6475.5, -3644], [-6484.8, -3637.4], [-6494.2, -3629.9], [-6503.6, -3621.8], [-6513, -3613.2], [-6522.4, -3603.7], [-6531.6, -3599.6], [-6540.6, -3601.1], [-6549.5, -3602.5], [-6558.4, -3604.9], [-6567.3, -3607.3], [-6576.2, -3610.8], [-6585, -3614.2], [-6593.8, -3618.1], [-6602.7, -3621.6], [-6611.4, -3628], [-6620.1, -3634.9], [-6628.8, -3641.3], [-6626.5, -3689.3], [-6643.4, -3690.1]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6628.8, -3641.3, -26.26], [-6620.1, -3634.9, -26.26], [-6620.4, -3627.9, -26.42], [-6629.1, -3634.8, -26.35]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6620.1, -3634.9, -26.26], [-6611.4, -3628, -26.26], [-6611.7, -3620.5, -26.49], [-6620.4, -3627.9, -26.42]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6611.4, -3628, -26.26], [-6602.7, -3621.6, -26.26], [-6603.1, -3612.6, -26.56], [-6611.7, -3620.5, -26.49]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6602.7, -3621.6, -26.26], [-6593.8, -3618.1, -26.26], [-6594.5, -3604.6, -26.61], [-6603.1, -3612.6, -26.56]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6593.8, -3618.1, -26.26], [-6585, -3614.2, -26.26], [-6585.7, -3600.7, -26.67], [-6594.5, -3604.6, -26.61]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6585, -3614.2, -26.26], [-6576.2, -3610.8, -26.26], [-6576.8, -3597.8, -26.76], [-6585.7, -3600.7, -26.67]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6576.2, -3610.8, -26.26], [-6567.3, -3607.3, -26.26], [-6567.9, -3594.9, -26.84], [-6576.8, -3597.8, -26.76]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6567.3, -3607.3, -26.26], [-6558.4, -3604.9, -26.26], [-6559.1, -3591.9, -26.93], [-6567.9, -3594.9, -26.84]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6558.4, -3604.9, -26.26], [-6549.5, -3602.5, -26.26], [-6550.1, -3590, -27.02], [-6559.1, -3591.9, -26.93]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6549.5, -3602.5, -26.26], [-6540.6, -3601.1, -26.26], [-6541.2, -3588.1, -27.1], [-6550.1, -3590, -27.02]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6540.6, -3601.1, -26.26], [-6531.6, -3599.6, -26.26], [-6532.3, -3586.6, -27.18], [-6541.2, -3588.1, -27.1]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6531.6, -3599.6, -26.26], [-6522.4, -3603.7, -26.26], [-6523.3, -3585.7, -27.22], [-6532.3, -3586.6, -27.18]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6522.4, -3603.7, -26.26], [-6513, -3613.2, -26.26], [-6513.9, -3594.8, -27.26], [-6523.3, -3585.7, -27.22]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6513, -3613.2, -26.26], [-6503.6, -3621.8, -26.26], [-6504.4, -3604.3, -27.28], [-6513.9, -3594.8, -27.26]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6503.6, -3621.8, -26.26], [-6494.2, -3629.9, -26.26], [-6495, -3612.9, -27.27], [-6504.4, -3604.3, -27.28]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6494.2, -3629.9, -26.26], [-6484.8, -3637.4, -26.26], [-6485.6, -3620.9, -27.24], [-6495, -3612.9, -27.27]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6484.8, -3637.4, -26.26], [-6475.5, -3644, -26.26], [-6476.2, -3628, -27.21], [-6485.6, -3620.9, -27.24]] }, // [경복궁]
  { name: "경복궁 광화문 앞 비탈", walls: false, pts: [[-6475.5, -3644, -26.26], [-6466.2, -3650, -26.26], [-6466.9, -3634.6, -27.18], [-6476.2, -3628, -27.21]] }, // [경복궁]
  { name: "경복궁 광화문 안마당", pts: [[-6634.7, -3872.9, -24.76], [-6436.9, -3863.4, -24.76], [-6444.6, -3702.6, -26.26], [-6642.4, -3712.1, -26.26]] }, // [경복궁]
  { name: "경복궁 흥례문 마당", h: -24.556, pts: [[-6627.7, -4016.7], [-6430, -4007.2], [-6436.9, -3863.4], [-6634.7, -3872.9]] }, // [경복궁]
  { name: "경복궁 근정전 마당", h: -24.256, pts: [[-6609.7, -4225.1], [-6425.9, -4216.3], [-6436, -4007.5], [-6619.8, -4016.3]] }, // [경복궁]
  { name: "경복궁 사정전 마당", h: -23.956, pts: [[-6601.1, -4279.7], [-6429.3, -4271.5], [-6431.9, -4216.6], [-6603.7, -4224.8]] }, // [경복궁]
  { name: "경복궁 강녕전 마당", h: -23.656, pts: [[-6597.3, -4358.7], [-6425.5, -4350.4], [-6429.3, -4271.5], [-6601.1, -4279.7]] }, // [경복궁]
  { name: "경복궁 교태전 마당", h: -23.256, pts: [[-6601.1, -4425.9], [-6451.3, -4418.7], [-6454.5, -4351.8], [-6604.3, -4359]] }, // [경복궁]
  { name: "경복궁 동궁 남쪽", pts: [[-6428.7, -4155.3, -23.06], [-6304, -4149.3, -23.06], [-6307.1, -4084.4, -23.96], [-6431.8, -4090.4, -23.96]] }, // [경복궁]
  { name: "경복궁 동궁", h: -23.056, pts: [[-6423.3, -4266.2], [-6298.7, -4260.2], [-6304, -4149.3], [-6428.7, -4155.3]] }, // [경복궁]
  { name: "경복궁 소주방", h: -21.956, pts: [[-6423.6, -4337.3], [-6307.3, -4331.7], [-6309.9, -4277.8], [-6426.2, -4283.4]] }, // [경복궁]
  { name: "경복궁 생물방", h: -21.156, pts: [[-6379, -4381.2], [-6305.1, -4377.7], [-6307.2, -4332.7], [-6381.1, -4336.3]] }, // [경복궁]
  { name: "경복궁 자경전", h: -20.156, pts: [[-6411.4, -4497.9], [-6319.5, -4493.5], [-6323.7, -4405.6], [-6415.6, -4410]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6565, -4570.6, -20.26], [-6533.7, -4570.8, -20.26], [-6533.8, -4584.8, -19.12], [-6579.1, -4584.5, -18.92]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6533.7, -4570.8, -20.26], [-6502.4, -4571, -20.26], [-6502.5, -4585, -19.18], [-6533.8, -4584.8, -19.12]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6502.4, -4571, -20.26], [-6471, -4571.2, -20.26], [-6457.1, -4585.3, -19.36], [-6502.5, -4585, -19.18]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6471, -4571.2, -20.26], [-6470.8, -4537.9, -20.26], [-6456.8, -4538, -19.82], [-6457.1, -4585.3, -19.36]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6470.8, -4537.9, -20.26], [-6470.6, -4504.5, -20.26], [-6456.6, -4504.6, -20.24], [-6456.8, -4538, -19.82]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6470.6, -4504.5, -20.26], [-6470.4, -4471.2, -20.26], [-6456.3, -4457.3, -20.69], [-6456.6, -4504.6, -20.24]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6470.4, -4471.2, -20.26], [-6501.8, -4471, -20.26], [-6501.7, -4457, -21.08], [-6456.3, -4457.3, -20.69]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6501.8, -4471, -20.26], [-6533.1, -4470.8, -20.26], [-6533, -4456.8, -21.33], [-6501.7, -4457, -21.08]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6533.1, -4470.8, -20.26], [-6564.4, -4470.6, -20.26], [-6578.3, -4456.5, -21.7], [-6533, -4456.8, -21.33]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6564.4, -4470.6, -20.26], [-6564.6, -4504, -20.26], [-6578.6, -4503.9, -20.67], [-6578.3, -4456.5, -21.7]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6564.6, -4504, -20.26], [-6564.8, -4537.3, -20.26], [-6578.8, -4537.2, -19.95], [-6578.6, -4503.9, -20.67]] }, // [경복궁]
  { name: "경복궁 흥복전 둘레 비탈", walls: false, pts: [[-6564.8, -4537.3, -20.26], [-6565, -4570.6, -20.26], [-6579.1, -4584.5, -18.92], [-6578.8, -4537.2, -19.95]] }, // [경복궁]
  { name: "경복궁 흥복전 마당", h: -20.256, pts: [[-6565, -4570.6], [-6471, -4571.2], [-6470.4, -4471.2], [-6564.4, -4470.6]] }, // [경복궁]
  { name: "경복궁 연못 경회지 물", h: -25.756, pts: [[-6807, -4458.7], [-6611.1, -4451.6], [-6617.8, -4271.8], [-6813.6, -4279.3]] }, // [경복궁]
  { name: "경복궁 연못 경회루 섬", h: -22.856, pts: [[-6687.9, -4407.4], [-6627.9, -4404.6], [-6632, -4319.3], [-6692, -4322.2]] }, // [경복궁]
  { name: "경복궁 금천", h: -28.556, pts: [[-6637.6, -3945.1], [-6429.5, -3935.1], [-6430.2, -3922.1], [-6638.2, -3932.1]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6584.4, -4872, -15.56], [-6582.3, -4881.3, -15.56], [-6605, -4898.1, -12.82], [-6610.5, -4874.6, -13.44]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6582.3, -4881.3, -15.56], [-6572.3, -4887.2, -15.56], [-6578.4, -4913.8, -12.55], [-6605, -4898.1, -12.82]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6572.3, -4887.2, -15.56], [-6538.2, -4884.3, -15.56], [-6536, -4910.2, -13.33], [-6578.4, -4913.8, -12.55]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6538.2, -4884.3, -15.56], [-6504.1, -4881.5, -15.56], [-6502.5, -4907.5, -13.8], [-6536, -4910.2, -13.33]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6504.1, -4881.5, -15.56], [-6487, -4880.8, -15.56], [-6481.8, -4906.6, -14], [-6502.5, -4907.5, -13.8]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6487, -4880.8, -15.56], [-6471.4, -4875, -15.56], [-6456.4, -4897.1, -14.55], [-6481.8, -4906.6, -14]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6471.4, -4875, -15.56], [-6459.6, -4862, -15.56], [-6436.7, -4875.4, -15.25], [-6456.4, -4897.1, -14.55]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6459.6, -4862, -15.56], [-6454.2, -4845.7, -15.56], [-6429, -4852.4, -15.44], [-6436.7, -4875.4, -15.25]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6454.2, -4845.7, -15.56], [-6447, -4809.8, -15.56], [-6421.5, -4814.9, -15.87], [-6429, -4852.4, -15.44]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6447, -4809.8, -15.56], [-6439.8, -4773.8, -15.56], [-6412.8, -4771.4, -16.49], [-6421.5, -4814.9, -15.87]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6439.8, -4773.8, -15.56], [-6444.6, -4761.8, -15.56], [-6423.6, -4744.5, -16.98], [-6412.8, -4771.4, -16.49]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6444.6, -4761.8, -15.56], [-6455.2, -4754.9, -15.56], [-6445.7, -4730, -17.23], [-6423.6, -4744.5, -16.98]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6455.2, -4754.9, -15.56], [-6490.8, -4749.6, -15.56], [-6487, -4723.9, -17.01], [-6445.7, -4730, -17.23]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6490.8, -4749.6, -15.56], [-6526.4, -4744.2, -15.56], [-6522.6, -4718.5, -16.82], [-6487, -4723.9, -17.01]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6526.4, -4744.2, -15.56], [-6562.1, -4738.9, -15.56], [-6566.1, -4712, -16.88], [-6522.6, -4718.5, -16.82]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6562.1, -4738.9, -15.56], [-6573.1, -4744.2, -15.56], [-6590.8, -4723.8, -16.76], [-6566.1, -4712, -16.88]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6573.1, -4744.2, -15.56], [-6580.5, -4755.2, -15.56], [-6606.2, -4746.9, -16.66], [-6590.8, -4723.8, -16.76]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6580.5, -4755.2, -15.56], [-6581.8, -4794.1, -15.56], [-6607.8, -4793.2, -15.68], [-6606.2, -4746.9, -16.66]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6581.8, -4794.1, -15.56], [-6583.1, -4833.1, -15.56], [-6609.1, -4832.2, -14.86], [-6607.8, -4793.2, -15.68]] }, // [경복궁]
  { name: "경복궁 향원지 둘레 비탈", walls: false, pts: [[-6583.1, -4833.1, -15.56], [-6584.4, -4872, -15.56], [-6610.5, -4874.6, -13.44], [-6609.1, -4832.2, -14.86]] }, // [경복궁]
  { name: "경복궁 향원지 둑", h: -15.556, pts: [[-6584.4, -4872], [-6582.3, -4881.3], [-6572.3, -4887.2], [-6504.1, -4881.5], [-6487, -4880.8], [-6471.4, -4875], [-6459.6, -4862], [-6454.2, -4845.7], [-6439.8, -4773.8], [-6444.6, -4761.8], [-6455.2, -4754.9], [-6562.1, -4738.9], [-6573.1, -4744.2], [-6580.5, -4755.2]] }, // [경복궁]
  { name: "경복궁 연못 향원지 물", h: -17.556, pts: [[-6577.8, -4871.3], [-6576.5, -4877], [-6570.7, -4880.4], [-6504.5, -4874.9], [-6488.3, -4874.3], [-6475.3, -4869.4], [-6465.5, -4858.6], [-6460.6, -4844], [-6446.7, -4774.5], [-6450, -4766.2], [-6457.6, -4761.2], [-6561, -4745.7], [-6568.7, -4749.4], [-6573.9, -4757.3]] }, // [경복궁]
  { name: "경복궁 연못 향원정 섬", h: -14.456, pts: [[-6494, -4820], [-6495.1, -4813.4], [-6498.1, -4807.4], [-6502.9, -4802.6], [-6508.9, -4799.6], [-6515.5, -4798.5], [-6522.1, -4799.6], [-6528.1, -4802.6], [-6532.9, -4807.4], [-6535.9, -4813.4], [-6537, -4820], [-6535.9, -4826.6], [-6532.9, -4832.6], [-6528.1, -4837.4], [-6522.1, -4840.4], [-6515.5, -4841.5], [-6508.9, -4840.4], [-6502.9, -4837.4], [-6498.1, -4832.6], [-6495.1, -4826.6]] }, // [경복궁]
  { name: "경복궁 경회지 물가 계단", pts: [[-6810.3, -4373.5, -23.16], [-6810.7, -4364.5, -23.16], [-6798.9, -4364, -25.66], [-6798.6, -4373, -25.66]] }, // [경복궁]
  { name: "경복궁 경회지 물가 계단", pts: [[-6743.6, -4276.4, -23.16], [-6734.6, -4276, -23.16], [-6734.2, -4287.8, -25.66], [-6743.2, -4288.2, -25.66]] }, // [경복궁]
  { name: "경복궁 경회지 물가 계단", pts: [[-6743.6, -4456.6, -23.16], [-6752.6, -4456.9, -23.16], [-6753, -4445.1, -25.66], [-6744, -4444.8, -25.66]] }, // [경복궁]
  { name: "경복궁 향원지 물가 계단", pts: [[-6568.1, -4748.9, -15.56], [-6561.8, -4745.9, -15.56], [-6557.4, -4755.1, -17.46], [-6563.7, -4758.1, -17.46]] }, // [경복궁]
  { name: "경복궁 향원지 물가 계단", pts: [[-6452.8, -4805.9, -15.56], [-6454.1, -4812.7, -15.56], [-6464.1, -4810.7, -17.46], [-6462.8, -4803.9, -17.46]] }, // [경복궁]
  { name: "경복궁 향원지 물가 계단", pts: [[-6547.3, -4878.7, -15.56], [-6554.2, -4879.2, -15.56], [-6555.1, -4869.1, -17.46], [-6548.1, -4868.5, -17.46]] }, // [경복궁]
  { name: "경복궁 경회루 섬 물가 계단", pts: [[-6689.5, -4367.8, -22.86], [-6689.8, -4361.8, -22.86], [-6695.1, -4362, -25.66], [-6694.8, -4368, -25.66]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6590.6, -5032.1, -11.24], [-6591.3, -5023.1, -11.58], [-6586.8, -5022.8, -11.58], [-6586.1, -5031.8, -11.24]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6591.3, -5023.1, -11.58], [-6591.9, -5014.2, -11.84], [-6587.4, -5013.9, -11.84], [-6586.8, -5022.8, -11.58]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6591.9, -5014.2, -11.84], [-6592.5, -5005.2, -12.03], [-6588, -5004.9, -12.03], [-6587.4, -5013.9, -11.84]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6592.5, -5005.2, -12.03], [-6593.2, -4996.3, -12.25], [-6588.7, -4996, -12.25], [-6588, -5004.9, -12.03]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6593.2, -4996.3, -12.25], [-6593.8, -4987.3, -12.48], [-6589.3, -4987, -12.48], [-6588.7, -4996, -12.25]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6593.8, -4987.3, -12.48], [-6594.4, -4978.4, -12.71], [-6589.9, -4978.1, -12.71], [-6589.3, -4987, -12.48]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6594.4, -4978.4, -12.71], [-6595, -4969.4, -12.93], [-6590.5, -4969.1, -12.93], [-6589.9, -4978.1, -12.71]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6595, -4969.4, -12.93], [-6595.5, -4960.5, -13.16], [-6591, -4960.2, -13.16], [-6590.5, -4969.1, -12.93]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6595.5, -4960.5, -13.16], [-6596.1, -4951.5, -13.4], [-6591.6, -4951.2, -13.4], [-6591, -4960.2, -13.16]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6596.1, -4951.5, -13.4], [-6596.6, -4942.6, -13.65], [-6592.1, -4942.3, -13.65], [-6591.6, -4951.2, -13.4]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6596.6, -4942.6, -13.65], [-6597.1, -4933.6, -13.9], [-6592.6, -4933.3, -13.9], [-6592.1, -4942.3, -13.65]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6597.1, -4933.6, -13.9], [-6597.6, -4924.6, -14.15], [-6593.1, -4924.4, -14.15], [-6592.6, -4933.3, -13.9]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6597.6, -4924.6, -14.15], [-6598.2, -4915.7, -14.38], [-6593.7, -4915.4, -14.38], [-6593.1, -4924.4, -14.15]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6598.2, -4915.7, -14.38], [-6598.8, -4906.8, -14.61], [-6594.3, -4906.5, -14.61], [-6593.7, -4915.4, -14.38]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6598.8, -4906.8, -14.61], [-6599.4, -4897.8, -14.84], [-6594.9, -4897.5, -14.84], [-6594.3, -4906.5, -14.61]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6599.4, -4897.8, -14.84], [-6600.1, -4888.9, -15.07], [-6595.6, -4888.5, -15.07], [-6594.9, -4897.5, -14.84]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6600.1, -4888.9, -15.07], [-6600.8, -4880, -15.32], [-6596.3, -4879.6, -15.32], [-6595.6, -4888.5, -15.07]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6600.8, -4880, -15.32], [-6601.5, -4871, -15.62], [-6597, -4870.7, -15.62], [-6596.3, -4879.6, -15.32]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6601.5, -4871, -15.62], [-6602.2, -4862.1, -15.96], [-6597.7, -4861.7, -15.96], [-6597, -4870.7, -15.62]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.2, -4862.1, -15.96], [-6602.8, -4853.1, -16.25], [-6598.3, -4852.8, -16.25], [-6597.7, -4861.7, -15.96]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.8, -4853.1, -16.25], [-6603.4, -4844.1, -16.46], [-6598.9, -4843.8, -16.46], [-6598.3, -4852.8, -16.25]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6603.4, -4844.1, -16.46], [-6604, -4835.2, -16.66], [-6599.5, -4834.9, -16.66], [-6598.9, -4843.8, -16.46]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6604, -4835.2, -16.66], [-6604.5, -4826.2, -16.86], [-6600, -4826, -16.86], [-6599.5, -4834.9, -16.66]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6604.5, -4826.2, -16.86], [-6604.9, -4817.2, -17.06], [-6600.4, -4817, -17.06], [-6600, -4826, -16.86]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6604.9, -4817.2, -17.06], [-6605.1, -4808.2, -17.26], [-6600.6, -4808.1, -17.26], [-6600.4, -4817, -17.06]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6605.1, -4808.2, -17.26], [-6605.1, -4799.2, -17.45], [-6600.6, -4799.2, -17.45], [-6600.6, -4808.1, -17.26]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6605.1, -4799.2, -17.45], [-6605, -4790.2, -17.65], [-6600.5, -4790.3, -17.65], [-6600.6, -4799.2, -17.45]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6605, -4790.2, -17.65], [-6604.7, -4781.2, -17.84], [-6600.2, -4781.3, -17.84], [-6600.5, -4790.3, -17.65]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6604.7, -4781.2, -17.84], [-6604.2, -4772.2, -18.02], [-6599.8, -4772.4, -18.02], [-6600.2, -4781.3, -17.84]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6604.2, -4772.2, -18.02], [-6603.9, -4763.2, -18.22], [-6599.4, -4763.4, -18.22], [-6599.8, -4772.4, -18.02]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6603.9, -4763.2, -18.22], [-6603.6, -4754.3, -18.4], [-6599.1, -4754.4, -18.4], [-6599.4, -4763.4, -18.22]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6603.6, -4754.3, -18.4], [-6603.4, -4745.3, -18.59], [-6598.9, -4745.4, -18.59], [-6599.1, -4754.4, -18.4]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6603.4, -4745.3, -18.59], [-6603.1, -4736.4, -18.73], [-6598.6, -4736.5, -18.73], [-6598.9, -4745.4, -18.59]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6603.1, -4736.4, -18.73], [-6603, -4727.4, -18.81], [-6598.5, -4727.5, -18.81], [-6598.6, -4736.5, -18.73]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6603, -4727.4, -18.81], [-6602.8, -4718.4, -18.81], [-6598.3, -4718.5, -18.81], [-6598.5, -4727.5, -18.81]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.8, -4718.4, -18.81], [-6602.6, -4709.5, -18.85], [-6598.1, -4709.5, -18.85], [-6598.3, -4718.5, -18.81]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.6, -4709.5, -18.85], [-6602.5, -4700.5, -18.96], [-6598, -4700.6, -18.96], [-6598.1, -4709.5, -18.85]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.5, -4700.5, -18.96], [-6602.4, -4691.6, -19.08], [-6597.9, -4691.6, -19.08], [-6598, -4700.6, -18.96]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.4, -4691.6, -19.08], [-6602.4, -4682.6, -19.2], [-6597.9, -4682.6, -19.2], [-6597.9, -4691.6, -19.08]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.4, -4682.6, -19.2], [-6602.4, -4673.7, -19.31], [-6597.9, -4673.6, -19.31], [-6597.9, -4682.6, -19.2]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.4, -4673.7, -19.31], [-6602.6, -4664.7, -19.43], [-6598.1, -4664.6, -19.43], [-6597.9, -4673.6, -19.31]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.6, -4664.7, -19.43], [-6602.8, -4655.8, -19.55], [-6598.3, -4655.6, -19.55], [-6598.1, -4664.6, -19.43]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6602.8, -4655.8, -19.55], [-6603.1, -4646.8, -19.67], [-6598.6, -4646.6, -19.67], [-6598.3, -4655.6, -19.55]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6603.1, -4646.8, -19.67], [-6603.5, -4637.9, -19.81], [-6599, -4637.6, -19.81], [-6598.6, -4646.6, -19.67]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6603.5, -4637.9, -19.81], [-6604.1, -4629, -19.97], [-6599.6, -4628.7, -19.97], [-6599, -4637.6, -19.81]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6604.1, -4629, -19.97], [-6604.8, -4620.1, -20.12], [-6600.3, -4619.7, -20.12], [-6599.6, -4628.7, -19.97]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6604.8, -4620.1, -20.12], [-6605.5, -4611.1, -20.28], [-6601.1, -4610.7, -20.28], [-6600.3, -4619.7, -20.12]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6605.5, -4611.1, -20.28], [-6606.4, -4602.3, -20.43], [-6602, -4601.8, -20.43], [-6601.1, -4610.7, -20.28]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6606.4, -4602.3, -20.43], [-6607.5, -4593.4, -20.59], [-6603, -4592.8, -20.59], [-6602, -4601.8, -20.43]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6607.5, -4593.4, -20.59], [-6608.6, -4584.5, -20.78], [-6604.2, -4583.9, -20.78], [-6603, -4592.8, -20.59]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6608.6, -4584.5, -20.78], [-6610.1, -4575.7, -20.97], [-6605.6, -4575, -20.97], [-6604.2, -4583.9, -20.78]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6610.1, -4575.7, -20.97], [-6611.6, -4566.9, -21.15], [-6607.2, -4566.1, -21.15], [-6605.6, -4575, -20.97]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6611.6, -4566.9, -21.15], [-6613.4, -4558.2, -21.33], [-6609, -4557.2, -21.33], [-6607.2, -4566.1, -21.15]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6613.4, -4558.2, -21.33], [-6615.4, -4549.6, -21.51], [-6611.1, -4548.4, -21.51], [-6609, -4557.2, -21.33]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6615.4, -4549.6, -21.51], [-6618, -4541.3, -21.69], [-6613.8, -4539.6, -21.69], [-6611.1, -4548.4, -21.51]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6618, -4541.3, -21.69], [-6621.8, -4533.7, -21.85], [-6618.1, -4531.1, -21.85], [-6613.8, -4539.6, -21.69]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6621.8, -4533.7, -21.85], [-6627.2, -4527.8, -21.97], [-6624.6, -4524.2, -21.97], [-6618.1, -4531.1, -21.85]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6627.2, -4527.8, -21.97], [-6634.8, -4524.1, -22.03], [-6633, -4520, -22.03], [-6624.6, -4524.2, -21.97]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6634.8, -4524.1, -22.03], [-6643.1, -4521, -22.07], [-6641.6, -4516.7, -22.07], [-6633, -4520, -22.03]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6643.1, -4521, -22.07], [-6651.5, -4518.4, -22.1], [-6650.3, -4514.1, -22.1], [-6641.6, -4516.7, -22.07]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6651.5, -4518.4, -22.1], [-6660.1, -4516, -22.13], [-6658.9, -4511.6, -22.13], [-6650.3, -4514.1, -22.1]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6660.1, -4516, -22.13], [-6668.7, -4513.7, -22.17], [-6667.7, -4509.3, -22.17], [-6658.9, -4511.6, -22.13]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6668.7, -4513.7, -22.17], [-6677.4, -4511.7, -22.21], [-6676.5, -4507.3, -22.21], [-6667.7, -4509.3, -22.17]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6677.4, -4511.7, -22.21], [-6686.2, -4510, -22.25], [-6685.3, -4505.6, -22.25], [-6676.5, -4507.3, -22.21]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6686.2, -4510, -22.25], [-6694.9, -4508.4, -22.29], [-6694.2, -4504, -22.29], [-6685.3, -4505.6, -22.25]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6694.9, -4508.4, -22.29], [-6703.8, -4507.1, -22.31], [-6703.1, -4502.7, -22.31], [-6694.2, -4504, -22.29]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6703.8, -4507.1, -22.31], [-6712.6, -4505.8, -22.34], [-6712, -4501.4, -22.34], [-6703.1, -4502.7, -22.31]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6712.6, -4505.8, -22.34], [-6721.5, -4504.7, -22.36], [-6721, -4500.2, -22.36], [-6712, -4501.4, -22.34]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6721.5, -4504.7, -22.36], [-6730.4, -4503.7, -22.36], [-6729.9, -4499.2, -22.36], [-6721, -4500.2, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6730.4, -4503.7, -22.36], [-6739.3, -4502.8, -22.36], [-6738.8, -4498.3, -22.36], [-6729.9, -4499.2, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6739.3, -4502.8, -22.36], [-6748.2, -4501.9, -22.36], [-6747.8, -4497.4, -22.36], [-6738.8, -4498.3, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6748.2, -4501.9, -22.36], [-6757.1, -4501.2, -22.36], [-6756.8, -4496.7, -22.36], [-6747.8, -4497.4, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6757.1, -4501.2, -22.36], [-6766.1, -4500.5, -22.36], [-6765.7, -4496, -22.36], [-6756.8, -4496.7, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6766.1, -4500.5, -22.36], [-6775, -4499.8, -22.36], [-6774.6, -4495.3, -22.36], [-6765.7, -4496, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6775, -4499.8, -22.36], [-6783.9, -4499.1, -22.36], [-6783.6, -4494.6, -22.36], [-6774.6, -4495.3, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6783.9, -4499.1, -22.36], [-6792.9, -4498.4, -22.36], [-6792.5, -4493.9, -22.36], [-6783.6, -4494.6, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6792.9, -4498.4, -22.36], [-6801.8, -4497.7, -22.36], [-6801.5, -4493.2, -22.36], [-6792.5, -4493.9, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6801.8, -4497.7, -22.36], [-6810.8, -4497, -22.36], [-6810.4, -4492.5, -22.36], [-6801.5, -4493.2, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6810.8, -4497, -22.36], [-6819.7, -4496.4, -22.36], [-6819.4, -4491.9, -22.36], [-6810.4, -4492.5, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6819.7, -4496.4, -22.36], [-6828.7, -4495.7, -22.36], [-6828.3, -4491.2, -22.36], [-6819.4, -4491.9, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6828.7, -4495.7, -22.36], [-6837.6, -4495, -22.36], [-6837.3, -4490.6, -22.36], [-6828.3, -4491.2, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6837.6, -4495, -22.36], [-6846.6, -4494.4, -22.36], [-6846.2, -4489.9, -22.36], [-6837.3, -4490.6, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6846.6, -4494.4, -22.36], [-6855.6, -4493.4, -22.36], [-6855, -4489, -22.36], [-6846.2, -4489.9, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6855.6, -4493.4, -22.36], [-6864.8, -4491.6, -22.36], [-6863.4, -4487.4, -22.36], [-6855, -4489, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6864.8, -4491.6, -22.36], [-6873.4, -4487.2, -22.36], [-6870.6, -4483.7, -22.36], [-6863.4, -4487.4, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6873.4, -4487.2, -22.36], [-6879.5, -4479.4, -22.36], [-6875.4, -4477.6, -22.36], [-6870.6, -4483.7, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6879.5, -4479.4, -22.36], [-6880.8, -4469.7, -22.36], [-6876.3, -4469.6, -22.36], [-6875.4, -4477.6, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6880.8, -4469.7, -22.36], [-6880.3, -4460.5, -22.36], [-6875.8, -4460.9, -22.36], [-6876.3, -4469.6, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6880.3, -4460.5, -22.36], [-6879.4, -4451.5, -22.36], [-6874.9, -4452, -22.36], [-6875.8, -4460.9, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6879.4, -4451.5, -22.36], [-6878.4, -4442.6, -22.41], [-6873.9, -4443.1, -22.41], [-6874.9, -4452, -22.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6878.4, -4442.6, -22.41], [-6877.4, -4433.7, -22.58], [-6872.9, -4434.2, -22.58], [-6873.9, -4443.1, -22.41]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6877.4, -4433.7, -22.58], [-6876.3, -4424.8, -22.77], [-6871.8, -4425.3, -22.77], [-6872.9, -4434.2, -22.58]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6876.3, -4424.8, -22.77], [-6875.2, -4415.8, -22.97], [-6870.8, -4416.4, -22.97], [-6871.8, -4425.3, -22.77]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6875.2, -4415.8, -22.97], [-6874.1, -4406.9, -23.17], [-6869.7, -4407.5, -23.17], [-6870.8, -4416.4, -22.97]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6874.1, -4406.9, -23.17], [-6873, -4398, -23.36], [-6868.6, -4398.6, -23.36], [-6869.7, -4407.5, -23.17]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6873, -4398, -23.36], [-6871.9, -4389.1, -23.55], [-6867.5, -4389.7, -23.55], [-6868.6, -4398.6, -23.36]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6871.9, -4389.1, -23.55], [-6870.8, -4380.2, -23.69], [-6866.4, -4380.8, -23.69], [-6867.5, -4389.7, -23.55]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6870.8, -4380.2, -23.69], [-6869.7, -4371.3, -23.8], [-6865.3, -4371.9, -23.8], [-6866.4, -4380.8, -23.69]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6869.7, -4371.3, -23.8], [-6868.6, -4362.4, -23.93], [-6864.1, -4363, -23.93], [-6865.3, -4371.9, -23.8]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6868.6, -4362.4, -23.93], [-6867.5, -4353.5, -24.05], [-6863.1, -4354.1, -24.05], [-6864.1, -4363, -23.93]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6867.5, -4353.5, -24.05], [-6866.5, -4344.6, -24.18], [-6862, -4345.2, -24.18], [-6863.1, -4354.1, -24.05]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6866.5, -4344.6, -24.18], [-6865.4, -4335.7, -24.3], [-6860.9, -4336.3, -24.3], [-6862, -4345.2, -24.18]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6865.4, -4335.7, -24.3], [-6864.3, -4326.8, -24.43], [-6859.9, -4327.3, -24.43], [-6860.9, -4336.3, -24.3]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6864.3, -4326.8, -24.43], [-6863.3, -4317.9, -24.54], [-6858.9, -4318.4, -24.54], [-6859.9, -4327.3, -24.43]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6863.3, -4317.9, -24.54], [-6862.3, -4309, -24.62], [-6857.9, -4309.5, -24.62], [-6858.9, -4318.4, -24.54]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6862.3, -4309, -24.62], [-6861.4, -4300.1, -24.63], [-6856.9, -4300.5, -24.63], [-6857.9, -4309.5, -24.62]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6861.4, -4300.1, -24.63], [-6860.7, -4291.2, -24.63], [-6856.2, -4291.6, -24.63], [-6856.9, -4300.5, -24.63]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6860.7, -4291.2, -24.63], [-6859.9, -4282.3, -24.64], [-6855.5, -4282.6, -24.64], [-6856.2, -4291.6, -24.63]] }, // [경복궁]
  { name: "경복궁 물길", pts: [[-6859.9, -4282.3, -24.64], [-6859.2, -4273.3, -24.64], [-6854.8, -4273.7, -24.64], [-6855.5, -4282.6, -24.64]] }, // [경복궁]
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7191.6, 5386.2], [-7170.1, 5394.5], [-7184.6, 5431.8, -46.7], [-7206, 5423.5, -46.7]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7248.7, 5533.5, -46.7], [-7227.2, 5541.8, -46.7], [-7241.7, 5579.1], [-7263.1, 5570.8]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-7206, 5423.5, -46.7], [-7184.6, 5431.8, -46.7], [-7204.8, 5484, -46.7], [-7226.3, 5475.7, -46.7]] },
  { name: "이촌역 선로 북쪽 비탈", walls: false, pts: [[-7226.3, 5475.7, -46.7], [-7204.8, 5484, -46.7], [-7209.9, 5497.1, -46.7], [-7231.3, 5488.8, -46.7]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-7231.3, 5488.8, -46.7], [-7209.9, 5497.1, -46.7], [-7227.2, 5541.8, -46.7], [-7248.7, 5533.5, -46.7]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7170.1, 5394.5], [-7148.7, 5402.8], [-7163.1, 5440.1, -46.7], [-7184.6, 5431.8, -46.7]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7227.2, 5541.8, -46.7], [-7205.8, 5550.2, -46.7], [-7220.2, 5587.4], [-7241.7, 5579.1]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-7184.6, 5431.8, -46.7], [-7163.1, 5440.1, -46.7], [-7183.4, 5492.3, -46.7], [-7204.8, 5484, -46.7]] },
  { name: "이촌역 선로 북쪽 비탈", walls: false, pts: [[-7204.8, 5484, -46.7], [-7183.4, 5492.3, -46.7], [-7188.4, 5505.4, -46.7], [-7209.9, 5497.1, -46.7]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-7209.9, 5497.1, -46.7], [-7188.4, 5505.4, -46.7], [-7205.8, 5550.2, -46.7], [-7227.2, 5541.8, -46.7]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7148.7, 5402.8], [-7127.2, 5411.1], [-7141.7, 5448.4, -46.8], [-7163.1, 5440.1, -46.7]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7205.8, 5550.2, -46.7], [-7184.3, 5558.5, -46.1], [-7198.8, 5595.8], [-7220.2, 5587.4]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-7163.1, 5440.1, -46.7], [-7141.7, 5448.4, -46.8], [-7161.9, 5500.7, -46.8], [-7183.4, 5492.3, -46.7]] },
  { name: "이촌역 선로 북쪽 비탈", walls: false, pts: [[-7183.4, 5492.3, -46.7], [-7161.9, 5500.7, -46.8], [-7167, 5513.7, -46.1], [-7188.4, 5505.4, -46.7]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-7188.4, 5505.4, -46.7], [-7167, 5513.7, -46.1], [-7184.3, 5558.5, -46.1], [-7205.8, 5550.2, -46.7]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7127.2, 5411.1], [-7105.8, 5419.5], [-7120.2, 5456.8, -46.8], [-7141.7, 5448.4, -46.8]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7184.3, 5558.5, -46.1], [-7162.9, 5566.8, -45.6], [-7177.3, 5604.1], [-7198.8, 5595.8]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-7141.7, 5448.4, -46.8], [-7120.2, 5456.8, -46.8], [-7142.6, 5514.5, -46.8], [-7161.9, 5500.7, -46.8]] },
  { name: "이촌역 선로 북쪽 비탈", walls: false, pts: [[-7161.9, 5500.7, -46.8], [-7142.6, 5514.5, -46.8], [-7142.7, 5514.7, -45.6], [-7167, 5513.7, -46.1]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-7167, 5513.7, -46.1], [-7142.7, 5514.7, -45.6], [-7162.9, 5566.8, -45.6], [-7184.3, 5558.5, -46.1]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7105.8, 5419.5], [-7071.3, 5432.8], [-7085.7, 5470.1, -46.9], [-7120.2, 5456.8, -46.8]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7162.9, 5566.8, -45.6], [-7128.4, 5580.1, -45.6], [-7142.8, 5617.4], [-7177.3, 5604.1]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-7120.2, 5456.8, -46.8], [-7085.7, 5470.1, -46.9], [-7108.1, 5527.8, -46.9], [-7142.6, 5514.5, -46.8]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-7142.7, 5514.7, -45.6], [-7108.2, 5528.1, -45.6], [-7128.4, 5580.1, -45.6], [-7162.9, 5566.8, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7071.3, 5432.8], [-7036.8, 5446.2], [-7051.2, 5483.5, -47], [-7085.7, 5470.1, -46.9]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7128.4, 5580.1, -45.6], [-7093.9, 5593.5, -45.6], [-7108.3, 5630.8], [-7142.8, 5617.4]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-7085.7, 5470.1, -46.9], [-7051.2, 5483.5, -47], [-7073.6, 5541.2, -47], [-7108.1, 5527.8, -46.9]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-7108.2, 5528.1, -45.6], [-7073.7, 5541.5, -45.6], [-7093.9, 5593.5, -45.6], [-7128.4, 5580.1, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7036.8, 5446.2], [-7002.3, 5459.6], [-7016.7, 5496.9, -47.1], [-7051.2, 5483.5, -47]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7093.9, 5593.5, -45.6], [-7059.4, 5606.9, -45.6], [-7073.8, 5644.2], [-7108.3, 5630.8]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-7051.2, 5483.5, -47], [-7016.7, 5496.9, -47.1], [-7039.1, 5554.6, -47.1], [-7073.6, 5541.2, -47]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-7073.7, 5541.5, -45.6], [-7039.2, 5554.9, -45.6], [-7059.4, 5606.9, -45.6], [-7093.9, 5593.5, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7002.3, 5459.6], [-6967.8, 5472.9], [-6982.2, 5510.2, -47.2], [-7016.7, 5496.9, -47.1]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7059.4, 5606.9, -45.6], [-7024.9, 5620.3, -45.6], [-7039.3, 5657.6], [-7073.8, 5644.2]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-7016.7, 5496.9, -47.1], [-6982.2, 5510.2, -47.2], [-7004.6, 5568, -47.2], [-7039.1, 5554.6, -47.1]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-7039.2, 5554.9, -45.6], [-7004.7, 5568.2, -45.6], [-7024.9, 5620.3, -45.6], [-7059.4, 5606.9, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6967.8, 5472.9], [-6932.4, 5486.7], [-6946.8, 5524, -47.3], [-6982.2, 5510.2, -47.2]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7024.9, 5620.3, -45.6], [-6989.5, 5634, -45.6], [-7003.9, 5671.3], [-7039.3, 5657.6]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-6982.2, 5510.2, -47.2], [-6946.8, 5524, -47.3], [-6969.2, 5581.7, -47.3], [-7004.6, 5568, -47.2]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-7004.7, 5568.2, -45.6], [-6969.3, 5582, -45.6], [-6989.5, 5634, -45.6], [-7024.9, 5620.3, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6932.4, 5486.7], [-6897.9, 5500], [-6912.3, 5537.3, -47.4], [-6946.8, 5524, -47.3]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6989.5, 5634, -45.6], [-6955, 5647.4, -45.6], [-6969.4, 5684.7], [-7003.9, 5671.3]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-6946.8, 5524, -47.3], [-6912.3, 5537.3, -47.4], [-6934.7, 5595.1, -47.4], [-6969.2, 5581.7, -47.3]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-6969.3, 5582, -45.6], [-6934.8, 5595.3, -45.6], [-6955, 5647.4, -45.6], [-6989.5, 5634, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6897.9, 5500], [-6863.4, 5513.4], [-6877.8, 5550.7, -47.6], [-6912.3, 5537.3, -47.4]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6955, 5647.4, -45.6], [-6920.5, 5660.7, -45.6], [-6934.9, 5698], [-6969.4, 5684.7]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-6912.3, 5537.3, -47.4], [-6877.8, 5550.7, -47.6], [-6900.2, 5608.4, -47.6], [-6934.7, 5595.1, -47.4]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-6934.8, 5595.3, -45.6], [-6900.3, 5608.7, -45.6], [-6920.5, 5660.7, -45.6], [-6955, 5647.4, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6863.4, 5513.4], [-6828.9, 5526.8], [-6843.3, 5564.1, -47.7], [-6877.8, 5550.7, -47.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6920.5, 5660.7, -45.6], [-6886, 5674.1, -45.6], [-6900.4, 5711.4], [-6934.9, 5698]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-6877.8, 5550.7, -47.6], [-6843.3, 5564.1, -47.7], [-6865.7, 5621.8, -47.7], [-6900.2, 5608.4, -47.6]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-6900.3, 5608.7, -45.6], [-6865.8, 5622.1, -45.6], [-6886, 5674.1, -45.6], [-6920.5, 5660.7, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6828.9, 5526.8], [-6794.4, 5540.2], [-6808.8, 5577.5, -47.9], [-6843.3, 5564.1, -47.7]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6886, 5674.1, -45.6], [-6851.5, 5687.5, -45.6], [-6865.9, 5724.8], [-6900.4, 5711.4]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-6843.3, 5564.1, -47.7], [-6808.8, 5577.5, -47.9], [-6831.2, 5635.2, -47.9], [-6865.7, 5621.8, -47.7]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-6865.8, 5622.1, -45.6], [-6831.3, 5635.5, -45.6], [-6851.5, 5687.5, -45.6], [-6886, 5674.1, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6794.4, 5540.2], [-6758.9, 5553.9], [-6773.4, 5591.2, -48], [-6808.8, 5577.5, -47.9]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6851.5, 5687.5, -45.6], [-6816, 5701.2, -45.6], [-6830.5, 5738.5], [-6865.9, 5724.8]] },
  { name: "이촌역 서빙고로 자리", walls: false, pts: [[-6808.8, 5577.5, -47.9], [-6773.4, 5591.2, -48], [-6795.8, 5648.9, -48], [-6831.2, 5635.2, -47.9]] },
  { name: "이촌역 선로 자리", walls: false, pts: [[-6831.3, 5635.5, -45.6], [-6795.9, 5649.2, -45.6], [-6816, 5701.2, -45.6], [-6851.5, 5687.5, -45.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7206, 5423.5, -46.7], [-7216.1, 5449.6, -46.7], [-7253.4, 5435.2], [-7243.3, 5409]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7216.1, 5449.6, -46.7], [-7226.3, 5475.7, -46.7], [-7263.6, 5461.3], [-7253.4, 5435.2]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7226.3, 5475.7, -46.7], [-7231.3, 5488.8, -46.7], [-7268.6, 5474.3], [-7263.6, 5461.3]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7231.3, 5488.8, -46.7], [-7238.5, 5507.4, -46.7], [-7275.8, 5493], [-7268.6, 5474.3]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7238.5, 5507.4, -46.7], [-7248.7, 5533.5, -46.7], [-7286, 5519.1], [-7275.8, 5493]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7206, 5423.5, -46.7], [-7243.3, 5409], [-7228.9, 5371.8], [-7191.6, 5386.2]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-7248.7, 5533.5, -46.7], [-7286, 5519.1], [-7300.4, 5556.4], [-7263.1, 5570.8]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6773.4, 5591.2, -48], [-6783.5, 5617.3, -48], [-6746.2, 5631.8], [-6736.1, 5605.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6783.5, 5617.3, -48], [-6795.8, 5648.9, -48], [-6758.5, 5663.4], [-6746.2, 5631.8]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6795.8, 5648.9, -48], [-6795.9, 5649.2, -45.6], [-6758.6, 5663.6], [-6758.5, 5663.4]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6795.9, 5649.2, -45.6], [-6805.9, 5675.1, -45.6], [-6768.6, 5689.6], [-6758.6, 5663.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6805.9, 5675.1, -45.6], [-6816, 5701.2, -45.6], [-6778.7, 5715.7], [-6768.6, 5689.6]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6773.4, 5591.2, -48], [-6736.1, 5605.6], [-6721.6, 5568.4], [-6758.9, 5553.9]] },
  { name: "이촌역 둘레 비탈", walls: false, pts: [[-6816, 5701.2, -45.6], [-6778.7, 5715.7], [-6793.2, 5753], [-6830.5, 5738.5]] },
  { name: "이촌역 지하차도 통로", h: -53, walls: false, pts: [[-6953.3, 5528.5], [-6937.6, 5534.6], [-6975.5, 5632.4], [-6991.2, 5626.3]] },
  { name: "이촌역 지하차도 승강장 계단", h: -53, walls: false, pts: [[-6990.1, 5574.7], [-6973.3, 5581.2], [-6975.1, 5585.8], [-6991.9, 5579.3]] },
  { name: "이촌역 지하차도 승강장 계단", h: -53, walls: false, pts: [[-6999.2, 5598.2], [-6982.4, 5604.7], [-6984.2, 5609.3], [-7001, 5602.8]] },
  { name: "이촌역 지하차도 승강장 계단", h: -53, walls: false, pts: [[-6958.4, 5587], [-6941.6, 5593.5], [-6943.4, 5598.1], [-6960.2, 5591.6]] },
  { name: "이촌역 지하차도 승강장 계단", h: -53, walls: false, pts: [[-6967.5, 5610.5], [-6950.7, 5617], [-6952.5, 5621.6], [-6969.3, 5615.1]] },
  { name: "이촌역 지하차도 5번 출구", h: -53, walls: false, pts: [[-6996.2, 5565.1], [-6970.8, 5574.9], [-6973, 5580.4], [-6998.3, 5570.6]] },
  { name: "이촌역 지하차도 1번 출구", h: -53, walls: false, pts: [[-6991.3, 5513.7], [-6952.9, 5528.6], [-6955.3, 5534.7], [-6993.7, 5519.8]] },
  { name: "이촌역 지하차도 4번 출구", h: -53, walls: false, pts: [[-6973.6, 5626.4], [-6957, 5632.8], [-6959.3, 5638.7], [-6975.9, 5632.2]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5580, 6003, -45.6], [-5540, 6004.8, -45.6], [-5540, 6055.7, -45.6], [-5580, 6053, -45.6]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5580, 6053, -45.6], [-5540, 6055.7, -45.6], [-5540, 6077.7], [-5580, 6075]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5540, 6004.8, -45.6], [-5500, 6004.4, -45.7], [-5500, 6057.1, -45.7], [-5540, 6055.7, -45.6]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5540, 6055.7, -45.6], [-5500, 6057.1, -45.7], [-5500, 6079.1], [-5540, 6077.7]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5500, 6004.4, -45.7], [-5460, 6003.9, -45.7], [-5460, 6058.6, -45.7], [-5500, 6057.1, -45.7]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5500, 6057.1, -45.7], [-5460, 6058.6, -45.7], [-5460, 6080.6], [-5500, 6079.1]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5460, 6003.9, -45.7], [-5420, 6003.5, -45.7], [-5420, 6060, -45.7], [-5460, 6058.6, -45.7]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5460, 6058.6, -45.7], [-5420, 6060, -45.7], [-5420, 6082], [-5460, 6080.6]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5420, 6003.5, -45.7], [-5380, 5999.2, -45.7], [-5380, 6057.6, -45.7], [-5420, 6060, -45.7]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5420, 6060, -45.7], [-5380, 6057.6, -45.7], [-5380, 6079.6], [-5420, 6082]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5380, 5999.2, -45.7], [-5340, 5991.1, -45.8], [-5340, 6051.3, -45.8], [-5380, 6057.6, -45.7]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5380, 6057.6, -45.7], [-5340, 6051.3, -45.8], [-5340, 6073.3], [-5380, 6079.6]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5340, 5991.1, -45.8], [-5300, 5983, -45.9], [-5300, 6045, -45.9], [-5340, 6051.3, -45.8]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-5340, 6051.3, -45.8], [-5300, 6045, -45.9], [-5300, 6066.2, -45], [-5340, 6071.7, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-5340, 6071.7, -45], [-5300, 6066.2, -45], [-5300, 6107.1, -45], [-5340, 6102.8, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5340, 6102.8, -45], [-5300, 6107.1, -45], [-5300, 6143.1], [-5340, 6138.8]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5300, 5983, -45.9], [-5260, 5975.4, -46.1], [-5260, 6038.2, -46.1], [-5300, 6045, -45.9]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-5300, 6045, -45.9], [-5260, 6038.2, -46.1], [-5260, 6060.7, -45], [-5300, 6066.2, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-5300, 6066.2, -45], [-5260, 6060.7, -45], [-5260, 6111.3, -45], [-5300, 6107.1, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5300, 6107.1, -45], [-5260, 6111.3, -45], [-5260, 6147.3], [-5300, 6143.1]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5260, 5975.4, -46.1], [-5220, 5967.8, -46.2], [-5220, 6031.4, -46.2], [-5260, 6038.2, -46.1]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-5260, 6038.2, -46.1], [-5220, 6031.4, -46.2], [-5220, 6050, -45], [-5260, 6060.7, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-5260, 6060.7, -45], [-5220, 6050, -45], [-5220, 6119, -45], [-5260, 6111.3, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5260, 6111.3, -45], [-5220, 6119, -45], [-5220, 6155], [-5260, 6147.3]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5220, 5967.8, -46.2], [-5180, 5960.4, -46.2], [-5180, 6024.8, -46.2], [-5220, 6031.4, -46.2]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-5220, 6031.4, -46.2], [-5180, 6024.8, -46.2], [-5180, 6034, -45], [-5220, 6050, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-5220, 6050, -45], [-5180, 6034, -45], [-5180, 6128.5, -45], [-5220, 6119, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5220, 6119, -45], [-5180, 6128.5, -45], [-5180, 6164.5], [-5220, 6155]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5180, 5960.4, -46.2], [-5140, 5953.2, -46.3], [-5140, 6018.4, -46.3], [-5180, 6024.8, -46.2]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-5180, 6024.8, -46.2], [-5140, 6018.4, -46.3], [-5140, 6032.3, -45], [-5180, 6034, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-5180, 6034, -45], [-5140, 6032.3, -45], [-5140, 6136.4, -45], [-5180, 6128.5, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5180, 6128.5, -45], [-5140, 6136.4, -45], [-5140, 6172.4], [-5180, 6164.5]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5140, 5953.2, -46.3], [-5100, 5946, -46.4], [-5100, 6012, -46.4], [-5140, 6018.4, -46.3]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-5140, 6018.4, -46.3], [-5100, 6012, -46.4], [-5100, 6030.6, -45], [-5140, 6032.3, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-5140, 6032.3, -45], [-5100, 6030.6, -45], [-5100, 6134.8, -45], [-5140, 6136.4, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5140, 6136.4, -45], [-5100, 6134.8, -45], [-5100, 6170.8], [-5140, 6172.4]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5100, 5946, -46.4], [-5060, 5943.9, -46.5], [-5060, 6008.9, -46.5], [-5100, 6012, -46.4]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-5100, 6012, -46.4], [-5060, 6008.9, -46.5], [-5060, 6028.9, -45], [-5100, 6030.6, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-5100, 6030.6, -45], [-5060, 6028.9, -45], [-5060, 6133.2, -45], [-5100, 6134.8, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5100, 6134.8, -45], [-5060, 6133.2, -45], [-5060, 6169.2], [-5100, 6170.8]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5060, 5943.9, -46.5], [-5020, 5941.8, -46.6], [-5020, 6005.8, -46.6], [-5060, 6008.9, -46.5]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-5060, 6008.9, -46.5], [-5020, 6005.8, -46.6], [-5020, 6027.2, -45], [-5060, 6028.9, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-5060, 6028.9, -45], [-5020, 6027.2, -45], [-5020, 6131.7, -45], [-5060, 6133.2, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5060, 6133.2, -45], [-5020, 6131.7, -45], [-5020, 6167.7], [-5060, 6169.2]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-5020, 5941.8, -46.6], [-4980, 5939.7, -46.6], [-4980, 6002.7, -46.6], [-5020, 6005.8, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-5020, 6005.8, -46.6], [-4980, 6002.7, -46.6], [-4980, 6025.5, -45], [-5020, 6027.2, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-5020, 6027.2, -45], [-4980, 6025.5, -45], [-4980, 6130.1, -45], [-5020, 6131.7, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-5020, 6131.7, -45], [-4980, 6130.1, -45], [-4980, 6166.1], [-5020, 6167.7]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4980, 5939.7, -46.6], [-4940, 5937.6, -46.6], [-4940, 5999.6, -46.6], [-4980, 6002.7, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4980, 6002.7, -46.6], [-4940, 5999.6, -46.6], [-4940, 6023.7, -45], [-4980, 6025.5, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4980, 6025.5, -45], [-4940, 6023.7, -45], [-4940, 6128.5, -45], [-4980, 6130.1, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4980, 6130.1, -45], [-4940, 6128.5, -45], [-4940, 6164.5], [-4980, 6166.1]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4940, 5937.6, -46.6], [-4900, 5935.5, -46.6], [-4900, 5996.5, -46.6], [-4940, 5999.6, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4940, 5999.6, -46.6], [-4900, 5996.5, -46.6], [-4900, 6022, -45], [-4940, 6023.7, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4940, 6023.7, -45], [-4900, 6022, -45], [-4900, 6127, -45], [-4940, 6128.5, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4940, 6128.5, -45], [-4900, 6127, -45], [-4900, 6163], [-4940, 6164.5]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4900, 5935.5, -46.6], [-4860, 5934, -46.6], [-4860, 5995.1, -46.6], [-4900, 5996.5, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4900, 5996.5, -46.6], [-4860, 5995.1, -46.6], [-4860, 6020.3, -45], [-4900, 6022, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4900, 6022, -45], [-4860, 6020.3, -45], [-4860, 6125.4, -45], [-4900, 6127, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4900, 6127, -45], [-4860, 6125.4, -45], [-4860, 6161.4], [-4900, 6163]] },
  { name: "서빙고역 북쪽 비탈", walls: false, pts: [[-4860, 5898], [-4820, 5896.5], [-4820, 5932.5, -46.6], [-4860, 5934, -46.6]] },
  { name: "서빙고역 서빙고로 자리", walls: false, pts: [[-4860, 5934, -46.6], [-4820, 5932.5, -46.6], [-4820, 5993.8, -46.6], [-4860, 5995.1, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4860, 5995.1, -46.6], [-4820, 5993.8, -46.6], [-4820, 6018.6, -45], [-4860, 6020.3, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4860, 6020.3, -45], [-4820, 6018.6, -45], [-4820, 6123.8, -45], [-4860, 6125.4, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4860, 6125.4, -45], [-4820, 6123.8, -45], [-4820, 6159.8], [-4860, 6161.4]] },
  { name: "서빙고역 북쪽 비탈", walls: false, pts: [[-4820, 5896.5], [-4780, 5895], [-4780, 5931, -46.6], [-4820, 5932.5, -46.6]] },
  { name: "서빙고역 서빙고로 자리", walls: false, pts: [[-4820, 5932.5, -46.6], [-4780, 5931, -46.6], [-4780, 5992.4, -46.6], [-4820, 5993.8, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4820, 5993.8, -46.6], [-4780, 5992.4, -46.6], [-4780, 6011.9, -45], [-4820, 6018.6, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4820, 6018.6, -45], [-4780, 6011.9, -45], [-4780, 6122.3, -45], [-4820, 6123.8, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4820, 6123.8, -45], [-4780, 6122.3, -45], [-4780, 6158.3], [-4820, 6159.8]] },
  { name: "서빙고역 북쪽 비탈", walls: false, pts: [[-4780, 5895], [-4740, 5893.6], [-4740, 5929.6, -46.6], [-4780, 5931, -46.6]] },
  { name: "서빙고역 서빙고로 자리", walls: false, pts: [[-4780, 5931, -46.6], [-4740, 5929.6, -46.6], [-4740, 5991.2, -46.6], [-4780, 5992.4, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4780, 5992.4, -46.6], [-4740, 5991.2, -46.6], [-4740, 6010.2, -45], [-4780, 6011.9, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4780, 6011.9, -45], [-4740, 6010.2, -45], [-4740, 6120.7, -45], [-4780, 6122.3, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4780, 6122.3, -45], [-4740, 6120.7, -45], [-4740, 6156.7], [-4780, 6158.3]] },
  { name: "서빙고역 북쪽 비탈", walls: false, pts: [[-4740, 5893.6], [-4700, 5892.4], [-4700, 5928.4, -46.6], [-4740, 5929.6, -46.6]] },
  { name: "서빙고역 서빙고로 자리", walls: false, pts: [[-4740, 5929.6, -46.6], [-4700, 5928.4, -46.6], [-4700, 5990.1, -46.6], [-4740, 5991.2, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4740, 5991.2, -46.6], [-4700, 5990.1, -46.6], [-4700, 6008.4, -45], [-4740, 6010.2, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4740, 6010.2, -45], [-4700, 6008.4, -45], [-4700, 6119.1, -45], [-4740, 6120.7, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4740, 6120.7, -45], [-4700, 6119.1, -45], [-4700, 6155.1], [-4740, 6156.7]] },
  { name: "서빙고역 북쪽 비탈", walls: false, pts: [[-4700, 5892.4], [-4660, 5891.2], [-4660, 5927.2, -46.6], [-4700, 5928.4, -46.6]] },
  { name: "서빙고역 서빙고로 자리", walls: false, pts: [[-4700, 5928.4, -46.6], [-4660, 5927.2, -46.6], [-4660, 5989, -46.6], [-4700, 5990.1, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4700, 5990.1, -46.6], [-4660, 5989, -46.6], [-4660, 6006.7, -45], [-4700, 6008.4, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4700, 6008.4, -45], [-4660, 6006.7, -45], [-4660, 6117.6, -45], [-4700, 6119.1, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4700, 6119.1, -45], [-4660, 6117.6, -45], [-4660, 6153.6], [-4700, 6155.1]] },
  { name: "서빙고역 북쪽 비탈", walls: false, pts: [[-4660, 5891.2], [-4620, 5889.7], [-4620, 5925.7, -46.6], [-4660, 5927.2, -46.6]] },
  { name: "서빙고역 서빙고로 자리", walls: false, pts: [[-4660, 5927.2, -46.6], [-4620, 5925.7, -46.6], [-4620, 5988.9, -46.6], [-4660, 5989, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4660, 5989, -46.6], [-4620, 5988.9, -46.6], [-4620, 6018.2, -45], [-4660, 6006.7, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4660, 6006.7, -45], [-4620, 6018.2, -45], [-4620, 6116, -45], [-4660, 6117.6, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4660, 6117.6, -45], [-4620, 6116, -45], [-4620, 6152], [-4660, 6153.6]] },
  { name: "서빙고역 북쪽 비탈", walls: false, pts: [[-4620, 5889.7], [-4580, 5886.3], [-4580, 5922.3, -46.5], [-4620, 5925.7, -46.6]] },
  { name: "서빙고역 서빙고로 자리", walls: false, pts: [[-4620, 5925.7, -46.6], [-4580, 5922.3, -46.5], [-4580, 6003.4, -46.5], [-4620, 5988.9, -46.6]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4620, 5988.9, -46.6], [-4580, 6003.4, -46.5], [-4580, 6021.9, -45], [-4620, 6018.2, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4620, 6018.2, -45], [-4580, 6021.9, -45], [-4580, 6108.1, -45], [-4620, 6116, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4620, 6116, -45], [-4580, 6108.1, -45], [-4580, 6144.1], [-4620, 6152]] },
  { name: "서빙고역 북쪽 비탈", walls: false, pts: [[-4580, 5886.3], [-4540, 5890.2], [-4540, 5926.2, -46.4], [-4580, 5922.3, -46.5]] },
  { name: "서빙고역 서빙고로 자리", walls: false, pts: [[-4580, 5922.3, -46.5], [-4540, 5926.2, -46.4], [-4540, 6010.8, -46.4], [-4580, 6003.4, -46.5]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4580, 6003.4, -46.5], [-4540, 6010.8, -46.4], [-4540, 6024.2, -45], [-4580, 6021.9, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4580, 6021.9, -45], [-4540, 6024.2, -45], [-4540, 6098.8, -45], [-4580, 6108.1, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4580, 6108.1, -45], [-4540, 6098.8, -45], [-4540, 6134.8], [-4580, 6144.1]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4540, 5926.2, -46.4], [-4500, 5930.1, -46.3], [-4500, 6018.3, -46.3], [-4540, 6010.8, -46.4]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4540, 6010.8, -46.4], [-4500, 6018.3, -46.3], [-4500, 6027.1, -45], [-4540, 6024.2, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4540, 6024.2, -45], [-4500, 6027.1, -45], [-4500, 6086.2, -45], [-4540, 6098.8, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4540, 6098.8, -45], [-4500, 6086.2, -45], [-4500, 6122.2], [-4540, 6134.8]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4500, 5930.1, -46.3], [-4460, 5934.8, -46.1], [-4460, 6024.5, -46.1], [-4500, 6018.3, -46.3]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4500, 6018.3, -46.3], [-4460, 6024.5, -46.1], [-4460, 6030.9, -45], [-4500, 6027.1, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4500, 6027.1, -45], [-4460, 6030.9, -45], [-4460, 6073.5, -45], [-4500, 6086.2, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4500, 6086.2, -45], [-4460, 6073.5, -45], [-4460, 6109.5], [-4500, 6122.2]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4460, 5934.8, -46.1], [-4420, 5940.3, -45.9], [-4420, 6029.4, -45.9], [-4460, 6024.5, -46.1]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4460, 6024.5, -46.1], [-4420, 6029.4, -45.9], [-4420, 6033.3, -44.9], [-4460, 6030.9, -45]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4460, 6030.9, -45], [-4420, 6033.3, -44.9], [-4420, 6063.1, -44.9], [-4460, 6073.5, -45]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4460, 6073.5, -45], [-4420, 6063.1, -44.9], [-4420, 6099.1], [-4460, 6109.5]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4420, 5940.3, -45.9], [-4380, 5945.7, -45.7], [-4380, 6027.5, -45.7], [-4420, 6029.4, -45.9]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4420, 6029.4, -45.9], [-4380, 6027.5, -45.7], [-4380, 6031, -44.9], [-4420, 6033.3, -44.9]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4420, 6033.3, -44.9], [-4380, 6031, -44.9], [-4380, 6059.9, -44.9], [-4420, 6063.1, -44.9]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4420, 6063.1, -44.9], [-4380, 6059.9, -44.9], [-4380, 6095.9], [-4420, 6099.1]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4380, 5945.7, -45.7], [-4340, 5952.5, -45.4], [-4340, 6022.3, -45.4], [-4380, 6027.5, -45.7]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4380, 6027.5, -45.7], [-4340, 6022.3, -45.4], [-4340, 6028.8, -44.9], [-4380, 6031, -44.9]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4380, 6031, -44.9], [-4340, 6028.8, -44.9], [-4340, 6056.7, -44.9], [-4380, 6059.9, -44.9]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4380, 6059.9, -44.9], [-4340, 6056.7, -44.9], [-4340, 6092.7], [-4380, 6095.9]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4340, 5952.5, -45.4], [-4300, 5958.3, -45.2], [-4300, 6017.4, -45.2], [-4340, 6022.3, -45.4]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4340, 6022.3, -45.4], [-4300, 6017.4, -45.2], [-4300, 6026.5, -44.9], [-4340, 6028.8, -44.9]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4340, 6028.8, -44.9], [-4300, 6026.5, -44.9], [-4300, 6053.6, -44.9], [-4340, 6056.7, -44.9]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4340, 6056.7, -44.9], [-4300, 6053.6, -44.9], [-4300, 6089.6], [-4340, 6092.7]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4300, 5958.3, -45.2], [-4260, 5959.4, -45], [-4260, 6014.8, -45], [-4300, 6017.4, -45.2]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4300, 6017.4, -45.2], [-4260, 6014.8, -45], [-4260, 6023.6, -44.9], [-4300, 6026.5, -44.9]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4300, 6026.5, -44.9], [-4260, 6023.6, -44.9], [-4260, 6050.6, -44.9], [-4300, 6053.6, -44.9]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4300, 6053.6, -44.9], [-4260, 6050.6, -44.9], [-4260, 6086.6], [-4300, 6089.6]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4260, 5959.4, -45], [-4220, 5960.5, -44.9], [-4220, 6012.3, -44.9], [-4260, 6014.8, -45]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4260, 6014.8, -45], [-4220, 6012.3, -44.9], [-4220, 6020.7, -44.9], [-4260, 6023.6, -44.9]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4260, 6023.6, -44.9], [-4220, 6020.7, -44.9], [-4220, 6047.7, -44.9], [-4260, 6050.6, -44.9]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4260, 6050.6, -44.9], [-4220, 6047.7, -44.9], [-4220, 6083.7], [-4260, 6086.6]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4220, 5960.5, -44.9], [-4180, 5957.4, -44.8], [-4180, 6007.4, -44.8], [-4220, 6012.3, -44.9]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4220, 6012.3, -44.9], [-4180, 6007.4, -44.8], [-4180, 6015.5, -44.9], [-4220, 6020.7, -44.9]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4220, 6020.7, -44.9], [-4180, 6015.5, -44.9], [-4180, 6042.5, -44.9], [-4220, 6047.7, -44.9]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4220, 6047.7, -44.9], [-4180, 6042.5, -44.9], [-4180, 6078.5], [-4220, 6083.7]] },
  { name: "서빙고역 서빙고로 자리(옹벽)", walls: true, edgeWalls: "1000", pts: [[-4180, 5957.4, -44.8], [-4140, 5950.2, -44.9], [-4140, 6000.2, -44.9], [-4180, 6007.4, -44.8]] },
  { name: "서빙고역 역 앞 비탈", walls: false, pts: [[-4180, 6007.4, -44.8], [-4140, 6000.2, -44.9], [-4140, 6011, -44.9], [-4180, 6015.5, -44.9]] },
  { name: "서빙고역 선로 자리", walls: false, pts: [[-4180, 6015.5, -44.9], [-4140, 6011, -44.9], [-4140, 6038, -44.9], [-4180, 6042.5, -44.9]] },
  { name: "서빙고역 남쪽 비탈", walls: false, pts: [[-4180, 6042.5, -44.9], [-4140, 6038, -44.9], [-4140, 6074], [-4180, 6078.5]] },
  { name: "서빙고역 2번 출구 자리", walls: false, pts: [[-4792.5, 6147.5, -44.5], [-4706.6, 6143.8, -44.5], [-4704.8, 6185.8, -44.5], [-4790.7, 6189.4, -44.5]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4790.7, 6189.4, -44.5], [-4780, 6189, -44.5], [-4779.4, 6203], [-4790.1, 6203.4]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4780, 6189, -44.5], [-4769.3, 6188.5, -44.5], [-4768.7, 6202.5], [-4779.4, 6203]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4769.3, 6188.5, -44.5], [-4758.5, 6188.1, -44.5], [-4757.9, 6202.1], [-4768.7, 6202.5]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4758.5, 6188.1, -44.5], [-4747.8, 6187.6, -44.5], [-4747.2, 6201.6], [-4757.9, 6202.1]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4747.8, 6187.6, -44.5], [-4737, 6187.1, -44.5], [-4736.4, 6201.1], [-4747.2, 6201.6]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4737, 6187.1, -44.5], [-4726.3, 6186.7, -44.5], [-4725.7, 6200.7], [-4736.4, 6201.1]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4726.3, 6186.7, -44.5], [-4715.6, 6186.2, -44.5], [-4715, 6200.2], [-4725.7, 6200.7]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4715.6, 6186.2, -44.5], [-4704.8, 6185.8, -44.5], [-4704.2, 6199.7], [-4715, 6200.2]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4792, 6159.5, -44.5], [-4791.6, 6169.5, -44.5], [-4805.6, 6170.1], [-4806, 6160.1]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4706.1, 6155.8, -44.5], [-4705.7, 6165.8, -44.5], [-4691.7, 6165.2], [-4692.1, 6155.2]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4791.6, 6169.5, -44.5], [-4791.2, 6179.5, -44.5], [-4805.1, 6180.1], [-4805.6, 6170.1]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4705.7, 6165.8, -44.5], [-4705.2, 6175.8, -44.5], [-4691.3, 6175.2], [-4691.7, 6165.2]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4791.2, 6179.5, -44.5], [-4790.7, 6189.4, -44.5], [-4804.7, 6190], [-4805.1, 6180.1]] },
  { name: "서빙고역 2번 출구 둘레", walls: false, pts: [[-4705.2, 6175.8, -44.5], [-4704.8, 6185.8, -44.5], [-4690.8, 6185.2], [-4691.3, 6175.2]] },
  { name: "서빙고역 지하차도 내리막", walls: false, pts: [[-4587, 5955.2, -46.6], [-4565.2, 5958.3, -48], [-4567.3, 5972.9, -48], [-4589, 5969.8, -46.6]] },
  { name: "서빙고역 지하차도 내리막", walls: false, pts: [[-4565.2, 5958.3, -48], [-4543.4, 5961.4, -49.4], [-4545.5, 5976, -49.4], [-4567.3, 5972.9, -48]] },
  { name: "서빙고역 지하차도 내리막", walls: false, pts: [[-4543.4, 5961.4, -49.4], [-4521.6, 5964.5, -50.8], [-4523.7, 5979.1, -50.8], [-4545.5, 5976, -49.4]] },
  { name: "서빙고역 지하차도 내리막", walls: false, pts: [[-4521.6, 5964.5, -50.8], [-4499.8, 5967.6, -52.2], [-4501.9, 5982.1, -52.2], [-4523.7, 5979.1, -50.8]] },
  { name: "서빙고역 지하차도 내리막", walls: false, pts: [[-4499.8, 5967.6, -52.2], [-4478.1, 5970.7, -53.6], [-4480.1, 5985.2, -53.6], [-4501.9, 5982.1, -52.2]] },
  { name: "서빙고역 지하차도 바닥", walls: false, pts: [[-4478.1, 5970.7, -53.7], [-4402.8, 5981.4, -53.7], [-4404.9, 5995.9, -53.7], [-4480.1, 5985.2, -53.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3000.7, 5146.1, -43.1], [-3010.2, 5153, -43.1], [-2964.6, 5217.2, -43.1], [-2954.1, 5209.5, -43.1]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3009, 5134.8], [-3018.3, 5141.6], [-3010.2, 5153, -43.1], [-3000.7, 5146.1, -43.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2954.1, 5209.5, -43.1], [-2964.6, 5217.2, -43.1], [-2961.1, 5222.1, -43], [-2950.5, 5214.4, -42.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2950.5, 5214.4, -42.6], [-2961.1, 5222.1, -43], [-2919.3, 5281, -46], [-2910.9, 5268.2, -45.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2910.9, 5268.2, -45.7], [-2919.3, 5281, -46], [-2908.9, 5295.6, -47.7], [-2900.2, 5282.7, -47.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3010.2, 5153, -43.1], [-3020, 5159.9, -43.2], [-2977.7, 5220.6, -43.2], [-2964.6, 5217.2, -43.1]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3018.3, 5141.6], [-3028, 5148.4], [-3020, 5159.9, -43.2], [-3010.2, 5153, -43.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2964.6, 5217.2, -43.1], [-2977.7, 5220.6, -43.2], [-2970.6, 5230.8, -43.5], [-2961.1, 5222.1, -43]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2961.1, 5222.1, -43], [-2970.6, 5230.8, -43.5], [-2927.3, 5293.2, -46.4], [-2919.3, 5281, -46]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2919.3, 5281, -46], [-2927.3, 5293.2, -46.4], [-2917, 5308, -48.1], [-2908.9, 5295.6, -47.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3020, 5159.9, -43.2], [-3029.9, 5166.7, -43.2], [-2984.9, 5231.8, -43.2], [-2977.7, 5220.6, -43.2]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3028, 5148.4], [-3037.8, 5155.2], [-3029.9, 5166.7, -43.2], [-3020, 5159.9, -43.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2977.7, 5220.6, -43.2], [-2984.9, 5231.8, -43.2], [-2978, 5241.9, -43.8], [-2970.6, 5230.8, -43.5]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2970.6, 5230.8, -43.5], [-2978, 5241.9, -43.8], [-2934.7, 5304.5, -46.3], [-2927.3, 5293.2, -46.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2927.3, 5293.2, -46.4], [-2934.7, 5304.5, -46.3], [-2924.5, 5319.3, -47.9], [-2917, 5308, -48.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3029.9, 5166.7, -43.2], [-3039.9, 5173.6, -43.2], [-2991.9, 5242.5, -43.2], [-2984.9, 5231.8, -43.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2984.9, 5231.8, -43.2], [-2991.9, 5242.5, -43.2], [-2985, 5252.4, -44.3], [-2978, 5241.9, -43.8]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2978, 5241.9, -43.8], [-2985, 5252.4, -44.3], [-2941.4, 5314.9, -45.6], [-2934.7, 5304.5, -46.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2934.7, 5304.5, -46.3], [-2941.4, 5314.9, -45.6], [-2931.1, 5329.7, -47.7], [-2924.5, 5319.3, -47.9]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3039.9, 5173.6, -43.2], [-3050.1, 5180.6, -43.3], [-2998.4, 5252.8, -43.3], [-2991.9, 5242.5, -43.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2991.9, 5242.5, -43.2], [-2998.4, 5252.8, -43.3], [-2991.7, 5262.2, -44.4], [-2985, 5252.4, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2985, 5252.4, -44.3], [-2991.7, 5262.2, -44.4], [-2947.3, 5324.2, -45.2], [-2941.4, 5314.9, -45.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2941.4, 5314.9, -45.6], [-2947.3, 5324.2, -45.2], [-2936.8, 5338.8, -47.2], [-2931.1, 5329.7, -47.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3050.1, 5180.6, -43.3], [-3060.4, 5187.9, -43.3], [-3004.4, 5262.3, -43.3], [-2998.4, 5252.8, -43.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2998.4, 5252.8, -43.3], [-3004.4, 5262.3, -43.3], [-2997.8, 5271.2, -44.4], [-2991.7, 5262.2, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2991.7, 5262.2, -44.4], [-2997.8, 5271.2, -44.4], [-2952.2, 5332, -45.2], [-2947.3, 5324.2, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2947.3, 5324.2, -45.2], [-2952.2, 5332, -45.2], [-2941.4, 5346.4, -46.9], [-2936.8, 5338.8, -47.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3060.4, 5187.9, -43.3], [-3070.7, 5195.5, -43.3], [-3009.7, 5270.8, -43.3], [-3004.4, 5262.3, -43.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3004.4, 5262.3, -43.3], [-3009.7, 5270.8, -43.3], [-3003.2, 5278.8, -44.4], [-2997.8, 5271.2, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2997.8, 5271.2, -44.4], [-3003.2, 5278.8, -44.4], [-2955.5, 5337.7, -45.2], [-2952.2, 5332, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2952.2, 5332, -45.2], [-2955.5, 5337.7, -45.2], [-2944.2, 5351.7, -46.7], [-2941.4, 5346.4, -46.9]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3070.7, 5195.5, -43.3], [-3081.1, 5203.8, -43.3], [-3013.8, 5277.6, -43.3], [-3009.7, 5270.8, -43.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3009.7, 5270.8, -43.3], [-3013.8, 5277.6, -43.3], [-3007.4, 5284.6, -44.4], [-3003.2, 5278.8, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3003.2, 5278.8, -44.4], [-3007.4, 5284.6, -44.4], [-2956.7, 5340.1, -45.2], [-2955.5, 5337.7, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2955.5, 5337.7, -45.2], [-2956.7, 5340.1, -45.2], [-2944.6, 5353.4, -46.7], [-2944.2, 5351.7, -46.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3081.1, 5203.8, -43.3], [-3091.1, 5212.7, -43.4], [-3017.7, 5284.1, -43.4], [-3013.8, 5277.6, -43.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3013.8, 5277.6, -43.3], [-3017.7, 5284.1, -43.4], [-3011.5, 5290.1, -44.4], [-3007.4, 5284.6, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3007.4, 5284.6, -44.4], [-3011.5, 5290.1, -44.4], [-2957.8, 5342.3, -45.2], [-2956.7, 5340.1, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2956.7, 5340.1, -45.2], [-2957.8, 5342.3, -45.2], [-2944.9, 5354.9, -46.7], [-2944.6, 5353.4, -46.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3091.1, 5212.7, -43.4], [-3100.8, 5222.1, -43.4], [-3021.3, 5289.9, -43.4], [-3017.7, 5284.1, -43.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3017.7, 5284.1, -43.4], [-3021.3, 5289.9, -43.4], [-3015, 5295.3, -44.4], [-3011.5, 5290.1, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3011.5, 5290.1, -44.4], [-3015, 5295.3, -44.4], [-2958.4, 5343.6, -45.2], [-2957.8, 5342.3, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2957.8, 5342.3, -45.2], [-2958.4, 5343.6, -45.2], [-2944.7, 5355.3, -46.7], [-2944.9, 5354.9, -46.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3100.8, 5222.1, -43.4], [-3110.1, 5232.3, -43.4], [-3024.6, 5295.1, -43.4], [-3021.3, 5289.9, -43.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3021.3, 5289.9, -43.4], [-3024.6, 5295.1, -43.4], [-3017.9, 5300, -44.4], [-3015, 5295.3, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3015, 5295.3, -44.4], [-3017.9, 5300, -44.4], [-2958.3, 5343.8, -45.2], [-2958.4, 5343.6, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2958.4, 5343.6, -45.2], [-2958.3, 5343.8, -45.2], [-2943.8, 5354.4, -46.8], [-2944.7, 5355.3, -46.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3110.1, 5232.3, -43.4], [-3118.7, 5242.8, -43.4], [-3028.6, 5301.4, -43.4], [-3024.6, 5295.1, -43.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3024.6, 5295.1, -43.4], [-3028.6, 5301.4, -43.4], [-3021.6, 5305.9, -44.4], [-3017.9, 5300, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3017.9, 5300, -44.4], [-3021.6, 5305.9, -44.4], [-2959.8, 5346.1, -45.2], [-2958.3, 5343.8, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2958.3, 5343.8, -45.2], [-2959.8, 5346.1, -45.2], [-2944.7, 5355.9, -46.8], [-2943.8, 5354.4, -46.8]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3118.7, 5242.8, -43.4], [-3126.9, 5253.6, -43.5], [-3032.6, 5307.5, -43.5], [-3028.6, 5301.4, -43.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3028.6, 5301.4, -43.4], [-3032.6, 5307.5, -43.5], [-3025.1, 5311.8, -44.4], [-3021.6, 5305.9, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3021.6, 5305.9, -44.4], [-3025.1, 5311.8, -44.4], [-2961.2, 5348.4, -45.2], [-2959.8, 5346.1, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2959.8, 5346.1, -45.2], [-2961.2, 5348.4, -45.2], [-2945.6, 5357.3, -46.7], [-2944.7, 5355.9, -46.8]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3126.9, 5253.6, -43.5], [-3134.5, 5265.1, -43.5], [-3036.4, 5313.5, -43.5], [-3032.6, 5307.5, -43.5]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3032.6, 5307.5, -43.5], [-3036.4, 5313.5, -43.5], [-3028.5, 5317.4, -44.4], [-3025.1, 5311.8, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3025.1, 5311.8, -44.4], [-3028.5, 5317.4, -44.4], [-2962.4, 5350, -45.2], [-2961.2, 5348.4, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2961.2, 5348.4, -45.2], [-2962.4, 5350, -45.2], [-2946.3, 5358, -46.6], [-2945.6, 5357.3, -46.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3134.5, 5265.1, -43.5], [-3141.4, 5276.3, -43.5], [-3041.4, 5321.3, -43.5], [-3036.4, 5313.5, -43.5]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3036.4, 5313.5, -43.5], [-3041.4, 5321.3, -43.5], [-3033, 5325.1, -44.4], [-3028.5, 5317.4, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3028.5, 5317.4, -44.4], [-3033, 5325.1, -44.4], [-2965.9, 5355.3, -45.2], [-2962.4, 5350, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2962.4, 5350, -45.2], [-2965.9, 5355.3, -45.2], [-2949.5, 5362.7, -46.3], [-2946.3, 5358, -46.6]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3141.4, 5276.3, -43.5], [-3148, 5287.2, -43.5], [-3047.2, 5330.5, -43.5], [-3041.4, 5321.3, -43.5]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3041.4, 5321.3, -43.5], [-3047.2, 5330.5, -43.5], [-3038.5, 5334.2, -44.4], [-3033, 5325.1, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3033, 5325.1, -44.4], [-3038.5, 5334.2, -44.4], [-2971, 5363.2, -45.2], [-2965.9, 5355.3, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2965.9, 5355.3, -45.2], [-2971, 5363.2, -45.2], [-2951.7, 5371.5, -46.4], [-2949.5, 5362.7, -46.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3148, 5287.2, -43.5], [-3154.3, 5297.7, -43.5], [-3053.7, 5340.6, -43.5], [-3047.2, 5330.5, -43.5]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3047.2, 5330.5, -43.5], [-3053.7, 5340.6, -43.5], [-3044.7, 5344.5, -44.4], [-3038.5, 5334.2, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3038.5, 5334.2, -44.4], [-3044.7, 5344.5, -44.4], [-2977.3, 5373.1, -45.2], [-2971, 5363.2, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2971, 5363.2, -45.2], [-2977.3, 5373.1, -45.2], [-2955.3, 5382.6, -46.2], [-2951.7, 5371.5, -46.4]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3154.3, 5297.7, -43.5], [-3160.5, 5307.8, -43.5], [-3060.6, 5351.7, -43.5], [-3053.7, 5340.6, -43.5]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3053.7, 5340.6, -43.5], [-3060.6, 5351.7, -43.5], [-3051.5, 5355.7, -44.4], [-3044.7, 5344.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3044.7, 5344.5, -44.4], [-3051.5, 5355.7, -44.4], [-2984.9, 5385, -45.2], [-2977.3, 5373.1, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2977.3, 5373.1, -45.2], [-2984.9, 5385, -45.2], [-2957.4, 5397.1, -46.2], [-2955.3, 5382.6, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3160.5, 5307.8, -43.5], [-3166.8, 5317.3, -43.6], [-3068.2, 5363.7, -43.6], [-3060.6, 5351.7, -43.5]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3060.6, 5351.7, -43.5], [-3068.2, 5363.7, -43.6], [-3059, 5368.1, -44.4], [-3051.5, 5355.7, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3051.5, 5355.7, -44.4], [-3059, 5368.1, -44.4], [-2993.6, 5398.8, -45.2], [-2984.9, 5385, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2984.9, 5385, -45.2], [-2993.6, 5398.8, -45.2], [-2961.1, 5414.2, -46.1], [-2957.4, 5397.1, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3166.8, 5317.3, -43.6], [-3173.4, 5327.2, -43.6], [-3075, 5374.6, -43.6], [-3068.2, 5363.7, -43.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3068.2, 5363.7, -43.6], [-3075, 5374.6, -43.6], [-3065.7, 5379.1, -44.4], [-3059, 5368.1, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3059, 5368.1, -44.4], [-3065.7, 5379.1, -44.4], [-3001, 5410.4, -45.2], [-2993.6, 5398.8, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-2993.6, 5398.8, -45.2], [-3001, 5410.4, -45.2], [-2963.1, 5428.6, -46], [-2961.1, 5414.2, -46.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3173.4, 5327.2, -43.6], [-3180.1, 5337.3, -43.6], [-3081.6, 5385.1, -43.6], [-3075, 5374.6, -43.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3075, 5374.6, -43.6], [-3081.6, 5385.1, -43.6], [-3072.1, 5389.7, -44.4], [-3065.7, 5379.1, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3065.7, 5379.1, -44.4], [-3072.1, 5389.7, -44.4], [-3007.7, 5420.9, -45.2], [-3001, 5410.4, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3001, 5410.4, -45.2], [-3007.7, 5420.9, -45.2], [-2964.5, 5441.8, -46], [-2963.1, 5428.6, -46]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3180.1, 5337.3, -43.6], [-3186.7, 5347.3, -43.6], [-3088.3, 5395.6, -43.6], [-3081.6, 5385.1, -43.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3081.6, 5385.1, -43.6], [-3088.3, 5395.6, -43.6], [-3078.6, 5400.4, -44.4], [-3072.1, 5389.7, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3072.1, 5389.7, -44.4], [-3078.6, 5400.4, -44.4], [-3014.6, 5431.8, -45.2], [-3007.7, 5420.9, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3007.7, 5420.9, -45.2], [-3014.6, 5431.8, -45.2], [-2968.9, 5454.3, -46.1], [-2964.5, 5441.8, -46]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3186.7, 5347.3, -43.6], [-3193.4, 5357.2, -43.6], [-3095, 5406.4, -43.6], [-3088.3, 5395.6, -43.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3088.3, 5395.6, -43.6], [-3095, 5406.4, -43.6], [-3085.2, 5411.3, -44.4], [-3078.6, 5400.4, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3078.6, 5400.4, -44.4], [-3085.2, 5411.3, -44.4], [-3021.8, 5443.1, -45.2], [-3014.6, 5431.8, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3014.6, 5431.8, -45.2], [-3021.8, 5443.1, -45.2], [-2973.5, 5467.2, -46.2], [-2968.9, 5454.3, -46.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3193.4, 5357.2, -43.6], [-3200, 5366.9, -43.6], [-3102.3, 5417.1, -43.6], [-3095, 5406.4, -43.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3095, 5406.4, -43.6], [-3102.3, 5417.1, -43.6], [-3091.9, 5422.4, -44.4], [-3085.2, 5411.3, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3085.2, 5411.3, -44.4], [-3091.9, 5422.4, -44.4], [-3029.2, 5454.7, -45.2], [-3021.8, 5443.1, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3021.8, 5443.1, -45.2], [-3029.2, 5454.7, -45.2], [-2978.5, 5480.7, -46.3], [-2973.5, 5467.2, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3200, 5366.9, -43.6], [-3206.6, 5376.4, -43.6], [-3109.8, 5427.8, -43.6], [-3102.3, 5417.1, -43.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3102.3, 5417.1, -43.6], [-3109.8, 5427.8, -43.6], [-3098.7, 5433.7, -44.4], [-3091.9, 5422.4, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3091.9, 5422.4, -44.4], [-3098.7, 5433.7, -44.4], [-3036.8, 5466.6, -45.2], [-3029.2, 5454.7, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3029.2, 5454.7, -45.2], [-3036.8, 5466.6, -45.2], [-2983.8, 5494.8, -46.4], [-2978.5, 5480.7, -46.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3206.6, 5376.4, -43.6], [-3213.3, 5386.3, -43.7], [-3117, 5438.1, -43.7], [-3109.8, 5427.8, -43.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3109.8, 5427.8, -43.6], [-3117, 5438.1, -43.7], [-3106.2, 5443.9, -44.4], [-3098.7, 5433.7, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3098.7, 5433.7, -44.4], [-3106.2, 5443.9, -44.4], [-3044.1, 5477.4, -45.2], [-3036.8, 5466.6, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3036.8, 5466.6, -45.2], [-3044.1, 5477.4, -45.2], [-2988.6, 5507.2, -46.3], [-2983.8, 5494.8, -46.4]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3213.3, 5386.3, -43.7], [-3220.1, 5396.3, -43.7], [-3124, 5448.1, -43.7], [-3117, 5438.1, -43.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3117, 5438.1, -43.7], [-3124, 5448.1, -43.7], [-3113.7, 5453.7, -44.4], [-3106.2, 5443.9, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3106.2, 5443.9, -44.4], [-3113.7, 5453.7, -44.4], [-3051.7, 5487.2, -45.2], [-3044.1, 5477.4, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3044.1, 5477.4, -45.2], [-3051.7, 5487.2, -45.2], [-2993.6, 5518.5, -46.4], [-2988.6, 5507.2, -46.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3220.1, 5396.3, -43.7], [-3226.5, 5406.1, -43.7], [-3131.3, 5458.6, -43.7], [-3124, 5448.1, -43.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3124, 5448.1, -43.7], [-3131.3, 5458.6, -43.7], [-3121.6, 5463.9, -44.4], [-3113.7, 5453.7, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3113.7, 5453.7, -44.4], [-3121.6, 5463.9, -44.4], [-3060, 5497.9, -45.2], [-3051.7, 5487.2, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3051.7, 5487.2, -45.2], [-3060, 5497.9, -45.2], [-3004.8, 5528.4, -46.2], [-2993.6, 5518.5, -46.4]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3226.5, 5406.1, -43.7], [-3232.9, 5415.4, -43.7], [-3138.9, 5469.4, -43.7], [-3131.3, 5458.6, -43.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3131.3, 5458.6, -43.7], [-3138.9, 5469.4, -43.7], [-3130, 5474.6, -44.4], [-3121.6, 5463.9, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3121.6, 5463.9, -44.4], [-3130, 5474.6, -44.4], [-3069, 5509.7, -45.2], [-3060, 5497.9, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3060, 5497.9, -45.2], [-3069, 5509.7, -45.2], [-3014.4, 5541.1, -46.4], [-3004.8, 5528.4, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3232.9, 5415.4, -43.7], [-3239, 5424.2, -43.7], [-3146.8, 5480.7, -43.7], [-3138.9, 5469.4, -43.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3138.9, 5469.4, -43.7], [-3146.8, 5480.7, -43.7], [-3138.6, 5485.7, -44.4], [-3130, 5474.6, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3130, 5474.6, -44.4], [-3138.6, 5485.7, -44.4], [-3078.8, 5522.4, -45.2], [-3069, 5509.7, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3069, 5509.7, -45.2], [-3078.8, 5522.4, -45.2], [-3027.6, 5553.7, -46.2], [-3014.4, 5541.1, -46.4]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3239, 5424.2, -43.7], [-3245.1, 5432.4, -43.7], [-3155, 5492.4, -43.7], [-3146.8, 5480.7, -43.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3146.8, 5480.7, -43.7], [-3155, 5492.4, -43.7], [-3147.6, 5497.3, -44.4], [-3138.6, 5485.7, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3138.6, 5485.7, -44.4], [-3147.6, 5497.3, -44.4], [-3089.3, 5536.1, -45.2], [-3078.8, 5522.4, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3078.8, 5522.4, -45.2], [-3089.3, 5536.1, -45.2], [-3039.4, 5569.3, -46.5], [-3027.6, 5553.7, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3245.1, 5432.4, -43.7], [-3251, 5440.3, -43.7], [-3164.8, 5503.4, -43.7], [-3155, 5492.4, -43.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3155, 5492.4, -43.7], [-3164.8, 5503.4, -43.7], [-3156.9, 5509.2, -44.4], [-3147.6, 5497.3, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3147.6, 5497.3, -44.4], [-3156.9, 5509.2, -44.4], [-3100.4, 5550.5, -45.2], [-3089.3, 5536.1, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3089.3, 5536.1, -45.2], [-3100.4, 5550.5, -45.2], [-3054.4, 5584.2, -46.3], [-3039.4, 5569.3, -46.5]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3251, 5440.3, -43.7], [-3257.4, 5448.3, -43.8], [-3174.9, 5513.5, -43.8], [-3164.8, 5503.4, -43.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3164.8, 5503.4, -43.7], [-3174.9, 5513.5, -43.8], [-3165.8, 5520.7, -44.4], [-3156.9, 5509.2, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3156.9, 5509.2, -44.4], [-3165.8, 5520.7, -44.4], [-3110.9, 5564.1, -45.2], [-3100.4, 5550.5, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3100.4, 5550.5, -45.2], [-3110.9, 5564.1, -45.2], [-3068.6, 5597.6, -46.2], [-3054.4, 5584.2, -46.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3257.4, 5448.3, -43.8], [-3263.9, 5456.4, -43.8], [-3184.7, 5523.4, -43.8], [-3174.9, 5513.5, -43.8]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3174.9, 5513.5, -43.8], [-3184.7, 5523.4, -43.8], [-3174.5, 5532, -44.4], [-3165.8, 5520.7, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3165.8, 5520.7, -44.4], [-3174.5, 5532, -44.4], [-3121.1, 5577.1, -45.2], [-3110.9, 5564.1, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3110.9, 5564.1, -45.2], [-3121.1, 5577.1, -45.2], [-3082.1, 5610, -46.4], [-3068.6, 5597.6, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3263.9, 5456.4, -43.8], [-3270.8, 5464.6, -43.8], [-3194.3, 5533, -43.8], [-3184.7, 5523.4, -43.8]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3184.7, 5523.4, -43.8], [-3194.3, 5533, -43.8], [-3183, 5543.1, -44.4], [-3174.5, 5532, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3174.5, 5532, -44.4], [-3183, 5543.1, -44.4], [-3130.9, 5589.7, -45.2], [-3121.1, 5577.1, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3121.1, 5577.1, -45.2], [-3130.9, 5589.7, -45.2], [-3097.3, 5619.7, -46.1], [-3082.1, 5610, -46.4]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3270.8, 5464.6, -43.8], [-3277.9, 5472.8, -43.8], [-3203.7, 5542.5, -43.8], [-3194.3, 5533, -43.8]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3194.3, 5533, -43.8], [-3203.7, 5542.5, -43.8], [-3191.4, 5554, -44.4], [-3183, 5543.1, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3183, 5543.1, -44.4], [-3191.4, 5554, -44.4], [-3140.4, 5601.9, -45.2], [-3130.9, 5589.7, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3130.9, 5589.7, -45.2], [-3140.4, 5601.9, -45.2], [-3109.8, 5630.7, -46.2], [-3097.3, 5619.7, -46.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3277.9, 5472.8, -43.8], [-3285.2, 5481.1, -43.8], [-3213, 5551.8, -43.8], [-3203.7, 5542.5, -43.8]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3203.7, 5542.5, -43.8], [-3213, 5551.8, -43.8], [-3199.7, 5564.8, -44.4], [-3191.4, 5554, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3191.4, 5554, -44.4], [-3199.7, 5564.8, -44.4], [-3149.6, 5613.8, -45.2], [-3140.4, 5601.9, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3140.4, 5601.9, -45.2], [-3149.6, 5613.8, -45.2], [-3121.8, 5641.1, -46.3], [-3109.8, 5630.7, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3285.2, 5481.1, -43.8], [-3292.9, 5489.3, -43.9], [-3222.2, 5561, -43.9], [-3213, 5551.8, -43.8]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3213, 5551.8, -43.8], [-3222.2, 5561, -43.9], [-3207.9, 5575.4, -44.4], [-3199.7, 5564.8, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3199.7, 5564.8, -44.4], [-3207.9, 5575.4, -44.4], [-3158.6, 5625.3, -45.2], [-3149.6, 5613.8, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3149.6, 5613.8, -45.2], [-3158.6, 5625.3, -45.2], [-3133.3, 5651, -46.4], [-3121.8, 5641.1, -46.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3292.9, 5489.3, -43.9], [-3300.5, 5497.2, -43.9], [-3232.6, 5569.3, -43.9], [-3222.2, 5561, -43.9]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3222.2, 5561, -43.9], [-3232.6, 5569.3, -43.9], [-3216.4, 5586.5, -44.4], [-3207.9, 5575.4, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3207.9, 5575.4, -44.4], [-3216.4, 5586.5, -44.4], [-3168.2, 5637.6, -45.2], [-3158.6, 5625.3, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3158.6, 5625.3, -45.2], [-3168.2, 5637.6, -45.2], [-3147.6, 5659.4, -46.2], [-3133.3, 5651, -46.4]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3300.5, 5497.2, -43.9], [-3307.9, 5504.6, -43.9], [-3243.7, 5577.5, -43.9], [-3232.6, 5569.3, -43.9]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3232.6, 5569.3, -43.9], [-3243.7, 5577.5, -43.9], [-3225.4, 5598.3, -44.4], [-3216.4, 5586.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3216.4, 5586.5, -44.4], [-3225.4, 5598.3, -44.4], [-3178.9, 5651.1, -45.2], [-3168.2, 5637.6, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3168.2, 5637.6, -45.2], [-3178.9, 5651.1, -45.2], [-3163, 5669.1, -46.1], [-3147.6, 5659.4, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3307.9, 5504.6, -43.9], [-3315.8, 5511.2, -43.9], [-3254.8, 5585.9, -43.9], [-3243.7, 5577.5, -43.9]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3243.7, 5577.5, -43.9], [-3254.8, 5585.9, -43.9], [-3234.7, 5610.6, -44.4], [-3225.4, 5598.3, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3225.4, 5598.3, -44.4], [-3234.7, 5610.6, -44.4], [-3190, 5665.3, -45.2], [-3178.9, 5651.1, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3178.9, 5651.1, -45.2], [-3190, 5665.3, -45.2], [-3178.6, 5679.2, -46], [-3163, 5669.1, -46.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3315.8, 5511.2, -43.9], [-3324.4, 5517, -43.9], [-3265.8, 5594.1, -43.9], [-3254.8, 5585.9, -43.9]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3254.8, 5585.9, -43.9], [-3265.8, 5594.1, -43.9], [-3244, 5622.8, -44.4], [-3234.7, 5610.6, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3234.7, 5610.6, -44.4], [-3244, 5622.8, -44.4], [-3201.1, 5679.3, -45.2], [-3190, 5665.3, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3190, 5665.3, -45.2], [-3201.1, 5679.3, -45.2], [-3190.2, 5693.6, -46.6], [-3178.6, 5679.2, -46]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3324.4, 5517, -43.9], [-3333.2, 5522.6, -44], [-3276.8, 5602.2, -44], [-3265.8, 5594.1, -43.9]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3265.8, 5594.1, -43.9], [-3276.8, 5602.2, -44], [-3253.4, 5635.3, -44.4], [-3244, 5622.8, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3244, 5622.8, -44.4], [-3253.4, 5635.3, -44.4], [-3212.2, 5693.4, -45.2], [-3201.1, 5679.3, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3201.1, 5679.3, -45.2], [-3212.2, 5693.4, -45.2], [-3201.8, 5708, -47.1], [-3190.2, 5693.6, -46.6]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3333.2, 5522.6, -44], [-3342.4, 5527.9, -44], [-3287.7, 5610.3, -44], [-3276.8, 5602.2, -44]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3276.8, 5602.2, -44], [-3287.7, 5610.3, -44], [-3262.8, 5647.8, -44.4], [-3253.4, 5635.3, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3253.4, 5635.3, -44.4], [-3262.8, 5647.8, -44.4], [-3223.3, 5707.3, -45.4], [-3212.2, 5693.4, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3212.2, 5693.4, -45.2], [-3223.3, 5707.3, -45.4], [-3213.3, 5722.3, -47.6], [-3201.8, 5708, -47.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3342.4, 5527.9, -44], [-3352, 5533.3, -44], [-3298.7, 5617.5, -44], [-3287.7, 5610.3, -44]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3287.7, 5610.3, -44], [-3298.7, 5617.5, -44], [-3272.1, 5659.4, -44.4], [-3262.8, 5647.8, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3262.8, 5647.8, -44.4], [-3272.1, 5659.4, -44.4], [-3234.8, 5718.3, -45.4], [-3223.3, 5707.3, -45.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3223.3, 5707.3, -45.4], [-3234.8, 5718.3, -45.4], [-3225.2, 5733.5, -47.3], [-3213.3, 5722.3, -47.6]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3352, 5533.3, -44], [-3361.7, 5539.1, -44], [-3309.7, 5624, -44], [-3298.7, 5617.5, -44]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3298.7, 5617.5, -44], [-3309.7, 5624, -44], [-3283.1, 5667.6, -44.4], [-3272.1, 5659.4, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3272.1, 5659.4, -44.4], [-3283.1, 5667.6, -44.4], [-3246.7, 5727.2, -45.2], [-3234.8, 5718.3, -45.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3234.8, 5718.3, -45.4], [-3246.7, 5727.2, -45.2], [-3237.3, 5742.6, -46.8], [-3225.2, 5733.5, -47.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3361.7, 5539.1, -44], [-3371.2, 5545.6, -44.1], [-3320.6, 5630.4, -44.1], [-3309.7, 5624, -44]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3309.7, 5624, -44], [-3320.6, 5630.4, -44.1], [-3293.7, 5675.6, -44.4], [-3283.1, 5667.6, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3283.1, 5667.6, -44.4], [-3293.7, 5675.6, -44.4], [-3258, 5735.6, -45.2], [-3246.7, 5727.2, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3246.7, 5727.2, -45.2], [-3258, 5735.6, -45.2], [-3248.7, 5751.1, -46.3], [-3237.3, 5742.6, -46.8]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3371.2, 5545.6, -44.1], [-3380.9, 5552.1, -44.1], [-3331.4, 5636.8, -44.1], [-3320.6, 5630.4, -44.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3320.6, 5630.4, -44.1], [-3331.4, 5636.8, -44.1], [-3304.1, 5683.4, -44.4], [-3293.7, 5675.6, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3293.7, 5675.6, -44.4], [-3304.1, 5683.4, -44.4], [-3268.7, 5743.7, -45.2], [-3258, 5735.6, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3258, 5735.6, -45.2], [-3268.7, 5743.7, -45.2], [-3258.1, 5761.8, -46.2], [-3248.7, 5751.1, -46.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3380.9, 5552.1, -44.1], [-3390.8, 5558.7, -44.1], [-3342, 5643.1, -44.1], [-3331.4, 5636.8, -44.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3331.4, 5636.8, -44.1], [-3342, 5643.1, -44.1], [-3314.2, 5691, -44.4], [-3304.1, 5683.4, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3304.1, 5683.4, -44.4], [-3314.2, 5691, -44.4], [-3279.1, 5751.5, -45.2], [-3268.7, 5743.7, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3268.7, 5743.7, -45.2], [-3279.1, 5751.5, -45.2], [-3267.1, 5772.3, -46], [-3258.1, 5761.8, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3390.8, 5558.7, -44.1], [-3400.8, 5565.4, -44.1], [-3352.5, 5649.3, -44.1], [-3342, 5643.1, -44.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3342, 5643.1, -44.1], [-3352.5, 5649.3, -44.1], [-3324.1, 5698.4, -44.4], [-3314.2, 5691, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3314.2, 5691, -44.4], [-3324.1, 5698.4, -44.4], [-3289.2, 5759, -45.2], [-3279.1, 5751.5, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3279.1, 5751.5, -45.2], [-3289.2, 5759, -45.2], [-3274.2, 5785, -46.2], [-3267.1, 5772.3, -46]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3400.8, 5565.4, -44.1], [-3410.9, 5572.2, -44.2], [-3362.9, 5655.3, -44.2], [-3352.5, 5649.3, -44.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3352.5, 5649.3, -44.1], [-3362.9, 5655.3, -44.2], [-3333.8, 5705.7, -44.4], [-3324.1, 5698.4, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3324.1, 5698.4, -44.4], [-3333.8, 5705.7, -44.4], [-3298.8, 5766.3, -45.2], [-3289.2, 5759, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3289.2, 5759, -45.2], [-3298.8, 5766.3, -45.2], [-3282.3, 5794.9, -46.2], [-3274.2, 5785, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3410.9, 5572.2, -44.2], [-3421, 5579.2, -44.2], [-3373.4, 5661.1, -44.2], [-3362.9, 5655.3, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3362.9, 5655.3, -44.2], [-3373.4, 5661.1, -44.2], [-3343.4, 5712.8, -44.4], [-3333.8, 5705.7, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3333.8, 5705.7, -44.4], [-3343.4, 5712.8, -44.4], [-3308.2, 5773.4, -45.2], [-3298.8, 5766.3, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3298.8, 5766.3, -45.2], [-3308.2, 5773.4, -45.2], [-3293.1, 5799.3, -46.2], [-3282.3, 5794.9, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3421, 5579.2, -44.2], [-3430.7, 5586.4, -44.2], [-3384.1, 5667, -44.2], [-3373.4, 5661.1, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3373.4, 5661.1, -44.2], [-3384.1, 5667, -44.2], [-3353.3, 5720.3, -44.4], [-3343.4, 5712.8, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3343.4, 5712.8, -44.4], [-3353.3, 5720.3, -44.4], [-3318.3, 5780.9, -45.2], [-3308.2, 5773.4, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3308.2, 5773.4, -45.2], [-3318.3, 5780.9, -45.2], [-3306.3, 5801.7, -46.1], [-3293.1, 5799.3, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3430.7, 5586.4, -44.2], [-3440.3, 5593.6, -44.2], [-3394.9, 5673, -44.2], [-3384.1, 5667, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3384.1, 5667, -44.2], [-3394.9, 5673, -44.2], [-3363.5, 5727.9, -44.4], [-3353.3, 5720.3, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3353.3, 5720.3, -44.4], [-3363.5, 5727.9, -44.4], [-3328.7, 5788.7, -45.2], [-3318.3, 5780.9, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3318.3, 5780.9, -45.2], [-3328.7, 5788.7, -45.2], [-3318.3, 5806.9, -46.2], [-3306.3, 5801.7, -46.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3440.3, 5593.6, -44.2], [-3449.9, 5600.8, -44.2], [-3405.6, 5678.9, -44.2], [-3394.9, 5673, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3394.9, 5673, -44.2], [-3405.6, 5678.9, -44.2], [-3373.5, 5735.5, -44.4], [-3363.5, 5727.9, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3363.5, 5727.9, -44.4], [-3373.5, 5735.5, -44.4], [-3339, 5796.4, -45.2], [-3328.7, 5788.7, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3328.7, 5788.7, -45.2], [-3339, 5796.4, -45.2], [-3330.1, 5812.1, -46.3], [-3318.3, 5806.9, -46.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3449.9, 5600.8, -44.2], [-3459.6, 5608, -44.2], [-3416.3, 5684.8, -44.2], [-3405.6, 5678.9, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3405.6, 5678.9, -44.2], [-3416.3, 5684.8, -44.2], [-3383.6, 5743, -44.4], [-3373.5, 5735.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3373.5, 5735.5, -44.4], [-3383.6, 5743, -44.4], [-3349.2, 5804.1, -45.2], [-3339, 5796.4, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3339, 5796.4, -45.2], [-3349.2, 5804.1, -45.2], [-3340.4, 5819.8, -46.7], [-3330.1, 5812.1, -46.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3459.6, 5608, -44.2], [-3469.3, 5615.2, -44.2], [-3427, 5690.8, -44.2], [-3416.3, 5684.8, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3416.3, 5684.8, -44.2], [-3427, 5690.8, -44.2], [-3393.6, 5750.5, -44.4], [-3383.6, 5743, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3383.6, 5743, -44.4], [-3393.6, 5750.5, -44.4], [-3359.4, 5811.7, -45.2], [-3349.2, 5804.1, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3349.2, 5804.1, -45.2], [-3359.4, 5811.7, -45.2], [-3350.6, 5827.4, -47], [-3340.4, 5819.8, -46.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3469.3, 5615.2, -44.2], [-3479, 5622.5, -44.2], [-3437.7, 5696.7, -44.2], [-3427, 5690.8, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3427, 5690.8, -44.2], [-3437.7, 5696.7, -44.2], [-3403.6, 5758, -44.4], [-3393.6, 5750.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3393.6, 5750.5, -44.4], [-3403.6, 5758, -44.4], [-3369.5, 5819.3, -45.5], [-3359.4, 5811.7, -45.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3359.4, 5811.7, -45.2], [-3369.5, 5819.3, -45.5], [-3360.7, 5835.1, -47.3], [-3350.6, 5827.4, -47]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3479, 5622.5, -44.2], [-3488.8, 5629.6, -44.2], [-3448.4, 5702.6, -44.2], [-3437.7, 5696.7, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3437.7, 5696.7, -44.2], [-3448.4, 5702.6, -44.2], [-3413.6, 5765.5, -44.4], [-3403.6, 5758, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3403.6, 5758, -44.4], [-3413.6, 5765.5, -44.4], [-3379.6, 5826.9, -45.7], [-3369.5, 5819.3, -45.5]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3369.5, 5819.3, -45.5], [-3379.6, 5826.9, -45.7], [-3370.9, 5842.6, -47.5], [-3360.7, 5835.1, -47.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3488.8, 5629.6, -44.2], [-3498.6, 5636.7, -44.2], [-3459.1, 5708.5, -44.2], [-3448.4, 5702.6, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3448.4, 5702.6, -44.2], [-3459.1, 5708.5, -44.2], [-3423.5, 5773, -44.4], [-3413.6, 5765.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3413.6, 5765.5, -44.4], [-3423.5, 5773, -44.4], [-3389.7, 5834.5, -46], [-3379.6, 5826.9, -45.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3379.6, 5826.9, -45.7], [-3389.7, 5834.5, -46], [-3381, 5850.2, -47.8], [-3370.9, 5842.6, -47.5]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3498.6, 5636.7, -44.2], [-3508.5, 5643.7, -44.3], [-3469.8, 5714.3, -44.3], [-3459.1, 5708.5, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3459.1, 5708.5, -44.2], [-3469.8, 5714.3, -44.3], [-3433.5, 5780.4, -44.4], [-3423.5, 5773, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3423.5, 5773, -44.4], [-3433.5, 5780.4, -44.4], [-3399.7, 5842, -46.4], [-3389.7, 5834.5, -46]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3389.7, 5834.5, -46], [-3399.7, 5842, -46.4], [-3391, 5857.8, -48], [-3381, 5850.2, -47.8]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3508.5, 5643.7, -44.3], [-3518.4, 5650.7, -44.3], [-3480.4, 5720.2, -44.3], [-3469.8, 5714.3, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3469.8, 5714.3, -44.3], [-3480.4, 5720.2, -44.3], [-3443.4, 5787.9, -44.4], [-3433.5, 5780.4, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3433.5, 5780.4, -44.4], [-3443.4, 5787.9, -44.4], [-3409.7, 5849.5, -46.7], [-3399.7, 5842, -46.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3399.7, 5842, -46.4], [-3409.7, 5849.5, -46.7], [-3401.1, 5865.3, -48.3], [-3391, 5857.8, -48]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3518.4, 5650.7, -44.3], [-3528.4, 5657.5, -44.3], [-3491.1, 5726, -44.3], [-3480.4, 5720.2, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3480.4, 5720.2, -44.3], [-3491.1, 5726, -44.3], [-3453.4, 5795.3, -44.4], [-3443.4, 5787.9, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3443.4, 5787.9, -44.4], [-3453.4, 5795.3, -44.4], [-3419.7, 5857, -47], [-3409.7, 5849.5, -46.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3409.7, 5849.5, -46.7], [-3419.7, 5857, -47], [-3411.1, 5872.8, -48.2], [-3401.1, 5865.3, -48.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3528.4, 5657.5, -44.3], [-3538.5, 5664.1, -44.3], [-3501.8, 5731.9, -44.3], [-3491.1, 5726, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3491.1, 5726, -44.3], [-3501.8, 5731.9, -44.3], [-3463.3, 5802.7, -44.4], [-3453.4, 5795.3, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3453.4, 5795.3, -44.4], [-3463.3, 5802.7, -44.4], [-3429.8, 5864.5, -47.1], [-3419.7, 5857, -47]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3419.7, 5857, -47], [-3429.8, 5864.5, -47.1], [-3421.2, 5880.4, -48.2], [-3411.1, 5872.8, -48.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3538.5, 5664.1, -44.3], [-3548.7, 5670.7, -44.3], [-3512.4, 5737.7, -44.3], [-3501.8, 5731.9, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3501.8, 5731.9, -44.3], [-3512.4, 5737.7, -44.3], [-3473.6, 5809.5, -44.4], [-3463.3, 5802.7, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3463.3, 5802.7, -44.4], [-3473.6, 5809.5, -44.4], [-3440.2, 5871.1, -47], [-3429.8, 5864.5, -47.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3429.8, 5864.5, -47.1], [-3440.2, 5871.1, -47], [-3431.7, 5887, -48], [-3421.2, 5880.4, -48.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3548.7, 5670.7, -44.3], [-3558.9, 5677.1, -44.3], [-3523.1, 5743.6, -44.3], [-3512.4, 5737.7, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3512.4, 5737.7, -44.3], [-3523.1, 5743.6, -44.3], [-3484.1, 5815.8, -44.4], [-3473.6, 5809.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3473.6, 5809.5, -44.4], [-3484.1, 5815.8, -44.4], [-3450.9, 5877.5, -46.9], [-3440.2, 5871.1, -47]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3440.2, 5871.1, -47], [-3450.9, 5877.5, -46.9], [-3442.4, 5893.4, -47.9], [-3431.7, 5887, -48]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3558.9, 5677.1, -44.3], [-3569.2, 5683.4, -44.3], [-3533.9, 5749.5, -44.3], [-3523.1, 5743.6, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3523.1, 5743.6, -44.3], [-3533.9, 5749.5, -44.3], [-3494.9, 5822.3, -44.4], [-3484.1, 5815.8, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3484.1, 5815.8, -44.4], [-3494.9, 5822.3, -44.4], [-3461.8, 5884.1, -46.8], [-3450.9, 5877.5, -46.9]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3450.9, 5877.5, -46.9], [-3461.8, 5884.1, -46.8], [-3453.3, 5899.9, -47.7], [-3442.4, 5893.4, -47.9]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3569.2, 5683.4, -44.3], [-3579.6, 5689.5, -44.3], [-3544.6, 5755.4, -44.3], [-3533.9, 5749.5, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3533.9, 5749.5, -44.3], [-3544.6, 5755.4, -44.3], [-3505.6, 5828.7, -44.4], [-3494.9, 5822.3, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3494.9, 5822.3, -44.4], [-3505.6, 5828.7, -44.4], [-3472.8, 5890.6, -46.7], [-3461.8, 5884.1, -46.8]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3461.8, 5884.1, -46.8], [-3472.8, 5890.6, -46.7], [-3464.3, 5906.5, -47.6], [-3453.3, 5899.9, -47.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3579.6, 5689.5, -44.3], [-3590, 5695.5, -44.3], [-3555.3, 5761.2, -44.3], [-3544.6, 5755.4, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3544.6, 5755.4, -44.3], [-3555.3, 5761.2, -44.3], [-3516.3, 5835.2, -44.4], [-3505.6, 5828.7, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3505.6, 5828.7, -44.4], [-3516.3, 5835.2, -44.4], [-3483.7, 5897.2, -46.5], [-3472.8, 5890.6, -46.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3472.8, 5890.6, -46.7], [-3483.7, 5897.2, -46.5], [-3475.3, 5913.1, -47.4], [-3464.3, 5906.5, -47.6]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3590, 5695.5, -44.3], [-3600.5, 5701.4, -44.3], [-3566.1, 5767, -44.3], [-3555.3, 5761.2, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3555.3, 5761.2, -44.3], [-3566.1, 5767, -44.3], [-3527, 5841.6, -44.4], [-3516.3, 5835.2, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3516.3, 5835.2, -44.4], [-3527, 5841.6, -44.4], [-3494.5, 5903.7, -46.4], [-3483.7, 5897.2, -46.5]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3483.7, 5897.2, -46.5], [-3494.5, 5903.7, -46.4], [-3486.1, 5919.6, -47.3], [-3475.3, 5913.1, -47.4]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3600.5, 5701.4, -44.3], [-3611.1, 5707.1, -44.3], [-3576.8, 5772.9, -44.3], [-3566.1, 5767, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3566.1, 5767, -44.3], [-3576.8, 5772.9, -44.3], [-3537.7, 5848, -44.4], [-3527, 5841.6, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3527, 5841.6, -44.4], [-3537.7, 5848, -44.4], [-3505.3, 5910.1, -46.2], [-3494.5, 5903.7, -46.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3494.5, 5903.7, -46.4], [-3505.3, 5910.1, -46.2], [-3496.9, 5926.1, -47.2], [-3486.1, 5919.6, -47.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3611.1, 5707.1, -44.3], [-3621.8, 5712.8, -44.3], [-3587.5, 5778.7, -44.3], [-3576.8, 5772.9, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3576.8, 5772.9, -44.3], [-3587.5, 5778.7, -44.3], [-3548.3, 5854.3, -44.4], [-3537.7, 5848, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3537.7, 5848, -44.4], [-3548.3, 5854.3, -44.4], [-3516, 5916.5, -46.1], [-3505.3, 5910.1, -46.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3505.3, 5910.1, -46.2], [-3516, 5916.5, -46.1], [-3507.7, 5932.5, -47], [-3496.9, 5926.1, -47.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3621.8, 5712.8, -44.3], [-3632.4, 5718.4, -44.3], [-3598.2, 5784.5, -44.3], [-3587.5, 5778.7, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3587.5, 5778.7, -44.3], [-3598.2, 5784.5, -44.3], [-3558.8, 5860.6, -44.4], [-3548.3, 5854.3, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3548.3, 5854.3, -44.4], [-3558.8, 5860.6, -44.4], [-3526.5, 5922.9, -45.9], [-3516, 5916.5, -46.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3516, 5916.5, -46.1], [-3526.5, 5922.9, -45.9], [-3518.3, 5938.9, -47.1], [-3507.7, 5932.5, -47]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3632.4, 5718.4, -44.3], [-3643.2, 5723.9, -44.3], [-3608.9, 5790.3, -44.3], [-3598.2, 5784.5, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3598.2, 5784.5, -44.3], [-3608.9, 5790.3, -44.3], [-3569.2, 5866.9, -44.4], [-3558.8, 5860.6, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3558.8, 5860.6, -44.4], [-3569.2, 5866.9, -44.4], [-3537, 5929.2, -45.7], [-3526.5, 5922.9, -45.9]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3526.5, 5922.9, -45.9], [-3537, 5929.2, -45.7], [-3528.8, 5945.2, -47.4], [-3518.3, 5938.9, -47.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3643.2, 5723.9, -44.3], [-3653.9, 5729.5, -44.3], [-3619.5, 5796.1, -44.3], [-3608.9, 5790.3, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3608.9, 5790.3, -44.3], [-3619.5, 5796.1, -44.3], [-3579.6, 5873.2, -44.4], [-3569.2, 5866.9, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3569.2, 5866.9, -44.4], [-3579.6, 5873.2, -44.4], [-3547.4, 5935.4, -45.6], [-3537, 5929.2, -45.7]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3537, 5929.2, -45.7], [-3547.4, 5935.4, -45.6], [-3539.2, 5951.4, -47.7], [-3528.8, 5945.2, -47.4]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3653.9, 5729.5, -44.3], [-3664.6, 5735.1, -44.3], [-3630.2, 5801.9, -44.3], [-3619.5, 5796.1, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3619.5, 5796.1, -44.3], [-3630.2, 5801.9, -44.3], [-3590.1, 5879.5, -44.3], [-3579.6, 5873.2, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3579.6, 5873.2, -44.4], [-3590.1, 5879.5, -44.3], [-3558, 5941.8, -45.8], [-3547.4, 5935.4, -45.6]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3547.4, 5935.4, -45.6], [-3558, 5941.8, -45.8], [-3549.8, 5957.8, -48], [-3539.2, 5951.4, -47.7]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3664.6, 5735.1, -44.3], [-3675.4, 5740.6, -44.3], [-3640.9, 5807.7, -44.3], [-3630.2, 5801.9, -44.3]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3671.1, 5722.6], [-3681.7, 5728.1], [-3675.4, 5740.6, -44.3], [-3664.6, 5735.1, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3630.2, 5801.9, -44.3], [-3640.9, 5807.7, -44.3], [-3600.8, 5885.9, -44.2], [-3590.1, 5879.5, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3590.1, 5879.5, -44.3], [-3600.8, 5885.9, -44.2], [-3568.8, 5948.2, -45.9], [-3558, 5941.8, -45.8]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3558, 5941.8, -45.8], [-3568.8, 5948.2, -45.9], [-3560.6, 5964.2, -48.3], [-3549.8, 5957.8, -48]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3675.4, 5740.6, -44.3], [-3686.1, 5746.1, -44.4], [-3651.6, 5813.5, -44.4], [-3640.9, 5807.7, -44.3]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3681.7, 5728.1], [-3692.5, 5733.6], [-3686.1, 5746.1, -44.4], [-3675.4, 5740.6, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3640.9, 5807.7, -44.3], [-3651.6, 5813.5, -44.4], [-3611.4, 5892.2, -44.1], [-3600.8, 5885.9, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3600.8, 5885.9, -44.2], [-3611.4, 5892.2, -44.1], [-3579.5, 5954.7, -45.9], [-3568.8, 5948.2, -45.9]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3568.8, 5948.2, -45.9], [-3579.5, 5954.7, -45.9], [-3571.3, 5970.7, -48.3], [-3560.6, 5964.2, -48.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3686.1, 5746.1, -44.4], [-3696.8, 5751.5, -44.4], [-3662.5, 5818.9, -44.4], [-3651.6, 5813.5, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3692.5, 5733.6], [-3703.2, 5739.1], [-3696.8, 5751.5, -44.4], [-3686.1, 5746.1, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3651.6, 5813.5, -44.4], [-3662.5, 5818.9, -44.4], [-3622, 5898.6, -44.1], [-3611.4, 5892.2, -44.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3611.4, 5892.2, -44.1], [-3622, 5898.6, -44.1], [-3590.2, 5961, -46.1], [-3579.5, 5954.7, -45.9]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3579.5, 5954.7, -45.9], [-3590.2, 5961, -46.1], [-3582, 5977.1, -48.2], [-3571.3, 5970.7, -48.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3696.8, 5751.5, -44.4], [-3707.6, 5757, -44.4], [-3673.4, 5824.3, -44.4], [-3662.5, 5818.9, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3703.2, 5739.1], [-3713.9, 5744.5], [-3707.6, 5757, -44.4], [-3696.8, 5751.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3662.5, 5818.9, -44.4], [-3673.4, 5824.3, -44.4], [-3632.4, 5904.9, -44], [-3622, 5898.6, -44.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3622, 5898.6, -44.1], [-3632.4, 5904.9, -44], [-3600.7, 5967.3, -46.3], [-3590.2, 5961, -46.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3590.2, 5961, -46.1], [-3600.7, 5967.3, -46.3], [-3592.5, 5983.4, -48.2], [-3582, 5977.1, -48.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3707.6, 5757, -44.4], [-3718.4, 5762.5, -44.4], [-3684.3, 5829.6, -44.4], [-3673.4, 5824.3, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3713.9, 5744.5], [-3724.7, 5750], [-3718.4, 5762.5, -44.4], [-3707.6, 5757, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3673.4, 5824.3, -44.4], [-3684.3, 5829.6, -44.4], [-3674.3, 5849.2, -45], [-3632.4, 5904.9, -44]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3718.4, 5762.5, -44.4], [-3729.2, 5768, -44.4], [-3695.1, 5835, -44.4], [-3684.3, 5829.6, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3724.7, 5750], [-3735.5, 5755.5], [-3729.2, 5768, -44.4], [-3718.4, 5762.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3684.3, 5829.6, -44.4], [-3695.1, 5835, -44.4], [-3685.1, 5854.6, -45], [-3674.3, 5849.2, -45]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3729.2, 5768, -44.4], [-3740, 5773.5, -44.4], [-3705.9, 5840.4, -44.4], [-3695.1, 5835, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3735.5, 5755.5], [-3746.4, 5761], [-3740, 5773.5, -44.4], [-3729.2, 5768, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3695.1, 5835, -44.4], [-3705.9, 5840.4, -44.4], [-3695.9, 5860, -45.1], [-3685.1, 5854.6, -45]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3740, 5773.5, -44.4], [-3750.8, 5779, -44.4], [-3716.7, 5845.7, -44.4], [-3705.9, 5840.4, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3746.4, 5761], [-3757.2, 5766.6], [-3750.8, 5779, -44.4], [-3740, 5773.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3705.9, 5840.4, -44.4], [-3716.7, 5845.7, -44.4], [-3706.7, 5865.3, -45], [-3695.9, 5860, -45.1]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3750.8, 5779, -44.4], [-3761.6, 5784.5, -44.4], [-3727.5, 5851.1, -44.4], [-3716.7, 5845.7, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3757.2, 5766.6], [-3768, 5772.1], [-3761.6, 5784.5, -44.4], [-3750.8, 5779, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3716.7, 5845.7, -44.4], [-3727.5, 5851.1, -44.4], [-3717.5, 5870.6, -44.8], [-3706.7, 5865.3, -45]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3761.6, 5784.5, -44.4], [-3772.4, 5790.1, -44.4], [-3738.4, 5856.4, -44.4], [-3727.5, 5851.1, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3768, 5772.1], [-3778.8, 5777.6], [-3772.4, 5790.1, -44.4], [-3761.6, 5784.5, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3727.5, 5851.1, -44.4], [-3738.4, 5856.4, -44.4], [-3728.3, 5876, -44.6], [-3717.5, 5870.6, -44.8]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3772.4, 5790.1, -44.4], [-3783.1, 5795.6, -44.4], [-3749.2, 5861.8, -44.4], [-3738.4, 5856.4, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3778.8, 5777.6], [-3789.5, 5783.1], [-3783.1, 5795.6, -44.4], [-3772.4, 5790.1, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3738.4, 5856.4, -44.4], [-3749.2, 5861.8, -44.4], [-3739.2, 5881.4, -44.4], [-3728.3, 5876, -44.6]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3783.1, 5795.6, -44.4], [-3793.9, 5801.1, -44.3], [-3760, 5867.2, -44.3], [-3749.2, 5861.8, -44.4]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3789.5, 5783.1], [-3800.3, 5788.7], [-3793.9, 5801.1, -44.3], [-3783.1, 5795.6, -44.4]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3749.2, 5861.8, -44.4], [-3760, 5867.2, -44.3], [-3750, 5886.8, -44.2], [-3739.2, 5881.4, -44.4]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3793.9, 5801.1, -44.3], [-3804.7, 5806.7, -44.3], [-3770.9, 5872.4, -44.3], [-3760, 5867.2, -44.3]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3800.3, 5788.7], [-3811.1, 5794.2], [-3804.7, 5806.7, -44.3], [-3793.9, 5801.1, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3760, 5867.2, -44.3], [-3770.9, 5872.4, -44.3], [-3760.9, 5892, -44], [-3750, 5886.8, -44.2]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3804.7, 5806.7, -44.3], [-3815.5, 5812.2, -44.3], [-3781.9, 5877.6, -44.3], [-3770.9, 5872.4, -44.3]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3811.1, 5794.2], [-3821.9, 5799.7], [-3815.5, 5812.2, -44.3], [-3804.7, 5806.7, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3770.9, 5872.4, -44.3], [-3781.9, 5877.6, -44.3], [-3771.8, 5897.1, -43.8], [-3760.9, 5892, -44]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3815.5, 5812.2, -44.3], [-3826.2, 5817.7, -44.2], [-3792.8, 5882.7, -44.2], [-3781.9, 5877.6, -44.3]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3821.9, 5799.7], [-3832.6, 5805.3], [-3826.2, 5817.7, -44.2], [-3815.5, 5812.2, -44.3]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3781.9, 5877.6, -44.3], [-3792.8, 5882.7, -44.2], [-3782.7, 5902.3, -43.5], [-3771.8, 5897.1, -43.8]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3826.2, 5817.7, -44.2], [-3837, 5823.3, -44.2], [-3803.7, 5887.9, -44.2], [-3792.8, 5882.7, -44.2]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3832.6, 5805.3], [-3843.4, 5810.8], [-3837, 5823.3, -44.2], [-3826.2, 5817.7, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3792.8, 5882.7, -44.2], [-3803.7, 5887.9, -44.2], [-3793.7, 5907.5, -43.3], [-3782.7, 5902.3, -43.5]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3837, 5823.3, -44.2], [-3847.8, 5828.8, -44.2], [-3814.7, 5893.1, -44.2], [-3803.7, 5887.9, -44.2]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3843.4, 5810.8], [-3854.2, 5816.4], [-3847.8, 5828.8, -44.2], [-3837, 5823.3, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3803.7, 5887.9, -44.2], [-3814.7, 5893.1, -44.2], [-3804.6, 5912.6, -43], [-3793.7, 5907.5, -43.3]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3847.8, 5828.8, -44.2], [-3858.6, 5834.4, -44.1], [-3825.6, 5898.3, -44.1], [-3814.7, 5893.1, -44.2]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3854.2, 5816.4], [-3865, 5821.9], [-3858.6, 5834.4, -44.1], [-3847.8, 5828.8, -44.2]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3814.7, 5893.1, -44.2], [-3825.6, 5898.3, -44.1], [-3815.5, 5917.8, -42.8], [-3804.6, 5912.6, -43]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3858.6, 5834.4, -44.1], [-3869.3, 5839.9, -44.1], [-3836.5, 5903.4, -44.1], [-3825.6, 5898.3, -44.1]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3865, 5821.9], [-3875.8, 5827.5], [-3869.3, 5839.9, -44.1], [-3858.6, 5834.4, -44.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3825.6, 5898.3, -44.1], [-3836.5, 5903.4, -44.1], [-3826.3, 5922.9, -42.5], [-3815.5, 5917.8, -42.8]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3869.3, 5839.9, -44.1], [-3880.1, 5845.5, -44.1], [-3847.3, 5908.6, -44.1], [-3836.5, 5903.4, -44.1]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3875.8, 5827.5], [-3886.6, 5833.1], [-3880.1, 5845.5, -44.1], [-3869.3, 5839.9, -44.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3836.5, 5903.4, -44.1], [-3847.3, 5908.6, -44.1], [-3837.2, 5928.1, -42.2], [-3826.3, 5922.9, -42.5]] },
  { name: "보광언덕 평지", walls: false, pts: [[-3880.1, 5845.5, -44.1], [-3890.9, 5851.1, -44], [-3858.3, 5913.7, -44], [-3847.3, 5908.6, -44.1]] },
  { name: "보광언덕 북쪽 비탈", walls: false, pts: [[-3886.6, 5833.1], [-3897.3, 5838.7], [-3890.9, 5851.1, -44], [-3880.1, 5845.5, -44.1]] },
  { name: "보광언덕 남쪽", walls: false, pts: [[-3847.3, 5908.6, -44.1], [-3858.3, 5913.7, -44], [-3848.1, 5933.2, -42.1], [-3837.2, 5928.1, -42.2]] },
  { name: "광화문 지하차도 서쪽 내리막", pts: [[-6719.2, -3399.9, -26.38], [-6620.6, -3409.2, -36.02], [-6619.3, -3394.8, -36.02], [-6717.8, -3385.6, -26.38]] }, // [광화문블록]
  { name: "광화문 지하차도", pts: [[-6620.6, -3409.2, -36.02], [-6464.8, -3423.8, -36.02], [-6463.5, -3409.4, -36.02], [-6619.3, -3394.8, -36.02]] }, // [광화문블록]
  { name: "광화문 지하차도 동쪽 오르막", pts: [[-6464.8, -3423.8, -36.02], [-6398.4, -3430.0, -28.1], [-6397.0, -3415.7, -28.1], [-6463.5, -3409.4, -36.02]] }, // [광화문블록]
  { name: "광화문 지하차도식 해치마당", pts: [[-6537.2, -3007.8, -28.51], [-6519.4, -3007.8, -28.59], [-6519.0, -2893.0, -35.21], [-6536.8, -2893.0, -35.21]] }, // [광화문블록]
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
  { name: "강촌아파트(이촌)", style: "oldapt", seed: 6, pts: [[-6490, 5880], [-6075, 6060], [-6155, 6300], [-6535, 6115]] },
  { name: "한강대우아파트(이촌)", style: "oldapt", seed: 7, pts: [[-7615, 5545], [-7350, 5560], [-7295, 5785], [-7615, 5675]] },
  { name: "파크타워아파트(이촌)", style: "oldapt", seed: 8, pts: [[-7390, 5130], [-7185, 5130], [-7185, 5340], [-7360, 5330]] },
  { name: "서울숲한신더휴아파트", style: "oldapt", seed: 9, pts: [[1485, -145], [1935, -145], [1955, 165], [1745, 325], [1515, 395], [1465, 165]] },
  { name: "응봉대림1차아파트", style: "oldapt", seed: 10, pts: [[1075, 325], [1355, 325], [1395, 625], [1125, 665]] },
  { name: "서울숲푸르지오아파트", style: "oldapt", seed: 11, pts: [[-350, 1440], [30, 1400], [10, 1690], [-285, 1810]] },
  { name: "옥수하이츠아파트", style: "oldapt", seed: 12, pts: [[-1320, 2380], [-1045, 2360], [-1075, 2730], [-1350, 2710]] },
  { name: "옥수삼성아파트", style: "oldapt", seed: 13, pts: [[-1485, 1955], [-1225, 1955], [-1210, 2275], [-1485, 2275]] },
  { name: "한가람아파트(이촌) 서쪽", style: "oldapt", seed: 9, pts: [[-7287, 5550], [-7170, 5564], [-7192, 5638], [-7289, 5622]] },
  { name: "한가람아파트(이촌) 가운데", style: "oldapt", seed: 10, pts: [[-7142, 5574], [-7022, 5621], [-7054, 5685], [-7162, 5642]] },
  { name: "한가람아파트(이촌) 동쪽", style: "oldapt", seed: 11, pts: [[-6980, 5638], [-6792, 5713], [-6826, 5784], [-7016, 5698]] },
  { name: "신동아아파트(서빙고) 서쪽", style: "oldapt", seed: 5, pts: [[-5335, 6152], [-5080, 6144], [-4866, 6140], [-4866, 6200], [-4768, 6204], [-4768, 6380], [-5335, 6380]] },
  { name: "신동아아파트(서빙고) 동쪽", style: "oldapt", seed: 12, pts: [[-4738, 6200], [-4488, 6196], [-4572, 6300], [-4738, 6372]] },
  { name: "대원서빙고아파트", style: "oldapt", seed: 13, pts: [[-4556, 5862], [-4372, 5866], [-4372, 5908], [-4556, 5904]] },
  { name: "채움 왕십리뉴타운 서쪽", style: "oldapt", seed: 40, floors: 20, angle: 14, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[-95, -2780], [330, -2670], [270, -2600], [215, -2420], [215, -2280], [-90, -2330]] },
  { name: "채움 왕십리뉴타운 동쪽", style: "oldapt", seed: 41, floors: 22, angle: 14, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[260, -2540], [330, -2640], [800, -2520], [790, -2190], [240, -2280], [240, -2420]] },
  { name: "채움 왕십리뉴타운 남쪽", style: "oldapt", seed: 42, floors: 22, angle: 12, bldgPalette: "warm", trees: "low", carFill: 0.35, benches: false, pts: [[-90, -2270], [780, -2090], [790, -1900], [480, -1810], [280, -1850], [-70, -1890]] },
  { name: "채움 황학동 고층아파트", style: "oldapt", seed: 43, floors: 30, angle: 0, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[-620, -2860], [-160, -2890], [-160, -2790], [-560, -2780]] },
  { name: "채움 청구동 아파트", style: "oldapt", seed: 44, floors: 15, angle: 35, bldgPalette: "classic", trees: "low", carFill: 0.35, benches: false, pts: [[-1130, -1000], [-900, -1150], [-570, -920], [-570, -830], [-800, -900], [-1130, -880]] },
  { name: "채움 행당동 언덕 아파트", style: "oldapt", seed: 45, floors: 15, angle: 25, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[60, -1560], [140, -1610], [420, -1430], [380, -1390], [120, -1480]] },
  { name: "채움 행당동 대현산 아파트", style: "oldapt", seed: 46, floors: 15, angle: 45, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[440, -1480], [700, -1250], [620, -1120], [440, -1300]] },
  { name: "채움 금호동 대현산 아파트", style: "oldapt", seed: 47, floors: 18, angle: 30, bldgPalette: "warm", trees: "low", carFill: 0.35, benches: false, pts: [[20, -1210], [90, -1180], [110, -1050], [400, -960], [130, -850], [-10, -900]] },
  { name: "채움 행당역 언덕 아파트", style: "oldapt", seed: 48, floors: 15, angle: -35, bldgPalette: "classic", trees: "low", carFill: 0.35, benches: false, pts: [[140, -800], [600, -970], [620, -880], [540, -730], [240, -730]] },
  { name: "채움 마장동 아파트", style: "oldapt", seed: 49, floors: 15, angle: 60, bldgPalette: "classic", trees: "low", carFill: 0.35, benches: false, pts: [[2400, -2760], [2640, -2700], [2800, -2480], [2480, -2520]] },
  { name: "채움 도선동 아파트", style: "oldapt", seed: 50, floors: 20, angle: 0, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[1390, -1790], [1540, -1790], [1540, -1660], [1390, -1650]] },
  { name: "채움 행당동 고층아파트", style: "oldapt", seed: 51, floors: 22, angle: 0, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[1560, -560], [1960, -540], [1960, -170], [1560, -180]] },
  { name: "채움 남산 자락 대단지", style: "oldapt", seed: 52, floors: 15, angle: -45, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[-2150, 640], [-1700, 520], [-1540, 650], [-1760, 850], [-1900, 1050], [-2200, 1400], [-2420, 1500], [-2600, 1300], [-2250, 1150], [-2230, 850]] },
  { name: "채움 금호동 서쪽 대단지", style: "oldapt", seed: 53, floors: 15, angle: -20, bldgPalette: "classic", trees: "low", carFill: 0.35, benches: false, pts: [[-1600, 870], [-1330, 840], [-1250, 1010], [-1240, 1180], [-1130, 1400], [-1100, 1560], [-1360, 1740], [-1690, 1690], [-1620, 1480], [-1780, 1400], [-1640, 1230], [-1590, 1000]] },
  { name: "채움 금호산 아파트", style: "oldapt", seed: 54, floors: 15, angle: -8, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[-1230, 570], [-1040, 530], [-830, 780], [-830, 980], [-1190, 950], [-1240, 760]] },
  { name: "채움 신당동 십자 단지", style: "oldapt", seed: 55, floors: 15, angle: 0, bldgPalette: "warm", trees: "low", carFill: 0.35, benches: false, pts: [[-910, -370], [-610, -350], [-610, -130], [-670, 50], [-910, 50]] },
  { name: "채움 신당동 언덕 아파트", style: "oldapt", seed: 56, floors: 12, angle: 30, bldgPalette: "classic", trees: "low", carFill: 0.35, benches: false, pts: [[-1400, -190], [-1180, -190], [-990, 50], [-1010, 160], [-1190, 150], [-1400, -60]] },
  { name: "채움 금호동 가운데 아파트", style: "oldapt", seed: 57, floors: 18, angle: 35, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[-30, 680], [130, 700], [110, 560], [-42.7, 434.2], [-77.5, 499.1], [-126.4, 618.8], [-135.2, 627.4]] },
  { name: "채움 금호동 응봉산 자락 아파트", style: "oldapt", seed: 58, floors: 15, angle: 0, bldgPalette: "classic", trees: "low", carFill: 0.35, benches: false, pts: [[230, 575], [570, 565], [580, 760], [330, 770]] },
  { name: "채움 금호동 사거리 아파트", style: "oldapt", seed: 59, floors: 15, angle: 40, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[340, 800], [440, 790], [610, 930], [410, 1050], [340, 1000]] },
  { name: "채움 금호동 응봉산 타워", style: "oldapt", seed: 60, floors: 18, angle: 30, bldgPalette: "warm", trees: "low", carFill: 0.35, benches: false, pts: [[270, 1230], [450, 1180], [510, 1240], [420, 1480], [300, 1550], [210, 1400]] },
  { name: "채움 응봉동 긴 아파트", style: "oldapt", seed: 61, floors: 15, angle: 5, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[700, 560], [790, 560], [780, 740], [850, 790], [700, 890], [640, 850], [690, 740]] },
  { name: "채움 옥수역 앞 아파트", style: "oldapt", seed: 62, floors: 20, angle: 10, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[-900, 2030], [-600, 2030], [-600, 2190], [-860, 2190]] },
  { name: "채움 금호동 고층아파트", style: "oldapt", seed: 63, floors: 18, angle: 0, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[-520, 640], [-430, 620], [-300, 640], [-260, 880], [-400, 930], [-500, 940]] },
  { name: "채움 금호역 언덕 아파트", style: "oldapt", seed: 64, floors: 15, angle: -10, bldgPalette: "classic", trees: "low", carFill: 0.35, benches: false, pts: [[-810, 1570], [-600, 1390], [-390, 1400], [-370, 1630], [-790, 1640]] },
  { name: "채움 옥수동 극동 쪽", style: "oldapt", seed: 65, floors: 15, angle: -48, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[-1890, 1990], [-1680, 1750], [-1510, 1860], [-1700, 2080], [-1790, 2190], [-1890, 2190]] },
  { name: "채움 옥수동 언덕 아파트", style: "oldapt", seed: 66, floors: 15, angle: 5, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[-1590, 2490], [-1360, 2490], [-1360, 2720], [-1450, 2740], [-1590, 2560]] },
  { name: "채움 옥수역 북쪽 아파트", style: "oldapt", seed: 67, floors: 15, angle: 15, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[-760, 1700], [-650, 1730], [-690, 1980], [-880, 1985], [-865, 1850]] },
  { name: "채움 응봉동 큰길가 아파트", style: "oldapt", seed: 68, floors: 15, angle: -52, bldgPalette: "classic", trees: "low", carFill: 0.35, benches: false, pts: [[800, 770], [860, 500], [930, 430], [1060, 520], [1070, 580], [880, 760]] },
  { name: "채움 응봉동 언덕 위 아파트", style: "oldapt", seed: 69, floors: 15, angle: -10, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[1010, 110], [1120, 60], [1280, 30], [1310, 60], [1180, 130], [1110, 210], [1070, 290]] },
  { name: "채움 한남동 고층아파트", style: "oldapt", seed: 70, floors: 18, angle: 10, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[-2900, 4390], [-2690, 4390], [-2670, 4590], [-2880, 4590]] },
  { name: "채움 한남동 강변 아파트", style: "oldapt", seed: 71, floors: 15, angle: -40, bldgPalette: "warm", trees: "low", carFill: 0.35, benches: false, pts: [[-2810, 4790], [-2620, 4620], [-2660, 4585], [-2840, 4750]] },
  { name: "채움 서빙고동 고층아파트", style: "oldapt", seed: 72, floors: 22, angle: 15, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[-4070, 4890], [-3970, 4890], [-3880, 5040], [-3910, 5200], [-4010, 5250], [-4190, 5380], [-4205, 5290], [-4260, 5160], [-4060, 5090]] },
  { name: "채움 신동아아파트(서빙고) 남쪽", style: "oldapt", seed: 73, floors: 15, angle: 0, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[-5335, 6405], [-4780, 6405], [-4900, 6520], [-5335, 6560]] },
  { name: "채움 이촌동 5층 단지", style: "oldapt", seed: 74, floors: 5, angle: 20, bldgPalette: "warm", trees: "low", carFill: 0.35, benches: false, pts: [[-7190, 5985], [-6890, 6090], [-6740, 6150], [-6800, 6290], [-7280, 6290]] },
  { name: "채움 이촌동 서쪽 아파트", style: "oldapt", seed: 75, floors: 15, angle: 15, bldgPalette: "mint", trees: "low", carFill: 0.35, benches: false, pts: [[-7560, 5880], [-7290, 5880], [-7240, 5990], [-7320, 6240], [-7560, 6190]] },
  { name: "채움 용산공원 옆 고층아파트", style: "oldapt", seed: 76, floors: 30, angle: 45, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[-7680, 5010], [-7430, 4930], [-7410, 5110], [-7480, 5270], [-7680, 5150]] },
  { name: "채움 신용산 고층아파트", style: "oldapt", seed: 77, floors: 28, angle: 30, bldgPalette: "cool", trees: "low", carFill: 0.35, benches: false, pts: [[-7560, 3790], [-7440, 3850], [-7500, 3990], [-7610, 3960]] },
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

// 땅 무늬 지도 — 그림(mask)의 초록 안쪽 땅을 마사토로, 빨강은 잔디로 칠한다. box = 그림이 덮는 네모 [x0, z0, x1, z1](raw)
export const GROUND_SPLATS = [
  { name: "경복궁", mask: "img/ground/gyeongbok.png", box: [-7000, -5080, -6072, -3672] }, // [경복궁]
];

// 연못 — 강처럼 물결치고 헤엄칠 수 있는 물. level = 수면 높이(우리집 기준 raw m), 물 밑바닥은 TERRAIN_SHAPES가 판다.
export const PONDS = [
  { name: "경회지", level: -24.656, deep: "#2f6a63", shallow: "#5f9484", pts: [[-6806.7, -4458.4], [-6611.4, -4451.3], [-6618.1, -4272.1], [-6813.3, -4279.5]] }, // [경복궁]
  { name: "향원지", level: -16.656, deep: "#2f6a63", shallow: "#5f9484", pts: [[-6577.5, -4871.3], [-6576.2, -4876.8], [-6570.7, -4880.1], [-6504.5, -4874.6], [-6488.4, -4874], [-6475.4, -4869.1], [-6465.7, -4858.4], [-6460.9, -4843.9], [-6447, -4774.5], [-6450.2, -4766.4], [-6457.7, -4761.5], [-6561, -4746], [-6568.5, -4749.6], [-6573.6, -4757.4]] }, // [경복궁]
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
  { name: "용산소방서·베르디움 오피스 구역", style: "office", floors: [10, 20], pts: [[-7350, 3220], [-7020, 3295], [-7220, 3600], [-7465, 3585]] },
  { name: "용리단길 상가·주택가", style: "town", shops: true, apts: false, offices: "some", floors: [3, 6], pts: [[-7160, 3660], [-6890, 3440], [-6825, 3895], [-7225, 4245], [-7415, 4000]] },
  { name: "남영동·숙대입구 상가·주택가", style: "town", shops: true, apts: true, offices: "some", floors: [4, 10], pts: [[-7265, 1640], [-6930, 1640], [-6865, 2660], [-7265, 2660]] },
  { name: "청파동 주택가", style: "town", shops: true, apts: true, offices: "few", floors: [4, 7], pts: [[-7685, 1520], [-7425, 1520], [-7415, 2650], [-7685, 2650]] },
  { name: "보광·서빙고동 주택가", style: "town", sat: true, shops: true, apts: true, offices: "few", floors: [4, 7], pts: [[-4290, 5420], [-3680, 5140], [-3170, 5180], [-3170, 5250], [-3179.7, 5324.1], [-3212.8, 5373.1], [-3245, 5420.6], [-3276, 5459.9], [-3312.5, 5499.3], [-3355.7, 5527.3], [-3404.3, 5559.3], [-3453.4, 5594.7], [-3502, 5630.6], [-3552, 5664.6], [-3603.8, 5695.2], [-3657.1, 5723.3], [-3710.8, 5750.8], [-3764.8, 5778.3], [-3818.7, 5806], [-3872.6, 5833.7], [-3895, 5846], [-4195, 5930]] },
  { name: "옥수역 자리", style: "empty", pts: [[-1060, 2050], [-945, 2050], [-885, 2205], [-630, 2205], [-270, 1930], [-215, 2100], [-600, 2470], [-800, 2650], [-1010, 2900], [-1130, 2860], [-1000, 2560], [-1015, 2330], [-1010, 2230]] },
  { name: "옥수역 동쪽 길 자리", style: "empty", pts: [[-326.8, 2003.5], [-263.2, 1927.7], [-231, 1899.6], [-194.9, 1867.7], [-152, 1829], [-112.4, 1791.8], [-83.9, 1762.8], [-50.4, 1727.7], [-12.8, 1688.2], [34.7, 1661], [83.7, 1642.1], [132.5, 1625.1], [180.9, 1609.1], [230.4, 1591.3], [277.8, 1573.8], [322.4, 1556.1], [364.5, 1538], [405.6, 1519.7], [448.4, 1499.8], [490.5, 1478.6], [532.6, 1457.4], [575.9, 1438.7], [620.7, 1422.9], [669.3, 1413.3], [723.1, 1411.7], [764.7, 1388.3], [804.5, 1361.7], [843.9, 1334.3], [883.1, 1306.4], [922.3, 1278.3], [961.7, 1250.3], [1001.8, 1222.9], [1043, 1196.6], [1084.7, 1171.9], [1125.9, 1147.5], [1164.8, 1121.5], [1201, 1091.8], [1234.4, 1059.3], [1262.8, 1023.8], [1278.9, 972.2], [1326, 998.4], [1289.6, 1041.2], [1257.9, 1081], [1222.3, 1115.8], [1183.9, 1147.1], [1146.8, 1181.5], [1113, 1220.3], [1076.3, 1251.3], [1041.7, 1282.8], [1007.6, 1315.8], [971.1, 1346.6], [934.3, 1378], [896.9, 1409.5], [856.4, 1437.6], [818.9, 1471.4], [771.8, 1492.1], [730.4, 1521.4], [690.5, 1552.5], [651.8, 1586.4], [614.3, 1623.2], [577.7, 1663], [538.6, 1698.8], [503.5, 1745], [460.5, 1792.8], [403.5, 1800.2], [349.3, 1792.6], [303.2, 1787.3], [262.4, 1786.9], [216.4, 1791.3], [176.2, 1808.1], [86.6, 1744.8], [47.4, 1770.8], [119.2, 1929.2], [68.4, 1943.6], [5.4, 1968.9], [-26.8, 1984.6], [-50.2, 1998.4], [-90.5, 2027.9], [-137.6, 2062.4], [-229.3, 2116.6]] },
  { name: "반얀트리 진입로", style: "empty", pts: [[-3237.5, 576.8], [-3203.3, 596.8], [-3168.4, 616.4], [-3133.7, 636.3], [-3098.8, 655.6], [-3062.4, 679.9], [-3056.1, 697.2], [-3081, 699.9], [-3082.9, 694.3], [-3110.8, 677.5], [-3146, 658], [-3180.8, 638.1], [-3215.5, 618.6], [-3250.7, 598]] },
  { name: "반얀트리 호텔", style: "empty", pts: [[-3345.5, 742.7], [-3312.7, 694.3], [-3281.6, 678.8], [-3260.9, 628.7], [-3098.5, 675.3], [-3077.8, 677], [-3058.8, 677], [-3025.9, 656.3], [-2981, 640.8], [-2953.4, 652.9], [-2924, 640.8], [-2894.6, 646.6], [-2870.5, 625.9], [-2839.4, 624.2], [-2789.3, 642.5], [-2801.4, 659.8], [-2846.3, 666.7], [-2875.6, 696], [-2876.4, 697.9], [-2908.7, 744.6], [-2872.6, 786.1], [-2968.5, 869.4], [-3019, 849.8], [-3046.7, 856], [-3072.6, 842.2], [-3098.5, 804.9], [-3167.6, 789.7], [-3197, 803.2], [-3214.2, 853.3], [-3236.7, 849.1], [-3333.4, 817], [-3349, 782.4]] },
  { name: "반얀트리 코트", style: "empty", pts: [[-2902.3, 733], [-2814.3, 673.9], [-2776.4, 730.3], [-2864.4, 789.4]] },
  { name: "청계벽산아파트", style: "empty", pts: [[850, -2571], [851.9, -2592.4], [945, -2593.1], [986.1, -2594.7], [1025.6, -2603.3], [1052.6, -2616.4], [1081.5, -2628.9], [1117.7, -2641.4], [1124.3, -2649.3], [1137.5, -2657.2], [1155.2, -2663.8], [1167.1, -2620.4], [1180.2, -2604.9], [1213.1, -2572.7], [1233.5, -2554.6], [1259.2, -2529.9], [1272.3, -2511.8], [1280.5, -2454.2], [1286.1, -2424.6], [1259.2, -2408.2], [1244.4, -2400], [1224.6, -2399.3], [1213.1, -2395], [1203.9, -2373.7], [1187.5, -2373.7], [1176.9, -2397.3], [1149, -2381.9], [1120.3, -2379.6], [1114.4, -2366.4], [1099.6, -2368.1], [1012.5, -2348.3], [959.8, -2331.5], [903.9, -2321], [852.9, -2307.2], [840.1, -2313.8], [844.7, -2415.8], [838.8, -2421], [838.8, -2461.8], [848, -2468.4]] },
  { name: "하얏트 둘레", style: "empty", pts: [[-3803.8, 2384.2], [-3793.8, 2374.6], [-3783.3, 2368.8], [-3773.2, 2362.5], [-3760.7, 2359.9], [-3741.7, 2366.2], [-3721.3, 2374.6], [-3704, 2379.1], [-3686.7, 2382.8], [-3667.3, 2387.7], [-3648, 2391.4], [-3632.1, 2391.1], [-3614.4, 2390], [-3589.1, 2389.6], [-3562.4, 2392.1], [-3539.4, 2400.9], [-3517.8, 2414], [-3497.5, 2431.3], [-3476.7, 2451], [-3451.5, 2470.9], [-3428.8, 2492.1], [-3415.3, 2515.9], [-3408.2, 2540.1], [-3409.6, 2562.5], [-3411.7, 2584.6], [-3404.2, 2606.2], [-3396.3, 2629.1], [-3393.9, 2656.5], [-3396.3, 2683.9], [-3404, 2708.1], [-3418.5, 2728.4], [-3443, 2742.8], [-3473.3, 2752.4], [-3507.4, 2756.4], [-3541.8, 2759.3], [-3572, 2766.2], [-3600, 2774.7], [-3626.6, 2783.1], [-3651.4, 2793.5], [-3673.7, 2809.7], [-3695.9, 2824.3], [-3721, 2831], [-3747.3, 2831.2], [-3774.3, 2823.7], [-3802.1, 2810.6], [-3831, 2793.3], [-3860.3, 2773], [-3890.3, 2750.3], [-3918.6, 2728.4], [-3941.5, 2711.3], [-3963.1, 2697.6], [-3989.2, 2690.8], [-4011, 2680.5], [-4021.1, 2653.1], [-4021.3, 2622.3], [-4010, 2599.8], [-3990.5, 2577.7], [-3964.8, 2551], [-3935.7, 2522.9], [-3906.6, 2494.9], [-3877.5, 2468.1], [-3847.6, 2444.9], [-3822.7, 2423.6], [-3811.1, 2402.1]] },
  { name: "하얏트 육교 북쪽", style: "empty", pts: [[-3654.2, 2324.3], [-3645.9, 2291.7], [-3628.1, 2291.7], [-3634.3, 2331.1], [-3685.7, 2399.6], [-3709.6, 2396.2]] },
  { name: "신라호텔·장충체육관", style: "empty", pts: [[-2780, -153.7], [-2773, -142.3], [-2735.6, -112.4], [-2685.3, -97.2], [-2615.9, -87.3], [-2571, -89.7], [-2525.4, -97.7], [-2486.1, -142], [-2422, -191.3], [-2392.2, -221.1], [-2369.6, -251.1], [-2357.4, -275.6], [-2338.3, -298.5], [-2279.7, -318.9], [-2246.5, -344.6], [-2224.5, -388.8], [-2193.7, -431.1], [-2186.6, -459.2], [-2188, -489.4], [-2199.4, -534], [-2207.4, -559.1], [-2222.1, -586.9], [-2304.4, -646.5], [-2313.9, -659.3], [-2339.2, -672.4], [-2349.3, -683.5], [-2412.7, -726.5], [-2457.2, -743.5], [-2471.1, -743.8], [-2480.1, -738.3], [-2482.4, -733.3], [-2513.3, -734.1], [-2571.3, -615.8], [-2586.6, -572.3], [-2628, -485.6], [-2651.5, -420.9], [-2677.7, -374.5], [-2690.4, -331.3], [-2720.8, -288.1], [-2755.6, -201]] },
  { name: "용산역 전자상가 사무 건물", style: "office", floors: [4, 10], pts: [[-8860, 3700], [-8560, 3712], [-8420, 3768], [-8262, 3852], [-8370, 3872], [-8700, 3828], [-8850, 3824]] },
  { name: "용산역 신용산역 앞 고층", style: "office", floors: [20, 30], pts: [[-7868, 4326], [-7762, 4388], [-7912, 4600], [-7940, 4588], [-8018, 4508], [-7950, 4420]] },
  { name: "용산역 한강로 푸르지오 앞", style: "office", floors: [12, 26], pts: [[-8160, 4640], [-8058, 4776], [-8210, 4985], [-8330, 4820], [-8290, 4650], [-8215, 4610]] },
  { name: "용산역 아모레퍼시픽·LS타워 쪽", style: "office", floors: [16, 30], pts: [[-7700, 4362], [-7570, 4330], [-7540, 4600], [-7690, 5085], [-8000, 4772], [-7890, 4640]] },
  { name: "용산역 한강로3가 낮은 상가", style: "office", floors: [2, 6], pts: [[-8330, 4850], [-8225, 5015], [-8460, 5320], [-8560, 5430], [-8660, 5300], [-8700, 5130], [-8690, 4960], [-8600, 4930], [-8470, 4790], [-8400, 4690], [-8345, 4640]] },
  { name: "용산역 원효로 쪽 낮은 상가", style: "office", floors: [3, 7], pts: [[-7700, 3570], [-7960, 3622], [-8340, 3690], [-8380, 3728], [-8230, 3808], [-8110, 3905], [-8010, 3820], [-7800, 3700], [-7690, 3640]] },
  { name: "이촌1동 상가·주택가", style: "office", floors: [3, 6], pts: [[-7330, 5662], [-7185, 5672], [-7050, 5724], [-6885, 5798], [-6908, 5945], [-7255, 5793], [-7374, 5782]] },
  { name: "서빙고역 서빙고로62길 낮은 집", style: "office", floors: [1, 3], pts: [[-4560, 6124], [-4500, 6108], [-4395, 6092], [-4300, 6088], [-4330, 6130], [-4430, 6185], [-4545, 6180]] },
  { name: "서빙고역 서빙고로51길 상가", style: "office", floors: [1, 3], pts: [[-4716, 5880], [-4690, 5838], [-4632, 5790], [-4630, 5912], [-4726, 5914]] },
  { name: "서빙고역 서빙고로57길 상가", style: "office", floors: [2, 4], pts: [[-4590, 5912], [-4410, 5916], [-4330, 5926], [-4262, 5944], [-4262, 5900], [-4590, 5890]] },
  { name: "채움 보광·한남동 언덕", style: "town", shops: true, apts: true, offices: "few", floors: [4,8], pts: [[-4050, 4560], [-3860, 3700], [-2700, 3560], [-2420, 3720], [-2210, 3800], [-2020, 4230], [-2380, 4390], [-2440, 4470], [-2760, 4790], [-2960, 5030], [-3030, 5140], [-3170, 5170], [-3680, 5130], [-3870, 5260], [-3830, 4980]] },
  { name: "채움 서빙고동 낮은 집", style: "town", sat: true, shops: true, apts: true, floors: [3,5], pts: [[-4335, 5470], [-4260, 5430], [-4215, 5890], [-4335, 5890]] },
  { name: "채움 한남동 유엔빌리지", style: "town", sat: true, shops: true, apts: true, floors: [3,6], pts: [[-2190, 3500], [-1560, 3300], [-1560, 3560], [-1790, 4100], [-1990, 4180], [-2130, 3900]] },
  { name: "채움 이태원·해방촌", style: "town", sat: true, shops: true, apts: true, offices: "some", floors: [4,9], pts: [[-5330, 1850], [-4650, 2200], [-4100, 2700], [-3650, 2600], [-3000, 3300], [-3000, 3560], [-3870, 3560], [-5100, 3400], [-5180, 2600]] },
  { name: "채움 후암동·갈월동", style: "town", sat: true, shops: true, apts: true, offices: "few", floors: [4,9], pts: [[-6880, -200], [-6350, -180], [-5750, 500], [-5250, 1300], [-5330, 1850], [-6150, 1500], [-6860, 1500]] },
  { name: "채움 종로 북쪽(익선동)", style: "town", sat: true, shops: true, apts: true, offices: "some", floors: [4,9], pts: [[-5900, -3700], [-4680, -3800], [-4640, -3500], [-4380, -3100], [-4320, -2965], [-5900, -2965]] },
  { name: "채움 종로5가·이화동", style: "town", sat: true, shops: true, apts: true, offices: "some", floors: [4,9], pts: [[-3850, -3800], [-2350, -3700], [-2300, -2965], [-3830, -2965]] },
  { name: "채움 신당동 시장 골목", style: "town", shops: true, apts: true, offices: "some", floors: [3,8], pts: [[-2000, -1755], [-1210, -1760], [-1270, -1580], [-1400, -1500], [-2000, -1620]] },
  { name: "채움 장충동·약수동", style: "town", sat: true, shops: true, apts: true, offices: "some", floors: [4,10], pts: [[-3700, -1350], [-2050, -1400], [-2050, -1760], [-1210, -1760], [-1150, -900], [-1250, 100], [-1750, 500], [-2150, -50], [-2800, -150], [-3300, -400], [-3700, -700]] },
  { name: "채움 신당동·황학동", style: "town", sat: true, shops: true, apts: true, offices: "some", floors: [4,10], pts: [[-2300, -2480], [-60, -2480], [-60, -1880], [-1000, -1780], [-2100, -1900]] },
  { name: "채움 도선동·왕십리", style: "town", sat: true, shops: true, apts: true, offices: "some", floors: [4,12], pts: [[840, -2380], [1750, -2850], [1680, -1180], [1250, -1430], [840, -1700]] },
  { name: "채움 마장동·사근동", style: "town", sat: true, shops: true, apts: true, offices: "few", floors: [4,8], pts: [[2120, -1880], [2950, -2330], [3050, -1950], [2700, -1350], [2560, -950], [2130, -950]] },
  { name: "채움 행당동", style: "town", sat: true, shops: true, apts: true, offices: "few", floors: [4,8], pts: [[480, -1650], [1250, -1370], [1480, -1120], [1300, -850], [1300, -620], [860, -560], [720, -900], [700, -1260]] },
  { name: "채움 금호동", style: "town", sat: true, shops: true, apts: true, offices: "few", floors: [4,8], pts: [[-1050, 180], [-560, 250], [-560, 640], [-300, 1000], [560, 880], [620, 1000], [200, 1400], [-400, 1400], [-900, 1560], [-1200, 1040], [-830, 1000]] },
  { name: "채움 옥수동", style: "town", sat: true, shops: true, apts: true, offices: "few", floors: [4,7], pts: [[-1320, 1640], [-1100, 1640], [-1050, 1900], [-1070, 2200], [-1240, 1960], [-1500, 1900]] },
  { name: "채움 옥수동 아래", style: "town", sat: true, shops: true, apts: true, offices: "few", floors: [4,7], pts: [[-1850, 2380], [-1560, 2420], [-1160, 2780], [-1540, 3300], [-1760, 3300]] },
  { name: "채움 응봉동 언덕", style: "town", sat: true, shops: true, apts: true, floors: [3,5], pts: [[560, 180], [1040, 200], [1060, 430], [700, 520]] },
  { name: "채움 응봉동 아래", style: "town", sat: true, shops: true, apts: true, floors: [3,5], pts: [[840, 830], [1290, 720], [1380, 860], [1250, 1040], [880, 1010]] },
  { name: "채움 성수동", style: "town", sat: true, shops: true, apts: true, offices: "some", floors: [4,12], pts: [[2350, 240], [3300, 100], [3300, 1350], [2300, 1050]] },
  { name: "채움 종로·청계천·을지로", style: "office", floors: [5,16], pts: [[-6420, -2960], [-4320, -2960], [-4280, -2790], [-3830, -2790], [-3830, -2960], [-2500, -2960], [-2450, -2020], [-3700, -1950], [-6200, -1980]] },
  { name: "채움 명동·충무로", style: "office", floors: [5,14], pts: [[-6100, -1880], [-3700, -1880], [-3700, -1250], [-5000, -1120], [-6000, -1300]] },
  { name: "채움 서소문·남대문", style: "office", floors: [9,22], pts: [[-7650, -1700], [-6950, -1700], [-6780, -1450], [-6900, -760], [-7180, -700], [-7650, -900]] },
  { name: "채움 세종대로 서쪽", style: "office", floors: [10,20], pts: [[-7650, -3650], [-7050, -3650], [-7000, -2700], [-7150, -2300], [-7650, -2300]] },
  { name: "채움 세종대로 동쪽", style: "office", floors: [8,18], pts: [[-6340, -3640], [-5900, -3640], [-5800, -3000], [-6340, -3000]] },
  { name: "채움 한강대로 후암동 쪽", style: "office", floors: [10,22], pts: [[-7170, -480], [-6900, -480], [-6880, 1540], [-7170, 1540]] },
  { name: "채움 한양대학교 쪽", style: "office", floors: [4,8], pts: [[2420, -800], [3080, -950], [3230, -200], [2420, -230]] },
  { name: "금호센트럴자이 블록", style: "empty", pts: [[-417.9, 176.7], [-472.5, 226], [-454.4, 243.5], [-413.5, 278.3], [-378.5, 304.4], [-344.5, 326.4], [-314.9, 332.7], [-275.2, 333.5], [-253.7, 335.6], [-215.4, 343.4], [-199.2, 348.8], [-185.9, 355.7], [-175.2, 364.4], [-169, 372.1], [-163.4, 384.4], [-162.1, 404.6], [-181.3, 478.5], [-215.2, 593.5], [-213.9, 594.8], [-158.6, 599.6], [-111.3, 484.2], [-63.7, 394.9], [-56.9, 354.3], [-55, 297.9], [-101.2, 277.4], [-155.7, 256.1], [-186.3, 252.7], [-238.8, 243.3], [-280.7, 233.3], [-319.5, 221.5], [-372.9, 200]] }, // [자이블록]
  { name: "금호초 블록", style: "empty", pts: [[-639.9, 293], [-633.2, 286.6], [-592.6, 215.6], [-584, 206.9], [-507, 213.2], [-497, 224.8], [-491.9, 246.3], [-490.3, 283.7], [-488.9, 321.4], [-487.8, 353.7], [-485.8, 379], [-482.5, 402.1], [-477.7, 423.2], [-473, 435], [-462.9, 472.4], [-481.1, 473.1], [-504.8, 472.4], [-523.2, 471.1], [-540.8, 469.1], [-557.5, 466.2], [-573.5, 462.5], [-574.6, 470.4], [-602.8, 460]] }, // [금호초블록]
  { name: "채움 금호동 학교 앞", style: "town", shops: true, floors: [3,5], pts: [[-471, 256], [-425, 303], [-352, 345], [-275, 353], [-216, 363], [-181, 405], [-200, 480], [-237, 590], [-290, 580], [-335, 535], [-400, 486], [-432, 462], [-455, 425], [-467, 390], [-470, 340]] }, // [금호초블록]
  { name: "채움 금호동 학교 뒤", style: "town", shops: true, floors: [3,5], pts: [[-560, 484], [-505, 488], [-455, 488], [-430, 492], [-400, 514], [-345, 562], [-318, 600], [-330, 626], [-430, 612], [-520, 628], [-560, 632]] }, // [금호초블록]
];

// ── 바닥 구역: 이 다각형 안은 바닥 재질이 바뀐다 ──────────────────────
// kind "dirt"    = 흙마당(마사토). 광화문~흥례문 좌우처럼 다져진 흙바닥.
// kind "bakseok" = 박석(薄石). 근정전 조정(朝廷)에 깐 울퉁불퉁한 돌바닥 — 어도보다 밝고 거칠다.
// 가운데를 지나는 판석 길(어도)은 여기가 아니라 ROAD_SEGMENTS 에 kind:"palace" 로 넣는다.
// pts 는 PLACES 와 같은 raw 좌표다. 맵 에디터에서 그려 넣고 고칠 수 있다.
// ※ 아래 경복궁 구역은 건물 좌표에서 어림잡아 넣은 출발점이다 — 에디터에서 실제 모델에 맞춰 다듬으면 된다.
export const GROUND_ZONES = [
  { name: "용산국제업무지구 빈터", kind: "dirt", pts: [[-8400, 4082], [-8342, 4120], [-8330, 4150], [-8420, 4203], [-8505, 4270], [-8655, 4385], [-8650, 4440], [-8620, 4500], [-8790, 4770], [-9150, 5050], [-9420, 5000], [-9400, 4200], [-9000, 4060], [-8700, 4045]] },
  { name: "광화문 안마당", kind: "dirt", noPaint: true, pts: [[-6628.5, -3708.4], [-6457.7, -3700.2], [-6449.9, -3864], [-6620.7, -3872.2]] }, // [경복궁]
  { name: "흥례문 마당 남쪽", kind: "dirt", noPaint: true, pts: [[-6612.4, -3887.3], [-6456.6, -3879.9], [-6454.7, -3918.8], [-6610.6, -3926.3]] }, // [경복궁]
  { name: "흥례문 마당 북쪽", kind: "dirt", noPaint: true, pts: [[-6609.5, -3948.3], [-6453.7, -3940.8], [-6450.6, -4004.2], [-6606.5, -4011.7]] }, // [경복궁]
  { name: "근정전 조정(박석)", kind: "bakseok", pts: [[-6605.9, -4024.2], [-6449.5, -4016.7], [-6440.4, -4207.9], [-6596.7, -4215.5]] }, // [경복궁]
  { name: "사정전 마당", kind: "dirt", noPaint: true, pts: [[-6590.5, -4228.7], [-6445.2, -4221.7], [-6443, -4268.1], [-6588.3, -4275.1]] }, // [경복궁]
  { name: "강녕전 마당", kind: "dirt", noPaint: true, pts: [[-6587.8, -4285.1], [-6442, -4278.1], [-6438.6, -4348], [-6584.5, -4355]] }, // [경복궁]
  { name: "교태전 마당", kind: "dirt", noPaint: true, pts: [[-6541.8, -4368], [-6479.9, -4365], [-6479.1, -4382], [-6541, -4385]] }, // [경복궁]
  { name: "자선당 마당", kind: "dirt", noPaint: true, pts: [[-6413.1, -4211.6], [-6371.2, -4209.6], [-6370.4, -4225.6], [-6412.4, -4227.6]] }, // [경복궁]
  { name: "비현각 마당", kind: "dirt", noPaint: true, pts: [[-6347, -4212.5], [-6311.1, -4210.7], [-6310.2, -4228.7], [-6346.2, -4230.5]] }, // [경복궁]
  { name: "동궁 남쪽 마당", kind: "dirt", noPaint: true, pts: [[-6427, -4090.2], [-6317.1, -4084.9], [-6313.3, -4164.8], [-6423.2, -4170.1]] }, // [경복궁]
  { name: "자경전 마당", kind: "dirt", noPaint: true, pts: [[-6400.9, -4424.3], [-6339, -4421.3], [-6338.3, -4436.3], [-6400.2, -4439.3]] }, // [경복궁]
  { name: "흥복전 마당", kind: "dirt", noPaint: true, pts: [[-6542.1, -4486.2], [-6494.2, -4483.8], [-6493.1, -4505.8], [-6541.1, -4508.1]] }, // [경복궁]
  { name: "경회루 앞길", kind: "dirt", noPaint: true, pts: [[-6779.3, -4259.3], [-6624.5, -4251.8], [-6623.8, -4265.8], [-6778.6, -4273.3]] }, // [경복궁]
  { name: "향원지 남쪽 길", kind: "dirt", noPaint: true, pts: [[-6585.6, -4748.5], [-6475.7, -4743.3], [-6475.4, -4749.3], [-6585.3, -4754.5]] }, // [경복궁]
  { name: "광화문 앞 광장 둘레", kind: "dirt", pts: [[-6626.6, -3687.3], [-6628.8, -3641.3], [-6620.1, -3634.9], [-6611.4, -3628], [-6602.7, -3621.6], [-6593.8, -3618.1], [-6585, -3614.2], [-6576.2, -3610.8], [-6567.3, -3607.3], [-6558.4, -3604.9], [-6549.5, -3602.5], [-6540.6, -3601.1], [-6531.6, -3599.6], [-6522.4, -3603.7], [-6513, -3613.2], [-6503.6, -3621.8], [-6494.2, -3629.9], [-6484.8, -3637.4], [-6475.5, -3644], [-6466.2, -3650], [-6464.7, -3679.5]] }, // [경복궁]
  { name: "서빙고역 옆 자재 마당", kind: "dirt", pts: [[-4851.4, 6128], [-4613.6, 6117.8], [-4555.9, 6111.3], [-4643, 6133.1], [-4706.6, 6143.8], [-4792.4, 6149.5], [-4846.6, 6147.8]] },
  { name: "서빙고역 창고 마당", kind: "dirt", pts: [[-4636, 5996], [-4590, 5997], [-4540, 6009], [-4478, 6019], [-4478, 6029], [-4560, 6033], [-4640, 6028]] },
];

// 선로(기찻길) — pts(raw m)를 지나는 곡선, tracks=선로 수, gap=선로 간격, width=자갈 바닥 전체 폭(없으면 자동),
// fence=울타리 종류(fence_types.js, "none"이면 없음), fenceSide=both/left/right, wire: false면 전차선 없음, elev=땅에서 띄우는 높이.
// map_editor.html의 "🚆 선로 추가"로 다룬다(모양은 railway.js). 왕십리역 선로 끝에 붙이면 레일이 이어진다.
export const RAILWAYS = [
  { name: "왕십리역~응봉역 선로", pts: [[2027.9, -879.2], [2036, -770], [2041, -650], [2050, -540], [2072, -410], [2095, -290], [2102, -185], [2093, -65], [2066, 45], [2022, 138], [1965, 215], [1893, 296], [1813, 357], [1730, 415], [1647, 482], [1560.6, 566], [1488.2, 653.4]], tracks: 6, endTracks: 2, mergeLen: 330, gap: 6, fence: "rail_chain", bridgeStyle: "girder" }, // 역을 나서면 6선이 가운데 2선으로 모인다(실제처럼 복선)
  { name: "왕십리역 북쪽 선로", pts: [[1925.0, -1507.7], [1904, -1625], [1888, -1725], [1878, -1840]], tracks: 6, gap: 5.6, fence: "rail_chain" },
  { name: "서울역 북쪽 선로", pts: [[-7326.2, -751.1], [-7337, -850], [-7382, -965], [-7462, -1075], [-7580, -1180]], tracks: 3, gap: 5.6, fence: "rail_chain" },
  // 실제 경원선·경의중앙선 노선(응봉→옥수→한남→서빙고→이촌→용산삼각선→남영→서울역)을 네이버 지도 선로에 맞춰 따라가는 복선(경의중앙선·ITX-청춘·KTX가 함께 쓴다)
  { name: "옥수역~응봉역 선로", pts: [[-607.7, 2317.8], [-500, 2222], [-400, 2137], [-300, 2055], [-200, 1965], [-120, 1880], [-60, 1838], [52, 1748], [213, 1660], [420, 1585], [720, 1435], [1020, 1230], [1180, 1130], [1262, 1052], [1303.8, 986.1]], tracks: 4, endTracks: 2, mergeLen: 240, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },
  { name: "옥수역~한남역 선로", pts: [[-888.2, 2543.2], [-938, 2596], [-1000, 2680], [-1045, 2748], [-1092, 2812], [-1160, 2898], [-1240, 3000], [-1325, 3205], [-1415, 3400], [-1505, 3600], [-1600, 3820], [-1650, 3932], [-1700, 4036], [-1750, 4116], [-1801, 4178], [-1853, 4232], [-1928.8, 4295.5]], tracks: 4, endTracks: 2, mergeLen: 220, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },
  { name: "3호선 옥수역 북쪽 고가", pts: [[-1024.3, 1826], [-1022, 1879.9], [-1018.7, 1929.8], [-1013.8, 1980.1], [-1007, 2030.1], [-997.9, 2076.2]], tracks: 2, gap: 5.6, fence: "none", bridge: true, yA: -28.1 },
  { name: "3호선 동호대교 철교", pts: [[-863.4, 2385.9], [-835, 2440], [-803, 2500], [-750.9, 2600.2], [-715.9, 2667.1], [-590.1, 2904.9], [-300, 3425], [-11.5, 3929.8]], tracks: 2, gap: 5.6, fence: "none", bridge: true, bridgeStyle: "truss", bridgeColor: "#d0702c", trussFrom: 240, yB: -48.5 },
  { name: "한강철교 (6선)", pts: [[-9650, 5730], [-10020, 6175], [-10385, 6615]], tracks: 6, gap: 6, fence: "none", bridge: true, bridgeStyle: "truss", bridgeColor: "#6c747a", yA: -39, yB: -39 },
  { name: "경부선 노량진 방면 (6선)", pts: [[-10385, 6615], [-10459, 6704], [-10585, 6815], [-10750, 6910], [-10950, 6975], [-11200, 7015]], tracks: 6, gap: 6, fence: "rail_chain", bridgeStyle: "girder", yA: -39, bridgeZones: [{ "name": "올림픽대로 한강철교 남단 철교", "x": -10435, "z": 6665, "r": 75, "elev": 10.5 }] },
  { name: "서울역~남영역 경부선 (6선)", pts: [[-7316.9, 1222.3], [-7315, 1450], [-7313, 1780], [-7312, 2020], [-7312, 2240]], tracks: 6, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },
  { name: "남영역~용산역 경부선 (6선)", pts: [[-7312, 2720], [-7320, 2900], [-7342, 3060], [-7366, 3250], [-7400, 3390], [-7455, 3510], [-7525, 3625], [-7600, 3712], [-7690, 3800], [-7837.5, 3940]], tracks: 6, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },
  { name: "용산역~한강철교 경부선 (6선)", pts: [[-8685.9, 4731.3], [-8850, 4885], [-9030, 5055], [-9220, 5240], [-9360, 5380], [-9440, 5475], [-9576, 5641], [-9650, 5730]], tracks: 6, gap: 6, fence: "rail_chain", bridgeStyle: "girder", yB: -39, bridgeZones: [{ "name": "강변북로 한강철교 북단 철교", "x": -9440, "z": 5460, "r": 75, "elev": 12.5 }] },
  { name: "용산역~효창공원앞 선로 (2선)", pts: [[-7781.8, 3998.7], [-7700, 3925], [-7640, 3845], [-7605, 3770], [-7583, 3700], [-7573, 3620], [-7583, 3530], [-7610, 3440], [-7650, 3350], [-7700, 3270], [-7760, 3190]], tracks: 2, gap: 6, fence: "rail_chain", bridgeStyle: "girder", bridgeZones: [{ "name": "경부선을 넘는 철교", "x": -7579, "z": 3688, "r": 55, "elev": 12.5 }, { "name": "백범로를 넘는 철교", "x": -7592, "z": 3490, "r": 45, "elev": 11.5 }] },
  { name: "용산~이촌역 선로 (2선)", pts: [[-8647.3, 4771.9], [-8690, 4825], [-8722, 4900], [-8742, 5000], [-8749, 5090], [-8740, 5180], [-8715, 5280], [-8670, 5385], [-8600, 5475], [-8510, 5553], [-8400, 5605], [-8260, 5640], [-8110, 5645], [-7970, 5622], [-7800, 5577], [-7640, 5535], [-7480, 5509], [-7340, 5505], [-7258, 5511], [-7200, 5519.5], [-7142.8, 5531.6]], tracks: 2, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },
  { name: "이촌~서빙고역 선로 (2선)", pts: [[-6807.2, 5661.8], [-6600, 5745], [-6200, 5900], [-5850, 6040], [-5700, 6075], [-5560, 6091], [-5450, 6092], [-5352.6, 6087.5]], tracks: 2, gap: 6, fence: "rail_chain", bridgeStyle: "girder", bridgeZones: [{ "name": "동작대교 북단 철교", "x": -5695, "z": 6070, "r": 75, "elev": 8.5 }] },
  { name: "서빙고역~한남역 선로 (2선)", pts: [[-4429.5, 6047.8], [-4300, 6040.5], [-4210, 6034], [-4150, 6025], [-4050, 5991], [-3994, 5964], [-3919, 5927], [-3769, 5856], [-3656, 5800], [-3553, 5744], [-3460, 5693], [-3366, 5641], [-3300, 5602], [-3234, 5553], [-3169, 5488], [-3110, 5404], [-3045, 5301], [-2985, 5208], [-2900, 5085], [-2800, 4968], [-2700, 4866], [-2600, 4762], [-2500, 4661], [-2400, 4573], [-2300, 4498], [-2219, 4445]], tracks: 2, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },
];

// 왕십리~서울역 사이 간이역(승강장 플랫폼 돌멩이 1동씩) — 응봉역·옥수역·이촌역·남영역·용산역은 별도 GLB 역사가 있어 제외.
// 향후 PLACES에 같은 역의 실제 GLB 모델이 추가되면 간이 승강장은 자동으로 생략된다.
export const SIMPLE_RAIL_STATIONS = [
  { name: "한남역", station: "한남", line: "경의중앙선", color: "#77C4A3", x: -2143, z: 4390, len: 185, width: 4.8 },
  { name: "용산역", station: "용산", line: "1호선·KTX", color: "#0052A4", x: -8180, z: 4300, len: 230, width: 5.5 },
];
