// ── 선로(기찻길) — 게임(neighborhood3d.js)과 맵 에디터(map_editor.html)가 같이 쓴다 ──
// map_data.js의 RAILWAYS 한 줄 = 선로 묶음 하나(도로처럼 지도에 점을 찍어 놓는다):
//   { name, pts: [[x, z], ...], tracks: 2, gap: 6, width: 24?, fence: "rail_chain", fenceSide: "both", wire: true, elev: 0 }
//     pts       = 가운데 선이 지나는 점(raw m). 점 사이는 부드러운 곡선으로 잇는다.
//     tracks    = 선로(레일 두 가닥) 수 1~12
//     gap       = 선로 가운데끼리 간격(m)
//     width     = 자갈 바닥 전체 폭(m). 없으면 선로 수·간격에 맞춰 자동
//     fence     = 울타리 종류(fence_types.js의 이름) 또는 "none", fenceSide = "both" | "left" | "right"(첫 점 → 끝 점 방향 기준)
//     wire      = false면 전철주·전차선 없음
//     elev      = 땅에서 띄우는 높이(m). 0이면 땅 위, 크면 기둥 위 고가 선로
//     endTracks·mergeLen = 끝에서 선로 수가 달라질 때: 첫 점에서 mergeLen(m)까지 가는 동안 tracks개가 가운데 endTracks개로 모인다
//                 (예: 6선 역을 나와 복선이 되는 곳. tracks와 짝수·홀수가 같아야 한다)
//     bridge    = true면 처음부터 끝까지 다리(양 끝 땅 높이를 곧게 잇는다). 안 켜도 강을 건너는 구간은 자동으로 다리가 된다
//     yA·yB     = (다리일 때) 역에 붙지 않은 첫 점·끝 점의 선로 바닥 높이. bridgeColor = 트러스 색, trussFrom = 첫 점에서 이만큼 지난 뒤부터 트러스
//     bridgeStyle = 다리 모양: "girder"(기본) | "arch" | "truss" | "cable" | "rainbow" — 도로 다리와 같은 모양을 쓴다
// 길이 단위는 도로와 같은 raw m다. 건물이 실제의 약 1.46배로 놓여 있어서 궤간도 1.435 × 1.46 ≈ 2.1m로 맞췄다.
export const RAIL_GAUGE = 2.1;
export const RAIL_EDGE = 3.6; // 맨 바깥 선로 가운데 → 자갈 바닥 끝(자동 폭)
export const RAIL_MAX_TRACKS = 12;
export const RAIL_GAP_MIN = 4.4;
export const RAIL_DEFAULTS = { tracks: 2, gap: 6, fence: "rail_chain", fenceSide: "both", wire: true, elev: 0 };
export const RAIL_TOP = 0.62; // 땅(또는 고가 상판)에서 레일 윗면까지(raw m)
const BED_Y = 0.35;
const STEP = 4; // 가운데 선을 이 간격(raw m)으로 나눈다
const SLEEPER_HALF = 1.95;
const JOIN_BLEND = 90; // 역 선로 간격 → 고른 간격으로 바뀌는 길이
const FENCE_OUT = 0.9; // 자갈 끝에서 울타리까지

const num = (v, d) => (Number.isFinite(+v) && v !== null && v !== "" ? +v : d);
export function railVal(r, key) {
  if (key === "tracks") return Math.max(1, Math.min(RAIL_MAX_TRACKS, Math.round(num(r.tracks, RAIL_DEFAULTS.tracks))));
  if (key === "gap") return Math.max(RAIL_GAP_MIN, num(r.gap, RAIL_DEFAULTS.gap));
  if (key === "elev") return Math.max(0, num(r.elev, 0));
  return r[key] ?? RAIL_DEFAULTS[key];
}
// 선로가 가운데로 모이는 묶음이면 { to: 남는 선로 수, i0: 남는 첫 선로 번호, len: 모이는 길이 }, 아니면 null
export function railMerge(r) {
  const n = railVal(r, "tracks"), to = Math.round(num(r.endTracks, n));
  if (to < 1 || to >= n || (n - to) % 2) return null;
  return { to, i0: (n - to) / 2, len: Math.max(80, num(r.mergeLen, 300)) };
}
export function railAutoWidth(r) { return Math.round(((railVal(r, "tracks") - 1) * railVal(r, "gap") + RAIL_EDGE * 2) * 10) / 10; }
export function railWidth(r) { return Math.max(railAutoWidth(r), num(r.width, 0)); }

