// ── GLB 윗면 밟기: 실제 3D 모델의 "누운 면"을 밟고 올라설 수 있는 바닥으로 만든다 ──
// 지금까지 로이가 밟는 바닥은 지형(getTerrainY)과 금파힐 GLB 보행면뿐이라, 경복궁 월대·기단·계단,
// 성벽 위처럼 모델 안에 있는 단(段)은 올라설 수 없고 벽처럼 막히기만 했다.
// 여기서는 장면에 놓인 정적 메시의 "누운 면"(법선이 위를 보는 삼각형)을 칸 격자에 찍어
// 칸마다 "밟을 수 있는 높이들"(여러 층)을 적어 둔다.
//
// · 칸마다 높이를 여러 개 적는 이유: 한 자리 위아래로 바닥이 겹친다(지면 → 월대 1단 → 기단 →
//   마루 → 지붕). 어느 것을 밟을지는 "지금 발 높이"를 보고 고른다 — 그래서 땅에서 걸을 때
//   지붕으로 순간이동하지 않고, 성벽 계단을 올라가면 성벽 위를 밟게 된다.
// · 밟을 수 있는 높이 = "발 높이 + 한 걸음에 오를 수 있는 턱" 이하 중 가장 높은 것.
//   계단은 한 단이 그 턱보다 낮으니 걸어서 한 단씩 오르고, 그보다 높은 턱은 점프로 발이
//   떠야(발 높이가 올라가야) 비로소 올라설 수 있다.
// · 로이 둘레만 필요할 때 계산한다(칸 묶음 단위). walk_collision.js와 같은 방식이고,
//   정적 메시 수가 바뀌면 계산해 둔 것을 버리고 다시 한다.
import * as THREE from "three";

