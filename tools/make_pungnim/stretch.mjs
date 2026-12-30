// GLB를 가로·세로로만 늘린다(높이는 그대로): node stretch.mjs 입력 출력 배율
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const [, , a, b, k] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(a), sc = d.getRoot().getDefaultScene() || d.getRoot().listScenes()[0];
let n = sc.listChildren().find((c) => c.getName() === "stretchXZ"); if (!n) { n = d.createNode("stretchXZ"); for (const c of sc.listChildren()) n.addChild(c); sc.addChild(n); } n.setScale([+k, 1, +k]); await io.write(b, d);
