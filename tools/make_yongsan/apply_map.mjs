// 용산역 일대를 map_data.js에 넣는다(다시 돌리면 예전 용산역 줄을 지우고 새로 넣는다). 선로 자리표(STATION_RAILS)는 railway.js에 넣는다.
// 쓰는 법: node tools/make_yongsan/apply_map.mjs
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
import { O, D, R, BASE, at, Path, RAIL, SN, SS, TR, byN, uAt, JE, JH, JW, J29, N1, PLAZA, UNDER, UEND, DEEP, GJN } from "./layout.mjs";
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../"), MD = ROOT + "map_data.js", RJ = ROOT + "railway.js", MEM = ROOT + "tools/make_yongsan/roads.json";
const f = (v) => String(Math.round(v * 10) / 10), pt = (p) => `[${p.map(f).join(", ")}]`;
// ── 도로 ──
const roads = [], line = (nm, P, o, el) => { for (let i = 1; i < P.length; i++) roads.push(`  { a: ${pt(P[i - 1])}, b: ${pt(P[i])}, ${o}${el ? `, elevA: ${f(el[i - 1])}, elevB: ${f(el[i])}` : ""} }, // ${nm}`); };
const curve = (P, d = 45) => { const p = new Path(P), n = Math.max(1, Math.round(p.len / d)); return Array.from({ length: n + 1 }, (_, i) => p.raw((p.len * i) / n)).map((q, i) => (i === 0 ? P[0] : i === n ? P[P.length - 1] : q)); };
line("한강대로(신용산역 앞)", [[-7655, 4240], JH, [-7920, 4620], J29, [-8230, 5050], [-8360, 5230]], "width: 40, lanes: 8, sidewalk: 5");
line("한강대로(경의중앙선 위로 넘어 한강대교로)", [[-8360, 5230], [-8500, 5400], [-8570, 5485], [-8660, 5595], [-8795, 5760]], "width: 30, lanes: 6, sidewalk: 3, railing: true", [0, 7.5, 11.5, 11.5, 10]);
line("서빙고로(한강대로 접속)", [[-7690, 5130], [-7860, 4951], J29], "width: 24, lanes: 6, sidewalk: 3");
line("이촌로(서측)", curve([[-7265, 5810], [-7450, 5792], [-7700, 5760], [-7950, 5722], [-8150, 5712], [-8300, 5672], [-8470, 5628], [-8640, 5605]], 150), "width: 20, lanes: 4, sidewalk: 4");
line("한강대로23길(용산역 광장 앞)", PLAZA, "width: 36, lanes: 6, sidewalk: 4"); line("한강대로29길", [JW, J29], "width: 22, lanes: 4, sidewalk: 4"); line("용산역 앞 공원 북쪽 길", [PLAZA[4], [-7920, 4620]], "width: 18, lanes: 4, sidewalk: 3");
line("한강대로21나길(용산역 남쪽)", [JW, at(-150, 248), at(-173, 222), at(-173, 66)], "width: 11, lanes: 2"); line("한강대로21길", [at(-173, 66), [-8400, 4655], [-8500, 4800], [-8560, 4888], [-8500, 4990], [-8400, 5085], [-8291, 5135]], "width: 11, lanes: 2, sidewalk: 2");
line("새창로(신용산지하차도)", [JH, JE, UNDER[0], UNDER[1], UEND, N1], "width: 24, lanes: 4, sidewalk: 3"); line("새창로", curve([N1, [-8260, 3828], [-8400, 3748], [-8520, 3690]], 90), "width: 24, lanes: 4, sidewalk: 4");
line("백범로(청파로에서 서쪽으로)", curve([[-7490, 3360], [-7525, 3415], [-7590, 3480], [-7690, 3545], [-7800, 3572], [-7950, 3603], [-8150, 3640], [-8330, 3672], [-8520, 3690]], 85), "width: 22, lanes: 4, sidewalk: 3");
const N2 = [-8290, 3884], N0 = [-9000, 3900]; line("청파로(전자상가 앞)", [...curve([N0, [-8850, 3846], [-8700, 3850], [-8520, 3868], [-8370, 3893], N2], 90), N1], "width: 24, lanes: 6, sidewalk: 4");
line("용산역 서쪽 진입로(고가 밑)", curve([N2, [-8245, 3930], [-8170, 3985], [-8122, 4020], [-8113, 4050], [-8135, 4077], [-8195, 4100], [-8290, 4155], [-8350, 4193], [-8410, 4226]], 32), "width: 11, lanes: 2");
line("청파로 고가 앞길", curve([N0, [-8880, 3962], [-8750, 3992], [-8560, 4017], [-8400, 4033], [-8335, 4037]], 90), "width: 15, lanes: 2, sidewalk: 2");
line("청파로 고가(용산역 주차장으로)", [[-8335, 4037], [-8300, 4043], [-8268, 4054], [-8238, 4070], [-8210, 4091], [-8187, 4113], [-8171, 4128]], "width: 14, lanes: 2, railing: true, girder: \"green\"", [0, 2.2, 4.8, 7.4, 10, 12.2, 13]);
// ── 선로: 역 앞뒤 ──
const mid = (s, a, b) => pt(at(s, (a + b) / 2)), P = (L) => L.map(pt).join(", "), sN = [-35, -29, -23, -17, -11, -5], rails = [
  `  { name: "서울역~용산역 경부선 (6선)", pts: [[-7316.9, 1222.3], ${P([[-7315, 1450], [-7312, 1780], [-7310, 2120], [-7310, 2410], [-7318, 2720], [-7342, 3040], [-7366, 3250], [-7400, 3390], [-7455, 3510], [-7525, 3625], [-7600, 3712], [-7690, 3800]])}, ${mid(SN, -35, -5)}], tracks: 6, gap: 6, fence: "rail_chain", bridgeStyle: "girder" },`,
  `  { name: "용산역~한강철교 경부선 (6선)", pts: [${mid(SS, -45, -15)}, ${P([[-8800, 4838], [-8960, 4985], [-9100, 5120], [-9230, 5250], [-9360, 5385], [-9470, 5500], [-9600, 5655], [-9750, 5860]])}], tracks: 6, gap: 6, fence: "rail_chain", bridgeStyle: "girder", bridgeZones: [{ "name": "강변북로 한강철교 북단 철교", "x": -9690, "z": 5777, "r": 90, "elev": 11.5 }] },`,
  // 경의중앙선 두 줄: 용산역 북쪽에서 경부선 위로 넘어 효창공원앞 쪽 터널로, 남쪽은 크게 돌아 이촌역으로
  `  { name: "용산역~효창공원앞 선로 (2선)", pts: [${mid(SN, 58, 64)}, ${P(GJN)}], tracks: 2, gap: 6, fence: "rail_chain", bridgeStyle: "girder", bridgeZones: [{ "name": "경부선을 넘는 철교", "x": -7579, "z": 3688, "r": 55, "elev": 12.5 }, { "name": "백범로를 넘는 철교", "x": -7592, "z": 3490, "r": 45, "elev": 11.5 }] },`,
  `  { name: "용산~한남역 선로 (2선)", pts: [${mid(SS, 23, 29)}, ${P([[-8690, 4825], [-8722, 4900], [-8742, 5000], [-8749, 5090], [-8740, 5180], [-8715, 5280], [-8670, 5385], [-8600, 5475], [-8510, 5553], [-8400, 5605], [-8260, 5640], [-8110, 5645], [-7970, 5622], [-7800, 5577], [-7640, 5535], [-7480, 5509], [-7340, 5505], [-7170, 5545], [-6975, 5602], [-6600, 5745], [-6200, 5900], [-5850, 6035], [-5550, 6090], [-5180, 6085], [-4786, 6077], [-4400, 6065], [-4150, 6025], [-3850, 5940], [-3560, 5815], [-3275, 5605], [-3120, 5420], [-2985, 5225], [-2900, 5085], [-2800, 4968], [-2700, 4866], [-2600, 4762], [-2500, 4661], [-2400, 4573], [-2300, 4498], [-2219, 4445]])}], tracks: 2, gap: 6, fence: "rail_chain", bridgeStyle: "girder", bridgeZones: [{ "name": "동작대교 북단 철교", "x": -5695, "z": 6070, "r": 75, "elev": 8.5 }] },`,
];
// ── 땅: 신용산지하차도로 내려가는 길 ──
const shapes = [], HW = 16.5, trench = (nm, a, b, ha, hb) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = [-(b[1] - a[1]) / l * HW, (b[0] - a[0]) / l * HW], q = (p, g, h) => pt([p[0] + n[0] * g, p[1] + n[1] * g, BASE + h]); shapes.push(`  { name: "용산역 ${nm}", pts: [${[q(a, 1, ha), q(b, 1, hb), q(b, -1, hb), q(a, -1, ha)].join(", ")}] },`); };
// 역 터: 실제 지형(-46~-52)이 조금씩 울퉁불퉁해서 역·광장·선로·호텔 자리를 -47.5로 고르고, 둘레 45m는 원래 땅까지 비탈로 잇는다
const FLAT = [[-8800, 3925], [-8450, 3905], [-8240, 3890], [-7870, 3893], [-7745, 4010], [-7765, 4180], [-7790, 4300], [-7895, 4425], [-8005, 4565], [-8110, 4672], [-8215, 4645], [-8340, 4565], [-8605, 4812], [-8730, 4700], [-8705, 4560], [-8775, 4420], [-8810, 4150]];
{ const n = FLAT.length, area = FLAT.reduce((q, p, i) => { const r = FLAT[(i + 1) % n]; return q + p[0] * r[1] - r[0] * p[1]; }, 0), g = area > 0 ? 1 : -1, nor = (p, q) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]); return [(g * (q[1] - p[1])) / l, (-g * (q[0] - p[0])) / l]; };
  const out = FLAT.map((p, i) => { const a = nor(FLAT[(i + n - 1) % n], p), b = nor(p, FLAT[(i + 1) % n]), k = 45 / Math.max(0.6, 1 + a[0] * b[0] + a[1] * b[1]); return [p[0] + (a[0] + b[0]) * k, p[1] + (a[1] + b[1]) * k]; });
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  FLAT.forEach((p, i) => { const j = (i + 1) % n, m = Math.max(1, Math.round(Math.hypot(FLAT[j][0] - p[0], FLAT[j][1] - p[1]) / 40)); // 40m마다 끊어 바깥 변이 원래 땅을 따라가게 한다
    for (let k = 0; k < m; k++) shapes.push(`  { name: "용산역 터 둘레 비탈", walls: false, pts: [${[pt([...mix(p, FLAT[j], k / m), BASE]), pt([...mix(p, FLAT[j], (k + 1) / m), BASE]), pt(mix(out[i], out[j], (k + 1) / m)), pt(mix(out[i], out[j], k / m))].join(", ")}] },`); });
  shapes.push(`  { name: "용산역 터", h: ${BASE}, walls: false, pts: [${P(FLAT)}] },`); }
