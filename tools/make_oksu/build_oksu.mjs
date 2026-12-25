// 옥수역 통합 모델 만들기 → models/place_옥수역_3호선.glb(3호선 역사·사거리·동호대교 교각·육교·동네 길)
//                          → models/place_옥수역_경의중앙선.glb(경의중앙선 승강장·환승통로·공영주차장·차고지·둔치)
//                          → models/place_옥수역_출구.glb(출구 기둥 표지 — 지하철 타기 자리)
// 쓰는 법: npm i --no-save @gltf-transform/core@4 @gltf-transform/extensions@4 sharp && node tools/make_oksu/build_oksu.mjs
import { Document, NodeIO } from "@gltf-transform/core";
import { EXTTextureWebP } from "@gltf-transform/extensions";
import path from "path"; import { fileURLToPath } from "url";
import { O, PIT, DECK, RAIL3, RAILJ, ROAD_OFF, C3, J, D, GN, GS, K, SK, S3, SJ, Path, groundN, groundY, distTo, onJ, PITS, RAMP } from "./layout.mjs";
import { Model } from "./prim.mjs"; import { textures } from "./tex.mjs";
const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../models/");
const T = await textures(), SG = T.sign.cells, mats = {};
for (const k in T) mats[k] = { tex: k, t: T[k].t, rough: 0.9 };
Object.assign(mats.glass, { rough: 0.35, metal: 0.1, two: true }); mats.white.two = mats.cream.two = mats.dome3.two = true; mats.dome3.rough = 0.45; mats.blueT.rough = 0.3;
Object.assign(mats, { paint: { rough: 0.75 }, metal: { rough: 0.45, metal: 0.5 }, ceil: { rough: 1, emis: [0.3, 0.29, 0.26] }, lamp: { rough: 1, emis: [1, 0.96, 0.86] }, clear: { rough: 0.15, alpha: 0.35, two: true } });
const NAT = {"x0":-1100,"z0":1700,"d":20,"nx":11,"nz":21,"h":[[-1.35,-2.13,-3.35,-4.56,-6.37,-8.48,-10.65,-12.58,-13.37,-14.07,-14.77],[-2.48,-3.69,-4.91,-6.12,-7.97,-10.13,-12.29,-14.23,-14.93,-15.63,-16.32],[-5.37,-6.58,-7.79,-9.3,-11.36,-13.52,-15.68,-16.63,-17.33,-18.03,-18.4],[-8.59,-9.81,-11.32,-13.14,-15.2,-17.36,-18.34,-19.25,-19.95,-20.32,-20.32],[-11.82,-13.34,-15.16,-16.98,-19.03,-20,-20.96,-21.86,-22.24,-22.24,-22.24],[-15.09,-16.91,-18.73,-20.55,-21.72,-22.67,-23.62,-24.08,-24.08,-24.08,-24.08],[-18.03,-19.85,-21.67,-23.32,-24.49,-25.44,-25.87,-25.72,-25.72,-25.72,-25.47],[-20.98,-22.8,-24.45,-26.09,-27.26,-27.68,-27.51,-27.37,-27.37,-27.12,-26.86],[-23.93,-25.57,-27.22,-28.86,-29.5,-29.33,-29.16,-29.01,-28.77,-28.5,-28.24],[-26.77,-28.41,-30.06,-31.34,-31.49,-31.31,-31.14,-30.21,-29.95,-29.69,-29.43],[-29.62,-31.27,-32.55,-33.42,-33.57,-33.39,-32.32,-31.34,-31.07,-30.81,-30.55],[-32.48,-33.76,-34.63,-35.5,-35.65,-34.57,-33.44,-32.46,-32.2,-31.94,-31.68],[-34.82,-35.69,-36.55,-37.42,-36.87,-35.74,-34.62,-33.66,-33.4,-33.13,-32.87],[-36.3,-37.17,-38.03,-38.73,-38.17,-37.05,-35.96,-35.05,-34.79,-34.53,-34.27],[-37.78,-38.65,-39.35,-40.04,-39.48,-38.39,-37.35,-36.44,-36.18,-35.92,-35.66],[-39.26,-39.96,-40.65,-41.34,-40.82,-39.79,-38.75,-37.84,-37.58,-37.31,-37.05],[-39.84,-40.54,-41.23,-42,-41.55,-40.51,-39.48,-39.36,-39.09,-38.83,-38.57],[-40.19,-40.88,-41.65,-42.52,-42.07,-41.03,-40.96,-40.92,-40.65,-40.39,-40.13],[-40.54,-41.31,-42.17,-43.04,-42.59,-42.52,-42.52,-42.47,-42.21,-41.95,-41.69],[-40.94,-41.81,-42.67,-43.54,-43.81,-43.81,-43.81,-43.85,-43.59,-43.32,-43.06],[-41.38,-42.24,-43.11,-43.97,-44.24,-44.24,-44.39,-44.63,-44.37,-44.11,-43.77]]}; // 역 북쪽 원래 지형 높이(20m 격자)
const HALL = 10.2, P3 = 21.2, W3 = 13.5, V = (p, s, u, y) => { const q = p.P(s, u); return [q[0] - O[0], y, q[1] - O[1]]; };
let seed = 5; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const range = (a, b, d) => { const n = Math.max(1, Math.round((b - a) / d)); return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n); };

