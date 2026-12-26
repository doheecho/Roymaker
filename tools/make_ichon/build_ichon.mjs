// 이촌역(경의중앙선) 모델 만들기 → models/place_이촌역.glb(승강장·지붕·지하 통로·출구 계단), place_이촌역_출구.glb(지하철 타기 자리), place_이촌건널목_초소.glb
// 쓰는 법: tools/make_oksu/build_oksu.mjs와 같은 패키지를 깔고 node tools/make_ichon/build_ichon.mjs → 이어서 apply_map.mjs
import { MeshoptEncoder } from "meshoptimizer"; import { meshopt } from "@gltf-transform/functions"; import { EXTMeshoptCompression, KHRMeshQuantization, EXTTextureWebP } from "@gltf-transform/extensions"; import { Document, NodeIO } from "@gltf-transform/core";
import path from "path"; import { fileURLToPath } from "url";
import { O, SO, D, R, at, RAIL, PF, TU, ED, S0, S1, N, S, GL, FL, CE, GN, C, ST, SU, E5, E1, E4 } from "./layout.mjs";
import { Model } from "./prim.mjs"; import { textures } from "./tex.mjs"; import { RND, range, wallT, floorH, stair, fence, bike } from "./helpers.mjs";
const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../models/"), T = await textures(), SG = T.isign.cells, mats = {};
for (const k in T) mats[k] = { tex: k, t: T[k].t, rough: 0.85 };
Object.assign(mats.isign, { glow: 0.35, rough: 0.7 }); mats.ceilH.glow = 0.35; mats.tile.glow = 0.12; mats.floor.glow = 0.08; mats.psd.two = true; for (const k of ["ornate", "lattice", "letters"]) Object.assign(mats[k], { mask: true, two: true, rough: 0.5, metal: 0.2 }); mats.letters.metal = 0;
Object.assign(mats, { paint: { rough: 0.75 }, metal: { rough: 0.45, metal: 0.5 }, lamp: { rough: 1, emis: [1, 0.98, 0.92] }, clear: { rough: 0.15, alpha: 0.32, two: true }, gglass: { rough: 0.2, alpha: 0.55, two: true }, dglass: { rough: 0.2, metal: 0.1, alpha: 0.72, two: true } });
const P = { straight: true, P: (s, u) => at(s, u), dir: () => D }, X = (s, u, y) => { const q = at(s, u); return [q[0] - O[0], y, q[1] - O[1]]; }, F = { n: D, s: [-D[0], -D[1]], e: R, w: [-R[0], -R[1]] };
function bx(M, [s0, s1, ua, ub, y0, y1], m, o = {}) { // 네모 덩어리: 면마다 재질. n = 동쪽 끝, s = 서쪽 끝, e = 남쪽 옆면, w = 북쪽 옆면
  const u0 = Math.min(ua, ub), u1 = Math.max(ua, ub); if (typeof m === "string") m = { n: m, s: m, e: m, w: m, t: o.t === undefined ? m : o.t, b: o.b };
  const Q = X((s0 + s1) / 2, (u0 + u1) / 2, (y0 + y1) / 2), f = (k, A, B, L) => { const a = m[k]; if (!a) return; const t = M.mats[a].t || [1, 1], v0 = o.v0 ?? 0, v1 = o.fit ? 1 : v0 + (y1 - y0) / t[1], h = (o.fit ? L / Math.max(1, Math.round(L / t[0])) / t[0] : 1) * t[0]; M.out(a, [X(...A, y0), X(...B, y0), X(...B, y1), X(...A, y1)], Q, o.col, [[0, v0], [L / h, v0], [L / h, v1], [0, v1]]); };
  f("w", [s0, u0], [s1, u0], s1 - s0); f("e", [s1, u1], [s0, u1], s1 - s0); f("n", [s1, u0], [s1, u1], u1 - u0); f("s", [s0, u1], [s0, u0], u1 - u0);
  for (const [k, y] of [["t", y1], ["b", y0]]) { const a = m[k]; if (!a) continue; const t = M.mats[a].t || [1, 1]; M.out(a, [X(s0, u0, y), X(s1, u0, y), X(s1, u1, y), X(s0, u1, y)], Q, o.col, [[0, 0], [(s1 - s0) / t[0], 0], [(s1 - s0) / t[0], (u1 - u0) / t[1]], [0, (u1 - u0) / t[1]]]); }
}
const bc = (M, b, col, m = "paint", faces = "nsewtb") => bx(M, b, Object.fromEntries([...faces].map((k) => [k, m])), { col });
const sg = (M, k, s, u, y, h, w, f, off = 0.12) => M.sign("isign", at(s, u), F[f], w, y, y + h, SG[k], { off, both: false });
const hs = (M, k, s, u, y, h, w, ns, top, back = "#1c2a63") => { bc(M, [s - 0.22, s + 0.22, u - w / 2, u + w / 2, y, y + h], back); const [a, b] = Array.isArray(k) ? k : [k, k]; if (ns.includes("s")) sg(M, a, s, u, y, h, w, "s", 0.3); if (ns.includes("n")) sg(M, b, s, u, y, h, w, "n", 0.3); if (top) for (const g of [-0.38, 0.38]) M.bar("metal", X(s, u + g * w, y + h), X(s, u + g * w, top), 0.12, 0.12, "#8b9094"); };
const pan = (M, m, s0, s1, u, y0, y1, col) => { const t = M.mats[m].t, L = s1 - s0; M.quad(m, X(s0, u, y0), X(s1, u, y0), X(s1, u, y1), X(s0, u, y1), t ? [[0, 0], [Math.max(1, Math.round(L / t[0])), 0], [Math.max(1, Math.round(L / t[0])), 1], [0, 1]] : null, col); }; // 선로와 나란한 얇은 판(양면)
const panU = (M, m, s, u0, u1, y0, y1, col) => { const t = M.mats[m].t, L = Math.abs(u1 - u0), n = t ? Math.max(1, Math.round(L / t[0])) : 1; M.quad(m, X(s, u0, y0), X(s, u1, y0), X(s, u1, y1), X(s, u0, y1), t ? [[0, 0], [n, 0], [n, 1], [0, 1]] : null, col); };
const gy = (s) => GN - (s < 0 ? s * 0.00244 : s * 0.0038), A = new Model(mats), WH = "#dfe3e1", DK = "#3b3f43", ST_ = "#b9b6ac", CR = "#ddd8c6";

