// ── 🚇 서울 지하철 타기(subway.js) ──
// 거리 모험에서 지하철역 출입구(data/world3d_triggers.json remoteGate.gatePlace3dIds)에 들어가면
// 위도·경도로 자동으로 그린 노선도가 뜬다. 지금 역이 깜빡이고, 도착역을 누르면 경로(환승 포함)·시간·요금이 보인다.
// 공사 중인 노선(GTX-B·C, 동북선 등)도 점선으로 그리고 타고 지나갈 수 있다.
// 모든 역에서 내릴 수 있다. 거리 모험 지도에 출입구가 있는 역(data/subway_exits.json, 🚪)은 그 출입구로,
// 나머지 역은 위도·경도로 계산한 자리 가까운 보도에 내리고(지도 밖이면 그 방향 맨 끝 보도),
// 그 자리에 임시 "🚇 ○○역" 입구 표지판을 세워서 거기서 다시 탈 수 있다.
// 타고 가는 동안 노선도 위에서 이로이 얼굴이 선을 따라 움직이고, 갈아탈 때마다 "🔁 환승" 안내가 뜬다.
// 출발하면 "출발역 (5호선 신금호) → 환승 (5호선 → 2호선 왕십리) → 도착역 (2호선 상왕십리)"를 보여 주고
// 잠시 뒤 도착역 출입구 중 한 곳에서 랜덤으로 나온다.
// 역 데이터: data/subway_stations.tsv (노선명 · 역명번호 · 역명 · 환승역정보 · 이전역 · 다음역 · 위도 · 경도)

const SUBWAY = {
  ready: null,
  byId: {}, // id → { id, line, name, transfer[], prev[], next[], lat, lon, g }
  groups: [], // [{ key, name, ids[], lines[], lat, lon, x, y }]
  exits: {}, // 역명 → [{ placeId, label }]
  gateToName: {}, // placeId → 역명
  view: null,
  ui: null,
};
const SUBWAY_TRANSFER_MIN = 5; // 갈아타기(걷기 포함)
const SUBWAY_WALK_MIN = 3; // 개찰구·승강장까지
const SUBWAY_LINE_COLORS = {
  "1호선": "#0052A4", "2호선": "#00A84D", "3호선": "#EF7C1C", "4호선": "#00A4E3",
  "5호선": "#996CAC", "6호선": "#CD7C2F", "7호선": "#747F00", "8호선": "#E6186C",
  "9호선": "#BDB092", "인천1호선": "#759CCE", "인천2호선": "#F5A251",
  "인천국제공항철도": "#0090D2", "수인·분당선": "#FABE00", "경의·중앙선": "#77C4A3",
  "경춘선": "#178C72", "신분당선": "#D20F46", "경강선": "#003DA5", "서해선": "#8FC31F",
  "우이신설선": "#B7C450", "신림선": "#6789CA", "김포골드라인": "#AD8605",
  "의정부경전철": "#F39C00", "용인에버라인": "#56AD2D", "GTX-A": "#9A6292",
  "9호선(급행)": "#BDB092", "GTX-B": "#234699", "GTX-C": "#306E5B", "동북선": "#941E34", "신안산선": "#F04938",
  "동탄인덕원선": "#354C2B", "면목선": "#4F8FCB",
};
// 아직 공사 중인(개통 예정) 노선 — 노선도에 점선으로 그리지만 타고 갈 수는 있다
const SUBWAY_PLANNED = new Set(["GTX-B", "GTX-C", "동북선", "면목선", "신안산선", "동탄인덕원선"]);
const subwayIsExpress = (l) => /\(급행\)/.test(l);
const subwayLineColor = (l) => SUBWAY_LINE_COLORS[l] || "#6b7a94";
const subwayLineShort = (l) => l.replace("(급행)", "급행").replace("호선", "").replace("인천국제공항철도", "공항").replace("·", "");
// 화면 좌표: 1단위 ≈ 100m (경도는 위도 37.5°에서 줄여서)
const SUB_KX = 880, SUB_KY = 1110, SUB_LON0 = 126.98, SUB_LAT0 = 37.55;

SUBWAY.ready = Promise.all([
  fetch("data/subway_stations.tsv").then((r) => (r.ok ? r.text() : "")),
  fetch("data/subway_exits.json").then((r) => (r.ok ? r.json() : { stations: {} })),
])
  .then(([tsv, exits]) => {
    parseSubwayStations(tsv);
    SUBWAY.exits = {};
    Object.entries(exits.stations || {}).forEach(([name, v]) => {
      SUBWAY.exits[name] = v.exits || [];
      (v.exits || []).forEach((e) => (SUBWAY.gateToName[e.placeId] = name));
    });
    subwayMergePlaceExits();
    return true;
  })
  .catch((err) => {
    console.warn("지하철 데이터를 못 읽었다", err);
    return false;
  });

function parseSubwayStations(tsv) {
  const empty = (v) => v == null || !v.trim() || v.trim() === "-" || v.trim() === "종착역" || v.trim().toLowerCase() === "nan";
  const list = (v) => (empty(v) ? [] : v.split(",").map((s) => s.trim()).filter(Boolean));
  tsv.split("\n").forEach((raw) => {
    const cols = raw.replace(/\r/g, "").split("\t");
    if (cols.length < 8 || cols[0] === "노선명") return;
    const [line, id, name, tr, prev, next, lat, lon] = cols.map((c) => c.trim());
    if (empty(id) || empty(name) || !isFinite(+lat) || !isFinite(+lon)) return;
    SUBWAY.byId[id] = { id, line, name, transfer: list(tr), prev: list(prev), next: list(next), lat: +lat, lon: +lon, g: -1 };
  });
  const S = SUBWAY.byId;
  Object.values(S).forEach((s) => {
    s.transfer = s.transfer.filter((t) => S[t] && t !== s.id);
    s.prev = s.prev.filter((t) => S[t]);
    s.next = s.next.filter((t) => S[t]);
  });
  // 한 건물(환승역)로 묶기: 환승역정보로 이어진 역 + 이름이 같고 2km 안에 있는 역
  const parent = {};
  const find = (a) => (parent[a] === a ? a : (parent[a] = find(parent[a])));
  const union = (a, b) => { parent[find(a)] = find(b); };
  const ids = Object.keys(S);
  ids.forEach((id) => (parent[id] = id));
  ids.forEach((id) => S[id].transfer.forEach((t) => union(id, t)));
  const byName = {};
  ids.forEach((id) => (byName[S[id].name] ||= []).push(id));
  Object.values(byName).forEach((arr) => {
    for (let i = 1; i < arr.length; i++) {
      for (let j = 0; j < i; j++) {
        const a = S[arr[i]], b = S[arr[j]];
        if (Math.hypot(a.lat - b.lat, (a.lon - b.lon) * 0.79) < 0.018) union(arr[i], arr[j]);
      }
    }
  });
  const gIndex = {};
  ids.forEach((id) => {
    const r = find(id);
    if (gIndex[r] == null) {
      gIndex[r] = SUBWAY.groups.length;
      SUBWAY.groups.push({ key: r, ids: [], names: [], lines: [], lat: 0, lon: 0 });
    }
    const g = SUBWAY.groups[gIndex[r]];
    g.ids.push(id);
    if (!g.names.includes(S[id].name)) g.names.push(S[id].name);
    if (!g.lines.includes(S[id].line)) g.lines.push(S[id].line);
    S[id].g = gIndex[r];
  });
  SUBWAY.groups.forEach((g, i) => {
    g.i = i;
    g.name = g.names.join("·");
    g.lat = g.ids.reduce((s, id) => s + S[id].lat, 0) / g.ids.length;
    g.lon = g.ids.reduce((s, id) => s + S[id].lon, 0) / g.ids.length;
    g.x = (g.lon - SUB_LON0) * SUB_KX;
    g.y = (SUB_LAT0 - g.lat) * SUB_KY;
  });
}

// 거리 모험 지도(map_data.js)에 유형 "지하철역"으로 놓인 출입구(neighborhood3d.js가 window.__subwayPlaces3D로 알려 준다)
// 도 출입구로 쓴다. 모듈이 늦게 읽힐 수 있어서 쓸 때마다 한 번 더 확인한다.
function subwayMergePlaceExits() {
  const list = window.__subwayPlaces3D;
  if (!Array.isArray(list) || SUBWAY.mergedPlaces === list) return;
  SUBWAY.mergedPlaces = list;
  list.forEach((e) => {
    if (SUBWAY.gateToName[e.placeId]) return;
    (SUBWAY.exits[e.station] ||= []).push({ placeId: e.placeId, label: e.label });
    SUBWAY.gateToName[e.placeId] = e.station;
  });
}
// 역 이름 → 그 역을 지나는 노선들 [{ line, id, color, short }] (역 근처 안내 팝업용)
window.getSubwayStationInfo = function getSubwayStationInfo(name) {
  const rows = Object.values(SUBWAY.byId).filter((s) => s.name === name);
  if (!rows.length) return null;
  return rows.map((s) => ({ line: s.line, id: s.id, color: subwayLineColor(s.line), short: subwayLineShort(s.line), planned: SUBWAY_PLANNED.has(s.line) }));
};
function subwayGroupByName(name) {
  return SUBWAY.groups.find((g) => g.names.includes(name)) || null;
}
function subwayGroupReady(g) {
  subwayMergePlaceExits();
  return !!g && g.names.some((n) => (SUBWAY.exits[n] || []).length);
}
function subwayExitsOf(g) {
  subwayMergePlaceExits();
  return g.names.flatMap((n) => SUBWAY.exits[n] || []);
}
window.getSubwayGateName = function getSubwayGateName(placeId) {
  subwayMergePlaceExits();
  const n = SUBWAY.gateToName[placeId];
  return n ? `${n}역` : null;
};

