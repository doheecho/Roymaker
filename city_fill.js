// ── 서울 성동구 느낌 "도시 자동 채움" ──
// 맵을 하나하나 설정하지 않아도 실제 동네처럼 보이게, 캐릭터 주변 구역(300m 칸)만 그때그때 만들어 붙이고
// 멀어지면 치운다(로딩 시간·메모리 그대로). 모든 배치는 위치 해시로 정해져서 다시 와도 똑같다.
//   1) 저층 주택가: 위성사진으로 미리 분류한 토지 이용 마스크(img/landuse_core.png, tools/make_landuse)에서
//      "저층 주택가" 칸만 빌라·다가구·단독·연립·근생으로 촘촘히 채운다. 큰길가 첫 줄은 간판 달린 상가 빌딩.
//      아파트 단지·산·강·학교·공원·기존 건물·도로는 자동으로 피한다.
//   2) 숲: 마스크의 "숲·녹지" 칸(응봉산·매봉산·서울숲·단지 녹지)에 활엽수·소나무.
//   3) 가로수: 보도 있는 큰길 양옆에 은행나무·플라타너스.
//   4) 전봇대 + 전깃줄: 주택가 골목·이면도로에 콘크리트 전주, 전선 늘어짐, 길 건너 집으로 들어가는 인입선.
//   5) 주차된 차: 차가 다니지 않는 좁은 골목 가장자리, 필로티 빌라 1층 주차장.
// 집은 bg_houses.js(placeHouses)에 넘겨 같은 재질·인스턴싱·빌라 정밀/간이 모델 전환을 그대로 쓴다.
import * as THREE from "three";

const CH = 300; // raw m — 채움 칸 크기
const SUB = 60; // raw m — 집 줄 방향을 정하는 작은 칸
const PU = 15.5, PN = 14.0; // 집 배치 격자(길 방향 / 길과 수직)
const LOWRISE = 120, FOREST = 240;
const CAR_TYPES = ["ray", "avante", "sorento", "granduer"];
const CAR_COLORS = [
  [0xf2f2f0, 34], [0xd9dadc, 12], [0xa9adb2, 12], [0x2b2d31, 18], [0x55585e, 7], [0x1f3550, 5], [0x8c1c22, 4], [0xcfc2a2, 4], [0x3c5a44, 2], [0x6f4a32, 2],
];

function hash3(a, b, c) {
  let h = Math.imul(a | 0, 0x27d4eb2d) ^ Math.imul(b | 0, 0x165667b1) ^ Math.imul(c | 0, 0x9e3779b1);
  h = Math.imul(h ^ (h >>> 15), 0x85ebca6b);
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
function rngFrom(a, b, c) {
  let s = (hash3(a, b, c) * 4294967296) >>> 0 || 1;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}
function pickW(r, pairs) {
  let tot = 0;
  for (const p of pairs) tot += p[1];
  let v = r * tot;
  for (const p of pairs) { v -= p[1]; if (v <= 0) return p[0]; }
  return pairs[pairs.length - 1][0];
}
function pointInPoly(x, z, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], zi = poly[i][1], xj = poly[j][0], zj = poly[j][1];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) inside = !inside;
  }
  return inside;
}
function segDist2(px, pz, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz;
  let t = l2 > 1e-9 ? ((px - ax) * dx + (pz - az) * dz) / l2 : 0;
  t = t < 0 ? 0 : t > 1 ? 1 : t;
  const cx = ax + t * dx - px, cz = az + t * dz - pz;
  return cx * cx + cz * cz;
}
function makeObb(cx, cz, hw, hd, rot) {
  const c = Math.cos(rot), s = Math.sin(rot);
  // 로컬 x축 = (c, -s), 로컬 z축 = (s, c) — three.js rotation.y와 같은 방향
  return {
    cx, cz, hw, hd, c, s, r: Math.hypot(hw, hd),
    corners: [
      [cx - hw * c - hd * s, cz + hw * s - hd * c],
      [cx + hw * c - hd * s, cz - hw * s - hd * c],
      [cx + hw * c + hd * s, cz - hw * s + hd * c],
      [cx - hw * c + hd * s, cz + hw * s + hd * c],
    ],
  };
}
function obbHit(a, b) {
  const dx = a.cx - b.cx, dz = a.cz - b.cz, rr = a.r + b.r;
  if (dx * dx + dz * dz > rr * rr) return false;
  const axes = [[a.c, -a.s], [a.s, a.c], [b.c, -b.s], [b.s, b.c]];
  for (const [ax, az] of axes) {
    let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
    for (const p of a.corners) { const v = p[0] * ax + p[1] * az; if (v < a0) a0 = v; if (v > a1) a1 = v; }
    for (const p of b.corners) { const v = p[0] * ax + p[1] * az; if (v < b0) b0 = v; if (v > b1) b1 = v; }
    if (a1 < b0 || b1 < a0) return false;
  }
  return true;
}

// 격자 공간 색인(raw m) — 칸마다 항목 목록
class Grid {
  constructor(cell) { this.cell = cell; this.map = new Map(); }
  key(i, j) { return i * 100003 + j; }
  add(item, x0, z0, x1, z1) {
    const c = this.cell;
    for (let i = Math.floor(x0 / c); i <= Math.floor(x1 / c); i++) {
      for (let j = Math.floor(z0 / c); j <= Math.floor(z1 / c); j++) {
        const k = this.key(i, j);
        let l = this.map.get(k);
        if (!l) this.map.set(k, (l = []));
        l.push(item);
      }
    }
  }
  // (x,z) 둘레 r 안의 칸들에 든 항목(중복 제거 안 함 — 호출하는 쪽이 stamp로 거른다)
  query(x, z, r, out) {
    const c = this.cell;
    out.length = 0;
    for (let i = Math.floor((x - r) / c); i <= Math.floor((x + r) / c); i++) {
      for (let j = Math.floor((z - r) / c); j <= Math.floor((z + r) / c); j++) {
        const l = this.map.get(this.key(i, j));
        if (l) for (let k = 0; k < l.length; k++) out.push(l[k]);
      }
    }
    return out;
  }
}

