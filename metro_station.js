// ── 🚉 지하철 지상 고가역 (metro_station.js) ── railway.js가 부른다
// 실제 역 사진(성수·뚝섬·건대입구·구의·강변·잠실나루·당산·동작·자양·용답·신답·한양대)을 보고 역마다 재료·색·지붕·스크린도어를 다르게 만든다.
// 좌표 (s, q, h): s = 선로를 따라간 거리(역 가운데 0), q = 선로 한가운데에서 승강장 바깥쪽으로(+), h = 승강장 바닥 윗면에서 위로. 단위 raw(실제 1m ≈ 1.463)
// 겉모습(뼈대·벽·지붕·대합실)은 바로 만들고, 속(스크린도어·안내판·의자)은 가까이 갔을 때 한 번 만든다.
import * as THREE from "three";
import * as SG from "./metro_signs.js?v=20270317a";

const M = 1.463, TRACK = 2.9, CLEAR = 2.48, Q0 = TRACK + CLEAR, CAR = 20.52 * M, DOORS = [-7.2, -2.4, 2.4, 7.2].map((v) => v * M), HALF_DOOR = 1.32; // 문 반폭
export const METRO_CARS = 6;

// ── 역마다 다른 점 ──
// frame 기둥·지붕틀 색, sheet 지붕 안쪽 골강판, sky 채광띠(흰·하늘색), tile [타일, 줄눈], win 창틀, psd full|half, ext 바깥벽, conc 대합실 벽돌/타일, exit 출구 지붕 모양, floor 바닥
const S0 = { frame: 0xc3c8ae, sheet: 0x55605b, sky: "#f4f6f2", tile: ["#dfe8d5", "#5d665c"], win: 0xc9ced0, psd: "full", head: 0xf0f1ee, line: "bottom", roof: "gable", ext: 0xc9c5ba, conc: "brick", exit: "box", floor: "terrazzo", trim: 0x6fae86, post: "round", louver: 0x75604f, pdark: 0x565d65 };
const STYLE = {
  한양대: { ...S0, roof: "flat", frame: 0xd9dcdc, tile: ["#e9dfb8", "#8b8268"], conc: null, post: "panel", exit: "glass", ext: 0xd6d3ca },
  뚝섬: { ...S0, tile: ["#cfe0c8", "#8fa08a"], win: 0x6a5140, floor: "brickpave", ext: "brick", exit: "box", trim: 0x8cc49a },
  성수: { ...S0, frame: 0x2f5b49, sheet: 0x2b3a35, tile: ["#d9d6cb", "#8c897f"], win: 0x3c4a45, psd: "full", head: 0xaeb4b6, ext: "concrete", exit: "vault", trim: 0x2f6b50, jacket: 2.9 },
  건대입구: { ...S0, tile: ["#c6dcb9", "#9db592"], tileBig: true, psd: "half", jacket: 0 },
  구의: { ...S0, tile: ["#e3ead9", "#3f4742"], jacket: 0.5 },
  강변: { ...S0, frame: 0xd5d8cf, tile: ["#f3f4f0", "#8a8f8c"], psd: "half", ext: "orange", conc: "orange", exit: "glass", jacket: 0.5, trim: 0xb5652b },
  잠실나루: { ...S0, tile: ["#e6d3a0", "#8d7c55"], jacket: 0.5 },
  용답: { ...S0, frame: 0xe4e0cc, sheet: 0x5b4b3a, tile: ["#f4f5f3", "#d5d8d5"], lattice: true, conc: null, floor: "grey", exit: "glass" },
  신답: { ...S0, frame: 0xcfd4d6, sheet: 0x6a747a, sky: "#5cc7dc", tile: ["#efe9d8", "#cdc6b2"], conc: null, floor: "stone", tube: true, exit: "glass", trim: 0x7fc4cf },
  당산: { ...S0, frame: 0xa6c1a8, sheet: 0x3a4143, tile: ["#dfe4da", "#9aa097"], floor: "mosaic", jacket: 0, louver: 0xb9b6a4 },
  동작: { ...S0, frame: 0x8f8881, sheet: 0x4a4744, tile: ["#e8eaea", "#b9bdbd"], tileBig: true, floor: "slate", head: 0xdfe5df, trim: 0x00a5de, exit: "glass", conc: null },
  자양: { ...S0, roof: "arch", frame: 0x2c8f92, sheet: 0x2f7f84, tile: ["#8fd1c4", "#5aa79a"], pdark: 0xe9ecec, head: 0xf3f4f2, line: "top", floor: "terrazzo", ext: "tealglass", conc: null, exit: "vault", trim: 0x2c8f92, leaf: "rgba(40,110,112,.45)", lattice: true, bigcol: 0x4fa98b },
};
// 이웃 역과 방면(가는 쪽 방향 v = [동, 남])
const N = (k, v, to, toEn) => ({ k, v, to, toEn });
const WEST2 = ["왕십리 · 을지로3가 · 시청", "Wangsimni · Euljiro 3(sam)-ga · City Hall"], EAST2 = ["잠실 · 삼성 · 강남", "Jamsil · Samseong · Gangnam"];
const LINKS = {
  한양대: [N("왕십리2", [-1, -1], "왕십리 · 을지로3가 · 시청", WEST2[1]), N("뚝섬", [0.3, 1], "성수 · 잠실 · 강남", "Seongsu · Jamsil · Gangnam")],
  뚝섬: [N("한양대", [-0.3, -1], ...WEST2), N("성수", [1, 0.4], "성수 · 잠실 · 강남", "Seongsu · Jamsil · Gangnam")],
  성수: [N("뚝섬", [-1, -0.4], ...WEST2), N("건대입구2", [1, 0.4], ...EAST2)], 건대입구: [N("성수", [-1, -0.4], ...WEST2), N("구의", [1, 0.2], ...EAST2)],
  구의: [N("건대입구2", [-1, -0.2], ...WEST2), N("강변", [1, 0.3], ...EAST2)], 강변: [N("구의", [-1, -0.3], ...WEST2), N("잠실나루", [0.45, 1], ...EAST2)], 잠실나루: [N("강변", [-0.45, -1], ...WEST2), N("잠실2", [0.6, 1], ...EAST2)],
  성수지선: [N("용답", [-0.3, -1], "용답 · 신답 · 신설동", "Yongdap · Sindap · Sinseol-dong")],
  용답: [N("신답", [-0.4, -1], "신답 · 용두 · 신설동", "Sindap · Yongdu · Sinseol-dong"), N("성수", [0.3, 1], "성수", "Seongsu")], 신답: [N("용두", [-0.5, -1], "용두 · 신설동", "Yongdu · Sinseol-dong"), N("용답", [0.4, 1], "용답 · 성수", "Yongdap · Seongsu")],
  당산: [N("합정2", [0.3, -1], "합정 · 홍대입구 · 시청", "Hapjeong · Hongik Univ. · City Hall"), N("영등포구청2", [-0.3, 1], "영등포구청 · 신도림 · 사당", "Yeongdeungpo-gu Office · Sindorim · Sadang")],
  동작: [N("이촌4", [0, -1], "이촌 · 서울역 · 진접", "Ichon · Seoul Station · Jinjeop"), N("총신대입구", [0, 1], "총신대입구 · 사당 · 오이도", "Chongshin Univ. · Sadang · Oido")],
  자양: [N("건대입구7", [0, -1], "군자 · 상봉 · 장암", "Gunja · Sangbong · Jangam"), N("청담", [0, 1], "강남구청 · 고속터미널 · 석남", "Gangnam-gu Office · Express Bus Terminal · Seongnam")],
};
const SELF = { 건대입구: "건대입구2" };

