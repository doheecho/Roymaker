// 3호선(옥수역 북쪽 고가 · 옥수역 · 동호대교)을 기준 지도(tools/basemap.py) 선로 자리에 맞춘다 — 2027-01-02에 한 번 돌렸다(다시 돌리면 멈춘다).
// 카카오·브이월드 영상(서로 0.5m 안)을 선로를 따라 펴서 어긋난 거리를 재었다. 표: [z, 어긋난 거리(raw, 압구정 쪽으로 갈 때 오른쪽(서쪽) +)]
// 선로·역 모델·동호대교 두 차도·다리 밑 옆길·환승통로 서쪽 끝·출구 표지·정류장을 같은 만큼 옮긴다. 옆 건물과 경의중앙선 승강장은 그대로.
// 쓰는 법(gltf-transform이 든 폴더에서): node align_line3.mjs 저장소폴더 새버전
import fs from "fs"; import path from "path"; import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
const ROOT = path.resolve(process.argv[2]), VER = process.argv[3], O = [-912, 2296], rd = (f) => fs.readFileSync(`${ROOT}/${f}`, "utf8");
export const T = [[1820, 0], [1926, 0], [2025, -0.5], [2074, -0.8], [2100, -0.5], [2123, 0], [2170, 1.2], [2217, 2.7], [2261, 3.9], [2306, 4.3], [2350, 4], [2394, 3], [2438, 2], [2482, 0.8], [2527, -0.3], [2553, -1.4], [2598, -2.3], [2642, -3.4], [2686, -4.5], [2730, -5.2], [2775, -6], [2819, -6.6], [2863, -7], [3213, -7], [3288, -6.9], [3419, -6.5], [3462, -6.2], [3506, -5.2], [3549, -3.7], [3593, -2.7], [3636, -2], [3679, -1.3], [3723, -1], [3766, -0.5], [3810, 0], [3853, 0.4], [3896, 0.9], [3930, 1]];
let md = rd("map_data.js"), rj = rd("railway.js"); if (md.includes("// [3호선 맞춤]")) { console.error("이미 맞췄다"); process.exit(1); }
// 옛 가운데 선을 2씩 촘촘히, 방향은 ±20으로 고르게
const P0 = JSON.parse(rd("tools/make_oksu/line3_old.json")), Q = [];
for (let i = 1; i < P0.length; i++) { const [a, b] = [P0[i - 1], P0[i]], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2)); for (let k = i > 1 ? 1 : 0; k <= n; k++) Q.push([a[0] + ((b[0] - a[0]) * k) / n, a[1] + ((b[1] - a[1]) * k) / n]); }
const N = Q.map((_, i) => { const a = Q[Math.max(0, i - 10)], b = Q[Math.min(Q.length - 1, i + 10)], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; });
const dz = (z) => { for (let i = 1; i < T.length; i++) if (z <= T[i][0]) { const [a, b] = [T[i - 1], T[i]]; return a[1] + ((b[1] - a[1]) * Math.max(0, z - a[0])) / (b[0] - a[0]); } return T[T.length - 1][1]; };
const near = (x, z) => { let j = 0, d = 1e9; for (let i = 0; i < Q.length; i++) { const e = (Q[i][0] - x) ** 2 + (Q[i][1] - z) ** 2; if (e < d) { d = e; j = i; } } return { j, u: (x - Q[j][0]) * N[j][0] + (z - Q[j][1]) * N[j][1] }; };
const warp = (p, w = () => 1) => { const { j, u } = near(...p), k = dz(Q[j][1]) * w(u, Q[j][1]); return [p[0] + N[j][0] * k, p[1] + N[j][1] * k]; };
const f1 = (v) => String(Math.round(v * 10) / 10), pt = (p) => `[${p.map(f1).join(", ")}]`, num = "(-?[\\d.]+)";
// ── 도로: 동호대교 두 차도(파란 거더)와 그 마디에 닿는 옆길 ──
const sec = (name) => { const i = md.indexOf(`export const ${name} = [`); return [i, md.indexOf("\n];", i)]; };
{ const [i, e] = sec("ROAD_SEGMENTS"), L = md.slice(i, e).split("\n"), S0 = "50.8,4033.8", key = (a) => a.join(), get = (l, k) => { const m = l.match(new RegExp(`\\b${k}: \\[${num}, ${num}\\]`)); return m && [+m[1], +m[2]]; };
  const main = L.map((l) => l.includes('girder: "#3f88bd"')), nodes = new Set(["-1030.8,1738", "-1017.6,2112.3", "-998.2,2186.2", "-151.7,3734.5", "-125,3795.2"]); L.forEach((l, k) => { if (main[k]) for (const q of ["a", "b"]) nodes.add(key(get(l, q))); }); nodes.delete(S0); let n = 0;
  const out = L.map((l, k) => { const a = get(l, "a"), b = get(l, "b"); if (!a || !b || l.trim().startsWith("//")) return l; const A = nodes.has(key(a)), B = nodes.has(key(b)); if (!A && !B) return l; n++; let r = l; if (A) r = r.replace(/\ba: \[[^\]]+\]/, `a: ${pt(warp(a))}`); if (B) r = r.replace(/\bb: \[[^\]]+\]/, `b: ${pt(warp(b))}`); const c = get(l, "curve"); if (c) { const q = warp(c), h = (A ? 0.5 : 0) + (B ? 0.5 : 0); r = r.replace(/\bcurve: \[[^\]]+\]/, `curve: ${pt([c[0] + (q[0] - c[0]) * h, c[1] + (q[1] - c[1]) * h])}`); } return r; });
  md = md.slice(0, i) + out.join("\n") + md.slice(e); console.log("옮긴 도로", n, "다리", main.filter(Boolean).length); }
