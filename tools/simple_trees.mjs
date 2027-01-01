// 건물·단지 GLB 안의 나무를 게임 공통 나무 규칙에 맞춘다(종류 5가지 이내 · 잎은 20면 덩어리 · 적당한 그루 수).
//   node tools/simple_trees.mjs              → models/ 전체      node tools/simple_trees.mjs 이름일부 …  → 고른 것만
//   옵션: --dry (저장하지 않고 숫자만)   OUTDIR=폴더 (다른 곳에 저장)
// 나무 5종: ① 둥근 활엽수(덩어리 2) ② 은행나무(위아래 덩어리 2) ③ 소나무(원뿔 3단) ④ 단풍·꽃나무(①과 같은 모양, 색만) ⑤ 메타세쿼이아(원뿔 2단)
// 하는 일: 재질 이름이 leaf인 조각에서 ① 촘촘한 잎 덩어리(36~160면)를 20면으로 ② 원뿔을 옆 5면+밑 3면으로
//          ③ 줄기(재질 paint)로 나무를 알아내 서로 가까운 것을 솎는다(줄기도 함께). 관목·울타리는 모양만 단순하게 하고 그대로 둔다.
// 여러 번 돌려도 된다 — 이미 20면인 파일(촘촘한 잎이 없는 파일)은 건너뛴다.
import fs from "fs"; import path from "path"; import { fileURLToPath } from "url";
import { Logger, NodeIO } from "@gltf-transform/core"; import { ALL_EXTENSIONS } from "@gltf-transform/extensions"; import { compactPrimitive, prune } from "@gltf-transform/functions"; import { MeshoptDecoder, MeshoptEncoder } from "meshoptimizer";
const DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), "../models/"), OUT = process.env.OUTDIR || DIR;
const GAP = 9;          // 남긴 나무끼리 최소 간격(모델 단위 = 실제 m)
const KEEP_MIN = 0.6;   // 그래도 이 비율보다 적게 남기지는 않는다
const args = process.argv.slice(2), dry = args.includes("--dry"), pick = args.filter((a) => !a.startsWith("--"));
await MeshoptDecoder.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ "meshopt.decoder": MeshoptDecoder, "meshopt.encoder": MeshoptEncoder });
const t = (1 + 5 ** 0.5) / 2, L0 = Math.hypot(1, t);
const ICO = [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]].map(([x, y, z]) => [(x * t + y) / L0 ** 2, (y * t - x) / L0 ** 2, z / L0]); // 꼭짓점 하나가 똑바로 위를 보게 세운다(은행나무 끝이 납작해지지 않게)
const FACE = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]];
const MAXI = [0, 1, 2].map((k) => Math.max(...ICO.map((v) => v[k]))); // 축마다 상자를 꽉 채우게 나눠 준다
const nfc = (s) => (s || "").normalize("NFC");

// 붙어 있는 덩어리로 나눈다(월드 좌표)
function split(node, prim) {
  const P = prim.getAttribute("POSITION"), N = P.getCount(), M = node.getWorldMatrix(), I = prim.getIndices() ? prim.getIndices().getArray() : Uint32Array.from({ length: N }, (_, i) => i);
  const W = new Float64Array(N * 3), id = new Int32Array(N), key = new Map(), par = [], e = [0, 0, 0];
  const find = (i) => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
  for (let i = 0; i < N; i++) { P.getElement(i, e); let s = ""; for (let k = 0; k < 3; k++) { const w = (W[i * 3 + k] = M[k] * e[0] + M[4 + k] * e[1] + M[8 + k] * e[2] + M[12 + k]); s += Math.round(w * 400) + ","; } let q = key.get(s); if (q === undefined) { key.set(s, (q = par.length)); par.push(q); } id[i] = q; }
  for (let i = 0; i < I.length; i += 3) { par[find(id[I[i]])] = find(id[I[i + 1]]); par[find(id[I[i + 1]])] = find(id[I[i + 2]]); }
  const C = new Map();
  for (let i = 0; i < I.length; i += 3) { const r = find(id[I[i]]); let c = C.get(r); if (!c) C.set(r, (c = { t: [], lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] })); for (let j = 0; j < 3; j++) { const v = I[i + j]; c.t.push(v); for (let k = 0; k < 3; k++) { const x = W[v * 3 + k]; if (x < c.lo[k]) c.lo[k] = x; if (x > c.hi[k]) c.hi[k] = x; } } }
  const comps = [...C.values()]; for (const c of comps) { c.n = c.t.length / 3; c.c = [0, 1, 2].map((k) => (c.lo[k] + c.hi[k]) / 2); c.s = [0, 1, 2].map((k) => c.hi[k] - c.lo[k]); }
  return { node, prim, W, comps };
}
const invRow = (M, p) => { // 월드 → 조각 좌표(돌림·같은 배율·옮김만 있는 행렬)
  const s2 = M[0] ** 2 + M[1] ** 2 + M[2] ** 2, d = [p[0] - M[12], p[1] - M[13], p[2] - M[14]]; return [0, 1, 2].map((k) => (M[k * 4] * d[0] + M[k * 4 + 1] * d[1] + M[k * 4 + 2] * d[2]) / s2); };

