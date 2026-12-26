// 이촌역 무늬 그림(SVG → WebP). 용산역 무늬를 같이 쓰고 이촌역 것만 더한다. 글자는 일반 글꼴(로고 그림 없음)
import sharp from "sharp"; import { textures as ys } from "../make_yongsan/tex.mjs";
let seed = 23; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const svg = (w, h, b) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`, r = (x, y, w, h, f, e = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${e}/>`;
const t = (s, x, y, z, f = "#fff", e = "") => `<text x="${x}" y="${y}" font-family="Noto Sans CJK KR" font-size="${z}" font-weight="800" fill="${f}" text-anchor="middle" dominant-baseline="central" ${e}>${s}</text>`, seq = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join("");
const speck = (w, h, n, c, o, z = 3) => seq(n, () => r((R() * w).toFixed(1), (R() * h).toFixed(1), (1 + R() * z).toFixed(1), (1 + R() * z).toFixed(1), c[(R() * c.length) | 0], `opacity="${o}"`));
const GJ = "#77c4a3", L4 = "#2aa3dc", NAVY = "#1c2a63", ring = (x, y, q, c, a, b) => `<circle cx="${x}" cy="${y}" r="${q}" fill="${c}"/>` + (b ? t(a, x, y - q * 0.3, q * 0.56) + t(b, x, y + q * 0.36, q * 0.56) : t(a, x, y + 1, q * 1.3));
function atlas() {
  const W = 2048, H = 1024, g = [r(0, 0, W, H, "#e8e8e6")], c = {}, cell = (k, x, y, w, h, b) => { c[k] = [x / W, y / H, (x + w) / W, (y + h) / H]; g.push(`<svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`); };
  // 역 이름판: 흰 바탕에 노선 색 띠
  const name = (l, rr, el, er) => r(0, 0, 640, 170, "#fbfbf8") + r(0, 118, 640, 52, GJ) + `<circle cx="180" cy="48" r="32" fill="#fff" stroke="${GJ}" stroke-width="7"/>` + t("K111", 180, 49, 19, "#222") + t("이촌", 300, 46, 60, "#1c1c1c") + t("(국립중앙박물관)", 468, 48, 25, "#1c1c1c") + t("Ichon  二村", 320, 94, 22, "#444") + t("◀ " + l, 100, 136, 28) + t(el, 100, 159, 13) + t(rr + " ▶", 540, 136, 28) + t(er, 540, 159, 13);
  cell("nameS", 0, 0, 640, 170, name("서빙고", "용산", "Seobinggo", "Yongsan")); cell("nameN", 0, 170, 640, 170, name("용산", "서빙고", "Yongsan", "Seobinggo"));
  // 갈아타는 곳 / 나가는 곳(파랑·노랑)
  cell("way", 640, 0, 760, 140, r(0, 0, 460, 140, "#1d56a5") + r(460, 0, 300, 140, "#f6c515") + t("↓", 50, 68, 96) + ring(142, 70, 40, L4, "4", null) + t("갈아타는 곳", 320, 50, 50) + t("Transfer 換乘", 320, 104, 26) + t("나가는 곳", 575, 50, 46, "#222") + t("Way out 出口", 575, 104, 24, "#222") + t("↓", 712, 68, 96, "#222"));
  cell("led", 640, 140, 480, 130, r(0, 0, 480, 130, "#15181a") + r(6, 6, 468, 118, "#070907") + t("용문행", 110, 40, 36, "#f08a2c") + t("전역 출발", 330, 40, 36, "#8be35c") + t("문산행", 110, 90, 36, "#f08a2c") + t("4분 후", 330, 90, 36, "#8be35c"));
  const pf = (n, a, e) => r(0, 0, 640, 120, NAVY) + ring(66, 60, 42, "#fff", "", null) + t(n, 66, 62, 62, NAVY) + ring(160, 60, 38, GJ, "경의", "중앙") + t(a, 410, 44, 42) + t(e, 410, 92, 21);
  cell("pf1", 1120, 140, 640, 120, pf("1", "용산 · 문산 방면", "for Yongsan · Munsan")); cell("pf2", 1120, 260, 640, 120, pf("2", "왕십리 · 용문 방면", "for Wangsimni · Yongmun"));
  // 출구 이름띠
  const ex = (n, m) => r(0, 0, 640, 110, "#3a3d42") + ring(52, 55, 32, L4, "4", null) + ring(124, 55, 32, GJ, "경의", "중앙") + t("이촌", 230, 44, 52) + t("(국립중앙박물관)", 380, 46, 25) + t("Ichon  二村", 290, 90, 20) + r(530, 0, 110, 110, "#f6c515") + t(n, 585, 56, 82, "#222") + (m || "");
  cell("ex5", 0, 340, 640, 110, ex(5)); cell("ex1", 640, 380, 640, 110, ex(1)); cell("ex4", 1280, 380, 640, 110, ex(4));
  // 통로 안내
  const NV = (b) => r(0, 0, 900, 120, "#20242b") + b;
  cell("goS", 0, 490, 900, 120, NV(t("↑", 50, 58, 80) + ring(130, 60, 38, GJ, "경의", "중앙") + t("경의중앙선 타는 곳", 370, 44, 46) + t("Platforms 1 · 2", 370, 92, 22) + r(600, 0, 300, 120, "#f6c515") + t("4 번 출구 ↑", 750, 60, 48, "#222")));
  cell("goN", 900, 490, 900, 120, NV(t("↑", 50, 58, 80) + ring(130, 60, 38, L4, "4", null) + t("4호선 갈아타는 곳", 370, 44, 46) + t("Transfer to Line 4", 370, 92, 22) + r(600, 0, 300, 120, "#f6c515") + t("1 · 5 번 출구 ↑", 750, 60, 40, "#222")));
  cell("line4", 0, 610, 1200, 150, r(0, 0, 1200, 150, L4) + ring(130, 75, 52, "#fff", "", null) + t("4", 130, 78, 76, L4) + t("4호선 타는 곳", 560, 58, 74) + t("Line 4 · Danggogae ↔ Oido", 560, 122, 28) + t("준비 중", 1040, 76, 54));
  cell("up1", 1200, 610, 420, 150, r(0, 0, 420, 150, NAVY) + t("↗", 60, 74, 96) + t("1", 160, 76, 100) + t("용산 · 문산", 300, 56, 40) + t("Yongsan · Munsan", 300, 106, 20)); cell("up2", 1620, 610, 420, 150, r(0, 0, 420, 150, NAVY) + t("↗", 60, 74, 96) + t("2", 160, 76, 100) + t("왕십리 · 용문", 300, 56, 38) + t("Wangsimni · Yongmun", 300, 106, 19));
  // 벽 그림·자판기
  cell("poster", 0, 760, 1000, 240, r(0, 0, 1000, 240, "#d9dcd8") + [["#214d7a", "국립중앙박물관"], ["#7a2f3b", "한글박물관"], ["#2f6b4a", "용산가족공원"], ["#5a4a86", "한강공원 나들이"]].map(([k, s], i) => r(i * 250 + 14, 14, 222, 212, k) + `<path d="M${i * 250 + 14} 170l60-50 50 34 60-64 52 60v76h-222z" fill="#fff" opacity="0.18"/><circle cx="${i * 250 + 184}" cy="60" r="20" fill="#ffe08a" opacity="0.8"/>` + t(s, i * 250 + 125, 196, 28)).join(""));
  cell("vend", 1000, 760, 200, 240, r(0, 0, 200, 240, "#c2302e") + r(14, 16, 128, 150, "#f3f6f7") + seq(12, (i) => r(22 + (i % 4) * 30, 26 + ((i / 4) | 0) * 46, 18, 34, ["#2f77c4", "#e4a52c", "#3b9b57", "#8a3f9c", "#d8483f"][i % 5])) + r(154, 40, 30, 60, "#22262a") + r(24, 186, 110, 34, "#1a1c1e"));
  return [svg(W, H, g.join("")), [1, 1], c];
}
export async function textures() {
  const D = {
    // 꽃무늬 스테인리스 난간(투명 바탕): 사진의 물결 고리 무늬
    ornate: [svg(512, 256, `<g fill="none" stroke="#c4c0b4" stroke-width="9"><path d="M0 12H512M0 244H512" stroke-width="15"/>` + seq(4, (i) => { const x = i * 128; return `<path d="M${x + 8} 12V244"/><path d="M${x + 38} 12V70C${x + 38} 96 ${x + 14} 92 ${x + 14} 128S${x + 38} 160 ${x + 38} 186V244"/><path d="M${x + 72} 12V60C${x + 72} 96 ${x + 112} 84 ${x + 112} 112S${x + 72} 124 ${x + 72} 150S${x + 112} 172 ${x + 112} 196V244"/><path d="M${x + 40} 126H${x + 74}"/>`; }) + `</g>`), [4.4, 1.9], null, "png"],
    lattice: [svg(128, 256, `<g fill="none" stroke="#8d7a55" stroke-width="13"><path d="M8 0V256M120 0V256" stroke-width="20"/><path d="M8 0L120 64L8 128L120 192L8 256M8 4H120M8 128H120"/></g>`), [0.9, 1.9], null, "png"],
    corrG: [svg(128, 64, seq(8, (i) => r(i * 16, 0, 16, 64, i % 2 ? "#1e3d2d" : "#2c5440") + r(i * 16, 0, 2, 64, "#132a1e"))), [3.4, 4]],
    roofGr: [svg(256, 128, r(0, 0, 256, 128, "#3d8f6c") + seq(16, (i) => r(i * 16, 0, 3, 128, "#2f7657")) + speck(256, 128, 500, ["#4aa07b", "#347f5f", "#5aab88"], 0.4, 5)), [9, 9]],
    tile: [svg(256, 256, r(0, 0, 256, 256, "#c4c6c2") + seq(32, (i) => r((i % 4) * 64 + 1, ((i / 4) | 0) * 32 + 1, 62, 30, ["#e9eae6", "#e3e4e0", "#eeeeea"][(R() * 3) | 0]))), [4.4, 4.4]],
    brick: [svg(256, 256, r(0, 0, 256, 256, "#8f8478") + seq(128, (i) => { const y = (i / 8) | 0; return r((i % 8) * 32 + (y % 2 ? 16 : 0) - 16 + 1, y * 16 + 1, 30, 13.5, ["#8a3f2c", "#7c3727", "#964a34", "#6f3224"][(R() * 4) | 0]); }) + seq(16, (y) => (y % 2 ? r(240 + 1, y * 16 + 1, 15, 13.5, "#84402e") : ""))), [3.4, 1.7]],
    cream: [svg(128, 128, r(0, 0, 128, 128, "#e9e2bd") + seq(4, (i) => r(i * 32, 0, 1.5, 128, "#c9c19a")) + speck(128, 128, 120, ["#d8d0a8"], 0.4)), [5, 5]],
    // 동쪽 담 벽화(하늘·나무·집)
    mural: [svg(1024, 128, r(0, 0, 1024, 128, "#bfd6da") + `<path d="M0 128L300 0H620L320 128z" fill="#d9d3c2"/><path d="M560 128L820 10H1024V128z" fill="#cfe3dc"/>` + [[70, "#2f8a5a"], [190, "#3c9b68"], [560, "#2f8a5a"], [880, "#48a56f"]].map(([x, c]) => r(x - 5, 70, 10, 58, "#7a5a3c") + `<circle cx="${x}" cy="58" r="30" fill="${c}"/><circle cx="${x - 20}" cy="72" r="20" fill="${c}"/><circle cx="${x + 20}" cy="72" r="20" fill="${c}"/>`).join("") + [[300, "#e8a02c", "#f4d79a"], [430, "#d9694a", "#f5e6cf"], [720, "#5b8fc4", "#eef0e4"]].map(([x, a, b]) => r(x, 62, 90, 66, b) + `<path d="M${x - 14} 66L${x + 45} 22L${x + 104} 66z" fill="${a}"/>` + r(x + 14, 78, 22, 22, "#8fb9cf") + r(x + 52, 84, 22, 44, "#8a5a3a")).join("") + seq(9, (i) => r(i * 128, 0, 1.5, 128, "#9aa8a6", 'opacity="0.6"')) + seq(3, (i) => r(0, 32 + i * 32, 1024, 1.5, "#9aa8a6", 'opacity="0.6"'))), [34, 3.4]],
    stoneR: [svg(256, 128, r(0, 0, 256, 128, "#5f5d57") + seq(18, (i) => r((i % 6) * 43 + 2 + (((i / 6) | 0) % 2) * 14, ((i / 6) | 0) * 43 + 2, 39, 39, ["#8d8b84", "#7f7d76", "#9a9890"][(R() * 3) | 0], 'rx="5"'))), [5, 2.4]],
    granV: [svg(128, 128, r(0, 0, 128, 128, "#c9c3b2") + seq(4, (i) => r(i * 32, 0, 5, 128, "#8f8a7c")) + speck(128, 128, 400, ["#b3ad9c", "#ded8c8"], 0.5, 2)), [3.4, 3.4]],
    letters: [svg(1024, 320, `<g font-family="Noto Sans CJK KR" font-weight="900" fill="#1d4f9c" text-anchor="middle"><text x="512" y="190" font-size="220" letter-spacing="60">이촌역</text><text x="512" y="296" font-size="78">Ichon Station  二村驛</text></g>`), [1, 1], { all: [0, 0, 1, 1] }, "png"],
    isign: atlas(),
  }, out = {}, Y = await ys();
  for (const k of ["conc", "platf", "dots", "gravel", "track", "stair", "psd", "plant", "floor", "ceilH", "pave", "roofG", "panel", "louver", "colm"]) out[k] = Y[k];
  for (const [k, [s, tt, cells, fmt]] of Object.entries(D)) out[k] = { data: fmt === "png" ? await sharp(Buffer.from(s)).png({ compressionLevel: 9 }).toBuffer() : await sharp(Buffer.from(s)).webp({ quality: k === "isign" ? 90 : 80 }).toBuffer(), t: tt, cells, mime: fmt === "png" ? "image/png" : "image/webp" };
  return out;
}
