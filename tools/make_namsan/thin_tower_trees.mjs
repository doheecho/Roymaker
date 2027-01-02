// N서울타워 GLB에 든 나무 가운데 오름길 부지(rings.json) 안에 선 것만 뺀다(계단 위에 나무가 서는 것을 막고, 그 자리 나무는 오름길 GLB가 심는다)
// node thin_tower_trees.mjs 입력.glb 출력.glb rings.json
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { meshopt, prune } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import fs from "fs";
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(process.argv[2]), ring = JSON.parse(fs.readFileSync(process.argv[4]));
const OX = -4961.3, OZ = 580.6, S = 1.56, inside = (x, z) => { let c = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) if ((ring[i][1] > z) !== (ring[j][1] > z) && x < ((ring[j][0] - ring[i][0]) * (z - ring[i][1])) / (ring[j][1] - ring[i][1]) + ring[i][0]) c = !c; return c; };
const comps = (p, n) => { // 이어진 덩어리와 가운데(raw)
  const P = p.getAttribute("POSITION"), A = Array.from(p.getIndices().getArray()), M = n.getWorldMatrix(), cnt = P.getCount(), par = new Int32Array(cnt).map((_, i) => i), v = [0, 0, 0], W = [], key = new Map();
  const f = (a) => { while (par[a] !== a) a = par[a] = par[par[a]]; return a; };
  for (let i = 0; i < cnt; i++) { P.getElement(i, v); const w = [0, 1, 2].map((k) => M[k] * v[0] + M[4 + k] * v[1] + M[8 + k] * v[2] + M[12 + k]); W.push(w); const k = w.map((q) => Math.round(q * 50)).join(); key.has(k) ? (par[f(i)] = f(key.get(k))) : key.set(k, i); }
  for (let t = 0; t < A.length; t += 3) { par[f(A[t])] = f(A[t + 1]); par[f(A[t + 1])] = f(A[t + 2]); }
  const C = new Map(); for (let i = 0; i < cnt; i++) { const r = f(i), c = C.get(r) || [0, 0, 0]; c[0] += W[i][0]; c[1] += W[i][2]; c[2]++; C.set(r, c); }
  return { A, f, C: new Map([...C].map(([r, c]) => [r, [OX + (c[0] / c[2]) * S, OZ + (c[1] / c[2]) * S]])) };
};
const L = []; for (const n of d.getRoot().listNodes()) for (const p of n.getMesh()?.listPrimitives() || []) { const nm = p.getMaterial()?.getName() || ""; if (/^(pine2?|trunk|lf\d|or\d|yl\d)$/.test(nm)) L.push({ p, nm, ...comps(p, n) }); }
// 줄기가 부지 안이면 그 나무를 빼고, 잎은 가장 가까운 줄기를 따라간다
const trunks = L.filter((q) => q.nm === "trunk").flatMap((q) => [...q.C.values()].map((c) => [...c, inside(...c)]));
let cut = 0;
for (const q of L) {
  const bad = new Set([...q.C].filter(([, c]) => { if (q.nm === "trunk") return inside(...c); let b = null, m = 1e9; for (const t of trunks) { const e = (t[0] - c[0]) ** 2 + (t[1] - c[1]) ** 2; if (e < m) { m = e; b = t; } } return b[2]; }).map(([r]) => r)); if (!bad.size) continue;
  const B = []; for (let t = 0; t < q.A.length; t += 3) if (!bad.has(q.f(q.A[t]))) B.push(q.A[t], q.A[t + 1], q.A[t + 2]);
  cut += bad.size; console.log(q.nm, "뺀 덩어리", bad.size, "/", q.C.size); const I = q.p.getIndices(); I.setArray(I.getArray().constructor.from(B));
}
if (cut) { await d.transform(prune(), meshopt({ encoder: MeshoptEncoder, level: "medium" })); await io.write(process.argv[3], d); }
