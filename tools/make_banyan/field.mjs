// 반얀트리 땅 높이(BASE 기준): 평지·길은 정한 높이, 그 사이 비탈은 곧은 경사로 매끈하게 잇는다(라플라스 방정식)
import { O, BASE, PADS, APP, JCD, JCH, Path, RAMP, RING, L, K } from "./layout.mjs";
import { makeGround } from "../make_oksu/ground.mjs"; import { TERRAIN_SHAPES } from "../../map_data.js";
export const inside = ([x, z], q) => { let c = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) { const a = q[i], b = q[j]; if (a[1] > z !== b[1] > z && x < ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]) + a[0]) c = !c; } return c; };
export const ringDist = (p, q, closed = true) => { let m = 1e9; for (let i = 0; i < q.length - (closed ? 0 : 1); i++) { const a = q[i], b = q[(i + 1) % q.length], dx = b[0] - a[0], dz = b[1] - a[1], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / (dx * dx + dz * dz || 1))); m = Math.min(m, Math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dz * t)); } return m; };
const nat0 = await makeGround(TERRAIN_SHAPES.filter((s) => !/^반얀트리/.test(s.name || "")), [-3700, 200, -2600, 1500]);
export const natural = ([x, z]) => nat0(x + O[0], z + O[1]) - BASE;
{ const c = RING.map(([x, y]) => L(x, y)), n = c.length, out = []; for (let i = 0; i < n; i++) { const a = c[(i + n - 1) % n], b = c[i], d = c[(i + 1) % n], e = c[(i + 2) % n]; for (let k = 0; k < 6; k++) { const t = k / 6, f = (j) => 0.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t ** 3); out.push([f(0), f(1)]); } } RING.smooth = out; }
export const ring = RING.smooth;
// 장충단로: 둘레 안쪽 구간. 양 끝은 원래 지형 높이로 이어진다
const jl = JCD.slice(8).map(([x, z]) => [x - O[0], z - O[1]]);
export const roadPath = new Path(jl, jl.map((p, i) => (JCH[i + 8] != null && i + 8 < 15 ? JCH[i + 8] - BASE : natural(p))));
const ends = (() => { let a = null, b = null; for (let s = 0; s <= roadPath.len; s += 1) if (inside(roadPath.P(s), ring)) { a ??= s; b = s; } return [a, b]; })(); export const ROAD = { a: ends[0], b: ends[1], w: 15.5 };
export const roadY = (s) => { const y = roadPath.y(s), k = Math.max(0, 1 - Math.min(s - ROAD.a, ROAD.b - s) / 30); return k > 0 ? y + (natural(roadPath.P(s)) - y) * k * k * (3 - 2 * k) : y; };
export const WL = -7.6, WR = 12.9; // 진입로 띠(왼쪽·오른쪽 끝)
const ss = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
// 호텔 마당이 가까운 곳은 비탈이 너무 서지 않게 담을 그만큼 높인다(길을 따라 매끈하게 고른 값)
const YARD = PADS.find((p) => p.name === "호텔 마당").ring, WT = (() => { const a = []; for (let s = 0; s <= 230; s += 2) { const p = APP.P(s, WR); a.push(Math.max(3.4, Math.min(-APP.y(s) - 0.2, -APP.y(s) - ringDist(p, YARD) * 0.55))); } let b = a; for (let k = 0; k < 40; k++) b = b.map((v, i) => (b[Math.max(0, i - 1)] + v * 2 + b[Math.min(b.length - 1, i + 1)]) / 4); return b; })();
export const wallH = (s) => { const u = Math.max(0, Math.min(WT.length - 1.001, s / 2)), i = Math.floor(u); return (WT[i] + (WT[i + 1] - WT[i]) * (u - i)) * ss(6, 46, s) * (1 - ss(165, 222, s)); }; // 길 오른쪽 돌담 높이(양 끝에서 스르르 낮아진다)
const rampRing = RAMP.map(([x, y]) => L(x, y)), A0 = L(1215.5, 680), A1 = L(1260, 674);
export const rampY = (p) => { const dx = A1[0] - A0[0], dz = A1[1] - A0[1], t = Math.max(0, Math.min(1, ((p[0] - A0[0]) * dx + (p[1] - A0[1]) * dz) / (dx * dx + dz * dz))); return -6.95 + (-10 + 6.95) * t; };
export const rampPoly = rampRing;
export const appHit = (p) => { const [, s0] = APP.near(p); let b = [1e9, 0]; for (let s = Math.max(0, s0 - 2.5); s <= Math.min(APP.len, s0 + 2.5); s += 0.25) { const q = APP.P(s), d = Math.hypot(q[0] - p[0], q[1] - p[1]); if (d < b[0]) b = [d, s]; } const s = b[1], q = APP.P(s), d = APP.dir(s), u = (p[0] - q[0]) * -d[1] + (p[1] - q[1]) * d[0], v = (p[0] - q[0]) * d[0] + (p[1] - q[1]) * d[1]; return { s, u, on: Math.abs(v) < 0.6 }; };
export const roadHit = (p) => { const [, s0] = roadPath.near(p); let b = [1e9, 0]; for (let s = Math.max(0, s0 - 2.5); s <= Math.min(roadPath.len, s0 + 2.5); s += 0.5) { const q = roadPath.P(s), d = Math.hypot(q[0] - p[0], q[1] - p[1]); if (d < b[0]) b = [d, s]; } return { s: b[1], d: b[0] }; };
export const PADQ = [...PADS].reverse(); // 앞의 것이 먼저
// 교차로 가운데 → 진입로 시작(게임 도로가 깔리는 짧은 구간)
const J0 = roadPath.P(roadPath.near(APP.P(0))[1]), JD = (() => { const a = APP.P(1), l = Math.hypot(a[0] - J0[0], a[1] - J0[1]); return [(a[0] - J0[0]) / l, (a[1] - J0[1]) / l, l]; })(), jq = (u, v) => [J0[0] + JD[0] * u - JD[1] * v, J0[1] + JD[1] * u + JD[0] * v];
export const stub = [jq(0, -7), jq(JD[2] + 0.5, -7), jq(JD[2] + 0.5, 7), jq(0, 7)];
export const stubY = (p) => { const t = Math.max(0, Math.min(1, ((p[0] - J0[0]) * JD[0] + (p[1] - J0[1]) * JD[1] - ROAD.w) / Math.max(1, JD[2] - ROAD.w))); return roadY(roadPath.near(APP.P(0))[1]) * (1 - t) + APP.y(0) * t; };
// 정해진 높이(없으면 null). app = 진입로 돌담 바로 뒤의 높이까지
export function fixed(p) {
  const a = appHit(p); if (a.on && a.u >= WL && a.u <= WR) return APP.y(a.s);
  if (inside(p, stub)) return stubY(p);
  if (inside(p, rampPoly)) return rampY(p);
  for (const q of PADQ) if (inside(p, q.ring)) return q.y;
  const r = roadHit(p); if (r.d <= ROAD.w) return roadY(r.s);
  if (a.on && a.u > WR && a.u < WR + 2.2) return APP.y(a.s) + wallH(a.s);
  return inside(p, ring) ? null : natural(p);
}
// ── 격자 풀이 ──
const xs = ring.map((q) => q[0]), zs = ring.map((q) => q[1]); export const CELL = 2, X0 = Math.floor(Math.min(...xs)) - 6, Z0 = Math.floor(Math.min(...zs)) - 6, NX = Math.ceil((Math.max(...xs) + 6 - X0) / CELL) + 1, NZ = Math.ceil((Math.max(...zs) + 6 - Z0) / CELL) + 1;
export const H = new Float64Array(NX * NZ), FREE = new Uint8Array(NX * NZ);
for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const p = [X0 + i * CELL, Z0 + j * CELL], f = fixed(p), k = j * NX + i; if (f == null) { FREE[k] = 1; H[k] = natural(p); } else H[k] = f; }
for (let it = 0; it < 2500; it++) { let m = 0; for (let c = 0; c < 2; c++) for (let j = 1; j < NZ - 1; j++) for (let i = 1 + ((j + c) & 1); i < NX - 1; i += 2) { const k = j * NX + i; if (!FREE[k]) continue; const d = (H[k - 1] + H[k + 1] + H[k - NX] + H[k + NX]) / 4 - H[k]; H[k] += d * 1.93; if (Math.abs(d) > m) m = Math.abs(d); } if (m < 1e-4) break; }
// 게임 땅은 모델 잔디보다 조금 낮게, 돌담 뒤는 담을 뚫고 나오지 않게 길 높이에서부터 서서히 올린다
export const GROUND = H.slice(); for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const k = j * NX + i, p = [X0 + i * CELL, Z0 + j * CELL]; if (!inside(p, ring)) continue; if (FREE[k]) GROUND[k] -= 0.12; const a = appHit(p); if (a.on && a.u > WR - 1.5 && a.u < WR + 14 && wallH(a.s) > 0.1 && !PADQ.some((q) => q.name !== "호텔 마당" && inside(p, q.ring))) GROUND[k] = Math.min(GROUND[k], APP.y(a.s) + Math.max(0, a.u - WR - 2.5) * 0.9); }
export const field = ([x, z]) => { const u = (x - X0) / CELL, v = (z - Z0) / CELL, c = Math.max(0, Math.min(NX - 2, Math.floor(u))), r = Math.max(0, Math.min(NZ - 2, Math.floor(v))), p = u - c, q = v - r, i = r * NX + c; return (H[i] * (1 - p) + H[i + 1] * p) * (1 - q) + (H[i + NX] * (1 - p) + H[i + NX + 1] * p) * q; };
// 땅 높이(모델 자리 기준) — 나무·기둥 심을 때 쓴다
export const gy = (p) => (inside(p, ring) ? fixed(p) ?? field(p) : natural(p));
void K;
