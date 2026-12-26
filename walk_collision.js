// ── 걷기 충돌: 실제 3D 모델의 벽면으로 막기 ──
// 건물·담·울타리·문주를 따로 손으로 그리지 않고, 장면에 놓인 정적 메시(움직이지 않게 고정된 것)의
// "세워진 면"(벽·기둥·울타리 판)을 사람 키 높이 몇 군데에서 가로로 잘라 본다. 잘린 자리가 지나는 칸은 막힌다.
// → 문주처럼 가운데가 뚫린 구조는 기둥만 막히고 가운데는 지나갈 수 있다(위의 보는 사람 키보다 높으니 안 잘린다).
// · 높이는 "그 벽 양옆 바닥 중 높은 쪽" 기준이다 — 옹벽(아래 바닥과 위 바닥 사이 벽)은 위 바닥보다 높이
//   솟지 않으니 안 잘리고(옹벽은 지금처럼 단차 규칙이 맡는다), 위에 난간이 있으면 그 난간만 잡힌다.
// · 칸마다 "어느 높이들이 막혔나"를 비트로 적어 둔다 — 몸이 차지하는 높이(발~머리)에 걸린 것만 막는다.
//   그래서 나뭇잎·문주 윗보·고가 밑처럼 머리 위에만 있는 것은 안 막고, 점프로 발이 울타리·담보다 높이 뜨면 넘어간다.
// · 벽을 어느 바닥 기준으로 자를지는 glb_surface.js가 알려 주는 "그 벽 밑동 바로 아래 윗면"을 쓴다.
//   계단 챌면은 아래 디딤판 기준이 되어 안 잘리고(그래서 디딤판에 서 있으면 안 막힌다),
//   월대·기단 위 난간은 그 단 기준이 되어 제대로 잘린다.
// · 칸마다 "그 칸에서 가장 높은 벽 꼭대기"도 적어 둔다 — 발이 그 꼭대기보다 높으면(성벽 위에
//   올라섰을 때처럼) 그 칸은 더 이상 막지 않는다. 안 그러면 성벽 위에 올라가 놓고 가장자리에서
//   자기 발밑 벽에 막혀 못 걷는다.
// · 로이 둘레만 필요할 때 계산한다(칸 묶음 단위). 도시 채우기처럼 나중에 생기는 메시가 있어서
//   정적 메시 수가 바뀌면 계산해 둔 것을 버리고 다시 한다.
import * as THREE from "three";