// ── 재료 무늬(모두 코드로 그린다) ──
const rnd = (s) => () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
const grain = (g, w, h, n, a, seed = 7) => { const r = rnd(seed); for (let i = 0; i < n; i++) { g.fillStyle = r() < 0.5 ? `rgba(0,0,0,${a * r()})` : `rgba(255,255,255,${a * r()})`; const s = 1 + r() * 2.4; g.fillRect(r() * w, r() * h, s, s); } };
const TEX = {
  terrazzo: [[5.4, 5.4], 1024, (g, w, h) => { const r = rnd(3); g.fillStyle = "#b9b3a6"; g.fillRect(0, 0, w, h); const n = 6, c = w / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const v = r() * 14 - 7; g.fillStyle = `rgb(${186 + v},${180 + v},${167 + v})`; g.fillRect(i * c, j * c, c, c); } grain(g, w, h, 26000, 0.3, 11); g.fillStyle = "rgba(90,84,74,.55)"; for (let i = 0; i < n; i++) { g.fillRect(i * c, 0, 2, h); g.fillRect(0, i * c, w, 2); } }, 0.42],
  grey: [[5.4, 5.4], 1024, (g, w, h) => { const r = rnd(5); const n = 6, c = w / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const v = r() * 18 - 9; g.fillStyle = `rgb(${160 + v},${164 + v},${170 + v})`; g.fillRect(i * c, j * c, c, c); } grain(g, w, h, 16000, 0.18, 21); g.fillStyle = "rgba(70,74,80,.6)"; for (let i = 0; i < n; i++) { g.fillRect(i * c, 0, 2, h); g.fillRect(0, i * c, w, 2); } }, 0.35],
  stone: [[5.2, 5.2], 1024, (g, w, h) => { const r = rnd(9); const n = 4, c = w / n; for (let j = 0; j < n * 2; j++) for (let i = -1; i < n; i++) { const v = r() * 16 - 8; g.fillStyle = `rgb(${142 + v},${137 + v},${130 + v})`; g.fillRect(i * c + (j % 2 ? c / 2 : 0), (j * c) / 2, c - 2, c / 2 - 2); } grain(g, w, h, 20000, 0.22, 4); }, 0.8],
  brickpave: [[2.9, 2.9], 1024, (g, w, h) => { const r = rnd(8); g.fillStyle = "#8f877b"; g.fillRect(0, 0, w, h); const n = 8, c = w / n; for (let j = 0; j < n * 2; j++) for (let i = -1; i < n; i++) { const v = r() * 26 - 13, p = r() < 0.2; g.fillStyle = p ? `rgb(${146 + v},${120 + v},${104 + v})` : `rgb(${178 + v},${168 + v},${150 + v})`; g.fillRect(i * c + (j % 2 ? c / 2 : 0) + 2, (j * c) / 2 + 2, c - 4, c / 2 - 4); } grain(g, w, h, 14000, 0.2, 5); }, 0.85],
  mosaic: [[3.6, 3.6], 1024, (g, w, h) => { const r = rnd(12); g.fillStyle = "#8f8f8a"; g.fillRect(0, 0, w, h); const n = 12, c = w / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const d = (i % 6 === 2 && j % 3 === 1) || (i % 6 === 3 && j % 6 === 4), v = r() * 12 - 6; g.fillStyle = d ? "#6c6863" : `rgb(${222 + v},${220 + v},${210 + v})`; g.fillRect(i * c + 2, j * c + 2, c - 4, c - 4); } grain(g, w, h, 9000, 0.12, 2); }, 0.45],
  slate: [[7.2, 7.2], 1024, (g, w, h) => { const r = rnd(14); const n = 8, c = w / n; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const d = (i + j) % 8 < 2 && i % 4 < 3, v = r() * 12 - 6; g.fillStyle = d ? `rgb(${108 + v},${110 + v},${112 + v})` : `rgb(${190 + v},${190 + v},${184 + v})`; g.fillRect(i * c, j * c, c, c); } grain(g, w, h, 24000, 0.28, 17); g.fillStyle = "rgba(80,80,80,.5)"; for (let i = 0; i < n; i++) { g.fillRect(i * c, 0, 2, h); g.fillRect(0, i * c, w, 2); } }, 0.45],
  granite: [[2.6, 2.6], 512, (g, w, h) => { g.fillStyle = "#8b8d8e"; g.fillRect(0, 0, w, h); grain(g, w, h, 16000, 0.42, 31); g.fillStyle = "rgba(40,42,44,.7)"; g.fillRect(0, 0, 2, h); g.fillRect(w / 2, 0, 2, h); }, 0.6],
  steps: [[2.6, 2.6], 512, (g, w, h) => { g.fillStyle = "#a6a49e"; g.fillRect(0, 0, w, h); grain(g, w, h, 16000, 0.34, 33); g.fillStyle = "rgba(60,60,58,.5)"; g.fillRect(0, 0, 2, h); }, 0.8],
  tactile: [[0.88, 0.88], 256, (g, w, h) => { g.fillStyle = "#e3a92c"; g.fillRect(0, 0, w, h); for (let i = 0; i < 12; i++) for (let j = 0; j < 12; j++) { const x = ((i + 0.5) * w) / 12, y = ((j + 0.5) * h) / 12; g.fillStyle = "#a8741a"; g.beginPath(); g.arc(x + 1, y + 2, w / 34, 0, 7); g.fill(); g.fillStyle = "#f6c958"; g.beginPath(); g.arc(x, y, w / 38, 0, 7); g.fill(); } g.fillStyle = "rgba(110,76,16,.8)"; g.fillRect(0, 0, w, 2); g.fillRect(0, 0, 2, h); g.fillRect(w / 2, 0, 2, h); g.fillRect(0, h / 2, w, 2); }, 0.7],
  tactileRed: [[0.88, 0.88], 256, (g, w, h) => { g.fillStyle = "#a9564c"; g.fillRect(0, 0, w, h); for (let i = 0; i < 12; i++) for (let j = 0; j < 12; j++) { const x = ((i + 0.5) * w) / 12, y = ((j + 0.5) * h) / 12; g.fillStyle = "#c97a6e"; g.beginPath(); g.arc(x, y, w / 38, 0, 7); g.fill(); } }, 0.7],
  tactileBar: [[0.88, 0.88], 256, (g, w, h) => { g.fillStyle = "#e3a92c"; g.fillRect(0, 0, w, h); for (let j = 0; j < 8; j++) { g.fillStyle = "#a8741a"; g.fillRect(8, ((j + 0.5) * h) / 8 - 3, w / 2 - 16, 12); g.fillRect(w / 2 + 8, ((j + 0.5) * h) / 8 - 3, w / 2 - 16, 12); g.fillStyle = "#f6c958"; g.fillRect(8, ((j + 0.5) * h) / 8 - 6, w / 2 - 16, 9); g.fillRect(w / 2 + 8, ((j + 0.5) * h) / 8 - 6, w / 2 - 16, 9); } }, 0.7],
  concrete: [[8.8, 8.8], 1024, (g, w, h) => { g.fillStyle = "#b4b0a6"; g.fillRect(0, 0, w, h); const r = rnd(40); for (let i = 0; i < 60; i++) { const x = r() * w, y = r() * h, s = 40 + r() * 160, gr = g.createRadialGradient(x, y, 0, x, y, s); gr.addColorStop(0, r() < 0.6 ? "rgba(70,66,58,.09)" : "rgba(255,255,255,.09)"); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(x - s, y - s, s * 2, s * 2); } for (let i = 0; i < 46; i++) { const x = r() * w, l = h * (0.15 + r() * 0.6), gr = g.createLinearGradient(0, 0, 0, l); gr.addColorStop(0, "rgba(52,48,42,.2)"); gr.addColorStop(1, "rgba(52,48,42,0)"); g.fillStyle = gr; g.fillRect(x, 0, 3 + r() * 12, l); } grain(g, w, h, 24000, 0.12, 41); g.fillStyle = "rgba(70,66,60,.5)"; for (const k of [0, 0.5]) { g.fillRect(0, k * h, w, 3); g.fillRect(k * w, 0, 3, h); } g.fillStyle = "rgba(60,56,50,.55)"; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(w * (0.125 + i * 0.25), h * (0.125 + j * 0.25), 5, 0, 7); g.fill(); } }, 0.94],
  brick: [[3.5, 3.5], 1024, (g, w, h) => { const r = rnd(50); g.fillStyle = "#8d7c6c"; g.fillRect(0, 0, w, h); const cx = 12, cy = 36, a = w / cx, b = h / cy; for (let j = 0; j < cy; j++) for (let i = -1; i < cx; i++) { const v = r() * 34 - 17; g.fillStyle = `rgb(${132 + v},${72 + v * 0.7},${54 + v * 0.6})`; g.fillRect(i * a + (j % 2 ? a / 2 : 0) + 2, j * b + 2, a - 4, b - 4); } grain(g, w, h, 16000, 0.16, 51); }, 0.92],
  orange: [[2.9, 2.9], 512, (g, w, h) => { const r = rnd(60); g.fillStyle = "#8a6a50"; g.fillRect(0, 0, w, h); const n = 24, a = w / n; for (let j = 0; j < 8; j++) for (let i = 0; i < n; i++) { const v = r() * 26 - 13; g.fillStyle = `rgb(${188 + v},${106 + v},${58 + v})`; g.fillRect(i * a + 1, (j * h) / 8 + 1, a - 2, h / 8 - 2); } }, 0.5],
  tealglass: [[5.8, 5.8], 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, "#2f7f8b"); gr.addColorStop(0.5, "#4ba3ab"); gr.addColorStop(1, "#2b7480"); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = "#1f4d56"; for (let i = 0; i < 4; i++) { g.fillRect((i * w) / 4, 0, 5, h); g.fillRect(0, (i * h) / 4, w, 5); } }, 0.18, 0.5],
  sky: [[1.4, 6], 256, (g, w, h) => { for (let i = 0; i < 8; i++) { const gr = g.createLinearGradient((i * w) / 8, 0, ((i + 1) * w) / 8, 0); gr.addColorStop(0, "#d3dad6"); gr.addColorStop(0.5, "#fff"); gr.addColorStop(1, "#d3dad6"); g.fillStyle = gr; g.fillRect((i * w) / 8, 0, w / 8 + 1, h); } }, 0.5],
};
const ridged = (base, k) => (g, w, h) => { const n = 8, c = new THREE.Color(base), f = (m) => `rgb(${[c.r, c.g, c.b].map((v) => Math.min(255, Math.round(Math.pow(v, 1 / 2.2) * 255 * m))).join(",")})`; for (let i = 0; i < n; i++) { const gr = g.createLinearGradient((i * w) / n, 0, ((i + 1) * w) / n, 0); gr.addColorStop(0, f(1 - k)); gr.addColorStop(0.18, f(1 + k)); gr.addColorStop(0.45, f(1 + k * 0.6)); gr.addColorStop(0.62, f(1 - k * 0.6)); gr.addColorStop(1, f(1 - k)); g.fillStyle = gr; g.fillRect((i * w) / n, 0, w / n + 1, h); } };
const slats = (base) => (g, w, h) => { const n = 5, c = new THREE.Color(base), f = (m) => `rgb(${[c.r, c.g, c.b].map((v) => Math.min(255, Math.round(Math.pow(v, 1 / 2.2) * 255 * m))).join(",")})`; for (let i = 0; i < n; i++) { const y = (i * h) / n, gr = g.createLinearGradient(0, y, 0, y + h / n); gr.addColorStop(0, f(1.28)); gr.addColorStop(0.55, f(0.95)); gr.addColorStop(0.72, f(0.4)); gr.addColorStop(1, f(0.25)); g.fillStyle = gr; g.fillRect(0, y, w, h / n + 1); } };
const tiled = ([a, b], big) => (g, w, h) => { const r = rnd(70), nx = big ? 4 : 8, ny = big ? 2 : 12, c = new THREE.Color(a), p = [c.r, c.g, c.b].map((v) => Math.pow(v, 1 / 2.2) * 255); g.fillStyle = b; g.fillRect(0, 0, w, h); for (let j = 0; j < ny; j++) for (let i = -1; i < nx; i++) { const v = r() * 12 - 6, x = (i * w) / nx + (!big && j % 2 ? w / nx / 2 : 0) + 3, y = (j * h) / ny + 3, W2 = w / nx - 6, H2 = h / ny - 6, gr = g.createLinearGradient(x, y, x, y + H2); gr.addColorStop(0, `rgb(${p.map((q) => Math.min(255, q + v + 9) | 0)})`); gr.addColorStop(1, `rgb(${p.map((q) => (q + v - 8) | 0)})`); g.fillStyle = gr; g.fillRect(x, y, W2, H2); g.fillStyle = "rgba(255,255,255,.3)"; g.fillRect(x, y, W2, 3); } };
const matCache = new Map(), DS = THREE.DoubleSide;
function mat(key) { // "col:0x...:rough:metal" | 무늬 이름 | "sheet:0x.." | "louver:0x.." | "tile:#a:#b:big"
  if (matCache.has(key)) return matCache.get(key);
  let m; const [k, ...a] = key.split(":");
  const tx = (size, px, paint, opt) => SG.signTex(`m|${key}`, px, px, paint, { repeat: true, ...opt });
  if (k === "col") m = new THREE.MeshStandardMaterial({ color: +a[0], roughness: Math.max(0.3, +(a[1] ?? 0.6)), metalness: Math.min(0.12, +(a[2] ?? 0.1)), side: DS });
  else if (k === "glow") m = new THREE.MeshBasicMaterial({ color: +a[0], side: DS });
  else if (k === "glass") m = new THREE.MeshStandardMaterial({ color: +a[0], transparent: true, opacity: +a[1], roughness: 0.1, metalness: 0.08, side: DS, depthWrite: false });
  else if (k === "sheet") { m = new THREE.MeshStandardMaterial({ map: tx(0, 256, ridged(+a[0], 0.3)), roughness: 0.66, metalness: 0.08, side: DS }); m.userData.uv = [1.9, 6]; }
  else if (k === "louver") { m = new THREE.MeshStandardMaterial({ map: tx(0, 128, slats(+a[0])), roughness: 0.75, metalness: 0.05, side: DS }); m.userData.uv = [1, 1.05]; }
  else if (k === "tile") { m = new THREE.MeshStandardMaterial({ map: tx(0, 1024, tiled([a[0], a[1]], a[2] === "1")), roughness: 0.28, metalness: 0.02, side: DS }); m.userData.uv = a[2] === "1" ? [5.2, 1.9] : [3.5, 2.64]; }
  else if (k === "sky") { m = new THREE.MeshStandardMaterial({ map: tx(0, 256, TEX.sky[2]), color: a[0], emissive: a[0], emissiveMap: null, emissiveIntensity: 0.42, roughness: 0.5, side: DS, transparent: true, opacity: 0.93 }); m.userData.uv = [1.4, 6]; }
  else { const T = TEX[k]; m = new THREE.MeshStandardMaterial({ map: tx(0, T[1], T[2]), roughness: T[3], metalness: Math.min(0.1, T[4] || 0.02), side: DS }); m.userData.uv = T[0]; }
  if (m.isMeshStandardMaterial && !m.transparent && k !== "sky") { const e = k === "sheet" ? 0.3 : k === "louver" ? 0.16 : 0.1; if (m.map) { m.emissive.set(0xffffff); m.emissiveMap = m.map; m.emissiveIntensity = e; } else { m.emissive.copy(m.color); m.emissiveIntensity = e; } glowMats.push([m, e]); } // 지붕 밑에서 벽·바닥에 되비치는 빛
  matCache.set(key, m); return m;
}
const glowMats = [];
const basicTex = (tex, o = {}) => new THREE.MeshBasicMaterial({ map: tex, side: DS, ...o });
const nightMats = []; // 밤에 더 밝아지는 안내판 바탕(조명 간판)
export function setMetroStationNight(v) { for (const m of nightMats) m.color.setScalar(0.9 + 0.1 * v); const s = matCache.get("sky:#f4f6f2"); if (s) s.emissiveIntensity = 0.42 * (1 - v) + 0.06; const s2 = matCache.get("sky:#5cc7dc"); if (s2) s2.emissiveIntensity = 0.42 * (1 - v) + 0.06; }

