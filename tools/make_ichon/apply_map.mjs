// 이촌역 일대를 map_data.js에 넣는다(다시 돌리면 예전 이촌역 줄을 지우고 새로 넣는다). 역 선로 자리표(STATION_RAILS)는 railway.js에 넣는다.
// 쓰는 법: node tools/make_ichon/apply_map.mjs
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
import { O, D, BASE, at, su, Path, RAIL, FL, TU, ST, SU, E1, E4, E5, C, XR, GN } from "./layout.mjs";
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../"), MD = ROOT + "map_data.js", RJ = ROOT + "railway.js", MEM = ROOT + "tools/make_ichon/lines.json";
const f = (v) => String(Math.round(v * 10) / 10), pt = (p) => `[${p.map(f).join(", ")}]`, P = (L) => L.map(pt).join(", ");
const roads = [], line = (nm, Q, o) => { for (let i = 1; i < Q.length; i++) roads.push(`  { a: ${pt(Q[i - 1])}, b: ${pt(Q[i])}, ${o} }, // ${nm}`); };
// ── 도로 ── 서빙고로: 연석 자리에서 잰 선. 역 통로 위는 noPier(땅이 꺼진 자리를 평평하게 건넌다)
const M = "width: 34.6, lanes: 8, sidewalk: 4", U = -43.3, PA = [13.6, -5.6];
line("서빙고로(국립중앙박물관 남측)", [[-6050, 5885], [-6300, 5803], [-6520, 5728]], "width: 28, lanes: 6, sidewalk: 4"); line("서빙고로(이촌역 동쪽)", [[-6520, 5728], [-6789, 5625], at(130, U), at(PA[0], U)], M + ", railing: true"); line("서빙고로: 이촌역 지하 통로 위", PA.map((s) => at(s, U)), M + ', noPier: true, noWall: "LR"'); line("서빙고로(이촌역 앞)", [at(PA[1], U), at(-140, U)], M + ", railing: true");
line("서빙고로(이촌역~한강대로)", [at(-140, U), XR[0], [-7262, 5463], [-7400, 5426], [-7490, 5392], [-7600, 5322], [-7700, 5243]], M); line("서빙고로(한강대로 접속)", [[-7700, 5243], [-7850, 5115], [-7975, 5012], [-8117, 4893]], "width: 30, lanes: 8, sidewalk: 4");
line("이촌로51길(이촌건널목 — 차단기는 게임이 저절로 세운다)", XR, "width: 16, lanes: 2, sidewalk: 2.5");
line("한가람아파트 서쪽 길", [XR[1], [-7304, 5531], [-7306, 5634], [-7345, 5650], [-7392, 5797]], "width: 13, lanes: 2, sidewalk: 2.5"); line("한가람아파트 앞길", [[-7306, 5634], [-7180, 5654], [-7110, 5678], [-7040, 5706], [-6868, 5785], [-6790, 5815]], "width: 14, lanes: 2, sidewalk: 3"); line("이촌로71길", [[-6868, 5785], [-6895, 5965]], "width: 14, lanes: 2, sidewalk: 3");
const G1 = "width: 9.5, lanes: 1, oneway: -1", G = [XR[1], [-7185, 5546], [-7140, 5558], at(-150, 22), at(-14, 22)], GE = [at(PA[0], 22), at(180, 22), [-6765, 5702], [-6790, 5815]]; // 65가길은 서쪽으로만 가는 일방통행
line("이촌로65가길(서쪽 일방통행)", [...G, at(PA[1], 22)], G1); line("이촌로65가길: 이촌역 지하 통로 위", [at(PA[1], 22), at(PA[0], 22)], G1 + ', noPier: true, noWall: "LR"'); line("이촌로65가길(서쪽 일방통행)", GE, G1); line("이촌역 4번 출구 앞길", [at(-14, 22), [-7040, 5706]], "width: 10, lanes: 2, sidewalk: 1.5");
// ── 땅 ── 선로·승강장 자리(-45.6)와 서빙고로 자리를 고르고, 둘레는 40m 비탈로 원래 땅에 잇는다
const shapes = [], quad = (nm, Q) => shapes.push(`  { name: "이촌역 ${nm}", walls: false, pts: [${P(Q)}] },`), road = (s) => BASE + (s < -232 ? -1.13 : GN - (s < 0 ? s * 0.00244 : s * 0.0038)), pad = (s) => (s > -186 ? BASE : BASE - 1.1 * Math.min(1, (-186 - s) / 46)), q3 = (s, u, h) => [...at(s, u), h];
const U0 = -78, U1 = 40, cols = [-278, -255, -232, -209, -186, -149, -112, -75, -38, 0, 37, 74, 111, 148, 186], lo = (s) => (s < -186 ? -22 : -16.1), hi = (s) => (s < -186 ? -8 : -15.8), RG = 40;
for (let i = 1; i < cols.length; i++) { const a = cols[i - 1], b = cols[i];
  quad("둘레 비탈", [at(a, U0 - RG), at(b, U0 - RG), q3(b, U0, road(b)), q3(a, U0, road(a))]); quad("둘레 비탈", [q3(a, U1, pad(a)), q3(b, U1, pad(b)), at(b, U1 + RG), at(a, U1 + RG)]);
  quad("서빙고로 자리", [q3(a, U0, road(a)), q3(b, U0, road(b)), q3(b, lo(b), road(b)), q3(a, lo(a), road(a))]); if (a < -186) quad("선로 북쪽 비탈", [q3(a, lo(a), road(a)), q3(b, lo(b), road(b)), q3(b, hi(b), pad(b)), q3(a, hi(a), pad(a))]); quad("선로 자리", [q3(a, hi(a), pad(a)), q3(b, hi(b), pad(b)), q3(b, U1, pad(b)), q3(a, U1, pad(a))]); }
