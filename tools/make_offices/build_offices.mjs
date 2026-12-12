// 범용 사무 건물 20종(office_types.js) → models/offices_kr.glb 한 파일.
// "한국형 오피스 빌딩 3D 생성기 & GLB 추출기" HTML의 buildBuilding()·외장 캔버스 텍스처를 게임용으로 옮긴 것:
//  - 건물마다 재질 7~9개·텍스처 여러 장 → 아틀라스 1장(2048×1024) + 야간 발광 아틀라스 1장(1024×512) + 재질 1개
//    (게임은 칸마다 사무 건물을 한 메시로 합쳐 그리기 호출 1번)
//  - 건물 이름 간판은 넣지 않는다(범용). 1층 근생 간판 띠는 CAFE·BANK 같은 업종 이름만
//  - 저폴리(Low-Poly) 모드 기준, 지하 기단은 -6m까지(경사지에서 뜨지 않게), 반복 무늬 대신 외벽 타일을 층·2베이마다
//    잘라 붙이고 타일마다 위·아래 층 그림·좌우 뒤집기를 섞어 밤 창불이 줄지어 반복되지 않게 한다
// 단위: 미터, 원점 = 바닥 가운데, 정면 = +Z. 메시 이름 office_<번호>(office_types.js 순서).
// 사용법: npm i @gltf-transform/core (작업 폴더) → cp build_offices.mjs <작업폴더>/ →
//         node <작업폴더>/build_offices.mjs <작업폴더> <저장소>   (Playwright 크로미움으로 아틀라스를 그린다)
import { Document, NodeIO } from "@gltf-transform/core";
import { createRequire } from "module";
import { pathToFileURL } from "url";
import fs from "fs";

const DIR = process.argv[2] || ".", REPO = process.argv[3] || "../..";
const { OFFICE_TYPES, OFFICE_H_1F: H_1F, OFFICE_H_TYP: H_TYP, OFFICE_H_PARA: H_PARA } = await import(pathToFileURL(`${REPO}/office_types.js`).href);
const SKIRT = 6.0;
const THEMES = {
  cool: { wall: "#CFD6DE", base: "#7B8794", frame: "#2E3A46", glass: ["#2F5D78", "#5B93B3", "#1C3A4D"], accent: "#3B82F6", brick: "#A8B2BD" },
  warm: { wall: "#D9D0C3", base: "#8B8175", frame: "#3C3732", glass: ["#395961", "#698D94", "#23393F"], accent: "#B89B72", brick: "#C4A68B" },
  teal: { wall: "#37414B", base: "#242C33", frame: "#1E252B", glass: ["#25585B", "#4B8E8D", "#153438"], accent: "#14B8A6", brick: "#4B555E" },
  white: { wall: "#E4E7EB", base: "#9AA3AD", frame: "#3B424A", glass: ["#3B5E70", "#6E99AD", "#223945"], accent: "#64748B", brick: "#D4D8DC" },
  brick: { wall: "#A65D49", base: "#4A3F3B", frame: "#26292E", glass: ["#324F59", "#5E8591", "#1D3038"], accent: "#D97757", brick: "#9E5340" },
};
const THEME_KEYS = Object.keys(THEMES);
// 외벽 타일 종류(스타일 × 테마) — "mixed"는 화강석 외벽을 같이 쓴다
const facadeKey = (t) => `${t.style === "mixed" ? "granite" : t.style}_${t.theme}`;
const FACADES = [...new Set(OFFICE_TYPES.map(facadeKey))];
if (FACADES.length > 16) throw new Error("외벽 타일이 16종을 넘음");

// ── 아틀라스(2048×1024, 256px 칸 8×4) ──
// 행0~1: 외벽 16칸(칸 = 2베이 × 2층: 위 절반 A층, 아래 절반 B층)
// 행2: 1층·기단 석재(테마 5) · 1층 로비 유리 · 근생 간판 띠 4줄 · 헬리포트
// 행3: 단색 4×4(프레임 5 · 포인트 5 · 옥상 회색 · 녹지 · 루버 진회색 · 창틀 먹색 · 밝은 콘크리트 · 진한 유리) · 옥상 바닥 · 옥탑 루버 패널
const AW = 2048, AH = 1024, T = 256;
const SW = { frame: (th) => THEME_KEYS.indexOf(th), accent: (th) => 5 + THEME_KEYS.indexOf(th), roof: 10, green: 11, louver: 12, winFrame: 13, concrete: 14, darkGlass: 15 };