// ════ 1. 선로 ════
A.top("gravel", P, S0, S1, -5.6, 5.6, 0.31);
for (const t of [-TU, TU]) {
  A.quad("track", X(S0, t - 2.1, 0.36), X(S0, t + 2.1, 0.36), X(S1, t + 2.1, 0.36), X(S1, t - 2.1, 0.36), [[0, 0.875], [0, 0.125], [(S1 - S0) / 3.6, 0.125], [(S1 - S0) / 3.6, 0.875]]);
  for (const g of [-1.05, 1.05]) { bc(A, [S0, S1, t + g - 0.08, t + g + 0.08, 0.33, RAIL], "#6e4a38", "paint", "ew"); bc(A, [S0, S1, t + g - 0.08, t + g + 0.08, 0.33, RAIL], "#c3c6c9", "metal", "t"); }
  for (const h of [6.8, 8.3]) A.bar("paint", X(S0, t, RAIL + h), X(S1, t, RAIL + h), 0.07, 0.07, h < 7 ? "#2b2b2d" : "#b98a3a");
}
// 전차선 받침: 갈색 격자 기둥 두 개와 가로보
for (const s of [-172, -136, -100, -52, 47, 88, 128, 176]) {
  const w = s < -165 || s > 170 ? 8 : 16.3;
  for (const u of [-w, w]) { for (const g of [-0.42, 0.42]) { panU(A, "lattice", s + g, u - 0.42, u + 0.42, 0, 14.2); pan(A, "lattice", s - 0.42, s + 0.42, u + g, 0, 14.2); } bc(A, [s - 0.7, s + 0.7, u - 0.7, u + 0.7, -2, 0.5], "#a8a49a"); }
  for (const y of [12.2, 13.6]) A.bar("metal", X(s, -w, y), X(s, w, y), 0.16, 0.16, "#8d7a55"); const n = Math.round(w / 1.4); for (let i = 0; i < n; i++) { const a = -w + (2 * w * i) / n, b = -w + (2 * w * (i + 1)) / n; A.bar("metal", X(s, a, i % 2 ? 12.2 : 13.6), X(s, b, i % 2 ? 13.6 : 12.2), 0.1, 0.1, "#8d7a55"); }
  for (const t of [-TU, TU]) { A.bar("metal", X(s, t, 12.2), X(s, t, RAIL + 8.3), 0.1, 0.1, "#55585a"); for (const y of [10.6, 11]) A.cyl("paint", at(s, t), y, y + 0.22, 0.28, 0.28, { n: 8, col: "#6b3f2a", cap: true }); A.bar("metal", X(s, t, RAIL + 8.3), X(s, t, RAIL + 6.8), 0.05, 0.05, "#55585a"); }
}

