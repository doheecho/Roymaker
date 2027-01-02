// ── 🚧 자동 철길 건널목 (neighborhood3d.js에서 사용) ──
// 도로(ROAD_SEGMENTS)와 땅 위 선로(RAILWAYS)가 같은 높이에서 만나면 저절로 건널목이 생긴다. 따로 놓을 것은 없다.
//  · 길 양쪽 끝마다 차단봉 두 개(들어오는 쪽·나가는 쪽)가 보도까지 막는다. 열차가 오면 들어오는 쪽이 먼저, 나가는 쪽이 조금 뒤에 내려온다
//  · 내려와 있는 동안: 차는 정지선에 서고(bySeg), 로이와 행인은 차단봉을 못 넘는다(blocksMove). 안에 있던 차·사람은 나갈 수 있다
//  · 열차가 다 지나가면 올라간다. 역에 서 있는 열차 때문에 오래 막히지 않게, 출발할 때 맞춰 내린다
//  · 고가·지하차도처럼 높이가 다르면 만들지 않는다. 도로 줄에 noCrossing: true를 적으면 그 길에는 안 생긴다
import { isElevatedRoad } from "./road_markings.js?v=20270419a";

function segIntersect2D(ax, az, bx, bz, cx, cz, dx, dz) {
  const r1x = bx - ax, r1z = bz - az;
  const r2x = dx - cx, r2z = dz - cz;
  const den = r1x * r2z - r1z * r2x;
  if (Math.abs(den) < 1e-6) return null;
  const t = ((cx - ax) * r2z - (cz - az) * r2x) / den;
  const u = ((cx - ax) * r1z - (cz - az) * r1x) / den;
  if (t >= 0 && t <= 1 && u >= 0 && u <= 1) {
    return { x: ax + r1x * t, z: az + r1z * t, t, u };
  }
  return null;
}

// ── 캔버스 텍스처(차단봉 줄무늬 · LED 전광판 · 정지/경고 표지) ──
function makeTextures(THREE) {
  const mk = (w, h, fn) => {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    fn(c.getContext("2d"), w, h);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    return t;
  };

  const F = "'Noto Sans KR', 'Apple SD Gothic Neo', sans-serif";
  const txt = (g, s, x, y, z, c, w = 900) => { g.fillStyle = c; g.font = `${w} ${z}px ${F}`; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, x, y); };
  const rep = (t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
  const YL = "#f2b21b", BK = "#1b1b1c";
  return {
    // 차단봉: 흰 바탕에 빨간 띠, 군데군데 초록 테이프
    barTex: rep(mk(512, 32, (g, w, h) => { g.fillStyle = "#f3f2ee"; g.fillRect(0, 0, w, h); g.fillStyle = "#d8232c"; for (const x of [0, 150, 300, 420]) g.fillRect(x, 0, 62, h); g.fillStyle = "#1f9a6a"; g.fillRect(232, 0, 30, h); g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, h - 7, w, 7); })),
    // 기둥용 가로띠(노랑·검정), 봉·보용 빗금
    bandTex: rep(mk(16, 128, (g) => { g.fillStyle = YL; g.fillRect(0, 0, 16, 128); g.fillStyle = BK; g.fillRect(0, 0, 16, 64); })),
    slantTex: rep(mk(128, 32, (g) => { g.fillStyle = YL; g.fillRect(0, 0, 128, 32); g.fillStyle = BK; for (const x of [-64, 0, 64, 128]) { g.beginPath(); g.moveTo(x, 32); g.lineTo(x + 32, 32); g.lineTo(x + 48, 0); g.lineTo(x + 16, 0); g.closePath(); g.fill(); } })),
    // X자 판 한 짝: 노란 바탕, 양 끝과 가운데 옆 검정 띠, "멈 · 춤"
    crossTex: mk(512, 80, (g) => { g.fillStyle = YL; g.fillRect(0, 0, 512, 80); g.fillStyle = BK; for (const x of [16, 158, 302, 444]) { g.beginPath(); g.moveTo(x, 80); g.lineTo(x + 34, 80); g.lineTo(x + 54, 0); g.lineTo(x + 20, 0); g.closePath(); g.fill(); } txt(g, "멈", 113, 42, 60, BK); txt(g, "춤", 401, 42, 60, BK); g.strokeStyle = BK; g.lineWidth = 5; g.strokeRect(2, 2, 508, 76); }),
    // 차단봉에 다는 "정지 STOP" 판
    stopBarTex: mk(512, 128, (g) => { g.fillStyle = "#2c86a8"; g.fillRect(0, 0, 512, 128); g.fillStyle = "#e4e8ea"; g.fillRect(24, 0, 464, 128); g.fillStyle = "#d3212b"; g.fillRect(40, 0, 432, 128); txt(g, "정지 STOP", 256, 68, 84, "#fff"); }),
    // 기둥의 작은 전광판: 위 "정지", 아래 화살표
    postOn: mk(128, 128, (g) => { g.fillStyle = "#120a0a"; g.fillRect(0, 0, 128, 128); txt(g, "정지", 64, 34, 50, "#ff3a30"); g.fillStyle = "#3a1414"; g.fillRect(0, 62, 128, 4); txt(g, "◀ ▶", 64, 98, 46, "#ff3a30"); }),
    postOff: mk(128, 128, (g) => { g.fillStyle = "#141414"; g.fillRect(0, 0, 128, 128); txt(g, "정지", 64, 34, 50, "#2c2020"); g.fillStyle = "#262626"; g.fillRect(0, 62, 128, 4); }),
    limitTex: mk(128, 128, (g) => { g.fillStyle = "#fff"; g.beginPath(); g.arc(64, 64, 60, 0, 7); g.fill(); g.strokeStyle = "#d92026"; g.lineWidth = 15; g.beginPath(); g.arc(64, 64, 53, 0, 7); g.stroke(); txt(g, "4.5m", 64, 67, 38, "#181a1c"); }),
    // 지기 초소: 회색 판넬 벽(창문·파란 안내판은 따로)
    hutTex: rep(mk(128, 128, (g) => { g.fillStyle = "#a9aeb3"; g.fillRect(0, 0, 128, 128); g.fillStyle = "#8d9398"; for (let i = 0; i < 4; i++) g.fillRect(i * 32, 0, 2, 128); g.fillStyle = "rgba(0,0,0,0.10)"; g.fillRect(0, 100, 128, 28); })),
    signTex: mk(64, 192, (g) => { g.fillStyle = "#1d50a8"; g.fillRect(0, 0, 64, 192); [..."철길건널목"].forEach((c, i) => txt(g, c, 32, 22 + i * 37, 32, "#fff")); }),
    // 보도 자리: 하늘색 판에 노란 테두리
    walkTex: mk(128, 128, (g) => { g.fillStyle = "#a9c3cd"; g.fillRect(0, 0, 128, 128); g.fillStyle = "#e9a93a"; g.fillRect(0, 0, 14, 128); g.fillRect(114, 0, 14, 128); g.fillStyle = "rgba(60,70,75,0.25)"; for (let i = 0; i < 60; i++) g.fillRect((i * 37) % 128, (i * 61) % 128, 5, 3); }),
  };
}

