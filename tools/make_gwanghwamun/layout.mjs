// layout.py가 만든 자리표를 읽는다. P(화면, px, py) → raw [x, z]
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const H = path.dirname(fileURLToPath(import.meta.url));
export const L = JSON.parse(fs.readFileSync(H + "/layout.json", "utf8")), G = JSON.parse(fs.readFileSync(H + "/base_terrain.json", "utf8"));
export const O = L.O, BASE = L.base, K = 1.56; // K = 실제 1m
export const P = (f, x, y) => { const [o, a, b] = L.aff[f]; return [o[0] + ((a[0] - o[0]) * x + (b[0] - o[0]) * y) / 1000, o[1] + ((a[1] - o[1]) * x + (b[1] - o[1]) * y) / 1000]; };
export const Q = (f, ...p) => p.map(([x, y]) => P(f, x, y));
export function Hraw(x, z) { let u = (x - G.x0) / G.c, v = (z - G.z0) / G.c; const i = Math.max(0, Math.min(G.nx - 2, Math.floor(u))), j = Math.max(0, Math.min(G.nz - 2, Math.floor(v))); u -= i; v -= j; const a = (p, q) => G.a[(j + q) * G.nx + i + p]; return (a(0, 0) * (1 - u) + a(1, 0) * u) * (1 - v) + (a(0, 1) * (1 - u) + a(1, 1) * u) * v; }
export const gy = (p) => Hraw(p[0], p[1]) - BASE; // 그 자리 땅 높이(모델 y)
