// 동 GLB를 지도 윤곽에 맞춰 놓는다(디자인·높이는 그대로): node tower.mjs 입력.glb 출력.glb '{"rot","sx","sz","mx","mz"}' — 값은 reg.json. mx·mz = -1이면 좌우·앞뒤를 뒤집고, 벽 숫자 판은 글자가 바로 읽히게 되돌린다
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(process.argv[2]), w = JSON.parse(process.argv[4]);
const r = (w.rot * Math.PI) / 180, C = Math.cos(r), N0 = Math.sin(r), kx = w.mx * w.sx, kz = w.mz * w.sz, flip = w.mx * w.mz < 0;
const pos = (x, z) => { x *= kx; z *= kz; return [x * C - z * N0, x * N0 + z * C]; }, dir = (x, z) => { x /= kx; z /= kz; return [x * C - z * N0, x * N0 + z * C]; };
const root = d.getRoot(), scene = root.getDefaultScene() || root.listScenes()[0], out = d.createNode("dong"), buf = root.listBuffers()[0]; let signs = 0;
for (const n of root.listNodes()) {
  const m = n.getMesh(); if (!m) continue; const M = n.getWorldMatrix(), I = d.createMesh(m.getName());
  for (const p0 of m.listPrimitives()) {
    const p = p0.clone(), P = p0.getAttribute("POSITION"), N = p0.getAttribute("NORMAL"), c = P.getCount(), a = new Float32Array(c * 3), e = [];
    for (let i = 0; i < c; i++) { P.getElement(i, e); const q = pos(M[0] * e[0] + M[4] * e[1] + M[8] * e[2] + M[12], M[2] * e[0] + M[6] * e[1] + M[10] * e[2] + M[14]); a.set([q[0], M[1] * e[0] + M[5] * e[1] + M[9] * e[2] + M[13], q[1]], i * 3); }
    p.setAttribute("POSITION", d.createAccessor().setType("VEC3").setArray(a).setBuffer(buf));
    if (N) { const b = new Float32Array(c * 3); for (let i = 0; i < c; i++) { N.getElement(i, e); const y = M[1] * e[0] + M[5] * e[1] + M[9] * e[2], q = dir(M[0] * e[0] + M[4] * e[1] + M[8] * e[2], M[2] * e[0] + M[6] * e[1] + M[10] * e[2]), l = Math.hypot(q[0], y, q[1]) || 1; b.set([q[0] / l, y / l, q[1] / l], i * 3); } p.setAttribute("NORMAL", d.createAccessor().setType("VEC3").setArray(b).setBuffer(buf)); }
    if (flip) {
      const ix = p0.getIndices(), src = ix ? ix.getArray() : Uint32Array.from({ length: c }, (_, i) => i), t = new Uint32Array(src.length); for (let i = 0; i < src.length; i += 3) { t[i] = src[i]; t[i + 1] = src[i + 2]; t[i + 2] = src[i + 1]; }
      p.setIndices(d.createAccessor().setType("SCALAR").setArray(t).setBuffer(buf)); const T = p0.getAttribute("TEXCOORD_0");
      if (c === 4 && T) { const u = new Float32Array(8); for (let i = 0; i < 4; i++) { T.getElement(i, e); u.set([1 - e[0], e[1]], i * 2); } p.setAttribute("TEXCOORD_0", d.createAccessor().setType("VEC2").setArray(u).setBuffer(buf)); signs++; }
    }
    I.addPrimitive(p);
  }
  out.addChild(d.createNode(n.getName()).setMesh(I)); n.setMesh(null);
}
for (const c of scene.listChildren()) scene.removeChild(c); scene.addChild(out); await io.write(process.argv[3], d); console.log(process.argv[3], "글자 판", signs);
