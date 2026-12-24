// ── 🚆 서울 지하철 · KTX 열차 운행 시스템 (neighborhood3d.js에서 사용) ──
// - map_data.js의 RAILWAYS(railPlans)와 railway.js의 역 선로 앵커(RAIL_ANCHORS)를 읽어
//   역 구내(왕십리역·서울역 등)를 통과하는 연속 선로(코리더)로 자동 연결한다.
// - 맵 에디터에서 새 선로를 그리면 별도 설정 없이도 자동으로 서울 지하철·KTX가 달린다.
// - 각 차량은 앞·뒤 대차(bogie) 두 점을 선로 곡선 위에서 따로 샘플링해 곡선과 경사를 부드럽게 따른다.
// - 멀리 있는 열차는 위치 값(s)만 갱신하고 장면에서 빼 두며, 모델 파일도 가까워질 때 처음 받는다.
// - 가까운 칸은 자세한 모델, 먼 칸은 가벼운 모델(Far_i)로 그린다.

import { RAIL_TOP, railSide } from "./railway.js?v=20261225e";

// ── 열차 모델: trains/*.glb (원본 → tools/make_trains.mjs로 줄인 것. models/에 두면 자동 최적화가 칸을 합쳐 버리므로 따로 둔다) ──
//   Car_i(칸) · Car_i_Bogie_Front/Rear(대차) · Coupler_k_Rib_r(연결부 주름막) · Far_i(멀리서 쓰는 가벼운 칸) · extras.layout(편성 치수, m)
const TRAIN_ASSET_VERSION = "20261225e";
// 모델은 실제 크기(m)다. 선로 궤간(2.1)이 실제(1.435)의 약 1.463배라 열차도 똑같이 키워야 바퀴가 레일에 맞는다.
const MODEL_SCALE = 2.1 / 1.435;
const WIRE_H_ABOVE_RAIL = 7.4 - RAIL_TOP; // 전차선 높이(railway.js) — 팬터그래프를 여기에 맞춰 접는다
const PANTO_TOP = 4.98; // 모델 팬터그래프 끝 높이(m)
const LOAD_AHEAD = 260; // 보이기 시작하는 거리보다 이만큼(raw m) 일찍 모델을 받아 둔다
const COARSE = typeof matchMedia === "function" && matchMedia("(pointer: coarse)").matches; // 폰·태블릿
const NEAR_R = COARSE ? 95 : 150; // 이보다 가까운 칸만 자세한 모델(raw m)
const PALETTE_N = 64, PALETTE_WINDOW = 51; // 색상표 그림에서 객실 유리 칸 번호 — 밤에 창문만 켠다

const TRAIN_ACCEL = 4.2; // raw m/s²
const TRAIN_DECEL = 4.8; // raw m/s²

// ── 선로 추출 + 역 구내 자동 관통 + 구간 이어 붙이기 ──
function dist2(a, b) { return Math.hypot(a.x - b.x, a.z - b.z); }

