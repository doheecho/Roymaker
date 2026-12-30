// 기존 GLB를 건물 묶음마다 스카이뷰 윤곽에 맞춰 늘인다: node fit.mjs models폴더 출력폴더 [이름…]  (값은 layout.py가 만드는 fit.json)
// 무늬·간판은 그대로 두고 점 위치만 옮긴다. 결과 좌표 = (게임 raw − 장소 자리) / S
import fs from "fs"; import path from "path"; import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { prune, weld, meshopt } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const [, , src, out, spec, ...only] = process.argv, F = JSON.parse(fs.readFileSync(spec));
const inPoly = (P, x, z) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < ((P[j][0] - P[i][0]) * (z - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
const segD = (a, b, x, z) => { const dx = b[0] - a[0], dz = b[1] - a[1], t = Math.max(0, Math.min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(a[0] + dx * t - x, a[1] + dz * t - z); };
const polyD = (P, x, z) => (inPoly(P, x, z) ? 0 : Math.min(...P.map((p, i) => segD(p, P[(i + 1) % P.length], x, z))));
const tris = (g) => (g._t ??= g.f.map(([a, b, c]) => { const [A, B, C] = [a, b, c].map((i) => g.s[i]), [D, E, G] = [a, b, c].map((i) => g.d[i]), k = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]); // 삼각형마다 affine
  const m = [0, 1].map((q) => { const u = E[q] - D[q], v = G[q] - D[q], p = (u * (C[1] - A[1]) - v * (B[1] - A[1])) / k, r = (v * (B[0] - A[0]) - u * (C[0] - A[0])) / k; return [p, r, D[q] - p * A[0] - r * A[1]]; }); return { P: [A, B, C], m, k: Math.abs(k) }; }).filter((t) => t.k > 0.05));
const mat = (g, x, z) => { if (g.t === "aff") return g.m; let b = null, d = Infinity; for (const t of tris(g)) { const e = polyD(t.P, x, z); if (e < d) { d = e; b = t; if (!e) break; } } return b.m; };
const yy = (Y, y) => { let i = 0; while (i < Y.length - 2 && y > Y[i + 1][0]) i++; const [a, b] = [Y[i], Y[i + 1]]; return a[1] + ((y - a[0]) / (b[0] - a[0])) * (b[1] - a[1]); };
for (const [k, f] of Object.entries(F)) {
  if (only.length && !only.includes(k)) continue;
  const d = await io.read(path.join(src, f.glb + ".glb")), root = d.getRoot(), scene = root.getDefaultScene() || root.listScenes()[0], top = d.createNode(k), S = f.S, use = {};
  for (const g of f.groups) if (g.re) g._r = new RegExp(g.re);
  for (const n of root.listNodes()) {
    const mesh = n.getMesh(); if (!mesh) continue; const M = n.getWorldMatrix(), e = [], W = (v) => [M[0] * v[0] + M[4] * v[1] + M[8] * v[2] + M[12], M[1] * v[0] + M[5] * v[1] + M[9] * v[2] + M[13], M[2] * v[0] + M[6] * v[1] + M[10] * v[2] + M[14]];
    const name = n.getName() && !/^mesh_/.test(n.getName()) ? n.getName() : mesh.getName() || ""; let g = f.groups.find((q) => q._r && name && q._r.test(name)); let cx = 0, cz = 0, c = 0;
    for (const p of mesh.listPrimitives()) { const a = p.getAttribute("POSITION"); for (let i = 0; i < a.getCount(); i++) { const w = W(a.getElement(i, e)); cx += w[0]; cz += w[2]; c++; } } cx /= c; cz /= c;
    if (!g) { const L = f.groups.filter((q) => q.poly); if (!L.length) g = f.groups.find((q) => q.re === "."); else g = L.map((q) => [polyD(q.poly, cx, cz), q]).sort((a, b) => a[0] - b[0])[0][1]; }
    const gi = f.groups.indexOf(g); (use[gi] ??= []).push(name || `(${cx.toFixed(0)},${cz.toFixed(0)})`); if (g.drop) { n.setMesh(null); continue; }
    const I = d.createMesh(name);
    for (const p0 of mesh.listPrimitives()) {
      const p = p0.clone(), P = p0.getAttribute("POSITION"), N = p0.getAttribute("NORMAL"), a = new Float32Array(P.getCount() * 3), b = N && new Float32Array(P.getCount() * 3), ix = p0.getIndices(), nt = ix ? ix.getCount() / 3 : P.getCount() / 3, own = new Int32Array(P.getCount()).fill(-1);
      for (let i = 0; i < nt; i++) for (let j = 0; j < 3; j++) own[ix ? ix.getScalar(i * 3 + j) : i * 3 + j] = i;
      for (let i = 0; i < P.getCount(); i++) {
        const w = W(P.getElement(i, e)), m = mat(g, w[0], w[2]), h = yy(g.y, w[1]); a.set([(m[0][0] * w[0] + m[0][1] * w[2] + m[0][2] - f.at[0]) / S, (h - f.h) / S, (m[1][0] * w[0] + m[1][1] * w[2] + m[1][2] - f.at[1]) / S], i * 3);
        if (N) { N.getElement(i, e); const q = [M[0] * e[0] + M[4] * e[1] + M[8] * e[2], M[1] * e[0] + M[5] * e[1] + M[9] * e[2], M[2] * e[0] + M[6] * e[1] + M[10] * e[2]], A = m[0][0], B = m[0][1], C = m[1][0], D = m[1][1], k = A * D - B * C, sy = (yy(g.y, w[1] + 0.01) - h) / 0.01; let v = [(D * q[0] - C * q[2]) / k, q[1] / sy, (-B * q[0] + A * q[2]) / k]; const l = Math.hypot(...v) || 1; b.set(v.map((t) => t / l), i * 3); }
      }
      const acc = (arr) => d.createAccessor().setType("VEC3").setArray(arr).setBuffer(root.listBuffers()[0]); p.setAttribute("POSITION", acc(a)); if (N) p.setAttribute("NORMAL", acc(b)); if (p0.getAttribute("TANGENT")) p.setAttribute("TANGENT", null); I.addPrimitive(p);
    }
    top.addChild(d.createNode(name).setMesh(I)); n.setMesh(null);
  }
  for (const c of scene.listChildren()) scene.removeChild(c); scene.addChild(top); await d.transform(prune(), weld(), meshopt({ encoder: MeshoptEncoder, level: "medium" }));
  const o = path.join(out, `place_남단_${{ fire: "119안전센터", shops: "난계로상가", church: "성동중앙교회", a117: "117동", school: "금호고등학교" }[k]}.glb`); await io.write(o, d); console.log(o, (fs.statSync(o).size / 1e6).toFixed(2) + "MB", Object.entries(use).map(([i, v]) => `${i}:${v.length}`).join(" "));
  if (process.env.V) for (const [i, v] of Object.entries(use)) if (f.groups[i].poly) console.log("   ", i, v.join(" | "));
}
