// 이촌역 배치 — 네이버 위성사진을 게임 raw 좌표에 맞춰 잰 값(1px = 0.2104 raw). 모델(build_ichon.mjs)과 맵 넣기(apply_map.mjs)가 같이 쓴다.
// (s, u): s = 선로를 따라 동쪽(서빙고 쪽) +, u = 남쪽(이촌로65가길·한가람아파트 쪽) +. 높이 0 = 선로가 놓인 땅(BASE)
import { Path } from "../make_oksu/layout.mjs";
export { Path };
const Z = [-6975, 5596.7]; export const BASE = -45.6; // Z = 역 한가운데(s 0, u 0)
export const D = [0.9324, 0.3614], R = [-0.3614, 0.9324];
export const at = (s, u) => [Z[0] + D[0] * s + R[0] * u, Z[1] + D[1] * s + R[1] * u];
export const su = ([x, z]) => { const a = x - Z[0], b = z - Z[1]; return [a * D[0] + b * D[1], a * R[0] + b * R[1]]; };
// 모델 원점(장소 자리). 게임이 장소 자리 둘레 땅을 평평하게 고르므로 지하 통로 위(s 0)를 피해 동쪽으로 비켜 둔다
export const SO = 60, O = at(SO, 0);
export const RAIL = 0.62, PF = 2.36, TU = 3, ED = 5.55; // 레일 윗면, 승강장 높이, 선로 가운데(±), 승강장 끝(±)
export const S0 = -186, S1 = 186; // 모델 선로 양 끝
export const N = { s0: -178, s1: 166, out: -15.5, roof: [-161, 154] }, S = { s0: -181, s1: 172, out: 15.9, roof: [-157, 154] }; // 북쪽(왕십리 방면)·남쪽(용산 방면) 승강장
export const GL = [-31, 41]; // 유리 지붕 구간(계단 자리)
// 지하 통로: 바닥·천장, 가운데 통로(선로와 서빙고로 밑을 가로지름), 출구 계단
export const FL = -7.4, CE = -2.9, GN = -1.7; // GN = 서빙고로 보도 높이
export const C = { s0: -4, s1: 12, u0: -71, u1: 33 };
export const ST = [{ t: -22, b: -4 }, { t: 30, b: 12 }], SU = [10.3, 14.9]; // 승강장 계단 두 벌(위 s, 아래 s), 옆 자리(±)
export const E5 = { u0: -21.4, u1: -16.4, b: -20, t: -31.2 }, E1 = { u0: -71, u1: -65.4, b: -34, t: -45.2 }, E4 = { u0: 27.6, u1: 33, b: 16, t: 29.8 };
// 서빙고로 가운데 선: 위성사진 연석 자리에서 잰 것(역 앞은 선로와 나란하다)
export const SBG_U = -43;
export const XR = [[-7183, 5475], [-7226, 5540]]; // 건널목 길(이촌로51길)
