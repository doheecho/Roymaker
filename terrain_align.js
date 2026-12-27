// ── 실제 지형(models/GameMap.glb)을 네이버 지도 기준 좌표(raw)에 맞추는 값 — 게임과 맵 에디터가 같이 쓴다 ──
// GameMap.glb는 위성사진·지형 내보내기 도구로 만든 거라 자기 좌표(실측에 가까운 단위)가 게임의 raw 좌표(네이버 지도
// 그림을 눈대중으로 환산한 단위 — 도로·건물·텍스처가 전부 이 기준)와 크기·위치가 달랐다. 두 그림에서 같은 자리
// 5곳을 찾아(대현산 배수지공원 잔디 타원, 금북초·금호초 운동장, 행당 테니스장 2곳) 최소제곱으로 맞춘 값이다
// (2026-11-26, 맞춘 뒤 남는 차이 4~10m, 회전은 0.02°라 0으로 둠).
//   raw x = 지형 x × scale + offsetX,   raw z = 지형 z × scale + offsetZ
//   raw y = 지형 y × scale × yScale (2026-12-05: Web Mercator(1/cos 37.555° = 1.261) × scale(1.237) = 1.560배
//   확대되던 지형 높낮이를 yScale = 1/1.560 ≈ 0.641로 보정해 실제 고도 1m = 게임 raw 1.0m로 맞춘다)
// 지형 모델을 새로 뽑으면(범위·원점이 바뀌면) 이 값도 다시 맞춰야 한다.
export const TERRAIN_ALIGN = { scale: 1.2367, yScale: 0.641, offsetX: 227.09, offsetZ: -302.86 };

// ── 지형 모델 파일 — 게임(neighborhood3d.js)과 맵 에디터("위치+고도 뽑기")가 같이 쓴다 ──
// 2026-12-02: 국토정보플랫폼(국토정보맵)에서 받은 수치표고모델(90m 격자, data/terrain/ngii_dem90_seoul_east.img)로
// 높이만 새로 만든 지형으로 바꿨다(tools/ngii_dem_to_glb.py). 예전 GameMap.glb(Blender GIS)와 범위·좌표·위성사진
// 텍스처가 똑같아서 위 TERRAIN_ALIGN 값은 그대로 쓴다. 예전 GameMap.glb 높이는 건물·숲 높이까지 땅으로 잡혀 있어서
// (롯데마트행당점 일대가 우리집보다 33m 높게 나오는 식) 바꿨다. 예전 지형으로 되돌리려면 "models/GameMap.glb"로.
// 같은 날 범위를 왕십리역 중심 10km×10km로 넓혔다(도엽 37608+37705 이어 붙임). 금호동 주변은 예전 위성사진, 바깥은
// 높낮이 색칠 그림이었다. 범위는 models/GameMap_ngii.json.
// 2026-12-03: 네이버 지도·위성 캡처 66장을 이어 붙여(tools/naver_capture_mosaic.py) 범위를 넓혔다 — 같은 날 북한산 캡처 8장을 더해
// 빈 곳 없는 직사각형 약 14.9×20.3km(북한산·우이동~별내, 중계·노원~압구정·대치)로 정리. 지형이 5km 조각 20개(조각마다 위성사진 한 장)로 나뉘고, 첫 조각이 우리집 조각(그림 4096px)이다.
// 금호동 위성사진 위치는 예전 GameMap.glb 위성사진에 맞춰서 TERRAIN_ALIGN은 그대로다.
export const TERRAIN_GLB_FILE = "models/GameMap_ngii.glb";
// 2026-12-25: 서울역 서부(용산~여의도~영등포~상암~김포공항, 16.0×20.3km) NGII DEM 추가 지형 타일
// 2026-12-28: 북쪽(중랑천 서울시계)·동쪽(한강 서울시계) 바깥 땅 — tools/make_riverside/edge_terrain.mjs
export const TERRAIN_EXTRA_GLB_FILES = ["models/GameMap_ngii_west.glb", "models/GameMap_ngii_edge.glb"];
