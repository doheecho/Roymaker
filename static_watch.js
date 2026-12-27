// ── 걷기 계산용 "고정된 메시" 장부 (walk_collision.js · glb_surface.js가 같이 쓴다) ──
// 예전에는 장면에 고정 메시가 하나만 생기거나 숨어도 로이 둘레 벽·바닥 계산을 전부 버리고 다시 했다.
// 도시를 촘촘히 채운 뒤로는 걷는 내내 칸이 생기고 사라져서 계속 다시 계산하느라 화면이 멈칫했다.
// 이제는 바뀐 메시만 골라 "그 메시가 놓인 자리"만 알려 준다. 멀리서 바뀐 것은 로이와 상관없다.
import * as THREE from "three";

const _m = new THREE.Matrix4(), _box = new THREE.Box3();
const instBoxCache = new WeakMap(); // InstancedMesh → { count, version, boxes: [minx, minz, maxx, maxz]… }
export function instanceBoxes(mesh) {
  let c = instBoxCache.get(mesh);
  if (c && c.count === mesh.count && c.version === mesh.instanceMatrix.version) return c;
  const boxes = new Float32Array(mesh.count * 4), g = mesh.geometry;
  if (!g.boundingBox) g.computeBoundingBox();
  for (let i = 0; i < mesh.count; i++) {
    mesh.getMatrixAt(i, _m);
    _m.premultiply(mesh.matrixWorld);
    _box.copy(g.boundingBox).applyMatrix4(_m);
    boxes[i * 4] = _box.min.x; boxes[i * 4 + 1] = _box.min.z; boxes[i * 4 + 2] = _box.max.x; boxes[i * 4 + 3] = _box.max.z;
  }
  c = { count: mesh.count, version: mesh.instanceMatrix.version, boxes };
  instBoxCache.set(mesh, c);
  return c;
}
// 모아 둔 뒤에 숨겨진 메시(모델이 붙어 사라진 임시 상자 등)는 칸을 계산할 때 건너뛴다
export function shownNow(o) {
  for (let q = o; q; q = q.parent) if (!q.visible) return false;
  return true;
}

export function createStaticWatch({ scene, isExcluded = () => false, accept = null }) {
  const known = new Map(); // mesh → { mesh, sig, minx, minz, maxx, maxz, seen, skip }
  let round = 0;
  // 정적 메시(고정된 것) + userData.collide 표시가 달린 묶음(거리에 따라 불러오는 건물) 안의 메시
  function walk(o, flagged, fn) {
    if (!o.visible) return;
    const f = flagged || !!o.userData.collide;
    if (o.isMesh && !o.isSkinnedMesh && (f || o.matrixAutoUpdate === false) && !o.userData.noCollide) fn(o);
    const cs = o.children;
    for (let i = 0; i < cs.length; i++) walk(cs[i], f, fn);
  }
  function measure(o, e) {
    const g = o.geometry;
    e.skip = true;
    if (!g?.attributes?.position || isExcluded(o)) return;
    if (!g.boundingBox) g.computeBoundingBox();
    if (o.isInstancedMesh) {
      if (!o.count) return;
      const b = instanceBoxes(o).boxes;
      e.minx = e.minz = Infinity; e.maxx = e.maxz = -Infinity;
      for (let i = 0; i < b.length; i += 4) {
        if (b[i] < e.minx) e.minx = b[i];
        if (b[i + 1] < e.minz) e.minz = b[i + 1];
        if (b[i + 2] > e.maxx) e.maxx = b[i + 2];
        if (b[i + 3] > e.maxz) e.maxz = b[i + 3];
      }
    } else {
      _box.copy(g.boundingBox).applyMatrix4(o.matrixWorld);
      e.minx = _box.min.x; e.minz = _box.min.z; e.maxx = _box.max.x; e.maxz = _box.max.z;
    }
    e.skip = !!accept && !accept(o, e);
  }
  const sigOf = (o) => {
    const e = o.matrixWorld.elements;
    return (o.isInstancedMesh ? o.count * 131 : 0) + Math.round(e[12] * 10) * 3 + Math.round(e[13] * 10) * 7 + Math.round(e[14] * 10) * 100003;
  };
  // 바뀐 자리들의 상자를 돌려준다(없으면 빈 배열)
  function poll() {
    const dirty = [];
    round++;
    walk(scene, false, (o) => {
      let e = known.get(o);
      if (!e) {
        o.updateWorldMatrix(true, false); // 아직 한 번도 안 그려진 새 메시
        known.set(o, (e = { mesh: o, sig: sigOf(o), skip: true, minx: 0, minz: 0, maxx: 0, maxz: 0, seen: round }));
        measure(o, e);
        if (!e.skip) dirty.push({ ...e });
        return;
      }
      e.seen = round;
      const s = sigOf(o);
      if (s === e.sig) return;
      if (!e.skip) dirty.push({ ...e }); // 있던 자리
      e.sig = s;
      measure(o, e);
      if (!e.skip) dirty.push({ ...e }); // 새 자리
    });
    for (const [o, e] of known) if (e.seen !== round) { known.delete(o); if (!e.skip) dirty.push(e); }
    return dirty;
  }
  // 상자에 걸친 메시들
  function near(x0, z0, x1, z1) {
    if (!round) poll();
    const out = [];
    for (const e of known.values()) if (!e.skip && e.maxx >= x0 && e.minx <= x1 && e.maxz >= z0 && e.minz <= z1) out.push(e.mesh);
    return out;
  }
  return { poll, near };
}