// ── 부품 ──
function wallT(M, m, p, s, u0, u1, y0, y1, face, col) { // 길을 가로지르는 벽. face 1 = 앞쪽(+s)을 본다
  const a = V(p, s, u0, y0), b = V(p, s, u1, y0), c = V(p, s, u1, y1), d = V(p, s, u0, y1), t = M.mats[m].t || [1, 1];
  const uv = m === "facade" ? [[u0 / 22, y0 / 21.2], [u1 / 22, y0 / 21.2], [u1 / 22, y1 / 21.2], [u0 / 22, y1 / 21.2]] : [[u0 / t[0], y0 / t[1]], [u1 / t[0], y0 / t[1]], [u1 / t[0], y1 / t[1]], [u0 / t[0], y1 / t[1]]];
  face > 0 ? M.quad(m, b, a, d, c, [uv[1], uv[0], uv[3], uv[2]], col) : M.quad(m, a, b, c, d, uv, col);
}
function floorH(M, p, s0, s1, u0, u1, y, th, holes, mt, mb, side = "conc") { // 구멍 뚫린 바닥
  const cut = [...new Set([s0, s1, ...holes.flatMap((h) => [h[0], h[1]]).filter((v) => v > s0 && v < s1)])].sort((a, b) => a - b);
  for (let i = 0; i < cut.length - 1; i++) {
    const a = cut[i], b = cut[i + 1], m = (a + b) / 2, hs = holes.filter((h) => m > h[0] && m < h[1] && h[3] > u0 && h[2] < u1).sort((x, z) => x[2] - z[2]);
    let u = u0; const parts = [];
    for (const h of hs) { if (h[2] > u) parts.push([u, h[2]]); u = Math.max(u, h[3]); }
    if (u < u1) parts.push([u, u1]);
    for (const [c, d] of parts) { M.top(mt, p, a, b, c, d, y); M.sweep(mb, p, a, b, [[c, y - th], [d, y - th]], { closed: false }); M.sweep(side, p, a, b, [[d, y - th], [d, y]], { closed: false }); M.sweep(side, p, a, b, [[c, y], [c, y - th]], { closed: false }); }
  }
  for (const h of holes) { const c = Math.max(u0, h[2]), d = Math.min(u1, h[3]); if (d > c) { wallT(M, side, p, h[0], c, d, y - th, y, 1); wallT(M, side, p, h[1], c, d, y - th, y, -1); } }
}
function stair(M, p, s0, y0, s1, y1, u0, u1, { rail = true, col, esc = false, under = true, rmat = "metal", rcol = "#c9cdd0" } = {}) {
  const n = Math.ceil(Math.abs(y1 - y0) / 0.335), ds = (s1 - s0) / n, dy = (y1 - y0) / n, f = Math.sign(s1 - s0), m = esc ? "metal" : "stair", c = esc ? "#6c7276" : col;
  if (!esc && Math.abs(ds) < 0.56) console.warn("디딤판이 좁다(걷기 충돌이 막는다)", ds.toFixed(2)); // 걷기 충돌은 챌면 양옆 0.5m 바닥을 본다
  for (let i = 0; i < n; i++) {
    const a = s0 + ds * i, b = a + ds, y = y0 + dy * i, w = u1 - u0;
    wallT(M, m, p, a, u0, u1, y, y + dy, -f, c);
    const q = [V(p, a, u0, y + dy), V(p, a, u1, y + dy), V(p, b, u1, y + dy), V(p, b, u0, y + dy)], uv = [[0, 1], [w, 1], [w, 0], [0, 0]];
    f > 0 ? M.quad(m, ...q, uv, c) : M.quad(m, q[1], q[0], q[3], q[2], uv, c);
  }
  const th = 0.9, side = (u, k) => { const a = V(p, s0, u, y0 - (under ? 0 : th)), b = V(p, s1, u, y1 - th), e = V(p, s1, u, y1 + 0.1), g = V(p, s0, u, y0 + 0.35); k * f > 0 ? M.quad("paint", a, b, e, g, null, col || "#8f8d88") : M.quad("paint", b, a, g, e, null, col || "#8f8d88"); };
  side(u1, 1); side(u0, -1);
  const a = V(p, s0, u0, y0), b = V(p, s0, u1, y0), e = V(p, s1, u1, y1 - th), g = V(p, s1, u0, y1 - th); f > 0 ? M.quad("paint", b, a, g, e, null, col || "#7d7b76") : M.quad("paint", a, b, e, g, null, col || "#7d7b76");
  if (rail) for (const u of [u0 + 0.1, u1 - 0.1]) {
    M.bar(rmat, V(p, s0, u, y0 + 1.6), V(p, s1, u, y1 + 1.6), 0.16, 0.16, esc ? "#26282a" : rcol);
    if (esc) M.quad("clear", V(p, s0, u, y0 + 0.3), V(p, s1, u, y1 + 0.3), V(p, s1, u, y1 + 1.5), V(p, s0, u, y0 + 1.5), null, "#bfe0da");
    else for (let i = 0; i <= 5; i++) { const t = i / 5, s = s0 + (s1 - s0) * t, y = y0 + (y1 - y0) * t; M.bar(rmat, V(p, s, u, y), V(p, s, u, y + 1.6), 0.1, 0.1, rcol); }
  }
}
function fence(M, p, s0, s1, u, y, h, col, { m = "metal", d = 3.2, bars = 3, yf } = {}) {
  const S = range(s0, s1, d), Y = (s) => (yf ? yf(s) : y);
  S.forEach((s, i) => { M.bar(m, V(p, s, u, Y(s)), V(p, s, u, Y(s) + h), 0.14, 0.14, col); if (i) for (let k = 1; k <= bars; k++) { const q = (h * k) / bars - 0.05; M.bar(m, V(p, S[i - 1], u, Y(S[i - 1]) + q), V(p, s, u, Y(s) + q), 0.08, 0.08, col); } });
}
const CARS = ["#e9e9e7", "#e9e9e7", "#1d1e21", "#2a2d33", "#8b9096", "#8b9096", "#c9ccd0", "#22355a", "#7d2027", "#e2c23a"];
function car(M, [x, z], f, y, col = CARS[(R() * CARS.length) | 0], van = false) { // 길이 6.6 · 폭 2.7
  const L = van ? 7 : 6.6, w = 2.7, r = [-f[1], f[0]], q = (a, b, h) => [x - O[0] + f[0] * a + r[0] * b, y + h, z - O[1] + f[1] * a + r[1] * b], C = [x - O[0], y + 1, z - O[1]];
  M.box("paint", [x, z], f, L, w, y + 0.45, y + 1.35, { col, faces: "nsewt" });
  const lo = van ? [-3.4, 2.4] : [-2.9, 1.9], hi = van ? [-3.2, 1.3] : [-1.9, 0.7], H = van ? 2.9 : 2.25;
  const b = [q(lo[0], -1.25, 1.35), q(lo[1], -1.25, 1.35), q(lo[1], 1.25, 1.35), q(lo[0], 1.25, 1.35)], t = [q(hi[0], -1.05, H), q(hi[1], -1.05, H), q(hi[1], 1.05, H), q(hi[0], 1.05, H)];
  for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; M.out("metal", [b[i], b[j], t[j], t[i]], C, "#20262b"); } M.out("paint", t, C, col);
  for (const a of [-2.05, 2.05]) for (const s of [-1.3, 1.3]) { const n = 8; for (let i = 0; i < n; i++) { const A = (i / n) * 6.283, B = ((i + 1) / n) * 6.283, u = s * 1.06, g = (g) => q(a + Math.cos(g) * 0.52, u, 0.52 + Math.sin(g) * 0.52); M.out("paint", [g(A), g(B), q(a, u, 0.52), q(a, u, 0.52)], q(a, 0, 0.52), "#17181a"); } }
  for (const s of [-0.95, 0.95]) { M.out("paint", [q(L / 2 + 0.02, s - 0.3, 0.85), q(L / 2 + 0.02, s + 0.3, 0.85), q(L / 2 + 0.02, s + 0.3, 1.12), q(L / 2 + 0.02, s - 0.3, 1.12)], C, "#fdf6dc"); M.out("paint", [q(-L / 2 - 0.02, s - 0.3, 0.9), q(-L / 2 - 0.02, s + 0.3, 0.9), q(-L / 2 - 0.02, s + 0.3, 1.2), q(-L / 2 - 0.02, s - 0.3, 1.2)], C, "#b3202a"); }
}
function bus(M, p, f, y, L = 15) {
  M.box("paint", p, f, L, 3.6, y + 0.6, y + 2.1, { col: "#58b530", faces: "nsew" }); M.box("metal", p, f, L - 0.06, 3.56, y + 2.1, y + 3.7, { col: "#1f2a30", faces: "nsew" }); M.box("paint", p, f, L, 3.6, y + 3.7, y + 4.5, { col: "#58b530" }); M.box("paint", p, f, L * 0.4, 2.4, y + 4.5, y + 5, { col: "#e6e8e6" });
  const r = [-f[1], f[0]]; for (const a of [-0.32, 0.32]) for (const s of [-1, 1]) M.box("paint", [p[0] + f[0] * L * a + r[0] * 1.75 * s, p[1] + f[1] * L * a + r[1] * 1.75 * s], f, 1.4, 0.2, y + 0.05, y + 1.4, { col: "#17181a" });
  for (const a of [-0.36, -0.18, 0, 0.18, 0.36]) for (const s of [-1, 1]) M.box("paint", [p[0] + f[0] * L * a + r[0] * 1.79 * s, p[1] + f[1] * L * a + r[1] * 1.79 * s], f, 0.25, 0.06, y + 2.1, y + 3.7, { col: "#3d7f22" });
}
function bike(M, [x, z], f, y, col) {
  const q = (a, h) => [x - O[0] + f[0] * a, y + h, z - O[1] + f[1] * a];
  for (const a of [-0.8, 0.8]) for (let i = 0; i < 8; i++) { const A = (i / 8) * 6.283, B = ((i + 1) / 8) * 6.283; M.bar("paint", q(a + Math.cos(A) * 0.48, 0.5 + Math.sin(A) * 0.48), q(a + Math.cos(B) * 0.48, 0.5 + Math.sin(B) * 0.48), 0.07, 0.07, "#1b1c1e"); }
  for (const [a, b] of [[[-0.8, 0.5], [-0.2, 1.15]], [[-0.2, 1.15], [0.6, 1.2]], [[0.8, 0.5], [0.55, 1.45]], [[-0.1, 0.5], [0.6, 1.2]], [[-0.8, 0.5], [-0.1, 0.5]], [[-0.1, 0.5], [-0.3, 1.4]]]) M.bar("paint", q(...a), q(...b), 0.09, 0.09, col);
}
function line(M, p, s0, s1, u0, u1, y, col = "#eceae4", yf) { M.top("paint", p, s0, s1, u0, u1, y, { col, yf }); }
function arch(a, b, y0, h, n, k = 1) { return Array.from({ length: n + 1 }, (_, i) => { const t = (Math.PI * i) / n; return [(a + b) / 2 + ((a - b) / 2) * Math.cos(t), y0 + h * Math.sin(t) ** k]; }); }
function shell(M, m, p, s0, s1, prof, th, o = {}) { // 얇은 지붕: 바깥(prof, 오른쪽→왼쪽) + 안쪽
  let L = 0; const c = [0]; for (let i = 1; i < prof.length; i++) c.push((L += Math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))); const t1 = (M.mats[m].t || [1, 1])[1];
  M.sweep(m, p, s0, s1, prof, { closed: false, step: 5, tv: (i) => c[i] / t1, ...o }); void th; // 재질이 양면이라 한 겹이면 된다
}
const tag = (M, k, p, s, u, y0, h, w, along = false, off = 0.06) => { const d = p.dir(s); M.sign("sign", p.P(s, u), along ? d : [-d[1], d[0]], w, y0, y0 + h, SG[k], { off }); };

