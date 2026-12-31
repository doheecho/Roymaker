// 청량리역 무늬: 용산역 무늬를 그대로 쓰고, 청량리역에만 있는 것(청록 유리·회색 화강석·금빛 벽·격자 지붕·주차 건물·안내판)을 더한다
import sharp from "sharp"; import { textures as base } from "../make_yongsan/tex.mjs";
let seed = 17; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647, seq = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join("");
const svg = (w, h, b) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`, r = (x, y, w, h, f, e = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${e}/>`;
const t = (s, x, y, z, f = "#fff", e = "") => `<text x="${x}" y="${y}" font-family="Noto Sans CJK KR" font-size="${z}" font-weight="800" fill="${f}" text-anchor="middle" dominant-baseline="central" ${e}>${s}</text>`;
const pane = (nx, ny, cols, line, lw = 2) => r(0, 0, 256, 256, line) + seq(nx * ny, (i) => r((i % nx) * (256 / nx) + lw / 2, ((i / nx) | 0) * (256 / ny) + lw / 2, 256 / nx - lw, 256 / ny - lw, cols[(R() * cols.length) | 0]));
const LED = (rows, w, h, hd) => r(0, 0, w, h, "#15181a") + r(6, 6, w - 12, h - 12, "#070907") + (hd ? t(hd, w / 2, h * 0.13, h * 0.12, "#ffd23b") : "") + rows.map((q, i) => { const y = h * ((hd ? 0.3 : 0.24) + (i * (hd ? 0.68 : 0.9)) / rows.length); return q.map((c, k) => t(c, w * (k + 0.5) / q.length, y, (h * (hd ? 0.46 : 0.62)) / rows.length / 1.1, ["#ff8a2b", "#7dff5a", "#ffd23b"][k % 3])).join(""); }).join("");
const NAVY = "#1c2a63", COL = { suin: "#f5a200", gc: "#178c72", gj: "#77c4a3", ktx: "#1e4f9c" };
export const TRK = { 1: ["수인분당선", "왕십리 · 수원 · 인천", COL.suin], 2: ["경춘선", "회기 · 별내 · 춘천", COL.gc], 3: ["KTX", "강릉 · 동해 · 안동", COL.ktx], 4: ["경의중앙선", "회기 · 덕소 · 용문", COL.gj], 5: ["경의중앙선", "왕십리 · 용산 · 문산", COL.gj], 6: ["KTX", "서울 · 용산 · 행신", COL.ktx], 7: ["KTX · ITX", "원주 · 제천 · 안동 · 부전", COL.ktx], 8: ["무궁화 · ITX", "원주 · 제천 · 부전", COL.ktx] };
function atlas() {
  const W = 2048, H = 2048, g = [r(0, 0, W, H, "#e8e8e6")], c = {}; let x = 0, y = 0, rowH = 0;
  const cell = (k, w, h, b) => { if (x + w > W) { x = 0; y += rowH + 4; rowH = 0; } if (y + h > H) throw new Error("그림표가 넘친다 " + k); c[k] = [x / W, y / H, (x + w) / W, (y + h) / H]; g.push(`<svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`); x += w + 4; rowH = Math.max(rowH, h); };
  // 타는 곳 안내판: 왼쪽 번호·오른쪽 번호(보는 방향마다)
  const half = (n, X) => { const [a, b, col] = TRK[n]; return `<circle cx="${X + 44}" cy="60" r="36" fill="#fff"/>` + t(n, X + 44, 62, 52, NAVY) + r(X + 92, 16, 214, 40, col, 'rx="8"') + t(a, X + 199, 37, 27) + t(b, X + 199, 84, b.length > 13 ? 20 : 24); };
  for (const [a, b] of [[1, 2], [3, 4], [5, 6], [7, 8]]) { cell(`pf${a}`, 640, 120, r(0, 0, 640, 120, NAVY) + half(a, 0) + half(b, 320) + r(319, 12, 2, 96, "#6f7fb8")); cell(`pr${a}`, 640, 120, r(0, 0, 640, 120, NAVY) + half(b, 0) + half(a, 320) + r(319, 12, 2, 96, "#6f7fb8")); }
  const name = (n, l, m) => r(0, 0, 640, 150, "#fbfbf8") + r(0, 104, 640, 46, TRK[n][2]) + t("청량리", 320, 44, 62, "#1c1c1c") + t("Cheongnyangni 淸凉里", 320, 88, 20, "#444") + t(l && "◀ " + l, 110, 127, 26) + t(m && m + " ▶", 530, 127, 26);
  cell("nameA", 640, 150, name(1, "왕십리", "회기")); cell("nameB", 640, 150, name(4, "왕십리", "회기")); cell("nameC", 640, 150, name(5, "회기", "왕십리")); cell("nameD", 640, 150, name(7, "", "양평"));
  cell("exit", 360, 120, r(0, 0, 360, 120, "#f6c515") + t("↑", 45, 60, 80, "#222") + t("나가는 곳", 215, 46, 46, "#222") + t("Exit 出口", 215, 92, 24, "#222")); cell("xfer", 360, 120, r(0, 0, 360, 120, "#0052a4") + t("1", 45, 60, 76) + t("1호선 갈아타는 곳", 210, 46, 32) + t("Line 1", 210, 92, 24));
  const ent = (n) => r(0, 0, 680, 130, "#17246a") + t("청량리역", 210, 46, 60) + t("Cheongnyangni Station 淸凉里驛", 210, 100, 24) + t("출입구", 520, 48, 32) + t("Entrance", 520, 86, 22) + t(n, 620, 62, 100);
  for (const n of [1, 3]) cell("ent" + n, 680, 130, ent(n));
  const sub = (n) => r(0, 0, 420, 90, "#f4f4f2") + r(0, 0, 90, 90, "#0052a4") + t(n, 45, 47, 66) + `<circle cx="136" cy="45" r="28" fill="#0052a4"/>` + t("1", 136, 47, 40) + t("청량리역", 280, 34, 42, "#222") + t("Cheongnyangni", 280, 70, 22, "#555"); for (const n of [4, 5]) cell("sub" + n, 420, 90, sub(n));
  cell("gate", 1400, 130, r(0, 0, 1400, 130, NAVY) + t("타는 곳", 190, 50, 60) + t("Platforms", 190, 100, 26) + [["수인분당", COL.suin, "1"], ["경춘", COL.gc, "2"], ["경의중앙", COL.gj, "4·5"], ["KTX·ITX", COL.ktx, "3·6·7·8"]].map(([a, col, n], i) => r(400 + i * 250, 20, 230, 44, col, 'rx="10"') + t(a, 515 + i * 250, 43, 30) + t(n, 515 + i * 250, 96, 44)).join(""));
  cell("board", 360, 300, LED([["14:22", "KTX", "강릉"], ["14:35", "ITX", "춘천"], ["14:50", "무궁화", "부전"], ["15:22", "KTX", "안동"], ["15:40", "ITX-마음", "제천"]], 360, 300, "출발 안내  Departures"));
  cell("ledm", 400, 110, LED([["용문행", "전역 출발"], ["문산행", "3분 후"]], 400, 110)); cell("ledk", 400, 110, LED([["KTX", "14:22", "강릉"], ["ITX", "14:35", "춘천"]], 400, 110));
  cell("counter", 1200, 180, r(0, 0, 1200, 180, "#c9ccce") + seq(4, (i) => r(i * 300 + 12, 14, 276, 108, "#8fc6d8") + r(i * 300 + 12, 14, 110, 108, "#b6dfe8") + r(i * 300 + 40, 80, 60, 36, "#222")) + r(0, 122, 1200, 12, "#23262a") + r(0, 134, 1200, 46, "#8d9092"));
  cell("clock", 256, 256, r(0, 0, 256, 256, "#d8b79a") + r(18, 18, 220, 220, "#c79f80") + seq(12, (i) => `<rect x="124" y="28" width="8" height="${i % 3 ? 14 : 26}" fill="#2a211c" transform="rotate(${i * 30} 128 128)"/>`) + `<path d="M128 128L170 74M128 128L84 104" stroke="#2a211c" stroke-width="9" stroke-linecap="round"/>`);
  cell("busst", 420, 90, r(0, 0, 420, 90, "#22577a") + t("청량리역 환승센터", 210, 34, 40) + t("Bus Transfer Center", 210, 70, 22)); cell("taxi", 360, 90, r(0, 0, 360, 90, "#1f62b8") + t("택시 타는 곳", 180, 34, 42) + t("TAXI", 180, 70, 24));
  return [svg(W, H, g.join("")), [1, 1], c];
}
export async function textures() {
  const T = await base(); delete T.sign;
  const E = {
    glassT: [svg(256, 256, pane(4, 4, ["#1f6f6c", "#257a76", "#2d8580", "#1b6462", "#398f89"], "#164c4b")), [10.4, 13.6]], // 역 청록 유리
    glassL: [svg(256, 256, pane(5, 2, ["#9dc3bd", "#a9cdc6", "#93bab5", "#b3d3cd"], "#6f918d", 3)), [13, 11]], // 백화점 옅은 청록 유리
    glassF: [svg(256, 256, pane(4, 4, ["#2a7f79", "#338a83", "#247370"], "#18504e") + [40, 104, 168, 232].map((y) => r(0, y, 256, 9, "#d5dad8")).join("")), [10.4, 13.6]], // 남쪽 차양 달린 유리
    panelL: [svg(256, 256, r(0, 0, 256, 256, "#c9d0d9") + seq(12, (i) => r((i % 6) * 42.7, ((i / 6) | 0) * 128, 42.7, 128, ["#ccd3dc", "#c5ccd6", "#d1d7df"][(R() * 3) | 0])) + seq(2, (i) => r(0, i * 128, 256, 2.4, "#99a1ab")) + seq(6, (i) => r(i * 42.7, 0, 1.4, 256, "#a3abb5"))), [15, 17]],
    granD: [svg(256, 256, pane(4, 4, ["#7a7472", "#837c79", "#726c6a", "#8a8380"], "#5c5654", 2) + seq(900, () => r((R() * 256).toFixed(0), (R() * 256).toFixed(0), 2, 2, ["#7d7776", "#4a4748"][(R() * 2) | 0], 'opacity="0.35"'))), [13, 8]],
    gold: [svg(256, 256, pane(5, 1, ["#a8803f", "#b38b48", "#9d7638", "#bd9651"], "#6d5126", 2) + r(0, 0, 256, 10, "#7d5f2e")), [15, 9]],
    lattice: [svg(256, 256, seq(9, (i) => r(i * 32 - 3, 0, 6, 256, "#8d8a86") + r(0, i * 32 - 2, 256, 4, "#a19e99"))), [15, 15]], // 구멍 뚫린 격자 지붕
    louverG: [svg(64, 256, r(0, 0, 64, 256, "#2f4a43") + seq(32, (i) => r(0, i * 8, 64, 3.4, "#49695f"))), [4, 6]],
    louverD: [svg(64, 256, r(0, 0, 64, 256, "#26282a") + seq(32, (i) => r(0, i * 8, 64, 3.4, "#5a5d60"))), [4, 8]],
    parkN: [svg(256, 128, r(0, 0, 256, 128, "#b9c0ca") + r(0, 74, 256, 44, "#1f2124") + r(0, 104, 256, 3, "#6d7278") + seq(24, (i) => r(i * 10.7, 104, 1, 14, "#6d7278")) + r(0, 74, 18, 44, "#cfd4d9") + seq(6, (i) => r(i * 42.7, 0, 1.4, 74, "#959da8") + r(i * 42.7, 118, 1.4, 10, "#959da8")) + r(0, 36, 256, 1.4, "#959da8")), [24, 7.4]], // 주차 건물: 뚫린 층
    parkW: [svg(256, 256, r(0, 0, 256, 256, "#bcc3cd") + seq(6, (i) => r(i * 42.7, 0, 1.3, 256, "#99a1ac")) + [0, 128].map((y) => seq(3, (k) => r(0, y + 8 + k * 9, 256, 3, "#7f8791"))).join("") + [84, 212].map((y) => r(0, y, 256, 1.3, "#99a1ac")).join("")), [18, 14.8]],
    ceilG: [svg(256, 256, r(0, 0, 256, 256, "#a9acae") + seq(8, (i) => r(0, i * 32, 256, 1.6, "#85888a") + r(i * 32, 0, 1.6, 256, "#85888a")) + r(112, 0, 32, 256, "#fdfbf0")), [14, 14]], // 승강장 회색 판 천장 + 긴 등
    wood: [svg(128, 128, seq(8, (i) => r(i * 16, 0, 15, 128, ["#8d6a4a", "#977351", "#856244"][i % 3]))), [4, 4]], sign: atlas(),
  };
  for (const [k, [s, tt, cells]] of Object.entries(E)) T[k] = { data: await sharp(Buffer.from(s)).webp({ quality: k === "sign" ? 90 : 80, alphaQuality: 100 }).toBuffer(), t: tt, cells };
  return T;
}
