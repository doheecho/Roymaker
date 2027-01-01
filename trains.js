// ── 🚆 서울 지하철 · KTX 열차 운행 시스템 (neighborhood3d.js에서 사용) ──
// - map_data.js의 RAILWAYS(railPlans)와 railway.js의 역 선로 앵커(RAIL_ANCHORS)를 읽어
//   역 구내(왕십리역·서울역 등)를 통과하는 연속 선로(코리더)로 자동 연결한다.
// - 맵 에디터에서 새 선로를 그리면 별도 설정 없이도 자동으로 서울 지하철·KTX가 달린다.
// - 각 차량은 앞·뒤 대차(bogie) 두 점을 선로 곡선 위에서 따로 샘플링해 곡선과 경사를 부드럽게 따른다.
// - 멀리 있는 열차는 위치 값(s)만 갱신하고 장면에서 빼 두며, 모델 파일도 가까워질 때 처음 받는다.
// - 가까운 칸은 자세한 모델, 먼 칸은 가벼운 모델(Far_i)로 그린다.
// - 역 승강장 도착 시 플랫폼 방향 출입문이 슬라이딩으로 열리고, 승강장 안내 팝업·탑승/하차·
//   차량 지붕 위 탑승(루프 라이딩)·출발 시 다음 역 안내방송 연동을 제공한다.

import { RAIL_TOP, railSide, railTrackSpan, filterActiveSimpleStations, railServes, metroLineOf } from "./railway.js?v=20270317a";

// ── 열차 모델: trains/*.glb (원본 → tools/make_trains.mjs로 줄인 것. models/에 두면 자동 최적화가 칸을 합쳐 버리므로 따로 둔다) ──
//   Car_i(칸) · Car_i_Bogie_Front/Rear(대차) · Coupler_k_Rib_r(연결부 주름막) · Far_i(멀리서 쓰는 가벼운 칸) · extras.layout(편성 치수, m)
const TRAIN_ASSET_VERSION = "20261228a";
// 모델은 실제 크기(m)다. 선로 궤간(2.1)이 실제(1.435)의 약 1.463배라 열차도 똑같이 키워야 바퀴가 레일에 맞는다.
export const TRAIN_MODEL_SCALE = 2.1 / 1.435;
const MODEL_SCALE = TRAIN_MODEL_SCALE;
const WIRE_H_ABOVE_RAIL = 7.4 - RAIL_TOP; // 전차선 높이(railway.js) — 팬터그래프를 여기에 맞춰 접는다
const PANTO_TOP = 4.98; // 모델 팬터그래프 끝 높이(m)
const LOAD_AHEAD = 260; // 보이기 시작하는 거리보다 이만큼(raw m) 일찍 모델을 받아 둔다
const COARSE = typeof matchMedia === "function" && matchMedia("(pointer: coarse)").matches; // 폰·태블릿
const NEAR_R = COARSE ? 95 : 150; // 이보다 가까운 칸만 자세한 모델(raw m)
const PALETTE_N = 64, PALETTE_WINDOW = 51; // 색상표 그림에서 객실 유리 칸 번호 — 밤에 창문만 켠다

// ── 실제 열차처럼 달리기 ── 힘은 천천히 들어가고 천천히 빠진다(가가속도 제한), 빨라질수록 덜 밀리고, 설 때는 끝에서 살며시 멎는다
const TRAIN_ACCEL = 6.2; // raw m/s² 출발할 때 미는 힘
const TRAIN_DECEL = 6.4; // raw m/s² 역에 설 때 제동
const TRAIN_JERK = 5.5; // raw m/s³ 힘이 바뀌는 빠르기
const CURVE_ACCEL = 4.6; // raw m/s² 굽은 길에서 견디는 옆힘 → 급한 굽이일수록 천천히
const ARRIVE_HOLD = 0.7, DEPART_HOLD = 0.9; // 멎고 나서 문이 열릴 때까지, 문이 닫히고 나서 움직일 때까지(초)
// 역까지 dist 남았을 때 낼 수 있는 속도: 마지막 6raw는 멈춤 충격이 없게 더 부드럽게
const stopSpeed = (dist, b = TRAIN_DECEL * 0.92) => { const d = Math.max(0, dist), d0 = 6; return d > d0 ? Math.sqrt(2 * b * (d - d0 * 0.25)) : Math.sqrt(1.5 * b * d0) * Math.pow(d / d0, 2 / 3); };
// 선로의 굽이(부호 있는 곡률)와 그에 맞춘 제한 속도를 10raw마다 미리 재어 둔다
function curveProfile(cor) {
  if (cor.curve) return cor.curve;
  const ds = 10, n = Math.max(2, Math.ceil(cor.total / ds) + 1), k = new Float32Array(n), v = new Float32Array(n);
  for (let i = 0; i < n; i++) { const s = Math.min(cor.total - 15, Math.max(15, i * ds)), a = corridorTangentAt(cor, s - 13, 1), b = corridorTangentAt(cor, s + 13, 1); k[i] = Math.asin(Math.max(-1, Math.min(1, a.x * b.z - a.z * b.x))) / 26; }
  const sm = k.map((_, i) => (k[Math.max(0, i - 1)] + 2 * k[i] + k[Math.min(n - 1, i + 1)]) / 4);
  for (let i = 0; i < n; i++) { let m = 0; for (let j = Math.max(0, i - 7); j <= Math.min(n - 1, i + 7); j++) m = Math.max(m, Math.abs(sm[j])); v[i] = Math.max(17, Math.sqrt(CURVE_ACCEL / Math.max(1e-5, m))); } // 편성 앞뒤(±70)까지 굽이를 벗어나야 다시 빨라진다
  const f = v.slice(), r = v.slice(), b2 = 2 * TRAIN_DECEL * 0.6 * ds;
  for (let i = n - 2; i >= 0; i--) f[i] = Math.min(f[i], Math.sqrt(f[i + 1] * f[i + 1] + b2)); for (let i = 1; i < n; i++) r[i] = Math.min(r[i], Math.sqrt(r[i - 1] * r[i - 1] + b2));
  return (cor.curve = { ds, n, k: sm, f, r });
}
const curveAt = (cor, s, key) => { const c = curveProfile(cor), t = Math.max(0, Math.min(c.n - 1.001, s / c.ds)), i = t | 0; return c[key][i] + (c[key][i + 1] - c[key][i]) * (t - i); };
const DOOR_SPEED = 1.15; // 문 열림/닫힘 속도 (0→1 약 0.87초)

// 역별 구내 선로(routeIdx)의 기본 승강장 방향 (역 모델 route의 남→북 기본 진행방향 기준)
// 런타임에서 역 GLB가 불러와지면 probePlatformY로 실제 승강장 바닥을 다시 확인한다.
const STATION_ROUTE_PLATFORM_SIDE = {
  왕십리역: ["left", "right", "left", "right", "left", "right"],
  서울역: ["left", "right", "right", "right", "left", "left"],
  응봉역: ["left", "right"],
  한남역: ["left", "right"],
};
// 서는 열차가 정해진 역(적히지 않은 역은 모든 열차가 선다) — 중간역(응봉·한남·서빙고·이촌·남영)은 전동차만 서고 KTX·ITX-청춘은 통과한다
const STATION_STOPS_ONLY = {
  응봉역: ["gj"],
  옥수역: ["gj", "line3"],
  한남역: ["gj"],
  서빙고역: ["gj"],
  이촌역: ["gj"],
  남영역: ["line1", "line1k"], // 1호선 급행(line1x·line1kx)·KTX는 지나간다
};
// st.only = 그 선로에만 정한 것(용산역 1·2번 타는 곳 = 경의중앙선·ITX-청춘, railway.js routes의 only)
// 안내방송만 나오는 역(건물·승강장 없음): 청량리역 북쪽 선로를 따라 경의중앙선이 잠깐 섰다 간다(문은 안 열린다). 마지막 역에서 타고 있던 열차는 건너편 선로로 돌아온다
const VIRTUAL_STATIONS = [["회기역", 4596, -6046], ["외대앞역", 5418, -7194], ["신이문역", 5944, -8185], ["석계역", 5704, -10453], ["광운대역", 5171, -11989], ["월계역", 4765, -13642], ["녹천역", 3737, -15624], ["창동역", 3201, -17112]];
const stopsAt = (presetKey, st) => (!st.only || st.only.includes(presetKey)) && (!STATION_STOPS_ONLY[st.name] || STATION_STOPS_ONLY[st.name].includes(presetKey));

function flipSide(side) { return side === "left" ? "right" : "left"; }

// ── 선로 추출 + 역 구내 자동 관통 + 구간 이어 붙이기 ──
function dist2(a, b) { return Math.hypot(a.x - b.x, a.z - b.z); }

// 꺾은선 P에서 q와 가장 가까운 자리(out = 양 끝 바깥)
const nearOn = (P, q) => {
    let b = null;
    for (let i = 0; i < P.length - 1; i++) {
      const a = P[i], c = P[i + 1], dx = c.x - a.x, dz = c.z - a.z, l2 = dx * dx + dz * dz || 1, u = ((q.x - a.x) * dx + (q.z - a.z) * dz) / l2;
      if ((i === 0 && u < 0) || (i === P.length - 2 && u > 1)) { if (!b) b = { d: Infinity }; }
      const t = Math.max(0, Math.min(1, u)), x = a.x + dx * t, z = a.z + dz * t, d = Math.hypot(q.x - x, q.z - z);
      if (!b || d < b.d) b = { d, x, z, y: a.y + (c.y - a.y) * t, i, t, out: (i === 0 && u < 0) || (i === P.length - 2 && u > 1) };
    }
    return b;
  };
// 역에서 옆 선로로 드나드는 열차가 지나는 길: 본선(cor.pts)에서 그 역 언저리만 옆 선로로 바꾼 것(거리 cum은 본선과 같다)
function sidePath(cor, list) {
  if (!list.length) return cor;
  const key = list.map((d) => cor.sides.indexOf(d)).join(), C = cor.pathCache || (cor.pathCache = {});
  if (!C[key]) { const pts = cor.pts.map((p) => p); list.forEach((d) => d.ov.forEach((q, i) => { pts[i] = q; })); C[key] = { pts, cum: cor.cum, total: cor.total }; }
  return C[key];
}
const trainPath = (cor, key) => sidePath(cor, (cor.sides || []).filter((d) => stopsAt(key, d.st)));

// 본선에서 갈라져 승강장에서 끝나는 노선(수인분당선 왕십리 → 청량리역 1번 타는 곳): 왕십리역의 짧은 선로 두 줄을 본선 두 줄로 이어
// 올라가는 길 N과 내려오는 길 S를 만든다(둘 다 +방향으로만 달리고, 끝에서 서로 바꿔 탄다 = mate).
// share = 본선과 같이 쓰는 구간 { cor, s0·s1 = 내 거리, m0·m1 = 본선 거리 }, block = 건너가는 동안 통째로 막는 구간
function addBranch(cors, b) {
  const P0 = b.pts[0], S = (c, h) => c.cum[h.i] + (c.cum[h.i + 1] - c.cum[h.i]) * h.t, ez = (t) => t * t * (3 - 2 * t), pt = (c, m) => sampleCorridor(c, m, { x: 0, y: 0, z: 0 });
  const mains = cors.filter((c) => c.total > 3000 && !c.parked).map((c) => ({ c, h: nearOn(c.pts, P0) })).filter((q) => q.h.d < 9).sort((u, v) => u.h.d - v.h.d);
  if (mains.length < 2) return;
  const [W, E] = mains.map((q) => ({ c: q.c, m: S(q.c, q.h) }));
  const side = (L) => { // 그 본선에 끝이 붙는 짧은 선로
    let best = null;
    for (const c of cors) { if (c.total > 3000 || c.parked || !c.stops.length) continue; for (const end of [0, 1]) { const h = nearOn(L.c.pts, c.pts[end ? c.pts.length - 1 : 0]); if (h.d < 8 && (!best || h.d < best.h.d)) best = { c, end, h }; } }
    return best && { ...best, m: S(L.c, best.h) };
  };
  const xw = side(W), xe = side(E);
  if (!xw || !xe || xw.c === xe.c) return;
  const len = (p) => { let l = 0; for (let i = 1; i < p.length; i++) l += dist2(p[i - 1], p[i]); return l; };
  const build = (L, x, cross) => { // 남 → 북
    const sg = L.m > x.m ? 1 : -1, pts = (x.end ? x.c.pts : [...x.c.pts].reverse()).map((p) => ({ ...p })), off = (() => { const a = pts[pts.length - 1], q = pt(L.c, x.m); return { x: a.x - q.x, y: a.y - q.y, z: a.z - q.z }; })(), join = len(pts), stop = L.m - (cross ? 110 * sg : 0);
    for (let m = x.m + 6 * sg; (stop - m) * sg > 3; m += 6 * sg) { const q = pt(L.c, m), k = 1 - ez(Math.min(1, Math.abs(m - x.m) / 60)); pts.push({ x: q.x + off.x * k, y: q.y + off.y * k, z: q.z + off.z * k }); }
    if (cross) { const q = pt(L.c, L.m); for (let i = 0; i < 18; i++) { const a = pt(L.c, stop + (110 * sg * i) / 18), k = ez(i / 18); pts.push({ x: a.x + (P0.x - q.x) * k, y: a.y + (P0.y - q.y) * k, z: a.z + (P0.z - q.z) * k }); } }
    const at = len(pts) + dist2(pts[pts.length - 1], P0); b.pts.forEach((p) => pts.push({ ...p }));
    const stops = x.c.stops.map((st) => (x.end ? { ...st } : { ...st, s: x.c.total - st.s, platformSideFwd: flipSide(st.platformSideFwd) }));
    return { pts, join, at, sg, stops, total: len(pts) };
  };
  let div = 0; for (let i = 1; i < b.pts.length && nearOn(W.c.pts, b.pts[i]).d < 7; i++) div += dist2(b.pts[i - 1], b.pts[i]);
  const up = build(W, xw, false), dn = build(E, xe, true), T = dn.total;
  const mk = (pts, stops, extra) => { const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + dist2(pts[i - 1], pts[i])); return { id: 0, pts, cum, total: cum[cum.length - 1], stops: stops.sort((u, v) => u.s - v.s), names: [...xw.c.names, `${b.name} ${b.key}`], stations: ["왕십리역", b.name], termStart: false, termEnd: false, branch: b.key, ...extra }; };
  const N = mk(up.pts, [...up.stops, { s: up.at + b.total * b.stopFrac, name: b.name, placeId: b.placeId, routeIdx: b.routeIdx, dwell: 12, terminal: true, platformSideFwd: b.side, probedSide: true, only: b.only }], { share: [{ cor: W.c, s0: up.join, s1: up.at + div, m0: xw.m, m1: W.m + div * up.sg }] });
  const Sx = mk([...dn.pts].reverse(), dn.stops.map((st) => ({ ...st, s: T - st.s, platformSideFwd: flipSide(st.platformSideFwd) })), { share: [{ cor: E.c, s0: T - (dn.at - 40), s1: T - dn.join, m0: E.m - 40 * dn.sg, m1: xe.m }, { cor: W.c, block: true, s0: T - (dn.at + div), s1: T - (dn.at - 120), m0: W.m + div * up.sg, m1: W.m - 130 * up.sg }] });
  N.mate = Sx; Sx.mate = N;
  for (const c of [xw.c, xe.c]) cors.splice(cors.indexOf(c), 1);
  cors.push(N, Sx); cors.forEach((c, i) => { c.id = i; });
}