// 한 정거장 걸리는 시간(분): 거리 비례 + 정차. GTX는 훨씬 빠르다
function subwayHopMin(aId, bId) {
  const S = SUBWAY.byId, a = S[aId], b = S[bId];
  const km = Math.hypot((a.lat - b.lat) * 111, (a.lon - b.lon) * 88.2);
  const perKm = /^GTX/.test(a.line) ? 0.5 : subwayIsExpress(a.line) ? 0.9 : 1.15;
  return Math.max(1.2, 0.8 + km * perKm);
}
// ── 길 찾기: 출발 건물의 모든 노선에서 동시에 시작하는 다익스트라(갈아타기는 시간을 더 쳐서 덜 갈아타는 길을 고른다) ──
// fromId를 주면 그 노선 승강장에 서 있는 것으로 치고(다른 노선은 갈아타기) 찾는다
function subwayRoute(fromG, toG, fromId = null) {
  const S = SUBWAY.byId;
  const dist = {}, prevNode = {}, done = new Set();
  const start = fromId ? [fromId] : SUBWAY.groups[fromG].ids;
  start.forEach((id) => (dist[id] = 0));
  const goal = new Set(SUBWAY.groups[toG].ids);
  const open = new Set(start);
  let hit = null;
  while (open.size) {
    let cur = null, best = Infinity;
    for (const id of open) if (dist[id] < best) { best = dist[id]; cur = id; }
    open.delete(cur);
    if (done.has(cur)) continue;
    done.add(cur);
    if (goal.has(cur)) { hit = cur; break; }
    const s = S[cur];
    const relax = (nb, w) => {
      if (done.has(nb)) return;
      const nd = dist[cur] + w;
      if (nd < (dist[nb] ?? Infinity)) { dist[nb] = nd; prevNode[nb] = cur; open.add(nb); }
    };
    s.next.forEach((nb) => relax(nb, subwayHopMin(cur, nb)));
    s.prev.forEach((nb) => relax(nb, subwayHopMin(cur, nb)));
    SUBWAY.groups[s.g].ids.forEach((nb) => { if (nb !== cur && !start.includes(nb)) relax(nb, SUBWAY_TRANSFER_MIN + 3); });
  }
  if (!hit) return null;
  const path = [hit];
  while (prevNode[path[0]]) path.unshift(prevNode[path[0]]);
  // 구간(같은 노선을 타고 가는 덩어리)으로 묶는다
  const legs = [];
  for (let i = 0; i < path.length - 1; i++) {
    const a = S[path[i]], b = S[path[i + 1]];
    if (a.g === b.g) continue; // 갈아타기
    const last = legs[legs.length - 1];
    // 2호선 본선 ↔ 성수·신정지선은 같은 2호선이라도 갈아타야 한다
    const split = last && last.line === "2호선" && subwayIsSpur(last.ids[last.ids.length - 2]) !== subwayIsSpur(b.id);
    if (last && last.line === a.line && last.toId === a.id && !split) {
      last.toId = b.id;
      last.ids.push(b.id);
    } else {
      legs.push({ line: a.line, fromId: a.id, toId: b.id, ids: [a.id, b.id], dir: a.next.includes(b.id) ? "next" : "prev" });
    }
  }
  legs.forEach((l) => {
    l.stops = l.ids.length - 1;
    l.min = l.ids.slice(1).reduce((t, id, i) => t + subwayHopMin(l.ids[i], id), 0);
    // 갈라지는 노선(5호선 강동, 1호선 구로)은 내릴 역을 지나는 쪽 종착역으로 말한다
    const loop = S[l.ids[1]][l.dir][0] && subwayToward(l.ids[0], l.ids[1], l.dir) === S[l.ids[1]].name, n = l.ids.length;
    l.toward = loop ? S[l.ids[1]].name : subwayToward(l.ids[n - 2], l.ids[n - 1], l.dir);
  });
  const minutes = Math.round(SUBWAY_WALK_MIN + legs.reduce((s, l) => s + l.min, 0) + Math.max(0, legs.length - 1) * SUBWAY_TRANSFER_MIN);
  return { legs, minutes, path };
}
const subwayIsSpur = (id) => /^2\d\d-\d$/.test(id); // 2호선 성수지선(211-1…)·신정지선(234-1…)
// 이 역에서 그 방향으로 떠나는 열차들: 갈라지는 곳마다 종착역이 다르다(5호선 마천행·하남검단산행, 1호선 인천행·신창행…)
// → [{ ids: [다음 역부터 차례로], name: 종착역 이름, loop: 순환선, w: 자주 다니는 정도 }]
function subwayServices(id, dir) {
  const S = SUBWAY.byId, out = [], main2 = S[id]?.line === "2호선" && !subwayIsSpur(id);
  if (!S[id]) return out;
  const walk = (cur, ids, seen, w) => {
    let nb = S[cur][dir].filter((x) => S[x].line === S[id].line);
    if (S[id].line === "2호선" && ids.length) nb = main2 && !subwayIsSpur(ids[0]) ? nb.filter((x) => !subwayIsSpur(x)) : subwayIsSpur(cur) ? nb : []; // 지선 열차는 지선만 오간다
    nb = nb.filter((x) => !seen.has(x));
    if (!nb.length || ids.length > 150) { if (ids.length) out.push({ ids, name: S[cur].name, loop: S[cur][dir].some((x) => seen.has(x)), w }); return; }
    nb.forEach((x) => walk(x, [...ids, x], new Set([...seen, x]), nb.length > 1 && !S[x][dir].length ? w * 0.3 : w / nb.length));
  };
  walk(id, [], new Set([id]), 1);
  return out;
}

