// 한국 필로티 빌라 12종(지붕 형태 3 × 외벽 4) → models/villas_kr.glb 한 파일.
// "한국 필로티 빌라 초경량 3D 모델러" HTML의 buildVilla()를 게임용으로 가볍게 옮긴 것:
//  - 재질 10개 → 아틀라스 텍스처 1장 + 재질 1개(인스턴싱 시 변종·청크마다 드로우콜 1번)
//  - 투명 유리 → 불투명(정렬 비용 없음), 유리문·창은 야간 발광 아틀라스로 불이 켜진다
//  - 로비 안쪽(계단·엘베 문)·주차 바퀴멈춤·우편함 생략, 주차선은 바닥 텍스처로, 난간 살은 3개로
//  - 안 보이는 면(바닥면·벽에 붙은 뒷면) 생략, 지하 기단(-6m)으로 경사지에서 뜨지 않게
// 단위: 미터(게임 raw와 같은 값을 그대로 씀), 원점 = 바닥 가운데, 정면 = +Z. 메시 이름 villa_<형태>_<외벽>.
// 사용법: python3 tex.py <작업폴더>; node build_villas.mjs <작업폴더> <models 폴더>
import { Document, NodeIO } from "@gltf-transform/core";
import fs from "fs";

const DIR = process.argv[2] || ".", OUT = process.argv[3] || "../../models";
const FLOORS = ["5f_terrace", "5f_full", "4f_gable"];
const STYLES = ["whitebrick", "graygranite", "warmbrick", "creamtwotone"];
const SKIRT = 6.0;
const T = 0.25; // 아틀라스 타일 = 1/4
const WALL_CELL = 4.0; // 외벽 타일 1장이 덮는 크기(m)

// 아틀라스 좌표(타일 c,r 안의 u,v 0..1) → glTF UV(위가 v=0)
const at = (c, r, u, v) => [(c + u) * T, (r + v) * T];
const swatch = (c, r, i) => at(c, r, 0.25 + (i % 2) * 0.5, 0.25 + Math.floor(i / 2) * 0.5);
const SOLID = {
  darkMetal: swatch(2, 1, 0), glass: swatch(2, 1, 1), lobbyMetal: swatch(2, 1, 2), roofGreen: swatch(2, 1, 3),
  parkingMark: swatch(3, 1, 0), led: swatch(3, 1, 1), concrete: swatch(3, 1, 2),
};