// ── 경보음("땡-땡-땡-땡") 합성 (WebAudio, 외부 음원 불필요) ──
let bellCtx = null;
function playCrossingBell(volume) {
  if (!(volume > 0.015) || typeof window === "undefined") return;
  try {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!bellCtx) bellCtx = new AC();
    if (bellCtx.state === "suspended") return; // 사용자 제스처 전이면 조용히 생략
    const now = bellCtx.currentTime;
    const gain = bellCtx.createGain();
    gain.gain.setValueAtTime(Math.min(0.22, volume * 0.22), now);
    gain.gain.exponentialRampToValueAtTime(0.0008, now + 0.34);
    gain.connect(bellCtx.destination);
    for (const freq of [820, 1245, 2490]) {
      const osc = bellCtx.createOscillator();
      osc.type = freq === 820 ? "triangle" : "sine";
      osc.frequency.setValueAtTime(freq, now);
      const sub = bellCtx.createGain();
      sub.gain.value = freq === 820 ? 0.6 : freq === 1245 ? 0.35 : 0.12;
      osc.connect(sub);
      sub.connect(gain);
      osc.start(now);
      osc.stop(now + 0.36);
    }
  } catch { /* audio disabled */ }
}

// ── 메인 API ──
const TRACK_CLEAR = 1.4;   // 자갈 끝에서 차단봉까지 여유(raw m)
const CLOSE_ETA = 9.5;     // 열차 앞머리가 이만큼(초) 뒤에 닿으면 내리기 시작
const CLOSE_NEAR = 95;     // 느린 열차라도 이만큼(raw m) 안이면 내린다
const OPEN_BEHIND = 14;    // 꼬리가 이만큼 지나가면 올린다
const EXIT_DELAY = 1.6;    // 나가는 쪽 차단봉은 이만큼 늦게 내려온다
const CLOSE_SEC = 2.4, OPEN_SEC = 2.0;
const VIEW_R = 900;        // 이보다 멀면 그리지 않는다

