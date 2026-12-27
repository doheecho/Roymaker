// 간판 편집기 배경(옹벽·문주 덩어리): base.glb에서 나무와 무늬를 빼고 색만 남긴다 — node ctx.mjs base.glb ctx.glb
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { prune, weld, quantize, dedup } from "@gltf-transform/functions"; import sharp from "sharp";
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), d = await io.read(process.argv[2]), r = d.getRoot();
for (const n of r.listNodes()) if (/^leaf/.test(n.getName()) || /^leaf/.test(n.getMesh()?.getName() || "")) n.setMesh(null);
for (const m of r.listMaterials()) { const t = m.getBaseColorTexture(); if (!t) continue; if (/^leaf/.test(m.getName())) continue; const { data } = await sharp(t.getImage()).removeAlpha().resize(1, 1).raw().toBuffer({ resolveWithObject: true }); const f = m.getBaseColorFactor(); m.setBaseColorTexture(null).setBaseColorFactor([...[0, 1, 2].map((i) => f[i] * Math.pow(data[i] / 255, 2.2)), 1]).setAlphaMode("OPAQUE"); }
await d.transform(prune(), dedup(), weld(), quantize()); await io.write(process.argv[3], d);
