// 금호초 블록을 게임에 넣는다: geumho_ground_data.js, map_data.js(도로·건물·정류장·빈 구역). 여러 번 돌려도 같다
import fs from "fs"; import path from "path"; import zlib from "zlib"; import { fileURLToPath } from "url";
import * as L from "./layout.mjs";
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), "../.."), TAG = L.TAG;
const pack = (A, cols) => { const d = new Int16Array(A.length); for (let i = 0; i < A.length; i++) { const v = Math.round(A[i] * 100); d[i] = i % cols ? v - Math.round(A[i - 1] * 100) : v; } return zlib.gzipSync(Buffer.from(d.buffer), { level: 9 }).toString("base64"); };
const xs = L.EDGE.map((p) => p[0]), zs = L.EDGE.map((p) => p[1]), x0 = Math.floor(Math.min(...xs)) - 3, z0 = Math.floor(Math.min(...zs)) - 3, C = Math.ceil(Math.max(...xs)) + 3 - x0 + 1, N = Math.ceil(Math.max(...zs)) + 3 - z0 + 1;
const F = new Float32Array(C * N), G = new Float32Array(C * N), ins = new Uint8Array(C * N);
for (let j = 0; j < N; j++) for (let i = 0; i < C; i++) { const x = x0 + i, z = z0 + j; ins[j * C + i] = L.inside(x, z) ? 1 : 0; let f = ins[j * C + i] ? L.floorY(x, z) : L.out(x, z); if (ins[j * C + i]) { const e = L.near(L.EDGE, x, z, true), o = L.out(x, z); if (e.d < 1 || (e.d < 1.5 && Math.abs(f - o) > 0.9)) f = o; } F[j * C + i] = f; } // 담·옹벽 바로 안쪽은 바깥 보도 높이(보도가 담을 타고 오르지 않게)
for (let j = 0; j < N; j++) for (let i = 0; i < C; i++) { let m = 1e9; for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) { const u = i + a, v = j + b; if (u >= 0 && v >= 0 && u < C && v < N) m = Math.min(m, F[v * C + u]); } G[j * C + i] = m - 0.6; }
const px = -720, pz = 270, pc = 2, pC = 151, pN = 146, O = new Float32Array(pC * pN), W = new Float32Array(pC * pN);
for (let j = 0; j < pN; j++) for (let i = 0; i < pC; i++) { const [h, w] = L.outer(px + i * pc, pz + j * pc); O[j * pC + i] = h; W[j * pC + i] = w; }
fs.writeFileSync(path.join(R, "geumho_ground_data.js"), `// 금호초·열린금호교육문화관 블록 땅 높이 (tools/make_geumho/apply_map.mjs로 만든 파일 — 손으로 고치지 않는다)\n// o/G/F/edge: 부지 안쪽(칸 1), p/O/W: 둘레 금호산길·금호산12길 높이와 비중(칸 2). 좌표·높이는 raw\nexport const GEUMHO_GROUND = ${JSON.stringify({ o: [x0, z0, 1, C, N], G: pack(G, C), F: pack(F, C), edge: L.EDGE, p: [px, pz, pc, pC, pN], O: pack(O, pC), W: pack(W, pC) })};\n`);
const f = path.join(R, "map_data.js"); let s = fs.readFileSync(f, "utf8"); const nl = s.includes("\r\n") ? "\r\n" : "\n";
const edit = (name, drop, add) => { const i = s.indexOf(`export const ${name} = [`), e = s.indexOf(nl + "];", i), Ls = s.slice(i, e).split(nl), K = Ls.filter((l) => !drop(l)); console.log(name, "지움", Ls.length - K.length, "넣음", add.length); s = s.slice(0, i) + K.join(nl) + (add.length ? nl + add.join(nl) : "") + s.slice(e); };
const p2 = (p) => `[${p.map((v) => +v.toFixed(1)).join(", ")}]`;
const old = ["a: [-649.9, 284.9], b: [-650.3, 456.6]", "a: [-650.3, 456.6], b: [-649.3, 472.4]", "a: [-649.3, 472.4], b: [-663.4, 708.1]", "a: [-436.1, 470.6], b: [-649.3, 472.4]", "a: [-483.6, 227.3], b: [-479.3, 355.1]", "a: [-479.3, 355.1], b: [-436.1, 470.6]", "a: [-436.1, 470.6], b: [-406.9, 492.9]"];
edit("ROAD_SEGMENTS", (l) => l.includes(TAG) || old.some((o) => l.includes(o)), L.ROADS.map((r) => { const { a, b, n, curve, ...q } = r; return `  { a: ${p2(a)}, b: ${p2(b)}, ${curve ? `curve: ${p2(curve)}, ` : ""}${Object.entries(q).map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join(", ")} }, ${TAG} ${n}`; }));
const g0 = (x, z) => { const u = x - x0, v = z - z0, c = u | 0, r = v | 0, p = u - c, q = v - r, i = r * C + c; return (G[i] * (1 - p) + G[i + 1] * p) * (1 - q) + (G[i + C] * (1 - p) + G[i + C + 1] * p) * q; };
s = s.replace(/^  \{ id: 225,.*$/m, `  { id: 225, name: "금호초등학교", floors: 5, type: "학교", x: -561.6, z: 336.6, y: ${(-g0(-561.6, 336.6)).toFixed(2)}, model: "models/place_금호초열린금호.glb", rotationDeg: 0, terrain: "baked" }, ${TAG} 학교·열린금호교육문화관·유치원·금호산길 상가·성덕주택 — tools/make_geumho`);
for (const [id, x, z] of [[291, -642.6, 309], [292, -642.6, 410], [293, -656.6, 419.3]]) s = s.replace(new RegExp(`(\\{ id: ${id}, [^\\n]*?x: )[-\\d.]+(, z: )[-\\d.]+`), `$1${x}$2${z}`);
edit("FILL_ZONES", (l) => l.includes(TAG), [`  { name: "금호초 블록", style: "empty", pts: [${L.EDGE.filter((_, i) => i % 2 === 0).map(p2).join(", ")}] }, ${TAG}`, ...L.FILL.map(({ pts, ...q }) => `  { ${Object.entries(q).map(([k, v]) => `${k}: ${JSON.stringify(v)}`).join(", ")}, pts: [${pts.map(p2).join(", ")}] }, ${TAG}`)]);
fs.writeFileSync(f, s);
