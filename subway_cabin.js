// ── 🚇 지하철 객실 안 모형 (subway_cabin.js) ── subway_scene.js가 쓴다. 단위 1 = 1m, 그림 파일 없이 코드로 만든다
// 좌표: 바닥 y=0, z = 열차 앞쪽(+), x = 진행 방향 왼쪽(+) = 승강장 쪽 문이 열리는 쪽
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { canvasTex } from "./subway_world.js?v=20270317a";
import * as SG from "./metro_signs.js?v=20270317a";

export const CABIN = { HW: 1.4, H: 2.26, DOOR: 0.65, SEAT_X: 1.16, AISLE: 0.6 };
const FONT = '"SeoulNamsan","Pretendard","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';

// 조명을 따로 켜지 않고(장면 셰이더를 다시 만들지 않게) 면 방향·높이에 따른 밝기를 꼭짓점 색에 구워 둔다
function shade(geo, color, k = 1) {
  const g = geo.index ? geo.toNonIndexed() : geo, p = g.attributes.position, n = g.attributes.normal, c = new Float32Array(p.count * 3), C = new THREE.Color(color);
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i), nx = Math.abs(n.getX(i)), ny = n.getY(i), nz = Math.abs(n.getZ(i));
    let v = ny > 0 ? 0.62 * nx + 0.94 * ny + 0.7 * nz : 0.74 * nx + 0.42 * -ny + 0.7 * nz;
    v *= 0.62 + 0.38 * Math.min(1, Math.max(0, y) / 1.1 + 0.25); v *= k;
    c[i * 3] = C.r * v; c[i * 3 + 1] = C.g * v; c[i * 3 + 2] = C.b * v;
  }
  g.setAttribute("color", new THREE.BufferAttribute(c, 3));
  return g;
}

