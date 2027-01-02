// 응봉역·선로·응봉교를 브이월드 자리로(2027-01-02). 다시 돌려도 된다: node tools/make_eungbong_station/apply_map.mjs 버전 [모델판]
// 순서: build.mjs로 models/place_응봉역.glb를 만든 뒤 → 이 파일 → tools/make_eungbong/run.sh(역 둘레 땅·진입로)
import fs from "fs"; import { P, local, oldRaw, raw, at, warp, uv } from "./place.mjs";
const ROOT = new URL("../../", import.meta.url).pathname, VER = process.argv[2], MV = process.argv[3] || "v1"; if (!VER) throw new Error("버전을 적어 주세요");
const rd = (f) => fs.readFileSync(ROOT + f, "utf8"), wr = (f, s) => fs.writeFileSync(ROOT + f, s), r1 = (v) => +v.toFixed(1), p1 = (p) => `[${r1(p[0])}, ${r1(p[1])}]`;
let s = rd("map_data.js"); const nl = s.includes("\r\n") ? "\r\n" : "\n";
const one = (re, f) => { const n = (s.match(new RegExp(re.source, re.flags.includes("g") ? re.flags : re.flags + "g")) || []).length; if (n !== 1) throw new Error(`한 줄이어야 하는데 ${n}줄: ${re}`); s = s.replace(re, f); };
// ── 역 자리 ──
one(/\{ id: 641, name: "응봉역",.*?\}/, `{ id: 641, name: "응봉역", floors: 1, type: "지하철역", x: ${P[0]}, z: ${P[1]}, y: 0.3, model: "models/place_응봉역.glb", ver: "${MV}", rotationDeg: 0, scaleRatio: 1.585, terrain: "baked", station: "응봉", line: "경의중앙선" }`);
// ── 평지 구역 ── 서쪽은 실제 주차장·찻길 끝 + 1.5m, 나머지는 옛 둘레를 역과 함께 옮긴 것
export const ZONE = [...[[1517.2, 669.8], [1478.4, 648.3], [1497, 614.7]].map((p) => raw(...oldRaw(...p))), at(-33, 9.5), at(-47, 12.5), at(-46, 17), at(-37, 20.5), ...[[-36.5, 28.3], [-20, 31], [0, 34.5], [10, 36.3], [70, 36.5], [78, 33], [107, 30.8], [143, 27.3], [166, 24], [180, 17.5], [200, 16.5], [241, 16.5]].map((q) => at(...q)), at(241, -16), at(217, -21), at(17, -21)];
one(/\{ name: "응봉역 터\(평지\)", h: -46\.6, pts: \[\[.*?\]\] \}/, `{ name: "응봉역 터(평지)", h: -46.6, pts: [${ZONE.map(p1).join(", ")}] }`);
// ── 선로 이음새 ── 남쪽은 브이월드에서 짚은 선로 가운데(옥수 쪽으로 약 250m)
const N = p1(raw(5.8175, -10.4955)), S = p1(raw(-110.532, 199.4155));
one(/(\{ name: "왕십리역~응봉역 선로", pts: \[.*?\[1563\.5, 572\], )\[[-\d., ]+\]\]/, `$1${N}]`);
one(/(\{ name: "옥수역~응봉역 선로", pts: \[.*?\[1020, 1230\], ).*?\]\]/, `$1[1156.1, 1161.5], [1194.3, 1128.6], [1230.1, 1093.6], [1252.1, 1066.3], [1274.1, 1039.6], [1296.9, 1006.7], ${S}]`);
// ── 응봉교 ── 북쪽 끝은 서쪽으로 3m, 강 남쪽은 서쪽으로 최대 5m. 역 2번 출구 난간 틈도 연결판 자리로
// 상판 높이(raw): 역 쪽 토막과 강 위 토막이 (1576.1, 736.2)에서 2m 어긋나 턱이 있던 것을 한 흐름으로 잇는다. 2번 출구 연결판(-26.96)이 보도와 같은 높이
const DK = (a, b) => (l) => l.replace(/, deckA: [-\d.]+, deckB: [-\d.]+/, "").replace(/(elevA: [\d.]+, elevB: [\d.]+)/, `$1, deckA: ${a}, deckB: ${b}`);
const JB = "[1440.4, 157]", seg = (a, b, f) => one(new RegExp(`\\{ a: \\[${a}\\], b: \\[${b}\\], [^\\n]*?\\}`), f), gap = (l) => l.replace(/, railGap: "[^"]*"/, "");
seg("(?:1445\\.3, 155\\.9|1440\\.4, 157)", "1522\\.3, 516", (l) => gap(l).replace(/a: \[[^\]]*\]/, `a: ${JB}`).replace(/elevB: [\d.]+/, "elevB: 16.3"));
seg("1522\\.3, 516", "1539\\.7, 577\\.2", (l) => DK(-28.2, -27.2)(gap(l)).replace(" }", ', railGap: "R:56.8-62.8" }')); seg("1539\\.7, 577\\.2", "1559\\.9, 668\\.1", (l) => DK(-27.2, -30.5)(gap(l))); seg("1559\\.9, 668\\.1", "1576\\.1, 736\\.2", DK(-30.5, -33.5));
seg("1576\\.1, 736\\.2", "(?:1658\\.7, 1036\\.5|1650\\.4, 1036\\.9)", (l) => DK(-33.5, -37.4)(l).replace(/b: \[[^\]]*\]/, "b: [1650.4, 1036.9]").replace(/curve: \[[^\]]*\]/, "curve: [1623.8, 908]"));
seg("(?:1658\\.7, 1036\\.5|1650\\.4, 1036\\.9)", "(?:1691, 1185\\.3|1684\\.9, 1185\\.5)", (l) => l.replace(/a: \[[^\]]*\]/, "a: [1650.4, 1036.9]").replace(/b: \[[^\]]*\]/, "b: [1684.9, 1185.5]").replace(/curve: \[[^\]]*\]/, "curve: [1672, 1126.1]"));
seg("(?:1691, 1185\\.3|1684\\.9, 1185\\.5)", "1700\\.1, 1252\\.9", (l) => l.replace(/a: \[[^\]]*\]/, "a: [1684.9, 1185.5]")); wr("map_data.js", s);
// ── 역 모델 선로 자리표 ──
let w = rd("railway.js"); const pt = (q) => `[${q.map((v) => +v.toFixed(3)).join(", ")}]`, L = [[-112.456, 198.349], [-54.282, 93.394], [3.893, -11.562]].map((q) => local(...q)), R = [[-108.608, 200.482], [-50.433, 95.527], [7.742, -9.429]].map((q) => local(...q)), dx = L[2][0] - L[0][0], dz = L[2][1] - L[0][1], g = Math.hypot(dx, dz), d = [dx / g, dz / g];
const blk = `"place_응봉역.glb": { railY: 3.9, ends: [
    { name: "남쪽 선로", dir: [${-d[0].toFixed(5)}, ${-d[1].toFixed(5)}], tracks: [${pt(L[0])}, ${pt(R[0])}] },
    { name: "북쪽 선로", noPole: 80, dir: [${+d[0].toFixed(5)}, ${+d[1].toFixed(5)}], tracks: [${pt(L[2])}, ${pt(R[2])}] },
  ], routes: [
      { from: 0, to: 0, path: [${L.map(pt).join(", ")}] },
      { from: 1, to: 1, path: [${R.map(pt).join(", ")}] },
    ] },`.replace(/\n/g, w.includes("\r\n") ? "\r\n" : "\n");
