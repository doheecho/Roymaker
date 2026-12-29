// 받은 동 GLB 손질: node prep.mjs 입력 출력 '뺄 이름 정규식' 가로배율 세로배율 — 옛 상가(텐즈힐몰 밑동·간판)를 빼고, 필요하면 가로·세로로만 늘린다(높이는 그대로)
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import { prune } from "@gltf-transform/functions";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const [, , a, b, re, kx, kz] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(a), R = re && new RegExp(re), out = [];
if (R) for (const n of d.getRoot().listNodes()) if (n.getMesh() && R.test(n.getName() || n.getMesh().getName())) { out.push(n.getName()); n.setMesh(null); }
if (+kx !== 1 || +kz !== 1) { const sc = d.getRoot().getDefaultScene() || d.getRoot().listScenes()[0], n = d.createNode("stretchXZ"); for (const c of sc.listChildren()) n.addChild(c); sc.addChild(n); n.setScale([+kx, 1, +kz]); }
await d.transform(prune()); await io.write(b, d); console.log(b, "뺀 것", out.length, out.slice(0, 3).join(" "));
