// ── 교차로 노면표시 계산(게임 neighborhood3d.js와 map_editor.html이 같이 쓴다) ──
// 실제 도로처럼:
//   · 교차로(도로 3개 이상이 모이는 곳, 또는 도로 끝이 다른 도로 중간에 닿는 T자 길) 안쪽에는
//     중앙선·차선을 긋지 않는다.
//   · 교차로로 "들어오는" 방향 차로(우측통행이라 진행 방향의 오른쪽 절반)에 흰 정지선을 긋는다.
//   · 13m 이상 도로는 정지선과 교차로 사이에 횡단보도(얼룩무늬)를 둔다.
//   · 8m 미만 골목길·보행용 도로가 붙는 건 교차로로 치지 않는다(큰길 차선이 골목 입구마다 끊기면 이상해서).
// 모든 값은 raw 단위(= map_data.js 좌표, 대략 m). 입력은 ROAD_SEGMENTS와 같은 {a, b, width, curve?} 배열.
//
// 반환값:
//   gaps[i]    : i번째 도로에서 노면표시(중앙선·차선)를 긋지 않을 구간들 — a 끝에서 잰 거리 [s0, s1]
//   junctionGaps[i]: 위에서 길 중간 횡단보도 자리만 뺀 것(교차로 자리만) — 보도·차가 꺾는 지점은 이걸 쓴다
//   whiteQuads : 정지선·횡단보도 줄무늬 사각형들 — 네 꼭짓점 [[x,z]×4]
//   crossings  : 횡단보도마다 { seg, which, junction, x, z(횡단보도 가운데), hx, hz(교차로 쪽 방향), rx, rz(들어오는
//                차로 쪽 = 오른쪽), half(도로 반폭), depth, stopX, stopZ(정지선 가운데), stopFromEnd, signal }
//   junctionEnds: 교차로에 닿아 횡단보도를 둘 수 있는 도로 끝 { seg, which, auto(폭 규칙상 기본으로 생기는지),
//                zone(그 끝에서 이 거리 안쪽이 교차로·횡단보도·정지선 자리) }
//   solid[i]   : 정지선 앞 진로변경 금지 구간 { s0, s1, o(a→b 진행 기준 오른쪽으로 잰 자리) } — 그 자리 점선 대신 흰 실선(whiteQuads에 들어 있다)
//   edgeGaps[i]: 옆 골목이 붙어 길가장자리 선을 끊을 구간 { s0, s1, side(+1 = a→b 진행 기준 오른쪽) }
//   tapers[i]  : 폭·차로·보도가 다른 길과 이어지는 구간(아래 '이음매 전이'), miters[i] : 살짝 꺾인 이음매를 비스듬히 맞물리는 끝 { a?, b? }
//   mids       : 길 중간 횡단보도(두 번째 인자 midList, map_data.js의 CROSSWALKS)를 도로에 붙인 결과 —
//                midList와 같은 순서로 { ok, seg, s(a 끝에서 잰 위치), x, z(도로 중심선 위 자리), dx, dz, half }
//                (근처에 도로가 없으면 ok: false)
//
// 도로마다 끝별로 덮어쓸 수 있다(맵 에디터의 "횡단보도·신호등" 설정):
//   crosswalkA / crosswalkB : true면 폭과 상관없이 만들고, false면 안 만든다(없으면 13m 이상일 때 자동)
//   signalA / signalB       : false면 그 횡단보도에 신호등을 세우지 않는다(없으면 신호등 있음)
//   joinA / joinB           : false면 그 끝이 다른 길에 닿아 있어도 자동으로 교차로로 잇지 않는다(맵 에디터에서
//                             교차로를 지운 곳 — "🔗 교차로 추가"로 그 자리를 누르면 다시 이어지고 표시가 없어진다)
// 길 중간(교차로가 아닌 곳)의 횡단보도는 midList로 받는다 — { x, z, signal? } 배열(맵 에디터의 "🚦 신호등 추가").
//   도로 폭 전체를 가로지르는 얼룩무늬 + 양쪽 방향 정지선을 긋고, crossings에는 다가오는 방향마다 하나씩
//   { mid: true, dirSign(+1: a→b로 달리는 차, -1: b→a), sStop(그 차가 서는 정지선, a 끝에서 잰 거리),
//     pedSignals(보행 신호등은 두 기록 중 첫 번째에만) } 를 넣는다(교차로 끝 기록의 which/stopFromEnd 대신).

export const ROAD_CURVE_STEPS = 20;
const JOIN_THRESH = 14; // 같은 교차로로 보는 끝점 사이 거리(neighborhood3d.js의 교차로 메움판과 같은 값)
const MARKED_MIN_WIDTH = 8; // 이보다 좁으면(골목길) 차선이 없고, 교차로를 만드는 길로도 안 친다
const CROSSWALK_MIN_WIDTH = 13; // 이 폭부터 횡단보도
const CROSSWALK_DEPTH = 4; // 횡단보도 폭(도로 진행 방향으로) — 좁은 길. 큰길은 crosswalkDepth
// 큰길일수록 건너는 사람이 많아 횡단보도가 넓다(왕십리 오거리·광화문 스카이뷰에서 잰 값: 6차로 5m, 8차로 6m 안팎)
const crosswalkDepth = (w) => (w >= 30 ? 6 : w >= 20 ? 5 : CROSSWALK_DEPTH);
const CROSSWALK_STRIPE = 0.5; // 줄무늬 하나 너비
const CROSSWALK_GAP = 0.5; // 줄무늬 사이
const STOP_LINE_GAP = 1; // 횡단보도와 정지선 사이
const STOP_LINE_WIDTH = 0.45;
const CLEAR_MARGIN = 1; // 교차로 모서리에서 조금 더 물러나서 시작
export const BIG_ROAD_WIDTH = 20; // 이 폭 이상인 큰길끼리 만나면 모서리를 더 둥글게 돌리고(차가 크게 돈다) 횡단보도도 그만큼 물린다
const BIG_CLEAR_MARGIN = 3.5;
// 정지선 앞 진로변경 금지 구간(차선을 흰 실선으로): 큰길 30m, 나머지 18m
const solidApproachLen = (w) => (w >= BIG_ROAD_WIDTH ? 30 : 18);
const MIN_SIN = 0.26; // 이보다 각도 차가 작으면(약 15° 이내) 같은 방향으로 이어지는 길로 본다
const MID_SNAP_EXTRA = 3; // 길 중간 횡단보도: 도로 가장자리에서 이만큼 벗어난 점까지는 그 도로에 붙인다

// ════════════════════════════════════════════════════════════════════════════
// ── 도로 종류·차로 수(게임과 맵 에디터가 같이 쓴다) ──
// kind  : 없거나 "car" = 일반 자동차 도로 / "walk" = 보행용 도로(아파트 단지 안 길처럼 사람이 다니는 길 —
//         차선·차 없음, 보도와는 다른 포장) / "school" = 어린이 보호구역(붉은 포장 + "어린이 보호구역"·"30"
//         글씨, 차가 천천히 다님)
// lanes : 왕복 차로 수(1·2·4·6·8). 없으면 폭으로 정한다 — 실제 도시 도로의 차로 하나 폭(3.0~3.5m,
//         「도로의 구조·시설 기준에 관한 규칙」: 설계속도 60km/h 이하 3.0m, 70 3.25m, 80 이상 3.5m)과 길가
//         여유를 생각해서: 6m 미만 1(골목) · 6~12m 2(왕복 2차로, 8m 미만은 중앙선 없음) · 12~17m 4 ·
//         17~23m 6 · 23m 이상 8
// swStyle: 보도블록 무늬 — 없으면 "gray"(회색 블록), "red"(붉은 벽돌), "beige"(베이지 블록), "twotone"(회색·붉은 투톤)
// ════════════════════════════════════════════════════════════════════════════
// kind "expressway" = 고속화도로(강변북로·올림픽대로처럼) — 차로 하나 3.6m, 왕복이면 가운데 콘크리트 중앙분리대,
//         교차로 횡단보도·정지선 없음. 진입로·출입로(램프)는 폭 좁은 일방통행 도로로 그린다.
// oneway: 1 = a→b 방향으로만, -1 = b→a 방향으로만(일반 도로·고속화도로 모두). 일방통행이면 노란 중앙선 없이
//         모든 차로가 한 방향 — 차로 사이 흰 점선.
// elevA·elevB: 고가(다리처럼 떠 있는 도로) — 양 끝이 그 자리 땅보다 몇 m 높은지(raw m). 사이는 직선으로 잇고
//         땅에서 2m 넘게 뜬 곳엔 교각을 세운다. 진입로는 한쪽 끝 0, 다른 쪽 끝 고가 높이로 두면 경사로가 된다.
// ramp: true = 진출입로(램프). nodeA·nodeB: [x, z] — 그 끝이 차량 교통망에서 붙는 본선 위 점(본선 구간이 끝나는 자리).
//         램프는 본선 가장자리 바깥에서 갈라지고 합쳐지므로 실제 끝점은 노드에서 떨어져 있다. 우측 통행이라 차는
//         램프가 진행 방향 오른쪽에 있을 때만 빠지고 들어간다. (interchange.js가 유형별로 만들어 준다)
// bore: "남산1호터널" — 산을 뚫는 터널(이름). 입구에서 입구까지 그은 길 — 땅은 그대로 두고 그 밑으로 지나간다(road_tunnels.js).
//         boreStyle: "concrete"(기본) | "stone" | "relief" | "arch" = 입구 벽 모양
// swL·swR: 보도 폭을 쪽마다 따로(숫자 또는 [a 끝, b 끝]) — 지하차도 옆길처럼 한쪽에만 보도가 있는 길
// noWall: "L" | "R" | "LR" — 그쪽(a→b 진행 기준 왼쪽/오른쪽) 가장자리 방호벽을 뺀다(램프가 본선에 붙어 갈라지는 구간).
// busway: true — 중앙버스전용차로(왕복 6차로 이상). 가장 안쪽 차로는 버스만, 그 옆 차로는 중앙차로 정류장이 놓이는 자리(비워 둔다),
//         나머지 바깥 차로로 다른 차가 다닌다. 안쪽 두 차로 사이에 파란 실선을 긋는다.
export function hasBusway(seg) {
  return !!seg.busway && roadKind(seg) !== "walk" && !roadOneway(seg) && roadLaneCount(seg) >= 6;
}
export const SIDEWALK_STYLES = ["gray", "red", "beige", "twotone"];
export const EXPRESSWAY_LANE_W = 3.6;
// 자전거도로 종류 — 하천변 자전거도로를 자동으로 만들지 않고 맵 에디터에서 직접 그린다(kind "bike").
//   bike     : 자전거도로만 (아스팔트 + 양쪽 흰 실선 + 가운데 노란 점선 + 자전거 표시)
//   bikewalk : 자전거도로 + 산책로 (한쪽은 자전거, 한쪽은 산책로 포장)
//   walkway  : 산책로만 (자전거 표시 없이 산책로 포장)
export const BIKE_STYLES = ["bike", "bikewalk", "walkway"];
export function bikeStyle(seg) {
  return BIKE_STYLES.includes(seg?.bikeStyle) ? seg.bikeStyle : "bike";
}
export function roadKind(seg) {
  // palace = 궁궐 어도(御道) — 경복궁 가운데를 지나는 넓은 판석 보행길. 차는 안 다닌다.
  return seg.kind === "walk" || seg.kind === "school" || seg.kind === "expressway" || seg.kind === "bike" || seg.kind === "palace" ? seg.kind : "car";
}
export function roadOneway(seg) {
  const o = Number(seg.oneway);
  return o === 1 || o === -1 ? o : 0;
}
export function isElevatedRoad(seg) {
  return !!seg.bridge || !!seg.bore || !!seg.noPier || Number(seg.elevA) > 0 || Number(seg.elevB) > 0; // noPier: 땅이 꺼진 곳(지하 통로)을 양 끝 높이로 평평하게 건너는 상판
}
export function autoLaneCount(width) {
  if (width < 6) return 1;
  if (width < 12) return 2;
  if (width < 17) return 4;
  if (width < 23) return 6;
  return 8;
}
export function roadLaneCount(seg) {
  if (roadKind(seg) === "walk") return 0;
  const n = Math.round(Number(seg.lanes));
  if (Number.isFinite(n) && n >= 1) return n;
  if (roadKind(seg) === "expressway") {
    const k = Math.max(1, Math.round(seg.width / EXPRESSWAY_LANE_W));
    return roadOneway(seg) ? k : Math.max(2, k - (k % 2)); // 왕복이면 짝수
  }
  return autoLaneCount(seg.width);
}
// 노면 모양 — surface: "asphalt"|"alley"|"walk"|"school", center: null|"dashed"(노란 점선)|"double"(노란 겹실선),
// perDir: 방향별 차로 수(그 사이에 흰 점선), laneW: 차로 하나 폭(raw), rank: 겹칠 때 위에 그릴 순서(클수록 위)
// 어린이 보호구역이라도 paving: "block"이면 붉은 포장 대신 회색 벽돌 블록(금북초 앞 행당로1길)
const schoolSurface = (seg) => (seg.paving === "block" ? "block" : "school");
export function roadLook(seg) {
  const kind = roadKind(seg);
  const w = seg.width;
  if (kind === "walk") return { kind, surface: "walk", center: null, lanes: 0, perDir: 0, laneW: w, rank: 0 };
  if (kind === "palace") return { kind, surface: "palace", center: null, lanes: 0, perDir: 0, laneW: w, rank: 0 };
  if (kind === "bike") {
    const bs = bikeStyle(seg);
    // 산책로만이면 보행로 포장, 나머지는 자전거도로 노면(가운데 띠는 buildBikeLanes가 그린다)
    return { kind, surface: bs === "walkway" ? "walk" : "bike", bikeStyle: bs, center: null, lanes: 0, perDir: 0, laneW: w, rank: 0 };
  }
  const explicit = seg.lanes != null && Number.isFinite(Number(seg.lanes));
  const lanes = roadLaneCount(seg);
  const oneway = roadOneway(seg);
  const expressway = kind === "expressway";
  const narrow = w < 8 && !explicit && !expressway && !oneway; // 좁은 골목·이면도로(차로 수를 따로 정하지 않았으면 선 없음)
  if (oneway) {
    // 일방통행: 모든 차로가 한 방향 — 중앙선 없음, perDir = 전체 차로 수
    const rank = expressway ? 5 : lanes <= 2 ? 2 : lanes <= 4 ? 3 : 4;
    return { kind, surface: kind === "school" ? schoolSurface(seg) : "asphalt", center: null, lanes, perDir: lanes, laneW: w / lanes, rank, oneway };
  }
  const center = narrow || lanes < 2 ? null : expressway ? "barrier" : lanes >= 4 ? "double" : "dashed";
  const perDir = narrow || lanes < 2 ? 0 : Math.floor(lanes / 2);
  const rank = expressway ? 5 : narrow ? 1 : lanes <= 2 ? 2 : lanes <= 4 ? 3 : 4;
  return { kind, surface: kind === "school" ? schoolSurface(seg) : narrow ? "alley" : "asphalt", center, lanes, perDir, laneW: lanes ? w / lanes : w, rank, oneway: 0 };
}
// 교차로 노면표시(정지선·차선 비우기)를 하는 길 — 8m 미만 골목길과 보행용 도로는 아니다
export function isMarkedRoad(seg) {
  const k = roadKind(seg);
  return k !== "walk" && k !== "palace" && seg.width >= MARKED_MIN_WIDTH;
}