// ── 🎯 길안내: 가고 싶은 역을 정해 두면 지금 자리에서 무엇을 타고 어디서 내릴지 알려 준다 ──
window.subwaySetGuide = function subwaySetGuide(gi) { SUBWAY.guide = gi == null ? null : { g: gi }; window.dispatchEvent(new Event("subwayguide")); };
const subwayTo = (w) => { const c = w.charCodeAt(w.length - 1) - 0xac00; return `${w}${c >= 0 && c < 11172 && c % 28 && c % 28 !== 8 ? "으로" : "로"}`; };
const subwayGuideName = () => (SUBWAY.guide ? SUBWAY.groups[SUBWAY.guide.g].name : "");
// id = 지금 있는(또는 막 떠난) 역. ahead = 타고 있으면 앞으로 설 역들
// → { goal, kind: "goal"|"transfer"|"board"|"ride"|"wrong", line, side, toward, legIds, alightId, left, then, text }
function subwayGuideAdvice(id, ahead = null) {
  const S = SUBWAY.byId, st = S[id];
  if (!SUBWAY.guide || !st) return null;
  const goalG = SUBWAY.guide.g, goal = subwayGuideName();
  const nm = (x) => S[x].name, what = (legs, k) => (k + 1 < legs.length ? `에서 ${subwayTo(legs[k + 1].line === legs[k].line ? `${legs[k + 1].toward} 방면` : legs[k + 1].line)} 갈아타요` : " 도착");
  if (ahead && ahead.length) {
    // 타고 있는 열차가 지나는 역 가운데, 거기서 내려 가는 길이 가장 빠른 역을 고른다
    let best = null, t = 0;
    for (let i = 0; i < Math.min(ahead.length, 60); i++) {
      t += subwayHopMin(i ? ahead[i - 1] : id, ahead[i]);
      const a = ahead[i];
      if (S[a].g === goalG) { if (!best || t <= best.cost + 0.01) best = { i, cost: t, r: null }; break; }
      if (best && t > best.cost) break;
      const r = subwayRoute(null, goalG, a); if (!r || !r.legs.length) continue;
      const L0 = r.legs[0]; if (L0.fromId === a && ahead[i + 1] === L0.ids[1]) continue; // 그대로 타고 가면 되는 역
      const c = t + r.minutes - SUBWAY_WALK_MIN + (L0.fromId === a ? 4 : SUBWAY_TRANSFER_MIN) + 0.5; if (!best || c < best.cost) best = { i, cost: c, r };
    }
    if (!best) return null;
    const al = ahead[best.i], left = best.i + 1, L0 = best.r?.legs[0], back = L0 && L0.line === st.line && L0.fromId === al && L0.ids[1] === (best.i ? ahead[best.i - 1] : id);
    const then = !L0 ? "도착이에요" : back ? "반대쪽 열차로 갈아타요" : L0.line === S[al].line && L0.fromId === al ? `${L0.toward}행으로 갈아타요` : `${subwayTo(L0.line)} 갈아타요`;
    return { goal, kind: back ? "wrong" : "ride", alightId: al, left, then, text: `${left === 1 ? "다음 역" : `${left}정거장 뒤`} ${nm(al)}${L0 ? `에서 내려 ${then}` : " 도착"}` };
  }
  if (st.g === goalG) return { goal, kind: "goal", text: "도착했어요! 앞쪽 계단으로 나가요" };
  const r = subwayRoute(null, goalG, id), L = r?.legs[0];
  if (!L) return null;
  if (L.fromId !== id) return { goal, kind: "transfer", line: L.line, text: `앞쪽 계단에서 ${subwayTo(L.line)} 갈아타요`, legs: r.legs };
  return { goal, kind: "board", line: L.line, side: L.dir, toward: L.toward, legIds: L.ids, alightId: L.toId, left: L.stops, then: what(r.legs, 0), text: `${L.toward} 방면 · ${L.stops}정거장 뒤 ${nm(L.toId)}${what(r.legs, 0)}`, legs: r.legs, minutes: r.minutes };
}
// 지상역에서 내렸을 때: 목적지면 안내를 마치고, 갈아탈 곳이면 다음에 탈 것을 알려 준다
window.subwayGuideAlighted = function subwayGuideAlighted(line, name) {
  const base = String(name || "").replace(/역$/, ""), ln = ({ 경의중앙선: "경의·중앙선", 수인분당선: "수인·분당선" })[line] || String(line).replace(/ 급행$/, "");
  const st = SUBWAY.guide && Object.values(SUBWAY.byId).find((s) => s.line === ln && (s.name === base || s.name === `${base}역`));
  const a = st && subwayGuideAdvice(st.id); if (!a) return;
  if (a.kind === "goal") window.subwaySetGuide(null);
  setTimeout(() => window.show3DToast?.(a.kind === "goal" ? `🎯 ${a.goal}에 도착했어요!` : `🎯 ${a.goal}까지: ${a.text.replace("앞쪽 계단에서 ", "🚇 표지판에서 ")}`, 5200), 1200);
};
// 지상 열차: 노선 이름과 "이번 역·다음 역" 이름으로 같은 안내를 만든다
window.subwayGuideForSurface = function subwayGuideForSurface(line, nextName, followName, lastName) {
  if (!SUBWAY.guide) return null;
  const b = (s) => String(s || "").replace(/역$/, ""), same = (s, n) => s && (s.name === n || (n === "서울" && s.name === "서울역") || s.name === `${n}역`), ln = line === "경의중앙선" ? "경의·중앙선" : line === "수인분당선" ? "수인·분당선" : line.replace(/ 급행$/, "");
  const S = SUBWAY.byId, now = Object.values(S).filter((s) => s.line === ln && same(s, b(nextName)));
  for (const n of now) for (const d of ["prev", "next"]) {
    const sv = subwayServices(n.id, d), from = S[n.id][d === "prev" ? "next" : "prev"][0];
    const hit = followName ? sv.find((x) => same(S[x.ids[0]], b(followName))) : lastName ? (S[from] && same(S[from], b(lastName)) ? sv[0] || { ids: [] } : null) : null;
    if (hit) return subwayGuideAdvice(from || n.id, [n.id, ...hit.ids]);
  }
  return now[0] ? { goal: subwayGuideName(), kind: "board", text: "" } : null;
};

// "○○ 방면" — 그 방향으로 끝까지 가서 만나는 종착역(순환선이면 다음 역 이름)
function subwayToward(aId, bId, dir) {
  const S = SUBWAY.byId;
  const seen = new Set([aId]);
  let cur = bId;
  for (let n = 0; n < 200; n++) {
    seen.add(cur);
    const nx = S[cur][dir][0];
    if (!nx) return S[cur].name;
    if (seen.has(nx)) return S[bId].name; // 2호선처럼 한 바퀴 도는 선
    cur = nx;
  }
  return S[cur].name;
}
function subwayRouteText(route) {
  const S = SUBWAY.byId;
  const plan = (l) => (SUBWAY_PLANNED.has(l.line) ? " · 🚧 개통 예정 노선" : "");
  if (!route || !route.legs.length) return [];
  const steps = [];
  const L = route.legs;
  steps.push({ kind: "start", line: L[0].line, text: `출발역 (${L[0].line} ${S[L[0].fromId].name})`, sub: `${L[0].toward} 방면 · ${L[0].stops}정거장${plan(L[0])}` });
  for (let i = 1; i < L.length; i++) {
    steps.push({ kind: "transfer", line: L[i].line, fromLine: L[i - 1].line, text: `환승 (${subwayLineShort(L[i - 1].line)} → ${L[i].line} ${S[L[i].fromId].name})`, sub: `${L[i].toward} 방면 · ${L[i].stops}정거장${plan(L[i])}` });
  }
  const last = L[L.length - 1];
  steps.push({ kind: "goal", line: last.line, text: `도착역 (${last.line} ${S[last.toId].name})`, sub: "" });
  return steps;
}

// ── 노선도 그리기 ──
function subwayEnsureUI() {
  if (SUBWAY.ui) return SUBWAY.ui;
  const m = document.createElement("div");
  m.id = "subway-modal";
  m.className = "subway-modal";
  m.hidden = true;
  m.innerHTML = `
    <div class="subway-card" role="dialog" aria-modal="true" aria-labelledby="subway-title">
      <div class="subway-head">
        <h3 id="subway-title">🚇 어디로 갈까?</h3>
        <span class="subway-here"></span>
        <button type="button" class="subway-close" aria-label="닫기">🚶 안 탈래요</button>
      </div>
      <div class="subway-quick"></div>
      <div class="subway-mapwrap">
        <svg class="subway-svg" xmlns="http://www.w3.org/2000/svg"></svg>
        <div class="subway-zoom">
          <button type="button" data-z="in" aria-label="확대">＋</button>
          <button type="button" data-z="out" aria-label="축소">－</button>
          <button type="button" data-z="here" aria-label="지금 역으로">📍</button>
        </div>
        <button type="button" class="subway-map-back" hidden>↩️ 돌아간다</button>
      </div>
      <div class="subway-info"></div>
    </div>`;
  document.body.appendChild(m);
  const svg = m.querySelector(".subway-svg");
  SUBWAY.ui = {
    m,
    svg,
    info: m.querySelector(".subway-info"),
    quick: m.querySelector(".subway-quick"),
    here: m.querySelector(".subway-here"),
    closeBtn: m.querySelector(".subway-close"),
    mapBack: m.querySelector(".subway-map-back"),
  };
  subwayBuildSvg(svg);
  subwayWirePanZoom(svg);
  m.querySelectorAll(".subway-zoom button").forEach((b) => b.addEventListener("click", () => {
    const v = SUBWAY.view;
    if (b.dataset.z === "here") subwayCenterOn(SUBWAY.groups[v.fromG], 14);
    else subwayZoomAt(b.dataset.z === "in" ? 1.5 : 1 / 1.5, v.x + v.w / 2, v.y + v.h / 2);
  }));
  return SUBWAY.ui;
}