// ── 고가 선로·터널 입구 꾸미기 ──
export const metroConcrete = () => mat("concrete");
export const metroTunnelDepth = () => basicTex(SG.signTex("tunnel-depth", 768, 512, (g, w, h) => { // 입구에서 들여다본 터널: 멀어질수록 어두워지는 벽, 벽등, 레일
  g.fillStyle = "#040506"; g.fillRect(0, 0, w, h); const cx = w / 2, cy = h * 0.56;
  for (let i = 0; i < 26; i++) { const t = Math.pow(0.84, i), x = (w / 2) * t, y0 = cy - cy * t, y1 = cy + (h - cy) * t, v = Math.round(64 * Math.pow(0.8, i) + 5); g.fillStyle = `rgb(${v + 5},${v + 3},${v})`; g.beginPath(); g.moveTo(cx - x, y1); g.lineTo(cx - x, y0 + (y1 - y0) * 0.24); g.quadraticCurveTo(cx, y0 - (y1 - y0) * 0.14, cx + x, y0 + (y1 - y0) * 0.24); g.lineTo(cx + x, y1); g.fill(); g.strokeStyle = `rgba(0,0,0,${0.5 * t})`; g.lineWidth = 2; g.stroke(); }
  for (let i = 1; i < 12; i++) { const t = Math.pow(0.72, i), y = cy - h * 0.16 * t; for (const s of [-1, 1]) { const x = cx + s * w * 0.46 * t, r = 26 * t, gr = g.createRadialGradient(x, y, 0, x, y, r * 2.4); gr.addColorStop(0, "rgba(255,244,214,.95)"); gr.addColorStop(0.2, "rgba(255,226,160,.5)"); gr.addColorStop(1, "rgba(255,226,160,0)"); g.fillStyle = gr; g.fillRect(x - r * 2.4, y - r * 2.4, r * 4.8, r * 4.8); } }
  g.strokeStyle = "rgba(190,196,200,.5)"; for (const k of [-0.33, -0.15, 0.15, 0.33]) { g.lineWidth = 3; g.beginPath(); g.moveTo(cx + w * k, h); g.lineTo(cx + w * k * 0.03, cy + 3); g.stroke(); }
  const d = g.createRadialGradient(cx, cy, 4, cx, cy, w * 0.42); d.addColorStop(0, "rgba(0,0,0,.9)"); d.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = d; g.fillRect(0, 0, w, h);
}));
export const metroPortalSign = () => basicTex(SG.signTex("portal-sign", 320, 320, (g, w, h) => { g.fillStyle = "#f6c52c"; g.fillRect(0, 0, w, h); g.strokeStyle = "#1b1d20"; g.lineWidth = 12; g.strokeRect(10, 10, w - 20, h - 20); g.fillStyle = "#1b1d20"; g.beginPath(); g.moveTo(168, 34); g.lineTo(128, 104); g.lineTo(156, 104); g.lineTo(140, 158); g.lineTo(194, 82); g.lineTo(164, 82); g.lineTo(186, 34); g.fill(); SG.ko(g, "위험 · 고압 전류", w / 2, 198, 38, { align: "center", bold: 1 }); SG.ko(g, "선로 출입 금지", w / 2, 246, 40, { align: "center", bold: 1, color: "#c8201c" }); SG.en(g, "DANGER  HIGH VOLTAGE", w / 2, 285, 20, { align: "center", weight: 700 }); }));
// 고가 선로: 난간벽·점검 통로 난간·방음벽·전선관·이음매·밑면 거더
export function buildMetroViaduct(plan, { worldScale: W, addMesh, groundRaw, railSide, inStation, deckD }) {
  const { L, y, r, n, deck } = plan; if (r.bridgeStyle === "truss" || /복층/.test(r.name || "")) return;
  const bags = new Map(), bag = (k) => { if (!bags.has(k)) bags.set(k, { p: [], n: [], u: [], i: [] }); return bags.get(k); };
  const P = (i, d, h) => { const q = railSide(L.line[i], d); return [q[0], y[i] + h, q[1]]; };
  const put = (k, v, hint, uv) => { const b = bag(k), o = b.p.length / 3, e = [0, 1, 2].map((i) => v[1][i] - v[0][i]), f = [0, 1, 2].map((i) => v[3][i] - v[0][i]), m = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]], l = Math.hypot(...m) || 1, fl = m[0] * hint[0] + m[1] * hint[1] + m[2] * hint[2] < 0, g = fl ? -1 : 1; v.forEach((q, i) => { b.p.push(q[0] * W, q[1] * W, q[2] * W); b.n.push((g * m[0]) / l, (g * m[1]) / l, (g * m[2]) / l); b.u.push(...uv[i]); }); b.i.push(...(fl ? [o, o + 2, o + 1, o, o + 3, o + 2] : [o, o + 1, o + 2, o, o + 2, o + 3])); };
  const nrm = (i, s) => [-L.line[i].uz * s, 0, L.line[i].ux * s];
  const band = (k, i, d0, h0, d1, h1, hint) => { const [U, V] = mat(k).userData.uv || [1, 1], s0 = L.line[i].s / U, s1 = L.line[i + 1].s / U, w = Math.hypot(d1 - d0, h1 - h0) / V, v0 = h0 / V; put(k, [P(i, d0, h0), P(i + 1, d0, h0), P(i + 1, d1, h1), P(i, d1, h1)], hint, [[s0, v0], [s1, v0], [s1, v0 + w], [s0, v0 + w]]); };
  const bx = (k, i, d0, d1, h0, h1) => { const s = Math.sign(d1 - d0); band(k, i, d0, h1, d1, h1, [0, 1, 0]); band(k, i, d0, h0, d1, h0, [0, -1, 0]); band(k, i, d0, h0, d0, h1, nrm(i, -s)); band(k, i, d1, h0, d1, h1, nrm(i, s)); };
  const post = (k, i, d, h0, h1, w) => { const p = L.line[i], u = [p.ux * w / 2, 0, p.uz * w / 2], v = [-p.uz * w / 2, 0, p.ux * w / 2], A = P(i, d, h0), B = P(i, d, h1), c = [[-1, -1], [1, -1], [1, 1], [-1, 1]], q = (X, [a, b]) => [X[0] + u[0] * a + v[0] * b, X[1], X[2] + u[2] * a + v[2] * b]; for (let j = 0; j < 4; j++) { const a = c[j], b = c[(j + 1) % 4]; put(k, [q(A, a), q(A, b), q(B, b), q(B, a)], [u[0] * (a[0] + b[0]) + v[0] * (a[1] + b[1]), 0, u[2] * (a[0] + b[0]) + v[2] * (a[1] + b[1])], [[0, 0], [1, 0], [1, 1], [0, 1]]); } };
  const ST = "col:0xaab1b4:0.45:0.5", AL = "louver:0xb4babd", GL = "glass:0xa4c6cc:0.34", flush = () => { for (const [k, b] of bags) { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(b.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(b.n, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(b.u, 2)); g.setIndex(b.i); const mt = mat(k), m = new THREE.Mesh(g, mt); m.name = `지하철고가_${k.split(":")[0]}`; m.userData.noCollide = true; m.receiveShadow = true; m.castShadow = !mt.transparent; if (mt.transparent) m.renderOrder = 2; addMesh(m); } bags.clear(); };
  for (let i = 0; i < n - 1; i++) {
    if (i && i % 60 === 0) flush();
    if (!deck[i] || !deck[i + 1] || inStation(L.line[i].x, L.line[i].z)) continue;
    const sec = L.secs[i], s = L.line[i].s, hi = y[i] - groundRaw(L.line[i].x, L.line[i].z), wall = Math.floor(s / 168) % 3 !== 2;
    for (const sg of [-1, 1]) {
      const E = (sg < 0 ? sec.l : sec.r) + sg * 1.6, o = (v) => E + sg * v;
      bx("concrete", i, o(-0.26), o(0.06), -deckD - 0.06, 1.28); bx("concrete", i, o(-0.34), o(0.16), 1.28, 1.42); // 난간벽과 머리돌
      bx("col:0x8f9392:0.9:0", i, o(-0.95), o(-0.45), 0, 0.3); // 전선관 뚜껑
      if (i % 6 === 0) band("col:0x2a2c2d:0.9:0", i, o(0.068), -deckD, o(0.068), -deckD + 0.001, nrm(i, sg));
      if (wall) { // 방음벽: 아래 알루미늄 흡음판, 위 투명판
        band(AL, i, o(-0.06), 1.42, o(-0.06), 2.75, nrm(i, sg)); band(AL, i, o(-0.14), 1.42, o(-0.14), 2.75, nrm(i, -sg)); band(GL, i, o(-0.1), 2.75, o(-0.1), 3.75, nrm(i, sg)); bx(ST, i, o(-0.18), o(-0.02), 2.7, 2.8); bx(ST, i, o(-0.18), o(-0.02), 3.72, 3.82); post(ST, i, o(-0.1), 1.4, 3.85, 0.22);
      } else { post(ST, i, o(-0.1), 1.4, 2.35, 0.1); bx(ST, i, o(-0.14), o(-0.06), 2.28, 2.36); bx(ST, i, o(-0.13), o(-0.07), 1.84, 1.9); }
      if (hi > 4) { const g0 = (sg < 0 ? sec.l : sec.r); bx("concrete", i, g0 * 0.42 - sg * 0.55, g0 * 0.42 + sg * 0.55, -deckD - 1.15, -deckD); if (i % 9 === 4) { post("col:0xd8dad8:0.5:0.1", i, o(0.2), -deckD - 0.35, 0.9, 0.24); } } // 밑면 거더, 빗물관
    }
  }
  flush();
}

