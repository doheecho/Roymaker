// ── 맵 에디터 고속 Canvas 2D 뷰포트 렌더러 + 공간 격자 + 히트 테스트 ──
// 16만 개에 달하던 라이브 SVG DOM을 화면 크기 <canvas> 1장 + 선택/편집 핸들 전용 경량 SVG로 분리한다.
// 화면 안에 보이는 영역(뷰포트)의 객체만 공간 격자에서 꺼내 60fps로 그리며,
// 스카이뷰(530+ 장)도 화면에 들어온 건물만 지연 로드해 초기 로딩과 메모리를 대폭 줄인다.

const GRID_CELL_PX = 420; // 지도 px (~140m raw)
const gridKey = (ix, iz) => ix * 100003 + iz;

class SpatialGrid {
  constructor(cell = GRID_CELL_PX) {
    this.cell = cell;
    this.map = new Map();
    this.stamp = 0;
  }
  clear() {
    this.map.clear();
  }
  add(item, x0, y0, x1, y1) {
    const c = this.cell;
    const ix0 = Math.floor(x0 / c), ix1 = Math.floor(x1 / c);
    const iy0 = Math.floor(y0 / c), iy1 = Math.floor(y1 / c);
    for (let ix = ix0; ix <= ix1; ix++) {
      for (let iy = iy0; iy <= iy1; iy++) {
        const k = gridKey(ix, iy);
        let list = this.map.get(k);
        if (!list) this.map.set(k, (list = []));
        list.push(item);
      }
    }
  }
  remove(item, x0, y0, x1, y1) {
    const c = this.cell;
    const ix0 = Math.floor(x0 / c), ix1 = Math.floor(x1 / c);
    const iy0 = Math.floor(y0 / c), iy1 = Math.floor(y1 / c);
    for (let ix = ix0; ix <= ix1; ix++) {
      for (let iy = iy0; iy <= iy1; iy++) {
        const k = gridKey(ix, iy);
        const list = this.map.get(k);
        if (!list) continue;
        const idx = list.indexOf(item);
        if (idx !== -1) {
          const last = list.length - 1;
          if (idx !== last) list[idx] = list[last];
          list.pop();
        }
      }
    }
  }
  update(item, oldBox, newBox) {
    if (!oldBox) {
      this.add(item, newBox[0], newBox[1], newBox[2], newBox[3]);
      return;
    }
    const c = this.cell;
    const oix0 = Math.floor(oldBox[0] / c), oix1 = Math.floor(oldBox[2] / c);
    const oiy0 = Math.floor(oldBox[1] / c), oiy1 = Math.floor(oldBox[3] / c);
    const nix0 = Math.floor(newBox[0] / c), nix1 = Math.floor(newBox[2] / c);
    const niy0 = Math.floor(newBox[1] / c), niy1 = Math.floor(newBox[3] / c);
    if (oix0 === nix0 && oix1 === nix1 && oiy0 === niy0 && oiy1 === niy1) return;
    this.remove(item, oldBox[0], oldBox[1], oldBox[2], oldBox[3]);
    this.add(item, newBox[0], newBox[1], newBox[2], newBox[3]);
  }
  queryRect(x0, y0, x1, y1, out = []) {
    out.length = 0;
    const c = this.cell;
    const ix0 = Math.floor(x0 / c), ix1 = Math.floor(x1 / c);
    const iy0 = Math.floor(y0 / c), iy1 = Math.floor(y1 / c);
    const st = ++this.stamp;
    for (let ix = ix0; ix <= ix1; ix++) {
      for (let iy = iy0; iy <= iy1; iy++) {
        const list = this.map.get(gridKey(ix, iy));
        if (!list) continue;
        for (let i = 0; i < list.length; i++) {
          const item = list[i];
          if (item._qStamp === st) continue;
          item._qStamp = st;
          const b = item._box;
          if (b && (b[2] < x0 || b[0] > x1 || b[3] < y0 || b[1] > y1)) continue;
          out.push(item);
        }
      }
    }
    return out;
  }
}

function distSqToSeg(px, py, ax, ay, bx, by) {
  const vx = bx - ax, vy = by - ay;
  const l2 = vx * vx + vy * vy;
  if (l2 < 1e-12) return (px - ax) ** 2 + (py - ay) ** 2;
  let t = ((px - ax) * vx + (py - ay) * vy) / l2;
  if (t < 0) t = 0;
  else if (t > 1) t = 1;
  const dx = px - (ax + vx * t), dy = py - (ay + vy * t);
  return dx * dx + dy * dy;
}

function distSqToPolyline(px, py, pts) {
  let best = Infinity;
  for (let i = 0; i < pts.length - 1; i++) {
    const d2 = distSqToSeg(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]);
    if (d2 < best) best = d2;
  }
  return best;
}

function distSqToPolyEdge(px, py, pts) {
  let best = Infinity;
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    const a = pts[i], b = pts[(i + 1) % n];
    const d2 = distSqToSeg(px, py, a[0], a[1], b[0], b[1]);
    if (d2 < best) best = d2;
  }
  return best;
}

function ptInPolyPx(px, py, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const xi = pts[i][0], yi = pts[i][1], xj = pts[j][0], yj = pts[j][1];
    if ((yi > py) !== (yj > py) && px < ((xj - xi) * (py - yi)) / (yj - yi + 1e-12) + xi) inside = !inside;
  }
  return inside;
}

function offsetPolylinePts(pts, offset) {
  const n = pts.length;
  const out = new Array(n);
  for (let i = 0; i < n; i++) {
    const a = pts[i > 0 ? i - 1 : 0];
    const b = pts[i + 1 < n ? i + 1 : n - 1];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const len = Math.hypot(dx, dy) || 1;
    dx /= len; dy /= len;
    out[i] = [pts[i][0] - dy * offset, pts[i][1] + dx * offset];
  }
  return out;
}

function addPolylineSubpath(ctx, pts) {
  if (pts.length < 2) return;
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
}

function strokePolyline(ctx, pts) {
  if (pts.length < 2) return;
  ctx.beginPath();
  addPolylineSubpath(ctx, pts);
  ctx.stroke();
}

function addOffsetPolylineSubpath(ctx, pts, offset) {
  const n = pts.length;
  if (n < 2) return;
  for (let i = 0; i < n; i++) {
    const a = pts[i > 0 ? i - 1 : 0];
    const b = pts[i + 1 < n ? i + 1 : n - 1];
    let dx = b[0] - a[0], dy = b[1] - a[1];
    const len = Math.hypot(dx, dy) || 1;
    dx /= len; dy /= len;
    const x = pts[i][0] - dy * offset, y = pts[i][1] + dx * offset;
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
}

function strokeOffsetPolyline(ctx, pts, offset) {
  if (pts.length < 2) return;
  ctx.beginPath();
  addOffsetPolylineSubpath(ctx, pts, offset);
  ctx.stroke();
}

function tracePoly(ctx, pts) {
  if (pts.length < 3) return false;
  ctx.beginPath();
  ctx.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  ctx.closePath();
  return true;
}

function drawOutlinedText(ctx, text, x, y, fill, stroke, lineWidth, align = "center", baseline = "middle") {
  ctx.textAlign = align;
  ctx.textBaseline = baseline;
  ctx.lineJoin = "round";
  ctx.miterLimit = 2;
  if (stroke && lineWidth > 0) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = lineWidth;
    ctx.strokeText(text, x, y);
  }
  ctx.fillStyle = fill;
  ctx.fillText(text, x, y);
}

function polyBBoxAndCenter(pts) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, cx = 0, cy = 0;
  for (let i = 0; i < pts.length; i++) {
    const x = pts[i][0], y = pts[i][1];
    if (x < x0) x0 = x; if (x > x1) x1 = x;
    if (y < y0) y0 = y; if (y > y1) y1 = y;
    cx += x; cy += y;
  }
  const n = pts.length || 1;
  return { box: [x0, y0, x1, y1], cx: cx / n, cy: cy / n };
}