// ── 선로가 들어 있는 역 모델: 양 끝에서 선로 묶음이 레일까지 딱 이어지게 하는 자리표 ──
// 모델 좌표(m, 북쪽이 -z) 기준 — 끝마다 선로 가운데 점 6개와 바깥으로 나가는 방향
// parked = 승강장에 서 있는 열차 { key: 열차 종류, a·b: 선로 양 끝 }. routes의 only = 그 선로에 서는 열차 종류, psd: false = 스크린도어 없음, stopFrac = 서는 자리(0~1)
// routes = 역 안에서 기차가 지나는 길(모델에 그려진 레일을 따라 잰 가운데 선). from·to = 첫째·둘째 끝의 선로 번호, to가 null이면 승강장에서 끝나는 선로
const STATION_RAILS = {
  "place_한남역.glb": { railY: 4.3, ends: [
    { name: "서쪽 선로", noPole: 12, dir: [-0.88902, 0.45787], tracks: [[-175.255, 87.787], [-173.24, 91.699]] },
    { name: "동쪽 선로", noPole: 95, dir: [0.88902, -0.45787], tracks: [[7.883, -6.535], [9.897, -2.623]] },
  ], routes: [
      { from: 0, to: 0, path: [[-175.255, 87.787], [-83.686, 40.626], [7.883, -6.535]] },
      { from: 1, to: 1, path: [[-173.24, 91.699], [-81.671, 44.538], [9.897, -2.623]] },
    ] },
  "place_응봉역.glb": { railY: 3.9, ends: [
    { name: "남쪽 선로", dir: [-0.48479, 0.87463], tracks: [[-112.456, 198.349], [-108.608, 200.482]] },
    { name: "북쪽 선로", noPole: 80, dir: [0.48479, -0.87463], tracks: [[3.893, -11.562], [7.742, -9.429]] },
  ], routes: [
      { from: 0, to: 0, path: [[-112.456, 198.349], [-54.282, 93.394], [3.893, -11.562]] },
      { from: 1, to: 1, path: [[-108.608, 200.482], [-50.433, 95.527], [7.742, -9.429]] },
    ] },
  "place_왕십리역_비트플렉스.glb": { railY: 0.4869, ends: [
    { name: "남쪽 선로", dir: [0.1528, 0.9883], tracks: [[40.541, 230.207], [45.155, 229.461], [55.827, 227.732], [61.402, 226.829], [67.171, 225.894], [70.631, 225.334]] },
    { name: "북쪽 선로", dir: [-0.2074, -0.9783], tracks: [[-31.095, -188.329], [-26.769, -189.029], [-10.906, -191.599], [-7.062, -192.222], [2.744, -193.81], [6.59, -194.432]] },
 ], routes: [
      { from: 0, to: 0, path: [[40.54, 230.21], [19.49, 101.9], [10.89, 49.9], [-4.47, -42.1], [-9.88, -74.1], [-15.43, -106.1], [-19.72, -130.1], [-22.64, -146.1], [-26.46, -166.1], [-31.09, -188.33]] },
      { from: 1, to: 1, path: [[45.16, 229.46], [13.53, 37.9], [-0.48, -46.1], [-5.21, -74.1], [-10.81, -106.1], [-17.39, -142.1], [-22.0, -166.1], [-26.77, -189.03]] },
      { from: 2, to: 2, path: [[55.83, 227.73], [39.53, 125.9], [24.95, 33.9], [16.78, -18.1], [-3.78, -150.1], [-7.07, -170.1], [-10.91, -191.6]] },
      { from: 3, to: 3, path: [[61.4, 226.83], [51.55, 165.9], [24.71, -2.1], [1.88, -146.1], [-0.13, -158.1], [-2.33, -170.1], [-3.99, -178.1], [-7.06, -192.22]] },
      { from: 4, to: 4, path: [[67.17, 225.89], [61.12, 181.9], [51.6, 113.9], [46.93, 81.9], [42.06, 49.9], [18.39, -102.1], [12.49, -142.1], [10.0, -158.1], [8.63, -166.1], [7.09, -174.1], [2.74, -193.81]] },
      { from: 5, to: 5, path: [[70.63, 225.33], [63.0, 169.9], [56.25, 117.9], [54.11, 101.9], [51.31, 81.9], [46.53, 49.9], [32.91, -38.1], [22.2, -106.1], [17.37, -138.1], [14.86, -154.1], [12.8, -166.1], [11.22, -174.1], [9.45, -182.1], [6.59, -194.43]] },
    ] },
  "place_서울역.glb": { railY: -1.6, ends: [
    { name: "남쪽 선로", dir: [0, 1], tracks: [[-67.4, 835], [-63.1, 835], [-57.6, 835], [-53.3, 835], [-40.4, 835], [-36.4, 835]] },
    { name: "북쪽 선로", dir: [0, -1], tracks: [[-61.4, -430], [-58, -430], [-54.4, -430]] },
 ], routes: [
      { from: 2, to: 0, path: [[-57.6, 835], [-57.53, 635], [-57.63, 615], [-58.01, 595], [-58.64, 580], [-59.62, 565], [-61.66, 540], [-65.54, 495], [-67.39, 470], [-69.49, 440], [-70.1, 430], [-70.61, 420], [-70.98, 410], [-71.31, 395], [-71.5, 375], [-71.57, 345], [-71.24, 215], [-71.18, 55], [-71.22, 0], [-71.39, -25], [-71.87, -60], [-72.24, -80], [-72.93, -105], [-73.1, -115], [-73.02, -125], [-72.62, -135], [-71.95, -145], [-69.7, -175], [-69.08, -185], [-68.56, -195], [-68.16, -205], [-67.43, -230], [-66.97, -240], [-66.33, -250], [-64.75, -270], [-64.07, -280], [-63.54, -290], [-63.14, -300], [-62.86, -310], [-62.74, -320], [-62.81, -330], [-63.16, -350], [-63.17, -360], [-62.93, -370], [-61.97, -390], [-61.59, -400], [-61.3, -415], [-61.4, -430]] },
      { from: 1, to: 1, path: [[-63.1, 835], [-62.94, 810], [-63.03, 800], [-63.28, 790], [-63.72, 780], [-64.36, 770], [-65.18, 760], [-65.66, 755], [-66.81, 745], [-68.23, 735], [-69.9, 725], [-73.44, 705], [-75.02, 695], [-76.46, 685], [-81.22, 650], [-83.14, 635], [-84.25, 625], [-86.62, 600], [-87.82, 590], [-89.3, 580], [-93.42, 555], [-94.81, 545], [-95.91, 535], [-96.79, 525], [-97.81, 510], [-98.31, 500], [-98.72, 485], [-98.84, 470], [-98.7, 410], [-98.59, 175], [-98.63, 10], [-98.95, -65], [-98.94, -90], [-98.71, -110], [-98.45, -120], [-98.04, -130], [-97.43, -140], [-97.02, -145], [-95.93, -155], [-95.23, -160], [-94.45, -165], [-92.6, -175], [-91.56, -180], [-89.32, -190], [-85.71, -205], [-75.65, -245], [-72.16, -260], [-70.13, -270], [-69.24, -275], [-67.78, -285], [-64.95, -310], [-61.72, -335], [-60.7, -345], [-59.92, -355], [-59.32, -365], [-58.64, -380], [-58.32, -390], [-58.05, -405], [-57.96, -415], [-58.0, -430]] },
      { from: 3, to: 2, path: [[-53.3, 835], [-53.3, 545], [-53.05, 530], [-52.69, 520], [-50.86, 485], [-50.34, 470], [-50.01, 450], [-49.73, 415], [-49.59, 320], [-49.53, -55], [-49.64, -75], [-49.94, -90], [-50.54, -105], [-52.07, -135], [-52.73, -150], [-53.2, -165], [-53.37, -175], [-53.51, -210], [-54.05, -265], [-54.23, -290], [-54.4, -430]] },
      { from: 0, to: null, path: [[-67.4, 835], [-68.06, 815], [-68.55, 805], [-69.22, 795], [-70.16, 785], [-71.36, 775], [-72.79, 765], [-75.28, 750], [-77.16, 740], [-79.22, 730], [-84.79, 705], [-88.01, 690], [-92.04, 670], [-102.84, 615], [-105.97, 600], [-111.34, 575], [-117.53, 545], [-119.7, 535], [-122.1, 525], [-124.83, 515], [-127.91, 505], [-132.85, 490], [-136.02, 480], [-138.86, 470], [-140.14, 465], [-141.31, 460], [-142.37, 455], [-144.18, 445], [-145.63, 435], [-146.79, 425], [-148.14, 410], [-149.05, 395], [-149.56, 380], [-149.85, 360], [-149.92, 320], [-149.51, 190], [-149.5, 24.5]] },
      { from: 4, to: null, path: [[-40.4, 835], [-40.41, 765], [-40.55, 740], [-40.79, 720], [-41.41, 695], [-41.95, 680], [-44.01, 630], [-44.48, 615], [-44.66, 605], [-44.73, 595], [-44.68, 580], [-44.49, 565], [-44.18, 550], [-43.88, 540], [-43.46, 530], [-42.6, 515], [-41.08, 495], [-40.18, 485], [-39.16, 475], [-37.96, 465], [-37.27, 460], [-35.66, 450], [-33.78, 440], [-30.72, 425], [-28.79, 415], [-27.09, 405], [-26.35, 400], [-25.69, 395], [-24.58, 385], [-23.75, 375], [-23.13, 365], [-22.45, 350], [-21.98, 335], [-21.7, 320], [-21.56, 305], [-21.46, 270], [-21.5, 104.5]] },
      { from: 5, to: null, path: [[-36.4, 835], [-36.39, 755], [-36.58, 720], [-36.84, 700], [-37.15, 685], [-37.77, 660], [-38.79, 625], [-39.12, 610], [-39.24, 600]] }, // 더 안쪽은 역 모델에 서 있는 전동차 자리라 그 앞에서 끝낸다
    ] },
  // ▼ 옥수역(tools/make_oksu/apply_map.mjs가 넣는다)
  "place_옥수역_경의중앙선.glb": { railY: 0.62, ends: [
    { name: "북쪽 선로", dir: [0.7705, -0.6374], tracks: [[309.65, 28.23], [306.08, 23.92], [302.51, 19.6], [298.94, 15.29]] },
    { name: "남쪽 선로", dir: [-0.7241, 0.6897], tracks: [[29.57, 253.3], [25.71, 249.24], [21.84, 245.19], [17.98, 241.13]] },
 ], routes: [
      { from: 0, to: 0, siding: true, side: "left", path: [[309.65, 28.23], [300.22, 35.89], [290.68, 43.38], [281.06, 50.72], [271.41, 57.94], [261.79, 65.09], [252.26, 72.27], [242.73, 79.54], [233.15, 86.81], [223.58, 94.05], [214.05, 101.3], [204.56, 108.57], [195.15, 115.89], [185.83, 123.3], [176.58, 130.81], [167.38, 138.43], [158.19, 146.1], [149, 153.82], [139.76, 161.53], [130.46, 169.2], [121.13, 176.81], [111.78, 184.37], [102.44, 191.9], [93.12, 199.43], [83.84, 206.98], [74.63, 214.57], [65.39, 222.26], [56.16, 229.9], [47.06, 237.54], [38.19, 245.3], [29.57, 253.3]] },
      { from: 1, to: 1, pass: true, side: "left", path: [[306.08, 23.92], [296.73, 31.51], [287.25, 38.95], [277.69, 46.25], [268.06, 53.45], [258.44, 60.61], [248.87, 67.81], [239.33, 75.09], [229.77, 82.35], [220.2, 89.59], [210.65, 96.84], [201.14, 104.13], [191.69, 111.49], [182.32, 118.93], [173.03, 126.49], [163.8, 134.12], [154.6, 141.81], [145.4, 149.52], [136.18, 157.22], [126.91, 164.87], [117.6, 172.46], [108.26, 180.01], [98.92, 187.54], [89.59, 195.08], [80.29, 202.65], [71.05, 210.27], [61.82, 217.94], [52.58, 225.59], [43.42, 233.28], [34.45, 241.14], [25.71, 249.24]] },
      { from: 2, to: 2, pass: true, side: "right", path: [[302.51, 19.6], [293.23, 27.14], [283.83, 34.52], [274.31, 41.78], [264.72, 48.95], [255.09, 56.12], [245.48, 63.35], [235.94, 70.63], [226.39, 77.88], [216.82, 85.13], [207.26, 92.39], [197.72, 99.7], [188.23, 107.08], [178.81, 114.57], [169.48, 122.16], [160.22, 129.82], [151, 137.52], [141.81, 145.23], [132.6, 152.91], [123.36, 160.54], [114.07, 168.11], [104.75, 175.65], [95.41, 183.18], [86.07, 190.73], [76.75, 198.31], [67.47, 205.96], [58.25, 213.63], [49, 221.28], [39.78, 229.03], [30.7, 236.98], [21.84, 245.19]] },
      { from: 3, to: 3, siding: true, side: "right", path: [[298.94, 15.29], [289.74, 22.76], [280.4, 30.09], [270.94, 37.31], [261.37, 44.46], [251.74, 51.63], [242.09, 58.89], [232.55, 66.18], [223.01, 73.42], [213.44, 80.66], [203.86, 87.94], [194.3, 95.27], [184.77, 102.68], [175.3, 110.2], [165.92, 117.83], [156.63, 125.51], [147.41, 133.23], [138.21, 140.93], [129.02, 148.61], [119.81, 156.21], [110.54, 163.76], [101.23, 171.29], [91.89, 178.83], [82.54, 186.38], [73.2, 193.98], [63.89, 201.65], [54.68, 209.32], [45.42, 216.97], [36.14, 224.77], [26.96, 232.81], [17.98, 241.13]] },
    ] },
  "place_옥수역_3호선.glb": { railY: 19.5, ends: [
    { name: "북쪽 선로", dir: [-0.2291, -0.9734], tracks: [[-83.18, -220.42], [-88.63, -219.14]] },
    { name: "남쪽 선로", dir: [0.4648, 0.8854], tracks: [[51.1, 88.65], [46.14, 91.25]] },
 ], routes: [
      { from: 0, to: 0, side: "left", path: [[-83.18, -220.42], [-80.31, -208.71], [-77.23, -197.05], [-73.97, -185.43], [-70.57, -173.85], [-67.04, -162.3], [-63.4, -150.77], [-59.67, -139.28], [-55.83, -127.83], [-51.83, -116.45], [-47.63, -105.16], [-43.14, -94.02], [-38.22, -83.08], [-32.95, -72.24], [-27.54, -61.41], [-22.21, -50.52], [-16.88, -39.67], [-11.47, -28.86], [-5.95, -18.13], [-0.25, -7.51], [5.62, 3.05], [11.52, 13.64], [17.34, 24.3], [23.02, 35.02], [28.63, 45.75], [34.23, 56.49], [39.85, 67.21], [45.47, 77.93], [51.1, 88.65]] },
      { from: 1, to: 1, side: "right", path: [[-88.63, -219.14], [-85.73, -207.33], [-82.63, -195.58], [-79.36, -183.89], [-75.94, -172.24], [-72.39, -160.63], [-68.73, -149.07], [-64.99, -137.53], [-61.12, -126.02], [-57.1, -114.55], [-52.85, -103.15], [-48.29, -91.83], [-43.29, -80.69], [-37.96, -69.75], [-32.56, -58.92], [-27.24, -48.06], [-21.9, -37.18], [-16.47, -26.33], [-10.91, -15.53], [-5.16, -4.82], [0.73, 5.79], [6.62, 16.35], [12.4, 26.94], [18.06, 37.62], [23.67, 48.34], [29.26, 59.08], [34.89, 69.81], [40.52, 80.53], [46.14, 91.25]] },
    ] },
  // ▲ 옥수역
  // ▼ 용산역(tools/make_yongsan/apply_map.mjs가 넣는다): 앞 = 타는 곳 10·9·6·5·4·3번, 뒤 = 2·1번
  "place_용산역_경부선.glb": { railY: 0.62, ends: [
    { name: "북쪽 선로", dir: [0.7254, -0.6884], tracks: [[382.13, -410.89], [386.26, -406.54], [390.39, -402.19], [394.52, -397.84], [398.65, -393.48], [402.78, -389.13]] },
    { name: "남쪽 선로", dir: [-0.7254, 0.6884], tracks: [[-466.22, 380.4], [-462.09, 384.75], [-457.96, 389.1], [-453.83, 393.45], [-449.7, 397.81], [-445.57, 402.16]] },
  ], routes: [
      { from: 0, to: 0, side: "left", stopFrac: 0.50064, psd: false, path: [[382.13, -410.89], [367.54, -397.21], [352.21, -384.31], [336.12, -372.21], [319.42, -360.75], [302.29, -349.75], [284.88, -339.03], [267.37, -328.43], [249.92, -317.77], [232.68, -306.87], [215.84, -295.56], [199.55, -283.68], [183.97, -271.04], [140.21, -229.98], [96.69, -188.68], [53.16, -147.37], [9.64, -106.07], [-33.89, -64.76], [-77.41, -23.46], [-120.93, 17.84], [-164.46, 59.15], [-207.98, 100.45], [-251.51, 141.76], [-295.03, 183.06], [-309.32, 197.05], [-323.02, 211.68], [-336.22, 226.82], [-349.05, 242.36], [-361.6, 258.19], [-374.01, 274.17], [-386.39, 290.19], [-398.84, 306.12], [-411.49, 321.84], [-424.45, 337.24], [-437.84, 352.19], [-451.76, 366.57], [-466.22, 380.4]] },
      { from: 1, to: 1, side: "right", stopFrac: 0.50036, psd: false, path: [[386.26, -406.54], [371.7, -392.82], [356.68, -379.6], [341.17, -366.89], [325.29, -354.57], [309.13, -342.54], [292.8, -330.69], [276.4, -318.91], [260.04, -307.1], [243.82, -295.14], [227.84, -282.92], [212.21, -270.33], [197.03, -257.27], [153.36, -216.12], [109.83, -174.82], [66.31, -133.52], [22.79, -92.21], [-20.74, -50.91], [-64.26, -9.6], [-107.79, 31.7], [-151.31, 73], [-194.83, 114.31], [-238.36, 155.61], [-281.88, 196.92], [-296.29, 210.79], [-310.4, 224.97], [-324.28, 239.4], [-337.98, 254.03], [-351.54, 268.79], [-365.04, 283.62], [-378.52, 298.47], [-392.04, 313.29], [-405.65, 328], [-419.41, 342.55], [-433.38, 356.89], [-447.61, 370.95], [-462.09, 384.75]] },
      { from: 2, to: 2, side: "right", stopFrac: 0.49951, path: [[390.39, -402.19], [375.92, -388.38], [361.85, -374.15], [348.18, -359.5], [334.82, -344.52], [321.7, -329.29], [308.72, -313.92], [295.79, -298.48], [282.84, -283.08], [269.76, -267.8], [256.49, -252.73], [242.92, -237.97], [228.98, -223.61], [185.58, -182.18], [142.05, -140.87], [98.53, -99.57], [55, -58.26], [11.48, -16.96], [-32.04, 24.34], [-75.57, 65.65], [-119.09, 106.95], [-162.62, 148.26], [-206.14, 189.56], [-249.66, 230.86], [-264.42, 244.38], [-279.84, 257.18], [-295.82, 269.39], [-312.24, 281.15], [-328.95, 292.6], [-345.83, 303.86], [-362.75, 315.09], [-379.58, 326.41], [-396.19, 337.97], [-412.45, 349.89], [-428.22, 362.32], [-443.39, 375.4], [-457.96, 389.1]] },
      { from: 3, to: 3, side: "left", stopFrac: 0.49951, path: [[394.52, -397.84], [380.05, -384.03], [365.97, -369.81], [352.29, -355.16], [338.93, -340.19], [325.79, -324.98], [312.79, -309.63], [299.85, -294.21], [286.88, -278.82], [273.79, -263.56], [260.5, -248.51], [246.92, -233.76], [232.97, -219.4], [189.57, -177.97], [146.04, -136.66], [102.52, -95.36], [59, -54.06], [15.47, -12.75], [-28.05, 28.55], [-71.58, 69.86], [-115.1, 111.16], [-158.62, 152.46], [-202.15, 193.77], [-245.67, 235.07], [-260.42, 248.59], [-275.84, 261.39], [-291.81, 273.62], [-308.21, 285.39], [-324.91, 296.85], [-341.77, 308.14], [-358.68, 319.38], [-375.49, 330.72], [-392.09, 342.29], [-408.33, 354.23], [-424.1, 366.67], [-439.26, 379.75], [-453.83, 393.45]] },
      { from: 4, to: 4, side: "right", stopFrac: 0.49928, path: [[398.65, -393.48], [384.21, -379.64], [370.41, -365.13], [357.28, -349.91], [344.66, -334.15], [332.42, -317.99], [320.42, -301.59], [308.5, -285.09], [296.54, -268.64], [284.39, -252.39], [271.9, -236.49], [258.93, -221.1], [245.35, -206.36], [202.03, -164.84], [158.5, -123.53], [114.98, -82.23], [71.46, -40.93], [27.93, 0.38], [-15.59, 41.68], [-59.12, 82.99], [-102.64, 124.29], [-146.16, 165.59], [-189.69, 206.9], [-233.21, 248.2], [-248.06, 261.61], [-263.87, 274.01], [-280.47, 285.57], [-297.67, 296.5], [-315.3, 306.98], [-333.17, 317.2], [-351.1, 327.37], [-368.89, 337.67], [-386.38, 348.31], [-403.36, 359.47], [-419.66, 371.34], [-435.1, 384.13], [-449.7, 397.81]] },
      { from: 5, to: 5, side: "left", stopFrac: 0.49928, path: [[402.78, -389.13], [388.34, -375.29], [374.54, -360.78], [361.39, -345.58], [348.77, -329.83], [336.51, -313.69], [324.49, -297.3], [312.56, -280.81], [300.58, -264.38], [288.41, -248.15], [275.91, -232.27], [262.93, -216.88], [249.34, -202.15], [206.02, -160.63], [162.5, -119.33], [118.97, -78.02], [75.45, -36.72], [31.92, 4.58], [-11.6, 45.89], [-55.12, 87.19], [-98.65, 128.5], [-142.17, 169.8], [-185.7, 211.1], [-229.22, 252.41], [-244.07, 265.82], [-259.87, 278.22], [-276.46, 289.8], [-293.65, 300.74], [-311.26, 311.23], [-329.12, 321.48], [-347.02, 331.66], [-364.8, 341.98], [-382.27, 352.63], [-399.24, 363.8], [-415.54, 375.69], [-430.97, 388.48], [-445.57, 402.16]] },
    ], parked: [{ key: "ktx", a: [132.22, -238.39], b: [-274, 147.11] }, { key: "maum", a: [142.84, -198.15], b: [-234.37, 159.82] }] },
  "place_용산역_광장.glb": { railY: 0.62, ends: [
    { name: "북쪽 선로", dir: [0.7254, -0.6884], tracks: [[446.15, -343.43], [450.28, -339.08]] },
    { name: "남쪽 선로", dir: [-0.7254, 0.6884], tracks: [[-419.41, 429.72], [-415.28, 434.08]] },
  ], routes: [
      { from: 0, to: 0, side: "right", stopFrac: 0.49979, only: ["gj", "itx"], path: [[446.15, -343.43], [431.61, -329.7], [416.76, -316.29], [401.6, -303.21], [386.18, -290.4], [370.59, -277.77], [354.88, -265.27], [339.13, -252.81], [323.41, -240.33], [307.77, -227.74], [292.3, -214.99], [277.05, -202.01], [262.1, -188.7], [218.48, -147.5], [174.96, -106.2], [131.43, -64.89], [87.91, -23.59], [44.38, 17.71], [0.86, 59.02], [-42.66, 100.32], [-86.19, 141.63], [-129.71, 182.93], [-173.24, 224.23], [-216.76, 265.54], [-231.44, 279.12], [-246.6, 292.2], [-262.16, 304.86], [-278.03, 317.2], [-294.11, 329.31], [-310.31, 341.29], [-326.54, 353.25], [-342.7, 365.27], [-358.71, 377.46], [-374.47, 389.91], [-389.88, 402.73], [-404.85, 416], [-419.41, 429.72]] },
      { from: 1, to: 1, side: "left", stopFrac: 0.49938, only: ["gj", "itx"], path: [[450.28, -339.08], [435.75, -325.33], [421.04, -311.78], [406.12, -298.44], [391.06, -285.26], [375.88, -272.2], [360.63, -259.21], [345.36, -246.25], [330.1, -233.27], [314.9, -220.24], [299.79, -207.1], [284.83, -193.81], [270.05, -180.33], [226.47, -139.09], [182.94, -97.78], [139.42, -56.48], [95.89, -15.18], [52.37, 26.13], [8.85, 67.43], [-34.68, 108.74], [-78.2, 150.04], [-121.73, 191.35], [-165.25, 232.65], [-208.77, 273.95], [-223.5, 287.49], [-238.84, 300.38], [-254.69, 312.73], [-270.93, 324.68], [-287.45, 336.33], [-304.11, 347.83], [-320.81, 359.28], [-337.43, 370.83], [-353.85, 382.58], [-369.95, 394.68], [-385.61, 407.23], [-400.71, 420.37], [-415.28, 434.08]] },
    ] },
  // ▲ 용산역
};
export function railStationAnchors(places) {
  const out = [];
  (places || []).forEach((p) => {
    const def = p.model && STATION_RAILS[p.model.split("/").pop()];
    if (!def) return;
    const th = ((p.rotationDeg || 0) * Math.PI) / 180, s = p.scaleRatio ?? 1, c = Math.cos(th), sn = Math.sin(th);
    const T = ([x, z]) => [p.x + s * (c * x + sn * z), p.z + s * (-sn * x + c * z)];
    const routes = (def.routes || []).map((r) => ({ from: r.from, to: r.to, side: r.side, pass: r.pass, siding: r.siding, only: r.only, psd: r.psd, stopFrac: r.stopFrac, path: r.path.map(T) })), parked = (def.parked || []).map((k) => ({ key: k.key, a: T(k.a), b: T(k.b) }));
    def.ends.forEach((e) => {
      const pts = e.tracks.map(T);
      const dx = c * e.dir[0] + sn * e.dir[1], dz = -sn * e.dir[0] + c * e.dir[1];
      const a = pts[0], b = pts[pts.length - 1];
      out.push({ placeId: p.id, name: `${p.name || "역"} ${e.name}`, x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, dir: [dx, dz], tracks: pts, railY: def.railY * s, routes, parked, noPole: e.noPole || 0 }); // noPole: 이 끝에서 그 거리(raw m)까지는 역 건물 밑이라 전철주를 세우지 않는다
    });
  });
  return out;
}
const ANCHOR_R = 4;
function anchorAt(p, anchors) {
  return (anchors || []).find((a) => Math.hypot(a.x - p[0], a.z - p[1]) < ANCHOR_R) || null;
}

