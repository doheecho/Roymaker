#!/usr/bin/env node
// 한국형 배경 주택(bg_houses_data.js) 자동 배치 생성기
// - map_data.js의 도로(ROAD_SEGMENTS)·기존 건물(PLACES, 실제 GLB 바운딩박스)·공원(PARKS)·
//   평지/경사 구역(TERRAIN_SHAPES)·울타리(FENCES)·교차로(INTERSECTION_ZONES)·금호파크힐스 단지를
//   정확히 회피하고, GameMap_ngii.glb 실제 지형 경사(코너 고저차 <= 5.0m)를 검증한 빈 주거지에만
//   한국형 빌라·상가주택·단독주택·옥탑방 다가구·연립주택을 배치한다.

import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
import * as M from "../map_data.js";
import { TERRAIN_ALIGN, TERRAIN_GLB_FILE } from "../terrain_align.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");

// 6종 원형 치수(raw m) — bg_houses.js와 동일 규격
const HOUSE_TYPES = [
  { id: 0, name: "붉은 벽돌 구형 빌라", w: 10.0, d: 8.0, h: 12.0 },
  { id: 1, name: "베이지·회색 석재 신축 빌라", w: 12.0, d: 9.0, h: 15.0 },
  { id: 2, name: "1층 상가+주택 근생", w: 11.0, d: 9.0, h: 10.0 },
  { id: 3, name: "박공지붕 단독주택", w: 9.0, d: 8.0, h: 7.5 },
  { id: 4, name: "옥탑방+파란 물탱크 다가구", w: 10.0, d: 9.0, h: 11.0 },
  { id: 5, name: "좁고 긴 골목 연립주택", w: 14.0, d: 7.0, h: 9.5 },
];

// 플레이 가능 동네 범위(금호동·신금호·행당동·응봉 일대)
const PLAYABLE_BOUNDS = { minX: -950, maxX: 1150, minZ: -1020, maxZ: 480 };
const TARGET_MAX_HOUSES = 900;
const MAX_CORNER_SLOPE_DIFF = 5.0; // 지하 기단(-6m) 안에 항상 잠기도록 코너 최대 고저차 5m 이내만 허용

// 결정론적 난수
let rngState = 20261203;
function rand() {
  rngState = (rngState * 1664525 + 1013904223) >>> 0;
  return rngState / 4294967296;
}
function randRange(a, b) {
  return a + (b - a) * rand();
}
function pickWeighted(pairs) {
  let sum = 0;
  for (const [, w] of pairs) sum += w;
  let r = rand() * sum;
  for (const [val, w] of pairs) {
    r -= w;
    if (r <= 0) return val;
  }
  return pairs[pairs.length - 1][0];
}

// ── 1) GLB 바운딩박스 로더 (KHR_mesh_quantization 정규화 지원) ──
const NORM_DIV = { 5120: 127, 5121: 255, 5122: 32767, 5123: 65535 };
const glbBoundsCache = new Map();

function matMul(a, b) {
  const o = new Array(16).fill(0);
  for (let c = 0; c < 4; c++) {
    for (let r = 0; r < 4; r++) {
      for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k];
    }
  }
  return o;
}
function nodeMat(n) {
  if (n.matrix) return n.matrix;
  const t = n.translation || [0, 0, 0];
  const q = n.rotation || [0, 0, 0, 1];
  const s = n.scale || [1, 1, 1];
  const [x, y, z, w] = q;
  const x2 = x + x, y2 = y + y, z2 = z + z;
  const xx = x * x2, xy = x * y2, xz = x * z2;
  const yy = y * y2, yz = y * z2, zz = z * z2;
  const wx = w * x2, wy = w * y2, wz = w * z2;
  return [
    (1 - (yy + zz)) * s[0], (xy + wz) * s[0], (xz - wy) * s[0], 0,
    (xy - wz) * s[1], (1 - (xx + zz)) * s[1], (yz + wx) * s[1], 0,
    (xz + wy) * s[2], (yz - wx) * s[2], (1 - (xx + yy)) * s[2], 0,
    t[0], t[1], t[2], 1,
  ];
}
const MAT_ID = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];