export function createEditorCanvas(cfg) {
  const {
    canvas, svg, stageWrap, SCALE, COARSE,
    rawToPx, getCamera, getState, getLists, helpers,
  } = cfg;
  const ctx = canvas.getContext("2d", { alpha: false });

  const roadGrid = new SpatialGrid(450);
  const markGrid = new SpatialGrid(450);
  const signalGrid = new SpatialGrid(450);
  const shapeGrid = new SpatialGrid(450);
  const placeGrid = new SpatialGrid(450);
  const skyGrid = new SpatialGrid(500);
  const treeGrid = new SpatialGrid(400);
  const riverGrid = new SpatialGrid(700);

  const dirty = {
    roads: true,
    marks: true,
    shapes: true,
    places: true,
    trees: true,
    rivers: true,
  };
  let marksVersion = 1;
  let rafId = 0;
  let viewW = 1, viewH = 1, dpr = 1;

  // 이미지 캐시(배경 지도 · 스카이뷰 지연 로드)
  const imgCache = new Map(); // url -> { img, state: 'loading'|'ready'|'error' }
  const skyPending = [];
  let skyInFlight = 0;
  const SKY_MAX_CONCURRENT = 12;

  function loadImageImmediate(url) {
    if (!url) return null;
    let rec = imgCache.get(url);
    if (rec) return rec.state === "ready" ? rec.img : null;
    const img = new Image();
    img.decoding = "async";
    rec = { img, state: "loading" };
    imgCache.set(url, rec);
    img.onload = () => { rec.state = "ready"; scheduleRender(); };
    img.onerror = () => { rec.state = "error"; };
    img.src = url;
    return null;
  }

  function pumpSkyQueue() {
    while (skyInFlight < SKY_MAX_CONCURRENT && skyPending.length) {
      const rec = skyPending.shift();
      if (rec.state !== "queued") continue;
      rec.state = "loading";
      skyInFlight++;
      const img = rec.img;
      img.onload = () => {
        rec.state = "ready";
        skyInFlight--;
        scheduleRender();
        pumpSkyQueue();
      };
      img.onerror = () => {
        rec.state = "error";
        skyInFlight--;
        pumpSkyQueue();
      };
      img.src = rec.url;
    }
  }

  function requestSkyImage(url) {
    if (!url) return null;
    let rec = imgCache.get(url);
    if (rec) return rec.state === "ready" ? rec.img : null;
    const img = new Image();
    img.decoding = "async";
    rec = { img, url, state: "queued" };
    imgCache.set(url, rec);
    skyPending.push(rec);
    pumpSkyQueue();
    return null;
  }

  // ── 캐시 계산기 (객체 수정 시 해당 객체 1개만 갱신) ──
  function refreshRoadCache(node, segIndex) {
    const seg = node.seg;
    const st = helpers.roadStyleOf(seg);
    const [ax, ay] = rawToPx(seg.a[0], seg.a[1]);
    const [bx, by] = rawToPx(seg.b[0], seg.b[1]);
    const cRaw = helpers.roadControl(seg);
    const [cx, cy] = rawToPx(cRaw[0], cRaw[1]);
    const pts = helpers.roadPolylinePx(seg);
    const sw = seg.sidewalk || 0;
    const housePad = seg.houses ? (seg.houseRows === 2 ? 26 : 14) : 0;
    const padPx = (seg.width * 0.5 + sw + housePad + 2) / SCALE;
    let x0 = Math.min(ax, bx, cx), x1 = Math.max(ax, bx, cx);
    let y0 = Math.min(ay, by, cy), y1 = Math.max(ay, by, cy);
    node._box = [x0 - padPx, y0 - padPx, x1 + padPx, y1 + padPx];
    node._c = {
      ax, ay, bx, by, cx, cy,
      curved: !!seg.curve,
      pts,
      style: st,
      widthPx: seg.width / SCALE,
      swPx: sw / SCALE,
      swOffPx: (seg.width * 0.5 + sw * 0.5) / SCALE,
      segIndex: segIndex ?? node.index,
      laneVer: -1,
      lanePieces: null,
      arrows: null,
    };
  }

  function refreshPlaceCache(node) {
    const p = node.place;
    const [px, py] = rawToPx(p.x, p.z);
    node.px = px;
    node.py = py;
    node._box = [px - 24, py - 24, px + 24, py + 24];
    const st = getState();
    const info = p.model ? st.SKYVIEW[p.model] : null;
    if (info) {
      const rot = p.rotationDeg != null ? p.rotationDeg : (p.diagonal ? 45 : 0);
      const rad = (-rot * Math.PI) / 180;
      const k = (p.scaleRatio ?? 1) / SCALE;
      const cs = Math.cos(rad), sn = Math.sin(rad);
      const corners = [
        [info.minX, info.minZ],
        [info.minX + info.width, info.minZ],
        [info.minX + info.width, info.minZ + info.depth],
        [info.minX, info.minZ + info.depth],
      ];
      let sx0 = Infinity, sy0 = Infinity, sx1 = -Infinity, sy1 = -Infinity;
      for (let i = 0; i < 4; i++) {
        const lx = corners[i][0] * k, ly = corners[i][1] * k;
        const wx = px + lx * cs - ly * sn;
        const wy = py + lx * sn + ly * cs;
        if (wx < sx0) sx0 = wx; if (wx > sx1) sx1 = wx;
        if (wy < sy0) sy0 = wy; if (wy > sy1) sy1 = wy;
      }
      node._sky = {
        href: `${encodeURI(info.file)}?v=${info.hash}`,
        info,
        rad,
        k,
        _box: [sx0, sy0, sx1, sy1],
        node,
      };
    } else {
      node._sky = null;
    }
  }

  function refreshShapeCache(node) {
    const sh = node.shape;
    const pxs = sh.pts.map(([x, z]) => rawToPx(x, z));
    const { box, cx, cy } = polyBBoxAndCenter(pxs);
    node._box = box;
    node._c = {
      pxs, cx, cy,
      col: helpers.shapeColor(sh),
      label: helpers.shapeLabelText(sh),
      areaEst: (box[2] - box[0]) * (box[3] - box[1]),
    };
  }

  function refreshTreeCache(node) {
    const [px, py] = rawToPx(node.tree.x, node.tree.z);
    node.px = px; node.py = py;
    node._box = [px - 16, py - 16, px + 16, py + 16];
  }

  function refreshFenceCache(node) {
    const f = node.fence;
    const [ax, ay] = rawToPx(f.a[0], f.a[1]);
    const [bx, by] = rawToPx(f.b[0], f.b[1]);
    const L = helpers.fenceLen(f);
    const pad = 30;
    node._box = [Math.min(ax, bx) - pad, Math.min(ay, by) - pad, Math.max(ax, bx) + pad, Math.max(ay, by) + pad];
    node._c = { ax, ay, bx, by, L };
  }

  function refreshParkCache(node) {
    const p = node.park;
    const [px, py] = rawToPx(p.x, p.z);
    const w = p.w / SCALE, d = p.d / SCALE;
    const r = Math.hypot(w, d) * 0.5 + 10;
    node.px = px; node.py = py;
    node._box = [px - r, py - r, px + r, py + r];
    node._c = { px, py, w, d, angleRad: (helpers.parkWorldAngle(p.rotationDeg) * Math.PI) / 180 };
  }

  function refreshParkPolyCache(node) {
    const pxs = node.park.pts.map(([x, z]) => rawToPx(x, z));
    const { box, cx, cy } = polyBBoxAndCenter(pxs);
    node._box = box;
    node._c = { pxs, cx, cy, label: `🌳 ${node.park.name || "공원"}` };
  }

  function refreshWaterCache(node) {
    const w = node.water;
    const pxs = w.pts.map(([x, z]) => rawToPx(x, z));
    const anyBank = w.pts.some((_, i) => helpers.waterBankAt(w, i) > 0.5);
    const bankPxs = anyBank ? helpers.waterOuterRing(w).map(([x, z]) => rawToPx(x, z)) : null;
    const { box, cx, cy } = polyBBoxAndCenter(bankPxs || pxs);
    node._box = box;
    node._c = { pxs, bankPxs, cx, cy, label: `💧 ${w.name || "강"}` };
  }

  function refreshZoneCache(node) {
    const zone = node.zone;
    const pxs = zone.pts.map(([x, z]) => rawToPx(x, z));
    const { box, cx, cy } = polyBBoxAndCenter(pxs);
    const swPad = zone.sidewalk > 0 ? (zone.sidewalk * 2) / SCALE : 0;
    node._box = [box[0] - swPad, box[1] - swPad, box[2] + swPad, box[3] + swPad];
    node._c = {
      pxs, cx, cy,
      label: (zone.name || "교차로 구역") + (zone.sidewalk > 0 ? ` (보도 ${zone.sidewalk}m)` : ""),
    };
  }

  function refreshAptCache(node, previewPolys, estCount) {
    const c = node.complex;
    const st = getState().APT_STYLE_DEFAULTS[c.style] || getState().APT_STYLE_DEFAULTS.classic;
    const pxs = c.pts.map(([x, z]) => rawToPx(x, z));
    const { box, cx, cy } = polyBBoxAndCenter(pxs);
    const bOn = c.buildings !== undefined ? !!c.buildings : !!st.buildings;
    const bType = c.bldgType || st.bldgType || "oldapt";
    const isVilla = bOn && bType === "villa";
    const pOn = c.parking !== undefined ? c.parking : st.parking;
    const tr = c.trees ?? st.trees;
    const pgOn = c.playground !== undefined ? c.playground : st.playground;
    const fl = Number.isFinite(c.floors) ? c.floors : (st.floors ?? (isVilla ? 5 : 15));
    const bTag = bOn ? `${isVilla ? "🏘️" : "🏢"}${fl}F${estCount ? `(~${estCount}동)` : ""}` : "";
    const tag = `${bTag}${pOn ? "🅿️" : ""}${tr !== "none" ? "🌳" : ""}${pgOn ? "🛝" : ""}`;
    node._box = box;
    node._c = {
      pxs, cx, cy, isVilla,
      previewPolys: previewPolys || [],
      label: `${tag ? tag + " " : ""}${c.name || (isVilla ? "빌라 단지" : "아파트 단지")}`,
    };
  }

  function refreshFillZoneCache(node) {
    const zone = node.zone;
    const pxs = zone.pts.map(([x, z]) => rawToPx(x, z));
    const { box, cx, cy } = polyBBoxAndCenter(pxs);
    node._box = box;
    node._c = { pxs, cx, cy, label: helpers.fillZoneLabel(zone) };
  }

  function refreshGroundZoneCache(node) {
    const zone = node.zone;
    const pxs = zone.pts.map(([x, z]) => rawToPx(x, z));
    const { box, cx, cy } = polyBBoxAndCenter(pxs);
    node._box = box;
    node._c = { pxs, cx, cy, label: helpers.groundZoneLabel(zone) };
  }

  function refreshRailCache(node) {
    const st = getState();
    const RAIL = st.RAIL;
    if (!RAIL) { node._c = null; node._box = null; return; }
    const r = node.rail;
    const L = RAIL.railLayout(r, st.railAnchors());
    if (!L) { node._c = null; node._box = null; return; }
    const outline = RAIL.railOutline(L).map(([x, z]) => rawToPx(x, z));
    const { box } = polyBBoxAndCenter(outline);
    const tracks = L.secs[0]?.off?.length || RAIL.railVal(r, "tracks");
    const trackLines = [];
    const railPairs = [];
    for (let i = 0; i < tracks; i++) {
      trackLines.push(RAIL.railTrackLine(L, i).map(([x, z]) => rawToPx(x, z)));
      let run = [];
      const flushRun = (sd) => {
        if (run.length >= 2) railPairs.push(run);
        run = [];
      };
      for (const sd of [-1, 1]) {
        run = [];
        L.line.forEach((p, k) => {
          if (L.secs[k].live && !L.secs[k].live[i]) { flushRun(sd); return; }
          const [rx, rz] = RAIL.railSide(p, L.secs[k].off[i] + (sd * RAIL.RAIL_GAUGE) / 2);
          run.push(rawToPx(rx, rz));
        });
        flushRun(sd);
      }
    }
    const fences = [];
    const ft = RAIL.railVal(r, "fence"), sideV = RAIL.railVal(r, "fenceSide");
    if (ft !== "none") {
      const col = (st.FENCE_TYPES[ft] || {}).editorColor || "#b8c4cc";
      [["left", "l", -0.9], ["right", "r", 0.9]].forEach(([nm, k, o]) => {
        if (sideV !== "both" && sideV !== nm) return;
        fences.push({
          color: col,
          pts: L.line.map((p, q) => {
            const [rx, rz] = RAIL.railSide(p, L.secs[q][k] + o);
            return rawToPx(rx, rz);
          }),
        });
      });
    }
    const mid = L.line[L.line.length >> 1];
    const [tx, ty] = rawToPx(mid.x, mid.z);
    const [eA, eB] = RAIL.railElevEnds ? RAIL.railElevEnds(r) : [RAIL.railVal(r, "elev"), RAIL.railVal(r, "elev")];
    const mg = RAIL.railMerge(r);
    node._box = [box[0] - 12, box[1] - 12, box[2] + 12, box[3] + 12];
    node._c = {
      L, outline, trackLines, railPairs, fences,
      elev: Math.max(eA, eB) > 0.5 || !!r.bridge,
      tx, ty,
      label: r.name || (mg ? `선로 ${mg.from}→${mg.to}개` : `선로 ${tracks}개`),
      totalM: Math.round(L.total),
      tracks,
      widthM: RAIL.railWidth(r),
    };
  }

  function refreshCrossCache(node) {
    const st = getState();
    const lists = getLists();
    const k = lists.CROSSWALKS.indexOf(node.cw);
    const m = st.roadMarks?.mids?.[k];
    const ok = !!(m && m.ok);
    const [px, py] = rawToPx(ok ? m.x : node.cw.x, ok ? m.z : node.cw.z);
    node.px = px; node.py = py;
    node._box = [px - 20, py - 20, px + 20, py + 20];
    node._c = { px, py, ok, bad: !!(m && !m.ok), off: node.cw.signal === false };
  }

  function refreshTerrainCache(node) {
    const [px, py] = rawToPx(node.pt.x, node.pt.z);
    node.px = px; node.py = py;
    node._box = [px - 20, py - 20, px + 20, py + 20];
    node._c = { px, py, col: helpers.terrainColor(node.pt.h), label: `${node.pt.h}층` };
  }

  // 도로 1개만 바뀔 때 1.2만 개 전체 roadGrid를 비우고 다시 쌓지 않고 해당 도로 셀만 O(1) 갱신한다
  function updateRoadNode(node, segIndex) {
    const oldBox = node._gridBox;
    refreshRoadCache(node, segIndex ?? node.index);
    if (!dirty.roads && node._box) {
      roadGrid.update(node, oldBox, node._box);
      node._gridBox = node._box.slice();
    }
    scheduleRender();
  }
  function addRoadNodeToGrid(node, segIndex) {
    refreshRoadCache(node, segIndex ?? node.index);
    if (!dirty.roads && node._box) {
      roadGrid.add(node, node._box[0], node._box[1], node._box[2], node._box[3]);
      node._gridBox = node._box.slice();
    }
    scheduleRender();
  }

  // ── 공간 격자 재구축 (필요할 때만) ──
  let riverItems = [];
  let riverLabels = [];
  function ensureGrids() {
    const lists = getLists();
    const st = getState();
    if (dirty.roads) {
      roadGrid.clear();
      const rn = lists.roadNodes;
      for (let i = 0; i < rn.length; i++) {
        const node = rn[i];
        node.index = i;
        if (!node._c || !node._box) refreshRoadCache(node, i);
        else node._c.segIndex = i;
        const b = node._box;
        roadGrid.add(node, b[0], b[1], b[2], b[3]);
        node._gridBox = b.slice();
      }
      dirty.roads = false;
    }
    if (dirty.marks) {
      markGrid.clear();
      signalGrid.clear();
      const rm = st.roadMarks;
      if (rm && Array.isArray(rm.whiteQuads)) {
        for (let i = 0; i < rm.whiteQuads.length; i++) {
          const q = rm.whiteQuads[i];
          const p0 = rawToPx(q[0][0], q[0][1]), p1 = rawToPx(q[1][0], q[1][1]);
          const p2 = rawToPx(q[2][0], q[2][1]), p3 = rawToPx(q[3][0], q[3][1]);
          const x0 = Math.min(p0[0], p1[0], p2[0], p3[0]), x1 = Math.max(p0[0], p1[0], p2[0], p3[0]);
          const y0 = Math.min(p0[1], p1[1], p2[1], p3[1]), y1 = Math.max(p0[1], p1[1], p2[1], p3[1]);
          const item = { p0, p1, p2, p3, _box: [x0, y0, x1, y1] };
          markGrid.add(item, x0, y0, x1, y1);
        }
      }
      if (rm && Array.isArray(rm.crossings)) {
        for (let i = 0; i < rm.crossings.length; i++) {
          const c = rm.crossings[i];
          if (!c || !c.signal) continue;
          const [px, py] = rawToPx(c.stopX + c.rx * (c.half + 1.5), c.stopZ + c.rz * (c.half + 1.5));
          const item = { px, py, _box: [px - 12, py - 16, px + 12, py + 16] };
          signalGrid.add(item, px - 12, py - 16, px + 12, py + 16);
        }
      }
      marksVersion++;
      dirty.marks = false;
    }
    if (dirty.shapes) {
      shapeGrid.clear();
      const sn = lists.shapeNodes;
      for (let i = 0; i < sn.length; i++) {
        const node = sn[i];
        if (!node._c || !node._box) refreshShapeCache(node);
        const b = node._box;
        shapeGrid.add(node, b[0], b[1], b[2], b[3]);
      }
      dirty.shapes = false;
    }
    if (dirty.places) {
      placeGrid.clear();
      skyGrid.clear();
      const pnMap = lists.placeNodes;
      for (const k in pnMap) {
        const node = pnMap[k];
        if (!node._box) refreshPlaceCache(node);
        const b = node._box;
        placeGrid.add(node, b[0], b[1], b[2], b[3]);
        if (node._sky) {
          const sb = node._sky._box;
          skyGrid.add(node._sky, sb[0], sb[1], sb[2], sb[3]);
        }
      }
      dirty.places = false;
    }
    if (dirty.trees) {
      treeGrid.clear();
      const tn = lists.treeNodes;
      for (let i = 0; i < tn.length; i++) {
        const node = tn[i];
        if (!node._box) refreshTreeCache(node);
        const b = node._box;
        treeGrid.add(node, b[0], b[1], b[2], b[3]);
      }
      dirty.trees = false;
    }
    if (dirty.rivers) {
      riverGrid.clear();
      riverItems = [];
      riverLabels = [];
      const RIVERS = st.riversData;
      if (RIVERS && RIVERS.length) {
        const labels = new Map();
        for (let ri = 0; ri < RIVERS.length; ri++) {
          const r = RIVERS[ri];
          const p = r.p;
          const nPts = p.length / 3;
          if (nPts < 3) continue;
          const pts = new Array(nPts);
          let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
          let area = 0, cx = 0, cz = 0;
          for (let i = 0, q = 0; i < p.length; i += 3, q++) {
            const pt = rawToPx(p[i], p[i + 1]);
            pts[q] = pt;
            if (pt[0] < x0) x0 = pt[0]; if (pt[0] > x1) x1 = pt[0];
            if (pt[1] < y0) y0 = pt[1]; if (pt[1] > y1) y1 = pt[1];
            const j = (i + 3) % p.length;
            const cr = p[i] * p[j + 1] - p[j] * p[i + 1];
            area += cr; cx += (p[i] + p[j]) * cr; cz += (p[i + 1] + p[j + 1]) * cr;
          }
          const item = { isWater: r.k === "w", pts, _box: [x0, y0, x1, y1] };
          riverItems.push(item);
          riverGrid.add(item, x0, y0, x1, y1);
          if (r.k === "w" && r.n !== "하천" && Math.abs(area) > 1e-6) {
            const prev = labels.get(r.n);
            if (!prev || Math.abs(area) > prev.a) labels.set(r.n, { a: Math.abs(area), x: cx / (3 * area), z: cz / (3 * area) });
          }
        }
        for (const [name, L] of labels) {
          const [px, py] = rawToPx(L.x, L.z);
          riverLabels.push({ name, px, py });
        }
      }
      dirty.rivers = false;
    }
  }

  // 도로 차선 조각은 화면에 보일 때만 지연 계산(7,512개 중 화면 내 ~60개만 슬라이싱!)
  // 이음매 전이(폭·차로·보도가 바뀌는 구간)가 있는 도로의 모양 — 게임과 같은 계산(road_markings.js). 없으면 null
  function getRoadTaper(node) {
    const c = node._c;
    if (c.taperVer === marksVersion) return c.taper;
    c.taperVer = marksVersion;
    c.taper = null;
    const { RM, roadMarks } = getState(), seg = node.seg, tl = roadMarks?.tapers?.[c.segIndex];
    if (!RM?.roadHalfAt || !tl?.length) return null;
    const raw = RM.roadPolylineRaw(seg), cum = [0];
    for (let i = 1; i < raw.length; i++) cum.push(cum[i - 1] + Math.hypot(raw[i][0] - raw[i - 1][0], raw[i][1] - raw[i - 1][1]));
    const L = cum[cum.length - 1], ss = cum.slice();
    RM.taperRanges(tl, L).forEach(([s0, s1]) => { const m = Math.max(3, Math.ceil((s1 - s0) / 4)); for (let k = 0; k <= m; k++) ss.push(s0 + ((s1 - s0) * k) / m); });
    ss.sort((a, b) => a - b);
    const secs = [];
    let k = 0;
    for (const s of ss) {
      if (secs.length && s - secs[secs.length - 1].s < 0.02) continue;
      while (k < cum.length - 2 && cum[k + 1] < s) k++;
      const a = raw[k], b = raw[k + 1], l = cum[k + 1] - cum[k] || 1e-6, t = (s - cum[k]) / l, dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l;
      secs.push({ s, x: a[0] + (b[0] - a[0]) * t, z: a[1] + (b[1] - a[1]) * t, nx: -dz, nz: dx, h: RM.roadHalfAt(seg, tl, L, s), r: RM.roadSidewalkAt(seg, tl, L, s, 1), l: RM.roadSidewalkAt(seg, tl, L, s, -1) });
    }
    const at = (q, o) => rawToPx(q.x + q.nx * o, q.z + q.nz * o);
    const band = (f0, f1) => [...secs.map((q) => at(q, f0(q))), ...secs.map((q) => at(q, f1(q))).reverse()];
    const look = RM.roadLook(seg), lines = [], gaps = roadMarks.gaps?.[c.segIndex] || [];
    const offs = [];
    for (let j = 1; j < look.perDir; j++) { const o = (look.oneway ? -seg.width / 2 : 0) + j * look.laneW; offs.push(o); if (!look.oneway) offs.push(-o); }
    for (const o of offs) {
      let run = [];
      for (const q of secs) {
        if (gaps.some(([g0, g1]) => q.s > g0 && q.s < g1) || !RM.laneLineAlive(seg, tl, L, q.s, o)) { if (run.length > 1) lines.push(run); run = []; continue; }
        run.push(at(q, RM.laneOffsetAt(seg, tl, L, q.s, o)));
      }
      if (run.length > 1) lines.push(run);
    }
    c.taper = { road: band((q) => q.h, (q) => -q.h), walks: [band((q) => q.h, (q) => q.h + q.r), band((q) => -q.h, (q) => -q.h - q.l)], lines, grow: seg.sidewalk ? null : tl.find((T) => T.swR < 0 || T.swL < 0)?.nb || null };
    return c.taper;
  }

  function getRoadLanes(node) {
    const c = node._c;
    if (c.laneVer === marksVersion) return c;
    c.laneVer = marksVersion;
    const st = getState();
    const RM = st.RM;
    const seg = node.seg;
    const style = c.style;

    // 일방통행 화살표
    if (style.oneway) {
      const ptsPx = c.pts;
      let total = 0;
      for (let i = 1; i < ptsPx.length; i++) total += Math.hypot(ptsPx[i][0] - ptsPx[i - 1][0], ptsPx[i][1] - ptsPx[i - 1][1]);
      const stepPx = 20 / SCALE;
      const sz = Math.max(3, Math.min((seg.width / SCALE) * 0.45, 9));
      const arrows = [];
      for (let d = stepPx * 0.5; d < total; d += stepPx) {
        let acc = 0;
        for (let i = 1; i < ptsPx.length; i++) {
          const dx = ptsPx[i][0] - ptsPx[i - 1][0], dy = ptsPx[i][1] - ptsPx[i - 1][1];
          const l = Math.hypot(dx, dy);
          if (acc + l >= d) {
            const t = (d - acc) / (l || 1);
            const x = ptsPx[i - 1][0] + dx * t, y = ptsPx[i - 1][1] + dy * t;
            const ang = Math.atan2(dy, dx) + (style.oneway < 0 ? Math.PI : 0);
            arrows.push({ x, y, ang, sz });
            break;
          }
          acc += l;
        }
      }
      c.arrows = arrows;
    } else {
      c.arrows = null;
    }

    if (!style.center && style.perDir < 2) {
      c.lanePieces = null;
      return c;
    }
    if (RM && st.roadMarks?.gaps) {
      const rawPts = RM.roadPolylineRaw(seg);
      let L = 0;
      for (let i = 1; i < rawPts.length; i++) L += Math.hypot(rawPts[i][0] - rawPts[i - 1][0], rawPts[i][1] - rawPts[i - 1][1]);
      const gaps = st.roadMarks.gaps[c.segIndex] || [];
      c.lanePieces = RM.markedRanges(L, gaps).map(([s0, s1]) => RM.slicePolyline(rawPts, s0, s1).map(([x, z]) => rawToPx(x, z)));
    } else {
      c.lanePieces = [c.pts];
    }
    return c;
  }

  function layerAllowed(filter, layer, st) {
    if (!filter || filter === "all") {
      if (layer === "place" && st && st.showPlaces === false) return false;
      if (layer === "zone" && st && st.showZones === false) return false;
      if (layer === "shape" && st && st.showShapes === false) return false;
      return true;
    }
    return filter === layer;
  }

  // 재사용 쿼리 버퍼(프레임당 GC 0)
  const visRoads = [];
  const visMarks = [];
  const visSignals = [];
  const visShapes = [];
  const visPlaces = [];
  const visSkies = [];
  const visTrees = [];
  const visRivers = [];
  const rankBuckets = [[], [], [], [], [], []];

  function resizeIfNeeded() {
    const w = Math.max(1, stageWrap.clientWidth | 0);
    const h = Math.max(1, stageWrap.clientHeight | 0);
    const nextDpr = Math.min(window.devicePixelRatio || 1, 2);
    if (w !== viewW || h !== viewH || nextDpr !== dpr) {
      viewW = w; viewH = h; dpr = nextDpr;
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    }
  }

  let lastRenderMs = 0;
  function renderNow() {
    const _t0 = performance.now();
    rafId = 0;
    resizeIfNeeded();
    ensureGrids();

    const { camX, camY, zoom } = getCamera();
    const vw = viewW / zoom, vh = viewH / zoom;
    const vx0 = camX, vy0 = camY, vx1 = camX + vw, vy1 = camY + vh;
    const pad = 40 / zoom;
    const qx0 = vx0 - pad, qy0 = vy0 - pad, qx1 = vx1 + pad, qy1 = vy1 + pad;

    // 활성 SVG(선택 핸들 + 그리기 미리보기 전용)의 viewBox를 캔버스 카메라와 1:1 동기화
    svg.setAttribute("viewBox", `${camX.toFixed(3)} ${camY.toFixed(3)} ${vw.toFixed(3)} ${vh.toFixed(3)}`);

    const st = getState();
    const lists = getLists();
    const filter = st.activeLayerFilter;
    const sel = st.selected;
    const iconK = Math.min(1, 1 / zoom);

    // 0. 배경 클리어
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = "#14161a";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // 월드(지도 px) 변환 행렬
    ctx.setTransform(zoom * dpr, 0, 0, zoom * dpr, -camX * zoom * dpr, -camY * zoom * dpr);

    function drawImageClipped(im, x, y, w, h) {
      const iw = im.naturalWidth || im.width;
      const ih = im.naturalHeight || im.height;
      if (!iw || !ih || w <= 0 || h <= 0) return;
      const dx0 = Math.max(x, vx0), dy0 = Math.max(y, vy0);
      const dx1 = Math.min(x + w, vx1), dy1 = Math.min(y + h, vy1);
      if (dx1 <= dx0 || dy1 <= dy0) return;
      const sx = ((dx0 - x) / w) * iw;
      const sy = ((dy0 - y) / h) * ih;
      const sw = ((dx1 - dx0) / w) * iw;
      const sh = ((dy1 - dy0) / h) * ih;
      ctx.drawImage(im, sx, sy, sw, sh, dx0, dy0, dx1 - dx0, dy1 - dy0);
    }

    // 1~2. 배경 지도 (네이버 배경 + 기본 지도) — 뷰포트 영역만 9-arg 크롭해서 33MP 대용량 WebP 전체 리샘플링 방지
    // 위쪽(고해상도 core 등) 불투명 레이어가 화면 전체를 덮으면 아래의 초대형 wide/base 이미지를 로드·그리기 자체를 생략한다.
    const naverOp = st.naverOpacity ?? 1;
    let naverCoverIdx = -1;
    if (st.naverBgKind && st.naverBgLayers && st.naverBgLayers.length && naverOp >= 0.99) {
      for (let i = st.naverBgLayers.length - 1; i >= 0; i--) {
        const L = st.naverBgLayers[i];
        if (L.px0 <= vx0 && L.px1 >= vx1 && L.py0 <= vy0 && L.py1 >= vy1) {
          naverCoverIdx = i;
          break;
        }
      }
    }

    if (st.tileBg) { // 브이월드 타일(vworld_bg.js) — 예전 지도 그림은 밑에 깔지 않는다
      ctx.save();
      ctx.globalAlpha = naverOp;
      st.tileBg.draw(ctx, [vx0, vy0, vx1, vy1], zoom * dpr);
      ctx.restore();
    } else if (naverCoverIdx >= 0) {
      const L = st.naverBgLayers[naverCoverIdx];
      const im = loadImageImmediate(L.url);
      if (im) {
        drawImageClipped(im, L.px0, L.py0, L.px1 - L.px0, L.py1 - L.py0);
      } else if (st.baseMapInfo) {
        const bm = st.baseMapInfo;
        const cached = imgCache.get(bm.file);
        if (cached && cached.state === "ready") drawImageClipped(cached.img, bm.x, bm.y, bm.w, bm.h);
      }
    } else {
      if (st.baseMapInfo) {
        const bm = st.baseMapInfo;
        if (bm.x + bm.w >= vx0 && bm.x <= vx1 && bm.y + bm.h >= vy0 && bm.y <= vy1) {
          const im = loadImageImmediate(bm.file);
          if (im) drawImageClipped(im, bm.x, bm.y, bm.w, bm.h);
        }
      }
      if (st.naverBgKind && st.naverBgLayers && st.naverBgLayers.length) {
        ctx.save();
        ctx.globalAlpha = naverOp;
        for (let i = 0; i < st.naverBgLayers.length; i++) {
          const L = st.naverBgLayers[i];
          if (L.px1 < vx0 || L.px0 > vx1 || L.py1 < vy0 || L.py0 > vy1) continue;
          const im = loadImageImmediate(L.url);
          if (im) drawImageClipped(im, L.px0, L.py0, L.px1 - L.px0, L.py1 - L.py0);
        }
        ctx.restore();
      }
    }

    // 3. 실제 지형 탑다운 그림
    if (st.showTerrainBg && st.terrainBgInfo) {
      const tb = st.terrainBgInfo;
      if (tb.x + tb.w >= vx0 && tb.x <= vx1 && tb.y + tb.h >= vy0 && tb.y <= vy1) {
        const im = loadImageImmediate(tb.url);
        if (im) {
          ctx.save();
          ctx.globalAlpha = st.terrainOpacity ?? 0.9;
          drawImageClipped(im, tb.x, tb.y, tb.w, tb.h);
          ctx.restore();
        }
      }
    }

    // 4. 공원(사각형 + 다각형)
    if (layerAllowed(filter, "nature", st)) {
      for (let i = 0; i < lists.parkNodes.length; i++) {
        const node = lists.parkNodes[i];
        const b = node._box;
        if (!b || b[2] < qx0 || b[0] > qx1 || b[3] < qy0 || b[1] > qy1) continue;
        const c = node._c;
        const isSel = !!(sel && sel.kind === "park" && sel.ref === node);
        ctx.save();
        ctx.translate(c.px, c.py);
        ctx.rotate(c.angleRad);
        ctx.fillStyle = "rgba(79, 174, 63, 0.45)";
        ctx.fillRect(-c.w * 0.5, -c.d * 0.5, c.w, c.d);
        ctx.strokeStyle = isSel ? "#fff" : "#2f7a2a";
        ctx.lineWidth = (isSel ? 3 : 2) / zoom;
        ctx.strokeRect(-c.w * 0.5, -c.d * 0.5, c.w, c.d);
        ctx.restore();
      }
      for (let i = 0; i < lists.parkPolyNodes.length; i++) {
        const node = lists.parkPolyNodes[i];
        const b = node._box;
        if (!b || b[2] < qx0 || b[0] > qx1 || b[3] < qy0 || b[1] > qy1) continue;
        const c = node._c;
        const isSel = !!(sel && sel.kind === "parkpoly" && sel.ref === node);
        if (tracePoly(ctx, c.pxs)) {
          ctx.fillStyle = isSel ? "rgba(107, 224, 86, 0.4)" : "rgba(79, 174, 63, 0.32)";
          ctx.fill();
          ctx.save();
          ctx.strokeStyle = isSel ? "#9cf77a" : "#2f7a2a";
          ctx.lineWidth = (isSel ? 3.4 : 2.4) / zoom;
          if (!isSel) ctx.setLineDash([8 / zoom, 4 / zoom]);
          ctx.stroke();
          ctx.restore();
          if (zoom >= 0.08 || isSel) {
            ctx.font = `700 ${(13 * iconK).toFixed(2)}px sans-serif`;
            drawOutlinedText(ctx, c.label, c.cx, c.cy, "#eaffea", "#1f4a16", 4 * iconK);
          }
        }
      }
    }

    // 5. 수동 강(WATERS)
    if (layerAllowed(filter, "nature", st) && lists.waterNodes.length) {
      for (let i = 0; i < lists.waterNodes.length; i++) {
        const node = lists.waterNodes[i];
        const b = node._box;
        if (!b || b[2] < qx0 || b[0] > qx1 || b[3] < qy0 || b[1] > qy1) continue;
        const c = node._c;
        const isSel = !!(sel && sel.kind === "water" && sel.ref === node);
        if (c.bankPxs && tracePoly(ctx, c.bankPxs)) {
          ctx.save();
          ctx.strokeStyle = "rgba(126, 196, 128, 0.5)";
          ctx.lineWidth = 2 / zoom;
          ctx.setLineDash([7 / zoom, 5 / zoom]);
          ctx.stroke();
          ctx.restore();
        }
        if (tracePoly(ctx, c.pxs)) {
          ctx.fillStyle = isSel ? "rgba(70, 170, 235, 0.45)" : "rgba(46, 134, 206, 0.38)";
          ctx.fill();
          ctx.save();
          ctx.strokeStyle = isSel ? "#6fd0ff" : "#1d6fb8";
          ctx.lineWidth = (isSel ? 3.4 : 2.4) / zoom;
          if (!isSel) ctx.setLineDash([8 / zoom, 4 / zoom]);
          ctx.stroke();
          ctx.restore();
          if (zoom >= 0.06 || isSel) {
            ctx.font = `700 ${(13 * iconK).toFixed(2)}px sans-serif`;
            drawOutlinedText(ctx, c.label, c.cx, c.cy, "#e6f6ff", "#0b3a5c", 4 * iconK);
          }
        }
      }
    }

    // 6. 자동 하천(river_data.js, 보기 필터 무관)
    if (st.showRivers && riverItems.length) {
      riverGrid.queryRect(qx0, qy0, qx1, qy1, visRivers);
      ctx.fillStyle = "rgba(120, 200, 90, 0.45)";
      ctx.beginPath();
      for (let i = 0; i < visRivers.length; i++) {
        const r = visRivers[i];
        if (r.isWater) continue;
        const pts = r.pts;
        ctx.moveTo(pts[0][0], pts[0][1]);
        for (let k = 1; k < pts.length; k++) ctx.lineTo(pts[k][0], pts[k][1]);
        ctx.closePath();
      }
      ctx.fill();
      ctx.fillStyle = "rgba(30, 120, 220, 0.55)";
      ctx.beginPath();
      for (let i = 0; i < visRivers.length; i++) {
        const r = visRivers[i];
        if (!r.isWater) continue;
        const pts = r.pts;
        ctx.moveTo(pts[0][0], pts[0][1]);
        for (let k = 1; k < pts.length; k++) ctx.lineTo(pts[k][0], pts[k][1]);
        ctx.closePath();
      }
      ctx.fill();
      ctx.font = `700 ${(22 * iconK).toFixed(2)}px sans-serif`;
      for (let i = 0; i < riverLabels.length; i++) {
        const L = riverLabels[i];
        if (L.px < qx0 || L.px > qx1 || L.py < qy0 || L.py > qy1) continue;
        drawOutlinedText(ctx, L.name, L.px, L.py, "#0b3f73", "rgba(255,255,255,0.85)", 4 * iconK);
      }
    }

    // 7. 아파트·빌라 단지(APT_COMPLEXES)
    if (layerAllowed(filter, "zone", st) && lists.aptNodes.length) {
      for (let i = 0; i < lists.aptNodes.length; i++) {
        const node = lists.aptNodes[i];
        const b = node._box;
        if (!b || b[2] < qx0 || b[0] > qx1 || b[3] < qy0 || b[1] > qy1) continue;
        const c = node._c;
        const isSel = !!(sel && sel.kind === "apt" && sel.ref === node);
        if (tracePoly(ctx, c.pxs)) {
          ctx.fillStyle = c.isVilla
            ? (isSel ? "rgba(235, 162, 82, 0.32)" : "rgba(218, 142, 68, 0.20)")
            : (isSel ? "rgba(58, 206, 186, 0.34)" : "rgba(45, 168, 184, 0.22)");
          ctx.fill();
          ctx.save();
          ctx.strokeStyle = c.isVilla ? (isSel ? "#ffd089" : "#e89b48") : (isSel ? "#6ff7e2" : "#2fb8cc");
          ctx.lineWidth = (isSel ? 3.4 : 2.4) / zoom;
          if (!isSel) ctx.setLineDash([8 / zoom, 4 / zoom]);
          ctx.stroke();
          ctx.restore();
        }
        if (c.previewPolys.length && (zoom >= 0.08 || isSel)) {
          ctx.fillStyle = c.isVilla ? "rgba(255, 224, 178, 0.46)" : "rgba(226, 250, 255, 0.42)";
          ctx.strokeStyle = c.isVilla ? "#7a4212" : "#114c59";
          ctx.lineWidth = 1.1 / zoom;
          ctx.beginPath();
          for (let k = 0; k < c.previewPolys.length; k++) {
            const fp = c.previewPolys[k];
            ctx.moveTo(fp[0][0], fp[0][1]);
            for (let m = 1; m < fp.length; m++) ctx.lineTo(fp[m][0], fp[m][1]);
            ctx.closePath();
          }
          ctx.fill();
          ctx.stroke();
        }
        if (zoom >= 0.06 || isSel) {
          ctx.font = `700 ${(13 * iconK).toFixed(2)}px sans-serif`;
          drawOutlinedText(ctx, c.label, c.cx, c.cy, "#e9ffff", "#0f3a44", 4 * iconK);
        }
      }
    }

    // 8. 위성 주택가 마스크(landuse_seoul.png, 보기 필터 무관)
    if (st.showLanduse && st.landuseCanvasInfo) {
      const lu = st.landuseCanvasInfo;
      ctx.save();
      ctx.transform(lu.a, lu.b, lu.c, lu.d, lu.e, lu.f);
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(lu.canvas, 0, 0);
      ctx.restore();
    }

    // 9. 도로(보도 + 표면 + 차선 + 정지선/횡단보도 + 신호등)
    if (layerAllowed(filter, "road", st)) {
      roadGrid.queryRect(qx0, qy0, qx1, qy1, visRoads);
      // 9a. 보도(색·폭 배치 stroke)·다리/고가 표시·울타리·주택대
      ctx.save();
      ctx.globalAlpha = 0.85;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      const swBatches = new Map();
      const extraRoads = [];
      const noteExtra = (node) => { const seg = node.seg; if (seg.bridge || seg.railing || seg.houses || st.RM?.isElevatedRoad?.(seg)) extraRoads.push(node); };
      for (let i = 0; i < visRoads.length; i++) {
        const node = visRoads[i];
        const seg = node.seg, c = node._c;
        if (!seg.sidewalk && zoom > 0.25) { // 보도 없는 다리 끝에서 이웃 다리의 보도가 생겨나는 구간
          const g = getRoadTaper(node);
          if (g?.grow) { ctx.fillStyle = st.SIDEWALK_COLOR[g.grow.swStyle] || st.SIDEWALK_COLOR.gray; for (const w of g.walks) if (tracePoly(ctx, w)) ctx.fill(); }
        }
        if (seg.sidewalk && c.swPx * zoom >= 0.7) {
          const col = st.SIDEWALK_COLOR[seg.swStyle] || st.SIDEWALK_COLOR.gray;
          const tp = getRoadTaper(node);
          if (tp) { ctx.fillStyle = col; for (const w of tp.walks) if (tracePoly(ctx, w)) ctx.fill(); noteExtra(node); continue; }
          const key = `${col}|${Math.round(c.swPx * 10)}`;
          let b = swBatches.get(key);
          if (!b) swBatches.set(key, (b = { col, lw: c.swPx, items: [] }));
          b.items.push(c);
        }
        noteExtra(node);
      }
      for (const b of swBatches.values()) {
        ctx.strokeStyle = b.col;
        ctx.lineWidth = b.lw;
        ctx.beginPath();
        const arr = b.items;
        for (let i = 0; i < arr.length; i++) {
          const c = arr[i];
          addOffsetPolylineSubpath(ctx, c.pts, -c.swOffPx);
          addOffsetPolylineSubpath(ctx, c.pts, c.swOffPx);
        }
        ctx.stroke();
      }
      for (let i = 0; i < extraRoads.length; i++) {
        const node = extraRoads[i];
        const seg = node.seg, c = node._c;
        const pts = c.pts;
        if (seg.bridge) {
          ctx.save();
          ctx.strokeStyle = "#ffe9a8";
          ctx.lineWidth = 3.5 / zoom;
          ctx.setLineDash([2 / zoom, 7 / zoom]);
          ctx.beginPath();
          ctx.moveTo(c.ax, c.ay);
          if (c.curved) ctx.quadraticCurveTo(c.cx, c.cy, c.bx, c.by);
          else ctx.lineTo(c.bx, c.by);
          ctx.stroke();
          ctx.restore();
        } else if (seg.bore) { // ⛰ 터널: 보라 점선 + 양 끝 입구 표시
          const offB = (seg.width * 0.5 + 1.6) / SCALE;
          ctx.save();
          ctx.strokeStyle = "#c9a8ff";
          ctx.lineWidth = 2.5 / zoom;
          ctx.setLineDash([9 / zoom, 5 / zoom]);
          ctx.beginPath();
          addOffsetPolylineSubpath(ctx, pts, -offB);
          addOffsetPolylineSubpath(ctx, pts, offB);
          ctx.stroke();
          ctx.restore();
        } else if (st.RM?.isElevatedRoad?.(seg)) {
          const offE = (seg.width * 0.5) / SCALE;
          ctx.save();
          ctx.strokeStyle = "#7fd3ff";
          ctx.lineWidth = 2.5 / zoom;
          ctx.setLineDash([5 / zoom, 4 / zoom]);
          ctx.beginPath();
          addOffsetPolylineSubpath(ctx, pts, -offE);
          addOffsetPolylineSubpath(ctx, pts, offE);
          ctx.stroke();
          ctx.restore();
        }
        if (seg.railing && zoom >= 0.12) {
          const ro = (seg.width * 0.5 + 0.25) / SCALE;
          ctx.save();
          ctx.strokeStyle = "#4b5058";
          ctx.lineWidth = 1.6 / zoom;
          ctx.setLineDash([3 / zoom, 2 / zoom]);
          ctx.beginPath();
          addOffsetPolylineSubpath(ctx, pts, -ro);
          addOffsetPolylineSubpath(ctx, pts, ro);
          ctx.stroke();
          ctx.restore();
        }
        if (seg.houses && zoom >= 0.08) {
          const sides = seg.houses === "left" ? [-1] : seg.houses === "right" ? [1] : [-1, 1];
          const swClear = Math.max(seg.sidewalk || 0, seg.width >= 20 ? 3 : 1);
          const bandW = 8.5 / SCALE;
          const off1 = (seg.width * 0.5 + swClear + 6.5) / SCALE;
          const off2 = (seg.width * 0.5 + swClear + 19.5) / SCALE;
          const isVilla = seg.houseStyle === "villa";
          ctx.save();
          ctx.lineCap = "butt";
          ctx.lineWidth = bandW;
          for (let si = 0; si < sides.length; si++) {
            const s = sides[si];
            ctx.strokeStyle = isVilla ? "rgba(114, 198, 255, 0.72)" : "rgba(217, 108, 60, 0.52)";
            ctx.setLineDash([10 / zoom, 6 / zoom]);
            strokeOffsetPolyline(ctx, pts, s * off1);
            if (seg.houseRows === 2) {
              ctx.strokeStyle = isVilla ? "rgba(114, 198, 255, 0.42)" : "rgba(217, 108, 60, 0.28)";
              ctx.setLineDash([6 / zoom, 8 / zoom]);
              strokeOffsetPolyline(ctx, pts, s * off2);
            }
          }
          ctx.restore();
        }
      }
      ctx.restore();

      // 9b. 도로 표면 (rank 0→5 순으로 쌓기, 같은 색·폭은 배치 stroke로 1회 그리기)
      for (let r = 0; r < 6; r++) rankBuckets[r].length = 0;
      let selRoadNode = null;
      for (let i = 0; i < visRoads.length; i++) {
        const node = visRoads[i];
        if (sel && sel.kind === "road" && sel.ref === node) {
          selRoadNode = node;
          continue;
        }
        const rk = Math.max(0, Math.min(5, node._c.style.rank | 0));
        rankBuckets[rk].push(node);
      }
      ctx.save();
      ctx.globalAlpha = st.roadOpacity ?? 0.85;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      const minW = 1.5 / zoom;
      for (let r = 0; r < 6; r++) {
        const list = rankBuckets[r];
        if (!list.length) continue;
        const batches = new Map();
        for (let i = 0; i < list.length; i++) {
          const node = list[i];
          const c = node._c;
          const lw = Math.max(c.widthPx, minW);
          const tp = c.widthPx * zoom > 3 ? getRoadTaper(node) : null;
          if (tp) { ctx.fillStyle = c.style.color; if (tracePoly(ctx, tp.road)) ctx.fill(); continue; }
          const key = `${c.style.color}|${Math.round(lw * 20)}`;
          let b = batches.get(key);
          if (!b) batches.set(key, (b = { color: c.style.color, lw, nodes: [] }));
          b.nodes.push(c);
        }
        for (const b of batches.values()) {
          ctx.strokeStyle = b.color;
          ctx.lineWidth = b.lw;
          ctx.beginPath();
          const arr = b.nodes;
          for (let i = 0; i < arr.length; i++) {
            const c = arr[i];
            ctx.moveTo(c.ax, c.ay);
            if (c.curved) ctx.quadraticCurveTo(c.cx, c.cy, c.bx, c.by);
            else ctx.lineTo(c.bx, c.by);
          }
          ctx.stroke();
        }
      }
      if (selRoadNode) {
        const c = selRoadNode._c;
        ctx.strokeStyle = "#e3482b";
        ctx.lineWidth = Math.max(c.widthPx, minW);
        ctx.beginPath();
        ctx.moveTo(c.ax, c.ay);
        if (c.curved) ctx.quadraticCurveTo(c.cx, c.cy, c.bx, c.by);
        else ctx.lineTo(c.bx, c.by);
        ctx.stroke();
      }

      // 9c. 차선(종류별 4회 배치 stroke + 일방통행 화살표)
      if (st.showLanes && zoom >= 0.08) {
        const laneMin = 1.2 / zoom;
        const dashPx = 3 / SCALE;
        const lwYellowDouble = Math.max(0.16 / SCALE, laneMin);
        const lwDash = Math.max(0.18 / SCALE, laneMin);
        const lwBarrier = Math.max(0.6 / SCALE, laneMin);
        const yellowOff = 0.17 / SCALE;
        ctx.lineCap = "butt";

        const ydPieces = [];
        const yDashPieces = [];
        const barPieces = [];
        const wDashItems = [];

        for (let i = 0; i < visRoads.length; i++) {
          const node = visRoads[i];
          const seg = node.seg;
          const c = getRoadLanes(node);
          const style = c.style;
          if (c.arrows && zoom >= 0.16) {
            ctx.fillStyle = "rgba(255, 255, 255, 0.85)";
            for (let ai = 0; ai < c.arrows.length; ai++) {
              const a = c.arrows[ai];
              const cs = Math.cos(a.ang), sn = Math.sin(a.ang), sz = a.sz;
              ctx.beginPath();
              ctx.moveTo(a.x + cs * sz, a.y + sn * sz);
              ctx.lineTo(a.x - cs * sz * 0.6 + sn * sz * 0.6, a.y - sn * sz * 0.6 - cs * sz * 0.6);
              ctx.lineTo(a.x - cs * sz * 0.25, a.y - sn * sz * 0.25);
              ctx.lineTo(a.x - cs * sz * 0.6 - sn * sz * 0.6, a.y - sn * sz * 0.6 + cs * sz * 0.6);
              ctx.closePath();
              ctx.fill();
            }
          }
          if (!c.lanePieces) continue;
          const tp = getRoadTaper(node);
          if (tp) for (const l of tp.lines) wDashItems.push(l, 0);
          for (let pi = 0; pi < c.lanePieces.length; pi++) {
            const pts = c.lanePieces[pi];
            if (pts.length < 2) continue;
            if (style.center === "double") ydPieces.push(pts);
            else if (style.center === "dashed") yDashPieces.push(pts);
            else if (style.center === "barrier") barPieces.push(pts);
            if (style.perDir >= 2 && !tp) {
              if (style.oneway) {
                for (let k = 1; k < style.perDir; k++) wDashItems.push(pts, (-seg.width * 0.5 + k * style.laneW) / SCALE);
              } else {
                for (let k = 1; k < style.perDir; k++) {
                  const off = (k * style.laneW) / SCALE;
                  wDashItems.push(pts, -off, pts, off);
                }
              }
            }
          }
        }

        if (ydPieces.length) {
          ctx.setLineDash([]);
          ctx.strokeStyle = "#f2c438";
          ctx.lineWidth = lwYellowDouble;
          ctx.beginPath();
          for (let i = 0; i < ydPieces.length; i++) {
            addOffsetPolylineSubpath(ctx, ydPieces[i], -yellowOff);
            addOffsetPolylineSubpath(ctx, ydPieces[i], yellowOff);
          }
          ctx.stroke();
        }
        if (yDashPieces.length) {
          ctx.strokeStyle = "#f2c438";
          ctx.lineWidth = lwDash;
          ctx.setLineDash([dashPx, dashPx]);
          ctx.lineDashOffset = -dashPx * 0.5;
          ctx.beginPath();
          for (let i = 0; i < yDashPieces.length; i++) addPolylineSubpath(ctx, yDashPieces[i]);
          ctx.stroke();
        }
        if (barPieces.length) {
          ctx.setLineDash([]);
          ctx.strokeStyle = "#cfcac0";
          ctx.lineWidth = lwBarrier;
          ctx.beginPath();
          for (let i = 0; i < barPieces.length; i++) addPolylineSubpath(ctx, barPieces[i]);
          ctx.stroke();
        }
        if (wDashItems.length) {
          ctx.strokeStyle = "#f2f2f2";
          ctx.lineWidth = lwDash;
          ctx.setLineDash([dashPx, dashPx]);
          ctx.lineDashOffset = -dashPx * 0.5;
          ctx.beginPath();
          for (let i = 0; i < wDashItems.length; i += 2) addOffsetPolylineSubpath(ctx, wDashItems[i], wDashItems[i + 1]);
          ctx.stroke();
        }
        ctx.setLineDash([]);
        ctx.lineDashOffset = 0;

        // 9d. 정지선·횡단보도(배치 fill 1회) & 신호등 아이콘
        if (zoom >= 0.14) {
          markGrid.queryRect(qx0, qy0, qx1, qy1, visMarks);
          if (visMarks.length) {
            ctx.fillStyle = "#f2f2f2";
            ctx.beginPath();
            for (let i = 0; i < visMarks.length; i++) {
              const m = visMarks[i];
              ctx.moveTo(m.p0[0], m.p0[1]);
              ctx.lineTo(m.p1[0], m.p1[1]);
              ctx.lineTo(m.p2[0], m.p2[1]);
              ctx.lineTo(m.p3[0], m.p3[1]);
              ctx.closePath();
            }
            ctx.fill();
          }
          if (zoom >= 0.18) {
            signalGrid.queryRect(qx0, qy0, qx1, qy1, visSignals);
            const s = iconK;
            for (let i = 0; i < visSignals.length; i++) {
              const sg = visSignals[i];
              const rx = sg.px, ry = sg.py;
              ctx.fillStyle = "#22252a";
              ctx.strokeStyle = "#ffffff";
              ctx.lineWidth = 1 * s;
              ctx.beginPath();
              if (ctx.roundRect) ctx.roundRect(rx - 4.5 * s, ry - 11 * s, 9 * s, 22 * s, 2.5 * s);
              else ctx.rect(rx - 4.5 * s, ry - 11 * s, 9 * s, 22 * s);
              ctx.fill();
              ctx.stroke();
              ctx.fillStyle = "#ff3b30"; ctx.beginPath(); ctx.arc(rx, ry - 6 * s, 2.4 * s, 0, Math.PI * 2); ctx.fill();
              ctx.fillStyle = "#ffc21a"; ctx.beginPath(); ctx.arc(rx, ry, 2.4 * s, 0, Math.PI * 2); ctx.fill();
              ctx.fillStyle = "#27e36a"; ctx.beginPath(); ctx.arc(rx, ry + 6 * s, 2.4 * s, 0, Math.PI * 2); ctx.fill();
            }
          }
        }
      }
      ctx.restore();

      // 9e. 도로 병합 모드에서 선택된 도로 하이라이트 + 순번 배지
      if (st.mergeRoadNodes && st.mergeRoadNodes.length) {
        ctx.save();
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        for (let i = 0; i < st.mergeRoadNodes.length; i++) {
          const node = st.mergeRoadNodes[i];
          const c = node && node._c;
          if (!c || !c.pts || c.pts.length < 2) continue;
          ctx.strokeStyle = "rgba(0, 232, 255, 0.92)";
          ctx.lineWidth = Math.max(c.widthPx + 6 / zoom, 10 / zoom);
          strokePolyline(ctx, c.pts);
          ctx.strokeStyle = "#fff59d";
          ctx.lineWidth = Math.max(3 / zoom, 2);
          ctx.setLineDash([8 / zoom, 4 / zoom]);
          strokePolyline(ctx, c.pts);
          ctx.setLineDash([]);
          const mid = c.pts[c.pts.length >> 1];
          const br = 11 * iconK;
          ctx.fillStyle = "#0088cc";
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 2 * iconK;
          ctx.beginPath();
          ctx.arc(mid[0], mid[1], br, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();
          ctx.font = `700 ${(12 * iconK).toFixed(2)}px sans-serif`;
          drawOutlinedText(ctx, String(i + 1), mid[0], mid[1] + 0.5 * iconK, "#ffffff", "#003d5c", 2 * iconK);
        }
        ctx.restore();
      }

      // 9f. 도로 서식 복사(버튼 모드 / F4 누른 상태) 기준 도로 하이라이트
      if (st.styleSourceRoad && st.styleSourceRoad._c && st.styleSourceRoad._c.pts && st.styleSourceRoad._c.pts.length >= 2) {
        const c = st.styleSourceRoad._c;
        ctx.save();
        ctx.lineCap = "round";
        ctx.lineJoin = "round";
        ctx.strokeStyle = "rgba(255, 204, 0, 0.9)";
        ctx.lineWidth = Math.max(c.widthPx + 7 / zoom, 11 / zoom);
        strokePolyline(ctx, c.pts);
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = Math.max(2.6 / zoom, 1.8);
        ctx.setLineDash([7 / zoom, 5 / zoom]);
        strokePolyline(ctx, c.pts);
        ctx.setLineDash([]);
        const mid = c.pts[c.pts.length >> 1];
        const padX = 18 * iconK, padY = 10 * iconK;
        ctx.fillStyle = "#d97706";
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 2 * iconK;
        ctx.beginPath();
        if (ctx.roundRect) ctx.roundRect(mid[0] - padX, mid[1] - padY, padX * 2, padY * 2, 6 * iconK);
        else ctx.rect(mid[0] - padX, mid[1] - padY, padX * 2, padY * 2);
        ctx.fill();
        ctx.stroke();
        ctx.font = `700 ${(11 * iconK).toFixed(2)}px sans-serif`;
        drawOutlinedText(ctx, "서식", mid[0], mid[1] + 0.5 * iconK, "#ffffff", "#78350f", 1.8 * iconK);
        ctx.restore();
      }
    }

    // 10. 선로(RAILWAYS)
    if (layerAllowed(filter, "rail", st) && lists.railNodes.length) {
      const pxPerM = 1 / SCALE;
      for (let i = 0; i < lists.railNodes.length; i++) {
        const node = lists.railNodes[i];
        const b = node._box, c = node._c;
        if (!c || !b || b[2] < qx0 || b[0] > qx1 || b[3] < qy0 || b[1] > qy1) continue;
        const isSel = !!(sel && sel.kind === "rail" && sel.ref === node);
        if (tracePoly(ctx, c.outline)) {
          ctx.fillStyle = isSel ? "rgba(255, 200, 120, 0.55)" : (c.elev ? "rgba(176, 186, 198, 0.6)" : "rgba(150, 136, 118, 0.55)");
          ctx.fill();
          ctx.save();
          ctx.strokeStyle = isSel ? "#ff9d2e" : (c.elev ? "#54708c" : "#6d5f4e");
          ctx.lineWidth = (isSel ? 2.6 : 1.4) / zoom;
          if (c.elev && !isSel) ctx.setLineDash([7 / zoom, 4 / zoom]);
          ctx.stroke();
          ctx.restore();
        }
        if (zoom >= 0.08) {
          ctx.save();
          ctx.strokeStyle = "#d8d2c6";
          ctx.lineWidth = 3.6 * pxPerM;
          ctx.setLineDash([0.6 * pxPerM, 0.6 * pxPerM]);
          for (let k = 0; k < c.trackLines.length; k++) strokePolyline(ctx, c.trackLines[k]);
          ctx.setLineDash([]);
          ctx.strokeStyle = "#4a3328";
          ctx.lineWidth = 1.1 / zoom;
          for (let k = 0; k < c.railPairs.length; k++) strokePolyline(ctx, c.railPairs[k]);
          for (let k = 0; k < c.fences.length; k++) {
            ctx.strokeStyle = c.fences[k].color;
            ctx.lineWidth = 2 / zoom;
            ctx.setLineDash([5 / zoom, 3 / zoom]);
            strokePolyline(ctx, c.fences[k].pts);
          }
          ctx.restore();
        }
        if (zoom >= 0.06 || isSel) {
          ctx.font = `700 ${(13 * iconK).toFixed(2)}px sans-serif`;
          drawOutlinedText(ctx, c.label, c.tx, c.ty, "#fff3df", "#4a3a28", 4 * iconK);
        }
      }
    }

    // 11. 교차로 구역(INTERSECTION_ZONES)
    if (layerAllowed(filter, "zone", st) && lists.izoneNodes.length) {
      for (let i = 0; i < lists.izoneNodes.length; i++) {
        const node = lists.izoneNodes[i];
        const b = node._box, c = node._c;
        if (!b || b[2] < qx0 || b[0] > qx1 || b[3] < qy0 || b[1] > qy1) continue;
        const zone = node.zone;
        const isSel = !!(sel && sel.kind === "izone" && sel.ref === node);
        if (zone.sidewalk > 0 && tracePoly(ctx, c.pxs)) {
          ctx.save();
          ctx.strokeStyle = st.IZONE_SW_COLOR[zone.swStyle] || st.IZONE_SW_COLOR.gray;
          ctx.globalAlpha = 0.78;
          ctx.lineWidth = (zone.sidewalk * 2) / SCALE;
          ctx.lineJoin = "round";
          ctx.stroke();
          ctx.restore();
        }
        if (tracePoly(ctx, c.pxs)) {
          ctx.fillStyle = isSel ? "rgba(47, 58, 72, 0.55)" : "rgba(47, 58, 72, 0.42)";
          ctx.fill();
          ctx.save();
          ctx.strokeStyle = isSel ? "#fff" : "#38bdf8";
          ctx.lineWidth = (isSel ? 4 : 3) / zoom;
          if (!isSel) ctx.setLineDash([8 / zoom, 5 / zoom]);
          ctx.stroke();
          ctx.restore();
          ctx.font = `700 ${(13 * iconK).toFixed(2)}px sans-serif`;
          drawOutlinedText(ctx, c.label, c.cx, c.cy, "#e0f2fe", "#0f172a", 3.5 * iconK);
        }
      }
    }

    // 12. 스카이뷰(화면 안 건물만 지연 로드 · 그리기)
    if (st.showSky && zoom >= 0.04 && layerAllowed(filter, "place", st)) {
      skyGrid.queryRect(qx0, qy0, qx1, qy1, visSkies);
      if (visSkies.length) {
        const zd = zoom * dpr, tx0 = -camX * zd, ty0 = -camY * zd;
        ctx.save();
        ctx.globalAlpha = st.skyOpacity ?? 0.9;
        for (let i = 0; i < visSkies.length; i++) {
          const sk = visSkies[i];
          const sb = sk._box;
          if ((sb[2] - sb[0]) * zoom < 3 && (sb[3] - sb[1]) * zoom < 3) continue;
          const im = requestSkyImage(sk.href);
          if (!im) continue;
          const n = sk.node;
          const c = Math.cos(sk.rad) * sk.k * zd;
          const s = Math.sin(sk.rad) * sk.k * zd;
          ctx.setTransform(c, s, -s, c, n.px * zd + tx0, n.py * zd + ty0);
          ctx.drawImage(im, sk.info.minX, sk.info.minZ, sk.info.width, sk.info.depth);
        }
        ctx.restore();
      }
    }

    // 13. 바닥 구역(GROUND_ZONES)
    if (layerAllowed(filter, "zone", st) && lists.groundZoneNodes.length) {
      for (let i = 0; i < lists.groundZoneNodes.length; i++) {
        const node = lists.groundZoneNodes[i];
        const b = node._box, c = node._c;
        if (!b || b[2] < qx0 || b[0] > qx1 || b[3] < qy0 || b[1] > qy1) continue;
        const isBak = node.zone.kind === "bakseok";
        const isSel = !!(sel && sel.kind === "groundzone" && sel.ref === node);
        if (tracePoly(ctx, c.pxs)) {
          ctx.fillStyle = isBak
            ? (isSel ? "rgba(200, 206, 212, 0.38)" : "rgba(150, 155, 160, 0.24)")
            : (isSel ? "rgba(235, 195, 130, 0.38)" : "rgba(190, 150, 95, 0.22)");
          ctx.fill();
          ctx.save();
          ctx.strokeStyle = isBak ? (isSel ? "#dfe5ea" : "#9aa0a6") : (isSel ? "#ffd9a0" : "#b9955f");
          ctx.lineWidth = (isSel ? 3.2 : 2.2) / zoom;
          if (!isSel) ctx.setLineDash([5 / zoom, 3 / zoom]);
          ctx.stroke();
          ctx.restore();
          if (zoom >= 0.08 || isSel) {
            ctx.font = `700 ${(12 * iconK).toFixed(2)}px sans-serif`;
            drawOutlinedText(ctx, c.label, c.cx, c.cy, "#fff6ea", "#4a3208", 4 * iconK);
          }
        }
      }
    }

    // 14. 자동 주택가 구역(FILL_ZONES)
    if (layerAllowed(filter, "zone", st) && lists.fillZoneNodes.length) {
      for (let i = 0; i < lists.fillZoneNodes.length; i++) {
        const node = lists.fillZoneNodes[i];
        const b = node._box, c = node._c;
        if (!b || b[2] < qx0 || b[0] > qx1 || b[3] < qy0 || b[1] > qy1) continue;
        const sType = node.zone.style;
        const isSel = !!(sel && sel.kind === "fillzone" && sel.ref === node);
        if (tracePoly(ctx, c.pxs)) {
          let fillCol, strokeCol, dash = [8 / zoom, 4 / zoom];
          if (sType === "oldapt") {
            fillCol = isSel ? "rgba(110, 180, 255, 0.32)" : "rgba(70, 150, 230, 0.18)";
            strokeCol = isSel ? "#9fd0ff" : "#4a9be8";
          } else if (sType === "empty") {
            fillCol = isSel ? "rgba(255, 96, 96, 0.3)" : "rgba(225, 52, 52, 0.16)";
            strokeCol = isSel ? "#ff9a9a" : "#e04848";
          } else if (sType === "office") {
            fillCol = isSel ? "rgba(185, 140, 255, 0.32)" : "rgba(150, 90, 230, 0.18)";
            strokeCol = isSel ? "#cfaaff" : "#a06be8";
          } else if (sType === "area") {
            fillCol = isSel ? "rgba(60, 220, 200, 0.26)" : "rgba(30, 190, 170, 0.12)";
            strokeCol = isSel ? "#7ff0e0" : "#1fbfa8";
            dash = [3 / zoom, 3 / zoom];
          } else {
            fillCol = isSel ? "rgba(255, 170, 80, 0.32)" : "rgba(240, 140, 40, 0.18)";
            strokeCol = isSel ? "#ffc27a" : "#ec8a2e";
          }
          ctx.fillStyle = fillCol;
          ctx.fill();
          ctx.save();
          ctx.strokeStyle = strokeCol;
          ctx.lineWidth = (isSel ? 3.4 : 2.4) / zoom;
          if (!isSel) ctx.setLineDash(dash);
          ctx.stroke();
          ctx.restore();
          if (zoom >= 0.05 || isSel) {
            ctx.font = `700 ${(13 * iconK).toFixed(2)}px sans-serif`;
            drawOutlinedText(ctx, c.label, c.cx, c.cy, "#fff6ea", "#4a2a08", 4 * iconK);
          }
        }
      }
    }

    // 15. 평지·경사 구역(TERRAIN_SHAPES, 1,439개 → 뷰포트 컬링!)
    if (layerAllowed(filter, "shape", st)) {
      shapeGrid.queryRect(qx0, qy0, qx1, qy1, visShapes);
      for (let i = 0; i < visShapes.length; i++) {
        const node = visShapes[i];
        const c = node._c;
        const isSel = !!(sel && sel.kind === "shape" && sel.ref === node);
        if (tracePoly(ctx, c.pxs)) {
          ctx.save();
          ctx.fillStyle = c.col;
          ctx.globalAlpha = isSel ? 0.4 : 0.28;
          ctx.fill();
          ctx.globalAlpha = 1;
          ctx.strokeStyle = isSel ? "#ffffff" : c.col;
          ctx.lineWidth = (isSel ? 4 : 2.5) / zoom;
          if (node.shape.walls === false) ctx.setLineDash([6 / zoom, 4 / zoom]);
          ctx.stroke();
          ctx.restore();
          const screenW = (node._box[2] - node._box[0]) * zoom;
          if (isSel || (st.showLabels && zoom >= 0.14 && screenW >= 42)) {
            ctx.font = `700 ${(13 * iconK).toFixed(2)}px sans-serif`;
            drawOutlinedText(ctx, c.label, c.cx, c.cy, "#111", "#fff", 3 * iconK);
          }
        }
      }
    }

    // 16. 울타리(FENCES)
    if (layerAllowed(filter, "fence", st) && lists.fenceNodes.length) {
      for (let i = 0; i < lists.fenceNodes.length; i++) {
        const node = lists.fenceNodes[i];
        const b = node._box;
        if (!b || b[2] < qx0 || b[0] > qx1 || b[3] < qy0 || b[1] > qy1) continue;
        const f = node.fence, c = node._c;
        const T = st.FENCE_TYPES[f.type] || { editorColor: "#4fc3f7", spacing: 2 };
        const isSel = !!(sel && sel.kind === "fence" && sel.ref === node);
        // 성곽 보조 표시
        if (T.hasInnerSide && c.L > 0.2) {
          const ux = (f.b[0] - f.a[0]) / c.L, uz = (f.b[1] - f.a[1]) / c.L;
          const side = f.innerSide === -1 ? -1 : 1;
          const ix = -uz * side, iz = ux * side;
          const [tax, tay] = rawToPx(f.a[0] + ix * 2.5, f.a[1] + iz * 2.5);
          const [tbx, tby] = rawToPx(f.b[0] + ix * 2.5, f.b[1] + iz * 2.5);
          ctx.save();
          ctx.strokeStyle = "rgba(224, 169, 82, 0.78)";
          ctx.lineWidth = 5 * iconK;
          ctx.lineCap = "round";
          ctx.setLineDash([5 / zoom, 3 / zoom]);
          ctx.beginPath(); ctx.moveTo(tax, tay); ctx.lineTo(tbx, tby); ctx.stroke();
          ctx.restore();
          if (zoom >= 0.22) {
            const [mx, my] = rawToPx((f.a[0] + f.b[0]) * 0.5 + ix * 3.8, (f.a[1] + f.b[1]) * 0.5 + iz * 3.8);
            ctx.font = `700 ${(10 * iconK).toFixed(2)}px sans-serif`;
            drawOutlinedText(ctx, "산책로", mx, my, "#6b4400", "#fff7e0", 3 * iconK);
          }
        } else if (T.fortressStyle === "gyeongbok" && c.L > 0.2) {
          ctx.save();
          ctx.strokeStyle = "rgba(94, 106, 124, 0.38)";
          ctx.lineWidth = Math.max(6, (T.depth || 6.0) / SCALE);
          ctx.lineCap = "butt";
          ctx.beginPath(); ctx.moveTo(c.ax, c.ay); ctx.lineTo(c.bx, c.by); ctx.stroke();
          ctx.restore();
        }
        // 기둥 눈금
        if (zoom >= 0.14) {
          const n = Math.max(1, Math.round(c.L / (T.spacing || 2)));
          const bayPx = Math.hypot(c.bx - c.ax, c.by - c.ay) / n;
          ctx.save();
          ctx.strokeStyle = "#111";
          ctx.lineWidth = 7 * iconK;
          ctx.setLineDash([1.6, Math.max(0.5, bayPx - 1.6)]);
          ctx.lineDashOffset = 0.8;
          ctx.beginPath(); ctx.moveTo(c.ax, c.ay); ctx.lineTo(c.bx, c.by); ctx.stroke();
          ctx.restore();
        }
        // 울타리 선
        ctx.save();
        ctx.strokeStyle = T.editorColor || "#4fc3f7";
        ctx.lineWidth = (isSel ? 7 : 4) * iconK;
        ctx.lineCap = "round";
        if (f.base === false) ctx.setLineDash([6 / zoom, 4 / zoom]);
        if (isSel) { ctx.shadowColor = "#fff"; ctx.shadowBlur = 6; }
        ctx.beginPath(); ctx.moveTo(c.ax, c.ay); ctx.lineTo(c.bx, c.by); ctx.stroke();
        ctx.restore();
      }
    }

    // 17. 구 지형 높이 구역·점(TERRAIN_ZONES · TERRAIN_POINTS)
    if (st.terrainUiVisible && (!filter || filter === "all" || filter === "shape")) {
      for (let i = 0; i < lists.TERRAIN_ZONES.length; i++) {
        const zn = lists.TERRAIN_ZONES[i];
        const pts = zn.poly.map(([x, z]) => rawToPx(x, z));
        if (tracePoly(ctx, pts)) {
          ctx.fillStyle = "rgba(255, 212, 0, 0.12)";
          ctx.fill();
          ctx.save();
          ctx.strokeStyle = "#e0a800";
          ctx.lineWidth = 3 / zoom;
          ctx.setLineDash([10 / zoom, 6 / zoom]);
          ctx.stroke();
          ctx.restore();
        }
      }
      for (let i = 0; i < lists.terrainNodes.length; i++) {
        const node = lists.terrainNodes[i];
        const c = node._c;
        const isSel = !!(sel && sel.kind === "terrain" && sel.ref === node);
        ctx.fillStyle = c.col;
        ctx.strokeStyle = isSel ? "#fff" : "#222";
        ctx.lineWidth = (isSel ? 3.5 : 1.5) * iconK;
        ctx.beginPath();
        ctx.arc(c.px, c.py, 12 * iconK, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.font = `700 ${(12 * iconK).toFixed(2)}px sans-serif`;
        drawOutlinedText(ctx, c.label, c.px, c.py - 14 * iconK, "#111", "#fff", 3 * iconK);
      }
    }

    // 18. 나무(TREES, 1,082개 → 뷰포트 컬링!)
    if (layerAllowed(filter, "nature", st) && zoom >= 0.06) {
      treeGrid.queryRect(qx0, qy0, qx1, qy1, visTrees);
      const rTree = 5 * iconK;
      ctx.fillStyle = "#2f7a2a";
      ctx.strokeStyle = "#1c4a1a";
      ctx.lineWidth = 1.5 * iconK;
      ctx.beginPath();
      for (let i = 0; i < visTrees.length; i++) {
        const node = visTrees[i];
        if (sel && sel.kind === "tree" && sel.ref === node) continue;
        ctx.moveTo(node.px + rTree, node.py);
        ctx.arc(node.px, node.py, rTree, 0, Math.PI * 2);
      }
      ctx.fill();
      ctx.stroke();
      if (sel && sel.kind === "tree" && sel.ref) {
        const n = sel.ref;
        ctx.fillStyle = "#2f7a2a";
        ctx.strokeStyle = "#ffffff";
        ctx.lineWidth = 3 * iconK;
        ctx.beginPath();
        ctx.arc(n.px, n.py, rTree, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }

    // 19. 건물 마커 & 라벨(PLACES, 뷰포트 컬링!)
    if (layerAllowed(filter, "place", st)) {
      placeGrid.queryRect(qx0, qy0, qx1, qy1, visPlaces);
      const rDot = 8 * iconK;
      for (let i = 0; i < visPlaces.length; i++) {
        const node = visPlaces[i];
        const p = node.place;
        const isSel = !!(sel && sel.kind === "place" && sel.ref && sel.ref.id === p.id);
        ctx.fillStyle = p.home ? "#ff4d6d" : (st.TYPE_COLOR[p.type] || "#9fb0c0");
        ctx.beginPath();
        ctx.arc(node.px, node.py, rDot, 0, Math.PI * 2);
        ctx.fill();
        if (isSel) {
          ctx.strokeStyle = "#ffffff";
          ctx.lineWidth = 3 * iconK;
          ctx.stroke();
        }
      }
      if (st.showLabels && zoom >= 0.10) {
        ctx.font = `600 ${(22 * iconK).toFixed(2)}px "Apple SD Gothic Neo", "Malgun Gothic", sans-serif`;
        const lxOff = 10 * iconK, lyOff = 1 * iconK;
        for (let i = 0; i < visPlaces.length; i++) {
          const node = visPlaces[i];
          const p = node.place;
          const isSel = !!(sel && sel.kind === "place" && sel.ref && sel.ref.id === p.id);
          if (!isSel && zoom < 0.16 && p.type === "버스정류장") continue;
          drawOutlinedText(ctx, p.name, node.px + lxOff, node.py + lyOff, "#202225", "#ffffff", 4 * iconK, "left", "middle");
        }
      } else if (sel && sel.kind === "place" && sel.ref) {
        const node = lists.placeNodes[sel.ref.id];
        if (node) {
          ctx.font = `600 ${(22 * iconK).toFixed(2)}px "Apple SD Gothic Neo", "Malgun Gothic", sans-serif`;
          drawOutlinedText(ctx, node.place.name, node.px + 10 * iconK, node.py + 1 * iconK, "#202225", "#ffffff", 4 * iconK, "left", "middle");
        }
      }
    }

    // 20. 길 중간 횡단보도·신호등(CROSSWALKS — 전체 보기에서만 표시, 도로만 보기에서는 도로 클릭 방해 안 함)
    if (layerAllowed(filter, "crosswalk", st) && lists.crossNodes.length) {
      const cwK = Math.max(iconK, (COARSE ? 12 : 8) / zoom / 9);
      for (let i = 0; i < lists.crossNodes.length; i++) {
        const node = lists.crossNodes[i];
        const c = node._c;
        if (!c || c.px < qx0 || c.px > qx1 || c.py < qy0 || c.py > qy1) continue;
        const isSel = !!(sel && sel.kind === "crosswalk" && sel.ref === node);
        ctx.save();
        ctx.fillStyle = c.bad ? "#d43d3d" : (c.off ? "#6e7681" : "rgba(31, 111, 235, 0.85)");
        ctx.strokeStyle = isSel ? "#ffd34d" : "#ffffff";
        ctx.lineWidth = (isSel ? 4 : 2) * cwK;
        if (c.bad) ctx.setLineDash([3 * cwK, 2 * cwK]);
        ctx.beginPath();
        ctx.arc(c.px, c.py, 7.5 * cwK, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.restore();
        ctx.font = `${(9 * cwK).toFixed(2)}px sans-serif`;
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(c.off ? "🚶" : "🚦", c.px, c.py);
      }
    }
    lastRenderMs = performance.now() - _t0;
    canvas.__lastRenderMs = lastRenderMs;
  }

  function scheduleRender() {
    if (!rafId) rafId = requestAnimationFrame(renderNow);
  }

  function markDirty(kind = "frame") {
    if (kind === "all") {
      dirty.roads = dirty.marks = dirty.shapes = dirty.places = dirty.trees = dirty.rivers = true;
    } else if (kind in dirty) {
      dirty[kind] = true;
    }
    scheduleRender();
  }

  // ── 고속 공간 격자 기반 히트 테스트 (상위 레이어 → 하위 레이어 순) ──
  const hitBuf = [];
  function hitTest(px, py, filterOverride = null) {
    ensureGrids();
    const { zoom } = getCamera();
    const st = getState();
    const lists = getLists();
    const filter = filterOverride || st.activeLayerFilter;
    const sel = st.selected;
    const iconK = Math.min(1, 1 / zoom);
    const touchR = COARSE ? 22 : 12;

    // 1. 길 중간 횡단보도
    if (layerAllowed(filter, "crosswalk", st) && lists.crossNodes.length) {
      const r = Math.max(15 * iconK, touchR / zoom);
      const r2 = r * r;
      for (let i = lists.crossNodes.length - 1; i >= 0; i--) {
        const node = lists.crossNodes[i];
        const c = node._c;
        if (!c) continue;
        if ((px - c.px) ** 2 + (py - c.py) ** 2 <= r2) return { kind: "crosswalk", node };
      }
    }

    // 2. 건물 마커 (점 + 라벨)
    if (layerAllowed(filter, "place", st)) {
      const r = Math.max(14 * iconK, (COARSE ? 22 : 14) / zoom);
      const r2 = r * r;
      const lblReach = st.showLabels && zoom >= 0.10 ? Math.max(r * 2, 260 * iconK) : r * 2;
      placeGrid.queryRect(px - lblReach, py - Math.max(r, 18 * iconK), px + r, py + Math.max(r, 18 * iconK), hitBuf);
      let bestPlace = null, bestD2 = r2;
      for (let i = 0; i < hitBuf.length; i++) {
        const node = hitBuf[i];
        const d2 = (px - node.px) ** 2 + (py - node.py) ** 2;
        if (d2 <= bestD2) { bestD2 = d2; bestPlace = node; }
      }
      if (bestPlace) return { kind: "place", node: bestPlace };
      if (st.showLabels && zoom >= 0.10) {
        const halfH = 12 * iconK;
        for (let i = hitBuf.length - 1; i >= 0; i--) {
          const node = hitBuf[i];
          const p = node.place;
          const isSel = !!(sel && sel.kind === "place" && sel.ref && sel.ref.id === p.id);
          if (!isSel && zoom < 0.16 && p.type === "버스정류장") continue;
          const estW = Math.min(260, Math.max(24, (p.name || "").length * 16)) * iconK;
          if (px >= node.px + 6 * iconK && px <= node.px + 10 * iconK + estW && Math.abs(py - node.py) <= halfH) {
            return { kind: "place", node };
          }
        }
      }
    }

    // 3. 나무
    if (layerAllowed(filter, "nature", st) && zoom >= 0.06) {
      const r = Math.max(10 * iconK, (COARSE ? 18 : 11) / zoom);
      const r2 = r * r;
      treeGrid.queryRect(px - r, py - r, px + r, py + r, hitBuf);
      let bestTree = null, bestD2 = r2;
      for (let i = 0; i < hitBuf.length; i++) {
        const node = hitBuf[i];
        const d2 = (px - node.px) ** 2 + (py - node.py) ** 2;
        if (d2 <= bestD2) { bestD2 = d2; bestTree = node; }
      }
      if (bestTree) return { kind: "tree", node: bestTree };
    }

    // 4. 지형 높이 점 (표시 중일 때만)
    if (st.terrainUiVisible && (!filter || filter === "all" || filter === "shape") && lists.terrainNodes.length) {
      const r = Math.max(14 * iconK, touchR / zoom);
      const r2 = r * r;
      for (let i = lists.terrainNodes.length - 1; i >= 0; i--) {
        const node = lists.terrainNodes[i];
        if ((px - node.px) ** 2 + (py - node.py) ** 2 <= r2) return { kind: "terrain", node };
      }
    }

    // 5. 울타리
    if (layerAllowed(filter, "fence", st) && lists.fenceNodes.length) {
      const r = (COARSE ? 20 : 10) / zoom;
      const r2 = r * r;
      let bestF = null, bestD2 = r2;
      for (let i = lists.fenceNodes.length - 1; i >= 0; i--) {
        const node = lists.fenceNodes[i];
        const b = node._box, c = node._c;
        if (!b || px < b[0] - r || px > b[2] + r || py < b[1] - r || py > b[3] + r) continue;
        const d2 = distSqToSeg(px, py, c.ax, c.ay, c.bx, c.by);
        if (d2 <= bestD2) { bestD2 = d2; bestF = node; }
      }
      if (bestF) return { kind: "fence", node: bestF };
    }

    // 6. 평지·경사 구역 (겹치면 더 작은 구역 우선)
    if (layerAllowed(filter, "shape", st)) {
      shapeGrid.queryRect(px, py, px, py, hitBuf);
      let bestShape = null, bestArea = Infinity;
      for (let i = 0; i < hitBuf.length; i++) {
        const node = hitBuf[i];
        const c = node._c;
        if (ptInPolyPx(px, py, c.pxs) && c.areaEst < bestArea) {
          bestArea = c.areaEst;
          bestShape = node;
        }
      }
      if (bestShape) return { kind: "shape", node: bestShape };
    }

    // 7. 자동 주택가 구역 (고르기 전엔 테두리·이름만 눌림, 고른 뒤엔 안쪽도 눌림)
    if (layerAllowed(filter, "zone", st) && lists.fillZoneNodes.length) {
      const edgeR = ((COARSE ? 26 : 14) * 0.5) / zoom;
      const edgeR2 = edgeR * edgeR;
      const lblRx = 60 * iconK, lblRy = 14 * iconK;
      for (let i = lists.fillZoneNodes.length - 1; i >= 0; i--) {
        const node = lists.fillZoneNodes[i];
        const b = node._box, c = node._c;
        if (!b || px < b[0] - edgeR || px > b[2] + edgeR || py < b[1] - edgeR || py > b[3] + edgeR) continue;
        const isSel = !!(sel && sel.kind === "fillzone" && sel.ref === node);
        if (isSel && ptInPolyPx(px, py, c.pxs)) return { kind: "fillzone", node };
        if (distSqToPolyEdge(px, py, c.pxs) <= edgeR2) return { kind: "fillzone", node };
        if (Math.abs(px - c.cx) <= lblRx && Math.abs(py - c.cy) <= lblRy) return { kind: "fillzone", node };
      }
    }

    // 8. 바닥 구역 (고르기 전엔 테두리·이름만, 고른 뒤엔 안쪽도)
    if (layerAllowed(filter, "zone", st) && lists.groundZoneNodes.length) {
      const edgeR = ((COARSE ? 26 : 14) * 0.5) / zoom;
      const edgeR2 = edgeR * edgeR;
      const lblRx = 52 * iconK, lblRy = 13 * iconK;
      for (let i = lists.groundZoneNodes.length - 1; i >= 0; i--) {
        const node = lists.groundZoneNodes[i];
        const b = node._box, c = node._c;
        if (!b || px < b[0] - edgeR || px > b[2] + edgeR || py < b[1] - edgeR || py > b[3] + edgeR) continue;
        const isSel = !!(sel && sel.kind === "groundzone" && sel.ref === node);
        if (isSel && ptInPolyPx(px, py, c.pxs)) return { kind: "groundzone", node };
        if (distSqToPolyEdge(px, py, c.pxs) <= edgeR2) return { kind: "groundzone", node };
        if (Math.abs(px - c.cx) <= lblRx && Math.abs(py - c.cy) <= lblRy) return { kind: "groundzone", node };
      }
    }

    // 9. 교차로 구역
    if (layerAllowed(filter, "zone", st) && lists.izoneNodes.length) {
      for (let i = lists.izoneNodes.length - 1; i >= 0; i--) {
        const node = lists.izoneNodes[i];
        const b = node._box, c = node._c;
        if (!b || px < b[0] || px > b[2] || py < b[1] || py > b[3]) continue;
        if (ptInPolyPx(px, py, c.pxs)) return { kind: "izone", node };
      }
    }

    // 10. 선로
    if (layerAllowed(filter, "rail", st) && lists.railNodes.length) {
      for (let i = lists.railNodes.length - 1; i >= 0; i--) {
        const node = lists.railNodes[i];
        const b = node._box, c = node._c;
        if (!c || !b || px < b[0] || px > b[2] || py < b[1] || py > b[3]) continue;
        if (ptInPolyPx(px, py, c.outline)) return { kind: "rail", node };
      }
    }

    // 11. 도로 (공간 격자 쿼리)
    if (layerAllowed(filter, "road", st)) {
      const minHit = (COARSE ? 18 : 13) / zoom;
      roadGrid.queryRect(px - minHit, py - minHit, px + minHit, py + minHit, hitBuf);
      let bestRoad = null, bestScore = Infinity;
      for (let i = 0; i < hitBuf.length; i++) {
        const node = hitBuf[i];
        const c = node._c;
        const halfHit = Math.max(c.widthPx * 0.5, minHit);
        const d2 = distSqToPolyline(px, py, c.pts);
        if (d2 <= halfHit * halfHit) {
          const score = Math.sqrt(d2) - c.style.rank * 0.3;
          if (score < bestScore) { bestScore = score; bestRoad = node; }
        }
      }
      if (bestRoad) return { kind: "road", node: bestRoad };
    }

    // 12. 아파트 단지
    if (layerAllowed(filter, "zone", st) && lists.aptNodes.length) {
      for (let i = lists.aptNodes.length - 1; i >= 0; i--) {
        const node = lists.aptNodes[i];
        const b = node._box, c = node._c;
        if (!b || px < b[0] || px > b[2] || py < b[1] || py > b[3]) continue;
        if (ptInPolyPx(px, py, c.pxs)) return { kind: "apt", node };
      }
    }

    // 13. 수동 강
    if (layerAllowed(filter, "nature", st) && lists.waterNodes.length) {
      for (let i = lists.waterNodes.length - 1; i >= 0; i--) {
        const node = lists.waterNodes[i];
        const b = node._box, c = node._c;
        if (!b || px < b[0] || px > b[2] || py < b[1] || py > b[3]) continue;
        if (ptInPolyPx(px, py, c.pxs)) return { kind: "water", node };
      }
    }

    // 14. 공원(다각형 → 사각형)
    if (layerAllowed(filter, "nature", st)) {
      for (let i = lists.parkPolyNodes.length - 1; i >= 0; i--) {
        const node = lists.parkPolyNodes[i];
        const b = node._box, c = node._c;
        if (!b || px < b[0] || px > b[2] || py < b[1] || py > b[3]) continue;
        if (ptInPolyPx(px, py, c.pxs)) return { kind: "parkpoly", node };
      }
      for (let i = lists.parkNodes.length - 1; i >= 0; i--) {
        const node = lists.parkNodes[i];
        const b = node._box, c = node._c;
        if (!b || px < b[0] || px > b[2] || py < b[1] || py > b[3]) continue;
        const dx = px - c.px, dy = py - c.py;
        const cs = Math.cos(-c.angleRad), sn = Math.sin(-c.angleRad);
        const lx = dx * cs - dy * sn, ly = dx * sn + dy * cs;
        if (Math.abs(lx) <= c.w * 0.5 && Math.abs(ly) <= c.d * 0.5) return { kind: "park", node };
      }
    }

    return null;
  }

  // 스냅·검색 가속용 공간 쿼리 API
  function queryRoadsNearRaw(rx, rz, rRaw) {
    ensureGrids();
    const [px, py] = rawToPx(rx, rz);
    const rPx = rRaw / SCALE;
    return roadGrid.queryRect(px - rPx, py - rPx, px + rPx, py + rPx, []);
  }
  function queryShapesNearRaw(rx, rz, rRaw) {
    ensureGrids();
    const [px, py] = rawToPx(rx, rz);
    const rPx = rRaw / SCALE;
    return shapeGrid.queryRect(px - rPx, py - rPx, px + rPx, py + rPx, []);
  }

  const ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(() => scheduleRender()) : null;
  if (ro) ro.observe(stageWrap);

  return {
    scheduleRender,
    renderNow,
    markDirty,
    hitTest,
    queryRoadsNearRaw,
    queryShapesNearRaw,
    refreshRoadCache,
    updateRoadNode,
    addRoadNodeToGrid,
    refreshPlaceCache,
    refreshShapeCache,
    refreshTreeCache,
    refreshFenceCache,
    refreshParkCache,
    refreshParkPolyCache,
    refreshWaterCache,
    refreshZoneCache,
    refreshAptCache,
    refreshFillZoneCache,
    refreshGroundZoneCache,
    refreshRailCache,
    refreshCrossCache,
    refreshTerrainCache,
    getStats: () => ({
      viewW, viewH, dpr, marksVersion, lastRenderMs,
      visRoads: visRoads.length, visMarks: visMarks.length, visShapes: visShapes.length, visPlaces: visPlaces.length, visSkies: visSkies.length,
    }),
  };
}
