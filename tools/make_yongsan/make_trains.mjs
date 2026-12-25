// 1호선 전동차(경의중앙선 모델의 색을 바꿈)와 ITX-마음(ITX-청춘 모델의 색을 바꿈) 만들기 → trains/line1.glb, trains/maum.glb. 코레일 로고는 원본에 넣어 둔 그림 그대로다
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import sharp from "sharp"; import path from "path"; import { fileURLToPath } from "url";
const T = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../trains/"); await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
async function px(tex, f, lossless) { const { data, info } = await sharp(Buffer.from(tex.getImage())).ensureAlpha().raw().toBuffer({ resolveWithObject: true }); for (let i = 0; i < data.length; i += 4) { const c = f(data[i], data[i + 1], data[i + 2], (i / 4) % info.width, Math.floor(i / 4 / info.width), info); if (c) for (let k = 0; k < c.length; k++) data[i + k] = c[k]; } tex.setImage(await sharp(data, { raw: { width: info.width, height: info.height, channels: 4 } }).webp(lossless ? { lossless: true } : { quality: 90 }).toBuffer()).setMimeType("image/webp"); }
async function over(tex, svg, x, y, w, h) { const [W, H] = tex.getSize(), t = await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><g font-family="Noto Sans CJK KR" font-weight="900" text-anchor="middle">${svg}</g></svg>`)).flip().png().toBuffer(); void W; void H; tex.setImage(await sharp(Buffer.from(tex.getImage())).composite([{ input: t, left: x, top: y }]).webp({ quality: 92 }).toBuffer()).setMimeType("image/webp"); }
const led = async (doc, a, b, e, H) => { const m = doc.getRoot().listMaterials().find((q) => q.getName() === "LED_Destination"), W = 1024, s = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}"><rect width="${W}" height="${H}" fill="#0d0a05"/><g transform="translate(0 ${H}) scale(1 -1)" font-family="Noto Sans CJK KR" font-weight="900" fill="#ff9b2e" text-anchor="middle"><text x="250" y="${H * 0.7}" font-size="${H * 0.55}">${a}</text><text x="740" y="${H * 0.72}" font-size="${H * 0.55}">${b}</text><text x="740" y="${H * 0.2}" font-size="${H * 0.18}">${e}</text></g><g stroke="#0d0a05" stroke-width="2">${Array.from({ length: 128 }, (_, i) => `<path d="M${i * 8} 0V${H}"/>`).join("")}${Array.from({ length: Math.ceil(H / 8) }, (_, i) => `<path d="M0 ${i * 8}H${W}"/>`).join("")}</g></svg>`, im = await sharp(Buffer.from(s)).webp({ quality: 88 }).toBuffer(); for (const t of new Set([m.getBaseColorTexture(), m.getEmissiveTexture()])) t?.setImage(im).setMimeType("image/webp"); };
const mix = (r, g, b, c, q) => [r, g, b].map((v, j) => Math.round(v * (1 - q) + c[j] * q));
{ // 1호선: 청록 → 파랑, 파랑 → 남색
  const doc = await io.read(T + "gj.glb"), by = (n) => doc.getRoot().listMaterials().find((m) => m.getName() === n).getBaseColorTexture();
  const f = (r, g, b) => { const mx = Math.max(r, g, b), mn = Math.min(r, g, b); if (mx - mn < 45 || mx !== Math.max(g, b)) return null; return mix(r, g, b, g >= b * 0.92 ? [0, 98, 184] : [24, 44, 104], Math.min(1, (mx - mn) / 130)); };
  await px(by("Parts_Palette"), f, true); await px(by("Nose_Paint"), f); await px(by("Decals"), (r, g, b, x, y) => (y > 462 && y < 590 ? [0, 98, 184, 0] : f(r, g, b)));
  await over(by("Decals"), `<text x="768" y="78" font-size="70" fill="#0052a4">수도권 전철 1호선 · Seoul Line 1</text>`, 0, 466, 1536, 116); await led(doc, "1호선", "인천", "Incheon", 233);
  await io.write(T + "line1.glb", doc);
}
{ // ITX-마음: 은색 몸통 → 빨강, 초록·파랑 띠 → 흰색·빨강
  const doc = await io.read(T + "itx.glb"), by = (n) => doc.getRoot().listMaterials().find((m) => m.getName() === n).getBaseColorTexture(), RED = [196, 24, 42];
  const f = (r, g, b) => { const mx = Math.max(r, g, b), mn = Math.min(r, g, b); if (mx - mn > 45) return g === mx && r > 190 ? [236, 232, 220] : [226, 222, 212]; return mn > 150 ? mix(0, 0, 0, RED.map((v) => Math.min(255, (v * mx) / 205)), 1) : null; };
  await px(by("Body_Stainless"), (r) => RED.map((v) => Math.min(255, (v * r) / 200))); await px(by("Nose_Paint"), f);
  await px(by("Parts_Palette"), (r, g, b, x) => { const i = Math.floor(x / 4); return [3, 4, 33, 42, 44, 48].includes(i) ? [232, 228, 216] : i === 0 || i === 2 || i === 15 ? mix(r, g, b, RED, 0.9) : null; }, true);
  await px(by("Decals"), (r, g, b, x, y) => (y > 595 && x > 860 ? [0, 0, 0, 0] : y > 270 && r < 120 ? [250, 248, 244] : null)); await over(by("Decals"), `<text x="190" y="100" font-size="84" font-style="italic" fill="#fff">ITX-마음</text>`, 900, 606, 400, 150); await led(doc, "ITX-마음", "익산", "Iksan", 176);
  await io.write(T + "maum.glb", doc);
}
console.log("trains/line1.glb, trains/maum.glb");