function buildPolylinesAndStitch(railPlans, anchors, places, simpleStations = []) {
  const placeById = new Map((places || []).map((p) => [p.id, p]));
  const rawSegs = [];
  const sidings = [], sidingStubs = [], branches = []; // 대피선(역 안 바깥 선로)과 그 선로가 본선으로 붙는 도막

  // 1) railPlans의 각 선로 트랙을 3D 점열(raw 좌표, 레일 윗면 높이)로 꺼낸다
  const anchorHeight = new Map();
  (railPlans || []).forEach(({ plan }) => {
    const { r, L, y, n } = plan;
    if (!L || n < 2) return;
    const nT = L.secs[0]?.off?.length || 0;
    if (L.anchorA) anchorHeight.set(L.anchorA, y[0] + RAIL_TOP);
    if (L.anchorB) anchorHeight.set(L.anchorB, y[n - 1] + RAIL_TOP);
    const mg = L.merge && L.anchorA?.routes?.some((q) => q.siding) ? L.merge : null; // 대피선이 있는 역(옥수역)에서 모이는 선로
    for (let t = 0; t < nT; t++) {
      if (mg && (t < mg.i0 || t >= mg.i0 + mg.nMin)) { // 바깥 두 줄은 따로 도는 선로가 아니라 본선에서 갈라지는 대피선이다(아래 3)
        const pts = [];
        for (let i = 0; i < n && (!L.secs[i].live || L.secs[i].live[t]); i++) { const [x, z] = railSide(L.line[i], L.secs[i].off[t]); pts.push({ x, y: y[i] + RAIL_TOP, z }); }
        sidingStubs.push(pts);
        continue;
      }
      const [first, last] = railTrackSpan(L, t); // 합류·분기 선로는 옆 선로와 떨어진 구간만
      if (last - first < 1) continue;
      const pts = [];
      for (let i = first; i <= last; i++) {
        const [x, z] = railSide(L.line[i], L.secs[i].off[t]);
        pts.push({ x, y: y[i] + RAIL_TOP, z });
      }
      rawSegs.push({
        pts,
        stops: [],
        meta: { railName: r.name || "", trackIdx: t, nTracks: nT, isConnector: (r.name || "").includes("연결") || (r.name || "").includes("경원") },
      });
    }
  });

  // 2) 역(왕십리역·서울역 등)의 남·북 앵커 사이를 역 구내 선로로 자동 연결(+ 정차 지점)
  const byPlace = new Map();
  (anchors || []).forEach((a) => {
    if (!byPlace.has(a.placeId)) byPlace.set(a.placeId, []);
    byPlace.get(a.placeId).push(a);
  });
  byPlace.forEach((list, pid) => {
    if (list.length < 2) return;
    const [A, B] = list;
    const place = placeById.get(pid);
    const stName = place?.name || "역";
    const yA = anchorHeight.get(A);
    const yB = anchorHeight.get(B);
    if (yA == null && yB == null) return;
    const hA = yA ?? yB, hB = yB ?? yA;

    // A → B 축의 수직 방향으로 선로를 정렬해 엇갈림 없이 1:1 짝짓기
    const ax = B.x - A.x, az = B.z - A.z, al = Math.hypot(ax, az) || 1;
    const nx = -az / al, nz = ax / al; // 수직(가로) 축
    const lat = (pt) => (pt[0] - A.x) * nx + (pt[1] - A.z) * nz;
    const ta = A.tracks.map((pt, i) => ({ pt, l: lat(pt), i })).sort((u, v) => u.l - v.l);
    const tb = B.tracks.map((pt, i) => ({ pt, l: lat(pt), i })).sort((u, v) => u.l - v.l);

    const sideTable = STATION_ROUTE_PLATFORM_SIDE[stName] || [];
    const makeBridge = (p0, y0, p1, y1, stopFrac, dwell, isTerminalStub = false, routeIdx = 0) => {
      const dist = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]);
      const steps = Math.max(8, Math.round(dist / 12));
      const pts = [];
      for (let k = 0; k <= steps; k++) {
        const t = k / steps;
        pts.push({ x: p0[0] + (p1[0] - p0[0]) * t, y: y0 + (y1 - y0) * t, z: p0[1] + (p1[1] - p0[1]) * t });
      }
      const platformSideFwd = sideTable[routeIdx] || (routeIdx % 2 === 0 ? "left" : "right");
      rawSegs.push({
        pts,
        stops: [{ frac: stopFrac, name: stName, placeId: pid, routeIdx, dwell, terminal: isTerminalStub, platformSideFwd }],
        meta: { railName: `${stName} 구내`, isStation: true, stationName: stName, terminalEnd: isTerminalStub },
      });
    };

    // 역 안에 서 있는 열차 자리(용산역 8·12번 타는 곳): 다른 선로와 잇지 않는다
    (A.parked || []).forEach((k) => {
      const n = Math.max(2, Math.round(Math.hypot(k.b[0] - k.a[0], k.b[1] - k.a[1]) / 12)), pts = [];
      for (let i = 0; i <= n; i++) pts.push({ x: k.a[0] + ((k.b[0] - k.a[0]) * i) / n, y: hA + ((hB - hA) * i) / n, z: k.a[1] + ((k.b[1] - k.a[1]) * i) / n });
      rawSegs.push({ pts, stops: [], meta: { railName: `${stName} 유치선`, parked: k.key } });
    });
    if (A.routes?.length) {
      // 역 모델의 레일을 따라간다 — 곧게 이으면 굽은 승강장을 뚫고 지나간다
      A.routes.forEach((r, routeIdx) => {
        const P = r.path, end = r.to === null, cum = [0];
        for (let i = 1; i < P.length; i++) cum.push(cum[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
        const total = cum[cum.length - 1], yEnd = end ? hA : hB, pts = [];
        // 점 사이를 6m쯤으로 나눈다(대차 방향이 부드럽게 바뀌게)
        for (let i = 0; i < P.length - 1; i++) {
          const m = Math.max(1, Math.round((cum[i + 1] - cum[i]) / 6));
          for (let k = i ? 1 : 0; k <= m; k++) { const t = k / m, s = cum[i] + (cum[i + 1] - cum[i]) * t; pts.push({ x: P[i][0] + (P[i + 1][0] - P[i][0]) * t, y: hA + ((yEnd - hA) * s) / total, z: P[i][1] + (P[i + 1][1] - P[i][1]) * t }); }
        }
        if (r.branch) { branches.push({ pts, total, key: r.branch, name: stName, placeId: pid, routeIdx, side: r.side, only: r.only, stopFrac: r.stopFrac }); return; } // 본선에서 갈라져 승강장에서 끝나는 선로(청량리역 1번 타는 곳)
        if (r.loop) { sidings.push({ pts, loop: true, name: stName, placeId: pid, routeIdx, side: r.side, only: r.only, psd: r.psd, stopFrac: r.stopFrac ?? 0.5 }); return; } // 본선에서 갈라졌다 다시 붙는 선로(청량리역 3·6번 타는 곳)
        if (r.siding) { sidings.push({ pts, name: stName, placeId: pid, routeIdx, side: r.side || "left" }); return; }
        const platformSideFwd = r.side || sideTable[routeIdx] || (routeIdx % 2 === 0 ? "left" : "right");
        rawSegs.push({
          pts,
          // pass = 승강장이 없는 통과 선로(옥수역 안쪽 KTX·ITX 선) — 서지 않고 지나간다. 끝나는 선로는 가장 긴 편성(약 285m)이 다 들어가고 조금 남는 자리에 선다
          stops: r.pass ? [] : [{ frac: r.stopFrac ?? (end ? Math.max(0.5, 1 - 185 / total) : 0.5), name: stName, placeId: pid, routeIdx, dwell: end ? 10 : 7.5, terminal: end, platformSideFwd, only: r.only, psd: r.psd }],
          meta: { railName: `${stName} 구내`, isStation: true, stationName: stName, terminalEnd: end },
        });
      });
    } else if (ta.length === tb.length) {
      for (let i = 0; i < ta.length; i++) {
        makeBridge(ta[i].pt, hA, tb[i].pt, hB, 0.5, 7.5, false, i);
      }
    } else {
      // 서울역처럼 남쪽 6선 ↔ 북쪽 3선: 작은 쪽을 가장 가까운 가로 위치에 1:1 직결, 나머지는 역 승강장 종착 선로로
      const small = ta.length < tb.length ? ta : tb;
      const big = ta.length < tb.length ? tb : ta;
      const smallY = ta.length < tb.length ? hA : hB;
      const bigY = ta.length < tb.length ? hB : hA;
      const usedBig = new Set();
      let rIdx = 0;
      small.forEach((sObj) => {
        let bestJ = -1, bestD = Infinity;
        big.forEach((bObj, j) => {
          if (usedBig.has(j)) return;
          const d = Math.abs(bObj.l - sObj.l);
          if (d < bestD) { bestD = d; bestJ = j; }
        });
        if (bestJ >= 0) {
          usedBig.add(bestJ);
          makeBridge(big[bestJ].pt, bigY, sObj.pt, smallY, 0.48, 8.5, false, rIdx++);
        }
      });
      // 종착 승강장 선로(예: 서울역 KTX 시종착 홈) — 앵커에서 역 중심 방향으로 56%까지 들어와 정차·출발
      const smallMid = [small.reduce((s, o) => s + o.pt[0], 0) / small.length, small.reduce((s, o) => s + o.pt[1], 0) / small.length];
      const bigMid = [big.reduce((s, o) => s + o.pt[0], 0) / big.length, big.reduce((s, o) => s + o.pt[1], 0) / big.length];
      const vx = smallMid[0] - bigMid[0], vz = smallMid[1] - bigMid[1];
      big.forEach((bObj, j) => {
        if (usedBig.has(j)) return;
        const pEnd = [bObj.pt[0] + vx * 0.56, bObj.pt[1] + vz * 0.56];
        const yEnd = bigY + (smallY - bigY) * 0.56;
        makeBridge(bObj.pt, bigY, pEnd, yEnd, 0.78, 10.0, true, rIdx++);
      });
    }
  });

  // 3) 끝점이 맞닿고 방향이 이어지는 선로 조각들을 하나의 긴 코리더로 이어 붙인다
  const segs = rawSegs.map((s) => {
    const cum = [0];
    for (let i = 1; i < s.pts.length; i++) cum.push(cum[i - 1] + dist2(s.pts[i - 1], s.pts[i]));
    const len = cum[cum.length - 1];
    return {
      pts: s.pts,
      stops: s.stops.map((st) => ({
        s: st.frac * len,
        name: st.name,
        placeId: st.placeId ?? null,
        routeIdx: st.routeIdx ?? 0,
        dwell: st.dwell,
        terminal: !!st.terminal,
        platformSideFwd: st.platformSideFwd || "left",
        probedSide: false,
        only: st.only, psd: st.psd,
      })),
      names: new Set(s.meta.railName ? [s.meta.railName] : []),
      stations: new Set(s.meta.stationName ? [s.meta.stationName] : []),
      termStart: false,
      termEnd: !!s.meta.terminalEnd,
      meta: s.meta,
      len,
    };
  });

  const endTangent = (pts, atEnd) => {
    const n = pts.length;
    const a = atEnd ? pts[Math.max(0, n - 3)] : pts[Math.min(n - 1, 2)];
    const b = atEnd ? pts[n - 1] : pts[0];
    const l = Math.hypot(b.x - a.x, b.z - a.z) || 1;
    return [(b.x - a.x) / l, (b.z - a.z) / l];
  };

  const reverseSeg = (seg) => {
    seg.pts.reverse();
    seg.stops.forEach((st) => {
      st.s = seg.len - st.s;
      st.platformSideFwd = flipSide(st.platformSideFwd);
    });
    seg.stops.reverse();
    const tmp = seg.termStart;
    seg.termStart = seg.termEnd;
    seg.termEnd = tmp;
  };

  const JOIN_TOL = 6.5; // raw m
  let merged = true;
  while (merged) {
    merged = false;
    let bestPair = null;
    for (let i = 0; i < segs.length; i++) {
      for (let j = i + 1; j < segs.length; j++) {
        const A = segs[i], B = segs[j];
        if (A.meta.parked || B.meta.parked) continue;
        const combos = [
          { aEnd: true, bEnd: false, pA: A.pts[A.pts.length - 1], pB: B.pts[0] },
          { aEnd: true, bEnd: true, pA: A.pts[A.pts.length - 1], pB: B.pts[B.pts.length - 1] },
          { aEnd: false, bEnd: false, pA: A.pts[0], pB: B.pts[0] },
          { aEnd: false, bEnd: true, pA: A.pts[0], pB: B.pts[B.pts.length - 1] },
        ];
        for (const c of combos) {
          const d = dist2(c.pA, c.pB);
          if (d > JOIN_TOL || (bestPair && d >= bestPair.d)) continue;
          const tA = endTangent(A.pts, c.aEnd);
          const tB = endTangent(B.pts, c.bEnd);
          // 서로 마주 보며 이어져야 하므로 바깥쪽 법선끼리 반대(dot < -0.62)
          const dot = tA[0] * tB[0] + tA[1] * tB[1];
          if (dot < -0.62) bestPair = { i, j, ...c, d };
        }
      }
    }
    if (!bestPair) break;
    const A = segs[bestPair.i], B = segs[bestPair.j];
    if (!bestPair.aEnd) reverseSeg(A);
    if (bestPair.bEnd) reverseSeg(B);
    // 이음매 높이 차이를 양쪽 ±28m에 걸쳐 부드럽게 맞춘다
    const yA = A.pts[A.pts.length - 1].y, yB = B.pts[0].y, dy = yB - yA;
    if (Math.abs(dy) > 0.01) {
      const midY = (yA + yB) * 0.5;
      let acc = 0;
      for (let k = A.pts.length - 1; k >= 0 && acc < 32; k--) {
        if (k < A.pts.length - 1) acc += dist2(A.pts[k], A.pts[k + 1]);
        const w = Math.max(0, 1 - acc / 32);
        A.pts[k].y += (midY - yA) * (w * w * (3 - 2 * w));
      }
      acc = 0;
      for (let k = 0; k < B.pts.length && acc < 32; k++) {
        if (k > 0) acc += dist2(B.pts[k - 1], B.pts[k]);
        const w = Math.max(0, 1 - acc / 32);
        B.pts[k].y += (midY - yB) * (w * w * (3 - 2 * w));
      }
    }
    const offsetS = A.len;
    const dropFirst = dist2(A.pts[A.pts.length - 1], B.pts[0]) < 1.5 ? 1 : 0;
    for (let k = dropFirst; k < B.pts.length; k++) A.pts.push(B.pts[k]);
    B.stops.forEach((st) => A.stops.push({ ...st, s: offsetS + st.s }));
    B.names.forEach((nm) => A.names.add(nm));
    B.stations.forEach((nm) => A.stations.add(nm));
    A.termEnd = B.termEnd;
    let total = 0;
    for (let k = 1; k < A.pts.length; k++) total += dist2(A.pts[k - 1], A.pts[k]);
    A.len = total;
    segs.splice(bestPair.j, 1);
    merged = true;
  }

  // 최종 누적 거리 배열(cum) 계산
  const cors = segs
    .filter((s) => s.len >= 120 && s.pts.length >= 2)
    .map((s, id) => {
      const cum = [0];
      for (let i = 1; i < s.pts.length; i++) cum.push(cum[i - 1] + dist2(s.pts[i - 1], s.pts[i]));
      const total = cum[cum.length - 1];
      s.stops.sort((a, b) => a.s - b.s);
      return { id, pts: s.pts, cum, total, stops: s.stops, names: [...s.names], stations: [...s.stations], termStart: s.termStart, termEnd: s.termEnd, parked: s.meta.parked };
    });

  // 간이역(한남역·서빙고역·이촌역·남영역 등) 정차 지점을 선로 위에 자동 배치한다
  const activeSimple = filterActiveSimpleStations(simpleStations, places);
  for (const st of activeSimple) {
    const hits = [];
    for (const cor of cors) {
      if (cor.parked || cor.stops.some((x) => x.name === st.name) || !railServes(cor.names, st)) continue;
      let bestS = -1, bestD = Infinity, bestPt = null, bestIdx = 0;
      for (let i = 0; i < cor.pts.length - 1; i++) {
        const a = cor.pts[i], b = cor.pts[i + 1];
        const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz || 1;
        const t = Math.max(0, Math.min(1, ((st.x - a.x) * dx + (st.z - a.z) * dz) / l2));
        const px = a.x + dx * t, pz = a.z + dz * t;
        const d = Math.hypot(px - st.x, pz - st.z);
        if (d < bestD) { bestD = d; bestS = cor.cum[i] + Math.sqrt(l2) * t; bestPt = { x: px, z: pz }; bestIdx = i; }
      }
      if (bestD <= 45 && bestPt) hits.push({ cor, bestS, bestPt, bestIdx });
    }
    if (!hits.length) continue;
    const cx = hits.reduce((acc, h) => acc + h.bestPt.x, 0) / hits.length;
    const cz = hits.reduce((acc, h) => acc + h.bestPt.z, 0) / hits.length;
    for (const h of hits) {
      const a = h.cor.pts[h.bestIdx], b = h.cor.pts[Math.min(h.cor.pts.length - 1, h.bestIdx + 1)];
      const tl = Math.hypot(b.x - a.x, b.z - a.z) || 1;
      const lx = (b.z - a.z) / tl, lz = -(b.x - a.x) / tl; // +s 방향 왼쪽 법선
      const dot = (h.bestPt.x - cx) * lx + (h.bestPt.z - cz) * lz;
      const platformSideFwd = dot >= 0 ? "left" : "right"; // 성수지선 안쪽 선로는 본선 북쪽 승강장과 마주 보므로 그대로 맞다
      h.cor.stops.push({
        s: h.bestS,
        name: st.name,
        placeId: null,
        routeIdx: 0,
        dwell: 7.5,
        terminal: false,
        platformSideFwd,
        probedSide: true,
        isSimple: true,
      });
      if (!h.cor.stations.includes(st.name)) h.cor.stations.push(st.name);
      h.cor.stops.sort((u, v) => u.s - v.s);
    }
  }

  // 지하철 지상 구간: 역에서 바로 끝나는 선로(성수지선 성수역)는 그 역이 종착이다
  for (const cor of cors) {
    cor.metro = metroLineOf(cor.names);
    if (!cor.metro) continue;
    for (const st of cor.stops) { if (st.s < 150) { st.terminal = true; cor.metroTerm = -1; } else if (cor.total - st.s < 150) { st.terminal = true; cor.metroTerm = 1; } }
  }

  // 안내방송만 나오는 역
  for (const cor of cors) {
    if (cor.parked || cor.metro) continue;
    VIRTUAL_STATIONS.forEach(([name, x, z], k) => {
      const h = nearOn(cor.pts, { x, z });
      if (h.d > 150) return;
      const last = k === VIRTUAL_STATIONS.length - 1;
      cor.stops.push({ s: cor.cum[h.i] + (cor.cum[h.i + 1] - cor.cum[h.i]) * h.t, name, placeId: null, routeIdx: 0, dwell: last ? 7 : 4, terminal: false, platformSideFwd: "left", probedSide: true, virtual: true, turn: last, only: ["gj"], psd: false });
    });
    cor.stops.sort((u, v) => u.s - v.s);
  }

  // 3) 대피선: 역 밖은 2선, 역 안은 4선(옥수역). 서는 열차는 본선에서 바깥 선로로 갈라져 승강장에 섰다가 다시 본선으로 들어오고,
  //    KTX·ITX는 안쪽 본선으로 곧장 지난다. cor.side.pts는 cor.pts와 점 수·거리(cum)가 같고 역 언저리만 바깥 선로를 따라간다
  for (const sd of sidings) {
    let M = sd.pts;
    const mid = M[M.length >> 1], tanM = [M[(M.length >> 1) + 1].x - mid.x, M[(M.length >> 1) + 1].z - mid.z];
    for (const st of sidingStubs) {
      if (st.length < 2) continue;
      if (dist2(st[0], sd.pts[sd.pts.length - 1]) < 2.5) M = M.concat(st.slice(1));
      else if (dist2(st[0], sd.pts[0]) < 2.5) M = st.slice(1).reverse().concat(M);
    }
    let cor = null, hit = null;
    if (sd.loop) { // 양 끝이 본선 위에 있다 → 본선의 그 구간을 같은 비율로 옆 선로에 얹는다
      const A = sd.pts[0], B = sd.pts[sd.pts.length - 1], cum = [0]; for (let i = 1; i < sd.pts.length; i++) cum.push(cum[i - 1] + dist2(sd.pts[i - 1], sd.pts[i]));
      const at = (c, h) => c.cum[h.i] + (c.cum[h.i + 1] - c.cum[h.i]) * h.t, L = { pts: sd.pts, cum, total: cum[cum.length - 1] };
      cor = cors.find((c) => !c.parked && nearOn(c.pts, A).d < 2.5 && nearOn(c.pts, B).d < 2.5);
      if (!cor) continue;
      const sa = at(cor, nearOn(cor.pts, A)), sb = at(cor, nearOn(cor.pts, B)), ov = new Map();
      cor.cum.forEach((s, i) => { const t = (s - sa) / (sb - sa); if (t > 0 && t < 1) ov.set(i, sampleCorridor(L, t * L.total, { x: 0, y: 0, z: 0 })); });
      const st = { s: sa + (sb - sa) * sd.stopFrac, name: sd.name, placeId: sd.placeId, routeIdx: sd.routeIdx, dwell: 9, terminal: false, platformSideFwd: sb > sa ? sd.side : flipSide(sd.side), probedSide: true, siding: true, loop: true, only: sd.only, psd: sd.psd };
      cor.stops.push(st); cor.stops.sort((u, v) => u.s - v.s); (cor.sides ||= []).push({ st, ov });
      continue;
    }
    for (const c of cors) { const h = nearOn(c.pts, mid); if (h.d < 9 && (!hit || h.d < hit.d)) { cor = c; hit = h; } }
    if (!cor) continue;
    const ov = new Map();
    cor.pts.forEach((p, i) => { const h = nearOn(M, p); if (h.d < 9 && !h.out) ov.set(i, { x: h.x, y: h.y, z: h.z }); });
    const a = cor.pts[hit.i], b = cor.pts[hit.i + 1], same = (b.x - a.x) * tanM[0] + (b.z - a.z) * tanM[1] > 0;
    const st = { s: cor.cum[hit.i] + (cor.cum[hit.i + 1] - cor.cum[hit.i]) * hit.t, name: sd.name, placeId: sd.placeId, routeIdx: sd.routeIdx, dwell: 7.5, terminal: false, platformSideFwd: same ? sd.side : flipSide(sd.side), probedSide: true, siding: true };
    cor.stops.push(st); (cor.sides ||= []).push({ st, ov });
    cor.stops.sort((u, v) => u.s - v.s);
  }
  branches.forEach((b) => addBranch(cors, b));
  return cors;
}
// 그 역·그 열차가 실제로 쓰는 선로 모양(대피선이 있으면 바깥 선로)
const stopPath = (cor, st) => (st?.siding && cor.sides ? sidePath(cor, cor.sides.filter((d) => d.st === st)) : cor);