function quadPoint(a, c, b, t) {
  const u = 1 - t;
  return [u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]];
}
export function roadPolylineRaw(seg) {
  if (!seg.curve) return [seg.a, seg.b];
  const pts = [];
  for (let i = 0; i <= ROAD_CURVE_STEPS; i++) pts.push(quadPoint(seg.a, seg.curve, seg.b, i / ROAD_CURVE_STEPS));
  return pts;
}
function cumulative(pts) {
  const cum = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  return cum;
}
// a 끝에서 s만큼 간 지점과 그 자리의 진행방향(단위벡터)
function pointAt(pts, cum, s) {
  const L = cum[cum.length - 1];
  s = Math.max(0, Math.min(L, s));
  for (let i = 0; i < pts.length - 1; i++) {
    if (s <= cum[i + 1] || i === pts.length - 2) {
      const len = cum[i + 1] - cum[i] || 1e-6;
      const t = (s - cum[i]) / len;
      const dx = (pts[i + 1][0] - pts[i][0]) / len, dz = (pts[i + 1][1] - pts[i][1]) / len;
      return { x: pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, z: pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t, dx, dz };
    }
  }
  return { x: pts[0][0], z: pts[0][1], dx: 1, dz: 0 };
}
// 점 p에서 폴리라인까지 가장 가까운 지점(거리, a 끝에서 잰 위치 s, 그 자리 방향)
function nearestOnPolyline(pts, cum, p) {
  let best = { dist: Infinity, s: 0, dx: 1, dz: 0, x: 0, z: 0 };
  for (let i = 0; i < pts.length - 1; i++) {
    const [x1, z1] = pts[i], [x2, z2] = pts[i + 1];
    const vx = x2 - x1, vz = z2 - z1;
    const len2 = vx * vx + vz * vz || 1e-9;
    const t = Math.max(0, Math.min(1, ((p[0] - x1) * vx + (p[1] - z1) * vz) / len2));
    const x = x1 + vx * t, z = z1 + vz * t;
    const d = Math.hypot(p[0] - x, p[1] - z);
    if (d < best.dist) {
      const len = Math.sqrt(len2);
      best = { dist: d, s: cum[i] + len * t, dx: vx / len, dz: vz / len, x, z, piece: i, t };
    }
  }
  return best;
}

function roadInfo(seg) {
  const pts = roadPolylineRaw(seg);
  const cum = cumulative(pts);
  // 바운딩박스(도로 수가 많을 때 "이 점 근처 도로인가"를 먼저 싸게 거른다)
  let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
  for (const [x, z] of pts) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
  return { seg, pts, cum, L: cum[cum.length - 1], half: seg.width / 2, x0, x1, z0, z1 };
}
function nearBox(r, x, z, pad) {
  return x >= r.x0 - pad && x <= r.x1 + pad && z >= r.z0 - pad && z <= r.z1 + pad;
}
// (x,z)에서 가장 가까운 도로 — 도로 가장자리에서 extra만큼 바깥까지 찾는다. 여러 도로가 겹치는 곳에서는
// "도로 안쪽으로 더 깊이 들어가 있는" 도로를 고른다. 없으면 null.
//   { seg(번호), s(a 끝에서 잰 위치), L(도로 길이), x, z(중심선 위 가장 가까운 점), dx, dz(a→b 방향), dist, half,
//     t(곡선 매개변수 0~1 — 곡선 도로를 둘로 자를 때 쓴다) }
function nearestOf(info, x, z, extra) {
  let best = null;
  info.forEach((r, i) => {
    if (r.seg.bore || r.L < 1e-3 || !nearBox(r, x, z, r.half + extra)) return;
    const near = nearestOnPolyline(r.pts, r.cum, [x, z]);
    if (near.dist > r.half + extra) return;
    const score = near.dist - r.half;
    if (!best || score < best.score) {
      const t = r.pts.length > 2 ? (near.piece + near.t) / (r.pts.length - 1) : near.t;
      best = { seg: i, s: near.s, L: r.L, x: near.x, z: near.z, dx: near.dx, dz: near.dz, dist: near.dist, half: r.half, t, score };
    }
  });
  return best;
}
function segQuickOverlapsBounds(seg, b, pad = 0) {
  if (!seg || !seg.a || !seg.b) return false;
  const half = (seg.width || 6) * 0.5 + pad;
  const ax = seg.a[0], az = seg.a[1], bx = seg.b[0], bz = seg.b[1];
  let x0 = ax < bx ? ax : bx, x1 = ax > bx ? ax : bx;
  let z0 = az < bz ? az : bz, z1 = az > bz ? az : bz;
  if (seg.curve) {
    const cx = seg.curve[0], cz = seg.curve[1];
    if (cx < x0) x0 = cx; if (cx > x1) x1 = cx;
    if (cz < z0) z0 = cz; if (cz > z1) z1 = cz;
  }
  return x1 + half >= b[0] && x0 - half <= b[2] && z1 + half >= b[1] && z0 - half <= b[3];
}

export function nearestRoadPoint(segs, x, z, extra = MID_SNAP_EXTRA) {
  const b = [x, z, x, z];
  let best = null;
  for (let i = 0; i < segs.length; i++) {
    const seg = segs[i];
    if (!segQuickOverlapsBounds(seg, b, extra + 1)) continue;
    const r = roadInfo(seg);
    if (r.L < 1e-3 || !nearBox(r, x, z, r.half + extra)) continue;
    const near = nearestOnPolyline(r.pts, r.cum, [x, z]);
    if (near.dist > r.half + extra) continue;
    const score = near.dist - r.half;
    if (!best || score < best.score) {
      const t = r.pts.length > 2 ? (near.piece + near.t) / (r.pts.length - 1) : near.t;
      best = { seg: i, s: near.s, L: r.L, x: near.x, z: near.z, dx: near.dx, dz: near.dz, dist: near.dist, half: r.half, t, score };
    }
  }
  return best;
}

export function pointInPoly2D(x, z, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], zi = pts[i][1], xj = pts[j][0], zj = pts[j][1];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi + 1e-12) + xi) inside = !inside;
  }
  return inside;
}