// ════ 1. 3호선 역사 + 사거리 + 동호대교 아래 ════
const A = new Model(mats);
{
  const p = C3, { n, s, a, b } = S3, gy = (q, r) => groundN(r[1]);
  const CR = p.sAt(...[-876, 2360]); // 환승통로가 시작되는 자리
  const cw = [CR - 3.6, CR + 3.6];
  const face = (sg, s0, s1, y0, y1, yf) => A.sweep("facade", p, s0, s1, sg > 0 ? [[W3, y0], [W3, y1]] : [[-W3, y1], [-W3, y0]], { closed: false, tv: (i, q) => q[1] / 21.2, yf });
  // 외벽
  for (const g of [1, -1]) { face(g, n, a, 0, P3); face(g, a, b, HALL - 0.6, P3); }
  face(1, b, s, 0, P3); face(-1, b, cw[0], 0, P3); face(-1, cw[1], s, 0, P3); A.sweep("facade", p, cw[0], cw[1], [[-12.4, HALL - 0.6], [-12.4, 0]], { closed: false, tv: (i, q) => q[1] / 21.2 }); // 문 밑 벽은 안쪽으로 — 위아래 벽이 한 줄에 서면 걷기 충돌이 문을 막는다 face(-1, cw[0], cw[1], 15.6, P3);
  // 대합실 안벽·천장등
  const inn = (g, s0, s1) => A.sweep("tile", p, s0, s1, g > 0 ? [[W3 - 0.3, 17.6], [W3 - 0.3, HALL]] : [[-W3 + 0.3, HALL], [-W3 + 0.3, 17.6]], { closed: false });
  inn(1, n, s); inn(-1, n, cw[0]); inn(-1, cw[1], s);
  for (const u of [-8, 0, 8]) A.sweep("lamp", p, n + 4, s - 4, [[u - 0.35, 17.45], [u + 0.35, 17.45]], { closed: false, step: 12 });
  // 대합실: 밝은 천장·기둥·개찰구·승차권 판매기·매점
  A.sweep("ceil", p, n + 0.4, s - 0.4, [[-W3 + 0.3, 17.55], [W3 - 0.3, 17.55]], { closed: false, step: 12 });
  for (const q of range(n + 20, s - 14, 19)) for (const u of [-5, 5]) if (Math.abs(q - a) > 11 && Math.abs(q - b) > 11) A.cyl("tile", p.P(q, u), HALL, 17.55, 0.8, 0.8, { n: 12 });
  for (const q of [a - 40, b + 14]) { for (let i = 0; i <= 6; i++) { const u = -9.6 + i * 3.2; A.box("metal", p.P(q, u), p.dir(q), 3.4, 0.55, HALL, HALL + 1.7, { col: "#c4c9cc" }); for (const g of [-0.42, 0.42]) A.box("paint", p.P(q, u + g), p.dir(q), 1, 0.3, HALL + 0.5, HALL + 1.4, { col: "#ef7c1c" }); } }
  for (let i = 0; i < 5; i++) { const q = SK - 8 + i * 3.4; A.box("paint", p.P(q, 12.4), p.dir(q), 2.6, 1.3, HALL, HALL + 3.4, { col: "#e8e9ea" }); A.box("metal", p.P(q, 11.7), p.dir(q), 1.8, 0.1, HALL + 1.5, HALL + 2.8, { col: "#1f4f7a" }); }
  A.box("shop", p.P(SK, -11.5), p.dir(SK), 16, 3.4, HALL, HALL + 3.8, { mt: "conc" }); tag(A, "head", p, SK, -9.7, HALL + 4, 1.5, 14);
  // 양 끝 벽
  wallT(A, "facade", p, n, -W3, W3, 0, 17.6, -1); wallT(A, "facade", p, s, -W3, W3, 0, 17.6, 1); wallT(A, "tile", p, n + 0.3, -W3, W3, HALL, 17.6, 1); wallT(A, "tile", p, s - 0.3, -W3, W3, HALL, 17.6, -1);
  // 사거리를 보는 벽 + 계단 구멍
  const sh = [[-7.2, -3], [3, 7.2]];
  for (const [q, f] of [[a, 1], [b, -1]]) {
    for (const [c, d] of [[-W3, -7.2], [-3, 3], [7.2, W3]]) wallT(A, "facade", p, q, c, d, 0, HALL - 0.6, f);
    for (const [c, d] of sh) { const e = q - f * 10, lo = Math.min(q, e), hi = Math.max(q, e); A.sweep("tile", p, lo, hi, [[c, 0], [c, HALL]], { closed: false }); A.sweep("tile", p, lo, hi, [[d, HALL], [d, 0]], { closed: false }); }
    // 아래 → 대합실: 한쪽은 계단, 한쪽은 에스컬레이터
    stair(A, p, q + f * 12, 0.1, q - f * 9, HALL, 3.2, 7, { rcol: "#cfd3d6" });
    stair(A, p, q + f * 12, 0.1, q - f * 9, HALL, -7, -5.2, { esc: true }); stair(A, p, q + f * 12, 0.1, q - f * 9, HALL, -5, -3.2, { esc: true });
    tag(A, f > 0 ? "exitA" : "exitB", p, q + f * 0.1, 10.2, 7.4, 1.2, 6, true); tag(A, f > 0 ? "exitA" : "exitB", p, q - f * 14, 0, 14.6, 1.5, 8, true);
  }
  const st3 = [[a - 74, a - 93], [b + 25, b + 44]], hallHoles = [], platHoles = [];
  for (const [q, f] of [[a, 1], [b, -1]]) for (const [c, d] of sh) hallHoles.push([Math.min(q + f * 0.27, q - f * 9), Math.max(q + f * 0.27, q - f * 9), c, d]); // 디딤판 선과 구멍 테두리가 겹치면 걷기 충돌이 막는다
  for (const [x, y] of st3) for (const g of [1, -1]) { const f = Math.sign(y - x), h = [x + f * 5, y].sort((i, j) => i - j); platHoles.push([...h, g > 0 ? 8.8 : -12.4, g > 0 ? 12.4 : -8.8]); stair(A, p, x, HALL, y, P3, g > 0 ? 8.9 : -12.3, g > 0 ? 12.3 : -8.9); fence(A, p, h[0], h[1], g * 8.6, P3, 1.6, "#cfd3d6"); }
  floorH(A, p, n, s, -W3, W3, HALL, 0.6, hallHoles, "floor", "conc");
  for (const h of hallHoles) for (const u of [h[2] - 0.15, h[3] + 0.15]) fence(A, p, h[0] + 0.2, h[1] - 0.2, u, HALL, 1.6, "#cfd3d6");
  // 3호선 선로 바닥 + 승강장
  A.slab("conc", p, n, s, -5.15, 5.15, 17.6, 18.9); for (const u of [-2.8, 2.8]) { A.top("track", p, n, s, u - 2.3, u + 2.3, 19.02); for (const g of [-1.05, 1.05]) A.slab("metal", p, n, s, u + g - 0.08, u + g + 0.08, 19, RAIL3, { col: "#9a8f86" }); A.bar("paint", V(p, n, u, RAIL3 + 6.8), V(p, (n + s) / 2, u, RAIL3 + 6.8), 0.06, 0.06, "#333"); for (const [x, y] of range(n, s, 16).slice(1).map((v, i, L) => [i ? L[i - 1] : n, v])) A.bar("paint", V(p, x, u, RAIL3 + 6.8), V(p, y, u, RAIL3 + 6.8), 0.06, 0.06, "#333"); }
  floorH(A, p, n, s, 5.15, W3 - 0.1, P3, 3.6, platHoles, "floor", "conc"); floorH(A, p, n, s, -W3 + 0.1, -5.15, P3, 3.6, platHoles, "floor", "conc");
  for (const g of [1, -1]) {
    line(A, p, n, s, g > 0 ? 5.7 : -6.2, g > 0 ? 6.2 : -5.7, P3 + 0.02, "#e8c33a");
    const w = g > 0 ? [[W3, P3], [W3, 25.2]] : [[-W3, 25.2], [-W3, P3]]; A.sweep("win3", p, n, s, w, { closed: false }); A.sweep("win3", p, n, s, w.map(([u, y]) => [u - g * 0.25, y]).reverse(), { closed: false });
    const q = [[W3, 25.2], [W3 - 0.5, 26.9], [W3 - 1.9, 28.1], [10, 28.7], [8, 28.9]]; shell(A, "cream", p, n, s, g > 0 ? q : q.map(([u, y]) => [-u, y]).reverse());
    A.slab("paint", p, n, s, g > 0 ? 7.2 : -8.6, g > 0 ? 8.6 : -7.2, 27.6, 29.2, { col: "#b98a58" });
    A.sweep("lamp", p, n + 3, s - 3, [[g * 9.8 - 0.3, 28.2], [g * 9.8 + 0.3, 28.2]], { closed: false, step: 12 });
    // 사람이 밀지 못하게 막는 끝 난간·기둥
    for (const q of range(n + 6, s - 6, 15.6)) { A.bar("paint", V(p, q, g * 8, P3), V(p, q, g * 8, 27.6), 0.55, 0.55, "#b98a58"); }
    for (const q of range(n + 24, s - 24, 42)) { tag(A, "name3", p, q, g * 7.9, 25, 1.7, 6.8); A.slab("paint", p, q + 6, q + 10, g > 0 ? 12.2 : -12.9, g > 0 ? 12.9 : -12.2, P3 + 0.55, P3 + 0.7, { col: "#8a5a33" }); A.slab("metal", p, q + 6.4, q + 6.7, g > 0 ? 12.2 : -12.9, g > 0 ? 12.9 : -12.2, P3, P3 + 0.55, { col: "#777" }); A.slab("metal", p, q + 9.4, q + 9.7, g > 0 ? 12.2 : -12.9, g > 0 ? 12.9 : -12.2, P3, P3 + 0.55, { col: "#777" }); }
    for (const [q, f] of [[n, -1], [s, 1]]) { const lo = g > 0 ? 5.15 : -W3, hi = g > 0 ? W3 : -5.15; wallT(A, "conc", p, q, lo, hi, 17.6, P3, f); wallT(A, "glass", p, q, g > 0 ? 8 : -W3, g > 0 ? W3 : -8, P3, 27.6, f); fence(A, p, q - f * 0.3, q - f * 0.2, g * 6, P3, 1.8, "#cfd3d6"); }
  }
  // 가운데 큰 둥근 지붕 + 갈비뼈
  const top = arch(8.1, -8.1, 29, 6.6, 12); shell(A, "dome3", p, n, s, top);
  const rib = (q, prof, w, col = "#b9773f") => { for (let i = 1; i < prof.length; i++) A.bar("paint", V(p, q, ...prof[i - 1]), V(p, q, ...prof[i]), w, w, col); };
  range(n, s, 10.4).forEach((q) => rib(q, arch(8.2, -8.2, 29, 6.75, 8), 0.4));
  for (const q of [n - 0.2, s + 0.2]) { const o = arch(8.8, -8.8, 28.6, 7.9, 12), i2 = arch(7.6, -7.6, 28.6, 6.4, 12); rib(q, o, 0.6); rib(q, i2, 0.45); o.forEach((e, i) => { A.bar("paint", V(p, q, ...e), V(p, q, ...i2[i]), 0.25, 0.25, "#b9773f"); if (i) A.bar("paint", V(p, q, ...o[i - 1]), V(p, q, ...i2[i]), 0.22, 0.22, "#b9773f"); }); A.bar("paint", V(p, q, -9, 28.4), V(p, q, 9, 28.4), 0.6, 0.9, "#a9692f"); }
  A.bar("metal", V(p, s, 0, 36.5), V(p, s, 0, 42), 0.15, 0.15, "#cfd3d6");
  for (const g of [1, -1]) { tag(A, "head", p, SK, g * (W3 + 0.05), 10.5, 2.5, 23.3); }
  // 줄무늬 기둥(3~8번 숫자)과 보
  const T7 = 7, sb = (P0, P1, w, b0, b1, y1) => { // 보 한 토막: 밑면이 b0→b1로 변하고 줄무늬가 길이 방향으로 흐른다
    const d = [P1[0] - P0[0], P1[1] - P0[1]], l = Math.hypot(...d), r = [-d[1] / l * w / 2, d[0] / l * w / 2], q = (P, g, y) => [P[0] + r[0] * g - O[0], y, P[1] + r[1] * g - O[1]];
    for (const g of [1, -1]) A.out("stripe", [q(P0, g, b0), q(P1, g, b1), q(P1, g, y1), q(P0, g, y1)], [(P0[0] + P1[0]) / 2 - O[0], (b0 + y1) / 2, (P0[1] + P1[1]) / 2 - O[1]], null, [[0.05, 0], [0.05, 1], [0.05 + (y1 - b1) / T7, 1], [0.05 + (y1 - b0) / T7, 0]]);
    A.out("stripe", [q(P0, 1, b0), q(P0, -1, b0), q(P1, -1, b1), q(P1, 1, b1)], [(P0[0] + P1[0]) / 2 - O[0], 9, (P0[1] + P1[1]) / 2 - O[1]], null, [[0.4, 0], [0.4 + w / T7, 0], [0.4 + w / T7, 1], [0.4, 1]]);
  };
  const cs = [SK - 33, SK - 16.5, SK + 16.5, SK + 32], yT = HALL - 0.6, beam = (P0, P1, hA, hB) => { const l = Math.hypot(P1[0] - P0[0], P1[1] - P0[1]), t = Math.min(0.45, 5 / l), m = (k) => [P0[0] + (P1[0] - P0[0]) * k, P0[1] + (P1[1] - P0[1]) * k]; sb(P0, m(t), 2.6, hA ? 5.4 : 7.8, 7.8, yT); sb(m(t), m(1 - t), 2.6, 7.8, 7.8, yT); sb(m(1 - t), P1, 2.6, 7.8, hB ? 5.4 : 7.8, yT); };
  let no = 1;
  cs.forEach((q, i) => {
    for (const u of [-9.5, 9.5]) {
      const c = p.P(q, u); A.cyl("stripe", c, 0, 6.2, 2, 2, { n: 18, tv: 1, tu: 2 });
      for (const f of [p.dir(q), [-p.dir(q)[1], p.dir(q)[0]]]) A.sign("sign", c, f, 2.3, 0.7, 3.5, SG["n" + (((no - 1) % 8) + 1)], { off: 2.02 }); no++;
      if (i) beam(p.P(cs[i - 1], u), c, 1, 1);
    }
    beam(p.P(q, -9.5), p.P(q, 9.5), 1, 1); beam(p.P(q, 9.5), p.P(q, 13.3), 1, 0); beam(p.P(q, -9.5), p.P(q, -13.3), 1, 0);
  });
  // 사거리 광장 바닥·자전거
  const pl = [[a - 0.5, SK - 15.5], [SK + 15.5, b + 0.5]];
  for (const [x, y] of pl) { A.top("paveG", p, x, y, -15, 15, 0.16); line(A, p, x, y, -14.5, -14, 0.18, "#e2b13a"); }
  for (let i = 0; i < 9; i++) bike(A, p.P(a + 3 + i * 1.5, 11.6), [-p.dir(a)[1], p.dir(a)[0]], 0.16, ["#3fae5a", "#d8d8d4", "#3a66b0", "#c0392b"][i % 4]);
  for (let i = 0; i < 7; i++) bike(A, p.P(b - 3 - i * 1.5, -11.6), [-p.dir(b)[1], p.dir(b)[0]], 0.16, ["#3fae5a", "#d8d8d4", "#e0a02c"][i % 3]);
  for (const [q, u] of [[a + 14, 13.2], [a + 14, -13.2], [b - 14, 13.2], [b - 14, -13.2]]) { const c = p.P(q, u); A.cyl("paint", c, 0, 1.3, 0.35, 0.35, { n: 8, col: "#2b2b2d" }); for (const f of [p.dir(q), [-p.dir(q)[1], p.dir(q)[0]]]) A.sign("sign", c, f, 1.5, 1.3, 8.8, SG.tower, { off: 0.76 }); A.box("paint", c, p.dir(q), 1.48, 1.48, 1.3, 8.8, { col: "#3a3a3c" }); }
  // 역사 아래 두 옆길: 차로 + 주차 칸 + 보도
  const street = (s0, s1, g, cars) => {
    const U = (x, y) => (g > 0 ? [x, y] : [-y, -x]), y = 0.1;
    A.top("asphalt", p, s0, s1, ...U(W3, 36), y, { yf: gy }); A.slab("pave", p, s0, s1, ...U(36, 43), -0.2, 0.36, { yf: gy });
    line(A, p, s0, s1, ...U(15.2, 15.5), y + 0.03, "#e2b13a", gy); line(A, p, s0, s1, ...U(35.2, 35.5), y + 0.03, "#e2b13a", gy); line(A, p, s0, s1, ...U(21.4, 21.6), y + 0.03, "#eceae4", gy);
    if (!cars) return;
    for (let q = s0 + 6; q < s1 - 8; q += 4) { line(A, p, q, q + 0.16, ...U(21.5, 28.4), y + 0.03, "#eceae4", gy); if (R() < 0.62 && !piers.some((v) => Math.abs(v - q - 2) < 4.3)) { const c = p.P(q + 2, g * 25), d = p.dir(q + 2); car(A, c, R() < 0.5 ? [-d[1], d[0]] : [d[1], -d[0]], y + groundN(c[1]), undefined, R() < 0.2); } }
  };
  // 동호대교 교각 자리(사거리·두무개길·강변북로·경의중앙선 선로는 피한다)
  const piers = []; const sN = p.sz(1905), sS = p.sz(2590);
  for (let q = SK - 19; q > sN; q -= 38) piers.push(q); for (let q = SK + 19; q < sS; q += 38) piers.push(q);
  piers.forEach((q, i) => { if (Math.abs(q - (a - 12)) < 6) piers[i] = a - 18.5; }); // 육교 한가운데에 서지 않게 비켜 세운다
  for (const q of piers) for (const g of [1, -1]) {
    const c = p.P(q, g * ROAD_OFF), [js, ju] = onJ(c), under = js > PITS[0] && js < PITS[1];
    if (distTo(D, c) < 17.5 || distTo(GN, c) < 14 || distTo(GS, c) < 14 || (under && Math.abs(ju) < 13.5) || distTo(K, c) < 13) continue;
    const z = c[1], y0 = z < 2060 ? natural(c) - 1 : groundY(c), f = p.dir(q), r = [-f[1], f[0]], yT = DECK - 2.68, v = (l, u, y) => [c[0] - O[0] + f[0] * l + r[0] * u, y, c[1] - O[1] + f[1] * l + r[1] * u];
    if (yT - y0 < 6) continue;
    A.cyl("conc", c, y0 - 0.5, yT - 2.6, 2.1, 2.1, { n: 18, tu: 1.5 }); if (z > 2060 && y0 > -1) A.cyl("hazard", c, y0, y0 + 4.4, 2.16, 2.16, { n: 18, tu: 3 });
    const lo = 2.6, hi = 8.6, C = [c[0] - O[0], yT - 1.4, c[1] - O[1]], q8 = [[-lo, yT - 3], [lo, yT - 3], [hi, yT - 1.2], [hi, yT], [-hi, yT], [-hi, yT - 1.2]];
    for (let i = 0; i < 6; i++) { const [u0, h0] = q8[i], [u1, h1] = q8[(i + 1) % 6]; A.out("conc", [v(-1.9, u0, h0), v(-1.9, u1, h1), v(1.9, u1, h1), v(1.9, u0, h0)], C); }
    for (const l of [-1.9, 1.9]) { A.out("conc", [0, 1, 2, 5].map((i) => v(l, ...q8[i])), C); A.out("conc", [5, 2, 3, 4].map((i) => v(l, ...q8[i])), C); for (const h of [0.2, 1.1]) A.bar("metal", v(l * 1.5, -9.2, yT - 1.4 + h), v(l * 1.5, 9.2, yT - 1.4 + h), 0.1, 0.1, "#5e5850"); for (let u = -9.2; u <= 9.3; u += 2.3) A.bar("metal", v(l * 1.5, u, yT - 1.4), v(l * 1.5, u, yT - 0.3), 0.1, 0.1, "#5e5850"); }
    if (z > 2060) { for (const l of [-0.45, 0.45]) A.bar("metal", v(l, -g * 2.5, y0 + 2.5), v(l, -g * 2.5, yT - 2.6), 0.1, 0.1, "#9a958a"); for (let h = y0 + 3; h < yT - 3; h += 0.9) A.bar("metal", v(-0.45, -g * 2.5, h), v(0.45, -g * 2.5, h), 0.07, 0.07, "#9a958a"); }
  }
  street(n, SK - 16, 1, true); street(n, SK - 16, -1, true); street(SK + 16, s - 16, 1, false);
  A.top("pave", p, SK + 16, s - 14, -31, -W3, 0.12);
  // 주황 육교(양쪽): 아래로 내려가는 계단 + 다리 위로 올라가는 계단
  for (const g of [1, -1]) {
    const q = a - 12, or = "#d9512a", U = (x, y) => (g > 0 ? [x, y] : [-y, -x]), y = 9, g0 = groundN(p.P(q, g * 38)[1]);
    A.slab("paint", p, q - 2, q + 2, ...U(W3, 40.6), y - 1.5, y, { col: or, step: 4 }); A.top("floor", p, q - 1.9, q + 1.9, ...U(W3, 40.6), y + 0.03);
    for (const u of [15.4, 37]) A.box("paint", p.P(q, g * u), p.dir(q), 1.4, 1.4, 0, y - 1.5, { col: or, faces: "nsew" });
    const c1 = V(p, q + 1.9, g * 14, y), c2 = V(p, q + 1.9, g * 40.5, y); for (const h of [0.8, 1.7]) A.bar("metal", [c1[0], c1[1] + h, c1[2]], [c2[0], c2[1] + h, c2[2]], 0.12, 0.12, "#d5d8d8"); for (let i = 0; i <= 16; i++) { const t = i / 16, X = [0, 1, 2].map((k) => c1[k] + (c2[k] - c1[k]) * t); A.bar("metal", X, [X[0], X[1] + 1.7, X[2]], 0.09, 0.09, "#d5d8d8"); }
    stair(A, p, q - 18, g0 + 0.35, q - 1.8, y, ...U(37.4, 40.4), { col: or, rmat: "paint", rcol: "#dcd9d2" }); stair(A, p, q - 1.8, y, q - 21, DECK + 0.25, ...U(35, 37.2), { col: or, under: false, rmat: "paint", rcol: "#dcd9d2" });
    // 다리 보도로 건너서는 계단참(다리 난간은 map_data.js의 railGap으로 튼다)
    A.slab("paint", p, q - 25, q - 20.9, ...U(34.6, 37.2), DECK - 0.7, DECK + 0.25, { col: or }); A.top("floor", p, q - 24.9, q - 21, ...U(34.6, 37.1), DECK + 0.27);
    for (const [l0, u0, l1, u1] of [[q - 21, 37.1, q - 24.9, 37.1], [q - 24.9, 37.1, q - 24.9, 35]]) for (const h of [0.85, 1.6]) A.bar("paint", V(p, l0, g * u0, DECK + 0.25 + h), V(p, l1, g * u1, DECK + 0.25 + h), 0.14, 0.14, "#dcd9d2");
    for (const l of [q - 21, q - 23, q - 24.9]) A.bar("paint", V(p, l, g * 37.1, DECK + 0.25), V(p, l, g * 37.1, DECK + 1.85), 0.14, 0.14, "#dcd9d2");
  }
  // 1층 가게·에어컨 실외기
  const shop = (s0, s1, g, k) => { const u = g * (W3 + 0.12); A.sweep("shop", p, s0, s1, g > 0 ? [[u, 0.5], [u, 5.1]] : [[u, 5.1], [u, 0.5]], { closed: false }); if (k) A.sign("sign", p.P((s0 + s1) / 2, g * (W3 + 0.3)), [-p.dir((s0 + s1) / 2)[1] * g, p.dir((s0 + s1) / 2)[0] * g], 9, 5.3, 7.5, SG[k], { both: false }); };
  shop(a - 36, a - 1, -1, "daiso"); shop(a - 62, a - 24, 1, null); A.sign("sign", p.P(a + 0.1, -11.4), p.dir(a), 4, 5.4, 6.5, SG.daiso, { both: false }); wallT(A, "shop", p, a + 0.1, -13.2, -9.9, 0.4, 5, 1);
  for (let i = 0; i < 26; i++) { const g = i % 2 ? 1 : -1, q = i < 18 ? n + 12 + R() * (a - n - 60) : b + 6 + R() * (s - b - 30); A.box("paint", p.P(q, g * (W3 + 0.7)), p.dir(q), 2, 1, 7.4 + ((i * 7) % 3) * 0.6 + 2.2, 9.2 + ((i * 7) % 3) * 0.6 + 2.2, { col: "#d9d8d2" }); }
  // 사거리 위 도로 표지판
  for (const [x, z, f, k] of [[-965, 2270, [-1, 0.1], "road1"], [-862, 2280, [1, -0.1], "road2"]]) { A.cyl("metal", [x, z], 0, 9.4, 0.3, 0.3, { n: 8, col: "#8c9296" }); A.sign("sign", [x + f[1] * 6, z - f[0] * 6 * (k === "road2" ? 1 : 1)], f, 10, 6.6, 9.7, SG[k], { both: false }); A.bar("metal", [x - O[0], 9.2, z - O[1]], [x + f[1] * 11 - O[0], 9.2, z - f[0] * 11 - O[1]], 0.3, 0.3, "#8c9296"); }
  // 북쪽 터널 입구
  const tp = p.sz(1826), gT = natural(p.P(tp, 0)); for (const [u0, u1, y0, y1] of [[-14, -6.5, 14, gT + 2.5], [6.5, 14, 14, gT + 2.5], [-6.5, 6.5, 29, Math.max(31, gT + 2.5)]]) A.slab("conc", p, tp - 2, tp + 1.5, u0, u1, y0, Math.max(y1, 31)); wallT(A, "paint", p, tp - 1.6, -6.5, 6.5, 14, 29, 1, "#0e0f10");
}
// 사거리 북쪽 상가(언덕 밑)와 벽산빌딩
{
  const f = [0.985, -0.17], c = [-843, 2234.5]; A.box("stoneW", c, f, 84, 13, 0, 13, { faces: "nsewt", mt: "plant" }); const r = [-f[1], f[0]], F = [c[0] + r[0] * 6.6, c[1] + r[1] * 6.6];
  for (let i = 0; i < 7; i++) { const q = [F[0] + f[0] * (i * 11.6 - 35), F[1] + f[1] * (i * 11.6 - 35)], x = i * 256 / 2048, w = 256 / 2048; for (const [y, k] of [[5.2, 0], [10.6, 3]]) A.sign("sign", q, r, 11, y, y + 1.9, [((i + k) % 7) * w, 928 / 1024, ((i + k) % 7) * w + w, 1], { both: false, off: 0.2 }); void x; }
  const q = (a, y) => [F[0] + f[0] * a + r[0] * 0.1 - O[0], y, F[1] + f[1] * a + r[1] * 0.1 - O[1]]; A.quad("shop", q(-41, 0.4), q(41, 0.4), q(41, 5), q(-41, 5)); A.quad("shop", q(-41, 7.4), q(41, 7.4), q(41, 10.4), q(-41, 10.4));
  const b = [-966, 2356], g = [0.93, 0.36]; A.box("blueT", b, g, 26, 30, 0, 52, { faces: "nsewt", mt: "conc" }); A.box("stoneW", [b[0] - g[1] * -12, b[1] - g[0] * 12], g, 27, 9, 0, 60, { faces: "nsewt", mt: "conc" });
}
function natural([x, z]) { // 원래 지형 높이(모델 y) — 게임에서 잰 값
  const G = NAT, i = Math.max(0, Math.min(G.nx - 2, (x - G.x0) / G.d)), j = Math.max(0, Math.min(G.nz - 2, (z - G.z0) / G.d)), a = i | 0, b = j | 0, u = i - a, v = j - b, h = (p, q) => G.h[q][p];
  return (h(a, b) * (1 - u) + h(a + 1, b) * u) * (1 - v) + (h(a, b + 1) * (1 - u) + h(a + 1, b + 1) * u) * v + 47;
}