export function createRailCrossingSystem({ THREE, scene, WORLD_SCALE: W, ROAD_SEGMENTS, roadPolyline, railPlans, groundRaw, avoid }) {
  const crossings = [], bySeg = new Map(); // segIdx -> [{ dirSign, sStop, crossing }]

  // 1) 땅 위 도로 × 땅 위 선로가 같은 높이에서 만나는 곳 찾기
  const flatRoads = [];
  ROAD_SEGMENTS.forEach((sg, idx) => {
    if (isElevatedRoad(sg) || sg.noCrossing || sg.width < 4 || sg.kind === "palace") return;
    const pts = roadPolyline(sg);
    if (pts.length < 2) return;
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]);
    flatRoads.push({ idx, sg, pts, cum, total: cum[cum.length - 1] || 1, x0: Math.min(...xs), x1: Math.max(...xs), z0: Math.min(...zs), z1: Math.max(...zs) });
  });
  const cells = new Map(), C = 200; // 선로 토막마다 길을 다 훑지 않게 칸마다 걸친 길을 적어 둔다(순서는 그대로)
  flatRoads.forEach((rd, n) => {
    for (let i = Math.floor(rd.x0 / C); i <= Math.floor(rd.x1 / C); i++) for (let j = Math.floor(rd.z0 / C); j <= Math.floor(rd.z1 / C); j++) {
      const k = i * 65536 + j, l = cells.get(k);
      if (l) l.push(n); else cells.set(k, [n]);
    }
  });
  const roadsIn = (x0, z0, x1, z1) => {
    const hit = new Set();
    for (let i = Math.floor(x0 / C); i <= Math.floor(x1 / C); i++) for (let j = Math.floor(z0 / C); j <= Math.floor(z1 / C); j++) for (const n of cells.get(i * 65536 + j) || []) hit.add(n);
    return [...hit].sort((a, b) => a - b).map((n) => flatRoads[n]);
  };
  const hits = [];
  (railPlans || []).forEach(({ plan }) => {
    const { L, y, deck, n } = plan;
    if (!L || n < 2) return;
    for (let i = 0; i < n - 1; i++) {
      if (deck[i] || deck[i + 1]) continue;
      const a = L.line[i], b = L.line[i + 1];
      for (const rd of roadsIn(Math.min(a.x, b.x), Math.min(a.z, b.z), Math.max(a.x, b.x), Math.max(a.z, b.z))) {
        if (Math.max(a.x, b.x) < rd.x0 || Math.min(a.x, b.x) > rd.x1 || Math.max(a.z, b.z) < rd.z0 || Math.min(a.z, b.z) > rd.z1) continue;
        for (let k = 0; k < rd.pts.length - 1; k++) {
          const p0 = rd.pts[k], p1 = rd.pts[k + 1], h = segIntersect2D(p0[0], p0[1], p1[0], p1[1], a.x, a.z, b.x, b.z);
          if (!h) continue;
          const railY = y[i] + (y[i + 1] - y[i]) * h.u, gY = groundRaw(h.x, h.z);
          if (Math.abs(railY - gY) > 2.5) continue; // 높이가 다르면 입체 교차
          const dx = p1[0] - p0[0], dz = p1[1] - p0[1], dl = Math.hypot(dx, dz) || 1, sec = L.secs[i];
          hits.push({ cx: h.x, cz: h.z, y: gY, boardY: railY + 0.57, tx: dx / dl, tz: dz / dl, rx: a.ux, rz: a.uz, lo: sec.l, hi: sec.r, rd, segIdx: rd.idx, segS: rd.cum[k] + dl * h.t, segLen: rd.total, roadHalfW: (rd.sg.width || 10) / 2, walk: rd.sg.sidewalk || 0 });
        }
      }
    }
  });
  // 한 길이 나란한 선로 묶음 여러 개를 이어서 지나면 하나로 합친다(가운데에 차단봉이 서지 않게)
  for (const h of hits) {
    const same = crossings.find((c) => c.segIdx === h.segIdx && Math.abs(c.segS - h.segS) < c.back + c.front + 26) || crossings.find((c) => c.segIdx !== h.segIdx && Math.hypot(c.cx - h.cx, c.cz - h.cz) < 5);
    const sin = Math.max(0.42, Math.abs(h.tx * h.rz - h.tz * h.rx)), cot = Math.abs(h.tx * h.rx + h.tz * h.rz) / sin;
    const latHalf = h.roadHalfW + h.walk + 1, reach = Math.max(Math.abs(h.lo), Math.abs(h.hi)) / sin + latHalf * Math.min(1.2, cot) + TRACK_CLEAR;
    if (same) {
      if (same.segIdx === h.segIdx) { const d = h.segS - same.segS; same.front = Math.max(same.front, d + reach); same.back = Math.max(same.back, reach - d); }
      continue;
    }
    // front·back = 길을 따라 앞(b쪽)·뒤(a쪽) 차단봉까지 거리
    crossings.push({ ...h, latHalf, front: reach, back: reach, blocking: false, wantClose: false, closedFor: 0, gate: [0, 0], flash: 0, bell: 0, corHits: [], arms: [], warn: null });
  }
  if (!crossings.length) return { crossings, bySeg, bindTrains() {}, update() {}, blocksMove: () => false, holdCar: () => null, insideBlocking: () => false };

  // 2) 차 정지선(그 도로 + 건널목이 도로 끝에 붙어 있으면 이어지는 도로 끝)
  const addStop = (seg, dirSign, sStop, crossing) => {
    if (!bySeg.has(seg)) bySeg.set(seg, []);
    const l = bySeg.get(seg);
    if (!l.some((x) => x.crossing === crossing && x.dirSign === dirSign)) l.push({ dirSign, sStop, crossing });
  };
  for (const cr of crossings) {
    const sA = cr.segS - cr.back - 1.8, sB = cr.segS + cr.front + 1.8;
    addStop(cr.segIdx, 1, Math.max(0.5, sA), cr);
    addStop(cr.segIdx, -1, Math.min(cr.segLen - 0.5, sB), cr);
    [[sA < 4, cr.rd.pts[0]], [sB > cr.segLen - 4, cr.rd.pts[cr.rd.pts.length - 1]]].forEach(([near, ep]) => {
      if (near) for (const rd of flatRoads) {
        if (rd.idx === cr.segIdx) continue;
        const p0 = rd.pts[0], pN = rd.pts[rd.pts.length - 1];
        if (Math.hypot(pN[0] - ep[0], pN[1] - ep[1]) < 6) addStop(rd.idx, 1, Math.max(0.5, rd.total - 3.5), cr);
        if (Math.hypot(p0[0] - ep[0], p0[1] - ep[1]) < 6) addStop(rd.idx, -1, Math.min(rd.total - 0.5, 3.5), cr);
      }
    });
  }

  // 3) 모양: 재질마다 한 덩어리로 합쳐 그린다. 움직이는 것은 차단봉뿐
  const tex = makeTextures(THREE), M = (o) => new THREE.MeshStandardMaterial(o);
  const mats = {
    steel: M({ color: 0x8c969d, roughness: 0.45, metalness: 0.55 }), dark: M({ color: 0x1f2326, roughness: 0.6, metalness: 0.3 }),
    box: M({ color: 0xd8dce0, roughness: 0.55, metalness: 0.2 }), yellow: M({ color: 0xf0be18, roughness: 0.5 }), white: M({ color: 0xf2f2ee, roughness: 0.85 }),
    red: M({ color: 0xc92a26, roughness: 0.4, emissive: 0x300404 }), blue: M({ color: 0x24399a, roughness: 0.5 }), conc: M({ color: 0xa29f97, roughness: 0.95 }), glass: M({ color: 0x3f5b62, roughness: 0.2, metalness: 0.3 }), rubber: M({ color: 0x242424, roughness: 0.95 }),
    bar: M({ map: tex.barTex, roughness: 0.45 }), band: M({ map: tex.bandTex, roughness: 0.55 }), slant: M({ map: tex.slantTex, roughness: 0.55 }), cross: M({ map: tex.crossTex, roughness: 0.5 }), stopBar: M({ map: tex.stopBarTex, roughness: 0.5 }),
    limit: M({ map: tex.limitTex, alphaTest: 0.5, roughness: 0.5, side: THREE.DoubleSide }), hut: M({ map: tex.hutTex, roughness: 0.7 }), sign: M({ map: tex.signTex, roughness: 0.6 }), walk: M({ map: tex.walkTex, roughness: 0.9 }), line: M({ color: 0xe2a531, roughness: 0.9 }),
  };
  const Y1 = new THREE.Vector3(0, 1, 0);
  const kit = () => { // 바닥 틀(로컬: +X 오른쪽, +Y 위, +Z 앞)에 부품을 모은다. 치수는 raw m
    const parts = {}, base = new THREE.Matrix4(), tmp = new THREE.Matrix4();
    const add = (m, geo, mx) => { const g = geo.index ? geo.toNonIndexed() : geo; g.applyMatrix4(mx); g.applyMatrix4(base); (parts[m] ||= []).push(g); };
    return {
      at(x, y, z, yaw) { base.makeRotationY(yaw).setPosition(x, y, z); base.premultiply(tmp.makeScale(W, W, W)); },
      box(m, w, h, d, x, y, z, rz = 0) { add(m, new THREE.BoxGeometry(w, h, d), new THREE.Matrix4().makeRotationZ(rz).setPosition(x, y, z)); },
      uvBox(m, w, h, d, x, y, z, rep, rz = 0) { const g = new THREE.BoxGeometry(w, h, d), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setX(i, u.getX(i) * rep); add(m, g, new THREE.Matrix4().makeRotationZ(rz).setPosition(x, y, z)); },
      pipe(m, a, b, r, n = 8) { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), l = d.length(); add(m, new THREE.CylinderGeometry(r, r, l, n), new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromUnitVectors(Y1, d.normalize())).setPosition(A.add(B).multiplyScalar(0.5))); },
      post(m, x, z, y0, y1, r, rep) { const g = new THREE.CylinderGeometry(r, r, y1 - y0, 12), u = g.attributes.uv; for (let i = 0; i < u.count; i++) u.setY(i, u.getY(i) * rep); add(m, g, new THREE.Matrix4().setPosition(x, (y0 + y1) / 2, z)); },
      plane(m, w, h, x, y, z, back) { add(m, new THREE.PlaneGeometry(w, h), new THREE.Matrix4().makeRotationY(back ? Math.PI : 0).setPosition(x, y, z)); },
      at2(m, w, h, x, y, z, rz) { add(m, new THREE.PlaneGeometry(w, h), new THREE.Matrix4().makeRotationZ(rz).multiply(new THREE.Matrix4().makeRotationY(Math.PI)).setPosition(x, y, z)); }, // 들어오는 쪽(-Z)을 보는 기울인 판
      disc(m, r, d, x, y, z) { add(m, new THREE.CylinderGeometry(r, r, d, 14), new THREE.Matrix4().makeRotationX(Math.PI / 2).setPosition(x, y, z)); },
      flush(group, table) {
        for (const [m, L] of Object.entries(parts)) {
          let n = 0; L.forEach((g) => (n += g.attributes.position.count));
          const p = new Float32Array(n * 3), q = new Float32Array(n * 3), u = new Float32Array(n * 2); let o = 0;
          for (const g of L) { p.set(g.attributes.position.array, o * 3); q.set(g.attributes.normal.array, o * 3); u.set(g.attributes.uv.array, o * 2); o += g.attributes.position.count; g.dispose(); }
          const G = new THREE.BufferGeometry(); G.setAttribute("position", new THREE.BufferAttribute(p, 3)); G.setAttribute("normal", new THREE.BufferAttribute(q, 3)); G.setAttribute("uv", new THREE.BufferAttribute(u, 2));
          const mesh = new THREE.Mesh(G, table[m]); mesh.name = `건널목_${m}`; mesh.castShadow = false; mesh.receiveShadow = false; group.add(mesh);
        }
      },
    };
  };

  const root = new THREE.Group();
  root.name = "RailLevelCrossings";
  scene.add(root);
  const OPEN = 1.47;
  for (const cr of crossings) {
    const grp = (cr.group = new THREE.Group()), K = kit(), small = cr.roadHalfW < 4; // 좁은 길·자전거길은 문형 철탑 없이 차단기만
    root.add(grp);
    // 이 건널목만의 등(번갈아 깜빡임)과 기둥 전광판
    const lamp = () => M({ color: 0x5a2422, emissive: 0x000000, roughness: 0.25 });
    cr.lampA = lamp(); cr.lampB = lamp();
    cr.led = M({ map: tex.postOff, emissive: 0xffffff, emissiveMap: tex.postOff, emissiveIntensity: 0.9, roughness: 0.4 });
    const table = { ...mats, lampA: cr.lampA, lampB: cr.lampB, led: cr.led };
    // 둥근 경보등(검은 갓 + 빨간 유리)과 X자 "멈춤" 판. 들어오는 차를 본다(-Z)
    const bigLamp = (l, x, y, z) => { K.disc("dark", 0.6, 0.12, x, y, z); K.disc("dark", 0.44, 0.34, x, y, z + 0.18); K.disc(l, 0.4, 0.1, x, y, z - 0.05); for (let i = 0; i < 7; i++) { const t = (Math.PI * i) / 6; K.box("dark", 0.27, 0.05, 0.42, x + Math.cos(t) * 0.46, y + Math.sin(t) * 0.46, z - 0.24, t + Math.PI / 2); } };
    const cross = (x, y, z, w = 2.9) => { for (const a of [0.6, -0.6]) { K.box("dark", w, 0.46, 0.05, x, y, z + (a > 0 ? 0 : 0.07), a); K.at2("cross", w, 0.46, x, y, z - 0.035 + (a > 0 ? 0 : 0.07), a); } };
    cr.gates = [-1, 1].map((side) => { // side -1 = a쪽(길 시작 쪽)에서 들어오는 차, +1 = b쪽
      const g = side < 0 ? cr.back : cr.front, sx = cr.cx + side * cr.tx * g, sz = cr.cz + side * cr.tz * g;
      const yaw = Math.atan2(-side * cr.tx, -side * cr.tz); // 로컬 +Z = 건널목으로 들어가는 방향, +X = 들어오는 차의 왼쪽
      const lx = Math.cos(yaw), lz = -Math.sin(yaw), P = cr.latHalf, gy0 = groundRaw(sx, sz);
      for (const e of [-1, 1]) { // e -1 = 오른쪽(들어오는 차로), +1 = 왼쪽(나가는 차로)
        const px = sx + lx * e * P, pz = sz + lz * e * P, gy = groundRaw(px, pz), q = -e; // q = 길 안쪽 방향(로컬 X)
        K.at(px, gy, pz, yaw);
        // 차단기 몸통: 콘크리트 받침 + 검은 기계함 + 추
        K.box("conc", 1.7, 0.35, 1.5, 0, 0.1, 0); K.box("dark", 0.8, 1.35, 0.8, 0, 0.9, 0); K.box("steel", 0.9, 0.12, 0.9, 0, 1.6, 0); K.box("yellow", 0.5, 0.35, 0.03, 0, 1.1, -0.42);
        // 차단봉
        const len = P - 0.25, piv = new THREE.Group(), hold = new THREE.Group(), kA = kit();
        hold.position.set(px * W, (gy + 1.5) * W, pz * W); hold.rotation.y = yaw; hold.add(piv); grp.add(hold);
        kA.at(0, 0, 0, 0);
        kA.uvBox("bar", len, 0.24, 0.16, q * (len / 2), 0, 0.6, Math.max(1, len / 7)); kA.box("dark", 0.5, 0.27, 0.19, q * (len - 0.2), 0, 0.6); kA.box("dark", 1.5, 0.3, 0.12, -q * 0.7, 0, 0.6); kA.box("dark", 0.55, 0.9, 0.5, -q * 1.35, -0.05, 0.6); kA.pipe("dark", [0, 0, 0.3], [0, 0, 0.75], 0.22);
        for (const f of [0.3, 0.62, 0.93]) kA.box(f === 0.62 ? "lampA" : "lampB", 0.2, 0.2, 0.24, q * len * f, 0.14, 0.6);
        { const w = Math.min(3, len * 0.42), h = w * 0.25, x = q * len * 0.74; kA.box("steel", w, h, 0.05, x, h / 2 + 0.05, 0.6); for (const b of [true, false]) kA.plane("stopBar", w, h, x, h / 2 + 0.05, b ? 0.56 : 0.64, b); }
        kA.flush(piv, table);
        cr.arms.push({ piv, q, exit: e > 0 });
        // 보도 쪽 노란 파이프 울타리: 차단기에서 선로 앞까지
        { const track = (d) => { const x = px - side * cr.tx * d, z = pz - side * cr.tz * d, v = (x - cr.cx) * -cr.rz + (z - cr.cz) * cr.rx; return v > cr.lo - 1.4 && v < cr.hi + 1.4; }; let d = 0.9; while (d < g && !track(d + 0.25)) d += 0.25;
          if (d > 2.2) { const o = e * 0.7; for (const y of [0.75, 1.3]) K.pipe("yellow", [o, y, 0.9], [o, y, d], 0.07, 6); const n = Math.max(2, Math.round((d - 0.9) / 1.1)); for (let i = 0; i <= n; i++) { const z = 0.9 + ((d - 0.9) * i) / n; K.pipe(i % 2 ? "dark" : "yellow", [o, 0, z], [o, 1.3, z], 0.07, 6); } } }
        if (e < 0) { // 들어오는 쪽: 경보기 기둥
          const bx = -q * 1.9, bz = -0.9, s2 = -q;
          K.box("conc", 1.5, 0.3, 1.5, bx, 0.1, bz); K.post("band", bx, bz, 0.2, 6.6, 0.17, 6.5);
          K.post("steel", bx + s2 * 0.55, bz, 6.35, 6.6, 0.1, 1); K.box("dark", 0.9, 0.1, 0.1, bx + s2 * 0.2, 6.35, bz); K.post("red", bx + s2 * 0.55, bz, 6.6, 7.05, 0.2, 1); K.disc("dark", 0.3, 0.5, bx, 6.75, bz - 0.15); // 붉은 경광등 · 나팔
          cross(bx, 5.45, bz - 0.27); K.box("dark", 2.3, 0.14, 0.14, bx, 4.05, bz - 0.12);
          bigLamp("lampA", bx - 0.98, 4.05, bz - 0.3); bigLamp("lampB", bx + 0.98, 4.05, bz - 0.3);
          K.box("dark", 1.06, 1.06, 0.3, bx, 3.05, bz - 0.2); K.plane("led", 0.98, 0.98, bx, 3.05, bz - 0.36, true);
          K.box("yellow", 0.75, 0.5, 0.35, bx, 2.1, bz - 0.15); K.box("dark", 0.5, 0.05, 0.02, bx, 2.1, bz - 0.34);
          for (const k of [-0.22, 0.22]) K.pipe("dark", [bx + k, 0.3, bz + 0.3], [bx + k, 3.7, bz + 0.3], 0.03, 5); for (let y = 0.6; y < 3.7; y += 0.45) K.pipe("dark", [bx - 0.22, y, bz + 0.3], [bx + 0.22, y, bz + 0.3], 0.03, 5);
          if (!small) { // 길 위로 뻗은 노랑·검정 팔: 경보등 둘 · X · 경보등 둘
            const L = Math.min(cr.roadHalfW + cr.walk + 1.5, 13), x1 = bx + q * L; K.post("band", bx, bz, 6.6, 7.9, 0.17, 1.3); K.uvBox("slant", L, 0.24, 0.24, bx + (q * L) / 2, 7.75, bz, L / 1.7); K.pipe("dark", [bx, 7.9, bz], [bx + q * L * 0.6, 7.86, bz], 0.03, 5);
            const c = x1 - q * 2.9; cross(c, 7.75, bz - 0.3, 2.5); for (const [k, l] of [[-2.5, "lampA"], [-1.6, "lampB"], [1.6, "lampA"], [2.5, "lampB"]]) bigLamp(l, c + k, 7.2, bz - 0.25);
          }
        }
      }
      // 높이 제한: 격자 보에 쇠사슬로 매단 노랑·검정 봉
      if (!small) {
        K.at(sx, gy0, sz, yaw);
        // 기둥이 다른 길(모퉁이로 이어지는 길) 위에 서지 않는 자리를 찾고, 없으면 그쪽은 생략한다
        const S = P + 1.3, onRoad = (z) => [-1, 1].some((e) => { const x = sx + lx * e * S - side * cr.tx * z, y = sz + lz * e * S - side * cr.tz * z; return flatRoads.some((rd) => rd.idx !== cr.segIdx && rd.pts.some((q, i) => { if (!i) return false; const [ax, az] = rd.pts[i - 1], dx = q[0] - ax, dz = q[1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - az) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(ax + dx * t - x, az + dz * t - y) < (rd.sg.width || 10) / 2 + (rd.sg.sidewalk || 0) * 0.5 + 0.8; })); });
        const z = [-4.2, -3.4, -2.8, -2.2].find((v) => !onRoad(v));
        if (z !== undefined) {
        const H = 9.6, n = Math.max(6, Math.round((S * 2) / 1.5));
        for (const e of [-1, 1]) { const x = e * S, y0 = groundRaw(sx + lx * x - side * cr.tx * z, sz + lz * x - side * cr.tz * z) - gy0; for (const k of [-0.3, 0.3]) K.box("steel", 0.12, H - y0, 0.4, x + k, (H + y0) / 2, z); for (let y = y0 + 3.2; y < H - 0.4; y += 0.8) K.pipe("steel", [x - 0.3, y, z], [x + 0.3, y + 0.8, z], 0.05, 5); K.box("slant", 0.8, 3, 0.5, x, y0 + 1.5, z); K.box("conc", 1.3, 0.3, 1.1, x, y0 + 0.1, z); }
        for (const y of [H, H - 1]) for (const k of [-0.25, 0.25]) K.box("steel", S * 2, 0.12, 0.12, 0, y, z + k);
        for (let i = 0; i < n; i++) { const a = -S + (2 * S * i) / n, b = -S + (2 * S * (i + 1)) / n; for (const k of [-0.25, 0.25]) K.pipe("steel", [a, i % 2 ? H : H - 1, z + k], [b, i % 2 ? H - 1 : H, z + k], 0.045, 5); }
        const w = cr.roadHalfW - 0.6; for (const e of [-1, 1]) { K.uvBox("slant", w, 0.34, 0.2, e * (w / 2 + 0.3), 6.9, z, w / 1.7); for (const f of [0.1, 0.9]) K.pipe("dark", [e * (0.3 + w * f), 7.05, z], [e * (0.3 + w * f), H - 1, z], 0.04, 5); }
        K.disc("steel", 0.72, 0.05, 0, H - 0.5, z - 0.38); K.plane("limit", 1.4, 1.4, 0, H - 0.5, z - 0.42, true);
        }
      }
      // 정지선(들어오는 차로만)
      if (cr.roadHalfW >= 4) { const o = 1.8, x = sx - lx * cr.roadHalfW * 0.5 + side * cr.tx * o, zz = sz - lz * cr.roadHalfW * 0.5 + side * cr.tz * o; K.at(x, groundRaw(x, zz), zz, yaw); K.box("white", cr.roadHalfW * 0.92, 0.05, 0.6, 0, 0.09, 0); }
      return { side, sx, sz };
    });
    // 바닥: 길 양옆 노란 선과 보도 자리의 하늘색 판(철판 위), 길 밖 고임목
    { const yaw = Math.atan2(cr.tx, cr.tz), at = (l, a) => [cr.cx + cr.tz * l + cr.tx * a, cr.cz - cr.tx * l + cr.tz * a], cot = (cr.tx * cr.rx + cr.tz * cr.rz) / (cr.tx * -cr.rz + cr.tz * cr.rx || 1e-6), inv = 1 / (cr.tx * -cr.rz + cr.tz * cr.rx || 1e-6);
      // 옆으로 l만큼 비킨 줄이 선로 터(lo~hi)에 들고 나는 앞뒤 자리
      const span = (l) => { const k = (cr.tz * -cr.rz - cr.tx * cr.rx) * l, a = (cr.lo - k) * inv, b = (cr.hi - k) * inv; return a < b ? [a, b] : [b, a]; }; void cot;
      for (const e of [-1, 1]) {
        const l = e * cr.roadHalfW, [a, b] = span(l), Y = cr.boardY;
        const put = (m, w, l2, a0, a1, y, h) => { const [x, z] = at(l2, (a0 + a1) / 2); K.at(x, y, z, yaw); K.box(m, w, h, a1 - a0, 0, 0, 0); };
        put("line", 0.32, l, a, b, Y + 0.02, 0.04);
        if (cr.walk) { const [c, d] = span(e * (cr.roadHalfW + cr.walk / 2 + 0.2)), n = Math.max(1, Math.round((d - c) / 3)); for (let i = 0; i < n; i++) put("walk", cr.walk - 0.2, e * (cr.roadHalfW + cr.walk / 2 + 0.2), c + ((d - c) * i) / n + 0.15, c + ((d - c) * (i + 1)) / n - 0.15, Y + 0.02, 0.04); }
      }
    }
    // 지기 초소: 회색 판넬 벽에 파란 지붕. 선로와 다른 길에 안 걸리는 모퉁이를 골라 하나만 세운다
    if (!small) {
      const free = (x, z) => { const v = (x - cr.cx) * -cr.rz + (z - cr.cz) * cr.rx; if (v > cr.lo - 3.6 && v < cr.hi + 3.6) return false; if ((avoid || []).some((p) => Math.hypot(p[0] - x, p[1] - z) < 10)) return false;
        return !flatRoads.some((rd) => { for (let i = 0; i < rd.pts.length - 1; i++) { const [ax, az] = rd.pts[i], [bx, bz] = rd.pts[i + 1], dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))); if (Math.hypot(ax + dx * t - x, az + dz * t - z) < (rd.sg.width || 10) / 2 + (rd.sg.sidewalk || 0) + 3.1) return true; } return false; }); };
      const at = (l, a) => [cr.cx + cr.tz * l + cr.tx * a, cr.cz - cr.tx * l + cr.tz * a]; let best = null;
      for (const o of [4.4, 5.6, 7, 9]) for (const s of [-1, 1]) for (const e of [-1, 1]) for (let d = 0; d < 10; d += 1) { if (best) break; const a = s * ((s < 0 ? cr.back : cr.front) - d), [x, z] = at(e * (cr.latHalf + o), a); if (free(x, z)) best = { x, z, e, s }; }
      if (best) {
        const { x, z, e, s } = best, yaw = Math.atan2(-s * cr.tx, -s * cr.tz), f = (e * (s > 0 ? -1 : 1)) > 0 ? -1 : 1; // f = 길 쪽(로컬 X)
        K.at(x, groundRaw(x, z), z, yaw); K.box("conc", 5, 0.4, 4.6, 0, 0.1, 0); K.uvBox("hut", 4.4, 3.7, 4, 0, 2.15, 0, 2);
        K.box("blue", 5.3, 0.6, 4.9, 0, 4.3, 0); K.box("white", 5.1, 0.06, 4.7, 0, 4.63, 0);
        K.box("white", 2.5, 1.5, 0.06, 0.2, 2.5, -2.02); K.box("glass", 2.3, 1.3, 0.06, 0.2, 2.5, -2.05); K.box("white", 0.08, 1.3, 0.08, 0.2, 2.5, -2.06); K.box("white", 0.06, 1.5, 2.4, f * 2.22, 2.5, 0); K.box("glass", 0.06, 1.3, 2.2, f * 2.25, 2.5, 0);
        K.plane("sign", 0.55, 1.65, -1.6, 2.6, -2.03, true); K.box("dark", 0.05, 2.7, 1.2, -f * 2.22, 1.65, 0.8); K.box("steel", 1, 0.7, 0.5, 1.4, 0.65, -2.3); cr.hut = [x, z];
      }
    }
    K.flush(grp, table);
  }

  // 4) 어느 선로가 이 건널목을 지나는가
  let sys = null;
  function bindTrains(trainSys) {
    sys = trainSys;
    if (!sys?.corridors) return;
    for (const cr of crossings) {
      cr.corHits = [];
      const reach = Math.max(cr.front, cr.back) + 4;
      for (const cor of sys.corridors) {
        if (cor.parked || !cor.pts?.length) continue;
        let bd = Infinity, s = 0, y = 0;
        cor.pts.forEach((p, i) => { const d = Math.hypot(p.x - cr.cx, p.z - cr.cz); if (d < bd) { bd = d; s = cor.cum[i]; y = p.y; } });
        if (bd <= reach && Math.abs(y - cr.y) < 4.5) cr.corHits.push({ cor, s });
      }
    }
  }
  const trainNear = (cr) => {
    for (const { cor, s } of cr.corHits) for (const tr of sys.trains) {
      if (tr.cor !== cor || tr.mode === "parked") continue;
      const half = (tr.totalLen || 120) / 2, ahead = (s - tr.s) * tr.dir - half, past = (tr.s - s) * tr.dir - half; // 앞머리가 닿기까지 / 꼬리가 지나간 뒤
      if (past > OPEN_BEHIND) continue;
      if (ahead <= 12) return true; // 지나는 중
      if (tr.dwell > 0 || tr.awaitingBoard || tr.awaitingAlight) { if (ahead < 260 && !tr.awaitingBoard && !tr.awaitingAlight && tr.dwell < 2.6) return true; continue; } // 역에 서 있다가 곧 떠난다
      // 건널목보다 앞에 있는 역에 설 열차는 아직 안 내린다(역에서 떠날 때 내린다)
      const stop = cor.stops.find((st, k) => k !== tr.lastStopIdx && sys.stopsAt(tr.preset.key, st) && (st.s - tr.s) * tr.dir > 0 && (s - st.s) * tr.dir > half + 12);
      if (stop) continue;
      if (ahead < CLOSE_NEAR || ahead / Math.max(18, tr.speed) < CLOSE_ETA) return true;
    }
    return false;
  };

  // 5) 매 프레임
  function update(dt, player = null, volume = 0.7) {
    const d = Math.min(0.1, Math.max(0, dt || 0));
    for (const cr of crossings) {
      cr.wantClose = !!sys && trainNear(cr);
      cr.closedFor = cr.wantClose ? cr.closedFor + d : 0;
      const t0 = cr.wantClose ? 1 : 0, t1 = cr.closedFor > EXIT_DELAY ? 1 : 0;
      cr.gate = cr.gate.map((v, i) => { const t = i ? t1 : t0; return t > v ? Math.min(t, v + d / CLOSE_SEC) : Math.max(t, v - d / OPEN_SEC); });
      cr.blocking = cr.wantClose || cr.gate[0] > 0.35 || cr.gate[1] > 0.35;
      cr.gateProgress = cr.gate[0];
      const dist = player ? Math.hypot(player.x / W - cr.cx, player.z / W - cr.cz) : 0;
      cr.group.visible = dist < VIEW_R;
      if (!cr.group.visible) { cr.bell = 0; continue; }
      for (const a of cr.arms) { const v = cr.gate[a.exit ? 1 : 0], e = v * v * (3 - 2 * v); a.piv.rotation.z = a.q * OPEN * (1 - e); }
      const on = cr.blocking;
      cr.flash = on ? cr.flash + d : 0;
      const A = on && cr.flash % 0.9 < 0.45, B = on && !A;
      for (const [m, v] of [[cr.lampA, A], [cr.lampB, B]]) { m.color.setHex(v ? 0xff2b2b : 0x5a2422); m.emissive.setHex(v ? 0xff1e1e : 0); }
      if (cr.warn !== on) { cr.warn = on; cr.led.map = cr.led.emissiveMap = on ? tex.postOn : tex.postOff; cr.led.needsUpdate = true; }
      if (on && player && dist < 220) { cr.bell -= d; if (cr.bell <= 0) { cr.bell = 0.48; const k = 1 - dist / 220; playCrossingBell(k * k * volume); } } else cr.bell = 0;
    }
  }

  // 6) 걷는 사람 막기 — 바깥에서 차단봉 안쪽으로 들어가는 걸음만 막는다(안에서 나오는 건 된다). 좌표는 월드
  const rel = (cr, x, z) => { const dx = x / W - cr.cx, dz = z / W - cr.cz; return [dx * cr.tx + dz * cr.tz, Math.abs(-dx * cr.tz + dz * cr.tx)]; };
  function blocksMove(x0, z0, x1, z1) {
    for (const cr of crossings) {
      if (!cr.blocking || Math.abs(x1 / W - cr.cx) > 80 || Math.abs(z1 / W - cr.cz) > 80) continue;
      const [a, la] = rel(cr, x0, z0), [b, lb] = rel(cr, x1, z1), pad = 0.5;
      const inside = (v, l) => v > -cr.back - pad && v < cr.front + pad && l < cr.latHalf + 0.4;
      if (!inside(a, la) && inside(b, lb)) return cr;
    }
    return null;
  }
  // 7) 차: 건널목 건너편에 설 자리가 없으면 선로 위에 서지 않게 정지선에서 기다린다. lead = 앞차(같은 도로·방향)
  function holdCar(g, car, lead) {
    if (g.crossing.blocking) return true;
    if (!lead || lead.speed > 0.8) return false;
    const cr = g.crossing, far = cr.segS + g.dirSign * ((g.dirSign > 0 ? cr.front : cr.back) + 0.5);
    const room = (lead.s - far) * g.dirSign - (lead.len / W) / 2; // 건널목 끝에서 앞차 꽁무니까지
    return (lead.s - g.sStop) * g.dirSign > 0 && room < car.len / W + 1;
  }
  // 차단봉이 내려오는 동안 안에 남은 사람은 서둘러 나간다
  const insideBlocking = (x, z) => crossings.some((cr) => { if (!cr.blocking || Math.abs(x / W - cr.cx) > 60 || Math.abs(z / W - cr.cz) > 60) return false; const [a, l] = rel(cr, x, z); return a > -cr.back - 0.5 && a < cr.front + 0.5 && l < cr.latHalf + 0.4; });
  console.log(`[철길 건널목] ${crossings.length}곳 자동 생성`);
  return { crossings, bySeg, bindTrains, update, blocksMove, holdCar, insideBlocking };
}