// ════════════════════════════════════════════════════════════════════════════
// ── 이음매 전이 ── 폭·차로 수·보도 폭이 다른 두 길이 그냥 이어지는 곳(끝점 2개)에서 한쪽 길이 이음매까지
// S자로 모양을 바꿔 상대 길에 꼭 맞춘다. 도로 면·가장자리 선·차선·보도·연석·차량·에디터가 모두 아래 함수로 같은 값을 쓴다.
//   · 넓은 길이 바뀐다(폭이 같으면 차로가 많은 쪽). 지하차도·터널은 그대로 두고 상대 길이 맞춘다.
//   · 램프가 옆에 붙은 다리(noWall·nodeA/nodeB)는 가장자리를 물리면 램프가 떨어지므로, 좁은 길이 그 폭까지 벌어진다.
//   · 사라지는 차로는 바깥쪽부터. 길이는 좁아지는 양에 비례하고, 짧은 토막이면 같은 모양으로 이어진 앞 토막까지 거슬러 간다.
//   · 도로마다 [{ near: 이음매 쪽 끝("a"|"b"), off: 이음매에서 그 끝까지 거리, len, dh, swR, swL(줄어드는 양), look0, look1, h0, h1 }]
//     swR·swL은 이음매를 바라보고 선 오른쪽·왼쪽 기준. 거리 s는 모두 a 끝에서 잰 raw.
// ════════════════════════════════════════════════════════════════════════════
const TAPER_MAX_ANGLE_COS = Math.cos((75 * Math.PI) / 180), TAPER_MAX_LEN = 90, TAPER_MIN_LEN = 14;
// 그 쪽(+1 = a→b 진행 기준 오른쪽)의 보도 폭. swL·swR = 숫자 또는 [a 끝, b 끝](그 사이를 부드럽게), 없으면 sidewalk
export function sideWalkAt(seg, side, t) {
  const v = side > 0 ? seg.swR : seg.swL;
  if (v == null) return seg.sidewalk || 0;
  if (!Array.isArray(v)) return v;
  const k = Math.max(0, Math.min(1, t)), q = k * k * (3 - 2 * k);
  return v[0] + (v[1] - v[0]) * q;
}
const taperK = (T, L, s) => { const d = T.off + (T.near === "a" ? s : L - s); if (d >= T.len) return 0; const t = 1 - Math.max(0, d) / T.len; return t * t * (3 - 2 * t); };
export function roadHalfAt(seg, list, L, s) {
  let h = seg.width / 2;
  if (list) for (const T of list) h -= T.dh * taperK(T, L, s);
  return h;
}
export function roadSidewalkAt(seg, list, L, s, side) {
  let w = sideWalkAt(seg, side, s / (L || 1));
  if (list) for (const T of list) w -= ((T.near === "b") === side > 0 ? T.swR : T.swL) * taperK(T, L, s);
  return Math.max(0, w);
}
// 차선(또는 center = 차로 가운데)의 옆 거리 o(a→b 기준 오른쪽 +)가 s 자리에서 어디로 가는가
export function laneOffsetAt(seg, list, L, s, o, center = false) {
  if (!list) return o;
  let out = o;
  for (const T of list) {
    const k = taperK(T, L, s);
    if (k <= 0 || !T.lanes) continue;
    const { look0: A, look1: B, h0, h1 } = T, f = T.near === "b" ? 1 : -1, M = Math.max(1, B.perDir) - (center ? 0.5 : 0), lwB = B.perDir ? B.laneW : h1;
    let to;
    if (!A.oneway && !B.oneway) to = Math.sign(o) * Math.min(Math.abs(o) / A.laneW, M) * lwB;
    else if (A.oneway && B.oneway) { const g = seg.oneway; to = g * (-h1 + Math.min((o * g + h0) / A.laneW, M) * B.laneW); }
    else to = (o * h1) / h0;
    out += (to - o) * k;
  }
  return out;
}
// 그 차선 옆 바깥 차로가 아직 남아 있는가(차로가 사라지는 자리에서 차선을 끝낸다)
export function laneLineAlive(seg, list, L, s, o) {
  if (!list || !list.length) return true;
  const h = roadHalfAt(seg, list, L, s), x = laneOffsetAt(seg, list, L, s, o);
  return list.every((T) => {
    if (!T.lanes || taperK(T, L, s) <= 0) return true;
    return (seg.oneway ? h - x * seg.oneway : h - Math.abs(x)) > T.look0.laneW * 0.62;
  });
}
// a 끝 기준으로 모양이 변하는 구간 [s0, s1]들
export function taperRanges(list, L) {
  return (list || []).filter((T) => T.off < T.len).map((T) => (T.near === "a" ? [0, Math.min(L, T.len - T.off)] : [Math.max(0, L - (T.len - T.off)), L]));
}
// 굴 모양에 맞춰 놓여 폭을 바꾸지 않는 길. 다리·고가는 상판·난간·거더까지 함께 변한다(neighborhood3d.js buildDeckStructure)
const taperFixed = (sg) => !!sg.bore || !!sg.tunnel;
const taperDeck = (sg) => isElevatedRoad(sg) || !!sg.bridgeApproach;
const taperSkip = (sg) => roadKind(sg) === "palace" || roadKind(sg) === "bike";
function roadTapers(info, groups, endClear, gaps, inZone) {
  const miters = info.map(() => null), tapers = info.map(() => []), partner = new Map(), key = (i, w) => `${i}:${w}`, opp = (w) => (w === "a" ? "b" : "a");
  const plan = []; // 이음매마다 누가 무엇을 바꾸나
  // 본선 옆으로 갈라지는 옆길의 시작(nodeA·nodeB): 넓은 길이 본선 + 옆길로 갈라지는 자리는 옆길 바깥 선까지만 좁힌다
  const forks = [];
  info.forEach((r) => ["a", "b"].forEach((w) => { if (r.L > 1 && (w === "a" ? r.seg.nodeA : r.seg.nodeB)) { const d = pointAt(r.pts, r.cum, w === "a" ? 0 : r.L), f = w === "a" ? 1 : -1; forks.push({ r, w, x: d.x, z: d.z, dx: d.dx * f, dz: d.dz * f }); } }));
  const forksAt = (e, r) => { // 길 e 끝에서 내다볼 때 양옆 { R, L }: { out: 옆길 바깥 선, sw: 그 바깥 보도 }
    const ux = -e.dx, uz = -e.dz, o = {};
    for (const f of forks) {
      const x = f.x - e.x, z = f.z - e.z;
      if (Math.abs(x) + Math.abs(z) > 60) continue;
      const lon = x * ux + z * uz, lat = -x * uz + z * ux, k = lat > 0 ? "R" : "L";
      if (Math.abs(lon) > 12 || Math.abs(lat) > r.half + f.r.half || Math.abs(lat) < 2 || f.dx * ux + f.dz * uz < 0.8) continue;
      const out = Math.abs(lat) + f.r.half, side = (lat > 0 ? 1 : -1) * (f.w === "a" ? 1 : -1);
      if (!o[k] || out > o[k].out) o[k] = { out, sw: sideWalkAt(f.r.seg, side, f.w === "a" ? 0 : 1) };
    }
    return o.R || o.L ? o : null;
  };
  // 램프가 본선 옆에 붙은 자리: 그 가장자리는 안쪽으로 물릴 수 없다
  const holds = (e, r) => {
    if (r.seg.noWall) return true;
    for (const f of forks) {
      const x = f.x - e.x, z = f.z - e.z;
      if (f.r === r || Math.abs(x) + Math.abs(z) > 150) continue;
      const lon = -(x * e.dx + z * e.dz), lat = Math.abs(-x * e.dz + z * e.dx);
      if (lon < 12 && lon > -Math.min(r.L, 90) && lat > r.half * 0.6 && lat < r.half + f.r.half + 3 && Math.abs(f.dx * e.dx + f.dz * e.dz) > 0.7) return true;
    }
    return false;
  };
  const pairs = [];
  for (const g of groups) {
    if (g.length === 2) { if (g[0].i !== g[1].i) pairs.push(g); continue; }
    if (g.length < 3) continue;
    for (const p of g) { // 나란한 길·램프가 가까이 있을 뿐 교차로가 아닌 곳: 꼭 맞닿은 끝이 딱 둘이면 그 둘이 한 길
      const near = g.filter((o) => Math.hypot(o.x - p.x, o.z - p.z) < 1);
      if (near.length !== 2 || near[0] !== p || near[0].i === near[1].i || near.some((o) => endClear.get(key(o.i, o.which))?.crossing)) continue;
      pairs.push(near);
    }
  }
  const active = new Set();
  for (const g of pairs) {
    const [p, q] = g, P = info[p.i], Q = info[q.i];
    if (taperSkip(P.seg) || taperSkip(Q.seg) || inZone(p) || inZone(q)) continue;
    if (-(p.dx * q.dx + p.dz * q.dz) < TAPER_MAX_ANGLE_COS) continue;
    partner.set(key(p.i, p.which), q); partner.set(key(q.i, q.which), p);
    const fp = taperFixed(P.seg), fq = taperFixed(Q.seg);
    if (fp && fq) continue;
    const lp = roadLook(P.seg), lq = roadLook(Q.seg), dw = P.seg.width - Q.seg.width, dl = lp.perDir - lq.perDir;
    // 이음매를 바라보고 선 오른쪽·왼쪽 보도 폭. 상대 길은 마주 보므로 왼쪽·오른쪽이 바뀐다
    const sides = (e, sg) => { const t = e.which === "a" ? 0 : 1, f = e.which === "b" ? 1 : -1; return { R: sideWalkAt(sg, f, t), L: sideWalkAt(sg, -f, t) }; };
    const sp = sides(p, P.seg), sq = sides(q, Q.seg), eq = { R: sq.L, L: sq.R };
    let act = Math.abs(dw) < 0.05 && !dl ? null : fp ? q : fq ? p : Math.abs(dw) >= 0.05 ? (dw > 0 ? p : q) : dl > 0 ? p : q;
    const mk = (e, o) => ({ e, o, dh: 0, lanes: false, swR: 0, swL: 0 }), tp = mk(p, q), tq = mk(q, p);
    const wide = dw > 0 ? p : q, fk = Math.abs(dw) >= 0.05 ? forksAt(wide, info[wide.i]) : null;
    if (fk) {
      if ((wide === p ? fp : fq) || info[wide.i].seg.noWall) continue;
      const t = wide === p ? tp : tq, sw = wide === p ? sp : sq, W = info[wide.i].half, N = info[(wide === p ? q : p).i].half;
      t.dh = Math.max(0, W - Math.max(N, fk.R?.out ?? 0, fk.L?.out ?? 0));
      if (t.dh < 0.3) t.dh = 0;
      for (const k of ["R", "L"]) if (fk[k] && sw[k] > 0.05 && Math.abs(sw[k] - fk[k].sw) > 0.05) t["sw" + k] = sw[k] - fk[k].sw;
      if (t.dh || t.swR || t.swL) { plan.push(t); active.add(key(wide.i, wide.which)); }
      continue;
    }
    if (act === wide && Math.abs(dw) >= 0.05 && holds(wide, info[wide.i])) { // 넓은 쪽을 못 줄이면 좁은 쪽이 벌어진다
      const o = wide === p ? q : p;
      if ((o === p ? fp : fq) || holds(o, info[o.i])) continue;
      act = o;
    }
    if (act) { const t = act === p ? tp : tq; t.dh = (act === p ? dw : -dw) / 2; t.lanes = true; }
    for (const [a, b] of [["R", "L"], ["L", "R"]]) {
      const d = sp[a] - eq[a]; // p가 더 넓은 만큼
      if (Math.abs(d) < 0.05) continue;
      // 보도 없는 다리가 좁아지며 보도 있는 다리로 이어지면, 비켜난 만큼 보도가 생겨난다(바깥 난간은 곧게)
      const grow = (e, r, own) => act === e && wide === e && Math.abs(dw) >= 0.05 && own <= 0.05 && taperDeck(r.seg) && roadKind(r.seg) !== "expressway";
      const pCan = !fp && (sp[a] > 0.05 || grow(p, P, sp[a])), qCan = !fq && (eq[a] > 0.05 || grow(q, Q, eq[a]));
      const byP = act === p && pCan ? true : act === q && qCan ? false : d > 0 ? pCan || !qCan : !(qCan || !pCan);
      if (byP ? pCan : qCan) { if (byP) tp["sw" + a] = d; else tq["sw" + b] = -d; }
    }
    for (const t of [tp, tq]) if (t.lanes || t.swR || t.swL) { plan.push(t); active.add(key(t.e.i, t.e.which)); }
  }
  const same = (a, b) => a.width === b.width && roadLook(a).perDir === roadLook(b).perDir && !roadOneway(a) === !roadOneway(b) && !taperFixed(b) && !b.noWall && a.swL == null && b.swL == null && a.swR == null && b.swR == null && (a.sidewalk || 0) === (b.sidewalk || 0);
  for (const t of plan) {
    const { e, o } = t, R = info[e.i], O = info[o.i];
    const want = Math.max(TAPER_MIN_LEN, Math.min(TAPER_MAX_LEN, Math.max(Math.abs(t.dh) * 13, t.lanes && roadLook(R.seg).perDir !== roadLook(O.seg).perDir ? 36 : 0, Math.max(Math.abs(t.swR), Math.abs(t.swL)) * 7)));
    // 이음매에서 거슬러 가며 쓸 수 있는 길이를 잰다
    const run = []; let i = e.i, near = e.which, off = 0, avail = 0, shared = false;
    const seen = new Set();
    for (;;) {
      if (seen.has(i)) break;
      seen.add(i);
      const r = info[i], far = opp(near), fk = key(i, far), fc = endClear.get(fk), own = endClear.get(key(i, near));
      if (own && own.crossing) break; // 이음매 바로 옆이 교차로면 그 앞에서 멈춘다
      run.push({ i, near, off });
      const room = r.L - (fc && fc.crossing ? fc.clear + 12 : 0);
      avail = off + Math.max(0, room);
      if (active.has(fk) && !(off === 0 && fk === key(e.i, e.which))) { shared = true; break; }
      const nx = partner.get(fk);
      if ((fc && fc.crossing) || avail > want * 2 || !nx || !same(r.seg, info[nx.i].seg)) break;
      off += r.L; i = nx.i; near = nx.which;
    }
    const len = Math.min(want, avail * (shared ? 0.48 : 0.9));
    if (len < 2) continue;
    const base = { len, dh: t.dh, swR: t.swR, swL: t.swL, lanes: t.lanes, look0: roadLook(R.seg), look1: roadLook(O.seg), h0: R.half, h1: O.half, nb: O.seg };
    for (const c of run) if (c.off < len) tapers[c.i].push({ ...base, near: c.near, off: c.off });
  }
  // 다리 옆에 붙는 램프(nodeA·nodeB)의 시작점을 본선(noWall) 가장자리 선 위에 놓으면, 거기서 뾰족하게 갈라져 나와 제 폭까지 넓어진다
  for (const f of forks) {
    if (!isElevatedRoad(f.r.seg)) continue;
    const on = info.some((m) => m !== f.r && m.seg.noWall && m.seg.width > f.r.seg.width && nearBox(m, f.x, f.z, m.half + 1) && Math.abs(nearestOnPolyline(m.pts, m.cum, [f.x, f.z]).dist - m.half) < 1);
    if (!on) continue;
    const i = info.indexOf(f.r), look = roadLook(f.r.seg);
    tapers[i].push({ near: f.w, off: 0, len: Math.min(60, f.r.L * 0.9), dh: f.r.half - 0.5, swR: 0, swL: 0, lanes: false, look0: look, look1: look, h0: f.r.half, h1: 0.5, nb: f.r.seg });
  }
  // 살짝 꺾여 이어지는 이음매(35°까지): 두 길의 끝 단면을 꺾인 각의 가운데 방향으로 함께 비스듬히 잘라, 길가 선이 끊기지 않고 꼭 맞게 한다
  for (const g of pairs) {
    const [p, q] = g, P = info[p.i], Q = info[q.i], cos = -(p.dx * q.dx + p.dz * q.dz);
    if (!partner.has(key(p.i, p.which)) || cos < Math.cos((35 * Math.PI) / 180) || Math.hypot(p.x - q.x, p.z - q.z) > 0.15) continue;
    const at = (e, r) => roadHalfAt(r.seg, tapers[e.i], r.L, e.which === "a" ? 0 : r.L), h = at(p, P);
    if (Math.abs(h - at(q, Q)) > 0.05) continue;
    const mx = q.dx - p.dx, mz = q.dz - p.dz, ml = Math.hypot(mx, mz), k = ml / 2, reach = h * Math.sqrt(Math.max(0, 1 - k * k)) / k; // p에서 q로 가는 가운데 방향, k = cos(꺾인 각/2)
    if (reach > Math.min(P.L, Q.L) * 0.4) continue;
    const put = (e, x, z) => { (miters[e.i] ||= {})[e.which] = { t: [x / ml, z / ml], k: 1 / k, reach }; };
    put(p, ...(p.which === "b" ? [mx, mz] : [-mx, -mz])); // a→b 방향으로
    put(q, ...(q.which === "a" ? [mx, mz] : [-mx, -mz]));
  }
  return { tapers, miters };
}

export function computeRoadMarkings(segs, midList = [], zones = [], opts = null) {
  if (opts && Array.isArray(opts.bounds) && opts.bounds.length === 4) {
    const b = opts.bounds;
    const pad = opts.pad ?? 60;
    const subIdx = [];
    const subSegs = [];
    for (let i = 0; i < segs.length; i++) {
      if (segQuickOverlapsBounds(segs[i], b, pad)) {
        subIdx.push(i);
        subSegs.push(segs[i]);
      }
    }
    const subMidIdx = [];
    const subMids = [];
    const ml = midList || [];
    for (let k = 0; k < ml.length; k++) {
      const m = ml[k];
      if (m && Number.isFinite(m.x) && Number.isFinite(m.z)
        && m.x >= b[0] - pad && m.x <= b[2] + pad && m.z >= b[1] - pad && m.z <= b[3] + pad) {
        subMidIdx.push(k);
        subMids.push(m);
      }
    }
    const subZones = (zones || []).filter((z) => {
      if (!z || !Array.isArray(z.pts) || z.pts.length < 3) return false;
      let zx0 = Infinity, zx1 = -Infinity, zz0 = Infinity, zz1 = -Infinity;
      for (const [x, zz] of z.pts) {
        if (x < zx0) zx0 = x; if (x > zx1) zx1 = x;
        if (zz < zz0) zz0 = zz; if (zz > zz1) zz1 = zz;
      }
      return zx1 >= b[0] - pad && zx0 <= b[2] + pad && zz1 >= b[1] - pad && zz0 <= b[3] + pad;
    });
    const res = computeRoadMarkingsCore(subSegs, subMids, subZones);
    const gaps = new Array(segs.length);
    const junctionGaps = new Array(segs.length);
    for (let li = 0; li < subIdx.length; li++) {
      const gi = subIdx[li];
      gaps[gi] = res.gaps[li];
      junctionGaps[gi] = res.junctionGaps[li];
    }
    for (let i = 0; i < res.crossings.length; i++) {
      const c = res.crossings[i];
      c.seg = subIdx[c.seg];
      if (c.mid && c.midIndex != null) c.midIndex = subMidIdx[c.midIndex];
    }
    for (let i = 0; i < res.junctionEnds.length; i++) {
      res.junctionEnds[i].seg = subIdx[res.junctionEnds[i].seg];
    }
    const solid = new Array(segs.length), edgeGaps = new Array(segs.length), tapers = new Array(segs.length), miters = new Array(segs.length);
    subIdx.forEach((gi, li) => { solid[gi] = res.solid[li]; edgeGaps[gi] = res.edgeGaps[li]; tapers[gi] = res.tapers[li]; miters[gi] = res.miters[li]; });
    res.gores.forEach((g) => { g.seg = subIdx[g.seg]; });
    const mids = new Array(ml.length);
    for (let lk = 0; lk < subMidIdx.length; lk++) {
      const m = res.mids[lk];
      mids[subMidIdx[lk]] = m && m.ok ? { ...m, seg: subIdx[m.seg] } : m;
    }
    return { gaps, junctionGaps, whiteQuads: res.whiteQuads, crossings: res.crossings, junctionEnds: res.junctionEnds, mids, solid, edgeGaps, tapers, miters, gores: res.gores, bounds: b };
  }
  return computeRoadMarkingsCore(segs, midList, zones);
}

