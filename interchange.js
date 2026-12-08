// ════════════════════════════════════════════════════════════════════════════
// 고속화도로 진출입로(램프) 자동 생성 — 생김새가 비슷한 나들목을 몇 가지 유형으로 정형화했다.
//
//   diamond  다이아몬드형 IC   고속화도로 × 일반도로 교차. 방향마다 교차점 앞에서 진출, 지나서 진입(램프 4개).
//                              고속화도로가 땅 위면 일반도로를 고가(높이 7m)로 띄워 위로 넘긴다.
//   half     한쪽 진출입       위와 같되 한 방향(차로 한쪽)만 진출 1 + 진입 1.
//   off / on 진출로 / 진입로   램프 하나. 교차하는 길이 없으면 그쪽 옆 가장 가까운 일반도로에 붙인다.
//   tjct     T형 분기점(JCT)   고속화도로(R)가 다른 고속화도로(M)에 끝나며 붙는 곳. 직결 램프 4개:
//                              우회전 2개는 땅 위, 좌회전 2개는 M 위를 넘어가는 고가(높이를 달리해 서로 엇갈림).
//
// 램프는 { ramp: true, kind: "expressway", oneway: 1, lanes: 1 } 짧은 구간들로 만든다. 본선에서 갈라지고 합쳐지는
// 끝에는 nodeA/nodeB(본선 위 노드 점)를 달아 차량 교통망이 본선 노드에 잇게 하고, 본선 옆에 붙어 가는 테이퍼(감속·
// 가속 차로) 구간은 본선·램프 사이 방호벽을 noWall로 뺀다. 고가 높이는 elevA/elevB(그 자리 땅에서 m)로 준다.
//
// 좌표는 map_data.js와 같은 raw 단위(m). 우측 통행. segs(ROAD_SEGMENTS와 같은 모양의 배열)를 그 자리에서 고친다
// — 기존 구간을 자를 때는 앞 조각이 원래 자리를 쓰고 뒤 조각은 배열 끝에 붙으므로 다른 구간 번호는 그대로다.
// 반환: { ok, reason?, added: 새 램프 구간 수, log: [안내 문장] }
// ════════════════════════════════════════════════════════════════════════════

export const INTERCHANGE_TYPES = [
  { id: "diamond", label: "다이아몬드형 IC", desc: "고속화도로와 일반도로가 엇갈리는 곳 — 방향마다 진출·진입 1개씩(램프 4개)" },
  { id: "half", label: "한쪽 진출입", desc: "고른 방향 차로만 진출 1 + 진입 1 (강변북로처럼 한쪽만 나들목이 있는 곳)" },
  { id: "off", label: "진출로 1개", desc: "고른 방향 차로에서 빠지는 램프 하나" },
  { id: "on", label: "진입로 1개", desc: "고른 방향 차로로 들어가는 램프 하나" },
  { id: "tjct", label: "T형 분기점(JCT)", desc: "고속화도로가 다른 고속화도로에 끝나며 붙는 곳 — 좌·우회전 직결 램프 4개" },
];

const P = {
  rampW: 7, // 램프 폭(1차로 3.6m + 길어깨)
  taper: 150, // 본선 옆에 붙어 가는 감속·가속 차로 길이
  icReach: 450, // 다이아몬드: 교차점에서 진출 분기(진입 합류) 노드까지 본선 거리
  clear: 7, // 고가가 아래 길 위로 지나갈 때 높이(상판 두께 포함)
  overRamp: 120, // 일반도로를 띄울 때 오르내리는 길이(약 6%)
  latElevated: 30, // 본선이 고가일 때 램프가 일반도로에 닿는 자리: 본선 가장자리에서 이만큼 옆
  pieceMax: 60, // 램프를 이 길이 이하 조각으로 나눈다
  jctBack: 320, // T형 분기점: R을 M에서 이만큼 떨어진 곳에서 끊고 거기서 램프가 갈라진다
  jctReach: 330, // T형 분기점: M 위 분기·합류 노드까지 거리
  jctRadius: 60, // 좌회전 고가 회전 반경
  maxGrade: 0.075,
};

const EPS_JOIN = 4;
const isExp = (s) => s && s.kind === "expressway" && !s.ramp;
const isPlainRoad = (s) => s && s.kind !== "expressway" && s.kind !== "walk" && !s.ramp && s.width >= 6;
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const mul = (a, k) => [a[0] * k, a[1] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1];
const len = (a) => Math.hypot(a[0], a[1]);
const norm = (a) => { const l = len(a) || 1; return [a[0] / l, a[1] / l]; };
const right = (h) => [-h[1], h[0]]; // x 동쪽, z 남쪽 — 진행 방향 오른쪽
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const r1 = (v) => Math.round(v * 10) / 10;

// ── 구간 하나(2차 베지어) 표본 ──
function segPoint(s, t) {
  if (!s.curve) return [s.a[0] + (s.b[0] - s.a[0]) * t, s.a[1] + (s.b[1] - s.a[1]) * t];
  const u = 1 - t;
  return [u * u * s.a[0] + 2 * u * t * s.curve[0] + t * t * s.b[0], u * u * s.a[1] + 2 * u * t * s.curve[1] + t * t * s.b[1]];
}
function segSamples(s) {
  const L0 = dist(s.a, s.b) + (s.curve ? dist(s.a, s.curve) + dist(s.curve, s.b) : 0);
  const n = Math.max(8, Math.ceil(L0 / 4));
  const pts = [], ts = [], cum = [0];
  for (let k = 0; k <= n; k++) {
    const t = k / n;
    pts.push(segPoint(s, t)); ts.push(t);
    if (k) cum.push(cum[k - 1] + dist(pts[k], pts[k - 1]));
  }
  return { pts, ts, cum, L: cum[n] };
}
const elevOf = (s, which) => Math.max(0, +(which === "a" ? s.elevA : s.elevB) || 0);