function newShape(o, c, kind) { // kind: blob | cone → { pos, nor, uv, col, idx }(월드 좌표)
  const { prim } = o, U = prim.getAttribute("TEXCOORD_0"), K = prim.getAttribute("COLOR_0"), vs = [...new Set(c.t)], e = [];
  const mean = (list) => { const m = [0, 0, 0]; for (const v of list) { K.getElement(v, e); for (let k = 0; k < 3; k++) m[k] += e[k] / list.length; } return m; };
  let u0 = [0, 0], uk = 0.5;
  if (U) { const lo = [1e9, 1e9]; for (const v of vs) { U.getElement(v, e); for (let k = 0; k < 2; k++) lo[k] = Math.min(lo[k], e[k]); } u0 = lo; }
  const R = { pos: [], nor: [], uv: [], col: [], idx: [] };
  if (kind === "blob") {
    const base = K ? mean(vs).map((q) => q / 0.91) : null, half = c.s.map((q) => q / 2), ix = new Map(), pts = ICO.map((v) => v.map((q, k) => c.c[k] + (q / MAXI[k]) * half[k] * 0.97));
    for (const f of FACE) {
      const [a, b, d] = f.map((i) => pts[i]), x = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], y = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], n = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]].map(Math.abs), ax = U ? n.indexOf(Math.max(...n)) : 0;
      for (const i of f) { const k = i * 3 + ax; if (!ix.has(k)) { ix.set(k, R.pos.length); const p = pts[i], q = ICO[i].map((z, j) => z / Math.max(half[j], 1e-3)), l = Math.hypot(...q), w = [[2, 1], [0, 2], [0, 1]][ax]; R.pos.push(p); R.nor.push(q.map((z) => z / l)); R.uv.push(w.map((j, m) => u0[m] + (p[j] - c.lo[j]) * uk)); if (base) R.col.push(base.map((z) => Math.min(1, z * (0.66 + 0.5 * (ICO[i][1] * 0.5 + 0.5))))); } R.idx.push(ix.get(k)); }
    }
  } else {
    const r = (c.s[0] + c.s[2]) / 4, top = c.hi[1]; let base = [0.1, 0.2, 0.08], dark = [0.03, 0.08, 0.03];
    if (K) { const tip = vs.filter((v) => o.W[v * 3 + 1] > top - c.s[1] * 0.1); base = mean(tip.length ? tip : vs); dark = base.map((z) => z * 0.45); }
    const tw = (c.c[0] * 7.3 + c.c[2] * 3.1) % 6.28, P = [...Array(5)].map((_, i) => [c.c[0] + r * Math.cos(tw + (i * 2 * Math.PI) / 5), c.lo[1], c.c[2] - r * Math.sin(tw + (i * 2 * Math.PI) / 5)]), ny = r / Math.hypot(r, c.s[1]);
    const add = (p, n, uv, cl) => { R.pos.push(p); R.nor.push(n); R.uv.push([u0[0] + uv[0], u0[1] + uv[1]]); if (K) R.col.push(cl); return R.pos.length - 1; }, side = (p) => { const x = (p[0] - c.c[0]) / r, z = (p[2] - c.c[2]) / r, h = Math.sqrt(1 - ny * ny); return [x * h, ny, z * h]; };
    for (let i = 0; i < 5; i++) { const a = P[i], b = P[(i + 1) % 5], m = [(a[0] + b[0]) / 2, 0, (a[2] + b[2]) / 2], sm = side(m), l = Math.hypot(...sm); R.idx.push(add(a, side(a), [0, 0], base), add(b, side(b), [r * 0.4, 0], base), add([c.c[0], top, c.c[2]], sm.map((z) => z / l), [r * 0.2, r * 0.55], base)); }
    const q = P.map((p) => add(p, [0, -1, 0], [0.5, 0.5], dark)); for (let i = 1; i < 4; i++) R.idx.push(q[0], q[i + 1], q[i]);
  }
  return R;
}

