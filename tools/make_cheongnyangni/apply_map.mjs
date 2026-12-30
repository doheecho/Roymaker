// 청량리역 일대를 map_data.js에 넣는다(다시 돌리면 예전 청량리역 줄을 지우고 새로 넣는다). 선로 자리표(STATION_RAILS)는 railway.js에 넣는다.
// 쓰는 법: node tools/make_cheongnyangni/apply_map.mjs
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
import { O, D, BASE, at, RAIL, SN, SS, PN, STOP, byN, uAt, FROM, NORTH } from "./layout.mjs";
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../"), MD = ROOT + "map_data.js", RJ = ROOT + "railway.js";
const f = (v) => String(Math.round(v * 10) / 10), pt = (p) => `[${p.map(f).join(", ")}]`, P = (L) => L.map(pt).join(", ");
const zone = (x, z, name, r = 50) => `{ "name": "${name}", "x": ${x}, "z": ${z}, "r": ${r}, "elev": 8.5 }`;
const rails = [
  `  { name: "청량리역 남쪽 선로 (2선)", pts: [${pt(FROM)}, ${pt(at(-440, 20))}, ${pt(at(SS, 26))}], tracks: 2, gap: 6, fence: "rail_chain", elevA: 9, elevB: 0 },`,
  `  { name: "청량리역~창동 선로 (2선)", pts: [${pt(at(SN, 26))}, ${P(NORTH)}], tracks: 2, gap: 6, fence: "rail_chain", bridgeStyle: "girder", bridgeZones: [${[[3812, -5375, "회기 가는 길 건널다리"], [5241, -6820, "이문로 쪽 건널다리"], [5176, -6696, "외대앞 남쪽 건널다리"], [5936, -8256, "신이문 북쪽 건널다리"], [5770, -10480, "석계역 건널다리"], [5634, -10847, "석계역 북쪽 건널다리"], [4829, -13152, "월계역 남쪽 건널다리"], [4765, -13897, "월계역 북쪽 건널다리"], [4382, -14655, "녹천 남쪽 건널다리"], [4142, -14969, "녹천역 앞 건널다리"], [3645, -15856, "녹천 북쪽 건널다리"], [3274, -17025, "창동역 건널다리"]].map((q) => zone(...q)).join(", ")}] },`,
];
// ── 땅: 역·광장 자리를 한 높이로 고르고 둘레 28m는 원래 땅까지 비탈로 잇는다 ──
const shapes = [], FLAT = [[-336, 10], [-200, -20], [-135, -32], [-104, -58], [-66, -84], [-66, -228], [-40, -288], [60, -268], [150, -247], [170, -140], [200, -90], [290, -72], [350, -40], [430, -30], [566, 8], [566, 44], [430, 88], [352, 172], [-106, 172], [-135, 84], [-200, 78], [-336, 44]].map((p) => at(...p));
{ const n = FLAT.length, area = FLAT.reduce((q, p, i) => { const r = FLAT[(i + 1) % n]; return q + p[0] * r[1] - r[0] * p[1]; }, 0), g = area > 0 ? 1 : -1, nor = (p, q) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]); return [(g * (q[1] - p[1])) / l, (-g * (q[0] - p[0])) / l]; };
  const out = FLAT.map((p, i) => { const a = nor(FLAT[(i + n - 1) % n], p), b = nor(p, FLAT[(i + 1) % n]), k = 28 / Math.max(0.6, 1 + a[0] * b[0] + a[1] * b[1]); return [p[0] + (a[0] + b[0]) * k, p[1] + (a[1] + b[1]) * k]; }), mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
  FLAT.forEach((p, i) => { const j = (i + 1) % n, m = Math.max(1, Math.round(Math.hypot(FLAT[j][0] - p[0], FLAT[j][1] - p[1]) / 40)); for (let k = 0; k < m; k++) shapes.push(`  { name: "청량리역 터 둘레 비탈", walls: false, pts: [${[pt([...mix(p, FLAT[j], k / m), BASE]), pt([...mix(p, FLAT[j], (k + 1) / m), BASE]), pt(mix(out[i], out[j], (k + 1) / m)), pt(mix(out[i], out[j], k / m))].join(", ")}] },`); });
  shapes.push(`  { name: "청량리역 터", h: ${BASE}, walls: false, pts: [${P(FLAT)}] },`); }