function computeRoadMarkingsCore(segs, midList = [], zones = []) {
  const info = segs.map(roadInfo);
  const gaps = segs.map(() => []);
  const solid = segs.map(() => []), edgeGaps = segs.map(() => []);
  const whiteQuads = [];
  const validZones = (zones || []).filter((z) => z && Array.isArray(z.pts) && z.pts.length >= 3);

  // 각 도로 끝: 위치, 도로 안쪽(교차로에서 멀어지는) 방향
  const ends = [];
  info.forEach((r, i) => {
    if (r.L < 1e-3) return;
    const n = r.pts.length;
    const da = pointAt(r.pts, r.cum, 0);
    const db = pointAt(r.pts, r.cum, r.L);
    // 진출입로(램프) 끝 중 본선에 붙는 끝(nodeA·nodeB)은 교차로가 아니다 — 횡단보도·정지선·차선 끊김 없음
    if (!r.seg.nodeA) ends.push({ i, which: "a", x: r.pts[0][0], z: r.pts[0][1], dx: da.dx, dz: da.dz });
    if (!r.seg.nodeB) ends.push({ i, which: "b", x: r.pts[n - 1][0], z: r.pts[n - 1][1], dx: -db.dx, dz: -db.dz });
  });

  // 끝점들을 교차로 단위로 묶는다 (공간 격자로 O(N²) → O(N) 가속)
  const END_CELL = Math.max(JOIN_THRESH * 2, 32);
  const endGrid = new Map();
  const endCellKey = (ix, iz) => ix * 100003 + iz;
  for (let k = 0; k < ends.length; k++) {
    const ck = endCellKey(Math.floor(ends[k].x / END_CELL), Math.floor(ends[k].z / END_CELL));
    let bucket = endGrid.get(ck);
    if (!bucket) endGrid.set(ck, (bucket = []));
    bucket.push(k);
  }
  const used = new Uint8Array(ends.length);
  const groups = [];
  const endGroupIdx = new Map(); // e -> group index
  const groupSegSets = []; // gi -> Set(seg index)
  for (let k = 0; k < ends.length; k++) {
    if (used[k]) continue;
    const ek = ends[k];
    const g = [ek];
    const gi = groups.length;
    const segSet = new Set([ek.i]);
    used[k] = 1;
    endGroupIdx.set(ek, gi);
    const gx = Math.floor(ek.x / END_CELL), gz = Math.floor(ek.z / END_CELL);
    const cands = [];
    for (let dx = -1; dx <= 1; dx++) {
      for (let dz = -1; dz <= 1; dz++) {
        const b = endGrid.get(endCellKey(gx + dx, gz + dz));
        if (b) for (let bi = 0; bi < b.length; bi++) if (b[bi] > k && !used[b[bi]]) cands.push(b[bi]);
      }
    }
    if (cands.length > 1) cands.sort((a, b) => a - b);
    for (let ci = 0; ci < cands.length; ci++) {
      const m = cands[ci];
      if (!used[m] && Math.hypot(ek.x - ends[m].x, ek.z - ends[m].z) < JOIN_THRESH) {
        g.push(ends[m]);
        used[m] = 1;
        endGroupIdx.set(ends[m], gi);
        segSet.add(ends[m].i);
      }
    }
    groups.push(g);
    groupSegSets.push(segSet);
  }

  // arm i가 상대 길(방향 d, 반폭 h)의 가장자리를 벗어나는 데 필요한 거리
  function clearAgainst(e, half, dx, dz, h) {
    const cos = e.dx * dx + e.dz * dz;
    const sin = Math.abs(e.dx * dz - e.dz * dx);
    if (sin < MIN_SIN) return null;
    return Math.max(0, (h + half * cos) / sin);
  }
  const endClear = new Map(); // "i:a" → { clear, crossing }

  function noteEnd(e, clear, crossing) {
    const key = `${e.i}:${e.which}`;
    const prev = endClear.get(key);
    if (!prev || clear > prev.clear) endClear.set(key, { e, clear, crossing: crossing || (prev && prev.crossing) });
    else if (crossing) prev.crossing = true;
  }

  // 일방통행 길이 횡단보도·신호 없이 곧게 이어지고 거기에 작은 길이 붙기만 하는 곳이면, 그 길은 서지 않고 지나간다
  function isFreeFlow(e, g) {
    const sg = info[e.i].seg, K = e.which === "a" ? ["crosswalkA", "signalA"] : ["crosswalkB", "signalB"];
    if (!roadOneway(sg) || sg[K[0]] !== false || sg[K[1]] !== false) return false;
    return g.some((o) => o !== e && roadOneway(info[o.i].seg) && Math.abs(info[o.i].seg.width - sg.width) < 1 && e.dx * o.dx + e.dz * o.dz < -0.94);
  }

  // ① 끝점이 3개 이상 모이는 교차로(삼거리·사거리…)
  for (const g of groups) {
    if (g.length < 3) continue;
    const cx = g.reduce((s, e) => s + e.x, 0) / g.length;
    const cz = g.reduce((s, e) => s + e.z, 0) / g.length;
    for (const e of g) {
      const ri = info[e.i];
      let best = 0, crossing = false, big = false;
      for (const o of g) {
        if (o === e || !isMarkedRoad(info[o.i].seg)) continue;
        const c = clearAgainst(e, ri.half, o.dx, o.dz, info[o.i].half);
        if (c == null) continue;
        crossing = true;
        best = Math.max(best, c);
        if (ri.seg.width >= BIG_ROAD_WIDTH && info[o.i].seg.width >= BIG_ROAD_WIDTH) big = true;
      }
      if (!crossing) continue;
      if (isFreeFlow(e, g)) continue; // 횡단보도·신호 없이 그대로 지나가는 길(지하차도 옆길에 골목이 붙는 곳) — 차선을 끊지 않는다
      const proj = (e.x - cx) * e.dx + (e.z - cz) * e.dz; // 끝점이 교차로 중심보다 이미 안쪽에 있으면 그만큼 덜 물러난다
      noteEnd(e, Math.max(0, best - proj) + (big ? BIG_CLEAR_MARGIN : CLEAR_MARGIN), true);
    }
  }

  // ② 도로 끝이 다른 도로의 "중간"에 닿는 T자 길 (도로 선분 공간 격자로 O(E·N) → O(E) 가속)
  const ROAD_CELL = 100;
  const roadGrid = new Map();
  for (let k = 0; k < info.length; k++) {
    const rk = info[k];
    if (rk.L < 1e-3) continue;
    const pad = rk.half + 4;
    const pts = rk.pts;
    for (let pi = 0; pi < pts.length - 1; pi++) {
      const ax = pts[pi][0], az = pts[pi][1], bx = pts[pi + 1][0], bz = pts[pi + 1][1];
      const len = Math.hypot(bx - ax, bz - az);
      const steps = Math.max(1, Math.ceil(len / (ROAD_CELL * 0.25)));
      const halfStep = len / (steps * 2) + pad;
      for (let s = 0; s < steps; s++) {
        const mx = ax + ((bx - ax) * (s + 0.5)) / steps, mz = az + ((bz - az) * (s + 0.5)) / steps;
        const ix0 = Math.floor((mx - halfStep) / ROAD_CELL), ix1 = Math.floor((mx + halfStep) / ROAD_CELL);
        const iz0 = Math.floor((mz - halfStep) / ROAD_CELL), iz1 = Math.floor((mz + halfStep) / ROAD_CELL);
        for (let ix = ix0; ix <= ix1; ix++) {
          for (let iz = iz0; iz <= iz1; iz++) {
            const ck = endCellKey(ix, iz);
            let bucket = roadGrid.get(ck);
            if (!bucket) roadGrid.set(ck, (bucket = []));
            if (bucket[bucket.length - 1] !== k) bucket.push(k);
          }
        }
      }
    }
  }
  for (const e of ends) {
    const ri = info[e.i];
    const gi = endGroupIdx.get(e);
    const groupSegs = groupSegSets[gi];
    const bucket = roadGrid.get(endCellKey(Math.floor(e.x / ROAD_CELL), Math.floor(e.z / ROAD_CELL)));
    if (!bucket) continue;
    for (let bi = 0; bi < bucket.length; bi++) {
      const k = bucket[bi];
      if (k === e.i || groupSegs.has(k)) continue;
      const rk = info[k];
      if (rk.seg.bore || ri.seg.bore) continue; // 산속 터널 위를 지나는 길과는 만나지 않는다
      if (rk.L < 1e-3 || !nearBox(rk, e.x, e.z, rk.half + 3)) continue;
      const near = nearestOnPolyline(rk.pts, rk.cum, [e.x, e.z]);
      if (near.dist > rk.half + 3) continue;
      if (near.s < JOIN_THRESH || near.s > rk.L - JOIN_THRESH) continue; // 끝 근처면 ①에서 다룬다
      // 고가 밑을 지나는 길(또는 그 위 고가)과는 만나지 않는다 — 그 자리 높이가 3m 넘게 다르면 교차로로 치지 않는다
      const eE = Number(e.which === "a" ? ri.seg.elevA : ri.seg.elevB) || 0, eK = (Number(rk.seg.elevA) || 0) + ((Number(rk.seg.elevB) || 0) - (Number(rk.seg.elevA) || 0)) * (near.s / rk.L);
      if (Math.abs(eE - eK) > 3) continue;
      const sin = Math.abs(e.dx * near.dz - e.dz * near.dx);
      if (sin < MIN_SIN) continue;
      const cosAbs = Math.abs(e.dx * near.dx + e.dz * near.dz);
      if (isMarkedRoad(rk.seg)) {
        const proj = (e.x - near.x) * e.dx + (e.z - near.z) * e.dz;
        const c = Math.max(0, (rk.half + ri.half * cosAbs) / sin - proj) + CLEAR_MARGIN;
        noteEnd(e, c, true);
      }
      // 큰 길(13m 이상)이 와서 붙으면 지나가는 길의 차선도 그 자리에서 끊는다(신호 교차로처럼)
      if (isMarkedRoad(ri.seg) && ri.seg.width >= CROSSWALK_MIN_WIDTH) {
        const g = (ri.half + rk.half * cosAbs) / sin + CLEAR_MARGIN;
        gaps[k].push([near.s - g, near.s + g]);
      }
      if (ri.seg.width >= 3 && roadKind(ri.seg) !== "palace") { // 골목 입구에서는 길가장자리 선을 끊는다
        const g = (ri.half + 1.5) / sin;
        edgeGaps[k].push({ s0: near.s - g, s1: near.s + g, side: -near.dz * e.dx + near.dx * e.dz > 0 ? 1 : -1 });
      }
    }
  }

  // ②-b 교차로 구역(INTERSECTION_ZONES): 신금호역 교차로처럼 복잡한 다지 교차로를 하나의 구역으로 묶는다.
  //   · 구역 안에 완전히 들어간 짧은 연결 도로는 차선·횡단보도·보도를 전부 비운다.
  //   · 바깥에서 구역 안으로 들어오는 도로는 구역 경계 바깥에 횡단보도·정지선을 놓고, 구역 전체가 같은 신호등 그룹을 공유한다.
  //   · 구역을 가로질러 지나가는 도로는 구역 안쪽 구간만 차선·보도를 비운다.
  const endZoneKey = new Map(); // "i:a" -> "z0"
  const endByKey = new Map();
  ends.forEach((e) => endByKey.set(`${e.i}:${e.which}`, e));
  validZones.forEach((zone, zi) => {
    const pts = zone.pts;
    let zx0 = Infinity, zx1 = -Infinity, zz0 = Infinity, zz1 = -Infinity;
    pts.forEach(([x, z]) => { zx0 = Math.min(zx0, x); zx1 = Math.max(zx1, x); zz0 = Math.min(zz0, z); zz1 = Math.max(zz1, z); });
    info.forEach((r, i) => {
      if (r.L < 1e-3) return;
      // 빠른 바운딩박스 제외
      if (r.x1 < zx0 || r.x0 > zx1 || r.z1 < zz0 || r.z0 > zz1) return;

      const steps = Math.max(8, Math.ceil(r.L / 0.75));
      let sFirst = -1, sLast = -1, allIn = true;
      for (let k = 0; k <= steps; k++) {
        const s = (r.L * k) / steps;
        const p = pointAt(r.pts, r.cum, s);
        if (pointInPoly2D(p.x, p.z, pts)) {
          if (sFirst < 0) sFirst = s;
          sLast = s;
        } else {
          allIn = false;
        }
      }
      if (sFirst < 0) return; // 구역과 닿지 않음
      const inA = pointInPoly2D(r.pts[0][0], r.pts[0][1], pts);
      const inB = pointInPoly2D(r.pts[r.pts.length - 1][0], r.pts[r.pts.length - 1][1], pts);
      if (allIn || (inA && inB)) {
        // 구역 내부에 완전히 들어간 도로 — 차선·보도·내부 횡단보도 전부 제거
        gaps[i].push([-1, r.L + 1]);
        endClear.delete(`${i}:a`);
        endClear.delete(`${i}:b`);
        return;
      }
      if (inA && !inB) {
        const ea = endByKey.get(`${i}:a`);
        if (ea) {
          noteEnd(ea, sLast + CLEAR_MARGIN, true);
          endZoneKey.set(`${i}:a`, `z${zi}`);
        }
      } else if (inB && !inA) {
        const eb = endByKey.get(`${i}:b`);
        if (eb) {
          noteEnd(eb, (r.L - sFirst) + CLEAR_MARGIN, true);
          endZoneKey.set(`${i}:b`, `z${zi}`);
        }
      } else {
        // 양 끝은 바깥이지만 중간이 구역을 관통
        gaps[i].push([Math.max(0, sFirst - CLEAR_MARGIN), Math.min(r.L, sLast + CLEAR_MARGIN)]);
      }
    });
  });

  const { tapers, miters } = roadTapers(info, groups, endClear, gaps, (e) => endZoneKey.has(`${e.i}:${e.which}`) || validZones.some((z) => pointInPoly2D(e.x, e.z, z.pts)));

  // 정지선 앞: 차선은 흰 실선(진로변경 금지). 방향 화살표·횡단보도 예고·속도 글씨는 부하 때문에 넣지 않는다(저장소 주인 결정)
  function approachMarks(e, r, sStop, cw, quad) {
    const look = roadLook(r.seg), ow = look.oneway, n = look.perDir, busway = hasBusway(r.seg);
    if (n < 1 || look.kind === "expressway") return;
    const other = e.which === "a" ? "b" : "a", oc = endClear.get(`${e.i}:${other}`);
    const room = r.L - sStop - (oc ? oc.clear + 9 : 2); // 반대쪽 끝 교차로 앞까지 남은 길이
    const sign = e.which === "b" ? 1 : -1, fromA = (s) => (e.which === "a" ? s : r.L - s);
    const La = Math.min(solidApproachLen(r.seg.width), room * 0.55);
    if (La > 6 && n > 1) {
      for (let k = busway ? 3 : 1; k < n; k++) {
        const o = ow ? -r.half + k * look.laneW : k * look.laneW;
        const tl = tapers[e.i], m = tl.length ? Math.ceil(La / 3) : r.seg.curve ? Math.ceil(La / 6) : 1;
        const at = (s) => laneOffsetAt(r.seg, tl, r.L, fromA(s), o * sign) * sign;
        for (let q = 0; q < m; q++) {
          const q0 = sStop + (La * q) / m, q1 = sStop + (La * (q + 1)) / m;
          if (!laneLineAlive(r.seg, tl, r.L, fromA(q1), o * sign)) break;
          const oa = at(q0), ob = at(q1);
          quad(q0, q1, oa - 0.08, oa + 0.08, ob - 0.08, ob + 0.08);
        }
        const a = fromA(sStop), b = fromA(sStop + La);
        solid[e.i].push({ s0: Math.min(a, b), s1: Math.max(a, b), o: o * sign });
      }
    }
  }

  // ③ 끝마다: 교차로 안쪽은 비우고, 정지선·횡단보도
  const crossings = [];
  const junctionEnds = [];
  const junctionKeyOf = (e) => {
    const zk = endZoneKey.get(`${e.i}:${e.which}`);
    if (zk) return zk;
    const gi = endGroupIdx.get(e);
    return gi != null && groups[gi].length >= 3 ? `g${gi}` : `t${e.i}${e.which}`;
  };
  for (const { e, clear, crossing } of endClear.values()) {
    const r = info[e.i];
    const w = r.seg.width;
    const fromA = (s) => (e.which === "a" ? s : r.L - s); // "그 끝에서 잰 거리" → "a 끝에서 잰 거리"
    const inZone = endZoneKey.has(`${e.i}:${e.which}`);
    // 반대쪽 끝이 교차로가 아니면(길이 그냥 이어짐) 짧은 토막이라도 더 깊이 비워, 비스듬히 만나는 오거리에서도 횡단보도가 들어간다
    const maxGap = inZone ? Math.max(r.L * 0.45, r.L - 2) : r.L * (clear > 45 || endClear.has(`${e.i}:${e.which === "a" ? "b" : "a"}`) ? 0.45 : 0.8);
    let c = Math.min(clear, maxGap);
    if (!crossing || !isMarkedRoad(r.seg)) {
      gaps[e.i].push(e.which === "a" ? [-1, fromA(c)] : [fromA(c), r.L + 1]);
      continue;
    }
    // 13m 이상이거나 왕복 4차로 이상, 또는 어린이 보호구역이면 횡단보도가 기본
    const autoCw = roadKind(r.seg) !== "expressway" && !isElevatedRoad(r.seg) && (w >= CROSSWALK_MIN_WIDTH || roadLaneCount(r.seg) >= 4 || roadKind(r.seg) === "school");
    const cwOverride = e.which === "a" ? r.seg.crosswalkA : r.seg.crosswalkB;
    let cw = cwOverride === true ? true : cwOverride === false ? false : autoCw;
    let cwD = crosswalkDepth(w), stopGap = w >= BIG_ROAD_WIDTH ? 2 : STOP_LINE_GAP;
    if (w >= BIG_ROAD_WIDTH && c + cwD + stopGap + STOP_LINE_WIDTH > maxGap) { // 짧은 토막이라 자리가 모자라면 작은 길처럼 바짝 붙인다
      cwD = CROSSWALK_DEPTH; stopGap = STOP_LINE_GAP;
      if (!inZone) c = Math.max(1, c - (BIG_CLEAR_MARGIN - CLEAR_MARGIN));
    }
    junctionEnds.push({ seg: e.i, which: e.which, auto: autoCw, zone: Math.min(maxGap, c + cwD + STOP_LINE_GAP + STOP_LINE_WIDTH) });
    let stopAt = cw ? c + cwD + stopGap : c + 0.3;
    if (stopAt + STOP_LINE_WIDTH > maxGap) { cw = false; stopAt = c + 0.3; }
    // 고속화도로·고가(합류·분기)와 일방통행에서 교차로를 "빠져나가는" 끝에는 정지선이 없다
    const ow = roadOneway(r.seg);
    const leavesHere = ow !== 0 && (e.which === "a" ? ow === 1 : ow === -1);
    const noStop = roadKind(r.seg) === "expressway" || isElevatedRoad(r.seg) || leavesHere;
    const drawStop = !noStop && stopAt + STOP_LINE_WIDTH <= maxGap;
    const gapEnd = drawStop ? stopAt + STOP_LINE_WIDTH : c;
    gaps[e.i].push(e.which === "a" ? [-1, fromA(gapEnd)] : [fromA(gapEnd), r.L + 1]);

    // 그 끝에서 s0~s1 구간, 옆으로 o0~o1(오른쪽 = 교차로로 들어가는 차로) 사각형
    const quad = (s0, s1, o0, o1, o2 = o0, o3 = o1) => {
      const p = pointAt(r.pts, r.cum, fromA((s0 + s1) / 2));
      // 교차로 쪽으로 가는 진행 방향 h와 그 오른쪽 rv(우측통행 — 들어오는 차로)
      const hx = e.which === "a" ? -p.dx : p.dx, hz = e.which === "a" ? -p.dz : p.dz;
      const rx = -hz, rz = hx;
      const mid = (s0 + s1) / 2;
      const P = (s, o) => {
        const along = fromA(s) - fromA(mid); // a 기준 거리 차
        return [p.x + p.dx * along + rx * o, p.z + p.dz * along + rz * o];
      };
      whiteQuads.push([P(s0, o0), P(s0, o1), P(s1, o3), P(s1, o2)]);
    };
    if (drawStop) quad(stopAt, stopAt + STOP_LINE_WIDTH, ow ? -r.half + 0.3 : 0.2, r.half - 0.3); // 일방통행은 폭 전체
    if (drawStop) approachMarks(e, r, stopAt + STOP_LINE_WIDTH, cw, quad);
    if (cw) {
      const usable = r.half - 0.5;
      for (let o = -usable; o + CROSSWALK_STRIPE <= usable + 1e-6; o += CROSSWALK_STRIPE + CROSSWALK_GAP) {
        quad(c, c + cwD, o, o + CROSSWALK_STRIPE);
      }
      const pc = pointAt(r.pts, r.cum, fromA(c + cwD / 2));
      const hx = e.which === "a" ? -pc.dx : pc.dx, hz = e.which === "a" ? -pc.dz : pc.dz;
      const ps = pointAt(r.pts, r.cum, fromA(stopAt));
      const sigOverride = e.which === "a" ? r.seg.signalA : r.seg.signalB;
      crossings.push({
        seg: e.i, which: e.which, junction: junctionKeyOf(e),
        x: pc.x, z: pc.z, hx, hz, rx: -hz, rz: hx, half: r.half, depth: cwD,
        stopX: ps.x, stopZ: ps.z, stopFromEnd: stopAt, signal: sigOverride !== false,
      });
    }
  }

  // ④ 길 중간 횡단보도(교차로가 아닌 곳 — 맵 에디터에서 찍은 CROSSWALKS)
  //    차선만 끊고 보도는 끊지 않는다 — 그래서 여기까지의(교차로만 반영한) 구간을 junctionGaps로 따로 남긴다
  const junctionGaps = gaps.map((list) => list.slice());
  const mids = [];
  const MID_HALF = CROSSWALK_DEPTH / 2 + STOP_LINE_GAP + STOP_LINE_WIDTH; // 횡단보도 가운데에서 바깥 정지선 끝까지
  // a→b 방향 기준: a 끝에서 잰 s0~s1 구간, 옆으로 o0~o1(+ = a→b로 달릴 때 오른쪽) 사각형
  const quadA = (r, s0, s1, o0, o1) => {
    const mid = (s0 + s1) / 2;
    const p = pointAt(r.pts, r.cum, mid);
    const nx = -p.dz, nz = p.dx;
    const P = (s, o) => [p.x + p.dx * (s - mid) + nx * o, p.z + p.dz * (s - mid) + nz * o];
    whiteQuads.push([P(s0, o0), P(s0, o1), P(s1, o1), P(s1, o0)]);
  };
  (midList || []).forEach((m, k) => {
    const hit = m && Number.isFinite(m.x) && Number.isFinite(m.z) ? nearestOf(info, m.x, m.z, MID_SNAP_EXTRA) : null;
    const r = hit ? info[hit.seg] : null;
    if (!hit || r.L < MID_HALF * 2 + 1) {
      mids.push({ ok: false, x: m ? m.x : 0, z: m ? m.z : 0 });
      return;
    }
    const s = Math.max(MID_HALF + 0.5, Math.min(r.L - MID_HALF - 0.5, hit.s));
    const half = roadHalfAt(r.seg, tapers[hit.seg], r.L, s);
    const pc = pointAt(r.pts, r.cum, s);
    mids.push({ ok: true, seg: hit.seg, s, x: pc.x, z: pc.z, dx: pc.dx, dz: pc.dz, half });
    gaps[hit.seg].push([s - MID_HALF, s + MID_HALF]);
    const usable = half - 0.5;
    for (let o = -usable; o + CROSSWALK_STRIPE <= usable + 1e-6; o += CROSSWALK_STRIPE + CROSSWALK_GAP) {
      quadA(r, s - CROSSWALK_DEPTH / 2, s + CROSSWALK_DEPTH / 2, o, o + CROSSWALK_STRIPE);
    }
    const signal = m.signal !== false;
    [1, -1].forEach((dirSign, j) => {
      // 이쪽에서 다가오는 차가 서는 정지선(진행 방향 오른쪽 절반) — sStop은 횡단보도 쪽 가장자리
      const sStop = s - dirSign * (CROSSWALK_DEPTH / 2 + STOP_LINE_GAP);
      const sFar = sStop - dirSign * STOP_LINE_WIDTH;
      if (dirSign > 0) quadA(r, sFar, sStop, 0.2, half - 0.3);
      else quadA(r, sStop, sFar, -(half - 0.3), -0.2);
      const ps = pointAt(r.pts, r.cum, sStop);
      const hx = pc.dx * dirSign, hz = pc.dz * dirSign;
      crossings.push({
        seg: hit.seg, which: null, mid: true, midIndex: k, dirSign, sStop, junction: `m${k}`,
        x: pc.x, z: pc.z, hx, hz, rx: -hz, rz: hx, half, depth: CROSSWALK_DEPTH,
        stopX: ps.x, stopZ: ps.z, stopFromEnd: null, signal, pedSignals: j === 0,
      });
    });
  });

  // 구간 정리(겹치는 것 합치기)
  const mergeAll = (all) => all.map((list) => {
    list.sort((p, q) => p[0] - q[0]);
    const merged = [];
    for (const [s0, s1] of list) {
      if (merged.length && s0 <= merged[merged.length - 1][1]) merged[merged.length - 1][1] = Math.max(merged[merged.length - 1][1], s1);
      else merged.push([s0, s1]);
    }
    return merged;
  });
  const mergedGaps = mergeAll(gaps);
  const gore = goreMarks(info, edgeGaps);
  return { gaps: mergedGaps, junctionGaps: mergeAll(junctionGaps), whiteQuads, crossings, junctionEnds, mids, solid, edgeGaps, tapers, miters, gores: gore };
}

