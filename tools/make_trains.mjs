// 기차 GLB(trains.html의 "GLB 저장"으로 만든 것)를 게임용으로 줄인다.
//   npm install --no-save @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 sharp meshoptimizer
//   node tools/make_trains.mjs 원본.glb trains/ktx.glb        # 단일 파일 변환
//   node tools/make_trains.mjs --new [trains]                # 아직 최적화 안 된 trains/*.glb만 찾아 제자리 최적화
//   node tools/make_trains.mjs --force [trains]              # trains/*.glb 전체 다시 최적화
// 하는 일: ① 텍스처 줄이기(WebP, 색상표는 무손실) ② 멀리서 볼 때 쓰는 가벼운 칸(Far_0, Far_1 …)을 만들어 같은 파일에 넣기
//         ③ meshopt 압축. 칸·대차·주름막 노드 이름과 편성 정보(extras.layout)는 그대로 남긴다(trains.js가 쓴다).
// ⚠ 결과를 models/ 폴더에 넣지 말 것 — 자동 최적화가 칸 구조를 합쳐 버려 곡선에서 꺾이지 않는다.
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS, EXTTextureWebP } from "@gltf-transform/extensions";
import { prune, dedup, meshopt } from "@gltf-transform/functions";
import { MeshoptEncoder, MeshoptDecoder, MeshoptSimplifier } from "meshoptimizer";
import sharp from "sharp";
import fs from "fs";
import path from "path";

await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready, MeshoptSimplifier.ready]);
const io = new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.encoder": MeshoptEncoder, "meshopt.decoder": MeshoptDecoder });

function readGlbJson(filePath) {
  const fd = fs.openSync(filePath, "r");
  try {
    const hdr = Buffer.alloc(20);
    if (fs.readSync(fd, hdr, 0, 20, 0) < 20 || hdr.toString("ascii", 0, 4) !== "glTF") return null;
    const jsonLen = hdr.readUInt32LE(12);
    const buf = Buffer.alloc(jsonLen);
    fs.readSync(fd, buf, 0, jsonLen, 20);
    return JSON.parse(buf.toString("utf8"));
  } finally {
    fs.closeSync(fd);
  }
}

function isAlreadyOptimized(filePath) {
  const gltf = readGlbJson(filePath);
  if (!gltf) return false;
  const exts = new Set(gltf.extensionsUsed || []);
  const hasFar = (gltf.nodes || []).some((n) => n.name === "Far_0");
  return hasFar && exts.has("EXT_meshopt_compression") && exts.has("EXT_texture_webp");
}

