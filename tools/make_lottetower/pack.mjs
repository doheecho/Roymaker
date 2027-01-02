// 무늬는 그대로 두고 압축만: node pack.mjs 입력.glb 출력.glb
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { dedup, prune, weld, meshopt } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import fs from "fs";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(process.argv[2]);
await d.transform(dedup(), prune(), weld(), meshopt({ encoder: MeshoptEncoder, level: "medium" })); await io.write(process.argv[3], d); console.log(process.argv[3], (fs.statSync(process.argv[3]).size / 1e6).toFixed(2) + "MB");
