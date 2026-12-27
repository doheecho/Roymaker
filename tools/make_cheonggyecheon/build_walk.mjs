// 청계천 산책로(구간별 GLB): 물가 돌, 산책로 바닥, 낮은 벽 갓돌, 화단, 계단·경사로, 남북 경계 난간, 징검다리
import fs from "fs"; import { L, K, at, pos, V, strip, beam, bowRail, flatRail, curbFence, steelRail, bush, rock, willow, tree, range, R, pick, setSeed, setFrame, newModel, save, HERE, F } from "./common.mjs";
const BRG = JSON.parse(fs.readFileSync(HERE + "/out_bridges.json", "utf8")), RD = JSON.parse(fs.readFileSync(HERE + "/out_roads.json", "utf8")), E = L.end, sg = { N: -1, S: 1 }, only = process.argv[2];
const PL = [];
// 난간을 비울 곳(다리·계단 어귀·경사로 어귀) [쪽, S0, S1]
const gap = [], hw = {};
for (const [n, s, w, k] of L.br) if (n !== "고산자교") { const b = BRG.find((q) => Math.abs(q.s - s) < 25), h = b ? (b.w / 2 + b.sw + 0.3) / K : w / 2 + 0.2; for (const sd of "NS") { const c = b ? (() => { const p = sd === "N" ? b.a : b.b; let best = [1e9, s]; for (let S = s - 40; S < s + 40; S += 0.5) { const q = pos(S, sg[sd] * at(S)["W" + sd]), d = Math.hypot(q[0] - p[0], q[1] - p[1]); if (d < best[0]) best = [d, S]; } return best[1]; })() : s; gap.push([sd, c - h, c + h]); (hw[n] ||= {})[sd] = [c, h]; } }
for (const [sd, a, b, k] of L.acc) { const f = Math.sign(b - a), n = k === "stair" ? 2.3 : a < 151 ? 3 : 4; gap.push([sd, Math.min(a, a + f * n), Math.max(a, a + f * n)]); }
const cutBy = (sd, a, b, list) => { let o = [[a, b]]; for (const [s, p, q] of list) if (s === sd) o = o.flatMap(([x, y]) => q <= x || p >= y ? [[x, y]] : [[x, p], [q, y]].filter(([m, n]) => n - m > 0.3)); return o; };
const LOW = [[4188, "red"], [4962, "wood"], [7156, "red"], [7258, "wood"], [7946, "wood"]]; // 물가를 잇는 낮은 걷는 다리
const inAcc = (sd, S) => L.acc.find(([s, a, b]) => s === sd && S > Math.min(a, b) - 0.01 && S < Math.max(a, b) + 0.01), STONES = [247, 560, 850, 1185, 1480, 1690, 1905, 2325, 2555, 2960, 3235, 3560, 3850, 4030, 4300, 4640, 4890, 5180, 5650, 5950, 6250, 6750, 7050, 7500];
const stoneAt = (S) => STONES.some((v) => Math.abs(v - S) < 1.7) || LOW.some(([v]) => Math.abs(v - S) < 2.4); const curbGap = []; for (const sd of "NS") for (const [s] of (sd === "N" ? RD.nodesN : RD.nodesS)) { const b = BRG.find((q) => Math.abs(q.s - s) < 30), h = ((b ? b.w / 2 + b.sw : 9) + 9) / K; curbGap.push([sd, s - h, s + h]); } for (const [n, s] of L.br) if (n === "두물다리") for (const sd of "NS") curbGap.push([sd, s - 6, s + 6]); for (let s = 4060; s < E; s += 180) for (const sd of "NS") curbGap.push([sd, s - 2.5, s + 2.5]);
const zone = (S) => (S < 430 ? "pave" : S > 2085 && S < 2180 ? "dark" : S > 1500 && S < 1640 ? "flag" : "ocher");

