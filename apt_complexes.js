// ── 아파트 단지(15층 구축아파트·5층 다세대 필로티 빌라·지상 주차장·조경) InstancedMesh 모듈 ──
// map_editor.html의 "🏢 아파트·빌라 단지"로 그린 구역(APT_COMPLEXES) 내부에서
// 기존 건물(PLACES)·도로/보도·공원·울타리·급경사를 자동으로 회피하고,
// 15층 한국형 구축아파트(판상형·복도식) / 5층 다세대 필로티 빌라(1F 주차 캐노피·엘베홀 + 2~5F) /
// 단지 바닥 포장·주차 구획선·주차 차량·조경수·화단 관목·보안등·벤치·놀이터를
// 초경량 InstancedMesh + 공용 1024×1024 아틀라스 + 야간 발광 + 청크 컬링으로 자동 생성한다.

import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const APT_CHUNK = 90;            // 월드 단위(약 600m) 구역 청크
const APT_VIEW_RANGE = 58;       // 월드 단위(약 387m) 지상 디테일 가시 반경
const APT_VILLA_VIEW_RANGE = 68; // 월드 단위(약 453m) 5층 다세대 빌라 가시 반경
const APT_BLDG_VIEW_RANGE = 115; // 월드 단위(약 767m) 15층 구축아파트 스카이라인 가시 반경
const OLD_APT_BASE_FLOORS = 15;
const OLD_APT_SKIRT = 9.0;       // 15층 대형 동 경사지 부유 방지 지하 기단 (raw m)
const VILLA_BASE_FLOORS = 5;
const VILLA_SKIRT = 6.0;         // 5층 다세대 빌라 지하 기단 (raw m)

export const APT_PRESETS = {
  oldapt: {
    label: "구축 15층 대단지",
    buildings: true,
    bldgType: "oldapt",
    floors: 15,
    bldgDensity: "medium",
    bldgPalette: "classic",
    paving: "asphalt",
    parking: true,
    carFill: 0.6,
    trees: "medium",
    shrubs: true,
    lamps: true,
    benches: true,
    playground: true,
  },
  villa: {
    label: "다세대 빌라 단지",
    buildings: true,
    bldgType: "villa",
    floors: 5,
    bldgDensity: "medium",
    bldgPalette: "classic",
    paving: "asphalt",
    parking: false,
    carFill: 0,
    trees: "low",
    shrubs: false,
    lamps: true,
    benches: false,
    playground: false,
  },
  classic: {
    label: "구축 지상주차형",
    buildings: false,
    bldgType: "oldapt",
    floors: 15,
    bldgDensity: "medium",
    bldgPalette: "classic",
    paving: "asphalt",
    parking: true,
    carFill: 0.65,
    trees: "medium",
    shrubs: true,
    lamps: true,
    benches: true,
    playground: false,
  },
  dense: {
    label: "주차 밀집형",
    buildings: false,
    bldgType: "oldapt",
    floors: 15,
    bldgDensity: "medium",
    bldgPalette: "classic",
    paving: "asphalt",
    parking: true,
    carFill: 0.82,
    trees: "low",
    shrubs: false,
    lamps: true,
    benches: false,
    playground: false,
  },
  park: {
    label: "공원형 조경 단지",
    buildings: false,
    bldgType: "oldapt",
    floors: 15,
    bldgDensity: "medium",
    bldgPalette: "classic",
    paving: "block",
    parking: false,
    carFill: 0,
    trees: "high",
    shrubs: true,
    lamps: true,
    benches: true,
    playground: true,
  },
  modern: {
    label: "신축 복합형",
    buildings: false,
    bldgType: "oldapt",
    floors: 15,
    bldgDensity: "medium",
    bldgPalette: "cool",
    paving: "grayblock",
    parking: true,
    carFill: 0.45,
    trees: "high",
    shrubs: true,
    lamps: true,
    benches: true,
    playground: false,
  },
};

// 구축 15층 아파트 외벽 도색 팔레트 (instanceColor 적용)
const APT_BLDG_PALETTES = {
  classic: [0xf5f1e8, 0xeee8db, 0xe8e3d7, 0xf2ede3, 0xe5e0d4, 0xf7f4ec], // 한국 구축 아이보리·미색·연베이지
  mint:    [0xe4eee9, 0xdbe8e3, 0xe9f1ed, 0xd6e4df, 0xecf2ef, 0xdfe9e5], // 90년대 연민트·그레이
  warm:    [0xf6e9db, 0xf0e1d0, 0xf9efe3, 0xebd9c6, 0xf4e6d7, 0xeee1d2], // 따뜻한 살구·크림·샌드
  cool:    [0xe6ebf0, 0xdee4eb, 0xedf1f5, 0xd8dfe8, 0xe9edf1, 0xe0e6ed], // 차분한 연회색·청회색
};

// 한국형 5층 다세대 필로티 빌라 2~5층 미세 색상 변형 팔레트 (10종)
const VILLA_PALETTES = {
  classic: [
    0xf7f2e8, // 크림 아이보리
    0xefe4d4, // 따뜻한 베이지
    0xe8ecf0, // 밝은 회백색
    0xdde0e4, // 연한 돌회색
    0xeadfce, // 옅은 모래빛
    0xf4e6da, // 살구빛 미색
    0xe4dfd8, // 은은한 그레이지
    0xdde4ec, // 차분한 청회색
    0xecd8cc, // 연한 테라코타 베이지
    0xf2efe6, // 밝은 라임스톤
  ],
  warm: [0xf7efe4, 0xf1e1ce, 0xf4e4d6, 0xead5c1, 0xf8f0e6, 0xedd8c8, 0xe8d9c8, 0xf5eadb],
  cool: [0xeaf0f5, 0xdfe6ee, 0xd8dfe8, 0xe5e9ee, 0xdce4ec, 0xeef2f6, 0xd6dde6, 0xe2e7ec],
  mint: [0xe6f0ec, 0xdde9e4, 0xeef4f1, 0xd7e5df, 0xe2ece7, 0xeaf2ee, 0xdbe6e2, 0xe8efec],
};

// 15층 한국형 구축아파트 원형 3종 치수 (raw m)
const OLD_APT_PROTOS = [
  { id: 0, name: "15층 대형 계단식 판상형", w: 52.0, d: 13.2 },
  { id: 1, name: "15층 중대형 복도식 일자형", w: 42.0, d: 12.2 },
  { id: 2, name: "15층 소형 2라인 판상형", w: 30.0, d: 12.8 },
];

// 5층 한국형 다세대 필로티 빌라 원형 3종 치수 (raw m: 1F 필로티 주차장·캐노피·엘베홀 + 2~5F 주거)
const VILLA_PROTOS = [
  { id: 0, name: "5층 다세대 빌라(우측 엘베홀)", w: 13.0, d: 9.6 },
  { id: 1, name: "5층 다세대 빌라(좌측 엘베홀)", w: 11.6, d: 9.2 },
  { id: 2, name: "5층 다세대 빌라(중앙 엘베홀)", w: 14.8, d: 9.8 },
];

const CAR_COLORS = [
  0xf2f4f7, // 화이트
  0xe2e5ea, // 펄 실버
  0xb7bdc7, // 실버
  0x5b616a, // 다크 그레이
  0x26292e, // 블랙
  0x2c3f5a, // 다크 네이비
  0x6b2f32, // 버건디
  0xd4cec4, // 베이지 실버
];

const TREE_GREENS = [
  0x3b7a3e, // 짙은 느티나무 초록
  0x4c8d45, // 밝은 산뜻한 초록
  0x2f6939, // 소나무 진초록
  0x5c9647, // 연두 기 도는 조경수
  0x3f7548, // 청록 기 도는 잎
];

// ── 1) 결정론적 난수 & 2D 기하 유틸 ──
function makeComplexRng(complex) {
  let s = ((complex.seed | 0) || 1) * 2654435761;
  for (let i = 0; i < (complex.pts?.length || 0); i++) {
    s ^= Math.round((complex.pts[i][0] || 0) * 10) * 73856093;
    s ^= Math.round((complex.pts[i][1] || 0) * 10) * 19349663;
  }
  s = (s >>> 0) || 20261204;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

function pointInPoly(x, z, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], zi = poly[i][1];
    const xj = poly[j][0], zj = poly[j][1];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi + 1e-12) + xi) inside = !inside;
  }
  return inside;
}

function distToSegSq(px, pz, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az;
  const l2 = dx * dx + dz * dz;
  if (l2 < 1e-9) return (px - ax) ** 2 + (pz - az) ** 2;
  let t = ((px - ax) * dx + (pz - az) * dz) / l2;
  if (t < 0) t = 0; else if (t > 1) t = 1;
  const cx = ax + dx * t, cz = az + dz * t;
  return (px - cx) ** 2 + (pz - cz) ** 2;
}

function distToPolyEdge(x, z, poly) {
  let minSq = Infinity;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i], b = poly[(i + 1) % poly.length];
    const dSq = distToSegSq(x, z, a[0], a[1], b[0], b[1]);
    if (dSq < minSq) minSq = dSq;
  }
  return Math.sqrt(minSq);
}

function makeObb(cx, cz, hw, hd, rotRad) {
  const c = Math.cos(rotRad), s = Math.sin(rotRad);
  return {
    cx, cz, hw, hd, c, s,
    r: Math.hypot(hw, hd),
    corners: [
      [cx + (-hw) * c + (-hd) * s, cz - (-hw) * s + (-hd) * c],
      [cx + hw * c + (-hd) * s, cz - hw * s + (-hd) * c],
      [cx + hw * c + hd * s, cz - hw * s + hd * c],
      [cx + (-hw) * c + hd * s, cz - (-hw) * s + hd * c],
    ],
  };
}

function obbOverlap(a, b) {
  const dx = a.cx - b.cx, dz = a.cz - b.cz;
  const rr = a.r + b.r;
  if (dx * dx + dz * dz > rr * rr) return false;
  const axes = [[a.c, -a.s], [a.s, a.c], [b.c, -b.s], [b.s, b.c]];
  for (let i = 0; i < 4; i++) {
    const ax = axes[i][0], az = axes[i][1];
    let minA = Infinity, maxA = -Infinity;
    for (let k = 0; k < 4; k++) {
      const p = a.corners[k][0] * ax + a.corners[k][1] * az;
      if (p < minA) minA = p;
      if (p > maxA) maxA = p;
    }
    let minB = Infinity, maxB = -Infinity;
    for (let k = 0; k < 4; k++) {
      const p = b.corners[k][0] * ax + b.corners[k][1] * az;
      if (p < minB) minB = p;
      if (p > maxB) maxB = p;
    }
    if (maxA < minB || maxB < minA) return false;
  }
  return true;
}

function sampleRoadPoly(r) {
  const ax = r.a[0], az = r.a[1], bx = r.b[0], bz = r.b[1];
  if (!r.curve) return [[ax, az], [bx, bz]];
  const cx = r.curve[0], cz = r.curve[1];
  const len = Math.hypot(cx - ax, cz - az) + Math.hypot(bx - cx, bz - cz);
  const steps = Math.max(4, Math.min(20, Math.ceil(len / 10)));
  const pts = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps, u = 1 - t;
    pts.push([u * u * ax + 2 * u * t * cx + t * t * bx, u * u * az + 2 * u * t * cz + t * t * bz]);
  }
  return pts;
}