export function buildMetroStation(st, plan, ic, i0, i1, { worldScale: W, addMesh, groundRaw, onRoad, railSide, H: PH, deckD }) {
  const { L, y } = plan, line = L.line, name = st.station, Y = { ...S0, ...(STYLE[name] || {}) }, lineNo = +st.line[0], color = st.color, key = SELF[name] || name, branch = /성수지선/.test(st.line) && name === "성수";
  const links = LINKS[branch ? "성수지선" : name] || [], info = SG.STN[key];
  // 역 가운데 = 지도에 찍힌 자리에서 가장 가까운 선로 점(열차가 서는 자리)
  const near = (off) => { let b = null; for (let k = Math.max(0, ic - 3); k < Math.min(line.length - 1, ic + 3); k++) { const A = railSide(line[k], off), B = railSide(line[k + 1], off), dx = B[0] - A[0], dz = B[1] - A[1], l2 = dx * dx + dz * dz, t = Math.max(0, Math.min(1, ((st.x - A[0]) * dx + (st.z - A[1]) * dz) / l2)), d = Math.hypot(A[0] + dx * t - st.x, A[1] + dz * t - st.z); if (!b || d < b.d) b = { d, k, t }; } return b; };
  const c0 = near(0), S00 = line[c0.k].s + (line[c0.k + 1].s - line[c0.k].s) * c0.t, sA = line[i0].s - S00, sB = line[i1].s - S00;
  const seg = (s) => { const v = s + S00; let k = Math.max(0, Math.min(line.length - 2, Math.floor((v / line[line.length - 1].s) * (line.length - 1)))); while (k > 0 && line[k].s > v) k--; while (k < line.length - 2 && line[k + 1].s <= v) k++; return [k, (v - line[k].s) / (line[k + 1].s - line[k].s)]; };

  const root = new THREE.Group(), roofG = new THREE.Group(), inner = new THREE.Group(), roofIn = new THREE.Group(); root.name = `고가역_${st.name}`; roofG.name = "고가역_지붕"; inner.name = "고가역_속"; roofG.add(roofIn); root.add(roofG, inner);
  root.userData.noCollide = true;
  const out = [], lateJobs = [];

  // ── 모양 만들기 도구 ──
  const maker = (group, { cast = true } = {}) => {
    const bags = new Map(), bag = (k) => { if (!bags.has(k)) bags.set(k, { p: [], n: [], u: [], i: [] }); return bags.get(k); };
    const put = (k, v, hint, uv) => { // v: 월드 raw 4점, hint: 바깥 방향
      const b = bag(k), o = b.p.length / 3, e = [0, 1, 2].map((i) => v[1][i] - v[0][i]), f = [0, 1, 2].map((i) => v[3][i] - v[0][i]); let m = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; let l = Math.hypot(...m);
      if (l < 1e-9) { const g = [0, 1, 2].map((i) => v[2][i] - v[0][i]); m = [e[1] * g[2] - e[2] * g[1], e[2] * g[0] - e[0] * g[2], e[0] * g[1] - e[1] * g[0]]; l = Math.hypot(...m); if (l < 1e-9) return; }
      const flip = hint && m[0] * hint[0] + m[1] * hint[1] + m[2] * hint[2] < 0, sg = flip ? -1 : 1;
      for (let i = 0; i < 4; i++) { b.p.push(v[i][0] * W, v[i][1] * W, v[i][2] * W); b.n.push((sg * m[0]) / l, (sg * m[1]) / l, (sg * m[2]) / l); b.u.push(uv[i][0], uv[i][1]); }
      b.i.push(...(flip ? [o, o + 2, o + 1, o, o + 3, o + 2] : [o, o + 1, o + 2, o, o + 2, o + 3]));
    };
    return {
      put, flush() { for (const [k, b] of bags) { if (!b.i.length) continue; const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(b.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(b.n, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(b.u, 2)); g.setIndex(b.i); const mt = typeof k === "string" ? mat(k) : k, m = new THREE.Mesh(g, mt); m.name = `고가역_${typeof k === "string" ? k : "판"}`; m.userData.noCollide = true; m.receiveShadow = !mt.isMeshBasicMaterial; m.castShadow = cast && !mt.transparent && !mt.isMeshBasicMaterial; if (mt.transparent) m.renderOrder = 2; group.add(m); } bags.clear(); },
    };
  };
  const uvOf = (k) => (typeof k === "string" ? mat(k).userData.uv : null) || [1, 1];

  // 섬식 승강장을 나눠 쓰는 역(성수역 지선 쪽): 반대편에는 스크린도어만 세운다
  const sides = st.side === "left" ? [[-1, 0], [1, 1]] : st.side === "right" ? [[1, 0], [-1, 1]] : [[-1, 0], [1, 0]];
  for (const [sg, psdOnly] of sides) {
    const open = st.open === (sg < 0 ? "left" : "right"), PW = open || psdOnly ? 4.8 : 6.6, Q1 = Q0 + PW;
    const at = (s, q, h) => { const [k, t] = seg(s), A = railSide(line[k], sg * q), B = railSide(line[k + 1], sg * q); return [A[0] + (B[0] - A[0]) * t, y[k] + (y[k + 1] - y[k]) * t + PH + h, A[1] + (B[1] - A[1]) * t]; };
    const dirs = (s) => { const [k] = seg(s), p = line[k]; return { u: [p.ux, 0, p.uz], n: [-p.uz * sg, 0, p.ux * sg] }; };
    const V = (s, ds, dq, dh) => { const d = dirs(s); return [d.u[0] * ds + d.n[0] * dq, dh, d.u[2] * ds + d.n[2] * dq]; };
    const draw = (mk) => {
      // 선로를 따라 휘는 면: q·h가 (qa,ha)→(qb,hb)인 띠를 s0~s1까지
      const strip = (k, s0, s1, qa, ha, qb, hb, hint, { step = 4, u0 = 0 } = {}) => { const n = Math.max(1, Math.ceil(Math.abs(s1 - s0) / step)), [U, Vv] = uvOf(k), w = Math.hypot(qb - qa, hb - ha), v0 = qa === qb ? ha / Vv : 0; for (let i = 0; i < n; i++) { const a = s0 + ((s1 - s0) * i) / n, b = s0 + ((s1 - s0) * (i + 1)) / n; mk.put(k, [at(a, qa, ha), at(b, qa, ha), at(b, qb, hb), at(a, qb, hb)], V((a + b) / 2, 0, hint[0], hint[1]), [[(a + u0) / U, v0], [(b + u0) / U, v0], [(b + u0) / U, v0 + w / Vv], [(a + u0) / U, v0 + w / Vv]]); } };
      const box = (k, s0, s1, q0, q1, h0, h1, { caps = true, bottom = true, top = true } = {}) => { if (top) strip(k, s0, s1, q0, h1, q1, h1, [0, 1]); if (bottom) strip(k, s0, s1, q0, h0, q1, h0, [0, -1]); strip(k, s0, s1, q0, h0, q0, h1, [Math.sign(q0 - q1), 0]); strip(k, s0, s1, q1, h0, q1, h1, [Math.sign(q1 - q0), 0]); if (caps) for (const [s, d] of [[s0, -1], [s1, 1]]) cap(k, s, q0, q1, h0, h1, d * Math.sign(s1 - s0)); };
      const cap = (k, s, q0, q1, h0, h1, d) => { const [U, Vv] = uvOf(k); mk.put(k, [at(s, q0, h0), at(s, q1, h0), at(s, q1, h1), at(s, q0, h1)], V(s, d, 0, 0), [[q0 / U, h0 / Vv], [q1 / U, h0 / Vv], [q1 / U, h1 / Vv], [q0 / U, h1 / Vv]]); };
      const beam = (k, A, B, w, d = w) => { const e = [0, 1, 2].map((i) => B[i] - A[i]), l = Math.hypot(...e) || 1, u = e.map((v) => v / l); let r = [-u[2], 0, u[0]]; const rl = Math.hypot(r[0], r[2]); r = rl < 1e-3 ? dirs(0).u : r.map((v) => v / rl); const v = [u[1] * r[2] - u[2] * r[1], u[2] * r[0] - u[0] * r[2], u[0] * r[1] - u[1] * r[0]], P = (p, a, b) => [0, 1, 2].map((i) => p[i] + (r[i] * a * w + v[i] * b * d) / 2), c = [[-1, -1], [1, -1], [1, 1], [-1, 1]]; const [U, Vv] = uvOf(k); for (let i = 0; i < 4; i++) { const a = c[i], b = c[(i + 1) % 4], h = [0, 1, 2].map((j) => r[j] * (a[0] + b[0]) + v[j] * (a[1] + b[1])); mk.put(k, [P(A, ...a), P(A, ...b), P(B, ...b), P(B, ...a)], h, [[0, 0], [w / U, 0], [w / U, l / Vv], [0, l / Vv]]); } mk.put(k, c.map((a) => P(A, ...a)), u.map((v2) => -v2), c.map((a) => [a[0], a[1]])); mk.put(k, c.map((a) => P(B, ...a)), u, c.map((a) => [a[0], a[1]])); };
      const bar = (k, a, b, w, d) => beam(k, at(...a), at(...b), w, d);
      const tube = (k, A, B, r, n = 10, r2 = r) => { const e = [0, 1, 2].map((i) => B[i] - A[i]), l = Math.hypot(...e) || 1, u = e.map((v) => v / l); let a = Math.abs(u[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0]; let p = [u[1] * a[2] - u[2] * a[1], u[2] * a[0] - u[0] * a[2], u[0] * a[1] - u[1] * a[0]]; const pl = Math.hypot(...p); p = p.map((v) => v / pl); const q = [u[1] * p[2] - u[2] * p[1], u[2] * p[0] - u[0] * p[2], u[0] * p[1] - u[1] * p[0]]; const [U, Vv] = uvOf(k); for (let i = 0; i < n; i++) { const t0 = (i / n) * 6.28319, t1 = ((i + 1) / n) * 6.28319, d = (t) => [0, 1, 2].map((j) => p[j] * Math.cos(t) + q[j] * Math.sin(t)), d0 = d(t0), d1 = d(t1); mk.put(k, [[0, 1, 2].map((j) => A[j] + d0[j] * r), [0, 1, 2].map((j) => A[j] + d1[j] * r), [0, 1, 2].map((j) => B[j] + d1[j] * r2), [0, 1, 2].map((j) => B[j] + d0[j] * r2)], d((t0 + t1) / 2), [[(i / n) * 6.28 * r / U, 0], [((i + 1) / n) * 6.28 * r / U, 0], [((i + 1) / n) * 6.28 * r / U, l / Vv], [(i / n) * 6.28 * r / U, l / Vv]]); } };
      const post = (k, s, q, h0, h1, r, n = 14, r2) => tube(k, at(s, q, h0), at(s, q, h1), r, n, r2);
      // 선로와 나란한 판(그림 판). face: -1 = 선로 쪽을 본다(벽에 걸린 것), 1 = 바깥을 본다(스크린도어 위)
      const panel = (m, s, q, h, w, hh, face, { tilt = 0, uv = [0, 0, 1, 1] } = {}) => { // 글자가 보는 사람에게 바로 읽히게 좌우를 맞춘다
        const right = face * sg, s0 = s - (right * w) / 2, s1 = s + (right * w) / 2; mk.put(m, [at(s0, q - face * tilt * 0, h - hh / 2), at(s1, q, h - hh / 2), at(s1, q + face * tilt, h + hh / 2), at(s0, q + face * tilt, h + hh / 2)], V(s, 0, face, 0), [[uv[0], uv[1]], [uv[2], uv[1]], [uv[2], uv[3]], [uv[0], uv[3]]]); };
      // 승강장을 가로지르는 판(천장에 매단 표지). dir = 보는 쪽(+1: s가 큰 쪽에서 본다)
      const cross = (m, s, q, h, w, hh, dir, uv = [0, 0, 1, 1]) => { const r = -dir * sg, a = q - (r * w) / 2, b = q + (r * w) / 2; mk.put(m, [at(s, a, h - hh / 2), at(s, b, h - hh / 2), at(s, b, h + hh / 2), at(s, a, h + hh / 2)], V(s, dir, 0, 0), [[uv[0], uv[1]], [uv[2], uv[1]], [uv[2], uv[3]], [uv[0], uv[3]]]); };
      return { strip, box, cap, beam, bar, tube, post, panel, cross };
    };
    // 승강장 쪽 사람이 선로를 볼 때 오른쪽 = 열차가 가는 쪽. face=1(바깥을 보는 판)의 오른쪽은 s의 어느 쪽인가 → panel 안에서 처리(아래 검산: 바깥을 보는 판을 읽는 사람은 선로를 보고 선다)
    const head = dirs(0).u.map((v) => v * sg), byDir = [...links].sort((a, b) => (b.v[0] * head[0] + b.v[1] * head[2]) - (a.v[0] * head[0] + a.v[1] * head[2])), ok = (l, k) => l && (l.v[0] * head[0] + l.v[1] * head[2]) * k > 0;
    const next = ok(byDir[0], 1) ? byDir[0] : null, prev = links.length > 1 ? byDir[byDir.length - 1] : next ? null : byDir[0], toward = (next || byDir[0]) || { to: "", toEn: "" };

    // ── 계단 자리(승강장 바깥 벽을 트고 나가 선로와 나란히 내려간다): 찻길·물을 피하는 가장 가까운 곳 ──
    const PK = 4, WALL = 1.95, WTOP = 3.75, LTOP = 4.85; let best = null; const lim = psdOnly ? -1 : open ? 155 : 70;
    for (const [lat0, lat1] of [[Q1 + 2.9, 34], [34, 62]]) { if (best && !best.bad) break; for (let d = 0; d <= lim; d += open ? PK : PK * 3) for (const s1 of d ? [1, -1] : [1]) for (const dir of [1, -1]) {
      const s = d * s1; if (s - 8 < sA || s + 8 > sB || (open && s < 110)) continue; const du = dirs(s).u, ux = du[0] * dir, uz = du[2] * dir, top = at(s, Q1, 0)[1];
      for (let lat = lat0; lat < lat1; lat += 1.5) {
        const b = at(s, lat, 0), base = [b[0], b[2]]; let g = groundRaw(base[0] + ux * 26, base[1] + uz * 26); for (let t = 0; t < 2; t++) g = groundRaw(base[0] + ux * (2 + (top - g) / 0.56), base[1] + uz * (2 + (top - g) / 0.56));
        const len = (top - g) / 0.56; if (!(len > 3) || len > 60) continue; const n = dirs(s).n;
        let bad = 0; for (let i = 0; i <= 6; i++) for (const e of [-1.9, 1.9]) { const m = -2 + ((len + 6) * i) / 6; if (onRoad(base[0] + ux * m + n[0] * e, base[1] + uz * m + n[2] * e)) bad++; }
        const score = bad * 40 + (lat - Q1) + (d / PK) * 0.25; if (!best || score < best.score) best = { score, s, dir, lat, len, g, base, ux, uz, n, top, bad }; if (!bad) break;
      }
    } }
    const gap = best && !best.bad ? best : null, inGap = (a, b) => gap && b > gap.s - 2.1 && a < gap.s + 2.1, shut = (s) => !open || s > 100;
    const exitNo = String({ 한양대: 2, 뚝섬: 8, 성수: 3, 건대입구: 2, 구의: 4, 강변: 4, 잠실나루: 1, 용답: 1, 신답: 1, 당산: 4, 동작: 2, 자양: 3 }[name] + (sg > 0 ? 0 : name === "뚝섬" ? -7 : 1) || 1);

    // 지붕 높이(h): 역마다 모양이 다르다
    const QE = Q1 + 1.3, rh = Y.roof === "flat" ? () => 5.2 : Y.roof === "arch" ? (q) => 4.9 + 4.1 * Math.sqrt(Math.max(0, 1 - Math.pow(Math.min(1, q / (QE + 0.6)), 2.2))) : open ? (q) => 8.4 - Math.max(0, q) * 0.235 : (q) => 8.5 - Math.max(0, q) * (3.55 / QE);
    const roofQ = (() => { const a = [0]; const n = Y.roof === "arch" ? 9 : 1; for (let i = 1; i <= n; i++) a.push((QE * i) / n); return a; })();
    const FR = `col:${Y.frame}:0.55:0.25`, TRIM = `col:${Y.trim}:0.5:0.3`, STEEL = "col:0xb9bec1:0.28:0.75", DARK = "col:0x23272a:0.6:0.4", CON = "concrete", TILE = `tile:${Y.tile[0]}:${Y.tile[1]}:${Y.tileBig ? 1 : 0}`, WIN = `col:${Y.win}:0.4:0.5`, EXT = typeof Y.ext === "string" ? Y.ext : `col:${Y.ext}:0.85:0.05`, LOUV = `louver:${Y.louver}`, SHEET = `sheet:${Y.sheet}`;

    // ═══ 겉모습 ═══
    const mk = maker(psdOnly ? new THREE.Group() : root), mr = maker(psdOnly ? new THREE.Group() : roofG), d = draw(mk), r = draw(mr); // psdOnly = 겉모습은 버린다
    // 승강장 바닥판 + 선로 쪽 옆면·받침
    d.strip("granite", sA, sB, Q0, 0, Q0 + 0.95, 0, [0, 1]); d.strip("tactile", sA, sB, Q0 + 0.95, 0.012, Q0 + 1.39, 0.012, [0, 1]); d.strip("granite", sA, sB, Q0 + 1.39, 0, Q0 + 1.83, 0, [0, 1]);
    d.strip(Y.floor, sA, sB, Q0 + 1.83, 0, Q1, 0, [0, 1]);
    d.strip("col:0xe8e6df:0.7:0", sA, sB, Q0, -0.28, Q0, 0, [-1, 0]); d.strip(CON, sA, sB, Q0, -0.62, Q0, -0.28, [-1, 0]); d.strip(CON, sA, sB, Q0, -0.62, Q0 + 1.2, -0.62, [0, -1]); d.strip(CON, sA, sB, Q0 + 1.2, -2.2, Q0 + 1.2, -0.62, [-1, 0]);
    d.strip(CON, sA, sB, Q0 + 0.9, -2.6, Q1, -2.6, [0, -1]);
    for (let s = sA; s < sB - 1; s += 4) { // 바깥벽 한 칸(4 raw)
      const e = Math.min(sB, s + 4), g = inGap(s, e), sh = shut((s + e) / 2);
      d.box(CON, s, e, Q1 - 0.1, Q1 + 0.22, -2.9, -0.02, { caps: false });
      if (!sh) { d.strip("tactile", s, e, Q1 - 1.39, 0.012, Q1 - 0.95, 0.012, [0, 1]); d.strip("granite", s, e, Q1 - 0.95, 0.006, Q1, 0.006, [0, 1]); continue; }
      if (g) { for (const [a, b] of [[s, Math.min(e, gap.s - 2.1)], [Math.max(s, gap.s + 2.1), e]]) if (b - a > 0.1) { d.box(TILE, a, b, Q1 - 0.22, Q1, 0, WALL); } }
      else {
        d.strip(TILE, s, e, Q1 - 0.22, 0, Q1 - 0.22, WALL, [-1, 0]); d.strip(EXT, s, e, Q1 + 0.1, -0.02, Q1 + 0.1, WALL, [1, 0]); d.box("col:0x3b3f40:0.5:0.1", s, e, Q1 - 0.3, Q1 + 0.18, WALL, WALL + 0.1, { caps: false }); d.strip("col:0x2e3233:0.6:0.1", s, e, Q1 - 0.235, 0, Q1 - 0.235, 0.24, [-1, 0]);
        // 알루미늄 미서기창: 위아래 틀 + 창살 + 유리 두 겹 레일
        const a = WALL + 0.1, b = WTOP; d.box(WIN, s, e, Q1 - 0.14, Q1 + 0.06, a, a + 0.11, { caps: false }); d.box(WIN, s, e, Q1 - 0.14, Q1 + 0.06, b - 0.12, b, { caps: false }); d.box(WIN, s, e, Q1 - 0.1, Q1 + 0.02, a + 0.62 * (b - a), a + 0.62 * (b - a) + 0.07, { caps: false });
        for (let i = 0; i < 3; i++) { const x = s + ((e - s) * i) / 3; d.box(WIN, x, x + (i ? 0.1 : 0.17), Q1 - 0.13, Q1 + 0.05, a, b); d.strip("glass:0xa9c9d3:0.3", x, x + (e - s) / 3, Q1 - 0.04 + (i % 2) * 0.05, a, Q1 - 0.04 + (i % 2) * 0.05, b, [1, 0], { step: 9 }); }
      }
      r.box(WIN, s, e, Q1 - 0.18, Q1 + 0.12, WTOP, WTOP + 0.14, { caps: false });
      if (Y.roof !== "arch") { r.strip(LOUV, s, e, Q1 - 0.06, WTOP + 0.14, Q1 - 0.06, rh(Q1) - 0.2, [-1, 0]); r.strip(LOUV, s, e, Q1 + 0.06, WTOP + 0.14, Q1 + 0.06, rh(Q1) - 0.2, [1, 0]); }
      else { r.strip("glass:0x6fb9bd:0.42", s, e, Q1, WTOP + 0.14, Q1, rh(Q1) - 0.1, [1, 0]); }
    }
    // 승강장 양 끝: 타일 난간벽 + 창살
    for (const [s, f] of [[sA, -1], [sB, 1]]) { d.box(TILE, s - 0.12, s + 0.12, Q0 + 0.9, Q1, 0, WALL); d.box("col:0x3b3f40:0.5:0.1", s - 0.2, s + 0.2, Q0 + 0.85, Q1, WALL, WALL + 0.1); for (let q = Q0 + 0.9; q < Q1; q += 0.36) d.bar(STEEL, [s, q, WALL], [s, q, WTOP], 0.05); d.bar(STEEL, [s, Q0 + 0.9, WTOP], [s, Q1, WTOP], 0.09); d.cap(CON, s, Q0, Q1, -2.6, 0, f); }

    // 지붕: 골강판(위는 바깥색, 아래는 어두운색) + 채광띠 + 홈통
    const top = typeof Y.trim === "number" ? `sheet:${Y.roof === "arch" ? 0x3a8f94 : name === "성수" ? 0x4a6b5f : 0x77868a}` : SHEET, SK = `sky:${Y.sky}`, skyQ = Y.roof === "gable" ? [3.1, 4.9] : Y.tube ? [6, 8.5] : null;
    for (let i = 0; i < roofQ.length - 1; i++) { const qa = roofQ[i], qb = roofQ[i + 1];
      const cut = skyQ && Y.roof === "gable" ? [[qa, skyQ[0], 0], [skyQ[0], skyQ[1], 1], [skyQ[1], qb, 0]] : [[qa, qb, Y.roof === "arch" && i >= 4 && i < 6 ? 1 : 0]];
      for (const [a, b, k] of cut) { if (Y.roof === "flat") { r.strip("col:0xeceeed:0.6:0.05", sA - 1, sB + 1, a, rh(a), b, rh(b), [0, -1]); r.strip(CON, sA - 1, sB + 1, a, rh(a) + 0.7, b, rh(b) + 0.7, [0, 1]); continue; }
        if (k) { r.strip(Y.roof === "arch" ? "glass:0xbfe6e2:0.5" : SK, sA - 1.5, sB + 1.5, a, rh(a) + 0.04, b, rh(b) + 0.04, [0, 1]); } else { r.strip(SHEET, sA - 1.5, sB + 1.5, a, rh(a), b, rh(b), [0, -1]); r.strip(top, sA - 1.5, sB + 1.5, a, rh(a) + 0.14, b, rh(b) + 0.14, [0, 1]); } } }
    r.box(TRIM, sA - 1.6, sB + 1.6, QE - 0.02, QE + 0.3, rh(QE) - 0.22, rh(QE) + 0.26); // 처마 홈통
    if (Y.roof !== "flat") for (const s of [sA - 1.5, sB + 1.5]) for (let i = 0; i < roofQ.length - 1; i++) r.bar(TRIM, [s, roofQ[i], rh(roofQ[i]) + 0.02], [s, roofQ[i + 1], rh(roofQ[i + 1]) + 0.02], 0.18, 0.5);
    if (Y.roof === "gable") r.box(TRIM, sA - 1.5, sB + 1.5, 0, 0.35, rh(0) + 0.06, rh(0) + 0.3);
    if (Y.roof === "flat") r.strip(CON, sA - 1, sB + 1, QE, rh(0), QE, rh(0) + 0.7, [1, 0]);

    // 기둥과 지붕틀(약 5.5m 간격)
    const bay = 8, cols = []; for (let s = sA + 2.5; s < sB - 1; s += bay) if (!inGap(s - 0.5, s + 0.5)) cols.push(s); // 계단 입구는 비운다
    const QC = open ? (Q0 + Q1) / 2 : Q1 - 0.62, yc = (q) => rh(q) - 0.34, bigc = Y.post === "panel" || Y.bigcol;
    for (const [ci, s] of cols.entries()) {
      if (bigc) { if (ci % 2 === 0) { const R = Y.bigcol ? 0.95 : 0.62, K = Y.bigcol ? `col:${Y.bigcol}:0.55:0.05` : "col:0xe3e7e8:0.3:0.2"; d.post(K, s, QC - 0.2, 0, WTOP, R, 24); r.post(K, s, QC - 0.2, WTOP, rh(QC) - 0.1, R, 24); d.post(Y.bigcol ? "col:0x1b1f20:0.6:0.1" : STEEL, s, QC - 0.2, 0, 0.24, R + 0.03, 24); if (Y.bigcol) { d.post("col:0x1fb39a:0.45:0.05", s, QC - 0.2, 0.24, 1.5, R + 0.012, 24); d.post("col:0xd9d8b4:0.5:0.05", s, QC - 0.2, 1.5, 1.66, R + 0.016, 24); } else for (const h of [1.3, 2.6]) d.post("col:0xa9b0b3:0.4:0.3", s, QC - 0.2, h, h + 0.03, R + 0.008, 24); } }
      else if (Y.tube) { d.post(STEEL, s, QC, 0, WTOP, 0.2, 16); r.post(STEEL, s, QC, WTOP, yc(QC), 0.2, 16); d.post(STEEL, s, QC, 0, 0.22, 0.42, 18, 0.24); }
      else { d.post(FR, s, QC, 0, WTOP, 0.26, 16); r.post(FR, s, QC, WTOP, yc(QC), 0.26, 16); const j = Y.jacket ?? 0.45; if (j) d.post(STEEL, s, QC, 0, j, 0.29, 18); d.post(DARK, s, QC, 0, 0.1, 0.33, 18); }
      if (Y.roof === "flat") { continue; }
      // 지붕틀: H형 보(위·아래 날개 + 배)
      for (let i = 0; i < roofQ.length - 1; i++) { const a = Math.max(0.1, roofQ[i]), b = Math.min(QE - 0.1, roofQ[i + 1]); const F = Y.tube ? "col:0xc3c8ca:0.3:0.7" : FR;
        if (Y.lattice) { r.bar(F, [s, a, rh(a) - 0.1], [s, b, rh(b) - 0.1], 0.14); r.bar(F, [s, a, rh(a) - 0.72], [s, b, rh(b) - 0.72], 0.12); const n = Math.max(2, Math.round((b - a) / 0.85)); for (let k = 0; k < n; k++) { const q0 = a + ((b - a) * k) / n, q1 = a + ((b - a) * (k + 1)) / n; r.bar(F, [s, q0, rh(q0) - (k % 2 ? 0.1 : 0.72)], [s, q1, rh(q1) - (k % 2 ? 0.72 : 0.1)], 0.06); } }
        else { r.bar(F, [s, a, rh(a) - 0.1], [s, b, rh(b) - 0.1], 0.34, 0.06); r.bar(F, [s, a, rh(a) - 0.3], [s, b, rh(b) - 0.3], 0.06, 0.4); r.bar(F, [s, a, rh(a) - 0.5], [s, b, rh(b) - 0.5], 0.34, 0.06); } }
      if (!Y.lattice && !Y.tube && !open) { r.bar(FR, [s, QC, 4.1], [s, QC - 1.5, rh(QC - 1.5) - 0.55], 0.15); r.bar(FR, [s, QC, rh(QC) - 0.35], [s, QE - 0.15, rh(QE) - 0.3], 0.2); } // 버팀대
      if (Y.tube) for (const k of [-1, 1]) r.tube(STEEL, atS(s, QC, 3.9), atS(s + k * 2.4, QC - 2.6, rh(QC - 2.6) - 0.5), 0.09, 8);
      if (ci && ci % 3 === 0 && Y.roof === "gable") for (const [a, b] of [[5.2, 9.4], [9.4, 5.2]]) r.bar(FR, [s - bay, a, rh(a) - 0.16], [s, b, rh(b) - 0.16], 0.07); // 바람막이 X자
    }
    function atS(s, q, h) { return at(s, q, h); }
    if (Y.roof !== "flat") for (const q of Y.roof === "arch" ? [0.2, 2.2, 4.4, 6.6, 8.8, 10.8, 12.4] : [0.5, 1.8, 3.1, 4.9, 6.2, 7.5, 8.8, 10.1, 11.4, 12.6]) { if (q > QE) continue; r.box(Y.tube ? STEEL : FR, sA - 1, sB + 1, q - 0.07, q + 0.07, rh(q) - 0.2, rh(q) - 0.02, { caps: false }); } // 중도리

    // 바깥 기둥·받침(땅까지) + 대합실
    const yAt = (s) => at(s, 0, 0)[1] - PH, conc = Y.conc && yAt(0) - groundRaw(...[at(0, 0, 0)[0], at(0, 0, 0)[2]]) > 10.5, CQ = Q1 + 0.12, cT = -PH - deckD + 0.1, cB = cT - 4.7, CL = 46;
    for (let s = sA + 6; s < sB - 3; s += 20) {
      const c = at(s, Q1 - 0.8, 0), g = groundRaw(c[0], c[2]), road = onRoad(c[0], c[2]), hs = yAt(s) - g; const clear = !gap || Math.abs(s - gap.s) > 6;
      if (hs > 2.5) { d.bar(CON, [s, 1, -3.35], [s, Q1 + 0.1, -3.05], 1.5, 1.1); d.bar(CON, [s, Q0 - 0.5, -4.4], [s, Q1 - 0.9, -3.3], 1.2, 0.7); } // 가로보 + 헌치
      if (!road && hs > 3 && !open) { const b = [c[0], g - 1.5, c[2]], t = [c[0], c[1] - 3, c[2]]; d.beam(CON, b, t, 1.5, 1.5); d.beam("col:0x8c887e:0.95:0", [c[0], g - 0.5, c[2]], [c[0], g + 0.5, c[2]], 1.9, 1.9); void clear; }
    }
    if (conc && !open) { // 대합실: 콘크리트 틀 사이를 벽돌(타일)과 창으로 채운 2층 — 사진의 성수·구의·강변역 아래층
      const CM = Y.conc; d.strip("col:0xd7d8d4:0.8:0", -CL, CL, 0, cB, CQ, cB, [0, -1]);
      for (let s = -CL; s < CL - 1; s += 11.5) { const e = s + 11.5; d.strip(CM, s, e, CQ - 0.12, cB, CQ - 0.12, cB + 1.5, [1, 0]); d.strip(CM, s, e, CQ - 0.12, cT - 0.5, CQ - 0.12, cT, [1, 0]); d.strip("glass:0x5d7f8d:0.78", s, e, CQ - 0.2, cB + 1.5, CQ - 0.2, cT - 0.5, [1, 0]); d.strip("col:0xf3e7c4:0.9:0", s, e, CQ - 1.2, cB, CQ - 1.2, cT, [1, 0]);
        for (let i = 0; i <= 8; i++) { const x = s + (11.5 * i) / 8; d.box(WIN, x - 0.06, x + 0.06, CQ - 0.24, CQ - 0.08, cB + 1.5, cT - 0.5); } for (const h of [cB + 1.5, cB + 2.35, cT - 0.58]) d.box(WIN, s, e, CQ - 0.24, CQ - 0.07, h, h + 0.1, { caps: false });
        d.box(CON, s - 0.6, s + 0.6, CQ - 0.3, CQ + 0.25, cB - 0.5, cT + 0.4); d.bar(CON, [s + 0.6, CQ, cT - 0.35], [s + 2.4, CQ, cT + 0.15], 0.5, 0.5); d.bar(CON, [e - 0.6, CQ, cT - 0.35], [e - 2.4, CQ, cT + 0.15], 0.5, 0.5); }
      d.box(CON, CL - 0.6, CL + 0.6, CQ - 0.3, CQ + 0.25, cB - 0.5, cT + 0.4); d.box(CON, -CL, CL, CQ - 0.3, CQ + 0.3, cB - 0.55, cB, { caps: true }); d.box(CON, -CL, CL, CQ - 0.3, CQ + 0.3, cT, cT + 0.5, { caps: true });
      for (const [s, f] of [[-CL, -1], [CL, 1]]) { d.cap(CM, s, 0, CQ, cB, cB + 1.5, f); d.cap(CM, s, 0, CQ, cT - 0.5, cT, f); d.cap("glass:0x5d7f8d:0.78", s, 0, CQ, cB + 1.5, cT - 0.5, f); for (let q = 0; q < CQ; q += 1.45) d.box(WIN, s - 0.06, s + 0.06, q, q + 0.12, cB + 1.5, cT - 0.5); }
    }
    // 바깥벽 역 이름(조명 글자)
    if (!open) { const t = SG.signTex(`ext|${key}|${lineNo}`, 1024, 176, (g, w, h) => { const n = SG.stnName(key) + "역"; SG.numDot(g, h * 0.5, h * 0.5, h * 0.42, lineNo, color); g.shadowColor = "rgba(0,0,0,.35)"; g.shadowBlur = 6; SG.ko(g, n, h * 1.1, h * 0.52, h * 0.78, { color: Y.ext === "brick" || Y.ext === "orange" || Y.ext === "tealglass" ? "#fbfbf7" : "#1d2a3a", bold: 1.1, sp: 0.05, max: w - h * 1.3 }); }, { alpha: true }), m = basicTex(t, { transparent: true, alphaTest: 0.05 }); nightMats.push(m); for (const s of [-48, 30]) if (!gap || Math.abs(s + 4 - gap.s) > 14) d.panel(m, s, Q1 + 0.3, 0.98, 9.9, 1.7, 1); }

    // ── 출구 계단: 다리 → 화강암 계단 → 지붕·이름띠 ──
    const segs = [], ramps = [], psdSet = [];
    for (let s = sA; s < sB - 0.5; s += 4) { const e = Math.min(sB, s + 4), a = at(s, (Q0 + Q1) / 2, 0), b = at(e, (Q0 + Q1) / 2, 0), l = Math.hypot(b[0] - a[0], b[2] - a[2]) || 1; segs.push({ mx: (a[0] + b[0]) / 2, mz: (a[2] + b[2]) / 2, ux: (b[0] - a[0]) / l, uz: (b[2] - a[2]) / l, halfL: l * 0.54, halfW: PW * 0.52, topY: (a[1] + b[1]) / 2 }); }
    if (gap) {
      const { base, ux, uz, n, top: T, len, lat, g } = gap, HW = 1.85, X = (a, o, h) => [base[0] + ux * a + n[0] * o, h, base[1] + uz * a + n[2] * o], reach = lat - Q1;
      const hv = (a, o, h) => [ux * a + n[0] * o, h, uz * a + n[2] * o];
      const face = (b, k, v, hint) => { const [U, Vv] = uvOf(k), l1 = Math.hypot(...[0, 1, 2].map((i) => v[1][i] - v[0][i])), l2 = Math.hypot(...[0, 1, 2].map((i) => v[3][i] - v[0][i])); b.put(k, v, hint, [[0, 0], [l1 / U, 0], [l1 / U, l2 / Vv], [0, l2 / Vv]]); };
      const bx = (b, k, a0, a1, o0, o1, h0, h1, sl = 0) => { const q = (a, o, h) => X(a, o, h + sl * (a - a0)); face(b, k, [q(a0, o0, h1), q(a1, o0, h1), q(a1, o1, h1), q(a0, o1, h1)], [0, 1, 0]); face(b, k, [q(a0, o0, h0), q(a1, o0, h0), q(a1, o1, h0), q(a0, o1, h0)], [0, -1, 0]); for (const [o, f] of [[o0, -1], [o1, 1]]) face(b, k, [q(a0, o, h0), q(a1, o, h0), q(a1, o, h1), q(a0, o, h1)], hv(0, f * Math.sign(o1 - o0), 0)); for (const [a, f] of [[a0, -1], [a1, 1]]) face(b, k, [q(a, o0, h0), q(a, o1, h0), q(a, o1, h1), q(a, o0, h1)], hv(f, 0, 0)); };
      const A = HW, B = HW + len, sl = (g - T) / len, W1 = 1.5, gl = "glass:0xa9c9d3:0.3";
      // 다리와 계단참
      bx(mk, CON, -HW - 0.25, HW + 0.25, -reach - 0.35, HW + 0.2, T - 0.75, T - 0.02); face(mk, Y.floor, [X(-HW, -reach - 0.3, T), X(HW, -reach - 0.3, T), X(HW, HW, T), X(-HW, HW, T)], [0, 1, 0]); face(mk, "tactile", [X(HW - 0.95, -HW + 0.3, T + 0.014), X(HW - 0.1, -HW + 0.3, T + 0.014), X(HW - 0.1, HW - 0.3, T + 0.014), X(HW - 0.95, HW - 0.3, T + 0.014)], [0, 1, 0]);
      const sideWall = (a0, a1, o, inn, slope, h0) => { bx(mk, CON, a0, a1, o, o + inn * 0.2, h0 - 0.75, h0 + 0.02, slope); bx(mk, TILE, a0, a1, o, o + inn * 0.2, h0, h0 + W1, slope); bx(mk, "col:0x3b3f40:0.5:0.1", a0, a1, o - inn * 0.06, o + inn * 0.26, h0 + W1, h0 + W1 + 0.09, slope); const L2 = a1 - a0, m = Math.max(1, Math.round(L2 / 1.7)), P = (a, h) => X(a, o + inn * 0.1, h0 + h + slope * (a - a0)); for (let i = 0; i < m; i++) { const p0 = a0 + (L2 * i) / m, p1 = a0 + (L2 * (i + 1)) / m; face(mk, gl, [P(p0, W1 + 0.09), P(p1, W1 + 0.09), P(p1, 3.55), P(p0, 3.55)], hv(0, -inn, 0)); } for (let i = 0; i <= m; i++) { const p = a0 + (L2 * i) / m; d.beam(WIN, P(p, W1), P(p, 3.6), 0.1); } for (const h of [W1 + 0.14, 2.75, 3.6]) d.beam(WIN, P(a0, h), P(a1, h), 0.1); };
      sideWall(-HW - 0.25, HW, HW + 0.2, -1, 0, T); if (reach > 2.2) for (const a of [-HW - 0.25, HW + 0.05]) { bx(mk, TILE, a, a + 0.2, -reach, a > 0 ? -HW : HW, T, T + W1); bx(mk, WIN, a + 0.05, a + 0.15, -reach, a > 0 ? -HW : HW, 3.5 + T, 3.6 + T); face(mk, gl, [X(a + 0.1, -reach, T + W1), X(a + 0.1, a > 0 ? -HW : HW, T + W1), X(a + 0.1, a > 0 ? -HW : HW, T + 3.5), X(a + 0.1, -reach, T + 3.5)], hv(1, 0, 0)); } else { bx(mk, TILE, -HW - 0.25, -HW - 0.05, -reach, HW, T, T + W1); face(mk, gl, [X(-HW - 0.15, -reach, T + W1), X(-HW - 0.15, HW, T + W1), X(-HW - 0.15, HW, T + 3.55), X(-HW - 0.15, -reach, T + 3.55)], hv(-1, 0, 0)); }
      // 계단: 디딤판 + 챌판 + 미끄럼막이 + 옆판
      const nn = Math.max(6, Math.round((T - g) / 0.25)), rr = (T - g) / nn, tt = len / nn; for (let i = 0; i < nn; i++) { const a = A + i * tt, h = T - (i + 1) * rr; face(mk, "steps", [X(a, -HW, h), X(a, HW, h), X(a, HW, h + rr), X(a, -HW, h + rr)], hv(1, 0, 0)); face(mk, "steps", [X(a, -HW, h), X(a, HW, h), X(a + tt, HW, h), X(a + tt, -HW, h)], [0, 1, 0]); face(mk, "col:0x35393b:0.8:0.1", [X(a + tt - 0.13, -HW + 0.1, h + 0.006), X(a + tt - 0.13, HW - 0.1, h + 0.006), X(a + tt - 0.03, HW - 0.1, h + 0.006), X(a + tt - 0.03, -HW + 0.1, h + 0.006)], [0, 1, 0]); }
      face(mk, CON, [X(A, -HW - 0.2, T - 0.9), X(A, HW + 0.2, T - 0.9), X(B, HW + 0.2, g - 0.9), X(B, -HW - 0.2, g - 0.9)], [0, -1, 0]);
      for (const k of [-1, 1]) sideWall(A, B, k * (HW + 0.2), -k, sl, T);
      for (const o of [-HW + 0.18, HW - 0.18]) for (const h of [0.95, 1.25]) d.tube(STEEL, X(A - 0.4, o, T + h), X(B, o, g + h), 0.045, 8); for (let i = 0; i <= 8; i++) { const a = A + (len * i) / 8; d.tube(STEEL, X(a, 0, T + sl * (a - A)), X(a, 0, T + sl * (a - A) + 1.25), 0.05, 8); } for (const h of [0.9, 1.25]) d.tube(STEEL, X(A, 0, T + h), X(B, 0, g + h), 0.05, 8); // 난간(양옆·가운데)
      for (const f of [0.05, 0.5]) { const c = X(A + len * f, 0, 0), gg = groundRaw(c[0], c[2]), yy = T + (g - T) * f - 1; if (yy - gg > 2.5) d.beam(CON, [c[0], gg - 1, c[2]], [c[0], yy, c[2]], 1.2, 1.2); }
      // 지붕
      const E = B + 2.2, prof = Y.exit === "vault" ? [-1, -0.8, -0.5, 0, 0.5, 0.8, 1].map((k) => [k * (HW + 0.45), 3.55 + 1.75 * Math.sqrt(1 - k * k)]) : Y.exit === "glass" ? [[-HW - 0.45, 3.6], [0, 4.5], [HW + 0.45, 3.6]] : [[-HW - 0.5, 3.7], [HW + 0.5, 3.7]];
      const RM = Y.exit === "vault" ? "glass:0x58b98c:0.55" : Y.exit === "glass" ? "glass:0x9fc8cf:0.5" : "col:0x9aa0a3:0.45:0.5", RF = Y.exit === "vault" ? "col:0x2f8f5c:0.45:0.35" : WIN;
      const ax = [-HW - 0.3, A], up = (a) => (a <= A ? T : T + sl * (Math.min(a, B) - A)); for (let a = A; a < E; a += 2.2) ax.push(Math.min(E, a + 2.2));
      for (let i = 0; i < ax.length - 1; i++) { const a = ax[i], b = ax[i + 1]; for (let k = 0; k < prof.length - 1; k++) { const P = (x, p, e = 0) => X(x, p[0], up(x) + p[1] + e); face(mr, RM, [P(a, prof[k]), P(b, prof[k]), P(b, prof[k + 1]), P(a, prof[k + 1])], [0, 1, 0]); if (Y.exit === "box") { face(mr, "col:0x6f767a:0.5:0.4", [P(a, prof[k], 0.3), P(b, prof[k], 0.3), P(b, prof[k + 1], 0.3), P(a, prof[k + 1], 0.3)], [0, 1, 0]); for (const p of prof) face(mr, "col:0x6f767a:0.5:0.4", [P(a, p), P(b, p), P(b, p, 0.3), P(a, p, 0.3)], hv(0, Math.sign(p[0]), 0)); } r.beam(RF, P(b, prof[k]), P(b, prof[k + 1]), 0.1, 0.14); } for (const p of [prof[0], prof[prof.length - 1]]) r.beam(RF, X(a, p[0], up(a) + p[1]), X(b, p[0], up(b) + p[1]), 0.12, 0.16); }
      // 입구 문틀 + 이름띠 + 길가 표지
      for (const k of [-1, 1]) { bx(mk, Y.exit === "vault" ? RF : STEEL, E - 0.3, E, k * (HW + 0.25), k * (HW + 0.55), g - 0.3, g + 3.6); bx(mk, TILE, B, E - 0.3, k * (HW + 0.2), k * HW, g - 0.3, g + 0.9); }
      const cy = g + 4.0, cw = HW * 2 + 1.5, ct = basicTex(SG.signTex(`can|${key}|${exitNo}`, 1536, 264, (gg, w, h) => SG.paintCanopy(gg, w, h, { color, lineNo, cur: key, exit: exitNo, dark: Y.exit !== "box" }))); nightMats.push(ct);
      bx(mk, "col:0x4a5055:0.45:0.5", E - 0.25, E + 0.2, -cw / 2, cw / 2, cy - 0.47, cy + 0.47); const fw = hv(1, 0, 0), side = (a, o, h) => X(a, o, h), rt = ux * n[2] - uz * n[0] > 0 ? -1 : 1; // rt: 입구를 마주 보고 선 사람의 오른쪽이 n의 어느 쪽인가
      for (const [a, f] of [[E + 0.215, 1], [E - 0.265, -1]]) mk.put(ct, [side(a, (-cw / 2) * rt * f, cy - 0.44), side(a, (cw / 2) * rt * f, cy - 0.44), side(a, (cw / 2) * rt * f, cy + 0.44), side(a, (-cw / 2) * rt * f, cy + 0.44)], fw.map((v) => v * f), [[0, 0], [1, 0], [1, 1], [0, 1]]);
      const pt = basicTex(SG.signTex(`pole|${key}|${exitNo}`, 192, 768, (gg, w, h) => SG.paintPole(gg, w, h, { color, lineNo, cur: key, exit: exitNo }))); nightMats.push(pt);
      { const a = E + 0.3, o = HW + 1.35, h0 = g + 1.9, h1 = g + 6.1, w = 0.52; d.tube(STEEL, X(a, o, g - 0.3), X(a, o, h1 + 0.1), 0.09, 10); bx(mk, "col:0x3e4448:0.5:0.4", a - 0.1, a + 0.1, o - w - 0.05, o + w + 0.05, h0 - 0.05, h1 + 0.05); for (const f of [1, -1]) { const x = a + f * 0.115; mk.put(pt, [X(x, o - w * rt * f, h0), X(x, o + w * rt * f, h0), X(x, o + w * rt * f, h1), X(x, o - w * rt * f, h1)], hv(f, 0, 0), [[0, 0], [1, 0], [1, 1], [0, 1]]); } }
      for (let i = 0; i < 5; i++) { const a = E + 0.5 + i * 0.44; face(mk, "tactileBar", [X(a, -0.44, groundRaw(...[X(a, 0, 0)[0], X(a, 0, 0)[2]]) + 0.05), X(a + 0.44, -0.44, groundRaw(...[X(a, 0, 0)[0], X(a, 0, 0)[2]]) + 0.05), X(a + 0.44, 0.44, groundRaw(...[X(a, 0, 0)[0], X(a, 0, 0)[2]]) + 0.05), X(a, 0.44, groundRaw(...[X(a, 0, 0)[0], X(a, 0, 0)[2]]) + 0.05)], [0, 1, 0]); }
      const m = X(0, (HW - reach) / 2 - 0.2, 0); segs.push({ mx: m[0], mz: m[2], ux: n[0], uz: n[2], halfL: (reach + HW) / 2 + 0.7, halfW: HW + 0.3, topY: T }); const q = X(A, 0, 0); ramps.push({ sx: q[0], sz: q[2], ox: ux, oz: uz, ux: n[0], uz: n[2], len, halfW: HW + 0.1, y0: T, y1: g });
    }
    mk.flush(); mr.flush();

    // ═══ 속(가까이 가면 만든다) ═══
    lateJobs.push(() => {
      const mi = maker(inner, { cast: false }), mu = maker(psdOnly ? new THREE.Group() : roofIn, { cast: false }), d = draw(mi), r = draw(mu), full = Y.psd === "full", HD = `col:${Y.head}:0.38:0.35`, PD = `col:${Y.pdark}:0.45:0.45`, LN = `col:${new THREE.Color(color).getHex()}:0.5:0.1`, hT = full ? 3.08 : 2.05, qF = Q0 + 0.5;
      const cs = [], cSide = near(sg * TRACK), TS = (() => { // 선로(안쪽 레일 가운데) 길이로 잰 자리 → s
        const P = []; let acc = 0, zero = 0; for (let k = i0 - 2 < 0 ? 0 : i0 - 2; k < Math.min(line.length - 1, i1 + 2); k++) { const A = railSide(line[k], sg * TRACK), B = railSide(line[k + 1], sg * TRACK), l = Math.hypot(B[0] - A[0], B[1] - A[1]); P.push([acc, l, line[k].s - S00, line[k + 1].s - S00]); if (k === cSide.k) zero = acc + l * cSide.t; acc += l; }
        return (v) => { const t = v + zero; for (const p of P) if (t <= p[0] + p[1]) return p[2] + ((p[3] - p[2]) * (t - p[0])) / p[1]; return sB; }; })();
      for (let c = 0; c < METRO_CARS; c++) for (const z of DOORS) cs.push(TS(((METRO_CARS - 1) / 2 - c) * CAR + z)); cs.sort((a, b) => a - b);
      entry.doorS = cs;
      const order = (i) => (sg > 0 ? METRO_CARS * 4 - 1 - i : i), ZM = Math.max(Math.abs(cs[0]), cs[cs.length - 1]) + 1.9; void ZM;
      // 스크린도어 밑틀·머리판
      const a0 = sA + 0.1, b0 = sB - 0.1; d.box(STEEL, a0, b0, Q0 + 0.12, qF, 0.005, 0.1, { caps: false });
      if (full) { d.box(HD, a0, b0, Q0 + 0.1, qF + 0.06, hT, hT + 0.12); d.strip(HD, a0, b0, qF + 0.06, hT + 0.12, qF + 0.18, hT + 1.34, [1, 0.1]); d.strip(HD, a0, b0, Q0 + 0.1, hT + 1.34, qF + 0.18, hT + 1.34, [0, 1]); d.strip("col:0x9aa0a2:0.5:0.4", a0, b0, Q0 + 0.1, hT, Q0 + 0.1, hT + 1.34, [-1, 0]); const [l0, l1] = Y.line === "top" ? [1.12, 1.24] : [0.15, 0.27], qq = (h) => qF + 0.06 + ((h - 0.12) / 1.22) * 0.12 + 0.006; d.strip(LN, a0, b0, qq(l0), hT + l0, qq(l1), hT + l1, [1, 0.1]); d.strip("col:0x8d9294:0.5:0.3", a0, b0, qq(0.74), hT + 0.735, qq(0.74) + 0.001, hT + 0.75, [1, 0]); for (let s = a0; s < b0; s += 3.51) d.strip("col:0x9ea4a6:0.5:0.3", s, s + 0.025, qq(0.14), hT + 0.14, qq(1.34), hT + 1.34, [1, 0]); }
      const T = (k, w, h, f, o) => { const m = basicTex(SG.signTex(k, w, h, f, o), o?.alpha ? { transparent: true, alphaTest: 0.04 } : {}); return m; };
      const strip = T(`strip|${key}|${next?.k}|${prev?.k}`, 1536, 320, (g, w, h) => SG.paintStrip(g, w, h, { color, prev: prev && prev !== next ? prev.k : null, cur: key, next: next?.k })), led = T(`led|${next?.k || "end"}`, 320, 128, (g, w, h) => SG.paintLed(g, w, h, next ? { a: `${SG.stnName(next.k)} 방면 →`, b: `For ${SG.STN[next.k].en}` } : { a: "이 역이 종착역입니다", b: "Last stop" })), nos = T("nos", 512, 384, SG.paintDoorNos), push = T("push", 768, 72, SG.paintPush), map = T(`map|${key}`, 1024, 1024, (g, w, h) => SG.paintMap(g, w, h, { color, lineNo, cur: key })), ads = [0, 1, 2, 3].map((k) => T(`ad|${k}`, 1024, 512, (g, w, h) => SG.paintPoster(g, w, h, k)));
      const hq = (h) => qF + 0.06 + ((h - 0.12) / 1.22) * 0.12 + 0.03, GL = full ? `glass:${Y.leaf ? 0x3f8f90 : 0x52666b}:0.34` : "glass:0x3c4c52:0.5";
      // 문 사이 고정문
      const edges = [a0, ...cs.flatMap((c) => [c - HALF_DOOR - 0.12, c + HALF_DOOR + 0.12]), b0];
      for (let i = 0; i < edges.length; i += 2) {
        const a = edges[i], b = edges[i + 1], L2 = b - a; if (L2 < 0.3) continue; const wide = L2 > 5, nP = Math.max(1, Math.round(L2 / 1.9)), gapIx = i / 2, mid = (a + b) / 2;
        if (full) {
          for (const s of [a, b - 0.24]) d.box(PD, s, s + 0.24, Q0 + 0.14, qF + 0.02, 0.1, hT);
          const ad = wide && i && i < edges.length - 2 && gapIx % 8 === 4; if (ad) { d.box("col:0xd9dddd:0.4:0.4", mid - 2.3, mid + 2.3, Q0 + 0.2, qF + 0.02, 0.35, hT - 0.12); d.panel(ads[(gapIx >> 2) % 4], mid, qF + 0.035, 1.66, 4.3, 2.3, 1); for (const s of [mid - 2.42, mid + 2.3]) d.box(PD, s, s + 0.12, Q0 + 0.14, qF, 0.1, hT); d.strip(GL, a + 0.24, mid - 2.42, qF - 0.16, 0.1, qF - 0.16, hT, [1, 0]); d.strip(GL, mid + 2.42, b - 0.24, qF - 0.16, 0.1, qF - 0.16, hT, [1, 0]); continue; }
          for (let k = 0; k < nP; k++) { const x0 = a + 0.24 + ((L2 - 0.48) * k) / nP, x1 = a + 0.24 + ((L2 - 0.48) * (k + 1)) / nP; d.strip(GL, x0, x1, qF - 0.16, 0.34, qF - 0.16, hT - 0.1, [1, 0], { step: 9 }); d.box(PD, x0, x1, qF - 0.22, qF - 0.08, 0.1, 0.34, { caps: false }); d.box(PD, x0, x1, qF - 0.22, qF - 0.08, hT - 0.12, hT, { caps: false }); if (k) d.box(PD, x0 - 0.07, x0 + 0.07, qF - 0.22, qF - 0.08, 0.1, hT); d.box(STEEL, x0 + 0.1, x1 - 0.1, qF - 0.08, qF + 0.01, 1.38, 1.52); d.panel(push, (x0 + x1) / 2, qF + 0.018, 1.45, x1 - x0 - 0.24, 0.15, 1); }
          if (gapIx % 8 === 2) { d.box("col:0xe9ecea:0.4:0.2", mid - 0.98, mid + 0.98, qF - 0.07, qF - 0.03, 0.9, 2.86); d.panel(map, mid, qF - 0.022, 1.88, 1.9, 1.9, 1); }
        } else { // 난간형(허리 높이)
          d.box("col:0xe4e7e5:0.4:0.25", a, b, Q0 + 0.1, qF + 0.06, 0.1, hT); d.box("col:0xc9cdcc:0.35:0.5", a, b, Q0 + 0.06, qF + 0.1, hT, hT + 0.08); d.strip(LN, a, b, qF + 0.066, hT - 0.16, qF + 0.066, hT - 0.06, [1, 0]);
          if (gapIx % 4 === 1) d.panel(ads[(gapIx >> 2) % 4], mid, qF + 0.07, 1.0, Math.min(3, L2 - 0.5), Math.min(3, L2 - 0.5) / 2, 1); else { d.strip("col:0x1f2628:0.2:0.4", mid - L2 * 0.38, mid - 0.1, qF + 0.068, 0.35, qF + 0.068, hT - 0.3, [1, 0]); d.strip("col:0x1f2628:0.2:0.4", mid + 0.1, mid + L2 * 0.38, qF + 0.068, 0.35, qF + 0.068, hT - 0.3, [1, 0]); if (gapIx % 4 === 2) d.panel(map, mid + L2 * 0.2, qF + 0.08, 1.2, 1, 1, 1); } for (const s of [a, b - 0.2]) d.box("col:0xe3b32a:0.5:0.2", s, s + 0.2, Q0 + 0.12, qF + 0.075, 0.1, hT); }
      }
      cs.forEach((c, i) => { const o = order(i), car = Math.floor(o / 4), dr = o % 4, uv = [dr / 4, 1 - (car + 1) / 6, (dr + 1) / 4, 1 - car / 6];
        if (full) { d.panel(nos, c, hq(0.45) + 0.02, hT + 0.42, 0.66, 0.24, 1, { uv }); for (const k of [-0.22, 0, 0.22]) { const p = [c + 0.95 + k, hq(0.45) - 0.02, hT + 0.42], A = at(...p), B = at(p[0], p[1] + 0.07, p[2]); d.tube(DARK, A, B, 0.075, 10); mi.put("glow:0xffe7b8", [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, yy]) => at(p[0] + x * 0.045, p[1] + 0.072, p[2] + yy * 0.045)), V(c, 0, 1, 0), [[0, 0], [1, 0], [1, 1], [0, 1]]); } if (i % 2) d.panel(led, c - 1.6, hq(0.9) + 0.02, hT + 0.95, 1.35, 0.52, 1, { tilt: 0.05 }); else d.panel(strip, c, hq(0.58) + 0.035, hT + 0.9, 3.5, 0.73, 1, { tilt: 0.072 }); d.box("glow:0xfff3d6", c - 0.9, c + 0.9, qF - 0.1, qF, hT - 0.02, hT - 0.005, { caps: false }); }
        // 바닥: 문 앞 점자블록·내리는 표시
        d.strip("tactile", c - 0.88, c + 0.88, Q0 + 1.39, 0.016, Q0 + 1.83, 0.016, [0, 1]); d.strip("tactileRed", c - 1.5, c - 0.88, Q0 + 0.95, 0.02, Q0 + 1.39, 0.02, [0, 1]); d.strip("tactileRed", c + 0.88, c + 1.5, Q0 + 0.95, 0.02, Q0 + 1.39, 0.02, [0, 1]);
        const tri = (x, q, dq, k) => mi.put(k, [at(x - 0.34, q, 0.02), at(x + 0.34, q, 0.02), at(x, q + dq, 0.02), at(x, q + dq, 0.02)], [0, 1, 0], [[0, 0], [1, 0], [0.5, 1], [0.5, 1]]); tri(c, Q0 + 2.35, -0.44, "col:0x2f3336:0.7:0"); for (const k of [-1.85, 1.85]) tri(c + k, Q0 + 1.95, 0.5, `col:${new THREE.Color(color).getHex()}:0.7:0`); });
      // 벽: 알약 역명판 + 이웃 역 띠, 의자, 시간표, 안내
      const pill = T(`pill|${key}`, 1024, 320, (g, w, h) => SG.paintPill(g, w, h, { color, cur: key }), { alpha: true }), bL = T(`band|${next?.k}|l`, 1024, 176, (g, w, h) => SG.paintBand(g, w, h, { color, nb: next?.k, left: true })), bR = T(`band|${prev?.k}|r`, 1024, 176, (g, w, h) => SG.paintBand(g, w, h, { color, nb: prev && prev !== next ? prev.k : null, left: false })), tt = T(`tt|${key}|${toward.to}`, 512, 768, (g, w, h) => SG.paintTimetable(g, w, h, { color, cur: key, to: toward.to }));
      const spots = [-78, -52, -26, 2, 28, 54, 80].map((s) => sA + 2.5 + 8 * (Math.round((s - sA - 6.5) / 8)) + 4).filter((s) => s > sA + 6 && s < sB - 6 && shut(s) && !psdOnly && !(gap && Math.abs(s - gap.s) < 8.5));
      for (const [i, s] of spots.entries()) { const q = Q1 - 0.36, h = 2.62; d.box(`col:${new THREE.Color(color).multiplyScalar(0.55).getHex()}:0.5:0.2`, s - 5.6, s + 5.6, q, q + 0.1, h - 0.24, h + 0.24); for (const [k, m] of [[-1, bL], [1, bR]]) { const right = -1 * sg * k; d.panel(m, s + right * 3.55, q - 0.012, h, 3.9, 0.47, -1); } d.panel(pill, s, q - 0.09, h, 3.3, 1.03, -1); d.box("col:0xd7dad8:0.4:0.4", s - 1.45, s + 1.45, q - 0.07, q + 0.02, h - 0.38, h + 0.38); for (const k of [-5.3, 5.3]) d.post(STEEL, s + k, q + 0.05, 0, h + 0.24, 0.06, 8);
        // 긴 의자(스테인리스 다리 + 나무 앉는 판)
        for (const k of [-1.85, 1.85]) { const c = s + k; for (const x of [-1.2, 1.2]) { for (const q of [Q1 - 1.3, Q1 - 0.5]) d.box(STEEL, c + x - 0.04, c + x + 0.04, q - 0.04, q + 0.04, 0, 0.58); d.box(STEEL, c + x - 0.04, c + x + 0.04, Q1 - 1.35, Q1 - 0.45, 0.5, 0.58); } for (let j = 0; j < 4; j++) d.box(name === "용답" ? STEEL : name === "건대입구" || name === "잠실나루" || name === "신답" ? "col:0x1f8a55:0.5:0.1" : "col:0xa9733f:0.55:0.02", c - 1.55, c + 1.55, Q1 - 1.4 + j * 0.235, Q1 - 1.2 + j * 0.235, 0.58, 0.66); d.tube(STEEL, at(c - 1.55, Q1 - 0.5, 1.15), at(c + 1.55, Q1 - 0.5, 1.15), 0.05, 8); for (const x of [-1.2, 0, 1.2]) d.tube(STEEL, at(c + x, Q1 - 0.5, 0.6), at(c + x, Q1 - 0.5, 1.15), 0.04, 6); }
        if (i % 3 === 1) { d.box(STEEL, s + 5.0, s + 6.3, Q1 - 0.34, Q1 - 0.26, 1.0, 2.96); d.panel(tt, s + 5.65, Q1 - 0.35, 1.98, 1.2, 1.8, -1); }
        if (i % 3 === 0) { const x = s + 5.3; d.box("col:0xc8201c:0.5:0.1", x - 0.3, x + 0.3, Q1 - 0.75, Q1 - 0.3, 0, 0.95); d.box("col:0xf2f3f1:0.5:0.1", x - 0.25, x + 0.25, Q1 - 0.765, Q1 - 0.75, 0.5, 0.85); for (const [k, col] of [[1, 0x2a6fb0], [1.7, 0x3c9a52]]) { d.post(STEEL, x + k, Q1 - 0.65, 0, 1.1, 0.27, 16); d.post(`col:${col}:0.5:0.1`, x + k, Q1 - 0.65, 0.95, 1.12, 0.285, 16); } }
        if (i % 3 === 2) { const x = s + 5.6; d.box("col:0xd9262b:0.45:0.1", x - 0.42, x + 0.42, Q1 - 0.8, Q1 - 0.3, 0, 2.7); d.panel(T("sos", 192, 640, (g, w, h) => { g.fillStyle = "#d9262b"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.fillRect(14, 210, w - 28, 300); SG.en(g, "SOS", w / 2, 90, 74, { align: "center", color: "#fff", weight: 800 }); SG.ko(g, "비상 통화", w / 2, 160, 34, { align: "center", color: "#fff" }); g.fillStyle = "#22272b"; g.fillRect(44, 240, w - 88, 90); g.fillStyle = "#d9262b"; g.beginPath(); g.arc(w / 2, 400, 32, 0, 7); g.fill(); SG.ko(g, "누르고 말하세요", w / 2, 470, 22, { align: "center" }); }), x, Q1 - 0.81, 1.5, 0.8, 2.34, -1); } }
      // 천장에 매단 것: 방면·나가는 곳·행선 안내·등·CCTV·스피커 (지붕과 함께 숨는다)
      const QM = (Q0 + 1.5 + Q1) / 2, ceil = rh(QM) - 0.3, hang = (s, q, w, h0) => { for (const k of [-0.36, 0.36]) r.tube(DARK, at(s, q + k * w, h0), at(s, q + k * w, rh(q + k * w) - 0.25), 0.035, 6); };
      const tw = T(`tw|${key}|${toward.to}`, 1536, 192, (g, w, h) => SG.paintToward(g, w, h, { color, lineNo, to: toward.to, toEn: toward.toEn })); const exs = [exitNo, String(+exitNo + (sg > 0 ? -1 : 1) || 2)].sort();
      for (const s of psdOnly ? [] : [-70, -38, 14, 62]) { if (s < sA + 4) continue; const w = Math.min(4.6, PW - 1); hang(s, QM, w, 3.95); r.box(DARK, s - 0.09, s + 0.09, QM - w / 2, QM + w / 2, 3.38, 3.96); for (const k of [-1, 1]) r.cross(tw, s + k * 0.1, QM, 3.67, w, 0.575, k); }
      if (gap) for (const s of [gap.s - 34, gap.s - 13, gap.s + 13, gap.s + 34]) { if (s < sA + 4 || s > sB - 4) continue; const w = Math.min(5, PW - 0.9); hang(s, QM, w, 4.1); r.box(DARK, s - 0.1, s + 0.1, QM - w / 2, QM + w / 2, 3.44, 4.1); for (const k of [-1, 1]) { const to = Math.sign(gap.s - s), ahead = to === -k; r.cross(T(`ex|${exs}|${ahead ? "u" : "d"}`, 1536, 192, (g, W2, H2) => SG.paintExit(g, W2, H2, { dir: ahead ? -90 : 90, exits: exs, lift: true })), s + k * 0.11, QM, 3.77, w, 0.625, k); } }
      if (gap) { const q = Q1 - 0.4; d.panel(T(`exw|${exs}`, 1536, 192, (g, w, h) => SG.paintExit(g, w, h, { dir: -90, exits: exs })), gap.s, Q1 - 0.24, 3.42, 4.3, 0.54, -1); d.box(DARK, gap.s - 2.2, gap.s + 2.2, Q1 - 0.22, Q1 - 0.05, 3.1, 3.72); d.box("col:0x0c8f4d:0.5:0.1", gap.s + 2.6, gap.s + 3.4, q - 0.05, q + 0.05, 3.05, 3.4); d.panel(T("fire", 256, 112, (g, w, h) => { g.fillStyle = "#0c8f4d"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.fillRect(150, 14, 88, 84); g.fillStyle = "#0c8f4d"; g.fillRect(162, 24, 64, 74); g.fillStyle = "#fff"; g.beginPath(); g.arc(104, 26, 11, 0, 7); g.fill(); g.strokeStyle = "#fff"; g.lineWidth = 11; g.lineCap = "round"; g.beginPath(); g.moveTo(100, 42); g.lineTo(88, 66); g.lineTo(110, 82); g.lineTo(104, 102); g.moveTo(88, 66); g.lineTo(66, 92); g.moveTo(98, 46); g.lineTo(126, 58); g.moveTo(98, 46); g.lineTo(74, 56); g.stroke(); SG.arrow(g, 34, 56, 40, 0, "#fff", 0.2); }), gap.s + 3, q - 0.06, 3.225, 0.78, 0.33, -1);
        // 계단까지 이어지는 점자블록
        d.strip("tactileBar", gap.s - 0.22, gap.s + 0.22, Q0 + 1.85, 0.014, Q1 + 0.2, 0.014, [0, 1]); d.strip("tactile", gap.s - 0.66, gap.s + 0.66, Q0 + 1.85, 0.018, Q0 + 2.5, 0.018, [0, 1]); }
      // 행선 안내 게시기: 이로이가 있는 승강장은 실제로 오는 열차를 보여 준다
      const lcdDraw = { rows: [["이번 열차", "잠시만요"], ["다음 열차", "—"]], clock: "--:--", route: [] }, lcdTex = SG.signTex(null, 1280, 400, (g, w, h) => SG.paintLcd(g, w, h, { color, lineNo, title: `${SG.stnName(key)} · ${toward.to.split(" · ")[0]} 방면`, ...lcdDraw })), lcdM = basicTex(lcdTex);
      { const ch = []; for (const l of [byDir[byDir.length - 1], null, byDir[0]]) ch.push(l ? { n: SG.stnName(l.k) } : { n: SG.stnName(key), cur: true }); lcdDraw.route = next ? (prev && prev !== next ? [ch[0], ch[1], ch[2]] : [ch[1], ch[2]]) : [ch[0], ch[1]]; lcdTex.userData.draw(); }
      for (const s of [-20, 46]) { const w = Math.min(4.9, PW - 0.8), hh = w * 0.3125; hang(s, QM, w * 0.8, 4.35 + hh / 2); r.box("col:0x1a1c1f:0.4:0.4", s - 0.24, s + 0.24, QM - w / 2 - 0.1, QM + w / 2 + 0.1, 4.2 - hh / 2 - 0.1, 4.2 + hh / 2 + 0.1); for (const k of [-1, 1]) r.cross(lcdM, s + k * 0.25, QM, 4.2, w, hh, k); }
      const ql = Y.roof === "flat" ? [Q0 + 1.6, Q1 - 1.6] : [Q0 + 1.3, Q1 - 2.2]; for (const q of ql) { const h = rh(q) - (Y.roof === "flat" ? 0.06 : 0.85); r.box("col:0xd5d9d8:0.5:0.4", sA + 1, sB - 1, q - 0.13, q + 0.13, h, h + 0.1, { caps: false }); for (let s = sA + 2; s < sB - 3; s += 3.2) r.box("glow:0xffffff", s, s + 2.4, q - 0.09, q + 0.09, h - 0.05, h, { caps: false }); if (Y.roof !== "flat") for (const s of cols) r.bar(DARK, [s, q, h + 0.1], [s, q, rh(q) - 0.4], 0.04); }
      for (const q of [Q1 - 1.25, Q1 - 1.05]) r.tube("col:0xe9ebe9:0.5:0.2", at(sA + 1, q, rh(q) - 0.62), at(sA + 1.01, q, rh(q) - 0.62), 0.05, 6), r.box("col:0xe4e7e5:0.5:0.2", sA + 1, sB - 1, q - 0.05, q + 0.05, rh(q) - 0.68, rh(q) - 0.58, { caps: false }); // 전선관
      cols.forEach((s, i) => { if (i % 3 === 1) { const q = QC - 0.55, h = 4.35; r.box("col:0xd9dcda:0.5:0.2", s - 0.12, s + 0.12, q - 0.35, q + 0.1, h, h + 0.22); r.box(DARK, s - 0.08, s + 0.08, q - 0.37, q - 0.35, h + 0.04, h + 0.18); } if (i % 4 === 2) { r.box("col:0x4b5054:0.6:0.3", s + 0.3, s + 0.9, QC - 0.5, QC - 0.15, 4.2, 4.9); } if (i % 3 === 0 && !open && !bigc) { const A = [s, QC - 0.35, 4.6]; r.bar("col:0x6c7174:0.5:0.4", A, [s, QC - 1.05, 4.55], 0.5, 0.26); } });

      mi.flush(); mu.flush();
      // 움직이는 문짝
      const gW = HALF_DOOR, gH = hT - (full ? 0.14 : 0.2), geo = new THREE.PlaneGeometry(1, 1), leafs = [-1, 1].map((m) => { const im = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ map: SG.signTex(`leaf|${name}|${m}`, 256, full ? 768 : 384, (g, w, h) => SG.paintLeaf(g, w, h, { m, frame: full ? (Y.pdark === 0xe9ecec ? "#2f7f80" : "#3d4247") : "#d3d7d6", glass: Y.leaf || undefined, trim: full ? null : "#e3b32a", half: !full }), { alpha: true }), transparent: true, side: DS, roughness: 0.15, metalness: 0.25, depthWrite: false }), cs.length); im.name = "스크린도어_문짝"; im.userData.noCollide = true; im.renderOrder = 3; im.frustumCulled = false; inner.add(im); return im; });
      const mtx = new THREE.Matrix4(), quat = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), v3 = new THREE.Vector3(), sc = new THREE.Vector3(gW * W, gH * W, 1), base = cs.map((c) => { const p = at(c, qF - 0.1, 0.1 + gH / 2), f = dirs(c); return { p, yaw: Math.atan2(f.n[0], f.n[2]), r: [f.n[2], -f.n[0]] }; }); // r: 승강장에서 선로를 볼 때 오른쪽(판의 +x)
      let last = -1; const set = (o) => { if (Math.abs(o - last) < 0.002) return; last = o; leafs.forEach((im, j) => { const m = j ? 1 : -1; base.forEach((b, i) => { const k = m * (gW / 2 + o * gW * 0.95), q = o > 0 ? -0.1 : 0; quat.setFromAxisAngle(up, b.yaw); im.setMatrixAt(i, mtx.compose(v3.set((b.p[0] + b.r[0] * k + (q * b.r[1] * -1) * 0) * W, b.p[1] * W, (b.p[2] + b.r[1] * k) * W), quat, sc)); }); im.instanceMatrix.needsUpdate = true; }); };
      set(0); entry.psdSet = set;
      entry.lcd = (o) => { Object.assign(lcdDraw, o); lcdTex.userData.draw(); };
    });
    const c = at(0, (Q0 + Q1) / 2, 0), tk = at(0, TRACK, 0), entry = { name: st.name, metro: true, line: lineNo, cx: at(0, 0, 0)[0], cz: at(0, 0, 0)[2], radius: 200, segs, ramps, roof: roofG, roofY: c[1] + 4.7, inner, track: [tk[0], tk[2]], toward: toward.to, psdSet: null, lcd: null, at, dirs, q0: Q0, q1: Q1, sA, sB, sg, gapS: gap ? gap.s : null, open, doorS: null, rh: Y.roof === "flat" ? () => 5.2 : rh };
    if (psdOnly) { entry.psdOnly = true; entry.segs = []; entry.ramps = []; }
    void psdSet; out.push(entry);
  }
  let made = false; const ensure = () => { if (made) return false; made = true; lateJobs.forEach((f) => f()); return true; };
  for (const e of out) { e.ensure = ensure; e.isMade = () => made; }
  void info; addMesh(root);
  return out;
}
