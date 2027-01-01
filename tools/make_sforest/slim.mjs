// 게임용 GLB의 무늬를 줄인다(동 31개가 한꺼번에 떠도 그래픽 메모리가 넘치지 않게): node slim.mjs 원본.glb 결과.glb
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import sharp from "sharp";
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS), d = await io.read(process.argv[2]), TO = { "768x1024": [480, 640], "1024x1024": [640, 640], "2048x2048": [1024, 1024] }, tower = /\/d\d+\.glb$/.test(process.argv[2]);
for (const t of d.getRoot().listTextures()) { const s = sharp(t.getImage()), m = await s.metadata(), q = TO[`${m.width}x${m.height}`] || (tower && m.width === 512 && m.height === 512 ? [256, 256] : null); if (q) { const r = s.resize(...q, { kernel: "lanczos3" }), j = m.format === "jpeg"; t.setImage(await (j ? r.jpeg({ quality: 92 }) : m.format === "webp" ? r.webp({ quality: 92 }) : r.png()).toBuffer()); }; }
await io.write(process.argv[3], d);