async function drawAtlases() {
  const require = createRequire(import.meta.url);
  const { chromium } = require("playwright");
  const browser = await chromium.launch();
  const page = await browser.newPage();
  const out = await page.evaluate(({ FACADES, THEMES, THEME_KEYS, AW, AH, T }) => {
    function rng(seed) {
      let a = seed >>> 0;
      return () => {
        a |= 0; a = (a + 0x6D2B79F5) | 0;
        let t = Math.imul(a ^ (a >>> 15), 1 | a);
        t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
        return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
      };
    }
    const mk = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
    // ── 생성기 HTML의 drawGlass / drawFacade(주간·야간 발광 패스) 그대로 ──
    const drawGlass = (g, th, x, y, w, h, r, em, litProb) => {
      const isLit = r() < litProb;
      if (em) {
        if (isLit) {
          const warm = r() > 0.35;
          g.fillStyle = warm ? "#FFE6A8" : "#CFE9FF";
          g.fillRect(x + 2, y + 2, w - 4, h - 4);
          g.fillStyle = "rgba(0,0,0,0.22)";
          g.fillRect(x + 2, y + h * 0.55, w - 4, h * 0.42);
        }
        return;
      }
      const gr = g.createLinearGradient(0, y, 0, y + h);
      gr.addColorStop(0, th.glass[0]); gr.addColorStop(0.5, th.glass[1]); gr.addColorStop(1, th.glass[2]);
      g.fillStyle = gr; g.fillRect(x, y, w, h);
      if (r() < 0.45) { g.fillStyle = "rgba(235,240,245,0.25)"; g.fillRect(x, y, w, h * (0.2 + r() * 0.3)); }
      g.fillStyle = "rgba(225,245,255,0.20)";
      g.beginPath();
      g.moveTo(x + w * 0.08, y); g.lineTo(x + w * 0.42, y); g.lineTo(x + w * 0.14, y + h); g.lineTo(x, y + h);
      g.closePath(); g.fill();
    };
    const drawFacade = (g, style, th, w, h, em, seed) => {
      const r = rng(seed);
      const lit = em ? 0.46 : 0;
      if (em) { g.fillStyle = "#000"; g.fillRect(0, 0, w, h); } else { g.fillStyle = style === "brick" ? th.brick : th.wall; g.fillRect(0, 0, w, h); }
      if (style === "curtain" || style === "louver") {
        if (!em) {
          g.fillStyle = th.frame; g.fillRect(0, 0, w, h);
          g.fillStyle = style === "louver" ? "#222A32" : th.base; g.fillRect(0, 0, w, h * 0.24);
          g.fillStyle = "rgba(255,255,255,0.08)"; g.fillRect(0, h * 0.22, w, 4);
        }
        const cols = 4, pad = 8, pw = (w - pad * (cols + 1)) / cols;
        for (let i = 0; i < cols; i++) drawGlass(g, th, pad + i * (pw + pad), h * 0.26, pw, h * 0.70, r, em, lit);
      } else if (style === "granite") {
        if (!em) {
          g.fillStyle = th.wall; g.fillRect(0, 0, w, h);
          g.strokeStyle = "rgba(60,58,54,0.22)"; g.lineWidth = 2;
          for (let y = 0; y < h; y += 64) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
          for (let x = 0; x < w; x += 64) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
          g.fillStyle = "rgba(0,0,0,0.09)"; g.fillRect(0, 0, w, h * 0.12);
        }
        const mx = 28, ww = (w - mx * 3) / 2;
        for (let i = 0; i < 2; i++) {
          const px = mx + i * (ww + mx);
          if (!em) { g.fillStyle = th.frame; g.fillRect(px - 6, h * 0.24 - 6, ww + 12, h * 0.56 + 12); }
          drawGlass(g, th, px, h * 0.24, ww / 2 - 3, h * 0.56, r, em, lit);
          drawGlass(g, th, px + ww / 2 + 3, h * 0.24, ww / 2 - 3, h * 0.56, r, em, lit);
        }
      } else if (style === "ribbon") {
        if (!em) {
          g.fillStyle = th.wall; g.fillRect(0, 0, w, h);
          g.strokeStyle = "rgba(60,70,80,0.24)"; g.lineWidth = 2;
          for (let x = 0; x < w; x += 128) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
          g.fillStyle = th.frame; g.fillRect(0, h * 0.28, w, h * 0.52);
        }
        const pw = w / 4;
        for (let i = 0; i < 4; i++) drawGlass(g, th, i * pw + 4, h * 0.30, pw - 8, h * 0.48, r, em, lit);
      } else if (style === "brick") {
        if (!em) {
          g.fillStyle = th.brick; g.fillRect(0, 0, w, h);
          const bh = 16, bw = 64;
          for (let row = 0; row < h / bh; row++) {
            const off = (row % 2) * (bw / 2);
            for (let col = -1; col < w / bw + 1; col++) {
              const shade = (r() - 0.5) * 24;
              g.fillStyle = shade > 0 ? `rgba(255,240,230,${shade / 240})` : `rgba(30,15,10,${-shade / 240})`;
              g.fillRect(col * bw + off + 1, row * bh + 1, bw - 2, bh - 2);
            }
          }
          g.strokeStyle = "rgba(55,40,35,0.35)"; g.lineWidth = 1.5;
          for (let y = 0; y < h; y += bh) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
        }
        const mx = 32, ww = (w - mx * 3) / 2;
        for (let i = 0; i < 2; i++) {
          const px = mx + i * (ww + mx);
          if (!em) { g.fillStyle = "#24292E"; g.fillRect(px - 8, h * 0.20 - 8, ww + 16, h * 0.62 + 16); }
          drawGlass(g, th, px, h * 0.20, ww, h * 0.62, r, em, lit);
          if (!em) { g.fillStyle = "#24292E"; g.fillRect(px + ww / 2 - 3, h * 0.20, 6, h * 0.62); g.fillRect(px, h * 0.50, ww, 5); }
        }
      }
    };
    const A = mk(AW, AH), E = mk(AW / 2, AH / 2);
    const ga = A.getContext("2d"), ge = E.getContext("2d");
    ga.fillStyle = "#888"; ga.fillRect(0, 0, AW, AH);
    ge.fillStyle = "#000"; ge.fillRect(0, 0, AW / 2, AH / 2);
    const tmp = mk(512, 512), gt = tmp.getContext("2d");
    // 칸(c, r) 안 영역(px 단위)에 512×512 그림을 줄여 붙인다(발광은 절반 크기)
    const blit = (em, c, r, y0, h) => {
      if (em) ge.drawImage(tmp, c * T / 2, (r * T + y0) / 2, T / 2, h / 2);
      else ga.drawImage(tmp, c * T, r * T + y0, T, h);
    };
    FACADES.forEach((key, i) => {
      const [style, theme] = key.split("_");
      const th = THEMES[theme], c = i % 8, r = Math.floor(i / 8);
      for (let half = 0; half < 2; half++) {
        for (const em of [false, true]) {
          gt.clearRect(0, 0, 512, 512);
          drawFacade(gt, style, th, 512, 512, em, 911 * (i + 1) + half * 7919 + (em ? 104729 : 0));
          blit(em, c, r, half * 128, 128);
        }
      }
    });
    // 행2: 1층·기단 석재(테마별)
    THEME_KEYS.forEach((k, i) => {
      const th = THEMES[k];
      ga.fillStyle = th.base; ga.fillRect(i * T, 2 * T, T, T);
      ga.strokeStyle = "rgba(0,0,0,0.22)"; ga.lineWidth = 2;
      for (let y = 0; y <= T; y += 64) { ga.beginPath(); ga.moveTo(i * T, 2 * T + y); ga.lineTo(i * T + T, 2 * T + y); ga.stroke(); }
      for (let x = 0; x <= T; x += 64) { ga.beginPath(); ga.moveTo(i * T + x, 2 * T); ga.lineTo(i * T + x, 3 * T); ga.stroke(); }
    });
    // 1층 로비·상가 유리(유리 3장 + 진한 프레임), 발광은 은은한 실내등
    {
      const ox = 5 * T, oy = 2 * T;
      ga.fillStyle = "#2F3740"; ga.fillRect(ox, oy, T, T);
      const pad = 6, pw = (T - pad * 4) / 3;
      for (let i = 0; i < 3; i++) {
        const px = ox + pad + i * (pw + pad);
        const gr = ga.createLinearGradient(0, oy + 8, 0, oy + T - 8);
        gr.addColorStop(0, "#2B4858"); gr.addColorStop(0.5, "#598499"); gr.addColorStop(1, "#1B2D38");
        ga.fillStyle = gr; ga.fillRect(px, oy + 8, pw, T - 16);
        ga.fillStyle = "rgba(225,245,255,0.16)"; ga.fillRect(px + pw * 0.1, oy + 8, pw * 0.25, T - 16);
        ge.fillStyle = "#8a7a58"; ge.fillRect((px + 2) / 2, (oy + 10) / 2, (pw - 4) / 2, (T - 20) / 2);
      }
    }
    // 근생 간판 띠 4줄(칸 6) — 업종 이름만, 건물 이름 없음
    {
      const ox = 6 * T, oy = 2 * T;
      const sets = [
        [["CAFE", "#D97706"], ["BANK", "#2563EB"], ["CLINIC", "#059669"], ["OFFICE", "#475569"]],
        [["PHARMACY", "#16A34A"], ["BAKERY", "#B45309"], ["DENTAL", "#0EA5E9"], ["MART", "#DC2626"]],
        [["BURGER", "#EA580C"], ["OPTICAL", "#7C3AED"], ["ACADEMY", "#0F766E"], ["CAFE", "#92400E"]],
        [["REALTY", "#1D4ED8"], ["NOODLE", "#B91C1C"], ["FITNESS", "#334155"], ["BOOKS", "#A16207"]],
      ];
      sets.forEach((items, row) => {
        const y = oy + row * 64;
        ga.fillStyle = "#1E293B"; ga.fillRect(ox, y, T, 64);
        ge.fillStyle = "#000"; ge.fillRect(ox / 2, y / 2, T / 2, 32);
        const iw = T / items.length;
        items.forEach(([t, c], k) => {
          ga.fillStyle = c; ga.fillRect(ox + k * iw + 3, y + 8, iw - 6, 48);
          ga.font = "800 15px sans-serif"; ga.textAlign = "center"; ga.textBaseline = "middle"; ga.fillStyle = "#fff";
          const mw = ga.measureText(t).width;
          if (mw > iw - 10) ga.font = `800 ${Math.floor(15 * (iw - 10) / mw)}px sans-serif`;
          ga.fillText(t, ox + k * iw + iw / 2, y + 33);
          ge.fillStyle = c; ge.fillRect((ox + k * iw + 3) / 2, (y + 8) / 2, (iw - 6) / 2, 24);
        });
      });
    }
    // 헬리포트(칸 7)
    {
      const ox = 7 * T, oy = 2 * T;
      ga.fillStyle = "#475569"; ga.fillRect(ox, oy, T, T);
      ga.strokeStyle = "#FACC15"; ga.lineWidth = 14;
      ga.beginPath(); ga.arc(ox + T / 2, oy + T / 2, T * 0.40, 0, Math.PI * 2); ga.stroke();
      ga.font = "900 130px sans-serif"; ga.textAlign = "center"; ga.textBaseline = "middle"; ga.fillStyle = "#FACC15";
      ga.fillText("H", ox + T / 2, oy + T / 2 + 4);
    }
    // 행3: 단색 4×4
    {
      const cols = [...THEME_KEYS.map((k) => THEMES[k].frame), ...THEME_KEYS.map((k) => THEMES[k].accent), "#8C949C", "#3B7A47", "#222A32", "#24292E", "#B8BCC0", "#1C2B36"];
      cols.forEach((col, i) => { ga.fillStyle = col; ga.fillRect((i % 4) * 64, 3 * T + Math.floor(i / 4) * 64, 64, 64); });
    }
    // 옥상 바닥(칸 1): 회색 방수 콘크리트 + 줄눈
    {
      const ox = T, oy = 3 * T;
      ga.fillStyle = "#8C949C"; ga.fillRect(ox, oy, T, T);
      const r = rng(4242);
      for (let i = 0; i < 260; i++) { ga.fillStyle = `rgba(40,44,50,${r() * 0.12})`; ga.fillRect(ox + r() * T, oy + r() * T, 3, 3); }
      ga.strokeStyle = "rgba(50,55,60,0.25)"; ga.lineWidth = 2;
      for (let y = 0; y <= T; y += 64) { ga.beginPath(); ga.moveTo(ox, oy + y); ga.lineTo(ox + T, oy + y); ga.stroke(); }
      for (let x = 0; x <= T; x += 64) { ga.beginPath(); ga.moveTo(ox + x, oy); ga.lineTo(ox + x, oy + T); ga.stroke(); }
    }
    // 옥탑 기계실 루버 패널(칸 2)
    {
      const ox = 2 * T, oy = 3 * T;
      ga.fillStyle = "#9AA1A8"; ga.fillRect(ox, oy, T, T);
      ga.fillStyle = "#6B737B";
      for (let y = 12; y < T - 8; y += 14) ga.fillRect(ox + 14, oy + y, T - 28, 6);
      ga.strokeStyle = "#5A6168"; ga.lineWidth = 6; ga.strokeRect(ox + 8, oy + 6, T - 16, T - 12);
    }
    return { atlas: A.toDataURL("image/jpeg", 0.86), emissive: E.toDataURL("image/jpeg", 0.85) };
  }, { FACADES, THEMES, THEME_KEYS, AW, AH, T });
  await browser.close();
  const dec = (u) => Buffer.from(u.split(",")[1], "base64");
  return { atlas: dec(out.atlas), emissive: dec(out.emissive) };
}

