// 용산역 배치 — 게임 raw 좌표(네이버 위성 캡처·카카오맵 스카이뷰를 맞춰 잰 값). 모델 만들기(build_yongsan.mjs)와 맵 넣기(apply_map.mjs)가 같이 쓴다.
// 역 안은 (s, u)로 적는다: s = 선로를 따라 북동쪽(서울역 쪽) +, u = 광장 쪽(남동) +. 높이 y는 땅(선로 바닥) = 0
import { Path } from "../make_oksu/layout.mjs";
export { Path };
export const O = [-8230, 4340], BASE = -47.5;
export const D = [0.7254, -0.6884], R = [0.6884, 0.7254];
export const at = (s, u) => [O[0] + D[0] * s + R[0] * u, O[1] + D[1] * s + R[1] * u];
export const su = ([x, z]) => { const a = x - O[0], b = z - O[1]; return [a * D[0] + b * D[1], a * R[0] + b * R[1]]; };
export const RAIL = 0.62, PF = 2.36, H3 = 15; // 레일 윗면, 승강장, 3층 맞이방
export const SN = 560, SS = -600; // 모델이 게임 선로와 이어지는 북쪽·남쪽 끝
export const PN = 300, PSW = -340, PSE = -262; // 승강장 북쪽 끝, 남쪽 끝(일반열차 / 전철)
export const TRENCH = [322, 368]; // 신용산지하차도가 선로 밑을 지나는 자리
// 선로 15줄(서 → 동). n = 타는 곳 번호, N·S = 북쪽·남쪽 끝에서의 자리(없으면 옆 선로 j로 붙는다)
export const TR = [
  { n: 13, u: -101, j: 12 }, { n: 12, u: -81.9, j: 10 }, { n: 11, u: -76.1, j: 10 }, { n: 10, u: -70.3, N: -35, S: -45 },
  { n: 9, u: -51.2, N: -29, S: -39 }, { n: 8, u: -45.4, j: 9 }, { n: 7, u: -26.3, j: 9 }, { n: 0, u: -20.5, j: 6 },
  { n: 6, u: -4.4, N: -23, S: -33 }, { n: 5, u: 1.4, N: -17, S: -27 }, { n: 4, u: 19.5, N: -11, S: -21 }, { n: 3, u: 25.3, N: -5, S: -15 },
  { n: 2, u: 43.4, N: 58, S: 23 }, { n: -1, u: 49.2, j: 2 }, { n: 1, u: 55, N: 64, S: 29 },
];
export const byN = (n) => TR.find((t) => t.n === n);
// 승강장(서 → 동): 양쪽 타는 곳 번호와 옆 범위
export const PLAT = [
  { w: 13, e: 12, u0: -98.45, u1: -84.45, s0: PSW }, { w: 10, e: 9, u0: -67.75, u1: -53.75, s0: PSW }, { w: 8, e: 7, u0: -42.85, u1: -28.85, s0: PSW },
  { w: 0, e: 6, u0: -17.95, u1: -6.95, s0: PSE }, { w: 5, e: 4, u0: 3.95, u1: 16.95, s0: PSE }, { w: 3, e: 2, u0: 27.85, u1: 40.85, s0: PSE }, { w: 1, e: 0, u0: 57.55, u1: 66.8, s0: PSE },
];
const ez = (t) => { const q = Math.max(0, Math.min(1, t)); return q * q * (3 - 2 * q); };
export function uAt(t, s) {
  const [a0, a1] = s > 0 ? [PN + 6, SN - 12] : [PSW - 4, SS + 12], k = ez((s - a0) / (a1 - a0));
  if (s <= PN + 6 && s >= PSW - 4) return t.u;
  if (t.N !== undefined) return t.u + ((s > 0 ? t.N : t.S) - t.u) * k;
  const j = byN(t.j), v = uAt(j, s); // 옆 선로에 붙는다
  return v + (t.u - j.u) * (1 - ez((s - a0) / ((a1 - a0) * (Math.abs(t.u - j.u) > 15 ? 0.95 : 0.7))));
}
// 구름다리: 역 3층 서쪽 문 → 드래곤시티(3번 출구)
export const BR = [at(83, -121), [-8372, 4012]];
// ── 둘레 길(위성사진에서 딴 가운데 선, raw) ──
export const JE = [-7828, 4258], JH = [-7731.7, 4350], JW = [-8134, 4624], J29 = [-8030, 4772.5], N1 = [-8215, 3868.6];
export const PLAZA = [JE, [-7865, 4292], [-7918, 4346], [-7979, 4423], [-8039, 4502], [-8094, 4573], JW]; // 한강대로23길(광장 앞)
export const UNDER = [[-7925, 4162], [-8066, 4012]], UEND = [-8158, 3920], DEEP = -9.6; // 신용산지하차도: 선로 밑 구간, 서쪽에서 올라오는 자리, 깊이
export const GJN = [[-7700, 3925], [-7640, 3845], [-7605, 3770], [-7583, 3700], [-7573, 3620], [-7583, 3530], [-7610, 3440], [-7650, 3350], [-7700, 3270], [-7760, 3190]]; // 경의중앙선: 경부선 위로 넘어 효창공원앞 쪽
export const offset = (L, d) => L.map((p, i) => { const a = L[Math.max(0, i - 1)], b = L[Math.min(L.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [p[0] + ((b[1] - a[1]) / l) * d, p[1] - ((b[0] - a[0]) / l) * d]; });
