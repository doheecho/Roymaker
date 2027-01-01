// ── 맵 에디터 기준 지도: 국토교통부 브이월드 WMTS(EPSG:3857) 타일 ──
// 화면에 보이는 타일만 그때그때 불러와 그린다. 그림을 저장소나 게임 파일에 저장하지 않는다(브이월드는 출처를 밝힌 화면 표출용).
// 인증키는 각자 발급받아 맵 에디터에 넣는다 — 이 기기(localStorage)에만 남고 저장소에는 들어가지 않는다.
//
// 게임 raw 좌표는 Web Mercator에 배율을 곱한 값이라(terrain_align.js) 타일을 펴거나 이어 붙일 필요 없이 바로 얹힌다:
//   raw = (Web Mercator − WM_ORIGIN) × TERRAIN_ALIGN.scale + offset + VWORLD_SHIFT
export const VWORLD_ATTRIBUTION = "지도: 공간정보 오픈플랫폼(브이월드), 국토교통부";
const WM_ORIGIN = [14140452.565, 4516947.625]; // tools/ngii_dem_to_glb.py와 같은 값
const WM_HALF = Math.PI * 6378137;
// 게임의 건물·도로는 예전 네이버 배경에 맞춰 놓았는데, 그 배경은 금호동 둘레에서 실제 좌표보다 동서 −1.5m, 남북 −15m(북쪽) 옮겨져 있다
// (2027-01-02, 금호사거리~응봉산에서 그림을 겹쳐 잼). 이미 놓은 것과 맞도록 브이월드도 같은 만큼 옮긴다(단위 raw, +x 동쪽 / +z 남쪽).
export const VWORLD_SHIFT = { x: -2, z: -23 };
const LAYERS = {
  sat: [["Satellite", "jpeg"]],
  hybrid: [["Satellite", "jpeg"], ["Hybrid", "png"]],
  base: [["Base", "png"]],
};
const MIN_Z = 6, MAX_Z = 19;
const MAX_TILES = 96;       // 한 층에 한 번에 그리는 타일 수 — 넘으면 한 단계 거친 타일로
const MAX_CONCURRENT = 10;
const CACHE_LIMIT = 600;