// ── 2) 초경량 프로시저럴 텍스처 & 지오메트리 원형 ──
function makePavingTexture(kind) {
  const c = document.createElement("canvas");
  c.width = 256; c.height = 256;
  const g = c.getContext("2d");
  let seed = kind === "asphalt" ? 11 : kind === "block" ? 29 : 47;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };

  if (kind === "asphalt") {
    g.fillStyle = "#4d5056";
    g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 1600; i++) {
      const l = 64 + Math.floor(rnd() * 34);
      g.fillStyle = `rgb(${l},${l + 1},${l + 3})`;
      g.fillRect(rnd() * 256, rnd() * 256, 2, 2);
    }
  } else {
    const isBeige = kind === "block";
    g.fillStyle = isBeige ? "#c9bea6" : "#b5b8bc";
    g.fillRect(0, 0, 256, 256);
    const cols = 8, rows = 16;
    const bw = 256 / cols, bh = 256 / rows;
    for (let r = 0; r < rows; r++) {
      const off = (r % 2) * (bw * 0.5);
      for (let k = -1; k <= cols; k++) {
        const d = Math.floor((rnd() - 0.5) * 18);
        g.fillStyle = isBeige
          ? `rgb(${212 + d},${198 + d},${174 + d})`
          : `rgb(${188 + d},${191 + d},${196 + d})`;
        g.fillRect(k * bw + off + 1, r * bh + 1, bw - 2, bh - 2);
      }
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  return tex;
}

// 차량 공용 2×2 텍스처 아틀라스 (흰 차체타일은 instanceColor로 자연스럽게 도색됨, 유리/타이어는 어둡게 유지)
function makeCarAtlas() {
  const c = document.createElement("canvas");
  c.width = 256; c.height = 256;
  const g = c.getContext("2d");
  // (0,0) 순백 차체(instanceColor 적용)
  g.fillStyle = "#ffffff";
  g.fillRect(0, 0, 128, 128);
  g.fillStyle = "rgba(0,0,0,0.06)";
  g.fillRect(0, 110, 128, 18);
  // (1,0) 틴팅 유리창 (짙은 청회색)
  g.fillStyle = "#1c242e";
  g.fillRect(128, 0, 128, 128);
  g.fillStyle = "rgba(180,210,240,0.16)";
  g.fillRect(136, 12, 112, 34);
  // (0,1) 전면(헤드라이트 + 그릴) / 후면(테일램프)
  g.fillStyle = "#e8eaee";
  g.fillRect(0, 128, 128, 128);
  g.fillStyle = "#22252a"; // 그릴/범퍼
  g.fillRect(28, 178, 72, 34);
  g.fillStyle = "#fff8dc"; // 좌우 헤드라이트
  g.fillRect(8, 168, 22, 18);
  g.fillRect(98, 168, 22, 18);
  // (1,1) 타이어/하부 + 빨간 테일램프 상단
  g.fillStyle = "#1b1d21";
  g.fillRect(128, 128, 128, 128);
  g.fillStyle = "#484c52";
  g.beginPath();
  g.arc(192, 192, 26, 0, Math.PI * 2);
  g.fill();
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function makeUvBox(w, h, d, cx, cy, cz, faceTiles, grid = 2) {
  const geo = new THREE.BoxGeometry(w, h, d);
  const uv = geo.attributes.uv;
  const step = 1 / grid;
  const pad = 2 / 256;
  for (let f = 0; f < 6; f++) {
    const tile = Array.isArray(faceTiles[0]) ? faceTiles[f] : faceTiles;
    const u0 = tile[0] * step + pad, u1 = (tile[0] + 1) * step - pad;
    const v0 = 1 - (tile[1] + 1) * step + pad, v1 = 1 - tile[1] * step - pad;
    for (let k = 0; k < 4; k++) {
      const idx = f * 4 + k;
      uv.setXY(idx, u0 + uv.getX(idx) * (u1 - u0), v0 + uv.getY(idx) * (v1 - v0));
    }
  }
  geo.translate(cx, cy, cz);
  const out = geo.toNonIndexed();
  geo.dispose();
  return out;
}

// 4×4(1024×1024) 건물 아틀라스용 UV 매핑 박스 (sideVCrop: [vMin, vMax]로 5층 타일에서 4층 등 정밀 크롭 지원)
function makeUvBox4(w, h, d, cx, cy, cz, faceTiles, sideVCrop = null) {
  const geo = new THREE.BoxGeometry(w, h, d);
  const uv = geo.attributes.uv;
  const pad = 3 / 1024;
  for (let f = 0; f < 6; f++) {
    const tile = Array.isArray(faceTiles[0]) ? faceTiles[f] : faceTiles;
    const u0 = tile[0] * 0.25 + pad;
    const u1 = (tile[0] + 1) * 0.25 - pad;
    let v0 = 1 - (tile[1] + 1) * 0.25 + pad;
    let v1 = 1 - tile[1] * 0.25 - pad;
    if (sideVCrop && f !== 2 && f !== 3) {
      const span = v1 - v0;
      const nv0 = v0 + span * sideVCrop[0];
      const nv1 = v0 + span * sideVCrop[1];
      v0 = nv0; v1 = nv1;
    }
    for (let k = 0; k < 4; k++) {
      const idx = f * 4 + k;
      uv.setXY(idx, u0 + uv.getX(idx) * (u1 - u0), v0 + uv.getY(idx) * (v1 - v0));
    }
  }
  geo.translate(cx, cy, cz);
  const out = geo.toNonIndexed();
  geo.dispose();
  return out;
}

function addAptParapet4(parts, w, d, roofY, h, t, wallTile, capTile) {
  const faces = [wallTile, wallTile, capTile, wallTile, wallTile, wallTile];
  parts.push(makeUvBox4(w, h, t, 0, roofY + h * 0.5, d * 0.5 - t * 0.5, faces));
  parts.push(makeUvBox4(w, h, t, 0, roofY + h * 0.5, -d * 0.5 + t * 0.5, faces));
  parts.push(makeUvBox4(t, h, d - t * 2, w * 0.5 - t * 0.5, roofY + h * 0.5, 0, faces));
  parts.push(makeUvBox4(t, h, d - t * 2, -w * 0.5 + t * 0.5, roofY + h * 0.5, 0, faces));
}

// ── 2-A) 한국형 15층 구축아파트 공용 1024×1024 아틀라스 + 야간 발광 맵 ──
// 타일(col, row):
// (0,0) 계단식 5층 정면(남향 베란다+계단실 세로창)  (1,0) 복도식 5층 정면(남향 6호 베란다)
// (2,0) 복도식 5층 후면(북향 외복도 난간+형광등)   (3,0) 계단식 5층 후면(작은창+세로 계단실)
// (0,1) 측벽 상부(구축 수평 컬러 띠 포인트)        (1,1) 측벽 중·하부(콘크리트 줄눈+우수관)
// (2,1) 1층 저층부 + 공동현관 유리 로비            (3,1) 옥탑 엘리베이터 기계실·물탱크실
// (0,2) 옥상 초록 우레탄 방수 바닥                 (1,2) 지하 회색 콘크리트 기단(-9m)
// (2,2) 옥상 파라펫 두겁/장식 띠                   (3,2) 1층 현관 캐노피 금속 지붕
let oldAptAtlasCache = null; // 구축아파트 아틀라스는 단지·자동 주택가(5층 소규모 아파트)가 같이 쓴다
function oldAptAtlases() {
  if (!oldAptAtlasCache) oldAptAtlasCache = makeOldAptAtlases();
  return oldAptAtlasCache;
}
let lowAptKit = null;
// city_fill.js(자동 주택가 "5층 소규모 아파트")용: 5층 판상형 3종(52·42·30m) 지오메트리 + 공용 재질(밤엔 창 불빛)
export function getLowAptKit(timeListeners) {
  if (lowAptKit) return lowAptKit;
  const { map, emissiveMap } = oldAptAtlases();
  const mat = new THREE.MeshStandardMaterial({ map, emissive: new THREE.Color(0xffd27f), emissiveMap, emissiveIntensity: 0, roughness: 0.88, metalness: 0.04 });
  if (Array.isArray(timeListeners)) {
    timeListeners.push((_h, nightLevel) => {
      mat.emissiveIntensity = nightLevel > 0.15 ? Math.min(1, (nightLevel - 0.15) / 0.75) * 1.15 : 0;
    });
  }
  lowAptKit = { geos: buildOldAptGeometries(true), mat, protos: OLD_APT_PROTOS, palettes: APT_BLDG_PALETTES, height: 14.5 };
  return lowAptKit;
}
function makeOldAptAtlases() {
  const SIZE = 1024, T = 256;
  const colCanvas = document.createElement("canvas");
  colCanvas.width = SIZE; colCanvas.height = SIZE;
  const g = colCanvas.getContext("2d");

  const emCanvas = document.createElement("canvas");
  emCanvas.width = SIZE; emCanvas.height = SIZE;
  const eg = emCanvas.getContext("2d");
  eg.fillStyle = "#000000";
  eg.fillRect(0, 0, SIZE, SIZE);

  let seed = 19940815;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const orig = (c, r) => [c * T, r * T];

  // 중립 밝은 콘크리트 페인트 바탕 (instanceColor가 깨끗하게 적용됨)
  function fillConcreteWall(ox, oy, baseHex = "#eae8e2", rows = 10, cols = 6) {
    g.fillStyle = baseHex;
    g.fillRect(ox, oy, T, T);
    const rh = T / rows, cw = T / cols;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const d = (rnd() - 0.5) * 10;
        g.fillStyle = d > 0 ? `rgba(255,255,255,${(d / 200).toFixed(3)})` : `rgba(0,0,0,${(-d / 200).toFixed(3)})`;
        g.fillRect(ox + c * cw, oy + r * rh, cw, rh);
      }
    }
    g.strokeStyle = "rgba(115,112,106,0.18)";
    g.lineWidth = 1;
    for (let r = 1; r < rows; r++) {
      g.beginPath(); g.moveTo(ox, oy + r * rh); g.lineTo(ox + T, oy + r * rh); g.stroke();
    }
  }

  function drawAptBalconyGrid(ox, oy, floors, cols, opts = {}) {
    const cellH = T / floors;
    const padX = opts.padX ?? 6;
    const stairCols = opts.stairCols || [];
    const cellW = (T - padX * 2) / cols;
    const litChance = opts.litChance ?? 0.42;

    for (let f = 0; f < floors; f++) {
      const fy = oy + f * cellH;
      // 층간 슬래브 수평 띠 + 은은한 그림자
      g.fillStyle = "#d9d6ce";
      g.fillRect(ox, fy, T, 5);
      g.fillStyle = "rgba(0,0,0,0.13)";
      g.fillRect(ox, fy + 5, T, 2.5);

      for (let c = 0; c < cols; c++) {
        const cx = ox + padX + c * cellW;
        if (stairCols.includes(c)) {
          // 계단실 세로 통창
          const sx = cx + cellW * 0.28, sw = cellW * 0.44;
          g.fillStyle = "#363e48";
          g.fillRect(sx, fy + 3, sw, cellH - 4);
          g.fillStyle = "#526578";
          g.fillRect(sx + 2, fy + 5, sw - 4, cellH - 8);
          g.fillStyle = "#2b323b";
          g.fillRect(sx + sw * 0.5 - 0.8, fy + 5, 1.6, cellH - 8);
          // 야간 계단실 은은한 백색/미색 등
          if (f % 2 === 0 || rnd() < 0.55) {
            eg.fillStyle = "#dce8f5";
            eg.fillRect(sx + 3, fy + 8, sw - 6, cellH - 14);
          }
          continue;
        }
        // 남향 베란다 샷시 + 하부 철제/콘크리트 난간
        const bx = cx + 3, bw = cellW - 6;
        const winY = fy + 8, winH = cellH - 14;
        // 샷시 외곽 프레임
        g.fillStyle = "#3b424b";
        g.fillRect(bx, winY, bw, winH);
        // 유리면
        const gl = g.createLinearGradient(bx, winY, bx, winY + winH);
        gl.addColorStop(0, "#3d5064");
        gl.addColorStop(0.55, "#283645");
        gl.addColorStop(1, "#45586b");
        g.fillStyle = gl;
        g.fillRect(bx + 2, winY + 2, bw - 4, winH - 4);
        // 커튼/실내 암시
        if (rnd() < 0.5) {
          g.fillStyle = "rgba(235,232,222,0.22)";
          g.fillRect(bx + 2.5, winY + 2.5, (bw - 5) * 0.36, winH - 5);
        }
        // 미닫이 창살 (3분할)
        g.fillStyle = "#cfd4da";
        g.fillRect(bx + bw * 0.33, winY + 2, 1.2, winH - 4);
        g.fillRect(bx + bw * 0.67, winY + 2, 1.2, winH - 4);

        // 야간 세대 창문 점등
        if (rnd() < litChance) {
          const pal = ["#ffd27d", "#ffe3a3", "#ffcb69", "#fff1cc"];
          eg.fillStyle = pal[Math.floor(rnd() * pal.length)];
          eg.fillRect(bx + 2.5, winY + 2.5, bw - 5, winH * 0.62);
          eg.fillStyle = "#1c150c";
          eg.fillRect(bx + bw * 0.33, winY + 2, 1.4, winH * 0.64);
          eg.fillRect(bx + bw * 0.67, winY + 2, 1.4, winH * 0.64);
        }

        // 베란다 하부 반투명/콘크리트 난간대
        g.fillStyle = "#dedbd2";
        g.fillRect(bx - 1, winY + winH * 0.66, bw + 2, winH * 0.36);
        g.fillStyle = "#48505a";
        g.fillRect(bx - 1, winY + winH * 0.62, bw + 2, 2.2);
        // 가끔 실외기
        if (rnd() < 0.26) {
          g.fillStyle = "#d5d3cb";
          g.fillRect(bx + bw - 9, winY + winH * 0.54, 7, 8);
        }
      }
    }
  }

  // (0,0) 계단식 5층 정면 (4세대 + 중간 계단실 암시)
  {
    const [ox, oy] = orig(0, 0);
    fillConcreteWall(ox, oy, "#eceae3", 10, 8);
    drawAptBalconyGrid(ox, oy, 5, 6, { stairCols: [], litChance: 0.44 });
  }
  // (1,0) 복도식 5층 정면 (6호 연속 베란다)
  {
    const [ox, oy] = orig(1, 0);
    fillConcreteWall(ox, oy, "#e9e7e0", 10, 8);
    drawAptBalconyGrid(ox, oy, 5, 7, { padX: 4, litChance: 0.46 });
  }
  // (2,0) 복도식 5층 후면 (북향 개방형 외복도 + 난간 + 현관문 + 복도 형광등)
  {
    const [ox, oy] = orig(2, 0);
    fillConcreteWall(ox, oy, "#dfddd6", 10, 6);
    const floors = 5, cellH = T / floors;
    for (let f = 0; f < floors; f++) {
      const fy = oy + f * cellH;
      // 어두운 복도 내부 깊이 그림자
      g.fillStyle = "#2b3037";
      g.fillRect(ox + 4, fy + 6, T - 8, cellH * 0.58);
      // 세대 현관문 + 작은 복도창 (5세트)
      const cols = 5, cw = (T - 12) / cols;
      for (let c = 0; c < cols; c++) {
        const dx = ox + 6 + c * cw;
        g.fillStyle = "#4d5560"; // 철제 방화문
        g.fillRect(dx + 4, fy + 10, cw * 0.34, cellH * 0.5);
        g.fillStyle = "#3f5368"; // 복도쪽 작은 방창
        g.fillRect(dx + cw * 0.48, fy + 12, cw * 0.38, cellH * 0.32);
        if (rnd() < 0.32) {
          eg.fillStyle = "#ffd98c";
          eg.fillRect(dx + cw * 0.48 + 1, fy + 13, cw * 0.38 - 2, cellH * 0.3 - 2);
        }
        // 복도 천장 형광등 (야간 냉백색 점등)
        if (c % 2 === 0) {
          eg.fillStyle = "#cfe3ff";
          eg.fillRect(dx + cw * 0.25, fy + 7, cw * 0.5, 4);
        }
      }
      // 외복도 콘크리트 난간 벽 + 상단 철제 핸드레일
      g.fillStyle = "#e6e4dc";
      g.fillRect(ox, fy + cellH * 0.62, T, cellH * 0.38);
      g.fillStyle = "#525a64";
      g.fillRect(ox, fy + cellH * 0.57, T, 2.5);
      g.fillStyle = "rgba(0,0,0,0.14)";
      g.fillRect(ox, fy + cellH - 2, T, 2);
    }
  }
  // (3,0) 계단식 5층 후면 (북향 작은창 + 2개 세로 계단실 통유리)
  {
    const [ox, oy] = orig(3, 0);
    fillConcreteWall(ox, oy, "#e4e2db", 10, 6);
    drawAptBalconyGrid(ox, oy, 5, 6, { stairCols: [1, 4], litChance: 0.35 });
  }
  // (0,1) 측벽 상부 (구축 아파트 특유의 상단 컬러 띠 + 동 번호판 암시)
  {
    const [ox, oy] = orig(0, 1);
    fillConcreteWall(ox, oy, "#eceae3", 12, 4);
    // 90년대 구축 아파트 브랜드 수평 스트라이프
    g.fillStyle = "#48687a";
    g.fillRect(ox, oy + 26, T, 22);
    g.fillStyle = "#6c8c9e";
    g.fillRect(ox, oy + 52, T, 9);
    g.fillStyle = "#c96b4b";
    g.fillRect(ox, oy + 65, T, 5);
    // 중앙 동 숫자 그래픽 느낌의 짙은 띠 블록
    g.fillStyle = "rgba(56,74,88,0.65)";
    g.fillRect(ox + T * 0.32, oy + 96, T * 0.36, 36);
    g.fillStyle = "#f2efe8";
    g.fillRect(ox + T * 0.37, oy + 104, T * 0.26, 20);
  }
  // (1,1) 측벽 중·하부 (콘크리트 줄눈 + 우수관 + 저층 어두운 띠)
  {
    const [ox, oy] = orig(1, 1);
    fillConcreteWall(ox, oy, "#e7e5de", 12, 4);
    // 수직 우수관
    g.fillStyle = "#8a8f96";
    g.fillRect(ox + 28, oy, 7, T);
    g.fillRect(ox + T - 35, oy, 7, T);
    // 하단 짙은 회색 띠
    g.fillStyle = "#7a7d82";
    g.fillRect(ox, oy + T - 34, T, 34);
  }
  // (2,1) 1층 저층부 + 공동현관 유리 로비
  {
    const [ox, oy] = orig(2, 1);
    fillConcreteWall(ox, oy, "#d7d4cc", 6, 6);
    // 저층 화강석 베이스 띠
    g.fillStyle = "#8d8e8a";
    g.fillRect(ox, oy + T - 44, T, 44);
    // 좌·우 1층 세대 베란다 + 중앙 공동현관 유리문
    const ents = [0.24, 0.76];
    for (const frac of ents) {
      const ex = ox + T * frac - 26;
      g.fillStyle = "#353c45";
      g.fillRect(ex, oy + 62, 52, T - 62);
      g.fillStyle = "#4c6278";
      g.fillRect(ex + 5, oy + 70, 42, T - 74);
      g.fillStyle = "#cfd6de";
      g.fillRect(ex + 25, oy + 70, 2, T - 74);
      // 야간 로비 따뜻한 불빛
      eg.fillStyle = "#ffe099";
      eg.fillRect(ex + 6, oy + 72, 40, T - 78);
    }
    // 나머지 1층 창문
    for (const cx of [ox + 8, ox + 102, ox + 218]) {
      g.fillStyle = "#3a414a";
      g.fillRect(cx, oy + 72, 30, 88);
      g.fillStyle = "#2b3948";
      g.fillRect(cx + 2, oy + 74, 26, 84);
      if (rnd() < 0.5) {
        eg.fillStyle = "#ffd682";
        eg.fillRect(cx + 3, oy + 75, 24, 56);
      }
    }
  }
  // (3,1) 옥탑 엘리베이터 기계실·물탱크실
  {
    const [ox, oy] = orig(3, 1);
    fillConcreteWall(ox, oy, "#dedbd2", 6, 4);
    g.fillStyle = "#4a535e";
    g.fillRect(ox + 36, oy + 46, T - 72, 54);
    for (let y = oy + 52; y < oy + 96; y += 8) {
      g.fillStyle = "#6c7682";
      g.fillRect(ox + 40, y, T - 80, 3);
    }
    g.fillStyle = "#546e7d";
    g.fillRect(ox, oy, T, 18);
  }
  // (0,2) 옥상 초록 우레탄 방수 바닥
  {
    const [ox, oy] = orig(0, 2);
    g.fillStyle = "#2f7c58";
    g.fillRect(ox, oy, T, T);
    for (let i = 0; i < 360; i++) {
      g.fillStyle = rnd() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.06)";
      g.fillRect(ox + rnd() * T, oy + rnd() * T, 8 + rnd() * 24, 8 + rnd() * 24);
    }
    g.strokeStyle = "rgba(20,64,44,0.45)";
    g.lineWidth = 4;
    g.strokeRect(ox + 10, oy + 10, T - 20, T - 20);
  }
  // (1,2) 지하 회색 콘크리트 기단 (-9m)
  {
    const [ox, oy] = orig(1, 2);
    fillConcreteWall(ox, oy, "#6d7177", 8, 4);
    const grad = g.createLinearGradient(ox, oy, ox, oy + T);
    grad.addColorStop(0, "rgba(0,0,0,0.05)");
    grad.addColorStop(1, "rgba(0,0,0,0.34)");
    g.fillStyle = grad;
    g.fillRect(ox, oy, T, T);
  }
  // (2,2) 옥상 파라펫/지붕 장식 띠 (청회 슬레이트)
  {
    const [ox, oy] = orig(2, 2);
    fillConcreteWall(ox, oy, "#73838e", 6, 6);
  }
  // (3,2) 1층 현관 캐노피 금속 지붕
  {
    const [ox, oy] = orig(3, 2);
    g.fillStyle = "#3c434d";
    g.fillRect(ox, oy, T, T);
    g.fillStyle = "#596370";
    for (let x = ox + 12; x < ox + T; x += 24) g.fillRect(x, oy + 10, 12, T - 20);
  }

  const map = new THREE.CanvasTexture(colCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;
  map.needsUpdate = true;
  const emissiveMap = new THREE.CanvasTexture(emCanvas);
  emissiveMap.colorSpace = THREE.SRGBColorSpace;
  emissiveMap.anisotropy = 4;
  emissiveMap.needsUpdate = true;
  return { map, emissiveMap };
}

