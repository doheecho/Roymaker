// 서빙고역~한남역 사이 언덕을 깎아 철길·서빙고로·강변북로를 평평하게 놓는다(다시 돌리면 예전 줄을 지우고 새로 넣는다).
// 쓰는 법: node tools/make_bogwang/build_bogwang.mjs && node tools/make_bogwang/apply_map.mjs (tools/make_seobinggo/apply_map.mjs를 다시 돌렸으면 이것도 다시 돌린다)
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url"; import { O, RD_E, RD_W, WE, SE, WW, SW, FLY, RAIL_PTS, KB_A, MG, cut } from "./layout.mjs";
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../"), MD = ROOT + "map_data.js", MEM = ROOT + "tools/make_bogwang/lines.json", M = await import(MD), { st } = await cut(M);
const f = (v) => String(Math.round(v * 10) / 10), pt = (p) => `[${p.map(f).join(", ")}]`, P = (L) => L.map(pt).join(", "), roads = [], line = (nm, Q, o) => { for (let i = 1; i < Q.length; i++) roads.push(`  { a: ${pt(Q[i - 1].slice(0, 2))}, b: ${pt(Q[i].slice(0, 2))}, ${typeof o === "function" ? o(i) : o} }, // ${nm}`); };
const NOX = ", crosswalkA: false, crosswalkB: false, signalA: false, signalB: false";
line("서빙고로(오산고등학교 밑)", RD_E, `width: ${WE}, lanes: 4, sidewalk: ${SE}` + NOX); line("서빙고로(보광동)", RD_W, `width: ${WW}, lanes: 6, sidewalk: ${SW}`);
line("서빙고고가차도(서빙고로 → 강변북로 서쪽 방향)", FLY, (i) => `width: 11, lanes: 2, oneway: 1, railing: true, elevA: ${FLY[i - 1][2]}, elevB: ${FLY[i][2]}${i > 7 ? ', noWall: "L"' : ""}${i === FLY.length - 1 ? `, ramp: true, nodeB: ${pt(MG[1])}` : ""}` + NOX);
line("강변북로(서쪽 방향, 서빙고고가차도 만나는 곳)", [KB_A[3], ...MG, KB_A[5]], (i) => `width: 24, kind: "expressway"${i === 2 ? ', noWall: "R"' : ""}`);
// 땅
const shapes = [], quad = (nm, Q, w = "walls: false") => shapes.push(`  { name: "보광언덕 ${nm}", ${w}, pts: [${P(Q)}] },`);
for (let i = 1; i < st.length; i++) { const a = st[i - 1], b = st[i], row = (q, k) => (k < 0 ? [...q.o, q.h] : [...q.pt(q.S[k][0]), q.S[k][1]]), flat = a.top - a.h < 1.2 && b.top - b.h < 1.2, n = Math.min(a.S.length, b.S.length);
  quad("평지", [row(a, -1), row(b, -1), row(b, 0), row(a, 0)]); if (flat) quad("북쪽 비탈", [[...a.at(a.w + 14)], [...b.at(b.w + 14)], row(b, -1), row(a, -1)]);
  for (let k = 1; k < n; k++) quad("남쪽", [row(a, k - 1), row(b, k - 1), row(b, k), row(a, k)]); }
let t = fs.readFileSync(MD, "utf8"); if (/\bid: 682,(?!.*보광언덕)/.test(t)) throw new Error("장소 번호가 겹친다");
const block = (name, fn) => { const i = t.indexOf(`export const ${name} = [`), j = t.indexOf("\n];", i); if (i < 0 || j < 0) throw new Error(name); t = t.slice(0, i) + fn(t.slice(i, j)) + t.slice(j); }, keep = (s, re) => s.split("\n").filter((l) => !re.test(l)).join("\n"), add = (s, L) => { let q = s.replace(/\s*$/, ""); const last = q.slice(q.lastIndexOf("\n") + 1); if (/^\s*\{.*\}\s*$/.test(last)) q += ","; return q + "\n" + L.join("\n"); };
const OLD = new Set(fs.existsSync(MEM) ? JSON.parse(fs.readFileSync(MEM, "utf8")).roads : []), DROP = [/서빙고고가차도 (동측 오르막|본선|서측 내리막)/, /a: \[-3510, 5700\], b: \[-3810, 5845\]/, /a: \[-3900, 5886\], b: \[-3810, 5845\]/, /a: \[-3261\.3, 5673\.7\], b: \[-3458\.8, 5821\.6\]/]; let dropped = 0;
block("ROAD_SEGMENTS", (s) => add(s.split("\n").filter((l) => { if (OLD.has(l)) return false; if (DROP.some((d) => d.test(l))) { dropped++; return false; } return true; }).join("\n"), roads));
// 강변북로 동쪽 방향: 한남역 앞 고가로 올라가는 자리가 5m 턱이던 것을 긴 오르막으로 잇는다
for (const [a, b] of [['b: [-3059.3, 5464.8], width: 24, kind: "expressway" }', 'b: [-3059.3, 5464.8], width: 24, kind: "expressway", elevA: 0, elevB: 5 }'], ['b: [-3060, 5465], width: 24, kind: "expressway", elevB: 5 }', 'b: [-3060, 5465], width: 24, kind: "expressway", elevA: 5, elevB: 5 }']]) if (t.includes(a)) t = t.replace(a, b); else if (!t.includes(b)) throw new Error("강변북로 오르막");
block("TERRAIN_SHAPES", (s) => add(keep(s, /name: "보광언덕 /), shapes));
block("PLACES", (s) => add(keep(s, /place_보광언덕\.glb/), [`  { id: 682, name: "보광동 언덕 옹벽", floors: 1, x: ${O[0]}, z: ${O[1]}, model: "models/place_보광언덕.glb", rotationDeg: 0, terrain: "baked", type: "기타", noLabel: true },`]));
// 집 자동 채움: 깎은 자리 위에 집이 걸치지 않게 비탈 위 끝에서 조금 물린다
block("FILL_ZONES", (s) => { let hit = 0; const o = s.replace(/(name: "보광·서빙고동 주택가".*?pts: )\[\[.*?\]\]/, (_, h) => { hit = 1; const top = st.filter((q, i) => i % 5 === 0 && q.c[0] < -3130).map((q) => q.at(q.w + 7)); return `${h}[${P([[-4290, 5420], [-3680, 5140], [-3170, 5180], [-3170, 5250], ...top, [-3895, 5846], [-4195, 5930]])}]`; }); if (!hit) throw new Error("집 자리"); return o; });
block("RAILWAYS", (s) => { let hit = 0; const o = s.replace(/(name: "서빙고역~한남역 선로 \(2선\)", pts: )\[(.*?)\](, tracks)/, (_, h, q, e) => { hit = 1; const L = JSON.parse(`[${q}]`); return `${h}[${P([...L.filter((p) => p[0] < -4100), ...RAIL_PTS, ...L.filter((p) => p[0] > -2950)])}]${e}`; }); if (!hit) throw new Error("선로"); return o; });
fs.writeFileSync(MD, t); fs.writeFileSync(MEM, JSON.stringify({ roads }, null, 1)); console.log("도로", roads.length, "뺀 길", dropped, "땅", shapes.length);
