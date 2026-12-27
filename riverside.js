// ── 강변 공원: 중랑천·한강 둔치의 보행로·가로등·의자·물가 풀·나무·운동장·주차장 ──
// 자료는 riverside_data.js(tools/make_riverside가 만든다). 자전거길은 맵 에디터 도로(kind: "bike")라서 여기서 그리지 않는다.
// 600m(raw) 칸마다 꼭짓점 색을 입힌 메시 하나로 합쳐서 그리는 횟수를 줄인다. 모두 장식이라 부딪히지 않는다.
import * as THREE from "three";

const CELL = 600;
const C = {
  walk: [0.63, 0.42, 0.34], curb: [0.72, 0.71, 0.68], pole: [0.24, 0.26, 0.28], wood: [0.55, 0.38, 0.24], steel: [0.6, 0.62, 0.64],
  trunk: [0.36, 0.26, 0.18], leaf: [[0.33, 0.5, 0.2], [0.4, 0.56, 0.24], [0.28, 0.44, 0.2]], reed: [[0.62, 0.58, 0.34], [0.52, 0.56, 0.28], [0.7, 0.64, 0.42]],
  stone: [0.6, 0.59, 0.56], line: [0.94, 0.94, 0.92], asphalt: [0.27, 0.28, 0.3], bay: [0.33, 0.34, 0.36],
  basket: [0.24, 0.45, 0.42], futsal: [0.3, 0.52, 0.27], soccer: [0.33, 0.55, 0.26], tennis: [0.25, 0.44, 0.6], track: [0.66, 0.33, 0.25], gate: [0.78, 0.68, 0.48], skate: [0.62, 0.63, 0.64], grass: [0.42, 0.6, 0.3],
};
// 꼭짓점 색은 선형 공간이라 눈으로 고른 색(sRGB)을 바꿔 둔다
const lin = (v) => (Array.isArray(v) ? v.map(lin) : v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4));
for (const k of Object.keys(C)) C[k] = lin(C[k]);
const rnd = (seed) => { let s = (Math.abs(Math.round(seed)) % 2147483646) + 1; return () => (s = (s * 16807) % 2147483647) / 2147483647; };

