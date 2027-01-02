// 옥수역 일대 배치 — 게임 raw 좌표(위성 캡처를 맞춰 잰 값). 모델 생성(build_oksu.mjs)과 맵 넣기(apply_map.mjs)가 같이 쓴다.
export const O = [-912, 2296]; // 모델 원점(raw) = 사거리 한가운데
export const BASE = -47; // 사거리 땅 높이(우리집 = 0). 모델 y=0
export const PIT = -8.5; // 한강 둔치(모델 y)
export const DECK = 20; // 동호대교 차도 윗면(모델 y)
export const RAIL3 = 19.5; // 3호선 레일 윗면(모델 y)
export const RAILJ = 0.62; // 경의중앙선 레일 윗면(모델 y)
export const ROAD_OFF = 24.5; // 3호선 가운데 → 동호대교 한쪽 차도 가운데
export const PTS = {
  C3: [[-1026, 1720], [-1025, 1800], [-1022, 1879.9], [-1015.8, 1960.2], [-1006.5, 2030], [-996.3, 2079.9], [-991.4, 2099.8], [-980.3, 2140.4], [-974.4, 2160.5], [-960.9, 2201], [-952.3, 2221.4], [-943.1, 2241.3], [-933.6, 2261.8], [-923.5, 2282], [-912.8, 2301.9], [-901.7, 2322], [-891.1, 2341.8], [-880.4, 2361.6], [-858.5, 2401.4], [-836.7, 2440.9], [-803.3, 2500.1], [-775.8, 2549.5], [-748.8, 2599.1], [-727.1, 2638.6], [-712.4, 2665.3], [-683.9, 2717.5], [-640.6, 2797], [-608.1, 2856.7], [-583.9, 2901.5], [-413.1, 3209.8], [-294.4, 3421.8], [-274.7, 3457.1], [-225.8, 3548.4], [-176, 3639.1], [-108.5, 3759.5], [20, 3985]], // 기준 지도에 맞춘 선(align_line3.mjs)
  J: [[-120, 1880], [-200, 1965], [-300, 2055], [-400, 2137], [-500, 2222], [-608, 2318], [-668, 2364], [-728, 2410], [-786, 2458], [-845, 2506], [-888, 2543], [-938, 2596], [-1000, 2680], [-1040, 2750], [-1080, 2820], [-1120, 2900]],
  D: [[-262, 1960], [-300, 2003], [-400, 2100], [-500, 2170], [-640, 2250], [-700, 2293], [-747, 2322], [-797, 2351], [-846, 2386], [-895, 2428], [-935, 2473], [-970, 2525], [-1010, 2600], [-1045, 2680], [-1075, 2760]],
};
function cr(p0, p1, p2, p3, t) {
  const d = (a, b) => Math.max(1e-4, Math.sqrt(Math.hypot(b[0] - a[0], b[1] - a[1])));
  const t1 = d(p0, p1), t2 = t1 + d(p1, p2), t3 = t2 + d(p2, p3), u = t1 + (t2 - t1) * t;
  const L = (a, b, ta, tb) => [0, 1].map((k) => (a[k] * (tb - u) + b[k] * (u - ta)) / (tb - ta));
  const A = L(p0, p1, 0, t1), B = L(p1, p2, t1, t2), C = L(p2, p3, t2, t3);
  return L(L(A, B, 0, t2), L(B, C, t1, t3), t1, t2);
}
// 곡선 길. at(s) → 자리·방향, P(s, u) → 옆으로 u(진행 방향 오른쪽 +)만큼 간 raw 점
export class Path {
  constructor(pts) {
    const m = (a, b) => [2 * a[0] - b[0], 2 * a[1] - b[1]], n = pts.length, Q = [m(pts[0], pts[1]), ...pts, m(pts[n - 1], pts[n - 2])], f = [pts[0]];
    for (let i = 1; i < Q.length - 2; i++) { const k = Math.max(2, Math.ceil(Math.hypot(Q[i + 1][0] - Q[i][0], Q[i + 1][1] - Q[i][1]) / 2)); for (let j = 1; j <= k; j++) f.push(cr(Q[i - 1], Q[i], Q[i + 1], Q[i + 2], j / k)); }
    this.p = f; this.c = [0];
    for (let i = 1; i < f.length; i++) this.c.push(this.c[i - 1] + Math.hypot(f[i][0] - f[i - 1][0], f[i][1] - f[i - 1][1]));
    this.len = this.c[f.length - 1];
  }
  raw(s) { const c = this.c, p = this.p; let lo = 0, hi = c.length - 2; while (lo < hi) { const m = (lo + hi) >> 1; if (c[m + 1] < s) lo = m + 1; else hi = m; } const t = (s - c[lo]) / (c[lo + 1] - c[lo]); return [p[lo][0] + (p[lo + 1][0] - p[lo][0]) * t, p[lo][1] + (p[lo + 1][1] - p[lo][1]) * t]; }
  dir(s) { const a = this.raw(s - 5), b = this.raw(s + 5), l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; }
  P(s, u = 0) { const q = this.raw(s), d = this.dir(s); return [q[0] - d[1] * u, q[1] + d[0] * u]; }
  sAt(x, z) { let b = 0, bd = 1e9; for (let s = 0; s <= this.len; s += 1) { const q = this.raw(s), d = Math.hypot(q[0] - x, q[1] - z); if (d < bd) { bd = d; b = s; } } return b; }
  sz(z) { let b = 0, bd = 1e9; for (let s = 0; s <= this.len; s += 0.5) { const d = Math.abs(this.raw(s)[1] - z); if (d < bd) { bd = d; b = s; } } return b; }
}
PTS.GN = [[-268, 2085], [-300, 2115], [-400, 2200], [-500, 2282], [-600, 2360], [-720, 2453], [-775, 2497], [-853, 2572], [-907, 2628], [-960, 2690], [-1000, 2742], [-1040, 2812], [-1080, 2890]]; // 강변북로 서쪽 방향
PTS.GS = [[-238, 2110], [-300, 2166], [-400, 2247], [-500, 2331], [-600, 2414], [-720, 2520], [-800, 2588], [-840, 2626], [-872, 2660], [-960, 2762], [-1000, 2822], [-1040, 2900]]; // 강변북로 동쪽 방향
PTS.K = [[-1200, 2330], [-1067, 2297], [-1000, 2290], [-950, 2283], [-920, 2277], [-860, 2259], [-800, 2254], [-740, 2253], [-640, 2250]]; // 한림말길
export const GN = new Path(PTS.GN), GS = new Path(PTS.GS), K = new Path(PTS.K);
export const C3 = new Path(PTS.C3), J = new Path(PTS.J), D = new Path(PTS.D);
export const SK = C3.sAt(-920, 2278); // 한림말길과 만나는 자리
export const S3 = { n: C3.sz(2076), s: C3.sz(2386), a: C3.sz(2238), b: C3.sz(2316) }; // 역 양 끝, 사거리 위로 뚫린 구간 a~b
export const SJ = { n: J.sAt(-608, 2318), s: J.sAt(-888, 2543) };
// 사거리 북쪽은 땅이 조금씩 올라간다(모델 y)
export const groundN = (z) => (z >= 2230 ? 0 : Math.min(2.8, ((2230 - z) / 170) * 2.8));
// 가운데 선까지 거리
export const distTo = (path, [x, z]) => { let b = 1e9; for (const q of path.p) b = Math.min(b, Math.hypot(q[0] - x, q[1] - z)); return b; };
// J 기준 (s, u) — 둔치·자전거길 구역 판정
export function onJ([x, z]) { const s = J.sAt(x, z), q = J.raw(s), d = J.dir(s); return [s, -(x - q[0]) * d[1] + (z - q[1]) * d[0]]; }
export const PITS = [SJ.n - 14, SJ.s + 12]; // 둔치가 역 밑으로 들어오는 구간(J 거리)
export const RAMP = [SJ.n + 18, SJ.n + 128]; // 둔치로 내려가는 자전거길 비탈
export function groundY(p) {
  const [s, u] = onJ(p);
  if (s > PITS[0] && s < PITS[1]) { if (u < 18.6) return PIT; if (u < 28.5) return s < RAMP[0] ? 0 : s < RAMP[1] ? (PIT * (s - RAMP[0])) / (RAMP[1] - RAMP[0]) : PIT; }
  return groundN(p[1]);
}
