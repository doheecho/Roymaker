// 섬진강민물장어(평창문화로 108) 자리 값. 모델은 m 단위: X = 가게를 바라볼 때 오른쪽, Z = 길 쪽, Y = 위, (0,0,0) = 본 건물 앞벽 가운데 바닥
// 스카이뷰(카카오 레벨 1, 1px = 0.25m)와 로드뷰 촬영점(파노라마 1212346077: 모델 x = -2+s, z = 18.4-D)으로 쟀다
import fs from "fs";
export const ORIGIN = [-7071.7, -9263], ROT = -123.3, SCALE = 1.56, GY = 57, LIFT = 0.6, SINK = 0.5; // GY 길 높이, LIFT 주차장 바닥이 그보다 높은 만큼, SINK 터를 내린 만큼(모두 raw)
const a = (ROT * Math.PI) / 180, c = Math.cos(a), n = Math.sin(a), r2 = (v) => +v.toFixed(2);
export const raw = (x, z) => [ORIGIN[0] + SCALE * (c * x + n * z), ORIGIN[1] + SCALE * (-n * x + c * z)]; // 모델 m → 게임 raw
const G = JSON.parse(fs.readFileSync(new URL("./ground.json", import.meta.url))); // 손대기 전 땅 높이(8 raw 격자)
const nat = (x, z) => { const [p, q] = raw(x, z), u = (p - G.x0) / G.d, v = (q - G.z0) / G.d, i = Math.floor(u), j = Math.floor(v), s = u - i, t = v - j, H = G.h; return (H[j][i] * (1 - s) + H[j][i + 1] * s) * (1 - t) + (H[j + 1][i] * (1 - s) + H[j + 1][i + 1] * s) * t; };
export const LOT = { x0: -43, x1: 33, z0: -9, z1: 12.7 };
export function pad() { // 길·보도·주차장을 한 높이로. 양 끝 40m는 원래 땅으로 이어진다
  const S = [-108, -92, -76, -60, LOT.x0, LOT.x1, 42, 51, 60], C = 24.2 /* 길 가운데 */, w = (x) => (x < LOT.x0 ? Math.max(0, (x + 108) / 65) : x > LOT.x1 ? Math.max(0, (60 - x) / 27) : 1), sm = (t) => t * t * (3 - 2 * t);
  const P = (x, z = C) => { const t = sm(w(x)); return GY * t + nat(x, z) * (1 - t); }, out = [], V = (x, z, h) => [...raw(x, z).map(r2), r2(h)];
  for (let i = 0; i + 1 < S.length; i++) { const p = S[i], q = S[i + 1], lot = p === LOT.x0, N = (x, z) => nat(x, z);
    const row = (za, ha, zb, hb) => out.push([V(p, za, ha(p)), V(q, za, ha(q)), V(q, zb, hb(q)), V(p, zb, hb(p))]);
    const at = (z) => (x) => P(x, z); row(56, (x) => N(x, 56), 37, at(37)); const Z = lot ? [37, LOT.z1] : [37, 30, 24, 18, LOT.z1]; for (let j = 0; j + 1 < Z.length; j++) row(Z[j], at(Z[j]), Z[j + 1], at(Z[j + 1]));
    if (lot) { row(LOT.z1, () => GY - SINK, LOT.z0, () => GY - SINK); row(LOT.z0, () => GY - SINK, -28, (x) => N(x, -28)); }
    else { const e = (x) => (x === LOT.x0 || x === LOT.x1 ? GY - SINK : P(x, LOT.z1)), m = (x) => (x === LOT.x0 || x === LOT.x1 ? GY - SINK : N(x, LOT.z0)); row(LOT.z1, e, LOT.z0, m); row(LOT.z0, m, -28, (x) => N(x, -28)); }
  }
  return out;
}
export const emptyZone = () => [[-46, 13], [36, 13], [36, -22], [-46, -22]].map(([x, z]) => raw(x, z).map((v) => +v.toFixed(1)));
export const STALL = 52; // 주차칸 기울기: 차 앞이 건물 쪽 왼편
export const CARS = [["k3", -4.5, 4.5, STALL, "#b4b9bd"], ["gv80", 10.4, 4.6, STALL, "#ffffff"], ["santafe", -25.16, 6.6, STALL, "#ffffff"]]; // 모델, x, z, 방향, 색
