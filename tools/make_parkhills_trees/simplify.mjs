// 금호파크힐스 GLB의 잎사귀 카드 나무(텍스처·투명)를 게임의 다른 나무(city_fill.js 조경수)와 같은 둥근 나무로 바꾼다.
// 쓰는 법: npm install --no-save @gltf-transform/core@4 @gltf-transform/extensions@4 @gltf-transform/functions@4 meshoptimizer three@0.160
//          node tools/make_parkhills_trees/simplify.mjs   (이미 바꾼 파일이면 아무것도 하지 않는다)
import path from "path"; import { fileURLToPath } from "url"; import * as THREE from "three";
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { meshopt, prune } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
const FILE = path.join(path.dirname(fileURLToPath(import.meta.url)), "../../models/place_금호파크힐스 (2).glb");
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const quiet = { debug() {}, info() {}, warn() {}, error: console.error }, doc = await io.read(FILE), root = doc.setLogger(quiet).getRoot(), nodes = Object.fromEntries(root.listNodes().filter((n) => n.getName().startsWith("tre_")).map((n) => [n.getName().slice(4), n]));
if (!nodes["활엽"]) { console.log("이미 바꾼 파일"); process.exit(0); }
const tri0 = root.listMeshes().reduce((a, m) => a + m.listPrimitives().reduce((b, p) => b + p.getIndices().getCount() / 3, 0), 0);
// 붙어 있는 삼각형 덩어리마다 상자 [x0,y0,z0,x1,y1,z1]
function parts(n) {
  if (!n) return []; const p = n.getMesh().listPrimitives()[0], P = p.getAttribute("POSITION"), A = p.getIndices().getArray(), M = n.getWorldMatrix(), N = P.getCount(), par = Int32Array.from({ length: N }, (_, i) => i), f = (i) => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; }, key = new Map(), v = [];
  for (let i = 0; i < N; i++) { const e = P.getElement(i, []), w = [0, 1, 2].map((k) => M[k] * e[0] + M[4 + k] * e[1] + M[8 + k] * e[2] + M[12 + k]); v.push(w); const q = w.map((x) => x.toFixed(2)).join(); if (key.has(q)) par[f(i)] = f(key.get(q)); else key.set(q, i); }
  for (let i = 0; i < A.length; i += 3) { par[f(A[i])] = f(A[i + 1]); par[f(A[i + 1])] = f(A[i + 2]); }
  const G = new Map(); for (let i = 0; i < N; i++) { const q = f(i); let b = G.get(q); if (!b) G.set(q, (b = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9])); for (let k = 0; k < 3; k++) { b[k] = Math.min(b[k], v[i][k]); b[k + 3] = Math.max(b[k + 3], v[i][k]); } } return [...G.values()];
}
const uni = (a, b) => [0, 1, 2].map((k) => Math.min(a[k], b[k])).concat([3, 4, 5].map((k) => Math.max(a[k], b[k]))), cx = (b) => (b[0] + b[3]) / 2, cz = (b) => (b[2] + b[5]) / 2;
// 가까운 상자끼리 묶기
function cluster(B, d, dy = 1e9) { const out = []; for (const b of [...B].sort((p, q) => p[1] - q[1])) { let best = null, bd = d; for (const c of out) { const r = Math.hypot(cx(b) - c.x, cz(b) - c.z); if (r < bd && Math.abs(b[1] - c.b[1]) < dy) { bd = r; best = c; } } if (best) { best.b = uni(best.b, b); best.n++; } else out.push({ x: cx(b), z: cz(b), b, n: 1 }); } return out; }
const LEAFS = { 활엽: "garden", 연두잎: "ginkgo", 자엽잎: "garden", 단풍잎: "garden", 흰꽃: "garden", 솔잎: "kpine" }, trunks = cluster([...parts(nodes["나무줄기"]), ...parts(nodes["배롱줄기"]), ...parts(nodes["소나무줄기"])], 1.3);
let lost = 0; for (const [k, kind] of Object.entries(LEAFS)) for (const b of parts(nodes[k])) { let best = null, bd = 3.6; for (const t of trunks) { const r = Math.hypot(cx(b) - t.x, cz(b) - t.z); if (r < bd && b[4] > t.b[1] && b[1] < t.b[4] + 4) { bd = r; best = t; } } if (!best) { lost++; continue; } best.leaf = best.leaf ? uni(best.leaf, b) : b; best.kind ??= kind; }
const shr = (k, d) => cluster(parts(nodes[k]), d, 0.7).map((c) => c.b), cones = parts(nodes["침엽콘"]), all = trunks.filter((t) => t.leaf);
// 나무는 곁들이는 정도로만: 큰 나무부터 고르되 서로 GAP 넘게 떨어진 것만 남긴다
const GAP = 11, wide = (t) => t.leaf[3] - t.leaf[0], thin = (L, gap, X, Z) => { const o = []; for (const t of L) if (o.every((q) => Math.hypot(X(t) - X(q), Z(t) - Z(q)) > gap)) o.push(t); return o; }, trees = thin(all.sort((a, b) => wide(b) - wide(a)), GAP, (t) => t.x, (t) => t.z);
// 게임 나무 모양(city_fill.js makeTreeGeos와 같은 수치)
const ball = (x, y, z, r, d = 0, sy = 1, dy = 0) => { const g = new THREE.IcosahedronGeometry(r, d); g.scale(1, sy, 1); g.translate(x, y, z); const p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { const a = [p.getX(i) - x, p.getY(i) - y - dy, p.getZ(i) - z], l = Math.hypot(...a) || 1; n.setXYZ(i, a[0] / l, a[1] / l, a[2] / l); } return g; };
const cone = (r, h, y) => { const g = new THREE.ConeGeometry(r, h, 6).toNonIndexed(); g.translate(0, y, 0); return g; }, GEO = { garden: [ball(0, 0, 0, 0.48), ball(0.26, 0.2, -0.1, 0.32), ball(-0.2, 0.16, 0.18, 0.3)], kpine: [[0, 0.34, 0, 0.3], [0.2, 0.12, 0.08, 0.32], [-0.22, -0.04, -0.1, 0.33], [0.06, -0.24, -0.2, 0.3]].map(([x, y, z, r]) => ball(x, y, z, r, 0, 0.5, -0.1)), shrub: [ball(0, 0, 0, 0.5, 0, 1, -0.2)], cone: [cone(0.5, 0.75, -0.12), cone(0.36, 0.6, 0.2)] }; GEO.ginkgo = GEO.garden; GEO.small = [ball(0, 0, 0, 0.5), ball(0.22, 0.2, -0.12, 0.36)]; // small = 숲 나무(40면)
const COL = { garden: [0x4b7a3c, 0x5a8a42, 0x416b36], ginkgo: [0x7aa344], kpine: [0x35593a], cone: [0x355a3a], shrub: [0x4d7a3f, 0x5b8a45], trunk: [0x66574a] }, out = {}; let seed = 5; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function put(kind, geos, x, y, z, sx, sy, sz, rot) { const c = COL[kind][(R() * COL[kind].length) | 0], o = (out[c] ??= { p: [], n: [] }), C = Math.cos(rot), S = Math.sin(rot); for (const g of geos) { const p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { const a = p.getX(i) * sx, b = p.getZ(i) * sz; o.p.push(x + a * C + b * S, y + p.getY(i) * sy, z - a * S + b * C); const u = n.getX(i) / sx, v = n.getY(i) / sy, w = n.getZ(i) / sz, l = Math.hypot(u, v, w) || 1; o.n.push((u * C + w * S) / l, v / l, (-u * S + w * C) / l); } } }
const stem = new THREE.CylinderGeometry(0.13, 0.24, 1, 5, 1, true).toNonIndexed(); stem.translate(0, 0.5, 0);
let big = 0; for (const t of trees) { const b = t.leaf, w = Math.min(4.6, Math.max(1.6, (b[3] - b[0] + b[5] - b[2]) / 2)), h = Math.min(4.8, Math.max(1.4, b[4] - b[1])), y = (b[1] + b[4]) / 2, k = t.kind, r = R() * 6.28, th = Math.max(0.6, y - t.b[1] + 0.2); put("trunk", [stem], t.x, t.b[1] - 0.2, t.z, Math.min(0.9, 0.35 + w * 0.1), th, Math.min(0.9, 0.35 + w * 0.1), r); if (k !== "kpine" && w > 3.4) big++; put(k, k !== "kpine" && w <= 3.4 ? GEO.small : GEO[k], t.x, y, t.z, w * 1.05, h * (k === "kpine" ? 1.1 : 1.05), w * 1.05, r); }
for (const b of cones) put("cone", GEO.cone, cx(b), (b[1] + b[4]) / 2, cz(b), b[3] - b[0], b[4] - b[1], b[5] - b[2], 0);
let ns = 0; for (const b of thin([...shr("수국", 2.6), ...shr("붉은관목", 2.6), ...shr("철쭉", 1)], 4.5, cx, cz)) { ns++; put("shrub", GEO.shrub, cx(b), b[1] + (b[4] - b[1]) * 0.45, cz(b), Math.max(1, b[3] - b[0]) * 1.12, Math.max(0.6, b[4] - b[1]) * 1.25, Math.max(1, b[5] - b[2]) * 1.12, 0); }
const parent = root.listScenes()[0], buf = root.listBuffers()[0], sib = nodes["활엽"].getParentNode?.() ?? null; if (sib && sib.getWorldMatrix().some((v, i) => Math.abs(v - (i % 5 === 0 ? 1 : 0)) > 1e-6)) throw new Error("부모 노드에 변환이 있다");
for (const k in nodes) if (k !== "바위") nodes[k].dispose();
// 같은 꼭짓점 합치기
const weld = (o) => { const K = new Map(), p = [], n = [], ix = []; for (let j = 0; j < o.p.length; j += 3) { const a = o.p.slice(j, j + 3), b = o.n.slice(j, j + 3), k = a.map((v) => v.toFixed(3)).join() + b.map((v) => v.toFixed(2)).join(); let q = K.get(k); if (q === undefined) { K.set(k, (q = p.length / 3)); p.push(...a); n.push(...b); } ix.push(q); } return { p, n, ix }; };
const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; let i = 0;
for (const [c, o0] of Object.entries(out)) { const o = weld(o0), m = doc.createMaterial("나무" + i).setBaseColorFactor([lin(c >> 16), lin((c >> 8) & 255), lin(c & 255), 1]).setRoughnessFactor(0.9).setMetallicFactor(0), ac = (a) => doc.createAccessor().setType("VEC3").setArray(new Float32Array(a)).setBuffer(buf), idx = doc.createAccessor().setType("SCALAR").setArray(new Uint32Array(o.ix)).setBuffer(buf); const nd = doc.createNode("tre_나무" + i).setMesh(doc.createMesh("tre_나무" + i++).addPrimitive(doc.createPrimitive().setMaterial(m).setIndices(idx).setAttribute("POSITION", ac(o.p)).setAttribute("NORMAL", ac(o.n)))); (sib ?? parent).addChild(nd); }
await doc.transform(prune({ keepLeaves: true, keepAttributes: true, keepExtras: true }));
await io.write(process.env.OUT || FILE, doc);
const tri1 = root.listMeshes().reduce((a, m) => a + m.listPrimitives().reduce((b, p) => b + p.getIndices().getCount() / 3, 0), 0); console.log("나무", all.length, "→", trees.length, "큰 나무", big, "못 붙인 잎", lost, "관목", ns, "삼각형", tri0, "→", tri1);
