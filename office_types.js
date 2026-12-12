// 범용 사무 건물 20종 — 맵 에디터 "🏢 사무 구역"을 채우는 건물들.
// "한국형 오피스 빌딩 3D 생성기" HTML의 6가지 외관(청록 커튼월·화강석 펀치창·알루미늄 리본창·성수 모던 브릭·
// 다크 루버·역세권 근생+오피스) × 5가지 색 테마를 층수·크기를 달리해 고른 것. 건물 이름 간판은 넣지 않는다.
// 모델은 tools/make_offices/build_offices.mjs가 models/offices_kr.glb(메시 office_<번호>) 한 파일로 만든다.
// 단위: 미터(게임 raw와 같음). w = 정면 폭, d = 깊이, 정면(로비·간판) = +Z.
//   f1: lobby(로비 유리+캐노피) | retail(1층 근생 상가+간판 띠) | piloti(필로티 개방)
//   roof: mech(옥탑+냉각탑) | heli(헬리포트) | garden(루프탑 조경+퍼걸러)
export const OFFICE_H_1F = 4.2, OFFICE_H_TYP = 3.4, OFFICE_H_PARA = 1.2;
export const OFFICE_TYPES = [
  // ── 낮은 건물(5~9층): 이면도로·역세권 근생 ──
  { style: "granite", theme: "warm", floors: 6, w: 16, d: 12, f1: "retail", roof: "mech" },
  { style: "granite", theme: "white", floors: 8, w: 20, d: 14, f1: "retail", roof: "garden" },
  { style: "ribbon", theme: "white", floors: 7, w: 18, d: 13, f1: "retail", roof: "mech" },
  { style: "brick", theme: "brick", floors: 6, w: 16, d: 12, f1: "retail", roof: "garden" },
  { style: "brick", theme: "warm", floors: 9, w: 20, d: 14, f1: "lobby", roof: "garden" },
  { style: "mixed", theme: "warm", floors: 7, w: 18, d: 13, f1: "retail", roof: "mech" },
  { style: "mixed", theme: "white", floors: 5, w: 15, d: 12, f1: "retail", roof: "mech" },
  { style: "louver", theme: "cool", floors: 9, w: 22, d: 15, f1: "piloti", roof: "mech" },
  { style: "curtain", theme: "white", floors: 8, w: 20, d: 14, f1: "retail", roof: "mech" },
  { style: "ribbon", theme: "teal", floors: 6, w: 17, d: 12, f1: "retail", roof: "mech" },
  // ── 높은 건물(10~20층): 큰길가 사옥·업무 빌딩 ──
  { style: "curtain", theme: "cool", floors: 15, w: 26, d: 18, f1: "lobby", roof: "mech" },
  { style: "curtain", theme: "teal", floors: 20, w: 30, d: 22, f1: "lobby", roof: "heli" },
  { style: "curtain", theme: "warm", floors: 12, w: 24, d: 17, f1: "piloti", roof: "mech" },
  { style: "granite", theme: "cool", floors: 11, w: 22, d: 16, f1: "lobby", roof: "mech" },
  { style: "ribbon", theme: "cool", floors: 11, w: 24, d: 15, f1: "lobby", roof: "garden" },
  { style: "louver", theme: "teal", floors: 14, w: 26, d: 18, f1: "lobby", roof: "mech" },
  { style: "ribbon", theme: "white", floors: 13, w: 26, d: 16, f1: "lobby", roof: "heli" },
  { style: "brick", theme: "brick", floors: 10, w: 22, d: 15, f1: "lobby", roof: "garden" },
  { style: "granite", theme: "white", floors: 16, w: 26, d: 18, f1: "lobby", roof: "heli" },
  { style: "curtain", theme: "white", floors: 18, w: 28, d: 20, f1: "lobby", roof: "mech" },
];
// 지붕(파라펫) 높이 — 옥탑 제외
export function officeHeight(t) {
  return OFFICE_H_1F + (t.floors - 1) * OFFICE_H_TYP + OFFICE_H_PARA;
}
// 기준층(외벽 타일 줄) 범위 — 게임이 층수를 바꿀 때(가운데 층을 빼거나 같은 층을 끼워 넣기) 쓴다.
// build_offices.mjs의 y1Top·yMainTop과 같은 규칙: 루버+로비는 1층이 0.75층 더 높고, 8층 이상 브릭은 맨 위 1층이 들여 쌓기.
export function officeShaft(t) {
  const y1 = t.style === "louver" && t.f1 === "lobby" ? OFFICE_H_1F + OFFICE_H_TYP * 0.75 : OFFICE_H_1F;
  const setback = t.style === "brick" && t.floors >= 8;
  const yMain = OFFICE_H_1F + ((setback ? t.floors - 1 : t.floors) - 1) * OFFICE_H_TYP;
  return { y1, yMain, rows: Math.floor((yMain - y1) / OFFICE_H_TYP + 1e-6) };
}
// 에디터에서 고를 수 있는 층수 범위
export const OFFICE_FLOORS_MIN = 3, OFFICE_FLOORS_MAX = 30;
// 예전 tall 값 → 층수 범위
export const OFFICE_TALL_FLOORS = { low: [5, 9], mix: [5, 20], high: [10, 20] };
// 층수 맞춘 지오메트리(P·N·UV 위치·법선·UV 배열, I 인덱스 — 원점 = 1층 바닥 가운데). 기준층 외벽 타일은 층마다 따로라서
//  - 낮출 땐: 둘째 기준층부터 k개 층 띠를 지우고(띠 안 삼각형 버림) 그 위는 k층만큼 내린다
//  - 높일 땐: 둘째 기준층 띠 안 삼각형을 위로 복사해 쌓고 그 위는 올린다
//  기둥·루버·코니스처럼 여러 층을 잇는 긴 면은 위쪽 꼭짓점만 움직여 함께 줄거나 늘어난다. 반환 { P, N, UV, I, n(꼭짓점 수) }
export function officeFloorVariant(t, P0, N0, U0, I0, n) {
  const nv = P0.length / 3;
  const { y1, rows } = officeShaft(t), H = OFFICE_H_TYP, e = 0.03;
  const dF = n - t.floors;
  if (dF < 0 && rows > 1) {
    const k = Math.min(-dF, rows - 1), c0 = y1 + H, c1 = c0 + k * H;
    const P = Float32Array.from(P0);
    for (let i = 0; i < nv; i++) {
      const y = P[i * 3 + 1];
      if (y > c1 - e) P[i * 3 + 1] = y - k * H;
      else if (y > c0 + e) P[i * 3 + 1] = c0;
    }
    const inBand = (i) => { const y = P0[i * 3 + 1]; return y > c0 - e && y < c1 + e; };
    const I = [];
    for (let q = 0; q < I0.length; q += 3) if (!(inBand(I0[q]) && inBand(I0[q + 1]) && inBand(I0[q + 2]))) I.push(I0[q], I0[q + 1], I0[q + 2]);
    return { P, N: N0, UV: U0, I: Uint32Array.from(I), n: nv };
  }
  if (dF > 0) {
    const b0 = y1 + H, b1 = b0 + H, ext = dF * H;
    const inBand = (i) => { const y = P0[i * 3 + 1]; return y > b0 - e && y < b1 + e; };
    let band = 0;
    for (let q = 0; q < I0.length; q += 3) if (inBand(I0[q]) && inBand(I0[q + 1]) && inBand(I0[q + 2])) band++;
    const total = nv + band * 3 * (dF + 1);
    const P = new Float32Array(total * 3), N = new Float32Array(total * 3), UV = new Float32Array(total * 2);
    P.set(P0); N.set(N0); UV.set(U0);
    for (let i = 0; i < nv; i++) if (P[i * 3 + 1] > b1 - e) P[i * 3 + 1] += ext;
    const I = new Uint32Array(I0.length + band * 3 * dF);
    let vo = nv, io = 0;
    for (let q = 0; q < I0.length; q += 3) {
      if (!(inBand(I0[q]) && inBand(I0[q + 1]) && inBand(I0[q + 2]))) { I[io++] = I0[q]; I[io++] = I0[q + 1]; I[io++] = I0[q + 2]; continue; }
      for (let j = 0; j <= dF; j++) {
        for (let m = 0; m < 3; m++) {
          const s = I0[q + m];
          P[vo * 3] = P0[s * 3]; P[vo * 3 + 1] = P0[s * 3 + 1] + j * H; P[vo * 3 + 2] = P0[s * 3 + 2];
          N[vo * 3] = N0[s * 3]; N[vo * 3 + 1] = N0[s * 3 + 1]; N[vo * 3 + 2] = N0[s * 3 + 2];
          UV[vo * 2] = U0[s * 2]; UV[vo * 2 + 1] = U0[s * 2 + 1];
          I[io++] = vo++;
        }
      }
    }
    return { P, N, UV, I, n: total };
  }
  return { P: P0, N: N0, UV: U0, I: I0, n: nv };
}
