// 옥수역 모델(tools/make_oksu/build_oksu.mjs)에서 쓰던 부품 — 길 가로 벽·구멍 뚫린 바닥·계단·난간·차·버스
import { O } from "./layout.mjs";
export const V = (p, s, u, y) => { const q = p.P(s, u); return [q[0] - O[0], y, q[1] - O[1]]; };
let seed = 5; export const RND = () => (seed = (seed * 16807) % 2147483647) / 2147483647; const R = RND;
export const range = (a, b, d) => { const n = Math.max(1, Math.round((b - a) / d)); return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n); };
export function wallT(M, m, p, s, u0, u1, y0, y1, face, col) { // 길을 가로지르는 벽. face 1 = 앞쪽(+s)을 본다
  const a = V(p, s, u0, y0), b = V(p, s, u1, y0), c = V(p, s, u1, y1), d = V(p, s, u0, y1), t = M.mats[m].t || [1, 1];
  const uv = [[u0 / t[0], (y0 - 15) / t[1]], [u1 / t[0], (y0 - 15) / t[1]], [u1 / t[0], (y1 - 15) / t[1]], [u0 / t[0], (y1 - 15) / t[1]]];
  face > 0 ? M.quad(m, b, a, d, c, [uv[1], uv[0], uv[3], uv[2]], col) : M.quad(m, a, b, c, d, uv, col);
}
export function floorH(M, p, s0, s1, u0, u1, y, th, holes, mt, mb, side = "conc") { // 구멍 뚫린 바닥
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
export function stair(M, p, s0, y0, s1, y1, u0, u1, { rail = true, col, esc = false, under = true, rmat = "metal", rcol = "#c9cdd0" } = {}) {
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
export function fence(M, p, s0, s1, u, y, h, col, { m = "metal", d = 3.2, bars = 3, yf } = {}) {
  const S = range(s0, s1, d), Y = (s) => (yf ? yf(s) : y);
  S.forEach((s, i) => { M.bar(m, V(p, s, u, Y(s)), V(p, s, u, Y(s) + h), 0.14, 0.14, col); if (i) for (let k = 1; k <= bars; k++) { const q = (h * k) / bars - 0.05; M.bar(m, V(p, S[i - 1], u, Y(S[i - 1]) + q), V(p, s, u, Y(s) + q), 0.08, 0.08, col); } });
}
export const CARS = ["#e9e9e7", "#e9e9e7", "#1d1e21", "#2a2d33", "#8b9096", "#8b9096", "#c9ccd0", "#22355a", "#7d2027", "#e2c23a"];
export function car(M, [x, z], f, y, col = CARS[(R() * CARS.length) | 0], van = false) { // 길이 6.6 · 폭 2.7
  const L = van ? 7 : 6.6, w = 2.7, r = [-f[1], f[0]], q = (a, b, h) => [x - O[0] + f[0] * a + r[0] * b, y + h, z - O[1] + f[1] * a + r[1] * b], C = [x - O[0], y + 1, z - O[1]];
  M.box("paint", [x, z], f, L, w, y + 0.45, y + 1.35, { col, faces: "nsewt" });
  const lo = van ? [-3.4, 2.4] : [-2.9, 1.9], hi = van ? [-3.2, 1.3] : [-1.9, 0.7], H = van ? 2.9 : 2.25;
  const b = [q(lo[0], -1.25, 1.35), q(lo[1], -1.25, 1.35), q(lo[1], 1.25, 1.35), q(lo[0], 1.25, 1.35)], t = [q(hi[0], -1.05, H), q(hi[1], -1.05, H), q(hi[1], 1.05, H), q(hi[0], 1.05, H)];
  for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; M.out("metal", [b[i], b[j], t[j], t[i]], C, "#20262b"); } M.out("paint", t, C, col);
  for (const a of [-2.05, 2.05]) for (const s of [-1.3, 1.3]) { const n = 8; for (let i = 0; i < n; i++) { const A = (i / n) * 6.283, B = ((i + 1) / n) * 6.283, u = s * 1.06, g = (g) => q(a + Math.cos(g) * 0.52, u, 0.52 + Math.sin(g) * 0.52); M.out("paint", [g(A), g(B), q(a, u, 0.52), q(a, u, 0.52)], q(a, 0, 0.52), "#17181a"); } }
  for (const s of [-0.95, 0.95]) { M.out("paint", [q(L / 2 + 0.02, s - 0.3, 0.85), q(L / 2 + 0.02, s + 0.3, 0.85), q(L / 2 + 0.02, s + 0.3, 1.12), q(L / 2 + 0.02, s - 0.3, 1.12)], C, "#fdf6dc"); M.out("paint", [q(-L / 2 - 0.02, s - 0.3, 0.9), q(-L / 2 - 0.02, s + 0.3, 0.9), q(-L / 2 - 0.02, s + 0.3, 1.2), q(-L / 2 - 0.02, s - 0.3, 1.2)], C, "#b3202a"); }
}
export function bus(M, p, f, y, L = 15) {
  M.box("paint", p, f, L, 3.6, y + 0.6, y + 2.1, { col: "#58b530", faces: "nsew" }); M.box("metal", p, f, L - 0.06, 3.56, y + 2.1, y + 3.7, { col: "#1f2a30", faces: "nsew" }); M.box("paint", p, f, L, 3.6, y + 3.7, y + 4.5, { col: "#58b530" }); M.box("paint", p, f, L * 0.4, 2.4, y + 4.5, y + 5, { col: "#e6e8e6" });
  const r = [-f[1], f[0]]; for (const a of [-0.32, 0.32]) for (const s of [-1, 1]) M.box("paint", [p[0] + f[0] * L * a + r[0] * 1.75 * s, p[1] + f[1] * L * a + r[1] * 1.75 * s], f, 1.4, 0.2, y + 0.05, y + 1.4, { col: "#17181a" });
  for (const a of [-0.36, -0.18, 0, 0.18, 0.36]) for (const s of [-1, 1]) M.box("paint", [p[0] + f[0] * L * a + r[0] * 1.79 * s, p[1] + f[1] * L * a + r[1] * 1.79 * s], f, 0.25, 0.06, y + 2.1, y + 3.7, { col: "#3d7f22" });
}
export function bike(M, [x, z], f, y, col) {
  const q = (a, h) => [x - O[0] + f[0] * a, y + h, z - O[1] + f[1] * a];
  for (const a of [-0.8, 0.8]) for (let i = 0; i < 8; i++) { const A = (i / 8) * 6.283, B = ((i + 1) / 8) * 6.283; M.bar("paint", q(a + Math.cos(A) * 0.48, 0.5 + Math.sin(A) * 0.48), q(a + Math.cos(B) * 0.48, 0.5 + Math.sin(B) * 0.48), 0.07, 0.07, "#1b1c1e"); }
  for (const [a, b] of [[[-0.8, 0.5], [-0.2, 1.15]], [[-0.2, 1.15], [0.6, 1.2]], [[0.8, 0.5], [0.55, 1.45]], [[-0.1, 0.5], [0.6, 1.2]], [[-0.8, 0.5], [-0.1, 0.5]], [[-0.1, 0.5], [-0.3, 1.4]]]) M.bar("paint", q(...a), q(...b), 0.09, 0.09, col);
}
export function line(M, p, s0, s1, u0, u1, y, col = "#eceae4", yf) { M.top("paint", p, s0, s1, u0, u1, y, { col, yf }); }
export function arch(a, b, y0, h, n, k = 1) { return Array.from({ length: n + 1 }, (_, i) => { const t = (Math.PI * i) / n; return [(a + b) / 2 + ((a - b) / 2) * Math.cos(t), y0 + h * Math.sin(t) ** k]; }); }
export function shell(M, m, p, s0, s1, prof, th, o = {}) { // 얇은 지붕: 바깥(prof, 오른쪽→왼쪽) + 안쪽
  let L = 0; const c = [0]; for (let i = 1; i < prof.length; i++) c.push((L += Math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))); const t1 = (M.mats[m].t || [1, 1])[1];
  M.sweep(m, p, s0, s1, prof, { closed: false, step: 5, tv: (i) => c[i] / t1, ...o }); void th; // 재질이 양면이라 한 겹이면 된다
}
