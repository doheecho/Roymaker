// 하얏트 땅 높이(BASE 기준): 평지·길은 정한 높이, 그 사이 비탈은 라플라스 방정식으로 매끈하게 잇는다
import { O, BASE, PADS, APPq, S44q, STq, LNq, GTq, ENq, GPq, WSq, PGq, PSq, PWq, PCq, Path, RING, L } from "./layout.mjs";
import { makeGround } from "../make_oksu/ground.mjs"; import { TERRAIN_SHAPES } from "../../map_data.js";
export const inside = ([x, z], q) => { let c = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) { const a = q[i], b = q[j]; if (a[1] > z !== b[1] > z && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
export const ringDist = (p, q, closed = true) => { let m = 1e9; for (let i = 0; i < q.length - (closed ? 0 : 1); i++) { const a = q[i], b = q[(i + 1) % q.length], dx = b[0] - a[0], dz = b[1] - a[1], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz || 1))); m = Math.min(m, Math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)); } return m; };
const nat0 = await makeGround(TERRAIN_SHAPES.filter((s) => !/^하얏트/.test(s.name || "")), [-4200, 2200, -3300, 3000]);
export const natural = ([x, z]) => nat0(x + O[0], z + O[1]) - BASE;
export const ring = (() => { const c = RING.map(([x, y]) => L(x, y)), n = c.length, out = []; for (let i = 0; i < n; i++) { const a = c[(i + n - 1) % n], b = c[i], d = c[(i + 1) % n], e = c[(i + 2) % n]; for (let k = 0; k < 6; k++) { const t = k / 6, f = (j) => 0.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t ** 3); out.push([f(0), f(1)]); } } return out; })();
// 길: w = 평평한 반폭. 둘레 끝에서는 30 안쪽부터 원래 지형 높이로 스르르 이어진다
const road = (name, q, w, { game = false, ends = [true, true] } = {}) => {
  const P = new Path(q.pts, q.pts.map((p, i) => q.hs[i] ?? natural(p))); let a = null, b = null; for (let s = 0; s <= P.len; s++) if (inside(P.P(s), ring)) { a ??= s; b = s; }
  const y = (s) => { s = Math.max(0, Math.min(P.len, s)); const h = P.y(s), d = Math.min(ends[0] ? s - a : 99, ends[1] ? b - s : 99), k = Math.max(0, Math.min(1, 1 - d / 30)); return k > 0 ? h + (natural(P.P(s)) - h) * k * k * (3 - 2 * k) : h; };
  P.yy = y; const xs = P.p.map((p) => p[0]), zs = P.p.map((p) => p[1]), bx = [Math.min(...xs) - w - 4, Math.min(...zs) - w - 4, Math.max(...xs) + w + 4, Math.max(...zs) + w + 4];
  const hit = (p) => { if (p[0] < bx[0] || p[0] > bx[2] || p[1] < bx[1] || p[1] > bx[3]) return null; const [d0, s0] = P.near(p); if (d0 > w + 5) return null; let m = [1e9, 0]; for (let s = Math.max(0, s0 - 2.5); s <= Math.min(P.len, s0 + 2.5); s += 0.25) { const c = P.P(s), d = Math.hypot(c[0] - p[0], c[1] - p[1]); if (d < m[0]) m = [d, s]; } const s = m[1], c = P.P(s), d = P.dir(s), v = (p[0] - c[0]) * d[0] + (p[1] - c[1]) * d[1]; return { s, d: m[0], u: (p[0] - c[0]) * -d[1] + (p[1] - c[1]) * d[0], on: Math.abs(v) < 0.6 }; };
  return { name, P, w, a: Math.max(0, a - 6), b: Math.min(P.len, b + 6), y, hit, game };
};
export const S44 = road("s44", S44q, 18.6, { game: true, ends: [true, false] }), ST = road("st", STq, 9.5, { game: true, ends: [false, true] }), LN = road("ln", LNq, 7.5, { game: true, ends: [false, true] });
export const APP = road("app", APPq, 6.6, { ends: [true, false] }), GT = road("gt", GTq, 10.5, { ends: [false, false] }), EN = road("en", ENq, 4.5, { ends: [false, false] }), GP = road("gp", GPq, 3.2, { ends: [false, false] }), WS = road("ws", WSq, 2.6, { ends: [false, false] });
export const PG = road("pg", PGq, 2.6, { ends: [false, false] }), PS = road("ps", PSq, 2.6, { ends: [true, false] }), PW = road("pw", PWq, 2.6, { ends: [false, false] }), PC = road("pc", PCq, 2.2, { ends: [false, false] });
export const ROADS = [GT, APP, S44, ST, LN, EN, GP, WS, PG, PS, PW, PC], PADQ = [...PADS].reverse();
export const padY = (q, p) => (typeof q.y === "function" ? q.y(p) : q.y);
export function fixed(p) { for (const q of PADQ) if (inside(p, q.ring)) return padY(q, p); for (const r of ROADS) { const h = r.hit(p); if (h && h.d <= r.w && h.on) return r.y(h.s); } return inside(p, ring) ? null : natural(p); }
const xs = ring.map((q) => q[0]), zs = ring.map((q) => q[1]); export const CELL = 2, X0 = Math.floor(Math.min(...xs)) - 6, Z0 = Math.floor(Math.min(...zs)) - 6, NX = Math.ceil((Math.max(...xs) + 6 - X0) / CELL) + 1, NZ = Math.ceil((Math.max(...zs) + 6 - Z0) / CELL) + 1;
export const H = new Float64Array(NX * NZ), FREE = new Uint8Array(NX * NZ);
for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const p = [X0 + i * CELL, Z0 + j * CELL], f = fixed(p), k = j * NX + i; if (f == null) { FREE[k] = 1; H[k] = natural(p); } else H[k] = f; }
for (let it = 0; it < 2500; it++) { let m = 0; for (let c = 0; c < 2; c++) for (let j = 1; j < NZ - 1; j++) for (let i = 1 + ((j + c) & 1); i < NX - 1; i += 2) { const k = j * NX + i; if (!FREE[k]) continue; const d = (H[k - 1] + H[k + 1] + H[k - NX] + H[k + NX]) / 4 - H[k]; H[k] += d * 1.93; if (Math.abs(d) > m) m = Math.abs(d); } if (m < 1e-4) break; }
export const GROUND = H.slice(); for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const k = j * NX + i; if (FREE[k] && inside([X0 + i * CELL, Z0 + j * CELL], ring)) GROUND[k] -= 0.12; }
export const field = ([x, z]) => { const u = (x - X0) / CELL, v = (z - Z0) / CELL, c = Math.max(0, Math.min(NX - 2, Math.floor(u))), r = Math.max(0, Math.min(NZ - 2, Math.floor(v))), p = u - c, q = v - r, i = r * NX + c; return (H[i] * (1 - p) + H[i + 1] * p) * (1 - q) + (H[i + NX] * (1 - p) + H[i + NX + 1] * p) * q; };
export const gy = (p) => (inside(p, ring) ? fixed(p) ?? field(p) : natural(p));
