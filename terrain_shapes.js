// 평지·경사 구역(TERRAIN_SHAPES) 공용 계산 — 게임(neighborhood3d.js)과 지도 에디터의 3D 미리보기
// (editor_preview3d.js)가 똑같은 코드로 "이 자리 땅 높이"를 구한다. 그래서 미리보기에서 보이는 단차가
// 게임과 같다.
//
// 좌표 단위는 부르는 쪽이 정한다: scale = 1 이면 raw(에디터), WORLD_SCALE이면 게임 월드 단위.
// baseY(x, z)는 "구역이 없을 때의 실제 지형 높이"(같은 단위, 우리집 = 0)를 돌려주는 함수다.

export function pointInPoly2(x, z, poly) {
  let c = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const a = poly[i], b = poly[j];
    if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
}

// TERRAIN_SHAPES 원본 목록 → 계산용 구역 목록 { name, poly: [[x,z]], hs: [y], tris: [[i,j,k]], box, flat, walls, src }
// 꼭짓점 높이(pt[2]) → 없으면 구역 높이(h) → 그것도 없으면 그 자리 실제 지형.
// 다각형을 삼각형으로 나눠 그 사이를 평면으로 잇는다. 뒤에 적힌 구역이 앞의 구역보다 우선한다.
export function prepareTerrainShapes(list, { THREE, scale = 1, baseY }) {
  const out = [];
  (list || []).forEach((sh, srcIndex) => {
    const raw = (sh.pts || []).filter((pt) => Array.isArray(pt) && pt.length >= 2);
    if (raw.length < 3) return;
    const poly = raw.map(([x, z]) => [x * scale, z * scale]);
    const hs = raw.map(([, , h], i) => {
      const hh = h != null ? h : sh.h;
      return hh != null && Number.isFinite(+hh) ? +hh * scale : baseY(poly[i][0], poly[i][1]);
    });
    const contour = poly.map(([x, z]) => new THREE.Vector2(x, z));
    if (THREE.ShapeUtils.isClockWise(contour)) { contour.reverse(); poly.reverse(); hs.reverse(); }
    const tris = THREE.ShapeUtils.triangulateShape(contour, []);
    if (!tris.length) return;
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    poly.forEach(([x, z]) => { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); });
    const flat = hs.every((h) => Math.abs(h - hs[0]) < 1e-6);
    out.push({ name: sh.name || "", poly, hs, tris, box: [x0, z0, x1, z1], flat, walls: sh.walls !== false, src: srcIndex });
  });
  return out;
}

