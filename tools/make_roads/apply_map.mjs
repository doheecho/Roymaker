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

// ── 산을 뚫는 터널과 입구까지의 길 ── 입구 자리는 카카오 스카이뷰에서 읽어 브이월드 기준(geo.mjs)으로 바꾼 값
// 터널 줄에는 bore(이름)와 boreStyle(입구 벽)만 적는다 — 높이·입구·굴 안은 road_tunnels.js가 만든다
function spline(pts, w, ex, name, o = {}) { // 점들을 지나는 매끈한 길
  const tan = pts.map((p, i) => unit(sub(pts[Math.min(pts.length - 1, i + 1)], pts[Math.max(0, i - 1)])));
  for (let i = 0; i + 1 < pts.length; i++) {
    const a = pts[i], b = pts[i + 1], d = sub(b, a), u = tan[i], v = tan[i + 1], det = u[0] * v[1] - u[1] * v[0];
    let c = null;
    if (Math.abs(det) > 0.02) { const k = (d[0] * v[1] - d[1] * v[0]) / det, m = (u[0] * d[1] - u[1] * d[0]) / det; if (k > 0 && m > 0 && k < Math.hypot(...d) * 1.5) c = add(a, u, k); }
    const fl = [i > 0 ? "crosswalkA: false, signalA: false" : o.a || "", i < pts.length - 2 ? "crosswalkB: false, signalB: false" : o.b || ""].filter(Boolean).join(", ");
    seg(a, b, w, { curve: c, ex: [ex, fl].filter(Boolean).join(", "), name });
  }
}
const bore = (a, b, w, lanes, oneway, name, style, curve) => seg(a, b, w, { curve, ex: `sidewalk: 1.2, ${oneway ? "oneway: 1, " : ""}lanes: ${lanes}, bore: "${name}"${style === "concrete" ? "" : `, boreStyle: "${style}"`}`, name });
// 쌍굴 앞: 큰길 끝 K에서 두 일방통행으로 갈라져 각 입구로. h = K에서 터널 쪽을 보는 방향, inP = 들어가는 굴(오른쪽), outP = 나오는 굴(왼쪽), ax = 굴 안쪽 방향
function twin(K, h, inP, outP, ax, off, str, name) {
  const n = right(h), W1 = 10, edges = [];
  for (const [P0, sd] of [[inP, 1], [outP, -1]]) {
    const A = add(K, n, sd * off), Q = add(P0, ax, -str), L = Math.hypot(...sub(Q, A)) * 0.8;
    const f = (t) => { const a = 2 * t ** 3 - 3 * t * t + 1, b = t ** 3 - 2 * t * t + t, c = -2 * t ** 3 + 3 * t * t, d = t ** 3 - t * t; return [0, 1].map((i) => a * A[i] + b * h[i] * L + c * Q[i] + d * ax[i] * L); };
    const ex = `sidewalk: 1.2, oneway: 1, lanes: 2, ${NOSIG}`, ps = pieces(f, 2);
    if (sd > 0) { ps.forEach(([a, b, c], i) => seg(a, b, W1, { curve: c, ex: ex + (i ? "" : `, nodeA: ${P(K)}`), name: `${name} 들어가는 길` })); seg(Q, P0, W1, { ex, name: `${name} 들어가는 길` }); }
    else { seg(P0, Q, W1, { ex, name: `${name} 나오는 길` }); [...ps].reverse().forEach(([a, b, c], i) => seg(b, a, W1, { curve: c, ex: ex + (i === 1 ? `, nodeB: ${P(K)}` : ""), name: `${name} 나오는 길` })); }
    const e = []; for (let k = 0; k <= 16; k++) { const t = k / 16, h2 = 1e-3, u = unit(sub(f(Math.min(1, t + h2)), f(Math.max(0, t - h2)))); e.push(add(f(t), right(u), -sd * (W1 / 2 + 1.3))); }
    e.push(add(add(P0, ax, -4), right(ax), -sd * (W1 / 2 + 2.4))); edges.push(e);
  }
  // 두 길 사이 화단(3m 넘게 벌어진 뒤부터)
  const gap = (k) => (edges[0][k][0] - edges[1][k][0]) * n[0] + (edges[0][k][1] - edges[1][k][1]) * n[1], k0 = edges[0].findIndex((_, k) => gap(k) > 3);
  return k0 < 0 ? [] : [{ name: `${name} 사이 화단`, style: "green", pts: [...edges[0].slice(k0), ...edges[1].slice(k0).reverse()] }];
}
// 금호터널(동호로): 예전에는 산등성이를 곧장 넘어가던 폭 50 길이었다
{
  const out = (p, q, d) => { const t = unit(sub(p, q)); return add(p, t, d).map(r1); }, N0 = [-1539.8, 498.2], N1 = [-1516.7, 483.2], S0 = [-1255, 921.3], S1 = [-1226.4, 904.4]; // 스카이뷰에서 읽은 입구
  // 금호산 모델(tools/make_sanpark)의 굴 입구 선에 벽이 딱 닿게 2~4m 앞으로 뺀다
  const Nw = out(N0, S0, 5.1), Ne = out(N1, S1, 3.5), Sw = out(S0, N0, 6.1), Se = out(S1, N1, 5.2), A = [-1679, 257.4], J = [-1212.5, 969.7], u = unit(sub([-1511.2, 514.7], A)), v = unit(sub(J, [-1511.2, 514.7]));
  drop.add(key(A, [-1511.2, 514.7])); drop.add(key(J, [-1511.2, 514.7]));
  const K = add(A, u, 180).map(r1), K2 = add(J, v, -16).map(r1);
  seg(A, K, 30, { ex: "sidewalk: 10, lanes: 8", name: "동호로(약수 쪽)" });
  seg(K2, J, 34, { ex: "sidewalk: 8, lanes: 8, crosswalkA: false, signalA: false", name: "동호로(금호 쪽)" });
  islands.push(...twin(K, u, Nw, Ne, unit(sub(Sw, Nw)), 9.5, 30, "금호터널 북쪽"), ...twin(K2, [-v[0], -v[1]], Se, Sw, unit(sub(Ne, Se)), 12, 8, "금호터널 남쪽"));
  bore(Nw, Sw, 10, 2, 1, "금호터널", "concrete"); bore(Se, Ne, 10, 2, 1, "금호터널", "concrete");
}
// 남산1호터널(삼일대로): 퇴계로2가 ~ 한남동
{
  const Nw = [-4280.6, -80.6], Ne = [-4239.5, -99.4], Sw = [-3192.1, 2066.4], Se = [-3162.2, 2045.7], K = [-4345, -302], K2 = [-3112, 2136], J = [-3046.7, 2147.9];
  spline([[-4799.1, -1170.2], [-4798.4, -1040.4], [-4747.3, -971.9], [-4670.6, -924], [-4585.4, -869.2], [-4508.7, -800.8], [-4457.6, -723.7], [-4423.5, -629.6], [-4389.5, -492.7], [-4377.5, -407.1], K], 26, "sidewalk: 5, lanes: 6", "삼일대로", { b: "crosswalkB: false, signalB: false" });
  islands.push(...twin(K, unit(sub(K, [-4377.5, -407.1])), Nw, Ne, unit(sub(Sw, Nw)), 8, 40, "남산1호터널 북쪽"), ...twin(K2, unit(sub(K2, J)), Se, Sw, unit(sub(Ne, Se)), 7, 34, "남산1호터널 남쪽"));
  seg(K2, J, 24, { ex: "sidewalk: 5, lanes: 6, crosswalkA: false, signalA: false", name: "삼일대로(한남동 쪽)" });
  bore(Nw, Sw, 10, 2, 1, "남산1호터널", "relief"); bore(Se, Ne, 10, 2, 1, "남산1호터널", "relief");
}
// 남산2호터널: 장충단로(국립극장 앞) ~ 이태원. 굴 하나로 왕복 2차로
// 남산3호터널(소공로~녹사평대로): 회현동 ~ 이태원
{
  const N2 = [-3011.4, -115.1], S2 = [-4702.4, 1725.4], J23 = [-4938.3, 1973];
  // 동쪽 끝은 산속에서 휘어 장충단로 쪽을 본다
  bore(S2, [-3893, 676], 9, 2, 0, "남산2호터널", "arch"); bore([-3893, 676], [-3330, 44], 9, 2, 0, "남산2호터널", "arch"); bore([-3330, 44], N2, 9, 2, 0, "남산2호터널", "arch", [-3225.6, -73.5]);
  spline([N2, [-2960, -125]], 9, "sidewalk: 3, lanes: 2", "남산2호터널 앞길", { a: "crosswalkA: false, signalA: false", b: "crosswalkB: false, signalB: false" });
  spline([[-2960, -125], [-2903.7, -137.9], [-2861.1, -148.6], [-2803.9, -158.8]], 14, "sidewalk: 4, lanes: 4", "남산2호터널 앞길", { a: "crosswalkA: false, signalA: false" });
  spline([S2, [-4742, 1768]], 9, "sidewalk: 3, lanes: 2", "녹사평대로58길", { a: "crosswalkA: false, signalA: false", b: "crosswalkB: false, signalB: false" });
  spline([[-4742, 1768], [-4805.4, 1832], [-4875, 1905], J23], 14, "sidewalk: 4, lanes: 4", "녹사평대로58길", { a: "crosswalkA: false, signalA: false" });
  const Nw = [-5681.2, -182.6], Ne = [-5641.3, -234], Sw = [-4972.2, 1699.7], Se = [-4944.1, 1682.8], K = [-5674, -440], K3 = [-4934, 1862];
  spline([[-5720, -737.4], [-5694, -590], K], 32, "sidewalk: 5, lanes: 8", "소공로", { a: "crosswalkA: false, signalA: false", b: "crosswalkB: false, signalB: false" });
  islands.push(...twin(K, unit(sub(K, [-5694, -590])), Nw, Ne, unit(sub(Sw, Nw)), 10.5, 44, "남산3호터널 북쪽"), ...twin(K3, unit(sub(K3, J23)), Se, Sw, unit(sub(Ne, Se)), 10.5, 44, "남산3호터널 남쪽"));
  seg(K3, J23, 32, { ex: "sidewalk: 5, lanes: 8, crosswalkA: false, signalA: false", name: "녹사평대로" });
  drop.add(key([-5190, 2400], [-5220, 2900]));
  spline([J23, [-4984.3, 2152.7], [-5043.9, 2358.1], [-5086.5, 2529.2], [-5146.2, 2768.8], [-5220, 2900]], 32, "sidewalk: 5, lanes: 8", "녹사평대로");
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