function svgEl(tag, attrs, parent) {
  const e = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.entries(attrs || {}).forEach(([k, v]) => e.setAttribute(k, v));
  if (parent) parent.appendChild(e);
  return e;
}
function subwayBuildSvg(svg) {
  const S = SUBWAY.byId, G = SUBWAY.groups;
  svg.innerHTML = "";
  const gLines = svgEl("g", { class: "sw-lines" }, svg);
  const drawn = new Set();
  Object.values(S).forEach((s) => {
    if (subwayIsExpress(s.line)) return; // 급행은 일반 9호선 선 위를 달리므로 따로 그리지 않는다
    s.next.forEach((n) => {
      const a = G[s.g], b = G[S[n].g];
      if (a === b) return;
      const key = `${s.line}|${Math.min(a.i, b.i)}|${Math.max(a.i, b.i)}`;
      if (drawn.has(key)) return;
      drawn.add(key);
      svgEl("line", { x1: a.x, y1: a.y, x2: b.x, y2: b.y, stroke: subwayLineColor(s.line), class: `sw-seg${SUBWAY_PLANNED.has(s.line) ? " plan" : ""}`, "data-line": s.line }, gLines);
    });
  });
  svgEl("g", { class: "sw-route" }, svg);
  const gSt = svgEl("g", { class: "sw-stations" }, svg);
  const gLb = svgEl("g", { class: "sw-labels" }, svg);
  G.forEach((g) => {
    const ready = subwayGroupReady(g);
    const multi = g.lines.length > 1;
    const c = svgEl("circle", { cx: g.x, cy: g.y, r: 1, class: `sw-st${multi ? " multi" : ""}${ready ? " ready" : ""}`, stroke: multi ? "#1b2340" : subwayLineColor(g.lines[0]), "data-g": g.i }, gSt);
    g.el = c;
    const t = svgEl("text", { x: g.x, y: g.y, class: `sw-lb${multi || ready ? " major" : ""}${ready ? " ready" : ""}`, "data-g": g.i }, gLb);
    t.textContent = ready ? `${g.name} 🚪` : g.name;
    g.lb = t;
  });
}
// 확대 비율이 바뀌면 동그라미·글자 크기를 화면 기준으로 다시 맞춘다
function subwayApplyView() {
  const v = SUBWAY.view, ui = SUBWAY.ui;
  if (!v || !ui) return;
  ui.svg.setAttribute("viewBox", `${v.x} ${v.y} ${v.w} ${v.h}`);
  const px = ui.svg.clientWidth || 600;
  const k = v.w / px; // 1px 당 단위
  const rider = ui.svg.querySelector(".sw-rider");
  if (rider) rider.setAttribute("transform", `translate(${v.riderX ?? 0} ${v.riderY ?? 0}) scale(${k})`);
  subwayCull(v);
  if (k === v.lastK) return;
  v.lastK = k;
  ui.svg.style.setProperty("--sw-k", k);
  ui.svg.classList.toggle("zoomed", k < 0.18);
  ui.svg.classList.toggle("far", k > 0.6);
  SUBWAY.groups.forEach((g) => {
    const big = g.i === v.fromG || g.i === v.sel;
    const r = (big ? 9 : g.lines.length > 1 ? 6 : subwayGroupReady(g) ? 6.5 : 4.2) * k;
    g.el.setAttribute("r", r);
    g.el.setAttribute("stroke-width", 2 * k);
    g.lb.setAttribute("x", g.x + r + 3 * k);
    g.lb.setAttribute("y", g.y + 4.5 * k);
    g.lb.setAttribute("font-size", (big ? 15 : 12.5) * k);
    g.lb.setAttribute("stroke-width", 3 * k);
  });
  ui.svg.querySelectorAll(".sw-seg").forEach((l) => l.setAttribute("stroke-width", 4 * k));
  ui.svg.querySelectorAll(".sw-seg.plan, .sw-route line.plan").forEach((l) => l.setAttribute("stroke-dasharray", `${9 * k} ${6 * k}`));
  ui.svg.querySelectorAll(".sw-route line").forEach((l) => l.setAttribute("stroke-width", 9 * k));
}
// 화면 밖 역·이름은 그리지 않는다(휴대폰에서 900개 넘는 글자를 다 그리면 버벅인다)
function subwayCull(v) {
  const px = v.w * 0.2, py = v.h * 0.2;
  const x0 = v.x - px, x1 = v.x + v.w + px, y0 = v.y - py, y1 = v.y + v.h + py;
  for (const g of SUBWAY.groups) {
    const vis = g.x >= x0 && g.x <= x1 && g.y >= y0 && g.y <= y1;
    if (vis === g.vis) continue;
    g.vis = vis;
    g.el.style.display = vis ? "" : "none";
    g.lb.style.display = vis ? "" : "none";
  }
}
// 노선도가 떠 있는 동안 뒤의 3D 거리는 그리지 않는다(가려져서 안 보이고, 휴대폰이 훨씬 가벼워진다)
function subwayShow(on) {
  const ui = subwayEnsureUI();
  if (on) {
    // 거리 모험이 전체화면이면 그 전체화면 요소 안에 있어야 보인다(밖에 두면 안 보인 채로 멈춰 있게 된다)
    const fs = document.fullscreenElement || document.webkitFullscreenElement;
    const host = fs && fs !== document.documentElement && fs !== document.body ? fs : document.body;
    if (ui.m.parentElement !== host) host.appendChild(ui.m);
  }
  ui.m.hidden = !on;
  window.__pause3DRender = !!on;
}
function subwayCenterOn(g, kmWide = 12) {
  const ui = SUBWAY.ui;
  const asp = (ui.svg.clientHeight || 400) / (ui.svg.clientWidth || 600);
  const w = kmWide * 10;
  SUBWAY.view.w = w;
  SUBWAY.view.h = w * asp;
  SUBWAY.view.x = g.x - w / 2;
  SUBWAY.view.y = g.y - (w * asp) / 2;
  subwayApplyView();
}
function subwayZoomAt(f, cx, cy) {
  const v = SUBWAY.view;
  const nw = Math.max(25, Math.min(1400, v.w / f));
  const r = nw / v.w;
  v.x = cx - (cx - v.x) * r;
  v.y = cy - (cy - v.y) * r;
  v.w = nw;
  v.h *= r;
  subwayApplyView();
}
function subwayClientToSvg(svg, cx, cy) {
  const rect = svg.getBoundingClientRect();
  const v = SUBWAY.view;
  return [v.x + ((cx - rect.left) / rect.width) * v.w, v.y + ((cy - rect.top) / rect.height) * v.h];
}
function subwayWirePanZoom(svg) {
  const pts = new Map();
  let moved = 0, pinch0 = null;
  svg.addEventListener("pointerdown", (e) => {
    svg.setPointerCapture(e.pointerId);
    pts.set(e.pointerId, [e.clientX, e.clientY]);
    moved = 0;
    if (pts.size === 2) {
      const [a, b] = [...pts.values()];
      pinch0 = { d: Math.hypot(a[0] - b[0], a[1] - b[1]) };
    }
  });
  svg.addEventListener("pointermove", (e) => {
    if (!pts.has(e.pointerId)) return;
    const prev = pts.get(e.pointerId);
    pts.set(e.pointerId, [e.clientX, e.clientY]);
    const v = SUBWAY.view;
    const rect = svg.getBoundingClientRect();
    if (pts.size === 2 && pinch0) {
      const [a, b] = [...pts.values()];
      const d = Math.hypot(a[0] - b[0], a[1] - b[1]);
      const [cx, cy] = subwayClientToSvg(svg, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
      subwayZoomAt(d / pinch0.d, cx, cy);
      pinch0.d = d;
      moved += 10;
      return;
    }
    const dx = e.clientX - prev[0], dy = e.clientY - prev[1];
    moved += Math.abs(dx) + Math.abs(dy);
    v.x -= (dx / rect.width) * v.w;
    v.y -= (dy / rect.height) * v.h;
    subwayApplyView();
  });
  const up = (e) => {
    if (!pts.has(e.pointerId)) return;
    const single = pts.size === 1;
    pts.delete(e.pointerId);
    if (pts.size < 2) pinch0 = null;
    if (single && moved < 8) subwayPick(e.clientX, e.clientY);
  };
  svg.addEventListener("pointerup", up);
  svg.addEventListener("pointercancel", (e) => { pts.delete(e.pointerId); pinch0 = null; });
  svg.addEventListener("wheel", (e) => {
    e.preventDefault();
    const [cx, cy] = subwayClientToSvg(svg, e.clientX, e.clientY);
    subwayZoomAt(e.deltaY < 0 ? 1.25 : 0.8, cx, cy);
  }, { passive: false });
}
function subwayPick(cx, cy) {
  const [x, y] = subwayClientToSvg(SUBWAY.ui.svg, cx, cy);
  const k = SUBWAY.view.lastK || 1;
  let best = null, bd = 16 * k;
  SUBWAY.groups.forEach((g) => {
    const d = Math.hypot(g.x - x, g.y - y);
    if (d < bd) { bd = d; best = g; }
  });
  if (best) subwaySelect(best.i);
}

function subwayDrawRoute(route) {
  const ui = SUBWAY.ui;
  const gR = ui.svg.querySelector(".sw-route");
  gR.innerHTML = "";
  ui.svg.classList.toggle("has-route", !!route);
  if (!route) return;
  const S = SUBWAY.byId, G = SUBWAY.groups;
  route.legs.forEach((l) => {
    const pts = subwayLegPoints(l);
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      svgEl("line", { x1: a.x, y1: a.y, x2: b.x, y2: b.y, stroke: subwayLineColor(l.line), "stroke-linecap": "round", class: SUBWAY_PLANNED.has(l.line) ? "plan" : "" }, gR);
    }
  });
  SUBWAY.view.lastK = null;
  subwayApplyView();
}

// 한 구간이 지나가는 역 좌표들 — 급행은 건너뛰는 일반 역까지 채워 넣어 선을 따라가게 한다
function subwayLegPoints(l) {
  const S = SUBWAY.byId, G = SUBWAY.groups;
  const out = [];
  for (let i = 0; i < l.ids.length; i++) {
    const g = G[S[l.ids[i]].g];
    if (i > 0 && subwayIsExpress(l.line)) {
      const fill = subwayLocalBetween(G[S[l.ids[i - 1]].g], g, l.line.replace("(급행)", ""));
      fill.forEach((fg) => out.push({ x: fg.x, y: fg.y, g: fg.i, skip: true }));
    }
    out.push({ x: g.x, y: g.y, g: g.i });
  }
  return out;
}
function subwayLocalBetween(ga, gb, line) {
  const S = SUBWAY.byId;
  const a = ga.ids.find((id) => S[id].line === line), b = gb.ids.find((id) => S[id].line === line);
  if (!a || !b) return [];
  for (const dir of ["next", "prev"]) {
    const mid = [];
    let cur = a;
    for (let n = 0; n < 40; n++) {
      cur = S[cur][dir][0];
      if (!cur) break;
      if (cur === b) return mid;
      mid.push(SUBWAY.groups[S[cur].g]);
    }
  }
  return [];
}

