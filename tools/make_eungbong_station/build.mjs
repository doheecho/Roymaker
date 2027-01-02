// 옛 응봉역 GLB의 꼭짓점을 place.mjs 식으로 옮긴다: node build.mjs 옛.glb 새.glb   (무늬·재질·노드 이름은 그대로)
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { weld, meshopt, prune } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import fs from "fs"; import { pathToFileURL } from "url";
const { local, uv, xz } = await import(pathToFileURL(process.env.PLACE || new URL("./place.mjs", import.meta.url).pathname));
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(process.argv[2]), root = d.getRoot(), buf = root.listBuffers()[0];
const UN = -34.5; // 이보다 북쪽의 바닥(옛 가짜 진입로)은 잘라 낸다 — 실제 길은 tools/make_eungbong의 진입로가 잇는다
const sm = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); };
function move(x, y, z) { // 2번 출구: 아래 계단은 다리 쪽으로 기울이고(끝에서 동쪽 3m), 위 계단·연결판은 다리 보도에 닿게 서쪽으로 조금 당긴다
  if (z < -33.9 && x > 8 && x < 18.6 && y < 11.9) x += 3 * sm((-36 - z) / 22);
  else if (z < -33 && x > 18.6 && y > 9) x -= 1.6;
  const q = local(x, z); return [q[0], y, q[1]];
}
const nodes = root.listNodes(), job = []; let cut = 0;
for (const n of nodes) { const m = n.getMesh(); if (m) job.push([n, m, n.getWorldMatrix()]); }
const seen = new Map();
for (const [n, m, W] of job) {
  const key = m; if (seen.has(key)) throw new Error("같은 메시를 두 노드가 쓴다: " + n.getName()); seen.set(key, 1);
  for (const p of m.listPrimitives()) {
    const a = p.getAttribute("POSITION"), N = p.getAttribute("NORMAL"), uvA = p.listSemantics().filter((s) => s !== "POSITION" && s !== "NORMAL"), cnt = a.getCount(), v = [], nn = [], e = [0, 0, 0];
    for (let i = 0; i < cnt; i++) { a.getElement(i, e); const q = move(W[0] * e[0] + W[4] * e[1] + W[8] * e[2] + W[12], W[1] * e[0] + W[5] * e[1] + W[9] * e[2] + W[13], W[2] * e[0] + W[6] * e[1] + W[10] * e[2] + W[14]); v.push(...q); if (N) { N.getElement(i, e); const b = [W[0] * e[0] + W[4] * e[1] + W[8] * e[2], W[1] * e[0] + W[5] * e[1] + W[9] * e[2], W[2] * e[0] + W[6] * e[1] + W[10] * e[2]], L = Math.hypot(...b) || 1; nn.push(b[0] / L, b[1] / L, b[2] / L); } }
    const ix0 = p.getIndices(), ic = ix0 ? ix0.getCount() : cnt, I = []; for (let i = 0; i < ic; i++) I.push(ix0 ? ix0.getScalar(i) : i);
    const UU = (i) => uv(v[i * 3], v[i * 3 + 2])[0], at = {}; for (const s of uvA) { const A = p.getAttribute(s), k = A.getElementSize(), o = new Float32Array(cnt * k), t = []; for (let i = 0; i < cnt; i++) { A.getElement(i, t); for (let j = 0; j < k; j++) o[i * k + j] = t[j]; } at[s] = [Array.from(o), k, A]; }
    const J = []; let nv = cnt; // 낮은 바닥 삼각형만 북쪽 선에서 자른다
    const mid = (i, j) => { const ui = UU(i), uj = UU(j), t = (UN - ui) / (uj - ui); for (let k = 0; k < 3; k++) v.push(v[i * 3 + k] + (v[j * 3 + k] - v[i * 3 + k]) * t); if (N) for (let k = 0; k < 3; k++) nn.push(nn[i * 3 + k]); for (const s of uvA) { const [o, k] = at[s]; for (let c = 0; c < k; c++) o.push(o[i * k + c] + (o[j * k + c] - o[i * k + c]) * t); } return nv++; };
    for (let i = 0; i < I.length; i += 3) {
      const t = [I[i], I[i + 1], I[i + 2]], low = t.every((k) => v[k * 3 + 1] < 3.3), sx = t.map((k) => v[k * 3]), tree = (p.getMaterial()?.getName() || "").startsWith("나무");
      const u = t.map(UU), out = u.filter((q) => q < UN).length, v0 = uv(v[t[0] * 3], v[t[0] * 3 + 2])[1];
      if (!out || !(low || tree) || (v0 < 17 && !/^(역길|도로선|경계석|회보도|풀비탈|턱무늬)/.test(p.getMaterial().getName()))) { J.push(...t); continue; }
      cut++; if (out === 3 || tree) continue;
      const k = out === 1 ? u.findIndex((q) => q < UN) : u.findIndex((q) => q >= UN), A = t[k], B = t[(k + 1) % 3], C = t[(k + 2) % 3], ab = mid(A, B), ac = mid(A, C); if (out === 1) J.push(ab, B, C, ab, C, ac); else J.push(A, ab, ac);
    }
    if (!J.length) { p.dispose(); continue; }
    p.setAttribute("POSITION", d.createAccessor().setType("VEC3").setArray(new Float32Array(v)).setBuffer(buf)); if (N) p.setAttribute("NORMAL", d.createAccessor().setType("VEC3").setArray(new Float32Array(nn)).setBuffer(buf));
    for (const s of uvA) p.setAttribute(s, d.createAccessor().setType(at[s][2].getType()).setArray(new Float32Array(at[s][0])).setBuffer(buf));
    p.setIndices(d.createAccessor().setType("SCALAR").setArray(new Uint32Array(J)).setBuffer(buf));
  }
}
for (const n of nodes) n.setTranslation([0, 0, 0]).setRotation([0, 0, 0, 1]).setScale([1, 1, 1]);
await d.transform(prune({ keepLeaves: true }), weld(), meshopt({ encoder: MeshoptEncoder, level: "medium" })); await io.write(process.argv[3], d); console.log("자른 삼각형", cut, (fs.statSync(process.argv[3]).size / 1e6).toFixed(2) + "MB");
