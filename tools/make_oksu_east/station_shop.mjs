// 옥수역 3호선 모델에 들어 있던 어림 상가(어울림 상가 자리)를 떼어 낸다. 한 번만 돌리면 된다(다시 돌려도 그대로)
// 그 옆 보도(pave)는 독서당로40길 서쪽 가장자리에서 끊는다. python3 layout.py --r40 > r40.json 다음
// node station_shop.mjs 옥수역_3호선.glb r40.json  (gltf-transform이 든 폴더에서)
import fs from "fs"; import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const F = process.argv[2], io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(F), O = [-912, 2296], c = [-843, 2234.5], f = [0.985, -0.17], r = [0.17, 0.985]; let cut = 0;
for (const n of d.getRoot().listNodes()) { const m = n.getMesh(); if (!m) continue; const W = n.getWorldMatrix(); for (const p of m.listPrimitives()) {
  if (!["stoneW", "plant", "shop", "sign"].includes(p.getMaterial()?.getName())) continue; const P = p.getAttribute("POSITION"), I = p.getIndices(), e = [], keep = [];
  const inB = (i) => { P.getElement(i, e); const x = W[0] * e[0] + W[4] * e[1] + W[8] * e[2] + W[12] + O[0] - c[0], z = W[2] * e[0] + W[6] * e[1] + W[10] * e[2] + W[14] + O[1] - c[1]; return Math.abs(x * f[0] + z * f[1]) < 43.5 && Math.abs(x * r[0] + z * r[1]) < 7.6; };
  for (let i = 0; i < I.getCount(); i += 3) { const t = [0, 1, 2].map((k) => I.getScalar(i + k)); if (t.every(inB)) cut++; else keep.push(...t); }
  I.setArray(I.getArray().constructor.from(keep)); } }
const L = JSON.parse(fs.readFileSync(process.argv[3])), edge = (z) => { for (let i = 1; i < L.length; i++) if (z >= L[i - 1][1] && z <= L[i][1]) return L[i - 1][0] + ((z - L[i - 1][1]) / (L[i][1] - L[i - 1][1])) * (L[i][0] - L[i - 1][0]); return null; }; let mv = 0;
for (const n of d.getRoot().listNodes()) { const m = n.getMesh(); if (!m) continue; const W = n.getWorldMatrix(); for (const p of m.listPrimitives()) { if (p.getMaterial()?.getName() !== "pave") continue; const P = p.getAttribute("POSITION"), e = [];
  for (let i = 0; i < P.getCount(); i++) { P.getElement(i, e); const x = W[0] * e[0] + W[4] * e[1] + W[8] * e[2] + W[12] + O[0], z = W[2] * e[0] + W[6] * e[1] + W[10] * e[2] + W[14] + O[1], q = z < 2240 && z > 2000 ? edge(z) : null; if (q !== null && x > q + 0.05 && x < q + 30) { e[0] += (q - x) / W[0]; P.setElement(i, e); mv++; } } } }
console.log("지운 삼각형", cut, "당긴 보도 점", mv); if (cut || mv) await io.write(F, d);