function buildVariant(floor, styleIdx, lod = false) {
  const P = [], N = [], UV = [], IDX = [];
  const SOL = { ...SOLID, accent: swatch(0, 2, styleIdx), pilotiStone: swatch(1, 2, styleIdx) };
  const pushQuad = (v, n, uv) => { // v: 4개 꼭짓점(밖에서 보면 반시계)
    const o = P.length / 3;
    for (let i = 0; i < 4; i++) { P.push(...v[i]); N.push(...n); UV.push(...uv[i]); }
    IDX.push(o, o + 1, o + 2, o, o + 2, o + 3);
  };
  // 면 이름: px nx py ny pz nz. opts.skip: 생략할 면, opts.face: {면: 재질} 덮어쓰기
  function box(mat, w, h, d, x, y, z, rx = 0, opts = {}) {
    const skip = new Set(opts.skip || []);
    const cr = Math.cos(rx), sr = Math.sin(rx);
    const tf = (lx, ly, lz) => [x + lx, y + ly * cr - lz * sr, z + ly * sr + lz * cr];
    const tn = (nx, ny, nz) => [nx, ny * cr - nz * sr, ny * sr + nz * cr];
    const hw = w / 2, hh = h / 2, hd = d / 2;
    // 각 면: [이름, 법선, 원점 모서리, u축(길이), v축(길이)] — u→오른쪽, v→아래(밖에서 볼 때)
    const faces = [
      ["pz", [0, 0, 1], [-hw, hh, hd], [w, 0, 0], [0, -h, 0]],
      ["nz", [0, 0, -1], [hw, hh, -hd], [-w, 0, 0], [0, -h, 0]],
      ["px", [1, 0, 0], [hw, hh, hd], [0, 0, -d], [0, -h, 0]],
      ["nx", [-1, 0, 0], [-hw, hh, -hd], [0, 0, d], [0, -h, 0]],
      ["py", [0, 1, 0], [-hw, hh, -hd], [w, 0, 0], [0, 0, d]],
      ["ny", [0, -1, 0], [-hw, -hh, hd], [w, 0, 0], [0, 0, -d]],
    ];
    for (const [name, n, o, U, V] of faces) {
      if (skip.has(name)) continue;
      const m = (opts.face && opts.face[name]) || mat;
      const lu = Math.hypot(...U), lv = Math.hypot(...V);
      let nu = 1, nv = 1;
      if (m === "wall") { nu = Math.max(1, Math.round(lu / WALL_CELL)); nv = Math.max(1, Math.round(lv / WALL_CELL)); }
      if (m === "facade") { nu = Math.max(1, Math.round(lu / 6.5)); nv = Math.max(1, Math.round(lv / 2.85)); }
      const nn = tn(...n);
      for (let iu = 0; iu < nu; iu++) for (let iv = 0; iv < nv; iv++) {
        const corner = (a, b) => tf(o[0] + U[0] * a + V[0] * b, o[1] + U[1] * a + V[1] * b, o[2] + U[2] * a + V[2] * b);
        const a0 = iu / nu, a1 = (iu + 1) / nu, b0 = iv / nv, b1 = (iv + 1) / nv;
        // 순서: 왼아래, 오른아래, 오른위, 왼위 (밖에서 반시계)
        const v = [corner(a0, b1), corner(a1, b1), corner(a1, b0), corner(a0, b0)];
        let uv;
        if (m === "wall") {
          const e = 0.004; // 이웃 타일 번짐 방지
          uv = [at(styleIdx, 0, e, 1 - e), at(styleIdx, 0, 1 - e, 1 - e), at(styleIdx, 0, 1 - e, e), at(styleIdx, 0, e, e)];
        } else if (m === "facade") {
          const e = 0.006;
          uv = [at(styleIdx, 3, e, 1 - e), at(styleIdx, 3, 1 - e, 1 - e), at(styleIdx, 3, 1 - e, e), at(styleIdx, 3, e, e)];
        } else if (m === "window" || m === "ac" || m === "parkingFloor") {
          const [c, r] = m === "window" ? [0, 1] : m === "ac" ? [1, 1] : [2, 2];
          const e = 0.01;
          uv = [at(c, r, e, 1 - e), at(c, r, 1 - e, 1 - e), at(c, r, 1 - e, e), at(c, r, e, e)];
        } else {
          const s = SOL[m]; if (!s) throw new Error("재질 없음 " + m);
          uv = [s, s, s, s];
        }
        pushQuad(v, nn, uv);
      }
    }
  }
  const frontFace = (isZ, dir) => (isZ ? (dir > 0 ? "pz" : "nz") : (dir > 0 ? "px" : "nx"));
  const backFace = (isZ, dir) => frontFace(isZ, -dir);

  const W = 13.0, D = 9.5, pilotiH = 3.1, flH = 2.85;
  if (lod) {
    // ── 먼 거리 간이 모델: 기단 + 어두운 필로티 + 창을 그려 넣은 몸통 + 지붕 (약 100 삼각형) ──
    const fu = floor === "5f_full" ? 4 : 3, uh = fu * flH, top = pilotiH + uh;
    box("pilotiStone", W + 0.16, SKIRT, D + 0.16, 0, -SKIRT / 2, 0, 0, { skip: ["py", "ny"] });
    box("darkMetal", W - 0.9, pilotiH, D - 0.9, 0, pilotiH / 2, 0, 0, { skip: ["py", "ny"] });
    for (const [cx, cz] of [[-6.15, 4.4], [6.15, 4.4], [-1.3, 4.4]]) box("pilotiStone", 0.55, pilotiH, 0.55, cx, pilotiH / 2, cz, 0, { skip: ["py", "ny", "nz"] });
    box("facade", W, uh, D, 0, pilotiH + uh / 2, 0, 0, { face: { py: "roofGreen", ny: "pilotiStone" } });
    box("accent", 1.45, uh + 0.1, 0.18, -2.9, pilotiH + uh / 2, D / 2 + 0.04, 0, { skip: ["nz", "ny", "py"] });
    if (floor === "5f_terrace") {
      box("facade", W - 1.2, 2.75, D - 2.0, -0.4, top + 1.375, -0.9, 0, { skip: ["ny", "py"] });
      box("accent", W - 0.6, 0.28, D - 1.4, -0.4, top + 2.75 + 0.14, -0.9, 0.12, { skip: ["ny"] });
    } else if (floor === "4f_gable") {
      box("accent", W + 0.3, 0.26, D * 0.56, 0, top + 0.72, D * 0.24, 0.18, { skip: ["ny"] });
      box("accent", W + 0.3, 0.26, D * 0.56, 0, top + 0.72, -D * 0.24, -0.18, { skip: ["ny"] });
    } else {
      box("wall", W, 0.95, D, 0, top + 0.47, 0, 0, { skip: ["ny", "py"] });
      box("accent", 7.4, 0.38, 0.42, 0, top + 2.35, D / 2 - 0.5, 0, { skip: ["ny"] });
    }
    box("wall", 3.4, 2.2, 3.6, -4.1, top + (floor === "5f_terrace" ? 2.9 : 0.1) + 1.1, -2.2, 0, { skip: ["ny"], face: { py: "concrete" } });
    return { P, N, UV, IDX };
  }
  // ── 지하 기단(경사지 부유 방지) ──
  box("pilotiStone", W + 0.16, SKIRT, D + 0.16, 0, -SKIRT / 2, 0, 0, { skip: ["py", "ny"] });
  // ── A. 1층 필로티 주차장 + 공용 출입 코어 ──
  box("pilotiStone", W, 0.14, D, 0, 0.07, 0, 0, { skip: ["ny"], face: { py: "parkingFloor" } });
  box("pilotiStone", W + 0.16, 0.32, D + 0.16, 0, pilotiH - 0.16, 0, 0, { skip: ["py"] });
  for (const [cx, cz] of [[-6.15, 4.4], [-1.3, 4.4], [6.15, 4.4], [-6.15, -4.4], [-1.3, -4.4], [6.15, -4.4]]) {
    box("pilotiStone", 0.55, pilotiH, 0.55, cx, pilotiH / 2, cz, 0, { skip: ["py", "ny"] });
    box("parkingMark", 0.59, 0.75, 0.59, cx, 0.65, cz, 0, { skip: ["ny"] });
  }
  for (const [lx, lz] of [[-3.6, 2.2], [2.4, 2.2], [2.4, -1.8], [-0.4, -1.8]]) {
    box("led", 1.1, 0.06, 0.32, lx, pilotiH - 0.34, lz, 0, { skip: ["py"] });
  }
  box("pilotiStone", 0.25, pilotiH, 5.8, -6.32, pilotiH / 2, -1.7, 0, { skip: ["py", "ny"] });
  box("pilotiStone", 0.25, pilotiH, 5.8, -2.05, pilotiH / 2, -1.7, 0, { skip: ["py", "ny"] });
  box("pilotiStone", 4.5, pilotiH, 0.25, -4.18, pilotiH / 2, -4.55, 0, { skip: ["py", "ny"] });
  box("darkMetal", 3.9, 2.55, 0.06, -4.18, 1.42, 1.18, 0, { skip: ["py", "ny", "px", "nx"], face: { pz: "window" } }); // 유리 자동문(로비 불빛)
  box("darkMetal", 4.1, 0.12, 0.14, -4.18, 2.74, 1.18, 0, { skip: ["py"] });
  box("lobbyMetal", 0.72, 0.85, 0.18, -5.6, 1.35, 1.26, 0, { skip: ["nz"] }); // 우편함
  box("pilotiStone", 4.0, pilotiH - 0.2, 0.2, -4.18, (pilotiH - 0.2) / 2, 1.08 - 0.12, 0, { skip: ["pz", "py", "ny", "px", "nx"] }); // 문 뒤 가림막(코어 안 보이게)

  // ── B. 2층~ 주거층 ──
  const fullUpper = floor === "5f_full" ? 4 : 3;
  const upperH = fullUpper * flH;
  box("wall", W, upperH, D, 0, pilotiH + upperH / 2, 0, 0, { skip: ["ny"], face: { py: "roofGreen" } });

  const addWindow = (wx, wy, wz, ww, wh, rotY, withRail, withAC) => {
    const isZ = Math.abs(Math.cos(rotY)) > 0.5;
    const dir = isZ ? Math.sign(Math.cos(rotY)) : Math.sign(Math.sin(rotY));
    const fr = frontFace(isZ, dir), bk = backFace(isZ, dir);
    // 창틀+조명 유리를 상자 하나로(앞면 = 창 텍스처, 테두리는 텍스처의 진철 띠)
    if (isZ) box("darkMetal", ww + 0.16, wh + 0.16, 0.2, wx, wy, wz + dir * 0.06, 0, { skip: [bk, "ny"], face: { [fr]: "window" } });
    else box("darkMetal", 0.2, wh + 0.16, ww + 0.16, wx + dir * 0.06, wy, wz, 0, { skip: [bk, "ny"], face: { [fr]: "window" } });
    if (withRail) {
      const ry = wy - wh * 0.22;
      const off = dir * 0.3;
      const bar = (y, t) => (isZ ? box("darkMetal", ww + 0.18, t, t, wx, y, wz + off, 0, { skip: ["px", "nx"] })
        : box("darkMetal", t, t, ww + 0.18, wx + off, y, wz, 0, { skip: ["pz", "nz"] }));
      bar(ry + 0.42, 0.05); bar(ry - 0.15, 0.04);
      for (const k of [-0.5, 0, 0.5]) {
        if (isZ) box("darkMetal", 0.035, 0.58, 0.035, wx + k * ww, ry + 0.14, wz + off, 0, { skip: ["py", "ny"] });
        else box("darkMetal", 0.035, 0.58, 0.035, wx + off, ry + 0.14, wz + k * ww, 0, { skip: ["py", "ny"] });
      }
    }
    if (withAC) {
      if (isZ) box("lobbyMetal", 0.76, 0.58, 0.34, wx + ww * 0.32, wy - wh * 0.32, wz + dir * 0.3, 0, { skip: [bk], face: { [fr]: "ac" } });
      else box("lobbyMetal", 0.34, 0.58, 0.76, wx + dir * 0.3, wy - wh * 0.32, wz + ww * 0.25, 0, { skip: [bk], face: { [fr]: "ac" } });
    }
  };

  // 정면 왼쪽 세로 계단실 유리띠 + 진한 징크 포인트 패널
  box("accent", 1.45, upperH + 0.1, 0.18, -2.9, pilotiH + upperH / 2, D / 2 + 0.04, 0, { skip: ["nz", "ny"] });
  box("darkMetal", 0.92, upperH - 0.2, 0.2, -4.15, pilotiH + upperH / 2, D / 2 + 0.05, 0, { skip: ["nz", "ny"], face: { pz: "glass" } });

  for (let f = 0; f < fullUpper; f++) {
    const fy = pilotiH + f * flH + 1.48;
    addWindow(2.4, fy, D / 2, 3.4, 1.65, 0, true, f % 2 === 0);
    addWindow(-2.9, fy - 0.1, D / 2 + 0.13, 0.65, 0.85, 0, false, false);
    addWindow(-5.5, fy, D / 2, 1.35, 1.45, 0, true, false);
    addWindow(-3.8, fy, -D / 2, 2.2, 1.45, Math.PI, true, false);
    addWindow(0.4, fy, -D / 2, 2.0, 1.45, Math.PI, true, f === 1);
    addWindow(4.1, fy, -D / 2, 2.2, 1.45, Math.PI, true, false);
    addWindow(W / 2, fy, 1.8, 1.8, 1.45, Math.PI / 2, true, f === 0);
    addWindow(W / 2, fy, -2.2, 1.3, 1.25, Math.PI / 2, false, false);
    addWindow(-W / 2, fy, 2.0, 1.5, 1.45, -Math.PI / 2, true, false);
    addWindow(-W / 2, fy, -2.2, 1.6, 1.45, -Math.PI / 2, true, f === 1);
  }

  // ── C. 꼭대기층·지붕 ──
  const topY = pilotiH + upperH;
  if (floor === "5f_terrace" || floor === "4f_gable") {
    const is5 = floor === "5f_terrace";
    if (is5) {
      const tH = 2.75;
      box("wall", W - 1.2, tH, D - 2.0, -0.4, topY + tH / 2, -0.9, 0, { skip: ["ny", "py"] });
      addWindow(2.0, topY + 1.35, D / 2 - 1.9, 3.0, 1.55, 0, true, false);
      addWindow(-3.6, topY + 1.35, D / 2 - 1.9, 1.8, 1.45, 0, true, false);
      addWindow(5.2, topY + 1.35, -0.9, 1.4, 1.25, Math.PI / 2, false, false); // 측면 작은 창(빈 벽 방지)
      box("darkMetal", W - 0.4, 0.06, 0.06, 0, topY + 1.05, D / 2 - 0.12, 0, { skip: ["px", "nx"] });
      for (let rx = -W / 2 + 0.4; rx <= W / 2 - 0.4 + 1e-6; rx += 1.6) {
        box("darkMetal", 0.04, 1.0, 0.04, rx, topY + 0.55, D / 2 - 0.12, 0, { skip: ["py", "ny"] });
      }
      box("accent", W - 0.6, 0.28, D - 1.4, -0.4, topY + tH + 0.14, -0.9, 0.12);
    } else {
      box("accent", W + 0.3, 0.26, D * 0.56, 0, topY + 0.72, D * 0.24, 0.18);
      box("accent", W + 0.3, 0.26, D * 0.56, 0, topY + 0.72, -D * 0.24, -0.18);
      // 박공 아래 삼각 벽(양 옆) — 지붕 밑이 비어 보이지 않게
      for (const sx of [-1, 1]) {
        const x = sx * (W / 2 - 0.05), y0 = topY, y1 = topY + 1.35, zA = -D / 2, zB = D / 2;
        const n = [sx, 0, 0];
        const tri = sx > 0 ? [[x, y0, zB], [x, y0, zA], [x, y1, 0], [x, y1, 0]] : [[x, y0, zA], [x, y0, zB], [x, y1, 0], [x, y1, 0]];
        const s = swatch(0, 2, styleIdx);
        const o = P.length / 3;
        for (let i = 0; i < 3; i++) { P.push(...tri[i]); N.push(...n); UV.push(...s); }
        IDX.push(o, o + 1, o + 2);
      }
    }
    const phY = is5 ? topY + 2.8 : topY + 0.1;
    box("wall", 3.4, 2.2, 3.6, -4.1, phY + 1.1, -2.2, 0, { skip: ["ny"], face: { py: "concrete" } });
    box("darkMetal", 0.9, 1.8, 0.08, -2.38, phY + 0.9, -2.2, 0, { skip: ["nx", "ny"] });
  } else {
    box("wall", W, 0.95, 0.28, 0, topY + 0.47, D / 2 - 0.14, 0, { skip: ["ny", "px", "nx"], face: { py: "concrete" } });
    box("wall", W, 0.95, 0.28, 0, topY + 0.47, -D / 2 + 0.14, 0, { skip: ["ny", "px", "nx"], face: { py: "concrete" } });
    box("wall", 0.28, 0.95, D - 0.56, -W / 2 + 0.14, topY + 0.47, 0, 0, { skip: ["ny", "pz", "nz"], face: { py: "concrete" } });
    box("wall", 0.28, 0.95, D - 0.56, W / 2 - 0.14, topY + 0.47, 0, 0, { skip: ["ny", "pz", "nz"], face: { py: "concrete" } });
    box("accent", 7.4, 0.38, 0.42, 0, topY + 2.35, D / 2 - 0.5);
    for (const px of [-3.4, 0, 3.4]) box("accent", 0.45, 1.55, 0.42, px, topY + 1.5, D / 2 - 0.5, 0, { skip: ["ny"] });
    box("wall", 3.6, 2.5, 3.8, -4.0, topY + 1.25, -2.0, 0, { skip: ["ny"], face: { py: "concrete" } });
    box("darkMetal", 0.95, 1.9, 0.08, -2.18, topY + 0.95, -2.0, 0, { skip: ["nx", "ny"] });
  }
  return { P, N, UV, IDX };
}