export function createVworldLayer({ rawToPx, align, onUpdate, onStatus }) {
  const cache = new Map(); // "층/z/y/x" → { img, state }
  let key = "", kind = "", inFlight = 0, queue = [], okCount = 0, failCount = 0, failed = false, shift = { x: 0, z: 0 };
  const A = (mx) => (mx - WM_ORIGIN[0]) * align.scale + align.offsetX + VWORLD_SHIFT.x + shift.x;
  const B = (my) => (WM_ORIGIN[1] - my) * align.scale + align.offsetZ + VWORLD_SHIFT.z + shift.z;
  const tileMx = (x, z) => (x / 2 ** z) * 2 * WM_HALF - WM_HALF;
  const tileMy = (y, z) => WM_HALF - (y / 2 ** z) * 2 * WM_HALF;
  const tilePx = (x, y, z) => rawToPx(A(tileMx(x, z)), B(tileMy(y, z)));

  function reset() { queue = []; cache.clear(); okCount = failCount = 0; failed = false; }
  function pump() {
    while (inFlight < MAX_CONCURRENT && queue.length) {
      const [id, layer, ext, z, y, x] = queue.shift();
      if (cache.has(id)) continue;
      const rec = { img: new Image(), state: "loading" }, usedKey = key;
      cache.set(id, rec);
      inFlight++;
      const done = (ok) => {
        inFlight--;
        rec.state = ok ? "ready" : "error";
        if (usedKey === key) {
          if (ok) { okCount++; if (okCount === 1) onStatus?.("ok"); }
          else if (++failCount === 6 && !okCount) { failed = true; queue = []; onStatus?.("fail"); } // 인증키·주소가 안 맞음: 더 부르지 않는다
        }
        pump();
        if (ok) onUpdate();
      };
      rec.img.decoding = "async";
      rec.img.onload = () => done(true);
      rec.img.onerror = () => done(false);
      rec.img.src = `https://api.vworld.kr/req/wmts/1.0.0/${encodeURIComponent(key)}/${layer}/${z}/${y}/${x}.${ext}`;
    }
  }
  function ready(id) {
    const rec = cache.get(id);
    if (rec?.state !== "ready") return null;
    cache.delete(id); cache.set(id, rec); // 최근에 쓴 것을 뒤로
    return rec.img;
  }
  // 아직 안 온 타일 자리는 이미 받은 거친 타일을 늘려서 메운다
  function drawParent(ctx, layer, z, y, x, px0, py0, w, h) {
    for (let d = 1; d <= 5 && z - d >= MIN_Z; d++) {
      const img = ready(`${layer}/${z - d}/${y >> d}/${x >> d}`);
      if (!img) continue;
      const n = 1 << d, s = img.naturalWidth / n;
      ctx.drawImage(img, (x & (n - 1)) * s, (y & (n - 1)) * s, s, s, px0, py0, w, h);
      return;
    }
  }
  // view: 지도 px 범위, pxPerMapPx: 지도 1px이 화면에서 차지하는 실제 픽셀 수
  function draw(ctx, [vx0, vy0, vx1, vy1], pxPerMapPx) {
    if (!kind || !key || failed) return;
    const [ox, oy] = tilePx(0, 0, 0), [ex] = tilePx(1, 1, 0), world = ex - ox; // 세계 전체가 지도 px로 몇인지(정사각형)
    let z = Math.round(Math.log2((world * pxPerMapPx) / 256) + 0.15), r;
    z = Math.max(MIN_Z, Math.min(MAX_Z, z));
    for (; ; z--) {
      const t = world / 2 ** z;
      r = { t, x0: Math.floor((vx0 - ox) / t), x1: Math.floor((vx1 - ox) / t), y0: Math.floor((vy0 - oy) / t), y1: Math.floor((vy1 - oy) / t) };
      if (z <= MIN_Z || (r.x1 - r.x0 + 1) * (r.y1 - r.y0 + 1) <= MAX_TILES) break;
    }
    const cx = (r.x0 + r.x1) / 2, cy = (r.y0 + r.y1) / 2, want = [], seam = 0.5 / pxPerMapPx, n = 2 ** z;
    for (const [layer, ext] of LAYERS[kind]) {
      for (let y = Math.max(0, r.y0); y <= Math.min(n - 1, r.y1); y++) {
        for (let x = Math.max(0, r.x0); x <= Math.min(n - 1, r.x1); x++) {
          const id = `${layer}/${z}/${y}/${x}`, px0 = ox + x * r.t, py0 = oy + y * r.t, e = ext === "jpeg" ? seam : 0; // 이음새 실금 막기
          const img = ready(id);
          if (img) ctx.drawImage(img, px0, py0, r.t + e, r.t + e);
          else {
            drawParent(ctx, layer, z, y, x, px0, py0, r.t + e, r.t + e);
            if (!cache.has(id)) want.push([id, layer, ext, z, y, x]);
          }
        }
      }
    }
    queue = want.sort((a, b) => Math.hypot(a[5] - cx, a[4] - cy) - Math.hypot(b[5] - cx, b[4] - cy)); // 지금 화면에 필요한 것만, 가운데부터
    pump();
    for (const id of cache.keys()) { if (cache.size <= CACHE_LIMIT) break; if (cache.get(id).state !== "loading") cache.delete(id); }
  }
  return {
    draw,
    setKey(k) { const v = (k || "").trim(); if (v !== key) { key = v; reset(); } },
    setKind(k) { kind = LAYERS[k] ? k : ""; },
    setShift(s) { shift = { x: Number(s?.x) || 0, z: Number(s?.z) || 0 }; },
    get active() { return !!(kind && key) && !failed; } // 꺼져 있거나 못 불러오면 에디터가 예전 배경을 대신 그린다,
  };
}
