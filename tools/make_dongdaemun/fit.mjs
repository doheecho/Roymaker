// 기존 GLB에서 쓸 노드만 골라 평면을 스카이뷰 윤곽에 맞춘다(높이는 따로): node fit.mjs verts 원본.glb 노드이름,… | node fit.mjs apply 설정.json 출력.glb
import { NodeIO, Document } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import fs from "fs";
import { prune, dedup, weld } from "@gltf-transform/functions";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const paths = (d) => { const o = []; const go = (n, p) => { const q = p + "/" + (n.getName() || "-"); o.push([n, q]); n.listChildren().forEach((c) => go(c, q)); }; (d.getRoot().getDefaultScene() || d.getRoot().listScenes()[0]).listChildren().forEach((n) => go(n, "")); return o; };
const wp = (M, e) => [M[0] * e[0] + M[4] * e[1] + M[8] * e[2] + M[12], M[1] * e[0] + M[5] * e[1] + M[9] * e[2] + M[13], M[2] * e[0] + M[6] * e[1] + M[10] * e[2] + M[14]];
const [, , mode, a, b] = process.argv;
if (mode === "verts") {
  const d = await io.read(a), o = {}; for (const [n, p] of paths(d)) for (const k of b.split(",")) if (p.split("/").includes(k) && n.getMesh()) { const M = n.getWorldMatrix(), e = []; for (const pr of n.getMesh().listPrimitives()) { const P = pr.getAttribute("POSITION"); for (let i = 0; i < P.getCount(); i++) { const q = wp(M, P.getElement(i, e)); (o[k] ||= []).push([+q[0].toFixed(2), +q[1].toFixed(2), +q[2].toFixed(2)]); } } }
  console.log(JSON.stringify(o));
} else {
  const cfg = JSON.parse(fs.readFileSync(a)), d = await io.read(cfg.src), root = d.getRoot(), scene = root.getDefaultScene() || root.listScenes()[0], out = d.createNode(cfg.name), buf = root.listBuffers()[0], keep = [];
  for (const [n, p] of paths(d)) {
    const g = cfg.groups.find((g) => new RegExp(g.inc).test(p) && !(g.exc && new RegExp(g.exc).test(p))); const m = n.getMesh(); if (!g || !m) continue;
    const M = n.getWorldMatrix(), [A, B, C, D, E, F] = g.m, det = A * E - B * D, sy = g.sy, dy = g.dy || 0, I = d.createMesh(n.getName()), dm = M[0] * (M[5] * M[10] - M[6] * M[9]) - M[4] * (M[1] * M[10] - M[2] * M[9]) + M[8] * (M[1] * M[6] - M[2] * M[5]);
    for (const p0 of m.listPrimitives()) {
      const q = p0.clone(), P = p0.getAttribute("POSITION"), N = p0.getAttribute("NORMAL"), v = new Float32Array(P.getCount() * 3), e = [];
      for (let i = 0; i < P.getCount(); i++) { const w = wp(M, P.getElement(i, e)); v.set([A * w[0] + B * w[2] + C, w[1] * sy + dy, D * w[0] + E * w[2] + F], i * 3); }
      q.setAttribute("POSITION", d.createAccessor().setType("VEC3").setArray(v).setBuffer(buf));
      if (N) { const b2 = new Float32Array(N.getCount() * 3); for (let i = 0; i < N.getCount(); i++) { N.getElement(i, e); const x = M[0] * e[0] + M[4] * e[1] + M[8] * e[2], y = M[1] * e[0] + M[5] * e[1] + M[9] * e[2], z = M[2] * e[0] + M[6] * e[1] + M[10] * e[2], nx = (E * x - D * z) / det, nz = (-B * x + A * z) / det, ny = y / sy, l = Math.hypot(nx, ny, nz) || 1; b2.set([nx / l, ny / l, nz / l], i * 3); } q.setAttribute("NORMAL", d.createAccessor().setType("VEC3").setArray(b2).setBuffer(buf)); }
      if (det * dm < 0) { const ix = q.getIndices(); if (ix) { const r = ix.getArray().slice(); for (let i = 0; i < r.length; i += 3) [r[i + 1], r[i + 2]] = [r[i + 2], r[i + 1]]; q.setIndices(d.createAccessor().setType("SCALAR").setArray(r).setBuffer(buf)); } }
      q.setAttribute("TANGENT", null); I.addPrimitive(q);
    }
    keep.push(d.createNode(n.getName()).setMesh(I));
  }
  for (const c of scene.listChildren()) scene.removeChild(c); for (const n of root.listNodes()) if (!keep.includes(n) && n !== out) n.dispose(); keep.forEach((k) => out.addChild(k)); scene.addChild(out); await d.transform(prune()); root.listExtensionsUsed().filter((x) => /meshopt|quantiz/i.test(x.extensionName)).forEach((x) => x.dispose()); await io.write(b, d); console.log(b, keep.length);
}
