// 용산역 통합 모델 만들기 → models/place_용산역_경부선.glb (선로 15줄·승강장 7면·3층 맞이방·민자역사 몸통)
//                        → models/place_용산역_광장.glb   (유리 원통·이마트 쪽·아이파크몰 광장 쪽·광장·구름다리·버스 주차장·주차장 경사로·드래곤시티)
//                        → models/place_용산역_간판.glb   (상표·광고 간판만 — yongsan_sign_editor.html에서 이미지를 바꿔 끼운다)
//                        → models/place_용산선_터널.glb   (효창공원앞 쪽으로 들어가는 터널 입구)
// 쓰는 법: tools/make_oksu/build_oksu.mjs와 같은 패키지를 깔고 node tools/make_yongsan/build_yongsan.mjs
import { MeshoptEncoder } from "meshoptimizer"; import { meshopt } from "@gltf-transform/functions"; import { EXTMeshoptCompression, KHRMeshQuantization } from "@gltf-transform/extensions";
import { Document, NodeIO } from "@gltf-transform/core"; import { EXTTextureWebP } from "@gltf-transform/extensions"; import * as THREE from "three";
import path from "path"; import { fileURLToPath } from "url";
import { O, D, R, at, su, Path, RAIL, PF, H3, SN, SS, PN, PSW, PSE, TRENCH, TR, byN, PLAT, uAt, BR, PLAZA, GJN, offset } from "./layout.mjs";
import { Model } from "./prim.mjs"; import { textures } from "./tex.mjs"; import { SIGNS, signPages } from "./signs.mjs"; import { RND, range, wallT, floorH, stair, fence, car, bus, CARS } from "./helpers.mjs";
const OUT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../models/"), T = await textures(), SG = T.sign.cells, mats = {};
for (const k in T) mats[k] = { tex: k, t: T[k].t, rough: 0.85 };
Object.assign(mats.sign, { glow: 0.35, rough: 0.7 }); Object.assign(mats.shops, { glow: 0.55 }); Object.assign(mats.ceilH, { glow: 0.3 }); mats.ceilP.glow = 0.16; mats.ceilD.glow = 0.5; mats.skylight.glow = 0.25; mats.skylight.two = true;
for (const k of ["glassB", "glassC", "glassW"]) Object.assign(mats[k], { rough: 0.3, metal: 0.15 }); mats.glassW.two = mats.psd.two = mats.crystal.two = true; mats.panel.rough = 0.55; mats.crystal.rough = 0.4; mats.crystal.metal = 0.35;
Object.assign(mats, { paint: { rough: 0.75 }, metal: { rough: 0.45, metal: 0.5 }, lamp: { rough: 1, emis: [1, 0.98, 0.92] }, clear: { rough: 0.15, alpha: 0.32, two: true } });
// 바꿔 끼우는 간판: 따로 모은다
const SP = await signPages(), SM = {}, SLOT = {}; SP.pages.forEach((d, i) => { T["pg" + i] = { data: d, t: [1, 1] }; SM["shopsign" + i] = { tex: "pg" + i, img: "shopsign" + i, t: [1, 1], rough: 0.7, mask: true, glow: 0.3 }; });
const S = new Model(SM), cellUV = (k) => { const [p, x, y, w, h] = SP.cell[k]; return ["shopsign" + p, [x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024]]; };
const slot = (k, w, h, x, y, z, n) => { const q = (SLOT[k] ||= { name: SIGNS[k][0], shop: SIGNS[k][1], cell: SP.cell[k], w: +w.toFixed(1), h: +h.toFixed(1), at: [] }); q.at.push([x, y, z, n[0], n[1]].map((v) => +v.toFixed(2))); };
const psign = (k, p, f, w, y0, h, off0) => { const off = Math.max(off0, 0.15); /* 자동 최적화 눈금(4cm)에도 벽에 안 파묻히게 */ const [m, c] = cellUV(k); S.sign(m, p, f, w, y0, y0 + h, c, { both: false, off }); slot(k, w, h, p[0] - O[0] + f[0] * off, y0 + h / 2, p[1] - O[1] + f[1] * off, f); };
const P = { straight: true, P: (s, u) => at(s, u), dir: () => D }, PU = { straight: true, P: (v, w) => at(-w, v), dir: () => R }; // P: 선로 방향, PU: 광장 쪽으로 나아가는 길(옆 = -s)
const X = (s, u, y) => { const q = at(s, u); return [q[0] - O[0], y, q[1] - O[1]]; }, L3 = ([x, z], y) => [x - O[0], y, z - O[1]];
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