export function buildCabin({ doors, half }) {
  half = Number.isFinite(half) && half > 2 ? half : 9.8;
  const { HW, H, DOOR } = CABIN, group = new THREE.Group(); group.name = "객실";
  const bags = {}, put = (k, g, color, s) => (bags[k] ||= []).push(shade(g, color, s));
  const box = (k, x, y, z, w, h, d, color, s) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); put(k, g, color, s); };
  const rbox = (k, x, y, z, w, h, d, r, color, rot = 0) => { const g = new RoundedBoxGeometry(w, h, d, 2, r); if (rot) g.rotateZ(rot); g.translate(x, y, z); put(k, g, color); };
  const tube = (k, a, b, r, color) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), l = A.distanceTo(B), g = new THREE.CylinderGeometry(r, r, l, 8, 1, true); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize())); g.translate(...A.add(B).multiplyScalar(0.5).toArray()); put(k, g, color); };
  const plane = (mat, x, y, z, w, h, ry, rz = 0, parent = group) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x, y, z); m.rotation.set(0, ry, 0); if (rz) m.rotateX(rz); parent.add(m); return m; };
  const zs = [...(doors || [])].filter((z) => Number.isFinite(z) && Math.abs(z) < half - DOOR - 0.1).sort((a, b) => a - b);
  const edges = [-half, ...zs.flatMap((z) => [z - DOOR, z + DOOR]), half];
  const bays = []; for (let i = 0; i < edges.length; i += 2) if (edges[i + 1] - edges[i] > 0.2) bays.push([edges[i], edges[i + 1]]);

  // 바닥
  const floorT = canvasTex(512, 512, (g, w, h) => {
    g.fillStyle = "#8f959a"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 9000; i++) { const v = Math.random(); g.fillStyle = v < 0.45 ? "rgba(255,255,255,.16)" : v < 0.9 ? "rgba(30,36,44,.16)" : "rgba(80,110,150,.22)"; g.fillRect(Math.random() * w, Math.random() * h, 1 + Math.random() * 3, 1 + Math.random() * 3); }
    const e = g.createLinearGradient(0, 0, w, 0); e.addColorStop(0, "rgba(20,24,30,.55)"); e.addColorStop(0.28, "rgba(20,24,30,0)"); e.addColorStop(0.42, "rgba(255,255,255,.13)"); e.addColorStop(0.58, "rgba(255,255,255,.13)"); e.addColorStop(0.72, "rgba(20,24,30,0)"); e.addColorStop(1, "rgba(20,24,30,.55)"); g.fillStyle = e; g.fillRect(0, 0, w, h);
  }, { repeat: true });
  floorT.repeat.set(1, half * 0.7);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(HW * 2 + 0.1, half * 2), new THREE.MeshBasicMaterial({ map: floorT, color: 0xb4b8bb })); fl.rotation.x = -Math.PI / 2; group.add(fl);
  zs.forEach((z) => [-1, 1].forEach((s) => { box("solid", s * 1.24, 0.004, z, 0.26, 0.008, 1.3, 0xd9b233); for (let k = -5; k <= 5; k++) box("solid", s * 1.24, 0.011, z + k * 0.115, 0.2, 0.006, 0.05, 0xf0cf57); box("steel", s * 1.41, 0.006, z, 0.08, 0.016, 1.3, 0xb8bec4); }));

  // 벽·창
  const WALL = 0xc6cacb, WALL2 = 0xa9b0b4, Y0 = 0.9, Y1 = 1.78;
  const glass = new THREE.MeshStandardMaterial({ color: 0x9fb6bf, transparent: true, opacity: 0.13, roughness: 0.05, metalness: 0.3, depthWrite: false, side: THREE.DoubleSide, envMapIntensity: 1.4 });
  const ads = adTextures();
  let adI = 0;
  // 실제 객실에 붙어 있는 안내 딱지
  const tag = (w, h, f) => new THREE.MeshBasicMaterial({ map: canvasTex(w, h, f), transparent: true });
  const pinkT = tag(512, 220, (g, w, h) => { g.fillStyle = "#f0568f"; SG.rr(g, 0, 0, w, h, 26); g.fill(); g.fillStyle = "#fff"; g.beginPath(); g.arc(80, 74, 24, 0, 7); g.fill(); g.beginPath(); g.ellipse(84, 146, 34, 46, 0, 0, 7); g.fill(); g.fillStyle = "#f0568f"; g.beginPath(); g.arc(98, 146, 13, 0, 7); g.fill(); SG.ko(g, "임산부 배려석", 148, 84, 54, { color: "#fff", bold: 0.9 }); SG.ko(g, "내일의 주인공을 맞이하는 자리", 148, 148, 24, { color: "#fff", bold: 0.3, max: 340 }); });
  const careT = tag(640, 200, (g, w, h) => { g.fillStyle = "#ffd33c"; SG.rr(g, 0, 0, w, h, 20); g.fill(); SG.ko(g, "교통약자석", w / 2, 78, 70, { align: "center", bold: 1 }); SG.ko(g, "어르신 · 장애인 · 임산부 · 어린이 동반", w / 2, 146, 28, { align: "center", bold: 0.3, max: w - 40 }); });
  const doorT = tag(256, 256, (g, w) => { g.fillStyle = "#fff"; g.beginPath(); g.arc(w / 2, 88, 80, 0, 7); g.fill(); g.strokeStyle = "#e0332b"; g.lineWidth = 15; g.beginPath(); g.arc(w / 2, 88, 72, 0, 7); g.stroke(); g.fillStyle = "#22272b"; g.beginPath(); g.arc(112, 52, 13, 0, 7); g.fill(); g.fillRect(100, 68, 24, 62); g.fillRect(124, 76, 36, 12); g.fillRect(166, 34, 8, 104); g.beginPath(); g.moveTo(78, 36); g.lineTo(178, 140); g.stroke(); g.fillStyle = "#e0332b"; SG.rr(g, 22, 182, 212, 60, 12); g.fill(); SG.ko(g, "기대지 마세요", w / 2, 213, 32, { align: "center", color: "#fff", bold: 0.7 }); });
  const callT = tag(256, 320, (g, w, h) => { g.fillStyle = "#f6c52c"; g.fillRect(0, 0, w, h); SG.ko(g, "비상통화장치", w / 2, 38, 36, { align: "center", bold: 1 }); SG.en(g, "Emergency Intercom", w / 2, 76, 21, { align: "center" }); g.fillStyle = "#22272b"; g.fillRect(40, 104, w - 80, 76); g.fillStyle = "#565f66"; for (let i = 0; i < 6; i++) g.fillRect(52, 114 + i * 10, w - 104, 4); g.fillStyle = "#d92a22"; g.beginPath(); g.arc(w / 2, 232, 34, 0, 7); g.fill(); SG.ko(g, "누르고 말하기", w / 2, 292, 25, { align: "center", bold: 0.5 }); });
  for (const [a, b] of bays) for (const s of [-1, 1]) {
    const m = (a + b) / 2, L = b - a, x = s * (HW + 0.03);
    box("solid", x, Y0 / 2, m, 0.06, Y0, L, WALL2); box("solid", x, (Y1 + 2.02) / 2, m, 0.06, 2.02 - Y1, L, WALL);
    const pad = 0.16, wl = Math.max(0.2, L - pad * 2);
    for (const z of [a + pad / 2, b - pad / 2]) box("solid", x, (Y0 + Y1) / 2, z, 0.06, Y1 - Y0, pad, WALL);
    if (wl > 2) box("solid", x, (Y0 + Y1) / 2, m, 0.06, Y1 - Y0, 0.07, WALL);
    for (const y of [Y0, Y1]) box("steel", s * (HW - 0.005), y, m, 0.03, 0.035, wl + 0.05, 0x9aa3a9);
    for (const z of [m - wl / 2, m + wl / 2]) box("steel", s * (HW - 0.005), (Y0 + Y1) / 2, z, 0.03, Y1 - Y0, 0.035, 0x9aa3a9);
    plane(glass, s * (HW + 0.02), (Y0 + Y1) / 2, m, wl, Y1 - Y0, -s * Math.PI / 2);
    // 의자 (2량 경전철 등 칸 길이가 짧은 열차에서도 문틀을 침범하지 않도록 폭에 맞춰 좌석 수 계산)
    const full = L > 2.6, maxFit = Math.max(1, Math.floor((L - 0.2) / 0.46)), n = full ? Math.min(7, maxFit) : Math.max(1, Math.min(maxFit, Math.floor((L - 0.35) / 0.46) || 1));
    const base = full ? m : a < 0 && a === -half ? a + 0.22 + n * 0.23 : m > 0 ? b - 0.22 - n * 0.23 : a + 0.22 + n * 0.23;
    const special = !full, w = 0.46;
    for (let i = 0; i < n; i++) {
      const z = base + (i - (n - 1) / 2) * w, pink = full && i === n - 1 && s > 0, col = pink ? 0xf07fa8 : special ? 0xe0703a : i % 2 ? 0x2f6f9e : 0x37799f;
      rbox("seat", s * 1.15, 0.41, z, 0.46, 0.09, w - 0.02, 0.035, col); rbox("seat", s * 1.345, 0.72, z, 0.075, 0.52, w - 0.02, 0.03, col, -s * 0.1);
      if (pink) { plane(pinkT, s * (HW - 0.012), 1.04, z, 0.36, 0.155, -s * Math.PI / 2); const q = plane(pinkT, s * 0.74, 0.012, z, 0.4, 0.17, 0); q.rotation.set(-Math.PI / 2, 0, -s * Math.PI / 2); }
    }
    box("solid", s * 1.24, 0.2, base, 0.3, 0.32, n * w, 0x6b747b); box("steel", s * 1.085, 0.2, base, 0.012, 0.2, Math.max(0.1, n * w - 0.1), 0x3d454b);
    for (const e of [-1, 1]) { // 의자 끝 칸막이와 봉
      const z = base + e * (n * w) / 2 + e * 0.02; if (Math.abs(z) > half - 0.1) continue;
      const pg = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.95, 0.018), glass); pg.position.set(s * 1.17, 0.94, z); group.add(pg);
      tube("steel", [s * 0.94, 0.3, z], [s * 0.94, 2.1, z], 0.017, 0xd6dade); tube("steel", [s * 0.94, 1.42, z], [s * 1.39, 1.42, z], 0.012, 0xd6dade); tube("steel", [s * 0.94, 0.46, z], [s * 1.39, 0.46, z], 0.012, 0xd6dade);
    }
    // 선반
    const rl = n * w; for (const [rx, ry] of [[1.36, 1.86], [1.24, 1.865], [1.12, 1.87], [1.02, 1.89]]) tube("steel", [s * rx, ry, base - rl / 2], [s * rx, ry, base + rl / 2], 0.011, 0xc9ced2);
    for (let i = 0; i <= 3; i++) tube("steel", [s * 1.39, 1.84, base - rl / 2 + (rl * i) / 3], [s * 1.02, 1.89, base - rl / 2 + (rl * i) / 3], 0.013, 0xc9ced2);
    if (special && L > 1.2) plane(careT, s * (HW - 0.012), 1.0, base, 0.5, 0.156, -s * Math.PI / 2);
    // 광고(천장 옆 비스듬한 판)
    for (let i = 0; i < (full ? 3 : 1); i++) { const q = plane(ads[adI++ % ads.length], s * 1.1, 2.115, m + (full ? (i - 1) * 1.12 : 0), 0.98, 0.3, -s * Math.PI / 2, 0.72); q.name = "광고"; }
  }
  // 천장
  box("solid", 0, H + 0.02, 0, 1.5, 0.04, half * 2, 0xd9dcdb, 1.5);
  for (const s of [-1, 1]) { const g = new THREE.BoxGeometry(0.72, 0.04, half * 2); g.rotateZ(-s * 0.4); g.translate(s * 1.08, 2.13, 0); put("solid", g, 0xcfd3d3, 1.32); }
  const lampM = new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }), lampG = [];
  for (const s of [-1, 1]) for (let z = -half + 1.1; z < half - 0.6; z += 1.62) { const g = new THREE.BoxGeometry(0.15, 0.03, 1.5); g.translate(s * 0.6, H - 0.012, z); lampG.push(g); }
  if (lampG.length) group.add(new THREE.Mesh(mergeGeometries(lampG), lampM));
  const grille = canvasTex(64, 256, (g) => { g.fillStyle = "#d8dcdd"; g.fillRect(0, 0, 64, 256); g.fillStyle = "#6c757b"; for (let y = 6; y < 256; y += 12) g.fillRect(4, y, 56, 5); }, { repeat: true }); grille.repeat.set(1, half * 1.2);
  const gr = new THREE.Mesh(new THREE.PlaneGeometry(0.44, Math.max(0.5, half * 2 - 1)), new THREE.MeshBasicMaterial({ map: grille, color: 0xdfe3e4 })); gr.rotation.x = Math.PI / 2; gr.position.y = H - 0.005; group.add(gr);

  // 손잡이
  const strapN = [], railX = 0.6;
  for (const s of [-1, 1]) {
    tube("steel", [s * railX, 1.98, -half + 0.5], [s * railX, 1.98, half - 0.5], 0.016, 0xd9dde0);
    for (let z = -half + 0.7; z < half - 0.5; z += 1.62) tube("steel", [s * railX, 1.98, z], [s * railX, H, z], 0.013, 0xd9dde0);
    for (const [a, b] of bays) for (let z = a + 0.22; z < b - 0.15; z += 0.34) strapN.push([s * railX, z]);
  }
  const strapG = mergeGeometries([shade(new THREE.BoxGeometry(0.03, 0.2, 0.008).translate(0, -0.1, 0), 0xe7e9ea), shade(new THREE.BoxGeometry(0.036, 0.05, 0.03).translate(0, -0.02, 0), 0x6d767c)]);
  const ringG = shade(new THREE.TorusGeometry(0.058, 0.0105, 7, 18).rotateY(Math.PI / 2).translate(0, -0.255, 0), 0xffffff), vc = new THREE.MeshBasicMaterial({ vertexColors: true });
  const straps = [strapG, ringG].map((g) => { const m = new THREE.InstancedMesh(g, vc, Math.max(1, strapN.length)); m.count = strapN.length; m.frustumCulled = false; group.add(m); return m; });

  // 문
  const leafs = [];
  for (const s of [-1, 1]) for (const z of zs) {
    box("solid", s * (HW - 0.03), 2.0, z, 0.16, 0.2, 1.42, 0xb9bfc2); box("steel", s * (HW + 0.02), 1.895, z, 0.06, 0.02, 1.3, 0x7e888e);
    for (const e of [-1, 1]) {
      const L = new THREE.Group(), g = [];
      const P = (y, h, zz, d) => g.push(shade(new THREE.BoxGeometry(0.035, h, d).translate(0, y, zz), 0xa4acb1));
      P(0.42, 0.84, 0, 0.64); P(1.81, 0.16, 0, 0.64); P(1.29, 0.9, -0.265, 0.11); P(1.29, 0.9, 0.265, 0.11);
      L.add(new THREE.Mesh(mergeGeometries(g), vc)); const gl = new THREE.Mesh(new THREE.PlaneGeometry(0.44, 0.9), glass); gl.rotation.y = -s * Math.PI / 2; gl.position.y = 1.29; L.add(gl); const st = new THREE.Mesh(new THREE.PlaneGeometry(0.19, 0.19), doorT); st.rotation.y = -s * Math.PI / 2; st.position.set(-s * 0.02, 1.12, 0); L.add(st);
      const rub = new THREE.Mesh(new THREE.BoxGeometry(0.04, 1.88, 0.018), new THREE.MeshBasicMaterial({ color: 0x23282c })); rub.position.set(0, 0.95, -e * 0.318); L.add(rub);
      L.position.set(s * (HW + 0.045), 0, z + e * 0.325); group.add(L);
      if (s > 0) leafs.push([L, z + e * 0.325, e]);
    }
  }
  // 문 위 안내 화면(실시간)
  const lc = document.createElement("canvas"); lc.width = 768; lc.height = 224; const lcdT = new THREE.CanvasTexture(lc); lcdT.colorSpace = THREE.SRGBColorSpace; lcdT.anisotropy = 8;
  const lcdM = new THREE.MeshBasicMaterial({ map: lcdT, toneMapped: false });
  for (const s of [-1, 1]) for (const z of zs) { box("solid", s * (HW - 0.125), 1.93, z, 0.03, 0.215, 0.72, 0x15191d); plane(lcdM, s * (HW - 0.142), 1.93, z, 0.685, 0.1998, -s * Math.PI / 2); }

  // 끝 벽과 옆 칸으로 가는 문
  const endT = canvasTex(256, 512, (g, w, h) => { const e = g.createLinearGradient(0, 0, 0, h); e.addColorStop(0, "#aeb7bc"); e.addColorStop(0.5, "#7f898f"); e.addColorStop(1, "#444b50"); g.fillStyle = e; g.fillRect(0, 0, w, h); g.fillStyle = "rgba(255,255,255,.55)"; g.fillRect(70, 0, 22, h * 0.36); g.fillRect(w - 92, 0, 22, h * 0.36); g.fillStyle = "rgba(47,111,158,.8)"; g.fillRect(0, h * 0.62, 50, h * 0.2); g.fillRect(w - 50, h * 0.62, 50, h * 0.2); g.fillStyle = "rgba(20,26,32,.35)"; g.fillRect(w * 0.36, h * 0.3, w * 0.28, h * 0.45); });
  for (const e of [-1, 1]) {
    const z = e * half; for (const s of [-1, 1]) box("solid", s * 0.93, 1.13, z, 0.98, 2.26, 0.05, WALL); box("solid", 0, 2.12, z, 0.9, 0.3, 0.05, WALL);
    const d = new THREE.Mesh(new THREE.PlaneGeometry(0.84, 1.94), new THREE.MeshBasicMaterial({ map: endT })); d.position.set(0, 0.98, z + e * 0.02); d.rotation.y = e > 0 ? Math.PI : 0; group.add(d);
    for (const s of [-1, 1]) box("steel", s * 0.43, 0.98, z - e * 0.01, 0.05, 1.96, 0.05, 0xb9c0c5); box("steel", 0, 1.96, z - e * 0.01, 0.9, 0.05, 0.05, 0xb9c0c5); box("steel", 0.3, 1.0, z - e * 0.02, 0.03, 0.28, 0.03, 0xdfe3e6);
    box("solid", -0.95, 0.62, z - e * 0.09, 0.26, 0.6, 0.14, 0xc8262c); box("solid", -0.95, 0.72, z - e * 0.165, 0.14, 0.24, 0.01, 0xffffff);
    box("solid", 0.95, 1.4, z - e * 0.05, 0.22, 0.32, 0.06, 0xf2c230); { const q = new THREE.Mesh(new THREE.PlaneGeometry(0.21, 0.28), callT); q.position.set(0.95, 1.4, z - e * 0.083); q.rotation.y = e > 0 ? Math.PI : 0; group.add(q); }
  }

  // 재질별로 합치기
  const mats = { solid: vc, seat: vc, steel: new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.75, roughness: 0.28, envMapIntensity: 1.5, emissive: 0x6d7478, emissiveIntensity: 0.3 }) };
  Object.entries(bags).forEach(([k, l]) => { if (!l.length) return; l.forEach((g) => { g.deleteAttribute("uv"); }); const m = new THREE.Mesh(mergeGeometries(l), mats[k]); m.name = `객실_${k}`; m.frustumCulled = false; group.add(m); });

  // 서거나 앉는 자리: 앉는 자리 [x, z, 몸 방향], 서는 자리
  const seats = [], full = bays.filter(([a, b]) => b - a > 2.6), seatBays = full.length ? full : bays.filter(([a, b]) => b - a > 1.2);
  seatBays.forEach(([a, b], bi) => [-1, 1].forEach((s) => { const m = (a + b) / 2, maxFit = Math.max(1, Math.floor((b - a - 0.2) / 0.46)), halfFit = (maxFit - 1) / 2; for (const i of [[0, 2, 5], [1, 4], [0, 3, 4], [2, 5, 1]][(bi * 2 + (s > 0 ? 1 : 0)) % 4]) { if (i >= maxFit) continue; seats.push([s * 1.1, m + (i - halfFit) * 0.46, -s * Math.PI / 2]); } }));
  const stands = seatBays.flatMap(([a, b], i) => [[(i % 2 ? 1 : -1) * 0.72, (a + b) / 2 + Math.min(0.6, (b - a) * 0.2), (i % 2 ? 1 : -1) * Math.PI / 2]]);

  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), O = new THREE.Vector3(1, 1, 1);
  let key = "";
  return {
    group, seats, stands, half, doors: zs,
    setOpen(v) { for (const [L, z, e] of leafs) L.position.z = z + e * 0.61 * v; },
    // 손잡이가 흔들린다: lean[0] = 출발·제동 때 앞뒤로 쏠리는 각도, lean[1] = 굽이에서 옆으로 쏠리는 각도
    update(t, sway, lean = [0, 0]) { strapN.forEach(([x, z], i) => { E.set(lean[0] * (0.9 + 0.2 * Math.sin(i * 1.3)) + Math.sin(t * 2.3 + z) * 0.05 * sway, 0, lean[1] * (0.9 + 0.2 * Math.sin(i * 2.1)) + Math.sin(t * 1.7 + z * 0.4 + x) * 0.07 * sway); M.compose(V.set(x, 1.975, z), Q.setFromEuler(E), O); straps[0].setMatrixAt(i, M); straps[1].setMatrixAt(i, M); }); straps.forEach((m) => { m.instanceMatrix.needsUpdate = true; }); },
    setLcd({ color, label, now, num, toward, list }) {
      const k = [color, label, now, toward, list.map((q) => q?.name).join()].join("|"); if (k === key) return; key = k;
      const g = lc.getContext("2d"), fit = (s, x, y, w, size, weight = 800) => { let f = size; do { g.font = `${weight} ${f}px ${FONT}`; f -= 2; } while (g.measureText(s).width > w && f > 12); g.fillText(s, x, y); };
      g.fillStyle = "#0d1014"; g.fillRect(0, 0, 768, 224); g.fillStyle = color; g.fillRect(0, 0, 768, 10);
      g.textBaseline = "middle"; g.textAlign = "left"; g.fillStyle = "#ffd95a"; fit(label, 24, 44, 120, 30); g.fillStyle = "#aeb8c2"; g.textAlign = "right"; fit(toward, 744, 44, 330, 24, 700);
      g.textAlign = "center"; g.fillStyle = "#fff"; fit(now, 384, 82, 520, 66, 900); void num;
      g.fillStyle = color; g.fillRect(70, 146, 628, 14);
      list.forEach((q, i) => { if (!q) return; const x = 96 + i * 192; g.beginPath(); g.arc(x, 153, 14, 0, 7); g.fillStyle = i === 1 ? "#ffe14a" : "#fff"; g.fill(); g.lineWidth = 5; g.strokeStyle = color; g.stroke(); g.fillStyle = i === 1 ? "#ffe14a" : i ? "#fff" : "#8b959e"; fit(q.name, x, 196, 180, 28, 700); });
      lcdT.needsUpdate = true;
    },
  };
}
// 지어낸 광고
function adTextures() {
  const A = [["로이네 빵집", "아침 7시, 갓 구운 소금빵", "#f4c56a", "#5a3210"], ["별빛 천문대", "토요일 밤, 토성 고리 보는 날", "#1d2b56", "#ffe9a8"], ["초록 자전거", "한강까지 30분 · 반나절 대여", "#3f9a63", "#ffffff"], ["동네 도서관", "이번 달 새로 온 그림책 120권", "#f2efe6", "#30455c"], ["말랑 수영장", "여름 특강 · 물이 무섭지 않아요", "#46b4d8", "#ffffff"], ["안전한 지하철", "문이 닫힐 때는 다음 열차를 타요", "#ffffff", "#c8262c"]];
  return A.map(([t, s, bg, fg], i) => new THREE.MeshBasicMaterial({ map: canvasTex(512, 156, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.globalAlpha = 0.16; g.beginPath(); g.arc(w - 60 - i * 12, h * 0.6, 90, 0, 7); g.fill(); g.beginPath(); g.arc(w - 160, h, 60, 0, 7); g.fill(); g.globalAlpha = 1; g.textBaseline = "middle"; g.font = `900 52px ${FONT}`; g.fillText(t, 26, 58); g.font = `600 25px ${FONT}`; g.fillText(s, 28, 112); }), color: 0xc4c4c4 }));
}

