// 지하차도 앞 갈림목을 실제 모양으로: node tools/make_roads/apply_map.mjs   (여러 번 돌려도 된다)
// 예전: 한 점에서 옆길이 팔각형으로 꺾여 나갔다. 지금: 큰길이 천천히 넓어지면서 안쪽 차로는 그대로 지하차도로,
// 바깥 두 차로는 나란히 옆길로 빠진다(카카오맵 스카이뷰의 성동지하차도).
// 옆길 = 일방통행 + nodeA/nodeB(본선 마디) + swL/swR(쪽마다 다른 보도 폭).
import fs from "node:fs";
const FILE = new URL("../../map_data.js", import.meta.url);
let src = fs.readFileSync(FILE, "utf8");
const TAG = "// [갈림목]";
const r1 = (v) => Math.round(v * 10) / 10 + 0, P = (p) => `[${r1(p[0])}, ${r1(p[1])}]`;
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k], sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const unit = (v) => { const l = Math.hypot(...v); return [v[0] / l, v[1] / l]; }, right = (u) => [-u[1], u[0]];
const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
const smooth = (t) => t * t * (3 - 2 * t);
const NOSIG = "crosswalkA: false, crosswalkB: false, signalA: false, signalB: false";

// 표시(TAG)가 지워져도(맵 에디터로 저장) 좌표로 찾는다
const key = (a, b) => `${r1(a[0])},${r1(a[1])}>${r1(b[0])},${r1(b[1])}`;
const drop = new Set(), rows = [];
const seg = (a, b, w, o = {}) => {
  drop.add(key(a, b));
  rows.push(`  { a: ${P(a)}, b: ${P(b)}, width: ${w}${o.curve ? `, curve: ${P(o.curve)}` : ""}${o.ex ? `, ${o.ex}` : ""} }, ${TAG} ${o.name || ""}`);
};
// 곡선 f(t)(0~1)를 2차 베지어 n토막으로
function pieces(f, n) {
  const out = [], h = 1e-3, tan = (t) => unit(sub(f(Math.min(1, t + h)), f(Math.max(0, t - h))));
  for (let i = 0; i < n; i++) {
    const t0 = i / n, t1 = (i + 1) / n, a = f(t0), b = f(t1), u = tan(t0), v = tan(t1), d = sub(b, a), det = u[0] * v[1] - u[1] * v[0];
    let c = mix(a, b, 0.5);
    if (Math.abs(det) > 1e-3) { const k = (d[0] * v[1] - d[1] * v[0]) / det; if (k > 0 && k < Math.hypot(...d)) c = add(a, u, k); }
    out.push([a, b, c]);
  }
  return out;
}

