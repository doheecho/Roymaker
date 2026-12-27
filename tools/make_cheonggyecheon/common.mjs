// 청계천 모델 공통: 단면 읽기, 무늬, 띠·난간·계단·나무 부품, 저장
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url"; import sharp from "sharp"; import { Document, NodeIO } from "@gltf-transform/core"; import { MeshoptEncoder } from "meshoptimizer"; import { meshopt } from "@gltf-transform/functions"; import { EXTMeshoptCompression, KHRMeshQuantization, EXTTextureWebP } from "@gltf-transform/extensions";
import { Model } from "./prim.mjs"; import { O } from "./frame.mjs";
export const HERE = path.dirname(fileURLToPath(import.meta.url)), OUT = path.join(HERE, "../../models/"), K = 1.5613; // 실제 1m
export const L = JSON.parse(fs.readFileSync(HERE + "/layout.json", "utf8"));
const ST = L.st, num = Object.keys(ST[0]).filter((k) => typeof ST[0][k] === "number");
export function at(S) { const k = Math.max(0, Math.min(ST.length - 1.001, S / 4)), i = Math.floor(k), f = k - i, a = ST[i], b = ST[i + 1], o = {}; for (const q of num) o[q] = a[q] == null || b[q] == null ? a[q] ?? b[q] : a[q] + (b[q] - a[q]) * f; for (const q of ["C", "n", "T"]) o[q] = [0, 1].map((d) => a[q][d] + (b[q][d] - a[q][d]) * f); return o; }
export const pos = (S, u) => { const q = at(S); return [q.C[0] + q.n[0] * u, q.C[1] + q.n[1] * u]; };
export const F = { base: 0 };                       // 모델 y = 0 이 되는 높이
export const setFrame = (p, base) => { O[0] = Math.round(p[0] * 10) / 10; O[1] = Math.round(p[1] * 10) / 10; F.base = base; };
export const V = (S, u, y) => { const p = pos(S, u); return [p[0] - O[0], y - F.base, p[1] - O[1]]; };
export const range = (a, b, d) => { const n = Math.max(1, Math.round((b - a) / d)); return Array.from({ length: n + 1 }, (_, i) => a + ((b - a) * i) / n); };
let seed = 5; export const setSeed = (v) => { seed = v; }; export const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647, pick = (a) => a[(R() * a.length) | 0];
// ── 무늬 ──
const svg = (w, h, b) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`, r = (x, y, w, h, f, e = "") => `<rect x="${(+x).toFixed(1)}" y="${(+y).toFixed(1)}" width="${(+w).toFixed(1)}" height="${(+h).toFixed(1)}" fill="${f}" ${e}/>`, seq = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join("");
const speck = (n, c, o, z = 3) => seq(n, () => r(R() * 256, R() * 256, 1 + R() * z, 1 + R() * z, pick(c), `opacity="${o}"`)), slabs = (nx, ny, cols, line, lw, off = 0) => r(0, 0, 256, 256, line) + seq(ny, (j) => seq(nx + 1, (i) => r((i - (j % 2 ? off : 0)) * (256 / nx) + lw / 2, j * (256 / ny) + lw / 2, 256 / nx - lw, 256 / ny - lw, pick(cols))));
const bars = (n, bw, extra) => svg(256, 128, seq(n, (i) => r(i * (256 / n) + (256 / n - bw) / 2, 0, bw, 128, "#1c1f21")) + extra);
const DEF = {
  ashlar: [svg(256, 256, slabs(2, 4, ["#dcdad3", "#d4d1c9", "#e3e1da", "#ccc9c1"], "#98958d", 2, 0.5) + speck(700, ["#8f8c84", "#ebe8e0"], 0.22, 2)), [3.75, 3.12]],
  pave: [svg(256, 256, slabs(4, 8, ["#c4c1b9", "#bab7af", "#cecbc3", "#b2afa7"], "#928f87", 1.8, 0.5) + speck(500, ["#8f8c84", "#e6e3db"], 0.2, 2)), [7, 7]],
  dark: [svg(256, 256, slabs(4, 10, ["#6f7174", "#66686b", "#787a7d", "#5f6164"], "#4a4c4e", 2, 0.5)), [6, 6]],
  ocher: [svg(256, 256, r(0, 0, 256, 256, "#c3b196") + speck(1500, ["#ac9a80", "#d3c3a9", "#b9a68b"], 0.5, 4)), [9, 9]],
  flag: [svg(256, 256, r(0, 0, 256, 256, "#a39a88") + seq(64, (i) => { const x = (i % 8) * 32 + (((i / 8) | 0) % 2) * 16, y = ((i / 8) | 0) * 32, j = () => R() * 9; return `<path d="M${x + j()} ${y + j()}L${x + 30 - j()} ${y + j()}L${x + 31 - j()} ${y + 30 - j()}L${x + j()} ${y + 30 - j()}z" fill="${pick(["#8d9092", "#7f8385", "#999b9a", "#878a88"])}"/>`; })), [10, 10]],
  grass: [svg(256, 256, r(0, 0, 256, 256, "#7c8f4e") + speck(2600, ["#6a7f42", "#8fa05c", "#9aa566", "#5d713a", "#a89f6b"], 0.6, 4)), [9, 9]],
  soil: [svg(256, 256, r(0, 0, 256, 256, "#8d8a5c") + speck(1500, ["#7a7f49", "#a59b6d", "#6d7a40", "#b3a679"], 0.65, 5)), [8, 8]],
  wood: [svg(256, 256, r(0, 0, 256, 256, "#5a4434") + seq(16, (i) => r(0, i * 16, 256, 14.4, pick(["#8a6a50", "#7d5f47", "#957458"])))), [5, 5]],
  red: [svg(256, 256, r(0, 0, 256, 256, "#a8604c") + speck(1200, ["#94523f", "#ba7059"], 0.5, 3)), [8, 8]],
  foam: [svg(128, 256, r(0, 0, 128, 256, "#cfe2e6") + seq(40, () => r(R() * 128, 0, 1 + R() * 5, 256, pick(["#ffffff", "#a9c9d1", "#e9f4f6"]), 'opacity="0.7"'))), [4, 6]],
  railA: [bars(11, 5.6, ""), [3.4, 1]], railB: [bars(12, 4.6, r(0, 0, 256, 9, "#1c1f21") + r(0, 112, 256, 9, "#1c1f21") + r(84, 34, 88, 7, "#1c1f21")), [3.1, 1]],
  bike: [svg(256, 256, r(0, 0, 256, 256, "#c8ab7a") + speck(900, ["#b99b6a", "#d6bb8c"], 0.5, 3) + r(0, 5, 256, 7, "#f2efe6") + r(0, 244, 256, 7, "#f2efe6") + r(0, 124, 130, 8, "#f2efe6")), [9.4, 1]],
};
export const mats = {}; const T = {}; setSeed(7);
for (const [k, [s, t]] of Object.entries(DEF)) { T[k] = await sharp(Buffer.from(s)).webp({ quality: 80, alphaQuality: 90 }).toBuffer(); mats[k] = { tex: k, t, rough: 0.92 }; }
for (const k of ["railA", "railB"]) Object.assign(mats[k], { mask: true, two: true, rough: 0.6 });
Object.assign(mats, { paint: { rough: 0.8 }, leaf: { rough: 1 }, metal: { rough: 0.5, metal: 0.08 }, lamp: { rough: 1, emis: [1, 0.95, 0.82] }, glass: { rough: 0.12, alpha: 0.42, two: true }, clearW: { rough: 0.6, alpha: 0.8, two: true } });
export const addTex = async (k, s, t, o = {}) => { T[k] = await sharp(Buffer.from(s)).webp({ quality: 84 }).toBuffer(); mats[k] = { tex: k, t, rough: 0.85, ...o }; };
export const svgT = { svg, r, seq };
export const newModel = () => new Model(mats);
// ── 부품 ── fa·fb: S → [u, y]. up이면 위를 보게, 아니면 face(+1 = u가 커지는 쪽을 봄)
export function strip(M, m, S0, S1, step, fa, fb, { col, up = true, face = 1, uv } = {}) {
  const G = range(S0, S1, step), t = M.mats[m].t || [1, 1];
  for (let i = 0; i < G.length - 1; i++) {
    const [p, q] = [G[i], G[i + 1]], A = fa(p), B = fa(q), C = fb(q), D = fb(p), P = [V(p, ...A), V(q, ...B), V(q, ...C), V(p, ...D)];
    const w = Math.hypot(C[0] - B[0], C[1] - B[1]) / t[1], w0 = Math.hypot(D[0] - A[0], D[1] - A[1]) / t[1], a = (p * K) / t[0], b = (q * K) / t[0], U = uv ? [[a, 0], [b, 0], [b, 1], [a, 1]] : up ? [[a, A[0] / t[1]], [b, B[0] / t[1]], [b, C[0] / t[1]], [a, D[0] / t[1]]] : [[a, 0], [b, 0], [b, w], [a, w0]];
    const n = nrm(P), nq = at((p + q) / 2).n, good = up ? n[1] > 0 : (n[0] * nq[0] + n[2] * nq[1]) * face > 0;
    good ? M.quad(m, P[0], P[1], P[2], P[3], U, col) : M.quad(m, P[1], P[0], P[3], P[2], [U[1], U[0], U[3], U[2]], col);
  }
}
const nrm = ([a, b, c, d]) => { const x = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], y = [d[0] - b[0], d[1] - b[1], d[2] - b[2]]; return [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]; };
// 네모 단면 띠(갓돌·난간대): u 가운데 f(S)=[u, 윗면 y], 폭 w, 높이 h
export function beam(M, m, S0, S1, step, f, w, h, { col, bottom = false, ends = true } = {}) {
  const g = (du, dy) => (S) => { const q = f(S); return [q[0] + du, q[1] + dy]; };
  strip(M, m, S0, S1, step, g(-w / 2, 0), g(w / 2, 0), { col }); strip(M, m, S0, S1, step, g(w / 2, -h), g(w / 2, 0), { col, up: false, face: 1 }); strip(M, m, S0, S1, step, g(-w / 2, -h), g(-w / 2, 0), { col, up: false, face: -1 });
  if (bottom) strip(M, m, S0, S1, step, g(w / 2, -h), g(-w / 2, -h), { col, up: false, face: 0 });
  if (ends) for (const S of [S0, S1]) { const c = f((S0 + S1) / 2), q = [g(-w / 2, -h)(S), g(w / 2, -h)(S), g(w / 2, 0)(S), g(-w / 2, 0)(S)].map((v) => V(S, ...v)); M.out(m, q, V((S0 + S1) / 2, c[0], c[1] - h / 2), col); }
}
export const bar = (M, a, b, w, h, col, m = "metal") => M.bar(m, a, b, w, h, col);
const BLK = "#24272a", STEEL = "#b9bec2";
// 청계천 난간(로드뷰): 물 쪽으로 배가 부른 검은 철 난간. f(S)=[u, 바닥 y], sd = 물이 있는 쪽(+1이면 u가 커지는 쪽)
export function bowRail(M, S0, S1, f, sd) {
  if (S1 - S0 < 0.6) return; const pr = [[0, 0.12], [0.3, 0.55], [0.34, 1.05], [0.02, 1.62]], g = (k) => (S) => { const q = f(S); return [q[0] + pr[k][0] * sd, q[1] + pr[k][1]]; };
  for (let k = 0; k < 3; k++) strip(M, "railA", S0, S1, 4, g(k), g(k + 1), { up: false, face: sd, uv: true });
  beam(M, "metal", S0, S1, 4, (S) => { const q = f(S); return [q[0], q[1] + 1.72]; }, 0.16, 0.11, { col: BLK }); beam(M, "metal", S0, S1, 4, (S) => { const q = f(S); return [q[0], q[1] + 0.18]; }, 0.12, 0.09, { col: BLK, ends: false });
  for (const S of range(S0, S1, 2)) { const q = f(S); bar(M, V(S, q[0], q[1] - 0.1), V(S, q[0], q[1] + 1.72), 0.13, 0.13, BLK); }
}
// 하류 쪽 난간: 굽은 기둥 + 가로대 넷
export function flatRail(M, S0, S1, f, sd, col = "#2a2f31") {
  if (S1 - S0 < 0.6) return; for (const [d, y] of [[0.02, 0.45], [0.1, 0.85], [0.12, 1.25]]) beam(M, "metal", S0, S1, 4, (S) => { const q = f(S); return [q[0] + d * sd, q[1] + y]; }, 0.07, 0.13, { col, ends: false });
  beam(M, "metal", S0, S1, 4, (S) => { const q = f(S); return [q[0], q[1] + 1.7]; }, 0.3, 0.12, { col });
  for (const S of range(S0, S1, 2)) { const q = f(S); bar(M, V(S, q[0], q[1] - 0.1), V(S, q[0] + 0.14 * sd, q[1] + 1), 0.16, 0.16, col); bar(M, V(S, q[0] + 0.14 * sd, q[1] + 1), V(S, q[0], q[1] + 1.7), 0.16, 0.16, col); }
}
// 찻길과 자전거길 사이 검은 세로살 울타리
export function curbFence(M, S0, S1, f) {
  if (S1 - S0 < 1.5) return; strip(M, "railB", S0, S1, 4, (S) => { const q = f(S); return [q[0], q[1] + 0.12]; }, (S) => { const q = f(S); return [q[0], q[1] + 1.5]; }, { up: false, face: 1, uv: true });
  for (const S of range(S0, S1, 2)) { const q = f(S); bar(M, V(S, q[0], q[1] - 0.1), V(S, q[0], q[1] + 1.62), 0.17, 0.17, BLK); }
}
// 스테인리스 손잡이 난간(계단·경사로)
export function steelRail(M, S0, S1, f, step = 1.3) {
  for (const y of [0.55, 1.05, 1.6]) beam(M, "metal", S0, S1, step, (S) => { const q = f(S); return [q[0], q[1] + y]; }, 0.1, 0.1, { col: STEEL, ends: false });
  for (const S of range(S0, S1, 1.5)) { const q = f(S); bar(M, V(S, q[0], q[1] - 0.1), V(S, q[0], q[1] + 1.6), 0.12, 0.12, STEEL); }
}
const ICO = (() => { const t = (1 + Math.sqrt(5)) / 2, v = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map((q) => q.map((x) => x / Math.hypot(1, t))); return [v, [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]]; })();
export function blob(M, c, rx, ry, rz, col, m = "leaf") { // 울퉁불퉁한 덩어리(덤불·바위). 법선은 부드럽게
  const [v, f] = ICO, k = v.map((q) => 0.82 + R() * 0.34), w = v.map((q, i) => [c[0] + q[0] * rx * k[i], c[1] + q[1] * ry * k[i], c[2] + q[2] * rz * k[i]]), s = M.s(m), o = s.p.length / 3, C = lin(col);
  v.forEach((q, i) => { s.p.push(...w[i]); const n = [q[0] / rx, q[1] / ry, q[2] / rz], l = Math.hypot(...n); s.n.push(...n.map((x) => x / l)); s.u.push(0, 0); const d = m === "leaf" ? 0.72 + 0.34 * (q[1] * 0.5 + 0.5) : 0.8 + 0.25 * (q[1] * 0.5 + 0.5); s.c.push(...C.map((x) => Math.min(1, x * d))); });
  f.forEach((t) => s.i.push(o + t[0], o + t[1], o + t[2]));
}
const lin = (h) => [1, 3, 5].map((i) => { const v = parseInt(h.slice(i, i + 2), 16) / 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
export const bush = (M, S, u, y, k = 1) => { const c = V(S, u, y), n = 2 + ((R() * 2.4) | 0), col = pick(["#6d8440", "#7f9148", "#5d7638", "#8f9a50", "#758a45"]); for (let i = 0; i < n; i++) { const a = R() * 6.28, d = i ? 0.75 * k : 0, z = (i ? 0.62 : 0.85) * k * (0.8 + R() * 0.4); blob(M, [c[0] + Math.cos(a) * d, c[1] + z * 0.45, c[2] + Math.sin(a) * d], z, z * 0.8, z, col); } };
export const rock = (M, S, u, y, k = 1) => blob(M, V(S, u, y), (0.8 + R() * 0.7) * k, (0.45 + R() * 0.3) * k, (0.7 + R() * 0.5) * k, pick(["#8b8c88", "#7c7d7a", "#999a95", "#84827b"]), "paint");
export function willow(M, S, u, y, h = 7) { // 수양버들: 굽은 줄기 + 둥근 머리 + 늘어진 가지 다발
  const b = V(S, u, y), k = [b[0] + (R() - 0.5) * 1.2, b[1] + h * 0.34, b[2] + (R() - 0.5) * 1.2], top = [k[0] + (R() - 0.5) * 1.4, b[1] + h * 0.7, k[2] + (R() - 0.5) * 1.4]; M.bar("paint", b, k, 0.42, 0.42, "#6b5a47"); M.bar("paint", k, top, 0.3, 0.3, "#6b5a47");
  for (let i = 0; i < 4; i++) { const a = i * 1.57 + R(); blob(M, [top[0] + Math.cos(a) * 1.1, top[1] + 0.9 + R() * 0.5, top[2] + Math.sin(a) * 1.1], 1.5, 0.95, 1.5, pick(["#8ba04c", "#97aa55", "#7d9444"])); }
  const s = M.s("leaf"), N = 15; for (let i = 0; i < N; i++) { const a = (i / N) * 6.283 + R() * 0.3, d = 1.5 + R() * 1.1, c = [top[0] + Math.cos(a) * d, top[1] + 1 + R() * 0.4, top[2] + Math.sin(a) * d], l = h * (0.34 + R() * 0.24), w = 0.42 + R() * 0.2, o = s.p.length / 3, C = lin(pick(["#8ba04c", "#a3b45f", "#7d9444"])), e = [c[0] + Math.cos(a) * 0.5, c[1] - l, c[2] + Math.sin(a) * 0.5]; for (let j = 0; j < 4; j++) { const g = a + (j * Math.PI) / 2; s.p.push(c[0] + Math.cos(g) * w, c[1] - l * 0.12, c[2] + Math.sin(g) * w); s.n.push(Math.cos(g) * 0.8, 0.6, Math.sin(g) * 0.8); s.u.push(0, 0); s.c.push(...C); } s.p.push(...e); s.n.push(Math.cos(a), 0, Math.sin(a)); s.u.push(0, 0); s.c.push(...C.map((x) => x * 0.72)); s.p.push(c[0], c[1] + 0.5, c[2]); s.n.push(0, 1, 0); s.u.push(0, 0); s.c.push(...C); for (let j = 0; j < 4; j++) { const q = (j + 1) % 4; s.i.push(o + j, o + 4, o + q, o + j, o + q, o + 5); } }
}
export function tree(M, S, u, y, h = 8) { const b = V(S, u, y); M.bar("paint", b, [b[0], b[1] + h * 0.6, b[2]], 0.4, 0.4, "#6e5d4b"); for (let i = 0; i < 4; i++) blob(M, [b[0] + (R() - 0.5) * 2.4, b[1] + h * (0.62 + R() * 0.3), b[2] + (R() - 0.5) * 2.4], 1.8, 1.4, 1.8, pick(["#5f7f3e", "#6c8c46", "#567537"])); }
// ── 저장 ──
export async function save(M, name) {
  const doc = new Document(), buf = doc.createBuffer(), node = doc.createNode(name), mesh = doc.createMesh("m"); doc.createScene(name).addChild(node.setMesh(mesh)); doc.createExtension(EXTTextureWebP).setRequired(true); let tri = 0;
  for (const [k, g] of Object.entries(M.g)) { if (!g.i.length) continue; const m = M.mats[k], mt = doc.createMaterial(k).setRoughnessFactor(m.rough ?? 0.9).setMetallicFactor(m.metal ?? 0).setDoubleSided(!!m.two);
    if (m.tex) { const tx = doc.createTexture(k).setImage(T[m.tex]).setMimeType("image/webp"); mt.setBaseColorTexture(tx); if (m.glow) mt.setEmissiveTexture(tx).setEmissiveFactor([m.glow, m.glow, m.glow]); }
    if (m.emis) mt.setEmissiveFactor(m.emis); if (m.alpha) mt.setAlphaMode("BLEND").setBaseColorFactor([1, 1, 1, m.alpha]); if (m.mask) mt.setAlphaMode("MASK").setAlphaCutoff(0.4);
    const acc = (a, t) => doc.createAccessor().setType(t).setArray(new Float32Array(a)).setBuffer(buf), p = doc.createPrimitive().setMaterial(mt).setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint32Array(g.i)).setBuffer(buf)).setAttribute("POSITION", acc(g.p, "VEC3")).setAttribute("NORMAL", acc(g.n, "VEC3")); m.tex ? p.setAttribute("TEXCOORD_0", acc(g.u, "VEC2")) : p.setAttribute("COLOR_0", acc(g.c, "VEC3")); mesh.addPrimitive(p); tri += g.i.length / 3; }
  const io = new NodeIO().registerExtensions([EXTTextureWebP, EXTMeshoptCompression, KHRMeshQuantization]), file = OUT + "place_" + name + ".glb"; if (!process.env.RAW) { await MeshoptEncoder.ready; io.registerDependencies({ "meshopt.encoder": MeshoptEncoder }); await doc.transform(meshopt({ encoder: MeshoptEncoder, level: "medium", quantizePosition: 16, quantizeTexcoord: 14 })); }
  await io.write(file, doc); console.log(name, "삼각형", tri, (fs.statSync(file).size / 1024) | 0, "KB");
}
