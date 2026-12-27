// 금호초등학교 · 열린금호교육문화관 블록 자리와 높이(raw: x 동, z 남, 높이는 우리집 = 0)
// 가로 1m = 1.5 raw(네이버 지도 17.64배 화면: x = -649 + (px-925)*0.2775, z = 227.3 + (py-447)*0.274), 세로도 1m = 1.5 raw
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
const N = JSON.parse(fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), "natural.json"), "utf8"));
export const nat = (x, z) => { const u = Math.max(0, Math.min(N.cols - 1.001, (x - N.x0) / N.c)), v = Math.max(0, Math.min(N.rows - 1.001, (z - N.z0) / N.c)), c = u | 0, r = v | 0, p = u - c, q = v - r, i = r * N.cols + c, d = N.d; return (d[i] * (1 - p) + d[i + 1] * p) * (1 - q) + (d[i + N.cols] * (1 - p) + d[i + N.cols + 1] * p) * q; };
export const inP = (x, z, P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if (P[i][1] > z !== P[j][1] > z && x < ((P[j][0] - P[i][0]) * (z - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
const mix = (a, b, t) => a + (b - a) * t, cl = (t) => Math.max(0, Math.min(1, t)), sm = (t) => ((t = cl(t)), t * t * (3 - 2 * t));
// 꺾은선에 가장 가까운 점: {d 거리, h 셋째 값 보간, s 처음부터 길이, x, z}
export function near(L, x, z, closed) { let b = { d: 1e9 }, acc = 0; const n = L.length; for (let i = 0; i < (closed ? n : n - 1); i++) { const A = L[i], B = L[(i + 1) % n], dx = B[0] - A[0], dz = B[1] - A[1], l2 = dx * dx + dz * dz, l = Math.sqrt(l2), t = l2 ? cl(((x - A[0]) * dx + (z - A[1]) * dz) / l2) : 0, px = A[0] + dx * t, pz = A[1] + dz * t, d = Math.hypot(x - px, z - pz); if (d < b.d) b = { d, h: mix(A[2] ?? 0, B[2] ?? 0, t), s: acc + l * t, x: px, z: pz, i }; acc += l; } return b; }
export const strip = (L, w0, w1 = w0) => { const a = [], b = []; L.forEach((p, i) => { const q = L[Math.max(0, i - 1)], r = L[Math.min(L.length - 1, i + 1)], l = Math.hypot(r[0] - q[0], r[1] - q[1]), n = [-(r[1] - q[1]) / l, (r[0] - q[0]) / l]; a.push([p[0] + n[0] * w0, p[1] + n[1] * w0]); b.push([p[0] - n[0] * w1, p[1] - n[1] * w1]); }); return [...a, ...b.reverse()]; }; // w0 = 진행 방향 오른쪽(남→서)
const bez = (a, k, b, n = 8) => Array.from({ length: n + 1 }, (_, i) => { const t = i / n; return [0, 1].map((j) => (1 - t) ** 2 * a[j] + 2 * t * (1 - t) * k[j] + t * t * b[j]); });

// ── 도로 ── (map_data.js에 넣는 값)
export const TAG = "// [금호초블록]";
export const ROADS = [
  { a: [-649.9, 284.9], b: [-649.8, 463.6], width: 9.5, sidewalk: 5, kind: "school", signalB: false, n: "금호산길" },
  { a: [-649.8, 463.6], b: [-663.4, 708.1], width: 9.5, curve: [-649.5, 504.5], sidewalk: 5, kind: "school", signalA: false, n: "금호산길 남쪽" },
  { a: [-649.8, 463.6], b: [-603.5, 465.4], width: 7, sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false, n: "금호산12길 계단 아래" },
  { a: [-483.6, 227.3], b: [-479, 340], width: 9.5, curve: [-480.8, 283], sidewalk: 4.5, lanes: 2, kind: "school", swStyle: "red", n: "무수막길" },
  { a: [-479, 340], b: [-466, 430], width: 9.5, curve: [-477.8, 394], sidewalk: 4.5, lanes: 2, kind: "school", swStyle: "red", n: "무수막길" },
  { a: [-466, 430], b: [-441, 471], curve: [-460.7, 446.2], width: 9.5, sidewalk: 4.5, lanes: 2, kind: "school", swStyle: "red", n: "무수막길" },
  { a: [-441, 471], b: [-406.9, 492.9], width: 11, sidewalk: 4, lanes: 2, n: "무수막길" },
  { a: [-441, 471], b: [-505, 476.6], width: 6.5, curve: [-452, 479.5], sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false, n: "금호산12길 계단 위" },
  { a: [-505, 476.6], b: [-574.5, 466.6], width: 6.5, curve: [-543, 475], sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false, n: "금호산12길 계단 위" },
  { a: [-466, 430], b: [-412.8, 294.8], width: 5.5, curve: [-452, 408], sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false, n: "무수막16길" },
  { a: [-441, 471], b: [-380.6, 321], width: 5.5, curve: [-428, 448], sidewalk: 1, lanes: 1, kind: "school", signalA: false, signalB: false, n: "학교 앞 골목" },
];
// 둘레 빈 땅 채우기(자동 주택가)
export const FILL = [
  { name: "채움 금호동 학교 앞", style: "town", shops: true, floors: [3, 5], pts: [[-471, 256], [-425, 303], [-352, 345], [-275, 353], [-216, 363], [-181, 405], [-200, 480], [-237, 590], [-290, 580], [-335, 535], [-400, 486], [-432, 462], [-455, 425], [-467, 390], [-470, 340]] },
  { name: "채움 금호동 학교 뒤", style: "town", shops: true, floors: [3, 5], pts: [[-560, 484], [-505, 488], [-455, 488], [-430, 492], [-400, 514], [-345, 562], [-318, 600], [-330, 626], [-430, 612], [-520, 628], [-560, 632]] },
];
// 게임 지형을 고치는 길: [x, z, 높이]. 나머지 둘레 길은 원래 지형 높이 그대로
export const WR = [[-649.9, 284.9, 12.3], [-649.9, 300, 12.7], [-649.9, 340, 13.2], [-649.9, 400, 13.7], [-649.8, 463, 14.1], [-649.9, 495, 14.5], [-650.8, 530, 15]];
export const ST = [[-649.8, 463.6, 14.1], [-603.5, 465.4, 14.4], [-597, 465.6, 14.4]];
export const UP = [...bez([-441, 471], [-452, 479.5], [-505, 476.6], 8), ...bez([-505, 476.6], [-543, 475], [-574.5, 466.6], 8).slice(1)].map((p) => [...p, 0]);
{ const H = [[0, 15.9], [10, 16.6], [30, 18.9], [52, 21.4], [64, 22.1], [100, 22.9], [140, 22.6]]; let s = 0; UP.forEach((p, i) => { if (i) s += Math.hypot(p[0] - UP[i - 1][0], p[1] - UP[i - 1][1]); let k = 0; while (k < H.length - 2 && H[k + 1][0] < s) k++; p[2] = mix(H[k][1], H[k + 1][1], cl((s - H[k][0]) / (H[k + 1][0] - H[k][0]))); }); }
const FALL = 34;
export function outer(x, z) { // 단지 밖 땅: [높이, 비중]
  const R = [[WR, 11.5], [ST, 5.5], [UP, 5.5]].map(([L, w]) => { const q = near(L, x, z); let f = 1 - sm((q.d - w) / FALL); if (L === WR) f *= sm((z - 285) / 12) * sm((530 - z) / 30); if (L === UP) f *= sm(q.s / 22); return [q.h, f, Math.max(0, q.d - w)]; });
  const W = Math.max(...R.map((r) => r[1])); if (W <= 0) return [nat(x, z), 0]; let a = 0, b = 0; for (const [h, f, d] of R) { const k = f / (0.3 + d * d); a += h * k; b += k; } return [a / b, W];
}
export const out = (x, z) => { const [h, w] = outer(x, z), n = nat(x, z); return n + (h - n) * w; };

// ── 단지 둘레(보도 안쪽 선) ──
const off = (L, d) => L.map((p, i) => { const q = L[Math.max(0, i - 1)], r = L[Math.min(L.length - 1, i + 1)], l = Math.hypot(r[0] - q[0], r[1] - q[1]); return [p[0] + (-(r[1] - q[1]) / l) * d, p[1] + ((r[0] - q[0]) / l) * d]; });
const E1 = off(bez([-483.6, 227.3], [-480.8, 283], [-479, 340], 6), 9.25).slice(1), E2 = off(bez([-479, 340], [-477.8, 394], [-466, 430], 8), 9.25).slice(1), S1 = off(UP, 4.25);
export const EDGE = [[-639.9, 293], [-639.2, 290], [-633.2, 286.6], [-628, 279.2], [-592.6, 215.6], [-589, 209.6], [-584, 206.9], [-574, 206.4], [-507, 213.2], [-503, 216], [-497, 224.8], [-493.6, 232.5], ...E1, ...E2, [-473, 435], [-452.6, 469.6],
  ...S1.filter((p) => p[0] < -457 && p[0] > -574), [-574.6, 462.2], [-574.6, 470.4], [-602.8, 469.8], [-602.8, 460], [-639.9, 459.4]].map((p) => p.map((v) => +v.toFixed(2)));

// ── 건물 ──
export const P0 = 26, YARD = 22.5; // 운동장, 유치원 앞마당
export const frame = (o, a) => { const s = [Math.sin(a), Math.cos(a)], t = [Math.cos(a), -Math.sin(a)]; return (S, T) => [o[0] + s[0] * S + t[0] * T, o[1] + s[1] * S + t[1] * T]; }; // S = 남쪽으로, T = 동쪽으로
export const MH = frame([-626, 317.5], -0.0802); // 문화관
export const KG = frame([-572, 440.7], -0.036); // 유치원(T 0→100, S 0→16.6)
export const AUD = [-573.5, 265, 23], RING = [-571, 265, 14.5, 28];
export const MAIN = [[-548.5, 234.2], [-505.6, 237.6], [-507.2, 262], [-509, 306], [-551, 302.4]];

// ── 바닥 구역 ──
const field = [[-549, 317], [-500.5, 321.5], [-510, 419.5], [-558.5, 415]];
export const FIELD = field;
export const RAMP = [[-595.5, 217.6, 7.3], [-588, 222.6, 8.3], [-560, 226.2, 12.6], [-534, 228.3, 16.6], [-514, 229.2, 18.5], [-506.4, 230.8, 19], [-501.4, 236, 19.6], [-500.8, 247, 20.4], [-501, 285, 24], [-500.3, 306, 25.8], [-496.6, 325, 26], [-496.4, 345, 25], [-495, 370, 22.6], [-491, 390, 20.6], [-486, 408, 18.9], [-481, 421, 17.7]];
export const RW = 3.7;
export const STAIR = { x0: -607.5, x1: -602.2, z0: 281, z1: 309 }; // 광장 → 운동장 계단
export const plazaY = (x, z) => 13 - Math.max(0, 291 - z) * 0.052;
export const RB = { x0: -602, x1: -575, y0: 14.4, y1: 22.6, n: 40 }; // 무지개 계단
export const PST = [[-633.2, 286.6], [-628, 279.2], [-611.6, 249.8]], PSI = [[-629.6, 289.4], [-624, 281.4], [-607.6, 252]]; // 광장 앞 돌계단 아래·위 줄
const edgeX = (z) => { for (let i = 0; i < EDGE.length; i++) { const a = EDGE[i], b = EDGE[(i + 1) % EDGE.length]; if (a[0] > -500 && b[0] > -500 && (a[1] - z) * (b[1] - z) <= 0 && a[1] !== b[1]) return [a[0] + ((b[0] - a[0]) * (z - a[1])) / (b[1] - a[1]), z]; } };
const RS = strip(RAMP, RW), RN = RAMP.length, GP = [[-479.4, 438.4], [-485.6, 430.4], [-487.4, 424]], S_EDGE = EDGE.slice(EDGE.findIndex((p) => p[0] === -452.6), EDGE.findIndex((p) => p[0] === -574.6) + 1);
const mh = (...a) => a.map(([s, t]) => MH(s, t));
const zs = [
  ["ramp", strip(RAMP, RW), (x, z) => near(RAMP, x, z).h, "asph"],
  ["gate", [RS[RN - 1], RS[RN], ...EDGE.filter((p) => p[0] > -500 && p[1] > RS[RN][1] + 0.5 && p[1] < 438.5), edgeX(438.9), ...GP], (x, z) => { const e = near(EDGE, x, z, true); return mix(out(e.x, e.z) + 0.45, near(RAMP, x, z).h, cl(e.d / 6)); }, "asph"],
  ["rainbow", [[RB.x0, 462.6], [RB.x1, 462.6], [RB.x1, 467.9], [RB.x0, 467.9]], (x) => mix(RB.y0, RB.y1, (x - RB.x0) / (RB.x1 - RB.x0)), null],
  ["stair", [[STAIR.x0, STAIR.z0], [STAIR.x1, STAIR.z0], [STAIR.x1, STAIR.z1], [STAIR.x0, STAIR.z1]], (x, z) => mix(plazaY(x, STAIR.z0), P0, cl((z - STAIR.z0) / (STAIR.z1 - STAIR.z0))), null],
  ["deck", [[-607.5, 309], [-602.2, 309], [-602.2, 302.8], [-560, 302.4], [-560, 319], [-607.5, 317.6]], P0, "granite"],
  ["house", [[-639.9, 421], [-591.2, 421], [-591.2, 459.8], [-639.9, 459.4]], (x) => 14.1 + (x + 640) * 0.006, "conc"],
  ["lane", [[-602.8, 460], [-591.2, 459.8], [-591.2, 462.6], [-602, 462.6], [-602, 467.9], [-602.8, 469.8]], 14.4, "conc"],
  ["apron", [[-639.9, 408.4], [-622, 408.4], [-622, 421], [-639.9, 421]], () => 14, "asph"],
  ["yard", [[-590, 458.8], [-572.6, 457.4], [-472.8, 461], [-471.4, 444], edgeX(443.6), ...S_EDGE], (x) => (x > -500 ? mix(YARD, 19.6, sm((x + 500) / 34)) : mix(YARD, 23.9, sm((-522 - x) / 28))), "turf"],
  ["ecourt", [[-509.5, 423], RS[RN - 1], ...GP.slice().reverse(), edgeX(438.9), edgeX(443.6), [-471.4, 444], [-512, 442.6], [-512, 424.6]], 20.4, "granite"],
  ["ground", [[-551, 302.4], [-509, 306], [-504.6, 306.4], [-499.2, 320.9], [-508.8, 421], [-509.5, 423], [-512, 424.6], [-512, 460], [-572.6, 457.6], [-590, 458.8], [-590, 421], ...mh([97, 40.6], [95, 40.2], [20, 40.2], [20, 62], [0, 62]), [-560, 302.4]], P0, "dirt"],
  ["planter", [[-639.9, 306], ...mh([-9.5, -1], [-1, 0], [87, 0]), [-632.6, 408.4], [-639.9, 408.4]], (x, z) => near(WR, x, z).h + 1.5, "turf"],
  ["psteps", [...PST, ...PSI.slice().reverse()], (x, z) => { const a = near(PST, x, z), b = near(PSI, x, z), t = a.d / (a.d + b.d + 1e-6); return mix(out(a.x, a.z) + 0.45, plazaY(b.x, b.z), t); }, null],
  ["plaza", [[-639.9, 293], [-639.2, 290], [-633.2, 286.6], [-628, 279.2], [-611.6, 249.8], [-604, 254.4], [-596, 262], [-596, 281], [-602.2, 281], [-602.2, 281], [-607.5, 281], [-607.5, 317.6], ...mh([0, 1], [-9.5, -1]), [-639.9, 306]], plazaY, "asph"],
];
export const ZONES = zs.map(([name, P, y, mat]) => ({ name, P, y: typeof y === "number" ? () => y : y, mat }));
export const zone = (n) => ZONES.find((q) => q.name === n);
// 구역 밖(옹벽·비탈·화단): 둘레 쪽 높이와 안쪽 구역 높이를 거리로 잇는다
const rampN = (x, z) => near(RAMP, x, z);
export function wallTop(x, z) { // 둘레선에 선 담·옹벽 윗면
  const o = out(x, z);
  if (z < 236 && x > -590) return o + 0.45; // 금호산14길 산책길
  if (x > -520 && z < 436) return o + (z < 262 ? 5 : z < 395 ? 6.2 : mix(6.2, 1.6, cl((z - 395) / 36))); // 무수막길 옹벽
  if (x > -475 && z >= 436) return Math.max(o + 1.2, mix(20, 19.6, cl((z - 436) / 30)));
  if (z > 455 && x > -575) return Math.max(o + 0.4, YARD);
  return o + 0.45;
}
export function floorY(x, z) { for (const q of ZONES) if (inP(x, z, q.P)) return q.y(x, z); return fallback(x, z); }
export function fallback(x, z) {
  if (z < 232 && x > -588 && x < -504) { // 금호산14길 쪽 블록 옹벽 2단
    const e = near(EDGE, x, z, true), g = out(e.x, e.z) + 0.45, r = rampN(x, z); if (e.d < 5.4) return g; const t2 = Math.min(g + 3.4, r.h); return r.d - RW > 1.6 ? t2 : Math.min(r.h, t2 + 1.2);
  }
  const e = near(EDGE, x, z, true), he = wallTop(e.x, e.z); let dz = 1e9, hz = 0; for (const q of ZONES) { if (q.name === "planter" || q.name === "house" || q.name === "lane" || q.name === "apron" || q.name === "rainbow" || q.name === "stair") continue; const n = near(q.P, x, z, true); if (n.d < dz) (dz = n.d), (hz = q.y(n.x, n.z)); }
  return (he * (dz + 1e-3) + hz * e.d) / (dz + e.d + 1e-3);
}
export const inside = (x, z) => inP(x, z, EDGE);
