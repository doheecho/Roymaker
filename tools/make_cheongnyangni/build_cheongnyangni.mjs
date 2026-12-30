// 청량리역 통합 모델 만들기 → models/place_청량리역_본체.glb (선로 8줄·승강장 4면·3층 맞이방·유리 역사·위 정원·백화점·주차 건물·동쪽 데크)
//                          → models/place_청량리역_광장.glb (큰 계단·유리 지붕·화강석 아랫단·광장·택시 승강장·버스 정류장)
//                          → models/place_청량리역_간판.glb (상표·광고 간판만 — cheongnyangni_sign_editor.html에서 이미지를 바꿔 끼운다)
//                          → models/place_청량리역_4번출구.glb·5번출구.glb (1호선 유리 지붕 출구)
// 쓰는 법: tools/make_oksu/build_oksu.mjs와 같은 패키지를 깔고 node tools/make_cheongnyangni/build_cheongnyangni.mjs
import { MeshoptEncoder } from "meshoptimizer"; import { meshopt } from "@gltf-transform/functions"; import { EXTMeshoptCompression, KHRMeshQuantization } from "@gltf-transform/extensions";
import { Document, NodeIO } from "@gltf-transform/core"; import { EXTTextureWebP } from "@gltf-transform/extensions"; import * as THREE from "three";
import path from "path"; import fs from "fs"; import { fileURLToPath } from "url";
import { O, D, R, at, su, RAIL, PF, H3, SN, SS, PN, PS, STOP, TR, byN, PLAT, uAt, HALL, PLAZA } from "./layout.mjs";
import { Model } from "./prim.mjs"; import { textures } from "./tex.mjs"; import { SIGNS, signPages } from "./signs.mjs"; import { RND, range, wallT, floorH, stair, fence, car, bike, CARS } from "./helpers.mjs";
const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../models/"), T = await textures(), SG = T.sign.cells, mats = {};
for (const k in T) mats[k] = { tex: k, t: T[k].t, rough: 0.85 };
Object.assign(mats.sign, { glow: 0.35, rough: 0.7 }); Object.assign(mats.shops, { glow: 0.55 }); Object.assign(mats.ceilH, { glow: 0.3 }); mats.ceilP.glow = 0.16; mats.ceilD.glow = 0.5; mats.skylight.glow = 0.25; mats.skylight.two = true;
for (const k of ["glassB", "glassC", "glassW", "glassT", "glassL", "glassF"]) Object.assign(mats[k], { rough: 0.3, metal: 0.15 }); mats.glassW.two = mats.psd.two = mats.crystal.two = true; mats.panel.rough = 0.55; mats.crystal.rough = 0.4; mats.crystal.metal = 0.35; Object.assign(mats.lattice, { mask: true, two: true }); Object.assign(mats.gold, { rough: 0.35, metal: 0.4 }); mats.granD.rough = 0.4; mats.ceilG.glow = 0.35; mats.parkN.rough = 0.6;
Object.assign(mats, { paint: { rough: 0.75 }, metal: { rough: 0.45, metal: 0.5 }, lamp: { rough: 1, emis: [1, 0.98, 0.92] }, clear: { rough: 0.15, alpha: 0.32, two: true } });
// 바꿔 끼우는 간판: 따로 모은다
const SP = await signPages(), SM = {}, SLOT = {}; SP.pages.forEach((d, i) => { T["pg" + i] = { data: d, t: [1, 1] }; SM["shopsign" + i] = { tex: "pg" + i, img: "shopsign" + i, t: [1, 1], rough: 0.7, mask: true, glow: 0.3 }; });
const S = new Model(SM), cellUV = (k) => { const [p, x, y, w, h] = SP.cell[k]; return ["shopsign" + p, [x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024]]; };
const slot = (k, w, h, x, y, z, n) => { const q = (SLOT[k] ||= { name: SIGNS[k][0], shop: SIGNS[k][1], cell: SP.cell[k], w: +w.toFixed(1), h: +h.toFixed(1), at: [] }); q.at.push([x, y, z, n[0], n[1]].map((v) => +v.toFixed(2))); };
const psign = (k, p, f, w, y0, h, off0) => { const off = Math.max(off0, 0.15); /* 자동 최적화 눈금(4cm)에도 벽에 안 파묻히게 */ const [m, c] = cellUV(k); S.sign(m, p, f, w, y0, y0 + h, c, { both: false, off }); slot(k, w, h, p[0] - O[0] + f[0] * off, y0 + h / 2, p[1] - O[1] + f[1] * off, f); };
const P = { straight: true, P: (s, u) => at(s, u), dir: () => D }, PU = { straight: true, P: (v, w) => at(-w, v), dir: () => R }; // P: 선로 방향, PU: 광장 쪽으로 나아가는 길(옆 = -s)
const X = (s, u, y) => { const q = at(s, u); return [q[0] - O[0], y, q[1] - O[1]]; }, L3 = ([x, z], y) => [x - O[0], y, z - O[1]];
const NAVYC = "#1c2a63";
const F = { n: D, s: [-D[0], -D[1]], e: R, w: [-R[0], -R[1]] };
// 네모 덩어리: 면마다 재질(m = {n,s,e,w,t,b} 또는 이름), 무늬는 바닥 y0에서 시작
const CTX = new Model(mats); // 간판 편집기에 배경으로 보여 줄 큰 덩어리만
function bx(M, b, m, o = {}) { const v = [b[1] - b[0], b[3] - b[2], b[5] - b[4]].sort((p, q) => q - p); if (v[0] > 9 && v[1] > 5) bx0(CTX, b, m, o); bx0(M, b, m, o); }
function bx0(M, [s0, s1, u0, u1, y0, y1], m, o = {}) {
  if (typeof m === "string") m = { n: m, s: m, e: m, w: m, t: o.t ?? m, b: o.b };
  const C = X((s0 + s1) / 2, (u0 + u1) / 2, (y0 + y1) / 2);
  const f = (k, A, B, L) => { const a = m[k]; if (!a) return; const t = M.mats[a].t || [1, 1], ph = o.ph ?? 0; M.out(a, [X(...A, y0), X(...B, y0), X(...B, y1), X(...A, y1)], C, o.col, a === "shops" ? [[ph, 0], [ph + (L * 7) / (y1 - y0) / t[0], 0], [ph + (L * 7) / (y1 - y0) / t[0], 1], [ph, 1]] : [[ph, 0], [ph + L / t[0], 0], [ph + L / t[0], (y1 - y0) / t[1]], [ph, (y1 - y0) / t[1]]]); };
  f("w", [s0, u0], [s1, u0], s1 - s0); f("e", [s1, u1], [s0, u1], s1 - s0); f("n", [s1, u0], [s1, u1], u1 - u0); f("s", [s0, u1], [s0, u0], u1 - u0);
  for (const [k, y] of [["t", y1], ["b", y0]]) { const a = m[k]; if (!a) continue; const t = M.mats[a].t || [1, 1]; M.out(a, [X(s0, u0, y), X(s1, u0, y), X(s1, u1, y), X(s0, u1, y)], C, o.col, [[0, 0], [(s1 - s0) / t[0], 0], [(s1 - s0) / t[0], (u1 - u0) / t[1]], [0, (u1 - u0) / t[1]]]); }
}
const bc = (M, b, col, m = "paint", faces = "nsewtb") => bx(M, b, Object.fromEntries([...faces].map((k) => [k, m])), { col });
const sg = (M, k, s, u, y, h, w, f, off = 0.08, both = false) => { if (SIGNS[k]) return psign(k, at(s, u), F[f], w, y, h, off); M.sign("sign", at(s, u), F[f], w, y, y + h, SG[k], { off, both }); };
const hs = (M, k, s, u, y, h, w, ns, back = "#1c2a63") => { bc(M, [s - 0.25, s + 0.25, u - w / 2, u + w / 2, y, y + h], back); const [a, b] = Array.isArray(k) ? k : [k, k]; if (ns.includes("s")) sg(M, a, s, u, y, h, w, "s", 0.3); if (ns.includes("n")) sg(M, b, s, u, y, h, w, "n", 0.3); for (const g of [-0.4, 0.4]) M.bar("metal", X(s, u + g * w, y + h), X(s, u + g * w, 10.2), 0.12, 0.12, "#8b9094"); };
function poly(M, m, pts, y, col) { // 땅 위 다각형(raw)
  const V2 = pts.map(([x, z]) => new THREE.Vector2(x, z)), t = M.mats[m].t || [1, 1], S = pts.map(su);
  for (const f of THREE.ShapeUtils.triangulateShape(V2, [])) { let [a, b, c] = f; const cr = (pts[b][0] - pts[a][0]) * (pts[c][1] - pts[a][1]) - (pts[b][1] - pts[a][1]) * (pts[c][0] - pts[a][0]); if (cr > 0) [b, c] = [c, b]; const q = [a, b, c, c]; M.quad(m, ...q.map((i) => L3(pts[i], y)), q.map((i) => [S[i][0] / t[0], S[i][1] / t[1]]), col); }
}
const ell = (c, a, b, n = 14, rot = 0) => Array.from({ length: n }, (_, i) => { const q = (i / n) * 6.283, x = Math.cos(q) * a, y = Math.sin(q) * b; return at(c[0] + x * Math.cos(rot) - y * Math.sin(rot), c[1] + x * Math.sin(rot) + y * Math.cos(rot)); });
const bush = (M, pts, h = 1.1) => { poly(M, "plant", pts, h); pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length], c = pts.reduce((a, v) => [a[0] + v[0] / pts.length, a[1] + v[1] / pts.length], [0, 0]); M.out("stoneW", [L3(p, 0), L3(q, 0), L3(q, h), L3(p, h)], L3(c, 0), null, [[0, 0], [1, 0], [1, 0.1], [0, 0.1]]); }); };