function getGlbLocalBounds(relPath) {
  if (glbBoundsCache.has(relPath)) return glbBoundsCache.get(relPath);
  const full = path.join(ROOT, relPath);
  if (!fs.existsSync(full)) {
    glbBoundsCache.set(relPath, null);
    return null;
  }
  const buf = fs.readFileSync(full);
  const jsonLen = buf.readUInt32LE(12);
  const gltf = JSON.parse(buf.toString("utf8", 20, 20 + jsonLen));
  const nodes = gltf.nodes || [];
  const meshes = gltf.meshes || [];
  const accs = gltf.accessors || [];
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
  function visit(idx, parentM) {
    const n = nodes[idx];
    if (!n) return;
    const m = matMul(parentM, nodeMat(n));
    if (n.mesh != null && meshes[n.mesh]) {
      for (const prim of meshes[n.mesh].primitives || []) {
        const ai = prim.attributes?.POSITION;
        if (ai == null) continue;
        const acc = accs[ai];
        if (!acc?.min || !acc?.max) continue;
        const div = acc.normalized ? (NORM_DIV[acc.componentType] || 1) : 1;
        for (let ix = 0; ix < 2; ix++) {
          for (let iy = 0; iy < 2; iy++) {
            for (let iz = 0; iz < 2; iz++) {
              const px = (ix ? acc.max[0] : acc.min[0]) / div;
              const py = (iy ? acc.max[1] : acc.min[1]) / div;
              const pz = (iz ? acc.max[2] : acc.min[2]) / div;
              const wx = m[0] * px + m[4] * py + m[8] * pz + m[12];
              const wz = m[2] * px + m[6] * py + m[10] * pz + m[14];
              if (wx < minX) minX = wx;
              if (wx > maxX) maxX = wx;
              if (wz < minZ) minZ = wz;
              if (wz > maxZ) maxZ = wz;
            }
          }
        }
      }
    }
    for (const c of n.children || []) visit(c, m);
  }
  const scene = gltf.scenes?.[gltf.scene ?? 0];
  for (const r of scene?.nodes || []) visit(r, MAT_ID);
  const res = Number.isFinite(minX) ? { minX, maxX, minZ, maxZ } : null;
  glbBoundsCache.set(relPath, res);
  return res;
}