export function createWalkCollision({ scene, worldScale, groundHeightAt, surfaceBelow = null, isExcluded = () => false, overheadOpen = null }) {
  const WS = worldScale;
  const CELL = 0.4 * WS; // 칸 한 변(실제 0.4m)
  const CH = 48; // 칸 묶음 한 변의 칸 수
  const CHW = CELL * CH;
  // 바닥에서 이 높이(실제 m)마다 가로로 잘라 본다. 칸 값 = 잘린 단계들의 비트(0 = 빈칸)
  const LEVELS = [0.35, 0.8, 1.3, 2.0, 3.0, 4.5, 6.0];
  const BODY = 1.35; // 로이 키(실제 m) — 발 위 이 높이까지 걸리는 것만 막는다
  const MIN_FOOTPRINT = 0.5 * WS; // 이보다 가는 것(가로등 기둥·나무줄기·표지판 기둥)은 무시한다
  const chunks = new Map(); // "cx,cz" → Uint8Array(CH*CH)
  let meshes = null; // [{ mesh, box(world) }] — 정적 메시 목록(가끔 다시 모은다)
  let signature = -1;
  let sigTimer = 0;
  const bucketCache = new WeakMap(); // mesh → Map(chunkKey → number[] 삼각형 번호)
  const instBoxCache = new WeakMap(); // instancedMesh → { count, boxes: Float32Array(minx,minz,maxx,maxz) }

  const _m = new THREE.Matrix4();
  const _a = new THREE.Vector3(), _b = new THREE.Vector3(), _c = new THREE.Vector3();
  const _box = new THREE.Box3();

  // 정적 메시(고정된 것) + userData.collide 표시가 달린 묶음(거리에 따라 불러오는 건물) 안의 메시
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
        _box.makeEmpty();
        // 인스턴스 전체 범위(대충) — 각 인스턴스 상자는 따로 캐시한다
        const ib = instanceBoxes(o);
        for (let i = 0; i < o.count; i++) {
          _box.expandByPoint(_a.set(ib.boxes[i * 4], 0, ib.boxes[i * 4 + 1]));
          _box.expandByPoint(_a.set(ib.boxes[i * 4 + 2], 0, ib.boxes[i * 4 + 3]));
        }
        out.push({ mesh: o, minx: _box.min.x, minz: _box.min.z, maxx: _box.max.x, maxz: _box.max.z });
      } else {
        _box.copy(g.boundingBox).applyMatrix4(o.matrixWorld);
        if (Math.max(_box.max.x - _box.min.x, _box.max.z - _box.min.z) < MIN_FOOTPRINT) return;
        out.push({ mesh: o, minx: _box.min.x, minz: _box.min.z, maxx: _box.max.x, maxz: _box.max.z });
      }
    });
    return out;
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
      boxes[i * 4] = _box.min.x; boxes[i * 4 + 1] = _box.min.z; boxes[i * 4 + 2] = _box.max.x; boxes[i * 4 + 3] = _box.max.z;
    }
    c = { count: mesh.count, boxes };
    instBoxCache.set(mesh, c);
    return c;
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
  // 큰 메시는 삼각형을 칸 묶음별로 한 번만 나눠 둔다(다음부터는 그 묶음 것만 본다)
  function buckets(mesh) {
    let bk = bucketCache.get(mesh);
    if (bk) return bk;
    bk = new Map();
    const g = mesh.geometry;
    const n = triCount(g);
    for (let t = 0; t < n; t++) {
      triVerts(g, t, mesh.matrixWorld, _a, _b, _c);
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

  // 바닥 높이는 계산이 무거워서(다리·단지 데크·발판 판정) 칸(0.4m) 단위로 한 번만 구해 둔다 — 지형은 안 바뀐다
  const groundMemo = new Map();
  function groundCached(x, z) {
    const ix = Math.floor(x / CELL), iz = Math.floor(z / CELL);
    const k = ix * 73856093 ^ iz * 19349663;
    let e = groundMemo.get(k);
    if (e === undefined || e[0] !== ix || e[1] !== iz) {
      e = [ix, iz, groundHeightAt((ix + 0.5) * CELL, (iz + 0.5) * CELL)];
      groundMemo.set(k, e);
      if (groundMemo.size > 400000) groundMemo.clear();
    }
    return e[2];
  }
  // 벽 밑동(yBase) 바로 아래에 있는 바닥. GLB 윗면(월대·기단·계단 디딤판)이 있으면 그것을 쓴다.
  const SIDE_TOL = 0.15 * WS;
  function sideGround(x, z, yBase) {
    const terr = groundCached(x, z);
    if (!surfaceBelow) return terr;
    const top = surfaceBelow(x, z, yBase + SIDE_TOL);
    return top !== null && top > terr ? top : terr;
  }
  // 삼각형 하나를 칸 묶음 grid에 찍는다
  const _n = new THREE.Vector3(), _e1 = new THREE.Vector3(), _e2 = new THREE.Vector3();
  function stampTri(grid, tops, ox, oz, a, b, c) {
    _e1.subVectors(b, a); _e2.subVectors(c, a);
    _n.crossVectors(_e1, _e2);
    const len = _n.length();
    if (len < 1e-9) return;
    _n.multiplyScalar(1 / len);
    if (Math.abs(_n.y) > 0.6) return; // 바닥·지붕처럼 누운 면은 벽이 아니다
    // 벽 양옆 바닥 중 높은 쪽 기준(옹벽은 안 잡히고 그 위 난간만 잡힌다)
    const mx = (a.x + b.x + c.x) / 3, mz = (a.z + b.z + c.z) / 3;
    const hl = Math.hypot(_n.x, _n.z) || 1;
    const off = 0.5 * WS;
    const ox1 = (_n.x / hl) * off, oz1 = (_n.z / hl) * off;
    const ymin = Math.min(a.y, b.y, c.y), ymax = Math.max(a.y, b.y, c.y);
    const g = Math.max(sideGround(mx + ox1, mz + oz1, ymin), sideGround(mx - ox1, mz - oz1, ymin));
    for (let li = 0; li < LEVELS.length; li++) {
      const y = g + LEVELS[li] * WS;
      if (y < ymin || y > ymax) continue;
      // 삼각형과 가로 평면 y의 교선(선분)
      const pts = [];
      const edge = (p, q) => {
        if ((p.y - y) * (q.y - y) > 0 || p.y === q.y) return;
        const t = (y - p.y) / (q.y - p.y);
        pts.push(p.x + (q.x - p.x) * t, p.z + (q.z - p.z) * t);
      };
      edge(a, b); edge(b, c); edge(c, a);
      if (pts.length < 4) continue;
      const [x1, z1, x2, z2] = pts;
      const steps = Math.max(1, Math.ceil(Math.hypot(x2 - x1, z2 - z1) / (CELL * 0.5)));
      for (let s = 0; s <= steps; s++) {
        const px = x1 + ((x2 - x1) * s) / steps, pz = z1 + ((z2 - z1) * s) / steps;
        const ix = Math.floor((px - ox) / CELL), iz = Math.floor((pz - oz) / CELL);
        if (ix < 0 || iz < 0 || ix >= CH || iz >= CH) continue;
        const k = iz * CH + ix;
        grid[k] |= 1 << li;
        if (ymax > tops[k]) tops[k] = ymax; // 이 칸에서 가장 높은 벽 꼭대기
        addSpan(k, ymin, ymax);
        if (y < curBottoms[k]) curBottoms[k] = y; // 이 칸에서 가장 낮게 잘린 벽 높이(머리 위 보 판정용)
      }
    }
  }

  let curBottoms = null, curSpans = null;
  // 칸마다 벽이 실제로 차지하는 높이 구간들 — 아래 난간과 위 지붕이 한 칸에 겹쳐도 그 사이 빈 높이(환승통로 문)는 지나가게
  function addSpan(k, lo, hi) {
    const L = curSpans.get(k);
    if (!L) { curSpans.set(k, [lo, hi]); return; }
    for (let i = 0; i < L.length; i += 2) if (lo <= L[i + 1] + 0.3 * WS && hi >= L[i] - 0.3 * WS) {
      if (lo < L[i]) L[i] = lo;
      if (hi > L[i + 1]) L[i + 1] = hi;
      return;
    }
    L.push(lo, hi);
  }
  function wallAtBody(ck, k, footY) {
    const L = ck.spans.get(k);
    if (!L) return true;
    for (let i = 0; i < L.length; i += 2) if (L[i] < footY + HEAD_CLEAR * WS && L[i + 1] > footY + TOP_EPS) return true;
    return false;
  }
  function buildChunk(cx, cz) {
    const grid = new Uint8Array(CH * CH);
    const tops = new Float32Array(CH * CH).fill(-Infinity);
    const bottoms = new Float32Array(CH * CH).fill(Infinity);
    curBottoms = bottoms;
    const spans = curSpans = new Map();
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
          if (Math.max(b[i * 4 + 2] - b[i * 4], b[i * 4 + 3] - b[i * 4 + 1]) < MIN_FOOTPRINT) continue;
          mesh.getMatrixAt(i, _m);
          _m.premultiply(mesh.matrixWorld);
          for (let t = 0; t < n; t++) { triVerts(g, t, _m, _a, _b, _c); stampTri(grid, tops, ox, oz, _a, _b, _c); }
        }
      } else {
        const list = buckets(mesh).get(key);
        if (!list) continue;
        for (const t of list) { triVerts(g, t, mesh.matrixWorld, _a, _b, _c); stampTri(grid, tops, ox, oz, _a, _b, _c); }
      }
    }
    return { grid, tops, bottoms, spans };
  }

  function chunkAt(x, z) {
    const cx = Math.floor(x / CHW), cz = Math.floor(z / CHW);
    const key = cx + "," + cz;
    let ck = chunks.get(key);
    if (!ck) {
      if (!meshes) meshes = collectMeshes();
      ck = buildChunk(cx, cz);
      chunks.set(key, ck);
    }
    const ix = Math.floor((x - cx * CHW) / CELL), iz = Math.floor((z - cz * CHW) / CELL);
    return { ck, k: iz * CH + ix };
  }
  function levelAt(x, z) {
    const { ck, k } = chunkAt(x, z);
    return ck.grid[k];
  }

  const R = 0.18 * WS; // 몸 반지름(실제 약 18cm)
  const OFFS = [[0, 0], [R, 0], [-R, 0], [0, R], [0, -R]];
  // footHeightRaw: 지금 발이 "밟고 선 바닥"에서 몇 m(실제) 떠 있나 — 몸이 차지하는 높이(발+0.1 ~
  //   발+키)에 걸린 칸만 막는다.
  // footWorldY: 발의 실제 높이(월드). 발이 그 칸 벽 꼭대기보다 높으면(성벽·월대 위에 올라섰거나
  //   점프로 턱을 넘어 그 위에 섰으면) 그 칸은 더 이상 막지 않는다 — 안 그러면 올라가 놓고
  //   제 발밑 벽에 갇힌다.
  // stepUp: 무릎 높이만큼은 그냥 걸어서 올라선다(월드 단위). 계단처럼 생긴 모델을 일일이
  //   알아보지 않아도, "낮으면 올라선다"는 규칙 하나로 턱·디딤판·연석을 모두 넘는다.
  //   단, 올라설 바닥이 실제로 있는 곳만 — 밟을 데가 없는 낮은 난간을 뚫고 가지 않게
  //   surfaceBelow 로 그 자리에 디딜 면이 있는지 확인한다.
  const TOP_EPS = 0.05 * WS;
  const HEAD_CLEAR = 1.6; // 발에서 이 높이(실제 m)보다 위에서 시작하는 벽은 머리 위라 안 막는다
  function blocked(x, z, footHeightRaw = 0, footWorldY = null, stepUp = 0) {
    let mask = 0;
    for (let li = 0; li < LEVELS.length; li++) {
      if (LEVELS[li] >= footHeightRaw + 0.1 && LEVELS[li] <= footHeightRaw + BODY) mask |= 1 << li;
    }
    if (!mask) return false;
    for (const [dx, dz] of OFFS) {
      const px = x + dx, pz = z + dz;
      const { ck, k } = chunkAt(px, pz);
      if (!(ck.grid[k] & mask)) continue;
      if (footWorldY !== null) {
        if (footWorldY >= ck.tops[k] - TOP_EPS) continue;        // 이미 그 위에 올라서 있다
        if (!wallAtBody(ck, k, footWorldY)) continue;           // 몸 높이에는 벽이 없다(위아래에만 있다)
        // 그 칸의 벽이 머리보다 위에서 시작하면(문 위 간판 보·처마·육교 밑) 그 밑으로 지나간다.
        // (벽은 "벽 밑 바닥" 기준으로 잘라 찍는데, 보 밑의 작은 턱을 바닥으로 잡으면 보가 발 높이 벽으로 찍혔다)
        // 단, 정말 밑이 뚫려 있는지(위로 쏜 광선이 보 밑면에 닿는지) 확인한다 — 높은 월대 옆면은 그대로 막힌다
        if (overheadOpen && footWorldY + HEAD_CLEAR * WS < ck.bottoms[k] && overheadOpen(px, pz, footWorldY, ck.bottoms[k])) continue;
        if (stepUp > 0 && ck.tops[k] <= footWorldY + 0.3 * WS) continue; // 발목 높이 턱(다리 끝 디딤돌 등)은 그냥 넘는다
        if (stepUp > 0 && ck.tops[k] <= footWorldY + stepUp && surfaceBelow) {
          const top = surfaceBelow(px, pz, footWorldY + stepUp);  // 올라설 바닥이 있나
          if (top !== null && top > footWorldY + TOP_EPS) continue;
        }
      }
      return true;
    }
    return false;
  }

  function ensureChunk(cx, cz) {
    const key = cx + "," + cz;
    if (chunks.has(key)) return false;
    if (!meshes) meshes = collectMeshes();
    chunks.set(key, buildChunk(cx, cz));
    return true;
  }
  // 정적 메시가 새로 생기거나(도시 채우기·건물 모델 스트리밍) 보이기/숨기기가 바뀌면 다시 계산한다.
  // 그리고 로이 둘레 3×3 칸 묶음을 프레임마다 하나씩 미리 계산해 둔다(걷다가 한꺼번에 몰려 끊기지 않게).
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

  return { blocked, update, levelAt, reset() { meshes = null; chunks.clear(); }, CELL, LEVELS };
}