const place = (id, x, file, extra, rot = 0) => `  { id: ${id}, name: "청량리역", floors: 1, x: ${f(x[0])}, z: ${f(x[1])}, model: "models/${file}", rotationDeg: ${rot}, terrain: "baked", ${extra} },`;
const sub = (n) => `type: "지하철역", station: "청량리", line: "1호선", exitNo: ${n}`, pl = [place(3300, O, "place_청량리역_본체.glb", 'type: "기타", noLabel: true'), place(3301, O, "place_청량리역_광장.glb", 'type: "기타", noLabel: true'), place(3302, O, "place_청량리역_간판.glb", 'type: "기타", noLabel: true'), place(3303, at(-46, -200), "place_청량리역_4번출구.glb", sub(4)), place(3304, at(-2, -196), "place_청량리역_5번출구.glb", sub(5) + ", noLabel: true")];
let t = fs.readFileSync(MD, "utf8");
const block = (name, fn) => { const i = t.indexOf(`export const ${name} = [`), j = t.indexOf("\n];", i); if (i < 0 || j < 0) throw new Error(name); t = t.slice(0, i) + fn(t.slice(i, j)) + t.slice(j); };
const add = (s, L) => { let q = s.replace(/\s*$/, ""); const k = q.lastIndexOf("\n"), last = q.slice(k + 1); if (/^\s*\{.*\}\s*$/.test(last)) q += ","; return q + "\n" + L.join("\n"); }, keep = (s, re) => s.split("\n").filter((l) => !re.test(l)).join("\n");
for (const i of [3300, 3301, 3302, 3303, 3304]) if (new RegExp(`\\bid: ${i},(?!.*청량리)`).test(t)) throw new Error("장소 번호가 겹친다 " + i);
block("PLACES", (s) => add(keep(s, /model: "models\/place_청량리역_/), pl)); block("TERRAIN_SHAPES", (s) => add(keep(s, /name: "청량리역 /), shapes));
// 선로 22·23(역 자리를 지나던 임시 선로)은 역 안 선로로 바뀌고, 선로 21은 역 쪽으로 내려온다
block("RAILWAYS", (s) => add(keep(s, /name: "(청량리역 남쪽 선로|청량리역~창동|선로 2[23]")/).replace(/(name: "선로 21".*?), elev: 12 \}/, "$1, elevA: 12, elevB: 9 }"), rails));
fs.writeFileSync(MD, t);
// ── railway.js 역 선로 자리표 ──
const loc = (p) => `[${Math.round((p[0] - O[0]) * 100) / 100}, ${Math.round((p[1] - O[1]) * 100) / 100}]`, dv = (g) => `[${(D[0] * g).toFixed(4)}, ${(D[1] * g).toFixed(4)}]`;
const route = (n, end = SN) => { const T = byN(n), S = []; for (let s = SS; s < end - 0.1; s += s < -140 || s >= PN ? 12 : 60) S.push(s); S.push(end); const q = S.map((s) => [s, uAt(T, s)]); let L = 0, k = 0; q.forEach((p, i) => { if (!i) return; const a = q[i - 1], l = Math.hypot(p[0] - a[0], p[1] - a[1]); if (a[0] < STOP && p[0] >= STOP) k = L + (l * (STOP - a[0])) / (p[0] - a[0]); L += l; }); return `stopFrac: ${(k / L).toFixed(5)}, path: [${q.map((p) => loc(at(...p))).join(", ")}]`; };
const ends = (name, g, s) => `    { name: "${name}", dir: ${dv(g)}, tracks: [${[4, 5].map((n) => loc(at(s, byN(n).u))).join(", ")}] },`;
const txt = `  // ▼ 청량리역(tools/make_cheongnyangni/apply_map.mjs가 넣는다): 본선 = 타는 곳 4·5번, loop = 본선에서 갈라졌다 다시 붙는 3·6번(KTX), branch = 1번 타는 곳에서 끝나는 수인분당선\n  "place_청량리역_본체.glb": { railY: ${RAIL}, ends: [\n${ends("남쪽 선로", -1, SS)}\n${ends("북쪽 선로", 1, SN)}\n  ], routes: [\n      { from: 0, to: 0, side: "left", only: ["gj", "itx"], ${route(4)} },\n      { from: 1, to: 1, side: "right", only: ["gj", "itx"], ${route(5)} },\n      { from: 0, to: 0, side: "right", loop: true, only: ["ktx"], psd: false, ${route(3)} },\n      { from: 1, to: 1, side: "left", loop: true, only: ["ktx"], psd: false, ${route(6)} },\n      { from: 0, to: null, side: "right", branch: "suin", only: ["suin"], ${route(1, PN - 5)} },\n    ] },\n  // ▲ 청량리역\n`;
let r = fs.readFileSync(RJ, "utf8").replace(/  \/\/ ▼ 청량리역[\s\S]*?\/\/ ▲ 청량리역\n/, ""); r = r.replace("\n};\nexport function railStationAnchors", "\n" + txt + "};\nexport function railStationAnchors"); fs.writeFileSync(RJ, r);
console.log("땅", shapes.length, "선로", rails.length);