// ════ 2. 승강장 ════
for (const [E, g] of [[N, -1], [S, 1]]) {
  const o = Math.abs(E.out), U = (a) => a * g, lo = Math.min(U(ED), U(o)), hi = Math.max(U(ED), U(o)), [r0, r1] = E.roof, [g0, g1] = GL;
  const hole = ST.map((t) => [Math.min(t.t, t.b), Math.max(t.t, t.b), Math.min(U(SU[0]), U(SU[1])), Math.max(U(SU[0]), U(SU[1]))]);
  floorH(A, P, E.s0, E.s1, lo, hi, PF, PF + 0.2, hole, "platf", "conc", "conc"); wallT(A, "conc", P, E.s0, lo, hi, -0.4, PF, -1); wallT(A, "conc", P, E.s1, lo, hi, -0.4, PF, 1);
  // 바깥 옹벽과 내민 콘크리트 끝단
  bx(A, [E.s0, E.s1, U(o - 0.1), U(o + 0.12), -3.4, PF - 0.55], "conc", { t: null }); bx(A, [E.s0, E.s1, U(o - 0.1), U(o + 0.5), PF - 0.55, PF + 0.12], "conc", { b: "conc" });
  bc(A, [E.s0, E.s1, U(ED - 0.12), U(ED + 0.3), PF - 0.35, PF + 0.02], "#e9e7e0", "paint", "nsewt"); bx(A, [E.s0 + 1, E.s1 - 1, U(ED + 1.15), U(ED + 1.95), PF, PF + 0.03], { t: "dots" });
  for (const s of [E.s0, E.s1]) { const f = s < 0 ? -1 : 1; for (let i = 0; i < 9; i++) { const w = (o - ED) / 9; bc(A, [s + f * 0.02, s + f * 0.1, U(ED + i * w), U(ED + (i + 1) * w), PF - 0.55, PF + 0.02], i % 2 ? "#1f2022" : "#e8b21e", "paint", f > 0 ? "nt" : "st"); } panU(A, "ornate", s - f * 0.4, U(ED + 2.4), U(o), PF, PF + 1.9); }
  // 스크린도어 틀(문짝은 게임이 그린다): 칸 30.02 × 8, 문 자리 ±3.51·±10.53
  { const uu = U(ED + 0.45), pit = 18.94 * 1.585, half = 0.79 * 1.585, H = 2.05 * 1.585, op = []; for (let c = 0; c < 8; c++) for (const q of [-6.643, -2.214, 2.214, 6.643]) op.push((c - 3.5) * pit + q * 1.585);
    let a = -4 * pit; for (const c of [...op, 4 * pit + half]) { const b = c - half, L = X(a, uu, PF), M = X(b, uu, PF); A.quad("psd", L, M, [M[0], PF + H, M[2]], [L[0], PF + H, L[2]], [[0, 0], [1, 0], [1, 1], [0, 1]]); for (const e of [a, b]) bc(A, [e - 0.1, e + 0.1, uu - 0.16, uu + 0.16, PF, PF + H], "#8d9599", "metal", "nsew"); bc(A, [a, b, uu - 0.1, uu + 0.1, PF + 0.05, PF + 0.42], "#d9a522"); a = c + half; }
    bc(A, [-4 * pit, 4 * pit, uu - 0.22, uu + 0.22, PF + H, PF + H + 0.6], "#aab2b5", "metal"); for (let i = -3; i <= 3; i++) sg(A, g > 0 ? "nameS" : "nameN", i * pit, uu, PF + H + 0.02, 0.56, 2.1, g > 0 ? "e" : "w", 0.26);
    for (const [p, q] of [[E.s0 + 1, -4 * pit], [4 * pit, E.s1 - 1]]) fence(A, P, p, q, uu, PF, 1.7, "#cfd3d6", { d: 4 }); }
  // 바깥 난간: 꽃무늬 스테인리스 + 젖빛 판
  const uf = U(o + 0.1); for (const [a, b] of [[E.s0, E.s1]]) { for (const [p, q] of [[a, b]]) { pan(A, "ornate", p, q, uf, PF + 0.1, PF + 2); for (const y of [PF + 2.05, PF + 2.75]) A.bar("metal", X(p, uf, y), X(q, uf, y), 0.14, 0.14, "#c9c5b8"); for (const s of range(p, q, 6.5)) A.bar("metal", X(s, uf, PF), X(s, uf, PF + 2.8), 0.16, 0.16, "#c9c5b8"); } }
  for (const s of range(r0 + 4, r1 - 4, 6.5)) if (s < g0 - 4 || s > g1 + 4) bc(A, [s - 2.9, s + 2.9, U(o - 0.18), U(o - 0.1), PF + 0.35, PF + 2.6], "#b9c0bb", "paint", "ewnst");
  // ── 지붕(짙은 철골 + 초록 골판) ──
  const yo = PF + 6.7, yi = PF + 5.7, ui = ED - 0.7, uo = o + 0.75, yr = (a) => yi + ((yo - yi) * (a - ui)) / (uo - ui), roof = (a, b) => {
    const q = (s, u, d) => X(s, U(u), yr(u) + d), L = (b - a) / 9; const top = [q(a, ui, 0.55), q(b, ui, 0.55), q(b, uo, 0.55), q(a, uo, 0.55)], bot = [q(a, ui, 0.32), q(b, ui, 0.32), q(b, uo, 0.32), q(a, uo, 0.32)], c0 = X((a + b) / 2, U((ui + uo) / 2), yr((ui + uo) / 2) + 0.43);
    A.out("roofGr", top, c0, null, [[0, 0], [L, 0], [L, 1.3], [0, 1.3]]); A.out("corrG", bot, c0, null, [[0, 0], [(b - a) / 3.4, 0], [(b - a) / 3.4, 3], [0, 3]]);
    bc(A, [a, b, U(uo - 0.1), U(uo + 0.18), yo - 0.75, yo + 0.75], CR); bc(A, [a, b, U(ui - 0.12), U(ui + 0.1), yi - 0.35, yi + 0.6], "#6f8a78"); for (const s of [a, b]) A.out("paint", [q(s, ui, -0.3), q(s, uo, -0.4), q(s, uo, 0.6), q(s, ui, 0.6)], X((a + b) / 2, 0, 5), "#7f9184");
    for (const u of [7.6, 10.4, 13.2]) { const y = yr(u) + 0.12; A.bar("paint", X(a, U(u), y), X(b, U(u), y), 0.22, 0.4, DK); }
    const n = Math.max(1, Math.round((b - a) / 13)); for (let i = 0; i <= n; i++) { const s = Math.min(b - 0.5, Math.max(a + 0.5, a + ((b - a) * i) / n)); A.bar("paint", q(s, ui + 0.1, -0.12), q(s, uo - 0.1, -0.12), 0.34, 0.75, DK); bc(A, [s - 0.42, s + 0.42, U(14.1 - 0.42), U(14.1 + 0.42), PF, yr(14) - 0.3], "#8d9294"); bc(A, [s - 0.6, s + 0.6, U(13.5), U(14.7), PF, PF + 0.35], "#5f6467"); A.bar("paint", X(s, U(13.7), yr(14) - 2.2), X(s, U(11), yr(11) - 0.3), 0.3, 0.3, DK); }
    for (let s = a + 3; s < b - 3; s += 6.5) bc(A, [s - 1.6, s + 1.6, U(9), U(9.3), yr(9) - 0.55, yr(9) - 0.4], "#fff", "lamp");
  };
  roof(r0, g0); roof(g1, r1);
  // ── 유리 지붕(흰 철골) ──
  { const yw = PF + 6.9, y2 = PF + 6.3, wI = ED + 0.2, wO = o + 0.35, yy = (u) => y2 + ((yw - y2) * (u - wI)) / (wO - wI), n = 12, d = (g1 - g0) / n, G = "#a9d8c4";
    A.quad("gglass", X(g0, U(wI), yy(wI) + 0.25), X(g1, U(wI), yy(wI) + 0.25), X(g1, U(wO), yy(wO) + 0.25), X(g0, U(wO), yy(wO) + 0.25), null, G);
    for (let i = 0; i <= n; i++) { const s = g0 + d * i; A.bar("paint", X(s, U(wI), yy(wI)), X(s, U(wO), yy(wO)), 0.24, 0.5, WH); if (i % 2 === 0) { bc(A, [s - 0.4, s + 0.4, U(wO - 0.8), U(wO), PF, yw - 0.1], WH); if (i && i < n) A.bar("paint", X(s, U(wO - 0.6), yw - 2.4), X(s, U(12.2), yy(12.2) - 0.2), 0.3, 0.3, WH); } }
    for (const u of [wI, 8.4, 11, 13.6, wO]) A.bar("paint", X(g0, U(u), yy(u)), X(g1, U(u), yy(u)), 0.2, u === wI || u === wO ? 0.7 : 0.3, WH);
    // 바깥 유리 벽과 비스듬한 버팀대
    A.quad("gglass", X(g0, U(wO), PF + 2.7), X(g1, U(wO), PF + 2.7), X(g1, U(wO), yw - 0.3), X(g0, U(wO), yw - 0.3), null, "#8fcdb8"); for (const y of [PF + 2.7, PF + 4.7]) A.bar("paint", X(g0, U(wO), y), X(g1, U(wO), y), 0.2, 0.24, WH);
    for (let i = 0; i < n; i++) { const s = g0 + d * i; A.bar("paint", X(s, U(wO), PF + 2.7), X(s, U(wO), yw), 0.12, 0.12, WH); if (i % 2 === 0) A.bar("paint", X(s + 0.3, U(wO - 0.2), yw - 0.4), X(s + 2 * d - 0.3, U(wO - 0.2), PF + 2.8), 0.12, 0.12, WH); }
    { const w = 17, h = w * 0.3125, c = 5, q = U(wO + 0.18), a = g > 0 ? -1 : 1; A.quad("letters", X(c + (a * w) / 2, q, PF + 2.55), X(c - (a * w) / 2, q, PF + 2.55), X(c - (a * w) / 2, q, PF + 2.55 + h), X(c + (a * w) / 2, q, PF + 2.55 + h), [[0, 0], [1, 0], [1, 1], [0, 1]]); }
    for (let s = g0 + 4; s < g1; s += 9) bc(A, [s - 1.6, s + 1.6, U(8.9), U(9.2), yy(9) - 0.6, yy(9) - 0.45], "#fff", "lamp"); }
  // ── 계단 두 벌(통로 ↔ 승강장), 계단 둘레 난간 ──
  for (const t of ST) { const f = Math.sign(t.t - t.b), a = Math.min(U(SU[0]), U(SU[1])), b = Math.max(U(SU[0]), U(SU[1])); stair(A, P, t.b, FL, t.t, PF, a + 0.05, b - 0.05, { rcol: "#c9c5b8" });
    for (const u of [a - 0.12, b + 0.12]) { const lo = Math.min(t.b, t.t), hi = Math.max(t.b, t.t); bx(A, [lo, hi, u - 0.12, u + 0.12, FL, -0.2], { e: "tile", w: "tile" }); A.quad("gglass", X(lo, u, PF + 0.1), X(hi, u, PF + 0.1), X(hi, u, PF + 1.7), X(lo, u, PF + 1.7), null, "#cfe6dc"); fence(A, P, lo, hi, u, PF, 1.75, "#c9c5b8", { bars: 1 }); }
    panU(A, "ornate", t.b, a - 0.1, b + 0.1, PF, PF + 1.75); wallT(A, "tile", P, t.b - f * 0.02, a, b, CE, PF, f); wallT(A, "tile", P, t.b - f * 0.3, a, b, CE, -0.2, -f);
    hs(A, "way", t.t + f * 2.4, U(12.4), PF + 3.7, 1.15, 6.2, f > 0 ? "n" : "s", PF + 6.4); const k = g < 0 ? "pf2" : "pf1"; hs(A, k, t.t - f * 9, U(8.3), PF + 4.2, 0.95, 5, "ns", PF + 6.2); }
  // 승강기(통로 ↔ 승강장): 짙은 초록 유리 상자
  { const a = g0 - 7.6, b = g0 - 1.6, u0 = U(10.6), u1 = U(14.6); A.box; for (const [p, q, r_, s_] of [[a, b, u0, u0], [a, b, u1, u1]]) A.quad("dglass", X(p, r_, PF), X(q, s_, PF), X(q, s_, PF + 5.2), X(p, r_, PF + 5.2), null, "#2f7d62"); for (const s of [a, b]) A.quad("dglass", X(s, u0, PF), X(s, u1, PF), X(s, u1, PF + 5.2), X(s, u0, PF + 5.2), null, "#2f7d62"); for (const s of [a, (a + b) / 2, b]) for (const u of [u0, u1]) bc(A, [s - 0.15, s + 0.15, u - 0.15, u + 0.15, PF, PF + 5.4], "#c9cfcd", "metal", "nsew"); for (const y of [PF + 2.6, PF + 5.2]) for (const u of [u0, u1]) A.bar("metal", X(a, u, y), X(b, u, y), 0.18, 0.18, "#c9cfcd"); bc(A, [a - 0.12, a + 0.02, u0 + g * 1, u1 - g * 1, PF, PF + 3.4], "#b9c0c2", "metal"); bc(A, [a, b, u0, u1, PF, PF + 0.3], "#9ba19f"); bc(A, [a - 0.2, b + 0.2, u0 - g * 0.2, u1 + g * 0.2, PF + 5.3, PF + 5.6], "#c9cfcd"); }
  // 역 이름판·전광판·의자·자판기·스피커
  for (const s of [-138, -92, 70, 112]) { hs(A, g > 0 ? "nameS" : "nameN", s, U(8.8), PF + 3.6, 1.35, 5.1, "ns", yr(9), "#f4f4f0"); hs(A, "led", s + 17, U(8.8), PF + 3.7, 1.2, 4.4, "ns", yr(9), "#15181a"); bc(A, [s + 5, s + 12, U(o - 0.42), U(o - 0.3), PF + 1.3, PF + 3.2], "#f4f4f0"); sg(A, g > 0 ? "nameS" : "nameN", s + 8.5, U(o - 0.42), PF + 1.35, 1.8, 6.8, g > 0 ? "w" : "e", 0.1); }
  for (const s of [-148, -124, -108, -76, -60, 58, 84, 100, 128]) { for (let i = 0; i < 4; i++) { bc(A, [s + i * 1.05, s + i * 1.05 + 0.9, U(12), U(12.9), PF + 0.66, PF + 0.8], "#2f63ad"); bc(A, [s + i * 1.05, s + i * 1.05 + 0.9, U(12.85), U(13), PF + 0.8, PF + 1.5], "#2f63ad"); } for (const q of [0.5, 3.6]) bc(A, [s + q - 0.1, s + q + 0.1, U(12.1), U(12.9), PF, PF + 0.66], "#6b7075", "metal", "nsew"); }
  for (const s of [-68, 94]) { bc(A, [s, s + 2, U(13.4), U(15), PF, PF + 2.9], "#c2302e"); sg(A, "vend", s + 1, U(13.4), PF + 0.2, 2.5, 1.95, g > 0 ? "w" : "e", 0.08); }
}
// 남쪽 승강장 서쪽 끝 노란 판넬 집, 동쪽 끝 회색 판넬 건물과 계단
bx(A, [-178, -164, 9.6, 14.6, PF, PF + 4.4], "cream", { t: "roofG" }); bc(A, [-178.4, -163.6, 9.2, 15, PF + 4.4, PF + 4.75], "#c9c3a4"); for (const s of [-174.5, -168]) bc(A, [s - 1.1, s + 1.1, 14.6, 14.68, PF + 1.7, PF + 3.2], "#55707c", "metal", "e"); bc(A, [-171.9, -170.3, 9.52, 9.6, PF, PF + 3.2], "#8f978f", "metal", "w");
bx(A, [156, 170, 8.6, 16, PF, PF + 6.6], "panel", { t: "roofG" }); bc(A, [155.7, 170.3, 8.3, 16.4, PF + 6.6, PF + 6.95], "#b9bec0"); bx(A, [161, 165, 16, 16.1, PF + 2.6, PF + 4], { e: "louver" }); bc(A, [170, 170.08, 11, 13, PF, PF + 3.3], "#8d9498", "metal", "n"); A.cyl("paint", at(170.3, 9), -0.4, PF + 6.6, 0.16, 0.16, { n: 8, col: "#e6e6e2" });
stair(A, P, 177.2, 0, S.s1, PF, 6.4, 8.6, { rcol: "#c9c5b8" }); stair(A, P, -186.2, 0, S.s0, PF, 6.4, 8.6, { rcol: "#c9c5b8" });
bx(A, [-176, -170, -14.6, -11, PF, PF + 3.2], "panel", { t: "roofG" }); bx(A, [173, 181, -14.5, -9, -0.2, 3.6], "panel", { t: "roofG" }); bc(A, [172.6, 181.4, -14.9, -8.6, 3.6, 3.95], "#5f7f95");
// 65가길 쪽 동쪽 담(벽화), 북쪽 비탈(돌 축대·생울타리)
for (let s = 172.6; s < 186; s += 13.4) bx(A, [s, Math.min(s + 13.4, 186), 15.6, 16.1, -1.5, 3.2], { e: "mural", w: "conc", t: "conc", n: "conc", s: "conc" }, { fit: true });
const cutN = [[-41, -14], [86, 99]], seg = []; { let a = N.s0; for (const [p, q] of cutN) { seg.push([a, p]); a = q; } seg.push([a, N.s1]); }
for (const [a, b] of seg) for (const S_ = range(a, b, 14); S_.length > 1; S_.shift()) { const [p, q] = S_, y = gy((p + q) / 2); bx(A, [p, q, -20.6, -20, y - 1.6, y + 1.35], "stoneR", { t: "conc" }); bx(A, [p, q, -20.1, -15.4, y - 1, y + 1.2], { t: "plant" }); bx(A, [p + 0.2, q - 0.2, -19.8, -18, y + 1, y + 2.9], "plant"); bx(A, [p + 0.2, q - 0.2, -17.6, -15.9, y + 1, PF + 0.6], "plant"); }
for (const [a, b] of [[-41, -31.6], [-14, -4.6], [86, 99]]) bx(A, [a, b, -16.6, -15.5, -4, a > 0 ? PF - 0.5 : gy(a) + 1.3], a > 0 ? "conc" : "stoneR", { t: "conc" });
// 북쪽 보도의 승강기 탑(흰 철골 + 맑은 유리)
{ const a = 89.5, b = 96, u0 = -21.2, u1 = -15.6, y0 = gy(93), y1 = PF + 8.6; bx(A, [a, b, u0, u1, y0 - 1, y0 + 1.3], "granV"); for (const [p, q] of [[u0, u0], [u1, u1]]) A.quad("clear", X(a, p, y0 + 1.3), X(b, q, y0 + 1.3), X(b, q, y1), X(a, p, y1), null, "#d7e4e2"); for (const s of [a, b]) A.quad("clear", X(s, u0, y0 + 1.3), X(s, u1, y0 + 1.3), X(s, u1, y1), X(s, u0, y1), null, "#d7e4e2");
  for (const s of [a, b]) for (const u of [u0, u1]) bc(A, [s - 0.22, s + 0.22, u - 0.22, u + 0.22, y0, y1], "#d5d2c6", "paint", "nsew"); for (let y = y0 + 1.3; y < y1 + 0.1; y += (y1 - y0 - 1.3) / 4) { for (const u of [u0, u1]) A.bar("paint", X(a, u, y), X(b, u, y), 0.24, 0.24, "#d5d2c6"); for (const s of [a, b]) A.bar("paint", X(s, u0, y), X(s, u1, y), 0.24, 0.24, "#d5d2c6"); if (y < y1 - 1) for (const u of [u0, u1]) A.bar("paint", X(a, u, y), X(b, u, y + (y1 - y0 - 1.3) / 4), 0.12, 0.12, "#d5d2c6"); } bc(A, [a - 0.3, b + 0.3, u0 - 0.3, u1 + 0.3, y1, y1 + 0.4], "#cfccc0"); bc(A, [a + 1.6, b - 1.6, u0 - 0.1, u0, y0, y0 + 3.4], "#aab1b4", "metal"); bc(A, [91.4, 94.1, u1, u1 + 0.4, PF, PF + 3.4], "#aab1b4", "metal"); }
{ const c = ["#c23b32", "#2f6fb0", "#e0b23a", "#3a8a5c", "#8a8f94", "#d8dad8"]; for (let i = 0; i < 16; i++) bike(A, at(-74 + i * 1.7, -21.6), [R[0] * 0.95 + D[0] * 0.3, R[1] * 0.95 + D[1] * 0.3], gy(-60), c[(RND() * 6) | 0]); A.bar("metal", X(-76, -20.9, gy(-60) + 0.9), X(-47, -20.9, gy(-60) + 0.9), 0.1, 0.1, "#b9bdbf"); }