// ── 이어진 구간들을 한 줄(체인)로: 끝점이 붙어 있고 곧게 이어지는 같은 종류 구간 ──
function buildChain(segs, seed, pred) {
  const items = [{ i: seed, rev: false }];
  const usedSet = new Set([seed]);
  const endOf = (it, head) => { const s = segs[it.i]; return (head ? !it.rev : it.rev) ? s.a : s.b; };
  const dirAt = (it, atEnd) => {
    const sm = segSamples(segs[it.i]);
    const p = it.rev ? sm.pts.slice().reverse() : sm.pts;
    const k = Math.min(p.length - 1, 3);
    return atEnd ? norm(sub(p[p.length - 1], p[p.length - 1 - k])) : norm(sub(p[k], p[0]));
  };
  for (const forward of [true, false]) {
    for (;;) {
      const tip = forward ? items[items.length - 1] : items[0];
      const P0 = forward ? endOf(tip, false) : endOf(tip, true);
      const hTip = forward ? dirAt(tip, true) : mul(dirAt(tip, false), -1);
      let best = null;
      segs.forEach((s, j) => {
        if (usedSet.has(j) || !pred(s, segs[seed])) return;
        for (const w of ["a", "b"]) {
          if (dist(s[w], P0) > EPS_JOIN) continue;
          const it = { i: j, rev: forward ? w === "b" : w === "a" };
          const h = forward ? dirAt(it, false) : mul(dirAt(it, true), -1);
          const c = dot(h, hTip);
          if (c > 0.6 && (!best || c > best.c)) best = { it, c };
        }
      });
      if (!best) break;
      usedSet.add(best.it.i);
      if (forward) items.push(best.it); else items.unshift(best.it);
    }
  }
  // 체인 표본: [{x,z,s(체인 거리), i, t, e(땅에서 높이)}]
  const S = [];
  let base = 0;
  for (const it of items) {
    const s = segs[it.i];
    const sm = segSamples(s);
    const ea = elevOf(s, "a"), eb = elevOf(s, "b");
    const order = sm.pts.map((_, k) => k);
    if (it.rev) order.reverse();
    order.forEach((k, n) => {
      if (n === 0 && S.length) return;
      const along = it.rev ? sm.L - sm.cum[k] : sm.cum[k];
      const fr = sm.cum[k] / (sm.L || 1);
      S.push({ x: sm.pts[k][0], z: sm.pts[k][1], s: base + along, i: it.i, t: sm.ts[k], e: ea + (eb - ea) * fr });
    });
    base += sm.L;
  }
  return { items, S, L: base };
}
function chainAt(ch, s) {
  const S = ch.S;
  s = Math.max(0, Math.min(ch.L, s));
  let lo = 0, hi = S.length - 2;
  while (lo < hi) { const m = (lo + hi) >> 1; if (S[m + 1].s >= s) hi = m; else lo = m + 1; }
  const A = S[lo], B = S[lo + 1] || A;
  const f = B.s > A.s ? (s - A.s) / (B.s - A.s) : 0;
  const h = norm([B.x - A.x, B.z - A.z]);
  return { p: [A.x + (B.x - A.x) * f, A.z + (B.z - A.z) * f], h, e: A.e + (B.e - A.e) * f, i: A.i, s };
}
function chainProject(ch, p) {
  let best = null;
  const S = ch.S;
  for (let k = 0; k < S.length - 1; k++) {
    const A = [S[k].x, S[k].z], B = [S[k + 1].x, S[k + 1].z];
    const v = sub(B, A), L2 = dot(v, v) || 1e-9;
    const t = Math.max(0, Math.min(1, dot(sub(p, A), v) / L2));
    const q = add(A, mul(v, t));
    const d = dist(p, q);
    if (!best || d < best.d) best = { d, s: S[k].s + (S[k + 1].s - S[k].s) * t, q };
  }
  return best;
}
function chainCrossings(A, B) {
  const out = [];
  const a = A.S, b = B.S;
  for (let i = 0; i < a.length - 1; i++) {
    const p1 = [a[i].x, a[i].z], p2 = [a[i + 1].x, a[i + 1].z];
    for (let j = 0; j < b.length - 1; j++) {
      const q1 = [b[j].x, b[j].z], q2 = [b[j + 1].x, b[j + 1].z];
      if (Math.max(p1[0], p2[0]) < Math.min(q1[0], q2[0]) || Math.min(p1[0], p2[0]) > Math.max(q1[0], q2[0])) continue;
      if (Math.max(p1[1], p2[1]) < Math.min(q1[1], q2[1]) || Math.min(p1[1], p2[1]) > Math.max(q1[1], q2[1])) continue;
      const d1 = sub(p2, p1), d2 = sub(q2, q1), den = d1[0] * d2[1] - d1[1] * d2[0];
      if (Math.abs(den) < 1e-9) continue;
      const w = sub(q1, p1);
      const t = (w[0] * d2[1] - w[1] * d2[0]) / den, u = (w[0] * d1[1] - w[1] * d1[0]) / den;
      if (t < 0 || t > 1 || u < 0 || u > 1) continue;
      out.push({ sA: a[i].s + (a[i + 1].s - a[i].s) * t, sB: b[j].s + (b[j + 1].s - b[j].s) * u, p: add(p1, mul(d1, t)) });
    }
  }
  return out;
}

