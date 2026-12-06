// ── 아파트 단지(지상) 자동 주차장·차량·조경 InstancedMesh 모듈 ──
// map_editor.html의 "🅿️ 아파트 단지"로 그린 구역(APT_COMPLEXES) 내부에서
// 기존 건물(PLACES)·도로/보도·공원·울타리·급경사를 자동으로 회피하고,
// 단지 바닥 포장·주차 구획선·주차 차량(승용차/SUV)·조경수·화단 관목·보안등·벤치를
// 초경량 InstancedMesh + 청크 컬링으로 자동 생성한다.

import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const APT_CHUNK = 90; // 월드 단위(약 600m) 구역 청크
const APT_VIEW_RANGE = 58; // 월드 단위(약 387m) 가시 반경

export const APT_PRESETS = {
  classic: {
    label: "구축 지상주차형",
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
    return { pavings: [], bays: [], cars: [], trees: [], planters: [], lamps: [], benches: [], playgrounds: [] };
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
  const bays = [];     // { x, z, yaw }
  const cars = [];     // { kind: 0|1, x, z, yaw, colorIdx }
  const trees = [];    // { x, z, scale, colorIdx }
  const planters = []; // { x, z, yaw }
  const lamps = [];    // { x, z }
  const benches = [];  // { x, z, yaw }
  const playgrounds = []; // { x, z, yaw }

  function slopeTooSteep(cx, cz, radius) {
    if (!getTerrainY) return false;
    const y0 = getTerrainY(cx * W, cz * W);
    const y1 = getTerrainY((cx + radius) * W, cz * W);
    const y2 = getTerrainY((cx - radius) * W, cz * W);
    const y3 = getTerrainY(cx * W, (cz + radius) * W);
    const y4 = getTerrainY(cx * W, (cz - radius) * W);
    const minY = Math.min(y0, y1, y2, y3, y4);
    const maxY = Math.max(y0, y1, y2, y3, y4);
    // 경사 24도(tan ≈ 0.44) 초과 절벽은 제외
    return (maxY - minY) > radius * 2 * 0.44 * W;
  }

  for (const complex of validComplexes) {
    const preset = APT_PRESETS[complex.style] || APT_PRESETS.classic;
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

    // 정렬 각도 결정: 지정값 있으면 사용, 없으면 단지 안 아파트 평균 방향 → 없으면 최장 변 각도
    let thetaRad = 0;
    if (Number.isFinite(complex.angle)) {
      thetaRad = (complex.angle * Math.PI) / 180;
    } else {
      const aptIn = localPlaces.filter((po) => po.place.type === "아파트" && pointInPoly(po.place.x, po.place.z, poly));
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

      for (const pk of parkPolys) {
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

    // 4-A) 지상 주차 구획선 + 주차 차량 (양면 주차열 + 주행통로·녹지 여유)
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

    // 4-B) 놀이터(미끄럼틀+그네 세트) — 나무·화단보다 먼저 자리를 잡아야 빽빽한 조경수에
    // 빈자리를 다 뺏기지 않는다(뒤 단계들은 occGrid를 보고 이 자리를 자동으로 피해 간다).
    // 자리를 넓게 써서 단지 안에 어쩌다 한두 곳만 생기게 한다.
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
      const spacing = treeMode === "high" ? 7.2 : treeMode === "low" ? 14.5 : 10.2;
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

  return { pavings, bays, cars, trees, planters, lamps, benches, playgrounds };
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
    getStats: () => ({ complexes: 0, bays: 0, cars: 0, trees: 0, planters: 0, lamps: 0, benches: 0, playgrounds: 0, totalChunks: 0, visibleDrawCalls: 0 }),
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
  const chunks = []; // { mesh, x, z, r }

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
    chunks.push({ mesh, x: geo.boundingSphere.center.x, z: geo.boundingSphere.center.z, r: geo.boundingSphere.radius });
  }

  // 청크 단위 InstancedMesh 빌더 헬퍼
  function emitChunkedInstances(items, geo, mat, matrixFn, colorFn = null) {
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
      });
    });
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
      const vis = Math.hypot(c.x - charPos.x, c.z - charPos.z) - c.r < APT_VIEW_RANGE;
      c.mesh.visible = vis;
      if (vis) visCount++;
    }
    lastVisible = visCount;
  }

  const api = {
    group,
    chunks,
    updateVisibility,
    setVisible(v) {
      enabled = !!v;
      group.visible = enabled;
    },
    getStats() {
      return {
        complexes: complexes.length,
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
