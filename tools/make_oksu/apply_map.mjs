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
// ── 응봉·성수 쪽으로 잇기(네이버 위성지도에서 딴 선): 두무개길 → 뚝섬로 → 용비교 → 서울숲 사거리, 강변북로 → 성수JC → 성수대교 밑, 동부간선도로 ──
const DE = new Path([[-262, 1960], [-125, 1838], [-50, 1764], [10, 1702], [85, 1668], [205, 1627], [325, 1582], [460, 1522], [550, 1477], [640, 1443], [730, 1433], [820, 1455], [910, 1488], [1075, 1560], [1270, 1646], [1420, 1722], [1540, 1776], [1660, 1822]]);
const J1 = [1660, 1822], JG = [10, 1702], yRiver = -45, yUp = -33, yPark = -40, dz = (x, z) => DE.sAt(x, z);
{
  const sG = dz(...JG), s0 = dz(205, 1627), s1 = dz(660, 1441), s2 = dz(1150, 1582), s3 = dz(1440, 1720), G = 'girder: "#8b98a3"';
  roads.push(`  { a: [131, 1373.7], b: ${pt(JG)}, width: 25, curve: [52, 1580], sidewalk: 10, lanes: 6 },`); // 금호로 끝을 뚝섬로에 붙인다
  roads.push(...road(DE, 0, cut(0, sG, 110), { w: 26, sw: 4, rest: ", lanes: 6", B: JG }), ...road(DE, 0, cut(sG, s0, 110), { w: 26, sw: 4, rest: ", lanes: 6", A: JG }));
  const up = (s) => (s < s1 ? BASE + ((yUp - BASE) * (s - s0)) / (s1 - s0) : s < s2 ? yUp : yUp + ((yPark - yUp) * (s - s2)) / (s3 - s2));
  roads.push(...road(DE, 0, [...cut(s0, s1, 90), ...cut(s1, s2, 90).slice(1), ...cut(s2, s3, 100).slice(1)], { w: 26, sw: 4, rest: `, lanes: 6, bridge: true, ${G}, elevA: 1, elevB: 1` }, up));
  roads.push(...road(DE, 0, cut(s3, DE.len, 130), { w: 26, sw: 4, rest: ", lanes: 6", B: J1 }));
  const TE = new Path([J1, [1750, 1865], [1900, 1915], [2000, 1955], [2200, 2020], [2400, 2087]]); roads.push(...road(TE, 0, cut(0, TE.len, 130), { w: 26, sw: 4, rest: ", lanes: 6", A: J1 }));
  // 고산자로: 응봉교가 동부간선도로를 넘고, 성수대교는 강변북로를 넘는다
  roads.push('  { a: [1548.1, 650], b: [1672.5, 1141.2], width: 30, sidewalk: 4, elevA: 20, elevB: 13.8 },', '  { a: [1672.5, 1141.2], b: [1700.4, 1515.1], width: 30, curve: [1731.3, 1304.1], sidewalk: 4, elevA: 13.8, elevB: 0 },');
  roads.push(`  { a: [1700.4, 1515.1], b: ${pt(J1)}, width: 30, sidewalk: 10, lanes: 8 },`);
  [[J1, [1594, 2330], yPark, -30], [[1594, 2330], [1569, 2520], -30, -30], [[1569, 2520], [1324.9, 4405.3], -30, -46.6]].forEach(([p, q, y0, y1]) => roads.push(`  { a: ${pt(p)}, b: ${pt(q)}, width: 30, sidewalk: 4, railing: true, lanes: 8, bridge: true, elevA: 1, elevB: 1, deckA: ${y0}, deckB: ${y1} },`));
}
// 강변북로 두 줄(서쪽 끝 = 옥수역 앞 줄의 시작점). 성수JC까지는 물 위, 그다음은 둔치 위
const NE = new Path([[-268, 2085], [-155, 2002], [-50, 1935], [55, 1887], [175, 1865], [295, 1862], [400, 1876], [500, 1896], [600, 1928], [700, 1985], [800, 2035], [900, 2082], [1000, 2130], [1100, 2178], [1200, 2222], [1300, 2268], [1400, 2312], [1500, 2356], [1700, 2440], [1900, 2530], [2000, 2588], [2200, 2697], [2400, 2790]]);
const SE = new Path([[-238, 2110], [-135, 2040], [-35, 1970], [85, 1922], [205, 1903], [310, 1903], [430, 1924], [550, 1962], [700, 2038], [800, 2088], [900, 2137], [1000, 2186], [1100, 2234], [1200, 2287], [1300, 2341], [1400, 2395], [1500, 2443], [1700, 2505], [1900, 2580], [2000, 2636], [2200, 2745], [2400, 2836]]);
const nodeN = (x) => NE.P(NE.sAt(...NE.p.reduce((b, q) => (Math.abs(q[0] - x) < Math.abs(b[0] - x) ? q : b))), 0), nodeS = (x) => SE.P(SE.sAt(...SE.p.reduce((b, q) => (Math.abs(q[0] - x) < Math.abs(b[0] - x) ? q : b))), 0);
const NA = nodeN(520), NB = nodeN(1000), SC = nodeS(1000);
for (const [p, nodes, ow, start] of [[NE, [NA, NB], -1, [-268, 2085]], [SE, [SC], 1, [-238, 2110]]]) {
  const st = [0, ...nodes.map((q) => p.sAt(...q)), p.len], ss = []; st.forEach((v, i) => i && ss.push(...cut(st[i - 1], v, 125).slice(i > 1 ? 1 : 0)));
  const land = p.sAt(...nodes[nodes.length - 1]), k = ss.findIndex((v) => Math.abs(v - land) < 0.5), base = `, kind: "expressway", oneway: ${ow}, lanes: 4`;
  roads.push(...road(p, 0, ss.slice(0, k + 1), { w: 22, rest: `${base}, elevA: 1, elevB: 1`, A: start }, (s) => (s < 60 ? BASE + 1 : yRiver)), ...road(p, 0, ss.slice(k), { w: 22, rest: base }));
}
// 동부간선도로: 가운데 선에서 양쪽으로. 강가 비탈 위라 낮은 고가로 띄운다
const DB = new Path([[2600, 438], [2500, 452], [2300, 527], [2140, 608], [2030, 700], [1932, 800], [1797, 990], [1705, 1100], [1615, 1200], [1495, 1312], [1375, 1425], [1270, 1537], [1180, 1635], [1090, 1732], [1000, 1812], [930, 1870]]), yD = yRiver + 1;
const uS = DB.P(500, 15)[0] < DB.P(500, -15)[0] ? 15 : -15, sB = DB.len - 130, SBe = DB.P(DB.len, uS), NBe = DB.P(DB.len, -uS), NBn = DB.P(sB, -uS), exw = (w, o, l) => `, kind: "expressway", oneway: ${o}, lanes: ${l}, elevA: 1, elevB: 1`;
roads.push(...road(DB, uS, cut(0, DB.len, 125), { w: 20, rest: exw(20, 1, 4) }, () => yD), ...road(DB, -uS, [...cut(0, sB, 125), DB.len], { w: 20, rest: exw(20, -1, 4) }, () => yD));
// 성수JC 램프: A 동부간선 → 강변북로 서쪽, B 강변북로 서쪽 방향 → 동부간선, C 강변북로 동쪽 방향 → 동부간선(두 줄 위를 넘는 고리)
const side = (p, q, d) => { const s = p.sAt(...q), a = p.P(s, d), b = p.P(s, -d); return [a, b]; }, north = (L) => (L[0][1] < L[1][1] ? L[0] : L[1]), south = (L) => (L[0][1] < L[1][1] ? L[1] : L[0]);
const Aend = north(side(NE, NA, 16.8)), Bst = north(side(NE, NB, 16.8)), Cst = south(side(SE, SC, 16.8)), Bend = DB.P(sB, -uS * (1 + 15.8 / 15));
const ramp = (P, ys, extra0, extra1, d = 70) => { const s = cut(0, P.len, d), y = (v) => { const t = v / P.len; for (let i = 1; i < ys.length; i++) if (t <= ys[i][0]) return ys[i - 1][1] + ((ys[i][1] - ys[i - 1][1]) * (t - ys[i - 1][0])) / (ys[i][0] - ys[i - 1][0]); return ys[ys.length - 1][1]; }; const L = road(P, 0, s, { w: 11, rest: ', kind: "expressway", oneway: 1, lanes: 1, ramp: true, elevA: 1, elevB: 1' }, y); if (extra0) L[0] = L[0].replace(" },", extra0 + " },"); if (extra1) L[L.length - 1] = L[L.length - 1].replace(" },", extra1 + " },"); return L; };
const RA = new Path([SBe, [850, 1925], [790, 1950], [740, 1958], [690, 1952], [640, 1932], [590, 1905], Aend]), RB = new Path([Bst, [950, 2078], [912, 2042], [894, 1995], [900, 1948], [925, 1912], [965, 1875], Bend]);
const RC = new Path([Cst, [930, 2200], [850, 2210], [800, 2227], [750, 2242], [700, 2232], [662, 2197], [647, 2150], [652, 2100], [680, 2058], [725, 2022], [790, 1978], [860, 1930], NBe]);
roads.push(...ramp(RA, [[0, yD], [1, yRiver]], null, `, nodeB: ${pt(NA)}, noWall: "L"`), ...ramp(RB, [[0, yRiver], [1, yD]], `, nodeA: ${pt(NB)}, noWall: "L"`, `, nodeB: ${pt(NBn)}, noWall: "L"`), ...ramp(RC, [[0, yRiver], [0.08, yRiver], [0.6, -34], [0.78, -34], [1, yD]], `, nodeA: ${pt(SC)}, noWall: "L"`));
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
for (let i = 1; i < js.length; i++) { const [a, b] = [js[i - 1], js[i]]; const lo = inPit(a, b) ? [28.5, 28.5] : [southU(a), southU(b)]; quad("옥수역 강변 터", [J.P(a, northU(a)), J.P(b, northU(b)), J.P(b, lo[1]), J.P(a, lo[0])], BASE); }
cut(C3.sz(2060), C3.sz(2232), 44).forEach((s, i, a) => { if (!i) return; const q = (x, u) => { const p = C3.P(x, u); return [...p, BASE + groundN(p[1])]; }; shapes.push(`  { name: "옥수역 북쪽 길", pts: [${[q(a[i - 1], 46), q(s, 46), q(s, -44), q(a[i - 1], -44)].map(pt).join(", ")}] },`); });
quad("옥수역 사거리 터(평지)", [[-1012, 2228], [-640, 2226], [-632, 2256], [-700, 2300], [-797, 2358], [-850, 2396], [-905, 2446], [-962, 2424], [-1010, 2330]], BASE);
const ps = cut(PITS[0], PITS[1], 42); for (let i = 1; i < ps.length; i++) { const [a, b] = [ps[i - 1], ps[i]]; quad("옥수역 밑 한강 둔치", [J.P(a, 18.6), J.P(b, 18.6), J.P(b, southU(b)), J.P(a, southU(a))], BASE + PIT); }
// 서쪽 끝: 한남역 쪽 땅(-43.1, 둔치 -50.1)까지 비스듬히 잇는다
{ const HN = -43.1, e = js[js.length - 1], a = [...J.P(e, northU(e)), BASE], b = [...J.P(e, southU(e)), BASE], m = [-1151, 3000, HN], c = [-1275, 2984.3, HN];
  quad("옥수역 서쪽 길·선로 터", [a, c, m, b]); quad("옥수역 서쪽 길·선로 터", [b, m, [-1082.7, 3031.8, HN - 7]]);
  quad("옥수역 서쪽 비탈", [a, J.P(e, northU(e) + 42), [-1312, 2950], c], null, false);
}
// 강(하천 구역) 안으로는 비탈을 뻗지 않는다 — 겹치면 옹벽이 빠져 하늘이 비친다
const RV = RIVERS.map((r) => { const P = []; for (let k = 0; k < r.p.length; k += 3) P.push([r.p[k], r.p[k + 1]]); return P; }).filter((P) => P.some((q) => q[0] > -600 && q[0] < 2900 && q[1] > 300 && q[1] < 3400));
const WV = RIVERS.filter((r) => r.k === "w").map((r) => { const P = []; for (let k = 0; k < r.p.length; k += 3) P.push([r.p[k], r.p[k + 1]]); return P; }).filter((P) => P.some((q) => q[0] > -600 && q[0] < 2900 && q[1] > 300 && q[1] < 3400));
const inRiver = (x, z, L = RV) => L.some((P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > z !== P[j][1] > z && x < ((P[j][0] - P[i][0]) * (z - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; });
// 안쪽 변 a-b에서 바깥 A-B로 뻗는 비탈(안쪽 높이 h). 강에 닿으면 그 앞까지만, 자리가 없으면 안 만든다(옹벽이 대신 선다)
const slope = (nm, a, b, B, A, ha, hb = ha) => {
  let t = 1; const at = (p, q, k) => [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k];
  const hit = (k) => { for (let i = 0; i <= 6; i++) { const u = i / 6, q = at(at(a, A, k), at(b, B, k), u); if (inRiver(...q)) return true; } return false; };
  while (t > 0 && [0.25, 0.5, 0.75, 1].some((v) => hit(v * t))) t -= 0.1;
  t -= t < 1 ? 0.08 : 0; if (t < 0.3) return;
  quad(nm, [[...a, ha], [...b, hb], at(b, B, t), at(a, A, t)], null, false);
};
// 동쪽: 선로와 두무개길·뚝섬로를 응봉역까지 강가 높이로 평평하게(옆은 산·강 쪽으로 비탈)
{
  const RL = new Path([[1303.8, 986.1], [1262, 1052], [1180, 1130], [1020, 1230], [720, 1435], [420, 1585], [213, 1660], [52, 1748], [-60, 1838], [-120, 1880], [-200, 1965], [-300, 2055]]);
  const cross = (s, Q) => { const o = RL.P(s, 0), d = RL.dir(s); let b = null; for (let v = 0; v <= Q.len; v += 2) { const q = Q.P(v, 0), t = (q[0] - o[0]) * d[0] + (q[1] - o[1]) * d[1], n = -(q[0] - o[0]) * d[1] + (q[1] - o[1]) * d[0]; if (Math.abs(t) < 3 && Math.abs(n) < 260 && (!b || Math.abs(t) < b[0])) b = [Math.abs(t), n]; } return b && b[1]; };
  const sg = Math.sign(cross(RL.sAt(52, 1748), DE)), e = js[0], rows = [[J.P(e, northU(e)), J.P(e, southU(e)), J.P(e, northU(e) + 42), J.P(e, southU(e) - 5), BASE]];
  for (const s of cut(RL.sAt(1275, 1032), RL.sAt(-215, 1980), 48).reverse()) {
    const u = cross(s, DE), un = u === null || RL.P(s, 0)[0] > 960 ? null : u * sg, x = RL.P(s, 0)[0]; let n = 16, m = -16;
    if (un !== null) { n = Math.max(n, un + 25); if (x < 780) m = Math.min(m, un - 25); }
    if (x < 30) { const g = cross(s, SE); if (g !== null) m = Math.min(m, g * sg - 17); }
    let wet = null; if (x > 110 && x < 1240) { while (m > -230 && !inRiver(...RL.P(s, (m - 8) * sg))) m -= 4; let w = m; while (w > -320 && !inRiver(...RL.P(s, w * sg), WV)) w -= 3; if (w > -320) wet = RL.P(s, (w + 4) * sg); } // 용비쉼터정원: 강둑까지 평평하고 거기서 물가로 내려간다
    rows.push([RL.P(s, n * sg), RL.P(s, m * sg), RL.P(s, (n + (x > 480 ? 110 : 45)) * sg), RL.P(s, (m - 28) * sg), BASE, wet]);
  }
  rows.push([[1278.9, 972.2], [1326, 998.4], [1245, 950], [1350, 1012], -46.6]);
  rows.forEach((r, i) => { if (!i) return; const q = rows[i - 1], L = (p, r) => [p[0], p[1], r[4]];
    quad("옥수역 동쪽 길·선로 터", [L(q[0], q), L(r[0], r), L(r[1], r), L(q[1], q)]);
    slope("옥수역 동쪽 산비탈", q[0].slice(0, 2), r[0].slice(0, 2), r[2], q[2], q[4], r[4]);
    if (q[5] && r[5]) quad("옥수역 동쪽 강비탈", [L(q[1], q), L(r[1], r), [...r[5], -55], [...q[5], -55]], null, false); else slope("옥수역 동쪽 강비탈", q[1].slice(0, 2), r[1].slice(0, 2), r[3], q[3], q[4], r[4]); });
  globalThis.eastBand = [...rows.map((r) => r[0]), ...rows.map((r) => r[1]).reverse()];
}
// 강변북로가 땅으로 올라온 뒤(성수JC~서울숲 앞)
const strip = (nm, P, Q, h, out) => P.forEach((p, i) => { if (!i) return; const a = P[i - 1], b = Q[i - 1], q = Q[i], ext = (x, y) => { const l = Math.hypot(x[0] - y[0], x[1] - y[1]); return [x[0] + ((x[0] - y[0]) / l) * out, x[1] + ((x[1] - y[1]) / l) * out]; };
  quad(nm + " 터", [a, p, q, b], h); slope(nm + " 비탈", a, p, ext(p, q), ext(a, b), h); slope(nm + " 비탈", b, q, ext(q, p), ext(b, a), h); });
{
  const N = [], S = []; for (const x of [820, 900, 1000, 1100, 1250, 1400, 1550, 1700, 1900, 2100, 2250, 2400]) { const a = nodeN(x), b = nodeS(x), l = Math.hypot(a[0] - b[0], a[1] - b[1]), u = [(a[0] - b[0]) / l, (a[1] - b[1]) / l], n = x < 1050 ? 62 : 24, m = x < 1050 ? 48 : 22; N.push([a[0] + u[0] * n, a[1] + u[1] * n]); S.push([b[0] - u[0] * m, b[1] - u[1] * m]); }
  strip("옥수역 동쪽 강변북로", N, S, yRiver, 30);
  const a = [], b = []; for (const s of cut(dz(1440, 1720), DE.len - 45, 70)) { a.push(DE.P(s, 26)); b.push(DE.P(s, -26)); } strip("옥수역 동쪽 뚝섬로", a, b, yPark, 30);
  const pad = []; for (let i = 0; i < 12; i++) pad.push([J1[0] + Math.cos(i * 0.5236) * 48, J1[1] + Math.sin(i * 0.5236) * 48]); quad("옥수역 동쪽 서울숲 사거리 터", pad, yPark, false);
}
const h = (s) => BASE + (s < RAMP[0] ? 0 : s > RAMP[1] ? PIT : (PIT * (s - RAMP[0])) / (RAMP[1] - RAMP[0]));
[PITS[0], ...cut(RAMP[0], RAMP[1], 37), RAMP[1] + 48, PITS[1]].forEach((s, i, a) => i && shapes.push(`  { name: "옥수역 둔치 자전거길", pts: [${[[a[i - 1], 28.5], [s, 28.5], [s, 18.6], [a[i - 1], 18.6]].map(([x, u]) => pt([...J.P(x, u), h(x)])).join(", ")}] },`));
const fill = [`  { name: "옥수역 자리", style: "empty", pts: [${[[-1060, 2050], [-945, 2050], [-885, 2205], [-630, 2205], [-270, 1930], [-215, 2100], [-600, 2470], [-800, 2650], [-1010, 2900], [-1130, 2860], [-1000, 2560], [-1015, 2330], [-1010, 2230]].map(pt).join(", ")}] },`];
fill.push(`  { name: "옥수역 동쪽 길 자리", style: "empty", pts: [${globalThis.eastBand.map(pt).join(", ")}] },`);
// ── 장소 ──
const ex = C3.P(S3.a + 16, 21), pl = [
  `  { id: 573, name: "옥수역", floors: 1, type: "지하철역", x: ${f(ex[0])}, z: ${f(ex[1])}, model: "models/place_옥수역_출구.glb", rotationDeg: 25, terrain: "baked", station: "옥수", line: "3호선" },`,
  `  { id: 660, name: "옥수역", floors: 6, type: "기타", x: ${O[0]}, z: ${O[1]}, noLabel: true, model: "models/place_옥수역_3호선.glb", rotationDeg: 0, terrain: "baked" },`,
  `  { id: 661, name: "옥수역", floors: 3, type: "기타", x: ${O[0]}, z: ${O[1]}, noLabel: true, model: "models/place_옥수역_경의중앙선.glb", rotationDeg: 0, terrain: "baked" },`];
let t = fs.readFileSync(MD, "utf8");
const block = (name, fn) => { const i = t.indexOf(`export const ${name} = [`), j = t.indexOf("\n];", i); if (i < 0 || j < 0) throw new Error(name); t = t.slice(0, i) + fn(t.slice(i, j)) + t.slice(j); };
const add = (s, L) => s.replace(/\s*$/, "") + "\n" + L.join("\n");
block("PLACES", (s) => { const L = s.split("\n").filter((l) => !/\bid: (660|661),/.test(l)), i = L.findIndex((l) => /\bid: 573,/.test(l)); L.splice(i, 1, ...pl); return L.join("\n"); });
// ── 나들목 램프: 맵 에디터의 "램프 그리기"(interchange.js)와 같은 기능으로 위성사진의 길을 점으로 찍어 만든다(달리는 순서) ──
{
  const { buildFreeRamp } = await import(ROOT + "interchange.js"), { makeGround } = await import("./ground.mjs"), ev = (L) => new Function(`return [${L.join("\n")}]`)();
  const segs = ev(roads), G = await makeGround(ev(shapes), [600, 1200, 2300, 3000]), old = segs.map((q) => JSON.stringify(q)), n0 = segs.length;
  const RAMPS = [
    ["용비교 고리(동부간선 → 뚝섬로 성수 방향)", [[1262, 1522], [1150, 1640], [1075, 1712], [1025, 1744], [975, 1745], [925, 1722], [900, 1672], [912, 1618], [950, 1584], [1005, 1578], [1080, 1600], [1180, 1640], [1330, 1682]]],
    ["서울숲나들목(강변북로 서쪽 방향 → 성수대교 강남)", [[1540, 2375], [1478, 2310], [1425, 2256], [1368, 2236], [1310, 2246], [1278, 2290], [1284, 2345], [1330, 2392], [1410, 2446], [1475, 2502], [1512, 2570], [1552, 2700]]],
    ["서울숲나들목(강변북로 동쪽 방향 → 성수대교 강남)", [[1090, 2229], [1200, 2322], [1270, 2370], [1405, 2443]]],
    ["서울숲나들목(성수대교 → 강변북로 서쪽 방향)", [[1552, 2700], [1592, 2608], [1625, 2570], [1690, 2556], [1760, 2558], [1812, 2535], [1826, 2495], [1800, 2458], [1740, 2425], [1600, 2397]]],
    ["서울숲나들목(성수대교 → 강변북로 동쪽 방향)", [[1690, 2556], [1760, 2580], [1850, 2600], [2010, 2642]]],
  ];
  for (const [nm, P] of RAMPS) { const r = buildFreeRamp(segs, P, { groundAt: G, absolute: true, width: 9 }); console.log(r.ok ? "램프" : "실패", nm, r.added, r.reason || "", r.log.join(" ")); }
  const ser = (q) => { const o = { ...q }, a = o.a, b = o.b; delete o.a; delete o.b; return `  { a: [${a.map(f).join(", ")}], b: [${b.map(f).join(", ")}], ${Object.entries(o).map(([k, v]) => `${k}: ${Array.isArray(v) ? `[${v.map(f).join(", ")}]` : JSON.stringify(v)}`).join(", ")} },`; };
  segs.forEach((q, i) => { if (i >= n0) roads.push(ser(q)); else if (JSON.stringify(q) !== old[i]) roads[i] = ser(q); });
}
const OLD = new Set(fs.existsSync(ROOT + "tools/make_oksu/roads.json") ? JSON.parse(fs.readFileSync(ROOT + "tools/make_oksu/roads.json", "utf8")) : []);
block("ROAD_SEGMENTS", (s) => add(s.split("\n").filter((l) => !OLD.has(l) && !l.includes("a: [-913.6, 2290.2], b: [50.8, 4033.8]") && !l.includes("a: [-1038.1, 1666.8], b: [-913.6, 2290.2]") && !/\/\/ (강변북로\((옥수 동측|응봉산 남측|성수JC|옥수역 동측 접속)|동부간선도로\(|두무개길·독서당로\(옥수~|독서당로\((서울숲푸르지오 남측|응봉산 아래|용비교 서단)|용비교\(중랑천)/.test(l) && !/a: \[131(\.0)?, 1373\.7\], b: \[-4\.9, 1738\.4\]|a: \[1548\.1, 650(\.0)?\], b: \[1672\.5, 1141\.2\]|a: \[1672\.5, 1141\.2\], b: \[1700\.4, 1515\.1\]|a: \[1700\.4, 1515\.1\], b: \[1324\.9, 4405\.3\]/.test(l)).join("\n"), roads));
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