// ── 구간 자르기: 점 p에 가장 가까운 자리(pred를 만족하는 구간 중)에서 둘로 나눈다. 이미 끝점이 가까우면 그 끝점을 쓴다 ──
const END_KEYS_A = ["crosswalkA", "signalA", "joinA", "nodeA"];
const END_KEYS_B = ["crosswalkB", "signalB", "joinB", "nodeB"];
function splitSeg(segs, i, t) {
  const s = segs[i];
  const sm = segSamples(s);
  let k = 0;
  while (k < sm.ts.length - 2 && sm.ts[k + 1] < t) k++;
  const fr = (sm.cum[k] + (sm.cum[k + 1] - sm.cum[k]) * ((t - sm.ts[k]) / ((sm.ts[k + 1] - sm.ts[k]) || 1))) / (sm.L || 1);
  const M = segPoint(s, t).map(r1);
  const A = { ...s }, B = { ...s };
  A.b = M; B.a = M;
  if (s.curve) {
    A.curve = [s.a[0] + (s.curve[0] - s.a[0]) * t, s.a[1] + (s.curve[1] - s.a[1]) * t].map(r1);
    B.curve = [s.curve[0] + (s.b[0] - s.curve[0]) * t, s.curve[1] + (s.b[1] - s.curve[1]) * t].map(r1);
  }
  END_KEYS_B.forEach((k2) => delete A[k2]);
  END_KEYS_A.forEach((k2) => delete B[k2]);
  const ea = elevOf(s, "a"), eb = elevOf(s, "b");
  if (ea || eb) {
    const em = r1(ea + (eb - ea) * fr);
    A.elevB = em; B.elevA = em;
    if (!A.elevA && !A.elevB) { delete A.elevA; delete A.elevB; }
    if (!B.elevA && !B.elevB) { delete B.elevA; delete B.elevB; }
  }
  segs[i] = A;
  segs.push(B);
  return M;
}
function cutAt(segs, p, pred, log) {
  let best = null;
  segs.forEach((s, i) => {
    if (!pred(s)) return;
    const sm = segSamples(s);
    for (let k = 0; k < sm.pts.length; k++) {
      const d = dist(sm.pts[k], p);
      if (!best || d < best.d) best = { d, i, t: sm.ts[k], L: sm.L, sm, k };
    }
  });
  if (!best || best.d > 25) return null;
  const s = segs[best.i];
  if (dist(s.a, p) < 8) return s.a;
  if (dist(s.b, p) < 8) return s.b;
  if (s.bridge) { log && log.push("다리 위에서는 길을 자를 수 없어 이 자리는 건너뛰었어요."); return null; }
  // 표본 사이를 더 정확히
  const { sm, k } = best;
  const k0 = Math.max(0, k - 1), k1 = Math.min(sm.pts.length - 1, k + 1);
  let bt = best.t, bd = best.d;
  for (let q = 0; q <= 20; q++) {
    const t = sm.ts[k0] + (sm.ts[k1] - sm.ts[k0]) * (q / 20);
    const d = dist(segPoint(s, t), p);
    if (d < bd) { bd = d; bt = t; }
  }
  return splitSeg(segs, best.i, bt);
}