// ════ 2. 경의중앙선 + 환승통로 + 주차장 + 차고지 + 둔치 ════
const B = new Model(mats);
{
  const p = J, n = SJ.n, s = SJ.s, PH = 2.3, so = p.sAt(-755, 2432), cc = [so - 50, so + 8], TR = [-8.4, -2.8, 2.8, 8.4];
  // 고가 바닥·기둥
  B.slab("conc", p, n, s, -19, 19, -1.3, 0); B.top("track", p, n, s, -10.7, 10.7, 0.34);
  for (const u of TR) { for (const g of [-1.05, 1.05]) B.slab("metal", p, n, s, u + g - 0.08, u + g + 0.08, 0.34, RAILJ, { col: "#9a8f86" }); const S = range(n, s, 14); S.forEach((q, i) => i && B.bar("paint", V(p, S[i - 1], u, RAILJ + 6.8), V(p, q, u, RAILJ + 6.8), 0.06, 0.06, "#333")); }
  for (const q of range(n + 6, s - 6, 15)) { for (const u of [-15.5, -5.2, 5.2, 15.5]) B.cyl("conc", p.P(q, u), PIT - 0.5, -2.5, 1, 1, { n: 12 }); const a = p.P(q, 0); B.box("conc", a, p.dir(q), 2.2, 37, -2.6, -1.3); }
  // 고가 밑 바닥: 콘크리트 포장(위성사진 속 하얀 지붕이 땅에 비치지 않게 덮는다)
  B.top("gravel", p, n - 10, s + 8, -30, 18, PIT + 0.07, { step: 8 });
  // 승강장(양 바깥쪽)
  for (const g of [1, -1]) {
    const U = (x, y) => (g > 0 ? [x, y] : [-y, -x]), out = (x) => g * x, w = (y0, y1, u) => (g > 0 ? [[u, y0], [u, y1]] : [[-u, y1], [-u, y0]]);
    B.slab("conc", p, n + 4, s - 4, ...U(10.75, 18.2), 0, PH - 0.02); B.top("floor", p, n + 4, s - 4, ...U(10.75, 18.2), PH); line(B, p, n + 4, s - 4, ...U(11.3, 11.8), PH + 0.02, "#e8c33a");
    const gap = g > 0 ? [so - 4.4, so + 4.4] : null, wall = (x, y, y0, y1) => { for (const [a, b, u] of gap && x < gap[0] && y > gap[1] ? [[x, gap[0], 18.2], [gap[0], gap[1], 16.9], [gap[1], y, 18.2]] : [[x, y, 18.2]]) { B.sweep("winJ", p, a, b, w(y0, y1, u), { closed: false }); B.sweep("winJ", p, a, b, w(y0, y1, u - 0.25).reverse(), { closed: false }); } }; // 환승통로 문 밑 벽은 안쪽으로
    wall(n + 4, s - 4, PH, 5.4); wall(cc[0], cc[1], 5.4, 9.2);
    // 바깥 점검통로 트러스
    B.slab("metal", p, n + 4, s - 4, ...U(18.3, 19.7), 0.2, 0.4, { col: "#5c7a83" }); B.sweep("metal", p, n + 4, s - 4, w(2, 2.15, 19.7), { closed: false, col: "#b8c4c6" }); { const S = range(n + 4, s - 4, 4); S.forEach((q, i) => { B.bar("metal", V(p, q, out(19.7), 0.3), V(p, q, out(19.7), 2.1), 0.1, 0.1, "#b8c4c6"); if (i) B.bar("metal", V(p, S[i - 1], out(19.7), i % 2 ? 0.3 : 2.1), V(p, q, out(19.7), i % 2 ? 2.1 : 0.3), 0.08, 0.08, "#b8c4c6"); }); }
    // 둥근 지붕
    const N = 9, prof = Array.from({ length: N + 1 }, (_, i) => { const t = (Math.PI / 2) * (i / N); return [18.2 - 16.2 * (1 - Math.cos(t)), 5.4 + 5.2 * Math.sin(t)]; }), pr = g > 0 ? prof : prof.map(([u, y]) => [-u, y]).reverse();
    for (const [x, y] of [[n + 4, cc[0]], [cc[1], s - 4]]) { shell(B, "white", p, x, y, pr.slice(g > 0 ? 3 : 0, g > 0 ? N + 1 : N - 2)); shell(B, "glass", p, x, y, pr.slice(g > 0 ? 0 : N - 3, g > 0 ? 4 : N + 1)); for (const q of range(x, y, 12)) for (let i = 1; i <= N; i++) B.bar("paint", V(p, q, ...pr[i - 1]), V(p, q, ...pr[i]), 0.35, 0.35, "#2f6f5e"); }
    for (const q of [n + 4, s - 4]) for (let i = 1; i <= N; i++) B.quad("glass", V(p, q, out(12), Math.min(8.8, 5.4)), V(p, q, ...pr[i - 1]), V(p, q, ...pr[i]), V(p, q, out(12), 5.4));
    for (const q of range(n + 12, s - 12, 15)) { B.bar("paint", V(p, q, out(14.3), PH), V(p, q, out(14.3), q > cc[0] && q < cc[1] ? 9.2 : 9.9), 0.5, 0.5, "#2f6f5e"); }
    B.sweep("lamp", p, n + 8, s - 8, [[out(14.3) - 0.3, 7.9], [out(14.3) + 0.3, 7.9]], { closed: false, step: 12 });
    for (const q of range(n + 30, s - 24, 44)) { tag(B, "nameJ", p, q, out(14.3), 5.6, 1.7, 6.8, true); tag(B, "nameJ", p, q + 14, out(17.8), 3.2, 1.6, 6.4); B.slab("paint", p, q + 4, q + 8, ...U(16.6, 17.4), PH + 0.55, PH + 0.7, { col: "#8a5a33" }); for (const e of [4.3, 7.4]) B.slab("metal", p, q + e, q + e + 0.3, ...U(16.6, 17.4), PH, PH + 0.55, { col: "#777" }); }
    for (const [q, f] of [[n + 4, -1], [s - 4, 1]]) { wallT(B, "conc", p, q, ...U(10.75, 18.2), -0.1, PH, f); wallT(B, "glass", p, q, ...U(13, 18.2), PH, 5.4, f); }
    // 위층 맞이방으로 가는 계단
    stair(B, p, so - 24, PH, so - 38, HALL, ...U(12.6, 15.8));
  }
  // 위층 맞이방(선로 위) + 둥근 지붕
  const holes = [1, -1].map((g) => [so - 38, so - 28, g > 0 ? 12.5 : -15.9, g > 0 ? 15.9 : -12.5]);
  floorH(B, p, cc[0], cc[1], -18.4, 18.4, HALL, 1, holes, "floor", "conc"); for (const h of holes) for (const u of [h[2] - 0.2, h[3] + 0.2]) fence(B, p, h[0] + 0.3, h[1], u, HALL, 1.6, "#cfd3d6");
  const door = [so - 3.6, so + 3.6];
  for (const [g, x, y] of [[-1, cc[0], cc[1]], [1, cc[0], door[0]], [1, door[1], cc[1]]]) { const w = g > 0 ? [[18.4, HALL], [18.4, 13.8]] : [[-18.4, 13.8], [-18.4, HALL]]; B.sweep("winJ", p, x, y, w, { closed: false }); B.sweep("winJ", p, x, y, [...w].reverse().map(([u, h]) => [u - g * 0.25, h]), { closed: false }); }
  const da = arch(18.4, -18.4, 13.8, 5.6, 14, 0.8); shell(B, "glass", p, cc[0], cc[1], da); for (const q of range(cc[0], cc[1], 9.6)) for (let i = 1; i < da.length; i++) B.bar("paint", V(p, q, ...da[i - 1]), V(p, q, ...da[i]), 0.35, 0.35, "#2f6f5e");
  for (const [q, f] of [[cc[0], -1], [cc[1], 1]]) { wallT(B, "winJ", p, q, -18.4, 18.4, HALL, 13.8, f); wallT(B, "winJ", p, q - f * 0.2, -18.4, 18.4, HALL, 13.8, -f); for (let i = 1; i < da.length; i++) B.quad("glass", V(p, q, da[i - 1][0], 13.8), V(p, q, ...da[i - 1]), V(p, q, ...da[i]), V(p, q, da[i][0], 13.8)); }
  for (const q of [so - 22]) for (let i = 0; i <= 6; i++) { const u = -9.6 + i * 3.2; B.box("metal", p.P(q, u), p.dir(q), 3.4, 0.55, HALL, HALL + 1.7, { col: "#c4c9cc" }); for (const g of [-0.42, 0.42]) B.box("paint", p.P(q, u + g), p.dir(q), 1, 0.3, HALL + 0.5, HALL + 1.4, { col: "#77c4a3" }); }
  B.sweep("lamp", p, cc[0] + 3, cc[1] - 3, [[-0.5, 18.6], [0.5, 18.6]], { closed: false, step: 10 }); tag(B, "to3", p, so - 12, 6, 14.4, 1.7, 9, true); tag(B, "name3", p, so - 20, -10, 14.4, 1.5, 6, true);
  // 환승통로(굽은 고가 통로)
  const cs = C3.sAt(-876, 2360), c0 = C3.P(cs, -13.2), c1 = C3.P(cs, -21), Q = new Path([c0, c1, [-850, 2346.8], [-841, 2347.2], [-831, 2353], [-818, 2364.5], [-800, 2381], [-782, 2398], J.P(so, 26), J.P(so, 18.2)]), L = Q.len;
  B.slab("paint", Q, 1.6, L - 1.6, -3.1, 3.1, 7.9, HALL - 0.45, { col: "#7a3b2c", step: 4 }); B.slab("conc", Q, 1.6, L - 1.6, -4, 4, HALL - 0.45, HALL - 0.3, { step: 4 }); B.top("floor", Q, 0, L, -3.9, 3.9, HALL, { step: 4 });
  for (const g of [1, -1]) { const w = g > 0 ? [[3.9, HALL], [3.9, 13]] : [[-3.9, 13], [-3.9, HALL]]; B.sweep("winJ", Q, 0.3, L, w, { closed: false, step: 4 }); B.sweep("winJ", Q, 0.3, L, [...w].reverse().map(([u, h]) => [u - g * 0.2, h]), { closed: false, step: 4 }); B.sweep("metal", Q, 14, L - 4, g > 0 ? [[4.8, HALL - 0.3], [4.8, HALL + 1.2]] : [[-4.8, HALL + 1.2], [-4.8, HALL - 0.3]], { closed: false, step: 4, col: "#8fa9a6" }); }
  const ca = arch(3.9, -3.9, 13, 2.9, 10); shell(B, "white", Q, 0.3, L * 0.5, ca, 0, { step: 4 }); shell(B, "glass", Q, L * 0.5, L, ca, 0, { step: 4 }); for (const q of range(1, L, 6)) for (let i = 1; i < ca.length; i++) B.bar("paint", V(Q, q, ...ca[i - 1]), V(Q, q, ...ca[i]), 0.22, 0.22, "#2f6f5e");
  for (let i = 0; i < 5; i++) { const q = 26 + i * 6; B.slab("solar", Q, q, q + 4.6, -2.4, 2.4, 16.3, 16.6); } B.sweep("lamp", Q, 2, L - 2, [[-0.25, 15.4], [0.25, 15.4]], { closed: false, step: 8 }); tag(B, "toJ", Q, 9, 0, 13.2, 1.1, 6.6, true); tag(B, "to3", Q, L - 12, 0, 13.2, 1.1, 6.6, true);
  for (const q of range(18, L - 6, 13)) { const c = Q.P(q, 0); if (distTo(D, c) < 18 || Math.abs(C3.P(C3.sAt(...c), 0)[0] - c[0]) < 1) continue; B.cyl("conc", c, groundY(c) - 0.5, 7.9, 1.4, 1.4, { n: 14 }); B.box("conc", c, Q.dir(q), 3, 7, 6.6, 7.9); }
  // 통로 옆 계단실(차고지로 내려가는 콘크리트 계단)
  { const c = J.P(so - 14, 25.5), f = J.dir(so); B.box("conc", c, f, 9, 9, 9.2, HALL); B.box("winJ", c, f, 9, 9, HALL, 14, { faces: "nsew" }); for (const [a, b] of [[-3.6, -3.6], [3.6, -3.6], [-3.6, 3.6], [3.6, 3.6]]) B.cyl("conc", [c[0] + f[0] * a - f[1] * b, c[1] + f[1] * a + f[0] * b], groundY(c) - 0.5, 9.2, 0.7, 0.7, { n: 10 }); const E = new Path([[c[0] - f[0] * 4.5, c[1] - f[1] * 4.5], [c[0] + f[0] * 4.5, c[1] + f[1] * 4.5]]), ae = arch(4.5, -4.5, 14, 3, 8); shell(B, "glass", E, 0, E.len, ae); for (const e of [0, E.len]) for (let i = 1; i < ae.length; i++) B.quad("glass", V(E, e, ae[i - 1][0], 14), V(E, e, ...ae[i - 1]), V(E, e, ...ae[i]), V(E, e, ae[i][0], 14)); }
  // 차고지(마을·시내버스)와 전기차 충전소
  const y0 = J.sAt(-690, 2380), y1 = J.sAt(-800, 2470) - 4; B.top("asphalt", p, y0, y1, 29.2, 58, 0.1); fence(B, p, SJ.n + 10, y1, 28.9, 0, 2, "#3f9a45", { d: 4 });
  for (let i = 0; i < 4; i++) bus(B, p.P(y0 + 16 + i * 18, 34), p.dir(y0 + 16 + i * 18), 0.1, i === 2 ? 10.5 : 15); for (let q = y0 + 4; q < y1 - 24; q += 4) { line(B, p, q, q + 0.16, 48.5, 55, 0.13); if (R() < 0.7) { const d = p.dir(q); car(B, p.P(q + 2, 51.8), [-d[1], d[0]], 0.1); } }
  { const c = p.P(y1 - 14, 48); B.box("paint", c, p.dir(y1), 9, 4, 0.1, 6, { col: "#17233f" }); B.sign("sign", c, p.dir(y1), 2.4, 1, 5.6, SG.ev, { off: 4.6 }); }
}
{ // 옥수유수지 공영주차장
  const q = (x, z, y = 0.12) => [x - O[0], y, z - O[1]], uv = (P) => P.map(([x, , z]) => [x / 9, -z / 9]), flat = (m, P, y, col) => { const v = P.map(([x, z]) => q(x, z, y)); B.quad(m, v[3], v[2], v[1], v[0], uv([v[3], v[2], v[1], v[0]]), col); };
  flat("asphalt", [[-884, 2280], [-744, 2272], [-744, 2298], [-866, 2316]], 0.1);
  flat("plant", [[-846, 2275.6], [-744, 2270.6], [-744, 2273.4], [-846, 2279]], 0.9); for (const [a, b] of [[[-846, 2275.6], [-744, 2270.6]], [[-846, 2279], [-744, 2273.4]]]) B.bar("paint", q(...a, 0.45), q(...b, 0.45), 0.4, 1, "#3b4048");
  const row = (a, b, n, dir, col) => { const d = [(b[0] - a[0]) / n, (b[1] - a[1]) / n], l = Math.hypot(...d), t = [-d[1] / l, d[0] / l]; for (let i = 0; i <= n; i++) { const c = [a[0] + d[0] * i, a[1] + d[1] * i]; B.bar("paint", q(c[0] - t[0] * 3.6, c[1] - t[1] * 3.6, 0.08), q(c[0] + t[0] * 3.6, c[1] + t[1] * 3.6, 0.08), 0.16, 0.1, "#eceae4"); if (i === n) break; const m = [c[0] + d[0] / 2, c[1] + d[1] / 2]; if (col && i < col) flat("paint", [[-1.6, -3.4], [1.6, -3.4], [1.6, 3.4], [-1.6, 3.4]].map(([x, z]) => [m[0] + d[0] / l * x + t[0] * z, m[1] + d[1] / l * x + t[1] * z]), 0.13, "#3b86c9"); else if (R() < 0.82) car(B, m, R() < 0.5 ? t : [-t[0], -t[1]], 0.1, undefined, R() < 0.15); } void dir; };
  row([-862, 2284.5], [-826, 2282], 9, 1, 2); row([-800, 2279.6], [-748, 2277], 13, 1); row([-868, 2306], [-836, 2301], 8, 1); row([-800, 2295.4], [-748, 2291.6], 13, 1);
  const g = [-880, 2284]; B.sign("sign", [-851, 2277.4], [0.05, -1], 2.4, 0.6, 15, SG.park, { off: 0.8 }); B.box("paint", [-851, 2277.4], [0.05, -1], 1.5, 2.3, 0, 15, { col: "#25282f" }); B.sign("sign", [-818, 2274.4], [-0.05, -1], 18, 1.4, 4, SG.banner1); B.sign("sign", [-780, 2272.6], [-0.05, -1], 18, 1.4, 4, SG.banner2);
  for (const z of [2284, 2294]) { B.box("paint", [g[0] + 2, z], [1, 0], 1.6, 1.2, 0, 2.2, { col: "#eda51f" }); B.bar("paint", q(g[0] + 2, z + 0.4, 1.7), q(g[0] + 3.4, z + 7.8, 1.7), 0.16, 0.3, "#f3f3f0"); } B.box("paint", [-868, 2293], [0.98, 0.15], 6, 3.4, 0, 4.4, { col: "#27418f" });
  // 옥수빗물펌프장(초록 옥상·탑·태양광)과 유수지
  const f = [0.85, -0.527], c = [-818, 2322], r = [-f[1], f[0]], at = (a, b) => [c[0] + f[0] * a + r[0] * b, c[1] + f[1] * a + r[1] * b];
  B.box("stoneW", at(2, 0), f, 26, 15, 0, 8.6, { faces: "nsewt", mt: "paint" }); B.box("paint", at(2, 0), f, 25, 14, 8.6, 8.7, { col: "#3f9a5c", faces: "t" }); B.box("paint", at(-15, 0), f, 9, 15.4, 0, 9, { col: "#b5683f" }); B.box("paint", at(-15, 0), f, 9.4, 15.8, 9, 9.5, { col: "#8a6f58" }); B.box("stoneW", at(20, 0), f, 13, 17, 0, 14.5, { faces: "nsew" }); B.box("paint", at(20, 0), f, 15, 19, 14.5, 15.1, { col: "#8a6f58" });
  for (const b of [-7.6, 7.6]) for (let i = 0; i < 4; i++) B.box("metal", at(-6 + i * 5.4, b), f, 4, 0.2, 5, 6.8, { col: "#5a7f93" });
  { const v = (a, b, y) => { const e = at(a, b); return [e[0] - O[0], y, e[1] - O[1]]; }; B.quad("solar", v(13.5, 8, 16.2), v(26.5, 8, 16.2), v(26.5, -7, 21.5), v(13.5, -7, 21.5)); B.quad("paint", v(26.5, 8, 16.1), v(13.5, 8, 16.1), v(13.5, -7, 21.4), v(26.5, -7, 21.4), null, "#7c8288"); for (const a of [14, 26]) { B.bar("metal", v(a, -6.6, 15), v(a, -6.6, 21.2), 0.25, 0.25, "#cfd3d6"); B.bar("metal", v(a, 7.6, 15), v(a, 7.6, 16.3), 0.25, 0.25, "#cfd3d6"); } }
  flat("metal", [[-864, 2321], [-812, 2299], [-809, 2305], [-858, 2329]], 0.14, "#16211f"); for (const [a, b] of [[[-864, 2321], [-812, 2299]], [[-809, 2305], [-858, 2329]]]) { const E = new Path([a, b]); fence(B, E, 0, E.len, 0, 0, 2.2, "#4a4f55", { d: 4 }); }
}
{ // 한강 둔치 자전거길
  const Y = PIT + 0.12, main = new Path([[-566, 2378], [-620, 2422], [-680, 2470], [-740, 2517], [-786, 2560], [-815, 2598], [-838, 2632], [-868, 2690], [-920, 2765]]); B.top("bikeway", main, 0, main.len, -5, 5, Y, { yf: undefined });
  const w = [J.P(RAMP[0] - 16, 34)]; for (let q = RAMP[0]; q <= RAMP[1] + 12; q += 12) w.push(J.P(q, 23.5)); w.push(J.P(RAMP[1] + 34, 16), J.P(RAMP[1] + 44, 0), J.P(RAMP[1] + 48, -16), J.P(RAMP[1] + 58, -38)); const br = new Path(w);
  B.top("bikeway", br, 0, br.len, -4.4, 4.4, 0.14, { step: 4, yf: (s, r) => { const [q] = onJ(r); return q < RAMP[0] ? 0 : q > RAMP[1] ? PIT : (PIT * (q - RAMP[0])) / (RAMP[1] - RAMP[0]); } });
  const f = main.dir(150); B.cyl("metal", main.P(150, 7), PIT, PIT + 6, 0.25, 0.25, { n: 8, col: "#777" }); B.sign("sign", main.P(150, 7), f, 6, PIT + 3.8, PIT + 5.8, SG.bike, { off: 0.3 });
  for (let i = 0; i < 6; i++) bike(B, main.P(60 + i * 38, (i % 2 ? 1 : -1) * 3), main.dir(60 + i * 38).map((v) => (i % 2 ? v : -v)), Y, ["#d9512a", "#2f6fb5", "#e0a02c"][i % 3]);
  for (let i = 0; i < 5; i++) { const q = 40 + i * 52, c = main.P(q, 7.4), d = main.dir(q); B.box("paint", c, d, 4, 0.8, PIT + 0.6, PIT + 0.8, { col: "#9a6a3c" }); for (const a of [-1.5, 1.5]) B.box("metal", [c[0] + d[0] * a, c[1] + d[1] * a], d, 0.25, 0.7, PIT, PIT + 0.6, { col: "#666" }); }
}
// ════ 3. 출구 기둥 표지 ════
const E3 = new Model(mats); { const c = O; E3.cyl("paint", c, 0, 1.3, 0.4, 0.4, { n: 10, col: "#2b2b2d" }); for (const f of [[1, 0], [0, 1]]) E3.sign("sign", c, f, 1.6, 1.3, 9.3, SG.tower, { off: 0.81 }); E3.box("paint", c, [1, 0], 1.58, 1.58, 1.3, 9.3, { col: "#3a3a3c" }); }

