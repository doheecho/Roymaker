// 반얀트리 서울을 map_data.js에 넣는다(다시 돌리면 예전 반얀트리 줄을 지우고 새로 넣는다): 장소·장충단로·땅 구역
// 쓰는 법: node tools/make_banyan/apply_map.mjs
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
import { O, JCD, APP, R, G, H } from "./layout.mjs"; import { shapes } from "./ground_shapes.mjs";
const MD = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../map_data.js"), f = (v) => String(Math.round(v * 10) / 10), pt = (p) => `[${p.map(f).join(", ")}]`;
let s = fs.readFileSync(MD, "utf8"); const nl = s.includes("\r\n") ? "\r\n" : "\n";
const js = (o) => `{ name: ${JSON.stringify(o.name)}${o.h != null ? `, h: ${o.h}` : ""}${o.walls === false ? ", walls: false" : ""}, pts: [${o.pts.map((p) => `[${p.join(", ")}]`).join(", ")}] }`;
// 장충단로: 꺾인 점을 지나는 조각들. 마지막 짧은 조각 = 교차로에서 호텔 진입로까지
const roads = []; for (let i = 1; i < JCD.length; i++) roads.push(`  { a: ${pt(JCD[i - 1])}, b: ${pt(JCD[i])}, width: 22, sidewalk: 5, lanes: 4 },`);
{ const e = APP.P(3, 0); roads.push(`  { a: ${pt(JCD[9])}, b: ${pt([e[0] + O[0], e[1] + O[1]])}, width: 13, lanes: 2 },`); }
const drop = (name, test) => { const i = s.indexOf(`export const ${name} = [`), e = s.indexOf(`${nl}];`, i); const b = s.slice(i, e).split(nl).filter((l) => !test(l)); s = s.slice(0, i) + b.join(nl) + s.slice(e); }, push = (name, lines) => { const i = s.indexOf(`export const ${name} = [`), e = s.indexOf(`${nl}];`, i); s = s.slice(0, e) + nl + lines.join(nl) + s.slice(e); };
const old = new Set(roads.map((r) => r.trim())); drop("PLACES", (l) => l.includes("place_반얀트리서울")); drop("ROAD_SEGMENTS", (l) => old.has(l.trim())); drop("FILL_ZONES", (l) => l.includes('name: "반얀트리 ')); drop("TERRAIN_SHAPES", (l) => l.includes('name: "반얀트리 '));
const i0 = s.indexOf("export const PLACES"), ids = [...s.slice(i0, s.indexOf(`${nl}];`, i0)).matchAll(/\bid: (\d+)/g)].map((m) => +m[1]);
push("PLACES", [`  { id: ${Math.max(...ids) + 1}, name: "반얀트리 서울", floors: 20, type: "기타", x: ${O[0]}, z: ${O[1]}, model: "models/place_반얀트리서울.glb", rotationDeg: 0, terrain: "baked" },`]);
push("ROAD_SEGMENTS", roads); push("TERRAIN_SHAPES", shapes().map((o) => `  ${js(o)},`)); 
// 게임이 숲 나무를 자동으로 심지 않는 자리(모델 안에 나무가 있다)
const zones = [["반얀트리 진입로", [0, 40, 80, 120, 160, 200, 214].map((q) => APP.P(q, -9)).concat([214, 200, 160, 120, 80, 40, 0].map((q) => APP.P(q, 16)))], ["반얀트리 호텔", R([[385, 830], [480, 690], [570, 645], [630, 500], [1100, 635], [1160, 640], [1215, 640], [1310, 580], [1440, 535], [1520, 570], [1605, 535], [1690, 552], [1760, 492], [1850, 487], [1995, 540], [1960, 590], [1830, 610], [1745, 695]]).concat([G(32, 163), G(46, 108), G(101, 108), G(101, -19)], R([[1330, 1140], [1250, 1158], [1175, 1118], [1100, 1010], [900, 966], [815, 1005], [765, 1150], [700, 1138], [420, 1045], [375, 945]]))], ["반얀트리 코트", [H(-53, -34), H(53, -34), H(53, 34), H(-53, 34)]]];
push("FILL_ZONES", zones.map(([n, q]) => `  { name: ${JSON.stringify(n)}, style: "empty", pts: [${q.map((p) => pt([p[0] + O[0], p[1] + O[1]])).join(", ")}] },`));
fs.writeFileSync(MD, s); console.log("넣음: 도로", roads.length, "땅 구역", shapes().length, "장소", Math.max(...ids) + 1);
