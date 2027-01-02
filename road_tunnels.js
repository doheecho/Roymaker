// ── 산을 뚫는 터널 ── 도로 줄에 bore: "남산1호터널"(이름)만 적으면 나머지는 여기서 저절로 만든다.
//   · 놓는 법: 터널 입구에서 반대쪽 입구까지 도로를 긋고(맵 에디터 도로 패널의 "⛰ 터널") 이름을 적는다. 굽은 터널은 여러 토막으로
//     이어 그으면 한 줄로 묶인다. 상·하행이 따로 뚫린 쌍굴은 일방통행 도로 두 줄로 긋는다.
//   · 높이: 양 끝 땅 높이를 곧게 이은 값. 차·사람·버스는 도로처럼 그대로 지나간다.
//   · 입구: 땅을 뚫고 정면 벽(boreStyle)·날개벽·이름판을 세운다. 입구 바로 뒤 땅이 굴보다 낮으면 흙을 덮어 언덕을 만든다.
//   · boreStyle: "stone" 화강석 쌓기(남산3호) / "relief" 부조 돌벽(남산1호) / "arch" 둥근 벽과 흰 옹벽(남산2호) / "concrete" 콘크리트(금호, 기본)
// 좌표·높이는 모두 raw(우리집 = 0).
export const BORE_STYLES = ["concrete", "stone", "relief", "arch"];
const SPRING = 4.2;   // 곧은 벽 높이(차도 면에서)
const RISE = 5.6;     // 아치 솟음 → 가운데 높이 9.8(실제 약 6.3m)
const LINING = 0.8, CURB = 0.25, SHELL = 1.3; // 벽 두께·점검로 턱·천장 위 흙 여유
const WALL_BACK = 3.4, WALL_FRONT = 0.7;      // 정면 벽이 입구선 뒤·앞으로 차지하는 두께(땅 구멍을 덮는다)
const FILL = 2.2;     // 흙 덮개가 시작하는 자리(정면 벽 두께 안) — 땅 삼각형이 벽 앞으로 삐져나오지 않게
const PIECE = 380;    // 긴 터널은 이 길이로 잘라 화면 밖 토막을 쉬게 한다
let tubes = [], portals = [], inHill = () => false; // inHill: 산 모델이 이미 굴을 덮는 자리(금호산) — 흙 덮개를 더하지 않는다

const unit = (x, z) => { const l = Math.hypot(x, z) || 1; return [x / l, z / l]; };
const innerHalf = (sg) => sg.width / 2 + Math.max(0.9, sg.sidewalk || 0);
const vaultY = (o, half) => SPRING + RISE * Math.sqrt(Math.max(0, 1 - (o / half) ** 2)); // 차도 면에서 천장까지
const CROWN = SPRING + RISE;