// 빠른 찾기용 색인 — 구역 상자를 격자 칸에 나눠 담아, 한 점마다 전체 구역(강 고수부지·강바닥 포함 수백 곳)을
// 다 훑지 않게 한다. 꼭짓점이 많은 다각형(강)은 z 띠마다 걸치는 변만 모아 안팎 판정도 빠르게 한다(2026-12-06, 불러오기 단축).
function shapeGrid(shapes) {
  const G = shapes.__grid;
  if (G && G.n === shapes.length) return G;
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  shapes.forEach((S) => { x0 = Math.min(x0, S.box[0]); z0 = Math.min(z0, S.box[1]); x1 = Math.max(x1, S.box[2]); z1 = Math.max(z1, S.box[3]); });
  const N = 96;
  const cw = Math.max((x1 - x0) / N, 1e-6), ch = Math.max((z1 - z0) / N, 1e-6);
  const cells = new Array(N * N);
  for (let si = shapes.length - 1; si >= 0; si--) {
    const b = shapes[si].box;
    const i0 = Math.max(0, Math.floor((b[0] - x0) / cw)), i1 = Math.min(N - 1, Math.floor((b[2] - x0) / cw));
    const j0 = Math.max(0, Math.floor((b[1] - z0) / ch)), j1 = Math.min(N - 1, Math.floor((b[3] - z0) / ch));
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) (cells[j * N + i] ||= []).push(si); // 뒤 구역부터(우선순위 순)
  }
  const grid = { n: shapes.length, x0, z0, cw, ch, N, cells };
  Object.defineProperty(shapes, "__grid", { value: grid, writable: true, configurable: true, enumerable: false });
  return grid;
}
const EMPTY = [];
function polyBands(S) {
  if (S.__bands) return S.__bands;
  const P = S.poly, B = 64;
  const z0 = S.box[1], dz = Math.max((S.box[3] - S.box[1]) / B, 1e-6);
  const lists = Array.from({ length: B }, () => []);
  for (let i = 0, j = P.length - 1; i < P.length; j = i++) {
    const za = Math.min(P[i][1], P[j][1]), zb = Math.max(P[i][1], P[j][1]);
    const k0 = Math.max(0, Math.floor((za - z0) / dz)), k1 = Math.min(B - 1, Math.floor((zb - z0) / dz));
    for (let k = k0; k <= k1; k++) lists[k].push(i, j);
  }
  const bands = { z0, dz, B, lists };
  Object.defineProperty(S, "__bands", { value: bands, writable: true, configurable: true, enumerable: false });
  return bands;
}
function pointInShapePoly(x, z, S) {
  const P = S.poly;
  if (P.length < 24) return pointInPoly2(x, z, P);
  const bd = polyBands(S);
  const k = Math.min(bd.B - 1, Math.max(0, Math.floor((z - bd.z0) / bd.dz)));
  const L = bd.lists[k];
  let c = false;
  for (let t = 0; t < L.length; t += 2) {
    const a = P[L[t]], b = P[L[t + 1]];
    if ((a[1] > z) !== (b[1] > z) && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c;
  }
  return c;
}

// (x, z)가 들어 있는 구역 번호와 그 안 삼각형 번호 — 없으면 null. skip번 구역은 건너뛴다
// 평평한 구역은 어느 삼각형이든 높이가 같으니 삼각형을 찾지 않는다(ti = 0).
export function shapeHitAt(shapes, x, z, skip) {
  if (!shapes.length) return null;
  const G = shapeGrid(shapes);
  const ci = Math.floor((x - G.x0) / G.cw), cj = Math.floor((z - G.z0) / G.ch);
  const list = ci < 0 || cj < 0 || ci > G.N || cj > G.N ? EMPTY : (G.cells[Math.min(cj, G.N - 1) * G.N + Math.min(ci, G.N - 1)] || EMPTY);
  for (let li = 0; li < list.length; li++) {
    const si = list[li];
    if (si === skip) continue;
    const S = shapes[si];
    const [x0, z0, x1, z1] = S.box;
    if (x < x0 || x > x1 || z < z0 || z > z1) continue;
    if (!pointInShapePoly(x, z, S)) continue;
    if (S.flat) return { si, ti: 0, u: 1, v: 0, w: 0 };
    let best = null, bestOut = Infinity;
    for (let ti = 0; ti < S.tris.length; ti++) {
      const [ia, ib, ic] = S.tris[ti];
      const [ax, az] = S.poly[ia], [bx, bz] = S.poly[ib], [cx, cz] = S.poly[ic];
      const v0x = bx - ax, v0z = bz - az, v1x = cx - ax, v1z = cz - az, v2x = x - ax, v2z = z - az;
      const den = v0x * v1z - v1x * v0z;
      if (Math.abs(den) < 1e-12) continue;
      const v = (v2x * v1z - v1x * v2z) / den, w = (v0x * v2z - v2x * v0z) / den, u = 1 - v - w;
      const o = Math.max(0, -u, -v, -w);
      if (o < bestOut) { bestOut = o; best = { si, ti, u, v, w }; }
      if (o === 0) break;
    }
    if (best) return best;
  }
  return null;
}

export function shapeHeightAt(shapes, x, z, skip) {
  const hit = shapeHitAt(shapes, x, z, skip);
  if (!hit) return null;
  const S = shapes[hit.si];
  if (S.flat) return S.hs[0];
  const [ia, ib, ic] = S.tris[hit.ti];
  const u = Math.max(0, hit.u), v = Math.max(0, hit.v), w = Math.max(0, hit.w), sum = u + v + w || 1;
  return (S.hs[ia] * u + S.hs[ib] * v + S.hs[ic] * w) / sum;
}

// 옹벽 높이 차가 이보다 작으면(raw m) 벽을 세우지 않는다
export const SHAPE_WALL_MIN_RAW = 0.3;

// 구역 가장자리를 따라 안팎 높이를 재서 옹벽 조각 목록을 만든다(게임의 기본 옹벽과 같은 규칙):
// [{ si, ax, az, bx, bz, nx, nz, aIn, aOut, bIn, bOut }] — n = 바깥쪽 방향.
// 인접한 두 구역의 공유 경계는 앞선 구역 한쪽만 벽을 세운다.
export function shapeWallSegments(shapes, baseY, { scale = 1, onlyShape = -1 } = {}) {
  const EPS = 0.25 * scale, STEP = 1.5 * scale, MIN = SHAPE_WALL_MIN_RAW * scale;
  const segs = [];
  shapes.forEach((S, si) => {
    if (!S.walls) return;
    if (onlyShape >= 0 && si !== onlyShape) return;
    const P = S.poly;
    for (let i = 0; i < P.length; i++) {
      const a = P[i], b = P[(i + 1) % P.length];
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (L < 1e-5) continue;
      const ux = (b[0] - a[0]) / L, uz = (b[1] - a[1]) / L;
      let nx = uz, nz = -ux;
      const mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2;
      if (pointInPoly2(mx + nx * EPS, mz + nz * EPS, P)) { nx = -nx; nz = -nz; }
      const n = Math.max(1, Math.ceil(L / STEP));
      const sample = (t) => {
        const x = a[0] + (b[0] - a[0]) * t, z = a[1] + (b[1] - a[1]) * t;
        const hin = shapeHeightAt(shapes, x - nx * EPS, z - nz * EPS, -1);
        const out = shapeHeightAt(shapes, x + nx * EPS, z + nz * EPS, si);
        const hout = out !== null ? out : baseY(x + nx * EPS, z + nz * EPS);
        return { x, z, hin: hin !== null ? hin : S.hs[i], hout };
      };
      for (let k = 0; k < n; k++) {
        const A = sample(k / n), B = sample((k + 1) / n);
        if (Math.abs(A.hin - A.hout) < MIN && Math.abs(B.hin - B.hout) < MIN) continue;
        const midOut = shapeHitAt(shapes, (A.x + B.x) / 2 + nx * EPS, (A.z + B.z) / 2 + nz * EPS, si);
        if (midOut && shapes[midOut.si].walls && midOut.si < si) continue;
        segs.push({ si, edge: i, ax: A.x, az: A.z, bx: B.x, bz: B.z, nx, nz, aIn: A.hin, aOut: A.hout, bIn: B.hin, bOut: B.hout });
      }
    }
  });
  return segs;
}
