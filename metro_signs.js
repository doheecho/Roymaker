// ── 🚉 지하철 안내판 그리기 (metro_signs.js) ── metro_station.js(지상 고가역)·subway_world.js(지하 승강장)·subway_cabin.js가 함께 쓴다
// 글꼴은 서울 지하철 안내판과 같은 서울남산체(fonts/SeoulNamsanM.woff2, 서울시가 무료로 나눠 주는 글꼴).
// 글꼴은 늦게 받아지므로 먼저 아무 글꼴로 그려 두고, 받아지면 모두 다시 그린다.
// 노선 번호 동그라미·역 번호·색은 실제와 같게, 서울교통공사 회사 로고는 그리지 않는다.
import * as THREE from "three";

export const SIGN_FONT = '"SeoulNamsan","Pretendard","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';
const LATIN = '"Helvetica Neue",Arial,"Noto Sans",sans-serif', CJK = '"Noto Sans CJK SC","Noto Sans JP","PingFang SC","Microsoft YaHei","Malgun Gothic",sans-serif';
const redraw = []; let fontReady = false;
export const signFontReady = (async () => {
  try { const f = await new FontFace("SeoulNamsan", 'url("fonts/SeoulNamsanM.woff2") format("woff2")').load(); document.fonts.add(f); } catch (e) { void e; }
  fontReady = true; const list = redraw.splice(0);
  for (const fn of list) { fn(); await new Promise((r) => setTimeout(r, 0)); } // 한꺼번에 그리면 끊기니 하나씩
})();
export const onSignFont = (fn) => { if (!fontReady) redraw.push(fn); };

const cache = new Map();
// 그림 한 장: paint(g, w, h). key가 같으면 다시 안 만든다
export function signTex(key, w, h, paint, { repeat = false, alpha = false, aniso = 8 } = {}) {
  if (key && cache.has(key)) return cache.get(key);
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const g = c.getContext("2d"), t = new THREE.CanvasTexture(c);
  const draw = () => { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; if (alpha) g.clearRect(0, 0, w, h); g.save(); paint(g, w, h); g.restore(); t.needsUpdate = true; };
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = aniso; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  draw(); onSignFont(draw); t.userData.draw = draw;
  if (key) cache.set(key, t);
  return t;
}

// ── 글자·도형 도우미 ──
export const rr = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect ? g.roundRect(x, y, w, h, r) : g.rect(x, y, w, h); };
// 서울남산체: 굵기는 얇은 테두리로 낸다(bold 0~1), sp = 글자 사이(실제 안내판처럼 두 글자 이름은 벌려 쓴다)
export function ko(g, s, x, y, size, { align = "left", color = "#1b1d20", bold = 0.5, max = 0, sp = 0 } = {}) {
  let f = size; const set = () => { g.font = `${f}px ${SIGN_FONT}`; try { g.letterSpacing = `${sp * f}px`; } catch (e) { void e; } };
  set(); while (max && g.measureText(s).width > max && f > 6) { f -= 1; set(); }
  g.textAlign = align; g.textBaseline = "middle"; g.fillStyle = g.strokeStyle = color; g.lineJoin = "round"; g.lineWidth = f * 0.065 * bold;
  if (bold > 0) g.strokeText(s, x, y); g.fillText(s, x, y); const w = g.measureText(s).width; try { g.letterSpacing = "0px"; } catch (e) { void e; } return w;
}
export function en(g, s, x, y, size, { align = "left", color = "#1b1d20", weight = 600, max = 0, cjk = false } = {}) {
  let f = size; const set = () => { g.font = `${weight} ${f}px ${cjk ? CJK : LATIN}`; };
  set(); while (max && g.measureText(s).width > max && f > 5) { f -= 1; set(); }
  g.textAlign = align; g.textBaseline = "middle"; g.fillStyle = color; g.fillText(s, x, y); return g.measureText(s).width;
}
export function numDot(g, x, y, r, no, color, fg = "#fff") { // 역 번호·노선 번호 동그라미
  g.fillStyle = color; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
  const s = String(no); en(g, s, x, y + r * 0.05, r * (s.length > 4 ? 0.62 : s.length > 2 ? 0.84 : 1.35), { align: "center", color: fg, weight: 700 });
}
export function arrow(g, x, y, s, ang, color = "#1b1d20", lw = 0.16) { // 화살표: ang 0 = 오른쪽, 90 = 아래
  g.save(); g.translate(x, y); g.rotate((ang * Math.PI) / 180); g.strokeStyle = color; g.lineWidth = s * lw; g.lineCap = "butt"; g.lineJoin = "miter";
  g.beginPath(); g.moveTo(-s * 0.5, 0); g.lineTo(s * 0.44, 0); g.moveTo(s * 0.06, -s * 0.4); g.lineTo(s * 0.46, 0); g.lineTo(s * 0.06, s * 0.4); g.stroke(); g.restore();
}
function stairsIcon(g, x, y, s, color = "#1b1d20") { g.strokeStyle = color; g.lineWidth = s * 0.09; g.beginPath(); g.moveTo(x - s / 2, y - s * 0.3); for (let i = 0; i < 4; i++) { g.lineTo(x - s / 2 + (i + 0.6) * s * 0.25, y - s * 0.3 + i * s * 0.2); g.lineTo(x - s / 2 + (i + 0.6) * s * 0.25, y - s * 0.3 + (i + 1) * s * 0.2); } g.stroke(); arrow(g, x + s * 0.22, y - s * 0.22, s * 0.5, 45, color); }
const spaced = (n) => (n.length === 2 ? 0.42 : n.length === 3 ? 0.06 : 0);