const subwayKm = (m) => (m >= 1000 ? `${(m / 1000).toFixed(1)}km` : `${Math.round(m / 10) * 10}m`);
function subwayLineBadges(g) {
  return g.lines.map((l) => `<span class="sw-badge" style="background:${subwayLineColor(l)}">${subwayLineShort(l)}</span>`).join("");
}
function subwaySelect(gi) {
  const v = SUBWAY.view, ui = SUBWAY.ui;
  const G = SUBWAY.groups;
  if (v.sel != null) G[v.sel].el.classList.remove("sel");
  v.sel = gi;
  const g = G[gi];
  g.el.classList.add("sel");
  if (gi === v.fromG) {
    subwayDrawRoute(null);
    ui.info.innerHTML = `<div class="sw-info-name">${subwayLineBadges(g)} <b>${g.name}</b></div><p>📍 지금 있는 역이에요. 가고 싶은 역을 눌러 보세요!</p>`;
    return;
  }
  const route = subwayRoute(v.fromG, gi);
  subwayDrawRoute(route);
  const ready = subwayGroupReady(g);
  const steps = subwayRouteText(route);
  const wallet = state.character?.wallet ?? 0;
  const fare = typeof SUBWAY_FARE !== "undefined" ? SUBWAY_FARE : 450;
  const arrive = (state.dayClock ?? 0) + (route?.minutes ?? 0);
  const late = arrive >= (typeof BEDTIME_MIN !== "undefined" ? BEDTIME_MIN : 22 * 60) - 10;
  let btn = "";
  if (v.viewOnly) {
    btn = `${route ? `<button type="button" class="sw-go sw-guide-go">🎯 ${g.name}까지 길안내 받기</button>` : ""}<p class="sw-meta" style="margin-top:6px">📍 <b>일반 이동 중</b> — 경로·환승역을 확인한 뒤 승강장에서 직접 열차를 타세요.</p><button type="button" class="sw-go sw-back-only">↩️ 승강장으로 돌아가기</button>`;
  } else if (!route) btn = `<p class="sw-warn">이 역까지 가는 길을 찾지 못했어요.</p>`;
  else if (wallet < fare) btn = `<button type="button" class="sw-go" disabled>💰 용돈이 모자라요 (${fare}원)</button>`;
  else if (late) btn = `<button type="button" class="sw-go" disabled>🌙 너무 늦었어요</button>`;
  else btn = `<button type="button" class="sw-go">🚇 출발! (${fare}원)</button>`;
  const land = ready ? null : window.get3DSubwayLanding?.(g.lat, g.lon);
  const where = ready
    ? ' <span class="sw-ready">🚪 역 출입구로 나와요</span>'
    : land?.outside
      ? ` <span class="sw-soon">🗺️ 지도 밖 — 그 방향 끝에 내려요${land.offM ? ` (역까지 약 ${subwayKm(land.offM)})` : ""}</span>`
      : ' <span class="sw-ready">📍 역 근처 길에 내려요</span>';
  ui.info.innerHTML = `
    <div class="sw-info-name">${subwayLineBadges(g)} <b>${g.name}</b>${where}</div>
    ${v.viewOnly ? btn : ""}
    ${route ? `<ol class="sw-steps">${steps.map((s) => `<li class="${s.kind}"><i style="background:${subwayLineColor(s.line)}"></i><span>${s.text}</span>${s.sub ? `<small>${s.sub}</small>` : ""}</li>`).join("")}</ol>
    <p class="sw-meta">⏱️ 약 ${route.minutes}분 · 🔁 환승 ${route.legs.length - 1}번 · 도착 ${minutesToClock(Math.min(24 * 60 - 1, arrive))}</p>` : ""}
    ${v.viewOnly ? "" : btn}`;
  const backOnly = ui.info.querySelector(".sw-back-only");
  if (backOnly) backOnly.addEventListener("click", () => v.resolve?.(null));
  ui.info.querySelector(".sw-guide-go")?.addEventListener("click", () => { window.subwaySetGuide(gi); v.resolve?.(null); });
  const go = !v.viewOnly ? ui.info.querySelector(".sw-go:not([disabled])") : null;
  if (go) go.addEventListener("click", () => v.resolve?.({ go: gi, route }));
}

function subwayRenderQuick() {
  const ui = SUBWAY.ui, v = SUBWAY.view;
  const ready = SUBWAY.groups.filter((g) => subwayGroupReady(g) && g.i !== v.fromG);
  ui.quick.innerHTML = `<span class="sw-q-label">🚪 출입구 있는 역</span>${ready.map((g) => `<button type="button" class="sw-q" data-g="${g.i}">${subwayLineBadges(g)} ${g.name}</button>`).join("")}${v.virtual ? "" : '<button type="button" class="sw-q legacy">📋 학원·나들이 목록</button>'}`;
  ui.quick.querySelectorAll(".sw-q[data-g]").forEach((b) => b.addEventListener("click", () => {
    const g = SUBWAY.groups[+b.dataset.g];
    subwaySelect(g.i);
    const fg = SUBWAY.groups[v.fromG];
    const span = Math.max(Math.abs(g.x - fg.x), Math.abs(g.y - fg.y)) / 10;
    subwayCenterOn({ x: (g.x + fg.x) / 2, y: (g.y + fg.y) / 2 }, Math.max(6, span * 2.2));
  }));
  ui.quick.querySelector(".sw-q.legacy")?.addEventListener("click", () => v.resolve?.({ legacy: true }));
}

// 노선도를 띄우고 고를 때까지 기다린다 → { go, route } | { legacy } | null
function subwayChoose(fromG, virtual = false, { viewOnly = false } = {}) {
  const ui = subwayEnsureUI();
  SUBWAY.view = { x: 0, y: 0, w: 120, h: 80, fromG, sel: null, lastK: null, virtual, viewOnly: !!viewOnly };
  SUBWAY.groups.forEach((g) => g.el.classList.toggle("here", g.i === fromG));
  const fg = SUBWAY.groups[fromG];
  ui.m.classList.toggle("view-only", !!viewOnly);
  if (ui.closeBtn) ui.closeBtn.textContent = viewOnly ? "✕ 닫기" : "🚶 안 탈래요";
  if (ui.mapBack) ui.mapBack.hidden = !viewOnly;
  ui.here.innerHTML = `📍 지금: ${subwayLineBadges(fg)} <b>${fg.name}</b>`;
  ui.info.innerHTML = viewOnly
    ? '<p>🗺️ <b>노선도 보기</b> — 역을 누르면 현재 역에서 가는 경로·환승역·방면을 확인할 수 있어요. (확인 후 우하단 <b>돌아간다</b>를 눌러 승강장으로 돌아가세요)</p>'
    : '<p>노선도에서 <b>가고 싶은 역</b>을 눌러 보세요. 어느 역이든 내릴 수 있어요 — 🚪 표시 역은 진짜 출입구로, 나머지는 그 근처 길로 나와요. (끌어서 움직이고, 두 손가락·휠로 확대)</p>';
  subwayDrawRoute(null);
  subwayRenderQuick();
  subwayShow(true);
  requestAnimationFrame(() => subwayCenterOn(fg, Math.max(4.5, Math.min(12, (ui.svg.clientWidth || 600) / 90))));
  return new Promise((resolve) => {
    SUBWAY.view.resolve = (r) => {
      SUBWAY.view.resolve = null;
      resolve(r);
    };
    const closeNow = () => SUBWAY.view.resolve?.(null);
    ui.m.querySelector(".subway-close").onclick = closeNow;
    if (ui.mapBack) ui.mapBack.onclick = closeNow;
  });
}

