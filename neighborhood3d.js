// ── 거리 모험 (프린세스메이커 무사수행 느낌의 아주 기본적인 버전) ──
// 실제 동네를 그대로 옮기는 건 접고, 평범한 한국 거리를 흉내 낸 가상의 길을 만들어서
// 그 위를 걸어 다니며 동전을 줍고 불량배를 처리해 용돈을 버는 걸로 바꿨다.
// char_roy_rise1/2.glb(이로이 기본 RISE 유니폼 + 동작 40개 — 모든 캐릭터가 공유한다),
// 옷·엄마·행인 모델에는 동작이 없고 위 두 묶음을 가져다 쓴다(뼈대가 같은 믹사모 리그).
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { clone as cloneSkinned } from "three/addons/utils/SkeletonUtils.js";
import * as MAP_DATA from "./map_data.js?v=20261220a";
import { RIVERS, RIVER_BANK_ABOVE, RIVER_BED_BELOW } from "./river_data.js?v=20261207c";
import { computeRoadMarkings, markedRanges, slicePolyline, roadLook, pointInPoly2D, isElevatedRoad, roadOneway } from "./road_markings.js?v=20261220a";
import { FENCE_TYPES, DEFAULT_FENCE_TYPE } from "./fence_types.js?v=20261218a";
import { TERRAIN_ALIGN, TERRAIN_GLB_FILE } from "./terrain_align.js?v=20261205a";
import * as TS from "./terrain_shapes.js?v=20261207b";
import { BG_HOUSES, BG_HOUSE_TINTS } from "./bg_houses_data.js?v=20261207a";
import { buildBgHouses, bakeGlbGeometry } from "./bg_houses.js?v=20261212b";
import { createCityFill } from "./city_fill.js?v=20261212c";
import { createWalkCollision } from "./walk_collision.js?v=20261220a";
import { createGlbSurface } from "./glb_surface.js?v=20261220a";
import { buildAptComplexes, getLowAptKit } from "./apt_complexes.js?v=20261220a";

let bgHouseSystem = null;
let cityFill = null; // 캐릭터 주변을 실제 성동구처럼 자동으로 채우는 시스템(city_fill.js)
let aptComplexSystem = null;

const { PLACES, ROAD_SEGMENTS, TREES, PARKS } = MAP_DATA;
// ── 🚇 지하철역 출입구: 유형 "지하철역" + station(역 이름, data/subway_stations.tsv의 역명) [+ line(노선명)] ──
// 모델을 따로 안 적으면 노선별 기본 출입구 모델을 쓴다(버스정류장 쉘터처럼 한 번만 받아 자리마다 복사).
// 맵 에디터에서 위치·방향·모델을 바꾸면 그대로 따른다. 이 출입구는 모두 노선도(지하철 타기) 입구가 되고,
// 다른 역에서 타고 오면 그 역 출입구 중 하나로 나온다.
const SUBWAY_LINE_MODELS = {
  "5호선": "models/place_신금호역5.glb",
  "2호선": "models/place_상왕십리역2.glb",
};
const SUBWAY_DEFAULT_MODEL = "models/place_왕십리역3.glb"; // 그 밖의 노선
const SUBWAY_EXTRA_MODELS = ["models/place_행당역4.glb"];
function subwayStationModelFor(line) {
  return SUBWAY_LINE_MODELS[line] || SUBWAY_DEFAULT_MODEL;
}
PLACES.forEach((p) => {
  if (p.type === "지하철역" && p.station && !p.model) p.model = subwayStationModelFor(p.line);
});
const SUBWAY_EXIT_PLACES = PLACES.filter((p) => p.type === "지하철역" && p.station);
// subway.js(노선도)가 출입구 목록을 가져간다 — data/subway_exits.json에 더해 쓴다
window.__subwayPlaces3D = SUBWAY_EXIT_PLACES.map((p) => ({ placeId: p.id, station: p.station, line: p.line || null, label: p.exitNo ? `${p.exitNo}번 출구` : "출입구" }));
// 길 중간 횡단보도·신호등(맵 에디터 "🚦 신호등 추가"로 찍은 곳) — 예전 map_data.js에는 이 목록이 없을 수 있어서
// 이름을 골라 가져오지 않고(없으면 모듈 전체가 깨진다) 통째로 받아서 있으면 쓴다
const CROSSWALKS = Array.isArray(MAP_DATA.CROSSWALKS) ? MAP_DATA.CROSSWALKS : [];
const FENCES = Array.isArray(MAP_DATA.FENCES) ? MAP_DATA.FENCES : []; // 울타리 토막 { a, b, type, base? }
// 지형 높이(단차): 높이가 다른 구역(예: 금호파크힐스 단지)의 외곽선과 높이 점 — 맵 에디터 "⛰ 지형 높이"로 다룬다
const TERRAIN_ZONES = MAP_DATA.TERRAIN_ENABLED !== false && Array.isArray(MAP_DATA.TERRAIN_ZONES) ? MAP_DATA.TERRAIN_ZONES : []; // TERRAIN_ENABLED: false면 끔
const TERRAIN_POINTS = Array.isArray(MAP_DATA.TERRAIN_POINTS) ? MAP_DATA.TERRAIN_POINTS : [];
// 평지·경사 구역(맵 에디터 "⛰ 평지·경사 구역"): 실제 지형(GameMap.glb) 위에 덮어씌우는 땅 모양 — 학교 운동장처럼
// 평평하게 다진 곳, 교문 진입로 같은 경사로. { name, pts: [[x, z, h?], ...], h?, walls? } (h = 우리집 기준 높이 raw m,
// 점의 h가 없으면 구역 h, 둘 다 없으면 그 자리 실제 지형 높이)
const TERRAIN_SHAPES = Array.isArray(MAP_DATA.TERRAIN_SHAPES) ? MAP_DATA.TERRAIN_SHAPES : [];
// 교차로 구역(맵 에디터 "⭕ 교차로 구역"): 신금호역 교차로처럼 복잡한 다지 교차로를 하나의 구역으로 묶는다
const INTERSECTION_ZONES = Array.isArray(MAP_DATA.INTERSECTION_ZONES) ? MAP_DATA.INTERSECTION_ZONES : [];
// 아파트 단지(지상) 구역(맵 에디터 "🅿️ 아파트 단지"): 주차선·차량·조경수·화단·보안등·벤치 자동 생성
const APT_COMPLEXES = Array.isArray(MAP_DATA.APT_COMPLEXES) ? MAP_DATA.APT_COMPLEXES : [];
// 강(맵 에디터 "💧 물(강) 추가"): 중심선(pts)+width(폭)+depth(주변 지형보다 몇 m 아래)+bankWidth(고수부지 폭)
const WATERS = Array.isArray(MAP_DATA.WATERS) ? MAP_DATA.WATERS : [];
// 맵 에디터 "🚫 자동건물 지우기" 구역 — 안에는 자동 주택(위성사진 채움·도로 자동 배치)이 안 생긴다(예전 map_data.js엔 없을 수 있음)
// 맵 에디터 "🏘️ 자동 주택가 구역" — 자동 주택가(빌라·상가·골목·전봇대 등)는 이 구역 안에만 생긴다.
// style "town" = 주택가(city_fill.js), "oldapt" = 15층 구축 대단지(apt_complexes.js 단지로 넘김), "empty" = 비우기
const FILL_ZONES = (Array.isArray(MAP_DATA.FILL_ZONES) ? MAP_DATA.FILL_ZONES : []).filter((z) => z && Array.isArray(z.pts) && z.pts.length >= 3);
// 바닥 구역: 궁궐 마당처럼 "이 범위 안은 흙바닥/박석" 하고 바닥 재질만 바꾸는 다각형
const GROUND_ZONES = (Array.isArray(MAP_DATA.GROUND_ZONES) ? MAP_DATA.GROUND_ZONES : []).filter((z) => z && Array.isArray(z.pts) && z.pts.length >= 3);
const NO_FILL_ZONES = [...(Array.isArray(MAP_DATA.NO_FILL_ZONES) ? MAP_DATA.NO_FILL_ZONES : []), ...FILL_ZONES.filter((z) => z.style === "empty")];

// 🏢 사무 구역(FILL_ZONES style "office")을 채우는 범용 사무 건물 20종(office_types.js, tools/make_offices) —
// GLB는 CI가 압축(양자화)하니 노드 변환을 구워 넣은 실수 지오메트리로 꺼내고, 밤엔 창불을 켠다
function loadOfficeKit() {
  return gltfLoader.loadAsync("models/offices_kr.glb?v=20261212a").then((gltf) => {
    const geos = [];
    let mat = null;
    gltf.scene.updateMatrixWorld(true);
    gltf.scene.traverse((o) => {
      const m = o.isMesh && /^office_(\d+)$/.exec(o.name || "");
      if (!m) return;
      geos[Number(m[1])] = bakeGlbGeometry(o);
      if (!mat) mat = o.material;
    });
    if (!mat || !geos.length) return null;
    mat.emissive = new THREE.Color(0xffffff);
    mat.emissiveIntensity = 0;
    timeListeners.push((_h, nightLevel) => { mat.emissiveIntensity = nightLevel > 0.15 ? Math.min(1, (nightLevel - 0.15) / 0.75) * 1.05 : 0; });
    return { geos, mat };
  }).catch((e) => { console.warn("[사무 구역] 건물 GLB를 못 불러왔어요", e); return null; });
}const ALL_APT_COMPLEXES = [
  ...APT_COMPLEXES,
  ...FILL_ZONES.filter((z) => z.style === "oldapt").map((z, i) => ({ name: z.name || `구축 대단지 ${i + 1}`, style: "oldapt", seed: Number.isFinite(z.seed) ? z.seed : 200 + i, pts: z.pts })),
];

const ASSET_VERSION = "20261207b";
// 캐릭터·동작 묶음 glb(char_*.glb)만 따로 올리는 버전 — 12월 12~13일에 자동 최적화로 파일이 바뀌었는데
// 위 ASSET_VERSION이 그대로라 폰에 예전 파일이 캐시로 남을 수 있었다. 캐릭터 파일을 바꾸면 이것만 올린다.
const CHAR_ASSET_VERSION = "20261214a";

// 모든 .glb를 이 하나의 로더로 불러온다 — 로더를 호출마다 새로 만들면 매번 파서·확장 설정을
// 다시 구성하는 비용이 들고, meshopt로 압축한 모델(용량 줄이려고 지오메트리를 압축해 둔 것)을
// 읽으려면 디코더를 미리 등록해 둬야 한다.
const gltfLoader = new GLTFLoader();
gltfLoader.setMeshoptDecoder(MeshoptDecoder);

const KEY_DIR = {
  ArrowUp: "up",
  ArrowDown: "down",
  ArrowLeft: "left",
  ArrowRight: "right",
  w: "up",
  s: "down",
  a: "left",
  d: "right",
};
const WALK_SPEED = 3.0; // m/s
const RUN_SPEED = 7.5; // m/s
const FLY_SPEED_PRESETS = [10, 20, 30]; // 자유여행 맵 점검 비행 속도 배율 선택지 (x10 / x20 / x30)
const FLY_SPEED_DEFAULT = 10;
const FLY_DEFAULT_ALT = 3.0; // 비행 시작 기본 고도 (땅보다 20m 상공 = 20 * WORLD_SCALE)
const FLY_MIN_ALT = 0.25; // 최소 비행 고도 (~1.7 raw m)
const FLY_MAX_ALT = 45.0; // 최대 비행 고도 (300 raw m 상공)
const FLY_VERT_SPEED = 4.5; // 상승·하강 속도 (30 raw m/s)
const NORMAL_FOG_NEAR = 20;
const NORMAL_FOG_FAR = 180;
const NORMAL_CAM_FAR = 300;
const FLY_FOG_NEAR = 80;
const FLY_FOG_FAR = 520;
const FLY_CAM_FAR = 700;
// GameMap_ngii.glb의 Web Mercator(EPSG:3857) 원점 — tools/ngii_dem_to_glb.py · models/GameMap_ngii.json과 동일
const WM_ORIGIN_X = 14140452.565;
const WM_ORIGIN_Y = 4516947.625;
const EARTH_RADIUS_M = 6378137.0;
function rawToLatLng(rx, rz) {
  const lx = (rx - TERRAIN_ALIGN.offsetX) / TERRAIN_ALIGN.scale;
  const lz = (rz - TERRAIN_ALIGN.offsetZ) / TERRAIN_ALIGN.scale;
  const wx = WM_ORIGIN_X + lx;
  const wy = WM_ORIGIN_Y - lz;
  const lat = (2 * Math.atan(Math.exp(wy / EARTH_RADIUS_M)) - Math.PI / 2) * (180 / Math.PI);
  const lng = (wx / EARTH_RADIUS_M) * (180 / Math.PI);
  return { lat, lng };
}

// "춤추기"를 누르면 이 중 하나를 무작위로 고른다(걷기·달리기 같은 이동 동작은 제외).
// 이름은 동작 묶음(char_roy_rise1~6.glb)에 들어 있는 클립 이름 그대로다 —
// animations.csv에서 "춤목록" 칸이 O인 줄과 같아야 한다(춤을 더하거나 뺄 때 둘 다 고칠 것).
// rise2~5는 춤추기를 누를 때 비로소 받는다(loadAnimLibraryExtra).
const DANCE_POOL = [
  "Boom_Dance", // rise1
  "Gangnam_Groove",
  "Magic_Genie",
  "Not_Your_Mom",
  "ymca_dance",
  "Cardio_Dance", // rise2
  "Crystal_Beads",
  "Hip_Hop_Dance_1",
  "Hip_Hop_Dance_2",
  "Hip_Hop_Dance_3",
  "Indoor_Swing",
  "Superlove_Pop_Dance",
  // 승리 응원(Victory_Cheer)·스텝 힙합 댄스(Step_Hip_Hop_Dance)·브레이크댄스 1990(Breakdance_1990)은
  // Meshy 분류가 춤추기가 아니라서 뺐다(2026-12-14 사장님 지시) — animations.csv의 춤목록 칸과 같다.
  "Denim_Pop_Dance", // rise5
  "FunnyDancing_01",
  "FunnyDancing_02",
  "FunnyDancing_03",
  "OMG_Groove",
  "Shake_It_Off_Dance",
  "Fast_Lightning", // Meshy 표에서 "빠른 번개"를 춤추기로 분류했다
];
// 엄마도 로이와 같은 동작 묶음을 쓴다 — 같은 춤을 같은 포즈로 출 수 있다(사장님 요청).
const MOM_DANCE_POOL = DANCE_POOL;

// ── 동네 생김새: 건물(PLACES)·도로(ROAD_SEGMENTS)·가로수(TREES)·공원(PARKS)은 map_data.js에 있다 ──
// map_editor.html에서 지도 위 건물/도로/나무/공원을 추가·삭제·드래그해 고친 뒤 "내보내기"를
// 누르면 map_data.js 전체를 바꿔치기할 수 있는 코드가 나온다 — neighborhood3d.js는 건드릴
// 필요가 없다.

// 유형별 기본 크기·색(사진 참고 — 금호파크힐스는 흰색/베이지 바탕에 주황 포인트, 각 상점은 실제 브랜드 색을 흉내)
const TYPE_STYLE = {
  "아파트": { w: 22, d: 13, color: 0xede4d6, accent: 0xc9784a },
  "카페": { w: 13, d: 11, color: 0x173a66 },
  "기타": { w: 12, d: 10, color: 0x9fb0c0 },
  "학교": { w: 30, d: 16, color: 0xdccba0 },
  "도서관": { w: 14, d: 12, color: 0x7fa0b0 },
  "보건소": { w: 13, d: 11, color: 0x8fb5c5 },
  "학원": { w: 12, d: 10, color: 0x3d6fae },
  "중형마트": { w: 14, d: 12, color: 0xff8c3c },
  "대형마트": { w: 20, d: 16, color: 0xc81432 },
  "편의점": { w: 10, d: 9, color: 0x6a2c91 },
  "식당": { w: 11, d: 10, color: 0xe0a040 },
  "버스정류장": { w: 4.5, d: 3, color: 0xb8c4cc }, // 정류장 1.5배(BUS_STOP_SCALE)에 맞춘 크기. TYPE_STYLE에 없어서 "기타"(12x10) 박스로 대체되던 것 — 실제 asset_버스정류장.glb가 스트리밍되기 전 임시 박스가 건물 크기로 커 보이던 문제(금파힐후문 근처에서 확인)
};
const NAME_COLOR_OVERRIDE = {
  "파리바게뜨": 0x163a73,
  "메가MGC커피": 0x8c1f1f,
};
// 실제 축척(1유닛=1m) 그대로 쓰면 건물이 너무 거대하고 이동도 한없이 느려져서,
// 지도 화면에서 움직이는 정도로 느껴지도록 전체를 줄여 쓴다 — 113동(우리집) 건물 밑변이
// 이로이 캐릭터(키 1.7) 두 배쯤 되도록 축척을 잡았다(22m짜리 폭 → 약 3.3)
const WORLD_SCALE = 0.15;

// ════════════════════════════════════════════════════════════════════════════
// ── 지형 높이(단차) — 주인공 집이 있는 금호파크힐스처럼 바깥 도로보다 높은 단지 ──
// · map_data.js의 TERRAIN_ZONES(구역 외곽선)과 TERRAIN_POINTS(높이 점, h = 바깥 도로 기준 "층", 1층 = 3m)로
//   구역 안의 땅 높이를 정한다: 높이 점들 사이는 거리에 반비례하는 가중 평균(가까운 점일수록 크게)으로 부드럽게 잇는다.
// · 구역 밖은 높이 0(지금까지처럼 평평). 구역 경계에는 옹벽(+높으면 위에 난간)을 세운다 — 단지 출입구(높이 0인
//   점을 둔 곳)는 옹벽 없이 경사로가 된다.
// · 게임 계산(걷기·충돌·행인·차 경로 등)은 전부 평평한 땅 기준 그대로 두고, "그릴 때만" 구역 안의 모든 꼭짓점을
//   그 자리 땅 높이만큼 올린다(three.js의 project_vertex·worldpos_vertex 조각을 고쳐서 — 건물·도로·나무·사람·차·
//   캐릭터·그림자까지 한 번에 같이 올라간다). 구역 밖 물체는 계산을 바로 건너뛰어서 부담이 거의 없다.
// ════════════════════════════════════════════════════════════════════════════
const TERRAIN_FLOOR_M = 3; // 1층 높이(raw m)
const terrainZones = TERRAIN_ZONES.map((zone) => {
  const poly = (zone.poly || []).map(([x, z]) => [x * WORLD_SCALE, z * WORLD_SCALE]);
  if (poly.length < 3) return null;
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  poly.forEach(([x, z]) => { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); });
  return { name: zone.name || "", poly, box: [x0, z0, x1, z1], points: [] };
}).filter(Boolean);
function pointInPoly2(x, z, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const a = poly[i], b = poly[j];
    if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
}
// 높이 점은 그 점이 들어 있는(또는 경계에서 15m 안인) 구역에 속한다 — 출입구 점은 경계선 위에 찍어도 된다
TERRAIN_POINTS.forEach((pt) => {
  const x = pt.x * WORLD_SCALE, z = pt.z * WORLD_SCALE, h = (pt.h || 0) * TERRAIN_FLOOR_M * WORLD_SCALE;
  const zone = terrainZones.find((zn) => pointInPoly2(x, z, zn.poly)) ||
    terrainZones.find((zn) => zn.poly.some((a, i) => { const b = zn.poly[(i + 1) % zn.poly.length]; return distToSegmentRaw(x, z, a, b) < 15 * WORLD_SCALE; }));
  if (zone) zone.points.push([x, z, h]);
});
function distToSegmentRaw(px, pz, a, b) {
  const dx = b[0] - a[0], dz = b[1] - a[1];
  const L2 = dx * dx + dz * dz || 1e-9;
  const t = Math.max(0, Math.min(1, ((px - a[0]) * dx + (pz - a[1]) * dz) / L2));
  return Math.hypot(px - a[0] - dx * t, pz - a[1] - dz * t);
}
const TERRAIN_EPS = 0.006; // 가중치 계산의 작은 값(월드² — 높이 점 바로 위에서 0으로 나누지 않게)
// 구역 안 땅 높이(외곽선 검사 없이) — 셰이더와 같은 식
function zoneHeightRaw(zone, x, z) {
  if (!zone.points.length) return 0;
  let sw = 0, sh = 0;
  for (const [px, pz, h] of zone.points) {
    const w = 1 / ((x - px) * (x - px) + (z - pz) * (z - pz) + TERRAIN_EPS);
    sw += w;
    sh += w * h;
  }
  return sh / sw;
}
// 월드 좌표 (x, z)의 땅 높이(월드 단위) — 구역 밖이면 0
function terrainAt(x, z) {
  for (const zone of terrainZones) {
    const [x0, z0, x1, z1] = zone.box;
    if (x < x0 || x > x1 || z < z0 || z > z1) continue;
    if (pointInPoly2(x, z, zone.poly)) return zoneHeightRaw(zone, x, z);
  }
  return 0;
}
// 셰이더용 함수(구역·점 값을 상수로 박아 넣는다 — 맵을 불러올 때 한 번 만든다)
function buildTerrainGLSL() {
  const f = (v) => (Number.isInteger(v) ? v.toFixed(1) : String(+v.toFixed(5)));
  const parts = ["float nbZoneH(vec2 p, int zi) { return 0.0; }"];
  const insideFns = [], heightFns = [];
  terrainZones.forEach((zone, zi) => {
    const n = zone.poly.length, m = Math.max(1, zone.points.length);
    const pts = zone.points.length ? zone.points : [[0, 0, 0]];
    parts.push(`const vec2 NB_POLY${zi}[${n}] = vec2[${n}](${zone.poly.map(([x, z]) => `vec2(${f(x)}, ${f(z)})`).join(", ")});`);
    parts.push(`const vec3 NB_PTS${zi}[${m}] = vec3[${m}](${pts.map(([x, z, h]) => `vec3(${f(x)}, ${f(z)}, ${f(h)})`).join(", ")});`);
    parts.push(`bool nbIn${zi}(vec2 p) {
  if (p.x < ${f(zone.box[0])} || p.x > ${f(zone.box[2])} || p.y < ${f(zone.box[1])} || p.y > ${f(zone.box[3])}) return false;
  bool c = false;
  for (int i = 0, j = ${n - 1}; i < ${n}; j = i++) {
    vec2 a = NB_POLY${zi}[i], b = NB_POLY${zi}[j];
    if (((a.y > p.y) != (b.y > p.y)) && (p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x)) c = !c;
  }
  return c;
}
float nbH${zi}(vec2 p) {
  float sw = 0.0, sh = 0.0;
  for (int i = 0; i < ${m}; i++) { vec2 d = p - NB_PTS${zi}[i].xy; float w = 1.0 / (dot(d, d) + ${f(TERRAIN_EPS)}); sw += w; sh += w * NB_PTS${zi}[i].z; }
  return sh / sw;
}`);
    insideFns.push(`nbIn${zi}(p)`);
    heightFns.push(`if (nbIn${zi}(p)) return nbH${zi}(p);`);
  });
  parts.push(`bool nbInZone(vec2 p) { return ${insideFns.join(" || ") || "false"}; }`);
  // 외곽선 검사 없이(구역 사각 범위 안이면) 그 구역 높이 — 땅 메시 가장자리가 옹벽 꼭대기까지 꽉 차게
  parts.push(`float nbTerrainAny(vec2 p) { ${terrainZones.map((zone, zi) => `if (p.x >= ${f(zone.box[0] - 2)} && p.x <= ${f(zone.box[2] + 2)} && p.y >= ${f(zone.box[1] - 2)} && p.y <= ${f(zone.box[3] + 2)}) return nbH${zi}(p);`).join(" ")} return 0.0; }`);
  parts.push(`float nbTerrain(vec2 p) { ${heightFns.join(" ")} return 0.0; }`);
  return parts.slice(1).join("\n");
}
if (terrainZones.length) {
  // 모든 재질의 정점 위치 계산(project_vertex)과 그림자·환경용 월드 위치(worldpos_vertex)에 땅 높이를 더한다
  THREE.ShaderChunk.common += "\n" + buildTerrainGLSL() + "\n";
  THREE.ShaderChunk.project_vertex = THREE.ShaderChunk.project_vertex.replace(
    "mvPosition = modelViewMatrix * mvPosition;",
    "vec4 nbWorldPos = modelMatrix * mvPosition;\n#ifndef NB_TERRAIN_BAKED\nnbWorldPos.y += nbTerrain(nbWorldPos.xz);\n#endif\nmvPosition = viewMatrix * nbWorldPos;"
  );
  THREE.ShaderChunk.worldpos_vertex = THREE.ShaderChunk.worldpos_vertex.replace(
    "worldPosition = modelMatrix * worldPosition;",
    "worldPosition = modelMatrix * worldPosition;\n#ifndef NB_TERRAIN_BAKED\n\tworldPosition.y += nbTerrain(worldPosition.xz);\n#endif"
  );
}
// 도로 지도(kakaomap_road1.png, 사용자가 건물번호 지도와 같은 위성사진 위에 빨간색으로 도로를
// 직접 칠해 준 버전) 기준. 이 지도는 번호 지도(kakaomap_number.png)와 완전히 같은 사진이라, 건물
// 좌표를 구할 때 썼던 것과 같은 축척·기준점으로 도로 모양을 그대로 옮길 수 있었다 — 빨간색 영역을
// 이미지 처리(색상 추출→스켈레톤화→그래프 추출)로 따서 중심선과 각 구간의 실제 두께를 함께 구했고,
// 두께 분포(3~5m / 13m 안팎 / 19~29m / 30m 이상)를 그대로 골목·보통길·큰길·난계로급 4단계 폭으로
// 옮겼다. map_data.js의 각 구간은 이 상수 대신 실측한 raw 숫자를 그대로 쓰지만(map_editor.html이
// 혹시 몰라 이 이름들도 폭으로 해석할 수 있게 남겨 둔다), 표면 색·중앙선·차선은 폭 숫자 자체로
// 구간마다 정한다(roadLook: 도로 종류 kind·왕복 차로 수 lanes·폭 — 아래 "도로 모양" 설명 참고).
const ROAD_MAJOR = 16; // 난계로·사거리 교차로 등 가장 두껍게 칠해진 간선도로
const ROAD_WIDE = 10; // 그다음으로 두꺼운 큰길
const ROAD_MEDIUM = 6; // 단지 안 보통 도로
const ROAD_NARROW = 3.5; // 가늘게 칠해진 좁은 길(차선 없음) — 이 폭 이하는 차선을 아예 안 그린다
// PLACES·ROAD_SEGMENTS는 map_data.js로 옮겼다(map_editor.html에서 그 파일 전체를 통째로 바꿔 쓸 수 있게).

const AREA_MARGIN = 8;
// 도로가 건물보다 더 넓게 뻗어 있는 구간(예: 롯데마트 너머)도 있어서, 바닥·이동범위는 건물과
// 도로 좌표를 모두 합쳐서 계산한다
const ALL_COORD_XS = [...PLACES.map((p) => p.x), ...ROAD_SEGMENTS.flatMap((s) => [s.a[0], s.b[0], ...(s.curve ? [s.curve[0]] : [])])];
const ALL_COORD_ZS = [...PLACES.map((p) => p.z), ...ROAD_SEGMENTS.flatMap((s) => [s.a[1], s.b[1], ...(s.curve ? [s.curve[1]] : [])])];
const AREA_MIN_X = Math.min(...ALL_COORD_XS) * WORLD_SCALE - AREA_MARGIN;
const AREA_MAX_X = Math.max(...ALL_COORD_XS) * WORLD_SCALE + AREA_MARGIN;
const AREA_MIN_Z = Math.min(...ALL_COORD_ZS) * WORLD_SCALE - AREA_MARGIN;
const AREA_MAX_Z = Math.max(...ALL_COORD_ZS) * WORLD_SCALE + AREA_MARGIN;
// 캐릭터가 걸어갈 수 있는 범위 — 처음엔 위 동네 범위, 실제 지형(GameMap_ngii.glb)을 불러오면 지형 끝까지로 넓힌다
// (2026-12-03: 지형이 약 15×20km로 넓어졌는데 이동은 예전 동네 범위에서 막혀 있었다)
let WALK_MIN_X = AREA_MIN_X, WALK_MAX_X = AREA_MAX_X, WALK_MIN_Z = AREA_MIN_Z, WALK_MAX_Z = AREA_MAX_Z;

const ENEMY_COUNT = 5;
const PICKUP_RADIUS = 1.7;
// 거리 모험을 본편 능력치와 연결한다 — 스트레스·비행화가 높을수록 불량배가 늘고, 인싸력이
// 충분하면 친구가 동네에 나와 있어서 만나 놀 수 있다(main.js의 getAdventureStatContext로 읽어온다).
const ENEMY_COUNT_MAX = 10;
const ENEMY_STRESS_THRESHOLD = 50; // 이 값을 넘는 스트레스 10점마다 불량배 +1
const ENEMY_STRESS_STEP = 10;
const ENEMY_DELINQUENCY_STEP = 15; // 비행화 15점마다 불량배 +1
const FRIEND_INSA_THRESHOLD = 30; // 인싸력이 이 이상이면 친구가 등장한다
function enemyCountForStats(ctx) {
  const stressBonus = Math.max(0, Math.floor((ctx.stress - ENEMY_STRESS_THRESHOLD) / ENEMY_STRESS_STEP));
  const delinquencyBonus = Math.floor(ctx.delinquency / ENEMY_DELINQUENCY_STEP);
  return Math.min(ENEMY_COUNT_MAX, ENEMY_COUNT + stressBonus + delinquencyBonus);
}

let renderer, scene, camera, clock, mixer, character;
let actions = {};
let currentAction = null;
let rafId = null;
let ready = false;
let loading = false;
let canvasEl, loadingEl, danceBtnEl, walkBtnEl, runBtnEl, jumpBtnEl, momBtnEl, phone3dBtnEl, hudEl, goalHudEl, toastEl, resetBtnEl, dpadEl;
let flyGroupEl, flyBtnEl, flyAltEl, flyUpBtnEl, flyDownBtnEl, flyLandBtnEl;
let joystickEl, joystickKnobEl;
let wrapEl, fullscreenBtnEl, exitFullscreenBtnEl, topZoneEl, exitBtnHideTimer = null;
let mom = null;
let momMixer = null;
let momActions = {};
let momLoading = false;
let momPendingCallback = null;
// 엄마 심부름(main.js의 runMomErrand)과 주고받는 상태 — phase: "toStore"|"awaitingDialog"|"toHome"
let currentErrand = null;
const placeHighlights = {}; // place.id -> 목적지 표시용 주황 점멸 스프라이트(하늘색 배경에 잘 보이게)
const keys = { up: false, down: false, left: false, right: false };
let moveMode = "walk"; // "walk" | "run"
let flyMode = false;
let flySpeedMult = FLY_SPEED_DEFAULT;
let flyAltitude = FLY_DEFAULT_ALT;
let flyAscend = false;
let flyDescend = false;
let preFlyMoveMode = null;
let flyHudTimer = 0;
let dancing = false;
let danceLoaded = false;
let jumping = false;
let jumpVelY = 0;
let jumpAirTime = 0;
let jumpLaunchDirX = 0;
let jumpLaunchDirZ = 0;
let jumpLaunchSpeed = 0;
const JUMP_VEL = 4.6; // 도약 초기 상승 속도 (최고점 ≈ 0.78 월드단위 ≈ 5.2m raw — 난간·울타리·옹벽 턱을 훌쩍 넘음)
const JUMP_GRAVITY = 13.5; // 중력 가속도 (평지 체공 약 0.68초)
const JUMP_FORWARD_BOOST = 1.25; // 앞방향 누른 채 점프할 때 앞으로 힘차게 도약하는 배율
let toastTimer = null;

let items = [];
let enemies = [];
let strangers = [];
let friends = [];
let npcEncounterCooldown = 0;
let lastNpcSpawnDay = null;

// ── 카메라: 캐릭터를 중심으로 도는 궤도(드래그로 회전, 휠로 확대/축소) ──
// 게임을 열자마자 113동 1-2호 출입구 앞(캐릭터 바로 뒤에서 나무·두 출입구·금호119안전센터/
// 금호고등학교 이름표가 함께 보이는 구도)에서 시작하도록 맞춘 값 — 플레이어가 직접 돌리고
// 확대/축소하면 당연히 바뀐다(2026-11-22).
let camYaw = 2.8;
let ridingBusLastHeading = null; // 버스 탑승 중 카메라 요(yaw)가 따라갈 감쇠(smoothed) 각도 — 도로가 여러 점으로 꺾인 구간(폴리라인 정점)을 지날 때 차체 진행방향이 순간적으로 꺾이는데, 이 값은 그걸 부드럽게 눌러 따라가서 화면이 홱 돌아가지 않게 한다. 매 프레임 "감쇠된 각도가 변한 만큼만" camYaw를 같이 돌려서, 사용자가 드래그로 맞춰 둔 상대 각도(예: 버스 전면)는 그대로 유지한다
let ridingBusSmoothedGroundY = null; // 같은 이유로 탑승 중 카메라 높이도 감쇠 — 지형 삼각형 경계를 지날 때 생기는 미세한 높낮이 단차를 흡수한다
let camPitch = 0.26;
let camDistance = 3.6; // 캐릭터가 더 작아진(CHAR_SCALE 0.25) 만큼, 화면에서 너무 작고 멀어 보이지 않게 조금 당김(2026-11-22)
// 위아래 시선: 아래(-)부터 위(+)까지 거의 전 범위(±83°). 정확히 ±90°는 카메라가 뒤집혀서 피한다
const CAM_PITCH_MIN = -1.45;
const CAM_PITCH_MAX = 1.45;
// 카메라가 보는 지점(피벗) 높이 — 여기를 낮추면 카메라가 아무리 가까이·어떤 각도로 돌아도
// 그 높이를 중심으로 프레임이 잡힌다(회전은 이 점을 중심으로 도는 것뿐이라, 각도를 돌리는
// 걸로는 "얼굴만 꽉 차 보이는" 구도 자체를 못 바꾼다 — 피벗 높이 자체를 내려야 한다).
// 머리 높이(옛 CHAR_SCALE=0.5 기준 0.6 → 지금 CHAR_SCALE=0.25면 비례상 0.3)보다도 더 내려서
// 가슴께에 둬, 최대로 확대해도 얼굴만이 아니라 상반신까지 같이 보이게 했다(2026-11-22).
const CAM_LOOK_Y = 0.2;
const CHAR_SCALE = 0.25; // 이로이·엄마는 원래의 1/4 크기 — 15층 건물 대비 실제 사람 키 비율에 더 가깝게(2026-11-22, 기존 1/2에서 한 번 더 줄임)
const CAM_DIST_MIN = 0.4; // 더 바짝 확대할 수 있게 더 줄임(2026-11-22, 기존 0.75에서)
const CAM_DIST_MAX = 40;
const CAM_DIST_FLY_MAX = 80;
let dragging = false;
let lastPointer = { x: 0, y: 0 };

function isNeighborhoodViewActive() {
  return document.getElementById("main-view")?.dataset.view === "neighborhood";
}
function rand(min, max) {
  return min + Math.random() * (max - min);
}

function is3DWorldPaused() {
  return !!window.isWorld3DPaused?.();
}

window.addEventListener("keydown", (ev) => {
  if (!isNeighborhoodViewActive()) return;
  if (ev.target && /INPUT|TEXTAREA|SELECT/.test(ev.target.tagName)) return;
  const lowKey = ev.key.toLowerCase();
  // 자유여행 맵 점검용 숨겨진 단축키 Shift+F: 고속 비행 켜고 끄기
  if (ev.shiftKey && lowKey === "f" && !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
    if (canUseFlyMode()) {
      ev.preventDefault();
      setFlyMode(!flyMode);
    }
    return;
  }
  // 개발용 단축키 P: 현재 이로이 발밑 raw 좌표를 world3d_triggers.json용 JSON 조각으로 클립보드 복사
  if (lowKey === "p" && !ev.ctrlKey && !ev.metaKey && !ev.altKey && character) {
    const rx = +(character.position.x / WORLD_SCALE).toFixed(1);
    const rz = +(character.position.z / WORLD_SCALE).toFixed(1);
    let nearest = null, best = Infinity;
    for (const p of PLACES) {
      const d = Math.hypot(p.x - rx, p.z - rz);
      if (d < best) { best = d; nearest = p; }
    }
    const snippet = JSON.stringify({
      entryPos: [rx, rz],
      nearestPlace3dId: nearest?.id ?? null,
      nearestName: nearest?.name || "(이름없음)",
    });
    navigator.clipboard?.writeText(snippet).catch(() => {});
    console.log("[3D 좌표 복사]", snippet);
    showToast(`📍 좌표 복사됨: [${rx}, ${rz}] (${nearest?.name || nearest?.id})`, 2500);
    return;
  }
  if (is3DWorldPaused()) return;
  if (flyMode && !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
    if (ev.key === "1" || ev.key === "2" || ev.key === "3") {
      ev.preventDefault();
      setFlySpeedMult(FLY_SPEED_PRESETS[Number(ev.key) - 1]);
      return;
    }
    if (ev.key === " " || lowKey === "e") {
      ev.preventDefault();
      if (document.activeElement?.tagName === "BUTTON") document.activeElement.blur();
      flyAscend = true;
      flyUpBtnEl?.classList.add("pressed");
      return;
    }
    if (lowKey === "q" || lowKey === "c") {
      ev.preventDefault();
      if (document.activeElement?.tagName === "BUTTON") document.activeElement.blur();
      flyDescend = true;
      flyDownBtnEl?.classList.add("pressed");
      return;
    }
  }
  const dir = KEY_DIR[ev.key] || KEY_DIR[lowKey];
  if (!dir && ev.key !== " ") return;
  ev.preventDefault();
  // 화면의 어떤 버튼이 포커스를 들고 있으면 스페이스/방향키가 그 버튼을 다시 누르는 걸로
  // 처리될 수 있어서, 움직이거나 점프하기 전에 포커스를 뺀다
  if (document.activeElement?.tagName === "BUTTON") document.activeElement.blur();
  if (dir) {
    keys[dir] = true;
    return;
  }
  triggerJump();
});
window.addEventListener("keyup", (ev) => {
  const lowKey = ev.key.toLowerCase();
  const dir = KEY_DIR[ev.key] || KEY_DIR[lowKey];
  if (dir) keys[dir] = false;
  if (ev.key === " " || lowKey === "e") {
    flyAscend = false;
    flyUpBtnEl?.classList.remove("pressed");
  }
  if (lowKey === "q" || lowKey === "c") {
    flyDescend = false;
    flyDownBtnEl?.classList.remove("pressed");
  }
});

// ── 글씨 라벨(간판·이름표) — 캔버스에 그려서 늘 카메라를 보는 스프라이트로 띄운다 ──
// 기본 sizeAttenuation(원근에 따라 커짐)만 쓰면 가까이 다가갈수록 한없이 커져서, 상단 동전·불량배
// 표시(HUD)의 글자 크기(14px)를 최대치로 두고 그보다 커지지 않게 화면 픽셀 기준으로 직접 계산해 준다.
// 심부름 목적지를 표시할 둥근 파란 광원 텍스처(한 번만 만들어서 재사용)
let _highlightTexture = null;
function highlightTexture() {
  if (_highlightTexture) return _highlightTexture;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 128;
  const ctx = canvas.getContext("2d");
  // 목적지 표시는 하늘을 등지고 보이는 일이 많다. 예전엔 하늘색(120,200,255)이라 하늘에 묻혀
  // 잘 안 보였다 — 하늘색의 보색인 주황·호박색으로 바꾸고, 가장자리를 덜 흐리게 해서 또렷하게 한다.
  // (주황은 낮의 하늘색뿐 아니라 밤의 남색 하늘, 회색 아스팔트, 초록 나무 어디서나 눈에 띈다.)
  const grad = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  grad.addColorStop(0.00, "rgba(255,255,235,1)"); // 흰 속심
  grad.addColorStop(0.34, "rgba(255,196,48,1)"); // 호박색
  grad.addColorStop(0.60, "rgba(255,124,0,0.96)"); // 진한 주황
  grad.addColorStop(0.80, "rgba(255,96,0,0.42)");
  grad.addColorStop(1.00, "rgba(255,88,0,0)");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 128, 128);
  // 테두리 고리 — 부옇게 번지기만 하면 "연하다"고 느껴져서, 윤곽을 한 줄 넣어 형태를 또렷하게 한다
  ctx.lineWidth = 5;
  ctx.strokeStyle = "rgba(255,238,170,0.95)";
  ctx.beginPath();
  ctx.arc(64, 64, 40, 0, Math.PI * 2);
  ctx.stroke();
  _highlightTexture = new THREE.CanvasTexture(canvas);
  return _highlightTexture;
}

const labelTextureCache = {};
const allLabelSprites = [];
const LABEL_FONT_SIZE = 46; // 캔버스에 그리는 실제 글자 크기(px) — 아래 padY와 함께 캔버스 전체 높이를 이룬다
const LABEL_PAD_Y = 14;
const LABEL_TARGET_FONT_PX = 14; // 화면에 보일 때 글자 높이의 목표 픽셀 크기 — HUD의 font-size:14px과 맞춘다
const VIEW_DISTANCE_KEY = "roymaker-view-distance-m-v1";
const VIEW_DISTANCE_CHOICES_M = [100, 150, 300, 500, 1000];
const DEFAULT_VISIBLE_RANGE_M = 300;
let visibleRangeM = (() => {
  try {
    const v = Number(localStorage.getItem(VIEW_DISTANCE_KEY));
    if (VIEW_DISTANCE_CHOICES_M.includes(v)) return v;
  } catch (err) { /* ignore */ }
  return DEFAULT_VISIBLE_RANGE_M;
})();
function labelVisibleRange() {
  return visibleRangeM * WORLD_SCALE;
}
function currentFillRangeWorld() {
  const coarse = typeof matchMedia === "function" && matchMedia("(pointer: coarse)").matches;
  if (visibleRangeM === DEFAULT_VISIBLE_RANGE_M) return coarse ? 44 : 58;
  return visibleRangeM * WORLD_SCALE;
}
function normalFogCamForViewDistance(m) {
  if (m === DEFAULT_VISIBLE_RANGE_M) {
    return { fogNear: NORMAL_FOG_NEAR, fogFar: NORMAL_FOG_FAR, camFar: NORMAL_CAM_FAR, skyScale: 1 };
  }
  if (m <= 100) return { fogNear: 14, fogFar: 100, camFar: 220, skyScale: 1 };
  if (m <= 150) return { fogNear: 18, fogFar: 130, camFar: 250, skyScale: 1 };
  if (m <= 500) return { fogNear: 48, fogFar: 240, camFar: 380, skyScale: 1.35 };
  return { fogNear: 95, fogFar: 380, camFar: 540, skyScale: 1.85 };
}
// 7(102·106·107·108 커뮤니티동)은 glb 하나가 네 동을 다 덮고 있는데, 로딩/가시성 기준점은
// 그 glb를 올려 둔 107동 자리 하나뿐이다. 가장 먼 모서리인 106동 쪽은 그 기준점에서 약
// 323m 떨어져 있어서 기본 300m 범위를 살짝 넘어 — 106동 쪽에 서면 주변은 다 보이는데 이
// 건물(모델+플레이스홀더)만 통째로 사라진다. 이 동만 범위를 여유 있게 늘려서 해결한다.
const VISIBLE_RANGE_OVERRIDE_M = { 7: 400, 244: 550, 245: 550 };
function visibleRangeFor(id) {
  if (VISIBLE_RANGE_OVERRIDE_M[id] != null) return Math.max(visibleRangeM, VISIBLE_RANGE_OVERRIDE_M[id]) * WORLD_SCALE;
  const pl = PLACES.find((p) => p.id === id);
  if (pl && isParkHillsCommunityBaseModel(pl)) return Math.max(visibleRangeM, 550) * WORLD_SCALE;
  return visibleRangeM * WORLD_SCALE;
}
function applyViewDistanceToScene() {
  const fillR = currentFillRangeWorld();
  bgHouseSystem?.setViewRange?.(fillR);
  cityFill?.setViewRange?.(fillR);
  aptComplexSystem?.setViewRange?.(visibleRangeM === DEFAULT_VISIBLE_RANGE_M ? null : fillR);
  if (typeof applyFlyCameraRange === "function") applyFlyCameraRange(!!flyMode);
  if (character) {
    updatePlaceVisibility();
    updateLabelVisibility();
    bgHouseSystem?.updateVisibility?.(character.position);
    aptComplexSystem?.updateVisibility?.(character.position);
    cityFill?.update?.(character.position);
  }
  modelStreamTimer = MODEL_STREAM_CHECK_INTERVAL;
}
window.set3DViewDistance = function set3DViewDistance(meters) {
  const v = Number(meters);
  if (!VIEW_DISTANCE_CHOICES_M.includes(v)) return;
  visibleRangeM = v;
  applyViewDistanceToScene();
};
function makeLabelSprite(text, scale = 0.05) {
  if (!labelTextureCache[text]) {
    const canvas = document.createElement("canvas");
    const ctx = canvas.getContext("2d");
    const fontSize = LABEL_FONT_SIZE;
    ctx.font = `bold ${fontSize}px sans-serif`;
    const padX = 20;
    const padY = LABEL_PAD_Y;
    canvas.width = Math.ceil(ctx.measureText(text).width) + padX * 2;
    canvas.height = fontSize + padY * 2;
    ctx.font = `bold ${fontSize}px sans-serif`;
    ctx.fillStyle = "rgba(30, 30, 35, 0.72)";
    if (ctx.roundRect) {
      ctx.beginPath();
      ctx.roundRect(0, 0, canvas.width, canvas.height, 14);
      ctx.fill();
    } else {
      ctx.fillRect(0, 0, canvas.width, canvas.height);
    }
    ctx.fillStyle = "#fff";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(text, canvas.width / 2, canvas.height / 2 + 2);
    const texture = new THREE.CanvasTexture(canvas);
    texture.minFilter = THREE.LinearFilter;
    labelTextureCache[text] = { texture, w: canvas.width, h: canvas.height };
  }
  const { texture, w, h } = labelTextureCache[text];
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture, depthTest: false, sizeAttenuation: false }));
  sprite.userData.baseW = w * scale;
  sprite.userData.baseH = h * scale;
  sprite.scale.set(sprite.userData.baseW, sprite.userData.baseH, 1);
  sprite.renderOrder = 999;
  allLabelSprites.push(sprite);
  return sprite;
}

// sizeAttenuation을 꺼 뒀으니(그래야 최대 크기를 우리가 정할 수 있다) 매 프레임 두 가지 크기를 비교해서
// 더 작은 쪽을 쓴다 — ① 멀어지면 거리에 비례해 작아지는 원래 sizeAttenuation과 같은 크기, ② 화면에서
// 글자 높이가 LABEL_TARGET_FONT_PX(=HUD의 font-size:14px)를 넘지 않는 크기. 그래서 멀리서는 자연스럽게
// 작아지고, 아무리 가까이 가도 HUD 글자 크기 이상으로는 커지지 않는다.
const labelWorldPos = new THREE.Vector3();
function updateLabelScales() {
  if (!camera || !canvasEl) return;
  const canvasH = canvasEl.clientHeight || 1;
  const halfFovRad = (camera.fov / 2) * (Math.PI / 180);
  // scale.y 값이 이것일 때 화면에 LABEL_TARGET_FONT_PX만큼의 "전체 배지 높이"로 보인다
  // (목표는 글자 크기 14px이고, 배지 전체 높이는 캔버스에서 글자가 차지하는 비율만큼 더 크다)
  const badgeTargetPx = LABEL_TARGET_FONT_PX * ((LABEL_FONT_SIZE + LABEL_PAD_Y * 2) / LABEL_FONT_SIZE);
  const targetScaleY = (badgeTargetPx * 2 * Math.tan(halfFovRad)) / canvasH;
  allLabelSprites.forEach((sprite) => {
    // 불량배·친구 이름표처럼 다른 물체에 붙은 라벨은 월드 위치로 거리를 잰다
    const wp = sprite.parent && sprite.parent !== scene ? sprite.getWorldPosition(labelWorldPos) : sprite.position;
    const dist = Math.max(wp.distanceTo(camera.position), 0.01);
    const capFactor = targetScaleY / sprite.userData.baseH;
    const factor = Math.min(1 / dist, capFactor);
    sprite.scale.set(sprite.userData.baseW * factor, sprite.userData.baseH * factor, 1);
  });
}

// 지금 심부름 목적지로 지정된 장소 id 목록 — 이 목록에 있으면 라벨도, 건물(아래
// updatePlaceVisibility)도 거리와 상관없이 항상 보인다.
function missionActiveIds() {
  const activeIds = new Set();
  if (currentErrand?.phase === "toStore") currentErrand.storeIds.forEach((id) => activeIds.add(id));
  else if (currentErrand?.phase === "toHome") activeIds.add(0);
  else {
    const goal = window.getAdventureStatContext?.()?.nextGoal;
    if (goal?.isRemote) {
      const gates = window.getWorld3DTriggers?.()?.remoteGate?.gatePlace3dIds ?? [200, 211];
      gates.forEach((id) => activeIds.add(id));
    } else if (goal?.place3dId != null) {
      activeIds.add(goal.place3dId);
    }
  }
  return activeIds;
}

// 장소 라벨은 캐릭터와 LABEL_VISIBLE_RANGE(약 300m) 안에 있거나, 지금 심부름 목적지로 지정된
// 곳일 때만 보인다 — placeId가 없는 라벨(불량배 이름표 등)은 건드리지 않는다.
function updateLabelVisibility() {
  if (!character) return;
  const activeIds = missionActiveIds();
  const cp = character.position;
  allLabelSprites.forEach((sprite) => {
    const placeId = sprite.userData.placeId;
    if (placeId == null) return;
    if (goalBeaconHiddenIds.has(placeId)) {
      sprite.visible = false; // 미션 도착지 이름표(비컨)가 대신 깜빡이며 보인다
      return;
    }
    if (activeIds.has(placeId)) {
      sprite.visible = true;
      return;
    }
    const dx = cp.x - sprite.position.x;
    const dz = cp.z - sprite.position.z;
    sprite.visible = Math.hypot(dx, dz) <= labelVisibleRange();
  });
}

// 건물 자체(플레이스홀더/실제 glb/교회 첨탑 등을 담은 group)도 라벨과 같은 기준으로
// 보이기/숨기기를 한다 — 심부름 목적지는 멀어도 건물과 이름이 계속 보여야 길을 찾을 수 있다.
function updatePlaceVisibility() {
  if (!character) return;
  const activeIds = missionActiveIds();
  const cp = character.position;
  const inRange = (px, pz, id) => activeIds.has(id) || Math.hypot(cp.x - px, cp.z - pz) <= visibleRangeFor(id);
  placeVisibilityEntries.forEach((e) => {
    e.group.visible = inRange(e.px, e.pz, e.place.id);
  });
  modelStreamEntries.forEach((entry) => {
    entry.inRange = inRange(entry.px, entry.pz, entry.place.id);
    entry.group.visible = entry.inRange;
  });
}

// 기존 평평한 바닥(초록 들판 + 네이버 지도 이미지) — GLB 지형이 꺼져 있거나 못 불러왔을 때만 쓴다
function buildFlatGround(scene) {
  const groundW = AREA_MAX_X - AREA_MIN_X;
  const groundD = AREA_MAX_Z - AREA_MIN_Z;
  const bg = new THREE.Mesh(
    new THREE.PlaneGeometry(groundW, groundD),
    new THREE.MeshStandardMaterial({ color: 0x8fbf72 })
  );
  bg.rotation.x = -Math.PI / 2;
  bg.position.set((AREA_MIN_X + AREA_MAX_X) / 2, -0.03, (AREA_MIN_Z + AREA_MAX_Z) / 2);
  bg.receiveShadow = true;
  bg.renderOrder = -3;
  scene.add(bg);
  // 네이버 지도 이미지를 실제 좌표에 맞춰 바닥에 깐다(없으면 위의 초록 바닥이 그대로 보임)
  buildMapGround(scene);
  return bg;
}

async function buildStaticScene() {
  scene = new THREE.Scene();
  scene.background = new THREE.Color(0xbfe3ff);
  const initView = normalFogCamForViewDistance(visibleRangeM);
  scene.fog = new THREE.Fog(0xbfe3ff, initView.fogNear, initView.fogFar);

  camera = new THREE.PerspectiveCamera(55, 1, 0.1, initView.camFar);

  hemiLight = new THREE.HemisphereLight(0xffffff, 0x8d9a7a, 1.1);
  scene.add(hemiLight);
  const sun = new THREE.DirectionalLight(0xffffff, 1.3);
  sun.position.set(20, 30, 15);
  sun.castShadow = true;
  sun.shadow.mapSize.set(256, 256); // 그림자 맵 256(2026-11-28 512→256, 성능 개선) — 캐릭터 주변만 덮게 좁혀서(updateSunFollow) 여전히 또렷하다
  Object.assign(sun.shadow.camera, { left: -SHADOW_HALF, right: SHADOW_HALF, top: SHADOW_HALF, bottom: -SHADOW_HALF, near: 0.5, far: 120 });
  scene.add(sun);
  scene.add(sun.target);
  sunLight = sun;

  // 실제 지형(GameMap.glb)과 금파힐 통합 모델(place_금파힐통합.glb)을 함께 먼저 불러온 뒤에야
  // 지형 메시 정리·도로·보도·울타리·건물 등을 짓는다 — 그래야 도로·보도가 실제 GLB 바닥면에 정확히 붙고,
  // GameMap.glb 언덕 메시가 금파힐 경사로·데크 위로 천장처럼 튀어나오지 않는다.
  const [terrainRes, preloadedParkHills] = await Promise.all([
    buildGlbTerrain(scene),
    preloadParkHillsBaseModel(),
    loadBusStopData(),
    loadBusLineData(),
  ]);
  const needsFlatGround = terrainRes.needsFlatGround;
  if (preloadedParkHills?.model) {
    extendParkHillsRetainingWallsToTerrain(preloadedParkHills.model);
    buildParkHillsEastPortalApproach(preloadedParkHills.model);
    buildParkHillsBackGateApproach();
    buildParkHillsFrontGateApproach();
    buildParkHillsTerrainMask(preloadedParkHills.model);
    if (!preloadedParkHills.isPreMergedUnified) {
      mergeModelMeshes(preloadedParkHills.model, { includeWalkable: true });
    }
  }
  if (terrainRes.terrainMesh && (terrainShapes.length || parkHillsWalkIndices.size)) {
    const jobs = [[terrainRes.terrainMesh, {}]];
    // 다른 지형 조각도 평지·경사 구역(강 고수부지·강바닥 포함)에 걸치면 똑같이 다듬는다 — 예전엔 가운데 조각만 해서
    // 다른 조각 위에 그린 강(한남대교 쪽 강 1)은 땅이 안 파여 수면을 덮었다(2026-12-06)
    const bb = new THREE.Box3();
    (terrainRes.terrainMeshes || []).forEach((m) => {
      if (m === terrainRes.terrainMesh) return;
      bb.setFromObject(m);
      const hit = terrainShapes.some((S) => S.box && bb.max.x >= S.box[0] && bb.min.x <= S.box[2] && bb.max.z >= S.box[1] && bb.min.z <= S.box[3]);
      // 바깥 조각은 대부분 강처럼 넓고 평평한 구역이라 경계만 잘게(3m), 안쪽은 크게(40m) 나눠 불러오는 시간을 아낀다
      if (hit) jobs.push([m, { bigRaw: 40, smallRaw: 3 }]);
    });
    // 지난번에 다듬어 브라우저에 저장해 둔 결과가 있으면 그걸 쓴다(입력이 하나라도 다르면 열쇠가 달라 새로 계산)
    let keys = null, hits = new Map();
    try { keys = terrainRefineKeys(jobs); hits = await terrainCacheGet(keys); } catch (err) { keys = null; }
    const fresh = new Map();
    jobs.forEach(([m, o], i) => {
      const out = refineTerrainMeshForShapes(m, o, keys ? hits.get(keys[i]) : null);
      if (out && keys) fresh.set(keys[i], out);
    });
    if (keys) terrainCacheSave(keys, fresh);
  }
  const bg = needsFlatGround ? buildFlatGround(scene) : null;

  // 각 건물 사이에 깔린 회색 보행로 — 지도 이미지가 보이도록 숨긴다(예전부터 안 쓰는 비상용)
  const groundW = AREA_MAX_X - AREA_MIN_X;
  const groundD = AREA_MAX_Z - AREA_MIN_Z;
  const plaza = new THREE.Mesh(
    new THREE.PlaneGeometry(groundW * 0.6, groundD * 0.6),
    new THREE.MeshStandardMaterial({ color: 0xc7c7c2 })
  );
  plaza.rotation.x = -Math.PI / 2;
  plaza.position.set((AREA_MIN_X + AREA_MAX_X) / 2, -0.02, (AREA_MIN_Z + AREA_MAX_Z) / 2);
  plaza.receiveShadow = true;
  plaza.visible = false;
  scene.add(plaza);

  // 움직이지 않는 것들(도로·보도·신호등·가로등·나무·바닥)은 만든 뒤 위치 계산을 고정해 매 프레임 비용을 줄인다
  let before = new Set(scene.children);
  buildGroundZones(); // 궁궐 마당 흙바닥·박석 — 공원·도로보다 먼저 깔아 밑에 깔리게 한다
  buildParks();
  buildParkHillsGreenGround(); // 금호파크힐스 단지·주변 녹지 빈 땅에 구글 위성사진 대신 공원 수풀/잔디 텍스처 적용
  buildRoads();
  buildRoadsideProps();
  await conformToTerrain(scene.children.filter((o) => !before.has(o))); // 평평하게 만든 도로·보도·공원 등을 실제 지형에 붙인다
  buildFences();
  buildTerrainWalls();
  buildTerrainShapeWalls(); // 평지·경사 구역 가장자리 옹벽(강 고수부지·수면 포함 — synthesizeWaterShapes로 끼워 넣음)
  buildCheonggyeWalk(); // 청계천 산책로 판석 + 징검다리
  buildWaterSurfaces(); // 강 수면(애니메이션되는 물 재질) — 높이를 직접 구워 넣으므로 conformToTerrain 대상이 아니다
  buildBridgePiers(); // 다리가 강을 지나는 구간에 교각 자동 생성
  buildBridgeSuperstructures(); // 다리 디자인(아치·트러스·사장교·무지개 조명) — 맵 에디터 도로 패널에서 고른다
  buildParkHillsEastRampSidewalks(); // 113~114동 동측 지하주차장 진입로 좌·우측 도보스타일 보도 마감
  buildParkHillsEastPortalApron(); // 113~114동 동측 주차장 입구(출입구 2) 도로·보도 이음새 마감
  tessellateForTerrain(scene.children.filter((o) => !before.has(o)));
  mergeStaticSceneMeshes(scene.children.filter((o) => !before.has(o)), new Set(waterMeshes));
  freezeStaticObjects([...(bg ? [bg] : []), ...scene.children.filter((o) => !before.has(o))]);
  buildPlaces(preloadedParkHills);
  before = new Set(scene.children);
  buildTrees();
  // 아래 셋은 정적 메시 합치기(mergeStaticSceneMeshes)가 끝난 뒤에 만든다 — 특히 먼 도시는
  // 카메라를 따라다녀야 해서 다른 메시와 합쳐지면 안 된다.
  buildContactShadows(); // 건물·나무 밑 접지 그림자(물체가 땅에 가라앉아 보이게)
  buildDistantSkyline(); // 안개 너머 먼 도시 실루엣
  bgHouseSystem = buildBgHouses({
    scene,
    getTerrainY,
    worldScale: WORLD_SCALE,
    timeListeners,
    bgHousesData: BG_HOUSES,
    roads: ROAD_SEGMENTS,
    places: PLACES,
    parks: PARKS,
    terrainShapes: TERRAIN_SHAPES,
    intersectionZones: INTERSECTION_ZONES,
    fences: FENCES,
    isForbidden: (wx, wz) => parkHillsWalkHeightAt(wx, wz) !== null,
    buildingFootprints: BUILDING_FOOTPRINT_OVERRIDE,
    typeStyles: TYPE_STYLE,
    tints: BG_HOUSE_TINTS,
    gltfLoader,
    villaGlbUrl: "models/villas_kr.glb?v=20261211a", // 필로티 빌라 12종(형태 3 × 외벽 4) — 빌라 자리에 무작위로
    noFillZones: NO_FILL_ZONES,
  });
  const fillRange = currentFillRangeWorld();
  bgHouseSystem.setViewRange(fillRange);
  // 위성사진으로 분류한 토지 이용 마스크로 주변을 실제 동네처럼(저층 주택가·상가·숲·가로수·전봇대·주차 차량) 자동 채움
  createCityFill({
    scene,
    bgHouses: bgHouseSystem,
    getTerrainY,
    worldScale: WORLD_SCALE,
    landuseUrl: "img/landuse_core.png?v=20261211a",
    landuseMetaUrl: "img/landuse_core.json?v=20261211a",
    roads: ROAD_SEGMENTS.map((seg, i) => ({
      pts: roadPolyline(seg),
      w: seg.width,
      sw: seg.sidewalk || 0,
      deck: isDeckRoad(seg),
      kind: roadLook(seg).kind,
      gaps: roadMarkings.gaps[i] || [],
      lightSide: hashSeed(seg.a[0], seg.a[1], seg.b[0], seg.b[1], "light") % 2 === 0 ? 1 : -1,
    })),
    places: PLACES,
    parks: PARKS,
    intersectionZones: INTERSECTION_ZONES,
    fences: FENCES,
    aptComplexes: ALL_APT_COMPLEXES,
    staticHouses: bgHouseSystem.staticEntries || [],
    isForbidden: (wx, wz) => parkHillsWalkHeightAt(wx, wz) !== null || bikeLaneHit(wx, wz), // 자전거도로 위엔 나무를 심지 않는다
    isShapeArea: (x, z) => shapeHitAt(x, z, -1, true) != null,
    buildingFootprints: BUILDING_FOOTPRINT_OVERRIDE,
    typeStyles: TYPE_STYLE,
    getCarModel: (key) => carModelCache?.[key] || null,
    viewRange: fillRange,
    noFillZones: NO_FILL_ZONES,
    fillZones: FILL_ZONES,
    getAptKit: () => getLowAptKit(timeListeners), // 5층 소규모 아파트(구축아파트 아틀라스 같이 씀)
    officeKit: FILL_ZONES.some((z) => z.style === "office" || ((!z.style || z.style === "town") && z.offices)) ? loadOfficeKit() : null, // 🏢 사무 구역·사무 빌딩 섞은 주택가 건물 20종
    timeListeners, // 거리 디테일: 밤에 가게 셔터 내리기
    getHour: () => ((worldHour % 24) + 24) % 24,
  }).then((cf) => {
    cityFill = cf;
    cityFill.setViewRange(currentFillRangeWorld());
  }).catch((e) => console.warn("[cityFill]", e));
  aptComplexSystem = buildAptComplexes({
    scene,
    getTerrainY,
    worldScale: WORLD_SCALE,
    timeListeners,
    complexes: ALL_APT_COMPLEXES,
    places: PLACES,
    roads: ROAD_SEGMENTS,
    parks: PARKS,
    intersectionZones: INTERSECTION_ZONES,
    fences: FENCES,
    isForbidden: (wx, wz) => parkHillsWalkHeightAt(wx, wz) !== null,
    buildingFootprints: BUILDING_FOOTPRINT_OVERRIDE,
    typeStyles: TYPE_STYLE,
  });
  aptComplexSystem?.setViewRange?.(visibleRangeM === DEFAULT_VISIBLE_RANGE_M ? null : fillRange);
  freezeStaticObjects(scene.children.filter((o) => !before.has(o)));
  // 하늘·차·행인(움직임)은 고정하지 않는다
  buildSky();
  applyFlyCameraRange(!!flyMode);
  buildCars();
  buildPedestrians();
  buildRiverParkBikes();
  buildPedestrianModels(); // 가까운 행인용 3D 모델 — 받는 즉시 박스 대신 쓰인다
  buildEventCharacters(); // 길 잃은 아이(재이)·산타카리나 — 일반 행인과 달리 따로 등장한다
  buildGeumbukCrowd();
  buildShopSigns();
  buildSchoolZoneBoards();
  buildAlleyMouths();
  buildCrosswalkBollards(); // 횡단보도 앞 볼라드
  buildBikeShareStations(); // 가끔 보이는 따릉이 대여소
  buildRiverBikeLanes(); // 한강변 자전거도로 노면 표시
}

// ── 지도 바닥: img/base_naver_map.png(3288×2134)를 실제 위치에 맞춰 깐다 ──
// 이미지 우하단의 50m 축척자(149px)로 구한 실측 축척(약 0.336m/px)은 PLACES/ROAD_SEGMENTS가 쓰는
// raw 좌표계와는 맞지 않는다 — 그 좌표들도 결국 다른(예전) 지도 스크린샷을 "눈대중"으로 환산한 값이라
// 실제 축척과는 어긋나 있기 때문. 그래서 raw 좌표를 이미 알고 있는 두 지점(113동=우리집 raw(0,0),
// 금호119안전센터 raw(16,83))과 멀리 떨어진 롯데마트행당점 raw(654,-352)을 이 이미지에서 직접 찾아
// 픽셀 좌표를 읽고, 그 세 점으로 축척·회전을 역산했다(회전은 약 1.75도로 무시할 수준이라 0으로 둠).
// 이렇게 구한 축척으로 금호고등학교 위치를 역산해 봤더니 이미지 속 실제 학교 자리와 정확히 들어맞아
// 검증됐다. 이미지 파일을 바꾸면 anchorPx(113동이 찍힌 픽셀 좌표)와 scale도 다시 구해야 한다.
const MAP_IMAGE = {
  file: "img/base_naver_map.png",
  width: 3288,
  height: 2134,
  scale: 0.728, // raw 단위 / 이미지 px
  anchorPx: { x: 1339.4, y: 1381.5 }, // 주황색으로 칠해진 113동(우리집, raw 0,0)의 이미지 픽셀 좌표
};
// 지형 단차 구역의 땅: 같은 지도 그림을 잘게 나눈 판에 입혀서 땅 높이만큼 올리고, 구역 밖 부분은 그리지 않는다.
// 깊이(depth)를 쓰지 않고 바닥 바로 다음에 그려서, 도로·건물 바닥판 등이 언제나 그 위에 보인다(높이가 조금씩 어긋나도
// 땅이 도로를 뚫고 올라오지 않게).
const TERRAIN_GRID_RAW = 6; // 땅 판 한 칸(raw m)
function buildTerrainGround(tex, mapCx, mapCz, mapW, mapH) {
  terrainZones.forEach((zone) => {
    const [x0, z0, x1, z1] = zone.box;
    const cell = TERRAIN_GRID_RAW * WORLD_SCALE;
    const nx = Math.max(1, Math.ceil((x1 - x0) / cell)), nz = Math.max(1, Math.ceil((z1 - z0) / cell));
    const geo = new THREE.PlaneGeometry(nx * cell, nz * cell, nx, nz);
    geo.rotateX(-Math.PI / 2);
    geo.translate(x0 + (nx * cell) / 2, 0, z0 + (nz * cell) / 2);
    // 바닥 지도와 같은 자리에 같은 그림이 오게 UV를 다시 계산
    const pos = geo.attributes.position, uv = geo.attributes.uv;
    for (let i = 0; i < pos.count; i++) {
      uv.setXY(i, (pos.getX(i) - (mapCx - mapW / 2)) / mapW, 1 - (pos.getZ(i) - (mapCz - mapH / 2)) / mapH);
    }
    uv.needsUpdate = true;
    const mat = new THREE.MeshStandardMaterial({ map: tex, roughness: 1, depthWrite: false });
    mat.customProgramCacheKey = () => "nb-terrain-ground";
    mat.onBeforeCompile = (shader) => {
      const lift = (v) => `${v}.y += nbTerrainAny(${v}.xz);`;
      shader.vertexShader = shader.vertexShader
        .replace("#include <common>", "#include <common>\nvarying vec2 vNbXZ;")
        .replace("#include <project_vertex>", `vec4 nbW = modelMatrix * vec4(transformed, 1.0);\nvNbXZ = nbW.xz;\n${lift("nbW")}\nvec4 mvPosition = viewMatrix * nbW;\ngl_Position = projectionMatrix * mvPosition;`)
        .replace("#include <worldpos_vertex>", `vec4 worldPosition = modelMatrix * vec4(transformed, 1.0);\n${lift("worldPosition")}`);
      shader.fragmentShader = shader.fragmentShader
        .replace("#include <common>", "#include <common>\nvarying vec2 vNbXZ;")
        .replace("void main() {", "void main() {\n  if (!nbInZone(vNbXZ)) discard;");
    };
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.y = -0.015;
    mesh.receiveShadow = true;
    mesh.renderOrder = -1;
    mesh.userData.noTerrainTess = true;
    scene.add(mesh);
  });
}
// 지형 구역 경계의 옹벽(+높은 곳은 위에 난간). 꼭짓점을 구역 바깥으로 아주 조금 비켜 놓아서 셰이더가 다시 올리지
// 않게 하고, 높이는 직접(절대값으로) 준다. 높이가 거의 0인 곳(출입구)은 비운다.
function buildTerrainWalls() {
  if (!terrainZones.length) return;
  const W = WORLD_SCALE;
  const wall = { pos: [], uv: [], idx: [] }, cap = { pos: [], idx: [] }, rail = { pos: [], idx: [] };
  const posts = [];
  const quad = (store, a, b, c, d, uvs) => {
    const base = store.pos.length / 3;
    [a, b, c, d].forEach((v) => store.pos.push(v[0], v[1], v[2]));
    if (uvs) uvs.forEach((u) => store.uv.push(u[0], u[1]));
    store.idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  };
  const OUT = 0.04 * W, CAP = 0.35 * W, RAIL_H = 1.1 * W, POST_EVERY = 2.5 * W;
  terrainZones.forEach((zone) => {
    const P = zone.poly;
    let along = 0;
    for (let i = 0; i < P.length; i++) {
      const a = P[i], b = P[(i + 1) % P.length];
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (L < 1e-4) continue;
      const ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L;
      let nx = uz, nz = -ux; // 바깥쪽 법선(구역 안이면 뒤집는다)
      const mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2;
      if (pointInPoly2(mx + nx * 0.02, mz + nz * 0.02, P)) { nx = -nx; nz = -nz; }
      const n = Math.max(1, Math.ceil(L / (1.5 * W)));
      let nextPost = 0;
      for (let k = 0; k < n; k++) {
        const t0 = k / n, t1 = (k + 1) / n;
        const p0 = [a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0], p1 = [a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1];
        const h0 = zoneHeightRaw(zone, p0[0], p0[1]), h1 = zoneHeightRaw(zone, p1[0], p1[1]);
        const d0 = along + L * t0, d1 = along + L * t1;
        if (Math.max(h0, h1) < 0.15 * W) continue; // 출입구(땅 높이 거의 0)는 벽 없이
        const o0 = [p0[0] + nx * OUT, p0[1] + nz * OUT], o1 = [p1[0] + nx * OUT, p1[1] + nz * OUT];
        const yb = -0.03;
        quad(wall, [o0[0], yb, o0[1]], [o1[0], yb, o1[1]], [o1[0], h1, o1[1]], [o0[0], h0, o0[1]],
          [[d0 / (2 * W), yb / (1.9 * W)], [d1 / (2 * W), yb / (1.9 * W)], [d1 / (2 * W), h1 / (1.9 * W)], [d0 / (2 * W), h0 / (1.9 * W)]]);
        // 벽 위 두겁석(바깥쪽으로 살짝 내민 띠)
        const c0 = [o0[0] + nx * CAP * 0.3, o0[1] + nz * CAP * 0.3], c1 = [o1[0] + nx * CAP * 0.3, o1[1] + nz * CAP * 0.3];
        quad(cap, [o0[0], h0 + 0.004, o0[1]], [o1[0], h1 + 0.004, o1[1]], [c1[0], h1 + 0.004, c1[1]], [c0[0], h0 + 0.004, c0[1]]);
        quad(cap, [c0[0], h0 - 0.03, c0[1]], [c1[0], h1 - 0.03, c1[1]], [c1[0], h1 + 0.004, c1[1]], [c0[0], h0 + 0.004, c0[1]]);
        // 1.5m 넘는 옹벽 위에는 난간
        if (Math.min(h0, h1) > 1.5 * W) {
          const r0 = [o0[0] + nx * 0.01, o0[1] + nz * 0.01], r1 = [o1[0] + nx * 0.01, o1[1] + nz * 0.01];
          quad(rail, [r0[0], h0 + RAIL_H - 0.012, r0[1]], [r1[0], h1 + RAIL_H - 0.012, r1[1]], [r1[0], h1 + RAIL_H, r1[1]], [r0[0], h0 + RAIL_H, r0[1]]);
          quad(rail, [r0[0], h0 + RAIL_H * 0.5 - 0.008, r0[1]], [r1[0], h1 + RAIL_H * 0.5 - 0.008, r1[1]], [r1[0], h1 + RAIL_H * 0.5, r1[1]], [r0[0], h0 + RAIL_H * 0.5, r0[1]]);
          while (nextPost <= L * t1) {
            if (nextPost >= L * t0) {
              const tt = nextPost / L;
              posts.push([a[0] + (b[0] - a[0]) * tt + nx * (OUT + 0.01), zoneHeightRaw(zone, a[0] + (b[0] - a[0]) * tt, a[1] + (b[1] - a[1]) * tt), a[1] + (b[1] - a[1]) * tt + nz * (OUT + 0.01)]);
            }
            nextPost += POST_EVERY;
          }
        } else nextPost = L * t1;
      }
      along += L;
    }
  });
  const mk = (store, mat, withUv) => {
    if (!store.idx.length) return null;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(store.pos, 3));
    if (withUv) geo.setAttribute("uv", new THREE.Float32BufferAttribute(store.uv, 2));
    geo.setIndex(store.idx);
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.receiveShadow = true;
    mesh.castShadow = true;
    mesh.userData.noTerrainTess = true;
    scene.add(mesh);
    return mesh;
  };
  const stoneTex = fenceTexture("stone").clone();
  stoneTex.wrapS = stoneTex.wrapT = THREE.RepeatWrapping;
  stoneTex.needsUpdate = true;
  mk(wall, new THREE.MeshStandardMaterial({ map: stoneTex, roughness: 0.9, side: THREE.DoubleSide }), true);
  mk(cap, new THREE.MeshStandardMaterial({ color: 0xb9b4a6, roughness: 0.85, side: THREE.DoubleSide }), false);
  const railMat = new THREE.MeshStandardMaterial({ color: 0x2a2d31, roughness: 0.5, metalness: 0.5, side: THREE.DoubleSide });
  mk(rail, railMat, false);
  if (posts.length) {
    const postGeo = new THREE.BoxGeometry(0.012, RAIL_H, 0.012);
    postGeo.translate(0, RAIL_H / 2, 0);
    const inst = new THREE.InstancedMesh(postGeo, railMat, posts.length);
    const mtx = new THREE.Matrix4();
    posts.forEach(([x, y, z], i) => inst.setMatrixAt(i, mtx.makeTranslation(x, y, z)));
    inst.instanceMatrix.needsUpdate = true;
    inst.computeBoundingSphere();
    scene.add(inst);
  }
}

// 지형 구역 안에 걸친 큰 판(직선 도로 리본·공원 판·교차로 채움 등)은 꼭짓점이 양 끝에만 있어서 땅 높이를 따라
// 휘지 못한다 — 긴 삼각형을 반으로 나누기를 되풀이해 한 변이 약 4m 아래가 되게 잘게 쪼갠다(구역에 걸친 것만).
const TERRAIN_TESS_RAW = 4;
function tessellateForTerrain(objects) {
  if (!terrainZones.length) return;
  const maxLen = TERRAIN_TESS_RAW * WORLD_SCALE;
  const boxes = terrainZones.map((z) => z.box);
  const hitsZone = (b) => boxes.some(([x0, z0, x1, z1]) => b.max.x >= x0 && b.min.x <= x1 && b.max.z >= z0 && b.min.z <= z1);
  objects.forEach((obj) => {
    obj.traverse((o) => {
      if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || o.userData.noTerrainTess) return;
      const geo = o.geometry;
      if (!geo || !geo.attributes.position || geo.groups.length > 1 || Object.keys(geo.morphAttributes || {}).length) return;
      o.updateMatrixWorld(true);
      if (!geo.boundingBox) geo.computeBoundingBox();
      const wb = geo.boundingBox.clone().applyMatrix4(o.matrixWorld);
      if (!hitsZone(wb)) return;
      const out = splitLongTriangles(geo, maxLen);
      if (out) { o.geometry = out; geo.dispose(); }
    });
  });
}
function splitLongTriangles(geo, maxLen) {
  const g = geo.index ? geo.toNonIndexed() : geo;
  const names = Object.keys(g.attributes);
  const attrs = names.map((n) => g.attributes[n]);
  const pos = g.attributes.position;
  const max2 = maxLen * maxLen;
  let need = false;
  for (let i = 0; i < pos.count && !need; i += 3) {
    for (let e = 0; e < 3; e++) {
      const a = i + e, b = i + ((e + 1) % 3);
      const dx = pos.getX(a) - pos.getX(b), dy = pos.getY(a) - pos.getY(b), dz = pos.getZ(a) - pos.getZ(b);
      if (dx * dx + dy * dy + dz * dz > max2) { need = true; break; }
    }
  }
  if (!need) { if (g !== geo) g.dispose(); return null; }
  const outArr = attrs.map(() => []);
  const vert = (i) => attrs.map((at) => { const v = []; for (let c = 0; c < at.itemSize; c++) v.push(at.array[i * at.itemSize + c] ?? 0); return v; });
  const mid = (A, B) => A.map((va, k) => va.map((x, c) => (x + B[k][c]) / 2));
  const d2 = (A, B) => { const p = A[names.indexOf("position")], q = B[names.indexOf("position")]; return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2; };
  const emit = (A, B, C, depth) => {
    const ab = d2(A, B), bc = d2(B, C), ca = d2(C, A);
    const m = Math.max(ab, bc, ca);
    if (m <= max2 || depth > 14) {
      [A, B, C].forEach((V) => V.forEach((v, k) => outArr[k].push(...v)));
      return;
    }
    if (m === ab) { const M = mid(A, B); emit(A, M, C, depth + 1); emit(M, B, C, depth + 1); }
    else if (m === bc) { const M = mid(B, C); emit(A, B, M, depth + 1); emit(A, M, C, depth + 1); }
    else { const M = mid(C, A); emit(A, B, M, depth + 1); emit(M, B, C, depth + 1); }
  };
  for (let i = 0; i < pos.count; i += 3) emit(vert(i), vert(i + 1), vert(i + 2), 0);
  const out = new THREE.BufferGeometry();
  names.forEach((n, k) => out.setAttribute(n, new THREE.Float32BufferAttribute(outArr[k], attrs[k].itemSize)));
  if (g !== geo) g.dispose();
  return out;
}
function buildMapGround(scene) {
  new THREE.TextureLoader().load(
    `${MAP_IMAGE.file}?v=${ASSET_VERSION}`,
    (tex) => {
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.anisotropy = 8;
      const { width, height, scale, anchorPx } = MAP_IMAGE;
      const w = width * scale * WORLD_SCALE;
      const h = height * scale * WORLD_SCALE;
      // 이미지 중심이 anchorPx(113동)에서 얼마나 떨어져 있는지로 바닥 메시의 중심 위치를 정한다
      const cx = (width / 2 - anchorPx.x) * scale * WORLD_SCALE;
      const cz = (height / 2 - anchorPx.y) * scale * WORLD_SCALE;
      const geo = new THREE.PlaneGeometry(w, h);
      geo.rotateX(-Math.PI / 2);
      const mesh = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tex, roughness: 1 }));
      mesh.position.set(cx, -0.025, cz);
      mesh.receiveShadow = true;
      mesh.renderOrder = -2; // 지형 단차 땅(아래)보다 먼저
      scene.add(mesh);
      buildTerrainGround(tex, cx, cz, w, h);
    },
    undefined,
    () => console.warn("지도 바닥 이미지를 불러오지 못했다")
  );
}

// [실험 중] 실제 금호동 지형(models/GameMap.glb, Web Mercator 위성사진+지형 내보내기 도구로 만듦).
// XZ 정렬: glTF가 내보내기 도구에서 받은 자기 노드 변환(scale·translation)에 WORLD_SCALE만 곱했더니
// PLACES 좌표(raw)가 이미 실제 건물 지붕 위에 거의 정확히 올라간다(건물마다 점을 찍어 렌더링해서
// 눈으로 확인함, 2026-11-25) — 그래서 추가 이동·회전·배율 보정이 필요 없었다.
// Y(높이): 이 지형 메시 자체의 절대 높이(해발고도 비슷한 값, 원점 근처에서 scene 단위로 약 16)는
// 게임이 지금까지 가정해 온 "도로·건물 바닥 = y 0"과 안 맞아서, 원점(113동, raw 0,0) 바로 위에서
// 땅까지 레이캐스트한 높이를 통째로 빼서 그 자리만 y=0이 되게 맞춘다 — 나머지 지점은 거기서부터의
// 실제 높이 차이(경사)를 그대로 가져간다. getTerrainY(x,z)로 이후 건물·캐릭터 배치에 쓸 수 있다.
const GLB_TERRAIN_FILE = TERRAIN_GLB_FILE; // terrain_align.js — 2026-12-02부터 국토정보맵 수치표고모델로 만든 GameMap_ngii.glb(왕십리역 중심 10km×10km, 바깥까지 걸어갈 수 있다)
const GLB_TERRAIN_ENABLED = true;
let glbTerrain = null;
// [2026-11-26] 처음엔 Three.js Raycaster로 지형 높이를 구했는데, 이 지형 메시(삼각형 4096개) 하나
// 레이캐스트하는 데 약 2ms씩 걸려서(브루트포스라 그런 듯) 도로·보도가 한 자리를 촘촘히 묻는
// 코드와 만나면 씬 하나 짓는 데 수십 초가 걸렸다. 격자로 캐시해서 빠르게 만들려 했더니 이번엔
// 격자 사이 보간 오차(raw 1m 격자에서도 최대 raw 0.17m)가 도로·보도의 "지형보다 살짝 위" 여유
// 폭보다 커서, 실제 지형이 도로·보도 위로 삐져나와 보이는 문제가 생겼다(사용자 보고: "도로
// 텍스처 안 보이고 구글맵 그림만 보인다"). 레이캐스트 자체가 느린 게 근본 원인이라 격자를
// 아무리 조정해도 "빠르면서 정확함"을 동시에 못 만족했다.
// → 그래서 Raycaster를 아예 안 쓰고, 지형 메시의 삼각형을 직접 pick한다: 불러올 때 한 번만
// 모든 삼각형을 XZ 격자(칸)에 나눠 담아 두고(buildTerrainTriIndex), 질의 때는 그 칸 안의 몇 개
// 삼각형만 점-안-삼각형 판정 + 무게중심좌표(barycentric)로 높이를 보간한다 — 오차 없이 정확하고,
// 삼각형 4096개 전부가 아니라 한 칸(보통 몇 개)만 보니 레이캐스트보다 훨씬 빠르다.
let terrainTriIndex = null;
// (x, z)가 들어 있는 지형 삼각형 번호(없으면 -1) — 같은 삼각형 안의 점들은 지형이 평면이라 사이를 그냥 이어도 된다
function terrainTriAt(x, z) {
  const idx = terrainTriIndex;
  if (!idx) return -1;
  const list = idx.cells.get(Math.floor((x - idx.minX) / idx.cellW) * 100000 + Math.floor((z - idx.minZ) / idx.cellH));
  if (!list) return -1;
  for (const t of list) {
    const a = idx.triA[t], b = idx.triB[t], c = idx.triC[t];
    const ax = idx.wx[a], az = idx.wz[a];
    const v0x = idx.wx[b] - ax, v0z = idx.wz[b] - az, v1x = idx.wx[c] - ax, v1z = idx.wz[c] - az, v2x = x - ax, v2z = z - az;
    const den = v0x * v1z - v1x * v0z;
    if (Math.abs(den) < 1e-9) continue;
    const vv = (v2x * v1z - v1x * v2z) / den, ww = (v0x * v2z - v2x * v0z) / den;
    if (vv < -1e-4 || ww < -1e-4 || 1 - vv - ww < -1e-4) continue;
    return t;
  }
  return -1;
}
// 평평하게 만든 메시들(도로·보도·연석·노면표시·공원 등)을 지형에 붙인다: 모든 정점 높이 = 그 자리 지형 높이 + 원래 높이.
// 실제 지형은 큰 삼각형(약 60m) 판들이라, 한 삼각형 안에서는 평면이지만 경계에서 꺾인다 — 도로 삼각형이 그 꺾이는
// 선을 걸치면 사이가 일직선으로 이어져서 땅에 묻히거나(볼록한 곳) 떠 보인다(오목한 곳). 그래서 꼭짓점들이 서로 다른
// 지형 삼각형에 있는 삼각형만 반씩 잘게(raw 약 1.2m까지) 나눈 뒤 높이를 다시 매긴다. 오차는 몇 cm 안쪽이 된다.
const CONFORM_MIN_EDGE_RAW = 2.0; // (예전 1.2 — 불러오기 시간·삼각형 수 절약, 2026-12-06)
const CONFORM_TOLERANCE = 0.01; // 월드 단위(raw 약 7cm, 예전 2.7cm — 도로는 땅보다 약 37cm 떠 있어서 충분) — 이보다 덜 어긋나면 더 나누지 않는다(삼각형 수 절약)
async function conformToTerrain(objects) {
  if (!terrainTriIndex) return;
  const tConform0 = performance.now();
  const minEdge = CONFORM_MIN_EDGE_RAW * WORLD_SCALE;
  const inv = new THREE.Matrix4(), v = new THREE.Vector3();
  let triIn = 0, triOut = 0;
  // 이웃 삼각형들이 같은 꼭짓점의 지형 높이·영역을 여러 번 묻는다 — 좌표마다 한 번만 계산해 둔다(2026-12-07)
  const yCache = makeVertexCache(), regCache = makeVertexCache();
  const groundY = (x, z) => yCache.get(x, z, getTerrainY);
  const meshes = [];
  objects.forEach((obj) => obj.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || o === glbTerrain || o.userData.noConform) return;
    const src = o.geometry;
    if (!src || !src.attributes.position || src.groups.length > 1 || Object.keys(src.morphAttributes || {}).length) return;
    meshes.push(o);
  }));
  // 지난번 결과가 브라우저에 저장돼 있으면(입력 메시·지형이 그대로일 때만 맞는 열쇠) 계산 없이 그대로 쓴다
  let keys = null, hits = new Map();
  try {
    const sig = terrainRefineSceneSig() + ":conform";
    keys = meshes.map((o) => {
      o.updateMatrixWorld(true);
      const g = o.geometry, H = makeValueHasher();
      H.val([sig, o.matrixWorld.elements, Object.keys(g.attributes).sort().map((n) => [n, g.attributes[n].itemSize, g.attributes[n].array]), g.index?.array || null]);
      return "c" + H.hex();
    });
    hits = await terrainCacheGet(keys);
  } catch (err) { keys = null; }
  const fresh = new Map();
  meshes.forEach((o, mi) => {
    const src = o.geometry;
    const hit = keys && hits.get(keys[mi]);
    if (hit && hit.names) {
      const arrs = unpackVertexAttrs(hit);
      const geo = new THREE.BufferGeometry();
      hit.names.forEach((n, k) => geo.setAttribute(n, new THREE.BufferAttribute(arrs[k], hit.sizes[k])));
      if (hit.hadNormal) geo.computeVertexNormals();
      geo.computeBoundingSphere();
      geo.computeBoundingBox();
      triIn += (src.index ? src.index.count : src.attributes.position.count) / 3;
      triOut += geo.attributes.position.count / 3;
      o.geometry = geo;
      src.dispose();
      return;
    }
    o.updateMatrixWorld(true);
    const g = src.index ? src.toNonIndexed() : src.clone();
    const names = Object.keys(g.attributes);
    const attrs = names.map((n) => g.attributes[n]);
    const pi = names.indexOf("position");
    // 월드 좌표로
    const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
      pos.setXYZ(i, v.x, v.y, v.z);
    }
    const out = attrs.map(() => []);
    const vert = (i) => attrs.map((at) => { const r = []; for (let c = 0; c < at.itemSize; c++) r.push(at.array[i * at.itemSize + c]); return r; });
    const mid = (A, B) => A.map((va, k) => va.map((x, c) => (x + B[k][c]) / 2));
    const xzLen2 = (A, B) => { const p = A[pi], q = B[pi]; return (p[0] - q[0]) ** 2 + (p[2] - q[2]) ** 2; };
    const triOf = (V) => regCache.get(V[pi][0], V[pi][2], terrainRegionAt);
    const tY = (V) => groundY(V[pi][0], V[pi][2]);
    // 이 삼각형을 일직선(평면)으로 이었을 때 실제 지형과 가장 많이 어긋나는 정도 — 변 가운데 3곳과 무게중심을 본다
    const chordErr = (A, B, C) => {
      const ha = tY(A), hb = tY(B), hc = tY(C);
      const at = groundY;
      const P = (V) => V[pi];
      return Math.max(
        Math.abs(at((P(A)[0] + P(B)[0]) / 2, (P(A)[2] + P(B)[2]) / 2) - (ha + hb) / 2),
        Math.abs(at((P(B)[0] + P(C)[0]) / 2, (P(B)[2] + P(C)[2]) / 2) - (hb + hc) / 2),
        Math.abs(at((P(C)[0] + P(A)[0]) / 2, (P(C)[2] + P(A)[2]) / 2) - (hc + ha) / 2),
        Math.abs(at((P(A)[0] + P(B)[0] + P(C)[0]) / 3, (P(A)[2] + P(B)[2] + P(C)[2]) / 3) - (ha + hb + hc) / 3)
      );
    };
    const emit = (A, B, C, depth) => {
      const ta = triOf(A);
      const same = ta === triOf(B) && ta === triOf(C);
      const ab = xzLen2(A, B), bc = xzLen2(B, C), ca = xzLen2(C, A);
      const m = Math.max(ab, bc, ca);
      if (same || m <= minEdge * minEdge || depth > 16 || chordErr(A, B, C) < CONFORM_TOLERANCE) {
        const ha = tY(A), hb = tY(B), hc = tY(C);
        const hMin = Math.min(ha, hb, hc);
        const hMax = Math.max(ha, hb, hc);
        // 다른 지형 영역(옹벽·단차 경계)을 걸치는 작은 삼각형만 낮은 쪽 바닥 높이에 밀착(매끈한 경사로 내부는 그대로 유지)
        const hs = !same && Math.sqrt(m) <= 2.5 * WORLD_SCALE && hMax - hMin > 1.0 * WORLD_SCALE ? [hMin, hMin, hMin] : [ha, hb, hc];
        [A, B, C].forEach((V, vi) => {
          V.forEach((val, k) => {
            if (k === pi) out[k].push(val[0], val[1] + hs[vi], val[2]);
            else out[k].push(...val);
          });
        });
        return;
      }
      if (m === ab) { const M = mid(A, B); emit(A, M, C, depth + 1); emit(M, B, C, depth + 1); }
      else if (m === bc) { const M = mid(B, C); emit(A, B, M, depth + 1); emit(A, M, C, depth + 1); }
      else { const M = mid(C, A); emit(A, B, M, depth + 1); emit(M, B, C, depth + 1); }
    };
    for (let i = 0; i < pos.count; i += 3) emit(vert(i), vert(i + 1), vert(i + 2), 0);
    triIn += pos.count / 3;
    // 다시 메시 자기 좌표로 변환 (지형 높이는 emit 단계에서 반영 완료)
    inv.copy(o.matrixWorld).invert();
    const P = out[pi];
    for (let i = 0; i < P.length; i += 3) {
      v.set(P[i], P[i + 1], P[i + 2]).applyMatrix4(inv);
      P[i] = v.x; P[i + 1] = v.y; P[i + 2] = v.z;
    }
    const geo = new THREE.BufferGeometry();
    names.forEach((n, k) => geo.setAttribute(n, new THREE.Float32BufferAttribute(out[k], attrs[k].itemSize)));
    if (geo.attributes.normal) geo.computeVertexNormals();
    geo.computeBoundingSphere();
    geo.computeBoundingBox();
    triOut += P.length / 9;
    o.geometry = geo;
    src.dispose();
    g.dispose();
    if (keys) {
      // 법선은 꺼낼 때 다시 계산하니 빼고 저장한다
      const keepN = names.filter((n) => n !== "normal");
      fresh.set(keys[mi], { names: keepN, sizes: keepN.map((n) => geo.attributes[n].itemSize), arrays: keepN.map((n) => geo.attributes[n].array), hadNormal: !!geo.attributes.normal });
    }
  });
  if (keys) terrainCacheSave(keys, fresh);
  console.info(`[지형] 도로·보도 등 지형에 붙임: 삼각형 ${Math.round(triIn)} → ${Math.round(triOut)}${hits.size ? ` (저장해 둔 결과 ${hits.size}/${meshes.length}개 사용)` : ""} (${Math.round(performance.now() - tConform0)}ms)`);
}
// 2026-12-03: 지형이 여러 조각(타일, 조각마다 위성사진 한 장)으로 나뉘어서 메시 여러 개를 한 색인에 합쳐 담는다
function buildTerrainTriIndex(meshOrList) {
  const meshes = Array.isArray(meshOrList) ? meshOrList : [meshOrList];
  let vcount = 0, triCount = 0;
  meshes.forEach((mesh) => {
    mesh.updateMatrixWorld(true);
    const g = mesh.geometry;
    vcount += g.attributes.position.count;
    triCount += (g.index ? g.index.count : g.attributes.position.count) / 3;
  });
  const wx = new Float64Array(vcount), wy = new Float64Array(vcount), wz = new Float64Array(vcount);
  const triA = new Int32Array(triCount), triB = new Int32Array(triCount), triC = new Int32Array(triCount);
  const v = new THREE.Vector3();
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  let vBase = 0, t = 0;
  meshes.forEach((mesh) => {
    const geo = mesh.geometry, pos = geo.attributes.position, idx = geo.index, m = mesh.matrixWorld;
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(m);
      wx[vBase + i] = v.x; wy[vBase + i] = v.y; wz[vBase + i] = v.z;
    }
    const n = (idx ? idx.count : pos.count) / 3;
    for (let k = 0; k < n; k++, t++) {
      const a = vBase + (idx ? idx.getX(k * 3) : k * 3), b = vBase + (idx ? idx.getX(k * 3 + 1) : k * 3 + 1), c = vBase + (idx ? idx.getX(k * 3 + 2) : k * 3 + 2);
      triA[t] = a; triB[t] = b; triC[t] = c;
      minX = Math.min(minX, wx[a], wx[b], wx[c]); maxX = Math.max(maxX, wx[a], wx[b], wx[c]);
      minZ = Math.min(minZ, wz[a], wz[b], wz[c]); maxZ = Math.max(maxZ, wz[a], wz[b], wz[c]);
    }
    vBase += pos.count;
  });
  // 칸마다 삼각형이 몇 개(평균 약 3개)만 들어가게 — 2026-12-02 지형이 10km(삼각형 12만 개)로 넓어져서 칸 수를 삼각형 수에 맞춘다
  const GRID_N = Math.max(48, Math.round(Math.sqrt(triCount / 3)));
  const cellW = Math.max((maxX - minX) / GRID_N, 1e-6), cellH = Math.max((maxZ - minZ) / GRID_N, 1e-6);
  const cells = new Map();
  for (let t = 0; t < triCount; t++) {
    const a = triA[t], b = triB[t], c = triC[t];
    const tminX = Math.min(wx[a], wx[b], wx[c]), tmaxX = Math.max(wx[a], wx[b], wx[c]);
    const tminZ = Math.min(wz[a], wz[b], wz[c]), tmaxZ = Math.max(wz[a], wz[b], wz[c]);
    const cx0 = Math.floor((tminX - minX) / cellW), cx1 = Math.floor((tmaxX - minX) / cellW);
    const cz0 = Math.floor((tminZ - minZ) / cellH), cz1 = Math.floor((tmaxZ - minZ) / cellH);
    for (let cx = cx0; cx <= cx1; cx++) {
      for (let cz = cz0; cz <= cz1; cz++) {
        const key = cx * 100000 + cz;
        let list = cells.get(key);
        if (!list) cells.set(key, (list = []));
        list.push(t);
      }
    }
  }
  return { wx, wy, wz, triA, triB, triC, minX, minZ, maxX, maxZ, cellW, cellH, cells };
}
// 그 자리 땅 높이(월드 단위, 우리집 = 0): 금파힐통합/커뮤니티 glb의 실제 보행 표면이 있으면
// 그걸 최우선으로 쓰고(손으로 그린 TERRAIN_SHAPES보다 실제 모델 바닥이 더 정확하다),
// 없으면 평지·경사 구역, 그래도 없으면 실제 지형(GameMap.glb) 순으로 내려간다.
function getTerrainY(x, z) {
  const phY = parkHillsWalkHeightAt(x, z);
  if (phY !== null) return phY;
  if (terrainShapes.length) {
    const h = shapeHeightAt(x, z, -1);
    if (h !== null) return h;
  }
  const epY = parkHillsEastPortalApproachHeightAt(x, z);
  if (epY !== null) return epY;
  const bgY = parkHillsBackGateApproachHeightAt(x, z);
  if (bgY !== null) return bgY;
  const fgY = parkHillsFrontGateApproachHeightAt(x, z);
  if (fgY !== null) return fgY;
  return rawTerrainY(x, z);
}
// 실제 지형(GameMap.glb)만의 높이 — 구역을 무시한다
function rawTerrainY(x, z) {
  const idx = terrainTriIndex;
  if (!idx) return 0;
  const cx = Math.floor((x - idx.minX) / idx.cellW), cz = Math.floor((z - idx.minZ) / idx.cellH);
  const list = idx.cells.get(cx * 100000 + cz);
  if (!list) return 0;
  for (const t of list) {
    const a = idx.triA[t], b = idx.triB[t], c = idx.triC[t];
    const ax = idx.wx[a], az = idx.wz[a], bx = idx.wx[b], bz = idx.wz[b], cx2 = idx.wx[c], cz2 = idx.wz[c];
    const v0x = bx - ax, v0z = bz - az, v1x = cx2 - ax, v1z = cz2 - az, v2x = x - ax, v2z = z - az;
    const den = v0x * v1z - v1x * v0z;
    if (Math.abs(den) < 1e-9) continue;
    const vv = (v2x * v1z - v1x * v2z) / den, ww = (v0x * v2z - v2x * v0z) / den, uu = 1 - vv - ww;
    if (uu < -1e-4 || vv < -1e-4 || ww < -1e-4) continue;
    return idx.wy[a] * uu + idx.wy[b] * vv + idx.wy[c] * ww;
  }
  return 0;
}
// ════════════════════════════════════════════════════════════════════════════
// ── 평지·경사 구역(TERRAIN_SHAPES) ──
// 실제 지형(GameMap.glb)은 약 60m짜리 큰 삼각형이라 학교 운동장·교문 진입로·옹벽 같은 단차를 담지 못한다. 그래서
// 다각형 구역마다 높이를 정해 그 안의 땅 높이를 덮어쓴다: 꼭짓점마다 높이를 줄 수 있고(모두 같으면 평지, 다르면
// 경사면 — 다각형을 삼각형으로 나눠 그 사이를 평면으로 잇는다), 높이가 없는 꼭짓점은 그 자리 실제 지형을 따른다
// (진입로 아래쪽 끝을 길에 자연스럽게 붙일 때). 뒤에 적힌 구역이 앞의 구역보다 우선한다.
// · getTerrainY가 구역 높이를 돌려주니 도로·보도·건물·캐릭터·나무 등이 전부 따라간다.
// · 지형 메시는 구역 가장자리를 잘게 나눠 구역 높이에 맞추고, 가장자리에서 안팎 높이가 다르면 옹벽을 세운다.
// · 캐릭터는 옹벽(한 걸음에 1m 넘는 단차)을 못 넘고, 경사로로만 오르내린다.
// ════════════════════════════════════════════════════════════════════════════
// 강(WATERS)을 TERRAIN_SHAPES와 똑같은 모양({ name, pts: [[x,z,h]], walls })으로 바꿔서, 구역 높이·
// 옹벽 자동 생성·지형 메시 추종·보행 충돌(옹벽은 한 걸음 1m 넘는 단차라 못 넘음)을 전부 기존
// TERRAIN_SHAPES 처리기 하나로 공짜로 얻는다 — 중심선 양옆으로 고수부지(도시 지면보다 depth만큼
// 낮음) 두 토막과, 그보다 조금 더 낮은 물(수면) 한 토막을 만든다.
const WATER_BED_DROP_RAW = 1.6; // 수면에서 강바닥까지(raw m) — 반투명 수면 아래로 바닥이 비쳐 깊이감이 생긴다
// 폴리곤을 바깥으로 민 링을 만든다 — 꼭짓점마다 미는 거리(dists[i])가 달라도 된다(구간별 고수부지 폭).
// 각 꼭짓점에서 양옆 변의 법선을 합친 각이등분선 방향으로 민다. 오목한 모서리에서는 밀린 선이 서로
// 겹칠 수 있지만, 지형 구역은 삼각분할해서 높이만 보는 거라 눈에 띄는 문제가 되진 않는다.
function offsetPolygonOutward(poly, dists) {
  const n = poly.length;
  // 폴리곤이 시계방향이면 "바깥"이 반대가 된다 — 부호를 맞춰 준다
  let area2 = 0;
  for (let i = 0; i < n; i++) {
    const [ax, az] = poly[i], [bx, bz] = poly[(i + 1) % n];
    area2 += ax * bz - bx * az;
  }
  const sign = area2 >= 0 ? 1 : -1;
  return poly.map(([x, z], i) => {
    const [px, pz] = poly[(i - 1 + n) % n];
    const [nx, nz] = poly[(i + 1) % n];
    // 들어오는 변·나가는 변의 바깥 법선(진행방향 오른쪽 × sign)
    let e1x = x - px, e1z = z - pz; const l1 = Math.hypot(e1x, e1z) || 1; e1x /= l1; e1z /= l1;
    let e2x = nx - x, e2z = nz - z; const l2 = Math.hypot(e2x, e2z) || 1; e2x /= l2; e2z /= l2;
    const n1x = e1z * sign, n1z = -e1x * sign;
    const n2x = e2z * sign, n2z = -e2x * sign;
    let bx = n1x + n2x, bz = n1z + n2z;
    const bl = Math.hypot(bx, bz);
    if (bl < 1e-6) { bx = n2x; bz = n2z; } else { bx /= bl; bz /= bl; }
    // 뾰족한 모서리에서 너무 멀리 튀지 않게 제한(각이등분선은 1/cos(θ/2)만큼 길어진다)
    const cosHalf = Math.max(0.35, (bx * n2x + bz * n2z) || 1);
    const d = dists[i] / cosHalf;
    return [x + bx * d, z + bz * d];
  });
}
// 수면 조각 { name, poly:[[x,z]], levels:[꼭짓점마다 수면 높이], shore:[변마다 물가인지] | null(전부 물가), wide } — raw 단위
let waterZoneInfo = [];
let riverBankInfo = []; // 고수부지(둔치) 조각 { name, poly } — 다리 진입로·교각 판정용
// ── 청계천 둑 정리: 물가를 따라 돌 깐 산책로(수면 + 1m 평지, 폭 최대 6m — 옆 도로 보도까지 1.5m는 남긴다)를
//    지형 구역으로 끼워 넣어 둑의 삼각형 톱니를 없애고, 산책로 바깥은 돌 옹벽으로 길 높이까지 올린다.
//    군데군데 물을 건너는 징검다리. 청계천은 우리집에서 멀어도 촘촘한(가까운 하천) 세밀도로 그린다 ──
const CG_WALK_W = 6, CG_WALK_UP = 1.0, CG_WALK_MIN = 1.8, CG_STEP = 12;
let cgWalks = []; // { inner: [[x, z, y]], outer: [[x, z, y]] } (raw, y = 산책로 높이)
let cgStones = []; // { x, z, y(돌 윗면 raw), yaw, sx, sz }
let cgCrossings = []; // 징검다리 가운데 [x, z] — 서로 450m 넘게 떨어뜨린다
let cgRoadIdx = null;
// (x, z)에서 가장 가까운 도로 보도 바깥선까지 거리(raw) — withDecks면 다리·고가도 센다
function cgRoadClear(x, z, withDecks = false) {
  if (!cgRoadIdx) {
    cgRoadIdx = [];
    ROAD_SEGMENTS.forEach((seg) => {
      const pts = roadPolyline(seg);
      const half = seg.width / 2 + (seg.sidewalk || 0);
      const deck = !!seg.bridge || isElevatedRoad(seg);
      for (let i = 0; i < pts.length - 1; i++) {
        const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
        const e = half + 40;
        cgRoadIdx.push({ ax, az, bx, bz, half, deck, x0: Math.min(ax, bx) - e, x1: Math.max(ax, bx) + e, z0: Math.min(az, bz) - e, z1: Math.max(az, bz) + e });
      }
    });
  }
  let best = Infinity;
  for (const s of cgRoadIdx) {
    if ((s.deck && !withDecks) || x < s.x0 || x > s.x1 || z < s.z0 || z > s.z1) continue;
    best = Math.min(best, distToSegment(x, z, s.ax, s.az, s.bx, s.bz) - s.half);
  }
  return best;
}
function cgInOtherWater(x, z, self) {
  for (const r of RIVERS || []) {
    if (r.k !== "w" || r === self) continue;
    const b = r._box || (r._box = (() => {
      let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
      for (let i = 0; i + 2 < r.p.length; i += 3) { x0 = Math.min(x0, r.p[i]); x1 = Math.max(x1, r.p[i]); z0 = Math.min(z0, r.p[i + 1]); z1 = Math.max(z1, r.p[i + 1]); }
      return [x0, z0, x1, z1];
    })());
    if (x < b[0] || x > b[2] || z < b[1] || z > b[3]) continue;
    const poly = r._poly || (r._poly = Array.from({ length: Math.floor(r.p.length / 3) }, (_, i) => [r.p[i * 3], r.p[i * 3 + 1]]));
    if (pointInPoly2(x, z, poly)) return true;
  }
  return false;
}
function cgWalkStrips(r, poly, levels, dist, riverOut) {
  const n = poly.length, ew = r.ew || "";
  let area2 = 0;
  for (let i = 0; i < n; i++) { const [ax, az] = poly[i], [bx, bz] = poly[(i + 1) % n]; area2 += ax * bz - bx * az; }
  const sign = area2 >= 0 ? 1 : -1;
  const edgeN = (i) => {
    const [ax, az] = poly[i], [bx, bz] = poly[(i + 1) % n];
    const L = Math.hypot(bx - ax, bz - az) || 1;
    return [((bz - az) / L) * sign, (-(bx - ax) / L) * sign];
  };
  // 물가(옹벽 후보 '1') 변이 이어진 줄기들
  const isBank = (i) => ew[i] === "1";
  let start = 0;
  while (start < n && isBank(start)) start++;
  if (start >= n) start = 0; // 전부 물가(드묾)
  const runs = [];
  let cur = null;
  for (let k = 1; k <= n; k++) {
    const i = (start + k) % n;
    if (isBank(i)) { (cur ||= []).push(i); } else if (cur) { runs.push(cur); cur = null; }
  }
  if (cur) runs.push(cur);
  for (const run of runs) {
    // 꼭짓점(변 시작점들 + 마지막 끝점)을 12m 간격으로 촘촘히, 법선은 이웃 물가 변 평균
    const pts = [];
    run.forEach((ei, k) => {
      const a = poly[ei], b = poly[(ei + 1) % n], la = levels[ei], lb = levels[(ei + 1) % n];
      const nA = edgeN(ei);
      const prevN = k > 0 ? edgeN(run[k - 1]) : nA;
      let nx = nA[0] + prevN[0], nz = nA[1] + prevN[1];
      const nl = Math.hypot(nx, nz) || 1; nx /= nl; nz /= nl;
      const cosHalf = Math.max(0.5, nx * nA[0] + nz * nA[1]);
      pts.push({ x: a[0], z: a[1], l: la, nx: nx / cosHalf, nz: nz / cosHalf });
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const m = Math.floor(L / CG_STEP);
      for (let j = 1; j < m; j++) {
        const t = j / m;
        pts.push({ x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, l: la + (lb - la) * t, nx: nA[0], nz: nA[1] });
      }
      if (k === run.length - 1) pts.push({ x: b[0], z: b[1], l: lb, nx: nA[0], nz: nA[1] });
    });
    // 폭: 도로까지 1.5m 남기고 최대 6m, 다른 물에 닿으면 0, 이웃과 2.5m 넘게 차이 나지 않게
    for (const p of pts) {
      let w = Math.min(CG_WALK_W, cgRoadClear(p.x, p.z) - 1.5);
      if (w > 0 && cgInOtherWater(p.x + p.nx * w, p.z + p.nz * w, r)) w = 0;
      p.w = Math.max(0, w);
    }
    for (let pass = 0; pass < 2; pass++) {
      for (let i = 0; i < pts.length; i++) {
        if (i > 0) pts[i].w = Math.min(pts[i].w, pts[i - 1].w + 2.5);
        const j = pts.length - 1 - i;
        if (j < pts.length - 1) pts[j].w = Math.min(pts[j].w, pts[j + 1].w + 2.5);
      }
    }
    // 폭이 충분한 구간마다 산책로 하나
    let seg = [];
    const flush = () => {
      if (seg.length >= 2) {
        const inner = seg.map((p) => [p.x, p.z, p.l + CG_WALK_UP]);
        const outer = seg.map((p) => [p.x + p.nx * p.w, p.z + p.nz * p.w, p.l + CG_WALK_UP]);
        const ring = [...inner, ...outer.slice().reverse()];
        riverOut.push({ name: "청계천_산책로", pts: ring, walls: true, coarse: true, meta: { river: true, water: false, wide: false, dist, cg: true } });
        riverBankInfo.push({ name: "청계천", poly: ring.map(([x, z]) => [x, z]) });
        cgWalks.push({ inner, outer });
      }
      seg = [];
    };
    for (const p of pts) { if (p.w >= CG_WALK_MIN) seg.push(p); else flush(); }
    flush();
    // 징검다리: 산책로가 있는 물가에서 약 320m마다, 맞은편 물가까지 곧게(다리·도로에서 25m 넘게 떨어진 곳만)
    let acc = (Math.abs(Math.round(poly[0][0] * 7 + poly[0][1] * 3)) % 200) + 60;
    for (let i = 1; i < pts.length; i++) {
      acc += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].z - pts[i - 1].z);
      if (acc < 320 || pts[i].w < CG_WALK_MIN) continue;
      const p = pts[i];
      let dl = Math.hypot(p.nx, p.nz) || 1;
      const dx = -p.nx / dl, dz = -p.nz / dl; // 물 쪽
      let L = 0;
      while (L < 40 && pointInPoly2(p.x + dx * (L + 0.5), p.z + dz * (L + 0.5), poly)) L += 0.5;
      if (L < 6 || L >= 40) continue;
      const mx = p.x + dx * L * 0.5, mz = p.z + dz * L * 0.5;
      if (cgRoadClear(mx, mz, true) < 25 || cgRoadClear(p.x + dx * (L + 2), p.z + dz * (L + 2)) < 3.5) continue;
      if (cgCrossings.some(([cx, cz]) => Math.hypot(cx - mx, cz - mz) < 450)) continue;
      cgCrossings.push([mx, mz]);
      acc = 0;
      const k = Math.max(3, Math.round(L / 1.2));
      const yaw = Math.atan2(dx, dz);
      for (let s = 0; s < k; s++) {
        const t = (s + 0.5) / k;
        const h = Math.abs(Math.sin((p.x + s) * 12.9898 + p.z * 78.233)) % 1;
        cgStones.push({ x: p.x + dx * L * t + (h - 0.5) * 0.25 * -dz, z: p.z + dz * L * t + (h - 0.5) * 0.25 * dx, y: p.l + 0.3, yaw: yaw + (h - 0.5) * 0.3, sx: 1.25 + h * 0.3, sz: 0.85 + h * 0.15 });
      }
    }
  }
}
function cgRiverLod(meta) { return meta && meta.cg ? 0 : riverLod(meta ? meta.dist : 0); }
function makeCgPaverTexture() {
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const g = c.getContext("2d");
  g.fillStyle = "#b9b4aa";
  g.fillRect(0, 0, 256, 256);
  let seed = 77;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  // 화강석 판석(가로 2칸 × 세로 4줄, 줄마다 엇갈리게)
  for (let row = 0; row < 4; row++) {
    for (let col = -1; col < 3; col++) {
      const x = col * 128 + (row % 2) * 64, y = row * 64;
      const v = 168 + Math.floor(rnd() * 34);
      g.fillStyle = `rgb(${v},${v - 4},${v - 11})`;
      g.fillRect(x + 2, y + 2, 124, 60);
      for (let i = 0; i < 90; i++) { g.fillStyle = `rgba(70,66,60,${rnd() * 0.18})`; g.fillRect(x + 2 + rnd() * 122, y + 2 + rnd() * 58, 1.5, 1.5); }
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  return tex;
}
// 산책로 판석 바닥 + 징검다리 돌(메시 둘)
function buildCheonggyeWalk() {
  const W = WORLD_SCALE;
  if (cgWalks.length) {
    const pos = [], uv = [], idx = [];
    for (const { inner, outer } of cgWalks) {
      for (let i = 0; i < inner.length - 1; i++) {
        const a0 = inner[i], a1 = inner[i + 1], b0 = outer[i], b1 = outer[i + 1];
        const L = Math.hypot(a1[0] - a0[0], a1[1] - a0[1]);
        const m = Math.max(1, Math.ceil(L / 3));
        for (let k = 0; k < m; k++) {
          const t0 = k / m, t1 = (k + 1) / m;
          // 높이는 산책로 구역 높이 그대로(지형 메시는 이 뒤에 다듬어져서 여기서 땅 높이를 물으면 원래 땅이 나온다)
          const q = [[a0, a1, t0], [b0, b1, t0], [b0, b1, t1], [a0, a1, t1]].map(([p, q2, t]) => [p[0] + (q2[0] - p[0]) * t, p[1] + (q2[1] - p[1]) * t, p[2] + (q2[2] - p[2]) * t]);
          const base = pos.length / 3;
          for (const [x, z, y] of q) {
            pos.push(x * W, (y + 0.03) * W, z * W);
            uv.push(x / 4, z / 4);
          }
          idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
        }
      }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    // 감김 방향이 줄기마다 달라 아래를 볼 수 있으니 양면
    const mat = new THREE.MeshStandardMaterial({ map: makeCgPaverTexture(), roughness: 0.92, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.receiveShadow = true;
    mesh.userData.noConform = true;
    mesh.userData.noTerrainTess = true;
    mesh.name = "청계천 산책로";
    scene.add(mesh);
  }
  if (cgStones.length) {
    const geo = new THREE.BoxGeometry(1, 1, 1);
    geo.translate(0, -0.5, 0); // 윗면이 0
    const mat = new THREE.MeshStandardMaterial({ color: 0xc8c2b4, roughness: 0.85 });
    const m = new THREE.InstancedMesh(geo, mat, cgStones.length);
    const tm = new THREE.Matrix4(), tq = new THREE.Quaternion(), tv = new THREE.Vector3(), ts = new THREE.Vector3(), ax = new THREE.Vector3(0, 1, 0), tc = new THREE.Color();
    cgStones.forEach((s, i) => {
      tq.setFromAxisAngle(ax, s.yaw);
      tm.compose(tv.set(s.x * W, s.y * W, s.z * W), tq, ts.set(s.sx * W, 0.9 * W, s.sz * W));
      m.setMatrixAt(i, tm);
      const v = 0.86 + ((i * 37) % 11) * 0.014;
      m.setColorAt(i, tc.setRGB(v, v * 0.98, v * 0.94));
    });
    m.castShadow = true;
    m.receiveShadow = true;
    m.userData.noConform = true;
    m.userData.noTerrainTess = true;
    m.name = "청계천 징검다리";
    scene.add(m);
  }
  console.info(`[청계천] 산책로 ${cgWalks.length}구간 · 징검다리 돌 ${cgStones.length}개`);
}
let waterLevelShapes = [], riverAreaShapes = []; // raw 단위 빠른 조회용(terrain_shapes 격자 색인 재사용)
// 자동 하천(river_data.js — tools/make_rivers.py가 네이버 지도·지형 높이로 만든다): 한강·중랑천·청계천 등 지도에 나오는
// 하천 전부를 물·고수부지 조각으로 나눠 둔 것. 꼭짓점마다 수면 높이(L)가 있어 하류로 갈수록 낮아진다.
// 물 조각 = 강바닥(L - RIVER_BED_BELOW) 구역 + 그 위 수면, 고수부지 조각 = L + RIVER_BANK_ABOVE(1m) 평지.
// 우리집에서 먼 조각일수록 지형을 덜 잘게 다듬는다(meta.dist) — 화면에는 2km 안쪽만 그려진다.
function synthesizeWaterShapes() {
  const out = [], riverOut = [];
  waterZoneInfo = [];
  riverBankInfo = [];
  cgWalks = [];
  cgStones = [];
  cgCrossings = [];
  (WATERS || []).forEach((w) => {
    // pts는 "수면 영역" 그 자체인 닫힌 폴리곤이다. 꼭짓점마다 pt[2]로 그 자리 고수부지(둔치) 폭을
    // 따로 줄 수 있다 — 한강처럼 구간마다 둔치가 넓어졌다 좁아졌다 하는 걸 그대로 표현한다
    // (TERRAIN_SHAPES가 pt[2]에 꼭짓점 높이를 담는 것과 같은 방식, 2026-12-07 사용자 요청으로 변경).
    const raw = (w.pts || []).filter((p) => Array.isArray(p) && p.length >= 2);
    if (raw.length < 3) return;
    const poly = raw.map(([x, z]) => [x, z]);
    const depth = Math.max(0.3, w.depth ?? 6);
    const bankDefault = Math.max(0, w.bankWidth ?? 30);
    const waterDrop = Math.max(0.2, w.waterDrop ?? 1.2); // 고수부지→수면 작은 턱(raw m)
    const name = w.name || "강";
    const banks = raw.map(([, , b]) => (b != null && Number.isFinite(+b) ? Math.max(0, +b) : bankDefault));
    // 물은 수평이다 — 강 전체에 하나의 수면 높이를 쓴다. 폴리곤이 걸친 지형 중 가장 낮은 곳을
    // 기준으로 잡아야 어느 쪽에서도 물이 땅 위로 솟지 않는다.
    let refH = Infinity;
    poly.forEach(([x, z]) => { refH = Math.min(refH, rawTerrainY(x * WORLD_SCALE, z * WORLD_SCALE) / WORLD_SCALE); });
    if (!Number.isFinite(refH)) return;
    const floodY = refH - depth;
    const waterY = floodY - waterDrop;
    // 강바닥은 수면보다 더 아래에 둔다 — 지형(강바닥)과 수면 메시가 같은 높이면 서로 번쩍이고
    // (z-fighting), 물에 깊이감도 없다. 바닥을 내려 두면 반투명한 수면 아래로 바닥이 비친다.
    const bedY = waterY - WATER_BED_DROP_RAW;

    let outerRing = poly;
    if (banks.some((b) => b > 0.5)) {
      const outer = offsetPolygonOutward(poly, banks);
      outerRing = outer;
      // 고수부지는 수면 폴리곤과 바깥 링 사이의 도넛이다. 구역은 단순 다각형만 다루니
      // 바깥 링 → 안쪽 구멍(역순)을 한 점에서 이어 붙여 하나의 다각형으로 만든다.
      const ring = [...outer, outer[0], poly[0], ...poly.slice().reverse()];
      out.push({ name: `${name}_고수부지`, pts: ring.map(([x, z]) => [x, z, floodY]), walls: true });
      riverBankInfo.push({ name, poly: outerRing });
    }
    out.push({ name: `${name}_강바닥`, pts: poly.map(([x, z]) => [x, z, bedY]), walls: true });
    waterZoneInfo.push({ name, poly, levels: poly.map(() => waterY), shore: null, wide: true });
  });
  (RIVERS || []).forEach((r) => {
    const a = r.p || [], n = Math.floor(a.length / 3);
    if (n < 3) return;
    const poly = [], levels = [];
    let cx = 0, cz = 0;
    for (let i = 0; i < n; i++) { poly.push([a[i * 3], a[i * 3 + 1]]); levels.push(a[i * 3 + 2]); cx += a[i * 3]; cz += a[i * 3 + 1]; }
    const isWater = r.k === "w";
    const dist = Math.hypot(cx / n, cz / n); // 우리집(0, 0)에서 조각 가운데까지(raw m)
    riverOut.push({
      name: `${r.n}_${isWater ? "강바닥" : "고수부지"}`,
      pts: poly.map(([x, z], i) => [x, z, isWater ? levels[i] - RIVER_BED_BELOW : levels[i] + RIVER_BANK_ABOVE]),
      walls: true,
      coarse: true,
      edgeWalls: r.ew,
      meta: { river: true, water: isWater, wide: !!r.wide, dist, cg: r.n === "청계천" },
    });
    if (isWater) waterZoneInfo.push({ name: r.n, poly, levels, shore: Array.from(r.ew || "", (c) => c === "1"), wide: !!r.wide, dist, cg: r.n === "청계천" });
    else riverBankInfo.push({ name: r.n, poly });
    if (isWater && r.n === "청계천") cgWalkStrips(r, poly, levels, dist, riverOut);
  });
  const lvl = waterZoneInfo.map((wz) => ({ name: wz.name, pts: wz.poly.map(([x, z], i) => [x, z, wz.levels[i]]) }));
  waterLevelShapes = TS.prepareTerrainShapes(lvl, { THREE, scale: 1, baseY: () => 0 });
  riverAreaShapes = TS.prepareTerrainShapes([...lvl, ...riverBankInfo.map((b) => ({ name: b.name, pts: b.poly.map(([x, z]) => [x, z, 0]) }))], { THREE, scale: 1, baseY: () => 0 });
  return { legacy: out, rivers: riverOut };
}
// 자동 하천 조각의 세밀도 — 0: 우리집 2.5km 안(촘촘히), 1: 6km 안, 2: 그 밖(거칠게). 화면엔 카메라 2km 안쪽만 그려진다
function riverLod(dist) { return dist < 2500 ? 0 : dist < 6000 ? 1 : 2; }
// (x, z) raw 자리의 수면 높이(raw) — 물 위가 아니면 null
function waterLevelAt(x, z) { return waterLevelShapes.length ? TS.shapeHeightAt(waterLevelShapes, x, z, -1) : null; }
// (x, z) raw 자리가 강(물 또는 고수부지) 안인지
function inRiverArea(x, z) { return riverAreaShapes.length ? !!TS.shapeHitAt(riverAreaShapes, x, z, -1) : false; }
let terrainShapes = []; // { name, poly: [[x,z]], hs: [y], tris: [[i,j,k]], box, flat, walls } — 계산은 terrain_shapes.js(에디터 3D 미리보기와 공용)
function prepareTerrainShapes() {
  // 우선순위(뒤가 이김): 자동 하천 < 손으로 그린 평지·경사 구역(TERRAIN_SHAPES) < 에디터로 그린 강(WATERS)
  const { legacy, rivers } = synthesizeWaterShapes();
  terrainShapes = TS.prepareTerrainShapes([...rivers, ...TERRAIN_SHAPES, ...legacy], { THREE, scale: WORLD_SCALE, baseY: rawTerrainY });
}
// (x, z)가 들어 있는 구역 번호와 그 안 삼각형 번호 — 없으면 null. skip번 구역은 건너뛴다
function shapeHitAt(x, z, skip, noTriForCoarse = false) { return TS.shapeHitAt(terrainShapes, x, z, skip, noTriForCoarse); }
function shapeHeightAt(x, z, skip) { return TS.shapeHeightAt(terrainShapes, x, z, skip); }
// 땅이 한 평면으로 이어지는 "영역" 번호 — 도로를 지형에 붙일 때 서로 다른 영역을 걸치는 삼각형만 잘게 나눈다
function terrainRegionAt(x, z) {
  if (parkHillsWalkIndices.size) {
    const phY = parkHillsWalkHeightAt(x, z);
    if (phY !== null) return 2e7 + Math.round(phY / (1.5 * WORLD_SCALE));
  }
  if (terrainShapes.length) {
    const hit = shapeHitAt(x, z, -1, true);
    if (hit) {
      const S = terrainShapes[hit.si];
      if (S.meta && S.meta.river) return S.meta.water ? 1.9e7 : 1.9e7 + 1; // 하천 타일 이음매는 같은 영역
      return 1e7 + hit.si * 1000 + (S.flat || S.coarse ? 0 : hit.ti);
    }
  }
  const epY = parkHillsEastPortalApproachHeightAt(x, z);
  if (epY !== null) return 2.5e7 + Math.round(epY / (0.3 * WORLD_SCALE));
  const bgY = parkHillsBackGateApproachHeightAt(x, z);
  if (bgY !== null) return 2.6e7 + Math.round(bgY / (0.3 * WORLD_SCALE));
  const fgY = parkHillsFrontGateApproachHeightAt(x, z);
  if (fgY !== null) return 2.7e7 + Math.round(fgY / (0.3 * WORLD_SCALE));
  return terrainTriAt(x, z);
}
const SHAPE_WALL_MIN_RAW = TS.SHAPE_WALL_MIN_RAW;
// 지형 메시를 구역 및 금파힐통합.glb 근처에서 잘게 나눠 꼭짓점 높이를 맞춘다.
// 1) 금파힐통합.glb 내부(중앙 커뮤니티 외벽·지하주차장 터널 포함)는 구멍 닫기+침식 눌림을
//    실제 지형 높이 이하로만 적용해 벽면·바닥 위로 지형이 솟아오르지 못하게 한다.
// 2) 금파힐 외곽 단차는 별도 초록 경사 메시를 씌우지 않고 실제 지형 높이를 유지해
//    3D 모델링된 회색 콘크리트 옹벽이 그대로 드러나도록 한다.
// 3) 동측 주차장 입구(출입구 2)·후문·정문 진입 구간만 대로에서 경사로/문주까지 매끄럽게 이어 준다.
// 원래 지형 높이 조회(terrainTriIndex)는 그대로 두고 그림만 바꾼다.
// 넓은 구역(coarse) 다각형이 실제로 걸친 칸 격자 — 칸마다 그 칸에 걸친 구역 중 가장 촘촘한 나눔 크기(번호)를 담는다.
// 변을 따라 칸을 찍고(가는 하천도 안 빠지게) 안쪽은 가로줄마다 채운다. terrainShapes가 바뀔 때만 다시 만든다.
let coarseCovCache = null;
function coarseCoverage(shapes, isCoarse, lodOf) {
  if (coarseCovCache && coarseCovCache.shapes === shapes) return coarseCovCache;
  const W = WORLD_SCALE, CELL = 24 * W;
  const list = shapes.filter(isCoarse);
  const params = [];
  const codeOf = (l) => {
    let i = params.findIndex((p) => p.big === l.big * W && p.small === l.small * W);
    if (i < 0) { params.push({ big: l.big * W, small: l.small * W }); i = params.length - 1; }
    return i;
  };
  let gx0 = Infinity, gz0 = Infinity, gx1 = -Infinity, gz1 = -Infinity;
  list.forEach((S) => { gx0 = Math.min(gx0, S.box[0]); gz0 = Math.min(gz0, S.box[1]); gx1 = Math.max(gx1, S.box[2]); gz1 = Math.max(gz1, S.box[3]); });
  if (!list.length) { gx0 = gz0 = 0; gx1 = gz1 = 1; }
  const ox = gx0 - CELL * 2, oz = gz0 - CELL * 2;
  const nx = Math.ceil((gx1 - ox) / CELL) + 3, nz = Math.ceil((gz1 - oz) / CELL) + 3;
  const grid = new Int16Array(nx * nz).fill(-1); // -1 = 없음, 그 밖 = params 번호
  const pending = list.map((S) => ({ S, code: codeOf(lodOf(S)) }));
  // 더 촘촘한 것(작은 small, 작은 big)이 이기게 — 덮어쓸 때 비교한다
  const finer = (a, b) => (b < 0 ? true : params[a].small < params[b].small || (params[a].small === params[b].small && params[a].big < params[b].big));
  const mark = (i, j, code) => {
    if (i < 0 || j < 0 || i >= nx || j >= nz) return;
    const k = j * nx + i;
    if (finer(code, grid[k])) grid[k] = code;
  };
  pending.forEach(({ S, code }) => {
    const P = S.poly, n = P.length;
    for (let e = 0; e < n; e++) {
      const a = P[e], b = P[(e + 1) % n];
      const steps = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / (CELL * 0.5)));
      for (let t = 0; t <= steps; t++) {
        const x = a[0] + ((b[0] - a[0]) * t) / steps, z = a[1] + ((b[1] - a[1]) * t) / steps;
        mark(Math.floor((x - ox) / CELL), Math.floor((z - oz) / CELL), code);
      }
    }
    const j0 = Math.max(0, Math.floor((S.box[1] - oz) / CELL)), j1 = Math.min(nz - 1, Math.floor((S.box[3] - oz) / CELL));
    const xs = [];
    for (let j = j0; j <= j1; j++) {
      const zc = oz + (j + 0.5) * CELL;
      xs.length = 0;
      for (let e = 0, f = n - 1; e < n; f = e++) {
        const a = P[e], b = P[f];
        if ((a[1] > zc) !== (b[1] > zc)) xs.push(a[0] + ((zc - a[1]) * (b[0] - a[0])) / (b[1] - a[1]));
      }
      xs.sort((p, q) => p - q);
      for (let q = 0; q + 1 < xs.length; q += 2) {
        const i0 = Math.floor((xs[q] - ox) / CELL), i1 = Math.floor((xs[q + 1] - ox) / CELL);
        for (let i = i0; i <= i1; i++) mark(i, j, code);
      }
    }
  });
  coarseCovCache = {
    shapes,
    lookup(x0, z0, x1, z1) {
      const i0 = Math.max(0, Math.floor((x0 - ox) / CELL)), i1 = Math.min(nx - 1, Math.floor((x1 - ox) / CELL));
      const j0 = Math.max(0, Math.floor((z0 - oz) / CELL)), j1 = Math.min(nz - 1, Math.floor((z1 - oz) / CELL));
      let best = -1;
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const c = grid[j * nx + i];
        if (c >= 0 && finer(c, best)) best = c;
      }
      return best < 0 ? 0 : params[best];
    },
  };
  return coarseCovCache;
}
// (x, z) 꼭짓점별 값 캐시 — 좌표를 1/4096 단위 정수로 묶어 열린 주소 해시에 담는다. get(x, z, fn)은 없으면 fn(x, z)로 채운다.
function makeVertexCache(bits = 18) {
  let cap = 1 << bits, mask = cap - 1, n = 0;
  let kx = new Int32Array(cap), kz = new Int32Array(cap), val = new Float64Array(cap), used = new Uint8Array(cap);
  // 좌표가 2의 거듭제곱으로 쪼개진 중점이라 아래쪽 비트가 0으로 몰린다 — 섞은 뒤(murmur 마무리) 자른다
  const slot = (ix, iz) => {
    let h = Math.imul(ix, 0x9e3779b1) ^ Math.imul(iz ^ (iz >>> 16), 0x85ebca77);
    h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); h ^= h >>> 15;
    return (h >>> 0) & mask;
  };
  const grow = () => {
    const okx = kx, okz = kz, oval = val, oused = used;
    cap <<= 1; mask = cap - 1;
    kx = new Int32Array(cap); kz = new Int32Array(cap); val = new Float64Array(cap); used = new Uint8Array(cap);
    for (let i = 0; i < oused.length; i++) {
      if (!oused[i]) continue;
      let h = slot(okx[i], okz[i]);
      while (used[h]) h = (h + 1) & mask;
      used[h] = 1; kx[h] = okx[i]; kz[h] = okz[i]; val[h] = oval[i];
    }
  };
  return {
    get(x, z, fn) {
      const ix = Math.round(x * 4096), iz = Math.round(z * 4096);
      let h = slot(ix, iz);
      while (used[h]) {
        if (kx[h] === ix && kz[h] === iz) return val[h];
        h = (h + 1) & mask;
      }
      const v = fn(x, z);
      if (n * 2 > cap) { grow(); h = slot(ix, iz); while (used[h]) h = (h + 1) & mask; }
      used[h] = 1; kx[h] = ix; kz[h] = iz; val[h] = v; n++;
      return v;
    },
    // 채우지 않고 들여다보기만 한다 — 없으면 undefined
    peek(x, z) {
      const ix = Math.round(x * 4096), iz = Math.round(z * 4096);
      let h = slot(ix, iz);
      while (used[h]) {
        if (kx[h] === ix && kz[h] === iz) return val[h];
        h = (h + 1) & mask;
      }
      return undefined;
    },
  };
}
function refineTerrainMeshForShapes(mesh, opts = {}, cached = null) {
  const tRefine0 = performance.now();
  if (cached) {
    // 브라우저에 저장해 둔 지난번 결과(지도·코드·모델이 그대로일 때만 맞는 열쇠로 찾는다)를 그대로 쓴다
    const { pos, uv } = unpackTerrainGeometry(cached);
    setRefinedTerrainGeometry(mesh, pos, uv);
    console.info(`[지형] 저장해 둔 다듬은 지형 사용: ${pos.length / 9}삼각형 (${Math.round(performance.now() - tRefine0)}ms)`);
    return null;
  }
  const W = WORLD_SCALE;
  // 넓고 평평한 구역(강 고수부지·강바닥 등, 한 변 300m 넘는 평지)은 경계만 잘게 나누면 된다 — 안쪽까지 6m로 다 쪼개면
  // 가운데 지형 조각 하나가 삼각형 266만 개가 돼서 불러오기 16초 + 매 프레임 부담이 됐다(2026-12-06 측정).
  const W0 = WORLD_SCALE;
  const isCoarse = (S) => S.coarse || (S.flat && (S.box[2] - S.box[0] > 300 * W0 || S.box[3] - S.box[1] > 300 * W0));
  const boxes = terrainShapes.filter((S) => !isCoarse(S)).map((S) => S.box);
  // 넓은 구역은 안쪽을 big 크기로만, 경계는 small 크기까지 나눈다(raw m). 자동 하천은 우리집에서 멀수록 거칠게 —
  // 화면엔 2km 안쪽만 그려지니 먼 곳은 불러오는 시간만 잡아먹는다(지도 전체 하천 경계가 수백 km다).
  const coarseLod = (S) => {
    const m = S.meta;
    if (!m || !m.river) return { big: 40, small: 2 };
    const lod = cgRiverLod(m);
    return { big: m.wide ? (lod < 2 ? 40 : 80) : (lod < 2 ? 32 : 40), small: [2, 6, 16][lod] };
  };
  // 넓은 구역은 상자(bbox)로 고르면 대각선으로 흐르는 하천 조각 하나가 1.5km 네모를 통째로 잘게 만든다 —
  // 다각형이 실제로 지나가는 칸만 표시한 격자(coverage)로 "근처"를 판단한다(2026-12-07)
  const cov = coarseCoverage(terrainShapes, isCoarse, coarseLod);
  // 구역이 천 개가 넘는다(자동 하천) — 삼각형마다 전부 훑지 않게 상자를 격자에 담아 둔다
  const BOXCELL = 300 * W0;
  const boxGrid = new Map();
  const putBox = (grid, b, i) => {
    for (let gx = Math.floor(b[0] / BOXCELL); gx <= Math.floor(b[2] / BOXCELL); gx++)
      for (let gz = Math.floor(b[1] / BOXCELL); gz <= Math.floor(b[3] / BOXCELL); gz++) {
        const k = gx * 100003 + gz;
        let l = grid.get(k); if (!l) { l = []; grid.set(k, l); } l.push(i);
      }
  };
  if (parkHillsTerrainMask) {
    boxes.push([parkHillsTerrainMask.minX, parkHillsTerrainMask.minZ, parkHillsTerrainMask.maxX, parkHillsTerrainMask.maxZ]);
  } else {
    for (const idx of parkHillsWalkIndices.values()) {
      boxes.push([idx.minX, idx.minZ, idx.maxX, idx.maxZ]);
    }
  }
  if (parkHillsEastPortal) {
    boxes.push(parkHillsEastPortal.box);
  }
  if (parkHillsBackGate) {
    boxes.push(parkHillsBackGate.box);
  }
  if (parkHillsFrontGate) {
    boxes.push(parkHillsFrontGate.box);
  }
  const pad = 2 * W;
  boxes.forEach((b, i) => putBox(boxGrid, b, i));
  // 0 = 구역과 멀다, { big, small } = 넓은 구역 근처만(경계만 잘게), 2 = 경사로·작은 구역·금파힐 근처(촘촘하게)
  const nearShape = (a, b, c) => {
    const x0 = Math.min(a[0], b[0], c[0]) - pad, x1 = Math.max(a[0], b[0], c[0]) + pad;
    const z0 = Math.min(a[2], b[2], c[2]) - pad, z1 = Math.max(a[2], b[2], c[2]) + pad;
    const hitBox = ([bx0, bz0, bx1, bz1]) => x1 >= bx0 && x0 <= bx1 && z1 >= bz0 && z0 <= bz1;
    const gx0 = Math.floor(x0 / BOXCELL), gx1 = Math.floor(x1 / BOXCELL), gz0 = Math.floor(z0 / BOXCELL), gz1 = Math.floor(z1 / BOXCELL);
    for (let gx = gx0; gx <= gx1; gx++) for (let gz = gz0; gz <= gz1; gz++) {
      const l = boxGrid.get(gx * 100003 + gz);
      if (l) for (const i of l) if (hitBox(boxes[i])) return 2;
    }
    return cov.lookup(x0, z0, x1, z1);
  };
  // 같은 꼭짓점을 이웃 삼각형들이 여러 번 묻는다 — 구역 번호·높이를 꼭짓점마다 한 번만 계산해 둔다(2026-12-06).
  // 지도 전체 하천이 들어오며 꼭짓점이 수백만 개가 돼 Map(실수 키)이 느리고 GC가 크게 돌았다 — 정수 좌표 해시로(2026-12-07)
  const regionCache = makeVertexCache(), yCache = makeVertexCache();
  const region = (P) => regionCache.get(P[0], P[2], regionRawXZ);
  const regionRawXZ = (x, z) => regionRaw([x, 0, z]);
  const regionRaw = (P) => {
    const sm = parkHillsTerrainMaskSample(P[0], P[2]);
    if (sm) return -2;
    if (
      parkHillsEastPortalApproachHeightAt(P[0], P[2]) !== null ||
      parkHillsBackGateApproachHeightAt(P[0], P[2]) !== null ||
      parkHillsFrontGateApproachHeightAt(P[0], P[2]) !== null
    ) return -4;
    const h = shapeHitAt(P[0], P[2], -1, true);
    if (!h) return -1;
    const S = terrainShapes[h.si];
    // 자동 하천 조각은 400px 타일로 잘려 있다 — 같은 종류(물/고수부지) 조각끼리의 이음매는 높이가 이어지니
    // 같은 영역으로 본다(이음매마다 잘게 쪼개던 게 지형 삼각형 수십만 개를 만들었다, 2026-12-07)
    if (S.meta && S.meta.river) return S.meta.water ? 999000 : 999001;
    return h.si * 1000 + (S.flat || S.coarse ? 0 : h.ti);
  };
  const walledRegion = (r) => r >= 999000 || (r >= 0 && !!terrainShapes[Math.floor(r / 1000)]?.walls); // 999000+ = 하천(모두 옹벽)
  const meshYAt = (x, z) => yCache.get(x, z, meshYAtRaw);
  const meshYAtRaw = (x, z) => {
    const sm = parkHillsTerrainMaskSample(x, z);
    if (sm) return sm.y;
    const epY = parkHillsEastPortalApproachHeightAt(x, z);
    if (epY !== null) return epY;
    const bgY = parkHillsBackGateApproachHeightAt(x, z);
    if (bgY !== null) return bgY;
    const fgY = parkHillsFrontGateApproachHeightAt(x, z);
    if (fgY !== null) return fgY;
    return getTerrainY(x, z);
  };
  mesh.updateMatrixWorld(true);
  const src = mesh.geometry;
  const g = src.index ? src.toNonIndexed() : src.clone();
  const pos = g.attributes.position, uv = g.attributes.uv;
  const v = new THREE.Vector3();
  const P = [], UV = [];
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i).applyMatrix4(mesh.matrixWorld);
    P.push([v.x, v.y, v.z]);
    UV.push(uv ? [uv.getX(i), uv.getY(i)] : [0, 0]);
  }
  const outP = [], outUV = [], outLow = [];
  const BIG = (opts.bigRaw ?? 6) * W, SMALL = (opts.smallRaw ?? 0.6) * W, PH_STEP_EDGE = 2.0 * W, WALL_MIN = SHAPE_WALL_MIN_RAW * W;
  const len2 = (A, B) => (A[0] - B[0]) ** 2 + (A[2] - B[2]) ** 2;
  const mid = (A, B) => [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (A[2] + B[2]) / 2];
  const midUV = (A, B) => [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2];
  const emit = (A, B, C, ua, ub, uc, depth, touched) => {
    const ab = len2(A, B), bc = len2(B, C), ca = len2(C, A), m = Math.max(ab, bc, ca);
    const lvl = touched || nearShape(A, B, C);
    const near = lvl !== 0;
    const big = lvl === 2 ? BIG : lvl.big, small = lvl === 2 ? SMALL : lvl.small;
    let split = false;
    if (near && depth < 20) {
      if (m > big * big) {
        // 촘촘한 구역 근처라도 세 꼭짓점·변 가운데가 모두 구역 밖(맨 지형)이면 두 배 크기까지는 그대로 둔다 —
        // 맨 지형은 원래 60m 삼각형이라 더 쪼개도 모양이 같고 삼각형 수만 늘었다(2026-12-07)
        split = !(lvl === 2 && m <= 4 * big * big && region(A) === -1 && region(B) === -1 && region(C) === -1
          && region(mid(A, B)) === -1 && region(mid(B, C)) === -1 && region(mid(C, A)) === -1);
      } else if (m > small * small) {
        const ra = region(A), rb = region(B), rc = region(C);
        const hasShape = ra >= 0 || rb >= 0 || rc >= 0;
        const limit2 = hasShape || lvl !== 2 ? small * small : PH_STEP_EDGE * PH_STEP_EDGE;
        if (m > limit2) {
          if (ra !== rb || ra !== rc) {
            // 같은 경사 구역 안의 삼각형끼리(면이 꺾이는 접힘선)는 높이가 이어져 있다 — 옹벽 경계처럼 0.6m까지
            // 쪼갤 필요 없이 2m면 충분하다(접힘선마다 잘게 쪼개던 게 우리집 지형 삼각형의 큰 몫이었다, 2026-12-07)
            const sameShape = ra >= 0 && rb >= 0 && rc >= 0 && ra < 999000 && rb < 999000 && rc < 999000
              && Math.floor(ra / 1000) === Math.floor(rb / 1000) && Math.floor(ra / 1000) === Math.floor(rc / 1000);
            split = !sameShape || m > PH_STEP_EDGE * PH_STEP_EDGE;
          } else if (ra === -2 || ra === -4) {
            const ya = meshYAt(A[0], A[2]), yb = meshYAt(B[0], B[2]), yc = meshYAt(C[0], C[2]);
            if (Math.max(ya, yb, yc) - Math.min(ya, yb, yc) > 0.8 * W) split = true;
          } else if (lvl !== 2) {
            // 넓은 구역 근처: 세 꼭짓점이 같은 영역이어도 변 가운데가 다른 영역이면(좁은 하천을 삼각형이 건너뛴 경우) 나눈다
            if (region(mid(A, B)) !== ra || region(mid(B, C)) !== ra || region(mid(C, A)) !== ra) split = true;
          }
        }
      }
    }
    if (!split) {
      const ys = near ? [meshYAt(A[0], A[2]), meshYAt(B[0], B[2]), meshYAt(C[0], C[2])] : [A[1], B[1], C[1]];
      const minY = Math.min(ys[0], ys[1], ys[2]);
      const maxY = Math.max(ys[0], ys[1], ys[2]);
      const ra = near ? region(A) : -1;
      const rb = near ? region(B) : -1;
      const rc = near ? region(C) : -1;
      // 옹벽이 실제로 서 있는 구역 경계에서만 삼각형을 낮춰 수직 단차를 깔끔하게 가린다.
      // walls:false 구역이나 금파힐 데크 눌림 경계(-2)에서 삼각형을 낮추면 옹벽 없이 땅이 찢어져 하늘이 비친다.
      const touchesMask = ra === -2 || rb === -2 || rc === -2;
      const hasWalledShape = walledRegion(ra) || walledRegion(rb) || walledRegion(rc);
      // 단, 경계 삼각형이 큰 곳(먼 하천: 6~16m)은 누르면 옆 삼각형과 몇 m짜리 틈이 벌어져 하늘이 하얀 톱니로
      // 비친다(2026-12-07) — 거기선 꼭짓점 높이 그대로 비탈로 잇는다(멀리서 보면 자연스러운 둑으로 보인다)
      const fineEdge = lvl === 2 || lvl.small <= 2 * W + 1e-9; // small은 월드 단위(raw×W)
      const wallStraddle = near && fineEdge && hasWalledShape && !touchesMask && maxY - minY >= WALL_MIN && (ra !== rb || ra !== rc);
      outP.push(A[0], wallStraddle ? minY : ys[0], A[2], B[0], wallStraddle ? minY : ys[1], B[2], C[0], wallStraddle ? minY : ys[2], C[2]);
      outUV.push(ua[0], ua[1], ub[0], ub[1], uc[0], uc[1]);
      outLow.push(wallStraddle ? 1 : 0);
      return;
    }
    if (m === ab) { const M = mid(A, B), MU = midUV(ua, ub); emit(A, M, C, ua, MU, uc, depth + 1, lvl); emit(M, B, C, MU, ub, uc, depth + 1, lvl); }
    else if (m === bc) { const M = mid(B, C), MU = midUV(ub, uc); emit(A, B, M, ua, ub, MU, depth + 1, lvl); emit(A, M, C, ua, MU, uc, depth + 1, lvl); }
    else { const M = mid(C, A), MU = midUV(uc, ua); emit(A, B, M, ua, ub, MU, depth + 1, lvl); emit(M, B, C, MU, ub, uc, depth + 1, lvl); }
  };
  for (let i = 0; i < P.length; i += 3) emit(P[i], P[i + 1], P[i + 2], UV[i], UV[i + 1], UV[i + 2], 0, 0);
  const nHang = fixTerrainTJunctions(outP, outUV, outLow, yCache);
  const inv = mesh.matrixWorld.clone().invert();
  for (let i = 0; i < outP.length; i += 3) {
    v.set(outP[i], outP[i + 1], outP[i + 2]).applyMatrix4(inv);
    outP[i] = v.x; outP[i + 1] = v.y; outP[i + 2] = v.z;
  }
  const outPos = new Float32Array(outP), outUv = new Float32Array(outUV);
  g.dispose();
  setRefinedTerrainGeometry(mesh, outPos, outUv);
  console.info(`[지형] 평지·경사 구역 ${terrainShapes.length}곳 + 금파힐 GLB ${parkHillsWalkIndices.size}곳 반영: 지형 ${P.length / 3} → ${outP.length / 9}삼각형, T자 이음매 ${nHang}곳 메움 (${Math.round(performance.now() - tRefine0)}ms)`);
  return { pos: outPos, uv: outUv };
}
function setRefinedTerrainGeometry(mesh, pos, uv) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  geo.computeVertexNormals();
  geo.computeBoundingSphere();
  geo.computeBoundingBox();
  const old = mesh.geometry;
  mesh.geometry = geo;
  old?.dispose();
  if (mesh.parent) {
    const prevGrass = mesh.parent.getObjectByName("ParkHills_OuterGrassSeam");
    if (prevGrass) {
      mesh.parent.remove(prevGrass);
      prevGrass.geometry?.dispose();
    }
  }
}

// ── 다듬은 지형 저장(브라우저 IndexedDB) ──
// 지형 다듬기는 불러올 때마다 똑같은 계산을 몇 초씩 다시 했다. 결과(꼭짓점·UV)를 브라우저에 저장해 두고, 다음 접속 때
// 입력이 전부 같으면(코드 버전·모델 버전·지형 조각·평지/경사 구역·하천·금파힐 바닥) 그대로 꺼내 쓴다. 하나라도 바뀌면
// 열쇠가 달라져 새로 계산하고, 안 쓰는 옛 결과는 지운다. 저장소를 못 쓰는 브라우저(사생활 보호 모드 등)는 그냥 계산한다.
const TERRAIN_CACHE_DB = "roymaker-terrain", TERRAIN_CACHE_STORE = "refine";
let terrainCacheDbPromise = null;
function terrainCacheDb() {
  if (terrainCacheDbPromise) return terrainCacheDbPromise;
  terrainCacheDbPromise = new Promise((resolve) => {
    const timer = setTimeout(() => resolve(null), 2000); // 저장소가 응답하지 않으면 기다리지 않는다
    const done = (db) => { clearTimeout(timer); resolve(db); };
    try {
      if (!globalThis.indexedDB) return done(null);
      const req = indexedDB.open(TERRAIN_CACHE_DB, 1);
      req.onupgradeneeded = () => req.result.createObjectStore(TERRAIN_CACHE_STORE);
      req.onsuccess = () => done(req.result);
      req.onerror = req.onblocked = () => done(null);
    } catch (err) { done(null); }
  });
  return terrainCacheDbPromise;
}
// 값(숫자·문자열·배열·형식 배열·일반 객체)을 64비트 해시로 — 열쇠 만들기용
function makeValueHasher() {
  let h1 = 0x811c9dc5 | 0, h2 = 0x9747b28c | 0;
  const f64 = new Float64Array(1), f64u = new Uint32Array(f64.buffer);
  const u32 = (x) => { h1 = Math.imul(h1 ^ x, 0x01000193); h2 = Math.imul(h2 ^ x, 0x5bd1e995); h2 ^= h2 >>> 13; };
  const str = (t) => { u32(t.length); for (let i = 0; i < t.length; i++) u32(t.charCodeAt(i)); };
  const seen = new WeakSet(); // 같은 객체를 두 번 따라가지 않는다(서로 가리키는 객체 그물에서 끝없이 불어나지 않게)
  const val = (v, depth = 0) => {
    if (v == null) return u32(0x9e37);
    const t = typeof v;
    if (t === "number") { f64[0] = v; u32(f64u[0]); u32(f64u[1]); return; }
    if (t === "boolean") return u32(v ? 0x51 : 0x52);
    if (t === "string") return str(v);
    if (t === "function") return;
    if (ArrayBuffer.isView(v)) {
      const n4 = v.byteLength >> 2;
      u32(v.byteLength);
      if (v.byteOffset % 4 === 0) { const w = new Uint32Array(v.buffer, v.byteOffset, n4); for (let i = 0; i < n4; i++) u32(w[i]); }
      const b = new Uint8Array(v.buffer, v.byteOffset, v.byteLength);
      for (let i = v.byteOffset % 4 === 0 ? n4 * 4 : 0; i < b.length; i++) u32(b[i]);
      return;
    }
    if (depth > 6) return;
    if (seen.has(v)) return u32(0x5ee7);
    seen.add(v);
    if (Array.isArray(v)) { u32(v.length); for (const x of v) val(x, depth + 1); return; }
    if (v instanceof Map || v instanceof Set || v.isObject3D || v.isBufferGeometry || v.isMaterial) return;
    for (const k of Object.keys(v).sort()) { str(k); val(v[k], depth + 1); }
  };
  return { val, hex: () => (h1 >>> 0).toString(16).padStart(8, "0") + (h2 >>> 0).toString(16).padStart(8, "0") };
}
// 지형 다듬기 결과를 바꿀 수 있는 입력 전부의 해시(조각마다 다른 부분은 terrainRefineKeys에서 더한다)
function terrainRefineSceneSig() {
  const H = makeValueHasher();
  H.val([
    new URL(import.meta.url).pathname + new URL(import.meta.url).search, ASSET_VERSION, WORLD_SCALE, GLB_TERRAIN_FILE, TERRAIN_ALIGN,
    terrainShapes, parkHillsTerrainMask, parkHillsEastPortal, parkHillsBackGate, parkHillsFrontGate,
    [...parkHillsWalkIndices.values()].map((i) => [i.tris, i.minX, i.maxX, i.minZ, i.maxZ, i.cellSize]),
  ]);
  return H.hex();
}
function terrainRefineKeys(jobs) {
  const sig = terrainRefineSceneSig();
  return jobs.map(([mesh, opts]) => {
    mesh.updateMatrixWorld(true);
    const g = mesh.geometry, H = makeValueHasher();
    H.val([sig, opts, mesh.matrixWorld.elements, g.attributes.position.array, g.attributes.uv?.array || null, g.index?.array || null]);
    return H.hex();
  });
}
// 같은 꼭짓점(속성 값이 전부 같은 것)을 한 번만 담아 크기를 줄인다 — 삼각형마다 꼭짓점 3개를 따로 담으면 수십 MB가 된다
function packVertexAttrs(arrays, sizes) {
  const n = arrays[0].length / sizes[0], K = sizes.reduce((a, b) => a + b, 0);
  const us = arrays.map((a) => new Uint32Array(a.buffer, a.byteOffset, a.length));
  let cap = 1; while (cap < n * 2) cap <<= 1;
  const mask = cap - 1, table = new Int32Array(cap).fill(-1);
  const verts = new Float32Array(n * K), vu = new Uint32Array(verts.buffer), idx = new Uint32Array(n), tmp = new Uint32Array(K);
  let m = 0;
  for (let i = 0; i < n; i++) {
    let t = 0, h = 0x811c9dc5 | 0;
    for (let a = 0; a < us.length; a++) { const sz = sizes[a], u = us[a], o = i * sz; for (let c = 0; c < sz; c++) { const x = u[o + c]; tmp[t++] = x; h = Math.imul(h ^ x, 0x01000193); } }
    h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12;
    let sl = h & mask;
    for (;;) {
      const j = table[sl];
      if (j < 0) { table[sl] = m; vu.set(tmp, m * K); idx[i] = m++; break; }
      let same = true; const o = j * K;
      for (let c = 0; c < K; c++) if (vu[o + c] !== tmp[c]) { same = false; break; }
      if (same) { idx[i] = j; break; }
      sl = (sl + 1) & mask;
    }
  }
  return { v: verts.slice(0, m * K), idx: m <= 65536 ? new Uint16Array(idx) : idx, sizes: sizes.slice() };
}
function unpackVertexAttrs({ v, idx, sizes }) {
  const n = idx.length, K = sizes.reduce((a, b) => a + b, 0);
  const out = sizes.map((sz) => new Float32Array(n * sz));
  for (let i = 0; i < n; i++) {
    let o = idx[i] * K;
    for (let a = 0; a < sizes.length; a++) { const sz = sizes[a], arr = out[a], d = i * sz; for (let c = 0; c < sz; c++) arr[d + c] = v[o++]; }
  }
  return out;
}
function unpackTerrainGeometry(e) { const [pos, uv] = unpackVertexAttrs(e); return { pos, uv }; }
async function terrainCacheGet(keys) {
  const hits = new Map();
  const db = await terrainCacheDb();
  if (!db) return hits;
  await new Promise((resolve) => {
    try {
      const tx = db.transaction(TERRAIN_CACHE_STORE, "readonly"), st = tx.objectStore(TERRAIN_CACHE_STORE);
      keys.forEach((k) => {
        const r = st.get(k);
        r.onsuccess = () => { const e = r.result; if (e && e.v instanceof Float32Array && e.idx && Array.isArray(e.sizes) && e.idx.length % 3 === 0) hits.set(k, e); };
      });
      tx.oncomplete = tx.onerror = tx.onabort = () => resolve();
    } catch (err) { resolve(); }
  });
  return hits;
}
// 새로 계산한 결과를 저장하고, 이번 불러오기에서 쓰지 않은 옛 결과는 지운다 — 지형 다듬기·지형 붙이기 결과를 모아 두었다가
// 불러오기가 끝난 뒤 한가할 때 한 번에 쓴다
const terrainCacheSession = { keys: new Set(), fresh: new Map(), timer: 0 };
function terrainCacheSave(keys, fresh) {
  keys.forEach((k) => terrainCacheSession.keys.add(k));
  fresh.forEach((r, k) => terrainCacheSession.fresh.set(k, r));
  clearTimeout(terrainCacheSession.timer);
  terrainCacheSession.timer = setTimeout(async () => {
    const { keys: keep, fresh: todo } = terrainCacheSession;
    if (!todo.size) return;
    terrainCacheSession.fresh = new Map();
    const db = await terrainCacheDb();
    if (!db) return;
    try {
      // 한 번에 다 묶으면 게임 중에 잠깐 멈칫한다 — 조금씩 나눠 묶는다
      const packed = [];
      let t0 = performance.now();
      for (const [k, r] of todo) {
        const e = r.names ? packVertexAttrs(r.arrays, r.sizes) : packVertexAttrs([r.pos, r.uv], [3, 2]);
        if (r.names) { e.names = r.names; e.hadNormal = r.hadNormal; }
        packed.push([k, e]);
        if (performance.now() - t0 > 12) { await new Promise((res) => setTimeout(res, 30)); t0 = performance.now(); }
      }
      const tx = db.transaction(TERRAIN_CACHE_STORE, "readwrite"), st = tx.objectStore(TERRAIN_CACHE_STORE);
      const kr = st.getAllKeys();
      kr.onsuccess = () => kr.result.forEach((k) => { if (!keep.has(k)) st.delete(k); });
      packed.forEach(([k, e]) => st.put(e, k));
      tx.oncomplete = () => console.info(`[지형] 지형 계산 결과 ${packed.length}개 저장(다음 접속부터 바로 씀)`);
      tx.onabort = () => console.warn("[지형] 지형 계산 결과 저장 못 함(브라우저 저장 공간 부족 등) — 다음에도 새로 계산한다", tx.error);
    } catch (err) { console.warn("[지형] 지형 계산 결과 저장 실패", err); }
  }, 5000);
}
// 적응형 분할은 이웃 삼각형을 다르게 쪼갠다 — 한쪽만 변 가운데에 꼭짓점이 생기면(T자 이음매) 그 점은 제 구역 높이
// (예: 강바닥)를 갖지만 옆 삼각형의 변은 양 끝을 곧게 이어 수 m 틈이 벌어지고 하늘이 하얀 톱니로 비친다
// (2026-12-07, 먼 하천 경계 삼각형이 6~16m라 특히 컸다). 변 가운데(재귀로 1/4·1/8 …)에 다른 삼각형의 꼭짓점이
// 있으면 그 점들을 넣어 삼각형을 다시 쪼갠다. 꼭짓점 높이 캐시(yCache)에 있는 좌표 = 잎 삼각형의 꼭짓점이라
// 따로 집합을 만들 필요가 없다. 옹벽 경계에서 일부러 낮춘 삼각형(outLow)은 끼운 점도 같은 낮은 높이로 둔다.
function fixTerrainTJunctions(outP, outUV, outLow, yCache) {
  const T = outP.length / 9;
  let fixed = 0;
  const V = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], U = [[0, 0], [0, 0], [0, 0]];
  const hang = (P, Q, Pu, Qu, lowY, pts, uvs, depth) => {
    const mx = (P[0] + Q[0]) / 2, mz = (P[2] + Q[2]) / 2;
    const y = yCache.peek(mx, mz);
    if (y === undefined) return;
    const M = [mx, lowY !== null ? lowY : y, mz], Mu = [(Pu[0] + Qu[0]) / 2, (Pu[1] + Qu[1]) / 2];
    if (depth < 10) hang(P, M, Pu, Mu, lowY, pts, uvs, depth + 1);
    pts.push(M); uvs.push(Mu);
    if (depth < 10) hang(M, Q, Mu, Qu, lowY, pts, uvs, depth + 1);
  };
  const put = (slot, a, b, c, ua, ub, uc) => {
    if (slot >= 0) {
      const o = slot * 9, u = slot * 6;
      outP[o] = a[0]; outP[o + 1] = a[1]; outP[o + 2] = a[2]; outP[o + 3] = b[0]; outP[o + 4] = b[1]; outP[o + 5] = b[2];
      outP[o + 6] = c[0]; outP[o + 7] = c[1]; outP[o + 8] = c[2];
      outUV[u] = ua[0]; outUV[u + 1] = ua[1]; outUV[u + 2] = ub[0]; outUV[u + 3] = ub[1]; outUV[u + 4] = uc[0]; outUV[u + 5] = uc[1];
    } else {
      outP.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
      outUV.push(ua[0], ua[1], ub[0], ub[1], uc[0], uc[1]);
    }
  };
  for (let t = 0; t < T; t++) {
    const o = t * 9, u = t * 6;
    // 대부분은 변 가운데 세 점이 다 비어 있다 — 배열을 만들기 전에 먼저 거른다
    if (yCache.peek((outP[o] + outP[o + 3]) / 2, (outP[o + 2] + outP[o + 5]) / 2) === undefined
      && yCache.peek((outP[o + 3] + outP[o + 6]) / 2, (outP[o + 5] + outP[o + 8]) / 2) === undefined
      && yCache.peek((outP[o + 6] + outP[o]) / 2, (outP[o + 8] + outP[o + 2]) / 2) === undefined) continue;
    for (let k = 0; k < 3; k++) {
      V[k] = [outP[o + k * 3], outP[o + k * 3 + 1], outP[o + k * 3 + 2]];
      U[k] = [outUV[u + k * 2], outUV[u + k * 2 + 1]];
    }
    const lowY = outLow[t] ? V[0][1] : null;
    const edgePts = [], edgeUvs = [];
    let nonEmpty = 0, which = -1;
    for (let k = 0; k < 3; k++) {
      const pts = [], uvs = [];
      hang(V[k], V[(k + 1) % 3], U[k], U[(k + 1) % 3], lowY, pts, uvs, 0);
      edgePts.push(pts); edgeUvs.push(uvs);
      if (pts.length) { nonEmpty++; which = k; }
    }
    if (!nonEmpty) continue;
    fixed++;
    let slot = t;
    if (nonEmpty === 1) {
      // 한 변에만 끼인 점: 맞은편 꼭짓점에서 부채꼴로(감기 방향 유지)
      const X = which, Y = (which + 1) % 3, Z = (which + 2) % 3;
      const ring = [V[X], ...edgePts[X], V[Y]], ringU = [U[X], ...edgeUvs[X], U[Y]];
      for (let i = 0; i + 1 < ring.length; i++) { put(slot, ring[i], ring[i + 1], V[Z], ringU[i], ringU[i + 1], U[Z]); slot = -1; }
    } else {
      // 여러 변: 무게중심에서 부채꼴로
      const ring = [], ringU = [];
      for (let k = 0; k < 3; k++) { ring.push(V[k], ...edgePts[k]); ringU.push(U[k], ...edgeUvs[k]); }
      const G = [(V[0][0] + V[1][0] + V[2][0]) / 3, (V[0][1] + V[1][1] + V[2][1]) / 3, (V[0][2] + V[1][2] + V[2][2]) / 3];
      const Gu = [(U[0][0] + U[1][0] + U[2][0]) / 3, (U[0][1] + U[1][1] + U[2][1]) / 3];
      for (let i = 0; i < ring.length; i++) {
        const j = (i + 1) % ring.length;
        put(slot, G, ring[i], ring[j], Gu, ringU[i], ringU[j]); slot = -1;
      }
    }
  }
  return fixed;
}
// 금북초 옹벽 벽화 공통: 거친 사각 돌블록 음영 바탕을 캔버스 위에 얹는다
function overlayRetainingStoneRelief(ctx, W, H, cols, rows, alpha) {
  ctx.save();
  const bw = W / cols, bh = H / rows;
  for (let r = 0; r < rows; r++) {
    const off = (r % 2) * (bw * 0.48);
    for (let c = -1; c <= cols; c++) {
      const jitter = ((r * 37 + c * 73) & 15) / 15;
      const x = c * bw + off + (jitter - 0.5) * 4;
      const y = r * bh;
      const w = bw - 2, h = bh - 2;
      ctx.strokeStyle = `rgba(38,44,48,${alpha})`;
      ctx.lineWidth = 2.2;
      ctx.strokeRect(x + 1, y + 1, w, h);
      // 윗면·좌측 미세 하이라이트 + 아랫면 미세 그림자
      ctx.fillStyle = `rgba(255,255,255,${alpha * 0.45})`;
      ctx.fillRect(x + 3, y + 2, w - 6, 3);
      ctx.fillStyle = `rgba(25,30,35,${alpha * 0.45})`;
      ctx.fillRect(x + 3, y + h - 4, w - 6, 3);
      // 돌결 얼룩
      if ((r * 13 + c * 29) % 5 === 0) {
        ctx.fillStyle = `rgba(30,36,40,${alpha * 0.28})`;
        ctx.fillRect(x + 5, y + 5, w * 0.45, h * 0.45);
      }
    }
  }
  ctx.restore();
}

// 금북초 경사로 서쪽(좌측) 옹벽 벽화 (아래→교문 방향, 거리뷰 참고: 연두·노랑·흰색 사선 패널,
// 나무·재주넘기 아이들·"소중한 나, 소중한 너, 함께 가는 우리"·연필 로켓·"서울금북초등학교")
// 교문 쪽으로 갈수록 벽 높이가 낮아지는 사다리꼴 형태에 맞춰 모든 글씨·인물·로켓이 초록 보행로 위에 온전히 보이도록 배치한다.
function createGeumbukLeftMuralTexture() {
  const W = 2048, H = 512;
  const cv = document.createElement("canvas");
  cv.width = W; cv.height = H;
  const ctx = cv.getContext("2d");

  // 초록 보행로 경사선(u=0..1, 5.2m 기준 캔버스 Y): 이 선 위쪽이 실제 화면에 온전히 보이는 영역
  const floorY = (u) => {
    // u=0(z=104): 512, u=0.14(z=96): 512, u=0.54(z=74): 345, u=1.0(z=48): 0
    if (u <= 0.28) return H;
    return Math.max(0, Math.min(H, H * (1 - (u - 0.28) / 0.72)));
  };

  // 1. 배경: 상단 연두 돌벽 + 초록 보행로 경사선을 따라 흐르는 노란 하단 띠
  ctx.fillStyle = "#B6D645";
  ctx.fillRect(0, 0, W, H);
  ctx.beginPath();
  ctx.moveTo(0, H);
  ctx.lineTo(0, 260);
  ctx.lineTo(W * 0.28, 260);
  ctx.lineTo(W * 0.96, 10);
  ctx.lineTo(W, 0);
  ctx.lineTo(W, H);
  ctx.closePath();
  ctx.fillStyle = "#F0CE4D";
  ctx.fill();

  // 상단 밝은 연두 띠(벽돌 담장 바로 아래)
  ctx.fillStyle = "#C3DF56";
  ctx.fillRect(0, 0, W, 24);

  const poly = (pts, fill) => {
    ctx.beginPath();
    pts.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.closePath();
    ctx.fillStyle = fill;
    ctx.fill();
  };
  // 흰색 사선 패널들 (경사선 위쪽에 자연스럽게 걸치게 배치)
  poly([[175, 160], [320, 140], [295, 495], [140, 495]], "#F2F4F2");
  poly([[350, 45], [565, 22], [625, 430], [390, 475]], "#F3F5F3");
  poly([[815, 22], [1035, 22], [1110, 390], [860, 415]], "#F3F5F3");
  poly([[1055, 28], [1285, 28], [1345, 305], [1115, 335]], "#F2F4F2");

  // 2. 좌측 끝 나무 (초록 잎 + 갈색 줄기, u~0.03..0.11)
  ctx.fillStyle = "#6F4334";
  ctx.beginPath();
  ctx.moveTo(82, 485); ctx.lineTo(104, 220); ctx.lineTo(130, 220); ctx.lineTo(138, 485);
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = "#6E9A54";
  ctx.beginPath();
  ctx.moveTo(42, 255); ctx.lineTo(36, 55); ctx.lineTo(195, 50); ctx.lineTo(185, 238); ctx.lineTo(136, 280);
  ctx.closePath(); ctx.fill();
  ctx.strokeStyle = "#3E5C2F"; ctx.lineWidth = 4; ctx.stroke();

  // 3. 작은 청회색 거꾸로 매달린 아이 (u~0.12)
  ctx.strokeStyle = "#36455E"; ctx.fillStyle = "#5B6E8C"; ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.arc(240, 315, 17, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#F5D7B2";
  ctx.beginPath(); ctx.arc(240, 315, 10, 0, Math.PI * 2); ctx.fill();
  ctx.strokeStyle = "#5B6E8C"; ctx.lineWidth = 16; ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(240, 200); ctx.lineTo(240, 290);
  ctx.moveTo(240, 332); ctx.quadraticCurveTo(222, 400, 200, 376);
  ctx.moveTo(240, 332); ctx.quadraticCurveTo(262, 400, 278, 372);
  ctx.stroke();

  // 4. 물구나무·재주넘기 황토색 아이 (u~0.18..0.28)
  ctx.save();
  ctx.strokeStyle = "#5C4722"; ctx.fillStyle = "#C69F4E"; ctx.lineWidth = 22; ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(495, 55); ctx.quadraticCurveTo(470, 140, 476, 230);
  ctx.moveTo(470, 215); ctx.lineTo(382, 250);
  ctx.moveTo(480, 244); ctx.lineTo(532, 315); ctx.lineTo(510, 368);
  ctx.moveTo(470, 252); ctx.lineTo(438, 385);
  ctx.stroke();
  ctx.strokeStyle = "#C69F4E"; ctx.lineWidth = 16;
  ctx.stroke();
  ctx.fillStyle = "#E6C78A"; ctx.strokeStyle = "#4A3A1E"; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.arc(485, 326, 25, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#3E2F1C";
  ctx.beginPath(); ctx.arc(477, 322, 3.2, 0, Math.PI * 2); ctx.arc(493, 322, 3.2, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  // 5. "소중한 나, 소중한 너," + "함께 가는 우리" (u~0.28..0.41 — 전체가 경사선보다 훨씬 위에 온전히 노출)
  ctx.save();
  ctx.fillStyle = "#FFFFFF"; ctx.strokeStyle = "#D4D8DC"; ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.roundRect(576, 82, 224, 48, 24);
  ctx.fill(); ctx.stroke();
  ctx.font = "bold 21px sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle";
  ctx.fillStyle = "#7E4B8A"; ctx.fillText("소중한 나,", 638, 107);
  ctx.fillStyle = "#D65047"; ctx.fillText("소중한 너,", 738, 107);
  // "함께 가는 우리" (윗줄 y=190, 아랫줄 "우리" y=268 — 바닥 y_floor(0.41)~425 대비 충분한 여유)
  ctx.font = "900 48px sans-serif";
  ctx.lineWidth = 9; ctx.strokeStyle = "#D87A2A"; ctx.fillStyle = "#2E6FB3";
  ctx.strokeText("함께 가는", 682, 190); ctx.fillText("함께 가는", 682, 190);
  ctx.font = "900 60px sans-serif";
  ctx.strokeText("우리", 718, 268); ctx.fillText("우리", 718, 268);
  ctx.restore();

  // 6. 자주·빨강 활기찬 아이 (u~0.42..0.51)
  ctx.save();
  ctx.strokeStyle = "#9C2E3F"; ctx.lineWidth = 19; ctx.lineCap = "round"; ctx.lineJoin = "round";
  ctx.beginPath();
  ctx.moveTo(910, 145); ctx.lineTo(955, 225);
  ctx.moveTo(920, 152); ctx.lineTo(1018, 108);
  ctx.moveTo(910, 155); ctx.quadraticCurveTo(850, 172, 872, 130); ctx.lineTo(902, 134);
  ctx.moveTo(954, 225); ctx.lineTo(888, 326);
  ctx.moveTo(958, 225); ctx.lineTo(1025, 318);
  ctx.stroke();
  ctx.fillStyle = "#F4D6B2"; ctx.strokeStyle = "#3E2E2E"; ctx.lineWidth = 3.5;
  ctx.beginPath(); ctx.arc(935, 112, 20, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#2C3540";
  ctx.beginPath(); ctx.ellipse(924, 86, 12, 20, -0.35, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  // 7. 청회색 앉아 손 흔드는 아이 (u~0.52)
  ctx.save();
  ctx.fillStyle = "#6C8D96"; ctx.strokeStyle = "#324950"; ctx.lineWidth = 3.5;
  ctx.beginPath(); ctx.ellipse(1078, 268, 24, 34, 0.1, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(1076, 238); ctx.lineTo(1092, 92); ctx.lineWidth = 9; ctx.strokeStyle = "#6C8D96"; ctx.stroke();
  ctx.fillStyle = "#F3D7B6"; ctx.lineWidth = 3; ctx.strokeStyle = "#324950";
  ctx.beginPath(); ctx.arc(1080, 226, 14, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();

  // 8. 노랑-빨강 줄무늬 큰 대자(★) 점프 아이 (u~0.55..0.63)
  ctx.save();
  const drawLimb = (x1, y1, x2, y2) => {
    ctx.strokeStyle = "#5C4326"; ctx.lineWidth = 22; ctx.lineCap = "round";
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
    ctx.strokeStyle = "#E4BC63"; ctx.lineWidth = 16;
    ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke();
  };
  drawLimb(1188, 178, 1146, 72);
  drawLimb(1188, 178, 1126, 278);
  drawLimb(1188, 178, 1254, 165);
  drawLimb(1254, 165, 1300, 96);
  drawLimb(1254, 165, 1290, 248);
  ctx.fillStyle = "#C63F3A";
  ctx.beginPath(); ctx.ellipse(1142, 66, 18, 9, -0.5, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.ellipse(1120, 284, 19, 9, 0.4, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#E8C388"; ctx.strokeStyle = "#4A3A20"; ctx.lineWidth = 3.5;
  ctx.beginPath(); ctx.arc(1272, 160, 20, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();

  // 9. 구름 + 삐죽머리 웃는 아이 + 노란 연필 로켓 (u~0.64..0.84 — 경사선 위쪽 가시 영역에 꼭 맞게 배치)
  ctx.save();
  // 하얀 뭉게구름 꼬리(왼쪽 아래→오른쪽 위 로켓으로)
  ctx.fillStyle = "#F5F7F5"; ctx.strokeStyle = "#445258"; ctx.lineWidth = 4;
  const cloudCircles = [[1378, 160, 58], [1438, 168, 48], [1490, 162, 36], [1532, 148, 26]];
  ctx.beginPath();
  cloudCircles.forEach(([cx, cy, r]) => { ctx.moveTo(cx + r, cy); ctx.arc(cx, cy, r, 0, Math.PI * 2); });
  ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#F5F7F5";
  ctx.beginPath();
  cloudCircles.forEach(([cx, cy, r]) => { ctx.moveTo(cx + r - 3, cy); ctx.arc(cx, cy, r - 3, 0, Math.PI * 2); });
  ctx.fill();

  // 구름 속 삐죽머리 아이 (분홍 티 + 노란 치마 + 초록 장갑)
  ctx.fillStyle = "#E88B8C"; ctx.strokeStyle = "#4A3832"; ctx.lineWidth = 3.5;
  ctx.beginPath(); ctx.roundRect(1386, 134, 42, 34, 6); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#F0CA44";
  ctx.beginPath(); ctx.moveTo(1394, 166); ctx.lineTo(1446, 160); ctx.lineTo(1454, 206); ctx.lineTo(1402, 210); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#F2CA99";
  ctx.beginPath(); ctx.arc(1374, 150, 22, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#22252A";
  ctx.beginPath();
  ctx.moveTo(1356, 136); ctx.lineTo(1328, 122); ctx.lineTo(1350, 144);
  ctx.lineTo(1322, 146); ctx.lineTo(1348, 154);
  ctx.lineTo(1326, 166); ctx.lineTo(1354, 164); ctx.lineTo(1358, 174);
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = "#5B8752";
  ctx.beginPath(); ctx.arc(1404, 108, 11, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.arc(1366, 194, 11, 0, Math.PI * 2); ctx.fill(); ctx.stroke();

  // 노란 연필 로켓 (대각선 위를 향해 발사 — u~0.76..0.84, y=82..145로 경사선 위 완전 노출)
  ctx.translate(1612, 120);
  ctx.rotate(-0.34);
  ctx.fillStyle = "#D44234"; ctx.strokeStyle = "#6B1E18"; ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.moveTo(-48, 0); ctx.lineTo(-72, -14); ctx.lineTo(-64, 0); ctx.lineTo(-74, 14); ctx.closePath();
  ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#F3D34B"; ctx.strokeStyle = "#4A3E1C"; ctx.lineWidth = 3.5;
  ctx.fillRect(-48, -18, 82, 36); ctx.strokeRect(-48, -18, 82, 36);
  ctx.fillStyle = "#F4ECE0";
  ctx.beginPath(); ctx.moveTo(34, -18); ctx.lineTo(66, 0); ctx.lineTo(34, 18); ctx.closePath(); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#2E3338";
  ctx.beginPath(); ctx.moveTo(54, -7); ctx.lineTo(66, 0); ctx.lineTo(54, 7); ctx.closePath(); ctx.fill();
  ctx.fillStyle = "#FFFFFF";
  ctx.fillRect(-14, -9, 24, 18); ctx.strokeRect(-14, -9, 24, 18);
  ctx.fillStyle = "#F5CCA0";
  ctx.beginPath(); ctx.arc(-2, 1, 7, 0, Math.PI * 2); ctx.fill();
  ctx.restore();

  // 10. 상단 "▲ 서울금북초등학교" 교표·간판 + 책 위 어린이들 (u~0.68..0.87, y=22..68 — 교문 앞 완전 노출!)
  ctx.save();
  ctx.fillStyle = "#23783B"; ctx.strokeStyle = "#FFFFFF"; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(1446, 26); ctx.lineTo(1466, 62); ctx.lineTo(1426, 62); ctx.closePath();
  ctx.stroke(); ctx.fill();
  ctx.font = "900 38px sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle";
  ctx.lineWidth = 7; ctx.strokeStyle = "#FFFFFF"; ctx.fillStyle = "#2B6B38";
  ctx.strokeText("서울금북초등학교", 1476, 48);
  ctx.fillText("서울금북초등학교", 1476, 48);
  // 책 위 두 아이 실루엣 (간판 우측)
  ctx.fillStyle = "#4E78A8"; ctx.fillRect(1774, 74, 48, 11);
  ctx.fillStyle = "#E8B97E";
  ctx.beginPath(); ctx.arc(1788, 40, 10, 0, Math.PI * 2); ctx.arc(1810, 42, 10, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#D4646E"; ctx.fillRect(1780, 50, 15, 24);
  ctx.fillStyle = "#4E68A6"; ctx.fillRect(1802, 52, 15, 22);
  ctx.restore();

  // 11. 전체 위에 거친 돌블록 질감 오버레이
  overlayRetainingStoneRelief(ctx, W, H, 54, 14, 0.24);

  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.ClampToEdgeWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.anisotropy = 8;
  return tex;
}

// 금북초 경사로 아래 동쪽 옹벽 + 남동측 옹벽 벽화 (거리뷰 참고: 하단 파스텔 핑크 돌벽 +
// 중앙 물결 파랑 띠 + 상단 하늘색 돌벽 위 풀숲·꽃수레 소녀·잠자리채 아이·풀숲 뒤 아이들·개구리·하얀 배·구름·나비·잠자리)
function createGeumbukEastMuralTexture() {
  const W = 2048, H = 512;
  const cv = document.createElement("canvas");
  cv.width = W; cv.height = H;
  const ctx = cv.getContext("2d");

  const waveY = (x) => 266 + Math.sin((x / W) * Math.PI * 4) * 14 + Math.cos((x / W) * Math.PI * 2) * 8;

  // 1. 상단 하늘색 돌벽 + 하단 파스텔 분홍 돌벽
  ctx.fillStyle = "#6CA0C6";
  ctx.fillRect(0, 0, W, H);

  ctx.beginPath();
  ctx.moveTo(0, H);
  for (let x = 0; x <= W; x += 32) ctx.lineTo(x, waveY(x) + 22);
  ctx.lineTo(W, H);
  ctx.closePath();
  ctx.fillStyle = "#E3A6B8";
  ctx.fill();

  // 2. 전체 돌블록 음영 먼저 깔고(파스텔 핑크·하늘 돌벽 질감), 그 위에 부조형 장식물 올리기
  overlayRetainingStoneRelief(ctx, W, H, 56, 14, 0.28);

  // 3. 중앙 물결 파란 리본 띠
  ctx.beginPath();
  for (let x = 0; x <= W; x += 24) {
    const y = waveY(x);
    if (x === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }
  for (let x = W; x >= 0; x -= 24) ctx.lineTo(x, waveY(x) + 34);
  ctx.closePath();
  ctx.fillStyle = "#4DA8E6";
  ctx.fill();
  ctx.strokeStyle = "rgba(30,75,110,0.35)"; ctx.lineWidth = 3; ctx.stroke();

  // 4. 하늘 위 흰 뭉게구름
  const drawCloud = (cx, cy, sc) => {
    ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc);
    ctx.fillStyle = "#F4F6F7"; ctx.strokeStyle = "rgba(60,75,90,0.35)"; ctx.lineWidth = 2.5;
    ctx.beginPath();
    ctx.arc(-28, 4, 18, 0, Math.PI * 2); ctx.arc(-8, -8, 22, 0, Math.PI * 2);
    ctx.arc(16, -4, 20, 0, Math.PI * 2); ctx.arc(32, 6, 15, 0, Math.PI * 2);
    ctx.fill(); ctx.stroke();
    ctx.restore();
  };
  drawCloud(310, 125, 1.0);
  drawCloud(1020, 96, 1.25);
  drawCloud(1640, 112, 1.15);

  // 5. 잠자리채 든 아이 + 갈색 강아지 (u~0.14)
  ctx.save();
  ctx.fillStyle = "#F3D3B3"; ctx.strokeStyle = "#4D3B2B"; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(215, 152, 22, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#EAECEF"; ctx.fillRect(202, 174, 28, 40); ctx.strokeRect(202, 174, 28, 40);
  ctx.fillStyle = "#6C7C8C"; ctx.fillRect(202, 214, 28, 26);
  // 잠자리채
  ctx.strokeStyle = "#8C5A3C"; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(230, 188); ctx.lineTo(318, 134); ctx.stroke();
  ctx.fillStyle = "#F5F7F8"; ctx.strokeStyle = "#88949E"; ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.ellipse(336, 126, 26, 13, -0.3, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  // 강아지
  ctx.fillStyle = "#C99A72"; ctx.strokeStyle = "#5A3D28"; ctx.lineWidth = 2.5;
  ctx.beginPath(); ctx.ellipse(398, 232, 22, 13, 0, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.beginPath(); ctx.arc(418, 224, 11, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.restore();

  // 6. 노란 원피스·빨간 장화 소녀 + 꽃 가득 나무 수레 (u~0.26)
  ctx.save();
  ctx.fillStyle = "#6A4632";
  ctx.beginPath(); ctx.arc(512, 158, 26, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#F6D5B4"; ctx.strokeStyle = "#5A3F2B"; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(516, 166, 22, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  // 노란 원피스
  ctx.fillStyle = "#F0CF4A";
  ctx.beginPath(); ctx.moveTo(506, 188); ctx.lineTo(528, 188); ctx.lineTo(542, 240); ctx.lineTo(494, 240); ctx.closePath();
  ctx.fill(); ctx.stroke();
  // 빨간 장화
  ctx.fillStyle = "#D4403A";
  ctx.fillRect(496, 240, 14, 22); ctx.fillRect(524, 240, 14, 22);
  // 꽃수레
  ctx.strokeStyle = "#7A5034"; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(534, 210); ctx.lineTo(582, 230); ctx.stroke();
  ctx.fillStyle = "#B88456"; ctx.fillRect(578, 214, 52, 34); ctx.strokeRect(578, 214, 52, 34);
  ctx.fillStyle = "#7A5034";
  ctx.beginPath(); ctx.arc(590, 250, 9, 0, Math.PI * 2); ctx.arc(620, 250, 9, 0, Math.PI * 2); ctx.fill();
  // 수레 위 빨강·주황 꽃들
  [[588, 206, "#E34B4B"], [604, 198, "#F28A30"], [618, 207, "#E85B78"], [598, 212, "#F2C94C"]].forEach(([fx, fy, col]) => {
    ctx.fillStyle = col; ctx.beginPath(); ctx.arc(fx, fy, 9, 0, Math.PI * 2); ctx.fill();
  });
  ctx.restore();

  // 7. 초록 풀숲 + 풀숲 뒤 빼꼼 두 아이 (u~0.36..0.68)
  const drawGrassPatch = (x0, x1, maxH) => {
    const grad = ctx.createLinearGradient(0, 260 - maxH, 0, 272);
    grad.addColorStop(0, "#A9C846"); grad.addColorStop(1, "#4E8B45");
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.moveTo(x0, waveY(x0) + 6);
    const steps = Math.max(8, Math.round((x1 - x0) / 14));
    for (let i = 0; i <= steps; i++) {
      const t = i / steps;
      const x = x0 + (x1 - x0) * t;
      const h = (0.35 + 0.65 * Math.sin(t * Math.PI)) * maxH * (0.65 + 0.35 * ((i * 37) % 10) / 10);
      ctx.lineTo(x, waveY(x) - h);
      if (i < steps) ctx.lineTo(x + (x1 - x0) / (steps * 2), waveY(x) - h * 0.48);
    }
    ctx.lineTo(x1, waveY(x1) + 6);
    ctx.closePath(); ctx.fill();
  };
  // 두 아이 얼굴 (풀숲 뒤)
  ctx.save();
  [[742, 192, "#3C3E44"], [802, 196, "#3C3E44"]].forEach(([cx, cy, hair]) => {
    ctx.fillStyle = hair; ctx.beginPath(); ctx.arc(cx, cy - 6, 26, Math.PI, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#F6D8BA"; ctx.strokeStyle = "#5B4A3A"; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(cx, cy, 25, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
    ctx.fillStyle = "#F0F2F4"; ctx.fillRect(cx - 22, cy + 24, 44, 34);
  });
  ctx.restore();
  drawGrassPatch(715, 975, 92);
  drawGrassPatch(1025, 1345, 108);

  // 8. 개구리에게 손 내미는 아이 + 하얀 배 탄 아이 (u~0.72..0.95)
  ctx.save();
  // 왼쪽 아이 (회색 모자/머리 + 흰 상의 + 청바지)
  ctx.fillStyle = "#708496"; ctx.beginPath(); ctx.arc(1515, 178, 28, Math.PI * 0.7, Math.PI * 2.1); ctx.fill();
  ctx.fillStyle = "#F5D2B2"; ctx.strokeStyle = "#5A4434"; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(1524, 186, 25, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#E8ECEF";
  ctx.beginPath(); ctx.moveTo(1502, 212); ctx.lineTo(1572, 224); ctx.lineTo(1560, 258); ctx.lineTo(1485, 250); ctx.closePath();
  ctx.fill(); ctx.stroke();
  // 초록 개구리
  ctx.fillStyle = "#629E48"; ctx.beginPath(); ctx.ellipse(1596, 248, 16, 11, 0, 0, Math.PI * 2); ctx.fill();
  // 오른쪽 하얀 배 탄 아이
  ctx.fillStyle = "#F5D2B2"; ctx.strokeStyle = "#5A4434"; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.arc(1692, 188, 24, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
  ctx.fillStyle = "#F0F3F5"; ctx.strokeStyle = "#607080"; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(1642, 214); ctx.lineTo(1742, 214); ctx.lineTo(1724, 260); ctx.lineTo(1660, 260); ctx.closePath();
  ctx.fill(); ctx.stroke();
  ctx.restore();
  drawGrassPatch(1735, 1965, 68);

  // 9. 나비·잠자리·작은 꽃 장식
  const drawButterfly = (x, y, col, sc = 1) => {
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc);
    ctx.fillStyle = col;
    ctx.beginPath(); ctx.ellipse(-7, -4, 9, 6, -0.4, 0, Math.PI * 2); ctx.ellipse(7, -4, 9, 6, 0.4, 0, Math.PI * 2);
    ctx.ellipse(-6, 5, 6, 5, 0.3, 0, Math.PI * 2); ctx.ellipse(6, 5, 6, 5, -0.3, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  };
  const drawDragonfly = (x, y, col, ang) => {
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    ctx.fillStyle = col;
    ctx.fillRect(-18, -2, 36, 4);
    ctx.beginPath(); ctx.ellipse(4, -9, 14, 4, -0.2, 0, Math.PI * 2); ctx.ellipse(4, 9, 14, 4, 0.2, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  };
  [[130, 185, "#F2B8B5"], [460, 145, "#F5CB64"], [665, 155, "#F2A59B"], [950, 150, "#F5CB64"],
   [1085, 138, "#E8A2AD"], [1180, 162, "#F5CB64"], [1365, 170, "#F2A59B"], [1585, 145, "#F5CB64"], [1845, 155, "#F2A59B"]
  ].forEach(([bx, by, bc]) => drawButterfly(bx, by, bc, 1.05));
  [[290, 165, "#E8A89A", -0.3], [885, 195, "#E8A89A", 0.2], [1265, 135, "#E8A89A", -0.25], [1425, 140, "#E8A89A", 0.3]].forEach(([dx, dy, dc, da]) => drawDragonfly(dx, dy, dc, da));

  // 작은 들꽃
  [[165, 222], [690, 232], [875, 210], [1005, 200], [1140, 196], [1290, 228], [1415, 245], [1815, 225]].forEach(([fx, fy]) => {
    ctx.fillStyle = "#EA7E6E";
    for (let p = 0; p < 5; p++) {
      const a = (p / 5) * Math.PI * 2;
      ctx.beginPath(); ctx.arc(fx + Math.cos(a) * 6, fy + Math.sin(a) * 6, 4.5, 0, Math.PI * 2); ctx.fill();
    }
    ctx.fillStyle = "#F5D756"; ctx.beginPath(); ctx.arc(fx, fy, 3.5, 0, Math.PI * 2); ctx.fill();
  });

  // 10. 하단 핑크 벽 위 초록 어린이 보호구역 안내판 소품
  ctx.fillStyle = "#5AA84F"; ctx.fillRect(145, 315, 92, 54);
  ctx.fillStyle = "#F4F7F4"; ctx.fillRect(151, 321, 80, 32);

  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.ClampToEdgeWrapping;
  tex.anisotropy = 8;
  return tex;
}

// 하천 옹벽 자연석 쌓기 텍스처(청계천·한강 둔치처럼 크기가 제각각인 화강석을 엇갈려 쌓은 벽). 1장 = 가로·세로 4m.
let riverStoneWallTexCache = null;
function riverStoneWallTexture() {
  if (riverStoneWallTexCache) return riverStoneWallTexCache;
  const c = document.createElement("canvas");
  c.width = c.height = 512;
  const g = c.getContext("2d");
  let seed = 4242;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  g.fillStyle = "#6f6a60"; // 줄눈(모르타르·그림자)
  g.fillRect(0, 0, 512, 512);
  // 줄마다 높이가 다른 돌을 가로로 채우고, 이음매는 위아래가 겹치지 않게 엇갈린다(타일 경계에서 이어지도록 줄 높이 합 = 512)
  const rows = [70, 58, 76, 62, 68, 54, 72, 52];
  let y = 0;
  rows.forEach((rh, ri) => {
    let x = -rnd() * 60;
    while (x < 512) {
      const w = 60 + rnd() * 90;
      const shade = 150 + rnd() * 50, warm = rnd() * 14;
      const drawStone = (ox) => {
        const x0 = x + ox + 3, y0 = y + 3, w0 = Math.min(w, 512 + 60 - x) - 6, h0 = rh - 6;
        const r = 6 + rnd() * 6;
        g.fillStyle = `rgb(${shade + warm | 0},${shade + warm * 0.6 | 0},${shade - 6 | 0})`;
        g.beginPath();
        g.moveTo(x0 + r, y0); g.lineTo(x0 + w0 - r, y0); g.quadraticCurveTo(x0 + w0, y0, x0 + w0, y0 + r);
        g.lineTo(x0 + w0, y0 + h0 - r); g.quadraticCurveTo(x0 + w0, y0 + h0, x0 + w0 - r, y0 + h0);
        g.lineTo(x0 + r, y0 + h0); g.quadraticCurveTo(x0, y0 + h0, x0, y0 + h0 - r);
        g.lineTo(x0, y0 + r); g.quadraticCurveTo(x0, y0, x0 + r, y0); g.fill();
        // 위쪽은 밝게, 아래쪽은 어둡게(볼록한 돌 느낌)
        const gr = g.createLinearGradient(0, y0, 0, y0 + h0);
        gr.addColorStop(0, "rgba(255,255,255,0.16)"); gr.addColorStop(0.5, "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,0.2)");
        g.fillStyle = gr; g.fill();
        // 돌 표면 얼룩
        for (let k = 0; k < 10; k++) {
          g.fillStyle = `rgba(${rnd() < 0.5 ? "60,58,50" : "235,232,220"},${0.06 + rnd() * 0.08})`;
          g.beginPath(); g.arc(x0 + rnd() * w0, y0 + rnd() * h0, 2 + rnd() * 6, 0, Math.PI * 2); g.fill();
        }
        // 줄눈 사이 이끼 점
        if (rnd() < 0.35) {
          g.fillStyle = `rgba(${70 + rnd() * 30 | 0},${100 + rnd() * 30 | 0},${50 + rnd() * 20 | 0},0.55)`;
          g.beginPath(); g.ellipse(x0 + rnd() * w0, y0 + h0, 6 + rnd() * 14, 3 + rnd() * 3, 0, 0, Math.PI * 2); g.fill();
        }
      };
      drawStone(0);
      if (x + w > 512) drawStone(-512); // 가로 이음매가 끊기지 않게 왼쪽에도 다시 그린다
      x += w;
    }
    y += rh;
    void ri;
  });
  // 빗물 자국(세로 줄무늬)
  for (let k = 0; k < 14; k++) {
    const sx = rnd() * 512, sw = 3 + rnd() * 10;
    const gr = g.createLinearGradient(0, 0, 0, 512);
    gr.addColorStop(0, "rgba(40,38,32,0.18)"); gr.addColorStop(1, "rgba(40,38,32,0)");
    g.fillStyle = gr; g.fillRect(sx, 0, sw, 200 + rnd() * 300);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 8;
  riverStoneWallTexCache = tex;
  return tex;
}
// 옹벽 위에서 늘어진 덩굴(담쟁이·개나리 줄기 느낌) 알파 텍스처
let riverVineTexCache = null;
function riverVineTexture() {
  if (riverVineTexCache) return riverVineTexCache;
  const c = document.createElement("canvas");
  c.width = 128; c.height = 256;
  const g = c.getContext("2d");
  let seed = 99;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let s = 0; s < 9; s++) {
    let x = 14 + rnd() * 100, yy = 0;
    const end = 90 + rnd() * 166;
    while (yy < end) {
      const taper = 1 - yy / end;
      const greens = ["#3f7d34", "#4f9140", "#2f6a2c", "#5ea24a", "#6aa83f"];
      for (let k = 0; k < 3; k++) {
        g.fillStyle = greens[(rnd() * greens.length) | 0];
        g.beginPath();
        g.ellipse(x + (rnd() - 0.5) * 16 * (0.5 + taper), yy + rnd() * 6, 3 + rnd() * 5 * (0.4 + taper), 2 + rnd() * 3, rnd() * Math.PI, 0, Math.PI * 2);
        g.fill();
      }
      x += (rnd() - 0.5) * 5;
      x = Math.max(6, Math.min(122, x));
      yy += 4 + rnd() * 4;
    }
  }
  // 위쪽은 빽빽하게 덮은 잎
  for (let k = 0; k < 120; k++) {
    g.fillStyle = ["#3f7d34", "#4f9140", "#2f6a2c", "#5ea24a"][k % 4];
    g.beginPath(); g.ellipse(rnd() * 128, rnd() * 26, 4 + rnd() * 5, 3 + rnd() * 3, rnd() * 3, 0, Math.PI * 2); g.fill();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  riverVineTexCache = tex;
  return tex;
}
let riverVineMatCache = null, riverDrainParts = null;
// 하천 옹벽 칸 하나의 덩굴·배수구를 인스턴스 메시로 만든다
function buildRiverWallDeco(cell) {
  const W = WORLD_SCALE;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), ps = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  if (cell.vines.length) {
    if (!riverVineMatCache) riverVineMatCache = new THREE.MeshStandardMaterial({ map: riverVineTexture(), alphaTest: 0.4, roughness: 0.85, side: THREE.DoubleSide });
    const geo = new THREE.PlaneGeometry(1, 1);
    geo.translate(0, -0.5, 0.0); // 위쪽 가장자리가 원점(벽 위에서 아래로 늘어짐)
    const inst = new THREE.InstancedMesh(geo, riverVineMatCache, cell.vines.length);
    const tint = new THREE.Color();
    cell.vines.forEach(([x, y, z, yaw, len, wid, r], i) => {
      q.setFromAxisAngle(up, yaw);
      ps.set(x, y + 0.15 * W, z); sc.set(wid, len + 0.15 * W, 1);
      inst.setMatrixAt(i, m4.compose(ps, q, sc));
      inst.setColorAt(i, tint.setHSL(0.25 + r * 0.08, 0.45, 0.55 + r * 0.2)); // 계절감: 연두~진초록
    });
    inst.instanceMatrix.needsUpdate = true;
    if (inst.instanceColor) inst.instanceColor.needsUpdate = true;
    inst.computeBoundingSphere();
    inst.userData.noConform = true; inst.userData.noTerrainTess = true; inst.userData.noCollide = true;
    inst.userData.riverDeco = "vine";
    scene.add(inst);
  }
  if (cell.drains.length) {
    if (!riverDrainParts) {
      const pipe = new THREE.CylinderGeometry(0.32 * W, 0.32 * W, 0.5 * W, 14, 1, true);
      pipe.rotateX(Math.PI / 2); pipe.translate(0, 0, 0.2 * W);
      const hole = new THREE.CircleGeometry(0.27 * W, 14); hole.translate(0, 0, 0.3 * W);
      const stain = new THREE.PlaneGeometry(0.75 * W, 1.6 * W); stain.translate(0, -0.95 * W, 0.012 * W);
      const stainTex = (() => {
        const c = document.createElement("canvas"); c.width = 32; c.height = 64;
        const g = c.getContext("2d");
        const gr = g.createLinearGradient(0, 0, 0, 64);
        gr.addColorStop(0, "rgba(40,45,30,0.65)"); gr.addColorStop(1, "rgba(40,45,30,0)");
        g.fillStyle = gr; g.beginPath(); g.ellipse(16, 0, 14, 64, 0, 0, Math.PI * 2); g.fill();
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
      })();
      riverDrainParts = [
        [pipe, new THREE.MeshStandardMaterial({ color: 0x8a8d8f, roughness: 0.5, metalness: 0.4, side: THREE.DoubleSide })],
        [hole, new THREE.MeshBasicMaterial({ color: 0x141414 })],
        [stain, new THREE.MeshBasicMaterial({ map: stainTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })],
      ];
    }
    for (const [geo, mat] of riverDrainParts) {
      const inst = new THREE.InstancedMesh(geo, mat, cell.drains.length);
      cell.drains.forEach(([x, y, z, yaw], i) => {
        q.setFromAxisAngle(up, yaw); ps.set(x, y, z); sc.set(1, 1, 1);
        inst.setMatrixAt(i, m4.compose(ps, q, sc));
      });
      inst.instanceMatrix.needsUpdate = true;
      inst.computeBoundingSphere();
      inst.userData.noConform = true; inst.userData.noTerrainTess = true; inst.userData.noCollide = true;
      scene.add(inst);
    }
  }
}

// 구역 가장자리 옹벽: 가장자리를 따라 raw 1.5m마다 안(구역 높이)·밖(다른 구역이나 실제 지형) 높이를 재서, 차이가 나는
// 곳에 그 사이를 막는 돌 옹벽 + 위에 두겁석을 세운다(구역이 높은 곳·낮은 곳 둘 다). 경사로와 운동장처럼 맞닿은
// 구역끼리는 높이가 같으면 벽이 생기지 않고, 높이가 다른 공유 경계도 앞선 구역 한쪽만 세워 중복 옹벽을 막는다.
// 금북초 경사로 좌측·아래 동측 옹벽에는 실제 벽화 텍스처를 입힌다.
function buildTerrainShapeWalls() {
  if (!terrainShapes.length) return;
  const W = WORLD_SCALE;
  const wall = { pos: [], uv: [], idx: [] }, cap = { pos: [], idx: [] };
  const parkHillsWall = { pos: [], uv: [], idx: [] };
  const leftMural = { pos: [], uv: [], idx: [] };
  const eastMural = { pos: [], uv: [], idx: [] };
  const quad = (st, a, b, c, d, uvs) => {
    const base = st.pos.length / 3;
    [a, b, c, d].forEach((q) => st.pos.push(q[0], q[1], q[2]));
    if (uvs) uvs.forEach((u) => st.uv.push(u[0], u[1]));
    st.idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
  };
  const EPS = 0.25 * W, STEP = 1.5 * W, MIN = SHAPE_WALL_MIN_RAW * W, CAPW = 0.35 * W;
  const gbPlace = PLACES.find((p) => p.id === 66);
  const GB_OX = gbPlace ? gbPlace.x : -116.1;
  const GB_OZ = gbPlace ? gbPlace.z : -478.7; // 금북초 원점(raw m)
  // 동쪽 옹벽 벽화 연속 U좌표: 남쪽 계단 끝(61.14, 103.96) -> 커브 -> 교문 -> 남동측 옹벽 북쪽(-17.5)까지 단조 증가
  const eastMuralU = (wx, wz) => {
    const rx = wx / W - GB_OX, rz = wz / W - GB_OZ;
    const s = rz > 98.09
      ? Math.hypot(rx - 61.14, rz - 103.96)
      : 8.27 + (98.09 - rz) * 1.04;
    return s / 36.0;
  };
  // 자동 하천 옹벽은 지도 전체에 수백 km라, 칸(1500m)마다 따로 메시를 만들어 화면 밖 칸은 그리지 않게 한다
  const RIVER_WALL_CELL = 1500 * W;
  const riverCells = new Map();
  const riverCell = (x, z) => {
    const k = Math.floor(x / RIVER_WALL_CELL) * 100003 + Math.floor(z / RIVER_WALL_CELL);
    let c = riverCells.get(k);
    if (!c) { c = { wall: { pos: [], uv: [], idx: [], col: [] }, wallFar: { pos: [], uv: [], idx: [] }, cap: { pos: [], idx: [] }, vines: [], drains: [] }; riverCells.set(k, c); }
    return c;
  };
  const riverStainCol = (k) => [1 - 0.3 * k, 1 - 0.24 * k, 1 - 0.34 * k];
  // 하천 옹벽 장식 위치: 벽 길이를 따라 결정적 난수로 덩굴(위에서 늘어짐)·배수구(중간 높이)를 뿌린다
  let decoSeed = 1234567;
  const decoRnd = () => (decoSeed = (decoSeed * 16807) % 2147483647) / 2147483647;
  let nextVine = 3 * W, nextDrain = 18 * W;
  const riverDecoAdd = (rc, A, B, tA, tB, bA, bB, nx0, nz0, o, dA, dB) => {
    const segL = dB - dA;
    if (segL <= 0) return;
    // 보이는 면은 낮은 쪽을 향한다(구역이 낮으면 안쪽, 높으면 바깥쪽)
    const sgn = A.hin + B.hin < A.hout + B.hout ? -1 : 1;
    const nx = nx0 * sgn, nz = nz0 * sgn;
    o *= sgn;
    if (nextVine < dA || nextVine > dB + 40 * W) nextVine = dA + decoRnd() * 6 * W;
    while (nextVine <= dB) {
      const t = (nextVine - dA) / segL;
      const top = tA + (tB - tA) * t, bot = bA + (bB - bA) * t;
      const h = top - bot;
      if (h > 0.9 * W) {
        const len = Math.min(h * (0.35 + decoRnd() * 0.55), 4.5 * W);
        rc.vines.push([A.x + (B.x - A.x) * t + nx * (o + 0.004 * W), top, A.z + (B.z - A.z) * t + nz * (o + 0.004 * W), Math.atan2(nx, nz), len, (1.8 + decoRnd() * 2.2) * W, decoRnd()]);
      }
      nextVine += (2 + decoRnd() * 7) * W;
    }
    if (nextDrain < dA || nextDrain > dB + 80 * W) nextDrain = dA + decoRnd() * 25 * W;
    while (nextDrain <= dB) {
      const t = (nextDrain - dA) / segL;
      const top = tA + (tB - tA) * t, bot = bA + (bB - bA) * t;
      if (top - bot > 2.2 * W) {
        rc.drains.push([A.x + (B.x - A.x) * t + nx * o, bot + (top - bot) * (0.35 + decoRnd() * 0.25), A.z + (B.z - A.z) * t + nz * o, Math.atan2(nx, nz)]);
      }
      nextDrain += (25 + decoRnd() * 30) * W;
    }
  };
  terrainShapes.forEach((S, si) => {
    if (!S.walls) return;
    const isRiver = !!S.meta?.river;
    const step = isRiver ? [1.5, 5, 14][cgRiverLod(S.meta)] * W : STEP;
    // 먼 하천(2.5km 밖)은 두겁석을 생략한다 — 지그재그 물가에서 흰 띠가 톱니처럼 겹쳐 보이고 삼각형만 늘린다
    const withCap = !isRiver || cgRiverLod(S.meta) === 0;
    const isGeumbukCampus = S.name.includes("금북초 교정");
    const isGeumbukRamp = S.name.includes("금북초 교문 진입로");
    const isParkHillsEastRamp = S.name.includes("금파힐 동측 지하주차장");
    const isParkHillsDeck = S.name.includes("금파힐 커뮤니티") || isParkHillsEastRamp;
    const P = S.poly;
    let along = 0;
    for (let i = 0; i < P.length; i++) {
      const a = P[i], b = P[(i + 1) % P.length];
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (L < 1e-5) continue;
      if (S.edgeWalls && !S.edgeWalls[i]) { along += L; continue; } // 같은 높이로 이어지는 조각끼리 맞닿은 변
      const ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L;
      let nx = uz, nz = -ux; // 바깥쪽
      const mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2;
      if (pointInPoly2(mx + nx * EPS, mz + nz * EPS, P)) { nx = -nx; nz = -nz; }
      const n = Math.max(1, Math.ceil(L / step));
      const rc = isRiver ? riverCell(mx, mz) : null;
      const sample = (t) => {
        const x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t;
        const hin = shapeHeightAt(x - nx * EPS, z - nz * EPS, -1);
        const out = shapeHeightAt(x + nx * EPS, z + nz * EPS, si);
        const hout = out !== null ? out : rawTerrainY(x + nx * EPS, z + nz * EPS);
        return { x, z, hin: hin !== null ? hin : S.hs[i], hout };
      };
      for (let k = 0; k < n; k++) {
        const A = sample(k / n), B = sample((k + 1) / n);
        if (Math.abs(A.hin - A.hout) < MIN && Math.abs(B.hin - B.hout) < MIN) continue;
        // 인접한 두 TERRAIN_SHAPES 공유 경계는 앞선 구역 한쪽만 옹벽을 세운다(중복 옹벽·깜빡임 방지)
        const midOut = shapeHitAt((A.x + B.x) / 2 + nx * EPS, (A.z + B.z) / 2 + nz * EPS, si);
        if (midOut && terrainShapes[midOut.si].walls && midOut.si < si) continue;
        // 금파힐 커뮤니티 데크·동측 주차장 진입로는 바깥 언덕/보도가 더 높은 절개지(hout > hin) 외곽 경계에만 다크 화강석 옹벽을 세운다.
        if (isParkHillsDeck) {
          if (midOut && (terrainShapes[midOut.si].name.includes("금파힐 커뮤니티") || terrainShapes[midOut.si].name.includes("금파힐 동측 지하주차장"))) continue;
          if (A.hout <= A.hin + MIN && B.hout <= B.hin + MIN) continue;
        }
        const botPad = isParkHillsEastRamp ? 0.55 * W : 0.02;
        const topPad = isParkHillsEastRamp ? SIDEWALK_TOP_Y : 0;
        const tA = Math.max(A.hin, A.hout) + topPad, bA = Math.min(A.hin, A.hout) - botPad;
        const tB = Math.max(B.hin, B.hout) + topPad, bB = Math.min(B.hin, B.hout) - botPad;
        const dA = along + (L * k) / n, dB = along + (L * (k + 1)) / n;
        // 벽 면은 가장자리 바로 바깥(구역이 높으면 구역 쪽 흙을 받치고, 낮으면 바깥 언덕을 받친다)
        const o = 0.01 * W;
        const pA = [A.x + nx * o, A.z + nz * o], pB = [B.x + nx * o, B.z + nz * o];
        const midRawX = (A.x + B.x) / (2 * W) - GB_OX;
        const midRawZ = (A.z + B.z) / (2 * W) - GB_OZ;

        if (isParkHillsDeck) {
          quad(parkHillsWall, [pA[0], bA, pA[1]], [pB[0], bB, pB[1]], [pB[0], tB, pB[1]], [pA[0], tA, pA[1]],
            [[dA / (3.0 * W), bA / (3.0 * W)], [dB / (3.0 * W), bB / (3.0 * W)], [dB / (3.0 * W), tB / (3.0 * W)], [dA / (3.0 * W), tA / (3.0 * W)]]);
        // ① 경사로 서쪽(좌측) 벽화: 상단(교정 높이) 기준 고정 비율(5.2m)로 매핑해 교문~옹벽 끝까지 온전히 노출
        } else if (isGeumbukCampus && nx > 0.3 && midRawX >= 41.0 && midRawX <= 52.5 && midRawZ >= 47.5 && midRawZ <= 104.5) {
          const zA = A.z / W - GB_OZ, zB = B.z / W - GB_OZ;
          const uA = Math.max(0, Math.min(1, (104.0 - zA) / (104.0 - 48.0)));
          const uB = Math.max(0, Math.min(1, (104.0 - zB) / (104.0 - 48.0)));
          const vBA = Math.max(0, 1 - (tA - bA) / (5.2 * W));
          const vBB = Math.max(0, 1 - (tB - bB) / (5.2 * W));
          quad(leftMural, [pA[0], bA, pA[1]], [pB[0], bB, pB[1]], [pB[0], tB, pB[1]], [pA[0], tA, pA[1]],
            [[uA, vBA], [uB, vBB], [uB, 1], [uA, 1]]);
        // ② 경사로 아래 동쪽 옹벽 + 이어지는 남동측 옹벽 벽화 (분홍 돌벽 + 파랑 물결 띠 + 하늘·아이들)
        } else if (
          (isGeumbukRamp && midRawX >= 54.0 && (nx > 0.1 || nz < -0.1)) ||
          (isGeumbukCampus && midRawX >= 62.5 && midRawZ >= -18.5 && midRawZ <= 48.5 && (nx > 0.15 || nz > 0.15))
        ) {
          const uA = eastMuralU(A.x, A.z);
          const uB = eastMuralU(B.x, B.z);
          const vTA = Math.min(1, Math.max(0.05, (tA - bA) / (7.0 * W)));
          const vTB = Math.min(1, Math.max(0.05, (tB - bB) / (7.0 * W)));
          quad(eastMural, [pA[0], bA, pA[1]], [pB[0], bB, pB[1]], [pB[0], tB, pB[1]], [pA[0], tA, pA[1]],
            [[uA, 0], [uB, 0], [uB, vTB], [uA, vTA]]);
        } else if (rc && withCap) {
          // 가까운 하천 옹벽: 자연석 쌓기 텍스처(가로 4m 반복) + 아래쪽 물때·이끼(정점 색) + 덩굴·배수구 장식
          quad(rc.wall, [pA[0], bA, pA[1]], [pB[0], bB, pB[1]], [pB[0], tB, pB[1]], [pA[0], tA, pA[1]],
            [[dA / (4 * W), bA / (4 * W)], [dB / (4 * W), bB / (4 * W)], [dB / (4 * W), tB / (4 * W)], [dA / (4 * W), tA / (4 * W)]]);
          const hA = tA - bA, hB = tB - bB;
          const low = (h) => Math.min(1, h / (1.6 * W)); // 낮은 벽은 물때가 덜 보이게
          rc.wall.col.push(...riverStainCol(low(hA)), ...riverStainCol(low(hB)), 1, 1, 1, 1, 1, 1);
          riverDecoAdd(rc, A, B, tA, tB, bA, bB, nx, nz, o, dA, dB);
        } else {
          quad(rc ? rc.wallFar : wall, [pA[0], bA, pA[1]], [pB[0], bB, pB[1]], [pB[0], tB, pB[1]], [pA[0], tA, pA[1]],
            [[dA / (2 * W), bA / (1.9 * W)], [dB / (2 * W), bB / (1.9 * W)], [dB / (2 * W), tB / (1.9 * W)], [dA / (2 * W), tA / (1.9 * W)]]);
        }
        if (!withCap) continue;
        const cA = [pA[0] + nx * CAPW * 0.5, pA[1] + nz * CAPW * 0.5], cB = [pB[0] + nx * CAPW * 0.5, pB[1] + nz * CAPW * 0.5];
        const iA = [pA[0] - nx * CAPW * 0.5, pA[1] - nz * CAPW * 0.5], iB = [pB[0] - nx * CAPW * 0.5, pB[1] - nz * CAPW * 0.5];
        quad(rc ? rc.cap : cap, [iA[0], tA + 0.004, iA[1]], [iB[0], tB + 0.004, iB[1]], [cB[0], tB + 0.004, cB[1]], [cA[0], tA + 0.004, cA[1]]);
      }
      along += L;
    }
  });
  const mk = (st, mat, withUv) => {
    if (!st.idx.length) return;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(st.pos, 3));
    if (withUv) geo.setAttribute("uv", new THREE.Float32BufferAttribute(st.uv, 2));
    if (st.col && st.col.length) geo.setAttribute("color", new THREE.Float32BufferAttribute(st.col, 3));
    geo.setIndex(st.idx);
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.userData.noConform = true;
    mesh.userData.noTerrainTess = true;
    scene.add(mesh);
  };
  const tex = fenceTexture("stone").clone();
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.needsUpdate = true;
  const wallMat = new THREE.MeshStandardMaterial({ map: tex, color: 0xe8e2d6, roughness: 0.9, side: THREE.DoubleSide });
  const capMat = new THREE.MeshStandardMaterial({ color: 0xc9c3b6, roughness: 0.85, side: THREE.DoubleSide });
  mk(wall, wallMat, true);
  // 먼 하천 옹벽은 지형 삼각형이 굵어(6~16m) 벽이 비탈에 반쯤 묻혀 삼각형 톱니로 드러난다 — 밝은 돌색이면
  // 햇빛에 하얗게 떠 보이니 둔치 흙빛에 가까운 어두운 회색으로 칠해 눈에 덜 띄게 한다
  const farWallMat = new THREE.MeshStandardMaterial({ map: tex, color: 0x7d7a70, roughness: 0.95, side: THREE.DoubleSide });
  const nearRiverWallMat = new THREE.MeshStandardMaterial({ map: riverStoneWallTexture(), roughness: 0.93, vertexColors: true, side: THREE.DoubleSide });
  for (const c of riverCells.values()) {
    mk(c.wall, nearRiverWallMat, true); mk(c.wallFar, farWallMat, true); mk(c.cap, capMat, false);
    buildRiverWallDeco(c);
  }
  if (parkHillsWall.idx.length) {
    mk(parkHillsWall, getParkHillsSkirtMaterial(), true);
  }
  if (leftMural.idx.length) {
    mk(leftMural, new THREE.MeshStandardMaterial({ map: createGeumbukLeftMuralTexture(), roughness: 0.88, side: THREE.DoubleSide }), true);
  }
  if (eastMural.idx.length) {
    mk(eastMural, new THREE.MeshStandardMaterial({ map: createGeumbukEastMuralTexture(), roughness: 0.88, side: THREE.DoubleSide }), true);
  }
  mk(cap, capMat, false);
}

// 113~114동 동측 지하주차장 진입로 좌·우측 보도 마감:
// 1) 대로 보도와 진입로 절개 옹벽 사이의 빈 틈(상단 평지)을 대로 보도와 동일한 회색 블록 도보스타일로 이음매 없이 채우고,
// 2) 차로 좌·우측 경사면에도 도보스타일 보도블록과 연석을 깔아 지하주차장 진입부 화단까지 자연스럽게 이어지게 한다.
function buildParkHillsEastRampSidewalks() {
  if (!terrainShapes.some((s) => s.name.includes("지하주차장"))) return;
  const W = WORLD_SCALE;
  const tileW = SIDEWALK_TILE_RAW * W;
  const swPos = [], swUv = [], swIdx = [];
  const curbPos = [], curbIdx = [];
  const yelPos = [], yelIdx = [];

  // 쿼드(p00-p10-p11-p01, raw 좌표)를 nu×nv 격자로 분할해 월드 정렬 보도블록 UV로 추가
  const addQuad = (p00, p10, p11, p01, yFn, nu = 10, nv = 6) => {
    const base = swPos.length / 3;
    const cols = nu + 1;
    for (let iv = 0; iv <= nv; iv++) {
      const v = iv / nv;
      for (let iu = 0; iu <= nu; iu++) {
        const u = iu / nu;
        const rx = (1 - v) * ((1 - u) * p00[0] + u * p10[0]) + v * ((1 - u) * p01[0] + u * p11[0]);
        const rz = (1 - v) * ((1 - u) * p00[1] + u * p10[1]) + v * ((1 - u) * p01[1] + u * p11[1]);
        const wx = rx * W, wz = rz * W;
        swPos.push(wx, yFn(rx, rz), wz);
        swUv.push(wx / tileW, wz / tileW);
      }
    }
    for (let iv = 0; iv < nv; iv++) {
      for (let iu = 0; iu < nu; iu++) {
        const a = base + iv * cols + iu;
        const b = a + 1;
        const c = a + cols;
        const d = c + 1;
        swIdx.push(a, c, b, b, c, d);
      }
    }
  };

  // 폴리라인을 따라 연석(수직 턱) 추가
  const addCurb = (rawPts, topYFn, botYFn, segs = 12) => {
    for (let s = 0; s < rawPts.length - 1; s++) {
      const a = rawPts[s], b = rawPts[s + 1];
      const base = curbPos.length / 3;
      for (let i = 0; i <= segs; i++) {
        const t = i / segs;
        const rx = a[0] + (b[0] - a[0]) * t;
        const rz = a[1] + (b[1] - a[1]) * t;
        const wx = rx * W, wz = rz * W;
        curbPos.push(wx, botYFn(rx, rz), wz, wx, topYFn(rx, rz), wz);
      }
      for (let i = 0; i < segs; i++) {
        const k = base + i * 2;
        curbIdx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3);
      }
    }
  };

  // 상단 대로 보도 어깨선용 황색 점자 유도선 띠 추가
  const addYellowLine = (a, b, inX, yFn, segs = 8) => {
    const inset = SIDEWALK_YELLOW_INSET_RAW;
    const lw = SIDEWALK_YELLOW_W_RAW;
    const base = yelPos.length / 3;
    for (let i = 0; i <= segs; i++) {
      const t = i / segs;
      const rx0 = a[0] + (b[0] - a[0]) * t + inX * inset;
      const rz0 = a[1] + (b[1] - a[1]) * t;
      const rx1 = rx0 + inX * lw;
      const wx0 = rx0 * W, wz0 = rz0 * W, wx1 = rx1 * W;
      yelPos.push(wx0, yFn(rx0, rz0) + 0.0012, wz0, wx1, yFn(rx1, rz0) + 0.0012, wz0);
    }
    for (let i = 0; i < segs; i++) {
      const k = base + i * 2;
      yelIdx.push(k, k + 2, k + 1, k + 1, k + 2, k + 3);
    }
  };

  // 상단 대로 보도(바깥 지형 그대로) 및 경사로 내부 보도(경계 오차 방지를 위해 차로 중심 쪽 0.25m 안쪽 높이 샘플)
  const upperY = (rx, rz) => rawTerrainY(rx * W, rz * W) + SIDEWALK_TOP_Y - 0.002;
  const upperBotY = (rx, rz) => rawTerrainY(rx * W, rz * W) - 0.05 * W;
  const rampTerrainY = (rx, rz) => {
    const sz = rz < -52.8 ? Math.min(-52.8, rz + 0.28) : Math.max(-52.8, rz - 0.28);
    const eastMaxX = 52.6 + Math.max(0, Math.min(1, (-46.5 - rz) / 15.0)) * 1.1;
    const sx = Math.min(eastMaxX - 0.08, rx);
    return getTerrainY(sx * W, sz * W);
  };
  const rampWalkY = (rx, rz) => rampTerrainY(rx, rz) + SIDEWALK_TOP_Y + 0.02 * W;
  const rampCurbBotY = (rx, rz) => rampTerrainY(rx, rz) - 0.08 * W;

  // 1) 상단 대로 좌측(남측)·우측(북측) 보도 어깨 마감 (대로 기존 보도와 절개 옹벽 상단 사이 빈틈 제거)
  addQuad([39.2, -46.5], [52.4, -46.5], [51.5, -36.5], [38.5, -36.5], upperY, 10, 8);
  addCurb([[52.4, -46.5], [51.5, -36.5]], upperY, upperBotY, 8);
  addYellowLine([52.4, -46.5], [51.5, -36.5], -1, upperY, 8);

  addQuad([41.0, -65.2], [53.7, -61.5], [54.5, -69.5], [41.5, -69.5], upperY, 10, 8);
  addCurb([[53.7, -61.5], [54.5, -69.5]], upperY, upperBotY, 8);
  addYellowLine([53.7, -61.5], [54.5, -69.5], -1, upperY, 8);

  // 2) 주차장 진입로 좌측(남측) 경사 도보스타일 보도 + 차로측 연석
  addQuad([52.6, -46.55], [43.2, -46.55], [43.2, -48.15], [52.6, -48.35], rampWalkY, 12, 3);
  addQuad([43.2, -46.55], [39.7, -46.05], [40.1, -48.45], [43.2, -48.15], rampWalkY, 5, 3);
  addCurb([[52.6, -48.35], [43.2, -48.15], [40.1, -48.45]], rampWalkY, rampCurbBotY, 10);

  // 3) 주차장 진입로 우측(북측) 경사 도보스타일 보도 + 차로측 연석
  addQuad([53.7, -61.45], [43.5, -64.45], [43.5, -57.05], [53.7, -57.35], rampWalkY, 12, 6);
  addQuad([43.5, -64.45], [41.1, -65.15], [41.2, -57.45], [43.5, -57.05], rampWalkY, 5, 6);
  addCurb([[53.7, -57.35], [43.5, -57.05], [41.2, -57.45]], rampWalkY, rampCurbBotY, 10);

  const addMesh = (posArr, uvArr, idxArr, mat) => {
    if (!idxArr.length) return;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(posArr, 3));
    if (uvArr) geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvArr, 2));
    geo.setIndex(idxArr);
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.receiveShadow = true;
    mesh.userData.noConform = true;
    mesh.userData.noTerrainTess = true;
    scene.add(mesh);
  };

  addMesh(swPos, swUv, swIdx, new THREE.MeshStandardMaterial({ map: getSidewalkTexture("gray"), roughness: 1, side: THREE.DoubleSide }));
  addMesh(curbPos, null, curbIdx, new THREE.MeshStandardMaterial({ color: CURB_COLOR, roughness: 1, side: THREE.DoubleSide }));
  addMesh(yelPos, null, yelIdx, new THREE.MeshBasicMaterial({ color: LANE_YELLOW, side: THREE.DoubleSide }));
}

function shapeIndexAt(x, z) {
  const hit = terrainShapes.length ? shapeHitAt(x, z, -1) : null;
  return hit ? hit.si : -1;
}

// 반환값: 기존 평평한 바닥(초록 들판 + 네이버 지도 이미지)으로 대신해야 하면 true, 이 실제
// 지형으로 됐으면 false — buildStaticScene()이 이 값을 보고 평평한 바닥을 깔지 결정한다.
// buildPlaces() 등 getTerrainY를 쓰는 다음 단계들이 실제 높이를 받아 쓸 수 있도록, 이 함수가
// 끝날 때까지(지형이 다 뜰 때까지) 기다렸다가 건물을 짓는다 — 그래서 Promise로 돌려준다.
function buildGlbTerrain(scene) {
  if (!GLB_TERRAIN_ENABLED) return Promise.resolve({ needsFlatGround: true, terrainMesh: null });
  return new Promise((resolve) => {
    gltfLoader.load(
      `${GLB_TERRAIN_FILE}?v=${ASSET_VERSION}`,
      (gltf) => {
        const terrain = gltf.scene;
        // 네이버 지도 기준 raw 좌표에 맞춘다(terrain_align.js) — X·Z는 scale, 높이(Y)는 scale × yScale로 실제 단차에 보정
        const terrainYScale = TERRAIN_ALIGN.yScale ?? 1;
        terrain.scale.set(
          terrain.scale.x * WORLD_SCALE * TERRAIN_ALIGN.scale,
          terrain.scale.y * WORLD_SCALE * TERRAIN_ALIGN.scale * terrainYScale,
          terrain.scale.z * WORLD_SCALE * TERRAIN_ALIGN.scale
        );
        terrain.position.x += TERRAIN_ALIGN.offsetX * WORLD_SCALE;
        terrain.position.z += TERRAIN_ALIGN.offsetZ * WORLD_SCALE;
        let terrainMesh = null; // 첫 메시 = 우리집이 있는 가운데 조각(평지·경사 구역 다듬기는 이 조각에만)
        const terrainMeshes = [];
        terrain.traverse((o) => {
          if (o.isMesh) {
            o.receiveShadow = true;
            o.castShadow = false;
            (Array.isArray(o.material) ? o.material : [o.material]).forEach((m) => {
              if (m) { m.polygonOffset = true; m.polygonOffsetFactor = 2; m.polygonOffsetUnits = 2; }
            });
            if (!terrainMesh) terrainMesh = o;
            terrainMeshes.push(o);
          }
        });
        terrain.updateMatrixWorld(true);
        glbTerrain = terrain;
        terrainTriIndex = buildTerrainTriIndex(terrainMeshes);
        // 걸어갈 수 있는 범위를 지형 끝까지(가장자리 3m 안쪽)로 넓힌다 — 동네 범위보다 좁아지지는 않게
        const edge = 3 * WORLD_SCALE;
        WALK_MIN_X = Math.min(AREA_MIN_X, terrainTriIndex.minX + edge); WALK_MAX_X = Math.max(AREA_MAX_X, terrainTriIndex.maxX - edge);
        WALK_MIN_Z = Math.min(AREA_MIN_Z, terrainTriIndex.minZ + edge); WALK_MAX_Z = Math.max(AREA_MAX_Z, terrainTriIndex.maxZ - edge);
        const originY = rawTerrainY(0, 0);
        terrain.position.y -= originY;
        terrain.updateMatrixWorld(true);
        // 인덱스에 이미 구워 둔 높이(wy)도 원점 보정만큼 그대로 내린다 — 다시 통째로 만들 필요 없음
        for (let i = 0; i < terrainTriIndex.wy.length; i++) terrainTriIndex.wy[i] -= originY;
        // 평지·경사 구역을 준비한다(메시 세분화·금파힐 바닥 눌림 처리는 buildStaticScene에서 통합 GLB 로드 직후 실행)
        prepareTerrainShapes();
        autoBridgeRiverCrossings();
        markBridgeApproaches();
        prepareBridgeSpans();
        scene.add(terrain);
        resolve({ needsFlatGround: false, terrainMesh, terrainMeshes });
      },
      undefined,
      (err) => {
        console.warn(`[GLB 지형] ${GLB_TERRAIN_FILE}를 못 불러왔다 — 기존 평평한 바닥으로 대신한다`, err);
        resolve({ needsFlatGround: true, terrainMesh: null });
      }
    );
  });
}

// 금호파크힐스 단지 내부 공터에 나무를 심는다 — 나무가 많아서(170여 그루) 개별 메시로 만들면
// 도로 차선처럼 드로우콜이 급격히 늘어나니, 줄기·수관을 각각 InstancedMesh 하나씩으로 그린다.
// ── 울타리: map_data.js의 FENCES(에디터 "🧱 울타리 추가"로 그림)를 fence_types.js의 종류별 모양대로 세운다 ──
// 토막 길이에 맞춰 기둥 간격(spacing)에 가장 가까운 칸 수로 나누고, 칸·기둥마다 반복되는 부품 상자를 재질별
// 인스턴스 하나에 모두 담는다 — 울타리가 아무리 길어도 그리기 명령은 재질 수(유리울타리 4개)뿐이다.
const FENCE_CHUNK = 40; // 월드 단위(약 270m) 칸 — 잘게 나누면 그리기 명령이 늘어나서 크게 나눈다
const FENCE_VIEW_RANGE = 35; // 월드 단위(약 230m) — 칸 가장자리 기준
const FORTRESS_VIEW_RANGE = 135; // 한양도성 성곽은 능선 멀리서도 보이도록 900m까지 유지
const fenceChunks = []; // { mesh, x, z, r, viewRange }
const fenceMats = new Map(); // "종류:재질" → 재질(칸끼리 같이 쓴다)
function buildFences() {
  fenceChunks.length = 0;
  fenceMats.clear();
  if (!FENCES.length) return;
  const W = WORLD_SCALE;
  const boxes = new Map(); // "종류:재질:청크" → [Matrix4]
  const unit = new THREE.BoxGeometry(1, 1, 1);
  const tmp = new THREE.Object3D();
  const shearM = new THREE.Matrix4(), rotM = new THREE.Matrix4(), sclM = new THREE.Matrix4();
  const pushRawBox = (typeKey, matName, wx, wy, wz, yaw, slope, sx, sy, sz) => {
    if (sy <= 1e-4 || sx <= 1e-4 || sz <= 1e-4) return;
    shearM.set(1, 0, 0, 0, slope, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1);
    tmp.matrix.makeTranslation(wx, wy, wz)
      .multiply(rotM.makeRotationY(yaw)).multiply(shearM)
      .multiply(sclM.makeScale(sx, sy, sz));
    const chunk = `${Math.floor(wx / FENCE_CHUNK)},${Math.floor(wz / FENCE_CHUNK)}`;
    const key = `${typeKey}:${matName}:${chunk}`;
    if (!boxes.has(key)) boxes.set(key, []);
    boxes.get(key).push(tmp.matrix.clone());
  };
  FENCES.forEach((f) => {
    const T = FENCE_TYPES[f.type] || FENCE_TYPES[DEFAULT_FENCE_TYPE];
    const typeKey = FENCE_TYPES[f.type] ? f.type : DEFAULT_FENCE_TYPE;
    if (!T || !f.a || !f.b) return;
    const dx = f.b[0] - f.a[0], dz = f.b[1] - f.a[1];
    const L = Math.hypot(dx, dz);
    if (L < 0.3) return;
    const ux = dx / L, uz = dz / L;
    const yaw = Math.atan2(-uz, ux); // 로컬 +X가 진행 방향(a→b), 로컬 +Z가 왼쪽(-uz, +ux)

    // ── 한양도성 성곽 전용 빌더: 지형 높낮이에 맞춰 체성 높이 자동 보정 + 3총안 여장 + 내부 산책로 ──
    if (T.isFortress) {
      const innerSide = f.innerSide === -1 ? -1 : 1; // +1 = a→b 기준 왼쪽이 내부(산책로), -1 = 오른쪽이 내부
      const ix = -uz * innerSide, iz = ux * innerSide; // 내부(산책로) 방향 단위벡터
      const ox = -ix, oz = -iz; // 외부(성벽 바깥) 방향 단위벡터
      const n = Math.max(1, Math.round(L / (T.spacing || 3.4)));
      const bay = L / n;
      const trailY = [], baseY = [], crestY = [];
      for (let k = 0; k <= n; k++) {
        const t = k * bay;
        const wx = (f.a[0] + ux * t) * W, wz = (f.a[1] + uz * t) * W;
        const yMid = getTerrainY(wx, wz);
        const yIn = getTerrainY(wx + ix * 2.2 * W, wz + iz * 2.2 * W);
        const yOut = getTerrainY(wx + ox * 1.4 * W, wz + oz * 1.4 * W);
        const tY = Math.max(yIn, yMid);
        const bY = Math.min(yOut, yMid, yIn) - 1.4 * W; // 경사면에서도 성벽 밑동이 뜨지 않도록 1.4m 깊게
        const cY = Math.max(tY + 0.55 * W, yOut + 2.2 * W); // 내부는 가슴높이 여장, 외부는 웅장한 체성 높이 자동 보정
        trailY.push(tY);
        baseY.push(bY);
        crestY.push(cY);
      }
      const putFortBox = (matName, cx, offZ, yCenter, lenRaw, hWorld, depthRaw, slope = 0) => {
        const wx = (f.a[0] + ux * cx - uz * offZ) * W;
        const wz = (f.a[1] + uz * cx + ux * offZ) * W;
        pushRawBox(typeKey, matName, wx, yCenter, wz, yaw, slope, lenRaw * W, hWorld, depthRaw * W);
      };
      for (let k = 0; k < n; k++) {
        const cx = (k + 0.5) * bay;
        const slopeWall = (crestY[k + 1] - crestY[k]) / (bay * W);
        const slopeTrail = (trailY[k + 1] - trailY[k]) / (bay * W);
        const midCrest = (crestY[k] + crestY[k + 1]) * 0.5;
        const midBase = (baseY[k] + baseY[k + 1]) * 0.5;
        const midTrail = (trailY[k] + trailY[k + 1]) * 0.5;
        const bodyH = Math.max(0.8 * W, midCrest - midBase);

        // 1) 외부 체성(자연석 하부 + 장대석 상부) — 양쪽 고도 차를 자동으로 메운다
        putFortBox("body", cx, 0, midBase + bodyH * 0.5, bay + 0.06, bodyH, 1.28, slopeWall);
        // 2) 미석(여장 아래 살짝 돌출된 받침돌)
        putFortBox("cap", cx, -innerSide * 0.08, midCrest + 0.08 * W, bay + 0.05, 0.16 * W, 1.44, slopeWall);

        // 3) 여장(타) — 경사면을 따라 계단식으로 수평 분할된 1칸 + 진짜 뚫린 3총안([■] [█] [■]) + 옥개석
        const merlonLen = Math.max(1.0, bay - 0.24);
        const stepDrop = Math.abs(crestY[k + 1] - crestY[k]) * 0.5 + 0.08 * W;
        const mBase = midCrest + 0.14 * W;
        const pOff = -innerSide * 0.24; // 성벽 바깥쪽 능선에 정렬
        const pD = 0.68;
        const pierH = 0.92 * W + stepDrop;
        const pierYC = mBase + (0.92 * W - stepDrop) * 0.5;
        // 4개 돌기둥(좌외·좌내·우내·우외) → 가운데 세로 원총안 + 양옆 네모 근총안 3개 구멍 형성
        const piers = [
          [-0.395, 0.21],
          [-0.145, 0.15],
          [0.145, 0.15],
          [0.395, 0.21],
        ];
        for (const [u, wFrac] of piers) {
          putFortBox("parapet", cx + u * merlonLen, pOff, pierYC, merlonLen * wFrac, pierH, pD, 0);
        }
        // 양옆 작은 네모 총안 아래쪽 턱돌(가운데 원총안은 바닥까지 트여 있음)
        const sillH = 0.58 * W + stepDrop;
        const sillYC = mBase + (0.58 * W - stepDrop) * 0.5;
        putFortBox("parapet", cx - 0.255 * merlonLen, pOff, sillYC, merlonLen * 0.095, sillH, pD, 0);
        putFortBox("parapet", cx + 0.255 * merlonLen, pOff, sillYC, merlonLen * 0.095, sillH, pD, 0);
        // 상부 인방석(3개 총안 위를 덮는 가로 장대석)
        putFortBox("parapet", cx, pOff, mBase + 1.03 * W, merlonLen, 0.22 * W, pD, 0);
        // 옥개석(지붕형 2단 화강석 덮개돌)
        putFortBox("cap", cx, pOff, mBase + 1.19 * W, merlonLen + 0.08, 0.11 * W, 0.84, 0);
        putFortBox("cap", cx, pOff, mBase + 1.28 * W, merlonLen + 0.04, 0.08 * W, 0.46, 0);

        // 4) 성벽 내부(innerSide): 여장 안쪽 잔디/흙 화단 턱 + 경계석 + 야자매트/흙길 순성 산책로
        const planterTop = midTrail + 0.44 * W;
        const planterSkirt = 0.9 * W;
        putFortBox("planter", cx, innerSide * 1.02, planterTop - planterSkirt * 0.5, bay + 0.04, planterSkirt, 0.80, slopeTrail);
        putFortBox("curb", cx, innerSide * 1.46, planterTop + 0.03 * W - planterSkirt * 0.5, bay + 0.04, planterSkirt + 0.06 * W, 0.14, slopeTrail);
        // 야자매트/흙길 산책로 (폭 2.1m)
        const trailTop = midTrail + 0.06 * W;
        const trailSkirt = 0.65 * W;
        putFortBox("trail", cx, innerSide * 2.58, trailTop - trailSkirt * 0.5, bay + 0.06, trailSkirt, 2.12, slopeTrail);
        // 산책로 바깥쪽 화강석 경계석
        putFortBox("curb", cx, innerSide * 3.70, trailTop + 0.06 * W - trailSkirt * 0.5, bay + 0.05, trailSkirt + 0.12 * W, 0.18, slopeTrail);
      }
      return;
    }

    const n = Math.max(1, Math.round(L / T.spacing));
    const bay = L / n;
    const withBase = f.base !== false;
    const drop = withBase ? 0 : T.baseH || 0;
    // 바닥 높이: 기둥(칸 경계)마다 그 자리 지형 높이 + (토막 가운데가 보도 위면 보도 턱 높이).
    // 지대 단차(TERRAIN_SHAPES) 경계선에 정확히 맞춘 울타리는 부동소수점 경계 오차로 위아래로 튀지 않게
    // 양옆 ±0.15m를 함께 확인해 단차가 있는 경계라면 높은 쪽(옹벽 상단) 높이에 안정적으로 세운다.
    const mx = (f.a[0] + f.b[0]) / 2 * W, mz = (f.a[1] + f.b[1]) / 2 * W;
    const lift = Math.max(0, groundHeightAt(mx, mz) - getTerrainY(mx, mz));
    const edgeEps = 0.15 * W;
    const postY = [];
    for (let k = 0; k <= n; k++) {
      const t = k * bay;
      const wx = (f.a[0] + ux * t) * W, wz = (f.a[1] + uz * t) * W;
      const yC = getTerrainY(wx, wz);
      const yL = getTerrainY(wx - uz * edgeEps, wz + ux * edgeEps);
      const yR = getTerrainY(wx + uz * edgeEps, wz - ux * edgeEps);
      if (Math.max(yL, yR) - Math.min(yL, yR) > 0.3 * W) {
        postY.push(Math.max(yC, yL, yR));
      } else {
        postY.push(yC + lift);
      }
    }
    const heightAt = (cx) => { // 토막을 따라 cx(raw m) 자리의 바닥 높이(기둥 사이는 직선으로)
      const k = Math.max(0, Math.min(n - 1, Math.floor(cx / bay)));
      const t = Math.max(0, Math.min(1, cx / bay - k));
      return postY[k] + (postY[k + 1] - postY[k]) * t;
    };
    const push = (part, cx, len, matName, slope = 0) => {
      const y0 = Math.max(0, part.y0 - (part.onBase ? 0 : drop)), y1 = part.y1 - (part.onBase ? 0 : drop);
      if (y1 - y0 <= 0) return;
      const off = part.z || 0;
      pushRawBox(
        typeKey,
        matName || part.mat,
        (f.a[0] + ux * cx - uz * off) * W,
        heightAt(cx) + ((y0 + y1) / 2) * W,
        (f.a[1] + uz * cx + ux * off) * W,
        yaw,
        slope,
        len * W,
        (y1 - y0) * W,
        (part.d || 0.05) * W
      );
    };
    T.parts.forEach((part) => {
      if (part.onBase && !withBase) return;
      if (part.at === "post") {
        for (let k = 0; k <= n; k++) push(part, k * bay, part.w || 0.08);
      } else {
        const inset = part.inset || 0;
        for (let k = 0; k < n; k++) {
          const len = part.w ? part.w : Math.max(0.05, bay - inset * 2);
          const slope = part.w ? 0 : (postY[k + 1] - postY[k]) / (bay * W); // 짧은 고정 폭 부품(배수구 등)은 수평
          push(part, (k + 0.5) * bay, len, part.matAlt ? part.matAlt[k % part.matAlt.length] : null, slope);
        }
      }
    });
  });
  boxes.forEach((mats, key) => {
    const [typeKey, matName] = key.split(":");
    const matKey = `${typeKey}:${matName}`;
    const def = FENCE_TYPES[typeKey].mats[matName] || { color: 0x888888 };
    const glass = def.opacity != null && def.opacity < 1;
    const mat = fenceMats.get(matKey) || new THREE.MeshStandardMaterial({
      color: def.color, roughness: def.roughness ?? 0.7, metalness: def.metalness ?? 0, map: def.tex ? fenceTexture(def.tex) : null,
      transparent: glass, opacity: def.opacity ?? 1, depthWrite: !glass, side: glass ? THREE.DoubleSide : THREE.FrontSide,
    });
    fenceMats.set(matKey, mat);
    const mesh = new THREE.InstancedMesh(unit, mat, mats.length);
    mats.forEach((m, i) => mesh.setMatrixAt(i, m));
    mesh.instanceMatrix.needsUpdate = true;
    mesh.computeBoundingSphere();
    // 울타리는 낮고 가늘어서 그림자가 거의 안 보이는데 그림자 계산은 삼각형 수만큼 다시 그려야 한다 → 그림자는 안 드리운다
    mesh.castShadow = false;
    mesh.receiveShadow = true;
    if (glass) mesh.renderOrder = 1;
    scene.add(mesh);
    const viewRange = FENCE_TYPES[typeKey]?.isFortress ? FORTRESS_VIEW_RANGE : FENCE_VIEW_RANGE;
    fenceChunks.push({ mesh, x: mesh.boundingSphere.center.x, z: mesh.boundingSphere.center.z, r: mesh.boundingSphere.radius, viewRange });
  });
  updateFenceVisibility();
}
// 캐릭터에서 FENCE_VIEW_RANGE(월드) 넘게 떨어진 울타리 칸은 숨긴다(한양도성 성곽은 능선 멀리서도 보이게 넓게 유지)
function updateFenceVisibility() {
  if (!fenceChunks.length || !character) return;
  const cp = character.position;
  fenceChunks.forEach((c) => { c.mesh.visible = Math.hypot(c.x - cp.x, c.z - cp.z) - c.r < (c.viewRange || FENCE_VIEW_RANGE); });
}

// 울타리 무늬(칸 하나 면 = 가로 2m × 그 부품 높이에 딱 맞게 한 장) — 종류마다 한 번만 그려 둔다
const fenceTexCache = {};
function fenceTexture(kind) {
  if (fenceTexCache[kind]) return fenceTexCache[kind];
  const c = document.createElement("canvas");
  const g = c.getContext("2d");
  let seed = 7;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  if (kind === "brick") {
    // 갈색 쪼갠면 벽돌: 2m에 4장(0.5m), 1.65m에 8단, 단마다 반 장씩 엇갈림
    c.width = 256; c.height = 212;
    g.fillStyle = "#382118"; g.fillRect(0, 0, c.width, c.height);
    const pal = ["#8D533C", "#9F644B", "#7A4632", "#A96F55"];
    const rows = 8, rh = c.height / rows, bw = c.width / 4;
    for (let r = 0; r < rows; r++) {
      const off = r % 2 ? bw / 2 : 0;
      for (let k = -1; k < 5; k++) {
        const x = k * bw + off;
        g.fillStyle = pal[Math.floor(rnd() * pal.length)];
        g.fillRect(x + 2, r * rh + 2, bw - 4, rh - 4);
        for (let d = 0; d < 14; d++) { // 쪼갠면 얼룩
          g.fillStyle = rnd() < 0.5 ? "rgba(0,0,0,0.12)" : "rgba(255,230,210,0.10)";
          g.fillRect(x + 2 + rnd() * (bw - 8), r * rh + 2 + rnd() * (rh - 6), 2 + rnd() * 6, 2 + rnd() * 3);
        }
      }
    }
  } else if (kind === "stone") {
    // 문양 콘크리트 옹벽: 따뜻한 회색 바탕에 크고 작은 돌 모양, 어두운 줄눈
    c.width = 256; c.height = 244;
    g.fillStyle = "#5E5B52"; g.fillRect(0, 0, c.width, c.height);
    const cols = 7, rows = 7, cw = c.width / cols, ch = c.height / rows;
    for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) {
      const cx = (k + 0.5 + (rnd() - 0.5) * 0.3) * cw, cy = (r + 0.5 + (rnd() - 0.5) * 0.3) * ch;
      const sides = 5 + Math.floor(rnd() * 3);
      g.beginPath();
      for (let v = 0; v < sides; v++) {
        const a = (v / sides) * Math.PI * 2 + rnd() * 0.5;
        const rr = (0.5 + rnd() * 0.18) * Math.min(cw, ch) * 0.98;
        const px = cx + Math.cos(a) * rr, py = cy + Math.sin(a) * rr;
        v ? g.lineTo(px, py) : g.moveTo(px, py);
      }
      g.closePath();
      const l = 160 + Math.floor(rnd() * 34);
      g.fillStyle = `rgb(${l + 8},${l + 4},${l - 8})`;
      g.fill();
    }
  } else if (kind === "hanyang_body") {
    // 한양도성 체성: 상단 65%는 밝은 회색 화강석 정연한 장대석, 하단 35%는 큼직한 갈회색 자연석
    c.width = 512; c.height = 512;
    g.fillStyle = "#484640"; g.fillRect(0, 0, 512, 512);
    // 상단 화강석 장대석(10단)
    const upperH = 330, uRows = 10, rh = upperH / uRows;
    for (let r = 0; r < uRows; r++) {
      let x = (r % 2) * -28;
      while (x < 512) {
        const bw = 46 + Math.floor(rnd() * 38);
        const l = 166 + Math.floor(rnd() * 36);
        const warm = rnd() < 0.18 ? 12 : 2;
        g.fillStyle = `rgb(${l + warm},${l + Math.floor(warm * 0.5)},${l - Math.floor(warm * 0.6)})`;
        g.fillRect(x + 2, r * rh + 2, bw - 4, rh - 4);
        // 화강석 미세 결·이끼 얼룩
        for (let d = 0; d < 10; d++) {
          g.fillStyle = rnd() < 0.55 ? "rgba(0,0,0,0.10)" : "rgba(255,255,250,0.12)";
          g.fillRect(x + 3 + rnd() * Math.max(4, bw - 8), r * rh + 3 + rnd() * Math.max(4, rh - 6), 3 + rnd() * 7, 2 + rnd() * 4);
        }
        x += bw;
      }
    }
    // 하단 자연석·풍화석(4단, 큼직하고 따뜻한 갈회색)
    const lowerRows = 4, lrh = (512 - upperH) / lowerRows;
    for (let r = 0; r < lowerRows; r++) {
      let x = (r % 2) * -36;
      const y0 = upperH + r * lrh;
      while (x < 512) {
        const bw = 58 + Math.floor(rnd() * 54);
        const l = 128 + Math.floor(rnd() * 42);
        const tan = 14 + Math.floor(rnd() * 20);
        g.fillStyle = `rgb(${l + tan},${l + Math.floor(tan * 0.65)},${l - Math.floor(tan * 0.45)})`;
        g.beginPath();
        const pad = 3;
        g.roundRect ? g.roundRect(x + pad, y0 + pad, bw - pad * 2, lrh - pad * 2, 7) : g.rect(x + pad, y0 + pad, bw - pad * 2, lrh - pad * 2);
        g.fill();
        for (let d = 0; d < 12; d++) {
          g.fillStyle = rnd() < 0.5 ? "rgba(30,24,16,0.14)" : "rgba(235,220,195,0.11)";
          g.fillRect(x + 5 + rnd() * Math.max(4, bw - 12), y0 + 5 + rnd() * Math.max(4, lrh - 10), 4 + rnd() * 9, 3 + rnd() * 5);
        }
        x += bw;
      }
    }
  } else if (kind === "hanyang_parapet") {
    // 여장(타)용 밝은 정다듬 화강석 블록
    c.width = 256; c.height = 256;
    g.fillStyle = "#7a7872"; g.fillRect(0, 0, 256, 256);
    const rows = 4, rh = 256 / rows;
    for (let r = 0; r < rows; r++) {
      let x = (r % 2) * -32;
      while (x < 256) {
        const bw = 64 + Math.floor(rnd() * 34);
        const l = 196 + Math.floor(rnd() * 24);
        g.fillStyle = `rgb(${l + 3},${l + 2},${l - 3})`;
        g.fillRect(x + 2, r * rh + 2, bw - 4, rh - 4);
        for (let d = 0; d < 12; d++) {
          g.fillStyle = rnd() < 0.5 ? "rgba(0,0,0,0.06)" : "rgba(255,255,255,0.10)";
          g.fillRect(x + 3 + rnd() * Math.max(4, bw - 8), r * rh + 3 + rnd() * Math.max(4, rh - 8), 3 + rnd() * 7, 2 + rnd() * 5);
        }
        x += bw;
      }
    }
  } else if (kind === "hanyang_planter") {
    // 성벽 안쪽 여장 발치의 잔디·흙 화단 턱
    c.width = 256; c.height = 256;
    g.fillStyle = "#8a7a56"; g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 420; i++) {
      g.fillStyle = rnd() < 0.45 ? "rgba(116,134,74,0.45)" : rnd() < 0.75 ? "rgba(164,142,96,0.42)" : "rgba(76,66,48,0.28)";
      g.fillRect(rnd() * 252, rnd() * 252, 3 + rnd() * 10, 3 + rnd() * 8);
    }
  } else if (kind === "hanyang_trail") {
    // 한양도성 순성길 야자매트·황토 산책로 (따뜻한 황갈색 + 가로 엮임 결)
    c.width = 256; c.height = 256;
    g.fillStyle = "#b78d52"; g.fillRect(0, 0, 256, 256);
    // 야자매트 가로·세로 직조 패턴
    for (let y = 0; y < 256; y += 6) {
      g.fillStyle = (y / 6) % 2 === 0 ? "rgba(128,88,38,0.22)" : "rgba(232,198,136,0.18)";
      g.fillRect(0, y, 256, 3);
    }
    for (let x = 0; x < 256; x += 12) {
      g.fillStyle = "rgba(92,62,26,0.14)";
      g.fillRect(x, 0, 2, 256);
    }
    for (let i = 0; i < 240; i++) {
      g.fillStyle = rnd() < 0.5 ? "rgba(96,68,30,0.16)" : "rgba(242,214,160,0.16)";
      g.fillRect(rnd() * 252, rnd() * 252, 2 + rnd() * 6, 2 + rnd() * 4);
    }
  } else {
    // 타공 흡음판: 흰 바탕(재질 색이 곱해짐)에 작은 구멍 격자와 가로 골
    c.width = 128; c.height = 64;
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, c.width, c.height);
    g.fillStyle = "rgba(0,0,0,0.28)";
    for (let y = 3; y < c.height; y += 5) for (let x = 3 + ((y / 5) % 2) * 2; x < c.width; x += 5) g.fillRect(x, y, 1.5, 1.5);
    g.fillStyle = "rgba(0,0,0,0.18)";
    for (let y = 0; y < c.height; y += 16) g.fillRect(0, y, c.width, 1.5);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  fenceTexCache[kind] = tex;
  return tex;
}

function buildTrees() {
  if (!TREES.length) return;
  const trunkGeo = new THREE.CylinderGeometry(0.35 * WORLD_SCALE, 0.45 * WORLD_SCALE, 3 * WORLD_SCALE, 6);
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6b4a30 });
  const trunkInst = new THREE.InstancedMesh(trunkGeo, trunkMat, TREES.length);
  const foliageGeo = new THREE.ConeGeometry(2.4 * WORLD_SCALE, 4.6 * WORLD_SCALE, 7);
  const foliageMat = new THREE.MeshStandardMaterial({ color: 0x3f7a3f });
  const foliageInst = new THREE.InstancedMesh(foliageGeo, foliageMat, TREES.length);
  const dummy = new THREE.Object3D();
  TREES.forEach(([rawX, rawZ], i) => {
    const x = rawX * WORLD_SCALE;
    const z = rawZ * WORLD_SCALE;
    const scale = 0.85 + ((i * 37) % 30) / 100; // 170여 그루가 전부 같은 크기면 부자연스러워서 자리마다 살짝 다르게
    dummy.scale.setScalar(scale);
    dummy.rotation.y = (i * 2.4) % (Math.PI * 2);
    const gy = getTerrainY(x, z); // 실제 지형 높이(없으면 0)
    dummy.position.set(x, gy + 1.5 * WORLD_SCALE * scale, z); // 줄기 밑동이 땅에 닿도록 중심을 절반 높이만큼 띄운다
    dummy.updateMatrix();
    trunkInst.setMatrixAt(i, dummy.matrix);
    dummy.position.y = gy + 3 * WORLD_SCALE * scale + 2.3 * WORLD_SCALE * scale; // 줄기 꼭대기 위에 수관(원뿔)을 얹는다
    dummy.updateMatrix();
    foliageInst.setMatrixAt(i, dummy.matrix);
  });
  trunkInst.instanceMatrix.needsUpdate = true;
  foliageInst.instanceMatrix.needsUpdate = true;
  trunkInst.castShadow = true;
  foliageInst.castShadow = true;
  scene.add(trunkInst, foliageInst);
}

// 차분하고 가벼운 심리스 공원 잔디·녹지 텍스처(256×256) —
// 걷는 동안 눈이 어지럽거나 과부하가 걸리지 않게 고대비 동그라미 패턴 대신 부드러운 공원 잔디 톤만 사용한다.
let _parkFoliageTex = null;
function getParkFoliageTexture() {
  if (_parkFoliageTex) return _parkFoliageTex;
  const S = 256;
  const c = document.createElement("canvas");
  c.width = S;
  c.height = S;
  const g = c.getContext("2d");

  let seed = 42197;
  const rand = () => {
    seed = (seed * 16807) % 2147483647;
    return (seed - 1) / 2147483646;
  };
  const drawWrapped = (fn) => {
    for (let ox = -S; ox <= S; ox += S) {
      for (let oy = -S; oy <= S; oy += S) fn(ox, oy);
    }
  };

  // 1) 차분한 공원 잔디 베이스
  g.fillStyle = "#568241";
  g.fillRect(0, 0, S, S);

  // 2) 은은한 녹지 명암 변화 (저대비로 멀리 펼쳐져도 아른거리지 않음)
  const patchColors = [
    "rgba(104, 150, 74, 0.16)",
    "rgba(66, 106, 48, 0.16)",
    "rgba(84, 130, 62, 0.14)",
  ];
  for (let i = 0; i < 32; i++) {
    const cx = rand() * S;
    const cy = rand() * S;
    const r = 26 + rand() * 44;
    const col = patchColors[i % patchColors.length];
    drawWrapped((ox, oy) => {
      const grad = g.createRadialGradient(cx + ox, cy + oy, r * 0.1, cx + ox, cy + oy, r);
      grad.addColorStop(0, col);
      grad.addColorStop(1, "rgba(86, 130, 65, 0)");
      g.fillStyle = grad;
      g.beginPath();
      g.arc(cx + ox, cy + oy, r, 0, Math.PI * 2);
      g.fill();
    });
  }

  // 3) 아주 옅은 잔디 결
  for (let i = 0; i < 650; i++) {
    const x = rand() * S;
    const y = rand() * S;
    g.fillStyle = rand() > 0.5 ? "rgba(128, 170, 88, 0.14)" : "rgba(52, 86, 38, 0.13)";
    g.fillRect(x, y, 2, 2);
  }

  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 2;
  _parkFoliageTex = tex;
  return tex;
}

// ── 강 수면: 실제로 찰랑이는 물 ──
// 수면은 "물결이 지나가는 것"과 "햇빛이 잘게 반짝이는 것(윤슬)" 두 가지가 같이 보여야 물 같다.
// 그래서 중심선을 따라 촘촘한 격자를 깔고 셰이더에서 두 겹으로 움직인다:
//   ① 정점을 낮은 주파수 사인파로 위아래로 흔들어 큰 물결이 실제로 흘러가게 하고(눈에 보이는 넘실거림),
//   ② 그보다 잔잔한 고주파 잔물결은 정점을 움직이는 대신 법선만 흔들어 반짝임을 만든다
//      (정점으로 표현하려면 격자가 수십 배 촘촘해야 해서 무겁다 — 법선만 흔들면 공짜나 다름없다).
// 예전엔 범프맵 텍스처를 천천히 흘리기만 해서 물이 "정지 화면에 무늬만 지나가는" 느낌이었다(2026-12-06 교체).
const WATER_WAVE_UNIFORMS = []; // { value } — updateWater(dt)가 시간을 밀어 준다
function makeWaterMaterial() {
  const mat = new THREE.MeshStandardMaterial({
    color: 0xffffff, // 실제 색은 정점 색(가운데 짙은 파랑 ↔ 가장자리 옅은 청록)이 정한다
    vertexColors: true,
    roughness: 0.12, // 매끈 — 해 반사가 또렷하게 맺혀 물비늘이 생긴다
    metalness: 0.0, // 금속기가 있으면 하늘빛만 받아 거무죽죽해진다 — 물은 비금속
    // 물빛을 스스로도 조금 내게 해 둔다. 아침·흐린 날처럼 빛이 약할 때 수면이 시커멓게
    // 죽어 버려 "강처럼 안 보이던" 문제를 막는다(2026-12-07 사용자 보고).
    emissive: new THREE.Color(0x1b6fae),
    emissiveIntensity: 0.5,
    transparent: true,
    opacity: 0.92,
    side: THREE.DoubleSide, // 둔치에서 수면을 비스듬히 볼 때 뒷면이 뚫려 보이지 않게
  });
  const uTime = { value: 0 };
  WATER_WAVE_UNIFORMS.push(uTime);
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uTime = uTime;
    // 끼워 넣을 자리를 three 버전이 바꾸면 조용히 아무 일도 안 일어나니(물결이 사라진다) 기록해 둔다
    mat.userData.waveHook = {
      vs: shader.vertexShader.includes("#include <begin_vertex>"),
      fs: shader.fragmentShader.includes("#include <normal_fragment_begin>"),
    };
    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        `#include <common>
         varying vec3 vWaterWP;`
      )
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
         vWaterWP = (modelMatrix * vec4(transformed, 1.0)).xyz;`
      );
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
         uniform float uTime;
         varying vec3 vWaterWP;`
      )
      .replace(
        "#include <normal_fragment_begin>",
        `#include <normal_fragment_begin>
         {
           // 물결은 정점을 흔들지 않고 여기서 법선만 기울여 만든다 — 사인 여섯 번이라 비용이
           // 사실상 없고, 정점을 흔들 때처럼 수면을 촘촘히 쪼갤 필요도 없다(2026-12-08).
           // 서로 다른 방향·속도의 물결 세 겹이 겹쳐 흘러 같은 무늬가 반복돼 보이지 않는다.
           vec2 p = vWaterWP.xz;
           float t = uTime;
           float sx = 0.0, sz = 0.0;
           sx += cos(p.x * 0.9 + t * 1.10) * 0.085;          // 넓게 넘실대는 물결
           sz += cos(p.y * 0.8 - t * 0.95) * 0.080;
           sx += cos((p.x + p.y) * 1.7 + t * 1.70) * 0.055;  // 중간 물결
           sz += cos((p.y - p.x) * 1.5 - t * 1.45) * 0.050;
           sx += cos(p.x * 3.6 + t * 2.60) * 0.030;          // 잔물결(윤슬)
           sz += cos(p.y * 3.9 - t * 2.35) * 0.028;
           vec3 wn = normalize(vec3(-sx, 1.0, -sz));
           normal = normalize((viewMatrix * vec4(wn, 0.0)).xyz);
         }`
      );
  };
  return mat;
}
// ── 수면 메시 ──
// 물결을 셰이더(법선)로만 만들게 바꾼 뒤로는 정점이 촘촘할 이유가 없다 — 물가 쪽 색
// 그라데이션이 뭉개지지 않을 만큼만 쪼갠다(2026-12-08, 예전 12m·2만 삼각형에서 완화).
const WATER_TESS_EDGE_RAW = 28; // 삼각형 변이 이보다 길면 더 쪼갠다(raw m) — 우리집 근처 기준, 멀수록 크게
const WATER_MAX_TRIS = 6000; // 한 조각이 이 선을 넘으면 세분을 멈춘다
const WATER_FADE_RAW = 28; // 물가에서 이 거리(raw m) 안쪽까지만 얕은 물색
// 물가(수면이 땅·고수부지와 맞닿은 변)만 모은 격자 색인 — 하천 조각끼리 맞닿은 자른 선은 물가가 아니다.
// 조각마다 따로 재면 자른 선 양쪽 색이 달라지니, 모든 조각의 물가를 한데 모아 거리를 잰다.
function buildShoreIndex() {
  const CELL = 64, R = WATER_FADE_RAW;
  const cells = new Map();
  const segs = [];
  waterZoneInfo.forEach((wz) => {
    const P = wz.poly;
    for (let i = 0; i < P.length; i++) {
      if (wz.shore && !wz.shore[i]) continue;
      const a = P[i], b = P[(i + 1) % P.length];
      const si = segs.length;
      segs.push(a[0], a[1], b[0], b[1]);
      const x0 = Math.floor((Math.min(a[0], b[0]) - R) / CELL), x1 = Math.floor((Math.max(a[0], b[0]) + R) / CELL);
      const z0 = Math.floor((Math.min(a[1], b[1]) - R) / CELL), z1 = Math.floor((Math.max(a[1], b[1]) + R) / CELL);
      for (let gx = x0; gx <= x1; gx++) for (let gz = z0; gz <= z1; gz++) {
        const k = gx * 100003 + gz;
        let l = cells.get(k); if (!l) { l = []; cells.set(k, l); } l.push(si);
      }
    }
  });
  return (x, z) => {
    const l = cells.get(Math.floor(x / CELL) * 100003 + Math.floor(z / CELL));
    if (!l) return R;
    let best = R * R;
    for (const si of l) {
      const ax = segs[si], az = segs[si + 1], dx = segs[si + 2] - ax, dz = segs[si + 3] - az, l2 = dx * dx + dz * dz;
      const t = l2 > 1e-9 ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)) : 0;
      const ex = x - (ax + dx * t), ez = z - (az + dz * t), d2 = ex * ex + ez * ez;
      if (d2 < best) best = d2;
    }
    return Math.sqrt(best);
  };
}
// 수면 조각 하나를 잘게 나눈 삼각망으로 만들어 out(칸 저장소)에 덧붙인다 — 큰 물결(정점 변위)이 보이려면 정점이 충분해야 한다.
// 폴리곤을 그대로 삼각분할한 뒤 각 삼각형을 변 중점으로 4등분하는 식으로 재귀 세분한다(물가 경계선이 정확히 그대로 남는다).
// 꼭짓점마다 수면 높이가 다르다(하천은 하류로 갈수록 낮다) — 중점은 양 끝 높이의 평균이라 삼각형 안에서 평면으로 이어지고,
// 이웃 조각과 공유한 변 위의 점도 같은 높이가 돼 틈이 없다.
function appendWaterGeometry(wz, shoreDist, out) {
  const poly = wz.poly;
  if (!poly || poly.length < 3) return;
  const contour = poly.map(([x, z]) => new THREE.Vector2(x, z));
  const ring = poly.map(([x, z], i) => [x, z, wz.levels[i]]);
  if (THREE.ShapeUtils.isClockWise(contour)) { contour.reverse(); ring.reverse(); }
  let tris = THREE.ShapeUtils.triangulateShape(contour, []).map(([a, b, c]) => [ring[a], ring[b], ring[c]]);
  if (!tris.length) return;
  const lod = wz.cg ? 0 : riverLod(wz.dist ?? 0);
  // 물결 파장이 70m쯤이라 우리집 근처도 12m 삼각형이면 매끈하다(예전 6m는 한강 조각마다 4만 개였다)
  const edge = [WATER_TESS_EDGE_RAW, 40, Infinity][lod];
  const maxTris = [WATER_MAX_TRIS, 2000, 0][lod];
  for (let pass = 0; pass < 7; pass++) {
    const longest = tris.reduce((m, t) => {
      for (let i = 0; i < 3; i++) {
        const a = t[i], b = t[(i + 1) % 3];
        m = Math.max(m, Math.hypot(b[0] - a[0], b[1] - a[1]));
      }
      return m;
    }, 0);
    if (longest <= edge || tris.length * 4 > maxTris) break;
    const next = [];
    const md = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
    for (const [a, b, c] of tris) {
      const ab = md(a, b), bc = md(b, c), ca = md(c, a);
      next.push([a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]);
    }
    tris = next;
  }
  // 물빛: 가운데는 또렷한 강물 파랑, 물가는 얕아 보이는 밝은 청록. 너무 어둡게 잡으면 아침·흐린 날에
  // 수면이 잿빛으로 죽어 "강처럼 안 보인다" — 눈에 바로 파랗게 읽히는 밝기로 잡는다(2026-12-07).
  // 좁은 하천은 가운데까지 금방 닿으니 짙어지는 거리를 짧게 잡는다.
  const deep = WATER_DEEP_COLOR, shallow = WATER_SHALLOW_COLOR, tmp = new THREE.Color();
  const fade = wz.wide ? WATER_FADE_RAW : 7;
  const cache = new Map();
  const colAt = (x, z) => {
    const k = `${x},${z}`;
    let c = cache.get(k);
    if (!c) { tmp.copy(shallow).lerp(deep, Math.min(1, shoreDist(x, z) / fade)); c = [tmp.r, tmp.g, tmp.b]; cache.set(k, c); }
    return c;
  };
  const CELL = 1500;
  for (const t of tris) {
    const cx = (t[0][0] + t[1][0] + t[2][0]) / 3, cz = (t[0][1] + t[1][1] + t[2][1]) / 3;
    const key = Math.floor(cx / CELL) * 100003 + Math.floor(cz / CELL);
    let st = out.get(key);
    if (!st) { st = { pos: [], col: [], uv: [] }; out.set(key, st); }
    for (let k = 0; k < 3; k++) {
      const [x, z, y] = t[k];
      st.pos.push(x * WORLD_SCALE, y * WORLD_SCALE, z * WORLD_SCALE);
      const c = colAt(x, z);
      st.col.push(c[0], c[1], c[2]);
      st.uv.push(x / 10, z / 10);
    }
  }
}
const WATER_DEEP_COLOR = new THREE.Color(0x2f86cc), WATER_SHALLOW_COLOR = new THREE.Color(0x6fd3dd);
let waterMeshes = [];
function buildWaterSurfaces() {
  waterMeshes = [];
  WATER_WAVE_UNIFORMS.length = 0;
  if (!waterZoneInfo.length) return;
  const shoreDist = buildShoreIndex();
  const cells = new Map();
  waterZoneInfo.forEach((wz) => appendWaterGeometry(wz, shoreDist, cells));
  const mat = makeWaterMaterial(); // 모든 칸이 같은 재질(물결 시계 하나)
  for (const st of cells.values()) {
    if (!st.pos.length) continue;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(st.pos, 3));
    geo.setAttribute("color", new THREE.Float32BufferAttribute(st.col, 3));
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(st.uv, 2));
    // 수면은 거의 평평하니 법선은 전부 똑바로 위다. computeVertexNormals()에 맡기면 안 되는데,
    // 삼각분할은 (x, y) 평면에서 하고 우리는 그 y를 z에 꽂아 쓰므로 감기 방향이 뒤집혀 법선이
    // 아래를 향한다 — 그러면 빛을 뒤에서 받아 수면이 시커멓게 죽는다(2026-12-07 이 버그로 물이
    // 회녹색으로만 보였다). 파도 음영은 프래그먼트 셰이더가 법선을 흔들어 따로 만든다.
    const nrm = new Float32Array(st.pos.length);
    for (let i = 1; i < nrm.length; i += 3) nrm[i] = 1;
    geo.setAttribute("normal", new THREE.BufferAttribute(nrm, 3));
    geo.computeBoundingSphere();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.userData.noConform = true; // 수면 높이를 이미 직접 구워 넣었다 — 일반 지형 추종 대상이 아니다
    // 칸(1.5km)마다 따로 메시라 바운딩 구가 작다 — 화면 밖 칸은 그리지 않는다(예전엔 강 한 덩어리가 수 km라 컬링을 껐었다)
    mesh.receiveShadow = true;
    scene.add(mesh);
    waterMeshes.push(mesh);
  }
}
// 다리가 강(수면) 위를 지나는 구간에 일정 간격으로 교각(기둥)을 세운다 — 다리 상판(바닥 bakeBridgeDeckHeight와
// 같은 보간) 밑에서 강바닥(수면보다 조금 아래)까지.
function buildBridgePiers() {
  const PIER_SPACING = 40; // raw m — 한강 다리 경간 느낌(마포·원효대교는 이보다 훨씬 길지만 게임 축척에 맞춤)
  const FOOTING_DROP = 1.5; // 수면보다 더 내려가 박히는 여유(raw m)
  const pierMat = new THREE.MeshStandardMaterial({ color: 0xa8a59b, roughness: 0.88 });
  const cols = []; // { x, z, topY, botY, r }
  const caps = []; // { x, z, y(아래), yaw, len, h }
  ROAD_SEGMENTS.forEach((seg) => {
    if (!isDeckRoad(seg)) return;
    if (seg.bridge && !waterZoneInfo.length) return;
    const rawPts = roadPolyline(seg);
    if (rawPts.length < 2) return;
    let cum = 0;
    const dists = [0];
    for (let i = 1; i < rawPts.length; i++) { cum += Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]); dists.push(cum); }
    const total = cum || 1;
    const deck = bridgeDeckYFn(seg, total);
    const hw = deckHalfWidth(seg);
    const bottomOff = deckGirderDepth(seg) + 0.05; // 상판에서 거더 바닥까지
    const capH = Math.min(2.2, 1.2 + hw * 0.05);
    const nCol = hw > 13 ? 2 : 1;
    const colR = nCol === 2 ? Math.min(2.0, 1.1 + hw * 0.03) : Math.min(1.8, 1.0 + hw * 0.06);
    const spacing = seg.bridge ? PIER_SPACING : 26;
    const n = Math.max(1, Math.round(total / spacing));
    for (let k = 0; k < n; k++) {
      const d = ((k + 0.5) / n) * total;
      let i = 0;
      while (i < dists.length - 2 && dists[i + 1] < d) i++;
      const segLen = dists[i + 1] - dists[i] || 1e-6;
      const t = (d - dists[i]) / segLen;
      const ux = (rawPts[i + 1][0] - rawPts[i][0]) / segLen, uz = (rawPts[i + 1][1] - rawPts[i][1]) / segLen;
      const x = rawPts[i][0] + (rawPts[i + 1][0] - rawPts[i][0]) * t;
      const z = rawPts[i][1] + (rawPts[i + 1][1] - rawPts[i][1]) * t;
      const capTop = deck(d) / WORLD_SCALE - bottomOff;
      let botY = null;
      if (seg.bridge) {
        const lv = waterLevelAt(x, z);
        if (lv !== null) botY = lv - FOOTING_DROP; // 수면 위
        else if (inRiverArea(x, z)) botY = getTerrainY(x * WORLD_SCALE, z * WORLD_SCALE) / WORLD_SCALE - 0.5; // 고수부지 위
        if (botY === null) continue;
      } else {
        botY = getTerrainY(x * WORLD_SCALE, z * WORLD_SCALE) / WORLD_SCALE - 0.5;
      }
      if (capTop - capH - botY < 2) continue; // 땅에 거의 붙은 곳은 기둥이 필요 없다
      const yaw = Math.atan2(ux, uz);
      caps.push({ x, z, y: capTop - capH, yaw, len: Math.max(4, 2 * hw * (nCol === 2 ? 0.8 : 0.55)), h: capH, w: colR * 2 + 0.6 });
      const offs = nCol === 2 ? [-hw * 0.4, hw * 0.4] : [0];
      offs.forEach((o) => cols.push({ x: x - uz * o, z: z + ux * o, topY: capTop - capH + 0.2, botY, r: colR }));
    }
  });
  const dummy = new THREE.Object3D();
  if (cols.length) {
    const inst = new THREE.InstancedMesh(new THREE.CylinderGeometry(1, 1.08, 1, 16), pierMat, cols.length);
    cols.forEach((c, i) => {
      const h = Math.max(1, c.topY - c.botY);
      dummy.position.set(c.x * WORLD_SCALE, (c.botY + h / 2) * WORLD_SCALE, c.z * WORLD_SCALE);
      dummy.rotation.set(0, 0, 0);
      dummy.scale.set(c.r * WORLD_SCALE, h * WORLD_SCALE, c.r * WORLD_SCALE);
      dummy.updateMatrix();
      inst.setMatrixAt(i, dummy.matrix);
    });
    inst.instanceMatrix.needsUpdate = true;
    inst.castShadow = true;
    inst.receiveShadow = true;
    inst.userData.noConform = true;
    inst.userData.isBridgePier = true;
    scene.add(inst);
  }
  if (caps.length) {
    // 기둥머리(코핑): 길을 가로지르는 방향으로 넓게 — 아래쪽 모서리를 깎은 모양 대신 상자 둘(위 넓게·아래 좁게)
    const g1 = new THREE.BoxGeometry(1, 0.6, 1); g1.translate(0, 0.7, 0);
    const g2 = new THREE.BoxGeometry(0.7, 0.4, 1); g2.translate(0, 0.2, 0);
    const capGeo = mergeGeometries([g1, g2]);
    const inst = new THREE.InstancedMesh(capGeo, pierMat, caps.length);
    caps.forEach((c, i) => {
      dummy.position.set(c.x * WORLD_SCALE, c.y * WORLD_SCALE, c.z * WORLD_SCALE);
      dummy.rotation.set(0, c.yaw, 0);
      dummy.scale.set(c.len * WORLD_SCALE, c.h * WORLD_SCALE, c.w * WORLD_SCALE);
      dummy.updateMatrix();
      inst.setMatrixAt(i, dummy.matrix);
    });
    inst.instanceMatrix.needsUpdate = true;
    inst.castShadow = true;
    inst.receiveShadow = true;
    inst.userData.noConform = true;
    inst.userData.isBridgePier = true;
    scene.add(inst);
  }
}
// ── 다리 디자인(seg.bridgeStyle) — 맵 에디터에서 다리 도로를 골라 "🌉 다리 디자인"으로 정한다 ──
//  · girder(기본): 지금처럼 상판 + 상자형 거더 + 원형 교각(마포·원효대교)
//  · arch: 교각 사이마다 상판 위로 솟은 강철 아치 + 수직 행어(한강대교·동작대교 느낌)
//  · truss: 다리 양옆을 따라 철골 트러스 벽 + 머리 위 가로보(한강철교 느낌)
//  · cable: 가운데 A자 주탑에서 부채꼴로 내려오는 케이블(사장교 — 올림픽대교 느낌)
//  · rainbow: 기본 거더교 옆면에 무지개 띠 조명(밤에 빛난다 — 반포대교 느낌)
// 모든 부재는 단위 상자 하나를 늘려 쓰는 인스턴스 메시라 디자인마다 드로우콜은 한두 개뿐이다.
const BRIDGE_STYLES = ["girder", "arch", "truss", "cable", "rainbow"];
function bridgeStyleOf(seg) {
  return BRIDGE_STYLES.includes(seg.bridgeStyle) ? seg.bridgeStyle : "girder";
}
function buildBridgeSuperstructures() {
  const W = WORLD_SCALE;
  const beams = { arch: [], truss: [], cable: [], pylon: [] }; // [x0,y0,z0, x1,y1,z1, 두께(raw)] — 좌표는 raw
  const rainbowSegs = [];
  ROAD_SEGMENTS.forEach((seg) => {
    if (!seg.bridge) return;
    const style = bridgeStyleOf(seg);
    if (style === "girder") return;
    const rawPts = roadPolyline(seg);
    if (rawPts.length < 2) return;
    const dists = [0];
    for (let i = 1; i < rawPts.length; i++) dists.push(dists[i - 1] + Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]));
    const total = dists[dists.length - 1];
    if (total < 12) return;
    if (style === "rainbow") { rainbowSegs.push({ seg, rawPts, total }); return; }
    const deck = bridgeDeckYFn(seg, total);
    const surf = surfaceYFor(seg);
    const hw = deckHalfWidth(seg) + 0.5;
    // 길을 따라 d(raw)만큼 간 자리에서 옆으로 o(raw)만큼 비킨 점, 상판 윗면 높이(raw) + h
    const at = (d, o, h) => {
      d = Math.max(0, Math.min(total, d));
      let i = 0;
      while (i < dists.length - 2 && dists[i + 1] < d) i++;
      const L = dists[i + 1] - dists[i] || 1e-6, t = (d - dists[i]) / L;
      const ux = (rawPts[i + 1][0] - rawPts[i][0]) / L, uz = (rawPts[i + 1][1] - rawPts[i][1]) / L;
      const x = rawPts[i][0] + (rawPts[i + 1][0] - rawPts[i][0]) * t - uz * o;
      const z = rawPts[i][1] + (rawPts[i + 1][1] - rawPts[i][1]) * t + ux * o;
      return [x, (deck(d) + surf) / W + h, z];
    };
    const beam = (list, a, b, th) => list.push([...a, ...b, th]);
    if (style === "arch") {
      // 교각과 같은 간격(buildBridgePiers의 40m)으로 경간을 나누고, 경간마다 아치 하나씩
      const n = Math.max(1, Math.round(total / 40));
      const spans = [];
      if (n === 1) spans.push([total * 0.08, total * 0.92]);
      else for (let k = 0; k < n - 1; k++) spans.push([((k + 0.5) / n) * total, ((k + 1.5) / n) * total]);
      spans.forEach(([d0, d1]) => {
        const span = d1 - d0, H = Math.min(16, Math.max(6, span * 0.2)), N = 14;
        [-1, 1].forEach((side) => {
          const o = side * hw;
          let prev = at(d0, o, 0);
          for (let k = 1; k <= N; k++) {
            const u = k / N, cur = at(d0 + span * u, o, H * 4 * u * (1 - u));
            beam(beams.arch, prev, cur, 0.9);
            prev = cur;
          }
          for (let dd = 4; dd < span - 3; dd += 4) { // 수직 행어
            const u = dd / span;
            beam(beams.cable, at(d0 + dd, o, 0.4), at(d0 + dd, o, H * 4 * u * (1 - u)), 0.12);
          }
          beam(beams.arch, at(d0, o, 0), at(d1, o, 0), 0.7); // 아치를 잇는 아래 현(타이)
        });
        // 아치 꼭대기끼리 잇는 가로보(가운데 몇 개)
        for (const u of [0.35, 0.5, 0.65]) {
          const h = H * 4 * u * (1 - u);
          if (h > 5.5) beam(beams.arch, at(d0 + span * u, -hw, h), at(d0 + span * u, hw, h), 0.5);
        }
      });
    } else if (style === "truss") {
      const H = 7, P = 6; // 높이·패널 길이(raw)
      const d0 = 1.5, d1 = total - 1.5, n = Math.max(2, Math.round((d1 - d0) / P));
      const step = (d1 - d0) / n;
      [-1, 1].forEach((side) => {
        const o = side * hw;
        for (let k = 0; k < n; k++) {
          const a = d0 + k * step, b = a + step;
          beam(beams.truss, at(a, o, H), at(b, o, H), 0.55); // 윗 현
          beam(beams.truss, at(a, o, 0.2), at(b, o, 0.2), 0.55); // 아랫 현
          beam(beams.truss, at(a, o, 0.2), at(a, o, H), 0.4); // 수직재
          beam(beams.truss, k % 2 ? at(a, o, 0.2) : at(a, o, H), k % 2 ? at(b, o, H) : at(b, o, 0.2), 0.35); // 사재(지그재그)
        }
        beam(beams.truss, at(d1, o, 0.2), at(d1, o, H), 0.4);
      });
      for (let k = 0; k <= n; k += 2) { const d = d0 + k * step; beam(beams.truss, at(d, -hw, H), at(d, hw, H), 0.4); } // 머리 위 가로보
    } else if (style === "cable") {
      const mid = total / 2, Hp = Math.min(55, Math.max(18, total * 0.28));
      const top = at(mid, 0, Hp);
      // A자 주탑: 다리 양옆 아래(상판 밑 거더까지)에서 가운데 꼭대기로 모이는 두 다리 + 가로보
      [-1, 1].forEach((side) => beam(beams.pylon, at(mid, side * (hw + 0.6), -deckGirderDepth(seg)), top, 2.0));
      beam(beams.pylon, at(mid, -(hw + 0.6) * 0.62, Hp * 0.38), at(mid, (hw + 0.6) * 0.62, Hp * 0.38), 1.4);
      beam(beams.pylon, top, at(mid, 0, Hp + 4), 1.4);
      const m = Math.max(2, Math.min(10, Math.floor((mid - 6) / 7)));
      for (let i = 1; i <= m; i++) {
        const off = (i / m) * (mid - 5);
        const ty = Hp - 1 - (m - i) * Math.min(1.6, (Hp * 0.45) / m);
        [-1, 1].forEach((dir) => [-1, 1].forEach((side) => {
          beam(beams.cable, at(mid, side * 0.8, ty), at(mid + dir * off, side * hw, 0.3), 0.14);
        }));
      }
    }
  });
  const mats = {
    arch: new THREE.MeshStandardMaterial({ color: 0xd8dde3, roughness: 0.5, metalness: 0.45 }),
    truss: new THREE.MeshStandardMaterial({ color: 0x4f6f63, roughness: 0.6, metalness: 0.35 }),
    cable: new THREE.MeshStandardMaterial({ color: 0xf2f2f0, roughness: 0.4, metalness: 0.5 }),
    pylon: new THREE.MeshStandardMaterial({ color: 0xe6e4de, roughness: 0.75 }),
  };
  const unit = new THREE.BoxGeometry(1, 1, 1);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), mid = new THREE.Vector3();
  const zAxis = new THREE.Vector3(0, 0, 1), dir = new THREE.Vector3();
  Object.entries(beams).forEach(([k, list]) => {
    if (!list.length) return;
    const inst = new THREE.InstancedMesh(unit, mats[k], list.length);
    list.forEach(([x0, y0, z0, x1, y1, z1, th], i) => {
      dir.set((x1 - x0) * W, (y1 - y0) * W, (z1 - z0) * W);
      const len = dir.length() || 1e-6;
      q.setFromUnitVectors(zAxis, dir.normalize());
      mid.set((x0 + x1) * 0.5 * W, (y0 + y1) * 0.5 * W, (z0 + z1) * 0.5 * W);
      sc.set(th * W, th * W, len + th * W * 0.5);
      m4.compose(mid, q, sc);
      inst.setMatrixAt(i, m4);
    });
    inst.instanceMatrix.needsUpdate = true;
    inst.castShadow = k !== "cable";
    inst.receiveShadow = true;
    inst.userData.noConform = true;
    inst.userData.noCollide = true;
    scene.add(inst);
  });
  // 무지개 조명교: 상판 옆면(슬래브 가장자리 바로 바깥)에 빨·주·노·초·파·보 띠 — 스스로 빛나서 밤에 또렷하다
  if (rainbowSegs.length) {
    const cols = [0xff4d4d, 0xff9b3d, 0xffe14d, 0x4ddb6a, 0x4da6ff, 0xa66bff];
    const bandMats = cols.map((c) => new THREE.MeshStandardMaterial({ color: c, emissive: c, emissiveIntensity: 0.65, roughness: 0.6 }));
    rainbowSegs.forEach(({ seg, rawPts, total }) => {
      const deck = bridgeDeckYFn(seg, total);
      const surf = surfaceYFor(seg);
      const baseY = (d) => deck(d) + surf;
      const hw = deckHalfWidth(seg);
      const bandH = 0.32;
      [-1, 1].forEach((side) => cols.forEach((_, k) => {
        const y1 = -0.12 - k * bandH, y0 = y1 - bandH;
        const m = buildWallStrip(rawPts, side * (hw + 0.45), 0.06, y0, y1, baseY, bandMats[k]);
        if (m) { m.castShadow = false; m.userData.noCollide = true; }
      }));
    });
  }
}
function updateWater(dt) {
  if (!WATER_WAVE_UNIFORMS.length) return;
  for (const u of WATER_WAVE_UNIFORMS) u.value = (u.value + dt) % 10000;
}

// ════════════════════════════════════════════════════════════════════════════
// ── 동네를 좀 더 실제처럼 보이게 하는 값싼 연출 세 가지 (2026-12-08) ──
// 전부 인스턴스 메시 하나씩이라 드로우콜은 3개만 늘고, 매 프레임 계산은 없다.
// 광원은 하나도 안 쓴다(가로등·창문 조명을 뺀 기존 방침 그대로).
// ════════════════════════════════════════════════════════════════════════════

// 가운데가 검고 가장자리로 갈수록 투명해지는 원 — 접지 그림자용
let _blobShadowTex = null;
function getBlobShadowTexture() {
  if (_blobShadowTex) return _blobShadowTex;
  const S = 128;
  const c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d");
  const grd = g.createRadialGradient(S / 2, S / 2, 0, S / 2, S / 2, S / 2);
  grd.addColorStop(0, "rgba(0,0,0,0.5)");
  grd.addColorStop(0.55, "rgba(0,0,0,0.28)");
  grd.addColorStop(1, "rgba(0,0,0,0)");
  g.fillStyle = grd;
  g.fillRect(0, 0, S, S);
  _blobShadowTex = new THREE.CanvasTexture(c);
  return _blobShadowTex;
}
// 건물·나무가 땅에 "떠 있는" 느낌을 없앤다 — 밑에 부드러운 어두운 판을 깔아 가라앉혀 준다.
// 진짜 그림자가 아니라 늘 같은 자리에 있는 얼룩이라 해가 움직여도 다시 계산하지 않는다.
function buildContactShadows() {
  const items = [];
  PLACES.forEach((place) => {
    if (place.type === "버스정류장") return;
    const style = TYPE_STYLE[place.type] || TYPE_STYLE["기타"];
    const fo = BUILDING_FOOTPRINT_OVERRIDE[place.id];
    const w = (fo ? fo[0] : style.w) * WORLD_SCALE;
    const d = (fo ? fo[1] : style.d) * WORLD_SCALE;
    const rot = place.rotationDeg != null ? THREE.MathUtils.degToRad(place.rotationDeg) : place.diagonal ? Math.PI / 4 : 0;
    items.push({ x: place.x * WORLD_SCALE, z: place.z * WORLD_SCALE, w: w * 1.25, d: d * 1.25, rot });
  });
  TREES.forEach(([rawX, rawZ]) => {
    const r = 1.9 * WORLD_SCALE;
    items.push({ x: rawX * WORLD_SCALE, z: rawZ * WORLD_SCALE, w: r * 2, d: r * 2, rot: 0 });
  });
  if (!items.length) return;
  const mat = new THREE.MeshBasicMaterial({
    map: getBlobShadowTexture(),
    transparent: true,
    depthWrite: false,
    opacity: 0.85,
  });
  const geo = new THREE.PlaneGeometry(1, 1);
  geo.rotateX(-Math.PI / 2);
  const inst = new THREE.InstancedMesh(geo, mat, items.length);
  const dummy = new THREE.Object3D();
  items.forEach((it, i) => {
    // 지형이 아니라 "그 자리에서 실제로 발이 닿는 높이" 위에 깐다 — 도로·보도는 지형보다
    // 위에 얹혀 있어서 지형 높이에 깔면 포장 아래로 숨어 안 보인다(2026-12-08에 겪음).
    dummy.position.set(it.x, groundHeightAt(it.x, it.z) + 0.014, it.z);
    dummy.rotation.set(0, it.rot, 0);
    dummy.scale.set(it.w, 1, it.d);
    dummy.updateMatrix();
    inst.setMatrixAt(i, dummy.matrix);
  });
  inst.instanceMatrix.needsUpdate = true;
  inst.renderOrder = 1; // 도로·보도 위에 얹힌다
  inst.userData.noConform = true;
  scene.add(inst);
}

// 안개 너머 먼 도시 실루엣 — 세상이 안개로 그냥 끝나 버리지 않게 지평선에 낮은 스카이라인을 두른다.
// 하늘처럼 카메라를 따라다니고 안개를 안 먹는다. 원통 하나라 드로우콜 1개.
let distantSkyline = null;
function buildDistantSkyline() {
  const W = 2048, H = 256;
  const c = document.createElement("canvas");
  c.width = W; c.height = H;
  const g = c.getContext("2d");
  g.clearRect(0, 0, W, H);
  let seed = 20261208;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; };
  // 뒤쪽(옅고 낮은) → 앞쪽(짙고 높은) 두 겹으로 겹쳐 깊이가 있어 보이게
  [{ a: 0.3, hi: 0.42, w: 46 }, { a: 0.55, hi: 0.66, w: 34 }].forEach((layer) => {
    g.fillStyle = `rgba(104,124,150,${layer.a})`;
    let x = -20;
    while (x < W + 20) {
      const bw = layer.w * (0.5 + rnd());
      const bh = H * layer.hi * (0.35 + rnd() * 0.65);
      g.fillRect(x, H - bh, bw, bh);
      // 옥탑·물탱크처럼 윗부분을 조금 들쭉날쭉하게
      if (rnd() > 0.68) g.fillRect(x + bw * 0.3, H - bh - H * 0.05 * rnd(), bw * 0.3, H * 0.06);
      x += bw + 2 + rnd() * 10;
    }
  });
  // 아래쪽은 안개에 잠기도록 서서히 투명하게
  const fade = g.createLinearGradient(0, H * 0.55, 0, H);
  fade.addColorStop(0, "rgba(0,0,0,0)");
  fade.addColorStop(1, "rgba(0,0,0,1)");
  g.globalCompositeOperation = "destination-out";
  g.fillStyle = fade;
  g.fillRect(0, H * 0.55, W, H * 0.45);
  g.globalCompositeOperation = "source-over";
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.repeat.x = 3;
  const R = 243, HH = 34; // 하늘 구(250) 바로 안쪽
  const geo = new THREE.CylinderGeometry(R, R, HH, 48, 1, true);
  const mat = new THREE.MeshBasicMaterial({
    map: tex,
    transparent: true,
    depthWrite: false,
    fog: false, // 안개 너머에 있는 것처럼 — 안개를 먹으면 통째로 사라진다
    side: THREE.BackSide,
  });
  distantSkyline = new THREE.Mesh(geo, mat);
  distantSkyline.renderOrder = -0.5; // 하늘(-1) 바로 다음
  distantSkyline.frustumCulled = false;
  scene.add(distantSkyline);
  // 시간대에 맞춰 색을 하늘 지평선색 쪽으로 물들인다(밤엔 어둡고 푸르게)
  const tintSkyline = () => {
    if (!distantSkyline) return;
    distantSkyline.material.color.copy(SKY_HORIZON_COLOR).multiplyScalar(0.92).addScalar(0.06);
  };
  timeListeners.push(tintSkyline);
  tintSkyline();
}

function makeParkFoliageMaterial() {
  return new THREE.MeshStandardMaterial({
    map: getParkFoliageTexture(),
    roughness: 0.96,
    metalness: 0.0,
    polygonOffset: true,
    polygonOffsetFactor: 1,
    polygonOffsetUnits: 1,
    // 다각형 공원(PARKS의 pts)은 맵에디터에서 찍은 꼭짓점 순서(시계/반시계)를 게임이 보장하지 않으므로
    // 앞면만 그리면 뒤집힌 경우 하늘에서 안 보일 수 있다 — 양면으로 둬서 어느 방향이든 보이게 한다.
    side: THREE.DoubleSide,
  });
}

// 공원(PARKS): 바닥을 초록 잔디로 칠한 구역 — 지도 이미지(y=-0.025)보다는 위, 도로
// (y≈0.005~0.006)보다는 아래에 깔아서 도로가 공원 위를 지나가도 도로가 보이게 한다.
// pts(다각형, map_editor.html의 "🌳 공원 구역(다각형)")가 있으면 그 모양대로, 없으면(예전 데이터)
// 가로세로 직사각형(x,z,w,d,rotationDeg)으로 깐다.
// ── 바닥 구역(GROUND_ZONES) ──────────────────────────────────────
// 다각형으로 범위를 그려 두면 그 안의 바닥 재질이 바뀐다. 경복궁처럼 "가운데는 판석 길,
// 좌우는 흙마당, 근정전 앞은 박석" 하고 꾸밀 때 쓴다.
//   dirt   : 흙마당(마사토) — 광화문~흥례문 좌우처럼 다져진 흙바닥
//   bakseok: 박석(薄石) — 근정전 조정에 깐 울퉁불퉁한 돌바닥. 어도보다 밝고 결이 거칠다
// 길(어도)은 도로로 그린다(ROAD_SEGMENTS 에 kind:"palace") — 여기는 "면"만 맡는다.
// 평평하게 만들어 두면 conformToTerrain이 지형에 붙여 주므로 높이는 신경 쓰지 않는다.
const GROUND_ZONE_TILE_RAW = { dirt: 9, bakseok: 6 };
const groundZoneTextures = {};
function getGroundZoneTexture(kind) {
  if (groundZoneTextures[kind]) return groundZoneTextures[kind];
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const g = c.getContext("2d");
  let seed = kind === "dirt" ? 51217 : 7731;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  if (kind === "dirt") {
    // 마사토 흙마당: 밝은 모래흙 바탕에 잔 알갱이와 옅은 얼룩
    g.fillStyle = "#c8b79a";
    g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 260; i++) { // 옅은 얼룩(밟혀 다져진 자리)
      g.fillStyle = `rgba(${150 + rnd() * 40 | 0}, ${132 + rnd() * 36 | 0}, ${104 + rnd() * 30 | 0}, 0.18)`;
      const r = 10 + rnd() * 34;
      g.beginPath(); g.arc(rnd() * 256, rnd() * 256, r, 0, Math.PI * 2); g.fill();
    }
    for (let i = 0; i < 2600; i++) { // 잔 알갱이
      g.fillStyle = rnd() < 0.5 ? "rgba(255,248,232,0.5)" : "rgba(108,92,70,0.42)";
      g.fillRect(rnd() * 256, rnd() * 256, 1.4, 1.4);
    }
  } else {
    // 박석(薄石): 크기·모양이 제각각인 돌을 맞물려 깐 바닥.
    // 멀리서도 "돌을 깔았다"가 분명히 보이도록 줄눈을 짙게 깔고, 돌마다 밝기를 넓게 흩뜨린 뒤
    // 위쪽 모서리는 밝게·아래쪽은 어둡게 칠해 도톰한 느낌을 준다.
    g.fillStyle = "#6f6d67";          // 줄눈(짙은 회색) — 돌 사이가 또렷하게 갈라져 보인다
    g.fillRect(0, 0, 256, 256);
    const cols = ["#a9a69d", "#b6b3aa", "#9c998f", "#c0bcb2", "#aeaba1", "#b9b6ac", "#939087", "#c7c3b8"];
    const N = 7, cell = 256 / N;
    const jx = [], jz = [];
    for (let r = 0; r <= N; r++) {
      jx.push([]); jz.push([]);
      for (let q = 0; q <= N; q++) {
        jx[r].push(q * cell + (rnd() - 0.5) * cell * 0.6);
        jz[r].push(r * cell + (rnd() - 0.5) * cell * 0.6);
      }
    }
    for (let r = 0; r < N; r++) for (let q = 0; q < N; q++) {
      const ax = jx[r][q], az = jz[r][q];
      const bx = jx[r][q + 1], bz = jz[r][q + 1];
      const cx2 = jx[r + 1][q + 1], cz2 = jz[r + 1][q + 1];
      const dx = jx[r + 1][q], dz2 = jz[r + 1][q];
      const base = cols[Math.floor(rnd() * cols.length)];
      const path = () => {
        g.beginPath(); g.moveTo(ax, az); g.lineTo(bx, bz); g.lineTo(cx2, cz2); g.lineTo(dx, dz2); g.closePath();
      };
      // 돌 몸통 — 위가 밝고 아래가 어두운 결(도톰해 보이게)
      const grad = g.createLinearGradient(0, az, 0, cz2);
      grad.addColorStop(0, base);
      grad.addColorStop(1, "rgba(0,0,0,0.001)");
      path(); g.fillStyle = base; g.fill();
      path(); g.fillStyle = grad; g.globalAlpha = 1; g.fill();
      path(); g.fillStyle = "rgba(0,0,0,0.13)"; g.globalAlpha = 0.5; g.fill(); g.globalAlpha = 1;
      path(); g.fillStyle = base; g.globalAlpha = 0.72; g.fill(); g.globalAlpha = 1;
      // 돌 테두리 — 줄눈 쪽으로 한 번 더 어둡게 눌러 경계를 또렷하게
      path(); g.strokeStyle = "rgba(60,58,54,0.55)"; g.lineWidth = 2.2; g.stroke();
      // 윗 모서리 하이라이트
      g.beginPath(); g.moveTo(ax, az); g.lineTo(bx, bz);
      g.strokeStyle = "rgba(255,255,250,0.30)"; g.lineWidth = 1.6; g.stroke();
      // 돌 표면 잔 알갱이
      for (let k = 0; k < 10; k++) {
        const t1 = rnd(), t2 = rnd();
        const px = ax + (bx - ax) * t1 + (dx - ax) * t2;
        const pz = az + (bz - az) * t1 + (dz2 - az) * t2;
        g.fillStyle = rnd() < 0.5 ? "rgba(255,255,255,0.20)" : "rgba(40,38,34,0.20)";
        g.fillRect(px, pz, 1.6, 1.6);
      }
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  groundZoneTextures[kind] = tex;
  return tex;
}
const groundZoneMats = {};
function groundZoneMaterial(kind) {
  if (!groundZoneMats[kind]) {
    groundZoneMats[kind] = new THREE.MeshStandardMaterial({ map: getGroundZoneTexture(kind), roughness: 1 });
  }
  return groundZoneMats[kind];
}
const GROUND_ZONE_Y = 0.012;     // 지형 바로 위 — 도로(0.03)보다 낮아서 어도가 그 위에 덮인다
const GROUND_ZONE_EDGE_RAW = 6;  // 삼각형 한 변이 이보다 길면 쪼갠다(지형 굴곡을 따라가게)
// 삼각형을 변 길이가 짧아질 때까지 반씩 쪼갠다 — 공용 conformToTerrain에 맡기면 궁궐 마당처럼
// 큰 사각형 하나가 수만 개로 불어나 첫 로딩이 멈춘다. 여기서 필요한 만큼만 나누고 높이도 직접 굽는다.
function splitTriRaw(a, b, c, maxEdge, out) {
  const ab = Math.hypot(a[0] - b[0], a[1] - b[1]);
  const bc = Math.hypot(b[0] - c[0], b[1] - c[1]);
  const ca = Math.hypot(c[0] - a[0], c[1] - a[1]);
  const longest = Math.max(ab, bc, ca);
  if (longest <= maxEdge || out.length > 20000) { out.push([a, b, c]); return; }
  const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
  if (longest === ab) { const m = mid(a, b); splitTriRaw(a, m, c, maxEdge, out); splitTriRaw(m, b, c, maxEdge, out); }
  else if (longest === bc) { const m = mid(b, c); splitTriRaw(a, m, c, maxEdge, out); splitTriRaw(a, b, m, maxEdge, out); }
  else { const m = mid(c, a); splitTriRaw(a, b, m, maxEdge, out); splitTriRaw(m, b, c, maxEdge, out); }
}
function buildGroundZones() {
  GROUND_ZONES.forEach((zone) => {
    const kind = zone.kind === "bakseok" ? "bakseok" : "dirt";
    const raw = zone.pts.map(([x, z]) => [x, z]);
    const contour = raw.map(([x, z]) => new THREE.Vector2(x, z));
    if (THREE.ShapeUtils.isClockWise(contour)) { contour.reverse(); raw.reverse(); }
    const tris = THREE.ShapeUtils.triangulateShape(contour, []);
    if (!tris.length) return;
    const fine = [];
    tris.forEach(([ia, ib, ic]) => splitTriRaw(raw[ia], raw[ib], raw[ic], GROUND_ZONE_EDGE_RAW, fine));
    const tile = GROUND_ZONE_TILE_RAW[kind];
    const positions = [], uvs = [];
    const yCache = new Map();
    const yAt = (x, z) => {                       // 같은 꼭짓점은 한 번만 지형을 묻는다
      const k = x.toFixed(2) + "," + z.toFixed(2);
      let y = yCache.get(k);
      if (y === undefined) { y = getTerrainY(x * WORLD_SCALE, z * WORLD_SCALE); yCache.set(k, y); }
      return y;
    };
    fine.forEach((t) => t.forEach(([x, z]) => {
      positions.push(x * WORLD_SCALE, yAt(x, z) + GROUND_ZONE_Y, z * WORLD_SCALE);
      uvs.push(x / tile, z / tile);
    }));
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, groundZoneMaterial(kind));
    mesh.receiveShadow = true;
    mesh.renderOrder = -1;
    mesh.userData.noCollide = true;    // 바닥 그림일 뿐 — 벽·밟는 면 계산에서 뺀다
    mesh.userData.noConform = true;    // 높이를 직접 구워 넣었다
    mesh.userData.noTerrainTess = true;
    scene.add(mesh);
    console.info(`[바닥] ${zone.name || kind} — 삼각형 ${fine.length}개`);
  });
}

// ── 궁궐 관람객이 돌아다닐 길 ──────────────────────────────────────
// 경복궁은 관광지라 길가보다 사람이 많고, 보도만 따라 줄지어 걷는 게 아니라 마당 전체를
// 자유롭게 돌아다닌다. 그래서 바닥 구역(흙마당·박석) 안을 가로지르는 길을 무작위로 여럿
// 깔아 둔다 — 행인은 pedPaths 위에서 생기므로, 길이 그물처럼 깔리면 마당 전체에 퍼진다.
// 가운데 어도(kind:"palace")에도 길을 하나 깔아 사람이 걸어 다니게 한다.
const PALACE_PATHS_PER_ZONE = 22;  // 구역 하나에 까는 가로지르기 길 수
function buildPalaceVisitorPaths() {
  const sampleStep = 3.2 * WORLD_SCALE;
  const pushPath = (ptsW, width) => {
    if (ptsW.length < 2) return;
    const cum = [0];
    for (let i = 1; i < ptsW.length; i++) cum.push(cum[i - 1] + Math.hypot(ptsW[i][0] - ptsW[i - 1][0], ptsW[i][1] - ptsW[i - 1][1]));
    pedPaths.push({
      pts: ptsW, ys: ptsW.map(([x, z]) => getTerrainY(x, z) + GROUND_ZONE_Y),
      cum, len: cum[cum.length - 1], w: width,
    });
  };
  const sampleLine = (ax, az, bx, bz) => {           // raw 좌표 두 점을 잇는 폴리라인(월드)
    const n = Math.max(2, Math.ceil(Math.hypot(bx - ax, bz - az) * WORLD_SCALE / sampleStep));
    const out = [];
    for (let i = 0; i <= n; i++) {
      const t = i / n;
      out.push([(ax + (bx - ax) * t) * WORLD_SCALE, (az + (bz - az) * t) * WORLD_SCALE]);
    }
    return out;
  };
  let made = 0;
  for (const zone of GROUND_ZONES) {
    const xs = zone.pts.map((q) => q[0]), zs = zone.pts.map((q) => q[1]);
    const minX = Math.min(...xs), maxX = Math.max(...xs), minZ = Math.min(...zs), maxZ = Math.max(...zs);
    const inside = () => {                            // 구역 안 아무 점이나
      for (let t = 0; t < 40; t++) {
        const x = minX + Math.random() * (maxX - minX);
        const z = minZ + Math.random() * (maxZ - minZ);
        if (pointInPolygon(x * WORLD_SCALE, z * WORLD_SCALE, zone.pts.map(([a, b]) => [a * WORLD_SCALE, b * WORLD_SCALE]))) return [x, z];
      }
      return null;
    };
    for (let i = 0; i < PALACE_PATHS_PER_ZONE; i++) {
      const a = inside(), b = inside();
      if (!a || !b) continue;
      if (Math.hypot(b[0] - a[0], b[1] - a[1]) < 12) continue;  // 너무 짧은 건 건너뛴다
      pushPath(sampleLine(a[0], a[1], b[0], b[1]), 6);
      made++;
    }
  }
  for (const seg of ROAD_SEGMENTS) {                  // 어도 가운데를 따라 한 줄
    if (seg.kind !== "palace") continue;
    pushPath(sampleLine(seg.a[0], seg.a[1], seg.b[0], seg.b[1]), seg.width || 8);
    made++;
  }
  if (made) console.info(`[궁궐] 관람객이 다닐 길 ${made}줄 깔았다`);
}

function buildParks() {
  const mat = makeParkFoliageMaterial();
  const TILE_RAW = 24;
  PARKS.forEach((park) => {
    if (park.pts && park.pts.length >= 3) {
      const raw = park.pts.map(([x, z]) => [x, z]);
      const contour = raw.map(([x, z]) => new THREE.Vector2(x, z));
      if (THREE.ShapeUtils.isClockWise(contour)) { contour.reverse(); raw.reverse(); }
      const tris = THREE.ShapeUtils.triangulateShape(contour, []);
      if (!tris.length) return;
      const positions = [], uvs = [];
      tris.forEach(([ia, ib, ic]) => {
        [ia, ib, ic].forEach((idx) => {
          const [x, z] = raw[idx];
          positions.push(x * WORLD_SCALE, 0, z * WORLD_SCALE);
          uvs.push(x / TILE_RAW, z / TILE_RAW);
        });
      });
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
      geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
      geo.computeVertexNormals();
      const mesh = new THREE.Mesh(geo, mat);
      mesh.position.y = glbTerrain ? 0.015 : -0.01;
      mesh.receiveShadow = true;
      mesh.renderOrder = -1;
      scene.add(mesh);
      return;
    }
    const geo = new THREE.PlaneGeometry(park.w * WORLD_SCALE, park.d * WORLD_SCALE);
    geo.rotateX(-Math.PI / 2);
    const uv = geo.attributes.uv;
    for (let i = 0; i < uv.count; i++) {
      uv.setXY(i, (uv.getX(i) * park.w) / TILE_RAW, (uv.getY(i) * park.d) / TILE_RAW);
    }
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(park.x * WORLD_SCALE, glbTerrain ? 0.015 : -0.01, park.z * WORLD_SCALE);
    mesh.rotation.y = park.rotationDeg ? THREE.MathUtils.degToRad(park.rotationDeg) : 0;
    mesh.receiveShadow = true;
    mesh.renderOrder = -1;
    scene.add(mesh);
  });
}

// 금호파크힐스 바깥쪽 빈 녹지(101동 주변·신금호공원·북서 외곽 녹지)에만 가볍게 공원 잔디 바닥을 깐다.
// place_금파힐통합.glb 데크 아래에는 중복으로 깔지 않아 과부하와 바닥 뚫림을 방지한다.
function buildParkHillsGreenGround() {
  const W = WORLD_SCALE;
  const TILE_RAW = 24;
  const mat = makeParkFoliageMaterial();
  const pockets = [
    // 1) 101동 및 정문 서측 녹지 (통합 데크 서남 경계 바깥쪽만)
    [
      [-400.5, 153.3],
      [-426.0, 127.0],
      [-415.0, 72.0],
      [-375.0, 38.0],
      [-345.0, 12.0],
      [-341.0, 62.0],
      [-345.5, 91.4],
      [-336.0, 148.2],
      [-365.0, 154.0],
    ],
    // 2) 신금호공원 (109~111동 남측 공원 구역)
    [
      [-334.3, 149.4],
      [-283.3, 151.6],
      [-278.6, 124.9],
      [-145.8, 132.4],
      [-120.0, 138.0],
      [-159.1, 212.0],
      [-235.0, 198.0],
      [-315.0, 176.0],
    ],
    // 3) 북서측 외곽 녹지 완충지대 (통합 상단 데크 북서 경계 바깥쪽만)
    [
      [-341.0, 10.0],
      [-305.0, -55.0],
      [-255.0, -145.0],
      [-215.0, -172.0],
      [-231.0, -153.7],
      [-240.0, -146.9],
      [-226.1, -117.6],
      [-254.4, -90.4],
      [-288.9, -37.7],
      [-340.2, 6.6],
    ],
  ];

  const posArr = [];
  const uvArr = [];
  const MAX_EDGE_W = 28 * W;
  const emitTri = (ax, az, bx, bz, cx, cz, depth) => {
    const ab = Math.hypot(bx - ax, bz - az);
    const bc = Math.hypot(cx - bx, cz - bz);
    const ca = Math.hypot(ax - cx, az - cz);
    const m = Math.max(ab, bc, ca);
    if (m <= MAX_EDGE_W || depth >= 4) {
      if (
        parkHillsWalkHeightAt(ax, az) !== null ||
        parkHillsWalkHeightAt(bx, bz) !== null ||
        parkHillsWalkHeightAt(cx, cz) !== null ||
        parkHillsWalkHeightAt((ax + bx + cx) / 3, (az + bz + cz) / 3) !== null
      ) {
        return;
      }
      const cross = (bx - ax) * (cz - az) - (bz - az) * (cx - ax);
      const pts = cross < 0
        ? [[ax, az], [bx, bz], [cx, cz]]
        : [[ax, az], [cx, cz], [bx, bz]];
      for (const [px, pz] of pts) {
        posArr.push(px, 0, pz);
        uvArr.push(px / (TILE_RAW * W), pz / (TILE_RAW * W));
      }
      return;
    }
    if (m === ab) {
      const mx = (ax + bx) * 0.5, mz = (az + bz) * 0.5;
      emitTri(ax, az, mx, mz, cx, cz, depth + 1);
      emitTri(mx, mz, bx, bz, cx, cz, depth + 1);
    } else if (m === bc) {
      const mx = (bx + cx) * 0.5, mz = (bz + cz) * 0.5;
      emitTri(ax, az, bx, bz, mx, mz, depth + 1);
      emitTri(ax, az, mx, mz, cx, cz, depth + 1);
    } else {
      const mx = (cx + ax) * 0.5, mz = (cz + az) * 0.5;
      emitTri(ax, az, bx, bz, mx, mz, depth + 1);
      emitTri(mx, mz, bx, bz, cx, cz, depth + 1);
    }
  };

  for (const rawPts of pockets) {
    const contour = rawPts.map(([x, z]) => new THREE.Vector2(x * W, z * W));
    if (THREE.ShapeUtils.isClockWise(contour)) contour.reverse();
    const tris = THREE.ShapeUtils.triangulateShape(contour, []);
    for (const [ia, ib, ic] of tris) {
      emitTri(contour[ia].x, contour[ia].y, contour[ib].x, contour[ib].y, contour[ic].x, contour[ic].y, 0);
    }
  }
  if (!posArr.length) return;

  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(posArr, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvArr, 2));
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.y = glbTerrain ? 0.012 : -0.012;
  mesh.receiveShadow = true;
  mesh.castShadow = false;
  mesh.renderOrder = -1;
  scene.add(mesh);
}

// 차선 점선은 도로가 많아지니 개별 메시로 그리면 수백 개가 생겨서(실측 500개+) 프레임이 뚝 떨어진다.
// 그래서 위치만 모아 뒀다가 색깔별로 InstancedMesh 하나씩(노란 점선 1개, 흰 점선 1개)으로 그린다.
let yellowDashTransforms = [];
let whiteDashTransforms = [];
// 교차로 노면표시(road_markings.js): 도로마다 차선을 비울 구간(gaps) + 정지선·횡단보도 사각형(whiteQuads)
let roadMarkings = { gaps: [], whiteQuads: [] };

// map_editor.html에서 a→curve(제어점)→b로 그린 2차 베지어 곡선을 따라 점을 여러 개 뽑는다 —
// curve가 없으면(직선) 그냥 양 끝점 2개뿐이라 아래 리본 그리기가 그대로 직선 사각형이 된다.
const ROAD_CURVE_STEPS = 20;
function quadBezierPoint(p0, p1, p2, t) {
  const mt = 1 - t;
  return [mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0], mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]];
}
// 직선 구간도 중간에 점을 촘촘히 넣는다(raw 10m 간격) — 실제 지형(GLB)은 두 끝점 사이에서도
// 오르내릴 수 있는데, 점이 양 끝 2개뿐이면 리본이 그 사이를 일직선으로만 이어서 지형이 그
// 사이에서 많이 바뀌는 곳은 도로가 지형에 파묻히거나 뜬다(건물·곡선 도로는 이미 괜찮은데 긴
// 직선 도로만 이 문제가 있었다 — 2026-11-25 보고).
const ROAD_STRAIGHT_TESS_RAW = 10;
function roadPolyline(seg) {
  if (!seg.curve) {
    const [ax, az] = seg.a, [bx, bz] = seg.b;
    const len = Math.hypot(bx - ax, bz - az);
    const n = Math.max(1, Math.ceil(len / ROAD_STRAIGHT_TESS_RAW));
    const pts = [];
    for (let i = 0; i <= n; i++) {
      const t = i / n;
      pts.push([ax + (bx - ax) * t, az + (bz - az) * t]);
    }
    return pts;
  }
  // 곡선도 너무 길면(큰길의 완만한 커브 등) 고정 20칸으로는 지형을 따라가기엔 성길 수 있어서,
  // 양 끝 직선거리 기준으로 더 필요하면 칸 수를 늘린다(짧은 곡선은 그대로 20칸 — 부드러움 유지).
  const [ax, az] = seg.a, [bx, bz] = seg.b;
  const approxLen = Math.hypot(bx - ax, bz - az);
  const steps = Math.max(ROAD_CURVE_STEPS, Math.ceil(approxLen / ROAD_STRAIGHT_TESS_RAW));
  const pts = [];
  for (let i = 0; i <= steps; i++) pts.push(quadBezierPoint(seg.a, seg.curve, seg.b, i / steps));
  return pts;
}

// ── 도로 모양: 종류(kind)·왕복 차로 수(lanes)·폭으로 정한다(road_markings.js의 roadLook — 맵 에디터와 같은 규칙) ──
//   일반 자동차 도로: 차로 수를 따로 정하지 않으면 폭으로 — 6m 미만 1(골목) · 6~12m 2(8m 미만은 선 없는 이면도로,
//                     8m 이상은 노란 점선 중앙선) · 12~17m 4 · 17~23m 6 · 23m 이상 8(4차로 이상은 노란 겹실선 +
//                     차로 사이 흰 점선). 실제 도시 도로의 차로 하나 폭 3.0~3.5m에 맞춘 기준이다.
//   보행용 도로(kind: "walk"): 아파트 단지 안 길처럼 사람이 다니는 길 — 베이지 블록 포장, 차선·차 없음
//   어린이 보호구역(kind: "school"): 붉은 포장 + "어린이 보호구역"·"30" 글씨, 차가 천천히 다닌다
const ROAD_SURFACE = 0x4a4a4e;
const ROAD_SURFACE_ALLEY = 0x7a7a7e;
const LANE_YELLOW = 0xf2c438;
const LANE_WHITE = 0xf2f2f2;
const PAVING_TILE_RAW = { walk: 3, school: 2.4, palace: 4.5 }; // palace = 궁궐 어도 판석(크다)
// 사람만 다니는 길 — 차도 차선도 교차로 노면표시도 없다
function isFootRoadKind(kind) { return kind === "walk" || kind === "palace"; } // 포장 무늬 한 장이 덮는 길이(raw m)
// rank는 도로끼리 겹칠 때(또는 교차로에서) 어느 쪽이 위에 보일지 정하는 우선순위다 — 차로가 많은(=더
// 중요한) 도로일수록 높고, 보행용 도로가 가장 낮다(사용자 지정, 2026-11-22).
// 지형(GLB) 높이 샘플은 raw 1m 격자 보간이라 실제 지형 표면과 최대 raw 0.17m 안팎 오차가 난다
// (실측). 그 오차보다 확실히 크게 띄워 둬야 실제 지형 표면이 도로·보도 위로 삐져나와 "구글맵
// 그림만 보이고 도로 텍스처가 안 보이는" 것처럼 되는 일이 없다(2026-11-26 사용자 보고로 발견) —
// 그래서 예전엔 z-fighting만 막으면 됐던 이 상수들에 전부 +0.05 여유를 더했다.
const ROAD_LAYER_BASE_Y = 0.03; // conformToTerrain으로 지형에 정확히 붙이니 여유는 조금만(예전 0.055)
const ROAD_LAYER_STEP = 0.0015; // 눈에 띄는 단차는 아니고, 겹칠 때 어느 면이 위인지만 확실히 가르는 정도
// 노면 표시(중앙선·차선 점선·정지선·횡단보도·어린이 보호구역 글씨)를 도로 면보다 더 띄우는 높이.
// 도로와 노면 표시는 각각 따로 지형에 붙이는데(conformToTerrain), 그 오차가 최대 0.01(raw 약 7cm)이라
// 예전처럼 0.002~0.003만 띄우면 군데군데 도로 면 아래로 묻혀 차선이 끊겨 보였다(2026-12-15 사용자 보고).
// 거기에 깊이 보정(polygonOffset)까지 걸어 멀리서 깜빡이며 끊기는 것(z-fighting)도 막는다.
const MARK_LIFT = 0.009;
function markMaterial(params) {
  return new THREE.MeshBasicMaterial({ ...params, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
}
function surfaceYFor(seg) {
  return ROAD_LAYER_BASE_Y + roadLook(seg).rank * ROAD_LAYER_STEP;
}
// 보행용 도로·어린이 보호구역 포장 무늬(캔버스로 한 번만 그린다)
const pavingTextures = {};
function getPavingTexture(kind) {
  if (pavingTextures[kind]) return pavingTextures[kind];
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const g = c.getContext("2d");
  let seed = kind === "walk" ? 4242 : kind === "palace" ? 90312 : 777;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  if (kind === "palace") {
    // 궁궐 어도(御道): 큰 화강암 판석을 줄눈 맞춰 깐 길 — 광화문~근정문 가운데 길
    g.fillStyle = "#8f8c82";          // 줄눈
    g.fillRect(0, 0, 256, 256);
    const cols = ["#c3bdb0", "#cac4b6", "#b9b2a4", "#d0cabc", "#bdb6a8", "#c7c1b3"];
    const rowH = 52;
    for (let r = 0, y = 0; y < 256; r++, y += rowH) {
      let x = r % 2 ? -34 : -12;      // 줄마다 어긋나게
      while (x < 256) {
        const w = 56 + Math.floor(rnd() * 46); // 판석마다 너비가 조금씩 다르다
        g.fillStyle = cols[Math.floor(rnd() * cols.length)];
        g.fillRect(x + 2, y + 2, w - 4, rowH - 4);
        x += w;
      }
    }
  } else if (kind === "walk") {
    // 단지 안 길: 베이지 직사각 블록(2:1)을 엇갈려 깐 포장
    g.fillStyle = "#b9a77f";
    g.fillRect(0, 0, 256, 256);
    const cols = ["#d9c9a5", "#e1d3b2", "#cfbd96", "#d4c39e", "#c8b58c"];
    const bw = 64, bh = 32;
    for (let r = 0; r < 256 / bh; r++) {
      const off = r % 2 ? bw / 2 : 0;
      for (let x = -off; x < 256; x += bw) {
        g.fillStyle = cols[Math.floor(rnd() * cols.length)];
        g.fillRect(x + 2, r * bh + 2, bw - 4, bh - 4);
      }
    }
  } else {
    // 어린이 보호구역: 붉은 미끄럼방지 포장(작은 벽돌 무늬)
    g.fillStyle = "#8e3a32";
    g.fillRect(0, 0, 256, 256);
    const cols = ["#b5473d", "#a94238", "#bd5146", "#a03d34", "#b24a40"];
    const bw = 32, bh = 16;
    for (let r = 0; r < 256 / bh; r++) {
      const off = r % 2 ? bw / 2 : 0;
      for (let x = -off; x < 256; x += bw) {
        g.fillStyle = cols[Math.floor(rnd() * cols.length)];
        g.fillRect(x + 1, r * bh + 1, bw - 2, bh - 2);
      }
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  pavingTextures[kind] = tex;
  return tex;
}
// 도로 표면 재질은 종류별로 하나씩만 만들어 같이 쓴다
const roadSurfaceMats = {};
function roadSurfaceMaterial(surface) {
  if (roadSurfaceMats[surface]) return roadSurfaceMats[surface];
  const mat = surface === "walk" || surface === "school" || surface === "palace"
    ? new THREE.MeshStandardMaterial({ map: getPavingTexture(surface), roughness: 1, side: THREE.DoubleSide })
    : new THREE.MeshStandardMaterial({ color: surface === "alley" ? ROAD_SURFACE_ALLEY : ROAD_SURFACE, side: THREE.DoubleSide });
  roadSurfaceMats[surface] = mat;
  return mat;
}
// 평면 좌표로 무늬 좌표(uv)를 입힌다 — 무늬 한 장이 tile(월드 단위)만큼 덮게
function addPlanarUV(geo, tile) {
  const pos = geo.attributes.position;
  const uv = new Float32Array(pos.count * 2);
  for (let i = 0; i < pos.count; i++) {
    uv[i * 2] = pos.getX(i) / tile;
    uv[i * 2 + 1] = pos.getZ(i) / tile;
  }
  geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
}

// 보도(인도): 도로 양옆에 깔리는 별도 띠. 건물에셋(기본 -0.01, 예외 +0.02) > 도로(0.005~0.0135)
// > 보도 순으로 보이게, 이 둘의 가장 낮은 자리보다도 더 아래에 둔다(사용자 지정 우선순위).

// 폭이 있는 띠(리본) 지오메트리를 하나 만든다 — 도로 표면뿐 아니라 중앙 실선도 같은 함수로
// (실선은 그냥 아주 얇은 리본) 만들어서 곡선 구간에서도 똑같이 매끈하게 휘어지게 한다.
function buildRibbonGeometry(pts, tangents, width, offset = 0) {
  const n = pts.length;
  const positions = [];
  for (let i = 0; i < n; i++) {
    const [tx, tz] = tangents[i];
    const px = -tz, pz = tx; // 진행 방향에 수직인 단위벡터
    const [x, z] = pts[i];
    const cx = x + px * offset, cz = z + pz * offset;
    // 실제 지형(GLB)이 있으면 그 자리 높이를 정점마다 그대로 구워 넣는다 — 도로·중앙선·보도가
    // 전부 이 함수 하나로 만들어지니, 여기 한 곳만 고치면 전부 비탈을 따라 휘어진다(mesh.position.y는
    // 그 위에 더해지는 작은 우선순위 오프셋일 뿐이라 그대로 둬도 된다).
    // 높이는 0(평평)으로 만들고, 장면을 다 지은 뒤 conformToTerrain()이 지형에 꼭 맞게 붙인다
    positions.push(cx + (px * width) / 2, 0, cz + (pz * width) / 2);
    positions.push(cx - (px * width) / 2, 0, cz - (pz * width) / 2);
  }
  const indices = [];
  for (let i = 0; i < n - 1; i++) {
    const a0 = i * 2, a1 = i * 2 + 1, b0 = (i + 1) * 2, b1 = (i + 1) * 2 + 1;
    indices.push(a0, b0, a1, a1, b0, b1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  return geo;
}

// 도로 하나(직선이든 곡선이든)를 폭이 있는 띠(리본) 메시 하나로 통째로 그린다 — 예전엔 곡선을
// 짧은 직선 조각으로 쪼갠 뒤 조각마다 따로 회전된 네모를 깔고 꺾이는 자리마다 둥근 판으로
// 메웠는데, 샘플 간격이 좁으면 그 둥근 판들이 다닥다닥 겹쳐서 도로 전체가 구슬을 꿴 것처럼
// 울퉁불퉁해 보였다. 지금은 점들을 한 번에 이어 리본 하나로 그려서, 안쪽 꺾임은 양옆 방향의
// 평균(미터) 방향으로 폭을 내밀어 틈도 겹침도 없이 매끈하게 이어진다.
function polylineTangents(pts) {
  const n = pts.length;
  return pts.map((p, i) => {
    let dx, dz;
    if (i === 0) {
      dx = pts[1][0] - pts[0][0];
      dz = pts[1][1] - pts[0][1];
    } else if (i === n - 1) {
      dx = pts[n - 1][0] - pts[n - 2][0];
      dz = pts[n - 1][1] - pts[n - 2][1];
    } else {
      const l1x = pts[i][0] - pts[i - 1][0], l1z = pts[i][1] - pts[i - 1][1];
      const l2x = pts[i + 1][0] - pts[i][0], l2z = pts[i + 1][1] - pts[i][1];
      const len1 = Math.hypot(l1x, l1z) || 1, len2 = Math.hypot(l2x, l2z) || 1;
      dx = l1x / len1 + l2x / len2;
      dz = l1z / len1 + l2z / len2;
    }
    const len = Math.hypot(dx, dz) || 1;
    return [dx / len, dz / len];
  });
}

const yellowLineMat = new THREE.MeshBasicMaterial({ color: LANE_YELLOW, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
let schoolDecals = []; // 어린이 보호구역 글씨 자리 { x, z(가운데, 월드), fx, fz(차가 달리는 방향), w, l(월드), y }
// 다리(seg.bridge: true) 도로는 강(고수부지·수면)을 지나도 안 꺼지게, 일반 지형 추종(conformToTerrain)을
// 건너뛰고 양 끝 실제 지형 높이(강 바닥이 아니라 GameMap.glb 원래 높이, rawTerrainY) 사이를 거리
// 비례로 직접 굽는다 — 다리는 평평하거나 완만하게 기운 상판이라 양 끝만 재면 충분하다.
// 다리 상판 높이: 양 끝 땅 높이를 직선으로 이은 값(강 쪽으로 파인 지형을 무시하고 평평하게 건넌다).
// sRaw = 도로 시작(a)에서 잰 거리(raw m) → 그 자리 상판 높이(월드 단위)를 돌려주는 함수를 만든다.
// 고가도로(고속화도로 elevA/elevB > 0)도 같은 방식 — 양 끝 땅 높이(구역 포함)에 그 끝 고가 높이(m)를 더해서 잇는다.
// 상판을 가진 도로: 다리·고가(elevA/elevB) + 다리 끝에 붙어 고수부지(강이 파 놓은 낮은 땅)로 들어가는 진입 도로
function isDeckRoad(seg) {
  return isElevatedRoad(seg) || !!seg.bridgeApproach;
}
// 다리 끝이 고수부지 안에 있으면, 거기 이어진 일반 도로는 고수부지로 푹 꺼지지 않고 다리 높이에서 완만하게(5%)
// 내려와 원래 땅에 닿는 "진입 고가"가 된다(실제 한강 다리처럼 강변 둔치 위를 높게 지나간다).
function markBridgeApproaches() {
  ROAD_SEGMENTS.forEach((sg) => { delete sg.bridgeApproach; delete sg._deckFn; });
  if (!waterZoneInfo.length) return;
  const inBank = (p) => inRiverArea(p[0], p[1]);
  ROAD_SEGMENTS.forEach((br) => {
    if (!br.bridge) return;
    ["a", "b"].forEach((bw) => {
      const E = br[bw];
      if (!inBank(E)) return;
      ROAD_SEGMENTS.forEach((sg) => {
        if (sg === br || isElevatedRoad(sg) || sg.bridgeApproach || isFootRoadKind(roadLook(sg).kind)) return;
        const which = Math.hypot(sg.a[0] - E[0], sg.a[1] - E[1]) < 3 ? "a" : Math.hypot(sg.b[0] - E[0], sg.b[1] - E[1]) < 3 ? "b" : null;
        if (which) sg.bridgeApproach = { which, bridge: br, bridgeEnd: bw };
      });
    });
  });
}
// 강(물)을 건너는데 "다리"로 표시 안 된 도로(청계천을 가로지르는 큰길 등)는 지형(강바닥)을 따라 물 밑으로 지나간다.
// 그런 도로는 물을 건너는 구간을 잘라 다리(bridge: true)로 만든다 — 물 앞뒤 고수부지까지 포함하고 AUTO_BRIDGE_MARGIN만큼
// 더 늘려서, 다리 양 끝이 둑 너머 원래 땅 위에 오게 한다(상판 높이 = 양 끝 원래 땅 높이를 이은 값, 교각은 자동).
// 잘린 나머지는 원래 도로 그대로(끝 신호등·횡단보도 표시는 원래 끝 쪽 조각에만 남긴다). 도로를 만들기 전에 한 번만.
const AUTO_BRIDGE_MARGIN = 8; // raw m
function autoBridgeRiverCrossings() {
  if (!waterZoneInfo.length) return;
  const out = [];
  let made = 0, pieces = 0;
  for (const seg of ROAD_SEGMENTS) {
    if (seg.bridge || isElevatedRoad(seg) || isFootRoadKind(roadLook(seg).kind)) { out.push(seg); continue; }
    const P = (t) => (seg.curve ? quadBezierPoint(seg.a, seg.curve, seg.b, t) : [seg.a[0] + (seg.b[0] - seg.a[0]) * t, seg.a[1] + (seg.b[1] - seg.a[1]) * t]);
    const poly = roadPolyline(seg);
    let L = 0;
    for (let i = 1; i < poly.length; i++) L += Math.hypot(poly[i][0] - poly[i - 1][0], poly[i][1] - poly[i - 1][1]);
    const N = Math.max(8, Math.ceil(L / 2));
    const step = L / N;
    const wet = [], area = [];
    let anyWet = false;
    for (let k = 0; k <= N; k++) {
      const [x, z] = P(k / N);
      wet.push(waterLevelAt(x, z) != null);
      area.push(inRiverArea(x, z));
      if (wet[k]) anyWet = true;
    }
    if (!anyWet) { out.push(seg); continue; }
    // 물 구간 → 고수부지 끝까지 → 여유만큼 늘린 구간들(가까우면 하나로)
    const m = Math.ceil(AUTO_BRIDGE_MARGIN / step), snap = Math.ceil(6 / step);
    const spans = [];
    for (let k = 0; k <= N; ) {
      if (!wet[k]) { k++; continue; }
      let s0 = k, e0 = k;
      while (e0 < N && wet[e0 + 1]) e0++;
      while (s0 > 0 && area[s0 - 1]) s0--;
      while (e0 < N && area[e0 + 1]) e0++;
      s0 = Math.max(0, s0 - m); e0 = Math.min(N, e0 + m);
      if (s0 <= snap) s0 = 0;
      if (e0 >= N - snap) e0 = N;
      if (spans.length && s0 <= spans[spans.length - 1][1] + 2 * m) spans[spans.length - 1][1] = e0;
      else spans.push([s0, e0]);
      k = e0 + 1;
    }
    const cuts = []; // [k0, k1, 다리?]
    let prev = 0;
    for (const [s0, e0] of spans) {
      if (s0 > prev) cuts.push([prev, s0, false]);
      cuts.push([s0, e0, true]);
      prev = e0;
    }
    if (prev < N) cuts.push([prev, N, false]);
    if (cuts.length === 1) { seg.bridge = true; seg.autoBridge = true; out.push(seg); made++; continue; }
    // 이음점은 한 번만 계산해 양쪽 조각이 똑같은 좌표를 쓰게(이어진 길로 인식)
    const at = new Map();
    const pointAt = (k) => {
      if (k === 0) return seg.a;
      if (k === N) return seg.b;
      if (!at.has(k)) at.set(k, P(k / N).map((v) => Math.round(v * 10) / 10));
      return at.get(k);
    };
    cuts.forEach(([k0, k1, br], idx) => {
      const piece = { ...seg, a: pointAt(k0), b: pointAt(k1) };
      if (seg.curve) {
        // 2차 베지어 [t0, t1] 조각의 조절점 = blossom(t0, t1)
        const t0 = k0 / N, t1 = k1 / N, w0 = (1 - t0) * (1 - t1), w1 = (1 - t0) * t1 + t0 * (1 - t1), w2 = t0 * t1;
        piece.curve = [0, 1].map((d) => Math.round((w0 * seg.a[d] + w1 * seg.curve[d] + w2 * seg.b[d]) * 10) / 10);
      }
      if (idx > 0) { delete piece.signalA; delete piece.crosswalkA; }
      if (idx < cuts.length - 1) { delete piece.signalB; delete piece.crosswalkB; }
      if (br) { piece.bridge = true; piece.autoBridge = true; }
      out.push(piece);
      pieces++;
    });
    made++;
  }
  if (!made) return;
  ROAD_SEGMENTS.length = 0;
  ROAD_SEGMENTS.push(...out);
  console.log(`[다리] 강을 건너는 도로 ${made}개를 다리로 바꿨다(조각 ${pieces}개)`);
}
const APPROACH_SLOPE = 0.05;
function deckEndHeights(seg) {
  if (seg.bridgeApproach) {
    const L = roadPolyline(seg).reduce((acc, p, i, arr) => (i ? acc + Math.hypot(p[0] - arr[i - 1][0], p[1] - arr[i - 1][1]) : 0), 0);
    const fn = bridgeDeckYFn(seg, L);
    return [fn(0), fn(L)];
  }
  if (seg.bridge) {
    return [rawTerrainY(seg.a[0] * WORLD_SCALE, seg.a[1] * WORLD_SCALE), rawTerrainY(seg.b[0] * WORLD_SCALE, seg.b[1] * WORLD_SCALE)];
  }
  const ea = Math.max(0, +seg.elevA || 0), eb = Math.max(0, +seg.elevB || 0);
  return [
    getTerrainY(seg.a[0] * WORLD_SCALE, seg.a[1] * WORLD_SCALE) + ea * WORLD_SCALE,
    getTerrainY(seg.b[0] * WORLD_SCALE, seg.b[1] * WORLD_SCALE) + eb * WORLD_SCALE,
  ];
}
function bridgeDeckYFn(seg, rawLen) {
  if (seg.bridgeApproach) {
    // 진입 고가: max(그 자리 땅, 다리 끝 높이에서 거리 × 5%만큼 내려온 높이) — 2m 간격으로 미리 재 둔다
    const total = rawLen || 1;
    if (seg._deckFn && Math.abs(seg._deckFn.total - total) < 0.01) return seg._deckFn.fn;
    const ap = seg.bridgeApproach;
    const H = deckEndHeights(ap.bridge)[ap.bridgeEnd === "a" ? 0 : 1];
    const pts = roadPolyline(seg);
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const L = cum[cum.length - 1] || 1;
    const N = Math.max(2, Math.ceil(total / 2));
    const ys = [];
    let k = 0;
    for (let j = 0; j <= N; j++) {
      const sr = (j / N) * total, sl = sr * (L / total);
      while (k < cum.length - 2 && cum[k + 1] < sl) k++;
      const t = (sl - cum[k]) / ((cum[k + 1] - cum[k]) || 1);
      const x = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, z = pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t;
      const dist = ap.which === "a" ? sr : total - sr;
      ys.push(Math.max(getTerrainY(x * WORLD_SCALE, z * WORLD_SCALE), H - dist * APPROACH_SLOPE * WORLD_SCALE));
    }
    const fn = (sRaw) => {
      const f = Math.max(0, Math.min(1, sRaw / total)) * N, j = Math.min(N - 1, Math.floor(f));
      return ys[j] + (ys[j + 1] - ys[j]) * (f - j);
    };
    seg._deckFn = { total, fn };
    return fn;
  }
  const [hA, hB] = deckEndHeights(seg);
  const total = rawLen || 1;
  return (sRaw) => hA + (hB - hA) * Math.max(0, Math.min(1, sRaw / total));
}
// 리본(도로 표면·차선) 정점 높이를 상판 높이로 덮어쓴다. 리본은 한 점마다 좌/우 정점 2개다.
// sRawStart = 이 조각이 도로 시작에서 몇 m 지점부터인지(차선 조각은 중간부터 시작할 수 있다).
function bakeRibbonDeckY(geo, subRawPts, deckY, sRawStart = 0) {
  let cum = sRawStart;
  const pos = geo.attributes.position;
  for (let i = 0; i < subRawPts.length; i++) {
    if (i > 0) cum += Math.hypot(subRawPts[i][0] - subRawPts[i - 1][0], subRawPts[i][1] - subRawPts[i - 1][1]);
    const y = deckY(cum);
    pos.setY(i * 2, y);
    pos.setY(i * 2 + 1, y);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
}
// 폴리라인(raw)을 따라 옆으로 offRaw만큼 비킨 자리에 두께 thickRaw, 높이 y0~y1(raw, 바닥 baseY 기준) 벽 띠를 만든다.
// baseY(sRaw, x, z) → 그 자리 바닥 높이(월드). 위·양옆·(bottom이면 밑) 면을 한 메시로.
const expresswayWallMat = new THREE.MeshStandardMaterial({ color: 0xbdbab2, roughness: 0.9 });
const expresswayGirderMat = new THREE.MeshStandardMaterial({ color: 0x9c998f, roughness: 0.92, side: THREE.DoubleSide });
function buildWallStrip(rawPts, offRaw, thickRaw, y0Raw, y1Raw, baseY, mat, withBottom = false, uvTileRaw = 0) {
  const W = WORLD_SCALE, n = rawPts.length;
  if (n < 2) return null;
  const pos = [], idx = [];
  let cum = 0;
  const ring = []; // 점마다 [왼아래, 왼위, 오른위, 오른아래]
  for (let i = 0; i < n; i++) {
    if (i > 0) cum += Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]);
    const p = rawPts[Math.max(0, i - 1)], q = rawPts[Math.min(n - 1, i + 1)];
    const dx = q[0] - p[0], dz = q[1] - p[1], dl = Math.hypot(dx, dz) || 1;
    const px = -dz / dl, pz = dx / dl;
    const cx = rawPts[i][0] + px * offRaw, cz = rawPts[i][1] + pz * offRaw;
    const lx = (cx - px * thickRaw / 2) * W, lz = (cz - pz * thickRaw / 2) * W;
    const rx = (cx + px * thickRaw / 2) * W, rz = (cz + pz * thickRaw / 2) * W;
    const b = baseY(cum, cx * W, cz * W);
    const base = pos.length / 3;
    pos.push(lx, b + y0Raw * W, lz, lx, b + y1Raw * W, lz, rx, b + y1Raw * W, rz, rx, b + y0Raw * W, rz);
    ring.push(base);
  }
  for (let i = 0; i < n - 1; i++) {
    const A = ring[i], B = ring[i + 1];
    const quad = (a, b, c, d) => idx.push(a, b, c, a, c, d);
    quad(A + 0, A + 1, B + 1, B + 0); // 왼쪽 면
    quad(A + 1, A + 2, B + 2, B + 1); // 윗면
    quad(A + 2, A + 3, B + 3, B + 2); // 오른쪽 면
    if (withBottom) quad(A + 3, A + 0, B + 0, B + 3);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  if (uvTileRaw > 0) {
    const tw = uvTileRaw * W, uv = [];
    for (let i = 0; i < pos.length; i += 3) uv.push(pos[i] / tw, pos[i + 2] / tw);
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  }
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  mesh.userData.noConform = true; // 높이를 직접 구워 넣었다
  scene.add(mesh);
  return mesh;
}
const DECK_CURB_RAW = 0.25; // 다리 위 보도 턱 높이(raw m)
const bridgeGirderMat = new THREE.MeshStandardMaterial({ color: 0x6f90b0, roughness: 0.7, metalness: 0.25, side: THREE.DoubleSide }); // 마포·원효대교 같은 푸른 회색 강상자형 거더
const deckSlabMat = new THREE.MeshStandardMaterial({ color: 0xc9c5bb, roughness: 0.9, side: THREE.DoubleSide });
const bridgeRailMat = new THREE.MeshStandardMaterial({ color: 0xe3e6e9, roughness: 0.45, metalness: 0.5 });
const deckSidewalkMats = {};
let deckRailPosts = []; // { x, z, y(월드 바닥), yaw, h0, h1 } — buildRoads 끝에 한 번에 인스턴스로
// 상판 폭(보도 포함) 절반(raw)
function deckHalfWidth(seg) {
  return seg.width / 2 + (seg.sidewalk || 0);
}
function deckGirderDepth(seg) {
  return seg.bridge ? 2.6 : 1.6;
}
// 다리·고가·고속화도로 구조물: 방호벽·난간·보도(상판 위)·중앙분리대·거더
function buildDeckStructure(seg, rawPts, rawLen, deckY, look, surfaceY) {
  const half = seg.width / 2, sw = seg.sidewalk || 0, hw = half + sw;
  const baseY = deckY ? (s) => deckY(s) + surfaceY : (s, x, z) => getTerrainY(x, z) + surfaceY;
  const people = seg.bridge || seg.bridgeApproach || sw > 0; // 사람이 다니는 다리(난간), 아니면 자동차 전용(콘크리트 방호벽)
  // ① 보도: 상판 위 연석 높이만큼 올린 띠(보도블록 무늬 그대로)
  if (sw > 0 && deckY) {
    const style = swStyleOf(seg);
    if (!deckSidewalkMats[style]) deckSidewalkMats[style] = new THREE.MeshStandardMaterial({ map: getSidewalkTexture(style), roughness: 1 });
    [-1, 1].forEach((side) => {
      const m = buildWallStrip(rawPts, side * (half + sw / 2), sw, -0.05, DECK_CURB_RAW, baseY, deckSidewalkMats[style], false, SIDEWALK_TILE_RAW);
      if (m) m.castShadow = false;
      // 행인이 걸을 길(보도 가운데) — 다리 위에도 사람이 다닌다
      const mid = [], ys = [];
      let cum = 0;
      for (let i = 0; i < rawPts.length; i++) {
        if (i > 0) cum += Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]);
        const p = rawPts[Math.max(0, i - 1)], q = rawPts[Math.min(rawPts.length - 1, i + 1)];
        const dx = q[0] - p[0], dz = q[1] - p[1], dl = Math.hypot(dx, dz) || 1;
        const o = side * (half + sw * 0.55);
        mid.push([(rawPts[i][0] - (dz / dl) * o) * WORLD_SCALE, (rawPts[i][1] + (dx / dl) * o) * WORLD_SCALE]);
        ys.push(deckY(cum) + DECK_CURB_RAW * WORLD_SCALE + ROAD_LAYER_BASE_Y);
      }
      if (mid.length >= 2 && rawLen > 20) {
        // 점이 너무 드문 직선 다리는 잘게 나눠야 행인이 매끈하게 걷는다
        const fine = [], fys = [];
        for (let i = 0; i < mid.length - 1; i++) {
          const segL = Math.hypot(mid[i + 1][0] - mid[i][0], mid[i + 1][1] - mid[i][1]);
          const n = Math.max(1, Math.ceil(segL / (6 * WORLD_SCALE)));
          for (let k = 0; k < n; k++) {
            const t = k / n;
            fine.push([mid[i][0] + (mid[i + 1][0] - mid[i][0]) * t, mid[i][1] + (mid[i + 1][1] - mid[i][1]) * t]);
            fys.push(ys[i] + (ys[i + 1] - ys[i]) * t);
          }
        }
        fine.push(mid[mid.length - 1]); fys.push(ys[ys.length - 1]);
        const pcum = [0];
        for (let i = 1; i < fine.length; i++) pcum.push(pcum[i - 1] + Math.hypot(fine[i][0] - fine[i - 1][0], fine[i][1] - fine[i - 1][1]));
        pedPaths.push({ pts: fine, ys: fys, cum: pcum, len: pcum[pcum.length - 1], w: sw * WORLD_SCALE });
      }
    });
    // 차도와 보도 사이: 울타리 설정이면 낮은 강철 방호울타리
    if (seg.railing) [-1, 1].forEach((side) => buildRailing(rawPts, side * (half + 0.12), baseY, DECK_CURB_RAW, DECK_CURB_RAW + 0.85, 2.5));
  }
  // ② 바깥 가장자리: 콘크리트 기초 + 난간(사람 다니는 다리) / 높은 콘크리트 방호벽(자동차 전용)
  // noWall: "L"/"R"/"LR" — 그쪽(a→b 진행 기준) 방호벽을 빼서 진출입로가 본선 옆에 붙어 갈라지는 구간을 터 준다
  const noWall = typeof seg.noWall === "string" ? seg.noWall : "";
  [-1, 1].forEach((side) => {
    if (noWall.includes(side > 0 ? "R" : "L")) return;
    const o = side * (hw + 0.18);
    if (people) {
      buildWallStrip(rawPts, o, 0.36, -0.05, 0.55, baseY, expresswayWallMat);
      buildRailing(rawPts, o, baseY, 0.55, 1.35, 2.2);
    } else {
      buildWallStrip(rawPts, o, 0.45, -0.05, 0.95, baseY, expresswayWallMat);
    }
  });
  // ③ 중앙분리대: 고속화도로(왕복)·왕복 4차로 이상 다리
  if (look.center === "barrier" || (deckY && seg.bridge && look.center === "double")) buildWallStrip(rawPts, 0, 0.6, -0.05, 0.85, baseY, expresswayWallMat);
  if (!deckY) return;
  // ④ 상판 슬래브(가장자리 밖으로 살짝 나온 판) + 그 밑 상자형 거더
  const gd = deckGirderDepth(seg);
  buildWallStrip(rawPts, 0, 2 * hw + 0.8, -0.75, -0.04, baseY, deckSlabMat, true);
  buildWallStrip(rawPts, 0, Math.max(4, 2 * hw * 0.72), -gd, -0.7, baseY, seg.bridge ? bridgeGirderMat : expresswayGirderMat, true);
}
// 난간: 위·가운데 가로대(띠) + 일정 간격 기둥(인스턴스로 모아 둔다)
function buildRailing(rawPts, offRaw, baseY, y0, y1, spacing) {
  buildWallStrip(rawPts, offRaw, 0.1, y1 - 0.08, y1, baseY, bridgeRailMat);
  buildWallStrip(rawPts, offRaw, 0.06, (y0 + y1) / 2 - 0.03, (y0 + y1) / 2 + 0.03, baseY, bridgeRailMat);
  let cum = 0, next = spacing / 2;
  for (let i = 0; i < rawPts.length - 1; i++) {
    const [ax, az] = rawPts[i], [bx, bz] = rawPts[i + 1];
    const L = Math.hypot(bx - ax, bz - az) || 1e-6, ux = (bx - ax) / L, uz = (bz - az) / L;
    while (next <= cum + L) {
      const t = next - cum;
      const x = ax + ux * t - uz * offRaw, z = az + uz * t + ux * offRaw;
      deckRailPosts.push({ x: x * WORLD_SCALE, z: z * WORLD_SCALE, y: baseY(next, x * WORLD_SCALE, z * WORLD_SCALE), yaw: Math.atan2(ux, uz), h0: y0, h1: y1 });
      next += spacing;
    }
    cum += L;
  }
}
function buildDeckRailPosts() {
  if (!deckRailPosts.length) return;
  const geo = new THREE.BoxGeometry(0.08 * WORLD_SCALE, 1, 0.08 * WORLD_SCALE);
  const inst = new THREE.InstancedMesh(geo, bridgeRailMat, deckRailPosts.length);
  const dummy = new THREE.Object3D();
  deckRailPosts.forEach((p, i) => {
    const h = (p.h1 - p.h0) * WORLD_SCALE;
    dummy.position.set(p.x, p.y + p.h0 * WORLD_SCALE + h / 2, p.z);
    dummy.rotation.set(0, p.yaw, 0);
    dummy.scale.set(1, h, 1);
    dummy.updateMatrix();
    inst.setMatrixAt(i, dummy.matrix);
  });
  inst.instanceMatrix.needsUpdate = true;
  inst.userData.noConform = true;
  scene.add(inst);
  deckRailPosts = [];
}
function buildRoadRibbon(seg, segIndex) {
  const fullRawPts = roadPolyline(seg);
  const clip = clipPolylineForEastPortal(fullRawPts);
  const rawPts = clip ? clip.pts : fullRawPts;
  const pts = rawPts.map(([x, z]) => [x * WORLD_SCALE, z * WORLD_SCALE]);
  const n = pts.length;
  const roadW = seg.width * WORLD_SCALE;
  const tangents = polylineTangents(pts);
  // 교차로 안쪽 등 차선을 긋지 않는 구간(raw, a 끝에서 잰 거리)
  const gaps = roadMarkings.gaps[segIndex] || [];
  let rawLen = 0;
  for (let i = 1; i < rawPts.length; i++) rawLen += Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]);
  const ranges = markedRanges(rawLen, gaps);

  const look = roadLook(seg);
  const surfaceY = surfaceYFor(seg);
  // 다리는 지형(강바닥)이 아니라 상판 높이를 따라야 한다 — 도로 표면뿐 아니라 그 위에 얹는 차선·
  // 점선까지 전부 같은 높이를 써야 물속에 가라앉지 않는다(2026-12-07 사용자 보고로 차선까지 확장).
  const elevated = isDeckRoad(seg);
  const deckY = elevated ? bridgeDeckYFn(seg, rawLen) : null;
  const geo = buildRibbonGeometry(pts, tangents, roadW, 0);
  if (deckY) bakeRibbonDeckY(geo, rawPts, deckY, 0);
  if (PAVING_TILE_RAW[look.surface]) addPlanarUV(geo, PAVING_TILE_RAW[look.surface] * WORLD_SCALE);
  const road = new THREE.Mesh(geo, roadSurfaceMaterial(look.surface));
  road.position.y = surfaceY;
  road.receiveShadow = true;
  if (elevated) road.userData.noConform = true;
  scene.add(road);
  // 고속화도로·고가도로: 양쪽 가장자리 콘크리트 방호벽, 고가는 상판 아래 거더(옆면·밑면), 왕복이면 가운데 중앙분리대
  if (look.kind === "expressway" || elevated) buildDeckStructure(seg, rawPts, rawLen, deckY, look, surfaceY);

  if (look.center === "double") {
    // 왕복 4차로 이상: 노란 겹실선(가는 실선 두 줄)
    const lineW = 0.16 * WORLD_SCALE, off = 0.17 * WORLD_SCALE;
    for (const [s0, s1] of ranges) {
      const subRaw = slicePolyline(rawPts, s0, s1);
      const sub = subRaw.map(([x, z]) => [x * WORLD_SCALE, z * WORLD_SCALE]);
      const subT = polylineTangents(sub);
      [-off, off].forEach((o) => {
        const lineGeo = buildRibbonGeometry(sub, subT, lineW, o);
        if (deckY) bakeRibbonDeckY(lineGeo, subRaw, deckY, s0);
        const line = new THREE.Mesh(lineGeo, yellowLineMat);
        line.position.y = surfaceY + 0.002 + MARK_LIFT;
        if (deckY) line.userData.noConform = true;
        scene.add(line);
      });
    }
  }
  if (look.kind === "school") collectSchoolDecals(rawPts, ranges, look, surfaceY);
  if (!look.center && look.perDir < 2) return; // 골목길·보행용 도로는 점선도 없다

  // 점선은 전체 폴리라인을 따라 누적 거리로 간격을 재서 찍는다 — 직선/곡선 구분 없이 같은
  // 방식이라 곡선 구간에서도 점선 간격이 고르게 이어진다.
  const dashLen = 3 * WORLD_SCALE;
  const gapLen = 3 * WORLD_SCALE;
  const step = dashLen + gapLen;
  const dashY = surfaceY + 0.0025 + MARK_LIFT;
  const halfDashRaw = dashLen / WORLD_SCALE / 2;
  const inGap = (sRaw) => gaps.some(([g0, g1]) => sRaw + halfDashRaw > g0 && sRaw - halfDashRaw < g1);
  const dashMinX = clip ? (clip.cutX + 1.5) * WORLD_SCALE : -Infinity;
  function pushDashes(offset, list) {
    let dist = 0;
    let nextDashAt = step / 2;
    for (let i = 0; i < n - 1; i++) {
      const [x1, z1] = pts[i];
      const [x2, z2] = pts[i + 1];
      const dx = x2 - x1, dz = z2 - z1;
      const segLen = Math.hypot(dx, dz);
      if (segLen > 1e-6) {
        const yaw = Math.atan2(dx, dz);
        const perpX = -dz / segLen, perpZ = dx / segLen;
        while (nextDashAt < dist + segLen) {
          const t = (nextDashAt - dist) / segLen;
          if (inGap(nextDashAt / WORLD_SCALE)) { nextDashAt += step; continue; }
          const dx1 = x1 + dx * t + perpX * offset, dz1 = z1 + dz * t + perpZ * offset;
          if (dx1 < dashMinX) { nextDashAt += step; continue; }
          // 다리 위 점선은 상판 높이를 따라간다(지형을 따르면 강바닥으로 가라앉는다)
          const baseY = deckY ? deckY(nextDashAt / WORLD_SCALE) : getTerrainY(dx1, dz1);
          list.push({ x: dx1, z: dz1, yaw, y: dashY + baseY, flat: !!deckY });
          nextDashAt += step;
        }
        dist += segLen;
      }
    }
  }
  if (look.center === "dashed") pushDashes(0, yellowDashTransforms);
  if (look.oneway) {
    // 일방통행: 길 전체 폭을 차로 수로 나눠 차로 사이마다 흰 점선
    for (let k = 1; k < look.perDir; k++) pushDashes((-seg.width / 2 + k * look.laneW) * WORLD_SCALE, whiteDashTransforms);
    return;
  }
  // 방향별 차로 사이 흰 점선(왕복 4차로면 양쪽 한 줄씩, 6차로면 두 줄씩…)
  for (let k = 1; k < look.perDir; k++) {
    const o = k * look.laneW * WORLD_SCALE;
    pushDashes(-o, whiteDashTransforms);
    pushDashes(o, whiteDashTransforms);
  }
}

// ── 어린이 보호구역 글씨: 방향마다 한 번씩, 그쪽으로 달리는 차로 위에 위에서부터 "어린이 / 보호구역 / ⓷⓪" ──
// 글씨 그림은 한 장(캔버스)이고 자리마다 네모를 하나씩 모아 메시 하나로 그린다(드로우콜 1개)
let schoolZoneTexture = null;
function getSchoolZoneTexture() {
  if (schoolZoneTexture) return schoolZoneTexture;
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 512;
  const g = c.getContext("2d");
  g.fillStyle = "#ffffff";
  g.strokeStyle = "#ffffff";
  g.textAlign = "center";
  g.textBaseline = "middle";
  // 위(차가 달려가는 쪽 = 멀리)부터 아래로: 어린이 → 보호구역 → 30 원(가까이) — 차에서 보면 위에서부터
  // "어린이 보호구역 30" 순서로 읽힌다(사용자 지정)
  const stretched = (text, y, size) => {
    g.save();
    g.translate(128, y);
    g.scale(1, 1.55); // 도로 글씨처럼 진행 방향으로 길쭉하게
    g.font = `bold ${size}px sans-serif`;
    g.fillText(text, 0, 0);
    g.restore();
  };
  stretched("어린이", 78, 70);
  stretched("보호구역", 205, 58);
  g.lineWidth = 13;
  g.beginPath();
  g.arc(128, 400, 92, 0, Math.PI * 2);
  g.stroke();
  g.font = "bold 104px sans-serif";
  g.fillText("30", 128, 406);
  schoolZoneTexture = new THREE.CanvasTexture(c);
  schoolZoneTexture.colorSpace = THREE.SRGBColorSpace;
  schoolZoneTexture.anisotropy = 4;
  return schoolZoneTexture;
}
function collectSchoolDecals(rawPts, ranges, look, surfaceY) {
  if (!ranges.length) return;
  // 교차로 사이에서 가장 긴 구간에 놓는다
  const [r0, r1] = ranges.reduce((a, b) => (b[1] - b[0] > a[1] - a[0] ? b : a));
  const span = r1 - r0;
  const laneSpan = look.perDir ? look.perDir * look.laneW : look.laneW; // 한 방향 차로 폭 합(raw)
  const w = Math.min(laneSpan * 0.9, 7.5);
  const l = w * 1.95;
  if (span < l + 4) return;
  const cum = [0];
  for (let i = 1; i < rawPts.length; i++) cum.push(cum[i - 1] + Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]));
  const dirs = look.perDir ? [1, -1] : [1];
  dirs.forEach((dirSign) => {
    const sRaw = dirSign > 0 ? r0 + Math.max(l / 2 + 2, span * 0.25) : r1 - Math.max(l / 2 + 2, span * 0.25);
    const q = pointAlongPolyline(rawPts, sRaw);
    const fx = q.dirX * dirSign, fz = q.dirZ * dirSign;
    const side = look.perDir ? laneSpan / 2 : 0; // 그 방향 차로들 가운데(진행 방향 오른쪽)
    const cx = q.x + -fz * side, cz = q.z + fx * side;
    schoolDecals.push({ x: cx * WORLD_SCALE, z: cz * WORLD_SCALE, fx, fz, w: w * WORLD_SCALE, l: l * WORLD_SCALE, y: surfaceY });
  });
}
function buildSchoolDecals() {
  if (!schoolDecals.length) return;
  const pos = [], uv = [], idx = [];
  schoolDecals.forEach((d, k) => {
    const rx = -d.fz, rz = d.fx; // 진행 방향 오른쪽
    const hw = d.w / 2, hl = d.l / 2;
    const corner = (a, b) => [d.x + d.fx * a + rx * b, d.z + d.fz * a + rz * b];
    // 캔버스 위쪽(v=1)이 진행 방향 앞(멀리), 왼쪽(u=0)이 운전자 왼쪽
    [[corner(-hl, -hw), 0, 0], [corner(-hl, hw), 1, 0], [corner(hl, hw), 1, 1], [corner(hl, -hw), 0, 1]].forEach(([p, u, v]) => {
      pos.push(p[0], 0, p[1]); // 높이는 conformToTerrain()이
      uv.push(u, v);
    });
    const b = k * 4;
    idx.push(b, b + 2, b + 1, b, b + 3, b + 2);
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, markMaterial({ map: getSchoolZoneTexture(), transparent: true, depthWrite: false, side: THREE.DoubleSide }));
  mesh.position.y = ROAD_LAYER_BASE_Y + 4 * ROAD_LAYER_STEP + 0.0028 + MARK_LIFT;
  mesh.renderOrder = 1;
  scene.add(mesh);
}

// ── 보도(인도) ──
// 보도 윗면이 기본 지면 높이(SIDEWALK_TOP_Y)이고 도로는 그보다 낮다. 보도·경계선·연석·울타리는
// 도로마다 메시를 만들지 않고 종류별로 하나씩 합쳐 그린다(드로우콜 몇 개뿐).
const SIDEWALK_TILE_RAW = 2.4; // 보도 텍스처 한 장이 덮는 길이(raw m) — 0.3m 블록 8×8
const SIDEWALK_TOP_Y = 0.075; // (예전 0.1) 연석 턱 = 0.075 - 0.03 — 보도 윗면 높이 — 도로(0.055~0.0615)보다 연석(턱)만큼 올라와 있다(지형 오차 여유 +0.05 포함)
const SIDEWALK_YELLOW_Y = SIDEWALK_TOP_Y + 0.001; // 황색 경계선은 보도 윗면 바로 위
const CURB_COLOR = 0xb9b4a8;
// 캐릭터가 보도 위에 설 때 쓰는 띠 목록(월드 좌표). 도로 중심선에서 떨어진 거리(inner~outer)가
// 보도 폭 안이면 보도 위로 본다. 교차로(gaps) 구간에는 보도를 깔지 않으니 띠도 만들지 않는다.
const walkBands = [];
const SIDEWALK_YELLOW_W_RAW = 0.45; // 황색 점자블록 띠 폭(raw m)
const SIDEWALK_YELLOW_INSET_RAW = 0.7; // 도로 가장자리에서 이만큼 보도 안쪽에 놓임
const SIDEWALK_SAMPLE_RAW = 0.6; // 보도를 이 간격으로 잘게 나눠서 다른 도로와 겹치는지 판정한다
const SIDEWALK_CORNER_MAX_RAW = 6; // 교차로 모서리 둥글기 최대 반지름(raw m)
// 울타리는 도로마다 맵 에디터에서 켠다(map_data.js의 railing: true) — 보도가 있는 도로에만 생긴다
const RAILING_INSET_RAW = 0.25; // 연석에서 보도 안쪽으로 이만큼
const RAILING_POST_SPACING_RAW = 2.5;
const RAILING_H = 0.1; // 울타리 높이(월드 단위, 보도 윗면 기준)
const RAILING_COLOR = 0x5b6068;
// 보도블록 무늬(map_data.js의 swStyle — 맵 에디터에서 고른다): 0.3m 블록 8×8 한 장을 캔버스로 그린다
//   gray(기본): 회색 정사각 블록에 군데군데 진한 블록 · red: 붉은 벽돌을 엇갈려 쌓은 무늬
//   beige: 베이지 정사각 블록 · twotone: 회색 블록 사이사이 붉은 블록(2×2)
const sidewalkTextures = {};
function getSidewalkTexture(style = "gray") {
  if (!["gray", "red", "beige", "twotone"].includes(style)) style = "gray";
  if (sidewalkTextures[style]) return sidewalkTextures[style];
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const g = c.getContext("2d");
  let seed = 12345;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const n = 8, cs = 256 / n;
  if (style === "red") {
    g.fillStyle = "#7d3d34";
    g.fillRect(0, 0, 256, 256);
    const cols = ["#b5574a", "#a84c40", "#c06253", "#9b4338", "#b9604f"];
    const bw = 64, bh = 32;
    for (let r = 0; r < 256 / bh; r++) {
      const off = r % 2 ? bw / 2 : 0;
      for (let x = -off; x < 256; x += bw) {
        g.fillStyle = cols[Math.floor(rnd() * cols.length)];
        g.fillRect(x + 2, r * bh + 2, bw - 4, bh - 4);
      }
    }
  } else {
    const base = style === "beige" ? "#c9b88f" : "#bdbdba";
    g.fillStyle = base;
    g.fillRect(0, 0, 256, 256);
    for (let r = 0; r < n; r++) {
      for (let k = 0; k < n; k++) {
        const v = rnd();
        let col;
        if (style === "beige") col = v < 0.16 ? "#b39f74" : v < 0.3 ? "#c4b087" : v < 0.62 ? "#dccdab" : "#e4d7b9";
        else if (style === "twotone" && r % 4 < 2 && k % 4 < 2) col = v < 0.5 ? "#b5574a" : "#a84c40"; // 2×2 붉은 블록이 고르게(방향 상관없이 같은 무늬)
        else col = v < 0.16 ? "#8b8c8e" : v < 0.3 ? "#acadaf" : v < 0.62 ? "#d2d2cf" : "#dcdcd9";
        g.fillStyle = col;
        g.fillRect(k * cs + 1, r * cs + 1, cs - 2, cs - 2);
      }
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  sidewalkTextures[style] = tex;
  return tex;
}
const swStyleOf = (seg) => (seg && seg.swStyle) || "gray";
// 보도 띠는 무늬별로 따로 모은다(무늬마다 메시 하나)
function sideStore(stores, style) {
  if (!stores.side[style]) stores.side[style] = newRibbonStore();
  return stores.side[style];
}

// 여러 도로의 띠를 한 묶음(positions/uvs/indices)으로 모은다
function newRibbonStore() { return { pos: [], uv: [], idx: [] }; }
function storeToGeometry(store) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(store.pos, 3));
  if (store.uv.length) geo.setAttribute("uv", new THREE.Float32BufferAttribute(store.uv, 2));
  geo.setIndex(store.idx);
  geo.computeVertexNormals();
  return geo;
}
// 띠 하나(안쪽 점들 A, 바깥 점들 B, 높이 y)를 추가 — 텍스처는 평면 좌표로 입힌다
function pushStrip(store, A, B, y = 0) {
  const base = store.pos.length / 3;
  const tileW = SIDEWALK_TILE_RAW * WORLD_SCALE;
  for (let k = 0; k < A.length; k++) {
    store.pos.push(A[k][0], y, A[k][1], B[k][0], y, B[k][1]);
    store.uv.push(A[k][0] / tileW, A[k][1] / tileW, B[k][0] / tileW, B[k][1] / tileW);
  }
  for (let k = 0; k < A.length - 1; k++) {
    const a0 = base + k * 2, a1 = a0 + 1, b0 = a0 + 2, b1 = a0 + 3;
    store.idx.push(a0, b0, a1, a1, b0, b1);
  }
}
// 수평 점들을 따라 y0~y1 높이로 세운 면(연석·받침 벽)
function pushVerticalQuadStrip(store, pts2d, y0 = 0, y1 = SIDEWALK_TOP_Y) {
  const base = store.pos.length / 3;
  for (const [x, z] of pts2d) store.pos.push(x, y0, z, x, y1, z);
  for (let i = 0; i < pts2d.length - 1; i++) {
    const a0 = base + i * 2, a1 = a0 + 1, b0 = a0 + 2, b1 = a0 + 3;
    store.idx.push(a0, b0, a1, a1, b0, b1);
  }
}

// 두 점 사이 거리(캐릭터 발밑 판정용)
function distToSegment(px, pz, ax, az, bx, bz) {
  const vx = bx - ax, vz = bz - az;
  const len2 = vx * vx + vz * vz || 1e-9;
  const t = Math.max(0, Math.min(1, ((px - ax) * vx + (pz - az) * vz) / len2));
  return Math.hypot(px - (ax + vx * t), pz - (az + vz * t));
}
function pointInPolygon(x, z, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, zi] = poly[i], [xj, zj] = poly[j];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi || 1e-12) + xi) inside = !inside;
  }
  return inside;
}

// 도로들의 중심선·반폭(월드) — 보도·건물이 도로 위로 넘어가지 않게 판정할 때 쓴다(도로 우선)
let roadFootprintsCache = null;
let roadFootprintGrid = null; // 칸(ROAD_GRID_CELL) → 그 칸에 걸치는 도로 발자국들 — 보도 판정이 수만 번이라 빠르게
const ROAD_GRID_CELL = 1.5;
const gridKey = (ix, iz) => ix * 100003 + iz;
function buildRoadFootprints() {
  if (roadFootprintsCache) return roadFootprintsCache;
  roadFootprintsCache = ROAD_SEGMENTS.map((seg, i) => {
    const rawPts = roadPolyline(seg);
    const clip = clipPolylineForEastPortal(rawPts);
    const pts = (clip ? clip.pts : rawPts).map(([x, z]) => [x * WORLD_SCALE, z * WORLD_SCALE]);
    const xs = pts.map((q) => q[0]), zs = pts.map((q) => q[1]);
    return {
      index: i, pts, half: (seg.width * WORLD_SCALE) / 2,
      minx: Math.min(...xs), maxx: Math.max(...xs), minz: Math.min(...zs), maxz: Math.max(...zs),
    };
  });
  roadFootprintGrid = new Map();
  roadFootprintsCache.forEach((f) => {
    const m = f.half + 0.05;
    for (let ix = Math.floor((f.minx - m) / ROAD_GRID_CELL); ix <= Math.floor((f.maxx + m) / ROAD_GRID_CELL); ix++) {
      for (let iz = Math.floor((f.minz - m) / ROAD_GRID_CELL); iz <= Math.floor((f.maxz + m) / ROAD_GRID_CELL); iz++) {
        const k = gridKey(ix, iz);
        if (!roadFootprintGrid.has(k)) roadFootprintGrid.set(k, []);
        roadFootprintGrid.get(k).push(f);
      }
    }
  });
  return roadFootprintsCache;
}
let _izCache = null;
function getIntersectionZoneCache() {
  if (_izCache) return _izCache;
  const W = WORLD_SCALE;
  _izCache = INTERSECTION_ZONES
    .filter((z) => z && Array.isArray(z.pts) && z.pts.length >= 3)
    .map((z, idx) => {
      let rx0 = Infinity, rx1 = -Infinity, rz0 = Infinity, rz1 = -Infinity;
      z.pts.forEach(([x, zz]) => { rx0 = Math.min(rx0, x); rx1 = Math.max(rx1, x); rz0 = Math.min(rz0, zz); rz1 = Math.max(rz1, zz); });
      return { idx, pts: z.pts, rx0, rx1, rz0, rz1, minx: rx0 * W, maxx: rx1 * W, minz: rz0 * W, maxz: rz1 * W };
    });
  return _izCache;
}
function intersectionZoneIndexRaw(rx, rz) {
  const list = getIntersectionZoneCache();
  for (let i = 0; i < list.length; i++) {
    const z = list[i];
    if (rx < z.rx0 || rx > z.rx1 || rz < z.rz0 || rz > z.rz1) continue;
    if (pointInPoly2D(rx, rz, z.pts)) return z.idx;
  }
  return -1;
}
function pointInIntersectionZone(x, z, margin = 0) {
  const list = getIntersectionZoneCache();
  if (!list.length) return false;
  const rx = x / WORLD_SCALE, rz = z / WORLD_SCALE;
  const rm = Math.max(0, margin / WORLD_SCALE);
  for (let i = 0; i < list.length; i++) {
    const zn = list[i];
    if (rx < zn.rx0 - rm || rx > zn.rx1 + rm || rz < zn.rz0 - rm || rz > zn.rz1 + rm) continue;
    if (pointInPoly2D(rx, rz, zn.pts)) return true;
    if (rm > 0) {
      for (let k = 0; k < zn.pts.length; k++) {
        const a = zn.pts[k], b = zn.pts[(k + 1) % zn.pts.length];
        if (distToSegment(rx, rz, a[0], a[1], b[0], b[1]) <= rm) return true;
      }
    }
  }
  return false;
}

// (x,z)가 ignore에 없는 도로 위(반폭 + margin 안) 또는 교차로 구역 안인가
function pointOnRoad(x, z, ignore, margin = 0.015, includeZones = true) {
  if (includeZones && pointInIntersectionZone(x, z, margin)) return true;
  buildRoadFootprints();
  const list = roadFootprintGrid.get(gridKey(Math.floor(x / ROAD_GRID_CELL), Math.floor(z / ROAD_GRID_CELL)));
  if (!list) return false;
  for (const f of list) {
    if (ignore && ignore.has(f.index)) continue;
    const m = f.half + margin;
    if (x < f.minx - m || x > f.maxx + m || z < f.minz - m || z > f.maxz + m) continue;
    for (let i = 0; i < f.pts.length - 1; i++) {
      const [ax, az] = f.pts[i], [bx, bz] = f.pts[i + 1];
      if (distToSegment(x, z, ax, az, bx, bz) <= m) return true;
    }
  }
  return false;
}

// 도로 끝마다, 거기서 "그냥 이어지는" 도로가 하나만 있으면(끝점 2개가 모이는 곳 = 교차로 아님) 그 번호를 적어 둔다
const JOIN_RAW = 14; // road_markings.js의 교차로 묶음 거리와 같은 값
function buildRoadConnections() {
  const ends = [];
  ROAD_SEGMENTS.forEach((seg, i) => {
    ends.push({ i, which: "a", x: seg.a[0], z: seg.a[1] });
    ends.push({ i, which: "b", x: seg.b[0], z: seg.b[1] });
  });
  const conns = ROAD_SEGMENTS.map(() => ({ a: null, b: null, aWhich: null, bWhich: null }));
  for (const e of ends) {
    if (intersectionZoneIndexRaw(e.x, e.z) >= 0) continue; // 교차로 구역 안의 끝점은 보도로 잇지 않는다
    const near = ends.filter((o) => o !== e && o.i !== e.i && Math.hypot(o.x - e.x, o.z - e.z) < JOIN_RAW);
    if (near.length !== 1) continue; // 혼자(막다른 길)거나 셋 이상(교차로)
    conns[e.i][e.which] = near[0].i;
    conns[e.i][e.which + "Which"] = near[0].which;
  }
  return conns;
}

// 같은 폭·같은 보도 폭으로 그냥 이어지는 구간들을 한 줄(체인)로 묶는다 — 한 줄로 그리면 이음매에서
// 연석·경계선이 엇갈리거나 겹치지 않고 곡선처럼 매끈하게 이어진다.
function sidewalkCompatible(i, j) {
  const a = ROAD_SEGMENTS[i], b = ROAD_SEGMENTS[j];
  if (isDeckRoad(a) || isDeckRoad(b)) return false; // 다리·고가 보도는 상판 위에 따로 만든다(buildDeckStructure)
  return !!a.sidewalk && !!b.sidewalk && a.width === b.width && a.sidewalk === b.sidewalk && !!a.railing === !!b.railing && swStyleOf(a) === swStyleOf(b);
}
function buildSidewalkChains(conns) {
  const link = (i, end) => {
    const j = conns[i][end];
    if (j == null || !sidewalkCompatible(i, j)) return null;
    return { j, jEnd: conns[i][end + "Which"] };
  };
  const opp = (e) => (e === "a" ? "b" : "a");
  const visited = new Set();
  const chains = [];
  ROAD_SEGMENTS.forEach((seg, i) => {
    if (!seg.sidewalk || isDeckRoad(seg) || visited.has(i)) return;
    // 머리 찾기: a 쪽으로 이어진 데까지 거슬러 간다
    let cur = i, freeEnd = "a";
    const seen = new Set([i]);
    for (;;) {
      const l = link(cur, freeEnd);
      if (!l || seen.has(l.j)) break;
      seen.add(l.j);
      cur = l.j;
      freeEnd = opp(l.jEnd);
    }
    // 머리부터 앞으로 훑으며 방향(뒤집힘)까지 기록
    const members = [];
    let c = cur, startEnd = freeEnd;
    for (;;) {
      if (visited.has(c)) break;
      visited.add(c);
      members.push({ idx: c, reversed: startEnd === "b" });
      const l = link(c, opp(startEnd));
      if (!l || visited.has(l.j)) break;
      c = l.j;
      startEnd = l.jEnd;
    }
    chains.push(members);
  });
  return chains;
}
// 체인 전체의 중심선(raw)과 교차로 구간(gaps, 체인 시작에서 잰 거리)
function chainGeometry(members) {
  const pts = [];
  const gaps = [];
  let offset = 0;
  members.forEach((m) => {
    let p = roadPolyline(ROAD_SEGMENTS[m.idx]).map((q) => [q[0], q[1]]);
    if (m.reversed) p.reverse();
    let L = 0;
    for (let i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    if (pts.length) {
      const last = pts[pts.length - 1];
      const jump = Math.hypot(p[0][0] - last[0], p[0][1] - last[1]);
      if (jump < 1e-6) p = p.slice(1);
      else offset += jump; // 끝점이 딱 붙지 않은 이음매는 그 틈만큼 거리를 더한다
    }
    pts.push(...p);
    ((roadMarkings.junctionGaps || roadMarkings.gaps)[m.idx] || []).forEach(([g0, g1]) => { // 길 중간 횡단보도에선 보도를 끊지 않는다
      let a = Math.max(0, g0), b = Math.min(L, g1);
      if (b <= a) return;
      if (m.reversed) [a, b] = [L - b, L - a];
      gaps.push([offset + a, offset + b]);
    });
    offset += L;
  });
  gaps.sort((p, q) => p[0] - q[0]);
  const merged = [];
  for (const g of gaps) {
    if (merged.length && g[0] <= merged[merged.length - 1][1]) merged[merged.length - 1][1] = Math.max(merged[merged.length - 1][1], g[1]);
    else merged.push([...g]);
  }
  return { pts, gaps: merged, len: offset };
}

// 보도 한 체인: 0.6m 간격 단면을 만들고, 다른 도로 위에 걸친 단면은 빼고(도로 우선) 띠·연석·경계선·울타리를 만든다
// ── 보도가 다른 도로에 걸리는 곳: 자르지 않고 도로 높이로 내려앉힌다(앞뒤로 완만한 경사) ──
// 도로가 그 위를 덮으니 도로가 우선이고, 예전처럼 비스듬히 잘린 세로 단면이나 빈 구멍이 생기지 않는다.
// 캐릭터·행인도 그 경사를 따라 내려갔다 올라온다(사용자 지정 2026-11-25).
const SIDEWALK_RAMP_RAW = 2; // 보도가 도로 높이까지 내려가는 경사 길이(raw m)
const SIDEWALK_LOW_Y = 0.028; // (예전 0.053) 내려앉은 보도 높이 — 가장 낮은 도로 표면(0.055)보다 조금 아래라 도로가 위에 보인다
const SIDEWALK_PROBES = [0.12, 0.5, 0.88]; // 보도 폭에서 이 비율 자리 중 한 곳이라도 다른 도로 위면 내려앉힌다
const walkDips = []; // 내려앉은·경사진 보도 조각(캐릭터 발밑 높이) — 나머지 보도는 walkBands가 보도 높이로 처리

// 단면마다 높이(h: 0 = 도로 높이, 1 = 보도 높이)와 실제 y — 막힌 곳에서 멀어질수록 경사를 따라 올라간다
function sidewalkHeights(secs) {
  const n = secs.length;
  const dist = new Array(n).fill(Infinity);
  let last = -Infinity;
  for (let i = 0; i < n; i++) { if (secs[i].blocked) last = secs[i].d; dist[i] = secs[i].d - last; }
  last = Infinity;
  for (let i = n - 1; i >= 0; i--) { if (secs[i].blocked) last = secs[i].d; dist[i] = Math.min(dist[i], last - secs[i].d); }
  const ramp = SIDEWALK_RAMP_RAW * WORLD_SCALE;
  secs.forEach((sc, i) => {
    const t = Math.min(1, dist[i] / ramp);
    sc.h = t * t * (3 - 2 * t);
    sc.y = SIDEWALK_LOW_Y + sc.h * (SIDEWALK_TOP_Y - SIDEWALK_LOW_Y);
  });
}
// 띠(안쪽 점들 A, 바깥 점들 B)를 단면별 높이 ys(메시 기준 높이에서 잰 값)로 추가
function pushStripY(store, A, B, ys) {
  const base = store.pos.length / 3;
  const tileW = SIDEWALK_TILE_RAW * WORLD_SCALE;
  for (let k = 0; k < A.length; k++) {
    store.pos.push(A[k][0], ys[k], A[k][1], B[k][0], ys[k], B[k][1]);
    store.uv.push(A[k][0] / tileW, A[k][1] / tileW, B[k][0] / tileW, B[k][1] / tileW);
  }
  for (let k = 0; k < A.length - 1; k++) {
    const a0 = base + k * 2, a1 = a0 + 1, b0 = a0 + 2, b1 = a0 + 3;
    store.idx.push(a0, b0, a1, a1, b0, b1);
  }
}
// 바닥(0)부터 점마다 다른 높이 ys(절대 높이)까지 세운 면(연석 — 내려앉은 곳은 높이가 0이라 안 보인다)
// y0s를 안 주면(옛 호출부 호환) 바닥을 0으로 — 줄 때는 그 자리 지형 높이를 넘겨서, 연석이 실제
// 지형이 0에서 먼 곳(이번 지형 작업 이후)에서 세로로 길게 늘어나 보이는 벽처럼 되는 걸 막는다
// (2026-11-26 발견 — 극동미라주 근처 보도 "깨짐"의 진짜 원인이었다: 연석 바닥이 항상 y=0에
// 고정돼 있어서, 그 자리 실제 지형이 y=0과 많이 다르면 연석이 수 미터짜리 수직 벽처럼 보였다).
function pushVerticalQuadStripY(store, pts2d, ys, y0s) {
  const base = store.pos.length / 3;
  pts2d.forEach(([x, z], k) => store.pos.push(x, y0s ? y0s[k] : 0, z, x, ys[k], z));
  for (let i = 0; i < pts2d.length - 1; i++) {
    const a0 = base + i * 2, a1 = a0 + 1, b0 = a0 + 2, b1 = a0 + 3;
    store.idx.push(a0, b0, a1, a1, b0, b1);
  }
}
function addWalkDip(poly, ax, az, bx, bz, y0, y1) {
  const xs = poly.map((q) => q[0]), zs = poly.map((q) => q[1]);
  const ux = bx - ax, uz = bz - az;
  walkDips.push({ poly, ax, az, ux, uz, len2: ux * ux + uz * uz || 1e-9, y0, y1,
    minx: Math.min(...xs), maxx: Math.max(...xs), minz: Math.min(...zs), maxz: Math.max(...zs) });
}
// 보도 띠 하나를 그린다 — secs: [{ d(띠를 따라 잰 거리), c: [x,z](높이 보간 기준점), at(o)(안쪽 가장자리에서 바깥으로 o),
// inner, outer, blocked }]. opts: { style, width, platform(걷는 높이를 다각형으로), ped(행인 길), railing }
// 곧게 이어지고(방향 차 0.15° 미만) 높이·폭이 같은 단면들은 양 끝만 남긴다. 한 조각이 너무 길어지지 않게 최대 8m.
function decimateSidewalkSecs(secs) {
  const n = secs.length;
  if (n <= 2) return secs;
  const MAXLEN2 = (8 * WORLD_SCALE) ** 2;
  const out = [secs[0]];
  let last = secs[0];
  for (let i = 1; i < n - 1; i++) {
    const p = secs[i - 1], c = secs[i], q = secs[i + 1];
    const keep =
      Math.abs(c.y - p.y) > 1e-6 || Math.abs(c.y - q.y) > 1e-6 ||
      Math.abs((c.effW ?? 0) - (p.effW ?? 0)) > 1e-6 || Math.abs((c.effW ?? 0) - (q.effW ?? 0)) > 1e-6 ||
      (() => {
        const ax = c.inner[0] - p.inner[0], az = c.inner[1] - p.inner[1], bx = q.inner[0] - c.inner[0], bz = q.inner[1] - c.inner[1];
        const la = Math.hypot(ax, az), lb = Math.hypot(bx, bz);
        if (la < 1e-9 || lb < 1e-9) return false;
        return Math.abs(ax * bz - az * bx) / (la * lb) > 0.0026;
      })() ||
      (c.inner[0] - last.inner[0]) ** 2 + (c.inner[1] - last.inner[1]) ** 2 > MAXLEN2;
    if (keep) { out.push(c); last = c; }
  }
  out.push(secs[n - 1]);
  return out;
}
const sidewalkQuadGrid = new Map(), SW_QUAD_CELL = 1.2; // 보도 띠 조각(월드 좌표 사각형) 격자
function onRaisedSidewalk(x, z) {
  const gx = Math.floor(x / SW_QUAD_CELL), gz = Math.floor(z / SW_QUAD_CELL);
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const list = sidewalkQuadGrid.get((gx + i) * 100003 + gz + j);
    if (list) for (const q of list) if (pointInPoly2(x, z, q)) return true;
  }
  return false;
}
function emitSidewalkBand(stores, secs, opts) {
  if (secs.length < 2) return;
  const lineW = SIDEWALK_YELLOW_W_RAW * WORLD_SCALE;
  const inset = SIDEWALK_YELLOW_INSET_RAW * WORLD_SCALE;
  sidewalkHeights(secs);
  // 볼라드 자리 판정용: 턱이 다 올라온(보도 높이 그대로인) 조각을 격자에 넣어 둔다
  for (let i = 0; i < secs.length - 1; i++) {
    const a = secs[i], b = secs[i + 1];
    if (a.h < 0.999 || b.h < 0.999) continue;
    const q = [a.inner, a.outer, b.outer, b.inner];
    const cx = (a.inner[0] + b.outer[0]) / 2, cz = (a.inner[1] + b.outer[1]) / 2;
    const key = Math.floor(cx / SW_QUAD_CELL) * 100003 + Math.floor(cz / SW_QUAD_CELL);
    let list = sidewalkQuadGrid.get(key);
    if (!list) sidewalkQuadGrid.set(key, (list = []));
    list.push(q);
  }
  // 실제 지형(GLB)이 있으면 그 자리 실측 높이도 더한다 — sc.y 자체는(옛 평지 가정) 도로·연석의
  // 상대적인 턱 높이만 담당하고, 전역 높낮이는 여기서 더해 준다(건물·캐릭터와 같은 방식).
  const terrainAt = (sc) => getTerrainY(sc.c[0], sc.c[1]); // 행인 경로 높이에만 쓴다(그림은 conformToTerrain이 붙인다)
  // 그림용 단면은 곧고 높이·폭이 같은 구간을 한 조각으로 합친다(판정은 0.6m 간격 그대로 — secs 전체를 쓴다).
  // 예전엔 보도·연석·노란 선이 0.6m마다 잘려 각각 삼각형 60만 개 가까이 됐다(2026-12-06 측정).
  const dsecs = decimateSidewalkSecs(secs);
  const ys = dsecs.map((sc) => sc.y - SIDEWALK_TOP_Y);
  const A = dsecs.map((sc) => sc.inner), B = dsecs.map((sc) => sc.outer);
  pushStripY(sideStore(stores, opts.style), A, B, ys);
  // 연석 벽 바닥은 그 자리 지형 높이로(꼭대기 ys와 같은 지형 기준이라야 벽 높이가 턱 높이만큼으로
  // 일정하게 유지된다) — 도로 rank 높이(약 0.055~0.07)는 연석 높이(SIDEWALK_TOP_Y=0.1)에 비해
  // 작아서 무시해도 눈에 띄지 않는다.
  pushVerticalQuadStripY(stores.curb, A, dsecs.map((sc) => sc.y)); // 도로 쪽 연석 면
  [secs[0], secs[secs.length - 1]].forEach((sc) => pushVerticalQuadStripY(stores.curb, [sc.inner, sc.outer], [sc.y, sc.y])); // 띠 끝 단면
  pushStripY(stores.line, dsecs.map((sc) => sc.at(inset)), dsecs.map((sc) => sc.at(inset + lineW)), ys);
  // 걷는 높이: 보도 높이 그대로인 구간은 다각형(platform) 또는 walkBands, 내려앉은·경사진 곳은 조각(walkDips)으로
  const full = (sc) => sc.h >= 0.999;
  let lowStart = -1;
  for (let i = 0; i < secs.length - 1; i++) {
    const s0 = secs[i], s1 = secs[i + 1];
    if (full(s0) && full(s1)) continue;
    if (s0.h < 0.001 && s1.h < 0.001) {
      // 완전히 내려앉은 단면이 이어지면 한 조각으로 합친다(조각 수를 줄이려고)
      if (lowStart < 0) lowStart = i;
      if (i + 1 < secs.length - 1 && secs[i + 2].h < 0.001) continue;
      const a = secs[lowStart], b = s1;
      addWalkDip([a.inner, a.outer, b.outer, b.inner], a.c[0], a.c[1], b.c[0], b.c[1], SIDEWALK_LOW_Y, SIDEWALK_LOW_Y);
      lowStart = -1;
      continue;
    }
    addWalkDip([s0.inner, s0.outer, s1.outer, s1.inner], s0.c[0], s0.c[1], s1.c[0], s1.c[1], s0.y, s1.y);
  }
  if (opts.platform) {
    let run = [];
    const flushRun = () => {
      if (run.length >= 2) addPolyPlatform([...run.map((sc) => sc.inner), ...run.map((sc) => sc.outer).reverse()], SIDEWALK_TOP_Y);
      run = [];
    };
    secs.forEach((sc) => { if (full(sc)) run.push(sc); else flushRun(); });
    flushRun();
  }
  if (opts.ped && secs.length >= 6) {
    // 행인이 걸을 보도 중앙선(월드 좌표, 점마다 높이)
    const mid = secs.map((sc) => sc.at(Math.min(opts.width, sc.effW ?? opts.width) * 0.62));
    const pcum = [0];
    for (let i = 1; i < mid.length; i++) pcum.push(pcum[i - 1] + Math.hypot(mid[i][0] - mid[i - 1][0], mid[i][1] - mid[i - 1][1]));
    pedPaths.push({
      pts: mid, ys: secs.map((sc) => sc.y + terrainAt(sc)), cum: pcum, len: pcum[pcum.length - 1], w: opts.width,
      curb: secs.map((sc) => sc.at(0)), effW: secs.map((sc) => Math.min(opts.width, sc.effW ?? opts.width)), // 따릉이 대여소 자리 고르기용
    });
  }
  if (opts.railing) {
    // 울타리는 보도 높이 그대로인 구간에만(내려앉은 곳 = 길이 지나가는 곳은 비운다)
    const o = RAILING_INSET_RAW * WORLD_SCALE;
    const rw = 0.012;
    const spacing = RAILING_POST_SPACING_RAW * WORLD_SCALE;
    let run = [];
    const flushRail = () => {
      if (run.length >= 2) {
        pushStrip(stores.rail, run.map((sc) => sc.at(o - rw)), run.map((sc) => sc.at(o + rw)), RAILING_H);
        pushStrip(stores.rail, run.map((sc) => sc.at(o - rw * 0.7)), run.map((sc) => sc.at(o + rw * 0.7)), RAILING_H * 0.5);
        let next = run[0].d;
        for (const sc of run) {
          if (sc.d + 1e-6 >= next) {
            stores.posts.push(sc.at(o));
            next = sc.d + spacing;
          }
        }
        stores.posts.push(run[run.length - 1].at(o));
      }
      run = [];
    };
    secs.forEach((sc) => { if (full(sc)) run.push(sc); else flushRail(); });
    flushRail();
  }
}

// 도로 가장자리에서 바깥으로 스캔해 1.2m 넘는 수직 옹벽·단차 또는 금북초 교문 진입로(계단 에셋)가 나오면 그 직전에서 보도 폭을 끊는다
const clipCliffCache = { shapes: null, gbRamp: null };
function clipSidewalkWidthAtCliff(at, maxW) {
  if (!terrainShapes.length && !parkHillsWalkIndices.size) return maxW;
  if (clipCliffCache.shapes !== terrainShapes) {
    clipCliffCache.shapes = terrainShapes;
    clipCliffCache.gbRamp = terrainShapes.find((S) => S.name.includes("금북초 교문 진입로")) || null;
  }
  const gbRamp = clipCliffCache.gbRamp;
  // 빠른 확인: 보도 안쪽·바깥 끝이 같은 구역(또는 둘 다 구역 밖)이고 금파힐 바닥도 아니며 높이 차가 작으면 옹벽이 없다
  {
    const pa = at(0), pb = at(maxW);
    const ha = shapeHitAt(pa[0], pa[1], -1), hb = shapeHitAt(pb[0], pb[1], -1);
    const sa = ha ? ha.si : -1, sb = hb ? hb.si : -1;
    const inGb = gbRamp && [pa, pb].some(([x, z]) => x >= gbRamp.box[0] && x <= gbRamp.box[2] && z >= gbRamp.box[1] && z <= gbRamp.box[3]);
    if (sa === sb && !inGb && parkHillsWalkHeightAt(pa[0], pa[1]) === null && parkHillsWalkHeightAt(pb[0], pb[1]) === null
      && Math.abs(getTerrainY(pa[0], pa[1]) - getTerrainY(pb[0], pb[1])) < 0.6 * WORLD_SCALE) return maxW;
  }
  const inGbRamp = (x, z) => {
    if (!gbRamp) return false;
    const [x0, z0, x1, z1] = gbRamp.box;
    if (x < x0 || x > x1 || z < z0 || z > z1) return false;
    return pointInPoly2(x, z, gbRamp.poly);
  };
  const step = 0.5 * WORLD_SCALE;
  const p0 = at(0);
  let prevY = getTerrainY(p0[0], p0[1]);
  for (let o = step; o <= maxW + 1e-6; o += step) {
    const oCur = Math.min(o, maxW);
    const p = at(oCur);
    const ty = getTerrainY(p[0], p[1]);
    if (inGbRamp(p[0], p[1]) || Math.abs(ty - prevY) > 1.2 * WORLD_SCALE) {
      let lo = Math.max(0, o - step), hi = oCur;
      for (let it = 0; it < 4; it++) {
        const mid = (lo + hi) * 0.5;
        const pm = at(mid);
        if (inGbRamp(pm[0], pm[1]) || Math.abs(getTerrainY(pm[0], pm[1]) - prevY) > 1.2 * WORLD_SCALE) hi = mid;
        else lo = mid;
      }
      return Math.max(0.2 * WORLD_SCALE, lo - 0.08 * WORLD_SCALE);
    }
    prevY = ty;
  }
  return maxW;
}

// 체인 양 끝에서 폭이 더 좁은 길과 거의 곧게(20° 미만) 이어지면 좁혀야 할 양과 길이를 돌려준다(월드 단위)
const TAPER_MAX_ANGLE = (20 * Math.PI) / 180;
const sidewalkTaperSpots = []; // 좁혀 이은 자리(raw) — 점검용
function chainEndTapers(members, conns, roadW, sideW, total) {
  const out = [];
  const W = WORLD_SCALE;
  const ends = [
    { m: members[0], end: members[0].reversed ? "b" : "a", atStart: true },
    { m: members[members.length - 1], end: members[members.length - 1].reversed ? "a" : "b", atStart: false },
  ];
  for (const e of ends) {
    const j = conns[e.m.idx][e.end];
    if (j == null) continue;
    const nb = ROAD_SEGMENTS[j];
    if (!nb.sidewalk || isDeckRoad(nb)) continue;
    if (joinAngle(e.m.idx, e.end, j, conns[e.m.idx][e.end + "Which"]) > TAPER_MAX_ANGLE) continue;
    const dHalf = roadW / 2 - (nb.width * W) / 2, dSw = sideW - nb.sidewalk * W;
    // 넓은 쪽만 좁힌다(도로가 같으면 보도가 넓은 쪽)
    if (!(dHalf > 1e-4 || (Math.abs(dHalf) <= 1e-4 && dSw > 1e-4))) continue;
    const lenRaw = Math.max(6, Math.min(30, (Math.abs(dHalf) * 6 + Math.abs(dSw) * 3) / W));
    out.push({ atStart: e.atStart, dHalf: Math.max(0, dHalf), dSw, len: Math.min(lenRaw * W, total * 0.45), total });
    const pe = e.end === "a" ? ROAD_SEGMENTS[e.m.idx].a : ROAD_SEGMENTS[e.m.idx].b;
    sidewalkTaperSpots.push([pe[0], pe[1]]);
  }
  return out;
}
// 두 도로가 이음매에서 꺾이는 각(0 = 일직선)
function joinAngle(i, whichI, j, whichJ) {
  const dirAt = (seg, which, outward) => {
    const pts = roadPolyline(seg), n = pts.length;
    let dx, dz;
    if (which === "a") { dx = pts[1][0] - pts[0][0]; dz = pts[1][1] - pts[0][1]; }
    else { dx = pts[n - 2][0] - pts[n - 1][0]; dz = pts[n - 2][1] - pts[n - 1][1]; }
    const l = Math.hypot(dx, dz) || 1;
    return outward ? [dx / l, dz / l] : [-dx / l, -dz / l];
  };
  const u = dirAt(ROAD_SEGMENTS[i], whichI, false), v = dirAt(ROAD_SEGMENTS[j], whichJ, true);
  return Math.acos(Math.max(-1, Math.min(1, u[0] * v[0] + u[1] * v[1])));
}
function collectChainSidewalk(members, stores, conns) {
  const first = ROAD_SEGMENTS[members[0].idx];
  const { pts: fullRawPts, gaps, len: fullRawLen } = chainGeometry(members);
  if (fullRawPts.length < 2) return;
  const clip = clipPolylineForEastPortal(fullRawPts);
  const rawPts = clip ? clip.pts : fullRawPts;
  let rawLen = fullRawLen;
  if (clip) {
    rawLen = 0;
    for (let i = 1; i < rawPts.length; i++) rawLen += Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]);
  }
  const roadW = first.width * WORLD_SCALE;
  const sideW = first.sidewalk * WORLD_SCALE;
  // 이 체인의 구간들과, 거기에 단순 이음매로 붙은 도로는 "다른 도로"로 치지 않는다
  const ignore = new Set();
  members.forEach((m) => {
    ignore.add(m.idx);
    if (conns[m.idx].a != null) ignore.add(conns[m.idx].a);
    if (conns[m.idx].b != null) ignore.add(conns[m.idx].b);
  });
  // 폭이 다른 길과 곧게 이어지는 끝: 넓은 쪽 보도(연석·폭)를 이음매까지 S자로 좁혀 계단처럼 꺾이지 않게 한다
  const tapers = clip ? [] : chainEndTapers(members, conns, roadW, sideW, rawLen * WORLD_SCALE);
  const taperAt = (dg) => {
    let dh = 0, ds = 0;
    for (const tp of tapers) {
      const dist = tp.atStart ? dg : tp.total - dg;
      if (dist >= tp.len) continue;
      const t = 1 - Math.max(0, dist) / tp.len, s = t * t * (3 - 2 * t);
      dh = Math.max(dh, tp.dHalf * s);
      ds = tp.dSw > 0 ? Math.max(ds, tp.dSw * s) : Math.min(ds, tp.dSw * s);
    }
    return { inner: roadW / 2 - dh, sw: sideW - ds };
  };
  for (const [s0, s1] of markedRanges(rawLen, gaps)) {
    const sub = slicePolyline(rawPts, s0, s1);
    if (sub.length < 2) continue;
    const pts = sub.map(([x, z]) => [x * WORLD_SCALE, z * WORLD_SCALE]);
    const d0 = s0 * WORLD_SCALE; // 체인 시작에서 이 조각 시작까지(월드)
    for (let i = 0; i < pts.length - 1; i++) {
      walkBands.push({ ax: pts[i][0], az: pts[i][1], bx: pts[i + 1][0], bz: pts[i + 1][1], inner: roadW / 2, outer: roadW / 2 + sideW });
    }
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const L = cum[cum.length - 1];
    const h = SIDEWALK_SAMPLE_RAW * WORLD_SCALE;
    const stations = [];
    for (let d = 0; d < L; d += h) stations.push(d);
    stations.push(L);
    // 단면의 방향은 앞뒤 점을 같이 보고 정해서(이음매에서 꺾이는 각을 나눠 가짐) 보도가 매끈하게 돈다
    // 누적 길이(cum)로 해당 구간을 이분 탐색 — 매번 처음부터 훑던 pointAlongPolyline은 긴 도로에서 느렸다(2026-12-06)
    const atDist = (dist) => {
      let lo = 0, hi = pts.length - 2;
      while (lo < hi) { const m = (lo + hi) >> 1; if (cum[m + 1] >= dist) hi = m; else lo = m + 1; } // 예전과 같게: dist ≤ 구간 끝인 첫 구간
      const i = lo, [x1, z1] = pts[i], [x2, z2] = pts[i + 1];
      const dx = x2 - x1, dz = z2 - z1, len = Math.hypot(dx, dz) || 1e-6;
      const t = Math.max(0, Math.min(1, (dist - cum[i]) / len));
      return { x: x1 + dx * t, z: z1 + dz * t, dirX: dx / len, dirZ: dz / len };
    };
    const samples = stations.map((d) => {
      const q = atDist(d);
      const q0 = atDist(Math.max(0, d - h * 0.5));
      const q1 = atDist(Math.min(L, d + h * 0.5));
      let tx = q0.dirX + q1.dirX, tz = q0.dirZ + q1.dirZ;
      const tl = Math.hypot(tx, tz) || 1;
      return { x: q.x, z: q.z, tx: tx / tl, tz: tz / tl, d };
    });
    // 좁아지는 구간은 걷는 높이(walkBands)도 그 모양대로 더해 준다(도로였던 자리가 보도가 되니까)
    if (tapers.length) {
      for (let i = 0; i < samples.length - 1; i++) {
        const ta = taperAt(d0 + samples[i].d), tb = taperAt(d0 + samples[i + 1].d);
        if (ta.inner >= roadW / 2 - 1e-6 && tb.inner >= roadW / 2 - 1e-6) continue;
        walkBands.push({ ax: samples[i].x, az: samples[i].z, bx: samples[i + 1].x, bz: samples[i + 1].z, inner: Math.min(ta.inner, tb.inner), outer: Math.max(ta.inner + ta.sw, tb.inner + tb.sw) });
      }
    }
    [-1, 1].forEach((dir) => {
      const secs = samples.map((q) => {
        const nx = -q.tz * dir, nz = q.tx * dir; // 도로 바깥쪽 법선
        const tp = taperAt(d0 + q.d);
        const at = (o) => [q.x + nx * (tp.inner + o), q.z + nz * (tp.inner + o)];
        const effW = clipSidewalkWidthAtCliff(at, tp.sw);
        // 보도 폭 안쪽·가운데·바깥 중 한 곳이라도 다른 도로 위면 그 자리는 도로 높이로(비스듬히 지나가는 길도 다 덮게)
        const blocked = SIDEWALK_PROBES.some((f) => { const p = at(effW * f); return pointOnRoad(p[0], p[1], ignore); });
        const inner = at(0), outer = at(effW);
        return { d: q.d, c: [(inner[0] + outer[0]) / 2, (inner[1] + outer[1]) / 2], at, inner, outer, effW, blocked };
      });
      emitSidewalkBand(stores, secs, { style: swStyleOf(first), width: sideW, ped: true, railing: !!first.railing });
    });
  }
}

// 폭이 다른 두 구간이 꺾여서 이어지는 자리(체인이 끊기는 곳): 바깥쪽에 부채꼴 보도를 채워 끊기지 않게 한다
function buildSidewalkJoints(conns, chainOf, stores) {
  const endDir = (seg, which, outward) => {
    const pts = roadPolyline(seg);
    const n = pts.length;
    let dx, dz;
    if (which === "a") { dx = pts[1][0] - pts[0][0]; dz = pts[1][1] - pts[0][1]; }
    else { dx = pts[n - 2][0] - pts[n - 1][0]; dz = pts[n - 2][1] - pts[n - 1][1]; }
    const len = Math.hypot(dx, dz) || 1;
    return outward ? [dx / len, dz / len] : [-dx / len, -dz / len];
  };
  const lineW = SIDEWALK_YELLOW_W_RAW * WORLD_SCALE;
  const inset = SIDEWALK_YELLOW_INSET_RAW * WORLD_SCALE;
  ROAD_SEGMENTS.forEach((seg, i) => {
    ["a", "b"].forEach((which) => {
      const j = conns[i][which];
      if (j == null || j < i) return;
      if (chainOf.get(i) != null && chainOf.get(i) === chainOf.get(j)) return; // 같은 체인이면 이미 한 줄로 이어졌다
      const segJ = ROAD_SEGMENTS[j];
      if (!seg.sidewalk || !segJ.sidewalk || isDeckRoad(seg) || isDeckRoad(segJ)) return;
      const whichJ = conns[i][which + "Which"];
      const u = endDir(seg, which, false);
      const v = endDir(segJ, whichJ, true);
      const turn = u[0] * v[1] - u[1] * v[0];
      const angle = Math.acos(Math.max(-1, Math.min(1, u[0] * v[0] + u[1] * v[1])));
      if (angle < (2 * Math.PI) / 180) return;
      // 폭이 다르고 거의 곧으면 넓은 쪽 보도가 이음매에서 좁은 쪽 폭까지 S자로 좁아지니(chainEndTapers) 부채꼴도 좁은 폭에 맞춘다
      const tapered = angle <= TAPER_MAX_ANGLE && (seg.width !== segJ.width || seg.sidewalk !== segJ.sidewalk);
      const pi = which === "a" ? seg.a : seg.b;
      const pj = whichJ === "a" ? segJ.a : segJ.b;
      const P = [((pi[0] + pj[0]) / 2) * WORLD_SCALE, ((pi[1] + pj[1]) / 2) * WORLD_SCALE];
      const ri = ((tapered ? Math.min(seg.width, segJ.width) : Math.max(seg.width, segJ.width)) / 2) * WORLD_SCALE;
      const ro = ri + Math.min(seg.sidewalk, segJ.sidewalk) * WORLD_SCALE;
      const side = turn > 0 ? -1 : 1;
      const n1 = [-u[1] * side, u[0] * side];
      const n2 = [-v[1] * side, v[0] * side];
      const a1 = Math.atan2(n1[1], n1[0]);
      let da = Math.atan2(n2[1], n2[0]) - a1;
      while (da > Math.PI) da -= 2 * Math.PI;
      while (da < -Math.PI) da += 2 * Math.PI;
      const steps = Math.max(2, Math.ceil(Math.abs(da) / ((8 * Math.PI) / 180)));
      const arc = (r) => {
        const out = [];
        for (let k = 0; k <= steps; k++) {
          const t = a1 + (da * k) / steps;
          out.push([P[0] + Math.cos(t) * r, P[1] + Math.sin(t) * r]);
        }
        return out;
      };
      const inner = arc(ri);
      const outer = [];
      for (let k = 0; k <= steps; k++) {
        const t = a1 + (da * k) / steps;
        const ct = Math.cos(t), st = Math.sin(t);
        const effW = clipSidewalkWidthAtCliff((o) => [P[0] + ct * (ri + o), P[1] + st * (ri + o)], ro - ri);
        outer.push([P[0] + ct * (ri + effW), P[1] + st * (ri + effW)]);
      }
      const tP = 0; // 평평하게 — 지형 높이는 conformToTerrain()이
      pushStrip(sideStore(stores, swStyleOf(seg)), inner, outer, tP);
      pushVerticalQuadStrip(stores.curb, inner, tP, tP + SIDEWALK_TOP_Y);
      pushStrip(stores.line, arc(ri + inset), arc(ri + inset + lineW), tP);
    });
  });
}

// 교차로 모서리: 서로 이웃한 두 길의 보도 끝을 둥근 모서리(연석 곡선)로 이어 준다.
// 두 길의 도로 가장자리 선이 만나는 점(K) 앞에서 반지름 r만큼 곡선으로 돌린다.
const cornerFillPos = []; // 교차로 모서리 아스팔트 메움(buildSidewalkCorners)
function buildSidewalkCorners(stores) {
  const ends = [];
  ROAD_SEGMENTS.forEach((seg, i) => {
    ends.push({ i, which: "a", x: seg.a[0], z: seg.a[1] });
    ends.push({ i, which: "b", x: seg.b[0], z: seg.b[1] });
  });
  const used = new Set();
  const groups = [];
  ends.forEach((e, k) => {
    if (used.has(k)) return;
    const g = [e];
    used.add(k);
    ends.forEach((o, m) => {
      if (!used.has(m) && Math.hypot(o.x - e.x, o.z - e.z) < JOIN_RAW) { g.push(o); used.add(m); }
    });
    if (g.length >= 3) groups.push(g);
  });
  for (const g of groups) {
    const arms = g.map((e) => {
      const seg = ROAD_SEGMENTS[e.i];
      const rawPts = roadPolyline(seg);
      const pts = rawPts.map(([x, z]) => [x * WORLD_SCALE, z * WORLD_SCALE]);
      let rawLen = 0;
      for (let i = 1; i < rawPts.length; i++) rawLen += Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]);
      const n = pts.length;
      // 교차로에서 멀어지는 방향(정렬용)
      let dx, dz;
      if (e.which === "a") { dx = pts[1][0] - pts[0][0]; dz = pts[1][1] - pts[0][1]; }
      else { dx = pts[n - 2][0] - pts[n - 1][0]; dz = pts[n - 2][1] - pts[n - 1][1]; }
      const dl = Math.hypot(dx, dz) || 1;
      // has: 이 길에 보도가 있는지 — 보도가 없는 길도 모서리의 한쪽 끝(도로 가장자리)은 알아야 해서 자리(P)는 구한다
      const arm = { e, seg, angle: Math.atan2(dz / dl, dx / dl), has: !!seg.sidewalk && !isDeckRoad(seg), sw: (seg.sidewalk || 0) * WORLD_SCALE };
      const ranges = markedRanges(rawLen, (roadMarkings.junctionGaps || roadMarkings.gaps)[e.i] || []);
      if (!ranges.length) return arm;
      const sEnd = e.which === "a" ? ranges[0][0] : ranges[ranges.length - 1][1];
      const q = pointAlongPolyline(pts, sEnd * WORLD_SCALE);
      const away = e.which === "a" ? [q.dirX, q.dirZ] : [-q.dirX, -q.dirZ];
      Object.assign(arm, { P: [q.x, q.z], away, half: (seg.width * WORLD_SCALE) / 2 });
      return arm;
    });
    arms.sort((p, q) => p.angle - q.angle);
    // 교차로 가운데(모서리 둥근 연석 안쪽 빈틈을 아스팔트로 메울 때 부채꼴 중심)
    const withP = arms.filter((a) => a.P);
    const J = withP.length ? [withP.reduce((t, a) => t + a.P[0], 0) / withP.length, withP.reduce((t, a) => t + a.P[1], 0) / withP.length] : null;
    const ignore = new Set(g.map((e) => e.i));
    const probe = (pt) => pointOnRoad(pt[0], pt[1], ignore);
    // 띠의 안쪽 점들 Q와 바깥 법선 N으로 단면 목록을 만들어 그린다(다른 도로가 지나가면 그 자리는 도로 높이로)
    const band = (Q, N, W, style) => {
      let d = 0;
      const secs = Q.map((pt, idx) => {
        if (idx) d += Math.hypot(pt[0] - Q[idx - 1][0], pt[1] - Q[idx - 1][1]);
        const n = N[idx];
        const at = (o) => [pt[0] + n[0] * o, pt[1] + n[1] * o];
        const effW = clipSidewalkWidthAtCliff(at, W);
        const outer = at(effW);
        return { d, c: [(pt[0] + outer[0]) / 2, (pt[1] + outer[1]) / 2], at, inner: pt, outer, effW, blocked: SIDEWALK_PROBES.some((f) => probe(at(effW * f))) };
      });
      emitSidewalkBand(stores, secs, { style, width: W, platform: true });
    };
    for (let k = 0; k < arms.length; k++) {
      const A = arms[k], B = arms[(k + 1) % arms.length];
      if (!A.P || !B.P) continue;
      let delta = B.angle - A.angle;
      if (delta <= 0) delta += 2 * Math.PI;
      const nA = [-A.away[1], A.away[0]]; // A의 반시계 쪽(=B 쪽 블록)
      const nB = [B.away[1], -B.away[0]]; // B의 시계 쪽(=A 쪽 블록)
      const IA = [A.P[0] + nA[0] * A.half, A.P[1] + nA[1] * A.half];
      const IB = [B.P[0] + nB[0] * B.half, B.P[1] + nB[1] * B.half];
      if (delta >= (170 * Math.PI) / 180 && delta <= (190 * Math.PI) / 180) {
        // 거의 일직선으로 마주 보는 두 길 사이(ㅏ자의 막힌 쪽 등): 그 사이로 들어오는 길이 없으니 보도를 곧게 이어 준다
        if (!A.has || !B.has) continue;
        const len = Math.hypot(IB[0] - IA[0], IB[1] - IA[1]);
        if (len < 1e-4) continue;
        const steps = Math.max(1, Math.ceil(len / (SIDEWALK_SAMPLE_RAW * WORLD_SCALE)));
        const Q = [], N = [];
        for (let st = 0; st <= steps; st++) {
          const t = st / steps;
          Q.push([IA[0] + (IB[0] - IA[0]) * t, IA[1] + (IB[1] - IA[1]) * t]);
          let nx = nA[0] * (1 - t) + nB[0] * t, nz = nA[1] * (1 - t) + nB[1] * t;
          const nl = Math.hypot(nx, nz) || 1;
          N.push([nx / nl, nz / nl]);
        }
        band(Q, N, Math.min(A.sw, B.sw), swStyleOf(A.seg));
        continue;
      }
      if (delta > (190 * Math.PI) / 180) continue; // 그보다 더 벌어진 쪽은 모서리가 아니다
      if (!A.has && !B.has) continue; // 둘 중 한 길에만 보도가 있어도 모서리를 둥글게 돌려 준다
      const gA = [-A.away[0], -A.away[1]], gB = [-B.away[0], -B.away[1]]; // 교차로 쪽으로
      const dxy = [IB[0] - IA[0], IB[1] - IA[1]];
      const det = -gA[0] * gB[1] + gA[1] * gB[0];
      if (Math.abs(det) < 1e-6) continue;
      const u = (dxy[0] * -gB[1] - dxy[1] * -gB[0]) / det;
      const v = (gA[0] * dxy[1] - gA[1] * dxy[0]) / det;
      if (u < 0 || v < 0) continue;
      const rf = Math.min(u, v, SIDEWALK_CORNER_MAX_RAW * WORLD_SCALE);
      const K = [IA[0] + gA[0] * u, IA[1] + gA[1] * u];
      const TA = [IA[0] + gA[0] * (u - rf), IA[1] + gA[1] * (u - rf)];
      const TB = [IB[0] + gB[0] * (v - rf), IB[1] + gB[1] * (v - rf)];
      const Q = [IA];
      if (u - rf > 1e-4) Q.push(TA);
      const steps = 10;
      for (let s = 1; s < steps; s++) {
        const t = s / steps, w = 1 - t;
        Q.push([w * w * TA[0] + 2 * w * t * K[0] + t * t * TB[0], w * w * TA[1] + 2 * w * t * K[1] + t * t * TB[1]]);
      }
      if (v - rf > 1e-4) Q.push(TB);
      Q.push(IB);
      // 각 점에서 블록 쪽(바깥) 법선
      const W = A.has && B.has ? Math.min(A.sw, B.sw) : Math.max(A.sw, B.sw);
      const normals = Q.map((p, idx) => {
        const a = Q[Math.max(0, idx - 1)], b = Q[Math.min(Q.length - 1, idx + 1)];
        let tx = b[0] - a[0], tz = b[1] - a[1];
        const tl = Math.hypot(tx, tz) || 1;
        tx /= tl; tz /= tl;
        let nx = -tz, nz = tx;
        const f = idx / (Q.length - 1);
        const hx = nA[0] * (1 - f) + nB[0] * f, hz = nA[1] * (1 - f) + nB[1] * f;
        if (nx * hx + nz * hz < 0) { nx = -nx; nz = -nz; }
        return [nx, nz];
      });
      // 모서리가 다른(이 교차로에 속하지 않은) 도로 위로 넘어가는 부분은 도로 높이로 내려앉힌다
      band(Q, normals, W, swStyleOf(A.has ? A.seg : B.seg));
      // 둥근 연석과 두 도로 끝 사이에 생기는 빈틈(잔디가 비쳐 보이던 삼각형)을 도로 아래 아스팔트로 메운다
      if (J) {
        for (let i = 0; i < Q.length - 1; i++) {
          const a = Q[i], b = Q[i + 1];
          const cr = (a[0] - J[0]) * (b[1] - J[1]) - (a[1] - J[1]) * (b[0] - J[0]);
          if (cr < 0) cornerFillPos.push(J[0], 0, J[1], a[0], 0, a[1], b[0], 0, b[1]);
          else cornerFillPos.push(J[0], 0, J[1], b[0], 0, b[1], a[0], 0, a[1]);
        }
      }
    }
  }
  if (cornerFillPos.length) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(cornerFillPos, 3));
    geo.computeVertexNormals();
    if (PAVING_TILE_RAW.asphalt) addPlanarUV(geo, PAVING_TILE_RAW.asphalt * WORLD_SCALE);
    const mat = roadSurfaceMaterial("asphalt").clone();
    mat.polygonOffset = true; mat.polygonOffsetFactor = 2; mat.polygonOffsetUnits = 2; // 다른 도로면보다 항상 뒤
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.y = ROAD_LAYER_BASE_Y - 0.004; // 어느 도로면보다 아래, 지형보다는 위
    mesh.receiveShadow = true;
    scene.add(mesh);
    cornerFillPos.length = 0;
  }
}

// 교차로 구역(INTERSECTION_ZONES) 둘레에 보행도로(보도블록·연석·황색 경계선)를 두른다.
// 구역 경계에서 실제 도로(차로)가 맞닿는 구간은 자동으로 비워 횡단보도·차량 진입을 막지 않는다.
function buildIntersectionZoneSidewalks(stores) {
  if (!INTERSECTION_ZONES.length) return;
  const W = WORLD_SCALE;
  const lineW = SIDEWALK_YELLOW_W_RAW * W;
  const inset = SIDEWALK_YELLOW_INSET_RAW * W;
  const PROBES = [0.12, 0.5, 0.85];
  INTERSECTION_ZONES.forEach((zone) => {
    if (!zone || !zone.sidewalk || zone.sidewalk <= 0 || !Array.isArray(zone.pts) || zone.pts.length < 3) return;
    const swW = zone.sidewalk * W;
    const style = swStyleOf(zone);
    const pts = zone.pts.map(([x, z]) => [x, z]);
    let area2 = 0;
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length];
      area2 += a[0] * b[1] - b[0] * a[1];
    }
    if (area2 < 0) pts.reverse();
    const edgeN = pts.map((a, i) => {
      const b = pts[(i + 1) % pts.length];
      const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1;
      return [dz / l, -dx / l];
    });
    // 둘레 샘플(변 2m 간격 + 볼록 꼭짓점 3분할 둥근 모서리)
    const ring = []; // { p: [wx, wz], n: [nx, nz] }
    for (let i = 0; i < pts.length; i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length];
      const nPrev = edgeN[(i - 1 + pts.length) % pts.length];
      const nCur = edgeN[i];
      const cross = nPrev[0] * nCur[1] - nPrev[1] * nCur[0];
      if (cross > 0.02) {
        let a0 = Math.atan2(nPrev[1], nPrev[0]);
        let a1 = Math.atan2(nCur[1], nCur[0]);
        let da = a1 - a0;
        while (da <= -Math.PI) da += Math.PI * 2;
        while (da > Math.PI) da -= Math.PI * 2;
        const arcSteps = 3;
        for (let s = 0; s < arcSteps; s++) {
          const ang = a0 + (da * s) / arcSteps;
          ring.push({ p: [a[0] * W, a[1] * W], n: [Math.cos(ang), Math.sin(ang)] });
        }
      }
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const steps = Math.max(2, Math.ceil(len / 2.0));
      for (let s = 0; s < steps; s++) {
        const t = s / steps;
        ring.push({ p: [(a[0] + (b[0] - a[0]) * t) * W, (a[1] + (b[1] - a[1]) * t) * W], n: nCur });
      }
    }
    if (ring.length < 3) return;
    const flushRun = (run) => {
      if (run.length < 2) return;
      const inPts = run.map((q) => q.p);
      const outPts = run.map((q) => [q.p[0] + q.n[0] * swW, q.p[1] + q.n[1] * swW]);
      pushStrip(sideStore(stores, style), inPts, outPts, 0);
      pushVerticalQuadStrip(stores.curb, inPts, 0, SIDEWALK_TOP_Y);
      if (swW > inset + lineW) {
        const y0 = run.map((q) => [q.p[0] + q.n[0] * inset, q.p[1] + q.n[1] * inset]);
        const y1 = run.map((q) => [q.p[0] + q.n[0] * (inset + lineW), q.p[1] + q.n[1] * (inset + lineW)]);
        pushStrip(stores.line, y0, y1, 0);
      }
      addPolyPlatform([...inPts, ...outPts.slice().reverse()], SIDEWALK_TOP_Y);
    };
    const blocked = new Array(ring.length).fill(false);
    for (let i = 0; i < ring.length; i++) {
      const q0 = ring[i], q1 = ring[(i + 1) % ring.length];
      const mx = (q0.p[0] + q1.p[0]) * 0.5, mz = (q0.p[1] + q1.p[1]) * 0.5;
      let nx = q0.n[0] + q1.n[0], nz = q0.n[1] + q1.n[1];
      const nl = Math.hypot(nx, nz) || 1;
      nx /= nl; nz /= nl;
      blocked[i] = PROBES.some((f) => pointOnRoad(mx + nx * swW * f, mz + nz * swW * f, null, 0.04, false));
    }
    // 닫힌 고리에서 끊긴 곳부터 시작해 연속된 구간을 깔끔히 한 띠로 묶는다
    let start = blocked.findIndex((b) => b);
    if (start < 0) start = 0;
    let curRun = [];
    for (let k = 0; k < ring.length; k++) {
      const i = (start + k) % ring.length;
      const j = (i + 1) % ring.length;
      if (blocked[i]) {
        flushRun(curRun);
        curRun = [];
      } else {
        if (!curRun.length) curRun.push(ring[i]);
        curRun.push(ring[j]);
      }
    }
    flushRun(curRun);
  });
}

function buildRoadSidewalks() {
  walkBands.length = 0;
  walkDips.length = 0;
  pedPaths.length = 0;
  const stores = { side: {}, line: newRibbonStore(), curb: newRibbonStore(), rail: newRibbonStore(), posts: [] };
  const conns = buildRoadConnections();
  const chains = buildSidewalkChains(conns);
  const chainOf = new Map();
  chains.forEach((members, c) => members.forEach((m) => chainOf.set(m.idx, c)));
  chains.forEach((members) => collectChainSidewalk(members, stores, conns));
  buildSidewalkJoints(conns, chainOf, stores);
  buildSidewalkCorners(stores);
  buildIntersectionZoneSidewalks(stores);
  Object.entries(stores.side).forEach(([style, store]) => {
    if (!store.idx.length) return;
    const mesh = new THREE.Mesh(
      storeToGeometry(store),
      new THREE.MeshStandardMaterial({ map: getSidewalkTexture(style), roughness: 1, side: THREE.DoubleSide })
    );
    mesh.position.y = SIDEWALK_TOP_Y;
    mesh.receiveShadow = true;
    scene.add(mesh);
  });
  if (stores.line.idx.length) {
    const mesh = new THREE.Mesh(storeToGeometry(stores.line), new THREE.MeshBasicMaterial({ color: LANE_YELLOW, side: THREE.DoubleSide }));
    mesh.position.y = SIDEWALK_YELLOW_Y;
    scene.add(mesh);
  }
  if (stores.curb.idx.length) {
    stores.curb.uv.length = 0;
    const mesh = new THREE.Mesh(storeToGeometry(stores.curb), new THREE.MeshStandardMaterial({ color: CURB_COLOR, roughness: 1, side: THREE.DoubleSide }));
    mesh.receiveShadow = true; // 연석은 아주 낮아서 그림자를 드리울 필요가 없다(그림자 계산 절약)
    scene.add(mesh);
  }
  if (stores.rail.idx.length) {
    stores.rail.uv.length = 0;
    const railMat = new THREE.MeshStandardMaterial({ color: RAILING_COLOR, roughness: 0.6, metalness: 0.4, side: THREE.DoubleSide });
    const mesh = new THREE.Mesh(storeToGeometry(stores.rail), railMat);
    mesh.position.y = SIDEWALK_TOP_Y;
    scene.add(mesh);
    if (stores.posts.length) {
      const postGeo = new THREE.BoxGeometry(0.012, RAILING_H, 0.012);
      const posts = new THREE.InstancedMesh(postGeo, railMat, stores.posts.length);
      const dummy = new THREE.Object3D();
      stores.posts.forEach(([x, z], i) => {
        dummy.position.set(x, getTerrainY(x, z) + SIDEWALK_TOP_Y + RAILING_H / 2, z);
        dummy.updateMatrix();
        posts.setMatrixAt(i, dummy.matrix);
      });
      posts.instanceMatrix.needsUpdate = true;
      scene.add(posts);
    }
  }
}

function buildDashInstances(transforms, color) {
  if (!transforms.length) return;
  const dashLen = 3 * WORLD_SCALE;
  const dashGeo = new THREE.PlaneGeometry(0.18 * WORLD_SCALE, dashLen);
  dashGeo.rotateX(-Math.PI / 2);
  const laneMat = new THREE.MeshBasicMaterial({ color, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
  const inst = new THREE.InstancedMesh(dashGeo, laneMat, transforms.length);
  const dummy = new THREE.Object3D();
  transforms.forEach((t, i) => {
    // 앞뒤 끝의 지형 높이 차만큼 기울여서 비탈에서도 점선이 도로에 묻히지 않게
    // (다리 위 점선은 t.y에 상판 높이가 이미 들어 있다 — 지형으로 또 보정하면 강바닥 기울기를 탄다)
    if (t.flat) {
      dummy.position.set(t.x, t.y, t.z);
      dummy.rotation.set(0, t.yaw, 0, "YXZ");
      dummy.updateMatrix();
      inst.setMatrixAt(i, dummy.matrix);
      return;
    }
    const ex = Math.sin(t.yaw) * dashLen / 2, ez = Math.cos(t.yaw) * dashLen / 2;
    const hF = getTerrainY(t.x + ex, t.z + ez), hB = getTerrainY(t.x - ex, t.z - ez), hC = getTerrainY(t.x, t.z);
    dummy.position.set(t.x, t.y + (hF + hB) / 2 - hC, t.z);
    dummy.rotation.set(-Math.atan2(hF - hB, dashLen), t.yaw, 0, "YXZ");
    dummy.updateMatrix();
    inst.setMatrixAt(i, dummy.matrix);
  });
  inst.instanceMatrix.needsUpdate = true;
  scene.add(inst);
}

function buildLaneDashes() {
  buildDashInstances(yellowDashTransforms, LANE_YELLOW);
  buildDashInstances(whiteDashTransforms, LANE_WHITE);
}

// 구간을 따로따로 그리면 꺾이는 지점마다 바깥쪽에 틈이 생겨서 끊겨 보인다 — 같은 지점에서
// 만나는 구간들의 "바깥쪽 모서리"(끝점에서 각 도로 폭의 절반만큼 양옆으로 벌어진 두 점)를
// 전부 모아 컨벡스헐(convex hull)로 감싸는 각진 폴리곤 하나로 이음매를 메운다. 예전엔 그냥
// 둥근 판을 깔았는데, 교차로마다 다 동그랗게 보여서(실제 도로 모양과 안 맞아서) 각 도로의
// 진짜 폭·방향을 따라가는 다각형으로 바꿨다. (곡선 내부는 이미 리본 하나로 매끈하게 이어지니,
// 여기서는 map_editor에서 실제로 서로 다른 구간으로 그린 것들의 진짜 끝점만 본다.)
function roadEndpointCorners(seg, which) {
  const pts = roadPolyline(seg);
  const n = pts.length;
  const point = which === "a" ? pts[0] : pts[n - 1];
  const [tx0, tz0] = which === "a"
    ? [pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]]
    : [pts[n - 1][0] - pts[n - 2][0], pts[n - 1][1] - pts[n - 2][1]];
  const len = Math.hypot(tx0, tz0) || 1;
  const px = -tz0 / len, pz = tx0 / len; // 진행 방향에 수직인 단위벡터
  const half = seg.width / 2;
  return [
    [point[0] + px * half, point[1] + pz * half],
    [point[0] - px * half, point[1] - pz * half],
  ];
}

// Andrew's monotone chain — raw(x,z) 평면에서 컨벡스헐을 구해 점을 둘러싸는 순서로 반환한다.
function convexHull2D(points) {
  const pts = points.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (pts.length < 3) return pts;
  const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lower = [];
  for (const p of pts) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], p) <= 0) lower.pop();
    lower.push(p);
  }
  const upper = [];
  for (let i = pts.length - 1; i >= 0; i--) {
    const p = pts[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], p) <= 0) upper.pop();
    upper.push(p);
  }
  lower.pop();
  upper.pop();
  return lower.concat(upper);
}

function buildJunctionFillers() {
  const endpoints = [];
  ROAD_SEGMENTS.forEach((seg) => {
    if (!seg.nodeA) endpoints.push({ x: seg.a[0], z: seg.a[1], seg, which: "a" });
    if (!seg.nodeB) endpoints.push({ x: seg.b[0], z: seg.b[1], seg, which: "b" });
  });
  const THRESH = 14; // raw 단위(이미지 추출 과정에서 생기는 좌표 오차를 흡수 — 전보다 넉넉하게)
  const used = new Array(endpoints.length).fill(false);
  for (let i = 0; i < endpoints.length; i++) {
    if (used[i]) continue;
    const group = [endpoints[i]];
    used[i] = true;
    for (let j = i + 1; j < endpoints.length; j++) {
      if (used[j]) continue;
      if (Math.hypot(endpoints[i].x - endpoints[j].x, endpoints[i].z - endpoints[j].z) < THRESH) {
        group.push(endpoints[j]);
        used[j] = true;
      }
    }
    if (group.length < 2) continue; // 혼자인 끝점(막다른 길)은 메울 필요 없다
    const cornerPts = group.flatMap((p) => roadEndpointCorners(p.seg, p.which));
    const hull = convexHull2D(cornerPts);
    if (hull.length < 3) continue;
    const positions = [];
    // 모이는 도로가 전부 고가면(고가 위 합류·분기) 메움판도 땅이 아니라 그 끝들의 상판 평균 높이에 띄운다
    const allDeck = group.every((p) => isDeckRoad(p.seg));
    const deckH = allDeck ? group.reduce((acc, p) => acc + deckEndHeights(p.seg)[p.which === "a" ? 0 : 1], 0) / group.length : 0;
    hull.forEach(([x, z]) => positions.push(x * WORLD_SCALE, deckH, z * WORLD_SCALE)); // 높이는 conformToTerrain()이
    const indices = [];
    for (let k = 1; k < hull.length - 1; k++) indices.push(0, k, k + 1);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    // 메움판 자체도 우선순위를 따른다 — 만나는 도로 중 rank가 가장 높은 쪽의 표면·높이를 쓴다.
    const topSeg = group.reduce((best, p) => (roadLook(p.seg).rank > roadLook(best.seg).rank ? p : best)).seg;
    const topLook = roadLook(topSeg);
    if (PAVING_TILE_RAW[topLook.surface]) addPlanarUV(geo, PAVING_TILE_RAW[topLook.surface] * WORLD_SCALE);
    const filler = new THREE.Mesh(geo, roadSurfaceMaterial(topLook.surface));
    filler.position.y = surfaceYFor(topSeg) + 0.0005;
    filler.receiveShadow = true;
    if (allDeck) filler.userData.noConform = true;
    scene.add(filler);
  }
}

// 교차로 구역(INTERSECTION_ZONES) 전체를 매끄러운 하나의 아스팔트 판으로 채운다
function buildIntersectionZones() {
  if (!INTERSECTION_ZONES.length) return;
  const W = WORLD_SCALE;
  const MAX_EDGE = 10 * W;
  const mat = roadSurfaceMaterial("asphalt");
  INTERSECTION_ZONES.forEach((zone) => {
    if (!zone || !Array.isArray(zone.pts) || zone.pts.length < 3) return;
    const contour = zone.pts.map(([x, z]) => new THREE.Vector2(x * W, z * W));
    if (THREE.ShapeUtils.isClockWise(contour)) contour.reverse();
    const tris = THREE.ShapeUtils.triangulateShape(contour, []);
    if (!tris.length) return;
    const pos = [];
    const emit = (ax, az, bx, bz, cx, cz, depth) => {
      const ab = Math.hypot(bx - ax, bz - az);
      const bc = Math.hypot(cx - bx, cz - bz);
      const ca = Math.hypot(ax - cx, az - cz);
      const m = Math.max(ab, bc, ca);
      if (m <= MAX_EDGE || depth >= 4) {
        const cross = (bx - ax) * (cz - az) - (bz - az) * (cx - ax);
        if (cross < 0) pos.push(ax, 0, az, bx, 0, bz, cx, 0, cz);
        else pos.push(ax, 0, az, cx, 0, cz, bx, 0, bz);
        return;
      }
      if (m === ab) { const mx = (ax + bx) * 0.5, mz = (az + bz) * 0.5; emit(ax, az, mx, mz, cx, cz, depth + 1); emit(mx, mz, bx, bz, cx, cz, depth + 1); }
      else if (m === bc) { const mx = (bx + cx) * 0.5, mz = (bz + cz) * 0.5; emit(ax, az, bx, bz, mx, mz, depth + 1); emit(ax, az, mx, mz, cx, cz, depth + 1); }
      else { const mx = (cx + ax) * 0.5, mz = (cz + az) * 0.5; emit(ax, az, bx, bz, mx, mz, depth + 1); emit(mx, mz, bx, bz, cx, cz, depth + 1); }
    };
    tris.forEach(([ia, ib, ic]) => emit(contour[ia].x, contour[ia].y, contour[ib].x, contour[ib].y, contour[ic].x, contour[ic].y, 0));
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    geo.computeVertexNormals();
    if (PAVING_TILE_RAW.asphalt) addPlanarUV(geo, PAVING_TILE_RAW.asphalt * W);
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.y = ROAD_LAYER_BASE_Y + 4 * ROAD_LAYER_STEP + 0.0008;
    mesh.receiveShadow = true;
    scene.add(mesh);
  });
}

// 정지선·횡단보도 줄무늬를 메시 하나로 — 어느 도로 표면보다도 위(가장 높은 rank 위)에 깐다
function buildRoadMarks() {
  const quads = roadMarkings.whiteQuads;
  if (!quads.length) return;
  const positions = [];
  const indices = [];
  quads.forEach((q, k) => {
    q.forEach(([x, z]) => positions.push(x * WORLD_SCALE, 0, z * WORLD_SCALE)); // 높이는 conformToTerrain()이
    const b = k * 4;
    indices.push(b, b + 1, b + 2, b, b + 2, b + 3);
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(positions, 3));
  geo.setIndex(indices);
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, markMaterial({ color: LANE_WHITE, side: THREE.DoubleSide }));
  mesh.position.y = ROAD_LAYER_BASE_Y + 4 * ROAD_LAYER_STEP + 0.003 + MARK_LIFT;
  scene.add(mesh);
}

function buildRoads() {
  yellowDashTransforms = [];
  whiteDashTransforms = [];
  schoolDecals = [];
  roadMarkings = computeRoadMarkings(ROAD_SEGMENTS, CROSSWALKS, INTERSECTION_ZONES);
  deckRailPosts = [];
  buildRoadSidewalks(); // (다리 보도 행인 길은 buildRoadRibbon이 pedPaths에 더하므로 보도를 먼저 만든다 — 여기서 pedPaths를 비운다)
  ROAD_SEGMENTS.forEach(buildRoadRibbon);
  buildPalaceVisitorPaths(); // 궁궐 마당을 가로지르는 관람객 길(보도를 비운 뒤라 여기서 더한다)
  buildDeckRailPosts();
  buildLaneDashes();
  buildJunctionFillers();
  buildIntersectionZones();
  buildRoadMarks();
  buildSchoolDecals();
  buildTrafficSignals();
}

// ── 가로등: 도로를 따라 일정 간격으로 세운다 ──
// 장식용 인스턴스라(걷기 로직과 무관) 폴리라인을 누적 거리로 훑으며 자리를 찍는 건 차선
// 점선과 같은 패턴이다. 도로의 어느 쪽(좌/우)에 세울지는 새로고침마다 바뀌면 이상해서,
// 구간 좌표로 만든 간단한 해시로 도로마다 고정된 쪽을 고른다.
// (주차된 차도 같은 방식으로 만들어 봤는데 그래픽 과부하가 느껴진다고 해서 뺐다.)
const STREETLIGHT_SPACING = 20 * WORLD_SCALE;
const STREETLIGHT_MARGIN = 4 * WORLD_SCALE;
const STREETLIGHT_POLE_HEIGHT = 5 * WORLD_SCALE;
const STREETLIGHT_OFFSET_GAP = 0.8 * WORLD_SCALE; // 도로 가장자리에서 바깥으로 더 띄우는 여유

function hashSeed(...parts) {
  let h = 0;
  const s = parts.join(",");
  for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
  return h;
}

function polylineLength(pts) {
  let total = 0;
  for (let i = 0; i < pts.length - 1; i++) total += Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]);
  return total;
}

// 폴리라인(pts, 이미 WORLD_SCALE 적용됨)을 따라 누적 거리 dist만큼 간 지점과 그 자리의
// 진행방향(단위벡터)을 돌려준다.
function pointAlongPolyline(pts, dist) {
  let remain = dist;
  for (let i = 0; i < pts.length - 1; i++) {
    const [x1, z1] = pts[i];
    const [x2, z2] = pts[i + 1];
    const dx = x2 - x1, dz = z2 - z1;
    const len = Math.hypot(dx, dz) || 1e-6;
    if (remain <= len || i === pts.length - 2) {
      const t = Math.max(0, Math.min(1, remain / len));
      return { x: x1 + dx * t, z: z1 + dz * t, dirX: dx / len, dirZ: dz / len };
    }
    remain -= len;
  }
  const [x, z] = pts[pts.length - 1];
  return { x, z, dirX: 1, dirZ: 0 };
}

let streetlightTransforms = []; // { x, z, yaw }

function placeRoadsideProps(seg, segIndex) {
  if (isDeckRoad(seg)) { placeDeckLamps(seg); return; } // 다리·고가는 상판 위 양쪽 가장자리에
  const gaps = roadMarkings.gaps[segIndex] || []; // 교차로 안쪽(차선을 비운 구간)에는 가로등도 세우지 않는다
  const pts = roadPolyline(seg).map(([x, z]) => [x * WORLD_SCALE, z * WORLD_SCALE]);
  const total = polylineLength(pts);
  if (total < 1e-3) return;
  const roadW = seg.width * WORLD_SCALE;

  const lightSide = hashSeed(seg.a[0], seg.a[1], seg.b[0], seg.b[1], "light") % 2 === 0 ? 1 : -1;
  for (let d = STREETLIGHT_MARGIN; d <= total - STREETLIGHT_MARGIN; d += STREETLIGHT_SPACING) {
    const dRaw = d / WORLD_SCALE;
    if (gaps.some(([g0, g1]) => dRaw > g0 && dRaw < g1)) continue;
    const { x, z, dirX, dirZ } = pointAlongPolyline(pts, d);
    const px = -dirZ, pz = dirX;
    const offset = roadW / 2 + STREETLIGHT_OFFSET_GAP;
    streetlightTransforms.push({ x: x + px * offset * lightSide, z: z + pz * offset * lightSide, yaw: Math.atan2(dirX, dirZ) });
  }
}

function placeDeckLamps(seg) {
  const rawPts = roadPolyline(seg);
  let L = 0;
  for (let i = 1; i < rawPts.length; i++) L += Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]);
  if (L < 10) return;
  const deck = bridgeDeckYFn(seg, L);
  const pts = rawPts.map(([x, z]) => [x * WORLD_SCALE, z * WORLD_SCALE]);
  const off = (deckHalfWidth(seg) - 0.35) * WORLD_SCALE;
  const lift = (seg.sidewalk ? DECK_CURB_RAW : 0) * WORLD_SCALE + surfaceYFor(seg);
  const SP = 32; // raw m — 양쪽에 엇갈려서
  for (let d = SP / 2, k = 0; d < L - 4; d += SP / 2, k++) {
    const { x, z, dirX, dirZ } = pointAlongPolyline(pts, d * WORLD_SCALE);
    const side = k % 2 ? 1 : -1;
    streetlightTransforms.push({ x: x - dirZ * off * side, z: z + dirX * off * side, yaw: Math.atan2(dirX, dirZ), y: deck(d) + lift });
  }
}
function buildStreetlights() {
  if (!streetlightTransforms.length) return;
  const poleGeo = new THREE.CylinderGeometry(0.06 * WORLD_SCALE, 0.08 * WORLD_SCALE, STREETLIGHT_POLE_HEIGHT, 6);
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x33363c });
  const poleInst = new THREE.InstancedMesh(poleGeo, poleMat, streetlightTransforms.length);
  const headGeo = new THREE.IcosahedronGeometry(0.28 * WORLD_SCALE, 0); // 구(80각형) 대신 20면체 — 가로등 수천 개라 삼각형이 크게 준다
  const headMat = new THREE.MeshBasicMaterial({ color: 0xfff1c2 }); // 조명 없이도 켜진 것처럼 보이게 unlit 재질
  const headInst = new THREE.InstancedMesh(headGeo, headMat, streetlightTransforms.length);
  const dummy = new THREE.Object3D();
  streetlightTransforms.forEach((t, i) => {
    const gy = t.y ?? getTerrainY(t.x, t.z); // 실제 지형 높이(없으면 0) — 다리 위 가로등은 상판 높이
    dummy.position.set(t.x, gy + STREETLIGHT_POLE_HEIGHT / 2, t.z); // 기둥 밑동이 땅에 닿도록
    dummy.rotation.set(0, t.yaw, 0);
    dummy.updateMatrix();
    poleInst.setMatrixAt(i, dummy.matrix);
    dummy.position.y = gy + STREETLIGHT_POLE_HEIGHT + 0.15 * WORLD_SCALE; // 기둥 꼭대기 위에 등 얹기
    dummy.updateMatrix();
    headInst.setMatrixAt(i, dummy.matrix);
  });
  poleInst.instanceMatrix.needsUpdate = true;
  headInst.instanceMatrix.needsUpdate = true;
  poleInst.castShadow = true;
  scene.add(poleInst, headInst);
}

function buildRoadsideProps() {
  streetlightTransforms = [];
  ROAD_SEGMENTS.forEach(placeRoadsideProps);
  buildStreetlights();
}

// 금호파크힐스 동들은 대부분 실제 3D 모델(loadPlaceModel)을 쓰지만, 모델이 없는 동(예: 117동)은
// 이 스타일화 매싱으로 대신한다 — 동 번호 짝/홀수로 두 템플릿을 번갈아 적용해 타워 여러 개를
// 높이 다르게 붙이고 저층부는 어둡게, 상층부는 주황/베이지 투톤으로 나눠서 단지 느낌을 흉내낸다.
function addTowerBox(px, pz, offX, offZ, w, d, h, color, parent = scene) {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color }));
  mesh.position.set(px + offX, h / 2, pz + offZ);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  return mesh;
}

// parent를 넘기면(모델이 있는 동의 임시 매싱용) scene에 바로 넣지 않고 그 그룹에 담아서
// 나중에 실제 glb가 로드되면 그룹째로 숨길 수 있게 한다.
function buildApartmentCluster(place, px, pz, floors, parent = scene) {
  const baseH = Math.max(0.6, Math.min(floors, 6) * 3 * WORLD_SCALE);
  const BASE_COLOR = 0x3a3a40;
  addTowerBox(px, pz, 0, 0, 20 * WORLD_SCALE, 12 * WORLD_SCALE, baseH, BASE_COLOR, parent);

  const useTemplateA = place.home || place.id % 2 === 1;
  let topHeight;
  if (useTemplateA) {
    // 113동 스타일: 메인 타워(정면 색) + 뒤쪽 보조 타워(크림) + 더 높은 첨탑(연회색)
    const mainColor = place.home ? 0xff6fa0 : 0xd98a4a;
    const mainH = Math.max(baseH + 0.3 * WORLD_SCALE, floors * 3 * WORLD_SCALE);
    const sideH = Math.max(baseH + 0.3 * WORLD_SCALE, floors * 2.4 * WORLD_SCALE);
    const spireH = Math.max(baseH + 0.3 * WORLD_SCALE, floors * 3.3 * WORLD_SCALE);
    addTowerBox(px, pz, -4 * WORLD_SCALE, -1 * WORLD_SCALE, 9 * WORLD_SCALE, 9 * WORLD_SCALE, mainH, mainColor, parent);
    addTowerBox(px, pz, 3 * WORLD_SCALE, 2 * WORLD_SCALE, 8 * WORLD_SCALE, 7 * WORLD_SCALE, sideH, 0xe8e2d0, parent);
    addTowerBox(px, pz, 6 * WORLD_SCALE, -3 * WORLD_SCALE, 5 * WORLD_SCALE, 5 * WORLD_SCALE, spireH, 0xcfd0d2, parent);
    topHeight = Math.max(mainH, sideH, spireH);
  } else {
    // 106동 스타일: 비슷한 높이의 타워 3개를 나란히(주황-크림-주황)
    const h1 = Math.max(baseH + 0.3 * WORLD_SCALE, floors * 2.9 * WORLD_SCALE);
    const h2 = Math.max(baseH + 0.3 * WORLD_SCALE, floors * 2.6 * WORLD_SCALE);
    const h3 = Math.max(baseH + 0.3 * WORLD_SCALE, floors * 3 * WORLD_SCALE);
    addTowerBox(px, pz, -6 * WORLD_SCALE, 0, 7 * WORLD_SCALE, 9 * WORLD_SCALE, h1, 0xd98a4a, parent);
    addTowerBox(px, pz, 0, 0, 7 * WORLD_SCALE, 9 * WORLD_SCALE, h2, 0xe8e2d0, parent);
    addTowerBox(px, pz, 6 * WORLD_SCALE, 0, 7 * WORLD_SCALE, 9 * WORLD_SCALE, h3, 0xd98a4a, parent);
    topHeight = Math.max(h1, h2, h3);
  }
  return topHeight;
}

// 동네가 넓어지면서(행당한진타운·행당대림아파트 등) glb를 전부 한꺼번에 불러오면 버벅여서, 실제
// 모델은 캐릭터가 MODEL_LOAD_RANGE(300m) 안에 들어왔을 때만 불러오고, MODEL_UNLOAD_RANGE 밖으로
// 나가면 다시 지워서 메모리를 돌려준다. 두 거리 사이에 여유를 둔 건 경계에서 왔다 갔다 할 때마다
// 불러오고 지우기를 반복하지 않게 하는 히스테리시스다. 로딩 전/지워진 동안은 건물이 아예 안 보이면
// 어색하니, 모델 없는 동과 같은 임시 매싱(placeholder)을 세워 두고 모델이 뜨면 숨긴다.
function modelLoadRangeFor(id) {
  return visibleRangeFor(id);
}
function modelUnloadRangeFor(id) {
  return modelLoadRangeFor(id) * 1.3;
}
// ══ 성능: 씬 순회 비용 줄이기 ═══════════════════════════════════════════════
// 2026-12-15 측정 — 프레임의 95%가 자바스크립트였고 그중 renderer.render()가 78%(28.3ms)였다.
// 삼각형(310만)·해상도는 병목이 아니었다(해상도 절반으로 줄여도 FPS 그대로, 지형 78만 삼각형을
// 지워도 +8%). 비용은 "씬 객체 8,244개를 매 프레임 순회·컬링"하는 데서 났다.
// 그래서 그리는 양이 아니라 "훑는 객체 수"를 줄인다.
// ════════════════════════════════════════════════════════════════════════════

// ── ① 그림자는 로이 주변만 ──
// 그림자 카메라는 로이 둘레 SHADOW_HALF만 덮는데 캐스터가 3,155개라, 그림자 패스가 매 프레임
// 그 전부를 컬링 검사했다. 범위 밖 정적 메시는 캐스터에서 빼 둔다(측정: 렌더 28.3 → 23.1ms).
const _shadowPos = new THREE.Vector3();
const shadowCands = []; // { m, x, z } — 정적 메시는 안 움직이니 자리를 한 번만 적어 둔다
let shadowCandIdx = 0;
let shadowCandsDirty = true; // 건물이 새로 붙거나 치워지면 다시 모은다
let shadowDirtyTimer = 0;
const SHADOW_SLICE = 400; // 한 프레임에 이만큼만 확인한다(한꺼번에 훑으면 뚝 끊긴다)
function markShadowCandidatesDirty() { shadowCandsDirty = true; }
function refreshShadowCandidates() {
  shadowCands.length = 0;
  scene.traverse((o) => {
    if (!o.isMesh) return;
    // 원래 캐스터였는지 한 번 적어 둔다 — 캐스터가 아니던 것을 켜 버리면 안 된다
    if (o.userData.nbCast0 === undefined) o.userData.nbCast0 = !!o.castShadow;
    if (!o.userData.nbCast0) return;
    // 사람은 늘 그림자를 지고, 인스턴스 묶음은 묶음 원점이 멀어도 조각은 가까울 수 있어 건드리지 않는다
    if (o.isSkinnedMesh || o.isInstancedMesh) { o.castShadow = true; return; }
    o.getWorldPosition(_shadowPos);
    shadowCands.push({ m: o, x: _shadowPos.x, z: _shadowPos.z });
  });
  shadowCandIdx = 0;
}
function updateShadowCasterRange(dt) {
  if (!character || !scene) return;
  shadowDirtyTimer += dt;
  if (shadowCandsDirty && shadowDirtyTimer >= 1) { // 몰아서 한 번만 다시 모은다
    shadowDirtyTimer = 0;
    shadowCandsDirty = false;
    refreshShadowCandidates();
  }
  if (!shadowCands.length) return;
  const cx = character.position.x, cz = character.position.z;
  const R = SHADOW_HALF * 1.5; // 그림자 카메라 범위보다 조금 넉넉하게
  const n = Math.min(SHADOW_SLICE, shadowCands.length);
  for (let i = 0; i < n; i++) {
    const c = shadowCands[shadowCandIdx];
    shadowCandIdx = (shadowCandIdx + 1) % shadowCands.length;
    if (!c.m.parent) continue; // 치워진 모델
    const want = Math.abs(c.x - cx) < R && Math.abs(c.z - cz) < R;
    if (c.m.castShadow !== want) c.m.castShadow = want;
  }
}

// ── ④ 화면 밖 건물은 그룹째 끈다 ──
// three.js는 visible=false인 가지를 순회조차 하지 않는다. 건물 하나에 메시가 수십 개라
// 그룹 하나를 끄면 그 안쪽 행렬·컬링 계산이 통째로 사라진다(측정: 렌더 28.8 → 20.2ms).
// 끄지 않는 경우: ⓐ 로이 가까이(안전장치) ⓑ 카메라에 보임 ⓒ 해 그림자 카메라에 들어감
//   — ⓒ가 없으면 화면 뒤 건물이 드리우던 그림자가 사라진다(그림자 카메라는 빛 방향으로 길다).
const CULL_ALWAYS_ON_R = 60; // 로이에게서 이 거리(월드) 안쪽 건물은 따지지 않고 켜 둔다
const _cullFrustum = new THREE.Frustum();
const _cullMatrix = new THREE.Matrix4();
const _sunFrustum = new THREE.Frustum();
const _sunMatrix = new THREE.Matrix4();
function updatePlaceGroupCulling() {
  if (!camera || !character) return;
  _cullMatrix.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
  _cullFrustum.setFromProjectionMatrix(_cullMatrix);
  let sunOk = false;
  if (sunLight?.shadow?.camera) {
    const sc = sunLight.shadow.camera;
    sc.updateMatrixWorld();
    _sunMatrix.multiplyMatrices(sc.projectionMatrix, sc.matrixWorldInverse);
    _sunFrustum.setFromProjectionMatrix(_sunMatrix);
    sunOk = true;
  }
  const cx = character.position.x, cz = character.position.z;
  const shadowR = SHADOW_HALF * 1.5;
  for (const entry of modelStreamEntries) {
    const g = entry.group;
    if (!g) continue;
    if (entry.inRange === false) { g.visible = false; continue; }
    // 테두리 구는 건물 좌표에서 바로 만든다 — Box3.setFromObject는 그룹 전체를 훑어서
    // 매 프레임 쓰기엔 너무 비싸다(그렇게 했다가 오히려 FPS가 반 토막 났다).
    // 반지름은 넉넉하게. 크게 잡으면 덜 걸러질 뿐 화면이 잘못되지는 않는다.
    let s = entry._cullSphere;
    if (!s) {
      const p = entry.place || {};
      const spanRaw = Math.max(Number(p.w) || 0, Number(p.d) || 0, (Number(p.floors) || 1) * 3.6, 40) * 1.8;
      const r0 = spanRaw * WORLD_SCALE;
      const y0 = groundHeightAt(entry.px, entry.pz) + r0 * 0.5; // 땅 높이는 한 번만(건물은 안 움직인다)
      s = entry._cullSphere = new THREE.Sphere(new THREE.Vector3(entry.px, y0, entry.pz), r0);
    }
    const dx = entry.px - cx, dz = entry.pz - cz;
    if (dx * dx + dz * dz < CULL_ALWAYS_ON_R * CULL_ALWAYS_ON_R) { g.visible = true; continue; }
    const nearShadow = Math.abs(dx) < shadowR && Math.abs(dz) < shadowR;
    g.visible = nearShadow || _cullFrustum.intersectsSphere(s) || (sunOk && _sunFrustum.intersectsSphere(s));
  }
}

const MODEL_STREAM_CHECK_INTERVAL = 0.4; // 매 프레임 전부 검사하면 낭비라 이 간격으로만 확인한다
const modelStreamEntries = []; // buildPlaces가 model이 있는 장소마다 하나씩 채운다
const placeVisibilityEntries = []; // model이 없는 장소(플레이스홀더만 있는 건물)의 group 목록

// ── 캐릭터 지면 높이(단차) ──
// buildPlaces가 장소마다 하나씩 채운다. 건물은 캐릭터가 그냥 뚫고 지나다닐 수 있고,
// 단차가 있는 곳(place.y가 있는 곳)만 그 건물을 둘러싼 더 넓은 발판(스커트 영역, 실제로
// 그려지는 벽 크기와 맞춤)을 캐릭터가 올라서서 걸어 다닐 수 있는 높은 지면으로 쓴다
// (groundPlatforms). 도로는 전부 평평(y=0)해서 따로 다룰 게 없다.
const groundPlatforms = [];
// 금호파크힐스 101~116동(+우리집)은 실제 .glb 모델의 바운딩박스를 재서 얻은 진짜 가로·세로
// (raw 미터, PLACES의 x·z와 같은 단위)를 알고 있어서, 충돌 판정은 TYPE_STYLE의 뭉뚱그린
// 22×13 대신 이 실측값을 쓴다 — 다른 건물은 아직 실측이 없어 TYPE_STYLE 크기로 대신한다.
// 2026-11-21 밤: 모델을 새로 바꾸면서 크기가 많이 달라져 다시 쟀다. 7(102·106·107·108
// 커뮤니티동)은 모델 전체가 아주 넓은 공용 마당까지 포함하고 있어서, 실제로 막아야 할 건물
// 덩어리만 대충 감싸는 값(160×90)을 따로 어림잡아 넣었다 — 공용 마당까지 다 막으면 오히려
// 지나다닐 수 있어야 할 자리까지 막힌다.
const BUILDING_FOOTPRINT_OVERRIDE = {
  0: [18, 29], 1: [18.3, 29], 3: [42, 49], 4: [136, 113], 5: [64.25, 42.15],
  7: [254, 158], 9: [12.6, 11.15], 10: [16.6, 11.15], 11: [16, 11.6], 12: [18.3, 29],
  14: [14.9, 23.8], 15: [15.2, 11], 16: [10.2, 8.3],
};
// loadPlaceModelInto는 기본적으로 모델의 가장 낮은 점(box.min.y)을 "바닥"으로 보고 그만큼
// 들어올리는데, 66(금북초)은 모델 안에 계단 밑·배수구처럼 본 바닥(y=0, 정점 대부분이 몰린
// 지점으로 확인함)보다 1m 더 낮은 작은 부분이 있어서 그 점이 최소값으로 잡혀 건물 전체가
// 1m 위로 들려 올라갔다 — 캐릭터가 허리까지 파묻혀 보이는 원인이었다(2026-11-22). 이렇게
// box.min.y가 진짜 바닥이 아닌 모델은 여기 id별로 "진짜 바닥 높이"를 직접 넣어 덮어쓴다.
const MODEL_FLOOR_OVERRIDE = { 66: 0 };
// 모델 자체에 바닥 도로 텍스처가 포함된 건물(금파힐정문·후문)은 그 텍스처가 바닥(procedural
// 도로 — surfaceYFor로 0.005~0.0135 사이에 쌓임) 바로 위에 겹쳐서 깜빡거리는(z-fighting)
// 일이 없게, 그 범위보다 확실히 위로 살짝 띄운다(건물 자체가 떠 보일 만큼 크진 않은 값).
// 여기 없는 나머지 모든 건물은 반대로 DEFAULT_MODEL_Y_LIFT만큼 아래로 내려서(바닥보다
// 살짝 지하로) 도로가 항상 그 위에 또렷하게 이기도록 한다 — y=0 하나로 딱 붙여두면 세계
// 좌표가 커질수록(이 동네는 x·z가 수백 단위까지 간다) float32 정밀도 때문에 그 둘 사이
// 간격이 흐려질 수 있어서, 양쪽에서 여유를 벌려 둔다.
// 2026-11-24: 이제 "보도 높이(SIDEWALK_TOP_Y)"가 기본 지면이고 도로가 그보다 낮다 — 그래서 건물은
// group째로 보도 높이까지 올리고(아래 buildPlaces의 baseLift), 모델은 그 안에서 아주 살짝만 내려
// 보도 윗면과 딱 겹쳐 깜빡이지 않게 한다. 금파힐정문·후문은 모델 안에 도로 바닥이 있어서 도로 높이 그대로.
const DEFAULT_MODEL_Y_LIFT = -0.002;
const MODEL_Y_LIFT_OVERRIDE = { 201: 0.02, 202: 0.02 };
const ROAD_LEVEL_PLACE_IDS = new Set([201, 202]); // 보도 높이로 올리지 않는 건물(도로에 놓인 문주)
function worldToLocalXZ(x, z, cx, cz, cos, sin) {
  const dx = x - cx;
  const dz = z - cz;
  return [dx * cos - dz * sin, dx * sin + dz * cos];
}
function insideRect(x, z, cx, cz, cos, sin, halfW, halfD) {
  const [lx, lz] = worldToLocalXZ(x, z, cx, cz, cos, sin);
  return Math.abs(lx) <= halfW && Math.abs(lz) <= halfD;
}
// 캐릭터가 서 있는 자리의 지면 높이 — 단차가 있는 건물의 발판 위면 그 높이, 아니면 기본(0)
// 다각형 발판(교차로 모서리 보도, 건물 바닥 외곽) — 겉 사각형(bbox)을 같이 둬서 멀리 있는 건 바로 건너뛴다
function addPolyPlatform(poly, y, fn = null) {
  const xs = poly.map((q) => q[0]), zs = poly.map((q) => q[1]);
  groundPlatforms.push({ poly, y, fn, minx: Math.min(...xs), maxx: Math.max(...xs), minz: Math.min(...zs), maxz: Math.max(...zs) });
}
// ── 금호파크힐스 보행 가능 표면(각 동 출입구 앞 1층 바닥·커뮤니티 3층 데크·단지 도로·101/117동 1층 데크) 높이 색인 ──
// 모델이 로드될 때 한 번만 위를 향한 바닥·데크·도로·경사로 삼각형들을 2D 격자에 등록해 두어,
// groundHeightAt(x, z)가 별도 지형(GameMap/TERRAIN_SHAPES)이나 1층 밑 지하가 아닌
// 실제 각 동 1층 출입구 바닥 및 커뮤니티 3층 데크 위의 정확한 높이를 O(1)로 돌려준다.
const parkHillsWalkIndices = new Map(); // model -> { tris, minX, maxX, minZ, maxZ, cellSize, cells }
const PARKHILLS_WALK_1F_RE = /^(?:Walk_1F_Building|Walk_1F_Basement|Walkway_1F_(?:Base)?Deck|Walkway_NE_CircularPath|Garden_(?:109|110|111|NE_|NW_)|Basement_B1B2_|Podium_CantileveredUpperDeck|Shop105_RoofTerrace|NorthShop_RoofTerrace|Merged_Play_EPDMFloor|Merged_Land_Lawns)/i;
const PARKHILLS_RAMP_NODE_RE = /^(?:Walk_Promenade_Ramp|Promenade_Main_L_Path|Smooth_Ground_Transition_Aprons|SmoothSlope_|SmoothApron_)/i;
const PARKHILLS_WALK_BASE_RE = /^(?:ParkHills_Walkable_Surface|Walk_Upper_Deck|Walk_Lower_Deck|Walk_Roads|Walk_EastPortal_Driveway|Lower_Deck_TopSurface|Upper_Deck_TopSurface|NW_Community_RoofGarden|RoundPark_StripedFloor|Internal_Roads_And_Walkways|EastPortal2_SlopedDriveway)$/i;

function tagParkHillsBuildingWalkMeshes(model) {
  model.traverse((o) => {
    if (!o.isMesh || !o.geometry?.attributes?.position) return;
    let p = o;
    while (p && p !== model) {
      const nm = p.name || "";
      if (PARKHILLS_WALK_1F_RE.test(nm)) {
        o.userData._nbWalkPrio = 3;
        return;
      }
      p = p.parent;
    }
  });
}

function buildParkHillsWalkIndex(model) {
  model.updateMatrixWorld(true);
  const tris = []; // [ax,ay,az, bx,by,bz, cx,cy,cz, prio]
  const vA = new THREE.Vector3(), vB = new THREE.Vector3(), vC = new THREE.Vector3();
  const e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), nrm = new THREE.Vector3();
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;

  const visit = (node, inheritedPrio) => {
    if (!node.visible) return;
    const nm = node.name || "";
    let prio = inheritedPrio;
    if (node.userData?._nbWalkPrio) prio = Math.max(prio, node.userData._nbWalkPrio);
    if (PARKHILLS_WALK_1F_RE.test(nm)) prio = Math.max(prio, 3);
    else if (PARKHILLS_RAMP_NODE_RE.test(nm)) prio = Math.max(prio, 2);
    else if (PARKHILLS_WALK_BASE_RE.test(nm)) prio = Math.max(prio, 1);

    if (prio > 0 && node.isMesh && node.geometry?.attributes?.position) {
      const geo = node.geometry;
      const pos = geo.attributes.position;
      const idx = geo.index;
      const wm = node.matrixWorld;
      const cnt = idx ? idx.count : pos.count;
      // 닫힌 박스/지하 구조물(예: Walk_1F_Basement)은 위를 향한 윗면(nrm.y > 0)만 쓰고 바닥 밑면(-10m)은 버린다.
      // 단면 평판(예: Walk_Roads, Walk_Promenade_Ramp)처럼 nrm.y < 0만 있는 메쉬만 예외로 허용한다.
      const upTris = [];
      const downTris = [];
      for (let i = 0; i < cnt; i += 3) {
        const ia = idx ? idx.getX(i) : i;
        const ib = idx ? idx.getX(i + 1) : i + 1;
        const ic = idx ? idx.getX(i + 2) : i + 2;
        vA.fromBufferAttribute(pos, ia).applyMatrix4(wm);
        vB.fromBufferAttribute(pos, ib).applyMatrix4(wm);
        vC.fromBufferAttribute(pos, ic).applyMatrix4(wm);
        e1.subVectors(vB, vA);
        e2.subVectors(vC, vA);
        nrm.crossVectors(e1, e2);
        const len = nrm.length();
        if (len < 1e-8 || Math.abs(nrm.y) / len < 0.7) continue; // 수직 옹벽·난간 제외
        const dst = nrm.y > 0 ? upTris : downTris;
        dst.push(vA.x, vA.y, vA.z, vB.x, vB.y, vB.z, vC.x, vC.y, vC.z, prio);
      }
      const chosen = upTris.length > 0 ? upTris : downTris;
      for (let i = 0; i < chosen.length; i += 10) {
        tris.push(
          chosen[i], chosen[i + 1], chosen[i + 2],
          chosen[i + 3], chosen[i + 4], chosen[i + 5],
          chosen[i + 6], chosen[i + 7], chosen[i + 8],
          chosen[i + 9]
        );
        minX = Math.min(minX, chosen[i], chosen[i + 3], chosen[i + 6]);
        maxX = Math.max(maxX, chosen[i], chosen[i + 3], chosen[i + 6]);
        minZ = Math.min(minZ, chosen[i + 2], chosen[i + 5], chosen[i + 8]);
        maxZ = Math.max(maxZ, chosen[i + 2], chosen[i + 5], chosen[i + 8]);
      }
    }
    for (const ch of node.children) visit(ch, prio);
  };
  visit(model, 0);
  if (!tris.length) { parkHillsWalkIndices.delete(model); return; }

  const triCount = tris.length / 10;
  const cellSize = 4.0 * WORLD_SCALE;
  const cells = new Map();
  for (let t = 0; t < triCount; t++) {
    const o = t * 10;
    const tx0 = Math.min(tris[o], tris[o + 3], tris[o + 6]);
    const tx1 = Math.max(tris[o], tris[o + 3], tris[o + 6]);
    const tz0 = Math.min(tris[o + 2], tris[o + 5], tris[o + 8]);
    const tz1 = Math.max(tris[o + 2], tris[o + 5], tris[o + 8]);
    const cx0 = Math.floor((tx0 - minX) / cellSize), cx1 = Math.floor((tx1 - minX) / cellSize);
    const cz0 = Math.floor((tz0 - minZ) / cellSize), cz1 = Math.floor((tz1 - minZ) / cellSize);
    for (let cx = cx0; cx <= cx1; cx++) {
      for (let cz = cz0; cz <= cz1; cz++) {
        const key = cx * 100000 + cz;
        let list = cells.get(key);
        if (!list) cells.set(key, (list = []));
        list.push(o);
      }
    }
  }

  parkHillsWalkIndices.set(model, { tris: new Float64Array(tris), minX, maxX, minZ, maxZ, cellSize, cells });
  console.info(`[금파힐] 1층/3층 보행 표면 색인 생성: 삼각형 ${triCount}개 (등록 모델 ${parkHillsWalkIndices.size}개)`);
}

function parkHillsWalkHeightAt(x, z) {
  if (!parkHillsWalkIndices.size) return null;
  let bestPrio = -1;
  let bestY = -Infinity;
  for (const idx of parkHillsWalkIndices.values()) {
    if (x < idx.minX || x > idx.maxX || z < idx.minZ || z > idx.maxZ) continue;
    const cx = Math.floor((x - idx.minX) / idx.cellSize);
    const cz = Math.floor((z - idx.minZ) / idx.cellSize);
    const list = idx.cells.get(cx * 100000 + cz);
    if (!list) continue;
    const T = idx.tris;
    for (let i = 0; i < list.length; i++) {
      const o = list[i];
      const ax = T[o], ay = T[o + 1], az = T[o + 2];
      const bx = T[o + 3], by = T[o + 4], bz = T[o + 5];
      const cx2 = T[o + 6], cy = T[o + 7], cz2 = T[o + 8];
      const v0x = bx - ax, v0z = bz - az, v1x = cx2 - ax, v1z = cz2 - az, v2x = x - ax, v2z = z - az;
      const den = v0x * v1z - v1x * v0z;
      if (Math.abs(den) < 1e-10) continue;
      const vv = (v2x * v1z - v1x * v2z) / den;
      const ww = (v0x * v2z - v2x * v0z) / den;
      const uu = 1 - vv - ww;
      if (uu < -1e-4 || vv < -1e-4 || ww < -1e-4) continue;
      const y = ay * uu + by * vv + cy * ww;
      const prio = T[o + 9];
      const higherLevel = bestPrio >= 0 && y > bestY + 2.5 * WORLD_SCALE;
      const lowerLevel = bestPrio >= 0 && bestY > y + 2.5 * WORLD_SCALE;
      if (bestPrio < 0 || higherLevel || (!lowerLevel && (prio > bestPrio || (prio === bestPrio && y > bestY)))) {
        bestPrio = prio;
        bestY = y;
      }
    }
  }
  return bestPrio >= 0 ? bestY : null;
}

// 지형 메시(GameMap.glb) 눌림용: 해당 (x, z)에 겹치는 금파힐 GLB 보행면 중 가장 낮은 높이를 돌려준다.
function parkHillsMinWalkYAt(x, z) {
  if (!parkHillsWalkIndices.size) return null;
  let minY = Infinity;
  for (const idx of parkHillsWalkIndices.values()) {
    if (x < idx.minX || x > idx.maxX || z < idx.minZ || z > idx.maxZ) continue;
    const cx = Math.floor((x - idx.minX) / idx.cellSize);
    const cz = Math.floor((z - idx.minZ) / idx.cellSize);
    const list = idx.cells.get(cx * 100000 + cz);
    if (!list) continue;
    const T = idx.tris;
    for (let i = 0; i < list.length; i++) {
      const o = list[i];
      const ax = T[o], ay = T[o + 1], az = T[o + 2];
      const bx = T[o + 3], by = T[o + 4], bz = T[o + 5];
      const cx2 = T[o + 6], cy = T[o + 7], cz2 = T[o + 8];
      const v0x = bx - ax, v0z = bz - az, v1x = cx2 - ax, v1z = cz2 - az, v2x = x - ax, v2z = z - az;
      const den = v0x * v1z - v1x * v0z;
      if (Math.abs(den) < 1e-10) continue;
      const vv = (v2x * v1z - v1x * v2z) / den;
      const ww = (v0x * v2z - v2x * v0z) / den;
      const uu = 1 - vv - ww;
      if (uu < -1e-4 || vv < -1e-4 || ww < -1e-4) continue;
      const y = ay * uu + by * vv + cy * ww;
      if (y < minY) minY = y;
    }
  }
  return minY < Infinity ? minY : null;
}

// ── 금파힐 지형 눌림 마스크 + 회색 옹벽 하단 지형 밀착 + 동측 주차장(출입구 2) 진입로 정합 ──
// 1) 금파힐 외곽 단차는 초록 지형 경사(skirt)를 세우지 않고 실제 지형 높이를 유지해
//    3D 모델링된 회색 콘크리트 옹벽만 그대로 보이게 한다.
// 2) 내부 눌림(suppressY)은 실제 지형 높이(rawTerrainY) 이하로만 적용해 외벽 밖으로 지형이
//    솟아오르거나 옹벽 앞을 덮지 않게 하고, 중앙 커뮤니티 외벽·지하주차장 터널 내부 돌출은 차단한다.
// 3) 동측 113~114동 지하주차장 입구(출입구 2)는 대로에서 Walk_EastPortal_Driveway 외곽 경계까지
//    부드러운 경사와 밀착 아스팔트·보도로 이어 도로 뒤틀림·단차·횡단보도 침범을 제거한다.
let parkHillsTerrainMask = null;
let parkHillsEastPortal = null;
let parkHillsBackGate = null;
let parkHillsFrontGate = null;

// 북동측(114~115동 외곽 등) 회색 옹벽 하단이 NGII 지형보다 위에 떠 있는 구간만
// 옹벽 밑 꼭짓점을 실제 지형 2m 아래까지 자연스럽게 연장해 틈새를 없앤다(동측 주차장 터널 개구부 제외).
function extendParkHillsRetainingWallsToTerrain(model) {
  if (!model || !terrainTriIndex) return;
  const W = WORLD_SCALE;
  model.updateMatrixWorld(true);
  const vA = new THREE.Vector3(), vB = new THREE.Vector3(), vC = new THREE.Vector3();
  const e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), nrm = new THREE.Vector3();
  const invMat = new THREE.Matrix4();
  let extendedVerts = 0;

  model.traverse((o) => {
    if (!o.isMesh || !o.geometry?.attributes?.position) return;
    const nm = o.name || "";
    if (!/(?:Buildings_Main_M55|RetainingWall|EndWall)/i.test(nm)) return;
    const src = o.geometry;
    const posSrc = src.attributes.position;
    const idxSrc = src.index;
    const wm = o.matrixWorld;
    const cnt = idxSrc ? idxSrc.count : posSrc.count;
    const targetVerts = new Map(); // vertIndex -> targetWorldY

    for (let i = 0; i < cnt; i += 3) {
      const ia = idxSrc ? idxSrc.getX(i) : i;
      const ib = idxSrc ? idxSrc.getX(i + 1) : i + 1;
      const ic = idxSrc ? idxSrc.getX(i + 2) : i + 2;
      vA.fromBufferAttribute(posSrc, ia).applyMatrix4(wm);
      vB.fromBufferAttribute(posSrc, ib).applyMatrix4(wm);
      vC.fromBufferAttribute(posSrc, ic).applyMatrix4(wm);
      e1.subVectors(vB, vA);
      e2.subVectors(vC, vA);
      nrm.crossVectors(e1, e2);
      const len = nrm.length();
      if (len < 1e-7 || Math.abs(nrm.y) / len >= 0.25) continue; // 수직 옹벽만
      const minY = Math.min(vA.y, vB.y, vC.y);
      const maxY = Math.max(vA.y, vB.y, vC.y);
      if (maxY - minY < 4.0 * W) continue;
      const mx = (vA.x + vB.x + vC.x) / 3;
      const mz = (vA.z + vB.z + vC.z) / 3;
      // 동측 주차장 터널 개구부 상부 린텔벽(raw x=15..23, z=-66..-52)은 열어 둔다
      if (mx >= 15 * W && mx <= 23 * W && mz >= -66 * W && mz <= -52 * W) continue;
      const gy = rawTerrainY(mx, mz);
      if (minY <= gy - 0.5 * W) continue;
      const verts = [[ia, vA], [ib, vB], [ic, vC]];
      for (const [vi, vp] of verts) {
        if (vp.y - minY <= 0.35 * W) {
          const wantY = rawTerrainY(vp.x, vp.z) - 2.0 * W;
          const prev = targetVerts.get(vi);
          if (prev === undefined || wantY < prev) targetVerts.set(vi, wantY);
        }
      }
    }

    if (!targetVerts.size) return;
    const floatGeo = toFloatGeometry(src);
    const pos = floatGeo.attributes.position;
    invMat.copy(wm).invert();
    targetVerts.forEach((wantWorldY, vi) => {
      vA.fromBufferAttribute(pos, vi).applyMatrix4(wm);
      if (wantWorldY < vA.y) {
        vA.y = wantWorldY;
        vA.applyMatrix4(invMat);
        pos.setXYZ(vi, vA.x, vA.y, vA.z);
        extendedVerts++;
      }
    });
    pos.needsUpdate = true;
    floatGeo.computeBoundingBox();
    floatGeo.computeBoundingSphere();
    o.geometry = floatGeo;
    src.dispose();
  });

  if (extendedVerts > 0) {
    console.info(`[금파힐] 회색 옹벽 하단 지형 밀착 연장: 정점 ${extendedVerts}개`);
  }
}

// Walk_EastPortal_Driveway(113~114동 출입구 2 경사로)의 동측 바깥 변(E0 남측 → E1 북측)을 추출해
// 대로 서측 연석까지 부드러운 경사 브릿지·도로 클리핑 기준을 만든다.
function buildParkHillsEastPortalApproach(model) {
  parkHillsEastPortal = null;
  if (!model) return;
  const W = WORLD_SCALE;
  model.updateMatrixWorld(true);
  const v = new THREE.Vector3();
  const pts = [];
  model.traverse((o) => {
    if (!o.isMesh || !o.geometry?.attributes?.position) return;
    if (!/^(?:Walk_EastPortal_Driveway|EastPortal2_SlopedDriveway)/i.test(o.name || "")) return;
    const pos = o.geometry.attributes.position;
    const wm = o.matrixWorld;
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(wm);
      if (!pts.some((p) => Math.hypot(p.x - v.x, p.z - v.z) < 0.25 * W)) {
        pts.push(v.clone());
      }
    }
  });
  if (pts.length < 4) return;
  pts.sort((a, b) => b.x - a.x); // 동쪽(x가 큰) 2개 꼭짓점이 도로와 만나는 외곽 변
  const ePts = [pts[0], pts[1]].sort((a, b) => b.z - a.z); // E0: 남측(z 큰 쪽), E1: 북측(z 작은 쪽)
  const E0 = ePts[0], E1 = ePts[1];
  const cutXRaw = Math.max(E0.x, E1.x) / W + 0.15;
  const zS = E0.z + 0.95 * W; // 남측 차로 경계
  const zN = E1.z - 0.95 * W; // 북측 차로 경계
  const fadeZ = 6.5 * W;      // 좌·우 보도 부드러운 감쇠 폭
  parkHillsEastPortal = {
    E0, E1,
    cutXRaw,
    cutX: cutXRaw * W,
    zS, zN, fadeZ,
    minX: Math.min(E0.x, E1.x) - 1.5 * W,
    maxX: 55.0 * W,
    minZ: zN - fadeZ,
    maxZ: zS + fadeZ,
    box: [Math.min(E0.x, E1.x) - 2.0 * W, zN - fadeZ - 2.0 * W, 55.5 * W, zS + fadeZ + 2.0 * W],
  };
}

function parkHillsEastPortalEdgeAtZ(z) {
  const ep = parkHillsEastPortal;
  const dz = ep.E1.z - ep.E0.z || -1e-6;
  const uRaw = (z - ep.E0.z) / dz;
  const u = Math.max(0, Math.min(1, uRaw));
  return {
    x: ep.E0.x + uRaw * (ep.E1.x - ep.E0.x),
    y: ep.E0.y + u * (ep.E1.y - ep.E0.y),
  };
}

function parkHillsEastPortalApproachHeightAt(x, z) {
  const ep = parkHillsEastPortal;
  if (!ep || x < ep.minX || x > ep.maxX || z < ep.minZ || z > ep.maxZ) return null;
  const W = WORLD_SCALE;
  const edge = parkHillsEastPortalEdgeAtZ(z);
  if (x < edge.x) return null;
  // 동측 6차선 대로(ROAD_SEGMENTS[131/132]) 서측 연석선(raw x ≈ 52.5, 남쪽으로 갈수록 약간 서쪽으로 기욺)
  const eastX = (52.5 - (z / W + 54.0) * 0.09) * W;
  if (x >= eastX) return null;
  const span = Math.max(eastX - edge.x, 1.0 * W);
  const t = Math.max(0, Math.min(1, (x - edge.x) / span));
  const wt = 1 - t * t * (3 - 2 * t);
  let wz = 1;
  if (z > ep.zS) {
    const u = Math.max(0, 1 - (z - ep.zS) / ep.fadeZ);
    wz = u * u * (3 - 2 * u);
  } else if (z < ep.zN) {
    const u = Math.max(0, 1 - (ep.zN - z) / ep.fadeZ);
    wz = u * u * (3 - 2 * u);
  }
  const w = wt * wz;
  if (w < 1e-4) return null;
  const ry = rawTerrainY(x, z);
  const targetY = edge.y - ROAD_LAYER_BASE_Y;
  return ry + (targetY - ry) * w;
}

// 113~114동 동측 주차장 진입 도로(ROAD_SEGMENTS[36] 등)가 Walk_EastPortal_Driveway(횡단보도 포함)
// 위로 겹쳐 덮지 않도록 동측 외곽선(cutXRaw) 앞에서 폴리라인을 깔끔히 자른다.
function clipPolylineForEastPortal(rawPts) {
  const ep = parkHillsEastPortal;
  if (!ep || !rawPts || rawPts.length < 2) return null;
  const first = rawPts[0];
  const last = rawPts[rawPts.length - 1];
  const minZRaw = ep.E1.z / WORLD_SCALE - 6.0;
  const maxZRaw = ep.E0.z / WORLD_SCALE + 6.0;
  if (!(first[0] > ep.cutXRaw + 3.0 && last[0] < ep.cutXRaw - 1.0 && last[1] >= minZRaw && last[1] <= maxZRaw)) {
    return null;
  }
  const cutX = ep.cutXRaw;
  const out = [first];
  for (let i = 0; i < rawPts.length - 1; i++) {
    const a = rawPts[i], b = rawPts[i + 1];
    if (b[0] >= cutX) {
      out.push(b);
    } else {
      const t = (cutX - a[0]) / (b[0] - a[0] || -1e-6);
      out.push([cutX, a[1] + (b[1] - a[1]) * t]);
      break;
    }
  }
  return out.length >= 2 ? { pts: out, cutX } : null;
}

function parkHillsLinearEase(u, e = 0.18) {
  if (u <= 0) return 0;
  if (u >= 1) return 1;
  const k = 1 / (1 - e);
  if (u < e) return 0.5 * k * (u * u) / e;
  if (u > 1 - e) {
    const d = 1 - u;
    return 1 - 0.5 * k * (d * d) / e;
  }
  return 0.5 * k * e + k * (u - e);
}

// 금파힐후문(id 201, raw -56, -168.7) 문주 앞 과속방지턱(z=-174.3) 폭은 수평으로 맞추되,
// 바깥 4차선 대로(폭 30m, z=-208~-178)와 동측(분식집·논골사거리 방향)으로는 둔덕이나 급경사 없이
// 자연 지형 경사를 따라 일직선에 가까운 완만한 선으로 매끄럽게 이어지도록 넓게 완충한다.
// 문주 중심(z=-168.6) 안쪽부터 하단 데크 경계(z=-164.8, Lower_NE_EndWall -164.6 바로 앞)까지는
// 차도·보도가 데크 상면(+0.05m)까지 부드럽게 올라가도록 경사로를 이어 도로 위 단차·벽 돌출을 없앤다.
function buildParkHillsBackGateApproach() {
  parkHillsBackGate = null;
  const gate = PLACES.find((p) => p.id === 201);
  if (!gate || !terrainTriIndex) return;
  const W = WORLD_SCALE;
  const gx = gate.x, gz = gate.z; // -56, -168.7
  const cutZRaw = gz - 5.2;       // -173.9 (YellowBlack_SpeedBump_Crosswalk 북측 외곽선 -174.3 바로 앞)
  const deckY = parkHillsWalkHeightAt((gx + 2.5) * W, (gz + 5.0) * W);
  const ryCenter = rawTerrainY((gx + 1.7) * W, cutZRaw * W);
  const ryWest = rawTerrainY((gx - 8.0) * W, cutZRaw * W);
  let targetY = Math.max(ryCenter + 1.2 * W, ryWest - 0.35 * W);
  if (deckY !== null) {
    targetY = Math.max(targetY, deckY - 1.6 * W);
    targetY = Math.min(targetY, deckY - 0.35 * W);
  }
  const platX0 = (gx - 15.0) * W; // -71.0 (서측 문주 외곽)
  const platX1 = (gx + 15.5) * W; // -40.5 (동측 문주 외곽)
  const platZ0 = (gz - 5.6) * W;  // -174.3 (과속방지턱 북측 끝)
  const platZ1 = (gz + 4.2) * W;  // -164.5 (하단 데크 시작선)
  const rampStartZ = (gz + 0.1) * W; // -168.6 (문주 중심 직후 — 문주 원점 -168.7은 수평 유지)
  const rampEndZ = -164.8 * W;       // -164.8 (Lower_NE_EndWall -164.6 직전에 데크 상면 도달)
  const rampX0 = (gx - 10.5) * W;    // -66.5 (서측 보도 외곽)
  const rampX1 = (gx + 11.5) * W;    // -44.5 (동측 보도 외곽)
  const fadeWest = 55.0 * W;      // 서측 상행 도로(-126)까지 눌림 없이 단조 연결
  const fadeEast = 82.0 * W;      // 동측(분식집·논골사거리 방향, +41.5)까지 일정한 직선 경사로 하강
  const fadeNorth = 74.0 * W;     // 4차선 도로(z=-208) 너머 북측까지 길게 펼쳐 도로 횡단 꺾임 제거
  const fadeSouth = 22.0 * W;     // 단지 외곽 남측 보도(파리바게뜨 쪽) 자연 감쇠(단지 내부는 Walk/Mask 우선)
  // 동측 자연 경사율(dy/dx, 양수 = 동쪽으로 내려감) — 목표 높이도 함께 내려가게 해 중반 급경사 방지
  const slopeEast = Math.max(0, (rawTerrainY(platX1, platZ0) - rawTerrainY(platX1 + 40 * W, platZ0)) / (40 * W));
  parkHillsBackGate = {
    gx, gz, cutZRaw,
    deckY, targetY, slopeEast,
    platX0, platX1, platZ0, platZ1,
    rampStartZ, rampEndZ, rampX0, rampX1,
    fadeWest, fadeEast, fadeNorth, fadeSouth,
    minX: platX0 - fadeWest,
    maxX: platX1 + fadeEast,
    minZ: platZ0 - fadeNorth,
    maxZ: platZ1 + fadeSouth,
    box: [platX0 - fadeWest - 1.5 * W, platZ0 - fadeNorth - 1.5 * W, platX1 + fadeEast + 1.5 * W, platZ1 + fadeSouth + 1.5 * W],
  };
}

function parkHillsBackGateApproachHeightAt(x, z) {
  const bg = parkHillsBackGate;
  if (!bg || x < bg.minX || x > bg.maxX || z < bg.minZ || z > bg.maxZ) return null;
  const W = WORLD_SCALE;
  let wx = 1;
  if (x < bg.platX0) {
    const u = Math.max(0, 1 - (bg.platX0 - x) / bg.fadeWest);
    wx = parkHillsLinearEase(Math.min(1, u * 1.45), 0.25);
  } else if (x > bg.platX1) {
    wx = parkHillsLinearEase(1 - (x - bg.platX1) / bg.fadeEast, 0.18);
  }
  let wz = 1;
  if (z < bg.platZ0) {
    wz = parkHillsLinearEase(1 - (bg.platZ0 - z) / bg.fadeNorth, 0.22);
  } else if (z > bg.platZ1) {
    wz = parkHillsLinearEase(1 - (z - bg.platZ1) / bg.fadeSouth, 0.25);
  }
  const w = wx * wz;
  if (w < 1e-4) return null;
  const ry = rawTerrainY(x, z);
  let tY = bg.targetY;
  if (x > bg.platX1) tY = bg.targetY - bg.slopeEast * (x - bg.platX1);
  else if (x < bg.platX0) tY = Math.max(bg.targetY, ry);
  let y = ry + (tY - ry) * w;
  // 후문 아치 안쪽 진입로(z=-168.6 → -164.8): 데크 상면(+0.05m)까지 부드럽게 올려 Lower_NE_EndWall 단차를 덮는다
  const sideFeather = 4.0 * W;
  if (bg.deckY !== null && z > bg.rampStartZ && x > bg.rampX0 - sideFeather && x < bg.rampX1 + sideFeather) {
    let rx = 1;
    if (x < bg.rampX0) rx = parkHillsLinearEase(1 - (bg.rampX0 - x) / sideFeather, 0.2);
    else if (x > bg.rampX1) rx = parkHillsLinearEase(1 - (x - bg.rampX1) / sideFeather, 0.2);
    const tz = Math.max(0, Math.min(1, (z - bg.rampStartZ) / (bg.rampEndZ - bg.rampStartZ)));
    const rampTarget = bg.deckY + 0.05 * W;
    y = y + (rampTarget - y) * rx * tz;
  }
  return y;
}

// 금파힐 정문(id 202, raw -367.2, 133.4, rot -53.9°, scale 1.5) 문주 안쪽(로컬 z=-2.2 ~ -16.8)을
// 바깥 도로 높이에서 하단 데크(PARKHILLS_DECK_BASE_RAW_Y = +0.05m)까지 부드럽게 올려
// 정문 진입로(road[53])·문주 보도·구역 12·단지 하단 데크가 단차나 땅 찢어짐 없이 하나로 이어지게 한다.
function buildParkHillsFrontGateApproach() {
  parkHillsFrontGate = null;
  const gate = PLACES.find((p) => p.id === 202);
  if (!gate || !terrainTriIndex) return;
  const W = WORLD_SCALE;
  const gx = gate.x * W, gz = gate.z * W;
  const rot = ((gate.rotationDeg ?? -53.9) * Math.PI) / 180;
  const cos = Math.cos(rot), sin = Math.sin(rot);
  const sc = (gate.scaleRatio ?? 1.5) * W;
  const zStart = FRONTGATE_Z_START; // -2.2
  const zEnd = -16.8;               // conformParkHillsFrontGateApron의 Z_END와 동일
  const zFar = -44.0;               // Lower_Deck_TopSurface 경계 안쪽까지 여유 있게 덮어 미세 틈새 차단
  const halfInnerX = 11.5;          // 문주 도로·양측 보도 전체 폭(로컬)
  const halfOuterX = 17.5;          // 좌우 자연 완충 폭(로컬)
  // 대략적 월드 바운딩 박스 계산
  const corners = [
    [-halfOuterX, zStart + 1], [halfOuterX, zStart + 1],
    [-halfOuterX, zFar - 2], [halfOuterX, zFar - 2],
  ];
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  for (const [lx, lz] of corners) {
    const wx = gx + (lx * cos + lz * sin) * sc;
    const wz = gz + (-lx * sin + lz * cos) * sc;
    if (wx < minX) minX = wx; if (wx > maxX) maxX = wx;
    if (wz < minZ) minZ = wz; if (wz > maxZ) maxZ = wz;
  }
  parkHillsFrontGate = {
    gx, gz, cos, sin, sc,
    zStart, zEnd, zFar, halfInnerX, halfOuterX,
    targetY: PARKHILLS_DECK_BASE_RAW_Y * W,
    minX, maxX, minZ, maxZ,
    box: [minX - 1.5 * W, minZ - 1.5 * W, maxX + 1.5 * W, maxZ + 1.5 * W],
  };
}

function parkHillsFrontGateApproachHeightAt(x, z) {
  const fg = parkHillsFrontGate;
  if (!fg || x < fg.minX || x > fg.maxX || z < fg.minZ || z > fg.maxZ) return null;
  const dx = x - fg.gx, dz = z - fg.gz;
  const lx = (dx * fg.cos - dz * fg.sin) / fg.sc;
  const lz = (dx * fg.sin + dz * fg.cos) / fg.sc;
  const ax = Math.abs(lx);
  if (ax >= fg.halfOuterX || lz >= fg.zStart || lz <= fg.zFar) return null;
  const wx = ax <= fg.halfInnerX ? 1 : parkHillsLinearEase(1 - (ax - fg.halfInnerX) / (fg.halfOuterX - fg.halfInnerX), 0.2);
  const tz = Math.max(0, Math.min(1, (fg.zStart - lz) / (fg.zStart - fg.zEnd)));
  const w = wx * tz;
  if (w < 1e-4) return null;
  const ry = rawTerrainY(x, z);
  return ry + (fg.targetY - ry) * w;
}

// 잘린 동측 주차장 진입 도로 끝(x=cutX)과 사선 Walk_EastPortal_Driveway 외곽 변(E0→E1) 사이를
// 아스팔트 쐐기판으로 틈새 없이 용접하고, 대로 15m 보도와 진입로 5m 보도 사이 모서리 틈도 마감한다.
function buildParkHillsEastPortalApron() {
  const ep = parkHillsEastPortal;
  if (!ep) return;
  const W = WORLD_SCALE;
  let portalSeg = null, portalClip = null;
  for (const seg of ROAD_SEGMENTS) {
    const cl = clipPolylineForEastPortal(roadPolyline(seg));
    if (cl) { portalSeg = seg; portalClip = cl; break; }
  }
  if (!portalSeg || !portalClip) return;

  const endPt = portalClip.pts[portalClip.pts.length - 1];
  const prevPt = portalClip.pts[portalClip.pts.length - 2];
  const dx = endPt[0] - prevPt[0], dz = endPt[1] - prevPt[1];
  const len = Math.hypot(dx, dz) || 1;
  // 진입로 서쪽 끝 단면(남측 pEastS → 북측 pEastN) — 도로 리본과 8cm 겹쳐 빈틈 차단
  const ux = dx / len, uz = dz / len;
  const px = -uz, pz = ux; // 도로 진행 방향(서쪽) 기준 왼쪽 = 남쪽(+z)
  const halfW = (portalSeg.width * 0.5) * W;
  const ov = 0.08 * W;
  const cx = endPt[0] * W - ux * ov;
  const cz = endPt[1] * W - uz * ov;
  const pA = [cx + px * halfW, cz + pz * halfW];
  const pB = [cx - px * halfW, cz - pz * halfW];
  const [pEastS, pEastN] = pA[1] >= pB[1] ? [pA, pB] : [pB, pA];
  const pWestS = [ep.E0.x, ep.E0.z];
  const pWestN = [ep.E1.x, ep.E1.z];
  const roadSurfY = surfaceYFor(portalSeg);

  const nu = 6, nv = 8;
  const pos = [], uv = [], idx = [];
  const cols = nu + 1;
  const apronY = (u, v, x, z) => {
    const eastY = getTerrainY(x, z) + roadSurfY;
    const westY = ep.E0.y + v * (ep.E1.y - ep.E0.y) + 0.004 * W;
    return eastY * (1 - u) + westY * u;
  };
  for (let iv = 0; iv <= nv; iv++) {
    const v = iv / nv;
    const ex = pEastS[0] + (pEastN[0] - pEastS[0]) * v;
    const ez = pEastS[1] + (pEastN[1] - pEastS[1]) * v;
    const wx = pWestS[0] + (pWestN[0] - pWestS[0]) * v;
    const wz = pWestS[1] + (pWestN[1] - pWestS[1]) * v;
    for (let iu = 0; iu <= nu; iu++) {
      const u = iu / nu;
      const x = ex + (wx - ex) * u;
      const z = ez + (wz - ez) * u;
      pos.push(x, apronY(u, v, x, z), z);
      uv.push(u, v);
    }
  }
  for (let iv = 0; iv < nv; iv++) {
    for (let iu = 0; iu < nu; iu++) {
      const a = iv * cols + iu, b = a + 1, c = a + cols, d = c + 1;
      idx.push(a, b, c, b, d, c);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  const mat = roadSurfaceMaterial("asphalt").clone();
  mat.side = THREE.DoubleSide;
  mat.polygonOffset = true;
  mat.polygonOffsetFactor = -1;
  mat.polygonOffsetUnits = -1;
  const apronMesh = new THREE.Mesh(geo, mat);
  apronMesh.name = "EastPortal2_ApproachApron";
  apronMesh.receiveShadow = true;
  apronMesh.userData.noConform = true;
  apronMesh.userData.noTerrainTess = true;
  scene.add(apronMesh);

  // 캐릭터 보행 높이도 아스팔트 쐐기판 표면과 100% 일치시킨다
  const apronPoly = [pEastS, pEastN, pWestN, pWestS];
  const xs = apronPoly.map((q) => q[0]), zs = apronPoly.map((q) => q[1]);
  groundPlatforms.push({
    poly: apronPoly,
    minx: Math.min(...xs), maxx: Math.max(...xs),
    minz: Math.min(...zs), maxz: Math.max(...zs),
    y: 0,
    fn: (x, z) => {
      const edge = parkHillsEastPortalEdgeAtZ(z);
      const t = Math.max(0, Math.min(1, (cx - x) / Math.max(cx - edge.x, 0.05 * W)));
      const eastY = getTerrainY(x, z) + ROAD_LAYER_BASE_Y;
      return eastY * (1 - t) + (edge.y + 0.005 * W) * t;
    },
  });

  // 대로 15m 보도와 진입로 5m 보도 사이에 남는 직사각 틈새만 동일 보도블록으로 마감(옹벽·차로 바깥만)
  const tileW = SIDEWALK_TILE_RAW * W;
  const swPos = [], swUv = [], swIdx = [];
  const addShoulder = (x0Raw, x1Raw, z0Raw, z1Raw) => {
    const nuS = 8, nvS = 4;
    const base = swPos.length / 3;
    const cS = nuS + 1;
    const grid = [];
    for (let iv = 0; iv <= nvS; iv++) {
      const v = iv / nvS;
      const rz = z0Raw + (z1Raw - z0Raw) * v;
      for (let iu = 0; iu <= nuS; iu++) {
        const u = iu / nuS;
        const rx = x0Raw + (x1Raw - x0Raw) * u;
        const wx = rx * W, wz = rz * W;
        const valid = parkHillsWalkHeightAt(wx, wz) === null && !pointOnRoad(wx, wz, null, 0.02);
        const y = (parkHillsEastPortalApproachHeightAt(wx, wz) ?? rawTerrainY(wx, wz)) + SIDEWALK_TOP_Y - 0.0015;
        swPos.push(wx, y, wz);
        swUv.push(wx / tileW, wz / tileW);
        grid.push(valid);
      }
    }
    for (let iv = 0; iv < nvS; iv++) {
      for (let iu = 0; iu < nuS; iu++) {
        const a = iv * cS + iu, b = a + 1, c = a + cS, d = c + 1;
        if (grid[a] && grid[b] && grid[c] && grid[d]) {
          swIdx.push(base + a, base + c, base + b, base + b, base + c, base + d);
        }
      }
    }
  };
  addShoulder(ep.cutXRaw + 0.1, 51.0, -45.5, -40.8); // 남측 모서리 보도 틈새
  addShoulder(ep.cutXRaw + 0.1, 51.2, -65.5, -62.2); // 북측 모서리 보도 틈새
  if (swIdx.length) {
    const sGeo = new THREE.BufferGeometry();
    sGeo.setAttribute("position", new THREE.Float32BufferAttribute(swPos, 3));
    sGeo.setAttribute("uv", new THREE.Float32BufferAttribute(swUv, 2));
    sGeo.setIndex(swIdx);
    sGeo.computeVertexNormals();
    const sMesh = new THREE.Mesh(
      sGeo,
      new THREE.MeshStandardMaterial({ map: getSidewalkTexture("tile"), roughness: 1, side: THREE.DoubleSide })
    );
    sMesh.name = "EastPortal2_SidewalkShoulders";
    sMesh.receiveShadow = true;
    sMesh.userData.noConform = true;
    sMesh.userData.noTerrainTess = true;
    scene.add(sMesh);
  }
}

function buildParkHillsTerrainMask(model) {
  const idx = parkHillsWalkIndices.get(model);
  if (!idx) { parkHillsTerrainMask = null; return; }
  const W = WORLD_SCALE;
  const M = 2.0 * W;
  const PAD = 6.0 * W;
  const gx0 = idx.minX - PAD, gz0 = idx.minZ - PAD;
  const cols = Math.ceil((idx.maxX - idx.minX + PAD * 2) / M) + 1;
  const rows = Math.ceil((idx.maxZ - idx.minZ + PAD * 2) / M) + 1;
  const N = cols * rows;
  const inside = new Uint8Array(N);
  const rawMinY = new Float32Array(N).fill(NaN);

  const subOff = [[0.6 * W, 0], [-0.6 * W, 0], [0, 0.6 * W], [0, -0.6 * W]];
  for (let r = 0; r < rows; r++) {
    const wz = gz0 + (r + 0.5) * M;
    for (let c = 0; c < cols; c++) {
      const wx = gx0 + (c + 0.5) * M;
      if (wx < idx.minX - M || wx > idx.maxX + M || wz < idx.minZ - M || wz > idx.maxZ + M) continue;
      let y = parkHillsMinWalkYAt(wx, wz);
      if (y === null) {
        for (let k = 0; k < 4; k++) {
          const yy = parkHillsMinWalkYAt(wx + subOff[k][0], wz + subOff[k][1]);
          if (yy !== null && (y === null || yy < y)) y = yy;
        }
      }
      if (y !== null) {
        const i = r * cols + c;
        inside[i] = 1;
        rawMinY[i] = y;
      }
    }
  }

  // 내부 틈새(중앙 커뮤니티 외벽 두께 틈 등) 닫기 — 바깥으로는 확장하지 않는다
  for (let pass = 0; pass < 2; pass++) {
    const addIdx = [], addY = [];
    for (let r = 2; r < rows - 2; r++) {
      for (let c = 2; c < cols - 2; c++) {
        const i = r * cols + c;
        if (inside[i]) continue;
        const lr = (inside[i - 1] || inside[i - 2]) && (inside[i + 1] || inside[i + 2]);
        const ud = (inside[i - cols] || inside[i - 2 * cols]) && (inside[i + cols] || inside[i + 2 * cols]);
        let cnt = 0, mY = Infinity;
        const nb = [i - 1, i + 1, i - cols, i + cols, i - 2, i + 2, i - 2 * cols, i + 2 * cols];
        for (let k = 0; k < nb.length; k++) {
          const ni = nb[k];
          if (inside[ni]) { cnt++; if (rawMinY[ni] < mY) mY = rawMinY[ni]; }
        }
        if ((lr || ud || cnt >= 5) && mY < Infinity) {
          addIdx.push(i);
          addY.push(mY);
        }
      }
    }
    for (let k = 0; k < addIdx.length; k++) {
      inside[addIdx[k]] = 1;
      rawMinY[addIdx[k]] = addY[k];
    }
  }

  // 바깥으로부터의 내부 거리(inDist): 1 = 외곽 경계, 2+ = 순수 내부
  const inDist = new Int16Array(N).fill(9999);
  const q = new Int32Array(N);
  let qh = 0, qt = 0;
  for (let i = 0; i < N; i++) {
    if (!inside[i]) { inDist[i] = 0; q[qt++] = i; }
  }
  const DX = [1, -1, 0, 0], DZ = [0, 0, 1, -1];
  while (qh < qt) {
    const ci = q[qh++], c = ci % cols, r = (ci / cols) | 0, d = inDist[ci];
    if (d >= 5) continue;
    for (let k = 0; k < 4; k++) {
      const nc = c + DX[k], nr = r + DZ[k];
      if (nc < 0 || nc >= cols || nr < 0 || nr >= rows) continue;
      const ni = nr * cols + nc;
      if (inDist[ni] > d + 1) { inDist[ni] = d + 1; q[qt++] = ni; }
    }
  }

  // 내부 눌림 높이(suppressY): 항상 실제 지형(rawTerrainY) 이하로만 눌러,
  // 1) 데크가 도로보다 높은 구간(동·남·북동 회색 옹벽)에서는 지형이 위로 들리지 않고 옹벽 밑을 평탄하게 지나가고,
  // 2) 자연 지형이 데크·커뮤니티·지하주차장 터널보다 높은 구간에서는 GLB 바닥 아래로 확실히 눌러 돌출을 차단한다.
  const suppressY = new Float32Array(N).fill(NaN);
  for (let r = 0; r < rows; r++) {
    const wz = gz0 + (r + 0.5) * M;
    for (let c = 0; c < cols; c++) {
      const i = r * cols + c;
      if (!inside[i]) continue;
      const wx = gx0 + (c + 0.5) * M;
      const ry = rawTerrainY(wx, wz);
      let glbY;
      if (inDist[i] <= 1) {
        glbY = rawMinY[i] - 0.15 * W;
      } else {
        const rad = inDist[i] === 2 ? 1 : 3;
        let mY = rawMinY[i];
        for (let dr = -rad; dr <= rad; dr++) {
          const nr = r + dr;
          if (nr < 0 || nr >= rows) continue;
          for (let dc = -rad; dc <= rad; dc++) {
            const nc = c + dc;
            if (nc < 0 || nc >= cols) continue;
            const ni = nr * cols + nc;
            if (inside[ni] && rawMinY[ni] < mY) mY = rawMinY[ni];
          }
        }
        glbY = mY - (inDist[i] === 2 ? 0.55 * W : 1.1 * W);
      }
      // 동측 지하주차장 터널 내부(raw x=6..21, z=-66..-52)는 터널 바닥(-5.1m) 아래로 확실히 누른다
      if (wx >= 6 * W && wx <= 21 * W && wz >= -66 * W && wz <= -52 * W) {
        glbY = Math.min(glbY, -6.2 * W);
      }
      suppressY[i] = Math.min(glbY, ry);
    }
  }

  parkHillsTerrainMask = {
    gx0, gz0, cellSize: M, cols, rows,
    minX: gx0, maxX: gx0 + cols * M,
    minZ: gz0, maxZ: gz0 + rows * M,
    inside, suppressY,
  };
}

function parkHillsTerrainMaskSample(x, z) {
  const m = parkHillsTerrainMask;
  if (!m || x < m.minX || x >= m.maxX || z < m.minZ || z >= m.maxZ) return null;
  const c = Math.floor((x - m.gx0) / m.cellSize);
  const r = Math.floor((z - m.gz0) / m.cellSize);
  if (c < 0 || c >= m.cols || r < 0 || r >= m.rows) return null;
  const i = r * m.cols + c;
  if (m.inside[i]) return { mode: "inside", y: m.suppressY[i] };
  return null;
}

// 다리(ROAD_SEGMENTS의 bridge:true) 위 자리들 — bakeBridgeDeckHeight와 같은 식으로, 양 끝 실제
// 지형 높이를 거리 비례로 구워 둔다. groundHeightAt이 강(고수부지·수면) 구역보다 먼저 확인해서
// 다리를 건너는 동안 캐릭터가 강 바닥 높이로 꺼지지 않게 한다.
let bridgeSpans = []; // { pts:[[x,z]](world), roadW(world), hA, hB(world), dists, total }
function prepareBridgeSpans() {
  bridgeSpans = [];
  ROAD_SEGMENTS.forEach((seg) => {
    if (!isDeckRoad(seg)) return;
    const rawPts = roadPolyline(seg);
    if (rawPts.length < 2) return;
    const pts = rawPts.map(([x, z]) => [x * WORLD_SCALE, z * WORLD_SCALE]);
    let cum = 0;
    const dists = [0];
    for (let i = 1; i < rawPts.length; i++) {
      cum += Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]);
      dists.push(cum);
    }
    const total = cum || 1;
    // elevated: 사람이 다니지 않는 고가(고속화도로 등) — 사람은 그 밑을 걷고, 차만 자기가 달리는 높이에 맞춰 쓴다.
    // 다리·진입 고가는 보도까지 상판이라 사람도 올라선다(보도 위는 연석만큼 더 높다).
    const sw = seg.sidewalk || 0;
    bridgeSpans.push({
      pts, roadW: (seg.width + 2 * sw) * WORLD_SCALE, halfRoad: (seg.width / 2) * WORLD_SCALE, fn: bridgeDeckYFn(seg, total), dists, total,
      elevated: !seg.bridge && !seg.bridgeApproach,
    });
  });
}
function spanHeightAt(b, x, z, withCurb = false) {
  let bestD2 = Infinity, bestT = 0;
  for (let i = 0; i < b.pts.length - 1; i++) {
    const [ax, az] = b.pts[i], [cx, cz] = b.pts[i + 1];
    const dx = cx - ax, dz = cz - az, l2 = dx * dx + dz * dz;
    const t = l2 > 1e-9 ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)) : 0;
    const px = ax + dx * t, pz = az + dz * t;
    const d2 = (x - px) ** 2 + (z - pz) ** 2;
    if (d2 < bestD2) { bestD2 = d2; bestT = (b.dists[i] + (b.dists[i + 1] - b.dists[i]) * t) / b.total; }
  }
  const halfW = b.roadW / 2;
  if (bestD2 > halfW * halfW) return null;
  const h = b.fn(bestT * b.total);
  return withCurb && bestD2 > b.halfRoad * b.halfRoad ? h + DECK_CURB_RAW * WORLD_SCALE : h;
}
// refY(월드)를 주면(캐릭터 발 높이) 상판이 그보다 한참 위·아래면 무시한다 — 다리 밑 고수부지를 걸을 때 다리 위로 순간이동하지 않게
function bridgeHeightAt(x, z, refY = null, withCurb = false) {
  for (const b of bridgeSpans) {
    if (b.elevated) continue;
    const h = spanHeightAt(b, x, z, withCurb);
    if (h === null) continue;
    if (refY !== null && refY !== undefined && Math.abs(h - refY) > 2.5 * WORLD_SCALE) {
      const g = getTerrainY(x, z);
      if (Math.abs(g - refY) < Math.abs(h - refY)) continue;
    }
    return h;
  }
  return null;
}
// 차·오토바이가 올라서는 면 높이 — 다리 위면 상판, 아니면 실제 지형
// preferY(월드)가 있으면 그 자리를 지나는 고가 상판들과 땅 중 preferY에 가장 가까운 면을 고른다
// (고가 밑 길을 달리는 차는 땅, 고가 위에서 교차로를 도는 차는 상판).
function vehicleSurfaceY(x, z, preferY = null) {
  const b = bridgeHeightAt(x, z);
  let best = b !== null ? b : getTerrainY(x, z);
  if (preferY === null || preferY === undefined) return best;
  for (const sp of bridgeSpans) {
    if (!sp.elevated) continue;
    const h = spanHeightAt(sp, x, z);
    if (h !== null && Math.abs(h - preferY) < Math.abs(best - preferY)) best = h;
  }
  return best;
}
function groundHeightAt(x, z, refY = null) {
  const brY = bridgeHeightAt(x, z, refY, true);
  if (brY !== null) return brY + ROAD_LAYER_BASE_Y; // 다리 위는 다른 어떤 지형 판정보다 우선
  // 금파힐 통합/커뮤니티 GLB 범위 내라면 getTerrainY가 GLB 실제 보행 표면(1층·3층 데크·경사로·단지도로)을
  // 기준(base)으로 돌려주며, 그 위에 깔린 도로·보도 위라면 턱만큼 올려 발이 묻히지 않게 한다.
  const phY = parkHillsWalkHeightAt(x, z);
  let base;
  if (phY !== null) {
    base = phY;
  } else {
    base = getTerrainY(x, z);
    // getTerrainY가 이미 parkHillsBackGate / parkHillsFrontGate 진입 경사를 반영한다.
    // 지형 GLB가 없어 해당 보정 객체가 비어 있는 폴백 환경에서만 기존 선형 보간을 쓴다.
    const zRaw = z / WORLD_SCALE, xRaw = x / WORLD_SCALE;
    if (!parkHillsBackGate && Math.abs(xRaw - BACKGATE_X_RAW) < 20 && zRaw > BACKGATE_HINGE_Z_RAW && zRaw < BACKGATE_DECK_EDGE_Z_RAW) {
      const estY = (PARKHILLS_DECK_BASE_RAW_Y + parkHillsCommunityLiftRaw(zRaw)) * WORLD_SCALE;
      const t = Math.max(0, Math.min(1, (zRaw - BACKGATE_HINGE_Z_RAW) / (BACKGATE_DECK_EDGE_Z_RAW - BACKGATE_HINGE_Z_RAW)));
      base = base + (estY - base) * t;
    }
    if (!parkHillsFrontGate) {
      const dxF = x - FRONTGATE_X_RAW * WORLD_SCALE, dzF = z - FRONTGATE_Z_RAW * WORLD_SCALE;
      const localXF = (dxF * FRONTGATE_COS - dzF * FRONTGATE_SIN) / (FRONTGATE_SCALE * WORLD_SCALE);
      const localZF = (dxF * FRONTGATE_SIN + dzF * FRONTGATE_COS) / (FRONTGATE_SCALE * WORLD_SCALE);
      if (Math.abs(localXF) < 15 && localZF < FRONTGATE_Z_START && localZF > FRONTGATE_Z_COMMUNITY - 5) {
        const estY = PARKHILLS_DECK_BASE_RAW_Y * WORLD_SCALE;
        const t = Math.max(0, Math.min(1, (FRONTGATE_Z_START - localZF) / (FRONTGATE_Z_START - FRONTGATE_Z_COMMUNITY)));
        base = base + (estY - base) * t;
      }
    }
  }
  for (const p of groundPlatforms) {
    if (p.poly) {
      if (x < p.minx || x > p.maxx || z < p.minz || z > p.maxz) continue;
      if (pointInPolygon(x, z, p.poly)) return p.fn ? p.fn(x, z, base) : base + p.y;
    } else if (insideRect(x, z, p.cx, p.cz, p.cos, p.sin, p.halfW, p.halfD)) return base + p.y;
  }
  // 다른 도로가 지나가서 내려앉았거나 경사진 보도
  for (const d of walkDips) {
    if (x < d.minx || x > d.maxx || z < d.minz || z > d.maxz) continue;
    if (!pointInPolygon(x, z, d.poly)) continue;
    const t = Math.max(0, Math.min(1, ((x - d.ax) * d.ux + (z - d.az) * d.uz) / d.len2));
    return base + d.y0 + (d.y1 - d.y0) * t;
  }
  // 보도 위면 턱만큼 높다(도로에서 보도로 올라서면 캐릭터도 같이 올라간다)
  for (const s of walkBands) {
    if (Math.max(s.ax, s.bx) < x - s.outer || Math.min(s.ax, s.bx) > x + s.outer) continue;
    if (Math.max(s.az, s.bz) < z - s.outer || Math.min(s.az, s.bz) > z + s.outer) continue;
    const d = distToSegment(x, z, s.ax, s.az, s.bx, s.bz);
    if (d > s.inner && d <= s.outer) return base + SIDEWALK_TOP_Y;
  }
  // 실제 지형 또는 금파힐 GLB 위에 깔린 도로 위면 도로 표면 높이 — 발이 도로에 묻히지 않게
  if ((glbTerrain || phY !== null) && pointOnRoad(x, z, null, 0)) return base + ROAD_LAYER_BASE_Y;
  return phY !== null ? base + 0.01 * WORLD_SCALE : base;
}
let modelStreamTimer = 0;

function disposeObject3D(obj) {
  obj.traverse((o) => {
    if (!o.isMesh) return;
    o.geometry?.dispose();
    const materials = Array.isArray(o.material) ? o.material : [o.material];
    materials.forEach((mat) => {
      if (!mat) return;
      ["map", "normalMap", "roughnessMap", "metalnessMap", "emissiveMap", "aoMap", "bumpMap"].forEach((key) => mat[key]?.dispose());
      mat.dispose();
    });
  });
}

// 모델 자체의 단위가 PLACES 좌표와 같은 "실측 미터" 기준이라 WORLD_SCALE을 그대로 곱해서 쓰고,
// 모델이 세로 중심을 기준으로 만들어져 있어서(바닥이 y=0이 아님) 불러온 뒤 바운딩박스를 재서
// 바닥이 지면에 닿도록 보정한다. rotY는 사거리 대각선 배치(place.diagonal) 자리의 기본 회전값 —
// place.rotationDeg를 넣어 두면(모델마다 정면 방향이 다를 수 있어서) 그 값으로 덮어써 미세조정한다.
// place.scaleRatio(기본 1)는 실제 건물보다 작게/크게 모델링된 .glb를 지도 위 실측 크기에 맞춰
// 통째로 키우거나 줄이는 보정값이다 — WORLD_SCALE과 곱해져서 적용된다.
// 보도 높이로 올라간 건물 처리:
// · 모델 바닥 정점들의 외곽(볼록 껍질)을 구해서, 그게 도로 위로 넘어가면 그 건물은 예전처럼 도로보다
//   살짝 낮게 둔다(건물 판이 도로를 덮지 않게 — 도로 우선).
// · 안 넘어가면 보도 높이 그대로 두고, 외곽을 따라 바닥까지 벽(받침 옆면)만 세워 허공에 뜬 틈을 가린다
//   (예전처럼 사각형 판을 통째로 깔면 모양이 다른 건물은 판이 도로까지 튀어나왔다).
// · 같은 외곽을 캐릭터 발판으로 등록해서 건물 앞마당에서도 보도 높이로 선다.
function polygonArea2D(poly) {
  let a = 0;
  for (let i = 0; i < poly.length; i++) {
    const p = poly[i], q = poly[(i + 1) % poly.length];
    a += p[0] * q[1] - q[0] * p[1];
  }
  return Math.abs(a) * 0.5;
}

// 점유된 격자 셀 집합(keys "ix,iz")의 외곽 직교 경계 루프들을 추적한다(L자·U자형 아파트용)
function traceGridBoundaryLoops(cellSet, cellSize) {
  const edges = new Map(); // "x,z" -> [[nx, nz], ...]
  const addEdge = (x0, z0, x1, z1) => {
    const k = `${x0},${z0}`;
    if (!edges.has(k)) edges.set(k, []);
    edges.get(k).push([x1, z1]);
  };
  cellSet.forEach((key) => {
    const [ix, iz] = key.split(",").map(Number);
    if (!cellSet.has(`${ix},${iz - 1}`)) addEdge(ix, iz, ix + 1, iz);
    if (!cellSet.has(`${ix + 1},${iz}`)) addEdge(ix + 1, iz, ix + 1, iz + 1);
    if (!cellSet.has(`${ix},${iz + 1}`)) addEdge(ix + 1, iz + 1, ix, iz + 1);
    if (!cellSet.has(`${ix - 1},${iz}`)) addEdge(ix, iz + 1, ix, iz);
  });
  const loops = [];
  const used = new Set();
  for (const [startKey, nexts] of edges) {
    for (let ni = 0; ni < nexts.length; ni++) {
      const ek = `${startKey}->${nexts[ni][0]},${nexts[ni][1]}`;
      if (used.has(ek)) continue;
      const [sx, sz] = startKey.split(",").map(Number);
      const loop = [[sx, sz]];
      let cx = nexts[ni][0], cz = nexts[ni][1];
      used.add(ek);
      let guard = 0;
      while ((cx !== sx || cz !== sz) && guard++ < 4000) {
        loop.push([cx, cz]);
        const ck = `${cx},${cz}`;
        const opts = edges.get(ck);
        if (!opts) break;
        let picked = null;
        for (const cand of opts) {
          const k2 = `${ck}->${cand[0]},${cand[1]}`;
          if (!used.has(k2)) { picked = cand; used.add(k2); break; }
        }
        if (!picked) break;
        cx = picked[0]; cz = picked[1];
      }
      if (loop.length >= 3) {
        // 일직선 중간 꼭짓점을 정리해 불필요한 폴리곤 수를 줄인다
        const simp = [];
        for (let i = 0; i < loop.length; i++) {
          const prev = loop[(i - 1 + loop.length) % loop.length];
          const cur = loop[i];
          const next = loop[(i + 1) % loop.length];
          if ((cur[0] - prev[0]) * (next[1] - cur[1]) !== (cur[1] - prev[1]) * (next[0] - cur[0])) {
            simp.push([cur[0] * cellSize, cur[1] * cellSize]);
          }
        }
        if (simp.length >= 3) loops.push(simp);
      }
    }
  }
  return loops;
}

// 모델의 1층 바닥 외곽을 건물 로컬 좌표계(회전 정렬)에서 추출한다:
// · minY+0.03만 보던 기존 방식과 달리 1층 벽면 대역(바닥 기준 -0.8m~+3.2m)을 모아
//   지하 계단·보도판이 있어도 본관 외곽을 놓치지 않는다.
// · L자/U자 아파트나 여러 동이 합쳐진 모델(Community_north/south)은 동/날개별 연결 섬으로
//   나눠 중정이나 도로를 가로지르는 가짜 벽이 생기지 않게 한다.
function modelGroundFootprints(model, baseWorldY, rotY, originX, originZ) {
  model.updateMatrixWorld(true);
  const W = WORLD_SCALE;
  const CELL = 1.0 * W;
  const SAMPLE_STEP = CELL * 0.5;
  const vA = new THREE.Vector3();
  const vB = new THREE.Vector3();
  const vC = new THREE.Vector3();
  const im = new THREE.Matrix4();
  const mw = new THREE.Matrix4();

  const cos = Math.cos(rotY), sin = Math.sin(rotY);
  const toLocal = (wx, wz) => {
    const dx = wx - originX, dz = wz - originZ;
    return [dx * cos - dz * sin, dx * sin + dz * cos];
  };
  const toWorld = (lx, lz) => [
    originX + lx * cos + lz * sin,
    originZ - lx * sin + lz * cos,
  ];

  let minY = Infinity, maxY = -Infinity;
  const bandLo = baseWorldY - 0.8 * W;
  const bandHi = baseWorldY + 3.2 * W;
  const grid = new Map();
  const fallbackPts = [];

  const addLocalPt = (lx, lz) => {
    const ix = Math.floor(lx / CELL);
    const iz = Math.floor(lz / CELL);
    const key = `${ix},${iz}`;
    let cell = grid.get(key);
    if (!cell) {
      cell = { minX: lx, maxX: lx, minZ: lz, maxZ: lz, pts: [[lx, lz]] };
      grid.set(key, cell);
    } else {
      if (lx < cell.minX) cell.minX = lx;
      if (lx > cell.maxX) cell.maxX = lx;
      if (lz < cell.minZ) cell.minZ = lz;
      if (lz > cell.maxZ) cell.maxZ = lz;
      if (cell.pts.length < 4) cell.pts.push([lx, lz]);
    }
  };

  const sampleEdge = (ax, az, bx, bz) => {
    const len = Math.hypot(bx - ax, bz - az);
    const steps = Math.max(1, Math.min(200, Math.ceil(len / SAMPLE_STEP)));
    for (let k = 0; k <= steps; k++) {
      const t = k / steps;
      addLocalPt(ax + (bx - ax) * t, az + (bz - az) * t);
    }
  };

  model.traverse((o) => {
    if (!o.isMesh || !o.visible || o.userData._nbEnvProp || !o.geometry || !o.geometry.attributes.position) return;
    const pos = o.geometry.attributes.position;
    const idx = o.geometry.index ? o.geometry.index.array : null;
    const triCount = idx ? Math.floor(idx.length / 3) : Math.floor(pos.count / 3);
    const mats = [];
    if (o.isInstancedMesh) {
      const cnt = Math.min(o.count, 300);
      for (let k = 0; k < cnt; k++) {
        o.getMatrixAt(k, im);
        mats.push(new THREE.Matrix4().multiplyMatrices(o.matrixWorld, im));
      }
    } else {
      mats.push(mw.copy(o.matrixWorld));
    }
    for (const m of mats) {
      // 전체 높이(minY/maxY) 파악 — 지하층(y < 0) 깊이 판정에도 사용
      const vStep = Math.max(1, Math.floor(pos.count / 1500));
      for (let i = 0; i < pos.count; i += vStep) {
        vA.fromBufferAttribute(pos, i).applyMatrix4(m);
        if (vA.y < minY) minY = vA.y;
        if (vA.y > maxY) maxY = vA.y;
        fallbackPts.push(vA.x, vA.y, vA.z);
      }
      // 1층 대역(-0.8m~+3.2m)에 걸치는 삼각형의 변을 0.5m 간격으로 래스터화해
      // 긴 평면 외벽(꼭짓점이 양 끝에만 있는 벽) 중간이 비어 기둥처럼 쪼개지지 않게 한다.
      const tStep = Math.max(1, Math.floor(triCount / 20000));
      for (let t = 0; t < triCount; t += tStep) {
        const ia = idx ? idx[t * 3] : t * 3;
        const ib = idx ? idx[t * 3 + 1] : t * 3 + 1;
        const ic = idx ? idx[t * 3 + 2] : t * 3 + 2;
        vA.fromBufferAttribute(pos, ia).applyMatrix4(m);
        vB.fromBufferAttribute(pos, ib).applyMatrix4(m);
        vC.fromBufferAttribute(pos, ic).applyMatrix4(m);
        const tMinY = Math.min(vA.y, vB.y, vC.y);
        const tMaxY = Math.max(vA.y, vB.y, vC.y);
        if (tMaxY < bandLo || tMinY > bandHi) continue;
        const [ax, az] = toLocal(vA.x, vA.z);
        const [bx, bz] = toLocal(vB.x, vB.z);
        const [cx, cz] = toLocal(vC.x, vC.z);
        sampleEdge(ax, az, bx, bz);
        sampleEdge(bx, bz, cx, cz);
        sampleEdge(cx, cz, ax, az);
      }
    }
  });

  if (!fallbackPts.length) return { loops: [], minY: baseWorldY, maxY: baseWorldY };

  if (grid.size < 3) {
    const th = minY + 4.5 * W;
    for (let i = 0; i < fallbackPts.length; i += 3) {
      if (fallbackPts[i + 1] <= th) {
        const [lx, lz] = toLocal(fallbackPts[i], fallbackPts[i + 2]);
        addLocalPt(lx, lz);
      }
    }
  }
  if (!grid.size) return { loops: [], minY, maxY };

  const visited = new Set();
  const components = [];
  for (const startKey of grid.keys()) {
    if (visited.has(startKey)) continue;
    const queue = [startKey];
    visited.add(startKey);
    const compCells = new Set();
    const compPts = [];
    let cMinX = Infinity, cMaxX = -Infinity, cMinZ = Infinity, cMaxZ = -Infinity;
    while (queue.length) {
      const k = queue.pop();
      compCells.add(k);
      const cell = grid.get(k);
      if (cell.minX < cMinX) cMinX = cell.minX;
      if (cell.maxX > cMaxX) cMaxX = cell.maxX;
      if (cell.minZ < cMinZ) cMinZ = cell.minZ;
      if (cell.maxZ > cMaxZ) cMaxZ = cell.maxZ;
      for (const p of cell.pts) compPts.push(p);
      const [ix, iz] = k.split(",").map(Number);
      for (let dx = -1; dx <= 1; dx++) {
        for (let dz = -1; dz <= 1; dz++) {
          if (dx === 0 && dz === 0) continue;
          const nk = `${ix + dx},${iz + dz}`;
          if (grid.has(nk) && !visited.has(nk)) {
            visited.add(nk);
            queue.push(nk);
          }
        }
      }
    }
    components.push({ cells: compCells, pts: compPts, minX: cMinX, maxX: cMaxX, minZ: cMinZ, maxZ: cMaxZ });
  }
  const maxCells = Math.max(...components.map((c) => c.cells.size));
  const loops = [];
  for (const comp of components) {
    // 가로등·간판 기둥 같은 아주 작은 파편은 본관 섬이 따로 있을 때 건너뛴다
    if (comp.cells.size < 4 && maxCells >= 16) continue;
    if (comp.pts.length < 3) continue;
    const hullLocal = convexHull2D(comp.pts);
    if (hullLocal.length < 3) continue;
    const hullArea = polygonArea2D(hullLocal);
    const gridArea = comp.cells.size * CELL * CELL;
    // 볼록 껍질이 실제 점유 면적보다 크게 부풀면(L자·U자형 건물) 직교 격자 외곽을 사용해 빈 마당을 가리지 않는다
    if (comp.cells.size >= 12 && hullArea > gridArea * 1.35) {
      const bLoops = traceGridBoundaryLoops(comp.cells, CELL);
      if (bLoops.length) {
        // 가장 큰 외곽 루프만(내부 안마당·빈 방 구멍은 제외) 사용하고 실제 벽 범위 안으로 클램프
        bLoops.sort((a, b) => polygonArea2D(b) - polygonArea2D(a));
        const clamped = bLoops[0].map(([lx, lz]) => [
          Math.max(comp.minX, Math.min(comp.maxX, lx)),
          Math.max(comp.minZ, Math.min(comp.maxZ, lz)),
        ]);
        loops.push(clamped.map(([lx, lz]) => toWorld(lx, lz)));
        continue;
      }
    }
    loops.push(hullLocal.map(([lx, lz]) => toWorld(lx, lz)));
  }
  return { loops, minY, maxY };
}

function hullOverlapsRoad(hull) {
  const step = 0.05;
  for (let i = 0; i < hull.length; i++) {
    const a = hull[i], b = hull[(i + 1) % hull.length];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const n = Math.max(1, Math.ceil(len / step));
    for (let k = 0; k < n; k++) {
      const t = k / n;
      if (pointOnRoad(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, null, -0.02)) return true;
    }
  }
  return false;
}

let buildingSkirtMaterial = null;
function getBuildingSkirtMaterial() {
  if (buildingSkirtMaterial) return buildingSkirtMaterial;
  // 한국 언덕 아파트·교회·상가 하부 석재/콘크리트 기단 느낌의 은은한 블록 텍스처
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const g = c.getContext("2d");
  g.fillStyle = "#b5b2aa";
  g.fillRect(0, 0, 256, 256);
  const rows = 4, cols = 4, rh = 256 / rows, cw = 256 / cols;
  for (let r = 0; r < rows; r++) {
    const xOff = (r % 2) * (cw / 2);
    for (let col = -1; col <= cols; col++) {
      const tone = ((r * 13 + (col + 2) * 29) % 7) - 3;
      const v = 176 + tone * 3;
      g.fillStyle = `rgb(${v},${v - 2},${v - 6})`;
      g.fillRect(col * cw + xOff + 1, r * rh + 1, cw - 2, rh - 2);
    }
  }
  g.strokeStyle = "rgba(75, 72, 66, 0.32)";
  g.lineWidth = 2;
  for (let r = 0; r <= rows; r++) {
    g.beginPath(); g.moveTo(0, r * rh); g.lineTo(256, r * rh); g.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  buildingSkirtMaterial = new THREE.MeshStandardMaterial({
    map: tex,
    roughness: 0.92,
    metalness: 0.02,
    side: THREE.DoubleSide,
  });
  return buildingSkirtMaterial;
}

function isParkHillsApartmentPlace(place) {
  if (!place || ROAD_LEVEL_PLACE_IDS.has(place.id)) return false;
  if (place.name && /(?:금호파크힐스|커뮤니티)/.test(place.name)) return true;
  if (place.model && /(?:금파힐\d|금파힐통합|Community|커뮤니티)/i.test(place.model)) return true;
  return false;
}

function isParkHillsCommunityComplex(place) {
  if (!place) return false;
  return /(?:금파힐(?:커뮤니티|통합|\d{6,})|Community|커뮤니티)/i.test(place.model || "") || /(?:커뮤니티)/.test(place.name || "");
}

let parkHillsSkirtMaterial = null;
function getParkHillsSkirtMaterial() {
  if (parkHillsSkirtMaterial) return parkHillsSkirtMaterial;
  // 금호파크힐스 1~3층 검정(다크 차콜) 화강석 판넬 외벽과 동일한 스타일의 기단 텍스처
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const g = c.getContext("2d");
  // 어두운 줄눈 배경
  g.fillStyle = "#1b1f24";
  g.fillRect(0, 0, 256, 256);
  const rows = 5, cols = 3, rh = 256 / rows, cw = 256 / cols;
  for (let r = 0; r < rows; r++) {
    for (let col = 0; col < cols; col++) {
      const tone = ((r * 17 + col * 31) % 7) - 3;
      const rv = 47 + tone;
      const gv = 52 + tone;
      const bv = 58 + tone;
      const x = Math.round(col * cw) + 1;
      const y = Math.round(r * rh) + 1;
      const w = Math.round((col + 1) * cw) - x - 1;
      const h = Math.round((r + 1) * rh) - y - 1;
      g.fillStyle = `rgb(${rv},${gv},${bv})`;
      g.fillRect(x, y, w, h);
      // 1~3층 화강석 특유의 상단 미세 하이라이트 엣지
      g.fillStyle = "rgba(116, 125, 136, 0.28)";
      g.fillRect(x, y, w, 1);
      // 은은한 화강석 미세 입자
      for (let s = 0; s < 14; s++) {
        const hash = (r * 73 + col * 41 + s * 97) % 1009;
        const sx = x + 2 + (hash % Math.max(1, w - 4));
        const sy = y + 2 + ((hash * 7) % Math.max(1, h - 4));
        g.fillStyle = s % 2 === 0 ? "rgba(95, 104, 114, 0.18)" : "rgba(22, 25, 29, 0.24)";
        g.fillRect(sx, sy, 2, 2);
      }
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  parkHillsSkirtMaterial = new THREE.MeshStandardMaterial({
    map: tex,
    roughness: 0.72,
    metalness: 0.04,
    side: THREE.DoubleSide,
  });
  return parkHillsSkirtMaterial;
}

// 외곽 루프를 따라 실제 지형보다 위에 떠 있는(내리막) 변마다 지형 아래(-1.2m)까지 기단 벽을 세운다
// skirtTopOffset: group 로컬 Y 기준 기단 상단(지하층이 없는 모델은 +0.05m, 지하 1~2층이 y<0으로 디자인된 모델은 지하 하단 +0.05m)
function buildFoundationSkirtMesh(loops, baseY, skipRoadSegs = false, skirtMat = null, skirtTopOffset = 0.05 * WORLD_SCALE) {
  const W = WORLD_SCALE;
  const SEG_STEP = 2.0 * W; // 2m마다 지형 높이를 촘촘히 샘플링해 긴 벽 중간이 뜨지 않게
  const TILE = 3.0 * W; // 3m×3m 석재 기단 무늬 반복
  const yTop = skirtTopOffset;
  const verts = [];
  const uvs = [];
  for (const loop of loops) {
    let uDist = 0;
    for (let i = 0; i < loop.length; i++) {
      const a = loop[i], b = loop[(i + 1) % loop.length];
      const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (len < 1e-4) continue;
      const steps = Math.max(1, Math.ceil(len / SEG_STEP));
      for (let k = 0; k < steps; k++) {
        const t0 = k / steps, t1 = (k + 1) / steps;
        const x0 = a[0] + (b[0] - a[0]) * t0, z0 = a[1] + (b[1] - a[1]) * t0;
        const x1 = a[0] + (b[0] - a[0]) * t1, z1 = a[1] + (b[1] - a[1]) * t1;
        const segLen = len / steps;
        if (skipRoadSegs && pointOnRoad((x0 + x1) * 0.5, (z0 + z1) * 0.5, null, -0.02)) {
          uDist += segLen;
          continue;
        }
        const ty0 = getTerrainY(x0, z0);
        const ty1 = getTerrainY(x1, z1);
        const gap0 = (baseY + yTop) - ty0;
        const gap1 = (baseY + yTop) - ty1;
        if (Math.max(gap0, gap1) > 0.07 * W) {
          // 지형 아래 1.2m까지 넉넉히 묻어 가파른 경사면에서도 틈이 안 생기게
          const yBot0 = Math.min(yTop - 0.1 * W, ty0 - baseY - 1.2 * W);
          const yBot1 = Math.min(yTop - 0.1 * W, ty1 - baseY - 1.2 * W);
          const u0 = uDist / TILE, u1 = (uDist + segLen) / TILE;
          const vTop = 0;
          const vBot0 = (yTop - yBot0) / TILE;
          const vBot1 = (yTop - yBot1) / TILE;
          verts.push(
            x0, yTop, z0, x0, yBot0, z0, x1, yTop, z1,
            x1, yTop, z1, x0, yBot0, z0, x1, yBot1, z1
          );
          uvs.push(
            u0, vTop, u0, vBot0, u1, vTop,
            u1, vTop, u0, vBot0, u1, vBot1
          );
        }
        uDist += segLen;
      }
    }
  }
  if (!verts.length) return null;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(verts, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  geo.computeVertexNormals();
  const mesh = new THREE.Mesh(geo, skirtMat || getBuildingSkirtMaterial());
  mesh.receiveShadow = true;
  mesh.castShadow = true;
  return mesh;
}

function settleBuildingBase(entry, model) {
  if (entry.place.terrain === "baked") return; // 단차가 들어간 모델은 자기 바닥 그대로(받침벽·발판을 덧대지 않는다)
  const terrainY = entry.terrainY || 0;
  if (entry.baseDecided === "low") {
    model.position.y += -0.01 - DEFAULT_MODEL_Y_LIFT;
    return;
  }
  if (entry.baseDecided === "raised") return;

  const W = WORLD_SCALE;
  const baseWorldY = entry.group.position.y;
  const rotY = entry.place.rotationDeg != null ? THREE.MathUtils.degToRad(entry.place.rotationDeg) : entry.rotY;
  const { loops, minY, maxY } = modelGroundFootprints(model, baseWorldY, rotY, entry.px, entry.pz);
  if (!loops.length) {
    entry.baseDecided = "raised";
    return;
  }

  const isParkHills = isParkHillsApartmentPlace(entry.place);
  let lx0 = Infinity, lx1 = -Infinity, lz0 = Infinity, lz1 = -Infinity;
  for (const loop of loops) {
    for (const [x, z] of loop) {
      if (x < lx0) lx0 = x; if (x > lx1) lx1 = x;
      if (z < lz0) lz0 = z; if (z > lz1) lz1 = z;
    }
  }
  const footprintSpan = Math.max(lx1 - lx0, lz1 - lz0);
  // 금호파크힐스 개별 동(커뮤니티 통합 초대형 블록 제외)은 오르막 땅에 1층과 출입문이 묻히지 않도록
  // 건물 외곽이 닿는 가장 높은 지형 위로 올리고, 아래 빈 공간 전체를 1~3층과 동일한 검정 화강석 기단으로 채운다.
  const isParkHillsSingleDong = isParkHills && !isParkHillsCommunityComplex(entry.place) && footprintSpan <= 90 * W;
  const anchor1FXZ = model.userData?._nbAnchor1FXZ || null;

  // 도로에 걸치는 건물은 보도 턱(baseLift)만 낮춰 도로가 덮이지 않게 하되,
  // 예전처럼 여기서 바로 return하지 않고 아래에서 내리막 기단 벽까지 반드시 세워 공중에 뜨지 않게 한다!
  const isRoadGate = ROAD_LEVEL_PLACE_IDS.has(entry.place.id);
  const overlapsRoad = !isRoadGate && !isParkHillsSingleDong && !anchor1FXZ && loops.some((hull) => hullOverlapsRoad(hull));
  if (overlapsRoad) {
    entry.baseDecided = "low";
    entry.group.position.y = terrainY + entry.groundY;
    model.position.y += -0.01 - DEFAULT_MODEL_Y_LIFT;
  } else {
    entry.baseDecided = "raised";
  }

  // GLB 안에 1층 출입구 기준 노드(Anchor_1F / Entrance_1F / Ground_1F 등)가 명시돼 있으면
  // 해당 출입구 자리의 실제 지형 높이에 1층 바닥을 정확히 맞춘다(지하 1~2층은 내리막에서만 자연 노출).
  if (anchor1FXZ) {
    const autoBaseY = getTerrainY(anchor1FXZ[0], anchor1FXZ[1]) + 0.02 * W;
    entry.autoBaseY = autoBaseY;
    entry.group.position.y = autoBaseY + entry.groundY;
  } else if (isParkHillsSingleDong) {
    const centerSi = shapeIndexAt(entry.px, entry.pz);
    const onParkHillsDeck = centerSi >= 0 && terrainShapes[centerSi].name.includes("금파힐 커뮤니티");
    const centerTy = getTerrainY(entry.px, entry.pz);
    let minEdgeTy = centerTy;
    let maxEdgeTy = centerTy;
    const sampleStep = 2.0 * W;
    const considerTy = (sx, sz) => {
      if (onParkHillsDeck) {
        const si = shapeIndexAt(sx, sz);
        if (si < 0 || !terrainShapes[si].name.includes("금파힐 커뮤니티")) return;
      }
      const ty = getTerrainY(sx, sz);
      if (onParkHillsDeck && Math.abs(ty - centerTy) > 4.2 * W) return; // 인접 6m 단차·바깥 언덕 무시
      if (ty < minEdgeTy) minEdgeTy = ty;
      if (ty > maxEdgeTy) maxEdgeTy = ty;
    };
    for (const loop of loops) {
      let cx = 0, cz = 0;
      for (let i = 0; i < loop.length; i++) {
        const a = loop[i], b = loop[(i + 1) % loop.length];
        cx += a[0]; cz += a[1];
        const len = Math.hypot(b[0] - a[0], b[1] - a[1]);
        const steps = Math.max(1, Math.ceil(len / sampleStep));
        for (let k = 0; k <= steps; k++) {
          const t = k / steps;
          considerTy(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t);
        }
      }
      if (loop.length) {
        considerTy(cx / loop.length, cz / loop.length);
      }
    }
    // 평탄 데크(남측 109~112·116동)는 데크 상면(+0.05m)에 1층(y=0)이 바로 밀착되게 맞추고,
    // 경사 구간(101·113·114·115동 등)은 오르막 1층·필로티가 묻히지 않으면서도 내리막 단차가 과하게
    // 튀지 않도록 중심 고도와 오르막 고도를 부드럽게 절충(상단 대비 최대 0.65m 이내)한다.
    const slopeSpan = maxEdgeTy - minEdgeTy;
    const targetGroundY = slopeSpan <= 0.3 * W
      ? centerTy
      : Math.max(centerTy + (maxEdgeTy - centerTy) * 0.65, maxEdgeTy - 0.65 * W);
    const autoBaseY = targetGroundY + (onParkHillsDeck ? 0.12 * W : 0.05 * W);
    entry.autoBaseY = autoBaseY;
    entry.group.position.y = autoBaseY + entry.groundY;
  }

  // 지하철 출구(신금호역)·버스정류장처럼 키가 낮은 소형 구조물(높이 ≤ 6m)이 경사지에 놓였으면
  // 중심 고도보다 살짝 낮춰 출입구가 인도에 자연스럽게 밀착되도록 보정한다(사용자 수동 y 지정이 없을 때)
  const modelH = maxY - minY;
  if (!entry.place.y && !anchor1FXZ && !isParkHillsSingleDong && modelH > 0 && modelH <= 6.0 * W && !isRoadGate) {
    let minEdgeTy = Infinity;
    for (const loop of loops) {
      for (const [x, z] of loop) minEdgeTy = Math.min(minEdgeTy, getTerrainY(x, z));
    }
    if (Number.isFinite(minEdgeTy) && entry.group.position.y - minEdgeTy > 0.35 * W) {
      entry.group.position.y = minEdgeTy + (entry.group.position.y - minEdgeTy) * 0.45;
    }
  }
  if (entry.autoBaseY == null) {
    entry.autoBaseY = entry.group.position.y - entry.groundY;
  }

  const finalBaseY = entry.group.position.y;
  if (!entry.skirtBuilt) {
    entry.skirtBuilt = true;
    // 모델 자체에 지하 1~2층(y < -0.5m)이 디자인되어 있으면 그 지하 외벽을 덮지 않고,
    // 경사가 모델의 지하 하단(modelBottomLocalY)보다도 더 깊게 내려갈 때만 그 아래부터 기단을 이어 붙인다.
    const modelBottomLocalY = minY - baseWorldY;
    const skirtTopOffset = modelBottomLocalY < -0.5 * W ? modelBottomLocalY + 0.05 * W : 0.05 * W;
    const skirtMat = isParkHills ? getParkHillsSkirtMaterial() : getBuildingSkirtMaterial();
    const skirt = buildFoundationSkirtMesh(loops, finalBaseY, isRoadGate, skirtMat, skirtTopOffset);
    if (skirt) {
      entry.group.add(skirt);
    }
    if (!overlapsRoad && !isRoadGate && !isParkHillsSingleDong && finalBaseY > terrainY && finalBaseY - terrainY <= 0.5 * W && shapeIndexAt(entry.px, entry.pz) < 0) {
      loops.forEach((hull) => addPolyPlatform(hull, finalBaseY - terrainY));
    }
  }
}

// 건물 모델은 작은 조각(메시)이 수십~수백 개라 조각마다 그리기 명령이 하나씩 나간다(멀리 보면 1000번 넘게).
// 불러올 때 같은 재질을 쓰는 조각들을 하나로 합쳐서 그리기 명령 수를 크게 줄인다. 압축(quantize)된
// 정점은 그대로 합치면 범위가 잘리므로, 먼저 보통 숫자(Float32)로 풀고 조각 위치를 정점에 구워 넣는다.
const ATTR_GETTERS = ["getX", "getY", "getZ", "getW"];
function toFloatGeometry(geo) {
  const g = new THREE.BufferGeometry();
  for (const name of Object.keys(geo.attributes)) {
    const a = geo.attributes[name];
    const n = a.itemSize;
    const arr = new Float32Array(a.count * n);
    for (let i = 0; i < a.count; i++) for (let c = 0; c < n; c++) arr[i * n + c] = a[ATTR_GETTERS[c]](i);
    g.setAttribute(name, new THREE.BufferAttribute(arr, n));
  }
  if (geo.index) g.setIndex(new THREE.BufferAttribute(Uint32Array.from(geo.index.array), 1));
  return g;
}
// 도로·차선·보도·옹벽처럼 장면에 바로 붙은 움직이지 않는 조각들을 같은 재질끼리, 가까운 것끼리(약 1km 칸) 한 덩어리로 합친다.
// 도로마다 따로 그리던 조각이 수백 개라 화면 그리기 호출이 많았다(2026-12-06, 우리집 주변 445번).
// 칸으로 나눠 합치는 건 화면 밖 칸은 여전히 통째로 건너뛰게(프러스텀 컬링) 하려는 것.
const STATIC_MERGE_CELL_RAW = 1000;
function mergeStaticSceneMeshes(objects, skip = new Set()) {
  const cell = STATIC_MERGE_CELL_RAW * WORLD_SCALE;
  const groups = new Map();
  const v = new THREE.Vector3();
  objects.forEach((o) => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || o.parent !== scene || o.children.length || skip.has(o)) return;
    if (!o.visible || Array.isArray(o.material) || !o.geometry?.attributes?.position || o.userData.noMerge) return;
    if (o.onBeforeRender !== THREE.Object3D.prototype.onBeforeRender) return;
    const geo = o.geometry;
    if (geo.groups.length > 1 || Object.keys(geo.morphAttributes || {}).length) return;
    o.updateMatrixWorld(true);
    if (o.matrixWorld.determinant() < 0) return;
    if (!geo.boundingSphere) geo.computeBoundingSphere();
    v.copy(geo.boundingSphere.center).applyMatrix4(o.matrixWorld);
    const cx = Math.floor(v.x / cell), cz = Math.floor(v.z / cell);
    const key = `${o.material.uuid}|${o.castShadow ? 1 : 0}${o.receiveShadow ? 1 : 0}|${o.renderOrder}|${o.frustumCulled ? 1 : 0}|${Object.keys(geo.attributes).sort().join(",")}|${cx},${cz}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(o);
  });
  let before = 0, after = 0;
  groups.forEach((meshes) => {
    before += meshes.length;
    if (meshes.length < 2) { after += meshes.length; return; }
    const mixed = meshes.some((m) => m.geometry.index) && meshes.some((m) => !m.geometry.index);
    const geos = meshes.map((m) => {
      let g = toFloatGeometry(m.geometry);
      if (mixed && g.index) { const ng = g.toNonIndexed(); g.dispose(); g = ng; }
      g.applyMatrix4(m.matrixWorld);
      return g;
    });
    const merged = mergeGeometries(geos, false);
    geos.forEach((g) => g.dispose());
    if (!merged) { after += meshes.length; return; }
    merged.computeBoundingSphere();
    merged.computeBoundingBox();
    const m0 = meshes[0];
    const mesh = new THREE.Mesh(merged, m0.material);
    mesh.castShadow = m0.castShadow;
    mesh.receiveShadow = m0.receiveShadow;
    mesh.renderOrder = m0.renderOrder;
    mesh.frustumCulled = m0.frustumCulled;
    mesh.userData = { ...m0.userData, mergedStatic: meshes.length };
    scene.add(mesh);
    meshes.forEach((m) => { scene.remove(m); m.geometry.dispose(); });
    after += 1;
  });
  return { before, after };
}
// 건물 GLB는 색만 다른 단색 재질이 수십 개라(재질마다 그리기 1번) 합쳐도 호출이 줄지 않았다.
// 무늬(텍스처)·투명도 없는 단색 재질은 그 색을 꼭짓점 색으로 옮기고, 모델마다 공용 재질 하나로 바꿔 한 번에 그리게 한다(2026-12-06).
const BAKE_MAP_KEYS = ["map", "alphaMap", "normalMap", "bumpMap", "roughnessMap", "metalnessMap", "emissiveMap", "aoMap", "lightMap", "envMap", "displacementMap", "specularMap"];
function bakeModelSolidColors(model) {
  const shared = new Map();
  const col = new THREE.Color();
  model.traverse((o) => {
    if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || Array.isArray(o.material) || !o.geometry?.attributes?.position) return;
    const m = o.material;
    if (!m || !(m.isMeshStandardMaterial || m.isMeshLambertMaterial || m.isMeshPhongMaterial) || m.isMeshPhysicalMaterial) return;
    if (m.transparent || m.opacity < 1 || m.alphaTest > 0 || m.wireframe || m.onBeforeCompile !== THREE.Material.prototype.onBeforeCompile) return;
    if (BAKE_MAP_KEYS.some((k) => m[k])) return;
    if (m.defines && Object.keys(m.defines).some((k) => k !== "STANDARD" && k !== "NB_TERRAIN_BAKED")) return;
    if (Object.keys(o.geometry.morphAttributes || {}).length) return;
    const em = m.emissive ? m.emissive.getHex() : 0;
    const key = `${m.type}|${(m.roughness ?? 1).toFixed(2)}|${(m.metalness ?? 0).toFixed(2)}|${m.side}|${m.flatShading ? 1 : 0}|${em}|${(m.emissiveIntensity ?? 1).toFixed(2)}|${m.depthWrite ? 1 : 0}|${m.polygonOffset ? m.polygonOffsetFactor + "," + m.polygonOffsetUnits : ""}|${Object.keys(m.defines || {}).sort().join(",")}`;
    let sm = shared.get(key);
    if (!sm) {
      sm = m.clone();
      sm.color.setRGB(1, 1, 1);
      sm.vertexColors = true;
      sm.name = "nb_baked_" + shared.size;
      shared.set(key, sm);
    }
    const g = o.geometry.clone();
    const pos = g.attributes.position;
    const old = m.vertexColors ? g.attributes.color : null;
    const arr = new Float32Array(pos.count * 3);
    col.copy(m.color);
    for (let i = 0; i < pos.count; i++) {
      let r = col.r, gg = col.g, b = col.b;
      if (old) { r *= old.getX(i); gg *= old.getY(i); b *= old.getZ(i); }
      arr[i * 3] = r; arr[i * 3 + 1] = gg; arr[i * 3 + 2] = b;
    }
    g.setAttribute("color", new THREE.BufferAttribute(arr, 3));
    o.geometry = g;
    o.material = sm;
  });
  return shared.size;
}
function mergeModelMeshes(model, opts = {}) {
  model.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(model.matrixWorld).invert();
  const groups = new Map();
  const includeWalkable = !!opts.includeWalkable;
  if (opts.bakeColors !== false) bakeModelSolidColors(model);
  model.traverse((o) => {
    if (!o.isMesh || !o.visible || o.userData._nbEnvProp || (!includeWalkable && o.userData._nbWalkPrio) || o.isInstancedMesh || o.isSkinnedMesh || Array.isArray(o.material) || !o.geometry?.attributes?.position) return;
    // 거울처럼 뒤집힌 조각은 합치면 면 방향이 뒤집혀 안 보일 수 있어서 그대로 둔다
    if (new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld).determinant() < 0) return;
    if (Object.keys(o.geometry.morphAttributes || {}).length) return;
    const geo = o.geometry;
    const key = `${o.material.uuid}|${o.castShadow ? 1 : 0}|${o.receiveShadow ? 1 : 0}|${Object.keys(geo.attributes).sort().join(",")}|${geo.index ? "i" : "n"}`;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(o);
  });
  let before = 0, after = 0;
  groups.forEach((meshes) => {
    before += meshes.length;
    if (meshes.length < 2) { after += meshes.length; return; }
    const geos = meshes.map((m) => {
      const g = toFloatGeometry(m.geometry);
      g.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld));
      return g;
    });
    const merged = mergeGeometries(geos, false);
    geos.forEach((g) => g.dispose());
    if (!merged) { after += meshes.length; return; }
    const mesh = new THREE.Mesh(merged, meshes[0].material);
    mesh.castShadow = meshes[0].castShadow;
    mesh.receiveShadow = meshes[0].receiveShadow;
    model.add(mesh);
    meshes.forEach((m) => m.parent && m.parent.remove(m));
    after += 1;
  });
  return { before, after };
}

// 모델 GLB 안에 건물과 함께 구워져 있는 평면 바닥판·주차장·보도·차선 타일 등을 자동으로 숨기고,
// 그 위에 놓인 외부 소품(가로수·조경수·주차 차량·볼라드·울타리·화단·옹벽 등)을 실제 경사 지형에 밀착시킨다.
// 이렇게 하면 경사지에서 평면 바닥판이 공중에 뜨거나 지형을 뚫는 현상이 사라지고,
// settleBuildingBase()의 석재 기단 벽이 넓은 마당이 아닌 실제 건물 외벽 아래에만 깔끔하게 생성된다.
const ENV_FLAT_HIDE_RE = /^(?:Preview_FlatSitePad|Flat_Sidewalk_Slab|Flat_ChurchSidewalk_Slab|Forecourt_GraniteSidewalkSlab|Compact_Flat_Sidewalk(?:_Slab)?|Compact_Flat_TiledSidewalk|Compact_Flat_GroundPad|Compact_Front_Sidewalk|Compact_ResidentialBlock_GroundSlab|Compact_Lot_BasePad|Compact_East_Sidewalk|Compact_South_AlleyApron|SiteEnv_ApartmentDeck_Base|Yard_TightPolygon_Slab|SiteGround_YellowBoundary_Slab|Merged_Block_BasePad|Block_BaseApron|SW_CustomerParking_Asphalt|North_Parking_Deck|West_Parking_Driveway|Env_FireLaneMarking|Alley_Between_B3_B4|Merged_GreenAlleyFloor|Merged_Ground_InnerAlley|Merged_Ground_AlleyStripe|Merged_Inner_Alleys|Merged_Park_(?:White)?Lines|Merged_Driveway_YellowStripes|Merged_Sidewalk_Curbs|Merged_Tactile_Blocks|West_Haengdangro1gil_AlleyStrip|East_Haengdangro3gil_AlleyStrip|South_Sidewalk|East_Sidewalk|South_Patterned_Sidewalk|Sidewalk_(?:West|East|South|NE_Front|SE_Edge|NW_Alley)|Road_(?:East_RedSchoolZone|West_Asphalt|South_Alley)|Merged_(?:Env|Preview|Yard)_(?:SiteBase|SiteSlab|SiteAsphalt|YardAsphalt|CourtyardAsphalt|DrivewayAsphalt|Sidewalks?|NorthSidewalk|EastSidewalk|MainApron|WestApron|Alleys?|AlleyFloor|AlleyYellow|AlleyBlack|HaengdangAlley|EastWalk|InvertedLBase|BrickPaver|Walkway|Grass|YellowBorder|ParkLines|NoPark\w*|Crosswalk|Tactile|Curbs?|DiagonalCurb|NorthCurb))$/i;
const ENV_PROP_PER_VERTEX_RE = /(?:Guardrail|WoodFence|IronFence|WroughtFence|Park_Fence|FencePosts|LowWallBase|Retain(?:ing)?Wall|RetainCap|WhiteSignWall|StarWall_|WSWBrickWall|WSWBrickCap|Planters?|PlanterSoil|Env_Soil|Playground_EPDM_SafetyFloor|14Bay_ParkingCanopy_Roof|Canopy_Steel)/i;
const ENV_PROP_CLUSTER_RE = /(?:Trunks?|Leaf\w*|Leaves\w*|Pines?|Ginkgo|Zelkova|Foliage\w*|Shrubs?|Bushes|Azalea\w*|Conifers?|Bollards?|BollardRef\w*|TrafficCones|ConeBases|Barrier_|North_Cones|Bench\w*|Sculpture|Reflectors|Poles?|PoleBlue|PoleArms|YardSign_Posts|Car_|Cars_|ParkedCar_|ShuttleVan_|Play_(?:Blue|Yellow|Orange|Green|Chains|WoodBench|Tree|Leaf))/i;
const ENV_PROP_EXCLUDE_RE = /(?:Roof|Balc|Terrace|2F|3F|4F|5F|Upper|Garage|Piloti|Indoor|Interior|West_Pot)/i;
const ENV_GROUP_RE = /(?:Env|Preview|Yard|Sidewalk|Trees|Curated_Trees|Playground|FlatGround|CompactGround|CompactSiteBase|SiteGround|AlleyGround|CustomerParking_Wall)/i;
const ENV_NAMED_PROP_PREFIX_RE = /^(?:Merged_(?:Env|Preview|Yard|Tree|Trees|Ginkgo|Zelkova|Car|Cars|ParkedCar|ShuttleVan|Sidewalk|Play|Barrier|North_Cones|Park_Fence|SE_Retain|SW_Retain|SW_FrontPlanter|SW_PlanterSoil|SW_Shrubs|Planter_Shrubs|StarWall_|Canopy_Steel)|SE_SplitBlock_RetainingWall|NE_BlueStar_RetainingWall|West_Driveway_RetainingWall|SW_Parking_WhiteSignWall|North_14Bay_ParkingCanopy_Roof|Playground_EPDM_SafetyFloor|YardSign_Posts)/i;

function computeMeshWorldBox(mesh) {
  const box = new THREE.Box3();
  const pos = mesh.geometry?.attributes?.position;
  if (!pos) return box;
  const v = new THREE.Vector3();
  if (mesh.isInstancedMesh) {
    const localBox = new THREE.Box3();
    const step = Math.max(1, Math.floor(pos.count / 128));
    for (let i = 0; i < pos.count; i += step) {
      v.fromBufferAttribute(pos, i);
      localBox.expandByPoint(v);
    }
    const im = new THREE.Matrix4();
    const mw = new THREE.Matrix4();
    const corners = [
      new THREE.Vector3(localBox.min.x, localBox.min.y, localBox.min.z),
      new THREE.Vector3(localBox.max.x, localBox.min.y, localBox.min.z),
      new THREE.Vector3(localBox.min.x, localBox.max.y, localBox.min.z),
      new THREE.Vector3(localBox.max.x, localBox.max.y, localBox.min.z),
      new THREE.Vector3(localBox.min.x, localBox.min.y, localBox.max.z),
      new THREE.Vector3(localBox.max.x, localBox.min.y, localBox.max.z),
      new THREE.Vector3(localBox.min.x, localBox.max.y, localBox.max.z),
      new THREE.Vector3(localBox.max.x, localBox.max.y, localBox.max.z),
    ];
    for (let k = 0; k < mesh.count; k++) {
      mesh.getMatrixAt(k, im);
      mw.multiplyMatrices(mesh.matrixWorld, im);
      for (const c of corners) {
        v.copy(c).applyMatrix4(mw);
        box.expandByPoint(v);
      }
    }
  } else {
    const step = Math.max(1, Math.floor(pos.count / 512));
    for (let i = 0; i < pos.count; i += step) {
      v.fromBufferAttribute(pos, i).applyMatrix4(mesh.matrixWorld);
      box.expandByPoint(v);
    }
  }
  return box;
}

function preparePlaceEnvCleanup(entry, model, modelScale) {
  if (entry.place.terrain === "baked") return;
  if (ROAD_LEVEL_PLACE_IDS.has(entry.place.id)) return;
  if (entry.place.type === "학교") return;
  if (!modelScale || modelScale <= 0) return;

  model.updateMatrixWorld(true);
  const baseWorldY = entry.group.position.y + model.position.y;
  const items = [];
  let modelMaxRelY = 0;
  let modelMinRelY = 0;

  model.traverse((o) => {
    if (!o.isMesh || !o.visible || !o.geometry?.attributes?.position) return;
    const box = computeMeshWorldBox(o);
    if (box.isEmpty()) return;
    const relMinY = (box.min.y - baseWorldY) / modelScale;
    const relMaxY = (box.max.y - baseWorldY) / modelScale;
    const dx = (box.max.x - box.min.x) / modelScale;
    const dz = (box.max.z - box.min.z) / modelScale;
    const dy = relMaxY - relMinY;
    if (relMaxY > modelMaxRelY) modelMaxRelY = relMaxY;
    if (relMinY < modelMinRelY) modelMinRelY = relMinY;
    const ancNames = [];
    let p = o.parent;
    while (p && p !== model) {
      if (p.name) ancNames.push(p.name);
      p = p.parent;
    }
    items.push({
      mesh: o,
      name: o.name || "",
      ancPath: ancNames.join("/"),
      box,
      relMinY,
      relMaxY,
      dx,
      dy,
      dz,
      inst: !!o.isInstancedMesh,
    });
  });
  if (!items.length) return;

  // 순수 건물 본체 XZ 영역 추정(높이가 충분한 비-환경 구조물 기준)
  const tallThresh = Math.max(2.5, Math.min(12.0, modelMaxRelY * 0.25));
  let bMinX = Infinity, bMaxX = -Infinity, bMinZ = Infinity, bMaxZ = -Infinity;
  for (const it of items) {
    if (it.inst) continue;
    const isEnvish = ENV_GROUP_RE.test(it.ancPath) || ENV_FLAT_HIDE_RE.test(it.name) || ENV_PROP_CLUSTER_RE.test(it.name) || ENV_PROP_PER_VERTEX_RE.test(it.name);
    if (!isEnvish && it.relMaxY > tallThresh) {
      if (it.box.min.x < bMinX) bMinX = it.box.min.x;
      if (it.box.max.x > bMaxX) bMaxX = it.box.max.x;
      if (it.box.min.z < bMinZ) bMinZ = it.box.min.z;
      if (it.box.max.z > bMaxZ) bMaxZ = it.box.max.z;
    }
  }
  const hasBodyBox = bMaxX > bMinX && bMaxZ > bMinZ;
  const bAreaRaw = hasBodyBox ? ((bMaxX - bMinX) / modelScale) * ((bMaxZ - bMinZ) / modelScale) : 0;
  const isUnnamedOrGeneric = (name) => !name || /^Mesh_\d+(?:\.\d+)?$/i.test(name);
  const isKeepFloorName = (name) => /(?:Floor|Deck|Terrace|Landing|Steps|Ramp|Playground|Walkway_1F|Garden_)/i.test(name);
  // 지하 1~2층·옹벽 기단(y < -1.5m)이 이미 설계된 모델(예: 금파힐 111~116동)은
  // 1층 보행 데크·화단·연석이 지하 기단 위에 의도적으로 얹힌 구조이므로 형상 기반 자동 숨김에서 제외한다.
  const hasModeledBasement = modelMinRelY < -1.5;

  let hasBigSlab = false;
  // 1단계: 명시된 평면 바닥/보도/주차장 타일 및 무명 대형 평면 바닥판 숨김
  for (const it of items) {
    const thinGround = it.relMaxY <= 0.45 && it.relMinY >= -0.60 && it.dy <= 0.55;
    const overX = hasBodyBox ? (Math.max(0, bMinX - it.box.min.x) + Math.max(0, it.box.max.x - bMaxX)) / modelScale : 0;
    const overZ = hasBodyBox ? (Math.max(0, bMinZ - it.box.min.z) + Math.max(0, it.box.max.z - bMaxZ)) / modelScale : 0;

    if (!it.inst && thinGround && ENV_FLAT_HIDE_RE.test(it.name)) {
      it.mesh.visible = false;
      it.hidden = true;
      hasBigSlab = true;
    } else if (!it.inst && thinGround && !it.name && /(?:Env_Sidewalk|FlatGround)/i.test(it.ancPath) && Math.max(it.dx, it.dz) >= 4.0) {
      it.mesh.visible = false;
      it.hidden = true;
      hasBigSlab = true;
    } else if (
      !hasModeledBasement &&
      !it.inst &&
      it.relMaxY <= 0.25 &&
      it.relMinY >= -0.45 &&
      it.dy <= 0.35 &&
      it.dx * it.dz >= 40 &&
      Math.max(it.dx, it.dz) >= 8.0 &&
      hasBodyBox &&
      (overX > 2.0 || overZ > 2.0 || it.dx * it.dz > bAreaRaw * 1.15) &&
      !isKeepFloorName(it.name)
    ) {
      it.mesh.visible = false;
      it.hidden = true;
      hasBigSlab = true;
    }
  }

  // 2단계: 대형 바닥판이 숨겨진 모델의 외부 무명 보도/주차선 띠도 함께 숨김
  if (hasBigSlab && hasBodyBox) {
    for (const it of items) {
      if (it.hidden) continue;
      if (!isUnnamedOrGeneric(it.name) && !/(?:YellowDash|ParkLine|Curb|Sidewalk|Asphalt|Alley)/i.test(it.name)) continue;
      if (isKeepFloorName(it.name)) continue;
      const overX = (Math.max(0, bMinX - it.box.min.x) + Math.max(0, it.box.max.x - bMaxX)) / modelScale;
      const overZ = (Math.max(0, bMinZ - it.box.min.z) + Math.max(0, it.box.max.z - bMaxZ)) / modelScale;
      const outside =
        it.box.max.x < bMinX - 0.5 * modelScale ||
        it.box.min.x > bMaxX + 0.5 * modelScale ||
        it.box.max.z < bMinZ - 0.5 * modelScale ||
        it.box.min.z > bMaxZ + 0.5 * modelScale;
      const isFlatPaintLine = it.relMaxY <= 0.05 && it.relMinY >= -0.05 && it.dy <= 0.04 && (outside || overX > 0.5 || overZ > 0.5);
      const isOuterStrip = it.relMaxY <= 0.25 && it.relMinY >= -0.35 && it.dy <= 0.25 && Math.max(it.dx, it.dz) >= 4.0 && (overX > 1.5 || overZ > 1.5 || outside);
      if (isFlatPaintLine || isOuterStrip) {
        it.mesh.visible = false;
        it.hidden = true;
      }
    }
  }

  // 3단계: 숨겨진 바닥판 위에 있던 외부 소품(나무·차량·울타리·화단·옹벽·놀이터 등)에 지형 밀착 태그 부착
  for (const it of items) {
    if (it.hidden) continue;
    const isCanopyAllow = /(?:14Bay_ParkingCanopy_Roof|Canopy_Steel)/i.test(it.name);
    if (!isCanopyAllow && (ENV_PROP_EXCLUDE_RE.test(it.name) || ENV_PROP_EXCLUDE_RE.test(it.ancPath))) continue;
    if (it.relMinY > 4.5) continue;

    const inEnvGroup = ENV_GROUP_RE.test(it.ancPath);
    const isNamedProp = ENV_NAMED_PROP_PREFIX_RE.test(it.name);
    if (inEnvGroup || isNamedProp) {
      if (ENV_PROP_PER_VERTEX_RE.test(it.name)) {
        it.mesh.userData._nbEnvProp = "vertex";
        if (/Playground_EPDM_SafetyFloor/i.test(it.name)) it.mesh.userData._nbEnvYOffset = 0.04;
        continue;
      }
      if (ENV_PROP_CLUSTER_RE.test(it.name)) {
        it.mesh.userData._nbEnvProp = "cluster";
        continue;
      }
    }

    // 무명/일반 이름 모델(극미 101~104 등)에서 건물 본체 완전히 바깥의 가로수·담장·외부 소품 자동 밀착
    if (hasBigSlab && hasBodyBox && isUnnamedOrGeneric(it.name) && it.relMaxY <= 10.0) {
      const margin = 0.6 * modelScale;
      let outside =
        it.box.max.x < bMinX - margin ||
        it.box.min.x > bMaxX + margin ||
        it.box.max.z < bMinZ - margin ||
        it.box.min.z > bMaxZ + margin;
      if (!outside && it.inst) {
        // 건물 양쪽에 흩어진 InstancedMesh(예: 극미102 가로수·주차선)는 인스턴스별 위치가 모두 본체 밖인지 확인
        const im = new THREE.Matrix4();
        const mw = new THREE.Matrix4();
        const wp = new THREE.Vector3();
        outside = it.mesh.count > 0;
        for (let k = 0; k < it.mesh.count; k++) {
          it.mesh.getMatrixAt(k, im);
          mw.multiplyMatrices(it.mesh.matrixWorld, im);
          wp.setFromMatrixPosition(mw);
          if (wp.x >= bMinX - margin && wp.x <= bMaxX + margin && wp.z >= bMinZ - margin && wp.z <= bMaxZ + margin) {
            outside = false;
            break;
          }
        }
      }
      if (outside) {
        if (it.inst && it.relMaxY <= 0.25 && it.relMinY >= -0.35 && it.dy <= 0.25) {
          it.mesh.visible = false;
          it.hidden = true;
        } else if (!it.inst && Math.max(it.dx, it.dz) >= 12.0 && Math.min(it.dx, it.dz) <= 1.2 && it.relMaxY <= 4.5) {
          it.mesh.userData._nbEnvProp = "vertex";
        } else {
          it.mesh.userData._nbEnvProp = "cluster";
        }
      }
    }
  }
}

function snapPlaceEnvPropsToTerrain(entry, model) {
  if (entry.place.terrain === "baked") return;
  if (ROAD_LEVEL_PLACE_IDS.has(entry.place.id)) return;
  if (entry.place.type === "학교") return;

  entry.group.updateMatrixWorld(true);
  const finalBaseY = entry.group.position.y + model.position.y;
  const W = WORLD_SCALE;
  const MIN_SNAP_EPS = 0.03 * W;
  const tmpV = new THREE.Vector3();

  model.traverse((mesh) => {
    const mode = mesh.userData?._nbEnvProp;
    if (!mesh.isMesh || !mesh.visible || !mode || !mesh.geometry?.attributes?.position) return;

    const yExtra = (mesh.userData._nbEnvYOffset || 0) * W;

    if (mesh.isInstancedMesh) {
      const m = new THREE.Matrix4();
      const mw = new THREE.Matrix4();
      const invMesh = mesh.matrixWorld.clone().invert();
      const worldPos = new THREE.Vector3();
      const localPos = new THREE.Vector3();
      let changed = false;
      for (let i = 0; i < mesh.count; i++) {
        mesh.getMatrixAt(i, m);
        mw.multiplyMatrices(mesh.matrixWorld, m);
        worldPos.setFromMatrixPosition(mw);
        const dyWorld = getTerrainY(worldPos.x, worldPos.z) - finalBaseY + yExtra;
        if (Math.abs(dyWorld) >= MIN_SNAP_EPS) {
          worldPos.y += dyWorld;
          localPos.copy(worldPos).applyMatrix4(invMesh);
          m.setPosition(localPos);
          mesh.setMatrixAt(i, m);
          changed = true;
        }
      }
      if (changed) mesh.instanceMatrix.needsUpdate = true;
      return;
    }

    const g = toFloatGeometry(mesh.geometry);
    const pos = g.attributes.position;
    const n = pos.count;
    if (!n) { g.dispose(); return; }
    const pts = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      tmpV.fromBufferAttribute(pos, i).applyMatrix4(mesh.matrixWorld);
      pts[i * 3] = tmpV.x;
      pts[i * 3 + 1] = tmpV.y;
      pts[i * 3 + 2] = tmpV.z;
    }

    let maxAbsDy = 0;
    if (mode === "vertex") {
      for (let i = 0; i < n; i++) {
        const dy = getTerrainY(pts[i * 3], pts[i * 3 + 2]) - finalBaseY + yExtra;
        if (Math.abs(dy) > maxAbsDy) maxAbsDy = Math.abs(dy);
        pts[i * 3 + 1] += dy;
      }
    } else {
      // 연결된 삼각형 섬(개별 나무·차량·볼라드 등) 단위로 같은 높이를 적용해 기울어지지 않게 유지
      const parent = new Int32Array(n);
      for (let i = 0; i < n; i++) parent[i] = i;
      const find = (a) => { while (parent[a] !== a) { parent[a] = parent[parent[a]]; a = parent[a]; } return a; };
      const unite = (a, b) => { a = find(a); b = find(b); if (a !== b) parent[a] = b; };
      const idx = g.index ? g.index.array : null;
      const triCount = idx ? idx.length / 3 : Math.floor(n / 3);
      const posMap = new Map();
      const qScale = 10 / W;
      for (let i = 0; i < n; i++) {
        const key = `${Math.round(pts[i * 3] * qScale)},${Math.round(pts[i * 3 + 1] * qScale)},${Math.round(pts[i * 3 + 2] * qScale)}`;
        const prev = posMap.get(key);
        if (prev !== undefined) unite(i, prev);
        else posMap.set(key, i);
      }
      for (let t = 0; t < triCount; t++) {
        const a = idx ? idx[t * 3] : t * 3;
        const b = idx ? idx[t * 3 + 1] : t * 3 + 1;
        const c = idx ? idx[t * 3 + 2] : t * 3 + 2;
        unite(a, b); unite(b, c);
      }
      const sumX = new Map(), sumZ = new Map(), cnt = new Map();
      for (let i = 0; i < n; i++) {
        const r = find(i);
        sumX.set(r, (sumX.get(r) || 0) + pts[i * 3]);
        sumZ.set(r, (sumZ.get(r) || 0) + pts[i * 3 + 2]);
        cnt.set(r, (cnt.get(r) || 0) + 1);
      }
      const dyMap = new Map();
      cnt.forEach((c, r) => {
        const dy = getTerrainY(sumX.get(r) / c, sumZ.get(r) / c) - finalBaseY + yExtra;
        if (Math.abs(dy) > maxAbsDy) maxAbsDy = Math.abs(dy);
        dyMap.set(r, dy);
      });
      for (let i = 0; i < n; i++) {
        pts[i * 3 + 1] += dyMap.get(find(i)) || 0;
      }
    }

    if (maxAbsDy < MIN_SNAP_EPS) {
      g.dispose();
      return;
    }

    const invMesh = mesh.matrixWorld.clone().invert();
    for (let i = 0; i < n; i++) {
      tmpV.set(pts[i * 3], pts[i * 3 + 1], pts[i * 3 + 2]).applyMatrix4(invMesh);
      pos.setXYZ(i, tmpV.x, tmpV.y, tmpV.z);
    }
    pos.needsUpdate = true;
    g.computeVertexNormals();
    g.computeBoundingBox();
    g.computeBoundingSphere();
    mesh.geometry = g;
  });
}

// 경사 구역(TERRAIN_SHAPES 중 평지가 아닌 곳) 위에 걸치는 모델 조각(금북초 교문 앞 초록 보행로·빨간 길·
// 흰 차선·베이지 계단 보행로·우측 금속 울타리 등, InstancedMesh 포함)을 경사면에 밀착시킨다.
// 좌측 벽돌 담장·교문 기둥처럼 평지 구역 경계에 걸친 조각은 높은 교정 평지를 그대로 유지한다.
// 경사·단차 구역 위에 놓인 건물을 지형에 맞춘다. 대부분은(한진노변상가 등) 건물 "원점" 한 자리만 재서
// 건물 전체를 그대로 들어 올리거나 내려서(모델링된 모양은 안 바꾼다) 앞쪽 기준 높이에 맞춘다 — 전에는
// 정점 하나하나를 그 자리 지형 높이에 밀착시켜서, 건물 앞뒤가 서로 다른 구역에 걸치면 뒷면이 삐죽
// 솟거나 꺼져 보였다(예: 한진노변상가 뒷면이 아파트 앞 단차에 맞춰 들림). 다만 계단·진입로처럼 "건물
// 자체가 경사를 그대로 따라가야" 하는 곳(RAMP_NAME_RE로 이름을 매칭해 둔 구역, 예: 금북초 교문 진입로)
// 은 예전처럼 정점 단위로 경사면에 밀착시킨다 — 그 구역은 건물이 아니라 경사로·계단 자체이기 때문이다.
const RAMP_SHAPE_NAME_RE = /교문 진입로/;
function conformModelToSlopedShapes(model, baseY, manualOffsetY = 0) {
  if (!terrainShapes.length) return;
  // 금파힐 커뮤니티 경사 데크 위 개별 동(113·114·115동 등)은 건물이 비스듬히 찌그러지지 않게 수직 유지
  const allSloped = terrainShapes.filter((S) => !S.flat && !S.name.includes("금파힐"));
  if (!allSloped.length) return;
  const rampShapes = allSloped.filter((S) => RAMP_SHAPE_NAME_RE.test(S.name));
  const rigidShapes = allSloped.filter((S) => !RAMP_SHAPE_NAME_RE.test(S.name));
  const flatShapes = terrainShapes.filter((S) => S.flat);
  const W = WORLD_SCALE;
  const SNAP = 0.35 * W; // 경사 구역 가장자리 바로 바깥(우측 금속 울타리·계단 끝)을 경사면에 붙이는 여유
  const MESH_FLAT_GUARD = 1.2 * W; // 평지 구역 경계에 걸친 담장·교문 기둥·현판을 보호하는 여유
  const INST_FLAT_GUARD = 0.35 * W; // 평지 구역 경계 위 벽돌 담장 창살(InstancedMesh) 보호 여유
  const MIN_EDGE = 1.0 * W;
  const MAX_EDGE = 3.0 * W;

  const closestOnPoly = (x, z, poly) => {
    let bestD2 = Infinity, bx = x, bz = z;
    for (let i = 0; i < poly.length; i++) {
      const [ax, az] = poly[i], [cx, cz] = poly[(i + 1) % poly.length];
      const dx = cx - ax, dz = cz - az, l2 = dx * dx + dz * dz;
      const t = l2 > 1e-12 ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / l2)) : 0;
      const px = ax + dx * t, pz = az + dz * t;
      const d2 = (x - px) ** 2 + (z - pz) ** 2;
      if (d2 < bestD2) { bestD2 = d2; bx = px; bz = pz; }
    }
    return { d2: bestD2, x: bx, z: bz };
  };
  const dist2ToPoly = (x, z, poly) => (pointInPoly2(x, z, poly) ? 0 : closestOnPoly(x, z, poly).d2);
  const nearFlat = (x, z, guard) => {
    const g2 = guard * guard;
    for (const F of flatShapes) {
      const [x0, z0, x1, z1] = F.box;
      if (x < x0 - guard || x > x1 + guard || z < z0 - guard || z > z1 + guard) continue;
      if (dist2ToPoly(x, z, F.poly) <= g2) return true;
    }
    return false;
  };
  const evalSloped = (S, x, z) => {
    let best = null, bestOut = Infinity;
    for (let ti = 0; ti < S.tris.length; ti++) {
      const [ia, ib, ic] = S.tris[ti];
      const [ax, az] = S.poly[ia], [bx, bz] = S.poly[ib], [cx, cz] = S.poly[ic];
      const v0x = bx - ax, v0z = bz - az, v1x = cx - ax, v1z = cz - az, v2x = x - ax, v2z = z - az;
      const den = v0x * v1z - v1x * v0z;
      if (Math.abs(den) < 1e-12) continue;
      const v = (v2x * v1z - v1x * v2z) / den, w = (v0x * v2z - v2x * v0z) / den, u = 1 - v - w;
      const out = Math.max(0, -u, -v, -w);
      if (out < bestOut) { bestOut = out; best = { ti, u, v, w }; }
      if (out === 0) break;
    }
    if (!best) return null;
    const [ia, ib, ic] = S.tris[best.ti];
    const u = Math.max(0, best.u), v = Math.max(0, best.v), w = Math.max(0, best.w), sum = u + v + w || 1;
    return { y: (S.hs[ia] * u + S.hs[ib] * v + S.hs[ic] * w) / sum, ti: best.ti };
  };
  // 금북초 교문 진입로 하단(도로·보도와 맞닿는 쪽)은 보도 높이(SIDEWALK_TOP_Y) 위로 부드럽게 올려
  // 보도가 빨간 진입로·볼라드·계단을 덮지 않고 계단 에셋이 항상 우선 표시되며 보도와 단차 없이 이어지게 한다.
  const rampLiftAt = (S, z) => {
    if (!S || !S.name.includes("금북초 교문 진입로")) return 0;
    const z0 = S.box[1] + (S.box[3] - S.box[1]) * 0.42;
    const z1 = S.box[3] - 12 * W;
    const t = Math.max(0, Math.min(1, (z - z0) / Math.max(1e-4, z1 - z0)));
    const sm = t * t * (3 - 2 * t);
    return sm * (SIDEWALK_TOP_Y + 0.008);
  };
  const slopedAtIn = (list, x, z) => {
    const snap2 = SNAP * SNAP;
    for (let si = list.length - 1; si >= 0; si--) {
      const S = list[si];
      const [x0, z0, x1, z1] = S.box;
      if (x < x0 - SNAP || x > x1 + SNAP || z < z0 - SNAP || z > z1 + SNAP) continue;
      if (pointInPoly2(x, z, S.poly)) {
        const r = evalSloped(S, x, z);
        if (r) return { y: r.y + rampLiftAt(S, z), reg: si * 1000 + r.ti };
      } else {
        const c = closestOnPoly(x, z, S.poly);
        if (c.d2 <= snap2) {
          const r = evalSloped(S, c.x, c.z);
          if (r) return { y: r.y + rampLiftAt(S, c.z), reg: si * 1000 + r.ti };
        }
      }
    }
    return null;
  };
  const overlapsIn = (list, x0, z0, x1, z1) => list.some(({ box: [bx0, bz0, bx1, bz1] }) =>
    x1 >= bx0 - SNAP && x0 <= bx1 + SNAP && z1 >= bz0 - SNAP && z0 <= bz1 + SNAP
  );

  model.updateMatrixWorld(true);

  // 1) 일반 구역(아파트 앞 단차 등): 건물 원점 한 자리만 재서 건물 전체를 그대로 들어 올리거나 내린다 —
  // 모델링된 모양·비례는 그대로 두고 위치만 "앞쪽 기준 높이"에 맞춘다.
  // 단, map_data.js에 수동 place.y(manualOffsetY)가 지정된 건물(예: 금호고등학교 등)은 그 수동 오프셋을
  // 지워 버리지 않고 지형 높이 위에 그대로 유지한다.
  if (rigidShapes.length) {
    const wp = new THREE.Vector3();
    model.getWorldPosition(wp);
    const hit = slopedAtIn(rigidShapes, wp.x, wp.z);
    if (hit) {
      const dy = hit.y + manualOffsetY - baseY;
      if (Math.abs(dy) > 1e-6) model.position.y += dy;
    }
  }

  // 2) 램프형 구역(계단·진입로 자체): 예전처럼 정점 단위로 경사면에 밀착시킨다
  if (!rampShapes.length) return;
  const sloped = rampShapes;
  const slopedAt = (x, z) => slopedAtIn(sloped, x, z);
  const overlapsSloped = (x0, z0, x1, z1) => overlapsIn(sloped, x0, z0, x1, z1);
  const modelBox = new THREE.Box3().setFromObject(model);
  if (!overlapsSloped(modelBox.min.x, modelBox.min.z, modelBox.max.x, modelBox.max.z)) return;

  const inv = new THREE.Matrix4(), instMat = new THREE.Matrix4(), worldMat = new THREE.Matrix4();
  const v = new THREE.Vector3(), gc = new THREE.Vector3();
  let meshCount = 0, instCount = 0;

  model.traverse((o) => {
    if (!o.isMesh || !o.visible || o.isSkinnedMesh || !o.geometry?.attributes?.position) return;

    // InstancedMesh(우측 금속 울타리 기둥·받침·창살·금색 링 등): 인스턴스별 세계 XZ로 경사 높이 적용
    if (o.isInstancedMesh) {
      if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
      o.geometry.boundingBox.getCenter(gc);
      inv.copy(o.matrixWorld).invert();
      let changed = false;
      for (let k = 0; k < o.count; k++) {
        o.getMatrixAt(k, instMat);
        worldMat.multiplyMatrices(o.matrixWorld, instMat);
        v.copy(gc).applyMatrix4(worldMat);
        if (nearFlat(v.x, v.z, INST_FLAT_GUARD)) continue;
        const hit = slopedAt(v.x, v.z);
        if (!hit) continue;
        const dy = hit.y - baseY;
        if (Math.abs(dy) < 1e-6) continue;
        worldMat.elements[13] += dy;
        instMat.multiplyMatrices(inv, worldMat);
        o.setMatrixAt(k, instMat);
        changed = true;
        instCount++;
      }
      if (changed) {
        o.instanceMatrix.needsUpdate = true;
        o.computeBoundingBox();
        o.computeBoundingSphere();
      }
      return;
    }

    const src = o.geometry;
    if (src.groups.length > 1 || Object.keys(src.morphAttributes || {}).length) return;
    const posAttr = src.attributes.position;
    let ox0 = Infinity, oz0 = Infinity, ox1 = -Infinity, oz1 = -Infinity;
    for (let i = 0; i < posAttr.count; i++) {
      v.fromBufferAttribute(posAttr, i).applyMatrix4(o.matrixWorld);
      if (v.x < ox0) ox0 = v.x; if (v.x > ox1) ox1 = v.x;
      if (v.z < oz0) oz0 = v.z; if (v.z > oz1) oz1 = v.z;
    }
    if (!overlapsSloped(ox0, oz0, ox1, oz1)) return;
    // L자·곡선 메시는 바운딩박스 중심이 오목한 바깥에 놓일 수 있으므로 실제 정점으로 경사 구역 소속을 판정한다
    // (평지 경계의 벽돌 담장·교문 기둥·현판은 모든 정점이 MESH_FLAT_GUARD 안에 있어 자연스럽게 제외된다)
    let hasSlopedVert = false;
    for (let i = 0; i < posAttr.count; i++) {
      v.fromBufferAttribute(posAttr, i).applyMatrix4(o.matrixWorld);
      if (!nearFlat(v.x, v.z, MESH_FLAT_GUARD) && slopedAt(v.x, v.z)) { hasSlopedVert = true; break; }
    }
    if (!hasSlopedVert) return;

    // 압축(quantize) 정점을 Float32로 풀고 삼각형을 세분화한 뒤 경사면에 밀착시킨다
    const flt = toFloatGeometry(src);
    const g = flt.index ? flt.toNonIndexed() : flt;
    if (g !== flt) flt.dispose();
    const names = Object.keys(g.attributes);
    const attrs = names.map((n) => g.attributes[n]);
    const pi = names.indexOf("position");
    const pos = g.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
      pos.setXYZ(i, v.x, v.y, v.z);
    }
    const out = attrs.map(() => []);
    const vert = (i) => attrs.map((at) => { const r = []; for (let c = 0; c < at.itemSize; c++) r.push(at.array[i * at.itemSize + c]); return r; });
    const mid = (A, B) => A.map((va, k) => va.map((x, c) => (x + B[k][c]) / 2));
    const xzLen2 = (A, B) => { const p = A[pi], q = B[pi]; return (p[0] - q[0]) ** 2 + (p[2] - q[2]) ** 2; };
    const atY = (x, z) => { const h = slopedAt(x, z); return h ? h.y : baseY; };
    const regOf = (V) => { const h = slopedAt(V[pi][0], V[pi][2]); return h ? h.reg : -1; };
    const chordErr = (A, B, C) => {
      const pa = A[pi], pb = B[pi], pc = C[pi];
      const ha = atY(pa[0], pa[2]), hb = atY(pb[0], pb[2]), hc = atY(pc[0], pc[2]);
      return Math.max(
        Math.abs(atY((pa[0] + pb[0]) / 2, (pa[2] + pb[2]) / 2) - (ha + hb) / 2),
        Math.abs(atY((pb[0] + pc[0]) / 2, (pb[2] + pc[2]) / 2) - (hb + hc) / 2),
        Math.abs(atY((pc[0] + pa[0]) / 2, (pc[2] + pa[2]) / 2) - (hc + ha) / 2),
        Math.abs(atY((pa[0] + pb[0] + pc[0]) / 3, (pa[2] + pb[2] + pc[2]) / 3) - (ha + hb + hc) / 3)
      );
    };
    const emit = (A, B, C, depth) => {
      const ab = xzLen2(A, B), bc = xzLen2(B, C), ca = xzLen2(C, A);
      const m = Math.max(ab, bc, ca);
      const needSplit = depth < 16 && (
        m > MAX_EDGE * MAX_EDGE ||
        (m > MIN_EDGE * MIN_EDGE && (regOf(A) !== regOf(B) || regOf(A) !== regOf(C) || chordErr(A, B, C) >= CONFORM_TOLERANCE))
      );
      if (!needSplit) {
        [A, B, C].forEach((V) => V.forEach((val, k) => out[k].push(...val)));
        return;
      }
      if (m === ab) { const M = mid(A, B); emit(A, M, C, depth + 1); emit(M, B, C, depth + 1); }
      else if (m === bc) { const M = mid(B, C); emit(A, B, M, depth + 1); emit(A, M, C, depth + 1); }
      else { const M = mid(C, A); emit(A, B, M, depth + 1); emit(M, B, C, depth + 1); }
    };
    for (let i = 0; i < pos.count; i += 3) emit(vert(i), vert(i + 1), vert(i + 2), 0);

    inv.copy(o.matrixWorld).invert();
    const P = out[pi];
    for (let i = 0; i < P.length; i += 3) {
      const dy = atY(P[i], P[i + 2]) - baseY;
      v.set(P[i], P[i + 1] + dy, P[i + 2]).applyMatrix4(inv);
      P[i] = v.x; P[i + 1] = v.y; P[i + 2] = v.z;
    }
    const geo = new THREE.BufferGeometry();
    names.forEach((n, k) => geo.setAttribute(n, new THREE.Float32BufferAttribute(out[k], attrs[k].itemSize)));
    if (geo.attributes.normal) geo.computeVertexNormals();
    geo.computeBoundingSphere();
    geo.computeBoundingBox();
    o.geometry = geo;
    src.dispose();
    g.dispose();
    meshCount++;
  });
  if (meshCount || instCount) {
    console.info(`[지형] 모델 경사 구역 밀착: 메시 ${meshCount}개, 인스턴스 ${instCount}개`);
  }
}

// ── 롯데마트 행당점(place_롯데마트.glb, id=27) 지형 단차 밀착 ──
// 실제 대지는 서북쪽 행당역 앞 큰도로(행당로, 약 41~49m)가 낮고, 동남쪽 고객 주차장·
// 빨간 LOTTE Mart 매장입구·주차장 출입구 쪽(약 58~64m)이 4층가량 높다.
// 평지 기준으로 만들어진 place_롯데마트.glb를 불러올 때:
//  1) 본관·서북쪽 전면 상가(롯데리아·달다곰이·파리바게뜨·WELCOME!)는 행당로 높이(47.2m)에 앉히고
//     아래로 화강석 기초 받침벽을 내려 비탈(특히 북동쪽 롯데리아 아래)에서 뜨지 않게 한다.
//  2) 동남쪽 매장입구 빨간 캐노피·후면 상가(커피에반하다·한솔약국 등)·상단 간판(더블와이짐·
//     강태욱피부과·행당부동산)·동측 커브 지하주차장 출입구는 동남쪽 주차장 높이(61.4m)로 올린다.
//  3) 서북·서측·동남쪽 보도와 동남쪽 야외 주차장·주차선·주차 차량·나무·외곽 담장/롯데마트
//     지주간판은 실제 지형(GameMap.glb)에 부드럽게 밀착시켜 양쪽 도로가 모두 땅에 닿게 만든다.
function adaptLotteMartToTerrain(entry, model) {
  if (!glbTerrain) return;
  const W = WORLD_SCALE;
  const sr = entry.place.scaleRatio ?? 1;
  const rad = THREE.MathUtils.degToRad(entry.place.rotationDeg ?? 0);
  const cos = Math.cos(rad), sin = Math.sin(rad);

  const toWorldXZ = (mx, mz) => [
    (entry.place.x + (mx * cos + mz * sin) * sr) * W,
    (entry.place.z + (-mx * sin + mz * cos) * sr) * W,
  ];
  const terrainRawAt = (mx, mz) => {
    const [wx, wz] = toWorldXZ(mx, mz);
    return getTerrainY(wx, wz) / W;
  };

  // 실제 지형(GameMap_ngii.glb)에서 서북 전면(행당로)과 동남 주차장 고도를 직접 샘플링해
  // 지형 파일이 바뀌어도 건물이 공중에 뜨지 않게 밀착시킨다(예전 Blender GIS 고정값 47.2/61.4 제거).
  const nwSamples = [terrainRawAt(-16, -14), terrainRawAt(0, -14), terrainRawAt(16, -14)].filter(Number.isFinite);
  const seSamples = [terrainRawAt(-12, 16), terrainRawAt(0, 16), terrainRawAt(12, 16)].filter(Number.isFinite);
  const nwAvg = nwSamples.length ? nwSamples.reduce((a, b) => a + b, 0) / nwSamples.length : getTerrainY(entry.px, entry.pz) / W;
  const seAvg = seSamples.length ? seSamples.reduce((a, b) => a + b, 0) / seSamples.length : nwAvg;
  const NW_BASE_RAW = nwAvg + (entry.place.y || 0);
  const SE_BASE_RAW = Math.max(NW_BASE_RAW, seAvg + (entry.place.y || 0));
  const SE_LIFT = (SE_BASE_RAW - NW_BASE_RAW) / sr;

  entry.group.position.y = NW_BASE_RAW * W;
  model.position.y = 0;
  entry.group.updateMatrixWorld(true);

  const terrainLift = (mx, mz, extraRaw = 0.12) => (terrainRawAt(mx, mz) + extraRaw - NW_BASE_RAW) / sr;
  const seLift = (mx, mz, extraRaw = 0.12) => (Math.max(SE_BASE_RAW, terrainRawAt(mx, mz) + extraRaw) - NW_BASE_RAW) / sr;
  const surfaceLift = (mx, mz, extraRaw = 0.12) => (mz >= 11.5 && mx >= -26.2 ? seLift(mx, mz, extraRaw) : terrainLift(mx, mz, extraRaw));

  const root = model.children[0] || model;
  const invModel = model.matrixWorld.clone().invert();
  const tmpV = new THREE.Vector3();

  function meshModelBox(obj) {
    const box = new THREE.Box3();
    obj.updateMatrixWorld(true);
    obj.traverse((m) => {
      if (!m.isMesh || !m.geometry?.attributes?.position) return;
      const mat = invModel.clone().multiply(m.matrixWorld);
      const pos = m.geometry.attributes.position;
      for (let i = 0; i < pos.count; i++) {
        tmpV.fromBufferAttribute(pos, i).applyMatrix4(mat);
        box.expandByPoint(tmpV);
      }
    });
    return box;
  }

  function shiftObjectModelY(obj, dyModel) {
    obj.position.y += dyModel;
  }

  function conformMeshVertices(mesh, liftFn, byCluster = false) {
    if (!mesh.isMesh || !mesh.geometry?.attributes?.position) return;
    mesh.updateMatrixWorld(true);
    const matToModel = invModel.clone().multiply(mesh.matrixWorld);
    const matFromModel = matToModel.clone().invert();
    const g = toFloatGeometry(mesh.geometry);
    const pos = g.attributes.position;
    const n = pos.count;
    const pts = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      tmpV.fromBufferAttribute(pos, i).applyMatrix4(matToModel);
      pts[i * 3] = tmpV.x;
      pts[i * 3 + 1] = tmpV.y;
      pts[i * 3 + 2] = tmpV.z;
    }
    if (!byCluster) {
      for (let i = 0; i < n; i++) {
        pts[i * 3 + 1] += liftFn(pts[i * 3], pts[i * 3 + 2]);
      }
    } else {
      // 연결된 삼각형 섬(개별 나무·개별 차량/바퀴) 단위로 같은 높이를 적용해 기울어지지 않게 유지
      const parent = new Int32Array(n);
      for (let i = 0; i < n; i++) parent[i] = i;
      const find = (a) => { while (parent[a] !== a) { parent[a] = parent[parent[a]]; a = parent[a]; } return a; };
      const unite = (a, b) => { a = find(a); b = find(b); if (a !== b) parent[a] = b; };
      const idx = g.index ? g.index.array : null;
      const triCount = idx ? idx.length / 3 : Math.floor(n / 3);
      const posMap = new Map();
      for (let i = 0; i < n; i++) {
        const key = `${Math.round(pts[i * 3] * 10)},${Math.round(pts[i * 3 + 1] * 10)},${Math.round(pts[i * 3 + 2] * 10)}`;
        const prev = posMap.get(key);
        if (prev !== undefined) unite(i, prev);
        else posMap.set(key, i);
      }
      for (let t = 0; t < triCount; t++) {
        const a = idx ? idx[t * 3] : t * 3;
        const b = idx ? idx[t * 3 + 1] : t * 3 + 1;
        const c = idx ? idx[t * 3 + 2] : t * 3 + 2;
        unite(a, b); unite(b, c);
      }
      const sumX = new Map(), sumZ = new Map(), cnt = new Map();
      for (let i = 0; i < n; i++) {
        const r = find(i);
        sumX.set(r, (sumX.get(r) || 0) + pts[i * 3]);
        sumZ.set(r, (sumZ.get(r) || 0) + pts[i * 3 + 2]);
        cnt.set(r, (cnt.get(r) || 0) + 1);
      }
      const liftMap = new Map();
      cnt.forEach((c, r) => {
        liftMap.set(r, liftFn(sumX.get(r) / c, sumZ.get(r) / c));
      });
      for (let i = 0; i < n; i++) {
        pts[i * 3 + 1] += liftMap.get(find(i)) || 0;
      }
    }
    for (let i = 0; i < n; i++) {
      tmpV.set(pts[i * 3], pts[i * 3 + 1], pts[i * 3 + 2]).applyMatrix4(matFromModel);
      pos.setXYZ(i, tmpV.x, tmpV.y, tmpV.z);
    }
    pos.needsUpdate = true;
    g.computeBoundingBox();
    g.computeBoundingSphere();
    mesh.geometry = g;
  }

  function replaceConformedSlab(mesh, segX, segZ, liftFn, skirtMat = null) {
    const b = meshModelBox(mesh);
    if (b.isEmpty()) return;
    const w = b.max.x - b.min.x;
    const d = b.max.z - b.min.z;
    const cx = (b.min.x + b.max.x) / 2;
    const cz = (b.min.z + b.max.z) / 2;
    const topY = b.max.y;
    const topMat = Array.isArray(mesh.material) ? (mesh.material[2] || mesh.material[0]) : mesh.material;

    const plane = new THREE.PlaneGeometry(w, d, segX, segZ);
    plane.rotateX(-Math.PI / 2);
    const pos = plane.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const mx = cx + pos.getX(i);
      const mz = cz + pos.getZ(i);
      pos.setXYZ(i, mx, topY + liftFn(mx, mz), mz);
    }
    plane.computeVertexNormals();
    const slabMesh = new THREE.Mesh(plane, topMat);
    slabMesh.receiveShadow = true;
    root.add(slabMesh);

    if (skirtMat) {
      // 주차장 외곽 4변에서 지형 아래까지 내려오는 옹벽 스커트 — 내리막(동·북측)에서 뜨지 않게
      const ring = [];
      for (let i = 0; i <= segX; i++) ring.push([b.min.x + (w * i) / segX, b.min.z]);
      for (let j = 1; j <= segZ; j++) ring.push([b.max.x, b.min.z + (d * j) / segZ]);
      for (let i = segX - 1; i >= 0; i--) ring.push([b.min.x + (w * i) / segX, b.max.z]);
      for (let j = segZ - 1; j >= 0; j--) ring.push([b.min.x, b.min.z + (d * j) / segZ]);
      const verts = [];
      for (let k = 0; k < ring.length - 1; k++) {
        const [x0, z0] = ring[k], [x1, z1] = ring[k + 1];
        const y0Top = topY + liftFn(x0, z0), y1Top = topY + liftFn(x1, z1);
        const y0Bot = Math.min(y0Top - 0.4, terrainLift(x0, z0, -2.5));
        const y1Bot = Math.min(y1Top - 0.4, terrainLift(x1, z1, -2.5));
        verts.push(x0, y0Top, z0, x0, y0Bot, z0, x1, y1Top, z1);
        verts.push(x1, y1Top, z1, x0, y0Bot, z0, x1, y1Bot, z1);
      }
      const sg = new THREE.BufferGeometry();
      sg.setAttribute("position", new THREE.Float32BufferAttribute(verts, 3));
      sg.computeVertexNormals();
      const skirtMesh = new THREE.Mesh(sg, skirtMat);
      skirtMesh.receiveShadow = true;
      skirtMesh.castShadow = true;
      root.add(skirtMesh);
    }
    mesh.parent?.remove(mesh);
  }

  // 화강석 기초 받침벽 재질(본관 톤과 맞춤)
  const graniteMat = new THREE.MeshStandardMaterial({ color: 0xc2c0ba, roughness: 0.88, side: THREE.DoubleSide });
  const rampWallMat = new THREE.MeshStandardMaterial({ color: 0x9b9994, roughness: 0.9, side: THREE.DoubleSide });

  // 1) 본관·서남 유리탑·롯데리아 전면 화단 아래로 화강석 기초 받침벽 연장 (y = -6.5 ~ 0.05)
  const addFoundation = (x0, x1, z0, z1, y0 = -6.5, y1 = 0.05, mat = graniteMat) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat);
    m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    m.castShadow = true;
    m.receiveShadow = true;
    root.add(m);
  };
  addFoundation(-26.0, 26.8, -12.0, 12.0, -6.8, 0.06, graniteMat);
  addFoundation(-28.0, -26.0, -12.0, -4.2, -6.8, 0.06, graniteMat);
  addFoundation(16.8, 25.5, -13.7, -12.0, -5.5, 0.42, graniteMat); // 롯데리아 앞 석재 화단 받침(사진2)

  // 2) 그룹별 지형 높이 반영
  const grpMain = root.getObjectByName("MainBuilding_5F_Granite");
  if (grpMain) {
    grpMain.children.forEach((child) => {
      if (child.name === "NW_Front_NonMissionStructure" || child.name === "Main_5F_NotchedGraniteMass") return;
      const b = meshModelBox(child);
      // 후면(z > 11.9) 1~2층 상가·간판·어닝·의자만 동남쪽 주차장 높이(+SE_LIFT)로 올린다
      if (!b.isEmpty() && b.min.z > 11.9 && b.max.y < 15.0) {
        shiftObjectModelY(child, SE_LIFT);
      }
    });
  }

  const grpSE = root.getObjectByName("SE_LotteMart_Entrance_And_OuterWallMonument");
  if (grpSE) {
    grpSE.children.forEach((child) => {
      const b = meshModelBox(child);
      if (b.isEmpty()) return;
      // 본관 전체 높이로 솟아 있는 유리 엘리베이터 탑(max.y > 20)은 본관 기준 유지
      if (b.max.y > 20.0) return;
      const cx = (b.min.x + b.max.x) / 2;
      const cz = (b.min.z + b.max.z) / 2;
      if (cz >= 22.0) {
        // 외곽 석재 담장·롯데마트 고객주차장 지주간판·볼라드 등은 경사진 주차장 외곽선에 밀착
        shiftObjectModelY(child, seLift(cx, cz, 0.12));
      } else {
        // 빨간 LOTTE Mart 캐노피·매장 로비·향나무 화단·스쿠터·상단 간판(더블와이짐·강태욱피부과·행당부동산)
        shiftObjectModelY(child, SE_LIFT);
      }
    });
  }

  const grpSW = root.getObjectByName("SW_GlassTower_And_ChurchSpire");
  if (grpSW) {
    grpSW.children.forEach((child) => {
      const b = meshModelBox(child);
      if (b.isEmpty()) return;
      // 서측 뒤쪽 옹벽·약국 간판(z > 5.0)은 서쪽 비탈 지형에 맞춰 올린다
      if (b.min.z > 5.0 && b.max.y < 10.0) {
        const cx = (b.min.x + b.max.x) / 2;
        const cz = (b.min.z + b.max.z) / 2;
        shiftObjectModelY(child, terrainLift(cx, cz, 0.1));
      }
    });
  }

  const grpPark = root.getObjectByName("RearParking_And_EastCurvedRamp");
  if (grpPark) {
    [...grpPark.children].forEach((child) => {
      if (child.name === "Rear_Open_AsphaltParkingLot") {
        replaceConformedSlab(child, 18, 12, (mx, mz) => seLift(mx, mz, 0.12), rampWallMat);
        return;
      }
      if (child.name === "Merged_Park_Lines" || child.name === "Merged_Park_YellowDash") {
        conformMeshVertices(child, (mx, mz) => seLift(mx, mz, 0.18), false);
        return;
      }
      // 동측 커브 지하주차장 출입구 포털·램프·옹벽·차단봉은 동남쪽 주차장 높이(+SE_LIFT)로
      shiftObjectModelY(child, SE_LIFT);
    });
    // 동측 커브 램프 아래가 동쪽 경사면 위에서 뜨지 않게 받침 옹벽 추가(램프 바닥 슬래브 아래로 깊이 연장)
    addFoundation(19.4, 35.4, 3.2, 17.5, -6.8, SE_LIFT - 1.35, rampWallMat);
  }

  const grpEnv = root.getObjectByName("Sidewalk_Trees_ParkedCars");
  if (grpEnv) {
    [...grpEnv.children].forEach((child) => {
      if (child.name === "NW_Front_Sidewalk") {
        replaceConformedSlab(child, 18, 3, (mx, mz) => terrainLift(mx, mz, 0.12), null);
      } else if (child.name === "SW_West_Sidewalk") {
        replaceConformedSlab(child, 3, 18, (mx, mz) => terrainLift(mx, mz, 0.14), null);
      } else if (child.name === "SE_Outer_RoadsideWalk") {
        replaceConformedSlab(child, 18, 3, (mx, mz) => seLift(mx, mz, 0.12), null);
      } else if (child.name === "Merged_Env_Curbs" || child.name === "Merged_Env_Tactile" || child.name === "Merged_OuterWall_Shrubs") {
        conformMeshVertices(child, (mx, mz) => surfaceLift(mx, mz, 0.15), false);
      } else {
        // 나무(Trunks/Leaves) 및 주차된 차량·타이어·유리 — 각 개체(섬) 단위로 지면/주차장에 밀착
        conformMeshVertices(child, (mx, mz) => surfaceLift(mx, mz, 0.14), true);
      }
    });
  }

  // 3) 동남쪽 고지대 주차장 데크를 보행 가능한 발판으로 등록(반대편 도로에서 주차장으로 걸어 들어갈 수 있게)
  if (!entry.lottePlatformAdded) {
    entry.lottePlatformAdded = true;
    const deckPoly = [
      toWorldXZ(-26.75, 12.0),
      toWorldXZ(28.75, 12.0),
      toWorldXZ(28.75, 31.6),
      toWorldXZ(-26.75, 31.6),
    ];
    addPolyPlatform(deckPoly, 0, (x, z, base) => Math.max(SE_BASE_RAW * W, base));
  }

  entry.group.updateMatrixWorld(true);
}

const PARKHILLS_Z_HINGE = 10.0;
const PARKHILLS_Z_BACK = -168.7;
const PARKHILLS_H_BACK = 15.2;
const PARKHILLS_DECK_BASE_RAW_Y = 0.05; // 정문 입구 찻길(+0.09m)과 하단 데크(Y=0)가 자연스럽게 맞닿는 기준 고도
// 금파힐후문(id 201) 문주~단지 안쪽 램프 구간 — conformParkHillsBackGateApron(문주 메시 자체)과
// groundHeightAt(캐릭터가 밟는 높이)이 같은 경계를 써야 문주를 지날 때 바닥이 안 끊긴다.
const BACKGATE_X_RAW = -56; // 금파힐후문(id 201) raw x — 이 근처 폭 안에서만 데크 높이 보정을 적용한다
const BACKGATE_HINGE_Z_RAW = -168.6;
const BACKGATE_DECK_EDGE_Z_RAW = -164.8; // Lower_NE_EndWall(-164.6) 바로 앞에서 데크 상면에 도달
// 금파힐정문(id 202, raw -367.2,133.4, rotationDeg -53.9, scaleRatio 1.5) — 문주 자체 메쉬의 램프는
// 로컬 Z -16.8(conformParkHillsFrontGateApron의 Z_END)에서 끝나는데, 실제 커뮤니티 보행면 경계는
// 그보다 더 안쪽(약 로컬 -26)에 있어서 그 사이가 미처리된 원래 지형(언덕)으로 남아 단지로 들어가는
// 길이 끊겨 보였다 — groundHeightAt도 같은 로컬 구간에서 문주 데크 높이로 부드럽게 이어지게 한다.
const FRONTGATE_X_RAW = -367.2, FRONTGATE_Z_RAW = 133.4;
const FRONTGATE_ROT = (-53.9 * Math.PI) / 180;
const FRONTGATE_SIN = Math.sin(FRONTGATE_ROT), FRONTGATE_COS = Math.cos(FRONTGATE_ROT);
const FRONTGATE_SCALE = 1.5;
const FRONTGATE_Z_START = -2.2; // conformParkHillsFrontGateApron의 Z_START(문주, 바깥 높이 유지)
const FRONTGATE_Z_COMMUNITY = -26; // 실측 커뮤니티 보행면 경계(로컬, 약간의 여유 포함)

function isParkHillsCommunityBaseModel(place) {
  return !!place?.model && /place_금파힐(?:커뮤니티|통합|\d{6,})\.glb/i.test(place.model);
}

function parkHillsCommunityLiftRaw(rawZ) {
  if (rawZ >= PARKHILLS_Z_HINGE) return 0;
  return PARKHILLS_H_BACK * Math.min(1, (PARKHILLS_Z_HINGE - rawZ) / (PARKHILLS_Z_HINGE - PARKHILLS_Z_BACK));
}

// 금파힐 후문(id 201) 문주·경비실은 바깥 4차선 도로와 수평을 유지하고,
// 단지 안쪽으로 뻗은 진입로·인도·연석(Inner_Entrance_Road 등 4정점 판 포함)은 Z방향으로 잘게 나눈 뒤
// 문주 중심(z=-168.6)부터 Lower_NE_EndWall(-164.6) 직전(-164.8)까지 데크 상면(+0.05m)으로 부드럽게
// 끌어올려 도로 위 단차·벽 돌출 없이 금파힐통합 하단 데크와 매끄럽게 이어지게 한다.
function conformParkHillsBackGateApron(entry, model) {
  const W = WORLD_SCALE;
  const HINGE_Z_RAW = BACKGATE_HINGE_Z_RAW;
  const DECK_EDGE_Z_RAW = BACKGATE_DECK_EDGE_Z_RAW;
  const gateBaseY = entry.group.position.y + model.position.y;
  const gateBaseRawY = gateBaseY / W;
  // 금파힐통합.glb가 이미 로드돼 그 자리 실제 보행 표면 높이를 알 수 있으면 그 값을 최우선으로 쓰고,
  // 데크 경계(-164.6) 직전 구간에서는 경계 안쪽(-164.0)의 실제 데크 높이를 목표값으로 삼아
  // Lower_NE_EndWall 상단을 확실히 넘겨 덮는다.
  const deckAt = (xRaw, zRaw) => {
    const sampleZ = Math.max(zRaw, -164.0);
    const phY = parkHillsWalkHeightAt(xRaw * W, sampleZ * W);
    const baseY = phY !== null ? phY / W : PARKHILLS_DECK_BASE_RAW_Y + parkHillsCommunityLiftRaw(sampleZ);
    return baseY + 0.05;
  };
  const offsetAt = (xRaw, zRaw, hingeZRaw = HINGE_Z_RAW) => {
    if (zRaw <= hingeZRaw) return 0;
    const targetY = deckAt(xRaw, zRaw);
    if (zRaw < DECK_EDGE_Z_RAW) {
      const t = (zRaw - hingeZRaw) / (DECK_EDGE_Z_RAW - hingeZRaw);
      return (targetY - gateBaseRawY) * t;
    }
    return targetY - gateBaseRawY;
  };
  // Inner_Entrance_Road(4정점)·Sidewalk_East/West(24정점)처럼 양 끝점만 있는 긴 판은
  // 정점 높이를 바꿔도 중간이 꺾이지 않아 Lower_NE_EndWall 밑으로 파고들므로 Z방향으로 잘게 나눈다.
  const subdivideLongZ = (geo, wm, maxDzWorld) => {
    const g = geo.index ? geo.toNonIndexed() : geo;
    const names = Object.keys(g.attributes);
    const attrs = names.map((n) => g.attributes[n]);
    const pi = names.indexOf("position");
    const out = attrs.map(() => []);
    const vert = (i) => attrs.map((at) => {
      const arr = [];
      for (let c = 0; c < at.itemSize; c++) arr.push(at.array[i * at.itemSize + c]);
      return arr;
    });
    const mid = (A, B) => A.map((va, k) => va.map((x, c) => (x + B[k][c]) * 0.5));
    const tv = new THREE.Vector3();
    const wzOf = (V) => tv.set(V[pi][0], V[pi][1], V[pi][2]).applyMatrix4(wm).z;
    const pushV = (V) => { for (let k = 0; k < attrs.length; k++) out[k].push(...V[k]); };
    const emit = (A, B, C, depth) => {
      const za = wzOf(A), zb = wzOf(B), zc = wzOf(C);
      const dab = Math.abs(za - zb), dbc = Math.abs(zb - zc), dca = Math.abs(zc - za);
      const m = Math.max(dab, dbc, dca);
      if (depth >= 6 || m <= maxDzWorld) {
        pushV(A); pushV(B); pushV(C);
        return;
      }
      if (m === dab) { const M = mid(A, B); emit(A, M, C, depth + 1); emit(M, B, C, depth + 1); }
      else if (m === dbc) { const M = mid(B, C); emit(A, B, M, depth + 1); emit(A, M, C, depth + 1); }
      else { const M = mid(C, A); emit(A, B, M, depth + 1); emit(M, B, C, depth + 1); }
    };
    const nTri = Math.floor(attrs[pi].count / 3);
    for (let t = 0; t < nTri; t++) {
      emit(vert(t * 3), vert(t * 3 + 1), vert(t * 3 + 2), 0);
    }
    const res = new THREE.BufferGeometry();
    names.forEach((n, k) => res.setAttribute(n, new THREE.Float32BufferAttribute(out[k], attrs[k].itemSize)));
    if (g !== geo) g.dispose();
    return res;
  };
  model.updateMatrixWorld(true);
  const v = new THREE.Vector3();
  const invMat = new THREE.Matrix4();
  model.traverse((o) => {
    if (!o.isMesh || !o.geometry?.attributes?.position) return;
    const src = o.geometry;
    if (!src.boundingBox) src.computeBoundingBox();
    const bb = src.boundingBox.clone().applyMatrix4(o.matrixWorld);
    if (bb.max.z <= HINGE_Z_RAW * W + 1e-4) return;
    const isGroundLike = bb.max.y - gateBaseY < 1.2 * W;
    // 문주 지붕·기둥·경비실처럼 문주 위치(z <= -165.0)에 세워진 높은 구조물은 기울어지지 않게 수평 그대로 둔다
    if (!isGroundLike && bb.max.z <= -165.0 * W) return;
    let floatGeo = toFloatGeometry(src);
    const wm = o.matrixWorld;
    invMat.copy(wm).invert();
    const isTreeLike = !isGroundLike || /(?:Tree|Trunk|Pine|Deciduous|Shrub|Bollard)/i.test(o.name || "");
    if (isTreeLike) {
      const pos = floatGeo.attributes.position;
      const midXRaw = ((bb.min.x + bb.max.x) * 0.5) / W;
      const midZRaw = ((bb.min.z + bb.max.z) * 0.5) / W;
      const dyW = offsetAt(midXRaw, midZRaw) * W;
      if (Math.abs(dyW) > 1e-5) {
        for (let i = 0; i < pos.count; i++) {
          v.fromBufferAttribute(pos, i).applyMatrix4(wm);
          v.y += dyW;
          v.applyMatrix4(invMat);
          pos.setXYZ(i, v.x, v.y, v.z);
        }
      }
    } else {
      if (bb.max.z - bb.min.z > 2.2 * W && (!src.groups || src.groups.length <= 1)) {
        const sub = subdivideLongZ(floatGeo, wm, 1.2 * W);
        floatGeo.dispose();
        floatGeo = sub;
      }
      const pos = floatGeo.attributes.position;
      const isSidewalkOrCurb = /(?:Sidewalk|Curb)/i.test(o.name || "");
      const meshHingeZ = isSidewalkOrCurb ? -168.0 : HINGE_Z_RAW;
      for (let i = 0; i < pos.count; i++) {
        v.fromBufferAttribute(pos, i).applyMatrix4(wm);
        const dyW = offsetAt(v.x / W, v.z / W, meshHingeZ) * W;
        if (Math.abs(dyW) > 1e-5) {
          v.y += dyW;
          v.applyMatrix4(invMat);
          pos.setXYZ(i, v.x, v.y, v.z);
        }
      }
    }
    floatGeo.attributes.position.needsUpdate = true;
    floatGeo.computeVertexNormals();
    floatGeo.computeBoundingBox();
    floatGeo.computeBoundingSphere();
    o.geometry = floatGeo;
    src.dispose();
  });
  entry.group.updateMatrixWorld(true);
}

// 금파힐 정문(id 202) 문주·횡단보도(로컬 z >= -2.2)는 바깥 대로 높이에 그대로 두고,
// 문주 안쪽 진입로(로컬 z = -2.2 ~ -16.8)만 완만하게 올려 금파힐통합 하단 데크(+0.07m)와 단차 없이 잇는다.
function conformParkHillsFrontGateApron(entry, model) {
  const W = WORLD_SCALE;
  const gateBaseRawY = (entry.group.position.y + model.position.y) / W;
  model.updateMatrixWorld(true);
  const Z_START = -2.2;
  const Z_END = -16.8;
  // 금파힐통합.glb가 이미 로드돼 있으면 문주 안쪽 끝(Z_END)이 실제로 맞닿는 그 자리 보행 표면
  // 높이를 직접 재서 쓰고, 아직이면(로딩 순서가 반대일 때) 기존 계산식으로 대신한다.
  const deepWorld = new THREE.Vector3(0, 0, Z_END * W).applyMatrix4(model.matrixWorld);
  const phY = parkHillsWalkHeightAt(deepWorld.x, deepWorld.z);
  const targetDeckRawY = (phY !== null ? phY / W : PARKHILLS_DECK_BASE_RAW_Y) + 0.02;
  const totalRiseRaw = targetDeckRawY - gateBaseRawY;
  if (Math.abs(totalRiseRaw) < 0.05) return;
  const invModel = new THREE.Matrix4().copy(model.matrixWorld).invert();
  const v = new THREE.Vector3();
  const lv = new THREE.Vector3();
  const invMat = new THREE.Matrix4();
  const riseAtLocalZ = (lz) => {
    if (lz >= Z_START) return 0;
    const t = Math.max(0, Math.min(1, (Z_START - lz) / (Z_START - Z_END)));
    return totalRiseRaw * t * W;
  };
  model.traverse((o) => {
    if (!o.isMesh || !o.geometry?.attributes?.position) return;
    const src = o.geometry;
    const wm = o.matrixWorld;
    const toModel = new THREE.Matrix4().multiplyMatrices(invModel, wm);
    if (!src.boundingBox) src.computeBoundingBox();
    const lbb = src.boundingBox.clone().applyMatrix4(toModel);
    if (lbb.min.z >= Z_START - 1e-4) return;
    const floatGeo = toFloatGeometry(src);
    const pos = floatGeo.attributes.position;
    invMat.copy(wm).invert();
    const isTreeLike = /(?:Tree|Trunk|Pine|Deciduous|Shrub|Bollard|Barrier|SubGate|Umbrella)/i.test(o.name || "");
    if (isTreeLike) {
      const dyW = riseAtLocalZ((lbb.min.z + lbb.max.z) * 0.5);
      if (Math.abs(dyW) > 1e-5) {
        for (let i = 0; i < pos.count; i++) {
          v.fromBufferAttribute(pos, i).applyMatrix4(wm);
          v.y += dyW;
          v.applyMatrix4(invMat);
          pos.setXYZ(i, v.x, v.y, v.z);
        }
      }
    } else {
      for (let i = 0; i < pos.count; i++) {
        v.fromBufferAttribute(pos, i).applyMatrix4(wm);
        lv.copy(v).applyMatrix4(invModel);
        const dyW = riseAtLocalZ(lv.z);
        if (Math.abs(dyW) > 1e-5) {
          v.y += dyW;
          v.applyMatrix4(invMat);
          pos.setXYZ(i, v.x, v.y, v.z);
        }
      }
    }
    pos.needsUpdate = true;
    floatGeo.computeVertexNormals();
    floatGeo.computeBoundingBox();
    floatGeo.computeBoundingSphere();
    o.geometry = floatGeo;
    src.dispose();
  });
  entry.group.updateMatrixWorld(true);
}

// 113동~114동 동측 대로 진입 지하주차장 입구 포털(출입구 2) — 노치 안쪽 옹벽 앞(x=26.2)에 돌출 배치해 벽 겹침 없이 터널이 또렷하게 보이게 한다
function buildParkHillsEastParkingPortal() {
  const W = WORLD_SCALE;
  const grp = new THREE.Group();
  grp.name = "Parking_Portal_East";
  // 월드 raw (26.2, -1.30, -57.1) 위치, 대로 방향(85°) 정면 (안쪽 옹벽 x=19~22보다 앞에 위치해 터널 개구부가 절대 막히지 않음)
  grp.position.set(26.2 * W, (-1.30 - PARKHILLS_DECK_BASE_RAW_Y) * W, -57.1 * W);
  grp.rotation.y = THREE.MathUtils.degToRad(85);

  const openW = 7.8 * W, openH = 4.0 * W, totalH = 7.05 * W; // 바닥 -1.30m -> 데크 상면 +5.75m
  const pierW = 2.0 * W, totalW = openW + pierW * 2, tunnelD = 4.2 * W;
  const fasciaH = totalH - openH;

  const fasciaMat = new THREE.MeshStandardMaterial({ color: 0x272a30, roughness: 0.55, metalness: 0.18 });
  const pierMat = new THREE.MeshStandardMaterial({ color: 0xe5e7eb, roughness: 0.62 });
  const tunnelMat = new THREE.MeshStandardMaterial({ color: 0x111317, roughness: 0.96 });
  const ledMat = new THREE.MeshStandardMaterial({ color: 0xfffbea, emissive: 0xfff4c2, emissiveIntensity: 1.0, roughness: 0.25 });
  const copingMat = new THREE.MeshStandardMaterial({ color: 0xb6bcc4, roughness: 0.68 });
  const roofDeckMat = new THREE.MeshStandardMaterial({ color: 0x9aa0a8, roughness: 0.85 });
  const redMat = new THREE.MeshStandardMaterial({ color: 0xdb2a2a, emissive: 0x6b0f0f, emissiveIntensity: 0.4, roughness: 0.4 });
  const blueMat = new THREE.MeshStandardMaterial({ color: 0x234fd7, emissive: 0x102568, emissiveIntensity: 0.4, roughness: 0.4 });

  // 상단 간판 캔버스 텍스처 ("⊖ 출구 EXIT | 출입구 2 | 입구 ENTER ▸")
  const c = document.createElement("canvas");
  c.width = 1024; c.height = 128;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#1f2329"; ctx.fillRect(0, 0, 1024, 128);
  ctx.strokeStyle = "#868e96"; ctx.lineWidth = 5; ctx.strokeRect(4, 4, 1016, 120);
  ctx.fillStyle = "#e03131"; ctx.beginPath(); ctx.arc(74, 64, 26, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#ffffff"; ctx.fillRect(56, 58, 36, 12);
  ctx.font = "bold 42px Malgun Gothic, sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle";
  ctx.fillText("출구 EXIT", 114, 66);
  ctx.font = "bold 50px Malgun Gothic, sans-serif"; ctx.textAlign = "center";
  ctx.fillText("출입구 2", 512, 66);
  ctx.font = "bold 42px Malgun Gothic, sans-serif"; ctx.textAlign = "right";
  ctx.fillText("입구 ENTER", 910, 66);
  ctx.fillStyle = "#2f9e44"; ctx.beginPath(); ctx.arc(952, 64, 26, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#ffffff"; ctx.beginPath(); ctx.moveTo(943, 50); ctx.lineTo(967, 64); ctx.lineTo(943, 78); ctx.closePath(); ctx.fill();
  const signTex = new THREE.CanvasTexture(c);
  signTex.colorSpace = THREE.SRGBColorSpace;
  const signMat = new THREE.MeshStandardMaterial({ map: signTex, roughness: 0.4, metalness: 0.08 });

  // 좌우 밝은 화강석 기둥 + 노치 측면 옹벽까지 빈틈 마감 날개벽
  [-1, 1].forEach((side) => {
    const pier = new THREE.Mesh(new THREE.BoxGeometry(pierW, openH, 2.4 * W), pierMat);
    pier.position.set(side * (openW * 0.5 + pierW * 0.5), openH * 0.5, 0);
    pier.castShadow = true; pier.receiveShadow = true;
    grp.add(pier);

    const wing = new THREE.Mesh(new THREE.BoxGeometry(1.6 * W, totalH, 6.2 * W), fasciaMat);
    wing.position.set(side * (openW * 0.5 + pierW + 0.7 * W), totalH * 0.5, -2.8 * W);
    grp.add(wing);
  });

  // 상부 다크차콜 린텔 + 대로 눈높이 대형 출입구 2 간판 + 상단 두겁석 + 뒤쪽 데크 연결 지붕
  const lintel = new THREE.Mesh(new THREE.BoxGeometry(totalW + 2.8 * W, fasciaH, 2.6 * W), fasciaMat);
  lintel.position.set(0, openH + fasciaH * 0.5, 0.15 * W);
  lintel.castShadow = true; lintel.receiveShadow = true;
  grp.add(lintel);

  const signBack = new THREE.Mesh(new THREE.BoxGeometry(9.4 * W, 1.44 * W, 0.18 * W), fasciaMat);
  signBack.position.set(0, openH + fasciaH * 0.42, 1.46 * W);
  grp.add(signBack);
  const signFace = new THREE.Mesh(new THREE.PlaneGeometry(9.2 * W, 1.32 * W), signMat);
  signFace.position.set(0, openH + fasciaH * 0.42, 1.58 * W);
  grp.add(signFace);

  const cap = new THREE.Mesh(new THREE.BoxGeometry(totalW + 3.2 * W, 0.25 * W, 2.9 * W), copingMat);
  cap.position.set(0, totalH + 0.12 * W, 0.15 * W);
  grp.add(cap);

  const roofBridge = new THREE.Mesh(new THREE.BoxGeometry(totalW + 3.4 * W, 0.4 * W, 7.6 * W), roofDeckMat);
  roofBridge.position.set(0, totalH - 0.18 * W, -4.0 * W);
  roofBridge.receiveShadow = true;
  grp.add(roofBridge);

  // 어두운 터널 내부(x=26.2 -> 22.0, 뒤 옹벽보다 앞쪽에 깔끔하게 형성) + 밝은 천장 LED 2줄
  const tBack = new THREE.Mesh(new THREE.BoxGeometry(openW, openH, 0.4 * W), tunnelMat);
  tBack.position.set(0, openH * 0.5, -tunnelD);
  grp.add(tBack);
  [-1, 1].forEach((side) => {
    const tw = new THREE.Mesh(new THREE.BoxGeometry(0.4 * W, openH, tunnelD), tunnelMat);
    tw.position.set(side * openW * 0.5, openH * 0.5, -tunnelD * 0.5);
    grp.add(tw);
  });
  const tCeil = new THREE.Mesh(new THREE.BoxGeometry(openW + 0.6 * W, 0.28 * W, tunnelD + 1.0 * W), tunnelMat);
  tCeil.position.set(0, openH - 0.14 * W, -tunnelD * 0.5 + 0.3 * W);
  grp.add(tCeil);
  [-1.8 * W, 1.8 * W].forEach((lx) => {
    const led = new THREE.Mesh(new THREE.BoxGeometry(1.1 * W, 0.08 * W, 3.2 * W), ledMat);
    led.position.set(lx, openH - 0.30 * W, -1.8 * W);
    grp.add(led);
  });

  // 좌측 기둥 출차주의/P 표지판
  const redSign = new THREE.Mesh(new THREE.BoxGeometry(0.70 * W, 0.70 * W, 0.16 * W), redMat);
  redSign.position.set(-(openW * 0.5 + pierW * 0.5), 2.75 * W, 1.25 * W);
  grp.add(redSign);
  const blueSign = new THREE.Mesh(new THREE.BoxGeometry(0.70 * W, 0.78 * W, 0.16 * W), blueMat);
  blueSign.position.set(-(openW * 0.5 + pierW * 0.5), 1.65 * W, 1.25 * W);
  grp.add(blueSign);

  return grp;
}

// 금파힐 커뮤니티 통합 데크(place_금파힐커뮤니티.glb)를 정문~113동 남측(Z >= 10)은 0m 평탄하게,
// 북측(Z < 10 -> 후문 Z=-168.7)은 +15.2m까지 완만하게 오르도록 보정해 정문·후문 높이와 모두 정확히 맞춘다.
function conformParkHillsCommunityModel(entry, model) {
  const W = WORLD_SCALE;
  const HINGE_W = PARKHILLS_Z_HINGE * W;
  const STRUCTURAL_RE = /(?:Deck|Wall|Road|Walk|Promenade|Ramp|Facade|Fence|Rail|Coping|Curb|Shop|Canopy|Lintel|Apron|Planter|Plaza|Floor|RoofGarden|Playground|Court|Portal)/i;
  model.updateMatrixWorld(true);
  // 113동~114동 동측 지하주차장 진입 노치를 덮고 있던 구 평판 뚜껑(East_Entrance_Notch_Apron)은 숨기고,
  // 동측 주차장 입구(Parking_Portal_East)가 없는 GLB라면 지하 진입로 바닥(+0.5m)에 자동 부착한다.
  let alreadySloped = false;
  let hasEastPortal = false;
  model.traverse((o) => {
    if (o.name === "East_Entrance_Notch_Apron" || o.name === "EastPortal2_OuterApproachSkirt") o.visible = false;
    if (o.name && /Parking_Portal_East/i.test(o.name)) hasEastPortal = true;
    if (o.name && /Sloped/i.test(o.name)) alreadySloped = true;
  });
  if (!hasEastPortal && !entry.eastParkingPortalAdded) {
    entry.eastParkingPortalAdded = true;
    entry.group.add(buildParkHillsEastParkingPortal());
  }
  if (!alreadySloped) {
    const modelBox = new THREE.Box3().setFromObject(model);
    if ((modelBox.max.y - entry.group.position.y) / W > 18.0) alreadySloped = true;
  }
  if (alreadySloped) return;

  const vA = new THREE.Vector3(), vB = new THREE.Vector3(), vC = new THREE.Vector3();
  const invMat = new THREE.Matrix4();

  model.traverse((o) => {
    if (!o.isMesh || !o.geometry?.attributes?.position) return;
    const src = o.geometry;
    const wm = o.matrixWorld;
    // 빠른 영역 검사: 메쉬 전체가 평탄 남측(Z >= 10) 안에 있으면 보정할 필요가 없다
    if (!src.boundingBox) src.computeBoundingBox();
    const bb = src.boundingBox.clone().applyMatrix4(wm);
    if (bb.min.z >= HINGE_W - 1e-5) return;

    const zSpanRaw = (bb.max.z - bb.min.z) / W;
    let ancNames = o.name || "";
    let p = o.parent;
    while (p && p !== model) {
      if (p.name) ancNames += "/" + p.name;
      p = p.parent;
    }
    const uniformUpright = zSpanRaw <= 4.5 && !STRUCTURAL_RE.test(ancNames);

    const floatGeo = toFloatGeometry(src);
    const nonIdx = floatGeo.index ? floatGeo.toNonIndexed() : floatGeo;
    const pos = nonIdx.attributes.position;
    const uv = nonIdx.attributes.uv || null;
    invMat.copy(wm).invert();

    if (uniformUpright) {
      const midZRaw = ((bb.min.z + bb.max.z) * 0.5) / W;
      const liftW = parkHillsCommunityLiftRaw(midZRaw) * W;
      for (let i = 0; i < pos.count; i++) {
        vA.fromBufferAttribute(pos, i).applyMatrix4(wm);
        vA.y += liftW;
        vA.applyMatrix4(invMat);
        pos.setXYZ(i, vA.x, vA.y, vA.z);
      }
      pos.needsUpdate = true;
      nonIdx.computeBoundingBox();
      nonIdx.computeBoundingSphere();
      o.geometry = nonIdx;
      if (floatGeo !== nonIdx) floatGeo.dispose();
      src.dispose();
      return;
    }

    const outPos = [];
    const outUv = uv ? [] : null;
    const emitVert = (wx, wy, wz, u, v) => {
      const liftedY = wy + parkHillsCommunityLiftRaw(wz / W) * W;
      vA.set(wx, liftedY, wz).applyMatrix4(invMat);
      outPos.push(vA.x, vA.y, vA.z);
      if (outUv) outUv.push(u, v);
    };
    const emitTri = (a, b, c) => {
      emitVert(a[0], a[1], a[2], a[3], a[4]);
      emitVert(b[0], b[1], b[2], b[3], b[4]);
      emitVert(c[0], c[1], c[2], c[3], c[4]);
    };
    const lerpV = (a, b, t) => [
      a[0] + (b[0] - a[0]) * t,
      a[1] + (b[1] - a[1]) * t,
      a[2] + (b[2] - a[2]) * t,
      a[3] + (b[3] - a[3]) * t,
      a[4] + (b[4] - a[4]) * t,
    ];

    for (let i = 0; i < pos.count; i += 3) {
      vA.fromBufferAttribute(pos, i).applyMatrix4(wm);
      vB.fromBufferAttribute(pos, i + 1).applyMatrix4(wm);
      vC.fromBufferAttribute(pos, i + 2).applyMatrix4(wm);
      const A = [vA.x, vA.y, vA.z, uv ? uv.getX(i) : 0, uv ? uv.getY(i) : 0];
      const B = [vB.x, vB.y, vB.z, uv ? uv.getX(i + 1) : 0, uv ? uv.getY(i + 1) : 0];
      const C = [vC.x, vC.y, vC.z, uv ? uv.getX(i + 2) : 0, uv ? uv.getY(i + 2) : 0];

      const da = A[2] - HINGE_W, db = B[2] - HINGE_W, dc = C[2] - HINGE_W;
      const posA = da > 1e-6, posB = db > 1e-6, posC = dc > 1e-6;
      const negA = da < -1e-6, negB = db < -1e-6, negC = dc < -1e-6;
      if ((posA || posB || posC) && (negA || negB || negC)) {
        // Z = HINGE_W 경계선을 정확히 분할(와인딩 순서 유지)
        const sA = da >= 0, sB = db >= 0, sC = dc >= 0;
        let v0, v1, v2;
        if (sA !== sB && sA !== sC) { v0 = A; v1 = B; v2 = C; }
        else if (sB !== sA && sB !== sC) { v0 = B; v1 = C; v2 = A; }
        else { v0 = C; v1 = A; v2 = B; }
        const t1 = (HINGE_W - v0[2]) / (v1[2] - v0[2]);
        const t2 = (HINGE_W - v0[2]) / (v2[2] - v0[2]);
        const m1 = lerpV(v0, v1, t1);
        const m2 = lerpV(v0, v2, t2);
        emitTri(v0, m1, m2);
        emitTri(m1, v1, v2);
        emitTri(m1, v2, m2);
      } else {
        emitTri(A, B, C);
      }
    }

    const nextGeo = new THREE.BufferGeometry();
    nextGeo.setAttribute("position", new THREE.Float32BufferAttribute(outPos, 3));
    if (outUv) nextGeo.setAttribute("uv", new THREE.Float32BufferAttribute(outUv, 2));
    nextGeo.computeVertexNormals();
    nextGeo.computeBoundingBox();
    nextGeo.computeBoundingSphere();
    o.geometry = nextGeo;
    if (floatGeo !== nonIdx) floatGeo.dispose();
    nonIdx.dispose();
    src.dispose();
  });
  entry.group.updateMatrixWorld(true);
}

// ════════════════════════════════════════════════════════════════════════════
// ── 버스정류장 안내판: 정류장마다 glb를 따로 굽지 않고, busstops.csv에서 stopId로 찾은
// 이름·노선·이전/다음 정류장 정보를 캔버스에 그려 쉘터 옆에 붙인다. 쉘터 glb는 하나만
// 공유해서 쓰고(SHARED_PLACE_MODEL_PATHS), 정류장별로 달라지는 글자만 런타임에 텍스처로
// 입히는 방식 — 맵에디터에서 stopId만 입력해도 이름이 자동으로 채워지는 것과 짝을 이룬다.
// ════════════════════════════════════════════════════════════════════════════
const BUS_STOP_CSV_PATH = "busstops.csv";
const BUS_INFO_CSV_PATH = "businfo.csv";
// stopId(문자열, 5자리 앞 0 채운 형태) → { stopName, routes: [{ busNo, type, desc, prevStop, nextStop }] }
// busstops.csv는 한 정류장이 서는 노선 수만큼 행이 반복된다(같은 stopId가 busNo별로 여러 줄) —
// 노선마다 이전/다음 정류장이 다를 수 있어서 prevStop·nextStop도 행마다(=노선마다) 따로 둔다.
// type·desc는 businfo.csv(노선번호 기준 전체 노선 정보)에서 busNo로 찾아 붙인다.
let busStopData = new Map();
let busInfoByNo = new Map(); // 노선번호 → { type, desc }
function decodeCsvBuffer(buf) {
  let text;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(buf);
  } catch {
    // 엑셀에서 내보낸 CSV(EUC-KR / CP949) 자동 대응
    text = new TextDecoder("euc-kr").decode(buf);
  }
  return text.replace(/^\uFEFF/, "");
}
function parseDelimitedRows(text) {
  const lines = text.split(/\r?\n/).filter((l) => l.trim().length > 0);
  if (!lines.length) return [];
  const sep = lines[0].includes("\t") ? "\t" : ",";
  return lines.map((l) => l.split(sep));
}
// stopId는 실제로 5자리(ARS 번호, 앞자리가 0인 경우가 많다 — "03455", "04546" 등)가 정식 형태다.
// 4자리로 입력됐거나 엑셀 저장 시 앞 0이 떨어졌으면 앞에 0을 채워 5자리로 맞춘다.
function normalizeStopId(v) {
  const s = String(v ?? "").trim();
  if (!s) return "";
  return /^\d+$/.test(s) ? s.padStart(5, "0") : s;
}
async function loadBusStopData() {
  try {
    const [stopsBuf, infoBuf] = await Promise.all([
      (await fetch(`${BUS_STOP_CSV_PATH}?v=${ASSET_VERSION}`)).arrayBuffer(),
      (await fetch(`${BUS_INFO_CSV_PATH}?v=${ASSET_VERSION}`)).arrayBuffer(),
    ]);
    const infoRows = parseDelimitedRows(decodeCsvBuffer(infoBuf));
    const infoHeader = (infoRows[0] || []).map((h) => h.trim());
    const busInfo = new Map(); // busNo → { type, desc }
    infoRows.slice(1).forEach((cells) => {
      const row = {};
      infoHeader.forEach((h, i) => { row[h] = (cells[i] ?? "").trim(); });
      if (row["노선번호"]) busInfo.set(row["노선번호"], { type: row.Type || "", desc: row.Desc || "" });
    });
    busInfoByNo = busInfo;

    const stopRows = parseDelimitedRows(decodeCsvBuffer(stopsBuf));
    const stopHeader = (stopRows[0] || []).map((h) => h.trim());
    const next = new Map();
    stopRows.slice(1).forEach((cells) => {
      const row = {};
      stopHeader.forEach((h, i) => { row[h] = (cells[i] ?? "").trim(); });
      const stopId = normalizeStopId(row.stopId);
      if (!stopId || !row.busNo) return;
      if (!next.has(stopId)) next.set(stopId, { stopName: row.stopName || "", routes: [] });
      const prevStopId = normalizeStopId(row.prevStop);
      const nextStopId = normalizeStopId(row.nextStop);
      const routes = next.get(stopId).routes;
      if (!routes.some((rt) => rt.busNo === row.busNo && rt.prevStopId === prevStopId && rt.nextStopId === nextStopId)) {
        routes.push({ busNo: row.busNo, prevStopId, nextStopId });
      }
    });
    // prevStopId·nextStopId는 다른 행의 stopId를 가리키니 같은 표에서 정류장 이름을 찾아 붙이고,
    // businfo.csv에서 노선 유형(Type)·설명(Desc)도 함께 연결한다.
    next.forEach((info) => {
      info.routes.forEach((rt) => {
        rt.prevStop = next.get(rt.prevStopId)?.stopName || rt.prevStopId || "";
        rt.nextStop = next.get(rt.nextStopId)?.stopName || rt.nextStopId || "";
        const bi = busInfo.get(rt.busNo);
        rt.type = bi?.type || "";
        rt.desc = bi?.desc || "";
      });
    });
    busStopData = next;
  } catch (err) {
    console.warn("busstops.csv/businfo.csv를 못 불러왔다 — 버스정류장 안내판은 빈 쉘터만 보인다", err);
  }
}
const BUS_LINE_CSV_PATH = "busline.csv";
let busRoutes = new Map(); // 노선 이름(예: "성동01") → 정차 순서대로의 5자리 stopId 배열
async function loadBusLineData() {
  try {
    const buf = await (await fetch(`${BUS_LINE_CSV_PATH}?v=${ASSET_VERSION}`)).arrayBuffer();
    const rows = parseDelimitedRows(decodeCsvBuffer(buf));
    if (!rows.length) return;
    const header = rows[0];
    const next = new Map();
    header.forEach((label, ci) => {
      const name = (label || "").trim();
      if (!name) return;
      const ids = [];
      for (let ri = 1; ri < rows.length; ri++) {
        const v = normalizeStopId(rows[ri][ci]);
        if (v) ids.push(v); // 중간에 빈 칸이 있으면 건너뛰고 그 아래 값을 계속 찾는다
      }
      if (ids.length) next.set(name, ids);
    });
    busRoutes = next;
  } catch (err) {
    console.warn("busline.csv를 못 불러왔다 — 버스 전광판에 실제 노선 순서가 안 쓰인다", err);
  }
}
// 정류장 안내는 쉘터 옆 3D 간판 대신, 10m 이내로 들어오면 화면 좌측에 뜨는 2D 팝업으로 보여준다
// (buildBusStopSign/2D popup 전환 — updateBusStopInfoPopup 참고).

// ════════════════════════════════════════════════════════════════════════════
// ── 버스 타기: 정류장 1m 안에 들어가면 main.js의 presentChoice 팝업으로 안내·대기/통과를
// 묻는다. "기다린다"를 고르면 그 정류장에 서는 버스가 올 때까지 기다리고(원하던 버스든
// 아니든 뭔가 서면 탑승 여부를 묻는다), 타면 캐릭터를 숨기고 버스 위치를 그대로 따라가며
// 화면 오른쪽에 큰 BUS STOP 버튼이 뜬다 — 누르면 버스가 다음 정류장에 설 때 내린다.
// main.js 쪽은 window.onBusStopArrival/onBusArrival을 듣고, window.getBusStopInfo·
// startBusWait·cancelBusWait·boardBusNow를 불러 이 쪽을 조종한다.
// ════════════════════════════════════════════════════════════════════════════
// 정류장 쉘터 자체가 raw 약 3~4m 크기라 중심(place.x/z) 기준 1m(0.15 world)는 쉘터 벽 안쪽이었다.
// 쉘터 바로 앞 인도(외곽에서 약 1~2m)에 서면 자연스럽게 감지되도록 중심 기준 6m(0.9 world)로 잡는다.
const BUS_BOARD_RADIUS = 6.0 * WORLD_SCALE;
const BUS_BOARD_EXIT_RADIUS = 8.0 * WORLD_SCALE; // 경계에서 깜빡 재팝업 방지용 여유 반경
const busStopCheckPoints = PLACES.filter((p) => p.type === "버스정류장" && p.stopId != null).map((p) => ({
  stopId: normalizeStopId(p.stopId), x: p.x * WORLD_SCALE, z: p.z * WORLD_SCALE,
}));
let busFlowState = null; // null | { phase: "waiting", stopId, selectedBus } | { phase: "riding", car }
let busStopDismissed = null; // 방금 "지나간다"를 고른 정류장 stopId — 그 반경을 벗어날 때까지 다시 안 뜬다
let busPromptBusy = false; // 정류장/탑승 팝업이 이미 열려 있는 동안 중복 호출 방지
let busStopBtnEl = null;
let busStopPopupEl = null; // 정류장 10m 이내에서 화면 좌측에 뜨는 2D 안내 팝업(3D 간판 대체)
let busStopPopupShownId = null; // 지금 팝업에 표시 중인 stopId — 매 프레임 DOM을 다시 안 그리게
let ledEl = null, ledRouteEl = null, ledCurrentEl = null, ledNextEl = null;
// ── 버스 탑승 중 시점(운전자뷰·좌측뷰·우측뷰·스카이뷰) ──
// 탑승하면 자동으로 스카이뷰(버스 뒤 위에서 진행방향을 내려다봄)로 바뀌고, 걷기·뛰기·점프·춤추기 버튼
// 대신 시점 버튼 4개가 뜬다. camYaw는 버스가 도는 만큼 같이 돌아서(ridingBusLastHeading) 어느 시점이든
// "버스 기준 상대 각도"가 유지된다. 1인칭 시점은 버스 앞머리 바로 앞에 눈을 둬서 버스 모델 안쪽 면이
// 화면을 가리지 않는다.
let busViewMode = "sky"; // "driver" | "left" | "right" | "sky"
let busViewGroupEl = null;
// ── 버스 탑승 중 배속(X1~X4) ── 평소 자유이동 시계(FREE_ROAM_SEC_PER_MIN)가 현실 2초=게임 1분으로
// 꽤 빠른데, 버스는 실제 노선 길이만큼 도로를 달리느라 시간이 오래 걸려서 그대로 두면 짧은 버스
// 여행(실제 25분)이 게임 안에서는 몇 시간씩 흘러버렸다(2026-12-06 사용자 보고). 그래서 탑승 중엔
// 기본적으로 시계가 1/8 속도로만 흐르게 눌러 두고, 배속 버튼을 누르면 버스(와 주변 교통·신호)의
// 실제 이동 자체도 그 배수만큼 빨리 돌리면서 시계도 같은 배수만큼 같이 빨라지게 한다.
const BUS_RIDE_CLOCK_SLOWDOWN = 1 / 8;
let busSpeedMultiplier = 1; // 1·2·3·4
let busSpeedGroupEl = null;
let busVoiceBtnEl = null;
let busVoiceOn = true;
let busSpeechUnlocked = false;
let busAnnounceTimer = 0;
let lastAnnouncedStopKey = null;
let bottomToastEl = null, bottomToastTimer = 0;
let preBusCam = null; // 탑승 전 카메라(거리·높이각) — 내리면 되돌린다
const BUS_FP_PITCH_MIN = -0.55, BUS_FP_PITCH_MAX = 0.75;
const BUS_SIDE_LOOK = Math.PI / 4; // 좌·우측뷰: 진행방향에서 45° 옆을 본다
function busHeadingOf(car) { return Math.atan2(car.fx, car.fz); }
function loadBusVoicePref() {
  try { busVoiceOn = localStorage.getItem("roymaker-nb-bus-voice") !== "0"; } catch (err) { busVoiceOn = true; }
}
function updateBusVoiceBtn() {
  if (!busVoiceBtnEl) return;
  const speedPaused = false; // 안내음은 모든 배속(X1~X4)에서 X1과 같은 속도로 재생한다
  busVoiceBtnEl.textContent = busVoiceOn ? "🔊" : "🔇";
  busVoiceBtnEl.classList.toggle("active", busVoiceOn && !speedPaused);
  busVoiceBtnEl.classList.toggle("muted", !busVoiceOn);
  busVoiceBtnEl.classList.toggle("speed-paused", busVoiceOn && speedPaused);
  busVoiceBtnEl.setAttribute("aria-pressed", busVoiceOn ? "true" : "false");
  busVoiceBtnEl.title = !busVoiceOn
    ? "정류장 음성안내 꺼짐 (클릭해 켜기)"
    : speedPaused
      ? "정류장 음성안내 켜짐"
      : "정류장 음성안내 켜짐 (클릭해 끄기) — 배속과 상관없이 같은 빠르기로 들려요";
}
function stopBusAnnouncement() {
  if (busAnnounceTimer) {
    clearTimeout(busAnnounceTimer);
    busAnnounceTimer = 0;
  }
  try { window.speechSynthesis?.cancel(); } catch (err) { /* 미지원 브라우저 무시 */ }
}
function unlockBusSpeech() {
  if (busSpeechUnlocked || !("speechSynthesis" in window)) return;
  busSpeechUnlocked = true;
  try {
    window.speechSynthesis.getVoices();
    const u = new SpeechSynthesisUtterance("");
    u.lang = "ko-KR";
    u.volume = 0;
    window.speechSynthesis.speak(u);
  } catch (err) { /* 무시 */ }
}
function setBusVoiceOn(on) {
  busVoiceOn = !!on;
  try { localStorage.setItem("roymaker-nb-bus-voice", busVoiceOn ? "1" : "0"); } catch (err) { /* 무시 */ }
  if (!busVoiceOn) stopBusAnnouncement();
  else unlockBusSpeech();
  updateBusVoiceBtn();
}
function cleanStopNameForSpeech(name) {
  return String(name || "")
    .replace(/(\d),(\d)/g, "$1 $2")
    .replace(/[·./]+/g, ", ")
    .replace(/\s+/g, " ")
    .trim();
}
function pickKoreanVoice() {
  const voices = window.speechSynthesis?.getVoices?.() || [];
  const ko = voices.filter((v) => /^ko/i.test(v.lang || ""));
  if (!ko.length) return null;
  return ko.find((v) => /google|yuna|sora|heami|samsung|natural/i.test(v.name || "")) || ko[0];
}
function announceBusStop(curName, nextName, stopKey) {
  if (busFlowState?.phase !== "riding") return;
  if (!busVoiceOn || !soundOn || document.hidden) return;
  if (!curName || curName === "-") return;
  if (stopKey && stopKey === lastAnnouncedStopKey) return;
  lastAnnouncedStopKey = stopKey || `${curName}:${nextName || ""}`;
  stopBusAnnouncement();
  ensureAudio();
  if (audioCtx && audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
  playBusAnnounceChime();
  if (!("speechSynthesis" in window)) return;
  const curSpoken = cleanStopNameForSpeech(curName);
  const hasNext = nextName && nextName !== "-" && nextName !== curName;
  const nextSpoken = hasNext ? cleanStopNameForSpeech(nextName) : "";
  const text = nextSpoken
    ? `이번 정류장은 ${curSpoken}입니다. 다음 정류장은 ${nextSpoken}입니다.`
    : `이번 정류장은 ${curSpoken}입니다.`;
  const rate = 1.02; // 배속(X2~X4)과 상관없이 X1과 같은 빠르기 — 다음 정류장에 닿으면 위에서 이전 안내를 끊는다
  busAnnounceTimer = setTimeout(() => {
    busAnnounceTimer = 0;
    if (busFlowState?.phase !== "riding" || !busVoiceOn || !soundOn || document.hidden) return;
    try {
      window.speechSynthesis.cancel();
      const utter = new SpeechSynthesisUtterance(text);
      utter.lang = "ko-KR";
      const voice = pickKoreanVoice();
      if (voice) utter.voice = voice;
      utter.rate = rate;
      utter.pitch = 1.04;
      utter.volume = 0.92;
      window.speechSynthesis.speak(utter);
    } catch (err) { /* 무시 */ }
  }, 340);
}
function setBusViewMode(mode) {
  busViewMode = mode;
  busViewGroupEl?.querySelectorAll("[data-busview]").forEach((b) => b.classList.toggle("active", b.dataset.busview === mode));
  const car = busFlowState?.phase === "riding" ? busFlowState.car : null;
  if (!car) return;
  const h = busHeadingOf(car);
  // camYaw는 "카메라가 캐릭터에서 떨어져 있는 방향"이라, 바라보는 방향은 camYaw + π 이다
  if (mode === "sky") {
    camYaw = h + Math.PI; // 버스 뒤에서 진행방향을 바라보며
    camPitch = 0.52; // 위에서 내려다보는 탑뷰
    camDistance = 4.6;
  } else if (mode === "driver") {
    camYaw = h + Math.PI;
    camPitch = 0.05;
  } else {
    camYaw = h + Math.PI + (mode === "left" ? BUS_SIDE_LOOK : -BUS_SIDE_LOOK);
    camPitch = 0.06;
  }
}
function showBusViewButtons(on) {
  [danceBtnEl, walkBtnEl, runBtnEl, jumpBtnEl, dpadEl].forEach((el) => { if (el) el.hidden = on; });
  if (busViewGroupEl) busViewGroupEl.hidden = !on;
  if (busSpeedGroupEl) busSpeedGroupEl.hidden = !on;
  if (!on) setBusSpeedMultiplier(1);
  else updateBusVoiceBtn();
}
function setBusSpeedMultiplier(mult) {
  busSpeedMultiplier = mult;
  busSpeedGroupEl?.querySelectorAll("[data-busspeed]").forEach((b) => b.classList.toggle("active", Number(b.dataset.busspeed) === mult));
  updateBusVoiceBtn();
}
function showBottomToast(text, ms = 2800) {
  if (!bottomToastEl) { showToast(text, ms); return; }
  bottomToastEl.textContent = text;
  bottomToastEl.hidden = false;
  clearTimeout(bottomToastTimer);
  bottomToastTimer = setTimeout(() => { bottomToastEl.hidden = true; }, ms);
}
// 버스 전광판: 타고 있는 동안 항상 떠 있고, 정류장을 "출발"하는 순간 바로 이번/다음 정류장
// 이름을 갱신한다(도착해서가 아니라). 실제 노선 순서(car.routeStops / busline.csv)로 "다음"을
// 찾고, 이름은 busstops.csv에서, 노선 머리글은 businfo.csv의 desc(기점↔종점)에서 가져온다.
function showBusLed(st, car) {
  if (!ledEl || !ledCurrentEl || !ledNextEl) return;
  if (car?.isShuttle) {
    ledCurrentEl.textContent = "우리집 앞";
    ledNextEl.textContent = "-";
    if (ledRouteEl) ledRouteEl.textContent = `🚐 ${car.shuttleTitle || "학원버스"} · 하원`;
    ledEl.hidden = false;
    return;
  }
  const depId = normalizeStopId(st.place.stopId); // 방금 출발한 정류장(차 안내 기준점일 뿐, 화면엔 안 보여준다)
  const busLabel = car?.busNo || busDefs[car?.busType]?.label || "";
  // "이번"은 곧 도착할 정류장(depId 다음), "다음"은 그 다음 정류장(depId+2)이다.
  let curId = null, nextId = null;
  if (car?.routeStops && car.routeStops.length >= 2) {
    const rIdx = car.routeStops.findIndex((rs) => rs.stopId === depId);
    if (rIdx >= 0) {
      curId = car.routeStops[(rIdx + 1) % car.routeStops.length].stopId;
      nextId = car.routeStops[(rIdx + 2) % car.routeStops.length].stopId;
    }
  }
  if (!curId) {
    const route = busRoutes.get(busLabel);
    const idx = route ? route.indexOf(depId) : -1;
    if (idx >= 0) {
      curId = route[(idx + 1) % route.length];
      nextId = route[(idx + 2) % route.length];
    }
  }
  const depInfo = busStopData.get(depId);
  const fallbackCur = depInfo?.routes.find((r) => r.busNo === busLabel)?.nextStop;
  const curName = (curId && busStopData.get(curId)?.stopName) || fallbackCur || "-";
  ledCurrentEl.textContent = curName;
  const curInfo = curId ? busStopData.get(curId) : null;
  const fallbackNext = curInfo?.routes.find((r) => r.busNo === busLabel)?.nextStop;
  const nextName = (nextId && busStopData.get(nextId)?.stopName) || fallbackNext || "-";
  ledNextEl.textContent = nextName;
  if (ledRouteEl) {
    const bi = busInfoByNo.get(busLabel);
    ledRouteEl.textContent = busLabel ? `${busLabel}번${bi?.desc ? ` (${bi.desc.replace(/↔/g, "-")})` : ""}` : "";
  }
  ledEl.hidden = false;
  if (busFlowState?.phase === "riding" && (!car || busFlowState.car === car)) {
    announceBusStop(curName, nextName, `${busLabel}:${depId}:${curId || curName}`);
  }
}
function hideBusLed() {
  if (ledEl) ledEl.hidden = true;
}
const BUS_APPROACH_DOOR_RADIUS = 5.5 * WORLD_SCALE; // 버스 앞문(앞쪽 옆) 기준 탑승 가능 거리(raw 5.5m)
const BUS_APPROACH_CENTER_RADIUS = 4.5 * WORLD_SCALE; // 버스 중심 기준 탑승 가능 거리(raw 4.5m)
function playerNearStoppedBus(car) {
  if (!character || !car || !car.active || car.type !== "bus" || car.mode !== "road") return false;
  if (!car.lastStop || car.dwell <= 0 || car.awaitingBoard) return false;
  if (car.boardDeclinedStop === car.lastStop) return false;
  const cp = character.position;
  // 앞문(우측 앞)과 차체 중심 중 어느 쪽이든 가까이 도달하면 탑승 가능
  const doorX = car.x + car.fx * 0.42 - car.fz * 0.2;
  const doorZ = car.z + car.fz * 0.42 + car.fx * 0.2;
  if (Math.hypot(cp.x - doorX, cp.z - doorZ) <= BUS_APPROACH_DOOR_RADIUS) return true;
  if (Math.hypot(cp.x - car.x, cp.z - car.z) <= BUS_APPROACH_CENTER_RADIUS) return true;
  return false;
}
function findStoppedBusForStop(stopId) {
  for (const car of cars) {
    if (!car.active || car.type !== "bus" || car.mode !== "road") continue;
    if (!car.lastStop || car.dwell <= 0 || car.awaitingBoard) continue;
    if (car.boardDeclinedStop === car.lastStop) continue;
    const stId = car.lastStop.stopId || (car.lastStop.place?.stopId != null ? normalizeStopId(car.lastStop.place.stopId) : "");
    if (stId && stId === stopId) return car;
  }
  return null;
}
function findStoppedBusNearPlayer() {
  for (const car of cars) {
    if (playerNearStoppedBus(car)) return car;
  }
  return null;
}
function promptDirectBusBoard(car, alreadyStopped = true) {
  if (currentErrand || is3DWorldPaused()) return;
  const stStopId = car.lastStop?.stopId || (car.lastStop?.place?.stopId != null ? normalizeStopId(car.lastStop.place.stopId) : "");
  const busLabel = car.busNo || busDefs[car.busType]?.label || "버스";
  busPromptBusy = true;
  car.awaitingBoard = true;
  if (stStopId) busStopDismissed = stStopId;
  window.onBusDirectArrival?.({ label: busLabel, stopId: stStopId, car, alreadyStopped });
}
function updateBusStopProximity() {
  if (!character || currentErrand || flyMode || is3DWorldPaused()) return;
  if (busFlowState?.phase === "waiting") {
    rescueLateBus();
    // 기다리는 중엔 자유롭게 움직일 수 있게 했으니, 정류장에서 10m(raw) 이상 멀어지면 자동으로 대기를 접는다
    const stop = busStopCheckPoints.find((b) => b.stopId === busFlowState.stopId);
    if (stop && Math.hypot(character.position.x - stop.x, character.position.z - stop.z) > 10 * WORLD_SCALE) {
      busFlowState = null;
      busPromptBusy = false;
      busStopDismissed = null; // 다시 가까워지면 팝업이 또 뜨도록
      if (window.onBusArrival) window.onBusArrival({ cancelled: true });
    }
    return;
  }
  if (busPromptBusy && !busFlowState && busStopDismissed) {
    // 정류장 대기 팝업이 떠 있는데 이미 정차 중인 버스에 바짝 다가갔다면 팝업을 접고 바로 탑승을 묻게 넘긴다
    if (findStoppedBusNearPlayer()) {
      window.dismissChoicePrompt?.("busStopArrival", "pass");
      return;
    }
    // "기다린다/지나간다" 팝업이 떠 있는 동안 클릭 없이 10m 이상 멀어지면 그냥 닫는다
    const stop = busStopCheckPoints.find((b) => b.stopId === busStopDismissed);
    if (stop && Math.hypot(character.position.x - stop.x, character.position.z - stop.z) > BUS_INFO_POPUP_RADIUS) {
      window.dismissChoicePrompt?.("busStopArrival", "pass");
    }
    return;
  }
  if (busFlowState || busPromptBusy || !busStopCheckPoints.length) return;
  // 미리 예약하지 않았더라도 정류장에 서 있는 버스 앞에 도달하면 바로 탑승 여부를 묻는다
  const nearStoppedBus = findStoppedBusNearPlayer();
  if (nearStoppedBus) {
    promptDirectBusBoard(nearStoppedBus, true);
    return;
  }
  const cp = character.position;
  let near = null;
  let bestD = Infinity;
  for (const bs of busStopCheckPoints) {
    const d = Math.hypot(cp.x - bs.x, cp.z - bs.z);
    if (d <= BUS_BOARD_RADIUS && d < bestD) { bestD = d; near = bs; }
  }
  if (!near) {
    if (busStopDismissed) {
      const prev = busStopCheckPoints.find((b) => b.stopId === busStopDismissed);
      if (!prev || Math.hypot(cp.x - prev.x, cp.z - prev.z) > BUS_BOARD_EXIT_RADIUS) busStopDismissed = null;
    }
    return;
  }
  // 이 정류장에 이미 버스가 서 있다면 "기다린다/지나간다" 대신 바로 탑승 여부를 묻는다
  const stoppedHere = findStoppedBusForStop(near.stopId);
  if (stoppedHere) {
    promptDirectBusBoard(stoppedHere, true);
    return;
  }
  if (busStopDismissed === near.stopId) return;
  busStopDismissed = near.stopId;
  busPromptBusy = true;
  window.onBusStopArrival?.(near.stopId);
}
const BUS_INFO_POPUP_RADIUS = 10 * WORLD_SCALE; // raw 10m
function renderBusStopInfoPopup(stopId) {
  if (!busStopPopupEl) return;
  const info = busStopData.get(stopId) || { stopName: "버스정류장", routes: [] };
  const routesHtml = info.routes.length
    ? info.routes.slice(0, 3).map((r) => `
      <div class="nb-busstop-route">
        <b class="bus-num">${r.busNo}</b><span class="nb-busstop-type">${r.type || ""}</span>
        <div class="nb-busstop-desc">${r.desc || ""}</div>
        <div class="nb-busstop-prevnext">◀ ${r.prevStop || "-"}  ${r.nextStop || "-"} ▶</div>
      </div>`).join("")
    : `<div class="nb-busstop-route">운행 노선 정보 없음</div>`;
  busStopPopupEl.innerHTML = `
    <div class="nb-busstop-name">${info.stopName || "버스정류장"}</div>
    <div class="nb-busstop-id">ID ${stopId}</div>
    ${routesHtml}`;
}
function hideBusStopInfoPopup() {
  if (busStopPopupShownId === null) return;
  busStopPopupShownId = null;
  busStopPopupEl?.classList.remove("visible");
}
// 정류장 10m 이내면 화면 좌측에 계속 떠 있는 2D 팝업(쉘터 옆 3D 간판 대신) — 타는 중엔
// 캐릭터 위치가 버스를 따라가서 지나치는 모든 정류장마다 뜨면 정신없으니 숨긴다(전광판이 대신한다).
function updateBusStopInfoPopup() {
  if (!busStopPopupEl || !character || flyMode || busFlowState?.phase === "riding" || !busStopCheckPoints.length) {
    hideBusStopInfoPopup();
    return;
  }
  const cp = character.position;
  let near = null, bestD = Infinity;
  for (const bs of busStopCheckPoints) {
    const d = Math.hypot(cp.x - bs.x, cp.z - bs.z);
    if (d <= BUS_INFO_POPUP_RADIUS && d < bestD) { bestD = d; near = bs; }
  }
  if (!near) {
    hideBusStopInfoPopup();
    return;
  }
  if (busStopPopupShownId !== near.stopId) {
    busStopPopupShownId = near.stopId;
    renderBusStopInfoPopup(near.stopId);
  }
  busStopPopupEl.classList.add("visible");
}
// ── 🚇 지하철역 근처 안내 팝업: 출입구 가까이(SUBWAY_INFO_RADIUS) 오면 출입구 위에 노선색·번호·역번호·노선명이 떠 있고,
// 멀어지면 사라진다(들어갈지 묻는 창과는 따로 — 지나가기만 해도 보인다) ──
const SUBWAY_INFO_RADIUS = 28 * WORLD_SCALE; // 뜨는 거리(raw 28m)
const SUBWAY_INFO_HIDE = 34 * WORLD_SCALE; // 사라지는 거리(조금 더 멀리 — 경계에서 깜빡이지 않게)
let subwayInfoEl = null, subwayInfoPlace = null;
const subwayInfoV = new THREE.Vector3();
function subwayInfoHtml(place) {
  const rows = window.getSubwayStationInfo?.(place.station) || [];
  // 출입구에 노선을 적어 두었으면 그 노선을 맨 앞에
  rows.sort((a, b) => (b.line === place.line) - (a.line === place.line));
  const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const lines = rows.length
    ? rows.map((r) => `<div class="nb-sw-line${r.planned ? " planned" : ""}"><span class="nb-sw-num" style="background:${r.color}">${esc(r.short)}</span><span class="nb-sw-code" style="border-color:${r.color}">${esc(r.id)}</span><span class="nb-sw-lname">${esc(r.line)}${r.planned ? " (공사 중)" : ""}</span></div>`).join("")
    : `<div class="nb-sw-line"><span class="nb-sw-lname">${esc(place.line || "지하철")}</span></div>`;
  const exitTxt = place.exitNo ? `<span class="nb-sw-exit">${esc(place.exitNo)}번 출구</span>` : "";
  return `<div class="nb-sw-head"><span class="nb-sw-icon">🚇</span><b>${esc(place.station)}역</b>${exitTxt}</div>${lines}`;
}
function updateSubwayInfoPopup() {
  if (!character || !camera || flyMode || busFlowState?.phase === "riding" || !SUBWAY_EXIT_PLACES.length) {
    if (subwayInfoEl) subwayInfoEl.classList.remove("visible");
    subwayInfoPlace = null;
    return;
  }
  const cp = character.position;
  let near = null, bestD = Infinity;
  for (const p of SUBWAY_EXIT_PLACES) {
    const d = Math.hypot(cp.x - p.x * WORLD_SCALE, cp.z - p.z * WORLD_SCALE);
    const lim = p === subwayInfoPlace ? SUBWAY_INFO_HIDE : SUBWAY_INFO_RADIUS;
    if (d <= lim && d < bestD) { bestD = d; near = p; }
  }
  if (!near) {
    if (subwayInfoEl) subwayInfoEl.classList.remove("visible");
    subwayInfoPlace = null;
    return;
  }
  if (!subwayInfoEl) {
    const host = busStopPopupEl?.parentElement || renderer?.domElement?.parentElement;
    if (!host) return;
    subwayInfoEl = document.createElement("div");
    subwayInfoEl.className = "nb-subway-info";
    host.appendChild(subwayInfoEl);
  }
  if (subwayInfoPlace !== near) {
    subwayInfoPlace = near;
    subwayInfoEl.innerHTML = subwayInfoHtml(near);
  }
  // 출입구 지붕 위(raw 약 5.5m)에 붙여 화면에 띄운다 — 화면 밖이면 가장자리에 붙잡아 둔다
  const x = near.x * WORLD_SCALE, z = near.z * WORLD_SCALE;
  subwayInfoV.set(x, groundHeightAt(x, z, getTerrainY(x, z)) + 5.5 * WORLD_SCALE, z).project(camera);
  const host = subwayInfoEl.parentElement;
  const W = host.clientWidth, H = host.clientHeight;
  // 출입구가 화면 밖(뒤·하늘을 올려다볼 때 등)이면 잠깐 숨긴다 — 다시 보이면 그 위에 뜬다
  if (subwayInfoV.z > 1 || Math.abs(subwayInfoV.x) > 1.15 || Math.abs(subwayInfoV.y) > 1.15) { subwayInfoEl.classList.remove("visible"); return; }
  let sx = (subwayInfoV.x * 0.5 + 0.5) * W, sy = (-subwayInfoV.y * 0.5 + 0.5) * H;
  const ew = subwayInfoEl.offsetWidth || 180, eh = subwayInfoEl.offsetHeight || 80;
  sx = Math.max(ew / 2 + 8, Math.min(W - ew / 2 - 8, sx));
  sy = Math.max(eh + 8, Math.min(H - 8, sy));
  subwayInfoEl.style.left = `${sx.toFixed(1)}px`;
  subwayInfoEl.style.top = `${sy.toFixed(1)}px`;
  subwayInfoEl.classList.add("visible");
}
window.setBusPromptBusy = function setBusPromptBusy(v) {
  busPromptBusy = !!v;
};
window.finishBusBoardPrompt = function finishBusBoardPrompt(car) {
  if (car) {
    car.awaitingBoard = false;
    car.boardDeclinedStop = car.lastStop || true; // 이 정류장에 서 있는 동안 다시 묻지 않는다
  }
};
window.getBusStopInfo = function getBusStopInfo(stopId) {
  const id = normalizeStopId(stopId);
  const info = busStopData.get(id);
  return info
    ? { stopId: id, ...info }
    : { stopId: id, stopName: "버스정류장", routes: [] };
};
window.startBusWait = function startBusWait(stopId, selectedBus) {
  const normId = normalizeStopId(stopId);
  busFlowState = { phase: "waiting", stopId: normId, selectedBus, waitSec: 0, lastTick: performance.now() };
  // 기다리기로 한 노선 버스를 정류장까지 게임 시간 2.5~4분 거리의 노선 위로 옮겨 곧 다가오게 한다(5분 안에 도착).
  bringAwaitedBusUpstream(normId, selectedBus);
};
window.cancelBusWait = function cancelBusWait() {
  busFlowState = null;
  busPromptBusy = false;
};
window.boardBusNow = function boardBusNow(car) {
  if (flyMode) setFlyMode(false, { silent: true });
  // 기다리던 중(다른 정류장 대기 루프 등)이었다면 그 대기 약속도 같이 정리한다
  if (busFlowState?.phase === "waiting" && window.onBusArrival) window.onBusArrival({ cancelled: true });
  busFlowState = { phase: "riding", car };
  busPromptBusy = false;
  lastAnnouncedStopKey = null;
  unlockBusSpeech();
  setBusSpeedMultiplier(1);
  if (car) { car.awaitingBoard = false; car.dwell = Math.min(car.dwell || 0, 1.0); car.boardDeclinedStop = null; }
  if (character) character.visible = false;
  if (busStopBtnEl) busStopBtnEl.hidden = false;
  if (car?.lastStop) showBusLed(car.lastStop, car);
  // 탑승하면 자동으로 스카이뷰(버스 뒤 위에서 진행방향을 내려다봄)로 — 이후 드래그로 돌려도 그 상대
  // 각도가 버스 회전에 맞춰 그대로 유지된다. 걷기·뛰기 버튼 대신 시점 버튼 4개를 보여 준다.
  if (car) {
    if (!preBusCam) preBusCam = { pitch: camPitch, distance: camDistance };
    // null로 둬서 updateCars의 첫 프레임에서 바로 그 자리 값으로 시드되게 한다(여기서 미리 재면
    // updateCars가 쓰는 groundY와 살짝 어긋나 높이 쪽이 NaN처럼 꼬일 수 있다)
    ridingBusLastHeading = null;
    ridingBusSmoothedGroundY = null;
    setBusViewMode("sky");
    showBusViewButtons(true);
  }
  syncFlyControls();
};
// main.js가 "하차한다/그냥 간다" 선택을 받은 뒤 결과를 알려오면 실제로 내리거나(disembark=true)
// 하차벨 요청만 취소한다(그대로 탑승 유지).
window.resolveBusStopRequest = function resolveBusStopRequest(car, disembark) {
  car.playerRequestedStop = false;
  car.alightPromptOpen = false;
  if (disembark && busFlowState?.phase === "riding" && busFlowState.car === car) disembarkBus(car);
};
function disembarkBus(car) {
  stopBusAnnouncement();
  lastAnnouncedStopKey = null;
  if (car.alightPromptOpen) {
    car.alightPromptOpen = false;
    window.dismissChoicePrompt?.("busAlight", "closed"); // 이미 내렸으니 떠 있던 하차 선택 창은 그냥 닫는다
  }
  busFlowState = null;
  busPromptBusy = false;
  ridingBusLastHeading = null;
  ridingBusSmoothedGroundY = null;
  car.playerRequestedStop = false;
  car.awaitingBoard = false;
  car.boardDeclinedStop = car.lastStop || true; // 방금 내린 버스에 바로 다시 타라고 묻지 않게
  if (character) {
    character.visible = true;
    const rx = -car.fz, rz = car.fx;
    const dx = car.x + rx * 0.65, dz = car.z + rz * 0.65;
    character.position.set(dx, groundHeightAt(dx, dz), dz);
    const stopId = car.lastStop?.stopId;
    if (stopId) busStopDismissed = stopId;
  }
  if (busStopBtnEl) busStopBtnEl.hidden = true;
  hideBusLed();
  showBusViewButtons(false);
  busViewMode = "sky";
  if (preBusCam) {
    camPitch = preBusCam.pitch;
    camDistance = preBusCam.distance;
    preBusCam = null;
  }
  syncFlyControls();
}
// 하차벨: 달리는 중이면 다음 정류장에서 내리겠다고 알리고, 이미 정류장에 서 있으면(문 열린 채
// 정차 중) 바로 내린다. 하차 선택 창이 떠 있는 중에 눌러도 "하차한다"로 친다.
function pressBusStopBell() {
  if (busFlowState?.phase !== "riding") return;
  const car = busFlowState.car;
  ensureAudio();
  playBusStopBell();
  if (car.alightPromptOpen) {
    window.dismissChoicePrompt?.("busAlight", "off");
    return;
  }
  const stoppedAtStop = car.mode === "road" && car.lastStop && (car.dwell > 0 || car.awaitingBoard) && car.speed < 0.35;
  if (stoppedAtStop) {
    const name = busStopData.get(car.lastStop.stopId)?.stopName || "정류장";
    showBottomToast(`🔔 하차벨을 눌렀다 — ${name}에서 내린다`);
    disembarkBus(car);
    return;
  }
  car.playerRequestedStop = true;
  // 전광판의 "이번"이 곧 설 정류장이다("다음"은 그 다음 정류장)
  const nextName = (ledCurrentEl && !ledEl?.hidden && ledCurrentEl.textContent) || "다음 정류장";
  showBottomToast(`🔔 버스 하차벨을 눌렀다 (다음 정류장 : ${nextName})`);
}
// 지도 위 여러 자리에 똑같이 반복되는 모델(지금은 버스정류장 쉘터 하나뿐)은 자리마다 따로
// 불러오면(파싱·GPU 업로드 중복) 낭비라, 맨 처음 한 번만 받아 둔 원본을 clone()해서 쓴다 —
// 이후 지형 맞춤·메시 합치기 등은 각 clone마다 평소대로 그대로 거친다(자리·지형이 저마다 다르니까).
// 버스정류장은 쉘터 glb가 실제보다 작게 만들어져 있어서, 지도에 놓인 모든 정류장(앞으로 추가될 것 포함)을
// 기본 1.5배로 키운다. 장소에 scaleRatio를 따로 넣으면 그 값을 그대로 쓴다.
const BUS_STOP_SCALE = 1.5;
function placeScaleRatio(place) {
  return place.scaleRatio ?? (place.type === "버스정류장" ? BUS_STOP_SCALE : 1);
}
const SHARED_PLACE_MODEL_PATHS = new Set(["models/asset_버스정류장.glb", ...Object.values(SUBWAY_LINE_MODELS), SUBWAY_DEFAULT_MODEL, ...SUBWAY_EXTRA_MODELS]);
const sharedPlaceModelCache = {}; // path → 원본 gltf.scene(절대 직접 쓰지 않고 clone()만 꺼내 쓴다)

function loadPlaceModelInto(entry) {
  entry.loading = true;
  const modelPath = entry.place.model;
  const isShared = SHARED_PLACE_MODEL_PATHS.has(modelPath);
  if (isShared && sharedPlaceModelCache[modelPath]) {
    onPlaceModelReady(entry, { scene: sharedPlaceModelCache[modelPath].clone(true) });
    return;
  }
  gltfLoader.load(
    `${modelPath}?v=${ASSET_VERSION}`,
    (gltf) => {
      if (isShared && !sharedPlaceModelCache[modelPath]) sharedPlaceModelCache[modelPath] = gltf.scene.clone(true);
      // 다 받은 모델은 바로 붙이지 않고 줄을 세워 한 프레임에 하나씩 붙인다(동시에 여러 개 받아도 화면이 덜 끊기게)
      entry.queued = true;
      modelReadyQueue.push([entry, gltf]);
    },
    undefined,
    (err) => {
      entry.loading = false;
      entry.failed = true; // 파일이 없거나 깨졌으면 다시 받으려고 계속 요청하지 않는다(임시 매싱이 그대로 보인다)
      console.warn(`${entry.place.name} 모델을 못 불러왔다`, err);
    }
  );
}
function onPlaceModelReady(entry, gltf) {
      entry.loading = false;
      // 로딩하는 동안 캐릭터가 다시 멀어졌으면 받아 둔 모델을 바로 버린다
      const curDist = character ? Math.hypot(character.position.x - entry.px, character.position.z - entry.pz) : Infinity;
      if (curDist > modelUnloadRangeFor(entry.place.id)) return;
      const model = gltf.scene;
      const modelScale = WORLD_SCALE * placeScaleRatio(entry.place);
      model.scale.setScalar(modelScale);
      model.position.set(entry.px, 0, entry.pz);
      model.rotation.y = entry.place.rotationDeg != null ? THREE.MathUtils.degToRad(entry.place.rotationDeg) : entry.rotY;
      model.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(model);
      // GLB 안에 1층 출입구 하단 기준 노드(Anchor_1F / Entrance_1F / Ground_1F / Floor_1F)가 있으면
      // 그 노드의 높이를 1층 바닥(y=0) 기준으로 삼고, 출입구 XZ 위치를 기록해 지형 높이에 정확히 맞춘다.
      let anchor1FNode = null;
      model.traverse((o) => {
        if (!anchor1FNode && /^(?:Anchor_1F|Ground_1F|Entrance_1F|Floor_1F|1F_Anchor|1F_Ground|1F_Entrance)$/i.test(o.name || "")) {
          anchor1FNode = o;
        }
      });
      let anchorFloorY = null;
      if (anchor1FNode) {
        if (anchor1FNode.isMesh) {
          const ab = new THREE.Box3().setFromObject(anchor1FNode);
          anchorFloorY = ab.min.y;
          model.userData._nbAnchor1FXZ = [(ab.min.x + ab.max.x) * 0.5, (ab.min.z + ab.max.z) * 0.5];
        } else {
          const ap = new THREE.Vector3().setFromMatrixPosition(anchor1FNode.matrixWorld);
          anchorFloorY = ap.y;
          model.userData._nbAnchor1FXZ = [ap.x, ap.z];
        }
      }
      // 대부분 모델은 y=0이 1층 바닥이고 음수 Y(지하 1~2층·계단·기초)는 땅속으로 들어가야 하므로,
      // box.min.y가 음수일 때 건물을 위로 들어올리지 않는다(0보다 위에 떠 있는 모델만 바닥으로 내린다).
      const floorY = entry.place.terrain === "baked"
        ? 0
        : MODEL_FLOOR_OVERRIDE[entry.place.id] ?? (anchorFloorY != null ? anchorFloorY : Math.max(0, box.min.y));
      model.position.y -= floorY;
      if (entry.place.terrain !== "baked") model.position.y += MODEL_Y_LIFT_OVERRIDE[entry.place.id] ?? DEFAULT_MODEL_Y_LIFT;
      entry.group.add(model);
      markShadowCandidatesDirty(); // 새 건물이 붙었으니 그림자 후보 목록을 다시 모은다
      entry.group.updateMatrixWorld(true);
      const isCommBase = isParkHillsCommunityBaseModel(entry.place);
      const isParkHillsBldg = isParkHillsApartmentPlace(entry.place);
      const isParkHillsGate = entry.place.id === 201 || entry.place.id === 202;
      const isPreMergedUnified = isCommBase && !!model.getObjectByName("ParkHills_Walkable_Surface");
      if (entry.place.id === 27 && entry.place.model?.includes("place_롯데마트.glb")) {
        adaptLotteMartToTerrain(entry, model);
      } else if (isCommBase) {
        conformParkHillsCommunityModel(entry, model);
      } else {
        if (!isParkHillsBldg) {
          conformModelToSlopedShapes(model, entry.group.position.y + model.position.y, entry.groundY);
        }
        if (entry.place.id === 201) {
          conformParkHillsBackGateApron(entry, model);
        } else if (entry.place.id === 202) {
          conformParkHillsFrontGateApron(entry, model);
        }
        preparePlaceEnvCleanup(entry, model, modelScale);
      }
      if (isParkHillsBldg && !isPreMergedUnified) {
        tagParkHillsBuildingWalkMeshes(model);
      } else if (isParkHillsGate) {
        model.traverse((o) => {
          if (o.isMesh && /^(?:Interior_Complex_Driveway|Inner_Entrance_Road|Crosswalk_Road_Pad|Sidewalk_)/i.test(o.name || "")) {
            o.userData._nbWalkPrio = 2;
          }
        });
      }
      if (!isPreMergedUnified && !isCommBase) {
        mergeModelMeshes(model); // 같은 재질 조각을 합쳐 그리기 명령 줄이기(경사 밀착·환경 바닥 정리 후)
      }
      const noCastNodes = isCommBase ? collectParkHillsNoCastNodes(model) : new Set();
      model.traverse((o) => {
        if (o.isMesh) {
          o.castShadow = !noCastNodes.has(o);
          o.receiveShadow = true;
          // terrain: "baked" — 모델 안에 단차(높이)가 이미 들어 있으니 게임이 땅 높이만큼 또 올리지 않는다
          if (entry.place.terrain === "baked") {
            (Array.isArray(o.material) ? o.material : [o.material]).forEach((mt) => { if (mt) { mt.defines = { ...(mt.defines || {}), NB_TERRAIN_BAKED: "" }; mt.needsUpdate = true; } });
          }
        }
      });
      settleBuildingBase(entry, model);
      if (!(entry.place.id === 27 && entry.place.model?.includes("place_롯데마트.glb")) && !isCommBase) {
        snapPlaceEnvPropsToTerrain(entry, model);
      }
      if (isCommBase || isParkHillsBldg || isParkHillsGate) {
        buildParkHillsWalkIndex(model);
        if (isCommBase && !isPreMergedUnified) {
          mergeModelMeshes(model, { includeWalkable: true });
        }
        if (character && !jumping) {
          character.position.y = groundHeightAt(character.position.x, character.position.z);
        }
        if (mom) {
          mom.position.y = groundHeightAt(mom.position.x, mom.position.z);
        }
      }
      entry.loadedModel = model;
      fitShopToModel(entry); // 입간판이 건물 안에 들어갔으면 옮기고, 문 닫은 시간엔 셔터
      if (entry.placeholder) entry.placeholder.visible = false;
}

const PARKHILLS_NOCAST_RE = /^(?:Walk_1F_Building|Walk_Promenade_Ramp|Walk_Upper_Deck|Walk_Lower_Deck|Walk_Roads|Walk_EastPortal_Driveway|Shop_105_Emart24_Shinhyup_Ads|Lower_Deck_TopSurface|Upper_Deck_TopSurface|Internal_Roads_And_Walkways|Promenade_Main_L_Path|EastPortal2_SlopedDriveway|NW_Community_RoofGarden|RoundPark_StripedFloor|Smooth_Ground_Transition_Aprons|SmoothSlope_|SmoothApron_|Shop105_RoofTerrace|NorthShop_RoofTerrace|Walkway_1F_(?:Base)?Deck|Walkway_NE_CircularPath)/i;
function collectParkHillsNoCastNodes(model) {
  const noCast = new Set();
  model.traverse((o) => {
    if (PARKHILLS_NOCAST_RE.test(o.name || "")) {
      o.traverse((c) => noCast.add(c));
    }
  });
  return noCast;
}

// 게임 시작 시 도로·보도·지형 메시 정리보다 먼저 금파힐 통합 모델(place_금파힐통합/261206 등)을 불러와
// 보행 표면 색인(parkHillsWalkIndices)을 채워 둔다 — 그래야 단지 내 도로·보도·울타리·
// 정문/후문 진입로가 처음부터 GLB 바닥면 높이에 맞춰지고, GameMap.glb 언덕 메시도 깔끔히 눌린다.
function preloadParkHillsBaseModel() {
  const basePlace = PLACES.find((p) => p.model && isParkHillsCommunityBaseModel(p));
  if (!basePlace) return Promise.resolve(null);
  return new Promise((resolve) => {
    gltfLoader.load(
      `${basePlace.model}?v=${ASSET_VERSION}`,
      (gltf) => {
        const px = basePlace.x * WORLD_SCALE;
        const pz = basePlace.z * WORLD_SCALE;
        const rotY = basePlace.diagonal ? Math.PI / 4 : 0;
        const groundY = (basePlace.y || 0) * WORLD_SCALE;
        const terrainY = PARKHILLS_DECK_BASE_RAW_Y * WORLD_SCALE;
        const group = new THREE.Group();
        group.position.y = terrainY + groundY;
        const model = gltf.scene;
        const modelScale = WORLD_SCALE * placeScaleRatio(basePlace);
        model.scale.setScalar(modelScale);
        model.position.set(px, 0, pz);
        model.rotation.y = basePlace.rotationDeg != null ? THREE.MathUtils.degToRad(basePlace.rotationDeg) : rotY;
        model.updateMatrixWorld(true);
        const box = new THREE.Box3().setFromObject(model);
        const floorY = basePlace.terrain === "baked" ? 0 : Math.max(0, box.min.y);
        model.position.y -= floorY;
        if (basePlace.terrain !== "baked") model.position.y += MODEL_Y_LIFT_OVERRIDE[basePlace.id] ?? DEFAULT_MODEL_Y_LIFT;
        group.add(model);
        group.updateMatrixWorld(true);
        group.userData.collide = true;
        const preEntry = { place: basePlace, px, pz, rotY, group, groundY, terrainY, eastParkingPortalAdded: false };
        const isPreMergedUnified = !!model.getObjectByName("ParkHills_Walkable_Surface");
        conformParkHillsCommunityModel(preEntry, model);
        const noCastNodes = collectParkHillsNoCastNodes(model);
        model.traverse((o) => {
          if (o.isMesh) {
            o.castShadow = !noCastNodes.has(o);
            o.receiveShadow = true;
            if (basePlace.terrain === "baked") {
              (Array.isArray(o.material) ? o.material : [o.material]).forEach((mt) => {
                if (mt) { mt.defines = { ...(mt.defines || {}), NB_TERRAIN_BAKED: "" }; mt.needsUpdate = true; }
              });
            }
          }
        });
        settleBuildingBase(preEntry, model);
        // 미병합 통합 모델(place_금파힐261206.glb 등)은 노드 이름을 유지한 채로 보행 색인·옹벽 연장·동측 입구 정합을
        // 먼저 끝낸 뒤 buildStaticScene에서 한꺼번에 병합해 드로우콜을 줄인다.
        buildParkHillsWalkIndex(model);
        resolve({ place: basePlace, model, group, eastParkingPortalAdded: preEntry.eastParkingPortalAdded, isPreMergedUnified });
      },
      undefined,
      (err) => {
        console.warn("[금파힐] 통합 모델 선로딩 실패 — 일반 스트리밍으로 대체", err);
        resolve(null);
      }
    );
  });
}

const modelReadyQueue = []; // [entry, gltf] — 다운로드·해석이 끝나 장면에 붙일 차례를 기다리는 모델
function updateModelStreaming(dt) {
  if (!character || !modelStreamEntries.length) return;
  if (modelReadyQueue.length) {
    const [entry, gltf] = modelReadyQueue.shift();
    entry.queued = false;
    try { onPlaceModelReady(entry, gltf); } catch (err) { entry.loading = false; entry.failed = true; console.warn(`${entry.place.name} 모델 배치 실패`, err); }
  }
  modelStreamTimer += dt;
  if (modelStreamTimer < MODEL_STREAM_CHECK_INTERVAL) return;
  modelStreamTimer = 0;
  const cp = character.position;
  // 다운로드는 가까운 것부터 동시에 여러 개(MAX_CONCURRENT_MODEL_LOADS) — 붙이는 일은 위 줄(modelReadyQueue)에서 한 프레임에 하나씩
  let loadingNow = modelStreamEntries.filter((e) => e.loading && !e.queued).length;
  const want = [];
  modelStreamEntries.forEach((entry) => {
    const dist = Math.hypot(cp.x - entry.px, cp.z - entry.pz);
    entry.streamDist = dist;
    if (dist <= modelLoadRangeFor(entry.place.id)) {
      if (!entry.loadedModel && !entry.loading && !entry.failed) want.push(entry);
    } else if (dist > modelUnloadRangeFor(entry.place.id) && entry.loadedModel && !isParkHillsCommunityBaseModel(entry.place)) {
      parkHillsWalkIndices.delete(entry.loadedModel);
      entry.group.remove(entry.loadedModel);
      disposeObject3D(entry.loadedModel);
      entry.loadedModel = null;
      markShadowCandidatesDirty(); // 건물이 치워졌으니 그림자 후보 목록을 다시 모은다
      removeShopShutter(entry);
      if (entry.placeholder) entry.placeholder.visible = true;
    }
  });
  want.sort((a, b) => a.streamDist - b.streamDist);
  for (const entry of want) {
    if (loadingNow >= MAX_CONCURRENT_MODEL_LOADS) break;
    loadPlaceModelInto(entry);
    loadingNow++;
  }
}
// 2026-11-28엔 버벅임 때문에 1개로 줄였지만, 휴대폰에서 건물이 하나씩 늦게 나타나는 게 더 답답해서(2026-12-07 사용자 요청)
// 다운로드만 동시에 4개로 늘리고, 장면에 붙이는 일은 modelReadyQueue로 한 프레임에 하나씩 나눠 끊김을 막는다.
const MAX_CONCURRENT_MODEL_LOADS = 4;

function buildPlaces(preloadedParkHills = null) {
  PLACES.forEach((place) => {
    const style = TYPE_STYLE[place.type] || TYPE_STYLE["기타"];
    const px = place.x * WORLD_SCALE;
    const pz = place.z * WORLD_SCALE;
    const w = style.w * WORLD_SCALE;
    const d = style.d * WORLD_SCALE;
    // 충돌·단차 발판·스커트 크기에 쓸 "진짜" 가로·세로 — 실측값이 있으면 그걸, 없으면 위의
    // 뭉뚱그린 TYPE_STYLE 크기를 그대로 쓴다(플레이스홀더 박스 크기는 건드리지 않는다).
    const footprintOverride = BUILDING_FOOTPRINT_OVERRIDE[place.id];
    const colW = footprintOverride ? footprintOverride[0] * WORLD_SCALE : w;
    const colD = footprintOverride ? footprintOverride[1] * WORLD_SCALE : d;
    const floors = place.floors || 15;
    let height = Math.max(0.6, floors * 3 * WORLD_SCALE);
    const color = NAME_COLOR_OVERRIDE[place.name] ?? style.color;
    const rotY = place.diagonal ? Math.PI / 4 : 0;

    // 건물 자체(플레이스홀더·실제 glb·교회 첨탑 등)는 전부 이 group에 담아서, 아래
    // updatePlaceVisibility()가 group째로 보이기/숨기기만 하면 되게 한다 — 라벨과 똑같이
    // 캐릭터와 LABEL_VISIBLE_RANGE(약 300m) 안에 있거나 지금 심부름 목적지일 때만 보인다.
    // place.y(기본 0, raw 미터)는 실제 지형 높이와 별개로 건물마다 수동으로 더/덜 얹고 싶을 때
    // 쓰는 값 — group 자체를 그만큼 올리고/내리고, 그 자리 지형 표면까지 이어지는 벽(스커트)을
    // 세워서 "여기만 지대가 더 높다/낮다"는 느낌을 준다.
    const groundY = (place.y || 0) * WORLD_SCALE;
    const isCommBase = isParkHillsCommunityBaseModel(place);
    const deckSi = shapeIndexAt(px, pz);
    const onParkHillsDeck = !isCommBase && deckSi >= 0 && terrainShapes[deckSi].name.includes("금파힐 커뮤니티");
    // 건물 바닥은 보도 높이(SIDEWALK_TOP_Y)에 맞춘다 — 도로는 그보다 낮다(문주 등 도로 위 시설은 예외)
    // 단차가 들어간 모델(terrain: "baked")은 모델의 y=0이 정확히 그 자리 땅 높이(보도 턱만큼 띄우지 않는다)
    // 금파힐 커뮤니티 데크 위에 올라가는 개별 동(102~116동)은 데크 표면(+0.12m)에 바로 밀착시킨다.
    const baseLift = ROAD_LEVEL_PLACE_IDS.has(place.id) || place.terrain === "baked"
      ? 0
      : onParkHillsDeck ? 0.12 * WORLD_SCALE : SIDEWALK_TOP_Y;
    // 건물은 평지 기준으로 그대로 둔다(지형을 안 따라감) — 건물 폭 안에서도 실제 지형이 몇 m씩
    // 바뀌는 곳이 많아서(금호동 특성상), 중심점 높이 하나로 앉히면 가파른 곳에서 바닥이 땅을
    // 뚫고 올라오거나 떠 보이는 문제가 생겼다(2026-11-26, 행당대림108동 등에서 확인). 도로·보도·
    // 캐릭터는 계속 지형을 따라가게 두고, 건물만 이 평지 가정으로 되돌렸다(사용자 결정).
    // 실제 지형(GameMap.glb)이 있으면 장소 좌표(x, z) 자리의 지형 높이에 앉힌다 — 맵 에디터 "위치+고도 뽑기"가
    // 알려주는 고도와 같은 값이다. 고저차가 큰 곳은 단차가 들어간 모델(terrain: "baked")로 바꿔 넣으면 된다.
    const terrainY = isCommBase ? PARKHILLS_DECK_BASE_RAW_Y * WORLD_SCALE : getTerrainY(px, pz);
    const usePreloaded = isCommBase && preloadedParkHills && preloadedParkHills.place.id === place.id;
    const group = usePreloaded ? preloadedParkHills.group : new THREE.Group();
    group.position.y = terrainY + groundY + baseLift;
    scene.add(group);
    if (groundY > 0 && !place.model) {
      const skirtH = Math.abs(groundY + baseLift);
      const skirt = new THREE.Mesh(
        new THREE.BoxGeometry(colW * 1.4, skirtH, colD * 1.4),
        isParkHillsApartmentPlace(place) ? getParkHillsSkirtMaterial() : new THREE.MeshStandardMaterial({ color: 0x9a9488 })
      );
      skirt.position.set(px, -(groundY + baseLift) / 2, pz); // group 기준 로컬 좌표 — group.position.y와 합쳐지면 그 자리 지형 표면까지 이어진다
      skirt.castShadow = true;
      skirt.receiveShadow = true;
      group.add(skirt);
    }

    // 좌표(place.x/z)는 있어도 아직 모델(place.model)이 없는 자리는 가짜 박스를 세워 두지
    // 않고 그냥 빈 땅으로 둔다 — 라벨(이름표)은 아래에서 그대로 띄운다. 모델이 생기면 그때
    // 자동으로 건물이 나타난다.
    if (place.model) {
      // 지면 높이(단차) 등록 — 실제로 뜨는 모델의 회전(rotationDeg, 없으면 대각선 배치 rotY)을
      // 그대로 써서, 눈에 보이는 건물 자리와 발판 자리가 어긋나지 않게 한다.
      const colRot = place.rotationDeg != null ? THREE.MathUtils.degToRad(place.rotationDeg) : rotY;
      const cos = Math.cos(colRot);
      const sin = Math.sin(colRot);
      if (groundY > 0) {
        groundPlatforms.push({ cx: px, cz: pz, cos, sin, halfW: (colW * 1.4) / 2, halfD: (colD * 1.4) / 2, y: groundY + baseLift }); // 지형 위로 더 얹는 높이(상대값)
      }

      // 실제 제작된 3D 모델이 있는 동(113동=우리집, 106동 등)은 캐릭터가 가까워지면 불러와 쓴다
      // (updateModelStreaming) — 그전엔 모델 없는 동과 같은 임시 매싱을 세워 둔다.
      // 금파힐 커뮤니티 통합 데크(place_금파힐커뮤니티.glb)는 단지 바닥면 자체이므로 가짜 박스 플레이스홀더를 세우지 않는다.
      let placeholder = null;
      if (!isCommBase) {
        placeholder = new THREE.Group();
        if (place.type === "아파트") {
          height = buildApartmentCluster(place, px, pz, floors, placeholder);
        } else {
          const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, height, d), new THREE.MeshStandardMaterial({ color }));
          mesh.position.set(px, height / 2, pz);
          mesh.rotation.y = rotY;
          mesh.castShadow = true;
          mesh.receiveShadow = true;
          placeholder.add(mesh);
        }
        group.add(placeholder);
      }
      const streamEntry = {
        place, px, pz, rotY, placeholder, group, groundY, terrainY,
        loadedModel: usePreloaded ? preloadedParkHills.model : null,
        loading: false, inRange: true, baseDecided: null,
        eastParkingPortalAdded: usePreloaded ? preloadedParkHills.eastParkingPortalAdded : false,
      };
      group.userData.collide = true; // 걷기 충돌(walk_collision.js)이 이 건물의 벽을 본다
      modelStreamEntries.push(streamEntry);

      // 교회는 지붕 위에 작은 첨탑 + 십자가를 얹는다
      if (place.church) {
        const spire = new THREE.Mesh(
          new THREE.ConeGeometry(1.6 * WORLD_SCALE, 4 * WORLD_SCALE, 4),
          new THREE.MeshStandardMaterial({ color: 0xffffff })
        );
        spire.position.set(px, height + 2 * WORLD_SCALE, pz);
        spire.rotation.y = Math.PI / 4;
        group.add(spire);
        const crossMat = new THREE.MeshStandardMaterial({ color: 0xb8291f });
        const crossV = new THREE.Mesh(new THREE.BoxGeometry(0.25 * WORLD_SCALE, 1.6 * WORLD_SCALE, 0.25 * WORLD_SCALE), crossMat);
        crossV.position.set(px, height + 4.6 * WORLD_SCALE, pz);
        const crossH = new THREE.Mesh(new THREE.BoxGeometry(1 * WORLD_SCALE, 0.25 * WORLD_SCALE, 0.25 * WORLD_SCALE), crossMat);
        crossH.position.set(px, height + 4.9 * WORLD_SCALE, pz);
        group.add(crossV, crossH);
      }
    } else {
      // 모델이 없어도 group(스커트 포함)은 거리 기준으로 보이기/숨기기 대상에 그대로 올린다.
      group.userData.collide = true;
      placeVisibilityEntries.push({ place, px, pz, group });
    }

    if (isCommBase) return; // 단지 통합 바닥면 모델은 공중 라벨을 띄우지 않는다
    if (place.noLabel) return; // 같은 단지의 다른 동 — 이름표는 단지마다 한 동만 띄운다(map_data.js noLabel)

    const labelText = place.home ? "🏠 우리집" : String(place.name ?? "").trim();
    const terrainLift = terrainAt(px, pz); // (예전) 금호파크힐스 구역 단차 — 이름표는 그림 셰이더가 아니라서 직접 올린다
    // 이름이 비었거나 공백뿐인 장소는 빈 이름표를 띄우지 않는다(심부름 목적지 점멸 표시는 그대로 만든다)
    if (labelText) {
      const label = makeLabelSprite(labelText, place.home ? 0.065 : 0.045);
      label.position.set(px, terrainY + groundY + terrainLift + height + 1.1, pz);
      label.userData.placeId = place.id; // updateLabelVisibility에서 거리·목적지 판정에 쓴다
      scene.add(label);
    }

    // 심부름 목적지로 지정되면 이 라벨 뒤에서 주황 점멸 표시가 켜진다(기본은 숨김)
    const highlight = new THREE.Sprite(
      // 색은 텍스처가 이미 주황이라 흰색으로 둔다(여기서 또 물들이면 탁해진다)
      new THREE.SpriteMaterial({ map: highlightTexture(), color: 0xffffff, transparent: true, opacity: 0, depthTest: false })
    );
    highlight.scale.set(5, 5, 1);
    highlight.position.set(px, terrainY + groundY + terrainLift + height + 1.1, pz);
    highlight.renderOrder = 998;
    highlight.visible = false;
    scene.add(highlight);
    placeHighlights[place.id] = highlight;
  });
}

function randomStreetSpot() {
  const x = rand(AREA_MIN_X + 2, AREA_MAX_X - 2);
  const z = rand(AREA_MIN_Z + 2, AREA_MAX_Z - 2);
  return [x, z];
}


// 불량배: 서 있지 않고 행인처럼 보도를 어슬렁거린다(이름표 없음 — 모습으로 알아보게). 닿으면 예전처럼
// "혼내줬다" 보상(updatePickups). 쫓아오기 같은 이벤트는 나중에 따로 만든다. 모습은 행인보다 조금 큰
// 검은 후드티·빨간 모자·청바지.
const BULLY_SCALE = 1.2;
const BULLY_WANDER_SPEED = 0.55;
function makeThug() {
  const group = new THREE.Group();
  const mat = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.85 });
  const hoodie = mat(0x1d1f24), jeans = mat(0x2f3b52), skin = mat(0xe0b088), capMat = mat(0xb3262c), shoe = mat(0xf2f2f2);
  const body = new THREE.Group(); // 몸 방향·팔다리 흔들기용(나중에 이름표·말풍선을 붙이면 group에 따로 붙여서 돌지 않게)
  const torso = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.16, 0.08), hoodie);
  torso.position.y = 0.25;
  const hood = new THREE.Mesh(new THREE.SphereGeometry(0.05, 10, 8), hoodie);
  hood.position.set(0, 0.35, -0.028);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.046, 12, 10), skin);
  head.position.y = 0.375;
  const capCrown = new THREE.Mesh(new THREE.CylinderGeometry(0.047, 0.05, 0.03, 12), capMat);
  capCrown.position.y = 0.41;
  const capBrim = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.008, 0.05), capMat);
  capBrim.position.set(0, 0.398, 0.05);
  const legs = [-1, 1].map((sx) => {
    const pivot = new THREE.Group();
    pivot.position.set(sx * 0.032, 0.17, 0);
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.17, 0.048), jeans);
    leg.position.y = -0.085;
    const sneaker = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.025, 0.07), shoe);
    sneaker.position.set(0, -0.163, 0.01);
    pivot.add(leg, sneaker);
    return pivot;
  });
  const arms = [-1, 1].map((sx) => {
    const pivot = new THREE.Group();
    pivot.position.set(sx * 0.083, 0.31, 0);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.032, 0.14, 0.036), hoodie);
    arm.position.y = -0.07;
    pivot.add(arm);
    return pivot;
  });
  body.add(torso, hood, head, capCrown, capBrim, ...legs, ...arms);
  body.scale.setScalar(BULLY_SCALE);
  body.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  group.add(body);
  group.userData = { body, legs, arms };
  return group;
}

// 수상한 어른: 긴 어두운 트렌치코트·중절모·선글라스로 행인·불량배와 구별된다.
const STRANGER_SCALE = 1.24;
const STRANGER_WANDER_SPEED = 0.46;
function makeStranger() {
  const group = new THREE.Group();
  const mat = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8 });
  const coat = mat(0x232735), pants = mat(0x181b24), skin = mat(0xdfb28c), hatMat = mat(0x161820), shadesMat = mat(0x0b0c10), shoe = mat(0x1b1b1b);
  const body = new THREE.Group();
  const torso = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.22, 0.09), coat);
  torso.position.y = 0.23;
  const collar = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.035, 0.085), coat);
  collar.position.set(0, 0.34, -0.004);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.045, 12, 10), skin);
  head.position.y = 0.38;
  const shades = new THREE.Mesh(new THREE.BoxGeometry(0.068, 0.018, 0.025), shadesMat);
  shades.position.set(0, 0.386, 0.038);
  const hatBrim = new THREE.Mesh(new THREE.CylinderGeometry(0.074, 0.076, 0.008, 14), hatMat);
  hatBrim.position.y = 0.415;
  const hatCrown = new THREE.Mesh(new THREE.CylinderGeometry(0.044, 0.05, 0.038, 12), hatMat);
  hatCrown.position.y = 0.436;
  const legs = [-1, 1].map((sx) => {
    const pivot = new THREE.Group();
    pivot.position.set(sx * 0.032, 0.14, 0);
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.042, 0.14, 0.045), pants);
    leg.position.y = -0.07;
    const sneaker = new THREE.Mesh(new THREE.BoxGeometry(0.046, 0.022, 0.068), shoe);
    sneaker.position.set(0, -0.135, 0.01);
    pivot.add(leg, sneaker);
    return pivot;
  });
  const arms = [-1, 1].map((sx) => {
    const pivot = new THREE.Group();
    pivot.position.set(sx * 0.088, 0.31, 0);
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.032, 0.15, 0.036), coat);
    arm.position.y = -0.075;
    pivot.add(arm);
    return pivot;
  });
  body.add(torso, collar, head, shades, hatBrim, hatCrown, ...legs, ...arms);
  body.scale.setScalar(STRANGER_SCALE);
  body.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  group.add(body);
  group.userData = { body, legs, arms };
  return group;
}

// 친구: 이로이 또래 아이 — 어른 행인보다 작고 머리가 크며, 노랑 줄무늬 티·파란 반바지·빨간 책가방·
// 노란 모자로 행인·불량배와 한눈에 구별된다. 팔다리는 불량배처럼 따로 움직일 수 있게(userData) 만들어 둬서
// 나중에 "같이 걸어가기" 같은 이벤트에서 걷는 모습을 그대로 쓸 수 있다.
const FRIEND_LOOK_RANGE = 6; // 캐릭터가 이 안으로 오면 그쪽을 바라본다
function makeFriend() {
  const group = new THREE.Group();
  const mat = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8 });
  const shirt = mat(0xffd23f), stripe = mat(0x3a86ff), shorts = mat(0x2b59c3), skin = mat(0xf1c9a5);
  const hair = mat(0x3b2a20), bag = mat(0xe8483b), capMat = mat(0xffc21a), shoe = mat(0xf5f5f5), sock = mat(0xffffff);
  const body = new THREE.Group();
  const torso = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.12, 0.07), shirt);
  torso.position.y = 0.19;
  const band = new THREE.Mesh(new THREE.BoxGeometry(0.114, 0.025, 0.074), stripe);
  band.position.y = 0.2;
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.052, 14, 12), skin);
  head.position.y = 0.3;
  const hairCap = new THREE.Mesh(new THREE.SphereGeometry(0.055, 14, 8, 0, Math.PI * 2, 0, Math.PI * 0.55), hair);
  hairCap.position.set(0, 0.302, -0.006);
  const capCrown = new THREE.Mesh(new THREE.SphereGeometry(0.056, 14, 6, 0, Math.PI * 2, 0, Math.PI * 0.32), capMat);
  capCrown.position.y = 0.318;
  const capBrim = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.006, 0.045), capMat);
  capBrim.position.set(0, 0.338, 0.05);
  const pack = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.1, 0.045), bag);
  pack.position.set(0, 0.2, -0.055);
  const flap = new THREE.Mesh(new THREE.BoxGeometry(0.092, 0.035, 0.048), mat(0xc23328));
  flap.position.set(0, 0.235, -0.056);
  const legs = [-1, 1].map((sx) => {
    const pivot = new THREE.Group();
    pivot.position.set(sx * 0.026, 0.13, 0);
    const short = new THREE.Mesh(new THREE.BoxGeometry(0.044, 0.05, 0.05), shorts);
    short.position.y = -0.02;
    const leg = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.08, 0.032), skin);
    leg.position.y = -0.075;
    const sk = new THREE.Mesh(new THREE.BoxGeometry(0.032, 0.02, 0.034), sock);
    sk.position.y = -0.11;
    const sneaker = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.02, 0.06), shoe);
    sneaker.position.set(0, -0.122, 0.008);
    pivot.add(short, leg, sk, sneaker);
    return pivot;
  });
  const arms = [-1, 1].map((sx) => {
    const pivot = new THREE.Group();
    pivot.position.set(sx * 0.07, 0.24, 0);
    const sleeve = new THREE.Mesh(new THREE.BoxGeometry(0.032, 0.04, 0.036), shirt);
    sleeve.position.y = -0.015;
    const arm = new THREE.Mesh(new THREE.BoxGeometry(0.026, 0.08, 0.028), skin);
    arm.position.y = -0.065;
    pivot.add(sleeve, arm);
    return pivot;
  });
  body.add(torso, band, head, hairCap, capCrown, capBrim, pack, flap, ...legs, ...arms);
  body.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  group.add(body);
  const label = makeLabelSprite("친구");
  label.position.y = 0.52;
  group.add(label);
  group.userData = { body, legs, arms };
  return group;
}

// 친구는 가만히 서 있되 숨 쉬듯 살짝 들썩이고, 캐릭터가 가까이 오면 그쪽을 본다
function updateFriends(dt) {
  if (!friends.length) return;
  friends.forEach((fr) => {
    if (fr.met) return;
    const m = fr.mesh;
    const ud = m.userData;
    if (!ud.body) return;
    fr.t = (fr.t || 0) + dt;
    ud.body.position.y = Math.abs(Math.sin(fr.t * 2.2)) * 0.006;
    if (character) {
      const dx = character.position.x - m.position.x, dz = character.position.z - m.position.z;
      if (dx * dx + dz * dz < FRIEND_LOOK_RANGE * FRIEND_LOOK_RANGE) {
        const want = Math.atan2(dx, dz);
        let diff = want - ud.body.rotation.y;
        diff = Math.atan2(Math.sin(diff), Math.cos(diff));
        ud.body.rotation.y += diff * Math.min(1, dt * 5);
      }
    }
  });
}

// 3단계: 3D 아케이드 동전은 제거하고 본편 이벤트 중심의 거리 조우로 전환
function spawnItems() {
  items.forEach((it) => scene.remove(it.mesh));
  items = [];
}

function pickSidewalkSpawnAwayFromHome(minDist = 14, maxDist = Infinity) {
  if (!pedPaths.length) return null;
  for (let attempt = 0; attempt < 50; attempt++) {
    const path = pedPaths[Math.floor(Math.random() * pedPaths.length)];
    const d = Math.random() * path.len;
    const q = pathPose(path, d, 0);
    const distHome = Math.hypot(q.x - HOME_SPAWN_X, q.z - HOME_SPAWN_Z);
    if ((distHome >= minDist && distHome <= maxDist) || attempt === 49) {
      return { path, d, q };
    }
  }
  return null;
}

function spawnEnemies(count) {
  enemies.forEach((en) => scene.remove(en.mesh));
  enemies = [];
  for (let i = 0; i < count; i++) {
    const mesh = makeThug();
    const en = { mesh, defeated: false, phase: Math.random() * 6 };
    const picked = pickSidewalkSpawnAwayFromHome(14);
    if (picked) {
      en.path = picked.path;
      en.d = picked.d;
      en.dir = Math.random() < 0.5 ? 1 : -1;
      en.k = 0;
      mesh.position.set(picked.q.x, SIDEWALK_TOP_Y, picked.q.z);
    } else {
      const [x, z] = randomStreetSpot();
      mesh.position.set(x, 0, z);
    }
    scene.add(mesh);
    enemies.push(en);
  }
}

function updateEnemies(dt) {
  if (!enemies.length || is3DWorldPaused()) return;
  enemies.forEach((en) => {
    if (en.defeated) return;
    const m = en.mesh;
    let fx = 0, fz = 1, speed = 0;
    if (en.path) {
      en.d += en.dir * BULLY_WANDER_SPEED * dt;
      if (en.d >= en.path.len) { en.d = en.path.len; en.dir = -1; }
      if (en.d <= 0) { en.d = 0; en.dir = 1; }
      const q = pathPose(en.path, en.d, en.k);
      en.k = q.k;
      m.position.x = q.x;
      m.position.z = q.z;
      fx = q.tx * en.dir; fz = q.tz * en.dir;
      speed = BULLY_WANDER_SPEED;
    }
    m.position.y += (groundHeightAt(m.position.x, m.position.z) - m.position.y) * Math.min(1, dt * 6);
    const ud = m.userData;
    if (speed > 0 && ud.body) {
      ud.body.rotation.y = Math.atan2(fx, fz);
      en.phase += speed * dt * 10;
      const swing = Math.sin(en.phase) * 0.55;
      ud.legs[0].rotation.x = swing;
      ud.legs[1].rotation.x = -swing;
      ud.arms[0].rotation.x = -swing * 0.8;
      ud.arms[1].rotation.x = swing * 0.8;
    }
  });
}

function strangerCountForStats(ctx) {
  return (ctx.stress ?? 0) >= 40 || (ctx.delinquency ?? 0) >= 3 ? 2 : 1;
}

function spawnStrangers(ctx) {
  strangers.forEach((st) => scene.remove(st.mesh));
  strangers = [];
  const count = strangerCountForStats(ctx);
  for (let i = 0; i < count; i++) {
    const mesh = makeStranger();
    const st = { mesh, encountered: false, phase: Math.random() * 6 };
    const picked = pickSidewalkSpawnAwayFromHome(18);
    if (picked) {
      st.path = picked.path;
      st.d = picked.d;
      st.dir = Math.random() < 0.5 ? 1 : -1;
      st.k = 0;
      mesh.position.set(picked.q.x, SIDEWALK_TOP_Y, picked.q.z);
    } else {
      const [x, z] = randomStreetSpot();
      mesh.position.set(x, 0, z);
    }
    scene.add(mesh);
    strangers.push(st);
  }
}

function updateStrangers(dt) {
  if (!strangers.length || is3DWorldPaused()) return;
  strangers.forEach((st) => {
    if (st.encountered) return;
    const m = st.mesh;
    let fx = 0, fz = 1, speed = 0;
    if (st.path) {
      st.d += st.dir * STRANGER_WANDER_SPEED * dt;
      if (st.d >= st.path.len) { st.d = st.path.len; st.dir = -1; }
      if (st.d <= 0) { st.d = 0; st.dir = 1; }
      const q = pathPose(st.path, st.d, st.k);
      st.k = q.k;
      m.position.x = q.x;
      m.position.z = q.z;
      fx = q.tx * st.dir; fz = q.tz * st.dir;
      speed = STRANGER_WANDER_SPEED;
    }
    m.position.y += (groundHeightAt(m.position.x, m.position.z) - m.position.y) * Math.min(1, dt * 6);
    const ud = m.userData;
    if (speed > 0 && ud.body) {
      ud.body.rotation.y = Math.atan2(fx, fz);
      st.phase += speed * dt * 9;
      const swing = Math.sin(st.phase) * 0.45;
      ud.legs[0].rotation.x = swing;
      ud.legs[1].rotation.x = -swing;
      ud.arms[0].rotation.x = -swing * 0.65;
      ud.arms[1].rotation.x = swing * 0.65;
    }
  });
}

function spawnFriends(ctx) {
  friends.forEach((fr) => scene.remove(fr.mesh));
  friends = [];
  const count = (ctx.insa ?? 0) >= FRIEND_INSA_THRESHOLD ? 2 : 1;
  for (let i = 0; i < count; i++) {
    const mesh = makeFriend();
    const picked = pickSidewalkSpawnAwayFromHome(10, 65);
    const x = picked ? picked.q.x : randomStreetSpot()[0];
    const z = picked ? picked.q.z : randomStreetSpot()[1];
    mesh.position.set(x, groundHeightAt(x, z), z);
    mesh.userData.body.rotation.y = Math.random() * Math.PI * 2;
    scene.add(mesh);
    friends.push({ mesh, met: false, t: Math.random() * 3 });
  }
}

function clearAdventureNpcs() {
  items.forEach((it) => scene.remove(it.mesh));
  enemies.forEach((en) => scene.remove(en.mesh));
  strangers.forEach((st) => scene.remove(st.mesh));
  friends.forEach((fr) => scene.remove(fr.mesh));
  items = [];
  enemies = [];
  strangers = [];
  friends = [];
}

function startAdventure() {
  if (knockdownState) resetKnockdownState({ playIdle: true });
  const statCtx = window.getAdventureStatContext?.() ?? { day: 1, insa: 0, social: 0, stress: 0, delinquency: 0 };
  if (currentErrand) {
    clearAdventureNpcs();
    lastNpcSpawnDay = null;
  } else {
    spawnItems();
    spawnEnemies(enemyCountForStats(statCtx));
    spawnStrangers(statCtx);
    spawnFriends(statCtx);
    lastNpcSpawnDay = statCtx.day ?? 1;
  }
  if (resetBtnEl) resetBtnEl.hidden = true;
  updateHud();
}

function showToast(text, ms = 1600) {
  if (!toastEl) return;
  toastEl.textContent = text;
  toastEl.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toastEl.hidden = true;
  }, ms);
}


const FREE_ROAM_SEC_PER_MIN = 2.0; // 현실 2초 = 게임 1분
const HOME_SPAWN_X = 1.3;
const HOME_SPAWN_Z = -1.31;
let freeRoamClockAccum = 0;
let pendingClockMin = null;
let homeReturnArmed = false;
let lastRunLockToastAt = 0;

function formatClockHM(min) {
  const m = ((Math.floor(min) % 1440) + 1440) % 1440;
  const hh = Math.floor(m / 60);
  const mm = m % 60;
  const icon = hh >= 5 && hh < 9 ? "🌅" : hh >= 9 && hh < 17 ? "☀️" : hh >= 17 && hh < 20 ? "🌇" : "🌙";
  return `${icon} ${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;
}

function compassArrowFor(dx, dz) {
  // 카메라가 바라보는 정면(-sin(camYaw), -cos(camYaw)) 기준 8방향 화살표
  const fx = -Math.sin(camYaw), fz = -Math.cos(camYaw);
  const rx = Math.cos(camYaw), rz = -Math.sin(camYaw);
  const fwd = dx * fx + dz * fz;
  const right = dx * rx + dz * rz;
  const ang = Math.atan2(right, fwd); // 0=앞, +PI/2=오른쪽
  const arrows = ["⬆", "↗", "➡", "↘", "⬇", "↙", "⬅", "↖"];
  const idx = ((Math.round(ang / (Math.PI / 4)) % 8) + 8) % 8;
  return arrows[idx];
}

function getHomeTriggerSpec() {
  const cfg = window.getWorld3DTriggers?.();
  const home = cfg?.localTriggers?.find((t) => t.kind === "home");
  const place = PLACES.find((p) => p.id === (home?.place3dId ?? 0));
  const rawX = home?.entryPos?.[0] ?? place?.x ?? 0;
  const rawZ = home?.entryPos?.[1] ?? place?.z ?? 0;
  return {
    x: rawX * WORLD_SCALE,
    z: rawZ * WORLD_SCALE,
    enterR: (home?.radiusRaw ?? 14) * WORLD_SCALE,
    exitR: (cfg?.homeExitRadiusRaw ?? 22) * WORLD_SCALE,
  };
}

function updateGoalHud() {
  if (!goalHudEl) return;
  if (currentErrand || flyMode || !character) {
    goalHudEl.hidden = true;
    return;
  }
  // 재이를 데려다주거나 친구랑 놀러 가는 중이면 목표가 그쪽으로 바뀐다
  const ev = eventGoalOverride();
  if (ev) {
    const dx = ev.x - character.position.x;
    const dz = ev.z - character.position.z;
    goalHudEl.textContent = `지금 목표: ${ev.label} · ${Math.round(Math.hypot(dx, dz) / WORLD_SCALE)}m ${compassArrowFor(dx, dz)}`;
    goalHudEl.hidden = false;
    return;
  }
  const goal = window.getAdventureStatContext?.()?.nextGoal;
  if (!goal) {
    goalHudEl.hidden = true;
    return;
  }
  let distText = "";
  let tx = null, tz = null;
  if (Array.isArray(goal.entryPos) && goal.entryPos.length >= 2) {
    tx = goal.entryPos[0] * WORLD_SCALE;
    tz = goal.entryPos[1] * WORLD_SCALE;
  } else if (goal.place3dId != null) {
    const p = PLACES.find((x) => x.id === goal.place3dId);
    if (p) { tx = p.x * WORLD_SCALE; tz = p.z * WORLD_SCALE; }
  }
  if (tx != null && tz != null) {
    const dx = tx - character.position.x;
    const dz = tz - character.position.z;
    const rawM = Math.round(Math.hypot(dx, dz) / WORLD_SCALE);
    const arrow = compassArrowFor(dx, dz);
    distText = goal.isRemote ? ` · 신금호역 ${rawM}m ${arrow}` : ` · ${rawM}m ${arrow}`;
  }
  goalHudEl.textContent = `다음 일정: 🎯 ${goal.timeText} ${goal.label}${distText}`;
  goalHudEl.hidden = false;
}

function updateHud() {
  if (!hudEl) return;
  if (currentErrand) {
    hudEl.textContent = currentErrand.hudText;
    updateGoalHud();
    return;
  }
  // 재이를 집까지 데려가거나 친구랑 공원에 가는 중이면 남은 거리를 HUD에 보여 준다(명세서 §13-5·§13-7)
  const helpText = fallenFriendHudText();
  if (helpText) {
    hudEl.textContent = helpText;
    updateGoalHud();
    return;
  }
  const jaeiText = lostChildHudText();
  if (jaeiText) {
    hudEl.textContent = jaeiText;
    updateGoalHud();
    return;
  }
  if (flyMode && character) {
    const rx = (character.position.x / WORLD_SCALE).toFixed(0);
    const rz = (character.position.z / WORLD_SCALE).toFixed(0);
    const altRaw = Math.round(flyAltitude / WORLD_SCALE);
    const terrRaw = (groundHeightAt(character.position.x, character.position.z) / WORLD_SCALE).toFixed(1);
    const terrSign = Number(terrRaw) > 0 ? "+" : "";
    const spdLabel = moveMode === "run" ? `뛰기 ${flySpeedMult}×` : `걷기 ${flySpeedMult}×`;
    hudEl.textContent = `🪽 비행 점검 · x:${rx} z:${rz} · 상공 ${altRaw}m (지형 ${terrSign}${terrRaw}m) · ${spdLabel}`;
    if (resetBtnEl) resetBtnEl.hidden = true;
    updateGoalHud();
    return;
  }
  const ctx = window.getAdventureStatContext?.();
  if (ctx && Number.isFinite(ctx.clockMin)) {
    hudEl.textContent = `${formatClockHM(ctx.clockMin)} · 🍚 ${ctx.hunger} · 🔋 ${ctx.staminaNow} · 💰 ${(ctx.wallet ?? 0).toLocaleString()}원`;
  } else {
    hudEl.textContent = "🏘️ 금호동 자유 외출";
  }
  if (resetBtnEl) resetBtnEl.hidden = true;
  updateGoalHud();
}

function runLockReason() {
  if (flyMode) return null;
  // 아픈 친구를 부축하는 중에는 뛸 수 없다(점프·춤추기도 막는다 — onJumpClick·onDanceClick)
  if (fallenFriend?.state === "escort" || fallenFriend?.state === "resting") return "escort";
  const ctx = window.getAdventureStatContext?.();
  if (!ctx) return null;
  const highH = ctx.highHunger ?? 70;
  const lowS = ctx.lowStaminaRunLock ?? 15;
  if (ctx.hunger >= highH) return "hunger";
  if (ctx.staminaNow <= lowS) return "stamina";
  return null;
}

function syncRunLockState(notify = false) {
  const reason = runLockReason();
  if (walkBtnEl && !knockdownState) {
    walkBtnEl.textContent = flyMode ? `🚶 걷기 (${flySpeedMult}×)` : "🚶 걷기";
  }
  if (runBtnEl) {
    runBtnEl.classList.toggle("locked", !!reason);
    runBtnEl.textContent = flyMode ? `🏃 뛰기 (${flySpeedMult}×)` : (reason ? "🏃 뛰기 불가" : "🏃 뛰기");
    runBtnEl.title = flyMode
      ? `비행 고속 이동 (뛰기 ${flySpeedMult}배속)`
      : reason === "hunger"
      ? "배가 고파서 뛸 수 없어요 (배고픔 70 이상)"
      : reason === "stamina"
      ? "기력이 부족해서 뛸 수 없어요"
      : reason === "escort"
      ? "친구를 부축하는 중에는 뛸 수 없어요"
      : "";
  }
  if (reason && moveMode === "run") {
    moveMode = "walk";
    walkBtnEl?.classList.add("active");
    runBtnEl?.classList.remove("active");
    const now = performance.now();
    if (notify || now - lastRunLockToastAt > 8000) {
      lastRunLockToastAt = now;
      showToast(
        reason === "hunger"
          ? "🍚 배가 고파서 뛸 수 없어요! 걸어서 이동해요"
          : reason === "escort"
          ? "🤝 친구를 부축하는 중이에요 — 천천히 걸어요"
          : "🔋 기력이 부족해서 뛸 수 없어요! 걸어서 이동해요",
        2600
      );
    }
  }
}

function updateFreeRoamClock(dt) {
  syncRunLockState(false);
  if (!character || currentErrand || flyMode || is3DWorldPaused()) return;
  freeRoamClockAccum += dt;
  while (freeRoamClockAccum >= FREE_ROAM_SEC_PER_MIN) {
    freeRoamClockAccum -= FREE_ROAM_SEC_PER_MIN;
    const onFoot = busFlowState?.phase !== "riding";
    const res = window.advanceFreeRoamMinute?.({
      moving: onFoot && characterMoving,
      running: onFoot && characterMoving && moveMode === "run",
    });
    if (res && Number.isFinite(res.clockMin)) {
      setWorldHour(res.clockMin / 60, false);
      updateHud();
      syncRunLockState(true);
    }
  }
}

function updateHomeReturnTrigger() {
  if (!character || currentErrand || flyMode || busFlowState?.phase === "riding" || is3DWorldPaused()) return;
  const home = getHomeTriggerSpec();
  const d = Math.hypot(character.position.x - home.x, character.position.z - home.z);
  if (!homeReturnArmed) {
    if (d > home.exitR) homeReturnArmed = true;
    return;
  }
  if (d <= home.enterR) {
    homeReturnArmed = false;
    window.on3DHomeApproach?.();
  }
}

// ── 2단계: world3d_triggers.json 기반 근거리 장소 반경 진입/이탈(히스테리시스) 및 체류 트리거 ──
const TRIGGER_HYSTERESIS_RAW = 8;
let localTriggerZonesCache = null;
let localTriggerSourceRef = null;
const suppressedTriggerZones = new Set();

function build3DTriggerZones() {
  const cfg = window.getWorld3DTriggers?.();
  if (!cfg || !Array.isArray(cfg.localTriggers)) return [];
  if (localTriggerZonesCache && localTriggerSourceRef === cfg) return localTriggerZonesCache;
  localTriggerSourceRef = cfg;
  const defaultR = cfg.defaultRadiusRaw ?? 18;
  const byKey = new Map();
  for (const trig of cfg.localTriggers) {
    if (!trig || trig.kind === "home") continue;
    const place = trig.place3dId != null ? PLACES.find((p) => p.id === trig.place3dId) : null;
    const hasEntry = Array.isArray(trig.entryPos) && trig.entryPos.length >= 2;
    const rawX = hasEntry ? Number(trig.entryPos[0]) : place?.x;
    const rawZ = hasEntry ? Number(trig.entryPos[1]) : place?.z;
    if (!Number.isFinite(rawX) || !Number.isFinite(rawZ)) continue;
    const key = hasEntry ? `e:${rawX.toFixed(1)},${rawZ.toFixed(1)}` : `p:${trig.place3dId}`;
    const enterR = (trig.radiusRaw ?? defaultR) * WORLD_SCALE;
    const exitR = enterR + TRIGGER_HYSTERESIS_RAW * WORLD_SCALE;
    const dwellSec = trig.dwellSec || 0;
    const prev = byKey.get(key);
    if (prev) {
      prev.triggers.push(trig);
      prev.enterR = Math.max(prev.enterR, enterR);
      prev.exitR = Math.max(prev.exitR, exitR);
      prev.dwellSec = Math.max(prev.dwellSec, dwellSec);
    } else {
      byKey.set(key, {
        key,
        x: rawX * WORLD_SCALE,
        z: rawZ * WORLD_SCALE,
        enterR,
        exitR,
        dwellSec,
        dwell: 0,
        triggers: [trig],
      });
    }
  }
  localTriggerZonesCache = [...byKey.values()];
  return localTriggerZonesCache;
}

function updateLocalPlaceTriggers(dt) {
  if (!character || currentErrand || flyMode || busFlowState?.phase === "riding" || is3DWorldPaused()) return;
  const zones = build3DTriggerZones();
  if (!zones.length) return;
  const cp = character.position;
  for (const z of zones) {
    const d = Math.hypot(cp.x - z.x, cp.z - z.z);
    if (d > z.exitR) {
      suppressedTriggerZones.delete(z.key);
      z.dwell = 0;
      continue;
    }
    if (suppressedTriggerZones.has(z.key)) continue;
    if (d <= z.enterR) {
      if (z.dwellSec > 0) {
        z.dwell += dt;
        if (z.dwell < z.dwellSec) continue;
      }
      z.dwell = 0;
      suppressedTriggerZones.add(z.key);
      // 친구랑 놀러 가는 중·노는 중이면 장소 이벤트(공원 방문 등)는 건너뛴다 — 나갔다 다시 들어오면 그때 뜬다
      if (streetFriend) continue;
      window.on3DPlaceTrigger?.(z.triggers);
      return;
    }
    z.dwell = 0;
  }
}

// ── 3단계: 신금호역 원거리 지하철 이동 게이트(place3dId: 200, 211) 반경 진입/이탈 히스테리시스 ──
let remoteGateZonesCache = null;
let remoteGateSourceRef = null;
const suppressedRemoteGates = new Set();

function buildRemoteGateZones() {
  const cfg = window.getWorld3DTriggers?.();
  const gate = cfg?.remoteGate || {};
  if (remoteGateZonesCache && remoteGateSourceRef === cfg) return remoteGateZonesCache;
  remoteGateSourceRef = cfg;
  const enterR = (gate.radiusRaw ?? 20) * WORLD_SCALE;
  const exitR = enterR + TRIGGER_HYSTERESIS_RAW * WORLD_SCALE;
  const zones = [];
  const ids = new Set([...(Array.isArray(gate.gatePlace3dIds) ? gate.gatePlace3dIds : []), ...SUBWAY_EXIT_PLACES.map((p) => p.id)]);
  for (const pid of ids) {
    const place = PLACES.find((p) => p.id === pid);
    if (!place) continue;
    zones.push({
      key: `rg:${pid}`,
      place3dId: pid,
      x: place.x * WORLD_SCALE,
      z: place.z * WORLD_SCALE,
      enterR,
      exitR,
    });
  }
  remoteGateZonesCache = zones;
  return remoteGateZonesCache;
}

// 🚇 역 입구는 "건물에 딱 닿았을 때"만 — 입구 모델의 상자(모델 자기 방향 기준)에서 이만큼 안으로 들어오면 연다
const GATE_TOUCH_RAW = 0.9; // 닿았다고 보는 거리(raw m) — 몸 반지름 정도
const GATE_RELEASE_RAW = 4; // 이만큼 떨어지면 다시 열 수 있다
const gateTouchTmp = { v: new THREE.Vector3(), m: new THREE.Matrix4(), b: new THREE.Box3() };
function gateTouchShape(zone) {
  if (zone.touch) return zone.touch;
  const entry = modelStreamEntries.find((e) => e.place.id === zone.place3dId);
  const model = entry?.loadedModel;
  if (!model) return null;
  model.updateMatrixWorld(true);
  const inv = new THREE.Matrix4().copy(model.matrixWorld).invert();
  const box = new THREE.Box3();
  model.traverse((o) => {
    if (!o.isMesh || !o.geometry) return;
    if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
    gateTouchTmp.b.copy(o.geometry.boundingBox).applyMatrix4(gateTouchTmp.m.multiplyMatrices(inv, o.matrixWorld));
    box.union(gateTouchTmp.b);
  });
  if (box.isEmpty()) return null;
  const sc = new THREE.Vector3();
  model.matrixWorld.decompose(new THREE.Vector3(), new THREE.Quaternion(), sc);
  zone.touch = { inv, box, sx: Math.abs(sc.x) || 1, sz: Math.abs(sc.z) || 1 };
  return zone.touch;
}
// 캐릭터(월드 x,z)가 입구 모델 바깥 면에서 얼마나 떨어졌는지(월드) — 안이면 0, 모델이 아직 없으면 중심까지 거리
function gateTouchDist(zone, x, z, y) {
  const t = gateTouchShape(zone);
  if (!t) return Math.max(0, Math.hypot(x - zone.x, z - zone.z) - 3 * WORLD_SCALE);
  const v = gateTouchTmp.v.set(x, y, z).applyMatrix4(t.inv);
  const dx = Math.max(t.box.min.x - v.x, 0, v.x - t.box.max.x) * t.sx;
  const dz = Math.max(t.box.min.z - v.z, 0, v.z - t.box.max.z) * t.sz;
  return Math.hypot(dx, dz);
}
function updateRemoteGateTriggers() {
  if (!character || currentErrand || flyMode || busFlowState?.phase === "riding" || is3DWorldPaused()) return;
  const base = buildRemoteGateZones();
  const zones = subwayStops3D.size ? [...base, ...subwayStops3D.values()] : base;
  if (!zones.length) return;
  const cp = character.position;
  for (const z of zones) {
    // 역 입구 모델은 닿았을 때만(가까이 오면 그때 모델 모양으로 잰다), 임시 표지판은 그 옆에 섰을 때
    const near = Math.hypot(cp.x - z.x, cp.z - z.z);
    if (near > z.exitR + 40 * WORLD_SCALE) { suppressedRemoteGates.delete(z.key); continue; }
    const d = z.mesh ? near : gateTouchDist(z, cp.x, cp.z, cp.y);
    const enterR = z.mesh ? z.enterR : GATE_TOUCH_RAW * WORLD_SCALE;
    const exitR = z.mesh ? z.exitR : GATE_RELEASE_RAW * WORLD_SCALE;
    if (d > exitR) {
      suppressedRemoteGates.delete(z.key);
      continue;
    }
    if (suppressedRemoteGates.has(z.key)) continue;
    if (d <= enterR) {
      suppressedRemoteGates.add(z.key);
      window.on3DRemoteGate?.(z.place3dId);
      return;
    }
  }
}

// 🚇 지하철로 다른 역에 내리면 그 역 출입구 옆 보도로 옮긴다(subway.js). 바로 다시 입구 판정이
// 걸리지 않게 그 출입구 판정은 한 번 걸어 나갈 때까지 막아 둔다.
window.teleport3DToPlace = function teleport3DToPlace(placeId) {
  const place = PLACES.find((p) => p.id === placeId);
  if (!place || !character) return false;
  const W = WORLD_SCALE;
  const px = place.x * W, pz = place.z * W;
  const sp = nearestPedPathPoint(px, pz, 60 * W);
  const x = sp ? sp.x : px + 6 * W, z = sp ? sp.z : pz;
  character.position.set(x, groundHeightAt(x, z, getTerrainY(x, z)), z);
  character.rotation.y = Math.atan2(x - px, z - pz) || 0; // 출입구를 등지고 선다
  camYaw = character.rotation.y;
  royCross = null;
  for (const zn of [...buildRemoteGateZones(), ...subwayStops3D.values()]) {
    if (Math.hypot(x - zn.x, z - zn.z) <= zn.exitR) suppressedRemoteGates.add(zn.key);
  }
  return true;
};

// ── 🚇 거리 모험 지도에 출입구가 없는 역: 위도·경도로 내릴 곳을 정하고, 그 자리에 임시 "지하철 입구" 표지판을 세운다 ──
// 위경도 → 원본 좌표(raw) — rawToLatLng의 역변환
function latLngToRaw(lat, lng) {
  const wx = (lng * Math.PI / 180) * EARTH_RADIUS_M;
  const wy = Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI / 180) / 2)) * EARTH_RADIUS_M;
  const lx = wx - WM_ORIGIN_X, lz = WM_ORIGIN_Y - wy;
  return { x: lx * TERRAIN_ALIGN.scale + TERRAIN_ALIGN.offsetX, z: lz * TERRAIN_ALIGN.scale + TERRAIN_ALIGN.offsetZ };
}
// 원본 좌표 1 → 실제 m (웹 메르카토르는 위도 37.5°에서 약 1.26배 늘어나 있다)
const RAW_TO_REAL_M = Math.cos(37.56 * Math.PI / 180) / TERRAIN_ALIGN.scale;
// 걸을 수 있는 범위 = 보도(pedPaths)가 있는 사각형에서 조금 안쪽
let walkBoundsCache = null;
function walkBounds3D() {
  if (walkBoundsCache && walkBoundsCache.n === pedPaths.length) return walkBoundsCache;
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const path of pedPaths) {
    const [a, b, c, d] = pathBBox(path);
    x0 = Math.min(x0, a); z0 = Math.min(z0, b); x1 = Math.max(x1, c); z1 = Math.max(z1, d);
  }
  const m = 25 * WORLD_SCALE;
  walkBoundsCache = { n: pedPaths.length, x0: x0 + m, x1: x1 - m, z0: z0 + m, z1: z1 - m };
  return walkBoundsCache;
}
// 내릴 곳 계산(실제로 옮기지는 않는다): 지도 안이면 그 역 가장 가까운 보도, 밖이면 그 방향 끝 보도
function subwayLanding3D(lat, lng) {
  if (!pedPaths?.length) return null;
  const W = WORLD_SCALE;
  const raw = latLngToRaw(lat, lng);
  const tx = raw.x * W, tz = raw.z * W;
  const b = walkBounds3D();
  // 밖이면 지도 중심에서 역 쪽으로 그은 선이 경계와 만나는 점(= 그 방향 가장자리)
  let cx = tx, cz = tz, outside = false;
  if (tx < b.x0 || tx > b.x1 || tz < b.z0 || tz > b.z1) {
    outside = true;
    const mx = (b.x0 + b.x1) / 2, mz = (b.z0 + b.z1) / 2;
    const dx = tx - mx, dz = tz - mz;
    let t = 1;
    if (dx > 0) t = Math.min(t, (b.x1 - mx) / dx);
    if (dx < 0) t = Math.min(t, (b.x0 - mx) / dx);
    if (dz > 0) t = Math.min(t, (b.z1 - mz) / dz);
    if (dz < 0) t = Math.min(t, (b.z0 - mz) / dz);
    cx = mx + dx * t; cz = mz + dz * t;
  }
  // 강·고수부지(물가)나 다리 위는 피한다 — 땅 위 보도에만 내린다
  const wet = (px, pz) => inRiverArea(px / W, pz / W) || waterLevelAt(px / W, pz / W) != null || bridgeHeightAt(px, pz) !== null
    || bridgeSpans.some((sp) => sp.elevated && spanHeightAt(sp, px, pz) !== null);
  let sp = nearestPedPathPoint(cx, cz, 400 * W, wet);
  if (!sp) sp = nearestPedPathPoint(cx, cz, Infinity, wet);
  if (!sp) sp = nearestPedPathPoint(cx, cz, Infinity);
  if (!sp) return null;
  const offM = Math.hypot(sp.x - tx, sp.z - tz) / W * RAW_TO_REAL_M;
  return { x: sp.x, z: sp.z, tx: sp.tx, tz: sp.tz, w: sp.w, outside, offM };
}
window.get3DSubwayLanding = function get3DSubwayLanding(lat, lng) {
  const l = subwayLanding3D(lat, lng);
  return l ? { outside: l.outside, offM: Math.round(l.offM) } : null;
};
const subwayStops3D = new Map(); // key → { key, place3dId, x, z, enterR, exitR, mesh }
function makeSubwayStopMesh(label) {
  const g = new THREE.Group();
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.5, 8), new THREE.MeshStandardMaterial({ color: 0x5b6474, roughness: 0.6 }));
  pole.position.y = 0.25;
  g.add(pole);
  const sign = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.12, 0.03), new THREE.MeshStandardMaterial({ color: 0x1f5fbf, emissive: 0x0d2a5a, roughness: 0.5 }));
  sign.position.y = 0.53;
  g.add(sign);
  const lab = makeLabelSprite(label, 0.05);
  lab.position.y = 0.75;
  g.add(lab);
  return g;
}
window.add3DSubwayStop = function add3DSubwayStop(key, label, x, z) {
  const old = subwayStops3D.get(key);
  if (old) { scene.remove(old.mesh); subwayStops3D.delete(key); }
  const mesh = makeSubwayStopMesh(label);
  mesh.position.set(x, groundHeightAt(x, z, getTerrainY(x, z)), z);
  scene.add(mesh);
  const enterR = 2.5 * WORLD_SCALE; // 표지판 기둥 옆에 딱 섰을 때
  subwayStops3D.set(key, { key: `sw:${key}`, place3dId: `sw:${key}`, x, z, enterR, exitR: enterR + TRIGGER_HYSTERESIS_RAW * WORLD_SCALE, mesh });
};
// 위경도 쪽으로 옮기고 그 옆에 임시 입구를 세운다(다시 타고 돌아올 수 있게). 반환: { outside, offM } | null
window.teleport3DToLatLng = function teleport3DToLatLng(lat, lng, stopKey, stopLabel) {
  if (!character) return null;
  const l = subwayLanding3D(lat, lng);
  if (!l) return null;
  const W = WORLD_SCALE;
  // 입구 표지판은 보도 위 3m쯤 뒤, 이로이는 표지판을 등지고 선다
  const sx = l.x - l.tx * 14 * W, sz = l.z - l.tz * 14 * W;
  if (stopKey != null) window.add3DSubwayStop(stopKey, stopLabel || "🚇 지하철", sx, sz);
  character.position.set(l.x, groundHeightAt(l.x, l.z, getTerrainY(l.x, l.z)), l.z);
  character.rotation.y = Math.atan2(l.tx, l.tz) || 0;
  camYaw = character.rotation.y;
  royCross = null;
  for (const zn of [...buildRemoteGateZones(), ...subwayStops3D.values()]) {
    if (Math.hypot(l.x - zn.x, l.z - zn.z) <= zn.exitR) suppressedRemoteGates.add(zn.key);
  }
  return { outside: l.outside, offM: Math.round(l.offM) };
};

function get3DNearbyContext() {
  if (!character) return { nearestPlaceName: null, nearPark: null, nearPlaceEventIds: [] };
  const cp = character.position;
  const rx = cp.x / WORLD_SCALE;
  const rz = cp.z / WORLD_SCALE;
  let nearestPlaceName = null;
  let bestPlaceD = 250;
  for (const p of PLACES) {
    if (!p.name || p.id === 0) continue;
    const d = Math.hypot(p.x - rx, p.z - rz);
    if (d < bestPlaceD) {
      bestPlaceD = d;
      nearestPlaceName = p.name;
    }
  }
  const zones = build3DTriggerZones();
  let nearPark = null;
  let bestParkD = 300;
  const nearPlaceEventIds = [];
  for (const z of zones) {
    const dRaw = Math.hypot(cp.x - z.x, cp.z - z.z) / WORLD_SCALE;
    for (const t of z.triggers) {
      if (t.kind === "park" && dRaw <= bestParkD) {
        bestParkD = dRaw;
        nearPark = { id: t.id, name: t.name || "공원", distRaw: dRaw };
      } else if (t.kind === "placeEvent" && dRaw <= 150) {
        nearPlaceEventIds.push(t.id);
      }
    }
  }
  return { nearestPlaceName, nearPark, nearPlaceEventIds };
}

function grantReward(amount, label, ms) {
  if (typeof window.grantAdventureReward === "function") window.grantAdventureReward(amount);
  showToast(`${label} · 용돈 +${amount}원`, ms);
}

function grantFriendHangout() {
  if (typeof window.grantFriendHangout === "function") window.grantFriendHangout();
  showToast("👫 친구와 신나게 놀았다 · 스트레스 감소");
}

// 3단계: 불량배·수상한 어른·친구와 마주치면 본편 events.json 대화창으로 직결한다
function updateNpcEncounters(dt) {
  if (npcEncounterCooldown > 0) npcEncounterCooldown = Math.max(0, npcEncounterCooldown - dt);
  if (!character || currentErrand || flyMode || busFlowState?.phase === "riding" || is3DWorldPaused() || npcEncounterCooldown > 0) return;
  const cp = character.position;
  for (const en of enemies) {
    if (en.defeated) continue;
    if (Math.hypot(cp.x - en.mesh.position.x, cp.z - en.mesh.position.z) < PICKUP_RADIUS) {
      en.defeated = true;
      scene.remove(en.mesh);
      npcEncounterCooldown = 4.0;
      window.on3DNpcEncounter?.("bully");
      updateHud();
      return;
    }
  }
  for (const st of strangers) {
    if (st.encountered) continue;
    if (Math.hypot(cp.x - st.mesh.position.x, cp.z - st.mesh.position.z) < PICKUP_RADIUS) {
      st.encountered = true;
      scene.remove(st.mesh);
      npcEncounterCooldown = 4.0;
      window.on3DNpcEncounter?.("stranger");
      updateHud();
      return;
    }
  }
  for (const fr of friends) {
    if (fr.met) continue;
    if (Math.hypot(cp.x - fr.mesh.position.x, cp.z - fr.mesh.position.z) < PICKUP_RADIUS) {
      fr.met = true;
      scene.remove(fr.mesh);
      npcEncounterCooldown = 4.0;
      window.on3DNpcEncounter?.("friend");
      updateHud();
      return;
    }
  }
}

const ERRAND_ARRIVAL_RADIUS = 3;

// 심부름 중엔 동전·불량배 대신 목적지(편의점 → 다시 집)에 가까워졌는지를 매 프레임 확인한다.
// main.js 쪽 async 흐름이 window.onErrandStoreArrival / window.onErrandHomeReturn을 기다리고 있다.
function updateErrand() {
  if (!currentErrand || !character || is3DWorldPaused()) return;
  const cp = character.position;
  if (currentErrand.phase === "toStore") {
    for (const id of currentErrand.storeIds) {
      const place = PLACES.find((p) => p.id === id);
      if (!place) continue;
      const dx = cp.x - place.x * WORLD_SCALE;
      const dz = cp.z - place.z * WORLD_SCALE;
      if (Math.hypot(dx, dz) < ERRAND_ARRIVAL_RADIUS) {
        currentErrand.phase = "awaitingDialog";
        window.onErrandStoreArrival?.(id);
        return;
      }
    }
  } else if (currentErrand.phase === "toHome") {
    if (Math.hypot(cp.x, cp.z) < ERRAND_ARRIVAL_RADIUS) {
      currentErrand.phase = "done";
      currentErrand = null;
      if (mom) mom.visible = false;
      if (phone3dBtnEl) phone3dBtnEl.hidden = false;
      syncFlyControls();
      window.onErrandHomeReturn?.();
    }
  }
}

// 심부름 또는 다음 일정 목적지에 해당하는 라벨 뒤에서 주황 빛이 점멸한다.
// 단, 목적지 300m 안에 도달하면 태양(광원) 효과는 끄고 목적지 라벨(goalBeacons)만 점멸하게 한다.
const GOAL_SUN_HIDE_DIST_M = 300;
function updateErrandHighlights() {
  const activeIds = missionActiveIds();
  const t = performance.now() / 300;
  const hideDist = GOAL_SUN_HIDE_DIST_M * WORLD_SCALE;
  Object.entries(placeHighlights).forEach(([id, sprite]) => {
    let active = activeIds.has(Number(id));
    if (active && character) {
      const d = Math.hypot(character.position.x - sprite.position.x, character.position.z - sprite.position.z);
      if (d <= hideDist) active = false;
    }
    sprite.visible = active;
    if (active) sprite.material.opacity = 0.7 + 0.3 * Math.sin(t) ** 2;
  });
}

// ── 📛 구역 이름(맵 에디터 FILL_ZONES style "area") — 이로이가 그 구역에 들어가면 "OO에 도착했다"를 띄운다.
// 구역에서 나갔다가 다시 들어오면 또 뜨지만, 같은 구역은 90초 안에 두 번 띄우지 않는다(경계에서 왔다 갔다 할 때).
// 구역이 겹치면 더 작은(안쪽) 구역 이름을 쓴다.
const AREA_ZONES = FILL_ZONES.filter((z) => z.style === "area" && String(z.name ?? "").trim()).map((z) => {
  let a = 0;
  for (let i = 0, j = z.pts.length - 1; i < z.pts.length; j = i++) a += (z.pts[j][0] + z.pts[i][0]) * (z.pts[j][1] - z.pts[i][1]);
  return { name: String(z.name).trim(), pts: z.pts, area: Math.abs(a / 2) };
}).sort((a, b) => a.area - b.area);
let areaZoneCur = null, areaZoneCheckT = 0, areaZoneInit = false;
const areaZoneShownAt = new Map(); // 이름 → 마지막으로 띄운 시각(초)
function updateAreaZones(dt) {
  if (!AREA_ZONES.length || !character) return;
  areaZoneCheckT -= dt;
  if (areaZoneCheckT > 0) return;
  areaZoneCheckT = 0.5;
  const rx = character.position.x / WORLD_SCALE, rz = character.position.z / WORLD_SCALE;
  const z = AREA_ZONES.find((q) => pointInPoly2D(rx, rz, q.pts)) || null;
  const name = z ? z.name : null;
  if (!areaZoneInit) { areaZoneInit = true; areaZoneCur = name; return; } // 처음 나왔을 때 서 있던 구역은 알리지 않는다
  if (name === areaZoneCur) return;
  if (flyMode || busFlowState?.phase === "riding") return; // 날거나 버스 타는 중엔 내린 뒤에 알린다
  areaZoneCur = name;
  if (!name) return;
  const now = performance.now() / 1000;
  if (now - (areaZoneShownAt.get(name) ?? -1e9) < 90) return;
  areaZoneShownAt.set(name, now);
  showBottomToast(`📍 ${name}에 도착했다`, 3200);
}

// ── 미션 도착지 이름표(목적지 비컨) ──
// 상단 목표 HUD에 뜨는 도착지(일정 장소·심부름 가게·집·재이 집·친구와 갈 공원)는 거리와 상관없이
// 이름표가 항상 화면에 보이고, 색이 주황↔노랑으로 깜빡인다. 아주 멀어서 카메라 시야 끝(far)을
// 넘는 곳은 같은 방향의 가까운 자리에 띄운다(이름표는 원근 축소를 안 하니 크기는 그대로다).
// 그 장소의 원래 이름표는 이 비컨과 겹치지 않게 그동안 숨긴다(updateLabelVisibility).
const goalBeaconTexCache = new Map(); // `${text}|${phase}` → { texture, w, h }
function goalBeaconTexture(text, phase) {
  const key = `${text}|${phase}`;
  if (goalBeaconTexCache.has(key)) return goalBeaconTexCache.get(key);
  const canvas = document.createElement("canvas");
  const ctx = canvas.getContext("2d");
  const fs = LABEL_FONT_SIZE;
  const label = `📍 ${text}`;
  ctx.font = `bold ${fs}px sans-serif`;
  canvas.width = Math.ceil(ctx.measureText(label).width) + 48;
  canvas.height = fs + LABEL_PAD_Y * 2 + 8;
  ctx.font = `bold ${fs}px sans-serif`;
  ctx.fillStyle = phase ? "#ffd23f" : "#ff5a36";
  ctx.strokeStyle = "#ffffff";
  ctx.lineWidth = 6;
  ctx.beginPath();
  if (ctx.roundRect) ctx.roundRect(3, 3, canvas.width - 6, canvas.height - 6, 18); else ctx.rect(3, 3, canvas.width - 6, canvas.height - 6);
  ctx.fill();
  ctx.stroke();
  ctx.fillStyle = phase ? "#3a2a00" : "#ffffff";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(label, canvas.width / 2, canvas.height / 2 + 2);
  const texture = new THREE.CanvasTexture(canvas);
  texture.minFilter = THREE.LinearFilter;
  const v = { texture, w: canvas.width, h: canvas.height };
  goalBeaconTexCache.set(key, v);
  return v;
}
const goalBeacons = new Map(); // key → { sprite, text, x, y, z, placeId }
let goalBeaconHiddenIds = new Set(); // 비컨이 대신 보여 주는 장소 id — 원래 이름표는 숨긴다
function placeLabelTop(placeId) {
  const lab = allLabelSprites.find((s) => s.userData.placeId === placeId);
  return lab ? lab.position.y : null;
}
// 지금 목표 HUD가 가리키는 도착지 목록
function currentGoalTargets() {
  const out = [];
  const W = WORLD_SCALE;
  const fromPlace = (id, text) => {
    const p = PLACES.find((q) => q.id === id);
    if (!p) return;
    const nm = text || (p.home ? "우리집" : String(p.name ?? "").trim()) || p.type || "목적지";
    out.push({ key: `p${id}`, text: nm, x: p.x * W, z: p.z * W, placeId: id });
  };
  if (currentErrand?.phase === "toStore") currentErrand.storeIds.forEach((id) => fromPlace(id));
  else if (currentErrand?.phase === "toHome") fromPlace(0, "우리집");
  else if (!flyMode) {
    if (jaei?.state === "following" && jaei.home) {
      out.push({ key: "jaeiHome", text: jaei.home.name || "재이네 집", x: jaei.home.x * W, z: jaei.home.z * W });
    } else if (streetFriend?.state === "toPark" && streetFriend.park) {
      out.push({ key: "friendPark", text: streetFriend.park.name || "공원", x: streetFriend.park.x * W, z: streetFriend.park.z * W });
    } else {
      const goal = window.getAdventureStatContext?.()?.nextGoal;
      if (goal) {
        if (goal.isRemote) {
          (window.getWorld3DTriggers?.()?.remoteGate?.gatePlace3dIds ?? [200, 211]).forEach((id) => fromPlace(id, window.getSubwayGateName?.(id) || "신금호역"));
        } else if (Array.isArray(goal.entryPos) && goal.entryPos.length >= 2) {
          const p = goal.place3dId != null ? PLACES.find((q) => q.id === goal.place3dId) : null;
          out.push({ key: `g${goal.place3dId ?? goal.label}`, text: (p && String(p.name ?? "").trim()) || goal.label, x: goal.entryPos[0] * W, z: goal.entryPos[1] * W, placeId: goal.place3dId ?? null });
        } else if (goal.place3dId != null) {
          fromPlace(goal.place3dId, String(PLACES.find((q) => q.id === goal.place3dId)?.name ?? "").trim() || goal.label);
        }
      }
    }
    // 🏅 배지·도감에서 "🧭 찾아가기"를 누른 명소(collection.js)
    const cg = window.getCollectionGoal3D?.();
    if (cg) fromPlace(cg.placeId, cg.text);
  }
  return out;
}
let goalBeaconCheckT = 0;
const _beaconDir = new THREE.Vector3();
function updateGoalBeacons(dt) {
  if (!scene || !camera) return;
  goalBeaconCheckT -= dt;
  if (goalBeaconCheckT <= 0) {
    goalBeaconCheckT = 0.25;
    const targets = character ? currentGoalTargets() : [];
    const keep = new Set();
    targets.forEach((t) => {
      const k = `${t.key}|${t.text}`;
      keep.add(k);
      let b = goalBeacons.get(k);
      if (!b) {
        const tex = goalBeaconTexture(t.text, 0);
        const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex.texture, depthTest: false, depthWrite: false, sizeAttenuation: false, transparent: true }));
        sprite.renderOrder = 1001;
        sprite.frustumCulled = false;
        scene.add(sprite);
        const topY = t.placeId != null ? placeLabelTop(t.placeId) : null;
        const y = topY != null ? topY : (getTerrainY(t.x, t.z) || 0) + 8 * WORLD_SCALE; // 이름표가 없는 곳은 땅에서 8m 위
        b = { sprite, text: t.text, x: t.x, y, z: t.z, placeId: t.placeId ?? null, w: tex.w, h: tex.h, phase: 0 };
        goalBeacons.set(k, b);
      }
    });
    for (const [k, b] of goalBeacons) {
      if (keep.has(k)) continue;
      scene.remove(b.sprite);
      b.sprite.material.dispose();
      goalBeacons.delete(k);
    }
    goalBeaconHiddenIds = new Set([...goalBeacons.values()].map((b) => b.placeId).filter((id) => id != null));
  }
  if (!goalBeacons.size) return;
  const phase = Math.floor(performance.now() / 450) % 2;
  const canvasH = (canvasEl && canvasEl.clientHeight) || 1;
  const halfFov = (camera.fov / 2) * (Math.PI / 180);
  const badgePx = LABEL_TARGET_FONT_PX * 1.25 * ((LABEL_FONT_SIZE + LABEL_PAD_Y * 2 + 8) / LABEL_FONT_SIZE);
  const sy = (badgePx * 2 * Math.tan(halfFov)) / canvasH;
  const maxD = camera.far * 0.6;
  for (const b of goalBeacons.values()) {
    if (b.phase !== phase) {
      b.phase = phase;
      b.sprite.material.map = goalBeaconTexture(b.text, phase).texture;
      b.sprite.material.needsUpdate = true;
    }
    _beaconDir.set(b.x - camera.position.x, b.y - camera.position.y, b.z - camera.position.z);
    const d = _beaconDir.length();
    if (d > maxD) b.sprite.position.copy(camera.position).addScaledVector(_beaconDir, maxD / d);
    else b.sprite.position.set(b.x, b.y, b.z);
    b.sprite.scale.set(sy * (b.w / b.h), sy, 1);
    b.sprite.visible = true;
  }
}

// ── 🏅 모으기(collection.js) — 동네 도감 도장·서울 명소 방문·숨은 길고양이·보물상자 ──
// 대상 목록은 collection.js가 준다(getCollectionTargets3D). 0.5초마다 캐릭터와 거리를 재서 반경 안에
// "새로 들어왔을 때" 한 번만 알린다. 고양이·보물은 씨앗 좌표에서 가장 가까운 보도 위에 놓는다.
let royMoveBonus = { run: 1, walk: 1 }; // 순발력·체력이 높을수록 빨리 뛴다(collection.js getRoyMoveBonus)
let collCheckT = 0, collBonusT = 0, collHiddenTry = 0;
const collInside = new Set();
let collHidden = null; // { cats: [{ id, mesh, x, z, found, near }], treasures: [...] }
let collPlaceById = null;
function makeCatMesh(def) {
  const g = new THREE.Group();
  const fur = new THREE.MeshStandardMaterial({ color: def.color, roughness: 0.95 });
  const belly = new THREE.MeshStandardMaterial({ color: def.belly || def.color, roughness: 0.95 });
  const patch = def.patch ? new THREE.MeshStandardMaterial({ color: def.patch, roughness: 0.95 }) : null;
  const S = 0.06;
  const sph = new THREE.SphereGeometry(1, 14, 10);
  const body = new THREE.Mesh(sph, fur); // 앉은 몸통(약간 앞으로 기울인 달걀 모양)
  body.scale.set(1.05 * S, 1.35 * S, 1.25 * S);
  body.position.set(0, 1.3 * S, -0.25 * S);
  body.rotation.x = -0.35;
  const chest = new THREE.Mesh(sph, belly);
  chest.scale.set(0.7 * S, 1.0 * S, 0.6 * S);
  chest.position.set(0, 1.35 * S, 0.55 * S);
  const head = new THREE.Mesh(sph, fur);
  head.scale.set(0.85 * S, 0.75 * S, 0.8 * S);
  head.position.set(0, 2.75 * S, 0.45 * S);
  const muzzle = new THREE.Mesh(sph, belly);
  muzzle.scale.set(0.42 * S, 0.3 * S, 0.3 * S);
  muzzle.position.set(0, 2.55 * S, 1.1 * S);
  const earGeo = new THREE.ConeGeometry(0.32 * S, 0.6 * S, 4);
  const earL = new THREE.Mesh(earGeo, patch || fur);
  earL.position.set(-0.45 * S, 3.4 * S, 0.35 * S);
  earL.rotation.z = 0.25;
  const earR = new THREE.Mesh(earGeo, fur);
  earR.position.set(0.45 * S, 3.4 * S, 0.35 * S);
  earR.rotation.z = -0.25;
  const eyeMat = new THREE.MeshBasicMaterial({ color: def.color === "#141414" || def.color === "#25262b" ? 0xf5d142 : 0x1b1b1b });
  const eyeGeo = new THREE.SphereGeometry(0.12 * S, 8, 6);
  const eyeL = new THREE.Mesh(eyeGeo, eyeMat);
  eyeL.position.set(-0.3 * S, 2.85 * S, 1.08 * S);
  const eyeR = eyeL.clone();
  eyeR.position.x = 0.3 * S;
  const legGeo = new THREE.CylinderGeometry(0.18 * S, 0.2 * S, 1.2 * S, 8);
  const legL = new THREE.Mesh(legGeo, belly);
  legL.position.set(-0.32 * S, 0.6 * S, 0.75 * S);
  const legR = legL.clone();
  legR.position.x = 0.32 * S;
  const tailPivot = new THREE.Group(); // 꼬리는 바닥에 둥글게 감고 끝을 살랑인다
  tailPivot.position.set(0.2 * S, 0.25 * S, -1.25 * S);
  const tail = new THREE.Mesh(new THREE.TorusGeometry(1.0 * S, 0.17 * S, 6, 14, Math.PI * 1.1), patch || fur);
  tail.rotation.x = Math.PI / 2;
  tailPivot.add(tail);
  g.add(body, chest, head, muzzle, earL, earR, eyeL, eyeR, legL, legR, tailPivot);
  if (patch) {
    const sp = new THREE.Mesh(sph, patch);
    sp.scale.set(0.6 * S, 0.6 * S, 0.7 * S);
    sp.position.set(0.55 * S, 1.8 * S, -0.6 * S);
    g.add(sp);
  }
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  g.userData.tail = tailPivot;
  g.userData.head = head;
  return g;
}
function makeTreasureMesh() {
  const g = new THREE.Group();
  const wood = new THREE.MeshStandardMaterial({ color: 0x8a4b1f, roughness: 0.8 });
  const gold = new THREE.MeshStandardMaterial({ color: 0xf2c230, metalness: 0.6, roughness: 0.35, emissive: 0x3a2a00 });
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.15, 0.18), wood);
  box.position.y = 0.075;
  const lid = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.26, 12, 1, false, 0, Math.PI), wood);
  lid.rotation.z = Math.PI / 2;
  lid.position.y = 0.15;
  const band = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.26, 0.19), gold);
  band.position.y = 0.13;
  const star = new THREE.Mesh(new THREE.OctahedronGeometry(0.06), new THREE.MeshBasicMaterial({ color: 0xfff1a8 }));
  star.position.y = 0.42;
  g.add(box, lid, band, star);
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  g.userData.star = star;
  return g;
}
function collSpotOnSidewalk(seed) {
  const W = WORLD_SCALE;
  const p = nearestPedPathPoint(seed[0] * W, seed[1] * W, 200 * W);
  if (!p) return null;
  // 보도 가운데보다 조금 바깥쪽(길 반대편일 가능성이 큰 쪽은 모르니 진행 방향 오른쪽)으로
  const off = (p.w || 0.3) * 0.25;
  const x = p.x - p.tz * off, z = p.z + p.tx * off;
  const y = groundHeightAt(x, z, getTerrainY(x, z));
  return { x, y, z, yaw: Math.atan2(p.tx, p.tz) + Math.PI / 2 };
}
function spawnCollectionHidden() {
  const info = window.getCollectionHidden3D?.();
  if (!info || !pedPaths.length || !scene) return false;
  collHidden = { cats: [], treasures: [] };
  info.cats.forEach((def) => {
    const at = collSpotOnSidewalk(def.seed);
    if (!at) return;
    const mesh = makeCatMesh(def);
    mesh.position.set(at.x, at.y, at.z);
    mesh.rotation.y = at.yaw;
    mesh.userData.collKind = "cat";
    scene.add(mesh);
    collHidden.cats.push({ id: def.id, mesh, x: at.x, z: at.z, baseYaw: at.yaw, near: false, phase: Math.random() * 6 });
  });
  info.treasures.forEach((def) => {
    if (def.found) return;
    const at = collSpotOnSidewalk(def.seed);
    if (!at) return;
    const mesh = makeTreasureMesh();
    mesh.position.set(at.x, at.y, at.z);
    mesh.rotation.y = at.yaw;
    mesh.userData.collKind = "treasure";
    scene.add(mesh);
    collHidden.treasures.push({ id: def.id, mesh, x: at.x, z: at.z, found: false });
  });
  return true;
}
function updateCollection3D(dt) {
  if (!character || !scene) return;
  collBonusT -= dt;
  if (collBonusT <= 0) {
    collBonusT = 1;
    royMoveBonus = window.getRoyMoveBonus?.() || royMoveBonus;
  }
  if (!collHidden) {
    collHiddenTry -= dt;
    if (collHiddenTry <= 0) {
      collHiddenTry = 2;
      spawnCollectionHidden();
    }
  }
  const cp = character.position;
  const t = performance.now() / 1000;
  if (collHidden) {
    for (const c of collHidden.cats) {
      const d = Math.hypot(cp.x - c.x, cp.z - c.z);
      if (d > 25) continue;
      const tail = c.mesh.userData.tail;
      if (tail) tail.rotation.y = Math.sin(t * 2.2 + c.phase) * 0.35;
      // 가까이 오면 로이 쪽을 본다
      const want = d < 4 ? Math.atan2(cp.x - c.x, cp.z - c.z) : c.baseYaw;
      let dy = want - c.mesh.rotation.y;
      dy = Math.atan2(Math.sin(dy), Math.cos(dy));
      c.mesh.rotation.y += dy * Math.min(1, dt * 3);
      const nearNow = d < 0.9 && !flyMode;
      if (nearNow && !c.near) window.onCatFound3D?.(c.id);
      c.near = nearNow ? true : d > 1.6 ? false : c.near;
    }
    for (const tr of collHidden.treasures) {
      if (tr.found) continue;
      const star = tr.mesh.userData.star;
      if (star) {
        star.rotation.y = t * 2;
        star.position.y = 0.42 + Math.sin(t * 3) * 0.05;
      }
      if (!flyMode && Math.hypot(cp.x - tr.x, cp.z - tr.z) < 0.7) {
        tr.found = true;
        scene.remove(tr.mesh);
        playTone({ freq: 660, freqEnd: 1320, type: "triangle", dur: 0.35, gain: 0.12 });
        window.onTreasureFound3D?.(tr.id);
      }
    }
  }
  collCheckT -= dt;
  if (collCheckT > 0) return;
  collCheckT = 0.5;
  if (flyMode || busFlowState?.phase === "riding" || is3DWorldPaused() || currentErrand) return;
  const targets = window.getCollectionTargets3D?.();
  if (!targets || !targets.length) return;
  if (!collPlaceById) collPlaceById = new Map(PLACES.map((p) => [p.id, p]));
  const rx = cp.x / WORLD_SCALE, rz = cp.z / WORLD_SCALE;
  for (const tg of targets) {
    const key = `${tg.kind}:${tg.id}`;
    let inside = false;
    if (tg.special === "bikelane") inside = bikeLaneHit(cp.x, cp.z);
    else {
      const p = collPlaceById.get(tg.placeId);
      inside = !!p && Math.hypot(p.x - rx, p.z - rz) < tg.r;
    }
    if (!inside) {
      collInside.delete(key);
      continue;
    }
    if (collInside.has(key)) continue;
    collInside.add(key);
    if (tg.done) continue;
    // 대화창이 떠 있는 등 지금 못 보여 주면 다음에 다시 들어올 때 보여 준다
    Promise.resolve(window.onCollectionTarget3D?.(tg.kind, tg.id)).then((ok) => { if (!ok) collInside.delete(key); });
    return;
  }
}
// 지금 서 있는 곳 이름(사진 설명용) — 명소 반경 안이면 명소 id도 함께
function collPhotoPlace() {
  const cp = character.position;
  const rx = cp.x / WORLD_SCALE, rz = cp.z / WORLD_SCALE;
  if (!collPlaceById) collPlaceById = new Map(PLACES.map((p) => [p.id, p]));
  for (const tg of window.getCollectionTargets3D?.() || []) {
    if (tg.kind !== "landmark") continue;
    if (tg.special === "bikelane" ? bikeLaneHit(cp.x, cp.z) : (() => { const p = collPlaceById.get(tg.placeId); return p && Math.hypot(p.x - rx, p.z - rz) < tg.r; })()) return { landmarkId: tg.id, name: null };
  }
  return { landmarkId: null, name: get3DNearbyContext().nearestPlaceName };
}
function takePhoto3D() {
  if (!renderer || !scene || !camera || !character) return;
  renderer.render(scene, camera); // 같은 순간에 그려야 캔버스를 읽을 수 있다(preserveDrawingBuffer 없이)
  const src = renderer.domElement;
  const w = 360, h = Math.max(1, Math.round((w * src.height) / Math.max(1, src.width)));
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  c.getContext("2d").drawImage(src, 0, 0, w, h);
  let url = null;
  try {
    url = c.toDataURL("image/jpeg", 0.72);
  } catch (err) {
    url = null;
  }
  const flash = document.getElementById("neighborhood3d-flash");
  if (flash) {
    flash.hidden = true;
    void flash.offsetWidth;
    flash.hidden = false;
    setTimeout(() => { flash.hidden = true; }, 480);
  }
  playTone({ freq: 1800, freqEnd: 900, type: "square", dur: 0.06, gain: 0.08 });
  const where = collPhotoPlace();
  if (url) window.onPhotoTaken3D?.(url, where.name, where.landmarkId);
}

// 캐릭터 모델은 지형·도로를 짓는 동안 미리 받아 둔다(예전엔 다 지은 뒤에야 받기 시작해서 그만큼 더 기다렸다)
let characterGltfPromise = null;
// ── 옷(코디)에 따라 밖에서 입고 다니는 3D 모델이 달라진다 ──
// 캐릭터들은 전부 같은 믹사모 뼈대(28개)라서 동작은 한 벌만 있으면 모두가 나눠 쓴다.
// 그래서 옷 모델·엄마·행인 glb에는 동작을 굽지 않고, 아래 ANIM_LIB에서 가져다 재생한다.
// (덕분에 "엄마가 로이와 같은 포즈로 춤추기"도 같은 클립을 틀어 주기만 하면 된다.)
const OUTFIT_MODELS = {
  set_01: "char_roy_rise1.glb", // RISE 유니폼 = 기본
  set_02: "char_roy_white.glb", // 흰 티에 청바지
  set_03: "char_roy_mell.glb", // 멜빵에 반바지
  set_06: "char_roy_gray.glb", // 회색 후디에 면바지
  set_07: "char_roy_nike.glb", // Nike 맨투맨
  set_08: "char_roy_newjeans1.glb", // Adidas 후드티
  set_09: "char_roy_gentleman.glb", // 턱시도
  set_10: "char_roy_secret1.glb", // 현빈 추리닝
  set_11: "char_roy_brucelee.glb", // 이소룡 추리닝
  set_12: "char_roy_police.glb", // 경찰 제복
  set_14: "char_roy_soccer.glb", // 손흥민 유니폼
  set_15: "char_roy_taekwon1.glb", // 태권도복
};
const DEFAULT_CHAR_MODEL = "char_roy_rise1.glb"; // 모델이 없는 코디는 전부 이걸로
const ANIM_LIB_BASIC = "char_roy_rise1.glb"; // 걷기·달리기·대기·점프·인사·발차기 등 20개
const ANIM_LIB_EXTRA = "char_roy_rise2.glb"; // 춤·수영·넘어지기 등 20개 (필요할 때만)
// 기본 묶음(rise1) 말고 "필요할 때만" 받는 추가 동작 묶음들 — 춤추기·친구와 놀기에서 같이 쓴다.
// 2026-12-13에 rise3~5(각 20개)를 더했다. 새 묶음을 올리면 여기 파일명만 추가하면 된다
// (animations.csv의 "묶음" 번호 n = char_roy_rise{n}.glb).
const ANIM_LIB_EXTRAS = ["char_roy_rise2.glb", "char_roy_rise3.glb", "char_roy_rise4.glb", "char_roy_rise5.glb", "char_roy_rise6.glb"];
// rise6: 계단 오르기·벽타기·낙하 동작. 같은 이름(Walking·Running)이 겹치면 앞 묶음 것을 쓰므로 기본 걷기는 그대로다.
// 예전 코드가 부르던 이름 → 새 모델의 동작 이름. 호출부를 전부 고치지 않으려고 별칭으로 둔다.
const ACTION_ALIASES = { Idle_02: "Idle", Wave_for_Help_4: "Wave_for_Help_1" };

let animLibPromise = null; // 기본 동작 묶음(모든 캐릭터가 공유)
function loadAnimLibrary() {
  if (!animLibPromise) {
    animLibPromise = gltfLoader.loadAsync(`models/${ANIM_LIB_BASIC}?v=${CHAR_ASSET_VERSION}`).then((g) => g.animations);
  }
  return animLibPromise;
}
// 믹서에 클립을 걸고, 옛 이름으로도 찾을 수 있게 별칭을 함께 등록한다
function registerClips(targetMixer, store, clips) {
  clips.forEach((clip) => {
    if (!store[clip.name]) store[clip.name] = targetMixer.clipAction(clip);
  });
  Object.entries(ACTION_ALIASES).forEach(([oldName, newName]) => {
    if (!store[oldName] && store[newName]) store[oldName] = store[newName];
  });
}
function outfitModelFile() {
  const set = typeof window.getEquippedOutfit === "function" ? window.getEquippedOutfit() : null;
  return OUTFIT_MODELS[set] || DEFAULT_CHAR_MODEL;
}
function preloadCharacter() {
  if (!characterGltfPromise) {
    characterGltfPromise = gltfLoader.loadAsync(`models/${outfitModelFile()}?v=${CHAR_ASSET_VERSION}`);
  }
  return characterGltfPromise;
}
function loadCharacter() {
  return Promise.all([preloadCharacter(), loadAnimLibrary()]).then(([gltf, libClips]) => {
    character = gltf.scene;
    character.scale.setScalar(CHAR_SCALE);
    character.traverse((o) => {
      if (o.isMesh) o.castShadow = true;
    });
    scene.add(character);
    mixer = new THREE.AnimationMixer(character);
    // 옷 모델이 자기 동작을 들고 있으면(=기본 RISE) 그것부터, 없으면 공용 동작 묶음에서
    registerClips(mixer, actions, gltf.animations && gltf.animations.length ? gltf.animations : libClips);
    if (!gltf.animations || !gltf.animations.length) registerClips(mixer, actions, libClips);
    // 넘어지기(falling_down)·일어나기(Stand_Up3) 동작을 백그라운드에서 미리 준비해 차에 치여도 즉시 재생되게 한다
    loadAnimLibraryExtra().then((extraClips) => {
      if (mixer && extraClips && extraClips.length) {
        registerClips(mixer, actions, extraClips);
        danceLoaded = true;
      }
    });
  });
}

function playAction(name, { loop = true, onFinished } = {}) {
  const next = actions[name];
  if (!next || next === currentAction) return;
  if (currentAction) currentAction.fadeOut(0.2);
  next.timeScale = 1;
  next.reset().setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, loop ? Infinity : 1);
  next.clampWhenFinished = !loop;
  next.fadeIn(0.2).play();
  currentAction = next;
  if (!loop && onFinished) {
    const onFinishedEvt = (e) => {
      if (e.action !== next) return;
      mixer.removeEventListener("finished", onFinishedEvt);
      onFinished();
    };
    mixer.addEventListener("finished", onFinishedEvt);
  }
}

function canUseFlyMode() {
  return !!(ready && character && !currentErrand && !knockdownState && busFlowState?.phase !== "riding");
}

function syncFlySpeedButtons() {
  flyAltEl?.querySelectorAll("[data-flyspeed]").forEach((btn) => {
    const active = Number(btn.dataset.flyspeed) === flySpeedMult;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-pressed", String(active));
  });
}

function setFlySpeedMult(mult, { silent = false } = {}) {
  const n = Number(mult);
  if (!FLY_SPEED_PRESETS.includes(n)) return flySpeedMult;
  flySpeedMult = n;
  syncFlySpeedButtons();
  syncRunLockState(false);
  if (flyMode) {
    updateHud();
    if (!silent) showBottomToast(`⚡ 비행 속도 x${flySpeedMult} 설정`, 1600);
  }
  return flySpeedMult;
}

// ════════════════════════════════════════════════════════════════════════════
// ── 동작 테스트(자유여행 점검용, 🪽 비행 버튼 왼쪽의 숨은 🎬 버튼) ──
// · 부를 사람: characters.csv의 모든 캐릭터(중복 줄 제외). 누를 때마다 한 명씩 로이 옆에 세운다(인원 제한 없음).
// · 동작: animations.csv의 모든 동작(번호·이름·클립명). 누르면 불러 둔 모두가 같은 동작을 같은 순간부터 한다.
// · 동작 묶음은 animations.csv의 "묶음" 번호 n → models/char_roy_rise{n}.glb 로 읽는다 — rise3·4…를 올리고
//   animations.csv에 줄만 더하면 여기 목록에 저절로 나온다.
// ════════════════════════════════════════════════════════════════════════════
let animTestBtnEl = null, animTestPanelEl = null;
let animTestChars = []; // { root, mixer, actions, playing }
let animTestPose = null; // 지금 모두가 하는 클립명
let animTestRoyPose = null; // 로이도 같이 할 클립명(서 있는 동안만 — 움직이면 걷기·뛰기가 먼저다)
let animTestCsvPromise = null;
const animTestModelCache = new Map(); // glb → Promise<gltf>
const animTestLibCache = new Map(); // 묶음 번호 → Promise<clips[]>

// ── 경복궁 건물 안내 ──────────────────────────────────────────────
// palace_info.csv(탭 구분)에 적어 둔 설명을, 로이가 그 건물 반경 안에 들어오면 창으로 띄운다.
// · 한 건물당 한 번만 저절로 뜬다(나갔다 다시 와도 또 뜨지 않는다). 다시 보고 싶으면
//   반경 안에 있는 동안 왼쪽 위 "📜 안내 보기" 버튼을 누른다.
// · 창이 떠 있어도 걸어 다닐 수 있고, 건물에서 멀어지면 저절로 닫힌다.
// · 본문이 비어 있는 줄은 건너뛴다 — CSV를 채우는 대로 하나씩 살아난다.
let palaceInfoEls = null;          // { btn, panel, title, body, close }
let palaceInfoPromise = null;      // CSV 읽기(한 번만)
let palaceInfoSpots = null;        // [{ place, radius, title, body }]
let palaceInfoNearId = null;       // 지금 반경 안에 있는 장소 id
let palaceInfoOpenId = null;       // 지금 창에 띄워 둔 장소 id
let palaceInfoGreeting = false;    // 로이 대사(대화창)를 띄워 둔 동안
const palaceInfoAutoShown = new Set(); // 이번 접속에 저절로 띄운 적 있는 장소
let palaceInfoTimer = 0;           // 0.2초에 한 번만 검사한다

const PALACE_INFO_DEFAULT_RADIUS = 35; // 실제 m
function loadPalaceInfoCsv() {
  if (!palaceInfoPromise) {
    palaceInfoPromise = fetch(`palace_info.csv?v=${ASSET_VERSION}`)
      .then((r) => (r.ok ? r.text() : ""))
      .then(parseTsvCsv)
      .catch(() => []);
  }
  return palaceInfoPromise;
}
function buildPalaceInfoSpots(rows) {
  const byId = new Map(PLACES.map((p) => [String(p.id), p]));
  const spots = [];
  for (const r of rows) {
    const body = (r["본문"] || "").trim();
    if (!body) continue; // 아직 안 채운 줄
    const place = byId.get((r["장소id"] || "").trim())
      || PLACES.find((p) => p.name && p.name === (r["이름"] || "").trim());
    if (!place) continue;
    const radius = Number(r["반경"]) > 0 ? Number(r["반경"]) : PALACE_INFO_DEFAULT_RADIUS;
    spots.push({
      place,
      radius: radius * WORLD_SCALE,
      title: (r["제목"] || "").trim() || place.name || "",
      body: body.replace(/\\n/g, "\n"),  // CSV에 적은 \n 을 진짜 줄바꿈으로
    });
  }
  return spots;
}
function ensurePalaceInfoEls() {
  if (palaceInfoEls) return palaceInfoEls;
  const panel = document.getElementById("neighborhood3d-info-panel");
  const btn = document.getElementById("neighborhood3d-info-btn");
  if (!panel || !btn) return null;
  palaceInfoEls = {
    btn, panel,
    title: document.getElementById("neighborhood3d-info-title"),
    body: document.getElementById("neighborhood3d-info-body"),
    close: document.getElementById("neighborhood3d-info-close"),
  };
  btn.addEventListener("click", () => {
    const spot = palaceInfoSpots?.find((sp) => sp.place.id === palaceInfoNearId);
    if (spot) openPalaceInfo(spot);
  });
  palaceInfoEls.close?.addEventListener("click", () => closePalaceInfo());
  // 화면 왼쪽 절반은 조이스틱이라, 설명창 안에서 끄는 동작을 조이스틱으로 넘기지 않는다
  ["pointerdown", "touchstart", "wheel"].forEach((ev) =>
    panel.addEventListener(ev, (e) => e.stopPropagation(), { passive: true }));
  return palaceInfoEls;
}
// 문화재 앞에 서면 로이가 먼저 한마디 한다 — 올 때마다 다른 말이 나오게 여러 개 중에 고른다
const ROY_HERITAGE_LINES = [
  (n) => `우와~ 여긴 ${n} 이구나?? 엄청 웅장한데?`,
  (n) => `${n}! 엄청 크고 멋있는데?`,
  (n) => `여기가 ${n}이야? 여기에 조선시대의 왕이 사셨겠지?`,
  (n) => `${n} 처음 봐! 지붕 기와가 진짜 멋있다~`,
  (n) => `${n}... 옛날 사람들은 어떻게 이런 걸 지었을까?`,
  (n) => `우와, ${n} 앞에 서니까 내가 엄청 작아 보여!`,
  (n) => `${n}이래! 단청 색깔이 진짜 예쁘다~`,
  (n) => `${n}... 여기서 임금님이 걸어 다니셨을까?`,
];
function showPalaceInfoPanel(spot) {
  const els = ensurePalaceInfoEls();
  if (!els) return;
  els.title.textContent = spot.title;
  els.body.textContent = spot.body;
  els.body.scrollTop = 0;   // 늘 처음부터 — 내용이 짧으면 스크롤바도 안 생긴다
  els.panel.hidden = false;
  els.btn.hidden = true;
  palaceInfoOpenId = spot.place.id;
}
// 처음 도착했을 때: 보통 대화창으로 로이가 한마디 하고(▶를 누르면) 설명창이 뜬다.
// 다시 볼 때(📜 버튼)는 대사 없이 설명창만 연다.
function openPalaceInfo(spot, { greet = false } = {}) {
  if (!greet || typeof window.showRoyLine3D !== "function") { showPalaceInfoPanel(spot); return; }
  const say = ROY_HERITAGE_LINES[Math.floor(Math.random() * ROY_HERITAGE_LINES.length)](spot.title);
  palaceInfoOpenId = spot.place.id; // 대사 보는 동안 또 뜨지 않게 미리 잡아 둔다
  palaceInfoGreeting = true;
  Promise.resolve(window.showRoyLine3D(`🏯 ${spot.title}`, `"${say}"`))
    .catch(() => {})
    .finally(() => {
      palaceInfoGreeting = false;
      // ▶를 누르는 사이에 멀어졌으면 설명창은 띄우지 않는다
      if (palaceInfoNearId === spot.place.id) showPalaceInfoPanel(spot);
      else palaceInfoOpenId = null;
    });
}
function closePalaceInfo() {
  const els = ensurePalaceInfoEls();
  if (!els) return;
  els.panel.hidden = true;
  palaceInfoOpenId = null;
  // 아직 그 건물 앞에 서 있으면 다시 열 수 있게 버튼을 돌려 둔다
  els.btn.hidden = palaceInfoNearId === null;
}
function hidePalaceInfoUi() {
  const els = ensurePalaceInfoEls();
  if (!els) return;
  els.panel.hidden = true;
  els.btn.hidden = true;
  palaceInfoOpenId = null;
  palaceInfoNearId = null;
}
function updatePalaceInfo(dt) {
  palaceInfoTimer -= dt;
  if (palaceInfoTimer > 0) return;
  palaceInfoTimer = 0.2;
  if (palaceInfoGreeting) return;  // 로이가 한마디 하는 중(대화창 때문에 월드가 멈춰 있다)
  if (!character || flyMode || is3DWorldPaused() || busFlowState?.phase === "riding") {
    if (palaceInfoNearId !== null) hidePalaceInfoUi();
    return;
  }
  if (!palaceInfoSpots) {
    if (palaceInfoSpots !== null) return;
    palaceInfoSpots = [];               // 두 번 읽지 않게 먼저 비워 둔다
    loadPalaceInfoCsv().then((rows) => { palaceInfoSpots = buildPalaceInfoSpots(rows); });
    return;
  }
  const cx = character.position.x, cz = character.position.z;
  let near = null, bestD = Infinity;
  for (const sp of palaceInfoSpots) {
    const d = Math.hypot(sp.place.x * WORLD_SCALE - cx, sp.place.z * WORLD_SCALE - cz);
    if (d <= sp.radius && d < bestD) { bestD = d; near = sp; }
  }
  const nearId = near?.place.id ?? null;
  if (nearId === palaceInfoNearId) return;
  palaceInfoNearId = nearId;
  const els = ensurePalaceInfoEls();
  if (!els) return;
  if (nearId === null) {
    els.panel.hidden = true;            // 멀어지면 창도 버튼도 닫는다
    els.btn.hidden = true;
    palaceInfoOpenId = null;
    return;
  }
  if (!palaceInfoAutoShown.has(nearId)) {
    palaceInfoAutoShown.add(nearId);
    openPalaceInfo(near, { greet: true }); // 처음 도착: 로이 대사 → 설명창
  } else if (palaceInfoOpenId !== nearId) {
    els.panel.hidden = true;
    els.btn.hidden = false;             // 두 번째부터는 버튼만
    palaceInfoOpenId = null;
  }
}

function parseTsvCsv(text) {
  const lines = text.split(/\r?\n/).filter((l) => l.trim() && !l.startsWith("#"));
  const head = (lines.shift() || "").split("\t");
  return lines.map((l) => {
    const cols = l.split("\t");
    const row = {};
    head.forEach((h, i) => { row[h.trim()] = (cols[i] || "").trim(); });
    return row;
  });
}
function loadAnimTestCsv() {
  if (!animTestCsvPromise) {
    const get = (f) => fetch(`${f}?v=${ASSET_VERSION}`).then((r) => (r.ok ? r.text() : "")).then(parseTsvCsv).catch(() => []);
    animTestCsvPromise = Promise.all([get("characters.csv"), get("animations.csv")]).then(([chars, anims]) => {
      const seen = new Set();
      const people = [];
      chars.forEach((r) => {
        if (!r.glb || ["중복", "변환대기", "동작용"].includes(r["상태"]) || seen.has(r.glb)) return;
        seen.add(r.glb);
        const name = r["캐릭터명"] && r["캐릭터명"] !== "(무작위)" ? r["캐릭터명"] : `${r["유형"] || "행인"}(${r["성별"] || ""}${r["연령"] ? " " + r["연령"] : ""})`;
        const outfit = r["의상"] && r["의상"] !== "-" ? r["의상"] : "";
        people.push({ glb: r.glb, label: outfit ? `${name} · ${outfit}` : name });
      });
      const seenClip = new Set();
      const moves = [];
      anims.forEach((r) => {
        const clip = r["클립명"];
        if (!clip || seenClip.has(clip)) return;
        seenClip.add(clip);
        // 유형·세부는 Meshy 분류 그대로다(animations.csv) — 목록에서 묶어 보여 주는 데 쓴다
        moves.push({ no: r["번호"], pack: Number(r["묶음"]) || 1, kind: r["유형"] || "", sub: r["세부"] || "", name: r["동작"], clip });
      });
      return { people, moves };
    });
  }
  return animTestCsvPromise;
}
function loadAnimTestPack(n) {
  if (!animTestLibCache.has(n)) {
    let pr;
    if (n === 1) pr = loadAnimLibrary();
    else if (n === 2) pr = loadAnimLibraryExtra();
    else pr = loadAnimPackClips(`char_roy_rise${n}.glb`); // 같은 파일을 두 번 받지 않게 공용 캐시를 쓴다
    animTestLibCache.set(n, pr);
  }
  return animTestLibCache.get(n);
}
// 동작 목록에 나오는 묶음을 전부 받아서 한 줄로 합친다(같은 이름은 앞 묶음 것)
function loadAnimTestClips() {
  return loadAnimTestCsv().then(({ moves }) => {
    const packs = [...new Set([1, 2, ...moves.map((m) => m.pack)])].sort((a, b) => a - b);
    return Promise.all(packs.map(loadAnimTestPack)).then((lists) => lists.flat());
  });
}

function animTestSpot(i) {
  // 로이 둘레에 해바라기 씨 배열로 겹치지 않게 늘어세운다
  const cx = character.position.x, cz = character.position.z;
  const a = i * 2.39996 + (character.rotation.y || 0) + Math.PI / 2;
  const r = 0.5 + 0.2 * Math.sqrt(i);
  const x = cx + Math.sin(a) * r;
  const z = cz + Math.cos(a) * r;
  return [x, groundHeightAt(x, z), z];
}

function playAnimTestOn(c, clip, syncTime = null) {
  const next = c.actions[clip] || c.actions.Idle;
  if (!next) return;
  for (const act of Object.values(c.actions)) if (act !== next) act.stop();
  next.enabled = true;
  next.timeScale = 1; // 따라오며 걷던 속도 보정(followTarget이 건드린다)이 동작에 묻어오지 않게
  next.reset().setEffectiveWeight(1).setLoop(THREE.LoopRepeat, Infinity).play();
  if (syncTime != null) next.time = syncTime;
  c.playing = clip;
}

function summonAnimTestChar(person) {
  if (!character) return;
  if (!animTestModelCache.has(person.glb)) {
    animTestModelCache.set(person.glb, gltfLoader.loadAsync(`models/${person.glb}?v=${CHAR_ASSET_VERSION}`));
  }
  showToast(`${person.label} 부르는 중…`, 1500);
  Promise.all([animTestModelCache.get(person.glb), loadAnimTestClips()]).then(([gltf, clips]) => {
    if (!character) return;
    const root = cloneSkinned(gltf.scene);
    root.scale.setScalar(CHAR_SCALE);
    root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.frustumCulled = false; } });
    const [x, y, z] = animTestSpot(animTestChars.length);
    root.position.set(x, y, z);
    root.rotation.y = Math.atan2(character.position.x - x, character.position.z - z); // 로이를 바라본다
    scene.add(root);
    const mixer = new THREE.AnimationMixer(root);
    const actions = {};
    registerClips(mixer, actions, clips);
    const c = { root, mixer, actions, playing: null, label: person.label };
    // 이미 다른 사람들이 동작 중이면 같은 박자로 끼어든다
    const lead = animTestChars.find((o) => o.playing === animTestPose);
    const t = lead ? lead.actions[animTestPose]?.time : null;
    animTestChars.push(c);
    playAnimTestOn(c, animTestPose || "Idle", t);
    showToast(`${person.label} 등장 (지금 ${animTestChars.length}명)`, 1500);
  }).catch((err) => {
    console.warn("[동작 테스트] 모델을 못 불러왔어요", person.glb, err);
    showToast(`${person.label} 모델을 못 불러왔어요`, 2000);
  });
}

function setAnimTestPose(move) {
  animTestPose = move.clip;
  loadAnimTestPack(move.pack).then((clips) => {
    // 새 묶음(rise3…)이면 이미 불러 둔 사람들에게도 클립을 걸어 준다
    animTestChars.forEach((c) => registerClips(c.mixer, c.actions, clips));
    // 로이도 함께 해야 하니 로이 믹서에도 같은 클립을 등록한다(동작 묶음은 모두 같은 믹사모 뼈대다)
    if (mixer) registerClips(mixer, actions, clips);
    if (!clips.some((cl) => cl.name === move.clip) && !animTestChars.some((c) => c.actions[move.clip]) && !actions[move.clip]) {
      showToast(`${move.clip} 동작이 묶음 ${move.pack}에 없어요`, 2200);
      return;
    }
    animTestChars.forEach((c) => playAnimTestOn(c, move.clip, 0));
    // 로이는 서 있을 때만 같이 한다 — 걷거나 뛰는 중이면 걷기·뛰기가 먼저고, 멈추면 이 동작으로 돌아온다
    animTestRoyPose = move.clip;
    if (!characterMoving) playAction(move.clip);
    showToast(`${move.name} (${move.clip}) — 로이 + ${animTestChars.length}명`, 1600);
  });
}

function clearAnimTestChars() {
  animTestChars.forEach((c) => {
    c.mixer.stopAllAction();
    scene.remove(c.root);
  });
  animTestChars = [];
  animTestPose = null;
  animTestRoyPose = null; // 로이도 평소 모습으로 돌아간다
}

// 부른 사람들이 설 자리(진형) — 🎬 패널의 "🧍 진형"에서 고른다.
//  · line-N : 로이 뒤로 한 줄에 N명씩 줄지어 따라온다(N = 1·2·3·5·7·10, 기본 3 — 예전 방식)
//  · circle : 로이를 가운데 두고 둥글게 둘러선다(사람이 많으면 원이 커진다, 다들 로이를 본다)
const ANIM_TEST_FORMATIONS = [
  { id: "line-3", label: "3열 줄 (기본)" },
  { id: "circle", label: "⭕ 둥글게" },
  { id: "line-1", label: "1열 줄" },
  { id: "line-2", label: "2열 줄" },
  { id: "line-5", label: "5열 줄" },
  { id: "line-7", label: "7열 줄" },
  { id: "line-10", label: "10열 줄" },
];
let animTestFormation = "line-3";
const ANIM_TEST_GAP = 0.75; // 사람 사이 간격(월드 단위)
// 반환: [x, z, 바라볼 방향]
function animTestFollowSpot(i) {
  const cp = character.position;
  const rotY = character.rotation.y;
  const n = animTestChars.length || 1;
  if (animTestFormation === "circle") {
    const r = Math.max(1.0, (n * ANIM_TEST_GAP) / (2 * Math.PI));
    const a = rotY + Math.PI + (i / n) * Math.PI * 2; // 첫 사람은 로이 바로 뒤에서부터
    const x = cp.x + Math.sin(a) * r, z = cp.z + Math.cos(a) * r;
    return [x, z, Math.atan2(cp.x - x, cp.z - z)];
  }
  const cols = Math.max(1, Number(animTestFormation.split("-")[1]) || 3);
  const row = Math.floor(i / cols);
  const inRow = Math.min(cols, n - row * cols); // 마지막 줄은 남은 사람만 가운데 정렬
  const col = (i % cols) - (inRow - 1) / 2;
  const back = 0.95 + row * ANIM_TEST_GAP;
  const side = col * ANIM_TEST_GAP;
  const fwdX = Math.sin(rotY), fwdZ = Math.cos(rotY);
  const rightX = Math.cos(rotY), rightZ = -Math.sin(rotY);
  return [cp.x - fwdX * back + rightX * side, cp.z - fwdZ * back + rightZ * side, rotY];
}

// 부른 사람들은 로이를 따라다닌다(로이가 걸으면 걷고, 뛰면 뛴다 — followTarget이 속도를 보고 고른다).
// 로이가 멈춰 서면 고른 동작으로 돌아가고, 늦게 합류한 사람도 먼저 하던 사람과 박자를 맞춘다.
function updateAnimTestChars(dt) {
  if (!animTestChars.length) return;
  if (!character) { for (const c of animTestChars) c.mixer.update(dt); return; }
  const rotY = character.rotation.y;
  animTestChars.forEach((c, i) => {
    const [tx, tz, face] = animTestFollowSpot(i);
    // 멈춰 섰을 때 고른 동작으로 돌아가는 처리는 followTarget 안에서 한 번만 한다 —
    // 여기서 또 걸면 매 프레임 clip이 번갈아 바뀌어 재생이 0초로 되돌아간다(첫 포즈에서 멈춘 것처럼 보임).
    followTarget(c, tx, tz, face ?? rotY, dt, RUN_SPEED * 1.15, animTestPose);
  });
  for (const c of animTestChars) c.mixer.update(dt);
}

function renderAnimTestPanel(view) {
  if (!animTestPanelEl) return;
  const p = animTestPanelEl;
  p.innerHTML = "";
  const head = document.createElement("div");
  head.className = "nb-animtest-head";
  const mk = (txt, cls, fn) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = cls;
    b.textContent = txt;
    b.addEventListener("click", (ev) => { ev.stopPropagation(); fn(); });
    return b;
  };
  head.append(
    mk("🧑 부를 사람 고르기", `nb-animtest-tab${view === "people" ? " active" : ""}`, () => renderAnimTestPanel("people")),
    mk(`🛠 운영자모드${adminMode ? " ON" : ""}`, `nb-animtest-tab nb-animtest-admin${adminMode ? " active" : ""}`, () => {
      adminMode = !adminMode;
      showBottomToast(adminMode
        ? "🛠 운영자모드 ON — 벽에 막히면 타고 오르고(순발력이 낮으면 미끄러져요), 높은 턱에서는 타고 내려가요"
        : "🛠 운영자모드 OFF", 3200);
      renderAnimTestPanel(view);
    }),
    mk("💃 동작 고르기", `nb-animtest-tab${view === "moves" ? " active" : ""}`, () => renderAnimTestPanel("moves")),
    mk("🧍 진형", `nb-animtest-tab${view === "formation" ? " active" : ""}`, () => renderAnimTestPanel("formation")),
  );
  p.append(head);
  // 화면에 떠 있는 버튼·HUD를 모두 숨긴다(사람들 모습만 보기) — 🎬을 다시 누르면 돌아온다
  head.after(mk("🙈 떠 있는 메뉴 모두 숨기기", "nb-animtest-clear nb-animtest-hideui", () => setAnimTestUiHidden(true)));
  const info = document.createElement("div");
  info.className = "nb-animtest-info";
  info.textContent = `불러온 사람 ${animTestChars.length}명${animTestPose ? ` · 지금 동작 ${animTestPose}` : ""}`;
  if (animTestChars.length) info.append(mk("모두 보내기", "nb-animtest-clear", () => { clearAnimTestChars(); renderAnimTestPanel(view); }));
  p.append(info);
  if (!view) return;
  if (view === "formation") {
    const box = document.createElement("div");
    box.className = "nb-animtest-list";
    ANIM_TEST_FORMATIONS.forEach((f) => {
      const b = mk(f.label, `nb-animtest-item${animTestFormation === f.id ? " active" : ""}`, () => {
        animTestFormation = f.id;
        box.querySelectorAll(".nb-animtest-item").forEach((el) => el.classList.toggle("active", el === b));
        showToast(`진형: ${f.label}`, 1200);
      });
      box.append(b);
    });
    p.append(box);
    return;
  }
  const list = document.createElement("div");
  list.className = "nb-animtest-list";
  list.textContent = "목록 읽는 중…";
  p.append(list);
  loadAnimTestCsv().then(({ people, moves }) => {
    list.textContent = "";
    if (view === "people") {
      people.forEach((person) => list.append(mk(`${person.label}  (${person.glb.replace(/\.glb$/, "")})`, "nb-animtest-item", () => {
        summonAnimTestChar(person);
        setTimeout(() => { if (!animTestPanelEl.hidden) renderAnimTestPanel("people"); }, 1200);
      })));
    } else {
      moves.forEach((m) => {
        const b = mk("", `nb-animtest-item${animTestPose === m.clip ? " active" : ""}`, () => {
          setAnimTestPose(m);
          list.querySelectorAll(".nb-animtest-item").forEach((el) => el.classList.toggle("active", el === b));
        });
        b.innerHTML = `<span class="nb-animtest-no">${m.no}</span> ${m.name} <small>${m.kind}${m.sub ? " · " + m.sub : ""}</small> <code>${m.clip}</code>`;
        list.append(b);
      });
    }
  });
}

function initAnimTestControls() {
  animTestBtnEl = document.getElementById("neighborhood3d-animtest-btn");
  animTestPanelEl = document.getElementById("neighborhood3d-animtest-panel");
  if (!animTestBtnEl || !animTestPanelEl) return;
  animTestBtnEl.addEventListener("click", (ev) => {
    ev.stopPropagation();
    if (animTestUiHidden) { // 메뉴를 숨긴 상태면 🎬은 "다시 보이기" 버튼이다
      setAnimTestUiHidden(false);
      animTestBtnEl.blur();
      return;
    }
    animTestPanelEl.hidden = !animTestPanelEl.hidden;
    animTestBtnEl.classList.toggle("active", !animTestPanelEl.hidden);
    if (!animTestPanelEl.hidden) renderAnimTestPanel(null);
    animTestBtnEl.blur();
  });
  // 패널을 누르는 동안 캐릭터 이동·카메라가 따라 움직이지 않게 한다
  ["pointerdown", "touchstart", "wheel"].forEach((t) => animTestPanelEl.addEventListener(t, (ev) => ev.stopPropagation(), { passive: true }));
}

// 🙈 떠 있는 메뉴 숨기기 — 3D 화면 위 버튼·HUD·방향키·패널을 다 감추고 🎬 하나만 남긴다
let animTestUiHidden = false;
function setAnimTestUiHidden(on) {
  animTestUiHidden = on;
  document.getElementById("neighborhood3d-wrap")?.classList.toggle("nb-ui-hidden", on);
  if (on && animTestPanelEl) animTestPanelEl.hidden = true;
  animTestBtnEl?.classList.toggle("active", false);
  animTestBtnEl?.classList.toggle("nb-ui-restore", on);
  if (animTestBtnEl) animTestBtnEl.title = on ? "메뉴 다시 보이기" : "동작 테스트 (점검용)";
  if (on) showToast("🎬을 누르면 메뉴가 다시 보여요", 1800);
}

function syncAnimTestControls(allowed) {
  if (!allowed && animTestUiHidden) setAnimTestUiHidden(false);
  if (animTestBtnEl) animTestBtnEl.hidden = !allowed;
  if (!allowed && animTestPanelEl && !animTestPanelEl.hidden) {
    animTestPanelEl.hidden = true;
    animTestBtnEl?.classList.remove("active");
  }
}

function syncFlyControls() {
  const allowed = canUseFlyMode();
  syncAnimTestControls(allowed);
  if (flyGroupEl) flyGroupEl.hidden = !allowed;
  if (flyBtnEl) {
    flyBtnEl.classList.toggle("active", flyMode && allowed);
    flyBtnEl.textContent = flyMode && allowed ? "🪽 비행 ON" : "🪽";
    flyBtnEl.setAttribute("aria-pressed", String(!!(flyMode && allowed)));
  }
  if (flyAltEl) flyAltEl.hidden = !(flyMode && allowed);
  syncFlySpeedButtons();
}

function applyFlyCameraRange(on) {
  const normal = normalFogCamForViewDistance(visibleRangeM);
  if (camera) {
    camera.far = on ? Math.max(FLY_CAM_FAR, normal.camFar) : normal.camFar;
    camera.updateProjectionMatrix();
  }
  if (scene?.fog) {
    scene.fog.near = on ? FLY_FOG_NEAR : normal.fogNear;
    scene.fog.far = on ? Math.max(FLY_FOG_FAR, normal.fogFar) : normal.fogFar;
  }
  if (skyMesh) {
    skyMesh.scale.setScalar(on ? 2.4 : normal.skyScale);
  }
  if (!on && camDistance > CAM_DIST_MAX) {
    camDistance = CAM_DIST_MAX;
  }
}

function setFlyMode(on, { silent = false } = {}) {
  const want = !!on;
  if (want) {
    if (!canUseFlyMode()) return false;
    if (flyMode) {
      syncFlyControls();
      return true;
    }
    jumping = false;
    jumpVelY = 0;
    jumpAirTime = 0;
    jumpLaunchSpeed = 0;
    dancing = false;
    flyAscend = false;
    flyDescend = false;
    flyUpBtnEl?.classList.remove("pressed");
    flyDownBtnEl?.classList.remove("pressed");
    preFlyMoveMode = moveMode;
    flyMode = true;
    flyAltitude = FLY_DEFAULT_ALT; // 매 비행 시작 시 땅보다 20m 상공으로
    flyHudTimer = 0;
    moveMode = "run"; // 켜자마자 고속 비행(x10/x20/x30)으로 바로 날아갈 수 있게
    walkBtnEl?.classList.remove("active");
    runBtnEl?.classList.add("active");
    if (character) character.rotation.order = "YXZ";
    hideBusStopInfoPopup();
    applyFlyCameraRange(true);
    syncRunLockState(false);
    syncFlyControls();
    updateHud();
    if (!silent) {
      showBottomToast(`🪽 맵 점검 비행 ON · 뛰기 x${flySpeedMult} · 상공 ${Math.round(FLY_DEFAULT_ALT / WORLD_SCALE)}m (x10/x20/x30 · 🛬 착지)`, 3400);
    }
    return true;
  }
  if (!flyMode) {
    syncFlyControls();
    return false;
  }
  flyMode = false;
  flyAscend = false;
  flyDescend = false;
  flyUpBtnEl?.classList.remove("pressed");
  flyDownBtnEl?.classList.remove("pressed");
  if (character) character.rotation.x = 0;
  if (actions["Running"]) actions["Running"].timeScale = 1;
  if (actions["Swim_Forward"]) actions["Swim_Forward"].timeScale = 1;
  // 하늘에서 지상까지 실제로 내려온다(아래 startFlyDescent) — 떨어지는 동안은 못 움직인다
  if (character && !knockdownState) startFlyDescent();
  const restoreMode = preFlyMoveMode || "walk";
  preFlyMoveMode = null;
  applyFlyCameraRange(false);
  setMoveMode(restoreMode);
  syncRunLockState(false);
  syncFlyControls();
  updateHud();
  if (!silent) showBottomToast("👟 비행 종료 · 착지했어요", 2000);
  return false;
}

// ─── 자동차 충돌 넘어지기 · 일어나기 액션 ──────────────────────────────────
let flyLanding = false; // 비행을 끝내고 착지 동작 중(끝날 때까지 못 움직인다)
// ── 비행 끝내기: 하늘에서 지상까지 떨어져 내려온다 ──
// 두 가지 중 하나가 무작위로 나온다.
//   급강하(dive): Dive_Down_and_Land_1 자세로 빠르게 떨어진다
//   천천히(fall): Fall1 자세로 느리게 내려온다
// 둘 다 땅에 닿는 순간 Dive_Down_and_Land_2 로 착지한다.
let flyDescent = null; // { mode: "dive"|"fall", velY }
function startFlyDescent() {
  const surf = walkSurfaceAt(character.position.x, character.position.z, character.position.y).y;
  if (character.position.y <= surf + 0.05) { // 이미 땅이면 그냥 내려놓는다
    character.position.y = surf;
    return;
  }
  const dive = Math.random() < 0.5;
  const clip = dive ? "Dive_Down_and_Land_1" : "Fall1";
  flyDescent = { mode: dive ? "dive" : "fall", velY: dive ? -0.9 : -0.12 };
  flyLanding = true;
  if (actions[clip]) playAction(clip, { loop: true });
  else if (actions["Dive_Down_and_Land"]) playAction("Dive_Down_and_Land", { loop: true });
  // 혹시 끝 신호를 놓쳐도 영영 멈춰 있지 않게
  setTimeout(() => { if (flyDescent) { flyDescent = null; flyLanding = false; } }, 12000);
}
function finishFlyDescent() {
  flyDescent = null;
  const land = actions["Dive_Down_and_Land_2"] ? "Dive_Down_and_Land_2" : "Dive_Down_and_Land";
  if (!playKnockdownClip(land, { timeScale: 1.1, onFinished: () => { flyLanding = false; } })) flyLanding = false;
  setTimeout(() => { flyLanding = false; }, 4000);
}
function updateFlyDescent(dt) {
  if (!flyDescent || !character) return false;
  const grav = flyDescent.mode === "dive" ? 5.2 : 0.9;   // 월드 단위/초^2
  const maxDown = flyDescent.mode === "dive" ? -5.5 : -0.95;
  flyDescent.velY = Math.max(maxDown, flyDescent.velY - grav * dt);
  character.position.y += flyDescent.velY * dt;
  const surf = walkSurfaceAt(character.position.x, character.position.z, character.position.y);
  if (character.position.y <= surf.y) {
    character.position.y = surf.y;
    finishFlyDescent();
  }
  return true;
}
let knockdownState = null; // null | "falling" | "lying" | "standing"
let knockdownTimer = 0;
let knockdownImmunity = 0;
let knockdownWantStand = false;
let knockdownStandMsg = null; // 일어날 때 띄울 안내문(없으면 자동차 조심 기본 문구)
let knockVelX = 0;
let knockVelZ = 0;

function syncKnockdownButton() {
  if (!walkBtnEl) return;
  if (knockdownState === "falling" || knockdownState === "lying") {
    walkBtnEl.textContent = "🧍 일어나기";
    walkBtnEl.classList.remove("active");
    walkBtnEl.classList.add("standup");
    walkBtnEl.disabled = false;
  } else if (knockdownState === "standing") {
    walkBtnEl.textContent = "🧍 일어나는 중...";
    walkBtnEl.classList.remove("active");
    walkBtnEl.classList.add("standup");
    walkBtnEl.disabled = true;
  } else {
    walkBtnEl.classList.remove("standup");
    walkBtnEl.disabled = false;
    walkBtnEl.textContent = flyMode ? `🚶 걷기 (${flySpeedMult}×)` : "🚶 걷기";
    walkBtnEl.classList.toggle("active", moveMode === "walk");
  }
}

function resetKnockdownState({ playIdle = true } = {}) {
  // 일어나기 전에 다른 이유로 풀리면(비행 시작 등) 오래 띄워 둔 "일어나기를 누르세요" 안내도 거둔다
  if ((knockdownState === "falling" || knockdownState === "lying") && toastEl && /일어나기/.test(toastEl.textContent)) toastEl.hidden = true;
  knockdownState = null;
  knockdownTimer = 0;
  knockdownWantStand = false;
  knockVelX = 0;
  knockVelZ = 0;
  if (character) character.rotation.x = 0;
  syncKnockdownButton();
  syncRunLockState(false);
  if (playIdle && character && mixer) playAction("Idle_02");
}

function playKnockdownClip(name, { timeScale = 1, onFinished } = {}) {
  const next = actions[name];
  if (!next || !mixer) return false;
  if (currentAction && currentAction !== next) currentAction.fadeOut(0.15);
  next.reset().setLoop(THREE.LoopOnce, 1);
  next.clampWhenFinished = true;
  next.timeScale = timeScale;
  next.fadeIn(0.12).play();
  currentAction = next;
  if (onFinished) {
    const onDone = (e) => {
      if (e.action !== next) return;
      mixer.removeEventListener("finished", onDone);
      onFinished();
    };
    mixer.addEventListener("finished", onDone);
  }
  return true;
}

function finishStandUp() {
  if (knockdownState !== "standing") return;
  knockdownImmunity = 3.2; // 일어난 직후 보도로 비킬 수 있게 3.2초 보호
  resetKnockdownState({ playIdle: true });
}

function triggerStandUp() {
  if (!character || !mixer) return;
  if (knockdownState === "falling") {
    knockdownWantStand = true;
    return;
  }
  if (knockdownState !== "lying") return;
  knockdownState = "standing";
  knockdownWantStand = false;
  showToast(knockdownStandMsg || "🚗 항상 도로에서는 자동차를 조심해야해요!", 3500);
  knockdownStandMsg = null;
  knockdownTimer = 0;
  syncKnockdownButton();
  // 일어나기는 Stand_Up3(rise4) — 아직 안 받았으면 예전 Stand_Up1로
  const standClip = () => (actions["Stand_Up3"] ? "Stand_Up3" : actions["Stand_Up1"] ? "Stand_Up1" : null);
  const runStand = () => {
    if (knockdownState !== "standing") return;
    const clip = standClip();
    if (clip) {
      playKnockdownClip(clip, {
        timeScale: clip === "Stand_Up3" ? 1.3 : 1.75,
        onFinished: finishStandUp,
      });
    } else {
      // 모션 로드 실패 시에도 안전하게 복귀
      finishStandUp();
    }
  };
  if (actions["Stand_Up3"]) {
    runStand();
  } else {
    loadAnimLibraryExtra().then((extraClips) => {
      if (mixer && extraClips && extraClips.length) registerClips(mixer, actions, extraClips);
      runStand();
    });
  }
}

function triggerCarKnockdown(car) {
  if (!character || !mixer || knockdownState || flyMode || busFlowState?.phase === "riding") return;
  dancing = false;
  jumping = false;
  jumpVelY = 0;
  jumpAirTime = 0;
  jumpLaunchSpeed = 0;
  clearMovePointer();
  keys.up = keys.down = keys.left = keys.right = false;
  knockdownState = "falling";
  knockdownTimer = 0;
  knockdownWantStand = false;

  // 차 진행 방향 + 옆쪽으로 살짝 밀려나도록 넉백 속도 부여
  const rx = -car.fz, rz = car.fx;
  const sideSign = ((character.position.x - car.x) * rx + (character.position.z - car.z) * rz) >= 0 ? 1 : -1;
  const pushX = car.fx * 0.72 + rx * sideSign * 0.68;
  const pushZ = car.fz * 0.72 + rz * sideSign * 0.68;
  const plen = Math.hypot(pushX, pushZ) || 1;
  const pushSpd = Math.min(2.6, Math.max(1.3, (car.speed || 2) * 0.75));
  knockVelX = (pushX / plen) * pushSpd;
  knockVelZ = (pushZ / plen) * pushSpd;
  character.rotation.y = Math.atan2(-car.fx, -car.fz);

  syncKnockdownButton();
  showToast("💥 자동차에 부딪혀 넘어졌어요! '🧍 일어나기' 버튼을 눌러 일어나세요", 600000); // 일어나기를 누를 때까지 띄워 둔다
  window.onCarHit3D?.(); // 안전 점수 감점(collection.js)
  playTireScreech(0.85);
  playHorn(0.95);
  playTone({ freq: 110, freqEnd: 46, type: "triangle", dur: 0.24, gain: 0.14, attack: 0.005 });

  const runFall = () => {
    if (knockdownState !== "falling") return;
    if (actions["falling_down"]) {
      playKnockdownClip("falling_down", {
        timeScale: 1.15,
        onFinished: () => {
          if (knockdownState !== "falling") return;
          knockdownState = "lying";
          knockdownTimer = 0;
          syncKnockdownButton();
          if (knockdownWantStand) triggerStandUp();
        },
      });
    } else {
      // 클립이 아직 없으면 살짝 눕힌 자세로 대기
      character.rotation.x = -Math.PI * 0.46;
      knockdownState = "lying";
      knockdownTimer = 0;
      syncKnockdownButton();
    }
  };
  if (actions["falling_down"]) {
    runFall();
  } else {
    loadAnimLibraryExtra().then((extraClips) => {
      if (mixer && extraClips && extraClips.length) registerClips(mixer, actions, extraClips);
      runFall();
    });
  }
}

function setMoveMode(mode) {
  if (knockdownState) return;
  if (mode === "run") {
    const reason = runLockReason();
    if (reason) {
      moveMode = "walk";
      walkBtnEl?.classList.add("active");
      runBtnEl?.classList.remove("active");
      syncRunLockState(false);
      showToast(
        reason === "hunger"
          ? "🍚 배가 고파서 뛸 수 없어요! (배고픔 70 이상)"
          : "🔋 기력이 부족해서 뛸 수 없어요!",
        2400
      );
      return;
    }
  }
  moveMode = mode;
  walkBtnEl?.classList.toggle("active", mode === "walk");
  runBtnEl?.classList.toggle("active", mode === "run");
  if (flyMode) updateHud();
}

function getMoveInput() {
  const keyForward = (keys.up ? 1 : 0) - (keys.down ? 1 : 0);
  const keyRight = (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
  const forward = keyForward !== 0 ? keyForward : touchMoveY;
  const right = keyRight !== 0 ? keyRight : touchMoveX;
  const mag = Math.min(1, Math.hypot(forward, right));
  return { forward, right, mag };
}

function triggerJump() {
  if (knockdownState) return;
  if (flyMode) {
    flyAltitude = Math.min(FLY_MAX_ALT, flyAltitude + 1.2);
    updateHud();
    return;
  }
  if (!character || !mixer || dancing || jumping || !actions["Regular_Jump"]) return;
  // 친구를 부축하는 중에는 점프하지 않는다(뛰기·춤추기도 막혀 있다)
  if (fallenFriend?.state === "escort" || fallenFriend?.state === "resting") {
    showToast("🤝 친구를 부축하는 중에는 점프할 수 없어요", 2000);
    return;
  }
  if (busFlowState?.phase === "riding") return; // 버스 안에서는 점프 대신 시점 버튼을 쓴다
  if (currentErrand?.phase === "awaitingDialog") return;
  jumping = true;
  jumpVelY = JUMP_VEL;
  jumpAirTime = 0;
  // 앞방향 등 이동 입력을 누른 채 점프하면 그 방향으로 힘차게 도약해 구조물을 뛰어넘는다
  const { forward, right, mag } = getMoveInput();
  if (mag > 0.05) {
    const fx = -Math.sin(camYaw);
    const fz = -Math.cos(camYaw);
    const rx = Math.cos(camYaw);
    const rz = -Math.sin(camYaw);
    const dx = fx * forward + rx * right;
    const dz = fz * forward + rz * right;
    const len = Math.hypot(dx, dz) || 1;
    jumpLaunchDirX = dx / len;
    jumpLaunchDirZ = dz / len;
    jumpLaunchSpeed = (moveMode === "run" ? RUN_SPEED : WALK_SPEED) * Math.max(0.75, mag) * JUMP_FORWARD_BOOST;
    character.rotation.y = Math.atan2(jumpLaunchDirX, jumpLaunchDirZ);
  } else {
    jumpLaunchDirX = 0;
    jumpLaunchDirZ = 0;
    jumpLaunchSpeed = 0;
  }
  const jumpAct = actions["Regular_Jump"];
  if (currentAction && currentAction !== jumpAct) currentAction.fadeOut(0.1);
  jumpAct.reset().setLoop(THREE.LoopOnce, 1);
  jumpAct.clampWhenFinished = true;
  jumpAct.timeScale = 1.65;
  jumpAct.time = 0.22; // 앞쪽 웅크리기 구간을 살짝 건너뛰어 바로 뛰어오르게
  jumpAct.fadeIn(0.08).play();
  currentAction = jumpAct;
}

function pickRandomDance() {
  const pool = DANCE_POOL.filter((name) => actions[name]);
  if (!pool.length) return null;
  return pool[Math.floor(Math.random() * pool.length)];
}

function pickRandomMomDance() {
  const pool = MOM_DANCE_POOL.filter((name) => momActions[name]);
  if (!pool.length) return null;
  return pool[Math.floor(Math.random() * pool.length)];
}

// 엄마가 옆에 있으면 같이 춤춘다 — 이로이가 고른 춤을 엄마도 갖고 있으면 같은 춤을, 없으면 엄마는
// 자기 춤 목록에서 따로 무작위로 고른다.
function triggerMomDance(childDanceName) {
  if (!mom || !momMixer) return;
  const name = momActions[childDanceName] ? childDanceName : pickRandomMomDance();
  if (!name) return;
  const action = momActions[name];
  const idle = momActions["Idle_02"];
  momMixer.stopAllAction();
  action.reset().setLoop(THREE.LoopOnce, 1);
  action.clampWhenFinished = !idle;
  action.play();
  if (idle) {
    const onFinished = (e) => {
      if (e.action !== action) return;
      momMixer.removeEventListener("finished", onFinished);
      idle.reset().setLoop(THREE.LoopRepeat, Infinity).play();
    };
    momMixer.addEventListener("finished", onFinished);
  }
}

function startRandomDance() {
  const name = pickRandomDance();
  if (!name) return;
  dancing = true;
  triggerMomDance(name);
  playAction(name, {
    loop: false,
    onFinished: () => {
      dancing = false;
      playAction("Idle_02");
    },
  });
}

function onDanceClick() {
  if (!character || !mixer || dancing || jumping || flyMode || knockdownState) return;
  // 친구를 부축하는 중에는 춤추지 않는다
  if (fallenFriend?.state === "escort" || fallenFriend?.state === "resting") {
    showToast("🤝 친구를 부축하는 중에는 춤출 수 없어요", 2000);
    return;
  }
  if (busFlowState?.phase === "riding") return;
  if (danceLoaded) {
    startRandomDance();
    return;
  }
  danceBtnEl.disabled = true;
  loadAnimLibraryExtra().then(
    (extraClips) => {
      if (extraClips && extraClips.length) registerClips(mixer, actions, extraClips);
      danceLoaded = true;
      danceBtnEl.disabled = false;
      if (!knockdownState) startRandomDance();
    },
    (err) => {
      console.warn("춤 동작을 못 불러왔다", err);
      danceBtnEl.disabled = false;
    }
  );
}

// "엄마 부르기"를 누르면 이로이 옆(바라보는 방향 기준 오른쪽, 지형 단차가 크면 반대편·앞뒤로
// 자동 보정)에 엄마를 세운다. 모델은 처음 누를 때만 불러오고, 그다음부터는 부를 때마다
// 이로이 옆자리로 다시 옮겨 세운다.
function placeMomBesideCharacter() {
  if (!mom || !character) return;
  const cx = character.position.x;
  const cz = character.position.z;
  const baseY = groundHeightAt(cx, cz);
  const rotY = character.rotation.y;
  const rightX = Math.cos(rotY);
  const rightZ = -Math.sin(rotY);
  const fwdX = Math.sin(rotY);
  const fwdZ = Math.cos(rotY);
  const dist = 0.55;
  const candidates = [
    [cx + rightX * dist, cz + rightZ * dist],
    [cx - rightX * dist, cz - rightZ * dist],
    [cx + fwdX * dist, cz + fwdZ * dist],
    [cx - fwdX * dist, cz - fwdZ * dist],
  ];
  let chosen = candidates[0];
  let chosenY = groundHeightAt(chosen[0], chosen[1]);
  for (const [mx, mz] of candidates) {
    const my = groundHeightAt(mx, mz);
    if (Math.abs(my - baseY) <= TERRAIN_STEP_MAX) {
      chosen = [mx, mz];
      chosenY = my;
      break;
    }
  }
  mom.position.set(chosen[0], chosenY, chosen[1]);
  mom.rotation.y = rotY;
  mom.visible = true;
}

// 부르면 손 흔드는 동작(Wave_for_Help_4)을 한 번 하고, 끝나면 Idle_02로 자연스럽게 선다
function playMomGreeting() {
  if (!momMixer) return;
  const greet = momActions["Wave_for_Help_4"];
  const idle = momActions["Idle_02"];
  momMixer.stopAllAction();
  if (!greet) {
    idle?.reset().setLoop(THREE.LoopRepeat, Infinity).play();
    return;
  }
  greet.reset().setLoop(THREE.LoopOnce, 1);
  greet.clampWhenFinished = !idle;
  greet.play();
  if (idle) {
    const onFinished = (e) => {
      if (e.action !== greet) return;
      momMixer.removeEventListener("finished", onFinished);
      idle.reset().setLoop(THREE.LoopRepeat, Infinity).play();
    };
    momMixer.addEventListener("finished", onFinished);
  }
}

// 엄마 모델이 아직 없으면 불러오고(이미 있으면 바로), 끝나면 onReady를 호출한다 —
// "엄마 부르기" 버튼과 심부름 자동 등장이 같은 로딩 로직을 쓴다
function ensureMomLoaded(onReady) {
  if (mom) {
    onReady();
    return;
  }
  if (momLoading) {
    momPendingCallback = onReady;
    showToast("엄마를 부르는 중… 👩", 2500);
    return;
  }
  momLoading = true;
  momPendingCallback = onReady;
  if (momBtnEl) {
    momBtnEl.disabled = true;
    momBtnEl.textContent = "👩 부르는 중…";
  }
  showToast("엄마를 부르는 중… 👩", 4000);
  // 엄마 모델에는 동작이 없다 — 로이와 뼈대가 같아서 공용 동작 묶음을 그대로 재생한다.
  // (그래서 로이와 같은 춤을 "같은 포즈"로 출 수 있다. 같은 클립이니까.)
  Promise.all([
    gltfLoader.loadAsync(`models/char_mom.glb?v=${CHAR_ASSET_VERSION}`),
    loadAnimLibrary(),
    loadAnimLibraryExtra(), // rise2~5를 합친 추가 동작 — 엄마도 로이와 같은 춤을 출 수 있어야 한다
  ]).then(
    ([gltf, libClips, extraClips]) => {
      mom = gltf.scene;
      mom.scale.setScalar(CHAR_SCALE);
      mom.traverse((o) => {
        if (o.isMesh) o.castShadow = true;
      });
      scene.add(mom);
      momMixer = new THREE.AnimationMixer(mom);
      registerClips(momMixer, momActions, [...(gltf.animations || []), ...libClips, ...extraClips]);
      momLoading = false;
      if (momBtnEl) {
        momBtnEl.disabled = false;
        momBtnEl.textContent = "👩 엄마 부르기";
      }
      const cb = momPendingCallback;
      momPendingCallback = null;
      if (cb) cb();
    },
    (err) => {
      console.warn("엄마 모델을 못 불러왔다", err);
      momLoading = false;
      momPendingCallback = null;
      if (momBtnEl) {
        momBtnEl.disabled = false;
        momBtnEl.textContent = "👩 엄마 부르기";
      }
      showToast("엄마를 불러오지 못했어요. 다시 눌러 주세요!", 2500);
    }
  );
}

function onMomClick() {
  ensureMomLoaded(() => {
    placeMomBesideCharacter();
    playMomGreeting();
    showToast("엄마가 달려왔어! 👩");
  });
}

// 심부름을 마치고 집으로 돌아올 때, 엄마가 집 앞에 미리 나와서 손을 흔들며 기다리고 있다
function spawnErrandMom() {
  ensureMomLoaded(() => {
    mom.position.set(2 * WORLD_SCALE, groundHeightAt(2 * WORLD_SCALE, 3), 3);
    mom.rotation.y = Math.PI;
    mom.visible = true;
    const greet = momActions["Wave_for_Help_4"];
    if (greet) {
      momMixer.stopAllAction();
      greet.reset().setLoop(THREE.LoopRepeat, Infinity).play();
    }
  });
}

// 아파트 울타리(FENCES)는 평소엔 가로막는 담으로 막아서고, 점프해서 발이 떠 있는 동안에만 훌쩍 넘어갈 수 있다
// (JUMP_VEL이 애초에 울타리 높이를 넘도록 맞춰져 있다 — JUMP_VEL 주석 참고).
const FENCE_COLLIDE_R = 0.3 * WORLD_SCALE; // 일반 울타리 선에서 이 거리 안쪽이면 못 지나간다
const FORTRESS_COLLIDE_R = 0.78 * WORLD_SCALE; // 한양도성 성곽 체성 반두께
const FENCE_COLLIDERS = FENCES.filter((f) => f.a && f.b).map((f) => {
  const fortress = !!FENCE_TYPES[f.type]?.isFortress;
  return {
    x1: f.a[0] * WORLD_SCALE, z1: f.a[1] * WORLD_SCALE, x2: f.b[0] * WORLD_SCALE, z2: f.b[1] * WORLD_SCALE,
    r: fortress ? FORTRESS_COLLIDE_R : FENCE_COLLIDE_R,
    fortress,
  };
});
function blockedByFence(x, z, onlyFortress = false) {
  for (const f of FENCE_COLLIDERS) {
    if (onlyFortress && !f.fortress) continue;
    if (distToSegment(x, z, f.x1, f.z1, f.x2, f.z2) < f.r) return true;
  }
  return false;
}
// 두 선분이 실제로 교차하는지 — 울타리를 "건너뛰어" 통과하는 것을 잡는 데 쓴다
function segmentsCross(ax, az, bx, bz, cx, cz, dx, dz) {
  const d1x = bx - ax, d1z = bz - az, d2x = dx - cx, d2z = dz - cz;
  const den = d1x * d2z - d1z * d2x;
  if (Math.abs(den) < 1e-12) return false; // 나란하면 교차로 보지 않는다(옆을 스치는 건 거리 판정이 맡는다)
  const s = ((cx - ax) * d2z - (cz - az) * d2x) / den;
  const t = ((cx - ax) * d1z - (cz - az) * d1x) / den;
  return s >= 0 && s <= 1 && t >= 0 && t <= 1;
}
// 한 프레임에 움직이는 거리(뛰면 0.125 월드)가 울타리 띠 두께(0.09)보다 커서, 도착 지점만 보면
// 울타리를 그냥 지나쳐 버렸다. 그래서 "이번 프레임에 지나간 선분"이 울타리를 가로질렀는지도 본다.
// (프레임이 느린 폰에서는 걸을 때도 그렇게 통과됐다.)
function fenceHitMoving(curX, curZ, x, z, onlyFortress = false) {
  if (blockedByFence(x, z, onlyFortress)) return true;
  if (curX === x && curZ === z) return false;
  for (const f of FENCE_COLLIDERS) {
    if (onlyFortress && !f.fortress) continue;
    if (segmentsCross(curX, curZ, x, z, f.x1, f.z1, f.x2, f.z2)) return true;
  }
  return false;
}
// ── 걷기 충돌(건물·담·난간 + 차) ──
// ── GLB 윗면 밟기(경복궁 월대·기단·계단, 성벽 위) ──
// 모델 안의 "누운 면"을 밟을 수 있는 바닥으로 색인해 둔다. 지형(getTerrainY)과 물은 뺀다 —
// 지형 단차는 TERRAIN_STEP_MAX 규칙이, 물은 수영이 맡는다.
let glbSurface = null;
function initGlbSurface() {
  if (glbSurface || !scene) return;
  glbSurface = createGlbSurface({
    scene,
    worldScale: WORLD_SCALE,
    isExcluded: (o) => {
      if (waterMeshes.includes(o)) return true;
      for (let q = o; q; q = q.parent) if (q === glbTerrain) return true;
      return false;
    },
  });
}
// 벽을 어느 바닥 기준으로 자를지 walk_collision.js에 알려 준다.
// (계단 챌면은 아래 디딤판 기준이라 안 잘리고, 월대 위 난간은 월대 기준이라 제대로 잘린다)
function glbSurfaceBelow(x, z, y) {
  if (!glbSurface) initGlbSurface();
  return glbSurface ? glbSurface.topBelow(x, z, y) : null;
}
let walkCollision = null;
function initWalkCollision() {
  if (walkCollision || !scene) return;
  initGlbSurface();
  walkCollision = createWalkCollision({
    scene,
    worldScale: WORLD_SCALE,
    groundHeightAt: (x, z) => groundHeightAt(x, z),
    surfaceBelow: glbSurfaceBelow,
    // 지형(산·언덕 경사면)과 물은 벽이 아니다 — 지형 단차는 TERRAIN_STEP_MAX 규칙이 맡는다
    isExcluded: (o) => {
      if (waterMeshes.includes(o)) return true;
      for (let q = o; q; q = q.parent) if (q === glbTerrain) return true;
      return false;
    },
  });
}
// 차(승용차·택배차·버스)의 바닥 사각형 — 로이 몸 반지름만큼 넓혀서 본다
const WALK_BODY_R = 0.18 * WORLD_SCALE;
function blockedByVehicle(x, z, footRaw) {
  for (const car of cars) {
    if (!car.active || car.type === "moto") continue;
    if (car.type === "bus" && busFlowState?.phase === "riding" && busFlowState.car === car) continue;
    const vehH = car.type === "bus" ? 3.2 : car.type === "truck" ? 2.6 : 1.5; // 실제 m — 점프로 그보다 높이 뜨면 넘는다
    if (footRaw > vehH) continue;
    const dx = x - car.x, dz = z - car.z;
    const along = dx * car.fx + dz * car.fz;
    const side = dx * car.fz - dz * car.fx;
    if (Math.abs(along) < car.len * 0.5 + WALK_BODY_R && Math.abs(side) < car.wid * 0.5 + WALK_BODY_R) return true;
  }
  return false;
}
// 발이 "지금 밟고 선 바닥"에서 몇 m 떠 있나 — 프레임마다 한 번만 잰다.
// (월대·기단·계단 디딤판 위에 서 있으면 0이라, 바로 앞 챌면에 걸리지 않는다)
let royFootRaw = 0;
function updateRoyFootHeight() {
  if (!character) { royFootRaw = 0; return; }
  const standY = walkSurfaceAt(character.position.x, character.position.z, character.position.y).y;
  royFootRaw = Math.max(0, (character.position.y - standY) / WORLD_SCALE);
}
// 턱 높이를 세 단계로 나눈다. 계단처럼 생긴 모델을 알아보는 게 아니라 "얼마나 높냐"로만
// 판단하기 때문에, 생김새가 제각각인 경복궁 기단·연석·월대 디딤판에도 그대로 통한다.
//   ~ 무릎(0.45m)  : 걸음을 멈추지 않고 그냥 올라선다
//   ~ 허리(0.95m)  : Climb_Stairs 동작으로 천천히 기어오른다(속도도 같이 늦춘다)
//   그 위          : 막힌다 — 점프로만 올라간다
const STEP_WALK_UP = 0.45 * WORLD_SCALE;  // 무릎
const STEP_CLIMB_UP = 0.95 * WORLD_SCALE; // 허리
const STAIR_CLIMB_SPEED = WALK_SPEED * 0.45; // 기어오를 때 속도(실제 m/s)
let royStairClimb = false;   // 지금 허리 높이 턱을 기어오르는 중인가
function walkBlockedAt(x, z) {
  if (blockedByVehicle(x, z, royFootRaw)) return true;
  if (!walkCollision) initWalkCollision();
  // 점프 중에는 발이 이미 떠 있으니 턱 보정을 더하지 않는다(발 높이로만 판단)
  const stepUp = jumping ? 0 : STEP_CLIMB_UP;
  return !!walkCollision && walkCollision.blocked(x, z, royFootRaw, character?.position.y ?? null, stepUp);
}

// ── 🛠 운영자모드: 벽 타고 오르내리기 ───────────────────────────────
// 켜 두면 GLB 벽에 막혔을 때 climbing_up_wall 로 기어오르고, 높은 데서 내려올 때는
// climbing_down_wall 로 타고 내려간다. 순발력이 낮으면 올라가다 미끄러져 떨어진다.
let adminMode = false;
const CLIMB_MAX_RAW = 8;        // 이보다 높은 벽은 못 탄다(실제 m)
const CLIMB_UP_SPEED = 1.1;     // 올라가는 속도(실제 m/s)
const CLIMB_DOWN_SPEED = 1.7;
const CLIMB_AGILITY_SAFE = 20;  // 순발력이 이 값을 넘으면 안 미끄러진다
const CLIMB_FAIL_CHANCE = 0.7;  // 순발력이 낮을 때 미끄러질 확률
let royClimb = null; // { mode:"up"|"down"|"slip", y0, y1, destX, destZ, failY, velY }
function royAgility() {
  const v = Number(window.getRoyAgility?.());
  return Number.isFinite(v) ? v : 10;
}
// 앞쪽에 탈 수 있는 벽이 있나 — 벽 너머 윗면을 찾아 돌려준다
function wallTopAhead(dirX, dirZ) {
  if (!glbSurface || !character) return null;
  const foot = character.position.y;
  for (let d = 0.35; d <= 1.3; d += 0.3) {
    const x = character.position.x + dirX * d * WORLD_SCALE;
    const z = character.position.z + dirZ * d * WORLD_SCALE;
    const top = glbSurface.topAt(x, z, foot + CLIMB_MAX_RAW * WORLD_SCALE, 0);
    if (top !== null && top > foot + STEP_CLIMB_UP && top <= foot + CLIMB_MAX_RAW * WORLD_SCALE) {
      return { y: top, x: character.position.x + dirX * (d + 0.5) * WORLD_SCALE, z: character.position.z + dirZ * (d + 0.5) * WORLD_SCALE };
    }
  }
  return null;
}
function startWallClimbUp(dirX, dirZ) {
  const t = wallTopAhead(dirX, dirZ);
  if (!t) return false;
  const y0 = character.position.y;
  const weak = royAgility() <= CLIMB_AGILITY_SAFE && Math.random() < CLIMB_FAIL_CHANCE;
  royClimb = {
    mode: "up", y0, y1: t.y, destX: t.x, destZ: t.z,
    // 미끄러질 사람은 중간 어디쯤에서 손을 놓친다
    failY: weak ? y0 + (t.y - y0) * (0.35 + Math.random() * 0.4) : null,
    velY: 0,
  };
  character.rotation.y = Math.atan2(dirX, dirZ);
  if (actions["climbing_up_wall"]) playAction("climbing_up_wall");
  return true;
}
function startWallClimbDown(destY, destX, destZ) {
  royClimb = { mode: "down", y0: character.position.y, y1: destY, destX, destZ, failY: null, velY: 0 };
  if (actions["climbing_down_wall"]) playAction("climbing_down_wall");
  return true;
}
function startClimbSlip() {
  royClimb = { mode: "slip", velY: 0 };
  if (actions["Climb_Attempt_and_Fall"]) playAction("Climb_Attempt_and_Fall", { loop: false });
}
function finishClimbFall() {
  royClimb = null;
  // 차에 치였을 때와 같은 "누워 있다가 일어나기" 흐름을 그대로 쓴다
  knockdownState = "lying";
  knockdownTimer = 0;
  knockdownWantStand = false;
  knockVelX = 0;
  knockVelZ = 0;
  knockdownStandMsg = "⚡ 순발력이 낮아서 올라가던 도중 떨어졌어요. 순발력을 키우기 위해서 더 운동을 해야해요.";
  if (actions["Climb_Attempt_and_Fall_2"]) playKnockdownClip("Climb_Attempt_and_Fall_2", { timeScale: 1 });
  syncKnockdownButton();
  showToast("⚡ 순발력이 낮아서 올라가던 도중 떨어졌어요! '🧍 일어나기' 버튼을 눌러 일어나세요", 600000);
}
function updateWallClimb(dt) {
  if (!royClimb || !character) return false;
  if (royClimb.mode === "slip") {
    royClimb.velY -= 9.0 * dt;                       // 손을 놓쳐 떨어진다
    character.position.y += royClimb.velY * dt;
    const g = walkSurfaceAt(character.position.x, character.position.z, character.position.y).y;
    if (character.position.y <= g) { character.position.y = g; finishClimbFall(); }
    return true;
  }
  const up = royClimb.mode === "up";
  const spd = (up ? CLIMB_UP_SPEED : CLIMB_DOWN_SPEED) * WORLD_SCALE;
  character.position.y += (up ? spd : -spd) * dt;
  if (up && royClimb.failY !== null && character.position.y >= royClimb.failY) { startClimbSlip(); return true; }
  const done = up ? character.position.y >= royClimb.y1 : character.position.y <= royClimb.y1;
  if (done) {
    character.position.y = royClimb.y1;
    if (royClimb.destX !== undefined) { character.position.x = royClimb.destX; character.position.z = royClimb.destZ; }
    royClimb = null;
  }
  return true;
}

// 방향키·WASD·화면 왼쪽 절반 터치 조이스틱은 모두 "지금 카메라가 보는 방향(camYaw)"을 기준으로 움직인다.
const TERRAIN_STEP_MAX = 1.0 * WORLD_SCALE; // 한 걸음에 오르내릴 수 있는 땅 높이 차(raw 1m) — 경사로는 되고 옹벽은 안 된다
const GROUND_FOLLOW_MAX_RATE = 2.0; // 초당 따라갈 수 있는 최대 높이 변화(world 단위) — 정상 경사로보다 훨씬 빨라서 안 느려지고, 끊긴 타일의 순간 단차만 눌러 걸러진다
let was3DMovementPaused = false;
function updateMovement(dt) {
  characterMoving = false;
  if (knockdownImmunity > 0) knockdownImmunity = Math.max(0, knockdownImmunity - dt);
  if (!character || dancing) return;
  if (flyDescent) { updateFlyDescent(dt); return; } // 하늘에서 떨어지는 중
  if (royClimb) { updateWallClimb(dt); return; }    // 벽을 타는 중
  updateRoyFootHeight();
  if (flyLanding) return;
  if (knockdownState) {
    knockdownTimer += dt;
    if (knockdownState === "falling") {
      const spd = Math.hypot(knockVelX, knockVelZ);
      if (spd > 0.04) {
        const curX = character.position.x, curZ = character.position.z;
        let nx = Math.max(WALK_MIN_X + 1, Math.min(WALK_MAX_X - 1, curX + knockVelX * dt));
        let nz = Math.max(WALK_MIN_Z + 1, Math.min(WALK_MAX_Z - 1, curZ + knockVelZ * dt));
        if (!fenceHitMoving(curX, curZ, nx, nz)) { // 차에 밀려서도 울타리를 뚫고 나가지 않게
          character.position.x = nx;
          character.position.z = nz;
        }
        const damp = Math.exp(-5.8 * dt);
        knockVelX *= damp;
        knockVelZ *= damp;
      }
      if (knockdownTimer > 2.3) {
        knockdownState = "lying";
        knockdownTimer = 0;
        syncKnockdownButton();
        if (knockdownWantStand) triggerStandUp();
      }
    } else if (knockdownState === "standing" && knockdownTimer > 5.2) {
      finishStandUp();
    }
    character.position.y = groundHeightAt(character.position.x, character.position.z, character.position.y);
    return;
  }
  const pausedNow = currentErrand?.phase === "awaitingDialog" || is3DWorldPaused();
  if (pausedNow) {
    if (!was3DMovementPaused) {
      was3DMovementPaused = true;
      clearMovePointer();
      keys.up = keys.down = keys.left = keys.right = false;
      flyAscend = false;
      flyDescend = false;
      flyUpBtnEl?.classList.remove("pressed");
      flyDownBtnEl?.classList.remove("pressed");
    }
    if (!jumping && busFlowState?.phase !== "riding") playAction("Idle_02");
    return;
  }
  was3DMovementPaused = false;
  if (busFlowState?.phase === "riding") return; // 버스에 타고 있는 동안은 멈춰 선다(버스 위치를 그대로 따라간다) — 기다리는 중엔 자유롭게 움직일 수 있다
  const { forward: inputForward, right: inputRight, mag: inputMag } = getMoveInput();
  const moving = inputMag > 0.05;
  if (flyMode) {
    characterMoving = moving;
    if (moving) {
      const fx = -Math.sin(camYaw);
      const fz = -Math.cos(camYaw);
      const rx = Math.cos(camYaw);
      const rz = -Math.sin(camYaw);
      const dx = fx * inputForward + rx * inputRight;
      const dz = fz * inputForward + rz * inputRight;
      const len = Math.hypot(dx, dz) || 1;
      const dirX = dx / len;
      const dirZ = dz / len;
      const flySpeed = (moveMode === "run" ? RUN_SPEED : WALK_SPEED) * flySpeedMult * inputMag;
      let nx = character.position.x + dirX * flySpeed * dt;
      let nz = character.position.z + dirZ * flySpeed * dt;
      nx = Math.max(WALK_MIN_X + 1, Math.min(WALK_MAX_X - 1, nx));
      nz = Math.max(WALK_MIN_Z + 1, Math.min(WALK_MAX_Z - 1, nz));
      character.position.x = nx;
      character.position.z = nz;
      character.rotation.y = Math.atan2(dirX, dirZ);
    }
    const vertDir = (flyAscend ? 1 : 0) - (flyDescend ? 1 : 0);
    if (vertDir !== 0) {
      flyAltitude = Math.max(FLY_MIN_ALT, Math.min(FLY_MAX_ALT, flyAltitude + vertDir * FLY_VERT_SPEED * dt));
    }
    const targetFlyY = groundHeightAt(character.position.x, character.position.z) + flyAltitude;
    const hoverBob = moving ? 0 : Math.sin((clock?.elapsedTime || 0) * 3.8) * 0.035;
    character.position.y += (targetFlyY + hoverBob - character.position.y) * Math.min(1, dt * 18);
    // 날 때는 헤엄치듯: 움직이면 Swim_Forward, 떠 있으면 Swim_Idle (동작 자체가 몸을 눕혀서 따로 기울이지 않는다)
    const flyMoveClip = actions["Swim_Forward"] ? "Swim_Forward" : "Running";
    const flyIdleClip = actions["Swim_Idle"] ? "Swim_Idle" : "Idle_02";
    const targetPitch = moving && flyMoveClip === "Running" ? (moveMode === "run" ? 0.42 : 0.22) : 0;
    character.rotation.x += (targetPitch - character.rotation.x) * Math.min(1, dt * 10);
    if (moving) {
      playAction(flyMoveClip);
      if (actions[flyMoveClip]) actions[flyMoveClip].timeScale = moveMode === "run" ? 1.5 : 1.0;
    } else {
      playAction(flyIdleClip);
    }
    flyHudTimer += dt;
    if (flyHudTimer >= 0.2) {
      flyHudTimer = 0;
      updateHud();
    }
    return;
  }
  characterMoving = moving || (jumping && jumpLaunchSpeed > 0);
  let moveDirX = 0;
  let moveDirZ = 0;
  let moveSpeed = 0;
  if (moving) {
    const fx = -Math.sin(camYaw);
    const fz = -Math.cos(camYaw);
    const rx = Math.cos(camYaw);
    const rz = -Math.sin(camYaw);
    const dx = fx * inputForward + rx * inputRight;
    const dz = fz * inputForward + rz * inputRight;
    const len = Math.hypot(dx, dz) || 1;
    moveDirX = dx / len;
    moveDirZ = dz / len;
    moveSpeed = (moveMode === "run" ? RUN_SPEED * royMoveBonus.run : WALK_SPEED * royMoveBonus.walk) * inputMag * (jumping ? JUMP_FORWARD_BOOST : 1);
    if (royInWater && !jumping) moveSpeed *= moveMode === "run" ? 0.55 : 0.7; // 물속은 느리다
    // 아픈 친구를 부축하는 중엔 둘이 바짝 붙어 아주 천천히 걷는다(뛰지도 못한다)
    if (fallenFriend?.state === "escort" && !jumping) moveSpeed = Math.min(moveSpeed, WALK_SPEED * FALLEN_ESCORT_SPEED);
    if (jumping) {
      jumpLaunchDirX = moveDirX;
      jumpLaunchDirZ = moveDirZ;
      jumpLaunchSpeed = moveSpeed;
    }
  } else if (jumping && jumpLaunchSpeed > 0) {
    moveDirX = jumpLaunchDirX;
    moveDirZ = jumpLaunchDirZ;
    moveSpeed = jumpLaunchSpeed;
  }
  // 바로 앞 바닥이 지금보다 얼마나 높은지 — 무릎보다 높으면 기어오르기(느리게 + Climb_Stairs)
  royStairClimb = false;
  if (moveSpeed > 0 && !jumping && character) {
    const aheadX = character.position.x + moveDirX * 0.55 * WORLD_SCALE;
    const aheadZ = character.position.z + moveDirZ * 0.55 * WORLD_SCALE;
    const here = walkSurfaceAt(character.position.x, character.position.z, character.position.y).y;
    const ahead = walkSurfaceAt(aheadX, aheadZ, character.position.y).y;
    const rise = ahead - here;
    if (rise > STEP_WALK_UP) {
      royStairClimb = true;
      moveSpeed = Math.min(moveSpeed, STAIR_CLIMB_SPEED);
    } else if (rise > 0.08 * WORLD_SCALE) {
      // 낮은 계단이라도 뛰어 오르면 몸이 바닥을 따라가지 못해 모델에 파묻힌다 — 걷는 속도로 늦춘다
      moveSpeed = Math.min(moveSpeed, WALK_SPEED * royMoveBonus.walk);
    }
  }
  if (moveSpeed > 0) {
    const curX = character.position.x;
    const curZ = character.position.z;
    // 건물을 막는 벽으로 쓰지 않아서, 건물 자리든 어디든 그냥 뚫고 지나다닐 수 있다.
    let nx = curX + moveDirX * moveSpeed * dt;
    let nz = curZ + moveDirZ * moveSpeed * dt;
    nx = Math.max(WALK_MIN_X + 1, Math.min(WALK_MAX_X - 1, nx));
    nz = Math.max(WALK_MIN_Z + 1, Math.min(WALK_MAX_Z - 1, nz));
    // 평소 걸을 때는 옹벽(높이 차 > 1m)을 못 넘지만, 점프해서 발이 공중에 떠 있는 동안에는
    // 현재 발 높이(character.position.y + TERRAIN_STEP_MAX) 이하의 구조물·옹벽 턱을 훌쩍 넘어갈 수 있다.
    // 금호파크힐스 단지 내부(각 동 1층 출입구 앞 바닥·커뮤니티 3층 데크·단지 도로) 사이를 이동할 때는
    // 별도 계단 없이도 1층/3층 바닥 위로 자유롭게 올라서고 내려올 수 있게 단차 차단을 푼다.
    if (terrainZones.length || glbTerrain) {
      const refY = royInWater ? (swimSurfaceAt(curX, curZ) ?? character.position.y) : character.position.y; // 다리 위/밑 중 지금 발 높이에 가까운 바닥을 쓴다
      const t0 = walkSurfaceAt(curX, curZ, refY).y;
      const curInParkHills = parkHillsWalkHeightAt(curX, curZ) !== null;
      // 물로는 언제든 내려갈 수 있다(물에 뛰어들기). 물 밖으로는 턱이 낮은 곳(계단·경사 물가)으로만 올라온다.
      const ok = jumping
        ? (x, z) => walkSurfaceAt(x, z, refY).y <= character.position.y + TERRAIN_STEP_MAX
        : (x, z) => {
          const t = walkSurfaceAt(x, z, refY);
          return (curInParkHills || parkHillsWalkHeightAt(x, z) !== null) || Math.abs(t.y - t0) <= TERRAIN_STEP_MAX || (t.water && t.y < t0);
        };
      if (!ok(nx, nz)) {
        // 운영자모드: 아래로 뚝 떨어지는 턱이면 벽을 타고 내려간다
        if (adminMode && !jumping) {
          const tDown = walkSurfaceAt(nx, nz, refY);
          if (!tDown.water && tDown.y < t0 - TERRAIN_STEP_MAX && t0 - tDown.y <= CLIMB_MAX_RAW * WORLD_SCALE) {
            startWallClimbDown(tDown.y, nx, nz);
            return;
          }
        }
        if (ok(nx, curZ)) nz = curZ;
        else if (ok(curX, nz)) nx = curX;
        else { nx = curX; nz = curZ; }
      }
    }
    // 일반 울타리는 점프로 넘을 수 있지만, 한양도성 성곽은 점프 중에도 가로막는다.
    // 도착 지점뿐 아니라 이번 프레임에 지나간 선분까지 본다(안 그러면 뛸 때 그냥 통과했다).
    if (FENCE_COLLIDERS.length) {
      const fh = (x, z) => fenceHitMoving(curX, curZ, x, z, jumping);
      if (fh(nx, nz)) {
        if (!fh(nx, curZ)) nz = curZ;
        else if (!fh(curX, nz)) nx = curX;
        else { nx = curX; nz = curZ; }
      }
    }
    // 건물 벽·기둥·담·난간(실제 모델 모양)과 차는 벽처럼 막는다 — 담·울타리는 점프로 넘을 수 있다
    if (nx !== curX || nz !== curZ) {
      const hit = (x, z) => walkBlockedAt(x, z);
      // 이미 막힌 자리에 서 있으면(처음 놓인 곳·차가 다가온 경우) 빠져나가는 건 막지 않는다
      if (!hit(curX, curZ) && hit(nx, nz)) {
        const bothBlocked = (nx === curX || hit(nx, curZ)) && (nz === curZ || hit(curX, nz));
        // 운영자모드: 정면이 완전히 막혔고 탈 수 있는 벽이면 기어오른다
        if (adminMode && bothBlocked && !jumping && startWallClimbUp(moveDirX, moveDirZ)) return;
        if (nx !== curX && !hit(nx, curZ)) nz = curZ;
        else if (nz !== curZ && !hit(curX, nz)) nx = curX;
        else { nx = curX; nz = curZ; }
      }
    }
    character.position.x = nx;
    character.position.z = nz;
    character.rotation.y = Math.atan2(moveDirX, moveDirZ);
  }
  // 점프 중에는 포물선 물리(속도·중력)로 높이가 바뀌고, 바닥에 닿는 순간 착지한다.
  // 평상시에는 서 있는 자리의 지면 높이를 부드럽게 따라간다.
  const surf = walkSurfaceAt(character.position.x, character.position.z, royInWater ? null : character.position.y);
  // 물속이면 몸이 수면에 잠기게 — 엎드려 헤엄칠 땐 얕게, 제자리 헤엄(서 있는 자세)일 땐 목까지
  const sinkLocal = moving ? 0.42 : 0.9;
  const targetGroundY = surf.water ? surf.y - sinkLocal * (character.scale?.y || 1) : surf.y;
  if (!jumping) royWaterChanged(surf.water);
  if (jumping) {
    jumpAirTime += dt;
    jumpVelY -= JUMP_GRAVITY * dt;
    character.position.y += jumpVelY * dt;
    if ((jumpVelY <= 0 && character.position.y <= targetGroundY) || jumpAirTime > 4.0) {
      character.position.y = targetGroundY;
      jumpVelY = 0;
      jumpAirTime = 0;
      jumpLaunchSpeed = 0;
      jumping = false;
      royWaterChanged(surf.water);
    } else {
      return;
    }
  } else {
    // 금파힐 동 앞처럼 바닥 타일이 이가 어긋나거나 끊긴 자리를 지날 때 높이가 순간 "뚝" 튀지
    // 않게, 한 프레임에 따라갈 수 있는 높이 변화량 자체를 한 번 더 못박는다 — 정상적인 경사로는
    // 이보다 훨씬 천천히 바뀌어서 그대로 부드럽고, 비정상적으로 큰 단차만 이 속도로 눌러 걸러진다.
    const dy = (targetGroundY - character.position.y) * Math.min(1, dt * 14);
    const maxStep = (royStairClimb ? GROUND_FOLLOW_MAX_RATE * 2.5 : GROUND_FOLLOW_MAX_RATE) * dt;
    character.position.y += Math.max(-maxStep, Math.min(maxStep, dy));
  }
  if (royInWater && actions["Swim_Idle"]) {
    if (moving) {
      const clip = moveMode === "run" || !actions["swimming_to_edge"] ? "Swim_Forward" : "swimming_to_edge";
      playAction(clip);
      if (actions[clip]) actions[clip].timeScale = clip === "Swim_Forward" ? 1.25 : 1.1;
    } else {
      playAction("Swim_Idle");
    }
  } else if (fallenFriend?.state === "resting" && actions["Sit_Cross_Legged_on_Floor"]) {
    // 부축하다 지쳐서 친구와 같이 바닥에 앉아 쉬는 중
    playAction("Sit_Cross_Legged_on_Floor");
  } else if (moving) {
    // 아픈 친구를 부축하는 동안에는 둘 다 절뚝절뚝 천천히 걷는다
    const limp = fallenFriend?.state === "escort" && actions["Limping_Walk_inplace"];
    // 허리 높이 턱을 기어오르는 중에는 계단 오르기 동작(없으면 걷기)
    const climbing = royStairClimb && !limp && actions["Climb_Stairs"];
    playAction(climbing ? "Climb_Stairs" : limp ? "Limping_Walk_inplace" : moveMode === "run" ? "Running" : "Walking");
  } else if (animTestRoyPose && actions[animTestRoyPose]) {
    // 🎬 동작 테스트에서 고른 동작은 서 있는 동안 로이도 부른 사람들과 같이 한다
    playAction(animTestRoyPose);
  } else {
    playRoyIdle(dt);
  }
}

// ── 🏊 강·하천 물속: 수면에 떠서 헤엄친다 ──
// 걸으면 swimming_to_edge(평영처럼 천천히), 뛰면 Swim_Forward(자유형), 멈추면 Swim_Idle(제자리 헤엄).
// 수면 아래가 이만큼보다 얕으면(징검다리·물가) 그냥 걷는다.
const SWIM_MIN_DEPTH_RAW = 0.7;
let royInWater = false, royWaterToastT = 0;
// (x, z) 월드 자리에서 헤엄칠 수 있으면 수면 높이(월드), 아니면 null
function swimSurfaceAt(x, z) {
  const W = WORLD_SCALE;
  const lv = waterLevelAt(x / W, z / W);
  if (lv == null) return null;
  const sy = lv * W;
  if (sy - getTerrainY(x, z) < SWIM_MIN_DEPTH_RAW * W) return null;
  return sy;
}
// 발 높이 기준 바닥 — 물속이면 수면, 다리 위·땅이면 그 바닥. { y, water }
// 여기에 GLB 윗면(경복궁 월대·기단·계단 디딤판, 성벽 위)도 바닥 후보로 넣는다.
// 지금 발 높이에서 한 걸음에 오를 수 있는 턱(TERRAIN_STEP_MAX) 이하인 것만 고르기 때문에,
//  · 계단은 걸어가면 한 단씩 올라가고
//  · 그보다 높은 턱은 점프로 발이 떠야(refY가 올라가야) 비로소 올라설 수 있고
//  · 땅에서 걷는 중에 지붕으로 순간이동하지 않는다.
function walkSurfaceAt(x, z, refY) {
  const g = groundHeightAt(x, z, refY);
  let y = g;
  if (!glbSurface) initGlbSurface();
  if (glbSurface) {
    // refY(지금 발 높이)가 없는 호출은 지면 기준으로만 한 단 올라설 수 있다고 본다
    const base = refY == null ? g : Math.max(refY, g);
    const top = glbSurface.topAt(x, z, base, TERRAIN_STEP_MAX);
    if (top !== null && top > y) y = top;
  }
  const sw = swimSurfaceAt(x, z);
  return sw !== null && y < sw ? { y: sw, water: true } : { y, water: false };
}
// 수영 동작은 엉덩이가 앞으로 미끄러져 나가는(루트 모션) 동작이라, 반복할 때마다 뒤로 "툭" 돌아간다 —
// 이동은 코드가 하니 엉덩이의 앞뒤·좌우 이동만 첫 프레임 값으로 고정한다(높이는 그대로).
const swimClipsPinned = new Set();
function pinSwimRootMotion() {
  for (const n of ["Swim_Forward", "Swim_Idle", "swimming_to_edge"]) {
    const a = actions[n];
    if (!a || swimClipsPinned.has(n)) continue;
    swimClipsPinned.add(n);
    const tr = a.getClip().tracks.find((t) => /Hips\.position$/.test(t.name));
    if (!tr) continue;
    const v = tr.values, x0 = v[0], z0 = v[2];
    for (let i = 0; i < v.length; i += 3) { v[i] = x0; v[i + 2] = z0; }
  }
}
function royWaterChanged(now) {
  if (now === royInWater) return;
  royInWater = now;
  if (now) pinSwimRootMotion();
  if (now) {
    if (performance.now() - royWaterToastT > 15000) {
      royWaterToastT = performance.now();
      showBottomToast("🏊 물에 들어갔어요! 진짜 강에서는 어른 없이 절대 들어가면 안 돼요", 3200);
    }
  } else if (actions["Swim_Forward"]) actions["Swim_Forward"].timeScale = 1;
}

// 로이가 서 있을 때: Idle·Idle_3·Idle_6 중 하나를 골라 한 바퀴씩 돌려 가며 바꿔 서 있다가,
// 5초 넘게 가만히 있으면 바닥에 책상다리로 앉는다(Sit_Cross_Legged_on_Floor — 한 번 앉고 그 자세 유지).
// 다시 움직이면 걷기/뛰기로 바로 넘어가고, 다음에 서면 처음(서 있는 대기)부터 다시 센다.
const ROY_IDLE_CLIPS = ["Idle", "Idle_3", "Idle_6"];
const ROY_SIT_CLIP = "Sit_Cross_Legged_on_Floor";
const ROY_SIT_AFTER = 5; // 초
let royIdleT = 0, royIdleSwapT = 0, royIdleLastFrame = -10, royIdleSat = false;
let animFrameNo = 0; // animate()가 한 번 돌 때마다 1씩 — "지난 프레임에도 서 있었나" 판정용
function royIdleActions() {
  return ROY_IDLE_CLIPS.map((n) => actions[n]).filter(Boolean);
}
function playRoyIdle(dt) {
  const idleActs = royIdleActions();
  const sitAct = actions[ROY_SIT_CLIP];
  const stillIdle = royIdleLastFrame >= animFrameNo - 1 && (idleActs.includes(currentAction) || (royIdleSat && currentAction === sitAct));
  royIdleLastFrame = animFrameNo;
  if (!stillIdle) {
    // 방금 멈춰 섰다 — 대기 동작 하나를 무작위로 골라 처음부터 센다
    royIdleT = 0;
    royIdleSat = false;
    if (!idleActs.length) { playAction("Idle_02"); return; }
    const a = idleActs[Math.floor(Math.random() * idleActs.length)];
    playAction(a.getClip().name);
    royIdleSwapT = a.getClip().duration || 3;
    return;
  }
  royIdleT += dt;
  if (royIdleSat) return;
  if (royIdleT >= ROY_SIT_AFTER && sitAct) {
    royIdleSat = true;
    playAction(ROY_SIT_CLIP, { loop: false });
    return;
  }
  royIdleSwapT -= dt;
  if (royIdleSwapT <= 0 && idleActs.length > 1) {
    const others = idleActs.filter((a) => a !== currentAction);
    const a = others[Math.floor(Math.random() * others.length)];
    playAction(a.getClip().name);
    royIdleSwapT = a.getClip().duration || 3;
  }
}

// 화면 좌우 분할 터치/드래그 조작 (모바일 3D 게임 표준):
// - 왼쪽 절반: 터치한 지점을 중심으로 가상 조이스틱(전후좌우 360° 이동)
// - 오른쪽 절반: 한 손가락 드래그로 360° 시점 회전
// - 멀티터치: 왼손 이동 + 오른손 시점 회전이 동시에 동작하며, 같은 쪽에 두 손가락을 대면 핀치 줌
const camPointers = new Map();
let movePointerId = null;
let moveOrigin = { x: 0, y: 0 };
let moveLastPos = { x: 0, y: 0 };
let touchMoveX = 0; // -1(좌) ~ +1(우)
let touchMoveY = 0; // -1(뒤) ~ +1(앞)
const JOYSTICK_MAX_R = 48;
const JOYSTICK_DEADZONE = 6;
let pinchStartDist = 0;
let pinchStartCamDistance = 0;

function pinchDistance() {
  const pts = [...camPointers.values()];
  if (pts.length < 2) return 0;
  return Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
}

function updateJoystickVisual(visible, originX = 0, originY = 0, dx = 0, dy = 0) {
  if (!joystickEl || !joystickKnobEl || !wrapEl) return;
  if (!visible) {
    joystickEl.hidden = true;
    return;
  }
  const wrapRect = wrapEl.getBoundingClientRect();
  joystickEl.hidden = false;
  joystickEl.style.left = `${originX - wrapRect.left}px`;
  joystickEl.style.top = `${originY - wrapRect.top}px`;
  const dist = Math.hypot(dx, dy);
  const scale = dist > JOYSTICK_MAX_R ? JOYSTICK_MAX_R / dist : 1;
  joystickKnobEl.style.transform = `translate(${(dx * scale).toFixed(1)}px, ${(dy * scale).toFixed(1)}px)`;
}

function clearMovePointer() {
  movePointerId = null;
  touchMoveX = 0;
  touchMoveY = 0;
  updateJoystickVisual(false);
}

function wireOrbitControls() {
  canvasEl.addEventListener("pointerdown", (ev) => {
    ev.preventDefault();
    const rect = canvasEl.getBoundingClientRect();
    const ridingBus = busFlowState?.phase === "riding";
    const isLeftHalf = !ridingBus && ev.clientX < rect.left + rect.width / 2;
    try {
      canvasEl.setPointerCapture(ev.pointerId);
    } catch (err) {
      /* 캡처 실패는 무시 — 드래그/핀치 자체는 아래 로직으로 계속 동작한다 */
    }
    if (isLeftHalf) {
      if (movePointerId === null && camPointers.size < 2) {
        movePointerId = ev.pointerId;
        moveOrigin = { x: ev.clientX, y: ev.clientY };
        moveLastPos = { x: ev.clientX, y: ev.clientY };
        touchMoveX = 0;
        touchMoveY = 0;
        updateJoystickVisual(true, ev.clientX, ev.clientY, 0, 0);
        return;
      }
      // 왼쪽에 이미 손가락 하나가 있고 오른쪽엔 없을 때 두 번째 손가락이 닿으면 핀치 줌으로 전환
      if (movePointerId !== null && camPointers.size === 0) {
        const prevId = movePointerId;
        const prevPos = { ...moveLastPos };
        clearMovePointer();
        camPointers.set(prevId, prevPos);
        camPointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
        dragging = false;
        pinchStartDist = pinchDistance();
        pinchStartCamDistance = camDistance;
        return;
      }
    }
    camPointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
    if (camPointers.size >= 2) {
      dragging = false;
      pinchStartDist = pinchDistance();
      pinchStartCamDistance = camDistance;
    } else if (camPointers.size === 1) {
      dragging = true;
      lastPointer = { x: ev.clientX, y: ev.clientY };
    }
  });
  canvasEl.addEventListener("pointermove", (ev) => {
    if (ev.pointerId === movePointerId) {
      moveLastPos = { x: ev.clientX, y: ev.clientY };
      const dx = ev.clientX - moveOrigin.x;
      const dy = ev.clientY - moveOrigin.y;
      const dist = Math.hypot(dx, dy);
      if (dist < JOYSTICK_DEADZONE) {
        touchMoveX = 0;
        touchMoveY = 0;
      } else {
        const strength = Math.min(1, (dist - JOYSTICK_DEADZONE) / (JOYSTICK_MAX_R - JOYSTICK_DEADZONE));
        touchMoveX = (dx / dist) * strength;
        touchMoveY = (-dy / dist) * strength;
      }
      updateJoystickVisual(true, moveOrigin.x, moveOrigin.y, dx, dy);
      return;
    }
    if (!camPointers.has(ev.pointerId)) return;
    camPointers.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
    const ridingBus = busFlowState?.phase === "riding";
    const ridingFp = ridingBus && busViewMode !== "sky";
    if (camPointers.size >= 2) {
      if (ridingFp) return; // 1인칭 버스 시점에선 핀치 줌 안 함
      const dist = pinchDistance();
      const ratio = pinchStartDist > 0 && dist > 0 ? pinchStartDist / dist : 1;
      const distMax = flyMode ? CAM_DIST_FLY_MAX : CAM_DIST_MAX;
      camDistance = Math.min(distMax, Math.max(CAM_DIST_MIN, pinchStartCamDistance * ratio));
      return;
    }
    if (!dragging) return;
    const dx = ev.clientX - lastPointer.x;
    const dy = ev.clientY - lastPointer.y;
    lastPointer = { x: ev.clientX, y: ev.clientY };
    // 운전자뷰는 정면 고정, 좌측뷰·우측뷰·스카이뷰는 마우스/드래그로 자유롭게 시선을 옮긴다
    if (ridingBus && busViewMode === "driver") return;
    camYaw -= dx * 0.006;
    const pMin = ridingFp ? BUS_FP_PITCH_MIN : CAM_PITCH_MIN;
    const pMax = ridingFp ? BUS_FP_PITCH_MAX : CAM_PITCH_MAX;
    camPitch = Math.min(pMax, Math.max(pMin, camPitch + dy * 0.006));
  });
  const stopPointer = (ev) => {
    if (ev.pointerId === movePointerId) {
      clearMovePointer();
      return;
    }
    if (!camPointers.has(ev.pointerId)) return;
    camPointers.delete(ev.pointerId);
    if (camPointers.size === 1) {
      const [remaining] = camPointers.values();
      dragging = true;
      lastPointer = { x: remaining.x, y: remaining.y };
    } else {
      dragging = false;
    }
  };
  canvasEl.addEventListener("pointerup", stopPointer);
  canvasEl.addEventListener("pointercancel", stopPointer);
  canvasEl.addEventListener("lostpointercapture", stopPointer);
  window.addEventListener("blur", () => {
    clearMovePointer();
    camPointers.clear();
    dragging = false;
    keys.up = keys.down = keys.left = keys.right = false;
    flyAscend = false;
    flyDescend = false;
    flyUpBtnEl?.classList.remove("pressed");
    flyDownBtnEl?.classList.remove("pressed");
  });
  canvasEl.addEventListener(
    "wheel",
    (ev) => {
      ev.preventDefault();
      if (busFlowState?.phase === "riding" && busViewMode !== "sky") return;
      const distMax = flyMode ? CAM_DIST_FLY_MAX : CAM_DIST_MAX;
      camDistance = Math.min(distMax, Math.max(CAM_DIST_MIN, camDistance + ev.deltaY * 0.012));
    },
    { passive: false }
  );
}

function wireDpad() {
  dpadEl?.querySelectorAll("button").forEach((btn) => {
    const dir = btn.dataset.dir;
    btn.addEventListener("pointerdown", (ev) => {
      ev.preventDefault();
      keys[dir] = true;
    });
    ["pointerup", "pointerleave", "pointercancel"].forEach((evt) => btn.addEventListener(evt, () => (keys[dir] = false)));
  });
}

function updateCamera() {
  if (!character) return;
  // 버스 탑승 중 1인칭 시점(운전자뷰·좌측뷰·우측뷰): 버스 앞쪽 눈높이에 카메라를 두고
  // 운전자뷰는 진행방향 정면을, 좌·우측뷰는 마우스 드래그로 옮긴 시선 방향을 바라본다.
  if (busFlowState?.phase === "riding" && busFlowState.car && busViewMode !== "sky") {
    const car = busFlowState.car;
    const h = busHeadingOf(car);
    const rx = -car.fz, rz = car.fx;
    const fwd = car.len * 0.42;
    const lat = busViewMode === "left" ? -0.18 : busViewMode === "right" ? 0.18 : -0.10;
    const eyeX = car.x + car.fx * fwd + rx * lat;
    const eyeZ = car.z + car.fz * fwd + rz * lat;
    const terrOff = terrainAt(eyeX, eyeZ);
    const busBaseY = (car.groundY != null ? car.groundY : character.position.y - 0.12) + terrOff;
    const slopeLift = Math.sin(car.pitch || 0) * fwd;
    const eyeY = busBaseY + slopeLift + 0.34;
    const lookYaw = busViewMode === "driver" ? h : camYaw + Math.PI;
    const basePitch = busViewMode === "driver" ? 0.05 : Math.max(BUS_FP_PITCH_MIN, Math.min(BUS_FP_PITCH_MAX, camPitch));
    const effPitch = basePitch - (car.pitch || 0) * Math.cos(lookYaw - h);
    const lookDist = 5;
    camera.position.set(eyeX, eyeY, eyeZ);
    camera.lookAt(
      eyeX + Math.sin(lookYaw) * Math.cos(effPitch) * lookDist,
      eyeY - Math.sin(effPitch) * lookDist,
      eyeZ + Math.cos(lookYaw) * Math.cos(effPitch) * lookDist
    );
    return;
  }
  // 지형 단차가 있는 곳에선 캐릭터가 그려지는 높이(땅 높이만큼 올라감)를 따라간다
  const terrOff = terrainAt(character.position.x, character.position.z);
  const groundTy = groundHeightAt(character.position.x, character.position.z, character.position.y) + terrOff;
  const ty = character.position.y + terrOff;
  const lookY = ty + CAM_LOOK_Y;
  const floorY = 0.25 + groundTy;
  // 카메라가 땅에 닿는 각도 — 그보다 더 아래로 끌면(올려다보기) 카메라는 땅 위 그 자리에 두고
  // 시선만 하늘 쪽으로 더 든다(끌어내린 만큼, 거의 머리 위까지). 위·아래·옆 어디든 볼 수 있다.
  const groundPitch = Math.asin(Math.max(-1, Math.min(1, (floorY - lookY) / camDistance)));
  const posPitch = Math.max(camPitch, groundPitch);
  const h = camDistance * Math.cos(posPitch);
  const x = character.position.x + h * Math.sin(camYaw);
  const y = Math.max(floorY, lookY + camDistance * Math.sin(posPitch));
  const z = character.position.z + h * Math.cos(camYaw);
  camera.position.set(x, y, z);
  if (camPitch < groundPitch) {
    const base = Math.atan2(lookY - y, Math.max(1e-3, h)); // 땅에 닿았을 때 캐릭터를 보던 각도
    const up = Math.min(1.5, base + (groundPitch - camPitch)); // 더 끈 만큼 올려다본다
    camera.lookAt(character.position.x, y + Math.max(1e-3, h) * Math.tan(up), character.position.z);
  } else {
    camera.lookAt(character.position.x, lookY, character.position.z);
  }
}

function animate() {
  rafId = requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  // 🚇 지하철 노선도가 화면을 덮고 있는 동안엔 거리를 그리지 않는다(subway.js가 켜고 끈다)
  if (window.__pause3DRender) return;
  animFrameNo++;
  // 버스 탑승 중엔 배속(X1~X4)만큼 버스·교통·신호를 실제로 빨리 돌리고, 게임 시계는 그보다 한 번
  // 더 느린 기본 배율(BUS_RIDE_CLOCK_SLOWDOWN)을 곱해 같은 배수로 같이 빨라지게 한다(위 설명 참고).
  const ridingNow = busFlowState?.phase === "riding";
  const rideDt = ridingNow ? dt * busSpeedMultiplier : dt;
  updateMovement(dt);
  if (character && !flyMode) {
    if (!walkCollision && ready) initWalkCollision();
    walkCollision?.update(dt, character.position.x, character.position.z);
    updatePalaceInfo(dt);
    glbSurface?.update(dt, character.position.x, character.position.z);
  }
  updateAnimTestChars(dt);
  updateFreeRoamClock(ridingNow ? dt * BUS_RIDE_CLOCK_SLOWDOWN * busSpeedMultiplier : dt);
  updateHomeReturnTrigger();
  updateLocalPlaceTriggers(dt);
  updateRemoteGateTriggers();
  updateBusStopProximity();
  updateBusStopInfoPopup();
  updateSubwayInfoPopup();
  updateEnemies(dt);
  updateStrangers(dt);
  updateFriends(dt);
  updateNpcEncounters(dt);
  updateErrand();
  updateErrandHighlights();
  if (mixer) mixer.update(dt);
  if (momMixer) momMixer.update(dt);
  updateSignals(rideDt);
  updateAlleyEvent(dt);
  updateCars(rideDt); // 버스에 타고 있으면 여기서 캐릭터 위치를 버스에 맞춰 옮긴다 — 카메라는 그 다음에 따라가야
  // 한 프레임 묵은 자리를 보고 버벅이지 않는다(updateCars보다 먼저 돌면 카메라가 한 프레임 늦게 쫓아간다).
  updateCamera();
  updateSunFollow();
  updateSky(dt);
  updateWater(dt);
  updatePedestrians(dt);
  updateRiverParkBikes(dt);
  updateShadowCasterRange(dt); // 그림자는 로이 주변만 지게(씬 순회 비용 ↓)
  updatePlaceGroupCulling(); // 화면 밖·그림자 밖 건물 그룹은 통째로 끈다(씬 순회 비용 ↓)
  updateLostChild(dt); // 길 잃은 아이(재이) — 등장·따라오기·도착 판정
  updateStreetFriend(dt); // 길에서 친구 만나기 — 어린이 행인과 마주치면 무작위로
  updateFallenFriend(dt); // 배 아파 누워 있는 친구 돕기 — 다가가면 시작된다
  updateKarina(dt); // 산타카리나 — 보도를 혼자 걸어다닌다
  updateStranger(dt); // 낯선 사람 — 서성이다 마주치면 수상한 어른 이벤트, 도망가면 추격
  updateTeachers(dt); // 학교 선생님(남/여) — 일반 행인보다 낮은 빈도로 산책, 마주치면 인사
  updatePoliceOfficer(dt); // 동네 순찰 경찰(char_roy_police.glb) — 도망 중 만나면 구조!
  updateGeumbukCrowd(dt);
  updateSchoolZone(dt);
  updateSound(dt);
  updateLabelScales();
  updateAreaZones(dt); // 📛 구역 이름 — 들어가면 "OO에 도착했다"
  updateGoalBeacons(dt); // 미션 도착지 이름표 — 멀어도 항상 보이고 깜빡인다
  updateCollection3D(dt); // 🏅 동네 도감·서울 명소·숨은 고양이·보물상자(collection.js)
  cityFill?.update(character?.position); // 주변 칸 자동 채움(프레임당 시간 예산 안에서 한 칸씩)
  // 라벨·건물 보이기/숨기기는 캐릭터가 움직여야만 바뀌니 0.2초마다만 확인한다
  visibilityTimer += dt;
  if (visibilityTimer >= 0.2) {
    visibilityTimer = 0;
    updateLabelVisibility();
    updatePlaceVisibility();
    updateFenceVisibility();
    bgHouseSystem?.updateVisibility(character?.position);
    aptComplexSystem?.updateVisibility(character?.position);
    updateGoalHud();
  }
  updateModelStreaming(dt);
  renderer.render(scene, camera);
  updatePerformance(dt);
}
let visibilityTimer = 1;

function resize() {
  if (!renderer || !canvasEl) return;
  const w = canvasEl.clientWidth || 600;
  const h = canvasEl.clientHeight || 400;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
window.addEventListener("resize", resize);

// ── 전체화면: #neighborhood3d-wrap 자체를 전체화면으로 — 브라우저가 알아서 지금 화면
// 해상도에 꽉 채워 주고, resize()는 fullscreenchange에서 다시 불러 캔버스를 그 크기에 맞춘다 ──
function isWrapFullscreen() {
  const fsEl = document.fullscreenElement || document.webkitFullscreenElement;
  return !!fsEl && fsEl === wrapEl;
}
function requestWrapFullscreen() {
  if (isWrapFullscreen()) return;
  try {
    const req = wrapEl?.requestFullscreen || wrapEl?.webkitRequestFullscreen;
    req?.call(wrapEl)?.catch?.(() => {}); // 사용자 제스처가 아니라고 거부되는 등은 조용히 무시
  } catch (err) {
    /* 브라우저별로 동기 예외를 던지는 경우도 있다 — 무시 */
  }
}
function exitWrapFullscreen() {
  if (!isWrapFullscreen()) return; // 이미 전체화면이 아니면 exitFullscreen() 자체가 예외를 던질 수 있다
  try {
    const exit = document.exitFullscreen || document.webkitExitFullscreen;
    exit?.call(document)?.catch?.(() => {});
  } catch (err) {
    /* 무시 */
  }
}
// 전체화면 들어가자마자는 "축소" 버튼을 보여 주다가, 화면을 가리지 않게 잠시 뒤 스스로 숨긴다.
// 화면 맨 위(top-zone)를 터치하면 다시 보여 주고 숨김 타이머를 처음부터 다시 잰다.
function showExitFullscreenBtnTemporarily() {
  if (!exitFullscreenBtnEl) return;
  exitFullscreenBtnEl.hidden = false;
  clearTimeout(exitBtnHideTimer);
  exitBtnHideTimer = setTimeout(() => {
    exitFullscreenBtnEl.hidden = true;
  }, 2500);
}
const sharedOverlayHomeParents = new Map();
const SHARED_OVERLAY_IDS = ["event-panel", "intro-panel", "scene-panel"];
function syncEventPanelFullscreenParent(fs) {
  if (!wrapEl) return;
  for (const id of SHARED_OVERLAY_IDS) {
    const el = document.getElementById(id);
    if (!el) continue;
    if (fs) {
      if (!sharedOverlayHomeParents.has(id) && el.parentElement !== wrapEl) {
        sharedOverlayHomeParents.set(id, el.parentElement);
      }
      if (el.parentElement !== wrapEl) wrapEl.appendChild(el);
    } else {
      const home = sharedOverlayHomeParents.get(id);
      if (home && el.parentElement === wrapEl) home.appendChild(el);
    }
  }
}
function onFullscreenChange() {
  const fs = isWrapFullscreen();
  wrapEl?.classList.toggle("is-fullscreen", fs);
  syncEventPanelFullscreenParent(fs);
  if (fs) {
    showExitFullscreenBtnTemporarily();
  } else if (exitFullscreenBtnEl) {
    clearTimeout(exitBtnHideTimer);
    exitFullscreenBtnEl.hidden = true;
  }
  resize();
}
document.addEventListener("fullscreenchange", onFullscreenChange);
document.addEventListener("webkitfullscreenchange", onFullscreenChange);


// ════════════════════════════════════════════════════════════════════════════
// ── 하늘: 그라데이션 + 천천히 흘러가는 구름 (구 하나 + 셰이더, 드로우콜 1) ──
// 구름은 처음에 한 번 캔버스로 만든 반복 무늬(노이즈) 텍스처를 하늘 위에 펼쳐서 시간에 따라 밀어 준다.
// ════════════════════════════════════════════════════════════════════════════
const SKY_TOP_COLOR = new THREE.Color(0x4f9fe6);
const SKY_HORIZON_COLOR = new THREE.Color(0xd8ecfa);
let skyMesh = null;
function makeCloudTexture() {
  const N = 256;
  const lattice = (size, seed) => {
    const a = new Float32Array(size * size);
    let s = seed;
    for (let i = 0; i < a.length; i++) { s = (s * 16807) % 2147483647; a[i] = s / 2147483647; }
    return a;
  };
  const layers = [[6, 0.5, 11], [12, 0.27, 23], [24, 0.15, 37], [48, 0.08, 51]].map(([size, amp, seed]) => ({ size, amp, g: lattice(size, seed) }));
  const smooth = (t) => t * t * (3 - 2 * t);
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = N;
  const ctx = canvas.getContext("2d");
  const img = ctx.createImageData(N, N);
  for (let y = 0; y < N; y++) {
    for (let x = 0; x < N; x++) {
      let v = 0;
      for (const L of layers) {
        const fx = (x / N) * L.size, fy = (y / N) * L.size;
        const x0 = Math.floor(fx), y0 = Math.floor(fy);
        const tx = smooth(fx - x0), ty = smooth(fy - y0);
        const g = (i, j) => L.g[(j % L.size) * L.size + (i % L.size)]; // 끝과 처음이 이어지게(타일링)
        const a = g(x0, y0), b = g(x0 + 1, y0), c = g(x0, y0 + 1), d = g(x0 + 1, y0 + 1);
        v += L.amp * ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty);
      }
      const cover = Math.max(0, Math.min(1, (v - 0.55) * 3.4)); // 맑은 하늘 사이로 뭉게구름이 드문드문
      const k = (y * N + x) * 4;
      img.data[k] = img.data[k + 1] = img.data[k + 2] = 255;
      img.data[k + 3] = Math.round(cover * 255);
    }
  }
  ctx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(canvas);
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  return tex;
}
function buildSky() {
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      topColor: { value: SKY_TOP_COLOR },
      horizonColor: { value: SKY_HORIZON_COLOR },
      clouds: { value: makeCloudTexture() },
      time: { value: 0 },
      cloudTint: { value: new THREE.Color(1, 1, 1) },
      night: { value: 0 },
      moonDir: { value: new THREE.Vector3(-0.35, 0.75, 0.55).normalize() },
    },
    vertexShader: `
      varying vec3 vDir;
      void main() {
        vDir = normalize(position);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }`,
    fragmentShader: `
      uniform vec3 topColor;
      uniform vec3 horizonColor;
      uniform sampler2D clouds;
      uniform float time;
      uniform vec3 cloudTint;
      uniform float night;
      uniform vec3 moonDir;
      varying vec3 vDir;
      float hash3(vec3 p) {
        p = fract(p * 0.3183099 + 0.1);
        p *= 17.0;
        return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
      }
      void main() {
        vec3 d = normalize(vDir);
        float h = d.y;
        vec3 col = mix(horizonColor, topColor, smoothstep(0.0, 0.55, max(h, 0.0)));
        float c = 0.0;
        if (h > 0.01) {
          vec2 uv = d.xz / (h + 0.12) * 0.16 + vec2(time * 0.0035, time * 0.0012);
          c = texture2D(clouds, uv).a * smoothstep(0.01, 0.2, h);
        }
        if (night > 0.01 && h > 0.04) {
          // 밤하늘: 별(방향을 잘게 나눈 칸마다 드물게 반짝) + 달
          float st = step(0.9968, hash3(floor(d * 300.0)));
          col += vec3(st) * night * smoothstep(0.04, 0.3, h) * (1.0 - c);
          float m = smoothstep(0.99935, 0.9997, dot(d, moonDir));
          col = mix(col, vec3(1.0, 0.97, 0.88), m * night * (1.0 - c * 0.8));
        }
        col = mix(col, cloudTint, c * 0.9);
        gl_FragColor = vec4(col, 1.0);
        #include <colorspace_fragment>
      }`,
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
  });
  skyMesh = new THREE.Mesh(new THREE.SphereGeometry(250, 32, 16), mat);
  skyMesh.renderOrder = -1;
  skyMesh.frustumCulled = false;
  scene.add(skyMesh);
  scene.background = SKY_HORIZON_COLOR.clone();
  if (scene.fog) scene.fog.color.copy(SKY_HORIZON_COLOR);
}
function updateSky(dt) {
  // 먼 도시는 가로로만 따라다닌다 — 높이까지 따라오면 하늘로 날아오를 때 같이 떠올라 어색하다
  if (distantSkyline) distantSkyline.position.set(camera.position.x, 2.5, camera.position.z);
  if (!skyMesh) return;
  skyMesh.position.copy(camera.position);
  skyMesh.material.uniforms.time.value += dt;
}

// ════════════════════════════════════════════════════════════════════════════
// ── 시간대(밤·낮): 거리 모험 화면 위 "시간" 버튼(전체화면 버튼 왼쪽)으로 고른다 ──
// 시간에 따라 하늘색·햇빛(방향·색·세기)·주변광·안개·구름색이 바뀌고, 밤에는 별·달이 뜬다 — 다만 가로등·창문
// 불빛·차량 전조등처럼 시간에 맞춰 개별 조명을 켜고 끄는 연출은 전부 뺐다(과부하를 줄이기 위해). 고른 시간은
// 이 기기에만 저장된다.
// ════════════════════════════════════════════════════════════════════════════
let hemiLight = null;
let worldHour = 13; // 0~24시
let nightLevel = 0; // 0 = 낮, 1 = 한밤 — 하늘(별·달)에만 쓰인다
const timeListeners = []; // 시간이 바뀌면 불릴 함수들(행인·가게·소리 등)
const TIME_PRESETS = [
  { h: 7, icon: "🌅", label: "아침" },
  { h: 13, icon: "☀️", label: "낮" },
  { h: 18.5, icon: "🌇", label: "저녁" },
  { h: 21, icon: "🌙", label: "밤" },
  { h: 2, icon: "🌌", label: "새벽" },
];
// 시각별 하늘·빛(사이 시각은 앞뒤 값을 섞는다): 하늘 위·지평선, 해(달)빛 색·세기, 주변광 하늘·땅 색·세기, 구름색, 밤 정도
const TIME_KEYS = [
  { h: 0, top: 0x050b1e, hor: 0x18264a, sun: 0x8fa6e8, sunI: 0.22, hs: 0x55669a, hg: 0x161a22, hI: 0.34, cloud: 0x262d40, night: 1 },
  { h: 4.6, top: 0x081430, hor: 0x23345a, sun: 0x8fa6e8, sunI: 0.22, hs: 0x5a6b9e, hg: 0x181c25, hI: 0.36, cloud: 0x2a3247, night: 1 },
  { h: 5.8, top: 0x3a5a9a, hor: 0xe8a07a, sun: 0xffa86a, sunI: 0.45, hs: 0xb0a0b8, hg: 0x4a4038, hI: 0.6, cloud: 0xf2b8a0, night: 0.55 },
  { h: 7, top: 0x4f9fe6, hor: 0xcfe6f7, sun: 0xffecd2, sunI: 1.05, hs: 0xf2f6ff, hg: 0x7f8a6c, hI: 0.95, cloud: 0xffffff, night: 0 },
  { h: 12, top: 0x4f9fe6, hor: 0xd8ecfa, sun: 0xffffff, sunI: 1.3, hs: 0xffffff, hg: 0x8d9a7a, hI: 1.1, cloud: 0xffffff, night: 0 },
  { h: 16.5, top: 0x4b98e0, hor: 0xdcebf5, sun: 0xfff0d8, sunI: 1.2, hs: 0xfff8ee, hg: 0x8d9a7a, hI: 1.05, cloud: 0xffffff, night: 0 },
  { h: 18.2, top: 0x3a5c9c, hor: 0xffa468, sun: 0xff9a52, sunI: 0.75, hs: 0xf0c8a8, hg: 0x5e5446, hI: 0.75, cloud: 0xffcfa8, night: 0.3 },
  { h: 19.3, top: 0x1b2a58, hor: 0x8a5a7a, sun: 0xc0806e, sunI: 0.32, hs: 0x8a7ea6, hg: 0x2e2c33, hI: 0.48, cloud: 0x6a5a72, night: 0.8 },
  { h: 20.5, top: 0x061029, hor: 0x1c2b50, sun: 0x8fa6e8, sunI: 0.22, hs: 0x55669a, hg: 0x161a22, hI: 0.34, cloud: 0x262d40, night: 1 },
  { h: 24, top: 0x050b1e, hor: 0x18264a, sun: 0x8fa6e8, sunI: 0.22, hs: 0x55669a, hg: 0x161a22, hI: 0.34, cloud: 0x262d40, night: 1 },
];
const _tc1 = new THREE.Color(), _tc2 = new THREE.Color();
function mixHex(a, b, t, out) { return out.copy(_tc1.setHex(a)).lerp(_tc2.setHex(b), t); }
function timeLabel(h) {
  const hh = Math.floor(h) % 24, mm = Math.round((h - Math.floor(h)) * 60);
  const name = h >= 5 && h < 9 ? ["🌅", "아침"] : h >= 9 && h < 17 ? ["☀️", "낮"] : h >= 17 && h < 20 ? ["🌇", "저녁"] : h >= 20 || h < 1 ? ["🌙", "밤"] : ["🌌", "새벽"];
  return `${name[0]} ${name[1]} ${String(hh).padStart(2, "0")}:${String(mm).padStart(2, "0")}`;
}
// 시간대에 따라 하늘·햇빛·안개가 바뀌는 연출을 통째로 끄는 스위치(2026-12-08 사용자 요청).
// false면 시계는 그대로 돌지만 조명은 늘 아래 FIXED_HOUR(한낮)로 고정된다. 되돌리려면 true로만
// 바꾸면 된다 — 코드는 그대로 남겨 뒀다.
const TIME_OF_DAY_LIGHTING = false;
const FIXED_LIGHT_HOUR = 13; // 조명을 고정할 시각
function applyTimeOfDay() {
  const h = TIME_OF_DAY_LIGHTING ? ((worldHour % 24) + 24) % 24 : FIXED_LIGHT_HOUR;
  let i = 0;
  while (i < TIME_KEYS.length - 2 && TIME_KEYS[i + 1].h <= h) i++;
  const A = TIME_KEYS[i], B = TIME_KEYS[i + 1];
  const t = Math.min(1, Math.max(0, (h - A.h) / (B.h - A.h || 1)));
  mixHex(A.top, B.top, t, SKY_TOP_COLOR);
  mixHex(A.hor, B.hor, t, SKY_HORIZON_COLOR);
  nightLevel = A.night + (B.night - A.night) * t;
  if (scene) {
    if (scene.background && scene.background.isColor) scene.background.copy(SKY_HORIZON_COLOR);
    if (scene.fog) scene.fog.color.copy(SKY_HORIZON_COLOR);
  }
  if (skyMesh) {
    const u = skyMesh.material.uniforms;
    mixHex(A.cloud, B.cloud, t, u.cloudTint.value);
    u.night.value = nightLevel;
  }
  if (sunLight) {
    mixHex(A.sun, B.sun, t, sunLight.color);
    sunLight.intensity = A.sunI + (B.sunI - A.sunI) * t;
    // 낮에는 해가 동쪽에서 남쪽 하늘을 지나 서쪽으로, 밤에는 달빛(남서쪽 높이)
    if (h >= 5.6 && h <= 19.5) {
      const a = Math.min(1, Math.max(0, (h - 5.8) / 13.4)) * Math.PI;
      SUN_OFFSET.set(Math.cos(a), 0.3 + 1.1 * Math.sin(a), 0.55).normalize().multiplyScalar(42);
    } else {
      SUN_OFFSET.set(-0.35, 0.75, 0.55).normalize().multiplyScalar(42);
    }
    updateSunFollow();
  }
  if (hemiLight) {
    mixHex(A.hs, B.hs, t, hemiLight.color);
    mixHex(A.hg, B.hg, t, hemiLight.groundColor);
    hemiLight.intensity = A.hI + (B.hI - A.hI) * t;
  }
  // 조명은 고정하더라도 가게 영업시간·배경집 같은 "시간에 따라 바뀌는 것들"에는 진짜 시각을
  // 넘겨야 한다 — 여기에 고정 시각을 넘기면 가게가 영영 열려 있게 된다.
  const realH = ((worldHour % 24) + 24) % 24;
  timeListeners.forEach((fn) => fn(realH, nightLevel));
}
function setWorldHour(h, save = true) {
  worldHour = ((h % 24) + 24) % 24;
  if (save) { try { localStorage.setItem("roymaker-nb-hour", String(worldHour)); } catch (err) { /* 저장 못 해도 괜찮다 */ } }
  applyTimeOfDay();
  updateTimeUI();
}
function loadSavedHour() {
  try {
    const v = parseFloat(localStorage.getItem("roymaker-nb-hour"));
    if (Number.isFinite(v)) worldHour = ((v % 24) + 24) % 24;
  } catch (err) { /* 저장소를 못 쓰면 기본(낮) */ }
}

// ── 가게 영업 시간(창문 불빛·가게 앞 영업 표시가 따른다) — 편의점은 24시간, 학교·보건소는 낮에만 ──
const SHOP_TYPES = new Set(["편의점", "카페", "식당", "학원", "중형마트", "대형마트", "마트"]);
const OPEN_HOURS = { 편의점: [0, 24], 카페: [8, 22], 식당: [10.5, 22], 학원: [14, 22], 중형마트: [9, 23], 대형마트: [10, 23], 마트: [9, 23], 보건소: [9, 18], 도서관: [9, 22], 학교: [8, 17] };
function placeIsOpen(place, h) {
  const r = OPEN_HOURS[place.type];
  if (!r) return true;
  return h >= r[0] && h < r[1];
}

// 거리 모험 화면 위 시간 버튼 + 고르는 창(미리 정한 시간 5개 + 30분 단위 막대)
let timeBtnEl = null, timePopEl = null, timeRangeEl = null;
function updateTimeUI() {
  if (timeBtnEl) timeBtnEl.textContent = timeLabel(worldHour);
  if (timeRangeEl) timeRangeEl.value = String(worldHour);
  timePopEl?.querySelectorAll(".nb-time-preset").forEach((b) => b.classList.toggle("on", Math.abs(parseFloat(b.dataset.h) - worldHour) < 0.01));
}
function wireTimeControls() {
  timeBtnEl = document.getElementById("neighborhood3d-time-btn");
  timePopEl = document.getElementById("neighborhood3d-time-pop");
  timeRangeEl = document.getElementById("neighborhood3d-time-range");
  if (!timeBtnEl || !timePopEl) return;
  const presets = timePopEl.querySelector(".nb-time-presets");
  if (presets) {
    presets.innerHTML = "";
    TIME_PRESETS.forEach((p) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "nb-time-preset";
      b.dataset.h = String(p.h);
      b.textContent = `${p.icon} ${p.label}`;
      b.addEventListener("click", () => {
        setWorldHour(p.h);
        window.setFreeRoamClock?.(Math.round(p.h * 60));
        updateHud();
        b.blur();
      });
      presets.appendChild(b);
    });
  }
  timeRangeEl?.addEventListener("input", () => {
    const h = parseFloat(timeRangeEl.value);
    setWorldHour(h);
    window.setFreeRoamClock?.(Math.round(h * 60));
    updateHud();
  });
  timeRangeEl?.addEventListener("change", () => timeRangeEl.blur()); // 방향키가 막대 대신 캐릭터를 움직이게
  timeBtnEl.addEventListener("click", (ev) => {
    ev.stopPropagation();
    timePopEl.hidden = !timePopEl.hidden;
    timeBtnEl.blur();
  });
  document.addEventListener("pointerdown", (ev) => {
    if (!timePopEl.hidden && !timePopEl.contains(ev.target) && ev.target !== timeBtnEl) timePopEl.hidden = true;
  });
  updateTimeUI();
}

// ════════════════════════════════════════════════════════════════════════════
// ── 신호등: 횡단보도마다 차량 신호등(정지선 오른쪽, 팔이 차로 위로) + 보행 신호등(횡단보도 양끝) ──
// 교차로마다 마주 보는 길끼리 같은 단계로 묶어서 초록 → 노랑 → 전부 빨강 순서로 돈다. 보행 신호는
// 자기가 건너는 길의 차가 빨간불인 동안(다른 단계의 초록 시간) 초록이 된다. 기둥·팔·몸통·불빛은 종류별로
// 인스턴스 하나씩이라 신호등이 많아도 드로우콜은 몇 개뿐이고, 불빛 색은 바뀔 때만 다시 쓴다.
// ════════════════════════════════════════════════════════════════════════════
const SIGNAL_GREEN_S = 8;
const SIGNAL_YELLOW_S = 2;
const SIGNAL_ALLRED_S = 1;
const VEH_SIGNAL_POLE_H = 0.85;
const PED_SIGNAL_POLE_H = 0.42;
const LAMP_OFF = new THREE.Color(0x30343a);
const LAMP_RED = new THREE.Color(0xff3b30);
const LAMP_YELLOW = new THREE.Color(0xffc21a);
const LAMP_GREEN = new THREE.Color(0x27e36a);
const signalArms = new Map(); // "도로번호:a|b" → 그 끝 횡단보도(신호 있음), 길 중간은 "도로번호:m번호:±1"
const midSignalsBySeg = new Map(); // 도로번호 → 그 도로 중간 횡단보도의 신호(다가오는 방향별) — 차가 길 중간에서도 서게
let signalJunctions = [];
let signalLamps = null; // { mesh, slots: [{ arm, kind }], last: [] }
let signalClock = 0;
let signalUpdateTimer = 0;

// 한 횡단보도(arm)의 지금 신호: 차량 "G"|"Y"|"R", 보행 "G"|"R"
function armVehicleState(arm) {
  const j = arm.junctionRef;
  const slot = SIGNAL_GREEN_S + SIGNAL_YELLOW_S + SIGNAL_ALLRED_S;
  const t = (signalClock + j.offset) % j.cycle;
  const p = Math.floor(t / slot);
  const within = t - p * slot;
  if (arm.phase !== p) return "R";
  return within < SIGNAL_GREEN_S ? "G" : within < SIGNAL_GREEN_S + SIGNAL_YELLOW_S ? "Y" : "R";
}
function armPedState(arm) {
  const j = arm.junctionRef;
  const slot = SIGNAL_GREEN_S + SIGNAL_YELLOW_S + SIGNAL_ALLRED_S;
  const t = (signalClock + j.offset) % j.cycle;
  const p = Math.floor(t / slot);
  const within = t - p * slot;
  return arm.phase !== p && within < SIGNAL_GREEN_S ? "G" : "R";
}
// 차가 쓰는 질문: 그 도로 끝(which)에 신호가 있으면 지금 색, 없으면 null
function signalStateFor(segIndex, which) {
  const arm = signalArms.get(`${segIndex}:${which}`);
  return arm ? armVehicleState(arm) : null;
}

const armKey = (a) => (a.mid ? `${a.seg}:m${a.midIndex}:${a.dirSign}` : `${a.seg}:${a.which}`);

function buildTrafficSignals() {
  signalArms.clear();
  midSignalsBySeg.clear();
  signalJunctions = [];
  signalLamps = null;
  const list = (roadMarkings.crossings || []).filter((c) => c.signal).map((c) => ({ ...c }));
  if (!list.length) return;
  const W = WORLD_SCALE;
  // 교차로별로 묶고, 마주 보는 길끼리 같은 단계(phase)로
  const byJ = new Map();
  list.forEach((c) => {
    if (!byJ.has(c.junction)) byJ.set(c.junction, []);
    byJ.get(c.junction).push(c);
  });
  byJ.forEach((arms, key) => {
    let nPhases = 0;
    arms.forEach((a) => {
      if (a.phase != null) return;
      a.phase = nPhases;
      arms.forEach((b) => {
        if (b.phase == null && a.hx * b.hx + a.hz * b.hz < -0.6) b.phase = a.phase;
      });
      nPhases++;
    });
    nPhases = Math.max(2, nPhases); // 신호 있는 길이 한 방향뿐이어도 다른 쪽(보행·교차 차량) 차례를 둔다
    const cycle = nPhases * (SIGNAL_GREEN_S + SIGNAL_YELLOW_S + SIGNAL_ALLRED_S);
    const j = { key, arms, cycle, offset: ((Math.abs(hashSeed(key)) % 1000) / 1000) * cycle };
    arms.forEach((a) => {
      a.junctionRef = j;
      signalArms.set(armKey(a), a);
      if (a.mid) {
        if (!midSignalsBySeg.has(a.seg)) midSignalsBySeg.set(a.seg, []);
        midSignalsBySeg.get(a.seg).push(a);
      }
    });
    signalJunctions.push(j);
  });

  // 인스턴스 배치 계산
  const poles = []; // { x, z, h }
  const arms = []; // { x, z, y, len, yaw }
  const heads = []; // { x, y, z, sx, sy, sz, yaw }
  const lamps = []; // { x, y, z, yaw, r, arm, kind }
  const yawFacing = (dx, dz) => Math.atan2(dx, dz); // 로컬 +Z가 (dx,dz)를 보게
  list.forEach((c) => {
    const h = [c.hx, c.hz], r = [c.rx, c.rz];
    // 차량 신호등: 정지선 오른쪽 길가 기둥 + 차로 위로 뻗은 팔 + 다가오는 차를 보는 몸통(가로형 3구)
    const baseRaw = [c.stopX + r[0] * (c.half + 0.9), c.stopZ + r[1] * (c.half + 0.9)];
    const armLenRaw = c.half * 0.75 + 0.9;
    const B = [baseRaw[0] * W, baseRaw[1] * W];
    const gyV = groundHeightAt(B[0], B[1]); // 이 차량 신호등 한 벌이 서는 높이
    poles.push({ x: B[0], z: B[1], h: VEH_SIGNAL_POLE_H, gy: gyV });
    const armMid = [B[0] - r[0] * (armLenRaw * W) / 2, B[1] - r[1] * (armLenRaw * W) / 2];
    arms.push({ x: armMid[0], z: armMid[1], y: VEH_SIGNAL_POLE_H - 0.02, len: armLenRaw * W, yaw: yawFacing(-h[0], -h[1]), gy: gyV });
    const headPos = [B[0] - r[0] * (armLenRaw - 0.5) * W, B[1] - r[1] * (armLenRaw - 0.5) * W];
    const headY = VEH_SIGNAL_POLE_H - 0.07;
    const faceYaw = yawFacing(-h[0], -h[1]);
    heads.push({ x: headPos[0], y: headY, z: headPos[1], sx: 0.17, sy: 0.055, sz: 0.04, yaw: faceYaw, gy: gyV });
    // 운전자 기준 왼쪽부터 빨강·노랑·초록(가로형)
    [["vR", -0.052], ["vY", 0], ["vG", 0.052]].forEach(([kind, o]) => {
      lamps.push({
        x: headPos[0] + r[0] * o - h[0] * 0.021, y: headY, z: headPos[1] + r[1] * o - h[1] * 0.021,
        yaw: faceYaw, r: 0.018, arm: c, kind, gy: gyV,
      });
    });
    // 보행 신호등: 횡단보도 양끝(도로 양쪽 길가), 길 건너편을 바라봄. 위 빨강(서 있는 사람), 아래 초록
    // (길 중간 횡단보도는 방향마다 기록이 둘이라 보행 신호등은 첫 기록에만 — pedSignals)
    if (c.pedSignals !== false) [1, -1].forEach((side) => {
      const E = [(c.x + r[0] * side * (c.half + 0.7)) * W, (c.z + r[1] * side * (c.half + 0.7)) * W];
      const gyP = groundHeightAt(E[0], E[1]);
      poles.push({ x: E[0], z: E[1], h: PED_SIGNAL_POLE_H, gy: gyP });
      const face = [-r[0] * side, -r[1] * side];
      const fy = yawFacing(face[0], face[1]);
      const hy = PED_SIGNAL_POLE_H + 0.02;
      heads.push({ x: E[0], y: hy, z: E[1], sx: 0.05, sy: 0.085, sz: 0.035, yaw: fy, gy: gyP });
      [["pR", 0.021], ["pG", -0.021]].forEach(([kind, dy]) => {
        lamps.push({ x: E[0] + face[0] * 0.019, y: hy + dy, z: E[1] + face[1] * 0.019, yaw: fy, r: 0.016, arm: c, kind, gy: gyP });
      });
    });
  });

  const dummy = new THREE.Object3D();
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x2c3036, roughness: 0.6, metalness: 0.3 });
  const poleMesh = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.012, 0.014, 1, 6), darkMat, poles.length);
  poles.forEach((p, i) => {
    dummy.position.set(p.x, p.gy + p.h / 2, p.z);
    dummy.rotation.set(0, 0, 0);
    dummy.scale.set(1, p.h, 1);
    dummy.updateMatrix();
    poleMesh.setMatrixAt(i, dummy.matrix);
  });
  const armMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), darkMat, arms.length);
  arms.forEach((a, i) => {
    dummy.position.set(a.x, a.gy + a.y, a.z);
    dummy.rotation.set(0, a.yaw, 0);
    dummy.scale.set(a.len, 0.018, 0.018); // 로컬 X(=오른쪽 r 방향)로 길게
    dummy.updateMatrix();
    armMesh.setMatrixAt(i, dummy.matrix);
  });
  const headMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: 0x1d2024, roughness: 0.7 }), heads.length);
  heads.forEach((hh, i) => {
    dummy.position.set(hh.x, hh.gy + hh.y, hh.z);
    dummy.rotation.set(0, hh.yaw, 0);
    dummy.scale.set(hh.sx, hh.sy, hh.sz);
    dummy.updateMatrix();
    headMesh.setMatrixAt(i, dummy.matrix);
  });
  const lampMesh = new THREE.InstancedMesh(new THREE.CircleGeometry(1, 10), new THREE.MeshBasicMaterial({ color: 0xffffff }), lamps.length);
  lamps.forEach((l, i) => {
    dummy.position.set(l.x, l.gy + l.y, l.z);
    dummy.rotation.set(0, l.yaw, 0);
    dummy.scale.set(l.r, l.r, 1);
    dummy.updateMatrix();
    lampMesh.setMatrixAt(i, dummy.matrix);
    lampMesh.setColorAt(i, LAMP_OFF);
  });
  [poleMesh, armMesh, headMesh, lampMesh].forEach((m) => {
    m.instanceMatrix.needsUpdate = true;
    m.castShadow = m !== lampMesh;
    scene.add(m);
  });
  if (lampMesh.instanceColor) lampMesh.instanceColor.needsUpdate = true;
  signalLamps = { mesh: lampMesh, slots: lamps.map((l) => ({ arm: l.arm, kind: l.kind })), last: new Array(lamps.length).fill(null) };
  updateSignalLamps(true);
}

function updateSignalLamps(force = false) {
  if (!signalLamps) return;
  let changed = false;
  signalLamps.slots.forEach((slot, i) => {
    let col = LAMP_OFF;
    if (slot.kind[0] === "v") {
      const st = armVehicleState(slot.arm);
      if ((slot.kind === "vR" && st === "R") || (slot.kind === "vY" && st === "Y") || (slot.kind === "vG" && st === "G")) {
        col = slot.kind === "vR" ? LAMP_RED : slot.kind === "vY" ? LAMP_YELLOW : LAMP_GREEN;
      }
    } else {
      const st = armPedState(slot.arm);
      if (slot.kind === "pR" && st === "R") col = LAMP_RED;
      if (slot.kind === "pG" && st === "G") col = LAMP_GREEN;
    }
    if (force || signalLamps.last[i] !== col) {
      signalLamps.mesh.setColorAt(i, col);
      signalLamps.last[i] = col;
      changed = true;
    }
  });
  if (changed && signalLamps.mesh.instanceColor) signalLamps.mesh.instanceColor.needsUpdate = true;
}

// 캐릭터가 빨간불에 횡단보도를 건너면 한마디(교통안전)
// 신호등 있는 횡단보도를 끝까지 건너면 안전 점수(초록불만 보고 건넜는지)를 collection.js에 알린다.
let redLightToastCooldown = 0;
let royCross = null; // { arm, startAcross, lastAcross, red }
function checkCharacterRedLight(dt) {
  redLightToastCooldown = Math.max(0, redLightToastCooldown - dt);
  if (!character || !signalArms.size) return;
  if (flyMode || busFlowState?.phase === "riding") { royCross = null; return; }
  const W = WORLD_SCALE;
  const px = character.position.x / W, pz = character.position.z / W;
  let inArm = null, inAcross = 0, red = false;
  for (const arm of signalArms.values()) {
    const dx = px - arm.x, dz = pz - arm.z;
    const along = dx * arm.hx + dz * arm.hz;
    const across = dx * arm.rx + dz * arm.rz;
    if (Math.abs(along) <= arm.depth / 2 + 0.5 && Math.abs(across) <= arm.half) {
      inArm = arm;
      inAcross = across;
      red = armPedState(arm) === "R";
      break;
    }
  }
  if (inArm) {
    if (!royCross || royCross.arm !== inArm) royCross = { arm: inArm, startAcross: inAcross, lastAcross: inAcross, red: false };
    royCross.lastAcross = inAcross;
    if (red) {
      royCross.red = true;
      if (redLightToastCooldown <= 0) {
        showToast("🚦 빨간불이에요! 초록불에 건너요");
        redLightToastCooldown = 6;
      }
    }
  } else if (royCross) {
    const rc = royCross;
    royCross = null;
    // 길 한쪽 끝에서 들어가 반대쪽 끝으로 나왔을 때만 "건넜다"
    if (Math.sign(rc.startAcross) !== Math.sign(rc.lastAcross) && Math.abs(rc.lastAcross - rc.startAcross) > rc.arm.half * 1.2) {
      window.onCrossing3D?.({ safe: !rc.red });
    }
  }
}

function updateSignals(dt) {
  if (!signalJunctions.length) return;
  signalClock += dt;
  signalUpdateTimer += dt;
  if (signalUpdateTimer >= 0.2) {
    signalUpdateTimer = 0;
    updateSignalLamps();
    checkCharacterRedLight(0.2);
  }
}

// ════════════════════════════════════════════════════════════════════════════
// ── 달리는 차·버스·오토바이: 캐릭터 주변에서만 차 18대 + 서울 시내버스 4대(파란 간선·초록 지선) + 배달 오토바이
//    4대가 차로를 따라 달린다 (한밤·새벽엔 차가 줄고 버스는 쉰다 — carDensity) ──
// · 8m 이상 도로(단지 안 베이지 도로 제외)의 오른쪽 차로를 달리고, 도로 끝(교차로)에서 이어진 길 중 하나로
//   꺾어 들어간다(곧은 길을 더 자주 고름). 막다른 길에선 돌아 나온다. 버스는 13m 이상 큰길을 골라 다닌다.
// · 신호등이 있는 끝에서는 빨강·노랑이면 정지선 앞에 선다. 앞차와 거리를 두고, 앞에 사람이 있으면 멈춘다
//   (차도에 서서 오래 막고 있으면 경적). 어린이 보호구역에선 절반 속도.
// · 차는 몸통·유리, 버스는 색깔별 몸통 하나(텍스처 한 장에 옆면·앞뒤·지붕을 모아 그림), 오토바이는 몸통·배달원·
//   헬멧·배달통, 바퀴·그림자는 같이 써서 종류별 인스턴스 몇 개뿐이다. 밤엔 전조등·미등과 앞 도로 불빛이 켜진다.
//   멀어진 차는 캐릭터 근처로 다시 보낸다. 차 한 대 자리는 "골목에서 나오는 차" 이벤트 전용이다.
// ════════════════════════════════════════════════════════════════════════════
const CAR_COUNT = 18;
// 배달 오토바이: 스쿠터 + 헬멧 쓴 배달원 + 뒤에 배달통(민트/블루/레드/옐로우/실버). 차처럼 차로·신호를 따르되 더 빠르고 바깥 차로 쪽으로 달리며,
// 꺾을 때 몸을 기울인다.
const MOTO_COUNT = 6;
const MOTO_LEN = 0.36, MOTO_WID = 0.13;
const MOTO_MAX_SPEED = 4.7;
const MOTO_COLORS = [0xd8262e, 0xf2f2ef, 0x2a2c31, 0xf2b705, 0x1e6de8, 0x2ac1bc];
const MOTO_JACKETS = [0x2a3a5c, 0x1f7a64, 0xd9482b, 0x3b3f46, 0x212429, 0x29567d];
const MOTO_HELMETS = [0xffffff, 0xe03a3a, 0x26282c, 0xffcf3a, 0xeef3f7, 0x1f2328];
const MOTO_BOX_COLORS = [0x2ac1bc, 0x1e6de8, 0xe0343e, 0xf2b705, 0xcad0d8, 0x2ac1bc]; // 배민 민트·쿠팡 블루·요기요 레드·옐로우·실버
// 택배 1톤 탑차(포터/봉고 스타일): 주택가·상가 앞 도로변에 비상등을 켜고 잠시 정차했다 출발한다
const TRUCK_COUNT = 3;
const TRUCK_LEN = 0.88, TRUCK_WID = 0.34;
const TRUCK_MAX_SPEED = 3.5;
const TRUCK_CAB_COLORS = [0x1c5db5, 0xf3f5f8, 0x23529c]; // 포터 블루·화이트
const TRUCK_STRIPE_COLORS = [0x1b66c9, 0xe05a1e, 0x1d8a4e]; // 택배 탑 옆 띠 색
const VEHICLE_SPAWN_MIN = 14; // 월드 단위 — 캐릭터 바로 앞에서 불쑥 생기지 않게
const VEHICLE_SPAWN_MAX = 38;
const VEHICLE_DESPAWN = 48;
const CAR_LEN = 0.8, CAR_WID = 0.34;
const BUS_LEN = 1.7, BUS_WID = 0.4;
const CAR_MAX_SPEED = 4.2; // 월드/초 (캐릭터 걷기 3, 뛰기 7.5)
const BUS_MAX_SPEED = 3.2;
const BUS_ROAD_MIN_WIDTH = 13; // 버스가 다니는 큰길
const CAR_ACCEL = 2.2, CAR_DECEL = 5.5;
// 한국 도로 비율에 맞춘 단순 색상 구성: 흰색 60% · 회색 20% · 검정 20%
const CAR_COLORS = [
  0xf5f5f3, 0xf2f2f0, 0xeeeff1, 0xf6f6f4, 0xf1f2f4, 0xf4f4f2, // 흰색 60%
  0x9ca2aa, 0x70767f, // 회색 20%
  0x25282d, 0x1c1f24, // 검정 20%
];
// busline.csv를 불러오지 못했을 때만 쓰는 기본 버스 목록
const DEFAULT_BUS_TYPES = [
  { key: "seongdong01", model: "models/bus_성동01.glb", fallbackModel: "models/bus_성동01.glb", label: "성동01" },
  { key: "seongdong02", model: "models/bus_성동02.glb", fallbackModel: "models/bus_성동01.glb", label: "성동02" },
  { key: "seongdong03-2", model: "models/bus_성동03-2.glb", fallbackModel: "models/bus_성동01.glb", label: "성동03-2" },
  { key: "241", model: "models/bus_241.glb", fallbackModel: "models/bus_241.glb", label: "241" },
];
// busline.csv 1행의 노선번호 순서대로 채워지는 실제 버스 정의 목록
let busDefs = DEFAULT_BUS_TYPES.slice();
let busModelCache = {}; // modelPath → 로드된 원본 Object3D(scene에 직접 넣지 않고 버스마다 clone)
const busModelRequested = new Set();
const busModelFailed = new Set();
function initBusDefsFromCsv() {
  if (busRoutes.size > 0) {
    busDefs = [...busRoutes.keys()].map((busNo) => {
      const bi = busInfoByNo.get(busNo);
      const fallbackModel = bi?.type === "간선" ? "models/bus_241.glb" : "models/bus_성동01.glb";
      return {
        key: busNo,
        label: busNo,
        model: `models/bus_${busNo}.glb`,
        fallbackModel,
      };
    });
  } else {
    busDefs = DEFAULT_BUS_TYPES.slice();
  }
}
function loadBusModelPath(path, onFail) {
  if (!path || busModelRequested.has(path)) return;
  busModelRequested.add(path);
  gltfLoader.load(
    `${path}?v=${ASSET_VERSION}`,
    (gltf) => {
      const model = gltf.scene;
      model.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
      busModelCache[path] = model;
    },
    undefined,
    () => {
      busModelFailed.add(path);
      onFail?.();
    }
  );
}
function loadBusModels() {
  busDefs.forEach((def) => {
    loadBusModelPath(def.model, () => {
      if (def.fallbackModel && def.fallbackModel !== def.model) loadBusModelPath(def.fallbackModel);
    });
  });
}
function ensureBusVisual(car) {
  if (car.model || car.type !== "bus") return;
  const def = car.scriptDef ?? (car.isAltima ? ALTIMA_DEF : car.isShuttle ? SHUTTLE_DEF : busDefs[car.busType]);
  if (!def) return;
  const base = busModelCache[def.model] || (busModelFailed.has(def.model) ? busModelCache[def.fallbackModel] : null);
  if (!base) return;
  let model = base.clone(true);
  if (def.fit && base === busModelCache[def.model]) {
    // 모델 자체 방향·크기가 다른 차와 달라서(알티마: 길이가 X축, 앞 = -X, 1.9m, 원점이 차체 가운데)
    // 안쪽에서 앞 = +Z·길이 fit.len(m)·바퀴 밑 = y 0으로 맞춘 뒤 바깥 묶음에 넣는다(바깥은 주행 위치·방향만 받는다)
    const inner = model;
    inner.rotation.y = def.fit.rotY;
    inner.updateMatrixWorld(true);
    let bb = new THREE.Box3().setFromObject(inner);
    const len = Math.max(bb.max.x - bb.min.x, bb.max.z - bb.min.z) || 1;
    inner.scale.multiplyScalar(def.fit.len / len);
    inner.updateMatrixWorld(true);
    bb = new THREE.Box3().setFromObject(inner);
    inner.position.set(-(bb.min.x + bb.max.x) / 2, -bb.min.y, -(bb.min.z + bb.max.z) / 2);
    model = new THREE.Group();
    model.add(inner);
  }
  if (def.tint != null) {
    model.traverse((o) => {
      if (o.isMesh) { o.material = o.material.clone(); o.material.color.setHex(def.tint); }
    });
  }
  model.scale.setScalar(WORLD_SCALE);
  model.visible = false;
  model.rotation.order = "YXZ";
  scene.add(model);
  car.model = model;
  car.visBox = measureVehicleBox(model);
}
function measureVehicleBox(model) {
  model.updateMatrixWorld(true);
  const bb = new THREE.Box3().setFromObject(model);
  if (!Number.isFinite(bb.min.x) || !Number.isFinite(bb.max.x)) {
    return { hw: 0.16, h: 0.28, frontZ: 0.4, rearZ: -0.4 };
  }
  return {
    hw: Math.max(0.09, (bb.max.x - bb.min.x) * 0.5),
    h: Math.max(0.16, bb.max.y),
    frontZ: bb.max.z,
    rearZ: bb.min.z,
  };
}
// 실제 차종 glb(순백/페인트마스크 베이스 1개씩) — 차마다 매번 새로 불러오면 같은 텍스처·지오메트리가 메모리에
// 중복 쌓이니, 차종당 딱 한 번만 불러와 carModelCache에 원본으로만 갖고 있고(scene에는 안 넣음)
// 차 하나하나는 그 원본을 clone()해서 쓴다 — VRAM은 차 대수와 무관하게 차종 수만큼만 고정된다.
const CAR_MODEL_TYPES = [
  "ray", "sorento", "avante", "granduer", "k3",
  "palisade", "benz_cclass", "gv80", "g90", "tesla_models", "bmw_530i", "bmw_m5",
  "santafe", "ioniq5", "beetle", "minicooper", "volkswagen", "sedan",
]; // 일반 승용차 — 중복 없이 골고루 배정해 모든 차종이 다양한 색으로 도로에 등장한다
const CAR_MODEL_FILES = {
  ray: "models/car_ray.glb",
  sorento: "models/car_sorento.glb",
  avante: "models/car_avante.glb",
  granduer: "models/car_granduer.glb",
  k3: "models/car_k3.glb",
  palisade: "models/car_palisade.glb",
  benz_cclass: "models/car_benz_cclass.glb",
  gv80: "models/car_gv80.glb",
  g90: "models/car_g90.glb",
  tesla_models: "models/car_tesla_models.glb",
  bmw_530i: "models/car_bmw_530i.glb",
  bmw_m5: "models/car_bmw_m5.glb",
  police: "models/car_police.glb", // 경찰차는 원색 도장만 사용(색상 변경 제외)
  taxi: "models/car_taxi.glb",
  santafe: "models/car_santafe.glb",
  ioniq5: "models/car_ioniq5.glb",
  beetle: "models/car_beetle.glb",
  minicooper: "models/car_minicooper.glb",
  volkswagen: "models/car_volkswagen.glb",
  sedan: "models/car_sedan.glb",
  ferrari: "models/car_ferrari.glb", // 가끔만 등장(FERRARI_CHANCE)
  truck_box: "models/car_boxtruck.glb", // 냉동 탑차(택배 트럭 자리)
  truck_cargo: "models/car_cargotruck.glb", // 중형 카고 탑차(택배 트럭 자리)
};
// 원래 색이 칠해진 차종 — 텍스처 색 그대로 쓰고(도색 안 함), 멀리서 보이는 단순형 차는 이 색으로 칠한다
const CAR_FIXED_PAINT = {
  beetle: 0xe8d870, minicooper: 0x2456b8, ioniq5: 0x6f9fd0,
  volkswagen: 0x9a7a20, sedan: 0x4a525c, ferrari: 0xe0d4d0,
};
const FERRARI_CHANCE = 0.4; // 한 판에 페라리가 나올 확률(나와도 한 대)
const TRUCK_GLB_KEYS = ["truck_box", "truck_cargo"];
// ── 차 상세도(LOD) — 실제 차종 모델(삼각형 1.2만)은 카메라에 가까운 몇 대만, 나머지는 예전 단순형(250개) ──
// 멀리 있는 차는 화면에서 몇 픽셀이라 차종 구분이 안 된다. 색·크기·불빛(제동등·깜빡이)은 단순형에도 그대로 나온다.
const CAR_DETAIL_NEAR = 5; // 실제 모델로 그리는 최대 대수
const CAR_DETAIL_RANGE = 7; // 이 거리(월드, 약 47m) 안쪽만
const CAR_LOD_PROXY = { palisade: "sorento", gv80: "sorento", santafe: "sorento" }; // 그 밖의 무거운 차종은 avante
const CAR_LIGHT_KEYS = new Set(["ray", "sorento", "avante", "taxi"]); // 원래 단순형 — 바꿀 필요 없다
function carProxyKey(carKey) {
  if (CAR_LIGHT_KEYS.has(carKey) || carKey === "truck") return null;
  return CAR_LOD_PROXY[carKey] || "avante";
}
const CAR_MODEL_VERSION = "20261216a"; // 차종 GLB만 갱신해 지형 캐시는 유지한다
const OPTIONAL_VEHICLE_GLBS = {
  truck: "models/car_truck.glb", // 사용자가 나중에 택배 탑차 GLB를 넣으면 자동으로 교체된다
};
const TAXI_CHANCE = 0.16; // 승용차 슬롯 중 택시 비율(대략 6대 중 1대)
const TAXI_COLORS = [0xf6f6f4, 0xf06522, 0xd4d8de, 0x1b1c1f]; // 화이트·서울 해치 주황·실버·모범 검정
let carModelCache = {}; // key -> 로드된 원본 Object3D(절대 scene에 안 넣는다)
const carModelFailed = new Set(); // 못 불러온 차종 — 택배차는 이때 절차적 모델로 대신한다
function loadCarModels() {
  Object.entries(CAR_MODEL_FILES).forEach(([key, path]) => {
    gltfLoader.load(
      `${path}?v=${CAR_MODEL_VERSION}`,
      (gltf) => {
        const model = gltf.scene;
        // 차는 그림자 지도에 안 그린다 — 차 밑 원형 그림자(shadow 인스턴스)가 이미 있어서, 1.2만 삼각형짜리
        // 차체를 그림자용으로 한 번 더 그리는 값에 비해 보이는 차이가 거의 없다
        model.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; } });
        carModelCache[key] = model;
      },
      undefined,
      (err) => { carModelFailed.add(key); console.warn(`차종 glb(${key})를 못 불러왔다`, err); }
    );
  });
  Object.entries(OPTIONAL_VEHICLE_GLBS).forEach(([key, path]) => {
    gltfLoader.load(
      `${path}?v=${CAR_MODEL_VERSION}`,
      (gltf) => {
        const model = gltf.scene;
        model.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
        carModelCache[key] = model;
      },
      undefined,
      () => { /* 선택 GLB 없으면 절차적 모델로 즉시 표시 */ }
    );
  });
}
// 한국형 1톤 택배 탑차(포터/봉고 스타일) 절차적 모델 — models/car_truck.glb가 없을 때 바로 사용 (총 3대라 초경량)
function makeTruckSideTexture(stripeHex) {
  const c = document.createElement("canvas");
  c.width = 256; c.height = 128;
  const g = c.getContext("2d");
  g.fillStyle = "#f4f5f7";
  g.fillRect(0, 0, 256, 128);
  g.fillStyle = "#" + stripeHex.toString(16).padStart(6, "0");
  g.fillRect(0, 74, 256, 24);
  g.fillStyle = "#d9dde3";
  g.fillRect(0, 108, 256, 20);
  g.fillStyle = "#ffffff";
  g.font = "bold 20px sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText("택 배", 128, 86);
  // 화물탑 세로 이음선
  g.strokeStyle = "rgba(0,0,0,0.08)";
  g.lineWidth = 2;
  for (let x = 64; x < 256; x += 64) { g.beginPath(); g.moveTo(x, 4); g.lineTo(x, 124); g.stroke(); }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}
function makeDeliveryTruckModel(cabHex, stripeHex) {
  const grp = new THREE.Group();
  const cabMat = new THREE.MeshStandardMaterial({ color: cabHex, roughness: 0.42, metalness: 0.18 });
  const glassMat = new THREE.MeshStandardMaterial({ color: 0x1b2733, roughness: 0.18, metalness: 0.35 });
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x1e2024, roughness: 0.85 });
  const cargoTex = makeTruckSideTexture(stripeHex);
  const cargoSideMat = new THREE.MeshStandardMaterial({ map: cargoTex, roughness: 0.65 });
  const cargoPlainMat = new THREE.MeshStandardMaterial({ color: 0xf4f5f7, roughness: 0.68 });
  const cargoRearMat = new THREE.MeshStandardMaterial({ color: 0xe6e9ee, roughness: 0.72 });
  // 단위: raw m (외부에서 WORLD_SCALE 곱함) — 길이 약 5.4m, 폭 1.95m, 높이 2.45m
  const addBox = (w, h, d, x, y, z, mat) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
    m.position.set(x, y, z);
    m.castShadow = true; m.receiveShadow = true;
    grp.add(m);
  };
  // 하부 프레임 + 범퍼
  addBox(1.88, 0.35, 5.1, 0, 0.45, 0, darkMat);
  addBox(1.94, 0.3, 0.25, 0, 0.5, 2.55, darkMat);
  // 앞 운전석 캐빈 (+Z 앞쪽)
  addBox(1.86, 1.48, 1.55, 0, 1.32, 1.72, cabMat);
  // 앞유리 + 측면 유리
  addBox(1.74, 0.62, 0.08, 0, 1.62, 2.48, glassMat);
  addBox(1.9, 0.56, 0.95, 0, 1.62, 1.75, glassMat);
  // 뒤 화물탑 (탑차 박스)
  const cargo = new THREE.Mesh(
    new THREE.BoxGeometry(1.98, 1.88, 3.35),
    [cargoSideMat, cargoSideMat, cargoPlainMat, darkMat, cargoPlainMat, cargoRearMat]
  );
  cargo.position.set(0, 1.56, -0.78);
  cargo.castShadow = true; cargo.receiveShadow = true;
  grp.add(cargo);
  // 바퀴 4개
  const wGeo = new THREE.CylinderGeometry(0.36, 0.36, 0.26, 12);
  wGeo.rotateZ(Math.PI / 2);
  for (const [wx, wz] of [[-0.92, 1.68], [0.92, 1.68], [-0.92, -1.42], [0.92, -1.42]]) {
    const w = new THREE.Mesh(wGeo, darkMat);
    w.position.set(wx, 0.36, wz);
    w.castShadow = true;
    grp.add(w);
  }
  return grp;
}
// 차체 자체 발광(헤드라이트·테일라이트/브레이크등·깜빡이) + 페인트 마스크 통합 셰이더(추가 드로우콜 0)
// - 페인트 마스크 알파(baseColorTexture.a)가 있으면 휠·유리·램프·번호판은 원래 색을 유지하고 도장면만 차 색으로 바꾼다.
// - 앞/뒤 램프 위치의 실제 차체 텍스처 픽셀을 그대로 발광(emissive)시켜 차종 고유의 램프 디자인을 살린다.
function applyCarSurfaceShader(mat, mesh, usePaintMask, lampUniform) {
  if (mesh?.geometry && !mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
  const bb = mesh?.geometry?.boundingBox;
  const bbMin = bb ? bb.min.clone() : new THREE.Vector3(-1, 0, -2.5);
  const bbSize = bb ? new THREE.Vector3().subVectors(bb.max, bb.min) : new THREE.Vector3(2, 1.5, 5);
  const bbInvSize = new THREE.Vector3(
    1 / Math.max(1e-4, bbSize.x),
    1 / Math.max(1e-4, bbSize.y),
    1 / Math.max(1e-4, bbSize.z)
  );
  mat.onBeforeCompile = (shader) => {
    shader.uniforms.uCarBbMin = { value: bbMin };
    shader.uniforms.uCarBbInvSize = { value: bbInvSize };
    shader.uniforms.uLampState = lampUniform;
    shader.vertexShader = shader.vertexShader
      .replace(
        "#include <common>",
        `#include <common>
        uniform vec3 uCarBbMin;
        uniform vec3 uCarBbInvSize;
        varying vec3 vCarNormPos;
        varying vec3 vCarLocalN;`
      )
      .replace(
        "#include <begin_vertex>",
        `#include <begin_vertex>
        vCarNormPos = ( position - uCarBbMin ) * uCarBbInvSize;
        vCarLocalN = normalize( normal );`
      );
    shader.fragmentShader = shader.fragmentShader
      .replace(
        "#include <common>",
        `#include <common>
        uniform vec4 uLampState;
        varying vec3 vCarNormPos;
        varying vec3 vCarLocalN;`
      )
      .replace(
        "#include <map_fragment>",
        `vec4 carTexSample = vec4( 1.0 );
        float carPaintMask = 0.0;
        #ifdef USE_MAP
          vec4 sampledDiffuseColor = texture2D( map, vMapUv );
          carTexSample = sampledDiffuseColor;
          ${usePaintMask
            ? `carPaintMask = smoothstep( 0.05, 0.95, sampledDiffuseColor.a );
               diffuseColor.rgb = sampledDiffuseColor.rgb * mix( vec3( 1.0 ), diffuseColor.rgb, carPaintMask );`
            : `diffuseColor *= sampledDiffuseColor;`}
        #endif`
      )
      .replace(
        "#include <emissivemap_fragment>",
        `#include <emissivemap_fragment>
        {
          float cx = abs( vCarNormPos.x - 0.5 );
          float yN = vCarNormPos.y;
          float zN = vCarNormPos.z;
          // 1) 뒤 테일라이트 · 브레이크등: 실제 차체 텍스처의 빨간 램프 픽셀만 그대로 발광
          float rearZone = ( 1.0 - smoothstep( 0.08, 0.16, zN ) )
            * smoothstep( -0.15, -0.45, vCarLocalN.z )
            * smoothstep( 0.22, 0.28, yN ) * ( 1.0 - smoothstep( 0.62, 0.72, yN ) );
          float redness = carTexSample.r - max( carTexSample.g, carTexSample.b );
          float redLamp = smoothstep( 0.06, 0.20, redness ) * rearZone;
          totalEmissiveRadiance += vec3( 0.95, 0.06, 0.03 ) * redLamp * ( uLampState.x * 0.55 );
          totalEmissiveRadiance += vec3( 2.35, 0.10, 0.04 ) * redLamp * uLampState.y;

          // 2) 앞 헤드라이트 · 주간주행등(DRL): 좌우 헤드라이트 렌즈 영역(그릴·번호판 제외)
          float frontFace = smoothstep( 0.82, 0.90, zN ) * smoothstep( 0.15, 0.45, vCarLocalN.z );
          float headPocket = smoothstep( 0.23, 0.30, cx ) * ( 1.0 - smoothstep( 0.44, 0.49, cx ) )
            * smoothstep( 0.26, 0.33, yN ) * ( 1.0 - smoothstep( 0.48, 0.56, yN ) );
          float lensWeight = ${usePaintMask ? "mix( 0.18, 1.0, 1.0 - carPaintMask )" : "smoothstep( 0.10, 0.32, dot( carTexSample.rgb, vec3( 0.299, 0.587, 0.114 ) ) )"};
          float headLamp = frontFace * headPocket * lensWeight;
          totalEmissiveRadiance += vec3( 2.15, 2.04, 1.72 ) * headLamp * uLampState.x;
          totalEmissiveRadiance += vec3( 0.45, 0.48, 0.52 ) * headLamp * ( 1.0 - uLampState.x ) * 0.32;

          // 3) 방향지시등 · 비상등: 좌(+X)·우(-X) 앞뒤 코너 램프
          float cornerY = smoothstep( 0.24, 0.30, yN ) * ( 1.0 - smoothstep( 0.52, 0.60, yN ) );
          float cornerEnd = max( frontFace, ( 1.0 - smoothstep( 0.08, 0.16, zN ) ) * smoothstep( -0.15, -0.45, vCarLocalN.z ) );
          float leftCorner = smoothstep( 0.78, 0.88, vCarNormPos.x ) * cornerY * cornerEnd;
          float rightCorner = ( 1.0 - smoothstep( 0.12, 0.22, vCarNormPos.x ) ) * cornerY * cornerEnd;
          totalEmissiveRadiance += vec3( 2.3, 1.05, 0.05 ) * ( leftCorner * uLampState.z + rightCorner * uLampState.w ) * mix( 0.35, 1.0, 1.0 - carPaintMask );
        }`
      );
  };
  mat.customProgramCacheKey = () => (usePaintMask ? "car-paint-lamp-v2" : "car-lamp-v2");
}

// 야간·해질녘 아스팔트 바닥에 깔리는 부드러운 쌍발 헤드라이트 빛줄기 텍스처
function makeHeadlightBeamTexture() {
  const c = document.createElement("canvas");
  c.width = 256; c.height = 256;
  const g = c.getContext("2d");
  g.clearRect(0, 0, 256, 256);
  // 좌/우 헤드라이트 원뿔형 빔 (아래쪽 y=256이 차 앞범퍼, 위쪽 y=0이 진행방향 앞)
  for (const cx of [78, 178]) {
    g.save();
    g.translate(cx, 252);
    g.scale(0.62, 1.0);
    const grad = g.createRadialGradient(0, 0, 6, 0, -110, 150);
    grad.addColorStop(0.0, "rgba(255, 248, 218, 0.58)");
    grad.addColorStop(0.32, "rgba(255, 244, 205, 0.28)");
    grad.addColorStop(0.70, "rgba(255, 238, 190, 0.08)");
    grad.addColorStop(1.0, "rgba(255, 235, 180, 0.0)");
    g.fillStyle = grad;
    g.beginPath();
    g.moveTo(-26, 0);
    g.lineTo(-105, -248);
    g.lineTo(105, -248);
    g.lineTo(26, 0);
    g.closePath();
    g.fill();
    g.restore();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// 버스·택배차·오토바이 등화용 부드러운 원형 발광 글로우 텍스처 (각진 박스 대신 자연스러운 빛 번짐)
function makeLampGlowTexture() {
  const c = document.createElement("canvas");
  c.width = 64; c.height = 64;
  const g = c.getContext("2d");
  const grad = g.createRadialGradient(32, 32, 2, 32, 32, 30);
  grad.addColorStop(0.0, "rgba(255, 255, 255, 1.0)");
  grad.addColorStop(0.35, "rgba(255, 255, 255, 0.72)");
  grad.addColorStop(0.7, "rgba(255, 255, 255, 0.20)");
  grad.addColorStop(1.0, "rgba(255, 255, 255, 0.0)");
  g.fillStyle = grad;
  g.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// 차 한 대가 처음 등장할 때 딱 한 번만 원본을 clone()해 자기 몸체(car.model)로 삼고, 재질도
// clone()해서 색을 입힌다(원본 재질을 직접 바꾸면 같은 차종 전부가 같이 바뀐다). 한 번 만든
// model은 재스폰 때도 그대로 재사용 — 매번 다시 만들지 않는다.
function ensureCarVisual(car) {
  if (car.type === "car") { ensureCarLodModels(car); return; }
  if (car.model || car.type !== "truck") return;
  let model = null;
  if (car.type === "truck") {
    const base = carModelCache[car.carKey] || carModelCache.truck;
    if (base) {
      model = base.clone(true);
    } else if (CAR_MODEL_FILES[car.carKey] && !carModelFailed.has(car.carKey)) {
      return; // 실제 트럭 GLB를 아직 불러오는 중 — 다 오면 그걸로 만든다
    } else {
      model = makeDeliveryTruckModel(car.color, car.stripeColor || TRUCK_STRIPE_COLORS[0]);
    }
  } else {
    ensureCarLodModels(car);
    return;
  }
  model.scale.setScalar(WORLD_SCALE);
  model.visible = false;
  model.rotation.order = "YXZ";
  scene.add(model);
  car.model = model;
  car.visBox = measureVehicleBox(model);
}

// 승용차 한 대의 모델 만들기 — 무거운 차종이면 실제 모델(modelHi)과 단순형(modelLo) 두 벌을 만들어 두고
// 매 프레임 updateCarLod가 가까운 몇 대만 실제 모델로 보여 준다. 두 벌은 불빛 상태(lampUniform)를 함께 쓴다.
function makeCarModelFrom(car, key) {
  const base = carModelCache[key];
  if (!base) return null;
  const model = base.clone();
  if (!car.lampUniform) car.lampUniform = { value: new THREE.Vector4(0, 0, 0, 0) };
  const isPolice = car.carKey === "police";
  const keepPaint = isPolice || CAR_FIXED_PAINT[key] !== undefined; // 원색 차종 실제 모델은 도색 안 함
  model.traverse((o) => {
    if (o.isMesh) {
      o.material = o.material.clone();
      o.material.color.setHex(keepPaint ? 0xffffff : car.color);
      const hasPaintMask = !keepPaint && (o.material.userData?.paintMaskAlpha || /PaintMask/i.test(o.material.name || ""));
      applyCarSurfaceShader(o.material, o, hasPaintMask, car.lampUniform);
    }
  });
  model.scale.setScalar(WORLD_SCALE);
  model.visible = false;
  model.rotation.order = "YXZ";
  scene.add(model);
  return { model, box: measureVehicleBox(model) };
}
function ensureCarLodModels(car) {
  const proxyKey = carProxyKey(car.carKey);
  if (!car.modelHi) {
    const hi = makeCarModelFrom(car, car.carKey);
    if (hi) { car.modelHi = hi.model; car.boxHi = hi.box; }
  }
  if (proxyKey && !car.modelLo) {
    const lo = makeCarModelFrom(car, proxyKey);
    if (lo) { car.modelLo = lo.model; car.boxLo = lo.box; }
  }
  // 아직 정해지지 않았으면 있는 것부터 쓴다(정확한 선택은 updateCarLod가 한다)
  if (!car.model) {
    const useHi = car.modelHi && (!car.modelLo || car.lodHi);
    car.model = useHi ? car.modelHi : (car.modelLo || null);
    car.visBox = useHi ? car.boxHi : car.boxLo;
  }
}
// 카메라에 가까운 CAR_DETAIL_NEAR대만 실제 모델로 — 이미 실제 모델인 차는 조금 유리하게 쳐서(0.8배)
// 경계에서 두 차가 번갈아 바뀌며 깜빡이지 않게 한다
const _carLodList = [];
function updateCarLod() {
  if (!camera) return;
  const cp = camera.position;
  _carLodList.length = 0;
  for (const car of cars) {
    if (car.type !== "car" || !car.active || !car.modelLo) continue;
    let d = Math.hypot(car.x - cp.x, car.z - cp.z);
    if (car.lodHi) d *= 0.8;
    if (d < CAR_DETAIL_RANGE) _carLodList.push([d, car]);
    else car.lodHi = false;
  }
  _carLodList.sort((a, b) => a[0] - b[0]);
  _carLodList.forEach(([, car], i) => { car.lodHi = i < CAR_DETAIL_NEAR; });
  for (const car of cars) {
    if (car.type !== "car" || !car.modelLo) continue;
    const useHi = car.lodHi && car.modelHi;
    const want = useHi ? car.modelHi : car.modelLo;
    if (car.model !== want) {
      if (car.model) car.model.visible = false;
      car.model = want;
      car.visBox = useHi ? car.boxHi : car.boxLo;
    }
  }
}
let carRoads = null; // 도로별 정보(차가 달릴 수 있는 도로만 drivable)
let carNodes = null;
let cars = []; // 차·버스 모두(type: "car" | "bus")
let carMeshes = null;
let carRespawnTimer = 0;

function polyPointAt(pts, cum, s) {
  const L = cum[cum.length - 1];
  s = Math.max(0, Math.min(L, s));
  let i = 0;
  while (i < pts.length - 2 && cum[i + 1] < s) i++;
  const len = cum[i + 1] - cum[i] || 1e-6;
  const t = (s - cum[i]) / len;
  const dx = (pts[i + 1][0] - pts[i][0]) / len, dz = (pts[i + 1][1] - pts[i][1]) / len;
  return { x: pts[i][0] + dx * len * t, z: pts[i][1] + dz * len * t, dx, dz };
}
// polyPointAt과 같은 자리(x,z)를 주지만, 진행방향(dx,dz)만 양옆 구간 방향과 부드럽게 섞는다 — 여러 점으로
// 그려진 도로(완만한 곡선을 표현한 폴리라인)가 정점을 지날 때 차체(그리고 탑승 중 카메라)가 한 프레임만에
// 홱 꺾이는 대신 정점 앞뒤 BLEND 거리 안에서 자연스럽게 돈다. 차량의 "보이는 방향"에만 쓰고, 도로 표면
// 메시·신호등·표지판 배치 등 다른 곳은 그대로 polyPointAt(정확한 구간 방향)을 쓴다.
function polyDirSmoothAt(pts, cum, s) {
  const L = cum[cum.length - 1];
  s = Math.max(0, Math.min(L, s));
  let i = 0;
  while (i < pts.length - 2 && cum[i + 1] < s) i++;
  const len = cum[i + 1] - cum[i] || 1e-6;
  const t = (s - cum[i]) / len;
  const x = pts[i][0] + ((pts[i + 1][0] - pts[i][0]) / len) * len * t;
  const z = pts[i][1] + ((pts[i + 1][1] - pts[i][1]) / len) * len * t;
  const dx0 = (pts[i + 1][0] - pts[i][0]) / len, dz0 = (pts[i + 1][1] - pts[i][1]) / len;
  const BLEND = 1.5; // m, 정점 앞뒤로 이 거리 안에서 섞는다
  let dx = dx0, dz = dz0;
  const distToEnd = len * (1 - t), distToStart = len * t;
  if (i < pts.length - 2 && distToEnd < BLEND) {
    const len2 = cum[i + 2] - cum[i + 1] || 1e-6;
    const dx1 = (pts[i + 2][0] - pts[i + 1][0]) / len2, dz1 = (pts[i + 2][1] - pts[i + 1][1]) / len2;
    const k = 0.5 * (1 - distToEnd / BLEND);
    dx = dx0 * (1 - k) + dx1 * k; dz = dz0 * (1 - k) + dz1 * k;
  } else if (i > 0 && distToStart < BLEND) {
    const lenPrev = cum[i] - cum[i - 1] || 1e-6;
    const dxP = (pts[i][0] - pts[i - 1][0]) / lenPrev, dzP = (pts[i][1] - pts[i - 1][1]) / lenPrev;
    const k = 0.5 * (1 - distToStart / BLEND);
    dx = dx0 * (1 - k) + dxP * k; dz = dz0 * (1 - k) + dzP * k;
  }
  const dl = Math.hypot(dx, dz) || 1;
  return { x, z, dx: dx / dl, dz: dz / dl };
}

function buildCarNetwork() {
  carRoads = ROAD_SEGMENTS.map((seg, i) => {
    const pts = roadPolyline(seg);
    const cum = [0];
    for (let k = 1; k < pts.length; k++) cum.push(cum[k - 1] + Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]));
    const L = cum[cum.length - 1];
    const w = seg.width;
    const look = roadLook(seg);
    const za = intersectionZoneIndexRaw(pts[0][0], pts[0][1]);
    const zb = intersectionZoneIndexRaw(pts[pts.length - 1][0], pts[pts.length - 1][1]);
    const enclosedInZone = za >= 0 && za === zb;
    // 8m 이상 자동차 도로(보행용 도로 및 교차로 구역 안에 완전히 들어간 짧은 연결 토막은 차가 별도로 안 다님)
    // (일방통행 진입로·진출로는 폭이 좁아도(3.5m 이상) 차가 다닌다)
    const drivable = !enclosedInZone && L > 4 && (w >= 8 || (look.oneway && w >= 3.5)) && look.kind !== "walk" && look.perDir >= 1;
    // 양 끝 교차로 구간 길이(차가 그 앞에서 꺾기 시작)
    let gapA = 0, gapB = 0;
    ((roadMarkings.junctionGaps || roadMarkings.gaps)[i] || []).forEach(([g0, g1]) => {
      if (g0 <= 0.01) gapA = Math.max(gapA, Math.min(L, g1));
      if (g1 >= L - 0.01) gapB = Math.max(gapB, L - Math.max(0, g0));
    });
    if (gapA + gapB > L * 0.9) { gapA = Math.min(gapA, L * 0.45); gapB = Math.min(gapB, L * 0.45); }
    // 진행 방향 오른쪽 차로들의 중심(raw) — 왕복 차로 수(lanes)를 반으로 나눠 한 방향 차로마다 하나
    const lanes = [];
    // 일방통행이면 길 전체 폭을 차로로 나눈다(왼쪽부터 — 마지막이 가장 오른쪽 = 버스가 서는 차로)
    const oneway = look.oneway || 0;
    for (let k = 0; k < Math.max(1, look.perDir); k++) lanes.push(oneway ? -w / 2 + (k + 0.5) * look.laneW : (k + 0.5) * look.laneW);
    // 고가도로(다리 포함)는 차가 지형 대신 상판 높이를 달린다(s → 월드 높이)
    const deck = isDeckRoad(seg) ? bridgeDeckYFn(seg, L) : null;
    // 어린이 보호구역에서는 천천히(시속 30km 느낌), 고속화도로는 조금 빠르게
    const speedFactor = look.kind === "school" ? SCHOOL_SPEED_FACTOR : look.kind === "expressway" ? 1.35 : 1;
    return { i, pts, cum, L, w, drivable, gapA, gapB, lanes, oneway, deck, speedFactor };
  });
  // 도로 끝 → 교차로(노드)
  const ends = [];
  carRoads.forEach((r) => {
    if (!r.drivable) return;
    // 진출입로(ramp) 끝에 nodeA·nodeB가 있으면 그 끝은 실제 끝점이 아니라 본선 위 그 점(본선 구간이 끝나는 자리)에 붙는다
    const sg = ROAD_SEGMENTS[r.i];
    const [xa, za] = rampNodePoint(sg, "a") || r.pts[0];
    const [xb, zb] = rampNodePoint(sg, "b") || r.pts[r.pts.length - 1];
    ends.push({ i: r.i, which: "a", x: xa, z: za, zone: intersectionZoneIndexRaw(xa, za) });
    ends.push({ i: r.i, which: "b", x: xb, z: zb, zone: intersectionZoneIndexRaw(xb, zb) });
  });
  carNodes = new Map();
  const used = new Set();
  ends.forEach((e, k) => {
    if (used.has(k)) return;
    const members = [e];
    used.add(k);
    ends.forEach((o, m) => {
      if (used.has(m)) return;
      const sameZone = e.zone >= 0 && o.zone === e.zone;
      if (sameZone || Math.hypot(o.x - e.x, o.z - e.z) < JOIN_RAW) { members.push(o); used.add(m); }
    });
    const node = { members };
    members.forEach((m) => carNodes.set(`${m.i}:${m.which}`, node));
  });
  buildBusStops();
}

// ── 버스정류장: 유형이 "버스정류장"인 장소를 가장 가까운 찻길에 붙인다 — 정류장이 진행 방향 오른쪽(인도 쪽)에
// 오는 방향으로 달리는 버스는 정류장 앞에 서서 몇 초 기다렸다가(사람이 타고 내리는 시간) 다시 출발한다 ──
const BUS_STOP_ATTACH_RAW = 30; // 정류장에서 이 거리(raw m) 안의 찻길에만 붙인다
const BUS_DWELL_MIN = 4, BUS_DWELL_MAX = 7; // 정류장에 서 있는 시간(초)
let busStopsBySeg = new Map(); // 도로 번호 → [{ seg, s, dir, place, stopId }]
let busStopById = new Map(); // 5자리 stopId → { seg, s, dir, place, stopId }
function buildBusStops() {
  busStopsBySeg = new Map();
  busStopById = new Map();
  PLACES.forEach((place) => {
    if (place.type !== "버스정류장") return;
    let best = null;
    carRoads.forEach((r) => {
      if (!r.drivable) return;
      const q = nearestOnRawPolyline(r.pts, r.cum, place.x, place.z);
      // 도로 끝 교차로 구간 안이면 버스가 서기 어려우니 그 바로 바깥으로
      const s = Math.max(r.gapA + 3, Math.min(r.L - r.gapB - 3, q.s));
      if (r.L - r.gapA - r.gapB < 8) return;
      const d = q.dist - r.w / 2;
      if (d < BUS_STOP_ATTACH_RAW && (!best || d < best.d || (Math.abs(d - best.d) < 2 && r.w > best.r.w))) best = { r, q, s, d };
    });
    if (!best) return;
    // 정류장이 도로 중심선의 어느 쪽인가 → 그쪽이 오른쪽이 되는 진행 방향
    const side = (place.x - best.q.x) * -best.q.dz + (place.z - best.q.z) * best.q.dx; // dir=+1 기준 오른쪽(-dz, dx)이면 양수
    const dir = side >= 0 ? 1 : -1;
    const stopId = place.stopId != null ? normalizeStopId(place.stopId) : "";
    const entry = { seg: best.r.i, s: best.s, dir, place, stopId };
    if (!busStopsBySeg.has(best.r.i)) busStopsBySeg.set(best.r.i, []);
    busStopsBySeg.get(best.r.i).push(entry);
    if (stopId && !busStopById.has(stopId)) busStopById.set(stopId, entry);
  });
}

// busline.csv의 2행~마지막행 순서에서 지도에 실제로 놓인 정류장만 추린다(중간 번호가 없으면 다음 번호로).
function buildBusRouteStops(busNo) {
  const ids = busRoutes.get(busNo) || [];
  const placed = [];
  for (const sid of ids) {
    const st = busStopById.get(sid);
    if (!st) continue;
    if (!placed.length || placed[placed.length - 1].stopId !== sid) placed.push(st);
  }
  // 순환 노선 마지막 행이 시작 정류장과 같으면 한 번만 정차하고 곧바로 다음 바퀴로 잇는다
  if (placed.length > 1 && placed[0].stopId === placed[placed.length - 1].stopId) placed.pop();
  return placed;
}

// ── 학원 하원버스 ──
// 학원 수업이 끝나고 "하원버스 타고 집으로"를 고르면(main.js) 바로 집으로 순간이동하지 않고, 학원 앞 찻길에 하원버스가
// 서고 → 자동으로 타서 → 도로를 따라(시내버스와 같은 최단 경로) 우리집 앞까지 달려가 → 내리면 집으로 들어간다.
// 노선은 학원↔집 전용(중간 정류장 없음). 모델은 models/bus_academy.glb(없으면 성동01 마을버스 모양으로 대신).
const SHUTTLE_DEF = { key: "academy_shuttle", label: "학원버스", model: "models/bus_academy.glb", fallbackModel: "models/bus_성동01.glb" };
// 부모님 차(닛산 알티마) — 버스보다 작아서 길이·폭을 따로 준다
const ALTIMA_DEF = { key: "altima", label: "부모님 차", model: "models/car_altima.glb", fallbackModel: "models/car_avante.glb", fit: { rotY: Math.PI / 2, len: 4.8 } };
// 재이 엄마 차 — 일반 승용차(쏘렌토). 거리 차와 같은 모델이라 방향·크기 맞춤이 필요 없고, 순백 원본이라 색만 입힌다.
const JAEI_MOM_CAR_DEF = { key: "jaeiMom", label: "재이 엄마 차", model: "models/car_sorento.glb", fallbackModel: "models/car_avante.glb", tint: 0x8d96a3 };
const ALTIMA_LEN = 0.72, ALTIMA_WID = 0.3;
let shuttleResolve = null;
// (raw x, z) 가까운 찻길 위 임시 정류장 — 정류장이 진행 방향 오른쪽(인도 쪽)이 되는 방향으로
function makeShuttleStop(rawX, rawZ, name) {
  let best = null;
  carRoads.forEach((r) => {
    if (!r.drivable || r.L - r.gapA - r.gapB < 8) return;
    const q = nearestOnRawPolyline(r.pts, r.cum, rawX, rawZ);
    const d = q.dist - r.w / 2;
    if (d < 80 && (!best || d < best.d)) best = { r, q, d };
  });
  if (!best) return null;
  const { r, q } = best;
  const sv = Math.max(r.gapA + 3, Math.min(r.L - r.gapB - 3, q.s));
  const side = (rawX - q.x) * -q.dz + (rawZ - q.z) * q.dx;
  return { seg: r.i, s: sv, dir: side >= 0 ? 1 : -1, stopId: "", place: { x: rawX, z: rawZ, name, stopId: null } };
}
window.startAcademyShuttleRide = function startAcademyShuttleRide({ academyName = "학원" } = {}) {
  return new Promise((resolve) => {
    const car = cars.find((c) => c.isShuttle);
    const home = PLACES.find((p) => p.home);
    if (!car || !home || !character || !carRoads) { resolve(false); return; }
    const W = WORLD_SCALE;
    const startStop = makeShuttleStop(character.position.x / W, character.position.z / W, academyName);
    const homeStop = makeShuttleStop(home.x, home.z, "우리집");
    if (!startStop || !homeStop || (startStop.seg === homeStop.seg && Math.abs(startStop.s - homeStop.s) < 15)) { resolve(false); return; }
    // 정류장이 오른쪽이 되는 방향이 먼저지만, 그 방향으로 가면 멀리 돌아가야 하면(유턴 금지·일방통행 등) 더 짧은 쪽을 고른다
    const pathLen = (st, hm) => {
      if (!carDirAllowed(st.seg, st.dir) || !carDirAllowed(hm.seg, hm.dir)) return Infinity;
      const path = findBusRoadPath(st.seg, st.dir, st.s, hm);
      if (!path) return Infinity;
      return path.reduce((acc, step) => acc + carRoads[step.seg].L, 0);
    };
    let bestCombo = null;
    for (const sd of [startStop.dir, -startStop.dir]) {
      for (const hd of [homeStop.dir, -homeStop.dir]) {
        const st = { ...startStop, dir: sd }, hm = { ...homeStop, dir: hd };
        const len = pathLen(st, hm) * (sd === startStop.dir ? 1 : 1.25) * (hd === homeStop.dir ? 1 : 1.25);
        if (!bestCombo || len < bestCombo.len) bestCombo = { st, hm, len };
      }
    }
    if (!bestCombo || !isFinite(bestCombo.len)) { resolve(false); return; }
    startStop.dir = bestCombo.st.dir;
    homeStop.dir = bestCombo.hm.dir;
    const r = carRoads[startStop.seg];
    const lane = r.lanes[r.lanes.length - 1];
    const pose = carRoadPose(r, startStop.s, startStop.dir, lane);
    Object.assign(car, {
      active: true, mode: "road", seg: r.i, s: startStop.s, dir: startStop.dir, lane, turn: null,
      x: pose.x, z: pose.z, fx: pose.fx, fz: pose.fz, dwell: 0, speed: 0, maxSpeed: BUS_MAX_SPEED,
      routeStops: [startStop, homeStop], routeStopIdx: 1, lastStop: startStop, routePath: null, routePathIdx: 0,
      shuttleHomeStop: homeStop, shuttleTitle: `${academyName} 하원버스`, awaitingBoard: false, playerRequestedStop: false,
    });
    if (!planBusToCurrentTarget(car) || !car.routePath) { car.active = false; car.routeStops = null; resolve(false); return; }
    shuttleResolve = resolve;
    // 혹시 길이 막혀 못 오면(경로가 꼬이는 등) 8분 뒤에는 그냥 집으로 보낸다
    setTimeout(() => { if (shuttleResolve === resolve) finishAcademyShuttle(car, false); }, 8 * 60 * 1000);
    ensureBusVisual(car);
    window.boardBusNow(car);
    if (busStopBtnEl) busStopBtnEl.hidden = true; // 하원버스는 집 앞에서 자동으로 내린다
    showBusLed(startStop, car);
    showBottomToast(`🚐 ${academyName} 하원버스를 탔어요 — 우리집 앞까지 태워 줘요`, 3200);
  });
};
// ── 부모님 차로 데리러 오기 (닛산 알티마) ──
// 휴대전화로 엄마·아빠에게 "데리러 와 주세요"를 고르면(main.js), 지금 서 있는 자리에서 가장 가까운
// 찻길에 알티마가 와서 선다 → 자동으로 타고 → 도로를 따라 우리집(금호파크힐스) 앞까지 달려가
// → 내리면 집으로 들어간다. 길 찾기·주행은 학원 하원버스와 같은 구조를 그대로 쓴다.
// car: "altima"(부모님 차, 기본) | "jaeiMom"(재이 엄마 차 — 재이를 데려다준 뒤 "네 감사합니다"를 고르면)
window.startParentPickupRide = function startParentPickupRide({ parent = "엄마", car: carKind = "altima" } = {}) {
  return new Promise((resolve) => {
    const car = carKind === "jaeiMom" ? cars.find((c) => c.isJaeiMomCar) : cars.find((c) => c.isAltima);
    const home = PLACES.find((p) => p.home);
    if (!car || !home || !character || !carRoads) { window.__pickupWhy = "차/집/캐릭터 없음"; resolve(false); return; }
    const W = WORLD_SCALE;
    const pickup = makeShuttleStop(character.position.x / W, character.position.z / W, "지금 있는 곳");
    const homeStop = makeShuttleStop(home.x, home.z, "우리집");
    if (!pickup || !homeStop || (pickup.seg === homeStop.seg && Math.abs(pickup.s - homeStop.s) < 15)) { window.__pickupWhy = !pickup ? "근처 찻길 없음" : !homeStop ? "집앞 찻길 없음" : "이미 집 앞"; resolve(false); return; }
    // 하원버스와 같은 규칙: 차를 세우기 좋은 방향이 먼저지만, 그쪽으로 가면 크게 돌아가야 하면 짧은 쪽으로
    const pathLen = (st, hm) => {
      if (!carDirAllowed(st.seg, st.dir) || !carDirAllowed(hm.seg, hm.dir)) return Infinity;
      const path = findBusRoadPath(st.seg, st.dir, st.s, hm);
      if (!path) return Infinity;
      return path.reduce((acc, step) => acc + carRoads[step.seg].L, 0);
    };
    let best = null;
    for (const sd of [pickup.dir, -pickup.dir]) {
      for (const hd of [homeStop.dir, -homeStop.dir]) {
        const st = { ...pickup, dir: sd }, hm = { ...homeStop, dir: hd };
        const len = pathLen(st, hm) * (sd === pickup.dir ? 1 : 1.25) * (hd === homeStop.dir ? 1 : 1.25);
        if (!best || len < best.len) best = { st, hm, len };
      }
    }
    if (!best || !isFinite(best.len)) { window.__pickupWhy = "집까지 길 못 찾음"; resolve(false); return; }
    pickup.dir = best.st.dir;
    homeStop.dir = best.hm.dir;
    const r = carRoads[pickup.seg];
    const lane = r.lanes[r.lanes.length - 1];
    const pose = carRoadPose(r, pickup.s, pickup.dir, lane);
    Object.assign(car, {
      active: true, mode: "road", seg: r.i, s: pickup.s, dir: pickup.dir, lane, turn: null,
      x: pose.x, z: pose.z, fx: pose.fx, fz: pose.fz, dwell: 0, speed: 0, maxSpeed: CAR_MAX_SPEED,
      routeStops: [pickup, homeStop], routeStopIdx: 1, lastStop: pickup, routePath: null, routePathIdx: 0,
      shuttleHomeStop: homeStop, shuttleTitle: `${parent} 차`, busNo: `${parent} 차`,
      awaitingBoard: false, playerRequestedStop: false,
    });
    if (!planBusToCurrentTarget(car) || !car.routePath) { car.active = false; car.routeStops = null; window.__pickupWhy = "경로계획 실패"; resolve(false); return; }
    window.__pickupWhy = "출발";
    shuttleResolve = resolve;
    // 길이 막혀 못 오면 8분 뒤엔 그냥 집으로 보낸다(하원버스와 같은 안전장치)
    setTimeout(() => { if (shuttleResolve === resolve) { window.__pickupWhy = "8분 초과"; finishAcademyShuttle(car, false); } }, 8 * 60 * 1000);
    ensureBusVisual(car);
    window.boardBusNow(car);
    if (busStopBtnEl) busStopBtnEl.hidden = true; // 집 앞에서 자동으로 내린다
    showBottomToast(`🚗 ${josaIGa(parent)} 태워 줘요 — 우리집 앞까지 가요`, 3200);
  });
};

function finishAcademyShuttle(car, arrived) {
  if (busFlowState?.phase === "riding" && busFlowState.car === car) disembarkBus(car);
  car.active = false;
  car.routeStops = null;
  car.routePath = null;
  if (car.model) car.model.visible = false;
  const res = shuttleResolve;
  shuttleResolve = null;
  res?.(arrived);
}
// 방향성 도로 그래프(seg, dir)에서 현재 위치 → 목표 정류장(target.seg, target.dir)까지 최단 경로(Dijkstra)
// 일방통행 도로는 정해진 방향(dir)으로만 달린다
function carDirAllowed(segIdx, dir) {
  const r = carRoads && carRoads[segIdx];
  return !r || !r.oneway || r.oneway === dir;
}
// ── 진출입로(램프) ──
// 램프 끝의 nodeA·nodeB: 그 끝이 교통망에서 붙는 본선 위 점(raw). 램프는 본선 옆으로 비켜서(본선 가장자리 바깥)
// 시작·끝나므로 실제 끝점은 본선 노드에서 몇십 m 떨어져 있다.
function rampNodePoint(seg, which) {
  const n = which === "a" ? seg.nodeA : seg.nodeB;
  return Array.isArray(n) && n.length === 2 && Number.isFinite(+n[0]) && Number.isFinite(+n[1]) ? [+n[0], +n[1]] : null;
}
// 우측 통행: 본선에서 램프로 빠지는 차는 램프가 진행 방향 오른쪽에 있을 때만, 램프에서 본선으로 들어가는 차는
// 램프가 들어간 뒤 진행 방향 오른쪽에 있을 때만 갈 수 있다(반대 방향 차가 중앙분리대를 넘어 램프로 가지 않게).
function carTransitionAllowed(fromSeg, fromDir, m) {
  const A = ROAD_SEGMENTS[fromSeg], B = ROAD_SEGMENTS[m.i];
  const endA = fromDir > 0 ? "b" : "a";
  const nA = rampNodePoint(A, endA), nB = rampNodePoint(B, m.which);
  if (!nA && !nB) return true;
  const ra = carRoads[fromSeg], rb = carRoads[m.i];
  const qa = fromDir > 0 ? polyPointAt(ra.pts, ra.cum, ra.L) : polyPointAt(ra.pts, ra.cum, 0);
  const hin = fromDir > 0 ? [qa.dx, qa.dz] : [-qa.dx, -qa.dz];
  const qb = m.which === "a" ? polyPointAt(rb.pts, rb.cum, 0) : polyPointAt(rb.pts, rb.cum, rb.L);
  const hout = m.which === "a" ? [qb.dx, qb.dz] : [-qb.dx, -qb.dz];
  const rightOf = (h, node, p) => (p[0] - node[0]) * -h[1] + (p[1] - node[1]) * h[0] > 0; // 오른쪽 법선 = (-hz, hx)
  if (nB && !rightOf(hin, nB, [qb.x, qb.z])) return false; // 램프로 빠지기: 램프 시작이 오른쪽
  if (nA && !rightOf(hout, nA, [qa.x, qa.z])) return false; // 램프에서 합류: 램프 끝이 오른쪽
  return true;
}
function findBusRoadPath(fromSeg, fromDir, fromS, target) {
  if (!carRoads || !carNodes || !target) return null;
  if (fromSeg === target.seg && fromDir === target.dir && (target.s - fromS) * fromDir > 2) return [];
  const key = (seg, dir) => `${seg}:${dir}`;
  const dist = new Map();
  const prev = new Map();
  const pq = [];
  const startK = key(fromSeg, fromDir);
  const startRem = fromDir > 0 ? Math.max(0, carRoads[fromSeg].L - fromS) : Math.max(0, fromS);
  dist.set(startK, startRem);
  pq.push({ seg: fromSeg, dir: fromDir, cost: startRem });

  const goalExact = key(target.seg, target.dir);
  let bestGoal = null, bestGoalCost = Infinity;

  while (pq.length) {
    // 작은 그래프(~360 상태)라 선형 최소 선택이 빠르고 깔끔하다
    let bi = 0;
    for (let i = 1; i < pq.length; i++) if (pq[i].cost < pq[bi].cost) bi = i;
    const cur = pq.splice(bi, 1)[0];
    const ck = key(cur.seg, cur.dir);
    if (cur.cost > dist.get(ck)) continue;
    if (cur.cost >= bestGoalCost) break;

    const endWhich = cur.dir > 0 ? "b" : "a";
    const node = carNodes.get(`${cur.seg}:${endWhich}`);
    const nextStates = [];
    if (node) {
      for (const m of node.members) {
        if (m.i === cur.seg) continue;
        const nd = m.which === "a" ? 1 : -1;
        if (!carDirAllowed(m.i, nd) || !carTransitionAllowed(cur.seg, cur.dir, m)) continue;
        nextStates.push({ seg: m.i, dir: nd, penalty: 0 });
      }
    }
    // 지도 끝 막다른 길에서는 유턴을 허용하고, 일반 교차로 유턴은 꼭 필요할 때만 쓰도록 큰 비용을 둔다(일방통행은 유턴 없음)
    if (carDirAllowed(cur.seg, -cur.dir)) nextStates.push({ seg: cur.seg, dir: -cur.dir, penalty: node && node.members.length > 1 ? 600 : 120 });

    for (const ns of nextStates) {
      const nr = carRoads[ns.seg];
      const nk = key(ns.seg, ns.dir);
      const widthFactor = nr.w >= BUS_ROAD_MIN_WIDTH ? 1.0 : 1.35;
      if (nk === goalExact) {
        const toStop = ns.dir > 0 ? target.s : nr.L - target.s;
        const total = cur.cost + ns.penalty + toStop * widthFactor;
        if (total < bestGoalCost) {
          bestGoalCost = total;
          bestGoal = { seg: ns.seg, dir: ns.dir, parent: ck };
        }
      }
      const nc = cur.cost + ns.penalty + nr.L * widthFactor;
      if (nc < (dist.get(nk) ?? Infinity)) {
        dist.set(nk, nc);
        prev.set(nk, { from: ck, seg: ns.seg, dir: ns.dir });
        pq.push({ seg: ns.seg, dir: ns.dir, cost: nc });
      }
    }
  }
  if (!bestGoal) return null;
  const steps = [{ seg: bestGoal.seg, dir: bestGoal.dir }];
  let k = bestGoal.parent;
  while (k !== startK) {
    const p = prev.get(k);
    if (!p) break;
    steps.push({ seg: p.seg, dir: p.dir });
    k = p.from;
  }
  steps.reverse();
  return steps;
}

function planBusToCurrentTarget(car) {
  const stops = car.routeStops;
  if (!stops || stops.length < 2) { car.routePath = null; car.routePathIdx = 0; return false; }
  for (let tries = 0; tries < stops.length; tries++) {
    const idx = ((car.routeStopIdx || 0) + tries) % stops.length;
    const steps = findBusRoadPath(car.seg, car.dir, car.s, stops[idx]);
    if (steps !== null) {
      car.routeStopIdx = idx;
      car.routePath = steps;
      car.routePathIdx = 0;
      return true;
    }
  }
  car.routePath = null;
  car.routePathIdx = 0;
  return false;
}

function spawnBusOnRoute(car) {
  const stops = car.routeStops || [];
  if (!stops.length) return false;
  const cp = character?.position || { x: 0, z: 0 };
  const order = stops.map((st, i) => ({
    st, i,
    d: Math.hypot(st.place.x * WORLD_SCALE - cp.x, st.place.z * WORLD_SCALE - cp.z),
  })).sort((a, b) => a.d - b.d);
  for (const { st, i } of order) {
    const r = carRoads[st.seg];
    if (!r || !r.drivable) continue;
    const s = Math.max(r.gapA + 2, Math.min(r.L - r.gapB - 2, st.s));
    const dir = st.dir;
    const lane = laneFor(car, r);
    const clearRaw = (car.len * 1.6) / WORLD_SCALE + 4;
    if (cars.some((o) => o !== car && o.active && o.mode === "road" && o.seg === r.i && o.dir === dir && Math.abs(o.lane - lane) < 0.5 && Math.abs(o.s - s) < clearRaw)) continue;
    const pose = carRoadPose(r, s, dir, lane);
    Object.assign(car, {
      active: true, mode: "road", seg: r.i, s, dir, lane, turn: null,
      x: pose.x, z: pose.z, fx: pose.fx, fz: pose.fz,
      lean: 0, prevYaw: undefined, dwell: 0, awaitingBoard: false,
      lastStop: st,
      routeStopIdx: stops.length >= 2 ? (i + 1) % stops.length : 0,
    });
    car.maxSpeed = BUS_MAX_SPEED * (0.94 + Math.random() * 0.12);
    car.speed = car.maxSpeed * 0.6;
    if (stops.length >= 2) planBusToCurrentTarget(car);
    return true;
  }
  return false;
}

// ── 정류장에서 기다리면 게임 시간 5분 안에 버스가 온다 (2026-12-03) ──
// 게임 1분 = 현실 FREE_ROAM_SEC_PER_MIN(2)초라 5분 = 현실 10초. 버스가 한 대씩 긴 노선을 돌아서 그냥 두면
// 한참 걸리니, 기다리기 시작하면 그 노선 버스를 "정류장까지 도로로 2.5~4분 거리"의 노선 위 자리로 옮겨 다가오게 하고,
// 4.3분이 지나도 안 오면 한 번 더 바짝 당긴다.
const BUS_WAIT_MAX_MIN = 5; // 이 안에 온다(게임 분)
const BUS_WAIT_ETA_MIN = [2.5, 4]; // 처음 옮길 때 도착 예상(게임 분) — 이 사이에서 무작위
const BUS_WAIT_RESCUE_MIN = 4.3; // 이때까지 안 왔으면 바짝 당긴다
const BUS_EFFECTIVE_RAW_PER_SEC = (BUS_MAX_SPEED / WORLD_SCALE) * 0.6; // 신호·커브·감속을 감안한 평균 속도(raw/s)

// (seg, dir, s) → 정류장까지 도로 경로: 지나갈 토막들(시작·끝 s)과 총 길이(raw)
function busPathLegs(fromSeg, fromDir, fromS, stop) {
  const steps = findBusRoadPath(fromSeg, fromDir, fromS, stop);
  if (steps === null) return null;
  const legs = [];
  const exitOf = (seg, dir) => (dir > 0 ? carRoads[seg].L : 0);
  if (!steps.length) legs.push({ seg: fromSeg, dir: fromDir, s0: fromS, s1: stop.s, stepIdx: -1 });
  else {
    legs.push({ seg: fromSeg, dir: fromDir, s0: fromS, s1: exitOf(fromSeg, fromDir), stepIdx: -1 });
    steps.forEach((st, k) => {
      const last = k === steps.length - 1;
      const s0 = st.dir > 0 ? 0 : carRoads[st.seg].L;
      legs.push({ seg: st.seg, dir: st.dir, s0, s1: last ? stop.s : exitOf(st.seg, st.dir), stepIdx: k });
    });
  }
  let total = 0;
  legs.forEach((l) => { l.len = Math.max(0, (l.s1 - l.s0) * l.dir); total += l.len; });
  return { steps, legs, total };
}

// 버스를 정류장 앞 distRaw만큼 떨어진 노선 위 자리에 놓는다(직전 정류장 → 이 정류장 경로를 거슬러 올라가서)
function placeBusBeforeStop(bus, idx, distRaw) {
  const stops = bus.routeStops;
  const stop = stops[idx];
  const prevStop = stops[(idx - 1 + stops.length) % stops.length];
  const r0 = carRoads[prevStop.seg];
  if (!r0 || !r0.drivable) return false;
  const s0 = Math.max(r0.gapA + 2, Math.min(r0.L - r0.gapB - 2, prevStop.s));
  const path = busPathLegs(prevStop.seg, prevStop.dir, s0, stop);
  if (!path) return false;
  // 정류장에서 거꾸로 distRaw만큼 — 경로가 그보다 짧으면 직전 정류장에서 출발
  let need = Math.max(0, path.total - distRaw), leg = path.legs[0], s = s0;
  for (const l of path.legs) {
    if (need <= l.len) { leg = l; s = l.s0 + need * l.dir; break; }
    need -= l.len;
  }
  const r = carRoads[leg.seg];
  s = Math.max(r.gapA + 1, Math.min(r.L - r.gapB - 1, s));
  const lane = laneFor(bus, r);
  const pose = carRoadPose(r, s, leg.dir, lane);
  Object.assign(bus, {
    active: true, mode: "road", seg: r.i, s, dir: leg.dir, lane, turn: null,
    x: pose.x, z: pose.z, fx: pose.fx, fz: pose.fz,
    dwell: 0, awaitingBoard: false, lastStop: prevStop, routeStopIdx: idx,
    routePath: path.steps.slice(leg.stepIdx + 1), routePathIdx: 0,
  });
  bus.maxSpeed = bus.maxSpeed || BUS_MAX_SPEED;
  bus.speed = bus.maxSpeed * 0.7;
  return true;
}

// 기다리는 노선 버스가 정류장까지 도로로 얼마나 남았는지(raw) — 모르면 Infinity
function busRoadDistToStop(bus, stop) {
  if (!bus.active) return Infinity;
  if (bus.mode !== "road") return Math.hypot(bus.x - stop.place.x * WORLD_SCALE, bus.z - stop.place.z * WORLD_SCALE) / WORLD_SCALE * 1.3;
  const p = busPathLegs(bus.seg, bus.dir, bus.s, stop);
  return p ? p.total : Infinity;
}

function findAwaitedBus(stopId, selectedBus) {
  return cars.find((c) => c.type === "bus" && c.busNo === selectedBus && c.routeStops?.some((s) => s.stopId === stopId))
    || cars.find((c) => c.type === "bus" && c.routeStops?.some((s) => s.stopId === stopId));
}

// 플레이어가 정류장에서 특정 노선을 기다리기로 했을 때: 그 노선 버스가 게임 시간 몇 분 안에 오도록 당겨 온다.
// etaMin을 주면 그만큼(게임 분) 거리로, 안 주면 BUS_WAIT_ETA_MIN 사이 무작위.
function bringAwaitedBusUpstream(stopId, selectedBus, etaMin) {
  if (!cars.length || !character || worldHour < 5) return;
  const targetBus = findAwaitedBus(stopId, selectedBus);
  if (!targetBus || !targetBus.routeStops || targetBus.routeStops.length < 2) return;
  if (busFlowState?.phase === "riding" && busFlowState.car === targetBus) return;
  if (targetBus.awaitingBoard) return;
  const idx = targetBus.routeStops.findIndex((s) => s.stopId === stopId);
  if (idx < 0) return;
  const stop = targetBus.routeStops[idx];
  const eta = etaMin ?? (BUS_WAIT_ETA_MIN[0] + Math.random() * (BUS_WAIT_ETA_MIN[1] - BUS_WAIT_ETA_MIN[0]));
  const distRaw = eta * FREE_ROAM_SEC_PER_MIN * BUS_EFFECTIVE_RAW_PER_SEC;
  if (busRoadDistToStop(targetBus, stop) <= distRaw * 1.05) return; // 이미 그 안쪽에서 다가오는 중
  placeBusBeforeStop(targetBus, idx, distRaw);
}

// 기다린 지 BUS_WAIT_RESCUE_MIN이 지나도 버스가 안 왔으면 바짝 당긴다(updateBusStopProximity에서 부른다)
function rescueLateBus() {
  const w = busFlowState;
  if (!w || w.phase !== "waiting" || w.rescued) return;
  w.waitSec = (w.waitSec || 0) + (performance.now() - (w.lastTick || performance.now())) / 1000;
  w.lastTick = performance.now();
  if (w.waitSec < BUS_WAIT_RESCUE_MIN * FREE_ROAM_SEC_PER_MIN) return;
  w.rescued = true;
  bringAwaitedBusUpstream(w.stopId, w.selectedBus, Math.max(0.4, BUS_WAIT_MAX_MIN - BUS_WAIT_RESCUE_MIN - 0.2));
}

function carRoadPose(r, s, dir, lane) {
  const q = polyDirSmoothAt(r.pts, r.cum, s);
  const fx = q.dx * dir, fz = q.dz * dir;
  const rx = -fz, rz = fx; // 진행 방향 오른쪽(우측통행)
  return { x: (q.x + rx * lane) * WORLD_SCALE, z: (q.z + rz * lane) * WORLD_SCALE, fx, fz };
}

// 버스는 오른쪽 끝 차로(정류장 쪽), 택배차·오토바이는 바깥 차로 우선, 승용차는 아무 차로나
function laneFor(car, r) {
  if (car.type === "bus" || car.type === "truck" || (car.type === "moto" && Math.random() < 0.8)) return r.lanes[r.lanes.length - 1];
  return r.lanes[Math.floor(Math.random() * r.lanes.length)];
}

function spawnCar(car) {
  if (car.type === "bus" && car.routeStops) {
    return spawnBusOnRoute(car);
  }
  const cp = character.position;
  const isBus = car.type === "bus";
  const isTruck = car.type === "truck";
  const minRun = isBus ? 12 : isTruck ? 10 : 6;
  let candidates = carRoads.filter((r) => r.drivable && r.L - r.gapA - r.gapB > minRun && (!isBus || r.w >= BUS_ROAD_MIN_WIDTH));
  if (!candidates.length) candidates = carRoads.filter((r) => r.drivable && r.L - r.gapA - r.gapB > 6);
  for (let attempt = 0; attempt < 30; attempt++) {
    const r = candidates[Math.floor(Math.random() * candidates.length)];
    if (!r) return false;
    const s = r.gapA + 2 + Math.random() * Math.max(0.1, r.L - r.gapA - r.gapB - 4);
    const dir = r.oneway || (Math.random() < 0.5 ? 1 : -1);
    const lane = laneFor(car, r);
    const pose = carRoadPose(r, s, dir, lane);
    const d = Math.hypot(pose.x - cp.x, pose.z - cp.z);
    if (d < VEHICLE_SPAWN_MIN || d > VEHICLE_SPAWN_MAX) continue;
    const clearRaw = (car.len * 1.6) / WORLD_SCALE + 4;
    if (cars.some((o) => o !== car && o.active && o.mode === "road" && o.seg === r.i && o.dir === dir && Math.abs(o.lane - lane) < 0.5 && Math.abs(o.s - s) < clearRaw)) continue;
    Object.assign(car, {
      active: true, mode: "road", seg: r.i, s, dir, lane, turn: null,
      x: pose.x, z: pose.z, fx: pose.fx, fz: pose.fz,
      lean: 0, prevYaw: undefined, dwell: 0, lastStop: null, surfY: null,
      divePitch: 0, diveTarget: 0, hazardTimer: 0, blinker: 0, braking: false,
      curbStopTimer: 0,
      curbNextIn: isTruck ? (10 + Math.random() * 14) : (car.type === "moto" ? (14 + Math.random() * 18) : 999),
      curbShift: 0,
      taxiState: car.carKey === "taxi" ? (Math.random() < 0.62 ? "empty" : Math.random() < 0.72 ? "reserved" : "busy") : null,
      taxiStateTimer: 12 + Math.random() * 20,
    });
    const baseMax = isBus ? BUS_MAX_SPEED : isTruck ? TRUCK_MAX_SPEED : car.type === "moto" ? MOTO_MAX_SPEED : CAR_MAX_SPEED;
    car.maxSpeed = baseMax * (0.85 + Math.random() * 0.3);
    car.speed = car.maxSpeed * 0.6;
    return true;
  }
  return false;
}

// 배달 오토바이 모양(몸통·안장·앞 기둥·핸들을 한 덩어리로)
function makeMotoBodyGeometry() {
  const parts = [];
  const box = (w, h, d, x, y, z) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); parts.push(g); };
  box(0.085, 0.07, 0.24, 0, 0.1, -0.01); // 몸통·발판
  box(0.078, 0.05, 0.13, 0, 0.155, -0.05); // 안장
  box(0.07, 0.17, 0.045, 0, 0.165, 0.115); // 앞 기둥·앞 덮개
  box(0.16, 0.014, 0.014, 0, 0.25, 0.11); // 핸들
  return mergeGeometries(parts);
}
// 배달원(앉은 자세): 윗옷(인스턴스 색 그대로)·바지(어둡게)를 정점 색으로 나눠 한 덩어리로
function makeRiderGeometry() {
  const parts = [];
  const add = (g, shade) => {
    const n = g.attributes.position.count;
    const col = new Float32Array(n * 3).fill(shade);
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    parts.push(g);
  };
  const torso = new THREE.BoxGeometry(0.11, 0.14, 0.07);
  torso.rotateX(0.2); // 앞으로 살짝 숙임
  torso.translate(0, 0.255, -0.04);
  add(torso, 1);
  [-1, 1].forEach((sx) => {
    const arm = new THREE.BoxGeometry(0.03, 0.03, 0.15);
    arm.rotateX(0.4); // 어깨에서 핸들 쪽으로 내려감
    arm.translate(sx * 0.066, 0.28, 0.04);
    add(arm, 1);
    const thigh = new THREE.BoxGeometry(0.038, 0.04, 0.11);
    thigh.translate(sx * 0.03, 0.195, 0.01);
    add(thigh, 0.2);
    const shin = new THREE.BoxGeometry(0.036, 0.075, 0.036);
    shin.translate(sx * 0.034, 0.16, 0.065);
    add(shin, 0.2);
  });
  return mergeGeometries(parts);
}
function makeDeliveryBoxTexture() {
  // 흰 바탕 텍스처로 만들어 instanceColor로 배민 민트·쿠팡 블루·요기요 레드 등 다양하게 물들인다
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d");
  g.fillStyle = "#f2f2f2";
  g.fillRect(0, 0, 128, 128);
  g.fillStyle = "rgba(0,0,0,0.12)";
  g.fillRect(0, 0, 128, 12);
  g.fillStyle = "#ffffff";
  g.fillRect(0, 86, 128, 14);
  g.fillStyle = "#22252a";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.font = "bold 42px sans-serif";
  g.fillText("배달", 64, 49);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function buildCars() {
  buildCarNetwork();
  initBusDefsFromCsv();
  cars = [];
  const nCarSlots = CAR_COUNT + 1; // 마지막 한 대는 "골목에서 나오는 차" 이벤트 전용
  const busCount = busDefs.length;
  const total = nCarSlots + TRUCK_COUNT + busCount + 3 + MOTO_COUNT;
  const wheelGeo = new THREE.CylinderGeometry(0.045, 0.045, 0.045, 10);
  wheelGeo.rotateZ(Math.PI / 2);
  const shadowGeo = new THREE.CircleGeometry(1, 16);
  shadowGeo.rotateX(-Math.PI / 2);
  const wheels = new THREE.InstancedMesh(wheelGeo, new THREE.MeshStandardMaterial({ color: 0x151618, roughness: 0.9 }), total * 4);
  const shadow = new THREE.InstancedMesh(shadowGeo, new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false }), total);
  // 등화류: 승용차는 차체 자체 발광(emissive) + 도로면 헤드라이트 빛줄기(headBeams),
  // 버스·택배차·오토바이는 부드러운 원형 발광 글로우 스프라이트 사용(네모 박스 티 제거)
  const glowTex = makeLampGlowTexture();
  const glowGeo = new THREE.PlaneGeometry(1, 1);
  const mkGlowMat = (color, opacity) => new THREE.MeshBasicMaterial({
    color, map: glowTex, transparent: true, opacity, depthWrite: false,
    blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
  });
  const brakeLights = new THREE.InstancedMesh(glowGeo, mkGlowMat(0xff2a22, 0.92), total * 2);
  const signalLights = new THREE.InstancedMesh(glowGeo, mkGlowMat(0xffa414, 0.92), total * 4);
  const headLights = new THREE.InstancedMesh(glowGeo, mkGlowMat(0xfff4d4, 0.85), total * 2);
  const beamGeo = new THREE.PlaneGeometry(1, 1);
  beamGeo.rotateX(-Math.PI / 2);
  beamGeo.rotateY(Math.PI);
  const headBeams = new THREE.InstancedMesh(beamGeo, new THREE.MeshBasicMaterial({
    color: 0xfff6dc, map: makeHeadlightBeamTexture(), transparent: true, opacity: 0.72,
    depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -1,
  }), total);
  const taxiSign = new THREE.InstancedMesh(new THREE.BoxGeometry(0.11, 0.036, 0.046), new THREE.MeshBasicMaterial({ color: 0xffffff }), nCarSlots + 4);
  busModelCache = {};
  busModelRequested.clear();
  busModelFailed.clear();
  loadBusModels(); // busline.csv 1행 노선별 glb (없으면 유형별 기본 glb로 자동 대체)
  carModelCache = {};
  loadCarModels(); // 차종별 glb(순백/페인트마스크 베이스) — 차마다 clone()해서 쓴다(ensureCarVisual)
  const motoBody = new THREE.InstancedMesh(makeMotoBodyGeometry(), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4, metalness: 0.25 }), MOTO_COUNT);
  const rider = new THREE.InstancedMesh(makeRiderGeometry(), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, vertexColors: true }), MOTO_COUNT);
  const helmetGeo = new THREE.SphereGeometry(0.05, 10, 8);
  helmetGeo.scale(1, 0.95, 1.1);
  helmetGeo.translate(0, 0.39, -0.01);
  const helmet = new THREE.InstancedMesh(helmetGeo, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.3, metalness: 0.1 }), MOTO_COUNT);
  const boxGeo = new THREE.BoxGeometry(0.12, 0.1, 0.11);
  boxGeo.translate(0, 0.225, -0.16);
  const deliveryBox = new THREE.InstancedMesh(boxGeo, new THREE.MeshStandardMaterial({ color: 0xffffff, map: makeDeliveryBoxTexture(), roughness: 0.65 }), MOTO_COUNT);
  // 모든 승용차 모델(12종)이 빠짐없이 골고루 등장하도록 섞은 라운드로빈 풀 + 순찰차(원색) 1대 + 택시 3대 배정
  const shuffledModels = CAR_MODEL_TYPES.slice();
  for (let i = shuffledModels.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [shuffledModels[i], shuffledModels[j]] = [shuffledModels[j], shuffledModels[i]];
  }
  if (Math.random() < FERRARI_CHANCE) shuffledModels[Math.floor(Math.random() * 10)] = "ferrari"; // 가끔 한 대만
  const shuffledColors = CAR_COLORS.slice();
  for (let i = shuffledColors.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [shuffledColors[i], shuffledColors[j]] = [shuffledColors[j], shuffledColors[i]];
  }
  let normalCarSeq = 0;
  const taxiSlots = new Set([2, 8, 14]);
  for (let k = 0; k < nCarSlots; k++) {
    const isPolice = k === 1;
    const isTaxi = !isPolice && k < CAR_COUNT && taxiSlots.has(k);
    let carKey, color;
    if (isPolice) {
      carKey = "police";
      color = 0xffffff; // 경찰차는 원색 도장 고정
    } else if (isTaxi) {
      carKey = "taxi";
      color = TAXI_COLORS[Math.floor(Math.random() * TAXI_COLORS.length)];
    } else {
      carKey = shuffledModels[normalCarSeq % shuffledModels.length];
      color = CAR_FIXED_PAINT[carKey] ?? shuffledColors[normalCarSeq % shuffledColors.length];
      normalCarSeq++;
    }
    cars.push({
      active: false, index: k, type: "car", len: CAR_LEN, wid: CAR_WID,
      scripted: k === CAR_COUNT, carKey, color, model: null,
      taxiState: isTaxi ? "empty" : null, taxiStateTimer: 15 + Math.random() * 20,
    });
  }
  // 한국형 1톤 택배 탑차(비상등 정차 후 출발)
  for (let k = 0; k < TRUCK_COUNT; k++) {
    cars.push({
      active: false, index: k, type: "truck",
      carKey: k < TRUCK_GLB_KEYS.length ? TRUCK_GLB_KEYS[k] : (Math.random() < 0.5 ? "truck_box" : "truck"),
      len: TRUCK_LEN, wid: TRUCK_WID,
      color: TRUCK_CAB_COLORS[k % TRUCK_CAB_COLORS.length],
      stripeColor: TRUCK_STRIPE_COLORS[k % TRUCK_STRIPE_COLORS.length],
      model: null,
    });
  }
  for (let k = 0; k < busCount; k++) {
    const def = busDefs[k];
    const routeStops = busRoutes.size > 0 ? buildBusRouteStops(def.label) : null;
    cars.push({
      active: false, index: k, type: "bus", busType: k, busNo: def.label,
      len: BUS_LEN, wid: BUS_WID, model: null,
      routeStops, routeStopIdx: 0, routePath: null, routePathIdx: 0, awaitingBoard: false,
    });
  }
  // 학원 하원버스 한 대: 평소엔 안 보이고, 학원 수업 뒤 "하원버스 타고 집으로"를 고르면 학원 앞에 나타나 집까지 태워 준다
  cars.push({
    active: false, index: 0, type: "bus", busType: -1, busNo: "학원버스", isShuttle: true, scripted: true,
    len: BUS_LEN, wid: BUS_WID, model: null, routeStops: null, routeStopIdx: 0, routePath: null, routePathIdx: 0, awaitingBoard: false,
  });
  loadBusModelPath(SHUTTLE_DEF.model, () => loadBusModelPath(SHUTTLE_DEF.fallbackModel));
  // 부모님 차(알티마) 한 대: 휴대전화로 "데리러 와 주세요"를 고르면 나타나 집까지 태워 준다
  cars.push({
    active: false, index: 0, type: "bus", busType: -2, busNo: "엄마 차", isShuttle: true, isAltima: true, scripted: true,
    len: ALTIMA_LEN, wid: ALTIMA_WID, model: null, routeStops: null, routeStopIdx: 0, routePath: null, routePathIdx: 0, awaitingBoard: false,
  });
  loadBusModelPath(ALTIMA_DEF.model);
  // 재이 엄마 차 한 대: 재이를 집에 데려다준 뒤 "네 감사합니다"를 고르면 나타나 우리집 앞까지 태워 준다
  cars.push({
    active: false, index: 0, type: "bus", busType: -3, busNo: "재이 엄마 차", isShuttle: true, isJaeiMomCar: true, scripted: true,
    scriptDef: JAEI_MOM_CAR_DEF,
    len: CAR_LEN, wid: CAR_WID, model: null, routeStops: null, routeStopIdx: 0, routePath: null, routePathIdx: 0, awaitingBoard: false,
  });
  loadBusModelPath(JAEI_MOM_CAR_DEF.model);
  for (let k = 0; k < MOTO_COUNT; k++) {
    cars.push({ active: false, index: k, type: "moto", len: MOTO_LEN, wid: MOTO_WID, lean: 0, latOff: 0.45 + Math.random() * 0.45 });
  }
  const all = [wheels, shadow, motoBody, rider, helmet, deliveryBox, brakeLights, signalLights, headLights, headBeams, taxiSign];
  all.forEach((m) => {
    m.frustumCulled = false; // 인스턴스가 계속 움직여서 미리 잡은 경계로 자르면 안 된다
    m.count = 0;
    scene.add(m);
  });
  [motoBody, rider, helmet, deliveryBox, taxiSign].forEach((m) => m.setColorAt(0, new THREE.Color(0xffffff))); // instanceColor 버퍼를 미리 만든다
  carMeshes = { wheels, shadow, motoBody, rider, helmet, deliveryBox, brakeLights, signalLights, headLights, headBeams, taxiSign, all };
}

function chooseNextRoad(car) {
  const endWhich = car.dir > 0 ? "b" : "a";
  const node = carNodes.get(`${car.seg}:${endWhich}`);
  const options = node ? node.members.filter((m) => m.i !== car.seg && carDirAllowed(m.i, m.which === "a" ? 1 : -1) && carTransitionAllowed(car.seg, car.dir, m)) : [];
  // 노선 버스는 busline.csv 정류장 순서에 맞춰 계산된 routePath를 따라 정확히 분기한다
  if (car.type === "bus" && car.routeStops && car.routeStops.length >= 2) {
    for (let attempt = 0; attempt < 2; attempt++) {
      if (!car.routePath || car.routePathIdx >= car.routePath.length) {
        if (!planBusToCurrentTarget(car) || !car.routePath || !car.routePath.length) break;
      }
      const step = car.routePath[car.routePathIdx];
      if (step.seg === car.seg && step.dir === -car.dir) {
        car.routePathIdx++;
        return null; // 계획된 유턴
      }
      const match = options.find((m) => m.i === step.seg && (m.which === "a" ? 1 : -1) === step.dir);
      if (match) {
        car.routePathIdx++;
        return match;
      }
      // 경로가 어긋났으면 현재 위치에서 다시 계산
      car.routePath = null;
    }
  }
  if (!options.length) return null;
  // 지금 진행 방향과 비슷한(곧게 가는) 길을 더 자주 고른다. 버스는 큰길을 훨씬 더 자주 고른다.
  const weights = options.map((m) => {
    const nr = carRoads[m.i];
    const q = m.which === "a" ? polyPointAt(nr.pts, nr.cum, 0) : polyPointAt(nr.pts, nr.cum, nr.L);
    const ox = m.which === "a" ? q.dx : -q.dx, oz = m.which === "a" ? q.dz : -q.dz;
    const dot = car.fx * ox + car.fz * oz;
    let wgt = 0.25 + Math.max(0, dot) * 2;
    if (car.type === "bus") wgt *= nr.w >= BUS_ROAD_MIN_WIDTH ? 4 : 0.15;
    return wgt;
  });
  const total = weights.reduce((a, b) => a + b, 0);
  let pick = Math.random() * total;
  for (let k = 0; k < options.length; k++) {
    pick -= weights[k];
    if (pick <= 0) return options[k];
  }
  return options[options.length - 1];
}

function startCarTurn(car) {
  const m = chooseNextRoad(car);
  if (!m) {
    // 막다른 길 또는 노선 끝 유턴: 반대 차로로 부드럽게 곡선 회전한다
    const r = carRoads[car.seg];
    const nextDir = -car.dir;
    if (!carDirAllowed(car.seg, nextDir)) {
      // 일방통행 막다른 끝: 유턴할 수 없으니 (타고 있는 버스가 아니면) 사라졌다 다시 나타나게 한다
      if (!(busFlowState?.car === car) && !car.scripted) { car.active = false; return; }
      car.dwell = 1;
      return;
    }
    const nextS = nextDir > 0 ? r.gapA : r.L - r.gapB;
    const lane = car.type === "bus" ? r.lanes[r.lanes.length - 1] : car.lane;
    beginTurn(car, carRoadPose(r, nextS, nextDir, lane), { seg: car.seg, dir: nextDir, s: nextS, lane });
    return;
  }
  const nr = carRoads[m.i];
  const dir = m.which === "a" ? 1 : -1;
  const s = dir > 0 ? nr.gapA : nr.L - nr.gapB;
  let lane;
  if (car.type === "bus") lane = nr.lanes[nr.lanes.length - 1];
  else {
    const idx = carRoads[car.seg].lanes.indexOf(car.lane);
    lane = nr.lanes[Math.min(nr.lanes.length - 1, Math.max(0, idx))];
  }
  beginTurn(car, carRoadPose(nr, s, dir, lane), { seg: m.i, dir, s, lane });
}

// 지금 자리·방향에서 p1(다음 도로 위 자리·방향)까지 3차 곡선으로 돌아 들어간다
// (들어오는/나가는 방향을 그대로 접선으로 삼는 큐빅 베지어 핸들 — 예전 2차 베지어는 두 방향이
// 거의 평행하거나 교차점이 범위 밖일 때 그냥 중점을 제어점으로 써서 turn 시작·끝 순간 진행 방향이
// 살짝 꺾였다. 그게 버스 탑승 중 "커브 돌 때마다 버벅이는" 원인 — 큐빅은 항상 양 끝에서 방향이
// 정확히 이어져서 그런 꺾임이 생기지 않는다)
function beginTurn(car, p1, next) {
  const p0 = { x: car.x, z: car.z };
  const chord = Math.hypot(p1.x - p0.x, p1.z - p0.z);
  const dot = car.fx * p1.fx + car.fz * p1.fz;
  // 도로를 여러 ROAD_SEGMENTS 토막으로 나눠 그린 이음매라 실제로는 같은 방향으로 거의 같은 자리를
  // 잇는 것뿐인 경우(진짜 회전이 아님) — 아래 핸들 길이 계산은 최소 0.6m 바닥값이 있어서, 이동거리
  // (chord)가 그보다 훨씬 작으면 베지어 핸들이 실제 거리보다 수십 배 길어져 곡선이 스스로 작게
  // 말린다(loop). 그 구간을 지나는 동안 진행방향이 순간적으로 180도 가까이 뒤집혔다가 되돌아와
  // 버스 탑승 중 화면이 홱 꺾이는 버그가 됐다(2026-12-06). 사실상 직진이니 곡선 없이 바로 잇는다.
  if (chord < 3 && dot > 0.95) {
    Object.assign(car, { mode: "road", seg: next.seg, dir: next.dir, s: next.s, lane: next.lane, turn: null });
    return;
  }
  const det = car.fx * -p1.fz - car.fz * -p1.fx;
  let handleLen;
  if (dot < -0.5) {
    // 180도 유턴: 진행 방향 앞으로 핸들을 길게 내밀어 자연스럽게 돌아 나온다
    handleLen = Math.max(0.45, chord * 0.9);
  } else {
    const dx = p1.x - p0.x, dz = p1.z - p0.z;
    const u = Math.abs(det) > 0.15 ? (dx * -p1.fz - dz * -p1.fx) / det : -1;
    handleLen = u > 0 && u < 12 ? u : Math.max(0.6, chord * 0.42);
  }
  const c1 = { x: p0.x + car.fx * handleLen, z: p0.z + car.fz * handleLen };
  const c2 = { x: p1.x - p1.fx * handleLen, z: p1.z - p1.fz * handleLen };
  let len = 0, px = p0.x, pz = p0.z;
  for (let k = 1; k <= 8; k++) {
    const t = k / 8, w = 1 - t;
    const b0 = w * w * w, b1 = 3 * w * w * t, b2 = 3 * w * t * t, b3 = t * t * t;
    const qx = b0 * p0.x + b1 * c1.x + b2 * c2.x + b3 * p1.x;
    const qz = b0 * p0.z + b1 * c1.z + b2 * c2.z + b3 * p1.z;
    len += Math.hypot(qx - px, qz - pz);
    px = qx; pz = qz;
  }
  const rightDot = (-car.fz) * p1.fx + car.fx * p1.fz;
  const turnDir = dot < -0.5 ? -1 : rightDot > 0.28 ? 1 : rightDot < -0.28 ? -1 : 0;
  car.mode = "turn";
  car.turn = { p0, c1, c2, p1, len: Math.max(0.05, len), t: 0, next, turnDir };
}

function speedToStopWithin(distWorld) {
  return distWorld <= 0 ? 0 : Math.sqrt(2 * CAR_DECEL * distWorld);
}

// 목표 정류장이 현재 도로뿐 아니라 다음(또는 다다음) 도로 초입 바로 뒤에 붙어 있을 때도
// (예: 성동03-1의 04685 행당2동주민센터는 도로 진입 3m 뒤에 위치) 진입 전 도로에서부터 미리 감속할 수 있도록
// routePath를 따라 최대 maxDistRaw 앞까지 남은 도로 거리(raw m)를 계산한다.
function busDistToTargetStop(car, target, maxDistRaw = 45) {
  if (!target || !carRoads) return null;
  let acc = 0;
  let seg, dir;
  const pathIdx = car.routePathIdx || 0;
  if (car.mode === "road") {
    if (car.seg === target.seg && car.dir === target.dir) return (target.s - car.s) * car.dir;
    const r = carRoads[car.seg];
    if (!r) return null;
    acc = car.dir > 0 ? Math.max(0, r.L - r.gapB - car.s) : Math.max(0, car.s - r.gapA);
    seg = car.seg;
    dir = car.dir;
  } else if (car.mode === "turn" && car.turn?.next) {
    const tn = car.turn;
    acc = Math.max(0, (1 - tn.t) * tn.len) / WORLD_SCALE;
    const nx = tn.next;
    const nr = carRoads[nx.seg];
    if (!nr) return null;
    if (nx.seg === target.seg && nx.dir === target.dir) {
      const to = (target.s - nx.s) * nx.dir;
      return to >= -6 ? acc + Math.max(0, to) : null;
    }
    acc += nx.dir > 0 ? Math.max(0, nr.L - nr.gapB - nx.s) : Math.max(0, nx.s - nr.gapA);
    seg = nx.seg;
    dir = nx.dir;
  } else {
    return null;
  }
  const path = car.routePath;
  if (!path || acc > maxDistRaw) return null;
  for (let k = pathIdx; k < path.length && acc <= maxDistRaw; k++) {
    const st = path[k];
    if (st.seg === seg && st.dir === -dir) return null; // 유턴 이후 구간은 미리 감속하지 않는다
    const nr = carRoads[st.seg];
    if (!nr) return null;
    if (st.seg === target.seg && st.dir === target.dir) {
      const into = st.dir > 0 ? Math.max(0, target.s - nr.gapA) : Math.max(0, nr.L - nr.gapB - target.s);
      const total = acc + into;
      return total <= maxDistRaw ? total : null;
    }
    acc += Math.max(0, nr.L - nr.gapA - nr.gapB);
    seg = st.seg;
    dir = st.dir;
  }
  return null;
}

let honkCooldown = 0;
let vehicleBlinkClock = 0;
const TAXI_SIGN_COLORS = {
  empty: new THREE.Color(0xff2828),    // 빈차 (빨강 LED)
  reserved: new THREE.Color(0x22e864), // 예약 (초록 LED)
  busy: new THREE.Color(0x252a30),     // 승차중 (꺼짐)
};
const POLICE_STROBE_RED = new THREE.Color(0xff1e28);
const POLICE_STROBE_BLUE = new THREE.Color(0x1b88ff);
function updateCars(totalDt) {
  if (!carMeshes || !character) return;
  honkCooldown = Math.max(0, honkCooldown - totalDt);
  vehicleBlinkClock += totalDt;
  const blinkOn = Math.floor(vehicleBlinkClock * 2.7) % 2 === 0;
  const W = WORLD_SCALE;
  const cp = character.position;
  carRespawnTimer += totalDt;
  if (carRespawnTimer > 0.5) {
    carRespawnTimer = 0;
    const allowedCars = Math.round(CAR_COUNT * carDensity(worldHour));
    const busesRun = worldHour >= 5;
    const trucksRun = worldHour >= 6 && worldHour < 22;
    cars.forEach((car) => {
      const isRidingThis = busFlowState?.phase === "riding" && busFlowState.car === car;
      if (isRidingThis || car.awaitingBoard) return;
      if (car.isShuttle) return; // 하원버스는 startAcademyShuttleRide가 직접 내보내고 거둔다
      if (car.type === "bus" && car.routeStops) {
        if (!car.routeStops.length) return; // 지도에 이 노선 정류장이 아직 없으면 운행 대기
        if (!busesRun) {
          if (car.active && safeToHide(car.x, car.z)) car.active = false;
          return;
        }
        // 정해진 busline.csv 노선을 도는 버스는 멀어져도 지우지 않고 계속 노선을 완주한다
        if (!car.active) spawnBusOnRoute(car);
        return;
      }
      const far = !car.active || Math.hypot(car.x - cp.x, car.z - cp.z) > VEHICLE_DESPAWN;
      if (car.scripted) { if (far) car.active = false; return; } // 골목 이벤트 차는 이벤트 때만 나온다
      if ((car.type === "car" && car.index >= allowedCars) || (car.type === "bus" && !busesRun) || (car.type === "truck" && !trucksRun)) {
        if (car.active && safeToHide(car.x, car.z)) car.active = false; // 지금 시간엔 쉬는 차
        return;
      }
      if (far) {
        car.active = false;
        spawnCar(car);
      }
    });
  }
  // 횡단보도 건너는 중인 행인 목록(보통 0~5명)을 미리 뽑아 차가 양보·급정거할 수 있게 한다
  const crossingPeds = peds.filter((p) => p.active && p.state === "crossRoad");
  // 버스 탑승 중 배속(X2~X4)에서도 한 스텝이 0.05초를 넘지 않게 잘게 나눠 정류장·신호·커브 오버슈트를 막는다
  const subSteps = Math.max(1, Math.ceil(totalDt / 0.05));
  const dt = totalDt / subSteps;
  for (let sub = 0; sub < subSteps; sub++) {
  cars.forEach((car) => {
    if (!car.active) return;
    const prevSpeed = car.speed;
    let hardBrake = false;
    car.blinker = 0;
    car.hazardTimer = Math.max(0, (car.hazardTimer || 0) - dt);
    car.diveTarget = (car.diveTarget || 0) * Math.exp(-5.5 * dt);
    car.divePitch = (car.divePitch || 0) + (car.diveTarget - (car.divePitch || 0)) * Math.min(1, dt * 11);

    // 택시 빈차·예약·승차중 지붕 LED 상태 자연 전환
    if (car.carKey === "taxi") {
      car.taxiStateTimer = (car.taxiStateTimer ?? 15) - dt;
      if (car.taxiStateTimer <= 0) {
        const r = Math.random();
        car.taxiState = r < 0.62 ? "empty" : r < 0.78 ? "reserved" : "busy";
        car.taxiStateTimer = 14 + Math.random() * 24;
      }
    }

    const accel = car.type === "moto" ? CAR_ACCEL * 1.7 : CAR_ACCEL;
    let limit = car.maxSpeed * (car.mode === "road" ? carRoads[car.seg].speedFactor : 1);
    // 앞에 사람(캐릭터)이 있으면 멈춘다 — 탑승 중엔 캐릭터 위치가 타고 있는 버스 자리와 똑같아져서
    // (숨긴 채 버스에 겹쳐 둔다) 뒤따르는 차가 "보행자가 차도에 서 있다"고 오판해 경적을 울리던
    // 버그가 있었다(2026-12-06) — 탑승 중엔 이 판정 자체를 건너뛴다.
    const ax = cp.x - car.x, az = cp.z - car.z;
    const ahead = ax * car.fx + az * car.fz;
    const side = Math.abs(ax * -car.fz + az * car.fx);
    if (busFlowState?.phase === "riding" || flyMode) car.blockedT = 0;
    else {
      const hitNow = !knockdownState && knockdownImmunity <= 0 && car.speed > 0.65
        && ahead > -car.len * 0.42 && ahead < car.len * 0.56
        && side < car.wid * 0.52 + 0.14
        && Math.abs(cp.y - (car.surfY ?? cp.y)) < 0.35;
      if (hitNow) {
        triggerCarKnockdown(car);
        car.speed = 0;
        hardBrake = true;
        car.diveTarget = Math.max(car.diveTarget || 0, car.type === "bus" ? 0.03 : 0.068);
        car.hazardTimer = Math.max(car.hazardTimer || 0, 3.6);
        limit = 0;
      } else if (ahead > 0 && ahead < car.len * 0.5 + 2.35 && side < car.wid * 0.5 + 0.3) {
        // 주행 중인 차 바로 앞으로 로이가 갑자기 뛰어들면 급정거(노즈다이브) + 타이어 마찰음 + 경적!
        if (!knockdownState && car.speed > 1.35 && ahead < car.len * 0.5 + 2.15) {
          hardBrake = true;
          car.diveTarget = Math.max(car.diveTarget || 0, car.type === "bus" ? 0.025 : 0.058);
          car.hazardTimer = Math.max(car.hazardTimer || 0, 1.9);
          if (!car.scripted && honkCooldown <= 0) {
            honkCooldown = 5.5;
            playTireScreech(0.65);
            playHorn(0.88);
          }
        }
        limit = Math.min(limit, speedToStopWithin(ahead - car.len * 0.5 - 0.35));
        // 차도에 서서 차를 오래 막고 있으면 "빵!"
        car.blockedT = !knockdownState && car.speed < 0.3 ? (car.blockedT || 0) + dt : 0;
        if (car.blockedT > 1.6 && honkCooldown <= 0 && !car.scripted && !characterOnCrossing()) {
          honkCooldown = 7;
          car.blockedT = 0;
          playHorn(0.8);
          showToast("🚗 빵! 차도에 서 있으면 위험해요 — 보도로 비켜요", 2400);
        }
      } else car.blockedT = 0;
    }

    // 횡단보도 건너는 행인이 앞에 있으면 부드럽게 양보·정차
    if (!car.scripted && crossingPeds.length) {
      for (let pi = 0; pi < crossingPeds.length; pi++) {
        const ped = crossingPeds[pi];
        const px = ped.x - car.x, pz = ped.z - car.z;
        const pa = px * car.fx + pz * car.fz;
        if (pa <= 0 || pa > car.len * 0.5 + 2.9) continue;
        const ps = Math.abs(px * -car.fz + pz * car.fx);
        if (ps < car.wid * 0.5 + 0.55) {
          limit = Math.min(limit, speedToStopWithin(pa - car.len * 0.5 - 0.48));
          if (car.speed > 1.5 && pa < car.len * 0.5 + 1.8) {
            hardBrake = true;
            car.diveTarget = Math.max(car.diveTarget || 0, car.type === "bus" ? 0.02 : 0.045);
          }
        }
      }
    }

    if (car.mode === "road") {
      const r = carRoads[car.seg];
      const endWhich = car.dir > 0 ? "b" : "a";

      // 택배 1톤 탑차 & 배달 오토바이: 도로변에 비상등을 켜고 잠시 정차했다 다시 출발
      if (!car.scripted && (car.type === "truck" || car.type === "moto")) {
        if ((car.curbStopTimer || 0) > 0) {
          car.curbStopTimer -= dt;
          limit = 0;
          car.hazardTimer = Math.max(car.hazardTimer || 0, 0.35);
          const targetShift = car.type === "truck" ? Math.min(0.55, Math.max(0, r.w * 0.5 - car.lane - 0.9)) : 0.35;
          car.curbShift = (car.curbShift || 0) + (targetShift - (car.curbShift || 0)) * Math.min(1, dt * 4);
          if (car.curbStopTimer <= 0) {
            car.curbStopTimer = 0;
            car.curbNextIn = car.type === "truck" ? (20 + Math.random() * 18) : (24 + Math.random() * 22);
            car.blinker = -1;
          }
        } else {
          car.curbShift = (car.curbShift || 0) * Math.exp(-3.5 * dt);
          if (car.curbShift > 0.08) car.blinker = -1; // 다시 차로 합류 좌측 깜빡이
          car.curbNextIn = (car.curbNextIn ?? 16) - dt;
          if (car.curbNextIn <= 0) {
            const distFromA = car.s - r.gapA;
            const distFromB = r.L - r.gapB - car.s;
            const okRoad = !r.deck && r.speedFactor <= 1.05 && r.w >= 8 && r.w <= 22 && r.L > 26 && distFromA > 11 && distFromB > 13;
            const rearBusy = cars.some((o) => o !== car && o.active && o.mode === "road" && o.seg === car.seg && o.dir === car.dir && Math.abs(o.lane - car.lane) < 0.5 && (car.s - o.s) * car.dir > 0 && (car.s - o.s) * car.dir < 11);
            if (okRoad && !rearBusy) {
              car.curbStopTimer = car.type === "truck" ? (7 + Math.random() * 5) : (4 + Math.random() * 2.8);
              car.blinker = 1;
            } else {
              car.curbNextIn = 5 + Math.random() * 6;
            }
          }
        }
      }

      // 신호
      const sig = signalStateFor(car.seg, endWhich);
      if (sig && sig !== "G") {
        const arm = signalArms.get(`${car.seg}:${endWhich}`);
        const stopS = car.dir > 0 ? r.L - arm.stopFromEnd : arm.stopFromEnd;
        const toStop = (stopS - car.s) * car.dir; // raw, 정지선까지
        if (toStop > -0.3 && !(sig === "Y" && toStop < 3)) {
          limit = Math.min(limit, speedToStopWithin((toStop - 0.4) * W - car.len * 0.5));
        }
      }
      // 길 중간 횡단보도 신호(이 차가 달리는 방향에서 다가오는 쪽 정지선)
      const midArms = midSignalsBySeg.get(car.seg);
      if (midArms) {
        for (const arm of midArms) {
          if (arm.dirSign !== car.dir) continue;
          const st = armVehicleState(arm);
          if (st === "G") continue;
          const toStop = (arm.sStop - car.s) * car.dir;
          if (toStop > -0.3 && !(st === "Y" && toStop < 3)) {
            limit = Math.min(limit, speedToStopWithin((toStop - 0.4) * W - car.len * 0.5));
          }
        }
      }
      // 버스정류장: 노선 버스는 busline.csv 순서의 목표 정류장에 정차하고 다음 정류장으로 이동한다
      let stopCandidate = null;
      let stopCandidateTo = Infinity;
      let stopHasRoute = false;
      if (car.type === "bus") {
        if (car.awaitingBoard) {
          limit = 0;
        } else if (car.dwell > 0) {
          // 출발 직전 1.3초 동안 좌측 깜빡이 점멸
          if (car.dwell < 1.35) car.blinker = -1;
          // 정차 중(출발 전)에 플레이어가 대기 중이거나, 예약 없이 버스 앞으로 다가오면 바로 탑승 가능
          if (car.lastStop && character && !currentErrand && !is3DWorldPaused() && car.boardDeclinedStop !== car.lastStop) {
            const stStopId = car.lastStop.stopId || (car.lastStop.place?.stopId != null ? normalizeStopId(car.lastStop.place.stopId) : "");
            const busLabel = car.busNo || busDefs[car.busType]?.label || "버스";
            if (busFlowState?.phase === "waiting" && stStopId && busFlowState.stopId === stStopId) {
              car.awaitingBoard = true;
              window.onBusArrival?.({ label: busLabel, stopId: stStopId, car });
            } else if (
              !car.alightPromptOpen &&
              busFlowState?.phase === "riding" &&
              busFlowState.car === car &&
              car.playerRequestedStop &&
              stStopId
            ) {
              car.dwell = Math.max(car.dwell, 6.0);
              car.alightPromptOpen = true;
              window.onBusStopDisembarkChoice?.(stStopId, busLabel, car);
            } else if (!busFlowState && !busPromptBusy && playerNearStoppedBus(car)) {
              promptDirectBusBoard(car, true);
            }
          }
          if (!car.awaitingBoard) {
            // 탑승 중 하차벨을 눌렀는데 휴대폰 등 다른 대화창이 열려 있으면 닫힐 때까지 정차를 유지한다
            if (busFlowState?.phase === "riding" && busFlowState.car === car && car.playerRequestedStop && !car.alightPromptOpen && is3DWorldPaused()) {
              car.dwell = Math.max(car.dwell, 1.5);
            } else {
              car.dwell -= dt;
            }
            limit = 0;
            if (car.dwell <= 0) {
              car.dwell = 0;
              car.boardDeclinedStop = null;
              playBusAirBrake(car, true); // 출발 시 짧은 에어브레이크 해제음("칙!")
              // 하차벨을 누르고 도착했는데 선택 없이 버스가 출발해 버렸다면 선택 창을 닫고 기사님 잔소리를 띄운다
              if (car.alightPromptOpen) {
                car.alightPromptOpen = false;
                car.playerRequestedStop = false;
                window.dismissChoicePrompt?.("busAlight", "departed");
              }
              // 정류장을 출발하는 순간 전광판을 바로 갱신한다(도착해서가 아니라 출발해서)
              if (busFlowState?.phase === "riding" && busFlowState.car === car && car.lastStop) {
                showBusLed(car.lastStop, car);
              }
            }
          } else {
            limit = 0;
          }
        } else {
          const hasRoute = car.routeStops && car.routeStops.length >= 2;
          stopHasRoute = hasRoute;
          const targetStop = hasRoute ? car.routeStops[car.routeStopIdx] : null;
          // 다음 도로 초입 바로 뒤에 정류장이 있는 경우에도 진입 전 도로에서부터 미리 감속한다
          if (hasRoute && targetStop && car.lastStop !== targetStop && (targetStop.seg !== car.seg || targetStop.dir !== car.dir)) {
            const lookAhead = busDistToTargetStop(car, targetStop, 45);
            if (lookAhead !== null && lookAhead >= -6 && lookAhead <= 45) {
              limit = Math.min(limit, speedToStopWithin(Math.max(0, lookAhead) * W));
            }
          }
          const candidates = hasRoute
            ? (targetStop && targetStop.seg === car.seg ? [targetStop] : [])
            : (busStopsBySeg.get(car.seg) || []);
          for (const st of candidates) {
            if (st.dir !== car.dir || car.lastStop === st) continue;
            const to = (st.s - car.s) * car.dir; // raw, 정류장까지
            if (to < -6 || to > 45) continue;
            limit = Math.min(limit, speedToStopWithin(Math.max(0, to) * W));
            if (to > 0 && to < 24) car.blinker = 1; // 정류장 진입 우측 깜빡이
            stopCandidate = st;
            stopCandidateTo = to;
            break;
          }
        }
      }
      // 앞차(같은 도로·방향·차로에서 가장 가까운 앞차)
      let lead = null, gapRaw = Infinity;
      cars.forEach((o) => {
        if (o === car || !o.active || o.mode !== "road" || o.seg !== car.seg || o.dir !== car.dir || Math.abs(o.lane - car.lane) > 0.5) return;
        const d = (o.s - car.s) * car.dir;
        if (d > 0 && d < gapRaw) { gapRaw = d; lead = o; }
      });
      if (lead) limit = Math.min(limit, speedToStopWithin(gapRaw * W - (car.len + lead.len) * 0.5 - 0.25));
      const decelRate = hardBrake ? CAR_DECEL * 2.1 : CAR_DECEL;
      car.speed += Math.max(-decelRate * dt, Math.min(accel * dt, limit - car.speed));
      car.speed = Math.max(0, car.speed);
      const nextS = car.s + (car.dir * car.speed * dt) / W;
      // 정류장 정차 판정: 충분히 감속해 정류장 앞에 섰거나, 이번 스텝에 정류장 지점을 지나치려 하면
      // 지나쳐서 되돌아오는(이중 유턴) 일 없이 정류장에 정확히 멈춰 세운다.
      if (stopCandidate) {
        const nextTo = (stopCandidate.s - nextS) * car.dir;
        const arrived = (stopCandidateTo < 1.5 && car.speed < 0.35) || (stopCandidateTo >= -1.0 && nextTo <= 0);
        if (arrived) {
          if (stopCandidateTo >= -1.0 && nextTo <= 0) car.s = stopCandidate.s;
          car.speed = 0;
          playBusAirBrake(car, false); // 버스 정류장 정차 에어브레이크("치이이익—")
          // 플레이어가 타고 있는데 이 정류장에서 내리겠다고 벨을 안 눌렀으면, 굳이 다른 승객
          // 승하차 시간(4~7초)까지 기다릴 필요 없이 1초만 서 있다가 바로 출발한다.
          const riderStaysOn = busFlowState?.phase === "riding" && busFlowState.car === car && !car.playerRequestedStop;
          car.dwell = riderStaysOn ? 1.0 : BUS_DWELL_MIN + Math.random() * (BUS_DWELL_MAX - BUS_DWELL_MIN);
          car.lastStop = stopCandidate; // 다 기다리면 이 정류장은 지나간다
          car.boardDeclinedStop = null;
          if (car.isShuttle && stopCandidate === car.shuttleHomeStop) { finishAcademyShuttle(car, true); return; } // 집 앞 도착: 내리고 버스는 거둔다
          if (stopHasRoute) {
            car.routeStopIdx = (car.routeStopIdx + 1) % car.routeStops.length;
            planBusToCurrentTarget(car);
          }
          // 플레이어가 이 정류장에서 기다리는 중이거나 정류장 바로 앞에 서 있으면 탑승 여부를 묻고,
          // 플레이어가 이 버스를 타고 있었으면 BUS STOP을 눌렀을 때 여기서 내린다.
          const stStopId = stopCandidate.stopId || (stopCandidate.place.stopId != null ? normalizeStopId(stopCandidate.place.stopId) : "");
          const busLabel = car.busNo || busDefs[car.busType]?.label || "버스";
          if (stStopId && !currentErrand && !is3DWorldPaused()) {
            if (busFlowState?.phase === "waiting" && busFlowState.stopId === stStopId) {
              car.awaitingBoard = true;
              window.onBusArrival?.({ label: busLabel, stopId: stStopId, car });
            } else if (busFlowState?.phase === "riding" && busFlowState.car === car && car.playerRequestedStop) {
              // 하차 선택할 시간(최소 6초)을 두고, 그 안에 안 고르면 출발 시 자동으로 닫힌다
              car.dwell = Math.max(car.dwell, 6.0);
              car.alightPromptOpen = true;
              window.onBusStopDisembarkChoice?.(stStopId, busLabel, car);
            } else if (!busFlowState && !busPromptBusy && character) {
              const dPlayer = Math.hypot(cp.x - stopCandidate.place.x * W, cp.z - stopCandidate.place.z * W);
              if (dPlayer <= BUS_BOARD_RADIUS || playerNearStoppedBus(car)) {
                promptDirectBusBoard(car, false);
              }
            }
          }
        } else {
          car.s = nextS;
        }
      } else {
        car.s = nextS;
      }
      const laneOff = (car.type === "moto" ? (car.latOff || 0) : 0) + (car.curbShift || 0);
      const pose = carRoadPose(r, car.s, car.dir, car.lane + laneOff);
      car.x = pose.x; car.z = pose.z; car.fx = pose.fx; car.fz = pose.fz;
      const turnAt = car.dir > 0 ? r.L - r.gapB : r.gapA;
      if (!car.dwell && !car.awaitingBoard && !(car.curbStopTimer > 0) && ((car.dir > 0 && car.s >= turnAt) || (car.dir < 0 && car.s <= turnAt))) startCarTurn(car);
    } else if (car.mode === "alley") {
      // 골목 이벤트 차: 골목 가운데를 따라 큰길 쪽으로 나온다(멈춤·급정거는 updateAlleyEvent가 speedCap으로 정한다)
      const al = car.alley;
      car.speed += Math.max(-CAR_DECEL * 1.8 * dt, Math.min(accel * dt, Math.min(limit, al.speedCap) - car.speed));
      car.speed = Math.max(0, car.speed);
      car.s += (al.dir * car.speed * dt) / W;
      const pose = carRoadPose(al.r, car.s, al.dir, al.lane);
      car.x = pose.x; car.z = pose.z; car.fx = pose.fx; car.fz = pose.fz;
      if ((al.dir > 0 && car.s >= al.sTurn) || (al.dir < 0 && car.s <= al.sTurn)) startAlleyExitTurn(car);
    } else {
      const tn = car.turn;
      if (tn.turnDir) car.blinker = tn.turnDir;
      if (car.type === "bus" && car.routeStops && car.routeStops.length >= 2 && !car.awaitingBoard && car.dwell <= 0) {
        const targetStop = car.routeStops[car.routeStopIdx];
        if (targetStop && car.lastStop !== targetStop) {
          const lookAhead = busDistToTargetStop(car, targetStop, 45);
          if (lookAhead !== null && lookAhead >= -6 && lookAhead <= 45) {
            limit = Math.min(limit, speedToStopWithin(Math.max(0, lookAhead) * W));
          }
        }
      }
      const decelRate = hardBrake ? CAR_DECEL * 2.1 : CAR_DECEL;
      car.speed += Math.max(-decelRate * dt, Math.min(accel * dt, Math.min(limit, car.maxSpeed * 0.75) - car.speed));
      car.speed = Math.max(0, car.speed);
      tn.t = Math.min(1, tn.t + (car.speed * dt) / tn.len);
      const t = tn.t, w = 1 - t;
      const b0 = w * w * w, b1 = 3 * w * w * t, b2 = 3 * w * t * t, b3 = t * t * t;
      const x = b0 * tn.p0.x + b1 * tn.c1.x + b2 * tn.c2.x + b3 * tn.p1.x;
      const z = b0 * tn.p0.z + b1 * tn.c1.z + b2 * tn.c2.z + b3 * tn.p1.z;
      // 큐빅 베지어 1차 미분(접선) — t=0/1에서 각각 진입·진출 방향과 정확히 일치한다
      const dx = 3 * w * w * (tn.c1.x - tn.p0.x) + 6 * w * t * (tn.c2.x - tn.c1.x) + 3 * t * t * (tn.p1.x - tn.c2.x);
      const dz = 3 * w * w * (tn.c1.z - tn.p0.z) + 6 * w * t * (tn.c2.z - tn.c1.z) + 3 * t * t * (tn.p1.z - tn.c2.z);
      const dl = Math.hypot(dx, dz) || 1;
      car.x = x; car.z = z; car.fx = dx / dl; car.fz = dz / dl;
      if (tn.t >= 1) {
        Object.assign(car, { mode: "road", seg: tn.next.seg, dir: tn.next.dir, s: tn.next.s, lane: tn.next.lane, turn: null });
      }
    }
    const decelNow = (prevSpeed - car.speed) / Math.max(dt, 1e-4);
    car.braking = hardBrake || decelNow > 0.65 || (car.speed < 0.22 && !(car.curbStopTimer > 0));
    if (car.type === "moto") {
      // 꺾을 때 도는 쪽으로 몸을 기울인다(빠르게 돌수록 더)
      const yaw = Math.atan2(car.fx, car.fz);
      let dy = car.prevYaw === undefined ? 0 : yaw - car.prevYaw;
      if (dy > Math.PI) dy -= 2 * Math.PI;
      else if (dy < -Math.PI) dy += 2 * Math.PI;
      car.prevYaw = yaw;
      const target = Math.max(-0.42, Math.min(0.42, (-dy / Math.max(dt, 1e-3)) * car.speed / 20));
      car.lean += (target - car.lean) * Math.min(1, dt * 5);
    }
  });
  }
  // 그리기(종류별로 활성인 것만 앞쪽 칸에 모아서)
  const { wheels, shadow, motoBody, rider, helmet, deliveryBox, brakeLights, signalLights, headLights, headBeams, taxiSign } = carMeshes;
  const m = new THREE.Matrix4(), part = new THREE.Matrix4(), base = new THREE.Matrix4(), sc = new THREE.Matrix4();
  const _glbVehicleScratch = new THREE.Vector3(); // base.decompose() 스케일 받이용 — glb 차체의 scale(WORLD_SCALE)은 안 건드린다
  const y0 = ROAD_LAYER_BASE_Y + 0.006; // 도로 표면 바로 위(그림자 판 높이) — 실제 높이는 그 자리 지형을 더한다
  const pitchM = new THREE.Matrix4();
  const lightsNightOn = nightLevel > 0.25;
  let nAll = 0, nW = 0, nMoto = 0, nBrake = 0, nSig = 0, nHead = 0, nBeam = 0, nTaxiSign = 0;
  let taxiSignColorDirty = false;
  const putLamp = (mesh, idx, lx, ly, lz, sx, sy) => {
    m.multiplyMatrices(base, part.makeTranslation(lx, ly, lz));
    mesh.setMatrixAt(idx, m.multiply(sc.makeScale(sx, sy, 1)));
  };
  cars.forEach((c) => {
    if (c.model) c.model.visible = false; // 이번 프레임에 active인 승용차·택배차·버스만 다시 켠다
    if (c.modelHi) c.modelHi.visible = false;
    if (c.modelLo) c.modelLo.visible = false;
  });
  cars.forEach((car) => {
    if (!car.active) return;
    if (car.type === "truck" || (car.type === "car" && (!car.model || !car.modelHi || (carProxyKey(car.carKey) && !car.modelLo)))) ensureCarVisual(car); // 모델이 다 생길 때까지만
  });
  updateCarLod();
  cars.forEach((car) => {
    if (!car.active) return;
    if (car.type === "truck") { /* 위에서 준비했다 */ }
    else if (car.type === "bus") ensureBusVisual(car);
    // 실제 지형: 차 앞뒤 끝의 높이로 앞뒤 기울기, 가운데 높이로 위치
    const hl = car.len * 0.5;
    const onRoad = car.mode === "road" ? carRoads[car.seg] : null;
    let hF, hB;
    if (onRoad && onRoad.deck) {
      const ds = (hl / WORLD_SCALE) * car.dir;
      hF = onRoad.deck(car.s + ds); hB = onRoad.deck(car.s - ds);
    } else {
      const pref = onRoad ? null : car.surfY;
      hF = vehicleSurfaceY(car.x + car.fx * hl, car.z + car.fz * hl, pref);
      hB = vehicleSurfaceY(car.x - car.fx * hl, car.z - car.fz * hl, pref);
    }
    car.surfY = (hF + hB) / 2;
    const pitchAngle = -Math.atan2(hF - hB, car.len) + (car.divePitch || 0);
    base.makeRotationY(Math.atan2(car.fx, car.fz)).multiply(pitchM.makeRotationX(pitchAngle)).setPosition(car.x, y0 + (hF + hB) / 2, car.z);
    shadow.setMatrixAt(nAll, m.multiplyMatrices(base, part.makeScale(car.wid * 0.75, 1, car.len * 0.62)));

    let hideVehicleLamps = false;
    if (car.type === "bus") {
      car.groundY = y0 + (hF + hB) / 2;
      car.pitch = Math.atan2(hF - hB, car.len);
      const isRidingThis = busFlowState?.phase === "riding" && busFlowState.car === car;
      hideVehicleLamps = isRidingThis && busViewMode !== "sky";
      if (car.model) {
        // 1인칭 시점(운전자뷰·좌측뷰·우측뷰)에선 버스 외형이 카메라 시야를 가리지 않게 잠시 숨긴다
        car.model.visible = !hideVehicleLamps;
        base.decompose(car.model.position, car.model.quaternion, _glbVehicleScratch);
      }
      // 이 버스를 타고 있는 중이면 캐릭터(숨긴 채)를 버스 위치에 그대로 붙여서 카메라가 따라가게 한다
      if (isRidingThis && character) {
        const heading = Math.atan2(car.fx, car.fz);
        const rawRideY = car.groundY + 0.12;
        const smoothAlpha = 1 - Math.exp(-10 * dt);
        if (ridingBusLastHeading === null) {
          ridingBusLastHeading = heading;
          ridingBusSmoothedGroundY = rawRideY;
        } else {
          let dHeading = heading - ridingBusLastHeading;
          while (dHeading > Math.PI) dHeading -= Math.PI * 2;
          while (dHeading < -Math.PI) dHeading += Math.PI * 2;
          const dHeadingSmoothed = dHeading * smoothAlpha;
          camYaw += dHeadingSmoothed; // 사용자가 맞춰 둔 상대 각도는 그대로, 변한 만큼만 같이 돈다
          ridingBusLastHeading += dHeadingSmoothed;
          ridingBusSmoothedGroundY += (rawRideY - ridingBusSmoothedGroundY) * smoothAlpha;
        }
        character.position.set(car.x, ridingBusSmoothedGroundY, car.z);
        character.rotation.y = ridingBusLastHeading;
      }
    } else if (car.type === "moto") {
      base.multiply(part.makeRotationZ(car.lean || 0)); // 기울기는 바퀴 닿는 땅을 축으로
      motoBody.setMatrixAt(nMoto, base);
      rider.setMatrixAt(nMoto, base);
      helmet.setMatrixAt(nMoto, base);
      deliveryBox.setMatrixAt(nMoto, base);
      if (car.colorSlot !== nMoto) {
        motoBody.setColorAt(nMoto, new THREE.Color(MOTO_COLORS[car.index % MOTO_COLORS.length]));
        rider.setColorAt(nMoto, new THREE.Color(MOTO_JACKETS[car.index % MOTO_JACKETS.length]));
        helmet.setColorAt(nMoto, new THREE.Color(MOTO_HELMETS[car.index % MOTO_HELMETS.length]));
        deliveryBox.setColorAt(nMoto, new THREE.Color(MOTO_BOX_COLORS[car.index % MOTO_BOX_COLORS.length]));
        [motoBody, rider, helmet, deliveryBox].forEach((mesh) => { mesh.instanceColor.needsUpdate = true; });
        car.colorSlot = nMoto;
      }
      for (const wz of [0.125, -0.11]) {
        m.multiplyMatrices(base, part.makeTranslation(0, 0.05, wz));
        wheels.setMatrixAt(nW++, m.multiply(sc.makeScale(0.6, 1.1, 1.1)));
      }
      nMoto++;
    } else {
      if (car.model) {
        car.model.visible = true;
        base.decompose(car.model.position, car.model.quaternion, _glbVehicleScratch);
      }
    }

    // 등화류: 승용차는 차체 자체 발광(emissive) + 야간 도로면 헤드라이트 빛줄기,
    // 버스·택배차·오토바이는 부드러운 원형 글로우 스프라이트 + 도로면 빛줄기
    if (!hideVehicleLamps && (car.type === "moto" || car.model)) {
      const vb = car.type === "moto"
        ? { hw: 0.045, h: 0.24, frontZ: 0.145, rearZ: -0.21 }
        : (car.visBox || { hw: car.wid * 0.48, h: car.type === "bus" ? 0.42 : 0.24, frontZ: car.len * 0.48, rearZ: -car.len * 0.48 });
      const hazardOn = (car.hazardTimer || 0) > 0;
      const sigRight = blinkOn && (hazardOn || car.blinker === 1);
      const sigLeft = blinkOn && (hazardOn || car.blinker === -1);

      // 1) 승용차: 차체 자체 발광 셰이더 유니폼 갱신 (네모 박스 없음!)
      if (car.lampUniform) {
        car.lampUniform.value.set(
          lightsNightOn ? 1 : 0,
          car.braking ? 1 : 0,
          sigLeft ? 1 : 0,
          sigRight ? 1 : 0
        );
      } else {
        // 2) 버스·택배차·오토바이: 부드러운 원형 글로우 스프라이트
        const rearY = car.type === "bus" ? vb.h * 0.28 : car.type === "truck" ? vb.h * 0.24 : 0.145;
        const frontY = car.type === "bus" ? vb.h * 0.25 : car.type === "truck" ? vb.h * 0.26 : 0.21;
        const rearZ = vb.rearZ - 0.01;
        const frontZ = vb.frontZ + 0.01;
        const glowS = car.type === "moto" ? 0.055 : car.type === "bus" ? 0.11 : 0.085;
        if (car.braking) {
          if (car.type === "moto") {
            putLamp(brakeLights, nBrake++, 0, rearY, rearZ, glowS, glowS * 0.8);
          } else {
            putLamp(brakeLights, nBrake++, -vb.hw * 0.72, rearY, rearZ, glowS, glowS * 0.85);
            putLamp(brakeLights, nBrake++, vb.hw * 0.72, rearY, rearZ, glowS, glowS * 0.85);
          }
        }
        const sigS = car.type === "moto" ? 0.042 : 0.068;
        if (sigRight) {
          putLamp(signalLights, nSig++, -vb.hw * 0.88, rearY, rearZ, sigS, sigS);
          putLamp(signalLights, nSig++, -vb.hw * 0.88, frontY, frontZ, sigS, sigS);
        }
        if (sigLeft) {
          putLamp(signalLights, nSig++, vb.hw * 0.88, rearY, rearZ, sigS, sigS);
          putLamp(signalLights, nSig++, vb.hw * 0.88, frontY, frontZ, sigS, sigS);
        }
        if (lightsNightOn) {
          if (car.type === "moto") {
            putLamp(headLights, nHead++, 0, frontY, frontZ, 0.075, 0.075);
          } else {
            putLamp(headLights, nHead++, -vb.hw * 0.68, frontY, frontZ, glowS, glowS * 0.85);
            putLamp(headLights, nHead++, vb.hw * 0.68, frontY, frontZ, glowS, glowS * 0.85);
          }
        }
      }
      // 3) 야간·해질녘 아스팔트 바닥 헤드라이트 빛줄기 (전 차량 공용 1드로우콜)
      if (lightsNightOn) {
        const beamLen = car.type === "moto" ? 0.78 : car.type === "bus" ? 1.55 : 1.32;
        const beamW = car.type === "moto" ? 0.28 : Math.max(0.46, vb.hw * 3.1);
        m.multiplyMatrices(base, part.makeTranslation(0, 0.012, vb.frontZ + beamLen * 0.48));
        headBeams.setMatrixAt(nBeam++, m.multiply(sc.makeScale(beamW, 1, beamLen)));
      }
      // 4) 서울 택시 지붕 빈차/예약 LED 표시등
      if (car.carKey === "taxi" && car.type === "car") {
        m.multiplyMatrices(base, part.makeTranslation(0, vb.h + 0.014, (vb.frontZ + vb.rearZ) * 0.5 + 0.02));
        taxiSign.setMatrixAt(nTaxiSign, m);
        taxiSign.setColorAt(nTaxiSign, TAXI_SIGN_COLORS[car.taxiState || "empty"] || TAXI_SIGN_COLORS.empty);
        taxiSignColorDirty = true;
        nTaxiSign++;
      }
      // 5) 경찰차 지붕 경광등(빨강·파랑 교대 점멸, taxiSign 인스턴스 공유 — 추가 드로우콜 0)
      if (car.carKey === "police" && car.type === "car") {
        const strobeRed = Math.floor(vehicleBlinkClock * 5.2) % 2 === 0;
        const barY = vb.h - 0.008;
        const barZ = (vb.frontZ + vb.rearZ) * 0.5 - 0.048;
        m.multiplyMatrices(base, part.makeTranslation(strobeRed ? 0.046 : -0.046, barY, barZ)).multiply(sc.makeScale(0.62, 0.52, 0.95));
        taxiSign.setMatrixAt(nTaxiSign, m);
        taxiSign.setColorAt(nTaxiSign, strobeRed ? POLICE_STROBE_RED : POLICE_STROBE_BLUE);
        taxiSignColorDirty = true;
        nTaxiSign++;
      }
    }
    nAll++;
  });
  shadow.count = nAll;
  wheels.count = nW;
  motoBody.count = rider.count = helmet.count = deliveryBox.count = nMoto;
  brakeLights.count = nBrake;
  signalLights.count = nSig;
  headLights.count = nHead;
  headBeams.count = nBeam;
  taxiSign.count = nTaxiSign;
  if (taxiSignColorDirty && taxiSign.instanceColor) taxiSign.instanceColor.needsUpdate = true;
  carMeshes.all.forEach((mesh) => { mesh.instanceMatrix.needsUpdate = true; });
}

// ════════════════════════════════════════════════════════════════════════════
// ── 걷는 행인: 캐릭터 주변 보도 위를 오가는 사람들(몸통·머리·팔다리를 종류별 인스턴스 하나로) ──
// 보도를 만들 때 남겨 둔 보도 중앙선(pedPaths)을 따라 걷다가 끝에서 돌아서고, 멀어지면 캐릭터 근처 보도로
// 다시 보낸다. 그중 몇 명은 "수상한 사람"(검은 코트·모자·선글라스) — 캐릭터가 다가가면 멈춰 서서 쳐다본다
// (안내·이벤트는 나중에 따로 만든다). 부담이 크면 PED_COUNT를 줄이거나 0으로 두면 된다.
// ════════════════════════════════════════════════════════════════════════════
const PED_COUNT = 40; // 최대 설정값(40명)까지 담을 수 있도록 풀 크기를 40으로 확보
const PED_SUSPICIOUS = 2; // 위 인원 중 수상한 사람 수
const PED_COUNT_KEY = "roymaker-ped-count-v1";
const PED_COUNT_CHOICES = [15, 20, 30, 40];
const DEFAULT_PED_MAX_COUNT = 30;
let pedMaxCount = (() => {
  try {
    const v = Number(localStorage.getItem(PED_COUNT_KEY));
    if (PED_COUNT_CHOICES.includes(v)) return v;
  } catch (err) { /* ignore */ }
  return DEFAULT_PED_MAX_COUNT;
})();
function currentAllowedNormalPeds() {
  const activeMax = Math.max(1, Math.min(PED_COUNT, pedMaxCount));
  const normalMax = Math.max(1, activeMax - PED_SUSPICIOUS);
  return Math.round(normalMax * pedDensity(worldHour));
}
window.set3DPedMaxCount = function set3DPedMaxCount(count) {
  const v = Number(count);
  if (!PED_COUNT_CHOICES.includes(v)) return;
  pedMaxCount = v;
  const allowed = currentAllowedNormalPeds();
  peds.forEach((ped) => {
    if (ped.type !== "suspicious" && ped.slot >= allowed && ped.active && !ped.talking) {
      ped.active = false;
    }
  });
  pedRespawnTimer = 1;
};
const PED_SPAWN_MAX = 30;
const PED_DESPAWN = 42;
const SUSPICIOUS_WATCH_RANGE = 3.2; // 이 안으로 오면 멈춰 서서 캐릭터를 쳐다본다
const PED_SHIRTS = [0x2f6db5, 0xd94d4d, 0xf2c14e, 0x3a9d5d, 0xf2f2f2, 0x6b4fa3, 0xe58b3a, 0x222831, 0x8fb8de];
const PED_PANTS = [0x2b3442, 0x3b4f7a, 0x1d1f22, 0x6b5b4b, 0x5a6470];
const PED_SKIN = [0xf1c9a5, 0xe0b088, 0xd29b74];
const SUSPICIOUS_COAT = 0x2e2a27;
const SUSPICIOUS_PANTS = 0x18191b;
// 아이 행인(등하교 시간에 학교 근처): 조금 작고 밝은 옷, 책가방
const KID_SCALE = 0.78;
const KID_SHIRTS = [0xffd23f, 0xff7aa8, 0x6cc4ff, 0x7bd389, 0xffa24c, 0xb08cff];
const KID_PANTS = [0x2b59c3, 0x34495e, 0x8e44ad, 0x1f6f8b];
const KID_PACKS = [0xe8483b, 0x2f80ed, 0xf2c94c, 0x27ae60, 0xff6f91];
// 시간대가 바뀌어 사람·차를 줄일 때 눈앞에서 갑자기 사라지지 않게: 카메라 뒤쪽이거나 충분히 멀 때만 치운다
function safeToHide(x, z) {
  const cp = character.position;
  const dx = x - cp.x, dz = z - cp.z;
  const d = Math.hypot(dx, dz);
  if (d > 24) return true;
  return d > 4 && dx * -Math.sin(camYaw) + dz * -Math.cos(camYaw) < 0;
}
// 시간대별 차 수(최대 대비) — 한밤·새벽엔 한산하고 버스는 0~5시에 안 다닌다(배달 오토바이는 밤에도 다닌다)
function carDensity(h) {
  if (h < 5) return 0.35;
  if (h < 6.5) return 0.6;
  if (h >= 22) return 0.7;
  return 1;
}
// 시간대별 행인 수(최대 인원 대비) — 출근·등교(7~9시)와 저녁(17~20시)이 가장 붐비고 새벽엔 드물다
function pedDensity(h) {
  if (h < 5) return 0.12;
  if (h < 7) return 0.35;
  if (h < 9) return 1;
  if (h < 12) return 0.7;
  if (h < 14) return 0.85;
  if (h < 17) return 0.75;
  if (h < 20) return 1;
  if (h < 22) return 0.55;
  return 0.3;
}
// 시간대별로 사람이 몰리는 곳: 등하교 시간엔 학교, 저녁엔 마트·편의점 — { pts: [[x,z]...](월드), kids }
let pedHotspots = null;
function pedSpawnTargets(h) {
  if (!pedHotspots) {
    const at = (types) => PLACES.filter((p) => types.includes(p.type)).map((p) => [p.x * WORLD_SCALE, p.z * WORLD_SCALE]);
    pedHotspots = { school: at(["학교"]), mart: at(["중형마트", "대형마트", "마트", "편의점"]) };
  }
  if ((h >= 7 && h < 9.5) || (h >= 13 && h < 16.5)) return { pts: pedHotspots.school, kids: true };
  if (h >= 16.5 && h < 20.5) return { pts: pedHotspots.mart, kids: false };
  return null;
}
const pedPaths = []; // { pts: [[x,z]...], cum, len } — 월드 좌표
let peds = [];
let pedMeshes = null;
let pedRespawnTimer = 0;

// ── 동네 생활 행동 데이터(버스정류장 대기·승하차 / 신호등 횡단보도 / 상가 잠시 멈춤) ──
// 시작 시 한 번만 사전 계산해 매 프레임 CPU·드로우콜 부담을 거의 0으로 유지한다.
const SHOP_PAUSE_TYPES = new Set(["편의점", "카페", "음식점", "마트", "중형마트", "대형마트", "약국", "빵집", "분식", "상가"]);
let busStopPedSpots = []; // { entry, wx, wz, roadFx, roadFz, oncomingFx, oncomingFz, waitSpots:[{x,z,y}], walkTarget }
let pedCrossings = [];    // { cx, cz, rx, rz, hx, hz, halfW, depthW, arm, ends:{ pos, neg } }
let shopPausePts = [];    // [{ x, z }] (월드 좌표)

function findNearestPedPathPoint(wx, wz, maxDist = 4.0) {
  let best = null;
  const near = pedPathsNear(wx, wz, maxDist);
  for (let pi = 0; pi < near.length; pi++) {
    const path = near[pi];
    const pts = path.pts, cum = path.cum;
    for (let i = 0; i < pts.length - 1; i++) {
      const ax = pts[i][0], az = pts[i][1];
      const dx = pts[i + 1][0] - ax, dz = pts[i + 1][1] - az;
      const l2 = dx * dx + dz * dz;
      if (l2 < 1e-9) continue;
      const t = Math.max(0, Math.min(1, ((wx - ax) * dx + (wz - az) * dz) / l2));
      const px = ax + dx * t, pz = az + dz * t;
      const dist = Math.hypot(wx - px, wz - pz);
      if (dist <= maxDist && (!best || dist < best.dist)) {
        best = { path, d: cum[i] + Math.sqrt(l2) * t, dist };
      }
    }
  }
  return best;
}

function buildPedBehaviorSpots() {
  busStopPedSpots = [];
  pedCrossings = [];
  shopPausePts = [];
  pedPaths.forEach((p) => { p.crossings = []; });

  const W = WORLD_SCALE;

  // 1) 상가·편의점 구경/잠시 멈춤 포인트
  for (const p of PLACES) {
    if (p && SHOP_PAUSE_TYPES.has(p.type) && Number.isFinite(p.x) && Number.isFinite(p.z)) {
      shopPausePts.push({ x: p.x * W, z: p.z * W });
    }
  }

  // 2) 버스정류장 대기·승하차 스팟 (도로를 바라보고 서며, 가끔 버스 오는 방향을 살핀다)
  for (const list of busStopsBySeg.values()) {
    for (const entry of list) {
      const r = carRoads[entry.seg];
      if (!r || !entry.place) continue;
      const q = nearestOnRawPolyline(r.pts, r.cum, entry.place.x, entry.place.z);
      // 정류장 → 도로 중심 단위벡터
      let toRoadX = q.x - entry.place.x, toRoadZ = q.z - entry.place.z;
      const toRoadL = Math.hypot(toRoadX, toRoadZ);
      if (toRoadL < 1e-3) {
        // 정류장이 도로 중심과 겹치면 진행방향 왼쪽으로 도로 방향 보정
        toRoadX = q.dz * entry.dir;
        toRoadZ = -q.dx * entry.dir;
      } else {
        toRoadX /= toRoadL; toRoadZ /= toRoadL;
      }
      // 버스 진행 방향(along) 및 다가오는 버스 방향(oncoming = -along)
      const alongX = q.dx * entry.dir, alongZ = q.dz * entry.dir;
      const oncomingFx = -alongX, oncomingFz = -alongZ;

      // 대기 기준점: 정류장 표지/쉘터 앞쪽(도로 방향 1.15m), 차도 경계(r.w/2 + 1.05m) 안쪽으로는 들어가지 않게 클램프
      const minDistFromCenter = r.w * 0.5 + 1.05;
      const baseDistFromCenter = Math.max(minDistFromCenter, Math.min(toRoadL - 1.15, r.w * 0.5 + 3.2));
      const anchorRawX = q.x - toRoadX * baseDistFromCenter;
      const anchorRawZ = q.z - toRoadZ * baseDistFromCenter;

      const waitSpots = [-1.05, 0, 1.05].map((offRaw) => {
        const wx = (anchorRawX + alongX * offRaw) * W;
        const wz = (anchorRawZ + alongZ * offRaw) * W;
        return { x: wx, z: wz, y: groundHeightAt(wx, wz) };
      });
      const wx = anchorRawX * W, wz = anchorRawZ * W;
      busStopPedSpots.push({
        entry,
        wx, wz,
        roadFx: toRoadX, roadFz: toRoadZ,
        oncomingFx, oncomingFz,
        waitSpots,
        walkTarget: findNearestPedPathPoint(wx, wz, 4.5),
      });
    }
  }

  // 3) 횡단보도 대기·횡단 스팟 (신호 연동 + 무신호 차량 확인)
  const rawCrossings = (roadMarkings?.crossings || []).filter((c) => c && c.pedSignals !== false);
  // 폭 10m 안쪽 작은 길: 횡단보도·신호등이 없어도 차가 안 오면 아무 데서나 건너간다(보이지 않는 건너기 자리, 35m 간격)
  const markedPts = rawCrossings.map((c) => [c.x, c.z]);
  ROAD_SEGMENTS.forEach((seg, i) => {
    if (!(seg.width < 10) || !(seg.sidewalk > 0) || isDeckRoad(seg) || seg.bridge) return;
    const pts = roadPolyline(seg);
    const cum = [0];
    for (let k = 1; k < pts.length; k++) cum.push(cum[k - 1] + Math.hypot(pts[k][0] - pts[k - 1][0], pts[k][1] - pts[k - 1][1]));
    const L = cum[cum.length - 1];
    if (L < 24) return;
    const gaps = roadMarkings?.gaps?.[i] || [];
    for (let d = 12 + (i % 7) * 3; d < L - 12; d += 35) {
      if (gaps.some(([g0, g1]) => d > g0 - 6 && d < g1 + 6)) continue;
      let k = 0;
      while (k < pts.length - 2 && cum[k + 1] < d) k++;
      const sl = cum[k + 1] - cum[k] || 1, t = (d - cum[k]) / sl;
      const x = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, z = pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t;
      if (markedPts.some(([mx, mz]) => Math.hypot(mx - x, mz - z) < 15)) continue;
      const hx = (pts[k + 1][0] - pts[k][0]) / sl, hz = (pts[k + 1][1] - pts[k][1]) / sl;
      rawCrossings.push({ x, z, hx, hz, rx: -hz, rz: hx, half: seg.width / 2, depth: 2, signal: false, free: true });
    }
  });
  for (const c of rawCrossings) {
    const cx = c.x * W, cz = c.z * W;
    const halfW = c.half * W;
    const depthW = (c.depth || 4) * W;
    const curbOff = (c.half + 1.05) * W;
    const arm = c.signal ? (signalArms.get(armKey(c)) || null) : null;
    const mkEnd = (side) => {
      const ex = cx + c.rx * side * curbOff;
      const ez = cz + c.rz * side * curbOff;
      return { x: ex, z: ez, y: groundHeightAt(ex, ez), pathHit: findNearestPedPathPoint(ex, ez, 3.8) };
    };
    const crossing = {
      cx, cz, free: !!c.free,
      rx: c.rx, rz: c.rz,
      hx: c.hx, hz: c.hz,
      halfW, depthW,
      arm,
      ends: { pos: mkEnd(1), neg: mkEnd(-1) },
    };
    pedCrossings.push(crossing);

    // 이 횡단보도 양끝에 닿는 보도(pedPaths)에 미리 연결해 O(1) 조회
    for (const [side, end] of [[1, crossing.ends.pos], [-1, crossing.ends.neg]]) {
      const near = pedPathsNear(end.x, end.z, 2.3);
      for (const path of near) {
        let bestDist = Infinity, bestD = 0;
        const pts = path.pts, cum = path.cum;
        for (let i = 0; i < pts.length - 1; i++) {
          const ax = pts[i][0], az = pts[i][1];
          const dx = pts[i + 1][0] - ax, dz = pts[i + 1][1] - az;
          const l2 = dx * dx + dz * dz;
          if (l2 < 1e-9) continue;
          const t = Math.max(0, Math.min(1, ((end.x - ax) * dx + (end.z - az) * dz) / l2));
          const dist = Math.hypot(end.x - (ax + dx * t), end.z - (az + dz * t));
          if (dist < bestDist) { bestDist = dist; bestD = cum[i] + Math.sqrt(l2) * t; }
        }
        if (bestDist <= 2.2) {
          path.crossings.push({ d: bestD, crossing, side });
        }
      }
    }
  }
}

// 신호등 보행 초록불이 충분히 남았는지 확인 (빨간불 직전 2.5초에는 새로 진입하지 않음)
function canStartCrossing(crossing) {
  if (crossing.arm) {
    const arm = crossing.arm;
    const j = arm.junctionRef;
    const slot = SIGNAL_GREEN_S + SIGNAL_YELLOW_S + SIGNAL_ALLRED_S;
    const t = (signalClock + j.offset) % j.cycle;
    const p = Math.floor(t / slot);
    const within = t - p * slot;
    return arm.phase !== p && within < SIGNAL_GREEN_S - 2.5;
  }
  // 무신호 횡단보도: 가까이 다가오는 주행 차량이 없을 때만 안전하게 건넌다
  for (let i = 0; i < cars.length; i++) {
    const car = cars[i];
    if (!car.active || car.speed < 0.15) continue;
    const dx = crossing.cx - car.x, dz = crossing.cz - car.z;
    const d2 = dx * dx + dz * dz;
    if (d2 > 49) continue; // 7 월드 단위(~46m) 바깥은 통과
    // 차가 횡단보도 쪽으로 다가오고 있는지 내적 확인
    const dot = dx * car.fx + dz * car.fz;
    if (d2 < 6.25 || dot > 0) return false;
  }
  return true;
}

// 버스정류장 시간대별 희망 대기 인원 (새벽 버스 미운행 0~5시는 0명)
function desiredBusWaiters(h) {
  if (h < 5 || h >= 23.5) return 0;
  if ((h >= 7 && h < 9.5) || (h >= 17 && h < 20)) return 2; // 출퇴근·등교 피크
  if (h >= 21.5) return 1;
  return 1;
}

// 버스 앞문(승차)·뒷문(하차) 월드 좌표 계산
function busDoorWorldPos(car, isBackDoor = false) {
  const rx = -car.fz, rz = car.fx; // 진행 방향 오른쪽(보도 쪽)
  const along = isBackDoor ? -car.len * 0.14 : car.len * 0.28;
  const side = car.wid * (isBackDoor ? 0.58 : 0.52);
  return {
    x: car.x + car.fx * along + rx * side,
    z: car.z + car.fz * along + rz * side,
  };
}

function pedColors(ped) {
  const slot = ped.slot;
  const skin = new THREE.Color(PED_SKIN[(slot * 7) % PED_SKIN.length]);
  if (ped.type === "suspicious") {
    return { shirt: new THREE.Color(SUSPICIOUS_COAT), pants: new THREE.Color(SUSPICIOUS_PANTS), skin };
  }
  if (ped.kid) {
    const v = ped.look || 0;
    return { shirt: new THREE.Color(KID_SHIRTS[v % KID_SHIRTS.length]), pants: new THREE.Color(KID_PANTS[(v * 3) % KID_PANTS.length]), skin, pack: new THREE.Color(KID_PACKS[(v * 5) % KID_PACKS.length]) };
  }
  return { shirt: new THREE.Color(PED_SHIRTS[slot % PED_SHIRTS.length]), pants: new THREE.Color(PED_PANTS[(slot * 3) % PED_PANTS.length]), skin };
}

// 걷는 길 위의 위치(d)를 길 모양에서 찾는다 — 지난 구간 번호(ped.k)에서 이어서 찾아 빠르다
function pathPose(path, d, hint) {
  const cum = path.cum;
  let k = Math.min(hint || 0, cum.length - 2);
  while (k < cum.length - 2 && cum[k + 1] < d) k++;
  while (k > 0 && cum[k] > d) k--;
  const a = path.pts[k], b = path.pts[k + 1];
  const segLen = cum[k + 1] - cum[k] || 1e-6;
  const t = (d - cum[k]) / segLen;
  const y = path.ys ? path.ys[k] + (path.ys[k + 1] - path.ys[k]) * t : SIDEWALK_TOP_Y; // 보도가 내려앉은 곳은 낮게
  return { k, x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, y, tx: (b[0] - a[0]) / segLen, tz: (b[1] - a[1]) / segLen };
}

function buildPedestrians() {
  peds = [];
  pedMeshes = null;
  pedNearCache.clear();
  if (!PED_COUNT || !pedPaths.length) return;
  buildPedBehaviorSpots();
  const nSus = Math.min(PED_SUSPICIOUS, PED_COUNT);
  const mk = (geo, color, count) => {
    const mesh = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ color, roughness: 0.8 }), Math.max(1, count));
    mesh.frustumCulled = false;
    mesh.count = 0;
    scene.add(mesh);
    return mesh;
  };
  const torsoGeo = new THREE.BoxGeometry(0.12, 0.15, 0.07);
  const headGeo = new THREE.SphereGeometry(0.045, 10, 8);
  const legGeo = new THREE.BoxGeometry(0.042, 0.17, 0.045);
  legGeo.translate(0, -0.085, 0); // 엉덩이를 축으로 흔들리게
  const armGeo = new THREE.BoxGeometry(0.03, 0.14, 0.034);
  armGeo.translate(0, -0.07, 0); // 어깨를 축으로
  const shadowGeo = new THREE.CircleGeometry(0.075, 12);
  shadowGeo.rotateX(-Math.PI / 2);
  // 수상한 사람 전용 소품: 챙 모자, 긴 코트 자락, 선글라스
  const hatGeo = new THREE.CylinderGeometry(0.04, 0.045, 0.045, 12);
  const brimGeo = new THREE.CylinderGeometry(0.075, 0.075, 0.008, 14);
  const coatGeo = new THREE.BoxGeometry(0.13, 0.12, 0.08);
  const shadesGeo = new THREE.BoxGeometry(0.075, 0.016, 0.012);
  // 아이 행인의 책가방(등 뒤)
  const packGeo = new THREE.BoxGeometry(0.1, 0.12, 0.05);
  pedMeshes = {
    torso: mk(torsoGeo, 0xffffff, PED_COUNT),
    head: mk(headGeo, 0xffffff, PED_COUNT),
    legs: mk(legGeo, 0xffffff, PED_COUNT * 2),
    arms: mk(armGeo, 0xffffff, PED_COUNT * 2),
    hat: mk(hatGeo, 0x1b1c1f, nSus),
    brim: mk(brimGeo, 0x1b1c1f, nSus),
    coat: mk(coatGeo, SUSPICIOUS_COAT, nSus),
    shades: mk(shadesGeo, 0x050505, nSus),
    pack: mk(packGeo, 0xffffff, PED_COUNT),
    shadow: (() => {
      const s = new THREE.InstancedMesh(shadowGeo, new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.22, depthWrite: false }), PED_COUNT);
      s.frustumCulled = false;
      s.count = 0;
      scene.add(s);
      return s;
    })(),
  };
  for (let k = 0; k < PED_COUNT; k++) {
    const ped = { active: false, slot: k, phase: Math.random() * 6, type: k >= PED_COUNT - nSus ? "suspicious" : "normal", state: "walk" };
    const c = pedColors(ped);
    pedMeshes.torso.setColorAt(k, c.shirt);
    pedMeshes.head.setColorAt(k, c.skin);
    pedMeshes.legs.setColorAt(k * 2, c.pants);
    pedMeshes.legs.setColorAt(k * 2 + 1, c.pants);
    pedMeshes.arms.setColorAt(k * 2, c.shirt);
    pedMeshes.arms.setColorAt(k * 2 + 1, c.shirt);
    peds.push(ped);
  }
  ["torso", "head", "legs", "arms"].forEach((key) => {
    if (pedMeshes[key].instanceColor) pedMeshes[key].instanceColor.needsUpdate = true;
  });
}

// 보도 중앙선 하나의 경계 상자(빠른 거리 판정용)
function pathBBox(path) {
  if (!path.bb) {
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    path.pts.forEach(([px, pz]) => { x0 = Math.min(x0, px); x1 = Math.max(x1, px); z0 = Math.min(z0, pz); z1 = Math.max(z1, pz); });
    path.bb = [x0, z0, x1, z1];
  }
  return path.bb;
}
const pedNearCache = new Map();
function pedPathsNear(x, z, r) {
  const key = `${x.toFixed(2)},${z.toFixed(2)},${r}`;
  if (!pedNearCache.has(key)) {
    pedNearCache.set(key, pedPaths.filter((path) => {
      const [x0, z0, x1, z1] = pathBBox(path);
      return x >= x0 - r && x <= x1 + r && z >= z0 - r && z <= z1 + r;
    }));
  }
  return pedNearCache.get(key);
}

// 행인을 특정 횡단보도 대기 상태로 전환
function enterCrosswalkWait(ped, crossing, side) {
  const end = side > 0 ? crossing.ends.pos : crossing.ends.neg;
  const spread = (Math.random() - 0.5) * Math.min(crossing.depthW * 0.72, 0.55);
  const wx = end.x + crossing.hx * spread;
  const wz = end.z + crossing.hz * spread;
  const targetEnd = side > 0 ? crossing.ends.neg : crossing.ends.pos;
  const tx = targetEnd.x + crossing.hx * spread;
  const tz = targetEnd.z + crossing.hz * spread;
  ped.state = "waitCrosswalk";
  ped.crossing = crossing;
  ped.crossSide = side;
  ped.waitX = wx;
  ped.waitZ = wz;
  ped.crossToX = tx;
  ped.crossToZ = tz;
  ped.crossWaitTimer = 0;
  ped.crossReactDelay = 0.15 + Math.random() * 0.55;
  ped.crossGoReady = false;
  ped.fx = -crossing.rx * side;
  ped.fz = -crossing.rz * side;
}

// 행인을 근처 버스정류장 대기 상태로 배치
function spawnPedAtBusStop(ped, spot, spotIdx) {
  const ws = spot.waitSpots[spotIdx];
  const h = worldHour;
  const kid = (h >= 7 && h < 18) && Math.random() < 0.18;
  Object.assign(ped, {
    active: true,
    state: "waitBus",
    path: spot.walkTarget?.path || pedPaths[0],
    d: spot.walkTarget?.d || 0,
    dir: Math.random() < 0.5 ? 1 : -1,
    x: ws.x, z: ws.z, y: ws.y,
    fx: spot.roadFx, fz: spot.roadFz,
    busStopSpot: spot,
    busSpotIdx: spotIdx,
    busLookTimer: 1.5 + Math.random() * 3.5,
    busLookMode: 0, // 0=도로 정면, 1=버스 오는 방향 살피기
    boardBusCar: null,
    boardDelay: 0,
    speed: kid ? 0.52 + Math.random() * 0.28 : 0.58 + Math.random() * 0.36,
    lateral: (Math.random() - 0.5) * 0.22,
    k: 0, kid, look: Math.floor(Math.random() * 60), colorSlot: -1, packSlot: -1,
    crossCooldown: 6, idleCooldown: 10, chatCooldown: 15,
  });
}

function spawnPed(ped) {
  const cp = character.position;
  // 1) 일반 행인 일부는 근처 버스정류장에 서서 버스를 기다리게 배치 (전체 최대 6명)
  if (ped.type !== "suspicious" && busStopPedSpots.length) {
    const wantPerStop = desiredBusWaiters(worldHour);
    if (wantPerStop > 0) {
      const currentWaiters = peds.filter((q) => q.active && (q.state === "waitBus" || q.state === "boardBus")).length;
      if (currentWaiters < 6) {
        const nearStops = busStopPedSpots.filter((st) => Math.hypot(st.wx - cp.x, st.wz - cp.z) < PED_SPAWN_MAX * 1.05);
        for (let i = 0; i < nearStops.length; i++) {
          const st = nearStops[Math.floor(Math.random() * nearStops.length)];
          const used = new Set(peds.filter((q) => q.active && q.state === "waitBus" && q.busStopSpot === st).map((q) => q.busSpotIdx));
          if (used.size >= wantPerStop) continue;
          const freeIdx = [1, 0, 2].find((idx) => !used.has(idx));
          if (freeIdx !== undefined) {
            spawnPedAtBusStop(ped, st, freeIdx);
            return true;
          }
        }
      }
    }
  }

  // 2) 일반 행인 일부(약 18%)는 근처 횡단보도 앞에 바로 세워 신호 대기·횡단 장면을 자주 볼 수 있게 한다
  if (ped.type !== "suspicious" && pedCrossings.length && Math.random() < 0.18) {
    const nearCross = pedCrossings.filter((c) => Math.hypot(c.cx - cp.x, c.cz - cp.z) < PED_SPAWN_MAX);
    if (nearCross.length) {
      const c = nearCross[Math.floor(Math.random() * nearCross.length)];
      const side = Math.random() < 0.5 ? 1 : -1;
      const end = side > 0 ? c.ends.pos : c.ends.neg;
      const kid = (worldHour >= 7.5 && worldHour < 18) && Math.random() < 0.15;
      Object.assign(ped, {
        active: true,
        path: end.pathHit?.path || pedPaths[0],
        d: end.pathHit?.d || 0,
        dir: Math.random() < 0.5 ? 1 : -1,
        x: end.x, z: end.z, y: end.y,
        speed: kid ? 0.52 + Math.random() * 0.3 : 0.58 + Math.random() * 0.4,
        lateral: (Math.random() - 0.5) * 0.22,
        k: 0, kid, look: Math.floor(Math.random() * 60), colorSlot: -1, packSlot: -1,
        busStopSpot: null, crossCooldown: 0, idleCooldown: 10 + Math.random() * 14, chatCooldown: 15,
      });
      enterCrosswalkWait(ped, c, side);
      ped.x = ped.waitX;
      ped.z = ped.waitZ;
      ped.y = groundHeightAt(ped.x, ped.z);
      return true;
    }
  }

  // 3) 기본 보도 보행 스폰
  // 지금 시간에 사람이 몰리는 곳(학교·마트)이 가까이 있으면 절반 넘게는 그 근처 보도에 내보낸다
  const targets = ped.type === "suspicious" ? null : pedSpawnTargets(worldHour);
  const near = targets ? targets.pts.filter(([x, z]) => Math.hypot(x - cp.x, z - cp.z) < PED_SPAWN_MAX * 1.4) : [];
  const hot = near.length && Math.random() < 0.6 ? near[Math.floor(Math.random() * near.length)] : null;
  const hotPaths = hot ? pedPathsNear(hot[0], hot[1], 9) : null;
  const pool = hotPaths && hotPaths.length ? hotPaths : pedPaths;
  for (let attempt = 0; attempt < 30; attempt++) {
    const path = pool[Math.floor(Math.random() * pool.length)];
    const d = Math.random() * path.len;
    const q = pointAlongPolyline(path.pts, d);
    if (Math.hypot(q.x - cp.x, q.z - cp.z) > PED_SPAWN_MAX * (hot ? 1.3 : 1)) continue;
    if (hot && attempt < 20 && Math.hypot(q.x - hot[0], q.z - hot[1]) > 9) continue;
    // 아이: 등하교 시간 학교 근처면 대부분, 낮 시간 다른 곳에도 가끔
    const h = worldHour;
    const kid = ped.type !== "suspicious" && ((hot && targets.kids && Math.random() < 0.75) || (h >= 9 && h < 19 && Math.random() < 0.12));
    Object.assign(ped, {
      active: true, state: "walk", path, d, dir: Math.random() < 0.5 ? 1 : -1, x: q.x, z: q.z,
      speed: ped.type === "suspicious" ? 0.4 + Math.random() * 0.2 : kid ? 0.5 + Math.random() * 0.35 : 0.55 + Math.random() * 0.45,
      lateral: (Math.random() - 0.5) * 0.24, k: 0, kid, look: Math.floor(Math.random() * 60), colorSlot: -1, packSlot: -1,
      busStopSpot: null, crossing: null,
      crossCooldown: 3 + Math.random() * 5,
      idleCooldown: 12 + Math.random() * 20,
      chatCooldown: 12 + Math.random() * 18,
    });
    return true;
  }
  return false;
}

// ── 길 가는 사람을 3D 모델로 ──
// 행인 전부를 모델로 바꾸면 스킨드 메시가 24개라 폰에서 버겁다. 그래서 "가까운 몇 명만"
// 진짜 모델로 덮어 그리고, 나머지는 지금까지 쓰던 가벼운 박스 그대로 둔다. 멀리 있는
// 사람은 몇 픽셀이라 어차피 구분이 안 된다.
// 동작은 캐릭터 동작 묶음의 걷기(Walking)·서기(Idle)를 공유한다(모두 같은 믹사모 뼈대).
// 어떤 모델이 행인인지는 characters.csv의 "유형" 칸(행인·친구)으로 관리한다 —
// 이벤트 캐릭터(재이)와 특별 캐릭터(산타카리나)는 따로 등장해야 하므로 여기 넣지 않는다.
const PED_MODEL_FILES = [
  "char_gf1.glb", "char_gf2.glb", "char_gf3.glb", "char_gf0.glb", // 여자 아이들
  "char_bf1.glb", "char_bf2.glb", "char_bf3.glb", "char_bf4.glb", // 남자 아이들
  "char_man1.glb", "char_man.glb", "char_man2_gentleman.glb", // 어른 남성
  "char_woman1_newjeans.glb", "char_woman2_50s.glb", "char_woman3_dongtan.glb", // 어른 여성
  "char_woman5_glasses.glb", "char_woman5_sh.glb",
  // 선생님 — 파일을 models/에 넣으면 바로 행인으로 걸어다닌다(아직 없으면 조용히 건너뛴다).
  // 수상한 사람(char_stranger.glb)은 행인 풀이 아니라 낯선 사람 이벤트 NPC로 따로 돌아다닌다(STRANGER_MODEL_FILES).
  "char_teacher_m.glb", "char_teacher_f.glb",
];
// 2026-12-13 사장님 요청으로 6 → 15. 스킨드 메시가 그만큼 동시에 돌아가니 폰에서 무거우면
// 이 숫자만 다시 낮추면 된다(PED_MODEL_RANGE 안쪽에 그만큼 없으면 어차피 그보다 적게 그린다).
const PED_MODEL_NEAR = 15; // 이 인원까지만 모델로 그린다
const PED_MODEL_RANGE = 16; // 이 거리(월드) 안쪽만
// 같은 모델이 여럿 보여도 다른 사람처럼 보이게 살짝 색을 달리한다.
// 텍스처가 한 장에 다 구워져 있어서 "옷만" 바꾸지는 못하고 전체 색조가 조금씩 달라진다.
const PED_TINTS = [0xffffff, 0xffe9d6, 0xe2ecff, 0xffe2e8, 0xe6f7e2, 0xfff6cf, 0xe9e2ff, 0xd8f2f0];
let pedModelPool = []; // { root, mixer, action, walkAct, idleAct, mode, ped, file }
let pedModelsReady = false;
// ── 행인 모델 동작 ──
// 모델 종류(여자 어른·남자 어른·남자아이·여자아이)에 따라 걸음새가 다르고, 멈춰 설 때마다 상황에 맞는 동작을 고른다.
// · 어른: 여자는 Walking_Woman, 남자는 Walking. 일부는 전화하며 걷는다(Walking_with_Phone).
//   멈춰 서면 대기 동작 4가지 중 하나, 가끔은 멈춰서 통화(Phone_Conversation·Phone_Call_Gesture).
// · 초등학생(gf·bf): 걷기도 하고 뛰어다니기도 한다 — 남자아이가 더 많이 뛴다(Skip_Forward·Running·RunFast).
//   가끔 길에 잠깐 앉아 있고(Sit_Cross_Legged_on_Floor), 둘이 만나면 같이 서서 논다(Indoor_Play·penguin_walk).
// 동작은 rise1~5 묶음에 있다(rise2~5는 받는 대로 붙고, 그 전엔 걷기·대기로 대신한다).
const PED_IDLE_CLIPS = ["Idle", "Idle_02", "Idle_3", "Idle_6"];
const PED_PHONE_STAND_CLIPS = ["Phone_Conversation", "Phone_Call_Gesture"];
const PED_KID_PLAY_CLIPS = ["Indoor_Play", "penguin_walk"];
const PED_KID_SIT_CLIP = "Sit_Cross_Legged_on_Floor";
const PED_ONCE_CLIPS = new Set([PED_KID_SIT_CLIP]); // 한 번 하고 그 자세로 멈춰 있는 동작(앉기)
// [클립, 확률, 이동 속도 배율]
const PED_GAITS = {
  woman: [["Walking_Woman", 0.8, 1], ["Walking_with_Phone", 0.2, 0.85]],
  man: [["Walking", 0.8, 1], ["Walking_with_Phone", 0.2, 0.85]],
  boy: [["Walking", 0.35, 1], ["Skip_Forward", 0.2, 1.4], ["Running", 0.27, 2.0], ["RunFast", 0.18, 2.6]],
  girl: [["Walking", 0.65, 1], ["Skip_Forward", 0.17, 1.4], ["Running", 0.18, 2.0]],
};
const pedClipMap = new Map(); // 클립 이름 → AnimationClip(행인 모델이 같이 쓴다)
function pedKindOfFile(file) {
  if (/char_gf/.test(file)) return "girl";
  if (/char_bf|babyman/.test(file)) return "boy";
  if (/woman|mom|karina|teacher_f/.test(file)) return "woman";
  return "man";
}
function pickPedGait(ped, kind) {
  const list = PED_GAITS[kind] || PED_GAITS.man;
  let r = Math.random();
  let g = list[0];
  for (const it of list) { if ((r -= it[1]) <= 0) { g = it; break; } }
  if (!pedClipMap.has(g[0])) g = [kind === "woman" && pedClipMap.has("Walking_Woman") ? "Walking_Woman" : "Walking", 1, 1];
  ped.gait = g[0];
  ped.gaitMul = g[2];
  ped.gaitKind = kind;
}
function pedClipAction(slot, name) {
  let a = slot.acts[name];
  if (!a) {
    const clip = pedClipMap.get(name);
    if (!clip) return null;
    a = slot.acts[name] = slot.mixer.clipAction(clip);
    if (PED_ONCE_CLIPS.has(name)) { a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; }
  }
  return a;
}
function playPedSlotClip(slot, name, instant = false) {
  if (slot.clip === name && !instant) return;
  const to = pedClipAction(slot, name) || pedClipAction(slot, "Walking");
  if (!to) return;
  const from = slot.cur;
  for (const a of Object.values(slot.acts)) if (a !== to && a !== from) a.stop();
  to.enabled = true;
  to.paused = false;
  to.timeScale = 1;
  to.reset().setEffectiveWeight(1).play();
  if (instant || !from || from === to) {
    if (from && from !== to) from.stop();
    if (!PED_ONCE_CLIPS.has(name)) to.time = Math.random() * (to.getClip().duration || 1); // 다 같이 발 맞추지 않게
  } else {
    to.crossFadeFrom(from, 0.25, false);
  }
  slot.cur = to;
  slot.clip = name;
}
function setPedSlotAnim(slot, ped, standing, instant = false) {
  if (instant || ped.gaitKind !== slot.kind) pickPedGait(ped, slot.kind);
  let name;
  if (standing) {
    if (!ped.standClip || !pedClipMap.has(ped.standClip)) ped.standClip = PED_IDLE_CLIPS[Math.floor(Math.random() * PED_IDLE_CLIPS.length)];
    name = pedClipMap.has(ped.standClip) ? ped.standClip : "Idle";
  } else {
    if (ped.standClip) {
      ped.standClip = null;
      if (ped.kid && Math.random() < 0.5) pickPedGait(ped, slot.kind); // 아이는 다시 걸을 때 걷다 뛰다 바뀐다
    }
    name = ped.gait || "Walking";
  }
  playPedSlotClip(slot, name, instant);
}
function buildPedestrianModels() {
  if (pedModelsReady || !PED_COUNT) return;
  pedModelsReady = true; // 두 번 받지 않게 먼저 세운다
  Promise.all([
    loadAnimLibrary(),
    ...PED_MODEL_FILES.map((f) => gltfLoader.loadAsync(`models/${f}?v=${CHAR_ASSET_VERSION}`).catch(() => null)),
  ]).then(([libClips, ...gltfs]) => {
    libClips.forEach((c) => { if (!pedClipMap.has(c.name)) pedClipMap.set(c.name, c); });
    const walk = libClips.find((c) => c.name === "Walking") || libClips[0];
    const idle = libClips.find((c) => c.name === "Idle" || c.name === "Idle_02") || walk;
    // 어떤 파일의 모델인지 칸에 같이 적어 둔다(어린이 모델 gf·bf는 길에서 친구로 만날 수 있다)
    const bases = gltfs.map((g, i) => (g ? { scene: g.scene, file: PED_MODEL_FILES[i] } : null)).filter(Boolean);
    if (!bases.length || !walk) return;
    for (let i = 0; i < PED_MODEL_NEAR; i++) {
      const base = bases[i % bases.length];
      const root = cloneSkinned(base.scene);
      root.scale.setScalar(CHAR_SCALE);
      root.visible = false;
      const tint = PED_TINTS[i % PED_TINTS.length];
      root.traverse((o) => {
        if (!o.isMesh) return;
        o.castShadow = true;
        // 복제본끼리 재질을 공유하면 한 명 색을 바꿀 때 다 같이 바뀐다 - 칸마다 따로 쓴다
        o.material = o.material.clone();
        o.material.color.setHex(tint);
      });
      scene.add(root);
      const mx = new THREE.AnimationMixer(root);
      const slot = { root, mixer: mx, acts: {}, cur: null, clip: null, ped: null, file: base.file, kind: pedKindOfFile(base.file) };
      playPedSlotClip(slot, "Walking", true);
      pedModelPool.push(slot);
    }
  });
  // 여자 걸음·전화·앉기·놀기 같은 동작은 추가 묶음(rise2~5)에 있다 — 받는 대로 쓴다
  loadAnimLibraryExtra().then((clips) => { clips.forEach((c) => { if (!pedClipMap.has(c.name)) pedClipMap.set(c.name, c); }); });
}
// 가까운 행인부터 모델을 입힌다. 모델을 입은 사람은 박스로는 안 그린다.
// 칸(모델 종류·색)은 한 번 입힌 사람에게 계속 붙여 둔다 — 매 프레임 거리 순서대로 칸을 다시 나눠 주면
// 두 사람의 거리 순서가 바뀔 때마다 모델이 서로 뒤바뀌어 걷는 사람이 수시로 다른 모습이 됐다.
// 이미 모델을 입은 사람은 거리를 0.75배로 쳐서(조금 멀어져도 유지) 경계에서 박스↔모델이 깜빡이지 않게 한다.
// 새로 입힐 땐 사람마다 정해진 칸(번호 기준)이 비어 있으면 그 칸을 써서 다시 가까워져도 같은 모습으로 보인다.
function assignPedestrianModels(cp) {
  if (!pedModelPool.length) return;
  const held = new Map();
  pedModelPool.forEach((slot) => { if (slot.ped) held.set(slot.ped, slot); });
  const near = peds
    .filter((p) => p.active)
    .map((p) => { const d = Math.hypot(p.x - cp.x, p.z - cp.z); return { p, d: held.has(p) ? d * 0.75 : d }; })
    .filter((e) => e.d < PED_MODEL_RANGE)
    .sort((a, b) => a.d - b.d)
    .slice(0, pedModelPool.length);
  const chosen = new Set(near.map((e) => e.p));
  // 빠진 사람의 칸을 비운다
  pedModelPool.forEach((slot) => { if (slot.ped && !chosen.has(slot.ped)) slot.ped = null; });
  // 새로 들어온 사람에게 빈 칸을 준다(자기 칸이 비었으면 그 칸 먼저)
  near.forEach(({ p }) => {
    if (held.has(p) && held.get(p).ped === p) return;
    // 아이는 아이 모델(gf·bf), 어른은 어른 모델을 먼저 준다 — 없으면 아무 빈 칸
    const fits = (s) => (s.kind === "boy" || s.kind === "girl") === !!p.kid;
    const pref = pedModelPool[(peds.indexOf(p) >>> 0) % pedModelPool.length];
    const slot = (!pref.ped && fits(pref) ? pref : null) || pedModelPool.find((s) => !s.ped && fits(s)) || (!pref.ped ? pref : pedModelPool.find((s) => !s.ped));
    if (slot) {
      slot.ped = p;
      slot.justAssigned = true;
    }
  });
  peds.forEach((p) => { p.usingModel = false; });
  pedModelPool.forEach((slot) => {
    if (slot.ped) slot.ped.usingModel = true;
    slot.root.visible = !!slot.ped;
  });
}

// 정류장에 정차한 버스를 감지해 대기 승객 승차(앞문) & 하차 승객 생성(뒷문) 처리
function updateBusStopPassengers(cp) {
  if (!busStopPedSpots.length) return;
  for (let i = 0; i < cars.length; i++) {
    const car = cars[i];
    if (!car.active || car.type !== "bus" || car.isShuttle) continue;
    if (car.dwell <= 0 && car.speed > 0.5) {
      if (car._pedAlightStop) car._pedAlightStop = null;
      continue;
    }
    if (!car.lastStop || car.dwell <= 0 || car.speed >= 0.35) continue;
    if (Math.hypot(car.x - cp.x, car.z - cp.z) > PED_SPAWN_MAX * 1.15) continue;
    const spot = busStopPedSpots.find((s) => s.entry === car.lastStop);
    if (!spot) continue;

    // 1) 이 정류장에서 기다리던 승객들 → 앞문으로 차례대로 탑승 시작
    let boardOrder = 0;
    for (let k = 0; k < peds.length; k++) {
      const p = peds[k];
      if (!p.active || p.state !== "waitBus" || p.busStopSpot !== spot || p.talking) continue;
      p.state = "boardBus";
      p.boardBusCar = car;
      p.boardDelay = 0.2 + boardOrder * 0.45 + Math.random() * 0.25;
      boardOrder++;
    }

    // 2) 이 정차에서 아직 하차 연출을 안 했으면 1~2명이 뒷문에서 내려 보도로 걸어 나옴
    if (car._pedAlightStop !== car.lastStop) {
      car._pedAlightStop = car.lastStop;
      const alightCount = worldHour >= 6 && worldHour < 22 ? (Math.random() < 0.45 ? 2 : 1) : 1;
      const exitDoor = busDoorWorldPos(car, true);
      let spawned = 0;
      const allowedNow = currentAllowedNormalPeds();
      for (let k = 0; k < peds.length && spawned < alightCount; k++) {
        const p = peds[k];
        if (p.type === "suspicious" || p.talking || p.slot >= allowedNow) continue;
        // 비활성 슬롯 우선, 없으면 아주 먼 행인 슬롯 재사용
        const distFromChar = p.active ? Math.hypot(p.x - cp.x, p.z - cp.z) : Infinity;
        if (p.active && distFromChar < PED_SPAWN_MAX * 0.85) continue;
        const target = spot.waitSpots[spawned % spot.waitSpots.length];
        const kid = (worldHour >= 7.5 && worldHour < 18) && Math.random() < 0.16;
        const alightToX = target.x + (Math.random() - 0.5) * 0.25;
        const alightToZ = target.z + (Math.random() - 0.5) * 0.25;
        const adx = alightToX - exitDoor.x, adz = alightToZ - exitDoor.z;
        const adl = Math.hypot(adx, adz) || 1;
        Object.assign(p, {
          active: true,
          state: "alightBus",
          path: spot.walkTarget?.path || pedPaths[0],
          d: spot.walkTarget?.d || 0,
          dir: Math.random() < 0.5 ? 1 : -1,
          x: exitDoor.x, z: exitDoor.z, y: groundHeightAt(exitDoor.x, exitDoor.z),
          fx: adx / adl, fz: adz / adl,
          alightToX,
          alightToZ,
          alightDelay: 0.35 + spawned * 0.55,
          busStopSpot: spot,
          speed: kid ? 0.52 + Math.random() * 0.25 : 0.58 + Math.random() * 0.35,
          lateral: (Math.random() - 0.5) * 0.22,
          k: 0, kid, look: Math.floor(Math.random() * 60), colorSlot: -1, packSlot: -1,
          crossCooldown: 6, idleCooldown: 12, chatCooldown: 14,
        });
        spawned++;
      }
    }
  }
}

function updatePedestrians(dt) {
  if (!pedMeshes || !character) return;
  const cp = character.position;
  pedRespawnTimer += dt;
  if (pedRespawnTimer > 0.6) {
    pedRespawnTimer = 0;
    const allowed = currentAllowedNormalPeds();
    peds.forEach((ped) => {
      const dist = Math.hypot(ped.x - cp.x, ped.z - cp.z);
      if (ped.type !== "suspicious" && ped.slot >= allowed) {
        // 지금 시간·설정 인원 밖 — 안 보이는 사람부터 조용히 사라진다(눈앞에서 갑자기 없어지지 않게)
        if (ped.active && safeToHide(ped.x, ped.z)) ped.active = false;
        return;
      }
      if (!ped.active || dist > PED_DESPAWN) {
        ped.active = false;
        spawnPed(ped);
      }
    });
  }
  updateBusStopPassengers(cp);
  assignPedestrianModels(cp); // 가까운 몇 명은 진짜 모델로 그린다(나머지는 아래 박스 그대로)

  // 가끔 지나치던 일반 행인 2명이 마주 서서 잠깐 인사·대화(chat)
  if (Math.random() < dt * 0.55) {
    for (let i = 0; i < peds.length; i++) {
      const a = peds[i];
      if (!a.active || a.type === "suspicious" || a.talking || a.state !== "walk" || (a.chatCooldown || 0) > 0) continue;
      if (Math.hypot(a.x - cp.x, a.z - cp.z) > PED_MODEL_RANGE * 1.1) continue;
      for (let j = i + 1; j < peds.length; j++) {
        const b = peds[j];
        if (!b.active || b.type === "suspicious" || b.talking || b.state !== "walk" || (b.chatCooldown || 0) > 0) continue;
        const d = Math.hypot(a.x - b.x, a.z - b.z);
        if (d > 0.45 && d < 1.25) {
          // 초등학생 둘이면 같이 서서 논다(같은 놀이 동작), 어른이면 서서 이야기
          const kids = a.kid && b.kid;
          const dur = kids ? 7 + Math.random() * 5 : 3.0 + Math.random() * 2.5;
          const play = kids ? PED_KID_PLAY_CLIPS[Math.floor(Math.random() * PED_KID_PLAY_CLIPS.length)] : null;
          const dx = b.x - a.x, dz = b.z - a.z;
          a.state = "chat"; a.idleTimer = dur; a.fx = dx / d; a.fz = dz / d; a.chatCooldown = 28 + Math.random() * 20; a.standClip = play;
          b.state = "chat"; b.idleTimer = dur; b.fx = -dx / d; b.fz = -dz / d; b.chatCooldown = 28 + Math.random() * 20; b.standClip = play;
          break;
        }
      }
      if (a.state === "chat") break;
    }
  }

  const { torso, head, legs, arms, hat, brim, coat, shades, shadow, pack } = pedMeshes;
  const m = new THREE.Matrix4(), base = new THREE.Matrix4(), part = new THREE.Matrix4(), rot = new THREE.Matrix4();
  const kidScale = new THREE.Matrix4().makeScale(KID_SCALE, KID_SCALE, KID_SCALE);
  let nk = 0;
  const y0 = SIDEWALK_TOP_Y;
  let n = 0, ns = 0;

  peds.forEach((ped) => {
    if (!ped.active) return;
    if (ped.crossCooldown > 0) ped.crossCooldown = Math.max(0, ped.crossCooldown - dt);
    if (ped.idleCooldown > 0) ped.idleCooldown = Math.max(0, ped.idleCooldown - dt);
    if (ped.chatCooldown > 0) ped.chatCooldown = Math.max(0, ped.chatCooldown - dt);

    const toCharX = cp.x - ped.x, toCharZ = cp.z - ped.z;
    const charDist = Math.hypot(toCharX, toCharZ);
    // 수상한 사람: 캐릭터가 다가오면 멈춰 서서 쳐다본다
    // 길에서 만난 친구(updateStreetFriend)도 대화하는 동안은 멈춰 서서 로이를 본다
    const watching = (ped.type === "suspicious" && charDist < SUSPICIOUS_WATCH_RANGE && !currentErrand) || !!ped.talking;

    let isStanding = watching;
    let fx = ped.fx ?? 0, fz = ped.fz ?? 1;
    let groundY = ped.y != null ? ped.y : y0;
    let walkSpeedMult = 1;

    if (watching) {
      if (charDist > 1e-3) { fx = toCharX / charDist; fz = toCharZ / charDist; }
    } else if (ped.state === "waitBus") {
      // 버스정류장 앞에서 도로를 바라보며 대기 — 가끔 버스 오는 방향으로 고개·몸을 살짝 돌림
      const spot = ped.busStopSpot;
      if (!spot || desiredBusWaiters(worldHour) === 0) {
        ped.state = "walk";
      } else {
        const ws = spot.waitSpots[ped.busSpotIdx] || spot.waitSpots[0];
        const wdx = ws.x - ped.x, wdz = ws.z - ped.z, wdist = Math.hypot(wdx, wdz);
        if (wdist > 0.16) {
          // 버스가 먼저 떠나 탑승 취소된 경우 도로 위에 멈추지 않고 정류장 대기 자리로 복귀
          const step = Math.min(wdist, ped.speed * dt);
          fx = wdx / wdist; fz = wdz / wdist;
          ped.x += fx * step;
          ped.z += fz * step;
          groundY = groundHeightAt(ped.x, ped.z);
        } else {
          isStanding = true;
          ped.busLookTimer = (ped.busLookTimer ?? 2) - dt;
          if (ped.busLookTimer <= 0) {
            ped.busLookMode = ped.busLookMode === 0 ? 1 : 0;
            ped.busLookTimer = ped.busLookMode === 1 ? (1.8 + Math.random() * 2.0) : (2.6 + Math.random() * 3.8);
          }
          const tx = ped.busLookMode === 1 ? (spot.roadFx * 0.45 + spot.oncomingFx * 0.89) : spot.roadFx;
          const tz = ped.busLookMode === 1 ? (spot.roadFz * 0.45 + spot.oncomingFz * 0.89) : spot.roadFz;
          const tl = Math.hypot(tx, tz) || 1;
          // 부드럽게 고개/몸 방향 전환
          const turnA = Math.min(1, dt * 3.5);
          fx = fx + (tx / tl - fx) * turnA;
          fz = fz + (tz / tl - fz) * turnA;
          const fl = Math.hypot(fx, fz) || 1;
          fx /= fl; fz /= fl;
          groundY = ws.y ?? groundHeightAt(ped.x, ped.z);
        }
      }
    } else if (ped.state === "boardBus") {
      const car = ped.boardBusCar;
      if (!car || !car.active || car.dwell <= 0 || car.speed > 0.5) {
        // 버스가 먼저 출발해 버렸으면 다시 정류장 대기로 복귀
        ped.state = ped.busStopSpot ? "waitBus" : "walk";
        isStanding = true;
      } else if ((ped.boardDelay || 0) > 0) {
        ped.boardDelay -= dt;
        isStanding = true;
        const door = busDoorWorldPos(car, false);
        const dx = door.x - ped.x, dz = door.z - ped.z, dist = Math.hypot(dx, dz) || 1;
        fx = dx / dist; fz = dz / dist;
        groundY = groundHeightAt(ped.x, ped.z);
      } else {
        const door = busDoorWorldPos(car, false);
        const dx = door.x - ped.x, dz = door.z - ped.z, dist = Math.hypot(dx, dz);
        if (dist < 0.42) {
          // 탑승 완료! 슬롯을 비워 다음 주기에 자연스럽게 재활용
          ped.active = false;
          ped.state = "walk";
          ped.boardBusCar = null;
          return;
        }
        const step = Math.min(dist, ped.speed * 1.15 * dt);
        fx = dx / dist; fz = dz / dist;
        ped.x += fx * step;
        ped.z += fz * step;
        groundY = groundHeightAt(ped.x, ped.z);
        walkSpeedMult = 1.15;
      }
    } else if (ped.state === "alightBus") {
      if ((ped.alightDelay || 0) > 0) {
        ped.alightDelay -= dt;
        isStanding = true;
        groundY = groundHeightAt(ped.x, ped.z);
      } else {
        const dx = ped.alightToX - ped.x, dz = ped.alightToZ - ped.z, dist = Math.hypot(dx, dz);
        if (dist < 0.25) {
          // 보도에 내려섰으면 자연스럽게 보도 보행으로 전환
          const hit = ped.busStopSpot?.walkTarget || findNearestPedPathPoint(ped.x, ped.z, 5.0);
          if (hit) { ped.path = hit.path; ped.d = hit.d; ped.k = 0; }
          ped.state = "walk";
          groundY = groundHeightAt(ped.x, ped.z);
        } else {
          const step = Math.min(dist, ped.speed * dt);
          fx = dx / dist; fz = dz / dist;
          ped.x += fx * step;
          ped.z += fz * step;
          groundY = groundHeightAt(ped.x, ped.z);
        }
      }
    } else if (ped.state === "waitCrosswalk") {
      const c = ped.crossing;
      if (!c) {
        ped.state = "walk";
      } else {
        ped.crossWaitTimer = (ped.crossWaitTimer || 0) + dt;
        const dx = ped.waitX - ped.x, dz = ped.waitZ - ped.z, dist = Math.hypot(dx, dz);
        if (dist > 0.16) {
          // 연석 앞 대기 자리까지 걸어감
          const step = Math.min(dist, ped.speed * dt);
          fx = dx / dist; fz = dz / dist;
          ped.x += fx * step;
          ped.z += fz * step;
          groundY = groundHeightAt(ped.x, ped.z);
        } else {
          // 연석 앞에서 건너편을 바라보며 신호 대기
          isStanding = true;
          fx = -c.rx * ped.crossSide;
          fz = -c.rz * ped.crossSide;
          groundY = groundHeightAt(ped.x, ped.z);
          if (canStartCrossing(c)) {
            ped.crossReactDelay = (ped.crossReactDelay ?? 0.25) - dt;
            if (ped.crossReactDelay <= 0) {
              ped.state = "crossRoad";
              isStanding = false;
            }
          } else if (ped.crossWaitTimer > 42) {
            // 혹시 신호가 꺼진 구역이면 오래 갇히지 않게 다시 보도로 복귀
            ped.state = "walk";
            ped.crossCooldown = 10;
          }
        }
      }
    } else if (ped.state === "crossRoad") {
      const c = ped.crossing;
      if (!c) {
        ped.state = "walk";
      } else {
        const dx = ped.crossToX - ped.x, dz = ped.crossToZ - ped.z, dist = Math.hypot(dx, dz);
        if (dist < 0.22) {
          // 건너편 연석 도착 → 건너편 보도로 이어 걷기
          const farEnd = ped.crossSide > 0 ? c.ends.neg : c.ends.pos;
          const hit = farEnd.pathHit || findNearestPedPathPoint(ped.x, ped.z, 5.0);
          if (hit) {
            ped.path = hit.path;
            ped.d = hit.d;
            ped.k = 0;
            // 보도 끝부분이면 안쪽 방향으로 걷기
            if (ped.d < 1.2) ped.dir = 1;
            else if (ped.d > ped.path.len - 1.2) ped.dir = -1;
          }
          ped.state = "walk";
          ped.crossing = null;
          ped.crossCooldown = 14 + Math.random() * 8;
          groundY = groundHeightAt(ped.x, ped.z);
        } else {
          // 횡단 중 빨간불로 바뀌면 빠르게 뛰어/종종걸음으로 빠져나감
          const hurry = c.arm && armPedState(c.arm) !== "G";
          walkSpeedMult = hurry ? 1.42 : 1.12;
          const step = Math.min(dist, ped.speed * walkSpeedMult * dt);
          fx = dx / dist; fz = dz / dist;
          ped.x += fx * step;
          ped.z += fz * step;
          groundY = groundHeightAt(ped.x, ped.z);
        }
      }
    } else if (ped.state === "idleStop" || ped.state === "chat") {
      isStanding = true;
      ped.idleTimer = (ped.idleTimer || 0) - dt;
      if (ped.idleTimer <= 0) {
        ped.state = "walk";
        ped.idleCooldown = 18 + Math.random() * 22;
      }
      groundY = ped.y != null ? ped.y : groundHeightAt(ped.x, ped.z);
    } else {
      // 기본 보도 보행 ("walk")
      const path = ped.path;
      ped.d += ped.dir * ped.speed * (ped.usingModel ? ped.gaitMul || 1 : 1) * dt; // 뛰는 아이는 그만큼 빨리
      let hitEnd = false;
      if (ped.d >= path.len) { ped.d = path.len; ped.dir = -1; hitEnd = true; }
      if (ped.d <= 0) { ped.d = 0; ped.dir = 1; hitEnd = true; }
      const q = pathPose(path, ped.d, ped.k);
      ped.k = q.k;
      ped.x = q.x - q.tz * ped.lateral;
      ped.z = q.z + q.tx * ped.lateral;
      fx = q.tx * ped.dir; fz = q.tz * ped.dir;
      groundY = q.y != null ? q.y : y0;

      // 보도 위 횡단보도 도달 체크 (O(1): 이 보도에 붙은 0~3개만 확인)
      if (ped.type !== "suspicious" && ped.crossCooldown <= 0 && path.crossings && path.crossings.length) {
        for (let ci = 0; ci < path.crossings.length; ci++) {
          const pc = path.crossings[ci];
          if (Math.abs(ped.d - pc.d) < 0.75) {
            ped.crossCooldown = 6; // 이번에 안 건너도 바로 매 프레임 재굴림 방지
            if (Math.random() < (pc.crossing.free ? 0.22 : hitEnd ? 0.62 : 0.34)) {
              enterCrosswalkWait(ped, pc.crossing, pc.side);
              break;
            }
          }
        }
      }

      // 가끔 상가·편의점 앞이나 보도에서 잠시 멈춰 서서 구경/휴식
      if (ped.state === "walk" && ped.type !== "suspicious" && ped.idleCooldown <= 0 && Math.random() < dt * 0.28) {
        let shopDir = null;
        for (let si = 0; si < shopPausePts.length; si++) {
          const sp = shopPausePts[si];
          const dx = sp.x - ped.x, dz = sp.z - ped.z;
          const d2 = dx * dx + dz * dz;
          if (d2 > 0.25 && d2 < 9.0) { // 약 3~20m raw 안의 상가 쪽을 바라봄
            const d = Math.sqrt(d2);
            shopDir = [dx / d, dz / d];
            break;
          }
        }
        ped.state = "idleStop";
        ped.idleTimer = 2.4 + Math.random() * 3.4;
        ped.idleCooldown = 20 + Math.random() * 24;
        ped.standClip = null;
        if (ped.kid && Math.random() < 0.35) {
          ped.standClip = PED_KID_SIT_CLIP; // 길에 잠깐 앉아 있는 아이
          ped.idleTimer = 8 + Math.random() * 7;
        } else if (!ped.kid && Math.random() < 0.3) {
          ped.standClip = PED_PHONE_STAND_CLIPS[Math.floor(Math.random() * PED_PHONE_STAND_CLIPS.length)]; // 멈춰서 통화
          ped.idleTimer = 6 + Math.random() * 6;
        }
        if (shopDir) { fx = shopDir[0]; fz = shopDir[1]; }
        isStanding = true;
      }
    }

    ped.fx = fx;
    ped.fz = fz;
    ped.y = groundY;

    if (!isStanding) ped.phase += ped.speed * walkSpeedMult * dt * 11;
    const swing = isStanding ? 0 : Math.sin(ped.phase) * 0.5;
    const bob = isStanding ? 0 : Math.abs(Math.cos(ped.phase)) * 0.008;

    // 모델을 입은 사람은 박스 대신 모델을 그 자리에 세운다
    if (ped.usingModel) {
      const slot = pedModelPool.find((s) => s.ped === ped);
      if (slot) {
        slot.root.position.set(ped.x, groundY, ped.z);
        slot.root.rotation.y = Math.atan2(fx, fz);
        slot.root.scale.setScalar(ped.kid ? CHAR_SCALE * KID_SCALE : CHAR_SCALE);
        setPedSlotAnim(slot, ped, isStanding, !!slot.justAssigned);
        slot.justAssigned = false;
        slot.mixer.update(dt * (isStanding ? 1 : walkSpeedMult));
        return; // 박스로는 안 그린다
      }
    }
    base.makeRotationY(Math.atan2(fx, fz)).setPosition(ped.x, groundY + bob, ped.z);
    if (ped.kid) base.multiply(kidScale);
    torso.setMatrixAt(n, m.multiplyMatrices(base, part.makeTranslation(0, 0.245, 0)));
    head.setMatrixAt(n, m.multiplyMatrices(base, part.makeTranslation(0, 0.37, 0)));
    shadow.setMatrixAt(n, m.multiplyMatrices(base, part.makeTranslation(0, 0.003 - bob, 0)));
    [-1, 1].forEach((sideSign, li) => {
      const legSwing = swing * sideSign;
      m.multiplyMatrices(base, part.makeTranslation(sideSign * 0.03, 0.17, 0));
      m.multiply(rot.makeRotationX(legSwing));
      legs.setMatrixAt(n * 2 + li, m);
      m.multiplyMatrices(base, part.makeTranslation(sideSign * 0.077, 0.31, 0));
      m.multiply(rot.makeRotationX(-legSwing * 0.8));
      arms.setMatrixAt(n * 2 + li, m);
    });
    if (ped.kid) {
      pack.setMatrixAt(nk, m.multiplyMatrices(base, part.makeTranslation(0, 0.255, -0.06)));
      if (ped.packSlot !== nk) {
        pack.setColorAt(nk, pedColors(ped).pack);
        if (pack.instanceColor) pack.instanceColor.needsUpdate = true;
        ped.packSlot = nk;
      }
      nk++;
    }
    if (ped.type === "suspicious") {
      hat.setMatrixAt(ns, m.multiplyMatrices(base, part.makeTranslation(0, 0.425, 0)));
      brim.setMatrixAt(ns, m.multiplyMatrices(base, part.makeTranslation(0, 0.405, 0)));
      coat.setMatrixAt(ns, m.multiplyMatrices(base, part.makeTranslation(0, 0.13, 0)));
      shades.setMatrixAt(ns, m.multiplyMatrices(base, part.makeTranslation(0, 0.378, 0.04)));
      ns++;
    }
    if (ped.colorSlot !== n) {
      // 활성 행인을 앞쪽 칸으로 모으므로, 칸이 바뀌면 그 칸의 색을 이 사람 옷 색으로 다시 칠한다
      const c = pedColors(ped);
      torso.setColorAt(n, c.shirt);
      head.setColorAt(n, c.skin);
      legs.setColorAt(n * 2, c.pants); legs.setColorAt(n * 2 + 1, c.pants);
      arms.setColorAt(n * 2, c.shirt); arms.setColorAt(n * 2 + 1, c.shirt);
      [torso, head, legs, arms].forEach((mesh) => { if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true; });
      ped.colorSlot = n;
    }
    n++;
  });
  torso.count = head.count = shadow.count = n;
  legs.count = arms.count = n * 2;
  hat.count = brim.count = coat.count = shades.count = ns;
  pack.count = nk;
  [torso, head, legs, arms, hat, brim, coat, shades, shadow, pack].forEach((mesh) => { mesh.instanceMatrix.needsUpdate = true; });
}

// ════════════════════════════════════════════════════════════════════════════
// ── 하천·공원 자전거: 한강·중랑천·청계천 고수부지·산책로 및 공원 둘레길을 달리는 자전거(따릉이·로드바이크) ──
// InstancedMesh 6개(프레임·바퀴·라이더·헬멧·그림자·야간등)만으로 전체 12대를 처리해 부하가 거의 없다.
// ════════════════════════════════════════════════════════════════════════════
const BIKE_COUNT = 12;
const BIKE_SPAWN_MAX = 46;
const BIKE_DESPAWN = 60;
const BIKE_FRAME_COLORS = [0x22c55e, 0x22c55e, 0xe63946, 0x2563eb, 0xf2f4f7, 0x23272e, 0xf59e0b, 0x10b981]; // 따릉이 초록 비중 높게
const BIKE_JERSEY_COLORS = [0x1f2937, 0x2563eb, 0xdc2626, 0xf59e0b, 0x0f766e, 0xf3f4f6, 0x6d28d9, 0x334155];
const BIKE_HELMET_COLORS = [0xffffff, 0x1f242b, 0xef4444, 0x38bdf8, 0xfacc15, 0x22c55e];
let bikePaths = []; // [{ pts: [[wx, wz]], cum: [d], ys: [wy] | null, len, closed, bb: [x0,z0,x1,z1], kind }]
let bikes = [];
let bikeMeshes = null;
let bikeRespawnTimer = 0;
let bikeBellCooldown = 0;

function resampleRawChain(pts, count) {
  if (!pts.length) return [];
  if (pts.length === 1) return Array.from({ length: count }, () => pts[0]);
  const cum = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const total = cum[cum.length - 1] || 1e-6;
  const out = [];
  for (let k = 0; k < count; k++) {
    const target = (k / Math.max(1, count - 1)) * total;
    let i = 0;
    while (i < pts.length - 2 && cum[i + 1] < target) i++;
    const seg = cum[i + 1] - cum[i] || 1e-6;
    const t = Math.max(0, Math.min(1, (target - cum[i]) / seg));
    out.push([
      pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t,
      pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t,
      (pts[i][2] ?? 0) + ((pts[i + 1][2] ?? 0) - (pts[i][2] ?? 0)) * t,
    ]);
  }
  return out;
}

function finalizeBikePath(rawPts, closed, kind) {
  if (!rawPts || rawPts.length < 2) return null;
  const W = WORLD_SCALE;
  const pts = [];
  const ys = [];
  let hasY = true;
  for (let i = 0; i < rawPts.length; i++) {
    const p = rawPts[i];
    const wx = p[0] * W, wz = p[1] * W;
    if (pts.length) {
      const prev = pts[pts.length - 1];
      if (Math.hypot(wx - prev[0], wz - prev[1]) < 0.08) continue;
    }
    pts.push([wx, wz]);
    if (p[2] != null && Number.isFinite(p[2])) ys.push(p[2] * W);
    else hasY = false;
  }
  if (closed && pts.length >= 3) {
    pts.push([pts[0][0], pts[0][1]]);
    if (hasY) ys.push(ys[0]);
  }
  if (pts.length < 2) return null;
  const cum = [0];
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (let i = 0; i < pts.length; i++) {
    const [x, z] = pts[i];
    if (x < x0) x0 = x; if (x > x1) x1 = x;
    if (z < z0) z0 = z; if (z > z1) z1 = z;
    if (i > 0) cum.push(cum[i - 1] + Math.hypot(x - pts[i - 1][0], z - pts[i - 1][1]));
  }
  const len = cum[cum.length - 1];
  if (len < 1.2) return null;
  return { pts, cum, ys: hasY ? ys : null, len, closed: !!closed, bb: [x0, z0, x1, z1], kind };
}

// 하천변 자전거도로를 코드가 알아서 깔던 것을 끈다(2026-12-15 사장님 지시) —
// 이제 맵 에디터에서 "🚲 자전거도로"로 직접 그린다(ROAD_SEGMENTS의 kind "bike").
const AUTO_RIVER_BIKE_LANES = false;

function buildBikePaths() {
  bikePaths = [];
  // 0) 맵 에디터에서 그린 자전거도로(ROAD_SEGMENTS kind "bike") — 폭·종류를 그대로 쓴다
  for (const seg of ROAD_SEGMENTS) {
    if (seg?.kind !== "bike" || !seg.a || !seg.b) continue;
    const look = roadLook(seg);
    const pts = seg.curve
      ? (() => { // 곡선 구간은 몇 점으로 나눠 따라간다
        const out = [];
        for (let i = 0; i <= 12; i++) {
          const t = i / 12, u = 1 - t;
          out.push([
            u * u * seg.a[0] + 2 * u * t * seg.curve[0] + t * t * seg.b[0],
            u * u * seg.a[1] + 2 * u * t * seg.curve[1] + t * t * seg.b[1],
            null,
          ]);
        }
        return out;
      })()
      : [[seg.a[0], seg.a[1], null], [seg.b[0], seg.b[1], null]];
    const bp = finalizeBikePath(pts, false, "lane");
    if (!bp) continue;
    bp.lane = true; // 노면 표시를 그린다(buildBikeLanes)
    bp.halfW = Math.max(1, (Number(seg.width) || 4) / 2) * WORLD_SCALE;
    bp.style = look.bikeStyle || "bike";
    bikePaths.push(bp);
  }
  // 1) 청계천 산책로 중심선
  for (const w of cgWalks) {
    const n = Math.min(w.inner.length, w.outer.length);
    if (n < 2) continue;
    const mid = [];
    for (let i = 0; i < n; i++) {
      const a = w.inner[i], b = w.outer[i];
      mid.push([(a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, (a[2] + b[2]) * 0.5 + 0.03]);
    }
    const bp = finalizeBikePath(mid, false, "river");
    if (bp) bikePaths.push(bp);
  }

  // 2) 한강·중랑천·청계천·탄천 등 자동 하천 고수부지(RIVERS k==="b") 중심선 추출 후 이어붙이기
  const bankPieces = [];
  for (const r of (RIVERS || [])) {
    if (r.k !== "b" || !r.p) continue;
    const n = Math.floor(r.p.length / 3);
    if (n < 6) continue;
    const verts = [];
    for (let i = 0; i < n; i++) verts.push([r.p[i * 3], r.p[i * 3 + 1], r.p[i * 3 + 2] + RIVER_BANK_ABOVE]);
    const ew = r.ew || "";
    const caps = [];
    for (let i = 0; i < n; i++) { if (ew[i] === "0") caps.push(i); }
    let sideA = null, sideB = null;
    if (caps.length >= 2) {
      const c0 = caps[0], c1 = caps[1];
      sideA = [];
      for (let i = (c0 + 1) % n; ; i = (i + 1) % n) { sideA.push(verts[i]); if (i === c1) break; }
      sideB = [];
      for (let i = (c1 + 1) % n; ; i = (i + 1) % n) { sideB.push(verts[i]); if (i === c0) break; }
      sideB.reverse();
    } else if (caps.length === 1) {
      const c0 = caps[0], c1 = (c0 + Math.floor(n / 2)) % n;
      sideA = [];
      for (let i = (c0 + 1) % n; ; i = (i + 1) % n) { sideA.push(verts[i]); if (i === c1) break; }
      sideB = [];
      for (let i = c1; ; i = (i + 1) % n) { sideB.push(verts[i]); if (i === c0) break; }
      sideB.reverse();
    }
    if (!sideA || !sideB || sideA.length < 2 || sideB.length < 2) continue;
    const samples = Math.max(4, Math.min(18, Math.round((sideA.length + sideB.length) * 0.45)));
    const rA = resampleRawChain(sideA, samples);
    const rB = resampleRawChain(sideB, samples);
    const mid = [];
    let lenRaw = 0;
    for (let k = 0; k < samples; k++) {
      const pt = [(rA[k][0] + rB[k][0]) * 0.5, (rA[k][1] + rB[k][1]) * 0.5, (rA[k][2] + rB[k][2]) * 0.5];
      if (k > 0) lenRaw += Math.hypot(pt[0] - mid[k - 1][0], pt[1] - mid[k - 1][1]);
      mid.push(pt);
    }
    if (lenRaw >= 8) bankPieces.push({ name: r.n, pts: mid, used: false });
  }
  // 같은 하천의 인접 고수부지 중심선을 긴 연속 자전거도로로 이어붙인다
  const STITCH_RAW = 18;
  for (let i = 0; i < bankPieces.length; i++) {
    if (bankPieces[i].used) continue;
    bankPieces[i].used = true;
    let chain = bankPieces[i].pts.slice();
    const rName = bankPieces[i].name;
    let grew = true;
    while (grew) {
      grew = false;
      const head = chain[0], tail = chain[chain.length - 1];
      let bestIdx = -1, bestDist = STITCH_RAW, bestMode = 0; // 0=tail+start, 1=tail+end(rev), 2=head+end, 3=head+start(rev)
      for (let j = 0; j < bankPieces.length; j++) {
        const bp = bankPieces[j];
        if (bp.used || bp.name !== rName) continue;
        const s = bp.pts[0], e = bp.pts[bp.pts.length - 1];
        const d0 = Math.hypot(tail[0] - s[0], tail[1] - s[1]);
        const d1 = Math.hypot(tail[0] - e[0], tail[1] - e[1]);
        const d2 = Math.hypot(head[0] - e[0], head[1] - e[1]);
        const d3 = Math.hypot(head[0] - s[0], head[1] - s[1]);
        if (d0 < bestDist) { bestDist = d0; bestIdx = j; bestMode = 0; }
        if (d1 < bestDist) { bestDist = d1; bestIdx = j; bestMode = 1; }
        if (d2 < bestDist) { bestDist = d2; bestIdx = j; bestMode = 2; }
        if (d3 < bestDist) { bestDist = d3; bestIdx = j; bestMode = 3; }
      }
      if (bestIdx >= 0) {
        const add = bankPieces[bestIdx].pts;
        bankPieces[bestIdx].used = true;
        if (bestMode === 0) chain = chain.concat(add.slice(1));
        else if (bestMode === 1) chain = chain.concat(add.slice(0, -1).reverse());
        else if (bestMode === 2) chain = add.slice(0, -1).concat(chain);
        else chain = add.slice(1).reverse().concat(chain);
        grew = true;
      }
    }
    const bp = finalizeBikePath(chain, false, "river");
    // 고수부지 자전거도로 — 예전엔 여기서 자동으로 깔았다. 지금은 꺼 두고 맵 에디터에서 직접 그린다.
    if (bp && AUTO_RIVER_BIKE_LANES) { bp.bank = true; bikePaths.push(bp); }
  }

  // 3) 공원(PARKS) 안쪽 둘레길 순환 루프
  for (const park of PARKS) {
    if (park.pts && park.pts.length >= 3) {
      let cx = 0, cz = 0;
      park.pts.forEach(([x, z]) => { cx += x; cz += z; });
      cx /= park.pts.length; cz /= park.pts.length;
      const loop = park.pts.map(([x, z]) => [cx + (x - cx) * 0.74, cz + (z - cz) * 0.74, null]);
      const bp = finalizeBikePath(loop, true, "park");
      if (bp && bp.len >= 5) bikePaths.push(bp);
    } else if (park.w && park.d && Math.min(park.w, park.d) >= 16) {
      const rx = park.w * 0.35, rz = park.d * 0.35;
      const rad = park.rotationDeg ? THREE.MathUtils.degToRad(park.rotationDeg) : 0;
      const cs = Math.cos(rad), sn = Math.sin(rad);
      const loop = [];
      for (let k = 0; k < 14; k++) {
        const a = (k / 14) * Math.PI * 2;
        const lx = Math.cos(a) * rx, lz = Math.sin(a) * rz;
        loop.push([park.x + lx * cs + lz * sn, park.z - lx * sn + lz * cs, null]);
      }
      const bp = finalizeBikePath(loop, true, "park");
      if (bp && bp.len >= 5) bikePaths.push(bp);
    }
  }
}

function makeBikeFrameGeometry() {
  const parts = [];
  const tube = (r, len, x, y, z, rx = 0, ry = 0, rz = 0) => {
    const g = new THREE.CylinderGeometry(r, r, len, 6);
    if (rx) g.rotateX(rx); if (ry) g.rotateY(ry); if (rz) g.rotateZ(rz);
    g.translate(x, y, z);
    parts.push(g);
  };
  const box = (w, h, d, x, y, z) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); parts.push(g); };
  // 다이아몬드 프레임 (앞 = +Z, 바퀴 중심 y = 0.052, 앞바퀴 z = +0.09, 뒷바퀴 z = -0.09)
  tube(0.006, 0.115, 0, 0.125, 0.015, Math.PI / 2 - 0.12); // 탑튜브
  tube(0.0065, 0.125, 0, 0.09, 0.028, Math.PI / 2 + 0.58); // 다운튜브
  tube(0.006, 0.11, 0, 0.1, -0.028, -0.25); // 시트튜브
  tube(0.005, 0.095, 0, 0.088, -0.06, Math.PI / 2 - 0.72); // 시트스테이
  tube(0.006, 0.115, 0, 0.1, 0.078, -0.3); // 포크·헤드튜브
  tube(0.005, 0.095, 0, 0.16, 0.068, 0, 0, Math.PI / 2); // 핸들바
  box(0.026, 0.012, 0.044, 0, 0.155, -0.045); // 안장
  return mergeGeometries(parts);
}

// ── 거리 소품: 횡단보도 볼라드 · 따릉이 대여소 · 한강 자전거도로 노면 표시 ──
const streetRand = (seed) => () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function addInstanced(geo, mat, mats, { collide = false, shadow = true, kind = null } = {}) {
  if (!mats.length) return null;
  const inst = new THREE.InstancedMesh(geo, mat, mats.length);
  mats.forEach((m, i) => inst.setMatrixAt(i, m));
  inst.instanceMatrix.needsUpdate = true;
  inst.computeBoundingSphere();
  inst.castShadow = shadow;
  inst.receiveShadow = true;
  inst.userData.noConform = true;
  inst.userData.noTerrainTess = true;
  if (collide) inst.userData.collide = true; else inst.userData.noCollide = true;
  if (kind) inst.userData.streetProp = kind;
  scene.add(inst);
  return inst;
}
const _sfQ = new THREE.Quaternion(), _sfUp = new THREE.Vector3(0, 1, 0), _sfP = new THREE.Vector3(), _sfS = new THREE.Vector3(1, 1, 1);
function sfMatrix(x, y, z, yaw, sx = 1, sy = 1, sz = 1) {
  _sfQ.setFromAxisAngle(_sfUp, yaw);
  return new THREE.Matrix4().compose(_sfP.set(x, y, z), _sfQ, _sfS.set(sx, sy, sz));
}

// 횡단보도 양끝 보도 턱 위에 볼라드(탄성 고무 볼라드: 진회색 몸통 + 노란 반사띠 + 둥근 머리)를 1.4m 간격으로.
// 가운데는 비워(2.8m) 사람이 지나가게 한다. 보도가 없는 길(골목)은 세우지 않는다.
function buildCrosswalkBollards() {
  const W = WORLD_SCALE;
  const list = (roadMarkings?.crossings || []).filter((c) => c && c.pedSignals !== false);
  const bodies = [], bands = [];
  const OFFS = [-2.1, -1.4, 1.4, 2.1];
  for (const c of list) {
    const seg = ROAD_SEGMENTS[c.seg];
    if (!seg || !(seg.sidewalk > 0) || seg.bridge || seg.elevated) continue;
    for (const side of [1, -1]) {
      for (const a of OFFS) {
        if (Math.abs(a) > (c.depth || 4) / 2 + 0.2) continue;
        // 연석에서 보도 쪽으로 걸어 들어가며 실제로 그려진 보도(둥근 모서리 포함)가 시작되는 곳을 찾고, 거기서 0.4m 안쪽에 세운다
        let x = 0, z = 0, found = false;
        for (let st = 0; st <= 16 && !found; st++) {
          const oo = c.half - 0.2 + st * 0.2;
          const px = (c.x + c.rx * side * oo + c.hx * a) * W, pz = (c.z + c.rz * side * oo + c.hz * a) * W;
          if (onRaisedSidewalk(px, pz)) {
            x = (c.x + c.rx * side * (oo + 0.4) + c.hx * a) * W; z = (c.z + c.rz * side * (oo + 0.4) + c.hz * a) * W;
            found = onRaisedSidewalk(x, z);
            if (!found) break;
          }
        }
        if (!found) continue; // 보도 없는 곳
        const ty = getTerrainY(x, z);
        const y = groundHeightAt(x, z, ty);
        if (y - ty > 0.6 * W || y - ty < SIDEWALK_TOP_Y - 0.01) continue; // 다리·데크 위, 또는 보도가 내려앉은 곳은 건너뛴다
        bodies.push(sfMatrix(x, y, z, 0));
        bands.push(sfMatrix(x, y, z, 0));
      }
    }
  }
  if (!bodies.length) return;
  const body = new THREE.CapsuleGeometry(0.085 * W, 0.62 * W, 4, 10);
  body.translate(0, 0.31 * W, 0); // 아래 반구는 보도 속에 묻힌다
  const band = new THREE.CylinderGeometry(0.089 * W, 0.089 * W, 0.08 * W, 10, 1, true);
  band.translate(0, 0.6 * W, 0);
  addInstanced(body, new THREE.MeshStandardMaterial({ color: 0x3b3f45, roughness: 0.6 }), bodies, { collide: true, kind: "bollard" });
  addInstanced(band, new THREE.MeshStandardMaterial({ color: 0xf2c230, roughness: 0.35, emissive: 0x3a2a00, side: THREE.DoubleSide }), bands, { shadow: false });
  console.log(`[거리 소품] 횡단보도 볼라드 ${bodies.length}개`);
}

// 따릉이 대여소: 넓은 보도(4.2m 이상) 차도 쪽에 거치대 + 자전거 4~8대(빈 자리도 있게) + 키오스크.
// 대여소끼리 220m 이상, 횡단보도·버스정류장에서 15m 이상 떨어진 곳에만, 결정적 난수로 드문드문.
function ttareungiSignTexture() {
  const c = document.createElement("canvas");
  c.width = 256; c.height = 128;
  const g = c.getContext("2d");
  g.fillStyle = "#18a058"; g.fillRect(0, 0, 256, 128);
  g.fillStyle = "#ffffff"; g.fillRect(0, 92, 256, 36);
  g.font = "bold 52px sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("따릉이", 128, 48);
  g.fillStyle = "#18a058"; g.font = "bold 22px sans-serif";
  g.fillText("서울자전거 대여소", 128, 111);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function buildBikeShareStations() {
  const W = WORLD_SCALE;
  const rnd = streetRand(20261215);
  const avoid = [];
  (roadMarkings?.crossings || []).forEach((c) => avoid.push([c.x * W, c.z * W, 15 * W]));
  PLACES.forEach((p) => { if (p.type === "버스정류장") avoid.push([p.x * W, p.z * W, 15 * W]); });
  const stations = [];
  const MIN_GAP = 220 * W, MIN_SW = 4.2 * W;
  const frames = [], wheels = [], baskets = [], posts = [], rails = [], kiosks = [], kioskTops = [], signs = [];
  for (const path of pedPaths) {
    if (!path.curb || path.len < 30 * W) continue;
    for (let d = (20 + rnd() * 120) * W; d < path.len - 12 * W; d += (150 + rnd() * 140) * W) {
      if (rnd() > 0.45) continue;
      const q = pathPose(path, d, 0);
      const k = q.k;
      if ((path.effW[k] ?? 0) < MIN_SW || (path.effW[k + 1] ?? 0) < MIN_SW) continue;
      const nDock = 5 + Math.floor(rnd() * 4);
      const span = (nDock * 0.8 + 1.2) * W;
      // 대여소 길이만큼 보도가 곧아야 한다(꺾이는 모퉁이 피함)
      const q2 = pathPose(path, Math.min(path.len, d + span), k);
      if (q.tx * q2.tx + q.tz * q2.tz < 0.985) continue;
      if (avoid.some(([ax, az, r]) => Math.hypot(ax - q.x, az - q.z) < r)) continue;
      if (stations.some(([sx, sz]) => Math.hypot(sx - q.x, sz - q.z) < MIN_GAP)) continue;
      // 차도 쪽(연석) 방향: 보도 가운데선에서 연석으로
      const ca = path.curb[k], cb = path.curb[k + 1];
      const segL = path.cum[k + 1] - path.cum[k] || 1e-6, t = (d - path.cum[k]) / segL;
      const cx = ca[0] + (cb[0] - ca[0]) * t, cz = ca[1] + (cb[1] - ca[1]) * t;
      let nx = q.x - cx, nz = q.z - cz;
      const nl = Math.hypot(nx, nz);
      if (nl < 1e-4) continue;
      nx /= nl; nz /= nl; // 연석 → 건물 쪽
      stations.push([q.x, q.z]);
      const yawBike = Math.atan2(-nx, -nz); // 자전거 앞이 차도(거치대) 쪽
      const railYaw = Math.atan2(q.tx, q.tz);
      for (let i = 0; i < nDock; i++) {
        const along = (i * 0.8 + 0.4) * W;
        const bx0 = cx + q.tx * along, bz0 = cz + q.tz * along;
        const px = bx0 + nx * 0.6 * W, pz = bz0 + nz * 0.6 * W;
        const py = groundHeightAt(px, pz, q.y);
        posts.push(sfMatrix(px, py, pz, railYaw));
        if (rnd() < 0.25) continue; // 빈 거치대
        const bx = bx0 + nx * 1.55 * W, bz = bz0 + nz * 1.55 * W;
        const by = groundHeightAt(bx, bz, q.y);
        frames.push(sfMatrix(bx, by, bz, yawBike));
        baskets.push(sfMatrix(bx, by, bz, yawBike));
        for (const wz of [0.09, -0.09]) wheels.push(sfMatrix(bx - nx * wz, by + 0.052, bz - nz * wz, yawBike));
      }
      // 거치대 레일(낮은 가로 막대)
      const midA = (nDock * 0.8) / 2 * W;
      const rx = cx + q.tx * midA + nx * 0.6 * W, rz = cz + q.tz * midA + nz * 0.6 * W;
      rails.push(sfMatrix(rx, groundHeightAt(rx, rz, q.y), rz, railYaw, 1, 1, nDock * 0.8));
      // 키오스크(대여소 끝, 건물 쪽을 바라봄)
      const ka = (nDock * 0.8 + 0.7) * W;
      const kx = cx + q.tx * ka + nx * 0.9 * W, kz = cz + q.tz * ka + nz * 0.9 * W;
      const ky = groundHeightAt(kx, kz, q.y);
      const kYaw = Math.atan2(nx, nz);
      kiosks.push(sfMatrix(kx, ky, kz, kYaw));
      kioskTops.push(sfMatrix(kx, ky, kz, kYaw));
      signs.push(sfMatrix(kx, ky, kz, kYaw));
    }
  }
  if (!stations.length) return;
  const green = new THREE.MeshStandardMaterial({ color: 0x18a058, roughness: 0.5 });
  const frameGeo = makeBikeFrameGeometry();
  addInstanced(frameGeo, new THREE.MeshStandardMaterial({ color: 0xf1f3f2, roughness: 0.4, metalness: 0.3 }), frames);
  const wheelGeo = new THREE.TorusGeometry(0.048, 0.0075, 6, 14);
  wheelGeo.rotateY(Math.PI / 2);
  addInstanced(wheelGeo, new THREE.MeshStandardMaterial({ color: 0x1a1c20, roughness: 0.85 }), wheels);
  const basketGeo = new THREE.BoxGeometry(0.06, 0.04, 0.05);
  basketGeo.translate(0, 0.135, 0.125);
  addInstanced(basketGeo, green, baskets);
  const postGeo = new THREE.BoxGeometry(0.1 * W, 0.75 * W, 0.12 * W);
  postGeo.translate(0, 0.375 * W, 0);
  addInstanced(postGeo, new THREE.MeshStandardMaterial({ color: 0x9aa0a6, roughness: 0.4, metalness: 0.5 }), posts, { collide: true });
  const railGeo = new THREE.BoxGeometry(0.05 * W, 0.05 * W, W);
  railGeo.translate(0, 0.55 * W, 0);
  addInstanced(railGeo, green, rails);
  const kioskGeo = new THREE.BoxGeometry(0.45 * W, 1.45 * W, 0.32 * W);
  kioskGeo.translate(0, 0.725 * W, 0);
  addInstanced(kioskGeo, new THREE.MeshStandardMaterial({ color: 0xe9ecea, roughness: 0.5 }), kiosks, { collide: true, kind: "kiosk" });
  const topGeo = new THREE.BoxGeometry(0.5 * W, 0.16 * W, 0.36 * W);
  topGeo.translate(0, 1.53 * W, 0);
  addInstanced(topGeo, green, kioskTops);
  const signGeo = new THREE.PlaneGeometry(0.42 * W, 0.21 * W);
  signGeo.translate(0, 1.2 * W, 0.161 * W);
  addInstanced(signGeo, new THREE.MeshBasicMaterial({ map: ttareungiSignTexture() }), signs, { shadow: false });
  console.log(`[거리 소품] 따릉이 대여소 ${stations.length}곳 · 자전거 ${frames.length}대`);
}

// 한강·중랑천 등 고수부지 자전거도로: 4m 폭 아스팔트 띠 + 양쪽 흰 실선 + 가운데 노란 점선, 60m마다
// 차로별 자전거 그림·진행 화살표(우측 통행). 지도 전체라 1.5km 칸으로 나눠 화면 밖 칸은 그리지 않는다.
function bikeLaneTexture() {
  const c = document.createElement("canvas");
  c.width = 128; c.height = 512; // 가로 4m × 세로 16m
  const g = c.getContext("2d");
  g.fillStyle = "#55575c"; g.fillRect(0, 0, 128, 512);
  const rnd = streetRand(31);
  for (let i = 0; i < 1600; i++) {
    const v = 70 + rnd() * 40 | 0;
    g.fillStyle = `rgba(${v},${v},${v + 4},0.35)`;
    g.fillRect(rnd() * 128, rnd() * 512, 1 + rnd() * 2, 1 + rnd() * 2);
  }
  g.fillStyle = "#eeeeea";
  g.fillRect(4, 0, 4, 512); g.fillRect(120, 0, 4, 512); // 가장자리 실선
  g.fillStyle = "#f0c419";
  for (let y = 0; y < 512; y += 128) g.fillRect(61, y + 16, 6, 96); // 가운데 노란 점선(3m 칠, 1m 띄움)
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.ClampToEdgeWrapping; t.wrapT = THREE.RepeatWrapping;
  t.anisotropy = 8;
  return t;
}
function bikeSymbolTexture() {
  const c = document.createElement("canvas");
  c.width = 128; c.height = 256; // 1.5m × 3m: 위쪽 = 진행 방향
  const g = c.getContext("2d");
  g.strokeStyle = g.fillStyle = "#f4f4f0";
  g.lineWidth = 7; g.lineCap = g.lineJoin = "round";
  // 진행 화살표
  g.beginPath(); g.moveTo(64, 10); g.lineTo(28, 58); g.lineTo(50, 58); g.lineTo(50, 98); g.lineTo(78, 98); g.lineTo(78, 58); g.lineTo(100, 58); g.closePath(); g.fill();
  // 자전거(옆모습을 길 방향으로 눕혀 그림: 앞바퀴가 위)
  g.beginPath(); g.arc(64, 140, 22, 0, Math.PI * 2); g.stroke();
  g.beginPath(); g.arc(64, 222, 22, 0, Math.PI * 2); g.stroke();
  g.beginPath(); g.moveTo(64, 140); g.lineTo(44, 176); g.lineTo(64, 222); g.lineTo(80, 180); g.lineTo(44, 176); g.stroke();
  g.beginPath(); g.moveTo(80, 180); g.lineTo(88, 172); g.stroke();
  g.beginPath(); g.moveTo(64, 140); g.lineTo(52, 130); g.lineTo(70, 126); g.stroke();
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
// 자전거도로 중심점 격자(나무 피하기용): 칸 = 10m, 반경 안에 중심점이 있으면 자전거도로 위
const bikeLaneGrid = new Map();
const BIKE_LANE_GRID = 10 * WORLD_SCALE, BIKE_LANE_CLEAR = 6 * WORLD_SCALE;
function bikeLaneHit(wx, wz) {
  if (!bikeLaneGrid.size) return false;
  const gx = Math.floor(wx / BIKE_LANE_GRID), gz = Math.floor(wz / BIKE_LANE_GRID);
  for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
    const list = bikeLaneGrid.get((gx + i) * 100003 + gz + j);
    if (list) for (let k = 0; k < list.length; k += 2) if (Math.hypot(list[k] - wx, list[k + 1] - wz) < BIKE_LANE_CLEAR) return true;
  }
  return false;
}
function buildRiverBikeLanes() {
  const W = WORLD_SCALE;
  // 맵 에디터에서 그린 자전거도로(lane) + 예전 방식으로 깔린 고수부지(bank).
  // 그린 것은 너무 짧아도 그려 준다(직접 놓은 거니까).
  const lanes = bikePaths.filter((p) => p.lane || (p.bank && p.len > 40 * W));
  if (!lanes.length) return;
  const STEP = 3 * W, LIFT = 0.08 * W; // 약 8cm 띄움
  const TILE = 16 * W;
  const CELL = 1500 * W;
  const cells = new Map();
  const cellOf = (x, z) => {
    const key = Math.floor(x / CELL) * 100003 + Math.floor(z / CELL);
    let c = cells.get(key);
    if (!c) cells.set(key, (c = { pos: [], uv: [], idx: [] }));
    return c;
  };
  const symbols = [];
  let quads = 0;
  for (const path of lanes) {
    const HALF = path.halfW || 2 * W; // 그린 자전거도로는 저마다 폭이 다르다
    const style = path.style || "bike";
    const drawn = !!path.lane; // 직접 그린 길은 지형을 따라 끝까지 깐다(둔치 맞춤 자르기를 하지 않는다)
    // 길을 3m 간격으로 다시 나눈 단면(가운데·왼쪽·오른쪽)
    const n = Math.max(2, Math.ceil(path.len / STEP));
    const secs = [];
    let hint = 0;
    for (let i = 0; i <= n; i++) {
      const d = (path.len * i) / n;
      const q = pathPose(path, d, hint);
      hint = q.k;
      // 꺾이는 곳은 앞뒤 접선을 평균해 띠가 접히지 않게
      const qa = pathPose(path, Math.max(0, d - STEP), q.k), qb = pathPose(path, Math.min(path.len, d + STEP), q.k);
      let tx = qa.tx + qb.tx, tz = qa.tz + qb.tz;
      const tl = Math.hypot(tx, tz) || 1; tx /= tl; tz /= tl;
      const nx = -tz, nz = tx;
      const L = [q.x + nx * HALF, q.z + nz * HALF], R = [q.x - nx * HALF, q.z - nz * HALF];
      const yc = getTerrainY(q.x, q.z), yl = getTerrainY(L[0], L[1]), yr = getTerrainY(R[0], R[1]);
      // 띠 양끝이 둔치 밖(물·옹벽 아래위)으로 나가면 그 단면은 끊는다
      const ok = drawn || (Math.abs(yl - yc) < 0.35 * W && Math.abs(yr - yc) < 0.35 * W);
      secs.push({ d, x: q.x, z: q.z, tx, tz, L, R, yl: yl + LIFT, yr: yr + LIFT, ok });
      if (ok) {
        const gk = Math.floor(q.x / BIKE_LANE_GRID) * 100003 + Math.floor(q.z / BIKE_LANE_GRID);
        let list = bikeLaneGrid.get(gk);
        if (!list) bikeLaneGrid.set(gk, (list = []));
        list.push(q.x, q.z);
      }
    }
    for (let i = 0; i < secs.length - 1; i++) {
      const a = secs[i], b = secs[i + 1];
      if (!a.ok || !b.ok) continue;
      const c = cellOf((a.x + b.x) / 2, (a.z + b.z) / 2);
      const base = c.pos.length / 3;
      c.pos.push(a.L[0], a.yl, a.L[1], a.R[0], a.yr, a.R[1], b.R[0], b.yr, b.R[1], b.L[0], b.yl, b.L[1]);
      const va = a.d / TILE, vb = b.d / TILE;
      c.uv.push(0, va, 1, va, 1, vb, 0, vb);
      c.idx.push(base, base + 2, base + 1, base, base + 3, base + 2);
      quads++;
    }
    // 60m마다 차로별 자전거 그림(우측 통행: 진행 방향 오른쪽 차로)
    // 산책로만(walkway)이면 자전거 표시를 그리지 않고, 자전거+산책로(bikewalk)면 한쪽 차로에만 그린다.
    if (style === "walkway") continue;
    const bikeBothWays = style !== "bikewalk";
    for (let d = 30 * W; d < path.len - 5 * W; d += 60 * W) {
      const i = Math.round(d / (path.len / n));
      const s = secs[Math.min(secs.length - 1, i)];
      if (!s || !s.ok) continue;
      const nx = -s.tz, nz = s.tx, y = (s.yl + s.yr) / 2 + 0.002 * W;
      const fyaw = Math.atan2(s.tx, s.tz);
      symbols.push(sfMatrix(s.x - nx * HALF / 2, y, s.z - nz * HALF / 2, fyaw)); // 정방향 차로
      if (bikeBothWays) symbols.push(sfMatrix(s.x + nx * HALF / 2, y, s.z + nz * HALF / 2, fyaw + Math.PI)); // 역방향 차로
    }
  }
  const mat = new THREE.MeshStandardMaterial({ map: bikeLaneTexture(), roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
  for (const c of cells.values()) {
    if (!c.idx.length) continue;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(c.pos, 3));
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(c.uv, 2));
    geo.setIndex(c.idx);
    geo.computeVertexNormals();
    const m = new THREE.Mesh(geo, mat);
    m.receiveShadow = true;
    m.userData.noConform = true; m.userData.noTerrainTess = true; m.userData.noCollide = true;
    scene.add(m);
  }
  if (symbols.length) {
    const g = new THREE.PlaneGeometry(1.5 * W, 3 * W);
    g.rotateX(-Math.PI / 2); // 위쪽(+v)이 -Z → 아래 회전으로 진행 방향(+Z)에 맞춘다
    g.rotateY(Math.PI);
    addInstanced(g, new THREE.MeshBasicMaterial({ map: bikeSymbolTexture(), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -4 }), symbols, { shadow: false, kind: "bikeSymbol" });
  }
  console.log(`[거리 소품] 자전거도로 노면 ${lanes.length}줄 · ${quads}조각 · 그림 ${symbols.length}개`);
}

function makeBikeRiderGeometry() {
  const parts = [];
  const add = (g, shade) => {
    const n = g.attributes.position.count;
    const col = new Float32Array(n * 3).fill(shade);
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    parts.push(g);
  };
  const torso = new THREE.BoxGeometry(0.095, 0.135, 0.062);
  torso.rotateX(0.45); // 자전거 타며 앞으로 숙인 자세
  torso.translate(0, 0.235, -0.015);
  add(torso, 1);
  [-1, 1].forEach((sx) => {
    const arm = new THREE.BoxGeometry(0.026, 0.026, 0.125);
    arm.rotateX(0.55);
    arm.translate(sx * 0.05, 0.225, 0.045);
    add(arm, 1);
    const thigh = new THREE.BoxGeometry(0.032, 0.085, 0.036);
    thigh.rotateX(sx > 0 ? 0.55 : -0.15);
    thigh.translate(sx * 0.026, 0.135, -0.02);
    add(thigh, 0.22);
    const shin = new THREE.BoxGeometry(0.028, 0.08, 0.03);
    shin.rotateX(sx > 0 ? -0.35 : 0.25);
    shin.translate(sx * 0.026, 0.075, -0.005);
    add(shin, 0.22);
  });
  return mergeGeometries(parts);
}

function buildRiverParkBikes() {
  buildBikePaths();
  bikes = [];
  bikeMeshes = null;
  if (!bikePaths.length) return;
  const frame = new THREE.InstancedMesh(makeBikeFrameGeometry(), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4, metalness: 0.35 }), BIKE_COUNT);
  const wheelGeo = new THREE.TorusGeometry(0.048, 0.0075, 6, 14);
  wheelGeo.rotateY(Math.PI / 2);
  const wheels = new THREE.InstancedMesh(wheelGeo, new THREE.MeshStandardMaterial({ color: 0x1a1c20, roughness: 0.85 }), BIKE_COUNT * 2);
  const rider = new THREE.InstancedMesh(makeBikeRiderGeometry(), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85, vertexColors: true }), BIKE_COUNT);
  const helmetGeo = new THREE.SphereGeometry(0.044, 10, 8);
  helmetGeo.scale(1, 0.86, 1.15);
  helmetGeo.translate(0, 0.33, 0.025);
  const helmet = new THREE.InstancedMesh(helmetGeo, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.35 }), BIKE_COUNT);
  const shadowGeo = new THREE.CircleGeometry(0.11, 12);
  shadowGeo.rotateX(-Math.PI / 2);
  const shadow = new THREE.InstancedMesh(shadowGeo, new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.22, depthWrite: false }), BIKE_COUNT);
  const lights = new THREE.InstancedMesh(new THREE.BoxGeometry(0.022, 0.022, 0.022), new THREE.MeshBasicMaterial({ color: 0xffffff }), BIKE_COUNT * 2);
  const all = [frame, wheels, rider, helmet, shadow, lights];
  all.forEach((m) => { m.frustumCulled = false; m.count = 0; scene.add(m); });
  [frame, rider, helmet, lights].forEach((m) => m.setColorAt(0, new THREE.Color(0xffffff)));
  bikeMeshes = { frame, wheels, rider, helmet, shadow, lights, all };
  for (let i = 0; i < BIKE_COUNT; i++) {
    bikes.push({ active: false, slot: i, phase: Math.random() * 6, bellCd: 0, lean: 0 });
  }
}

function bikeDensity(h) {
  if (h < 5.5 || h >= 23) return 0.1;
  if ((h >= 6.5 && h < 10) || (h >= 16 && h < 21)) return 1.0; // 아침 운동·저녁 라이딩 피크
  return 0.65;
}

function spawnBike(bk) {
  const cp = character.position;
  const near = bikePaths.filter((p) => {
    const [x0, z0, x1, z1] = p.bb;
    return cp.x >= x0 - BIKE_SPAWN_MAX && cp.x <= x1 + BIKE_SPAWN_MAX && cp.z >= z0 - BIKE_SPAWN_MAX && cp.z <= z1 + BIKE_SPAWN_MAX;
  });
  if (!near.length) return false;
  for (let attempt = 0; attempt < 25; attempt++) {
    const path = near[Math.floor(Math.random() * near.length)];
    const d = Math.random() * path.len;
    const q = pathPose(path, d, 0);
    const dist = Math.hypot(q.x - cp.x, q.z - cp.z);
    if (dist < 4.5 || dist > BIKE_SPAWN_MAX) continue;
    Object.assign(bk, {
      active: true,
      path,
      d,
      k: q.k,
      dir: Math.random() < 0.5 ? 1 : -1,
      x: q.x, z: q.z,
      speed: path.kind === "park" ? (1.15 + Math.random() * 0.55) : (1.75 + Math.random() * 1.15),
      lateral: 0.14 + Math.random() * 0.14, // 우측통행 편차
      lean: 0, prevYaw: undefined, colorSlot: -1, bellCd: 0,
    });
    return true;
  }
  return false;
}

function updateRiverParkBikes(dt) {
  if (!bikeMeshes || !character || !bikePaths.length) return;
  const cp = character.position;
  bikeBellCooldown = Math.max(0, bikeBellCooldown - dt);
  bikeRespawnTimer += dt;
  if (bikeRespawnTimer >= 0.7) {
    bikeRespawnTimer = 0;
    const allowed = Math.round(BIKE_COUNT * bikeDensity(worldHour));
    for (const bk of bikes) {
      if (bk.slot >= allowed) {
        if (bk.active && safeToHide(bk.x, bk.z)) bk.active = false;
        continue;
      }
      const far = !bk.active || Math.hypot(bk.x - cp.x, bk.z - cp.z) > BIKE_DESPAWN;
      if (far) {
        bk.active = false;
        spawnBike(bk);
      }
    }
  }
  const { frame, wheels, rider, helmet, shadow, lights } = bikeMeshes;
  const m = new THREE.Matrix4(), base = new THREE.Matrix4(), part = new THREE.Matrix4(), rot = new THREE.Matrix4();
  const whiteCol = new THREE.Color(0xfff6d6), redCol = new THREE.Color(0xff2424);
  const nightLights = nightLevel > 0.25;
  let n = 0, nw = 0, nl = 0;
  let lightsColorDirty = false;
  for (const bk of bikes) {
    if (!bk.active) continue;
    bk.bellCd = Math.max(0, (bk.bellCd || 0) - dt);
    const path = bk.path;
    // 로이가 가까우면 살짝 속도를 줄이고 가끔 맑은 자전거 벨("따르릉!")
    const dChar = Math.hypot(bk.x - cp.x, bk.z - cp.z);
    let spd = bk.speed;
    if (dChar < 3.4) {
      spd *= dChar < 1.3 ? 0.35 : 0.72;
      if (dChar < 2.8 && bk.bellCd <= 0 && bikeBellCooldown <= 0) {
        bk.bellCd = 16;
        bikeBellCooldown = 6;
        playBikeBell(Math.max(0.35, 1 - dChar / 3.5));
      }
    }
    bk.d += bk.dir * spd * dt;
    if (path.closed) {
      if (bk.d >= path.len) bk.d -= path.len;
      else if (bk.d < 0) bk.d += path.len;
    } else {
      if (bk.d >= path.len) { bk.d = path.len; bk.dir = -1; }
      else if (bk.d <= 0) { bk.d = 0; bk.dir = 1; }
    }
    const q = pathPose(path, bk.d, bk.k);
    bk.k = q.k;
    const fx = q.tx * bk.dir, fz = q.tz * bk.dir;
    const rx = -fz, rz = fx; // 진행 방향 오른쪽
    bk.x = q.x + rx * bk.lateral;
    bk.z = q.z + rz * bk.lateral;
    // 높이가 들어 있는 경로(하천 고수부지·보도)는 그 높이를 그대로 쓰고, 높이가 없는 경로
    // (공원 둘레길 — finalizeBikePath에 null로 들어온다)는 그 자리 지형 높이를 따라간다.
    // pathPose는 높이가 없으면 SIDEWALK_TOP_Y(고정값 0.075)를 돌려주기 때문에, 예전엔 지형이
    // 낮은 공원(신금호공원)에서 자전거가 공중에 떠서 돌아다녔다. (2026-12-14 수정)
    const gy = path.ys ? q.y : groundHeightAt(bk.x, bk.z);
    bk.y = gy; // 점검용(__nbDebug.getBikes)

    // 커브 기울임 + 페달링 리듬
    const yaw = Math.atan2(fx, fz);
    let dy = bk.prevYaw === undefined ? 0 : yaw - bk.prevYaw;
    if (dy > Math.PI) dy -= 2 * Math.PI;
    else if (dy < -Math.PI) dy += 2 * Math.PI;
    bk.prevYaw = yaw;
    const targetLean = Math.max(-0.28, Math.min(0.28, (-dy / Math.max(dt, 1e-3)) * spd / 18));
    bk.lean += (targetLean - bk.lean) * Math.min(1, dt * 6);
    bk.phase += spd * dt * 16;
    const bob = Math.sin(bk.phase) * 0.005;

    base.makeRotationY(yaw).setPosition(bk.x, gy, bk.z);
    shadow.setMatrixAt(n, m.multiplyMatrices(base, part.makeTranslation(0, 0.004, 0)));
    base.multiply(part.makeRotationZ(bk.lean));
    frame.setMatrixAt(n, base);
    rider.setMatrixAt(n, m.multiplyMatrices(base, part.makeTranslation(0, bob, 0)));
    helmet.setMatrixAt(n, m.multiplyMatrices(base, part.makeTranslation(0, bob, 0)));
    for (const wz of [0.09, -0.09]) {
      m.multiplyMatrices(base, part.makeTranslation(0, 0.052, wz)).multiply(rot.makeRotationX(bk.phase));
      wheels.setMatrixAt(nw++, m);
    }
    if (nightLights) {
      lights.setMatrixAt(nl, m.multiplyMatrices(base, part.makeTranslation(0, 0.16, 0.095)));
      lights.setColorAt(nl++, whiteCol);
      lights.setMatrixAt(nl, m.multiplyMatrices(base, part.makeTranslation(0, 0.145, -0.08)));
      lights.setColorAt(nl++, redCol);
      lightsColorDirty = true;
    }
    if (bk.colorSlot !== n) {
      frame.setColorAt(n, new THREE.Color(BIKE_FRAME_COLORS[bk.slot % BIKE_FRAME_COLORS.length]));
      rider.setColorAt(n, new THREE.Color(BIKE_JERSEY_COLORS[bk.slot % BIKE_JERSEY_COLORS.length]));
      helmet.setColorAt(n, new THREE.Color(BIKE_HELMET_COLORS[bk.slot % BIKE_HELMET_COLORS.length]));
      [frame, rider, helmet].forEach((mesh) => { if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true; });
      bk.colorSlot = n;
    }
    n++;
  }
  frame.count = rider.count = helmet.count = shadow.count = n;
  wheels.count = nw;
  lights.count = nl;
  if (lightsColorDirty && lights.instanceColor) lights.instanceColor.needsUpdate = true;
  bikeMeshes.all.forEach((mesh) => { mesh.instanceMatrix.needsUpdate = true; });
}

// ════════════════════════════════════════════════════════════════════════════
// ── 길 잃은 아이(재이) 데려다주기 · 특별 캐릭터(산타카리나) ──
// 설정은 명세서 §13-5(재이)·§13-6(산타카리나), 캐릭터 정보는 characters.csv에 있다.
// 이 둘은 일반 행인(PED_MODEL_FILES)과 달리 따로 등장하는 캐릭터다.
// 조정할 숫자는 전부 아래 상수에 모아 뒀다 — 값만 바꾸면 동작이 달라진다.
// ════════════════════════════════════════════════════════════════════════════
const JAEI_MODEL = "char_babyman.glb";
const JAEI_MOM_MODEL = "char_woman3_dongtan.glb"; // 재이 엄마 — characters.csv의 "친구 엄마로 쓰는" 젊은 아주머니
const JAEI_SCALE_MULT = 0.85; // 로이보다 조금 작게(CHAR_SCALE에 곱한다)
const JAEI_SPAWN_MIN = 10; // 로이에게서 이만큼(월드) 떨어진 보도에 세운다 — 너무 가까우면 바로 발견된다
const JAEI_SPAWN_MAX = 26;
// "길을 걷다 보면 무작위로" — JAEI_SPAWN_CHECK_SEC마다 JAEI_SPAWN_CHANCE 확률로 나타난다(평균 1~2분쯤 걸으면 만난다)
const JAEI_SPAWN_CHECK_SEC = 5;
const JAEI_SPAWN_CHANCE = 0.05;
const JAEI_HOME_MIN_RAW = 70; // 재이 집은 재이가 선 자리에서 raw 이만큼 ~ 이만큼 떨어진 아파트로 고른다
const JAEI_HOME_MAX_RAW = 420;
const JAEI_TALK_RADIUS = 1.4; // 이 거리 안으로 들어가면 대화가 시작된다
const JAEI_LEAVE_RESET = 4; // "그냥 두고 간다" 뒤 이만큼 멀어지기 전엔 다시 말을 걸지 않는다
const JAEI_ARRIVE_RADIUS_RAW = 40; // 집 아파트까지 raw 이 거리 안에 들어가면 도착으로 본다
const JAEI_FOLLOW_GAP = 0.9; // 로이 뒤 이 거리를 지키며 따라온다
// 데려다준 뒤 다시 나타나기까지의 날 수(5일)와 대사·보상은 main.js(JAEI_COOLDOWN_DAYS, runJaeiMeet3D,
// runJaeiArrival3D)에 있다. 여기서는 등장·따라오기·도착 판정·재이 엄마 세우기만 한다.

const KARINA_MODEL = "char_karina.glb";
const KARINA_SPEED = 0.5; // 보도를 걷는 속도(일반 행인과 같은 단위)
const KARINA_TALK_RADIUS = 1.6;
const KARINA_GREET_COOLDOWN = 30; // 같은 인사를 이 초만큼은 다시 하지 않는다

let jaei = null; // { root, mixer, actions, playing, state, home, lookPhase, height }
let jaeiMom = null; // 재이 엄마(도착하면 집 앞에 나타난다)
let jaeiMomLoading = false;
let jaeiCry = null; // 재이 머리 위 😢 말풍선
let karina = null; // { root, mixer, actions, playing, path, d, dir, greetCd }
let eventCharsLoading = false;
let jaeiSpawnTimer = 0;
let jaeiSkipDay = null; // "그냥 두고 간다"를 고른 날 — 그날은 다시 나오지 않는다

// "엄마가"/"재이 엄마가"처럼 받침에 맞는 조사(이/가)를 붙인다
function josaIGa(word) {
  const ch = (word || "").charCodeAt((word || "").length - 1);
  const hasFinal = ch >= 0xac00 && ch <= 0xd7a3 && (ch - 0xac00) % 28 !== 0;
  return `${word}${hasFinal ? "이" : "가"}`;
}

// 동작 묶음 glb 하나에서 클립만 꺼내 온다 — 같은 파일을 여러 곳에서 찾아도 한 번만 받는다
const animPackClipCache = new Map(); // glb 파일명 → Promise<clips[]>
function loadAnimPackClips(file) {
  if (!animPackClipCache.has(file)) {
    animPackClipCache.set(file, gltfLoader.loadAsync(`models/${file}?v=${CHAR_ASSET_VERSION}`).then((g) => g.animations).catch(() => []));
  }
  return animPackClipCache.get(file);
}

let animLibExtraPromise = null; // 추가 동작 묶음(rise2~5) — 춤추기·친구와 놀 때처럼 필요할 때만 받는다
function loadAnimLibraryExtra() {
  if (!animLibExtraPromise) {
    animLibExtraPromise = Promise.all(ANIM_LIB_EXTRAS.map(loadAnimPackClips)).then((lists) => {
      // 묶음끼리 같은 이름(Walking·Running·Idle_02 등)이 겹치면 앞 묶음 것을 쓴다
      const seen = new Set();
      const out = [];
      lists.flat().forEach((c) => { if (!seen.has(c.name)) { seen.add(c.name); out.push(c); } });
      return out;
    });
  }
  return animLibExtraPromise;
}

// 동작은 캐릭터 동작 묶음(char_roy_rise1.glb)을 빌려 쓴다 — 모두 같은 믹사모 뼈대라서 된다.
function loadEventCharacter(file, { extra = false } = {}) {
  return Promise.all([
    loadAnimLibrary(),
    extra ? loadAnimLibraryExtra() : Promise.resolve([]),
    gltfLoader.loadAsync(`models/${file}?v=${CHAR_ASSET_VERSION}`),
  ]).then(([libClips, extraClips, gltf]) => {
    const root = gltf.scene;
    root.visible = false;
    root.traverse((o) => { if (o.isMesh) o.castShadow = true; });
    scene.add(root);
    const mixer = new THREE.AnimationMixer(root);
    const actions = {};
    registerClips(mixer, actions, [...libClips, ...extraClips]);
    return { root, mixer, actions, playing: null, file };
  }).catch((err) => {
    console.warn("[이벤트 캐릭터] 모델을 못 불러왔어요", file, err);
    return null;
  });
}

function buildEventCharacters() {
  if (eventCharsLoading) return;
  eventCharsLoading = true;
  loadEventCharacter(JAEI_MODEL).then((c) => {
    if (!c) return;
    c.root.scale.setScalar(CHAR_SCALE * JAEI_SCALE_MULT);
    c.root.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(c.root);
    c.height = Math.max(0.2, bb.max.y - bb.min.y);
    c.state = "idle";
    jaei = c;
  });
  // 카리나는 기본 걷기(Walking)와 모델 워킹(Flirty_Strut, 묶음 3)을 섞어 걷는다 — 추가 묶음까지 함께 건다
  loadEventCharacter(KARINA_MODEL, { extra: true }).then((c) => {
    if (!c) return;
    c.root.scale.setScalar(CHAR_SCALE);
    c.greetCd = 0;
    c.gait = "Walking";
    c.gaitT = 0;
    karina = c;
    spawnKarina();
  });
}

function ensureJaeiMom() {
  if (jaeiMom || jaeiMomLoading) return;
  jaeiMomLoading = true;
  loadEventCharacter(JAEI_MOM_MODEL).then((c) => {
    jaeiMomLoading = false;
    if (!c) return;
    c.root.scale.setScalar(CHAR_SCALE);
    jaeiMom = c;
  });
}

// 머리 위에 띄우는 이모지 말풍선(😢 등) — 거리에 따라 작아지는 보통 스프라이트
function makeEmojiBubble(emoji) {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 96;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "rgba(255,255,255,0.92)";
  ctx.beginPath();
  ctx.arc(48, 44, 40, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.moveTo(40, 80); ctx.lineTo(48, 94); ctx.lineTo(56, 80);
  ctx.fill();
  ctx.font = "52px sans-serif";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(emoji, 48, 47);
  const tex = new THREE.CanvasTexture(canvas);
  tex.minFilter = THREE.LinearFilter;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false, transparent: true }));
  sprite.scale.set(0.16, 0.16, 1);
  sprite.renderOrder = 998;
  sprite.visible = false;
  scene.add(sprite);
  return sprite;
}

// 동작을 부드럽게 바꿔 준다(같은 동작을 다시 걸면 아무 일도 안 한다)
function playEventCharClip(c, name, { loop = true, fade = 0.22 } = {}) {
  if (!c || c.playing === name) return;
  const next = c.actions[name];
  if (!next) return;
  const prev = c.playing ? c.actions[c.playing] : null;
  // 이전 전환 중 남았을 수 있는 제3의 액션은 정리해 서로 싸우며 떨리지 않게 한다
  for (const act of Object.values(c.actions)) {
    if (act !== next && act !== prev && act.isRunning()) act.stop();
  }
  next.enabled = true;
  next.timeScale = 1;
  next.reset().setEffectiveWeight(1).setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, loop ? Infinity : 1);
  next.clampWhenFinished = !loop;
  next.play();
  if (prev && prev !== next) {
    next.crossFadeFrom(prev, fade, false);
  }
  c.playing = name;
}

// 보도(pedPaths) 위에서 로이와 적당히 떨어진 자리를 찾는다
function findSidewalkSpot(minD, maxD, tries = 60) {
  if (!character || !pedPaths.length) return null;
  const cp = character.position;
  for (let i = 0; i < tries; i++) {
    const path = pedPaths[Math.floor(Math.random() * pedPaths.length)];
    if (!path?.len) continue;
    const along = Math.random() * path.len;
    const q = pathPose(path, along, 0); // 보도 높이(y)까지 같이 — 지형 높이만 보면 옹벽 아래로 꺼질 수 있다
    const d = Math.hypot(q.x - cp.x, q.z - cp.z);
    if (d < minD || d > maxD) continue;
    return { x: q.x, z: q.z, y: q.y, path, d: along };
  }
  return null;
}

// 재이 집 — 실제 3D 모델이 있는 아파트(PLACES의 model) 중 우리집이 아니고 이름이 "○○아파트 ○○○동"
// 꼴인 곳에서 고른다(대사에서 "○○아파트 ○○○동"이라고 말할 수 있게).
function jaeiHomeCandidates() {
  return PLACES.filter((p) => p.type === "아파트" && !p.home && p.model && typeof p.name === "string" && /^\S.*\s\d+동$/.test(p.name));
}
function splitAptName(name) {
  const m = /^(.*\S)\s+(\d+동)$/.exec(name || "");
  return m ? { apt: m[1], dong: m[2] } : { apt: name || "", dong: "" };
}
function pickJaeiHome(fromX, fromZ) {
  const apts = jaeiHomeCandidates();
  const ok = apts.filter((p) => {
    const raw = Math.hypot(p.x * WORLD_SCALE - fromX, p.z * WORLD_SCALE - fromZ) / WORLD_SCALE;
    return raw >= JAEI_HOME_MIN_RAW && raw <= JAEI_HOME_MAX_RAW;
  });
  const pool = ok.length ? ok : apts;
  return pool.length ? pool[Math.floor(Math.random() * pool.length)] : null;
}

// 따라오는 캐릭터의 발 높이 — 로이와 높이가 크게 다르면(옹벽·단차 경계) 로이 높이에 맞춘다
function companionY(x, z) {
  const ref = character ? character.position.y : null;
  const y = groundHeightAt(x, z, ref);
  return ref != null && Math.abs(y - ref) > 0.25 ? ref : y;
}

function placeJaeiAt(x, z, home, y = null) {
  jaei.home = home;
  jaei.root.position.set(x, y ?? companionY(x, z), z);
  jaei.root.visible = true;
  jaei.state = "waiting";
  jaei.lookPhase = Math.random() * 6;
  jaei.cryClip = 0;
  playEventCharClip(jaei, "Idle_02");
}

function spawnJaei() {
  if (!jaei || jaei.state !== "idle") return false;
  const spot = findSidewalkSpot(JAEI_SPAWN_MIN, JAEI_SPAWN_MAX);
  if (!spot) return false;
  const home = pickJaeiHome(spot.x, spot.z);
  if (!home) return false;
  placeJaeiAt(spot.x, spot.z, home, spot.y ?? null);
  return true;
}

// 재이와 마주쳤을 때 — 대화와 선택("집에 데려다준다 / 그냥 두고 간다")은 main.js가 띄운다
function startJaeiTalk() {
  if (!jaei || jaei.state !== "waiting") return;
  jaei.state = "talking";
  faceEachOther(character, jaei.root);
  playEventCharClip(jaei, "Idle_02");
  const { apt, dong } = splitAptName(jaei.home.name);
  ensureJaeiMom(); // 데려다줄 수도 있으니 미리 받아 둔다
  const talk = window.runJaeiMeet3D ? window.runJaeiMeet3D({ apt, dong, homeName: jaei.home.name }) : Promise.resolve("leave");
  Promise.resolve(talk).catch(() => "leave").then((choice) => {
    if (!jaei || jaei.state !== "talking") return;
    if (choice === "busy") { jaei.state = "waiting"; return; } // 다른 창이 떠 있었다 — 다시 다가오면 말을 건다
    if (choice === "escort") {
      jaei.state = "following";
      jaei.follow = null;
      showBottomToast(`🧒 재이가 따라와요 — ${jaei.home.name}까지 데려다주자!`, 3200);
    } else {
      jaei.state = "left"; // 그 자리에서 계속 운다 — 멀어지면 치우고 오늘은 다시 안 나온다
      jaeiSkipDay = window.getAdventureStatContext?.()?.day ?? null;
    }
    updateHud();
    updateGoalHud();
  });
}

function faceEachOther(a, b) {
  if (!a || !b) return;
  const dx = b.position.x - a.position.x, dz = b.position.z - a.position.z;
  if (Math.hypot(dx, dz) < 1e-4) return;
  a.rotation.y = Math.atan2(dx, dz);
  b.rotation.y = Math.atan2(-dx, -dz);
}

// 집에 도착 — 재이 엄마가 나와서 고마워하고(대사·보상·차 태워 주기는 main.js), 끝나면 둘 다 들어간다
function arriveJaeiHome() {
  jaei.state = "arrived";
  const cp = character.position;
  if (jaeiMom) {
    // 로이 앞쪽 1.3m쯤, 재이 옆에 세운다
    const fx = Math.sin(character.rotation.y), fz = Math.cos(character.rotation.y);
    const mx = cp.x + fx * 1.3 + fz * 0.35, mz = cp.z + fz * 1.3 - fx * 0.35;
    jaeiMom.root.position.set(mx, companionY(mx, mz), mz);
    jaeiMom.root.visible = true;
    faceEachOther(character, jaeiMom.root);
    playEventCharClip(jaeiMom, "Big_Wave_Hello");
    const jx = cp.x + fx * 1.1 - fz * 0.35, jz = cp.z + fz * 1.1 + fx * 0.35;
    jaei.root.position.set(jx, companionY(jx, jz), jz);
    jaei.root.rotation.y = jaeiMom.root.rotation.y;
    playEventCharClip(jaei, "Idle_02");
  }
  updateHud();
  updateGoalHud();
  const { apt, dong } = splitAptName(jaei.home.name);
  const done = window.runJaeiArrival3D ? window.runJaeiArrival3D({ apt, dong, homeName: jaei.home.name }) : Promise.resolve();
  Promise.resolve(done).catch(() => {}).finally(() => endJaeiScene());
}

// 재이·재이 엄마를 치운다(main.js가 차를 부르기 전에도 부른다 — 여러 번 불러도 괜찮다)
function endJaeiScene() {
  if (jaei && (jaei.state === "arrived" || jaei.state === "following")) {
    jaei.state = "done";
    jaei.follow = null;
    jaei.root.visible = false;
  }
  if (jaeiMom) jaeiMom.root.visible = false;
  if (jaeiCry) jaeiCry.visible = false;
  updateHud();
  updateGoalHud();
}
window.endJaeiScene3D = endJaeiScene;

function updateLostChild(dt) {
  if (!jaei || !character) return;
  jaei.mixer.update(dt);
  if (jaeiMom?.root.visible) jaeiMom.mixer.update(dt);
  if (!jaeiCry) jaeiCry = makeEmojiBubble("😢");
  const crying = jaei.root.visible && (jaei.state === "waiting" || jaei.state === "talking" || jaei.state === "left");
  jaeiCry.visible = crying;
  if (crying) {
    const p = jaei.root.position;
    // 말풍선은 지형 셰이더를 안 타서(이름표와 같다) 구역 단차(terrainAt)만큼 직접 올린다
    jaeiCry.position.set(p.x, p.y + terrainAt(p.x, p.z) + jaei.height + 0.1 + Math.sin(performance.now() / 260) * 0.015, p.z);
  }
  // 심부름·비행 점검 중에는 끼어들지 않는다
  if (currentErrand || flyMode) return;

  // 데려다줬으면 main.js가 정한 날(5일 뒤)까지 쉰다
  if (jaei.state === "done") {
    if (window.canMeetJaei3D?.() !== false) jaei.state = "idle";
    return;
  }

  if (jaei.state === "idle") {
    jaeiSpawnTimer += dt;
    if (jaeiSpawnTimer < JAEI_SPAWN_CHECK_SEC) return;
    jaeiSpawnTimer = 0;
    const day = window.getAdventureStatContext?.()?.day ?? null;
    if (day != null && day === jaeiSkipDay) return;
    if (window.canMeetJaei3D && !window.canMeetJaei3D()) return;
    if (busFlowState?.phase === "riding" || streetFriend) return;
    if (Math.random() < JAEI_SPAWN_CHANCE) spawnJaei();
    return;
  }

  const cp = character.position;
  const dRoy = Math.hypot(cp.x - jaei.root.position.x, cp.z - jaei.root.position.z);
  if (jaei.state === "waiting" || jaei.state === "left") {
    // 너무 멀어졌으면 치운다(맵 반대편에 영구히 서 있지 않게). 두고 간 날은 다시 안 나온다.
    if (dRoy > PED_DESPAWN) {
      jaei.root.visible = false;
      jaei.state = "idle";
      return;
    }
    // 두리번거리며 운다 — 천천히 좌우를 살피다가 가끔 "도와줘요" 손짓을 한다
    jaei.lookPhase += dt;
    jaei.root.rotation.y = Math.sin(jaei.lookPhase * 0.8) * 1.1;
    jaei.cryClip += dt;
    playEventCharClip(jaei, jaei.cryClip % 9 < 3 ? "Wave_for_Help_1" : "Idle_02");
    if (jaei.state === "left") {
      if (dRoy > JAEI_LEAVE_RESET) jaei.leftFar = true;
      return;
    }
    if (dRoy < JAEI_TALK_RADIUS && !is3DWorldPaused() && busFlowState?.phase !== "riding") startJaeiTalk();
    return;
  }
  if (jaei.state !== "following") return;

  // 로이가 움직일 때는 뒤쪽(JAEI_FOLLOW_GAP)을 부드럽게 따라오고, 멈춰 서서 방향만 돌릴 때는
  // 현재 서 있는 방향을 유지해 제자리에서 빙글빙글 떨며 쫓아다니지 않게 한다
  const rotY = character.rotation.y;
  let tx, tz;
  if (characterMoving || dRoy > JAEI_FOLLOW_GAP + 0.55) {
    tx = cp.x - Math.sin(rotY) * JAEI_FOLLOW_GAP;
    tz = cp.z - Math.cos(rotY) * JAEI_FOLLOW_GAP;
  } else {
    const ox = jaei.root.position.x - cp.x, oz = jaei.root.position.z - cp.z;
    const ol = Math.hypot(ox, oz);
    if (ol > 0.25) {
      tx = cp.x + (ox / ol) * JAEI_FOLLOW_GAP;
      tz = cp.z + (oz / ol) * JAEI_FOLLOW_GAP;
    } else {
      tx = cp.x - Math.sin(rotY) * JAEI_FOLLOW_GAP;
      tz = cp.z - Math.cos(rotY) * JAEI_FOLLOW_GAP;
    }
  }
  followTarget(jaei, tx, tz, rotY, dt);

  // 도착 판정 — 집 아파트 가까이 가면 재이 엄마가 나온다(엄마 모델이 아직 덜 받아졌으면 조금 기다린다)
  const hx = jaei.home.x * WORLD_SCALE;
  const hz = jaei.home.z * WORLD_SCALE;
  if (Math.hypot(cp.x - hx, cp.z - hz) < JAEI_ARRIVE_RADIUS_RAW * WORLD_SCALE && (jaeiMom || !jaeiMomLoading) && !is3DWorldPaused()) {
    arriveJaeiHome();
    return;
  }
  // updateHud는 매 프레임 돌지 않으니 거리가 멈춰 보이지 않게 0.5초마다 직접 갱신한다
  jaei.hudTimer = (jaei.hudTimer ?? 0) + dt;
  if (jaei.hudTimer >= 0.5) { jaei.hudTimer = 0; updateHud(); }
}

// 따라오는 캐릭터(재이·친구) 부드러운 추적 — 로이 이동 속도를 피드포워드(feed-forward)로 맞춰
// 매 프레임 따라잡았다 멈췄다(Idle↔Walking 반복) 하며 떨리는 현상 없이 자연스럽게 나란히/뒤따라 걷는다
// idleClip: 멈춰 섰을 때 Idle_02 대신 재생할 동작(🎬에서 고른 동작). 이게 없으면 평소처럼 Idle_02.
// — 이 자리를 호출부에서 다시 덮어쓰면 매 프레임 clip이 번갈아 바뀌면서 재생 시간이 0으로 되돌아가
//   "첫 포즈에서 멈춘 것처럼" 보인다. 그래서 멈췄을 때 무엇을 재생할지는 여기 한 곳에서만 정한다.
function followTarget(c, tx, tz, faceY, dt, maxSpeed = RUN_SPEED * 1.15, idleClip = null) {
  if (!c || !character) return;
  const safeDt = Math.max(1e-4, Math.min(0.05, dt));
  const cp = character.position;
  const pos = c.root.position;

  if (!c.follow) {
    c.follow = {
      vx: 0, vz: 0,
      royVx: 0, royVz: 0,
      prevRoyX: cp.x, prevRoyZ: cp.z,
      targetX: tx, targetZ: tz,
      moving: false, running: false,
      idleHold: 0,
    };
  }
  const f = c.follow;

  // 너무 뒤처지면(벽·순간이동·버스 하차 등) 바로 따라붙고 속도를 초기화한다
  const rawDist = Math.hypot(tx - pos.x, tz - pos.z);
  if (rawDist > 6.5) {
    pos.set(tx, companionY(tx, tz), tz);
    c.root.rotation.y = faceY;
    f.vx = f.vz = f.royVx = f.royVz = 0;
    f.prevRoyX = cp.x; f.prevRoyZ = cp.z;
    f.targetX = tx; f.targetZ = tz;
    f.moving = false; f.running = false; f.idleHold = 0;
    playEventCharClip(c, "Idle_02");
    return;
  }

  // 1) 로이의 실제 프레임 이동 속도 추정 (급격한 튐 방지 클램프 + 지수 평활)
  let rawRoyVx = (cp.x - f.prevRoyX) / safeDt;
  let rawRoyVz = (cp.z - f.prevRoyZ) / safeDt;
  const rawRoySpd = Math.hypot(rawRoyVx, rawRoyVz);
  const royCap = RUN_SPEED * 1.35 * royMoveBonus.run;
  if (rawRoySpd > royCap) {
    rawRoyVx = (rawRoyVx / rawRoySpd) * royCap;
    rawRoyVz = (rawRoyVz / rawRoySpd) * royCap;
  }
  const royAlpha = 1 - Math.exp(-14 * safeDt);
  f.royVx += (rawRoyVx - f.royVx) * royAlpha;
  f.royVz += (rawRoyVz - f.royVz) * royAlpha;
  f.prevRoyX = cp.x;
  f.prevRoyZ = cp.z;

  // 2) 목표 자리 부드럽게 보간 (조이스틱 미세 흔들림에 목표점이 휙휙 튀지 않게)
  const tgtAlpha = 1 - Math.exp(-9 * safeDt);
  f.targetX += (tx - f.targetX) * tgtAlpha;
  f.targetZ += (tz - f.targetZ) * tgtAlpha;

  const dx = f.targetX - pos.x;
  const dz = f.targetZ - pos.z;
  const dist = Math.hypot(dx, dz);
  const roySpd = Math.hypot(f.royVx, f.royVz);

  // 3) 피드포워드 + 스프링 비례 속도: 로이가 걷는 동안 정확히 같은 속도로 끊김 없이 동행
  let desVx = f.royVx + dx * 4.6;
  let desVz = f.royVz + dz * 4.6;
  if (!characterMoving && roySpd < 0.15 && dist < 0.08) {
    desVx = 0;
    desVz = 0;
  }
  const desSpd = Math.hypot(desVx, desVz);
  if (desSpd > maxSpeed) {
    desVx = (desVx / desSpd) * maxSpeed;
    desVz = (desVz / desSpd) * maxSpeed;
  }
  const velAlpha = 1 - Math.exp(-11 * safeDt);
  f.vx += (desVx - f.vx) * velAlpha;
  f.vz += (desVz - f.vz) * velAlpha;

  const spdNow = Math.hypot(f.vx, f.vz);
  const nx = pos.x + f.vx * safeDt;
  const nz = pos.z + f.vz * safeDt;
  // 높이도 로이와 동일하게 부드럽게 따라가 턱/연석에서 위아래로 튀지 않게 한다
  const targetY = companionY(nx, nz);
  const dy = (targetY - pos.y) * Math.min(1, safeDt * 14);
  const maxYStep = GROUND_FOLLOW_MAX_RATE * safeDt;
  pos.set(nx, pos.y + Math.max(-maxYStep, Math.min(maxYStep, dy)), nz);

  // 4) 시선(회전) 부드러운 최단각 보간 — 순간 꺾임·좌우 떨림 완전 제거
  const targetYaw = spdNow > 0.35 ? Math.atan2(f.vx, f.vz) : faceY;
  let dYaw = targetYaw - c.root.rotation.y;
  while (dYaw > Math.PI) dYaw -= Math.PI * 2;
  while (dYaw < -Math.PI) dYaw += Math.PI * 2;
  c.root.rotation.y += dYaw * (1 - Math.exp(-10 * safeDt));

  // 5) 히스테리시스(여유 구간) 기반 동작 전환 + 실제 이동 속도에 맞춘 발걸음 속도(timeScale)
  if (!f.moving) {
    if (spdNow > 0.48 || (characterMoving && dist > 0.18)) {
      f.moving = true;
      f.idleHold = 0;
    }
  } else {
    if (!characterMoving && spdNow < 0.24 && dist < 0.16) {
      f.idleHold += safeDt;
      if (f.idleHold > 0.12) {
        f.moving = false;
        f.running = false;
        f.idleHold = 0;
      }
    } else {
      f.idleHold = 0;
    }
  }

  if (!f.moving) {
    const still = idleClip && c.actions[idleClip] ? idleClip : "Idle_02";
    playEventCharClip(c, still);
    if (c.actions[still]) c.actions[still].timeScale = 1;
  } else {
    const royRunning = characterMoving && moveMode === "run";
    if (!f.running && (spdNow > WALK_SPEED * 1.42 || (royRunning && spdNow > WALK_SPEED * 1.1))) {
      f.running = true;
    } else if (f.running && spdNow < WALK_SPEED * 1.15 && !royRunning) {
      f.running = false;
    }
    const clip = f.running ? "Running" : "Walking";
    playEventCharClip(c, clip);
    const act = c.actions[clip];
    if (act) {
      const refSpd = f.running ? RUN_SPEED : WALK_SPEED;
      act.timeScale = Math.max(0.72, Math.min(1.32, spdNow / refSpd));
    }
  }
}

// 지금 거리 이벤트가 정한 목적지(재이 집·친구와 놀 곳) — 있으면 "다음 일정" 대신 이걸 보여 준다
function eventGoalOverride() {
  if (fallenFriend?.state === "escort" && fallenFriend.home) {
    return { label: `🤝 ${fallenFriend.name}를 ${fallenFriend.home.name}까지 부축하기`, x: fallenFriend.home.x * WORLD_SCALE, z: fallenFriend.home.z * WORLD_SCALE };
  }
  if (jaei?.state === "following" && jaei.home) {
    return { label: `🧒 재이를 ${jaei.home.name}까지 데려다주기`, x: jaei.home.x * WORLD_SCALE, z: jaei.home.z * WORLD_SCALE };
  }
  if (streetFriend?.state === "toPark" && streetFriend.park) {
    return { label: `🧒 ${streetFriend.name}랑 ${streetFriend.park.name}에 놀러 가기`, x: streetFriend.park.x * WORLD_SCALE, z: streetFriend.park.z * WORLD_SCALE };
  }
  return null;
}

// HUD 윗줄 — 재이를 데려가는 중이거나 친구랑 놀러 가는 중이면 남은 거리를 보여 준다(updateHud가 쓴다)
function lostChildHudText() {
  const g = eventGoalOverride();
  if (!g || !character) return null;
  const dx = g.x - character.position.x;
  const dz = g.z - character.position.z;
  const rawM = Math.round(Math.hypot(dx, dz) / WORLD_SCALE);
  return `${g.label} · ${rawM}m ${compassArrowFor(dx, dz)}`;
}

// ════════════════════════════════════════════════════════════════════════════
// ── 길에서 친구 만나기 — 행인 중 어린이 모델(gf·bf)과 같은 자리에서 마주치면 무작위로 발생 ──
// 대사·선택·능력치·1시간 놀기는 main.js(runStreetFriendMeet3D·runStreetFriendHangout3D)에 있다.
// 여기서는 마주침 판정, 친구가 같이 뛰어가기, 공원 도착, 함께 춤추기만 한다.
// ════════════════════════════════════════════════════════════════════════════
const STREET_FRIEND_RADIUS = 0.55; // 이 거리 안에서 마주치면(거의 같은 자리) 친구인지 굴려 본다
const STREET_FRIEND_CHANCE = 0.35; // 마주친 어린이 행인이 친구일 확률
const STREET_FRIEND_REROLL_SEC = 60; // 같은 행인은 이만큼 지나야 다시 굴린다
const STREET_FRIEND_COOLDOWN_SEC = 150; // 친구 이벤트가 끝난 뒤 이만큼은 새로 안 생긴다
const STREET_FRIEND_PARK_PICK = 3; // 가까운 공원 이만큼 중 하나로 놀러 간다
const STREET_FRIEND_ARRIVE_RAW = 45; // 공원 중심에서 raw 이 거리 안이면 도착
const STREET_FRIEND_SIDE = 0.55; // 같이 뛸 때 로이 옆 이만큼 떨어져서

// ══ 넘어져 누워 있는 친구 돕기 ════════════════════════════════════════════════
// gf·bf 행인이 가끔 길에 누워 있고(배가 아파서), 다가가면 이벤트가 시작된다.
// 부축하기로 하면 둘이 바짝 붙어 절뚝절뚝 아주 천천히 친구 집까지 간다.
// 대화·보상은 main.js의 runFallenFriendMeet3D / runFallenFriendRest3D / runFallenFriendArrive3D.
const FALLEN_POSES = ["SideLying_Reach_Help", "Prone_Reach_Help"]; // 누워 있는 자세(묶음4)
// 말을 거는 거리 — 예전엔 1.5(실제 10m)라 한참 떨어져 있어도, 벽 너머 건물 안에서도 걸렸다.
// 이제 "완전 옆에 딱 붙었을 때"만 — 실제 2m 안쪽이고 사이에 벽이 없어야 한다.
const FALLEN_TALK_RADIUS = 0.3;
const FALLEN_FOLLOW_GAP = 0.24; // 부축 — 몸 반 너비만큼 더 붙였다(사장님 요청, 예전 0.3)
const FALLEN_LIMP_AWAY_SEC = 6; // 로이가 포기하면 이만큼 절뚝이며 걸어가다 사라진다
const FALLEN_LIMP_AWAY_SPEED = 0.55;
const FALLEN_ESCORT_SPEED = 0.35; // 부축 중 로이 걸음 배속(걷기 속도의 35%)
const FALLEN_ARRIVE_RADIUS_RAW = 40; // 집 앞 raw 이 거리면 도착
const FALLEN_REST_IDLE_SEC = 5; // 이만큼 안 움직이면 둘이 주저앉는다
const FALLEN_CHANCE = 0.18; // 가까운 gf·bf 행인을 볼 때마다 굴리는 확률
const FALLEN_REROLL_SEC = 25;
const FALLEN_COOLDOWN_SEC = 90; // 한 번 끝나면 이만큼 쉬었다 다시 나온다
const FALLEN_SPAWN_MIN = 6; // 로이에게서 이만큼은 떨어져 있어야 "발견"하는 맛이 난다

let fallenFriend = null; // { state, char, file, name, home, idleSec, hudTimer, pose }
let fallenFriendCd = 0;

// 두 지점 사이에 벽(건물·담·울타리)이 있는지 — 몇 군데 찍어 본다.
// 로이가 건물 안에 있거나 담 너머에 있을 때 밖에 누워 있는 친구가 인식되던 것을 막는다.
function sightBlocked(ax, az, bx, bz) {
  const dist = Math.hypot(bx - ax, bz - az);
  const steps = Math.max(2, Math.ceil(dist / (0.3 * WORLD_SCALE)));
  for (let i = 1; i < steps; i++) {
    const t = i / steps;
    if (walkBlockedAt(ax + (bx - ax) * t, az + (bz - az) * t)) return true;
  }
  if (FENCE_COLLIDERS.length && fenceHitMoving(ax, az, bx, bz)) return true;
  return false;
}

function fallenFriendHudText() {
  if (!fallenFriend || fallenFriend.state !== "escort" || !character) return null;
  const hx = fallenFriend.home.x * WORLD_SCALE, hz = fallenFriend.home.z * WORLD_SCALE;
  const dx = hx - character.position.x, dz = hz - character.position.z;
  const rawM = Math.round(Math.hypot(dx, dz) / WORLD_SCALE);
  return `🤝 ${fallenFriend.name}를 ${fallenFriend.home.name}까지 부축하기 · ${rawM}m ${compassArrowFor(dx, dz)}`;
}

// 누워 있는 친구로 만들 행인을 고른다(재이·친구 이벤트와 겹치지 않게)
function tryStartFallenFriend(dt) {
  fallenFriendCd = Math.max(0, fallenFriendCd - dt);
  if (fallenFriendCd > 0 || currentErrand || flyMode || is3DWorldPaused() || busFlowState?.phase === "riding") return;
  if (streetFriend) return;
  if (jaei && jaei.state !== "idle" && jaei.state !== "done" && jaei.state !== "left") return;
  const cp = character.position;
  const now = performance.now() / 1000;
  for (const slot of pedModelPool) {
    const ped = slot.ped;
    if (!ped?.active || !friendGenderOfFile(slot.file)) continue;
    if (ped.state === "crossRoad" || ped.state === "boardBus" || ped.state === "alightBus" || ped.talking) continue;
    const d = Math.hypot(ped.x - cp.x, ped.z - cp.z);
    if (d < FALLEN_SPAWN_MIN || d > PED_MODEL_RANGE) continue;
    if (ped.fallenRollAt && now - ped.fallenRollAt < FALLEN_REROLL_SEC) continue;
    ped.fallenRollAt = now;
    if (Math.random() >= FALLEN_CHANCE) continue;
    layDownFallenFriend(slot, ped);
    return;
  }
}

function layDownFallenFriend(slot, ped) {
  const home = pickJaeiHome(ped.x, ped.z); // 아파트 중 하나 — 재이 이벤트와 같은 규칙
  if (!home) return;
  const pose = FALLEN_POSES[Math.floor(Math.random() * FALLEN_POSES.length)];
  fallenFriend = { state: "loading", char: null, file: slot.file, name: "친구", home, idleSec: 0, pose };
  getStreetFriendChar(slot.file).then((c) => {
    if (!fallenFriend || fallenFriend.state !== "loading" || !c) { fallenFriend = null; return; }
    ped.active = false; // 걸어다니던 행인은 치우고 그 자리에 눕힌다
    // 로이와 멀리 떨어진 자리라 companionY(로이 높이 기준)를 쓰면 경사진 곳에서 공중에 뜬다 — 그 자리 땅 높이로
    const pedY = Number.isFinite(ped.y) ? ped.y : null;
    c.root.position.set(ped.x, groundHeightAt(ped.x, ped.z, pedY ?? getTerrainY(ped.x, ped.z)), ped.z);
    c.root.rotation.y = Math.random() * Math.PI * 2;
    c.root.scale.setScalar(ped.kid ? CHAR_SCALE * KID_SCALE : CHAR_SCALE);
    c.root.visible = true;
    c.playing = null;
    c.follow = null;
    playEventCharClip(c, fallenFriend.pose);
    fallenFriend.char = c;
    fallenFriend.state = "lying";
  }).catch(() => { fallenFriend = null; });
}

function endFallenFriend(hideChar = true) {
  if (!fallenFriend) return;
  if (hideChar && fallenFriend.char) fallenFriend.char.root.visible = false;
  fallenFriend = null;
  fallenFriendCd = FALLEN_COOLDOWN_SEC;
  syncRunLockState(); // 다시 뛰기·점프·춤추기 가능
  updateHud();
  updateGoalHud();
}

// 로이가 도중에 포기했을 때 — 친구가 혼자 절뚝이며 다른 쪽으로 걸어가다 사라진다
function limpAwayFallenFriend() {
  const f = fallenFriend;
  if (!f?.char) { endFallenFriend(); return; }
  const cp = character.position;
  const c = f.char;
  // 로이가 보는 쪽이 아니라 옆/뒤쪽으로 비껴 간다
  const away = Math.atan2(c.root.position.x - cp.x, c.root.position.z - cp.z) + (Math.random() < 0.5 ? 0.9 : -0.9);
  f.state = "limpAway";
  f.awaySec = 0;
  f.awayDir = away;
  c.root.rotation.y = away;
  playEventCharClip(c, "Limping_Walk_inplace");
  updateHud();
  updateGoalHud();
}

function updateFallenFriend(dt) {
  if (!character) return;
  if (fallenFriend?.char) fallenFriend.char.mixer.update(dt);
  if (!fallenFriend) { tryStartFallenFriend(dt); return; }
  const f = fallenFriend;
  if (f.state === "loading") return;
  const cp = character.position;
  const c = f.char;

  if (f.state === "lying") {
    playEventCharClip(c, f.pose);
    if (Math.hypot(cp.x - c.root.position.x, cp.z - c.root.position.z) > FALLEN_TALK_RADIUS) return;
    // 사이에 벽이 있으면(로이가 건물 안이거나 담 너머면) 못 본 것으로 친다
    if (sightBlocked(cp.x, cp.z, c.root.position.x, c.root.position.z)) return;
    f.state = "talking";
    character.rotation.y = Math.atan2(c.root.position.x - cp.x, c.root.position.z - cp.z);
    const gender = friendGenderOfFile(f.file);
    const talk = window.runFallenFriendMeet3D
      ? window.runFallenFriendMeet3D({ gender, homeName: f.home.name })
      : Promise.resolve(null);
    Promise.resolve(talk).catch(() => null).then((res) => {
      if (!fallenFriend || fallenFriend.state !== "talking") return;
      if (!res || res.choice !== "help") { endFallenFriend(); return; }
      f.name = res.name || f.name;
      f.state = "escort";
      f.idleSec = 0;
      // 로이도 절뚝 걷기·바닥에 앉기를 쓸 수 있어야 한다(추가 동작 묶음)
      loadAnimLibraryExtra().then((clips) => { if (mixer) registerClips(mixer, actions, clips); });
      showBottomToast(`🤝 ${f.name}를 ${f.home.name}까지 천천히 데려다주자`, 3200);
      syncRunLockState(true); // 부축 중엔 뛰기 잠금(점프·춤추기도 막힌다)
      updateHud();
      updateGoalHud();
    });
    return;
  }

  if (f.state === "limpAway") {
    // 포기한 뒤 — 친구가 혼자 절뚝이며 멀어지다 사라진다
    f.awaySec += dt;
    const step = FALLEN_LIMP_AWAY_SPEED * dt;
    const nx = c.root.position.x + Math.sin(f.awayDir) * step;
    const nz = c.root.position.z + Math.cos(f.awayDir) * step;
    c.root.position.set(nx, companionY(nx, nz), nz);
    playEventCharClip(c, "Limping_Walk_inplace");
    if (f.awaySec >= FALLEN_LIMP_AWAY_SEC) endFallenFriend();
    return;
  }

  if (f.state === "escort") {
    // 손잡은 것처럼 로이 바로 옆에 붙어서 같이 절뚝절뚝 걷는다
    const rotY = character.rotation.y;
    const rightX = Math.cos(rotY), rightZ = -Math.sin(rotY);
    const tx = cp.x + rightX * FALLEN_FOLLOW_GAP;
    const tz = cp.z + rightZ * FALLEN_FOLLOW_GAP;
    const dx = tx - c.root.position.x, dz = tz - c.root.position.z;
    const dist = Math.hypot(dx, dz);
    if (dist > 0.02) {
      const step = Math.min(dist, RUN_SPEED * dt); // 로이가 느리니 이 상한에는 안 걸린다
      const nx = c.root.position.x + (dx / dist) * step;
      const nz = c.root.position.z + (dz / dist) * step;
      c.root.position.set(nx, companionY(nx, nz), nz);
    }
    c.root.rotation.y = rotY; // 로이와 같은 쪽을 본다
    playEventCharClip(c, characterMoving ? "Limping_Walk_inplace" : "Idle_02");

    // 로이가 5초 넘게 멈춰 있으면 둘이 주저앉아 쉰다.
    // 대화창이 떠서 월드가 멈춰 있는 동안에는 세지 않는다 — 안 그러면 "계속 간다"를 고르자마자
    // 쌓여 있던 시간 때문에 쉬는 선택지가 곧바로 다시 떠 버린다.
    f.idleSec = characterMoving ? 0 : (is3DWorldPaused() ? f.idleSec : f.idleSec + dt);
    if (f.idleSec >= FALLEN_REST_IDLE_SEC) {
      f.state = "resting";
      playEventCharClip(c, "Sit_Cross_Legged_on_Floor");
      const rest = window.runFallenFriendRest3D ? window.runFallenFriendRest3D({ name: f.name }) : Promise.resolve("continue");
      Promise.resolve(rest).catch(() => "continue").then((r) => {
        if (!fallenFriend || fallenFriend.state !== "resting") return;
        if (r === "leave") { limpAwayFallenFriend(); return; } // 친구는 혼자 절뚝이며 간다
        fallenFriend.state = "escort";
        fallenFriend.idleSec = 0;
      });
      return;
    }

    const hx = f.home.x * WORLD_SCALE, hz = f.home.z * WORLD_SCALE;
    if (Math.hypot(cp.x - hx, cp.z - hz) < FALLEN_ARRIVE_RADIUS_RAW * WORLD_SCALE && !is3DWorldPaused()) {
      f.state = "arriving";
      playEventCharClip(c, "Idle_02");
      const done = window.runFallenFriendArrive3D
        ? window.runFallenFriendArrive3D({ name: f.name, homeName: f.home.name })
        : Promise.resolve("");
      Promise.resolve(done).catch(() => "").then(() => endFallenFriend());
      return;
    }
    f.hudTimer = (f.hudTimer ?? 0) + dt;
    if (f.hudTimer >= 0.5) { f.hudTimer = 0; updateHud(); }
    return;
  }
}

let streetFriend = null; // { state, name, friendId, park, ped, char, file }
let streetFriendCd = 0;
const streetFriendChars = {}; // 모델 파일별로 한 번만 불러 둔다

function friendGenderOfFile(file) {
  if (/^char_gf/.test(file || "")) return "f";
  if (/^char_bf/.test(file || "")) return "m";
  return null;
}

function nearestParks(x, z, n) {
  return PLACES.filter((p) => p.type === "공원")
    .map((p) => ({ p, d: Math.hypot(p.x * WORLD_SCALE - x, p.z * WORLD_SCALE - z) }))
    .sort((a, b) => a.d - b.d)
    .slice(0, n)
    .map((e) => e.p);
}

function updateStreetFriend(dt) {
  if (!character) return;
  if (streetFriend?.char) streetFriend.char.mixer.update(dt);
  if (parkDanceFriend && parkDanceFriend !== streetFriend?.char) parkDanceFriend.mixer.update(dt); // 공원에서 만난 친구(춤추는 동안)
  if (!streetFriend) {
    streetFriendCd = Math.max(0, streetFriendCd - dt);
    if (streetFriendCd > 0 || currentErrand || flyMode || is3DWorldPaused() || busFlowState?.phase === "riding") return;
    if (jaei && jaei.state !== "idle" && jaei.state !== "done" && jaei.state !== "left") return;
    const cp = character.position;
    const now = performance.now() / 1000;
    for (const slot of pedModelPool) {
      const ped = slot.ped;
      if (!ped?.active || !friendGenderOfFile(slot.file)) continue;
      if (ped.state === "crossRoad" || ped.state === "boardBus" || ped.state === "alightBus") continue;
      if (Math.hypot(ped.x - cp.x, ped.z - cp.z) > STREET_FRIEND_RADIUS) continue;
      if (ped.friendRollAt && now - ped.friendRollAt < STREET_FRIEND_REROLL_SEC) continue;
      ped.friendRollAt = now;
      if (Math.random() >= STREET_FRIEND_CHANCE) continue;
      if (window.canMeetStreetFriend3D && !window.canMeetStreetFriend3D()) continue;
      startStreetFriendTalk(slot);
      break;
    }
    return;
  }

  const f = streetFriend;
  const cp = character.position;
  if (f.state === "toPark" && f.char) {
    // 로이 옆에서 자연스럽게 나란히 걷거나 뛴다 — 로이가 제자리에서 몸만 돌릴 땐 빙글빙글 따라 돌지 않는다
    const rotY = character.rotation.y;
    const fx = Math.sin(rotY), fz = Math.cos(rotY);
    const rx = Math.cos(rotY), rz = -Math.sin(rotY);
    const dRoy = Math.hypot(f.char.root.position.x - cp.x, f.char.root.position.z - cp.z);
    let tx, tz;
    if (characterMoving || dRoy > STREET_FRIEND_SIDE + 0.55) {
      tx = cp.x + rx * STREET_FRIEND_SIDE - fx * 0.14;
      tz = cp.z + rz * STREET_FRIEND_SIDE - fz * 0.14;
    } else {
      const ox = f.char.root.position.x - cp.x, oz = f.char.root.position.z - cp.z;
      const ol = Math.hypot(ox, oz);
      if (ol > 0.25) {
        tx = cp.x + (ox / ol) * STREET_FRIEND_SIDE;
        tz = cp.z + (oz / ol) * STREET_FRIEND_SIDE;
      } else {
        tx = cp.x + rx * STREET_FRIEND_SIDE - fx * 0.14;
        tz = cp.z + rz * STREET_FRIEND_SIDE - fz * 0.14;
      }
    }
    followTarget(f.char, tx, tz, rotY, dt);
    const px = f.park.x * WORLD_SCALE, pz = f.park.z * WORLD_SCALE;
    if (Math.hypot(cp.x - px, cp.z - pz) < STREET_FRIEND_ARRIVE_RAW * WORLD_SCALE && !is3DWorldPaused()) {
      arriveStreetFriendPark();
      return;
    }
    f.hudTimer = (f.hudTimer ?? 0) + dt;
    if (f.hudTimer >= 0.5) { f.hudTimer = 0; updateHud(); }
  }
}

function startStreetFriendTalk(slot) {
  const ped = slot.ped;
  const cp = character.position;
  const parks = nearestParks(cp.x, cp.z, STREET_FRIEND_PARK_PICK);
  if (!parks.length) return;
  const park = parks[Math.floor(Math.random() * parks.length)];
  ped.talking = true; // 그 자리에 멈춰 서서 로이를 본다(updatePedestrians)
  character.rotation.y = Math.atan2(ped.x - cp.x, ped.z - cp.z);
  streetFriend = { state: "talking", park, ped, file: slot.file, name: "친구", friendId: null, char: null };
  const gender = friendGenderOfFile(slot.file);
  // 같이 가게 되면 바로 쓸 수 있게 친구 모델을 미리 받아 둔다(행인 칸 모델은 걷기 동작만 있어서 따로 띄운다)
  const charReady = getStreetFriendChar(slot.file);
  const talk = window.runStreetFriendMeet3D ? window.runStreetFriendMeet3D({ gender, parkName: park.name }) : Promise.resolve(null);
  Promise.resolve(talk).catch(() => null).then(async (res) => {
    const f = streetFriend;
    if (!f || f.state !== "talking") return;
    if (!res || res.choice !== "play") {
      ped.talking = false;
      endStreetFriend();
      return;
    }
    f.name = res.name || f.name;
    f.friendId = res.friendId ?? null;
    const c = await charReady;
    if (!c) { ped.talking = false; endStreetFriend(); return; }
    // 길 가던 행인을 친구 모델로 바꿔 세운다
    ped.talking = false;
    ped.active = false;
    c.root.position.set(ped.x, companionY(ped.x, ped.z), ped.z);
    c.root.rotation.y = Math.atan2(cp.x - ped.x, cp.z - ped.z);
    c.root.scale.setScalar(ped.kid ? CHAR_SCALE * KID_SCALE : CHAR_SCALE);
    c.root.visible = true;
    c.playing = null;
    c.follow = null;
    playEventCharClip(c, "Idle_02");
    f.char = c;
    f.state = "toPark";
    showBottomToast(`🚶 ${f.name}랑 ${park.name}까지 같이 가자!`, 3200);
    updateHud();
    updateGoalHud();
  });
}

function getStreetFriendChar(file) {
  if (!streetFriendChars[file]) streetFriendChars[file] = loadEventCharacter(file, { extra: true });
  return streetFriendChars[file];
}

function arriveStreetFriendPark() {
  const f = streetFriend;
  f.state = "playing";
  faceEachOther(character, f.char.root);
  updateHud();
  updateGoalHud();
  const done = window.runStreetFriendHangout3D
    ? window.runStreetFriendHangout3D({ friendId: f.friendId, name: f.name, parkName: f.park.name })
    : Promise.resolve();
  Promise.resolve(done).catch(() => {}).finally(() => {
    stopHangoutDance();
    endStreetFriend();
  });
}

function endStreetFriend() {
  const f = streetFriend;
  if (f?.char) {
    f.char.root.visible = false;
    f.char.mixer.stopAllAction();
    f.char.playing = null;
  }
  if (f?.ped) f.ped.talking = false;
  streetFriend = null;
  streetFriendCd = STREET_FRIEND_COOLDOWN_SEC;
  updateHud();
  updateGoalHud();
}

// ── 친구랑 놀 때 둘이 무작위로 춤춘다(main.js가 시간을 1시간 흘리는 동안) ──
let hangoutDancing = false;
function danceNamesIn(store) {
  return DANCE_POOL.filter((n) => store[n]);
}
let hangoutDanceChar = null; // 지금 로이와 같이 춤추는 친구(길에서 만난 친구 또는 공원 친구)
let parkDanceFriend = null; // 공원에서 만난 친구 — 춤추는 동안만 로이 옆에 세운다
function startHangoutDance(friendChar = null) {
  if (!character || !mixer) return Promise.resolve(false);
  return loadAnimLibraryExtra().then((extraClips) => {
    registerClips(mixer, actions, extraClips);
    danceLoaded = true;
    hangoutDancing = true;
    // 로이와 친구가 같은 춤을 같은 순간에 시작한다 — 로이 춤이 끝나면 둘 다 다음 춤(같은 것)으로 넘어간다.
    // 같은 클립이라 길이도 같아서 끝까지 박자가 맞는다.
    const c = friendChar || streetFriend?.char;
    hangoutDanceChar = c || null;
    const next = () => {
      if (!hangoutDancing) return;
      let pool = danceNamesIn(actions);
      if (c) pool = pool.filter((n) => c.actions[n]);
      if (!pool.length) return;
      const name = pool[Math.floor(Math.random() * pool.length)];
      dancing = true; // updateMovement가 대기 동작으로 덮어쓰지 않게
      currentAction = null; // 같은 춤이 연달아 골라져도 다시 처음부터 춘다
      playAction(name, { loop: false, onFinished: next });
      if (c?.root.visible) {
        c.playing = null;
        playEventCharClip(c, name, { loop: false });
      }
    };
    next();
    return true;
  });
}
function stopHangoutDance() {
  if (!hangoutDancing) return;
  hangoutDancing = false;
  dancing = false;
  playAction("Idle_02");
  const c = hangoutDanceChar || streetFriend?.char;
  hangoutDanceChar = null;
  if (c) {
    c.playing = null;
    playEventCharClip(c, "Idle_02");
  }
  if (parkDanceFriend) {
    parkDanceFriend.root.visible = false; // 공원 친구는 놀고 나면 사라진다
    parkDanceFriend = null;
  }
}

// 공원에서 친구를 만났을 때(main.js visitPark·meetFriendAtPark) — 친구(성별에 맞는 어린이 모델)를
// 로이 앞에 마주 보게 세우고 길에서 만난 친구와 놀 때처럼 같은 춤을 무작위로 이어 춘다.
const PARK_FRIEND_FILES = { f: ["char_gf1.glb", "char_gf2.glb", "char_gf3.glb"], m: ["char_bf1.glb", "char_bf2.glb", "char_bf3.glb", "char_bf4.glb"] };
function startParkFriendDance(gender) {
  if (!character || !mixer || !isNeighborhoodViewActive() || flyMode) return Promise.resolve(false);
  if (hangoutDancing || streetFriend) return Promise.resolve(false);
  const pool = PARK_FRIEND_FILES[gender] || [...PARK_FRIEND_FILES.f, ...PARK_FRIEND_FILES.m];
  const file = pool[Math.floor(Math.random() * pool.length)];
  return getStreetFriendChar(file).then((c) => {
    if (!c || !character) return startHangoutDance();
    c.root.scale.setScalar(CHAR_SCALE);
    const ry = character.rotation.y;
    const x = character.position.x + Math.sin(ry) * 0.6;
    const z = character.position.z + Math.cos(ry) * 0.6;
    c.root.position.set(x, companionY(x, z), z);
    c.root.visible = true;
    faceEachOther(character, c.root);
    parkDanceFriend = c;
    return startHangoutDance(c);
  });
}
window.startParkFriendDance3D = startParkFriendDance;
window.startHangoutDance3D = startHangoutDance;
window.stopHangoutDance3D = stopHangoutDance;

// ── 산타카리나 — 맵에 한 명만 돌아다니는 특별 캐릭터 ──
function spawnKarina() {
  if (!karina) return false;
  const spot = findSidewalkSpot(14, 60, 80) || findSidewalkSpot(0, 1e9, 80);
  if (!spot) return false;
  karina.path = spot.path;
  karina.d = Math.random() * spot.path.len;
  karina.dir = Math.random() < 0.5 ? 1 : -1;
  const q = pointAlongPolyline(karina.path.pts, karina.d);
  karina.root.position.set(q.x, groundHeightAt(q.x, q.z), q.z);
  karina.root.visible = true;
  playEventCharClip(karina, karinaGait(0));
  return true;
}

// 기본 걷기와 Flirty_Strut을 6~14초마다 번갈아 고른다(Flirty_Strut은 절반 정도 확률)
const KARINA_GAITS = ["Walking", "Flirty_Strut"];
function karinaGait(dt) {
  karina.gaitT -= dt;
  if (karina.gaitT <= 0) {
    karina.gaitT = 6 + Math.random() * 8;
    const pool = KARINA_GAITS.filter((n) => karina.actions[n]);
    karina.gait = pool[Math.floor(Math.random() * pool.length)] || "Walking";
  }
  return karina.gait;
}

function updateKarina(dt) {
  if (!karina || !character) return;
  karina.mixer.update(dt);
  if (!karina.path) { spawnKarina(); return; }
  if (currentErrand || flyMode) return;

  // 보도를 따라 계속 걷는다 — 끝에 닿으면 돌아서 되돌아온다
  karina.d += KARINA_SPEED * karina.dir * dt;
  if (karina.d <= 0 || karina.d >= karina.path.len) {
    karina.dir *= -1;
    karina.d = Math.min(karina.path.len, Math.max(0, karina.d));
  }
  const q = pointAlongPolyline(karina.path.pts, karina.d);
  const prevX = karina.root.position.x;
  const prevZ = karina.root.position.z;
  karina.root.position.set(q.x, groundHeightAt(q.x, q.z), q.z);
  const mx = q.x - prevX;
  const mz = q.z - prevZ;
  if (Math.hypot(mx, mz) > 1e-4) karina.root.rotation.y = Math.atan2(mx, mz);
  playEventCharClip(karina, karinaGait(dt));

  // 가까이 가면 인사한다. 이벤트 내용은 아직 미정(명세서 §13-6) — 여기에 붙이면 된다.
  karina.greetCd = Math.max(0, karina.greetCd - dt);
  const near = Math.hypot(character.position.x - q.x, character.position.z - q.z) < KARINA_TALK_RADIUS;
  if (near && !karina.greetCd) {
    karina.greetCd = KARINA_GREET_COOLDOWN;
    showToast('🎅 산타카리나: "메리 크리스마스! 오늘 착한 일 했니?"', 3600);
    // TODO(§13-6): 산타카리나 이벤트를 정하면 여기서 시작한다.
  }
}

// ════════════════════════════════════════════════════════════════════════════
// ── 낯선 사람(stranger) — 보도에 서성이다(Unsteady_Walk / Idle_02 / Personalized_Gesture / Stand_and_Drink)
// 로이가 가까이 오면 "수상한 어른" 이벤트가 열린다.
// "🏃 도망간다"를 고르면 로이가 움직이기 시작한 뒤 0.5초 후부터 10초 동안 추격한다.
// 10초 버티면 "escaped", 잡히면 "caught", 도망 중 순찰 경찰과 만나면 "police"를 돌려준다.
// ════════════════════════════════════════════════════════════════════════════
const STRANGER_MODEL_FILES = ["char_stranger.glb", "char_man1.glb"];
const STRANGER_LOITER_WALK_SPEED = 0.24; // Unsteady_Walk 느린 서성임 속도
const STRANGER_MEET_RADIUS = 0.45; // 약 1m 근거리 접근 시 자동 이벤트 발동
const STRANGER_DESPAWN_DIST = 42;
const STRANGER_RESPAWN_SEC = [18, 35];
const STRANGER_CHASE_SEC = 10;
const STRANGER_CHASE_RATIO = 0.75;
const STRANGER_CHASE_MOVE_DELAY = 0.5; // 로이가 이동 시작한 뒤 0.5초 후 추격 시작
const STRANGER_CHASE_STILL_FALLBACK = 3.0; // 전혀 안 움직이고 서 있어도 3초 뒤에는 추격 시작
const STRANGER_LEAVE_SPEED = WALK_SPEED * 0.85;
const STRANGER_CATCH_DIST = 0.2;
const STRANGER_STAND_CLIPS = ["Idle_02", "Personalized_Gesture", "Stand_and_Drink"];
let strangerNpc = null;
let strangerLoading = false;
let strangerRespawnCd = 5;
let strangerChaseResolve = null;

function pickFirstAvailableClip(c, names, fallback = "Idle") {
  for (const name of names) {
    if (c?.actions?.[name]) return name;
  }
  return c?.actions?.[fallback] ? fallback : Object.keys(c?.actions || {})[0];
}

function loadFirstModel(files) {
  const tryLoad = (i) => (i >= files.length
    ? Promise.resolve(null)
    : gltfLoader.loadAsync(`models/${files[i]}?v=${CHAR_ASSET_VERSION}`).then(
      () => loadEventCharacter(files[i], { extra: true }),
      () => tryLoad(i + 1)
    ));
  return tryLoad(0);
}

function loadStrangerChar() {
  return loadFirstModel(STRANGER_MODEL_FILES);
}

function pickStrangerLoiterMode(n) {
  if (Math.random() < 0.35) {
    n.loiterMode = "walk";
    n.loiterClip = pickFirstAvailableClip(n.c, ["Unsteady_Walk", "Walking"], "Walking");
    n.loiterT = 4 + Math.random() * 5;
  } else {
    n.loiterMode = "stand";
    const desired = STRANGER_STAND_CLIPS[Math.floor(Math.random() * STRANGER_STAND_CLIPS.length)];
    n.loiterClip = pickFirstAvailableClip(n.c, [desired, "Idle_02", "Idle"], "Idle");
    n.loiterT = 5 + Math.random() * 6;
  }
  playEventCharClip(n.c, n.loiterClip);
}

function spawnStranger() {
  const spot = findSidewalkSpot(7, 18, 90);
  if (!spot) return false;
  const n = strangerNpc;
  n.path = spot.path;
  n.d = spot.d;
  n.dir = Math.random() < 0.5 ? 1 : -1;
  n.c.root.position.set(spot.x, spot.y ?? groundHeightAt(spot.x, spot.z), spot.z);
  n.c.root.scale.setScalar(CHAR_SCALE);
  n.c.root.visible = true;
  n.state = "wander";
  pickStrangerLoiterMode(n);
  return true;
}
function hideStranger() {
  if (!strangerNpc) return;
  strangerNpc.c.root.visible = false;
  strangerNpc.state = "off";
  strangerRespawnCd = STRANGER_RESPAWN_SEC[0] + Math.random() * (STRANGER_RESPAWN_SEC[1] - STRANGER_RESPAWN_SEC[0]);
}
// 벽(걷기 충돌)에 막히면 미끄러지듯 비켜 간다
function moveNpcWithCollision(root, dx, dz) {
  const x = root.position.x, z = root.position.z;
  const nx = x + dx, nz = z + dz;
  const hit = (a, b) => !!walkCollision && walkCollision.blocked(a, b, 0, root.position.y);
  if (!hit(nx, nz) || hit(x, z)) root.position.set(nx, root.position.y, nz);
  else if (!hit(nx, z)) root.position.x = nx;
  else if (!hit(x, nz)) root.position.z = nz;
  root.position.y = groundHeightAt(root.position.x, root.position.z, root.position.y);
}
function canMeetStranger() {
  const jaeiBusy = !!(jaei && (jaei.state === "talking" || jaei.state === "following" || jaei.state === "arrived"));
  return !currentErrand && !flyMode && !knockdownState && !dancing && !is3DWorldPaused()
    && busFlowState?.phase !== "riding" && !streetFriend
    && !jaeiBusy
    && (!window.canMeetStranger3D || window.canMeetStranger3D());
}
function updateStranger(dt) {
  if (!character) return;
  if (!strangerNpc) {
    if (strangerLoading) return;
    strangerLoading = true;
    loadStrangerChar().then((c) => {
      if (!c) return;
      strangerNpc = { c, state: "off" };
    });
    return;
  }
  const n = strangerNpc, c = n.c, cp = character.position, r = c.root;
  c.mixer.update(dt);
  if (n.state === "off") {
    strangerRespawnCd -= dt;
    if (strangerRespawnCd <= 0 && !currentErrand && !flyMode && busFlowState?.phase !== "riding" && !spawnStranger()) strangerRespawnCd = 3;
    return;
  }
  const dRoy = Math.hypot(cp.x - r.position.x, cp.z - r.position.z);
  if (n.state === "wander") {
    if (dRoy > STRANGER_DESPAWN_DIST) { hideStranger(); return; }
    if (is3DWorldPaused()) return;
    n.loiterT = (n.loiterT || 0) - dt;
    if (n.loiterT <= 0) pickStrangerLoiterMode(n);
    if (n.loiterMode === "walk") {
      n.d += STRANGER_LOITER_WALK_SPEED * n.dir * dt;
      if (n.d <= 0 || n.d >= n.path.len) { n.dir *= -1; n.d = Math.min(n.path.len, Math.max(0, n.d)); }
      const q = pathPose(n.path, n.d, 0);
      const mx = q.x - r.position.x, mz = q.z - r.position.z;
      r.position.set(q.x, q.y, q.z);
      if (Math.hypot(mx, mz) > 1e-4) r.rotation.y = Math.atan2(mx, mz);
    }
    playEventCharClip(c, n.loiterClip || "Idle");
    n.cd = Math.max(0, (n.cd || 0) - dt);
    if (dRoy < STRANGER_MEET_RADIUS && !n.cd && canMeetStranger()) {
      n.state = "talk";
      faceEachOther(character, r);
      playEventCharClip(c, pickFirstAvailableClip(c, ["Idle_02", "Idle"], "Idle"));
      window.noteStranger3DMet?.();
      Promise.resolve(window.on3DNpcEncounter?.("stranger")).catch(() => {}).finally(() => {
        if (strangerNpc && strangerNpc.state === "talk") strangerNpc.state = "leave";
      });
    }
    return;
  }
  if (n.state === "talk") {
    r.rotation.y = Math.atan2(cp.x - r.position.x, cp.z - r.position.z);
    return;
  }
  if (n.state === "chase") {
    if (is3DWorldPaused()) return;
    // 도망치다 순찰 경찰 캐릭터를 만나면 즉시 구조!
    if (policeNpc && policeNpc.state === "patrol" && policeNpc.c.root.visible) {
      const pr = policeNpc.c.root;
      const dPolice = Math.hypot(cp.x - pr.position.x, cp.z - pr.position.z);
      if (dPolice < 1.25) {
        faceEachOther(character, pr);
        playEventCharClip(policeNpc.c, pickFirstAvailableClip(policeNpc.c, ["Idle_02", "Idle"], "Idle"));
        policeNpc.state = "help";
        policeNpc.helpT = 5;
        endStrangerChase("police");
        return;
      }
    }
    const ux = (cp.x - r.position.x) / (dRoy || 1), uz = (cp.z - r.position.z) / (dRoy || 1);
    if (!n.chaseActive) {
      r.rotation.y = Math.atan2(ux, uz);
      playEventCharClip(c, pickFirstAvailableClip(c, ["Idle_02", "Idle"], "Idle"));
      n.waitT = (n.waitT || 0) + dt;
      if (!n.royMoved) {
        const moved = Math.hypot(cp.x - n.royStartX, cp.z - n.royStartZ);
        if (moved > 0.08 || n.waitT >= STRANGER_CHASE_STILL_FALLBACK) {
          n.royMoved = true;
          n.delayLeft = STRANGER_CHASE_MOVE_DELAY;
        }
        return;
      }
      n.delayLeft -= dt;
      if (n.delayLeft > 0) return;
      n.chaseActive = true;
    }
    n.chaseT -= dt;
    const sec = Math.ceil(Math.max(0, n.chaseT));
    if (sec !== n.lastSec) { n.lastSec = sec; if (sec > 0) showBottomToast(`🏃 도망쳐! 낯선 사람이 쫓아온다 · ${sec}초`, 1200); }
    if (n.chaseT <= 0) { endStrangerChase("escaped"); return; }
    if (dRoy < STRANGER_CATCH_DIST) { endStrangerChase("caught"); return; }
    const royMax = runLockReason() ? WALK_SPEED : RUN_SPEED;
    const step = Math.min(dRoy, royMax * STRANGER_CHASE_RATIO * dt);
    moveNpcWithCollision(r, ux * step, uz * step);
    r.rotation.y = Math.atan2(ux, uz);
    playEventCharClip(c, c.actions.RunFast ? "RunFast" : "Running");
    return;
  }
  if (n.state === "caught") {
    r.rotation.y = Math.atan2(cp.x - r.position.x, cp.z - r.position.z);
    return;
  }
  if (n.state === "leave") {
    const ux = (r.position.x - cp.x) / (dRoy || 1), uz = (r.position.z - cp.z) / (dRoy || 1);
    moveNpcWithCollision(r, ux * STRANGER_LEAVE_SPEED * dt, uz * STRANGER_LEAVE_SPEED * dt);
    r.rotation.y = Math.atan2(ux, uz);
    playEventCharClip(c, "Running");
    n.leaveT = (n.leaveT || 0) + dt;
    if (dRoy > 12 || n.leaveT > 10) { n.leaveT = 0; hideStranger(); }
  }
}
function endStrangerChase(outcome) {
  const n = strangerNpc;
  if (!n) return;
  n.state = outcome === "caught" ? "caught" : "leave";
  if (outcome === "caught") playEventCharClip(n.c, pickFirstAvailableClip(n.c, ["Idle_02", "Idle"], "Idle"));
  const res = strangerChaseResolve;
  strangerChaseResolve = null;
  res?.(outcome);
}
// main.js가 "🏃 도망간다"를 고르면 부른다 — 로이가 이동 시작 후 0.5초 뒤부터 10초간 추격
window.start3DStrangerChase = function start3DStrangerChase() {
  const n = strangerNpc;
  if (!n || !character || (n.state !== "talk" && n.state !== "wander")) return Promise.resolve(null);
  n.state = "chase";
  n.chaseT = STRANGER_CHASE_SEC;
  n.lastSec = null;
  n.royStartX = character.position.x;
  n.royStartZ = character.position.z;
  n.royMoved = false;
  n.waitT = 0;
  n.delayLeft = STRANGER_CHASE_MOVE_DELAY;
  n.chaseActive = false;
  // 도망칠 때 근처에 경찰관이 없으면 순찰 경찰을 주변 보도에 등장시켜 구조 기회를 준다
  if (policeNpc && policeNpc.state === "off") spawnPoliceOfficer(8, 20);
  if (moveMode !== "run") setMoveMode("run");
  showBottomToast(`😨 "거기 서!" — 🏃 빨리 도망쳐! (10초 · 경찰 아저씨를 찾아도 돼요!)`, 2000);
  return new Promise((resolve) => { strangerChaseResolve = resolve; });
};
window.finish3DStrangerEncounter = function finish3DStrangerEncounter() {
  if (strangerNpc && strangerNpc.state !== "off") { strangerNpc.state = "leave"; strangerNpc.cd = 30; }
  if (policeNpc && policeNpc.state === "help") { policeNpc.state = "patrol"; }
};

// ════════════════════════════════════════════════════════════════════════════
// ── 학교 선생님(남/여) — 일반 행인보다 낮은 빈도로 산책, 마주치면 반갑게 인사 ──
// ════════════════════════════════════════════════════════════════════════════
const TEACHER_SPECS = [
  { gender: "male", files: ["char_teacherman.glb", "char_man2_gentleman.glb"] },
  { gender: "female", files: ["char_teacherwoman.glb", "char_woman5_glasses.glb"] },
];
const TEACHER_WALK_SPEED = 0.45;
const TEACHER_MEET_RADIUS = 0.7;
const TEACHER_DESPAWN_DIST = 45;
const TEACHER_RESPAWN_SEC = [35, 65];
const teacherPool = {}; // gender -> c
let teacherLoading = false;
let activeTeacher = null; // { c, gender, state: "off"|"walk"|"talk", path, d, dir, cd }
let teacherRespawnCd = 12;

function ensureTeachersLoaded() {
  if (teacherLoading) return;
  teacherLoading = true;
  TEACHER_SPECS.forEach((spec) => {
    loadFirstModel(spec.files).then((c) => {
      if (c) teacherPool[spec.gender] = c;
    });
  });
}

function spawnTeacher() {
  const readyGenders = Object.keys(teacherPool);
  if (!readyGenders.length) return false;
  const spot = findSidewalkSpot(8, 22, 90);
  if (!spot) return false;
  const gender = readyGenders[Math.floor(Math.random() * readyGenders.length)];
  const c = teacherPool[gender];
  c.root.position.set(spot.x, spot.y ?? groundHeightAt(spot.x, spot.z), spot.z);
  c.root.scale.setScalar(CHAR_SCALE);
  c.root.visible = true;
  playEventCharClip(c, "Walking");
  activeTeacher = { c, gender, state: "walk", path: spot.path, d: spot.d, dir: Math.random() < 0.5 ? 1 : -1, cd: 0 };
  return true;
}

function hideTeacher() {
  if (activeTeacher?.c?.root) activeTeacher.c.root.visible = false;
  activeTeacher = null;
  teacherRespawnCd = TEACHER_RESPAWN_SEC[0] + Math.random() * (TEACHER_RESPAWN_SEC[1] - TEACHER_RESPAWN_SEC[0]);
}

function updateTeachers(dt) {
  if (!character) return;
  ensureTeachersLoaded();
  if (!activeTeacher) {
    teacherRespawnCd -= dt;
    if (teacherRespawnCd <= 0 && !currentErrand && !flyMode && busFlowState?.phase !== "riding" && !spawnTeacher()) {
      teacherRespawnCd = 5;
    }
    return;
  }
  const n = activeTeacher, c = n.c, cp = character.position, r = c.root;
  c.mixer.update(dt);
  const dRoy = Math.hypot(cp.x - r.position.x, cp.z - r.position.z);
  if (n.state === "walk") {
    if (dRoy > TEACHER_DESPAWN_DIST) { hideTeacher(); return; }
    if (is3DWorldPaused()) return;
    n.d += TEACHER_WALK_SPEED * n.dir * dt;
    if (n.d <= 0 || n.d >= n.path.len) { n.dir *= -1; n.d = Math.min(n.path.len, Math.max(0, n.d)); }
    const q = pathPose(n.path, n.d, 0);
    const mx = q.x - r.position.x, mz = q.z - r.position.z;
    r.position.set(q.x, q.y, q.z);
    if (Math.hypot(mx, mz) > 1e-4) r.rotation.y = Math.atan2(mx, mz);
    playEventCharClip(c, "Walking");
    n.cd = Math.max(0, (n.cd || 0) - dt);
    const canTalk = !currentErrand && !flyMode && !knockdownState && !dancing && !is3DWorldPaused()
      && busFlowState?.phase !== "riding" && !(strangerNpc && strangerNpc.state === "chase");
    if (dRoy < TEACHER_MEET_RADIUS && !n.cd && canTalk) {
      n.state = "talk";
      faceEachOther(character, r);
      playEventCharClip(c, pickFirstAvailableClip(c, ["Idle_02", "Idle"], "Idle"));
      Promise.resolve(window.on3DTeacherEncounter?.(n.gender)).catch(() => {}).finally(() => {
        if (activeTeacher === n) {
          n.state = "walk";
          n.cd = 45;
        }
      });
    }
  } else if (n.state === "talk") {
    r.rotation.y = Math.atan2(cp.x - r.position.x, cp.z - r.position.z);
  }
}

// ════════════════════════════════════════════════════════════════════════════
// ── 동네 순찰 경찰(char_roy_police.glb) — 보도를 순찰하며 낯선 사람 추격 중 구조 ──
// ════════════════════════════════════════════════════════════════════════════
const POLICE_MODEL_FILES = ["char_roy_police.glb"];
const POLICE_WALK_SPEED = 0.52;
const POLICE_DESPAWN_DIST = 45;
const POLICE_RESPAWN_SEC = [15, 30];
let policeNpc = null; // { c, state: "off"|"patrol"|"help", path, d, dir, helpT }
let policeLoading = false;
let policeRespawnCd = 8;

function spawnPoliceOfficer(minD = 8, maxD = 22) {
  if (!policeNpc) return false;
  const spot = findSidewalkSpot(minD, maxD, 90);
  if (!spot) return false;
  const n = policeNpc;
  n.path = spot.path;
  n.d = spot.d;
  n.dir = Math.random() < 0.5 ? 1 : -1;
  n.c.root.position.set(spot.x, spot.y ?? groundHeightAt(spot.x, spot.z), spot.z);
  n.c.root.scale.setScalar(CHAR_SCALE);
  n.c.root.visible = true;
  n.state = "patrol";
  playEventCharClip(n.c, "Walking");
  return true;
}

function hidePoliceOfficer() {
  if (!policeNpc) return;
  policeNpc.c.root.visible = false;
  policeNpc.state = "off";
  policeRespawnCd = POLICE_RESPAWN_SEC[0] + Math.random() * (POLICE_RESPAWN_SEC[1] - POLICE_RESPAWN_SEC[0]);
}

function updatePoliceOfficer(dt) {
  if (!character) return;
  if (!policeNpc) {
    if (policeLoading) return;
    policeLoading = true;
    loadFirstModel(POLICE_MODEL_FILES).then((c) => {
      if (!c) return;
      policeNpc = { c, state: "off" };
    });
    return;
  }
  const n = policeNpc, c = n.c, cp = character.position, r = c.root;
  c.mixer.update(dt);
  if (n.state === "off") {
    policeRespawnCd -= dt;
    if (policeRespawnCd <= 0 && !currentErrand && !flyMode && busFlowState?.phase !== "riding" && !spawnPoliceOfficer()) {
      policeRespawnCd = 8;
    }
    return;
  }
  const dRoy = Math.hypot(cp.x - r.position.x, cp.z - r.position.z);
  if (n.state === "help") {
    r.rotation.y = Math.atan2(cp.x - r.position.x, cp.z - r.position.z);
    if (!is3DWorldPaused()) {
      n.helpT = (n.helpT || 0) - dt;
      if (n.helpT <= 0) n.state = "patrol";
    }
    return;
  }
  if (dRoy > POLICE_DESPAWN_DIST) { hidePoliceOfficer(); return; }
  if (is3DWorldPaused()) return;
  n.d += POLICE_WALK_SPEED * n.dir * dt;
  if (n.d <= 0 || n.d >= n.path.len) { n.dir *= -1; n.d = Math.min(n.path.len, Math.max(0, n.d)); }
  const q = pathPose(n.path, n.d, 0);
  const mx = q.x - r.position.x, mz = q.z - r.position.z;
  r.position.set(q.x, q.y, q.z);
  if (Math.hypot(mx, mz) > 1e-4) r.rotation.y = Math.atan2(mx, mz);
  playEventCharClip(c, "Walking");
}

// ════════════════════════════════════════════════════════════════════════════
// ── 금북초등학교 등교~하교 시간(08:30~16:30) 교정·운동장 활동 군중 & 축구 경기 ──
// 인조잔디 축구장 6대6 경기 + 굴러다니는 축구공, 육상 트랙 달리기, 남측 농구장 놀이,
// 동측 광장·본관 앞·교문 보행로를 오가는 학생·선생님들을 InstancedMesh로 가볍게 그린다.
// ════════════════════════════════════════════════════════════════════════════
const gbOriginPlace = PLACES.find((p) => p.id === 66);
const GB_ORIGIN_X = gbOriginPlace ? gbOriginPlace.x : -116.1;
const GB_ORIGIN_Z = gbOriginPlace ? gbOriginPlace.z : -478.7;
const GB_FIELD_CX = -5.45;
const GB_FIELD_CZ = 32.312;
const GB_NORTH_GOAL_Z = -8.22;
const GB_SOUTH_GOAL_Z = 72.84;
let gbCrowd = null; // { meshes, actors, soccerBall, soccerBallShadow, basketBall, basketBallShadow, ball, bball, celebTimer, lastGroundReady }

function makeSoccerBallTexture() {
  const c = document.createElement("canvas");
  c.width = 128;
  c.height = 64;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#f8fafc";
  ctx.fillRect(0, 0, 128, 64);
  ctx.fillStyle = "#111827";
  const spots = [
    [16, 16], [48, 14], [80, 16], [112, 14],
    [32, 34], [64, 32], [96, 34],
    [16, 52], [48, 50], [80, 52], [112, 50],
  ];
  spots.forEach(([x, y]) => {
    ctx.beginPath();
    for (let i = 0; i < 5; i++) {
      const a = (i * Math.PI * 2) / 5 - Math.PI / 2;
      const px = x + Math.cos(a) * 7.5;
      const py = y + Math.sin(a) * 7.5;
      if (i === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    }
    ctx.closePath();
    ctx.fill();
  });
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeBasketballTexture() {
  const c = document.createElement("canvas");
  c.width = 128;
  c.height = 64;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#ea580c";
  ctx.fillRect(0, 0, 128, 64);
  ctx.strokeStyle = "#1f130a";
  ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(0, 32); ctx.lineTo(128, 32); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(32, 0); ctx.lineTo(32, 64); ctx.stroke();
  ctx.beginPath(); ctx.moveTo(96, 0); ctx.lineTo(96, 64); ctx.stroke();
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// 육상 트랙(둥근 경기장 모양) 둘레를 따라 위치(로컬 raw m)를 구한다
function gbTrackPoint(t) {
  const xMin = -35.8, xMax = 24.9;
  const zMin = -12.6, zMax = 77.2;
  const r = 16.5;
  const straightX = (xMax - xMin) - 2 * r;
  const straightZ = (zMax - zMin) - 2 * r;
  const arcLen = Math.PI * 0.5 * r;
  const total = 2 * straightX + 2 * straightZ + 4 * arcLen;
  let s = (((t % 1) + 1) % 1) * total;
  const cxL = xMin + r, cxR = xMax - r;
  const czT = zMin + r, czB = zMax - r;
  if (s < straightZ) return [xMax, czT + s];
  s -= straightZ;
  if (s < arcLen) { const a = (s / arcLen) * (Math.PI / 2); return [cxR + Math.cos(a) * r, czB + Math.sin(a) * r]; }
  s -= arcLen;
  if (s < straightX) return [cxR - s, zMax];
  s -= straightX;
  if (s < arcLen) { const a = Math.PI / 2 + (s / arcLen) * (Math.PI / 2); return [cxL + Math.cos(a) * r, czB + Math.sin(a) * r]; }
  s -= arcLen;
  if (s < straightZ) return [xMin, czB - s];
  s -= straightZ;
  if (s < arcLen) { const a = Math.PI + (s / arcLen) * (Math.PI / 2); return [cxL + Math.cos(a) * r, czT + Math.sin(a) * r]; }
  s -= arcLen;
  if (s < straightX) return [cxL + s, zMin];
  s -= straightX;
  const a = Math.PI * 1.5 + (s / arcLen) * (Math.PI / 2);
  return [cxR + Math.cos(a) * r, czT + Math.sin(a) * r];
}

function gbPickZonePoint(zone) {
  if (zone === "plaza") {
    const lz = -13 + Math.random() * 54;
    const maxX = Math.min(62, 62 - Math.max(0, lz + 10) * 0.25);
    return [31 + Math.random() * Math.max(6, maxX - 31), lz];
  }
  if (zone === "front") {
    return [-33 + Math.random() * 88, -18.2 + Math.random() * 2.8];
  }
  if (zone === "west") {
    return [-38.8 + Math.random() * 2.8, -8 + Math.random() * 68];
  }
  // eastGate: 동측 스탠드·벤치 앞~교문 안쪽 보행로
  return [28 + Math.random() * 17, 20 + Math.random() * 50];
}

function buildGeumbukCrowd() {
  gbCrowd = null;
  const W = WORLD_SCALE;
  const toWX = (lx) => (GB_ORIGIN_X + lx) * W;
  const toWZ = (lz) => (GB_ORIGIN_Z + lz) * W;
  const actors = [];

  // 1) 인조잔디 축구 경기: 빨강 팀 6명(북→남 공격) vs 파랑 팀 6명(남→북 공격)
  const soccerSetup = [
    // Red team (team: 0, defends North -8.2, attacks South +72.8)
    { team: 0, role: "gk", hx: GB_FIELD_CX, hz: -5.5 },
    { team: 0, role: "df", hx: GB_FIELD_CX - 11, hz: 10 },
    { team: 0, role: "df", hx: GB_FIELD_CX + 11, hz: 12 },
    { team: 0, role: "mf", hx: GB_FIELD_CX - 9, hz: 28 },
    { team: 0, role: "mf", hx: GB_FIELD_CX + 9, hz: 32 },
    { team: 0, role: "fw", hx: GB_FIELD_CX + 2, hz: 48 },
    // Blue team (team: 1, defends South +72.8, attacks North -8.2)
    { team: 1, role: "gk", hx: GB_FIELD_CX, hz: 70.0 },
    { team: 1, role: "df", hx: GB_FIELD_CX - 11, hz: 54 },
    { team: 1, role: "df", hx: GB_FIELD_CX + 11, hz: 52 },
    { team: 1, role: "mf", hx: GB_FIELD_CX - 9, hz: 36 },
    { team: 1, role: "mf", hx: GB_FIELD_CX + 9, hz: 34 },
    { team: 1, role: "fw", hx: GB_FIELD_CX - 2, hz: 18 },
  ];
  soccerSetup.forEach((p, idx) => {
    const shirt = p.role === "gk"
      ? (p.team === 0 ? 0xfacc15 : 0x22c55e)
      : (p.team === 0 ? 0xe53935 : 0x1e88e5);
    const pants = p.team === 0 ? 0xf8fafc : 0x1e293b;
    actors.push({
      kind: "soccer",
      team: p.team,
      role: p.role,
      hx: p.hx,
      hz: p.hz,
      lx: p.hx,
      lz: p.hz,
      fx: 0,
      fz: p.team === 0 ? 1 : -1,
      speed: 0,
      phase: idx * 1.1,
      kid: true,
      hasPack: false,
      yOff: 0.014,
      shirt,
      pants,
      skin: PED_SKIN[idx % PED_SKIN.length],
      pack: 0,
    });
  });

  // 2) 육상 트랙 달리기 아이들 8명
  for (let i = 0; i < 8; i++) {
    const t0 = i / 8 + Math.random() * 0.04;
    const [lx, lz] = gbTrackPoint(t0);
    actors.push({
      kind: "track",
      t: t0,
      laneOff: ((i % 3) - 1) * 1.1,
      tSpeed: 0.015 + (i % 3) * 0.0035,
      lx,
      lz,
      fx: 0,
      fz: 1,
      phase: i * 0.9,
      kid: true,
      hasPack: false,
      yOff: 0.013,
      shirt: KID_SHIRTS[(i * 2 + 1) % KID_SHIRTS.length],
      pants: KID_PANTS[(i * 3) % KID_PANTS.length],
      skin: PED_SKIN[(i * 5) % PED_SKIN.length],
      pack: 0,
    });
  }

  // 3) 남측 소형 농구장 아이들 6명
  const bballHome = [
    [-16, 91], [-10, 98], [-3, 94],
    [1, 93], [7, 98], [11, 92],
  ];
  bballHome.forEach(([hx, hz], i) => {
    actors.push({
      kind: "bball",
      team: i < 3 ? 0 : 1,
      hx,
      hz,
      lx: hx,
      lz: hz,
      tx: hx,
      tz: hz,
      fx: i < 3 ? 1 : -1,
      fz: 0,
      pause: Math.random() * 0.8,
      phase: i * 1.3,
      kid: true,
      hasPack: false,
      yOff: 0.013,
      shirt: i < 3 ? 0xf97316 : 0x16a34a,
      pants: 0x1e293b,
      skin: PED_SKIN[(i * 3 + 1) % PED_SKIN.length],
      pack: 0,
    });
  });

  // 4) 교정 안쪽(동측 광장·본관 앞·서측 보행로·교문 안쪽)을 오가는 학생 25명 + 선생님 5명
  const zones = ["plaza", "plaza", "plaza", "front", "front", "eastGate", "eastGate", "west"];
  for (let i = 0; i < 30; i++) {
    const zone = zones[i % zones.length];
    const [lx, lz] = gbPickZonePoint(zone);
    const [tx, tz] = gbPickZonePoint(zone);
    const isTeacher = i >= 25;
    actors.push({
      kind: "walk",
      zone,
      lx,
      lz,
      tx,
      tz,
      fx: 0,
      fz: 1,
      walkSpeed: isTeacher ? 2.6 + Math.random() * 0.8 : 3.0 + Math.random() * 1.6, // raw m/s
      pause: Math.random() * 2.5,
      phase: Math.random() * 6,
      kid: !isTeacher,
      hasPack: !isTeacher && i % 4 !== 0,
      yOff: zone === "plaza" ? 0.008 : 0.004,
      shirt: isTeacher ? PED_SHIRTS[(i * 3) % PED_SHIRTS.length] : KID_SHIRTS[(i * 3) % KID_SHIRTS.length],
      pants: isTeacher ? PED_PANTS[(i * 2) % PED_PANTS.length] : KID_PANTS[(i * 5) % KID_PANTS.length],
      skin: PED_SKIN[(i * 7) % PED_SKIN.length],
      pack: KID_PACKS[(i * 4) % KID_PACKS.length],
    });
  }

  const total = actors.length;
  const packCount = actors.filter((a) => a.hasPack).length;
  const mk = (geo, color, count) => {
    const mesh = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ color, roughness: 0.8 }), Math.max(1, count));
    mesh.frustumCulled = false;
    mesh.count = 0;
    scene.add(mesh);
    return mesh;
  };
  const torsoGeo = new THREE.BoxGeometry(0.12, 0.15, 0.07);
  const headGeo = new THREE.SphereGeometry(0.045, 10, 8);
  const legGeo = new THREE.BoxGeometry(0.042, 0.17, 0.045);
  legGeo.translate(0, -0.085, 0);
  const armGeo = new THREE.BoxGeometry(0.03, 0.14, 0.034);
  armGeo.translate(0, -0.07, 0);
  const packGeo = new THREE.BoxGeometry(0.1, 0.12, 0.05);
  const shadowGeo = new THREE.CircleGeometry(0.075, 12);
  shadowGeo.rotateX(-Math.PI / 2);

  const meshes = {
    torso: mk(torsoGeo, 0xffffff, total),
    head: mk(headGeo, 0xffffff, total),
    legs: mk(legGeo, 0xffffff, total * 2),
    arms: mk(armGeo, 0xffffff, total * 2),
    pack: mk(packGeo, 0xffffff, packCount),
    shadow: (() => {
      const s = new THREE.InstancedMesh(shadowGeo, new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.22, depthWrite: false }), total);
      s.frustumCulled = false;
      s.count = 0;
      scene.add(s);
      return s;
    })(),
  };

  let pkIdx = 0;
  actors.forEach((a, i) => {
    const cShirt = new THREE.Color(a.shirt);
    const cPants = new THREE.Color(a.pants);
    const cSkin = new THREE.Color(a.skin);
    meshes.torso.setColorAt(i, cShirt);
    meshes.head.setColorAt(i, cSkin);
    meshes.legs.setColorAt(i * 2, cPants);
    meshes.legs.setColorAt(i * 2 + 1, cPants);
    meshes.arms.setColorAt(i * 2, cShirt);
    meshes.arms.setColorAt(i * 2 + 1, cShirt);
    if (a.hasPack) {
      a.packIdx = pkIdx;
      meshes.pack.setColorAt(pkIdx, new THREE.Color(a.pack));
      pkIdx++;
    }
  });
  ["torso", "head", "legs", "arms", "pack"].forEach((k) => {
    if (meshes[k].instanceColor) meshes[k].instanceColor.needsUpdate = true;
  });

  // 축구공 & 농구공
  const ballR = 0.058;
  const soccerBall = new THREE.Mesh(
    new THREE.SphereGeometry(ballR, 12, 10),
    new THREE.MeshStandardMaterial({ map: makeSoccerBallTexture(), roughness: 0.5 })
  );
  soccerBall.castShadow = true;
  soccerBall.visible = false;
  scene.add(soccerBall);

  const ballShadowGeo = new THREE.CircleGeometry(ballR * 1.15, 10);
  ballShadowGeo.rotateX(-Math.PI / 2);
  const ballShadowMat = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.28, depthWrite: false });
  const soccerBallShadow = new THREE.Mesh(ballShadowGeo, ballShadowMat);
  soccerBallShadow.visible = false;
  scene.add(soccerBallShadow);

  const basketBall = new THREE.Mesh(
    new THREE.SphereGeometry(ballR, 10, 8),
    new THREE.MeshStandardMaterial({ map: makeBasketballTexture(), roughness: 0.65 })
  );
  basketBall.castShadow = true;
  basketBall.visible = false;
  scene.add(basketBall);

  const basketBallShadow = new THREE.Mesh(ballShadowGeo, ballShadowMat);
  basketBallShadow.visible = false;
  scene.add(basketBallShadow);

  gbCrowd = {
    meshes,
    actors,
    toWX,
    toWZ,
    soccerBall,
    soccerBallShadow,
    basketBall,
    basketBallShadow,
    ballR,
    ball: { lx: GB_FIELD_CX, lz: GB_FIELD_CZ, y: 0, vx: 6.5, vz: 8.0, vy: 2.0, kickCooldown: 0 },
    bball: { lx: -4, lz: 94.5, y: 0, vx: 4.5, vz: 1.5, vy: 4.0, timer: 0 },
    celebTimer: 0,
    celebTeam: -1,
    centerWX: toWX(GB_FIELD_CX),
    centerWZ: toWZ(GB_FIELD_CZ),
    matM: new THREE.Matrix4(),
    matBase: new THREE.Matrix4(),
    matPart: new THREE.Matrix4(),
    matRot: new THREE.Matrix4(),
    kidScale: new THREE.Matrix4().makeScale(KID_SCALE, KID_SCALE, KID_SCALE),
  };
}

function updateGeumbukCrowd(dt) {
  if (!gbCrowd || !character) return;
  const W = WORLD_SCALE;
  const h = ((worldHour % 24) + 24) % 24;
  const isSchoolTime = h >= 8.5 && h <= 16.5;
  const distToSchool = Math.hypot(character.position.x - gbCrowd.centerWX, character.position.z - gbCrowd.centerWZ);
  const visible = isSchoolTime && distToSchool < 260 * W;
  const { meshes, actors, toWX, toWZ, soccerBall, soccerBallShadow, basketBall, basketBallShadow, ball, bball, ballR } = gbCrowd;

  if (!visible) {
    if (meshes.torso.count !== 0) {
      meshes.torso.count = meshes.head.count = meshes.shadow.count = 0;
      meshes.legs.count = meshes.arms.count = meshes.pack.count = 0;
      soccerBall.visible = soccerBallShadow.visible = false;
      basketBall.visible = basketBallShadow.visible = false;
    }
    return;
  }

  // ── 1. 축구공 물리 & 6대6 축구 경기 AI ──
  const soccerPlayers = actors.filter((a) => a.kind === "soccer");
  if (gbCrowd.celebTimer > 0) {
    gbCrowd.celebTimer -= dt;
    if (gbCrowd.celebTimer <= 0) {
      ball.lx = GB_FIELD_CX;
      ball.lz = GB_FIELD_CZ;
      ball.y = 0;
      ball.vx = (Math.random() - 0.5) * 9;
      ball.vz = (gbCrowd.celebTeam === 0 ? -1 : 1) * (5 + Math.random() * 4);
      ball.vy = 1.8;
      gbCrowd.celebTeam = -1;
    }
  } else {
    ball.kickCooldown = Math.max(0, ball.kickCooldown - dt);
    ball.lx += ball.vx * dt;
    ball.lz += ball.vz * dt;
    ball.vy -= 14.0 * dt;
    ball.y += ball.vy * dt;
    if (ball.y <= 0) {
      ball.y = 0;
      if (Math.abs(ball.vy) > 0.6) ball.vy = -ball.vy * 0.52;
      else ball.vy = 0;
      const damp = Math.pow(0.28, dt);
      ball.vx *= damp;
      ball.vz *= damp;
    }
    // 경기장 경계 반사 및 골 판정
    const minX = -30.5, maxX = 19.5;
    if (ball.lx < minX) { ball.lx = minX; ball.vx = Math.abs(ball.vx) * 0.75 + 2.5; }
    if (ball.lx > maxX) { ball.lx = maxX; ball.vx = -Math.abs(ball.vx) * 0.75 - 2.5; }
    const inGoalX = Math.abs(ball.lx - GB_FIELD_CX) < 3.6;
    if (ball.lz < GB_NORTH_GOAL_Z + 0.5) {
      if (inGoalX) {
        gbCrowd.celebTimer = 1.4;
        gbCrowd.celebTeam = 1; // 파랑 팀 골!
        ball.vx = ball.vz = ball.vy = 0;
      } else {
        ball.lz = GB_NORTH_GOAL_Z + 0.5;
        ball.vz = Math.abs(ball.vz) * 0.75 + 3.0;
      }
    } else if (ball.lz > GB_SOUTH_GOAL_Z - 0.5) {
      if (inGoalX) {
        gbCrowd.celebTimer = 1.4;
        gbCrowd.celebTeam = 0; // 빨강 팀 골!
        ball.vx = ball.vz = ball.vy = 0;
      } else {
        ball.lz = GB_SOUTH_GOAL_Z - 0.5;
        ball.vz = -Math.abs(ball.vz) * 0.75 - 3.0;
      }
    }
    // 공이 멈추려 하면 살짝 굴러가게 유지
    if (Math.hypot(ball.vx, ball.vz) < 0.6 && ball.y === 0) {
      ball.vx += (GB_FIELD_CX - ball.lx) * 0.15;
      ball.vz += (GB_FIELD_CZ - ball.lz) * 0.15;
    }

    // 각 팀에서 공에 가장 가까운 필드 플레이어 2명이 적극 추격
    const chasers = new Set();
    [0, 1].forEach((team) => {
      const fielders = soccerPlayers
        .filter((p) => p.team === team && p.role !== "gk")
        .sort((a, b) => Math.hypot(a.lx - ball.lx, a.lz - ball.lz) - Math.hypot(b.lx - ball.lx, b.lz - ball.lz));
      if (fielders[0]) chasers.add(fielders[0]);
      if (fielders[1]) chasers.add(fielders[1]);
    });

    soccerPlayers.forEach((p) => {
      let tx = p.hx;
      let tz = p.hz;
      let maxSpd = 6.2; // raw m/s
      if (p.role === "gk") {
        tx = Math.max(GB_FIELD_CX - 4.2, Math.min(GB_FIELD_CX + 4.2, ball.lx));
        tz = p.hz;
        maxSpd = 5.0;
      } else if (chasers.has(p)) {
        tx = ball.lx;
        tz = ball.lz;
        maxSpd = 7.6;
      } else {
        // 공 위치에 맞춰 진형 전체가 살짝 따라 이동
        tx = p.hx + (ball.lx - GB_FIELD_CX) * 0.35;
        tz = p.hz + (ball.lz - GB_FIELD_CZ) * 0.32;
        tx = Math.max(-29, Math.min(18, tx));
        tz = Math.max(-3, Math.min(68, tz));
        maxSpd = 5.4;
      }
      const dx = tx - p.lx;
      const dz = tz - p.lz;
      const dist = Math.hypot(dx, dz);
      if (dist > 0.35) {
        const step = Math.min(dist, maxSpd * dt);
        p.lx += (dx / dist) * step;
        p.lz += (dz / dist) * step;
        p.fx = dx / dist;
        p.fz = dz / dist;
        p.speed = step / Math.max(dt, 1e-4);
        p.phase += p.speed * W * dt * 13;
      } else {
        p.speed = 0;
        const bdx = ball.lx - p.lx, bdz = ball.lz - p.lz;
        const bd = Math.hypot(bdx, bdz);
        if (bd > 0.1) { p.fx = bdx / bd; p.fz = bdz / bd; }
      }
      // 공에 닿으면 패스 또는 슈팅!
      if (ball.kickCooldown <= 0 && Math.hypot(p.lx - ball.lx, p.lz - ball.lz) < 1.8 && ball.y < 1.2) {
        const targetGoalZ = p.team === 0 ? GB_SOUTH_GOAL_Z : GB_NORTH_GOAL_Z;
        const goalDist = Math.abs(targetGoalZ - p.lz);
        let aimX = GB_FIELD_CX + (Math.random() - 0.5) * 6.0;
        let aimZ = targetGoalZ;
        let power = 15 + Math.random() * 6;
        // 골대에서 멀면 전방 동료에게 패스할 확률 높임
        if (goalDist > 26 && Math.random() < 0.65) {
          const mates = soccerPlayers.filter((m) => m !== p && m.team === p.team && m.role !== "gk");
          const forwardMates = mates.filter((m) => (p.team === 0 ? m.lz > p.lz - 4 : m.lz < p.lz + 4));
          const pickPool = forwardMates.length ? forwardMates : mates;
          const mate = pickPool[Math.floor(Math.random() * pickPool.length)];
          if (mate) {
            aimX = mate.lx + (Math.random() - 0.5) * 5;
            aimZ = mate.lz + (p.team === 0 ? 5 : -5);
            power = 12 + Math.random() * 5;
          }
        }
        const adx = aimX - ball.lx, adz = aimZ - ball.lz;
        const alen = Math.hypot(adx, adz) || 1;
        ball.vx = (adx / alen) * power;
        ball.vz = (adz / alen) * power;
        ball.vy = 2.6 + Math.random() * 3.8;
        ball.kickCooldown = 0.35;
        p.fx = adx / alen;
        p.fz = adz / alen;
      }
    });
  }

  // ── 2. 트랙 달리기 · 농구장 · 교정 산책 ──
  const bballPlayers = actors.filter((a) => a.kind === "bball");
  bball.timer += dt;
  bball.lx += bball.vx * dt;
  bball.lz += bball.vz * dt;
  bball.vy -= 14.5 * dt;
  bball.y += bball.vy * dt;
  if (bball.y <= 0) {
    bball.y = 0;
    bball.vy = 3.8 + Math.random() * 1.4;
  }
  if (bball.lx < -21 || bball.lx > 11) bball.vx *= -1;
  if (bball.lz < 88 || bball.lz > 101) bball.vz *= -1;
  if (bball.timer > 2.2) {
    bball.timer = 0;
    const tgt = bballPlayers[Math.floor(Math.random() * bballPlayers.length)];
    if (tgt) {
      const dx = tgt.lx - bball.lx, dz = tgt.lz - bball.lz;
      const d = Math.hypot(dx, dz) || 1;
      bball.vx = (dx / d) * 6.5;
      bball.vz = (dz / d) * 6.5;
    }
  }

  actors.forEach((a) => {
    if (a.kind === "soccer") return;
    if (a.kind === "track") {
      a.t = (a.t + a.tSpeed * dt) % 1;
      const [nx, nz] = gbTrackPoint(a.t);
      const dx = nx - a.lx, dz = nz - a.lz;
      const d = Math.hypot(dx, dz);
      if (d > 1e-4) {
        a.fx = dx / d;
        a.fz = dz / d;
        a.phase += (d / Math.max(dt, 1e-4)) * W * dt * 13;
      }
      a.lx = nx + a.fz * a.laneOff * 0.2;
      a.lz = nz - a.fx * a.laneOff * 0.2;
      a.speed = 6.0;
      return;
    }
    if (a.kind === "bball") {
      const dx = a.tx - a.lx, dz = a.tz - a.lz;
      const dist = Math.hypot(dx, dz);
      if (dist < 0.6) {
        a.pause -= dt;
        a.speed = 0;
        const bdx = bball.lx - a.lx, bdz = bball.lz - a.lz;
        const bd = Math.hypot(bdx, bdz) || 1;
        a.fx = bdx / bd; a.fz = bdz / bd;
        if (a.pause <= 0) {
          a.tx = Math.max(-22, Math.min(12, a.hx + (Math.random() - 0.5) * 12));
          a.tz = Math.max(87.5, Math.min(101.5, a.hz + (Math.random() - 0.5) * 10));
          a.pause = 0.5 + Math.random() * 1.2;
        }
      } else {
        const spd = 5.0;
        const step = Math.min(dist, spd * dt);
        a.lx += (dx / dist) * step;
        a.lz += (dz / dist) * step;
        a.fx = dx / dist;
        a.fz = dz / dist;
        a.speed = spd;
        a.phase += spd * W * dt * 13;
      }
      return;
    }
    // kind === "walk" (교정 광장·본관 앞·보행로)
    const dx = a.tx - a.lx, dz = a.tz - a.lz;
    const dist = Math.hypot(dx, dz);
    if (dist < 0.5) {
      a.pause -= dt;
      a.speed = 0;
      if (a.pause <= 0) {
        const [ntx, ntz] = gbPickZonePoint(a.zone);
        a.tx = ntx;
        a.tz = ntz;
        a.pause = 1.0 + Math.random() * 2.5;
      }
    } else {
      const step = Math.min(dist, a.walkSpeed * dt);
      a.lx += (dx / dist) * step;
      a.lz += (dz / dist) * step;
      a.fx = dx / dist;
      a.fz = dz / dist;
      a.speed = a.walkSpeed;
      a.phase += a.walkSpeed * W * dt * 11;
    }
  });

  // ── 3. InstancedMesh 행렬 업데이트 ──
  const { matM: m, matBase: base, matPart: part, matRot: rot, kidScale } = gbCrowd;
  const { torso, head, legs, arms, pack, shadow } = meshes;
  let pkCount = 0;
  actors.forEach((a, i) => {
    const wx = toWX(a.lx);
    const wz = toWZ(a.lz);
    const gy = groundHeightAt(wx, wz) + a.yOff;
    const celebrating = a.kind === "soccer" && gbCrowd.celebTimer > 0 && a.team === gbCrowd.celebTeam;
    const movingNow = a.speed > 0.2;
    const swing = celebrating ? Math.sin(gbCrowd.celebTimer * 18) * 0.4 : (movingNow ? Math.sin(a.phase) * 0.55 : 0);
    const hop = celebrating ? Math.abs(Math.sin(gbCrowd.celebTimer * 12)) * 0.08 : (movingNow ? Math.abs(Math.cos(a.phase)) * 0.009 : 0);
    base.makeRotationY(Math.atan2(a.fx, a.fz)).setPosition(wx, gy + hop, wz);
    if (a.kid) base.multiply(kidScale);
    torso.setMatrixAt(i, m.multiplyMatrices(base, part.makeTranslation(0, 0.245, 0)));
    head.setMatrixAt(i, m.multiplyMatrices(base, part.makeTranslation(0, 0.37, 0)));
    shadow.setMatrixAt(i, m.multiplyMatrices(base, part.makeTranslation(0, 0.003 - hop, 0)));
    [-1, 1].forEach((sideSign, li) => {
      const legSwing = swing * sideSign;
      m.multiplyMatrices(base, part.makeTranslation(sideSign * 0.03, 0.17, 0));
      m.multiply(rot.makeRotationX(legSwing));
      legs.setMatrixAt(i * 2 + li, m);
      m.multiplyMatrices(base, part.makeTranslation(sideSign * 0.077, 0.31, 0));
      m.multiply(rot.makeRotationX(celebrating ? -2.4 : -legSwing * 0.85));
      arms.setMatrixAt(i * 2 + li, m);
    });
    if (a.hasPack) {
      pack.setMatrixAt(a.packIdx, m.multiplyMatrices(base, part.makeTranslation(0, 0.255, -0.06)));
      pkCount++;
    }
  });
  torso.count = head.count = shadow.count = actors.length;
  legs.count = arms.count = actors.length * 2;
  pack.count = pkCount;
  [torso, head, legs, arms, pack, shadow].forEach((mesh) => { mesh.instanceMatrix.needsUpdate = true; });

  // 공 위치·회전 갱신
  const bwx = toWX(ball.lx), bwz = toWZ(ball.lz);
  const bgy = groundHeightAt(bwx, bwz) + 0.015;
  soccerBall.position.set(bwx, bgy + ballR + ball.y * W, bwz);
  soccerBall.rotation.x += ball.vz * W * dt * 14;
  soccerBall.rotation.z -= ball.vx * W * dt * 14;
  soccerBall.visible = true;
  soccerBallShadow.position.set(bwx, bgy + 0.004, bwz);
  soccerBallShadow.visible = true;

  const bbwx = toWX(bball.lx), bbwz = toWZ(bball.lz);
  const bbgy = groundHeightAt(bbwx, bbwz) + 0.014;
  basketBall.position.set(bbwx, bbgy + ballR + bball.y * W, bbwz);
  basketBall.rotation.x += bball.vz * W * dt * 10;
  basketBall.visible = true;
  basketBallShadow.position.set(bbwx, bbgy + 0.004, bbwz);
  basketBallShadow.visible = true;
}

// ════════════════════════════════════════════════════════════════════════════
// ── 가게 앞 보도 자리 찾기: 셔터를 붙일 1층 벽을 찾을 때 기준으로 쓸 "가게 쪽 보도 가장자리" 위치만 계산한다 ──
// (예전엔 여기 "영업 중/준비 중" 입간판도 같이 세웠지만 지금은 자리 계산만 남기고 간판은 없앴다)
// ════════════════════════════════════════════════════════════════════════════
let shopSigns = null; // { list: [{ place, x, z, tx, tz, matrix, fitted }] }

// 보도 중앙선(pedPaths) 위에서 (x, z)에 가장 가까운 점 — maxDist(월드)보다 멀면 null.
// reject(x, z)가 참인 자리(예: 건물 바닥 안)는 건너뛰고 그 구간에서 가장 가까운 다른 자리를 고른다.
function nearestPedPathPoint(x, z, maxDist, reject = null) {
  let best = null, bd = maxDist;
  for (const path of pedPaths) {
    const [x0, z0, x1, z1] = pathBBox(path);
    if (x < x0 - bd || x > x1 + bd || z < z0 - bd || z > z1 + bd) continue;
    const pts = path.pts;
    for (let i = 0; i < pts.length - 1; i++) {
      const ax = pts[i][0], az = pts[i][1];
      const dx = pts[i + 1][0] - ax, dz = pts[i + 1][1] - az;
      const L2 = dx * dx + dz * dz;
      if (L2 < 1e-10) continue;
      const t0 = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L2));
      for (const t of reject ? [t0, 0, 0.25, 0.5, 0.75, 1] : [t0]) {
        const px = ax + dx * t, pz = az + dz * t;
        const d = Math.hypot(x - px, z - pz);
        if (d >= bd || (reject && reject(px, pz))) continue;
        const L = Math.sqrt(L2);
        bd = d;
        best = { x: px, z: pz, tx: dx / L, tz: dz / L, w: path.w || 0.3, dist: d };
      }
    }
  }
  return best;
}
function buildShopSigns() {
  shopSigns = null;
  const list = [];
  PLACES.forEach((place) => {
    if (!SHOP_TYPES.has(place.type)) return;
    const px = place.x * WORLD_SCALE, pz = place.z * WORLD_SCALE;
    // 건물 바닥(대략의 가로·세로·회전) 안에 놓이지 않게 — 보도와 건물이 겹쳐 있는 곳도 있다
    const style = TYPE_STYLE[place.type] || TYPE_STYLE["기타"];
    const fo = BUILDING_FOOTPRINT_OVERRIDE[place.id];
    const halfW = ((fo ? fo[0] : style.w) * WORLD_SCALE) / 2 + 0.06;
    const halfD = ((fo ? fo[1] : style.d) * WORLD_SCALE) / 2 + 0.06;
    const rot = place.rotationDeg != null ? THREE.MathUtils.degToRad(place.rotationDeg) : place.diagonal ? Math.PI / 4 : 0;
    const cos = Math.cos(rot), sin = Math.sin(rot);
    const inside = (qx, qz) => insideRect(qx, qz, px, pz, cos, sin, halfW, halfD);
    // 길이 지나가서 보도가 내려앉은 자리(횡단 구간)도 피한다
    const q = nearestPedPathPoint(px, pz, 9, (qx, qz) => inside(qx, qz) || groundHeightAt(qx, qz) - getTerrainY(qx, qz) < SIDEWALK_TOP_Y - 0.01);
    if (!q) return;
    // 가게 쪽(보도 바깥 가장자리)으로 비켜 세우고, 앞뒤 판이 보도를 오가는 사람을 보게 한다
    let nx = -q.tz, nz = q.tx;
    if (nx * (px - q.x) + nz * (pz - q.z) < 0) { nx = -nx; nz = -nz; }
    let off = Math.min(q.w * 0.26, q.dist * 0.8);
    if (inside(q.x + nx * off, q.z + nz * off)) off = 0;
    const x = q.x + nx * off, z = q.z + nz * off;
    const sg = { place, matrix: new THREE.Matrix4(), fitted: false };
    setSignPose(sg, x, z, q.tx, q.tz);
    list.push(sg);
  });
  if (!list.length) return;
  // 입간판 모양 자체는 더 이상 세우지 않고, 셔터 배치가 기준으로 쓰는 자리(list)만 계산해 둔다.
  shopSigns = { list };
}
// ── 가게 셔터: 문 닫은 시간엔 가게 1층 앞면(입간판이 있는 쪽)에 셔터가 내려와 있다 ──
// 건물 모델이 불러와질 때 입간판 자리에서 건물 쪽으로 광선을 쏴서 1층 벽(가게 앞면)을 찾고, 그 벽이 좌우로
// 이어지는 만큼(최대 약 8m) 셔터 판을 붙인다. 큰 마트·학원은 셔터를 달지 않는다.
const SHUTTER_TYPES = new Set(["편의점", "카페", "식당", "중형마트", "마트"]);
const SHUTTER_H = 0.42; // 월드(약 2.8m) — 1층 가게 앞
let shutterMaterial = null;
let shuttersListening = false;
const shopShutters = new Map(); // entry → 셔터 메시
function getShutterMaterial() {
  if (shutterMaterial) return shutterMaterial;
  const c = document.createElement("canvas");
  c.width = 64;
  c.height = 128;
  const g = c.getContext("2d");
  g.fillStyle = "#9aa0a6";
  g.fillRect(0, 0, 64, 128);
  for (let y = 0; y < 128; y += 8) { // 가로 골(셔터 살)
    g.fillStyle = "#bfc4c9";
    g.fillRect(0, y, 64, 3);
    g.fillStyle = "#767c83";
    g.fillRect(0, y + 6, 64, 2);
  }
  g.fillStyle = "#5d6268";
  g.fillRect(0, 122, 64, 6); // 아래 손잡이 띠
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  shutterMaterial = new THREE.MeshStandardMaterial({ map: tex, roughness: 0.55, metalness: 0.4, side: THREE.DoubleSide });
  return shutterMaterial;
}
const _shutterRay = new THREE.Raycaster();
const _rayO = new THREE.Vector3(), _rayD = new THREE.Vector3(), _rayDown = new THREE.Vector3(0, -1, 0);
// 가게 건물 모델이 불러와지면: ① 입간판이 실제 건물 안·밑에 들어가 있으면 가장 가까운 열린 보도로 옮기고
// (건물 크기를 모델을 받기 전엔 몰라서 처음엔 대략의 크기로 정해 둔다) ② 문 닫은 시간에 내려올 셔터를 붙인다.
function fitShopToModel(entry) {
  const model = entry.loadedModel;
  if (!model || !shopSigns || !SHOP_TYPES.has(entry.place.type)) return;
  const sg = shopSigns.list.find((q) => q.place === entry.place);
  if (!sg) return;
  entry.group.updateMatrixWorld(true);
  const baseY = entry.group.position.y;
  const box = new THREE.Box3().setFromObject(model);
  // 위에서 내려다봐서 바닥보다 높은 면(지붕·벽 위)이 있으면 건물 안·밑이다
  let rays = 0;
  const blocked = (x, z) => {
    if (x < box.min.x || x > box.max.x || z < box.min.z || z > box.max.z) return false;
    rays++;
    _shutterRay.set(_rayO.set(x, box.max.y + 0.5, z), _rayDown);
    _shutterRay.far = box.max.y - baseY + 1;
    return _shutterRay.intersectObject(model, true).some((hh) => hh.point.y > baseY + 0.25);
  };
  if (!sg.fitted) {
    sg.fitted = true;
    if (blocked(sg.x, sg.z)) {
      const cands = [];
      pedPathsNear(entry.px, entry.pz, 9).forEach((path) => {
        const pts = path.pts;
        for (let i = 0; i < pts.length - 1; i += 2) {
          if (path.ys && path.ys[i] - getTerrainY(pts[i][0], pts[i][1]) < SIDEWALK_TOP_Y - 0.01) continue; // 내려앉은 보도(길 건너는 자리)는 빼고
          const a = pts[i], b = pts[i + 1];
          const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
          const d = Math.hypot(a[0] - entry.px, a[1] - entry.pz);
          if (d < 9) cands.push({ x: a[0], z: a[1], d, tx: (b[0] - a[0]) / L, tz: (b[1] - a[1]) / L, w: path.w || 0.3 });
        }
      });
      cands.sort((p, q) => p.d - q.d);
      for (const c of cands) {
        if (rays > 40) break; // 광선은 몇십 개까지만(불러올 때 끊기지 않게)
        if (blocked(c.x, c.z)) continue;
        let nx = -c.tz, nz = c.tx;
        if (nx * (entry.px - c.x) + nz * (entry.pz - c.z) < 0) { nx = -nx; nz = -nz; }
        let off = c.w * 0.26;
        if (blocked(c.x + nx * off, c.z + nz * off)) off = 0;
        setSignPose(sg, c.x + nx * off, c.z + nz * off, c.tx, c.tz);
        break;
      }
    }
  }
  addShopShutter(entry, sg, baseY);
}
function addShopShutter(entry, sg, baseY) {
  const place = entry.place;
  const model = entry.loadedModel;
  if (entry.shutter || !SHUTTER_TYPES.has(place.type)) return;
  // 입간판에서 보도를 가로질러 건물 쪽으로 광선을 쏴서 1층 벽(가게 앞면)을 찾는다
  let dx = -sg.tz, dz = sg.tx;
  if (dx * (entry.px - sg.x) + dz * (entry.pz - sg.z) < 0) { dx = -dx; dz = -dz; }
  const y = baseY + 0.2; // 1층 눈높이쯤(약 1.3m)
  const cast = (ox, oz, far) => {
    _shutterRay.set(_rayO.set(ox, y, oz), _rayD.set(dx, 0, dz));
    _shutterRay.far = far;
    return _shutterRay.intersectObject(model, true)[0] || null;
  };
  // 가게 앞면은 입간판 바로 뒤(보도 가장자리)에 있어야 한다 — 멀리 있는 벽이면 다른 면이라 셔터를 달지 않는다
  const main = cast(sg.x, sg.z, 1);
  if (!main || !main.face) return;
  // 벽의 바깥 방향(수평) — 광선과 마주 보게
  const n = main.face.normal.clone().transformDirection(main.object.matrixWorld);
  n.y = 0;
  if (n.lengthSq() < 0.25) return; // 바닥·지붕처럼 누운 면이면 그만
  n.normalize();
  if (n.x * dx + n.z * dz > 0) n.multiplyScalar(-1);
  const tx = -n.z, tz = n.x; // 벽을 따라가는 방향
  // 좌우로 같은 벽이 이어지는 만큼만(광선 길이가 비슷하면 같은 벽)
  const reach = (sign) => {
    let ok = 0;
    for (let k = 1; k <= 4; k++) {
      const o = k * 0.15 * sign;
      const hh = cast(sg.x + tx * o, sg.z + tz * o, main.distance + 0.3);
      if (!hh || Math.abs(hh.distance - main.distance) > 0.08) break;
      ok = k * 0.15;
    }
    return ok;
  };
  const left = reach(-1), right = reach(1);
  const w = Math.min(1.2, left + right + 0.3);
  if (w < 0.3) return;
  const mid = (right - left) / 2; // 가운데를 이어지는 쪽으로 옮긴다
  const p = main.point;
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, SHUTTER_H), getShutterMaterial());
  // group은 높이만 옮겨져 있어서(가로 위치 0) 월드 XZ를 그대로 쓴다. 바닥(0)부터 1층 높이까지, 벽에서 살짝 띄워서
  mesh.position.set(p.x + tx * mid + n.x * 0.012, SHUTTER_H / 2, p.z + tz * mid + n.z * 0.012);
  mesh.rotation.y = Math.atan2(n.x, n.z);
  mesh.receiveShadow = true;
  mesh.visible = !placeIsOpen(place, worldHour);
  entry.group.add(mesh);
  entry.shutter = mesh;
  shopShutters.set(entry, mesh);
  if (!shuttersListening) {
    shuttersListening = true;
    timeListeners.push((h) => shopShutters.forEach((m, e) => { m.visible = !placeIsOpen(e.place, h); }));
  }
}
function removeShopShutter(entry) {
  if (!entry.shutter) return;
  entry.group.remove(entry.shutter);
  entry.shutter.geometry.dispose();
  entry.shutter = null;
  shopShutters.delete(entry);
}
// 입간판 자리·방향(보도 진행 방향 tx, tz) — 앞뒤 판이 보도를 오가는 사람을 보게
function setSignPose(sg, x, z, tx, tz) {
  Object.assign(sg, { x, z, tx, tz });
  sg.matrix.makeRotationY(Math.atan2(tx, tz)).setPosition(x, groundHeightAt(x, z), z);
}

// ════════════════════════════════════════════════════════════════════════════
// ── 어린이 보호구역: 차는 평소의 절반 속도(시속 30km 아래)로 달린다 ──
// · 보호구역에 들어서면 안내 한마디
// · 보호구역 입구마다 "어린이 보호구역 + 지금 속도" 전광판 — 다가오는 차의 속도를 km/h로 보여 주고,
//   30 이하면 초록 "감사합니다", 넘으면 빨강 "천천히!"(차는 보호구역에 들어서며 속도를 줄인다)
// ════════════════════════════════════════════════════════════════════════════
const SCHOOL_SPEED_FACTOR = 0.5;
const kmhOf = (speed) => Math.round((speed / CAR_MAX_SPEED) * 50); // 평소 최고 속도 = 시속 50km로 보고 환산
const SCHOOL_BOARD_W = 0.26, SCHOOL_BOARD_H = 0.26, SCHOOL_BOARD_POLE_H = 0.74;
let schoolZoneRoads = []; // { i, pts(월드), half(월드) }
let schoolBoards = []; // { x, z, fin: [x, z](들어오는 차 방향), ctx, tex, shown }
let inSchoolZone = false, schoolToastCooldown = 0, schoolBoardTimer = 0;

function distToPolyline2(pts, x, z) {
  let bd = Infinity;
  for (let i = 0; i < pts.length - 1; i++) bd = Math.min(bd, distToSegment(x, z, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]));
  return bd;
}
function drawSchoolBoard(b, kmh) {
  const g = b.ctx;
  g.fillStyle = "#ffd200";
  g.fillRect(0, 0, 256, 74);
  g.fillStyle = "#151515";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.font = "bold 33px sans-serif";
  g.fillText("어린이 보호구역", 128, 39);
  g.fillStyle = "#0b0b0d";
  g.fillRect(0, 74, 256, 182);
  if (kmh == null) {
    // 다가오는 차가 없으면 제한 속도 30 표지
    g.fillStyle = "#ffffff";
    g.beginPath(); g.arc(128, 162, 64, 0, Math.PI * 2); g.fill();
    g.lineWidth = 13; g.strokeStyle = "#e0262b";
    g.beginPath(); g.arc(128, 162, 57, 0, Math.PI * 2); g.stroke();
    g.fillStyle = "#151515";
    g.font = "bold 62px sans-serif";
    g.fillText("30", 128, 166);
  } else {
    const ok = kmh <= 30;
    g.fillStyle = ok ? "#3dff73" : "#ff3b30";
    g.font = "bold 96px monospace";
    g.fillText(String(kmh), 112, 146);
    g.font = "bold 24px sans-serif";
    g.fillText("km/h", 212, 168);
    g.font = "bold 30px sans-serif";
    g.fillText(ok ? "감사합니다" : "천천히!", 128, 224);
  }
  b.tex.needsUpdate = true;
}
function buildSchoolZoneBoards() {
  schoolZoneRoads = [];
  schoolBoards = [];
  const W = WORLD_SCALE;
  ROAD_SEGMENTS.forEach((seg, i) => {
    if (roadLook(seg).kind !== "school") return;
    schoolZoneRoads.push({ i, seg, raw: roadPolyline(seg), pts: roadPolyline(seg).map(([x, z]) => [x * W, z * W]), half: (seg.width / 2 + (seg.sidewalk || 0) + 1) * W });
  });
  if (!schoolZoneRoads.length) return;
  const poleGeo = new THREE.CylinderGeometry(0.011, 0.013, SCHOOL_BOARD_POLE_H, 8);
  poleGeo.translate(0, SCHOOL_BOARD_POLE_H / 2, 0);
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x8a8f96, roughness: 0.5, metalness: 0.5 });
  const backMat = new THREE.MeshStandardMaterial({ color: 0x3a3d42, roughness: 0.7 });
  const boardGeo = new THREE.BoxGeometry(SCHOOL_BOARD_W, SCHOOL_BOARD_H, 0.02);
  schoolZoneRoads.forEach((zr) => {
    const seg = zr.seg;
    ["a", "b"].forEach((which) => {
      const p = seg[which];
      // 다른 보호구역 도로와 이어진 끝은 입구가 아니다
      const shared = schoolZoneRoads.some((o) => o !== zr && ["a", "b"].some((w2) => Math.hypot(o.seg[w2][0] - p[0], o.seg[w2][1] - p[1]) < JOIN_RAW));
      if (shared) return;
      const L = polylineLength(zr.raw);
      if (L < 24) return;
      const q = pointAlongPolyline(zr.raw, which === "a" ? 14 : L - 14); // 입구에서 14m 안쪽
      const fin = which === "a" ? [q.dirX, q.dirZ] : [-q.dirX, -q.dirZ]; // 보호구역으로 들어오는 차의 방향
      const r = [-fin[1], fin[0]]; // 그 차의 오른쪽
      const side = seg.width / 2 + Math.min(seg.sidewalk || 1.5, 4) * 0.55;
      const x = (q.x + r[0] * side) * W, z = (q.z + r[1] * side) * W;
      const y = groundHeightAt(x, z);
      const canvas = document.createElement("canvas");
      canvas.width = canvas.height = 256;
      const tex = new THREE.CanvasTexture(canvas);
      tex.colorSpace = THREE.SRGBColorSpace;
      tex.anisotropy = 4;
      const b = { x, z, fin, ctx: canvas.getContext("2d"), tex, shown: undefined };
      drawSchoolBoard(b, null);
      b.shown = null;
      const yaw = Math.atan2(-fin[0], -fin[1]); // 판 앞면(+Z)이 다가오는 차를 보게
      const pole = new THREE.Mesh(poleGeo, poleMat);
      pole.position.set(x, y, z);
      // 앞면(+Z)만 전광판 그림, 나머지 면은 어두운 뒷판
      const board = new THREE.Mesh(boardGeo, [backMat, backMat, backMat, backMat, new THREE.MeshBasicMaterial({ map: tex }), backMat]);
      board.position.set(x - fin[0] * 0.016, y + SCHOOL_BOARD_POLE_H - SCHOOL_BOARD_H / 2 - 0.01, z - fin[1] * 0.016);
      board.rotation.y = yaw;
      pole.castShadow = board.castShadow = true;
      scene.add(pole, board);
      schoolBoards.push(b);
    });
  });
}
function updateSchoolZone(dt) {
  if (!schoolZoneRoads.length || !character) return;
  schoolToastCooldown = Math.max(0, schoolToastCooldown - dt);
  schoolBoardTimer += dt;
  if (schoolBoardTimer < 0.25) return;
  schoolBoardTimer = 0;
  const cp = character.position;
  const inside = schoolZoneRoads.some((zr) => distToPolyline2(zr.pts, cp.x, cp.z) < zr.half);
  if (inside && !inSchoolZone && schoolToastCooldown <= 0) {
    showToast("🏫 어린이 보호구역이에요! 여기선 차들이 시속 30km 아래로 천천히 달려요", 3400);
    schoolToastCooldown = 45;
  }
  inSchoolZone = inside;
  schoolBoards.forEach((b) => {
    if (Math.hypot(b.x - cp.x, b.z - cp.z) > 30) return; // 멀리 있는 전광판은 다시 그리지 않는다
    let best = null, bd = 7;
    cars.forEach((car) => {
      if (!car.active) return;
      const dx = b.x - car.x, dz = b.z - car.z;
      const d = Math.hypot(dx, dz);
      if (d > bd || dx * car.fx + dz * car.fz <= 0 || car.fx * b.fin[0] + car.fz * b.fin[1] < 0.5) return; // 전광판 쪽으로 들어오는 차만
      best = car;
      bd = d;
    });
    const kmh = best ? Math.max(3, kmhOf(best.speed)) : null;
    if (kmh !== b.shown) {
      b.shown = kmh;
      drawSchoolBoard(b, kmh);
    }
  });
}

// ════════════════════════════════════════════════════════════════════════════
// ── 골목에서 갑자기 나오는 차(미니 이벤트) ──
// 큰길 보도를 걷다가 골목(폭 10m 이하 길)이 큰길과 만나는 입구로 다가가면, 가끔 골목 안에서 차가 나온다.
// "멈춰서 좌우를 살펴요!" 안내가 뜨고 — 멈춰 서서 차가 지나가길 기다리면 칭찬(+용돈), 그대로 걸어 들어가면 차가
// "빵!" 하고 급정거한다. 나온 차는 큰길로 우회전해서 다른 차들 사이에 섞여 달려간다(차 한 대 자리를 이 이벤트용으로
// 따로 둔다). 신호등이 있는 입구는 빼고, 한 번 차가 나온 입구는 3분 동안 쉰다.
// ════════════════════════════════════════════════════════════════════════════
const ALLEY_TRIGGER_DIST = 4.6; // 월드 — 입구(아이가 지나는 자리)에서 이만큼 안으로 다가오면
const ALLEY_CAR_START_RAW = 24; // 차가 출발하는 자리: 큰길 보도에서 골목 안쪽으로 이만큼(raw m)
let alleyMouths = [];
let alleyEvent = null;
let alleyCooldown = 15; // 거리 모험에 들어와서 처음 얼마 동안은 쉰다(초)
let alleyCheckTimer = 0;
let characterMoving = false;

function nearestOnRawPolyline(pts, cum, x, z) {
  let best = { dist: Infinity, s: 0, x: 0, z: 0, dx: 1, dz: 0 };
  for (let i = 0; i < pts.length - 1; i++) {
    const ax = pts[i][0], az = pts[i][1];
    const dx = pts[i + 1][0] - ax, dz = pts[i + 1][1] - az;
    const L2 = dx * dx + dz * dz;
    if (L2 < 1e-9) continue;
    const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L2));
    const px = ax + dx * t, pz = az + dz * t;
    const d = Math.hypot(x - px, z - pz);
    if (d < best.dist) {
      const L = Math.sqrt(L2);
      best = { dist: d, s: cum[i] + L * t, x: px, z: pz, dx: dx / L, dz: dz / L };
    }
  }
  return best;
}
// 캐릭터가 횡단보도 위에 있는지(신호 유무 상관없이) — 그 위에서 차를 막고 있어도 경적을 울리지 않게
function characterOnCrossing() {
  if (!character) return false;
  const px = character.position.x / WORLD_SCALE, pz = character.position.z / WORLD_SCALE;
  return (roadMarkings?.crossings || []).some((c) => {
    const dx = px - c.x, dz = pz - c.z;
    return Math.abs(dx * c.hx + dz * c.hz) <= c.depth / 2 + 1 && Math.abs(dx * c.rx + dz * c.rz) <= c.half + 1;
  });
}
function buildAlleyMouths() {
  alleyMouths = [];
  if (!carRoads) return;
  carRoads.forEach((r) => {
    const seg = ROAD_SEGMENTS[r.i];
    if (isFootRoadKind(roadLook(seg).kind) || r.w > 10 || r.L < ALLEY_CAR_START_RAW + 14) return;
    ["a", "b"].forEach((which) => {
      if (signalArms.has(`${r.i}:${which}`)) return; // 신호등 있는 입구는 빼기
      const E = which === "a" ? r.pts[0] : r.pts[r.pts.length - 1];
      let main = null;
      carRoads.forEach((o) => {
        if (!o.drivable || o.i === r.i || o.w < Math.max(15, r.w + 5)) return;
        const edge = nearestOnRawPolyline(o.pts, o.cum, E[0], E[1]).dist - o.w / 2;
        if (edge < 3 && (!main || edge < main.edge)) main = { r: o, edge };
      });
      if (!main) return;
      const inward = which === "a" ? 1 : -1; // s가 커지는 쪽이 골목 안쪽이면 +1
      const sE = which === "a" ? 0 : r.L;
      // 큰길 차도를 벗어나는 지점(골목 쪽으로 가며 큰길 중심선에서 반폭보다 멀어지는 곳)
      let sEdge = null;
      for (let k = 0; k <= 80; k++) {
        const sv = sE + inward * k * 0.5;
        if (sv < 0 || sv > r.L) break;
        const q = polyPointAt(r.pts, r.cum, sv);
        if (nearestOnRawPolyline(main.r.pts, main.r.cum, q.x, q.z).dist > main.r.w / 2) { sEdge = sv; break; }
      }
      if (sEdge == null) return;
      const swRaw = ROAD_SEGMENTS[main.r.i].sidewalk || 2.5;
      const sCross = sEdge + inward * swRaw * 0.5; // 큰길 보도가 골목을 가로지르는 자리(아이가 지나가는 곳)
      const sStart = sEdge + inward * (swRaw + ALLEY_CAR_START_RAW);
      if (sStart < 0 || sStart > r.L) return;
      const c = polyPointAt(r.pts, r.cum, sCross);
      alleyMouths.push({
        r, which, inward, main: main.r, sEdge, sCross, sStart, swRaw,
        lane: roadLook(seg).perDir >= 1 ? r.lanes[0] : 0, // 양방향 길이면 나가는 쪽 차로, 좁은 골목은 가운데
        cx: c.x * WORLD_SCALE, cz: c.z * WORLD_SCALE,
        ax: c.dx * inward, az: c.dz * inward, // 골목 안쪽 방향(단위 벡터)
        halfW: (r.w / 2 + 0.8) * WORLD_SCALE, halfL: (swRaw / 2 + 1) * WORLD_SCALE,
        nextOk: 0,
      });
    });
  });
}
function startAlleyEvent(mo, car) {
  const r = mo.r;
  const dir = -mo.inward; // 큰길 쪽으로
  const pose = carRoadPose(r, mo.sStart, dir, mo.lane);
  Object.assign(car, {
    active: true, mode: "alley", seg: r.i, s: mo.sStart, dir, lane: mo.lane, turn: null,
    x: pose.x, z: pose.z, fx: pose.fx, fz: pose.fz, colorSlot: -1,
    maxSpeed: CAR_MAX_SPEED * 0.85, speed: CAR_MAX_SPEED * 0.4,
    alley: { r, dir, lane: mo.lane, sTurn: mo.sEdge + mo.inward * 0.3, speedCap: CAR_MAX_SPEED * 0.62, mouth: mo },
  });
  alleyEvent = { mo, car, t: 0, still: 0, danger: false, waitT: 0 };
  mo.nextOk = clock.elapsedTime + 180;
  showToast("⚠️ 골목에서 차가 나와요! 멈춰서 좌우를 살펴요", 2800);
  playEngineRev();
}
// 골목 끝(큰길 가장자리)에 닿으면 큰길로 우회전해서 보통 차처럼 달린다
function startAlleyExitTurn(car) {
  const mo = car.alley.mouth;
  const mr = mo.main;
  const q = nearestOnRawPolyline(mr.pts, mr.cum, car.x / WORLD_SCALE, car.z / WORLD_SCALE);
  const rx = -car.fz, rz = car.fx; // 지금 진행 방향의 오른쪽
  const dir = q.dx * rx + q.dz * rz >= 0 ? 1 : -1;
  const lane = mr.lanes[mr.lanes.length - 1];
  const s1 = Math.max(0, Math.min(mr.L, q.s + dir * (lane + 3)));
  car.alley = null;
  beginTurn(car, carRoadPose(mr, s1, dir, lane), { seg: mr.i, dir, s: s1, lane });
}
function updateAlleyEvent(dt) {
  if (!alleyMouths.length || !character || !carMeshes) return;
  if (alleyEvent) { runAlleyEvent(dt); return; }
  if (flyMode) return;
  alleyCooldown -= dt;
  alleyCheckTimer += dt;
  if (alleyCooldown > 0 || alleyCheckTimer < 0.3 || !characterMoving || currentErrand?.phase === "awaitingDialog") return;
  alleyCheckTimer = 0;
  const cp = character.position;
  const car = cars.find((c) => c.scripted);
  if (!car || (car.active && Math.hypot(car.x - cp.x, car.z - cp.z) < 16)) return; // 지난번 차가 아직 근처면 기다린다
  const now = clock.elapsedTime;
  const fx = Math.sin(character.rotation.y), fz = Math.cos(character.rotation.y);
  for (const mo of alleyMouths) {
    if (now < mo.nextOk) continue;
    const dx = mo.cx - cp.x, dz = mo.cz - cp.z;
    const d = Math.hypot(dx, dz);
    if (d > ALLEY_TRIGGER_DIST || d < 1.1) continue;
    if ((dx * fx + dz * fz) / d < 0.55) continue; // 입구 쪽으로 걸어가는 중이어야
    const along = -(dx * mo.ax + dz * mo.az); // 아이 자리의 "골목 안쪽" 성분(입구 기준)
    if (along > mo.halfL || along < -(mo.halfL + 0.5)) continue; // 이미 골목 안이거나 큰길 건너편이면 아니다
    mo.nextOk = now + 25; // 이번에 안 나와도 25초 동안은 이 입구를 다시 보지 않는다
    if (Math.random() > 0.7) continue;
    startAlleyEvent(mo, car);
    return;
  }
}
function runAlleyEvent(dt) {
  const ev = alleyEvent, car = ev.car, mo = ev.mo;
  ev.t += dt;
  const cp = character.position;
  if (!characterMoving) ev.still += dt;
  const rx = cp.x - mo.cx, rz = cp.z - mo.cz;
  const along = rx * mo.ax + rz * mo.az, across = -rx * mo.az + rz * mo.ax;
  const kidInZone = Math.abs(along) <= mo.halfL && Math.abs(across) <= mo.halfW;
  if (car.active && car.mode === "alley") {
    // 차 앞범퍼에서 아이가 지나는 자리(건널목)까지 남은 거리(월드)
    const toZone = ((mo.sCross - car.s) * car.alley.dir - (mo.swRaw / 2 + 1)) * WORLD_SCALE - car.len / 2;
    if (kidInZone && toZone < 2.3 && toZone > -car.len) {
      if (!ev.danger) {
        ev.danger = true;
        playHorn(1);
        showToast("😰 빵! 위험했어요 — 골목 앞에서는 꼭 멈춰서 좌우를 살펴요", 3200);
      }
      car.alley.speedCap = 0; // 급정거, 아이가 비킬 때까지 기다린다
      ev.waitT = 0;
    } else if (car.alley.speedCap === 0) {
      ev.waitT += dt;
      if (ev.waitT > 0.9) car.alley.speedCap = CAR_MAX_SPEED * 0.45;
    }
  } else {
    // 큰길로 나왔다(= 아이 앞을 지나갔다) — 결과
    if (!ev.danger && car.active) {
      const d = Math.hypot(cp.x - mo.cx, cp.z - mo.cz);
      if (ev.still >= 0.7 && d < 6) {
        grantReward(500, "👍 잘 멈췄어요! 골목 앞에선 멈추고 좌우 살피기", 3000);
        window.onAlleyStop3D?.(); // 안전 점수(collection.js)
      }
      else if (d < 6) showToast("골목 앞에서는 잠깐 멈춰서 차가 오는지 살펴봐요", 2800);
    }
    alleyEvent = null;
    alleyCooldown = 45;
    return;
  }
  if (ev.t > 25) { // 아이가 길을 계속 막고 서 있는 등 너무 오래 걸리면 끝낸다
    car.alley.speedCap = CAR_MAX_SPEED * 0.45;
    alleyEvent = null;
    alleyCooldown = 30;
  }
}

// ════════════════════════════════════════════════════════════════════════════
// ── 동네 소리: 소리 파일 없이 Web Audio로 그때그때 만든다 ──
// · 차 소리: 낮게 웅웅거리는 소음 — 가까이 달리는 차·버스가 많고 빠를수록 커지고 밝아진다
// · 배달 오토바이: 가까이 지나가면 "부릉" 엔진 소리(속도 따라 높낮이)
// · 낮엔 새소리, 밤엔 풀벌레 소리
// · 학교 가까이: 수업 시간(8~17시)엔 가끔 "딩동댕동" 종소리
// · 신호등 있는 횡단보도 앞: 초록불이면 "삐요삐요" 안내음, 빨간불이면 "똑…똑" 대기음
// · 경적(골목 이벤트·차도를 막고 서 있을 때)
// 상단 🔊 버튼으로 켜고 끈다(기본 켬, 이 기기에 저장). 거리 모험 화면을 떠나면 멈춘다.
// ════════════════════════════════════════════════════════════════════════════
let audioCtx = null, audioMaster = null, soundOn = true;
let trafficGain = null, trafficFilter = null, motoOsc = null, motoGain = null, motoFilter = null;
let waterGain = null, waterFilter = null, whiteNoiseBuf = null;
let ambientTimer = 1.5, bellTimer = 4, signalBeepTimer = 0, soundUpdateTimer = 0;
let lifeSoundTimer = 8, airBrakeCooldown = 0;
let soundBtnEl = null, soundWired = false;
const SCHOOL_BELL_NOTES = [659.25, 523.25, 587.33, 392.0, 392.0, 587.33, 659.25, 523.25]; // 미도레솔 솔레미도(딩동댕동)

function loadSoundPref() {
  try { soundOn = localStorage.getItem("roymaker-nb-sound") !== "0"; } catch (err) { soundOn = true; }
}
function audioReady() {
  return !!(audioCtx && soundOn && audioCtx.state === "running");
}
function ensureAudio() {
  if (audioCtx || !soundOn) return audioCtx;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return null;
  try { audioCtx = new AC(); } catch (err) { audioCtx = null; return null; }
  const ac = audioCtx;
  audioMaster = ac.createGain();
  audioMaster.gain.value = 0.8;
  audioMaster.connect(ac.destination);
  // 공용 화이트 노이즈 버퍼(버스 에어브레이크·하천 물결·급정거 마찰음에 재사용)
  const wLen = Math.floor(ac.sampleRate * 2);
  whiteNoiseBuf = ac.createBuffer(1, wLen, ac.sampleRate);
  const wData = whiteNoiseBuf.getChannelData(0);
  for (let i = 0; i < wLen; i++) wData[i] = Math.random() * 2 - 1;
  // 차 소리: 갈색 소음(낮은 소리가 많은 소음) 2초짜리를 되풀이 → 저역 필터 → 음량(차가 가까울수록 크게)
  const len = Math.floor(ac.sampleRate * 2);
  const buf = ac.createBuffer(1, len, ac.sampleRate);
  const data = buf.getChannelData(0);
  let last = 0;
  for (let i = 0; i < len; i++) {
    last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02;
    data[i] = last * 3.5;
  }
  const drift = data[len - 1] - data[0]; // 끝과 처음 값을 맞춰서 되풀이할 때 "딱" 소리가 안 나게
  for (let i = 0; i < len; i++) data[i] -= drift * (i / (len - 1));
  const noise = ac.createBufferSource();
  noise.buffer = buf;
  noise.loop = true;
  trafficFilter = ac.createBiquadFilter();
  trafficFilter.type = "lowpass";
  trafficFilter.frequency.value = 320;
  trafficGain = ac.createGain();
  trafficGain.gain.value = 0;
  noise.connect(trafficFilter).connect(trafficGain).connect(audioMaster);
  noise.start();
  // 하천·강변 물결·바람 소리: 갈색 소음 + 대역통과 필터 + 느린 파도 흔들림(강 근처에서만 은은하게 켜짐)
  const waterSrc = ac.createBufferSource();
  waterSrc.buffer = buf;
  waterSrc.loop = true;
  waterFilter = ac.createBiquadFilter();
  waterFilter.type = "bandpass";
  waterFilter.frequency.value = 620;
  waterFilter.Q.value = 0.9;
  const waterLfo = ac.createOscillator();
  waterLfo.frequency.value = 0.28;
  const waterLfoGain = ac.createGain();
  waterLfoGain.gain.value = 180;
  waterLfo.connect(waterLfoGain).connect(waterFilter.frequency);
  waterGain = ac.createGain();
  waterGain.gain.value = 0;
  waterSrc.connect(waterFilter).connect(waterGain).connect(audioMaster);
  waterSrc.start();
  waterLfo.start();
  // 오토바이 엔진: 톱니파 + 빠른 떨림 → 저역 필터 → 음량(가장 가까운 오토바이 거리·속도 따라)
  motoOsc = ac.createOscillator();
  motoOsc.type = "sawtooth";
  motoOsc.frequency.value = 80;
  const lfo = ac.createOscillator();
  lfo.frequency.value = 24;
  const lfoGain = ac.createGain();
  lfoGain.gain.value = 10;
  lfo.connect(lfoGain).connect(motoOsc.frequency);
  motoFilter = ac.createBiquadFilter();
  motoFilter.type = "lowpass";
  motoFilter.frequency.value = 650;
  motoGain = ac.createGain();
  motoGain.gain.value = 0;
  motoOsc.connect(motoFilter).connect(motoGain).connect(audioMaster);
  motoOsc.start();
  lfo.start();
  return audioCtx;
}
// 짧은 소리 하나: 주파수(끝 주파수로 미끄러짐), 파형, 시작 지연, 길이, 크기
function playTone({ freq, freqEnd = 0, type = "sine", start = 0, dur = 0.2, sustain = 0, gain = 0.2, attack = 0.005, filter = 0 }) {
  if (!audioReady()) return;
  const ac = audioCtx;
  const t0 = ac.currentTime + start;
  const osc = ac.createOscillator();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, t0);
  if (freqEnd) osc.frequency.exponentialRampToValueAtTime(freqEnd, t0 + dur);
  const g = ac.createGain();
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(Math.max(0.0002, gain), t0 + attack);
  if (sustain > 0) g.gain.setValueAtTime(Math.max(0.0002, gain), t0 + attack + sustain); // 바로 꺼지지 않고 한동안 그대로 울린다
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  let node = osc;
  if (filter) {
    const f = ac.createBiquadFilter();
    f.type = "lowpass";
    f.frequency.value = filter;
    node = node.connect(f);
  }
  node.connect(g).connect(audioMaster);
  osc.start(t0);
  osc.stop(t0 + dur + 0.05);
}
// 새소리는 "가끔 멀리서 들리는" 정도여야 한다 — 자주·크게 울면 금방 거슬린다(2026-12-08 사용자 지적).
function playBird(vol) {
  const base = 2300 + Math.random() * 1500;
  const n = 2 + Math.floor(Math.random() * 2);
  for (let k = 0; k < n; k++) {
    const f = base * (0.92 + Math.random() * 0.16);
    playTone({ freq: f, freqEnd: f * (1.25 + Math.random() * 0.3), start: k * (0.12 + Math.random() * 0.05), dur: 0.07 + Math.random() * 0.04, gain: 0.018 * vol, attack: 0.01 });
  }
}
function playCricket(vol) {
  const f = 4300 + Math.random() * 500;
  const chirps = 2 + Math.floor(Math.random() * 2);
  for (let c = 0; c < chirps; c++) {
    for (let p = 0; p < 3; p++) playTone({ freq: f, start: c * 0.34 + p * 0.045, dur: 0.035, gain: 0.025 * vol, attack: 0.004 });
  }
}
function playSchoolBell(vol) {
  SCHOOL_BELL_NOTES.forEach((f, k) => {
    const st = k * 0.6 + (k >= 4 ? 0.45 : 0);
    // 실로폰처럼: 기본음 + 위쪽 배음(2.76배·5.4배)이 빨리 사라진다
    playTone({ freq: f, start: st, dur: 1.5, gain: 0.11 * vol, attack: 0.004 });
    playTone({ freq: f * 2.76, start: st, dur: 0.5, gain: 0.03 * vol, attack: 0.002 });
    playTone({ freq: f * 5.4, start: st, dur: 0.2, gain: 0.012 * vol, attack: 0.002 });
  });
}
function playCrossBeep() {
  playTone({ freq: 1180, start: 0, dur: 0.08, gain: 0.06, type: "square", filter: 2600 });
  playTone({ freq: 880, start: 0.12, dur: 0.1, gain: 0.06, type: "square", filter: 2600 });
}
function playCrossTick() {
  playTone({ freq: 1500, start: 0, dur: 0.025, gain: 0.035, type: "square", filter: 3000 });
}
function playBusStopBell() {
  // 실제 버스 하차벨처럼 "삐ㅡ" 하고 2초 동안 길게 울린다
  playTone({ freq: 1046.5, start: 0, dur: 2, sustain: 1.85, attack: 0.03, gain: 0.08, type: "sine" });
}
function playBusAnnounceChime() {
  // 서울 시내버스 안내방송 전 짧은 2음 차임벨("딩-동")
  playTone({ freq: 880, start: 0, dur: 0.16, attack: 0.008, gain: 0.065, type: "sine" });
  playTone({ freq: 1760, start: 0, dur: 0.1, attack: 0.006, gain: 0.018, type: "sine" });
  playTone({ freq: 1174.66, start: 0.15, dur: 0.28, attack: 0.008, gain: 0.07, type: "sine" });
  playTone({ freq: 2349.32, start: 0.15, dur: 0.16, attack: 0.006, gain: 0.018, type: "sine" });
}
function playHorn(vol = 1) {
  [392, 494].forEach((f) => playTone({ freq: f, type: "square", dur: 0.5, gain: 0.07 * vol, attack: 0.012, filter: 1600 }));
}
function playEngineRev() {
  playTone({ freq: 70, freqEnd: 150, type: "sawtooth", dur: 0.7, gain: 0.07, attack: 0.05, filter: 500 });
}
// 서울 시내버스 정차 시 압축공기 에어브레이크("치이이익—") 및 출발 시 해제음("칙!")
function playBusAirBrake(car, isDepart = false) {
  if (!audioReady() || !whiteNoiseBuf || !character || !car) return;
  if (airBrakeCooldown > 0) return;
  const d = Math.hypot(car.x - character.position.x, car.z - character.position.z);
  const maxD = 16;
  if (d > maxD) return;
  const vol = Math.pow(1 - d / maxD, 1.5);
  airBrakeCooldown = 0.6;
  const ac = audioCtx;
  const t0 = ac.currentTime;
  const dur = isDepart ? 0.2 : 0.58;
  const src = ac.createBufferSource();
  src.buffer = whiteNoiseBuf;
  const bp = ac.createBiquadFilter();
  bp.type = "bandpass";
  bp.Q.value = isDepart ? 2.2 : 1.6;
  bp.frequency.setValueAtTime(isDepart ? 2400 : 2800, t0);
  bp.frequency.exponentialRampToValueAtTime(isDepart ? 1300 : 1150, t0 + dur);
  const g = ac.createGain();
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(Math.max(0.0002, (isDepart ? 0.055 : 0.085) * vol), t0 + 0.025);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  src.connect(bp).connect(g).connect(audioMaster);
  src.start(t0, Math.random() * 0.8);
  src.stop(t0 + dur + 0.04);
}
// 급정거 시 짧은 타이어 마찰음("끼익!")
function playTireScreech(vol = 0.7) {
  if (!audioReady() || !whiteNoiseBuf) return;
  const ac = audioCtx;
  const t0 = ac.currentTime;
  const dur = 0.24;
  const src = ac.createBufferSource();
  src.buffer = whiteNoiseBuf;
  const bp = ac.createBiquadFilter();
  bp.type = "bandpass";
  bp.Q.value = 8;
  bp.frequency.setValueAtTime(1450, t0);
  bp.frequency.exponentialRampToValueAtTime(920, t0 + dur);
  const g = ac.createGain();
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(Math.max(0.0002, 0.065 * vol), t0 + 0.02);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  src.connect(bp).connect(g).connect(audioMaster);
  src.start(t0, Math.random() * 0.8);
  src.stop(t0 + dur + 0.04);
}
// 하천·공원 자전거 맑은 벨소리("따르릉!")
function playBikeBell(vol = 0.7) {
  [0, 0.095].forEach((st) => {
    playTone({ freq: 2680, start: st, dur: 0.24, gain: 0.045 * vol, attack: 0.003, type: "sine" });
    playTone({ freq: 5360, start: st, dur: 0.12, gain: 0.015 * vol, attack: 0.002, type: "sine" });
  });
}
// 주택가·골목 멀리서 들리는 강아지 짖는 소리("멍-멍")
function playDogBark(vol = 0.6) {
  const base = 300 + Math.random() * 90;
  const n = Math.random() < 0.65 ? 2 : 1;
  for (let k = 0; k < n; k++) {
    const st = k * (0.22 + Math.random() * 0.07);
    playTone({ freq: base * 1.15, freqEnd: base * 0.68, type: "sawtooth", start: st, dur: 0.11, gain: 0.028 * vol, attack: 0.012, filter: 920 });
  }
}
// 여름 낮 공원·하천·주택가 은은한 매미 울음("매애앰—")
function playCicada(vol = 0.5) {
  if (!audioReady()) return;
  const ac = audioCtx;
  const t0 = ac.currentTime;
  const dur = 1.15;
  const osc = ac.createOscillator();
  osc.type = "triangle";
  osc.frequency.setValueAtTime(4150 + Math.random() * 350, t0);
  const am = ac.createOscillator();
  am.frequency.value = 18 + Math.random() * 6;
  const amGain = ac.createGain();
  amGain.gain.value = 0.006 * vol;
  const g = ac.createGain();
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(Math.max(0.0002, 0.011 * vol), t0 + 0.18);
  g.gain.setValueAtTime(Math.max(0.0002, 0.01 * vol), t0 + dur - 0.3);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  am.connect(amGain).connect(g.gain);
  osc.connect(g).connect(audioMaster);
  osc.start(t0); am.start(t0);
  osc.stop(t0 + dur + 0.05); am.stop(t0 + dur + 0.05);
}
// 캐릭터에서 가장 가까운 하천·수면까지 대략 거리(raw m)
function approxWaterDistRaw(wx, wz) {
  const rx = wx / WORLD_SCALE, rz = wz / WORLD_SCALE;
  if (inRiverArea(rx, rz)) return 0;
  let best = Infinity;
  for (let i = 0; i < waterZoneInfo.length; i++) {
    const poly = waterZoneInfo[i].poly;
    for (let k = 0; k < poly.length; k += 2) {
      const d = Math.hypot(poly[k][0] - rx, poly[k][1] - rz);
      if (d < best) best = d;
    }
  }
  return best;
}
function nearestPlaceDist(types, x, z) {
  let bd = Infinity;
  PLACES.forEach((p) => {
    if (types.includes(p.type)) bd = Math.min(bd, Math.hypot(p.x * WORLD_SCALE - x, p.z * WORLD_SCALE - z));
  });
  return bd;
}
// 캐릭터 가까이(횡단보도 앞에서 기다리거나 건너는 중) 신호 있는 횡단보도
function nearestSignalArm() {
  const px = character.position.x / WORLD_SCALE, pz = character.position.z / WORLD_SCALE;
  for (const arm of signalArms.values()) {
    if (arm.mid && arm.pedSignals === false) continue;
    const dx = px - arm.x, dz = pz - arm.z;
    if (Math.abs(dx * arm.hx + dz * arm.hz) <= arm.depth / 2 + 3 && Math.abs(dx * arm.rx + dz * arm.rz) <= arm.half + 5) return arm;
  }
  return null;
}
function updateSound(dt) {
  if (!audioReady() || !character) return;
  const cp = character.position;
  soundUpdateTimer += dt;
  ambientTimer -= dt;
  lifeSoundTimer -= dt;
  bellTimer -= dt;
  signalBeepTimer -= dt;
  airBrakeCooldown = Math.max(0, airBrakeCooldown - dt);
  if (soundUpdateTimer >= 0.1) {
    soundUpdateTimer = 0;
    let level = 0, motoBest = Infinity, motoSpeed = 0;
    cars.forEach((car) => {
      if (!car.active) return;
      const d = Math.hypot(car.x - cp.x, car.z - cp.z);
      if (car.type === "moto") {
        if (d < motoBest) { motoBest = d; motoSpeed = car.speed; }
        return;
      }
      const k = Math.max(0, 1 - d / 9);
      level += k * k * (0.35 + 0.65 * Math.min(1, car.speed / CAR_MAX_SPEED)) * (car.type === "bus" ? 1.5 : car.type === "truck" ? 1.2 : 1);
    });
    level = Math.min(1, level);
    const t = audioCtx.currentTime;
    trafficGain.gain.setTargetAtTime(0.025 + 0.3 * level, t, 0.25);
    trafficFilter.frequency.setTargetAtTime(240 + 520 * level, t, 0.25);
    const mk = motoBest < 11 ? Math.pow(1 - motoBest / 11, 2) : 0;
    motoGain.gain.setTargetAtTime(0.09 * mk, t, 0.15);
    motoOsc.frequency.setTargetAtTime(62 + 50 * Math.min(1, motoSpeed / MOTO_MAX_SPEED), t, 0.2);
    // 하천·강변 물결·바람 소리(강에서 65m raw 안쪽으로 다가갈수록 부드럽게 커짐)
    if (waterGain) {
      const wd = approxWaterDistRaw(cp.x, cp.z);
      const wk = wd < 65 ? Math.pow(1 - wd / 65, 1.4) : 0;
      waterGain.gain.setTargetAtTime(0.11 * wk, t, 0.45);
    }
  }
  if (ambientTimer <= 0) {
    const h = worldHour;
    if (h >= 5.5 && h < 18.5) { playBird(nightLevel > 0.5 ? 0.5 : 1); ambientTimer = 11 + Math.random() * 20; }
    else if (h >= 19.5 || h < 4.5) { playCricket(1); ambientTimer = 0.8 + Math.random() * 2.4; }
    else ambientTimer = 3;
  }
  // 장소별 동네 생활음(주택가 멀리서 강아지 짖는 소리 · 낮 공원/하천 매미 소리)
  if (lifeSoundTimer <= 0) {
    const h = worldHour;
    const wd = approxWaterDistRaw(cp.x, cp.z);
    const nearPark = nearestPlaceDist(["공원"], cp.x, cp.z) < 16;
    if ((wd < 70 || nearPark) && h >= 10 && h < 17.5 && Math.random() < 0.65) {
      playCicada(0.75);
      lifeSoundTimer = 22 + Math.random() * 24;
    } else if (h >= 7 && h < 22 && Math.random() < 0.55) {
      playDogBark(0.65);
      lifeSoundTimer = 32 + Math.random() * 36;
    } else {
      lifeSoundTimer = 14 + Math.random() * 14;
    }
  }
  if (bellTimer <= 0) {
    bellTimer = 5;
    if (worldHour >= 8 && worldHour < 17) {
      const d = nearestPlaceDist(["학교"], cp.x, cp.z);
      if (d < 24) { playSchoolBell(Math.max(0.25, 1 - d / 24)); bellTimer = 80 + Math.random() * 60; }
    }
  }
  if (signalBeepTimer <= 0) {
    const arm = nearestSignalArm();
    if (arm && armPedState(arm) === "G") { playCrossBeep(); signalBeepTimer = 0.7; }
    else if (arm) { playCrossTick(); signalBeepTimer = 1.15; }
    else signalBeepTimer = 0.4;
  }
}
// ── 계절별 3D 모험 OST + 친구 이벤트 funny BGM ──
const BGM_SEASON_FILES = {
  spring: "sound/ost_spring.m4a",
  summer: "sound/ost_summer.m4a",
  autumn: "sound/ost_fall.m4a",
  fall: "sound/ost_fall.m4a",
  winter: "sound/ost_winter.m4a",
};
const BGM_FUNNY_FILE = "sound/ost_funny.m4a";
const AUDIO_VOL_KEY = "roymaker-audio-volumes-v1";
let bgmAudio = null;
let bgmMode = "ost"; // "ost" | "funny"
let bgmCurrentSrc = "";
let audioVols = { master: 100, bgm: 60, sfx: 80 };

function loadAudioVolumes() {
  try {
    const raw = localStorage.getItem(AUDIO_VOL_KEY);
    if (!raw) return;
    const p = JSON.parse(raw);
    if (typeof p.master === "number") audioVols.master = Math.max(0, Math.min(100, p.master));
    if (typeof p.bgm === "number") audioVols.bgm = Math.max(0, Math.min(100, p.bgm));
    if (typeof p.sfx === "number") audioVols.sfx = Math.max(0, Math.min(100, p.sfx));
  } catch (err) { /* ignore */ }
}

function applyAudioVolumes() {
  const m = audioVols.master / 100;
  const b = (audioVols.bgm / 100) * 0.5;
  const s = audioVols.sfx / 100;
  if (bgmAudio) bgmAudio.volume = Math.max(0, Math.min(1, m * b));
  if (audioMaster && audioCtx) {
    audioMaster.gain.setTargetAtTime(Math.max(0, Math.min(1, m * s)), audioCtx.currentTime, 0.03);
  }
}

window.set3DAudioVolumes = function set3DAudioVolumes(vols) {
  if (!vols) return;
  if (typeof vols.master === "number") audioVols.master = Math.max(0, Math.min(100, vols.master));
  if (typeof vols.bgm === "number") audioVols.bgm = Math.max(0, Math.min(100, vols.bgm));
  if (typeof vols.sfx === "number") audioVols.sfx = Math.max(0, Math.min(100, vols.sfx));
  applyAudioVolumes();
};

function desiredBgmSrc() {
  if (bgmMode === "funny") return BGM_FUNNY_FILE;
  const season = window.getAdventureStatContext?.()?.season || "spring";
  return BGM_SEASON_FILES[season] || BGM_SEASON_FILES.spring;
}

function pauseNeighborhoodBgm() {
  if (bgmAudio && !bgmAudio.paused) {
    try { bgmAudio.pause(); } catch (err) { /* ignore */ }
  }
}

function syncNeighborhoodBgm() {
  if (!soundOn || document.hidden || !rafId || !isNeighborhoodViewActive() || document.body.classList.contains("travel-fullscreen")) {
    pauseNeighborhoodBgm();
    return;
  }
  loadAudioVolumes();
  const src = desiredBgmSrc();
  if (!bgmAudio) {
    bgmAudio = new Audio();
    bgmAudio.loop = true;
  }
  applyAudioVolumes();
  if (bgmCurrentSrc !== src) {
    bgmCurrentSrc = src;
    bgmAudio.src = src;
    bgmAudio.currentTime = 0;
  }
  if (bgmAudio.paused) {
    bgmAudio.play().catch(() => {});
  }
}

window.set3DBgmMode = function set3DBgmMode(mode) {
  bgmMode = mode === "funny" ? "funny" : "ost";
  syncNeighborhoodBgm();
};

function updateSoundBtn() {
  if (!soundBtnEl) return;
  soundBtnEl.textContent = soundOn ? "🔊 소리" : "🔇 소리";
  soundBtnEl.setAttribute("aria-pressed", soundOn ? "true" : "false");
  soundBtnEl.title = soundOn ? "동네 소리 끄기" : "동네 소리 켜기";
}
function setSoundOn(on) {
  soundOn = on;
  try { localStorage.setItem("roymaker-nb-sound", on ? "1" : "0"); } catch (err) { /* 저장 못 해도 괜찮다 */ }
  if (on) {
    ensureAudio();
    audioCtx?.resume?.();
    syncNeighborhoodBgm();
  } else {
    audioCtx?.suspend?.();
    stopBusAnnouncement();
    pauseNeighborhoodBgm();
  }
  window.syncMainBgm?.();
  updateSoundBtn();
}
function resumeSoundIfOn() {
  if (!soundOn || document.hidden) return;
  ensureAudio();
  if (audioCtx && audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
  syncNeighborhoodBgm();
}
function wireSoundControls() {
  soundBtnEl = document.getElementById("neighborhood3d-sound-btn");
  if (soundWired) return;
  soundWired = true;
  loadSoundPref();
  if (soundBtnEl) {
    soundBtnEl.hidden = false;
    soundBtnEl.addEventListener("click", () => {
      setSoundOn(!soundOn);
      soundBtnEl.blur();
    });
    updateSoundBtn();
  }
  // 브라우저는 화면을 한 번 눌러야 소리를 낼 수 있게 한다 — 거리 모험에서 누르거나 키를 누를 때 깨운다
  const wake = () => { if (rafId && isNeighborhoodViewActive()) resumeSoundIfOn(); };
  wrapEl?.addEventListener("pointerdown", wake);
  window.addEventListener("keydown", wake);
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      stopBusAnnouncement();
      pauseNeighborhoodBgm();
      if (audioCtx) audioCtx.suspend().catch(() => {});
    } else if (rafId && isNeighborhoodViewActive()) {
      resumeSoundIfOn();
    }
  });
  resumeSoundIfOn();
}

// ════════════════════════════════════════════════════════════════════════════
// ── 성능 도우미 ──
// · 화면 해상도 자동 조절: 2초마다 FPS를 재서 40 아래면 해상도 배율을 0.25씩 낮추고(최저 1배),
//   57 넘게 여유가 3번 이어지면 다시 올린다(최대 1.5배).
// · FPS 표시: 주소 끝에 ?fps 를 붙이면(예: index.html?fps) 화면 구석에 FPS·드로우콜·삼각형 수가 뜬다.
// ════════════════════════════════════════════════════════════════════════════
const PERF_MAX_PIXEL_RATIO = 1.5;
let perfFrames = 0, perfTime = 0, perfGoodStreak = 0, perfPixelRatio = 1;
let fpsEl = null;
function initPerformanceHelpers() {
  perfPixelRatio = Math.min(window.devicePixelRatio || 1, PERF_MAX_PIXEL_RATIO);
  const wantFps = /[?&]fps\b/.test(location.search) || (() => { try { return localStorage.getItem("roymaker-fps") === "1"; } catch (err) { return false; } })();
  if (wantFps && wrapEl && !fpsEl) {
    fpsEl = document.createElement("div");
    fpsEl.style.cssText = "position:absolute; left:8px; bottom:8px; z-index:5; background:rgba(0,0,0,.6); color:#fff; font:12px/1.4 monospace; padding:4px 8px; border-radius:6px; pointer-events:none; white-space:pre;";
    wrapEl.appendChild(fpsEl);
  }
}
function updatePerformance(dt) {
  perfFrames++;
  perfTime += dt;
  if (perfTime < 2) return;
  const fps = perfFrames / perfTime;
  perfFrames = 0;
  perfTime = 0;
  const maxPR = Math.min(window.devicePixelRatio || 1, PERF_MAX_PIXEL_RATIO);
  if (fps < 40 && perfPixelRatio > 1) {
    perfPixelRatio = Math.max(1, perfPixelRatio - 0.25);
    renderer.setPixelRatio(perfPixelRatio);
    resize();
    perfGoodStreak = 0;
  } else if (fps > 57 && perfPixelRatio < maxPR) {
    perfGoodStreak++;
    if (perfGoodStreak >= 3) {
      perfPixelRatio = Math.min(maxPR, perfPixelRatio + 0.25);
      renderer.setPixelRatio(perfPixelRatio);
      resize();
      perfGoodStreak = 0;
    }
  } else {
    perfGoodStreak = 0;
  }
  if (fpsEl) {
    const info = renderer.info.render;
    const activeCars = cars.filter((c) => c.active).length;
    const activePeds = peds.filter((p) => p.active).length;
    fpsEl.textContent = `FPS ${fps.toFixed(0)} · 해상도 ${perfPixelRatio.toFixed(2)}x\n드로우콜 ${info.calls} · 삼각형 ${(info.triangles / 1000).toFixed(0)}k\n차 ${activeCars} · 행인 ${activePeds}`;
  }
}

// 그림자: 태양 그림자 범위를 캐릭터 주변(±SHADOW_HALF)으로 좁혀서 따라다니게 한다 — 같은 맵으로 훨씬 선명.
// 그림자 맵 한 칸 단위로 맞춰 움직여서 걸을 때 그림자 가장자리가 지글거리지 않게 한다.
// (2026-11-28: 40 → 20 — 아파트 단지처럼 건물이 빽빽한 곳에서 그림자 카메라 시야 안에 들어오는
// 건물 수 자체가 줄어 드로우콜이 크게 줄고, 같은 256 맵을 더 좁은 범위에 써서 더 또렷해진다.)
const SHADOW_HALF = 20;
const SUN_OFFSET = new THREE.Vector3(20, 30, 15); // 시간대(applyTimeOfDay)에 따라 해·달 방향으로 바뀐다
let sunLight = null;
function updateSunFollow() {
  if (!sunLight || !character) return;
  const texel = (SHADOW_HALF * 2) / sunLight.shadow.mapSize.x;
  const tx = Math.round(character.position.x / texel) * texel;
  const tz = Math.round(character.position.z / texel) * texel;
  const ty = character.position.y; // 실제 지형에서 높은 곳에 가도 그림자 범위가 따라오게
  sunLight.target.position.set(tx, ty, tz);
  sunLight.position.set(tx + SUN_OFFSET.x, ty + SUN_OFFSET.y, tz + SUN_OFFSET.z);
  sunLight.target.updateMatrixWorld();
}

// 한 번 만들고 움직이지 않는 것들(도로·보도·나무·가로등·신호등 등)은 매 프레임 위치 계산을 건너뛰게 고정한다
function freezeStaticObjects(objects) {
  objects.forEach((obj) => obj.traverse((o) => {
    o.matrixAutoUpdate = false;
    o.updateMatrix();
  }));
}

async function initNeighborhood3D() {
  canvasEl = document.getElementById("neighborhood3d-canvas");
  loadingEl = document.getElementById("neighborhood3d-loading");
  danceBtnEl = document.getElementById("neighborhood3d-dance-btn");
  walkBtnEl = document.getElementById("neighborhood3d-walk-btn");
  runBtnEl = document.getElementById("neighborhood3d-run-btn");
  jumpBtnEl = document.getElementById("neighborhood3d-jump-btn");
  momBtnEl = document.getElementById("neighborhood3d-mom-btn");
  phone3dBtnEl = document.getElementById("neighborhood3d-phone-btn");
  const photoBtnEl = document.getElementById("neighborhood3d-photo-btn");
  if (photoBtnEl && !photoBtnEl.dataset.wired) {
    photoBtnEl.dataset.wired = "1";
    photoBtnEl.hidden = false;
    photoBtnEl.addEventListener("click", () => {
      photoBtnEl.blur();
      takePhoto3D();
    });
  }
  flyGroupEl = document.getElementById("neighborhood3d-fly-group");
  flyBtnEl = document.getElementById("neighborhood3d-fly-btn");
  flyAltEl = document.getElementById("neighborhood3d-fly-alt");
  flyUpBtnEl = document.getElementById("neighborhood3d-fly-up");
  flyDownBtnEl = document.getElementById("neighborhood3d-fly-down");
  flyLandBtnEl = document.getElementById("neighborhood3d-fly-land");
  initAnimTestControls();
  busStopBtnEl = document.getElementById("neighborhood3d-busstop-btn");
  ledEl = document.getElementById("neighborhood3d-led");
  ledRouteEl = document.getElementById("neighborhood3d-led-route");
  ledCurrentEl = document.getElementById("neighborhood3d-led-current");
  ledNextEl = document.getElementById("neighborhood3d-led-next");
  busStopPopupEl = document.getElementById("neighborhood3d-busstop-popup");
  hudEl = document.getElementById("neighborhood3d-hud");
  goalHudEl = document.getElementById("neighborhood3d-goal-hud");
  toastEl = document.getElementById("neighborhood3d-toast");
  bottomToastEl = document.getElementById("neighborhood3d-bottom-toast");
  busViewGroupEl = document.getElementById("neighborhood3d-busview-group");
  busSpeedGroupEl = document.getElementById("neighborhood3d-bus-speed-group");
  busVoiceBtnEl = document.getElementById("neighborhood3d-bus-voice-btn");
  loadBusVoicePref();
  updateBusVoiceBtn();
  resetBtnEl = document.getElementById("neighborhood3d-reset-btn");
  dpadEl = document.getElementById("neighborhood3d-dpad");
  joystickEl = document.getElementById("neighborhood3d-joystick");
  joystickKnobEl = joystickEl?.querySelector(".neighborhood3d-joystick-knob") || null;
  wrapEl = document.getElementById("neighborhood3d-wrap");
  fullscreenBtnEl = document.getElementById("neighborhood3d-fullscreen-btn");
  exitFullscreenBtnEl = document.getElementById("neighborhood3d-exit-fullscreen-btn");
  topZoneEl = document.getElementById("neighborhood3d-top-zone");
  if (!canvasEl || ready || loading) {
    resize();
    if (ready && !rafId) {
      updateHud();
      syncRunLockState(false);
      syncFlyControls();
      animate();
      resumeSoundIfOn();
    }
    return;
  }
  loading = true;
  try {
    renderer = new THREE.WebGLRenderer({ canvas: canvasEl, antialias: true });
    // 화면 밀도가 큰 폰·폴드는 픽셀 수가 많아서 GPU가 힘들다 — 1.5배까지만 그리고 나머지는 늘려서 보여준다
    // (눈으로 보기엔 거의 차이가 없고, 픽셀 수는 크게 줄어든다)
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
    // 톤매핑: 그냥 두면(NoToneMapping) 밝은 곳이 하얗게 뭉개지고 전체가 플라스틱처럼 보인다.
    // ACES는 밝은 쪽을 부드럽게 눌러 사진처럼 차분해지는데 전체가 조금 어두워지므로 노출로 되민다.
    // 공짜다(픽셀당 산술 몇 번).
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.15;
    initPerformanceHelpers();
    renderer.shadowMap.enabled = true;
    clock = new THREE.Clock();
    preloadCharacter().catch(() => {}); // 실패는 loadCharacter에서 다시 드러난다
    await buildStaticScene();
    // [임시 디버그 — GLB 지형 실험 끝나면 지울 것] 브라우저 콘솔에서 바로 scene·camera를 들여다보려고
    window.__nbDebug = {
      scene, camera, renderer, getTerrainY, groundHeightAt, keys,
      getCharacter: () => character,
      // GLB 윗면 밟기 점검용 — 지형 높이와 "실제로 밟는 높이"가 어떻게 다른지 본다
      getWalkSurface: (x, z, refY = null) => walkSurfaceAt(x, z, refY),
      getGlbTop: (x, z, refY, reach = TERRAIN_STEP_MAX) => (glbSurface ? glbSurface.topAt(x, z, refY, reach) : null),
      getFootRaw: () => royFootRaw,
      // 🛠 운영자모드 벽타기 점검용
      setAdminMode: (on) => { adminMode = !!on; },
      getClimbState: () => (royClimb ? { ...royClimb } : null),
      tryClimbUp: (dx, dz) => startWallClimbUp(dx, dz),
      getKnockdown: () => knockdownState,
      isWalkBlocked: (x, z) => walkBlockedAt(x, z),
      getMom: () => mom,
      getSidewalkTaperSpots: () => sidewalkTaperSpots.slice(),
      // 행인 횡단 상태(작은 길 무단 횡단 점검용)
      getPedCrossStats: () => ({
        crossings: pedCrossings.length, free: pedCrossings.filter((c) => c.free).length,
        waiting: peds.filter((p) => p.active && p.state === "waitCrosswalk").length,
        crossing: peds.filter((p) => p.active && p.state === "crossRoad").length,
        freeCrossing: peds.filter((p) => p.active && p.state === "crossRoad" && p.crossing?.free).map((p) => [+(p.x / WORLD_SCALE).toFixed(1), +(p.z / WORLD_SCALE).toFixed(1)]),
      }),
      getCameraState: () => ({ yaw: camYaw, pitch: camPitch, distance: camDistance }),
      getJumpState: () => ({ jumping, jumpVelY }),
      getFlyState: () => ({ flyMode, flyAltitude, speedMult: flySpeedMult, moveMode, canUse: canUseFlyMode() }),
      setFlyMode,
      setFlySpeedMult,
      rawToLatLng,
      toggleFly: () => setFlyMode(!flyMode),
      getGeumbukCrowd: () => gbCrowd,
      // 하천·공원 자전거 — 땅에 붙어 달리는지 본다(공원 둘레길은 높이 정보가 없어 지형을 따라가야 한다)
      getBikes: () => bikes.filter((b) => b.active).map((b) => ({
        kind: b.path?.kind, x: +b.x.toFixed(2), z: +b.z.toFixed(2),
        y: +(b.y ?? 0).toFixed(3), 지형: +groundHeightAt(b.x, b.z).toFixed(3),
        뜬높이: +((b.y ?? 0) - groundHeightAt(b.x, b.z)).toFixed(3),
      })),
      // 🎬 동작 테스트 점검용 — 부른 사람들이 따라오는지, 다 같이 같은 동작을 하는지 본다
      getAnimTest: () => ({
        count: animTestChars.length,
        pose: animTestPose,
        royPose: animTestRoyPose,
        royClip: currentAction?.getClip?.()?.name ?? null,
        royMoving: characterMoving,
        chars: animTestChars.map((c) => ({
          label: c.label, playing: c.playing, moving: !!c.follow?.moving, running: !!c.follow?.running,
          // 재생 시간 — 이 값이 안 늘면 매 프레임 0으로 되돌아가 "첫 포즈에서 멈춘" 상태다
          t: +(c.actions[c.playing]?.time ?? 0).toFixed(2),
          pos: [+c.root.position.x.toFixed(2), +c.root.position.z.toFixed(2)],
        })),
      }),
      callAnimTestPerson: (needle) => loadAnimTestCsv().then(({ people }) => {
        const p = people.find((x) => x.glb === needle || x.label.includes(needle));
        if (p) summonAnimTestChar(p);
        return p ? p.label : null;
      }),
      setAnimTestMove: (needle) => loadAnimTestCsv().then(({ moves }) => {
        const m = moves.find((x) => x.clip === needle || x.name === needle);
        if (m) setAnimTestPose(m);
        return m ? `${m.name}(${m.clip}) 묶음${m.pack}` : null;
      }),
      clearAnimTest: () => clearAnimTestChars(),
      // 길 잃은 아이(재이)·산타카리나 점검용 — 명세서 §13-5·§13-6
      getLostChild: () => (jaei ? {
        state: jaei.state, home: jaei.home?.name ?? null, skipDay: jaeiSkipDay,
        visible: jaei.root.visible, clip: jaei.playing, cry: !!jaeiCry?.visible, height: jaei.height,
        cryPos: jaeiCry ? [jaeiCry.position.x, jaeiCry.position.y, jaeiCry.position.z] : null, y: jaei.root.position.y,
        mom: jaeiMom ? { visible: jaeiMom.root.visible, clip: jaeiMom.playing } : null,
        pos: [jaei.root.position.x, jaei.root.position.z],
      } : null),
      getKarina: () => (karina ? {
        visible: karina.root.visible, clip: karina.playing, onPath: !!karina.path,
        pos: [karina.root.position.x, karina.root.position.z],
      } : null),
      // 재이를 바로 눈앞에 세워 점검한다(실제 플레이에선 쓰지 않는다)
      spawnLostChildHere: () => {
        if (!jaei || !character) return false;
        const cp = character.position;
        const home = pickJaeiHome(cp.x, cp.z);
        if (!home) return false;
        const x = cp.x + Math.sin(character.rotation.y) * 2.0;
        const z = cp.z + Math.cos(character.rotation.y) * 2.0;
        placeJaeiAt(x, z, home);
        return home.name;
      },
      // 길에서 친구 만나기 점검용 — 가장 가까운 어린이 행인을 바로 친구로 만든다
      getStreetFriend: () => (streetFriend ? {
        state: streetFriend.state, name: streetFriend.name, park: streetFriend.park?.name ?? null,
        file: streetFriend.file, charVisible: !!streetFriend.char?.root.visible, clip: streetFriend.char?.playing ?? null,
        royClip: Object.keys(actions).find((k) => actions[k] === currentAction) ?? null,
      } : null),
      meetStreetFriendHere: () => {
        if (!character || streetFriend) return false;
        const cp = character.position;
        const slot = pedModelPool.filter((s) => s.ped?.active && friendGenderOfFile(s.file))
          .sort((a, b) => Math.hypot(a.ped.x - cp.x, a.ped.z - cp.z) - Math.hypot(b.ped.x - cp.x, b.ped.z - cp.z))[0];
        if (!slot) return false;
        startStreetFriendTalk(slot);
        return slot.file;
      },
      setHour: (h) => setWorldHour(h, false),
      getWorldHour: () => worldHour,
      getBusSpeedMultiplier: () => busSpeedMultiplier,
      THREE,
      terrainTriIndex: () => terrainTriIndex,
      getBusRoutes: () => busRoutes,
      getCars: () => cars,
      getBusStopById: () => busStopById,
      showBusLed,
      blockedByFence,
      fenceHitMoving, // 점검용: 지나간 선분이 울타리를 가로질렀는지
      getFallenFriend: () => (fallenFriend ? {
        state: fallenFriend.state, name: fallenFriend.name, pose: fallenFriend.pose,
        home: fallenFriend.home?.name, idleSec: +(fallenFriend.idleSec ?? 0).toFixed(1),
        clip: fallenFriend.char?.playing, royClip: currentAction?.getClip?.()?.name ?? null,
        gap: fallenFriend.char ? +Math.hypot(fallenFriend.char.root.position.x - character.position.x,
          fallenFriend.char.root.position.z - character.position.z).toFixed(2) : null,
      } : null),
      // 눈앞에 바로 눕혀서 점검한다(실제 플레이에선 행인이 무작위로 눕는다)
      startFallenFriendHere: () => {
        const slot = pedModelPool.find((s) => friendGenderOfFile(s.file));
        if (!slot || !character) return null;
        fallenFriendCd = 0;
        const cp = character.position;
        const ped = slot.ped || { x: cp.x, z: cp.z, kid: true, active: true };
        ped.x = cp.x + Math.sin(character.rotation.y) * (FALLEN_TALK_RADIUS * 0.8);
        ped.z = cp.z + Math.cos(character.rotation.y) * (FALLEN_TALK_RADIUS * 0.8);
        layDownFallenFriend(slot, ped);
        return fallenFriend ? fallenFriend.home.name : null;
      },
      getFenceColliders: () => FENCE_COLLIDERS,
      getParkHillsWalkHeightAt: (x, z) => parkHillsWalkHeightAt(x, z),
      getBusFlowState: () => busFlowState,
      // 렌더링 없이 교통·신호만 빠르게 돌려 탑승 중 진행방향·정차 흐름을 검사한다(버스 회전 버그 추적용)
      simulateCars: (steps, dt) => {
        const out = [];
        for (let i = 0; i < steps; i++) {
          updateSignals(dt);
          updateCars(dt);
          const car = busFlowState?.car;
          if (car) out.push({
            i, mode: car.mode, seg: car.seg, s: +car.s.toFixed(2), dir: car.dir, speed: +car.speed.toFixed(2),
            heading: +(Math.atan2(car.fx, car.fz) * 180 / Math.PI).toFixed(1),
          });
        }
        return out;
      },
      getBusViewMode: () => busViewMode,
      setBusViewMode,
      pressBusStopBell,
      getLocalTriggerZones: () => build3DTriggerZones(),
      getRemoteGateZones: () => buildRemoteGateZones(),
      getNpcCounts: () => ({
        coins: items.length,
        bullies: enemies.filter((e) => !e.defeated).length,
        strangers: strangers.filter((s) => !s.encountered).length,
        friends: friends.filter((f) => !f.met).length,
      }),
    };
    await loadCharacter();
    // 113동 중 북서쪽으로 뻗은 날개(WingA)가 건물 중심 쪽(동)·북쪽 모서리에서 북동쪽을 보고
    // 있는 1-2호 출입구 앞 — 실제 모델(place_금파힐113.glb)을 rotationDeg(67.4°) 그대로 적용해
    // 불러온 뒤 그 날개의 월드 좌표 바운딩박스 모서리를 구해서(2026-11-21), 거기서 북동쪽으로
    // 3m 더 나가 선 자리다.
    character.position.set(1.3, groundHeightAt(1.3, -1.31), -1.31);
    playAction("Idle_02");
    wireOrbitControls();
    wireDpad();
    // 버튼이 클릭 뒤에도 포커스를 들고 있으면, 스페이스바(점프)를 눌렀을 때 그 버튼이
    // 다시 눌리는 것으로 처리돼 버린다 — 눌린 직후 바로 포커스를 뺀다
    [danceBtnEl, walkBtnEl, runBtnEl, jumpBtnEl, momBtnEl, resetBtnEl, flyBtnEl].forEach((btn) => {
      btn?.addEventListener("click", () => btn.blur());
    });
    danceBtnEl?.addEventListener("click", onDanceClick);
    walkBtnEl?.addEventListener("click", () => {
      if (knockdownState) {
        triggerStandUp();
        return;
      }
      setMoveMode("walk");
    });
    runBtnEl?.addEventListener("click", () => setMoveMode("run"));
    jumpBtnEl?.addEventListener("pointerdown", (ev) => {
      ev.preventDefault();
      jumpBtnEl.blur();
      if (flyMode) {
        flyAscend = true;
        flyUpBtnEl?.classList.add("pressed");
        return;
      }
      triggerJump();
    });
    ["pointerup", "pointerleave", "pointercancel"].forEach((evt) => {
      jumpBtnEl?.addEventListener(evt, () => {
        if (flyMode) {
          flyAscend = false;
          flyUpBtnEl?.classList.remove("pressed");
        }
      });
    });
    jumpBtnEl?.addEventListener("click", (ev) => {
      if (ev.detail === 0) triggerJump();
    });
    momBtnEl?.addEventListener("click", onMomClick);
    phone3dBtnEl?.addEventListener("click", () => {
      phone3dBtnEl.blur();
      window.open3DPhone?.();
    });
    flyBtnEl?.addEventListener("click", () => {
      flyBtnEl.blur();
      setFlyMode(!flyMode);
    });
    const wireFlyAltBtn = (btn, setFlag) => {
      if (!btn) return;
      btn.addEventListener("pointerdown", (ev) => {
        ev.preventDefault();
        btn.blur();
        if (!flyMode) return;
        setFlag(true);
        btn.classList.add("pressed");
      });
      ["pointerup", "pointerleave", "pointercancel"].forEach((evt) => {
        btn.addEventListener(evt, () => {
          setFlag(false);
          btn.classList.remove("pressed");
        });
      });
    };
    wireFlyAltBtn(flyUpBtnEl, (v) => { flyAscend = v; });
    wireFlyAltBtn(flyDownBtnEl, (v) => { flyDescend = v; });
    flyAltEl?.querySelectorAll("[data-flyspeed]").forEach((btn) => {
      btn.addEventListener("click", () => {
        btn.blur();
        setFlySpeedMult(Number(btn.dataset.flyspeed));
      });
    });
    flyLandBtnEl?.addEventListener("click", () => {
      flyLandBtnEl.blur();
      setFlyMode(false);
    });
    busStopBtnEl?.addEventListener("click", () => {
      busStopBtnEl.blur();
      pressBusStopBell();
    });
    busViewGroupEl?.querySelectorAll("[data-busview]").forEach((btn) => {
      btn.addEventListener("click", () => {
        btn.blur();
        setBusViewMode(btn.dataset.busview);
      });
    });
    busVoiceBtnEl?.addEventListener("click", () => {
      busVoiceBtnEl.blur();
      setBusVoiceOn(!busVoiceOn);
    });
    busSpeedGroupEl?.querySelectorAll("[data-busspeed]").forEach((btn) => {
      btn.addEventListener("click", () => {
        btn.blur();
        const mult = Number(btn.dataset.busspeed);
        if (mult <= 2) unlockBusSpeech();
        setBusSpeedMultiplier(mult);
      });
    });
    resetBtnEl?.addEventListener("click", startAdventure);
    fullscreenBtnEl?.addEventListener("click", requestWrapFullscreen);
    exitFullscreenBtnEl?.addEventListener("click", exitWrapFullscreen);
    topZoneEl?.addEventListener("pointerdown", () => {
      if (isWrapFullscreen()) showExitFullscreenBtnTemporarily();
    });
    loadSavedHour();
    const initClockMin = pendingClockMin ?? window.getAdventureStatContext?.()?.clockMin;
    if (Number.isFinite(initClockMin)) worldHour = ((initClockMin / 60) % 24 + 24) % 24;
    pendingClockMin = null;
    wireTimeControls();
    applyTimeOfDay();
    wireSoundControls();
    startAdventure();
    syncRunLockState(false);
    [danceBtnEl, walkBtnEl, runBtnEl, jumpBtnEl, momBtnEl, phone3dBtnEl, hudEl, dpadEl].forEach((el) => {
      if (el) el.hidden = false;
    });
    if (currentErrand && phone3dBtnEl) phone3dBtnEl.hidden = true;
    if (loadingEl) loadingEl.hidden = true;
    ready = true;
    syncFlyControls();
    if (new URLSearchParams(location.search).has("fly") && canUseFlyMode()) {
      setFlyMode(true);
    }
    initBuildingHeightTuner();
    resize();
    animate();
  } catch (err) {
    console.warn("거리 모험을 불러오지 못했다", err);
    if (loadingEl) loadingEl.textContent = "불러오지 못했어요. 인터넷 연결을 확인해 주세요.";
  } finally {
    loading = false;
  }
}

// ── 3D 실시간 건물 높이(y) 미세 조절 도구 (Shift+H 또는 URL ?tune=1 로 열기) ──
// 평소 게임 화면은 가리지 않고 숨겨 두었다가, 건물 1층(y=0) 높이를 3D로 보며
// ±0.1m / ±0.5m / ±1m 단위로 조절한 뒤 map_editor.html · map_data.js에 넣을 y값을 복사한다.
let heightTunerInited = false;
function initBuildingHeightTuner() {
  if (heightTunerInited) return;
  heightTunerInited = true;
  const edited = new Map(); // id -> { name, y }
  let panel = null;
  let selEl = null;
  let valEl = null;
  let statusEl = null;
  let open = false;

  const round2 = (v) => Math.round(v * 100) / 100;
  const sortedEntries = () => {
    const cx = character ? character.position.x : 0;
    const cz = character ? character.position.z : 0;
    return modelStreamEntries
      .filter((e) => e.place?.model && !isParkHillsCommunityBaseModel(e.place))
      .map((e) => ({ e, d: Math.hypot(e.px - cx, e.pz - cz) / WORLD_SCALE }))
      .sort((a, b) => a.d - b.d);
  };
  const currentEntry = () => {
    if (!selEl) return null;
    const id = Number(selEl.value);
    return modelStreamEntries.find((e) => e.place.id === id) || null;
  };
  const updateDisplay = () => {
    const entry = currentEntry();
    if (!entry || !valEl) return;
    const yRaw = round2(entry.place.y || 0);
    const baseRaw = round2((entry.autoBaseY ?? (entry.group.position.y - entry.groundY)) / WORLD_SCALE);
    valEl.textContent = `y: ${yRaw >= 0 ? "+" : ""}${yRaw.toFixed(2)} m  (1층 고도 ${(baseRaw + yRaw).toFixed(2)} m)`;
  };
  const refreshList = (pickNearest = false) => {
    if (!selEl) return;
    const prevId = selEl.value;
    const list = sortedEntries();
    selEl.innerHTML = "";
    list.forEach(({ e, d }) => {
      const opt = document.createElement("option");
      opt.value = String(e.place.id);
      const yTag = e.place.y ? ` [y:${e.place.y > 0 ? "+" : ""}${e.place.y}]` : "";
      opt.textContent = `[${e.place.id}] ${e.place.name} (${Math.round(d)}m)${yTag}`;
      selEl.appendChild(opt);
    });
    if (!pickNearest && prevId && list.some(({ e }) => String(e.place.id) === prevId)) {
      selEl.value = prevId;
    } else if (list.length) {
      selEl.value = String(list[0].e.place.id);
    }
    updateDisplay();
  };
  const applyDelta = (delta) => {
    const entry = currentEntry();
    if (!entry) return;
    const nextY = delta === 0 ? 0 : round2((entry.place.y || 0) + delta);
    if (entry.autoBaseY == null) entry.autoBaseY = entry.group.position.y - (entry.groundY || 0);
    entry.place.y = nextY;
    entry.groundY = nextY * WORLD_SCALE;
    entry.group.position.y = entry.autoBaseY + entry.groundY;
    entry.group.updateMatrixWorld(true);
    if (nextY === 0) edited.delete(entry.place.id);
    else edited.set(entry.place.id, { name: entry.place.name, y: nextY });
    refreshList(false);
    if (statusEl) statusEl.textContent = `${entry.place.name} → y: ${nextY}m 적용됨`;
  };
  const ensurePanel = () => {
    if (panel) return;
    panel = document.createElement("div");
    panel.style.cssText = [
      "position:fixed", "top:58px", "right:12px", "z-index:9999", "width:290px",
      "background:rgba(20,24,31,0.92)", "color:#edf1f7", "border:1px solid rgba(255,255,255,0.16)",
      "border-radius:12px", "padding:10px 12px", "font:12px/1.45 -apple-system,BlinkMacSystemFont,sans-serif",
      "box-shadow:0 8px 24px rgba(0,0,0,0.42)", "backdrop-filter:blur(8px)", "display:none",
    ].join(";");
    panel.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <strong style="font-size:13px;">🏢 건물 높이(y) 실시간 조절</strong>
        <button data-act="close" style="background:none;border:none;color:#9aa4b2;font-size:15px;cursor:pointer;padding:0 4px;">✕</button>
      </div>
      <div style="display:flex;gap:4px;margin-bottom:6px;">
        <select data-el="sel" style="flex:1;min-width:0;background:#131720;color:#eef2f7;border:1px solid #394150;border-radius:6px;padding:4px 6px;font-size:12px;"></select>
        <button data-act="nearest" title="가장 가까운 건물 선택" style="background:#2a3242;color:#e8edf5;border:1px solid #414b5e;border-radius:6px;padding:4px 7px;font-size:11px;cursor:pointer;white-space:nowrap;">가까운</button>
      </div>
      <div data-el="val" style="font-family:monospace;font-size:12px;color:#93c5fd;margin-bottom:6px;"></div>
      <div data-el="btns" style="display:grid;grid-template-columns:repeat(7,1fr);gap:3px;margin-bottom:7px;"></div>
      <div style="display:flex;gap:5px;align-items:center;">
        <button data-act="copy" style="flex:1;background:#2563eb;color:#fff;border:none;border-radius:6px;padding:5px 8px;font-size:11px;font-weight:600;cursor:pointer;">변경된 y값 복사</button>
      </div>
      <div data-el="status" style="margin-top:5px;font-size:11px;color:#9aa4b2;">Shift+H 닫기 · [ / ] 키로 ±0.1m 조절</div>
    `;
    document.body.appendChild(panel);
    selEl = panel.querySelector('[data-el="sel"]');
    valEl = panel.querySelector('[data-el="val"]');
    statusEl = panel.querySelector('[data-el="status"]');
    const btnsEl = panel.querySelector('[data-el="btns"]');
    [-1, -0.5, -0.1, 0, 0.1, 0.5, 1].forEach((d) => {
      const b = document.createElement("button");
      b.textContent = d === 0 ? "0" : (d > 0 ? `+${d}` : `${d}`);
      b.style.cssText = "background:#262d3b;color:#eef2f7;border:1px solid #3f4859;border-radius:5px;padding:5px 0;font-size:11px;cursor:pointer;";
      b.addEventListener("click", () => applyDelta(d));
      btnsEl.appendChild(b);
    });
    selEl.addEventListener("change", updateDisplay);
    panel.querySelector('[data-act="nearest"]').addEventListener("click", () => refreshList(true));
    panel.querySelector('[data-act="close"]').addEventListener("click", () => toggle(false));
    panel.querySelector('[data-act="copy"]').addEventListener("click", async () => {
      const entry = currentEntry();
      const lines = edited.size
        ? [...edited.entries()].map(([id, info]) => `id: ${id} (${info.name}) -> y: ${info.y}`)
        : (entry ? [`id: ${entry.place.id} (${entry.place.name}) -> y: ${round2(entry.place.y || 0)}`] : []);
      const txt = lines.join("\n");
      try {
        await navigator.clipboard.writeText(txt);
        statusEl.textContent = `복사 완료! (${lines.length}개 건물) map_editor.html에 입력 가능`;
      } catch {
        console.info("[건물 높이 y값]\n" + txt);
        statusEl.textContent = "콘솔(F12)에 출력했습니다.";
      }
    });
  };
  const toggle = (force) => {
    ensurePanel();
    open = force != null ? !!force : !open;
    panel.style.display = open ? "block" : "none";
    if (open) refreshList(true);
  };
  window.toggleHeightTuner = toggle;
  window.addEventListener("keydown", (ev) => {
    if (ev.target && /INPUT|TEXTAREA|SELECT/.test(ev.target.tagName)) return;
    if (ev.shiftKey && (ev.key === "H" || ev.key === "h")) {
      ev.preventDefault();
      toggle();
    } else if (open && ev.key === "[") {
      ev.preventDefault();
      applyDelta(-0.1);
    } else if (open && ev.key === "]") {
      ev.preventDefault();
      applyDelta(0.1);
    }
  });
  if (new URLSearchParams(location.search).has("tune")) {
    setTimeout(() => toggle(true), 600);
  }
}

function pauseNeighborhood3D() {
  if (rafId) cancelAnimationFrame(rafId);
  rafId = null;
  flyAscend = false;
  flyDescend = false;
  flyUpBtnEl?.classList.remove("pressed");
  flyDownBtnEl?.classList.remove("pressed");
  stopBusAnnouncement();
  pauseNeighborhoodBgm();
  if (audioCtx && audioCtx.state === "running") audioCtx.suspend().catch(() => {});
}

window.initNeighborhood3D = initNeighborhood3D;
window.pauseNeighborhood3D = pauseNeighborhood3D;

// main.js의 엄마 심부름 이벤트가 이 거리 모험 화면을 "조종"하는 다리 함수들
window.startErrand = function startErrand({ storeIds, hudText }) {
  if (flyMode) setFlyMode(false, { silent: true });
  currentErrand = { storeIds, hudText, phase: "toStore" };
  homeReturnArmed = false;
  npcEncounterCooldown = 0;
  suppressedTriggerZones.clear();
  suppressedRemoteGates.clear();
  if (phone3dBtnEl) phone3dBtnEl.hidden = true;
  if (ready) {
    if (busFlowState?.phase === "riding" && busFlowState.car) disembarkBus(busFlowState.car);
    else if (busFlowState?.phase === "waiting") window.cancelBusWait?.();
    if (character) {
      character.position.set(HOME_SPAWN_X, groundHeightAt(HOME_SPAWN_X, HOME_SPAWN_Z), HOME_SPAWN_Z);
      playAction("Idle_02");
    }
    if (mom) mom.visible = false;
    startAdventure(); // 이미 들어와 있던 화면이면 NPC를 바로 치운다
    syncRunLockState(false);
  }
  syncFlyControls();
  if (hudEl) hudEl.hidden = false;
  updateHud();
};
window.errandDialogDone = function errandDialogDone() {
  if (!currentErrand) return;
  currentErrand.phase = "toHome";
  spawnErrandMom();
};
window.isErrandActive = function isErrandActive() {
  return !!currentErrand;
};
window.syncNeighborhoodClock = function syncNeighborhoodClock(clockMin) {
  if (!Number.isFinite(clockMin)) return;
  pendingClockMin = clockMin;
  if (ready) {
    setWorldHour(clockMin / 60, false);
    updateHud();
    syncRunLockState(false);
  }
};
window.enter3DFreeRoam = function enter3DFreeRoam(clockMin) {
  if (flyMode) setFlyMode(false, { silent: true });
  homeReturnArmed = false;
  freeRoamClockAccum = 0;
  npcEncounterCooldown = 0;
  suppressedTriggerZones.clear();
  suppressedRemoteGates.clear();
  if (phone3dBtnEl) phone3dBtnEl.hidden = false;
  window.syncNeighborhoodClock(clockMin);
  if (ready && character) {
    if (busFlowState?.phase === "riding" && busFlowState.car) disembarkBus(busFlowState.car);
    else if (busFlowState?.phase === "waiting") window.cancelBusWait?.();
    if (mom) mom.visible = false;
    character.position.set(HOME_SPAWN_X, groundHeightAt(HOME_SPAWN_X, HOME_SPAWN_Z), HOME_SPAWN_Z);
    playAction("Idle_02");
    const curDay = window.getAdventureStatContext?.()?.day ?? 1;
    if (!currentErrand && lastNpcSpawnDay !== curDay) {
      startAdventure();
    } else {
      updateHud();
    }
    syncRunLockState(false);
  }
  syncFlyControls();
};
window.is3DCharacterNearHome = function is3DCharacterNearHome() {
  if (!character) return true;
  const home = getHomeTriggerSpec();
  return Math.hypot(character.position.x - home.x, character.position.z - home.z) <= 20 * WORLD_SCALE;
};
window.get3DCharacterPos = function get3DCharacterPos() {
  if (!character) return null;
  return { rx: character.position.x / WORLD_SCALE, rz: character.position.z / WORLD_SCALE };
};
window.get3DCharacterLatLng = function get3DCharacterLatLng() {
  if (!character) return null;
  const rx = character.position.x / WORLD_SCALE;
  const rz = character.position.z / WORLD_SCALE;
  const { lat, lng } = rawToLatLng(rx, rz);
  return {
    lat,
    lng,
    rx: +rx.toFixed(1),
    rz: +rz.toFixed(1),
    flying: flyMode,
    altM: flyMode ? Math.round(flyAltitude / WORLD_SCALE) : 0,
    ridingBus: busFlowState?.phase === "riding",
  };
};
window.get3DNearbyContext = get3DNearbyContext;
window.show3DToast = showToast;
window.exitNeighborhoodFullscreen = exitWrapFullscreen;