// ── 2) 실제 지형(GameMap_ngii.glb) 높이 샘플러 (MeshoptDecoder) ──
async function loadTerrainSampler() {
  const decoderCandidates = [
    "/home/antigravity/.npm/_npx/a6797f7ff67bb1f2/node_modules/meshoptimizer/meshopt_decoder.mjs",
  ];
  let MeshoptDecoder = null;
  for (const cand of decoderCandidates) {
    if (fs.existsSync(cand)) {
      const mod = await import(cand);
      MeshoptDecoder = mod.MeshoptDecoder || mod.default;
      break;
    }
  }
  if (!MeshoptDecoder) {
    console.warn("[warn] MeshoptDecoder not found — skipping terrain slope validation");
    return null;
  }
  await MeshoptDecoder.ready;

  const buf = fs.readFileSync(path.join(ROOT, TERRAIN_GLB_FILE));
  const jsonLen = buf.readUInt32LE(12);
  const gltf = JSON.parse(buf.toString("utf8", 20, 20 + jsonLen));
  const binOff = 20 + jsonLen + 8;
  const bin = buf.subarray(binOff);
  const bvs = gltf.bufferViews || [];
  const accs = gltf.accessors || [];
  const nodes = gltf.nodes || [];
  const meshes = gltf.meshes || [];

  function decodeBufferView(bvIdx) {
    const bv = bvs[bvIdx];
    const ext = bv.extensions?.EXT_meshopt_compression;
    if (!ext) {
      return bin.subarray(bv.byteOffset || 0, (bv.byteOffset || 0) + bv.byteLength);
    }
    const src = bin.subarray(ext.byteOffset || 0, (ext.byteOffset || 0) + ext.byteLength);
    const out = new Uint8Array(ext.count * ext.byteStride);
    MeshoptDecoder.decodeGltfBuffer(out, ext.count, ext.byteStride, src, ext.mode, ext.filter || "NONE");
    return out;
  }

  const decodedViews = new Map();
  function getView(bvIdx) {
    if (!decodedViews.has(bvIdx)) decodedViews.set(bvIdx, decodeBufferView(bvIdx));
    return decodedViews.get(bvIdx);
  }

  function readAccessor(accIdx) {
    const acc = accs[accIdx];
    const bv = bvs[acc.bufferView];
    const raw = getView(acc.bufferView);
    const stride = bv.byteStride || 0;
    const baseOff = acc.byteOffset || 0;
    const numComp = acc.type === "SCALAR" ? 1 : acc.type === "VEC2" ? 2 : acc.type === "VEC3" ? 3 : 4;
    const compSize = acc.componentType === 5126 || acc.componentType === 5125 ? 4 : acc.componentType === 5123 || acc.componentType === 5122 ? 2 : 1;
    const step = stride || (numComp * compSize);
    const div = acc.normalized ? (NORM_DIV[acc.componentType] || 1) : 1;
    const dv = new DataView(raw.buffer, raw.byteOffset, raw.byteLength);
    const out = new Float32Array(acc.count * numComp);
    for (let i = 0; i < acc.count; i++) {
      const o = baseOff + i * step;
      for (let c = 0; c < numComp; c++) {
        let v = 0;
        const co = o + c * compSize;
        if (acc.componentType === 5126) v = dv.getFloat32(co, true);
        else if (acc.componentType === 5125) v = dv.getUint32(co, true);
        else if (acc.componentType === 5123) v = dv.getUint16(co, true);
        else if (acc.componentType === 5122) v = dv.getInt16(co, true);
        else if (acc.componentType === 5121) v = dv.getUint8(co);
        else if (acc.componentType === 5120) v = dv.getInt8(co);
        out[i * numComp + c] = v / div;
      }
    }
    return out;
  }

  // 플레이 가능 영역 삼각형만 2D 격자에 등록 (초고속 O(1) 높이 조회)
  const CELL = 25;
  const grid = new Map();
  const tris = [];
  const S = TERRAIN_ALIGN.scale;
  const OX = TERRAIN_ALIGN.offsetX;
  const OZ = TERRAIN_ALIGN.offsetZ;

  function addTri(ax, ay, az, bx, by, bz, cx, cy, cz) {
    const minX = Math.min(ax, bx, cx), maxX = Math.max(ax, bx, cx);
    const minZ = Math.min(az, bz, cz), maxZ = Math.max(az, bz, cz);
    if (maxX < PLAYABLE_BOUNDS.minX - 60 || minX > PLAYABLE_BOUNDS.maxX + 60) return;
    if (maxZ < PLAYABLE_BOUNDS.minZ - 60 || minZ > PLAYABLE_BOUNDS.maxZ + 60) return;
    const idx = tris.length;
    tris.push(ax, ay, az, bx, by, bz, cx, cy, cz);
    const x0 = Math.floor(minX / CELL), x1 = Math.floor(maxX / CELL);
    const z0 = Math.floor(minZ / CELL), z1 = Math.floor(maxZ / CELL);
    for (let gx = x0; gx <= x1; gx++) {
      for (let gz = z0; gz <= z1; gz++) {
        const k = `${gx},${gz}`;
        let list = grid.get(k);
        if (!list) { list = []; grid.set(k, list); }
        list.push(idx);
      }
    }
  }

  function visit(idx, parentM) {
    const n = nodes[idx];
    if (!n) return;
    const m = matMul(parentM, nodeMat(n));
    if (n.mesh != null && meshes[n.mesh]) {
      for (const prim of meshes[n.mesh].primitives || []) {
        if (prim.attributes?.POSITION == null) continue;
        const pos = readAccessor(prim.attributes.POSITION);
        const indices = prim.indices != null ? readAccessor(prim.indices) : null;
        const count = indices ? indices.length : pos.length / 3;
        for (let i = 0; i < count; i += 3) {
          const i0 = indices ? indices[i] : i;
          const i1 = indices ? indices[i + 1] : i + 1;
          const i2 = indices ? indices[i + 2] : i + 2;
          const p = (vi) => {
            const x = pos[vi * 3], y = pos[vi * 3 + 1], z = pos[vi * 3 + 2];
            const wx = (m[0] * x + m[4] * y + m[8] * z + m[12]) * S + OX;
            const wy = (m[1] * x + m[5] * y + m[9] * z + m[13]) * S;
            const wz = (m[2] * x + m[6] * y + m[10] * z + m[14]) * S + OZ;
            return [wx, wy, wz];
          };
          const [ax, ay, az] = p(i0);
          const [bx, by, bz] = p(i1);
          const [cx, cy, cz] = p(i2);
          addTri(ax, ay, az, bx, by, bz, cx, cy, cz);
        }
      }
    }
    for (const c of n.children || []) visit(c, m);
  }
  const scene = gltf.scenes?.[gltf.scene ?? 0];
  for (const r of scene?.nodes || []) visit(r, MAT_ID);

  console.log(`Loaded terrain triangles in playable area: ${tris.length / 9}`);
  return function sampleHeight(x, z) {
    const list = grid.get(`${Math.floor(x / CELL)},${Math.floor(z / CELL)}`);
    if (!list) return null;
    let bestY = null;
    for (let k = 0; k < list.length; k++) {
      const o = list[k];
      const ax = tris[o], ay = tris[o + 1], az = tris[o + 2];
      const bx = tris[o + 3], by = tris[o + 4], bz = tris[o + 5];
      const cx = tris[o + 6], cy = tris[o + 7], cz = tris[o + 8];
      const v0x = cx - ax, v0z = cz - az;
      const v1x = bx - ax, v1z = bz - az;
      const v2x = x - ax, v2z = z - az;
      const dot00 = v0x * v0x + v0z * v0z;
      const dot01 = v0x * v1x + v0z * v1z;
      const dot02 = v0x * v2x + v0z * v2z;
      const dot11 = v1x * v1x + v1z * v1z;
      const dot12 = v1x * v2x + v1z * v2z;
      const denom = dot00 * dot11 - dot01 * dot01;
      if (Math.abs(denom) < 1e-9) continue;
      const inv = 1 / denom;
      const u = (dot11 * dot02 - dot01 * dot12) * inv;
      const v = (dot00 * dot12 - dot01 * dot02) * inv;
      if (u >= -1e-4 && v >= -1e-4 && u + v <= 1 + 1e-4) {
        const y = ay + u * (cy - ay) + v * (by - ay);
        if (bestY === null || y > bestY) bestY = y;
      }
    }
    return bestY;
  };
}

