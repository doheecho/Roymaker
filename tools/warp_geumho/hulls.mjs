// 이 구역 모델의 바닥 윤곽(볼록 껍질, raw)을 잰다: node hulls.mjs 저장소 출력.json
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder } from "meshoptimizer"; import fs from "fs"; import { pathToFileURL } from "url";
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder }); const R = process.argv[2];
fs.copyFileSync(R + "/map_data.js", "/tmp/_md.mjs"); const m = await import(pathToFileURL("/tmp/_md.mjs")); const out = [];
const hull = (P) => { P.sort((a, b) => a[0] - b[0] || a[1] - b[1]); const c = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), h = (Q) => { const r = []; for (const p of Q) { while (r.length > 1 && c(r.at(-2), r.at(-1), p) <= 0) r.pop(); r.push(p); } r.pop(); return r; }; return [...h(P), ...h([...P].reverse())]; };
for (const p of m.PLACES) {
  if (!p.model || p.x < -420 || p.x > 1300 || p.z < -250 || p.z > 1800 || /asset_/.test(p.model)) continue;
  const f = `${R}/${p.model}`; if (!fs.existsSync(f)) { console.log("없음", p.model); continue; }
  const d = await io.read(f), P = [], names = []; const s = p.scaleRatio ?? 1, a = ((p.rotationDeg ?? 0) * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a); let ymax = -1e9, n = 0;
  for (const nd of d.getRoot().listNodes()) { if (/pivot|hinge|arm/i.test(nd.getName())) names.push(nd.getName()); const me = nd.getMesh(); if (!me) continue; const M = nd.getWorldMatrix(); for (const pr of me.listPrimitives()) { const A = pr.getAttribute("POSITION"), v = [0, 0, 0]; n += A.getCount(); for (let i = 0; i < A.getCount(); i++) { A.getElement(i, v); const X = M[0] * v[0] + M[4] * v[1] + M[8] * v[2] + M[12], Y = M[1] * v[0] + M[5] * v[1] + M[9] * v[2] + M[13], Z = M[2] * v[0] + M[6] * v[1] + M[10] * v[2] + M[14]; if (Y > ymax) ymax = Y; P.push([p.x + s * (X * ca + Z * sa), p.z + s * (-X * sa + Z * ca)]); } } }
  const h = hull(P); out.push({ id: p.id, name: p.name, model: p.model, x: p.x, z: p.z, s, rot: p.rotationDeg ?? null, ver: p.ver ?? null, terrain: p.terrain, hasScale: p.scaleRatio != null, n, ymax, piv: names.slice(0, 4), hull: h.map((q) => q.map((v) => Math.round(v * 10) / 10)) });
}
fs.writeFileSync(process.argv[3], JSON.stringify(out));
