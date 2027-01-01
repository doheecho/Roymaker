// 시청 GLB 손보기: 신청사·도서관 디자인은 그대로. 광장 묶음만 실제 자리로 옮기고, 둥근 바닥판을 블록 모양 돌바닥 + 화단으로 바꾼다.
// node build.mjs 출력.glb   (@gltf-transform/core·extensions·functions, meshoptimizer가 든 폴더에 복사해서 돌린다: run.sh)
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import { dedup, prune, weld, meshopt } from "@gltf-transform/functions"; import fs from "fs";
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const [, , HERE, OUT] = process.argv, L = JSON.parse(fs.readFileSync(HERE + "/layout.json"));
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const d = await io.read(HERE + "/source_서울시청.glb"), root = d.getRoot(), by = (n) => root.listNodes().find((q) => q.getName() === n), buf = root.listBuffers()[0];
const ground = by("SeoulCityHall_Site_Ground"), gm = ground.getMesh().listPrimitives()[0].getMaterial(), top = ground.getParentNode();
by("B1_Site_Perimeter_Wall").dispose(); ground.dispose();
// 광장 묶음
const plaza = by("Seoul_Plaza_Lawn_And_Facilities"); plaza.setTranslation([L.DX, 0, L.DZ]);
const kids = plaza.listChildren().filter((n) => !n.getMesh() && n.listChildren().length >= 4);
const pos = kids.map((n) => { const t = n.getTranslation(); return [+t[0].toFixed(2), +t[2].toFixed(2)]; });
if (process.env.LIST) { fs.writeFileSync(HERE + "/plaza_trees.json", JSON.stringify(pos)); console.log(pos); process.exit(); }
kids.forEach((n, i) => { const t = n.getTranslation(); n.setTranslation([t[0] + L.trees[i][0], t[1], t[2] + L.trees[i][1]]); });
// 바닥: 위쪽을 보는 세모와 옆면
function mesh(name, mat, tris, k) {
  const P = [], N = [], U = [];
  for (let [a, b, c] of tris) { const u = b.map((v, i) => v - a[i]), w = c.map((v, i) => v - a[i]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n) || 1; for (const q of [a, b, c]) { P.push(...q); N.push(n[0] / l, n[1] / l, n[2] / l); U.push(Math.abs(n[1] / l) > .5 ? q[0] * k[0] : (q[0] + q[2]) * k[0], Math.abs(n[1] / l) > .5 ? q[2] * k[1] : q[1] * k[1]); } }
  const A = (t, v) => d.createAccessor().setType(t).setArray(new Float32Array(v)).setBuffer(buf);
  top.addChild(d.createNode(name).setMesh(d.createMesh(name).addPrimitive(d.createPrimitive().setMaterial(mat).setAttribute("POSITION", A("VEC3", P)).setAttribute("NORMAL", A("VEC3", N)).setAttribute("TEXCOORD_0", A("VEC2", U)))));
}
const cap = (T, y) => T.map((t) => { const [a, b, c] = t, s = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); return (s < 0 ? [a, b, c] : [a, c, b]).map((p) => [p[0], y, p[1]]); });
const wall = (r, y0, y1, out) => { const o = []; let s = 0; r.forEach((p, i) => { const q = r[(i + 1) % r.length]; s += p[0] * q[1] - q[0] * p[1]; }); r.forEach((p, i) => { let q = r[(i + 1) % r.length], a = p; if ((s > 0) !== out) [a, q] = [q, a]; o.push([[a[0], y0, a[1]], [a[0], y1, a[1]], [q[0], y1, q[1]]], [[a[0], y0, a[1]], [q[0], y1, q[1]], [q[0], y0, q[1]]]); }); return o; };
const tt = gm.getBaseColorTextureInfo()?.getExtension("KHR_texture_transform")?.getScale() || [1, 1], T = 8, K = [1 / T / tt[0], 1 / T / tt[1]];
mesh("SeoulCityHall_Site_Ground", gm, [...cap(L.ground, 0), ...L.edge.flatMap((r) => wall(r, -.8, 0, true))], K);
const mat = (n, c) => d.createMaterial(n).setBaseColorFactor([...c, 1]).setRoughnessFactor(1).setMetallicFactor(0), curb = mat("Bed_Curb", [.55, .54, .5]), grass = mat("Bed_Grass", [.1, .2, .05]);
for (const b of L.beds) { mesh("Plaza_Bed_Curb", curb, [...cap(b.t, .34), ...b.r.flatMap((r) => wall(r, -.3, .34, true))], [1, 1]); mesh("Plaza_Bed_Grass", grass, [...cap(b.i, .46), ...b.ir.flatMap((r) => wall(r, .3, .46, true))], [1, 1]); }
await d.transform(dedup(), prune(), weld(), meshopt({ encoder: MeshoptEncoder, level: "medium" })); await io.write(OUT, d); console.log(OUT, (fs.statSync(OUT).size / 1e6).toFixed(2) + "MB");
