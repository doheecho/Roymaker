// 서빙고역 무늬 그림(SVG → WebP). 이촌역·용산역 무늬를 같이 쓰고 서빙고역 것만 더한다. 글자는 일반 글꼴(로고 그림 없음)
import sharp from "sharp"; import { textures as ic } from "../make_ichon/tex.mjs"; import { textures as ys } from "../make_yongsan/tex.mjs";
let seed = 31; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const svg = (w, h, b) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`, r = (x, y, w, h, f, e = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${e}/>`;
const t = (s, x, y, z, f = "#fff", e = "") => `<text x="${x}" y="${y}" font-family="Noto Sans CJK KR" font-size="${z}" font-weight="800" fill="${f}" text-anchor="middle" dominant-baseline="central" ${e}>${s}</text>`, seq = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join("");
const speck = (w, h, n, c, o, z = 3) => seq(n, () => r((R() * w).toFixed(1), (R() * h).toFixed(1), (1 + R() * z).toFixed(1), (1 + R() * z).toFixed(1), c[(R() * c.length) | 0], `opacity="${o}"`));
const GJ = "#77c4a3", NAVY = "#1c2a63", ring = (x, y, q, c, a, b) => `<circle cx="${x}" cy="${y}" r="${q}" fill="${c}"/>` + (b ? t(a, x, y - q * 0.3, q * 0.56) + t(b, x, y + q * 0.36, q * 0.56) : t(a, x, y + 1, q * 1.3));
function atlas() {
  const W = 2048, H = 1024, g = [r(0, 0, W, H, "#e8e8e6")], c = {}, cell = (k, x, y, w, h, b) => { c[k] = [x / W, y / H, (x + w) / W, (y + h) / H]; g.push(`<svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`); };
  const name = (l, rr, el, er) => r(0, 0, 640, 170, "#fbfbf8") + r(0, 118, 640, 52, GJ) + `<circle cx="150" cy="48" r="32" fill="#fff" stroke="${GJ}" stroke-width="7"/>` + t("K112", 150, 49, 19, "#222") + t("서빙고", 285, 46, 60, "#1c1c1c") + t("(용산가족공원)", 470, 48, 25, "#1c1c1c") + t("Seobinggo  西氷庫", 320, 94, 22, "#444") + t("◀ " + l, 100, 136, 28) + t(el, 100, 159, 13) + t(rr + " ▶", 540, 136, 28) + t(er, 540, 159, 13);
  cell("nameS", 0, 0, 640, 170, name("한남", "이촌", "Hannam", "Ichon")); cell("nameN", 0, 170, 640, 170, name("이촌", "한남", "Ichon", "Hannam"));
  cell("way", 640, 0, 520, 140, r(0, 0, 520, 140, "#f6c515") + t("↑", 60, 68, 96, "#222") + t("나가는 곳", 290, 50, 56, "#222") + t("Way out 出口", 290, 106, 26, "#222"));
  cell("led", 640, 140, 480, 130, r(0, 0, 480, 130, "#15181a") + r(6, 6, 468, 118, "#070907") + t("용문행", 110, 40, 36, "#f08a2c") + t("전역 출발", 330, 40, 36, "#8be35c") + t("문산행", 110, 90, 36, "#f08a2c") + t("5분 후", 330, 90, 36, "#8be35c"));
  const pf = (n, a, e) => r(0, 0, 640, 120, NAVY) + ring(66, 60, 42, "#fff", "", null) + t(n, 66, 62, 62, NAVY) + ring(160, 60, 38, GJ, "경의", "중앙") + t(a, 410, 44, 42) + t(e, 410, 92, 21);
  cell("pf1", 1160, 0, 640, 120, pf("1", "왕십리 · 용문 방면", "for Wangsimni · Yongmun")); cell("pf2", 1160, 120, 640, 120, pf("2", "용산 · 문산 방면", "for Yongsan · Munsan"));
  const ex = (n) => r(0, 0, 640, 110, "#24407c") + ring(62, 55, 36, GJ, "경의", "중앙") + t("서빙고역", 270, 44, 56) + t("Seobinggo Stn.  西氷庫驛", 270, 90, 21) + r(530, 0, 110, 110, "#f6c515") + t(n, 585, 56, 82, "#222");
  cell("ex1", 0, 340, 640, 110, ex(1)); cell("ex2", 640, 340, 640, 110, ex(2));
  cell("roofname", 1280, 260, 760, 150, r(0, 0, 760, 150, "#24407c") + t("서빙고역", 270, 66, 84) + t("Seobinggo Station", 270, 126, 26) + ring(620, 75, 56, GJ, "경의", "중앙"));
  cell("gate", 0, 460, 900, 120, r(0, 0, 900, 120, "#22304f") + ring(90, 60, 40, GJ, "경의", "중앙") + t("타는 곳", 270, 44, 52) + t("Tracks", 270, 94, 24) + t("←  1 · 2", 560, 60, 60));
  cell("two", 900, 460, 900, 120, r(0, 0, 900, 120, "#f6c515") + t("1 번 출구", 210, 46, 50, "#222") + t("서빙고로 · 용산가족공원", 210, 94, 22, "#222") + t("↔", 450, 60, 80, "#222") + t("2 번 출구", 690, 46, 50, "#222") + t("신동아아파트", 690, 94, 22, "#222"));
  cell("board", 0, 590, 420, 260, r(0, 0, 420, 260, "#15181a") + r(8, 8, 404, 244, "#080a08") + t("열차 출발 안내", 210, 34, 30, "#ffd23b") + [["용문", "18:42", "1"], ["문산", "18:47", "2"], ["덕소", "18:55", "1"], ["대곡", "19:02", "2"]].map((q, i) => t(q[0], 90, 82 + i * 44, 30, "#f08a2c") + t(q[1], 220, 82 + i * 44, 30, "#8be35c") + t(q[2], 350, 82 + i * 44, 30, "#fff")).join(""));
  cell("ticket", 420, 590, 300, 260, r(0, 0, 300, 260, "#2d6d97") + seq(3, (i) => r(12 + i * 96, 20, 84, 226, "#dfe4e6") + r(20 + i * 96, 40, 68, 60, "#1f3c57") + r(26 + i * 96, 120, 56, 26, "#33383c") + r(26 + i * 96, 170, 56, 40, "#8c9498")));
  cell("poster", 720, 590, 1000, 240, r(0, 0, 1000, 240, "#d9dcd8") + [["#2f6b4a", "용산가족공원"], ["#214d7a", "국립중앙박물관"], ["#5a4a86", "반포한강공원"], ["#7a5a2f", "서빙고 얼음 창고 이야기"]].map(([k, s], i) => r(i * 250 + 14, 14, 222, 212, k) + `<path d="M${i * 250 + 14} 170l60-50 50 34 60-64 52 60v76h-222z" fill="#fff" opacity="0.18"/><circle cx="${i * 250 + 184}" cy="60" r="20" fill="#ffe08a" opacity="0.8"/>` + t(s, i * 250 + 125, 196, i === 3 ? 20 : 28)).join(""));
  cell("street", 0, 860, 560, 110, `<path d="M40 4H520L556 55L520 106H40L4 55Z" fill="#2b49a8" stroke="#dfe4ee" stroke-width="5"/>` + t("서빙고로", 280, 42, 48) + t("Seobinggo-ro", 280, 82, 24) + t("246", 80, 56, 32) + t("242", 480, 56, 32));
  cell("tunnel", 560, 860, 800, 110, r(0, 0, 800, 110, "#14713f") + t("서빙고지하차도", 300, 42, 52) + t("Seobinggo Underpass", 300, 86, 24) + `<circle cx="690" cy="55" r="46" fill="#fff" stroke="#d92026" stroke-width="12"/>` + t("4.0m", 690, 57, 30, "#222"));
  cell("store", 1360, 860, 460, 110, r(0, 0, 460, 110, "#12454c") + r(0, 0, 460, 14, "#39b3a8") + t("신동아 편의점", 230, 62, 52)); cell("repair", 1740, 590, 300, 90, r(0, 0, 300, 90, "#eceef2") + t("보수센타 · 인테리어", 150, 34, 28, "#33415f") + t("수리 접수합니다", 150, 68, 18, "#33415f"));
  return [svg(W, H, g.join("")), [1, 1], c];
}
export async function textures() {
  const D = {
    roofS: [svg(256, 128, r(0, 0, 256, 128, "#aeb9bb") + seq(16, (i) => r(i * 16, 0, 2, 128, "#97a3a5")) + speck(256, 128, 260, ["#bcc6c8", "#a1acae"], 0.4, 5)), [12, 9]],
    under: [svg(128, 64, seq(8, (i) => r(i * 16, 0, 16, 64, i % 2 ? "#c3c9ca" : "#d3d8d8") + r(i * 16, 0, 2, 64, "#a9b0b1"))), [4.4, 4]],
    greenR: [svg(256, 256, r(0, 0, 256, 256, "#2f6e4c") + speck(256, 256, 900, ["#3a7d58", "#285f41", "#438763"], 0.5, 6) + r(0, 0, 256, 3, "#214f37") + r(0, 0, 3, 256, "#214f37")), [14, 14]],
    // 역 앞 4층 건물: 회백색 돌판, 분홍 띠, 아래층 푸른 회색
    stoneB: [svg(256, 256, r(0, 0, 256, 256, "#b3b0ab") + seq(40, (i) => r((i % 4) * 64 + 0.8, ((i / 4) | 0) * 25.6 + 0.8, 62.4, 24, ["#cfccc8", "#c8c5c1", "#d4d1cd", "#c4c1be"][(R() * 4) | 0]))), [8, 8]],
    stoneD: [svg(256, 256, r(0, 0, 256, 256, "#6d7484") + seq(32, (i) => r((i % 4) * 64 + 1, ((i / 4) | 0) * 32 + 1, 62, 30, ["#8a92a2", "#838b9b", "#9199a8"][(R() * 3) | 0]))), [8, 8]],
    // 갈색 나무 울타리(마름모 무늬)
    wood: [svg(256, 128, r(0, 0, 256, 128, "#5d4338") + seq(9, (i) => r(0, i * 14 + 2, 256, 11, ["#6b4d40", "#644639", "#725446"][i % 3])) + `<path d="M128 22L210 64L128 106L46 64Z" fill="none" stroke="#4a332a" stroke-width="9"/><path d="M128 44L168 64L128 84L88 64Z" fill="none" stroke="#7d5d4e" stroke-width="5"/>` + r(0, 0, 9, 128, "#3a2a24") + r(0, 0, 256, 6, "#7b5c4d")), [6, 3.1]],
    // 서빙고로 벽화 담
    mural: [svg(1536, 128, r(0, 0, 1536, 128, "#1d8fc4") + `<path d="M0 0H1536V26L900 60L300 30L0 52Z" fill="#4a607e"/><path d="M0 128L0 70L220 40L420 128Z" fill="#e6b91f"/><path d="M0 128L200 60L330 128Z" fill="#f3e6b8"/>` + seq(7, (i) => `<path d="M${10 + i * 26} ${120 - i * 9}L330 128" stroke="#e6b91f" stroke-width="5"/>`) + `<circle cx="120" cy="38" r="18" fill="#f0a87a"/><path d="M760 128L860 62L1180 128Z" fill="#e9eef2"/>` + seq(8, (i) => `<path d="M${790 + i * 12} ${108 - i * 5}L1180 128" stroke="#1d8fc4" stroke-width="5"/>`) + `<path d="M860 62L1240 128" stroke="#2b52a0" stroke-width="10"/><circle cx="830" cy="46" r="22" fill="#efc12d"/><path d="M930 40L1010 32L1080 40L1010 48Z M1120 30L1190 24L1250 30L1190 36Z" fill="#2b3c58"/>` + `<path d="M1300 128V60L1536 20V128Z" fill="#e6b91f"/><path d="M1300 128L1440 66L1536 100V128Z" fill="#e08a5a"/>` + seq(7, (i) => r(i * 256, 0, 16, 128, i % 3 === 1 ? "#4a607e" : i % 3 ? "#6b5a22" : "#3f5474")) + r(0, 0, 1536, 9, "#3f4f66")), [46, 3.8]],
    barrel: [svg(128, 128, seq(16, (i) => r(i * 8, 0, 8, 128, i % 2 ? "#a9b6bd" : "#c4d0d6")) + speck(128, 128, 220, ["#8f9ba2", "#d5dfe4"], 0.35, 5)), [5, 6]],
    rwall: [svg(256, 128, r(0, 0, 256, 128, "#a5a197") + seq(10, (i) => r(i * 25.6, 0, 2, 128, "#8a867d")) + speck(256, 128, 700, ["#8b877e", "#bdb9af", "#74716a"], 0.35, 4) + r(0, 0, 256, 6, "#bab6ac")), [9, 4]],
    dirtc: [svg(256, 256, r(0, 0, 256, 256, "#a69a87") + speck(256, 256, 2600, ["#b5aa98", "#958a78", "#beb4a3"], 0.6, 4)), [14, 14]],
    wagon: [svg(256, 96, r(0, 0, 256, 96, "#35598c") + seq(16, (i) => r(i * 16, 0, 3, 96, "#27446e") + r(i * 16 + 3, 0, 3, 96, "#4a70a6")) + r(0, 0, 256, 8, "#27446e") + r(0, 88, 256, 8, "#20385a")), [20, 5]],
    isign: atlas(),
  }, out = {}, Y = await ys(), I = await ic();
  for (const k of ["conc", "platf", "dots", "gravel", "track", "stair", "plant", "floor", "ceilH", "pave", "roofG", "panel", "panelW", "louver", "solar", "asphalt"]) out[k] = Y[k]; for (const k of ["lattice", "tile", "granV", "brick", "cream"]) out[k] = I[k];
  for (const [k, [s, tt, cells]] of Object.entries(D)) out[k] = { data: await sharp(Buffer.from(s)).webp({ quality: k === "isign" ? 90 : 82 }).toBuffer(), t: tt, cells };
  return out;
}