// ── 갈림목 안전지대 ──
// 옆길(nodeA/nodeB로 본선에 붙는 일방통행)이 본선에서 벌어지는 세모꼴 자리를 잰다. 흰 테두리·빗금과 그 아래 아스팔트는 게임이 그린다
// (본선이 내려가기 시작하는 곳에서 멈춰야 해서 땅 높이를 아는 쪽이 정한다 — neighborhood3d.js buildRoadGores).
// 아직 본선과 겹쳐 달리는 동안에는 옆길 안쪽 가장자리 선을 끊는다(edgeGaps). 높이가 다른 길(고가 램프)은 하지 않는다.
// 반환 [{ seg, strip: [[본선 쪽 점, 옆길 쪽 점, 벌어진 폭]…(1m 간격)] }]
const GORE_LEN = 40;
function goreMarks(info, edgeGaps) {
  const out = [], near2 = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]) < 0.3;
  const plain = (r) => !r.seg.nodeA && !r.seg.nodeB && !["walk", "bike", "palace", "expressway"].includes(roadKind(r.seg)) && !roadOneway(r.seg) && r.L > 1;
  info.forEach((r0, i0) => {
    const sg = r0.seg;
    if ((!sg.nodeA && !sg.nodeB) || sg.ramp || !roadOneway(sg) || roadKind(sg) === "expressway" || isElevatedRoad(sg) || r0.L < 8) return;
    ["a", "b"].forEach((which) => {
      const N = which === "a" ? sg.nodeA : sg.nodeB;
      if (!Array.isArray(N)) return;
      // 마디에서 멀어지는 쪽으로 이어지는 옆길 토막들을 한 줄로
      const path = []; // { x, z, seg, s }
      let i = i0, w = which, len = 0;
      const seen = new Set();
      while (i >= 0 && !seen.has(i) && len < GORE_LEN + 40) {
        seen.add(i);
        const r = info[i];
        for (let s = path.length ? 1 : 0; s <= r.L; s += 1) { const k = w === "a" ? s : r.L - s, p = pointAt(r.pts, r.cum, k); path.push({ x: p.x, z: p.z, seg: i, s: k }); }
        len += r.L;
        const E = w === "a" ? r.seg.b : r.seg.a;
        if (w === "a" ? r.seg.nodeB : r.seg.nodeA) break;
        i = info.findIndex((q, j) => !seen.has(j) && q.seg.width === sg.width && roadOneway(q.seg) && !isElevatedRoad(q.seg) && q.x0 - 1 < E[0] && q.x1 + 1 > E[0] && q.z0 - 1 < E[1] && q.z1 + 1 > E[1] && (near2(q.seg.a, E) || near2(q.seg.b, E)));
        if (i >= 0) w = near2(info[i].seg.a, E) ? "a" : "b";
      }
      if (path.length < 6 || Math.hypot(path[0].x - N[0], path[0].z - N[1]) > 24) return;
      const away = [path[5].x - path[0].x, path[5].z - path[0].z], al = Math.hypot(away[0], away[1]) || 1;
      let q = info.find((c) => plain(c) && [0, c.L].some((s0) => {
        const p = pointAt(c.pts, c.cum, s0), d = s0 ? -1 : 1;
        return Math.hypot(p.x - N[0], p.z - N[1]) < 1.5 && ((p.dx * away[0] + p.dz * away[1]) * d) / al > 0.85;
      }));
      if (!q) return;
      const strip = [], half = r0.half;
      for (let k = 0; k < path.length; k++) {
        const p = path[k];
        let near = nearestOnPolyline(q.pts, q.cum, [p.x, p.z]);
        if (near.s < 0.05 || near.s > q.L - 0.05) { // 본선이 여러 토막이면 이어진 다음 토막으로
          const nx = info.find((c) => c !== q && plain(c) && Math.abs(c.half - q.half) < 0.1 && nearBox(c, p.x, p.z, c.half + half + 8) && (() => { const m = nearestOnPolyline(c.pts, c.cum, [p.x, p.z]); return m.s > 0.05 && m.s < c.L - 0.05 && m.dist < near.dist + 0.5; })());
          if (!nx) { if (k > 14 || near.dist > 24) break; continue; }
          q = nx; near = nearestOnPolyline(q.pts, q.cum, [p.x, p.z]);
        }
        const vx = p.x - near.x, vz = p.z - near.z, d = Math.hypot(vx, vz) || 1, ux = vx / d, uz = vz / d, gap = d - q.half - half;
        if (gap > 7) break;
        if (gap < 0.15) { // 겹쳐 달리는 동안: 안쪽 가장자리 선 없음
          const t = pointAt(info[p.seg].pts, info[p.seg].cum, p.s), side = -t.dz * -ux + t.dx * -uz > 0 ? 1 : -1;
          edgeGaps[p.seg].push({ s0: p.s - 0.6, s1: p.s + 0.6, side });
        } else if (!q.seg.tunnel && !isElevatedRoad(q.seg)) strip.push([[near.x + ux * q.half, near.z + uz * q.half], [p.x - ux * half, p.z - uz * half], gap]);
      }
      if (strip.length >= 4) out.push({ seg: i0, strip: strip.slice(0, GORE_LEN) });
    });
  });
  edgeGaps.forEach((l, k) => { // 잘게 나뉜 구간 합치기
    if (l.length < 2) return;
    const o = [];
    l.sort((a, b) => a.side - b.side || a.s0 - b.s0).forEach((c) => { const t = o[o.length - 1]; if (t && t.side === c.side && c.s0 <= t.s1) t.s1 = Math.max(t.s1, c.s1); else o.push({ ...c }); });
    edgeGaps[k] = o;
  });
  return out;
}