// 앉은 자세: 의자에 앉는 동작 파일이 없어서 선 자세의 다리·팔 뼈를 돌려 만든다(한 번만)
export function poseSeated(model) {
  const B = {}; model.traverse((o) => { if (o.isBone) B[o.name.replace(/^mixamorig:?/i, "")] = o; });
  model.updateMatrixWorld(true);
  const axis = new THREE.Vector3(1, 0, 0).transformDirection(model.matrixWorld), pq = new THREE.Quaternion(), wq = new THREE.Quaternion();
  const rot = (n, a, ax = axis) => { const b = B[n]; if (!b) return; b.parent.getWorldQuaternion(pq); b.getWorldQuaternion(wq); wq.premultiply(new THREE.Quaternion().setFromAxisAngle(ax, a)); b.quaternion.copy(pq.invert().multiply(wq)); b.updateMatrixWorld(true); };
  for (const s of ["Left", "Right"]) { rot(`${s}UpLeg`, -1.5); rot(`${s}Leg`, 1.48); rot(`${s}Arm`, -0.38); rot(`${s}ForeArm`, -0.75); }
  const hip = B.Hips && new THREE.Vector3().setFromMatrixPosition(B.Hips.matrixWorld);
  return hip ? hip.y - new THREE.Vector3().setFromMatrixPosition(model.matrixWorld).y : 0.9;
}