// ── 램프 경로: 경유점(p, h=방향, e=높이, taper=그 뒤 구간이 본선에 붙은 테이퍼인지)을 3차 에르미트로 잇고 조각낸다 ──
function rampPath(way) {
  const pts = [], es = [], tap = [];
  for (let w = 0; w < way.length - 1; w++) {
    const A = way[w], B = way[w + 1];
    const c = dist(A.p, B.p);
    const ang = Math.acos(Math.max(-1, Math.min(1, dot(A.h, B.h))));
    const k = c * (ang > 0.9 ? 0.75 : 0.5);
    const n = Math.max(2, Math.ceil(c / 2));
    for (let j = w ? 1 : 0; j <= n; j++) {
      const t = j / n, t2 = t * t, t3 = t2 * t;
      const h00 = 2 * t3 - 3 * t2 + 1, h10 = t3 - 2 * t2 + t, h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
      pts.push([
        h00 * A.p[0] + h10 * k * A.h[0] + h01 * B.p[0] + h11 * k * B.h[0],
        h00 * A.p[1] + h10 * k * A.h[1] + h01 * B.p[1] + h11 * k * B.h[1],
      ]);
      tap.push(!!A.taper && j < n);
      es.push(null);
    }
  }
  // 높이: 경유점 사이를 거리 비례로
  const cum = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + dist(pts[i], pts[i - 1]));
  const wIdx = [0];
  for (let w = 1; w < way.length; w++) {
    let bi = wIdx[w - 1], bd = Infinity;
    for (let i = wIdx[w - 1]; i < pts.length; i++) { const d = dist(pts[i], way[w].p); if (d < bd) { bd = d; bi = i; } }
    wIdx.push(bi);
  }
  for (let w = 0; w < way.length - 1; w++) {
    const i0 = wIdx[w], i1 = wIdx[w + 1];
    for (let i = i0; i <= i1; i++) {
      const f = cum[i1] > cum[i0] ? (cum[i] - cum[i0]) / (cum[i1] - cum[i0]) : 0;
      es[i] = way[w].e + (way[w + 1].e - way[w].e) * f;
    }
  }
  return { pts, es, tap, cum, L: cum[cum.length - 1] };
}
function emitRamp(segs, path, { nodeA, nodeB, lanes = 1, width = P.rampW }) {
  const { pts, es, tap, cum } = path;
  // 자를 자리: 테이퍼 시작·끝 + pieceMax마다
  const cuts = [0];
  for (let i = 1; i < pts.length - 1; i++) if (tap[i] !== tap[i - 1]) cuts.push(i);
  cuts.push(pts.length - 1);
  const fine = [];
  for (let c = 0; c < cuts.length - 1; c++) {
    const i0 = cuts[c], i1 = cuts[c + 1], Lc = cum[i1] - cum[i0];
    const n = Math.max(1, Math.ceil(Lc / P.pieceMax));
    for (let q = 0; q < n; q++) {
      const target = cum[i0] + (Lc * q) / n;
      let i = i0;
      while (i < i1 && cum[i] < target) i++;
      fine.push(i);
    }
  }
  fine.push(pts.length - 1);
  const idx = [...new Set(fine)].sort((a, b) => a - b);
  let made = 0, steep = 0;
  for (let q = 0; q < idx.length - 1; q++) {
    const i0 = idx[q], i1 = idx[q + 1];
    if (i1 - i0 < 1) continue;
    const a = pts[i0], b = pts[i1];
    const mid = pts[Math.round((i0 + i1) / 2)];
    const seg = { a: a.map(r1), b: b.map(r1), width, kind: "expressway", oneway: 1, lanes, ramp: true };
    const C = [2 * mid[0] - (a[0] + b[0]) / 2, 2 * mid[1] - (a[1] + b[1]) / 2];
    const ch = norm(sub(b, a));
    if (Math.abs(dot(sub(mid, a), right(ch))) > 0.3) seg.curve = C.map(r1);
    const ea = Math.max(0, r1(es[i0])), eb = Math.max(0, r1(es[i1]));
    if (ea > 0 || eb > 0) { seg.elevA = ea; seg.elevB = eb; }
    if (Math.abs(eb - ea) / Math.max(1, cum[i1] - cum[i0]) > P.maxGrade) steep++;
    if (tap[i0]) seg.noWall = "L"; // 테이퍼: 왼쪽(본선 쪽) 방호벽 없음
    if (q === 0 && nodeA) seg.nodeA = nodeA.map(r1);
    if (q === idx.length - 2 && nodeB) seg.nodeB = nodeB.map(r1);
    segs.push(seg);
    made++;
  }
  return { made, steep };
}

// ── 본선 노드 자르기 + 테이퍼 구간 방호벽 빼기 ──
// ch: 본선 체인, sNode: 노드(분기/합류) 거리, sTap: 테이퍼 반대쪽 끝 거리, h: 차 진행 방향(체인 방향 ±1 = dirSign)
function prepMainline(segs, ch, sNode, sTap, dirSign, log) {
  const pN = chainAt(ch, sNode).p, pT = chainAt(ch, sTap).p;
  const predM = (s) => isExp(s);
  const nodeP = cutAt(segs, pN, predM, log);
  const tapP = cutAt(segs, pT, predM, log);
  if (!nodeP || !tapP) return null;
  // 노드~테이퍼 끝 사이 본선 조각들: 진행 방향 오른쪽 방호벽을 뺀다
  const lo = Math.min(sNode, sTap), hi = Math.max(sNode, sTap);
  const ch2 = rebuildChainNear(segs, pN);
  if (ch2) {
    const sLo = chainProject(ch2, chainAt(ch, lo).p).s, sHi = chainProject(ch2, chainAt(ch, hi).p).s;
    const seen = new Set();
    ch2.S.forEach((q) => {
      if (q.s < Math.min(sLo, sHi) + 1 || q.s > Math.max(sLo, sHi) - 1 || seen.has(q.i)) return;
      seen.add(q.i);
      const s = segs[q.i];
      const hSeg = norm(sub(s.b, s.a));
      const hCar = mul(chainAt(ch2, q.s).h, dirSign * (dot(chainAt(ch, (lo + hi) / 2).h, chainAt(ch2, q.s).h) >= 0 ? 1 : -1));
      const side = dot(hSeg, hCar) >= 0 ? "R" : "L";
      const cur = typeof s.noWall === "string" ? s.noWall : "";
      if (!cur.includes(side)) s.noWall = (cur + side).split("").sort().join("");
    });
  }
  return nodeP;
}
function rebuildChainNear(segs, p) {
  let best = null;
  segs.forEach((s, i) => {
    if (!isExp(s)) return;
    const sm = segSamples(s);
    sm.pts.forEach((q) => { const d = dist(q, p); if (!best || d < best.d) best = { d, i }; });
  });
  if (!best || best.d > 30) return null;
  return buildChain(segs, best.i, (s, seed) => isExp(s) && Math.abs(s.width - seed.width) < 0.5 && !!s.oneway === !!seed.oneway);
}

// ── 본선에서 나가는/들어오는 램프 경유점(테이퍼) ──
function taperOut(ch, sNode, dirSign, Wm, eAt) {
  const n = chainAt(ch, sNode), t = chainAt(ch, sNode + dirSign * P.taper);
  const h0 = mul(n.h, dirSign), h1 = mul(t.h, dirSign);
  const off0 = Wm / 2 - P.rampW / 2, off1 = Wm / 2 + P.rampW / 2 + 0.5;
  return [
    { p: add(n.p, mul(right(h0), off0)), h: h0, e: eAt(n), taper: true },
    { p: add(t.p, mul(right(h1), off1)), h: h1, e: eAt(t) },
  ];
}
function taperIn(ch, sNode, dirSign, Wm, eAt) {
  const t = chainAt(ch, sNode - dirSign * P.taper), n = chainAt(ch, sNode);
  const h1 = mul(t.h, dirSign), h0 = mul(n.h, dirSign);
  const off1 = Wm / 2 + P.rampW / 2 + 0.5, off0 = Wm / 2 - P.rampW / 2;
  return [
    { p: add(t.p, mul(right(h1), off1)), h: h1, e: eAt(t), taper: true },
    { p: add(n.p, mul(right(h0), off0)), h: h0, e: eAt(n) },
  ];
}

