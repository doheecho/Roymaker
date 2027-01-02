// 옮긴 뒤 새 도로 위로 넘어온 땅 조각을 도려낸다: node clip.mjs 작업.json  {jobs: [{in, out, x, z, s, polys: [볼록 다각형(raw)]}]}
// 걸친 삼각형은 다각형 바깥 부분만 남기고, 나무처럼 통째로 안에 든 덩어리는 그대로 빠진다
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { dequantize, prune, quantize } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import fs from "fs";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
for (const w of JSON.parse(fs.readFileSync(process.argv[2])).jobs) {
  const d = await io.read(w.in); let cut = 0, split = 0;
  for (const n of d.getRoot().listNodes()) { const me = n.getMesh(); if (!me) continue; const M = n.getWorldMatrix();
    for (const p of me.listPrimitives()) {
      const A = p.getAttribute("POSITION"), I = p.getIndices(), sem = p.listSemantics(), at = sem.map((k) => p.getAttribute(k)), v = [0, 0, 0], R = [], lx = (e) => { A.getElement(e, v); return [w.x + w.s * (M[0] * v[0] + M[4] * v[1] + M[8] * v[2] + M[12]), w.z + w.s * (M[2] * v[0] + M[6] * v[1] + M[10] * v[2] + M[14])]; };
      const keep = [], extra = []; let touched = false; // extra: 새 꼭짓점 = [a, b, c, 무게3]
      for (let i = 0; i < I.getCount(); i += 3) {
        const t = [0, 1, 2].map((j) => I.getScalar(i + j)), q = t.map(lx); let out = [], ins = [q.map((c, j) => ({ c, b: [0, 1, 2].map((k) => +(k === j)) }))], hit = false;
        for (const P of w.polys) { const s = Math.sign(P.reduce((a, c, k) => { const e = P[(k + 1) % P.length]; return a + c[0] * e[1] - e[0] * c[1]; }, 0)), nxt = [];
          for (const poly of ins) { let cur = poly; const outs = []; for (let k = 0; k < P.length && cur.length; k++) { const a = P[k], b = P[(k + 1) % P.length], f = (c) => s * ((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])), I_ = [], O_ = []; for (let j = 0; j < cur.length; j++) { const g = cur[j], h = cur[(j + 1) % cur.length], x = f(g.c), y = f(h.c); (x >= 0 ? I_ : O_).push(g); if (x >= 0 !== y >= 0) { const r = x / (x - y), m = { c: g.c.map((z, u) => z + (h.c[u] - z) * r), b: g.b.map((z, u) => z + (h.b[u] - z) * r) }; I_.push(m); O_.push(m); } } if (O_.length > 2) outs.push(O_); cur = I_.length > 2 ? I_ : []; }
            if (cur.length) { hit = true; nxt.push(...outs); } else nxt.push(poly); } ins = nxt; }
        if (!hit) { keep.push(...t); continue; } touched = true; if (!ins.length) { cut++; continue; } split++;
        for (const poly of ins) for (let j = 1; j + 1 < poly.length; j++) for (const g of [poly[0], poly[j], poly[j + 1]]) { keep.push(-1 - extra.length); extra.push([t, g.b]); } }
      if (!touched) continue; if (!keep.length) { me.removePrimitive(p); continue; }
      const N = A.getCount(); if (extra.length) sem.forEach((k, u) => { const a = at[u], z = a.getElementSize(), arr = new Float32Array((N + extra.length) * z), e = new Array(z).fill(0); for (let i = 0; i < N; i++) { a.getElement(i, e); arr.set(e, i * z); } extra.forEach(([t, b], i) => { const r = new Array(z).fill(0); t.forEach((g, j) => { a.getElement(g, e); for (let c = 0; c < z; c++) r[c] += e[c] * b[j]; }); arr.set(r, (N + i) * z); }); p.setAttribute(k, d.createAccessor().setType(a.getType()).setArray(arr).setBuffer(a.getBuffer())); });
      p.setIndices(d.createAccessor().setType("SCALAR").setArray(new Uint32Array(keep.map((i) => (i < 0 ? N - 1 - i : i)))).setBuffer(I.getBuffer()));
    } }
  await d.transform(prune({ keepAttributes: true, keepLeaves: true })); await io.write(w.out, d); console.log(w.out.split("/").pop(), "뺌", cut, "자름", split, (fs.statSync(w.in).size / 1e6).toFixed(2), "→", (fs.statSync(w.out).size / 1e6).toFixed(2), "MB");
}
