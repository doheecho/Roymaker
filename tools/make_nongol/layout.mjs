import fs from "fs";
const GD = JSON.parse(fs.readFileSync(new URL("./ground.json", import.meta.url))); // 구역이 없을 때의 게임 땅 높이(2 raw 격자, 게임에서 뽑음)
export const ground = (x, z) => { const u = (x - GD.x0) / GD.d, v = (z - GD.z0) / GD.d, c = Math.max(0, Math.min(GD.h[0].length - 2, Math.floor(u))), r = Math.max(0, Math.min(GD.h.length - 2, Math.floor(v))), p = u - c, q = v - r, H = GD.h; return (H[r][c] * (1 - p) + H[r][c + 1] * p) * (1 - q) + (H[r + 1][c] * (1 - p) + H[r + 1][c + 1] * p) * q; };
// 논골사거리 남동쪽 두 건물(홍일빌딩·성산교회 건물) 자리 값 — 모두 게임 raw 좌표(x 동+, z 남+, 높이 우리집=0)
// 네이버 지도 캡처(2419px 폭, 5m = 80px) → raw: x = 79.1 + (px − 975)·0.1098, z = −199.5 + (py − 155)·0.1063 (난계로·행당로 중심선에 맞춤)
export const ROADS = [ // [찾을 옛 줄, 새 줄]
  ["{ a: [123.8, -189.9], b: [156.1, -85.6], width: 10, curve: [128.3, -108.4], sidewalk: 10 }", "{ a: [131.5, -189.9], b: [156.1, -85.6], width: 14, curve: [141, -136.2], sidewalk: 4, lanes: 2, swStyle: \"red\" }"],
  ["{ a: [148.2, -89.2], b: [114.7, -11.3], width: 10.7, curve: [112, -48.7], sidewalk: 5 }", "{ a: [151, -87.5], b: [128, -44], width: 10.7, curve: [140, -66], sidewalk: 4, signalB: false, crosswalkB: false }, { a: [128, -44], b: [114.7, -11.3], width: 10.7, curve: [116, -26], sidewalk: 4, signalA: false, crosswalkA: false }"],
];
const bz = (a, c, b, t) => { const s = 1 - t; return { p: [s * s * a[0] + 2 * s * t * c[0] + t * t * b[0], s * s * a[1] + 2 * s * t * c[1] + t * t * b[1]], d: [2 * s * (c[0] - a[0]) + 2 * t * (b[0] - c[0]), 2 * s * (c[1] - a[1]) + 2 * t * (b[1] - c[1])] }; };
export const R1 = (t) => bz([131.5, -189.9], [141, -136.2], [156.1, -85.6], t), R2 = (t) => (t < 0.5 ? bz([151, -87.5], [140, -66], [128, -44], t * 2) : bz([128, -44], [116, -26], [114.7, -11.3], t * 2 - 1)), R3 = (t) => ({ p: [156.1 + 109.5 * t, -85.6 + 54.3 * t], d: [109.5, 54.3] });
const off = ({ p, d }, o) => { const l = Math.hypot(...d); return [p[0] - (d[1] / l) * o, p[1] + (d[0] / l) * o]; }; // o + = 가는 쪽의 오른쪽
// 건물 윤곽(시계방향, 화면 기준). 교회는 뒷길 보도 자리를 내려고 1.5 서쪽으로
export const CH = { nw: [107.5, -122.7], ne: [126.5, -126.8], e1: [135.5, -86], e2: [135.9, -79], s1: [133.8, -75.7], s2: [125.1, -73.9], s3: [125.5, -70.4], tsw: [115.5, -68.6], tnw: [113, -82.5], nt: [116.5, -83.4] };
export const DN = { nw: [101.8, -165.6], n: [108.2, -170.8], ne: [115, -169.6], e1: [113.4, -164.5], e2: [116.4, -155], e3: [116.6, -149.2], e4: [113.2, -137.7], se: [111.2, -132.5], s: [108.7, -131.5], sw: [100.4, -134.2] };
// 벽산아파트 후문길 서쪽 옹벽(갈색 벽돌담) → 교회 동쪽 벽
export const WALL = [[117.6, -173], [119.2, -164], [121.6, -150], [124, -138], [126.6, -126.8]];
export const HR = [[-187, null], [-170, -3.05], [-155, -1.95], [-141, -1], [-122, 0.15], [-104, 0.85], [-90, 1.2]]; // 길 높이(중심 z → raw)
export const roadH = (z) => { const L = HR.map(([a, h]) => [a, h ?? -3.3]); if (z <= L[0][0]) return L[0][1]; for (let i = 1; i < L.length; i++) if (z <= L[i][0]) { const t = (z - L[i - 1][0]) / (L[i][0] - L[i - 1][0]); return L[i - 1][1] + (L[i][1] - L[i - 1][1]) * t; } return 1.2; };
const WL = [[116.2, -181], ...WALL, [126.1, -126.7], [135.1, -86], [135.5, -79]].map((p, i) => p);
const cross = (p, q, a, b) => { const r = [q[0] - p[0], q[1] - p[1]], s = [b[0] - a[0], b[1] - a[1]], k = r[0] * s[1] - r[1] * s[0]; if (!k) return null; const t = ((a[0] - p[0]) * s[1] - (a[1] - p[1]) * s[0]) / k, u = ((a[0] - p[0]) * r[1] - (a[1] - p[1]) * r[0]) / k; return t >= 0 && t <= 1 && u >= 0 && u <= 1 ? [p[0] + r[0] * t, p[1] + r[1] * t] : null; };
export function shapes() {
  const S = [], add = (pts, ew) => S.push({ pts: pts.map(([p, h]) => [+p[0].toFixed(2), +p[1].toFixed(2), h ?? +ground(...p).toFixed(2)]), walls: false }); // 옹벽은 GLB의 벽돌담·건물 벽이 대신한다(구역 옹벽을 켜면 비탈 이음매가 찢어진다)
  const st = HR.map(([z, h]) => { let lo = 0, hi = 1; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; R1(m).p[1] < z ? (lo = m) : (hi = m); } const q = R1(lo); let w = null; for (let i = 0; i + 1 < WL.length && !w; i++) w = cross(q.p, off(q, 40), WL[i], WL[i + 1]); return { h, w: w || off(q, 14), e: off(q, -11.6), o: off(q, -19) }; });
  // 서쪽 끝은 꺾인 벽을 따라가야 하므로 벽 꼭짓점을 사이에 끼운다
  for (let i = 0; i + 1 < st.length; i++) {
    const a = st[i], b = st[i + 1], mid = WL.filter((p) => p[1] > a.w[1] + 0.6 && p[1] < b.w[1] - 0.6 && !(p[0] === 126.1)).map((p) => { const t = (p[1] - a.w[1]) / (b.w[1] - a.w[1]), h0 = a.h ?? -3.3; return [p, +(h0 + (b.h - h0) * t).toFixed(2)]; });
    const W = [[a.w, a.h], ...mid, [b.w, b.h]];
    add([...W, [b.e, b.h], [a.e, a.h]], "1".repeat(W.length - 1) + "000");
    add([[a.e, a.h], [b.e, b.h], [b.o, null], [a.o, null]], "0000");
  }
  const L = st[st.length - 1], H = 1.2, e = 9.8;
  const a0 = R3(0.09), a1 = R3(0.23), b0 = R2(0.13);
  // 갈림길 바닥(평평)
  add([[L.w, H], [L.e, H], [off(a0, -15.4), H], [off(a0, 15.4), H], [off(b0, -e), H], [off(b0, e), H]], "000000");
  add([[L.e, H], [L.o, null], [off(a0, -20), null], [off(a0, -15.4), H]], "0000");
  add([[off(a0, -15.4), H], [off(a1, -15.4), null], [off(a1, 15.4), null], [off(a0, 15.4), H]], "0000");
  add([[off(a0, -15.4), H], [off(a1, -15.4), null], [off(a1, -22), null], [off(a0, -20), null]], "0000");
  const T = [0.13, 0.3, 0.5, 0.7, 0.9], hh = [H, -0.3, -2, -3.5, null], k = e + 7.6;
  // 갈림길 안쪽 두 비탈이 만나는 점
  const ln = (p, q) => [p[1] - q[1], q[0] - p[0], p[0] * q[1] - q[0] * p[1]], A = ln(off(b0, -k), off(R2(T[1]), -k)), B = ln(off(a0, 23.5), off(a1, 23.5)), D = A[0] * B[1] - A[1] * B[0], M = [(A[1] * B[2] - A[2] * B[1]) / D, (A[2] * B[0] - A[0] * B[2]) / D];
  for (let i = 0; i < 4; i++) { const p = R2(T[i]), q = R2(T[i + 1]), h0 = hh[i], h1 = hh[i + 1];
    add([[off(p, e), h0], [off(p, -e), h0], [off(q, -e), h1], [off(q, e), h1]], "0000");
    add([[off(p, k), null], [off(p, e), h0], [off(q, e), h1], [off(q, k), null]], "0000"); // 서쪽 비탈
    add([[off(p, -e), h0], [i ? off(p, -k) : M, null], [off(q, -k), null], [off(q, -e), h1]], "0000"); }
  add([[off(a0, 15.4), H], [off(a1, 15.4), null], [off(a1, 23.5), null], [M, null]], "0000");
  add([[off(b0, -e), H], [off(a0, 15.4), H], [M, null]], "000");
  if (process.env.DBG) console.log("M", M, off(b0, -k), off(R2(T[1]), -k), off(b0, -e), off(a0, 15.4));
  return S;
}
