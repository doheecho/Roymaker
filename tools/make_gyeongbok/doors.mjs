// 경복궁 문 GLB의 고정 문짝(한 장짜리 판)을 가운데서 잘라 두 짝으로 나누고 경첩 노드(…LeftPivot/…RightPivot)를 단다.
//   node doors.mjs            (@gltf-transform/core, extensions, meshoptimizer 필요)
// 게임(setupPlaceDoors)은 이름이 Pivot으로 끝나는 노드를 경첩으로 보고 다가가면 연다.
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import { prune } from "@gltf-transform/functions";
import { fileURLToPath } from "url"; import path from "path";
const DIR = process.env.MODELS || path.join(path.dirname(fileURLToPath(import.meta.url)), "../../models/");
// 파일 → 문 칸 상자들 [x0, y0, z0, x1, y1, z1] (모델 좌표 m, 이 안에 통째로 들어가는 조각이 문짝)
const T = {
  "place_경복궁_사정문": [[-3.8, .3, -.15, -1.6, 3.4, .15], [-1.35, .3, -.15, 1.35, 3.4, .15], [1.6, .3, -.15, 3.8, 3.4, .15]],
  "place_경복궁_양의문": [[-4.35, .3, -.15, -1.75, 3.1, .15], [-1.55, .3, -.15, 1.55, 3.45, .15], [1.75, .3, -.15, 4.35, 3.1, .15]],
  "valued/place_경복궁_협생문": [[-2, .3, -.15, 2, 3.45, .15]],
  "place_경복궁_취향교문": [[-1.05, .1, -.06, 1.05, 2.45, .06]],      // build.py chwimun을 다시 돌리면 이것도 다시
  "place_경복궁_동궁담": [[-28.95, .02, 1.8, -28.74, 2.8, 4.1]],      // 서남쪽 초록 문. build.py dam을 다시 돌리면 이것도 다시
  "place_경복궁_사정문행각": [...[-37.97, -30.77, -23.57, -16.37, -9.17, 7.03, 14.23, 21.43, 28.63, 35.83].map((x) => [x - .02, .5, -2.45, x + 2.16, 3.7, -2.15]), [-4.65, .5, .1, -4.35, 3.7, 2.2], [4.35, .5, .1, 4.65, 3.7, 2.2]],
  "place_경복궁_근정문행각우": [[-19.65, .45, 55.6, -19.35, 3.7, 57.9], [-19.65, .45, 53.1, -19.35, 3.7, 55.4]],
  "place_경복궁_흥례문동행각": [[-7.9, -.05, -35.8, -5.6, 2.8, -35.5], [-45.55, 1.2, 29.1, -45.25, 4.5, 31.4], [-43.2, 1.2, 29.1, -42.9, 4.5, 31.4], [-7.9, .68, -30.9, -6.35, 3, -30.6]],
  "place_경복궁_흥례문서행각": [[5.6, -.05, -35.8, 7.9, 2.8, -35.5], [45.03, 1.2, 14, 45.33, 3.85, 16.1], [6.35, .68, -30.9, 7.87, 3, -30.6], [40.2, 1.2, 14.1, 40.5, 3.45, 15.35]],
  "place_경복궁_사정전동행각": [[-.1, .28, 14.68, .14, 2.85, 16.88], [2.18, .28, -17.18, 2.42, 3.45, -14.68]],
};
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const only = process.argv.slice(2);
for (const [f, boxes] of Object.entries(T)) {
  if (only.length && !only.some((o) => f.endsWith(o))) continue;
  const doc = await io.read(DIR + f + ".glb"), root = doc.getRoot(), scene = root.listScenes()[0], buf = root.listBuffers()[0];
  if (root.listNodes().some((n) => /^Door\d+_LeftPivot$/.test(n.getName()))) { console.log(f, "이미 했다"); continue; }
  const seen = new Set();                          // 여러 칸이 한 모양을 나눠 쓰면 먼저 따로 떼어 둔다
  for (const n of root.listNodes()) { const m = n.getMesh(); if (!m) continue; if (seen.has(m)) { const c = m.clone(); m.listPrimitives().forEach((p) => { c.removePrimitive(p); c.addPrimitive(p.clone()); }); n.setMesh(c); } seen.add(m); }
  const got = boxes.map(() => []);                 // 칸마다 삼각형들 {mat, v:[{p,n,uv}×3]}
  for (const node of root.listNodes()) {
    const mesh = node.getMesh(); if (!mesh) continue;
    const w = node.getWorldMatrix(), X = (v) => [0, 1, 2].map((k) => w[k] * v[0] + w[4 + k] * v[1] + w[8 + k] * v[2] + w[12 + k]), D = (v) => { const r = [0, 1, 2].map((k) => w[k] * v[0] + w[4 + k] * v[1] + w[8 + k] * v[2]), l = Math.hypot(...r) || 1; return r.map((q) => q / l); };
    for (const p of mesh.listPrimitives()) {
      const A = p.getAttribute("POSITION"), N = p.getAttribute("NORMAL"), U = p.getAttribute("TEXCOORD_0"), I = p.getIndices(), M = I ? I.getCount() : A.getCount(), P = [], id = [], key = new Map();
      for (let i = 0; i < A.getCount(); i++) { const q = X(A.getElement(i, [])), s = q.map((x) => x.toFixed(3)).join(); P.push(q); if (!key.has(s)) key.set(s, i); id.push(key.get(s)); }
      const at = (i) => (I ? I.getScalar(i) : i), uf = P.map((_, i) => i), g = (i) => { while (uf[i] !== i) i = uf[i] = uf[uf[i]]; return i; };
      for (let i = 0; i < M; i += 3) for (const j of [1, 2]) uf[g(id[at(i)])] = g(id[at(i + j)]);
      const B = new Map();
      for (let i = 0; i < M; i++) { const r = g(id[at(i)]), q = P[at(i)], b = B.get(r) || [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let k = 0; k < 3; k++) { b[k] = Math.min(b[k], q[k]); b[3 + k] = Math.max(b[3 + k], q[k]); } B.set(r, b); }
      const which = new Map(); for (const [r, b] of B) { const j = boxes.findIndex((c) => [0, 1, 2].every((k) => b[k] >= c[k] - .005 && b[3 + k] <= c[3 + k] + .005)); if (j >= 0) which.set(r, j); }
      if (!which.size) continue;
      const keep = [];
      for (let i = 0; i < M; i += 3) {
        const j = which.get(g(id[at(i)]));
        if (j === undefined) keep.push(at(i), at(i + 1), at(i + 2));
        else got[j].push({ mat: p.getMaterial(), v: [0, 1, 2].map((k) => { const a = at(i + k); return { p: P[a], n: N ? D(N.getElement(a, [])) : [0, 1, 0], uv: U ? U.getElement(a, []) : [0, 0] }; }) });
      }
      if (!keep.length) { mesh.removePrimitive(p); continue; }
      p.setIndices(doc.createAccessor().setType("SCALAR").setArray(A.getCount() > 65535 ? new Uint32Array(keep) : new Uint16Array(keep)).setBuffer(buf));
    }
  }
  let made = 0;
  got.forEach((tris, j) => {
    if (!tris.length) { console.log("  없음", f, j, boxes[j].join(" ")); return; }
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; tris.forEach((t) => t.v.forEach((q) => { for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], q.p[k]); hi[k] = Math.max(hi[k], q.p[k]); } }));
    const ax = hi[0] - lo[0] > hi[2] - lo[2] ? 0 : 2, o = 2 - ax, mid = (lo[ax] + hi[ax]) / 2, th = (lo[o] + hi[o]) / 2;
    for (const side of [-1, 1]) {
      const byMat = new Map(), add = (mat, a, b, c) => { if (!byMat.has(mat)) byMat.set(mat, []); byMat.get(mat).push(a, b, c); };
      for (const t of tris) {                       // 가운데 면으로 자른다
        const out = []; const cut = mid + side * .008, d = (q) => side * (q.p[ax] - cut);
        t.v.forEach((a, i) => { const b = t.v[(i + 1) % 3], da = d(a), db = d(b); if (da >= 0) out.push(a); if (da * db < 0) { const s = da / (da - db), L = (x, y) => x.map((q, k) => q + (y[k] - q) * s); out.push({ p: L(a.p, b.p), n: L(a.n, b.n), uv: L(a.uv, b.uv) }); } });
        for (let i = 2; i < out.length; i++) add(t.mat, out[0], out[i - 1], out[i]);
      }
      if (hi[o] - lo[o] > .05) {                    // 잘린 옆면 막기
        const c = mid + side * .008, uv = tris[0].v[0].uv, n = [0, 0, 0]; n[ax] = -side; const V = (y, z) => { const p = [0, y, 0]; p[ax] = c; p[o] = z; return { p, n, uv }; }, Q = [V(lo[1], lo[o]), V(lo[1], hi[o]), V(hi[1], hi[o]), V(hi[1], lo[o])];
        const cw = (ax === 0 ? 1 : -1) * side > 0; const q = cw ? Q : [...Q].reverse(); add(tris[0].mat, q[0], q[1], q[2]); add(tris[0].mat, q[0], q[2], q[3]);
      }
      const h = [0, lo[1], 0]; h[ax] = side < 0 ? lo[ax] : hi[ax]; h[o] = th;
      const nm = `Door${j}_${side < 0 ? "Left" : "Right"}`, mesh = doc.createMesh(nm + "Leaf");
      for (const [mat, vs] of byMat) {
        const acc = (type, arr) => doc.createAccessor().setType(type).setArray(new Float32Array(arr)).setBuffer(buf);
        const pr = doc.createPrimitive().setAttribute("POSITION", acc("VEC3", vs.flatMap((v) => v.p.map((q, k) => q - h[k])))).setAttribute("NORMAL", acc("VEC3", vs.flatMap((v) => v.n))).setAttribute("TEXCOORD_0", acc("VEC2", vs.flatMap((v) => v.uv)));
        if (mat) pr.setMaterial(mat); mesh.addPrimitive(pr);
      }
      scene.addChild(doc.createNode(nm + "Pivot").setTranslation(h).addChild(doc.createNode(nm + "Leaf").setMesh(mesh)));
    }
    made++;
  });
  for (const n of root.listNodes()) if (n.getMesh() && !n.getMesh().listPrimitives().length) n.setMesh(null);
  await doc.transform(prune({ keepLeaves: true })); await io.write(DIR + f + ".glb", doc); console.log(f, "문", made, "/", boxes.length);
}