// 15층 한국형 구축아파트 원형 3종 지오메트리 (기본 15층 = 42.5m + 파라펫 + 옥탑 + 지하 -9m 기단)
// low = true면 같은 원형의 5층 소규모 아파트(1층 + 상단 4층 블록 = 14.5m) — 층이 눌려 보이지 않게 따로 쌓는다
function buildOldAptGeometries(low = false) {
  const STAIR_F = [0, 0], CORR_F = [1, 0], CORR_B = [2, 0], STAIR_B = [3, 0];
  const SIDE_TOP = [0, 1], SIDE_LOW = [1, 1], BASE_1F = [2, 1], PENT = [3, 1];
  const ROOF = [0, 2], SKIRT = [1, 2], CAP = [2, 2], CANOPY = [3, 2];

  function buildSlab(w, d, isCorridor, entrances) {
    const p = [];
    // 지하 콘크리트 기단 (-9m)
    p.push(makeUvBox4(w - 0.16, OLD_APT_SKIRT, d - 0.16, 0, -OLD_APT_SKIRT * 0.5, 0, SKIRT));
    // 1층 저층부 + 공동현관 (3.3m)
    const h1 = 3.3;
    p.push(makeUvBox4(w, h1, d, 0, h1 * 0.5, 0, [SIDE_LOW, SIDE_LOW, CAP, SKIRT, BASE_1F, BASE_1F]));
    // 1층 공동현관 돌출 캐노피
    for (const ex of entrances) {
      p.push(makeUvBox4(4.8, 0.36, 1.8, ex, h1 - 0.15, d * 0.5 + 0.85, CANOPY));
      p.push(makeUvBox4(0.32, h1 - 0.2, 0.32, ex - 2.1, (h1 - 0.2) * 0.5, d * 0.5 + 1.5, SIDE_LOW));
      p.push(makeUvBox4(0.32, h1 - 0.2, 0.32, ex + 2.1, (h1 - 0.2) * 0.5, d * 0.5 + 1.5, SIDE_LOW));
    }
    // 2~15층 (14층을 5F + 5F + 4F 3단으로 쌓아 각 층 창문 해상도를 선명하게 유지)
    const frontT = isCorridor ? CORR_F : STAIR_F;
    const backT = isCorridor ? CORR_B : STAIR_B;
    const h5 = 14.0;  // 5층 × 2.8m
    const h4 = 11.2;  // 4층 × 2.8m
    const mid = low ? 0 : 2; // 가운데 5층 블록 개수(5층 소규모 아파트는 없음)
    for (let k = 0; k < mid; k++) {
      // 2~6층, 7~11층
      p.push(makeUvBox4(w, h5, d, 0, h1 + h5 * k + h5 * 0.5, 0, [SIDE_LOW, SIDE_LOW, CAP, CAP, frontT, backT]));
    }
    // 맨 위 4층 (sideVCrop [0.2, 1.0] + 측벽 상단 컬러 띠) — 15층이면 12~15층, 5층 아파트면 2~5층
    const topY = h1 + h5 * mid + h4; // 42.5m / 14.5m
    p.push(makeUvBox4(w, h4, d, 0, h1 + h5 * mid + h4 * 0.5, 0, [SIDE_TOP, SIDE_TOP, ROOF, CAP, frontT, backT], [0.2, 1.0]));

    // 옥상 난간(파라펫)
    addAptParapet4(p, w, d, topY, 1.15, 0.45, SIDE_TOP, CAP);

    // 옥탑 엘리베이터 기계실·물탱크실 (공동현관 라인 수직 정렬) — 5층 아파트는 계단실 옥탑만 낮게
    const ph = low ? 2.6 : 3.6;
    for (const ex of entrances) {
      p.push(makeUvBox4(low ? 4.6 : 6.8, ph, low ? 4.2 : 5.4, ex, topY + ph * 0.5, -d * 0.16, [PENT, PENT, CAP, CAP, PENT, PENT]));
      p.push(makeUvBox4(low ? 5.0 : 7.3, 0.28, low ? 4.6 : 5.9, ex, topY + ph + 0.14, -d * 0.16, CAP));
    }
    const geo = mergeGeometries(p, false);
    p.forEach((g) => g.dispose());
    geo.computeBoundingSphere();
    return geo;
  }

  return [
    buildSlab(OLD_APT_PROTOS[0].w, OLD_APT_PROTOS[0].d, false, [-13.5, 13.5]), // Type 0: 52m 대형 계단식
    buildSlab(OLD_APT_PROTOS[1].w, OLD_APT_PROTOS[1].d, true,  [-10.5, 10.5]), // Type 1: 42m 중대형 복도식
    buildSlab(OLD_APT_PROTOS[2].w, OLD_APT_PROTOS[2].d, false, [0]),           // Type 2: 30m 소형 2라인
  ];
}