// ── 일반도로를 고속화도로 위로 띄우기(고가 교차) ──
function raiseOverpass(segs, xCh, sX, sinT, H, log) {
  const top = (P.rampW + 30) / 2 / Math.max(0.3, sinT) + 8;
  const b1 = top, b2 = top + P.overRamp;
  if (sX - b2 < 5 || sX + b2 > xCh.L - 5) { log.push("교차하는 길이 짧아 위로 띄울 자리가 모자라요 — 길을 더 길게 그려 주세요."); return null; }
  const stations = [sX - b2, sX - b1, sX + b1, sX + b2];
  const pts = stations.map((s) => chainAt(xCh, s).p);
  const seedW = segs[xCh.items[0].i].width;
  const predX = (s) => isPlainRoad(s) && Math.abs(s.width - seedW) < 0.5;
  for (const p of pts) if (!cutAt(segs, p, predX, log)) return null;
  // 다시 체인을 잡고 높이 프로필을 준다
  const ch2 = buildChain(segs, nearestSeg(segs, chainAt(xCh, sX).p, predX), (s) => predX(s));
  const proj = pts.map((p) => chainProject(ch2, p).s).sort((a, b) => a - b);
  const prof = (s) => {
    if (s <= proj[0] || s >= proj[3]) return 0;
    if (s < proj[1]) return (H * (s - proj[0])) / (proj[1] - proj[0]);
    if (s > proj[2]) return (H * (proj[3] - s)) / (proj[3] - proj[2]);
    return H;
  };
  let side = 0;
  const seen = new Set();
  ch2.items.forEach((it) => {
    const s = segs[it.i];
    const sa = chainProject(ch2, s.a).s, sb = chainProject(ch2, s.b).s;
    if (Math.max(sa, sb) <= proj[0] + 1 || Math.min(sa, sb) >= proj[3] - 1) return;
    seen.add(it.i);
    s.elevA = r1(prof(sa)); s.elevB = r1(prof(sb));
    if (!s.elevA && !s.elevB) { delete s.elevA; delete s.elevB; }
  });
  // 띄운 구간 중간에 붙어 있던 다른 길(옆길) 수 — 땅에 남아 끊기므로 알려 준다
  segs.forEach((s, i) => {
    if (seen.has(i) || !isPlainRoad(s)) return;
    for (const w of ["a", "b"]) {
      const pr = chainProject(ch2, s[w]);
      if (pr.d < 6 && pr.s > proj[0] + 5 && pr.s < proj[3] - 5) side++;
    }
  });
  if (side) log.push(`띄운 고가 구간 중간에 붙어 있던 옆길 ${side}곳은 땅에 그대로 남아요 — 필요하면 옮겨 주세요.`);
  return { ch: ch2, end: proj[3] - chainProject(ch2, chainAt(xCh, sX).p).s, start: chainProject(ch2, chainAt(xCh, sX).p).s - proj[0] };
}
function nearestSeg(segs, p, pred) {
  let best = null;
  segs.forEach((s, i) => {
    if (!pred(s)) return;
    segSamples(s).pts.forEach((q) => { const d = dist(q, p); if (!best || d < best.d) best = { d, i }; });
  });
  return best ? best.i : -1;
}