const doc = new Document();
const buf = doc.createBuffer();
const img = (f, mime) => doc.createTexture(f).setImage(fs.readFileSync(`${DIR}/${f}`)).setMimeType(mime);
const mat = doc.createMaterial("villa_kr")
  .setBaseColorTexture(img("villa_atlas.jpg", "image/jpeg"))
  .setEmissiveTexture(img("villa_emissive.jpg", "image/jpeg"))
  .setEmissiveFactor([0, 0, 0]) // 게임이 시간대에 맞춰 켠다
  .setRoughnessFactor(0.82).setMetallicFactor(0.04);
const scene = doc.createScene("villas");
const stats = [];
// 외벽 4종은 모양이 같고 UV만 다르다 → 위치·법선·인덱스 접근자는 형태마다 하나를 4종이 같이 쓴다(파일·GPU 메모리 절약)
FLOORS.forEach((floor, fi) => {
  let shared = null;
  STYLES.forEach((style, si) => {
    const g = buildVariant(floor, si);
    const vc = g.P.length / 3;
    if (!shared) {
      shared = {
        pos: doc.createAccessor().setType("VEC3").setArray(new Float32Array(g.P)).setBuffer(buf),
        nor: doc.createAccessor().setType("VEC3").setArray(new Float32Array(g.N)).setBuffer(buf),
        idx: doc.createAccessor().setType("SCALAR").setArray(vc > 65535 ? new Uint32Array(g.IDX) : new Uint16Array(g.IDX)).setBuffer(buf),
        vc,
      };
    } else if (shared.vc !== vc) throw new Error("외벽별 꼭짓점 수가 다름");
    const prim = doc.createPrimitive().setMaterial(mat)
      .setAttribute("POSITION", shared.pos).setAttribute("NORMAL", shared.nor)
      .setAttribute("TEXCOORD_0", doc.createAccessor().setType("VEC2").setArray(new Float32Array(g.UV)).setBuffer(buf))
      .setIndices(shared.idx);
    const name = `villa_${fi}_${si}`;
    const mesh = doc.createMesh(name).addPrimitive(prim);
    // 미리보기용으로 나란히 늘어놓되, 게임은 노드 위치를 무시하고 지오메트리만 쓴다
    scene.addChild(doc.createNode(name).setMesh(mesh).setTranslation([si * 18 - 27, 0, fi * 16 - 16]).setExtras({ floor, style }));
    stats.push(`${name} ${floor}/${style}: ${g.IDX.length / 3} tris, ${vc} verts`);
  });
  // 먼 거리용 간이 모델(같은 재질) — 게임이 가까운 빌라만 정밀 모델로 바꿔 그린다
  let lshared = null;
  STYLES.forEach((style, si) => {
    const g = buildVariant(floor, si, true);
    const vc = g.P.length / 3;
    if (!lshared) lshared = {
      pos: doc.createAccessor().setType("VEC3").setArray(new Float32Array(g.P)).setBuffer(buf),
      nor: doc.createAccessor().setType("VEC3").setArray(new Float32Array(g.N)).setBuffer(buf),
      idx: doc.createAccessor().setType("SCALAR").setArray(new Uint16Array(g.IDX)).setBuffer(buf),
    };
    const prim = doc.createPrimitive().setMaterial(mat)
      .setAttribute("POSITION", lshared.pos).setAttribute("NORMAL", lshared.nor)
      .setAttribute("TEXCOORD_0", doc.createAccessor().setType("VEC2").setArray(new Float32Array(g.UV)).setBuffer(buf))
      .setIndices(lshared.idx);
    const name = `villa_lod_${fi}_${si}`;
    scene.addChild(doc.createNode(name).setMesh(doc.createMesh(name).addPrimitive(prim)).setTranslation([si * 18 - 27, 0, fi * 16 + 34]).setExtras({ floor, style, lod: true }));
    stats.push(`${name}: ${g.IDX.length / 3} tris`);
  });
});
fs.mkdirSync(OUT, { recursive: true });
await new NodeIO().write(`${OUT}/villas_kr.glb`, doc);
console.log(stats.join("\n"));
console.log("size", fs.statSync(`${OUT}/villas_kr.glb`).size);
