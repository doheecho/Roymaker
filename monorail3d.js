// 🚝 대현산배수지공원 모노레일 — 차량이 세 역 사이를 스스로 왔다갔다하고(이로이 눈에 보일 때만), 역에 서면 문을 연다.
// 이로이가 타면 차 안에서만 걸어 다니고, 문이 열린 쪽으로 걸어 나가면 내린다. 지붕 위에 올라타는 것은 neighborhood3d.js의 ridingRoof가 맡는다.
// 노선·역 자리·난간은 monorail_data.js(tools/make_daehyun이 만든다). 궤도와 승강장 모양은 place_대현산모노레일.glb에 있다.
import { MONORAIL } from "./monorail_data.js?v=20270132a";

const NEAR = 4.5, FAR = 9;        // 승강장에서 이만큼(raw) 안이면 묻고, 이만큼 벗어나면 다시 물을 수 있다
const LEVEL = 4;                  // 위아래로 이만큼 넘게 떨어져 있으면(계단 아래 등) 묻지 않는다
const SHOW = 900;                 // 이보다 멀면 차량을 그리지 않는다(raw)
const RUN_FAR = 420;              // 이보다 멀면 눈에 보여도 세워 둔다(raw)
const WAIT_NEAR = 30;             // 승강장 근처에서 기다리면 등지고 있어도 움직인다(raw)
const DWELL = 6;                  // 역에 서 있는 시간(실제 초, X1)
const DOOR_T = 0.9;               // 문이 다 열리는 데 걸리는 시간(초)
const CALL_T = 6;                 // 탄다고 했을 때 다른 데 있던 차가 오는 데 걸리는 가장 긴 시간(초)
// 역마다 열리는 문 [서쪽(승강장·계단 쪽), 동쪽(아파트 쪽)] — 시점과 공원은 출구가 하나, 신당현대아파트는 양쪽
const DOORS = [[1, 0], [1, 1], [1, 0]];
// 차 모양(차량 GLB의 m): x- = 서쪽, z+ = 올라가는 쪽
const HALF_W = 1.12, HALF_L = 1.95, ROOF_L = 1.6, ROOF_Y = 2.5, DOOR = 0.78, DOOR_H = 2.02, IN_X = 0.82, IN_Z = 0.98, DOOR_WALK = 0.56;
const WALK_IN = 5.5;              // 차 안에서 걷는 빠르기(차 m/s)