// ════ 1. 선로·승강장·맞이방·역사 몸통 ════
const A = new Model(mats);
const UC = PLAT.map((p) => (p.w === 1 ? 64 : (p.u0 + p.u1) / 2)), SW = PLAT.map((p) => (p.w === 1 ? 2.3 : p.u1 - p.u0 < 12 ? 2.4 : 3.3)); // 계단 가운데와 반폭
const ST = [{ b: -9, t: 14, f: 1 }, { b: 133, t: 110, f: -1 }]; // 승강장 → 맞이방 계단 두 벌(아래 s, 위 s)
{
  const samp = (s0, s1) => { const o = [s0]; for (let s = s0; s < s1 - 0.01;) { s = s >= PSW - 4 && s < PN + 6 ? PN + 6 : Math.min(s1, s + 10, s < PSW - 4 ? PSW - 4 : 1e9); o.push(s); } return o; };
  const S = samp(SS, SN);
  // 자갈 바닥
  const lim = (s) => { const u = TR.map((t) => uAt(t, s)); return s >= PSW - 4 && s <= PN + 6 ? [-111, 67] : [Math.min(...u) - 4.4, Math.max(...u) + 4.4]; };
  S.forEach((s, i) => {
    if (!i) return; const a = S[i - 1], [l0, r0] = lim(a + 0.001), [l1, r1] = lim(s - 0.001), t = 6;
    A.quad("gravel", X(a, l0, 0.31), X(a, r0, 0.31), X(s, r1, 0.31), X(s, l1, 0.31), [[l0 / t, a / t], [r0 / t, a / t], [r1 / t, s / t], [l1 / t, s / t]]);
    for (const [u0, u1, g] of [[l0, l1, -1], [r0, r1, 1]]) { const q = [X(a, u0, 0.31), X(s, u1, 0.31), X(s, u1 + g * 1.2, -0.1), X(a, u0 + g * 1.2, -0.1)]; A.out("gravel", q, X((a + s) / 2, 0, -5), null, [[a / t, 0], [s / t, 0], [s / t, 0.3], [a / t, 0.3]]); }
  });
  TR.forEach((t, k) => {
    const y = 0.35 + k * 0.004;
    S.forEach((s, i) => {
      if (!i) return; const a = S[i - 1], u0 = uAt(t, a), u1 = uAt(t, s), L = a / 3.6, L1 = s / 3.6;
      if (t.j && a > PN + 6 | s < PSW - 4 && Math.abs(u0 - uAt(byN(t.j), a)) + Math.abs(u1 - uAt(byN(t.j), s)) < 0.02) return;
      A.quad("track", X(a, u0 - 2.1, y), X(a, u0 + 2.1, y), X(s, u1 + 2.1, y), X(s, u1 - 2.1, y), [[L, 0.875], [L, 0.125], [L1, 0.125], [L1, 0.875]]);
      for (const g of [-1.05, 1.05]) {
        const p = (s, u, y) => X(s, u + g, y), c = p((a + s) / 2, (u0 + u1) / 2, 0.45);
        A.quad("metal", p(a, u0 - 0.08, RAIL), p(a, u0 + 0.08, RAIL), p(s, u1 + 0.08, RAIL), p(s, u1 - 0.08, RAIL), null, "#c3c6c9");
        for (const h of [-0.08, 0.08]) A.out("paint", [p(a, u0 + h, 0.33), p(s, u1 + h, 0.33), p(s, u1 + h, RAIL), p(a, u0 + h, RAIL)], c, "#6e4a38");
      }
    });
    for (let i = 1; i < S.length; i++) for (const h of [6.8, 8.3]) A.bar("paint", X(S[i - 1], uAt(t, S[i - 1]), RAIL + h), X(S[i], uAt(t, S[i]), RAIL + h), 0.07, 0.07, "#2b2b2d"); // 전차선
  });
  // 전철주 문형 빔(역 밖)
  for (const s of [312, 376, 432, 488, 545, -300, -352, -412, -470, -528, -585]) {
    const us = TR.map((t) => uAt(t, s)).sort((a, b) => a - b), l = us[0] - 5, r = us[14] + 5; let gap = 0, gu = null; us.forEach((u, i) => { if (i && u - us[i - 1] > gap) { gap = u - us[i - 1]; gu = (u + us[i - 1]) / 2; } });
    const legs = [l, r, ...(gap > 7 ? [gu] : [])];
    if (s > PSW && s < PN + 6) legs.splice(0, 9, -108, ...PLAT.filter((p) => s > p.s0).slice(0, 5).map((p) => (p.u0 + p.u1) / 2), 72); // 승강장 끝 바깥
    for (const u of legs) A.bar("metal", X(s, u, 0), X(s, u, 11), 0.55, 0.55, "#8f979c");
    const a = Math.min(...legs), b = Math.max(...legs), n = Math.round((b - a) / 5);
    for (const y of [9.6, 11]) A.bar("metal", X(s, a, y), X(s, b, y), 0.24, 0.24, "#8f979c"); for (let i = 0; i < n; i++) { const p = a + ((b - a) * i) / n, q = a + ((b - a) * (i + 1)) / n; A.bar("metal", X(s, p, i % 2 ? 11 : 9.6), X(s, q, i % 2 ? 9.6 : 11), 0.14, 0.14, "#8f979c"); }
  }
  // 신용산지하차도 위 상판과 입구 벽
  bx(A, [TRENCH[0] - 2, TRENCH[1] + 2, -122, 78, -1.7, 0.02], { n: "conc", s: "conc", e: "conc", w: "conc", b: "conc", t: "gravel" });
  for (const [u, f, g] of [[-122, "w", -1], [78, "e", 1]]) { bx(A, [TRENCH[0] - 6, TRENCH[1] + 6, Math.min(u, u + g * 1.2), Math.max(u, u + g * 1.2), -3.4, 2.2], "stoneW"); sg(A, "valley", (TRENCH[0] + TRENCH[1]) / 2, u + g * 1.2, -2.9, 4.4, 30.8, f); }
  { const m = (TRENCH[0] + TRENCH[1]) / 2; for (const u of range(-112, 68, 12)) bx(A, [m - 0.5, m + 0.5, u - 0.8, u + 0.8, -10, -1.7], "conc"); }
}
// 승강장
PLAT.forEach((p, k) => {
  const { u0, u1, s0 } = p, m = (u0 + u1) / 2, w = u1 - u0, metro = k >= 3, uc = UC[k], hw = SW[k], s1 = PN;
  bx(A, [s0, s1, u0, u1, 0, PF - 0.02], { n: "conc", s: "conc", e: "conc", w: "conc" });
  bx(A, [s0, s1, u0, u1, PF - 0.5, PF], { t: "platf", e: "conc", w: "conc" });
  const edge = [[p.w, u0, 1], [p.e, u1, -1]];
  for (const [n, u, g] of edge) {
    if (!n) { if (k === 3) { fence(A, P, s0, s1, u + g * 0.3, PF, 1.7, "#cfd3d6", { d: 6 }); } continue; }
    const q = (a, b) => (g > 0 ? [u + a, u + b] : [u - b, u - a]);
    bc(A, [s0, s1, ...q(0, 0.35), PF, PF + 0.02], "#e9e7e0", "paint", "t"); bx(A, [s0, s1, ...q(metro ? 1.1 : 1.5, metro ? 2 : 2.4), PF, PF + 0.03], { t: "dots" });
    if (metro) { // 스크린도어 틀(문짝은 게임이 그린다): 칸 30.02 × 8, 문 자리 ±3.51·±10.53
      const uu = u + g * 0.45, C = -20, pit = 18.94 * 1.585, half = 0.79 * 1.585, H = 2.05 * 1.585, op = []; for (let c = 0; c < 8; c++) for (const o of [-6.643, -2.214, 2.214, 6.643]) op.push(C + (c - 3.5) * pit + o * 1.585);
      let a = C - 4 * pit; for (const c of [...op, C + 4 * pit + half]) { const b = c - half, L = X(a, uu, PF), N = X(b, uu, PF); A.quad("psd", L, N, [N[0], PF + H, N[2]], [L[0], PF + H, L[2]], [[0, 0], [1, 0], [1, 1], [0, 1]]); for (const e of [a, b]) bc(A, [e - 0.1, e + 0.1, uu - 0.16, uu + 0.16, PF, PF + H], "#3d4448", "metal", "nsew"); a = c + half; }
      bc(A, [C - 4 * pit, C + 4 * pit, uu - 0.22, uu + 0.22, PF + H, PF + H + 0.7], "#30373c", "metal");
      for (const [a, b] of [[s0 + 1, C - 4 * pit], [C + 4 * pit, s1 - 1]]) fence(A, P, a, b, uu, PF, 1.7, "#cfd3d6", { d: 6 });
    }
  }
  for (const [s, f] of [[s0, -1], [s1, 1]]) { for (const y of [0.8, 1.6]) A.bar("metal", X(s - f * 0.3, u0 + 0.3, PF + y), X(s - f * 0.3, u1 - 0.3, PF + y), 0.12, 0.12, "#e0a92c"); }
  // 승강장 지붕(밝은 판 + 양쪽 긴 등)
  const holes = ST.map((t) => [Math.min(t.b, t.t) - 1, Math.max(t.b, t.t), uc - hw - 0.25, uc + hw + 0.25]);
  floorH(A, P, s0 + 4, s1, u0 + 0.2, u1 - 0.2, 10.7, 0.5, holes, "roofG", "ceilP", "ceilP");
  for (const u of [u0 + 1.2, u1 - 1.2]) bx(A, [s0 + 6, s1 - 2, u - 0.22, u + 0.22, 10.05, 10.2], { b: "lamp", e: "ceilP", w: "ceilP" });
  // 기둥
  const cu = p.w === 1 ? null : m; if (cu !== null) for (const s of range(s0 + 10, s1 - 6, 17)) { if (ST.some((t) => s > Math.min(t.b, t.t) - 5 && s < Math.max(t.b, t.t) + 4)) continue; bx(A, [s - 1.05, s + 1.05, cu - 1.05, cu + 1.05, PF, 10.2], "colm", { t: null }); }
  // 계단·에스컬레이터
  for (const t of ST) {
    const esw = hw > 2.5 ? 1.7 : 0, st = [uc - hw, uc + hw - esw * 1.6];
    stair(A, P, t.b, PF, t.t, H3, ...st, { rcol: "#d6d2c4" }); if (esw) stair(A, P, t.b, PF, t.t, H3, uc + hw - 2.3, uc + hw, { esc: true });
    // 승강장 지붕과 맞이방 바닥 사이 계단통 벽(없으면 계단에서 옆 지붕 위로 새어 나간다)
    for (const g of [-1, 1]) bx(A, [Math.min(t.b, t.t) - 1, Math.max(t.b, t.t), uc + g * (hw + 0.4) - 0.12, uc + g * (hw + 0.4) + 0.12, 10.2, 13.6], { e: "stoneW", w: "stoneW" });
    // 계단 옆 판(베이지 격자)과 맞이방 구멍 난간
    for (const y of [0.55, 1.1]) for (const u of [uc - hw - 0.1, uc + hw + 0.1]) A.bar("paint", X(t.b, u, PF + y), X(t.t, u, H3 + y), 0.1, 0.4, "#cfc6ae");
    const lo = Math.min(t.b, t.t), hi = Math.max(t.b, t.t); for (const u of [uc - hw - 0.35, uc + hw + 0.35]) fence(A, P, lo - 0.5, hi, u, H3, 1.7, "#cfd3d6"); { const s = t.b - t.f * 0.7; for (const y of [0.6, 1.15, 1.7]) A.bar("metal", X(s, uc - hw - 0.35, H3 + y), X(s, uc + hw + 0.35, H3 + y), 0.08, 0.08, "#cfd3d6"); }
    const f = t.f > 0 ? "s" : "n", s = t.b - t.f * 3; if (p.w !== 1) { hs(A, "exit", s, m + (f === "s" ? 2.6 : -2.6), 7.6, 1.6, 4.8, f, "#2b2b2b"); hs(A, "xfer", s, m + (f === "s" ? -2.3 : 2.3), 7.6, 1.6, 4.8, f, "#2b2b2b"); } else hs(A, "exit", s, 62, 7.6, 1.6, 4.8, f, "#2b2b2b");
    // 맞이방 쪽 타는 곳 번호
    const y = H3 + 5, ss = t.t + t.f * 1.5; bc(A, [ss - 0.25, ss + 0.25, uc - 4.2, uc + 4.2, y, y + 1.6], "#1c2a63"); sg(A, "pf" + k, ss, uc, y, 1.6, 8.4, "s", 0.3); sg(A, "pr" + k, ss, uc, y, 1.6, 8.4, "n", 0.3); for (const u of [uc - 3.5, uc + 3.5]) A.bar("metal", X(ss, u, y + 1.6), X(ss, u, 24), 0.12, 0.12, "#8b9094");
  }
  // 안내판·역명판·의자·가게
  const cols = range(s0 + 10, s1 - 6, 17), us = p.w === 1 ? 62 : m; for (const s9 of range(s0 + 45, s1 - 40, 62)) { const i9 = cols.findIndex((c) => c > s9), s = (cols[i9] + cols[i9 - 1]) / 2 - 1; // 기둥 사이
    if (ST.some((t) => s > Math.min(t.b, t.t) - 6 && s < Math.max(t.b, t.t) + 6)) continue;
    hs(A, ["pf" + k, "pr" + k], s, us, 7.8, 1.4, 7.4, "ns"); hs(A, metro ? "ledm" : "ledk", s + 17, us, 7.9, 1.5, 5.4, "ns", "#15181a");
    if (p.w === 1) { sg(A, "nameJ", s + 8, 66.8, 5.2, 1.7, 7.3, "w"); continue; }
    bc(A, [s + 14.4 - 8 + 8, s + 17.6, m - 0.3, m + 0.3, PF, PF + 4.5], "#33363b"); if (0) bc(A, [s + 6.4, s + 9.6, m - 0.3, m + 0.3, PF, PF + 4.5], "#33363b"); for (const f of ["e", "w"]) { if (k < 3) sg(A, "name", s + 16, m, PF + 1.4, 3, 2.57, f, 0.34); else { bc(A, [s + 12.2, s + 19.8, m - 0.25, m + 0.25, PF + 2.6, PF + 4.5], "#f4f4f0"); sg(A, k === 5 && f === "e" ? "nameJ" : "name1", s + 16, m, PF + 2.7, 1.7, 7.2, f, 0.34); } }
    bc(A, [s - 9, s - 4.5, m + 0.1, m + 0.9, PF + 0.62, PF + 0.78], "#8a5a33"); bc(A, [s - 9, s - 4.5, m - 0.9, m - 0.1, PF + 0.62, PF + 0.78], "#8a5a33"); for (const q of [s - 8.4, s - 5.1]) bc(A, [q - 0.12, q + 0.12, m - 0.8, m + 0.8, PF, PF + 0.62], "#6b7075", "metal");
    if (k < 3 && (s / 62 | 0) % 2) hs(A, "pfad", s - 25, m + (k % 2 ? -1.5 : 1.5), 7.1, 2.5, 5.83, "ns", "#ddd"); if (k < 3) hs(A, "carno", s - 17, m + (k % 2 ? 2 : -2), 7.2, 2.4, 2.6, "ns", "#ddd");
  }
  if ([1, 2, 4].includes(k)) { bx(A, [44, 56, m - 2.2, m + 2.2, PF, PF + 4], { e: "shops", w: "shops", n: "stoneW", s: "stoneW", t: "stoneW" }, { ph: k * 0.25 }); }
  if (k === 0) { bx(A, [150, 168, m - 2.4, m + 2.4, PF, PF + 4], { n: "glassW", s: "glassW", e: "glassW", w: "glassW", t: "stoneW" }); }
  if (p.w !== 1) bx(A, [62, 66.5, m - 2, m + 2, PF, 13.4], { n: "glassW", s: "glassW", e: "stoneW", w: "stoneW" }); // 승강기
  if (k === 3) for (const s of [-60, 70, 180]) hs(A, "nojoin", s, u0 + 2.2, 6.4, 1.4, 3.4, "ns", "#fff");
});
// 선로 위 어두운 천장과 큰 보
for (const [a, b] of [[-256, -34], [140, 299]]) bx(A, [a, b, -112, 68, 13.4, 15], { b: "ceilD" });
for (const s of range(-248, 292, 27)) if (!ST.some((t) => s > Math.min(t.b, t.t) - 2 && s < Math.max(t.b, t.t) + 2)) bc(A, [s - 0.6, s + 0.6, -112, 68, 11.6, 13.4], "#2e2f35", "paint", "nsb");
// 3층 맞이방 바닥(계단 구멍)
const HALL = [32, 92], C0 = -34, C1 = 140, UW = -112, UE = 68, HC = 24; // 맞이방 s 범위, 통로 s 범위, 서·동 벽, 통로 천장
floorH(A, P, C0, C1, UW, UE, H3, 1.5, ST.flatMap((t) => UC.map((u, k) => [Math.min(t.b, t.t) - (t.f > 0 ? 0.5 : 0.27), Math.max(t.b, t.t) + (t.f > 0 ? 0.27 : 0.5) - 0, u - SW[k] - 0.2, u + SW[k] + 0.2]).map((h) => (t.f > 0 ? [h[0], t.t - 0.27, h[2], h[3]] : [t.t + 0.27, h[1], h[2], h[3]]))), "floor", "ceilD");
{
  const band = (b, col) => bc(A, [...b, H3, H3 + 0.02], col, "paint", "t"), dot = (b) => bx(A, [...b, H3, H3 + 0.03], { t: "dots" });
  for (const u of range(-100, 60, 20)) band([HALL[0] + 1, HALL[1] - 1, u - 0.7, u + 0.7], "#3c3d40"); band([44, 45.4, -108, 66], "#e4e2dc"); band([78, 79.4, -108, 66], "#e4e2dc");
  dot([61.5, 62.4, -108, 119]); for (const u of [-61, 6]) dot([34, 90, u - 0.45, u + 0.45]);
  // 통로(낮은 천장)
  for (const [a, b] of [[C0, HALL[0]], [HALL[1], C1]]) bx(A, [a, b, UW, UE, HC, HC + 1], { b: "ceilH" });
  const wall = (s, u0, u1, y0, y1, f, m) => wallT(A, m, P, s, u0, u1, y0, y1, f), side = (u, s0, s1, y0, y1, f, m) => A.sweep(m, P, s0, s1, f > 0 ? [[u, y0], [u, y1]] : [[u, y1], [u, y0]], { closed: false, tv: (i, q) => (q[1] - H3) / A.mats[m].t[1] }); // f > 0 = 동쪽을 본다
  wall(C0 + 0.3, UW, UE, H3, H3 + 7, 1, "shops"); wall(C0 + 0.3, UW, UE, H3 + 7, HC, 1, "stoneW"); wall(C1 - 0.3, UW, UE, H3, H3 + 7, -1, "shops"); wall(C1 - 0.3, UW, UE, H3 + 7, HC, -1, "stoneW");
  let si = 0; const shopSg = (s, u, f) => sg(A, "shop" + ((si++ % 8) + 1), s, u, H3 + 5.55, 1.33, 7.3, f, 0.06); for (let u = UW + 4; u < UE; u += 8) { shopSg(C0 + 0.3, u, "n"); shopSg(C1 - 0.3, u, "s"); if (u > UW + 7 && u < -42) { shopSg(HALL[1] + 0.02, u, "n"); } } for (let s = C0 + 4.5; s < C1 - 4; s += 8) if (s < 72 || s > 94) shopSg(s, UW + 0.2, "e");
  side(UW + 0.2, C0, 76, H3, H3 + 7, 1, "shops"); side(UW + 0.2, 90, C1, H3, H3 + 7, 1, "shops"); side(UW + 0.2, C0, C1, H3 + 7, HC, 1, "stoneW");
  side(UE - 0.2, C0, 36, H3, HC, -1, "stoneW"); side(UE - 0.2, 88, C1, H3, HC, -1, "stoneW");
  // 문: 서쪽(3번 출구) — 76~90 사이 유리벽에 문 두 칸
  side(UW + 0.2, 76, 79, H3, H3 + 7, 1, "glassW"); side(UW + 0.2, 87, 90, H3, H3 + 7, 1, "glassW"); sg(A, "ent3", 83, UW + 0.3, H3 + 6.2, 2.2, 11.5, "e", 0.1); 
  // 큰 홀 벽: 환기구 띠 → 광고판 줄 → 유리창
  const U0 = -85, U1 = 50, TOP = 44;
  for (const [s, f] of [[HALL[0], 1], [HALL[1], -1]]) {
    wall(s, UW, UE, HC, HC + 3, f, "louver"); wall(s, U0, U1, HC + 3, 34, f, "stoneW"); wall(s, U0, U1, 34, 41, f, "glassW"); wall(s, U0, U1, 41, TOP, f, "stoneW"); wall(s, UW, U0, HC + 3, 31, f, "stoneW"); wall(s, U1, UE, HC + 3, 31, f, "stoneW");
    range(-76, 42, 13.2).forEach((u, i) => { bc(A, [s + f * 0.05 - 0.2, s + f * 0.05 + 0.5 * f + 0.2, u - 5.6, u + 5.6, 27.6, 33.2].map((v, j, a) => (j === 0 ? Math.min(a[0], a[1]) : j === 1 ? Math.max(a[0], a[1]) : v)), "#1a1a1c"); sg(A, "ad" + (((i * 3 + (f > 0 ? 0 : 4)) % 8) + 1), s + f * 0.75, u, 27.8, 5.2, 10.8, f > 0 ? "n" : "s", 0.05); });
    range(-80, 46, 21).forEach((u) => { for (const h of [25.5]) A.bar("metal", X(s, u, h), X(s + f * 1.4, u, h), 1.5, 1.5, "#a9a69e"); });
  }
  bx(A, [...HALL, UW, U0, 31, 32], { b: "ceilH" }); bx(A, [...HALL, U1, UE, 31, 32], { b: "ceilH" });
  side(U0, ...HALL, 31, TOP, 1, "stoneW"); side(U1, ...HALL, 31, TOP, -1, "stoneW"); side(UW + 0.2, ...HALL, HC, 31, 1, "stoneW"); side(UE - 0.2, ...HALL, HC, 31, -1, "stoneW");
  // 유리 지붕과 휜 트러스
  bx(A, [HALL[0] - 1, HALL[1] + 1, U0 - 1, U1 + 1, TOP, TOP + 0.6], { t: "skylight", b: "skylight" });
  for (const u of range(U0 + 7, U1 - 7, 13)) {
    const n = 12, lo = (i) => 42.6 - 6.4 * Math.sin((Math.PI * i) / n), s = (i) => HALL[0] + 1 + (58 * i) / n, c = "#d8d6cf";
    for (let i = 0; i < n; i++) { A.bar("paint", X(s(i), u, lo(i)), X(s(i + 1), u, lo(i + 1)), 0.75, 0.75, c); A.bar("paint", X(s(i), u, 43.4), X(s(i + 1), u, 43.4), 0.3, 0.3, c); A.bar("paint", X(s(i), u, i % 2 ? 43.4 : lo(i)), X(s(i + 1), u, i % 2 ? lo(i + 1) : 43.4), 0.18, 0.18, c); }
  }
  for (const s of [46, 62, 78]) A.bar("paint", X(s, U0, 43.5), X(s, U1, 43.5), 0.3, 0.3, "#c9c7c0");
  for (const u of range(U0 + 20, U1 - 20, 24)) for (const s of [47, 77]) bc(A, [s - 0.8, s + 0.8, u - 0.8, u + 0.8, 38.6, 39.1], "#fff7dd", "lamp");
  // 둥근 흰 기둥과 기둥 표지
  range(-78, 44, 24.4).forEach((u, i) => { A.cyl("paint", at(87, u), H3, 43, 1.5, 1.5, { n: 14, col: "#e4e2db" }); if (i % 2 === 1) for (const f of ["s", "e", "w"]) psign("pole", at(87, u), F[f], 2.9, H3 + 4.5, 8.7, 1.56); else sg(A, "ledad", 85.4, u, H3 + 3, 4.6, 6.4, "s", 0.1); });
  // 개찰구: 남쪽 = 열차 타는 곳 / 전철, 북쪽 = 매표소·열차 타는 곳 / 전철
  const gate = (s, u0, u1, k, w, col) => { const m = (u0 + u1) / 2; bc(A, [s - 0.8, s + 0.8, u0, u1, H3 + 6.2, HC], col); for (const f of ["n", "s"]) sg(A, k, s, m, H3 + 6.5, 2.4, w, f, 0.9); };
  const doors = (s, u0, u1, cs) => { let a = u0; for (const c of [...cs, null]) { const b = c === null ? u1 : c - 2.7; if (b > a) { wall(s, a, b, H3, H3 + 6.2, 1, "glassW"); } if (c !== null) { for (const e of [c - 2.7, c + 2.7]) bc(A, [s - 0.25, s + 0.25, e - 0.2, e + 0.2, H3, H3 + 6.2], "#b9bdbf", "metal", "nsew"); a = c + 2.7; } } };
  const turn = (s, u0, u1, col) => { for (let u = u0; u <= u1 + 0.1; u += 3.3) { bc(A, [s - 1.7, s + 1.7, u - 0.28, u + 0.28, H3, H3 + 1.7], "#c4c9cc", "metal", "nsewt"); bc(A, [s - 0.6, s + 0.6, u - 0.3, u + 0.3, H3 + 1.7, H3 + 1.78], col); } };
  gate(HALL[0], UW, -24, "gateK", 22.4, "#14171e"); doors(HALL[0], UW, -24, [-92, -76, -60, -44, -31]); gate(HALL[0], -24, UE, "gateM", 22.4, "#22304f"); turn(HALL[0], -21, 65, "#0052a4");
  gate(HALL[1], -40, -24, "gateK", 22.1, "#14171e"); doors(HALL[1], -40, -24, [-32]); gate(HALL[1], -24, UE, "gateM", 22.4, "#22304f"); turn(HALL[1], -21, 65, "#77c4a3");
  wall(HALL[1], UW, -40, H3, HC, -1, "stoneW"); wall(HALL[1], UW, -40, H3, H3 + 7, 1, "shops"); wall(HALL[1], UW, -40, H3 + 7, HC, 1, "stoneW");
  bc(A, [HALL[1] - 1.6, HALL[1], -98, -50, H3, H3 + 1.6], "#8d9092"); sg(A, "counter", HALL[1] - 1.65, -74, H3 + 0.2, 6.6, 46, "s"); bc(A, [HALL[1] - 2, HALL[1], -98, -50, H3 + 6.8, H3 + 9], "#1a2c78"); sg(A, "ticket", HALL[1] - 2, -74, H3 + 6.85, 2.1, 26.7, "s"); // 매표소
  for (const u of [-90, -74, -58]) sg(A, "board", HALL[1] - 0.8, u, HC + 3.3, 5.8, 7, "s", 0.8);
  for (const s of [82, 78.5]) for (const u of range(-94, -56, 6.3)) { A.cyl("metal", at(s, u), H3, H3 + 1.5, 0.09, 0.09, { n: 6, col: "#c9cdd0" }); if (u < -57) A.bar("paint", X(s, u, H3 + 1.4), X(s, u + 6.3, H3 + 1.4), 0.05, 0.16, "#2456b8"); }
  // 나무 의자
  for (const s of [50, 55, 69, 74]) for (const u of [-46, -36, -26, -16, 16, 26]) { bc(A, [s - 0.7, s + 0.7, u - 3.6, u + 3.6, H3 + 0.72, H3 + 0.95], "#8c4f2b"); for (const e of [-2.8, 2.8]) bc(A, [s - 0.5, s + 0.5, u + e - 0.12, u + e + 0.12, H3, H3 + 0.72], "#8d9296", "metal", "nsew"); }
  // 홀 안 가게 섬·안내대
  bx(A, [38.5, 43, -14, -2, H3, H3 + 4.4], { n: "shops", s: "shops", e: "stoneW", w: "stoneW", t: "stoneW" }); A.cyl("stoneW", at(68, 48), H3, H3 + 1.9, 3.2, 3.2, { n: 16, cap: true }); A.cyl("paint", at(68, 48), H3 + 5.4, H3 + 6.4, 3, 3, { n: 16, col: "#1c2a63", cap: true });
}
// 역사 몸통(선로 위)
{
  const m = (b, y, f, roof, o) => bx(A, [...b, ...y], { ...f, t: roof }, o), all = (x) => ({ n: x, s: x, e: x, w: x });
  // 남쪽 끝: 아래는 X자 가새가 보이는 주차장, 위는 큰 판
  m([-256, -150, UW, UE], [8, 40], { s: "xdeck", w: "xdeck", e: "deck" }); m([-256, -150, UW, UE], [40, 64], all("panel"), "green"); bx(A, [-256, -150, UW, UE, 8, 8.3], { b: "ceilD" });
  bx(A, [-163, -150, UW - 1, UW + 6, 8, 66], "louver"); 
  bc(A, [-236, -176, UW - 0.3, UW, 50, 53], "#3f4a52", "metal"); bx(A, [-210, -196, -60, -44, 64, 71], "panelW", { t: "roofG" }); bx(A, [-236, -224, -30, -18, 64, 70], "panelW", { t: "roofG" }); bx(A, [-190, -170, 40, 60, 64, 68], "panelW", { t: "hvac" }); bx(A, [-228, -168, -14, 26, 64, 64.4], { t: "brown", n: "brown", s: "brown", e: "brown", w: "brown" });
  // 아이파크몰 가운데 덩어리
  m([-150, C0, UW, UE], [13.4, 58], all("panel"), "green"); m([-112, C0 + 6, UW - 2, -40], [36, 68], all("panel"), "roofG"); sg(A, "mallW", -74, UW - 2, 57, 8, 31.5, "w"); m([-104, -62, 0, 62], [58, 63], all("panelW"), "dome"); bx(A, [-140, -118, -70, -40, 58, 62], "panel", { t: "hvac" });
  for (const [a, b] of [[[-62, 46], [-62, 54]], [[-88, 46], [-88, 54]], [[-88, 54], [-62, 54]], [[-88, 46], [-62, 46]]]) A.bar("metal", X(a[0], UW - 2.3, a[1]), X(b[0], UW - 2.3, b[1]), 0.5, 0.5, "#4a5157");
  m([C0, HALL[0], UW, -30], [HC + 1, 58], all("panel"), "roofG"); bx(A, [-20, 20, -96, -50, 58, 63], "panel", { t: "hvac" });
  m([C0, HALL[0], -30, UE], [HC + 1, 27], { e: "panel" }, "plant"); for (const [u, r] of [[0, 9], [38, 12]]) poly(A, "pave", ell([0, u], r + 8, r), 27.1); // 옥상 정원
  // 맞이방 둘레 바깥벽
  m([...HALL, UW, -85], [HC, 33], { w: "panel" }, "roofG"); m([...HALL, 50, UE], [HC, 33], { e: "panel" }, "roofG"); for (const u of [-85, 50]) bx(A, [HALL[0], HALL[1], u - 0.5, u + 0.5, 33, 45], "panel"); bx(A, [HALL[0] - 1, HALL[0], -30, 50, 27, 45], "panel"); bx(A, [HALL[1], HALL[1] + 1, -85, 50, 27, 45], "panel");
  // 북쪽: 용산역·CGV 벽면, 광고탑, 태양광 지붕 덩어리
  m([HALL[1], C1, UW, 40], [HC + 1, 60], all("panel"), "roofG"); m([C1, 180, UW, 40], [13.4, 60], { n: "panel", s: "panel", e: "panel", w: "panel" }, "hvac"); bx(A, [HALL[1], 180, 40, UE, HC, 44], "panel", { t: "roofG" });
  bx(A, [98, 180, UW - 0.6, UW, 36, 60], { w: "bluelv", n: "panel", s: "panel", t: "panel" }); sg(A, "ysB", 158, UW - 0.6, 51.4, 7.6, 19.5, "w", 0.3); sg(A, "cineW", 116, UW - 0.6, 49.6, 5, 19.7, "w", 0.3);
  bx(A, [94, 114, -72, -50, 60, 74], "panel"); bx(A, [92, 118, -76, -46, 73, 74], "panel"); bx(A, [96, 110, -70, -52, 74, 88], "panelW"); for (const f of ["w", "e"]) sg(A, "tower", 103, f === "w" ? -70 : -52, 76.4, 4.4, 14, f); for (const f of ["n", "s"]) sg(A, "tower", f === "n" ? 110 : 96, -61, 76, 5.5, 17.6, f);
  m([180, 272, UW, 78], [8, 40], { w: "deck", e: "deck", n: "deck" }); m([180, 272, UW, 78], [40, 66], all("panel"), "solar"); bx(A, [180, 272, UW, 78, 8, 8.3], { b: "ceilD" }); bx(A, [194, 262, 14, 72, 66, 70], "panel", { t: "roofG" }); bx(A, [196, 240, -36, 6, 66, 69], "panelW", { t: "hvac" }); bx(A, [262, 273, UW - 1, UW + 10, 8, 68], "louver"); bx(A, [255, 273, 60, 79, 0, 70], "louver");
  bc(A, [196, 252, UW - 0.3, UW, 47, 50], "#5a6f7c", "metal");
  // 북쪽 끝 주차탑(지붕에 차)
  m([272, 299, UW, 78], [8, 36], { n: "deck", w: "deck", e: "deck" }, "asphalt"); bx(A, [272, 299, UW, 78, 8, 8.3], { b: "ceilD" }); bx(A, [297.6, 299, UW, 78, 36, 37.6], "panel"); for (let u = UW + 4; u < 72; u += 4.2) if (RND() < 0.6) car(A, at(291, u), D, 36.05);
  // 땅 높이 벽(광장 쪽)과 서쪽 V자 기둥
  bx(A, [-256, 272, UE - 1, UE, 0, 13.4], { w: "stoneW", e: "stoneW" }); bx(A, [180, 272, UE, 78, 0, 8], { e: "stoneW", n: "stoneW" });
  for (let s = -248; s < 296; s += 17) { for (const g of [-5.5, 5.5]) A.bar("conc", X(s, UW + 2.4, 0), X(s + g, UW + 1.4, 12), 1.7, 1.7); }
  for (let s = -248; s < 296; s += 34) if (s < -160 || s > 190) for (const u of [-73.2, -23.4, 22.4, 46.3]) A.cyl("conc", at(s, u), 0, 9, 0.9, 0.9, { n: 8 });
  // 서쪽 남색 띠: 안으로 기운 기둥과 붉은 띠 창
  for (const [a, b, w] of [[-150, -96, "navy"], [-96, 76, "navywin"], [90, 180, "navywin"]]) { bx(A, [a, b, UW - 7, UW, 12, 36], { w, n: "navy", s: "navy", t: "navy", b: "ceilD" }); if (w === "navywin") { bx(A, [a, b, UW - 8.6, UW - 7, 32, 36.6], "navy"); for (let s = a; s <= b + 0.1; s += (b - a) / Math.round((b - a) / 17)) A.bar("navy", X(s, UW - 8.4, 33), X(s, UW - 6.4, 11.5), 2, 2.6); } }
  bx(A, [76, 90, UW - 7, UW, 24, 36], { w: "navy", b: "ceilH", t: "navy" }); bx(A, [76, 90, UW - 9, UW + 0.2, H3 - 1.5, H3], { t: "floor", b: "conc", w: "conc", n: "conc", s: "conc" }); for (const s of [76.3, 89.7]) A.sweep("glassW", P, s - 0.1, s + 0.1, [[UW - 9, H3], [UW - 9, H3]], { closed: false }); for (const s of [76.4, 89.6]) wallT(A, "glassW", P, s, UW - 8.8, UW, H3, 24, 1);
  sg(A, "ent3", 83, UW - 7.2, 24.6, 2.4, 12.5, "w", 0.1);
}