// 코리더 위 s(raw m) 자리의 3D 좌표(raw) — 양 끝 바깥은 접선 방향으로 자연스럽게 연장
function sampleCorridor(cor, s, out) {
  const { pts, cum, total } = cor;
  const n = pts.length;
  if (s <= 0) {
    const p0 = pts[0], p1 = pts[1], l = Math.max(1e-5, cum[1] - cum[0]);
    const t = s / l;
    out.x = p0.x + (p1.x - p0.x) * t;
    out.y = p0.y + (p1.y - p0.y) * t;
    out.z = p0.z + (p1.z - p0.z) * t;
    return out;
  }
  if (s >= total) {
    const p0 = pts[n - 2], p1 = pts[n - 1], l = Math.max(1e-5, cum[n - 1] - cum[n - 2]);
    const t = (s - total) / l;
    out.x = p1.x + (p1.x - p0.x) * t;
    out.y = p1.y + (p1.y - p0.y) * t;
    out.z = p1.z + (p1.z - p0.z) * t;
    return out;
  }
  // 이진 탐색으로 구간 찾기
  let lo = 0, hi = n - 2;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (cum[mid + 1] < s) lo = mid + 1;
    else hi = mid;
  }
  const segL = Math.max(1e-5, cum[lo + 1] - cum[lo]);
  const t = (s - cum[lo]) / segL;
  const a = pts[lo], b = pts[lo + 1];
  out.x = a.x + (b.x - a.x) * t;
  out.y = a.y + (b.y - a.y) * t;
  out.z = a.z + (b.z - a.z) * t;
  return out;
}

function corridorTangentAt(cor, s, dir = 1) {
  const a = { x: 0, y: 0, z: 0 }, b = { x: 0, y: 0, z: 0 };
  sampleCorridor(cor, s - 2, a);
  sampleCorridor(cor, s + 2, b);
  const dx = (b.x - a.x) * dir, dz = (b.z - a.z) * dir;
  const l = Math.hypot(dx, dz) || 1;
  return { x: dx / l, z: dz / l };
}

// ── 열차 종류 ── ends/mids = [앞대차, 뒷대차, 앞 끝, 뒤 끝](칸 가운데에서 m). 모델을 받기 전에도 길이를 알아야 해서 GLB의 layout과 같은 값을 적어 둔다
const EMU = [6.9, -6.9, 10, 10];
export const TRAIN_PRESETS = {
  ktx: {
    key: "ktx", label: "KTX-산천", short: "KTX", color: "#1E5AA8",
    cars: 10, ends: [5.54, -7.885, 11.075, 11.075], mids: [6.34, -6.34, 9, 9], gap: 0.7, pantoBase: 3.6,
    halfW: 1.48, roofH: 3.55, doorY: 1.98, doorH: 1.88, doorW: 1.06, doorZs: [-6.7, 6.7], doorColor: 0xd8e0ea, doorStripe: 0x1e5aa8,
  },
  itx: {
    key: "itx", label: "ITX-청춘", short: "ITX", color: "#00A651",
    cars: 8, ends: EMU, mids: EMU, gap: 0.52, pantoBase: 3.72,
    halfW: 1.60, roofH: 3.72, doorY: 2.02, doorH: 1.92, doorW: 1.24, doorZs: [-6.8, 6.8], doorColor: 0xdce4e8, doorStripe: 0x00a651,
  },
  gj: {
    key: "gj", label: "경의중앙선", short: "경의중앙", color: "#77C4A3",
    cars: 6, ends: EMU, mids: EMU, gap: 0.52, pantoBase: 3.8,
    halfW: 1.60, roofH: 3.80, doorY: 2.02, doorH: 1.92, doorW: 1.32, doorZs: [-7.2, -2.4, 2.4, 7.2], doorColor: 0xd6dde2, doorStripe: 0x77c4a3,
  },
  line3: {
    key: "line3", label: "3호선", short: "3호선", color: "#EF7C1C",
    cars: 6, ends: EMU, mids: EMU, gap: 0.52, pantoBase: 3.8,
    halfW: 1.60, roofH: 3.80, doorY: 2.02, doorH: 1.92, doorW: 1.32, doorZs: [-7.2, -2.4, 2.4, 7.2], doorColor: 0xd8dde0, doorStripe: 0xef7c1c,
  },
  line1: {
    key: "line1", label: "1호선", short: "1호선", color: "#0052A4",
    cars: 6, ends: EMU, mids: EMU, gap: 0.52, pantoBase: 3.8,
    halfW: 1.60, roofH: 3.80, doorY: 2.02, doorH: 1.92, doorW: 1.32, doorZs: [-7.2, -2.4, 2.4, 7.2], doorColor: 0xd6dde2, doorStripe: 0x0062b8,
  },
  maum: {
    key: "maum", label: "ITX-마음", short: "ITX-마음", color: "#C4182A",
    cars: 6, ends: [5.65, -6.64, 10, 9.68], mids: [6.65, -6.65, 9.68, 9.68], gap: 0.62, pantoBase: 3.72,
    halfW: 1.60, roofH: 3.72, doorY: 2.02, doorH: 1.92, doorW: 1.24, doorZs: [-6.8, 6.8], doorColor: 0xc4182a, doorStripe: 0xe8e4d8,
  },
  suin: {
    key: "suin", label: "수인분당선", short: "수인분당", color: "#F5A200",
    cars: 6, ends: EMU, mids: EMU, gap: 0.52, pantoBase: 3.8,
    halfW: 1.60, roofH: 3.80, doorY: 2.02, doorH: 1.92, doorW: 1.32, doorZs: [-7.2, -2.4, 2.4, 7.2], doorColor: 0xd8dfe4, doorStripe: 0xf5a200,
  },
};
// 지상 구간이 있는 다른 지하철 노선(모델은 3호선과 같은 치수의 trains/lineN.glb)
[["line2", "2호선", "#00A84D", 0x00a84d], ["line4", "4호선", "#00A5DE", 0x00a5de], ["line5", "5호선", "#996CAC", 0x996cac], ["line6", "6호선", "#CD7C2F", 0xcd7c2f], ["line7", "7호선", "#747F00", 0x747f00], ["line8", "8호선", "#E6186C", 0xe6186c]].forEach(([key, label, color, doorStripe]) => { TRAIN_PRESETS[key] = { ...TRAIN_PRESETS.line3, key, label, short: label, color, doorStripe }; });
// 지상 구간 끝 역 다음에 오는 땅속 역 [북쪽으로 들어갈 때, 남쪽으로 들어갈 때]
const METRO_BEYOND = {
  line2: { 한양대역: ["왕십리", null], 잠실나루역: [null, "잠실"], 신답역: ["용두", null], 당산역: ["합정", "영등포구청"] },
  line3: { 옥수역: ["금호", "압구정"] }, line4: { 동작역: ["이촌", "총신대입구"] }, line7: { 자양역: ["건대입구", "청담"] },
};
export const metroBeyond = (presetKey, stopName, tanZ) => METRO_BEYOND[presetKey]?.[stopName]?.[tanZ < 0 ? 0 : 1] || null;
// 승강장 안내에 쓰는 방면: 노선별로 [이 역들이 앞에 있거나 이 방위로 갈 때, 문구]
const METRO_TOWARD = {
  line2: (stop, tan, ahead) => stop.name === "당산역" ? (tan.z < 0 ? "합정 · 홍대입구 · 시청 방면" : "영등포구청 · 신도림 · 강남 방면")
    : /용답|신답/.test(stop.name) || stop.terminal ? (tan.z < 0 || stop.terminal ? "용답 · 신답 · 신설동 방면" : "성수 방면")
    : tan.x + tan.z > 0 ? `${ahead ? ahead.replace(/역$/, "") + " · " : ""}잠실 · 강남 방면` : `${ahead ? ahead.replace(/역$/, "") + " · " : ""}왕십리 · 시청 방면`,
  line4: (stop, tan) => (tan.z < 0 ? "이촌 · 서울역 · 진접 방면" : "총신대입구(이수) · 사당 · 오이도 방면"),
  line7: (stop, tan) => (tan.z < 0 ? "건대입구 · 상봉 · 장암 방면" : "청담 · 고속터미널 · 석남 방면"),
};
TRAIN_PRESETS.line1k = { ...TRAIN_PRESETS.line1, key: "line1k", file: "line1_kwangwoon" }; // 1호선 광운대행(line1과 혼용 운행)
TRAIN_PRESETS.line1x = { ...TRAIN_PRESETS.line1, key: "line1x", file: "line1", label: "1호선 급행", short: "1호선 급행" }; // 남영역을 지나친다
TRAIN_PRESETS.line1kx = { ...TRAIN_PRESETS.line1k, key: "line1kx", file: "line1_kwangwoon", label: "1호선 급행", short: "1호선 급행" };
const CRUISE = { line2: 44, line4: 44, line5: 44, line6: 44, line7: 44, line8: 44, ktx: 70, itx: 70, gj: 46, suin: 44, line3: 44, line1: 46, line1k: 46, line1x: 60, line1kx: 60, maum: 70 }; // raw m/s (기존 2배) — 같은 선로를 쓰는 KTX·ITX는 서로 따라잡지 않게 같은 속도

// 편성 → 칸마다 편성 가운데에서의 거리(at)와 치수(raw m)
function makeConsist(p) {
  const S = MODEL_SCALE, cars = [];
  let s = 0;
  for (let i = 0; i < p.cars; i++) {
    const end = i === 0 || i === p.cars - 1;
    let [bf, br, front, rear] = end ? p.ends : p.mids;
    if (i === p.cars - 1) [bf, br, front, rear] = [-br, -bf, rear, front]; // 맨 뒤 칸은 180° 돌아 있다
    if (i) s += cars[i - 1].rear + p.gap + front;
    cars.push({ at: s, bf, br, front, rear });
  }
  const last = cars[cars.length - 1], total = cars[0].front + last.at + last.rear, mid = total / 2 - cars[0].front;
  return { totalLen: total * S, cars: cars.map((c) => ({ at: (mid - c.at) * S, bf: c.bf * S, br: c.br * S, front: c.front * S, rear: c.rear * S })) };
}

// ── 역·선로·방향별 행선지 안내 문구 생성 ──
function directionLabelFor(cor, stop, dir, presetKey) {
  if (presetKey === "line3") return corridorTangentAt(cor, stop.s, dir).z < 0 ? "금호 · 약수 · 대화 방면" : "압구정 · 고속터미널 · 오금 방면";
  if (METRO_TOWARD[presetKey]) {
    const nx = cor.stops.filter((st) => (st.s - stop.s) * dir > 20).sort((a, b) => Math.abs(a.s - stop.s) - Math.abs(b.s - stop.s))[0];
    return METRO_TOWARD[presetKey](stop, corridorTangentAt(cor, stop.s, dir), nx?.name);
  }
  // 코리더에 진행방향 앞쪽 역이 있으면 그 역과 최종 방면을 함께 표시한다
  const ahead = cor.stops.filter((st) => st !== stop && (st.s - stop.s) * dir > 20 && stopsAt(presetKey, st));
  if (ahead.length) {
    ahead.sort((a, b) => Math.abs(a.s - stop.s) - Math.abs(b.s - stop.s));
    const nxt = ahead[0].name;
    const far = ahead[ahead.length - 1].name;
    if (nxt.includes("서울역")) {
      if (presetKey === "gj") return "서울역 · 문산 방면";
      if (presetKey === "ktx") return "서울역 · 행신 방면";
      if (presetKey === "itx") return "서울역 · 용산 방면";
      return `${nxt} 방면`;
    }
    if (nxt.includes("왕십리")) {
      const north = /청량리|창동/.test(far);
      if (presetKey === "gj") return north ? "왕십리 · 청량리 · 창동 방면" : "왕십리 · 용산 · 문산 방면";
      if (presetKey === "itx") return north ? "왕십리 · 청량리 · 춘천 방면" : "왕십리 · 용산 방면";
      if (presetKey === "ktx") return north ? "왕십리 · 청량리 · 강릉 방면" : "왕십리 · 용산 · 서울역 방면";
      if (presetKey === "suin") return "왕십리 · 서울숲 · 수원 · 인천 방면";
      return `${nxt} 방면`;
    }
    const nxtBase = nxt.replace(/역$/, "");
    if (nxt.includes("청량리")) return presetKey === "itx" ? "청량리 · 춘천 방면" : presetKey === "ktx" ? "청량리 · 강릉 방면" : presetKey === "suin" ? "청량리 방면" : "청량리 · 회기 · 창동 방면";
    if (far.includes("창동")) return far === nxt ? "창동 방면" : `${nxtBase} · 창동 방면`;
    if (far.includes("청량리")) return `${nxtBase} · 청량리 방면`;
    if (far.includes("서울역")) return `${nxtBase} · 서울역 방면`;
    if (far.includes("왕십리")) return `${nxtBase} · 왕십리 · 덕소 방면`;
    if (far.includes("용산") && far !== nxt) return `${nxtBase} · 용산 방면`;
    return `${nxt} 방면`;
  }
  // 진행방향으로 선로 끝(맵 밖)을 향하는 경우 역 이름·노선·나침반 방향으로 자연스럽게 표기
  const tan = corridorTangentAt(cor, stop.s, dir);
  const goingNorth = tan.z < 0;
  if (stop.name.includes("청량리")) {
    if (presetKey === "suin") return "왕십리 · 수원 · 인천 방면";
    if (presetKey === "itx") return "가평 · 춘천 방면";
    if (presetKey === "ktx") return "강릉 · 동해 · 안동 방면";
  }
  if (stop.virtual) return `${stop.name} 종착`;
  if (stop.name.includes("왕십리")) {
    if (presetKey === "suin") return goingNorth ? "청량리 방면" : "서울숲 · 수원 · 인천 방면";
    if (presetKey === "itx") return goingNorth ? "청량리 · 춘천 방면" : "용산 방면";
    if (presetKey === "ktx") return goingNorth ? "청량리 · 강릉 방면" : "서울역 · 용산 방면";
    return goingNorth ? "청량리 · 덕소 · 용문 방면" : "응봉 · 용산 · 서울역 방면";
  }
  if (stop.name.includes("서울역")) {
    if (presetKey.startsWith("line1")) return goingNorth ? "시청 · 청량리 방면" : "용산 · 인천 · 신창 방면";
    return goingNorth ? "행신 · 수색 방면" : "영등포 · 부산 · 목포 방면";
  }
  if (stop.name.includes("응봉")) return goingNorth ? "왕십리 · 청량리 · 덕소 방면" : "옥수 · 한남 · 서울역 방면";
  if (stop.name.includes("옥수")) return goingNorth ? "응봉 · 왕십리 · 덕소 방면" : "한남 · 용산 · 서울역 방면";
  if (stop.name.includes("한남")) return goingNorth ? "옥수 · 왕십리 · 덕소 방면" : "서빙고 · 이촌 · 서울역 방면";
  if (stop.name.includes("서빙고")) return tan.x > 0 ? "한남 · 왕십리 · 덕소 방면" : "이촌 · 용산 방면";
  if (stop.name.includes("이촌")) return tan.x > 0 ? "서빙고 · 왕십리 · 덕소 방면" : "용산 방면";
  if (stop.name.includes("용산")) {
    if (presetKey === "ktx") return goingNorth ? "서울역 · 행신 방면" : "광명 · 부산 · 목포 방면";
    if (presetKey === "maum") return goingNorth ? "서울역 방면" : "수원 · 서대전 · 익산 방면";
    if (presetKey === "gj") return goingNorth ? "효창공원앞 · 공덕 · 문산 방면" : "이촌 · 왕십리 · 용문 방면";
    if (presetKey === "itx") return goingNorth ? "용산 종착" : "청량리 · 가평 · 춘천 방면";
    return goingNorth ? "남영 · 서울역 방면" : "노량진 · 인천 · 신창 방면";
  }
  if (stop.name.includes("남영")) return goingNorth ? "서울역 방면" : "용산 · 수원 · 인천 방면";
  return goingNorth ? "상행(북쪽) 방면" : "하행(남쪽) 방면";
}