// q: { name, far(멀리 있는 끝), end(예전 갈림점), ctrl(큰길 곡선 조절점), w, sw, lanes, J1(교차로 쪽 마디), back(넓어지는 길이), off0, portal }
function fork(q) {
  const u = unit(sub(q.J1, q.end)), L = Math.hypot(...sub(q.J1, q.end)), OFF = 14.3; // 옆길 중심(본선 7.2 + 벽 2.1 + 옆길 반폭 5)
  const big = (t) => [0, 1].map((d) => (1 - t) ** 2 * q.far[d] + 2 * (1 - t) * t * q.ctrl[d] + t * t * q.end[d]);
  let T = 1; for (let acc = 0; acc < q.back; T -= 0.0005) acc += Math.hypot(...sub(big(T), big(T - 0.0005)));
  const N = big(T).map(r1), tail = (t) => big(T + (1 - T) * t);
  const blos = (s, t) => [0, 1].map((d) => (1 - s) * (1 - t) * q.far[d] + ((1 - s) * t + s * (1 - t)) * q.ctrl[d] + s * t * q.end[d]);
  drop.add(key(q.far, q.end)); drop.add(key(q.end, q.far));
  seg(q.far, N, q.w, { curve: blos(0, T), ex: `sidewalk: ${q.sw}, lanes: ${q.lanes}`, name: `${q.name} 큰길` });
  seg(N, q.end, 14.4, { curve: blos(T, 1), ex: `lanes: 4, noLamp: true, ${NOSIG}`, name: `${q.name} 지하차도로 가는 가운데 차로` });
  for (const sd of [1, -1]) { // 진행(큰길 → 교차로) 기준 오른쪽·왼쪽
    const ow = `oneway: ${sd}, lanes: 2, ${NOSIG}`, out = sd > 0 ? "swR" : "swL", nm = `${q.name} ${sd > 0 ? "오른쪽" : "왼쪽"} 옆길`;
    const f = (t) => { const h = 1e-3, c = tail(t), g = t > 1 - 2e-3 ? u : unit(sub(tail(Math.min(1, t + h)), tail(Math.max(0, t - h)))); return add(c, right(g), sd * (q.off0 + (OFF - q.off0) * smooth(t))); };
    const inner = sd > 0 ? "swL" : "swR", sw0 = q.sw, sw1 = 5, ps = pieces(f, 2);
    ps.forEach(([a, b, c], i) => seg(a, b, 10, { curve: c, ex: `sidewalk: 5, ${inner}: 0, ${out}: [${r1(sw0 + (sw1 - sw0) * (i / 2))}, ${r1(sw0 + (sw1 - sw0) * ((i + 1) / 2))}], ${ow}${i ? "" : `, nodeA: ${P(N)}`}`, name: nm }));
    const n = right(u), at = (s) => add(add(q.end, u, s), n, sd * OFF), cut = [0, ...(q.tee[sd] || []), L];
    for (let i = 0; i + 1 < cut.length; i++) seg(at(cut[i]), at(cut[i + 1]), 10, { ex: `sidewalk: 5, ${inner}: 0, ${ow}${i + 2 === cut.length ? `, nodeB: ${P(q.J1)}` : ""}`, name: nm });
    (q.alley[sd] || []).forEach((al) => { drop.add(key(al.a, q.end)); const e = at(al.at); if (al.keep) seg(al.a, e, al.w, { curve: al.curve, ex: al.ex, name: al.name }); });
  }
  q.old.forEach(([a, b]) => { drop.add(key(a, b)); });
  // 굴 지붕 위: 아스팔트 바닥과 화단
  const box = (s0, s1, h, cut) => { const n = right(u), pt = (s, o) => add(add(q.end, u, s), n, o); return [pt(s0, -h + cut), pt(s0, h - cut), pt(s0 + cut, h), pt(s1 - cut, h), pt(s1, h - cut), pt(s1, -h + cut), pt(s1 - cut, -h), pt(s0 + cut, -h)]; };
  return [{ name: `${q.name} 굴 위 바닥`, style: "asphalt", pts: box(q.portal + 1, L + 1, 9.5, 0.1) }, { name: `${q.name} 굴 위 화단`, style: "green", pts: box(q.portal + 5, L - 3, 5.6, 2.2) }];
}

const SW = { name: "성동지하차도 남서쪽", far: [1349.1, -876.2], end: [1413.7, -1006.5], ctrl: [1369.4, -953.8], w: 30, sw: 9, lanes: 8, J1: [1498.2, -1097.2], back: 48, off0: 10, portal: 104,
  tee: { [-1]: [56] }, alley: { [-1]: [{ a: [1241.6, -1212.7], at: 56, keep: true, w: 13, ex: "sidewalk: 4, lanes: 2", name: "고산자로 옆길로" }] },
  old: [[[1413.7, -1006.5], [1435, -1008.5]], [[1435, -1008.5], [1495, -1072.9]], [[1495, -1072.9], [1498.2, -1097.2]], [[1413.7, -1006.5], [1414.2, -1027.9]], [[1414.2, -1027.9], [1441.5, -1057.2]], [[1441.5, -1057.2], [1474.2, -1092.3]], [[1474.2, -1092.3], [1498.2, -1097.2]], [[1442.1, -1004.7], [1498, -1064.7]], [[1409.9, -1034.7], [1465.8, -1094.7]], [[1241.6, -1212.7], [1441.5, -1057.2]]] };
const NE = { name: "성동지하차도 북동쪽", far: [1653.2, -1630.1], end: [1602.4, -1322.9], ctrl: [1636.8, -1435.6], w: 25, sw: 15, lanes: 6, J1: [1565, -1208.9], back: 56, off0: 7.5, portal: 100,
  tee: {}, alley: {}, old: [[[1602.4, -1322.9], [1583.9, -1312.1]], [[1583.9, -1312.1], [1557.8, -1232.3]], [[1557.8, -1232.3], [1565, -1208.9]], [[1602.4, -1322.9], [1610.9, -1303.3]], [[1610.9, -1303.3], [1584.7, -1223.5]], [[1584.7, -1223.5], [1565, -1208.9]], [[1575.9, -1312.6], [1551.6, -1238.5]], [[1617.7, -1298.9], [1593.4, -1224.8]]] };
