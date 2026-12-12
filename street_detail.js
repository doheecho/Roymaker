// ── 거리 디테일: 캐릭터 둘레(약 110m)의 집에만 붙이는 작은 것들 ──
// 외벽 에어컨 실외기·노란 가스 배관, 옥상 물탱크·스티로폼 텃밭 상자·실외기, 집 앞 쓰레기봉투 더미·분리수거함·
// 빨간 고무 대야 화분·오토바이, 골목 입구 볼라드, 밤에 내려가는 1층 가게 셔터.
// 종류마다 크기가 정해진 InstancedMesh 하나(모두 합쳐 그리기 10번)를 두고, 캐릭터가 15m 넘게 움직였을 때만
// 다시 채운다. 모든 배치는 집 위치 해시로 정해져서 다시 와도 똑같다.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const NEAR_R = 110; // raw m — 이 안의 집만
const REBUILD_MOVE = 15; // raw m — 이만큼 움직이면 다시 채운다

// 집 종류별 치수(로컬, 크기 비율 적용 전, raw m) — bg_houses.js 원형과 tools/make_villas 빌라 GLB와 맞춘 값
// floors: 층 바닥 높이들(실외기·가스 배관 가지), roofY: 옥상 바닥, stair: 옥상 계단실 [x, z, 폭, 깊이],
// tank: 이미 물탱크가 있음, shopH: 1층 가게 높이(셔터), office: 유리 빌딩(벽 실외기 대신 옥상에)
const SPEC = {
  0: { w: 10, d: 8, floors: [0, 3, 6, 9], roofY: 12, stair: [2.4, -1.6, 3.1, 3.2] },
  1: { w: 12, d: 9, floors: [3.1, 6.1, 9.1, 12.1], roofY: 15, stair: [-2.6, -1.9, 3.3, 3.2] },
  2: { w: 11, d: 9, floors: [3.5, 6.75], roofY: 10, stair: [2.6, -2.0, 2.8, 2.8], shopH: 3.5 },
  3: { w: 9, d: 8, floors: [0, 2.7], roofY: null },
  4: { w: 10, d: 9, floors: [0, 2.93, 5.86], roofY: 8.8, stair: [-1.7, -1.2, 4.8, 4.4], tank: [2.7, -2.1] },
  5: { w: 14, d: 7, floors: [0, 3.2, 6.35], roofY: 9.5, stair: [0, -1.5, 3.1, 2.7] },
  9: { w: 12, d: 11, floors: [3.8, 7.1, 10.4, 13.7], roofY: 17, stair: [-3.4, -3.0, 3.2, 3.2], tank: [3.2, -3.2], shopH: 3.8, com: true },
  10: { w: 14, d: 12, floors: [3.8, 7.1, 10.4, 13.7, 17.0], roofY: 20.3, stair: [0, -1.0, 8.4, 1.2], shopH: 3.8, com: true },
  11: { w: 16, d: 13, floors: [3.8, 7.2, 10.6, 14.0, 17.4, 20.8], roofY: 24.2, stair: [3.5, -2.6, 4.2, 4.0], shopH: 3.8, com: true, office: true },
};
const VILLA = { w: 13, d: 9.5, pil: 3.1, fl: 2.85 };
function specOf(t) {
  if (t >= 100) {
    const form = Math.floor((t - 100) / 4) % 3; // 0 테라스 5층 · 1 5층 · 2 박공 4층
    const up = form === 1 ? 4 : 3;
    const top = VILLA.pil + up * VILLA.fl;
    const floors = [];
    for (let k = 0; k < up; k++) floors.push(VILLA.pil + k * VILLA.fl);
    if (form === 0) return { w: VILLA.w, d: VILLA.d, floors, roofY: top + 2.75 + 0.28, pipeTop: top - 0.3, roofRect: [-0.4, -0.9, VILLA.w - 1.6, VILLA.d - 2.4], stair: [-4.1, -2.2, 3.4, 3.6], villa: true };
    if (form === 1) return { w: VILLA.w, d: VILLA.d, floors, roofY: top, stair: [-4.1, -2.2, 3.4, 3.6], villa: true };
    return { w: VILLA.w, d: VILLA.d, floors, roofY: null, villa: true };
  }
  return SPEC[t] || null;
}

