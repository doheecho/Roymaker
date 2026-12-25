// 그랜드 하얏트를 map_data.js에 넣는다(다시 돌리면 예전 하얏트 줄을 지우고 새로 넣는다): 장소·소월로와 둘레 길·땅 구역
// 쓰는 법: node tools/make_hyatt/apply_map.mjs
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
import { O, SOWOL, S44q, STq, LNq, L, BR, HOENAMU } from "./layout.mjs"; import { APP, ring } from "./field.mjs"; import { shapes } from "./ground_shapes.mjs";
const MD = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../map_data.js"), f = (v) => String(Math.round(v * 10) / 10), pt = (p) => `[${p.map(f).join(", ")}]`, W = (p) => [p[0] + O[0], p[1] + O[1]];
let s = fs.readFileSync(MD, "utf8"); const nl = s.includes("\r\n") ? "\r\n" : "\n";
const line = (q, opt, name) => q.slice(1).map((b, i) => `  { a: ${pt(q[i])}, b: ${pt(b)}, ${opt} }, // 하얏트 둘레: ${name}`);
const roads = [...line(SOWOL, "width: 22, sidewalk: 5, lanes: 4", "소월로"), ...line(S44q.pts.map(W), "width: 30, sidewalk: 3.5, lanes: 6", "회나무로44길"), ...line(HOENAMU.map((p) => W(L(...p))), "width: 16, sidewalk: 3.5, lanes: 2", "회나무로"), ...line(STq.pts.map(W), "width: 12, sidewalk: 3, lanes: 2", "호텔 서쪽 길"), ...line(LNq.pts.map(W), "width: 10, lanes: 2", "호텔 남쪽 골목"), ...line([SOWOL.find((p) => p[0] === -3590), W(APP.P.P(3))], "width: 11, lanes: 2", "주차장 들머리")];
const drop = (name, test) => { const i = s.indexOf(`export const ${name} = [`), e = s.indexOf(`${nl}];`, i); s = s.slice(0, i) + s.slice(i, e).split(nl).filter((l) => !test(l)).join(nl) + s.slice(e); }, push = (name, lines) => { const e = s.indexOf(`${nl}];`, s.indexOf(`export const ${name} = [`)); s = s.slice(0, e) + nl + lines.join(nl) + s.slice(e); };
drop("PLACES", (l) => l.includes("place_그랜드하얏트서울")); drop("ROAD_SEGMENTS", (l) => l.includes("// 하얏트 둘레:")); for (const n of ["FILL_ZONES", "TERRAIN_SHAPES"]) drop(n, (l) => l.includes('name: "하얏트 '));
const i0 = s.indexOf("export const PLACES"), id = Math.max(...[...s.slice(i0, s.indexOf(`${nl}];`, i0)).matchAll(/\bid: (\d+)/g)].map((m) => +m[1])) + 1;
push("PLACES", [`  { id: ${id}, name: "그랜드 하얏트 서울", floors: 20, type: "기타", x: ${O[0]}, z: ${O[1]}, model: "models/place_그랜드하얏트서울.glb", rotationDeg: 0, terrain: "baked" },`]);
push("ROAD_SEGMENTS", roads); push("TERRAIN_SHAPES", shapes().map((o) => `  { name: ${JSON.stringify(o.name)}, h: ${o.h}, walls: false, pts: [${o.pts.map((p) => `[${p.join(", ")}]`).join(", ")}] },`));
push("FILL_ZONES", [`  { name: "하얏트 둘레", style: "empty", pts: [${ring.filter((_, i) => i % 3 === 0).map((p) => pt(W(p))).join(", ")}] },`, `  { name: "하얏트 육교 북쪽", style: "empty", pts: [${[[1172, 110], [1196, 15], [1248, 15], [1230, 130], [1080, 330], [1010, 320]].map((p) => pt(W(L(...p)))).join(", ")}] },`]); // 숲 나무는 모델 안에 있다
fs.writeFileSync(MD, s); console.log("넣음: 도로", roads.length, "땅 구역", shapes().length, "장소", id);