// ── 3) 기하 유틸리티 (다각형·선분·OBB 충돌 판정) ──
function pointInPoly(x, z, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], zi = poly[i][1];
    const xj = poly[j][0], zj = poly[j][1];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

function distPtToSegSq(px, pz, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az;
  const lenSq = dx * dx + dz * dz;
  if (lenSq < 1e-9) return (px - ax) ** 2 + (pz - az) ** 2;
  let t = ((px - ax) * dx + (pz - az) * dz) / lenSq;
  if (t < 0) t = 0; else if (t > 1) t = 1;
  const cx = ax + t * dx, cz = az + t * dz;
  return (px - cx) ** 2 + (pz - cz) ** 2;
}

function obbCorners(cx, cz, hw, hd, rotRad) {
  // Three.js rotation.y: worldX = cx + lx*cos + lz*sin, worldZ = cz - lx*sin + lz*cos
  const c = Math.cos(rotRad), s = Math.sin(rotRad);
  return [
    [cx + (-hw) * c + (-hd) * s, cz - (-hw) * s + (-hd) * c],
    [cx + (hw) * c + (-hd) * s, cz - (hw) * s + (-hd) * c],
    [cx + (hw) * c + (hd) * s, cz - (hw) * s + (hd) * c],
    [cx + (-hw) * c + (hd) * s, cz - (-hw) * s + (hd) * c],
  ];
}

function obbOverlap(a, b) {
  // 빠른 외접원 가지치기
  const dx = a.cx - b.cx, dz = a.cz - b.cz;
  const maxR = a.radius + b.radius;
  if (dx * dx + dz * dz > maxR * maxR) return false;
  // SAT (4개 축)
  const axes = [
    [Math.cos(a.rot), -Math.sin(a.rot)],
    [Math.sin(a.rot), Math.cos(a.rot)],
    [Math.cos(b.rot), -Math.sin(b.rot)],
    [Math.sin(b.rot), Math.cos(b.rot)],
  ];
  for (const [ax, az] of axes) {
    let minA = Infinity, maxA = -Infinity;
    for (const [px, pz] of a.corners) {
      const p = px * ax + pz * az;
      if (p < minA) minA = p;
      if (p > maxA) maxA = p;
    }
    let minB = Infinity, maxB = -Infinity;
    for (const [px, pz] of b.corners) {
      const p = px * ax + pz * az;
      if (p < minB) minB = p;
      if (p > maxB) maxB = p;
    }
    if (maxA < minB || maxB < minA) return false;
  }
  return true;
}