// ── 지오메트리 ──
function hash(a, b, c) {
  let h = Math.imul(a | 0, 0x27d4eb2d) ^ Math.imul(b | 0, 0x165667b1) ^ Math.imul(c | 0, 0x9e3779b1);
  h = Math.imul(h ^ (h >>> 15), 0x85ebca6b);
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
const U = (c, uu) => (c * T + uu * T) / AW, V = (r, vv) => (r * T + vv * T) / AH;
const E = 0.6; // 칸 가장자리 번짐 방지(px)
function cellUV(c, r, u0 = 0, v0 = 0, u1 = 1, v1 = 1) {
  const e = E / T;
  return { u0: U(c, u0 + e), v0: V(r, v0 + e), u1: U(c, u1 - e), v1: V(r, v1 - e) };
}
function swatchUV(i) {
  const u = U(0, ((i % 4) + 0.5) / 4), v = V(3, (Math.floor(i / 4) + 0.5) / 4);
  return { u0: u, v0: v, u1: u, v1: v };
}

function buildOffice(t, vi) {
  const P = [], N = [], UV = [], IDX = [];
  const th = THEME_KEYS.indexOf(t.theme);
  const fac = FACADES.indexOf(facadeKey(t));
  const FAC = [fac % 8, Math.floor(fac / 8)];
  const M = {
    base: { tile: [2, th], size: 3.6 },
    roof: { tile: [1, 3], size: 6.4 },
    glass: { cell: [5, 2] },
    mech: { cell: [2, 3] },
    heli: { cell: [7, 2] },
    frame: { sw: SW.frame(t.theme) },
    accent: { sw: SW.accent(t.theme) },
    green: { sw: SW.green },
    louver: { sw: SW.louver },
    darkGlass: { sw: SW.darkGlass },
  };
  // 사각형 하나: p0 왼아래, p1 오른아래, p2 오른위, p3 왼위(밖에서 보면 반시계). uv = {u0,v0(위),u1,v1(아래)}, flip이면 좌우 뒤집기
  const quad = (p0, p1, p2, p3, uv, flip = false) => {
    const ax = p1[0] - p0[0], ay = p1[1] - p0[1], az = p1[2] - p0[2];
    const bx = p3[0] - p0[0], by = p3[1] - p0[1], bz = p3[2] - p0[2];
    let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
    const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
    const o = P.length / 3;
    const uL = flip ? uv.u1 : uv.u0, uR = flip ? uv.u0 : uv.u1;
    for (const [p, u, v] of [[p0, uL, uv.v1], [p1, uR, uv.v1], [p2, uR, uv.v0], [p3, uL, uv.v0]]) { P.push(...p); N.push(nx, ny, nz); UV.push(u, v); }
    IDX.push(o, o + 1, o + 2, o, o + 2, o + 3);
  };
  // 면(왼아래 o, 오른쪽 방향 ru(길이 lu), 위 방향 up(길이 lv))에 재질 칠하기
  const face = (o, ru, lu, up, lv, mat) => {
    const pt = (a, b) => [o[0] + ru[0] * a + up[0] * b, o[1] + ru[1] * a + up[1] * b, o[2] + ru[2] * a + up[2] * b];
    if (mat.sw != null) { quad(pt(0, 0), pt(lu, 0), pt(lu, lv), pt(0, lv), swatchUV(mat.sw)); return; }
    if (mat.cell) { quad(pt(0, 0), pt(lu, 0), pt(lu, lv), pt(0, lv), cellUV(...mat.cell)); return; }
    const nu = Math.max(1, Math.round(lu / mat.size)), nv = Math.max(1, Math.round(lv / mat.size));
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
      const a0 = (i / nu) * lu, a1 = ((i + 1) / nu) * lu, b0 = (j / nv) * lv, b1 = ((j + 1) / nv) * lv;
      quad(pt(a0, b0), pt(a1, b0), pt(a1, b1), pt(a0, b1), cellUV(...mat.tile));
    }
  };
  // 상자: 가운데 (x, y, z), 크기 (sx, sy, sz). skip: 생략할 면 이름(px nx py ny pz nz)
  const box = (mat, x, y, z, sx, sy, sz, skip = ["ny"], faceMat = {}) => {
    const hx = sx / 2, hy = sy / 2, hz = sz / 2;
    const F = {
      pz: [[x - hx, y - hy, z + hz], [1, 0, 0], sx, [0, 1, 0], sy],
      nz: [[x + hx, y - hy, z - hz], [-1, 0, 0], sx, [0, 1, 0], sy],
      px: [[x + hx, y - hy, z + hz], [0, 0, -1], sz, [0, 1, 0], sy],
      nx: [[x - hx, y - hy, z - hz], [0, 0, 1], sz, [0, 1, 0], sy],
      py: [[x - hx, y + hy, z + hz], [1, 0, 0], sx, [0, 0, -1], sz],
      ny: [[x - hx, y - hy, z - hz], [1, 0, 0], sx, [0, 0, 1], sz],
    };
    for (const k of Object.keys(F)) if (!skip.includes(k)) face(F[k][0], F[k][1], F[k][2], F[k][3], F[k][4], faceMat[k] || mat);
  };
  // 외벽: 층마다 · 2베이(약 3.8m)마다 타일, 타일마다 위/아래 층 그림과 좌우 뒤집기를 섞는다(마지막 줄은 모자란 만큼만)
  const facadeWall = (o, ru, lu, y0, y1, side) => {
    const nu = Math.max(2, Math.round(lu / 3.8)), floors = (y1 - y0) / H_TYP;
    const rows = Math.ceil(floors - 1e-6);
    for (let i = 0; i < nu; i++) for (let j = 0; j < rows; j++) {
      const frac = Math.min(1, floors - j);
      const h = hash(vi * 31 + side, i, j), half = h < 0.5 ? 0 : 0.5;
      const uv = cellUV(FAC[0], FAC[1], 0, half + 0.5 * (1 - frac), 1, half + 0.5);
      const a0 = (i / nu) * lu, a1 = ((i + 1) / nu) * lu, b0 = y0 + j * H_TYP, b1 = b0 + frac * H_TYP;
      const pt = (a, b) => [o[0] + ru[0] * a, b, o[2] + ru[2] * a];
      quad(pt(a0, b0), pt(a1, b0), pt(a1, b1), pt(a0, b1), uv, hash(vi, i * 7 + side, j * 3) < 0.5);
    }
  };
  const walls4 = (hw, hd, y0, y1) => {
    facadeWall([-hw, 0, hd], [1, 0, 0], hw * 2, y0, y1, 0);
    facadeWall([hw, 0, -hd], [-1, 0, 0], hw * 2, y0, y1, 1);
    facadeWall([hw, 0, hd], [0, 0, -1], hd * 2, y0, y1, 2);
    facadeWall([-hw, 0, -hd], [0, 0, 1], hd * 2, y0, y1, 3);
  };

  const W = t.w, D = t.d, HW = W / 2, HD = D / 2, Fl = t.floors;
  const isDoubleLobby = t.style === "louver" && t.f1 === "lobby";
  const isRetail = t.style === "mixed" || t.f1 === "retail";
  const y1Top = isDoubleLobby ? H_1F + H_TYP * 0.75 : H_1F;
  const yShaftTop = H_1F + (Fl - 1) * H_TYP;
  const hasSetback = t.style === "brick" && Fl >= 8;
  const yMainTop = H_1F + ((hasSetback ? Fl - 1 : Fl) - 1) * H_TYP;
  const B = M.base;

  // 1) 지하 기단(경사지에서 뜨지 않게 -6m까지)
  box(B, 0, -SKIRT / 2, 0, W, SKIRT, D, ["py", "ny"]);
  // 2) 1층
  if (t.f1 === "piloti") {
    box(B, 0, y1Top / 2, -D * 0.1, W * 0.42, y1Top, D * 0.48, ["ny", "py"]);
    box(B, 0, y1Top - 0.35, 0, W, 0.7, D, ["py"]);
    for (const cx of [-HW + 0.6, 0, HW - 0.6]) for (const cz of [-HD + 0.6, HD - 0.6]) box(B, cx, (y1Top - 0.7) / 2, cz, 0.85, y1Top - 0.7, 0.85, ["ny", "py"]);
    // 필로티 천장 아래 밝은 바닥 판(어두운 구멍처럼 보이지 않게)
    face([-HW, 0.02, HD], [1, 0, 0], W, [0, 0, -1], D, M.roof);
  } else {
    const g1 = M.glass;
    const nu = (L) => Math.max(2, Math.round(L / 4.2));
    const strip = (o, ru, L) => {
      const n = nu(L);
      for (let i = 0; i < n; i++) {
        const a0 = (i / n) * L, a1 = ((i + 1) / n) * L;
        const pt = (a, b) => [o[0] + ru[0] * a, b, o[2] + ru[2] * a];
        quad(pt(a0, 0), pt(a1, 0), pt(a1, y1Top), pt(a0, y1Top), cellUV(...g1.cell));
      }
    };
    strip([-HW + 0.7, 0, HD - 0.1], [1, 0, 0], W - 1.4);
    strip([HW - 0.7, 0, -HD + 0.1], [-1, 0, 0], W - 1.4);
    strip([HW - 0.1, 0, HD - 0.7], [0, 0, -1], D - 1.4);
    strip([-HW + 0.1, 0, -HD + 0.7], [0, 0, 1], D - 1.4);
    // 유리 안쪽 어두운 실내 상자(측면 모서리 틈으로 하늘이 보이지 않게)
    box(M.darkGlass, 0, y1Top / 2, 0, W - 0.3, y1Top, D - 0.3, ["ny", "py"]);
    for (const [cx, cz] of [[-HW + 0.45, HD - 0.45], [HW - 0.45, HD - 0.45], [-HW + 0.45, -HD + 0.45], [HW - 0.45, -HD + 0.45]]) box(B, cx, y1Top / 2, cz, 0.9, y1Top, 0.9, ["ny", "py"]);
    box(M.frame, 0, y1Top - 0.25, 0, W + 0.08, 0.5, D + 0.08, ["py"]);
    if (t.f1 === "lobby") {
      const canW = Math.min(W * 0.45, 9.0);
      box(M.frame, 0, 3.35, HD + 1.35, canW, 0.28, 2.7, []);
      box(M.frame, -canW / 2 + 0.18, 1.65, HD + 2.45, 0.18, 3.3, 0.18, ["ny", "py"]);
      box(M.frame, canW / 2 - 0.18, 1.65, HD + 2.45, 0.18, 3.3, 0.18, ["ny", "py"]);
    }
    if (isRetail) {
      const band = Math.floor(hash(vi, 5, 9) * 4);
      const y0 = y1Top - 0.95, y1 = y1Top - 0.1, z = HD + 0.06;
      const uv = cellUV(6, 2, 0, band * 0.25, 1, band * 0.25 + 0.25);
      quad([-HW + 0.9, y0, z], [HW - 0.9, y0, z], [HW - 0.9, y1, z], [-HW + 0.9, y1, z], uv);
    }
  }
  // 3) 기준층 외벽 + 디자인별 디테일
  walls4(HW, HD, y1Top, yMainTop);
  const shaftH = yMainTop - y1Top, midY = (y1Top + yMainTop) / 2;
  if (t.style === "curtain") {
    for (const [cx, cz] of [[-HW, HD], [HW, HD], [-HW, -HD], [HW, -HD]]) box(M.frame, cx, midY, cz, 0.35, shaftH, 0.35, ["ny", "py"]);
    box(M.accent, -HW * 0.35, midY, HD + 0.08, 0.25, shaftH, 0.16, ["ny", "py", "nz"]);
    box(M.accent, HW * 0.35, midY, HD + 0.08, 0.25, shaftH, 0.16, ["ny", "py", "nz"]);
  } else if (t.style === "granite" || t.style === "mixed") {
    box(B, 0, y1Top + 0.15, 0, W + 0.3, 0.35, D + 0.3, []);
    box(B, 0, yMainTop, 0, W + 0.4, 0.45, D + 0.4, []);
  } else if (t.style === "ribbon") {
    const stW = Math.min(3.2, W * 0.16);
    box(M.glass, HW - stW * 0.65, midY, HD + 0.08, stW, shaftH, 0.16, ["ny", "py", "nz"]);
  } else if (t.style === "louver") {
    for (let x = -HW + 3.8; x < HW - 0.5; x += 3.8) {
      box(M.louver, x, midY, HD + 0.16, 0.16, shaftH, 0.32, ["ny", "py", "nz"]);
      box(M.louver, x, midY, -HD - 0.16, 0.16, shaftH, 0.32, ["ny", "py", "pz"]);
    }
  } else if (hasSetback) {
    face([-HW, yMainTop, HD], [1, 0, 0], W, [0, 0, -1], D, M.roof);
    walls4(W * 0.38, D * 0.36, yMainTop, yShaftTop);
  }
  // 4) 옥상 바닥 + 파라펫
  const rW = hasSetback ? W * 0.76 : W, rD = hasSetback ? D * 0.72 : D, rHW = rW / 2, rHD = rD / 2;
  face([-rHW, yShaftTop, rHD], [1, 0, 0], rW, [0, 0, -1], rD, M.roof);
  const py = yShaftTop + H_PARA / 2;
  box(M.frame, 0, py, rHD - 0.2, rW, H_PARA, 0.4, ["ny"]);
  box(M.frame, 0, py, -rHD + 0.2, rW, H_PARA, 0.4, ["ny"]);
  box(M.frame, -rHW + 0.2, py, 0, 0.4, H_PARA, rD - 0.8, ["ny", "pz", "nz"]);
  box(M.frame, rHW - 0.2, py, 0, 0.4, H_PARA, rD - 0.8, ["ny", "pz", "nz"]);
  // 5) 옥상 구성
  if (t.roof === "mech") {
    const pw = Math.min(rW * 0.42, 9.5), pd = Math.min(rD * 0.42, 7.5);
    box(B, -rHW * 0.25, yShaftTop + 1.65, -rHD * 0.2, pw, 3.3, pd, ["ny"], { py: M.roof, pz: M.mech });
    box(M.mech, rHW * 0.32, yShaftTop + 1.0, 0.6, 2.8, 2.0, 2.2, ["ny"], { py: M.louver });
  } else if (t.roof === "heli") {
    const s = Math.min(rW, rD) * 0.62;
    box(M.frame, 0, yShaftTop + 0.15, 0, s + 0.6, 0.3, s + 0.6, ["ny", "py"]);
    face([-(s + 0.6) / 2, yShaftTop + 0.3, (s + 0.6) / 2], [1, 0, 0], s + 0.6, [0, 0, -1], s + 0.6, M.heli);
  } else if (t.roof === "garden") {
    box(M.green, -rHW * 0.38, yShaftTop + 0.35, 0, rW * 0.2, 0.65, rD * 0.72, ["ny"]);
    box(M.green, rHW * 0.38, yShaftTop + 0.35, 0, rW * 0.2, 0.65, rD * 0.72, ["ny"]);
    box(M.frame, 0, yShaftTop + 2.8, 0, rW * 0.55, 0.22, rD * 0.5, []);
    for (const px of [-rW * 0.25, rW * 0.25]) for (const pz of [-rD * 0.22, rD * 0.22]) box(M.frame, px, yShaftTop + 1.4, pz, 0.24, 2.8, 0.24, ["ny", "py"]);
  }
  return { P, N, UV, IDX };
}

