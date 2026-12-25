// 게임과 같은 땅 높이(우리집 = 0, raw m)를 node에서 재는 도구: 지형 GLB + TERRAIN_SHAPES
import path from "path"; import { fileURLToPath } from "url";
import * as THREE from "three"; import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder } from "meshoptimizer";
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../");
const { TERRAIN_ALIGN: A, TERRAIN_GLB_FILE } = await import(ROOT + "terrain_align.js"), TS = await import(ROOT + "terrain_shapes.js");
export async function makeGround(shapes, box) {
  await MeshoptDecoder.ready;
  const doc = await new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder }).read(ROOT + TERRAIN_GLB_FILE), C = 60, cells = new Map(), tris = [];
  const inB = (x, z) => (x > box[0] - 400 && x < box[2] + 400 && z > box[1] - 400 && z < box[3] + 400) || (Math.abs(x) < 400 && Math.abs(z) < 400);
  for (const node of doc.getRoot().listNodes()) {
    const mesh = node.getMesh(); if (!mesh) continue;
    const m = new THREE.Matrix4().fromArray(node.getWorldMatrix()), v = new THREE.Vector3();
    for (const p of mesh.listPrimitives()) {
      const P = p.getAttribute("POSITION"), I = p.getIndices(), n = I ? I.getCount() : P.getCount(), W = [];
      for (let i = 0; i < P.getCount(); i++) { v.fromArray(P.getElement(i, [])).applyMatrix4(m); W.push([v.x * A.scale + A.offsetX, v.y * A.scale * A.yScale, v.z * A.scale + A.offsetZ]); }
      for (let i = 0; i < n; i += 3) { const t = [0, 1, 2].map((k) => W[I ? I.getScalar(i + k) : i + k]); if (!t.some((q) => inB(q[0], q[2]))) continue; const id = tris.push(t) - 1, xs = t.map((q) => q[0]), zs = t.map((q) => q[2]); for (let cx = Math.floor(Math.min(...xs) / C); cx <= Math.floor(Math.max(...xs) / C); cx++) for (let cz = Math.floor(Math.min(...zs) / C); cz <= Math.floor(Math.max(...zs) / C); cz++) { const k = cx + "," + cz; (cells.get(k) || cells.set(k, []).get(k)).push(id); } }
    }
  }
  const raw = (x, z) => { for (const id of cells.get(Math.floor(x / C) + "," + Math.floor(z / C)) || []) { const [a, b, c] = tris[id], d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]); if (Math.abs(d) < 1e-9) continue; const u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d, w = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d; if (u >= -1e-6 && w >= -1e-6 && u + w <= 1.000001) return u * a[1] + w * b[1] + (1 - u - w) * c[1]; } return null; };
  const y0 = raw(0, 0) ?? 0, base = (x, z) => { const y = raw(x, z); return y === null ? 0 : y - y0; };
  const S = TS.prepareTerrainShapes(shapes, { THREE, scale: 1, baseY: base });
  return (x, z) => { const h = TS.shapeHeightAt(S, x, z, -1); return h !== null ? h : base(x, z); };
}