export function createMonorail({ THREE, scene, gltfLoader, W, scale = 1.56, version = "", bodyR = 0.18 * W }) {
  const { path, len, stations, minutes } = MONORAIL;
  const K = scale * W;             // 차 m → 월드
  const n = path.length - 1;
  const car = new THREE.Group();
  car.name = "monorail-car";
  car.userData.noCollide = true;
  const body = new THREE.Group();
  body.scale.setScalar(K);
  car.add(body);
  scene.add(car);
  let s = stations[0].s, dir = 1, loading = false, asked = null, ride = null;
  // 지금 하는 일: 역에 서 있기(dwell) / 다음 역으로 가기(move) / 부른 역으로 오기(call)
  let act = { kind: "dwell", i: 0, t: 0 };
  const door = [0, 0];             // 서쪽·동쪽 문이 열린 정도
  const leaves = [];               // 문짝 { m, side, sgn }

  // 승강장에서 묻는 자리: 서쪽 승강장, 신당현대아파트는 동쪽(아파트 쪽) 승강장도
  const spots = [];
  function at(v) {                 // 노선 위 자리 s(raw) → 월드 좌표와 진행 방향
    const t = Math.max(0, Math.min(1, v / len)) * n, i = Math.min(n - 1, Math.floor(t)), f = t - i, a = path[i], b = path[i + 1];
    return { x: (a[0] + (b[0] - a[0]) * f) * W, y: (a[1] + (b[1] - a[1]) * f) * W, z: (a[2] + (b[2] - a[2]) * f) * W, yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) };
  }
  stations.forEach((q, i) => {
    spots.push({ i, x: q.x, z: q.z, y: q.y });
    if (DOORS[i][1]) { const c = at(q.s); spots.push({ i, x: 2 * c.x / W - q.x, z: 2 * c.z / W - q.z, y: q.y }); }
  });
  let yaw = at(s).yaw;
  function place(dt = 1) {
    const p = at(s);
    yaw += Math.atan2(Math.sin(p.yaw - yaw), Math.cos(p.yaw - yaw)) * Math.min(1, dt * 6);
    car.position.set(p.x, p.y, p.z);
    car.rotation.y = yaw;          // 차 바닥은 비탈에서도 수평이다
  }
  place();

  function load() {
    if (loading) return;
    loading = true;
    gltfLoader.load(`models/asset_모노레일차량.glb?v=${version}`, (g) => {
      g.scene.traverse((o) => { if (o.isMesh) { o.castShadow = !o.material?.transparent; o.receiveShadow = true; o.userData.noCollide = true; } });
      body.add(g.scene);
    }, undefined, (e) => console.warn("[모노레일] 차량 모델을 못 불러왔다", e));
    // 문짝 네 장(한쪽에 두 장씩 양옆으로 열린다)
    const white = new THREE.MeshStandardMaterial({ color: 0xeef0f1, roughness: 0.6 }), dark = new THREE.MeshStandardMaterial({ color: 0x23272b, roughness: 0.6 });
    const glass = new THREE.MeshStandardMaterial({ color: 0x26343e, transparent: true, opacity: 0.38, roughness: 0.2, side: THREE.DoubleSide, depthWrite: false });
    const bx = (m, y0, y1, z0, z1, t = 0.04) => { const o = new THREE.Mesh(new THREE.BoxGeometry(t, y1 - y0, z1 - z0), m); o.position.set(0, (y0 + y1) / 2, (z0 + z1) / 2); return o; };
    for (const side of [0, 1]) for (const sgn of [-1, 1]) {
      const m = new THREE.Group(), z = (a) => sgn * a, D = DOOR;
      const seg = (mt, y0, y1, a, b, t) => m.add(bx(mt, y0, y1, Math.min(z(a), z(b)), Math.max(z(a), z(b)), t));
      seg(white, 0.02, 0.5, 0.01, D, 0.04); seg(dark, 0.5, 0.56, 0.01, D, 0.05); seg(dark, DOOR_H - 0.08, DOOR_H, 0.01, D, 0.05);
      seg(dark, 0.5, DOOR_H, 0.01, 0.07, 0.05); seg(dark, 0.5, DOOR_H, D - 0.05, D, 0.05); seg(glass, 0.56, DOOR_H - 0.08, 0.07, D - 0.05, 0.02);
      m.traverse((o) => { o.userData.noCollide = true; });
      m.position.x = (side ? 1 : -1) * (HALF_W + 0.05);
      body.add(m);
      leaves.push({ m, side, sgn });
    }
    // 앞뒤 아래쪽 그림(img/monorail_front.webp): 그 파일만 바꾸면 그림이 바뀐다
    new THREE.TextureLoader().load(`img/monorail_front.webp?v=${version}`, (tx) => {
      tx.colorSpace = THREE.SRGBColorSpace;
      tx.anisotropy = 4;
      const mt = new THREE.MeshStandardMaterial({ map: tx, transparent: true, roughness: 0.7, polygonOffset: true, polygonOffsetFactor: -2 });
      const zAt = (y) => 1.25 + (1.98 - 1.25) * (y + 0.92) / 1.14 + 0.03, y0 = -0.82, y1 = 0.12, wd = 0.66;
      for (const e of [-1, 1]) {
        const g = new THREE.BufferGeometry();
        // 바깥에서 볼 때 왼쪽 아래부터 시계 반대 방향
        const P = [[-wd * e, y0], [wd * e, y0], [wd * e, y1], [-wd * e, y1]].flatMap(([x, y]) => [x, y, e * zAt(y)]);
        g.setAttribute("position", new THREE.Float32BufferAttribute(P, 3));
        g.setAttribute("uv", new THREE.Float32BufferAttribute([0, 0, 1, 0, 1, 1, 0, 1], 2));
        g.setIndex([0, 1, 2, 0, 2, 3]);
        g.computeVertexNormals();
        const o = new THREE.Mesh(g, mt);
        o.userData.noCollide = true;
        body.add(o);
      }
    });
    setDoors();
  }
  function setDoors() { for (const l of leaves) l.m.position.z = l.sgn * door[l.side] * (DOOR - 0.06); }
  const ease = (t) => t * t * (3 - 2 * t);
  const legMin = (a, b) => minutes[Math.min(a, b)];
  function minutesBetween(from, to) { let t = 0; for (let i = Math.min(from, to); i < Math.max(from, to); i++) t += minutes[i]; return t; }

  // 월드 자리 → 차 안 자리표(차 m)
  function toLocal(x, z) { const dx = x - car.position.x, dz = z - car.position.z, c = Math.cos(yaw), q = Math.sin(yaw); return { x: (dx * c - dz * q) / K, z: (dx * q + dz * c) / K }; }
  function toWorld(lx, lz) { const c = Math.cos(yaw), q = Math.sin(yaw); return { x: car.position.x + (lx * c + lz * q) * K, z: car.position.z + (-lx * q + lz * c) * K }; }

  function dwellAt(i) { act = { kind: "dwell", i, t: 0 }; s = stations[i].s; }
  function depart() {
    const i = act.i;
    if (ride?.in) dir = ride.to > i ? 1 : -1;
    else if (i === 0) dir = 1;
    else if (i === stations.length - 1) dir = -1;
    act = { kind: "move", a: i, b: i + dir, t: 0, min: legMin(i, i + dir) };
  }
  // 차를 dt(실제 초, 배속 포함)·gameMin(그동안의 게임 분)만큼 움직인다
  function run(dt, gameMin) {
    let want = [0, 0];
    if (act.kind === "dwell") {
      act.t += dt;
      const boarding = ride && !ride.in, arrived = ride?.in && act.i === ride.to, leaving = ride?.in && act.i === ride.from;
      if (boarding && act.i !== ride.from) call(ride.from);
      else if (boarding || arrived) { want = DOORS[act.i]; act.t = Math.max(act.t, DOOR_T); }
      else if (leaving) { if (door[0] + door[1] < 0.01) depart(); }
      else if (act.t < DWELL - DOOR_T) want = DOORS[act.i];
      else if (door[0] + door[1] < 0.01) depart();
    } else if (act.kind === "call") {
      act.t = Math.min(act.T, act.t + dt);
      s = act.s0 + (stations[act.i].s - act.s0) * ease(act.t / act.T);
      if (act.t >= act.T) dwellAt(act.i);
    } else {
      if (ride && !ride.in) call(ride.from);   // 기다리는 사람이 있으면 그 역으로 온다
      else {
        const t0 = act.t;
        act.t = Math.min(act.min, act.t + gameMin);
        s = stations[act.a].s + (stations[act.b].s - stations[act.a].s) * ease(act.t / act.min);
        if (ride) {
          ride.t = act.t >= act.min ? ride.done + act.min : ride.t + act.t - t0;
          while (ride.whole + 1 <= ride.t + 1e-6) { ride.whole += 1; ride.onMinute?.(); if (!ride) return; }
          ride.onProgress?.(ride.t / ride.total);
        }
        if (act.t >= act.min) {
          if (ride) ride.done += act.min;
          const i = act.b;
          dwellAt(i);
          if (ride) ride.onStop?.(i, i === ride.to);
        }
      }
    }
    for (const k of [0, 1]) door[k] += Math.sign(want[k] - door[k]) * Math.min(Math.abs(want[k] - door[k]), dt / DOOR_T);
    setDoors();
    place(dt);
  }
  function call(i) { act = { kind: "call", i, s0: s, t: 0, T: Math.max(1, Math.min(CALL_T, Math.abs(stations[i].s - s) / 12)) }; }

  return {
    stations, spots, car, minutesBetween,
    walls: MONORAIL.walls,
    get riding() { return !!ride; },
    get inside() { return !!ride?.in; },
    // 타기: 차가 오면 문이 열리고 올라탄다. onStop(역, 목적지인가) = 역에 섰을 때, onExit(역) = 내렸을 때
    start(from, to, pos, cbs = {}) {
      load();
      ride = { from, to, in: false, step: 0, x0: pos.x, y0: pos.y, z0: pos.z, lx: 0, lz: 0, t: 0, done: 0, whole: 0, total: minutesBetween(from, to), ...cbs };
      asked = to;
    },
    cancel() { ride = null; },
    // 한 프레임. seen = 차가 화면에 보이나, onRoof = 이로이가 지붕 위에 있나, mv = 차 안에서 걷는 방향(월드 x·z, 크기 0~1)
    // 타고 있으면 이로이 자리 { x, y, z, face } 를 돌려준다
    update({ dt, rdt, gameMin, pos, canAsk, seen, onRoof, paused, mv }) {
      const d = pos ? Math.hypot(pos.x - car.position.x, pos.z - car.position.z) / W : Infinity;
      car.visible = d <= SHOW || !!ride;
      if (car.visible) load();
      if (!pos) return null;
      let near = null, nd = Infinity;
      for (const q of spots) { const e = Math.hypot(pos.x / W - q.x, pos.z / W - q.z); if (e < nd) { nd = e; near = q; } }
      if (!paused && (ride || onRoof || (seen && d < RUN_FAR) || nd < WAIT_NEAR)) run(rdt, gameMin);
      if (ride) return paused ? null : rideStep(dt, pos, mv);
      if (asked !== null && !(near.i === asked && nd <= FAR)) asked = null;
      if (canAsk && asked === null && nd < NEAR && Math.abs(pos.y / W - near.y) < LEVEL) { asked = near.i; window.openMonorail?.(near.i); }
      return null;
    },
    yaw: () => yaw,
    heading: () => (dir > 0 ? yaw : yaw + Math.PI),
    // 지붕 윗면(월드). 지붕 밖이면 null
    roofAt(x, z) {
      if (!car.visible) return null;
      const p = toLocal(x, z);
      if (Math.abs(p.x) > HALF_W + 0.04 || Math.abs(p.z) > ROOF_L) return null;
      return { y: car.position.y + ROOF_Y * K, x: car.position.x, yBase: car.position.y, z: car.position.z, yaw };
    },
    // 바깥에서 차 몸통에 부딪히나
    blocks(x, z, y) {
      if (ride?.in || !car.visible || y >= car.position.y + (ROOF_Y - 0.35) * K || y < car.position.y - 2.4 * K) return false;
      const p = toLocal(x, z), r = bodyR / K;
      return Math.abs(p.x) < HALF_W + r && Math.abs(p.z) < HALF_L + r;
    },
  };

  function rideStep(dt, pos, mv) {
    const r = ride;
    if (!r.in) {                   // 승강장에서 기다렸다가 문이 열리면 올라탄다
      const open = act.kind === "dwell" && act.i === r.from && door[0] > 0.95;
      if (!open) return { x: r.x0, y: r.y0, z: r.z0, face: null, wait: true };
      if (r.step === 0) { r.side = toLocal(r.x0, r.z0).x > 0 ? 1 : -1; r.onBoard?.(); }
      r.step = Math.min(1, r.step + dt / 0.8);
      const a = toLocal(r.x0, r.z0), f = r.step;
      // 문 앞까지 간 다음 안으로
      const px = r.side * (HALF_W + 0.35), k = f < 0.5 ? f * 2 : 1, k2 = f < 0.5 ? 0 : (f - 0.5) * 2;
      const lx = (a.x + (px - a.x) * k) * (1 - k2) + r.side * 0.2 * k2, lz = a.z * (1 - k);
      const q = toWorld(lx, lz);
      if (f >= 1) { r.in = true; r.lx = r.side * 0.2; r.lz = 0; }
      return { x: q.x, y: r.y0 + (car.position.y - r.y0) * f, z: q.z, face: Math.atan2(car.position.x - pos.x, car.position.z - pos.z), moving: true };
    }
    let face = null;
    const m = mv ? Math.hypot(mv.x, mv.z) : 0;
    if (m > 0.05) {
      const c = Math.cos(yaw), q = Math.sin(yaw), v = WALK_IN * dt;
      const nx = r.lx + (mv.x * c - mv.z * q) * v, nz = r.lz + (mv.x * q + mv.z * c) * v;
      const stop = act.kind === "dwell" && !(act.i === r.from && r.t === 0);
      const canOut = (sd) => stop && door[sd > 0 ? 1 : 0] > 0.8;
      const inDoor = Math.abs(r.lz) <= DOOR_WALK, sd = nx > 0 ? 1 : -1;
      r.lx = inDoor && canOut(sd) ? nx : Math.max(-IN_X, Math.min(IN_X, nx));
      // 문턱을 넘는 동안은 문틀에 걸리지 않게 옆으로 못 벗어난다
      const lim = Math.abs(r.lx) > IN_X ? DOOR_WALK : IN_Z;
      r.lz = Math.max(-lim, Math.min(lim, nz));
      face = Math.atan2(mv.x, mv.z);
      if (Math.abs(r.lx) > HALF_W) {
        const q2 = toWorld(sd * (HALF_W + bodyR / K + 0.04), r.lz), i = act.i;
        asked = i;
        ride = null;
        act.t = Math.max(act.t, DWELL - DOOR_T - 1.5);   // 내리고 나면 곧 문을 닫고 떠난다
        r.onExit?.(i, q2.x, car.position.y, q2.z);
        return null;
      }
    } else if (act.kind !== "dwell") r.lx = Math.max(-IN_X, Math.min(IN_X, r.lx));
    // 문이 닫히는데 문턱에 서 있으면 안으로 들인다
    if (Math.abs(r.lx) > IN_X && door[r.lx > 0 ? 1 : 0] < 0.8) r.lx = Math.sign(r.lx) * IN_X;
    const q = toWorld(r.lx, r.lz);
    return { x: q.x, y: car.position.y + 0.01, z: q.z, face, moving: m > 0.05 };
  }
}
