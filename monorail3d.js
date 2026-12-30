// 🚝 대현산배수지공원 모노레일 — 거리 모험 안에서 차량을 움직이고, 역 앞에 오면 monorail.js(탑승 창)를 부른다.
// 노선·역 자리는 monorail_data.js(tools/make_daehyun이 만든다). 궤도와 승강장 모양은 place_대현산모노레일.glb에 있다.
import { MONORAIL } from "./monorail_data.js?v=20270131a";

const NEAR = 4.5, FAR = 9;        // 승강장에서 이만큼(raw) 안이면 묻고, 이만큼 벗어나면 다시 물을 수 있다
const LEVEL = 4;                  // 위아래로 이만큼 넘게 떨어져 있으면(계단 아래 등) 묻지 않는다
const SHOW = 900;                 // 이보다 멀면 차량을 그리지 않는다(raw)
const DWELL = 0.12;               // 떠나기 전·도착한 뒤 멈춰 있는 시간(게임 분)

export function createMonorail({ THREE, scene, gltfLoader, W, scale = 1.56, version = "" }) {
  const { path, len, stations, minutes } = MONORAIL;
  const n = path.length - 1;
  const car = new THREE.Group();
  car.name = "monorail-car";
  car.userData.noCollide = true;
  scene.add(car);
  let s = stations[0].s, dir = 1, loading = false, asked = null, ride = null;

  // 노선 위 자리 s(raw) → 월드 좌표와 진행 방향
  function at(v) {
    const t = Math.max(0, Math.min(1, v / len)) * n, i = Math.min(n - 1, Math.floor(t)), f = t - i, a = path[i], b = path[i + 1];
    return { x: (a[0] + (b[0] - a[0]) * f) * W, y: (a[1] + (b[1] - a[1]) * f) * W, z: (a[2] + (b[2] - a[2]) * f) * W, yaw: Math.atan2(b[0] - a[0], b[2] - a[2]) };
  }
  let yaw = null;
  function place(dt = 1) {
    const p = at(s);
    if (yaw === null) yaw = p.yaw;
    yaw += (p.yaw - yaw) * Math.min(1, dt * 6);
    car.position.set(p.x, p.y, p.z);
    car.rotation.y = yaw;            // 차 바닥은 비탈에서도 수평이다
    return p;
  }
  place();
  function load() {
    if (loading) return;
    loading = true;
    gltfLoader.load(`models/asset_모노레일차량.glb?v=${version}`, (g) => {
      g.scene.scale.setScalar(scale * W);
      g.scene.traverse((o) => { if (o.isMesh) { o.castShadow = !o.material?.transparent; o.receiveShadow = true; o.userData.noCollide = true; } });
      car.add(g.scene);
    }, undefined, (e) => console.warn("[모노레일] 차량 모델을 못 불러왔다", e));
  }
  const ease = (t) => t * t * (3 - 2 * t);

  // from → to 를 지나는 구간들: [{ a, b, min }] (한 구간씩 minutes 만큼 걸린다)
  function legsOf(from, to) {
    const d = to > from ? 1 : -1, o = [];
    for (let i = from; i !== to; i += d) o.push({ a: i, b: i + d, min: minutes[Math.min(i, i + d)] });
    return o;
  }
  return {
    stations, car, legsOf,
    get riding() { return !!ride; },
    get ride() { return ride; },
    minutesBetween: (from, to) => legsOf(from, to).reduce((t, l) => t + l.min, 0),
    // 타고 출발: 끝나면 onArrive(역 번호). onMinute = 게임 시간 1분이 지날 때마다, onLeg = 역 하나를 지날 때마다
    start(from, to, { onArrive, onMinute, onProgress } = {}) {
      load();
      s = stations[from].s;
      dir = to > from ? 1 : -1;
      yaw = null;
      place();
      ride = { from, to, legs: legsOf(from, to), total: 0, t: 0, whole: 0, onArrive, onMinute, onProgress };
      ride.total = ride.legs.reduce((q, l) => q + l.min, 0);
      asked = to;
    },
    cancel() { ride = null; },
    // gameMin = 이번 프레임에 흐른 게임 시간(분, 탑승 중), dt = 실제 초, pos = 로이 자리(월드)
    update(dt, gameMin, pos, canAsk) {
      const far = !pos || Math.hypot(pos.x - car.position.x, pos.z - car.position.z) > SHOW * W;
      car.visible = !far || !!ride;
      if (car.visible) load();
      if (ride) {
        ride.t = Math.min(ride.total, ride.t + gameMin);
        while (ride.whole + 1 <= ride.t + 1e-6) { ride.whole += 1; ride.onMinute?.(); if (!ride) return null; }
        let left = ride.t, leg = ride.legs[0], f = 1;
        for (const l of ride.legs) { leg = l; if (left <= l.min) { f = left / l.min; break; } left -= l.min; f = 1; }
        const m0 = leg === ride.legs[0] ? DWELL : 0, m1 = leg === ride.legs[ride.legs.length - 1] ? DWELL : 0;
        const g = Math.max(0, Math.min(1, (f * leg.min - m0) / (leg.min - m0 - m1)));
        s = stations[leg.a].s + (stations[leg.b].s - stations[leg.a].s) * ease(g);
        const p = place(dt);
        ride.onProgress?.(ride.t / ride.total, leg);
        if (ride.t >= ride.total) { const r = ride; ride = null; r.onArrive?.(r.to); }
        return p;
      }
      if (far) return null;
      // 쉬는 동안: 로이와 가까운 역으로 미리 와서 기다린다
      let near = 0, nd = Infinity;
      stations.forEach((q, i) => { const d = Math.hypot(pos.x / W - q.x, pos.z / W - q.z); if (d < nd) { nd = d; near = i; } });
      if (nd < 260) { const d = stations[near].s - s; if (Math.abs(d) > 0.01) { s += Math.sign(d) * Math.min(Math.abs(d), dt * 7); place(dt); } }
      if (asked !== null && Math.hypot(pos.x / W - stations[asked].x, pos.z / W - stations[asked].z) > FAR) asked = null;
      if (canAsk && asked === null && nd < NEAR && Math.abs(pos.y / W - stations[near].y) < LEVEL) { asked = near; window.openMonorail?.(near); }
      return null;
    },
    heading: () => (dir > 0 ? yaw : yaw + Math.PI),
  };
}