// ════ 3. 지하 통로 ════
{ const { s0, s1, u0, u1 } = C, [a, b] = SU, floor = (p, q, r, s) => A.top("floor", P, p, q, r, s, FL), ceil = (p, q, r, s) => bx(A, [p, q, r, s, CE, CE + 0.5], { b: "ceilH" });
  floor(s0, s1, u0, u1); ceil(s0, s1, u0, u1); bx(A, [3.6, 4.4, u0 + 3, u1 - 3, FL, FL + 0.03], { t: "dots" });
  const W = (s, ua, ub, f, m = "tile", y0 = FL, y1 = CE) => { bx(A, [f > 0 ? s - 0.45 : s, f > 0 ? s : s + 0.45, ua, ub, y0, y1], { n: m, s: m, e: m, w: m }); bc(A, [f > 0 ? s : s - 0.06, f > 0 ? s + 0.06 : s, ua, ub, FL, FL + 0.5], "#4b4e52", "paint", f > 0 ? "nt" : "st"); };
  W(s0, b, u1, 1); W(s0, -a, a, 1); W(s0, E5.u1, -b, 1); W(s0, E1.u1, E5.u0, 1);
  W(s1, b, E4.u0, -1); W(s1, -a, a, -1); W(s1, u0, -b, -1);
  for (const [u, f] of [[u0, 1], [u1, -1]]) wallT; bx(A, [s0, s1, u0 - 0.45, u0, FL, CE], { e: "tile" }); bx(A, [s0, s1, u1, u1 + 0.45, FL, CE], { w: "tile" });
  // 출구로 가는 옆 통로와 계단
  const arm = (e, from, y1, kind) => { const lo = Math.min(from, e.b), hi = Math.max(from, e.b); floor(lo, hi, e.u0, e.u1); ceil(lo, hi, e.u0, e.u1); stair(A, P, e.b, FL, e.t, y1, e.u0 + 0.05, e.u1 - 0.05, { rcol: "#c9c5b8" });
    const p = Math.min(from, e.t), q = Math.max(from, e.t), t0 = Math.min(e.b, e.t), t1 = Math.max(e.b, e.t); bx(A, [p, q, e.u0 - 0.45, e.u0, FL, y1 - 0.05], { e: "tile", w: "conc" }); bx(A, [p, q, e.u1, e.u1 + 0.45, FL, y1 - 0.05], { w: "tile", e: "conc" });
    // 땅 위 난간 벽: 양옆과 뒤
    const bk = e.b, f = Math.sign(e.b - e.t); for (const u of [e.u0 - 0.55, e.u1 + 0.1]) bx(A, [t0, t1, u, u + 0.45, y1 - 0.6, y1 + 1.7], kind, { t: "conc" }); bx(A, [Math.min(bk, bk + f * 0.5), Math.max(bk, bk + f * 0.5), e.u0 - 0.55, e.u1 + 0.55, y1 - 0.6, y1 + 1.7], kind, { t: "conc" }); wallT(A, "tile", P, e.b, e.u0, e.u1, CE, y1 + 1.7, -f);
    // 위 덮개(보도 바닥)
    return { lid: [lo, hi, e.u0 - 0.7, e.u1 + 0.7], t0, t1, f }; };
  const lid = (b_, y, m = "pave") => bx(A, [...b_, y - 0.35, y], { t: m, n: "conc", s: "conc", e: "conc", w: "conc" });
  const y5 = gy(-25), y1_ = gy(-40), l5 = arm(E5, s0, y5, "granV"), l1 = arm(E1, s0, y1_, "granV"), l4 = arm(E4, s1, 0.05, "conc");
  lid([-20, s1 + 0.7, -21.95, -15.4], gy(0) + 0.03); lid([s0 - 0.7, s1 + 0.7, -61, -21.9], gy(0) - 0.35, "conc"); lid([E1.b, s1 + 0.7, u0 - 0.7, -60.9], gy(0) + 0.04); lid([s0 - 0.7, s1 + 0.7, 15.8, 27.1], -0.3, "conc"); lid([s0 - 0.7, E4.b, 27, u1 + 0.7], 0.06);
  // 5번 출구: 얇고 긴 평지붕(돌판) 하나를 가운데 굵은 기둥이 받친다
  { const e = E5, y = y5 + 5.2; bx(A, [e.t - 3, e.b + 2, e.u0 - 1.6, e.u1 + 0.8, y, y + 0.75], "conc", { b: "ceilH" }); bc(A, [e.t - 3.1, e.b + 2.1, e.u0 - 1.7, e.u1 + 0.9, y + 0.75, y + 0.95], "#d9d5c8"); bx(A, [e.b - 0.2, e.b + 1.5, e.u0 - 0.4, e.u1 + 0.4, y5, y], "granV", { t: null }); bc(A, [e.t - 0.6, e.t, e.u1 + 0.1, e.u1 + 0.6, y5, y], "#c9c5b8"); sg(A, "ex5", e.t - 3, (e.u0 + e.u1) / 2, y - 0.02, 0.82, 4.8, "s", 0.12); sg(A, "ex5", (e.t + e.b) / 2 - 3, e.u0 - 1.6, y - 0.02, 0.82, 4.8, "w", 0.12); }
  // 1번·4번 출구: 철골 유리 지붕
  for (const [e, k, y, f] of [[E1, "ex1", y1_, "s"], [E4, "ex4", 0.05, "n"]]) { const o = e.t - e.b < 0 ? -1 : 1, a = e.t + o * 2, b = e.b - o * 0.8, m = (e.u0 + e.u1) / 2, p0 = e.u0 - 0.5, p1 = e.u1 + 0.5, h = y + 4.6; for (const s of [a, (a + b) / 2, b]) { for (const u of [p0, p1]) A.bar("metal", X(s, u, y), X(s, u, h), 0.26, 0.26, "#8f979b"); A.bar("metal", X(s, p0, h), X(s, m, h + 1.3), 0.24, 0.24, "#8f979b"); A.bar("metal", X(s, m, h + 1.3), X(s, p1, h), 0.24, 0.24, "#8f979b"); }
    for (const [u, y_] of [[p0, h], [p1, h], [m, h + 1.3]]) A.bar("metal", X(a, u, y_), X(b, u, y_), 0.22, 0.22, "#8f979b"); A.quad("gglass", X(a, p0, h), X(b, p0, h), X(b, m, h + 1.3), X(a, m, h + 1.3), null, "#b9dbe0"); A.quad("gglass", X(a, m, h + 1.3), X(b, m, h + 1.3), X(b, p1, h), X(a, p1, h), null, "#b9dbe0"); for (const u of [p0, p1]) A.quad("clear", X(a, u, y + 1.7), X(b, u, y + 1.7), X(b, u, h), X(a, u, h), null, "#cfe3e6"); A.quad("clear", X(b, p0, y + 1.7), X(b, p1, y + 1.7), X(b, p1, h), X(b, p0, h), null, "#cfe3e6");
    bc(A, [a - 0.2, a + 0.2, m - 2.95, m + 2.95, h - 0.95, h + 0.1], "#3a3d42"); sg(A, k, a, m, h - 0.92, 0.98, 5.7, f, 0.28); }
  // 안내판·광고·4호선 쪽 막힌 문
  for (const u of [18.5, -24]) { hs(A, ["goN", "goN"], 4, u, CE - 1.45, 1.1, 0.1, "", 0); }
  const cs = (k, u, f) => { const w = 9.6, h = 1.28, y = CE - 1.5; bc(A, [4 - w / 2, 4 + w / 2, u - 0.16, u + 0.16, y, y + h], "#20242b"); A.sign("isign", at(4, u), F[f], w, y, y + h, SG[k], { off: 0.24, both: false }); }; cs("goN", 26, "e"); cs("goS", 17, "w"); cs("goS", -25, "w"); cs("goN", -17, "e"); cs("goS", -58, "w"); cs("goN", 9, "e"); cs("goS", -9, "w");
  for (const t of ST) for (const g of [-1, 1]) sg(A, g < 0 ? "up2" : "up1", t.b < 0 ? s0 : s1, g * 7.4, FL + 2, 1.75, 4.9, t.b < 0 ? "n" : "s", 0.1);
  bc(A, [s1 - 0.12, s1, -42, -29, FL, CE - 1.5], "#8d9498", "metal", "s"); for (let y = FL + 0.35; y < CE - 1.5; y += 0.35) bc(A, [s1 - 0.17, s1 - 0.1, -42, -29, y, y + 0.09], "#6f7679", "metal", "st"); sg(A, "line4", s1 - 0.05, -35.5, CE - 1.45, 1.35, 10.8, "s", 0.1);
  for (const u of [-52, 0]) sg(A, "poster", u ? s0 : s1, u, FL + 1.1, 2.4, 10, u ? "n" : "s", 0.1); bc(A, [-3.9, -2.4, -31, -29.2, FL, FL + 2.7], "#c2302e"); sg(A, "vend", -2.4, -30.1, FL + 0.15, 2.4, 1.75, "n", 0.08);
}