// ════ 1. 선로·승강장 ════
const A = new Model(mats), all = (x) => ({ n: x, s: x, e: x, w: x });
const TW = -24, TE = 78; // 선로 터의 서·동 벽
{
  const samp = []; for (let s = SS; s < SN - 0.1; s = s >= PS - 5 && s < PN + 5 ? PN + 5 : Math.min(SN, s + 9.5, s < PS - 5 ? PS - 5 : 1e9)) samp.push(s); samp.push(SN);
  const lim = (s) => { const u = TR.map((t) => uAt(t, s)); return s >= PS - 5 && s <= PN + 5 ? [TW, TE] : [Math.min(...u) - 4.4, Math.max(...u) + 4.4]; };
  samp.forEach((s, i) => {
    if (!i) return; const a = samp[i - 1], [l0, r0] = lim(a + 0.001), [l1, r1] = lim(s - 0.001), t = 6;
    A.quad("gravel", X(a, l0, 0.31), X(a, r0, 0.31), X(s, r1, 0.31), X(s, l1, 0.31), [[l0 / t, a / t], [r0 / t, a / t], [r1 / t, s / t], [l1 / t, s / t]]);
    for (const [u0, u1, g] of [[l0, l1, -1], [r0, r1, 1]]) A.out("gravel", [X(a, u0, 0.31), X(s, u1, 0.31), X(s, u1 + g * 1.2, -0.3), X(a, u0 + g * 1.2, -0.3)], X((a + s) / 2, 26, -5), null, [[a / t, 0], [s / t, 0], [s / t, 0.3], [a / t, 0.3]]);
  });
  TR.forEach((t, k) => {
    const y = 0.35 + k * 0.004, j = t.j && byN(t.j);
    samp.forEach((s, i) => {
      if (!i) return; const a = samp[i - 1], u0 = uAt(t, a), u1 = uAt(t, s), L = a / 3.6, L1 = s / 3.6;
      if (j && Math.abs(u0 - j.u) + Math.abs(u1 - j.u) < 0.02) return;
      A.quad("track", X(a, u0 - 2.1, y), X(a, u0 + 2.1, y), X(s, u1 + 2.1, y), X(s, u1 - 2.1, y), [[L, 0.875], [L, 0.125], [L1, 0.125], [L1, 0.875]]);
      for (const g of [-1.05, 1.05]) {
        const p = (s, u, y) => X(s, u + g, y), c = p((a + s) / 2, (u0 + u1) / 2, 0.45);
        A.quad("metal", p(a, u0 - 0.08, RAIL), p(a, u0 + 0.08, RAIL), p(s, u1 + 0.08, RAIL), p(s, u1 - 0.08, RAIL), null, "#c3c6c9");
        for (const h of [-0.08, 0.08]) A.out("paint", [p(a, u0 + h, 0.33), p(s, u1 + h, 0.33), p(s, u1 + h, RAIL), p(a, u0 + h, RAIL)], c, "#6e4a38");
      }
      for (const h of [6.8, 8.3]) A.bar("paint", X(a, u0, RAIL + h), X(s, u1, RAIL + h), 0.07, 0.07, "#2b2b2d");
    });
  });
  for (const s of [-318, -270, -222, -178, -140, 352, 396, 446, 500, 548]) { // 전철주 문형 빔
    const us = TR.map((t) => uAt(t, s)), l = Math.min(...us) - 5, r = Math.max(...us) + 5, n = Math.round((r - l) / 5);
    for (const u of [l, r]) A.bar("metal", X(s, u, 0), X(s, u, 11), 0.55, 0.55, "#8f979c"); for (const y of [9.6, 11]) A.bar("metal", X(s, l, y), X(s, r, y), 0.24, 0.24, "#8f979c");
    for (let i = 0; i < n; i++) A.bar("metal", X(s, l + ((r - l) * i) / n, i % 2 ? 11 : 9.6), X(s, l + ((r - l) * (i + 1)) / n, i % 2 ? 9.6 : 11), 0.14, 0.14, "#8f979c");
  }
}
const SW = 3.3, ST = [{ b: 50, t: 26, f: -1 }, { b: -6, t: 18, f: 1 }]; // 계단(아래 s, 위 s, 오르는 쪽) — 폭 6.6
const inSt = (s, d = 5) => ST.some((t) => s > Math.min(t.b, t.t) - d && s < Math.max(t.b, t.t) + d);
PLAT.forEach((p, k) => {
  const { u0, u1, c: m } = p, key = p.w;
  bx(A, [PS, PN, u0, u1, 0, PF], { n: "conc", s: "conc", e: "conc", w: "conc", t: "platf" });
  for (const [n, u, g] of [[p.w, u0, 1], [p.e, u1, -1]]) {
    const q = (a, b) => (g > 0 ? [u + a, u + b] : [u - b, u - a]), psd = n <= 5 && n !== 3; // 스크린도어: 1·2·4·5번 타는 곳
    bc(A, [PS, PN, ...q(0, 0.35), PF, PF + 0.02], "#e9e7e0", "paint", "t"); bx(A, [PS, PN, ...q(1.1, 2), PF, PF + 0.03], { t: "dots" });
    if (!psd) continue;
    const uu = u + g * 0.45, pit = 18.94 * 1.585, half = 0.79 * 1.585, H = 2.05 * 1.585, op = []; for (let c = 0; c < 8; c++) for (const o of [-6.643, -2.214, 2.214, 6.643]) op.push(STOP + (c - 3.5) * pit + o * 1.585);
    let a = STOP - 4 * pit; for (const c of [...op, STOP + 4 * pit + half]) { const b = c - half, L = X(a, uu, PF), N = X(b, uu, PF); A.quad("psd", L, N, [N[0], PF + H, N[2]], [L[0], PF + H, L[2]], [[0, 0], [1, 0], [1, 1], [0, 1]]); for (const e of [a, b]) bc(A, [e - 0.1, e + 0.1, uu - 0.16, uu + 0.16, PF, PF + H], "#3d4448", "metal", "nsew"); a = c + half; }
    bc(A, [STOP - 4 * pit, STOP + 4 * pit, uu - 0.22, uu + 0.22, PF + H, PF + H + 0.7], "#30373c", "metal");
    for (const [a, b] of [[PS + 1, STOP - 4 * pit], [STOP + 4 * pit, PN - 1]]) fence(A, P, a, b, uu, PF, 1.7, "#cfd3d6", { d: 6 });
  }
  for (const [s, f] of [[PS, -1], [PN, 1]]) for (const y of [0.8, 1.6]) A.bar("metal", X(s - f * 0.3, u0 + 0.3, PF + y), X(s - f * 0.3, u1 - 0.3, PF + y), 0.12, 0.12, "#e0a92c");
  // 회색 판 천장(가운데 긴 등)과 기둥
  const holes = ST.map((t) => [Math.min(t.b, t.t) - 1, Math.max(t.b, t.t), m - SW - 0.25, m + SW + 0.25]);
  floorH(A, P, PS + 2, PN - 2, u0 + 0.2, u1 - 0.2, 10.7, 0.5, holes, "roofG", "ceilG", "ceilP");
  const cols = range(PS + 9, PN - 8, 17); for (const s of cols) if (!inSt(s, 4)) bx(A, [s - 1, s + 1, m - 1, m + 1, PF, 10.2], "stoneW", { t: null });
  for (const t of ST) {
    stair(A, P, t.b, PF, t.t, H3, m - SW, m + SW - 2.6, { rcol: "#d6d2c4" }); stair(A, P, t.b, PF, t.t, H3, m + SW - 2.2, m + SW, { esc: true });
    const lo = Math.min(t.b, t.t), hi = Math.max(t.b, t.t);
    for (const g of [-1, 1]) bx(A, [lo - 1, hi, m + g * (SW + 0.4) - 0.12, m + g * (SW + 0.4) + 0.12, 10.2, 13.6], { e: "stoneW", w: "stoneW" });
    for (const u of [m - SW - 0.35, m + SW + 0.35]) fence(A, P, lo - 0.5, hi, u, H3, 1.7, "#cfd3d6"); { const s = t.b - t.f * 0.7; for (const y of [0.6, 1.15, 1.7]) A.bar("metal", X(s, m - SW - 0.35, H3 + y), X(s, m + SW + 0.35, H3 + y), 0.08, 0.08, "#cfd3d6"); }
    const f = t.f > 0 ? "s" : "n", s = t.b - t.f * 3; hs(A, "exit", s, m + (f === "s" ? 2.7 : -2.7), 7.6, 1.6, 4.8, f, "#2b2b2b"); hs(A, "xfer", s, m + (f === "s" ? -2.6 : 2.6), 7.6, 1.6, 4.8, f, "#2b2b2b");
  }
  { const y = H3 + 5, s = 0.8; bc(A, [s - 0.25, s + 0.25, m - 4.4, m + 4.4, y, y + 1.65], "#1c2a63"); sg(A, "pf" + key, s, m, y, 1.65, 8.8, "s", 0.3); sg(A, "pr" + key, s, m, y, 1.65, 8.8, "n", 0.3); for (const u of [m - 3.6, m + 3.6]) A.bar("metal", X(s, u, y + 1.65), X(s, u, 24), 0.12, 0.12, "#8b9094"); }
  // 안내판·역명판·의자·매점
  for (const s9 of range(PS + 30, PN - 30, 58)) {
    const i9 = cols.findIndex((c) => c > s9), s = (cols[i9] + cols[i9 - 1]) / 2; if (inSt(s, 9)) continue;
    hs(A, ["pf" + key, "pr" + key], s, m, 7.7, 1.5, 8, "ns"); hs(A, k === 0 || k === 1 ? "ledm" : "ledk", s + 17, m, 7.9, 1.5, 5.4, "ns", "#15181a");
    if (inSt(s + 17, 6) || inSt(s - 17, 6)) continue;
    bc(A, [s + 13.5, s + 20.5, m - 0.25, m + 0.25, PF + 2.2, PF + 4], "#f4f4f0"); for (const q of [14, 20]) bc(A, [s + q - 0.15, s + q + 0.15, m - 0.15, m + 0.15, PF, PF + 2.2], "#8b9094", "metal", "nsew"); for (const f of ["e", "w"]) sg(A, "name" + "ABCD"[k], s + 17, m, PF + 2.25, 1.6, 6.8, f, 0.3);
    for (const g of [-1, 1]) bc(A, [s - 20, s - 14, m + g * 0.5 - 0.4, m + g * 0.5 + 0.4, PF + 0.62, PF + 0.78], "#8a5a33"); for (const q of [-19, -15]) bc(A, [s + q - 0.12, s + q + 0.12, m - 0.8, m + 0.8, PF, PF + 0.62], "#6b7075", "metal");
    if (k > 0) hs(A, "pfad", s - 9, m, 7.1, 2.3, 5.4, "ns", "#ddd");
  }
  bx(A, [118, 128, m - 2, m + 2, PF, PF + 4], { e: "shops", w: "shops", n: "stoneW", s: "stoneW", t: "stoneW" }, { ph: k * 0.25 }); bx(A, [64, 68.5, m - 2, m + 2, PF, 13.4], { n: "glassW", s: "glassW", e: "stoneW", w: "stoneW" }); // 매점, 승강기
  if (k === 2) { for (const u of range(u0 + 2.6, u1 - 2.6, 1.95)) bc(A, [97, 100, u - 0.25, u + 0.25, PF, PF + 1.7], "#c4c9cc", "metal", "nsewt"); hs(A, "pf5", 98.5, m, 7.7, 1.5, 8, "ns"); } // 고속열차 승강장 문
});
// 선로 옆 벽과 위 천장
for (const [u, g] of [[TW, "e"], [TE, "w"]]) bx(A, [-100, 345, g === "e" ? u - 1 : u, g === "e" ? u : u + 1, 0, 13.4], { [g]: "stoneW", n: "conc", s: "conc" });
for (const [a, b] of [[-100, HALL.s0], [HALL.s1, 345]]) bx(A, [a, b, TW, TE, 13.4, 13.9], { b: "ceilD" });
for (const s of range(-96, 340, 24)) if (!inSt(s, 2)) bc(A, [s - 0.6, s + 0.6, TW, TE, 11.8, 13.4], "#4a4c50", "paint", "nsb");