// 옆길에 붙는 골목(예전에는 갈림점에 붙었다)
NE.alley[1] = [{ a: [1471.4, -1377.6], at: 0, keep: true, w: 10, ex: "sidewalk: 5", name: "고산자로 옆길로" }];
NE.alley[-1] = [{ a: [1644.4, -1318.6], at: 0, keep: true, w: 8, curve: [1631.2, -1320], ex: "sidewalk: 0.9, lanes: 2, crosswalkA: false, signalA: false, signalB: false", name: "고산자로14길 쪽" }];
const islands = [...fork(SW), ...fork(NE)];

// ── 산을 뚫는 터널과 입구까지의 길 ── 자리는 모두 맵 에디터의 브이월드 영상(기준 지도) 위에서 읽은 raw 값(2027-01-02)
// 터널 줄에는 bore(이름)와 boreStyle(입구 벽)만 적는다 — 높이·입구·굴 안은 road_tunnels.js가 만든다
const bore = (a, b, w, lanes, oneway, name, style, curve) => seg(a, b, w, { curve, ex: `sidewalk: 1.2, ${oneway ? "oneway: 1, " : ""}lanes: ${lanes}, bore: "${name}"${style === "concrete" ? "" : `, boreStyle: "${style}"`}`, name });
const half = (v) => Math.round(v * 2) / 2;
// 점 [x, z, 폭]들을 지나는 매끈한 선. u0·u1 = 양 끝 방향을 정해 줄 때. at(s) → { p, w, u }
function line(pts, { u0, u1 } = {}) {
  const P0 = pts.map((p) => [p[0], p[1]]), wd = pts.map((p) => p[2]), n = pts.length, d = P0.slice(1).map((p, i) => Math.hypot(...sub(p, P0[i])));
  const T = P0.map((p, i) => i === 0 ? u0 || unit(sub(P0[1], p)) : i === n - 1 ? u1 || unit(sub(p, P0[n - 2])) : unit(add(add([0, 0], unit(sub(P0[i + 1], p)), d[i - 1]), unit(sub(p, P0[i - 1])), d[i])));
  const f = (i, t) => { const a = 2 * t ** 3 - 3 * t * t + 1, b = t ** 3 - 2 * t * t + t, c = -2 * t ** 3 + 3 * t * t, e = t ** 3 - t * t; return [0, 1].map((k) => a * P0[i][k] + b * T[i][k] * d[i] + c * P0[i + 1][k] + e * T[i + 1][k] * d[i]); };
  const S = [{ s: 0, p: P0[0], w: wd[0] }];
  for (let i = 0; i + 1 < n; i++) for (let k = 1; k <= 24; k++) { const p = f(i, k / 24), q = S[S.length - 1]; S.push({ s: q.s + Math.hypot(...sub(p, q.p)), p, w: wd[i] + (wd[i + 1] - wd[i]) * (k / 24) }); }
  const L = S[S.length - 1].s, pick = (s) => { let i = 1; while (i < S.length - 1 && S[i].s < s) i++; const a = S[i - 1], b = S[i], t = Math.max(0, Math.min(1, (s - a.s) / (b.s - a.s || 1))); return { p: mix(a.p, b.p, t), w: a.w + (b.w - a.w) * t }; };
  return { L, at: (s) => { const q = pick(s); return { ...q, u: s < 0.5 && u0 ? u0 : s > L - 0.5 && u1 ? u1 : unit(sub(pick(Math.min(L, s + 1.5)).p, pick(Math.max(0, s - 1.5)).p)) }; } };
}
// 선을 도로 토막으로. step: 토막 길이, ex(w, i, n) → 덧붙일 값
function lay(ln, name, { step = 32, ex, s0 = 0, s1 = ln.L } = {}) {
  const n = Math.max(1, Math.round((s1 - s0) / step));
  for (let i = 0; i < n; i++) {
    const A = ln.at(s0 + ((s1 - s0) * i) / n), B = ln.at(s0 + ((s1 - s0) * (i + 1)) / n), d = sub(B.p, A.p), det = A.u[0] * B.u[1] - A.u[1] * B.u[0]; let c = null;
    if (Math.abs(det) > 0.02) { const k = (d[0] * B.u[1] - d[1] * B.u[0]) / det; if (k > 0 && k < Math.hypot(...d)) c = add(A.p, A.u, k); }
    const w = half((A.w + B.w) / 2);
    seg(A.p, B.p, w, { curve: c, ex: ex(w, i, n, [s0 + ((s1 - s0) * i) / n, s0 + ((s1 - s0) * (i + 1)) / n]), name });
  }
}
const inner = (i, n, a, b) => [i > 0 || a ? "crosswalkA: false, signalA: false" : "", i < n - 1 || b ? "crosswalkB: false, signalB: false" : ""].filter(Boolean).join(", ");
// 두 방향이 한 길인 큰길. quietA·quietB = 그 끝에 횡단보도·신호를 두지 않음
const big = (pts, name, { sw = 5, lanes = 8, quietA, quietB, step = 90, u0, u1 } = {}) => lay(line(pts, { u0, u1 }), name, { step, ex: (w, i, n) => [`sidewalk: ${sw}, lanes: ${lanes}`, inner(i, n, quietA, quietB)].filter(Boolean).join(", ") });
// 한 방향 찻길(진행 방향대로 적는다). nodeA·nodeB = 갈라져 나온 큰길의 마디
const carr = (ln, name, { nodeA, nodeB, step = 30 } = {}) => lay(ln, name, { step, ex: (w, i, n) => `sidewalk: 1.2, oneway: 1, lanes: ${Math.max(2, Math.round(w / 5.2))}, ${NOSIG}${!i && nodeA ? `, nodeA: ${P(nodeA)}` : ""}${i === n - 1 && nodeB ? `, nodeB: ${P(nodeB)}` : ""}` });
// 나란한 두 찻길 사이(안쪽 가장자리끼리) — 길이 비율 t0~t1. A·B는 둘 다 같은 쪽에서 시작해야 한다. sd: A에서 본 B 쪽(+1 오른쪽)
function between(A, B, sd, t0, t1, style, name, { dir, gap = 3 } = {}) {
  const side = (ln, k, t) => { const q = ln.at(ln.L * t); return add(q.p, right(q.u), k * (q.w / 2 + 1.4)); }, a = [], b = [];
  for (let k = 0; k <= 16; k++) { const t = t0 + ((t1 - t0) * k) / 16, p = side(A, sd, t), q = side(B, -sd, t), u = A.at(A.L * t).u, g = (q[0] - p[0]) * right(u)[0] * sd + (q[1] - p[1]) * right(u)[1] * sd; if (g > gap) { a.push(p); b.push(q); } }
  if (a.length > 2) islands.push({ name, style, dir, pts: [...a, ...b.reverse()] });
}
const rev = (ln) => ({ L: ln.L, at: (s) => { const q = ln.at(ln.L - s); return { ...q, u: [-q.u[0], -q.u[1]] }; } });
const splitOld = (a, b, at, w, ex, name) => { drop.add(key(a, b)); drop.add(key(b, a)); const ps = [a, ...at, b]; for (let i = 0; i + 1 < ps.length; i++) seg(ps[i], ps[i + 1], w, { ex, name }); };