function makeObb(cx, cz, hw, hd, rotRad) {
  return {
    cx, cz, hw, hd, rot: rotRad,
    radius: Math.hypot(hw, hd),
    corners: obbCorners(cx, cz, hw, hd, rotRad),
  };
}

// ── 4) 회피 구역 구성 (도로·건물·공원·단지·지형구역·교차로·울타리) ──
function sampleRoadPolyline(r) {
  const ax = r.a[0], az = r.a[1], bx = r.b[0], bz = r.b[1];
  if (!r.curve) return [[ax, az], [bx, bz]];
  const cx = r.curve[0], cz = r.curve[1];
  const len = Math.hypot(cx - ax, cz - az) + Math.hypot(bx - cx, bz - cz);
  const steps = Math.max(4, Math.min(24, Math.ceil(len / 10)));
  const pts = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const u = 1 - t;
    pts.push([
      u * u * ax + 2 * u * t * cx + t * t * bx,
      u * u * az + 2 * u * t * cz + t * t * bz,
    ]);
  }
  return pts;
}

const DEFAULT_TYPE_SIZE = {
  "아파트": [24, 16], "카페": [14, 12], "기타": [14, 12], "학교": [36, 22],
  "도서관": [16, 14], "보건소": [16, 14], "학원": [14, 12], "중형마트": [18, 14],
  "대형마트": [28, 22], "편의점": [12, 10], "식당": [13, 12], "상가": [16, 14],
  "공원": [30, 30], "지하철역": [16, 14], "버스정류장": [7, 6],
};

// 금호파크힐스 녹지 포켓(neighborhood3d.js buildParkHillsGreenGround와 동일) + 단지 전체 완충 폴리곤
const EXCLUSION_POLYS = [
  // 금파힐 통합 데크 전체 외곽 + 여유 완충
  [
    [-356, 158], [-356, -15], [-265, -182], [58, -182],
    [58, 158],
  ],
  // 101동 및 정문 서측 녹지
  [
    [-400.5, 153.3], [-426.0, 127.0], [-415.0, 72.0], [-375.0, 38.0],
    [-345.0, 12.0], [-341.0, 62.0], [-345.5, 91.4], [-336.0, 148.2], [-365.0, 154.0],
  ],
  // 신금호공원 (109~111동 남측)
  [
    [-334.3, 149.4], [-283.3, 151.6], [-278.6, 124.9], [-145.8, 132.4],
    [-120.0, 138.0], [-159.1, 212.0], [-235.0, 198.0], [-315.0, 176.0],
  ],
  // 북서측 외곽 녹지
  [
    [-341.0, 10.0], [-305.0, -55.0], [-255.0, -145.0], [-215.0, -172.0],
    [-231.0, -153.7], [-240.0, -146.9], [-226.1, -117.6], [-254.4, -90.4],
    [-288.9, -37.7], [-340.2, 6.6],
  ],
];

// TERRAIN_SHAPES(금북초 교정·진입로 등)와 INTERSECTION_ZONES 추가
for (const sh of M.TERRAIN_SHAPES || []) {
  if (sh.pts?.length >= 3) EXCLUSION_POLYS.push(sh.pts.map((p) => [p[0], p[1]]));
}
for (const iz of M.INTERSECTION_ZONES || []) {
  if (iz.pts?.length >= 3) EXCLUSION_POLYS.push(iz.pts.map((p) => [p[0], p[1]]));
}
for (const pk of M.PARKS || []) {
  if (pk.pts?.length >= 3) {
    EXCLUSION_POLYS.push(pk.pts.map((p) => [p[0], p[1]]));
  } else if (pk.x != null && pk.w != null) {
    const hw = pk.w / 2 + 6, hd = pk.d / 2 + 6;
    EXCLUSION_POLYS.push([
      [pk.x - hw, pk.z - hd], [pk.x + hw, pk.z - hd],
      [pk.x + hw, pk.z + hd], [pk.x - hw, pk.z + hd],
    ]);
  }
}

