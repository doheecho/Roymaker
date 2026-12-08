// spec.json → 동마다 GLB(raw 미터, 원점 = 동 가운데 바닥, 긴 축 = +x). 배치 회전은 PLACES.rotationDeg로.
import { Document, NodeIO } from "@gltf-transform/core";
import earcut from "earcut";
import fs from "fs";
const DIR = process.argv[2], OUT = process.argv[3];
const spec = JSON.parse(fs.readFileSync(`${DIR}/spec.json`, "utf8"));
const FH = 4.2, BASE_F = 2, SKIRT = 8, PARAPET = 1.4, BAY = 6;
const png = (f) => fs.readFileSync(`${DIR}/${f}`);
const io = new NodeIO();
const results = [];
for (const [bi, b] of spec.buildings.entries()) {
  const S = spec.styles[b.style];
  const doc = new Document(); const buf = doc.createBuffer();
  const tex = (f) => doc.createTexture(f).setImage(png(f)).setMimeType("image/png");
  const tFac = tex("facade.png"), tBase = tex("base.png"), tRoof = tex("roof.png");
  const mat = (name, color, t, dbl = false) => { const m = doc.createMaterial(name).setBaseColorFactor([...color, 1]).setRoughnessFactor(0.85).setMetallicFactor(0).setDoubleSided(dbl); if (t) m.setBaseColorTexture(t); return m; };
  const mats = {
    base: mat("base", S.base, tBase), wall: mat("wall", S.wall, tFac), top: mat("top", S.top, tFac, true),
    roof: mat("roof", S.roof, tRoof), crown: mat("crown", S.top, null, true), core: mat("core", S.wall, null),
  };
  const groups = {}; // material -> {p,n,uv,idx}
  const G = (k) => (groups[k] ||= { p: [], n: [], uv: [], idx: [] });
  const quad = (k, a, b, c, d, n, uvs) => { // a,b,c,d CCW seen from outside
    const g = G(k), o = g.p.length / 3;
    [a, b, c, d].forEach((v, i) => { g.p.push(...v); g.n.push(...n); g.uv.push(...uvs[i]); });
    g.idx.push(o, o + 1, o + 2, o, o + 2, o + 3);
  };
  // 밖에서 볼 때 반시계가 되게 다각형 방향을 맞춘다(x-z 평면, 위에서 내려다봄)
  let poly = b.poly.map(([x, z]) => [x, z]);
  let a2 = 0; for (let i = 0; i < poly.length; i++) { const [x1, z1] = poly[i], [x2, z2] = poly[(i + 1) % poly.length]; a2 += x1 * z2 - x2 * z1; }
  if (a2 > 0) poly.reverse(); // x-z에서 시계(위에서 보면 반시계 — y가 위, z가 화면 아래쪽이라 뒤집힌다)
  const H = b.floors * FH;
  const walls = (k, y0, y1, vScale, ext = 0) => {
    let s = 0;
    for (let i = 0; i < poly.length; i++) {
      const [x1, z1] = poly[i], [x2, z2] = poly[(i + 1) % poly.length];
      const dx = x2 - x1, dz = z2 - z1, L = Math.hypot(dx, dz); if (L < 1e-6) continue;
      let nx = dz / L, nz = -dx / L; // 바깥 법선(아래에서 확인해 뒤집음)
      const mx = (x1 + x2) / 2 + nx * 0.01, mz = (z1 + z2) / 2 + nz * 0.01;
      if (inside(poly, mx, mz)) { nx = -nx; nz = -nz; }
      const u0 = s / BAY, u1 = (s + L) / BAY; s += L;
      const v0 = (y1 - y0) / vScale;
      const A = [x1, y0, z1], B = [x2, y0, z2], C = [x2, y1, z2], D = [x1, y1, z1];
      // 바깥에서 볼 때 반시계: A,B,C,D 순서가 맞는지 법선과 비교
      const cr = [(B[1] - A[1]) * (D[2] - A[2]) - (B[2] - A[2]) * (D[1] - A[1]), (B[2] - A[2]) * (D[0] - A[0]) - (B[0] - A[0]) * (D[2] - A[2]), (B[0] - A[0]) * (D[1] - A[1]) - (B[1] - A[1]) * (D[0] - A[0])];
      const uvs = [[u0, v0], [u1, v0], [u1, 0], [u0, 0]];
      if (cr[0] * nx + cr[2] * nz >= 0) quad(k, A, B, C, D, [nx, 0, nz], uvs);
      else quad(k, B, A, D, C, [nx, 0, nz], [uvs[1], uvs[0], uvs[3], uvs[2]]);
    }
  };
  walls("base", -SKIRT, BASE_F * FH, FH);
  walls("wall", BASE_F * FH, H - FH, FH);
  walls("top", H - FH, H + PARAPET, FH);
  // 지붕(난간보다 조금 낮게)
  const roofY = H + 0.2;
  const flat = poly.flat(); const tri = earcut(flat);
  { const g = G("roof"), o = g.p.length / 3;
    poly.forEach(([x, z]) => { g.p.push(x, roofY, z); g.n.push(0, 1, 0); g.uv.push(x / 8, z / 8); });
    for (let i = 0; i < tri.length; i += 3) {
      const [i0, i1, i2] = [tri[i], tri[i + 1], tri[i + 2]];
      const p0 = poly[i0], p1 = poly[i1], p2 = poly[i2];
      const cy = (p1[1] - p0[1]) * (p2[0] - p0[0]) - (p1[0] - p0[0]) * (p2[1] - p0[1]); // 위(+y) 법선이 되게
      if (cy > 0) g.idx.push(o + i0, o + i1, o + i2); else g.idx.push(o + i0, o + i2, o + i1);
    } }
  // 옥탑(엘리베이터·계단실) + 꼭대기 장식 틀
  const box = (k, cx, cz, w, d, y0, y1) => {
    const x0 = cx - w / 2, x1 = cx + w / 2, z0 = cz - d / 2, z1 = cz + d / 2, u = (a) => a / BAY, v = (y1 - y0) / FH;
    quad(k, [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1], [[0, v], [u(w), v], [u(w), 0], [0, 0]]);
    quad(k, [x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1], [[0, v], [u(w), v], [u(w), 0], [0, 0]]);
    quad(k, [x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [1, 0, 0], [[0, v], [u(d), v], [u(d), 0], [0, 0]]);
    quad(k, [x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0], [[0, v], [u(d), v], [u(d), 0], [0, 0]]);
    quad(k, [x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], [[0, 0], [1, 0], [1, 1], [0, 1]]);
  };
  let minx = 1e9, maxx = -1e9, minz = 1e9, maxz = -1e9; poly.forEach(([x, z]) => { minx = Math.min(minx, x); maxx = Math.max(maxx, x); minz = Math.min(minz, z); maxz = Math.max(maxz, z); });
  const W = maxx - minx, D = maxz - minz;
  const nCore = W > 40 ? Math.round(W / 30) : 1;
  for (let i = 0; i < nCore; i++) {
    const cx = nCore === 1 ? (minx + maxx) / 2 : minx + W * (i + 0.5) / nCore;
    let cz = (minz + maxz) / 2; if (!inside(poly, cx, cz)) cz = minz + D * 0.4;
    box("core", cx, cz, Math.min(9, W * 0.3), Math.min(7, D * 0.4), roofY, roofY + 5.5);
    if (S.crown) { // 꼭대기 장식 틀(옥탑을 감싸는 문틀 모양)
      const cw = Math.min(14, W * 0.45), y0 = roofY + 5.5, y1 = roofY + 10;
      box("crown", cx - cw / 2, cz, 1.2, 2, roofY, y1); box("crown", cx + cw / 2, cz, 1.2, 2, roofY, y1); box("crown", cx, cz, cw + 1.2, 2, y1 - 1.2, y1);
    }
  }
  const scene = doc.createScene(); const root = doc.createNode(b.file || `apt${bi}`); scene.addChild(root);
  const mesh = doc.createMesh("bldg");
  for (const [k, g] of Object.entries(groups)) {
    const acc = (arr, type) => doc.createAccessor().setArray(new Float32Array(arr)).setType(type).setBuffer(buf);
    const prim = doc.createPrimitive().setMaterial(mats[k])
      .setAttribute("POSITION", acc(g.p, "VEC3")).setAttribute("NORMAL", acc(g.n, "VEC3")).setAttribute("TEXCOORD_0", acc(g.uv, "VEC2"))
      .setIndices(doc.createAccessor().setArray(new Uint32Array(g.idx)).setType("SCALAR").setBuffer(buf));
    mesh.addPrimitive(prim);
  }
  root.setMesh(mesh);
  const file = `place_${b.fileName}.glb`;
  await io.write(`${OUT}/${file}`, doc);
  results.push({ file, size: fs.statSync(`${OUT}/${file}`).size });
}
function inside(poly, x, z) { let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [xi, zi] = poly[i], [xj, zj] = poly[j]; if ((zi > z) !== (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) c = !c; } return c; }
console.log(results.length, results.reduce((a, r) => a + r.size, 0), results.slice(0, 3));