function urban(M, S0, S1) {
  for (const sd of "NS") {
    const g = sg[sd], w = (S) => at(S)["W" + sd], e = (S) => at(S)[sd === "N" ? "a" : "b"], lw = (S) => e(S) + at(S)[sd === "N" ? "ln" : "ls"], G = (S) => at(S)["G" + sd], wk = (S) => at(S).L + 1, D = (S) => at(S)["d" + sd];
    const ped = sd === "N" ? 6.2 : 3.4, green = (S) => Math.max(0.35, lw(S) - e(S) - ped);
    // 산책로 바닥·물가 녹지
    for (let a = Math.max(S0, 150); a < S1 - 0.01;) { const b = Math.min(S1, [430, 1500, 1640, 2085, 2180, S1].find((q) => q > a + 0.01)), m = zone(a + 0.1); strip(M, m, a, b, 5, (S) => [g * (e(S) + green(S)), wk(S) + 0.12], (S) => [g * (lw(S) + 0.05), wk(S) + 0.12]);
      strip(M, a < 430 ? "pave" : "soil", a, b, 5, (S) => [g * (e(S) - 0.12), wk(S) + 0.1], (S) => [g * (e(S) + green(S)), wk(S) + 0.1]); a = b; }
    // 물가: 화강석 턱(북쪽 하류) 또는 자연석
    const s0 = Math.max(S0, 150), curb = (S) => S < 430 || (sd === "N" && S > 2080 && S < 4080);
    for (const [a, b] of [[150, 430], [2080, 4080]]) { if (a > 1000 && sd === "S") continue; const p = Math.max(a, S0), q = Math.min(b, S1); if (q > p) beam(M, "ashlar", p, q, 5, (S) => [g * (e(S) + 0.15), wk(S) + 0.24], 0.7, 1.5); }
    for (let S = s0; S < S1; S += 0.9 + R() * 1.1) if (!curb(S) && !stoneAt(S)) rock(M, S, g * (e(S) + (R() - 0.35) * 0.9), wk(S) - 0.12, 0.8 + R() * 0.6);
    for (let S = s0; S < S1; S += 3.2 + R() * 4) if (S > 430 && green(S) > 1.4 && !stoneAt(S)) bush(M, S, g * (e(S) + 0.8 + R() * (green(S) - 1.2)), wk(S), 0.55 + R() * 0.4);
    for (let S = Math.ceil((S0 - 30) / 72) * 72 + (sd === "N" ? 40 : 4); S < S1; S += 72) if (S > Math.max(S0, 440) && S < S1 && !L.br.some(([n, s, W]) => Math.abs(s - S) < W / 2 + 7)) willow(M, S, g * (e(S) + Math.min(1.2, green(S) * 0.5)), wk(S), 6.5 + R() * 1.5);
    // 낮은 벽 갓돌 + 화단
    const acc = L.acc.filter(([s]) => s === sd).map(([s, a, b]) => [s, Math.min(a, b), Math.max(a, b)]);
    for (const [a, b] of cutBy(sd, Math.max(S0, 150), S1, acc).flatMap(([x, y]) => (x < 620 && y > 620 ? [[x, 620], [620, y]] : [[x, y]]))) { const up = (a + b) / 2 < 620, hi = (S) => wk(S) + (up ? 3 : 2.6), ho = (S) => (up ? G(S) - 1.3 : wk(S) + 3.5);
      beam(M, "ashlar", a, b, 5, (S) => [g * (lw(S) + 0.18), hi(S) + 0.3], 0.75, 0.42);
      strip(M, "grass", a, b, 5, (S) => [g * (lw(S) + 0.5), hi(S) + 0.1], (S) => [g * (w(S) + 0.02), ho(S) + 0.12]);
      for (const [S, o] of [[a, -1], [b, 1]]) if (acc.some(([, p, q]) => Math.abs((o < 0 ? q : p) - S) < 0.05)) { const E_ = 0.06 / K, X = S + o * E_, c = V(S - o * 3, g * (lw(S) + 2), wk(S) + 1), q = [V(X, g * (lw(S) - 0.1), wk(S) - 0.3), V(X, g * (w(S) + 0.1), wk(S) - 0.3), V(X, g * (w(S) + 0.1), ho(S) + 0.12), V(X, g * (lw(S) - 0.1), hi(S) + 0.12)]; M.out("ashlar", q, c, undefined, q.map((v, i) => [(i === 1 || i === 2 ? w(S) - lw(S) : 0) / 3.75, (v[1] + 30) / 3.12])); } // 화단이 끊기는 끝벽
      for (let S = a + 0.8; S < b - 0.5; S += 1.7 + R() * 2.6) { const t = R(), W = w(S) - lw(S); if (W > 2.6) bush(M, S, g * (lw(S) + 1.2 + t * (W - 2)), hi(S) + (ho(S) - hi(S)) * t, 0.8 + R() * 0.7); }
    }
    // 계단·경사로
    for (const [s, p, q, k] of L.acc) if (s === sd && Math.min(p, q) >= S0 - 0.01 && Math.min(p, q) < S1) {
      const f = Math.sign(q - p), a = Math.min(p, q), b = Math.max(p, q);
      if (k === "ramp") {
        const plaza = p < 151, t = (S) => Math.abs(S - p) / Math.abs(q - p), y = (S) => G(S) + (wk(S) - G(S)) * t(S), u0 = plaza ? e : lw;
        strip(M, "pave", a, b, 3, (S) => [g * u0(S), y(S) + 0.12], (S) => [g * w(S), y(S) + 0.12]); { const e_ = p + (q - p) * 0.93; beam(M, "ashlar", Math.min(p, e_), Math.max(p, e_), 3, (S) => [g * (u0(S) + 0.18), y(S) + 0.3], 0.7, 0.5); }
        steelRail(M, a + (plaza ? 0 : 3), Math.min(b, p + (q - p) * 0.9), (S) => [g * (u0(S) + 0.2), y(S) + 0.3], 3);
        if (plaza) for (const x of [0.5]) void x;
      } else {
        const N = 23, Ln = (Math.abs(q - p) * K - 3.9 - 4) / N, W0 = 0.35, W1 = 3.75, top = G(p) + 0.5, bot = wk(q) + 0.12, dy = (top - bot) / N, P = (d) => p + (f * d) / K, U = (S, x) => g * (w(S) - x);
        strip(M, "pave", a, b, 3, (S) => [g * lw(S), wk(S) + 0.12], (S) => [g * (w(S) + 0.02), wk(S) + 0.12]);
        const qd = (A, B, C, D, m, cen, col) => { const h = (v) => { const q = Math.hypot(v[0] - A0[0], v[2] - A0[2]); return [q / 3.75, (v[1] - A0[1]) / 3.12]; }, A0 = V(p, U(p, W1), wk(p)); M.out(m, [A, B, C, D], cen, col, m === "ashlar" ? [A, B, C, D].map(h) : undefined); };
        // 디딤판·챌면
        let d = 3.9, y = top; const deep = (S, x, yy) => V(S, U(S, x), yy); const c0 = (S, yy) => V(S, U(S, 2), yy);
        qd(deep(P(0), W0, top), deep(P(d), W0, top), deep(P(d), W1, top), deep(P(0), W1, top), "pave", c0(P(d / 2), top - 3)); qd(deep(P(0), W1, wk(p)), deep(P(d), W1, wk(p)), deep(P(d), W1, top), deep(P(0), W1, top), "ashlar", c0(P(d / 2), top - 3)); qd(deep(P(0), W0, wk(p)), deep(P(0), W1, wk(p)), deep(P(0), W1, top), deep(P(0), W0, top), "ashlar", c0(P(d / 2), top - 3));
        qd(deep(P(0), -0.4, top), deep(P(d), -0.4, top), deep(P(d), W0, top), deep(P(0), W0, top), "pave", c0(P(d / 2), top - 3));
        for (let i = 0; i < N; i++) { const s0_ = P(d), s1_ = P(d + Ln), yn = y - dy, cn = c0((s0_ + s1_) / 2, yn - 3), back = V(P(d - 1), U(s0_, 2), yn); qd(deep(s0_, W0, yn), deep(s0_, W1, yn), deep(s0_, W1, y), deep(s0_, W0, y), "ashlar", back, undefined); qd(deep(s0_, W0, yn), deep(s1_, W0, yn), deep(s1_, W1, yn), deep(s0_, W1, yn), "pave", cn); qd(deep(s0_, W1, wk(q)), deep(s1_, W1, wk(q)), deep(s1_, W1, yn), deep(s0_, W1, yn), "ashlar", cn); d += Ln; y = yn; }
        const rl = (S) => { const dd = Math.abs(S - p) * K; return top - Math.max(0, (dd - 3.9) / Ln) * dy; }; { const e_ = P(3.9 + Ln * N); steelRail(M, Math.min(p, e_), Math.max(p, e_), (S) => [U(S, W1 - 0.15), rl(S)], 1.2); }
        // 계단 뒤 남는 화단 턱
      }
    }
    // 낮은 벽 등
    for (let S = Math.ceil(Math.max(S0, 160) / 24) * 24; S < S1; S += 24) if (!inAcc(sd, S)) { const c = V(S, g * (lw(S) - 0.03), wk(S) + 1.9), n = at(S).n, B = [c[0] - n[0] * g * 0.16, c[1], c[2] - n[1] * g * 0.16]; M.bar("metal", c, B, 0.55, 0.55, "#8d9296"); const C = [c[0] - n[0] * g * 0.2, c[1], c[2] - n[1] * g * 0.2]; M.bar("lamp", B, C, 0.36, 0.36); }
    // 길가 갓돌 + 난간(남북 경계)
    const st = Math.max(S0, L.w0), cope = (S) => [g * w(S), G(S) + 0.68];
    for (const [a, b] of cutBy(sd, st, S1, gap)) { beam(M, "ashlar", a, b, 4, cope, 0.85, 1.05); for (let x = a; x < b - 0.01;) { const y = Math.min(b, x < 4000 ? Math.max(4000, x) === 4000 && b > 4000 ? 4000 : b : b), fn = x < 4000 ? bowRail : flatRail; fn(M, x, y, cope, -g); x = y; } }
    // 난간 안쪽 화강석 보도(자전거길 옆)
    { const yy = (S, d) => G(S) + ((D(S) - G(S)) * d) / 34 + 0.56; const cg = curbGap.filter(([s]) => s === sd).map(([s, p, q]) => [s, p + 4, q - 4]); for (const [a, b] of cutBy(sd, Math.max(S0, 104), Math.min(S1, E - 60), cg)) strip(M, "pave", a, b, 4, (S) => [g * (w(S) + 0.3), yy(S, 0.3)], (S) => [g * (w(S) + 2.6), yy(S, 2.6)]); }
    // 찻길 쪽 울타리(하류)
    const f0 = Math.max(S0, 3990), f1 = Math.min(S1, E - 70); if (f1 > f0) for (const [a, b] of cutBy(sd, f0, f1, curbGap)) curbFence(M, a, b, (S) => { const u = w(S) + 5.25; return [g * u, G(S) + ((D(S) - G(S)) * 5.25) / 34 + 0.5]; });
  }
}
function rural(M, S0, S1) { // 하류: 비탈 둔치
  for (const sd of "NS") {
    const g = sg[sd], w = (S) => at(S)["W" + sd], e = (S) => at(S)[sd === "N" ? "a" : "b"], f = (S) => Math.min(e(S) + (sd === "N" ? 13 : 8), w(S) - 6), wk = (S) => at(S).L + 1;
    strip(M, "soil", S0, S1, 8, (S) => [g * (e(S) - 0.1), wk(S) + 0.12], (S) => [g * f(S), wk(S) + 0.12]);
    for (let S = S0; S < S1; S += 1.3 + R() * 1.8) if (!stoneAt(S)) rock(M, S, g * (e(S) + (R() - 0.3) * 1.2), wk(S) - 0.1, 1 + R() * 0.7);
    for (let S = S0 + 2; S < S1; S += 4 + R() * 6) if (!stoneAt(S)) bush(M, S, g * (e(S) + 1.6 + R() * 2.2), wk(S), 0.8 + R() * 0.7);
    strip(M, "grass", S0, S1, 6, (S) => [g * f(S), wk(S) + 0.16], (S) => [g * w(S), at(S)["o" + sd] + 0.3]); // 비탈 풀밭
    for (let S = S0 + 3; S < S1; S += 9 + R() * 14) { const t = 0.25 + R() * 0.65, u = f(S) + (w(S) - f(S)) * t; bush(M, S, g * u, wk(S) + (at(S)["o" + sd] - wk(S)) * t, 1 + R() * 0.8); }
    if (sd === "N") { strip(M, "bike", S0, S1, 8, (S) => [g * (f(S) - 7.6), wk(S) + 0.2], (S) => [g * (f(S) - 1.4), wk(S) + 0.2], { uv: true }); for (let S = Math.ceil(S0 / 60) * 60; S < S1; S += 60) willow(M, S, g * (e(S) + 3.4), wk(S), 7); }
    else for (let S = Math.ceil(S0 / 90) * 90 + 30; S < S1; S += 90) willow(M, S, g * (e(S) + 3), wk(S), 6.5);
  }
}
function stones(M, S0, S1) {
  for (const s of STONES) if (s >= S0 && s < S1) { const q = at(s), y = q.L, n = Math.round((q.a + q.b) / 2.05); for (let i = 0; i <= n; i++) { const u = -q.a + ((q.a + q.b) * i) / n, c = V(s + (R() - 0.5) * 0.2, u, y); M.cyl("paint", [c[0] + 0, c[2] + 0].map((v, k) => v + ORG()[k]), y - F.base - 1.4, y - F.base + 1.05, 1.05, 0.92, { n: 9, col: pick(["#a5a39b", "#b2b0a8", "#99978f"]), cap: true }); } }
  for (const [s, m] of LOW) if (s >= S0 && s < S1) { // 물가를 잇는 낮은 나무다리
    const q = at(s), y = q.L + 1.6, a = -q.a - 3, b = q.b + 3, h = 1.9; const P = (d, u, yy) => V(s + d / K, u, yy), top = (u) => q.L + 1.12 + Math.min(1, (u - a) / 3, (b - u) / 3) * 0.5; const us = [a, a + 3, 0, b - 3, b]; for (let i = 0; i < 4; i++) { const [p, r] = [us[i], us[i + 1]], C = P(0, (p + r) / 2, y - 2); M.out(m, [P(-h, p, top(p)), P(h, p, top(p)), P(h, r, top(r)), P(-h, r, top(r))], C); for (const d of [-h, h]) M.out("wood", [P(d, p, top(p) - 0.5), P(d, r, top(r) - 0.5), P(d, r, top(r)), P(d, p, top(p))], C); }
    for (const u of range(-q.a + 1.5, q.b - 1.5, 9)) for (const d of [-h + 0.3, h - 0.3]) M.bar("paint", P(d, u, q.L - 1.5), P(d, u, y - 0.1), 0.35, 0.35, "#7b6a58"); }
}
import { O } from "./frame.mjs"; const ORG = () => O;
function plaza(M) { // 청계광장: 바닥 돌, 물길, 분수 못, 폭포
  const S0 = 8, S1 = L.w0, gy = (S, u) => { const q = at(S), t = (u + q.WN) / (q.WN + q.WS); return q.GN + (q.GS - q.GN) * t; };
  strip(M, "pave", S0, S1, 6, (S) => [-at(S).WN - 0.2, at(S).GN + 0.45], (S) => [0, gy(S, 0) + 0.45]); strip(M, "pave", S0, S1, 6, (S) => [0, gy(S, 0) + 0.45], (S) => [at(S).WS + 0.2, at(S).GS + 0.45]);
  strip(M, "pave", S0, S0 + 0.2, 1, (S) => [-at(S).WN, at(S).GN - 0.4], (S) => [-at(S).WN, at(S).GN + 0.45], { up: false }); { const A = V(S0, -at(S0).WN - 0.2, at(S0).GN - 0.5), B = V(S0, at(S0).WS + 0.2, at(S0).GS - 0.5); M.out("ashlar", [A, B, [B[0], B[1] + 0.95, B[2]], [A[0], A[1] + 0.95, A[2]]], V(S0 + 5, 0, at(S0).GN)); }
  // 얕은 물길
  const c = (S) => Math.sin(S / 14) * 1.6; strip(M, "dark", 40, S1, 3, (S) => [c(S) - 1.5, gy(S, 0) + 0.5], (S) => [c(S) + 1.5, gy(S, 0) + 0.5]); strip(M, "foam", 41, S1, 3, (S) => [c(S) - 0.9, gy(S, 0) + 0.53], (S) => [c(S) + 0.9, gy(S, 0) + 0.53]);
  const p = pos(32, 0), y = gy(32, 0) - F.base; M.cyl("ashlar", p, y - 0.2, y + 1.15, 7.2, 7.2, { n: 36 }); M.cyl("foam", p, y + 0.95, y + 0.97, 6.6, 6.5, { n: 36, cap: true }); M.cyl("ashlar", p, y + 1.15, y + 1.16, 7.2, 6.6, { n: 36 }); for (let i = 0; i < 14; i++) { const a = (i / 14) * 6.283, q = [p[0] + Math.cos(a) * 5, p[1] + Math.sin(a) * 5]; M.cyl("foam", q, y + 0.95, y + 2.5 + (i % 2) * 0.8, 0.12, 0.03, { n: 5 }); } M.cyl("ashlar", p, y + 0.9, y + 1.7, 2.6, 2.4, { n: 24, cap: true }); // 가운데는 조형물 자리
  // 폭포 벽
  const q = at(S1), hw_ = 0.35; for (const [u0, u1, m, off] of [[-q.a, q.b, "ashlar", 0.1], [-2.6, 2.6, "foam", 0.3], [-5, -3.6, "foam", 0.28], [3.6, Math.min(5, q.b), "foam", 0.28]]) { const g0 = gy(S1, 0) + 0.45, P = (u, y_) => V(S1 + off / K, u, y_); M.out(m, [P(u0, q.L - 1.2), P(u1, q.L - 1.2), P(u1, g0), P(u0, g0)], V(S1 - 4, 0, q.L)); } void hw_;
  const beamF = (S) => [0, 0]; void beamF; { const g0 = (u) => gy(S1, u) + 0.45, P = (u, d) => V(S1 + d, u, g0(u) + 1.6); for (const y_ of [0.6, 1.1, 1.6]) M.bar("metal", V(S1 - 0.2, -q.a, g0(0) + y_), V(S1 - 0.2, q.b, g0(0) + y_), 0.12, 0.12, "#24272a"); for (const u of range(-q.a, q.b, 2)) M.bar("metal", V(S1 - 0.2, u, g0(0)), V(S1 - 0.2, u, g0(0) + 1.6), 0.13, 0.13, "#24272a"); void P; }
}
const cuts = [L.w0, 300, 560, 820, 1080, 1340, 1600, 1860, 2120, 2380, 2640, 2900, 3160, 3420, 3680, 3940, 4200, 4460, 4720, 4980, 5180, E, 5900, 6450, 7000, 7530, L.natend];
const job = async (name, S0, S1, fn) => { const id = PL.length; if (only && !name.includes(only)) { PL.push(null); return; } setSeed(100 + id * 77); const S = (S0 + S1) / 2, q = at(S), p = pos(S, -(q.a + 2.5)), pl = fn === plaza; pl ? setFrame(pos(S, -at(S).WN - 3), 0) : setFrame(p, q.L + 1); if (pl) F.base = at(S).GN + ((at(S).dN - at(S).GN) * 3) / 34; const M = newModel(); fn(M, S0, S1); if (!pl) stones(M, S0, S1); await save(M, name); PL.push({ name, x: O[0], z: O[1] }); };
await job("청계광장", 8, L.w0, plaza);
for (let i = 0; i < cuts.length - 1; i++) await job(`청계천산책로${String(i + 1).padStart(2, "0")}`, cuts[i], cuts[i + 1], cuts[i] < E ? urban : rural);
if (!only) fs.writeFileSync(HERE + "/out_places_walk.json", JSON.stringify(PL));