// ════ 2. 3층 맞이방 ════
{
  const { s0, g: G, s1, u0, u1, p0, p1, HC } = HALL, wall = (s, a, b, y0, y1, f, m) => wallT(A, m, P, s, a, b, y0, y1, f), side = (u, a, b, y0, y1, f, m) => A.sweep(m, P, a, b, f > 0 ? [[u, y0], [u, y1]] : [[u, y1], [u, y0]], { closed: false, tv: (i, q) => (q[1] - H3) / A.mats[m].t[1] });
  const holes = PLAT.flatMap((p) => ST.map((t) => (t.f > 0 ? [t.b + 9.5, t.t - 0.27, p.c - SW - 0.2, p.c + SW + 0.2] : [t.t + 0.27, t.b - 0.5, p.c - SW - 0.2, p.c + SW + 0.2])));
  floorH(A, P, s0, s1, u0, u1, H3, 1.6, holes, "floor", "ceilD");
  for (const p of PLAT) for (const t of ST) { const s = t.f > 0 ? t.b + 9.4 : t.b - 0.4; void s; }
  bx(A, [s0, s1, u0, u1, HC, HC + 1], { b: "ceilH" }); for (const [a, b] of [[-14.4, -13.5]]) bx(A, [a, b, u0 + 2, u1 - 2, H3, H3 + 0.03], { t: "dots" });
  for (const u of range(-46, 114, 20)) bc(A, [s0 + 1, G - 3, u - 0.6, u + 0.6, H3, H3 + 0.02], "#4a4b4e", "paint", "t"); for (const u of [2, 26, 50, 74]) { bx(A, [G + 3, s1 - 2, u - 0.45, u + 0.45, H3, H3 + 0.03], { t: "dots" }); }
  // 남쪽 벽: 정원으로 나가는 문(u 26~38)과 유리창, 가게
  const doors = (s, a0, b0, cs, f) => { let a = a0; for (const c of [...cs, null]) { const b = c === null ? b0 : c - 2.7; if (b > a) wall(s, a, b, H3, H3 + 7, f, "glassW"); if (c !== null) { for (const e of [c - 2.7, c + 2.7]) bc(A, [s - 0.25, s + 0.25, e - 0.2, e + 0.2, H3, H3 + 7], "#b9bdbf", "metal", "nsew"); a = c + 2.7; } } wall(s, a0, b0, H3 + 7, HC, f, "stoneW"); };
  doors(s0 + 0.3, -4, 76, [28, 36], 1); wall(s0 + 0.3, u0, -4, H3, H3 + 7, 1, "shops"); wall(s0 + 0.3, u0, -4, H3 + 7, HC, 1, "stoneW"); wall(s0 + 0.3, 76, u1, H3, H3 + 7, 1, "shops"); wall(s0 + 0.3, 76, u1, H3 + 7, HC, 1, "stoneW");
  let si = 0; for (const u of [...range(u0 + 8, -12, 10), ...range(84, u1 - 8, 10)]) sg(A, "shop" + ((si++ % 6) + 1), s0 + 0.3, u, H3 + 5.6, 1.35, 7.4, "n", 0.06);
  // 동·서 문
  for (const [u, f, k] of [[u0, 1, "ent1"], [u1, -1, "ent3"]]) { let a = s0; for (const c of [-19, -8, null]) { const b = c === null ? 22 : c - 2.7, e = c === null ? 0 : 1; side(u + f * 0.2, a, Math.min(b, c === null ? 1 : b), H3, H3 + 7, f, "glassW"); if (e) { for (const q of [c - 2.7, c + 2.7]) bc(A, [q - 0.2, q + 0.2, u - 0.3, u + 0.5 * f + 0.3, H3, H3 + 7], "#b9bdbf", "metal", "nsew"); a = c + 2.7; } } side(u + f * 0.2, s0, 1, H3 + 7, HC, f, "stoneW"); sg(A, k, -13.5, u + f * 0.3, H3 + 7.1, 1.75, 9.1, f > 0 ? "e" : "w", 0.1); }
  // 개찰구 줄: 서쪽 매표소, 가운데 개찰구, 동쪽 가게
  wall(G, u0, p0, H3, HC, -1, "stoneW"); wall(G, p1, u1, H3, H3 + 7, -1, "shops"); wall(G, p1, u1, H3 + 7, HC, -1, "stoneW"); for (const u of range(p1 + 6, u1 - 6, 10)) sg(A, "shop" + ((si++ % 6) + 1), G, u, H3 + 5.6, 1.35, 7.4, "s", 0.06);
  bc(A, [G - 1.6, G, -56, -27, H3, H3 + 1.6], "#8d9092"); sg(A, "counter", G - 1.65, -41.5, H3 + 0.4, 4.35, 29, "s"); sg(A, "ticket", G - 0.1, -41.5, H3 + 5.2, 2.2, 28, "s", 0.2); 
  bc(A, [G - 0.8, G + 0.8, p0, p1, H3 + 6.6, HC], NAVYC); for (const f of ["n", "s"]) sg(A, "gate", G, 27, H3 + 6.9, 2.1, 22.6, f, 0.9); for (const u of [-6, 60]) sg(A, "board", G - 0.85, u, H3 + 6.4, 2.3, 2.76, "s");
  for (let u = p0 + 3; u <= p1 - 2; u += 3.3) { bc(A, [G - 1.7, G + 1.7, u - 0.28, u + 0.28, H3, H3 + 1.7], "#c4c9cc", "metal", "nsewt"); bc(A, [G - 0.6, G + 0.6, u - 0.3, u + 0.3, H3 + 1.7, H3 + 1.78], "#0052a4"); }
  // 개찰구 안: 서·동·북쪽 벽, 광고판
  side(p0, G, s1, H3, HC, 1, "stoneW"); side(p1, G, s1, H3, HC, -1, "stoneW"); wall(s1, p0, p1, H3, HC, -1, "stoneW"); [-16, 2, 20, 38, 56, 70].forEach((u, i) => sg(A, "ad" + (i + 1), s1 - 0.2, u, H3 + 2, 5.6, 11.6, "s", 0.1)); for (const [u, f, k] of [[p0, "e", 2], [p1, "w", 5]]) sg(A, "ad" + k, 24, u + (f === "e" ? 0.1 : -0.1), H3 + 2, 5.6, 11.6, f, 0.1);
  for (const u of [-34, 98]) { sg(A, "ledad", s0 + 2, u, H3 + 1, 0.1, 0.1, "n"); }
  for (const u of range(-40, 110, 25)) A.cyl("paint", at(-20.5, u), H3, HC, 1.1, 1.1, { n: 12, col: "#e4e2db" }); for (const u of [-28, 10, 47, 84]) { bc(A, [-7.7, -6.3, u - 3.6, u + 3.6, H3 + 0.72, H3 + 0.95], "#8c4f2b"); for (const e of [-2.8, 2.8]) bc(A, [-7.5, -6.5, u + e - 0.12, u + e + 0.12, H3, H3 + 0.72], "#8d9296", "metal", "nsew"); }
  bc(A, [-11.6, -11.2, 88.8, 97.2, H3 + 1.4, H3 + 7.4], "#1a1a1c"); for (const f of ["n", "s"]) sg(A, "ledad", -11.4, 93, H3 + 1.6, 5.6, 7.85, f, 0.25);
}
// ════ 3. 유리 역사 겉모습(맞이방 위 사무실·전시관) ════
const BT = 47; // 유리벽 꼭대기
{
  const { s0, u0, u1, HC } = HALL, N0 = 22;
  // 서쪽(광장)·동쪽(3번 출구) 유리벽: 문 위로 유리, 문 자리 북쪽은 유리벽이 바닥까지
  bx(A, [s0, N0, u0, u0 + 0.6, HC - 1.2, BT], { w: "glassT", b: "panelW" }); bx(A, [1, N0, u0, u0 + 0.6, H3, HC - 1.2], { w: "glassT", s: "panelW" }); bx(A, [s0, N0, u0, u0 + 0.6, 0, 13.4], { w: "granD" });
  bx(A, [s0, N0, u1 - 0.6, u1, HC - 1.2, BT], { e: "glassT", b: "panelW" }); bx(A, [1, N0, u1 - 0.6, u1, H3, HC - 1.2], { e: "glassT", s: "panelW" });
  // 남쪽(정원) 유리벽: 가운데는 가로 차양, 유리 계단탑 두 개
  bx(A, [s0 - 0.4, s0, u0, u1, HC - 1.4, BT], { s: "glassT", b: "panelW", e: "glassT", w: "glassT" }); bx(A, [s0 - 0.9, s0 - 0.4, 30, 108, HC + 1, 40], { s: "glassF", t: "panelW", b: "panelW" }); for (let i = 0; i < 4; i++) bc(A, [s0 - 2.6, s0 - 0.8, 32, 106, 25.6 + i * 3.4, 25.9 + i * 3.4], "#d9dddb", "metal");
  for (const u of [-30, 14]) bx(A, [s0 - 5, s0, u, u + 11, H3, 43], { s: "glassW", e: "glassW", w: "glassW", t: "panelW" });
  bx(A, [s0, N0, u0, u1, BT - 0.4, BT], { t: "roofG" }); bx(A, [N0 - 0.5, N0, u0, u1, 13.4, BT], { n: "panelL" }); for (const [a, b] of [[-46, 0], [70, 108]]) bx(A, [-17, 14, a, b, BT, BT + 6], "panelW", { t: "roofG" }); bx(A, [-12, 10, 16, 44, BT, BT + 3], "panelW", { t: "hvac" });
  for (const u of [u0 + 1.8, u1 - 1.8]) A.cyl("panelW", at(s0 + 2, u), H3, HC - 1, 1.7, 1.7, { n: 14 }); // 모서리 둥근 기둥
  // 떠 있는 격자 지붕: 테두리만 있는 'ㅁ'자 띠(폭 18)가 바깥으로 갈수록 올라간다 + 밑의 트러스
  const oS = -38, oN = 26, oW = -74, oE = 138, iS = -20, iN = 14, iW = -48, iE = 112, yo = 58, yi = 49.5, C = X(0, 32, 0), ring = [[[oS, oW], [oS, oE], [iS, iE], [iS, iW]], [[oS, oE], [oN, oE], [iN, iE], [iS, iE]], [[oS, oW], [oN, oW], [iN, iW], [iS, iW]]], col = "#8f8a80";
  for (const q of ring) { const L = Math.hypot(q[1][0] - q[0][0], q[1][1] - q[0][1]), W0 = 20; A.quad("lattice", X(...q[0], yo), X(...q[1], yo), X(...q[2], yi), X(...q[3], yi), [[0, 0], [L / 15, 0], [(L - 18) / 15, W0 / 15], [18 / 15, W0 / 15]]); const n = Math.max(2, Math.round(L / 17)); for (let i = 0; i <= n; i++) { const t = i / n, m = (a, b, y) => X(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, y), o = m(q[0], q[1], yo - 0.3), e = m(q[3], q[2], yi - 0.3), f = [e[0], BT, e[2]], h = [o[0] + (e[0] - o[0]) * 0.55, yo - 5, o[2] + (e[2] - o[2]) * 0.55]; A.bar("metal", o, e, 0.7, 0.7, col); A.bar("metal", f, h, 0.55, 0.55, col); A.bar("metal", e, f, 0.6, 0.6, col); if (i < n) { const t2 = (i + 0.5) / n, o2 = X(q[0][0] + (q[1][0] - q[0][0]) * t2, q[0][1] + (q[1][1] - q[0][1]) * t2, yo - 0.3); A.bar("metal", h, o2, 0.45, 0.45, col); } } A.bar("metal", X(...q[0], yo), X(...q[1], yo), 0.9, 0.9, col); A.bar("metal", X(...q[3], yi), X(...q[2], yi), 0.7, 0.7, col); } void C;
  sg(A, "ysW", -3, u0 - 0.1, 35.5, 8.6, 22.9, "w", 0.5); sg(A, "ysE", -3, u1 + 0.1, 35.5, 8.6, 22.9, "e", 0.5); 
  sg(A, "ent3", -13.5, u1 + 0.3, HC - 1.1, 1.85, 9.7, "e", 0.2); sg(A, "ent1", -13.5, u0 - 0.3, HC - 1.1, 1.85, 9.7, "w", 0.2);
}
// ════ 4. 위 정원(선로 위 덮개 공원)과 광장 쪽 발코니 ════
{
  const G0 = -100, G1 = HALL.s0, W0 = -80, W1 = 125; // 남북, 서동
  bx(A, [G0, G1, -50, W1, 13.4, H3], { t: "pave", s: "conc", w: "conc", e: "conc" }); bx(A, [-62, 22, W0, -50, 13.4, H3], { t: "pave", s: "conc", w: "conc", b: "conc", n: "conc" });
  bx(A, [G0, -62, -50, TW - 1, 0, 13.4], { w: "granD", s: "granD" }); bx(A, [-62, 22, W0 + 0.5, TW - 1, 0, 13.4], { s: "granD", w: "granD", n: "granD" }); bx(A, [G0, 345, TE + 1, 126, 0, 13.4], { s: "granD", n: "granD" });
  fence(A, P, G0 + 0.4, G1, -49.6, H3, 1.9, "#8f979c"); A.sweep("clear", P, -62, -36.2, [[W0 + 0.4, H3 + 0.2], [W0 + 0.4, H3 + 1.8]], { closed: false, col: "#bfe0da" }); fence(A, P, -61.6, -36.2, W0 + 0.4, H3, 1.9, "#8f979c"); fence(A, P, 18.2, 22, W0 + 0.4, H3, 1.9, "#8f979c"); 
  for (const [a, b, s] of [[-49.6, 165, G0 + 0.4], [W0 + 0.4, -49.6, -61.6]]) { const PP = { straight: true, P: (v, w) => at(s, v), dir: () => R }; fence(A, PP, a, b, 0, H3, 1.9, "#8f979c"); }
  bc(A, [G0 + 0.05, G0 + 0.35, TW, TE, H3, H3 + 3.4], "#5f7f73", "metal"); // 선로 쪽 초록 가림막
  // 화단: 가운데 벽돌 길, 둘레 잔디와 낮은 나무
  bc(A, [-98, -34, 26, 40, H3, H3 + 0.03], "#b08a72", "paint", "t"); const bed = (s0, s1, u0, u1) => { bx(A, [s0, s1, u0, u1, H3, H3 + 0.7], { n: "stoneW", s: "stoneW", e: "stoneW", w: "stoneW", t: "plant" }); };
  for (const [a, b, c, d] of [[-94, -68, -44, -22], [-62, -42, -44, -22], [-94, -70, -14, 18], [-62, -42, 0, 18], [-94, -70, 48, 74], [-62, -42, 48, 66], [-94, -68, 82, 116], [-62, -42, 82, 110]]) bed(a, b, c, d);
  for (const [s, u, h] of [[-84, -34, 8], [-52, -32, 7], [-80, 4, 8], [-54, 10, 6], [-82, 62, 8], [-52, 56, 7], [-84, 100, 9], [-52, 98, 7]]) { A.cyl("wood", at(s, u), H3, H3 + h * 0.55, 0.28, 0.2, { n: 6 }); A.cyl("plant", at(s, u), H3 + h * 0.45, H3 + h * 0.8, 2.3, 1.8, { n: 8 }); A.cyl("plant", at(s, u), H3 + h * 0.8, H3 + h, 1.8, 0.3, { n: 8 }); }
  for (const [s, u] of [[-66, -8], [-66, 44], [-66, 78], [-40, 20], [-40, 46]]) { bc(A, [s - 0.6, s + 0.6, u - 3, u + 3, H3 + 0.7, H3 + 0.9], "#8a5a33"); for (const q of [-2.4, 2.4]) bc(A, [s - 0.5, s + 0.5, u + q - 0.1, u + q + 0.1, H3, H3 + 0.7], "#6b7075", "metal"); }
}
// ════ 5. 백화점 ════
const TOP = 72;
{
  const [S0, S1, U0, U1] = [30, 222, -75, 122], lo = 13.4;
  bx(A, [22, 30, HALL.u0, HALL.u1, HALL.HC, 30], { w: "panelL", e: "panelL", t: "roofG" }); bx(A, [22, 30, HALL.u0, TW - 1, 0, HALL.HC], { w: "granD" }); bx(A, [22, 30, HALL.p1, HALL.u1, H3, HALL.HC], { e: "panelL" });
  // 남·북 벽, 선로 위 몸통 바닥
  bx(A, [S0, S1, U0, U1, 25, TOP - 8], { s: "panelL" }); bx(A, [S0, S1, U0, U1, 0.1, TOP - 8], { n: null }); bx(A, [S1 - 0.2, S1, U0, U1, lo, TOP - 8], { n: "panelL" }); bx(A, [S1 - 0.2, S1, U0, TW - 1, 0, lo], { n: "granD" }); bx(A, [S0, S0 + 0.2, U0, TW - 1, 0, 25], { s: "granD" });
  // 서쪽 면: 양쪽 흰 판 탑 + 어두운 살창 + 옅은 유리 + 옥상 정원과 흰 보
  for (const [a, b] of [[S0, 62], [190, S1]]) { bx(A, [a, b, U0, U0 + 24, 0, TOP], all("panelL"), { t: "roofG" }); }
  for (const [a, b] of [[62, 69], [183, 190]]) bx(A, [a, b, U0 + 2, U0 + 24, 0, TOP - 8], { w: "louverD" });
  bx(A, [69, 183, U0 + 1.5, U0 + 24, 14, 54], { w: "glassL", n: "panelL", s: "panelL", t: "plant", b: "panelL" }); bx(A, [69, 183, U0 + 16, U0 + 24, 54, 66], { w: "glassT" });
  bx(A, [62, 190, U0, U0 + 5, TOP - 7, TOP], "panelL"); for (const s of range(70, 182, 16)) { bc(A, [s - 0.7, s + 0.7, U0 + 0.6, U0 + 2.2, 54, TOP - 7], "#dfe4ea"); bc(A, [s - 0.6, s + 0.6, U0 + 5, U0 + 24, TOP - 5.4, TOP - 4], "#dfe4ea"); }
  for (const s of range(76, 178, 12.6)) { A.cyl("plant", at(s, U0 + 4), 54, 58.4, 1.8, 1.2, { n: 7 }); }
  bx(A, [S0, S1, U0 + 24, U1 - 2, TOP - 8.4, TOP - 8], { t: "green" }); for (const [a, b, c, d, y, m] of [[60, 190, 14, 46, 70, "roofG"], [70, 96, -34, -10, 68, "roofG"], [150, 186, -46, 0, 67, "hvac"]]) bx(A, [a, b, c, d, TOP - 8, y], "panelW", { t: m }); A.cyl("panelW", at(122, -22), TOP - 8, 70, 17, 17, { n: 28, tu: 11, cap: true });
  for (const [a, b, c, d] of [[34, 62, U0, U0 + 24], [194, S1, U0, U0 + 24], [34, 60, U1 - 28, U1], [192, S1, U1 - 26, U1]]) bx(A, [a, b, c, d, TOP, TOP + 9], "louverG", { t: "roofG" });
  // 동쪽 면(데크 쪽)
  for (const [a, b] of [[S0, 58], [192, S1]]) bx(A, [a, b, U1 - 28, U1, H3, TOP], all("panelL"), { t: "roofG" }); bx(A, [58, 192, U1 - 6, U1, TOP - 7, TOP], "panelL");
  for (const [a, b] of [[58, 66], [184, 192]]) bx(A, [a, b, U1 - 6, U1 - 2, H3 + 11, TOP - 7], { e: "louverD" }); bx(A, [66, 184, U1 - 6, U1 - 2.2, TOP - 13, TOP - 7], { e: "louverD" });
  bx(A, [66, 184, U1 - 6, U1 - 0.6, H3 + 11, TOP - 13], { e: "glassL", t: "panelL", b: "panelL", n: "panelL", s: "panelL" }); bx(A, [58, 192, U1 - 6, U1 - 1.4, H3, H3 + 11], { e: "panelL" });
  for (const [a, b] of [[78, 96], [140, 162]]) { bx(A, [a, b, U1 - 1.5, U1 - 1.2, H3, H3 + 5.4], { e: "glassW" }); bx(A, [a - 1, b + 1, U1 - 1.4, U1 + 2.4, H3 + 5.6, H3 + 6.2], "panelW"); sg(A, "martE", (a + b) / 2, U1 - 1.3, H3 + 6.7, 2.5, 11.7, "e", 0.2); } for (const s of [106, 114, 122, 130]) bx(A, [s, s + 5, U1 - 1.5, U1 - 1.2, H3 + 6.8, H3 + 9.6], { e: "louver" });
  sg(A, "lotteW", 46, U0, 64.6, 4.4, 25.6, "w", 0.4); sg(A, "banner", 206, U0, 30, 19, 12, "w", 0.4); sg(A, "connect", 49, U1, 65, 4.2, 26.9, "e", 0.4); sg(A, "lotteE", 200, U1, 65, 4.4, 25.6, "e", 0.4); sg(A, "bigad", 207, U1, 36, 17, 17, "e", 0.4);
}
// ════ 6. 주차 건물 ════
{
  const S0 = 235, S1 = 345, U0 = -60, U1 = 120, RR = 62, Y0 = 0, Y1 = 66.8, ycl = 22.4; // 북서쪽 모서리가 크게 둥글다
  bx(A, [S0, S1, U1 - 0.3, U1, ycl, Y1], { e: "parkN" }); bx(A, [S1 - 0.3, S1, U0 + RR, U1, ycl, Y1], { n: "parkN" }); bx(A, [S1 - 0.3, S1, U0 + RR, U1, 13.4, ycl], { n: "panelL" }); bx(A, [S0, S1 - RR, U0, U0 + 0.3, Y0, Y1], { w: "parkW" }); bx(A, [S0, S0 + 0.3, U0, U1, 13.4, Y1], { s: "parkW" }); bx(A, [S0, S0 + 0.3, U0, TW - 1, 0, 13.4], { s: "granD" }); bx(A, [S1 - 0.3, S1, U0 + RR, TW - 1, 0, 13.4], { n: "granD" });
  { const n = 16, q = (i, y) => { const a = ((i / n) * Math.PI) / 2; return X(S1 - RR + Math.sin(a) * RR, U0 + RR - Math.cos(a) * RR, y); }, w = (Math.PI * RR) / 2 / n; for (let i = 0; i < n; i++) { const m = i < 5 ? "parkW" : "parkN", t = mats[m].t; A.out(m, [q(i, ycl), q(i + 1, ycl), q(i + 1, Y1), q(i, Y1)], X(S1 - RR, U0 + RR, 40), null, [[(i * w) / t[0], 0], [((i + 1) * w) / t[0], 0], [((i + 1) * w) / t[0], (Y1 - ycl) / t[1]], [(i * w) / t[0], (Y1 - ycl) / t[1]]]); A.out("panelL", [q(i, 0), q(i + 1, 0), q(i + 1, ycl), q(i, ycl)], X(S1 - RR, U0 + RR, 10), null, [[(i * w) / 15, 0], [((i + 1) * w) / 15, 0], [((i + 1) * w) / 15, 1.3], [(i * w) / 15, 1.3]]); }
    const pts = [[S0, U0], [S1 - RR, U0], ...range(1, n - 1, 1).map((i) => { const a = ((i / n) * Math.PI) / 2; return [S1 - RR + Math.sin(a) * RR, U0 + RR - Math.cos(a) * RR]; }), [S1, U0 + RR], [S1, U1], [S0, U1]].map((p) => at(...p)); poly(A, "conc", pts, Y1 - 1.2, "#d8d6d0"); }
  // 1층(데크 높이) 어두운 주차장과 흰 기둥
  bx(A, [S0, S1, U1 - 14, U1 - 13.6, H3, ycl], { e: "ceilD" }); bx(A, [S0, S1, U1 - 14, U1, H3 - 0.4, H3], { t: "asphalt" }); bx(A, [S0, S1, U1 - 14, U1, ycl - 0.3, ycl], { b: "ceilD" }); for (const s of range(S0 + 2, S1 - 2, 15)) bx(A, [s - 1.5, s + 1.5, U1 - 3, U1 - 0.1, H3, ycl], "panelW", { t: null }); sg(A, "valet", 300, U1, ycl + 0.2, 1.9, 15.2, "e", 0.15);
  for (const [a, b, c, d, h] of [[S0, 252, U0 + 8, U0 + 26, 9], [S0, 246, 30, 60, 8], [300, 330, 44, 58, 6], [S1 - 14, S1 - 1, 104, 119, 5]]) bx(A, [a, b, c, d, Y1 - 1.2, Y1 + h], "panelL", { t: "roofG" });
  for (const u of [-24, 6, 70, 92]) for (let s = 258; s < 334; s += 4.4) if (RND() < 0.42 && !(u < 0 && s > 316)) car(A, at(s, u), R, Y1 - 1.15); sg(A, "park", 268, U0, 42, 17.4, 16, "w", 0.4);
}
// ════ 7. 동쪽 데크(차 세우는 길, 3번 출구 앞) ════
{
  const a = -100, b = 345, w0 = 122, w1 = 166; bx(A, [a, b, w0, w1, H3 - 1.6, H3], { t: "asphalt", b: "conc", e: "conc", s: "conc", n: "conc" }); bx(A, [a, b, 122.1, 131, H3, H3 + 0.25], { t: "pave", e: "conc", n: "conc", s: "conc" }); fence(A, P, a + 0.4, b - 0.4, w1 - 0.4, H3, 2.6, "#3a3d40", { d: 6, bars: 5 }); fence(A, P, 60, b - 8, 131, H3 + 0.2, 1.3, "#dfe3e6", { d: 5, bars: 2 }); { const PP = { straight: true, P: (v) => at(b - 0.4, v), dir: () => R }; fence(A, PP, w0, w1, 0, H3, 2.6, "#3a3d40", { bars: 5 }); }
  for (const s of range(a + 6, b - 6, 24)) for (const u of [140, 163]) A.cyl("conc", at(s, u), 0, H3 - 1.6, 1.1, 1.1, { n: 8 }); bx(A, [a, b, w1 - 1, w1 - 0.6, 0, 3], { e: "conc", w: "conc" });
  const f = [D[0] * 0.75 - R[0] * 0.66, D[1] * 0.75 - R[1] * 0.66], fl = Math.hypot(...f), g = f.map((v) => v / fl); for (let s = a + 14; s < 215; s += 5.6) { A.bar("paint", L3([at(s, 151)[0] - g[0] * 4.6, at(s, 151)[1] - g[1] * 4.6], H3 + 0.04), L3([at(s, 151)[0] + g[0] * 4.6, at(s, 151)[1] + g[1] * 4.6], H3 + 0.04), 0.16, 0.05, "#eceae4"); if (RND() < 0.62) car(A, at(s + 2.8, 151), g, H3); }
  bc(A, [a + 4, b - 6, 141, 141.3, H3, H3 + 0.03], "#e2b13a", "paint", "t"); for (const s of range(-86, 330, 52)) { A.bar("metal", X(s, 131.6, H3), X(s, 131.6, H3 + 13), 0.35, 0.35, "#c9cfd4"); A.bar("metal", X(s, 131.6, H3 + 13), X(s, 137, H3 + 13.6), 0.25, 0.25, "#c9cfd4"); bc(A, [s - 0.4, s + 0.4, 136, 138.6, H3 + 13.4, H3 + 13.8], "#3a3d40"); }
  for (let s = -96; s < -26; s += 7) { for (const u of [123.4, 130]) A.bar("metal", X(s, u, H3 + 0.2), X(s, u, H3 + 4.6), 0.16, 0.16, "#cfd3d6"); } { const pr = [[130.8, H3 + 4.4], [129, H3 + 5.4], [126.7, H3 + 5.8], [124.4, H3 + 5.4], [122.6, H3 + 4.4]]; A.sweep("clear", P, -97, -25, pr, { closed: false, col: "#d8c9b4" }); for (let s = -96; s < -26; s += 7) for (let i = 1; i < pr.length; i++) A.bar("metal", X(s, pr[i - 1][0], pr[i - 1][1]), X(s, pr[i][0], pr[i][1]), 0.12, 0.12, "#cfd3d6"); } // 둥근 비 가림 통로
  for (const s of [6, 14, 64, 72, 100, 108, 170]) { A.cyl("wood", at(s, 126.5), H3 + 0.2, H3 + 1.3, 1.2, 1.3, { n: 10 }); A.cyl("plant", at(s, 126.5), H3 + 1.3, H3 + 2.8, 1.6, 1, { n: 8, cap: true }); }
}
// ════ 8. 광장 쪽 ════
const B = new Model(mats);
{
  // 큰 계단과 에스컬레이터, 초록 유리 지붕
  stair(B, PU, -118, 0.14, -80, H3, -8, 36, { rail: false, col: "#a7a5a2" }); for (const w of [-7.8, 7, 21, 35.8]) { B.bar("metal", X(-w, -118, 1.9), X(-w, -80, H3 + 1.7), 0.2, 0.2, "#c9cdd0"); for (let i = 0; i <= 5; i++) { const t = i / 5; B.bar("metal", X(-w, -118 + 38 * t, 0.14 + 14.86 * t), X(-w, -118 + 38 * t, 1.8 + 14.86 * t), 0.14, 0.14, "#c9cdd0"); } }
  for (const [a, b] of [[-12.6, -9.4], [-17, -13.8]]) stair(B, PU, -118, 0.14, -80, H3, a, b, { esc: true }); bx(B, [-37, -36, -118, -80, 0, 1.4], "granD"); bx(B, [17.6, 24, -118, -80, 0, H3 + 1], { w: "granD", s: "granD", t: "granD", n: "granD", e: "granD" });
  { const n = 7, y = (t) => 8.6 + 15 * t; for (let i = 0; i < n; i++) { const t0 = i / n, t1 = (i + 0.93) / n, u = (t) => -122 + 58 * t, h = y(t0) + 1.2; B.quad("clear", X(-34, u(t0), h), X(20, u(t0), h), X(20, u(t1), h + 0.9), X(-34, u(t1), h + 0.9), null, "#7fc8a9"); for (const s of [-34, -16, 2, 20]) B.bar("metal", X(s, u(t0), h - 0.2), X(s, u(t1), h + 0.7), 0.3, 0.3, "#9fb0aa"); for (const t of [t0, t1]) B.bar("metal", X(-34, u(t), h + (t === t0 ? -0.1 : 0.8)), X(20, u(t), h + (t === t0 ? -0.1 : 0.8)), 0.3, 0.4, "#9fb0aa"); } for (const s of [-35.5, 9]) for (const t of [0.05, 0.38, 0.72]) B.bar("metal", X(s, -122 + 58 * t, 0), X(s, -122 + 58 * t, y(t) + 1.2), 0.6, 0.6, "#a9b2af"); }
  // 화강석 아랫단(백화점 앞 휜 벽) — 아래는 금빛, 위는 회색 돌, 지붕은 작은 정원
  const C = [[24, -80], [24, -118], [40, -123], [60, -126], [80, -126], [100, -123.5], [120, -117], [140, -107], [158, -96], [174, -85], [186, -75.2]], cu = [0]; C.forEach((p, i) => i && cu.push(cu[i - 1] + Math.hypot(p[0] - C[i - 1][0], p[1] - C[i - 1][1]))); const cen = X(90, -80, 8);
  for (let i = 1; i < C.length; i++) { const [a, b] = [C[i - 1], C[i]], gold = b[0] < 145 && i > 1, f = (m, y0, y1, k = 1) => { const t = mats[m].t; const q = (p, y) => X(p[0], p[1] - (k ? 0 : -1), y); B.out(m, [q(a, y0), q(b, y0), q(b, y1), q(a, y1)], cen, null, [[cu[i - 1] / t[0], y0 / t[1]], [cu[i] / t[0], y0 / t[1]], [cu[i] / t[0], y1 / t[1]], [cu[i - 1] / t[0], y1 / t[1]]]); }; if (gold) f("gold", 0, 9.2, 0); f("granD", gold ? 9.2 : 0, 21); if (gold) B.quad("gold", X(a[0], a[1], 9.2), X(a[0], a[1] + 1, 9.2), X(b[0], b[1] + 1, 9.2), X(b[0], b[1], 9.2)); }
  poly(B, "plant", [...C, [186, -74], [24, -74]].map((p) => at(...p)), 20.6); for (const [s, u] of [[34, -112], [52, -118], [72, -119], [92, -117], [112, -110], [132, -101], [150, -91]]) { B.cyl("plant", at(s, u), 20.6, 24.4, 1.7, 0.4, { n: 7 }); } for (const [i, t] of [[3, 0.5], [5, 0.4], [6, 0.6]]) { const a = C[i], b = C[i + 1], s = a[0] + (b[0] - a[0]) * t, u = a[1] + (b[1] - a[1]) * t; bc(B, [s - 0.5, s + 0.5, u - 0.25, u + 0.4, 10, 20], "#a9d4cf"); }
  [[2, 0.5], [3, 0.5], [4, 0.5], [5, 0.5]].forEach(([i, t]) => { const a = C[i], b = C[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = [(b[1] - a[1]) / l, -(b[0] - a[0]) / l], c = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 1], f = [D[0] * n[0] + R[0] * n[1], D[1] * n[0] + R[1] * n[1]]; psign("gold", at(...c), f, 7.6, 1.4, 6, 0.25); });
  // 광장 바닥과 시계탑·조형물
  poly(B, "pave", PLAZA.map((p) => at(...p)), 0.12); { const c = [18, -190]; for (const r of [9, 6, 3]) for (let i = 0; i < 24; i++) { const q = (k) => X(c[0] + Math.cos((k / 24) * 6.283) * r, c[1] + Math.sin((k / 24) * 6.283) * r, 0.16); B.bar("paint", q(i), q(i + 1), 0.7, 0.05, r === 6 ? "#8a7f74" : "#d9d5cb"); } }
  { const c = at(52, -181), prof = [[0, 1.5], [3.4, 1.5], [3.6, 2.1], [7, 1.2], [9.4, 1.7], [12.2, 2.3]]; for (let i = 1; i < prof.length; i++) B.cyl("panelW", c, prof[i - 1][0], prof[i][0], prof[i - 1][1], prof[i][1], { n: 12 }); B.box("paint", c, D, 6.4, 6.4, 12.2, 13.8, { col: "#8a7d6d" }); B.box("paint", c, D, 4, 4, 14.4, 18.6, { col: "#5a4a40" }); for (const f of [F.n, F.s, F.e, F.w]) B.sign("sign", [c[0] + f[0] * 2.05, c[1] + f[1] * 2.05], f, 3.6, 14.7, 18.3, SG.clock, { both: false }); }
  { const q = [[0, 0, 0], [4, 1, 5], [9, 0, 9.5], [14, 2, 5.5], [17, 1, 0.5], [12, 5, 2], [7, 5, 4.5], [3, 5, 1.2]], v = q.map(([a, b, y]) => X(22 + a * 0.9, -162 + b * 1.2, y + 0.2)); for (const f of [[0, 1, 6, 7], [1, 2, 6, 6], [2, 3, 5, 6], [3, 4, 5, 5]]) B.out("crystal", f.map((i) => v[i]), X(30, -150, 0), null, [[0, 0], [1, 0], [1, 1], [0, 1]]); for (let i = 0; i < 5; i++) B.bar("metal", v[i], v[(i + 1) % 5], 0.25, 0.25, "#d4d8da"); for (let i = 0; i < 22; i++) { const t = i / 21, a = v[0].map((p, k) => p + (v[2][k] - p) * t), b = v[7].map((p, k) => p + (v[5][k] - p) * t); B.bar("metal", a, b, 0.12, 0.12, "#6b7074"); } }
  for (let i = 0; i < 12; i++) bc(B, [22 + i * 1.7, 22.8 + i * 1.7, -146, -144.8, 0, 5 + (i % 3)], i % 2 ? "#27304a" : "#1c1d20"); // 검은 기둥 줄
  for (const [s, u, r] of [[-30, -190, 5], [-8, -150, 4], [40, -150, 4], [-46, -140, 5], [0, -174, 3.4]]) bush(B, ell([s, u], r, r * 0.8, 10), 1); for (const [s, u] of [[-20, -132], [-50, -170], [30, -134], [60, -140]]) { bc(B, [s - 3, s + 3, u - 0.5, u + 0.5, 0.75, 0.95], "#8a5a33"); for (const q of [-2.4, 2.4]) bc(B, [s + q - 0.12, s + q + 0.12, u - 0.45, u + 0.45, 0.1, 0.75], "#6b7075", "metal"); }
  // 택시 타는 곳: 아스팔트 차로와 흰 지붕 승강장 두 줄
  poly(B, "asphalt", [[128, -178], [66, -192], [64, -150], [70, -133], [104, -131], [130, -124], [150, -114], [150, -130]].map((p) => at(...p)), 0.17);
  for (const [u, s0, s1] of [[-158, 74, 118], [-143, 76, 126]]) { bx(B, [s0, s1, u - 1.8, u + 1.8, 0.1, 0.5], { n: "conc", s: "conc", e: "conc", w: "conc", t: "pave" }); for (const s of range(s0 + 5, s1 - 5, 9)) { bc(B, [s - 0.2, s + 0.2, u + 0.6, u + 1.5, 0.5, 6.4], "#e9ecee"); B.quad("paint", X(s - 0.2, u + 1.2, 5), X(s - 0.2, u - 2.6, 4.7), X(s + 0.2, u - 2.6, 4.7), X(s + 0.2, u + 1.2, 5), null, "#e9ecee"); } bc(B, [s0 + 3, s1 - 3, u - 2.8, u + 1.2, 4.6, 4.8], "#dfe5e8"); bx(B, [s0 + 6, s1 - 6, u + 1, u + 1.1, 0.9, 3.6], { e: "glassW", w: "glassW" }); sg(B, "taxi", s0 + 9, u - 2.8, 4.7, 1.3, 5.2, "w", 0.1); }
  [["#d98b2b", -150.5, 82], ["#e4e6e6", -150.5, 90], ["#d98b2b", -150.5, 98], ["#1d1e21", -136.5, 88], ["#e4e6e6", -136.5, 96], ["#d98b2b", -165.5, 86]].forEach(([c, u, s]) => { car(B, at(s, u), D, 0.17, c); bc(B, [s - 0.5, s + 0.5, u - 0.6, u + 0.6, 2.4, 2.9], "#f4e28a"); });
}
// ════ 9. 버스 환승센터 정류장(왕산로 보도) ════
{
  const { stops } = JSON.parse(fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), "busstops.json"), "utf8"));
  for (const { s, u, a, L, y: y0 } of stops) { // 유리 지붕 긴 쉼터: 길이 L, 방향 a(라디안, 선로 방향 기준)
    const c = at(s, u), f = [D[0] * Math.cos(a) + R[0] * Math.sin(a), D[1] * Math.cos(a) + R[1] * Math.sin(a)], r = [-f[1], f[0]], g = (x, y) => [c[0] + f[0] * x + r[0] * y, c[1] + f[1] * x + r[1] * y], n = Math.round(L / 8);
    for (let i = 0; i <= n; i++) { const x = -L / 2 + (L * i) / n; B.box("metal", g(x, 1.2), f, 0.35, 0.35, y0 - 0.5, y0 + 5, { col: "#7d868b" }); B.bar("metal", L3(g(x, 1.4), y0 + 5), L3(g(x, -2.6), y0 + 5.7), 0.25, 0.3, "#7d868b"); }
    const q = (x, y, h) => L3(g(x, y), y0 + h); B.out("clear", [q(-L / 2 - 1, 1.8, 5), q(L / 2 + 1, 1.8, 5), q(L / 2 + 1, -3, 5.9), q(-L / 2 - 1, -3, 5.9)], q(0, 0, 0), "#9fd0c4"); B.box("clear", g(0, 1.5), f, L - 6, 0.12, y0 + 0.8, y0 + 4, { col: "#cfe6ea" }); B.box("paint", g(0, 0.4), f, L * 0.6, 0.9, y0 + 0.7, y0 + 0.9, { col: "#8a5a33" });
    B.box("paint", g(-L / 2 + 5, -2.6), f, 7.4, 0.3, y0 + 4.1, y0 + 5.7, { col: "#22577a" }); for (const k of [1, -1]) B.sign("sign", g(-L / 2 + 5, -2.6), [r[0] * k, r[1] * k], 7.2, y0 + 4.15, y0 + 5.65, SG.busst, { both: false, off: 0.2 });
  }
}
// ════ 10. 1호선 출구(유리 지붕 계단 입구). 지하철 타기 창이 여기서만 뜨게 따로 둔다. 가운데가 원점 ════
const exitM = (n) => { const E = new Model(mats), f = R, r = [-f[1], f[0]], g = (a, b) => [O[0] + f[0] * a + r[0] * b, O[1] + f[1] * a + r[1] * b], q = (a, b, y) => L3(g(a, b), y);
  for (const s of [-1, 1]) { E.box("granD", g(0, s * 3.6), f, 15, 0.7, 0, 1.6); E.box("clear", g(0, s * 3.6), f, 15, 0.12, 1.6, 5, { col: "#bfe0da" }); } E.box("granD", g(7.6, 0), f, 0.7, 7.9, 0, 1.6); E.box("clear", g(7.6, 0), f, 0.12, 7.2, 1.6, 4.4, { col: "#bfe0da" });
  for (const a of [-7, 0, 7]) { const h = 6.4 - (a + 7) * 0.12; for (const s of [-1, 1]) E.box("metal", g(a, s * 3.6), f, 0.3, 0.3, 0, h, { col: "#8f999d" }); E.bar("metal", q(a, -4.2, h), q(a, 4.2, h), 0.3, 0.3, "#8f999d"); } E.out("clear", [q(-9, -4.4, 6.9), q(9, -4.4, 4.7), q(9, 4.4, 4.7), q(-9, 4.4, 6.9)], q(0, 0, 0), "#9fd0c4");
  for (let i = 0; i < 8; i++) E.box("stair", g(-6 + i * 0.8, 0), f, 0.8, 6.4, 0, 0.5 - i * 0.05 > 0.1 ? 0.5 - i * 0.05 : 0.1); E.box("paint", g(4, 0), f, 6.6, 6.4, 0.05, 0.35, { col: "#17181a" }); E.box("paint", g(0.6, 0), f, 0.3, 6.4, 0.1, 4.6, { col: "#22252a" });
  E.box("paint", g(-7.6, 0), f, 0.4, 7.2, 4.6, 6.3, { col: "#f4f4f2" }); for (const k of [1, -1]) E.sign("sign", g(-7.6, 0), [f[0] * k, f[1] * k], 7, 4.7, 6.2, SG["sub" + n], { both: false, off: 0.24 }); return E; };