// ── 가운데 선: 점들을 지나는 곡선(centripetal Catmull–Rom)을 STEP 간격으로 나눈 표본 ──
// → [{ x, z, s, ux, uz }] (ux·uz = 나아가는 방향). 왼쪽 법선 = (uz, -ux) … 나아가는 방향의 왼쪽(지도 위에서 보아)
function crPoint(p0, p1, p2, p3, t) {
  const d = (a, b) => Math.max(1e-4, Math.sqrt(Math.hypot(b[0] - a[0], b[1] - a[1])));
  const t0 = 0, t1 = t0 + d(p0, p1), t2 = t1 + d(p1, p2), t3 = t2 + d(p2, p3), u = t1 + (t2 - t1) * t;
  const L = (a, b, ta, tb) => [0, 1].map((k) => (a[k] * (tb - u) + b[k] * (u - ta)) / (tb - ta));
  const A1 = L(p0, p1, t0, t1), A2 = L(p1, p2, t1, t2), A3 = L(p2, p3, t2, t3);
  return L(L(A1, A2, t0, t2), L(A2, A3, t1, t3), t1, t2);
}
export function railCenterline(r, anchors) {
  const P = (r.pts || []).filter((p) => Array.isArray(p) && p.length >= 2).map((p) => [+p[0], +p[1]]).filter((p, i, a) => !i || Math.hypot(p[0] - a[i - 1][0], p[1] - a[i - 1][1]) > 0.3);
  if (P.length < 2) return [];
  const n = P.length, A = anchorAt(P[0], anchors), B = anchorAt(P[n - 1], anchors);
  const mirror = (a, b) => [2 * a[0] - b[0], 2 * a[1] - b[1]];
  const len = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
  // 역에 붙은 끝은 역 선로가 나가는 방향으로 곧게 시작한다
  const G0 = A ? [P[0][0] - A.dir[0] * len(P[0], P[1]), P[0][1] - A.dir[1] * len(P[0], P[1])] : mirror(P[0], P[1]);
  const G1 = B ? [P[n - 1][0] - B.dir[0] * len(P[n - 1], P[n - 2]), P[n - 1][1] - B.dir[1] * len(P[n - 1], P[n - 2])] : mirror(P[n - 1], P[n - 2]);
  const Q = [G0, ...P, G1], fine = [P[0]];
  for (let i = 1; i < Q.length - 2; i++) {
    const m = Math.max(4, Math.ceil(len(Q[i], Q[i + 1]) / 2));
    for (let k = 1; k <= m; k++) fine.push(crPoint(Q[i - 1], Q[i], Q[i + 1], Q[i + 2], k / m));
  }
  const cum = [0];
  for (let i = 1; i < fine.length; i++) cum.push(cum[i - 1] + len(fine[i - 1], fine[i]));
  const total = cum[cum.length - 1], N = Math.max(2, Math.round(total / STEP)), out = [];
  let j = 0;
  for (let k = 0; k <= N; k++) {
    const s = (k / N) * total;
    while (j < cum.length - 2 && cum[j + 1] < s) j++;
    const t = (s - cum[j]) / Math.max(1e-6, cum[j + 1] - cum[j]);
    out.push({ x: fine[j][0] + (fine[j + 1][0] - fine[j][0]) * t, z: fine[j][1] + (fine[j + 1][1] - fine[j][1]) * t, s });
  }
  out.forEach((p, i) => {
    const a = out[Math.max(0, i - 1)], b = out[Math.min(N, i + 1)], l = len([a.x, a.z], [b.x, b.z]) || 1;
    p.ux = (b.x - a.x) / l; p.uz = (b.z - a.z) / l;
  });
  if (A) { out[0].ux = A.dir[0]; out[0].uz = A.dir[1]; }
  if (B) { out[N].ux = -B.dir[0]; out[N].uz = -B.dir[1]; }
  return out;
}

