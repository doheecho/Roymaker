// 금호로를 브이월드 자리(서쪽)로 옮기면서 길에 걸리는 이웃 모델 점을 함께 민다: node neighbors.mjs 모델.glb 결과.glb — 2027-01-02에 한 번 적용함. 다시 돌리면 두 번 밀린다. 압축된 모델은 결과를 pack.mjs로 다시 줄인다
// 금호로 서쪽 주택가(요양원 건물·주유소·작은 정비소) / 힐스테이트 간판(요양원·주유소 + 인문아카데미·스포츠센터·펌프장 간판은 apply_map.py의 MOVE와 같은 만큼)
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { dequantize } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const S = 1.55, OX = 290, OZ = 1380, Z = [ // [x0, x1, z0, z1, 미는 dx, dz, 도는 각(도), 도는 중심]
  [139.5, 172, 1212, 1243.5, -4, 0], [106, 142.5, 1296, 1319.6, -9, 0], [122, 142, 1320.4, 1341, -16, -3]], SG = [[140, 172, 1420, 1445, -5.5, -5.5, -6, [158.6, 1455.6]], [100, 180, 1500, 1580, -11.5, -4, -6, [156.7, 1548.8]], [95, 150, 1585, 1640, -20, 0]];
const d = await io.read(process.argv[2]); await d.transform(dequantize()); const sign = /간판/.test(process.argv[2]), ZZ = sign ? [...Z, ...SG] : Z; let n = 0;
for (const nd of d.getRoot().listNodes()) { const me = nd.getMesh(); if (!me) continue; const M = nd.getWorldMatrix(); if (Math.abs(M[1]) + Math.abs(M[2]) + Math.abs(M[4]) + Math.abs(M[6]) + Math.abs(M[8]) + Math.abs(M[9]) > 1e-6) throw new Error("돌아간 노드");
  for (const p of me.listPrimitives()) { const A = p.getAttribute("POSITION"), I = p.getIndices(), N = A.getCount(), v = [0, 0, 0], par = Array.from({ length: N }, (_, i) => i), f = (i) => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }, c = I ? I.getCount() : N, at = (t) => (I ? I.getScalar(t) : t); // 면 조각(이어진 점 묶음)마다 가운데로 어느 건물인지 정한다
    for (let t = 0; t < c; t += 3) { par[f(at(t + 1))] = f(at(t)); par[f(at(t + 2))] = f(at(t)); } const G = new Map();
    for (let i = 0; i < N; i++) { A.getElement(i, v); const r = f(i), g = G.get(r) ?? G.set(r, { i: [], x: 0, z: 0 }).get(r); g.i.push(i); g.x += (M[0] * v[0] + M[12]) * S + OX; g.z += (M[10] * v[2] + M[14]) * S + OZ; }
    for (const g of G.values()) { const x = g.x / g.i.length, z = g.z / g.i.length, q = ZZ.find((q) => x > q[0] && x < q[1] && z > q[2] && z < q[3]); if (!q) continue; const a = ((q[6] ?? 0) * Math.PI) / 180, [cx, cz] = q[7] ?? [0, 0];
      for (const i of g.i) { A.getElement(i, v); const X = (M[0] * v[0] + M[12]) * S + OX - cx, Y = (M[10] * v[2] + M[14]) * S + OZ - cz; v[0] = ((X * Math.cos(a) + Y * Math.sin(a) + cx + q[4] - OX) / S - M[12]) / M[0]; v[2] = ((-X * Math.sin(a) + Y * Math.cos(a) + cz + q[5] - OZ) / S - M[14]) / M[10]; A.setElement(i, v); n++; } } } }
await io.write(process.argv[3], d); console.log(process.argv[2], "옮긴 점", n);
