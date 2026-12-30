// 101동 GLB에 붙어 있던 상가 포디움·옥상 마당·현금인출기 부스를 덜어 낸다(동 본체는 그대로): node clip101.mjs 입력 출력 foot.json 높이
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import { prune } from "@gltf-transform/functions"; import fs from "fs";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const [, , a, b, fj, top] = process.argv, P = JSON.parse(fs.readFileSync(fj))["101"], io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(a); let cut = 0, all = 0;
const near = (x, z) => { let c = false, m = 1e9; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [ax, az] = P[i], [bx, bz] = P[j]; if ((az > z) !== (bz > z) && x < ((bx - ax) * (z - az)) / (bz - az) + ax) c = !c; const t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2 || 1))); m = Math.min(m, Math.hypot(ax + t * (bx - ax) - x, az + t * (bz - az) - z)); } return c || m < 0.75; };
for (const n of d.getRoot().listNodes()) {
  const m = n.getMesh(); if (!m) continue; const M = n.getWorldMatrix();
  for (const p of m.listPrimitives()) {
    const pos = p.getAttribute("POSITION"), ix = p.getIndices(), N = ix ? ix.getCount() : pos.getCount(), keep = [], v = [0, 0, 0];
    for (let i = 0; i < N; i += 3) {
      const t = [0, 1, 2].map((k) => (ix ? ix.getScalar(i + k) : i + k)), W = t.map((k) => { pos.getElement(k, v); return [0, 1, 2].map((r) => M[r] * v[0] + M[4 + r] * v[1] + M[8 + r] * v[2] + M[12 + r]); }); all++;
      if (Math.max(...W.map((w) => w[1])) < +top && W.some((w) => !near(w[0], w[2]))) { cut++; continue; } keep.push(...t);
    }
    if (keep.length === N) continue; if (!keep.length) { p.dispose(); continue; } p.setIndices(d.createAccessor().setType("SCALAR").setArray(new Uint32Array(keep)).setBuffer(d.getRoot().listBuffers()[0]));
  }
  if (!m.listPrimitives().length) n.setMesh(null);
}
await d.transform(prune()); await io.write(b, d); console.log("101동 삼각형", all, "덜어 냄", cut);