// 이동 중 화면 — 노선도 위에서 이로이 얼굴이 선을 따라 움직이고, 갈아탈 때마다 환승 안내를 띄운다
const subwaySleep = (ms) => new Promise((r) => setTimeout(r, ms));
function subwayBanner(html, cls = "") {
  const wrap = SUBWAY.ui.m.querySelector(".subway-mapwrap");
  wrap.querySelector(".sw-banner")?.remove();
  if (!html) return;
  const d = document.createElement("div");
  d.className = `sw-banner ${cls}`;
  d.innerHTML = html;
  wrap.appendChild(d);
}
function subwayMakeRider(svg) {
  svg.querySelector(".sw-rider")?.remove();
  const g = svgEl("g", { class: "sw-rider" }, svg);
  let defs = svg.querySelector("defs");
  if (!defs) defs = svgEl("defs", {}, svg);
  if (!defs.querySelector("#sw-face-clip")) {
    const cp = svgEl("clipPath", { id: "sw-face-clip" }, defs);
    svgEl("circle", { cx: 0, cy: 0, r: 15 }, cp);
  }
  svgEl("circle", { class: "sw-rider-ring", cx: 0, cy: 0, r: 18 }, g);
  svgEl("circle", { cx: 0, cy: 0, r: 15, fill: "#fff" }, g);
  const img = svgEl("image", { x: -15, y: -15, width: 30, height: 30, "clip-path": "url(#sw-face-clip)", preserveAspectRatio: "xMidYMid slice" }, g);
  img.setAttributeNS("http://www.w3.org/1999/xlink", "href", "img/character-face.webp");
  img.setAttribute("href", "img/character-face.webp");
  const t = svgEl("text", { class: "sw-rider-train", x: 13, y: 20 }, g);
  t.textContent = "🚇";
  return g;
}
async function subwayRideScreen(route, fromG, toG) {
  const ui = SUBWAY.ui, v = SUBWAY.view, S = SUBWAY.byId, G = SUBWAY.groups;
  const steps = subwayRouteText(route);
  ui.m.classList.add("riding");
  ui.info.innerHTML = `
    <div class="sw-ride-head">
      <div class="sw-ride-title">🚇 지하철을 타고 이동 중…</div>
      <div class="sw-speed-group" role="group" aria-label="지하철 속도 배율">
        <button type="button" class="sw-speed-btn active" data-swspeed="1" title="보통 속도">X1</button>
        <button type="button" class="sw-speed-btn" data-swspeed="2" title="2배 빠르게">X2</button>
        <button type="button" class="sw-speed-btn" data-swspeed="3" title="3배 빠르게">X3</button>
        <button type="button" class="sw-speed-btn" data-swspeed="4" title="4배 빠르게">X4</button>
      </div>
    </div>
    <div class="sw-now"></div>
    <ol class="sw-steps ride">${steps.map((s) => `<li class="${s.kind}"><i style="background:${subwayLineColor(s.line)}"></i><span>${s.text}</span>${s.sub ? `<small>${s.sub}</small>` : ""}</li>`).join("")}</ol>`;
  let speed = 1;
  const swSpeedBtns = [...ui.info.querySelectorAll(".sw-speed-btn")];
  swSpeedBtns.forEach((btn) => {
    btn.onclick = () => {
      speed = Number(btn.dataset.swspeed) || 1;
      swSpeedBtns.forEach((b) => b.classList.toggle("active", b === btn));
    };
  });
  // 실제로 흐른 시간 × 빠르기로 센다(느린 기기에서 타이머가 밀려도 시간이 늘어나지 않게)
  const wait = async (ms) => {
    let t = 0, last = performance.now();
    while (t < ms) {
      await subwaySleep(40);
      const n = performance.now();
      t += (n - last) * speed;
      last = n;
    }
  };
  const lis = [...ui.info.querySelectorAll(".sw-steps li")];
  const now = ui.info.querySelector(".sw-now");
  const rider = subwayMakeRider(ui.svg);
  const zoomW = Math.max(45, Math.min(110, (ui.svg.clientWidth || 600) / 9));
  const place = (x, y) => {
    v.riderX = x; v.riderY = y;
    const asp = (ui.svg.clientHeight || 400) / (ui.svg.clientWidth || 600);
    v.w = zoomW; v.h = zoomW * asp;
    v.x = x - v.w / 2; v.y = y - v.h / 2;
    subwayApplyView();
  };
  const start = G[S[route.legs[0].fromId].g];
  place(start.x, start.y);
  const legsN = route.legs.length;
  for (let li = 0; li < legsN; li++) {
    const leg = route.legs[li];
    lis[li]?.classList.add("on");
    if (li > 0) lis[li - 1]?.classList.add("done");
    const color = subwayLineColor(leg.line);
    rider.querySelector(".sw-rider-ring").setAttribute("stroke", color);
    if (li === 0) {
      subwayBanner(`🚉 <b>${G[S[leg.fromId].g].name}</b>에서 출발!<br><span class="sw-badge" style="background:${color}">${subwayLineShort(leg.line)}</span> ${leg.toward} 방면`, "start");
      await wait(700);
    } else {
      const prev = route.legs[li - 1];
      const tg = G[S[leg.fromId].g];
      subwayBanner(`🔁 <b>환승!</b> ${tg.name}역<br><span class="sw-badge" style="background:${subwayLineColor(prev.line)}">${subwayLineShort(prev.line)}</span> → <span class="sw-badge" style="background:${color}">${subwayLineShort(leg.line)}</span> 로 갈아타요<br><small>${leg.toward} 방면 · ${leg.stops}정거장</small>`, "transfer");
      tg.el.classList.add("xfer");
      await wait(1100);
    }
    subwayBanner(null);
    const pts = subwayLegPoints(leg);
    // 기본 주행 속도를 기존 대비 2배로 상향
    const segMs = Math.max(130, Math.min(325, 2600 / Math.max(1, pts.length - 1)));
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i], b = pts[i + 1];
      const nextName = G[b.g].name;
      now.innerHTML = `<span class="sw-badge" style="background:${color}">${subwayLineShort(leg.line)}</span> 다음 역은 <b>${nextName}</b>${b.skip ? " (급행이라 그냥 지나가요)" : ""}`;
      let el = 0, last = performance.now();
      while (el < segMs) {
        await new Promise((r) => requestAnimationFrame(r));
        const n = performance.now();
        el += (n - last) * speed;
        last = n;
        const f = Math.min(1, el / segMs);
        const e = f < 0.5 ? 2 * f * f : 1 - Math.pow(-2 * f + 2, 2) / 2;
        place(a.x + (b.x - a.x) * e, a.y + (b.y - a.y) * e);
      }
      if (!b.skip && i < pts.length - 2) await wait(60);
    }
  }
  lis.forEach((l) => l.classList.add("on", "done"));
  now.innerHTML = `🎉 <b>${G[toG].name}</b>역에 도착했어요!`;
  subwayBanner(`🎉 <b>${G[toG].name}</b>역 도착!`, "goal");
  await wait(800);
  subwayBanner(null);
  SUBWAY.groups.forEach((g) => g.el.classList.remove("xfer"));
  rider.remove();
  v.riderX = v.riderY = null;
  ui.m.classList.remove("riding");
}

// ── 롤백 / 구버전 호환 스위치 (?legacySubway=1 또는 localStorage.roymaker_legacy_subway="1") ──
function subwayUseLegacyMode() {
  try {
    if (new URLSearchParams(location.search).get("legacySubway") === "1") return true;
    if (localStorage.getItem("roymaker_legacy_subway") === "1") return true;
  } catch (_) {}
  return false;
}
window.setLegacySubwayMode = function setLegacySubwayMode(on) {
  try {
    if (on) localStorage.setItem("roymaker_legacy_subway", "1");
    else localStorage.removeItem("roymaker_legacy_subway");
  } catch (_) {}
  window.show3DToast?.(on ? "🚇 지하철 시스템을 기존(빠른 이동 전용) 모드로 되돌렸어요." : "🚇 지하철 일반 이동(지하 역사·터널) 모드를 켰어요.", 3200);
};

