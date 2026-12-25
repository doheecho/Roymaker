// 옥수역 일대를 map_data.js에 넣는다(다시 돌리면 예전 옥수역 줄을 지우고 새로 넣는다). 선로 자리표(STATION_RAILS)는 railway.js에 넣는다.
// 쓰는 법: node tools/make_oksu/apply_map.mjs
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
import { O, BASE, PIT, DECK, RAIL3, RAILJ, ROAD_OFF, C3, J, D, GN, GS, K, S3, SJ, Path, onJ, groundN, PITS, RAMP } from "./layout.mjs";
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../"), MD = ROOT + "map_data.js", RJ = ROOT + "railway.js";
const { RIVERS } = await import(ROOT + "river_data.js");
const f = (v) => String(Math.round(v * 10) / 10), pt = (p) => `[${p.map(f).join(", ")}]`;
// ── 도로: 길(path)에서 옆으로 u 비킨 선을 곡선 조각으로 ──
function road(p, u, ss, o, deck) {
  const out = [];
  for (let i = 1; i < ss.length; i++) {
    const [s0, s1] = [ss[i - 1], ss[i]], a = o.A && i === 1 ? o.A : p.P(s0, u), b = o.B && i === ss.length - 1 ? o.B : p.P(s1, u), m = p.P((s0 + s1) / 2, u), c = [0, 1].map((k) => 2 * m[k] - (a[k] + b[k]) / 2);
    const bend = Math.hypot(m[0] - (a[0] + b[0]) / 2, m[1] - (a[1] + b[1]) / 2) > 0.4;
    // o.gap = [길에서의 거리 두 개] — 그 사이 바깥 난간을 튼다(육교 계단참)
    let gap = ""; if (o.gap && s0 <= o.gap[0] && s1 >= o.gap[1]) { const L = (e) => { let l = 0; for (let k = 1; k <= 20; k++) { const A = p.P(s0 + ((e - s0) * (k - 1)) / 20, u), B = p.P(s0 + ((e - s0) * k) / 20, u); l += Math.hypot(B[0] - A[0], B[1] - A[1]); } return f(l); }; gap = `, railGap: "${u > 0 ? "R" : "L"}:${L(o.gap[0])}-${L(o.gap[1])}"`; }
    out.push(`  { a: ${pt(a)}, b: ${pt(b)}, width: ${o.w}${bend ? `, curve: ${pt(c)}` : ""}${o.sw ? `, sidewalk: ${o.sw}` : ""}${o.rest || ""}${gap}${deck ? `, deckA: ${f(deck(s0))}, deckB: ${f(deck(s1))}` : ""} },`);
  }
  return out;
}
const cut = (a, b, d) => { const n = Math.max(1, Math.round((b - a) / d)); return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n); };
const roads = [], N0 = [-1038.1, 1666.8], N1 = C3.P(C3.sz(1738), 5), S0 = [50.8, 4033.8], g0 = C3.sz(1838), YE = -43.2;
const yDeck = BASE + DECK, dk = (s) => (s < S3.n ? -25.6 + ((yDeck + 25.6) * (s - g0)) / (S3.n - g0) : s < S3.s + 30 ? yDeck : yDeck + ((YE - yDeck) * (s - S3.s - 30)) / (C3.len + 45 - S3.s - 30));
roads.push(`  { a: ${pt(N0)}, b: ${pt(N1)}, width: 36, sidewalk: 8, lanes: 6 },`);
for (const [g, w] of [[1, 1], [-1, -1]]) {
  const u = g * ROAD_OFF, R = `, oneway: ${w}, lanes: 2`;
  roads.push(...road(C3, u, [C3.sz(1738), g0], { w: 14, sw: 3, rest: `, railing: true${R}`, A: N1 }));
  const e = C3.len - 190; roads.push(...road(C3, u, [...cut(g0, S3.s + 30, 75), ...cut(S3.s + 30, e, 300).slice(1)], { w: 14, sw: 3, gap: [S3.a - 36.8, S3.a - 33.4], rest: `, railing: true${R}, bridge: true, girder: "#3f88bd"` }, dk));
  roads.push(...road(C3, u * 0.6, [e, C3.len], { w: 14, sw: 3, rest: `, railing: true${R}, bridge: true, girder: "#3f88bd"`, A: C3.P(e, u), B: S0 }, (s) => (s === C3.len ? YE : dk(s))));
}
const k0 = K.sAt(-1067, 2297); roads.push(...road(K, 0, [0, k0], { w: 14, sw: 4, rest: ", lanes: 4" }), ...road(K, 0, cut(k0, K.len, 75), { w: 18, sw: 4, rest: ", lanes: 4" }));
const node = D.sAt(-640, 2250), KN = K.P(K.len, 0); roads.push(...road(D, 0, cut(0, node, 130), { w: 26, sw: 4, rest: ", lanes: 6", B: KN }), ...road(D, 0, cut(node, D.len, 95), { w: 26, sw: 4, rest: ", lanes: 6", A: KN }));
const R1 = new Path([[-1067, 2297], [-1092, 2190], [-1160, 2085], [-1203, 2005], [-1212, 1900], [-1211, 1814]]); roads.push(...road(R1, 0, cut(0, R1.len, 110), { w: 10, sw: 3, rest: ", lanes: 2", A: K.P(k0, 0), B: [-1211, 1814] }));
for (const [p, w] of [[GN, 1], [GS, -1]]) roads.push(...road(p, 0, cut(0, p.len, 150), { w: 22, rest: `, kind: "expressway", oneway: ${w}, lanes: 4, elevA: 1, elevB: 1` }, () => BASE + 1));
// 한남역 쪽에서 온 길과 잇기: 두무개길 → 서빙고로, 강변북로 두 줄
roads.push(`  { a: ${pt(D.P(D.len, 0))}, b: [-1261.7, 2991], width: 20, lanes: 4 },`, `  { a: ${pt(GN.P(GN.len, 0))}, b: [-1166, 2993], width: 24, kind: "expressway", oneway: 1, lanes: 4, elevA: 1, deckA: ${f(BASE + 1)}, deckB: -43.1 },`, `  { a: ${pt(GS.P(GS.len, 0))}, b: [-1135.4, 3007.3], width: 24, kind: "expressway", oneway: -1, lanes: 4, elevA: 1, elevB: 7, deckA: ${f(BASE + 1)}, deckB: -43.1 },`);
// ── 선로 ──
const mid = (p, s) => pt(p.P(s, 0)), rails = [
  // 역 안은 4선, 역과 역 사이는 2선(바깥 두 줄이 본선에서 갈라졌다 붙는다)
  `  { name: "옥수역~응봉역 선로", pts: [${mid(J, SJ.n)}, [-500, 2222], [-400, 2137], [-300, 2055], [-200, 1965], [-120, 1880], [-60, 1838], [52, 1748], [213, 1660], [420, 1585], [720, 1435], [1020, 1230], [1180, 1130], [1262, 1052], [1303.8, 986.1]], tracks: 4, endTracks: 2, mergeLen: 240, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },`,
  `  { name: "옥수역~한남역 선로", pts: [${mid(J, SJ.s)}, [-938, 2596], [-1000, 2680], [-1045, 2748], [-1092, 2812], [-1160, 2898], [-1240, 3000], [-1325, 3205], [-1415, 3400], [-1505, 3600], [-1600, 3820], [-1650, 3932], [-1700, 4036], [-1750, 4116], [-1801, 4178], [-1853, 4232], [-1928.8, 4295.5]], tracks: 4, endTracks: 2, mergeLen: 220, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },`,
  `  { name: "3호선 옥수역 북쪽 고가", pts: [${mid(C3, C3.sz(1826))}, ${[1880, 1930, 1980, 2030].map((z) => mid(C3, C3.sz(z))).join(", ")}, ${mid(C3, S3.n)}], tracks: 2, gap: 5.6, fence: "none", bridge: true, yA: ${f(BASE + RAIL3 - 0.62)} },`,
  `  { name: "3호선 동호대교 철교", pts: [${mid(C3, S3.s)}, ${[2440, 2500, 2600, 2667, 2905, 3425].map((z) => mid(C3, C3.sz(z))).join(", ")}, ${mid(C3, C3.sz(3930))}], tracks: 2, gap: 5.6, fence: "none", bridge: true, bridgeStyle: "truss", bridgeColor: "#d0702c", trussFrom: 240, yB: -48.5 },`,
];
// ── 땅: 평지·비탈·둔치 ──
const shapes = [], quad = (nm, P, h, walls) => shapes.push(`  { name: "${nm}"${h != null ? `, h: ${f(h)}` : ""}${walls === false ? ", walls: false" : ""}, pts: [${P.map(pt).join(", ")}] },`);
const dn = D.p.map((q, i) => D.P(D.c[i], 19)).map((q) => onJ(q)), bank = []; // [J 거리, 옆 거리]
RIVERS.filter((r) => r.k === "b" && r.n === "한강").forEach((r) => { const P = []; for (let k = 0; k < r.p.length; k += 3) P.push([r.p[k], r.p[k + 1]]); P.forEach((a, i) => { const b = P[(i + 1) % P.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]); if (Math.min(a[0], b[0]) > 0 || Math.max(a[0], b[0]) < -1300 || Math.min(a[1], b[1]) < 1900 || Math.max(a[1], b[1]) > 3100) return; for (let d = 0; d < L; d += 4) bank.push(onJ([a[0] + ((b[0] - a[0]) * d) / L, a[1] + ((b[1] - a[1]) * d) / L])); }); });
const northU = (s) => { let b = null; for (const q of dn) if (!b || Math.abs(q[0] - s) < Math.abs(b[0] - s)) b = q; return b[1]; };
const southU = (s) => { let m = -200; for (const q of bank) if (Math.abs(q[0] - s) < 9 && q[1] < 0 && q[1] > m) m = q[1]; return m - 1.5; };
const j0 = J.sAt(...J.raw(J.sAt(-290, 2046))), j1 = J.sAt(-1035, 2745), js = [...cut(j0, PITS[0], 42), ...cut(PITS[0], PITS[1], 42).slice(1), ...cut(PITS[1], j1, 42).slice(1)], inPit = (a, b) => (a + b) / 2 > PITS[0] && (a + b) / 2 < PITS[1];
for (let i = 1; i < js.length; i++) { const [a, b] = [js[i - 1], js[i]], mdl = J.raw(a)[0]; if (mdl > -650 && mdl < -590) { /* 한림말길과 두무개길이 만나는 곳은 아래 사거리 터가 덮는다 */ } if (J.raw(b)[0] > -640 || J.raw(a)[0] < -925) quad("옥수역 두무개길 비탈", [J.P(a, northU(a) + 42), J.P(b, northU(b) + 42), [...J.P(b, northU(b)), BASE], [...J.P(a, northU(a)), BASE]], null, false); }
const jn = new Path([[213, 1660], [52, 1748], [-60, 1838], [-120, 1880], [-200, 1965], [-300, 2055]]), jnE = jn.len - 6; cut(60, jnE, 55).forEach((s, i, a) => i && quad("옥수역 동쪽 선로 터", [jn.P(a[i - 1], 14.5), jn.P(s, 14.5), jn.P(s, -14.5), jn.P(a[i - 1], -14.5)], BASE + (s < 200 ? 2 : 0)));
for (let i = 1; i < js.length; i++) { const [a, b] = [js[i - 1], js[i]]; const lo = inPit(a, b) ? [28.5, 28.5] : [southU(a), southU(b)]; quad("옥수역 강변 터", [J.P(a, northU(a)), J.P(b, northU(b)), J.P(b, lo[1]), J.P(a, lo[0])], BASE); }
cut(C3.sz(2060), C3.sz(2232), 44).forEach((s, i, a) => { if (!i) return; const q = (x, u) => { const p = C3.P(x, u); return [...p, BASE + groundN(p[1])]; }; shapes.push(`  { name: "옥수역 북쪽 길", pts: [${[q(a[i - 1], 46), q(s, 46), q(s, -44), q(a[i - 1], -44)].map(pt).join(", ")}] },`); });
quad("옥수역 사거리 터(평지)", [[-1012, 2228], [-640, 2226], [-632, 2256], [-700, 2300], [-797, 2358], [-850, 2396], [-905, 2446], [-962, 2424], [-1010, 2330]], BASE);
const ps = cut(PITS[0], PITS[1], 42); for (let i = 1; i < ps.length; i++) { const [a, b] = [ps[i - 1], ps[i]]; quad("옥수역 밑 한강 둔치", [J.P(a, 18.6), J.P(b, 18.6), J.P(b, southU(b)), J.P(a, southU(a))], BASE + PIT); }
// 서쪽 끝: 한남역 쪽 땅(-43.1, 둔치 -50.1)까지 비스듬히 잇는다
{ const HN = -43.1, e = js[js.length - 1], a = [...J.P(e, northU(e)), BASE], b = [...J.P(e, southU(e)), BASE], m = [-1151, 3000, HN], c = [-1275, 2984.3, HN];
  quad("옥수역 서쪽 길·선로 터", [a, c, m, b]); quad("옥수역 서쪽 길·선로 터", [b, m, [-1082.7, 3031.8, HN - 7]]);
  quad("옥수역 서쪽 비탈", [a, J.P(e, northU(e) + 42), [-1312, 2950], c], null, false);
}
// 동쪽 끝: 길이 산에 막혀 끊겨 보이지 않게 완만하게 올린다(선로 자리는 비워 둔다)
{ const e = js[0], w = (u) => J.P(e, u), far = (u) => { const p = J.P(e, u), d = J.dir(e); return [p[0] - d[0] * 90, p[1] - d[1] * 90]; };
const low = (p) => [p[0], p[1], BASE], N = northU(e), S = southU(e);
  quad("옥수역 동쪽 끝 비탈", [far(N), low(w(N)), low(w(15)), low(far(15))], null, false);
  quad("옥수역 동쪽 끝 비탈", [far(N + 42), w(N + 42), low(w(N)), far(N)], null, false);
  quad("옥수역 동쪽 끝 비탈", [low(far(-15)), low(w(-15)), low(w(S)), far(S)], null, false);
}
const h = (s) => BASE + (s < RAMP[0] ? 0 : s > RAMP[1] ? PIT : (PIT * (s - RAMP[0])) / (RAMP[1] - RAMP[0]));
[PITS[0], ...cut(RAMP[0], RAMP[1], 37), RAMP[1] + 48, PITS[1]].forEach((s, i, a) => i && shapes.push(`  { name: "옥수역 둔치 자전거길", pts: [${[[a[i - 1], 28.5], [s, 28.5], [s, 18.6], [a[i - 1], 18.6]].map(([x, u]) => pt([...J.P(x, u), h(x)])).join(", ")}] },`));
const fill = [`  { name: "옥수역 자리", style: "empty", pts: [${[[-1060, 2050], [-945, 2050], [-885, 2205], [-630, 2205], [-270, 1930], [-215, 2100], [-600, 2470], [-800, 2650], [-1010, 2900], [-1130, 2860], [-1000, 2560], [-1015, 2330], [-1010, 2230]].map(pt).join(", ")}] },`];
// ── 장소 ──
const ex = C3.P(S3.a + 16, 21), pl = [
  `  { id: 573, name: "옥수역", floors: 1, type: "지하철역", x: ${f(ex[0])}, z: ${f(ex[1])}, model: "models/place_옥수역_출구.glb", rotationDeg: 25, terrain: "baked", station: "옥수", line: "3호선" },`,
  `  { id: 660, name: "옥수역", floors: 6, type: "기타", x: ${O[0]}, z: ${O[1]}, noLabel: true, model: "models/place_옥수역_3호선.glb", rotationDeg: 0, terrain: "baked" },`,
  `  { id: 661, name: "옥수역", floors: 3, type: "기타", x: ${O[0]}, z: ${O[1]}, noLabel: true, model: "models/place_옥수역_경의중앙선.glb", rotationDeg: 0, terrain: "baked" },`];
