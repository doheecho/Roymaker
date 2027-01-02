// 숭례문·소월로가 제자리로 가면서 새 소월로 동쪽에 외따로 남은 땅·작은 건물 조각을 모델에서 뺀다(다각형 안에 온전히 든 삼각형만)
// node cut.mjs 작업.json  {poly: raw 다각형, jobs: [{in, out, x, z, s}]}
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { prune } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import fs from "fs";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const J = JSON.parse(fs.readFileSync(process.argv[2])), P = J.poly, inP = (x, z) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [a, b] = P[j], [u, v] = P[i]; if (v > z !== b > z && x < ((a - u) * (z - v)) / (b - v) + u) c = !c; } return c; };
for (const w of J.jobs) {
  const d = await io.read(w.in); let cut = 0;
  for (const n of d.getRoot().listNodes()) { const me = n.getMesh(); if (!me) continue; const M = n.getWorldMatrix(), v = [0, 0, 0];
    for (const p of me.listPrimitives()) { const A = p.getAttribute("POSITION"), I = p.getIndices(), m = I.getCount(), keep = [];
      for (let i = 0; i < m; i += 3) { let k = 0; for (let j = 0; j < 3; j++) { A.getElement(I.getScalar(i + j), v); if (inP(w.x + w.s * (M[0] * v[0] + M[4] * v[1] + M[8] * v[2] + M[12]), w.z + w.s * (M[2] * v[0] + M[6] * v[1] + M[10] * v[2] + M[14]))) k++; } if (k === 3) cut++; else keep.push(I.getScalar(i), I.getScalar(i + 1), I.getScalar(i + 2)); }
      if (keep.length === m) continue; if (!keep.length) { me.removePrimitive(p); continue; } const T = I.getArray().constructor; p.setIndices(d.createAccessor().setType("SCALAR").setArray(new T(keep)).setBuffer(I.getBuffer())); } }
  await d.transform(prune({ keepAttributes: true, keepLeaves: true })); await io.write(w.out, d); console.log(w.out.split("/").pop(), "뺀 삼각형", cut, (fs.statSync(w.in).size / 1e6).toFixed(2), "→", (fs.statSync(w.out).size / 1e6).toFixed(2), "MB");
}