async function save(M, file) {
  const doc = new Document(), buf = doc.createBuffer(), scene = doc.createScene(file), node = doc.createNode(file.replace(/\.glb$/, "")); scene.addChild(node); doc.createExtension(EXTTextureWebP).setRequired(true); const mesh = doc.createMesh("oksu"), tx = {}; let tri = 0; node.setMesh(mesh);
  for (const [k, g] of Object.entries(M.g)) {
    const m = M.mats[k], mt = doc.createMaterial(k).setRoughnessFactor(m.rough ?? 0.9).setMetallicFactor(m.metal ?? 0).setDoubleSided(!!m.two);
    if (m.tex) { tx[k] ||= doc.createTexture(k).setImage(T[m.tex].data).setMimeType("image/webp"); mt.setBaseColorTexture(tx[k]); }
    if (m.emis) mt.setEmissiveFactor(m.emis); if (m.alpha) mt.setAlphaMode("BLEND").setBaseColorFactor([1, 1, 1, m.alpha]);
    const acc = (a, t) => doc.createAccessor().setType(t).setArray(new Float32Array(a)).setBuffer(buf), pr = doc.createPrimitive().setMaterial(mt).setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint32Array(g.i)).setBuffer(buf)).setAttribute("POSITION", acc(g.p, "VEC3")).setAttribute("NORMAL", acc(g.n, "VEC3"));
    if (m.tex) pr.setAttribute("TEXCOORD_0", acc(g.u, "VEC2")); else pr.setAttribute("COLOR_0", acc(g.c, "VEC3")); mesh.addPrimitive(pr); tri += g.i.length / 3;
  }
  await new NodeIO().registerExtensions([EXTTextureWebP]).write(OUT + file, doc); console.log(file, "삼각형", tri);
}
await save(A, "place_옥수역_3호선.glb"); await save(B, "place_옥수역_경의중앙선.glb"); await save(E3, "place_옥수역_출구.glb");