let t = fs.readFileSync(MD, "utf8");
const block = (name, fn) => { const i = t.indexOf(`export const ${name} = [`), j = t.indexOf("\n];", i); if (i < 0 || j < 0) throw new Error(name); t = t.slice(0, i) + fn(t.slice(i, j)) + t.slice(j); };
const add = (s, L) => s.replace(/\s*$/, "") + "\n" + L.join("\n");
block("PLACES", (s) => { const L = s.split("\n").filter((l) => !/\bid: (660|661),/.test(l)), i = L.findIndex((l) => /\bid: 573,/.test(l)); L.splice(i, 1, ...pl); return L.join("\n"); });
const OLD = new Set(fs.existsSync(ROOT + "tools/make_oksu/roads.json") ? JSON.parse(fs.readFileSync(ROOT + "tools/make_oksu/roads.json", "utf8")) : []);
block("ROAD_SEGMENTS", (s) => add(s.split("\n").filter((l) => !OLD.has(l) && !l.includes("a: [-913.6, 2290.2], b: [50.8, 4033.8]") && !l.includes("a: [-1038.1, 1666.8], b: [-913.6, 2290.2]")).join("\n"), roads));
fs.writeFileSync(ROOT + "tools/make_oksu/roads.json", JSON.stringify(roads, null, 1));
// 한남역 선로 터가 옥수역 앞까지 길게 뻗은 꼬리는 위의 "옥수역 서쪽 길·선로 터"가 대신한다
t = t.replace(/(name: "한남역 큰길·선로 터\(평지\)"[^\n]*\[-1151(?:\.0)?, 3000(?:\.0)?\]), \[-1199\.6, 2948\.7\][^\n]*?(\[-1279\.8, 2983\.7\])/, "$1, $2");
block("TERRAIN_SHAPES", (s) => add(s.split("\n").filter((l) => !/name: "옥수역 /.test(l)).join("\n"), shapes));
block("FILL_ZONES", (s) => add(s.split("\n").filter((l) => !/name: "옥수역 /.test(l)).join("\n"), fill));
block("RAILWAYS", (s) => add(s.split("\n").filter((l) => !/name: "(한남역~응봉역 선로|옥수역~(응봉|한남)역 선로|3호선 (옥수역|동호대교))/.test(l)).join("\n"), rails));
fs.writeFileSync(MD, t);
// ── railway.js 역 선로 자리표 ──
const loc = (p) => `[${(Math.round((p[0] - O[0]) * 100) / 100)}, ${(Math.round((p[1] - O[1]) * 100) / 100)}]`;
const def = (file, p, s0, s1, us, y, extra) => { const d0 = p.dir(s0), d1 = p.dir(s1); return `  "${file}": { railY: ${y}, ends: [\n    { name: "북쪽 선로", dir: [${(-d0[0]).toFixed(4)}, ${(-d0[1]).toFixed(4)}], tracks: [${us.map((u) => loc(p.P(s0, u))).join(", ")}] },\n    { name: "남쪽 선로", dir: [${d1[0].toFixed(4)}, ${d1[1].toFixed(4)}], tracks: [${us.map((u) => loc(p.P(s1, u))).join(", ")}] },\n ], routes: [\n${us.map((u, i) => `      { from: ${i}, to: ${i}, ${extra[i]}, path: [${cut(s0, s1, 12).map((s) => loc(p.P(s, u))).join(", ")}] },`).join("\n")}\n    ] },`; };
const L = "side: \"left\"", Rr = "side: \"right\"", txt = "  // ▼ 옥수역(tools/make_oksu/apply_map.mjs가 넣는다)\n" + def("place_옥수역_경의중앙선.glb", J, SJ.n, SJ.s, [-8.4, -2.8, 2.8, 8.4], RAILJ, [`siding: true, ${L}`, `pass: true, ${L}`, `pass: true, ${Rr}`, `siding: true, ${Rr}`]) + "\n" + def("place_옥수역_3호선.glb", C3, S3.n, S3.s, [-2.8, 2.8], RAIL3, [L, Rr]) + "\n  // ▲ 옥수역\n";
let r = fs.readFileSync(RJ, "utf8").replace(/  \/\/ ▼ 옥수역[\s\S]*?\/\/ ▲ 옥수역\n/, ""); r = r.replace("\n};\nexport function railStationAnchors", "\n" + txt + "};\nexport function railStationAnchors"); fs.writeFileSync(RJ, r);
console.log("도로", roads.length, "땅", shapes.length, "선로", rails.length);
