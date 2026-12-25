// 모양 만들기 도구 — 재질마다 삼각형을 모아 한 메시로 낸다
const O = [0, 0]; // 좌표는 모두 모델 자리 기준
export class Model {
  constructor(mats) { this.mats = mats; this.g = {}; }
  s(m) { if (!this.mats[m]) throw new Error("재질 없음 " + m); return (this.g[m] ||= { p: [], n: [], u: [], c: [], i: [] }); }
  // 바깥에서 보아 반시계 a b c d. col = 색(#hex, 색칠 재질용)
  quad(m, a, b, c, d, uv, col) {
    const s = this.s(m), o = s.p.length / 3, M = this.mats[m], e = (p, q) => [q[0] - p[0], q[1] - p[1], q[2] - p[2]];
    const x = e(a, c), y = e(b, d); let n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]]; const l = Math.hypot(...n); if (l < 1e-7) return; n = n.map((v) => v / l);
    if (!uv) { const T = M.t || [1, 1], w = Math.hypot(...e(a, b)) / T[0], h = Math.hypot(...e(a, d)) / T[1]; uv = [[0, 0], [w, 0], [w, h], [0, h]]; }
    const C = col ? hex(col) : [1, 1, 1];
    [a, b, c, d].forEach((q, k) => { s.p.push(...q); s.n.push(...n); s.u.push(uv[k][0], 1 - uv[k][1]); s.c.push(...C); });
    s.i.push(o, o + 1, o + 2, o, o + 2, o + 3);
  }
  tri(m, a, b, c, col) { this.quad(m, a, b, c, c, [[0, 0], [1, 0], [1, 1], [1, 1]], col); }
  // 길을 따라 단면(prof = [[u, y]...], 앞을 보고 반시계)을 뽑는다
  sweep(m, path, s0, s1, prof, { closed = true, caps = false, step = 6, col, tv, yf } = {}) {
    const n = Math.max(1, Math.round((s1 - s0) / step)), P = prof.length, T = this.mats[m].t || [1, 1], cu = [0];
    for (let i = 1; i <= P; i++) cu.push(cu[i - 1] + Math.hypot(prof[i % P][0] - prof[i - 1][0], prof[i % P][1] - prof[i - 1][1]));
    const at = (s, q) => { const r = path.P(s, q[0]); return [r[0] - O[0], q[1] + (yf ? yf(s, r) : 0), r[1] - O[1]]; };
    for (let k = 0; k < n; k++) {
      const a = s0 + ((s1 - s0) * k) / n, b = s0 + ((s1 - s0) * (k + 1)) / n;
      for (let i = 0; i < (closed ? P : P - 1); i++) {
        const p = prof[i], q = prof[(i + 1) % P], v = tv || ((j) => cu[j] / T[1]), v0 = v(i, p), v1 = v(i + 1, q);
        this.quad(m, at(a, p), at(b, p), at(b, q), at(a, q), [[a / T[0], v0], [b / T[0], v0], [b / T[0], v1], [a / T[0], v1]], col);
      }
    }
    if (caps) for (const [s, f] of [[s0, 0], [s1, 1]]) { for (let i = 1; i < P - 1; i++) { const t = [prof[0], prof[i], prof[i + 1]].map((q) => at(s, q)); f ? this.tri(m, t[0], t[2], t[1], col) : this.tri(m, ...t, col); } }
  }
  // 길 위 네모(u0~u1, y0~y1)
  slab(m, path, s0, s1, u0, u1, y0, y1, o = {}) { this.sweep(m, path, s0, s1, [[u0, y0], [u1, y0], [u1, y1], [u0, y1]], { caps: true, ...o }); }
  // 윗면만
  top(m, path, s0, s1, u0, u1, y, o = {}) { this.sweep(m, path, s0, s1, [[u1, y], [u0, y]], { closed: false, ...o, tv: (i, p) => p[0] / (this.mats[m].t || [1, 1])[1] }); }
  // 선 막대 A→B
  bar(m, A, B, w, h, col) {
    const d = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], l = Math.hypot(...d) || 1, u = d.map((v) => v / l); let r = [-u[2], 0, u[0]]; const rl = Math.hypot(r[0], r[2]); r = rl < 1e-3 ? [1, 0, 0] : r.map((v) => v / rl);
    const v = [r[1] * u[2] - r[2] * u[1], r[2] * u[0] - r[0] * u[2], r[0] * u[1] - r[1] * u[0]], q = (P, a, b) => [0, 1, 2].map((k) => P[k] + (r[k] * a * w) / 2 + (v[k] * b * h) / 2), c = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
    // v 방향 부호에 따라 감는 순서를 맞춘다
    const flip = (u[1] * 0 + 1) > 0;
    for (let i = 0; i < 4; i++) { const j = (i + 1) % 4, a = q(A, ...c[i]), b = q(A, ...c[j]), e = q(B, ...c[j]), f = q(B, ...c[i]); this.out(m, [a, b, e, f], [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2, (A[2] + B[2]) / 2], col); }
    for (const [P, Q] of [[A, B], [B, A]]) this.out(m, c.map((k) => q(P, ...k)), Q, col);
    void flip;
  }
  // 중심 cen에서 바깥을 보게 뒤집어 넣는다
  out(m, [a, b, c, d], cen, col, uv) {
    const x = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], y = [d[0] - b[0], d[1] - b[1], d[2] - b[2]], n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]];
    const g = [0, 1, 2].map((k) => (a[k] + b[k] + c[k] + d[k]) / 4 - cen[k]);
    n[0] * g[0] + n[1] * g[1] + n[2] * g[2] > 0 ? this.quad(m, a, b, c, d, uv, col) : this.quad(m, b, a, d, c, uv && [uv[1], uv[0], uv[3], uv[2]], col);
  }
  // 바닥 가운데(raw x, z), 방향 f(단위), 앞뒤 lf·좌우 lr
  box(m, [x, z], f, lf, lr, y0, y1, { col, faces = "nsewtb", mt } = {}) {
    const r = [-f[1], f[0]], c = (a, b, y) => [x - O[0] + (f[0] * lf * a + r[0] * lr * b) / 2, y, z - O[1] + (f[1] * lf * a + r[1] * lr * b) / 2], C = [x - O[0], (y0 + y1) / 2, z - O[1]];
    const S = { n: [[1, -1], [1, 1]], s: [[-1, 1], [-1, -1]], e: [[1, 1], [-1, 1]], w: [[-1, -1], [1, -1]] };
    for (const k of faces) {
      if (S[k]) { const [a, b] = S[k]; this.out(m, [c(...a, y0), c(...b, y0), c(...b, y1), c(...a, y1)], C, col, undefined); }
      if (k === "t") this.out(mt || m, [c(-1, -1, y1), c(-1, 1, y1), c(1, 1, y1), c(1, -1, y1)], C, col);
      if (k === "b") this.out(mt || m, [c(-1, -1, y0), c(-1, 1, y0), c(1, 1, y0), c(1, -1, y0)], C, col);
    }
  }
  cyl(m, [x, z], y0, y1, r0, r1 = r0, { n = 14, col, cap = false, tu = 1, tv } = {}) {
    const T = this.mats[m].t || [1, 1], X = x - O[0], Z = z - O[1], q = (i, r, y) => { const a = (i / n) * Math.PI * 2; return [X + Math.cos(a) * r, y, Z - Math.sin(a) * r]; };
    for (let i = 0; i < n; i++) { const h = tv ?? (y1 - y0) / T[1]; this.quad(m, q(i, r0, y0), q(i + 1, r0, y0), q(i + 1, r1, y1), q(i, r1, y1), [[(i / n) * tu, 0], [((i + 1) / n) * tu, 0], [((i + 1) / n) * tu, h], [(i / n) * tu, h]], col); if (cap) this.tri(m, q(i, r1, y1), q(i + 1, r1, y1), [X, y1, Z], col); }
  }
  // 간판: 자리(raw), 보는 방향 f, 폭·높이, 그림표 칸 [x0,y0,x1,y1](0~1)
  sign(m, [x, z], f, w, y0, y1, r, { both = true, off = 0.06 } = {}) {
    const one = (g) => { const R = [g[1], -g[0]], X = x - O[0] + g[0] * off, Z = z - O[1] + g[1] * off, c = (k, y) => [X + (R[0] * w * k) / 2, y, Z + (R[1] * w * k) / 2]; this.quad(m, c(-1, y0), c(1, y0), c(1, y1), c(-1, y1), [[r[0], 1 - r[3]], [r[2], 1 - r[3]], [r[2], 1 - r[1]], [r[0], 1 - r[1]]]); };
    one(f); if (both) one([-f[0], -f[1]]);
  }
}
const hex = (h0) => ((h) => [1, 3, 5].map((i) => { const v = parseInt(h.slice(i, i + 2), 16) / 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }))(h0.length === 4 ? "#" + [...h0.slice(1)].map((c) => c + c).join("") : h0);
