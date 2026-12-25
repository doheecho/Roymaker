// banyan_ground.js 만들기: 둘레·평지·2m 격자 높이(압축). 쓰는 법: node tools/make_banyan/write_ground.mjs
import fs from "fs"; import path from "path"; import zlib from "zlib"; import { fileURLToPath } from "url";
import { O, BASE } from "./layout.mjs"; import { ring, GROUND as H, FREE, NX, NZ, X0, Z0, CELL } from "./field.mjs"; import { shapes } from "./ground_shapes.mjs";
const d = new Int16Array(NX * NZ); for (let j = 0; j < NZ; j++) { let p = 0; for (let i = 0; i < NX; i++) { const k = j * NX + i, v = Math.round((H[k] + BASE) * 100); d[k] = i ? v - p : v; p = v; } } void FREE;
const G = zlib.gzipSync(Buffer.from(d.buffer), { level: 9 }).toString("base64"), r1 = (v) => Math.round(v * 10) / 10;
fs.writeFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), "../../banyan_ground.js"), `// ── 반얀트리 서울 둘레 땅 ── tools/make_banyan/write_ground.mjs가 만든다(손으로 고치지 말 것)
// 지형이 90m 격자라 호텔 언덕의 비탈·길을 담지 못해서, 둘레(EDGE) 안쪽 땅 높이를 2m 격자로 매끈하게 정해 둔다.
// 평지(PADS)는 map_data.js TERRAIN_SHAPES의 "반얀트리 …" 구역과 같은 값이다. 좌표·높이는 raw(m, 우리집 = 0).
const [OX, OZ, C, NX, NZ] = ${JSON.stringify([r1(X0 + O[0]), r1(Z0 + O[1]), CELL, NX, NZ])};
const EDGE = ${JSON.stringify(ring.map(([x, z]) => [r1(x + O[0]), r1(z + O[1])]))};
const PADS = ${JSON.stringify(shapes().reverse().map((s) => [s.h, s.pts]))};
const DATA = "${G}";
let H = null;
try {
  const u8 = Uint8Array.from(atob(DATA), (c) => c.charCodeAt(0));
  const d = new Int16Array(await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  H = new Float32Array(d.length);
  for (let i = 0, a = 0; i < d.length; i++) { a = i % NX ? a + d[i] : d[i]; H[i] = a / 100; }
} catch (e) { console.warn("[반얀트리] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); H = null; }
const box = (P) => [Math.min(...P.map((p) => p[0])), Math.min(...P.map((p) => p[1])), Math.max(...P.map((p) => p[0])), Math.max(...P.map((p) => p[1]))];
const BOX = box(EDGE), PB = PADS.map((p) => box(p[1]));
const inP = (x, z, P) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > z) !== (P[j][1] > z) && x < ((P[j][0] - P[i][0]) * (z - P[i][1])) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
export const BANYAN_BOX = H && BOX;
export const banyanInside = (x, z) => !!H && x > BOX[0] && x < BOX[2] && z > BOX[1] && z < BOX[3] && inP(x, z, EDGE);
// 땅 높이(raw) — 둘레 밖이면 null
const padAt = (x, z) => { for (let k = 0; k < PADS.length; k++) { const b = PB[k]; if (x >= b[0] && x <= b[2] && z >= b[1] && z <= b[3] && inP(x, z, PADS[k][1])) return k; } return -1; };
export function banyanGroundY(x, z) {
  if (!banyanInside(x, z)) return null;
  const pd = padAt(x, z); if (pd >= 0) return PADS[pd][0];
  const u = (x - OX) / C, v = (z - OZ) / C, c = Math.max(0, Math.min(NX - 2, Math.floor(u))), r = Math.max(0, Math.min(NZ - 2, Math.floor(v))), p = u - c, q = v - r, i = r * NX + c;
  return (H[i] * (1 - p) + H[i + 1] * p) * (1 - q) + (H[i + NX] * (1 - p) + H[i + NX + 1] * p) * q;
}
// 땅 메시를 잘게 나누는 영역 번호: 높이 0.6m마다 다른 번호(비탈이 매끈하게 나뉜다)
// 평지 위는 null(TERRAIN_SHAPES 구역이 맡는다)
export function banyanRegion(x, z) { if (!banyanInside(x, z) || padAt(x, z) >= 0) return null; const y = banyanGroundY(x, z); return -5000 - Math.round((y + 40) / 0.6); }
`);
console.log("banyan_ground.js", NX, NZ, G.length);