// ── 2-B) 한국형 5층 다세대 필로티 빌라 공용 1024×1024 아틀라스 + 야간 발광 맵 ──
// 특징: 1층 개방형 필로티 주차장 + 전면 주차 캐노피 + 유리 엘베홀 코어 + 2~5층 미세 색상 변형 + 옥탑 엘베실
// 타일(col, row):
// (0,0) 2~5층 정면 A(4층 미닫이창+실외기)     (1,0) 2~5층 정면 B(와이드 거실창+수직 계단실창)
// (2,0) 2~5층 후면(4층 방창+다용도실창)       (3,0) 2~5층 중립 석재 측벽(줄눈+배수관)
// (0,1) 1층 유리 엘베홀 전면(자동문+인터폰)   (1,1) 1층 필로티 주차장 내부 벽(주차선+조명)
// (2,1) 1층 주차장 전면 캐노피(차콜+유리리브) (3,1) 1층 어두운 화강석 필로티 기둥/코어
// (0,2) 옥상 초록 우레탄 방수 바닥            (1,2) 지하 회색 콘크리트 기단(-6m)
// (2,2) 코니스/난간 두겁(중립 밝은 석재)      (3,2) 옥탑 엘리베이터 기계실 외벽
function makePilotiVillaAtlases() {
  const SIZE = 1024, T = 256;
  const colCanvas = document.createElement("canvas");
  colCanvas.width = SIZE; colCanvas.height = SIZE;
  const g = colCanvas.getContext("2d");

  const emCanvas = document.createElement("canvas");
  emCanvas.width = SIZE; emCanvas.height = SIZE;
  const eg = emCanvas.getContext("2d");
  eg.fillStyle = "#000000";
  eg.fillRect(0, 0, SIZE, SIZE);

  let seed = 20260515;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const orig = (c, r) => [c * T, r * T];

  function fillNeutralStone(ox, oy, baseHex = "#eceae5", rows = 16, cols = 6) {
    g.fillStyle = baseHex;
    g.fillRect(ox, oy, T, T);
    const rh = T / rows, cw = T / cols;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const d = (rnd() - 0.5) * 12;
        g.fillStyle = d > 0 ? `rgba(255,255,255,${(d / 190).toFixed(3)})` : `rgba(0,0,0,${(-d / 190).toFixed(3)})`;
        g.fillRect(ox + c * cw, oy + r * rh, cw, rh);
      }
    }
    g.strokeStyle = "rgba(95,92,88,0.22)";
    g.lineWidth = 1;
    for (let r = 1; r < rows; r++) {
      g.beginPath(); g.moveTo(ox, oy + r * rh); g.lineTo(ox + T, oy + r * rh); g.stroke();
    }
    for (let c = 1; c < cols; c++) {
      g.beginPath(); g.moveTo(ox + c * cw, oy); g.lineTo(ox + c * cw, oy + T); g.stroke();
    }
  }

  function drawVillaWindows(ox, oy, floors, cols, opts = {}) {
    const padX = opts.padX ?? 12;
    const cellH = T / floors;
    const cellW = (T - padX * 2) / cols;
    const stairCol = opts.stairCol ?? -1;
    const litChance = opts.litChance ?? 0.5;

    for (let f = 0; f < floors; f++) {
      const fy = oy + f * cellH;
      if (f > 0) {
        g.fillStyle = "rgba(110,108,104,0.34)";
        g.fillRect(ox, fy - 1.5, T, 3.5);
      }
      for (let c = 0; c < cols; c++) {
        const cx = ox + padX + c * cellW;
        if (c === stairCol) {
          // 계단실·엘베 수직 긴 유리창
          const sx = cx + cellW * 0.24, sw = cellW * 0.52;
          g.fillStyle = "#262b32";
          g.fillRect(sx, fy + 2, sw, cellH - 3);
          g.fillStyle = "#485d72";
          g.fillRect(sx + 2.5, fy + 4, sw - 5, cellH - 7);
          g.fillStyle = "#262b32";
          g.fillRect(sx + 2, fy + cellH * 0.5, sw - 4, 2);
          eg.fillStyle = "#e6effa";
          eg.fillRect(sx + 3.5, fy + 6, sw - 7, cellH - 12);
          continue;
        }
        const winW = cellW * (opts.wide ? 0.74 : 0.64);
        const winH = cellH * 0.58;
        const wx = cx + (cellW - winW) * 0.5;
        const wy = fy + (cellH - winH) * 0.44;
        g.fillStyle = "rgba(0,0,0,0.22)";
        g.fillRect(wx - 2, wy - 2, winW + 4, winH + 4);
        g.fillStyle = "#292e35";
        g.fillRect(wx, wy, winW, winH);
        const gl = g.createLinearGradient(wx, wy, wx, wy + winH);
        gl.addColorStop(0, "#3f5368");
        gl.addColorStop(0.55, "#283645");
        gl.addColorStop(1, "#46596d");
        g.fillStyle = gl;
        g.fillRect(wx + 2.5, wy + 2.5, winW - 5, winH - 5);
        if (rnd() < 0.55) {
          g.fillStyle = "rgba(238,236,228,0.22)";
          g.fillRect(wx + 3, wy + 3, (winW - 6) * 0.36, winH - 6);
        }
        g.fillStyle = "#292e35";
        g.fillRect(wx + winW * 0.5 - 1, wy + 2, 2, winH - 4);
        // 추락 방지 유리/스테인리스 난간 바
        g.fillStyle = "rgba(45,52,60,0.78)";
        g.fillRect(wx - 1, wy + winH * 0.66, winW + 2, 2.2);
        for (let rx = wx + 2; rx < wx + winW - 2; rx += 7) {
          g.fillRect(rx, wy + winH * 0.66, 1.2, winH * 0.34);
        }
        g.fillStyle = "#cbc8c0";
        g.fillRect(wx - 2, wy + winH, winW + 4, 3);
        // 에어컨 실외기
        if (opts.ac && rnd() < 0.3 && wx + winW + 10 < ox + T - 4) {
          g.fillStyle = "#d9d7d0";
          g.fillRect(wx + winW + 3, wy + winH - 11, 8, 10);
        }
        if (rnd() < litChance) {
          const pal = ["#ffd27d", "#ffe39f", "#ffca66", "#fff0c8"];
          eg.fillStyle = pal[Math.floor(rnd() * pal.length)];
          eg.fillRect(wx + 3, wy + 3, winW - 6, winH - 6);
          eg.fillStyle = "#1a140c";
          eg.fillRect(wx + winW * 0.5 - 1, wy + 2, 2, winH - 4);
        }
      }
    }
  }

  // (0,0) 2~5층 정면 A (우측 계단실 유리띠 + 4층 주거창)
  {
    const [ox, oy] = orig(0, 0);
    fillNeutralStone(ox, oy, "#eeece7", 16, 6);
    drawVillaWindows(ox, oy, 4, 4, { stairCol: 3, wide: true, ac: true, litChance: 0.52 });
  }
  // (1,0) 2~5층 정면 B (좌측 계단실 유리띠 + 4층 와이드 주거창)
  {
    const [ox, oy] = orig(1, 0);
    fillNeutralStone(ox, oy, "#eceae4", 16, 6);
    drawVillaWindows(ox, oy, 4, 4, { stairCol: 0, wide: true, ac: true, litChance: 0.50 });
  }
  // (2,0) 2~5층 후면
  {
    const [ox, oy] = orig(2, 0);
    fillNeutralStone(ox, oy, "#e5e3dd", 14, 5);
    drawVillaWindows(ox, oy, 4, 3, { wide: false, ac: true, litChance: 0.36 });
  }
  // (3,0) 2~5층 중립 석재 측벽 + 배수관
  {
    const [ox, oy] = orig(3, 0);
    fillNeutralStone(ox, oy, "#e8e6e0", 14, 4);
    g.fillStyle = "#6c727a";
    g.fillRect(ox + T - 30, oy, 7, T);
    g.fillStyle = "rgba(0,0,0,0.2)";
    g.fillRect(ox + T - 23, oy, 3, T);
  }
  // (0,1) 1층 유리 엘베홀 전면 (다크 프레임 + 자동 유리문 + 로비 조명 + 우편함/인터폰)
  {
    const [ox, oy] = orig(0, 1);
    // 어두운 화강석 프레임 외곽 (instanceColor가 곱해져도 고급스러운 다크 톤 유지)
    g.fillStyle = "#2c3138";
    g.fillRect(ox, oy, T, T);
    // 상단 스테인리스/다크 헤더 + 건물명 표지 바
    g.fillStyle = "#1e2228";
    g.fillRect(ox + 8, oy + 8, T - 16, 36);
    g.fillStyle = "#cfd5dd";
    g.fillRect(ox + 56, oy + 20, T - 112, 10);
    // 통유리 프레임 & 내부 엘베홀
    const gx = ox + 16, gy = oy + 52, gw = T - 32, gh = T - 62;
    const lobbyGrad = g.createLinearGradient(gx, gy, gx, gy + gh);
    lobbyGrad.addColorStop(0, "#6c849c");
    lobbyGrad.addColorStop(0.45, "#465b70");
    lobbyGrad.addColorStop(1, "#2a3542");
    g.fillStyle = lobbyGrad;
    g.fillRect(gx, gy, gw, gh);
    // 자동 유리문 좌/우 2짝 프레임 + 중앙 손잡이 + 안전 띠
    g.strokeStyle = "#1f242b";
    g.lineWidth = 6;
    g.strokeRect(gx + 34, gy + 12, gw - 68, gh - 14);
    g.fillStyle = "#1f242b";
    g.fillRect(ox + T * 0.5 - 2, gy + 12, 4, gh - 14);
    g.fillStyle = "rgba(235,242,250,0.45)";
    g.fillRect(gx + 36, gy + gh * 0.52, gw - 72, 12);
    // 우측 벽면 인터폰·우편함 패널
    g.fillStyle = "#48505a";
    g.fillRect(gx + gw - 28, gy + 44, 22, 68);
    g.fillStyle = "#9fb4c8";
    g.fillRect(gx + gw - 24, gy + 50, 14, 16);
    // 야간 엘베홀 따뜻한 실내 로비 조명 (아주 선명하게 구분됨)
    eg.fillStyle = "#ffe5a8";
    eg.fillRect(gx + 6, gy + 6, gw - 12, gh - 12);
    eg.fillStyle = "#221a10";
    eg.fillRect(ox + T * 0.5 - 2.5, gy + 10, 5, gh - 12);
    eg.fillRect(gx + 32, gy + 10, 5, gh - 12);
    eg.fillRect(gx + gw - 37, gy + 10, 5, gh - 12);
  }
  // (1,1) 1층 필로티 주차장 내부 어두운 벽 (주차선·방화문·센서등)
  {
    const [ox, oy] = orig(1, 1);
    g.fillStyle = "#2b2f35";
    g.fillRect(ox, oy, T, T);
    // 천장 슬래브 + LED 주차장 센서등
    g.fillStyle = "#3c4149";
    g.fillRect(ox, oy, T, 26);
    g.fillStyle = "#e6eef8";
    g.fillRect(ox + 42, oy + 14, 56, 7);
    g.fillRect(ox + 158, oy + 14, 56, 7);
    eg.fillStyle = "#dceaff";
    eg.fillRect(ox + 42, oy + 14, 56, 7);
    eg.fillRect(ox + 158, oy + 14, 56, 7);
    // 주차장 뒤쪽 어두운 베이 + 노랑·검정 안전 띠
    g.fillStyle = "#1f2328";
    g.fillRect(ox + 14, oy + 36, T - 28, T - 58);
    g.fillStyle = "#c99b2e";
    g.fillRect(ox, oy + T - 38, T, 8);
    // 주차 구획 세로 흰선 암시
    g.fillStyle = "rgba(235,238,242,0.75)";
    g.fillRect(ox + T * 0.34, oy + T - 26, 4, 24);
    g.fillRect(ox + T * 0.67, oy + T - 26, 4, 24);
  }
  // (2,1) 1층 주차장 전면 캐노피 (다크 차콜 알루미늄 프레임 + 반투명 유리 리브)
  {
    const [ox, oy] = orig(2, 1);
    g.fillStyle = "#262b33";
    g.fillRect(ox, oy, T, T);
    const panes = 6, pw = (T - 20) / panes;
    for (let i = 0; i < panes; i++) {
      const px = ox + 10 + i * pw;
      const cg = g.createLinearGradient(px, oy + 14, px, oy + T - 14);
      cg.addColorStop(0, "#4c5d6e");
      cg.addColorStop(0.5, "#364454");
      cg.addColorStop(1, "#2a3542");
      g.fillStyle = cg;
      g.fillRect(px + 3, oy + 14, pw - 6, T - 28);
    }
    // 전면 알루미늄 바 하이라이트
    g.fillStyle = "#5b6470";
    g.fillRect(ox, oy + T - 12, T, 12);
  }
  // (3,1) 1층 어두운 화강석 필로티 기둥·코어 외벽
  {
    const [ox, oy] = orig(3, 1);
    fillNeutralStone(ox, oy, "#474c54", 10, 4);
  }
  // (0,2) 옥상 초록 우레탄 방수 바닥
  {
    const [ox, oy] = orig(0, 2);
    g.fillStyle = "#2f7e58";
    g.fillRect(ox, oy, T, T);
    for (let i = 0; i < 320; i++) {
      g.fillStyle = rnd() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.06)";
      g.fillRect(ox + rnd() * T, oy + rnd() * T, 6 + rnd() * 20, 6 + rnd() * 20);
    }
  }
  // (1,2) 지하 회색 콘크리트 기단 (-6m)
  {
    const [ox, oy] = orig(1, 2);
    fillNeutralStone(ox, oy, "#6c7076", 8, 4);
  }
  // (2,2) 코니스/난간 두겁
  {
    const [ox, oy] = orig(2, 2);
    fillNeutralStone(ox, oy, "#b6b5b0", 6, 6);
  }
  // (3,2) 옥탑 엘리베이터 기계실 외벽
  {
    const [ox, oy] = orig(3, 2);
    fillNeutralStone(ox, oy, "#dfddd7", 8, 4);
    g.fillStyle = "#3c434d";
    g.fillRect(ox + 48, oy + 52, T - 96, 48);
    for (let y = oy + 58; y < oy + 94; y += 8) {
      g.fillStyle = "#5f6874";
      g.fillRect(ox + 52, y, T - 104, 3);
    }
  }

  const map = new THREE.CanvasTexture(colCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;
  map.needsUpdate = true;
  const emissiveMap = new THREE.CanvasTexture(emCanvas);
  emissiveMap.colorSpace = THREE.SRGBColorSpace;
  emissiveMap.anisotropy = 4;
  emissiveMap.needsUpdate = true;
  return { map, emissiveMap };
}

// 5층 한국형 다세대 필로티 빌라 원형 3종 지오메트리
// (1층 필로티 주차장·기둥 + 1층 전면 주차 캐노피 + 1층 유리 엘베홀 코어 + 2~5층 주거 + 옥탑 엘베실)
function buildPilotiVillaGeometries() {
  const WIN_A = [0, 0], WIN_B = [1, 0], BACK_WIN = [2, 0], SIDE = [3, 0];
  const LOBBY = [0, 1], PILOTI_WALL = [1, 1], CANOPY = [2, 1], DARK_STONE = [3, 1];
  const ROOF = [0, 2], SKIRT = [1, 2], CAP = [2, 2], PENT = [3, 2];

  function buildVilla(w, d, lobbyMode, frontTile) {
    const p = [];
    const h1 = 3.2;   // 1층 필로티 주차장·엘베홀 높이
    const h25 = 11.6; // 2~5층 주거부 (4층 × 2.9m)
    const topY = h1 + h25; // 14.8m

    // 지하 콘크리트 기단 (-6m)
    p.push(makeUvBox4(w - 0.12, VILLA_SKIRT, d - 0.12, 0, -VILLA_SKIRT * 0.5, 0, SKIRT));

    // 1층 필로티 주차장 뒤쪽 코어벽 (주차 베이 공간 확보를 위해 뒤로 후퇴)
    const coreD = d * 0.48;
    const coreZ = -d * 0.5 + coreD * 0.5;
    p.push(makeUvBox4(w - 0.4, h1, coreD, 0, h1 * 0.5, coreZ, [DARK_STONE, DARK_STONE, CAP, SKIRT, PILOTI_WALL, DARK_STONE]));

    // 1층 유리 엘베홀 코어 위치 (우측 / 좌측 / 중앙)
    const lobbyW = 3.3, lobbyD = d * 0.46;
    const lobbyX = lobbyMode === "right" ? (w * 0.5 - lobbyW * 0.5 - 0.35)
                 : lobbyMode === "left"  ? (-w * 0.5 + lobbyW * 0.5 + 0.35)
                 : 0;
    const lobbyZ = d * 0.5 - lobbyD * 0.5 - 0.55;
    p.push(makeUvBox4(lobbyW, h1, lobbyD, lobbyX, h1 * 0.5, lobbyZ, [DARK_STONE, DARK_STONE, CAP, SKIRT, LOBBY, DARK_STONE]));

    // 1층 전면 필로티 기둥 (주차 공간 앞쪽을 개방하고 어두운 화강석 기둥 배치)
    const colZ = d * 0.5 - 0.55;
    const colXs = lobbyMode === "center"
      ? [-w * 0.5 + 0.45, -w * 0.26, w * 0.26, w * 0.5 - 0.45]
      : [-w * 0.5 + 0.45, -w * 0.16, w * 0.16, w * 0.5 - 0.45];
    for (const cx of colXs) {
      if (Math.abs(cx - lobbyX) < lobbyW * 0.5 + 0.25) continue;
      p.push(makeUvBox4(0.56, h1, 0.56, cx, h1 * 0.5, colZ, DARK_STONE));
    }

    // 1층 주차장 + 엘베홀 전면 돌출 캐노피 (지붕판 + 전면 파시아 + 지지 브라켓 기둥)
    const canD = 1.45;
    const canZ = d * 0.5 + canD * 0.5 - 0.05;
    p.push(makeUvBox4(w - 0.2, 0.22, canD, 0, h1 - 0.12, canZ, [DARK_STONE, DARK_STONE, CANOPY, DARK_STONE, DARK_STONE, DARK_STONE]));
    // 캐노피 앞쪽 알루미늄 테두리 바 + 좌우/엘베홀 슬림 지지 기둥
    p.push(makeUvBox4(w - 0.14, 0.26, 0.14, 0, h1 - 0.14, d * 0.5 + canD - 0.08, DARK_STONE));
    for (const sx of [-w * 0.5 + 0.45, lobbyX - lobbyW * 0.46, lobbyX + lobbyW * 0.46, w * 0.5 - 0.45]) {
      p.push(makeUvBox4(0.16, h1 - 0.22, 0.16, sx, (h1 - 0.22) * 0.5, d * 0.5 + canD - 0.16, DARK_STONE));
    }

    // 2~5층 주거부 본체 (instanceColor 틴트로 동마다 은은하게 색상 변형)
    p.push(makeUvBox4(w, h25, d, 0, h1 + h25 * 0.5, 0, [SIDE, SIDE, ROOF, DARK_STONE, frontTile, BACK_WIN]));
    // 2층 하부·5층 상부 수평 석재 몰딩 띠 (건축적 입체감)
    p.push(makeUvBox4(w + 0.18, 0.22, d + 0.18, 0, h1 + 0.11, 0, CAP));
    p.push(makeUvBox4(w + 0.22, 0.24, d + 0.22, 0, topY - 0.12, 0, CAP));

    // 옥상 난간(파라펫)
    addAptParapet4(p, w, d, topY, 0.85, 0.34, SIDE, CAP);

    // 옥탑 엘리베이터 기계실 (1층 엘베홀 바로 위에 수직 정렬)
    p.push(makeUvBox4(3.2, 2.5, 3.1, lobbyX, topY + 1.25, Math.min(0, lobbyZ - 1.2), [PENT, PENT, CAP, CAP, PENT, PENT]));
    p.push(makeUvBox4(3.5, 0.22, 3.4, lobbyX, topY + 2.61, Math.min(0, lobbyZ - 1.2), CAP));

    const geo = mergeGeometries(p, false);
    p.forEach((g) => g.dispose());
    geo.computeBoundingSphere();
    return geo;
  }

  return [
    buildVilla(VILLA_PROTOS[0].w, VILLA_PROTOS[0].d, "right",  WIN_A), // 0: 우측 엘베홀 13.0×9.6m
    buildVilla(VILLA_PROTOS[1].w, VILLA_PROTOS[1].d, "left",   WIN_B), // 1: 좌측 엘베홀 11.6×9.2m
    buildVilla(VILLA_PROTOS[2].w, VILLA_PROTOS[2].d, "center", WIN_A), // 2: 중앙 엘베홀 14.8×9.8m
  ];
}

