// 서빙고역~한남역 사이 보광동 언덕(오산고등학교 밑) — 네이버 지도·위성 배경에서 잰 raw 좌표. 모델(build_bogwang.mjs)과 맵 넣기(apply_map.mjs)가 같이 쓴다.
import { Path } from "../make_oksu/layout.mjs"; import { makeGround } from "../make_oksu/ground.mjs"; export { Path };
export const O = [-3400, 5622]; // 모델 원점(서빙고로 가운데, 평지)
// 서빙고로: 한남 → 서빙고. 오산고 밑은 고가차도가 갈라져 나가 4차로로 좁다
export const N1 = [-2989, 5162], RD_E = [N1, [-3070, 5222], [-3102, 5262], [-3136, 5335], [-3170, 5403], [-3208, 5468], [-3254, 5521], [-3300, 5561]], RD_W = [[-3300, 5561], [-3400, 5622], [-3544, 5702], [-3647, 5756], [-3741, 5804], [-3850, 5860], [-3900, 5886]];
export const WE = 20, SE = 3, WW = 32, SW = 4; // 차도 폭, 보도 폭(동/서)
export const RAIL_PTS = [[-4050, 5991], [-3994, 5964], [-3919, 5927], [-3769, 5856], [-3656, 5800], [-3553, 5744], [-3460, 5693], [-3366, 5641], [-3300, 5602], [-3234, 5553], [-3169, 5488], [-3110, 5404], [-3045, 5301], [-2985, 5208]]; // 경의중앙선
// 서빙고고가차도(한남 → 강변북로 서쪽 방향 한 방향): 서빙고로에서 올라가 철길을 넘어 강변북로에 내린다 [x, z, 땅에서 높이]
export const KP = (t, o = 0) => [-3261.3 - 0.8003 * t - 0.5995 * o, 5673.7 + 0.5995 * t - 0.8003 * o]; // 강변북로를 따라 t, 철길 쪽으로 o
export const FLY = [[...N1, 0], [-3046, 5245, 3], [-3094, 5322, 7], [-3146, 5410, 11.5], [-3206, 5519, 12.8], [-3257, 5603, 10], [-3303, 5668, 6.2], [...KP(95, 18.5), 2.4], [...KP(125, 17.5), 0.8], [...KP(150, 14.5), 0], [...KP(200, 6.5), 0]], MG = [KP(95), KP(215)]; // 마지막 셋은 강변북로 옆에 나란히 붙어 들어간다
export const KB_A = [[-2903.5, 5160.4], [-3000, 5305], [-3084.7, 5445.2], [-3261.3, 5673.7], [-3400, 5777.6], [-3458.8, 5821.6], [-3757.6, 6000.9]], KB_B = [[-2876, 5180], [-2970, 5325], [-3059.3, 5464.8], [-3238.7, 5696.3], [-3441.2, 5848.4], [-3742.4, 6029.1]]; // 강변북로(B = 강가)
const mix = (T, x) => { let i = 1; while (i < T.length - 1 && T[i][0] < x) i++; const [a, b] = [T[i - 1], T[i]], t = Math.max(0, Math.min(1, (x - a[0]) / (b[0] - a[0]))); return a[1] + (b[1] - a[1]) * t; };
export const HH = (x) => mix([[-3960, -43.8], [-3760, -44.4], [-3400, -44.2], [-3150, -43.6], [-2990, -43.1]], x); // 평지 높이: 한남역 -43.1 → 서빙고역 -44.9
const hit = (c, d, Q) => { let best = null; for (let i = 1; i < Q.length; i++) { const [a, b] = [Q[i - 1], Q[i]], e = [b[0] - a[0], b[1] - a[1]], D = d[0] * e[1] - d[1] * e[0]; if (Math.abs(D) < 1e-9) continue; const w = [a[0] - c[0], a[1] - c[1]], t = (w[0] * e[1] - w[1] * e[0]) / D, s = (w[0] * d[1] - w[1] * d[0]) / D; if (s >= -0.02 && s <= 1.02 && t > 0 && (best === null || t < best)) best = t; } return best; };
// 단면들: e = 보도 끝(옹벽 밑), o = 깎은 언덕 위 끝, S = 남쪽으로 [거리, 높이]
export async function cut(M) {
  const G = await makeGround(M.TERRAIN_SHAPES.filter((s) => !/^보광언덕/.test(s.name)), [-4000, 5000, -2850, 6100]);
  const C = new Path([...RD_E, ...RD_W.slice(1)]), st = [], n = Math.floor(C.len / 12);
  for (let i = 0; i <= n; i++) { const s = (C.len * i) / n, c = C.P(s, 0); if (c[0] < -3885) break;
    const k = Math.max(0, Math.min(1, (-3280 - c[0]) / 50)), off = (WE / 2 + SE) * (1 - k) + (WW / 2 + SW) * k + 0.7, a = C.P(s, 30), b = C.P(s, -30), g = a[1] < b[1] ? 1 : -1, at = (d) => C.P(s, g * (off + d)), h = HH(c[0]), q = at(1), z = at(0), d = [z[0] - q[0], z[1] - q[1]];
    let w = 6; for (; w < 70; w += 2) if (G(...at(w)) - h <= Math.min(4.6, w * 0.4) + w * 0.72) break; st.push({ s, at, h, w, c, d, g, off }); }
  for (let r = 0; r < 5; r++) { const W = st.map((q) => q.w); st.forEach((q, i) => { const v = W.slice(Math.max(0, i - 2), i + 3), m = v.reduce((a, b) => a + b, 0) / v.length; q.w = Math.max(q.w * 0.6 + 0.4 * m, m); }); }
  for (const q of st) { q.top = G(...q.at(q.w)); q.e = q.at(0); q.o = q.at(q.w); q.wall = Math.max(0, Math.min(4.6, (q.top - q.h) * 0.45));
    const r = hit(q.c, q.d, RAIL_PTS) ?? 45, a = hit(q.c, q.d, KB_A), b = hit(q.c, q.d, KB_B), pt = (t) => [q.c[0] + q.d[0] * t, q.c[1] + q.d[1] * t], kb = Math.max(0, Math.min(1, (q.c[0] + 3700) / 60)) * Math.max(0, Math.min(1, (-2990 - q.c[0]) / 40)); q.pt = pt; q.rail = r;
    const R = [r + 14, q.h];
    if (a && b && q.c[0] > -3700) { const bl = (t, h) => { const y = G(...pt(t)); return [t, Math.min(y, h) * kb + y * (1 - kb)]; }; let e = b + 38; while (e < b + 95 && G(...pt(e)) > -46) e += 3; q.S = [R, bl(Math.max(a - 18, r + 20), -44.4), bl(b + 20, -45.2), [e, Math.min(G(...pt(e)), -45.6 + (1 - kb) * 99)]]; }
    else q.S = [R, [r + 36, G(...pt(r + 36))]]; }
  return { st, G };
}