export function createGlbSurface({ scene, worldScale, isExcluded = () => false }) {
  const WS = worldScale;
  const CELL = 0.3 * WS; // 칸 한 변(실제 0.3m) — 계단 디딤판(보통 0.3m 안팎)을 놓치지 않을 만큼 촘촘하게
  const CH = 64; // 칸 묶음 한 변의 칸 수 (칸 묶음 = 실제 19.2m)
  const CHW = CELL * CH;
  const UP_MIN = 0.5; // 법선 y가 이보다 커야 "밟을 수 있는 누운 면"으로 본다(45도보다 완만한 면)
  const MERGE = 0.12 * WS; // 이보다 가까운 높이는 같은 층으로 친다
  const MAX_LAYERS = 16; // 칸 하나에 적어 두는 높이 층 수 상한(용산역처럼 여러 층이 겹친 건물은 8층으로는 아래 바닥이 밀려났다)
  const MAX_CELLS_PER_TRI = 20000; // 삼각형 하나가 덮는 칸 수 상한(비정상적으로 큰 면 보호)

  const chunks = new Map(); // "cx,cz" → Map(칸 번호 → number[] 오름차순 높이)
  let meshes = null;
  let signature = -1;
  let sigTimer = 0;
  const bucketCache = new WeakMap(); // mesh → Map(chunkKey → 삼각형 번호[])
  const instBoxCache = new WeakMap();

  const _m = new THREE.Matrix4();
  const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
  const _e1 = new THREE.Vector3(), _e2 = new THREE.Vector3(), _n = new THREE.Vector3();
  const _box = new THREE.Box3();

  // walk_collision.js와 같은 기준으로 정적 메시를 모은다(고정된 것 + userData.collide 묶음 안)
  // 모아 둔 뒤에 숨겨진 메시(모델이 붙어 사라진 임시 상자 등)는 칸을 계산할 때 건너뛴다
  function shownNow(o) {
    for (let q = o; q; q = q.parent) if (!q.visible) return false;
    return true;
  }
  function walkCandidates(fn) {
    const rec = (o, flagged) => {
      if (!o.visible) return;
      const f = flagged || !!o.userData?.collide;
      if (o.isMesh && !o.isSkinnedMesh && (f || o.matrixAutoUpdate === false) && !o.userData?.noCollide) fn(o);
      for (const c of o.children) rec(c, f);
    };
    rec(scene, false);
  }
  function instanceBoxes(mesh) {
    let c = instBoxCache.get(mesh);
    if (c && c.count === mesh.count) return c;
    const boxes = new Float32Array(mesh.count * 4);
    const bb = mesh.geometry.boundingBox;
    for (let i = 0; i < mesh.count; i++) {
      mesh.getMatrixAt(i, _m);
      _m.premultiply(mesh.matrixWorld);
      _box.copy(bb).applyMatrix4(_m);
      boxes[i * 4] = _box.min.x; boxes[i * 4 + 1] = _box.min.z;
      boxes[i * 4 + 2] = _box.max.x; boxes[i * 4 + 3] = _box.max.z;
    }
    c = { count: mesh.count, boxes };
    instBoxCache.set(mesh, c);
    return c;
  }
  function collectMeshes() {
    const out = [];
    scene.updateMatrixWorld();
    walkCandidates((o) => {
      if (isExcluded(o)) return;
      const g = o.geometry;
      if (!g?.attributes?.position) return;
      if (!g.boundingBox) g.computeBoundingBox();
      if (o.isInstancedMesh) {
        if (!o.count) return;
        const ib = instanceBoxes(o);
        _box.makeEmpty();
        for (let i = 0; i < o.count; i++) {
          _box.expandByPoint(_a.set(ib.boxes[i * 4], 0, ib.boxes[i * 4 + 1]));
          _box.expandByPoint(_a.set(ib.boxes[i * 4 + 2], 0, ib.boxes[i * 4 + 3]));
        }
      } else {
        _box.copy(g.boundingBox).applyMatrix4(o.matrixWorld);
      }
      out.push({ mesh: o, minx: _box.min.x, minz: _box.min.z, maxx: _box.max.x, maxz: _box.max.z });
    });
    return out;
  }
  // 정적 메시 "구성"의 지문 — 개수만 보면 하나가 숨고 다른 게 생길 때(임시 상자 → 실제 모델 등) 못 알아채서
  // 사라진 물체가 벽으로 남았다(금파힐 후문). 그래서 메시 번호·인스턴스 수·놓인 자리까지 섞어 본다.
  function staticSignature() {
    let n = 0;
    walkCandidates((o) => {
      const e = o.matrixWorld.elements;
      n = (n * 31 + o.id * 7 + (o.isInstancedMesh ? o.count * 131 : 0) + Math.round(e[12] * 10) * 3 + Math.round(e[14] * 10)) % 2147483647;
    });
    return n;
  }

  function triCount(g) {
    return g.index ? g.index.count / 3 : g.attributes.position.count / 3;
  }
  function triVerts(g, t, mat, a, b, c) {
    const pos = g.attributes.position;
    let i0 = t * 3, i1 = i0 + 1, i2 = i0 + 2;
    if (g.index) { i0 = g.index.getX(i0); i1 = g.index.getX(i1); i2 = g.index.getX(i2); }
    a.fromBufferAttribute(pos, i0).applyMatrix4(mat);
    b.fromBufferAttribute(pos, i1).applyMatrix4(mat);
    c.fromBufferAttribute(pos, i2).applyMatrix4(mat);
  }
  function buckets(mesh) {
    let bk = bucketCache.get(mesh);
    if (bk) return bk;
    bk = new Map();
    const g = mesh.geometry;
    const n = triCount(g);
    for (let t = 0; t < n; t++) {
      triVerts(g, t, mesh.matrixWorld, _a, _b, _c);
      // 누운 면만 색인한다 — 벽·기둥은 walk_collision.js가 맡는다
      _e1.subVectors(_b, _a); _e2.subVectors(_c, _a);
      _n.crossVectors(_e1, _e2);
      const len = _n.length();
      if (len < 1e-9 || _n.y / len < UP_MIN) continue;
      const x0 = Math.floor(Math.min(_a.x, _b.x, _c.x) / CHW), x1 = Math.floor(Math.max(_a.x, _b.x, _c.x) / CHW);
      const z0 = Math.floor(Math.min(_a.z, _b.z, _c.z) / CHW), z1 = Math.floor(Math.max(_a.z, _b.z, _c.z) / CHW);
      for (let cx = x0; cx <= x1; cx++) for (let cz = z0; cz <= z1; cz++) {
        const k = cx + "," + cz;
        let arr = bk.get(k);
        if (!arr) bk.set(k, (arr = []));
        arr.push(t);
      }
    }
    bucketCache.set(mesh, bk);
    return bk;
  }

  // 칸에 높이 하나를 적는다(가까운 높이는 하나로 합치고, 오름차순을 지킨다)
  function addLayer(cells, key, y) {
    let arr = cells.get(key);
    if (!arr) { cells.set(key, [y]); return; }
    for (let i = 0; i < arr.length; i++) {
      if (Math.abs(arr[i] - y) <= MERGE) { if (y > arr[i]) arr[i] = y; return; }
      if (y < arr[i]) { arr.splice(i, 0, y); if (arr.length > MAX_LAYERS) arr.shift(); return; }
    }
    arr.push(y);
    if (arr.length > MAX_LAYERS) arr.shift(); // 넘치면 가장 낮은 층을 버린다(낮은 땅은 지형이 맡는다)
  }

  // 누운 삼각형 하나를 칸 격자에 찍는다 — 칸 가운데 점의 높이를 보간해서 적는다
  function stampTop(cells, ox, oz, a, b, c) {
    _e1.subVectors(b, a); _e2.subVectors(c, a);
    _n.crossVectors(_e1, _e2);
    const len = _n.length();
    if (len < 1e-9) return;
    if (_n.y / len < UP_MIN) return;

    const ix0 = Math.max(0, Math.floor((Math.min(a.x, b.x, c.x) - ox) / CELL));
    const ix1 = Math.min(CH - 1, Math.floor((Math.max(a.x, b.x, c.x) - ox) / CELL));
    const iz0 = Math.max(0, Math.floor((Math.min(a.z, b.z, c.z) - oz) / CELL));
    const iz1 = Math.min(CH - 1, Math.floor((Math.max(a.z, b.z, c.z) - oz) / CELL));
    if (ix1 < ix0 || iz1 < iz0) return;
    if ((ix1 - ix0 + 1) * (iz1 - iz0 + 1) > MAX_CELLS_PER_TRI) return;

    // XZ 평면에 눕혀 놓고 무게중심 좌표로 안/밖과 높이를 한 번에 구한다
    const v0x = b.x - a.x, v0z = b.z - a.z;
    const v1x = c.x - a.x, v1z = c.z - a.z;
    const den = v0x * v1z - v1x * v0z;
    if (Math.abs(den) < 1e-12) return;
    const inv = 1 / den;

    for (let ix = ix0; ix <= ix1; ix++) {
      const px = ox + (ix + 0.5) * CELL;
      for (let iz = iz0; iz <= iz1; iz++) {
        const pz = oz + (iz + 0.5) * CELL;
        const v2x = px - a.x, v2z = pz - a.z;
        const vv = (v2x * v1z - v1x * v2z) * inv;
        const ww = (v0x * v2z - v2x * v0z) * inv;
        const uu = 1 - vv - ww;
        if (uu < -1e-4 || vv < -1e-4 || ww < -1e-4) continue;
        addLayer(cells, iz * CH + ix, a.y * uu + b.y * vv + c.y * ww);
      }
    }
  }

  function buildChunk(cx, cz) {
    const cells = new Map();
    const ox = cx * CHW, oz = cz * CHW;
    const ex = ox + CHW, ez = oz + CHW;
    const key = cx + "," + cz;
    for (const m of meshes) {
      if (m.maxx < ox || m.minx > ex || m.maxz < oz || m.minz > ez) continue;
      if (!shownNow(m.mesh)) continue;
      const mesh = m.mesh, g = mesh.geometry;
      if (mesh.isInstancedMesh) {
        const ib = instanceBoxes(mesh);
        const n = triCount(g);
        for (let i = 0; i < mesh.count; i++) {
          const b = ib.boxes;
          if (b[i * 4 + 2] < ox || b[i * 4] > ex || b[i * 4 + 3] < oz || b[i * 4 + 1] > ez) continue;
          mesh.getMatrixAt(i, _m);
          _m.premultiply(mesh.matrixWorld);
          for (let t = 0; t < n; t++) { triVerts(g, t, _m, _a, _b, _c); stampTop(cells, ox, oz, _a, _b, _c); }
        }
      } else {
        const list = buckets(mesh).get(key);
        if (!list) continue;
        for (const t of list) { triVerts(g, t, mesh.matrixWorld, _a, _b, _c); stampTop(cells, ox, oz, _a, _b, _c); }
      }
    }
    return cells;
  }

  function cellLayers(x, z) {
    const cx = Math.floor(x / CHW), cz = Math.floor(z / CHW);
    const key = cx + "," + cz;
    let cells = chunks.get(key);
    if (!cells) {
      if (!meshes) meshes = collectMeshes();
      cells = buildChunk(cx, cz);
      chunks.set(key, cells);
    }
    if (!cells.size) return null;
    const ix = Math.floor((x - cx * CHW) / CELL), iz = Math.floor((z - cz * CHW) / CELL);
    return cells.get(iz * CH + ix) || null;
  }

  // 지금 발 높이(refY)에서 밟을 수 있는 가장 높은 GLB 윗면.
  // reach = 발 높이에서 이만큼 위까지는 올라설 수 있다(걸을 땐 한 걸음 턱, 점프 중엔 더 넉넉히).
  // 없으면 null — 그러면 부르는 쪽이 원래 지형 높이를 쓴다.
  function topAt(x, z, refY, reach) {
    const arr = cellLayers(x, z);
    if (!arr) return null;
    const limit = refY + reach;
    let best = null;
    for (let i = arr.length - 1; i >= 0; i--) {
      if (arr[i] <= limit) { best = arr[i]; break; }
    }
    return best;
  }

  // 특정 높이(y) 바로 아래에 있는 윗면 — 벽을 어느 바닥 기준으로 볼지 정할 때 쓴다
  function topBelow(x, z, y, tol = 0) {
    const arr = cellLayers(x, z);
    if (!arr) return null;
    for (let i = arr.length - 1; i >= 0; i--) {
      if (arr[i] <= y + tol) return arr[i];
    }
    return null;
  }

  function ensureChunk(cx, cz) {
    const key = cx + "," + cz;
    if (chunks.has(key)) return false;
    if (!meshes) meshes = collectMeshes();
    chunks.set(key, buildChunk(cx, cz));
    return true;
  }
  // 정적 메시가 바뀌면 다시 계산하고, 로이 둘레 3×3 칸 묶음을 프레임마다 하나씩 미리 만들어 둔다
  function update(dt, x, z) {
    sigTimer -= dt;
    if (sigTimer <= 0) {
      sigTimer = 1.5;
      const s = staticSignature();
      if (s !== signature) {
        signature = s;
        meshes = null;
        chunks.clear();
      }
    }
    if (x == null) return;
    const cx = Math.floor(x / CHW), cz = Math.floor(z / CHW);
    for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) {
      if (ensureChunk(cx + dx, cz + dz)) return;
    }
  }

  return { topAt, topBelow, update, reset() { meshes = null; chunks.clear(); }, CELL };
}