export function buildRiverside({ scene, worldScale: W, getTerrainY, waterLevelAt, data, timeListeners, roads, rivers, bankAbove }) {
  // 길(다리 포함) 위에는 아무것도 세우지 않는다
  const RG = 40, rgrid = new Map();
  (roads || []).forEach(({ pts, h }) => {
    for (let i = 1; i < pts.length; i++) {
      const [ax, az] = pts[i - 1], [bx, bz] = pts[i], n = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / (RG / 2)));
      let last = "";
      for (let k = 0; k <= n; k++) {
        const key = `${Math.floor((ax + ((bx - ax) * k) / n) / RG)},${Math.floor((az + ((bz - az) * k) / n) / RG)}`;
        if (key === last) continue;
        last = key;
        let l = rgrid.get(key);
        if (!l) rgrid.set(key, (l = []));
        l.push([ax, az, bx, bz, h]);
      }
    }
  });
  const onRoad = (x, z, m) => {
    const gx = Math.floor(x / RG), gz = Math.floor(z / RG);
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const [ax, az, bx, bz, h] of rgrid.get(`${gx + i},${gz + j}`) || []) {
      const dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1)));
      if (Math.hypot(ax + dx * t - x, az + dz * t - z) < h + m) return true;
    }
    return false;
  };
  const cells = new Map();
  const cellAt = (x, z) => {
    const k = `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`;
    let c = cells.get(k);
    if (!c) cells.set(k, (c = { p: [], c: [], i: [], hp: [], hi: [] }));
    return c;
  };
  const gy = (x, z) => getTerrainY(x * W, z * W) / W;
  const vtx = (c, x, y, z, col) => { c.p.push(x * W, y * W, z * W); c.c.push(col[0], col[1], col[2]); return c.p.length / 3 - 1; };
  const quad = (c, a, b, d, e, col) => { const i = vtx(c, ...a, col); vtx(c, ...b, col); vtx(c, ...d, col); vtx(c, ...e, col); c.i.push(i, i + 1, i + 2, i, i + 2, i + 3); };
  const shade = (col, k) => [col[0] * k, col[1] * k, col[2] * k];
  // 돌려 세운 상자(윗면·옆면만)
  const boxAt = (c, x, y, z, w, h, d, yaw, col) => {
    const cs = Math.cos(yaw), sn = Math.sin(yaw), P = (u, v, t) => [x + u * cs - v * sn, y + t, z + u * sn + v * cs], w2 = w / 2, d2 = d / 2;
    const q = [P(-w2, -d2, 0), P(w2, -d2, 0), P(w2, d2, 0), P(-w2, d2, 0)], t = [P(-w2, -d2, h), P(w2, -d2, h), P(w2, d2, h), P(-w2, d2, h)];
    quad(c, t[0], t[3], t[2], t[1], col);
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; quad(c, q[i], t[i], t[j], q[j], shade(col, i % 2 ? 0.78 : 0.88)); }
  };
  const blob = (c, x, y, z, r, h, col) => { // 여섯모 덩어리(나무 갓)
    const n = 6, top = vtx(c, x, y + h, z, shade(col, 1.12)), a = [], b = [];
    for (let i = 0; i < n; i++) { const t = (i / n) * Math.PI * 2; a.push(vtx(c, x + Math.cos(t) * r * 0.72, y + h * 0.72, z + Math.sin(t) * r * 0.72, shade(col, 1.02))); b.push(vtx(c, x + Math.cos(t + 0.5) * r, y + h * 0.28, z + Math.sin(t + 0.5) * r, shade(col, 0.82))); }
    const bot = vtx(c, x, y, z, shade(col, 0.62));
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; c.i.push(top, a[j], a[i], a[i], a[j], b[i], a[j], b[j], b[i], b[i], b[j], bot); }
  };
  const tree = (x, z, r) => {
    const c = cellAt(x, z), y = gy(x, z), s = 0.8 + r() * 0.5;
    boxAt(c, x, y - 0.3, z, 0.5 * s, 3.6 * s, 0.5 * s, r() * 3, C.trunk);
    const col = C.leaf[Math.floor(r() * 3)];
    blob(c, x, y + 2.6 * s, z, 2.9 * s, 4.6 * s, col);
    blob(c, x + (r() - 0.5) * 2.4, y + 2.2 * s, z + (r() - 0.5) * 2.4, 2 * s, 3 * s, shade(col, 0.92));
  };
  const reeds = (x, z, y, r) => { // 물가 풀 한 무더기: 휜 잎 다섯
    const c = cellAt(x, z), col = C.reed[Math.floor(r() * 3)], h = 1.3 + r() * 1.5;
    for (let k = 0; k < 5; k++) {
      const a = r() * 6.28, d = r() * 1.3, bx = x + Math.cos(a) * d, bz = z + Math.sin(a) * d, t = a + 1.57, w = 0.22, lx = Math.cos(a) * 0.5, lz = Math.sin(a) * 0.5;
      const i = vtx(c, bx - Math.cos(t) * w, y, bz - Math.sin(t) * w, shade(col, 0.6)); vtx(c, bx + Math.cos(t) * w, y, bz + Math.sin(t) * w, shade(col, 0.6)); vtx(c, bx + lx, y + h * (0.7 + r() * 0.4), bz + lz, col);
      c.i.push(i, i + 1, i + 2, i, i + 2, i + 1);
    }
  };
  const lamp = (x, z, yaw) => {
    const c = cellAt(x, z), y = gy(x, z);
    boxAt(c, x, y - 0.3, z, 0.24, 6.3, 0.24, yaw, C.pole);
    boxAt(c, x + Math.cos(yaw) * 0.9, y + 5.9, z + Math.sin(yaw) * 0.9, 2, 0.16, 0.3, yaw, C.pole);
    const cs = Math.cos(yaw), sn = Math.sin(yaw), P = (u, v) => [x + u * cs - v * sn, y + 5.86, z + u * sn + v * cs], b = c.hp.length / 3;
    [P(0.7, -0.16), P(1.9, -0.16), P(1.9, 0.16), P(0.7, 0.16)].forEach((q) => c.hp.push(q[0] * W, q[1] * W, q[2] * W));
    c.hi.push(b, b + 1, b + 2, b, b + 2, b + 3);
  };
  const bench = (x, z, yaw) => {
    const c = cellAt(x, z), y = gy(x, z);
    boxAt(c, x, y + 0.55, z, 2.6, 0.14, 0.75, yaw, C.wood);
    boxAt(c, x - Math.sin(yaw) * -0.36, y + 0.85, z - Math.cos(yaw) * 0.36, 2.6, 0.5, 0.1, yaw, C.wood);
    [-1, 1].forEach((s) => boxAt(c, x + Math.cos(yaw) * s, y - 0.1, z + Math.sin(yaw) * s, 0.14, 0.66, 0.6, yaw, C.steel));
  };
  // 땅에 붙는 띠
  const ribbon = (P, w, lift, col, edge) => {
    let prev = null;
    for (let i = 0; i < P.length; i++) {
      const a = P[Math.max(0, i - 1)], b = P[Math.min(P.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l;
      const at = (o) => { const x = P[i][0] + nx * o, z = P[i][1] + nz * o; return [x, gy(x, z) + lift, z]; };
      const row = [at(-w / 2), at(w / 2), at(-w / 2 - 0.22), at(w / 2 + 0.22)];
      if (prev && Math.abs(row[0][1] - prev[0][1]) < 1.2) {
        const c = cellAt(P[i][0], P[i][1]);
        quad(c, prev[0], prev[1], row[1], row[0], col);
        if (edge) { quad(c, prev[2], prev[0], row[0], row[2], C.curb); quad(c, prev[1], prev[3], row[3], row[1], C.curb); }
      }
      prev = row;
    }
  };
  const dense = (flat, st) => { // [x, z, …] → st 간격 점
    const o = [];
    for (let i = 0; i + 3 < flat.length; i += 2) {
      const l = Math.hypot(flat[i + 2] - flat[i], flat[i + 3] - flat[i + 1]), n = Math.max(1, Math.round(l / st));
      for (let k = 0; k < n; k++) o.push([flat[i] + ((flat[i + 2] - flat[i]) * k) / n, flat[i + 1] + ((flat[i + 3] - flat[i + 1]) * k) / n]);
    }
    o.push([flat[flat.length - 2], flat[flat.length - 1]]);
    return o;
  };
  const taken = (x, z, m) => (data.COURTS || []).some((q) => Math.abs(q[0] - x) < q[2] / 2 + q[3] / 2 + m && Math.hypot(q[0] - x, q[1] - z) < Math.hypot(q[2], q[3]) / 2 + m) || (data.LOTS || []).some((q) => Math.hypot(q[0] - x, q[1] - z) < Math.hypot(q[2], q[3]) / 2 + m) || onRoad(x, z, 3);
  // ① 보행로 + 옆 물건들. s: 보행로에서 땅 쪽이 어느 옆인가(+1/-1)
  (data.WALKS || []).forEach((r, ri) => {
    const P = dense(r.p, 7), R = rnd(r.p[0] * 13 + r.p[1] * 7 + ri);
    ribbon(P, r.w || 3.2, 0.09, C.walk, true);
    let d = 0;
    for (let i = 1; i < P.length - 1; i++) {
      d += 7;
      const a = P[i - 1], b = P[i + 1], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = (-(b[1] - a[1]) / l) * r.s, nz = ((b[0] - a[0]) / l) * r.s, [x, z] = P[i], k = i % 24;
      const at = (o) => [x + nx * o, z + nz * o], y0 = gy(x, z), flat = (q) => Math.abs(gy(q[0], q[1]) - y0) < 0.7 && waterLevelAt(q[0], q[1]) == null;
      if (i % 7 === 3) { const q = at(2.3); if (flat(q) && !onRoad(q[0], q[1], 1)) lamp(q[0], q[1], Math.atan2(-nz, -nx)); }
      if (k === 6 || k === 18) { const q = at(3.1); if (flat(q) && !taken(q[0], q[1], 1)) bench(q[0], q[1], Math.atan2(-nx, nz)); }
      if (k === 0 || k === 13) { const q = at(6 + R() * 7); if (flat(q) && !taken(q[0], q[1], 4) && R() < 0.75) tree(q[0], q[1], R); }
    }
  });
  // 둔치 안 찻길(나들목 ↔ 주차장): 잔디에 덮이지 않게 아스팔트를 한 겹 더 깐다
  (data.DRIVES || []).forEach((r) => ribbon(dense(r.p, 5), r.w || 8, 0.085, C.asphalt, true));
  // ② 물가 풀
  (data.EDGES || []).forEach((e, ei) => {
    const P = dense(e, 9), R = rnd(e[0] * 5 + e[1] + ei);
    for (let i = 0; i < P.length; i++) {
      if (R() < 0.42) continue;
      const a = R() * 6.28, x = P[i][0] + Math.cos(a) * 2.2, z = P[i][1] + Math.sin(a) * 2.2, wl = waterLevelAt(x, z);
      const shore = [[6, 0], [-6, 0], [0, 6], [0, -6]].some(([u, v]) => (waterLevelAt(x + u, z + v) == null) !== (wl == null)); // 지류 어귀처럼 물 한가운데면 뺀다
      if (shore && !onRoad(x, z, 2)) reeds(x, z, wl != null ? wl - 0.1 : gy(x, z) - 0.1, R);
    }
  });
  // ③ 운동장 [x, z, 길이, 폭, 각도, 종류]
  const plate = (x, z, w, d, yaw, col, lift, seg = 12) => {
    const nu = Math.max(1, Math.ceil(w / seg)), nv = Math.max(1, Math.ceil(d / seg)), cs = Math.cos(yaw), sn = Math.sin(yaw);
    const at = (u, v) => { const X = x + u * cs - v * sn, Z = z + u * sn + v * cs; return [X, gy(X, Z) + lift, Z]; }, c = cellAt(x, z);
    for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const u0 = -w / 2 + (w * i) / nu, u1 = -w / 2 + (w * (i + 1)) / nu, v0 = -d / 2 + (d * j) / nv, v1 = -d / 2 + (d * (j + 1)) / nv; quad(c, at(u0, v0), at(u0, v1), at(u1, v1), at(u1, v0), col); }
    return at;
  };
  const ring = (at0, pts, w, col, lift, c) => { for (let i = 0; i < pts.length; i++) { const a = pts[i], b = pts[(i + 1) % pts.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = (-(b[1] - a[1]) / l) * w / 2, nz = ((b[0] - a[0]) / l) * w / 2, up = (q) => [q[0], q[1] + lift, q[2]]; quad(c, up(at0(a[0] - nx, a[1] - nz)), up(at0(a[0] + nx, a[1] + nz)), up(at0(b[0] + nx, b[1] + nz)), up(at0(b[0] - nx, b[1] - nz)), col); } };
  const circle = (cx, cz, r, n = 18, a0 = 0, a1 = Math.PI * 2) => Array.from({ length: n }, (_, i) => [cx + Math.cos(a0 + ((a1 - a0) * i) / n) * r, cz + Math.sin(a0 + ((a1 - a0) * i) / n) * r]);
  const rect = (w, d) => [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]];
  (data.COURTS || []).forEach(([x, z, w, d, yaw, type]) => {
    const c = cellAt(x, z), S = (u, v) => [x + u * Math.cos(yaw) - v * Math.sin(yaw), z + u * Math.sin(yaw) + v * Math.cos(yaw)];
    if (type === "track") {
      const r = d / 2, L = w / 2 - r, oval = (q) => [...circle(L, 0, q, 14, -Math.PI / 2, Math.PI / 2), ...circle(-L, 0, q, 14, Math.PI / 2, Math.PI * 1.5)];
      const at = (u, v) => { const [X, Z] = S(u, v); return [X, gy(X, Z) + 0.09, Z]; };
      ring(at, oval(r - 3.4), 6.4, C.track, 0, c); [r - 0.4, r - 3.4, r - 6.4].forEach((q) => ring(at, oval(q), 0.16, C.line, 0.02, c));
      plate(x, z, 2 * L, d - 13.6, yaw, C.grass, 0.07);
      return;
    }
    const at = plate(x, z, w, d, yaw, C[type] || C.gate, 0.09), W1 = w - 2.4, D1 = d - 2.4, up = 0.02;
    if (type === "skate" || type === "gate") { ring(at, rect(W1, D1), 0.18, C.line, up, c); return; }
    ring(at, rect(W1, D1), 0.18, C.line, up, c);
    const line = (a, b) => ring(at, [a, b], 0.16, C.line, up, c);
    if (type !== "tennis") { line([0, -D1 / 2], [0, D1 / 2]); ring(at, circle(0, 0, D1 * 0.16), 0.16, C.line, up, c); }
    const post = (u, v, h, ww, hh, col) => { const [X, Z] = S(u, v), y = gy(X, Z); boxAt(c, X, y, Z, 0.24, h, 0.24, yaw, C.steel); if (ww) boxAt(c, X, y + h - hh, Z, 0.14, hh, ww, yaw, col); };
    if (type === "basket") [-1, 1].forEach((s) => { ring(at, rect(W1 * 0.18, D1 * 0.34).map(([a, b]) => [s * (W1 / 2 - W1 * 0.09) + a, b]), 0.16, C.line, up, c); post(s * (W1 / 2 - 0.6), 0, 6, 2.8, 1.8, C.line); });
    else if (type === "tennis") {
      line([-W1 / 2, -D1 * 0.37], [W1 / 2, -D1 * 0.37]); line([-W1 / 2, D1 * 0.37], [W1 / 2, D1 * 0.37]); [-0.27, 0.27].forEach((k) => line([W1 * k, -D1 * 0.37], [W1 * k, D1 * 0.37])); line([-W1 * 0.27, 0], [W1 * 0.27, 0]);
      const [X, Z] = S(0, 0); boxAt(c, X, gy(X, Z) + 0.1, Z, 0.08, 1.4, D1, yaw, [0.86, 0.88, 0.86]);
    } else [-1, 1].forEach((s) => { // 축구·풋살 골대
      ring(at, rect(W1 * 0.14, D1 * 0.5).map(([a, b]) => [s * (W1 / 2 - W1 * 0.07) + a, b]), 0.16, C.line, up, c);
      const g = type === "soccer" ? 5.2 : 2.6, h = type === "soccer" ? 3.4 : 2.8, u = s * (W1 / 2); [-1, 1].forEach((k) => { const [X, Z] = S(u, k * g); boxAt(c, X, gy(X, Z), Z, 0.2, h, 0.2, yaw, C.line); });
      const [X, Z] = S(u, 0); boxAt(c, X, gy(X, Z) + h - 0.2, Z, 0.2, 0.2, 2 * g, yaw, C.line);
    });
  });
  // ④ 주차장 [x, z, 길이, 폭, 각도]: 양옆 직각 주차, 가운데 통로
  (data.LOTS || []).forEach(([x, z, w, d, yaw]) => {
    const c = cellAt(x, z), at = plate(x, z, w, d, yaw, C.asphalt, 0.09), bay = 3.9, dep = 7.8, up = 0.02, rows = Math.max(1, Math.floor((d + 9) / (dep * 2 + 9)));
    ring(at, rect(w, d), 0.4, C.curb, up, c);
    for (let r = 0; r < rows; r++) {
      const v0 = -d / 2 + ((d - rows * (dep * 2 + 9) + 9) / 2) + r * (dep * 2 + 9) - (rows > 1 ? 0 : 0), pairs = rows === 1 ? [[-d / 2 + dep / 2 + 0.4, 1], [d / 2 - dep / 2 - 0.4, -1]] : [[v0 + dep / 2, 1], [v0 + dep * 1.5, -1]];
      pairs.forEach(([v]) => { for (let u = -w / 2 + 6; u <= w / 2 - 6; u += bay) ring(at, [[u, v - dep / 2], [u, v + dep / 2]], 0.18, C.line, up, c); });
    }
  });
  // 둔치 옆 비탈: 둔치와 바깥 땅이 만나는 턱을 실제 한강 둑처럼 풀 비탈로 덮는다(거친 지형 삼각형이 옹벽 앞으로 삐죽 나오는 것도 가린다)
  const trench = (rivers || []).filter((r) => r.nd).map((r) => { const v = []; for (let i = 0; i < r.p.length; i += 3) v.push([r.p[i], r.p[i + 1]]); return v; });
  const inTrench = (x, z) => trench.some((v) => {
    if (Math.abs(v[0][0] - x) > 90 || Math.abs(v[0][1] - z) > 90) return false;
    for (let i = 0; i < v.length; i++) { const [ax, az] = v[i], [bx, bz] = v[(i + 1) % v.length], dx = bx - ax, dz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))); if (Math.hypot(ax + dx * t - x, az + dz * t - z) < 2) return true; }
    let k = false;
    for (let i = 0, j = v.length - 1; i < v.length; j = i++) if (v[i][1] > z !== v[j][1] > z && x < ((v[j][0] - v[i][0]) * (z - v[i][1])) / (v[j][1] - v[i][1]) + v[i][0]) k = !k;
    return k;
  });
  const slopeTop = lin([0.4, 0.5, 0.26]), slopeLow = lin([0.47, 0.58, 0.32]);
  (rivers || []).forEach((r) => {
    if (r.jn !== 2 || r.nd || r.k !== "b" || !r.ew) return; // 중랑천(jn 1)은 산책로가 옹벽 가까이라 비탈을 두지 않는다
    const n = r.p.length / 3;
    let area = 0;
    for (let i = 0; i < n; i++) { const j = (i + 1) % n; area += r.p[i * 3] * r.p[j * 3 + 1] - r.p[j * 3] * r.p[i * 3 + 1]; }
    const sg = area > 0 ? 1 : -1;
    for (let i = 0; i < n; i++) {
      if (r.ew[i] === "0") continue;
      const j = (i + 1) % n, ax = r.p[i * 3], az = r.p[i * 3 + 1], al = r.p[i * 3 + 2] + bankAbove, bx = r.p[j * 3], bz = r.p[j * 3 + 1], bl = r.p[j * 3 + 2] + bankAbove, L = Math.hypot(bx - ax, bz - az);
      if (L < 0.5) continue;
      const nx = (-(bz - az) / L) * sg, nz = ((bx - ax) / L) * sg, m = Math.max(1, Math.ceil(L / 9)); // 안쪽(둔치 쪽)
      let prev = null;
      for (let k = 0; k <= m; k++) {
        const t = k / m, x = ax + (bx - ax) * t, z = az + (bz - az) * t, low = al + (bl - al) * t, ox = x - nx * 1.6, oz = z - nz * 1.6;
        const top = waterLevelAt(ox, oz) != null ? low : gy(ox, oz), H = top - low;
        const q = H > 0.8 && H < 26 && !inTrench(x, z) && !inTrench(x + nx * 6, z + nz * 6) ? { t: [x - nx * 0.9, top + 0.03, z - nz * 0.9], b: [x + nx * Math.max(7.5, H * 1.15), low + 0.02, z + nz * Math.max(7.5, H * 1.15)] } : null;
        if (q && prev) { const c = cellAt(x, z), v = vtx(c, ...prev.t, slopeTop); vtx(c, ...prev.b, slopeLow); vtx(c, ...q.b, slopeLow); vtx(c, ...q.t, slopeTop); if (sg > 0) c.i.push(v, v + 2, v + 1, v, v + 3, v + 2); else c.i.push(v, v + 1, v + 2, v, v + 2, v + 3); }
        prev = q;
      }
    }
  });
  // ⑤ 둔치 잔디: 새로 만든 둔치 조각(jn 표시) 위에 풀 무늬를 한 겹 깐다
  const grass = new Map();
  (rivers || []).forEach((r) => {
    if (!r.jn || r.nd || r.k !== "b") return;
    const n = r.p.length / 3, V = [];
    let cx = 0, cz = 0;
    for (let i = 0; i < n; i++) { V.push(new THREE.Vector2(r.p[i * 3], r.p[i * 3 + 1])); cx += r.p[i * 3] / n; cz += r.p[i * 3 + 1] / n; }
    const k = `${Math.floor(cx / (CELL * 2))},${Math.floor(cz / (CELL * 2))}`;
    let g = grass.get(k);
    if (!g) grass.set(k, (g = { p: [], u: [], i: [] }));
    const b = g.p.length / 3;
    V.forEach((v, i) => { g.p.push(v.x * W, (r.p[i * 3 + 2] + bankAbove + 0.035) * W, v.y * W); g.u.push(v.x / 14, v.y / 14); });
    THREE.ShapeUtils.triangulateShape(V, []).forEach(([p, q, s]) => {
      const up = (V[q].x - V[p].x) * (V[s].y - V[p].y) - (V[q].y - V[p].y) * (V[s].x - V[p].x) < 0;
      g.i.push(b + p, b + (up ? q : s), b + (up ? s : q));
    });
  });
  if (grass.size) {
    const cv = document.createElement("canvas"); cv.width = cv.height = 256;
    const x = cv.getContext("2d"), R = rnd(77);
    x.fillStyle = "#6f8f4a"; x.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 2600; i++) { const v = R(); x.fillStyle = v < 0.45 ? "rgba(88,120,56,.5)" : v < 0.8 ? "rgba(134,160,84,.45)" : v < 0.93 ? "rgba(170,164,104,.35)" : "rgba(60,88,44,.5)"; x.fillRect(R() * 256, R() * 256, 1.5 + R() * 3, 2 + R() * 6); }
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
    const gm = new THREE.MeshStandardMaterial({ map: t, roughness: 1, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
    grass.forEach((g) => {
      const q = new THREE.BufferGeometry();
      q.setAttribute("position", new THREE.Float32BufferAttribute(g.p, 3)); q.setAttribute("uv", new THREE.Float32BufferAttribute(g.u, 2)); q.setIndex(g.i);
      q.computeVertexNormals(); q.computeBoundingSphere();
      const o = new THREE.Mesh(q, gm); o.receiveShadow = true; o.matrixAutoUpdate = false; o.userData.noConform = o.userData.noTerrainTess = o.userData.noCollide = true; o.name = "둔치잔디"; scene.add(o);
    });
  }
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.94, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), head = new THREE.MeshStandardMaterial({ color: 0xf6f1dd, emissive: 0xffe2a8, emissiveIntensity: 0, side: THREE.DoubleSide });
  let tris = 0;
  cells.forEach((c) => {
    const add = (p, idx, col, m) => {
      if (!idx.length) return;
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
      if (col) g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
      g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
      const o = new THREE.Mesh(g, m);
      o.receiveShadow = true; o.matrixAutoUpdate = false; o.userData.noConform = o.userData.noTerrainTess = o.userData.noCollide = true; o.name = "강변공원";
      scene.add(o); tris += idx.length / 3;
    };
    add(c.p, c.i, c.c, mat); add(c.hp, c.hi, null, head);
  });
  timeListeners?.push((_h, night) => { head.emissiveIntensity = night ? 1.6 * (typeof night === "number" ? night : 1) : 0; });
  console.log(`[강변공원] ${cells.size}칸 · 삼각형 ${tris}`);
}