// 도로 목록에서 터널 토막을 찾아 줄로 묶고, 높이를 정하고, 긴 것은 잘라 넣는다(segs를 그 자리에서 고친다)
export function prepareBores(segs, groundRaw, polyline, hill) {
  tubes = []; portals = []; if (hill) inHill = hill;
  const made = []; // 다 정한 뒤 한꺼번에 — 땅 높이를 잴 때 옆 굴의 흙 덮개가 섞이지 않게
  const list = segs.filter((s) => s.bore), left = new Set(list), near = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.6;
  for (const first of list) {
    if (!left.has(first)) continue;
    left.delete(first);
    const chain = [{ sg: first, rev: false }];
    for (const atEnd of [true, false]) for (;;) {
      const e = atEnd ? chain[chain.length - 1] : chain[0], p = atEnd === !e.rev ? e.sg.b : e.sg.a;
      const nx = [...left].find((s) => s.bore === first.bore && (near(s.a, p) || near(s.b, p)));
      if (!nx) break;
      left.delete(nx);
      const rev = atEnd ? !near(nx.a, p) : !near(nx.b, p);
      if (atEnd) chain.push({ sg: nx, rev }); else chain.unshift({ sg: nx, rev });
    }
    const pts = [], lens = [];
    chain.forEach(({ sg, rev }) => { let p = polyline(sg).map((q) => [q[0], q[1]]); if (rev) p.reverse(); let L = 0; for (let i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); lens.push(L); pts.push(...(pts.length ? p.slice(1) : p)); });
    const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const L = cum[cum.length - 1];
    if (L < 20) continue;
    const y0 = groundRaw(...pts[0]), y1 = groundRaw(...pts[pts.length - 1]);
    const T = { name: first.bore, style: BORE_STYLES.includes(first.boreStyle) ? first.boreStyle : "concrete", pts, cum, L, y0, y1, width: first.width, half: innerHalf(first), side: Math.max(0.9, first.sidewalk || 0), oneway: first.oneway ? 1 : 0 };
    T.x0 = Math.min(...pts.map((p) => p[0])) - 30; T.x1 = Math.max(...pts.map((p) => p[0])) + 30; T.z0 = Math.min(...pts.map((p) => p[1])) - 30; T.z1 = Math.max(...pts.map((p) => p[1])) + 30;
    tubes.push(T);
    const yAt = (s) => y0 + ((y1 - y0) * s) / L;
    let s = 0;
    chain.forEach(({ sg, rev }, i) => {
      const a = yAt(s), b = yAt(s + lens[i]); s += lens[i];
      Object.assign(sg, { elevA: 1, elevB: 1, deckA: rev ? b : a, deckB: rev ? a : b, tunnel: true, noPier: true, noLamp: true, noWall: "LR", sidewalk: T.side, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false });
      if (!sg.curve && lens[i] > PIECE * 1.4) { // 곧은 긴 토막 나누기
        const n = Math.ceil(lens[i] / PIECE), A = sg.a, B = sg.b, da = sg.deckA, db = sg.deckB, at = (k) => [A[0] + ((B[0] - A[0]) * k) / n, A[1] + ((B[1] - A[1]) * k) / n], base = { ...sg };
        delete base.nodeA; delete base.nodeB;
        for (let k = 1; k < n; k++) segs.push({ ...base, a: at(k), b: k === n - 1 ? B : at(k + 1), deckA: da + ((db - da) * k) / n, deckB: da + ((db - da) * (k + 1)) / n, ...(k === n - 1 && sg.nodeB ? { nodeB: sg.nodeB } : {}) });
        sg.b = at(1); sg.deckB = da + (db - da) / n; delete sg.nodeB;
      }
    });
    const slope = (y1 - y0) / L;
    [[pts[0], unit(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]), y0, slope], [pts[pts.length - 1], unit(pts[pts.length - 2][0] - pts[pts.length - 1][0], pts[pts.length - 2][1] - pts[pts.length - 1][1]), y1, -slope]].forEach(([p, u, y, sl]) => {
      made.push({ T, p, u, n: [-u[1], u[0]], y, slope: sl, reach: coverReach(p, u, y, sl, T, groundRaw) }); // u = 굴 안쪽, n = 안쪽을 볼 때 오른쪽
    });
  }
  // 굴 입구에서 바로 고가로 이어지는 길(남산1호 남쪽의 한남1고가): 그 끝 높이를 굴 바닥에 맞춘다
  made.forEach((P) => segs.forEach((sg) => { if (sg.bore || !Number.isFinite(sg.deckA)) return; if (near(sg.a, P.p)) sg.deckA = P.y; if (near(sg.b, P.p)) sg.deckB = P.y; }));
  // 나란한 쌍굴: 두 굴 사이는 골짜기를 만들지 않고 평평하게 덮는다
  made.forEach((P) => made.forEach((Q) => { if (Q === P || Q.T.name !== P.T.name || P.u[0] * Q.u[0] + P.u[1] * Q.u[1] < 0.95) return; const [s, o] = local(P, ...Q.p); if (Math.abs(s) < 12 && Math.abs(o) < 60) P.twin = { side: Math.sign(o), d: Math.abs(o), dy: Q.y - P.y, ds: s }; }));
  // 덮개 길이는 쌍굴 사이 바닥까지 재어, 두 굴이 같은 길이로 끝나게 한다(길이가 다르면 가운데에 낭떠러지가 생긴다)
  made.forEach((P) => { if (P.twin) P.reach = coverReach(P.p, P.u, P.y, P.slope, P.T, groundRaw, P.twin); });
  made.filter((P) => P.twin).forEach((P) => made.forEach((Q) => { if (Q !== P && Q.twin && Math.hypot(Q.p[0] - P.p[0], Q.p[1] - P.p[1]) < 62) P.reach = Q.reach = Math.max(P.reach, Q.reach); }));
  // 날개벽이 굽은 바깥 길을 가로막지 않게, 쪽마다 길에 닿기 전까지만 세운다
  made.forEach((P) => { const rd = segs.filter((sg) => !sg.bore && !sg.deckA && Math.min(Math.hypot(sg.a[0] - P.p[0], sg.a[1] - P.p[1]), Math.hypot(sg.b[0] - P.p[0], sg.b[1] - P.p[1])) < 110).map((sg) => [polyline(sg), sg.width / 2 + 1.3]); P.wing = {}; for (const sd of [-1, 1]) { let l = 2; for (; l < 60; l += 2) { const o = sd * (P.T.half + LINING + 0.9), x = P.p[0] - P.u[0] * l + P.n[0] * o, z = P.p[1] - P.u[1] * l + P.n[1] * o; if (rd.some(([pl, h]) => pl.some((q, i) => i && segDist(x, z, pl[i - 1], q) < h))) break; } P.wing[sd] = l - 2; } });
  portals = made;
  portals.forEach((P) => { const r = P.reach + 40; P.x0 = P.p[0] - r; P.x1 = P.p[0] + r; P.z0 = P.p[1] - r; P.z1 = P.p[1] + r; });
  return tubes;
}
// 땅이 굴 천장보다 높아지는 곳까지가 흙 덮개 길이 — 그보다 안쪽은 원래 산이 덮는다
function coverReach(p, u, y, sl, T, groundRaw, twin) {
  const os = [-T.half - 2, -T.half / 2, 0, T.half / 2, T.half + 2]; let r = 10;
  if (twin) for (let a = T.half; a <= twin.d / 2; a += 4) os.push(a * twin.side);
  for (let s = 4; s < Math.min(T.L * 0.5, 170); s += 4) for (const o of os) if (groundRaw(p[0] + u[0] * s - u[1] * o, p[1] + u[1] * s + u[0] * o) < y + sl * s + CROWN + SHELL + 1.5) r = s + 4;
  return r + 24;
}
const segDist = (x, z, a, b) => { const dx = b[0] - a[0], dz = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(a[0] + dx * t - x, a[1] + dz * t - z); };
const local = (P, x, z) => { const dx = x - P.p[0], dz = z - P.p[1]; return [dx * P.u[0] + dz * P.u[1], dx * P.n[0] + dz * P.n[1]]; };
// 입구 뒤 흙 덮개 높이(없으면 -Infinity): 굴 천장 위를 덮고 양옆으로 비스듬히 내려온다
// 쌍굴이면 옆 굴까지 잇는 바닥이라, 두 굴의 값 가운데 큰 쪽을 쓰면 가운데에 턱이 안 생긴다
const frontOf = (tw, a) => FILL + (!tw ? 0 : Math.abs(a - tw.d / 2) < 4 ? Math.max(0, tw.ds) + 1.5 : a > tw.d / 2 ? tw.ds : 0);
function coverOf(P, s, o) {
  const a = Math.abs(o), tw = P.twin && o * P.twin.side > 0 ? P.twin : null;
  if (s < frontOf(tw, a) || s > P.reach) return -Infinity; // 옆 굴 쪽 절반은 옆 굴의 정면 벽 줄에서 시작한다
  const r = a - (tw ? tw.d : 0) - P.T.half - LINING - 1.5;
  const fall = r <= 0 ? 0 : r < 12 ? (r * r) / 32 : (r - 6) * 0.75; // 어깨는 둥글게
  return P.y + (tw ? (tw.dy * Math.min(a, tw.d)) / tw.d : 0) + P.slope * s + CROWN + SHELL + Math.min(1.5, Math.max(0, s) * 0.06) - fall - Math.max(0, s - P.reach + 24) * 0.7;
}
// 땅 높이에 얹는다 — rawTerrainY가 부른다(땅 메시·나무·캐릭터가 모두 따라간다)
export function boreGroundRaw(x, z, h) {
  for (const P of portals) {
    if (x < P.x0 || x > P.x1 || z < P.z0 || z > P.z1) continue;
    const [s, o] = local(P, x, z);
    const c = coverOf(P, s, o), d = Math.abs(h - c);
    if (c > -Infinity && inHill(x, z)) return h;
    h = Math.max(h, c) + (d < 6 ? ((6 - d) ** 2 / 24) * Math.max(0, Math.min(1, s / 8)) : 0); // 원래 비탈과 만나는 골도 부드럽게
  }
  return h;
}
const underModel = (P) => inHill(P.p[0] + P.u[0] * 9, P.p[1] + P.u[1] * 9); // 산 모델 밑으로 들어가는 굴인가
const boxOf = (q) => { const xs = q.map((v) => v[0]), zs = q.map((v) => v[1]); return [Math.min(...xs), Math.min(...zs), Math.max(...xs), Math.max(...zs)]; };
const rect = (P, s0, s1, h) => [[s0, -h], [s1, -h], [s1, h], [s0, h]].map(([s, o]) => [P.p[0] + P.u[0] * s + P.n[0] * o, P.p[1] + P.u[1] * s + P.n[1] * o]);
// 땅 메시를 뚫을 자리(정면 벽 두께 안)와, 촘촘히 나눌 자리
export const boreHoles = () => portals.map((P) => rect(P, -0.5, underModel(P) ? 9 : WALL_BACK - 0.4, P.T.half + LINING - 0.1));
export const boreFineBoxes = () => portals.map((P) => boxOf(rect(P, -3, P.reach + 4, P.T.half + 30)));
export function boreCovered(x, z) { // 흙을 덮어 높인 자리인가(땅 메시가 경계를 잘게 나누게)
  if (inHill(x, z)) return false;
  for (const P of portals) { if (x < P.x0 || x > P.x1 || z < P.z0 || z > P.z1) continue; const [s, o] = local(P, x, z); if (s >= frontOf(P.twin && o * P.twin.side > 0 ? P.twin : null, Math.abs(o)) && s < P.reach && Math.abs(o) < P.T.half + 28) return true; }
  return false;
}
export const boreSignature = () => portals.map((P) => [P.p, P.u, P.y, P.slope, P.reach, P.T.half]);

