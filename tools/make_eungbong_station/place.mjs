// 응봉역을 브이월드 자리로 옮기는 식(2027-01-02). 옛 모델 좌표(m) → (u, v) = 선로 따라 남쪽·서쪽 → 조금 돌리고 앞마당 폭을 맞춰 → 새 모델 좌표(m)
export const OLD = [1479, 670], P = [1488.5, 656], RS = 1.585; // 게임 자리(raw)와 배율. 배율은 스크린도어·열차 길이와 묶여 있어 그대로 둔다
const O = [5.8175, -10.4955], D = [-0.48479, 0.87463], W = [-0.87463, -0.48479], PHI = 0.0083; // PHI = 남쪽 끝이 2m 동쪽(선로가 0.5° 덜 기운다)
const lerp = (T, u) => { if (u <= T[0][0]) return T[0][1]; for (let i = 1; i < T.length; i++) if (u <= T[i][0]) { const [a, p] = T[i - 1], [b, q] = T[i]; return p + ((q - p) * (u - a)) / (b - a); } return T.at(-1)[1]; };
const pw = (K, v) => { if (v <= K[0][0]) return v + K[0][1] - K[0][0]; for (let i = 1; i < K.length; i++) if (v <= K[i][0]) { const [a, p] = K[i - 1], [b, q] = K[i]; return p + ((q - p) * (v - a)) / (b - a); } return v + K.at(-1)[1] - K.at(-1)[0]; };
// 주차장 서쪽 끝(M 모델 → T 실제), 찻길 동쪽 끝 E, 서쪽 끝(R → RT)
const M = [[-50, 32.5], [-30, 34], [-20, 35.4], [0, 36.4], [10, 36.6], [70, 36.7], [76, 33.4], [107, 32], [143, 29], [166, 25.3], [200, 21], [245, 21]];
const T = [[-50, 25.8], [-36, 27.3], [-20, 29.5], [0, 33], [10, 34.8], [70, 35], [76, 31.5], [107, 29.3], [143, 25.8], [166, 22.5], [200, 18.3], [245, 18]];
const E = [[140, 13.5], [166, 12.6], [200, 11.4], [245, 11.2]], R = [[140, 19.5], [166, 19.2], [180, 18.2], [200, 17.2], [245, 17]], RT = [[10, 18.2], [140, 18.2], [166, 17.7], [180, 15.6], [200, 14.8], [245, 14.5]];
export const uv = (x, z) => { const a = x - O[0], b = z - O[1]; return [a * D[0] + b * D[1], a * W[0] + b * W[1]]; };
export const xz = (u, v) => [O[0] + u * D[0] + v * W[0], O[1] + u * D[1] + v * W[1]];
export function warp(u, v) {
  if (v > 11) {
    const m = lerp(M, u), t = lerp(T, u), s = Math.min(1, Math.max(0, u / 10));
    const n = pw([[20, 20], [25.3, 25], [m, t]], v), r = lerp(R, u), q = lerp(RT, u), k = pw([[lerp(E, u), lerp(E, u)], [r, q], [r + 0.5, q + 0.5], [m, t]], v);
    v = n * (1 - s) + k * s;
  }
  return [u + PHI * v, v - PHI * u];
}
export const local = (x, z) => xz(...warp(...uv(x, z))); // 옛 모델 m → 새 모델 m
export const raw = (x, z) => { const q = local(x, z); return [P[0] + q[0] * RS, P[1] + q[1] * RS]; };
export const oldRaw = (X, Z) => [(X - OLD[0]) / RS, (Z - OLD[1]) / RS]; // 옛 게임 raw → 옛 모델 m
export const at = (u, v) => { const q = xz(u + PHI * v, v - PHI * u); return [P[0] + q[0] * RS, P[1] + q[1] * RS]; }; // 실제 (u, v) → 게임 raw
