// 받은 동 GLB 손질: node prep.mjs 입력 출력 '뺄 이름 정규식' 가로배율 세로배율 — 옛 상가(텐즈힐몰 밑동·간판)를 빼고, 필요하면 가로·세로로만 늘린다(높이는 그대로)
import { NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer"; import { prune } from "@gltf-transform/functions";
await MeshoptDecoder.ready; await MeshoptEncoder.ready; const [, , a, b, re, kx, kz, wp] = process.argv, io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder }), d = await io.read(a), R = re && new RegExp(re), out = [];
// 부분 맞춤(layout.py WARP): 조각마다 px 자리에서 읽은 만큼 남북으로 옮긴다
if (wp) {
  const w = JSON.parse(wp), itp = (x, X, Y) => { if (x <= X[0]) return Y[0]; for (let i = 1; i < X.length; i++) if (x <= X[i]) return Y[i - 1] + ((Y[i] - Y[i - 1]) * (x - X[i - 1])) / (X[i] - X[i - 1]); return Y[Y.length - 1]; }; let c = 0;
  for (const n of d.getRoot().listNodes()) {
    const m0 = n.getMesh(); if (!m0) continue; const W = n.getWorldMatrix(), m = m0.clone(); let hit = 0;
    for (const p0 of m0.listPrimitives()) {
      const sp = w.n[c++]; if (!sp) continue; hit = 1; const p = p0.clone(), P = p0.getAttribute("POSITION"), N = P.getCount(), o = new Float32Array(N * 3), v = [0, 0, 0], [sh, U, V, T] = sp, det = W[0] * (W[5] * W[10] - W[6] * W[9]) - W[4] * (W[1] * W[10] - W[2] * W[9]) + W[8] * (W[1] * W[6] - W[2] * W[5]);
      const I = [(W[5] * W[10] - W[6] * W[9]) / det, (W[8] * W[6] - W[4] * W[10]) / det, (W[4] * W[9] - W[8] * W[5]) / det, (W[2] * W[9] - W[1] * W[10]) / det, (W[0] * W[10] - W[8] * W[2]) / det, (W[8] * W[1] - W[0] * W[9]) / det, (W[1] * W[6] - W[2] * W[5]) / det, (W[4] * W[2] - W[0] * W[6]) / det, (W[0] * W[5] - W[4] * W[1]) / det];
      for (let i = 0; i < N; i++) {
        P.getElement(i, v); const X = W[0] * v[0] + W[4] * v[1] + W[8] * v[2] + W[12], Z = W[2] * v[0] + W[6] * v[1] + W[10] * v[2] + W[14], a1 = w.o[0] + w.s * X * +kx, a2 = w.o[1] + w.s * Z * +kz, x = w.a[0] * a1 + w.a[1] * a2, y = w.a[2] * a1 + w.a[3] * a2;
        const e = itp(x, U, T.map((t) => itp(y + sh * x, V, t))), dx = (e * w.m[0]) / w.s / +kx, dz = (e * w.m[1]) / w.s / +kz; for (let k = 0; k < 3; k++) o[i * 3 + k] = v[k] + I[k * 3] * dx + I[k * 3 + 2] * dz;
      }
      p.setAttribute("POSITION", d.createAccessor().setType("VEC3").setBuffer(P.getBuffer()).setArray(o)); m.removePrimitive(p0).addPrimitive(p);
    }
    if (hit) n.setMesh(m);
  }
}
if (R) for (const n of d.getRoot().listNodes()) if (n.getMesh() && R.test(n.getName() || n.getMesh().getName())) { out.push(n.getName()); n.setMesh(null); }
if (+kx !== 1 || +kz !== 1) { const sc = d.getRoot().getDefaultScene() || d.getRoot().listScenes()[0], n = d.createNode("stretchXZ"); for (const c of sc.listChildren()) n.addChild(c); sc.addChild(n); n.setScale([+kx, 1, +kz]); }
await d.transform(prune()); await io.write(b, d); console.log(b, "뺀 것", out.length, out.slice(0, 3).join(" "));