// 금호터널(동호로): 예전에는 산등성이를 곧장 넘어가던 폭 50 길이었다. 남쪽은 금호역 교차로까지 영상의 너비대로
{
  // 금호산 모델(tools/make_sanpark)의 굴 입구 선에 벽이 닿게 3~5m 앞으로 뺀 자리
  const Nw = [-1535.7, 485.8], Ne = [-1509.7, 470.8], Sw = [-1246.2, 927.5], Se = [-1221.1, 911.5], A = [-1679, 257.4], X = [-1140.6, 1082.8], ax = unit(sub(Sw, Nw)), ay = unit(sub(Se, Ne));
  for (const q of [A, [-1212.5, 969.7]]) drop.add(key(q, [-1511.2, 514.7]));
  drop.add(key([-1212.5, 969.7], X)); drop.add(key([-869.5, 1076], [-1212.5, 969.7]));
  const K = [-1604, 363], h = unit(sub(K, A)), K2 = [-1200.7, 991.3], R = [-1183, 1022], h2 = unit(sub(K2, R));
  big([[...A, 40], [-1642.3, 307.3, 41], [...K, 42]], "동호로(약수 쪽)", { sw: 8, lanes: 8, quietA: true, quietB: true, step: 60 });
  const W = line([[...add(K, right(h), 11), 18], [-1590.2, 400, 15], [-1577, 424.7, 14], [-1557, 452.5, 12], [...Nw, 10]], { u0: h, u1: ax }), E = line([[...add(K, right(h), -11.5), 18], [-1550.6, 400, 16], [-1535.4, 424.7, 15], [-1522, 447, 13], [...Ne, 10]], { u0: h, u1: ay });
  carr(W, "금호터널 북쪽 들어가는 길", { nodeA: K }); carr(rev(E), "금호터널 북쪽 나오는 길", { nodeB: K });
  between(W, E, -1, 0.05, 0.99, "green", "금호터널 북쪽 사이 화단");
  const SB = line([[...Sw, 10], [-1235.4, 950.6, 12], [-1219.5, 969.7, 17], [...add(K2, right(h2), -13), 22]], { u0: ax, u1: [-h2[0], -h2[1]] }), NB = line([[...Se, 10], [-1207, 935.2, 12], [-1193.6, 957, 16], [...add(K2, right(h2), 15), 19]], { u0: ay, u1: [-h2[0], -h2[1]] });
  carr(SB, "금호터널 남쪽 나오는 길", { nodeB: K2, step: 16 }); carr(rev(NB), "금호터널 남쪽 들어가는 길", { nodeA: K2, step: 16 });
  between(SB, NB, -1, 0.03, 0.92, "green", "금호터널 남쪽 사이 화단");
  seg(K2, R, 48, { ex: `sidewalk: 6, lanes: 10, ${NOSIG}`, name: "동호로(금호 쪽)" });
  big([[...R, 50], [-1170, 1046, 50], [...X, 50]], "동호로(금호 쪽)", { sw: 6, lanes: 10, quietA: true, step: 90 });
  // 독서당로에서 터널 쪽으로 합치는 길
  const old = (t) => [0, 1].map((d) => (1 - t) ** 2 * [-869.5, 1076][d] + 2 * t * (1 - t) * [-1060.4, 1078.6][d] + t * t * [-1212.5, 969.7][d]), t0 = 0.4, J0 = old(t0).map(r1);
  seg([-869.5, 1076], J0, 20, { curve: mix([-869.5, 1076], [-1060.4, 1078.6], t0), ex: "sidewalk: 10", name: "독서당로" });
  big([[...J0, 14], [-1049, 1046, 14], [-1090, 1026, 13], [-1133, 1008, 13], [...R, 13]], "독서당로에서 금호터널로", { sw: 3, lanes: 2, quietA: true, step: 60, u0: unit(sub(old(t0 + 0.01), J0)) });
  bore(Nw, Sw, 10, 2, 1, "금호터널", "concrete"); bore(Se, Ne, 10, 2, 1, "금호터널", "concrete");
}
// 남산1호터널(삼일대로): 퇴계로2가 ~ 요금소 ~ 굴 ~ 한남1고가 ~ 한남대로
{
  const Nw = [-4270.9, -87.1], Ne = [-4236.2, -107], Sw = [-3179.3, 2061.6], Se = [-3149.5, 2044.5], ax = unit(sub(Sw, Nw)), ay = unit(sub(Se, Ne));
  const Q = [-4837, -1164.2], K = [-4346, -326], h = unit([14, 43]);
  splitOld([-4799.1, -1170.2], [-4923.1, -1150.6], [Q], 34, "sidewalk: 6, lanes: 8", "퇴계로");
  big([[...Q, 40], [-4830, -1127.7, 40], [-4803.7, -1066, 40], [-4754.3, -992, 40], [-4706, -955, 40], [-4606, -905.6, 40], [-4521, -850, 40], [-4459.4, -782, 40], [-4426.5, -720, 40], [-4403.7, -627.7, 40], [-4384.6, -504, 40], [-4366, -405, 40], [...K, 38]], "삼일대로", { lanes: 8, quietB: true, u1: h });
  const W = line([[...add(K, right(h), 10), 18], [-4342.5, -276.8, 20], [-4335, -253.4, 22], [-4309.7, -185, 26], [-4299, -155, 23], [-4287.1, -122.3, 17], [...Nw, 10]], { u0: h, u1: ax });
  const E = line([[...add(K, right(h), -10.5), 19], [-4317.7, -276.8, 25], [-4307, -253.4, 27], [-4276.9, -185, 27], [-4256.6, -155, 25], [-4245.5, -124, 16], [...Ne, 10]], { u0: h, u1: ay });
  carr(W, "남산1호터널 북쪽 들어가는 길", { nodeA: K }); carr(rev(E), "남산1호터널 북쪽 나오는 길", { nodeB: K });
  between(W, E, -1, 0.5, 0.985, "hatch", "남산1호터널 북쪽 사이 바닥", { dir: 20, gap: 4 });
  bore(Nw, Sw, 10, 2, 1, "남산1호터널", "relief"); bore(Se, Ne, 10, 2, 1, "남산1호터널", "relief");
  // 한남1고가: 굴 입구에서 그대로 고가로 나가 한남대로 가운데에 내려앉는다
  const M = [-2774, 2646], hm = unit(sub([-2741.4, 2781.4], M)), rm = right(hm), g = -27.3, y0 = 20;
  const SB = line([[...Sw, 11], [-3157.6, 2099.7, 11], [-3129, 2143.6, 11], [-3093.7, 2190.5, 11], [-3058.8, 2236.7, 11], [-3016, 2264, 11], [-2968, 2291.6, 11], [-2920, 2320, 11], [-2882, 2350, 11], [-2856, 2384, 11], [-2835, 2422, 11], [-2821, 2460, 11], [-2810, 2505, 11], [-2796.5, 2561.7, 11], [-2788, 2596, 11]], { u0: ax });
  const NB = line([[...Se, 11], [-3125.4, 2093.8, 11], [-3101.4, 2139.8, 11], [-3074.8, 2179, 11], [-3034, 2220, 11], [-2989.5, 2249.5, 11], [-2941.6, 2278.5, 11], [-2893.6, 2309.5, 11], [-2856.3, 2343.5, 11], [-2829, 2386, 11], [-2809.5, 2434, 11], [-2798, 2482, 11], [-2788, 2530, 11], [-2776, 2593, 11]], { u0: ay });
  for (const [ln, fwd, nm] of [[SB, true, "한남1고가(한남대교 쪽)"], [NB, false, "한남1고가(남산1호터널 쪽)"]]) {
    const y = (s) => r1(y0 + (-25.3 - y0) * (s / ln.L)), use = fwd ? ln : rev(ln);
    lay(use, nm, { step: 46, ex: (w, i, n, [a, b]) => `kind: "expressway", oneway: 1, lanes: 2, elevA: 1, elevB: 1, deckA: ${y(fwd ? a : ln.L - a)}, deckB: ${y(fwd ? b : ln.L - b)}, ${NOSIG}` });
  }
  const join = (ln, off, fwd, nm) => { const e = ln.at(ln.L), t = add(M, rm, off), l = line([[...e.p, 11], [...t, 11]], { u0: e.u, u1: hm }), ex = `sidewalk: 0, oneway: 1, lanes: 2, ${NOSIG}`; lay(fwd ? l : rev(l), nm, { step: 90, ex: () => `${ex}, ${fwd ? "nodeB" : "nodeA"}: ${P(M)}` }); };
  join(SB, 5.8, true, "한남1고가 내려오는 길"); join(NB, -5.8, false, "한남1고가 올라가는 길");
  // 고가 밑 한남대로: 영상대로 남쪽 방향은 고가 서쪽, 북쪽 방향은 고가 동쪽
  for (const [a, b] of [[[-2863.7, 2313.2], [-2820.5, 2429.4]], [[-2820.5, 2429.4], [-2796.6, 2550]], [[-2796.6, 2550], [-2788.6, 2590.1]], [[-2788.6, 2590.1], [-2772.7, 2670.5]], [[-2751.9, 2582.8], [-2788.6, 2590.1]], [[-2751.9, 2582.8], [-2755.3, 2531.3]], [[-2755.3, 2531.3], [-2773, 2441.1]], [[-2773, 2441.1], [-2799.1, 2357.3]], [[-2799.1, 2357.3], [-2836.6, 2296.5]], [[-2772.7, 2670.5], [-2741.4, 2781.4]], [[-2741.4, 2781.4], [-2710.2, 2892.3]]]) drop.add(key(a, b));
  const one = (pts, nm, o) => lay(line(pts, o), nm, { step: 70, ex: (w, i, n) => `sidewalk: 5, ${o.inn}: 0, oneway: 1, lanes: 4, ${inner(i, n, true, true)}${o.nodeA && !i ? `, nodeA: ${P(o.nodeA)}` : ""}${o.nodeB && i === n - 1 ? `, nodeB: ${P(o.nodeB)}` : ""}` });
  one([[-2863.7, 2313.2, 20], [-2858, 2360, 20], [-2850, 2411, 20], [-2836.5, 2454, 20], [-2828, 2500, 20], [-2812.5, 2562, 20], [-2803, 2598, 19], [...add(M, rm, 19.5), 17]], "한남대로(한남대교 쪽)", { inn: "swL", nodeB: M, u1: hm });
  one([[...add(M, rm, -19.5), 17], [-2758, 2598, 19], [-2755.3, 2531.3, 22], [-2773, 2441.1, 24], [-2799.1, 2357.3, 24], [-2836.6, 2296.5, 24]], "한남대로(남산 쪽)", { inn: "swL", nodeA: M, u0: [-hm[0], -hm[1]] });
  big([[...M, 52], [-2741.4, 2781.4, 52], [-2710.2, 2892.3, 44]], "한남대로", { sw: 6, lanes: 10, quietA: true, step: 120 });
}
// 남산2호터널: 장충단로(국립극장 앞) ~ 이태원. 굴 하나로 왕복 2차로
// 남산3호터널(소공로~녹사평대로): 회현동 ~ 요금소 ~ 굴 ~ 이태원
{
  const N2 = [-3007.1, -118.6], S2 = [-4701, 1725], J2 = [-4941, 2070];
  // 동쪽 끝은 산속에서 휘어 장충단로 쪽을 본다
  bore(S2, [-3893, 676], 9, 2, 0, "남산2호터널", "arch"); bore([-3893, 676], [-3330, 44], 9, 2, 0, "남산2호터널", "arch"); bore([-3330, 44], N2, 9, 2, 0, "남산2호터널", "arch", [-3222, -75]);
  big([[...N2, 10], [-2959, -128.5, 12], [-2902.8, -140.5, 15], [-2860, -150, 15], [-2803.9, -158.8, 15]], "남산2호터널 앞길", { sw: 2.5, lanes: 4, quietA: true, step: 40, u0: unit(sub(N2, [-3222, -75])) });
  big([[...S2, 10], [-4717.6, 1747, 14], [-4737, 1772, 16], [-4756.7, 1797, 18], [-4784.8, 1837, 18], [-4831.2, 1889, 17], [-4865.6, 1932, 15], [-4890, 1968, 14], [-4908, 2012, 14], [...J2, 14]], "남산2호터널 남쪽길", { sw: 2.5, lanes: 4, quietA: true, quietB: true, step: 40, u0: unit(sub(S2, [-3893, 676])) });
  const Nw = [-5670.9, -182.1], Ne = [-5634.5, -233.4], Sw = [-4961.3, 1702.5], Se = [-4935.6, 1683], ax = unit(sub(Sw, Nw)), ay = unit(sub(Se, Ne)), G = [-5828.8, -1000.7], K = [-5655, -590], K3 = [-4930, 1975];
  drop.add(key([-5720, -737.4], G));
  const h = unit(sub(K, [-5668, -640])), h3 = unit(sub([-4928.5, 1940], K3));
  big([[...G, 42], [-5787.8, -971, 42], [-5769, -912.7, 42], [-5745.6, -854, 42], [-5725, -795.5, 42], [-5703.3, -737, 42], [-5682.8, -678, 42], [-5669, -640, 42], [...K, 46]], "소공로", { lanes: 8, quietB: true, u1: h });
  const W = line([[...add(K, right(h), 12), 20], [-5657, -523, 29], [-5658, -474, 30], [-5660, -425, 31], [-5668.8, -344.8, 30], [-5673.2, -306.7, 28], [-5676, -262.7, 23], [-5675.5, -218.8, 15], [...Nw, 10]], { u0: h, u1: ax });
  const E = line([[...add(K, right(h), -13), 20], [-5621, -523, 24], [-5616, -474, 28], [-5612.6, -425, 29], [-5620.5, -350.7, 30], [-5624, -312.6, 27], [-5630, -277.4, 19], [...Ne, 10]], { u0: h, u1: ay });
  carr(W, "남산3호터널 북쪽 들어가는 길", { nodeA: K }); carr(rev(E), "남산3호터널 북쪽 나오는 길", { nodeB: K });
  between(W, E, -1, 0.12, 0.74, "hatch", "남산3호터널 북쪽 사이 바닥", { dir: 20 });
  const SB = line([[...Sw, 10], [-4951.8, 1728.6, 14], [-4944.7, 1758, 15], [-4938, 1781.4, 15], [-4933.5, 1810, 15], [-4929, 1861.7, 16], [-4931.5, 1915, 16], [...add(K3, right(h3), -9), 16]], { u0: ax, u1: [-h3[0], -h3[1]] });
  const NB = line([[...Se, 10], [-4926, 1712, 14], [-4916, 1735, 16], [-4909.5, 1762, 17], [-4906, 1800, 18], [-4905.5, 1850, 18], [-4911, 1910, 17], [...add(K3, right(h3), 9), 16]], { u0: ay, u1: [-h3[0], -h3[1]] });
  carr(SB, "남산3호터널 남쪽 나오는 길", { nodeB: K3 }); carr(rev(NB), "남산3호터널 남쪽 들어가는 길", { nodeA: K3 });
  between(SB, NB, -1, 0.02, 0.2, "green", "남산3호터널 남쪽 사이 화단"); between(SB, NB, -1, 0.21, 0.28, "hatch", "남산3호터널 남쪽 안전지대", { dir: 20 }); between(SB, NB, -1, 0.34, 0.52, "green", "남산3호터널 남쪽 가운데 화단"); between(SB, NB, -1, 0.53, 0.75, "hatch", "남산3호터널 남쪽 안전지대", { dir: 20 });
  // 녹사평대로: 이태원로(녹사평역 앞)까지
  const N3 = [-5127, 3464.9], sw3 = [-5170, 3420], se3 = [-5047.5, 3548];
  for (const [a, b] of [[[-5190, 2400], [-5220, 2900]], [[-5220, 2900], sw3]]) drop.add(key(a, b));
  big([[...K3, 34], [-4935, 2045, 36], [...J2, 36]], "녹사평대로", { lanes: 8, quietA: true, quietB: true, u0: [-h3[0], -h3[1]] });
  big([[...J2, 36], [-4950, 2094, 36], [-4963.7, 2143, 36], [-4974.4, 2182, 36], [-4999, 2267.5, 36], [-5016.8, 2355, 36], [-5037, 2430, 36], [-5054.6, 2495.4, 36], [-5071.5, 2560.6, 36], [-5089, 2625.7, 36], [-5107.3, 2690.8, 36], [-5125.5, 2749.5, 38], [-5141, 2798.6, 38]], "녹사평대로", { lanes: 8, quietA: true });
  big([[-5141, 2798.6, 38], [-5154, 2886.6, 38], [-5156, 2945, 38], [-5154, 3033, 38], [-5150, 3100, 38], [-5146.5, 3165, 38], [-5142, 3230, 38], [-5135.4, 3295, 38], [-5127, 3360.6, 36], [...N3, 34]], "녹사평대로", { lanes: 8 });
  splitOld(sw3, se3, [N3], 26, "", "이태원로");
  bore(Nw, Sw, 10, 2, 1, "남산3호터널", "stone"); bore(Se, Ne, 10, 2, 1, "남산3호터널", "stone");
}

