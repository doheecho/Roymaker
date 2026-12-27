// 기존 동 GLB(센트럴자이 101~104, 하이리버 2단지, 주민센터)를 자리에 맞춰 base.glb에 합친다
//   node merge.mjs base.glb 출력.glb 원본목록.json   (원본목록: {xi101: 경로, …, hr: 경로, jm: 경로})
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { mergeDocuments, unpartition, prune, dedup, meshopt, dequantize, weld } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const H = path.dirname(fileURLToPath(import.meta.url)), [, , base, out, list] = process.argv; await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const SRC = JSON.parse(fs.readFileSync(list)), AT = JSON.parse(fs.readFileSync(H + "/placed.json"));
// 부지 바닥·나무는 새로 만들었으니 건물만 옮긴다
const PART = { xi101: ["xi101", (n) => !/Yard|Preview|Env_|SiteEnv|Site_|Fence/i.test(n)], xi102: ["xi102", (n) => !/Yard|Preview|Env_|SiteEnv|Site_|Fence/i.test(n)], xi103: ["xi103", (n) => !/Yard|Preview|Env_|SiteEnv|Site_|Fence/i.test(n)], xi104: ["xi104", (n) => !/Yard|Preview|Env_|SiteEnv|Site_|Fence/i.test(n)],
  hr201: ["hr", (n) => /^B201_/.test(n)], hr202: ["hr", (n) => /^B202_/.test(n)], house: ["hr", (n) => /^House_(?!Foundation)/.test(n)], play: ["hr", (n) => /^Play_/.test(n)], jm: ["jm", (n) => !/^Park_(RampDeck|DrainGrate|YellowCurb|RightRet|LeftRet|WarnPost|WarnBox|RedBeacon|Sensor)|Sign_ExitWarn/.test(n)] };
const doc = await io.read(base), scene = doc.getRoot().listScenes()[0]; const q = (d) => { const a = (d * Math.PI) / 360; return [0, Math.sin(a), 0, Math.cos(a)]; };
for (const [k, [src, keep]] of Object.entries(PART)) {
  const d = await io.read(SRC[src]); await d.transform(dequantize()); const r = d.getRoot();
  for (const n of r.listNodes()) if (n.getMesh() && !keep(n.getName())) n.setMesh(null);
  await d.transform(prune()); for (const n of r.listNodes()) if (n.getName()) n.setName(k + "_" + n.getName());
  const before = new Set(doc.getRoot().listScenes()); mergeDocuments(doc, d); const s = doc.getRoot().listScenes().find((x) => !before.has(x)), g = doc.createNode("동_" + k).setTranslation(AT[k].t).setRotation(q(AT[k].r)).setScale(AT[k].s);
  for (const c of s.listChildren()) { s.removeChild(c); g.addChild(c); } scene.addChild(g); s.dispose(); console.log(k, r.listNodes().filter((n) => n.getMesh()).length);
}
await doc.transform(unpartition(), dedup(), prune(), weld(), meshopt({ encoder: MeshoptEncoder, level: "medium" })); doc.getRoot().getAsset().generator = "make_xi"; await io.write(out, doc); console.log(out, (fs.statSync(out).size / 1e6).toFixed(2) + "MB");