const { atlas, emissive } = await drawAtlases();
fs.writeFileSync(`${DIR}/office_atlas.jpg`, atlas);
fs.writeFileSync(`${DIR}/office_emissive.jpg`, emissive);
const doc = new Document();
const buf = doc.createBuffer();
const mat = doc.createMaterial("office_kr")
  .setBaseColorTexture(doc.createTexture("atlas").setImage(atlas).setMimeType("image/jpeg"))
  .setEmissiveTexture(doc.createTexture("emissive").setImage(emissive).setMimeType("image/jpeg"))
  .setEmissiveFactor([0, 0, 0]) // 게임이 시간대에 맞춰 켠다
  .setRoughnessFactor(0.62).setMetallicFactor(0.12);
const scene = doc.createScene("offices");
const stats = [];
OFFICE_TYPES.forEach((t, i) => {
  const g = buildOffice(t, i);
  const vc = g.P.length / 3;
  const prim = doc.createPrimitive().setMaterial(mat)
    .setAttribute("POSITION", doc.createAccessor().setType("VEC3").setArray(new Float32Array(g.P)).setBuffer(buf))
    .setAttribute("NORMAL", doc.createAccessor().setType("VEC3").setArray(new Float32Array(g.N)).setBuffer(buf))
    .setAttribute("TEXCOORD_0", doc.createAccessor().setType("VEC2").setArray(new Float32Array(g.UV)).setBuffer(buf))
    .setIndices(doc.createAccessor().setType("SCALAR").setArray(vc > 65535 ? new Uint32Array(g.IDX) : new Uint16Array(g.IDX)).setBuffer(buf));
  const name = `office_${i}`;
  // 미리보기용으로 나란히 늘어놓되, 게임은 노드 위치를 지우고(지하 기단 밑면 가운데 = 원점) 지오메트리만 쓴다
  scene.addChild(doc.createNode(name).setMesh(doc.createMesh(name).addPrimitive(prim)).setTranslation([(i % 5) * 45 - 90, 0, Math.floor(i / 5) * 40 - 60]).setExtras({ ...t }));
  stats.push(`${name} ${t.style}/${t.theme} ${t.floors}F ${t.w}x${t.d}: ${g.IDX.length / 3} tris`);
});
await new NodeIO().write(`${REPO}/models/offices_kr.glb`, doc);
console.log(stats.join("\n"));
console.log("facades", FACADES.length, "atlas", atlas.length, "emissive", emissive.length, "glb", fs.statSync(`${REPO}/models/offices_kr.glb`).size);