// ════════════════════════════════════════════════════════════════════════════
// opts: { segIndex: 고른 고속화도로 구간, side: "R" | "L" (half/off/on — 그 구간 a→b 기준 오른쪽/왼쪽 차로) }
export function buildInterchange(segs, type, opts = {}) {
  const log = [];
  const seed = opts.segIndex;
  if (!isExp(segs[seed])) return { ok: false, reason: "고속화도로(램프 제외) 구간을 먼저 골라 주세요.", added: 0, log };
  const before = segs.length;
  const M = buildChain(segs, seed, (s, sd) => isExp(s) && Math.abs(s.width - sd.width) < 0.5 && !!s.oneway === !!sd.oneway);
  const Wm = segs[seed].width;
  const mainOneway = +segs[seed].oneway || 0;
  const seedMid = segPoint(segs[seed], 0.5);
  const sSeed = chainProject(M, seedMid).s;
  const seedDir = dot(norm(sub(segs[seed].b, segs[seed].a)), chainAt(M, sSeed).h) >= 0 ? 1 : -1; // 고른 구간 a→b가 체인 방향인지
  const eAt = (q) => q.e;
  let made = 0, steep = 0;
  const put = (r) => { if (r) { made += r.made; steep += r.steep; } };
  const dirsFor = (t) => {
    if (t === "diamond") return mainOneway ? [mainOneway * seedDir] : [1, -1];
    const d = (opts.side === "L" ? -1 : 1) * seedDir;
    if (mainOneway && d !== mainOneway * seedDir) return [];
    return [d];
  };

  if (type === "tjct") return buildTJct(segs, M, seed, log, before);

  // 교차하는 일반도로 찾기
  let cross = null;
  segs.forEach((s, i) => {
    if (!isPlainRoad(s) || cross && cross.done) return;
    const sm = segSamples(s);
    const near = sm.pts.some((q) => chainProject(M, q).d < 5);
    if (!near) return;
    const xc = buildChain(segs, i, (o, sd) => isPlainRoad(o) && Math.abs(o.width - sd.width) < 0.5);
    for (const c of chainCrossings(M, xc)) {
      const dd = Math.abs(c.sA - sSeed);
      if (!cross || dd < cross.dd) cross = { ...c, xc, dd };
    }
  });

  const dirs = dirsFor(type);
  if (!dirs.length) return { ok: false, reason: "일방통행 본선이라 그쪽 방향 차로가 없어요.", added: 0, log };

  if (type === "diamond" || ((type === "half" || type === "off" || type === "on") && cross && cross.dd < 600)) {
    if (!cross || cross.dd > 600) return { ok: false, reason: "고른 구간 근처(600m 안)에 고속화도로와 엇갈리는 일반도로가 없어요.", added: 0, log };
    const sC = cross.sA;
    const C = chainAt(M, sC);
    const xh = chainAt(cross.xc, cross.sB).h;
    const sinT = Math.abs(C.h[0] * xh[1] - C.h[1] * xh[0]);
    if (sinT < 0.35) return { ok: false, reason: "두 길이 너무 비스듬히 만나서 다이아몬드형을 만들 수 없어요.", added: 0, log };
    if (sC - P.icReach < 0 || sC + P.icReach > M.L) return { ok: false, reason: `교차점 앞뒤로 본선이 ${P.icReach}m씩 있어야 해요.`, added: 0, log };
    // 입체 교차: 본선이 고가가 아니면 일반도로를 띄운다
    const xSeg = segs[cross.xc.S[0].i];
    const xIsDeck = cross.xc.S.some((q) => Math.abs(q.s - cross.sB) < 20 && (q.e > 3 || segs[q.i].bridge));
    let xCh = cross.xc, sX = cross.sB, reachX;
    if (C.e >= P.clear) {
      reachX = (Wm / 2 + P.latElevated) / sinT;
    } else if (xIsDeck) {
      reachX = (Wm / 2 + P.latElevated + 60) / sinT;
      log.push("교차하는 길이 이미 다리·고가라 그대로 두었어요.");
    } else {
      const ov = raiseOverpass(segs, cross.xc, cross.sB, sinT, r1(C.e + P.clear), log);
      if (!ov) return { ok: false, reason: log[log.length - 1] || "고가 교차를 만들지 못했어요.", added: segs.length - before, log };
      xCh = ov.ch; sX = chainProject(xCh, C.p).s;
      reachX = Math.max(ov.start, ov.end) + 15;
      log.push(`${xSeg.width}m 길을 높이 ${r1(C.e + P.clear)}m 고가로 띄워 고속화도로 위로 넘겼어요.`);
    }
    const predX = (s) => isPlainRoad(s) && Math.abs(s.width - xSeg.width) < 0.5;
    for (const d of dirs) {
      const h = mul(C.h, d), r = right(h);
      // 램프가 닿는 자리: 일반도로 위, 본선 오른쪽(r)
      const cand = [sX - reachX, sX + reachX].map((s) => chainAt(xCh, s)).filter((q) => q.s > 2 && q.s < xCh.L - 2);
      const T = cand.find((q) => dot(sub(q.p, C.p), r) > 0);
      if (!T) { log.push("램프가 닿을 일반도로 자리가 모자라 한쪽을 건너뛰었어요."); continue; }
      const tP = cutAt(segs, T.p, predX, log);
      if (!tP) continue;
      const eT = 0;
      if (type !== "on") {
        const sN = sC - d * P.icReach;
        const nodeP = prepMainline(segs, M, sN, sN + d * P.taper, d, log);
        if (nodeP) {
          const way = taperOut(M, sN, d, Wm, eAt);
          way.push({ p: tP, h, e: eT });
          put(emitRamp(segs, rampPath(way), { nodeA: nodeP }));
        }
      }
      if (type !== "off") {
        const sN = sC + d * P.icReach;
        const nodeP = prepMainline(segs, M, sN, sN - d * P.taper, d, log);
        if (nodeP) {
          const way = [{ p: tP, h, e: eT }, ...taperIn(M, sN, d, Wm, eAt)];
          put(emitRamp(segs, rampPath(way), { nodeB: nodeP }));
        }
      }
    }
  } else {
    // 교차하는 길이 없다: 그쪽 옆 가장 가까운 일반도로에 붙인다(평행한 측도로 빠지는 진출입로)
    const d = dirs[0];
    const h = mul(chainAt(M, sSeed).h, d), r = right(h);
    let best = null;
    segs.forEach((s, i) => {
      if (!isPlainRoad(s)) return;
      segSamples(s).pts.forEach((q) => {
        const pr = chainProject(M, q);
        const lat = dot(sub(q, pr.q), r);
        if (lat < Wm / 2 + 20 || lat > 350 || Math.abs(pr.s - sSeed) > 400) return;
        const score = lat + Math.abs(pr.s - sSeed) * 0.3;
        if (!best || score < best.score) best = { score, q, s: pr.s, i };
      });
    });
    if (!best) return { ok: false, reason: "그쪽 옆 350m 안에 붙일 일반도로가 없어요.", added: 0, log };
    const tP = cutAt(segs, best.q, (s) => isPlainRoad(s), log);
    if (!tP) return { ok: false, reason: log[log.length - 1] || "램프를 붙일 수 없어요.", added: 0, log };
    const reach = 300;
    if (type !== "on") {
      const sN = best.s - d * reach;
      if (sN < 0 || sN > M.L) return { ok: false, reason: "본선이 짧아 진출 분기 자리가 없어요.", added: 0, log };
      const nodeP = prepMainline(segs, M, sN, sN + d * P.taper, d, log);
      if (nodeP) put(emitRamp(segs, rampPath([...taperOut(M, sN, d, Wm, eAt), { p: tP, h, e: 0 }]), { nodeA: nodeP }));
    }
    if (type !== "off") {
      const sN = best.s + d * reach;
      if (sN < 0 || sN > M.L) return { ok: false, reason: "본선이 짧아 진입 합류 자리가 없어요.", added: 0, log };
      const nodeP = prepMainline(segs, M, sN, sN - d * P.taper, d, log);
      if (nodeP) put(emitRamp(segs, rampPath([{ p: tP, h, e: 0 }, ...taperIn(M, sN, d, Wm, eAt)]), { nodeB: nodeP }));
    }
  }
  if (steep) log.push(`경사가 ${Math.round(P.maxGrade * 100)}%보다 급한 램프 조각이 ${steep}개 있어요 — 높이 차가 커서 그래요.`);
  if (!made) return { ok: false, reason: log[log.length - 1] || "램프를 만들 자리가 없었어요.", added: 0, log };
  return { ok: true, added: made, log };
}

