// node tools/make_nongol/apply_map.mjs → map_data.js(도로 2줄 · 후문길 비탈 · 두 건물 자리). 다시 돌려도 된다
import fs from "fs"; import { ROADS, shapes } from "./layout.mjs";
const F = new URL("../../map_data.js", import.meta.url); let s = fs.readFileSync(F, "utf8"); const nl = s.includes("\r\n") ? "\r\n" : "\n";
for (const [a, b] of ROADS) { if (s.includes(a)) s = s.replace(a, b); else if (!s.includes(b)) console.warn("도로 줄을 못 찾음:", a.slice(0, 50)); }
s = s.split(nl).filter((l) => !l.includes('name: "논골 후문길')).join(nl);
const L = shapes().map((q, i) => `  { name: "논골 후문길 ${i + 1}", pts: ${JSON.stringify(q.pts)}, walls: false },`).join(nl);
s = s.replace(/export const TERRAIN_SHAPES = \[/, (m) => m + nl + L);
const P = { 25: `x: 117.4, z: -98 }, // 건물은 id 26(place_논골상가.glb) 안에 있다`, 26: `x: 106.6, z: -153.5, model: "models/place_논골상가.glb", rotationDeg: 0, terrain: "baked" },` };
for (const id in P) s = s.replace(new RegExp(`(\\{ id: ${id}, name: "[^"]*", floors: \\d+, type: "[^"]*", ).*`), (m, a) => a + P[id]);
fs.writeFileSync(F, s); console.log(L.split(nl).length, "구역");
