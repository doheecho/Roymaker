// ── 행당한진타운 둘레 땅 ──
// 단지 GLB(place_행당한진타운.glb)는 거리뷰 사진으로 잡은 높이로 만들었고, 게임 지형은 90m 격자 수치표고라 단지 남쪽
// 언덕길(행당로6길)이 20m 넘게 낮게 나온다. 그래서 단지 둘레 땅만 사진 높이로 끌어올린다.
//  · 단지 밖: 6길을 따라 정한 높이(o.O)를 비중(o.W)만큼 섞고, 멀어지면 원래 지형으로 돌아간다
//  · 단지 안: GLB 바닥 바로 밑(지하 1층·램프가 있는 곳은 그 바닥 밑)으로 내려 땅이 모델을 뚫고 나오지 않게 한다
// 좌표와 높이는 모두 raw(m).
import { HANJIN_GROUND as D } from "./hanjin_ground_data.js?v=20261224a";

async function unzip(b64) {
  const bin = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  return new Uint8Array(await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
}
async function grid(b64, cols) {
  const u8 = await unzip(b64), d = new Int16Array(u8.buffer), out = new Float32Array(d.length);
  for (let i = 0, acc = 0; i < d.length; i++) { acc = i % cols ? ((acc + d[i]) << 16) >> 16 : d[i]; out[i] = acc / 100; }
  return out;
}
const [ox, oz, oc, ocols, orows] = D.o, [it, is, ic, icols, irows] = D.i, [mt, ms, mc, mcols, mrows] = D.m, [fx, fz, fk] = D.fit;
let O = null, WT = null, I = null, M = null, FULL = null;
try {
  [O, WT, I, M, FULL] = await Promise.all([grid(D.O, ocols), grid(D.W, ocols), grid(D.I, icols), unzip(D.M), unzip(D.F)]);
} catch (e) { console.warn("[한진타운] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); O = null; }

function bil(F, cols, rows, u, v) {
  const c = Math.max(0, Math.min(cols - 2, Math.floor(u))), r = Math.max(0, Math.min(rows - 2, Math.floor(v)));
  const p = Math.max(0, Math.min(1, u - c)), q = Math.max(0, Math.min(1, v - r)), i = r * cols + c;
  return (F[i] * (1 - p) + F[i + 1] * p) * (1 - q) + (F[i + cols] * (1 - p) + F[i + cols + 1] * p) * q;
}
export const HANJIN_BOX = O ? [ox, oz, ox + (ocols - 1) * oc, oz + (orows - 1) * oc] : null; // raw
export const HANJIN_EDGE = D.edge.map(([t, s]) => [fx + fk * t, fz + fk * s]); // 단지 둘레(raw)
const bitAt = (B, x, z) => {
  if (!O) return false;
  const c = Math.round(((x - fx) / fk - mt) / mc), r = Math.round(((z - fz) / fk - ms) / mc);
  if (c < 0 || r < 0 || c >= mcols || r >= mrows) return false;
  const k = r * mcols + c;
  return ((B[k >> 3] >> (7 - (k & 7))) & 1) === 1;
};
export const hanjinInside = (x, z) => bitAt(M, x, z);   // 땅을 단지 바닥 밑으로 내리는 자리(옹벽 안쪽)
export const hanjinOutline = (x, z) => bitAt(FULL, x, z); // 단지 GLB 둘레 전체
const inBox = (x, z) => O && x >= HANJIN_BOX[0] && x <= HANJIN_BOX[2] && z >= HANJIN_BOX[1] && z <= HANJIN_BOX[3];
export function hanjinWeight(x, z) {
  if (!inBox(x, z)) return 0;
  return hanjinInside(x, z) ? 1 : bil(WT, ocols, orows, (x - ox) / oc, (z - oz) / oc);
}
export function hanjinOuterY(x, z, base) {
  if (!inBox(x, z)) return base;
  const u = (x - ox) / oc, v = (z - oz) / oc, w = bil(WT, ocols, orows, u, v);
  return w > 0 ? base + (bil(O, ocols, orows, u, v) - base) * w : base;
}
export function hanjinGroundY(x, z, base) {
  if (!inBox(x, z)) return base;
  if (hanjinInside(x, z)) return bil(I, icols, irows, ((x - fx) / fk - it) / ic, ((z - fz) / fk - is) / ic);
  return hanjinOuterY(x, z, base);
}
