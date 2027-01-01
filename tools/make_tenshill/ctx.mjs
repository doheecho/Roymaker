// 간판 편집기 배경: 상가 모델들을 제자리에 모으고 무늬를 색으로만 남긴다 — node ctx.mjs 출력폴더 ctx.glb '[["mall.glb",x,y,z], …]'
import { Document, NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { prune, weld, quantize, dedup, mergeDocuments, unpartition } from "@gltf-transform/functions"; import sharp from "sharp";
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), d = new Document(), [, , dir, out, list] = process.argv, sc = d.createScene("ctx");
for (const [f, x, y, z] of JSON.parse(list)) {
  const e = await io.read(`${dir}/${f}`), r = e.getRoot(); for (const n of r.listNodes()) if (/^(leaf|sign|shopsign|bfence|wfence|curb|court|rubber|water)/.test(n.getMesh()?.getName() || "") && (f === "danji.glb" || /^(leaf|sign|shopsign)/.test(n.getMesh().getName()))) n.setMesh(null);
  for (const m of r.listMaterials()) { const t = m.getBaseColorTexture(); if (!t) continue; const { data } = await sharp(t.getImage()).removeAlpha().resize(1, 1).raw().toBuffer({ resolveWithObject: true }), b = m.getBaseColorFactor(); m.setBaseColorTexture(null).setBaseColorFactor([...[0, 1, 2].map((i) => b[i] * Math.pow(data[i] / 255, 2.2)), 1]).setAlphaMode("OPAQUE"); }
  // 큰 상가군(세운)은 편집기가 무거워지지 않게: SLIM=뺄 재질 이름(정규식), 법선은 지운다(화면에서 면마다 다시 셈)
  if (process.env.SLIM) for (const n of r.listNodes()) { const m = n.getMesh(); if (!m) continue; if (new RegExp(`^(${process.env.SLIM})$`).test(m.getName())) { n.setMesh(null); continue; } for (const q of m.listPrimitives()) for (const k of ["NORMAL", "TEXCOORD_0"]) q.setAttribute(k, null); }
  const map = mergeDocuments(d, e), n = d.createNode(f).setTranslation([x, y, z]); for (const s of r.listScenes()) for (const c of map.get(s).listChildren()) n.addChild(c); sc.addChild(n); for (const s of r.listScenes()) map.get(s).dispose();
}
d.getRoot().setDefaultScene(sc); await d.transform(unpartition(), prune(), dedup(), weld(), quantize()); await io.write(out, d);