// ── T형 분기점 ──
// R: 끝이 M 옆(80m 안)에 닿는 고속화도로. 고른 구간이 R이든 M이든 된다.
function buildTJct(segs, chosen, seed, log, before) {
  const predSame = (s, sd) => isExp(s) && Math.abs(s.width - sd.width) < 0.5 && !!s.oneway === !!sd.oneway;
  // 후보 체인들
  const chains = [];
  const taken = new Set();
  segs.forEach((s, i) => {
    if (!isExp(s) || taken.has(i)) return;
    const ch = buildChain(segs, i, predSame);
    ch.items.forEach((it) => taken.add(it.i));
    chains.push(ch);
  });
  const chosenKey = chosen.items.map((it) => it.i).sort().join(",");
  let best = null;
  for (const R of chains) {
    for (const Mc of chains) {
      if (R === Mc) continue;
      for (const endAtB of [true, false]) {
        const E = endAtB ? [R.S[R.S.length - 1].x, R.S[R.S.length - 1].z] : [R.S[0].x, R.S[0].z];
        const pr = chainProject(Mc, E);
        if (pr.d > 80) continue;
        const keyR = R.items.map((it) => it.i).sort().join(","), keyM = Mc.items.map((it) => it.i).sort().join(",");
        if (keyR !== chosenKey && keyM !== chosenKey) continue;
        const score = pr.d + dist(E, segPoint(segs[seed], 0.5)) * 0.01;
        if (!best || score < best.score) best = { score, R, M: Mc, endAtB, E, sE: pr.s };
      }
    }
  }
  if (!best) return { ok: false, reason: "고른 고속화도로 끝이 다른 고속화도로 옆(80m 안)에 닿는 곳이 없어요.", added: 0, log };
  const { R, M, endAtB } = best;
  const Wm = segs[M.items[0].i].width, Wr = segs[R.items[0].i].width;
  if (+segs[M.items[0].i].oneway) return { ok: false, reason: "본선(M)이 일방통행이면 T형 분기점을 만들 수 없어요 — 상·하행이 갈라진 곳은 진출로·진입로로 만들어 주세요.", added: 0, log };
  const rOneway = +segs[R.items[0].i].oneway || 0;
  const sEndR = endAtB ? R.L : 0;
  const sNodeR = endAtB ? R.L - P.jctBack : P.jctBack;
  if (sNodeR < 0 || sNodeR > R.L) return { ok: false, reason: `R이 짧아요 — M에서 ${P.jctBack}m 넘게 그려 주세요.`, added: 0, log };
  const sE = best.sE;
  if (sE - P.jctReach - 60 < 0 || sE + P.jctReach + 60 > M.L) return { ok: false, reason: `M이 분기점 앞뒤로 ${P.jctReach + 60}m씩 있어야 해요.`, added: 0, log };
  // 방향: u = R에서 M으로 들어가는 방향, M 체인 방향 t. hR = u의 오른쪽에 가까운 M 방향
  const nodeQ = chainAt(R, sNodeR);
  const u = mul(nodeQ.h, endAtB ? 1 : -1);
  const tE = chainAt(M, sE).h;
  const sg = dot(tE, right(u)) >= 0 ? 1 : -1; // +1이면 M 체인 방향이 우회전 방향
  const eM = (s) => chainAt(M, s).e;
  const eR = nodeQ.e;
  const H1 = r1(eM(sE) + P.clear + 1), H2 = r1(eM(sE) + P.clear * 2 + 3); // 좌회전 진출 / 좌회전 진입 고가 높이
  // R에서 램프가 갈라지는 자리: R을 sNodeR에서 자르고 그 너머(M 쪽)는 지운다
  const predR = (s) => predSame(s, segs[R.items[0].i]);
  const nodeR = cutAt(segs, nodeQ.p, predR, log);
  if (!nodeR) return { ok: false, reason: "R을 자를 수 없었어요.", added: 0, log };
  const Rnow = rebuildChainNear(segs, nodeR) || R;
  const del = new Set();
  Rnow.items.forEach((it) => {
    const s = segs[it.i];
    const m = segPoint(s, 0.5);
    const pr = chainProject(Rnow, m), prN = chainProject(Rnow, nodeR);
    const beyond = endAtB ? pr.s > prN.s : pr.s < prN.s;
    if (beyond) del.add(it.i);
  });
  const halfIn = Wr / 2 - P.rampW / 2, inner = P.rampW / 2 - 0.5;
  const rr = right(u);
  let made = 0, steep = 0;
  const put = (r) => { if (r) { made += r.made; steep += r.steep; } };
  const hR = mul(tE, sg), hL = mul(tE, -sg);
  const Mp = (s) => chainAt(M, s).p;
  const ME = Mp(sE);
  const offOut = Wm / 2 + P.rampW / 2 + 0.5;
  // 본선 노드들(테이퍼 포함) 먼저 자른다 — 거리 sE ± jctReach
  const sInR = sE + sg * P.jctReach; // 우회전 진입 합류(hR 방향, R 쪽)
  const sOutR = sE - sg * P.jctReach; // 우회전 진출 분기(hR 방향, R 쪽 — 분기점 앞)
  const sInL = sE - sg * P.jctReach; // 좌회전 진입 합류(hL 방향, 먼 쪽)
  const sOutL = sE + sg * (P.jctReach + 120); // 좌회전 진출 분기(hL 방향, 먼 쪽 — 분기점 앞, 고가로 오를 거리 확보)
  const r0 = R.items[0], rChainOneway = rOneway * (r0.rev ? -1 : 1); // 체인 방향 기준 일방통행(+1 = 체인 방향)
  const inbound = rOneway === 0 || rChainOneway === (endAtB ? 1 : -1);
  const outbound = rOneway === 0 || rChainOneway === (endAtB ? -1 : 1);
  const eAt = (q) => q.e;
  if (inbound) {
    // 우회전 진입: R 노드(안쪽 차로 바깥) → M R쪽 hR 방향 합류
    {
      const nodeP = prepMainline(segs, M, sInR, sInR - sg * P.taper, sg, log);
      if (nodeP) {
        const start = { p: add(nodeR, mul(rr, halfIn)), h: u, e: eR };
        put(emitRamp(segs, rampPath([start, ...taperIn(M, sInR, sg, Wm, eAt)]), { nodeA: nodeR, nodeB: nodeP }));
      }
    }
    // 좌회전 진입(고가 H2): R 노드 안쪽 → M 위를 곧게 넘어 → 왼쪽으로 돌아 먼 쪽 hL 방향 합류
    {
      const nodeP = prepMainline(segs, M, sInL, sInL + sg * P.taper, -sg, log);
      if (nodeP) {
        const xP = Mp(sE + sg * 40);
        const start = { p: add(nodeR, mul(rr, inner)), h: u, e: eR };
        const w1 = { p: add(xP, mul(u, -(Wm / 2 + 30))), h: u, e: H2 };
        const w2 = { p: add(xP, mul(u, Wm / 2 + P.jctRadius)), h: norm(add(u, hL)), e: H2 };
        put(emitRamp(segs, rampPath([start, w1, w2, ...taperIn(M, sInL, -sg, Wm, eAt)]), { nodeA: nodeR, nodeB: nodeP }));
      }
    }
  }
  if (outbound) {
    // 우회전 진출: M R쪽 hR 방향 분기 → R 노드(나가는 쪽 바깥)
    {
      const nodeP = prepMainline(segs, M, sOutR, sOutR + sg * P.taper, sg, log);
      if (nodeP) {
        const end = { p: add(nodeR, mul(rr, -halfIn)), h: mul(u, -1), e: eR };
        put(emitRamp(segs, rampPath([...taperOut(M, sOutR, sg, Wm, eAt), end]), { nodeA: nodeP, nodeB: nodeR }));
      }
    }
    // 좌회전 진출(고가 H1): M 먼 쪽 hL 방향 분기 → 오르며 나란히 → 왼쪽으로 돌아 M 위를 넘어 → R 노드(나가는 쪽 안쪽)
    {
      const nodeP = prepMainline(segs, M, sOutL, sOutL - sg * P.taper, -sg, log);
      if (nodeP) {
        const tw = taperOut(M, sOutL, -sg, Wm, eAt);
        const turnS = sE + sg * (P.jctRadius - P.rampW / 2); // 이 자리에서 남쪽(−u)으로 꺾기 시작
        const w1 = { p: add(Mp(turnS), mul(u, offOut)), h: hL, e: H1 };
        const w2 = { p: add(add(ME, mul(hL, P.rampW / 2 - 0.5)), mul(u, -(Wm / 2 + 20))), h: mul(u, -1), e: H1 };
        const end = { p: add(nodeR, mul(rr, -inner)), h: mul(u, -1), e: eR };
        put(emitRamp(segs, rampPath([...tw, w1, w2, end]), { nodeA: nodeP, nodeB: nodeR }));
      }
    }
  }
  // R의 M 쪽 끝 부분 지우기(배열 뒤에서부터)
  [...del].sort((a, b) => b - a).forEach((i) => segs.splice(i, 1));
  if (del.size) log.push(`R의 마지막 ${P.jctBack}m(구간 ${del.size}개)는 램프로 바뀌어 지웠어요.`);
  if (steep) log.push(`경사가 ${Math.round(P.maxGrade * 100)}%보다 급한 램프 조각이 ${steep}개 있어요.`);
  if (!made) return { ok: false, reason: log[log.length - 1] || "램프를 만들 자리가 없었어요.", added: 0, log };
  return { ok: true, added: made, log };
}