// 그 자리(높이 y)가 어느 굴 안인가 → { T, s, o, floor, ceil } — 카메라·안개용
export function boreAt(x, z, y) {
  for (const T of tubes) {
    if (x < T.x0 || x > T.x1 || z < T.z0 || z > T.z1) continue;
    const q = project(T, x, z);
    if (Math.abs(q.o) > T.half + 0.5 || q.s <= 0.5 || q.s >= T.L - 0.5) continue;
    const floor = T.y0 + ((T.y1 - T.y0) * q.s) / T.L;
    if (y < floor - 2 || y > floor + CROWN) continue;
    return { T, ...q, floor };
  }
  return null;
}
function project(T, x, z) {
  let best = { d: Infinity };
  for (let i = 0; i + 1 < T.pts.length; i++) {
    const [ax, az] = T.pts[i], ex = T.pts[i + 1][0] - ax, ez = T.pts[i + 1][1] - az, l = Math.hypot(ex, ez) || 1, ux = ex / l, uz = ez / l;
    const t = Math.max(0, Math.min(l, (x - ax) * ux + (z - az) * uz)), d = Math.hypot(x - ax - ux * t, z - az - uz * t);
    if (d < best.d) best = { d, s: T.cum[i] + t, o: -(x - ax) * uz + (z - az) * ux, ux, uz, px: ax + ux * t, pz: az + uz * t };
  }
  return best;
}
// 카메라를 굴 안으로: 벽·천장을 뚫고 나가지 않게 당긴다. [x, y, z](raw) → 고친 자리
export function clampToBore(B, x, y, z) {
  const q = project(B.T, x, z), lim = B.T.half - 0.7;
  if (q.s <= 0 || q.s >= B.T.L) return [x, Math.min(y, B.floor + CROWN - 0.8), z]; // 입구 밖으로 나온 카메라
  const o = Math.max(-lim, Math.min(lim, q.o)), fl = B.T.y0 + ((B.T.y1 - B.T.y0) * q.s) / B.T.L;
  return [q.px - q.uz * o, Math.min(y, fl + vaultY(o, B.T.half) - 0.7), q.pz + q.ux * o];
}