// 길이 L인 도로에서 gaps를 뺀 "노면표시를 그을 구간"들
export function markedRanges(L, gaps) {
  const out = [];
  let s = 0;
  for (const [g0, g1] of gaps) {
    if (g0 > s) out.push([s, Math.min(g0, L)]);
    s = Math.max(s, g1);
    if (s >= L) break;
  }
  if (s < L) out.push([s, L]);
  return out.filter(([a, b]) => b - a > 0.5);
}

// 폴리라인에서 a 끝 기준 s0~s1 부분만 잘라낸다
export function slicePolyline(pts, s0, s1) {
  const cum = cumulative(pts);
  const out = [];
  const p0 = pointAt(pts, cum, s0);
  out.push([p0.x, p0.z]);
  for (let i = 1; i < pts.length - 1; i++) if (cum[i] > s0 && cum[i] < s1) out.push(pts[i]);
  const p1 = pointAt(pts, cum, s1);
  out.push([p1.x, p1.z]);
  return out;
}

// ════════════════════════════════════════════════════════════════════════════
// ── 도로 잇기(맵 에디터): 다른 길의 "중간"에 닿거나 가로지르는 길을 진짜 교차로로 만든다 ──
// 게임·노면표시는 도로 "끝점"이 서로 가까이(14 안) 모인 곳만 교차로로 친다. 그래서 길 끝이 다른 길 중간에
// 닿거나(T자) 두 길이 서로 가로지르면(X자) 이어진 길로 인식되지 않는다 — 여기서 그 자리에서 지나가는 길을
// 둘로 잘라(곡선이면 곡선 모양 그대로 둘로) 끝점들을 한 점에 모아 준다.
//   connectRoads(segs, focus, opts) : segs(ROAD_SEGMENTS와 같은 배열)를 그 자리에서 고친다. 잘린 길의 앞쪽 반은
//     원래 객체를 그대로 쓰고, 뒤쪽 반은 segs 끝에 새로 붙인다. focus(도로 번호 배열)를 주면 그 길들이 닿는 곳만,
//     없으면 지도 전체를 본다.
//     opts.at = [x, z]이면(맵 에디터 "🔗 교차로 추가"로 누른 자리) 그 점에서 opts.radius 안의 가장 가까운 한 곳만
//     잇고, 같은 교차로를 마저 완성하는 것(그 점 14 안)까지만 한다. opts.lenient면 사람이 직접 고른 자리라
//     닿았다고 보는 거리를 조금 넉넉하게 잡는다.
//     반환 { changed: Set(바뀐 도로 번호), added: [새로 생긴 도로 번호], joins(이은 곳 수), points(교차로가 된 점들) }
// ════════════════════════════════════════════════════════════════════════════
const CONNECT_EXTRA = 3; // 길 끝이 다른 길 가장자리에서 이만큼 못 미쳐도 닿은 걸로 본다(교차로 계산 ②와 같은 값)
const r1 = (v) => Math.round(v * 10) / 10;
function lerp2(p, q, t) { return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; }

// segs[k]를 곡선 매개변수 t(직선이면 길이 비율) 자리에서 둘로 — 자르는 점은 P(이미 반올림된 [x,z])로 맞춘다
function splitSegAt(segs, k, t, P) {
  const seg = segs[k];
  const second = { ...seg };
  const A = seg.a, B = seg.b;
  if (seg.curve) {
    const C = seg.curve;
    const q0 = lerp2(A, C, t), q1 = lerp2(C, B, t);
    const fix = (s, q) => {
      const mx = (s.a[0] + s.b[0]) / 2, mz = (s.a[1] + s.b[1]) / 2;
      if (Math.hypot(q[0] - mx, q[1] - mz) < 0.5) delete s.curve; // 거의 직선이면 곡선 표시를 지운다
      else s.curve = [r1(q[0]), r1(q[1])];
    };
    seg.b = [P[0], P[1]];
    second.a = [P[0], P[1]];
    second.b = [B[0], B[1]];
    fix(seg, q0);
    fix(second, q1);
  } else {
    seg.b = [P[0], P[1]];
    second.a = [P[0], P[1]];
    second.b = [B[0], B[1]];
    delete second.curve;
  }
  // 고가 높이(elevA/elevB)는 자른 자리 높이를 직선으로 나눠 갖는다
  if (seg.elevA != null || seg.elevB != null) {
    const ea = +seg.elevA || 0, eb = +seg.elevB || 0, em = Math.round((ea + (eb - ea) * t) * 10) / 10;
    seg.elevB = em;
    second.elevA = em;
    second.elevB = eb;
  }
  // 끝(A/B)별 횡단보도·신호등 설정은 원래 그 끝을 가진 쪽에만 남긴다(새로 생긴 가운데 끝은 자동)
  delete second.crosswalkA;
  delete second.signalA;
  delete second.joinA;
  delete seg.crosswalkB;
  delete seg.signalB;
  delete seg.joinB;
  segs.push(second);
  return segs.length - 1;
}

// 두 폴리라인이 진짜로 가로지르는 점들 { x, z, si, ti, sk, tk, sin }
function polylineCrossings(ri, rk) {
  const out = [];
  const ni = ri.pts.length, nk = rk.pts.length;
  for (let a = 0; a < ni - 1; a++) {
    const p1 = ri.pts[a], p2 = ri.pts[a + 1];
    const ux = p2[0] - p1[0], uz = p2[1] - p1[1];
    const lu = Math.hypot(ux, uz);
    if (lu < 1e-6) continue;
    for (let b = 0; b < nk - 1; b++) {
      const q1 = rk.pts[b], q2 = rk.pts[b + 1];
      const vx = q2[0] - q1[0], vz = q2[1] - q1[1];
      const lv = Math.hypot(vx, vz);
      if (lv < 1e-6) continue;
      const d = ux * vz - uz * vx;
      if (Math.abs(d) < 1e-9) continue;
      const wx = q1[0] - p1[0], wz = q1[1] - p1[1];
      const u = (wx * vz - wz * vx) / d;
      const v = (wx * uz - wz * ux) / d;
      if (u < 0 || u > 1 || v < 0 || v > 1) continue;
      out.push({
        x: p1[0] + ux * u, z: p1[1] + uz * u,
        si: ri.cum[a] + lu * u, ti: (a + u) / (ni - 1),
        sk: rk.cum[b] + lv * v, tk: (b + v) / (nk - 1),
        sin: Math.abs(d) / (lu * lv),
      });
    }
  }
  return out;
}