// 초경량 주차 차량 2종 (승용차 + SUV, raw m 규격, 원점 = 바닥 중심)
function buildCarGeometries() {
  const BODY = [0, 0], GLASS = [1, 0], FRONT = [0, 1], WHEEL = [1, 1];

  // 0: 승용차 (폭 1.85m × 길이 4.55m × 높이 1.45m)
  const sedanParts = [
    makeUvBox(1.84, 0.58, 4.52, 0, 0.56, 0, [BODY, BODY, BODY, WHEEL, FRONT, BODY]),
    makeUvBox(1.56, 0.52, 2.25, 0, 1.09, -0.15, [GLASS, GLASS, BODY, BODY, GLASS, GLASS]),
    makeUvBox(0.32, 0.56, 0.58, -0.84, 0.28, 1.35, WHEEL),
    makeUvBox(0.32, 0.56, 0.58, 0.84, 0.28, 1.35, WHEEL),
    makeUvBox(0.32, 0.56, 0.58, -0.84, 0.28, -1.35, WHEEL),
    makeUvBox(0.32, 0.56, 0.58, 0.84, 0.28, -1.35, WHEEL),
  ];
  const sedan = mergeGeometries(sedanParts, false);
  sedanParts.forEach((g) => g.dispose());
  sedan.computeBoundingSphere();

  // 1: SUV (폭 1.92m × 길이 4.72m × 높이 1.72m)
  const suvParts = [
    makeUvBox(1.92, 0.68, 4.70, 0, 0.66, 0, [BODY, BODY, BODY, WHEEL, FRONT, BODY]),
    makeUvBox(1.68, 0.64, 3.05, 0, 1.30, -0.38, [GLASS, GLASS, BODY, BODY, GLASS, GLASS]),
    makeUvBox(0.35, 0.64, 0.66, -0.88, 0.32, 1.42, WHEEL),
    makeUvBox(0.35, 0.64, 0.66, 0.88, 0.32, 1.42, WHEEL),
    makeUvBox(0.35, 0.64, 0.66, -0.88, 0.32, -1.42, WHEEL),
    makeUvBox(0.35, 0.64, 0.66, 0.88, 0.32, -1.42, WHEEL),
  ];
  const suv = mergeGeometries(suvParts, false);
  suvParts.forEach((g) => g.dispose());
  suv.computeBoundingSphere();

  return [sedan, suv];
}

// 주차 구획선 1칸 원형 (2.55m × 5.1m 흰색 U자 주차선 + 카스토퍼)
function buildParkingBayGeometry() {
  const parts = [];
  const bw = 2.55, bd = 5.1, lw = 0.13, lh = 0.03;
  const addBar = (w, h, d, x, y, z) => {
    const g = new THREE.BoxGeometry(w, h, d);
    g.translate(x, y, z);
    const n = g.toNonIndexed();
    g.dispose();
    parts.push(n);
  };
  // 좌·우측 주차선 + 뒤쪽 끝선 + 카스토퍼(바퀴 멈춤턱)
  addBar(lw, lh, bd, -bw * 0.5, 0.04, 0);
  addBar(lw, lh, bd, bw * 0.5, 0.04, 0);
  addBar(bw + lw, lh, lw, 0, 0.04, -bd * 0.5);
  addBar(1.65, 0.13, 0.18, 0, 0.08, -bd * 0.5 + 0.85);
  const geo = mergeGeometries(parts, false);
  parts.forEach((g) => g.dispose());
  geo.computeBoundingSphere();
  return geo;
}

// 조경 화단 + 관목 원형 (길이 4.0m × 폭 1.4m, 화강석 경계석 + 초록 관목)
function buildPlanterGeometries() {
  const curb = new THREE.BoxGeometry(4.0, 0.42, 1.45);
  curb.translate(0, 0.16, 0);
  curb.computeBoundingSphere();

  const bushParts = [];
  for (const bx of [-1.25, 0, 1.25]) {
    const s = new THREE.DodecahedronGeometry(0.68, 0);
    s.scale(1.15, 0.78, 0.88);
    s.translate(bx, 0.64, 0);
    const n = s.toNonIndexed();
    s.dispose();
    bushParts.push(n);
  }
  const bush = mergeGeometries(bushParts, false);
  bushParts.forEach((g) => g.dispose());
  bush.computeBoundingSphere();
  return { curb, bush };
}

// 나무 벤치 원형 (1.8m × 0.6m)
function buildBenchGeometry() {
  const parts = [];
  const addB = (w, h, d, x, y, z) => {
    const g = new THREE.BoxGeometry(w, h, d);
    g.translate(x, y, z);
    const n = g.toNonIndexed();
    g.dispose();
    parts.push(n);
  };
  addB(1.8, 0.08, 0.46, 0, 0.46, 0);        // 좌판
  addB(1.8, 0.34, 0.07, 0, 0.74, -0.22);    // 등받이
  addB(0.10, 0.44, 0.42, -0.72, 0.22, 0);   // 좌 다리
  addB(0.10, 0.44, 0.42, 0.72, 0.22, 0);    // 우 다리
  const geo = mergeGeometries(parts, false);
  parts.forEach((g) => g.dispose());
  geo.computeBoundingSphere();
  return geo;
}

// 놀이터 한 세트(미끄럼틀 + 그네 2인승) — 안전매트 바닥과 분리된 지오메트리 2개를 돌려준다
// (바닥은 무채색 포장 위에 도드라지는 색, 놀이기구는 밝은 원색 하나로 단순화해 과부하 없이 가볍게)
function buildPlaygroundGeometries() {
  const addPart = (list, geo) => {
    geo.computeVertexNormals?.();
    const n = geo.index ? geo.toNonIndexed() : geo;
    if (n !== geo) geo.dispose();
    list.push(n);
  };
  const addBox = (list, w, h, d, x, y, z, rx = 0) => {
    const g = new THREE.BoxGeometry(w, h, d);
    if (rx) g.rotateX(rx);
    g.translate(x, y, z);
    addPart(list, g);
  };
  const addCyl = (list, rTop, rBot, h, x, y, z, rx = 0) => {
    const g = new THREE.CylinderGeometry(rTop, rBot, h, 6);
    if (rx) g.rotateX(rx);
    g.translate(x, y, z);
    addPart(list, g);
  };

  // 미끄럼틀(플랫폼+경사판+양옆 난간+사다리 기둥) — 전부 로컬 원점(0,0,0) 기준 상대 배치
  const equip = [];
  addBox(equip, 1.3, 0.12, 1.3, -1.7, 1.1, 0);          // 상단 플랫폼
  addBox(equip, 1.0, 0.08, 2.7, 0, 0.6, 1.05, -0.5);     // 경사 슬라이드판
  addBox(equip, 0.08, 0.5, 1.3, -2.25, 1.4, 0);          // 좌 난간
  addBox(equip, 0.08, 0.5, 1.3, -1.15, 1.4, 0);          // 우 난간
  addCyl(equip, 0.06, 0.06, 1.1, -2.2, 0.55, -0.55);     // 사다리 기둥 1
  addCyl(equip, 0.06, 0.06, 1.1, -1.2, 0.55, -0.55);     // 사다리 기둥 2

  // 그네(A자 지지대 4개+상단 바+좌석 2개)
  const SW_Z = -2.6, SW_HALF = 1.3;
  addCyl(equip, 0.07, 0.07, SW_HALF * 2, 0, 2.0, SW_Z, Math.PI / 2); // 상단 가로 바
  for (const side of [-1, 1]) {
    for (const lean of [-1, 1]) {
      const g = new THREE.CylinderGeometry(0.07, 0.09, 2.15, 6);
      g.translate(0, 1.075, 0);
      g.rotateX(lean * 0.4);
      g.translate(side * SW_HALF, 0, SW_Z);
      addPart(equip, g);
    }
  }
  addBox(equip, 0.42, 0.06, 0.22, -SW_HALF * 0.55, 0.95, SW_Z); // 좌석 1
  addBox(equip, 0.42, 0.06, 0.22, SW_HALF * 0.55, 0.95, SW_Z);  // 좌석 2

  const equipGeo = mergeGeometries(equip, false);
  equip.forEach((g) => g.dispose());
  equipGeo.computeBoundingSphere();

  // 안전 매트 바닥(미끄럼틀+그네를 한 번에 덮는 5m × 6.8m 패드)
  const groundGeo = new THREE.BoxGeometry(5.0, 0.08, 6.8);
  groundGeo.translate(-0.6, 0.02, -0.6);
  groundGeo.computeBoundingSphere();

  return { equipGeo, groundGeo };
}

// 지형에 밀착되는 단지 바닥 포장 메시 생성 (최대 변 길이 11m로 세분화)
function buildConformedComplexPaving(poly, getTerrainY, W) {
  const contour = poly.map(([x, z]) => new THREE.Vector2(x, z));
  const tris = THREE.ShapeUtils.triangulateShape(contour, []);
  if (!tris.length) return null;

  const posArr = [];
  const uvArr = [];
  const MAX_EDGE = 11.0;
  const TILE_RAW = 10.0;

  function emit(ax, az, bx, bz, cx, cz, depth) {
    const ab = Math.hypot(bx - ax, bz - az);
    const bc = Math.hypot(cx - bx, cz - bz);
    const ca = Math.hypot(ax - cx, az - cz);
    if (depth < 5 && Math.max(ab, bc, ca) > MAX_EDGE) {
      if (ab >= bc && ab >= ca) {
        const mx = (ax + bx) * 0.5, mz = (az + bz) * 0.5;
        emit(ax, az, mx, mz, cx, cz, depth + 1);
        emit(mx, mz, bx, bz, cx, cz, depth + 1);
      } else if (bc >= ab && bc >= ca) {
        const mx = (bx + cx) * 0.5, mz = (bz + cz) * 0.5;
        emit(ax, az, bx, bz, mx, mz, depth + 1);
        emit(ax, az, mx, mz, cx, cz, depth + 1);
      } else {
        const mx = (cx + ax) * 0.5, mz = (cz + az) * 0.5;
        emit(ax, az, bx, bz, mx, mz, depth + 1);
        emit(mx, mz, bx, bz, cx, cz, depth + 1);
      }
      return;
    }
    const pts = [[ax, az], [bx, bz], [cx, cz]];
    // 위쪽(+Y)을 향하도록 와인딩 정렬
    const cross = (bx - ax) * (cz - az) - (bz - az) * (cx - ax);
    const order = cross < 0 ? [0, 1, 2] : [0, 2, 1];
    for (const k of order) {
      const [rx, rz] = pts[k];
      const wx = rx * W, wz = rz * W;
      const wy = getTerrainY(wx, wz) + 0.045 * W;
      posArr.push(wx, wy, wz);
      uvArr.push(rx / TILE_RAW, rz / TILE_RAW);
    }
  }

  for (const [i0, i1, i2] of tris) {
    emit(poly[i0][0], poly[i0][1], poly[i1][0], poly[i1][1], poly[i2][0], poly[i2][1], 0);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(posArr, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvArr, 2));
  geo.computeVertexNormals();
  geo.computeBoundingSphere();
  return geo;
}

// ── 3) 지형 경사 맞춤 행렬 계산 (차량·주차선이 비탈길에서도 바퀴가 뜨지 않게 밀착) ──
const _upVec = new THREE.Vector3();
const _fwdVec = new THREE.Vector3();
const _rightVec = new THREE.Vector3();
const _basisM = new THREE.Matrix4();
const _scaleM = new THREE.Matrix4();

function makeTerrainAlignedMatrix(rx, rz, yawRad, sx, sy, sz, getTerrainY, W, yLiftRaw = 0) {
  const wx = rx * W, wz = rz * W;
  const wy = getTerrainY(wx, wz) + yLiftRaw * W;
  const eps = 1.2 * W;
  const yL = getTerrainY(wx - eps, wz);
  const yR = getTerrainY(wx + eps, wz);
  const yB = getTerrainY(wx, wz - eps);
  const yF = getTerrainY(wx, wz + eps);
  _upVec.set(-(yR - yL) / (2 * eps), 1, -(yF - yB) / (2 * eps)).normalize();

  // yawRad 방향의 전방 벡터(+Z)를 지형 접평면에 투영
  _fwdVec.set(Math.sin(yawRad), 0, Math.cos(yawRad));
  _fwdVec.addScaledVector(_upVec, -_fwdVec.dot(_upVec)).normalize();
  _rightVec.crossVectors(_upVec, _fwdVec).normalize();

  _basisM.makeBasis(_rightVec, _upVec, _fwdVec);
  _basisM.setPosition(wx, wy, wz);
  _scaleM.makeScale(sx * W, sy * W, sz * W);
  return _basisM.clone().multiply(_scaleM);
}

