// 경의중앙선 모델을 3호선 색으로 바꾼 열차 만들기: node make_line3_train.mjs
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import sharp from "sharp"; import path from "path"; import { fileURLToPath } from "url";
const T = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../trains/"); await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), doc = await io.read(T + "gj.glb");
// 청록 → 주황, 파랑 → 짙은 주황(밝기는 그대로)
async function recolor(tex, lossless) {
  const { data, info } = await sharp(Buffer.from(tex.getImage())).ensureAlpha().raw().toBuffer({ resolveWithObject: true });
  for (let i = 0; i < data.length; i += 4) { const [r, g, b] = [data[i], data[i + 1], data[i + 2]], mx = Math.max(r, g, b), mn = Math.min(r, g, b); if (mx - mn < 45 || mx !== Math.max(g, b)) continue; const k = (mx - mn) / 150, teal = g >= b * 0.92, c = teal ? [239, 124, 28] : [214, 92, 20], q = Math.min(1, k); for (let j = 0; j < 3; j++) data[i + j] = Math.round(data[i + j] * (1 - q) + c[j] * q); }
  tex.setImage(await sharp(data, { raw: { width: info.width, height: info.height, channels: 4 } }).webp(lossless ? { lossless: true } : { quality: 90 }).toBuffer()).setMimeType("image/webp");
}
const by = (n) => doc.getRoot().listMaterials().find((m) => m.getName() === n);
await recolor(by("Parts_Palette").getBaseColorTexture(), true); await recolor(by("Nose_Paint").getBaseColorTexture());
{ const t = by("Decals").getBaseColorTexture(), [w, h] = t.getSize(); t.setImage(await sharp({ create: { width: w / 4, height: h / 4, channels: 4, background: { r: 200, g: 205, b: 208, alpha: 0 } } }).webp().toBuffer()).setMimeType("image/webp"); } // 로고·번호는 비워 둔다
{ const m = by("LED_Destination"), W = 1024, H = 233, s = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="#0d0a05"/><g transform="translate(0 ${H}) scale(1 -1)" font-family="Noto Sans CJK KR" font-weight="900" fill="#ff9b2e" text-anchor="middle"><text x="250" y="160" font-size="130">3호선</text><text x="720" y="170" font-size="130">오금</text><text x="720" y="50" font-size="44">Ogeum</text></g><g stroke="#0d0a05" stroke-width="2">${Array.from({ length: 128 }, (_, i) => `<path d="M${i * 8} 0V${H}"/>`).join("")}${Array.from({ length: 30 }, (_, i) => `<path d="M0 ${i * 8}H${W}"/>`).join("")}</g></svg>`, im = await sharp(Buffer.from(s)).webp({ quality: 88 }).toBuffer(); for (const t of new Set([m.getBaseColorTexture(), m.getEmissiveTexture()])) t?.setImage(im).setMimeType("image/webp"); }
await io.write(T + "line3.glb", doc); console.log("trains/line3.glb");