// 도로 선분(충돌 판정용)
const roadSegs = [];
const activeRoads = [];
for (const r of M.ROAD_SEGMENTS || []) {
  const pts = sampleRoadPolyline(r);
  const w = r.width || 10;
  const sw = r.sidewalk || 0;
  // 보도 바깥 + 1.5m 여유
  const clearHalf = w / 2 + Math.max(sw, w >= 20 ? 3.5 : 1.5) + 1.5;
  let inPlayable = false;
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
    if (
      Math.max(ax, bx) >= PLAYABLE_BOUNDS.minX - 40 && Math.min(ax, bx) <= PLAYABLE_BOUNDS.maxX + 40 &&
      Math.max(az, bz) >= PLAYABLE_BOUNDS.minZ - 40 && Math.min(az, bz) <= PLAYABLE_BOUNDS.maxZ + 40
    ) {
      inPlayable = true;
      roadSegs.push({ ax, az, bx, bz, clearHalf });
    }
  }
  if (inPlayable) activeRoads.push({ r, pts, w, sw });
}

// 울타리 선분
const fenceSegs = (M.FENCES || [])
  .filter((f) => f.a && f.b)
  .map((f) => ({ ax: f.a[0], az: f.a[1], bx: f.b[0], bz: f.b[1], clearHalf: 4.5 }));

// 기존 PLACES OBB 목록 (실제 GLB 치수 우선!)
const placeObbs = [];
for (const p of M.PLACES || []) {
  if (
    p.x < PLAYABLE_BOUNDS.minX - 250 || p.x > PLAYABLE_BOUNDS.maxX + 250 ||
    p.z < PLAYABLE_BOUNDS.minZ - 250 || p.z > PLAYABLE_BOUNDS.maxZ + 250
  ) continue;
  const rotRad = p.rotationDeg != null ? (p.rotationDeg * Math.PI) / 180 : (p.diagonal ? Math.PI / 4 : 0);
  const sr = p.scaleRatio ?? 1;
  const pad = p.type === "버스정류장" ? 4.5 : (p.type === "아파트" || p.type === "학교" ? 6.5 : 4.5);

  const b = p.model ? getGlbLocalBounds(p.model) : null;
  if (b) {
    const lcx = ((b.minX + b.maxX) * 0.5) * sr;
    const lcz = ((b.minZ + b.maxZ) * 0.5) * sr;
    const hw = ((b.maxX - b.minX) * 0.5) * sr + pad;
    const hd = ((b.maxZ - b.minZ) * 0.5) * sr + pad;
    const c = Math.cos(rotRad), s = Math.sin(rotRad);
    const wcx = p.x + lcx * c + lcz * s;
    const wcz = p.z - lcx * s + lcz * c;
    placeObbs.push(makeObb(wcx, wcz, hw, hd, rotRad));
  } else {
    const [dw, dd] = DEFAULT_TYPE_SIZE[p.type] || [14, 12];
    placeObbs.push(makeObb(p.x, p.z, dw / 2 + pad, dd / 2 + pad, rotRad));
  }
}

console.log(`Exclusion zones: ${placeObbs.length} places, ${roadSegs.length} road sub-segs, ${fenceSegs.length} fences, ${EXCLUSION_POLYS.length} polys`);

// ── 5) 배치 가능 여부 종합 검증 ──
const placedObbs = [];
const placedHouses = [];

