// 118~121동 GLB에서 새로 만든 상가(밑동)와 겹치는 옛 상가 부분만 덜어 낸다: node clip.mjs 입력 출력 '[[x,z],…]'(밑동 네모, GLB m) 지붕높이
// 새로 받은 GLB에 상가가 없으면 아무것도 안 덜어 내므로 그대로 돌려도 된다
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import { prune } from "@gltf-transform/functions";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const [, , a, b, poly, top] = process.argv, P = JSON.parse(poly), io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(a); let cut = 0, all = 0;
const inside = (x, z) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < ((P[j][0] - P[i][0]) * (z - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
for (const n of d.getRoot().listNodes()) {
  const m = n.getMesh(); if (!m) continue; if (/^(Shop\d|ShopSign|Loggia|Br_|Skybridge|Pk_|L\d_(Pedestrian)?Skybridge|L\d_RetailGarageGate)/.test(n.getName())) { n.setMesh(null); console.log("뺌", n.getName()); continue; } /* 옛 상가 간판·유리·연결다리·주차장 입구 */ const M = n.getWorldMatrix();
  for (const p of m.listPrimitives()) {
    const sem = p.listSemantics(), src = sem.map((k) => p.getAttribute(k)), add = sem.map(() => []), pos = p.getAttribute("POSITION"), ix = p.getIndices(), n0 = pos.getCount(), N = ix ? ix.getCount() : n0, keep = [], v = [0, 0, 0]; let nv = n0, hit = false;
    const mix = (i, j, t) => { src.forEach((q, k) => { const e = [], f = []; q.getElement(i, e); q.getElement(j, f); add[k].push(...e.map((x, r) => x + (f[r] - x) * t)); }); return nv++; };      // 두 꼭짓점 사이 새 꼭짓점
    for (let i = 0; i < N; i += 3) {
      const t = [0, 1, 2].map((k) => (ix ? ix.getScalar(i + k) : i + k)), W = t.map((k) => { pos.getElement(k, v); return [0, 1, 2].map((r) => M[r] * v[0] + M[4 + r] * v[1] + M[8 + r] * v[2] + M[12 + r]); }), c = [0, 2].map((r) => (W[0][r] + W[1][r] + W[2][r]) / 3), ys = W.map((w) => w[1]); all++;
      if (Math.min(...ys) >= +top || !inside(...c)) { keep.push(...t); continue; }
      cut++; hit = true; if (Math.max(...ys) <= +top + .02) continue;
      const Q = [];                                      // 지붕 높이에 걸친 면은 위쪽만 남긴다
      for (let k = 0; k < 3; k++) { const a = ys[k] - top, j = (k + 1) % 3, e = ys[j] - top; if (a >= 0) Q.push(t[k]); if (a * e < 0) Q.push(mix(t[k], t[j], a / (a - e))); }
      for (let k = 1; k + 1 < Q.length; k++) keep.push(Q[0], Q[k], Q[k + 1]);
    }
    if (nv > n0) src.forEach((q, k) => { const o = q.getArray(), w = new o.constructor(o.length + add[k].length); w.set(o); const u = q.getNormalized() ? { Int8Array: 127, Uint8Array: 255, Int16Array: 32767, Uint16Array: 65535 }[o.constructor.name] || 1 : 1; w.set(add[k].map((x) => x * u), o.length); p.setAttribute(sem[k], q.clone().setArray(w)); });
    if (hit) { const acc = d.createAccessor().setType("SCALAR").setArray(new Uint32Array(keep)).setBuffer(d.getRoot().listBuffers()[0]); p.setIndices(acc); if (!keep.length) p.dispose(); }
  }
  if (!m.listPrimitives().length) n.setMesh(null);
}
await d.transform(prune()); await io.write(b, d); console.log(b, "삼각형", all, "덜어 냄", cut);
