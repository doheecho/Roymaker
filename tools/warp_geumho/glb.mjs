// 모델 꼭짓점을 새 자리로 옮긴다: node glb.mjs 작업.json (run.py가 만든다). 무늬는 건드리지 않고, 압축돼 있던 것은 다시 압축한다
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { dequantize, quantize, meshopt } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import fs from "fs";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const J = JSON.parse(fs.readFileSync(process.argv[2])), { x0, z0, q, nx, nz } = J.grid, b = fs.readFileSync(J.grid.file), G = new Float32Array(b.buffer, b.byteOffset, nx * nz * 2);
const uv = (x, z) => { const u = (x - x0) / q, v = (z - z0) / q, i = Math.max(0, Math.min(nx - 2, Math.floor(u))), j = Math.max(0, Math.min(nz - 2, Math.floor(v))), p = Math.max(0, Math.min(1, u - i)), r = Math.max(0, Math.min(1, v - j)), k = j * nx + i, n = nx * nz, f = (o) => (G[o + k] * (1 - p) + G[o + k + 1] * p) * (1 - r) + (G[o + k + nx] * (1 - p) + G[o + k + nx + 1] * p) * r; return [f(0), f(n)]; };
const pd = (P, x, z) => { let c = false, d = 1e9; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [ax, az] = P[j], [bx, bz] = P[i]; if (bz > z !== az > z && x < ((ax - bx) * (z - bz)) / (az - bz) + bx) c = !c; const t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2 || 1))); d = Math.min(d, Math.hypot(x - ax - t * (bx - ax), z - az - t * (bz - az))); } return c ? 0 : d; };
const inv = (m) => { const [a, b, c, , d, e, f, , g, h, i, , x, y, z] = m, A = e * i - f * h, B = f * g - d * i, C = d * h - e * g, D = a * A + b * B + c * C; const r = [A / D, (c * h - b * i) / D, (b * f - c * e) / D, B / D, (a * i - c * g) / D, (c * d - a * f) / D, C / D, (b * g - a * h) / D, (a * e - b * d) / D]; return (X, Y, Z) => { X -= x; Y -= y; Z -= z; return [r[0] * X + r[3] * Y + r[6] * Z, r[1] * X + r[4] * Y + r[7] * Z, r[2] * X + r[5] * Y + r[8] * Z]; }; };
for (const w of J.jobs) {
  const doc = await io.read(w.in), root = doc.getRoot(), packed = root.listExtensionsUsed().some((e) => e.extensionName === "EXT_meshopt_compression"); await doc.transform(dequantize());
  const a = ((w.rot ?? 0) * Math.PI) / 180, ca = Math.cos(a), sa = Math.sin(a); let mv = 0, nv = 0, comps = 0; const used = new Map(), accs = new Map();
  for (const nd of root.listNodes()) {
    let me = nd.getMesh(); if (!me) continue;
    if (used.has(me)) { const c = me.clone(); for (const pr of me.listPrimitives()) { c.removePrimitive(pr); const k = pr.clone(); k.setAttribute("POSITION", used.get(pr).clone()); c.addPrimitive(k); } nd.setMesh(c); me = c; } else { used.set(me, 1); for (const pr of me.listPrimitives()) { const A = pr.getAttribute("POSITION"); if (accs.has(A)) { const k = accs.get(A).clone(); pr.setAttribute("POSITION", k); used.set(pr, k.clone()); } else { accs.set(A, A.clone()); used.set(pr, A.clone()); } } }
    const M = nd.getWorldMatrix(), iM = inv(M);
    for (const pr of me.listPrimitives()) {
      const A = pr.getAttribute("POSITION"), n = A.getCount(), src = A.getArray(), out = new Float32Array(n * 3), X = new Float64Array(n), Y = new Float64Array(n), Z = new Float64Array(n);
      for (let i = 0; i < n; i++) { const x = src[3 * i], y = src[3 * i + 1], z = src[3 * i + 2], lx = M[0] * x + M[4] * y + M[8] * z + M[12], ly = M[1] * x + M[5] * y + M[9] * z + M[13], lz = M[2] * x + M[6] * y + M[10] * z + M[14]; X[i] = w.x + w.s * (lx * ca + lz * sa); Y[i] = ly; Z[i] = w.z + w.s * (-lx * sa + lz * ca); }
      let D = null;
      if (w.rigid) { // 간판: 동에 붙은 것은 그 동만큼 통째로, 나머지는 벽(땅 GLB)과 같은 이동장을 따른다
        const p = Int32Array.from({ length: n }, (_, i) => i), fd = (i) => { while (p[i] !== i) i = p[i] = p[p[i]]; return i; }, key = new Map(), I = pr.getIndices(); for (let i = 0; i < n; i++) { const k = `${X[i].toFixed(2)},${Y[i].toFixed(2)},${Z[i].toFixed(2)}`; if (key.has(k)) p[fd(i)] = fd(key.get(k)); else key.set(k, i); }
        const m = I ? I.getCount() : n, at = (t) => (I ? I.getScalar(t) : t); for (let t = 0; t < m; t += 3) { p[fd(at(t))] = fd(at(t + 1)); p[fd(at(t + 1))] = fd(at(t + 2)); }
        const B = new Map(); for (let i = 0; i < n; i++) { const r = fd(i), c = B.get(r) ?? [1e9, -1e9, 1e9, -1e9]; c[0] = Math.min(c[0], X[i]); c[1] = Math.max(c[1], X[i]); c[2] = Math.min(c[2], Z[i]); c[3] = Math.max(c[3], Z[i]); B.set(r, c); }
        const E = new Map(); for (const [r, c] of B) { const cx = (c[0] + c[1]) / 2, cz = (c[2] + c[3]) / 2; let best = [5, null]; for (const [P, d] of w.rigid) { if (w.mixed && (Math.min(...P.map((q) => q[0])) > c[0] + 6 || Math.max(...P.map((q) => q[0])) < c[1] - 6 || Math.min(...P.map((q) => q[1])) > c[2] + 6 || Math.max(...P.map((q) => q[1])) < c[3] - 6)) continue; const e = pd(P, cx, cz); if (e < best[0]) best = [e, d]; } E.set(r, best[1]); comps++; }
        D = (i) => E.get(fd(i));
      }
      for (let i = 0; i < n; i++) { const [dx, dz] = (D && D(i)) || uv(X[i], Z[i]); mv = Math.max(mv, Math.hypot(dx, dz)); const gx = (X[i] + dx - w.nx) / w.s, gz = (Z[i] + dz - w.nz) / w.s, l = iM(gx * ca - gz * sa, Y[i], gx * sa + gz * ca); out[3 * i] = l[0]; out[3 * i + 1] = l[1]; out[3 * i + 2] = l[2]; }
      A.setArray(out).setNormalized(false); nv += n;
    }
  }
  if (w.mixed) await doc.transform(quantize()); if (packed) await doc.transform(meshopt({ encoder: MeshoptEncoder, level: "medium" })); await io.write(w.out, doc);
  console.log(w.out.split("/").pop(), "이동 최대", mv.toFixed(1), "꼭짓점", nv, comps ? `조각 ${comps}` : "", packed ? "압축" : "그대로", (fs.statSync(w.in).size / 1e6).toFixed(2), "→", (fs.statSync(w.out).size / 1e6).toFixed(2), "MB");
}