// ── ☀️ 3D 지상 맵에 실제 선로·승강장이 구현된 지상역 및 지하↔지상 포털 테이블 ──
const SUBWAY_SURFACE_LINES = {
  "3호선": { presetKey: "line3", stations: new Set(["옥수"]) },
  "경의·중앙선": { presetKey: "gj", stations: new Set(["용산", "이촌", "서빙고", "한남", "옥수", "응봉", "왕십리", "청량리"]) },
  "1호선": { presetKey: "line1", stations: new Set(["서울역", "남영", "용산"]) },
  "수인·분당선": { presetKey: "suin", stations: new Set(["왕십리", "청량리"]) },
  "2호선": { presetKey: "line2", stations: new Set(["한양대", "뚝섬", "성수", "건대입구", "구의", "강변", "잠실나루", "용답", "신답", "당산"]) },
  "4호선": { presetKey: "line4", stations: new Set(["동작"]) },
  "7호선": { presetKey: "line7", stations: new Set(["자양"]) },
};
function subwayIsSurfaceStation(line, stationName) {
  const rec = SUBWAY_SURFACE_LINES[line];
  return !!(rec && rec.stations.has(stationName));
}
function subwayGetSurfaceTransferTarget(stationName, line) {
  if (!subwayIsSurfaceStation(line, stationName)) return null;
  const rec = SUBWAY_SURFACE_LINES[line];
  return {
    line,
    presetKey: rec.presetKey,
    stationName: stationName.endsWith("역") ? stationName : `${stationName}역`,
  };
}
function subwayGetSurfacePortal(fromId, toId, dir) {
  const fromSt = SUBWAY.byId[fromId], toSt = SUBWAY.byId[toId];
  if (!fromSt || !toSt || fromSt.line !== toSt.line) return null;
  if (subwayIsSurfaceStation(fromSt.line, fromSt.name)) return null;
  if (!subwayIsSurfaceStation(toSt.line, toSt.name)) return null;
  const rec = SUBWAY_SURFACE_LINES[toSt.line];
  // 3D 지상 코리더에서 어느 방향 끝(터널 출구)으로 진입하는지 지정
  const key = `${toSt.line}:${fromSt.name}->${toSt.name}`;
  const approachMap = {
    "3호선:금호->옥수": { approachFrom: "north", targetStation: "옥수역" },
    "3호선:압구정->옥수": { approachFrom: "south", targetStation: "옥수역" },
    "1호선:시청->서울역": { approachFrom: "north", targetStation: "서울역" },
    "1호선:노량진->용산": { approachFrom: "south", targetStation: "용산역" },
    "경의·중앙선:효창공원앞->용산": { approachFrom: "west", targetStation: "용산역" },
    "경의·중앙선:회기->청량리": { approachFrom: "north", targetStation: "청량리역" },
    "수인·분당선:서울숲->왕십리": { approachFrom: "south", targetStation: "왕십리역" },
    "2호선:왕십리->한양대": { approachFrom: "north", targetStation: "한양대역" },
    "2호선:잠실->잠실나루": { approachFrom: "south", targetStation: "잠실나루역" },
    "2호선:용두->신답": { approachFrom: "north", targetStation: "신답역" },
    "2호선:합정->당산": { approachFrom: "north", targetStation: "당산역" },
    "2호선:영등포구청->당산": { approachFrom: "south", targetStation: "당산역" },
    "4호선:이촌->동작": { approachFrom: "north", targetStation: "동작역" },
    "4호선:총신대입구->동작": { approachFrom: "south", targetStation: "동작역" },
    "7호선:건대입구->자양": { approachFrom: "north", targetStation: "자양역" },
    "7호선:청담->자양": { approachFrom: "south", targetStation: "자양역" },
  };
  const ap = approachMap[key] || { approachFrom: dir === "next" ? "north" : "south", targetStation: toSt.name.endsWith("역") ? toSt.name : `${toSt.name}역` };
  return { line: toSt.line, presetKey: rec.presetKey, ...ap };
}

function subwayLandAtGroup(toG) {
  const exits = subwayExitsOf(toG);
  if (exits.length) {
    const ex = exits[Math.floor(Math.random() * exits.length)];
    window.teleport3DToPlace?.(ex.placeId);
    return `🚇 ${toG.name}역 ${ex.label || "출입구"}로 나왔다!`;
  }
  const r = window.teleport3DToLatLng?.(toG.lat, toG.lon, toG.key, `🚇 ${toG.name}역`);
  return r?.outside
    ? `🗺️ ${toG.name}역은 지도 밖이라 그쪽 끝에 내렸어요 (역까지 약 ${subwayKm(r.offM)}). 🚇 표지판에서 다시 탈 수 있어요`
    : `🚇 ${toG.name}역 근처로 나왔다! 🚇 표지판에서 다시 탈 수 있어요`;
}

// 기존 빠른 이동 흐름 (노선도에서 도착역 선택 → 이로이 얼굴 이동 → 즉시 도착)
async function subwayRunFastTravel(fromGroup, virtual, prePicked = null) {
  const pick = prePicked || await subwayChoose(fromGroup.i, virtual);
  if (!pick || pick.legacy) {
    subwayShow(false);
    return pick?.legacy ? "legacy" : null;
  }
  const fare = typeof SUBWAY_FARE !== "undefined" ? SUBWAY_FARE : 450;
  const toG = SUBWAY.groups[pick.go];
  if (!prePicked) {
    state.character.wallet = Math.max(0, state.character.wallet - fare);
    renderStats(state.character);
  }
  await subwayRideScreen(pick.route, fromGroup.i, pick.go);
  state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + pick.route.minutes);
  const toast = subwayLandAtGroup(toG);
  window.syncNeighborhoodClock?.(state.dayClock);
  subwayShow(false);
  const S = SUBWAY.byId, L = pick.route.legs;
  const how = subwayRouteText(pick.route).map((s) => s.text).join(" → ");
  logLine(`${minutesToClock(state.dayClock)} 🚇 ${how} (요금 ${fare}원 · ${pick.route.minutes}분)`);
  if (typeof diary === "function") diary(`지하철을 타고 ${josa(fromGroup.name, "에서/에서")} ${toG.name}역까지 갔다${L.length > 1 ? ` (${S[L[1].fromId].name}에서 갈아탔다)` : ""}.`);
  window.show3DToast?.(toast, 4200);
  renderStats(state.character);
  saveGame();
  return null;
}

// 일반 이동(지하 공통 역사 + 양방향 열차 도착/탑승 + 터널 주행 + 환승 + 지상 전환) 실행기
let subwaySceneModPromise = null;
function loadSubwaySceneModule() {
  if (!subwaySceneModPromise) {
    subwaySceneModPromise = import("./subway_scene.js?v=20270317a").catch((err) => {
      subwaySceneModPromise = null;
      throw err;
    });
  }
  return subwaySceneModPromise;
}

async function subwayRunUndergroundSession({ startStationId, initialMode = "platform", initialDir = "next", initialNextId = null, startName = "", chargeFare = true }) {
  const fare = typeof SUBWAY_FARE !== "undefined" ? SUBWAY_FARE : 450;
  if (chargeFare) {
    state.character.wallet = Math.max(0, state.character.wallet - fare);
    renderStats(state.character);
  }
  window.__pause3DRender = true;
  let mod;
  try {
    mod = await loadSubwaySceneModule();
  } catch (err) {
    console.warn("subway_scene.js 로드 실패 — 빠른 이동으로 자동 전환합니다", err);
    window.__pause3DRender = false;
    const st = SUBWAY.byId[startStationId];
    const g = st ? SUBWAY.groups[st.g] : null;
    if (g) return subwayRunFastTravel(g, false);
    return null;
  }

  const res = await mod.openUndergroundExperience({
    startStationId,
    initialMode,
    initialDir,
    initialNextId,
    helpers: {
      getStation: (id) => SUBWAY.byId[id] || null,
      getGroup: (gi) => SUBWAY.groups[gi] || null,
      getLineColor: subwayLineColor,
      getLineShort: subwayLineShort,
      getToward: subwayToward,
      getServices: subwayServices,
      getGuide: subwayGuideAdvice,
      clearGuide: () => window.subwaySetGuide(null),
      getHopMin: subwayHopMin,
      getClockText: () => (typeof minutesToClock === "function" ? minutesToClock(state.dayClock) : ""),
      isSurfaceStation: subwayIsSurfaceStation,
      getSurfacePortal: subwayGetSurfacePortal,
      onApproachSurface: (portal) => window.preloadSurfaceTrain?.(portal.presetKey),
      getSurfaceTransferTarget: subwayGetSurfaceTransferTarget,
      onAdvanceClock: (mins) => {
        if (!mins) return;
        state.dayClock = Math.min(BEDTIME_MIN, state.dayClock + mins);
        window.syncNeighborhoodClock?.(state.dayClock);
      },
      openMapViewer: async (fromGi) => {
        await subwayChoose(fromGi, true, { viewOnly: true });
        subwayShow(false);
        // subwayShow(false)가 __pause3DRender를 풀므로 지하 씬 유지 중엔 다시 일시 정지
        window.__pause3DRender = true;
        return null;
      },
    },
  });

  if (!res) return null;
  window.__pause3DRender = false;

  if (res.action === "fast-travel" && res.route && res.toGroupIndex != null) {
    const fg = SUBWAY.groups[res.fromGroupIndex];
    return subwayRunFastTravel(fg, true, { go: res.toGroupIndex, route: res.route });
  }

  if (res.action === "surface-ride") {
    const ok = window.enterSurfaceTrainFromSubway?.(res);
    const routeTxt = (res.visitedStations || []).join(" → ") + (res.toName ? ` → ${res.toName}(지상)` : "");
    logLine(`${minutesToClock(state.dayClock)} 🚇 지하철 지상 진입: ${res.line} ${res.fromName} → ${res.toName}역`);
    renderStats(state.character);
    saveGame();
    if (!ok) {
      // 혹시 3D 지상 선로 매칭에 실패하면 해당 지상역 출구로 안전하게 하차
      const toSt = SUBWAY.byId[res.toStationId];
      const toG = toSt ? SUBWAY.groups[toSt.g] : null;
      if (toG) {
        const t = subwayLandAtGroup(toG);
        window.show3DToast?.(t, 4000);
      }
    }
    return null;
  }

  if (res.action === "surface-transfer") {
    const ok = window.teleport3DToSurfacePlatform?.(res.surfaceTarget);
    if (!ok) {
      const toG = SUBWAY.groups[res.groupIndex];
      if (toG) subwayLandAtGroup(toG);
    }
    window.syncNeighborhoodClock?.(state.dayClock);
    logLine(`${minutesToClock(state.dayClock)} 🔁 ${res.stationName}역 ${res.line} 지상 승강장으로 환승`);
    const gid = SUBWAY.groups[res.groupIndex]?.ids.find((x) => SUBWAY.byId[x].line === res.line), ga = gid && subwayGuideAdvice(gid);
    window.show3DToast?.(ga?.kind === "board" ? `🎯 ${ga.goal}까지: ${ga.text}` : `☀️ ${res.stationName}역 ${res.line} 지상 승강장에 도착했어요! 열차를 기다려 탈 수 있어요`, ga ? 6500 : 4200);
    renderStats(state.character);
    saveGame();
    return null;
  }

  // 기본: 계단으로 지상에 나옴
  const endG = SUBWAY.groups[res.groupIndex];
  const toast = endG ? subwayLandAtGroup(endG) : "🚇 역 밖으로 나왔다!";
  window.syncNeighborhoodClock?.(state.dayClock);
  const pathStr = (res.visitedStations || []).join(" → ");
  if (res.visitedStations && res.visitedStations.length > 1) {
    logLine(`${minutesToClock(state.dayClock)} 🚇 일반 이동: ${pathStr} (${res.totalMinutes || 0}분)`);
    if (typeof diary === "function" && endG) {
      diary(`지하철을 직접 타고 ${josa(startName || res.visitedStations[0], "에서/에서")} ${endG.name}역까지 다녀왔다${res.transfers ? ` (환승 ${res.transfers}회)` : ""}.`);
    }
  }
  window.show3DToast?.(toast, 4000);
  renderStats(state.character);
  saveGame();
  return null;
}