// 칸 묶음 관리: 없는 칸부터, 그다음 낡은 칸을 프레임마다 조금씩(budget ms) 다시 만든다.
// 다시 만드는 동안에는 예전 결과를 그대로 쓴다. build(cx, cz)는 중간중간 yield하는 제너레이터.
export function createChunkStore({ watch, CHW, build, budget = 2.5, period = 1.5 }) {
  const chunks = new Map(); // 열쇠 → { data, stale, cx, cz }
  let timer = 0, job = null;
  const keyOf = (cx, cz) => cx + "," + cz;
  function markDirty() {
    const boxes = watch.poll();
    if (!boxes.length) return;
    const hit = (cx, cz) => {
      const x0 = cx * CHW, z0 = cz * CHW, x1 = x0 + CHW, z1 = z0 + CHW;
      return boxes.some((b) => b.maxx >= x0 && b.minx <= x1 && b.maxz >= z0 && b.minz <= z1);
    };
    for (const c of chunks.values()) if (!c.stale && hit(c.cx, c.cz)) c.stale = true;
    if (job && hit(job.cx, job.cz)) job.again = true;
  }
  function get(cx, cz) { // 바로 필요한데 없으면 그 자리에서 끝까지 만든다
    const key = keyOf(cx, cz);
    let c = chunks.get(key);
    if (!c) {
      const g = job && job.key === key ? job.gen : build(cx, cz);
      const again = !!job && job.key === key && job.again;
      if (job && job.key === key) job = null;
      let r;
      do r = g.next(); while (!r.done);
      chunks.set(key, (c = { data: r.value, stale: again, cx, cz }));
    }
    return c.data;
  }
  // 할 일이 남아 있으면 true
  function update(dt, x, z) {
    timer -= dt;
    if (timer <= 0) { timer = period; markDirty(); }
    if (x == null) return false;
    const cx = Math.floor(x / CHW), cz = Math.floor(z / CHW);
    const t0 = performance.now();
    if (job && Math.max(Math.abs(job.cx - cx), Math.abs(job.cz - cz)) > 1) job = null; // 지나쳐 온 칸
    for (;;) {
      if (!job) {
        let best = null, bs = Infinity;
        for (let dz = -1; dz <= 1; dz++) for (let dx = -1; dx <= 1; dx++) {
          const c = chunks.get(keyOf(cx + dx, cz + dz));
          if (c && !c.stale) continue;
          const s = (c ? 10 : 0) + Math.abs(dx) + Math.abs(dz);
          if (s < bs) { bs = s; best = [cx + dx, cz + dz]; }
        }
        if (!best) break;
        job = { key: keyOf(best[0], best[1]), cx: best[0], cz: best[1], gen: build(best[0], best[1]), again: false };
      }
      const r = job.gen.next();
      if (r.done) { chunks.set(job.key, { data: r.value, stale: job.again, cx: job.cx, cz: job.cz }); job = null; }
      if (performance.now() - t0 > budget) return true;
    }
    if (chunks.size > 150) for (const [k, c] of chunks) if (Math.max(Math.abs(c.cx - cx), Math.abs(c.cz - cz)) > 3) chunks.delete(k);
    return false;
  }
  return { get, update, touch() { timer = 0; } };
}
