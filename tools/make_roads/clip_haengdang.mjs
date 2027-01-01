// 행당1동 블록 바닥 가운데 새 옆길(성동지하차도 남서쪽 오른쪽) 위로 나온 조각을 옆길 보도 바깥선에서 잘라 낸다. 한 번 자르면 다시 돌려도 그대로다
//   NODE_PATH 쪽에 @gltf-transform/core·extensions, meshoptimizer 필요 (tools/simple_trees.mjs와 같다)
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const FILE = new URL("../../models/place_행당1동블록.glb", import.meta.url).pathname, PX = 1540, PZ = -900, SC = 1.56;
const file = decodeURIComponent(FILE), io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const doc = await io.read(file), O = [1413.7, -1006.5], U = [0.6817, -0.7316], N = [0.7316, 0.6817], EDGE = 24.2; // 갈림 기준점 · 진행 방향 · 오른쪽 · 보도 바깥선
let cut = 0;
for (const node of doc.getRoot().listNodes()) {
  const mesh = node.getMesh(); if (!mesh) continue;
  const M = node.getWorldMatrix(), v = [];
  for (const pr of mesh.listPrimitives()) {
    if (!["walkg", "asphalt"].includes(pr.getMaterial()?.getName())) continue;
    const P = pr.getAttribute("POSITION"), ix = pr.getIndices(), I = ix ? [...ix.getArray()] : Array.from({ length: P.getCount() }, (_, i) => i);
    const sems = pr.listSemantics(), acc = sems.map((s) => pr.getAttribute(s)), arr = acc.map((a) => [...a.getArray()]), sz = acc.map((a) => a.getElementSize());
    let n = P.getCount();
    const ar = (i) => { P.getElement(i, v); const x = PX + (M[0] * v[0] + M[4] * v[1] + M[8] * v[2] + M[12]) * SC - O[0], z = PZ + (M[2] * v[0] + M[6] * v[1] + M[10] * v[2] + M[14]) * SC - O[1]; return [x * U[0] + z * U[1], x * N[0] + z * N[1]]; };
    const lerp = (a, b, t) => { arr.forEach((A, k) => { for (let c = 0; c < sz[k]; c++) { const q = A[a * sz[k] + c] * (1 - t) + A[b * sz[k] + c] * t; A.push(acc[k].getComponentType() === 5126 ? q : Math.round(q)); } }); return n++; };
    const out = [];
    for (let t = 0; t < I.length; t += 3) {
      const T = [I[t], I[t + 1], I[t + 2]], Q = T.map(ar), al = (Q[0][0] + Q[1][0] + Q[2][0]) / 3;
      if (al < -60 || al > 126 || Math.min(...Q.map((q) => q[1])) > EDGE - 0.05 || Math.max(...Q.map((q) => q[1])) < -EDGE) { out.push(...T); continue; }
      cut++;
      const keep = [];
      for (let k = 0; k < 3; k++) { const a = k, b = (k + 1) % 3, da = Q[a][1] - EDGE, db = Q[b][1] - EDGE; if (da >= 0) keep.push(T[a]); if (da >= 0 !== db >= 0) keep.push(lerp(T[a], T[b], da / (da - db))); }
      for (let k = 1; k + 1 < keep.length; k++) out.push(keep[0], keep[k], keep[k + 1]);
    }
    acc.forEach((a, k) => { const C = a.getArray().constructor, c = a.clone().setArray(new C(arr[k])); pr.setAttribute(sems[k], c); });
    const J = doc.createAccessor().setType("SCALAR").setArray(n > 65535 ? new Uint32Array(out) : new Uint16Array(out)).setBuffer(doc.getRoot().listBuffers()[0]);
    pr.setIndices(J);
  }
}
console.log("자른 조각", cut);
if (cut) await io.write(file, doc);