async function save(M, file, split) { // split = 재질마다 따로 된 물체로(간판 편집기가 이름으로 찾는다)
  const doc = new Document(), buf = doc.createBuffer(), scene = doc.createScene(file), node = doc.createNode(file.replace(/\.glb$/, "")); scene.addChild(node); doc.createExtension(EXTTextureWebP).setRequired(true); const one = doc.createMesh("cheongnyangni"), tx = {}; let tri = 0; if (!split) node.setMesh(one);
  for (const [k, g] of Object.entries(M.g)) {
    const mesh = split ? doc.createMesh(k) : one; if (split) node.addChild(doc.createNode(k).setMesh(mesh)); const m = M.mats[k], mt = doc.createMaterial(k).setRoughnessFactor(m.rough ?? 0.9).setMetallicFactor(m.metal ?? 0).setDoubleSided(!!m.two);
    if (m.tex) { tx[k] ||= doc.createTexture(m.img || k).setImage(T[m.tex].data).setMimeType("image/webp"); mt.setBaseColorTexture(tx[k]); if (m.glow) mt.setEmissiveTexture(tx[k]).setEmissiveFactor([m.glow, m.glow, m.glow]); }
    if (m.emis) mt.setEmissiveFactor(m.emis); if (m.alpha) mt.setAlphaMode("BLEND").setBaseColorFactor([1, 1, 1, m.alpha]); if (m.mask) mt.setAlphaMode("MASK").setAlphaCutoff(0.5);
    const acc = (a, t) => doc.createAccessor().setType(t).setArray(new Float32Array(a)).setBuffer(buf), pr = doc.createPrimitive().setMaterial(mt).setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint32Array(g.i)).setBuffer(buf)).setAttribute("POSITION", acc(g.p, "VEC3")).setAttribute("NORMAL", acc(g.n, "VEC3"));
    if (m.tex) pr.setAttribute("TEXCOORD_0", acc(g.u, "VEC2")); else pr.setAttribute("COLOR_0", acc(g.c, "VEC3")); mesh.addPrimitive(pr); tri += g.i.length / 3;
  }
  const io = new NodeIO().registerExtensions([EXTTextureWebP, EXTMeshoptCompression, KHRMeshQuantization]);
  // 역이 1km 가까이 돼서 자동 최적화(좌표 14비트 = 6cm 눈금)에 맡기면 바닥 줄무늬가 바닥에 파묻힌다 → 여기서 16비트(1.4cm)로 미리 압축해 둔다(자동 최적화는 이미 압축된 파일을 건너뛴다).
  // 간판 GLB와 편집기 배경은 편집기가 바로 읽어야 해서 그대로 둔다
  if (!split && M !== CTX) { await MeshoptEncoder.ready; io.registerDependencies({ "meshopt.encoder": MeshoptEncoder }); await doc.transform(meshopt({ encoder: MeshoptEncoder, level: "medium", quantizePosition: 16, quantizeTexcoord: 14 })); }
  await io.write(OUT + file, doc); console.log(file, "삼각형", tri);
}
const saveAll = async () => { await save(A, "place_청량리역_본체.glb"); await save(B, "place_청량리역_광장.glb"); await save(S, "place_청량리역_간판.glb", true); for (const n of [4, 5]) await save(exitM(n), `place_청량리역_${n}번출구.glb`); };
await saveAll(); fs.writeFileSync(path.join(OUT, "../tools/make_cheongnyangni/sign_slots.json"), JSON.stringify(SLOT)); if (process.env.CTX) await save(CTX, "../" + path.relative(path.join(OUT, ".."), process.env.CTX));