// ── 단면: 표본마다 선로 가운데들의 옆 거리(off, 왼쪽이 -)와 자갈 바닥 양 끝(l, r) ──
export function railLayout(r, anchors) {
  const line = railCenterline(r, anchors);
  if (!line.length) return null;
  const n = railVal(r, "tracks"), gap = railVal(r, "gap"), half = railWidth(r) / 2, total = line[line.length - 1].s;
  const even = Array.from({ length: n }, (_, i) => (i - (n - 1) / 2) * gap);
  // 모이는 묶음: 바깥 선로가 안쪽부터 차례로 남는 선로에 붙는다(분기기처럼). 다 붙은 뒤에는 같은 자리를 지난다
  const mg = railMerge(r), half2 = mg ? ((mg.to - 1) * gap + RAIL_EDGE * 2) / 2 : half;
  const easeIn = (t) => { const q = Math.max(0, Math.min(1, t)); return q * q * (3 - 2 * q); };
  const mergeOffs = (off, s) => {
    if (!mg) return off;
    const lo = mg.i0, hi = mg.i0 + mg.to - 1;
    return off.map((v, i) => {
      const d = i < lo ? lo - i : i > hi ? i - hi : 0; // 남는 선로에서 몇 번째 바깥인가
      if (!d) return v;
      const span = mg.len * 0.62, s0 = ((mg.len - span) * (d - 1)) / Math.max(1, lo - 1 || 1);
      return v + (off[i < lo ? lo : hi] - v) * easeIn((s - s0) / span);
    });
  };
  const joinOffs = (p, an, end) => {
    // 역 선로 자리를 이 표본의 옆 거리로 — 왼쪽부터 순서대로. 선로 수가 다르면 가운데에 가까운 것부터 짝짓지 않고 고른 간격 그대로 둔다
    const need = end && mg ? mg.to : n;
    if (!an || an.tracks.length !== need) return null;
    const o = an.tracks.map(([x, z]) => -(x - p.x) * p.uz + (z - p.z) * p.ux).sort((a, b) => a - b);
    return need === n ? o : even.map((_, i) => o[Math.max(0, Math.min(need - 1, i - mg.i0))]);
  };
  const A = anchorAt([line[0].x, line[0].z], anchors), B = anchorAt([line[line.length - 1].x, line[line.length - 1].z], anchors);
  const ja = joinOffs(line[0], A), jb = joinOffs(line[line.length - 1], B, true);
  const ease = (t) => t * t * (3 - 2 * t);
  const bl = Math.min(JOIN_BLEND, ja && jb ? total / 2 : total);
  const secs = line.map((p) => {
    let off = even;
    if (ja && p.s < bl) { const k = ease(p.s / bl); off = off.map((v, i) => ja[i] + (v - ja[i]) * k); }
    off = mergeOffs(off, p.s);
    if (jb && total - p.s < bl) { const k = ease((total - p.s) / bl); off = off.map((v, i) => jb[i] + (v - jb[i]) * k); }
    const h = mg ? half + (half2 - half) * easeIn(p.s / mg.len) : half;
    // live[i]: 이 자리에서 i번째 선로가 따로 보이는가(남는 선로에 다 붙었으면 false)
    const live = mg ? off.map((v, i) => (i >= mg.i0 && i < mg.i0 + mg.to) || Math.abs(v - off[i < mg.i0 ? mg.i0 : mg.i0 + mg.to - 1]) > 0.12) : null;
    return { off, l: Math.min(-h, off[0] - RAIL_EDGE), r: Math.max(h, off[n - 1] + RAIL_EDGE), live };
  });
  return { line, secs, total, anchorA: A, anchorB: B, merge: mg };
}
// 표본 p에서 옆으로 d만큼 간 자리(raw). d < 0 = 왼쪽
export function railSide(p, d) { return [p.x - p.uz * d, p.z + p.ux * d]; }
// i번째 선로의 가운데 선(raw [x, z] 목록) — 기차를 달리게 할 때 쓴다
export function railTrackLine(L, i) { const k = railTrackEnd(L, i); return L.line.slice(0, k + 1).map((p, j) => railSide(p, L.secs[j].off[i])); }
// i번째 선로에서 기차가 옆 선로 기차와 부딪히지 않고 갈 수 있는 마지막 표본 번호(모이는 선로는 붙기 전에서 끝난다)
export function railTrackEnd(L, i) {
  const n = L.line.length, mg = L.merge;
  if (!mg || (i >= mg.i0 && i < mg.i0 + mg.to)) return n - 1;
  const m = i < mg.i0 ? mg.i0 : mg.i0 + mg.to - 1;
  let k = 0;
  while (k < n - 1 && Math.abs(L.secs[k + 1].off[i] - L.secs[k + 1].off[m]) >= 5.2) k++;
  return k;
}
// 자갈 바닥 외곽선(에디터 그림용, raw)
export function railOutline(L) {
  return [...L.line.map((p, k) => railSide(p, L.secs[k].l)), ...L.line.map((p, k) => railSide(p, L.secs[k].r)).reverse()];
}
// 선로 둘레(울타리 포함) 다각형 — 자동 주택이 안 들어오게 막는 구역. 구부러져도 겹치지 않게 토막으로 나눈다
export function railClearZones(r, anchors, pad = 4) {
  const L = railLayout(r, anchors);
  if (!L) return [];
  const out = [], n = L.line.length;
  for (let i = 0; i < n - 1; i += 6) {
    const j = Math.min(n - 1, i + 6), q = (k, side) => railSide(L.line[k], side < 0 ? L.secs[k].l - pad : L.secs[k].r + pad);
    out.push({ name: "선로", pts: [q(i, -1), q(j, -1), q(j, 1), q(i, 1)] });
  }
  return out;
}