// ════ 4. 지하철 타기 자리(5번 출구 옆 기둥) ════
const EX = new Model(mats), exP = at(-36.5, -20); { const y = gy(-36); EX.cyl("paint", O, 0, 5, 0.22, 0.22, { n: 10, col: "#3a3d42" }); EX.box("paint", O, D, 0.4, 5, 5, 5.95, { col: "#3a3d42" }); for (const f of ["n", "s"]) EX.sign("isign", O, F[f], 4.8, 5.05, 5.88, SG.ex5, { off: 0.24, both: false }); void y; }
// ════ 5. 건널목 지기 초소: 밤색 벽돌 + 밝은 평지붕 ════
const H = new Model(mats), mv = (q) => [q[0] + SO, q[1] + SO, ...q.slice(2)]; { const b = (q, m, o) => bx(H, mv(q), m, o); b([-3.2, 3.2, -2.3, 2.3, 0, 4.4], "brick", { t: null }); bc(H, mv([-3.8, 3.8, -2.9, 2.9, 4.4, 5]), "#e6dfc6"); bc(H, mv([-3.4, 3.4, -2.5, 2.5, 0, 0.3]), "#a09c92"); for (const [q, f] of [[[-2.4, 0.4, 2.3, 2.4, 1.6, 3.5], "e"], [[-2, 2, -2.4, -2.3, 1.6, 3.5], "w"]]) { bc(H, mv(q), "#39505c", "metal", f); } bc(H, mv([3.2, 3.3, -1.4, 1.4, 1.6, 3.5]), "#39505c", "metal", "n"); bc(H, mv([1.1, 2.6, 2.3, 2.4, 0, 3.4]), "#4d7a60", "metal", "e"); bc(H, mv([-3.5, -3.2, -0.4, 0.8, 1.2, 2.3]), "#d9dcda", "metal"); H.cyl("paint", at(SO + 3.6, 2.7), 0, 6.2, 0.12, 0.12, { n: 8, col: "#dcdcd8" }); H.cyl("lamp", at(SO + 3.6, 2.7), 6.2, 6.7, 0.3, 0.2, { n: 8, col: "#fff", cap: true }); }