const mul = (m, p, w) => [0, 1, 2].map((i) => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + (w ? m[12 + i] : 0));
const mat4 = (a, b) => {
  const o = Array(16).fill(0);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k];
  return o;
};
const ID = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
function collect(node, m, out) {
  const M = mat4(m, node.getMatrix());
  if (node.getMesh()) out.push([node.getMesh(), M]);
  node.listChildren().forEach((c) => collect(c, M, out));
  return out;
}
const DROP = 0.55; // 이보다 작은 부품(볼트·손잡이·문틀 선 등, m)은 멀리서 안 보이므로 뺀다
function farPrims(list) {
  const byMat = new Map();
  for (const [mesh, M] of list) for (const pr of mesh.listPrimitives()) {
    const P = pr.getAttribute("POSITION"), N = pr.getAttribute("NORMAL"), U = pr.getAttribute("TEXCOORD_0"), I = pr.getIndices(), n = P.getCount(), ix = I ? I.getArray() : Uint32Array.from({ length: n }, (_, i) => i);
    const pos = [], par = [], key = new Map(), vid = [];
    for (let i = 0; i < n; i++) { const p = mul(M, P.getElement(i, []), 1); pos.push(p); const k = p.map((v) => Math.round(v * 2000)).join(); if (!key.has(k)) { key.set(k, par.length); par.push(par.length); } vid.push(key.get(k)); }
    const find = (a) => { while (par[a] !== a) a = par[a] = par[par[a]]; return a; };
    for (let t = 0; t < ix.length; t += 3) { const a = find(vid[ix[t]]), b = find(vid[ix[t + 1]]), c = find(vid[ix[t + 2]]); par[b] = a; par[find(c)] = find(a); }
    const box = new Map(); for (let i = 0; i < n; i++) { const r = find(vid[i]); let b = box.get(r); if (!b) box.set(r, (b = [9e9, 9e9, 9e9, -9e9, -9e9, -9e9])); for (let k = 0; k < 3; k++) { b[k] = Math.min(b[k], pos[i][k]); b[k + 3] = Math.max(b[k + 3], pos[i][k]); } }
    const lampMat = /^Lamp_/.test(pr.getMaterial().getName()), keep = (i) => { if (lampMat) return true; const b = box.get(find(vid[i])), d = [b[3] - b[0], b[4] - b[1], b[5] - b[2]].sort((x, y) => y - x); return d[0] > DROP && d[1] > 0.06; };
    const m = pr.getMaterial(); let o = byMat.get(m); if (!o) byMat.set(m, (o = { p: [], n: [], u: [], i: [], map: new Map() }));
    for (let t = 0; t < ix.length; t += 3) { if (!keep(ix[t])) continue; for (let k = 0; k < 3; k++) { const v = ix[t + k], p = pos[v], nn = mul(M, N.getElement(v, []), 0), uu = U ? U.getElement(v, []) : [0, 0], kk = [...p.map((x) => x.toFixed(4)), ...nn.map((x) => x.toFixed(1)), ...uu.map((x) => x.toFixed(4))].join(); let id = o.map.get(kk); if (id === undefined) { id = o.p.length / 3; o.map.set(kk, id); o.p.push(...p); o.n.push(...nn); o.u.push(...uu); } o.i.push(id); } }
  }
  return byMat;
}

