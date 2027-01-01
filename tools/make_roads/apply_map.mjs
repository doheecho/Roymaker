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

const i0 = src.indexOf("export const ROAD_SEGMENTS = ["), i1 = src.indexOf("\n];", i0);
const lines = src.slice(i0, i1).split("\n"), n0 = lines.length;
const num = "(-?[\\d.]+)", re = new RegExp(`^\\s*\\{ a: \\[${num}, ${num}\\], b: \\[${num}, ${num}\\]`);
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