// ════════════════════════════════════════════════════════════════════
// 아래는 게임 쪽: 높이 정하기 → 땅 다듬기 구역 → 울타리 토막 → 3D 모양
// ════════════════════════════════════════════════════════════════════
// 선로는 도로처럼 땅 굴곡을 그대로 따라가면 어색하다 → 땅 높이를 길게 고르고 경사를 4% 안으로 눌러 "선로 높이"를 정한다.
// groundRaw(x, z) = 그 자리 땅 높이(raw m), wetAt(x, z) = 강(물·고수부지) 위인가
export function planRailway(r, anchors, { groundRaw, wetAt = () => false, anchorBaseY = () => null }) {
  const L = railLayout(r, anchors);
  if (!L) return null;
  const n = L.line.length, elev = railVal(r, "elev"), g = L.line.map((p) => groundRaw(p.x, p.z));
  const bZones = Array.isArray(r.bridgeZones) ? r.bridgeZones : [];
  const inBridgeZone = (x, z) => bZones.some((bz) => Math.hypot(x - bz.x, z - bz.z) <= (bz.r || 60));
  const wet = L.line.map((p, i) => inBridgeZone(p.x, p.z) || wetAt(p.x, p.z) || wetAt(...railSide(p, L.secs[i].l)) || wetAt(...railSide(p, L.secs[i].r)));
  // 물 위는 앞뒤 땅 높이를 잇는다
  for (let i = 0; i < n; i++) if (wet[i]) {
    let a = i, b = i;
    while (a >= 0 && wet[a]) a--;
    while (b < n && wet[b]) b++;
    const ga = a >= 0 ? g[a] : b < n ? g[b] : g[i], gb = b < n ? g[b] : ga;
    g[i] = ga + ((gb - ga) * (i - a)) / Math.max(1, b - a);
  }
  // 역 끝 바로 밖(20m 안)의 땅이 역 밑으로 푹 꺼져 있으면(옥수역 밑 둔치) 역 높이로 본다 — 안 그러면 그 앞 선로가 불룩 솟는다
  [[0, 1, L.anchorA], [n - 1, -1, L.anchorB]].forEach(([i0, d, an]) => {
    const b = an && anchorBaseY(an);
    if (b === null || b === undefined) return;
    for (let k = 0; k < Math.min(n, 6); k++) if (g[i0 + d * k] < b - 3) g[i0 + d * k] = b;
  });
  const W = Math.round(48 / STEP);
  let y = g.map((_, i) => {
    let s = 0, w = 0;
    for (let k = -W; k <= W; k++) { const j = Math.max(0, Math.min(n - 1, i + k)), q = W + 1 - Math.abs(k); s += g[j] * q; w += q; }
    return s / w;
  });
  const step = L.total / (n - 1), lim = 0.04 * step;
  const pin = (i0, an) => {
    const b = an && anchorBaseY(an);
    if (b === null || b === undefined) return;
    const d = b - y[i0], len = Math.max(110, Math.abs(d) / 0.03);
    for (let i = 0; i < n; i++) { const t = (Math.abs(i - i0) * step) / len; if (t < 1) y[i] += d * (1 - t * t * (3 - 2 * t)); }
  };
  const bzLift = (x, z) => {
    let best = 0;
    for (const bz of bZones) {
      const e = Number(bz.elev);
      if (!(e > 0)) continue;
      const rad = bz.r || 60, ramp = bz.ramp || Math.max(220, e / 0.032);
      const d = Math.hypot(x - bz.x, z - bz.z);
      if (d <= rad) best = Math.max(best, e);
      else if (d < rad + ramp) {
        const t = (d - rad) / ramp;
        best = Math.max(best, e * (1 - t * t * (3 - 2 * t)));
      }
    }
    return best;
  };
  y = y.map((v, i) => v + elev + bzLift(L.line[i].x, L.line[i].z));
  pin(0, L.anchorA); pin(n - 1, L.anchorB);
  // yA·yB = 역에 붙지 않은 끝의 선로 바닥 높이를 직접 정한 값(우리집 = 0, raw m)
  if (r.bridge) { const pick = (an, v, d) => (!an && Number.isFinite(v) ? v : d), a = pick(L.anchorA, r.yA, y[0]), b = pick(L.anchorB, r.yB, y[n - 1]); y = y.map((_, i) => a + ((b - a) * i) / (n - 1)); return { r, L, y, deck: y.map(() => true), wet, n }; }
  // 경사 제한: 역에 붙은 끝은 그대로 두고 나머지를 누른다
  const both = !!L.anchorA && !!L.anchorB, fixA = !!L.anchorA && !both, fixB = !!L.anchorB && !fixA && !both;
  if (both) { // 양 끝이 다 역이면 두 끝 높이에서 4% 경사로 닿을 수 있는 범위 안에 먼저 가둔다(그래야 아래에서 눌러도 끝이 안 움직인다)
    const a = y[0], b = y[n - 1];
    y = y.map((v, i) => { const q = lim * i, w = lim * (n - 1 - i); return Math.max(a - q, b - w, Math.min(a + q, b + w, v)); });
  }
  for (let pass = 0; pass < 2; pass++) {
    if (!fixB) for (let i = 1; i < n; i++) y[i] = Math.max(y[i - 1] - lim, Math.min(y[i - 1] + lim, y[i]));
    if (!fixA) for (let i = n - 2; i >= 0; i--) y[i] = Math.max(y[i + 1] - lim, Math.min(y[i + 1] + lim, y[i]));
    if (fixA || fixB) break;
  }
  const M = Math.ceil(10 / step);
  const deck = y.map((v, i) => {
    if (elev > 0.5 || bzLift(L.line[i].x, L.line[i].z) > 2.2) return true;
    for (let k = -M; k <= M; k++) if (wet[Math.max(0, Math.min(n - 1, i + k))]) return true;
    return false;
  });
  return { r, L, y, deck, wet, n };
}
// 상판 위를 지나는 구간들 [{ i0, i1, bridge }] — bridge = 강을 건너거나 다리로 정한 구간(교각 간격 40m), 아니면 고가(26m)
export function railDeckRuns(plan) {
  const { r, deck, wet, n } = plan, out = [];
  for (let i = 0; i < n - 1; i++) {
    if (!(deck[i] && deck[i + 1])) continue;
    let j = i + 1;
    while (j < n - 1 && deck[j + 1]) j++;
    let w = !!r.bridge;
    for (let k = i; k <= j; k++) if (wet[k]) w = true;
    out.push({ i0: i, i1: j, bridge: w });
    i = j;
  }
  return out;
}
// 상판 구간에서 d(raw m)만큼 간 자리 — 옆으로 o(-1 왼쪽 끝 ~ 1 오른쪽 끝), 상판에서 h 위
export function railRunPoint(plan, run, d, o, h, out = 1.6) {
  const { L, y } = plan, s0 = L.line[run.i0].s, s = Math.max(s0, Math.min(L.line[run.i1].s, s0 + d));
  let i = run.i0;
  while (i < run.i1 - 1 && L.line[i + 1].s < s) i++;
  const a = L.line[i], b = L.line[i + 1], t = (s - a.s) / Math.max(1e-6, b.s - a.s), side = (k) => {
    const c = L.secs[k], m = (c.l + c.r) / 2;
    return railSide(L.line[k], m + ((c.r - c.l) / 2 + out) * o);
  }, p = side(i), q = side(i + 1);
  return [p[0] + (q[0] - p[0]) * t, y[i] + (y[i + 1] - y[i]) * t + h, p[1] + (q[1] - p[1]) * t];
}
export function railRunSize(plan, run) {
  const c = plan.L.secs[(run.i0 + run.i1) >> 1];
  return { total: plan.L.line[run.i1].s - plan.L.line[run.i0].s, half: (c.r - c.l) / 2 };
}
const DECK_D = 1.7; // 상판 두께
// 땅 위 구간의 땅을 선로 높이로 다듬는 구역(TERRAIN_SHAPES와 같은 모양). 곧고 고른 곳은 길게, 굽은 곳은 짧게 자른다
export function railTerrainShapes(plan) {
  const { L, y, deck, n } = plan, out = [], pad = FENCE_OUT + 0.9;
  const ok = (i, j) => {
    for (let k = i + 1; k < j; k++) {
      const t = (k - i) / (j - i), a = L.line[i], b = L.line[j], p = L.line[k];
      const ex = a.x + (b.x - a.x) * t - p.x, ez = a.z + (b.z - a.z) * t - p.z;
      if (Math.abs(-ex * p.uz + ez * p.ux) > 0.25 || Math.abs(y[i] + (y[j] - y[i]) * t - y[k]) > 0.06) return false;
      if (Math.abs(L.secs[i].l + (L.secs[j].l - L.secs[i].l) * t - L.secs[k].l) > 0.3 || Math.abs(L.secs[i].r + (L.secs[j].r - L.secs[i].r) * t - L.secs[k].r) > 0.3) return false;
    }
    return true;
  };
  let i = 0;
  while (i < n - 1) {
    if (deck[i] && deck[i + 1]) { i++; continue; }
    let j = i + 1;
    while (j < n - 1 && !(deck[j] && deck[j + 1]) && j - i < 16 && ok(i, j + 1)) j++;
    const q = (k, side) => [...railSide(L.line[k], side < 0 ? L.secs[k].l - pad : L.secs[k].r + pad), y[k]];
    const endA = i === 0 || deck[i], endB = j === n - 1 || deck[j];
    out.push({ name: "선로 터", pts: [q(i, -1), q(j, -1), q(j, 1), q(i, 1)], walls: true, edgeWalls: `1${endB ? 1 : 0}1${endA ? 1 : 0}`, meta: { rail: true } });
    i = j;
  }
  return out;
}
// 울타리 토막(FENCES와 같은 모양). crossing[i] = 그 표본이 도로 건널목인가 → 건널목·간이역 승강장 자리는 비운다
export function railFences(plan, crossing, worldScale, skipZones = []) {
  const { r, L, y, deck, n } = plan, type = railVal(r, "fence"), side = railVal(r, "fenceSide"), out = [];
  if (!type || type === "none") return out;
  const skip = (k) => crossing[k] || (skipZones.length > 0 && skipZones.some((z) => Math.hypot(L.line[k].x - z.x, L.line[k].z - z.z) <= z.r));
  [[-1, "left"], [1, "right"]].forEach(([sg, nm]) => {
    if (side !== "both" && side !== nm) return;
    const q = (k) => railSide(L.line[k], sg < 0 ? L.secs[k].l - FENCE_OUT : L.secs[k].r + FENCE_OUT);
    let i = 0;
    while (i < n - 1) {
      if (skip(i) || skip(i + 1)) { i++; continue; }
      let j = i + 1;
      while (j < n - 1 && j - i < 8 && !skip(j + 1)) {
        const a = q(i), b = q(j + 1), m = q((i + j + 1) >> 1), l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
        if (Math.abs((m[0] - a[0]) * (b[1] - a[1]) - (m[1] - a[1]) * (b[0] - a[0])) / l > 0.2) break;
        j++;
      }
      const f = { a: q(i), b: q(j), type, rail: true };
      if (deck[i] || deck[j]) { const y0 = y[i], y1 = y[j], a = f.a, l2 = (f.b[0] - a[0]) ** 2 + (f.b[1] - a[1]) ** 2 || 1; f.yAt = (x, z) => (y0 + (y1 - y0) * Math.max(0, Math.min(1, ((x - a[0]) * (f.b[0] - a[0]) + (z - a[1]) * (f.b[1] - a[1])) / l2))) * worldScale; }
      out.push(f);
      i = j;
    }
  });
  return out;
}

