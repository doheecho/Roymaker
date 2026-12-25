// 지도 에디터 — 평지·경사 구역(단차) 3D 미리보기 창
// 게임과 같은 계산(terrain_shapes.js)으로 고른 구역 주변의 땅을 세우고, 구역을 고치는 즉시 다시 그린다.
// · 지형: models/GameMap_ngii.glb(에디터가 이미 불러 둔 것)의 높이 + 위성 사진
// · 구역 가장자리는 게임처럼 잘게 나눠 높이를 맞추고, 안팎 높이 차가 있으면 옹벽을 세운다
// · 도로(회색 띠)·울타리(노란 띠)·건물(기둥+이름)을 같이 얹어 경계가 맞는지 본다
// 단위는 전부 raw(m), 높이는 우리집 = 0.
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { KTX2Loader } from "three/addons/loaders/KTX2Loader.js";
import * as TS from "./terrain_shapes.js?v=20261225ok";

export function createShapePreview(ctx) {
  // ── 창 ──
  const wrap = document.createElement("div");
  wrap.id = "preview3d";
  wrap.innerHTML = `
    <div class="p3-head">
      <b>🧊 3D 보기</b>
      <label title="높이를 부풀려 단차를 잘 보이게 합니다(게임은 ×1)">높이 <select class="p3-ex"><option value="1">×1 (게임과 같게)</option><option value="1.5">×1.5</option><option value="2">×2</option><option value="3">×3</option></select></label>
      <label title="건물 3D 모델(models/*.glb)을 게임처럼 올립니다"><input type="checkbox" class="p3-models" checked /> 건물 모델</label>
      <label title="끄면 지금 보이는 자리에 머뭅니다"><input type="checkbox" class="p3-follow" checked /> 선택 따라가기</label>
      <button type="button" class="p3-here" title="지금 화면 가운데를 중심으로 주변을 다시 세웁니다">📍 이 자리 기준</button>
      <button type="button" class="p3-frame" title="고른 구역(또는 범위)이 화면에 꽉 차게">⤢ 맞추기</button>
    </div>
    <div class="p3-view"><canvas></canvas><div class="p3-labels"></div>
      <div class="p3-hud"></div><div class="p3-hover"></div><div class="p3-msg"></div>
      <div class="p3-hctl" hidden>
        <div class="p3-hname"></div>
        <div class="p3-hrow"><button data-d="-1">−1</button><button data-d="-0.1">−0.1</button><b class="p3-hval"></b><button data-d="0.1">+0.1</button><button data-d="1">+1</button></div>
        <div class="p3-hnote">구역 전체 높이(경사면은 꼭짓점 높이를 같이 옮김)</div>
      </div>
      <div class="p3-help">왼쪽 끌기 회전 · 오른쪽 끌기 이동 · 휠 확대 · 구역 클릭 = 선택</div></div>`;
  ctx.host.insertBefore(wrap, ctx.before || null);
  const view = wrap.querySelector(".p3-view");
  const canvas = wrap.querySelector("canvas");
  const labelsEl = wrap.querySelector(".p3-labels");
  const hudEl = wrap.querySelector(".p3-hud");
  const hoverEl = wrap.querySelector(".p3-hover");
  const msgEl = wrap.querySelector(".p3-msg");
  const exSel = wrap.querySelector(".p3-ex");
  const followCb = wrap.querySelector(".p3-follow");
  const modelsCb = wrap.querySelector(".p3-models");
  const hctl = wrap.querySelector(".p3-hctl");
  const hname = wrap.querySelector(".p3-hname");
  const hval = wrap.querySelector(".p3-hval");
  try { exSel.value = localStorage.getItem("preview3dEx") || "1"; } catch (e) { /* 없음 */ }

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
  renderer.setPixelRatio(Math.min(2, window.devicePixelRatio || 1));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xbfd8ec);
  const camera = new THREE.PerspectiveCamera(45, 1, 0.5, 20000);
  camera.position.set(0, 200, 200);
  const controls = new OrbitControls(camera, canvas);
  controls.enableDamping = true;
  controls.dampingFactor = 0.12;
  controls.maxPolarAngle = Math.PI * 0.495;
  controls.screenSpacePanning = false;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8070, 1.6));
  const sun = new THREE.DirectionalLight(0xffffff, 1.4);
  sun.position.set(-0.5, 1, 0.35);
  scene.add(sun);
  const root = new THREE.Group(); // 높이 부풀리기는 이 묶음의 scale.y로
  scene.add(root);

  // ── 지형 조각마다 위성 사진 UV = x·z의 1차식(지형 GLB는 위에서 내려다본 사진을 평면으로 붙였다) ──
  const tiles = ctx.terrain.meshes.map((mesh) => {
    const g = mesh.geometry, pos = g.attributes.position, uv = g.attributes.uv;
    mesh.updateMatrixWorld(true);
    const v = new THREE.Vector3();
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    // 최소제곱: [x z 1] → u, v
    const A = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], bu = [0, 0, 0], bv = [0, 0, 0];
    const step = Math.max(1, Math.floor(pos.count / 4000));
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(mesh.matrixWorld);
      x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); z0 = Math.min(z0, v.z); z1 = Math.max(z1, v.z);
      if (!uv || i % step) continue;
      const r = [v.x, v.z, 1], U = uv.getX(i), V = uv.getY(i);
      for (let a = 0; a < 3; a++) { for (let b = 0; b < 3; b++) A[a][b] += r[a] * r[b]; bu[a] += r[a] * U; bv[a] += r[a] * V; }
    }
    const cu = solve3(A, bu), cv = solve3(A, bv);
    const map = mesh.material && mesh.material.map ? mesh.material.map : null;
    const mat = new THREE.MeshLambertMaterial({ map, color: map ? 0xffffff : 0x9fb58a });
    return { box: [x0, z0, x1, z1], cu, cv, mat, area: (x1 - x0) * (z1 - z0) };
  });
  function tileAt(x, z) {
    let best = -1, bestArea = Infinity;
    tiles.forEach((t, i) => {
      const [x0, z0, x1, z1] = t.box;
      if (x >= x0 && x <= x1 && z >= z0 && z <= z1 && t.area < bestArea) { best = i; bestArea = t.area; }
    });
    return best < 0 ? 0 : best;
  }

  const baseY = (x, z) => {
    const v = ctx.terrain.sample(x, z);
    return v == null ? 0 : v - ctx.terrain.originY;
  };

  const wallMat = new THREE.MeshLambertMaterial({ color: 0xd9d2c3, side: THREE.DoubleSide });
  const wallSelMat = new THREE.MeshLambertMaterial({ color: 0xf0b45a, side: THREE.DoubleSide });
  const roadMat = new THREE.MeshBasicMaterial({ color: 0x3a3d44, side: THREE.DoubleSide, transparent: true, opacity: 0.55, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  const fenceMat = new THREE.MeshBasicMaterial({ color: 0xffd23f, side: THREE.DoubleSide, transparent: true, opacity: 0.8 });
  const fortMat = new THREE.MeshLambertMaterial({ color: 0xb9b6ac, side: THREE.DoubleSide });
  const fortTrailMat = new THREE.MeshBasicMaterial({ color: 0xc9964c, side: THREE.DoubleSide, transparent: true, opacity: 0.88, polygonOffset: true, polygonOffsetFactor: -1 });
  const gbWallMat = new THREE.MeshLambertMaterial({ color: 0xb9b2a1, side: THREE.DoubleSide });
  const gbRoofMat = new THREE.MeshLambertMaterial({ color: 0x2c3440, side: THREE.DoubleSide });
  const gbGableMat = new THREE.MeshLambertMaterial({ color: 0xdeddd7, side: THREE.DoubleSide });
  const placeMat = new THREE.MeshLambertMaterial({ color: 0xf2efe8, transparent: true, opacity: 0.7 });
  const outlineMat = new THREE.LineBasicMaterial({ color: 0xffe14d, depthTest: false, transparent: true });

  let shapes = [];
  let built = null; // { box, focusKey, terrainMeshes, labels: [{pos, text, cls}] }
  let dirty = true, lastBuild = 0, lastSig = "", lastFocusKey = null, isOpen = false, raf = 0;

  // ── 고른 구역 주변 범위 ──
  let hereOverride = null; // "📍 이 자리 기준"으로 정한 중심 { box, key }
  function focusBox() {
    let f = ctx.getFocus();
    if (hereOverride && f.shapeIndex < 0) f = hereOverride;
    else if (hereOverride && f.key !== hereOverride.fromKey) hereOverride = null;
    let box = f.box;
    const w = box[2] - box[0], h = box[3] - box[1];
    const pad = Math.max(40, 0.3 * Math.max(w, h));
    box = [box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad];
    // 너무 크면 가운데 800m만
    const MAXS = 800;
    const cx = (box[0] + box[2]) / 2, cz = (box[1] + box[3]) / 2;
    if (box[2] - box[0] > MAXS) { box[0] = cx - MAXS / 2; box[2] = cx + MAXS / 2; }
    if (box[3] - box[1] > MAXS) { box[1] = cz - MAXS / 2; box[3] = cz + MAXS / 2; }
    return { box, key: f.key, shapeIndex: f.shapeIndex };
  }

  function clearBuilt() {
    while (root.children.length) {
      const o = root.children.pop();
      o.traverse((c) => { if (c.geometry) c.geometry.dispose(); });
    }
  }

  function rebuild() {
    lastBuild = performance.now();
    dirty = false;
    const F = focusBox();
    const [bx0, bz0, bx1, bz1] = F.box;
    shapes = TS.prepareTerrainShapes(ctx.getShapes(), { THREE, scale: 1, baseY });
    const selSi = shapes.findIndex((S) => S.src === F.shapeIndex);
    const heightAt = (x, z) => { const h = TS.shapeHeightAt(shapes, x, z, -1); return h !== null ? h : baseY(x, z); };
    const region = (x, z) => { const h = TS.shapeHitAt(shapes, x, z, -1); return h ? h.si * 1000 + (shapes[h.si].flat ? 0 : h.ti) : -1; };
    const near = shapes.filter((S) => S.box[2] >= bx0 && S.box[0] <= bx1 && S.box[3] >= bz0 && S.box[1] <= bz1).map((S) => S.box);
    clearBuilt();

    // ── 땅: 격자 삼각형 → 구역 경계를 걸치는 것만 게임처럼 잘게(0.6m) 나눈다 ──
    const size = Math.max(bx1 - bx0, bz1 - bz0);
    const step = Math.max(2, size / 110);
    const nx = Math.ceil((bx1 - bx0) / step), nz = Math.ceil((bz1 - bz0) / step);
    const perTile = new Map();
    const SMALL = 0.6, BIG = 6, WALL_MIN = TS.SHAPE_WALL_MIN_RAW, pad = 2;
    const nearShape = (A, B, C) => {
      const x0 = Math.min(A[0], B[0], C[0]) - pad, x1 = Math.max(A[0], B[0], C[0]) + pad;
      const z0 = Math.min(A[1], B[1], C[1]) - pad, z1 = Math.max(A[1], B[1], C[1]) + pad;
      return near.some(([a0, c0, a1, c1]) => x1 >= a0 && x0 <= a1 && z1 >= c0 && z0 <= c1);
    };
    const len2 = (A, B) => (A[0] - B[0]) ** 2 + (A[1] - B[1]) ** 2;
    const mid = (A, B) => [(A[0] + B[0]) / 2, (A[1] + B[1]) / 2];
    let triCount = 0;
    const out = (A, B, C, ys) => {
      const ti = tileAt((A[0] + B[0] + C[0]) / 3, (A[1] + B[1] + C[1]) / 3);
      let arr = perTile.get(ti);
      if (!arr) perTile.set(ti, (arr = []));
      arr.push(A[0], ys[0], A[1], C[0], ys[2], C[1], B[0], ys[1], B[1]); // 윗면이 위를 보게(반시계)
      triCount++;
    };
    const emit = (A, B, C, depth, touched) => {
      const ab = len2(A, B), bc = len2(B, C), ca = len2(C, A), m = Math.max(ab, bc, ca);
      const isNear = touched || nearShape(A, B, C);
      let split = false;
      if (isNear && depth < 16 && triCount < 400000) {
        if (m > BIG * BIG) split = true;
        else if (m > SMALL * SMALL) {
          const ra = region(A[0], A[1]), rb = region(B[0], B[1]), rc = region(C[0], C[1]);
          if (ra !== rb || ra !== rc) split = true;
        }
      }
      if (!split) {
        const ys = [heightAt(A[0], A[1]), heightAt(B[0], B[1]), heightAt(C[0], C[1])];
        if (isNear) {
          const ra = region(A[0], A[1]), rb = region(B[0], B[1]), rc = region(C[0], C[1]);
          const minY = Math.min(...ys), maxY = Math.max(...ys);
          if ((ra >= 0 || rb >= 0 || rc >= 0) && maxY - minY >= WALL_MIN && (ra !== rb || ra !== rc)) ys.fill(minY);
        }
        out(A, B, C, ys);
        return;
      }
      if (m === ab) { const M = mid(A, B); emit(A, M, C, depth + 1, true); emit(M, B, C, depth + 1, true); }
      else if (m === bc) { const M = mid(B, C); emit(A, B, M, depth + 1, true); emit(A, M, C, depth + 1, true); }
      else { const M = mid(C, A); emit(A, B, M, depth + 1, true); emit(M, B, C, depth + 1, true); }
    };
    for (let i = 0; i < nx; i++) {
      for (let j = 0; j < nz; j++) {
        const x0 = bx0 + i * step, x1 = Math.min(bx1, x0 + step), z0 = bz0 + j * step, z1 = Math.min(bz1, z0 + step);
        const P00 = [x0, z0], P10 = [x1, z0], P01 = [x0, z1], P11 = [x1, z1];
        emit(P00, P10, P11, 0, false);
        emit(P00, P11, P01, 0, false);
      }
    }
    const terrainMeshes = [];
    perTile.forEach((arr, ti) => {
      const t = tiles[ti];
      const uvs = new Float32Array((arr.length / 3) * 2);
      for (let k = 0, q = 0; k < arr.length; k += 3, q += 2) {
        const x = arr[k], z = arr[k + 2];
        uvs[q] = t.cu[0] * x + t.cu[1] * z + t.cu[2];
        uvs[q + 1] = t.cv[0] * x + t.cv[1] * z + t.cv[2];
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(arr, 3));
      geo.setAttribute("uv", new THREE.BufferAttribute(uvs, 2));
      geo.computeVertexNormals();
      const mesh = new THREE.Mesh(geo, t.mat);
      root.add(mesh);
      terrainMeshes.push(mesh);
    });

    // ── 옹벽 ──
    const inBox = (x, z, m = 0) => x >= bx0 - m && x <= bx1 + m && z >= bz0 - m && z <= bz1 + m;
    const segs = TS.shapeWallSegments(shapes, baseY).filter((s) => inBox(s.ax, s.az) || inBox(s.bx, s.bz));
    let maxWall = 0, selMaxWall = 0;
    const wallPos = [[], []];
    segs.forEach((s) => {
      const o = 0.01;
      const ax = s.ax + s.nx * o, az = s.az + s.nz * o, bx = s.bx + s.nx * o, bz = s.bz + s.nz * o;
      const tA = Math.max(s.aIn, s.aOut), bA = Math.min(s.aIn, s.aOut) - 0.02;
      const tB = Math.max(s.bIn, s.bOut), bB = Math.min(s.bIn, s.bOut) - 0.02;
      const hh = Math.max(tA - bA, tB - bB);
      maxWall = Math.max(maxWall, hh);
      const sel = s.si === selSi;
      if (sel) selMaxWall = Math.max(selMaxWall, hh);
      wallPos[sel ? 1 : 0].push(ax, bA, az, bx, bB, bz, bx, tB, bz, ax, bA, az, bx, tB, bz, ax, tA, az);
    });
    [[wallPos[0], wallMat], [wallPos[1], wallSelMat]].forEach(([arr, mat]) => {
      if (!arr.length) return;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(arr, 3));
      geo.computeVertexNormals();
      root.add(new THREE.Mesh(geo, mat));
    });

    // ── 도로(회색 띠) ──
    const roadPos = [];
    (ctx.getRoads() || []).forEach((seg) => {
      if (!seg || !seg.a || !seg.b) return;
      const pts = ctx.roadPolyline(seg);
      if (!pts || pts.length < 2) return;
      if (!pts.some(([x, z]) => inBox(x, z, 30))) return;
      const half = (seg.width || 10) / 2;
      // 2m 간격으로 다시 찍기
      const dense = [];
      for (let k = 0; k < pts.length - 1; k++) {
        const a = pts[k], b = pts[k + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
        const n = Math.max(1, Math.ceil(L / 2));
        for (let q = 0; q < n; q++) dense.push([a[0] + ((b[0] - a[0]) * q) / n, a[1] + ((b[1] - a[1]) * q) / n]);
      }
      dense.push(pts[pts.length - 1]);
      let prevL = null, prevR = null;
      dense.forEach((p, k) => {
        const p0 = dense[Math.max(0, k - 1)], p1 = dense[Math.min(dense.length - 1, k + 1)];
        const dx = p1[0] - p0[0], dz = p1[1] - p0[1], l = Math.hypot(dx, dz) || 1;
        const qx = -dz / l * half, qz = dx / l * half;
        const L = [p[0] + qx, p[1] + qz], R = [p[0] - qx, p[1] - qz];
        const yl = heightAt(L[0], L[1]) + 0.12, yr = heightAt(R[0], R[1]) + 0.12;
        const curL = [L[0], yl, L[1]], curR = [R[0], yr, R[1]];
        if (prevL && (inBox(p[0], p[1], 5))) roadPos.push(...prevL, ...curL, ...prevR, ...prevR, ...curL, ...curR);
        prevL = curL; prevR = curR;
      });
    });
    // 🚆 선로: 자갈 바닥 띠와 레일(가는 띠) — 높이는 땅을 그대로 따라 대강 보여 준다(게임에서는 완만하게 고른다)
    const railBed = [], railTop = [];
    (ctx.getRails ? ctx.getRails() : []).forEach((R) => {
      const yAt = (x, z) => heightAt(x, z) + (R.up || 0);
      for (let k = 0; k < R.left.length - 1; k++) {
        const a = R.left[k], b = R.right[k], c = R.right[k + 1], d = R.left[k + 1];
        if (!inBox(a[0], a[1], 5) && !inBox(b[0], b[1], 5)) continue;
        const ya = yAt(...a) + 0.35, yb = yAt(...b) + 0.35, yc = yAt(...c) + 0.35, yd = yAt(...d) + 0.35;
        railBed.push(a[0], ya, a[1], b[0], yb, b[1], c[0], yc, c[1], a[0], ya, a[1], c[0], yc, c[1], d[0], yd, d[1]);
        R.strips.forEach((S) => {
          const p = S[k], q = S[k + 1], l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, nx = -(q[1] - p[1]) / l, nz = (q[0] - p[0]) / l;
          const y0 = Math.max(yAt(...p), (ya + yb) / 2 - 0.35) + 0.6, y1 = Math.max(yAt(...q), (yc + yd) / 2 - 0.35) + 0.6;
          [-1.05, 1.05].forEach((o) => { const P = (v, s) => [v[0] + nx * (o + s), v[1] + nz * (o + s)], A = P(p, -0.12), B = P(p, 0.12), C = P(q, 0.12), D = P(q, -0.12); railTop.push(A[0], y0, A[1], B[0], y0, B[1], C[0], y1, C[1], A[0], y0, A[1], C[0], y1, C[1], D[0], y1, D[1]); });
        });
      }
    });
    [[railBed, 0x8f857a, 2], [railTop, 0x4a3328, 3]].forEach(([arr, color, order]) => {
      if (!arr.length) return;
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(arr, 3));
      geo.computeVertexNormals();
      const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color, roughness: 0.9, side: THREE.DoubleSide }));
      m.renderOrder = order;
      root.add(m);
    });
    if (roadPos.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(roadPos, 3));
      const m = new THREE.Mesh(geo, roadMat);
      m.renderOrder = 2;
      root.add(m);
    }

    // ── 울타리(노란 띠, 1.2m) + 한양도성 성곽(회색 성벽 + 내부 황토 산책로) + 경복궁 성곽(폭 6m 체성 + 7.26m 맞배 기와지붕) ──
    const fencePos = [];
    const fortPos = [];
    const fortTrailPos = [];
    const gbWallPos = [];
    const gbRoofPos = [];
    const gbGablePos = [];
    const pushQuad = (arr, a, b, c, d) => { arr.push(...a, ...b, ...c, ...a, ...c, ...d); };
    (ctx.getFences() || []).forEach((f) => {
      if (!f || !f.a || !f.b) return;
      if (!inBox(f.a[0], f.a[1], 10) && !inBox(f.b[0], f.b[1], 10)) return;
      const dx = f.b[0] - f.a[0], dz = f.b[1] - f.a[1];
      const L = Math.hypot(dx, dz);
      if (L < 0.2) return;
      if (f.type === "gyeongbok_wall") {
        const ux = dx / L, uz = dz / L;
        const lx = -uz, lz = ux;
        const hw = 3.0, hr = 3.63, bodyH = 5.4, roofH = 1.44;
        const n = Math.max(1, Math.ceil(L / 7.5));
        for (let k = 0; k < n; k++) {
          const x0 = f.a[0] + (dx * k) / n, z0 = f.a[1] + (dz * k) / n;
          const x1 = f.a[0] + (dx * (k + 1)) / n, z1 = f.a[1] + (dz * (k + 1)) / n;
          const y0 = Math.max(heightAt(x0, z0), heightAt(x0 + lx * 2.5, z0 + lz * 2.5), heightAt(x0 - lx * 2.5, z0 - lz * 2.5));
          const y1 = Math.max(heightAt(x1, z1), heightAt(x1 + lx * 2.5, z1 + lz * 2.5), heightAt(x1 - lx * 2.5, z1 - lz * 2.5));
          const b0 = y0 - 1.5, b1 = y1 - 1.5;
          const t0 = y0 + bodyH, t1 = y1 + bodyH;
          const p0L = [x0 + lx * hw, t0, z0 + lz * hw], p0R = [x0 - lx * hw, t0, z0 - lz * hw];
          const p1L = [x1 + lx * hw, t1, z1 + lz * hw], p1R = [x1 - lx * hw, t1, z1 - lz * hw];
          const q0L = [x0 + lx * hw, b0, z0 + lz * hw], q0R = [x0 - lx * hw, b0, z0 - lz * hw];
          const q1L = [x1 + lx * hw, b1, z1 + lz * hw], q1R = [x1 - lx * hw, b1, z1 - lz * hw];
          pushQuad(gbWallPos, q0L, q1L, p1L, p0L);
          pushQuad(gbWallPos, q1R, q0R, p0R, p1R);
          if (k === 0) pushQuad(gbWallPos, q0R, q0L, p0L, p0R);
          if (k === n - 1) pushQuad(gbWallPos, q1L, q1R, p1R, p1L);
          // 맞배 기와지붕 양측 사면
          const r0L = [x0 + lx * hr, t0 - 0.05, z0 + lz * hr], r0R = [x0 - lx * hr, t0 - 0.05, z0 - lz * hr];
          const r1L = [x1 + lx * hr, t1 - 0.05, z1 + lz * hr], r1R = [x1 - lx * hr, t1 - 0.05, z1 - lz * hr];
          const top0 = [x0, t0 + roofH, z0], top1 = [x1, t1 + roofH, z1];
          pushQuad(gbRoofPos, r0L, r1L, top1, top0);
          pushQuad(gbRoofPos, top0, top1, r1R, r0R);
          if (k === 0) gbGablePos.push(...p0R, ...p0L, ...top0);
          if (k === n - 1) gbGablePos.push(...p1L, ...p1R, ...top1);
        }
        return;
      }
      if (f.type === "hanyang_wall") {
        const ux = dx / L, uz = dz / L;
        const side = f.innerSide === -1 ? -1 : 1;
        const ix = -uz * side, iz = ux * side;
        const n = Math.max(1, Math.ceil(L / 3.4));
        for (let k = 0; k < n; k++) {
          const x0 = f.a[0] + (dx * k) / n, z0 = f.a[1] + (dz * k) / n;
          const x1 = f.a[0] + (dx * (k + 1)) / n, z1 = f.a[1] + (dz * (k + 1)) / n;
          const ym0 = heightAt(x0, z0), yi0 = heightAt(x0 + ix * 2.2, z0 + iz * 2.2), yo0 = heightAt(x0 - ix * 1.4, z0 - iz * 1.4);
          const ym1 = heightAt(x1, z1), yi1 = heightAt(x1 + ix * 2.2, z1 + iz * 2.2), yo1 = heightAt(x1 - ix * 1.4, z1 - iz * 1.4);
          const b0 = Math.min(yo0, ym0, yi0) - 1.0, b1 = Math.min(yo1, ym1, yi1) - 1.0;
          const t0 = Math.max(yi0, ym0), t1 = Math.max(yi1, ym1);
          const top0 = Math.max(t0 + 1.8, yo0 + 3.45), top1 = Math.max(t1 + 1.8, yo1 + 3.45);
          fortPos.push(x0, b0, z0, x1, b1, z1, x1, top1, z1, x0, b0, z0, x1, top1, z1, x0, top0, z0);
          // 내부 산책로 띠(내부 +1.4m ~ +3.6m)
          const iax0 = x0 + ix * 1.4, iaz0 = z0 + iz * 1.4, ibx0 = x0 + ix * 3.6, ibz0 = z0 + iz * 3.6;
          const iax1 = x1 + ix * 1.4, iaz1 = z1 + iz * 1.4, ibx1 = x1 + ix * 3.6, ibz1 = z1 + iz * 3.6;
          fortTrailPos.push(iax0, t0 + 0.1, iaz0, ibx0, t0 + 0.1, ibz0, ibx1, t1 + 0.1, ibz1, iax0, t0 + 0.1, iaz0, ibx1, t1 + 0.1, ibz1, iax1, t1 + 0.1, iaz1);
        }
        return;
      }
      const n = Math.max(1, Math.ceil(L / 1.5));
      for (let k = 0; k < n; k++) {
        const x0 = f.a[0] + (dx * k) / n, z0 = f.a[1] + (dz * k) / n;
        const x1 = f.a[0] + (dx * (k + 1)) / n, z1 = f.a[1] + (dz * (k + 1)) / n;
        const y0 = heightAt(x0, z0), y1 = heightAt(x1, z1);
        fencePos.push(x0, y0, z0, x1, y1, z1, x1, y1 + 1.2, z1, x0, y0, z0, x1, y1 + 1.2, z1, x0, y0 + 1.2, z0);
      }
    });
    if (fencePos.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(fencePos, 3));
      root.add(new THREE.Mesh(geo, fenceMat));
    }
    if (fortPos.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(fortPos, 3));
      geo.computeVertexNormals();
      root.add(new THREE.Mesh(geo, fortMat));
    }
    if (fortTrailPos.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(fortTrailPos, 3));
      root.add(new THREE.Mesh(geo, fortTrailMat));
    }
    if (gbWallPos.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(gbWallPos, 3));
      geo.computeVertexNormals();
      root.add(new THREE.Mesh(geo, gbWallMat));
    }
    if (gbRoofPos.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(gbRoofPos, 3));
      geo.computeVertexNormals();
      root.add(new THREE.Mesh(geo, gbRoofMat));
    }
    if (gbGablePos.length) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(gbGablePos, 3));
      geo.computeVertexNormals();
      root.add(new THREE.Mesh(geo, gbGableMat));
    }

    // ── 건물: 실제 3D 모델(없으면 종류별 크기 상자) + 이름 ──
    const labels = [];
    const ex = +exSel.value || 1;
    const wantModels = new Map();
    const boxGeo = new THREE.BoxGeometry(1, 1, 1);
    (ctx.getPlaces() || []).forEach((p) => {
      if (!Number.isFinite(p.x) || !Number.isFinite(p.z) || !inBox(p.x, p.z, 20)) return;
      const y = heightAt(p.x, p.z);
      const hgt = Math.min(60, Math.max(3, (p.floors || 2) * 3));
      if (p.model && modelsCb.checked) {
        wantModels.set(modelKey(p), p);
      } else {
        const st = TYPE_SIZE[p.type] || TYPE_SIZE["기타"];
        const m = new THREE.Mesh(boxGeo, placeMat);
        m.scale.set(st[0], hgt, st[1]);
        m.rotation.y = rotOf(p);
        m.position.set(p.x, y + hgt / 2, p.z);
        root.add(m);
      }
      labels.push({ x: p.x, y: y + hgt + 1, z: p.z, text: p.name || "", cls: "place", noEx: false });
    });
    syncModels(wantModels, heightAt, ex);

    // ── 고른 구역: 노란 테두리 + 꼭짓점 번호·높이 ──
    if (selSi >= 0) {
      const S = shapes[selSi];
      const src = ctx.getShapes()[S.src];
      const linePts = S.poly.map(([x, z], i) => new THREE.Vector3(x, S.hs[i] + 0.08, z));
      linePts.push(linePts[0].clone());
      const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(linePts), outlineMat);
      line.renderOrder = 5;
      root.add(line);
      // 원본 꼭짓점 순서(에디터 번호)로 라벨
      (src.pts || []).forEach((pt, i) => {
        const hv = pt[2] != null ? +pt[2] : src.h != null ? +src.h : baseY(pt[0], pt[1]);
        const ground = baseY(pt[0], pt[1]);
        const d = hv - ground;
        labels.push({ x: pt[0], y: hv + 0.5, z: pt[1], text: `${i + 1} · ${hv.toFixed(1)}m${Math.abs(d) >= 0.3 ? ` (지형${d > 0 ? "+" : ""}${d.toFixed(1)})` : ""}`, cls: "vtx" });
      });
    }

    built = { box: F.box, terrainMeshes, labels, selSi };
    root.scale.y = ex;
    updateHeightCtl(selSi);
    const nameTxt = selSi >= 0 ? `「${shapes[selSi].name || "구역"}」 옹벽 최고 ${selMaxWall.toFixed(1)}m · ` : "";
    hudEl.textContent = `${nameTxt}이 범위 옹벽 최고 ${maxWall.toFixed(1)}m · 구역 ${near.length}곳${(+exSel.value || 1) !== 1 ? ` · 높이 ×${exSel.value}로 부풀림` : ""}`;
    msgEl.textContent = "";
    if (F.key !== lastFocusKey) {
      const reframe = lastFocusKey === null || followCb.checked;
      lastFocusKey = F.key;
      if (reframe) frame();
    }
  }

  // ── 건물 3D 모델: 파일마다 한 번만 받고(캐시), 고친 자리 높이에 맞춰 매번 다시 앉힌다 ──
  const modelsGroup = new THREE.Group(); // 높이 과장(root.scale.y)으로 건물이 늘어나지 않게 따로 둔다
  scene.add(modelsGroup);
  const gltfLoader = new GLTFLoader();
  gltfLoader.setMeshoptDecoder(MeshoptDecoder);
  // KTX2(Basis) 텍스처 모델도 읽게(tools/ktx2_textures.mjs로 바꾼 것)
  gltfLoader.setKTX2Loader(new KTX2Loader().setTranscoderPath("https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/basis/").detectSupport(renderer));
  const modelCache = new Map(); // path → Promise<{ scene, ok }>
  const liveModels = new Map(); // key → { obj, place, floorY, anchor }
  function loadModel(path) {
    if (!modelCache.has(path)) {
      modelCache.set(path, new Promise((resolve) => {
        gltfLoader.load(`${path}?v=${ctx.assetVersion || ""}`, (g) => resolve(g.scene), undefined, (err) => { console.warn("[3D 보기] 모델 못 불러옴", path, err); resolve(null); });
      }));
    }
    return modelCache.get(path);
  }
  function modelKey(p) { return `${p.id}|${p.model}|${p.x}|${p.z}|${p.rotationDeg}|${p.scaleRatio}|${p.diagonal ? 1 : 0}`; }
  function rotOf(p) { return p.rotationDeg != null ? THREE.MathUtils.degToRad(p.rotationDeg) : p.diagonal ? Math.PI / 4 : 0; }
  let lastHeightAt = null, lastEx = 1;
  function placeModelY(rec) {
    const p = rec.place;
    const ax = rec.anchor ? rec.anchor[0] : p.x, az = rec.anchor ? rec.anchor[1] : p.z;
    const ground = lastHeightAt ? lastHeightAt(ax, az) : 0;
    const lift = p.terrain === "baked" || rec.anchor ? 0 : 0.075; // 게임: 건물 바닥 = 보도 윗면
    return (ground + (p.y || 0)) * lastEx + lift - rec.floorY;
  }
  function syncModels(want, heightAt, ex) {
    lastHeightAt = heightAt; lastEx = ex;
    for (const [k, rec] of liveModels) {
      if (!want.has(k)) { modelsGroup.remove(rec.obj); liveModels.delete(k); }
    }
    want.forEach((p, k) => {
      const rec = liveModels.get(k);
      if (rec) { if (rec.obj) rec.obj.position.y = placeModelY(rec); return; }
      const pending = { obj: null, place: p, floorY: 0, anchor: null };
      liveModels.set(k, pending);
      loadModel(p.model).then((src) => {
        if (liveModels.get(k) !== pending || !src) return;
        const obj = src.clone(true);
        obj.scale.setScalar(p.scaleRatio ?? 1);
        obj.rotation.y = rotOf(p);
        obj.position.set(p.x, 0, p.z);
        obj.updateMatrixWorld(true);
        const box = new THREE.Box3().setFromObject(obj);
        let anchorNode = null;
        obj.traverse((o) => { if (!anchorNode && /^(?:Anchor_1F|Ground_1F|Entrance_1F|Floor_1F|1F_Anchor|1F_Ground|1F_Entrance)$/i.test(o.name || "")) anchorNode = o; });
        let floorY = p.terrain === "baked" ? 0 : Math.max(0, box.min.y);
        if (anchorNode) {
          if (anchorNode.isMesh) {
            const ab = new THREE.Box3().setFromObject(anchorNode);
            floorY = ab.min.y; pending.anchor = [(ab.min.x + ab.max.x) / 2, (ab.min.z + ab.max.z) / 2];
            anchorNode.visible = false;
          } else {
            const ap = new THREE.Vector3().setFromMatrixPosition(anchorNode.matrixWorld);
            floorY = ap.y; pending.anchor = [ap.x, ap.z];
          }
        }
        pending.floorY = floorY;
        pending.obj = obj;
        obj.position.y = placeModelY(pending);
        modelsGroup.add(obj);
      });
    });
  }

  // ── 고른 구역 높이 조절(3D 화면 오른쪽 아래) ──
  function updateHeightCtl(selSi) {
    if (selSi < 0 || !ctx.onAdjustShapeHeight) { hctl.hidden = true; return; }
    const S = shapes[selSi];
    const lo = Math.min(...S.hs), hi = Math.max(...S.hs);
    hctl.hidden = false;
    hctl.dataset.src = S.src;
    hname.textContent = S.name || "구역";
    hval.textContent = hi - lo < 0.05 ? `${lo.toFixed(1)}m` : `${lo.toFixed(1)}~${hi.toFixed(1)}m`;
  }
  hctl.addEventListener("click", (ev) => {
    const b = ev.target.closest("button[data-d]");
    if (!b) return;
    ctx.onAdjustShapeHeight(+hctl.dataset.src, +b.dataset.d);
    dirty = true;
  });

  function frame() {
    if (!built) return;
    const [x0, z0, x1, z1] = built.box;
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    const cy = baseYSafe(cx, cz) * root.scale.y;
    const r = Math.max(x1 - x0, z1 - z0) * 0.62;
    controls.target.set(cx, cy, cz);
    camera.position.set(cx - r * 0.35, cy + r * 0.85, cz + r * 0.95);
    camera.near = Math.max(0.3, r / 500);
    camera.far = r * 30;
    camera.updateProjectionMatrix();
    controls.update();
  }
  function baseYSafe(x, z) {
    const h = TS.shapeHeightAt(shapes, x, z, -1);
    return h !== null ? h : baseY(x, z);
  }

  // ── 마우스 올리면 그 자리 높이, 구역 누르면 에디터에서 고르기 ──
  const ray = new THREE.Raycaster();
  const ndc = new THREE.Vector2();
  function pickAt(ev) {
    if (!built) return null;
    const r = canvas.getBoundingClientRect();
    ndc.set(((ev.clientX - r.left) / r.width) * 2 - 1, -((ev.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(built.terrainMeshes, false)[0];
    if (!hit) return null;
    const x = hit.point.x, z = hit.point.z;
    const h = TS.shapeHitAt(shapes, x, z, -1);
    return { x, z, hit: h, y: baseYSafe(x, z), ground: baseY(x, z) };
  }
  canvas.addEventListener("pointermove", (ev) => {
    const p = pickAt(ev);
    if (!p) { hoverEl.textContent = ""; return; }
    const where = p.hit ? `「${shapes[p.hit.si].name || "구역"}」` : "실제 지형";
    const diff = p.hit ? ` · 원래 지형 ${p.ground.toFixed(1)}m (${p.y - p.ground >= 0 ? "+" : ""}${(p.y - p.ground).toFixed(1)})` : "";
    hoverEl.textContent = `x ${p.x.toFixed(1)}, z ${p.z.toFixed(1)} · 높이 ${p.y.toFixed(1)}m · ${where}${diff}`;
  });
  canvas.addEventListener("pointerleave", () => { hoverEl.textContent = ""; });
  let downAt = null;
  canvas.addEventListener("pointerdown", (ev) => { downAt = [ev.clientX, ev.clientY]; });
  canvas.addEventListener("pointerup", (ev) => {
    if (!downAt || Math.hypot(ev.clientX - downAt[0], ev.clientY - downAt[1]) > 4) return;
    const p = pickAt(ev);
    if (p && p.hit) ctx.onPickShape(shapes[p.hit.si].src);
  });

  // ── 버튼 ──
  exSel.addEventListener("change", () => {
    try { localStorage.setItem("preview3dEx", exSel.value); } catch (e) { /* 없음 */ }
    dirty = true;
  });
  wrap.querySelector(".p3-frame").addEventListener("click", frame);
  modelsCb.addEventListener("change", () => { dirty = true; });
  wrap.querySelector(".p3-here").addEventListener("click", () => {
    const t = controls.target, r = 160;
    const f = ctx.getFocus();
    hereOverride = { box: [t.x - r, t.z - r, t.x + r, t.z + r], key: `here:${t.x.toFixed(0)},${t.z.toFixed(0)}`, shapeIndex: -1, fromKey: f.key };
    dirty = true;
  });
  followCb.addEventListener("change", () => { if (followCb.checked) dirty = true; });

  // ── 그리기 루프(창이 열려 있을 때만) ──
  function loop() {
    raf = requestAnimationFrame(loop);
    const w = view.clientWidth, h = view.clientHeight;
    if (w < 10 || h < 10) return;
    if (canvas.width !== Math.round(w * renderer.getPixelRatio()) || canvas.height !== Math.round(h * renderer.getPixelRatio())) {
      renderer.setSize(w, h, false);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    }
    const now = performance.now();
    if (now - lastBuild > 300) {
      const sig = ctx.signature();
      const fk = followCb.checked ? ctx.getFocus().key : lastFocusKey;
      if (sig !== lastSig || fk !== lastFocusKey) { lastSig = sig; dirty = true; }
    }
    if (dirty && now - lastBuild > 90) {
      try { rebuild(); } catch (err) { console.warn("[3D 미리보기] 다시 그리기 실패", err); msgEl.textContent = "다시 그리기 실패 — 콘솔 확인"; dirty = false; }
    }
    controls.update();
    renderer.render(scene, camera);
    drawLabels(w, h);
  }
  const tmpV = new THREE.Vector3();
  function drawLabels(w, h) {
    if (!built) { labelsEl.innerHTML = ""; return; }
    const ex = root.scale.y;
    let html = "";
    const camDist = camera.position.distanceTo(controls.target);
    built.labels.forEach((L) => {
      if (L.cls === "place" && camDist > 900) return;
      tmpV.set(L.x, L.y * ex, L.z).project(camera);
      if (tmpV.z > 1 || tmpV.x < -1.1 || tmpV.x > 1.1 || tmpV.y < -1.1 || tmpV.y > 1.1) return;
      const sx = ((tmpV.x + 1) / 2) * w, sy = ((1 - tmpV.y) / 2) * h;
      html += `<span class="p3-l ${L.cls}" style="left:${sx.toFixed(0)}px;top:${sy.toFixed(0)}px">${escapeHtml(L.text)}</span>`;
    });
    labelsEl.innerHTML = html;
  }

  function open() {
    if (isOpen) return;
    isOpen = true;
    wrap.classList.add("open");
    dirty = true;
    loop();
  }
  function close() {
    isOpen = false;
    wrap.classList.remove("open");
    cancelAnimationFrame(raf);
    ctx.onClose?.();
  }
  return {
    open, close,
    toggle() { if (isOpen) close(); else open(); },
    isOpen: () => isOpen,
    markDirty() { dirty = true; },
  };
}

function solve3(A, b) {
  const M = A.map((r, i) => [...r, b[i]]);
  for (let c = 0; c < 3; c++) {
    let p = c;
    for (let r = c + 1; r < 3; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    [M[c], M[p]] = [M[p], M[c]];
    if (Math.abs(M[c][c]) < 1e-12) return [0, 0, 0];
    for (let r = 0; r < 3; r++) {
      if (r === c) continue;
      const f = M[r][c] / M[c][c];
      for (let k = c; k < 4; k++) M[r][k] -= f * M[c][k];
    }
  }
  return [M[0][3] / M[0][0], M[1][3] / M[1][1], M[2][3] / M[2][2]];
}
function escapeHtml(s) {
  return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
}

// 모델이 없는 건물의 자리 상자 크기(게임 TYPE_STYLE과 같은 값, raw m)
const TYPE_SIZE = {
  "아파트": [22, 13], "카페": [13, 11], "기타": [12, 10], "학교": [30, 16], "도서관": [14, 12], "보건소": [13, 11],
  "학원": [12, 10], "중형마트": [14, 12], "대형마트": [20, 16], "편의점": [10, 9], "식당": [11, 10],
};
