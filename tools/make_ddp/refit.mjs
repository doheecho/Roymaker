// node refit.mjs 풀어낸.glb refit.json 출력.glb — refit.py가 정한 자리로 꼭짓점을 옮기고, 목록에 없는 조각은 뺀다
import { NodeIO, Document } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { prune, dedup } from "@gltf-transform/functions"; import fs from "fs";
const [, , SRC, PLAN, OUT] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS), d = await io.read(SRC), root = d.getRoot(), scene = root.listScenes()[0], buf = root.listBuffers()[0], plan = JSON.parse(fs.readFileSync(PLAN)).parts;
const list = []; const walk = (n, det) => { const s = n.getScale(), k = det * Math.sign(s[0] * s[1] * s[2]); const m = n.getMesh(); if (m) m.listPrimitives().forEach((p) => list.push([n, p, k])); n.listChildren().forEach((c) => walk(c, k)); }; scene.listChildren().forEach((n) => walk(n, 1));
const top = d.createNode("DDP");
const raw = (s, T) => new T(new Uint8Array(Buffer.from(s, "base64")).buffer), ac = (a, t) => d.createAccessor().setArray(a).setType(t).setBuffer(buf);
for (const q of plan.filter((q) => q.new)) { // 새로 덮는 지붕: 재질만 원본에서 빌린다
  const P = raw(q.p, Float32Array), I = raw(q.idx, Uint32Array), N = new Float32Array(P.length); for (let i = 0; i < I.length; i += 3) { const [a, b, e] = [I[i] * 3, I[i + 1] * 3, I[i + 2] * 3], u = [0, 1, 2].map((j) => P[b + j] - P[a + j]), v = [0, 1, 2].map((j) => P[e + j] - P[a + j]), w = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; for (const t of [a, b, e]) for (let j = 0; j < 3; j++) N[t + j] += w[j]; }
  for (let i = 0; i < N.length; i += 3) { const l = Math.hypot(N[i], N[i + 1], N[i + 2]) || 1; N[i] /= l; N[i + 1] /= l; N[i + 2] /= l; }
  top.addChild(d.createNode(q.new).setMesh(d.createMesh(q.new).addPrimitive(d.createPrimitive().setMaterial(list[q.src][1].getMaterial()).setIndices(ac(I, "SCALAR")).setAttribute("POSITION", ac(P, "VEC3")).setAttribute("NORMAL", ac(N, "VEC3")).setAttribute("TEXCOORD_0", ac(raw(q.uv, Float32Array), "VEC2")))));
}
for (const q of plan.filter((q) => !q.new)) {
  const [n, p, det] = list[q.i], P = new Float32Array(new Uint8Array(Buffer.from(q.p, "base64")).buffer), c = p.getAttribute("POSITION").getCount(); if (P.length !== c * 3) throw n.getName() + " 꼭짓점 수가 다름";
  let I = p.getIndices() ? Uint32Array.from(p.getIndices().getArray()) : Uint32Array.from({ length: c }, (_, i) => i); if ((det < 0) !== !!q.flip) for (let i = 0; i < I.length; i += 3) [I[i], I[i + 2]] = [I[i + 2], I[i]];
  const N = new Float32Array(P.length), key = new Map(), at = new Int32Array(c), old = p.getAttribute("NORMAL"); // 법선은 새 모양으로 다시: 같은 자리 + 원래 법선이 비슷한 점끼리 묶는다
  const o = [0, 0, 0]; for (let i = 0; i < c; i++) { old && old.getElement(i, o); const k = [0, 1, 2].map((j) => Math.round(P[i * 3 + j] * 500)).join() + (q.smooth ? "" : "|" + o.map((v) => Math.round(v * 3)).join()); if (!key.has(k)) key.set(k, i); at[i] = key.get(k); }
  for (let i = 0; i < I.length; i += 3) { const [a, b, e] = [I[i] * 3, I[i + 1] * 3, I[i + 2] * 3], u = [0, 1, 2].map((j) => P[b + j] - P[a + j]), v = [0, 1, 2].map((j) => P[e + j] - P[a + j]), w = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]; for (const t of [I[i], I[i + 1], I[i + 2]]) for (let j = 0; j < 3; j++) N[at[t] * 3 + j] += w[j]; }
  const M = new Float32Array(N.length); for (let i = 0; i < c; i++) { const k = at[i] * 3, l = Math.hypot(N[k], N[k + 1], N[k + 2]) || 1; for (let j = 0; j < 3; j++) M[i * 3 + j] = N[k + j] / l; }
  const np = d.createPrimitive().setMaterial(p.getMaterial()).setIndices(ac(I, "SCALAR")).setAttribute("POSITION", ac(P, "VEC3")).setAttribute("NORMAL", ac(M, "VEC3")), uv = p.getAttribute("TEXCOORD_0"); if (uv) np.setAttribute("TEXCOORD_0", uv);
  top.addChild(d.createNode(n.getName()).setMesh(d.createMesh(n.getName()).addPrimitive(np)));
}
for (const [n, p] of list) if (/^FM_Canopy(Top|Edge)$/.test(n.getName())) p.getMaterial().setBaseColorFactor([0.62, 0.63, 0.62, 1]).setMetallicFactor(0.1).setRoughnessFactor(0.6); // 스카이뷰·거리뷰의 옥상 처마는 밝은 회색
list.find(([n]) => n.getName() === "DDP_DoubleCurved_Shell")[1].getMaterial().setMetallicFactor(0.12).setRoughnessFactor(0.42).setMetallicRoughnessTexture(null); // 게임에는 비칠 주변 그림이 없어서 금속 값이 높으면 거의 검게 나온다 → 실제 은색으로
scene.listChildren().forEach((n) => { if (n !== top) { scene.removeChild(n); n.dispose(); } }); scene.addChild(top); await d.transform(prune(), dedup()); await io.write(OUT, d); console.log("조각", plan.length, "/", list.length);