// ── 역 정보: 번호 · 영어 · 한자 · 가나 · 괄호 이름 ──
const I = (no, e, zh, ja, sub, subEn) => ({ no, en: e, zh, ja, sub, subEn });
export const STN = {
  왕십리2: I("208", "Wangsimni", "往十里", "ワンシムニ", "성동구청"), 한양대: I("209", "Hanyang Univ.", "汉阳大学", "ハニャンデ"), 뚝섬: I("210", "Ttukseom", "纛岛", "トゥッソム"),
  성수: I("211", "Seongsu", "圣水", "ソンス"), 건대입구2: I("212", "Konkuk Univ.", "建国大学", "コンデイック"), 구의: I("213", "Guui", "九宜", "クイ", "광진구청", "Gwangjin-gu Office"),
  강변: I("214", "Gangbyeon", "江边", "カンビョン", "동서울터미널", "Dong Seoul Bus Terminal"), 잠실나루: I("215", "Jamsillaru", "蚕室渡口", "チャムシルナル"), 잠실2: I("216", "Jamsil", "蚕室", "チャムシル", "송파구청"),
  용답: I("211-1", "Yongdap", "龙踏", "ヨンダプ"), 신답: I("211-2", "Sindap", "新踏", "シンダプ"), 용두: I("211-3", "Yongdu", "龙头", "ヨンドゥ", "동대문구청"),
  당산: I("237", "Dangsan", "堂山", "タンサン"), 합정2: I("238", "Hapjeong", "合井", "ハプチョン"), 영등포구청2: I("236", "Yeongdeungpo-gu Office", "永登浦区厅", "ヨンドゥンポグチョン"),
  동작: I("431", "Dongjak", "铜雀", "トンジャク", "현충원", "Seoul Nat'l Cemetery"), 이촌4: I("430", "Ichon", "二村", "イチョン", "국립중앙박물관"), 총신대입구: I("432", "Chongshin Univ.", "总神大学", "チョンシンデイック", "이수"),
  자양: I("728", "Jayang", "紫阳", "チャヤン", "뚝섬한강공원", "Ttukseom Hangang Park"), 건대입구7: I("727", "Konkuk Univ.", "建国大学", "コンデイック"), 청담: I("729", "Cheongdam", "清潭", "チョンダム", "한국금거래소"),
};
delete STN.청담.sub;
export const EN_NAMES = { // 지하 승강장 안내판용 영어 이름
  왕십리: "Wangsimni", 상왕십리: "Sangwangsimni", 신당: "Sindang", 동대문역사문화공원: "Dongdaemun History & Culture Park", 을지로4가: "Euljiro 4(sa)-ga", 을지로3가: "Euljiro 3(sam)-ga", 을지로입구: "Euljiro 1(il)-ga", 시청: "City Hall", 충정로: "Chungjeongno", 아현: "Ahyeon", 이대: "Ewha Womans Univ.", 신촌: "Sinchon", 홍대입구: "Hongik Univ.", 합정: "Hapjeong", 영등포구청: "Yeongdeungpo-gu Office", 문래: "Mullae", 신도림: "Sindorim", 잠실: "Jamsil", 잠실새내: "Jamsilsaenae", 종합운동장: "Sports Complex", 삼성: "Samseong", 선릉: "Seolleung", 역삼: "Yeoksam", 강남: "Gangnam", 교대: "Seoul Nat'l Univ. of Education", 서초: "Seocho", 방배: "Bangbae", 사당: "Sadang", 낙성대: "Nakseongdae", 서울대입구: "Seoul Nat'l Univ.", 봉천: "Bongcheon", 신림: "Sillim", 신대방: "Sindaebang", 구로디지털단지: "Guro Digital Complex", 대림: "Daerim", 용두: "Yongdu", 신설동: "Sinseol-dong",
  신금호: "Singeumho", 금호: "Geumho", 옥수: "Oksu", 약수: "Yaksu", 청구: "Cheonggu", 행당: "Haengdang", 마장: "Majang", 답십리: "Dapsimni", 장한평: "Janghanpyeong", 광화문: "Gwanghwamun", 종로3가: "Jongno 3(sam)-ga", 서대문: "Seodaemun", 애오개: "Aeogae", 공덕: "Gongdeok", 마포: "Mapo", 여의나루: "Yeouinaru", 여의도: "Yeouido", 신길: "Singil", 영등포시장: "Yeongdeungpo Market",
  동대입구: "Dongguk Univ.", 충무로: "Chungmuro", 안국: "Anguk", 경복궁: "Gyeongbokgung", 독립문: "Dongnimmun", 압구정: "Apgujeong", 신사: "Sinsa", 잠원: "Jamwon", 고속터미널: "Express Bus Terminal", 명동: "Myeong-dong", 회현: "Hoehyeon", 서울역: "Seoul Station", 숙대입구: "Sookmyung Women's Univ.", 삼각지: "Samgakji", 신용산: "Sinyongsan", 이촌: "Ichon", 동대문: "Dongdaemun", 혜화: "Hyehwa", 한성대입구: "Hansung Univ.",
  버티고개: "Beotigogae", 한강진: "Hangangjin", 이태원: "Itaewon", 녹사평: "Noksapyeong", 효창공원앞: "Hyochang Park", 동묘앞: "Dongmyo", 창신: "Changsin", 보문: "Bomun", 안암: "Anam", 고려대: "Korea Univ.", 총신대입구: "Chongshin Univ.", 건대입구: "Konkuk Univ.", 어린이대공원: "Children's Grand Park", 청담: "Cheongdam", 강남구청: "Gangnam-gu Office", 뚝섬유원지: "Ttukseom Park", 군자: "Gunja", 종각: "Jonggak", 종로5가: "Jongno 5(o)-ga", 제기동: "Jegi-dong", 청량리: "Cheongnyangni", 서울숲: "Seoul Forest", 압구정로데오: "Apgujeongrodeo",
};
export const stnName = (k) => (typeof k === "object" ? k.name : k.replace(/\d+$/, ""));
const stn = (k) => (typeof k === "object" ? { en: "", zh: "", ja: "", ...k } : STN[k]); // 역 열쇠 또는 { name, no, en }