const i0 = src.indexOf("export const ROAD_SEGMENTS = ["), i1 = src.indexOf("\n];", i0);
const lines = src.slice(i0, i1).split("\n"), n0 = lines.length;
const num = "(-?[\\d.]+)", re = new RegExp(`^\\s*\\{ a: \\[${num}, ${num}\\], b: \\[${num}, ${num}\\]`);
if (!lines.some((l) => l.includes(TAG)) && src.includes("export const ROAD_ISLANDS = [")) {
  console.error("맵 에디터로 저장해 표시(// [갈림목])가 지워졌다. 이대로 돌리면 길이 두 겹이 된다 — 그냥 에디터로 고치거나, 에디터 저장 전 map_data.js의 ROAD_SEGMENTS에서 시작할 것");
  process.exit(1);
}
const keep = lines.filter((l) => { if (l.includes(TAG)) return false; const m = l.match(re); return !(m && drop.has(key([+m[1], +m[2]], [+m[3], +m[4]]))); });
// 지하차도 들머리(가운데 차로)에는 가로등을 세우지 않는다 — 옆길과 사이라 길 한복판이 된다
const MOUTH = new Set([key([1413.7, -1006.5], [1427.3, -1021.1]), key([1595.5, -1302], [1602.4, -1322.9])]);
keep.forEach((l, i) => { const m = l.match(re); if (m && !l.includes("noLamp") && MOUTH.has(key([+m[1], +m[2]], [+m[3], +m[4]]))) keep[i] = l.replace(", lanes: 4", ", lanes: 4, noLamp: true"); });
if (!/[,[]\s*(\/\/.*)?$/.test(keep[keep.length - 1])) keep[keep.length - 1] += ",";
console.log(`도로 ${n0}줄 → ${keep.length} + ${rows.length}`);
src = src.slice(0, i0) + [...keep, ...rows].join("\n") + src.slice(i1);
// 교통섬(맵 에디터는 이 목록을 그대로 둔다)
const isl = `export const ROAD_ISLANDS = [ // 교통섬·지하차도 굴 위 바닥(tools/make_roads/apply_map.mjs). style: green 화단 / block 보도블록 섬 / asphalt 바닥 / hatch 빗금 안전지대\n${islands.map((s) => `  { name: "${s.name}", style: "${s.style}", pts: [${s.pts.map(P).join(", ")}] },`).join("\n")}\n];\n`;
const j0 = src.indexOf("export const ROAD_ISLANDS = [");
if (j0 >= 0) src = src.slice(0, j0) + isl + src.slice(src.indexOf("\n];\n", j0) + 4);
else src = src.replace("export const TREES = ", `${isl}export const TREES = `);
fs.writeFileSync(FILE, src);