trench("지하차도 동쪽 내리막", JE, UNDER[0], 0, DEEP); trench("지하차도", UNDER[0], UNDER[1], DEEP, DEEP); trench("지하차도 서쪽 내리막", UNDER[1], UEND, DEEP, 0);
// ── 자동 채움·공원·바닥 ──
const fill = [
  ["전자상가 사무 건물", 'style: "office", floors: [4, 10]', [[-8860, 3700], [-8560, 3712], [-8420, 3768], [-8262, 3852], [-8370, 3872], [-8700, 3828], [-8850, 3824]]],
  ["신용산역 앞 고층", 'style: "office", floors: [20, 30]', [[-7868, 4326], [-7762, 4388], [-7912, 4600], [-7940, 4588], [-8018, 4508], [-7950, 4420]]],
  ["한강로 푸르지오 앞", 'style: "office", floors: [12, 26]', [[-8160, 4640], [-8058, 4776], [-8210, 4985], [-8330, 4820], [-8290, 4650], [-8215, 4610]]],
  ["아모레퍼시픽·LS타워 쪽", 'style: "office", floors: [16, 30]', [[-7700, 4362], [-7570, 4330], [-7540, 4600], [-7690, 5085], [-8000, 4772], [-7890, 4640]]],
  ["한강로3가 낮은 상가", 'style: "office", floors: [2, 6]', [[-8330, 4850], [-8225, 5015], [-8460, 5320], [-8560, 5430], [-8660, 5300], [-8700, 5130], [-8690, 4960], [-8600, 4930], [-8470, 4790], [-8400, 4690], [-8345, 4640]]],
  ["원효로 쪽 낮은 상가", 'style: "office", floors: [3, 7]', [[-7700, 3570], [-7960, 3622], [-8340, 3690], [-8380, 3728], [-8230, 3808], [-8110, 3905], [-8010, 3820], [-7800, 3700], [-7690, 3640]]],
].map(([n, o, p]) => `  { name: "용산역 ${n}", ${o}, pts: [${P(p)}] },`);
const park = [`  { id: 960, name: "용산역 앞 공원", pts: [${P([[-8052, 4549], [-7966, 4634], [-8024, 4724], [-8106, 4626]])}] },`];
const dirt = [`  { name: "용산국제업무지구 빈터", kind: "dirt", pts: [${P([[-8400, 4082], [-8342, 4120], [-8330, 4150], [-8420, 4203], [-8505, 4270], [-8655, 4385], [-8650, 4440], [-8620, 4500], [-8790, 4770], [-9150, 5050], [-9420, 5000], [-9400, 4200], [-9000, 4060], [-8700, 4045]])}] },`];
const trees = []; for (let s = -250; s < 170; s += 11) if (!(s > -52 && s < -22) && !(s > 74 && s < 94) && s > -230) trees.push(at(s, s < -118 && s > -240 ? -134 : -131 - (s % 3)));
for (const [s, u] of [[-130, 172], [-118, 182], [-110, 174], [-82, 204], [-66, 214], [-60, 206], [-76, 214], [66, 190], [74, 195], [94, 186], [100, 188], [200, 146], [210, 156], [236, 126], [244, 131], [10, 214]]) trees.push(at(s, u));
// ── 장소 ──
const place = (id, x, file, extra) => `  { id: ${id}, name: "용산역", floors: 1, x: ${f(x[0])}, z: ${f(x[1])}, model: "models/${file}", rotationDeg: 0, terrain: "baked", ${extra} },`;
const pl = [place(670, O, "place_용산역_경부선.glb", 'type: "기타", noLabel: true'), place(671, O, "place_용산역_광장.glb", 'type: "기타", noLabel: true'), place(674, at(37, 176), "place_용산역_출구.glb", 'type: "지하철역", station: "용산", line: "1호선", exitNo: 1'), place(672, O, "place_용산역_간판.glb", 'type: "기타", noLabel: true'), place(673, GJN[GJN.length - 1], "place_용산선_터널.glb", 'type: "기타", noLabel: true').replace('name: "용산역"', 'name: "용산선 터널"')];
let t = fs.readFileSync(MD, "utf8");
const block = (name, fn) => { const i = t.indexOf(`export const ${name} = [`), j = t.indexOf("\n];", i); if (i < 0 || j < 0) throw new Error(name); t = t.slice(0, i) + fn(t.slice(i, j)) + t.slice(j); };
const add = (s, L) => { let q = s.replace(/\s*$/, ""); const k = q.lastIndexOf("\n"), last = q.slice(k + 1); if (/^\s*\{.*\}\s*$/.test(last)) q += ","; return q + "\n" + L.join("\n"); }, keep = (s, re) => s.split("\n").filter((l) => !re.test(l)).join("\n");
const ID = [670, 671, 672, 673, 674]; if (ID.some((i) => new RegExp(`\\bid: ${i},(?!.*용산)`).test(t))) throw new Error("장소 번호가 겹친다");
block("PLACES", (s) => add(keep(s, /model: "models\/place_용산(역|선)_/), pl));
const OLD = new Set(fs.existsSync(MEM) ? JSON.parse(fs.readFileSync(MEM, "utf8")) : []);
// 예전에 어림으로 그린 길: 용산역 둘레와 겹치는 것만 뺀다
const DROP = ["a: [-7655, 4240], b: [-7920, 4620]", "a: [-7920, 4620], b: [-8360, 5230]", "a: [-8360, 5230], b: [-8795, 5760]", "a: [-7690, 5130], b: [-8080, 4720]", "a: [-8080, 4720], b: [-7920, 4620]", "a: [-7650, 5690], b: [-8150, 5580]", "a: [-8150, 5580], b: [-8650, 5620]", "a: [-7265, 5810], b: [-7650, 5690]", "a: [-7415, 3660], b: [-7545, 3685]", "a: [-7545, 3685], b: [-7670, 3760]", "a: [-7670, 3760], b: [-7490, 3360]"].map((q) => q.replace(/\.0\b/g, ""));
let dropped = 0; block("ROAD_SEGMENTS", (s) => add(s.split("\n").filter((l) => { if (OLD.has(l)) return false; const k = l.replace(/(\d)\.0\b/g, "$1").replace(/\[(-?[\d.]+),\s*(-?[\d.]+)\]/g, "[$1, $2]"); if (DROP.some((d) => k.includes(d))) { dropped++; return false; } return true; }).join("\n"), roads)); fs.writeFileSync(MEM, JSON.stringify(roads, null, 1));
block("TERRAIN_SHAPES", (s) => add(keep(s, /name: "용산역 /), shapes)); block("FILL_ZONES", (s) => add(keep(s, /name: "용산역 /), fill)); block("PARKS", (s) => add(keep(s, /id: 960,/), park)); block("GROUND_ZONES", (s) => add(keep(s, /용산국제업무지구/), dirt));
block("RAILWAYS", (s) => add(keep(s, /name: "(서울역~용산(역)? 경부선|용산역~한강철교|용산역~효창공원앞|용산~한남역 선로)/), rails));
{ const i = t.indexOf("export const TREES = ["), j = t.indexOf("];", i), L = JSON.parse(t.slice(t.indexOf("[", i), j + 1).replace(/,\s*\]$/, "]")).filter(([x, z]) => !(x > -8800 && x < -7850 && z > 4000 && z < 4720)); t = t.slice(0, t.indexOf("[", i)) + `[${[...L, ...trees.map((q) => q.map((v) => +f(v)))].map((q) => `[${q.join(", ")}]`).join(", ")}]` + t.slice(j + 1); }
fs.writeFileSync(MD, t);
// ── railway.js 역 선로 자리표 ──
const loc = (p) => `[${Math.round((p[0] - O[0]) * 100) / 100}, ${Math.round((p[1] - O[1]) * 100) / 100}]`, dv = (d, g) => `[${(d[0] * g).toFixed(4)}, ${(d[1] * g).toFixed(4)}]`;
const route = (n) => { const T = byN(n), S = []; for (let s = SN; s > SS - 0.1; s -= s > 320 || s <= -340 ? 20 : 60) S.push(Math.round(s)); if (S[S.length - 1] !== SS) S.push(SS); const q = S.map((s) => [s, uAt(T, s)]); let L = 0, k = 0; q.forEach((p, i) => { if (!i) return; const a = q[i - 1], l = Math.hypot(p[0] - a[0], p[1] - a[1]); if (a[0] >= -20 && p[0] < -20) k = L + l * ((a[0] + 20) / (a[0] - p[0])); L += l; }); return [q.map((p) => loc(at(...p))).join(", "), (k / L).toFixed(5)]; };
const def = (file, ns, side, extra, parked = "") => `  "${file}": { railY: ${RAIL}, ends: [\n    { name: "북쪽 선로", dir: ${dv(D, 1)}, tracks: [${ns.map((n) => loc(at(SN, byN(n).N))).join(", ")}] },\n    { name: "남쪽 선로", dir: ${dv(D, -1)}, tracks: [${ns.map((n) => loc(at(SS, byN(n).S))).join(", ")}] },\n  ], routes: [\n${ns.map((n, i) => { const [p, k] = route(n); return `      { from: ${i}, to: ${i}, side: "${side[i]}", stopFrac: ${k}, ${extra(n)}path: [${p}] },`; }).join("\n")}\n    ]${parked} },`;
const pk = (n, k, a, b) => `{ key: "${k}", a: ${loc(at(a, byN(n).u))}, b: ${loc(at(b, byN(n).u))} }`;
const txt = "  // ▼ 용산역(tools/make_yongsan/apply_map.mjs가 넣는다): 앞 = 타는 곳 10·9·6·5·4·3번, 뒤 = 2·1번\n" + def("place_용산역_경부선.glb", [10, 9, 6, 5, 4, 3], ["left", "right", "right", "left", "right", "left"], (n) => (n > 6 ? "psd: false, " : ""), `, parked: [${pk(12, "ktx", 260, -300)}, ${pk(8, "maum", 240, -280)}]`) + "\n" + def("place_용산역_광장.glb", [2, 1], ["right", "left"], () => 'only: ["gj", "itx"], ') + "\n  // ▲ 용산역\n";
let r = fs.readFileSync(RJ, "utf8").replace(/  \/\/ ▼ 용산역[\s\S]*?\/\/ ▲ 용산역\n/, ""); r = r.replace("\n};\nexport function railStationAnchors", "\n" + txt + "};\nexport function railStationAnchors"); fs.writeFileSync(RJ, r);
console.log("도로", roads.length, "뺀 길", dropped, "땅", shapes.length, "선로", rails.length, "나무", trees.length);
