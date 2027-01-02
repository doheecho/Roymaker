// 주인 GLB(place_남산도서관.glb: 교육연구정보원 탑·천체관·별관·계단·안중근 동상)에서 평평한 광장 덩어리·네모로 대신한 기념관·나무·주차선만 빼고 그대로 쓴다
// node split_owner.mjs 입력.glb 출력.glb
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { getBounds, prune, meshopt } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(process.argv[2]);
let keep = 0, drop = 0;
const visit = (n) => {
  const kids = n.listChildren(); if (kids.length) { kids.forEach(visit); if (!n.getMesh()) return; }
  const b = getBounds(n), cx = (b.min[0] + b.max[0]) / 2, cz = (b.min[2] + b.max[2]) / 2, h = b.max[1] - b.min[1], name = n.getName();
  const leafy = b.min[1] > 14.5 && b.max[0] - b.min[0] > 4; const statue = !leafy && Math.hypot(cx + 13.6, cz - 87.2) < 9.5 || Math.hypot(cx + 29, cz - 72) < 3, tree = b.min[1] >= 11.9 && b.min[1] < 17 && b.max[1] < 22.5 && b.max[0] - b.min[0] < 9.2 && ((cx > 20 && cx < 34 && cz > 15 && cz < 30) || (cx < -29 && cz > 10));
  const line = b.min[1] > 11.9 && b.max[1] < 12.3 && cz > 14 && !statue;
  if (!statue && (/Upper_Plaza_Mass|Memorial_Hall/.test(name) || b.max[2] > 30 || tree || line)) { drop++; n.dispose(); } else keep++;
};
d.getRoot().listScenes()[0].listChildren().forEach(visit);
await d.transform(prune(), meshopt({ encoder: MeshoptEncoder, level: "medium" })); await io.write(process.argv[3], d); console.log("남김", keep, "뺌", drop);