if ((w.match(/"place_응봉역\.glb": \{[\s\S]*?\n {4}\] \},/g) || []).length !== 1) throw new Error("railway.js 응봉역"); w = w.replace(/"place_응봉역\.glb": \{[\s\S]*?\n {4}\] \},/, () => blk); wr("railway.js", w);
// ── 역 앞 차 길 ── 옛 차 길을 모델과 같은 식으로 옮긴다. 첫 점은 진입로(townGate) 끝
const GATE = at(-34.5, 23.2), A = [[1481, 593.2], [1478.4, 606.3], [1474, 620.1], [1466.2, 637.5], [1456, 657.2], [1417.6, 726.6], [1378.7, 795.6], [1348.4, 851.3], [1330.9, 886.9], [1313.2, 922.4], [1290.3, 964.1]], B = [[1469, 592], [1465.9, 601.1], [1461.7, 609.7], [1447.9, 634.6], [1374.9, 766.3], [1365.1, 791.7], [1354.4, 818.4], [1335.8, 855.2]];
const lane = (Q) => `  { town: "eungbong", pts: [${[p1(GATE), ...Q.map((q) => p1(raw(...oldRaw(...q))))].join(", ")}] },`;
let t = rd("town_lanes.js"), k = 0; t = t.replace(/ *\{ town: "eungbong", pts: .*?\]\] \},/g, () => lane([A, B][k++])); if (k !== 2) throw new Error("town_lanes " + k); wr("town_lanes.js", t);
// ── 버전 ──
for (const f of fs.readdirSync(ROOT).filter((v) => /\.(js|html)$/.test(v))) { const a = rd(f), b = a.replace(/((?:railway|town_lanes)\.js\?v=)\w+/g, `$1${VER}`).replace(/(\/trains\.js\?v=)\w+/g, `$1${VER}`); if (a !== b) { wr(f, b); console.log("버전", f); } } // trains.js가 railway.js를 부르므로 함께 올린다
let i = rd("index.html"); wr("index.html", i.replace(/(neighborhood3d\.js\?v=)\w+/, `$1${VER}`)); let n = rd("neighborhood3d.js"); wr("neighborhood3d.js", n.replace(/((?:map_data|town_lanes|railway)\.js\?v=)\w+/g, `$1${VER}`));
console.log("진입로 끝", p1(GATE), "선로", N, S); console.log("구역", JSON.stringify(ZONE.map((q) => q.map(r1))));
