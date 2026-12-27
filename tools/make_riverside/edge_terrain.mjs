// 지형 GLB가 끝나는 바깥(북쪽 중랑천 서울시계 1.2km, 동쪽 한강 서울시계 3.5km)을 가장자리 높이로 이어 붙인 땅
// node edge_terrain.mjs → models/GameMap_ngii_edge.glb (좌표는 GameMap_ngii.glb와 같은 로컬 단위)
import { NodeIO, Document } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder } from "meshoptimizer"; import path from "path"; import { fileURLToPath } from "url";
const M = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../models/");
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder });
const X0 = -26619.6829, X1 = 12433.3267, Z0 = -17263.143, Z1 = 8393.776, NZ = -19300, EX = 17450, north = new Map(), east = new Map();
for (const f of ["GameMap_ngii.glb", "GameMap_ngii_west.glb"]) {
  const d = await io.read(M + f);
  for (const n of d.getRoot().listNodes()) {
    const m = n.getMesh(); if (!m) continue;
    const t = n.getTranslation(), s = n.getScale();
    for (const p of m.listPrimitives()) { const a = p.getAttribute("POSITION"), v = []; for (let i = 0; i < a.getCount(); i++) { a.getElement(i, v); const x = t[0] + v[0] * s[0], y = t[1] + v[1] * s[1], z = t[2] + v[2] * s[2]; if (Math.abs(z - Z0) < 1.5) north.set(Math.round(x), y); if (Math.abs(x - X1) < 1.5) east.set(Math.round(z), y); } }
  }
}
const N = [...north].sort((a, b) => a[0] - b[0]), E = [...east].sort((a, b) => a[0] - b[0]);
console.log("가장자리 점", N.length, E.length, N[0], N.at(-1), E[0], E.at(-1));
const blur = (h, r) => h.map((_, i) => { let s = 0, w = 0; for (let k = -r; k <= r; k++) { const v = h[Math.min(h.length - 1, Math.max(0, i + k))], q = 1 - Math.abs(k) / (r + 1); s += v * q; w += q; } return s / w; });
const D = [0, 45, 120, 260, 480, 800, 1250, 1900, 2800, 5017], doc = new Document(), buf = doc.createBuffer(), mat = doc.createMaterial("땅끝").setBaseColorFactor([0.075, 0.11, 0.07, 1]).setRoughnessFactor(1).setMetallicFactor(0), scene = doc.createScene();
const sheet = (name, line, dist, at) => {
  const h0 = line.map((q) => q[1]), pos = [], idx = [], n = line.length;
  dist.forEach((d, r) => { const h = r === 0 ? h0 : blur(h0, [0, 1, 2, 4, 6, 9, 13, 18, 24, 30][r]); line.forEach((q, i) => { const [x, z] = at(q[0], d); pos.push(x, h[i], z); }); });
  for (let r = 0; r + 1 < dist.length; r++) for (let i = 0; i + 1 < n; i++) { const a = r * n + i, b = a + 1, c = a + n, e = c + 1; const P = (k) => [pos[k * 3], pos[k * 3 + 2]], A = P(a), B = P(b), Cc = P(c), up = (B[0] - A[0]) * (Cc[1] - A[1]) - (B[1] - A[1]) * (Cc[0] - A[0]) < 0; up ? idx.push(a, b, c, b, e, c) : idx.push(a, c, b, b, c, e); }
  const nor = new Float32Array(pos.length); for (let t = 0; t < idx.length; t += 3) { const [a, b, c] = [idx[t] * 3, idx[t + 1] * 3, idx[t + 2] * 3], u = [0, 1, 2].map((k) => pos[b + k] - pos[a + k]), v = [0, 1, 2].map((k) => pos[c + k] - pos[a + k]), q = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; for (const o of [a, b, c]) for (let k = 0; k < 3; k++) nor[o + k] += q[k]; }
  for (let i = 0; i < nor.length; i += 3) { const l = Math.hypot(nor[i], nor[i + 1], nor[i + 2]) || 1; for (let k = 0; k < 3; k++) nor[i + k] /= l; }
  const uv = new Float32Array((pos.length / 3) * 2); for (let i = 0; i < pos.length / 3; i++) { uv[i * 2] = pos[i * 3] / 1000; uv[i * 2 + 1] = pos[i * 3 + 2] / 1000; }
  const A = (t, a) => doc.createAccessor().setType(t).setArray(a).setBuffer(buf);
  const prim = doc.createPrimitive().setAttribute("POSITION", A("VEC3", new Float32Array(pos))).setAttribute("NORMAL", A("VEC3", nor)).setAttribute("TEXCOORD_0", A("VEC2", uv)).setIndices(A("SCALAR", new Uint32Array(idx))).setMaterial(mat);
  scene.addChild(doc.createNode(name).setMesh(doc.createMesh(name).addPrimitive(prim)));
  console.log(name, pos.length / 3, idx.length / 3);
};
const nd = [...D.filter((d) => d < Z0 - NZ - 60), Z0 - NZ];
sheet("NGII_EDGE_N", N, nd, (x, d) => [x, Z0 - d]);
sheet("NGII_EDGE_E", E, D, (z, d) => [X1 + d * (EX - X1) / 5017, z]);
const cy = E[0][1]; sheet("NGII_EDGE_NE", nd.map((d) => [Z0 - d, cy]).reverse(), D, (z, d) => [X1 + d * (EX - X1) / 5017, z]);
await io.write(M + "GameMap_ngii_edge.glb", doc);