// ── 모양 ──
function canvasTex(THREE, w, h, draw, repeat = true) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}
function rng(seed) { return () => (seed = (seed * 16807) % 2147483647) / 2147483647; }
function wallTexture(THREE, style) { // 한 장 = 8 × 8 raw
  return canvasTex(THREE, 256, 256, (g, w, h) => {
    const r = rng(style.length * 7919 + 11);
    const base = { stone: [176, 170, 158], relief: [122, 118, 110], arch: [226, 225, 219], concrete: [166, 163, 155] }[style];
    const col = (k) => `rgb(${base.map((v) => Math.max(0, Math.min(255, v * k | 0))).join()})`;
    g.fillStyle = col(1); g.fillRect(0, 0, w, h);
    if (style === "stone" || style === "relief") { // 막힌줄눈 화강석
      const rh = style === "stone" ? 32 : 43;
      for (let y = 0, k = 0; y < h; y += rh, k++) for (let x = k % 2 ? -40 : 0; x < w; x += 80) { g.fillStyle = col(0.88 + r() * 0.22); g.fillRect(x + 1.5, y + 1.5, 77, rh - 3); }
      g.fillStyle = "rgba(0,0,0,.16)"; for (let i = 0; i < 9; i++) { const x = r() * w; g.fillRect(x, 0, 2 + r() * 7, h * (0.3 + r() * 0.7)); } // 물자국
    } else if (style === "concrete") { // 세로 골이 진 콘크리트와 거푸집 줄눈
      for (let x = 0; x < w; x += 16) { g.fillStyle = col(0.9 + r() * 0.06); g.fillRect(x, 0, 7, h); g.fillStyle = "rgba(0,0,0,.10)"; g.fillRect(x + 7, 0, 2, h); }
      g.fillStyle = col(1.04); g.fillRect(0, 0, w, 26); g.fillRect(0, 128, w, 22);
      g.fillStyle = "rgba(40,36,30,.13)"; for (let i = 0; i < 14; i++) g.fillRect(r() * w, 26, 2 + r() * 8, r() * h);
    } else { // 흰 판
      g.strokeStyle = "rgba(90,90,85,.35)"; g.lineWidth = 2; g.strokeRect(0, 0, w, h); g.strokeRect(0, h / 2, w, 1);
      g.fillStyle = "rgba(80,80,70,.08)"; for (let i = 0; i < 12; i++) g.fillRect(r() * w, 0, 2 + r() * 6, h * r());
    }
  });
}
const plateTexture = (THREE, name) => canvasTex(THREE, 512, 96, (g, w, h) => {
  g.fillStyle = "#1d2420"; g.fillRect(0, 0, w, h); g.strokeStyle = "#8d8a7c"; g.lineWidth = 6; g.strokeRect(3, 3, w - 6, h - 6);
  g.fillStyle = "#f1eddc"; g.textAlign = "center"; g.textBaseline = "middle"; let fs = 62; do { g.font = `bold ${fs}px "Noto Sans KR","Malgun Gothic",sans-serif`; fs -= 2; } while (g.measureText(name).width > w - 50 && fs > 16);
  g.fillText(name, w / 2, h / 2 + 3);
}, false);
const ledTexture = (THREE) => canvasTex(THREE, 512, 64, (g, w, h) => {
  g.fillStyle = "#0b0e0c"; g.fillRect(0, 0, w, h); g.textAlign = "center"; g.textBaseline = "middle"; g.font = 'bold 38px "Noto Sans KR","Malgun Gothic",sans-serif';
  g.fillStyle = "#43e06a"; g.fillText("터널 안  안전거리 유지", w / 2, h / 2 + 2);
}, false);
const liningTexture = (THREE) => canvasTex(THREE, 128, 256, (g, w, h) => { // 가로 8 raw(굴 길이), 세로 = 벽 밑에서 아치 꼭대기까지
  g.fillStyle = "#a9a59a"; g.fillRect(0, 0, w, h); // 천장 콘크리트
  const r = rng(5501); g.fillStyle = "rgba(60,54,44,.18)"; for (let i = 0; i < 16; i++) g.fillRect(r() * w, r() * h * 0.5, 2 + r() * 10, 20 + r() * 60);
  g.fillStyle = "rgba(0,0,0,.35)"; g.fillRect(0, 0, 2, h); // 시공 줄눈
  const top = h * 0.58; g.fillStyle = "#e9e7dd"; g.fillRect(0, top, w, h - top); // 흰 타일 벽
  g.strokeStyle = "rgba(120,118,108,.45)"; g.lineWidth = 1; for (let x = 0; x <= w; x += 16) { g.beginPath(); g.moveTo(x, top); g.lineTo(x, h); g.stroke(); } for (let y = top; y < h; y += 10) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  g.fillStyle = "#c9a33c"; g.fillRect(0, h * 0.72, w, 5); g.fillStyle = "#6b6a62"; g.fillRect(0, h - 12, w, 12);
});