let texCache = null;
function railTextures(THREE) {
  if (texCache) return texCache;
  let seed = 11;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const mk = (w, h, f) => { const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d")); const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
  const stones = (g, w, h, k) => { g.fillStyle = "#8b8378"; g.fillRect(0, 0, w, h); for (let i = 0; i < k; i++) { const v = 96 + rnd() * 110; g.fillStyle = `rgb(${v | 0},${(v * 0.96) | 0},${(v * 0.9) | 0})`; const s = 2 + rnd() * 4; g.fillRect(rnd() * w, rnd() * h, s, s * (0.6 + rnd() * 0.6)); } };
  const ballast = mk(256, 256, (g) => stones(g, 256, 256, 5200));
  // 가로 = 침목 길이 방향(3.9m), 세로 = 침목 4개(3.6m)
  const sleeper = mk(256, 256, (g) => {
    stones(g, 256, 256, 5200);
    for (let i = 0; i < 4; i++) {
      const y = i * 64 + 16;
      g.fillStyle = "rgba(30,26,22,0.45)"; g.fillRect(14, y - 2, 228, 36);
      g.fillStyle = "#a9a59c"; g.fillRect(16, y, 224, 30);
      g.fillStyle = "rgba(255,255,255,0.16)"; g.fillRect(16, y, 224, 4);
      g.fillStyle = "#5d5047"; [59, 197].forEach((x) => g.fillRect(x - 9, y + 6, 18, 18));
    }
  });
  const board = mk(128, 128, (g) => { g.fillStyle = "#4d4c4b"; g.fillRect(0, 0, 128, 128); for (let i = 0; i < 1500; i++) { g.fillStyle = rnd() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.12)"; g.fillRect(rnd() * 128, rnd() * 128, 2, 2); } g.fillStyle = "rgba(0,0,0,0.5)"; for (let i = 0; i < 4; i++) g.fillRect(0, i * 32, 128, 2); });
  texCache = { ballast, sleeper, board };
  return texCache;
}
let matCache = null;
function railMaterials(THREE) {
  if (matCache) return matCache;
  const T = railTextures(THREE), M = (o) => new THREE.MeshStandardMaterial({ roughness: 0.9, ...o });
  matCache = {
    ballast: M({ map: T.ballast }), sleeper: M({ map: T.sleeper }), board: M({ map: T.board }),
    railSide: M({ color: 0x6e4a38 }), railTop: M({ color: 0xc9ccd0, roughness: 0.35, metalness: 0.6 }),
    deck: M({ color: 0xb4b1a8 }), pole: M({ color: 0x7c868d, roughness: 0.55, metalness: 0.4 }),
  };
  return matCache;
}

// 3D 모양 만들기. addMesh(mesh)로 장면에 넣는다(움직이지 않는 물체로 다뤄진다)
export function buildRailway(plan, crossing, { THREE, worldScale: W, addMesh, groundRaw, onRoad = () => false }) {
  const { r, L, y, deck, n } = plan, mats = railMaterials(THREE), CH = 60; // 표본 60개(약 240m)마다 메시를 나눈다
  const nT = railVal(r, "tracks"), wires = [], runs = railDeckRuns(plan);
  // 트러스교 안에서는 전차선이 트러스에 매달리므로 전철주를 세우지 않는다
  const inTruss = (i) => r.bridgeStyle === "truss" && runs.some((q) => q.bridge && i >= q.i0 && i <= q.i1);
  for (let c0 = 0; c0 < n - 1; c0 += CH) {
    const c1 = Math.min(n - 1, c0 + CH), st = {};
    const store = (k) => (st[k] ||= { p: [], n: [], u: [], i: [] });
    // 네 점(a b c d, 바깥에서 보아 반시계)과 무늬 좌표
    const quad = (k, a, b, c, d, uv) => {
      const s = store(k), o = s.p.length / 3, e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [d[0] - a[0], d[1] - a[1], d[2] - a[2]];
      let nx = e1[1] * e2[2] - e1[2] * e2[1], ny = e1[2] * e2[0] - e1[0] * e2[2], nz = e1[0] * e2[1] - e1[1] * e2[0]; const l = Math.hypot(nx, ny, nz) || 1;
      [a, b, c, d].forEach((q, i) => { s.p.push(q[0] * W, q[1] * W, q[2] * W); s.n.push(nx / l, ny / l, nz / l); s.u.push(...(uv ? uv[i] : [0, 0])); });
      s.i.push(o, o + 1, o + 2, o, o + 2, o + 3);
    };
    // 두 표본 사이, 옆 거리 d0~d1을 높이 h0~h1로 잇는 위쪽 면
    const at = (i, d, h) => { const q = railSide(L.line[i], d); return [q[0], y[i] + h, q[1]]; };
    const strip = (k, i, d0a, d1a, d0b, d1b, h0, h1, uv) => quad(k, at(i, d0a, h0), at(i, d1a, h1), at(i + 1, d1b, h1), at(i + 1, d0b, h0), uv);
    const box = (k, A, B, w, h) => { // A→B로 뻗는 네모 막대(raw)
      const d = [B[0] - A[0], B[1] - A[1], B[2] - A[2]], l = Math.hypot(...d) || 1, u = d.map((v) => v / l);
      let sx = -u[2], sz = u[0]; const sl = Math.hypot(sx, sz); if (sl < 1e-3) { sx = 1; sz = 0; } else { sx /= sl; sz /= sl; }
      const v = [u[1] * sz, u[2] * sx - u[0] * sz, -u[1] * sx], q = (P, a, b) => [P[0] + sx * w * a + v[0] * h * b, P[1] + v[1] * h * b, P[2] + sz * w * a + v[2] * h * b];
      const c = [[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]];
      for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; quad(k, q(A, ...c[i]), q(A, ...c[j]), q(B, ...c[j]), q(B, ...c[i])); }
    };
    // 교각·고가 기둥(이 토막 안에 드는 것만)
    runs.forEach((run) => {
      const { total, half } = railRunSize(plan, run), m = Math.max(1, Math.round(total / (run.bridge ? 40 : 26)));
      for (let k = 0; k < m; k++) {
        const d = ((k + 0.5) / m) * total, s = L.line[run.i0].s + d;
        if (s < L.line[c0].s || s >= L.line[c1].s) continue;
        const kc = half > 11 ? 3 : half > 6 ? 2 : 1, w = run.bridge ? 2.8 : 2;
        let any = false;
        for (let c = 0; c < kc; c++) {
          const o = kc === 1 ? 0 : (c / (kc - 1) - 0.5) * 1.3, q = railRunPoint(plan, run, d, o, -DECK_D, 0), g = groundRaw(q[0], q[2]);
          if (q[1] - g < 1.5 || onRoad(q[0], q[2])) continue;
          any = true;
          box("deck", [q[0], g - 1, q[2]], [q[0], q[1], q[2]], w, w);
        }
        if (any) box("deck", railRunPoint(plan, run, d, -0.85, -DECK_D - 0.8, 0), railRunPoint(plan, run, d, 0.85, -DECK_D - 0.8, 0), w + 0.5, 1.6);
      }
    });
    for (let i = c0; i < c1; i++) {
      const a = L.secs[i], b = L.secs[i + 1], cr = crossing[i] && crossing[i + 1], v0 = L.line[i].s, v1 = L.line[i + 1].s;
      if (cr) {
        // 건널목: 레일 사이와 양옆을 고무판으로 덮는다(도로 면과 거의 같은 높이)
        const h = RAIL_TOP - 0.05;
        strip("board", i, a.l, a.r, b.l, b.r, h, h, [[a.l / 3, v0 / 3], [a.r / 3, v0 / 3], [b.r / 3, v1 / 3], [b.l / 3, v1 / 3]]);
      } else {
        if (a.live) {
          // 모이는 구간: 자갈을 통째로 깔고 침목은 그 위에 얇게 겹쳐 놓는다
          strip("ballast", i, a.l, a.r, b.l, b.r, BED_Y - 0.03, BED_Y - 0.03, [[a.l / 5, v0 / 5], [a.r / 5, v0 / 5], [b.r / 5, v1 / 5], [b.l / 5, v1 / 5]]);
          for (let t = 0; t < nT; t++) {
            if (!a.live[t] && !b.live[t]) continue;
            const h = BED_Y + 0.012 * (3 - Math.abs(t - (nT - 1) / 2)) + (t % 2 ? 0.004 : 0);
            strip("sleeper", i, a.off[t] - SLEEPER_HALF, a.off[t] + SLEEPER_HALF, b.off[t] - SLEEPER_HALF, b.off[t] + SLEEPER_HALF, h, h, [[0, v0 / 3.6], [1, v0 / 3.6], [1, v1 / 3.6], [0, v1 / 3.6]]);
          }
        } else {
        const ea = [a.l], eb = [b.l];
        for (let t = 0; t < nT; t++) { ea.push(a.off[t] - SLEEPER_HALF, a.off[t] + SLEEPER_HALF); eb.push(b.off[t] - SLEEPER_HALF, b.off[t] + SLEEPER_HALF); }
        ea.push(a.r); eb.push(b.r);
        for (let k = 0; k < ea.length - 1; k++) {
          if (ea[k + 1] - ea[k] < 0.02 && eb[k + 1] - eb[k] < 0.02) continue;
          if (k % 2) strip("sleeper", i, ea[k], ea[k + 1], eb[k], eb[k + 1], BED_Y, BED_Y, [[0, v0 / 3.6], [1, v0 / 3.6], [1, v1 / 3.6], [0, v1 / 3.6]]);
          else strip("ballast", i, ea[k], ea[k + 1], eb[k], eb[k + 1], BED_Y, BED_Y, [[ea[k] / 5, v0 / 5], [ea[k + 1] / 5, v0 / 5], [eb[k + 1] / 5, v1 / 5], [eb[k] / 5, v1 / 5]]);
        }
        }
        strip("ballast", i, a.l - 0.6, a.l, b.l - 0.6, b.l, -0.05, BED_Y, [[0, v0 / 5], [0.15, v0 / 5], [0.15, v1 / 5], [0, v1 / 5]]);
        strip("ballast", i, a.r, a.r + 0.6, b.r, b.r + 0.6, BED_Y, -0.05, [[0, v0 / 5], [0.15, v0 / 5], [0.15, v1 / 5], [0, v1 / 5]]);
      }
      for (let t = 0; t < nT; t++) for (const g of [-RAIL_GAUGE / 2, RAIL_GAUGE / 2]) {
        if (a.live && !a.live[t] && !b.live[t]) continue;
        const p = a.off[t] + g, q = b.off[t] + g, w = 0.07, h0 = BED_Y, h1 = RAIL_TOP;
        strip("railTop", i, p - w, p + w, q - w, q + w, h1, h1);
        if (!cr) {
          quad("railSide", at(i, p - w, h0), at(i, p - w, h1), at(i + 1, q - w, h1), at(i + 1, q - w, h0));
          quad("railSide", at(i, p + w, h1), at(i, p + w, h0), at(i + 1, q + w, h0), at(i + 1, q + w, h1));
        }
      }
      if (deck[i] && deck[i + 1]) {
        const l0 = a.l - 1.6, r0 = a.r + 1.6, l1 = b.l - 1.6, r1 = b.r + 1.6, D = DECK_D;
        strip("deck", i, l0, a.l - 0.6, l1, b.l - 0.6, 0, 0); strip("deck", i, a.r + 0.6, r0, b.r + 0.6, r1, 0, 0);
        quad("deck", at(i, l0, -D), at(i, l0, 0), at(i + 1, l1, 0), at(i + 1, l1, -D)); quad("deck", at(i, r0, 0), at(i, r0, -D), at(i + 1, r1, -D), at(i + 1, r1, 0));
        quad("deck", at(i, r0, -D), at(i, l0, -D), at(i + 1, l1, -D), at(i + 1, r1, -D));
      }
    }
    // 자갈 바닥이 끝나는 단면
    [[0, -1], [n - 1, 1]].forEach(([i, dir]) => {
      if (i < c0 || i > c1 || (i === c1 && c1 !== n - 1)) return;
      const a = L.secs[i], q = [at(i, a.l - 0.6, -0.4), at(i, a.r + 0.6, -0.4), at(i, a.r, BED_Y), at(i, a.l, BED_Y)];
      quad("ballast", ...(dir < 0 ? q : [q[1], q[0], q[3], q[2]]), dir < 0 ? [[0, 0], [8, 0], [8, 0.15], [0, 0.15]] : [[8, 0], [0, 0], [0, 0.15], [8, 0.15]]);
    });
    // 전철주와 빔, 전차선
    if (railVal(r, "wire") !== false) {
      const every = 13; // 표본 13개 ≈ 52m
      for (let i = c0; i < c1; i++) {
        if (i % every !== 6 || crossing[i] || inTruss(i)) continue;
        if (L.line[i].s < (L.anchorA?.noPole || 0) || L.total - L.line[i].s < (L.anchorB?.noPole || 0)) continue;
        const a = L.secs[i], l = a.l + 0.7, rr = a.r - 0.7, H = 10.6, B = 9.4;
        if (a.off[0] - l < 1.9 || rr - a.off[nT - 1] < 1.9) { /* 폭이 좁으면 바깥 */ }
        const pl = Math.min(l, a.off[0] - 2.6), pr = Math.max(rr, a.off[nT - 1] + 2.6);
        for (const d of [pl, pr]) box("pole", at(i, d, 0), at(i, d, H), 0.42, 0.42);
        box("pole", at(i, pl, B), at(i, pr, B), 0.16, 0.16); box("pole", at(i, pl, B + 0.95), at(i, pr, B + 0.95), 0.16, 0.16);
        const m = Math.max(2, Math.round((pr - pl) / 1.8));
        for (let k = 0; k < m; k++) box("pole", at(i, pl + ((pr - pl) * k) / m, k % 2 ? B + 0.95 : B), at(i, pl + ((pr - pl) * (k + 1)) / m, k % 2 ? B : B + 0.95), 0.1, 0.1);
        a.off.forEach((d, t) => (a.live && !a.live[t]) || box("pole", at(i, d, B), at(i, d, 7.4), 0.09, 0.09));
      }
      for (let i = c0; i < c1; i++) for (let t = 0; t < nT; t++) {
        if (L.secs[i].live && !L.secs[i].live[t]) continue;
        const p = L.secs[i].off[t], q = L.secs[i + 1].off[t], sag = (k) => 7.9 + 1.2 * Math.pow(Math.abs((((k - 6) / every) % 1 + 1) % 1 - 0.5) * 2, 2);
        wires.push(...at(i, p, 7.4), ...at(i + 1, q, 7.4), ...at(i, p, sag(i)), ...at(i + 1, q, sag(i + 1)));
        if (i % 3 === 0) wires.push(...at(i, p, 7.4), ...at(i, p, sag(i)));
      }
    }
    Object.entries(st).forEach(([k, s]) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.Float32BufferAttribute(s.p, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(s.n, 3)); g.setAttribute("uv", new THREE.Float32BufferAttribute(s.u, 2)); g.setIndex(s.i);
      const m = new THREE.Mesh(g, mats[k]);
      m.name = `선로_${k}`; m.receiveShadow = true; m.castShadow = k === "deck";
      if (k === "railTop" || k === "railSide") m.userData.noCollide = true; // 레일에 발이 걸리지 않게
      addMesh(m);
    });
  }
  if (wires.length) {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(wires.map((v) => v * W), 3));
    const m = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x2b2f33, transparent: true, opacity: 0.75 }));
    m.name = "선로_전차선"; m.userData.noCollide = true;
    addMesh(m);
  }
}

