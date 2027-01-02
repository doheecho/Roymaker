// 게임용 GLB의 반복 무늬를 512px로(그래픽 메모리 절약, 간판 그림은 그대로): node slim.mjs 원본.glb 결과.glb — 원본은 따로 보관한다
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import sharp from "sharp";
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), d = await io.read(process.argv[2]);
for (const t of d.getRoot().listTextures()) { const s = sharp(t.getImage()), m = await s.metadata(); if (/^shopsign/.test(t.getName()) || m.width <= 512) continue; const w = m.width === 1024 ? 512 : 512, h = Math.round((m.height * w) / m.width / 4) * 4; t.setImage(await s.resize(w, h, { kernel: "lanczos3", fit: "fill" }).webp({ quality: 92 }).toBuffer()).setMimeType("image/webp"); }
await io.write(process.argv[3], d);