function canPlace(cx, cz, hw, hd, rotRad, sampleHeight) {
  if (
    cx < PLAYABLE_BOUNDS.minX || cx > PLAYABLE_BOUNDS.maxX ||
    cz < PLAYABLE_BOUNDS.minZ || cz > PLAYABLE_BOUNDS.maxZ
  ) return false;

  const corners = obbCorners(cx, cz, hw, hd, rotRad);
  const testPts = [[cx, cz], ...corners];

  // 다각형 회피 구역 체크 (중심 + 4모서리)
  for (const poly of EXCLUSION_POLYS) {
    for (const [px, pz] of testPts) {
      if (pointInPoly(px, pz, poly)) return false;
    }
  }

  // 도로 및 보도 충돌 체크 (주택 외접원 + 각 모서리·변 중점)
  const midPts = [
    [(corners[0][0] + corners[1][0]) * 0.5, (corners[0][1] + corners[1][1]) * 0.5],
    [(corners[1][0] + corners[2][0]) * 0.5, (corners[1][1] + corners[2][1]) * 0.5],
    [(corners[2][0] + corners[3][0]) * 0.5, (corners[2][1] + corners[3][1]) * 0.5],
    [(corners[3][0] + corners[0][0]) * 0.5, (corners[3][1] + corners[0][1]) * 0.5],
  ];
  const allPts = [...testPts, ...midPts];
  for (const seg of roadSegs) {
    const cSq = seg.clearHalf * seg.clearHalf;
    // 빠른 중심 거리 체크
    const maxD = seg.clearHalf + Math.hypot(hw, hd) + 1;
    if (distPtToSegSq(cx, cz, seg.ax, seg.az, seg.bx, seg.bz) > maxD * maxD) continue;
    for (const [px, pz] of allPts) {
      if (distPtToSegSq(px, pz, seg.ax, seg.az, seg.bx, seg.bz) < cSq) return false;
    }
  }

  // 울타리 근접 회피
  for (const seg of fenceSegs) {
    const cSq = seg.clearHalf * seg.clearHalf;
    const maxD = seg.clearHalf + Math.hypot(hw, hd) + 1;
    if (distPtToSegSq(cx, cz, seg.ax, seg.az, seg.bx, seg.bz) > maxD * maxD) continue;
    for (const [px, pz] of testPts) {
      if (distPtToSegSq(px, pz, seg.ax, seg.az, seg.bx, seg.bz) < cSq) return false;
    }
  }

  // 기존 건물(PLACES) 충돌 체크
  const candObb = makeObb(cx, cz, hw, hd, rotRad);
  for (const pObb of placeObbs) {
    if (obbOverlap(candObb, pObb)) return false;
  }

  // 이미 배치된 배경 주택과 충돌 체크 (골목 틈새 +1.4m 패딩)
  const candPadded = makeObb(cx, cz, hw + 1.35, hd + 1.35, rotRad);
  for (const hObb of placedObbs) {
    if (obbOverlap(candPadded, hObb)) return false;
  }

  // 실제 지형 높이 및 경사(코너 고저차 <= 5.0m) 검증
  if (sampleHeight) {
    let minY = Infinity, maxY = -Infinity;
    for (const [px, pz] of testPts) {
      const y = sampleHeight(px, pz);
      if (y === null || !Number.isFinite(y)) return false;
      if (y < minY) minY = y;
      if (y > maxY) maxY = y;
    }
    if (maxY - minY > MAX_CORNER_SLOPE_DIFF) return false;
  }

  return true;
}

