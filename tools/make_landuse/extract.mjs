// models/GameMap_ngii.glb에서 가운데 고해상도 지형 타일(NGII_TERRAIN_CORE)의 위성사진과
// raw 좌표 → 픽셀 맞춤식(아핀)을 뽑는다. 사용법: node extract.mjs <GameMap_ngii.glb> <작업폴더>
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { MeshoptDecoder } from "meshoptimizer";
import fs from "fs";
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder });
const [GLB, OUT] = process.argv.slice(2);
const doc = await io.read(GLB);
const A = { scale: 1.2367, offsetX: 227.09, offsetZ: -302.86 }; // terrain_align.js와 같은 값(GLB 좌표 → raw)
let best = null;
for (const node of doc.getRoot().listNodes()) {
  const mesh = node.getMesh(); if (!mesh) continue;
  const M = node.getWorldMatrix();
  for (const prim of mesh.listPrimitives()) {
    const tex = prim.getMaterial()?.getBaseColorTexture(); if (!tex) continue;
    const size = tex.getSize() || [0, 0];
    if (!best || size[0] > best.size[0]) best = { node, prim, tex, size, M };
  }
}
const { prim, tex, M, size } = best;
const pa = prim.getAttribute("POSITION"), ua = prim.getAttribute("TEXCOORD_0");
const p = [0, 0, 0], u = [0, 0], rows = [];
for (let i = 0; i < pa.getCount(); i += Math.max(1, Math.floor(pa.getCount() / 2000))) {
  pa.getElement(i, p); ua.getElement(i, u);
  const x = M[0] * p[0] + M[4] * p[1] + M[8] * p[2] + M[12], z = M[2] * p[0] + M[6] * p[1] + M[10] * p[2] + M[14];
  rows.push([x * A.scale + A.offsetX, z * A.scale + A.offsetZ, u[0] * size[0], u[1] * size[1]]);
}
// 최소제곱: px = a·x + b·z + c
function fit(k) {
  const S = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], r = [0, 0, 0];
  for (const row of rows) { const v = [row[0], row[1], 1]; for (let i = 0; i < 3; i++) { r[i] += v[i] * row[k]; for (let j = 0; j < 3; j++) S[i][j] += v[i] * v[j]; } }
  // 3×3 가우스 소거
  for (let i = 0; i < 3; i++) { for (let j = i + 1; j < 3; j++) { const f = S[j][i] / S[i][i]; for (let c = i; c < 3; c++) S[j][c] -= f * S[i][c]; r[j] -= f * r[i]; } }
  const x = [0, 0, 0]; for (let i = 2; i >= 0; i--) { let s = r[i]; for (let c = i + 1; c < 3; c++) s -= S[i][c] * x[c]; x[i] = s / S[i][i]; }
  return x;
}
const fitInfo = { node: best.node.getName(), W: size[0], H: size[1], cu: fit(2), cv: fit(3) };
fs.writeFileSync(`${OUT}/core.${tex.getMimeType().split("/")[1]}`, tex.getImage());
fs.writeFileSync(`${OUT}/core_fit.json`, JSON.stringify(fitInfo));
console.log(fitInfo, tex.getMimeType());