async function loadLanduse(url, metaUrl) {
  const [meta, img] = await Promise.all([
    fetch(metaUrl).then((r) => r.json()),
    new Promise((res, rej) => {
      const im = new Image();
      im.onload = () => res(im);
      im.onerror = rej;
      im.src = url;
    }),
  ]);
  const c = document.createElement("canvas");
  c.width = img.width;
  c.height = img.height;
  const g = c.getContext("2d", { willReadFrequently: true });
  g.drawImage(img, 0, 0);
  const rgba = g.getImageData(0, 0, img.width, img.height).data;
  const data = new Uint8Array(img.width * img.height);
  for (let i = 0; i < data.length; i++) {
    const v = rgba[i * 4];
    data[i] = v > 180 ? FOREST : v > 60 ? LOWRISE : 0;
  }
  const { cu, cv, cell } = meta;
  const W = img.width, H = img.height;
  return (x, z) => {
    const col = Math.floor((cu[0] * x + cu[1] * z + cu[2]) / cell);
    const row = Math.floor((cv[0] * x + cv[1] * z + cv[2]) / cell);
    if (col < 0 || row < 0 || col >= W || row >= H) return 0;
    return data[row * W + col];
  };
}

// ── 공용 지오메트리 ──
function mergeParts(parts) {
  // 색 없는 단순 합치기(위치·법선만) — 인덱스 없는 형태로 맞춘다
  const geos = parts.map((g) => (g.index ? g.toNonIndexed() : g));
  let n = 0;
  for (const g of geos) n += g.attributes.position.count;
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3);
  let o = 0;
  for (const g of geos) {
    pos.set(g.attributes.position.array, o * 3);
    nor.set(g.attributes.normal.array, o * 3);
    o += g.attributes.position.count;
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  out.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
  out.computeBoundingSphere();
  return out;
}
// 덩어리 수관은 면마다 꺾인 법선 대신 '공 바깥쪽' 법선을 줘서, 같은 삼각형 수로 둥글고 부드럽게 보이게 한다
function blobNormals(geo, cx, cy, cz) {
  const p = geo.attributes.position, n = geo.attributes.normal;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i) - cx, y = p.getY(i) - cy, z = p.getZ(i) - cz;
    const L = Math.hypot(x, y, z) || 1;
    n.setXYZ(i, x / L, y / L, z / L);
  }
  return geo;
}
function makeTreeGeos() {
  // 줄기(5각 원통, 높이 1·밑동 0, 위로 가늘어짐) — 인스턴스 배율로 키운다
  const trunk = new THREE.CylinderGeometry(0.13, 0.24, 1, 5, 1, true);
  trunk.translate(0, 0.5, 0);
  // 활엽수 수관: 20면체 두 덩이(지름 1 기준) — 숲(멀리서 보는 것)용
  const a = blobNormals(new THREE.IcosahedronGeometry(0.5, 0), 0, 0, 0);
  const b = new THREE.IcosahedronGeometry(0.36, 0);
  b.translate(0.22, 0.2, -0.12);
  blobNormals(b, 0.22, 0.2, -0.12);
  const broad = mergeParts([a, b]);
  // 가로수(가까이서 보는 것)용 — 한 단계 더 둥근 20면체 세 덩이
  const h1 = new THREE.IcosahedronGeometry(0.46, 1);
  h1.translate(0, -0.04, 0);
  blobNormals(h1, 0, -0.04, 0);
  const h2 = new THREE.IcosahedronGeometry(0.33, 1);
  h2.translate(0.24, 0.18, -0.1);
  blobNormals(h2, 0.24, 0.18, -0.1);
  const h3 = new THREE.IcosahedronGeometry(0.3, 1);
  h3.translate(-0.2, 0.16, 0.16);
  blobNormals(h3, -0.2, 0.16, 0.16);
  const broadHi = mergeParts([h1, h2, h3]);
  // 소나무: 원뿔 두 단
  const c1 = new THREE.ConeGeometry(0.5, 0.75, 6);
  c1.translate(0, 0.0, 0);
  const c2 = new THREE.ConeGeometry(0.36, 0.6, 6);
  c2.translate(0, 0.42, 0);
  const pine = mergeParts([c1, c2]);
  return { trunk, broad, broadHi, pine };
}
function makePoleGeos() {
  // 콘크리트 전주(높이 11m) + 완금(가로대) + 애자, A형은 변압기 둘
  const pole = new THREE.CylinderGeometry(0.15, 0.24, 11, 6, 1, true);
  pole.translate(0, 5.5, 0);
  const arm = new THREE.BoxGeometry(2.6, 0.14, 0.14);
  arm.translate(0, 10.1, 0);
  const arm2 = new THREE.BoxGeometry(1.6, 0.12, 0.12);
  arm2.translate(0, 9.2, 0);
  const base = [pole, arm, arm2];
  const plain = mergeParts(base);
  const t1 = new THREE.CylinderGeometry(0.42, 0.42, 1.15, 7);
  t1.translate(0, 7.7, 0.55);
  const t2 = new THREE.CylinderGeometry(0.36, 0.36, 1.0, 7);
  t2.translate(0, 7.7, -0.55);
  const trans = mergeParts([pole, arm, arm2, t1, t2]);
  return { plain, trans };
}

