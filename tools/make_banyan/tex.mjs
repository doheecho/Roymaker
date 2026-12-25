// 무늬 그림(SVG → WebP). 이름마다 { data, t: [가로, 세로] raw, cells }
import sharp from "sharp";
let seed = 11; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const svg = (w, h, b) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`;
const r = (x, y, w, h, f, e = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${f}" ${e}/>`;
const t = (s, x, y, z, f = "#fff", e = "") => `<text x="${x}" y="${y}" font-size="${z}" fill="${f}" text-anchor="middle" dominant-baseline="central" font-family="Noto Sans CJK KR, sans-serif" ${e}>${s}</text>`;
const speck = (w, h, n, c, o, z = 3) => Array.from({ length: n }, () => r((R() * w).toFixed(1), (R() * h).toFixed(1), (1 + R() * z).toFixed(1), (1 + R() * z).toFixed(1), c[(R() * c.length) | 0], `opacity="${o}"`)).join("");
const pick = (a) => a[(R() * a.length) | 0];
const blocks = (W, H, rows, cols, base, cs, gap = 1.5, off = 0.5) => { const h = H / rows, w = W / cols, g = [r(0, 0, W, H, base)]; for (let j = 0; j < rows; j++) for (let i = -1; i <= cols; i++) { const x = i * w + (j % 2) * w * off; g.push(r(x + gap / 2, j * h + gap / 2, w - gap, h - gap, cs[(((i + cols) % cols) * 7 + j * 5 + ((i + cols) % cols) * j) % cs.length])); } return g.join(""); };
function tower() { // 4개 층 × 14칸
  const W = 1024, H = 1024, g = [r(0, 0, W, H, "#2a4a6a")], n = 14, f = H / 4;
  for (let j = 0; j < 4; j++) { const y = j * f; g.push(r(0, y, W, 34, "#15212d"));
    for (let i = 0; i < n; i++) { const w = W / n, x = i * w, c = pick(["#4a7fae", "#5288b8", "#4679a6", "#5a90bf"]); g.push(r(x + 1.5, y + 36, w - 3, 78, c), r(x + 1.5, y + 117, w - 3, f - 119, pick(["#5b93c2", "#548bbb", "#659dc9"])));
      if (R() < 0.3) g.push(r(x + 8, y + 122, w * 0.42, f - 130, pick(["#1c2e40", "#2c4258", "#8fb3cc"])), r(x + 8, y + 122, w * 0.42, 3, "#0f1b26")); if (R() < 0.22) g.push(r(x + 3, y + 124, w - 6, f - 132, "#c9d3d6", 'opacity="0.35"')); } }
  g.push(`<defs><linearGradient id="a" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".13"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".13"/></linearGradient></defs>` + r(0, 0, W, H, "url(#a)"));
  return svg(W, H, g.join(""));
}
function curtain(a, b, mull, W = 512, H = 512, n = 6, m = 4) { const g = [r(0, 0, W, H, a)], w = W / n, h = H / m; for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { g.push(r(i * w + 2, j * h + 2, w - 4, h - 4, pick(b))); if (R() < 0.16) g.push(`<rect x="${i * w + 8}" y="${j * h + 12}" width="${w - 16}" height="${h - 24}" fill="${pick(["#22333d", "#7ea3b0"])}" stroke="#cfd6d8" stroke-width="3"/>`); } for (let j = 0; j <= m; j++) g.push(r(0, j * h - 2, W, 4, mull)); for (let i = 0; i <= n; i++) g.push(r(i * w - 1, 0, 2.5, H, mull)); return svg(W, H, g.join("")); }
// 페스타 북동쪽(수영장 쪽) 정면: 폭 68 × 높이 21 raw
function festaN() {
  const W = 2048, H = 640, X = (u) => ((u + 34) / 68) * W, Y = (y) => H - ((y + 4.7) / 21.2) * H, g = [];
  g.push(blocks(W, H, 26, 30, "#b9b2a6", ["#ddd8cd", "#d7d1c5", "#e1dcd2", "#d9d3c8"], 1.6));
  const win = (u, y0, y1, w, arch, n = 4) => { const x = X(u - w / 2), a = X(u + w / 2), W1 = a - x, t0 = Y(y1), b0 = Y(y0), rr = arch ? W1 * (arch === 2 ? 0.5 : 0.16) : 0; const d = `M${x} ${b0}V${t0 + rr}${arch ? `Q${x} ${arch === 2 ? t0 - rr * 0.1 : t0} ${x + W1 / 2} ${t0 - (arch === 2 ? rr * 0.1 : rr * 0.5)}Q${a} ${arch === 2 ? t0 - rr * 0.1 : t0} ${a} ${t0 + rr}` : `H${a}`}V${b0}Z`; g.push(`<path d="${d}" fill="#4c8a99" stroke="#f0ece3" stroke-width="7"/>`); for (let i = 1; i < n; i++) g.push(r(x + (W1 * i) / n - 2, t0 + 3, 4, b0 - t0 - 3, "#e6ece9")); for (let i = 1; i < 3; i++) g.push(r(x, t0 + ((b0 - t0) * i) / 3, W1, 3.5, "#e6ece9")); g.push(r(x + 5, t0 + rr, W1 * 0.3, b0 - t0 - rr, "#bfe3e6", 'opacity="0.25"')); };
  // 정면에서 왼쪽 = 남동(u +), 그래서 그림은 u를 뒤집어 붙인다
  for (const u of [-32, -26, -19.5, -13, -6.5, 0, 6.5, 13, 21, 27]) { if (u === -13) win(u, 6.6, 13.6, 5.2, 2, 5); else win(u, 6.8, 11.2, [-32, 6.5].includes(u) ? 1.8 : 4.4, 1, [-32, 6.5].includes(u) ? 2 : 4); }
  for (const u of [-29.4, -22.6, -9.8, -16.2, 3.2]) win(u, 6.8, 10.8, 1.2, 0, 2);
  for (const u of [-26, -19.5, -13, -6.5]) win(u, 0.6, 4.6, 5, 0, 4); win(-31, 0.6, 4.6, 2, 0, 2); g.push(r(X(-0.2), Y(4.8), X(2.4) - X(-0.2), Y(-4.7) - Y(4.8), "#33302b")); for (const u of [8, 13, 18, 23, 28]) { g.push(r(X(u) - 16, Y(3.2), 32, 30, "#2f3e42"), r(X(u) - 19, Y(3.2) - 4, 38, 4, "#efeae0")); }
  for (const u of [-28, -20, -8, 5, 14]) g.push(r(X(u), Y(-1.4), 44, Y(-4.6) - Y(-1.4), "#5f7f88"));
  for (const y of [5.6, 12.9, -0.4]) g.push(r(0, Y(y) - 7, W, 12, "#efeae0"), r(0, Y(y) + 5, W, 4, "#9d968a"));
  for (let x = 0; x < W; x += 34) g.push(r(x, Y(16), 7, Y(13.6) - Y(16), "#c3bcaf")); g.push(r(0, 0, W, 12, "#f1ede4"));
  return svg(W, H, g.join(""));
}
function festaS() { // 남서(고리 길 쪽): 폭 68 × 높이 16.5
  const W = 2048, H = 512, X = (u) => ((u + 34) / 68) * W, Y = (y) => H - (y / 16.5) * H, g = [blocks(W, H, 20, 30, "#b5aea2", ["#d9d3c8", "#d3cdc1", "#ded8cd", "#d6d0c4"], 1.6)];
  for (const u of [-28, -20, -12, -4, 4, 12]) { g.push(r(X(u - 2.9), Y(11.4), X(5.8) - X(0), Y(6.8) - Y(11.4), "#23272c"), r(X(u - 2.4), Y(10.8), X(4.8) - X(0), Y(7) - Y(10.8), "#56798a"), r(X(u - 2.9), Y(5.4), X(5.8) - X(0), Y(0) - Y(5.4), "#2c3338"), r(X(u - 2.4), Y(5), X(4.8) - X(0), Y(0) - Y(5), "#6d8a94"), r(X(u - 4.3), Y(12.2), 16, H, "#c9c2b6")); }
  for (const u of [18, 21.5, 28]) g.push(r(X(u) - 20, Y(9.8), 40, 50, "#3c5560"), r(X(u) - 24, Y(9.8) - 4, 48, 5, "#efeae0")); g.push(r(X(20), Y(5), 110, Y(0) - Y(5), "#6a5432"), r(X(20) + 52, Y(5), 5, 200, "#c9a35a"));
  for (const y of [6.1, 12.6]) g.push(r(0, Y(y) - 7, W, 12, "#efeae0"), r(0, Y(y) + 5, W, 4, "#9d968a")); for (let x = 0; x < W; x += 34) g.push(r(x, Y(15.6), 7, 52, "#bfb8ab"));
  return svg(W, H, g.join(""));
}
const line = (x, y, w, h) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="none" stroke="#f4f4ee" stroke-width="4"/>`;
function courts() { // 102 × 64: 왼쪽 테니스 두 면, 오른쪽 멀티코트
  const g = [r(0, 0, 1632, 1024, "#4d8f63")], red = "#c4604a";
  for (const y of [60, 540]) { g.push(r(40, y, 700, 420, red), line(100, y + 60, 580, 300), line(100, y + 95, 580, 230), line(230, y + 95, 320, 230), r(230, y + 208, 320, 4, "#f4f4ee"), r(386, y + 40, 8, 340, "#222"), r(384, y + 40, 4, 340, "#fff")); }
  g.push(r(800, 20, 812, 984, "#c9584f")); for (const y of [60, 540]) { g.push(r(850, y, 712, 424, "#5fa06f"), line(870, y + 16, 672, 392), r(1204, y + 16, 4, 392, "#f4f4ee"), `<circle cx="1206" cy="${y + 212}" r="48" fill="${red}" stroke="#f4f4ee" stroke-width="4"/>`); for (const [x, s] of [[870, 1], [1542, -1]]) g.push(`<rect x="${s > 0 ? x : x - 140}" y="${y + 142}" width="140" height="140" fill="${red}" stroke="#f4f4ee" stroke-width="4"/>`, `<path d="M${x} ${y + 40}h${40 * s}a172 172 0 0 ${s > 0 ? 1 : 0} 0 344h${-40 * s}" fill="none" stroke="#f4f4ee" stroke-width="4"/>`); }
  return svg(1632, 1024, g.join(""));
}
function pool() { const g = [r(0, 0, 512, 1024, "#2ba4df")]; for (let i = 0; i < 700; i++) { const x = R() * 512, y = R() * 1024; g.push(`<path d="M${x} ${y}q${6 + R() * 10} ${-5 + R() * 10} ${14 + R() * 16} ${-4 + R() * 8}" stroke="${pick(["#7fd3f2", "#a9e4f7", "#1b8fd0"])}" stroke-width="2" fill="none" opacity="0.5"/>`); } for (const d of ["M0 160Q300 260 512 90", "M120 0Q200 420 512 560", "M0 620Q260 480 420 1024", "M0 860Q300 760 512 800", "M260 0Q160 260 0 360"]) g.push(`<path d="${d}" stroke="#1d6f96" stroke-width="5" fill="none" opacity="0.8"/>`); return svg(512, 1024, g.join("")); }
function atlas() {
  const W = 2048, H = 1024, g = [], c = {}, cell = (k, x, y, w, h, b) => { c[k] = [x / W, y / H, (x + w) / W, (y + h) / H]; g.push(`<svg x="${x}" y="${y}" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${b}</svg>`); };
  const serif = 'font-family="DejaVu Serif, Liberation Serif, serif" font-weight="600"';
  const s = (q, x, y, z, f, e = "") => `<text x="${x}" y="${y}" font-size="${z}" fill="${f}" text-anchor="middle" dominant-baseline="central" ${serif} ${e}>${q}</text>`;
  cell("banyan", 0, 0, 1400, 180, s("BANYAN TREE", 700, 95, 150, "#ffffff", 'textLength="1340"'));
  cell("gate", 0, 190, 1400, 240, s("BANYAN TREE", 700, 80, 120, "#eef0ee", 'textLength="1050"') + s("CLUB &amp; SPA SEOUL", 700, 185, 78, "#eef0ee", 'textLength="1050"'));
  cell("hotel", 0, 440, 560, 130, s("HOTEL", 280, 68, 110, "#3a3d42")); cell("club", 580, 440, 480, 130, s("CLUB", 240, 68, 110, "#3a3d42"));
  cell("golf", 0, 580, 900, 130, s("GOLF RANGE", 450, 68, 108, "#3a2f2c", 'textLength="860"'));
  cell("oasis", 0, 720, 1000, 280, `<text x="500" y="140" font-size="190" fill="#3b2f28" text-anchor="middle" dominant-baseline="central" font-family="DejaVu Serif, serif" font-style="italic" textLength="900">The Oasis</text>`);
  cell("park", 1080, 440, 960, 110, t("OUT", 120, 56, 78) + t("PARKING", 500, 56, 78) + t("IN", 860, 56, 78));
  cell("ev", 1080, 560, 200, 110, t("EV", 100, 56, 92)); cell("arrow", 1300, 560, 120, 300, `<path d="M52 300V110H20L60 10L100 110H68V300z" fill="#fff"/>`);
  cell("board", 1440, 560, 300, 440, r(0, 0, 300, 440, "#2d3136") + t("반얀트리", 150, 70, 46, "#e6dcc4") + t("클럽 앤 스파 서울", 150, 120, 26, "#e6dcc4") + ["호텔 · 로비", "클럽동 · 스파", "페스타 · 골프연습장", "오아시스 수영장", "테니스 · 농구장"].map((q, i) => t(q, 150, 190 + i * 46, 26, "#fff")).join(""));
  cell("walk", 1760, 560, 160, 440, r(0, 0, 160, 440, "#4a4f55") + t("한양", 80, 300, 40) + t("도성길", 80, 350, 40) + `<path d="M50 180V110a30 30 0 0 1 60 0V180" fill="none" stroke="#fff" stroke-width="14"/>`);
  cell("white", 1450, 0, 40, 40, r(0, 0, 40, 40, "#fff")); cell("screen", 1450, 60, 500, 300, r(0, 0, 500, 300, "#bfd3bd") + t("오아시스", 250, 130, 74, "#2f5d45", 'font-weight="700"') + t("THE OASIS", 250, 205, 34, "#2f5d45"));
  return [svg(W, H, g.join("")), c];
}
const setts = svg(512, 512, blocks(512, 512, 26, 20, "#6c6d6f", ["#9a9b9d", "#8d8f92", "#a5a6a7", "#94969a", "#83868a", "#9fa09f", "#8a8b8e"], 3));
const D = {
  tower: [tower(), [43, 22.6], 90], crown: [curtain("#274b6d", ["#5b95c4", "#4f88b8", "#6aa3cf"], "#c7d2d8", 512, 512, 8, 5), [25, 13]], club: [curtain("#20303c", ["#3e6f93", "#356484", "#4a7ea3", "#2c5470", "#5a8bab"], "#1b262e", 512, 512, 8, 4), [17, 17]], dark: [curtain("#141b22", ["#22303b", "#1b2731", "#2c3d49"], "#59646b", 512, 256, 8, 1), [20, 5]],
  conc: [svg(512, 512, r(0, 0, 512, 512, "#bdbbb4") + Array.from({ length: 8 }, (_, i) => r((i % 2) * 256, ((i / 2) | 0) * 128, 256, 128, ["#c2c0b9", "#b6b4ad", "#bbb9b2"][i % 3])).join("") + speck(512, 512, 1400, ["#8f8d87", "#d6d4ce"], 0.35) + [0, 128, 256, 384].map((q) => r(0, q, 512, 3, "#85837d")).join("") + r(0, 0, 3, 512, "#85837d") + r(256, 0, 3, 512, "#85837d")), [9, 12]],
  fin: [svg(256, 512, r(0, 0, 256, 512, "#8e9192") + [0, 128, 256, 384].map((q, i) => r(0, q, 256, 126, ["#a0a2a2", "#959898", "#9b9d9d", "#8f9393"][i])).join("") + speck(256, 512, 1600, ["#74787a", "#b9bbba"], 0.4) + [0, 128, 256, 384].map((q) => r(0, q, 256, 3, "#686c6e")).join("")), [5, 14]],
  stoneG: [svg(512, 512, blocks(512, 512, 22, 6, "#4b4e50", ["#74787a", "#696d6f", "#7c8081", "#626668", "#6f7375"], 1.6, 0.4) + speck(512, 512, 900, ["#54585a", "#8d9091"], 0.3)), [15, 14]],
  stoneB: [svg(512, 512, blocks(512, 512, 8, 4, "#b19f85", ["#d9c8ac", "#d2c0a3", "#dfcfb5", "#ceba9b"], 2) + speck(512, 512, 1500, ["#bba888", "#e8dcc6"], 0.35)), [14, 11]],
  rubble: [svg(512, 256, r(0, 0, 512, 256, "#55534d") + Array.from({ length: 60 }, (_, i) => { const x = (i % 12) * 43 + ((i / 12) | 0) % 2 * 20, y = ((i / 12) | 0) * 51; return `<rect x="${x + 2}" y="${y + 2}" width="${38 + R() * 5}" height="${45 + R() * 5}" rx="9" fill="${pick(["#a7a297", "#b7b2a6", "#918d83", "#c2bcae", "#9d978b"])}"/>`; }).join("")), [12, 6]],
  ledge: [svg(512, 512, blocks(512, 512, 34, 7, "#8f8777", ["#d5cebf", "#c8c0b0", "#dcd6c8", "#bfb6a5", "#cfc7b7"], 2, 0.37)), [11, 9]],
  setts: [setts, [6.5, 6.5]], paver: [svg(512, 512, blocks(512, 512, 16, 8, "#97928a", ["#c3beb5", "#bbb6ad", "#cac5bc", "#b7b2a9", "#c0bbb2"], 1.5) + [[64, 64], [320, 160], [192, 320], [448, 384], [64, 448], [256, 32]].map(([x, y]) => r(x, y, 62, 62, "#6d6c6b")).join("")), [10, 10]],
  walk: [svg(512, 512, blocks(512, 512, 12, 5, "#8c8a86", ["#bcbab5", "#adaba7", "#c6c4bf", "#99989a", "#b5b3ae"], 2)), [6, 6]], asphalt: [svg(256, 256, r(0, 0, 256, 256, "#77736f") + speck(256, 256, 2600, ["#8b8783", "#64605d", "#95918c"], 0.45)), [9, 9]],
  deck: [svg(512, 512, blocks(512, 512, 8, 8, "#c3b59b", ["#e4d9c3", "#dccfb6", "#e9dfcb", "#d8caaf"], 2, 0) + speck(512, 512, 700, ["#cbbd9f"], 0.3)), [14, 14]], flag: [svg(512, 512, r(0, 0, 512, 512, "#6f8b45") + Array.from({ length: 49 }, (_, i) => `<rect x="${(i % 7) * 73 + R() * 8}" y="${((i / 7) | 0) * 73 + R() * 8}" width="${50 + R() * 14}" height="${50 + R() * 14}" fill="${pick(["#cfc6b4", "#c2b8a5", "#d8d0c0"])}" transform="rotate(${-6 + R() * 12} ${(i % 7) * 73 + 30} ${((i / 7) | 0) * 73 + 30})"/>`).join("")), [14, 14]],
  grass: [svg(256, 256, r(0, 0, 256, 256, "#6d8f42") + speck(256, 256, 3000, ["#7ea14c", "#5b7c37", "#8caf58", "#527031"], 0.6)), [10, 10]], earth: [svg(256, 256, r(0, 0, 256, 256, "#4f6a34") + speck(256, 256, 3000, ["#3f562a", "#6b7f41", "#7a6a48", "#38502a"], 0.65, 4)), [12, 12]],
  leaf: [svg(256, 256, r(0, 0, 256, 256, "#8f8f8f") + Array.from({ length: 1500 }, () => `<ellipse cx="${R() * 256}" cy="${R() * 256}" rx="${3 + R() * 6}" ry="${2 + R() * 4}" fill="${pick(["#ffffff", "#d9d9d9", "#6b6b6b", "#b5b5b5", "#4c4c4c"])}" opacity="0.7" transform="rotate(${R() * 180} ${R() * 256} ${R() * 256})"/>`).join("")), [4, 4]],
  turf: [svg(512, 512, [0, 1, 2, 3].flatMap((j) => [0, 1, 2, 3].map((i) => r(i * 128, j * 128, 128, 128, (i + j) % 2 ? "#8db53a" : "#a5c94a"))).join("") + speck(512, 512, 2500, ["#7ba033", "#b9d95e"], 0.4)), [32, 32]], pool: [pool(), [28, 60]], courts: [courts(), [102, 64], 90],
  net: [svg(256, 256, Array.from({ length: 16 }, (_, i) => r(i * 16, 0, 2.2, 256, "#1f8a74") + r(0, i * 16, 256, 2.2, "#1f8a74")).join("") + r(0, 0, 256, 256, "#35a98f", 'opacity="0.3"')), [10, 10]], festaN: [festaN(), [68, 21.2], 90], festaS: [festaS(), [68, 16.5], 88],
};
export async function textures() {
  const out = {}, [a, cells] = atlas(); D.sign = [a, [1, 1], 92];
  for (const [k, [s, t2, q]] of Object.entries(D)) if (typeof s !== "string" || !s.startsWith("<svg")) throw new Error("그림 오류 " + k + typeof s); else out[k] = { data: await sharp(Buffer.from(s)).webp({ quality: q || 80, alphaQuality: 90 }).toBuffer(), t: t2, cells: k === "sign" ? cells : null };
  return out;
}