// ── 🪨 간이역 승강장(플랫폼 돌멩이 1동) 생성: 한남역·서빙고역·이촌역·남영역 등 ──
// 선로 곡선·경사를 그대로 따라가는 복선 상대식 돌/콘크리트 승강장 + 노란 안전선 + 진입 경사로 + 역명판.
// 같은 이름의 실제 역 GLB(PLACES)가 이미 있으면 자동으로 생략한다.
export function filterActiveSimpleStations(simpleStations, places) {
  const glbNames = new Set(
    (places || [])
      .filter((p) => p.model && /place_/.test(p.model) && !/왕십리역3|상왕십리역2|신금호역5/.test(p.model))
      .flatMap((p) => [p.name, p.station, p.station ? `${p.station}역` : ""].filter(Boolean))
  );
  return (simpleStations || []).filter((st) => !glbNames.has(st.name) && !glbNames.has(st.station));
}

export function buildSimpleStationPlatforms(railPlans, simpleStations, places, { THREE, worldScale: W, addMesh, groundRaw }) {
  const active = filterActiveSimpleStations(simpleStations, places);
  const walkPlatforms = [];
  if (!active.length || !railPlans?.length) return walkPlatforms;

  const stoneTopMat = new THREE.MeshStandardMaterial({ color: 0xc2bfb7, roughness: 0.9, metalness: 0.04 });
  const stoneSideMat = new THREE.MeshStandardMaterial({ color: 0x7b7871, roughness: 0.94, metalness: 0.03 });
  const yellowMat = new THREE.MeshStandardMaterial({ color: 0xe6b800, roughness: 0.78, metalness: 0.05 });
  const poleMat = new THREE.MeshStandardMaterial({ color: 0x3b424c, roughness: 0.55, metalness: 0.45 });

  function makeSignTexture(st) {
    if (typeof document === "undefined") return null;
    const c = document.createElement("canvas");
    c.width = 512; c.height = 192;
    const g = c.getContext("2d");
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, 512, 192);
    g.fillStyle = st.color || "#77C4A3"; g.fillRect(0, 0, 512, 34);
    g.fillRect(0, 166, 512, 26);
    g.strokeStyle = "#2b3445"; g.lineWidth = 8; g.strokeRect(4, 4, 504, 184);
    g.fillStyle = "#18202c";
    g.font = "bold 76px 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif";
    g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText(st.name, 256, 102);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 4;
    return tex;
  }

  // 삼각형 조각을 누적하는 간단 빌더
  const makeBag = () => ({ p: [], n: [], u: [], i: [] });
  const addQuad = (b, v0, v1, v2, v3, nx, ny, nz) => {
    const base = b.p.length / 3;
    for (const v of [v0, v1, v2, v3]) { b.p.push(v[0] * W, v[1] * W, v[2] * W); b.n.push(nx, ny, nz); }
    b.u.push(0, 0, 1, 0, 1, 1, 0, 1);
    b.i.push(base, base + 1, base + 2, base, base + 2, base + 3);
  };
  const flushBag = (b, mat, name) => {
    if (!b.i.length) return;
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(b.p, 3));
    geo.setAttribute("normal", new THREE.Float32BufferAttribute(b.n, 3));
    geo.setAttribute("uv", new THREE.Float32BufferAttribute(b.u, 2));
    geo.setIndex(b.i);
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.name = name;
    mesh.receiveShadow = true;
    mesh.castShadow = true;
    addMesh(mesh);
  };

  const PLAT_H = RAIL_TOP + 1.55; // 레일 바닥 기준 승강장 윗면 높이(열차 출입문 바닥과 일치)
  const PLAT_BOT = -2.8;          // 지형 경사에 뜨지 않게 아래로 넉넉히 묻는다
  const TRACK_CLEAR = 2.48;       // 가장 바깥 선로 중심 → 승강장 안쪽 끝(열차 반폭 2.34m + 14cm 여유)
  const YELLOW_W = 0.34;

  const topBag = makeBag(), sideBag = makeBag(), yelBag = makeBag();

  for (const st of active) {
    // 가장 가까운 railPlan 및 표본 위치 찾기
    let bestPlan = null, bestIdx = -1, bestD = Infinity;
    for (const rp of railPlans) {
      const L = rp.plan?.L;
      if (!L) continue;
      for (let k = 0; k < L.line.length; k++) {
        const d = Math.hypot(L.line[k].x - st.x, L.line[k].z - st.z);
        if (d < bestD) { bestD = d; bestPlan = rp.plan; bestIdx = k; }
      }
    }
    if (!bestPlan || bestD > 55) continue;

    const { L, y, n } = bestPlan;
    const halfLen = (st.len || 185) / 2;
    const platW = st.width || 4.8;
    const sCenter = L.line[bestIdx].s;
    let i0 = bestIdx, i1 = bestIdx;
    while (i0 > 0 && sCenter - L.line[i0].s < halfLen) i0--;
    while (i1 < n - 1 && L.line[i1].s - sCenter < halfLen) i1++;
    if (i1 - i0 < 2) continue;

    // 양쪽 바깥 상대식 승강장 (sg = -1 왼쪽, +1 오른쪽)
    for (const sg of [-1, 1]) {
      const segWalk = [];
      const edgeOff = (k) => {
        const sec = L.secs[k];
        // 살아 있는 선로 중 가장 바깥쪽 선로 중심
        let outTrack = sg < 0 ? Infinity : -Infinity;
        for (let t = 0; t < sec.off.length; t++) {
          if (sec.live && !sec.live[t]) continue;
          if (sg < 0) outTrack = Math.min(outTrack, sec.off[t]);
          else outTrack = Math.max(outTrack, sec.off[t]);
        }
        const inner = outTrack + sg * TRACK_CLEAR;
        const outer = inner + sg * platW;
        return [inner, outer];
      };

      for (let k = i0; k < i1; k++) {
        const pA = L.line[k], pB = L.line[k + 1];
        const [inA, outA] = edgeOff(k);
        const [inB, outB] = edgeOff(k + 1);
        const yA = y[k] + PLAT_H, yB = y[k + 1] + PLAT_H;
        const bA = y[k] + PLAT_BOT, bB = y[k + 1] + PLAT_BOT;

        const aIn = railSide(pA, inA), aOut = railSide(pA, outA);
        const bIn = railSide(pB, inB), bOut = railSide(pB, outB);
        // 윗면(돌/콘크리트 바닥) — 반시계(+Y 법선)
        const v0 = [aIn[0], yA, aIn[1]], v1 = [aOut[0], yA, aOut[1]], v2 = [bOut[0], yB, bOut[1]], v3 = [bIn[0], yB, bIn[1]];
        if (sg > 0) addQuad(topBag, v0, v3, v2, v1, 0, 1, 0);
        else addQuad(topBag, v0, v1, v2, v3, 0, 1, 0);

        // 노란 안전선(선로 쪽 끝 0.34m 띠)
        const yInA = railSide(pA, inA + sg * 0.14), yOutA = railSide(pA, inA + sg * (0.14 + YELLOW_W));
        const yInB = railSide(pB, inB + sg * 0.14), yOutB = railSide(pB, inB + sg * (0.14 + YELLOW_W));
        const q0 = [yInA[0], yA + 0.025, yInA[1]], q1 = [yOutA[0], yA + 0.025, yOutA[1]], q2 = [yOutB[0], yB + 0.025, yOutB[1]], q3 = [yInB[0], yB + 0.025, yInB[1]];
        if (sg > 0) addQuad(yelBag, q0, q3, q2, q1, 0, 1, 0);
        else addQuad(yelBag, q0, q1, q2, q3, 0, 1, 0);

        // 안쪽(선로 쪽) 옆면 & 바깥쪽 옆면
        const aInB = [aIn[0], bA, aIn[1]], bInB = [bIn[0], bB, bIn[1]];
        const aOutB = [aOut[0], bA, aOut[1]], bOutB = [bOut[0], bB, bOut[1]];
        if (sg > 0) {
          addQuad(sideBag, v0, aInB, bInB, v3, 0, 0, 0);
          addQuad(sideBag, v2, bOutB, aOutB, v1, 0, 0, 0);
        } else {
          addQuad(sideBag, v3, bInB, aInB, v0, 0, 0, 0);
          addQuad(sideBag, v1, aOutB, bOutB, v2, 0, 0, 0);
        }
        // 앞·뒤 마구리 벽
        if (k === i0) {
          if (sg > 0) addQuad(sideBag, v1, aOutB, aInB, v0, 0, 0, 0);
          else addQuad(sideBag, v0, aInB, aOutB, v1, 0, 0, 0);
        }
        if (k === i1 - 1) {
          if (sg > 0) addQuad(sideBag, v3, bInB, bOutB, v2, 0, 0, 0);
          else addQuad(sideBag, v2, bOutB, bInB, v3, 0, 0, 0);
        }

        // 빠른 도보 바닥 판정용 구간(사각형 중심/축/반폭/높이)
        const mx = (aIn[0] + aOut[0] + bIn[0] + bOut[0]) * 0.25;
        const mz = (aIn[1] + aOut[1] + bIn[1] + bOut[1]) * 0.25;
        const dx = pB.x - pA.x, dz = pB.z - pA.z, segL = Math.hypot(dx, dz) || 1;
        segWalk.push({
          mx, mz,
          ux: dx / segL, uz: dz / segL,
          halfL: segL * 0.52,
          halfW: platW * 0.52,
          topY: (yA + yB) * 0.5,
        });
      }

      // 승강장 가운데 바깥쪽에 땅에서 올라올 수 있는 완만한 진입 경사로(폭 3.6m, 길이 13m)
      const pM = L.line[bestIdx];
      const [, outM] = edgeOff(bestIdx);
      const topYM = y[bestIdx] + PLAT_H;
      // 바깥쪽 법선 = sg * (-pM.uz, pM.ux)
      const ox = -pM.uz * sg, oz = pM.ux * sg;
      const rampLen = 13, rampHalfW = 1.8;
      const rStart = railSide(pM, outM);
      const rEnd = [rStart[0] + ox * rampLen, rStart[1] + oz * rampLen];
      const groundEndY = groundRaw ? Math.min(topYM - 0.4, groundRaw(rEnd[0], rEnd[1]) - 0.1) : (y[bestIdx] - 0.1);
      const p0 = [rStart[0] - pM.ux * rampHalfW, topYM, rStart[1] - pM.uz * rampHalfW];
      const p1 = [rStart[0] + pM.ux * rampHalfW, topYM, rStart[1] + pM.uz * rampHalfW];
      const p2 = [rEnd[0] + pM.ux * rampHalfW, groundEndY, rEnd[1] + pM.uz * rampHalfW];
      const p3 = [rEnd[0] - pM.ux * rampHalfW, groundEndY, rEnd[1] - pM.uz * rampHalfW];
      if (sg > 0) addQuad(topBag, p0, p1, p2, p3, 0, 1, 0);
      else addQuad(topBag, p1, p0, p3, p2, 0, 1, 0);
      // 경사로 옆면
      const p0b = [p0[0], groundEndY - 1.5, p0[2]], p1b = [p1[0], groundEndY - 1.5, p1[2]];
      const p2b = [p2[0], groundEndY - 1.5, p2[2]], p3b = [p3[0], groundEndY - 1.5, p3[2]];
      addQuad(sideBag, p0, p3, p3b, p0b, 0, 0, 0);
      addQuad(sideBag, p2, p1, p1b, p2b, 0, 0, 0);

      // 간단한 역명판(기둥 2개 + 양면 표지판) — 열차 창밖에서도 역 이름이 바로 보인다
      const signPos = railSide(pM, outM - sg * (platW * 0.48));
      const signTex = makeSignTexture(st);
      if (signTex) {
        const signGroup = new THREE.Group();
        signGroup.name = `간이역_표지_${st.name}_${sg > 0 ? "R" : "L"}`;
        signGroup.position.set(signPos[0] * W, topYM * W, signPos[1] * W);
        signGroup.rotation.y = Math.atan2(pM.ux, pM.uz);
        const board = new THREE.Mesh(
          new THREE.BoxGeometry(0.14 * W, 1.05 * W, 2.9 * W),
          [
            new THREE.MeshBasicMaterial({ map: signTex }),
            new THREE.MeshBasicMaterial({ map: signTex }),
            poleMat, poleMat, poleMat, poleMat,
          ]
        );
        board.position.y = 2.65 * W;
        board.userData.noCollide = true;
        const legGeo = new THREE.CylinderGeometry(0.06 * W, 0.06 * W, 2.65 * W, 6);
        for (const lz of [-0.95, 0.95]) {
          const leg = new THREE.Mesh(legGeo, poleMat);
          leg.position.set(0, 1.32 * W, lz * W);
          leg.userData.noCollide = true;
          signGroup.add(leg);
        }
        signGroup.add(board);
        addMesh(signGroup);
      }

      walkPlatforms.push({
        name: st.name,
        cx: pM.x, cz: pM.z,
        radius: halfLen + platW + rampLen + 10,
        segs: segWalk,
        ramp: { sx: rStart[0], sz: rStart[1], ox, oz, ux: pM.ux, uz: pM.uz, len: rampLen, halfW: rampHalfW + 0.35, y0: topYM, y1: groundEndY },
      });
    }
  }

  flushBag(topBag, stoneTopMat, "간이역_승강장바닥");
  flushBag(sideBag, stoneSideMat, "간이역_승강장옆면");
  flushBag(yelBag, yellowMat, "간이역_안전선");

  return walkPlatforms;
}