// ════ 2. 광장 쪽·서쪽·구름다리 ════
const B = new Model(mats);
{
  const all = (x) => ({ n: x, s: x, e: x, w: x }), frame = (s0, s1, y0, y1, u, w = 0.5, col = "#5b6267") => { for (const [a, b, c, d] of [[s0, y0, s1, y0], [s0, y1, s1, y1], [s0, y0, s0, y1], [s1, y0, s1, y1]]) B.bar("metal", X(a, u, b), X(c, u, d), w, w, col); };
  // 갈색 열주 + 뒤로 물러난 유리
  const colon = (s0, s1, u, y1) => { bx(B, [s0, s1, u - 5, u - 4.5, 0, y1], { e: "glassW" }); bx(B, [s0, s1, u - 5, u, y1 - 3.4, y1], { e: "brown", b: "brown" }); const n = Math.round((s1 - s0) / 11); for (let i = 0; i <= n; i++) { const s = s0 + 0.9 + ((s1 - s0 - 1.8) * i) / n; bx(B, [s - 0.9, s + 0.9, u - 4.6, u, 0, y1 - 3], "brown", { t: null }); if (i) bx(B, [s - (s1 - s0) / n + 1.8, s - 0.9, u - 4.4, u - 4.2, 8.2, y1 - 3.4], { e: "brownG" }); } bx(B, [s0, s1, u - 4.4, u - 0.8, 7.4, 8.2], "brown"); };
  // 이마트 쪽(북동): 용산역·CGV 간판
  bx(B, [62, 160, 68, 157, 24, 56], all("panel")); bx(B, [62, 160, 68, 157, 24, 56.1], { t: "dome" }); bx(B, [62, 160, 120, 153, 0, 24], { s: "panel", n: "panelW" }); bx(B, [92, 160, 68, 120, 0, 24], { n: "panelW" }); colon(62, 160, 157, 24.2);
  sg(B, "ysE", 143, 157, 47, 7, 17.9, "e", 0.35); sg(B, "cineE", 143, 157, 40.5, 5, 19.7, "e", 0.35); frame(78, 108, 31, 46, 157.4); for (const y of [32, 42]) B.bar("metal", X(108, 157.4, y), X(134, 157.4, y), 0.7, 0.7, "#5b6267"); sg(B, "door", 100, 152.8, 5.2, 2.2, 14, "e"); sg(B, "posterE", 93, 157.2, 32, 13, 18.2, "e", 0.3);
  bx(B, [66, 100, 72, 108, 56, 60], "panelW", { t: "roofG" }); bx(B, [108, 156, 74, 104, 56, 59], "panel", { t: "hvac" }); bx(B, [160, 176, 68, 130, 0, 50], "panelW", { t: "roofG" }); bx(B, [176, 262, 78, 104, 0, 34], { e: "panelW", n: "panelW", s: "panelW", t: "roofG" }); bx(B, [196, 208, 104, 105, 0, 40], "louver"); bx(B, [215, 258, 104, 104.4, 8, 26], { e: "glassW" });
  // 둥근 유리탑과 노란 원통 간판
  const dc = at(174, 146); B.cyl("glassW", dc, 0, 9, 16.4, 16.4, { n: 28, tu: 11 }); B.cyl("glassC", dc, 9, 60, 17, 17, { n: 28, tu: 9 }); for (let y = 9; y <= 60; y += 8.5) B.cyl("paint", dc, y - 0.5, y + 0.5, 17.4, 17.4, { n: 28, col: "#d5dadb", cap: true });
  [[60, 62, 19], [62.6, 64.2, 20.4], [64.8, 66.4, 21.4]].forEach(([a, b, r]) => B.cyl("paint", dc, a, b, r, r, { n: 28, col: "#a9adae", cap: true })); B.cyl("paint", dc, 66, 70, 15, 15, { n: 20, col: "#54585a" });
  const arcSign = (k, c, r, y0, y1, a0, a1, n = 10) => { const [m, cell] = cellUV(k), M = S, am = (a0 + a1) / 2; slot(k, Math.abs(a1 - a0) * r, y1 - y0, c[0] - O[0] + Math.cos(am) * r, (y0 + y1) / 2, c[1] - O[1] - Math.sin(am) * r, [Math.cos(am), -Math.sin(am)]); for (let i = 0; i < n; i++) { const t0 = i / n, t1 = (i + 1) / n, q = (t, y) => { const a = a0 + (a1 - a0) * t; return [c[0] - O[0] + Math.cos(a) * r, y, c[1] - O[1] - Math.sin(a) * r]; }, u = (t) => cell[0] + (cell[2] - cell[0]) * t; M.quad(m, q(t0, y0), q(t1, y0), q(t1, y1), q(t0, y1), [[u(t0), 1 - cell[3]], [u(t1), 1 - cell[3]], [u(t1), 1 - cell[1]], [u(t0), 1 - cell[1]]]); } };
  for (let i = 0; i < 3; i++) arcSign("emart", dc, 18.6, 70, 86, (i * Math.PI * 2) / 3, ((i + 1) * Math.PI * 2) / 3, 10); B.cyl("paint", dc, 69.6, 70, 18.6, 18.6, { n: 30, col: "#8d8f8e", cap: true }); B.cyl("paint", dc, 86, 86.4, 18.9, 18.9, { n: 30, col: "#b98a1c", cap: true });
  // 원통과 이마트 사이 층층 발코니
  bx(B, [46, 62, 96, 150, 24, 54], all("panelW")); bx(B, [46, 62, 96, 150, 24, 54.1], { t: "plant", b: "conc" }); for (const y of [27, 36, 45]) { bx(B, [47, 61, 150, 150.4, y + 1.5, y + 7], { e: "louver" }); bx(B, [44, 62, 148, 153, y - 0.6, y + 0.8], "panelW"); }
  // 용산역 유리 원통
  const gc = at(29.5, 128.7), ang = Math.atan2(-R[1], R[0]); B.cyl("conc", gc, 21, 25, 27, 36, { n: 40, tu: 20 }); B.cyl("glassB", gc, 25, 59, 36, 36, { n: 48, tu: 13 }); B.cyl("panelW", gc, 59, 62.5, 36.5, 36.5, { n: 48, tu: 24 }); for (const y of [25, 31.6, 38.1, 44.6, 51.1]) B.cyl("paint", gc, y - 0.5, y + 0.45, 36.8, 36.8, { n: 48, col: "#d9dcdc", cap: true });
  for (let i = 0; i < 40; i++) { const q = (a, r, y) => [gc[0] - O[0] + Math.cos(a) * r, y, gc[1] - O[1] - Math.sin(a) * r], a = (i / 40) * 6.2832, b = ((i + 1) / 40) * 6.2832; B.quad("dome", q(a, 36.5, 62.5), q(b, 36.5, 62.5), q(b, 0.1, 68), q(a, 0.1, 68), [[i / 4, 0], [(i + 1) / 4, 0], [(i + 1) / 4, 1.8], [i / 4, 1.8]]); B.quad("ceilH", q(b, 27, 21), q(a, 27, 21), q(a, 0.1, 21), q(b, 0.1, 21), [[0, 0], [0.4, 0], [0.4, 2], [0, 2]]); }
  arcSign("ysW", gc, 37.6, 49.6, 60.4, ang - 0.37, ang + 0.37, 12); arcSign("drum", dc, 17.6, 10.2, 14.2, ang - 0.58, ang + 0.58, 8); for (const s of [78, 122]) sg(B, "store", s, 157.1, 21.2, 2.4, 14.4, "e", 0.1);
  for (const a of [-1.15, -0.55, 0.05, 0.65, 1.2]) { const c = [gc[0] + Math.cos(ang + a) * 26, gc[1] - Math.sin(ang + a) * 26]; B.cyl("stoneW", c, 0, 21.6, 1.9, 1.9, { n: 16 }); }
  // 3층 로비(1번 출구)
  bx(B, [-28, 92, 68, 120, 13.5, H3], { t: "floor", b: "ceilD" }); bx(B, [-28, 92, 68, 120, HC, HC + 1.6], { b: "ceilH", t: "roofG", e: "panel" }); wallT(B, "shops", P, -28, 68, 120, H3, 22, 1); wallT(B, "stoneW", P, -28, 68, 120, 22, HC, 1); wallT(B, "shops", P, 92, 68, 120, H3, 22, -1); wallT(B, "stoneW", P, 92, 68, 120, 22, HC, -1);
  bx(B, [-28.6, 36, 67.8, 68.2, H3, HC], { e: "stoneW" }); bx(B, [88, 92, 67.8, 68.2, H3, HC], { e: "stoneW" }); bx(B, [-28, 92, 119.8, 120.2, 22, HC], { e: "stoneW", w: "stoneW" });
  { let a = -28; for (const c of [-15, -4, 7, 18, null]) { const b = c === null ? 26 : c - 2.7; B.sweep("glassW", PU, 119.9, 120.1, [[0, 0], [0, 0]], { closed: false }); const q = (s, y) => X(s, 120, y); B.quad("glassW", q(b, H3), q(a, H3), q(a, 22), q(b, 22), [[0, 0], [(b - a) / 9, 0], [(b - a) / 9, 0.78], [0, 0.78]]); if (c !== null) { for (const e of [c - 2.7, c + 2.7]) bc(B, [e - 0.25, e + 0.25, 119.7, 120.3, H3, 22], "#4a3128", "paint", "nsew"); a = c + 2.7; } } bx(B, [26, 92, 119.8, 120.2, H3, 22], { e: "shops", w: "shops" }); bc(B, [-28, 26, 119.6, 120.4, 21.4, 22.2], "#4a3128"); sg(B, "ent1", 1.5, 120.2, 22.3, 2.6, 14.4, "e", 0.15); }
  for (const u of [84, 104]) for (const s of [-18, 26]) B.cyl("paint", at(s, u), H3, HC, 1.3, 1.3, { n: 12, col: "#e4e2db" }); sg(B, "ledad", 26, 102.6, H3 + 2, 5, 7, "e", 0.1);
  bx(B, [-28, 62, 120, 137, 13.4, H3], { t: "pave", b: "ceilD", e: "conc", s: "conc" }); // 문 앞 넓은 마당
  // 큰 계단
  stair(B, PU, 166, 0.12, 137, H3, -44, 24, { rail: false, col: "#a29d94" }); for (const s of [-23.6, -6, 10, 26, 43.6]) { B.bar("metal", X(s, 166, 1.8), X(s, 137, H3 + 1.7), 0.2, 0.2, "#c9cdd0"); for (let i = 0; i <= 5; i++) { const t = i / 5; B.bar("metal", X(s, 166 - 29 * t, 0.1 + 14.9 * t), X(s, 166 - 29 * t, 1.8 + 14.9 * t), 0.14, 0.14, "#c9cdd0"); } }
  fence(B, PU, 120.4, 137, 28, H3, 1.8, "#cfd3d6"); fence(B, P, -28, -24.4, 136.8, H3, 1.8, "#cfd3d6"); fence(B, P, 44.4, 62, 136.8, H3, 1.8, "#cfd3d6"); fence(B, PU, 120.4, 137, -61.8, H3, 1.8, "#cfd3d6");
  bx(B, [44, 62, 136.4, 136.8, 0, 8], { e: "shops" }); bx(B, [44, 62, 136.2, 136.6, 8, 13.4], { e: "stoneW" }); bx(B, [44.2, 44.6, 120, 136.8, 0, 13.4], { s: "stoneW" }); sg(B, "door", 53, 136.8, 8.6, 2.4, 15, "e"); bx(B, [-41, -28, 68, 136, 0, 26], { e: "stoneW", n: "stoneW", s: "stoneW", t: "roofG" });
  // 유리 원통 옆 큰 처마와 전광판, 담쟁이 기둥
  { const n = 12, y = (t) => 28 - 3.6 * t + 1.2 * Math.sin(Math.PI * t), U = (t) => 104 + 98 * t, a = -29, b = 5; for (let i = 0; i < n; i++) { const t0 = i / n, t1 = (i + 1) / n, w = (t) => (t > 0.86 ? 1 - (t - 0.86) * 1.6 : 1), q = (t, k, h) => X(k ? b - (1 - w(t)) * 9 : a + (1 - w(t)) * 9, U(t), y(t) + h), C = X(-12, (U(t0) + U(t1)) / 2, y(t0) - 1); B.out("panelW", [q(t0, 0, 0), q(t1, 0, 0), q(t1, 1, 0), q(t0, 1, 0)], C, null, [[0, 0], [0.9, 0], [0.9, 3.6], [0, 3.6]]); B.out("panel", [q(t0, 0, -2.4), q(t1, 0, -2.4), q(t1, 1, -2.4), q(t0, 1, -2.4)], C, null, [[0, 0], [0.9, 0], [0.9, 3.6], [0, 3.6]]); for (const k of [0, 1]) B.out("panelW", [q(t0, k, 0), q(t1, k, 0), q(t1, k, -2.4), q(t0, k, -2.4)], C, null, [[0, 0], [0.9, 0], [0.9, 0.25], [0, 0.25]]); if (i === n - 1) B.out("panelW", [q(1, 0, 0), q(1, 1, 0), q(1, 1, -2.4), q(1, 0, -2.4)], X(-12, 150, 20)); }
    for (let i = 0; i < 5; i++) for (const s of [-26.5, 2.5]) { const u = 143 + i * 12.5; if (s < 0 && i === 4) continue; B.cyl("stoneW", at(s, u), 0, y((u - 104) / 98) - 2.3, 0.95, 0.95, { n: 12 }); }
    B.cyl("ivy", at(-20, 190), 0, 40, 5, 5, { n: 20, cap: true }); for (const h of [6, 12.5, 19]) B.cyl("plant", at(-20, 190), h, h + 1.6, 5.5, 5.8, { n: 16 });
    bc(B, [-14, 4, 197.4, 198.6, 9.4, 22.6], "#d5d8d9", "metal"); sg(B, "media", -5, 198.6, 9.8, 12.4, 17.4, "e", 0.1); for (const y of [11, 15, 19]) B.bar("paint", X(-20, 196, y), X(-14, 198, y), 0.4, 0.4, "#eceeee"); }
  // 아이파크몰 광장 쪽(남서)
  bx(B, [-150, -41, 68, 140, 23.8, 66], all("panelW")); bx(B, [-150, -41, 68, 140, 24, 66.1], { t: "hvac" }); bx(B, [-150, -41, 68, 135.6, 0, 24], { s: "panelW", n: "panelW" }); colon(-150, -41, 140, 24);
  frame(-142, -112, 30, 50, 140.4, 0.8); for (const y of [31, 37, 43]) bc(B, [-84, -46, 140, 140.4, y, y + 0.9], "#8f9598", "metal"); bc(B, [-150, -41, 140, 140.5, 54.6, 57.4], "#a9adaf"); sg(B, "duty", -56, 140.5, 54.6, 2.8, 19.9, "e", 0.12); for (let i = 0; i < 4; i++) for (let k = 0; k < 4; k++) bc(B, [-112 + i * 15, -99 + i * 15, 140, 140.25, 59 + k * 1.5, 59.8 + k * 1.5], "#4a5157", "metal"); sg(B, "door", -72, 135.6, 5, 2.2, 14, "e"); sg(B, "posterW", -127, 140.4, 31, 18, 25, "e", 0.2);
  bx(B, [-148, -104, 112, 134, 68, 84], "panel"); for (const [f, s, u, w] of [["e", -126, 134, 44], ["w", -126, 112, 44], ["s", -148, 123, 22], ["n", -104, 123, 22]]) sg(B, "mall", s, u, f === "e" || f === "w" ? 69.2 : 72.6, f === "e" || f === "w" ? 13.7 : 6.8, w, f, 0.1);
  // 달주차장 경사로 + 흰 가새 주차장
  bx(B, [-186, -150, 68, 112, 0, 46], { e: "whiteX", s: "whiteX", n: "panelW", t: "asphalt", w: "panelW" });
  const ramp = (pts, w, col = "#b9b6ae") => { // [raw x, z, y] 목록 → 고가 경사로(난간·교각)
    const p = new Path(pts.map((q) => q.slice(0, 2))), cu = [0]; pts.forEach((q, i) => i && cu.push(p.sAt(q[0], q[1]))); cu[cu.length - 1] = p.len; const y = (s) => { let i = 1; while (i < cu.length - 1 && s > cu[i]) i++; const t = Math.max(0, Math.min(1, (s - cu[i - 1]) / (cu[i] - cu[i - 1]))); return pts[i - 1][2] + (pts[i][2] - pts[i - 1][2]) * t; };
    B.sweep("conc", p, 0, p.len, [[-w / 2 - 0.6, -1.3], [w / 2 + 0.6, -1.3], [w / 2 + 0.6, 0], [-w / 2 - 0.6, 0]], { yf: y, step: 5, caps: true }); B.top("asphalt", p, 0, p.len, -w / 2, w / 2, 0.04, { yf: y, step: 5 }); for (const g of [-1, 1]) { const a = g * (w / 2 + 0.3); B.sweep("conc", p, 0, p.len, [[a - 0.25, 0], [a + 0.25, 0], [a + 0.25, 1.1], [a - 0.25, 1.1]], { yf: y, step: 5, caps: true }); B.sweep("metal", p, 0, p.len, [[a - 0.08, 1.6], [a + 0.08, 1.6], [a + 0.08, 1.8], [a - 0.08, 1.8]], { yf: y, step: 5, col: "#c5cacc" }); }
    B.top("paint", p, 2, p.len - 2, -0.1, 0.1, 0.07, { yf: y, step: 5, col: "#e2b13a" }); for (let s = 12; s < p.len - 4; s += 21) if (y(s) > 4.5) { B.cyl("conc", p.P(s, 0), 0, y(s) - 2.6, 1.3, 1.3, { n: 10 }); B.box("conc", p.P(s, 0), p.dir(s), 2.2, w + 1, y(s) - 2.7, y(s) - 1.3); } else if (y(s) > 1.4) B.box("stoneW", p.P(s, 0), p.dir(s), 21, w + 1, 0, y(s) - 1.2, { faces: "ew" }); return p; };
  const A3 = (s, u, y) => [...at(s, u), y]; ramp([A3(-158, 214, 0), A3(-157, 190, 1.5), A3(-156.5, 150, 9), A3(-156.5, 113, 13)], 11);
  const gateF = (s, u, w, f, k) => { const e = f === "e"; for (const g of [-1, 1]) e ? bc(B, [s + g * w / 2 - 0.9, s + g * w / 2 + 0.9, u - 1.6, u + 1.6, 0, 9.4], "#2b2826") : bc(B, [s - 1.6, s + 1.6, u + g * w / 2 - 0.9, u + g * w / 2 + 0.9, 0, 9.4], "#2b2826"); e ? bc(B, [s - w / 2 - 0.9, s + w / 2 + 0.9, u - 1.6, u + 1.6, 9.4, 11], "#2b2826") : bc(B, [s - 1.6, s + 1.6, u - w / 2 - 0.9, u + w / 2 + 0.9, 9.4, 11], "#2b2826"); sg(B, k, s, u, 6.6, w / 7, w, f, 0.3, true); }; gateF(-158, 206, 15, "e", "moon");
  // 북쪽 달주차장 경사로(원을 그리며 주차탑으로)
  ramp([[-7942, 4329, 0], [-7919, 4305, 1.2], [-7903, 4282, 3], [-7905, 4252, 6], [-7932, 4224, 10], [...at(294, 79), 14]], 10); { const q = su([-7930, 4317]); gateF(q[0], q[1], 15, "n", "moon"); }
  // 광장 바닥
  { const e = offset(PLAZA, -26).slice(2, 7), g = offset(PLAZA, 26).slice(2, 7), side = Math.hypot(e[2][0] + 8100, e[2][1] - 4400) < Math.hypot(g[2][0] + 8100, g[2][1] - 4400) ? e : g; poly(B, "pave", [[-7985, 4230], [-7955, 4262], [-7950, 4300], ...side.slice(0, 4), [-8128, 4588], [-8178, 4594], [-8205, 4582], [-8238, 4549], [-8190, 4470], [-8100, 4400], [-8075, 4330], [-8010, 4250]], 0.14); }
  bush(B, ell([-122, 176], 15, 11)); bush(B, ell([-72, 208], 20, 13, 0.3)); bush(B, ell([70, 192], 12, 7)); bush(B, ell([96, 186], 9, 6)); bush(B, ell([205, 150], 20, 14)); bush(B, ell([238, 128], 14, 9)); bush(B, ell([10, 214], 9, 5));
  { const c = at(-96, 178), n = 24, r = 6.2; for (let i = 0; i < n; i++) { const p = (k) => { const a = (k / n) * 6.283; return [c[0] - O[0] + D[0] * Math.cos(a) * r, 7.6 + Math.sin(a) * r, c[1] - O[1] + D[1] * Math.cos(a) * r]; }; B.bar("paint", p(i), p(i + 1), 2.6, 1.7, "#c9c9c4"); } bc(B, [-99, -93, 176, 180, 0, 1.4], "#9d9a92"); } // 둥근 고리 조각
  for (let i = 0; i < 14; i++) { const a = -0.9 + i * 0.13, c = [-55, 150], q = (r) => at(c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r); B.box("paint", q(30), D, 4.4, 2, 0, 1, { col: "#e6e4dd" }); }
  for (let k = 0; k < 3; k++) for (const g of [0]) B.cyl("panel", at(58 + k * 6.4, 172), 0, 7 - k * 0.6, 3, 3, { n: 14, cap: true }); // 원통 의자 조형물
  for (const [s, u, L] of [[-40, 222, 26], [-4, 218, 24], [40, 212, 22]]) { bc(B, [s - L / 2, s + L / 2, u - 1.6, u + 1.6, 4.4, 4.8], "#3a332e"); for (const q of [-L / 2 + 0.4, -L / 6, L / 6, L / 2 - 0.4]) bc(B, [s + q - 0.15, s + q + 0.15, u - 1.4, u - 1.1, 0, 4.4], "#3a332e"); bx(B, [s - L / 2 + 0.6, s + L / 2 - 0.6, u - 1.4, u - 1.3, 0.6, 3.8], { e: "glassW", w: "glassW" }); sg(B, "ad" + (((s + 50) % 8 | 0) + 1), s + L / 2 - 2.6, u - 1.2, 0.9, 2.4, 4.2, "e"); bc(B, [s - 8, s + 4, u - 0.9, u - 0.2, 0.6, 0.8], "#8a5a33"); } // 버스 정류장
  for (let s = -34; s < 60; s += 2.2) bc(B, [s - 0.12, s + 0.12, 205, 207.6, 0.1, 1.1], "#9aa0a3", "metal", "nsewt"); // 자전거 거치대

  // ── 서쪽: 버스 주차장, 은빛 유리 입구, 주차장 경사로 ──
  poly(B, "asphalt", [[-8640, 4402], [-8622, 4432], [-8592, 4452], [-8560, 4446], [-8500, 4392], [-8425, 4322], [-8385, 4290], [-8327, 4243], [-8322, 4214], [-8338, 4196], [-8420, 4234], [-8500, 4298]], 0.12);
  { const dl = [0.735, -0.678], nr = [0.678, 0.735], q0 = [-8580, 4410], line2 = (a, b, w = 0.18, col = "#eceae4") => B.bar("paint", L3(a, 0.1), L3(b, 0.1), w, 0.1, col);
    for (const [off, n, st] of [[27, 26, 0], [-26, 17, 2]]) for (let i = 0; i <= n; i++) { const c = [q0[0] + dl[0] * (i * 5.6 + st * 5.6) + nr[0] * off, q0[1] + dl[1] * (i * 5.6 + st * 5.6) + nr[1] * off]; const h = off > 0 ? 7 : 9; line2([c[0] - nr[0] * h, c[1] - nr[1] * h], [c[0] + nr[0] * h, c[1] + nr[1] * h]); if (i < n && RND() < (off > 0 ? 0.35 : 0.3)) { const m = [c[0] + dl[0] * 2.8, c[1] + dl[1] * 2.8]; off > 0 ? car(B, m, nr, 0.12) : coach(m, nr); } }
    for (let i = 0; i < 4; i++) coach([-8404 + i * 9 * dl[0] - 14, 4254 + i * 9 * dl[1] - 8], [nr[0] * 0.85 - dl[0] * 0.5, nr[1] * 0.85 - dl[1] * 0.5], ["#eceeee", "#3fb6c4", "#d8434f", "#d8434f"][i]); }
  function coach(p, f, col = ["#eceeee", "#3fb6c4", "#d8434f", "#e9e6da"][(RND() * 4) | 0]) { B.box("paint", p, f, 17, 3.8, 0.7, 2.3, { col, faces: "nsew" }); B.box("metal", p, f, 16.9, 3.76, 2.3, 4.1, { col: "#22303a", faces: "nsew" }); B.box("paint", p, f, 17, 3.8, 4.1, 5.2, { col }); const r = [-f[1], f[0]]; for (const a of [-5.2, 5.2]) for (const s of [-1, 1]) B.box("paint", [p[0] + f[0] * a + r[0] * 1.85 * s, p[1] + f[1] * a + r[1] * 1.85 * s], f, 1.6, 0.2, 0.1, 1.6, { col: "#17181a" }); }
  { // 다면체 입구
    const lo = [[-8402, 4279], [-8379, 4243], [-8344, 4226], [-8330, 4238], [-8344, 4254], [-8384, 4283]], mid = [[-8411, 4279], [-8386, 4236], [-8343, 4217], [-8322, 4236], [-8337, 4259], [-8380, 4290]], top = [[-8392, 4270, 17], [-8376, 4252, 24], [-8350, 4236, 25], [-8335, 4238, 17], [-8348, 4248, 22], [-8378, 4274, 20]], C = L3([-8365, 4254], 8), n = 6;
    for (let i = 0; i < n; i++) { const j = (i + 1) % n, a = L3(lo[i], 0), b = L3(lo[j], 0), c = L3(mid[i], 9 + (i % 2) * 2), d = L3(mid[j], 9 + (j % 2) * 2), e = L3(top[i], top[i][2]), f = L3(top[j], top[j][2]); B.out(i === 0 || i === 1 ? "glassW" : "crystal", [a, b, d, c], C, null, [[0, 0], [4, 0], [4, 1.1], [0, 1.1]]); for (const t of [[c, d, e, e], [d, f, e, e], [e, f, L3([-8362, 4252], 24), L3([-8362, 4252], 24)]]) B.out("crystal", t, C, null, [[0, 0], [1, 0], [1, 1], [0, 1]]); for (const [p, q] of [[c, d], [c, e], [d, e], [e, f], [a, c]]) B.bar("metal", p, q, 0.45, 0.45, "#6e7478"); }
    psign("dutyW", [-8398, 4259], [-0.853, -0.522], 13, 7.4, 1.83, 1.5); bx(B, [-44, -30, -146, -119, 6, 13], "panelW"); // 건물로 건너가는 통로
    bc(B, [-90.6, -89.4, -171, -166, 0, 11], "#eceeee"); sg(B, "stand", -90, -168.5, 3.4, 6.6, 4.8, "s", 0.7); sg(B, "stand", -90, -168.5, 3.4, 6.6, 4.8, "n", 0.7); }
  ramp([A3(-112, -152, 0), A3(-150, -151, 2.5), A3(-205, -150, 8.4), A3(-236, -148, 10.2), A3(-246, -138, 10.6), A3(-246, -112, 11)], 8); ramp([A3(-336, -152, 0), A3(-300, -151.5, 3.4), A3(-262, -150, 9), A3(-244, -146, 10.4)], 8);
  // ── 구름다리(3번 출구) ──
  const br = new Path([BR[0], BR[1]]), W = 4.6, L = br.len; br.straight = true;
  B.slab("conc", br, 0, L, -W, W, H3 - 1.4, H3 - 0.02); B.top("floor", br, 0, L, -W + 0.1, W - 0.1, H3); B.top("dots", br, 2, L - 2, -0.45, 0.45, H3 + 0.03);
  { const n = Math.round(L / 9), rib = (k, a) => { const s = Math.min(L, (k * L) / n), y = H3 + 2.6 + Math.sin(a) * 6.2, u = Math.cos(a) * 7.2; const q = br.P(s, u); return [q[0] - O[0], y, q[1] - O[1]]; }, A8 = [-0.75, -0.1, 0.55, 1.15, Math.PI - 1.15, Math.PI - 0.55, Math.PI + 0.1, Math.PI + 0.75], c = "#eef1f1";
    for (let k = 0; k <= n; k++) for (let i = 0; i < 7; i++) { B.bar("paint", rib(k, A8[i]), rib(k, A8[i + 1]), 0.5, 0.5, c); if (k < n) { B.bar("paint", (k + i) % 2 ? rib(k, A8[i]) : rib(k + 1, A8[i]), (k + i) % 2 ? rib(k + 1, A8[i + 1]) : rib(k, A8[i + 1]), 0.36, 0.36, c); if (i === 0 || i === 6) B.bar("paint", rib(k, A8[i + (i ? 1 : 0)]), rib(k + 1, A8[i + (i ? 1 : 0)]), 0.6, 0.6, c); } }
    // 유리 터널과 손잡이
    const pr = [[W, H3], [W, H3 + 4], [2.9, H3 + 6.4], [-2.9, H3 + 6.4], [-W, H3 + 4], [-W, H3]]; B.sweep("clear", br, 1, L, pr, { closed: false, col: "#cfe6ea" }); for (let k = 0; k <= n * 2; k++) { const s = (k * L) / n / 2; for (let i = 1; i < pr.length; i++) { const v = (q) => { const p = br.P(s, q[0]); return [p[0] - O[0], q[1], p[1] - O[1]]; }; B.bar("metal", v(pr[i - 1]), v(pr[i]), 0.14, 0.14, "#c2c8ca"); } } for (const u of [-W + 0.35, W - 0.35]) for (const y of [1, 1.7]) { const p = br.P(0, u), q = br.P(L, u); B.bar("metal", L3(p, H3 + y), L3(q, H3 + y), 0.1, 0.1, "#cfd3d6"); }
    for (const s of [32, 98, 162]) { const p = br.P(s, 0), f = br.dir(s); B.box("conc", p, f, 2.6, 5, 0, 7); const r = [-f[1], f[0]]; for (const g of [-1, 1]) B.bar("conc", L3([p[0] + r[0] * g * 1.2, p[1] + r[1] * g * 1.2], 5.5), L3([p[0] + r[0] * g * 6, p[1] + r[1] * g * 6], H3 - 1.6), 2.4, 2.6); B.box("conc", p, f, 2.6, 13, H3 - 2.4, H3 - 1.4); } }
  // 서울드래곤시티: 구름다리 끝 계단(3번 출구)과 건물
  const e3 = new Path([BR[1], [-8363, 3950]]); e3.straight = true; B.slab("conc", e3, -1, 9, -W, W, H3 - 1.4, H3 - 0.02); B.top("floor", e3, -1, 9, -W, W, H3); for (const g of [-1, 1]) fence(B, e3, -1, 9, g * (W - 0.2), H3, 1.7, "#cfd3d6"); stair(B, e3, 38, 0.1, 9, H3, -W + 0.2, 1.4, { rcol: "#cfd3d6" }); stair(B, e3, 38, 0.1, 9, H3, 1.8, W - 0.2, { esc: true });
  for (const [s, y] of [[12, 21], [36, 9]]) for (const g of [-1, 1]) { const p = e3.P(s, g * (W + 0.6)); B.cyl("metal", p, 0, y, 0.3, 0.3, { n: 8, col: "#8c9296" }); } B.quad("clear", ...[[8, -5.4, 21.6], [8, 5.4, 21.6], [39, 5.4, 8.4], [39, -5.4, 8.4]].map(([s, u, y]) => L3(e3.P(s, u), y)).reverse(), null, "#cfe6ea"); { const p = e3.P(38.6, 0), f = e3.dir(0); B.box("paint", p, f, 0.5, 11, 5.4, 7.6, { col: "#17246a" }); B.sign("sign", p, f, 10.6, 5.5, 7.5, SG.ent3, { both: true, off: 0.3 }); }
  { const f = [0.984, 0.178], r = [-f[1], f[0]], c = [-8450, 3963], g = (a, b) => [c[0] + f[0] * a + r[0] * b, c[1] + f[1] * a + r[1] * b], bb = (m, a, b, l, w, y0, y1, mt = "roofG") => B.box(m, g(a, b), f, l, w, y0, y1, { mt, faces: "nsewt" });
    bb("hotel", 0, 0, 136, 40, 0, 26); bb("hotel", -190, -8, 220, 42, 0, 24); bb("tower", -20, -4, 62, 26, 26, 186); bb("tower", -150, -8, 58, 28, 24, 168); bb("tower", -256, -8, 60, 28, 24, 206); bb("glassC", 40, 0, 40, 30, 26, 33); bb("panelW", -85, -8, 44, 30, 24, 28); const q = g(68, 0); psign("hotel", q, f, 26, 20, 4.06, 0.3); psign("hotel", g(34, 20), r, 32, 20, 5, 0.3); }
  // 드래곤힐 스파(광장 남쪽 흰 건물)
  { const c = at(-214, 214), f = R, bb = (w, d, y0, y1, m, o) => B.box(m, c, f, w, d, y0, y1, { faces: "nsewt", mt: "roofG", ...o }); bb(52, 46, 0, 40, "panelW"); bb(56, 50, 38, 41, "paint", { col: "#e9e3d2", mt: "paint" }); bb(54, 48, 13, 15, "paint", { col: "#7d6a52", mt: "paint" }); for (const [g, u] of [[[F.n[0], F.n[1]], 23.2], [[R[0], R[1]], 26.2]]) { const p = [c[0] + g[0] * u, c[1] + g[1] * u], t = [-g[1], g[0]]; psign("spa", p, g, 38, 31, 5.94, 0.3); for (const a of [-15, 0, 15]) for (const y of [17, 24]) B.box("metal", [p[0] + t[0] * a, p[1] + t[1] * a], g, 0.5, 8, y, y + 4.6, { col: "#4a4038" }); for (const a of [-21, -7.5, 7.5, 21]) B.cyl("paint", [p[0] + t[0] * a, p[1] + t[1] * a], 0, 38, 1, 1, { n: 8, col: "#efe9d9" }); } }
}
// ════ 3. 용산선 터널 입구 ════
const EP = (() => { const [a, b] = GJN.slice(-2), l = Math.hypot(b[0] - a[0], b[1] - a[1]); return { o: b, d: [(b[0] - a[0]) / l, (b[1] - a[1]) / l] }; })(), C3 = new Model(mats);
{ const f = EP.d, r = [-f[1], f[0]], g = (a, b) => [O[0] + f[0] * a + r[0] * b, O[1] + f[1] * a + r[1] * b], bb = (a, b, l, w, y0, y1, m = "conc", o = {}) => C3.box(m, g(a, b), f, l, w, y0, y1, { faces: "nsewtb", ...o });
  for (const s of [-1, 1]) bb(24, s * 9.6, 60, 3, -1, 12); bb(24, 0, 60, 22.2, 12, 14.6, "conc", { mt: "plant" }); bb(53, 0, 2, 18, -1, 12, "paint", { col: "#0c0d0e" }); bb(-6.6, 0, 1.4, 24, 12, 16.4, "stoneW"); for (const s of [-1, 1]) bb(24, s * 8, 59, 0.2, 0, 11.8, "paint", { col: "#1a1b1d" }); bb(24, 0, 59, 16, 11.7, 11.9, "paint", { col: "#1a1b1d" }); }

