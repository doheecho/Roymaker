// GLB에서 네모 구역 안의 삼각형만 떼어 낸다: node strip.mjs 입력 출력 x0,x1,y0,y1,z0,z1 재질,재질|*
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { prune } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import fs from "fs";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), [, , a, b, bx, ms] = process.argv, d = await io.read(a), B = bx.split(",").map(Number), M = ms.split(",");
for (const n of d.getRoot().listNodes()) { const m = n.getMesh(); if (!m) continue; const t = n.getWorldTranslation(), s = n.getWorldScale();
  for (const p of m.listPrimitives()) { const nm = p.getMaterial()?.getName(); if (ms !== "*" && !M.includes(nm)) continue; const P = p.getAttribute("POSITION"), I = p.getIndices(), N = I ? I.getCount() : P.getCount(), K = [], v = [];
    const inn = (i) => { P.getElement(i, v); return [0, 1, 2].every((k) => { const q = v[k] * s[k] + t[k]; return q >= B[2 * k] && q <= B[2 * k + 1]; }); }; let c = 0;
    for (let i = 0; i < N; i += 3) { const T = [0, 1, 2].map((k) => (I ? I.getScalar(i + k) : i + k)); T.every(inn) ? c++ : K.push(...T); }
    if (!c) continue; console.log(nm, "뗀 삼각형", c, "/", N / 3); if (!K.length) { p.dispose(); continue; } const ix = d.createAccessor().setType("SCALAR").setArray(P.getCount() > 65535 ? new Uint32Array(K) : new Uint16Array(K)).setBuffer(P.getBuffer()); p.setIndices(ix); }
  if (!m.listPrimitives().length) n.dispose(); }
await d.transform(prune()); await io.write(b, d); console.log(b, (fs.statSync(b).size / 1e6).toFixed(2) + "MB");