async function run(file) {
  const raw = fs.readFileSync(DIR + file), js = raw.subarray(20, 20 + raw.readUInt32LE(12)).toString();
  if (!/"name":"[^"]*leaf"/.test(js)) return null;
  const doc = await io.readBinary(new Uint8Array(raw)), root = doc.getRoot(), tris = () => root.listMeshes().reduce((a, m) => a + m.listPrimitives().reduce((b, p) => b + (p.getIndices() ?? p.getAttribute("POSITION")).getCount() / 3, 0), 0);
  const leaf = [], trunkSrc = [];
  for (const n of root.listNodes()) for (const p of n.getMesh()?.listPrimitives() || []) { const nn = nfc(n.getName()), mn = nn === "paint" || nn === "leaf" ? nn : nfc(p.getMaterial()?.getName()); if (/(^|_)leaf$/.test(mn)) leaf.push(split(n, p)); else if (/^paint$|trunk|줄기|bark/i.test(mn)) trunkSrc.push(split(n, p)); }
  const dense = (c) => c.n >= 36 && c.n <= 160 && c.n !== 48 && Math.min(...c.s) > 0.35 * Math.max(...c.s);
  const coneLike = (c) => c.n === 16 && c.s[1] > 0.5 && Math.abs(c.s[0] - c.s[2]) < 0.35 * Math.max(c.s[0], c.s[2]);
  { let d = 0, a = 0; for (const o of leaf) for (const c of o.comps) { a += c.n; if (dense(c)) d += c.n; } if (d < a * 0.15) return null; } // 이미 단순한 나무
  const before = tris(), leafBefore = leaf.reduce((a, o) => a + o.comps.reduce((b, c) => b + c.n, 0), 0);
  // 줄기: 옆면이 몇 개뿐인 가늘고 곧은 기둥 위에 잎이 있는 것
  const crowns = leaf.flatMap((o) => o.comps.filter((c) => (dense(c) && c.s[0] > 1.5) || coneLike(c))), cand = [];
  for (const o of trunkSrc) for (const c of o.comps) if (c.n >= 8 && c.n <= 24 && c.s[1] > 1.6 && Math.max(c.s[0], c.s[2]) < 1 && c.s[1] > 4 * Math.max(c.s[0], c.s[2])) cand.push({ c, x: c.c[0], z: c.c[2], y0: c.lo[1], y1: c.hi[1], lv: [] });
  const grid = new Map(), g = (q) => Math.floor(q / 4); for (const q of cand) { const k = g(q.x) + "," + g(q.z); (grid.get(k) || grid.set(k, []).get(k)).push(q); }
  for (const c of crowns) { // 잎은 밑에서 받치는 가장 가까운 줄기의 것
    let best = null, bd = 1e9; for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const q of grid.get(g(c.c[0]) + i + "," + (g(c.c[2]) + j)) || []) { const d = Math.hypot(q.x - c.c[0], q.z - c.c[2]); if (d < bd && d < 2.6 && c.hi[1] > q.y1 && c.lo[1] > q.y0 - 0.3 && c.lo[1] < q.y1 + (c.n === 16 ? 3.5 : 0.6)) { bd = d; best = q; } }
    if (best) best.lv.push(c);
  }
  const trees = cand.filter((q) => q.lv.length && q.lv.some((c) => Math.hypot(c.c[0] - q.x, c.c[2] - q.z) < 0.9));
  // 솎기: 큰 나무부터, 간격이 모자라면 뺀다. 너무 많이 빠지면 간격을 좁힌다
  for (const q of trees) q.size = Math.max(...q.lv.map((c) => c.s[0] * c.s[1]));
  const order = [...trees].sort((a, b) => b.size - a.size); let keep = trees, gap = GAP;
  if (trees.length > 12) for (;;) { keep = []; for (const q of order) if (!keep.some((k) => Math.hypot(k.x - q.x, k.z - q.z) < gap)) keep.push(q); if (keep.length >= trees.length * KEEP_MIN || gap < 2) break; gap -= 0.25; }
  const ks = new Set(keep), drop = new Set(); for (const q of trees) if (!ks.has(q)) { drop.add(q.c); q.lv.forEach((c) => drop.add(c)); }
  const owned = new Set(trees.flatMap((q) => q.lv)), lost = crowns.filter((c) => !owned.has(c) && trees.some((q) => !ks.has(q) && Math.hypot(c.c[0] - q.x, c.c[2] - q.z) < 1.2 && c.lo[1] > q.y0 + 1.5)); // 줄기는 빠졌는데 남은 잎
  for (const c of lost) drop.add(c);
  const kinds = {}; for (const q of keep) { const cn = q.lv.filter((c) => c.n === 16).length, k = cn === 2 ? "메타" : cn ? "소나무" : q.lv.length > 1 && q.lv.every((c) => Math.hypot(c.c[0] - q.x, c.c[2] - q.z) < 0.6) ? "은행" : "둥근·단풍"; kinds[k] = (kinds[k] || 0) + 1; }
  // 잎 조각 다시 쓰기
  const buf = root.listBuffers()[0];
  for (const o of leaf) {
    const { prim, node } = o, M = node.getWorldMatrix(), keepIdx = [], add = { pos: [], nor: [], uv: [], col: [], idx: [] };
    for (const c of o.comps) { if (drop.has(c)) continue; const kind = dense(c) ? "blob" : coneLike(c) ? "cone" : null; if (!kind) { for (const v of c.t) keepIdx.push(v); continue; } const R = newShape(o, c, kind), b = add.pos.length; for (const k of ["pos", "nor", "uv", "col"]) for (const v of R[k]) add[k].push(v); for (const i of R.idx) add.idx.push(i + b); }
    const N = prim.getAttribute("POSITION").getCount(), T = N + add.pos.length, src = { POSITION: add.pos.map((p) => invRow(M, p)), NORMAL: add.nor.map((v) => { const s = Math.hypot(M[0], M[1], M[2]); return [0, 1, 2].map((k) => (M[k * 4] * v[0] + M[k * 4 + 1] * v[1] + M[k * 4 + 2] * v[2]) / s); }), TEXCOORD_0: add.uv, COLOR_0: add.col };
    for (const s of prim.listSemantics()) {
      const a = prim.getAttribute(s), k = a.getElementSize(), A = a.getArray(), B = new A.constructor(T * k); B.set(A);
      const w = doc.createAccessor().setType(a.getType()).setNormalized(a.getNormalized()).setArray(B).setBuffer(buf); if (!src[s]) throw new Error(file + " 모르는 속성 " + s);
      src[s].forEach((v, i) => { const q = v.slice(0, k); while (q.length < k) q.push(1); w.setElement(N + i, a.getNormalized() ? q.map((z) => Math.max(-1, Math.min(1, z))) : q); }); prim.setAttribute(s, w);
    }
    prim.setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint32Array([...keepIdx, ...add.idx.map((i) => i + N)])).setBuffer(buf)); compactPrimitive(prim);
  }
  for (const o of trunkSrc) if (o.comps.some((c) => drop.has(c))) { const ix = []; for (const c of o.comps) if (!drop.has(c)) for (const v of c.t) ix.push(v); o.prim.setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint32Array(ix)).setBuffer(buf)); compactPrimitive(o.prim); }
  doc.setLogger(new Logger(Logger.Verbosity.WARN)); await doc.transform(prune({ keepLeaves: true, keepAttributes: true, keepExtras: true, keepIndices: true, keepSolidTextures: true }));
  const leafAfter = leaf.reduce((a, o) => a + o.prim.getIndices().getCount() / 3, 0), r = { file, before, after: tris(), leafBefore, leafAfter, trees: trees.length, keep: keep.length, lost: lost.length, gap, kinds, kb: raw.length };
  if (!dry) { const bin = await io.writeBinary(doc); fs.writeFileSync(path.join(OUT, file), bin); r.ka = bin.length; }
  return r;
}
const S = { leafBefore: 0, leafAfter: 0, trees: 0, keep: 0, kb: 0, ka: 0, n: 0 };
for (const file of fs.readdirSync(DIR).filter((f) => f.startsWith("place_") && f.endsWith(".glb")).sort()) {
  if (pick.length && !pick.some((p) => nfc(file).includes(nfc(p)))) continue;
  const r = await run(file); if (!r) continue; S.n++; for (const k in S) if (k !== "n") S[k] += r[k] || 0;
  console.log(nfc(file), `잎 ${r.leafBefore} → ${r.leafAfter}`, `나무 ${r.trees} → ${r.keep}(간격 ${r.gap})`, JSON.stringify(r.kinds), r.lost ? `뜬 잎 ${r.lost}` : "", r.ka ? `파일 ${(r.kb / 1e6).toFixed(2)} → ${(r.ka / 1e6).toFixed(2)}MB` : "");
}
console.log(`합계 ${S.n}개: 잎 삼각형 ${S.leafBefore} → ${S.leafAfter}, 나무 ${S.trees} → ${S.keep}그루, 파일 ${(S.kb / 1e6).toFixed(1)} → ${(S.ka / 1e6).toFixed(1)}MB`);
