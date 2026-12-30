// 동 GLB의 길이·폭을 스카이뷰 윤곽에 맞춰 늘이고 줄인다(높이는 그대로): node warp.mjs 입력.glb 출력.glb '{"pre","an","b","rot","sx","sz"}' — 값은 warp.json
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(process.argv[2]), w = JSON.parse(process.argv[4]);
const R = Math.PI / 180, rot = (x, z, a) => [x * Math.cos(a) - z * Math.sin(a), x * Math.sin(a) + z * Math.cos(a)], f = (v, b, [p, q]) => (v < b ? (v - b) * p : (v - b) * q);
const pos = (x, z) => { [x, z] = rot(x, z, (-w.pre - w.an) * R); return rot(f(x, w.b[0], w.sx), f(z, w.b[1], w.sz), w.rot * R); }, dir = (x, z) => rot(...rot(x, z, (-w.pre - w.an) * R), w.rot * R);
const used = new Map(), root = d.getRoot(), scene = root.getDefaultScene() || root.listScenes()[0], out = d.createNode("dong");
for (const n of root.listNodes()) {
  const m = n.getMesh(); if (!m) continue; const M = n.getWorldMatrix(), I = d.createMesh(m.getName()), det = M[0] * (M[5] * M[10] - M[6] * M[9]) - M[4] * (M[1] * M[10] - M[2] * M[9]) + M[8] * (M[1] * M[6] - M[2] * M[5]);
  for (const p0 of m.listPrimitives()) {
    const p = p0.clone(), P = p0.getAttribute("POSITION"), N = p0.getAttribute("NORMAL"), a = new Float32Array(P.getCount() * 3), e = [];
    for (let i = 0; i < P.getCount(); i++) { P.getElement(i, e); const x = M[0] * e[0] + M[4] * e[1] + M[8] * e[2] + M[12], y = M[1] * e[0] + M[5] * e[1] + M[9] * e[2] + M[13], z = M[2] * e[0] + M[6] * e[1] + M[10] * e[2] + M[14], q = pos(x, z); a.set([q[0], y, q[1]], i * 3); }
    p.setAttribute("POSITION", d.createAccessor().setType("VEC3").setArray(a).setBuffer(root.listBuffers()[0]));
    if (N) { const b = new Float32Array(N.getCount() * 3); for (let i = 0; i < N.getCount(); i++) { N.getElement(i, e); const x = M[0] * e[0] + M[4] * e[1] + M[8] * e[2], y = M[1] * e[0] + M[5] * e[1] + M[9] * e[2], z = M[2] * e[0] + M[6] * e[1] + M[10] * e[2], l = Math.hypot(x, y, z) || 1, q = dir(x / l, z / l); b.set([q[0], y / l, q[1]], i * 3); } p.setAttribute("NORMAL", d.createAccessor().setType("VEC3").setArray(b).setBuffer(root.listBuffers()[0])); }
    if (det < 0) console.warn("뒤집힌 노드", n.getName()); if (p0.getAttribute("TANGENT")) p.setAttribute("TANGENT", null); I.addPrimitive(p);
  }
  out.addChild(d.createNode(n.getName()).setMesh(I)); n.setMesh(null);
}
for (const c of scene.listChildren()) scene.removeChild(c); scene.addChild(out); await io.write(process.argv[3], d);
