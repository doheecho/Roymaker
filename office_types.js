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
