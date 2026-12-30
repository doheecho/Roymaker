// 받은 GLB를 손질하기 쉽게: 압축·양자화를 풀고 노드 변환을 정점에 굽는다. node bake.mjs 입력 출력 '뺄 이름 정규식' '남길 이름 정규식'
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import { prune, dequantize, unpartition } from "@gltf-transform/functions";
await MeshoptDecoder.ready; const [, , a, b, re] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(a), R = re ? new RegExp(re) : null, root = d.getRoot(), sc = root.getDefaultScene() || root.listScenes()[0]; let cut = 0;
await d.transform(dequantize());
const L = root.listNodes().filter((n) => n.getMesh()).map((n) => [n, n.getWorldMatrix(), n.getMesh()]), buf = root.listBuffers()[0], out = [];
for (const [n, M, m0] of L) {
  const nm = n.getName() || m0.getName() || ""; if (R && R.test(nm)) { cut++; continue; }
  const m = d.createMesh(nm); const det = M[0] * (M[5] * M[10] - M[6] * M[9]) - M[4] * (M[1] * M[10] - M[2] * M[9]) + M[8] * (M[1] * M[6] - M[2] * M[5]);
  for (const p0 of m0.listPrimitives()) {
    const p = d.createPrimitive().setMaterial(p0.getMaterial()).setMode(p0.getMode()), I = p0.getIndices(), P = p0.getAttribute("POSITION"), c = I ? I.getCount() : P.getCount(), v = [0, 0, 0], o = new Float32Array(P.getCount() * 3), nn = new Float32Array(P.getCount() * 3), N = p0.getAttribute("NORMAL");
    for (let i = 0; i < P.getCount(); i++) { P.getElement(i, v); for (let k = 0; k < 3; k++) o[i * 3 + k] = M[k] * v[0] + M[4 + k] * v[1] + M[8 + k] * v[2] + M[12 + k]; if (N) { N.getElement(i, v); const q = [0, 1, 2].map((k) => M[k] * v[0] + M[4 + k] * v[1] + M[8 + k] * v[2]), l = Math.hypot(...q) || 1; for (let k = 0; k < 3; k++) nn[i * 3 + k] = q[k] / l; } }
    const ix = new Uint32Array(c); for (let i = 0; i < c; i++) ix[i] = I ? I.getScalar(i) : i; if (det < 0) for (let i = 0; i + 2 < c; i += 3) [ix[i + 1], ix[i + 2]] = [ix[i + 2], ix[i + 1]];
    p.setIndices(d.createAccessor().setType("SCALAR").setArray(ix).setBuffer(buf)).setAttribute("POSITION", d.createAccessor().setType("VEC3").setArray(o).setBuffer(buf)); if (N) p.setAttribute("NORMAL", d.createAccessor().setType("VEC3").setArray(nn).setBuffer(buf));
    for (const s of p0.listSemantics()) if (s.startsWith("TEXCOORD") || s.startsWith("COLOR")) { const A = p0.getAttribute(s); p.setAttribute(s, d.createAccessor().setType(A.getType()).setArray(A.getArray().slice()).setNormalized(A.getNormalized()).setBuffer(buf)); }
    m.addPrimitive(p);
  }
  out.push(d.createNode(nm).setMesh(m));
}
for (const n of sc.listChildren()) sc.removeChild(n); for (const n of root.listNodes()) if (!out.includes(n)) n.dispose(); for (const n of out) sc.addChild(n);
await d.transform(prune({ keepAttributes: true }), unpartition()); for (const e of root.listExtensionsUsed()) if (/meshopt|quantization/.test(e.extensionName)) e.dispose();
await io.write(b, d); console.log(b.split("/").pop(), "노드", out.length, "뺌", cut, root.listExtensionsUsed().map((e) => e.extensionName).join());