export function buildBoreMeshes({ THREE, W, groundRaw, add }) {
  if (!tubes.length) return;
  const mats = {}, wallMat = (st) => (mats[st] ||= new THREE.MeshStandardMaterial({ map: wallTexture(THREE, st), roughness: 0.95, side: THREE.DoubleSide }));
  const lining = new THREE.MeshStandardMaterial({ map: liningTexture(THREE), emissive: 0xffffff, emissiveMap: null, emissiveIntensity: 0, roughness: 0.85, side: THREE.DoubleSide });
  lining.emissiveMap = lining.map; lining.emissiveIntensity = 0.42; // 늘 조명이 켜져 있어 밤에도 환하다
  const lampMat = new THREE.MeshBasicMaterial({ color: 0xfff3d2 }), darkMat = new THREE.MeshStandardMaterial({ color: 0x4a4d50, roughness: 0.7 }), capMat = new THREE.MeshStandardMaterial({ color: 0xb9b4a8, roughness: 0.95 });
  const exitMat = new THREE.MeshBasicMaterial({ color: 0x1faa55 }), hydMat = new THREE.MeshStandardMaterial({ color: 0xc23a2c, roughness: 0.6 });
  const mesh = (pos, uv, idx, mat, flags = {}) => {
    if (!idx.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos.map((v) => v * W), 3));
    if (uv) g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx); g.computeVertexNormals();
    const m = new THREE.Mesh(g, mat); m.receiveShadow = true; Object.assign(m.userData, { noConform: true, noTerrainTess: true }, flags); add(m);
    return m;
  };
  const bag = () => ({ pos: [], idx: [] });
  // 상자 하나(가운데 c, 세 축 절반 길이 벡터)
  const box = (b, c, X, Y, Z) => {
    const k = b.pos.length / 3;
    for (let i = 0; i < 8; i++) { const sx = i & 1 ? 1 : -1, sy = i & 2 ? 1 : -1, sz = i & 4 ? 1 : -1; b.pos.push(c[0] + X[0] * sx + Y[0] * sy + Z[0] * sz, c[1] + X[1] * sx + Y[1] * sy + Z[1] * sz, c[2] + X[2] * sx + Y[2] * sy + Z[2] * sz); }
    [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]].forEach(([p, q, r, s]) => b.idx.push(k + p, k + q, k + r, k + p, k + r, k + s));
  };
  for (const T of tubes) { // ① 굴 안
    const ring = []; // 단면: 왼벽 밑 → 아치 → 오른벽 밑
    const H = T.half; ring.push([-H, -0.3, 0], [-H, SPRING, 0.42]);
    for (let k = 1; k < 10; k++) { const a = Math.PI - (Math.PI * k) / 10; ring.push([H * Math.cos(a), SPRING + RISE * Math.sin(a), 0.42 + 0.58 * (k <= 5 ? k / 5 : (10 - k) / 5)]); }
    ring.push([H, SPRING, 0.42], [H, -0.3, 0]);
    const at = (s) => { let i = 0; while (i < T.cum.length - 2 && T.cum[i + 1] < s) i++; const t = (s - T.cum[i]) / (T.cum[i + 1] - T.cum[i] || 1), a = T.pts[i], b = T.pts[i + 1], u = unit(b[0] - a[0], b[1] - a[1]); return { x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, u, y: T.y0 + ((T.y1 - T.y0) * s) / T.L }; };
    for (let s0 = 0; s0 < T.L - 1; s0 += PIECE) { // 토막마다 메시 하나
      const s1 = Math.min(T.L, s0 + PIECE), n = Math.max(1, Math.ceil((s1 - s0) / 24)), pos = [], uv = [], idx = [];
      for (let k = 0; k <= n; k++) {
        const s = s0 + ((s1 - s0) * k) / n, q = at(s), nx = -q.u[1], nz = q.u[0];
        ring.forEach(([o, y, v]) => { pos.push(q.x + nx * o, q.y + y, q.z + nz * o); uv.push(s / 8, v); });
        if (k) for (let i = 0; i + 1 < ring.length; i++) { const a = (k - 1) * ring.length + i, b = a + ring.length; idx.push(a, a + 1, b, a + 1, b + 1, b); }
      }
      mesh(pos, uv, idx, lining);
      const lamp = bag(), dark = bag(), ex = bag(), hyd = bag();
      for (let s = s0 + 6; s < s1; s += 12) { // 천장 양쪽 등
        const q = at(s), n2 = [-q.u[1], q.u[0]];
        for (const sd of [-1, 1]) { const o = sd * H * 0.56, y = q.y + vaultY(o, H) - 0.35; box(lamp, [q.x + n2[0] * o, y, q.z + n2[1] * o], [q.u[0] * 2.4, 0, q.u[1] * 2.4], [0, 0.1, 0], [n2[0] * 0.28, 0, n2[1] * 0.28]); }
      }
      for (let s = Math.ceil(s0 / 170) * 170 + 80; s < s1; s += 170) { // 제트팬
        const q = at(s), n2 = [-q.u[1], q.u[0]];
        for (const o of [-1.7, 1.7]) box(dark, [q.x + n2[0] * o, q.y + CROWN - 1.5, q.z + n2[1] * o], [q.u[0] * 2.8, 0, q.u[1] * 2.8], [0, 0.65, 0], [n2[0] * 0.75, 0, n2[1] * 0.75]);
      }
      for (let s = Math.ceil(s0 / 78) * 78 + 39; s < s1; s += 78) { // 비상구 표시등·소화전(실제 50m마다)
        const q = at(s), n2 = [-q.u[1], q.u[0]], o = H - 0.12;
        box(ex, [q.x + n2[0] * o, q.y + 3.3, q.z + n2[1] * o], [q.u[0] * 0.8, 0, q.u[1] * 0.8], [0, 0.36, 0], [n2[0] * 0.1, 0, n2[1] * 0.1]);
        box(hyd, [q.x + n2[0] * o, q.y + 1.5, q.z + n2[1] * o], [q.u[0] * 0.6, 0, q.u[1] * 0.6], [0, 0.75, 0], [n2[0] * 0.16, 0, n2[1] * 0.16]);
      }
      [[lamp, lampMat], [dark, darkMat], [ex, exitMat], [hyd, hydMat]].forEach(([b, m]) => mesh(b.pos, null, b.idx, m, { noCollide: true }));
    }
  }
  const plates = {};
  for (const P of portals) buildPortal(P);

  function buildPortal(P) { // ② 정면 벽·날개벽·이름판
    const T = P.T, H = T.half, st = T.style, mat = wallMat(st), V = (s, o, y) => [P.p[0] + P.u[0] * s + P.n[0] * o, y, P.p[1] + P.u[1] * s + P.n[1] * o], gnd = (s, o) => { const q = V(s, o, 0); return groundRaw(q[0], q[2]); };
    // 정면 벽 윤곽: 뒤쪽 땅(흙 덮개 포함)보다 높게, 옆으로 가며 땅에 묻힐 때까지
    const hill = underModel(P);
    const edge = (sd) => {
      const out = []; let o = 0;
      const tw = P.twin && P.twin.side === sd ? P.twin : null;
      for (; o <= (tw ? tw.d / 2 + 3.2 : H + 24); o += 1.5) {
        const back = Math.max(gnd(WALL_BACK + 0.3, sd * o), tw ? gnd(Math.max(WALL_BACK, frontOf(tw, o)) + 1.2, sd * o) : -Infinity, hill ? gnd(9, sd * o) : -Infinity), front = gnd(hill ? -5 : -1, sd * o);
        let top = back + 0.9;
        if (o < H + 2.6) top = Math.max(top, P.y + CROWN + SHELL + 0.9);
        if (st === "arch") top = Math.max(back + 0.5, P.y + Math.sqrt(Math.max(0, (H + 5.5) ** 2 - o * o)) * 1.08 + 0.6);
        if (hill && !tw && o > H + 3 && inHill(...(([x, , z]) => [x, z])(V(-5, sd * o, 0)))) break; // 입구 앞까지 산 모델이 나온 자리
        out.push([sd * o, top, Math.min(back, front) - 1]);
        if (!tw && o > H + 3 && back - front < 1.6 && !(st === "arch" && o < H + 5.5)) break;
      }
      return out;
    };
    const R = edge(1), Lf = edge(-1).slice(1).reverse(), all = [...Lf, ...R];
    const sh = new THREE.Shape(); all.forEach(([o, t], i) => (i ? sh.lineTo(o, t - P.y) : sh.moveTo(o, t - P.y))); [...all].reverse().forEach(([o, , b]) => sh.lineTo(o, Math.min(b, P.y - 1) - P.y));
    const hole = new THREE.Path(); hole.moveTo(-H, -0.6); hole.lineTo(-H, SPRING); for (let k = 1; k < 16; k++) { const a = Math.PI - (Math.PI * k) / 16; hole.lineTo(H * Math.cos(a), SPRING + RISE * Math.sin(a)); } hole.lineTo(H, SPRING); hole.lineTo(H, -0.6); hole.closePath(); sh.holes.push(hole);
    const g = new THREE.ExtrudeGeometry(sh, { depth: WALL_BACK + WALL_FRONT, bevelEnabled: false, curveSegments: 1 });
    const pa = g.attributes.position, uva = g.attributes.uv;
    for (let i = 0; i < pa.count; i++) { const o = pa.getX(i), y = pa.getY(i), d = pa.getZ(i) - WALL_FRONT, q = V(d, o, P.y + y); uva.setXY(i, (o + d) / 8, y / 8); pa.setXYZ(i, q[0] * W, q[1] * W, q[2] * W); }
    g.clearGroups(); g.computeVertexNormals();
    const front = new THREE.Mesh(g, mat); front.castShadow = front.receiveShadow = true; Object.assign(front.userData, { noConform: true, noTerrainTess: true }); add(front);
    if (P.twin && P.twin.ds > 0.6) { // 쌍굴 입구가 앞뒤로 어긋난 만큼 가운데에 옆벽을 세워 흙을 막는다
      const side = { pos: [], uv: [], idx: [] }, o0 = P.twin.side * (P.twin.d / 2 + 0.3);
      for (const [o, k] of [[o0, 0], [o0 + P.twin.side * 1.2, 1]]) for (const s of [-WALL_FRONT, P.twin.ds + 1]) for (const top of [0, 1]) { side.pos.push(...V(s, o, top ? gnd(Math.max(WALL_BACK, s + 1), P.twin.side * (P.twin.d / 2 - 0.5)) + 0.9 : gnd(-1, o) - 1)); side.uv.push((s + k) / 8, top ? 1.5 : 0); }
      side.idx.push(0, 1, 2, 1, 3, 2, 4, 5, 6, 5, 7, 6, 1, 5, 3, 5, 7, 3, 0, 4, 1, 4, 5, 1);
      mesh(side.pos, side.uv, side.idx, mat);
    }
    // 입구 테두리(아치 돌)
    const rim = bag();
    for (let k = 0; k <= 16; k++) { const a = Math.PI - (Math.PI * k) / 16, o = (H + 0.45) * Math.cos(a), y = SPRING + (RISE + 0.45) * Math.sin(a), c = V(-WALL_FRONT - 0.12, o, P.y + y), tx = Math.sin(a), ty = -Math.cos(a) * (RISE / H); const l = Math.hypot(tx, ty) || 1; box(rim, c, [P.n[0] * (tx / l) * 0.95, (-ty / l) * -0.95, P.n[1] * (tx / l) * 0.95], [P.n[0] * (-ty / l) * 0.42, (tx / l) * 0.42 * 1, P.n[1] * (-ty / l) * 0.42], [P.u[0] * 0.25, 0, P.u[1] * 0.25]); }
    for (const sd of [-1, 1]) box(rim, V(-WALL_FRONT - 0.12, sd * (H + 0.45), P.y + SPRING / 2 - 0.2), [P.n[0] * 0.45, 0, P.n[1] * 0.45], [0, SPRING / 2 + 0.3, 0], [P.u[0] * 0.25, 0, P.u[1] * 0.25]);
    if (st === "relief") for (const sd of [-1, 1]) { const c = V(-WALL_FRONT - 0.1, sd * (H + 3.3), P.y + 4.6); box(rim, c, [P.n[0] * 1.7, 0, P.n[1] * 1.7], [0, 2.9, 0], [P.u[0] * 0.2, 0, P.u[1] * 0.2]); } // 양옆 부조 판
    mesh(rim.pos, null, rim.idx, capMat, { noCollide: true });
    // 날개벽: 입구에서 바깥으로, 옆 비탈보다 조금 높게 시작해 낮아진다
    const wing = { pos: [], uv: [], idx: [] }, cap = bag(), wl = st === "arch" ? 46 : st === "stone" ? 42 : 30, off = H + LINING + 0.6, hi = st === "arch" ? 11 : st === "stone" ? 10.5 : 9;
    for (const sd of [-1, 1]) {
      const len = Math.min(wl, P.wing[sd]); let run = [];
      const flush = () => {
        if (run.length > 1) run.forEach(([s, o, b, t], i) => {
          const a = wing.pos.length / 3, lean = (t - b) * 0.08;
          [[o, b], [o + sd * lean, t], [o + sd * (lean + 0.7), t], [o + sd * (lean + 0.7), b]].forEach(([oo, y]) => { const q = V(s, oo, y); wing.pos.push(...q); wing.uv.push(s / 8, (y - P.y) / 8); });
          if (i) for (let k = 0; k < 3; k++) { const p = a - 4 + k; wing.idx.push(p, p + 1, a + k, p + 1, a + k + 1, a + k); }
          if (i === run.length - 1 || !i) wing.idx.push(a, a + 1, a + 2, a, a + 2, a + 3);
        });
        run = [];
      };
      for (let s = -WALL_FRONT + 0.1; s >= -len; s -= Math.min(3, len / 3)) {
        const base = gnd(s, sd * (off - 1.2)), side = gnd(s, sd * (off + 2.5)), fade = 1 + s / len, t = Math.max(side + 0.7, base + hi * Math.pow(Math.max(0, fade), 1.15));
        const gap = nearOther(P, s, sd * off);
        if (t - base < 0.5 || gap) { flush(); continue; }
        run.push([s, sd * off, Math.min(base, side) - 0.8, t]);
      }
      flush();
    }
    mesh(wing.pos, wing.uv, wing.idx, mat);
    // 이름판 + 전광판
    const pw = Math.min(H * 1.7, 11), py = P.y + CROWN + (st === "arch" ? 2.8 : 1.25), pm = (plates[T.name] ||= new THREE.MeshStandardMaterial({ map: plateTexture(THREE, T.name), roughness: 0.6, emissive: 0xffffff, emissiveMap: plateTexture(THREE, T.name), emissiveIntensity: 0.25 }));
    const quad = (o0, y, w2, h2, s, m) => { const q = [[1, -1], [-1, -1], [-1, 1], [1, 1]].map(([a, b]) => V(s, o0 + a * w2, y + b * h2)); mesh(q.flat(), [1, 0, 0, 0, 0, 1, 1, 1], [0, 2, 1, 0, 3, 2], m, { noCollide: true }); };
    quad(0, py, pw / 2, (pw / 2) * (96 / 512), -WALL_FRONT - 0.5, pm); // 바깥에서 볼 때 글자가 바로 보이게 n의 반대가 오른쪽
    plates.led ||= new THREE.MeshBasicMaterial({ map: ledTexture(THREE) });
    quad(0, P.y + CROWN - 1.1, H * 0.62, H * 0.62 * (64 / 512), -WALL_FRONT - 0.3, plates.led);
  }
  // 날개벽 자리가 옆 굴의 길 위인가(쌍굴 사이가 좁을 때)
  function nearOther(P, s, o) {
    const x = P.p[0] + P.u[0] * s + P.n[0] * o, z = P.p[1] + P.u[1] * s + P.n[1] * o;
    return portals.some((Q) => { if (Q === P) return false; const [s2, o2] = local(Q, x, z); return s2 < 0 && s2 > -60 && Math.abs(o2) < Q.T.half + 0.9; });
  }
}