export async function createCityFill(opts) {
  const {
    scene, bgHouses, getTerrainY, worldScale: W, landuseUrl, landuseMetaUrl,
    roads = [], places = [], parks = [], intersectionZones = [], fences = [], aptComplexes = [],
    staticHouses = [], isForbidden = null, isShapeArea = null, buildingFootprints = {}, typeStyles = {},
    getCarModel = null, viewRange = 58,
  } = opts;
  let landuse;
  try {
    landuse = await loadLanduse(landuseUrl, landuseMetaUrl);
  } catch (e) {
    console.warn("[cityFill] 토지 이용 마스크를 못 불러와서 자동 채움을 끕니다", e);
    return null;
  }
  const TYPES = bgHouses.types;

  // ── 정적 색인 ──
  const stampOf = new WeakMap();
  let stamp = 1;
  const roadGrid = new Grid(40);
  const roadSegs = [];
  roads.forEach((r, ri) => {
    const pts = r.pts;
    if (!pts || pts.length < 2) return;
    const clearHouse = r.w * 0.5 + Math.max(r.sw, r.w >= 20 ? 3.0 : 1.0) + 1.2 + (r.deck ? 3 : 0);
    let cum = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
      const len = Math.hypot(bx - ax, bz - az);
      if (len < 1e-6) continue;
      const seg = { ri, ax, az, bx, bz, len, s0: cum, ux: (bx - ax) / len, uz: (bz - az) / len, w: r.w, sw: r.sw, clear: clearHouse, deck: r.deck, kind: r.kind };
      cum += len;
      roadSegs.push(seg);
      const e = clearHouse + 2;
      roadGrid.add(seg, Math.min(ax, bx) - e, Math.min(az, bz) - e, Math.max(ax, bx) + e, Math.max(az, bz) + e);
    }
    r.len = cum;
  });
  const polyGrid = new Grid(80);
  const addPoly = (pts, pad = 0) => {
    if (!pts || pts.length < 3) return;
    const poly = pts.map((p) => [p[0], p[1]]);
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const [x, z] of poly) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    polyGrid.add({ poly, pad }, x0 - pad, z0 - pad, x1 + pad, z1 + pad);
  };
  intersectionZones.forEach((z) => addPoly(z.pts));
  aptComplexes.forEach((c) => addPoly(c.pts || c.poly));
  for (const pk of parks) {
    if (pk?.pts?.length >= 3) addPoly(pk.pts);
    else if (pk && pk.x != null && pk.w != null) {
      const hw = pk.w * 0.5 + 5, hd = (pk.d ?? pk.w) * 0.5 + 5;
      addPoly([[pk.x - hw, pk.z - hd], [pk.x + hw, pk.z - hd], [pk.x + hw, pk.z + hd], [pk.x - hw, pk.z + hd]]);
    }
  }
  const obbGrid = new Grid(60);
  const addObb = (o) => obbGrid.add(o, o.cx - o.r, o.cz - o.r, o.cx + o.r, o.cz + o.r);
  const busStops = [];
  for (const p of places) {
    if (!p || !Number.isFinite(p.x) || !Number.isFinite(p.z)) continue;
    if (p.type === "버스정류장") { busStops.push([p.x, p.z]); continue; }
    const fo = buildingFootprints[p.id];
    const st = typeStyles[p.type];
    const sr = p.scaleRatio ?? 1;
    let w = fo ? fo[0] : (st?.w ?? 14) * sr;
    let d = fo ? fo[1] : (st?.d ?? 12) * sr;
    // 모델이 있는 아파트·학교는 실제 덩치가 기본 크기보다 큰 경우가 많아 넉넉히 비운다
    const pad = p.type === "아파트" ? (p.model ? 14 : 8) : p.type === "학교" ? 10 : 5;
    const rot = p.rotationDeg != null ? (p.rotationDeg * Math.PI) / 180 : p.diagonal ? Math.PI / 4 : 0;
    addObb(makeObb(p.x, p.z, w * 0.5 + pad, d * 0.5 + pad, rot));
  }
  for (const e of staticHouses) {
    const t = TYPES[e[0] | 0] || TYPES[6];
    addObb(makeObb(e[1], e[2], (t.w * (e[4] ?? 1)) * 0.5 + 1.5, (t.d * (e[6] ?? 1)) * 0.5 + 1.5, ((e[3] || 0) * Math.PI) / 180));
  }
  const fenceGrid = new Grid(60);
  for (const f of fences) {
    if (!f?.a || !f?.b) continue;
    const s = { ax: f.a[0], az: f.a[1], bx: f.b[0], bz: f.b[1] };
    fenceGrid.add(s, Math.min(s.ax, s.bx) - 4, Math.min(s.az, s.bz) - 4, Math.max(s.ax, s.bx) + 4, Math.max(s.az, s.bz) + 4);
  }
  const tmp = [];
  const fresh = () => ++stamp;

  function blockedByPolys(x, z) {
    polyGrid.query(x, z, 0, tmp);
    for (const it of tmp) if (pointInPoly(x, z, it.poly)) return true;
    return false;
  }
  // 도로(+보도·여유) 위인지: extra만큼 더 띄운다
  function nearRoad(x, z, extra = 0, scale = "house") {
    roadGrid.query(x, z, 0, tmp);
    for (const s of tmp) {
      const c = scale === "house" ? s.clear + extra : s.w * 0.5 + s.sw + extra;
      if (segDist2(x, z, s.ax, s.az, s.bx, s.bz) < c * c) return true;
    }
    return false;
  }
  function obbBlocked(o) {
    const st = fresh();
    obbGrid.query(o.cx, o.cz, o.r, tmp);
    for (const b of tmp) {
      if (stampOf.get(b) === st) continue;
      stampOf.set(b, st);
      if (obbHit(o, b)) return true;
    }
    return false;
  }
  function nearFence(x, z, r) {
    fenceGrid.query(x, z, r, tmp);
    for (const s of tmp) if (segDist2(x, z, s.ax, s.az, s.bx, s.bz) < r * r) return true;
    return false;
  }
  // 가장 가까운 도로 선분(반경 안) — { seg, d, tx, tz(도로 쪽 방향) }
  const nearTmp = [];
  function nearestRoad(x, z, maxR) {
    roadGrid.query(x, z, maxR, nearTmp);
    let best = null, bd = maxR * maxR;
    for (const s of nearTmp) {
      if (s.kind === "walk") continue;
      const d2 = segDist2(x, z, s.ax, s.az, s.bx, s.bz);
      if (d2 < bd) { bd = d2; best = s; }
    }
    if (!best) return null;
    const dx = best.bx - best.ax, dz = best.bz - best.az, l2 = dx * dx + dz * dz;
    let t = ((x - best.ax) * dx + (z - best.az) * dz) / l2;
    t = t < 0 ? 0 : t > 1 ? 1 : t;
    const px = best.ax + t * dx, pz = best.az + t * dz;
    const d = Math.sqrt(bd);
    return { seg: best, d, tx: d > 1e-6 ? (px - x) / d : 0, tz: d > 1e-6 ? (pz - z) / d : 0 };
  }
  const isFree = (x, z) => !(isForbidden && isForbidden(x * W, z * W)) && !(isShapeArea && isShapeArea(x, z)) && !blockedByPolys(x, z);

  // ── 1) 저층 주택가: 작은 칸(60m)마다 "후보"(정적 조건만 통과)를 만들고, 겹치면 해시가 큰 쪽만 남긴다 ──
  const candCache = new Map(); // "i,j" → 후보 배열 (최근 것만 유지)
  function subCandidates(si, sj) {
    const key = si * 100003 + sj;
    let c = candCache.get(key);
    if (c) return c;
    c = [];
    const x0 = si * SUB, z0 = sj * SUB, x1 = x0 + SUB, z1 = z0 + SUB;
    const mx = x0 + SUB * 0.5, mz = z0 + SUB * 0.5;
    // 이 칸에서 집이 늘어설 방향 = 가장 가까운 도로 방향(없으면 해시)
    const nr = nearestRoad(mx, mz, 170);
    let th = nr ? Math.atan2(nr.seg.uz, nr.seg.ux) : hash3(si, sj, 7) * Math.PI;
    th = ((th % Math.PI) + Math.PI) % Math.PI; // 방향(앞뒤 구분 없음)
    const ux = Math.cos(th), uz = Math.sin(th), nx = -uz, nz = ux;
    const thKey = Math.round(th * 1000);
    // 칸 꼭짓점을 (u, n)축에 투영해 격자 범위를 잡는다
    let s0 = Infinity, s1 = -Infinity, t0 = Infinity, t1 = -Infinity;
    for (const [px, pz] of [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]) {
      const s = px * ux + pz * uz, t = px * nx + pz * nz;
      s0 = Math.min(s0, s); s1 = Math.max(s1, s); t0 = Math.min(t0, t); t1 = Math.max(t1, t);
    }
    for (let i = Math.floor(s0 / PU); i <= Math.ceil(s1 / PU); i++) {
      for (let j = Math.floor(t0 / PN); j <= Math.ceil(t1 / PN); j++) {
        const r = rngFrom(i, j, thKey);
        const s = i * PU + (r() - 0.5) * 2.4, t = j * PN + (r() - 0.5) * 1.6;
        const x = s * ux + t * nx, z = s * uz + t * nz;
        if (x < x0 || x >= x1 || z < z0 || z >= z1) continue;
        if (landuse(x, z) !== LOWRISE) continue;
        // 종류: 큰길(14m↑) 첫 줄은 근생 상가 빌딩 위주, 안쪽은 빌라·다가구·단독
        const near = nearestRoad(x, z, 40);
        const wide = near && near.seg.w >= 14 && near.seg.kind !== "expressway" && !near.seg.deck && near.d - near.seg.w * 0.5 < 24;
        const tr = r();
        let ty;
        if (wide) ty = pickW(tr, [[9, 26], [10, 20], [11, 10], [2, 26], [1, 8], ["v", 10]]);
        else ty = pickW(tr, [[0, 15], [1, 9], [2, 6], [3, 10], [4, 16], [5, 8], ["v", 36]]);
        if (ty === "v") ty = 100 + Math.floor(r() * 12);
        const T = ty >= 100 ? { w: 13.0, d: 9.5 } : TYPES[ty];
        const isCom = ty >= 9 && ty <= 11;
        const sx = 0.88 + r() * 0.22, sz = 0.88 + r() * 0.2;
        const sy = ty >= 100 ? 0.97 + r() * 0.06 : isCom ? 0.85 + r() * 0.4 : 0.9 + r() * 0.24;
        // 앞면은 가까운 길 쪽(n축 ±)
        let fs;
        if (near) fs = near.tx * nx + near.tz * nz >= 0 ? 1 : -1;
        else fs = j % 2 ? 1 : -1;
        const fx = nx * fs, fz = nz * fs;
        const rot = Math.atan2(fx, fz) + (r() - 0.5) * 0.04;
        const hw = (T.w * sx) * 0.5, hd = (T.d * sz) * 0.5;
        const o = makeObb(x, z, hw, hd, rot);
        // 정적 조건
        let ok = isFree(x, z);
        if (ok) {
          let lowCorners = 0;
          for (const [qx, qz] of o.corners) {
            if (!isFree(qx, qz) || nearRoad(qx, qz)) { ok = false; break; }
            if (landuse(qx, qz) === LOWRISE) lowCorners++;
          }
          if (ok && lowCorners < 2) ok = false;
        }
        if (ok && nearRoad(x, z)) ok = false;
        if (ok) {
          const cs = o.corners;
          for (let k = 0; k < 4 && ok; k++) {
            const a = cs[k], b = cs[(k + 1) % 4];
            if (nearRoad((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)) ok = false;
          }
        }
        if (ok && nearFence(x, z, o.r + 2)) ok = false;
        if (ok && obbBlocked(o)) ok = false;
        let wy = 0;
        if (ok) {
          // 경사: 모서리 높이 차가 지하 기단(6m) 안이어야
          let lo = Infinity, hi = -Infinity;
          for (const [qx, qz] of o.corners) { const y = getTerrainY(qx * W, qz * W); lo = Math.min(lo, y); hi = Math.max(hi, y); }
          wy = getTerrainY(x * W, z * W);
          if ((hi - lo) / W > 5.0) ok = false;
        }
        if (!ok) continue;
        c.push({ t: ty, x, z, rot, sx, sy, sz, o, wy: wy + 0.15 * W, pri: hash3(i * 7 + 3, j * 13 + 5, thKey), tint: Math.floor(r() * 8) });
      }
    }
    candCache.set(key, c);
    if (candCache.size > 600) candCache.delete(candCache.keys().next().value);
    return c;
  }
  function housesForChunk(ci, cj) {
    const n = CH / SUB;
    const out = [];
    for (let a = 0; a < n; a++) {
      for (let b = 0; b < n; b++) {
        const si = ci * n + a, sj = cj * n + b;
        const mine = subCandidates(si, sj);
        if (!mine.length) continue;
        // 이웃 칸 후보(겹침 판정용)
        const others = [];
        for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) others.push(...subCandidates(si + di, sj + dj));
        for (const h of mine) {
          let lose = false;
          for (const q of others) {
            if (q === h || q.pri <= h.pri) continue;
            if (obbHit(h.o, q.o)) { lose = true; break; }
          }
          if (!lose) out.push(h);
        }
      }
    }
    return out;
  }

  // ── 2) 숲 나무 / 3) 가로수 ──
  const TREE_P = 9.5;
  function forestForChunk(ci, cj, trees) {
    const x0 = ci * CH, z0 = cj * CH;
    for (let i = Math.floor(x0 / TREE_P); i < Math.ceil((x0 + CH) / TREE_P); i++) {
      for (let j = Math.floor(z0 / TREE_P); j < Math.ceil((z0 + CH) / TREE_P); j++) {
        const r = rngFrom(i, j, 4242);
        const x = i * TREE_P + (r() - 0.5) * 7, z = j * TREE_P + (r() - 0.5) * 7;
        if (x < x0 || x >= x0 + CH || z < z0 || z >= z0 + CH) continue;
        if (r() > 0.86) continue;
        if (landuse(x, z) !== FOREST) continue;
        if (!isFree(x, z) || nearRoad(x, z, 1.5, "edge")) continue;
        const o = makeObb(x, z, 1.5, 1.5, 0);
        if (obbBlocked(o)) continue;
        const pine = r() < 0.3;
        const s = 0.8 + r() * 0.55;
        trees.push({ x, z, kind: pine ? "pine" : "broad", s, rot: r() * 6.28, col: r() });
      }
    }
  }
  function streetTreesForChunk(ci, cj, trees, segsInChunk) {
    const x0 = ci * CH, z0 = cj * CH;
    for (const r of segsInChunk) {
      if (r.w < 14 || r.sw < 2 || r.deck || r.kind === "expressway" || r.kind === "walk") continue;
      const ginkgo = hash3(r.ri, 1, 77) < 0.55;
      const off = r.w * 0.5 + Math.min(r.sw * 0.45, 2.4);
      for (const side of [-1, 1]) {
        for (let d = 7 + (side > 0 ? 7 : 0); d < r.len - 5; d += 14) {
          if (r.gaps.some(([g0, g1]) => d > g0 - 4 && d < g1 + 4)) continue;
          if (side === r.lightSide) { const m = (d - 4) % 20; if (m < 1.6 || m > 18.4) continue; }
          const p = r.at(d);
          const x = p.x - p.uz * off * side, z = p.z + p.ux * off * side;
          if (x < x0 || x >= x0 + CH || z < z0 || z >= z0 + CH) continue;
          if (busStops.some(([bx, bz]) => (bx - x) ** 2 + (bz - z) ** 2 < 64)) continue;
          if (blockedByPolys(x, z) || (isForbidden && isForbidden(x * W, z * W))) continue;
          // 다른 도로의 차도 위면 안 된다
          roadGrid.query(x, z, 0, tmp);
          if (tmp.some((s) => s.ri !== r.ri && segDist2(x, z, s.ax, s.az, s.bx, s.bz) < (s.w * 0.5 + 0.6) ** 2)) continue;
          const rr = rngFrom(r.ri, Math.round(d), side);
          trees.push({ x, z, kind: ginkgo ? "ginkgo" : "plane", s: 0.9 + rr() * 0.25, rot: rr() * 6.28, col: rr() });
        }
      }
    }
  }

  // ── 4) 전봇대 + 전깃줄 / 5) 골목 주차 ──
  function polesForChunk(ci, cj, poles, wires, cars, segsInChunk) {
    const x0 = ci * CH, z0 = cj * CH;
    const inChunk = (x, z) => x >= x0 && x < x0 + CH && z >= z0 && z < z0 + CH;
    for (const r of segsInChunk) {
      if (r.deck || r.kind === "expressway" || r.kind === "walk" || r.w > 12 || r.w < 3.5) continue;
      const side = -r.lightSide;
      const off = r.w * 0.5 + (r.sw > 0 ? Math.min(r.sw * 0.5, 1.2) : 0.5);
      const SP = 38;
      let prev = null;
      for (let d = 10, k = 0; d < r.len - 4; d += SP, k++) {
        const p = r.at(d);
        const x = p.x - p.uz * off * side, z = p.z + p.ux * off * side;
        const inGap = r.gaps.some(([g0, g1]) => d > g0 - 3 && d < g1 + 3);
        const low = landuse(x, z) === LOWRISE || landuse(x + p.uz * 12 * side, z - p.ux * 12 * side) === LOWRISE;
        const ok = !inGap && low && !blockedByPolys(x, z) && !(isForbidden && isForbidden(x * W, z * W));
        const cur = ok ? { x, z, ux: p.ux, uz: p.uz, k } : null;
        if (cur && inChunk(x, z)) {
          const rr = rngFrom(r.ri, k, 31);
          poles.push({ x, z, rot: Math.atan2(p.ux, p.uz), trans: rr() < 0.3 });
          // 길 건너 집으로 들어가는 인입선
          if (rr() < 0.55) {
            const ox = p.uz * side, oz = -p.ux * side; // 전주 → 길 건너 방향
            const far = r.w + (r.sw > 0 ? r.sw : 1) + 2.2;
            const tx = x + ox * far + p.ux * (rr() - 0.5) * 8, tz = z + oz * far + p.uz * (rr() - 0.5) * 8;
            wires.push({ ax: x, az: z, ay: 7.2, bx: tx, bz: tz, by: 5.6 + rr() * 1.6, sag: 0.35 });
          }
        }
        // 앞 전주와 잇는 전선(앞 전주가 있는 칸이 갖는다)
        if (cur && prev && prev.k === k - 1 && inChunk(prev.x, prev.z)) {
          const lx = -prev.uz, lz = prev.ux; // 길과 수직(가로대 방향)
          for (const [lo, y, sag] of [[-1.15, 10.2, 0.7], [0, 10.25, 0.75], [1.15, 10.2, 0.7], [0.45, 9.2, 0.8], [0, 7.4, 0.9], [0.25, 7.0, 1.0]]) {
            wires.push({ ax: prev.x + lx * lo, az: prev.z + lz * lo, ay: y, bx: x + lx * lo, bz: z + lz * lo, by: y, sag });
          }
        }
        prev = cur;
      }
    }
    // 골목 주차: 차가 안 다니는 좁은 길(폭 8m 미만) 한쪽 가장자리
    for (const r of segsInChunk) {
      if (r.deck || r.kind === "walk" || r.w >= 8 || r.w < 4) continue;
      const rr = rngFrom(r.ri, 5, 99);
      const side = rr() < 0.5 ? 1 : -1;
      const off = r.w * 0.5 - 1.25;
      for (let d = 5 + rr() * 6; d < r.len - 5; d += 7.5 + rr() * 9) {
        if (rr() < 0.32) continue;
        if (r.gaps.some(([g0, g1]) => d > g0 - 5 && d < g1 + 5)) continue;
        const p = r.at(d);
        const x = p.x - p.uz * off * side, z = p.z + p.ux * off * side;
        if (!inChunk(x, z) || landuse(x, z) !== LOWRISE || blockedByPolys(x, z)) continue;
        const flip = rr() < 0.5 ? 0 : Math.PI;
        cars.push({ x, z, rot: Math.atan2(p.ux, p.uz) + flip, type: CAR_TYPES[Math.floor(rr() * 4)], col: pickW(rr(), CAR_COLORS) });
      }
    }
  }

  // 도로마다 거리 → 위치
  for (const r of roads) {
    const pts = r.pts;
    if (!pts || pts.length < 2) continue;
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    r.at = (d) => {
      let i = 0;
      while (i < pts.length - 2 && cum[i + 1] < d) i++;
      const L = cum[i + 1] - cum[i] || 1e-6, t = (d - cum[i]) / L;
      const ux = (pts[i + 1][0] - pts[i][0]) / L, uz = (pts[i + 1][1] - pts[i][1]) / L;
      return { x: pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, z: pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t, ux, uz };
    };
  }

  // ── 메시 자원 ──
  const treeGeos = makeTreeGeos();
  const poleGeos = makePoleGeos();
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x66574a, roughness: 0.95 });
  const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
  const poleMat = new THREE.MeshStandardMaterial({ color: 0xa3a39d, roughness: 0.85 });
  const wireMat = new THREE.LineBasicMaterial({ color: 0x1c1d20, transparent: true, opacity: 0.85 });
  const LEAF = {
    broad: [new THREE.Color(0x45733a), new THREE.Color(0x527f3e), new THREE.Color(0x3b6534), new THREE.Color(0x5f8742)],
    pine: [new THREE.Color(0x2c4f33), new THREE.Color(0x355a3a), new THREE.Color(0x29452d)],
    ginkgo: [new THREE.Color(0x6f9a3e), new THREE.Color(0x7aa344), new THREE.Color(0x86a84a)],
    plane: [new THREE.Color(0x4f7d3c), new THREE.Color(0x5a8a43), new THREE.Color(0x47713a)],
  };
  // 크기(raw m): 줄기 높이·굵기, 수관 지름·높이·중심 높이
  const SHAPE = {
    broad: { th: 3.2, tw: 1.25, cw: 7.0, ch: 5.6, cy: 6.0, geo: "broad" },
    pine: { th: 2.2, tw: 1.0, cw: 5.2, ch: 9.5, cy: 6.4, geo: "pine" },
    ginkgo: { th: 3.8, tw: 0.95, cw: 4.6, ch: 7.8, cy: 7.4, geo: "broadHi" },
    plane: { th: 3.4, tw: 1.25, cw: 6.8, ch: 5.6, cy: 6.8, geo: "broadHi" },
  };
  const carGeo = {}; // type → { geo, mat }
  function ensureCarGeo(type) {
    if (carGeo[type] !== undefined) return carGeo[type];
    const model = getCarModel ? getCarModel(type) : null;
    if (!model) return null;
    model.updateMatrixWorld(true);
    let found = null;
    model.traverse((o) => { if (!found && o.isMesh) found = o; });
    if (!found) { carGeo[type] = null; return null; }
    const geo = found.geometry.clone();
    geo.applyMatrix4(found.matrixWorld);
    geo.computeBoundingSphere();
    const mat = found.material.clone();
    mat.color = new THREE.Color(0xffffff);
    carGeo[type] = { geo, mat };
    return carGeo[type];
  }

  const root = new THREE.Group();
  root.name = "CityFill";
  scene.add(root);
  const tmpM = new THREE.Matrix4(), tmpQ = new THREE.Quaternion(), tmpV = new THREE.Vector3(), tmpS = new THREE.Vector3(), yAxis = new THREE.Vector3(0, 1, 0);
  const tmpC = new THREE.Color();
  function instanced(geo, mat, items, fill) {
    if (!items.length) return null;
    const m = new THREE.InstancedMesh(geo, mat, items.length);
    items.forEach((it, i) => fill(it, i, m));
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
    m.computeBoundingSphere();
    m.matrixAutoUpdate = false;
    return m;
  }
  const setTRS = (m, i, x, y, z, rot, sx, sy, sz) => {
    tmpQ.setFromAxisAngle(yAxis, rot);
    tmpM.compose(tmpV.set(x, y, z), tmpQ, tmpS.set(sx, sy, sz));
    m.setMatrixAt(i, tmpM);
  };

  function buildCars(ch) {
    if (!ch.carItems.length || ch.carsBuilt) return;
    const byType = new Map();
    for (const c of ch.carItems) {
      if (!byType.has(c.type)) byType.set(c.type, []);
      byType.get(c.type).push(c);
    }
    for (const [type, list] of byType) {
      if (!ensureCarGeo(type)) return; // 아직 차 모델 로드 전 — 다음에 다시
    }
    for (const [type, list] of byType) {
      const cg = carGeo[type];
      const m = instanced(cg.geo, cg.mat, list, (c, i, mm) => {
        const y = c.y != null ? c.y : getTerrainY(c.x * W, c.z * W) + 0.05 * W;
        setTRS(mm, i, c.x * W, y, c.z * W, c.rot, W, W, W);
        mm.setColorAt(i, tmpC.setHex(c.col));
      });
      if (m) { m.castShadow = false; ch.group.add(m); ch.meshes.push(m); ch.carMeshes.push(m); }
    }
    ch.carsBuilt = true;
  }

  function buildChunk(ci, cj) {
    const ch = { ci, cj, key: ci * 100003 + cj, group: new THREE.Group(), meshes: [], houseHandle: null, carItems: [], carsBuilt: false, trunks: null, carMeshes: [] };
    ch.cx = (ci + 0.5) * CH * W;
    ch.cz = (cj + 0.5) * CH * W;
    ch.r = CH * 0.7072 * W;
    // 이 칸에 걸친 도로
    const segsInChunk = [];
    const seen = new Set();
    roadGrid.query((ci + 0.5) * CH, (cj + 0.5) * CH, CH * 0.5 + 10, tmp);
    for (const s of tmp) if (!seen.has(s.ri)) { seen.add(s.ri); segsInChunk.push(roads[s.ri]); }

    // 집
    const houses = housesForChunk(ci, cj);
    if (houses.length) {
      ch.houseHandle = bgHouses.placeHouses(houses.map((h) => [h.t, h.x, h.z, (h.rot * 180) / Math.PI, h.sx, h.sy, h.sz, h.tint, h.wy]));
      // 필로티 빌라 1층 주차장에 차 1~2대
      for (const h of houses) {
        if (h.t < 100) continue;
        const r = rngFrom(Math.round(h.x * 3), Math.round(h.z * 3), 55);
        const n = r() < 0.25 ? 0 : r() < 0.55 ? 1 : 2;
        const c = Math.cos(h.rot), s = Math.sin(h.rot);
        for (let k = 0; k < n; k++) {
          const lx = (k === 0 ? 1.35 : 4.05) * h.sx, lz = 0.7 * h.sz;
          ch.carItems.push({ x: h.x + lx * c + lz * s, z: h.z - lx * s + lz * c, y: h.wy + 0.02 * W, rot: h.rot + (r() < 0.8 ? 0 : Math.PI), type: CAR_TYPES[Math.floor(r() * 4)], col: pickW(r(), CAR_COLORS) });
        }
      }
    }
    // 나무
    const trees = [];
    forestForChunk(ci, cj, trees);
    streetTreesForChunk(ci, cj, trees, segsInChunk);
    if (trees.length) {
      const ys = trees.map((t) => getTerrainY(t.x * W, t.z * W));
      const trunks = instanced(treeGeos.trunk, trunkMat, trees, (t, i, m) => {
        const S = SHAPE[t.kind];
        setTRS(m, i, t.x * W, ys[i] - 0.3 * W, t.z * W, t.rot, S.tw * t.s * W, (S.th + 0.6) * t.s * W, S.tw * t.s * W);
      });
      ch.group.add(trunks); ch.meshes.push(trunks); ch.trunks = trunks;
      for (const g of ["broad", "broadHi", "pine"]) {
        const list = [], idx = [];
        trees.forEach((t, i) => { if (SHAPE[t.kind].geo === g) { list.push(t); idx.push(i); } });
        const m = instanced(treeGeos[g], leafMat, list, (t, k, mm) => {
          const S = SHAPE[t.kind];
          setTRS(mm, k, t.x * W, ys[idx[k]] + S.cy * t.s * W, t.z * W, t.rot, S.cw * t.s * W, S.ch * t.s * W, S.cw * t.s * W);
          const pal = LEAF[t.kind];
          mm.setColorAt(k, pal[Math.floor(t.col * pal.length)]);
        });
        if (m) { ch.group.add(m); ch.meshes.push(m); }
      }
    }
    // 전봇대·전선·골목 주차
    const poles = [], wires = [];
    polesForChunk(ci, cj, poles, wires, ch.carItems, segsInChunk);
    for (const kind of ["plain", "trans"]) {
      const list = poles.filter((p) => (kind === "trans") === p.trans);
      const m = instanced(poleGeos[kind], poleMat, list, (p, i, mm) => {
        const y = getTerrainY(p.x * W, p.z * W);
        setTRS(mm, i, p.x * W, y - 0.4 * W, p.z * W, p.rot, W, W, W);
      });
      if (m) { ch.group.add(m); ch.meshes.push(m); }
    }
    if (wires.length) {
      const SEG = 6;
      const arr = new Float32Array(wires.length * SEG * 6);
      let o = 0;
      for (const w of wires) {
        const ya = getTerrainY(w.ax * W, w.az * W) - 0.4 * W + w.ay * W;
        const yb = getTerrainY(w.bx * W, w.bz * W) - 0.4 * W + w.by * W;
        let px = w.ax * W, py = ya, pz = w.az * W;
        for (let k = 1; k <= SEG; k++) {
          const t = k / SEG;
          const x = (w.ax + (w.bx - w.ax) * t) * W, z = (w.az + (w.bz - w.az) * t) * W;
          const y = ya + (yb - ya) * t - 4 * w.sag * W * t * (1 - t);
          arr[o++] = px; arr[o++] = py; arr[o++] = pz; arr[o++] = x; arr[o++] = y; arr[o++] = z;
          px = x; py = y; pz = z;
        }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(arr, 3));
      g.computeBoundingSphere();
      const lines = new THREE.LineSegments(g, wireMat);
      lines.matrixAutoUpdate = false;
      ch.group.add(lines); ch.meshes.push(lines); ch.wires = lines;
    }
    buildCars(ch);
    ch.group.matrixAutoUpdate = false;
    root.add(ch.group);
    ch.counts = { houses: houses.length, trees: trees.length, poles: poles.length, cars: ch.carItems.length };
    // 점검용 표본(상가·전주·골목 차 위치 하나씩)
    const com = houses.find((h) => h.t >= 9 && h.t <= 11), pole = poles.find((p) => p.trans) || poles[0], car = ch.carItems.find((c) => c.y == null);
    ch.sample = { com: com && [com.x, com.z, com.rot], pole: pole && [pole.x, pole.z, pole.rot], car: car && [car.x, car.z, car.rot] };
    return ch;
  }

  function disposeChunk(ch) {
    if (ch.houseHandle) bgHouses.removeHouses(ch.houseHandle);
    root.remove(ch.group);
    for (const m of ch.meshes) {
      if (m.isInstancedMesh) m.dispose();
      else if (m.isLineSegments) m.geometry.dispose();
    }
  }

  // ── 칸 관리: 캐릭터 둘레 칸을 하나씩(프레임당 시간 예산 안에서) 만든다 ──
  const live = new Map();
  let range = viewRange; // 월드 단위
  let enabled = true;
  function update(pos) {
    if (!pos) return;
    const px = pos.x / W, pz = pos.z / W; // raw
    const loadR = range / W + 40, dropR = loadR + 160;
    const pci = Math.floor(px / CH), pcj = Math.floor(pz / CH);
    const k = Math.ceil(loadR / CH) + 1;
    const want = [];
    for (let i = pci - k; i <= pci + k; i++) {
      for (let j = pcj - k; j <= pcj + k; j++) {
        const dx = Math.max(i * CH - px, 0, px - (i + 1) * CH), dz = Math.max(j * CH - pz, 0, pz - (j + 1) * CH);
        const d = Math.hypot(dx, dz);
        if (d < loadR && !live.has(i * 100003 + j)) want.push([d, i, j]);
      }
    }
    want.sort((a, b) => a[0] - b[0]);
    const t0 = performance.now();
    for (const [, i, j] of want) {
      if (!enabled) break;
      const ch = buildChunk(i, j);
      live.set(ch.key, ch);
      if (performance.now() - t0 > 6) break;
    }
    for (const [key, ch] of live) {
      const dx = Math.max(ch.ci * CH - px, 0, px - (ch.ci + 1) * CH), dz = Math.max(ch.cj * CH - pz, 0, pz - (ch.cj + 1) * CH);
      const d = Math.hypot(dx, dz);
      if (d > dropR) { disposeChunk(ch); live.delete(key); continue; }
      const vis = enabled && d * W < range;
      ch.group.visible = vis;
      if (vis) {
        // 가까운 칸만 줄기·전선까지 그린다(먼 칸은 수관·전주만)
        const near = d * W < range * 0.45;
        if (ch.trunks) ch.trunks.visible = near;
        for (const cm of ch.carMeshes) cm.visible = near; // 주차 차(필로티 아래가 대부분)는 멀리선 안 보여서 가까운 칸만
        if (ch.wires) ch.wires.visible = d * W < range * 0.6;
        if (!ch.carsBuilt) buildCars(ch);
      }
    }
  }

  const api = {
    root,
    update,
    setViewRange(r) { range = r; },
    setEnabled(v) { enabled = !!v; root.visible = enabled; },
    stats() {
      let houses = 0, trees = 0, poles = 0, cars = 0, draws = 0;
      for (const ch of live.values()) {
        houses += ch.counts.houses; trees += ch.counts.trees; poles += ch.counts.poles; cars += ch.counts.cars;
        if (ch.group.visible) ch.group.traverse((o) => { if ((o.isMesh || o.isLineSegments) && o.visible) draws++; });
      }
      return { chunks: live.size, houses, trees, poles, cars, fillDraws: draws };
    },
    samples() { return [...live.values()].map((ch) => ch.sample); },
  };
  if (typeof window !== "undefined") window.__cityFill = api;
  return api;
}
