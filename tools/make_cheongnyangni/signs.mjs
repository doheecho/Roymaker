// 이미지로 바꿔 끼울 수 있는 간판들. 기본 그림은 일반 글꼴로 쓴 글자다 — 진짜 로고는 cheongnyangni_sign_editor.html에서 이미지를 넣어 바꾼다.
// 이름: [편집기 표시 이름, 묶음, 칸 가로 px, 세로 px, 그림(SVG)]
import sharp from "sharp";
const r = (x, y, w, h, f, e = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${e}/>`;
const t = (s, x, y, z, f = "#fff", e = "") => `<text x="${x}" y="${y}" font-family="Noto Sans CJK KR" font-size="${z}" font-weight="800" fill="${f}" text-anchor="middle" dominant-baseline="central" ${e}>${s}</text>`;
const word = (w, h, bg, s, z, f = "#fff") => (bg ? r(0, 0, w, h, bg) : "") + t(s, w / 2, h * 0.53, z, f);
const ad = (s, b, f, i) => r(0, 0, 330, 160, b) + `<circle cx="${70 + i * 24}" cy="140" r="64" fill="${f}" opacity="0.18"/><path d="M0 130q80 -56 160 -10t170 -26v70H0z" fill="${f}" opacity="0.25"/>` + t(s, 165, 68, s.length > 7 ? 36 : 46, f);
const PL = "광장 쪽", EA = "동쪽(3번 출구)", HL = "맞이방", PF = "승강장";
const stn = (c) => t("청량리역", 320, 84, 138, c) + t("Cheongnyangni Station 淸凉里驛", 320, 196, 35, c);
export const SIGNS = {
  ysW: ["청량리역 글자(광장 쪽 유리벽)", PL, 640, 240, stn("#e8eceb")], lotteW: ["백화점 간판(광장 쪽)", PL, 640, 110, word(640, 110, null, "백화점  DEPARTMENT STORE", 46, "#6e5f62")],
  banner: ["백화점 세로 현수막", PL, 240, 380, r(0, 0, 240, 380, "#f4f4f4") + r(0, 0, 240, 44, "#d9404f") + t("새단장", 120, 170, 66, "#333") + t("OPEN!", 120, 246, 58, "#333") + t("마트 청량리점", 120, 320, 24, "#666")],
  gold: ["1층 금빛 벽 광고창", PL, 330, 260, r(0, 0, 330, 260, "#2a2320") + r(16, 14, 298, 232, "#efe7dc") + `<circle cx="165" cy="110" r="56" fill="#c9a27a"/>` + t("새 계절", 165, 212, 36, "#5a4634")],
  park: ["주차장 글자(주차 건물)", PL, 330, 360, t("주차장", 165, 90, 104, "#2a3a8a") + r(95, 180, 140, 160, "#24327e", 'rx="22"') + t("P", 165, 262, 124)],
  ysE: ["청량리역 글자(3번 출구 쪽)", EA, 640, 240, stn("#e8eceb")], lotteE: ["백화점 간판(동쪽)", EA, 640, 110, word(640, 110, null, "백화점  DEPARTMENT STORE", 46, "#4a4b52")], connect: ["쇼핑몰 간판(커넥트플레이스 자리)", EA, 640, 100, word(640, 100, null, "커넥트플레이스", 80, "#4a4b52")],
  martE: ["백화점·마트·시네마 문 간판", EA, 420, 90, word(420, 90, null, "백화점 · 마트 · 시네마", 40, "#55575c")], bigad: ["동쪽 벽 큰 광고", EA, 420, 420, r(0, 0, 420, 420, "#dfe3ea") + `<path d="M0 300q120 -90 220 -30t200 -40v190H0z" fill="#86a874"/>` + t("살기 좋은 집", 210, 110, 56, "#4a5a78")], valet: ["주차 건물 입구 글자", EA, 640, 80, word(640, 80, null, "3F ~ 8F  고객 전용 주차장", 50, "#f4f4f2")],
  ticket: ["매표소 간판", HL, 1016, 80, r(0, 0, 1016, 80, "#1a2c78") + t("승차권 구입 · 변경 · 반환", 400, 30, 36) + t("Tickets 售票处 きっぷ売り場", 400, 62, 18) + [1, 2, 3, 4].map((i) => `<circle cx="${680 + i * 64}" cy="40" r="22" fill="#f6c515"/>` + t(i, 680 + i * 64, 41, 30, "#222")).join("")],
  ledad: ["맞이방 전광판", HL, 420, 300, r(0, 0, 420, 300, "#1f3a4a") + `<path d="M0 210l90 -90 70 60 90 -120 170 150v90H0z" fill="#4f8aa0"/>` + t("동해 바다까지", 210, 60, 44, "#ffe08a") + t("KTX로 두 시간", 210, 262, 32)],
  pfad: ["승강장 광고판", PF, 420, 180, r(0, 0, 420, 180, "#f4f4f4") + t("설악산 단풍", 210, 56, 40, "#a8483a") + t("기차로 떠나요", 210, 122, 52, "#2f5d8a")],
};
[["강릉 커피거리", "#4a2f1f", "#ffd9a0"], ["정선 아리랑", "#2c6a4a", "#fff"], ["춘천 닭갈비", "#b5382e", "#fff"], ["안동 하회마을", "#7a5a2c", "#fff"], ["단양 여행", "#1f6f8f", "#fff"], ["부산까지 한번에", "#1b3f8f", "#ffe08a"]].forEach(([s, b, f], i) => (SIGNS["ad" + (i + 1)] = [`벽 광고판 ${i + 1}`, HL, 330, 160, ad(s, b, f, i)]));
[["우동 · 국수", "#1d1d20"], ["편의점", "#1f5d3a"], ["커피", "#33231a"], ["빵집", "#5a3a1c"], ["약국", "#1d4f9c"], ["햄버거", "#a32a35"]].forEach(([s, b], i) => (SIGNS["shop" + (i + 1)] = [`가게 간판 ${i + 1}`, HL, 330, 60, word(330, 60, b, s, 42)]));
// 1024 칸 여러 장에 차례로 담는다 → { pages: [webp], cell: { 이름: [장, x, y, w, h] } }
export async function signPages() {
  const N = 1024, ks = Object.keys(SIGNS).sort((a, b) => SIGNS[b][3] - SIGNS[a][3]), cell = {}, shelf = []; let np = 0; const top = [];
  for (const k of ks) { const [, , w, h] = SIGNS[k]; let s = shelf.find((q) => q.h >= h && q.h <= h * 1.35 && q.x + w + 4 <= N); if (!s) { let p = top.findIndex((y) => y + h + 4 <= N); if (p < 0) { p = np++; top[p] = 4; } s = { p, y: top[p], h, x: 4 }; top[p] += h + 4; shelf.push(s); } cell[k] = [s.p, s.x, s.y, w, h]; s.x += w + 4; }
  const pages = []; for (let p = 0; p < np; p++) pages.push(await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${N}" height="${N}">${ks.filter((k) => cell[k][0] === p).map((k) => { const [, x, y, w, h] = cell[k]; return `<svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${SIGNS[k][4]}</svg>`; }).join("")}</svg>`)).webp({ quality: 90, alphaQuality: 100 }).toBuffer());
  return { pages, cell };
}
