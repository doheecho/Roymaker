// 남산1·3호터널 요금소(혼잡통행료 징수소) 모델: 지붕 네 귀퉁이는 브이월드 영상에서 읽은 raw, 차로 자리는 map_data.js의 도로를 따른다
//   npm i --no-save @gltf-transform/core@4 @gltf-transform/extensions@4 sharp && node tools/make_roads/build_tolls.mjs
import { Document, NodeIO } from "@gltf-transform/core"; import { EXTTextureWebP } from "@gltf-transform/extensions"; import sharp from "sharp"; import fs from "node:fs";
const ROOT = new URL("../../", import.meta.url), M = 1.56, { ROAD_SEGMENTS } = await import(new URL("map_data.js", ROOT));
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]], mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], hyp = (v) => Math.hypot(...v);
const TOLLS = [
  { file: "place_남산1호터널요금소", name: "남산1호터널", quad: [[-4340.4, -221.5], [-4283.9, -246.1], [-4272.2, -220.6], [-4325.8, -191.3]], floor: 5.4, top: 8.6, roof: [0.13, 0.25, 0.22], sky: [7, 3], center: [-4305.6, -219.9] },
  { file: "place_남산3호터널요금소", name: "남산3호터널", quad: [[-5681.8, -389.2], [-5601.5, -377.9], [-5602.5, -351.5], [-5684, -357.8]], floor: 5.4, top: 9.4, roof: [0.24, 0.4, 0.24], sky: [5, 1], center: [-5642.5, -369.1] },
];
for (const T of TOLLS) {
  const C = T.center, toM = (p) => [(p[0] - C[0]) / M, (p[1] - C[1]) / M], [A, B, D, E] = T.quad.map(toM); // A-B 북쪽 변, E-D 남쪽 변
  const mats = {}, store = {};
  const tri = (m, ps, uv) => { const s = (store[m] ||= { pos: [], nor: [], uv: [], idx: [] }), b = s.pos.length / 3, e1 = ps[1].map((v, i) => v - ps[0][i]), e2 = ps[2].map((v, i) => v - ps[0][i]), n = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]], l = Math.hypot(...n) || 1; ps.forEach((p, i) => { s.pos.push(...p); s.nor.push(...n.map((v) => v / l)); s.uv.push(...(uv ? uv[i] : [0, 0])); }); for (let i = 1; i + 1 < ps.length; i++) s.idx.push(b, b + i, b + i + 1); };
  const prism = (m, q, y0, y1, mt) => { // q: 위에서 볼 때 아무 방향 사각형
    let ar = 0; q.forEach((p, i) => { const r = q[(i + 1) % q.length]; ar += p[0] * r[1] - r[0] * p[1]; }); const w = ar > 0 ? [...q].reverse() : q; // 위에서 반시계(+y 법선)
    tri(mt || m, w.map((p) => [p[0], y1, p[1]])); tri(m, [...w].reverse().map((p) => [p[0], y0, p[1]]));
    w.forEach((p, i) => { const r = w[(i + 1) % w.length]; tri(m, [[p[0], y0, p[1]], [r[0], y0, r[1]], [r[0], y1, r[1]], [p[0], y1, p[1]]]); });
  };
  const at = (u, v) => [0, 1].map((i) => (A[i] * (1 - u) + B[i] * u) * (1 - v) + (E[i] * (1 - u) + D[i] * u) * v); // u: 서→동, v: 북→남
  const cell = (u0, u1, v0, v1) => [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)];
  const LX = hyp(sub(mid(B, D), mid(A, E))), LZ = hyp(sub(mid(E, D), mid(A, B))), du = (m) => m / LX, dv = (m) => m / LZ;
  // 윗집: 바닥판, 벽, 창 띠, 앞뒤 흰 난간, 지붕과 천창
  prism("white", cell(0, 1, 0, 1), T.floor, T.floor + 0.5); prism("wall", cell(du(0.3), 1 - du(0.3), dv(0.5), 1 - dv(0.5)), T.floor + 0.5, T.top, "roof");
  for (const [v0, v1] of [[0, dv(1.1)], [1 - dv(1.1), 1]]) { prism("white", cell(0, 1, v0, v1), T.top - 0.5, T.top + 0.7); prism("white", cell(0, 1, v0, v1), T.floor - 0.5, T.floor + 0.6); }
  for (const v of [dv(0.38), 1 - dv(0.5)]) prism("glass", cell(0.02, 0.98, v, v + dv(0.12)), T.floor + 1, T.top - 0.8);
  const [nx, nz] = T.sky; for (let i = 0; i < nx; i++) for (let k = 0; k < nz; k++) { const u = 0.1 + (0.8 * (i + 0.5)) / nx, v = 0.2 + (0.6 * (k + 0.5)) / nz; prism("glass", cell(u - du(1.3), u + du(1.3), v - dv(nz > 1 ? 0.6 : 2), v + dv(nz > 1 ? 0.6 : 2)), T.top, T.top + 0.35); }
  // 차로: 건물 가운데 선을 지나는 찻길의 가운데와 폭
  const P0 = mid(T.quad[0], T.quad[3]), P1 = mid(T.quad[1], T.quad[2]), d = sub(P1, P0), L = hyp(d), lanes = [], marks = new Set([0.01, 0.99]);
  for (const r of ROAD_SEGMENTS) { if (r.bore || r.elevA || !r.lanes) continue; const e = sub(r.b, r.a), det = d[0] * -e[1] + e[0] * d[1]; if (Math.abs(det) < 1e-6) continue; const q = sub(r.a, P0), u = (q[0] * -e[1] + e[0] * q[1]) / det, t = (d[0] * q[1] - d[1] * q[0]) / det; if (u < 0 || u > 1 || t < 0 || t > 1 || r.width < 15) continue; const h = r.width / L; for (let k = 0; k <= r.lanes; k++) { const x = u - h / 2 + (h * k) / r.lanes; if (k < r.lanes) lanes.push([x + h / r.lanes / 2, r.oneway]); if (k % 2 === 0 || k === r.lanes) marks.add(+x.toFixed(4)); } }
  const ms = [...marks].sort((a, b) => a - b).filter((v, i, l) => !i || v - l[i - 1] > du(1.8));
  ms.forEach((u, i) => { // 요금소 섬: 턱·기둥·부스·노란 충돌막이
    const w = du(0.45); prism("curb", cell(u - w, u + w, -0.18, 1.18), -0.3, 0.2); prism("white", cell(u - du(0.25), u + du(0.25), 0.1, 0.1 + dv(0.6)), 0.2, T.floor); prism("white", cell(u - du(0.25), u + du(0.25), 0.9 - dv(0.6), 0.9), 0.2, T.floor);
    for (const v of [-0.18, 1.18 - dv(0.5)]) prism("yellow", cell(u - w, u + w, v, v + dv(0.5)), 0.2, 1.1);
    if (i && i < ms.length - 1) { prism("booth", cell(u - du(0.5), u + du(0.5), 0.4, 0.4 + dv(2.4)), 0.2, 1.2); prism("glass", cell(u - du(0.48), u + du(0.48), 0.4, 0.4 + dv(2.4)), 1.2, 2.2); prism("booth", cell(u - du(0.6), u + du(0.6), 0.39, 0.4 + dv(2.6)), 2.2, 2.45); }
  });
  // 차로 위 신호(들어가는 쪽 초록 화살표 자리, 반대쪽 빨강)
  lanes.forEach(([u], i) => { for (const [v, s] of [[-dv(0.15), -1], [1, 1]]) { const west = u < 0.5, go = (s < 0) === west; prism(go ? "green" : "red", cell(u - du(0.35), u + du(0.35), v, v + dv(0.15)), T.floor - 0.35, T.floor + 0.35); } });
  // 이름판(앞뒤)
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="128"><rect width="1024" height="128" fill="#0f4c33"/><text x="512" y="92" font-size="84" font-weight="700" font-family="Noto Sans CJK KR, Noto Sans KR, NanumGothic, sans-serif" fill="#fff" text-anchor="middle">${T.name} 요금소</text></svg>`;
  const png = await sharp(Buffer.from(svg)).webp({ quality: 90 }).toBuffer();
  for (const [v, f] of [[-dv(0.06), 1], [1 + dv(0.06), -1]]) { const a = at(0.5 + f * du(6.4), v), b = at(0.5 - f * du(6.4), v), y0 = T.top - 0.95, y1 = T.top + 0.65; tri("sign", [[a[0], y0, a[1]], [b[0], y0, b[1]], [b[0], y1, b[1]], [a[0], y1, a[1]]], [[0, 1], [1, 1], [1, 0], [0, 0]]); }
  const doc = new Document(), buf = doc.createBuffer(); doc.createExtension(EXTTextureWebP).setRequired(true);
  const COL = { white: [0.86, 0.86, 0.83], wall: [0.62, 0.64, 0.64], roof: T.roof, glass: [0.12, 0.2, 0.25], curb: [0.6, 0.6, 0.58], yellow: [0.95, 0.66, 0.08], booth: [0.8, 0.82, 0.84], green: [0.1, 0.8, 0.3], red: [0.85, 0.1, 0.08], sign: [1, 1, 1] };
  const mesh = doc.createMesh("toll");
  for (const [k, s] of Object.entries(store)) {
    const m = doc.createMaterial(k).setBaseColorFactor([...COL[k], 1]).setRoughnessFactor(k === "glass" ? 0.25 : 0.85).setMetallicFactor(0);
    if (k === "green" || k === "red") m.setEmissiveFactor(COL[k]);
    if (k === "sign") m.setBaseColorTexture(doc.createTexture("sign").setImage(png).setMimeType("image/webp"));
    const acc = (type, arr) => doc.createAccessor().setType(type).setArray(arr).setBuffer(buf), p = doc.createPrimitive().setMaterial(m).setIndices(acc("SCALAR", new Uint16Array(s.idx))).setAttribute("POSITION", acc("VEC3", new Float32Array(s.pos))).setAttribute("NORMAL", acc("VEC3", new Float32Array(s.nor)));
    if (k === "sign") p.setAttribute("TEXCOORD_0", acc("VEC2", new Float32Array(s.uv)));
    mesh.addPrimitive(p);
  }
  doc.createScene().addChild(doc.createNode("toll").setMesh(mesh));
  const out = new URL(`models/${T.file}.glb`, ROOT); fs.writeFileSync(out, await new NodeIO().registerExtensions([EXTTextureWebP]).writeBinary(doc));
  console.log(T.file, "섬", ms.length, "차로", lanes.length, `${LX.toFixed(0)}×${LZ.toFixed(0)}m`, fs.statSync(out).size);
}
