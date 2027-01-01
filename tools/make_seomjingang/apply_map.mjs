// node tools/make_seomjingang/apply_map.mjs → map_data.js(평창문화로 선형 · 주차장 터 · 가게 자리). 다시 돌려도 된다
import fs from "fs"; import { ORIGIN, ROT, SCALE, GY, LIFT, SINK, pad, emptyZone } from "./layout.mjs";
const F = new URL("../../map_data.js", import.meta.url); let s = fs.readFileSync(F, "utf8"); const nl = s.includes("\r\n") ? "\r\n" : "\n", TAG = "// [섬진강]";
// 평창동 블록(tools/make_pyeongchang)이 길과 땅을 다시 놓은 뒤에는 이 파일의 옛 길·터를 되살리지 않는다
if (s.includes("// [평창동]")) { console.log("평창동 블록이 이미 있어 그만둔다. 모델만 바꿨으면 map_data.js에서 377번의 ver만 올리면 된다"); process.exit(0); }
// 옛 길(좌표로 찾는다: 맵 에디터로 저장하면 줄 끝 설명이 사라진다)
const OLD = ["-7172.2,-9231.8>-7084.5,-9373.8", "-6987.8,-9469.6>-7084.5,-9373.8", "-7293.4,-9082.3>-7314.6,-9110.5", "-7314.6,-9110.5>-7255.5,-9148.3", "-7230.9,-9111.5>-7255.5,-9148.3", "-7255.5,-9148.3>-7172.2,-9231.8"];
const W = "width: 26", X = "sidewalk: 5, lanes: 6";
const NEW = [ // 카카오 지도·로드뷰 촬영 좌표로 맞춘 평창문화로 중심선
  `{ a: [-7314.6, -9110.5], b: [-7232, -9137.5], ${W}, curve: [-7270, -9117], ${X} }`,
  `{ a: [-7232, -9137.5], b: [-7158.6, -9200], ${W}, curve: [-7184, -9162], ${X} }`,
  `{ a: [-7158.6, -9200], b: [-6998.5, -9441.9], ${W}, ${X} }`,
  `{ a: [-6998.5, -9441.9], b: [-6939.3, -9495.6], ${W}, curve: [-6975.9, -9476], ${X} }`];
const key = (l) => { const m = l.match(/^\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]/); return m && `${m[1]},${m[2]}>${m[3]},${m[4]}`; }, drop = new Set([...OLD, ...NEW.map(key)]);
function edit(name, keep, add) { const i = s.indexOf(`export const ${name} = [`), e = s.indexOf(`${nl}];`, i), L = s.slice(i, e).split(nl), K = L.filter(keep); const z = K.length - 1; if (add.length && !/[,[]\s*(\/\/.*)?$/.test(K[z])) K[z] += ","; s = s.slice(0, i) + [...K, ...add].join(nl) + s.slice(e); console.log(name, L.length, "→", K.length + add.length); }
edit("ROAD_SEGMENTS", (l) => !drop.has(key(l)), NEW.map((l) => `  ${l}, ${TAG} 평창문화로`));
s = s.replace("{ a: [-6987.8, -9469.6], b: [-6316.1, -9829.6]", "{ a: [-6939.3, -9495.6], b: [-6316.1, -9829.6]");
edit("TERRAIN_SHAPES", (l) => !l.includes('name: "섬진강민물장어'), pad().map((p, i) => `  { name: "섬진강민물장어 터 ${i + 1}", walls: false, pts: ${JSON.stringify(p)} }, ${TAG}`));
edit("FILL_ZONES", (l) => !l.includes('name: "섬진강민물장어'), [`  { name: "섬진강민물장어(자동 채움 비움)", style: "empty", pts: ${JSON.stringify(emptyZone())} }, ${TAG}`]);
s = s.replace(/(\{ id: 377, name: "섬진강민물장어", floors: 3, type: "식당", ).*/, (m, a) => `${a}x: ${ORIGIN[0]}, z: ${ORIGIN[1]}, model: "models/place_섬진강민물장어.glb", ver: "s3", rotationDeg: ${ROT}, y: ${+(LIFT + SINK).toFixed(2)}, scaleRatio: ${SCALE}, terrain: "baked" },`);
edit("PLACES", (l) => !l.includes('name: "섬진강민물장어 주차'), []);
fs.writeFileSync(F, s);