// ── 안내판 종류 ──
// 스크린도어 위 띠: 지난역(회색) – 이번역(크게) → 다음역(굵게)
export function paintStrip(g, w, h, { color, prev, cur, next, flip = false }) {
  g.fillStyle = "#f4f5f2"; g.fillRect(0, 0, w, h); g.strokeStyle = "rgba(0,0,0,.16)"; g.lineWidth = h * 0.02; g.strokeRect(h * 0.01, h * 0.01, w - h * 0.02, h * 0.98);
  const k = h / 100, one = (key, x, big, col, mx) => {
    const s = stn(key); if (!s) return; const n = stnName(key), y = s.sub && big ? 38 * k : 48 * k;
    numDot(g, x, y, (big ? 21 : 13) * k, s.no, col === "#1b1d20" ? color : "#a3a8a8");
    const nx = x + (big ? 28 : 18) * k, soon = !big && col === "#1b1d20", nw = ko(g, n, nx, y, (big ? 44 : soon ? 31 : 27) * k, { color: col, bold: big || soon ? 0.9 : 0.3, sp: n.length === 2 ? 0.25 : 0, max: mx * 0.56 });
    const ex = nx + nw + 5 * k, rest = mx - (ex - x); en(g, s.en, ex, y - (big ? 9 : 5) * k, (big ? 15 : 9.5) * k, { color: col, max: rest }); en(g, `${s.zh} ${s.ja}`, ex, y + (big ? 9 : 6) * k, (big ? 11.5 : 7.5) * k, { color: col, max: rest, weight: 500, cjk: true });
    if (s.sub && big) ko(g, `(${s.sub})`, nx, 78 * k, 21 * k, { color: col, bold: 0.5, max: mx * 0.5 });
  };
  if (flip) { // 열차가 보는 사람의 왼쪽으로 떠나는 승강장
    if (next) { one(next, w * 0.05, false, "#1b1d20", w * 0.215); arrow(g, w * 0.285, h * 0.48, h * 0.3, 180, "#1b1d20", 0.11); }
    one(cur, w * 0.365, true, "#1b1d20", w * 0.33); if (prev) one(prev, w * 0.74, false, "#8b9090", w * 0.25); return;
  }
  if (prev) one(prev, w * 0.055, false, "#8b9090", w * 0.25);
  one(cur, w * 0.345, true, "#1b1d20", w * 0.34);
  if (next) { arrow(g, w * 0.715, h * 0.48, h * 0.3, 0, "#1b1d20", 0.11); one(next, w * 0.775, false, "#1b1d20", w * 0.215); }
}
// 벽·기둥에 거는 알약 모양 역명판
export function paintPill(g, w, h, { color, cur }) {
  const s = stn(cur), n = stnName(cur), b = h * 0.075, dark = shadeHex(color, 0.82);
  g.fillStyle = dark; rr(g, 0, 0, w, h, h * 0.36); g.fill(); g.fillStyle = "#f6f7f4"; rr(g, b, b, w - 2 * b, h - 2 * b, h * 0.3); g.fill();
  const r = h * 0.245; g.fillStyle = dark; g.beginPath(); g.ellipse(b * 1.7 + r, h * 0.5, r, r * 1.22, 0, 0, 7); g.fill();
  en(g, s.no, b * 1.7 + r, h * 0.51, h * (s.no.length > 3 ? 0.17 : 0.24), { align: "center", color: "#fff", weight: 700 });
  const x = b * 1.7 + r * 2 + h * 0.1, cx = (x + w - b * 2) / 2, mw = w - b * 2.4 - x, two = !!s.sub;
  ko(g, n, cx + (n.length === 2 ? h * 0.07 : 0), h * (two ? 0.33 : 0.38), h * (two ? 0.34 : 0.4), { align: "center", bold: 1, sp: spaced(n), max: mw });
  if (two) ko(g, `(${s.sub})`, cx, h * 0.57, h * 0.14, { align: "center", bold: 0.5, max: mw });
  if (!s.en) return; const y = h * (two ? 0.74 : 0.7); g.font = `700 ${h * 0.155}px ${LATIN}`; const ew = Math.min(mw * 0.56, g.measureText(s.en).width); g.font = `500 ${h * 0.11}px ${CJK}`; const cw = Math.min(mw * 0.4, g.measureText(`${s.zh} ${s.ja}`).width), x0 = cx - (ew + cw + h * 0.06) / 2;
  en(g, s.en, x0, y, h * 0.155, { weight: 700, max: mw * 0.56 }); en(g, `${s.zh} ${s.ja}`, x0 + ew + h * 0.06, y, h * 0.11, { weight: 500, max: mw * 0.4, cjk: true });
}
// 역명판 양옆 띠: 이웃 역 이름
export function paintBand(g, w, h, { color, nb, left }) {
  g.fillStyle = shadeHex(color, 0.86); g.fillRect(0, 0, w, h); g.fillStyle = "rgba(255,255,255,.18)"; g.fillRect(0, 0, w, h * 0.06);
  if (!nb) return; const s = stn(nb), n = stnName(nb), cx = w * 0.5, y = h * 0.52, r = h * 0.3;
  g.font = `${h * 0.5}px ${SIGN_FONT}`; const nw = g.measureText(n).width * (n.length === 2 ? 1.3 : 1.02), x0 = cx - (r * 2 + nw + h * 2.2) / 2;
  if (left) arrow(g, x0 - h * 0.6, y, h * 0.5, 180, "#fff", 0.13);
  g.strokeStyle = "#fff"; g.lineWidth = h * 0.04; g.beginPath(); g.arc(x0 + r, y, r, 0, 7); g.stroke(); en(g, s.no, x0 + r, y + 1, r * (s.no.length > 3 ? 0.66 : 0.92), { align: "center", color: "#fff", weight: 700 });
  ko(g, n, x0 + r * 2 + h * 0.18, y, h * 0.5, { color: "#fff", bold: 0.6, sp: n.length === 2 ? 0.28 : 0 });
  const ex = x0 + r * 2 + nw + h * 0.36; en(g, s.en, ex, y - h * 0.14, h * 0.24, { color: "#fff", max: h * 2.4 }); en(g, `${s.zh} ${s.ja}`, ex, y + h * 0.17, h * 0.18, { color: "#fff", weight: 500, max: h * 2.4, cjk: true });
}
// 천장에 매단 나가는 곳 표지: 노랑 + 흰 판, dir = 화살표 각도
export function paintExit(g, w, h, { dir = 0, exits = [1], lift = false }) {
  g.fillStyle = "#17181a"; g.fillRect(0, 0, w, h); const b = h * 0.07, y = h * 0.5, W0 = w - b * 2, left = dir === 180;
  const yw = W0 * 0.46, ax = left ? b : w - b - h * 0.95; g.fillStyle = "#f3f4f1"; g.fillRect(b, b, W0, h - 2 * b);
  const X = left ? b + h * 0.95 : b; g.fillStyle = "#f7b21d"; g.fillRect(X, b, yw, h - 2 * b);
  ko(g, "나가는 곳", X + h * 0.24, y, h * 0.5, { bold: 0.8 }); en(g, "Exit", X + h * 2.55, y - h * 0.14, h * 0.24, { weight: 600 }); en(g, "出口", X + h * 2.55, y + h * 0.17, h * 0.19, { weight: 500, cjk: true });
  const q = h * 0.34, n = exits.length, x1 = X + yw + h * 0.3; exits.forEach((e, i) => { g.fillStyle = "#f7b21d"; rr(g, x1 + i * (q + h * 0.08), y - q / 2, q, q, 3); g.fill(); en(g, e, x1 + i * (q + h * 0.08) + q / 2, y + 1, q * 0.78, { align: "center", weight: 700 }); });
  ko(g, "번 출구", x1 + n * (q + h * 0.08) + h * 0.04, y, h * 0.32, { bold: 0.5 });
  if (lift) { const lx = x1 + n * (q + h * 0.08) + h * 1.5; g.strokeStyle = "#1b1d20"; g.lineWidth = h * 0.03; g.strokeRect(lx, y - h * 0.24, h * 0.5, h * 0.5); g.fillStyle = "#1b1d20"; for (const k of [0.16, 0.34]) { g.beginPath(); g.arc(lx + h * k, y - h * 0.1, h * 0.045, 0, 7); g.fill(); g.fillRect(lx + h * (k - 0.05), y - h * 0.04, h * 0.1, h * 0.22); } arrow(g, lx + h * 0.16, y - h * 0.34, h * 0.14, -90); arrow(g, lx + h * 0.34, y - h * 0.34, h * 0.14, 90); }
  arrow(g, ax + h * 0.48, y, h * 0.56, dir, "#1b1d20", 0.19);
}
// 방면 표지: (노선 동그라미) 행선지들
export function paintToward(g, w, h, { color, lineNo, to, toEn }) {
  g.fillStyle = "#17181a"; g.fillRect(0, 0, w, h); const b = h * 0.07; g.fillStyle = "#f3f4f1"; g.fillRect(b, b, w - 2 * b, h - 2 * b);
  numDot(g, b + h * 0.5, h * 0.5, h * 0.33, lineNo, color); ko(g, to, b + h * 1.02, h * 0.4, h * 0.42, { bold: 0.7, max: w - h * 1.4 }); en(g, toEn, b + h * 1.02, h * 0.75, h * 0.19, { max: w - h * 1.4 });
}
// 행선 안내 게시기(검은 화면 두 칸)
export function paintLcd(g, w, h, { color, lineNo, title, rows, route, clock }) {
  g.fillStyle = "#08090b"; g.fillRect(0, 0, w, h); const m = w * 0.5; g.fillStyle = "#15181d"; g.fillRect(m - 3, 0, 6, h);
  numDot(g, h * 0.12, h * 0.1, h * 0.06, lineNo, color); ko(g, title, h * 0.21, h * 0.105, h * 0.085, { color: "#dfe6ea", bold: 0.3, max: m * 0.5 }); ko(g, clock, m - h * 0.06, h * 0.105, h * 0.1, { align: "right", color: "#f4f6f7", bold: 0.3 });
  rows.forEach(([a, b2, hot], i) => { const y = h * (0.34 + i * 0.22); ko(g, a, h * 0.07, y, h * 0.155, { color: "#ffe14a", bold: 0.5, max: m * 0.52 }); ko(g, b2, m - h * 0.06, y, h * 0.145, { align: "right", color: hot ? "#ff5b4a" : "#f2f5f6", bold: 0.45, max: m * 0.42 }); });
  const y = h * 0.8, x0 = h * 0.1, x1 = m - h * 0.1; g.fillStyle = color; rr(g, x0, y - h * 0.02, x1 - x0, h * 0.04, h * 0.02); g.fill();
  route.forEach((r, i) => { const x = x0 + ((x1 - x0) * (i + 0.5)) / route.length; g.fillStyle = r.cur ? "#ffe14a" : "#fff"; g.beginPath(); g.arc(x, y, h * (r.cur ? 0.034 : 0.024), 0, 7); g.fill(); ko(g, r.n, x, h * 0.91, h * 0.07, { align: "center", color: r.cur ? "#ffe14a" : "#cfd6da", bold: 0.2, max: (x1 - x0) / route.length }); if (r.train) { g.fillStyle = "#ff5b4a"; rr(g, x - h * 0.05, y - h * 0.1, h * 0.1, h * 0.055, 4); g.fill(); } });
  const gr = g.createLinearGradient(m, 0, w, h); gr.addColorStop(0, "#0f4a7a"); gr.addColorStop(1, "#1f9d6b"); g.fillStyle = gr; g.fillRect(m + 4, 0, m - 4, h); // 오른쪽: 안내 영상
  ko(g, "승강장 안전문이", m * 1.5, h * 0.32, h * 0.14, { align: "center", color: "#fff", bold: 0.6 }); ko(g, "열릴 때까지 한 걸음 뒤로!", m * 1.5, h * 0.52, h * 0.13, { align: "center", color: "#fff6b0", bold: 0.6, max: m * 0.9 }); en(g, "Please step back behind the yellow line.", m * 1.5, h * 0.74, h * 0.065, { align: "center", color: "#e7f6ef", weight: 500, max: m * 0.88 });
}
// 출구 지붕 앞 이름띠
export function paintCanopy(g, w, h, { color, lineNo, cur, exit, dark }) {
  const s = stn(cur), n = stnName(cur), fg = dark ? "#f6f7f5" : "#1b1d20"; g.fillStyle = dark ? "#3a3f45" : "#eceeec"; g.fillRect(0, 0, w, h);
  g.fillStyle = dark ? "#2d3136" : "#dfe2df"; for (let i = 1; i < 6; i++) g.fillRect((w * i) / 6, 0, 2, h);
  numDot(g, h * 0.55, h * 0.38, h * 0.25, s.no, color); ko(g, `${lineNo}호선`, h * 0.55, h * 0.8, h * 0.2, { align: "center", color: fg, bold: 0.5 });
  const cx = w * 0.5; ko(g, n + (n.length > 1 ? "역" : ""), cx, h * 0.38, h * 0.48, { align: "center", color: fg, bold: 0.9, sp: n.length === 2 ? 0.18 : 0.03, max: w - h * 2.5 });
  en(g, `${s.en}   ${s.zh}   ${s.ja}`, cx, h * 0.8, h * 0.19, { align: "center", color: fg, max: w - h * 2.5 });
  g.fillStyle = "#f7b21d"; g.fillRect(w - h, 0, h, h); en(g, exit, w - h * 0.5, h * 0.44, h * 0.62, { align: "center", weight: 700 }); ko(g, "출구", w - h * 0.5, h * 0.84, h * 0.17, { align: "center", bold: 0.4 });
}
// 길가 폴 사인(세로)
export function paintPole(g, w, h, { color, lineNo, cur, exit }) {
  g.fillStyle = "#f4f5f2"; g.fillRect(0, 0, w, h); g.fillStyle = color; g.fillRect(0, 0, w, h * 0.27); numDot(g, w / 2, h * 0.1, w * 0.3, lineNo, "#fff", color); ko(g, "지하철", w / 2, h * 0.215, w * 0.24, { align: "center", color: "#fff", bold: 0.6 });
  const n = stnName(cur) + "역", f = Math.min(w * 0.5, (h * 0.42) / n.length); [...n].forEach((c, i) => ko(g, c, w / 2, h * 0.3 + f * 0.62 + i * f * 1.08, f, { align: "center", bold: 0.9 }));
  g.fillStyle = "#f7b21d"; g.fillRect(0, h * 0.82, w, h * 0.18); en(g, exit, w / 2, h * 0.915, w * 0.62, { align: "center", weight: 700 });
}
// 스크린도어 문짝(왼쪽 m = -1 / 오른쪽 m = 1): 유리 + 틀 + 주의 딱지
export function paintLeaf(g, w, h, { m, frame = "#41464c", glass = "rgba(38,52,56,.46)", trim = null, half = false, label = "" }) {
  const f = w * 0.07; g.fillStyle = glass; g.fillRect(0, 0, w, h); const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0.25, "rgba(255,255,255,0)"); gr.addColorStop(0.45, "rgba(255,255,255,.14)"); gr.addColorStop(0.6, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = frame; g.fillRect(0, 0, w, f); g.fillRect(0, h - f * 1.6, w, f * 1.6); g.fillRect(0, 0, f, h); g.fillRect(w - f, 0, f, h); g.fillStyle = "#15181b"; g.fillRect(m < 0 ? w - f * 0.35 : 0, 0, f * 0.35, h); // 맞닿는 고무
  if (trim) { g.fillStyle = trim; g.fillRect(f, f, w - 2 * f, f * 0.9); g.fillRect(m < 0 ? w - f * 1.8 : f, f, f * 0.8, h - 2 * f); }
  const y = h * (half ? 0.2 : 0.37); g.fillStyle = "#2f3438"; rr(g, f * 1.5, y, w - 3 * f, h * (half ? 0.2 : 0.1), w * 0.09); g.fill();
  const ty = y + h * (half ? 0.1 : 0.05), tr = w * 0.085, tx = f * 1.5 + tr * 1.9; g.fillStyle = "#ffc61a"; g.beginPath(); g.moveTo(tx, ty - tr); g.lineTo(tx + tr * 1.1, ty + tr * 0.9); g.lineTo(tx - tr * 1.1, ty + tr * 0.9); g.fill(); en(g, "!", tx, ty + tr * 0.25, tr * 1.5, { align: "center", weight: 800 });
  ko(g, "발빠짐 주의!", tx + tr * 1.7, ty - w * 0.03, w * 0.12, { color: "#ffc61a", bold: 0.9, max: w * 0.55 }); en(g, "Watch your step", tx + tr * 1.7, ty + w * 0.065, w * 0.052, { color: "#fff", max: w * 0.5 });
  const y2 = y + h * (half ? 0.28 : 0.125); g.fillStyle = "rgba(34,39,44,.9)"; g.fillRect(f, y2, w - 2 * f, h * (half ? 0.1 : 0.05)); const r = h * (half ? 0.034 : 0.018);
  if (m < 0) [0.18, 0.32, 0.46].forEach((k) => { g.fillStyle = "#fff"; g.beginPath(); g.arc(w * k, y2 + h * (half ? 0.05 : 0.025), r, 0, 7); g.fill(); g.strokeStyle = "#e03a2f"; g.lineWidth = r * 0.32; g.beginPath(); g.arc(w * k, y2 + h * (half ? 0.05 : 0.025), r * 0.86, 0, 7); g.moveTo(w * k - r * 0.6, y2 + h * (half ? 0.05 : 0.025) - r * 0.6); g.lineTo(w * k + r * 0.6, y2 + h * (half ? 0.05 : 0.025) + r * 0.6); g.stroke(); });
  else ko(g, "기대지 마세요", w * 0.5, y2 + h * (half ? 0.05 : 0.025), w * 0.095, { align: "center", color: "#fff", bold: 0.3 });
  const y3 = y2 + h * (half ? 0.22 : 0.1); g.strokeStyle = "#e9eef0"; g.fillStyle = "rgba(20,24,27,.55)"; g.lineWidth = w * 0.014; g.beginPath(); g.arc(w * (m < 0 ? 0.74 : 0.26), y3, w * 0.085, 0, 7); g.fill(); g.stroke(); g.fillStyle = "#e9eef0"; g.beginPath(); const ax = w * (m < 0 ? 0.74 : 0.26), a = w * 0.045; g.moveTo(ax + m * a, y3); g.lineTo(ax - m * a * 0.7, y3 - a); g.lineTo(ax - m * a * 0.7, y3 + a); g.fill();
  if (label && m > 0) en(g, label, w * 0.74, y3, w * 0.1, { align: "center", color: "#fff" });
}
// 비상문 밀대(노랑·빨강)
export function paintPush(g, w, h) { g.fillStyle = "#d92a22"; g.fillRect(0, 0, w, h); g.fillStyle = "#f7c21d"; g.fillRect(w * 0.34, 0, w * 0.66, h); ko(g, "비상문", w * 0.17, h * 0.53, h * 0.72, { align: "center", color: "#fff", bold: 0.8 }); ko(g, "비상시 미세요", w * 0.67, h * 0.53, h * 0.6, { align: "center", bold: 0.7 }); }
// 승강장 번호 표(칸-문) 모음: 6칸 × 4문
export function paintDoorNos(g, w, h) { g.fillStyle = "#c9ccca"; g.fillRect(0, 0, w, h); for (let c = 0; c < 6; c++) for (let d = 0; d < 4; d++) en(g, `${c + 1}-${d + 1}`, (w * (d + 0.5)) / 4, (h * (c + 0.52)) / 6, h * 0.11, { align: "center", weight: 700, color: "#24282b" }); }
// 전광판(빨강·초록 점 글자)
export function paintLed(g, w, h, { a, b }) { g.fillStyle = "#0b0c0d"; g.fillRect(0, 0, w, h); ko(g, a, w / 2, h * 0.3, h * 0.36, { align: "center", color: "#ff4a32", bold: 0.5, max: w * 0.9 }); ko(g, b, w / 2, h * 0.72, h * 0.36, { align: "center", color: "#4fe07a", bold: 0.5, max: w * 0.9 }); g.fillStyle = "rgba(0,0,0,.4)"; for (let i = 0; i < w; i += 5) g.fillRect(i, 0, 1.6, h); for (let i = 0; i < h; i += 5) g.fillRect(0, i, w, 1.6); }
// 노선도 판(스크린도어 고정문에 붙은 것)
export function paintMap(g, w, h, { color, lineNo, cur }) {
  g.fillStyle = "#f7f8f6"; g.fillRect(0, 0, w, h); numDot(g, w * 0.07, h * 0.08, h * 0.045, lineNo, color); ko(g, `${lineNo}호선 노선 안내`, w * 0.13, h * 0.083, h * 0.06, { bold: 0.7 }); en(g, `Line ${lineNo}`, w * 0.94, h * 0.083, h * 0.04, { align: "right" });
  const loop = lineNo === 2, N2 = ["시청", "을지로입구", "을지로3가", "을지로4가", "동대문역사문화공원", "신당", "상왕십리", "왕십리", "한양대", "뚝섬", "성수", "건대입구", "구의", "강변", "잠실나루", "잠실", "잠실새내", "종합운동장", "삼성", "선릉", "역삼", "강남", "교대", "서초", "방배", "사당", "낙성대", "서울대입구", "봉천", "신림", "신대방", "구로디지털단지", "대림", "신도림", "문래", "영등포구청", "당산", "합정", "홍대입구", "신촌", "이대", "아현", "충정로"];
  const N = loop ? N2 : lineNo === 4 ? ["진접", "당고개", "노원", "창동", "수유", "미아", "길음", "성신여대입구", "한성대입구", "혜화", "동대문", "동대문역사문화공원", "충무로", "명동", "회현", "서울역", "숙대입구", "삼각지", "신용산", "이촌", "동작", "총신대입구", "사당", "남태령", "과천", "금정", "안산", "오이도"] : ["장암", "도봉산", "노원", "태릉입구", "상봉", "면목", "사가정", "용마산", "중곡", "군자", "어린이대공원", "건대입구", "자양", "청담", "강남구청", "학동", "논현", "반포", "고속터미널", "내방", "이수", "남성", "숭실대입구", "상도", "장승배기", "보라매", "대림", "가산디지털단지", "철산", "광명사거리", "온수", "부천시청", "석남"];
  const pt = (i) => { if (loop) { const t = (i / N.length) * 4, W2 = w * 0.84, H2 = h * 0.52, x0 = w * 0.08, y0 = h * 0.27; const per = 2 * (W2 + H2), d = (i / N.length) * per; void t; if (d < W2) return [x0 + d, y0, -1]; if (d < W2 + H2) return [x0 + W2, y0 + d - W2, 2]; if (d < 2 * W2 + H2) return [x0 + W2 - (d - W2 - H2), y0 + H2, 1]; return [x0, y0 + H2 - (d - 2 * W2 - H2), 3]; } const half2 = Math.ceil(N.length / 2); return i < half2 ? [w * 0.06 + (w * 0.88 * i) / (half2 - 1), h * 0.33, -1] : [w * 0.94 - (w * 0.88 * (i - half2)) / (N.length - half2 - 1), h * 0.72, 1]; };
  g.strokeStyle = color; g.lineWidth = h * 0.02; g.lineJoin = "round"; g.beginPath(); N.forEach((_, i) => { const p = pt(i); if (i) g.lineTo(p[0], p[1]); else g.moveTo(p[0], p[1]); }); if (loop) { const p = pt(0); g.lineTo(w * 0.08, h * 0.27); g.lineTo(p[0], p[1]); } g.stroke();
  N.forEach((n, i) => { const [x, y, s] = pt(i), me = n === stnName(cur); g.fillStyle = me ? "#e33b2e" : "#fff"; g.strokeStyle = me ? "#e33b2e" : color; g.lineWidth = h * 0.006; g.beginPath(); g.arc(x, y, h * (me ? 0.02 : 0.0115), 0, 7); g.fill(); g.stroke(); g.save(); g.translate(x, y); if (s === -1) { g.rotate(-Math.PI / 3); ko(g, n, h * 0.025, 0, h * 0.032, { color: me ? "#e33b2e" : "#26292c", bold: me ? 1 : 0.2 }); } else if (s === 1) { g.rotate(Math.PI / 3); ko(g, n, h * 0.025, 0, h * 0.032, { color: me ? "#e33b2e" : "#26292c", bold: me ? 1 : 0.2 }); } else ko(g, n, s === 2 ? -h * 0.03 : h * 0.03, 0, h * 0.032, { align: s === 2 ? "right" : "left", color: me ? "#e33b2e" : "#26292c", bold: me ? 1 : 0.2 }); g.restore(); });
}
// 시간표 판
export function paintTimetable(g, w, h, { color, cur, to }) {
  g.fillStyle = "#fbfbf9"; g.fillRect(0, 0, w, h); g.fillStyle = color; g.fillRect(0, 0, w, h * 0.1); ko(g, `${stnName(cur)}역 열차 시각표`, w / 2, h * 0.053, h * 0.05, { align: "center", color: "#fff", bold: 0.7 }); ko(g, `${to} 방면`, w / 2, h * 0.135, h * 0.032, { align: "center", bold: 0.5, max: w * 0.9 });
  for (let r = 0; r < 20; r++) { const y = h * (0.185 + r * 0.039); g.fillStyle = r % 2 ? "#eef2ee" : "#fff"; g.fillRect(w * 0.05, y - h * 0.018, w * 0.9, h * 0.037); en(g, String((r + 5) % 24 || 24).padStart(2, "0"), w * 0.1, y, h * 0.028, { align: "center", weight: 700, color }); const n = r > 2 && r < 5 || r > 12 && r < 15 ? 11 : 8; for (let i = 0; i < n; i++) en(g, String(Math.floor((60 * i) / n + ((r * 7) % 5))).padStart(2, "0"), w * (0.18 + (0.76 * i) / 11), y, h * 0.022, { align: "center", weight: 500, color: "#3a3f43" }); }
}
// 광고 등판(게임 속 이야기로 만든 것)
export function paintPoster(g, w, h, k) {
  const P = [["#ffd6a0", "#ff7b54", "서울숲 나들이", "이번 주말엔 숲으로!", "tree"], ["#a9d8ff", "#1f6fd1", "한강에서 만나요", "자전거 타기 좋은 날", "river"], ["#ffe066", "#e8590c", "이로이 Maker", "우리 동네를 만들자", "town"], ["#d3c4ff", "#6741d9", "N서울타워의 밤", "반짝이는 서울 야경", "tower"]][k % 4];
  const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, P[0]); gr.addColorStop(1, P[1]); g.fillStyle = gr; g.fillRect(0, 0, w, h); const B = h * 0.96;
  if (P[4] === "tree") { for (let i = 0; i < 7; i++) { const x = w * (0.08 + i * 0.14), s = h * (0.2 + ((i * 37) % 10) / 60); g.fillStyle = "#6b4a2b"; g.fillRect(x - 4, B - s, 8, s); g.fillStyle = ["#3f8f4f", "#58a85c", "#e9a23b"][i % 3]; g.beginPath(); g.arc(x, B - s, s * 0.52, 0, 7); g.fill(); } }
  if (P[4] === "river") { g.fillStyle = "#2b8be0"; g.fillRect(0, h * 0.72, w, h * 0.28); g.strokeStyle = "#fff"; g.lineWidth = h * 0.02; g.beginPath(); for (let i = 0; i < 6; i++) { g.moveTo((w * i) / 6, h * 0.72); g.quadraticCurveTo((w * (i + 0.5)) / 6, h * 0.55, (w * (i + 1)) / 6, h * 0.72); } g.stroke(); g.fillStyle = "#e9eef2"; g.fillRect(0, h * 0.7, w, h * 0.03); }
  if (P[4] === "town") { for (let i = 0; i < 9; i++) { const hh = h * (0.2 + ((i * 53) % 17) / 60); g.fillStyle = ["#fff4e0", "#f9c784", "#e3f2fd", "#d8f3dc"][i % 4]; g.fillRect(w * (0.03 + i * 0.108), B - hh, w * 0.095, hh); g.fillStyle = "rgba(40,60,90,.5)"; for (let r = 0; r < 5; r++) for (let c = 0; c < 2; c++) if (r * h * 0.06 + h * 0.03 < hh - h * 0.05) g.fillRect(w * (0.042 + i * 0.108 + c * 0.038), B - hh + h * (0.03 + r * 0.06), w * 0.022, h * 0.032); } }
  if (P[4] === "tower") { g.fillStyle = "#2b1f5c"; g.beginPath(); g.moveTo(0, h); g.quadraticCurveTo(w / 2, h * 0.45, w, h); g.fill(); g.fillStyle = "#efeaff"; g.fillRect(w / 2 - h * 0.018, h * 0.3, h * 0.036, h * 0.44); rr(g, w / 2 - h * 0.07, h * 0.42, h * 0.14, h * 0.09, 8); g.fill(); g.fillRect(w / 2 - 2, h * 0.16, 4, h * 0.15); g.fillStyle = "#fff"; for (let i = 0; i < 40; i++) g.fillRect((i * 97) % w, (i * 61) % (h * 0.5), 3, 3); }
  ko(g, P[2], w / 2, h * 0.14, h * 0.14, { align: "center", color: k % 4 === 3 ? "#fff" : "#1b2733", bold: 1, max: w * 0.9 }); ko(g, P[3], w / 2, h * 0.27, h * 0.07, { align: "center", color: k % 4 === 3 ? "#efe9ff" : "#2d3b48", bold: 0.4 });
}
export function shadeHex(hex, k) { const c = new THREE.Color(hex); return `rgb(${[c.r, c.g, c.b].map((v) => Math.round(Math.pow(v, 1 / 2.2) * 255 * k)).join(",")})`; }