// ── 4) 단지 내부 자동 배치 계산 (주차선·차량·나무·화단·보안등·벤치) ──
export function computeAptComplexLayout({
  complexes = [],
  places = [],
  roads = [],
  parks = [],
  intersectionZones = [],
  fences = [],
  getTerrainY = null,
  isForbidden = null,
  worldScale = 0.15,
  buildingFootprints = {},
  typeStyles = {},
}) {
  const validComplexes = (complexes || []).filter((c) => c && Array.isArray(c.pts) && c.pts.length >= 3);
  if (!validComplexes.length) {
    return { pavings: [], buildings: [], villas: [], bays: [], cars: [], trees: [], planters: [], lamps: [], benches: [], playgrounds: [] };
  }

  const W = worldScale;

  // 공통 회피 데이터 사전 구축
  const roadSegs = [];
  for (const r of roads) {
    if (!r?.a || !r?.b) continue;
    const pts = sampleRoadPoly(r);
    const w = r.width || 10;
    const sw = r.sidewalk || 0;
    const clearHalf = w * 0.5 + sw + 1.2;
    for (let i = 0; i < pts.length - 1; i++) {
      roadSegs.push({ ax: pts[i][0], az: pts[i][1], bx: pts[i + 1][0], bz: pts[i + 1][1], clearHalf });
    }
  }
  const fenceSegs = fences
    .filter((f) => f?.a && f?.b)
    .map((f) => ({ ax: f.a[0], az: f.a[1], bx: f.b[0], bz: f.b[1], clearHalf: 2.0 }));

  const parkPolys = [];
  for (const pk of parks) {
    if (pk?.pts?.length >= 3) parkPolys.push(pk.pts.map((p) => [p[0], p[1]]));
    else if (pk && pk.x != null && pk.w != null) {
      const hw = pk.w * 0.5 + 2, hd = (pk.d ?? pk.w) * 0.5 + 2;
      parkPolys.push([[pk.x - hw, pk.z - hd], [pk.x + hw, pk.z - hd], [pk.x + hw, pk.z + hd], [pk.x - hw, pk.z + hd]]);
    }
  }
  for (const iz of intersectionZones) {
    if (iz?.pts?.length >= 3) parkPolys.push(iz.pts.map((p) => [p[0], p[1]]));
  }

  // 기존 건물(PLACES) OBB 목록
  const placeObbs = [];
  for (const p of places) {
    if (!p || !Number.isFinite(p.x) || !Number.isFinite(p.z)) continue;
    if (p.type === "버스정류장") continue;
    const fo = buildingFootprints[p.id];
    const st = typeStyles[p.type];
    const sr = p.scaleRatio ?? 1;
    let w = fo ? fo[0] : (st?.w ?? 16);
    let d = fo ? fo[1] : (st?.d ?? 12);
    if (!fo) { w *= sr; d *= sr; }
    const pad = p.type === "아파트" ? 3.2 : 2.6;
    const rotRad = p.rotationDeg != null ? (p.rotationDeg * Math.PI) / 180 : (p.diagonal ? Math.PI / 4 : 0);
    placeObbs.push({
      place: p,
      obb: makeObb(p.x, p.z, w * 0.5 + pad, d * 0.5 + pad, rotRad),
      rawW: w, rawD: d, rotRad,
    });
  }

  const pavings = [];
  const buildings = [];   // { typeIdx: 0|1|2, x, z, yaw, sx, sy, sz, colorHex }
  const villas = [];      // { typeIdx: 0|1|2, x, z, yaw, sx, sy, sz, colorHex }
  const bays = [];        // { x, z, yaw }
  const cars = [];        // { kind: 0|1, x, z, yaw, colorIdx }
  const trees = [];       // { x, z, scale, colorIdx }
  const planters = [];    // { x, z, yaw }
  const lamps = [];       // { x, z }
  const benches = [];     // { x, z, yaw }
  const playgrounds = []; // { x, z, yaw }

  function slopeTooSteep(cx, cz, radius, maxTan = 0.44) {
    if (!getTerrainY) return false;
    const y0 = getTerrainY(cx * W, cz * W);
    const y1 = getTerrainY((cx + radius) * W, cz * W);
    const y2 = getTerrainY((cx - radius) * W, cz * W);
    const y3 = getTerrainY(cx * W, (cz + radius) * W);
    const y4 = getTerrainY(cx * W, (cz - radius) * W);
    const minY = Math.min(y0, y1, y2, y3, y4);
    const maxY = Math.max(y0, y1, y2, y3, y4);
    return (maxY - minY) > radius * 2 * maxTan * W;
  }

  for (const complex of validComplexes) {
    const preset = APT_PRESETS[complex.style] || APT_PRESETS.classic;
    const buildingsOn = complex.buildings !== undefined ? !!complex.buildings : !!preset.buildings;
    const bldgType = complex.bldgType || preset.bldgType || "oldapt";
    const defaultFloors = bldgType === "villa" ? VILLA_BASE_FLOORS : OLD_APT_BASE_FLOORS;
    const floors = Number.isFinite(complex.floors) ? Math.max(2, Math.min(30, Math.round(complex.floors))) : (preset.floors ?? defaultFloors);
    const bldgDensity = complex.bldgDensity || preset.bldgDensity || "medium";
    const bldgPalette = complex.bldgPalette || preset.bldgPalette || "classic";
    const pavingKind = complex.paving ?? preset.paving;
    const parkingOn = complex.parking !== undefined ? !!complex.parking : preset.parking;
    const carFill = Number.isFinite(complex.carFill) ? Math.max(0, Math.min(1, complex.carFill)) : preset.carFill;
    const treeMode = complex.trees ?? preset.trees;
    const shrubsOn = complex.shrubs !== undefined ? !!complex.shrubs : preset.shrubs;
    const lampsOn = complex.lamps !== undefined ? !!complex.lamps : preset.lamps;
    const benchesOn = complex.benches !== undefined ? !!complex.benches : preset.benches;
    const playgroundOn = complex.playground !== undefined ? !!complex.playground : preset.playground;

    const poly = complex.pts;
    if (pavingKind && pavingKind !== "none") {
      pavings.push({ poly, kind: pavingKind });
    }

    const rnd = makeComplexRng(complex);

    // 이 단지 주변 건물·도로만 추려 고속 필터링
    let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
    for (const [x, z] of poly) {
      if (x < minX) minX = x; if (x > maxX) maxX = x;
      if (z < minZ) minZ = z; if (z > maxZ) maxZ = z;
    }
    const localPlaces = placeObbs.filter((po) =>
      po.obb.cx + po.obb.r >= minX - 10 && po.obb.cx - po.obb.r <= maxX + 10 &&
      po.obb.cz + po.obb.r >= minZ - 10 && po.obb.cz - po.obb.r <= maxZ + 10
    );
    const localRoads = roadSegs.filter((s) =>
      Math.max(s.ax, s.bx) + s.clearHalf >= minX - 6 && Math.min(s.ax, s.bx) - s.clearHalf <= maxX + 6 &&
      Math.max(s.az, s.bz) + s.clearHalf >= minZ - 6 && Math.min(s.az, s.bz) - s.clearHalf <= maxZ + 6
    );
    const localFences = fenceSegs.filter((s) =>
      Math.max(s.ax, s.bx) + 6 >= minX && Math.min(s.ax, s.bx) - 6 <= maxX &&
      Math.max(s.az, s.bz) + 6 >= minZ && Math.min(s.az, s.bz) - 6 <= maxZ
    );
    const localParks = parkPolys.filter((pk) => {
      let pMinX = Infinity, pMaxX = -Infinity, pMinZ = Infinity, pMaxZ = -Infinity;
      for (const [px, pz] of pk) {
        if (px < pMinX) pMinX = px; if (px > pMaxX) pMaxX = px;
        if (pz < pMinZ) pMinZ = pz; if (pz > pMaxZ) pMaxZ = pz;
      }
      return pMaxX >= minX - 6 && pMinX <= maxX + 6 && pMaxZ >= minZ - 6 && pMinZ <= maxZ + 6;
    });

    // 정렬 각도 결정: 지정값 있으면 사용, 없으면 단지 안 아파트 평균 방향 → 없으면 최장 변 각도
    let thetaRad = 0;
    if (Number.isFinite(complex.angle)) {
      thetaRad = (complex.angle * Math.PI) / 180;
    } else {
      const aptIn = localPlaces.filter((po) => po.place?.type === "아파트" && pointInPoly(po.place.x, po.place.z, poly));
      if (aptIn.length) {
        let sx = 0, sz = 0;
        for (const po of aptIn) { sx += Math.cos(po.rotRad); sz += Math.sin(po.rotRad); }
        thetaRad = Math.atan2(sz, sx);
      } else {
        let bestLen = -1;
        for (let i = 0; i < poly.length; i++) {
          const a = poly[i], b = poly[(i + 1) % poly.length];
          const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
          if (L > bestLen) { bestLen = L; thetaRad = Math.atan2(b[1] - a[1], b[0] - a[0]); }
        }
      }
    }

    const cosT = Math.cos(thetaRad), sinT = Math.sin(thetaRad);
    const cx0 = (minX + maxX) * 0.5, cz0 = (minZ + maxZ) * 0.5;
    // 로컬 (u, v) → raw (x, z)
    const toWorld = (u, v) => [cx0 + u * cosT - v * sinT, cz0 + u * sinT + v * cosT];
    const toLocal = (x, z) => {
      const dx = x - cx0, dz = z - cz0;
      return [dx * cosT + dz * sinT, -dx * sinT + dz * cosT];
    };

    let minU = Infinity, maxU = -Infinity, minV = Infinity, maxV = -Infinity;
    for (const [x, z] of poly) {
      const [u, v] = toLocal(x, z);
      if (u < minU) minU = u; if (u > maxU) maxU = u;
      if (v < minV) minV = v; if (v > maxV) maxV = v;
    }

    // 10m 2D 공간 해시 그리드로 O(1) 상호 충돌 판정 (대형 단지 여러 개도 수 ms 이내 완료)
    const occGrid = new Map();
    const OCC_CELL = 10;
    const addOccupied = (obb) => {
      const x0 = Math.floor((obb.cx - obb.r) / OCC_CELL);
      const x1 = Math.floor((obb.cx + obb.r) / OCC_CELL);
      const z0 = Math.floor((obb.cz - obb.r) / OCC_CELL);
      const z1 = Math.floor((obb.cz + obb.r) / OCC_CELL);
      for (let gx = x0; gx <= x1; gx++) {
        for (let gz = z0; gz <= z1; gz++) {
          const k = `${gx},${gz}`;
          let arr = occGrid.get(k);
          if (!arr) { arr = []; occGrid.set(k, arr); }
          arr.push(obb);
        }
      }
    };
    const overlapsOccupied = (obb) => {
      const x0 = Math.floor((obb.cx - obb.r) / OCC_CELL);
      const x1 = Math.floor((obb.cx + obb.r) / OCC_CELL);
      const z0 = Math.floor((obb.cz - obb.r) / OCC_CELL);
      const z1 = Math.floor((obb.cz + obb.r) / OCC_CELL);
      for (let gx = x0; gx <= x1; gx++) {
        for (let gz = z0; gz <= z1; gz++) {
          const arr = occGrid.get(`${gx},${gz}`);
          if (!arr) continue;
          for (let i = 0; i < arr.length; i++) {
            if (obbOverlap(obb, arr[i])) return true;
          }
        }
      }
      return false;
    };

    function isClear(cx, cz, hw, hd, rotRad, edgeInset = 1.6, checkSlope = true) {
      const obb = makeObb(cx, cz, hw, hd, rotRad);
      const pts = [[cx, cz], ...obb.corners];
      for (const [px, pz] of pts) {
        if (!pointInPoly(px, pz, poly)) return false;
        if (isForbidden && isForbidden(px * W, pz * W)) return false;
      }
      if (edgeInset > 0 && distToPolyEdge(cx, cz, poly) < edgeInset) return false;

      for (const pk of localParks) {
        for (const [px, pz] of pts) if (pointInPoly(px, pz, pk)) return false;
      }
      for (const s of localRoads) {
        const md = s.clearHalf + obb.r + 0.5;
        if (distToSegSq(cx, cz, s.ax, s.az, s.bx, s.bz) > md * md) continue;
        const cSq = s.clearHalf * s.clearHalf;
        for (const [px, pz] of pts) {
          if (distToSegSq(px, pz, s.ax, s.az, s.bx, s.bz) < cSq) return false;
        }
      }
      for (const f of localFences) {
        const md = f.clearHalf + obb.r;
        if (distToSegSq(cx, cz, f.ax, f.az, f.bx, f.bz) > md * md) continue;
        const cSq = f.clearHalf * f.clearHalf;
        for (const [px, pz] of pts) {
          if (distToSegSq(px, pz, f.ax, f.az, f.bx, f.bz) < cSq) return false;
        }
      }
      for (const po of localPlaces) {
        if (obbOverlap(obb, po.obb)) return false;
      }
      if (overlapsOccupied(obb)) return false;
      if (checkSlope && slopeTooSteep(cx, cz, Math.max(hw, hd))) return false;
      return true;
    }

    // 대형 건물(15층 아파트 / 5층 다세대 빌라) 전용 여유 검사 (모서리+변 중점 + 스커트 높이 검증)
    function isBuildingClear(cx, cz, hw, hd, rotRad, skirtDepth) {
      const obb = makeObb(cx, cz, hw, hd, rotRad);
      const c = obb.corners;
      const allPts = [
        [cx, cz], c[0], c[1], c[2], c[3],
        [(c[0][0] + c[1][0]) * 0.5, (c[0][1] + c[1][1]) * 0.5],
        [(c[1][0] + c[2][0]) * 0.5, (c[1][1] + c[2][1]) * 0.5],
        [(c[2][0] + c[3][0]) * 0.5, (c[2][1] + c[3][1]) * 0.5],
        [(c[3][0] + c[0][0]) * 0.5, (c[3][1] + c[0][1]) * 0.5],
      ];
      for (const [px, pz] of allPts) {
        if (!pointInPoly(px, pz, poly)) return false;
        if (isForbidden && isForbidden(px * W, pz * W)) return false;
      }
      for (const pk of localParks) {
        for (const [px, pz] of allPts) if (pointInPoly(px, pz, pk)) return false;
      }
      for (const s of localRoads) {
        const md = s.clearHalf + obb.r + 1.5;
        if (distToSegSq(cx, cz, s.ax, s.az, s.bx, s.bz) > md * md) continue;
        const cSq = (s.clearHalf + 1.2) ** 2;
        for (const [px, pz] of allPts) {
          if (distToSegSq(px, pz, s.ax, s.az, s.bx, s.bz) < cSq) return false;
        }
      }
      for (const f of localFences) {
        const md = f.clearHalf + obb.r + 1.0;
        if (distToSegSq(cx, cz, f.ax, f.az, f.bx, f.bz) > md * md) continue;
        const cSq = (f.clearHalf + 1.0) ** 2;
        for (const [px, pz] of allPts) {
          if (distToSegSq(px, pz, f.ax, f.az, f.bx, f.bz) < cSq) return false;
        }
      }
      for (const po of localPlaces) {
        if (obbOverlap(obb, po.obb)) return false;
      }
      if (overlapsOccupied(obb)) return false;
      if (getTerrainY) {
        let minY = Infinity, maxY = -Infinity;
        for (let i = 0; i < 5; i++) {
          const y = getTerrainY(allPts[i][0] * W, allPts[i][1] * W);
          if (!Number.isFinite(y)) return false;
          if (y < minY) minY = y;
          if (y > maxY) maxY = y;
        }
        // 지하 기단 안에 안정적으로 잠기도록 극단적 절벽만 제외
        if ((maxY - minY) > (skirtDepth - 1.0) * W) return false;
        if (slopeTooSteep(cx, cz, Math.min(hw, hd), 0.58)) return false;
      }
      return true;
    }

    // 4-0) 대형 구역 건물 자동 배치 (15층 한국형 구축아파트 또는 5층 다세대 필로티 빌라)
    // 주차장·조경·놀이터보다 먼저 자리를 잡아, 아래 단계들이 건물 사이 마당과 통로에 자연스럽게 배치된다.
    if (buildingsOn) {
      // Three.js rotation.y = -thetaRad → 로컬 +X가 +u(단지 정렬축), 로컬 +Z(정면)가 +v 방향
      const bldgYaw = Math.atan2(-sinT, cosT);

      if (bldgType === "villa") {
        // 5층 한국형 다세대 필로티 빌라 구역 (골목형 촘촘 배치 + 동마다 미세 색상 변형)
        const pal = VILLA_PALETTES[bldgPalette] || VILLA_PALETTES.classic;
        const rowPitch = bldgDensity === "sparse" ? 22.5 : bldgDensity === "dense" ? 15.8 : 18.8;
        const sideGap = bldgDensity === "sparse" ? 4.8 : bldgDensity === "dense" ? 2.4 : 3.4;
        const sy = floors / VILLA_BASE_FLOORS;
        let rowIdx = 0;

        for (let v = minV + 7.0; v <= maxV - 7.0; v += rowPitch, rowIdx++) {
          // 골목을 마주 보도록 홀/짝 열이 서로 마주 보거나 남향 정렬
          const faceSign = rowIdx % 2 === 0 ? 1 : -1;
          const rowYaw = faceSign > 0 ? bldgYaw : bldgYaw + Math.PI;
          const rowShift = (rowIdx % 2) * 3.5;
          let u = minU + 7.5 + rowShift;

          while (u <= maxU - 7.5) {
            // 3종(우측·좌측·중앙 엘베홀) 중 1종 선택, 자리 좁으면 작은 원형으로 폴백
            const firstPick = Math.floor(rnd() * VILLA_PROTOS.length);
            const tryOrder = [firstPick, 1, 0, 2].filter((x, idx, arr) => arr.indexOf(x) === idx);
            let placed = false;

            for (const pIdx of tryOrder) {
              const proto = VILLA_PROTOS[pIdx];
              const sx = 0.94 + rnd() * 0.12;
              const sz = 0.94 + rnd() * 0.10;
              const bw = proto.w * sx;
              const bd = proto.d * sz;
              const [bx, bz] = toWorld(u + bw * 0.5, v);

              if (isBuildingClear(bx, bz, bw * 0.5 + 1.0, bd * 0.5 + 1.4, rowYaw, VILLA_SKIRT)) {
                const occObb = makeObb(bx, bz, bw * 0.5 + 1.2, bd * 0.5 + 1.6, rowYaw);
                addOccupied(occObb);
                const placeEntry = { place: null, obb: makeObb(bx, bz, bw * 0.5 + 1.8, bd * 0.5 + 2.0, rowYaw), rawW: bw, rawD: bd, rotRad: rowYaw };
                localPlaces.push(placeEntry);
                placeObbs.push(placeEntry);

                villas.push({
                  typeIdx: pIdx,
                  x: bx, z: bz,
                  yaw: rowYaw + (rnd() - 0.5) * 0.03,
                  sx, sy, sz,
                  colorHex: pal[Math.floor(rnd() * pal.length)],
                });
                u += bw + sideGap + rnd() * 1.4;
                placed = true;
                break;
              }
            }
            if (!placed) u += 5.5;
          }
        }
      } else {
        // 15층 한국형 구축아파트 대단지 (일자 판상형·복도식 열 배치 + 동간 일조/주차 마당 확보)
        const pal = APT_BLDG_PALETTES[bldgPalette] || APT_BLDG_PALETTES.classic;
        const rowPitch = bldgDensity === "sparse" ? 54.0 : bldgDensity === "dense" ? 35.0 : 43.0;
        const sideGap = bldgDensity === "sparse" ? 12.0 : bldgDensity === "dense" ? 7.0 : 9.0;
        const lowRise = floors <= 6; // 6층 이하는 5층 원형을 늘이고 줄여 쓴다(15층을 눌러 창이 납작해지지 않게)
        const sy = lowRise ? floors / 5 : floors / OLD_APT_BASE_FLOORS;
        let rowIdx = 0;

        for (let v = minV + 10.5; v <= maxV - 10.5; v += rowPitch, rowIdx++) {
          // 짝·홀 열을 살짝 어긋나게 배치해 일조·조망·현실감 강화
          const rowShift = (rowIdx % 2) * 11.0;
          let u = minU + 12.0 + rowShift;

          while (u <= maxU - 12.0) {
            // 대형(52m) → 중대형(42m) → 소형(30m) 순으로 구역 폭에 맞게 꽉 채움
            const preferCorridor = rnd() < 0.38;
            const tryOrder = preferCorridor ? [1, 0, 2] : [0, 1, 2];
            let placed = false;

            for (const pIdx of tryOrder) {
              const proto = OLD_APT_PROTOS[pIdx];
              const sx = 0.96 + rnd() * 0.08;
              const sz = 0.96 + rnd() * 0.08;
              const bw = proto.w * sx;
              const bd = proto.d * sz;
              const [bx, bz] = toWorld(u + bw * 0.5, v);

              if (isBuildingClear(bx, bz, bw * 0.5 + 2.2, bd * 0.5 + 3.0, bldgYaw, OLD_APT_SKIRT)) {
                const occObb = makeObb(bx, bz, bw * 0.5 + 2.6, bd * 0.5 + 3.4, bldgYaw);
                addOccupied(occObb);
                const placeEntry = { place: null, obb: makeObb(bx, bz, bw * 0.5 + 3.2, bd * 0.5 + 4.0, bldgYaw), rawW: bw, rawD: bd, rotRad: bldgYaw };
                localPlaces.push(placeEntry);
                placeObbs.push(placeEntry);

                buildings.push({
                  typeIdx: lowRise ? pIdx + 3 : pIdx,
                  x: bx, z: bz,
                  yaw: bldgYaw,
                  sx, sy, sz,
                  colorHex: pal[Math.floor(rnd() * pal.length)],
                });
                u += bw + sideGap + rnd() * 2.5;
                placed = true;
                break;
              }
            }
            if (!placed) u += 10.0;
          }
        }
      }
    }

    // 4-A) 놀이터(미끄럼틀+그네 세트) — 주차열·조경수보다 먼저 자리를 잡아야 동 사이 마당에
    // 단지당 한두 곳이 자연스럽게 배치된다(뒤 단계들은 occGrid를 보고 이 자리를 자동으로 피해 간다).
    if (playgroundOn) {
      const pgStep = 46.0;
      for (let u = minU + 10; u <= maxU - 10; u += pgStep) {
        for (let v = minV + 10; v <= maxV - 10; v += pgStep) {
          if (rnd() > 0.8) continue;
          const yaw = thetaRad + (Math.floor(rnd() * 4) * Math.PI) / 2;
          const [px, pz] = toWorld(u + (rnd() - 0.5) * 6, v + (rnd() - 0.5) * 6);
          if (isClear(px, pz, 4.3, 3.6, yaw, 2.2, true)) {
            addOccupied(makeObb(px, pz, 4.3, 3.6, yaw));
            playgrounds.push({ x: px, z: pz, yaw });
          }
        }
      }
    }

    // 4-B) 지상 주차 구획선 + 주차 차량 (양면 주차열 + 주행통로·녹지 여유)
    if (parkingOn) {
      const bayW = 2.65;
      const bayD = 5.2;
      const aisleW = complex.style === "dense" ? 6.6 : complex.style === "modern" ? 9.5 : 8.0;
      const rowPitch = bayD * 2 + aisleW + 1.4;
      const bayYawA = Math.atan2(-sinT, cosT);     // +v 방향을 바라봄
      const bayYawB = bayYawA + Math.PI;            // -v 방향을 바라봄

      for (let vBlock = minV + 5.5; vBlock <= maxV - 5.5; vBlock += rowPitch) {
        for (const sub of [-1, 1]) {
          const vBay = vBlock + sub * (bayD * 0.5 + 0.35);
          const vAisleCheck = vBlock + sub * (bayD + 2.4);
          const yaw = sub > 0 ? bayYawA : bayYawB;
          let runCount = 0;

          for (let u = minU + 4.0; u <= maxU - 4.0; u += bayW) {
            // 일정 칸마다 조경 화단 섬 삽입(밀집형은 12칸, 일반형은 7칸, 신축 복합형은 5칸)
            const islandEvery = complex.style === "dense" ? 12 : complex.style === "modern" ? 5 : 7;
            if (runCount > 0 && runCount % islandEvery === 0) {
              runCount++;
              const [ix, iz] = toWorld(u, vBay);
              if (shrubsOn && isClear(ix, iz, 0.95, 2.2, yaw, 2.0, true)) {
                addOccupied(makeObb(ix, iz, 1.05, 2.3, yaw));
                planters.push({ x: ix, z: iz, yaw: yaw + Math.PI * 0.5 });
                if (treeMode !== "none") {
                  trees.push({
                    x: ix, z: iz,
                    scale: 0.8 + rnd() * 0.35,
                    colorIdx: Math.floor(rnd() * TREE_GREENS.length),
                  });
                }
              }
              continue;
            }

            const [bx, bz] = toWorld(u, vBay);
            const [ax, az] = toWorld(u, vAisleCheck);
            // 차량 진출입 통로가 건물에 막히지 않았는지 가볍게 확인
            let aisleBlocked = false;
            for (const po of localPlaces) {
              if (obbOverlap(makeObb(ax, az, 1.0, 1.0, 0), po.obb)) { aisleBlocked = true; break; }
            }
            if (aisleBlocked) continue;

            if (isClear(bx, bz, bayW * 0.48, bayD * 0.48, yaw, 2.6, true)) {
              addOccupied(makeObb(bx, bz, bayW * 0.5, bayD * 0.5, yaw));
              bays.push({ x: bx, z: bz, yaw });
              runCount++;

              if (rnd() < carFill) {
                const carKind = rnd() < 0.58 ? 0 : 1; // 승용차 58%, SUV 42%
                const reversed = rnd() < 0.8; // 한국 아파트는 후면 주차 비율 높음
                const jitter = (rnd() - 0.5) * 0.09;
                cars.push({
                  kind: carKind,
                  x: bx,
                  z: bz,
                  yaw: (reversed ? yaw : yaw + Math.PI) + jitter,
                  colorIdx: Math.floor(rnd() * CAR_COLORS.length),
                });
              }
            }
          }
        }
      }
    }

    // 4-C) 화단·관목 (건물 주변 & 외곽 경계선 따라 정돈된 녹지)
    if (shrubsOn) {
      for (let i = 0; i < poly.length; i++) {
        const a = poly[i], b = poly[(i + 1) % poly.length];
        const segLen = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (segLen < 6) continue;
        const ux = (b[0] - a[0]) / segLen, uz = (b[1] - a[1]) / segLen;
        const edgeYaw = Math.atan2(-uz, ux);
        // 안쪽 법선 찾기
        const mx = (a[0] + b[0]) * 0.5, mz = (a[1] + b[1]) * 0.5;
        const inSign = pointInPoly(mx - uz * 2.5, mz + ux * 2.5, poly) ? 1 : -1;
        const inX = -uz * inSign, inZ = ux * inSign;

        for (let s = 3.5; s < segLen - 3.5; s += 5.4) {
          const px = a[0] + ux * s + inX * 1.9;
          const pz = a[1] + uz * s + inZ * 1.9;
          if (isClear(px, pz, 2.05, 0.85, edgeYaw, 0.9, true)) {
            addOccupied(makeObb(px, pz, 2.15, 0.95, edgeYaw));
            planters.push({ x: px, z: pz, yaw: edgeYaw });
          }
        }
      }
    }

    // 4-D) 단지 조경수 (외곽 가로수 + 빈 마당·건물 사이 조경수)
    if (treeMode !== "none") {
      const spacing = treeMode === "high" ? 11 : treeMode === "low" ? 20 : 15; // 나무는 곁들이는 정도로만
      const keepProb = treeMode === "high" ? 0.85 : treeMode === "low" ? 0.52 : 0.7;

      // 외곽선을 따라 일정 간격으로 단지 경계 조경수
      for (let i = 0; i < poly.length; i++) {
        const a = poly[i], b = poly[(i + 1) % poly.length];
        const segLen = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (segLen < 5) continue;
        const ux = (b[0] - a[0]) / segLen, uz = (b[1] - a[1]) / segLen;
        const mx = (a[0] + b[0]) * 0.5, mz = (a[1] + b[1]) * 0.5;
        const inSign = pointInPoly(mx - uz * 2.5, mz + ux * 2.5, poly) ? 1 : -1;
        const inX = -uz * inSign, inZ = ux * inSign;
        for (let s = 4; s < segLen - 4; s += spacing * 0.95) {
          if (rnd() > keepProb + 0.12) continue;
          const tx = a[0] + ux * s + inX * 2.8;
          const tz = a[1] + uz * s + inZ * 2.8;
          if (isClear(tx, tz, 1.5, 1.5, 0, 1.2, false)) {
            addOccupied(makeObb(tx, tz, 2.2, 2.2, 0));
            trees.push({
              x: tx, z: tz,
              scale: 0.78 + rnd() * 0.52,
              colorIdx: Math.floor(rnd() * TREE_GREENS.length),
            });
          }
        }
      }

      // 단지 내부 빈 마당(건물·주차칸·도로를 피한 곳)에 조경수 추가
      for (let u = minU + 4; u <= maxU - 4; u += spacing) {
        for (let v = minV + 4; v <= maxV - 4; v += spacing) {
          if (rnd() > keepProb) continue;
          const [tx, tz] = toWorld(u + (rnd() - 0.5) * 3.2, v + (rnd() - 0.5) * 3.2);
          if (isClear(tx, tz, 1.8, 1.8, 0, 2.4, false)) {
            addOccupied(makeObb(tx, tz, 2.6, 2.6, 0));
            trees.push({
              x: tx, z: tz,
              scale: 0.75 + rnd() * 0.58,
              colorIdx: Math.floor(rnd() * TREE_GREENS.length),
            });
          }
        }
      }
    }

    // 4-E) 단지 내 보안등 (가로등) + 쉼터 벤치
    if (lampsOn) {
      const lampStep = 24.0;
      for (let u = minU + 8; u <= maxU - 8; u += lampStep) {
        for (let v = minV + 8; v <= maxV - 8; v += lampStep) {
          const [lx, lz] = toWorld(u + (rnd() - 0.5) * 3, v + (rnd() - 0.5) * 3);
          if (isClear(lx, lz, 0.7, 0.7, 0, 2.0, false)) {
            addOccupied(makeObb(lx, lz, 1.0, 1.0, 0));
            lamps.push({ x: lx, z: lz });
          }
        }
      }
    }

    if (benchesOn) {
      const benchStep = parkingOn ? 28.0 : 18.0;
      for (let u = minU + 7; u <= maxU - 7; u += benchStep) {
        for (let v = minV + 7; v <= maxV - 7; v += benchStep) {
          if (rnd() > 0.65) continue;
          const [bx, bz] = toWorld(u + (rnd() - 0.5) * 4, v + (rnd() - 0.5) * 4);
          const yaw = thetaRad + (rnd() < 0.5 ? 0 : Math.PI * 0.5);
          if (isClear(bx, bz, 1.2, 0.8, yaw, 2.5, true)) {
            addOccupied(makeObb(bx, bz, 1.5, 1.1, yaw));
            benches.push({ x: bx, z: bz, yaw });
          }
        }
      }
    }

  }

  return { pavings, buildings, villas, bays, cars, trees, planters, lamps, benches, playgrounds };
}

