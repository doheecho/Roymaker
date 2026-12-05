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

// (x, z)가 들어 있는 구역 번호와 그 안 삼각형 번호 — 없으면 null. skip번 구역은 건너뛴다
export function shapeHitAt(shapes, x, z, skip) {
  for (let si = shapes.length - 1; si >= 0; si--) {
    if (si === skip) continue;
    const S = shapes[si];
    const [x0, z0, x1, z1] = S.box;
    if (x < x0 || x > x1 || z < z0 || z > z1) continue;
    if (!pointInPoly2(x, z, S.poly)) continue;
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