// 지상 3D 열차를 탄 상태로 터널 입구에 진입했을 때 neighborhood3d.js가 호출
window.enterSubwayTunnelFromSurface = async function enterSubwayTunnelFromSurface(info) {
  await SUBWAY.ready;
  if (!info || !state.character || state.worldBusy || state.dayRunning || subwayUseLegacyMode()) return false;
  const fromSt = Object.values(SUBWAY.byId).find((s) => s.line === info.line && s.name === info.fromName);
  const nextSt = Object.values(SUBWAY.byId).find((s) => s.line === info.line && s.name === info.nextName);
  if (!fromSt || !nextSt) return false;
  const dir = fromSt.next.includes(nextSt.id) ? "next" : fromSt.prev.includes(nextSt.id) ? "prev" : null;
  if (!dir) return false;
  state.worldBusy = true;
  try {
    await subwayRunUndergroundSession({
      startStationId: fromSt.id,
      initialMode: "tunnel",
      initialDir: dir,
      initialNextId: nextSt.id,
      startName: fromSt.name,
      chargeFare: false,
    });
    return true;
  } finally {
    if (SUBWAY.ui && !SUBWAY.ui.m.hidden) subwayShow(false);
    window.__pause3DRender = false;
    state.worldBusy = false;
    if (typeof renderHomeHub === "function") renderHomeHub();
  }
};

// main.js on3DRemoteGate가 부른다. "legacy"를 돌려주면 예전 행선지 목록을 이어서 띄운다.
window.openSubwayGate = async function openSubwayGate(placeId) {
  await SUBWAY.ready;
  // "sw:<역 묶음 key>" = 지도에 없는 역에 내렸을 때 세운 임시 입구
  subwayMergePlaceExits();
  const virtual = typeof placeId === "string" && placeId.startsWith("sw:");
  const name = virtual ? null : SUBWAY.gateToName[placeId];
  const fromGroup = virtual ? SUBWAY.groups.find((g) => g.key === placeId.slice(3)) || null : name ? subwayGroupByName(name) : null;
  if (!fromGroup && virtual) return null;
  if (!fromGroup) return "legacy";
  if (!state.character || state.worldBusy || state.dayRunning || window.isErrandActive?.()) return null;
  if (typeof ensureTodayInitialized === "function") ensureTodayInitialized();
  state.worldBusy = true;
  try {
    const lineTxt = fromGroup.lines.map((l) => (/^\d/.test(l) ? l : l.replace("·", ""))).join("·");

    // 롤백(구버전) 플래그가 켜져 있으면 기존 메뉴 그대로 동작
    if (subwayUseLegacyMode()) {
      const enter = await presentChoice("event-panel", `🚇 ${fromGroup.name}역 (${lineTxt})`, [
        { label: "🚇 들어간다", value: true },
        { label: "🚶 그냥 지나간다", value: false },
      ], { body: `${fromGroup.name}역(${lineTxt})에 들어간다.` });
      if (!enter) return null;
      return await subwayRunFastTravel(fromGroup, virtual);
    }

    // 새 메뉴: 일반 이동(지하 역사/열차 체험) vs 빠른 이동(기존 노선도 바로 이동)
    const modePick = await presentChoice("event-panel", `🚇 ${fromGroup.name}역 (${lineTxt})`, [
      { label: "🚇 일반 이동 (지하 승강장·열차 직접 타기)", value: "normal" },
      { label: "⚡ 빠른 이동 (노선도로 바로 이동)", value: "fast" },
      { label: "🚶 그냥 지나간다", value: false },
    ], { body: `${fromGroup.name}역(${lineTxt})에 들어간다. 어떻게 이동할까?` });
    if (!modePick) return null;
    if (modePick === "fast") {
      return await subwayRunFastTravel(fromGroup, virtual);
    }

    // 일반 이동: 출입구의 노선이 정해져 있으면 그 노선으로, 여러 노선이면 승강장 선택
    const fare = typeof SUBWAY_FARE !== "undefined" ? SUBWAY_FARE : 450;
    if ((state.character?.wallet ?? 0) < fare) {
      window.show3DToast?.(`💰 용돈이 모자라요 (지하철 요금 ${fare}원)`, 3200);
      return null;
    }
    const placeMeta = !virtual && Array.isArray(window.__subwayPlaces3D)
      ? window.__subwayPlaces3D.find((p) => p.placeId === placeId)
      : null;
    let startId = null;
    if (placeMeta?.line) {
      const normLine = placeMeta.line.replace("경의중앙선", "경의·중앙선").replace("수인분당선", "수인·분당선");
      startId = fromGroup.ids.find((id) => SUBWAY.byId[id]?.line === normLine) || null;
    }
    if (!startId && fromGroup.lines.length > 1) {
      const lineOpts = fromGroup.lines.map((l) => {
        const surf = subwayGetSurfaceTransferTarget(fromGroup.name, l);
        return {
          label: surf ? `☀️ ${l} (지상 승강장)` : `🚇 ${l} 승강장`,
          value: l,
        };
      });
      lineOpts.push({ label: "🚶 돌아가기", value: null });
      const chosenLine = await presentChoice("event-panel", `🚇 ${fromGroup.name}역 — 어느 노선을 탈까?`, lineOpts);
      if (!chosenLine) return null;
      const surfTarget = subwayGetSurfaceTransferTarget(fromGroup.name, chosenLine);
      if (surfTarget) {
        const ok = window.teleport3DToSurfacePlatform?.(surfTarget);
        if (ok) {
          window.show3DToast?.(`☀️ ${fromGroup.name}역 ${chosenLine} 지상 승강장으로 이동했어요!`, 3600);
          return null;
        }
      }
      startId = fromGroup.ids.find((id) => SUBWAY.byId[id]?.line === chosenLine) || fromGroup.ids[0];
    } else if (!startId) {
      startId = fromGroup.ids[0];
    }

    // 선택한 역 자체가 3D 지상역 단일 노선(예: 응봉역·한남역·남영역·서빙고역)이면 바로 지상 승강장으로!
    const chosenSt = SUBWAY.byId[startId];
    const singleSurf = chosenSt ? subwayGetSurfaceTransferTarget(chosenSt.name, chosenSt.line) : null;
    if (singleSurf && window.teleport3DToSurfacePlatform?.(singleSurf)) {
      window.show3DToast?.(`☀️ ${chosenSt.name}역 ${chosenSt.line} 지상 승강장으로 이동했어요! 열차를 기다려 탈 수 있어요`, 3800);
      return null;
    }

    return await subwayRunUndergroundSession({
      startStationId: startId,
      initialMode: "platform",
      startName: fromGroup.name,
      chargeFare: true,
    });
  } finally {
    if (SUBWAY.ui && !SUBWAY.ui.m.hidden) subwayShow(false);
    window.__pause3DRender = false;
    state.worldBusy = false;
    if (typeof renderHomeHub === "function") renderHomeHub();
  }
};
// 처음 역에 들어갈 때 기다리지 않게, 데이터를 받은 뒤 한가할 때 노선도를 미리 만들어 둔다
SUBWAY.ready.then((ok) => {
  if (!ok) return;
  const pre = () => { try { subwayEnsureUI(); } catch (e) { console.warn("노선도 미리 만들기 실패", e); } };
  if ("requestIdleCallback" in window) requestIdleCallback(pre, { timeout: 4000 });
  else setTimeout(pre, 1500);
});
window.__subway = SUBWAY; // 점검용