// ── 승강장 스크린도어 ── 역 모델에는 문 자리만 뚫려 있고, 문짝은 여기서 그려 열차 문과 함께 여닫는다
// 역 이름 → 선로(routeIdx)마다 스크린도어 줄: 선로 가운데에서 승강장 쪽으로 lat(raw m), 레일 윗면에서 승강장까지 base,
// 칸 길이 pitch와 칸 안 문 자리 offs, 문 반폭 half, 높이 h, 칸 수 cars (단위는 모두 raw m, 역 모델 응봉역.glb와 같은 값)
const K_EB = 1.585;
const STATION_PSD = {
  응봉역: { lat: (3.85 + 0.24 - 2.2) * K_EB, base: 1.1 * K_EB, pitch: 18.94 * K_EB, offs: [-6.643, -2.214, 2.214, 6.643].map((v) => v * K_EB), half: 0.79 * K_EB, h: 2.05 * K_EB, cars: 8 },
  청량리역: { lat: (3.85 + 0.24 - 2.2) * K_EB, base: 1.1 * K_EB, pitch: 18.94 * K_EB, offs: [-6.643, -2.214, 2.214, 6.643].map((v) => v * K_EB), half: 0.79 * K_EB, h: 2.05 * K_EB, cars: 8 }, // 1·4·5번 타는 곳
  용산역: { lat: (3.85 + 0.24 - 2.2) * K_EB, base: 1.1 * K_EB, pitch: 18.94 * K_EB, offs: [-6.643, -2.214, 2.214, 6.643].map((v) => v * K_EB), half: 0.79 * K_EB, h: 2.05 * K_EB, cars: 8 }, // 1~6번 타는 곳만(routes의 psd)
  남영역: { lat: (3.85 + 0.24 - 2.2) * K_EB, base: 1.1 * K_EB, pitch: 18.94 * K_EB, offs: [-6.643, -2.214, 2.214, 6.643].map((v) => v * K_EB), half: 0.79 * K_EB, h: 2.05 * K_EB, cars: 8 }, // 동쪽 1호선 완행 섬식 승강장(4·5번 선로)
  이촌역: { lat: (3.85 + 0.24 - 2.2) * K_EB, base: 1.1 * K_EB, pitch: 18.94 * K_EB, offs: [-6.643, -2.214, 2.214, 6.643].map((v) => v * K_EB), half: 0.79 * K_EB, h: 2.05 * K_EB, cars: 8 }, // 지상 2선 상대식 승강장
  서빙고역: { lat: (3.85 + 0.24 - 2.2) * K_EB, base: 1.1 * K_EB, pitch: 18.94 * K_EB, offs: [-6.643, -2.214, 2.214, 6.643].map((v) => v * K_EB), half: 0.79 * K_EB, h: 1.32 * K_EB, cars: 8 }, // 난간형(낮은) 스크린도어
  한남역: { lat: (3.85 + 0.24 - 2.2) * K_EB, base: 1.1 * K_EB, pitch: 18.94 * K_EB, offs: [-6.643, -2.214, 2.214, 6.643].map((v) => v * K_EB), half: 0.79 * K_EB, h: 2.05 * K_EB, cars: 8 }, // 역 모델 한남역.glb도 같은 치수
};