async function optimizeOne(src, dst) {
  const srcSize = fs.statSync(src).size;
  const doc = await io.read(src), root = doc.getRoot(), buf = root.listBuffers()[0];
  const scene = root.listScenes()[0];

  // 기존 Far 노드가 있다면(강제 재최적화 시) 중복 방지를 위해 제거
  for (const child of [...scene.listChildren()]) {
    if (child.getName() === "Far") child.dispose();
  }

  // 게임에는 반사 환경이 없어 금속 재질이 검게 보인다 → 금속값을 빼고, 앞머리 거칠기 그림도 뺀다
  for (const m of root.listMaterials()) {
    m.setMetallicFactor(0);
    if (m.getName() !== "Parts_Palette" && m.getMetallicRoughnessTexture()) { m.setMetallicRoughnessTexture(null); m.setRoughnessFactor(0.4); }
  }

  // ── 멀리서 볼 때 쓰는 칸 ──
  const top = scene.listChildren().find((n) => n.listChildren().some((c) => /^Car_\d+$/.test(c.getName()))) || scene.listChildren()[0];
  const cars = top.listChildren().filter((n) => /^Car_\d+$/.test(n.getName()));
  if (!cars.length) throw new Error(`Car_0 노드를 찾지 못했습니다: ${src}`);
  const ids = new Map(root.listMeshes().map((m, i) => [m, i]));

  const farCache = new Map(); let farTris = 0, nearTris = 0, farN = 0;
  const far = doc.createNode("Far"); far.setExtras({});
  for (const car of cars) {
    const i = +car.getName().split("_")[1], list = car.listChildren().flatMap((c) => collect(c, ID, []));
    nearTris += list.reduce((s, [m]) => s + m.listPrimitives().reduce((q, p) => q + (p.getIndices()?.getCount() || p.getAttribute("POSITION").getCount()) / 3, 0), 0);
    const node = doc.createNode("Far_" + i); far.addChild(node);
    const letters = list.filter(([m]) => m.listPrimitives().every((p) => p.getMaterial().getName() === "Decals")), rest = list.filter((x) => !letters.includes(x));
    const sig = rest.map(([m, M]) => ids.get(m) + ":" + M.map((v) => v.toFixed(3)).join()).join("|");
    let mesh = farCache.get(sig);
    if (!mesh) {
      mesh = doc.createMesh("FarCar_" + farCache.size); farCache.set(sig, mesh);
      for (const [m, o] of farPrims(rest)) {
        if (!o.i.length) continue;
        const P = new Float32Array(o.p); let [ix] = MeshoptSimplifier.simplifyWithAttributes(new Uint32Array(o.i), P, 3, new Float32Array(o.p.length / 3 * 5).map((_, k) => { const v = (k / 5) | 0, c = k % 5; return c < 3 ? o.n[v * 3 + c] : o.u[v * 2 + c - 3]; }), 5, [0.3, 0.3, 0.3, 1, 1], null, 0, 0.004);
        const A = (type, arr) => doc.createAccessor().setType(type).setArray(arr).setBuffer(buf);
        mesh.addPrimitive(doc.createPrimitive().setMaterial(m).setIndices(A("SCALAR", new Uint32Array(ix))).setAttribute("POSITION", A("VEC3", P)).setAttribute("NORMAL", A("VEC3", new Float32Array(o.n))).setAttribute("TEXCOORD_0", A("VEC2", new Float32Array(o.u))));
      }
    }
    node.addChild(doc.createNode(`Far_${i}_Body`).setMesh(mesh)); farN = Math.max(farN, mesh.listPrimitives().length); farTris += mesh.listPrimitives().reduce((q, p) => q + p.getIndices().getCount() / 3, 0);
    for (const [m, M] of letters) node.addChild(doc.createNode(`Far_${i}_Letters`).setMesh(m).setMatrix(M));
  }
  scene.addChild(far);

  // ── 텍스처 ──
  const decals = new Set(root.listMaterials().filter((m) => m.getName() === "Decals").map((m) => m.getBaseColorTexture()));
  for (const t of root.listTextures()) {
    const im = sharp(Buffer.from(t.getImage())), { width: w, height: h } = await im.metadata(); let out;
    // 로고·글자(Decals)는 조금 더 또렷하게 남긴다
    if (h <= 8) out = await im.webp({ lossless: true }).toBuffer(); // 색상표
    else { const s = Math.min(1, (decals.has(t) ? 1536 : 1024) / Math.max(w, h)); out = await (s < 1 ? im.resize(Math.round(w * s), Math.round(h * s)) : im).webp({ quality: 88, alphaQuality: 100, smartSubsample: true }).toBuffer(); }
    t.setImage(new Uint8Array(out)).setMimeType("image/webp");
  }
  doc.createExtension(EXTTextureWebP).setRequired(true);
  await doc.transform(prune({ keepAttributes: true, keepLeaves: true, keepExtras: true }), dedup({ keepUniqueNames: true }), meshopt({ encoder: MeshoptEncoder, level: "medium", quantizePosition: 14, quantizeTexcoord: 14 }));

  const tmp = `${dst}.tmp.${process.pid}.glb`;
  await io.write(tmp, doc);
  fs.renameSync(tmp, dst);
  console.log(dst, (srcSize / 1e6).toFixed(2), "→", (fs.statSync(dst).size / 1e6).toFixed(2), "MB | 삼각형 가까이", nearTris | 0, "멀리", farTris | 0, "| 멀리 칸당 재질", farN);
}

const args = process.argv.slice(2);
if (args[0] === "--new" || args[0] === "--force") {
  const force = args[0] === "--force";
  const dir = args[1] || "trains";
  const files = fs.readdirSync(dir).filter((f) => f.endsWith(".glb")).sort();
  let processed = 0, skipped = 0;
  for (const f of files) {
    const full = path.join(dir, f);
    if (!force && isAlreadyOptimized(full)) {
      console.log(`- 건너뜀(이미 최적화됨): ${full}`);
      skipped++;
      continue;
    }
    await optimizeOne(full, full);
    processed++;
  }
  console.log(`완료: 최적화 ${processed}개, 건너뜀 ${skipped}개`);
} else {
  const [src, dst] = args;
  if (!src || !dst) {
    console.error("사용법: node tools/make_trains.mjs <원본.glb> <출력.glb> | --new [trains] | --force [trains]");
    process.exit(1);
  }
  await optimizeOne(src, dst);
}
