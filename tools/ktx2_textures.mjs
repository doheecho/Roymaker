// GLB 텍스처를 KTX2(Basis ETC1S)로 바꾼다 — 그래픽 메모리 절약용.
//
// 왜: WebP·PNG 텍스처는 파일은 작아도 GPU에 올라가면 원래 크기(가로×세로×4바이트)로 풀린다.
// 금파힐 건물 하나가 텍스처만 60MB 넘게 그래픽 메모리를 썼다. KTX2는 GPU가 압축된 채로 쓰는
// 형식으로 풀려서 같은 텍스처가 1/4~1/8만 차지한다(파일은 대략 1.3~1.8배 커진다).
//
// 하는 일: 각 텍스처를 PNG로 풀고(가로·세로가 4의 배수가 아니면 4의 배수로 늘림 — 압축 블록이
// 4×4라서), toktx(KTX-Software)로 ETC1S 압축한다. 형상(meshopt 압축)·노드·애니메이션은 그대로 둔다.
//
// 사용법: node tools/ktx2_textures.mjs models/a.glb [models/b.glb ...]
//   필요한 것: toktx(KTX-Software 4.x)가 PATH에 있어야 하고,
//   npm install --no-save @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 @gltf-transform/cli@4 sharp meshoptimizer
// 이미 KTX2인 파일·텍스처가 없는 파일은 건너뛴다. 캐릭터도 바꾼다(텍스처만 바꾸고 뼈대·동작은 그대로).
import fs from "node:fs";
import path from "node:path";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { toktx, Mode } from "@gltf-transform/cli";
import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
import sharp from "sharp";

// 넓은 범위에 그림 한 장을 펼친 지형(위성사진)은 뭉개지면 티가 많이 나서 품질을 높인다
const QUALITY_OVERRIDE = { "GameMap_ngii.glb": 220, "GameMap_ngii_west.glb": 220 };
const DEFAULT_QUALITY = 128;
const HIGH_QUALITY = /국립중앙박물관|국립한글박물관|전쟁기념관|서울역앞_|강동역앞_|서강대_|롯데월드타워|서울시립대|롯데월드몰_|강동팰리스|힐탑프라자|흥인지문_정밀|삼성본관일대|효창공원|효창운동장|백범김구기념관|place_세운|place_베네치아|황학롯데캐슬10/; // 화질을 낮추지 않는 모델(저장소 주인 요청 2027-01-01)

function hasBasisu(file) {
  const fd = fs.openSync(file, "r");
  const head = Buffer.alloc(20);
  fs.readSync(fd, head, 0, 20, 0);
  const len = head.readUInt32LE(12);
  const json = Buffer.alloc(len);
  fs.readSync(fd, json, 0, len, 20);
  fs.closeSync(fd);
  const s = json.toString("utf8");
  return { basisu: s.includes("KHR_texture_basisu"), images: /"images"\s*:\s*\[\s*\{/.test(s) };
}

await MeshoptDecoder.ready;
await MeshoptEncoder.ready;
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });

let failed = 0;
for (const file of process.argv.slice(2)) {
  const name = path.basename(file);
  try {
    const st = hasBasisu(file);
    if (st.basisu) { console.log(`- ${name}: 이미 KTX2`); continue; }
    if (!st.images) { console.log(`- ${name}: 텍스처 없음`); continue; }
    const before = fs.statSync(file).size;
    const t0 = Date.now();
    const doc = await io.read(file);
    // 1) 모든 텍스처를 PNG로 풀고 4의 배수 크기로 맞춘다
    for (const tex of doc.getRoot().listTextures()) {
      const img = tex.getImage();
      if (!img) continue;
      const s = sharp(Buffer.from(img));
      const meta = await s.metadata();
      const w4 = Math.ceil(meta.width / 4) * 4, h4 = Math.ceil(meta.height / 4) * 4;
      let p = sharp(Buffer.from(img));
      if (w4 !== meta.width || h4 !== meta.height) p = p.resize(w4, h4, { fit: "fill" });
      tex.setImage(new Uint8Array(await p.png().toBuffer()));
      tex.setMimeType("image/png");
      if (tex.getURI()) tex.setURI(tex.getURI().replace(/\.(webp|jpe?g)$/i, ".png"));
    }
    doc.getRoot().listExtensionsUsed().filter((e) => e.extensionName === "EXT_texture_webp").forEach((e) => e.dispose());
    // 2) KTX2로 압축 — 밉맵도 같이 만든다. 노멀맵은 ETC1S로 누르면 얼룩져서 고화질(UASTC)로,
    //    나머지(색·거칠기 등)는 ETC1S로
    await doc.transform(toktx({ encoder: sharp, mode: Mode.UASTC, slots: /normalTexture/, level: 2, zstd: 18 }));
    await doc.transform(toktx({ encoder: sharp, mode: Mode.ETC1S, slots: /^(?!normalTexture).*/, quality: QUALITY_OVERRIDE[name] ?? (HIGH_QUALITY.test(name.normalize("NFC")) ? 255 : DEFAULT_QUALITY), compression: 2 }));
    // 확장자로 형식을 정하는 io.write 대신 GLB 바이트를 직접 받아 쓴다(임시 이름이면 .gltf+.bin으로 쪼개 썼다)
    const tmp = file + ".ktx2tmp";
    fs.writeFileSync(tmp, await io.writeBinary(doc));
    fs.renameSync(tmp, file);
    const after = fs.statSync(file).size;
    console.log(`✓ ${name}: ${(before / 1048576).toFixed(2)}MB → ${(after / 1048576).toFixed(2)}MB (${((Date.now() - t0) / 1000).toFixed(1)}s)`);
  } catch (err) {
    failed++;
    console.log(`✗ ${name}: 실패 — 원본 그대로 둠 (${err.message || err})`);
  }
}
process.exit(failed ? 1 : 0);
