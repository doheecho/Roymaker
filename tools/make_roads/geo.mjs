// 게임 raw ↔ 실제 위경도. 기준은 맵 에디터의 브이월드 지도와 같다(vworld_bg.js의 식과 VWORLD_SHIFT를 그대로 쓴다)
//   node tools/make_roads/geo.mjs 1500 -1120        → 위도,경도
import { TERRAIN_ALIGN as A } from "../../terrain_align.js";
import { VWORLD_SHIFT as S } from "../../vworld_bg.js";
const OX = 14140452.565, OY = 4516947.625, R = 6378137;
export const rawToLatLng = (x, z) => [((2 * Math.atan(Math.exp((OY - (z - A.offsetZ - S.z) / A.scale) / R)) - Math.PI / 2) * 180) / Math.PI, (((OX + (x - A.offsetX - S.x) / A.scale) / R) * 180) / Math.PI];
export const latLngToRaw = (lat, lng) => [(((lng * Math.PI) / 180) * R - OX) * A.scale + A.offsetX + S.x, (OY - R * Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360))) * A.scale + A.offsetZ + S.z];
if (process.argv[2] && import.meta.url === `file://${process.argv[1]}`) console.log(rawToLatLng(+process.argv[2], +process.argv[3]).map((v) => v.toFixed(7)).join(","));
