// node refit.mjs 원본.glb 종류(market|gate) 가로배(x) 세로배(y) 앞뒤배(z) 출력.glb
// 사용자 GLB의 디자인은 그대로 두고 크기 비율만 실제에 맞춘다. 새 부지가 대신하는 바닥판·나무·출입구 모형은 뺀다.
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { prune } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const [, , SRC, KIND, SX, SY, SZ, OUT] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const d = await io.read(SRC), root = d.getRoot(), scene = root.listScenes()[0];
const DROP = { market: /^(Block_Greenery|Block_Base_Plaza|White_Perforated_Screen|Dongdaemun_Station_Subway_Pavilion)$/, gate: /^(Heunginjimun_Surroundings_Plaza_And_Lights|Heunginjimun_DShaped_Island_And_B1F|Heunginjimun_B1F_Foundation)$/ }[KIND];
let n = 0; const kill = (x) => { x.listChildren().forEach(kill); x.dispose(); }; for (const x of root.listNodes()) if (!x.isDisposed() && DROP.test(x.getName())) { n++; kill(x); }
if (KIND === "market") for (const m of root.listMaterials()) { // 비칠 주변 그림이 없는 게임에서는 금속 유리가 새까맣게 나온다 → 어두운 유리색으로
  const c = m.getBaseColorFactor(); if (m.getMetallicFactor() > 0.3) { m.setMetallicFactor(0.15); m.setRoughnessFactor(Math.max(0.28, m.getRoughnessFactor())); if (Math.max(c[0], c[1], c[2]) < 0.13) m.setBaseColorFactor([0.1, 0.12, 0.145, 1]); else if (c[2] > 0.2 && c[0] < 0.05) m.setBaseColorFactor([0.09, 0.13, 0.18, 1]); }
  if (Math.abs(c[0] - 0.07) < 0.012 && c[1] < 0.03 && c[2] < 0.03) m.setBaseColorFactor([0.17, 0.06, 0.05, 1]); // 종로 쪽 1~2층 붉은 갈색 돌
}
const top = d.createNode("fit_" + KIND).setScale([+SX, +SY, +SZ]); scene.listChildren().forEach((c) => { scene.removeChild(c); top.addChild(c); }); scene.addChild(top);
await d.transform(prune()); await io.write(OUT, d); console.log(KIND, "뺀 묶음", n);