for (const [s, g] of [[-278, -1], [186, 1]]) { const e = s + g * RG, k = [[U0, -50, road], [-50, lo(s), road], [lo(s), hi(s), null], [hi(s), 12, pad], [12, U1, pad]]; for (const [a, b, h] of k) quad("둘레 비탈", [q3(s, a, (h || road)(s)), q3(s, b, (h || pad)(s)), at(e, b), at(e, a)]); quad("둘레 비탈", [q3(s, U0, road(s)), at(e, U0), at(e, U0 - RG), at(s, U0 - RG)]); quad("둘레 비탈", [q3(s, U1, pad(s)), at(e, U1), at(e, U1 + RG), at(s, U1 + RG)]); }
const pit = (nm, s0, s1, u0, u1) => shapes.push(`  { name: "이촌역 지하차도 ${nm}", h: ${f(BASE + FL)}, walls: false, pts: [${P([at(s0, u0), at(s1, u0), at(s1, u1), at(s0, u1)])}] },`), m = 0.45;
pit("통로", C.s0 - m, C.s1 + m, C.u0 - m, C.u1 + m); for (const t of ST) for (const g of [-1, 1]) { const u = [g * SU[0], g * SU[1]].sort((a, b) => a - b); pit("승강장 계단", Math.min(t.t, t.b), Math.max(t.t, t.b), u[0] - 0.2, u[1] + 0.2); }
pit("5번 출구", E5.t, C.s0, E5.u0 - m, E5.u1 + m); pit("1번 출구", E1.t, C.s0, E1.u0 - m, E1.u1 + m); pit("4번 출구", C.s1, E4.t, E4.u0 - m, E4.u1 + m);
// ── 울타리: 65가길 남쪽(한가람아파트 쪽) 방음벽. 길목과 4번 출구는 비운다 ──
const wall = new Path([...G, at(180, 22), [-6768, 5700]]), fences = [], put = (Q, nm) => { for (let i = 1; i < Q.length; i++) fences.push(`  { a: ${pt(Q[i - 1])}, b: ${pt(Q[i])}, type: "apt_sound" }, // 이촌역: ${nm}`); }, sW = (s) => { let b = 0, bd = 1e9; for (let q = 0; q < wall.len; q += 0.5) { const d = Math.abs(su(wall.raw(q))[0] - s); if (d < bd) { bd = d; b = q; } } return b; };
for (const [a, b] of [[20, sW(-23)], [sW(46), sW(200)]]) { const n = Math.max(1, Math.round((b - a) / 30)); put(Array.from({ length: n + 1 }, (_, i) => wall.P(a + ((b - a) * i) / n, 6.2)), "한가람아파트 방음벽"); }
put([[-7612, 5541], [-7480, 5525], [-7345, 5521], [-7318, 5523]], "한강대우아파트 북쪽 방음벽");
// ── 아파트·상가 ──
const apts = [["한가람아파트(이촌) 서쪽", 9, [[-7287, 5550], [-7170, 5564], [-7192, 5638], [-7289, 5622]]], ["한가람아파트(이촌) 가운데", 10, [[-7142, 5574], [-7022, 5621], [-7054, 5685], [-7162, 5642]]], ["한가람아파트(이촌) 동쪽", 11, [[-6980, 5638], [-6792, 5713], [-6826, 5784], [-7016, 5698]]]].map(([n, s, q]) => `  { name: "${n}", style: "oldapt", seed: ${s}, pts: [${P(q)}] },`);
const fill = [`  { name: "이촌1동 상가·주택가", style: "office", floors: [3, 6], pts: [${P([[-7330, 5662], [-7185, 5672], [-7050, 5724], [-6885, 5798], [-6908, 5945], [-7255, 5793], [-7374, 5782]])}] },`];
// ── 선로 ──
const west = [-8647.3, 4771.9], A0 = at(-180, 0), A1 = at(180, 0), rail = (s) => s.replace(/name: "용산~이촌역 선로 \(2선\)", pts: \[(.*?)\], tracks/, (_, q) => { const L = JSON.parse(`[${q}]`).filter((p) => p[0] < -7470 || p[0] < -8000); return `name: "용산~이촌역 선로 (2선)", pts: [${P([...L.filter((p) => !(p[0] > -7470 && p[1] > 5490)), [-7340, 5505], [-7258, 5511], [-7200, 5519.5], A0])}], tracks`; }).replace(/name: "(이촌~서빙고역|이촌~한남역) 선로 \(2선\)", pts: \[(.*?)\], tracks/, (_, n, q) => `name: "${n} 선로 (2선)", pts: [${P([A1, ...JSON.parse(`[${q}]`).filter((p) => p[0] > -6700)])}], tracks`); void west;
// ── 나무 ──
const trees = []; for (let s = -168; s < 160; s += 15) if (!(s > -46 && s < 16) && !(s > 82 && s < 102)) trees.push(at(s, -18.4)); for (let s = -180; s < 180; s += 32) if (!(s > -80 && s < 40)) trees.push(at(s + 7, -23.6)); for (let s = -185; s < 180; s += 30) if (!(s > -60 && s < 24)) trees.push(at(s, -70 - (s % 4)));
// ── 장소 ──
const place = (id, name, x, file, extra) => `  { id: ${id}, name: "${name}", floors: 1, x: ${f(x[0])}, z: ${f(x[1])}, model: "models/${file}", rotationDeg: 0, terrain: "baked", ${extra} },`;
const pl = [place(676, "이촌역", O, "place_이촌역.glb", `type: "기타", noLabel: true`), place(677, "이촌건널목 초소", [-7244, 5498.5], "place_이촌건널목_초소.glb", 'type: "기타", noLabel: true'), place(678, "이촌역", at(-39.6, -17), "place_이촌역_출구.glb", 'type: "지하철역", station: "이촌", line: "경의중앙선", exitNo: 5')];
let t = fs.readFileSync(MD, "utf8"); if (/\bid: 678,(?!.*이촌역)/.test(t)) throw new Error("장소 번호 678이 겹친다");
const block = (name, fn) => { const i = t.indexOf(`export const ${name} = [`), j = t.indexOf("\n];", i); if (i < 0 || j < 0) throw new Error(name); t = t.slice(0, i) + fn(t.slice(i, j)) + t.slice(j); }, keep = (s, re) => s.split("\n").filter((l) => !re.test(l)).join("\n");
const add = (s, L) => { let q = s.replace(/\s*$/, ""); const k = q.lastIndexOf("\n"), last = q.slice(k + 1); if (/^\s*\{.*\}\s*$/.test(last)) q += ","; return q + "\n" + L.join("\n"); };
const OLD = new Set(fs.existsSync(MEM) ? JSON.parse(fs.readFileSync(MEM, "utf8")).roads : []);
const DROP = ["a: [-6050, 5885], b: [-6520, 5718]", "a: [-6520, 5718], b: [-6950, 5552]", "a: [-6950, 5552], b: [-7220, 5450]", "a: [-7220, 5450], b: [-7350, 5412]", "a: [-7350, 5412], b: [-7690, 5130]", "a: [-7690, 5130], b: [-7860, 4951]", "a: [-7860, 4951], b: [-8030, 4772.5]", "a: [-6895, 5965], b: [-6965, 5632]", "a: [-7265, 5810], b: [-7255, 5580]", "a: [-7255, 5580], b: [-7220, 5450]", "a: [-7255, 5580], b: [-7120, 5572]", "a: [-7120, 5572], b: [-6965, 5632]", "a: [-6965, 5632], b: [-6770, 5705]"];
let dropped = 0; block("ROAD_SEGMENTS", (s) => add(s.split("\n").filter((l) => { if (OLD.has(l)) return false; if (DROP.some((d) => l.includes(d))) { dropped++; return false; } return true; }).join("\n"), roads));
block("PLACES", (s) => add(keep(s, /model: "models\/place_이촌(역|건널목)/), pl)); block("TERRAIN_SHAPES", (s) => add(keep(s, /name: "이촌역(·건널목 터| )/), shapes));
block("FENCES", (s) => add(keep(s, /한강대우아파트 북측 철도 방음벽|\/\/ 이촌역:/), fences)); block("APT_COMPLEXES", (s) => add(keep(s, /한가람아파트\(이촌\)/), apts)); block("FILL_ZONES", (s) => add(keep(s, /이촌1동 상가·주택가/), fill)); block("RAILWAYS", rail);
{ const mem = fs.existsSync(MEM) ? JSON.parse(fs.readFileSync(MEM, "utf8")).trees : [], had = new Set(mem.map(String)), i = t.indexOf("export const TREES = ["), j = t.indexOf("];", i), L = JSON.parse(t.slice(t.indexOf("[", i), j + 1).replace(/,\s*\]$/, "]")).filter((q) => !had.has(String(q))), T = trees.map((q) => q.map((v) => +f(v))); t = t.slice(0, t.indexOf("[", i)) + `[${[...L, ...T].map((q) => `[${q.join(", ")}]`).join(", ")}]` + t.slice(j + 1); fs.writeFileSync(MEM, JSON.stringify({ roads, trees: T }, null, 1)); }
fs.writeFileSync(MD, t);
// ── railway.js 역 선로 자리표 ──
const loc = (s, u) => { const p = at(s, u); return `[${Math.round((p[0] - O[0]) * 100) / 100}, ${Math.round((p[1] - O[1]) * 100) / 100}]`; }, trk = (s) => [-TU, TU].map((u) => loc(s, u)).join(", "), way = (u) => [-180, 0, 180].map((s) => loc(s, u)).join(", ");
const txt = `  // ▼ 이촌역(tools/make_ichon/apply_map.mjs가 넣는다): 경의중앙선 지상 2선, 바깥쪽 승강장 두 개\n  "place_이촌역.glb": { railY: ${RAIL}, ends: [\n    { name: "서쪽 선로", dir: [${-D[0]}, ${-D[1]}], tracks: [${trk(-180)}] },\n    { name: "동쪽 선로", dir: [${D[0]}, ${D[1]}], tracks: [${trk(180)}] },\n  ], routes: [\n      { from: 0, to: 0, side: "left", stopFrac: 0.5, path: [${way(-TU)}] },\n      { from: 1, to: 1, side: "right", stopFrac: 0.5, path: [${way(TU)}] },\n    ] },\n  // ▲ 이촌역\n`;
let r = fs.readFileSync(RJ, "utf8").replace(/  \/\/ ▼ 이촌역[\s\S]*?\/\/ ▲ 이촌역\n/, txt); fs.writeFileSync(RJ, r);
console.log("도로", roads.length, "뺀 길", dropped, "땅", shapes.length, "울타리", fences.length, "나무", trees.length);
