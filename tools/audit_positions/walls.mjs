// 모든 장소 GLB의 "벽 선"(높이 3m 넘는 세로 면의 바닥 선)을 raw로 뽑는다
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder } from "meshoptimizer"; import fs from "fs"; import { pathToFileURL } from "url";
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder }); const R = process.argv[2];
fs.copyFileSync(R + "/map_data.js", "/tmp/_md2.mjs"); const m = await import(pathToFileURL("/tmp/_md2.mjs")); const out = []; let bad = 0;
const memo = new Map();
for (const p of m.PLACES) {
  if (!p.model || !/models\/place_/.test(p.model) || /간판/.test(p.model)) continue; const f = `${R}/${p.model}`; if (!fs.existsSync(f)) { bad++; continue; }
  let W = memo.get(f);
  if (!W) { W = [];
    let d; try { d = await io.read(f); } catch (e) { bad++; continue; }
    for (const nd of d.getRoot().listNodes()) { const me = nd.getMesh(); if (!me) continue; const M = nd.getWorldMatrix(); for (const pr of me.listPrimitives()) {
      const mn = (pr.getMaterial()?.getName() || "") ; if (/leaf|tree|grass|잎|나무/i.test(mn)) continue; const A = pr.getAttribute("POSITION"), I = pr.getIndices(), n = A.getCount(), v = [0, 0, 0], X = new Float64Array(n * 3);
      for (let i = 0; i < n; i++) { A.getElement(i, v); X[3 * i] = M[0] * v[0] + M[4] * v[1] + M[8] * v[2] + M[12]; X[3 * i + 1] = M[1] * v[0] + M[5] * v[1] + M[9] * v[2] + M[13]; X[3 * i + 2] = M[2] * v[0] + M[6] * v[1] + M[10] * v[2] + M[14]; }
      const c = I ? I.getCount() : n, at = (t) => (I ? I.getScalar(t) : t);
      for (let t = 0; t < c; t += 3) { const q = [at(t), at(t + 1), at(t + 2)].map((i) => [X[3 * i], X[3 * i + 1], X[3 * i + 2]]), [a, b, e] = q; const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [e[0] - a[0], e[1] - a[1], e[2] - a[2]], nx = u[1] * w[2] - u[2] * w[1], ny = u[2] * w[0] - u[0] * w[2], nz = u[0] * w[1] - u[1] * w[0], L = Math.hypot(nx, ny, nz); if (!L || Math.abs(ny) / L > .1) continue;
        const ys = q.map((r) => r[1]), h = Math.max(...ys) - Math.min(...ys); if (h < 3) continue; let best = [0, 0, 1]; for (const [i, j] of [[0, 1], [1, 2], [0, 2]]) { const dd = Math.hypot(q[i][0] - q[j][0], q[i][2] - q[j][2]); if (dd > best[0]) best = [dd, i, j]; } if (best[0] < 3) continue;
        W.push([q[best[1]][0], q[best[1]][2], q[best[2]][0], q[best[2]][2]]); } } }
    memo.set(f, W); }
  const s = p.scaleRatio ?? 1, a = ((p.rotationDeg ?? 0) * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a), tr = (x, z) => [p.x + s * (x * ca + z * sa), p.z + s * (-x * sa + z * ca)], seen = new Set(), S = [];
  for (const [x0, z0, x1, z1] of W) { const A = tr(x0, z0), B = tr(x1, z1), k = [...A, ...B].map((v) => Math.round(v * 2) / 2); const key = k[0] < k[2] || (k[0] === k[2] && k[1] < k[3]) ? k.join() : [k[2], k[3], k[0], k[1]].join(); if (seen.has(key)) continue; seen.add(key); S.push(key.split(",").map(Number)); }
  out.push({ id: p.id, name: p.name, model: p.model.slice(13, -4), x: p.x, z: p.z, s, hs: p.scaleRatio != null, w: S });
}
fs.writeFileSync(process.argv[3], JSON.stringify(out)); console.log(out.length, "못 읽음", bad, "선", out.reduce((a, o) => a + o.w.length, 0), "scale 없음", out.filter((o) => !o.hs).length);