// ── 5) 청크 기반 InstancedMesh 생성 & 가시성 컬링 ──
export function buildAptComplexes({
  scene,
  getTerrainY,
  worldScale,
  timeListeners,
  complexes = [],
  places = [],
  roads = [],
  parks = [],
  intersectionZones = [],
  fences = [],
  isForbidden = null,
  buildingFootprints = {},
  typeStyles = {},
}) {
  const emptyApi = {
    updateVisibility() {},
    setVisible() {},
    getStats: () => ({ complexes: 0, buildings: 0, villas: 0, bays: 0, cars: 0, trees: 0, planters: 0, lamps: 0, benches: 0, playgrounds: 0, totalChunks: 0, visibleDrawCalls: 0 }),
  };
  if (!scene || !Array.isArray(complexes) || !complexes.length) {
    if (typeof window !== "undefined") window.__aptComplexes = emptyApi;
    return emptyApi;
  }

  const W = worldScale;
  const layout = computeAptComplexLayout({
    complexes, places, roads, parks, intersectionZones, fences,
    getTerrainY, isForbidden, worldScale: W, buildingFootprints, typeStyles,
  });

  const group = new THREE.Group();
  group.name = "AptComplexesGroup";
  scene.add(group);
  const chunks = []; // { mesh, x, z, r, viewRange }

  // 1) 단지 바닥 포장 (포장 종류별 지형 밀착 메시)
  const pavingMats = {};
  for (const pv of layout.pavings) {
    const geo = buildConformedComplexPaving(pv.poly, getTerrainY, W);
    if (!geo) continue;
    if (!pavingMats[pv.kind]) {
      pavingMats[pv.kind] = new THREE.MeshStandardMaterial({
        map: makePavingTexture(pv.kind),
        roughness: pv.kind === "asphalt" ? 0.92 : 0.88,
        metalness: 0.02,
        polygonOffset: true,
        polygonOffsetFactor: -1,
        polygonOffsetUnits: -1,
      });
    }
    const mesh = new THREE.Mesh(geo, pavingMats[pv.kind]);
    mesh.receiveShadow = true;
    mesh.castShadow = false;
    mesh.matrixAutoUpdate = false;
    mesh.updateMatrix();
    group.add(mesh);
    chunks.push({ mesh, x: geo.boundingSphere.center.x, z: geo.boundingSphere.center.z, r: geo.boundingSphere.radius, viewRange: APT_VIEW_RANGE });
  }

  // 청크 단위 InstancedMesh 빌더 헬퍼
  function emitChunkedInstances(items, geo, mat, matrixFn, colorFn = null, viewRange = APT_VIEW_RANGE) {
    if (!items.length) return;
    const buckets = new Map();
    for (let i = 0; i < items.length; i++) {
      const it = items[i];
      const wx = it.x * W, wz = it.z * W;
      const key = `${Math.floor(wx / APT_CHUNK)},${Math.floor(wz / APT_CHUNK)}`;
      let list = buckets.get(key);
      if (!list) { list = []; buckets.set(key, list); }
      list.push(it);
    }
    buckets.forEach((list) => {
      const mesh = new THREE.InstancedMesh(geo, mat, list.length);
      for (let i = 0; i < list.length; i++) {
        mesh.setMatrixAt(i, matrixFn(list[i]));
        if (colorFn) mesh.setColorAt(i, colorFn(list[i]));
      }
      mesh.instanceMatrix.needsUpdate = true;
      if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
      mesh.computeBoundingSphere();
      mesh.castShadow = false;
      mesh.receiveShadow = true;
      mesh.matrixAutoUpdate = false;
      mesh.updateMatrix();
      group.add(mesh);
      chunks.push({
        mesh,
        x: mesh.boundingSphere.center.x,
        z: mesh.boundingSphere.center.z,
        r: mesh.boundingSphere.radius,
        viewRange,
      });
    });
  }

  // 1-A) 한국형 15층 구축아파트 (단일 공용 1024×1024 아틀라스 + 야간 발광 + 원형 3종 청크 InstancedMesh)
  if (layout.buildings.length) {
    const { map, emissiveMap } = oldAptAtlases();
    const oldAptMat = new THREE.MeshStandardMaterial({
      map,
      emissive: new THREE.Color(0xffd27f),
      emissiveMap,
      emissiveIntensity: 0,
      roughness: 0.88,
      metalness: 0.04,
    });
    // 0~2 = 15층 원형, 3~5 = 같은 원형의 5층(6층 이하로 고른 단지)
    const oldAptGeos = layout.buildings.some((b) => b.typeIdx >= 3) ? [...buildOldAptGeometries(), ...buildOldAptGeometries(true)] : buildOldAptGeometries();
    const tmpObj = new THREE.Object3D();
    const colorCache = new Map();
    const getColor = (hex) => {
      let c = colorCache.get(hex);
      if (!c) { c = new THREE.Color(hex); colorCache.set(hex, c); }
      return c;
    };
    const bldgMatrix = (b) => {
      const wx = b.x * W, wz = b.z * W;
      // 경사지에서는 중심보다 살짝(+0.25m) 올려 1층 현관이 파묻히지 않고 지하 -9m 기단이 자연스럽게 받쳐줌
      tmpObj.position.set(wx, getTerrainY(wx, wz) + 0.25 * W, wz);
      tmpObj.rotation.set(0, b.yaw, 0);
      tmpObj.scale.set(b.sx * W, b.sy * W, b.sz * W);
      tmpObj.updateMatrix();
      return tmpObj.matrix.clone();
    };
    for (let t = 0; t < oldAptGeos.length; t++) {
      const items = layout.buildings.filter((b) => b.typeIdx === t);
      emitChunkedInstances(items, oldAptGeos[t], oldAptMat, bldgMatrix, (b) => getColor(b.colorHex), APT_BLDG_VIEW_RANGE);
    }
    if (Array.isArray(timeListeners)) {
      timeListeners.push((_h, nightLevel) => {
        oldAptMat.emissiveIntensity = nightLevel > 0.15 ? Math.min(1, (nightLevel - 0.15) / 0.75) * 1.15 : 0;
      });
    }
  }

  // 1-B) 한국형 5층 다세대 필로티 빌라 (1층 주차장 캐노피·유리 엘베홀 + 2~5층 동별 미세 색상 변형)
  if (layout.villas.length) {
    const { map, emissiveMap } = makePilotiVillaAtlases();
    const villaMat = new THREE.MeshStandardMaterial({
      map,
      emissive: new THREE.Color(0xffd27f),
      emissiveMap,
      emissiveIntensity: 0,
      roughness: 0.85,
      metalness: 0.05,
    });
    const villaGeos = buildPilotiVillaGeometries();
    const tmpObj = new THREE.Object3D();
    const colorCache = new Map();
    const getColor = (hex) => {
      let c = colorCache.get(hex);
      if (!c) { c = new THREE.Color(hex); colorCache.set(hex, c); }
      return c;
    };
    const villaMatrix = (v) => {
      const wx = v.x * W, wz = v.z * W;
      tmpObj.position.set(wx, getTerrainY(wx, wz) + 0.18 * W, wz);
      tmpObj.rotation.set(0, v.yaw, 0);
      tmpObj.scale.set(v.sx * W, v.sy * W, v.sz * W);
      tmpObj.updateMatrix();
      return tmpObj.matrix.clone();
    };
    for (let t = 0; t < villaGeos.length; t++) {
      const items = layout.villas.filter((v) => v.typeIdx === t);
      emitChunkedInstances(items, villaGeos[t], villaMat, villaMatrix, (v) => getColor(v.colorHex), APT_VILLA_VIEW_RANGE);
    }
    if (Array.isArray(timeListeners)) {
      timeListeners.push((_h, nightLevel) => {
        villaMat.emissiveIntensity = nightLevel > 0.15 ? Math.min(1, (nightLevel - 0.15) / 0.75) * 1.2 : 0;
      });
    }
  }

  // 2) 주차 구획선 + 카스토퍼
  if (layout.bays.length) {
    const bayGeo = buildParkingBayGeometry();
    const bayMat = new THREE.MeshStandardMaterial({ color: 0xf4f5f7, roughness: 0.78 });
    emitChunkedInstances(
      layout.bays, bayGeo, bayMat,
      (b) => makeTerrainAlignedMatrix(b.x, b.z, b.yaw, 1, 1, 1, getTerrainY, W, 0.04)
    );
  }

  // 3) 주차 차량 (승용차 + SUV 2종, 단일 공용 아틀라스 재질 + instanceColor 도색)
  if (layout.cars.length) {
    const [sedanGeo, suvGeo] = buildCarGeometries();
    const carMat = new THREE.MeshStandardMaterial({
      map: makeCarAtlas(),
      roughness: 0.42,
      metalness: 0.18,
    });
    const colorCache = CAR_COLORS.map((hex) => new THREE.Color(hex));
    const sedans = layout.cars.filter((c) => c.kind === 0);
    const suvs = layout.cars.filter((c) => c.kind === 1);
    emitChunkedInstances(
      sedans, sedanGeo, carMat,
      (c) => makeTerrainAlignedMatrix(c.x, c.z, c.yaw, 1, 1, 1, getTerrainY, W, 0.04),
      (c) => colorCache[c.colorIdx % colorCache.length]
    );
    emitChunkedInstances(
      suvs, suvGeo, carMat,
      (c) => makeTerrainAlignedMatrix(c.x, c.z, c.yaw, 1, 1, 1, getTerrainY, W, 0.04),
      (c) => colorCache[c.colorIdx % colorCache.length]
    );
  }

  // 4) 조경수 (줄기 + 수관 2개 InstancedMesh)
  if (layout.trees.length) {
    const trunkGeo = new THREE.CylinderGeometry(0.22, 0.34, 2.7, 6);
    trunkGeo.translate(0, 1.35, 0);
    trunkGeo.computeBoundingSphere();
    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6b4c35, roughness: 0.92 });

    const crownParts = [];
    for (const [ox, oy, oz, r] of [[0, 3.6, 0, 1.65], [0.7, 3.1, 0.4, 1.15], [-0.65, 3.2, -0.35, 1.1]]) {
      const s = new THREE.DodecahedronGeometry(r, 0);
      s.translate(ox, oy, oz);
      const n = s.toNonIndexed();
      s.dispose();
      crownParts.push(n);
    }
    const crownGeo = mergeGeometries(crownParts, false);
    crownParts.forEach((g) => g.dispose());
    crownGeo.computeBoundingSphere();
    const crownMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.85 });
    const greenCache = TREE_GREENS.map((hex) => new THREE.Color(hex));
    const tmpObj = new THREE.Object3D();

    const treeMatrix = (t) => {
      const wx = t.x * W, wz = t.z * W;
      tmpObj.position.set(wx, getTerrainY(wx, wz) - 0.1 * W, wz);
      tmpObj.rotation.set(0, ((t.x * 3.1 + t.z * 1.7) % 6.28), 0);
      tmpObj.scale.setScalar(t.scale * W);
      tmpObj.updateMatrix();
      return tmpObj.matrix.clone();
    };
    emitChunkedInstances(layout.trees, trunkGeo, trunkMat, treeMatrix);
    emitChunkedInstances(layout.trees, crownGeo, crownMat, treeMatrix, (t) => greenCache[t.colorIdx % greenCache.length]);
  }

  // 5) 화단 경계석 + 관목
  if (layout.planters.length) {
    const { curb, bush } = buildPlanterGeometries();
    const curbMat = new THREE.MeshStandardMaterial({ color: 0xbab7ae, roughness: 0.9 });
    const bushMat = new THREE.MeshStandardMaterial({ color: 0x3b763d, roughness: 0.88 });
    const planterMatrix = (p) => makeTerrainAlignedMatrix(p.x, p.z, p.yaw, 1, 1, 1, getTerrainY, W, 0.0);
    emitChunkedInstances(layout.planters, curb, curbMat, planterMatrix);
    emitChunkedInstances(layout.planters, bush, bushMat, planterMatrix);
  }

  // 6) 단지 보안등 (야간 timeListeners 연동 점등)
  let lampHeadMat = null;
  if (layout.lamps.length) {
    const poleGeo = new THREE.CylinderGeometry(0.08, 0.12, 4.2, 6);
    poleGeo.translate(0, 2.1, 0);
    poleGeo.computeBoundingSphere();
    const poleMat = new THREE.MeshStandardMaterial({ color: 0x383d45, roughness: 0.65, metalness: 0.35 });

    const headGeo = new THREE.SphereGeometry(0.28, 8, 6);
    headGeo.translate(0, 4.3, 0);
    headGeo.computeBoundingSphere();
    lampHeadMat = new THREE.MeshStandardMaterial({
      color: 0xf7f2dc,
      emissive: new THREE.Color(0xffd27a),
      emissiveIntensity: 0,
      roughness: 0.4,
    });
    const tmpObj = new THREE.Object3D();
    const lampMatrix = (l) => {
      const wx = l.x * W, wz = l.z * W;
      tmpObj.position.set(wx, getTerrainY(wx, wz), wz);
      tmpObj.rotation.set(0, 0, 0);
      tmpObj.scale.setScalar(W);
      tmpObj.updateMatrix();
      return tmpObj.matrix.clone();
    };
    emitChunkedInstances(layout.lamps, poleGeo, poleMat, lampMatrix);
    emitChunkedInstances(layout.lamps, headGeo, lampHeadMat, lampMatrix);

    if (Array.isArray(timeListeners)) {
      timeListeners.push((_h, nightLevel) => {
        if (!lampHeadMat) return;
        lampHeadMat.emissiveIntensity = nightLevel > 0.15 ? Math.min(1, (nightLevel - 0.15) / 0.7) * 1.5 : 0;
      });
    }
  }

  // 7) 쉼터 벤치
  if (layout.benches.length) {
    const benchGeo = buildBenchGeometry();
    const benchMat = new THREE.MeshStandardMaterial({ color: 0x8c5a38, roughness: 0.82 });
    emitChunkedInstances(
      layout.benches, benchGeo, benchMat,
      (b) => makeTerrainAlignedMatrix(b.x, b.z, b.yaw, 1, 1, 1, getTerrainY, W, 0.04)
    );
  }

  // 8) 놀이터(미끄럼틀+그네) — 안전매트 바닥 + 기구, 각각 청크 InstancedMesh로
  if (layout.playgrounds.length) {
    const { equipGeo, groundGeo } = buildPlaygroundGeometries();
    const equipMat = new THREE.MeshStandardMaterial({ color: 0xe2572c, roughness: 0.6, metalness: 0.08 });
    const groundMat = new THREE.MeshStandardMaterial({ color: 0xc97a3a, roughness: 0.95 });
    const pgMatrix = (p) => makeTerrainAlignedMatrix(p.x, p.z, p.yaw, 1, 1, 1, getTerrainY, W, 0.02);
    emitChunkedInstances(layout.playgrounds, groundGeo, groundMat, pgMatrix);
    emitChunkedInstances(layout.playgrounds, equipGeo, equipMat, pgMatrix);
  }

  let enabled = true;
  let lastVisible = chunks.length;
  let viewRangeOverride = null;

  function updateVisibility(charPos) {
    if (!enabled) {
      group.visible = false;
      lastVisible = 0;
      return;
    }
    group.visible = true;
    if (!charPos) return;
    let visCount = 0;
    for (let i = 0; i < chunks.length; i++) {
      const c = chunks[i];
      const baseRange = c.viewRange || APT_VIEW_RANGE;
      const maxRange = viewRangeOverride != null
        ? (baseRange < APT_VIEW_RANGE ? Math.min(baseRange, viewRangeOverride) : viewRangeOverride)
        : baseRange;
      const vis = Math.hypot(c.x - charPos.x, c.z - charPos.z) - c.r < maxRange;
      c.mesh.visible = vis;
      if (vis) visCount++;
    }
    lastVisible = visCount;
  }

  const api = {
    group,
    chunks,
    updateVisibility,
    setViewRange(r) {
      viewRangeOverride = Number.isFinite(r) && r > 0 ? r : null;
    },
    setVisible(v) {
      enabled = !!v;
      group.visible = enabled;
    },
    getStats() {
      return {
        complexes: complexes.length,
        buildings: layout.buildings.length,
        villas: layout.villas.length,
        bays: layout.bays.length,
        cars: layout.cars.length,
        trees: layout.trees.length,
        planters: layout.planters.length,
        lamps: layout.lamps.length,
        benches: layout.benches.length,
        playgrounds: layout.playgrounds.length,
        totalChunks: chunks.length,
        visibleDrawCalls: lastVisible,
      };
    },
  };
  if (typeof window !== "undefined") window.__aptComplexes = api;
  return api;
}