// ── 6) 도로를 따라 1열(도로변) + 2열(블록 안쪽 골목) 자동 채우기 ──
async function main() {
  const sampleHeight = await loadTerrainSampler();

  // 우리집(0, 0)에서 가까운 도로(금호동·금북초·신금호역·논골)부터 우선 배치
  const roadDist = (item) => {
    const mid = item.pts[Math.floor(item.pts.length / 2)];
    return Math.hypot(mid[0], mid[1]);
  };
  const sortedRoads = [...activeRoads].sort((a, b) => roadDist(a) - roadDist(b));

  function tryPlaceAlongRoad(roadItem, tier) {
    const { pts, w, sw } = roadItem;
    const isMain = w >= 20;
    if (tier === 2 && isMain) return; // 간선도로 뒤 2열은 건너뛰어 지나친 과밀 방지

    // 누적 길이 따라 일정 간격으로 후보점 생성
    const stepBase = isMain ? 16.5 : 13.5;
    let carry = randRange(3, 8);
    for (let i = 0; i < pts.length - 1; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
      const segLen = Math.hypot(bx - ax, bz - az);
      if (segLen < 1) continue;
      const ux = (bx - ax) / segLen;
      const uz = (bz - az) / segLen;
      // 도로 오른쪽 법선 (nx, nz)
      const nx = -uz, nz = ux;
      // 주택 앞면(+Z)이 도로를 향하도록 Three.js rotation.y 계산
      // 로컬 +Z가 (dirX, dirZ)를 향하려면 rotY = atan2(dirX, dirZ)
      for (let s = carry; s < segLen - 3; s += stepBase + randRange(-1.5, 3.0)) {
        if (placedHouses.length >= TARGET_MAX_HOUSES) return;
        const rx = ax + ux * s;
        const rz = az + uz * s;

        for (const side of [1, -1]) {
          if (placedHouses.length >= TARGET_MAX_HOUSES) return;
          // 2열은 확률적으로 채워 자연스러운 주택 블록 밀도 형성
          if (tier === 2 && rand() > 0.65) continue;

          const typeIdx = isMain
            ? pickWeighted([[2, 0.45], [1, 0.35], [0, 0.15], [5, 0.05]])
            : pickWeighted([
                [0, 0.24], // 붉은 벽돌 구형 빌라
                [1, 0.16], // 석재 필로티 신축 빌라
                [2, 0.14], // 1층 상가+주택
                [3, 0.16], // 박공지붕 단독주택
                [4, 0.18], // 옥탑방+파란 물탱크 다가구
                [5, 0.12], // 좁고 긴 골목 연립주택
              ]);

          const T = HOUSE_TYPES[typeIdx];
          const sx = Number(randRange(0.86, 1.14).toFixed(2));
          const sy = Number(randRange(0.88, 1.16).toFixed(2));
          const sz = Number(randRange(0.88, 1.12).toFixed(2));
          const hw = (T.w * sx) * 0.5;
          const hd = (T.d * sz) * 0.5;

          const baseOffset = w / 2 + Math.max(sw, isMain ? 3.5 : 1.5) + hd + randRange(2.0, 3.8);
          const offset = tier === 1 ? baseOffset : baseOffset + randRange(12.5, 16.5);
          const cx = rx + nx * side * offset;
          const cz = rz + nz * side * offset;

          // 도로 방향을 바라보는 각도 (-side * normal 방향이 앞면 +Z)
          const faceX = -nx * side;
          const faceZ = -nz * side;
          const jitterRad = randRange(-0.04, 0.04); // 약 ±2도 자연스러운 미세 틀어짐
          const rotRad = Math.atan2(faceX, faceZ) + jitterRad;

          if (canPlace(cx, cz, hw, hd, rotRad, sampleHeight)) {
            const rotDeg = Math.round((rotRad * 180) / Math.PI);
            const tintIdx = Math.floor(rand() * 8);
            placedObbs.push(makeObb(cx, cz, hw, hd, rotRad));
            placedHouses.push([
              typeIdx,
              Number(cx.toFixed(1)),
              Number(cz.toFixed(1)),
              rotDeg,
              sx,
              sy,
              sz,
              tintIdx,
            ]);
          }
        }
      }
      carry = Math.max(2, carry - segLen);
    }
  }

  for (const r of sortedRoads) tryPlaceAlongRoad(r, 1);
  console.log(`After Tier 1 (roadside): ${placedHouses.length} houses`);
  for (const r of sortedRoads) tryPlaceAlongRoad(r, 2);
  console.log(`After Tier 2 (inner block): ${placedHouses.length} houses`);

  // 타입별 분포 출력
  const counts = [0, 0, 0, 0, 0, 0];
  for (const h of placedHouses) counts[h[0]]++;
  console.log("Type distribution:", counts.map((c, i) => `${i}:${HOUSE_TYPES[i].name}=${c}`).join(" | "));

  // bg_houses_data.js 출력
  const lines = [
    "// ── 한국형 배경 주택 배치 데이터 (scripts/generate_bg_houses.mjs 자동 생성) ──",
    "// 형식: [typeIdx, rawX, rawZ, rotDeg, scaleX, scaleY, scaleZ, tintIdx]",
    "// - typeIdx: 0=붉은벽돌빌라, 1=석재필로티빌라, 2=1층상가근생, 3=박공단독주택, 4=옥탑방다가구, 5=골목연립주택",
    "// - rawX/rawZ: map_data.js와 동일한 raw 미터 좌표 (WORLD_SCALE 적용 전)",
    "// - rotDeg: Y축 회전(도), 앞면(+Z)이 도로를 향하도록 정렬",
    "// - scaleX/Y/Z: 가로·높이·깊이 배율 (0.86~1.16)",
    "// - tintIdx: 0~7 미세 색조 변주 팔레트 인덱스",
    "",
    "export const BG_HOUSE_TINTS = [",
    "  0xffffff, // 기본",
    "  0xf7f0e6, // 따뜻한 아이보리",
    "  0xedf0f4, // 차가운 밝은 회색",
    "  0xf6e9df, // 붉은 기 감도는 미색",
    "  0xede8de, // 오래된 회베이지",
    "  0xe6eaef, // 연한 청회색",
    "  0xf9f3ea, // 햇살 크림",
    "  0xebe3da, // 차분한 돌빛",
    "];",
    "",
    "export const BG_HOUSES = [",
    ...placedHouses.map((h) => `  [${h.join(", ")}],`),
    "];",
    "",
  ];
  const outPath = path.join(ROOT, "bg_houses_data.js");
  fs.writeFileSync(outPath, lines.join("\n"), "utf8");
  console.log(`Wrote ${placedHouses.length} houses to ${outPath} (${(fs.statSync(outPath).size / 1024).toFixed(1)} KB)`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