export function connectRoads(segs, focus, opts = {}) {
  const changed = new Set();
  const added = [];
  const points = [];
  const work = focus ? new Set(focus.filter((i) => i >= 0 && i < segs.length)) : null;
  const all = !focus;
  const lenient = !!opts.lenient;
  let joins = 0;

  // 공간 범위(region)를 먼저 좁혀, 관련 없는 1만+ 개 도로를 아예 훑지 않는다.
  let region = null;
  if (opts.at) {
    const r = (opts.radius || JOIN_THRESH * 2) + 80;
    region = [opts.at[0] - r, opts.at[1] - r, opts.at[0] + r, opts.at[1] + r];
  } else if (Array.isArray(opts.bounds) && opts.bounds.length === 4) {
    const pad = opts.pad ?? 60;
    region = [opts.bounds[0] - pad, opts.bounds[1] - pad, opts.bounds[2] + pad, opts.bounds[3] + pad];
  } else if (work && work.size) {
    let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (const i of work) {
      const sg = segs[i];
      if (!sg || !sg.a || !sg.b) continue;
      const pad = (sg.width || 6) * 0.5 + JOIN_THRESH + 60;
      const pts = sg.curve ? [sg.a, sg.b, sg.curve] : [sg.a, sg.b];
      for (const p of pts) {
        if (p[0] - pad < x0) x0 = p[0] - pad;
        if (p[0] + pad > x1) x1 = p[0] + pad;
        if (p[1] - pad < z0) z0 = p[1] - pad;
        if (p[1] + pad > z1) z1 = p[1] + pad;
      }
    }
    if (x0 <= x1) region = [x0, z0, x1, z1];
  }

  const candIdxs = [];
  if (region) {
    for (let i = 0; i < segs.length; i++) {
      if ((work && work.has(i)) || segQuickOverlapsBounds(segs[i], region, 0)) candIdxs.push(i);
    }
  } else {
    for (let i = 0; i < segs.length; i++) candIdxs.push(i);
  }

  const infoCache = new Map();
  const boxCache = new Map();
  const cboxCache = new Map();
  const freeReach = (rk) => rk.half + CONNECT_EXTRA + (lenient ? 3 : 0);
  const nodeReach = (rk) => (lenient ? Math.max(CONNECT_EXTRA, rk.half * 0.5) : CONNECT_EXTRA);
  const getInfo = (i) => {
    let r = infoCache.get(i);
    if (!r) { r = roadInfo(segs[i]); infoCache.set(i, r); }
    return r;
  };
  const getBox = (i) => {
    let b = boxCache.get(i);
    if (!b) {
      const r = getInfo(i), pad = freeReach(r);
      b = [r.x0 - pad, r.z0 - pad, r.x1 + pad, r.z1 + pad];
      boxCache.set(i, b);
    }
    return b;
  };
  const getCBox = (i) => {
    let b = cboxCache.get(i);
    if (!b) {
      const r = getInfo(i);
      b = [r.x0, r.z0, r.x1, r.z1];
      cboxCache.set(i, b);
    }
    return b;
  };
  const invalidateSeg = (i) => { infoCache.delete(i); boxCache.delete(i); cboxCache.delete(i); };

  // 끝을 옮겨 이을 때는 "잇지 않음(joinA/B: false)" 표시도 지운다 — 이제 이어졌으니까
  const moveEnds = (group, P) => group.forEach(([j, w]) => {
    segs[j][w] = [P[0], P[1]];
    delete segs[j]["join" + w.toUpperCase()];
    changed.add(j);
    invalidateSeg(j);
  });
  // 교차로를 지운 끝(joinA/B: false)은 자동으로는 다시 잇지 않는다 — 사람이 그 자리를 직접 누른 경우(lenient)만
  const blocked = (group) => !lenient && group.some(([j, w]) => segs[j]["join" + w.toUpperCase()] === false);
  const interior = (s, L) => s >= JOIN_THRESH && s <= L - JOIN_THRESH;
  const tOf = (r, near) => (r.pts.length > 2 ? (near.piece + near.t) / (r.pts.length - 1) : near.t);
  const overlap = (A, B) => A[0] <= B[2] && B[0] <= A[2] && A[1] <= B[3] && B[1] <= A[3];
  const inBox = (b, p) => p[0] >= b[0] && p[0] <= b[2] && p[1] >= b[1] && p[1] <= b[3];
  const endDir = (r, which) => pointAt(r.pts, r.cum, which === "a" ? 0 : r.L);
  const split = (k, t, P, from) => {
    const n = splitSegAt(segs, k, t, P);
    changed.add(k);
    added.push(n);
    invalidateSeg(k);
    candIdxs.push(n);
    if (work && (work.has(k) || (from != null && work.has(from)))) work.add(n);
    return n;
  };

  const END_CELL = Math.max(JOIN_THRESH * 2, 32);
  const SEG_CELL = 100;
  const cellKey = (ix, iz) => ix * 100003 + iz;

  // 지금 모양에서 이을 수 있는 곳 하나를 고른다 — target이 없으면 처음 찾은 곳, 있으면 target에서 limit 안의
  // 가장 가까운 곳. 고른 곳은 { P(교차로가 될 점), apply(실제로 잇기) } — 고른 바로 다음에 apply해야 한다.
  function scan(target, limit) {
    // 공간 격자(끝점 · 도로 바운딩박스)를 구축해 O(N²) → O(N)으로 가속
    const endGrid = new Map();
    const segGrid = new Map();
    const activeIdxs = [];
    for (let ci = 0; ci < candIdxs.length; ci++) {
      const i = candIdxs[ci];
      const sg = segs[i];
      if (!sg || !sg.a || !sg.b) continue;
      // 끝점 격자는 후보 전체를 넣어 경계 근처 교차로 판정 정확도를 유지한다
      for (let wi = 0; wi < 2; wi++) {
        const w = wi === 0 ? "a" : "b";
        const p = sg[w];
        const ek = cellKey(Math.floor(p[0] / END_CELL), Math.floor(p[1] / END_CELL));
        let eb = endGrid.get(ek);
        if (!eb) endGrid.set(ek, (eb = []));
        eb.push([i, w]);
      }
      const r = getInfo(i);
      if (r.L < 1e-3) continue;
      if (target) {
        const reachPad = r.half + CONNECT_EXTRA + 6 + limit;
        if (target[0] < r.x0 - reachPad || target[0] > r.x1 + reachPad || target[1] < r.z0 - reachPad || target[1] > r.z1 + reachPad) continue;
      }
      activeIdxs.push(i);
      const b = getBox(i);
      const ix0 = Math.floor(b[0] / SEG_CELL), ix1 = Math.floor(b[2] / SEG_CELL);
      const iz0 = Math.floor(b[1] / SEG_CELL), iz1 = Math.floor(b[3] / SEG_CELL);
      for (let ix = ix0; ix <= ix1; ix++) {
        for (let iz = iz0; iz <= iz1; iz++) {
          const sk = cellKey(ix, iz);
          let sb = segGrid.get(sk);
          if (!sb) segGrid.set(sk, (sb = []));
          sb.push(i);
        }
      }
    }

    // (x,z)와 JOIN_THRESH 안에 있는 모든 도로 끝 — 공간 격자 3×3 셀만 조회 (O(1))
    const groupAt = (x, z) => {
      const g = [];
      const gx = Math.floor(x / END_CELL), gz = Math.floor(z / END_CELL);
      for (let dx = -1; dx <= 1; dx++) {
        for (let dz = -1; dz <= 1; dz++) {
          const eb = endGrid.get(cellKey(gx + dx, gz + dz));
          if (!eb) continue;
          for (let bi = 0; bi < eb.length; bi++) {
            const [j, w] = eb[bi];
            const p = segs[j][w];
            if (Math.hypot(p[0] - x, p[1] - z) < JOIN_THRESH) g.push(eb[bi]);
          }
        }
      }
      return g;
    };

    let best = null, bestD = Infinity;
    const offer = (P, apply) => {
      if (!target) { best = { P, apply }; return true; }
      const d = Math.hypot(P[0] - target[0], P[1] - target[1]);
      if (d <= limit && d < bestD) { bestD = d; best = { P, apply }; }
      return false;
    };

    // ① 길 끝이 다른 길 중간에 닿음(T자)
    for (let ai = 0; ai < activeIdxs.length; ai++) {
      const i = activeIdxs[ai];
      const iInWork = all || work.has(i);
      for (let wi = 0; wi < 2; wi++) {
        const which = wi === 0 ? "a" : "b";
        const E = segs[i][which];
        const bucket = segGrid.get(cellKey(Math.floor(E[0] / SEG_CELL), Math.floor(E[1] / SEG_CELL)));
        if (!bucket || bucket.length === 0) continue;
        // focus 모드에서 i도, 그 셀의 어떤 k도 work에 없으면 groupAt 자체를 건너뛴다
        if (!iInWork) {
          let hasWorkNeighbor = false;
          for (let bi = 0; bi < bucket.length; bi++) {
            if (bucket[bi] !== i && work.has(bucket[bi])) { hasWorkNeighbor = true; break; }
          }
          if (!hasWorkNeighbor) continue;
        }
        const group = groupAt(E[0], E[1]);
        if (blocked(group)) continue;
        const free = group.length === 1;
        for (let bi = 0; bi < bucket.length; bi++) {
          const k = bucket[bi];
          if (k === i || (!iInWork && !work.has(k))) continue;
          if (!inBox(getBox(k), E)) continue;
          const rk = getInfo(k);
          if (rk.L < 1e-3 || group.some(([j]) => j === k)) continue;
          const near = nearestOnPolyline(rk.pts, rk.cum, E);
          if (near.dist > (free ? freeReach(rk) : nodeReach(rk))) continue;
          // 지나가는 길과 거의 나란히 겹쳐 그린 길이면 건드리지 않는다
          const crossesAtAngle = group.some(([j, w]) => {
            const d = endDir(getInfo(j), w);
            return Math.abs(d.dx * near.dz - d.dz * near.dx) >= MIN_SIN;
          });
          if (!crossesAtAngle) continue;
          if (interior(near.s, rk.L)) {
            const P = [r1(near.x), r1(near.z)];
            const t = tOf(rk, near);
            if (offer(P, () => { moveEnds(group, P); split(k, t, P, i); })) return best;
          } else if (free) {
            const kw = near.s < rk.L / 2 ? "a" : "b";
            const P = [segs[k][kw][0], segs[k][kw][1]];
            if (offer(P, () => moveEnds(group, P))) return best;
          }
        }
      }
    }

    // ② 두 길이 서로 가로지름(X자) — segGrid에서 겹치는 셀의 이웃 도로만 검사
    const gradeSep = (sg) => roadKind(sg) === "expressway" || isElevatedRoad(sg);
    const seen = new Set();
    for (let ai = 0; ai < activeIdxs.length; ai++) {
      const i = activeIdxs[ai];
      if (gradeSep(segs[i])) continue;
      const iInWork = all || work.has(i);
      const cbI = getCBox(i);
      const ri = getInfo(i);
      if (ri.L < 1e-3) continue;
      seen.clear();
      const ix0 = Math.floor(cbI[0] / SEG_CELL), ix1 = Math.floor(cbI[2] / SEG_CELL);
      const iz0 = Math.floor(cbI[1] / SEG_CELL), iz1 = Math.floor(cbI[3] / SEG_CELL);
      for (let ix = ix0; ix <= ix1; ix++) {
        for (let iz = iz0; iz <= iz1; iz++) {
          const bucket = segGrid.get(cellKey(ix, iz));
          if (!bucket) continue;
          for (let bi = 0; bi < bucket.length; bi++) {
            const k = bucket[bi];
            if (k <= i || seen.has(k)) continue;
            seen.add(k);
            if (!iInWork && !work.has(k)) continue;
            if (gradeSep(segs[k])) continue;
            if (!overlap(cbI, getCBox(k))) continue;
            const rk = getInfo(k);
            if (rk.L < 1e-3) continue;
            for (const c of polylineCrossings(ri, rk)) {
              if (c.sin < MIN_SIN) continue;
              const inI = interior(c.si, ri.L), inK = interior(c.sk, rk.L);
              const P = [r1(c.x), r1(c.z)];
              const endI = c.si < ri.L / 2 ? "a" : "b", endK = c.sk < rk.L / 2 ? "a" : "b";
              if (inI && inK) {
                if (offer(P, () => { split(i, c.ti, P); split(k, c.tk, P); })) return best;
                continue;
              }
              const gI = inI ? null : groupAt(segs[i][endI][0], segs[i][endI][1]);
              const gK = inK ? null : groupAt(segs[k][endK][0], segs[k][endK][1]);
              if ((gI && blocked(gI)) || (gK && blocked(gK))) continue;
              if (gI && gK) {
                if (gI.length !== 1 || gK.length !== 1) continue;
                if (offer(P, () => moveEnds([...gI, ...gK], P))) return best;
                continue;
              }
              const [g, o, ot] = gI ? [gI, k, c.tk] : [gK, i, c.ti];
              if (g.length !== 1) continue;
              if (offer(P, () => { moveEnds(g, P); split(o, ot, P, g[0][0]); })) return best;
            }
          }
        }
      }
    }
    return best;
  }

  // 한 번에 한 곳씩 잇고 처음부터 다시 본다(잘린 길이 또 다른 길과 만날 수 있어서). 누른 자리(opts.at)가 있으면
  // 첫 번째로 이은 점을 기준으로 그 교차로를 마저 완성하는 것까지만.
  const maxJoins = opts.maxJoins || 400;
  let anchor = null;
  for (let guard = 0; guard < maxJoins; guard++) {
    const target = anchor || opts.at || null;
    const limit = anchor ? JOIN_THRESH : opts.radius || JOIN_THRESH * 2;
    const c = scan(target, limit);
    if (!c) break;
    c.apply();
    joins++;
    points.push(c.P);
    if (opts.at && !anchor) anchor = c.P;
  }
  return { changed, added, joins, points };
}

