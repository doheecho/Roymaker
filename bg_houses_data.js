// ── 한국형 배경 주택·다세대 필로티 빌라 팔레트 및 수동 추가 슬롯 ──
// 기본 생성은 map_editor.html에서 각 도로의 "🏘️ 주변 주택 자동생성"(houses: true | "left" | "right",
// houseStyle?: "villa")을 체크한 도로 주변에만 런타임으로 자동 배치된다.
// 필요 시 수동으로 특정 위치에 개별 주택/빌라를 추가하려면 아래 BG_HOUSES 배열에
// [typeIdx, rawX, rawZ, rotDeg, scaleX, scaleY, scaleZ, tintIdx] 형식으로 넣으면 함께 렌더링된다.

export const BG_HOUSE_TINTS = [
  0xffffff, // 0: 기본 화이트 석재
  0xf7f0e6, // 1: 따뜻한 아이보리
  0xedf0f4, // 2: 차가운 밝은 회색
  0xf6e9df, // 3: 붉은 기 감도는 미색
  0xede8de, // 4: 오래된 회베이지
  0xe6eaef, // 5: 연한 청회색
  0xf9f3ea, // 6: 햇살 크림
  0xebe3da, // 7: 차분한 돌빛
  0xeadfce, // 8: 옅은 모래빛 베이지 (다세대 빌라용)
  0xe4dfd8, // 9: 은은한 그레이지 (다세대 빌라용)
  0xecd8cc, // 10: 연한 테라코타 베이지 (다세대 빌라용)
  0xdde4ec, // 11: 밝은 스틸 블루그레이 (다세대 빌라용)
];

export const BG_HOUSES = [];