// ════ 4. 지하철 타기 자리(1번 출구 기둥 표지) — 역 이름표·타기 창이 여기서만 뜨게 따로 둔다 ════
const EX = new Model(mats); { const c = O; EX.cyl("paint", c, 0, 5.4, 0.35, 0.35, { n: 10, col: "#2b2b2d" }); EX.box("paint", c, R, 0.5, 6.6, 5.2, 6.8, { col: "#17246a" }); for (const f of [R, [-R[0], -R[1]]]) EX.sign("sign", c, f, 6.2, 5.44, 6.56, SG.ent1, { off: 0.28 }); }

async function save(M, file, split) { // split = 재질마다 따로 된 물체로(간판 편집기가 이름으로 찾는다)
  const doc = new Document(), buf = doc.createBuffer(), scene = doc.createScene(file), node = doc.createNode(file.replace(/\.glb$/, "")); scene.addChild(node); doc.createExtension(EXTTextureWebP).setRequired(true); const one = doc.createMesh("yongsan"), tx = {}; let tri = 0; if (!split) node.setMesh(one);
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
await save(A, "place_용산역_경부선.glb"); await save(B, "place_용산역_광장.glb"); await save(S, "place_용산역_간판.glb", true); await save(C3, "place_용산선_터널.glb"); await save(EX, "place_용산역_출구.glb");
const fs = await import("fs"); fs.writeFileSync(path.join(OUT, "../tools/make_yongsan/sign_slots.json"), JSON.stringify(SLOT)); if (process.env.CTX) { await save(CTX, "../" + path.relative(path.join(OUT, ".."), process.env.CTX)); }