// ════════════════════════════════════════════════════════════════════════════
// ── 교차로 찾기·없애기(맵 에디터 "🗑 교차로·신호등 삭제") ──
//   findJunctions(segs, opts?): 도로 끝 3개 이상이 14 안에 모인 곳들 [{ x, z(가운데), ends: [[도로 번호, "a"|"b"], ...] }]
//   disconnectJunction(segs, ends): 그 교차로를 없앤다 — 곧게 이어지는 두 길(폭·보도·울타리가 같고 거의 일직선,
//     넓은 길 먼저)을 하나로 다시 붙이고("🔗 교차로 추가"로 잘랐던 길이면 원래 모양 그대로), 나머지 길 끝은 그
//     자리에 둔 채 joinA/B: false를 붙여 자동으로 다시 이어지지 않게 한다. segs를 그 자리에서 고친다(붙인 길의
//     뒤쪽 조각은 segs에서 빠진다). 반환 { ok, reason?("no-straight-pair": Y자처럼 곧게 이어지는 같은 길이 없음) }
// ════════════════════════════════════════════════════════════════════════════
export function findJunctions(segs, opts = null) {
  const b = opts && Array.isArray(opts.bounds) && opts.bounds.length === 4 ? opts.bounds : null;
  const pad = JOIN_THRESH * 2;
  const ends = [];
  for (let i = 0; i < segs.length; i++) {
    const sg = segs[i];
    if (!sg || !sg.a || !sg.b) continue;
    for (let wi = 0; wi < 2; wi++) {
      const w = wi === 0 ? "a" : "b";
      const x = sg[w][0], z = sg[w][1];
      if (b && (x < b[0] - pad || x > b[2] + pad || z < b[1] - pad || z > b[3] + pad)) continue;
      ends.push({ i, w, x, z });
    }
  }
  // 공간 격자로 O(E²) → O(E) 가속
  const END_CELL = Math.max(JOIN_THRESH * 2, 32);
  const cellKey = (ix, iz) => ix * 100003 + iz;
  const grid = new Map();
  for (let k = 0; k < ends.length; k++) {
    const ck = cellKey(Math.floor(ends[k].x / END_CELL), Math.floor(ends[k].z / END_CELL));
    let bucket = grid.get(ck);
    if (!bucket) grid.set(ck, (bucket = []));
    bucket.push(k);
  }
  const used = new Uint8Array(ends.length);
  const out = [];
  for (let k = 0; k < ends.length; k++) {
    if (used[k]) continue;
    const ek = ends[k];
    const g = [ek];
    used[k] = 1;
    const gx = Math.floor(ek.x / END_CELL), gz = Math.floor(ek.z / END_CELL);
    const cands = [];
    for (let dx = -1; dx <= 1; dx++) {
      for (let dz = -1; dz <= 1; dz++) {
        const bucket = grid.get(cellKey(gx + dx, gz + dz));
        if (bucket) {
          for (let bi = 0; bi < bucket.length; bi++) {
            const m = bucket[bi];
            if (m > k && !used[m]) cands.push(m);
          }
        }
      }
    }
    if (cands.length > 1) cands.sort((a, bb) => a - bb);
    for (let ci = 0; ci < cands.length; ci++) {
      const m = cands[ci];
      if (!used[m] && Math.hypot(ek.x - ends[m].x, ek.z - ends[m].z) < JOIN_THRESH) {
        g.push(ends[m]);
        used[m] = 1;
      }
    }
    if (g.length < 3) continue;
    const cx = g.reduce((a, e) => a + e.x, 0) / g.length;
    const cz = g.reduce((a, e) => a + e.z, 0) / g.length;
    if (b && (cx < b[0] || cx > b[2] || cz < b[1] || cz > b[3])) continue;
    out.push({ x: cx, z: cz, ends: g.map((e) => [e.i, e.w]) });
  }
  return out;
}

// 2차 베지어가 매개변수 t에서 점 N을 지나도록 하는 제어점
function controlThrough(F1, N, F2, t) {
  const u = 1 - t;
  return [(N[0] - u * u * F1[0] - t * t * F2[0]) / (2 * t * u), (N[1] - u * u * F1[1] - t * t * F2[1]) / (2 * t * u)];
}

// 길 모양 두 개(폴리라인)가 서로 얼마나 다른지 — 한쪽 점에서 다른 쪽 선까지 거리의 최댓값(양방향)
function shapeGap(P, Q) {
  const one = (A, B) => {
    let worst = 0;
    for (const p of A) {
      let best = Infinity;
      for (let i = 0; i < B.length - 1; i++) {
        const [x1, z1] = B[i], [x2, z2] = B[i + 1];
        const vx = x2 - x1, vz = z2 - z1, l2 = vx * vx + vz * vz || 1e-9;
        const t = Math.max(0, Math.min(1, ((p[0] - x1) * vx + (p[1] - z1) * vz) / l2));
        best = Math.min(best, Math.hypot(p[0] - x1 - vx * t, p[1] - z1 - vz * t));
      }
      worst = Math.max(worst, best);
    }
    return worst;
  };
  return Math.max(one(P, Q), one(Q, P));
}
const densePts = (sg) => {
  const c = sg.curve || [(sg.a[0] + sg.b[0]) / 2, (sg.a[1] + sg.b[1]) / 2];
  const out = [];
  for (let i = 0; i <= ROAD_CURVE_STEPS; i++) out.push(quadPoint(sg.a, c, sg.b, i / ROAD_CURVE_STEPS));
  return out;
};
// 길 sg의 w쪽 끝을 길을 따라 안쪽으로 당겨서, 그 끝이 keepPts 모두에서 minDist 이상 떨어지게 한다(곡선이면 같은
// 곡선의 나머지 부분을 정확히 남긴다). 길이 너무 짧아 그렇게 못 하면 false.
function pullBackEnd(sg, w, keepPts, minDist) {
  const r = roadInfo(sg);
  for (let d = 0.5; d <= r.L * 0.8; d += 0.5) {
    const sA = w === "a" ? d : r.L - d;
    const p = pointAt(r.pts, r.cum, sA);
    if (!keepPts.every((k) => Math.hypot(p.x - k[0], p.z - k[1]) >= minDist)) continue;
    const P = [r1(p.x), r1(p.z)];
    if (sg.curve) {
      const near = nearestOnPolyline(r.pts, r.cum, [p.x, p.z]);
      const t = (near.piece + near.t) / (r.pts.length - 1);
      const q0 = lerp2(sg.a, sg.curve, t), q1 = lerp2(sg.curve, sg.b, t);
      if (w === "a") { sg.a = P; sg.curve = [r1(q1[0]), r1(q1[1])]; } else { sg.b = P; sg.curve = [r1(q0[0]), r1(q0[1])]; }
      const mx = (sg.a[0] + sg.b[0]) / 2, mz = (sg.a[1] + sg.b[1]) / 2;
      if (Math.hypot(sg.curve[0] - mx, sg.curve[1] - mz) < 0.5) delete sg.curve;
    } else {
      sg[w] = P;
    }
    return true;
  }
  return false;
}

export function disconnectJunction(segs, ends) {
  if (!ends || ends.length < 3) return { ok: false, reason: "not-junction" };
  const arms = ends.map(([i, w]) => {
    const r = roadInfo(segs[i]);
    const d = pointAt(r.pts, r.cum, w === "a" ? 0 : r.L);
    return { i, w, seg: segs[i], L: r.L, away: w === "a" ? [d.dx, d.dz] : [-d.dx, -d.dz] };
  });
  const cx = arms.reduce((a, m) => a + m.seg[m.w][0], 0) / arms.length;
  const cz = arms.reduce((a, m) => a + m.seg[m.w][1], 0) / arms.length;
  // 곧게 이어지는 한 쌍(마주 보는 방향, 같은 폭·보도·울타리) — 넓은 길, 더 곧은 쌍 먼저
  let best = null;
  for (let p = 0; p < arms.length; p++) {
    for (let q = p + 1; q < arms.length; q++) {
      const A = arms[p], B = arms[q];
      if (A.i === B.i || A.L < 1e-3 || B.L < 1e-3) continue;
      const dot = A.away[0] * B.away[0] + A.away[1] * B.away[1];
      if (dot > -0.87) continue; // 약 150° 이상 벌어진(거의 일직선) 것만
      if (Math.abs(A.seg.width - B.seg.width) > 0.5) continue;
      if ((A.seg.sidewalk || 0) !== (B.seg.sidewalk || 0) || !!A.seg.railing !== !!B.seg.railing) continue;
      const farA = A.seg[A.w === "a" ? "b" : "a"], farB = B.seg[B.w === "a" ? "b" : "a"];
      if (Math.hypot(farA[0] - cx, farA[1] - cz) < JOIN_THRESH || Math.hypot(farB[0] - cx, farB[1] - cz) < JOIN_THRESH) continue;
      const score = A.seg.width * 10 - dot;
      if (!best || score > best.score) best = { A, B, score };
    }
  }

  // ① 그 한 쌍을 한 길로 다시 붙여도 모양이 거의 그대로면(교차로 추가로 잘랐던 길이면 원래 모양 그대로) 붙인다
  if (best) {
    const { A, B } = best;
    const segA = A.seg, segB = B.seg;
    const fw1 = A.w === "a" ? "b" : "a", fw2 = B.w === "a" ? "b" : "a";
    const F1 = [segA[fw1][0], segA[fw1][1]], F2 = [segB[fw2][0], segB[fw2][1]];
    const N = [(segA[A.w][0] + segB[B.w][0]) / 2, (segA[A.w][1] + segB[B.w][1]) / 2];
    const ctrl = (sg) => sg.curve || [(sg.a[0] + sg.b[0]) / 2, (sg.a[1] + sg.b[1]) / 2];
    const tN = A.L / (A.L + B.L);
    let curve = null;
    if (segA.curve || segB.curve) {
      // "교차로 추가"가 곡선을 둘로 자른 것이면(드 카스텔조) 원래 제어점을 그대로 되살린다
      const Q0 = ctrl(segA), Q1 = ctrl(segB);
      const qx = Q1[0] - Q0[0], qz = Q1[1] - Q0[1], ql = Math.hypot(qx, qz);
      if (ql > 1e-6) {
        const t0 = ((N[0] - Q0[0]) * qx + (N[1] - Q0[1]) * qz) / (ql * ql);
        const off = Math.abs((N[0] - Q0[0]) * qz - (N[1] - Q0[1]) * qx) / ql;
        if (t0 > 0.02 && t0 < 0.98 && off < 1) {
          const C = [F1[0] + (Q0[0] - F1[0]) / t0, F1[1] + (Q0[1] - F1[1]) / t0];
          const Q1c = lerp2(C, F2, t0);
          if (Math.hypot(Q1c[0] - Q1[0], Q1c[1] - Q1[1]) < 1.5) curve = C;
        }
      }
      if (!curve) curve = controlThrough(F1, N, F2, tN);
    } else {
      const lx = F2[0] - F1[0], lz = F2[1] - F1[1], ll = Math.hypot(lx, lz) || 1;
      if (Math.abs((N[0] - F1[0]) * lz - (N[1] - F1[1]) * lx) / ll >= 1) curve = controlThrough(F1, N, F2, tN);
    }
    if (curve && Math.hypot(curve[0] - (F1[0] + F2[0]) / 2, curve[1] - (F1[1] + F2[1]) / 2) < 0.5) curve = null;
    const merged = { a: F1, b: F2 };
    if (curve) merged.curve = [r1(curve[0]), r1(curve[1])];
    const orient = (sg, fromW) => (fromW === "a" ? densePts(sg) : densePts(sg).reverse());
    const before = [...orient(segA, fw1), ...orient(segB, B.w)];
    const tol = Math.max(1.5, segA.width * 0.12);
    if (shapeGap(densePts(merged), before) <= tol) {
      // 바깥 두 끝의 설정(횡단보도·신호등·잇지 않음)은 그대로 옮기고, 교차로 쪽 끝 설정은 버린다
      const flagsOf = (sg, w) => {
        const W = w.toUpperCase();
        return { cw: sg["crosswalk" + W], sg: sg["signal" + W], jn: sg["join" + W] };
      };
      const fA = flagsOf(segA, fw1), fB = flagsOf(segB, fw2);
      ["crosswalkA", "crosswalkB", "signalA", "signalB", "joinA", "joinB"].forEach((k) => delete segA[k]);
      segA.a = merged.a;
      segA.b = merged.b;
      if (merged.curve) segA.curve = merged.curve;
      else delete segA.curve;
      [["A", fA], ["B", fB]].forEach(([W, f]) => {
        if (typeof f.cw === "boolean") segA["crosswalk" + W] = f.cw;
        if (typeof f.sg === "boolean") segA["signal" + W] = f.sg;
        if (f.jn === false) segA["join" + W] = false;
      });
      // 나머지 길 끝은 그 자리에(지나가는 길에 닿은 채로) 두고 "자동으로 다시 잇지 않음" 표시
      arms.forEach((m) => { if (m !== A && m !== B) m.seg["join" + m.w.toUpperCase()] = false; });
      segs.splice(segs.indexOf(segB), 1);
      return { ok: true, mode: "merged" };
    }
  }

  // ② 붙이면 모양이 바뀌는 경우(따로 그린 길끼리 꺾여 만나는 곳 등): 길은 그대로 두고, 남길 두 길(곧게 이어지는
  //    쌍, 없으면 가장 넓은 두 길) 말고 나머지 길의 끝을 길을 따라 조금 당겨서 교차로에서 떼어 놓는다
  const keep = best ? [best.A, best.B] : [...arms].sort((p, q) => q.seg.width - p.seg.width || q.L - p.L).slice(0, 2);
  const keepPts = keep.map((m) => m.seg[m.w]);
  const others = arms.filter((m) => !keep.includes(m));
  const plan = others.map((m) => ({ m, copy: JSON.parse(JSON.stringify(m.seg)) }));
  for (const pl of plan) {
    if (!pullBackEnd(pl.copy, pl.m.w, keepPts, JOIN_THRESH + 0.5)) return { ok: false, reason: "too-short" };
  }
  plan.forEach(({ m, copy }) => {
    m.seg.a = copy.a;
    m.seg.b = copy.b;
    if (copy.curve) m.seg.curve = copy.curve;
    else delete m.seg.curve;
    const W = m.w.toUpperCase();
    delete m.seg["crosswalk" + W];
    delete m.seg["signal" + W];
    m.seg["join" + W] = false;
  });
  return { ok: true, mode: "detached" };
}