// ── 선로 ──
const W = Q.map((q, i) => [q[0] + N[i][0] * dz(q[1]), q[1] + N[i][1] * dz(q[1])]), at = (z) => Q.reduce((b, q, i) => (Math.abs(q[1] - z) < Math.abs(Q[b][1] - z) ? i : b), 0);
const line = (z0, z1, d) => { const a = at(z0), b = at(z1), n = Math.round((b - a) * 2 / d); return Array.from({ length: n + 1 }, (_, k) => W[Math.round(a + ((b - a) * k) / n)]); };
for (const [nm, z0, z1] of [["3호선 옥수역 북쪽 고가", 1826, 2076.2], ["3호선 동호대교 철교", 2385.95, 3929.8]]) { const re = new RegExp(`(name: "${nm}", pts: )\\[\\[.*?\\]\\]`); if (!re.test(md)) throw nm; md = md.replace(re, (_, h) => `${h}[${line(z0, z1, 50).map(pt).join(", ")}]`); }
md = md.replace(/(\{ name: "3호선 동호대교 철교".*)/, "$1 // [3호선 맞춤]");
// ── 출구 표지 · 다리 밑 정류장 · 모델 버전 ──
for (const id of [573, 1787]) md = md.replace(new RegExp(`(\\{ id: ${id}, .*?\\bx: )${num}(, z: )${num}`), (_, a, x, b, z) => { const q = warp([+x, +z]); return a + f1(q[0]) + b + f1(q[1]); });
for (const id of [660, 661]) md = md.replace(new RegExp(`(\\{ id: ${id}, [^\\n]*?)(, ver: "\\w+")? \\}`), (_, a) => `${a}, ver: "${VER}" }`);
fs.writeFileSync(`${ROOT}/map_data.js`, md);
// ── 열차가 서는 자리 ──
{ const i = rj.indexOf('  "place_옥수역_3호선.glb": {'), e = rj.indexOf("\n    ] },", i); let s = rj.slice(i, e);
  s = s.replace(/\[(-?[\d.]+), (-?[\d.]+)\](?=[,\]])/g, (m, x, z, o) => { if (/dir: $/.test(s.slice(o - 5, o))) return m; const q = warp([+x + O[0], +z + O[1]]); return `[${(q[0] - O[0]).toFixed(2).replace(/\.?0+$/, "")}, ${(q[1] - O[1]).toFixed(2).replace(/\.?0+$/, "")}]`; });
  const R = [...s.matchAll(/path: (\[\[.*?\]\])/g)].map((m) => JSON.parse(m[1])), dir = (a, b) => { const l = Math.hypot(a[0] - b[0], a[1] - b[1]); return `[${((a[0] - b[0]) / l).toFixed(4)}, ${((a[1] - b[1]) / l).toFixed(4)}]`; };
  s = s.replace(/(북쪽 선로", dir: )\[[^\]]+\]/, `$1${dir(R[0][0], R[0][1])}`).replace(/(남쪽 선로", dir: )\[[^\]]+\]/, `$1${dir(R[0].at(-1), R[0].at(-2))}`); rj = rj.slice(0, i) + s + rj.slice(e); fs.writeFileSync(`${ROOT}/railway.js`, rj); }
// ── 모델 ──
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const segD = (p, a, b) => { const dx = b[0] - a[0], dy = b[1] - a[1], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy))); return Math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t); };
const CO = JSON.parse(process.env.CORRIDOR), inCo = (p) => CO.some((b, i) => i && segD(p, CO[i - 1], b) < 7.5);
for (const [file, wt] of [["place_옥수역_3호선.glb", (x, y, z, k) => (u) => (Math.abs(u) > 47 ? 0 : k === "pave" && y < 3.2 && u < -36.4 ? 0 : 1)], ["place_옥수역_경의중앙선.glb", (x, y, z) => (u) => (inCo([x, z]) ? Math.max(0, Math.min(1, (70 + u) / 40)) : 0)]]) {
  const F = `${ROOT}/models/${file}`, d = await io.read(F); let n = 0, mx = 0;
  for (const nd of d.getRoot().listNodes()) { const m = nd.getMesh(); if (!m) continue; const M = nd.getWorldMatrix(), k = M[0]; if (Math.abs(M[1]) + Math.abs(M[2]) + Math.abs(M[4]) > 1e-6) throw "돌아간 노드";
    // 양자화 범위를 넘지 않게 실수로 바꿔 옮긴 뒤 다시 압축한다
    for (const pr of m.listPrimitives()) { const P = pr.getAttribute("POSITION"), nm = pr.getMaterial().getName(), c = P.getCount(), A = new Float32Array(c * 3), e = []; for (let i = 0; i < c; i++) { P.getElement(i, e); const x = e[0] * k + M[12] + O[0], y = e[1] * k + M[13], z = e[2] * k + M[14] + O[1], q = warp([x, z], wt(x, y, z, nm)), s = Math.hypot(q[0] - x, q[1] - z); if (s > 0.01) n++; mx = Math.max(mx, s); A.set([q[0] - O[0], y, q[1] - O[1]], i * 3); } P.setNormalized(false).setArray(A); }
    nd.setTranslation([0, 0, 0]).setScale([1, 1, 1]); }
  const tmp = process.env.TMPDIR2 + "/" + file; d.getRoot().listExtensionsUsed().filter((x) => ["EXT_meshopt_compression", "KHR_mesh_quantization"].includes(x.extensionName)).forEach((x) => x.dispose()); await io.write(tmp, d); console.log(file, "옮긴 점", n, "최대", mx.toFixed(2)); }