// ── 메인 API: 열차 시스템 생성 ──
export function createTrainSystem({
  THREE,
  scene,
  worldScale: W,
  railPlans,
  anchors,
  places,
  simpleStations = [],
  gltfLoader,
  probePlatformY = null, // (rawX, rawZ, railY) => rawPlatformY | null
  onTrainStopArrive = null, // (train, stop, doorSide) => void
  onTrainDepart = null, // (train, prevStop, nextInfo) => void
  onRiddenTrainEnterTunnel = null, // (train, info) => boolean
}) {
  const corridors = buildPolylinesAndStitch(railPlans, anchors, places, simpleStations);
  if (!corridors.length || !gltfLoader) {
    return {
      corridors,
      trains: [],
      stopsAt,
      update() {},
      setNight() {},
      getTrainCarRoofAt() { return null; },
      getSlotPose() { return null; },
      getPlatformInfoAt() { return null; },
      getTrainLeadPose() { return null; },
      getNextStopInfo() { return null; },
      getDisembarkPoint() { return null; },
      prepareSurfaceTrainFromPortal() { return null; },
      preloadPreset() {},
      getSurfacePlatformSpot() { return null; },
      setTrainRidden() {},
      holdTrainForBoard() {},
      declineTrainBoard() {},
      holdTrainForAlight() {},
      departAfterBoard() {},
    };
  }

  const trains = [];
  const rootGroup = new THREE.Group();
  rootGroup.name = "서울_열차시스템";
  scene.add(rootGroup);

  // ── 모델 받기: 열차가 가까워질 때 종류마다 한 번만 받는다(그 전에는 용량도 메모리도 안 쓴다) ──
  const models = {};
  let nightAmt = 0;
  const windowTexByN = {};
  function getWindowTex(n = PALETTE_N) {
    if (windowTexByN[n]) return windowTexByN[n];
    const c = document.createElement("canvas");
    c.width = n; c.height = 1;
    const g = c.getContext("2d");
    g.fillStyle = "#000"; g.fillRect(0, 0, n, 1);
    g.fillStyle = "#ffe2a4"; g.fillRect(PALETTE_WINDOW, 0, 1, 1);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.magFilter = tex.minFilter = THREE.NearestFilter;
    tex.generateMipmaps = false;
    return (windowTexByN[n] = tex);
  }
  function applyNight(m) {
    const { Parts_Palette: pal, Lamp_Head_On: head, Lamp_Tail_On: tail, LED_Destination: led } = m.mats;
    if (pal) pal.emissiveIntensity = nightAmt * 0.95;
    if (head) head.emissiveIntensity = 1.6 + nightAmt * 2.2;
    if (tail) tail.emissiveIntensity = 1.0 + nightAmt * 1.2;
    if (led) led.emissiveIntensity = 1.1 + nightAmt * 0.6;
  }
  function loadModel(p) {
    if (models[p.key]) return models[p.key];
    const m = (models[p.key] = { ready: false, mats: {} });
    gltfLoader.loadAsync(`trains/${p.file || p.key}.glb?v=${TRAIN_ASSET_VERSION}`).then((gltf) => {
      const by = (n) => gltf.scene.getObjectByName(n);
      m.near = []; m.far = []; m.ribs = [];
      let missingFar = false;
      for (let i = 0; i < p.cars; i++) {
        const near = by(`Car_${i}`), far = by(`Far_${i}`);
        if (!far) missingFar = true;
        m.near.push(near); m.far.push(far || near);
        if (i) m.ribs.push([0, 1, 2].map((r) => by(`Coupler_${i - 1}_Rib_${r}`)));
      }
      if ([...m.near, ...m.far, ...m.ribs.flat()].some((o) => !o)) throw new Error("칸 구조가 다른 GLB");
      if (missingFar) console.warn(`Far LOD가 없는 원본 열차 GLB입니다(${p.label}) — make_trains.mjs 최적화를 권장합니다`);
      m.ribY = m.ribs[0][0].position.y;
      const k = (WIRE_H_ABOVE_RAIL / MODEL_SCALE - p.pantoBase) / (PANTO_TOP - p.pantoBase);
      gltf.scene.traverse((o) => {
        if (/^Car_\d+_Pantograph$/.test(o.name)) { o.scale.y = k; o.position.y = p.pantoBase * (1 - k); o.updateMatrix(); }
        if (!o.isMesh) return;
        const mat = o.material;
        m.mats[mat.name] = mat;
        o.receiveShadow = false; // 제 그림자가 지붕에 얼룩지지 않게
        o.castShadow = false;
      });
      m.near.forEach((c) => c.traverse((o) => { if (o.isMesh && /^(Body_Stainless|Parts_Palette|Nose_Paint)$/.test(o.material.name)) o.castShadow = true; }));
      const { Parts_Palette: pal, Decals: dec } = m.mats;
      if (pal) {
        const palW = pal.map?.image?.width || PALETTE_N * 4;
        const palN = Math.max(PALETTE_N, Math.round(palW / 4));
        pal.emissive.set(0xffffff); pal.emissiveMap = getWindowTex(palN); pal.needsUpdate = true;
      }
      if (dec) { dec.polygonOffset = true; dec.polygonOffsetFactor = -2; dec.polygonOffsetUnits = -2; }
      applyNight(m);
      m.ready = true;
    }).catch((err) => console.warn(`열차 모델을 못 불러왔어요(${p.label})`, err));
    return m;
  }
  function setNight(v) { const was = nightAmt > 0.12; nightAmt = Math.max(0, Math.min(1, v || 0)); Object.values(models).forEach(applyNight); for (const h of [true, false]) glowMaterial(h).opacity = Math.max(0, nightAmt - 0.1) * 0.95; if (was !== nightAmt > 0.12) trains.forEach(syncLampDirection); }

  // ── 열차 출입문 슬라이딩 오버레이(정차 시 플랫폼 방향 문이 좌우로 열리며 밝은 객실 내부가 보인다) ──
  const doorSharedCache = {};
  // 열린 문 사이로 보이는 객실 안: 건너편 문·창, 의자, 봉, 손잡이, 천장 등
  const cabinPics = {};
  function cabinPicture(stripe) {
    if (cabinPics[stripe]) return cabinPics[stripe];
    const c = document.createElement("canvas"); c.width = 384; c.height = 560; const g = c.getContext("2d"), w = 384, h = 560, hex = `#${stripe.toString(16).padStart(6, "0")}`;
    const wall = g.createLinearGradient(0, 0, 0, h); wall.addColorStop(0, "#e9eceb"); wall.addColorStop(0.6, "#c9cfd0"); wall.addColorStop(1, "#9aa1a4"); g.fillStyle = wall; g.fillRect(0, 0, w, h);
    g.fillStyle = "#f7f9f8"; g.fillRect(0, 0, w, 62); g.fillStyle = "#fff"; g.fillRect(20, 22, w - 40, 14); g.fillStyle = "#b9c0c2"; g.fillRect(0, 62, w, 6);
    g.fillStyle = "#15191d"; g.fillRect(118, 78, 148, 40); g.fillStyle = hex; g.fillRect(118, 78, 148, 5); g.fillStyle = "#ffe14a"; g.fillRect(150, 94, 84, 10); // 문 위 화면
    for (const x of [112, 194]) { g.fillStyle = "#b3babd"; g.fillRect(x, 124, 78, 330); g.fillStyle = "#41525c"; g.fillRect(x + 12, 142, 54, 158); const r = g.createLinearGradient(x, 142, x + 66, 300); r.addColorStop(0, "rgba(255,255,255,.35)"); r.addColorStop(0.5, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(x + 12, 142, 54, 158); } g.fillStyle = "#2a3034"; g.fillRect(190, 124, 4, 330);
    for (const [x, s] of [[0, 1], [300, -1]]) { g.fillStyle = "#4c5f6a"; g.fillRect(x, 142, 84, 150); g.fillStyle = "#2f6f9e"; g.fillRect(x, 318, 84, 76); g.fillStyle = "#3b82b4"; g.fillRect(x, 388, 84, 30); g.fillStyle = "#6b747b"; g.fillRect(x, 418, 84, 40); g.fillStyle = "#d6dade"; g.fillRect(s > 0 ? 84 : 294, 100, 6, 360); }
    for (let i = 0; i < 7; i++) { const x = 26 + i * 55; g.fillStyle = "#e7e9ea"; g.fillRect(x - 2, 66, 5, 46); g.strokeStyle = "#fff"; g.lineWidth = 5; g.beginPath(); g.arc(x, 124, 12, 0, 7); g.stroke(); }
    const fl = g.createLinearGradient(0, 456, 0, h); fl.addColorStop(0, "#7e868b"); fl.addColorStop(1, "#a9b0b3"); g.fillStyle = fl; g.fillRect(0, 456, w, h - 456); g.fillStyle = "#e0b637"; g.fillRect(0, h - 26, w, 26); g.fillStyle = "#a8832a"; for (let x = 8; x < w; x += 16) g.fillRect(x, h - 20, 6, 14);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return (cabinPics[stripe] = t);
  }
  function getDoorResources(preset) {
    if (doorSharedCache[preset.key]) return doorSharedCache[preset.key];
    const { doorW, doorH, doorColor, doorStripe } = preset;
    const leafW = doorW * 0.5;
    const resources = {
      innerGeo: new THREE.PlaneGeometry(doorW, doorH),
      frameGeo: new THREE.PlaneGeometry(doorW + 0.14, doorH + 0.12),
      leafGeo: new THREE.PlaneGeometry(leafW, doorH),
      winGeo: new THREE.PlaneGeometry(leafW * 0.58, doorH * 0.44),
      stripeGeo: new THREE.PlaneGeometry(leafW, doorH * 0.14),
      innerMat: new THREE.MeshBasicMaterial({ map: cabinPicture(doorStripe), color: 0xf2f0ea, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }),
      frameMat: new THREE.MeshBasicMaterial({ color: 0x1e2530, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
      leafMat: new THREE.MeshStandardMaterial({ color: doorColor, roughness: 0.35, metalness: 0.45, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }),
      winMat: new THREE.MeshBasicMaterial({ color: 0x263242, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5 }),
      stripeMat: new THREE.MeshBasicMaterial({ color: doorStripe, polygonOffset: true, polygonOffsetFactor: -5, polygonOffsetUnits: -5 }),
    };
    doorSharedCache[preset.key] = resources;
    return resources;
  }

  function attachDoorOverlays(carObj, preset, carIdx) {
    // KTX 선두·후미 동력차(0번·마지막 칸)는 객실 출입문이 1개(안쪽 끝)뿐이다
    const isKtxEnd = preset.key === "ktx" && (carIdx === 0 || carIdx === preset.cars - 1);
    const zs = isKtxEnd ? [carIdx === 0 ? -6.6 : 6.6] : preset.doorZs;
    const res = getDoorResources(preset);
    const { halfW, doorY, doorW, doorH } = preset;
    const leafW = doorW * 0.5;
    const sides = {};
    for (const sideName of ["plus", "minus"]) {
      const sign = sideName === "plus" ? 1 : -1;
      const rotY = sign > 0 ? Math.PI / 2 : -Math.PI / 2;
      const group = new THREE.Group();
      group.visible = false;
      const doors = [];
      for (const dz of zs) {
        // 어두운 문틀 + 밝은 객실 내부 배경
        const frame = new THREE.Mesh(res.frameGeo, res.frameMat);
        frame.position.set(sign * (halfW + 0.014), doorY, dz);
        frame.rotation.y = rotY;
        frame.matrixAutoUpdate = false;
        frame.updateMatrix();
        group.add(frame);

        const inner = new THREE.Mesh(res.innerGeo, res.innerMat);
        inner.position.set(sign * (halfW + 0.020), doorY, dz);
        inner.rotation.y = rotY;
        inner.matrixAutoUpdate = false;
        inner.updateMatrix();
        group.add(inner);

        // 좌·우 슬라이딩 문짝 2개 (열리면 좌우로 미끄러져 객실이 드러남)
        const makeLeaf = (leafSign) => {
          const leaf = new THREE.Group();
          const panel = new THREE.Mesh(res.leafGeo, res.leafMat);
          const win = new THREE.Mesh(res.winGeo, res.winMat);
          win.position.set(0, doorH * 0.14, 0.005);
          const stripe = new THREE.Mesh(res.stripeGeo, res.stripeMat);
          stripe.position.set(0, -doorH * 0.18, 0.005);
          leaf.add(panel, win, stripe);
          const baseZ = dz + leafSign * (leafW * 0.5);
          leaf.position.set(sign * (halfW + 0.032), doorY, baseZ);
          leaf.rotation.y = rotY;
          leaf.updateMatrix();
          group.add(leaf);
          return { obj: leaf, baseZ, leafSign };
        };
        doors.push({ a: makeLeaf(-1), b: makeLeaf(1) });
      }
      group.updateMatrix();
      carObj.add(group);
      sides[sideName] = { group, doors, maxSlide: doorW * 0.48 };
    }
    return sides;
  }

  function updateCarDoors(slot, tr) {
    if (!slot.doorSides) return;
    const open = tr.doorOpen || 0;
    const show = open > 0.005;
    if (!show) {
      slot.doorSides.plus.group.visible = false;
      slot.doorSides.minus.group.visible = false;
      return;
    }
    // 진행방향 기준 왼쪽/오른쪽 → 칸 로컬 X 부호 변환 (local +X = corridor +s 왼쪽)
    const localSign = (tr.doorSide === "left" ? 1 : -1) * tr.dir;
    const activeName = localSign > 0 ? "plus" : "minus";
    const otherName = localSign > 0 ? "minus" : "plus";
    slot.doorSides[otherName].group.visible = false;
    const active = slot.doorSides[activeName];
    active.group.visible = true;
    const slide = open * active.maxSlide;
    for (const d of active.doors) {
      d.a.obj.position.z = d.a.baseZ + d.a.leafSign * slide;
      d.b.obj.position.z = d.b.baseZ + d.b.leafSign * slide;
      d.a.obj.updateMatrix();
      d.b.obj.updateMatrix();
    }
  }

  // 칸 하나를 복제한다. 안쪽 부품은 움직이지 않으니 위치 계산을 고정한다
  function cloneCar(src) {
    const o = src.clone(true);
    o.traverse((c) => { c.updateMatrix(); c.matrixAutoUpdate = false; });
    o.matrixAutoUpdate = true;
    o.position.set(0, 0, 0);
    o.scale.setScalar(W * MODEL_SCALE);
    o.rotation.order = "YXZ";
    return o;
  }
  // 앞뒤가 바뀌어 달릴 때(dir -1)는 앞 칸의 전조등·후미등을 서로 바꾼다
  function syncLamps(tr, obj, i) {
    if (i !== 0 && i !== tr.preset.cars - 1) return;
    const lead = (i === 0) === tr.dir > 0, M = models[tr.preset.key].mats;
    if (!obj.userData.glow) addLampGlow(obj, M);
    for (const g of obj.userData.glow || []) g.visible = nightAmt > 0.12 && g.userData.head === lead;
    obj.traverse((o) => {
      const n = o.isMesh ? o.material.name : "";
      if (n.startsWith("Lamp_Head")) o.material = M[lead ? "Lamp_Head_On" : "Lamp_Head_Off"];
      else if (n.startsWith("Lamp_Tail")) o.material = M[lead ? "Lamp_Tail_Off" : "Lamp_Tail_On"];
    });
  }
  // 밤에는 전조등·후미등 둘레가 번져 빛난다
  const glowMat = {};
  function glowMaterial(head) {
    if (glowMat[head]) return glowMat[head];
    const c = document.createElement("canvas"); c.width = c.height = 128; const g = c.getContext("2d"), r = g.createRadialGradient(64, 64, 2, 64, 64, 64); r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.16, head ? "rgba(255,244,214,.75)" : "rgba(255,90,70,.8)"); r.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = r; g.fillRect(0, 0, 128, 128);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    return (glowMat[head] = new THREE.SpriteMaterial({ map: t, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0, fog: false }));
  }
  function addLampGlow(obj) {
    const list = [], box = new THREE.Box3(), v = new THREE.Vector3(), inv = new THREE.Matrix4();
    obj.updateMatrixWorld(true); inv.copy(obj.matrixWorld).invert();
    const seen = {};
    obj.traverse((o) => { const n = o.isMesh ? o.material.name : ""; if (!/^Lamp_(Head|Tail)/.test(n)) return; o.geometry.computeBoundingBox(); box.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld).applyMatrix4(inv); const k = n.slice(5, 9); (seen[k] ||= new THREE.Box3()).union(box); });
    for (const [k, b] of Object.entries(seen)) for (const sd of [-1, 1]) { const head = k === "Head", sp = new THREE.Sprite(glowMaterial(head)); b.getCenter(v); const zf = Math.abs(b.max.z) > Math.abs(b.min.z) ? b.max.z + 0.12 : b.min.z - 0.12; sp.position.set(v.x + sd * (b.max.x - b.min.x) * 0.42, v.y, zf); sp.scale.setScalar(head ? 2.6 : 1.3); sp.userData = { head, noCollide: true }; sp.raycast = () => {}; obj.add(sp); list.push(sp); }
    obj.userData.glow = list;
  }
  function syncLampDirection(tr) { tr.slots.forEach((c, i) => { if (c.near) syncLamps(tr, c.near, i); if (c.far) syncLamps(tr, c.far, i); }); }

  // ── 정차역 실제 플랫폼 방향 판별 (GLB가 불러와진 경우 바닥 높이로 검증) ──
  const tmpProbePt = { x: 0, y: 0, z: 0 };
  function resolveStopPlatformSideFwd(cor, stop) {
    if (probePlatformY && !stop.probedSide) {
      sampleCorridor(cor, stop.s, tmpProbePt);
      const tan = corridorTangentAt(cor, stop.s, 1);
      // corridor +s 기준 왼쪽 법선 = (tan.z, -tan.x)
      const lx = tan.z, lz = -tan.x;
      let leftHits = 0, rightHits = 0;
      for (const ds of [-20, 0, 20]) {
        sampleCorridor(cor, stop.s + ds, tmpProbePt);
        for (const lat of [4.2, 6.2]) {
          const ly = probePlatformY(tmpProbePt.x + lx * lat, tmpProbePt.z + lz * lat, tmpProbePt.y);
          if (ly !== null && ly >= tmpProbePt.y + 0.35 && ly <= tmpProbePt.y + 3.8) leftHits++;
          const ry = probePlatformY(tmpProbePt.x - lx * lat, tmpProbePt.z - lz * lat, tmpProbePt.y);
          if (ry !== null && ry >= tmpProbePt.y + 0.35 && ry <= tmpProbePt.y + 3.8) rightHits++;
        }
      }
      if (leftHits > 0 || rightHits > 0) {
        stop.probedSide = true;
        if (leftHits !== rightHits) {
          stop.platformSideFwd = leftHits > rightHits ? "left" : "right";
        }
      }
    }
    return stop.platformSideFwd || "left";
  }

  function doorSideForStop(cor, stop, dir) {
    const fwdSide = resolveStopPlatformSideFwd(cor, stop);
    return dir > 0 ? fwdSide : flipSide(fwdSide);
  }

  function spawnTrain(cor, preset, { dir = 1, startS = 0, mode = "loop" }) {
    const { totalLen, cars } = makeConsist(preset);
    trains.push({
      cor, preset,
      path: trainPath(cor, preset.key), // 대피선으로 드나드는 열차인가
      dir, // +1 또는 -1 (코리더 s 증가/감소 방향)
      s: startS, // 편성 전체 가운데 위치
      cruise: CRUISE[preset.key], speed: CRUISE[preset.key] * 0.7, dwell: 0, lastStopIdx: -1,
      stoppedStop: null,
      acc: 0, still: 0, ready: 0, // 지금 걸린 힘, 멎은 지·문 닫힌 지 몇 초
      doorOpen: 0,
      doorSide: "left",
      awaitingBoard: false,
      awaitingAlight: false,
      boardDeclinedStop: null,
      ridden: false,
      hideLeadCar: false,
      mode, // "loop" (끝 지나면 반대편 끝에서 재진입) | "shuttle" (끝에서 회차)
      totalLen, visible: false,
      slots: cars.map((c) => ({
        ...c,
        near: null, far: null, ribs: null, isNear: false, shown: null,
        doorSides: null,
        active: false, wx: 0, wy: 0, wz: 0, yaw: 0, pitch: 0, fx: 0, fz: 1,
      })),
    });
  }

  // ── 선로 성격에 맞게 배치 ──
  // 1) 왕십리~응봉~서울역 복선(길이 > 3000m): 경의중앙선·ITX-청춘·KTX-산천이 선로 2개를 함께 쓴다. 실제처럼 왼쪽 선로로 달린다
  //    (선로가 넷 이상이면 바깥쪽 = 경의중앙선, 안쪽 = KTX · ITX)
  const longCors = corridors.filter((c) => c.total > 3000 && !c.parked && !c.branch && !c.metro);
  const shortCors = corridors.filter((c) => c.total <= 3000 && !c.parked && !c.branch && !c.metro);
  corridors.filter((c) => c.parked && TRAIN_PRESETS[c.parked]).forEach((c) => spawnTrain(c, TRAIN_PRESETS[c.parked], { startS: c.total / 2, mode: "parked" }));
  const midPt = (c) => c.pts[c.pts.length >> 1];
  // 짝이 되는 선로가 진행방향 오른쪽에 오는 방향 = 왼쪽 통행
  const leftHandDir = (cor, other) => {
    const p = midPt(cor), s = cor.cum[cor.pts.length >> 1], tan = corridorTangentAt(cor, s, 1);
    let best = null, bd = Infinity;
    other.pts.forEach((q) => { const d = dist2(p, q); if (d < bd) { bd = d; best = q; } });
    return (best.x - p.x) * -tan.z + (best.z - p.z) * tan.x > 0 ? 1 : -1;
  };
  const isGyeongbu = (c) => c.names.some((n) => /경부선|한강철교/.test(n));
  const gbCors = longCors.filter(isGyeongbu);
  const gjCors = longCors.filter((c) => !isGyeongbu(c));
  const { ktx, itx, gj, line1, line1k, line1x, line1kx, maum } = TRAIN_PRESETS;

  // 1-a) 용산~이촌~한남~옥수~응봉~왕십리 복선(경의중앙·ITX·KTX)
  gjCors.sort((a, b) => midPt(a).x + midPt(a).z - (midPt(b).x + midPt(b).z));
  gjCors.forEach((cor, idx) => {
    const isInner = gjCors.length >= 4 && (idx === 1 || idx === 2);
    const dir = cor.termEnd ? -1 : cor.termStart ? 1 : gjCors.length === 2 ? leftHandDir(cor, gjCors[1 - idx]) : (idx % 2 === 0 ? 1 : -1);
    const kinds = gjCors.length < 4 ? [gj, itx, gj, ktx, gj, itx, gj] : isInner ? [ktx, itx, ktx, itx] : [gj, gj, gj, gj];
    const count = Math.max(kinds.length, Math.round(cor.total / 2100)); // 선로가 길어지면 열차도 늘려 기다리는 시간을 비슷하게 둔다
    for (let k = 0; k < count; k++) {
      const frac = ((k + (idx * 0.19)) % count) / count;
      spawnTrain(cor, kinds[k % kinds.length], { dir, startS: Math.max(120, Math.min(cor.total - 140, frac * cor.total)) });
    }
  });

  // 창동에서 돌아 나올 때 갈아탈 건너편 선로
  { const v = gjCors.filter((c) => c.stops.some((st) => st.turn)); if (v.length === 2) { v[0].mate = v[1]; v[1].mate = v[0]; v.forEach((c) => { c.runDir = trains.find((t) => t.cor === c)?.dir || 1; c.turnStop = c.stops.find((st) => st.turn); }); } }
  // 수인분당선(왕십리~청량리): 한 대는 올라가고 한 대는 내려온다
  corridors.filter((c) => c.branch && TRAIN_PRESETS[c.branch]).forEach((c) => { c.runDir = 1; const st = c.stops.find((x) => !x.terminal); spawnTrain(c, TRAIN_PRESETS[c.branch], { startS: Math.max(100, (st?.s ?? 300) - 200), mode: "branch" }); });

  // 1-b) 서울역~남영~용산~한강철교 6선: 서쪽 두 줄 KTX·ITX-마음, 가운데 두 줄 1호선 급행, 동쪽 두 줄 1호선 완행(남영역 동측 섬식 승강장 정차). 줄마다 왼쪽 통행
  // 선로마다 길이가 달라 가운데 점으로는 순서가 섞인다 → 용산역 안 선로 순서(서쪽부터)로 줄 세운다
  const ysOrder = (c) => c.stops.find((x) => x.name === "용산역")?.routeIdx ?? 99;
  gbCors.sort((a, b) => ysOrder(a) - ysOrder(b) || midPt(a).x + midPt(a).z - (midPt(b).x + midPt(b).z));
  gbCors.forEach((cor, idx) => {
    const pairIdx = Math.floor(idx / 2), mate = gbCors[idx % 2 === 0 ? idx + 1 : idx - 1];
    const dir = mate ? leftHandDir(cor, mate) : (idx % 2 === 0 ? 1 : -1);
    const kinds = pairIdx === 0
      ? [ktx, maum, ktx]
      : pairIdx === 1
        ? (idx % 2 === 0 ? [line1x, line1kx, line1x] : [line1kx, line1x, line1kx])
        : [line1, line1k, line1, line1k];
    const count = kinds.length;
    for (let k = 0; k < count; k++) {
      const frac = ((k + (idx * 0.17)) % count) / count;
      spawnTrain(cor, kinds[k], { dir, startS: Math.max(140, Math.min(cor.total - 160, frac * cor.total)) });
    }
  });
  // 2) 역 구내 전용선과 맵 에디터로 새로 그린 선로: 왕십리역 = 수인분당선 · 경의중앙선, 서울역 = KTX-산천
  let wang = 0;
  shortCors.forEach((cor, idx) => {
    if (cor.names.some((n) => n.includes("3호선"))) { // 3호선: 우측통행 — 남쪽(+s)으로 갈 때 서쪽 선로를 쓴다
      const south = corridorTangentAt(cor, cor.total / 2, 1).z > 0, west = midPt(cor).x < shortCors.filter((c) => c !== cor && c.names.some((n) => n.includes("3호선"))).reduce((s, c) => s + midPt(c).x, 0);
      for (const f of [0.15, 0.62]) spawnTrain(cor, TRAIN_PRESETS.line3, { dir: west === south ? 1 : -1, startS: f * cor.total });
      return;
    }
    if (!cor.stops.length && cor.names.some((n) => /역 [남북]쪽 선로$/.test(n))) return; // 역 안으로 이어지지 않는 선로 도막
    const at = (st) => [...cor.stations, ...cor.names].some((n) => n.includes(st));
    const { ktx, itx, gj, suin } = TRAIN_PRESETS;
    let preset = at("왕십리") ? [suin, gj][wang++ % 2] : at("서울역") ? ktx : [gj, itx, suin, ktx][idx % 4];
    if (makeConsist(preset).totalLen * 1.1 > cor.total) preset = suin; // 짧은 선로에는 짧은 편성만
    if (makeConsist(preset).totalLen > cor.total) return;
    spawnTrain(cor, preset, {
      dir: idx % 2 === 0 ? 1 : -1,
      startS: Math.max(80, Math.min(cor.total - 80, cor.total * (0.28 + (idx % 3) * 0.22))),
      mode: cor.total < 2400 ? "shuttle" : "loop", // 짧은 시종착/단독 선로는 양 끝에서 부드럽게 회차
    });
  });

  // 3) 지하철 지상 구간(2·4·7호선…): 오른쪽 통행. 역에서 끝나는 성수지선은 선로마다 한 대씩 터널과 성수역을 오간다
  const metroCors = corridors.filter((c) => c.metro && TRAIN_PRESETS[c.metro]);
  metroCors.forEach((cor, idx) => {
    const m = midPt(cor), mate = metroCors.filter((c) => c !== cor && c.metro === cor.metro).map((c) => ({ c, d: nearOn(c.pts, m).d })).sort((a, b) => a.d - b.d)[0], preset = TRAIN_PRESETS[cor.metro];
    const dir = mate && mate.d < 30 ? -leftHandDir(cor, mate.c) : 1;
    if (cor.metroTerm) { spawnTrain(cor, preset, { dir: idx % 2 ? cor.metroTerm : -cor.metroTerm, startS: cor.total * (idx % 2 ? 0.25 : 0.7), mode: "shuttle" }); return; }
    const n = Math.max(1, Math.round(cor.total / 2600));
    for (let k = 0; k < n; k++) spawnTrain(cor, preset, { dir, startS: ((k + 0.2 + idx * 0.37) % n) / n * cor.total });
  });

  // 각 코리더별 대표 운행 노선/방향 정보 미리 정리 (승강장 안내 팝업용)
  corridors.forEach((cor) => {
    const trs = trains.filter((t) => t.cor === cor);
    const seen = new Map();
    trs.forEach((t) => { if (!seen.has(t.preset.key)) seen.set(t.preset.key, t.preset); });
    cor.linePresets = [...seen.values()];
    cor.primaryDir = trs.length ? trs[0].dir : 1;
    cor.isShuttle = trs.some((t) => t.mode === "shuttle");
  });

  // ── 다음 역 정보 조회 (LED 전광판 · 안내방송용) ──
  function getNextStopInfo(tr, fromStop = null) {
    const { cor, dir, preset } = tr;
    const stops = cor.stops || [];
    if (fromStop && !stops.includes(fromStop)) fromStop = null; // 건너편 선로로 갈아탄 뒤
    const refS = fromStop ? fromStop.s : tr.s;
    const ahead = stops.filter((st) => st !== fromStop && (st.s - refS) * dir > 20 && stopsAt(preset.key, st));
    ahead.sort((a, b) => Math.abs(a.s - refS) - Math.abs(b.s - refS));
    // 앞에 지상역이 더 없으면 땅속 다음 역(금호·왕십리·이촌…)을 알려 준다
    const under = (st) => { const n = st && metroBeyond(preset.key, st.name, corridorTangentAt(cor, dir > 0 ? cor.total - 4 : 4, dir).z); return n ? { name: `${n}역`, virtual: true, underground: true, s: dir > 0 ? cor.total + 200 : -200 } : null; };
    if (!ahead.length) {
      const last = stops.filter((st) => stopsAt(preset.key, st)).sort((a, b) => (b.s - a.s) * dir)[0], u = under(last);
      if (u) return { nextStop: u, followingStop: null, stationName: u.name, followingName: null, doorSide: "", direction: directionLabelFor(cor, last, dir, preset.key) };
    }
    if (ahead.length) {
      const nextStop = ahead[0];
      const followingStop = ahead[1] || under(nextStop);
      return {
        nextStop,
        followingStop,
        stationName: nextStop.name,
        followingName: followingStop ? followingStop.name : null,
        doorSide: doorSideForStop(cor, nextStop, dir),
        direction: directionLabelFor(cor, fromStop || nextStop, dir, preset.key),
      };
    }
    // 코리더 끝에 다른 역이 없으면 루프/회차 후 다시 들를 첫 역을 안내
    if (stops.length) {
      const mine = stops.filter((st) => stopsAt(preset.key, st));
      if (cor.branch && cor.mate) { const st = cor.mate.stops.filter((x) => stopsAt(preset.key, x))[0]; if (st) return { nextStop: st, followingStop: null, stationName: st.name, followingName: null, doorSide: doorSideForStop(cor.mate, st, 1), direction: directionLabelFor(cor, fromStop || st, dir, preset.key) }; }
      const back = cor.mate && cor.turnStop && (cor.turnStop.s - refS) * dir > -400; // 창동에서 돌아온다 → 바로 뒤의 역이 다음 역이다
      const ordered = dir > 0 !== !!back ? mine : [...mine].reverse();
      if (!ordered.length) return null;
      const wrapStop = back ? ordered[0] : ordered.find((st) => st !== fromStop) || ordered[0];
      return {
        nextStop: wrapStop,
        followingStop: null,
        stationName: wrapStop.name,
        followingName: null,
        doorSide: doorSideForStop(cor, wrapStop, tr.mode === "shuttle" ? -dir : dir),
        direction: directionLabelFor(cor, fromStop || wrapStop, dir, preset.key),
      };
    }
    return null;
  }

  // 앞차까지 남은 거리로 정하는 최고 속도. 선로 끝을 지나 반대편에서 다시 들어오는 것까지 이어서 센다
  const HEADWAY = 70; // 앞차 꽁무니에서 이만큼(raw m) 떨어져 선다
  const branchTrains = () => (branchTrains.list ||= trains.filter((t) => t.mode === "branch"));
  const shareAt = (sh, s) => sh.m0 + ((s - sh.s0) * (sh.m1 - sh.m0)) / (sh.s1 - sh.s0); // 내 거리 → 본선 거리
  // 본선 L의 m 자리에서 dir 쪽으로 앞이 얼마나 비었나
  function freeAhead(L, m, dir, tr) {
    const list = L.loopTrains || (L.loopTrains = trains.filter((t) => t.cor === L && t.mode === "loop"));
    const lap = L.total + tr.totalLen * 1.1;
    let free = Infinity;
    for (const o of list) {
      if (o === tr) continue;
      const st = o.stoppedStop;
      if (st?.siding && !stopsAt(tr.preset.key, st)) continue; // 대피선에 선 전동차는 앞질러 간다
      if (st && !st.siding && tr.mode === "loop" && L.stops.some((x) => x.loop && x.name === st.name && stopsAt(tr.preset.key, x))) continue; // 나는 옆 선로로 드나드니 본선에 선 열차와 안 부딪힌다
      let d = (o.s - m) * dir;
      d = ((d % lap) + lap) % lap;
      free = Math.min(free, d - (o.totalLen + tr.totalLen) / 2);
    }
    for (const o of branchTrains()) {
      if (o === tr || !o.committed) continue;
      for (const sh of o.cor.share) {
        if (sh.cor !== L || o.s - o.totalLen / 2 > sh.s1) continue;
        const at = sh.block ? (dir > 0 ? Math.min(sh.m0, sh.m1) : Math.max(sh.m0, sh.m1)) : shareAt(sh, Math.max(o.s, sh.s0));
        const d = (at - m) * dir, gap = d - tr.totalLen / 2 - (sh.block ? 0 : o.totalLen / 2);
        if (d > 0 && !(sh.block && gap < -20)) free = Math.min(free, gap);
      }
    }
    return free;
  }
  // 앞차도 달리고 있으니 조금 여유 있게 줄인다
  const speedFor = (free) => Math.sqrt(2 * TRAIN_DECEL * 0.6 * Math.max(0, free - HEADWAY));
  function followSpeed(tr) {
    if (tr.mode !== "branch") return speedFor(freeAhead(tr.cor, tr.s, tr.dir, tr));
    let v = Infinity;
    if (tr.committed) for (const sh of tr.cor.share) if (!sh.block && tr.s >= sh.s0 && tr.s < sh.s1) v = Math.min(v, speedFor(freeAhead(sh.cor, shareAt(sh, tr.s), Math.sign(sh.m1 - sh.m0), tr)));
    return v;
  }
  // 수인분당선이 본선에 들어가도(건너가도) 되나: 같이 쓸 구간 앞뒤에 열차가 없어야 한다. 승강장이 한 줄이라 역 쪽에는 한 대만 들어간다
  function mayEnter(tr, cor) {
    if (cor.stops.some((st) => st.terminal) && branchTrains().some((o) => o !== tr && o.committed && (o.cor === cor || (o.cor === cor.mate && o.cor.share.some((sh) => sh.block && o.s - o.totalLen / 2 <= sh.s1))))) return false;
    return cor.share.every((sh) => {
      const dir = sh.cor.runDir || Math.sign(sh.m1 - sh.m0), [lo, hi] = sh.block ? (dir > 0 ? [Math.min(sh.m0, sh.m1), Math.max(sh.m0, sh.m1)] : [Math.max(sh.m0, sh.m1), Math.min(sh.m0, sh.m1)]) : [sh.m0, sh.m0 + dir * tr.totalLen];
      return trains.every((o) => {
        if (o.cor !== sh.cor) return true;
        const to = (lo - o.s) * dir - o.totalLen / 2, past = (o.s - hi) * dir - o.totalLen / 2;
        return past > (sh.block ? 15 : HEADWAY) || to > 520 || (o.stoppedStop && o.dwell > 1 && to > 130);
      });
    });
  }
  // 건너편 선로로 갈아탄다(종착역에서 돌아 나오기)
  function swapToMate(tr, s) {
    const m = tr.cor.mate;
    if (s === undefined) { sampleCorridor(tr.cor, tr.s, pMid); const h = nearOn(m.pts, pMid); s = m.cum[h.i] + (m.cum[h.i + 1] - m.cum[h.i]) * h.t; }
    tr.cor.loopTrains = m.loopTrains = null;
    const was = corridorTangentAt(tr.cor, Math.max(0, Math.min(tr.cor.total, tr.s)), tr.dir);
    tr.cor = m; tr.dir = m.runDir; tr.s = s; tr.path = trainPath(m, tr.preset.key); tr.lastStopIdx = m.turnStop ? m.stops.indexOf(m.turnStop) : -1; tr.stoppedStop = null;
    void was; syncLampDirection(tr);
  }

  // 대피선에 서 있는데 급행이 뒤에서 다가오거나 옆을 지나는 중인가 — 먼저 보내고 떠난다
  function yieldToExpress(tr) {
    const S = tr.stoppedStop;
    if (!S?.siding) return false;
    // 갈라졌다 다시 붙는 선로(청량리역 3·6번): 본선에 서 있거나 곧 설 열차보다 먼저 떠나고, 막 떠났거나 그냥 지나가는 열차는 먼저 보낸다
    if (S.loop) return trains.some((o) => {
      if (o.cor !== tr.cor || o === tr || o.stoppedStop?.name === S.name) return false;
      const d = (o.s - tr.s) * tr.dir, L = (o.totalLen + tr.totalLen) / 2;
      return d > 0 ? d < L + HEADWAY : d > -420 && !stopsAt(o.preset.key, tr.cor.stops.find((x) => x.name === S.name && !x.siding) || S);
    });
    return trains.some((o) => {
      if (o.cor !== tr.cor || stopsAt(o.preset.key, tr.stoppedStop)) return false;
      const d = (tr.s - o.s) * tr.dir; // + = 뒤에서 오는 중
      return d < 720 && d > -((o.totalLen + tr.totalLen) / 2 + HEADWAY);
    });
  }

  // ── 스크린도어 문짝 ──
  const psdRows = [];
  function psdTexture() {
    const c = document.createElement("canvas"); c.width = 64; c.height = 160;
    const g = c.getContext("2d");
    g.fillStyle = "rgba(92,112,118,0.42)"; g.fillRect(0, 0, 64, 160);
    g.fillStyle = "#1d2124"; g.fillRect(0, 0, 64, 7); g.fillRect(0, 153, 64, 7); g.fillRect(0, 74, 64, 12); g.fillRect(0, 0, 6, 160); g.fillRect(58, 0, 6, 160);
    g.fillStyle = "#e0a634"; g.fillRect(6, 132, 52, 11);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }
  corridors.forEach((cor) => cor.stops.forEach((st) => {
    const P = STATION_PSD[st.name];
    if (!P || st.psd === false) return;
    const c = { x: 0, y: 0, z: 0 }; sampleCorridor(cor, st.s, c);
    const tan = corridorTangentAt(cor, st.s, 1), sg = st.platformSideFwd === "left" ? 1 : -1, nx = tan.z * sg, nz = -tan.x * sg;
    psdRows.mat ||= new THREE.MeshStandardMaterial({ map: psdTexture(), transparent: true, side: THREE.DoubleSide, roughness: 0.2, metalness: 0.2, depthWrite: false });
    psdRows.geo ||= new THREE.PlaneGeometry(1, 1);
    const n = P.cars * P.offs.length, mesh = new THREE.InstancedMesh(psdRows.geo, psdRows.mat, n * 2);
    mesh.name = "스크린도어_문짝"; mesh.userData.noCollide = true;
    // 문이 닫혀 있을 때 선로로 걸어 나가지 않게 막는 안 보이는 판
    const wall = new THREE.Mesh(new THREE.BoxGeometry(P.pitch * P.cars * W, P.h * W, 0.1 * W), new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false, colorWrite: false }));
    const x = c.x + nx * P.lat, z = c.z + nz * P.lat, y = c.y + P.base + P.h / 2 + 0.05, yaw = Math.atan2(-tan.z, tan.x);
    wall.position.set(x * W, y * W, z * W); wall.rotation.y = yaw; wall.updateMatrix(); wall.matrixAutoUpdate = false; wall.name = "스크린도어_막음판";
    scene.add(wall); scene.add(mesh);
    const row = { cor, st, P, mesh, x, y, z, tx: tan.x, tz: tan.z, q: new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw), open: -1 };
    psdRows.push(row);
    setPsd(row, 0);
    mesh.computeBoundingSphere();
  }));
  function setPsd(row, open) {
    if (Math.abs(open - row.open) < 0.002) return;
    row.open = open;
    const { P, mesh } = row, m = new THREE.Matrix4(), v = new THREE.Vector3(), sc = new THREE.Vector3(P.half * W, P.h * W, 1), live = TRAIN_PRESETS.gj.cars / 2 * P.pitch;
    let i = 0;
    for (let c = 0; c < P.cars; c++) for (const o of P.offs) {
      const at = (c - (P.cars - 1) / 2) * P.pitch + o, slide = Math.abs(at) < live ? open * P.half * 0.94 : 0;
      for (const k of [-1, 1]) {
        const d = at + k * (P.half / 2 + slide);
        mesh.setMatrixAt(i++, m.compose(v.set((row.x + row.tx * d) * W, row.y * W, (row.z + row.tz * d) * W), row.q, sc));
      }
    }
    mesh.instanceMatrix.needsUpdate = true;
  }
  function updatePsd(fx, fz) {
    for (const row of psdRows) {
      row.mesh.visible = Math.hypot(row.x - fx, row.z - fz) < 620;
      const tr = trains.find((t) => t.cor === row.cor && t.stoppedStop === row.st);
      setPsd(row, tr ? tr.doorOpen || 0 : 0);
    }
  }

  const pMid = { x: 0, y: 0, z: 0 };
  const pF = { x: 0, y: 0, z: 0 };
  const pR = { x: 0, y: 0, z: 0 };

  // 종착역 승강장에 다른 열차가 서 있으면 새 열차를 내보내지 않는다
  const platformBusy = (tr, st) => trains.some((o) => o !== tr && o.cor === tr.cor && Math.abs(o.s - st.s) < (o.totalLen + tr.totalLen) / 2 + HEADWAY);

  function stepTrainPhysics(tr, stepDt) {
    const { cor, preset } = tr;
    if (tr.mode === "parked") return;
    const margin = tr.totalLen * 0.55;

    // 1) 정차 중이면 출입문을 열고 닫은 뒤 출발
    if (tr.dwell > 0 || tr.awaitingBoard || tr.awaitingAlight) {
      const held = tr.awaitingBoard || tr.awaitingAlight;
      if (held) {
        tr.dwell = Math.max(tr.dwell, 1.5);
      } else {
        const wait = yieldToExpress(tr) || (tr.mode === "branch" && tr.stoppedStop?.terminal && tr.dwell < 1.6 && !mayEnter(tr, cor.mate));
        tr.dwell = Math.max(wait ? 1.5 : 0, tr.dwell - stepDt);
      }
      tr.speed = 0; tr.acc = 0; tr.still += stepDt;

      // 역 정차 중엔 문 열기, 출발 1.3초 전부터 문 닫기
      const wantOpen = tr.stoppedStop && !tr.stoppedStop.virtual && tr.still > ARRIVE_HOLD && (held || tr.dwell > 1.3);
      const doorTarget = wantOpen ? 1 : 0;
      const doorStep = DOOR_SPEED * stepDt;
      if (tr.doorOpen < doorTarget) tr.doorOpen = Math.min(doorTarget, tr.doorOpen + doorStep);
      else if (tr.doorOpen > doorTarget) tr.doorOpen = Math.max(doorTarget, tr.doorOpen - doorStep);

      // 문이 아직 덜 닫혔으면 출발을 잠깐 늦춘다
      if (!held && tr.dwell <= 0 && tr.doorOpen > 0.01) {
        tr.dwell = 0.02;
      }
      // 문이 다 닫히면 잠깐 확인하고(차장·기관사 신호) 움직인다
      if (!held && tr.dwell <= 0 && tr.doorOpen <= 0.01 && tr.stoppedStop && tr.ready < DEPART_HOLD) { tr.ready += stepDt; tr.dwell = 0.001; return; }
      // 정차 완료 → 출발 콜백!
      if (!held && tr.dwell <= 0 && tr.doorOpen <= 0.01) {
        const departedStop = tr.stoppedStop;
        tr.stoppedStop = null; tr.still = tr.ready = 0;
        tr.boardDeclinedStop = null;
        if (departedStop) {
          if (tr.mode === "branch" && departedStop.terminal) { const p = departedStop.s; swapToMate(tr, undefined); void p; tr.committed = true; }
          else if (departedStop.turn && tr.ridden && cor.mate && departedStop === cor.turnStop && (tr.dir > 0) === (cor.turnStop.s > cor.total / 2)) swapToMate(tr);
          if (departedStop.terminal && cor.metroTerm && tr.mode === "shuttle") { tr.dir = -cor.metroTerm; syncLampDirection(tr); } // 성수지선: 성수역에서 그대로 돌아 나간다
          onTrainDepart?.(tr, departedStop, getNextStopInfo(tr, departedStop));
          // 종착역에 닿은 열차: 선로 반대편 끝에서 다시 들어온다(타고 있으면 그 자리에서 돌아 나간다)
          if (departedStop.terminal && tr.mode === "loop" && (tr.dir > 0 ? cor.termEnd : cor.termStart)) {
            if (tr.ridden) { tr.dir = -tr.dir; syncLampDirection(tr); } else { tr.s = tr.dir > 0 ? -margin : cor.total + margin; tr.lastStopIdx = -1; tr.speed = tr.cruise * 0.7; }
          }
        }
      }
      return;
    }

    // 주행 중에는 문이 항상 닫혀 있어야 한다
    if (tr.doorOpen > 0) tr.doorOpen = Math.max(0, tr.doorOpen - DOOR_SPEED * stepDt);

    // 다음 정차역(또는 회차 끝점)까지 거리를 계산해 부드럽게 감속한다
    let targetSpeed = Math.min(tr.cruise, curveAt(cor, tr.s, tr.dir > 0 ? "f" : "r")), exact = false; // 굽은 길은 천천히
    let stopTriggerIdx = -1;
    let turnTrigger = false;

    // 정차역 확인
    for (let si = 0; si < cor.stops.length; si++) {
      if (si === tr.lastStopIdx) continue;
      const st = cor.stops[si];
      if (!stopsAt(preset.key, st)) continue;
      const dist = (st.s - tr.s) * tr.dir;
      if (dist > -2.5 && dist < 620) {
        if (dist <= Math.max(0.12, tr.speed * stepDt * 0.6)) {
          tr.s = st.s;
          tr.speed = tr.acc = tr.still = tr.ready = 0;
          tr.dwell = st.dwell || 7.5;
          tr.lastStopIdx = si;
          tr.stoppedStop = st;
          tr.doorSide = doorSideForStop(cor, st, tr.dir);
          stopTriggerIdx = si;
          onTrainStopArrive?.(tr, st, tr.doorSide);
          break;
        }
        if (dist < 14) exact = true;
        targetSpeed = Math.min(targetSpeed, stopSpeed(dist < 14 ? dist : Math.max(14, dist - tr.speed * 0.45)));
      }
    }

    // 앞차와 거리 두기: 같은 선로를 여러 열차가 함께 쓰는 복선에서 앞차 뒤에 서거나 천천히 따라간다
    if (tr.mode === "loop" || tr.mode === "branch") targetSpeed = Math.min(targetSpeed, followSpeed(tr));
    if (tr.mode === "branch" && !tr.committed) { // 본선에 붙기 전에 비었는지 보고, 안 비었으면 그 앞에 선다
      const left = cor.share[0].s0 - tr.totalLen / 2 - 20 - tr.s;
      if (left < 240) { if (mayEnter(tr, cor)) tr.committed = true; else targetSpeed = left < 0.5 ? 0 : Math.min(targetSpeed, Math.sqrt(2 * TRAIN_DECEL * 0.8 * left)); }
    }

    // 회차 모드(shuttle) 끝점 감속
    if (stopTriggerIdx < 0 && tr.mode === "shuttle") {
      const deep = cor.metroTerm && tr.dir !== cor.metroTerm; // 터널 속으로 완전히 들어갔다가 돌아 나온다
      const endS = deep ? (tr.dir > 0 ? cor.total + margin + 260 : -margin - 260) : tr.dir > 0 ? Math.max(margin, cor.total - margin) : Math.min(cor.total - margin, margin);
      const distEnd = (endS - tr.s) * tr.dir;
      if (distEnd <= Math.max(0.12, tr.speed * stepDt * 0.6)) {
        tr.s = endS;
        tr.speed = 0;
        tr.dir = -tr.dir;
        tr.dwell = 5.0;
        tr.lastStopIdx = -1;
        tr.stoppedStop = null;
        syncLampDirection(tr);
        turnTrigger = true;
      } else if (distEnd < 620) {
        if (distEnd < 14) exact = true;
        targetSpeed = Math.min(targetSpeed, stopSpeed(distEnd < 14 ? distEnd : Math.max(14, distEnd - tr.speed * 0.45)));
      }
    }

    if (stopTriggerIdx < 0 && !turnTrigger) {
      // 미는 힘은 빨라질수록 약해지고(전동기 특성), 힘은 갑자기 바뀌지 않는다
      const dv = targetSpeed - tr.speed, push = TRAIN_ACCEL * Math.min(1, (0.42 * tr.cruise) / Math.max(1, tr.speed)) * (1 - 0.25 * (tr.speed / tr.cruise));
      const want = Math.max(-TRAIN_DECEL * 1.5, Math.min(push, dv > 0 ? dv * 0.9 : dv * 2.2)), j = TRAIN_JERK * (want < tr.acc && dv < -1 ? 2.2 : 1) * stepDt;
      tr.acc += Math.max(-j, Math.min(j, want - tr.acc));
      let v = Math.max(0, tr.speed + tr.acc * stepDt);
      if (v > targetSpeed + 2.5) { v = Math.max(targetSpeed + 2.5, tr.speed - TRAIN_DECEL * 2 * stepDt); } // 급하면 비상 제동
      if (exact && (v > targetSpeed || tr.acc < 0)) { tr.acc = Math.max(-TRAIN_DECEL * 1.6, (targetSpeed - tr.speed) / stepDt); v = targetSpeed; } // 마지막 몇 걸음은 정해진 자리에 정확히
      tr.speed = v;
      tr.s += tr.dir * tr.speed * stepDt;

      // 지나친 역 기억 해제 (멀어지면 다음 순환 때 다시 정차)
      if (tr.lastStopIdx >= 0) {
        const prevStop = cor.stops[tr.lastStopIdx];
        if (!prevStop || Math.abs(tr.s - prevStop.s) > 40) tr.lastStopIdx = -1;
      }

      // 🚇 탑승 중인 지상 열차가 선로 끝(터널 입구)에 도달하면 지하 터널 주행으로 자연스럽게 전환
      if (tr.ridden && onRiddenTrainEnterTunnel) {
        const hitEnd = (tr.dir > 0 && tr.s > cor.total + 18 && !cor.termEnd) || (tr.dir < 0 && tr.s < -18 && !cor.termStart);
        if (hitEnd) {
          const clampS = Math.max(0, Math.min(cor.total, tr.s));
          const tan = corridorTangentAt(cor, clampS, tr.dir);
          // 진행 방향 기준 가장 마지막에 지난 실물 역
          const realStops = cor.stops.filter((st) => !st.virtual && stopsAt(preset.key, st));
          const lastSt = tr.dir > 0 ? realStops[realStops.length - 1] : realStops[0];
          if (onRiddenTrainEnterTunnel(tr, { cor, dir: tr.dir, tan, lastStop: lastSt || null })) {
            return;
          }
        }
      }

      if (tr.mode === "branch" && tr.s > cor.total + margin) { swapToMate(tr, -margin); tr.committed = false; return; }
      if (tr.ridden && tr.mode === "loop" && cor.turnStop && cor.mate) { // 타고 있는 KTX·ITX도 선로 끝에서 건너편으로 돌아온다
        const far = cor.turnStop.s > cor.total / 2;
        if (far === tr.dir > 0 && (tr.s - cor.turnStop.s) * tr.dir > 60) { swapToMate(tr); onTrainDepart?.(tr, null, getNextStopInfo(tr)); return; }
      }

      // 루프 모드: 선로 바깥으로 완전히 빠져나가면 반대편 끝(종착역이면 승강장)에서 자연스럽게 재출발
      if (tr.mode === "loop") {
        if (tr.dir > 0 && tr.s > cor.total + margin) {
          const termStop = cor.termStart ? cor.stops.find((st) => st.terminal) : null;
          if (termStop && platformBusy(tr, termStop)) { tr.s -= tr.dir * tr.speed * stepDt; tr.speed = 0; return; }
          if (termStop) {
            tr.s = termStop.s;
            tr.speed = 0;
            tr.dwell = 6.5;
            tr.lastStopIdx = cor.stops.indexOf(termStop);
            tr.stoppedStop = termStop;
            tr.doorSide = doorSideForStop(cor, termStop, tr.dir);
            onTrainStopArrive?.(tr, termStop, tr.doorSide);
          } else {
            tr.s = -margin;
            tr.lastStopIdx = -1;
          }
        } else if (tr.dir < 0 && tr.s < -margin) {
          const termStop = cor.termEnd ? [...cor.stops].reverse().find((st) => st.terminal) : null;
          if (termStop && platformBusy(tr, termStop)) { tr.s -= tr.dir * tr.speed * stepDt; tr.speed = 0; return; }
          if (termStop) {
            tr.s = termStop.s;
            tr.speed = 0;
            tr.dwell = 6.5;
            tr.lastStopIdx = cor.stops.indexOf(termStop);
            tr.stoppedStop = termStop;
            tr.doorSide = doorSideForStop(cor, termStop, tr.dir);
            onTrainStopArrive?.(tr, termStop, tr.doorSide);
          } else {
            tr.s = cor.total + margin;
            tr.lastStopIdx = -1;
          }
        }
      }
    }
  }

  function update(dt, focusWorldX, focusWorldZ, viewRangeRaw = 700) {
    if (!dt || dt <= 0) return;
    const fx = focusWorldX / W, fz = focusWorldZ / W;
    const visR = Math.max(580, viewRangeRaw + 260);
    // X2~X4 배속 주행 시에도 정차역을 지나치지 않도록 물리 갱신을 0.05초 이하로 나눠 수행한다
    const subSteps = Math.max(1, Math.ceil(dt / 0.05));
    const stepDt = dt / subSteps;

    for (let k = 0; k < subSteps; k++) {
      for (const tr of trains) stepTrainPhysics(tr, stepDt);
    }
    updatePsd(fx, fz);

    for (const tr of trains) {
      const { cor, preset } = tr;

      // 2) 시야 거리 컬링 — 플레이어 근처에 있는 열차만 차량별 곡선 자세를 계산해 그린다
      sampleCorridor(tr.path, Math.max(0, Math.min(cor.total, tr.s)), pMid);
      const dxC = pMid.x - fx, dzC = pMid.z - fz;
      // 편성이 길어서 가운데가 멀어도 끝은 가까울 수 있다
      const dist = Math.hypot(dxC, dzC) - tr.totalLen * 0.5;
      if (tr.ridden || dist < visR + LOAD_AHEAD) loadModel(preset);
      const model = models[preset.key];
      const show = (tr.ridden || dist <= visR) && model?.ready;
      if (!show) {
        if (tr.visible) tr.slots.forEach(hideSlot);
        tr.visible = false;
        continue;
      }
      tr.visible = true;
      const leadIdx = tr.dir > 0 ? 0 : tr.slots.length - 1;
      tr.slots.forEach((c, i) => {
        const carS = tr.s + c.at;
        // 선로 양 끝 바깥에 완전히 나가 있는 칸은 숨긴다
        if (carS < -c.front * 1.1 || carS > cor.total + c.front * 1.1) { hideSlot(c); return; }
        sampleCorridor(tr.path, carS + c.bf, pF);
        sampleCorridor(tr.path, carS + c.br, pR);
        const t = c.bf / (c.bf - c.br), x = pF.x + (pR.x - pF.x) * t, y = pF.y + (pR.y - pF.y) * t, z = pF.z + (pR.z - pF.z) * t;
        const d = Math.hypot(x - fx, z - fz);
        if (!tr.ridden && d > visR) { hideSlot(c); return; }
        const yaw = Math.atan2(pF.x - pR.x, pF.z - pR.z);
        const pitch = -Math.atan2(pF.y - pR.y, Math.hypot(pF.x - pR.x, pF.z - pR.z) || 1e-5);
        c.active = true;
        c.wx = x * W; c.wy = y * W; c.wz = z * W;
        c.yaw = yaw; c.pitch = pitch;
        c.fx = Math.sin(yaw); c.fz = Math.cos(yaw);
        // 차체 흔들림: 굽이에서는 안쪽으로 기울고, 달리는 동안 칸마다 조금씩 출렁이며, 출발·제동 때 앞뒤로 끄덕인다
        const vr = Math.min(1, tr.speed / 44), cs = Math.max(0, Math.min(cor.total, carS));
        c.roll = Math.max(-0.05, Math.min(0.05, curveAt(cor, cs, "k") * 16)) * Math.min(1, tr.speed / 9) + vr * (0.0042 * Math.sin(carS * 0.083 + i * 1.7) + 0.0026 * Math.sin(carS * 0.21 + i));
        c.nod = -(tr.acc || 0) * 0.00055 * tr.dir + vr * 0.0011 * Math.sin(carS * 0.12 + i * 2.3);
        c.bob = vr * 0.028 * Math.sin(carS * 0.17 + i * 0.9);

        // 1인칭 탑승 시점(운전자뷰·좌·우측뷰)에서는 타고 있는 선두 칸 외형만 잠시 숨겨 시야를 가리지 않는다
        if (tr.ridden && tr.hideLeadCar && i === leadIdx) {
          if (c.shown) { rootGroup.remove(c.shown); c.shown = null; }
          hideRibs(c);
          return;
        }
        c.isNear = tr.ridden || d < NEAR_R * (c.isNear ? 1.15 : 1);
        const kind = c.isNear ? "near" : "far";
        if (!c[kind]) {
          c[kind] = cloneCar(model[kind][i]);
          syncLamps(tr, c[kind], i);
          if (kind === "near") c.doorSides = attachDoorOverlays(c[kind], preset, i);
        }
        const o = c[kind];
        if (c.shown !== o) { if (c.shown) rootGroup.remove(c.shown); rootGroup.add(o); c.shown = o; }
        o.position.set(c.wx, c.wy + c.bob * W, c.wz);
        o.rotation.y = yaw;
        o.rotation.x = pitch + c.nod;
        o.rotation.z = c.roll;
        o.updateMatrix();
        if (c.isNear) {
          c.bogies ||= ["Front", "Rear"].map((n) => o.getObjectByName(`Car_${i}_Bogie_${n}`));
          turnBogie(c.bogies[0], tr.path, carS + c.bf, yaw);
          turnBogie(c.bogies[1], tr.path, carS + c.br, yaw);
          updateCarDoors(c, tr);
        }
      });
      // 연결부 주름막: 두 칸이 모두 보이면 그 사이를 이어 준다
      for (let k = 1; k < tr.slots.length; k++) {
        const a = tr.slots[k - 1], b = tr.slots[k];
        if (!a.shown || !b.shown) { hideRibs(b); continue; }
        if (!b.ribs) b.ribs = model.ribs[k - 1].map(cloneCar);
        if (!b.ribsOn) { b.ribs.forEach((r) => rootGroup.add(r)); b.ribsOn = true; }
        vA.set(0, model.ribY, -a.rear / MODEL_SCALE).applyMatrix4(a.shown.matrix);
        vB.set(0, model.ribY, b.front / MODEL_SCALE).applyMatrix4(b.shown.matrix);
        b.ribs.forEach((r, i) => {
          const t = (i + 0.5) / b.ribs.length;
          r.position.lerpVectors(vA, vB, t);
          r.quaternion.slerpQuaternions(a.shown.quaternion, b.shown.quaternion, t);
        });
      }
    }
  }
  const vA = new THREE.Vector3(), vB = new THREE.Vector3(), q0 = { x: 0, y: 0, z: 0 }, q1 = { x: 0, y: 0, z: 0 };
  function hideRibs(c) { if (c.ribsOn) { c.ribs.forEach((r) => rootGroup.remove(r)); c.ribsOn = false; } }
  function hideSlot(c) {
    c.active = false;
    if (c.shown) { rootGroup.remove(c.shown); c.shown = null; }
    hideRibs(c);
  }
  function turnBogie(b, cor, s, yaw) {
    sampleCorridor(cor, s + 2.5, q0);
    sampleCorridor(cor, s - 2.5, q1);
    b.rotation.y = Math.atan2(q0.x - q1.x, q0.z - q1.z) - yaw;
    b.updateMatrix();
  }

  // ── 🏄 움직이는 열차 지붕 위 판정 (루프 라이딩) ──
  function getTrainCarRoofAt(wx, wz, refY, activeSlot = null, onlyTrain = null) {
    let best = null;
    for (const tr of trains) {
      if (onlyTrain && tr !== onlyTrain) continue;
      if (!tr.visible || tr.ridden) continue;
      const halfW = tr.preset.halfW * MODEL_SCALE * W;
      const roofH = tr.preset.roofH * MODEL_SCALE * W;
      for (let i = 0; i < tr.slots.length; i++) {
        const c = tr.slots[i];
        if (!c.active) continue;
        const dx = wx - c.wx, dz = wz - c.wz;
        const along = dx * c.fx + dz * c.fz;
        const halfF = c.front * W, halfR = c.rear * W;
        if (along < -halfR - 0.08 || along > halfF + 0.08) continue;
        const side = dx * (-c.fz) + dz * c.fx;
        if (Math.abs(side) > halfW + 0.05) continue;
        const roofY = c.wy + roofH + Math.sin(-c.pitch) * along;
        const isCurrent = activeSlot === c;
        if (refY != null && !isCurrent && refY + 1.05 * W < roofY) continue;
        if (isCurrent && refY != null && Math.abs(refY - roofY) > 1.8 * W) continue;
        if (!best || roofY > best.y) {
          best = { y: roofY, train: tr, slotIdx: i, slot: c, x: c.wx, yBase: c.wy, z: c.wz, yaw: c.yaw };
        }
      }
    }
    return best;
  }

  function getSlotPose(slot) {
    if (!slot || !slot.active) return null;
    return { active: true, x: slot.wx, y: slot.wy, z: slot.wz, yaw: slot.yaw, pitch: slot.pitch, fx: slot.fx, fz: slot.fz };
  }

  // ── 🚉 승강장 위치 감지 + 행선지/열차 도착 안내 + 정차 열차 확인 ──
  const tmpPt = { x: 0, y: 0, z: 0 };
  function getPlatformInfoAt(wx, wz, wy) {
    const rx = wx / W, rz = wz / W, ry = wy / W;
    const nearbyTracks = [];
    for (const cor of corridors) {
      if (!cor.stops.length) continue;
      for (const st of cor.stops) {
        if (st.virtual) continue;
        // 정차 중심 ±145m 구간에서 가장 가까운 선로 점 찾기
        const sMin = Math.max(0, st.s - 145);
        const sMax = Math.min(cor.total, st.s + 145);
        let bestS = st.s, bestD2 = Infinity, bestPt = null;
        for (let s = sMin; s <= sMax; s += 10) {
          sampleCorridor(stopPath(cor, st), s, tmpPt);
          const d2 = (tmpPt.x - rx) ** 2 + (tmpPt.z - rz) ** 2;
          if (d2 < bestD2) { bestD2 = d2; bestS = s; bestPt = { ...tmpPt }; }
        }
        // 정밀 탐색 (±10m 구간을 2m 간격으로)
        for (let s = Math.max(sMin, bestS - 8); s <= Math.min(sMax, bestS + 8); s += 2) {
          sampleCorridor(stopPath(cor, st), s, tmpPt);
          const d2 = (tmpPt.x - rx) ** 2 + (tmpPt.z - rz) ** 2;
          if (d2 < bestD2) { bestD2 = d2; bestS = s; bestPt = { ...tmpPt }; }
        }
        const latDist = Math.sqrt(bestD2);
        // 선로 옆 1.4m ~ 13.5m, 높이차 레일 위 +0.2m ~ +4.1m (2층 대합실 +5.2m 이상은 자동 제외!)
        if (!bestPt || latDist < 1.3 || latDist > 13.5) continue;
        const dy = ry - bestPt.y;
        if (dy < 0.2 || dy > 4.1) continue;

        const tan = corridorTangentAt(stopPath(cor, st), bestS, 1);
        const lx = tan.z, lz = -tan.x; // corridor +s 기준 왼쪽
        const signedLat = (rx - bestPt.x) * lx + (rz - bestPt.z) * lz;
        const playerSideFwd = signedLat >= 0 ? "left" : "right";

        // 이 선로에서 다가오거나 정차 중인 가장 가까운 열차 찾기
        let bestTrain = null, bestEta = Infinity, stoppedTrain = null;
        for (const tr of trains) {
          if (tr.cor !== cor || !stopsAt(tr.preset.key, st)) continue;
          if (tr.stoppedStop === st && (tr.dwell > 0 || tr.awaitingBoard)) {
            stoppedTrain = tr;
            bestTrain = tr;
            bestEta = 0;
            break;
          }
          const dAlong = (st.s - tr.s) * tr.dir;
          if (dAlong > -15 && dAlong < 2600) {
            const eta = Math.max(0, dAlong / Math.max(6, tr.speed || tr.cruise));
            if (eta < bestEta) { bestEta = eta; bestTrain = tr; }
          }
        }
        const effDir = bestTrain ? bestTrain.dir : cor.primaryDir;
        const leadPreset = bestTrain?.preset || cor.linePresets.find((p) => stopsAt(p.key, st)) || TRAIN_PRESETS.gj;
        const direction = directionLabelFor(cor, st, effDir, leadPreset.key);
        const stopLines = [];
        for (const p of cor.linePresets) {
          if (stopsAt(p.key, st) && !stopLines.some((l) => l.label === p.label)) {
            stopLines.push({ key: p.key, label: p.label, short: p.short, color: p.color });
          }
        }
        nearbyTracks.push({
          cor,
          stop: st,
          stationName: st.name,
          latDist,
          playerSideFwd,
          px: bestPt.x - rx, pz: bestPt.z - rz,
          ax: bestPt.x, az: bestPt.z, tx: tan.x, tz: tan.z, // 선로 가운데 점과 방향(승강장 끝 막기·문으로 타기)
          lines: stopLines,
          direction,
          nextTrain: bestTrain,
          etaSec: Number.isFinite(bestEta) ? Math.round(bestEta) : null,
          stoppedTrain,
        });
      }
    }
    if (!nearbyTracks.length) return null;
    nearbyTracks.sort((a, b) => a.latDist - b.latDist);
    // 같은 역의 인접 선로(섬식 승강장 양쪽 최대 2개)만 묶어 보여 준다
    const stationName = nearbyTracks[0].stationName;
    // 상대식 승강장(응봉역)에서는 건너편 승강장의 선로를 빼고 바로 앞 선로만 보여 준다
    const near = nearbyTracks[0];
    const tracks = nearbyTracks.filter((t) => t.stationName === stationName && (t === near || t.px * near.px + t.pz * near.pz < 0)).slice(0, 2);

    // 플레이어가 서 있는 플랫폼에 열차가 정차해 있는지 확인 (가장 가까운 정차 열차 우선)
    let bestStoppedTrain = null;
    for (const tk of tracks) {
      const tr = tk.stoppedTrain;
      if (!tr || tr.ridden || tr.boardDeclinedStop === tk.stop) continue;
      // 플레이어가 서 있는 쪽을 향해 문이 열리도록 보정 (실제 3D 승강장에 서 있으니 확실한 쪽!)
      const sideTowardPlayer = tr.dir > 0 ? tk.playerSideFwd : flipSide(tk.playerSideFwd);
      if (tr.doorOpen < 0.08) tr.doorSide = sideTowardPlayer;
      bestStoppedTrain = {
        train: tr,
        stop: tk.stop,
        stationName,
        lineLabel: tr.preset.label,
        lineColor: tr.preset.color,
        presetKey: tr.preset.key,
        direction: directionLabelFor(tk.cor, tk.stop, tr.dir, tr.preset.key),
        doorOpen: tr.doorOpen,
      };
      break;
    }

    const key = `${stationName}|${tracks.map((t) => `${t.cor.id}:${t.direction}:${t.stoppedTrain ? "S" : t.etaSec != null && t.etaSec < 15 ? "A" : t.etaSec != null ? Math.floor(t.etaSec / 5) : "-"}`).join(",")}`;
    return { key, stationName, tracks, bestStoppedTrain };
  }

  // ── 탑승 중 선두 칸 자세 계산 (카메라 시점용) ──
  const lpF = { x: 0, y: 0, z: 0 }, lpR = { x: 0, y: 0, z: 0 };
  function getTrainLeadPose(tr) {
    if (!tr) return null;
    const leadIdx = tr.dir > 0 ? 0 : tr.slots.length - 1;
    const c = tr.slots[leadIdx];
    const carS = tr.s + c.at;
    // 진행방향 기준 앞/뒤 대차
    const sFwd = tr.dir > 0 ? carS + c.bf : carS + c.br;
    const sRear = tr.dir > 0 ? carS + c.br : carS + c.bf;
    sampleCorridor(tr.path, sFwd, lpF);
    sampleCorridor(tr.path, sRear, lpR);
    const midS = carS;
    const pC = { x: 0, y: 0, z: 0 };
    sampleCorridor(tr.path, midS, pC);
    const dx = lpF.x - lpR.x, dy = lpF.y - lpR.y, dz = lpF.z - lpR.z;
    const horiz = Math.hypot(dx, dz) || 1e-5;
    const yaw = Math.atan2(dx, dz); // 항상 열차 진행방향!
    const pitch = Math.atan2(dy, horiz); // 오르막이면 양수 (버스 car.pitch 부호와 일치)
    return {
      x: pC.x * W,
      y: pC.y * W,
      z: pC.z * W,
      fx: dx / horiz,
      fz: dz / horiz,
      yaw,
      pitch,
      halfLen: Math.max(c.front, c.rear) * W,
      halfW: tr.preset.halfW * MODEL_SCALE * W,
      roofH: tr.preset.roofH * MODEL_SCALE * W,
      leadIdx,
      speed: tr.speed,
    };
  }

  // ── 하차 지점(플랫폼 쪽 열린 문 바로 앞) 계산 ──
  function getDisembarkPoint(tr, stop = null) {
    const st = stop || tr.stoppedStop;
    const sAt = st ? st.s : tr.s;
    const pC = { x: 0, y: 0, z: 0 };
    sampleCorridor(tr.path, sAt, pC);
    const tan = corridorTangentAt(tr.path, sAt, tr.dir);
    // 진행방향 기준 왼쪽 법선 = (tan.z, -tan.x)
    const sideSign = tr.doorSide === "left" ? 1 : -1;
    const nx = tan.z * sideSign, nz = -tan.x * sideSign;
    const latRaw = (tr.preset.halfW + 1.95) * MODEL_SCALE; // 문 바깥 승강장 안전선 안쪽
    const wx = (pC.x + nx * latRaw) * W;
    const wz = (pC.z + nz * latRaw) * W;
    return { wx, wz, railY: pC.y * W, outX: nx, outZ: nz, tanX: tan.x, tanZ: tan.z, doorSide: tr.doorSide };
  }

  function setTrainRidden(tr, on, hideLeadCar = false) {
    if (!tr) return;
    tr.ridden = !!on;
    tr.hideLeadCar = !!hideLeadCar;
  }
  function holdTrainForBoard(tr, hold) {
    if (!tr) return;
    tr.awaitingBoard = !!hold;
    if (hold) tr.dwell = Math.max(tr.dwell, 1.5);
  }
  function declineTrainBoard(tr, stop) {
    if (!tr) return;
    tr.awaitingBoard = false;
    tr.boardDeclinedStop = stop || tr.stoppedStop || true;
    if (tr.dwell > 0) tr.dwell = Math.min(tr.dwell, 1.45);
  }
  function departAfterBoard(tr) {
    if (!tr) return;
    tr.awaitingBoard = false;
    tr.boardDeclinedStop = null;
    if (tr.dwell > 0) tr.dwell = Math.min(tr.dwell, 1.25); // 문이 부드럽게 닫힌 뒤 곧 출발
  }
  // (rx, rz)(raw)에서 가장 가까운 열차 문 가운데 자리와, 그 문과 선로 방향으로 얼마나 어긋났는지
  function nearestDoor(tr, rx, rz) {
    let best = null;
    tr.slots.forEach((c, i) => {
      if (!c.active) return;
      const zs = tr.preset.key === "ktx" && (i === 0 || i === tr.preset.cars - 1) ? [i === 0 ? -6.6 : 6.6] : tr.preset.doorZs;
      const along = (rx - c.wx / W) * c.fx + (rz - c.wz / W) * c.fz;
      for (const z of zs) { const off = Math.abs(along - z * MODEL_SCALE); if (!best || off < best.off) best = { off, x: c.wx / W + c.fx * z * MODEL_SCALE, z: c.wz / W + c.fz * z * MODEL_SCALE }; }
    });
    return best;
  }
  function holdTrainForAlight(tr, hold) {
    if (!tr) return;
    tr.awaitingAlight = !!hold;
    if (hold) tr.dwell = Math.max(tr.dwell, 1.5);
  }

  function presetMatchesPortal(trKey, reqKey) {
    if (!reqKey) return true;
    if (trKey === reqKey) return true;
    if (reqKey === "line1" && (trKey === "line1" || trKey === "line1k")) return true;
    return false;
  }

  // ── 🚇 지하 터널에서 지상 구간으로 올라올 때: 해당 노선·방향 지상 열차를 터널 출구 직전에 준비 ──
  function prepareSurfaceTrainFromPortal({ presetKey, targetStation, approachFrom = "north", fromName = "" } = {}) {
    if (!targetStation) return null;
    const wantVec = approachFrom === "north" ? { x: 0, z: 1 }
      : approachFrom === "south" ? { x: 0, z: -1 }
      : approachFrom === "west" ? { x: 1, z: 0 }
      : { x: -1, z: 0 };

    let best = null;
    let bestScore = -Infinity;
    for (const tr of trains) {
      if (tr.mode === "parked") continue;
      if (!presetMatchesPortal(tr.preset.key, presetKey)) continue;
      const st = tr.cor.stops.find((x) => !x.virtual && x.name === targetStation && stopsAt(tr.preset.key, x));
      if (!st) continue;
      const tan = corridorTangentAt(tr.cor, st.s, tr.dir);
      const raw = tan.x * wantVec.x + tan.z * wantVec.z;
      const flip = tr.mode === "shuttle" && raw < 0; // 오가는 열차는 방향을 돌려서 쓴다
      const dot = Math.abs(raw) > 0 && flip ? -raw : raw, runDir = flip ? -tr.dir : tr.dir;
      // 역에서 터널 입구(선로 끝)까지 거리
      const distBack = runDir > 0 ? st.s : (tr.cor.total - st.s);
      const score = dot * 10 + Math.min(200, distBack) * 0.005 + (tr.ridden ? -5 : 0) + (tr.mode === "branch" ? 0.5 : 0);
      if (score > bestScore) {
        bestScore = score;
        best = { tr, st, distBack, runDir };
      }
    }
    if (!best) return null;
    const { tr, st, distBack, runDir } = best;
    if (runDir !== tr.dir) { tr.dir = runDir; syncLampDirection(tr); }
    // 터널 입구(선로가 시작되는 끝)에서 앞칸만 막 나온 자리. 뒤 칸은 터널 안이라 안 보이다가 차례로 나온다.
    // 앞 역이 "방송만 나오는 역"으로 같은 선로에 있으면(회기 → 청량리) 그 역 자리에서 시작한다
    const mouth = tr.dir > 0 ? 0 : tr.cor.total;
    const vFrom = fromName && tr.cor.stops.find((x) => x.virtual && x.name.replace(/역$/, "") === fromName && (st.s - x.s) * tr.dir > 0);
    const LEAD_OUT = 24; // 앞머리가 터널 밖으로 나온 길이(raw)
    const newS = vFrom ? vFrom.s + tr.dir * 60 : mouth - tr.dir * Math.max(tr.totalLen / 2 - LEAD_OUT, tr.totalLen / 2 + LEAD_OUT - distBack);
    tr.s = newS;
    tr.speed = Math.min(tr.cruise * 0.6, Math.sqrt(2 * TRAIN_DECEL * Math.max(30, (st.s - newS) * tr.dir)));
    tr.dwell = 0;
    tr.stoppedStop = null;
    tr.lastStopIdx = -1;
    tr.awaitingBoard = false;
    tr.awaitingAlight = false;
    tr.boardDeclinedStop = null;
    tr.doorOpen = 0;
    if (tr.mode === "branch" && tr.cor.share?.length) {
      tr.committed = newS >= tr.cor.share[0].s0;
    }
    // 같은 선로에서 바로 앞을 막고 있는 다른 열차가 있으면 살짝 비켜 준다
    for (const o of trains) {
      if (o === tr || o.cor !== tr.cor || o.mode === "parked") continue;
      if (Math.abs(o.s - newS) < 230) {
        o.s = ((o.s + tr.dir * 380) % Math.max(400, tr.cor.total) + Math.max(400, tr.cor.total)) % Math.max(400, tr.cor.total);
        o.stoppedStop = null;
        o.dwell = 0;
      }
    }
    loadModel(tr.preset);
    return tr;
  }

  // 지하에서 올라오기 전에 그 노선 열차 모델을 미리 받아 둔다
  function preloadPreset(key) { const p = TRAIN_PRESETS[key]; if (p) loadModel(p); }

  // ── ☀️ 지하 환승/입장에서 3D 지상 승강장으로 바로 이동할 안전한 좌표 계산 ──
  function getSurfacePlatformSpot({ stationName, presetKey } = {}) {
    if (!stationName) return null;
    const norm = stationName.endsWith("역") ? stationName : `${stationName}역`;
    let best = null;
    let bestRank = -1;
    for (const cor of corridors) {
      if (cor.parked) continue;
      for (const st of cor.stops) {
        if (st.virtual || st.name !== norm) continue;
        if (presetKey && !stopsAt(presetKey, st)) continue;
        const hasMatchTrain = trains.some((t) => t.cor === cor && presetMatchesPortal(t.preset.key, presetKey));
        const rank = (hasMatchTrain ? 4 : 0) + (st.siding ? 0 : 2) + (cor.branch ? 1 : 0);
        if (rank > bestRank) {
          bestRank = rank;
          best = { cor, st };
        }
      }
    }
    if (!best) return null;
    const { cor, st } = best, track = stopPath(cor, st); // 옆 선로에 서는 역(옥수역)은 그 선로 옆 승강장
    const pC = { x: 0, y: 0, z: 0 };
    sampleCorridor(track, st.s, pC);
    const sideFwd = resolveStopPlatformSideFwd(cor, st);
    const tan = corridorTangentAt(track, st.s, 1);
    const sideSign = sideFwd === "left" ? 1 : -1;
    const nx = tan.z * sideSign;
    const nz = -tan.x * sideSign;
    const latRaw = (1.55 + 2.35) * MODEL_SCALE;
    return {
      wx: (pC.x + nx * latRaw) * W,
      wz: (pC.z + nz * latRaw) * W,
      railY: pC.y * W,
      outX: -nx,
      outZ: -nz,
      tanX: tan.x,
      tanZ: tan.z,
      stationName: st.name,
    };
  }

  // 지상 지하철역(metro_station.js)의 스크린도어·행선 안내가 묻는 것: (x, z)(raw)를 지나는 선로의 정차 자리
  function metroStopAt(name, x, z) {
    let best = null; const p = { x: 0, y: 0, z: 0 };
    for (const cor of corridors) { if (!cor.metro) continue; for (const st of cor.stops) { if (st.name !== name) continue; sampleCorridor(cor, st.s, p); const d = Math.hypot(p.x - x, p.z - z); if (d < 4 && (!best || d < best.d)) best = { cor, st, d }; } }
    return best;
  }
  function metroStopState({ cor, st }) { // 문이 열린 정도 + 오는 열차들(가까운 순)
    let open = 0; const next = [];
    for (const tr of trains) { if (tr.cor !== cor) continue; if (tr.stoppedStop === st) { open = tr.doorOpen || 0; next.push({ tr, d: 0, stops: 0 }); continue; } const d = (st.s - tr.s) * tr.dir; if (d > 0) next.push({ tr, d, stops: cor.stops.filter((q) => q !== st && (q.s - tr.s) * tr.dir > -1 && (q.s - tr.s) * tr.dir < d).length }); }
    return { open, next: next.sort((a, b) => a.d - b.d) };
  }

  return {
    corridors,
    trains,
    metroStopAt,
    metroStopState,
    stopsAt,
    update,
    setNight,
    models,
    getTrainCarRoofAt,
    getSlotPose,
    getPlatformInfoAt,
    getTrainLeadPose,
    getNextStopInfo,
    getDisembarkPoint,
    prepareSurfaceTrainFromPortal,
    preloadPreset,
    getSurfacePlatformSpot,
    setTrainRidden,
    holdTrainForBoard,
    declineTrainBoard,
    departAfterBoard,
    holdTrainForAlight,
    nearestDoor,
  };
}
