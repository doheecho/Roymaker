// 이미 있던 상가·아파트 GLB 손보기 — node glbs.mjs 출력폴더 원본폴더 [원본 블루라군.glb]
//  · 블루라군: 간판·앞면·발코니·가게는 그대로 두고, 스카이뷰와 다른 뒤쪽 몸통(벽·지붕)만 실제 윤곽으로 다시 세운다
//  · 105동: 긴 쪽만 실제 길이(위성 지붕 92 raw)로 줄인다. 106·107동은 무늬만 압축
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { dedup, prune, weld, textureCompress } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import sharp from "sharp"; import fs from "fs"; import path from "path";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), [, , out, raw, lg] = process.argv;
for (const k of [105, 106, 107]) {
  const f = `${raw}/raw${k}.glb`; if (!fs.existsSync(f)) continue; const d = await io.read(f), sc = d.getRoot().getDefaultScene() || d.getRoot().listScenes()[0];
  if (k === 105) { const p = d.createNode("길이맞춤").setScale([61.3 / 78.15, 1, 1]), r = d.createNode("바로세움"), a = -6.47 * Math.PI / 360; r.setRotation([0, Math.sin(a), 0, Math.cos(a)]); for (const c of sc.listChildren()) { sc.removeChild(c); r.addChild(c); } p.addChild(r); sc.addChild(p); }
  await d.transform(dedup(), prune(), weld(), textureCompress({ encoder: sharp, targetFormat: "webp", resize: [1024, 1024], quality: 88 })); await io.write(`${out}/apt${k}.glb`, d); console.log(k, (fs.statSync(`${out}/apt${k}.glb`).size / 1e6).toFixed(2) + "MB");
}
if (lg) {
  const d = await io.read(lg), R = d.getRoot(), N = Object.fromEntries(R.listNodes().map((n) => [n.getName(), n])), mat = (n) => N[n].getMesh().listPrimitives()[0].getMaterial(), wall = mat("Rear_NE"), brick = mat("Main_NE_Left"), roof = mat("Main_Roof"), cap = mat("Parapet_NW");
  const P = [[-14.9, -1.3], [1, 14.6], [4, 11.6], [7, 14.7], [13.9, 7.7], [17.5, 7.5], [25.3, 1.1], [18.8, -6.6], [13.5, -7.8], [7.6, -6], [-3.1, -3.1], [-6.5, -2], [-10.9, -5.3]], kept = [0, 1, 2, 3], buf = R.listBuffers()[0], geo = new Map();
  const seg = (p, a, b) => { const u = [b[0] - a[0], b[1] - a[1]], t = Math.max(0, Math.min(1, ((p[0] - a[0]) * u[0] + (p[1] - a[1]) * u[1]) / (u[0] ** 2 + u[1] ** 2))); return Math.hypot(p[0] - a[0] - u[0] * t, p[1] - a[1] - u[1] * t); };
  const drop = new Set(["Main_NW", "Main_Roof", "Parapet_NW", "WingSE_NE", "WingSE_Roof", "Rear_NW", "Rear_SE", "Rear_NE", "Rear_Roof", "Main_NE_Left", "Main_NE_Step", "Rear_ParapetNE", "Rear_ParapetNW", "Rear_ParapetSE"]); let gone = 0;
  for (const n of R.listNodes()) {
    const nm = n.getName(), m = n.getMesh(); if (!m) continue; let x = drop.has(nm);
    if (!x && /^W_/.test(nm)) { const M = n.getWorldMatrix(), lo = [9e9, 9e9], hi = [-9e9, -9e9], v = []; for (const p of m.listPrimitives()) { const a = p.getAttribute("POSITION"); for (let i = 0; i < a.getCount(); i++) { a.getElement(i, v); [0, 2].forEach((j, q) => { const w = M[j] * v[0] + M[4 + j] * v[1] + M[8 + j] * v[2] + M[12 + j]; lo[q] = Math.min(lo[q], w); hi[q] = Math.max(hi[q], w); }); } } const c = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2]; x = Math.min(...kept.map((i) => seg(c, P[i], P[i + 1])), seg(c, [-11.6, -4.6], P[0])) > .55; }
    if (x) { gone++; n.setMesh(null); }
  }
  const quad = (m, q, uv) => { const g = geo.get(m) || geo.set(m, { p: [], n: [], u: [], i: [] }).get(m), a = q[0], e = (i) => [0, 1, 2].map((j) => q[i][j] - a[j]), x = e(1), y = e(2), n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = Math.hypot(...n), o = g.p.length / 3; q.forEach((v, k) => { g.p.push(...v); g.n.push(...n.map((t) => t / l)); g.u.push(...uv[k]); }); for (let k = 1; k < q.length - 1; k++) g.i.push(o, o + k, o + k + 1); };
  const y0 = -2.5, H = 13.45, Rf = 12.9; let run = 0;
  for (let i = 4; i < P.length; i++) {              // 뒤쪽 벽(예전 뒷벽 무늬를 같은 배율로)
    const a = P[i], b = P[(i + 1) % P.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]), n = [-(b[1] - a[1]) / L, (b[0] - a[0]) / L], u0 = 0, u1 = Math.max(1, Math.round(L / 6.5)) * .5; run += L;
    quad(wall, [[a[0], 0, a[1]], [b[0], 0, b[1]], [b[0], H, b[1]], [a[0], H, a[1]]], [[u0, 0], [u1, 0], [u1, 1], [u0, 1]]); quad(brick, [[a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], 0, b[1]], [a[0], 0, a[1]]], [[0, 0], [L / 4, 0], [L / 4, .6], [0, .6]]);
    const p = a.map((v, k) => v - n[k] * .25), q = b.map((v, k) => v - n[k] * .25); quad(cap, [[q[0], Rf, q[1]], [p[0], Rf, p[1]], [p[0], H, p[1]], [q[0], H, q[1]]], [[0, 0], [1, 0], [1, 1], [0, 1]]); quad(cap, [[a[0], H, a[1]], [b[0], H, b[1]], [q[0], H, q[1]], [p[0], H, p[1]]], [[0, 0], [1, 0], [1, 1], [0, 1]]);
  }
  const T = (i) => [P[i][0], Rf, P[i][1]], uv = (i) => [P[i][0] / 11, P[i][1] / 11];        // 지붕: 오목한 자리를 나눠 덮는다
  for (const t of [[0, 1, 2, 10, 11], [2, 3, 4, 9, 10], [4, 5, 8, 9], [5, 6, 7, 8], [11, 12, 0]]) quad(roof, t.map(T), t.map(uv));
  const nd = d.createNode("뒤쪽몸통_스카이뷰"), me = d.createMesh("뒤쪽몸통"); for (const [m, g] of geo) me.addPrimitive(d.createPrimitive().setMaterial(m).setIndices(d.createAccessor().setType("SCALAR").setArray(new Uint16Array(g.i)).setBuffer(buf)).setAttribute("POSITION", d.createAccessor().setType("VEC3").setArray(new Float32Array(g.p)).setBuffer(buf)).setAttribute("NORMAL", d.createAccessor().setType("VEC3").setArray(new Float32Array(g.n)).setBuffer(buf)).setAttribute("TEXCOORD_0", d.createAccessor().setType("VEC2").setArray(new Float32Array(g.u)).setBuffer(buf)));
  nd.setMesh(me); (R.getDefaultScene() || R.listScenes()[0]).addChild(nd); if (N.Roof_Penthouse) { const t = N.Roof_Penthouse.getTranslation(), up = N.Roof_Penthouse.getParentNode()?.getWorldScale?.() || [1, 1, 1]; N.Roof_Penthouse.setTranslation([t[0] - 1 / up[0], t[1] + .2 / up[1], t[2] + 4 / up[2]]); }
  await d.transform(prune()); await io.write(`${out}/lagoon.glb`, d); console.log("블루라군 뺀 조각", gone, (fs.statSync(`${out}/lagoon.glb`).size / 1e6).toFixed(2) + "MB");
}