function hashRng(a, b, c) {
  let s = (Math.imul(a | 0, 73856093) ^ Math.imul(b | 0, 19349663) ^ Math.imul(c | 0, 83492791)) >>> 0;
  if (!s) s = 1;
  return () => {
    s ^= s << 13; s >>>= 0;
    s ^= s >>> 17;
    s ^= s << 5; s >>>= 0;
    return s / 4294967296;
  };
}

// 부품마다 정점 색(VC)을 칠해 한 덩어리로 — 인스턴스 색은 흰색(1) 부분만 물들이고 검은 부분은 그대로 남는다
function colored(geo, hex) {
  const g = geo.index ? geo.toNonIndexed() : geo;
  const c = new THREE.Color(hex);
  const n = g.attributes.position.count;
  const arr = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) { arr[i * 3] = c.r; arr[i * 3 + 1] = c.g; arr[i * 3 + 2] = c.b; }
  g.setAttribute("color", new THREE.BufferAttribute(arr, 3));
  if (g.attributes.uv) g.deleteAttribute("uv");
  return g;
}
function merged(parts) {
  const g = mergeGeometries(parts, false);
  parts.forEach((p) => p.dispose());
  g.computeBoundingSphere();
  return g;
}
const box = (w, h, d, x, y, z) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);

function makeGeos() {
  // 에어컨 실외기(앞면 = +z, 바닥 = 0): 흰 몸통 + 검은 팬 + 받침 다리
  const fan = new THREE.CylinderGeometry(0.21, 0.21, 0.02, 12).rotateX(Math.PI / 2).translate(-0.1, 0.31, 0.151);
  const ac = merged([
    colored(box(0.8, 0.6, 0.3, 0, 0.32, 0), 0xffffff),
    colored(fan, 0x2a2c2e),
    colored(box(0.06, 0.06, 0.42, -0.33, 0.01, -0.06), 0x6c6f72),
    colored(box(0.06, 0.06, 0.42, 0.33, 0.01, -0.06), 0x6c6f72),
  ]);
  // 가스 배관: 높이 1, 바닥 0의 가는 관(길이는 인스턴스 크기로)
  const pipe = colored(new THREE.CylinderGeometry(0.05, 0.05, 1, 5, 1, true).translate(0, 0.5, 0), 0xffffff);
  pipe.computeBoundingSphere();
  // 옥상 물탱크(FRP·스테인리스): 탱크(흰 = 인스턴스 색) + 회색 받침
  const tank = merged([
    colored(new THREE.CylinderGeometry(0.66, 0.66, 1.3, 10).translate(0, 0.4 + 0.65, 0), 0xffffff),
    colored(new THREE.CylinderGeometry(0.2, 0.3, 0.16, 10).translate(0, 1.78, 0), 0xffffff),
    colored(box(1.45, 0.4, 1.45, 0, 0.2, 0), 0x77797b),
  ]);
  // 스티로폼 텃밭 상자: 흰 상자 + 흙 + 푸성귀
  const planter = merged([
    colored(box(0.66, 0.34, 0.46, 0, 0.17, 0), 0xf2f2ee),
    colored(box(0.58, 0.02, 0.38, 0, 0.335, 0), 0x4a3b2c),
    colored(new THREE.IcosahedronGeometry(0.2, 0).scale(1.3, 0.55, 0.9).translate(0, 0.42, 0), 0x4f8f3a),
  ]);
  // 쓰레기봉투(종량제): 찌그러진 공, 바닥 0
  const bag = colored(new THREE.IcosahedronGeometry(0.5, 0).translate(0, 0.5, 0), 0xffffff);
  bag.computeVertexNormals();
  bag.computeBoundingSphere();
  // 분리수거함: 몸통(인스턴스 색) + 어두운 뚜껑
  const bin = merged([
    colored(box(0.56, 0.8, 0.5, 0, 0.4, 0), 0xffffff),
    colored(box(0.6, 0.07, 0.56, 0, 0.835, -0.01), 0x55585b),
  ]);
  // 빨간 고무 대야 화분: 대야 + 수북한 풀(대야 색은 정점 색, 인스턴스 색은 거의 흰색)
  const pot = merged([
    colored(new THREE.CylinderGeometry(0.42, 0.33, 0.3, 10, 1, true).translate(0, 0.15, 0), 0xb7302a),
    colored(new THREE.CylinderGeometry(0.33, 0.33, 0.02, 10).translate(0, 0.01, 0), 0x8e231f),
    colored(new THREE.IcosahedronGeometry(0.36, 0).scale(1.05, 0.8, 1.05).translate(0, 0.42, 0), 0x3f7f34),
  ]);
  // 볼라드: 회색 기둥 + 노란 반사띠
  const bollard = merged([
    colored(new THREE.CylinderGeometry(0.09, 0.1, 0.82, 8).translate(0, 0.41, 0), 0x8b8e91),
    colored(new THREE.CylinderGeometry(0.095, 0.095, 0.09, 8).translate(0, 0.66, 0), 0xf0c419),
    colored(new THREE.SphereGeometry(0.09, 8, 4, 0, Math.PI * 2, 0, Math.PI / 2).translate(0, 0.82, 0), 0x8b8e91),
  ]);
  // 오토바이(앞 = +z): 몸통(인스턴스 색)·배달통 + 검은 바퀴·안장·핸들
  const wheel = (z) => new THREE.CylinderGeometry(0.27, 0.27, 0.11, 10).rotateZ(Math.PI / 2).translate(0, 0.27, z);
  const moto = merged([
    colored(wheel(0.62), 0x1b1b1c),
    colored(wheel(-0.6), 0x1b1b1c),
    colored(box(0.36, 0.3, 1.05, 0, 0.5, 0), 0xffffff),
    colored(box(0.42, 0.62, 0.22, 0, 0.78, 0.5), 0xffffff),
    colored(box(0.3, 0.12, 0.62, 0, 0.72, -0.18), 0x202021),
    colored(box(0.66, 0.05, 0.05, 0, 1.13, 0.55), 0x202021),
    colored(box(0.05, 0.36, 0.05, 0, 0.95, 0.58), 0x2b2b2c),
    colored(box(0.5, 0.42, 0.44, 0, 0.98, -0.52), 0xf3f3f0),
  ]);
  // 가게 셔터: 앞 = +z, 바닥 0, 1×1(크기는 인스턴스로)
  const shutter = new THREE.PlaneGeometry(1, 1).translate(0, 0.5, 0);
  shutter.computeBoundingSphere();
  return { ac, pipe, tank, planter, bag, bin, pot, bollard, moto, shutter };
}