async function save(M, file) {
  const doc = new Document(), buf = doc.createBuffer(), scene = doc.createScene(file), one = doc.createMesh("ichon"); scene.addChild(doc.createNode(file.replace(/\.glb$/, "")).setMesh(one)); doc.createExtension(EXTTextureWebP).setRequired(true); let tri = 0;
  for (const [k, g] of Object.entries(M.g)) {
    const m = M.mats[k], mt = doc.createMaterial(k).setRoughnessFactor(m.rough ?? 0.9).setMetallicFactor(m.metal ?? 0).setDoubleSided(!!m.two);
    if (m.tex) { const t = doc.createTexture(k).setImage(T[m.tex].data).setMimeType(T[m.tex].mime || "image/webp"); mt.setBaseColorTexture(t); if (m.glow) mt.setEmissiveTexture(t).setEmissiveFactor([m.glow, m.glow, m.glow]); }
    if (m.emis) mt.setEmissiveFactor(m.emis); if (m.alpha) mt.setAlphaMode("BLEND").setBaseColorFactor([1, 1, 1, m.alpha]); if (m.mask) mt.setAlphaMode("MASK").setAlphaCutoff(0.4);
    const acc = (a, t) => doc.createAccessor().setType(t).setArray(new Float32Array(a)).setBuffer(buf), pr = doc.createPrimitive().setMaterial(mt).setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint32Array(g.i)).setBuffer(buf)).setAttribute("POSITION", acc(g.p, "VEC3")).setAttribute("NORMAL", acc(g.n, "VEC3"));
    if (m.tex) pr.setAttribute("TEXCOORD_0", acc(g.u, "VEC2")); else pr.setAttribute("COLOR_0", acc(g.c, "VEC3")); one.addPrimitive(pr); tri += g.i.length / 3;
  }
  // 바닥 줄무늬가 안 파묻히게 좌표를 16비트로 미리 압축(자동 최적화는 압축된 파일을 건너뛴다) — tools/make_yongsan 참고
  await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions([EXTTextureWebP, EXTMeshoptCompression, KHRMeshQuantization]).registerDependencies({ "meshopt.encoder": MeshoptEncoder }); await doc.transform(meshopt({ encoder: MeshoptEncoder, level: "medium", quantizePosition: 16, quantizeTexcoord: 14 }));
  await io.write(OUT + file, doc); console.log(file, "삼각형", tri);
}
await save(A, "place_이촌역.glb"); await save(EX, "place_이촌역_출구.glb"); await save(H, "place_이촌건널목_초소.glb");