function buildPolylinesAndStitch(railPlans, anchors, places) {
  const placeById = new Map((places || []).map((p) => [p.id, p]));
  const rawSegs = [];

  // 1) railPlans의 각 선로 트랙을 3D 점열(raw 좌표, 레일 윗면 높이)로 꺼낸다
  const anchorHeight = new Map();
  (railPlans || []).forEach(({ plan }) => {
    const { r, L, y, n } = plan;
    if (!L || n < 2) return;
    const nT = L.secs[0]?.off?.length || 0;
    if (L.anchorA) anchorHeight.set(L.anchorA, y[0] + RAIL_TOP);
    if (L.anchorB) anchorHeight.set(L.anchorB, y[n - 1] + RAIL_TOP);
    for (let t = 0; t < nT; t++) {
      const pts = [];
      for (let i = 0; i < n; i++) {
        const [x, z] = railSide(L.line[i], L.secs[i].off[t]);
        pts.push({ x, y: y[i] + RAIL_TOP, z });
      }
      rawSegs.push({
        pts,
        stops: [],
        meta: { railName: r.name || "", trackIdx: t, nTracks: nT, isConnector: (r.name || "").includes("연결") || (r.name || "").includes("경원") },
      });
    }
  });

  // 2) 역(왕십리역·서울역 등)의 남·북 앵커 사이를 역 구내 선로로 자동 연결(+ 정차 지점)
  const byPlace = new Map();
  (anchors || []).forEach((a) => {
    if (!byPlace.has(a.placeId)) byPlace.set(a.placeId, []);
    byPlace.get(a.placeId).push(a);
  });
  byPlace.forEach((list, pid) => {
    if (list.length < 2) return;
    const [A, B] = list;
    const place = placeById.get(pid);
    const stName = place?.name || "역";
    const yA = anchorHeight.get(A);
    const yB = anchorHeight.get(B);
    if (yA == null && yB == null) return;
    const hA = yA ?? yB, hB = yB ?? yA;

    // A → B 축의 수직 방향으로 선로를 정렬해 엇갈림 없이 1:1 짝짓기
    const ax = B.x - A.x, az = B.z - A.z, al = Math.hypot(ax, az) || 1;
    const nx = -az / al, nz = ax / al; // 수직(가로) 축
    const lat = (pt) => (pt[0] - A.x) * nx + (pt[1] - A.z) * nz;
    const ta = A.tracks.map((pt, i) => ({ pt, l: lat(pt), i })).sort((u, v) => u.l - v.l);
    const tb = B.tracks.map((pt, i) => ({ pt, l: lat(pt), i })).sort((u, v) => u.l - v.l);

    const makeBridge = (p0, y0, p1, y1, stopFrac, dwell, isTerminalStub = false) => {
      const dist = Math.hypot(p1[0] - p0[0], p1[1] - p0[1]);
      const steps = Math.max(8, Math.round(dist / 12));
      const pts = [];
      for (let k = 0; k <= steps; k++) {
        const t = k / steps;
        pts.push({ x: p0[0] + (p1[0] - p0[0]) * t, y: y0 + (y1 - y0) * t, z: p0[1] + (p1[1] - p0[1]) * t });
      }
      rawSegs.push({
        pts,
        stops: [{ frac: stopFrac, name: stName, dwell, terminal: isTerminalStub }],
        meta: { railName: `${stName} 구내`, isStation: true, stationName: stName, terminalEnd: isTerminalStub },
      });
    };

    if (A.routes?.length) {
      // 역 모델의 레일을 따라간다 — 곧게 이으면 굽은 승강장을 뚫고 지나간다
      A.routes.forEach((r) => {
        const P = r.path, end = r.to === null, cum = [0];
        for (let i = 1; i < P.length; i++) cum.push(cum[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
        const total = cum[cum.length - 1], yEnd = end ? hA : hB, pts = [];
        // 점 사이를 6m쯤으로 나눈다(대차 방향이 부드럽게 바뀌게)
        for (let i = 0; i < P.length - 1; i++) {
          const m = Math.max(1, Math.round((cum[i + 1] - cum[i]) / 6));
          for (let k = i ? 1 : 0; k <= m; k++) { const t = k / m, s = cum[i] + (cum[i + 1] - cum[i]) * t; pts.push({ x: P[i][0] + (P[i + 1][0] - P[i][0]) * t, y: hA + ((yEnd - hA) * s) / total, z: P[i][1] + (P[i + 1][1] - P[i][1]) * t }); }
        }
        rawSegs.push({
          pts,
          // 끝나는 선로는 가장 긴 편성(약 285m)이 다 들어가고 조금 남는 자리에 선다
          stops: [{ frac: end ? Math.max(0.5, 1 - 185 / total) : 0.5, name: stName, dwell: end ? 10 : 7.5, terminal: end }],
          meta: { railName: `${stName} 구내`, isStation: true, stationName: stName, terminalEnd: end },
        });
      });
    } else if (ta.length === tb.length) {
      for (let i = 0; i < ta.length; i++) {
        makeBridge(ta[i].pt, hA, tb[i].pt, hB, 0.5, 7.5, false);
      }
    } else {
      // 서울역처럼 남쪽 6선 ↔ 북쪽 3선: 작은 쪽을 가장 가까운 가로 위치에 1:1 직결, 나머지는 역 승강장 종착 선로로
      const small = ta.length < tb.length ? ta : tb;
      const big = ta.length < tb.length ? tb : ta;
      const smallY = ta.length < tb.length ? hA : hB;
      const bigY = ta.length < tb.length ? hB : hA;
      const usedBig = new Set();
      small.forEach((sObj) => {
        let bestJ = -1, bestD = Infinity;
        big.forEach((bObj, j) => {
          if (usedBig.has(j)) return;
          const d = Math.abs(bObj.l - sObj.l);
          if (d < bestD) { bestD = d; bestJ = j; }
        });
        if (bestJ >= 0) {
          usedBig.add(bestJ);
          makeBridge(big[bestJ].pt, bigY, sObj.pt, smallY, 0.48, 8.5, false);
        }
      });
      // 종착 승강장 선로(예: 서울역 KTX 시종착 홈) — 앵커에서 역 중심 방향으로 56%까지 들어와 정차·출발
      const smallMid = [small.reduce((s, o) => s + o.pt[0], 0) / small.length, small.reduce((s, o) => s + o.pt[1], 0) / small.length];
      const bigMid = [big.reduce((s, o) => s + o.pt[0], 0) / big.length, big.reduce((s, o) => s + o.pt[1], 0) / big.length];
      const vx = smallMid[0] - bigMid[0], vz = smallMid[1] - bigMid[1];
      big.forEach((bObj, j) => {
        if (usedBig.has(j)) return;
        const pEnd = [bObj.pt[0] + vx * 0.56, bObj.pt[1] + vz * 0.56];
        const yEnd = bigY + (smallY - bigY) * 0.56;
        makeBridge(bObj.pt, bigY, pEnd, yEnd, 0.78, 10.0, true);
      });
    }
  });

  // 3) 끝점이 맞닿고 방향이 이어지는 선로 조각들을 하나의 긴 코리더로 이어 붙인다
  const segs = rawSegs.map((s) => {
    const cum = [0];
    for (let i = 1; i < s.pts.length; i++) cum.push(cum[i - 1] + dist2(s.pts[i - 1], s.pts[i]));
    const len = cum[cum.length - 1];
    return {
      pts: s.pts,
      stops: s.stops.map((st) => ({ s: st.frac * len, name: st.name, dwell: st.dwell, terminal: !!st.terminal })),
      names: new Set(s.meta.railName ? [s.meta.railName] : []),
      stations: new Set(s.meta.stationName ? [s.meta.stationName] : []),
      termStart: false,
      termEnd: !!s.meta.terminalEnd,
      meta: s.meta,
      len,
    };
  });

  const endTangent = (pts, atEnd) => {
    const n = pts.length;
    const a = atEnd ? pts[Math.max(0, n - 3)] : pts[Math.min(n - 1, 2)];
    const b = atEnd ? pts[n - 1] : pts[0];
    const l = Math.hypot(b.x - a.x, b.z - a.z) || 1;
    return [(b.x - a.x) / l, (b.z - a.z) / l];
  };

  const reverseSeg = (seg) => {
    seg.pts.reverse();
    seg.stops.forEach((st) => { st.s = seg.len - st.s; });
    seg.stops.reverse();
    const tmp = seg.termStart;
    seg.termStart = seg.termEnd;
    seg.termEnd = tmp;
  };

  const JOIN_TOL = 6.5; // raw m
  let merged = true;
  while (merged) {
    merged = false;
    outer: for (let i = 0; i < segs.length; i++) {
      for (let j = i + 1; j < segs.length; j++) {
        const A = segs[i], B = segs[j];
        const combos = [
          { aEnd: true, bEnd: false, pA: A.pts[A.pts.length - 1], pB: B.pts[0] },
          { aEnd: true, bEnd: true, pA: A.pts[A.pts.length - 1], pB: B.pts[B.pts.length - 1] },
          { aEnd: false, bEnd: false, pA: A.pts[0], pB: B.pts[0] },
          { aEnd: false, bEnd: true, pA: A.pts[0], pB: B.pts[B.pts.length - 1] },
        ];
        let best = null;
        for (const c of combos) {
          const d = dist2(c.pA, c.pB);
          if (d > JOIN_TOL) continue;
          const tA = endTangent(A.pts, c.aEnd);
          const tB = endTangent(B.pts, c.bEnd);
          // 서로 마주 보며 이어져야 하므로 바깥쪽 법선끼리 반대(dot < -0.65)
          const dot = tA[0] * tB[0] + tA[1] * tB[1];
          if (dot < -0.62 && (!best || d < best.d)) best = { ...c, d };
        }
        if (!best) continue;
        if (!best.aEnd) reverseSeg(A);
        if (best.bEnd) reverseSeg(B);
        // 이음매 높이 차이를 양쪽 ±28m에 걸쳐 부드럽게 맞춘다
        const yA = A.pts[A.pts.length - 1].y, yB = B.pts[0].y, dy = yB - yA;
        if (Math.abs(dy) > 0.01) {
          const midY = (yA + yB) * 0.5;
          let acc = 0;
          for (let k = A.pts.length - 1; k >= 0 && acc < 32; k--) {
            if (k < A.pts.length - 1) acc += dist2(A.pts[k], A.pts[k + 1]);
            const w = Math.max(0, 1 - acc / 32);
            A.pts[k].y += (midY - yA) * (w * w * (3 - 2 * w));
          }
          acc = 0;
          for (let k = 0; k < B.pts.length && acc < 32; k++) {
            if (k > 0) acc += dist2(B.pts[k - 1], B.pts[k]);
            const w = Math.max(0, 1 - acc / 32);
            B.pts[k].y += (midY - yB) * (w * w * (3 - 2 * w));
          }
        }
        const offsetS = A.len;
        const dropFirst = dist2(A.pts[A.pts.length - 1], B.pts[0]) < 1.5 ? 1 : 0;
        for (let k = dropFirst; k < B.pts.length; k++) A.pts.push(B.pts[k]);
        B.stops.forEach((st) => A.stops.push({ s: offsetS + st.s, name: st.name, dwell: st.dwell, terminal: st.terminal }));
        B.names.forEach((nm) => A.names.add(nm));
        B.stations.forEach((nm) => A.stations.add(nm));
        A.termEnd = B.termEnd;
        let total = 0;
        for (let k = 1; k < A.pts.length; k++) total += dist2(A.pts[k - 1], A.pts[k]);
        A.len = total;
        segs.splice(j, 1);
        merged = true;
        break outer;
      }
    }
  }

  // 최종 누적 거리 배열(cum) 계산
  return segs
    .filter((s) => s.len >= 120 && s.pts.length >= 2)
    .map((s, id) => {
      const cum = [0];
      for (let i = 1; i < s.pts.length; i++) cum.push(cum[i - 1] + dist2(s.pts[i - 1], s.pts[i]));
      const total = cum[cum.length - 1];
      s.stops.sort((a, b) => a.s - b.s);
      return { id, pts: s.pts, cum, total, stops: s.stops, names: [...s.names], stations: [...s.stations], termStart: s.termStart, termEnd: s.termEnd };
    });
}

// 코리더 위 s(raw m) 자리의 3D 좌표(raw) — 양 끝 바깥은 접선 방향으로 자연스럽게 연장
function sampleCorridor(cor, s, out) {
  const { pts, cum, total } = cor;
  const n = pts.length;
  if (s <= 0) {
    const p0 = pts[0], p1 = pts[1], l = Math.max(1e-5, cum[1] - cum[0]);
    const t = s / l;
    out.x = p0.x + (p1.x - p0.x) * t;
    out.y = p0.y + (p1.y - p0.y) * t;
    out.z = p0.z + (p1.z - p0.z) * t;
    return out;
  }
  if (s >= total) {
    const p0 = pts[n - 2], p1 = pts[n - 1], l = Math.max(1e-5, cum[n - 1] - cum[n - 2]);
    const t = (s - total) / l;
    out.x = p1.x + (p1.x - p0.x) * t;
    out.y = p1.y + (p1.y - p0.y) * t;
    out.z = p1.z + (p1.z - p0.z) * t;
    return out;
  }
  // 이진 탐색으로 구간 찾기
  let lo = 0, hi = n - 2;
  while (lo < hi) {
    const mid = (lo + hi) >> 1;
    if (cum[mid + 1] < s) lo = mid + 1;
    else hi = mid;
  }
  const segL = Math.max(1e-5, cum[lo + 1] - cum[lo]);
  const t = (s - cum[lo]) / segL;
  const a = pts[lo], b = pts[lo + 1];
  out.x = a.x + (b.x - a.x) * t;
  out.y = a.y + (b.y - a.y) * t;
  out.z = a.z + (b.z - a.z) * t;
  return out;
}

// ── 열차 종류 ── ends/mids = [앞대차, 뒷대차, 앞 끝, 뒤 끝](칸 가운데에서 m). 모델을 받기 전에도 길이를 알아야 해서 GLB의 layout과 같은 값을 적어 둔다
const EMU = [6.9, -6.9, 10, 10];
const TRAIN_PRESETS = {
  ktx: { key: "ktx", label: "KTX-산천", cars: 10, ends: [5.54, -7.885, 11.075, 11.075], mids: [6.34, -6.34, 9, 9], gap: 0.7, pantoBase: 3.6 },
  itx: { key: "itx", label: "ITX-청춘", cars: 8, ends: EMU, mids: EMU, gap: 0.52, pantoBase: 3.72 },
  gj: { key: "gj", label: "경의중앙선", cars: 6, ends: EMU, mids: EMU, gap: 0.52, pantoBase: 3.8 },
  suin: { key: "suin", label: "수인분당선", cars: 6, ends: EMU, mids: EMU, gap: 0.52, pantoBase: 3.8 },
};
const CRUISE = { ktx: 35, itx: 35, gj: 23, suin: 22 }; // raw m/s — 같은 선로를 쓰는 KTX·ITX는 서로 따라잡지 않게 같은 속도
// 편성 → 칸마다 편성 가운데에서의 거리(at)와 치수(raw m)
function makeConsist(p) {
  const S = MODEL_SCALE, cars = [];
  let s = 0;
  for (let i = 0; i < p.cars; i++) {
    const end = i === 0 || i === p.cars - 1;
    let [bf, br, front, rear] = end ? p.ends : p.mids;
    if (i === p.cars - 1) [bf, br, front, rear] = [-br, -bf, rear, front]; // 맨 뒤 칸은 180° 돌아 있다
    if (i) s += cars[i - 1].rear + p.gap + front;
    cars.push({ at: s, bf, br, front, rear });
  }
  const last = cars[cars.length - 1], total = cars[0].front + last.at + last.rear, mid = total / 2 - cars[0].front;
  return { totalLen: total * S, cars: cars.map((c) => ({ at: (mid - c.at) * S, bf: c.bf * S, br: c.br * S, front: c.front * S, rear: c.rear * S })) };
}

// ── 메인 API: 열차 시스템 생성 ──
export function createTrainSystem({ THREE, scene, worldScale: W, railPlans, anchors, places, gltfLoader }) {
  const corridors = buildPolylinesAndStitch(railPlans, anchors, places);
  if (!corridors.length || !gltfLoader) return { corridors, trains: [], update() {}, setNight() {} };

  const trains = [];
  const rootGroup = new THREE.Group();
  rootGroup.name = "서울_열차시스템";
  scene.add(rootGroup);

  // ── 모델 받기: 열차가 가까워질 때 종류마다 한 번만 받는다(그 전에는 용량도 메모리도 안 쓴다) ──
  const models = {};
  let nightAmt = 0, windowTex = null;
  function getWindowTex() {
    if (windowTex) return windowTex;
    const c = document.createElement("canvas");
    c.width = PALETTE_N; c.height = 1;
    const g = c.getContext("2d");
    g.fillStyle = "#000"; g.fillRect(0, 0, PALETTE_N, 1);
    g.fillStyle = "#ffe2a4"; g.fillRect(PALETTE_WINDOW, 0, 1, 1);
    windowTex = new THREE.CanvasTexture(c);
    windowTex.colorSpace = THREE.SRGBColorSpace;
    windowTex.magFilter = windowTex.minFilter = THREE.NearestFilter;
    windowTex.generateMipmaps = false;
    return windowTex;
  }
  function applyNight(m) {
    const { Parts_Palette: pal, Lamp_Head_On: head, Lamp_Tail_On: tail, LED_Destination: led } = m.mats;
    if (pal) pal.emissiveIntensity = nightAmt * 0.95;
    if (head) head.emissiveIntensity = 1.6 + nightAmt * 2.2;
    if (tail) tail.emissiveIntensity = 1.0 + nightAmt * 1.2;
    if (led) led.emissiveIntensity = 1.1 + nightAmt * 0.6;
  }
  function loadModel(p) {
    if (models[p.key]) return models[p.key];
    const m = (models[p.key] = { ready: false, mats: {} });
    gltfLoader.loadAsync(`trains/${p.key}.glb?v=${TRAIN_ASSET_VERSION}`).then((gltf) => {
      const by = (n) => gltf.scene.getObjectByName(n);
      m.near = []; m.far = []; m.ribs = [];
      for (let i = 0; i < p.cars; i++) {
        m.near.push(by(`Car_${i}`)); m.far.push(by(`Far_${i}`));
        if (i) m.ribs.push([0, 1, 2].map((r) => by(`Coupler_${i - 1}_Rib_${r}`)));
      }
      if ([...m.near, ...m.far, ...m.ribs.flat()].some((o) => !o)) throw new Error("칸 구조가 다른 GLB");
      m.ribY = m.ribs[0][0].position.y;
      const k = (WIRE_H_ABOVE_RAIL / MODEL_SCALE - p.pantoBase) / (PANTO_TOP - p.pantoBase);
      gltf.scene.traverse((o) => {
        if (/^Car_\d+_Pantograph$/.test(o.name)) { o.scale.y = k; o.position.y = p.pantoBase * (1 - k); o.updateMatrix(); }
        if (!o.isMesh) return;
        const mat = o.material;
        m.mats[mat.name] = mat;
        o.receiveShadow = false; // 제 그림자가 지붕에 얼룩지지 않게
        o.castShadow = false;
      });
      m.near.forEach((c) => c.traverse((o) => { if (o.isMesh && /^(Body_Stainless|Parts_Palette|Nose_Paint)$/.test(o.material.name)) o.castShadow = true; }));
      const { Parts_Palette: pal, Decals: dec } = m.mats;
      if (pal) { pal.emissive.set(0xffffff); pal.emissiveMap = getWindowTex(); pal.needsUpdate = true; }
      if (dec) { dec.polygonOffset = true; dec.polygonOffsetFactor = -2; dec.polygonOffsetUnits = -2; }
      applyNight(m);
      m.ready = true;
    }).catch((err) => console.warn(`열차 모델을 못 불러왔어요(${p.label})`, err));
    return m;
  }
  function setNight(v) { nightAmt = Math.max(0, Math.min(1, v || 0)); Object.values(models).forEach(applyNight); }

  // 칸 하나를 복제한다. 안쪽 부품은 움직이지 않으니 위치 계산을 고정한다
  function cloneCar(src) {
    const o = src.clone(true);
    o.traverse((c) => { c.updateMatrix(); c.matrixAutoUpdate = false; });
    o.matrixAutoUpdate = true;
    o.position.set(0, 0, 0);
    o.scale.setScalar(W * MODEL_SCALE);
    o.rotation.order = "YXZ";
    return o;
  }
  // 앞뒤가 바뀌어 달릴 때(dir -1)는 앞 칸의 전조등·후미등을 서로 바꾼다
  function syncLamps(tr, obj, i) {
    if (i !== 0 && i !== tr.preset.cars - 1) return;
    const lead = (i === 0) === tr.dir > 0, M = models[tr.preset.key].mats;
    obj.traverse((o) => {
      const n = o.isMesh ? o.material.name : "";
      if (n.startsWith("Lamp_Head")) o.material = M[lead ? "Lamp_Head_On" : "Lamp_Head_Off"];
      else if (n.startsWith("Lamp_Tail")) o.material = M[lead ? "Lamp_Tail_Off" : "Lamp_Tail_On"];
    });
  }
  function syncLampDirection(tr) { tr.slots.forEach((c, i) => { if (c.near) syncLamps(tr, c.near, i); if (c.far) syncLamps(tr, c.far, i); }); }

  function spawnTrain(cor, preset, { dir = 1, startS = 0, mode = "loop" }) {
    const { totalLen, cars } = makeConsist(preset);
    trains.push({
      cor, preset,
      dir, // +1 또는 -1 (코리더 s 증가/감소 방향)
      s: startS, // 편성 전체 가운데 위치
      cruise: CRUISE[preset.key], speed: CRUISE[preset.key] * 0.7, dwell: 0, lastStopIdx: -1,
      mode, // "loop" (끝 지나면 반대편 끝에서 재진입) | "shuttle" (끝에서 회차)
      totalLen, visible: false,
      slots: cars.map((c) => ({ ...c, near: null, far: null, ribs: null, isNear: false, shown: null })),
    });
  }

  // ── 선로 성격에 맞게 배치 ──
  // 1) 왕십리~서울역 복복선(길이 > 3000m): 바깥쪽 2선 = 경의중앙선, 안쪽 2선 = KTX-산천 · ITX-청춘
  const longCors = corridors.filter((c) => c.total > 3000);
  const shortCors = corridors.filter((c) => c.total <= 3000);
  const midPt = (c) => c.pts[c.pts.length >> 1];
  longCors.sort((a, b) => midPt(a).x + midPt(a).z - (midPt(b).x + midPt(b).z));
  longCors.forEach((cor, idx) => {
    const isInner = longCors.length >= 4 && (idx === 1 || idx === 2);
    // 종착 승강장으로 끝나는 선로는 승강장에서 출발하는 방향으로 운행해 건물 벽을 뚫지 않게 한다
    const dir = cor.termEnd ? -1 : cor.termStart ? 1 : (idx % 2 === 0 ? 1 : -1);
    const kinds = isInner ? [TRAIN_PRESETS.ktx, TRAIN_PRESETS.itx] : [TRAIN_PRESETS.gj];
    const count = 4;
    for (let k = 0; k < count; k++) {
      const frac = ((k + (idx * 0.19)) % count) / count;
      spawnTrain(cor, kinds[k % kinds.length], { dir, startS: Math.max(120, Math.min(cor.total - 140, frac * cor.total)) });
    }
  });
  // 2) 역 구내 전용선과 맵 에디터로 새로 그린 선로: 왕십리역 = 수인분당선 · 경의중앙선, 서울역 = KTX-산천
  let wang = 0;
  shortCors.forEach((cor, idx) => {
    if (!cor.stops.length && cor.names.some((n) => /역 [남북]쪽 선로$/.test(n))) return; // 역 안으로 이어지지 않는 선로 도막
    const at = (st) => [...cor.stations, ...cor.names].some((n) => n.includes(st));
    const { ktx, itx, gj, suin } = TRAIN_PRESETS;
    let preset = at("왕십리") ? [suin, gj][wang++ % 2] : at("서울역") ? ktx : [gj, itx, suin, ktx][idx % 4];
    if (makeConsist(preset).totalLen * 1.1 > cor.total) preset = suin; // 짧은 선로에는 짧은 편성만
    if (makeConsist(preset).totalLen > cor.total) return;
    spawnTrain(cor, preset, {
      dir: idx % 2 === 0 ? 1 : -1,
      startS: Math.max(80, Math.min(cor.total - 80, cor.total * (0.28 + (idx % 3) * 0.22))),
      mode: cor.total < 2400 ? "shuttle" : "loop", // 짧은 시종착/단독 선로는 양 끝에서 부드럽게 회차
    });
  });

  const pMid = { x: 0, y: 0, z: 0 };
  const pF = { x: 0, y: 0, z: 0 };
  const pR = { x: 0, y: 0, z: 0 };

  function update(dt, focusWorldX, focusWorldZ, viewRangeRaw = 700) {
    if (!dt || dt <= 0) return;
    const fx = focusWorldX / W, fz = focusWorldZ / W;
    const visR = Math.max(580, viewRangeRaw + 260);

    for (const tr of trains) {
      const { cor, preset } = tr;
      const margin = tr.totalLen * 0.55;

      // 1) 정차 중이면 카운트다운 후 출발
      if (tr.dwell > 0) {
        tr.dwell -= dt;
        tr.speed = 0;
        if (tr.dwell < 0) tr.dwell = 0;
      } else {
        // 다음 정차역(또는 회차 끝점)까지 거리를 계산해 부드럽게 감속한다
        let targetSpeed = tr.cruise;
        let stopTriggerIdx = -1;
        let turnTrigger = false;

        // 정차역 확인
        for (let si = 0; si < cor.stops.length; si++) {
          if (si === tr.lastStopIdx) continue;
          const st = cor.stops[si];
          const dist = (st.s - tr.s) * tr.dir;
          if (dist > -2 && dist < 260) {
            if (dist <= 2.2) {
              tr.s = st.s;
              tr.speed = 0;
              tr.dwell = st.dwell || 7.5;
              tr.lastStopIdx = si;
              stopTriggerIdx = si;
              break;
            }
            const vStop = Math.sqrt(2 * TRAIN_DECEL * Math.max(0.5, dist));
            targetSpeed = Math.min(targetSpeed, vStop);
          }
        }

        // 회차 모드(shuttle) 끝점 감속
        if (stopTriggerIdx < 0 && tr.mode === "shuttle") {
          const endS = tr.dir > 0 ? Math.max(margin, cor.total - margin) : Math.min(cor.total - margin, margin);
          const distEnd = (endS - tr.s) * tr.dir;
          if (distEnd <= 2.5) {
            tr.s = endS;
            tr.speed = 0;
            tr.dir = -tr.dir;
            tr.dwell = 5.0;
            tr.lastStopIdx = -1;
            syncLampDirection(tr);
            turnTrigger = true;
          } else if (distEnd < 240) {
            targetSpeed = Math.min(targetSpeed, Math.sqrt(2 * TRAIN_DECEL * Math.max(0.5, distEnd)));
          }
        }

        if (stopTriggerIdx < 0 && !turnTrigger) {
          const dv = targetSpeed - tr.speed;
          const maxDv = (dv >= 0 ? TRAIN_ACCEL : TRAIN_DECEL) * dt;
          tr.speed = Math.max(0, tr.speed + Math.max(-maxDv, Math.min(maxDv, dv)));
          tr.s += tr.dir * tr.speed * dt;

          // 지나친 역 기억 해제 (멀어지면 다음 순환 때 다시 정차)
          if (tr.lastStopIdx >= 0) {
            const prevStop = cor.stops[tr.lastStopIdx];
            if (!prevStop || Math.abs(tr.s - prevStop.s) > 40) tr.lastStopIdx = -1;
          }

          // 루프 모드: 선로 바깥으로 완전히 빠져나가면 반대편 끝(종착역이면 승강장)에서 자연스럽게 재출발
          if (tr.mode === "loop") {
            if (tr.dir > 0 && tr.s > cor.total + margin) {
              const termStop = cor.termStart ? cor.stops.find((st) => st.terminal) : null;
              if (termStop) {
                tr.s = termStop.s;
                tr.speed = 0;
                tr.dwell = 6.5;
                tr.lastStopIdx = cor.stops.indexOf(termStop);
              } else {
                tr.s = -margin;
                tr.lastStopIdx = -1;
              }
            } else if (tr.dir < 0 && tr.s < -margin) {
              const termStop = cor.termEnd ? [...cor.stops].reverse().find((st) => st.terminal) : null;
              if (termStop) {
                tr.s = termStop.s;
                tr.speed = 0;
                tr.dwell = 6.5;
                tr.lastStopIdx = cor.stops.indexOf(termStop);
              } else {
                tr.s = cor.total + margin;
                tr.lastStopIdx = -1;
              }
            }
          }
        }
      }

      // 2) 시야 거리 컬링 — 플레이어 근처에 있는 열차만 차량별 곡선 자세를 계산해 그린다
      sampleCorridor(cor, Math.max(0, Math.min(cor.total, tr.s)), pMid);
      const dxC = pMid.x - fx, dzC = pMid.z - fz;
      // 편성이 길어서 가운데가 멀어도 끝은 가까울 수 있다
      const dist = Math.hypot(dxC, dzC) - tr.totalLen * 0.5;
      if (dist < visR + LOAD_AHEAD) loadModel(preset);
      const model = models[preset.key];
      const show = dist <= visR && model?.ready;
      if (!show) {
        if (tr.visible) tr.slots.forEach(hideSlot);
        tr.visible = false;
        continue;
      }
      tr.visible = true;
      tr.slots.forEach((c, i) => {
        const carS = tr.s + c.at;
        // 선로 양 끝 바깥에 완전히 나가 있는 칸은 숨긴다
        if (carS < -c.front * 1.1 || carS > cor.total + c.front * 1.1) { hideSlot(c); return; }
        sampleCorridor(cor, carS + c.bf, pF);
        sampleCorridor(cor, carS + c.br, pR);
        const t = c.bf / (c.bf - c.br), x = pF.x + (pR.x - pF.x) * t, y = pF.y + (pR.y - pF.y) * t, z = pF.z + (pR.z - pF.z) * t;
        const d = Math.hypot(x - fx, z - fz);
        if (d > visR) { hideSlot(c); return; }
        c.isNear = d < NEAR_R * (c.isNear ? 1.15 : 1);
        const kind = c.isNear ? "near" : "far";
        if (!c[kind]) { c[kind] = cloneCar(model[kind][i]); syncLamps(tr, c[kind], i); }
        const o = c[kind];
        if (c.shown !== o) { if (c.shown) rootGroup.remove(c.shown); rootGroup.add(o); c.shown = o; }
        const yaw = Math.atan2(pF.x - pR.x, pF.z - pR.z);
        o.position.set(x * W, y * W, z * W);
        o.rotation.y = yaw;
        o.rotation.x = -Math.atan2(pF.y - pR.y, Math.hypot(pF.x - pR.x, pF.z - pR.z) || 1e-5);
        o.updateMatrix();
        if (c.isNear) {
          c.bogies ||= ["Front", "Rear"].map((n) => o.getObjectByName(`Car_${i}_Bogie_${n}`));
          turnBogie(c.bogies[0], cor, carS + c.bf, yaw);
          turnBogie(c.bogies[1], cor, carS + c.br, yaw);
        }
      });
      // 연결부 주름막: 두 칸이 모두 보이면 그 사이를 이어 준다
      for (let k = 1; k < tr.slots.length; k++) {
        const a = tr.slots[k - 1], b = tr.slots[k];
        if (!a.shown || !b.shown) { hideRibs(b); continue; }
        if (!b.ribs) b.ribs = model.ribs[k - 1].map(cloneCar);
        if (!b.ribsOn) { b.ribs.forEach((r) => rootGroup.add(r)); b.ribsOn = true; }
        vA.set(0, model.ribY, -a.rear / MODEL_SCALE).applyMatrix4(a.shown.matrix);
        vB.set(0, model.ribY, b.front / MODEL_SCALE).applyMatrix4(b.shown.matrix);
        b.ribs.forEach((r, i) => {
          const t = (i + 0.5) / b.ribs.length;
          r.position.lerpVectors(vA, vB, t);
          r.quaternion.slerpQuaternions(a.shown.quaternion, b.shown.quaternion, t);
        });
      }
    }
  }
  const vA = new THREE.Vector3(), vB = new THREE.Vector3(), q0 = { x: 0, y: 0, z: 0 }, q1 = { x: 0, y: 0, z: 0 };
  function hideRibs(c) { if (c.ribsOn) { c.ribs.forEach((r) => rootGroup.remove(r)); c.ribsOn = false; } }
  function hideSlot(c) { if (c.shown) { rootGroup.remove(c.shown); c.shown = null; } hideRibs(c); }
  function turnBogie(b, cor, s, yaw) {
    sampleCorridor(cor, s + 2.5, q0);
    sampleCorridor(cor, s - 2.5, q1);
    b.rotation.y = Math.atan2(q0.x - q1.x, q0.z - q1.z) - yaw;
    b.updateMatrix();
  }

  return { corridors, trains, update, setNight, models };
}