function makeShutterTexture() {
  const c = document.createElement("canvas");
  c.width = 64; c.height = 128;
  const g = c.getContext("2d");
  g.fillStyle = "#9c9fa2";
  g.fillRect(0, 0, 64, 128);
  for (let y = 0; y < 128; y += 4) {
    g.fillStyle = "#b9bcbf"; g.fillRect(0, y, 64, 2);
    g.fillStyle = "#7d8083"; g.fillRect(0, y + 3, 64, 1);
  }
  g.fillStyle = "#56595c"; g.fillRect(0, 120, 64, 8); // 아래 손잡이 띠
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

const TANK_COLORS = [0x3a78c2, 0x3a78c2, 0xd3d6d9, 0xd3d6d9, 0x3c8f5c, 0xe2c64a];
const BAG_COLORS = [0xeeeee6, 0xeeeee6, 0xe8dc9c, 0xa8c8e8, 0xd7e7c3, 0x2c2c2c];
const BIN_COLORS = [0x2f62b0, 0x2f8a4a, 0x8a8d90, 0xd8772a, 0xe0e0dc];
const MOTO_COLORS = [0xc8322b, 0xf2f2ee, 0x2d5fa8, 0xb9bcc0, 0x2b2b2d, 0xe2a21c];

export function createStreetDetail({ root, worldScale: W, getTerrainY, timeListeners = null, getHour = null }) {
  const geos = makeGeos();
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.78, metalness: 0.05 });
  const shutterMat = new THREE.MeshStandardMaterial({ map: makeShutterTexture(), roughness: 0.6, metalness: 0.35 });
  const group = new THREE.Group();
  group.name = "streetDetail";
  root.add(group);
  const CAP = { ac: 900, pipe: 1100, tank: 140, planter: 500, bag: 1100, bin: 320, pot: 600, bollard: 260, moto: 240, shutter: 160 };
  const meshes = {};
  for (const k of Object.keys(CAP)) {
    const m = new THREE.InstancedMesh(geos[k], k === "shutter" ? shutterMat : mat, CAP[k]);
    m.count = 0;
    m.frustumCulled = false; // 둘레 110m만 담으니 통째로 그린다(경계 구 계산 생략)
    m.castShadow = false;
    m.receiveShadow = true;
    m.matrixAutoUpdate = false;
    if (k !== "shutter") m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(CAP[k] * 3), 3);
    group.add(m);
    meshes[k] = m;
  }
  const tm = new THREE.Matrix4(), tq = new THREE.Quaternion(), tv = new THREE.Vector3(), ts = new THREE.Vector3(), te = new THREE.Euler(), tc = new THREE.Color();
  const n = {};
  const put = (k, x, y, z, yaw, sx, sy, sz, hex = 0xffffff, pitch = 0) => {
    const m = meshes[k];
    if (n[k] >= CAP[k]) return;
    te.set(pitch, yaw, 0, "YXZ");
    tq.setFromEuler(te);
    tm.compose(tv.set(x * W, y, z * W), tq, ts.set(sx * W, sy * W, sz * W));
    m.setMatrixAt(n[k], tm);
    if (m.instanceColor) m.setColorAt(n[k], tc.setHex(hex));
    n[k]++;
  };
  const shops = []; // 셔터 후보 { x, y, z, yaw, w, h, open, close }
  let hour = getHour ? getHour() : 13;
  let lastX = Infinity, lastZ = Infinity, built = 0, lastMs = 0;

  function addHouse(h) {
    const S = specOf(h.t);
    if (!S) return;
    const r = hashRng(Math.round(h.x * 4), Math.round(h.z * 4), 9001);
    const c = Math.cos(h.rot), s = Math.sin(h.rot);
    const hw = S.w * 0.5 * h.sx, hd = S.d * 0.5 * h.sz;
    const toW = (lx, lz) => [h.x + lx * c + lz * s, h.z - lx * s + lz * c];
    const yB = h.wy; // 집 바닥(월드 높이)
    const yAt = (ly) => yB + ly * h.sy * W;
    const ground = (x, z) => getTerrainY(x * W, z * W);
    // 1) 외벽 에어컨 실외기(옆벽, 층마다) — 유리 빌딩은 옥상에
    if (!S.office) {
      for (let fi = 0; fi < S.floors.length; fi++) {
        const per = S.com ? (r() < 0.6 ? 2 : 1) : r() < 0.72 ? 1 : 0;
        for (let q = 0; q < per; q++) {
          const side = r() < 0.5 ? 1 : -1;
          const lz = (r() - 0.5) * (hd * 2 - 1.8);
          const onGround = S.floors[fi] === 0;
          const [x, z] = toW(side * (hw + (onGround ? 0.25 : 0.2)), lz);
          const y = onGround ? ground(x, z) : yAt(S.floors[fi] + 0.25 + r() * 0.5);
          put("ac", x, y, z, h.rot + side * Math.PI * 0.5, 1, 1, 1, 0xf4f4f1);
        }
      }
    }
    // 2) 노란 가스 배관: 옆벽 모서리로 올라가는 관 + 층마다 집 안으로 드는 가지
    if (r() < 0.85) {
      const side = r() < 0.5 ? 1 : -1;
      const fz = r() < 0.5 ? 1 : -1;
      const lz = fz * (hd - 0.45);
      const top = S.pipeTop ?? (S.roofY != null ? S.roofY - 0.4 : S.floors[S.floors.length - 1] + 2.2);
      const [x, z] = toW(side * (hw + 0.08), lz);
      put("pipe", x, yB + 0.15 * W, z, 0, 1, top * h.sy - 0.15, 1, 0xe7b416);
      for (const f of S.floors) {
        if (f === 0 && S.shopH) continue;
        const len = 0.9 + r() * 1.4;
        const [bx, bz] = toW(side * (hw + 0.08), lz);
        put("pipe", bx, yAt(f + 1.9), bz, h.rot + (fz > 0 ? Math.PI : 0), 1, len, 1, 0xe7b416, Math.PI / 2);
      }
    }
    // 3) 옥상: 물탱크·텃밭 상자·실외기
    if (S.roofY != null) {
      const rr = S.roofRect || [0, 0, S.w - 2.0, S.d - 2.0];
      const free = (lx, lz, m) => {
        if (S.stair) {
          const [sx, sz, sw, sd] = S.stair;
          if (Math.abs(lx - sx) < sw * 0.5 + m && Math.abs(lz - sz) < sd * 0.5 + m) return false;
        }
        if (S.tank && Math.hypot(lx - S.tank[0], lz - S.tank[1]) < 1.2 + m) return false;
        return true;
      };
      const pick = (m) => {
        for (let k = 0; k < 6; k++) {
          const lx = rr[0] + (r() - 0.5) * (rr[2] - 2 * m), lz = rr[1] + (r() - 0.5) * (rr[3] - 2 * m);
          if (free(lx, lz, m)) return [lx, lz];
        }
        return null;
      };
      const yR = yAt(S.roofY);
      if (!S.tank && r() < (S.villa ? 0.4 : 0.5)) {
        const p = pick(0.9);
        if (p) { const [x, z] = toW(p[0] * h.sx, p[1] * h.sz); put("tank", x, yR, z, r() * 6.28, 1, 0.85 + r() * 0.35, 1, TANK_COLORS[Math.floor(r() * TANK_COLORS.length)]); }
      }
      if (!S.com && r() < 0.5) {
        const p = pick(0.6);
        if (p) {
          const k = 2 + Math.floor(r() * 5);
          for (let i = 0; i < k; i++) {
            const lx = p[0] + (i % 3) * 0.72 - 0.72, lz = p[1] + Math.floor(i / 3) * 0.55;
            if (!free(lx, lz, 0.3)) continue;
            const [x, z] = toW(lx * h.sx, lz * h.sz);
            put("planter", x, yR, z, h.rot + (r() - 0.5) * 0.2, 1, 1, 1, 0xffffff);
          }
          if (r() < 0.5) { const [x, z] = toW((p[0] - 1.3) * h.sx, (p[1] + 0.9) * h.sz); put("pot", x, yR, z, r() * 6.28, 1, 1, 1, 0xffffff); }
        }
      }
      const nAc = S.office ? 4 + Math.floor(r() * 5) : S.com ? 1 + Math.floor(r() * 3) : 0;
      for (let i = 0; i < nAc; i++) {
        const p = pick(0.6);
        if (!p) continue;
        const [x, z] = toW(p[0] * h.sx, p[1] * h.sz);
        put("ac", x, yR, z, h.rot + (r() < 0.5 ? 0 : Math.PI), 1.3, 1.3, 1.3, 0xeeeeea);
      }
    }
    // 4) 집 앞(로컬 +z, 길·골목 쪽): 쓰레기봉투 더미·분리수거함·화분·오토바이
    const front = (lx, out) => toW(lx, hd + out);
    if (r() < (S.com ? 0.55 : 0.42)) {
      const cx = (r() < 0.5 ? -1 : 1) * (hw - 0.7);
      const k = 2 + Math.floor(r() * 5);
      for (let i = 0; i < k; i++) {
        const [x, z] = front(cx + (r() - 0.5) * 1.1, 0.55 + r() * 0.6);
        const sc = 0.42 + r() * 0.2;
        const up = i >= 4 ? 0.32 : 0;
        put("bag", x, ground(x, z) + up * W, z, r() * 6.28, sc * (1 + r() * 0.3), sc * (0.9 + r() * 0.3), sc, BAG_COLORS[Math.floor(r() * BAG_COLORS.length)]);
      }
    }
    if (r() < (S.villa ? 0.45 : 0.2)) {
      // 빌라는 필로티 주차장 앞 기둥 줄 안쪽, 다른 집은 대문 옆
      const cx = (r() < 0.5 ? -1 : 1) * (hw - 1.2);
      const out = S.villa ? -0.9 : 0.45;
      const k = 2 + Math.floor(r() * 3);
      for (let i = 0; i < k; i++) {
        const [x, z] = front(cx + (i - (k - 1) / 2) * 0.62 * (cx > 0 ? -1 : 1), out);
        put("bin", x, S.villa ? yB : ground(x, z), z, h.rot + Math.PI + (r() - 0.5) * 0.15, 1, 1, 1, BIN_COLORS[Math.floor(r() * BIN_COLORS.length)]);
      }
    }
    if (r() < (S.com ? 0.2 : 0.4)) {
      const k = 1 + Math.floor(r() * 4);
      const x0 = (r() - 0.5) * (hw * 2 - 2.5);
      for (let i = 0; i < k; i++) {
        const [x, z] = front(x0 + i * 0.9, 0.38);
        put("pot", x, ground(x, z), z, r() * 6.28, 0.9 + r() * 0.3, 0.9 + r() * 0.3, 0.9 + r() * 0.3, 0xffffff);
      }
    }
    const nMoto = S.shopH ? (r() < 0.7 ? 1 + Math.floor(r() * 3) : 0) : r() < 0.12 ? 1 : 0;
    for (let i = 0; i < nMoto; i++) {
      const [x, z] = front((r() - 0.5) * (hw * 2 - 2), S.shopH ? 1.5 + r() * 0.5 : 0.9);
      put("moto", x, ground(x, z), z, h.rot + (r() < 0.75 ? 0 : Math.PI) + (r() - 0.5) * 0.3, 1, 1, 1, MOTO_COLORS[Math.floor(r() * MOTO_COLORS.length)]);
    }
    // 5) 1층 가게 셔터 후보(밤에 닫는 가게만 내려간다 — 24시간 가게도 있다)
    if (S.shopH) {
      const [x, z] = toW(0, hd + 0.03);
      const close = [21, 22, 22, 23, 23, 24, 25][Math.floor(r() * 7)];
      shops.push({ x, y: yB, z, yaw: h.rot, w: (S.w - 0.9) * h.sx, h: Math.min(2.6, S.shopH * 0.68) * h.sy, open: 8 + Math.floor(r() * 3), close });
    }
  }
  function isClosed(sp, hh) {
    if (sp.close >= 25) return false; // 24시간
    return hh >= sp.close || hh < sp.open;
  }
  function fillShutters() {
    const m = meshes.shutter;
    let k = 0;
    for (const sp of shops) {
      if (!isClosed(sp, hour) || k >= CAP.shutter) continue;
      te.set(0, sp.yaw, 0, "YXZ");
      tq.setFromEuler(te);
      tm.compose(tv.set(sp.x * W, sp.y, sp.z * W), tq, ts.set(sp.w * W, sp.h * W, W));
      m.setMatrixAt(k++, tm);
    }
    m.count = k;
    m.instanceMatrix.needsUpdate = true;
  }
  function rebuild(px, pz, houses, mouths) {
    for (const k of Object.keys(CAP)) n[k] = 0;
    shops.length = 0;
    const R2 = NEAR_R * NEAR_R;
    for (const h of houses) {
      const dx = h.x - px, dz = h.z - pz;
      if (dx * dx + dz * dz > R2) continue;
      addHouse(h);
    }
    // 골목 입구 볼라드(큰길 보도 쪽, 입구 양옆)
    for (const a of mouths) {
      const dx = a.x - px, dz = a.z - pz;
      if (dx * dx + dz * dz > R2) continue;
      const lx = -a.uz, lz = a.ux;
      for (const sg of [-1, 1]) {
        for (const extra of a.three ? [0, 0.9] : [0]) {
          const off = a.w * 0.5 + 0.45 + extra;
          const x = a.x - a.ux * 0.9 + lx * off * sg, z = a.z - a.uz * 0.9 + lz * off * sg;
          put("bollard", x, getTerrainY(x * W, z * W), z, 0, 1, 1, 1, 0xffffff);
        }
      }
    }
    for (const k of Object.keys(CAP)) {
      if (k === "shutter") continue;
      const m = meshes[k];
      m.count = n[k];
      m.instanceMatrix.needsUpdate = true;
      if (m.instanceColor) m.instanceColor.needsUpdate = true;
    }
    fillShutters();
    built++;
  }
  if (Array.isArray(timeListeners)) {
    timeListeners.push((h) => {
      const hh = Math.floor(h);
      if (hh === Math.floor(hour)) { hour = h; return; }
      hour = h;
      fillShutters();
    });
  }
  return {
    group,
    // 캐릭터가 많이 움직였거나 주변 칸이 바뀌었으면(force) 다시 채운다. getNear()는 그때만 부른다
    update(px, pz, force, getNear) {
      if (!force && Math.hypot(px - lastX, pz - lastZ) < REBUILD_MOVE) return false;
      lastX = px; lastZ = pz;
      const t0 = performance.now();
      const { houses, mouths } = getNear(NEAR_R + 20);
      rebuild(px, pz, houses, mouths);
      lastMs = performance.now() - t0;
      return true;
    },
    stats() {
      const out = { rebuilds: built, ms: +lastMs.toFixed(1) };
      for (const k of Object.keys(CAP)) out[k] = meshes[k].count;
      return out;
    },
    setVisible(v) { group.visible = v; },
  };
}
