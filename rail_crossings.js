// ── 🚧 전국(맵 전체) 자동 철도건널목 시스템 (neighborhood3d.js에서 사용) ──
// 도로(ROAD_SEGMENTS)와 땅 위 선로(RAILWAYS)가 같은 높이에서 교차하는 모든 지점을 자동 감지해:
//  1) 양쪽 접근로에 한국식 빨강-흰색 줄무늬 자동 차단기(애니메이션 회전) + X자 건널목 표지 + 교대 점멸 적색 경보등 +
//     정지(STOP)/높이제한(4.5m) 표지 + 상부 문형가대 LED 전광판("안전운행은 우리가!" ↔ "열차접근 · 일단정지!")을 설치한다.
//  2) 열차(trains.js)가 건널목에 접근하거나 통과 중이면 차단기가 내려가고 경보등·경보음("땡땡땡")이 울리며,
//     crossing.blocking = true를 통해 일반 차량·택시·오토바이·노선버스가 모두 정지선 앞에 정차한다.
//  3) 열차가 완전히 지나가면 차단기가 다시 올라가고 차량들이 자연스럽게 출발한다.

import { isElevatedRoad } from "./road_markings.js?v=20261226k";

function segIntersect2D(ax, az, bx, bz, cx, cz, dx, dz) {
  const r1x = bx - ax, r1z = bz - az;
  const r2x = dx - cx, r2z = dz - cz;
  const den = r1x * r2z - r1z * r2x;
  if (Math.abs(den) < 1e-6) return null;
  const t = ((cx - ax) * r2z - (cz - az) * r2x) / den;
  const u = ((cx - ax) * r1z - (cz - az) * r1x) / den;
  if (t >= 0 && t <= 1 && u >= 0 && u <= 1) {
    return { x: ax + r1x * t, z: az + r1z * t, t, u };
  }
  return null;
}

// ── 캔버스 텍스처(차단봉 줄무늬 · LED 전광판 · 정지/경고 표지) ──
function makeTextures(THREE) {
  const mk = (w, h, fn) => {
    const c = document.createElement("canvas");
    c.width = w;
    c.height = h;
    fn(c.getContext("2d"), w, h);
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    return t;
  };

  // 1) 차단봉 빨강-흰색 사선 줄무늬
  const barTex = mk(256, 32, (g, w, h) => {
    g.fillStyle = "#f4f4f2";
    g.fillRect(0, 0, w, h);
    g.fillStyle = "#d92525";
    for (let x = -32; x < w + 32; x += 32) {
      g.beginPath();
      g.moveTo(x, h);
      g.lineTo(x + 16, h);
      g.lineTo(x + 26, 0);
      g.lineTo(x + 10, 0);
      g.closePath();
      g.fill();
    }
  });
  barTex.wrapS = barTex.wrapT = THREE.RepeatWrapping;

  // 2) X자 건널목 표지 (노랑-검정 줄무늬)
  const crossbuckTex = mk(128, 32, (g, w, h) => {
    g.fillStyle = "#f5c71a";
    g.fillRect(0, 0, w, h);
    g.fillStyle = "#1a1c1e";
    for (let x = -16; x < w + 16; x += 32) {
      g.beginPath();
      g.moveTo(x, h);
      g.lineTo(x + 14, h);
      g.lineTo(x + 22, 0);
      g.lineTo(x + 8, 0);
      g.closePath();
      g.fill();
    }
  });
  crossbuckTex.wrapS = crossbuckTex.wrapT = THREE.RepeatWrapping;

  // 3) LED 전광판 (평상시 초록 "안전운행은 우리가!" / 열차접근 적색 "열차접근 · 일단정지!")
  const ledIdle = mk(512, 96, (g, w, h) => {
    g.fillStyle = "#111618";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#3a4248";
    g.lineWidth = 4;
    g.strokeRect(2, 2, w - 4, h - 4);
    g.fillStyle = "#34e86a";
    g.font = "bold 44px 'Noto Sans KR', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("안전운행은 우리가!", w / 2, h / 2 + 2);
  });
  const ledWarn = mk(512, 96, (g, w, h) => {
    g.fillStyle = "#1a0c0c";
    g.fillRect(0, 0, w, h);
    g.strokeStyle = "#8a2222";
    g.lineWidth = 4;
    g.strokeRect(2, 2, w - 4, h - 4);
    g.fillStyle = "#ff3b30";
    g.font = "bold 42px 'Noto Sans KR', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("⚠ 열차접근 · 일단정지", w / 2, h / 2 + 2);
  });

  // 4) 정지 STOP 표지판 + 위험 삼각 표지 + 4.5m 제한
  const stopTex = mk(128, 128, (g) => {
    g.fillStyle = "#c91c22";
    g.beginPath();
    for (let i = 0; i < 8; i++) {
      const a = ((i + 0.5) * Math.PI) / 4;
      const x = 64 + Math.cos(a) * 60, y = 64 + Math.sin(a) * 60;
      i === 0 ? g.moveTo(x, y) : g.lineTo(x, y);
    }
    g.closePath();
    g.fill();
    g.strokeStyle = "#ffffff";
    g.lineWidth = 5;
    g.stroke();
    g.fillStyle = "#ffffff";
    g.font = "bold 36px 'Noto Sans KR', sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("정지", 64, 48);
    g.font = "bold 24px sans-serif";
    g.fillText("STOP", 64, 86);
  });

  const limitTex = mk(128, 128, (g) => {
    g.fillStyle = "#ffffff";
    g.beginPath();
    g.arc(64, 64, 58, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = "#d92026";
    g.lineWidth = 14;
    g.stroke();
    g.fillStyle = "#181a1c";
    g.font = "bold 40px sans-serif";
    g.textAlign = "center";
    g.textBaseline = "middle";
    g.fillText("4.5m", 64, 66);
  });

  return { barTex, crossbuckTex, ledIdle, ledWarn, stopTex, limitTex };
}

// ── 경보음("땡-땡-땡-땡") 합성 (WebAudio, 외부 음원 불필요) ──
let bellCtx = null;
function playCrossingBell(volume) {
  if (!(volume > 0.015) || typeof window === "undefined") return;
  try {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!bellCtx) bellCtx = new AC();
    if (bellCtx.state === "suspended") return; // 사용자 제스처 전이면 조용히 생략
    const now = bellCtx.currentTime;
    const gain = bellCtx.createGain();
    gain.gain.setValueAtTime(Math.min(0.22, volume * 0.22), now);
    gain.gain.exponentialRampToValueAtTime(0.0008, now + 0.34);
    gain.connect(bellCtx.destination);
    for (const freq of [820, 1245, 2490]) {
      const osc = bellCtx.createOscillator();
      osc.type = freq === 820 ? "triangle" : "sine";
      osc.frequency.setValueAtTime(freq, now);
      const sub = bellCtx.createGain();
      sub.gain.value = freq === 820 ? 0.6 : freq === 1245 ? 0.35 : 0.12;
      osc.connect(sub);
      sub.connect(gain);
      osc.start(now);
      osc.stop(now + 0.36);
    }
  } catch { /* audio disabled */ }
}

// ── 메인 API: 맵 전체 자동 철도건널목 시스템 생성 ──
export function createRailCrossingSystem({
  THREE,
  scene,
  WORLD_SCALE: W,
  ROAD_SEGMENTS,
  roadPolyline,
  railPlans,
  groundRaw,
}) {
  const crossings = [];
  const bySeg = new Map(); // segIdx -> [{ dirSign, sStop, crossing }]

  // 1) 모든 평면 도로 × 평면 선로의 동일 고도 교차점 탐색
  const flatRoads = [];
  ROAD_SEGMENTS.forEach((sg, idx) => {
    if (isElevatedRoad(sg) || sg.bridge || sg.width < 5 || sg.kind === "walk" || sg.kind === "bike") return;
    const pts = roadPolyline(sg);
    if (pts.length < 2) return;
    const cum = [0];
    for (let i = 1; i < pts.length; i++) {
      cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    }
    const xs = pts.map((p) => p[0]), zs = pts.map((p) => p[1]);
    flatRoads.push({
      idx, sg, pts, cum, total: cum[cum.length - 1] || 1,
      x0: Math.min(...xs) - 20, x1: Math.max(...xs) + 20,
      z0: Math.min(...zs) - 20, z1: Math.max(...zs) + 20,
    });
  });

  const rawHits = [];
  (railPlans || []).forEach(({ plan }) => {
    const { L, y, deck, n } = plan;
    if (!L || n < 2) return;
    for (let i = 0; i < n - 1; i++) {
      if (deck[i] || deck[i + 1]) continue;
      const ra = L.line[i], rb = L.line[i + 1];
      const rx0 = Math.min(ra.x, rb.x) - 10, rx1 = Math.max(ra.x, rb.x) + 10;
      const rz0 = Math.min(ra.z, rb.z) - 10, rz1 = Math.max(ra.z, rb.z) + 10;
      for (const rd of flatRoads) {
        if (rx1 < rd.x0 || rx0 > rd.x1 || rz1 < rd.z0 || rz0 > rd.z1) continue;
        for (let k = 0; k < rd.pts.length - 1; k++) {
          const p0 = rd.pts[k], p1 = rd.pts[k + 1];
          const hit = segIntersect2D(p0[0], p0[1], p1[0], p1[1], ra.x, ra.z, rb.x, rb.z);
          if (!hit) continue;
          const railY = y[i] + (y[i + 1] - y[i]) * hit.u;
          const gY = groundRaw(hit.x, hit.z);
          // 같은 높이(차이 2.5m 이내)일 때만 평면 건널목으로 인정 (고가/지하차도 제외)
          if (Math.abs(railY - gY) > 2.5) continue;
          const dpx = p1[0] - p0[0], dpz = p1[1] - p0[1], dpl = Math.hypot(dpx, dpz) || 1;
          const segS = rd.cum[k] + dpl * hit.t;
          const sec = L.secs[i];
          const railHalfW = Math.max(Math.abs(sec.l), Math.abs(sec.r)) + 1.2;
          rawHits.push({
            cx: hit.x, cz: hit.z, y: gY,
            tx: dpx / dpl, tz: dpz / dpl,
            rx: ra.ux, rz: ra.uz,
            railHalfW,
            roadHalfW: (rd.sg.width || 10) / 2,
            roadSidewalk: rd.sg.sidewalk || 0,
            segIdx: rd.idx, segS, segLen: rd.total,
            rd,
          });
        }
      }
    }
  });

  // 근접 중복 교차점 병합 (26m 이내)
  for (const h of rawHits) {
    const dup = crossings.find((c) => Math.hypot(c.cx - h.cx, c.cz - h.cz) < 26);
    if (dup) {
      dup.railHalfW = Math.max(dup.railHalfW, h.railHalfW);
      continue;
    }
    const sinA = Math.max(0.38, Math.abs(h.tx * h.rz - h.tz * h.rx));
    const clearHalf = h.railHalfW / sinA + 4.2;
    crossings.push({
      ...h,
      clearHalf,
      blocking: false,
      wantClose: false,
      gateProgress: 0, // 0 = 열림(세움), 1 = 닫힘(수평)
      flashPhase: 0,
      bellTimer: 0,
      corHits: [],
      gatePivots: [],
      lampL: [],
      lampR: [],
      ledMats: [],
      barLedMats: [],
    });
  }

  if (!crossings.length) {
    return { crossings, bySeg, bindTrains: () => {}, update: () => {} };
  }

  // 2) 차량 정지선 등록 (해당 도로 + 교차로가 바로 옆에 있을 경우 인접 진입 도로까지 포함)
  const addStop = (segIdx, dirSign, sStop, crossing) => {
    if (!bySeg.has(segIdx)) bySeg.set(segIdx, []);
    const list = bySeg.get(segIdx);
    if (!list.some((x) => x.crossing === crossing && x.dirSign === dirSign)) {
      list.push({ dirSign, sStop, crossing });
    }
  };
  for (const cr of crossings) {
    const stopA = cr.segS - (cr.clearHalf + 2.4); // dir = +1 (a -> b) 정지선
    const stopB = cr.segS + (cr.clearHalf + 2.4); // dir = -1 (b -> a) 정지선
    addStop(cr.segIdx, 1, Math.max(0.5, stopA), cr);
    addStop(cr.segIdx, -1, Math.min(cr.segLen - 0.5, stopB), cr);
    // 건널목이 도로 끝(교차로)에 매우 가까우면, 그 끝으로 들어오는 연결 도로 끝에도 정지선 보조 등록
    const segPts = cr.rd.pts;
    if (stopA < 4) {
      const ep = segPts[0];
      for (const rd of flatRoads) {
        if (rd.idx === cr.segIdx) continue;
        const p0 = rd.pts[0], pN = rd.pts[rd.pts.length - 1];
        if (Math.hypot(pN[0] - ep[0], pN[1] - ep[1]) < 6) addStop(rd.idx, 1, Math.max(0.5, rd.total - 3.5), cr);
        if (Math.hypot(p0[0] - ep[0], p0[1] - ep[1]) < 6) addStop(rd.idx, -1, Math.min(rd.total - 0.5, 3.5), cr);
      }
    }
    if (stopB > cr.segLen - 4) {
      const ep = segPts[segPts.length - 1];
      for (const rd of flatRoads) {
        if (rd.idx === cr.segIdx) continue;
        const p0 = rd.pts[0], pN = rd.pts[rd.pts.length - 1];
        if (Math.hypot(pN[0] - ep[0], pN[1] - ep[1]) < 6) addStop(rd.idx, 1, Math.max(0.5, rd.total - 3.5), cr);
        if (Math.hypot(p0[0] - ep[0], p0[1] - ep[1]) < 6) addStop(rd.idx, -1, Math.min(rd.total - 0.5, 3.5), cr);
      }
    }
  }

  // 3) 3D 한국식 철도건널목 구조물 조립 (차단기 · 경보기 · 문형가대 · LED 전광판 · 정지선)
  const tex = makeTextures(THREE);
  const matSteel = new THREE.MeshStandardMaterial({ color: 0x9aa3ab, roughness: 0.45, metalness: 0.65 });
  const matDark = new THREE.MeshStandardMaterial({ color: 0x24282c, roughness: 0.6, metalness: 0.35 });
  const matBox = new THREE.MeshStandardMaterial({ color: 0xd8dce0, roughness: 0.55, metalness: 0.25 });
  const matYellow = new THREE.MeshStandardMaterial({ color: 0xf0be18, roughness: 0.5, metalness: 0.15 });
  const matBar = new THREE.MeshStandardMaterial({ map: tex.barTex, roughness: 0.4, metalness: 0.1 });
  const matCross = new THREE.MeshStandardMaterial({ map: tex.crossbuckTex, roughness: 0.45 });
  const matStop = new THREE.MeshStandardMaterial({ map: tex.stopTex, transparent: true, roughness: 0.45, side: THREE.DoubleSide });
  const matLimit = new THREE.MeshStandardMaterial({ map: tex.limitTex, transparent: true, roughness: 0.45, side: THREE.DoubleSide });
  const matWhiteLine = new THREE.MeshStandardMaterial({ color: 0xf2f2ee, roughness: 0.85 });

  const root = new THREE.Group();
  root.name = "RailLevelCrossings";
  scene.add(root);

  const OPEN_ANGLE = 1.46; // 약 84° (열림: 수직 세움), 0 = 닫힘(수평 차단)

  for (const cr of crossings) {
    // 도로 방향 (tx, tz), 오른쪽 법선 (rightX, rightZ) = (-tz, tx)
    const rightX = -cr.tz, rightZ = cr.tx;
    const roadYaw = Math.atan2(cr.tx, cr.tz); // 로컬 +Z가 도로 (+tx, +tz)를 향함
    const gantrySpan = (cr.roadHalfW + Math.max(1.8, cr.roadSidewalk * 0.6) + 1.4) * 2;
    const armLenRaw = Math.min(cr.roadHalfW * 1.45, 11.2);

    // 양쪽 접근면 (side = -1: a쪽에서 오는 차, side = +1: b쪽에서 오는 차)
    for (const side of [-1, 1]) {
      // 다가오는 차의 진행방향 = (-side * tx, -side * tz)
      // 다가오는 차 기준 오른쪽 가장자리 = side * (rightX, rightZ) ?
      // 확인: dir = (+tx, +tz) (side=-1 위치에서 +로 진입) → 오른쪽 법선은 (-tz, tx) = (+rightX, +rightZ)!
      //       dir = (-tx, -tz) (side=+1 위치에서 -로 진입) → 오른쪽 법선은 (+tz, -tx) = (-rightX, -rightZ)!
      // 따라서 다가오는 차의 오른쪽은 항상 (-side * rightX, -side * rightZ)!
      const distFromCenter = cr.clearHalf + 0.9;
      const sideX = cr.cx + side * cr.tx * distFromCenter;
      const sideZ = cr.cz + side * cr.tz * distFromCenter;
      const rightSgn = -side;
      const latOff = cr.roadHalfW + 1.35;
      const px = sideX + rightSgn * rightX * latOff;
      const pz = sideZ + rightSgn * rightZ * latOff;
      const gy = groundRaw(px, pz);

      // (a) 차단기 조립 그룹 (로컬 +Z = 차가 건널목으로 들어오는 방향, 로컬 +X = 도로 안쪽 방향)
      // 로컬 +Z = (-side * tx, -side * tz), 로컬 +X = 왼쪽(도로 중앙 쪽) = (side * rightX, side * rightZ)
      const gateGrp = new THREE.Group();
      gateGrp.position.set(px * W, gy * W, pz * W);
      // 로컬 +Z = (-side*tx, -side*tz) → Three.js Y 회전: (sin(a), cos(a)) = (-side*tx, -side*tz)
      // 이때 로컬 +X = (cos(a), -sin(a)) = (-side*tz, side*tx) = (side * (-tz), side * tx) = side * (rightX, rightZ) = 정확히 도로 중앙 쪽!
      gateGrp.rotation.y = Math.atan2(-side * cr.tx, -side * cr.tz);
      root.add(gateGrp);

      // 구동함 기단 + 몸통
      const ped = new THREE.Mesh(new THREE.BoxGeometry(0.95 * W, 1.75 * W, 0.95 * W), matBox);
      ped.position.set(0, 0.875 * W, 0);
      gateGrp.add(ped);
      const cap = new THREE.Mesh(new THREE.BoxGeometry(1.05 * W, 0.24 * W, 1.05 * W), matYellow);
      cap.position.set(0, 1.82 * W, 0);
      gateGrp.add(cap);

      // 회전 차단봉 피벗 (로컬 +X 방향으로 뻗으며, Z축 회전: 0=수평 닫힘, +OPEN_ANGLE=수직 열림)
      const pivot = new THREE.Group();
      pivot.position.set(0, 1.48 * W, 0.52 * W);
      pivot.rotation.z = OPEN_ANGLE;
      gateGrp.add(pivot);

      const armMesh = new THREE.Mesh(new THREE.BoxGeometry(armLenRaw * W, 0.22 * W, 0.14 * W), matBar);
      armMesh.position.set((armLenRaw * 0.5 - 0.35) * W, 0, 0);
      pivot.add(armMesh);
      // 균형추 (반대쪽 -X)
      const cw = new THREE.Mesh(new THREE.BoxGeometry(1.1 * W, 0.38 * W, 0.26 * W), matDark);
      cw.position.set(-0.75 * W, 0, 0);
      pivot.add(cw);
      // 차단봉 아래 노랑-검정 치마형 경고줄 + LED 등 2개
      const barLedMat = new THREE.MeshStandardMaterial({ color: 0x551212, emissive: 0x000000, roughness: 0.3 });
      cr.barLedMats.push(barLedMat);
      for (const frac of [0.35, 0.72]) {
        const led = new THREE.Mesh(new THREE.SphereGeometry(0.16 * W, 8, 8), barLedMat);
        led.position.set(armLenRaw * frac * W, 0.18 * W, 0);
        pivot.add(led);
      }
      cr.gatePivots.push(pivot);

      // (b) 경보기 기둥 + X자 표지 + 교대 적색 경보등 2구 + 정지 STOP 표지 (구동함 바로 옆)
      const post = new THREE.Mesh(new THREE.CylinderGeometry(0.14 * W, 0.16 * W, 5.2 * W, 8), matSteel);
      post.position.set(-0.85 * W, 2.6 * W, -0.35 * W);
      gateGrp.add(post);

      // X자 철길건널목 표지 (다가오는 차를 향하는 -Z 면에 부착)
      for (const ang of [0.58, -0.58]) {
        const xb = new THREE.Mesh(new THREE.BoxGeometry(2.1 * W, 0.34 * W, 0.08 * W), matCross);
        xb.position.set(-0.85 * W, 4.45 * W, -0.52 * W);
        xb.rotation.z = ang;
        gateGrp.add(xb);
      }

      // 교대 점멸 적색 경보등 2구
      const lampBar = new THREE.Mesh(new THREE.BoxGeometry(1.7 * W, 0.22 * W, 0.22 * W), matDark);
      lampBar.position.set(-0.85 * W, 3.45 * W, -0.45 * W);
      gateGrp.add(lampBar);
      const lMatL = new THREE.MeshStandardMaterial({ color: 0x451212, emissive: 0x000000, roughness: 0.25 });
      const lMatR = new THREE.MeshStandardMaterial({ color: 0x451212, emissive: 0x000000, roughness: 0.25 });
      cr.lampL.push(lMatL);
      cr.lampR.push(lMatR);
      for (const [lx, lm] of [[-0.56, lMatL], [0.56, lMatR]]) {
        const hood = new THREE.Mesh(new THREE.CylinderGeometry(0.32 * W, 0.32 * W, 0.28 * W, 12), matDark);
        hood.rotation.x = Math.PI / 2;
        hood.position.set((-0.85 + lx) * W, 3.45 * W, -0.56 * W);
        gateGrp.add(hood);
        const lens = new THREE.Mesh(new THREE.CircleGeometry(0.26 * W, 12), lm);
        lens.rotation.y = Math.PI; // -Z(다가오는 차 방향) 바라봄
        lens.position.set((-0.85 + lx) * W, 3.45 * W, -0.71 * W);
        gateGrp.add(lens);
      }

      // 정지 STOP & 4.5m 제한 표지
      const stopSign = new THREE.Mesh(new THREE.PlaneGeometry(1.1 * W, 1.1 * W), matStop);
      stopSign.rotation.y = Math.PI;
      stopSign.position.set(-0.85 * W, 2.35 * W, -0.55 * W);
      gateGrp.add(stopSign);

      // (c) 상부 강관 문형가대 + LED 전광판 ("안전운행은 우리가!" / "열차접근 · 일단정지")
      const gantryGrp = new THREE.Group();
      gantryGrp.position.set(sideX * W, groundRaw(sideX, sideZ) * W, sideZ * W);
      gantryGrp.rotation.y = roadYaw;
      root.add(gantryGrp);

      const halfSpan = (gantrySpan * 0.5) * W;
      const gantryH = 7.0 * W;
      for (const sx of [-1, 1]) {
        const col = new THREE.Mesh(new THREE.CylinderGeometry(0.24 * W, 0.28 * W, gantryH, 8), matSteel);
        col.position.set(sx * halfSpan, gantryH * 0.5, 0);
        gantryGrp.add(col);
      }
      // 상부 이중 강관 트러스 빔
      for (const by of [gantryH - 0.25 * W, gantryH - 1.05 * W]) {
        const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.18 * W, 0.18 * W, gantrySpan * W + 0.4 * W, 8), matSteel);
        beam.rotation.z = Math.PI / 2;
        beam.position.set(0, by, 0);
        gantryGrp.add(beam);
      }
      // LED 전광판 (다가오는 차 방향 면에 설치)
      const ledMat = new THREE.MeshStandardMaterial({
        map: tex.ledIdle,
        emissive: new THREE.Color(0x22aa44),
        emissiveMap: tex.ledIdle,
        emissiveIntensity: 0.75,
        roughness: 0.35,
      });
      cr.ledMats.push(ledMat);
      const ledW = Math.min(gantrySpan * 0.42, 6.2) * W;
      const ledBox = new THREE.Mesh(new THREE.BoxGeometry(ledW, 1.08 * W, 0.26 * W), matDark);
      ledBox.position.set(0, gantryH - 0.65 * W, 0);
      gantryGrp.add(ledBox);
      const ledFace = new THREE.Mesh(new THREE.PlaneGeometry(ledW * 0.96, 0.96 * W), ledMat);
      ledFace.position.set(0, gantryH - 0.65 * W, side * 0.15 * W);
      if (side < 0) ledFace.rotation.y = Math.PI;
      gantryGrp.add(ledFace);

      // 4.5m 제한 표지(문형가대 위)
      const limSign = new THREE.Mesh(new THREE.PlaneGeometry(0.95 * W, 0.95 * W), matLimit);
      limSign.position.set(-side * (ledW * 0.5 + 0.9 * W), gantryH - 0.65 * W, side * 0.16 * W);
      if (side < 0) limSign.rotation.y = Math.PI;
      gantryGrp.add(limSign);

      // (d) 도로 위 흰색 정지선 표시
      const stopOff = cr.clearHalf + 2.4;
      const slx = cr.cx + side * cr.tx * stopOff;
      const slz = cr.cz + side * cr.tz * stopOff;
      const sly = groundRaw(slx, slz);
      const stopLine = new THREE.Mesh(new THREE.BoxGeometry((cr.roadHalfW * 0.92) * W, 0.04 * W, 0.65 * W), matWhiteLine);
      stopLine.position.set(
        (slx + rightSgn * rightX * (cr.roadHalfW * 0.48)) * W,
        (sly + 0.06) * W,
        (slz + rightSgn * rightZ * (cr.roadHalfW * 0.48)) * W
      );
      stopLine.rotation.y = roadYaw;
      root.add(stopLine);
    }
  }

  // 4) 열차 선로 코리더 연결 (초기 1회 정사영)
  let boundTrainSys = null;
  function bindTrains(trainSys) {
    boundTrainSys = trainSys;
    if (!trainSys?.corridors) return;
    for (const cr of crossings) {
      cr.corHits = [];
      for (const cor of trainSys.corridors) {
        if (cor.parked || !cor.pts?.length) continue;
        let bestD = Infinity, bestS = 0, bestY = 0;
        for (let i = 0; i < cor.pts.length; i++) {
          const p = cor.pts[i];
          const d = Math.hypot(p.x - cr.cx, p.z - cr.cz);
          if (d < bestD) { bestD = d; bestS = cor.cum[i]; bestY = p.y; }
        }
        // 선로 중심이 건널목 32m 이내이고 높이 차이 4.5m 이내(고가선 제외)일 때만 연동
        if (bestD <= 32 && Math.abs(bestY - cr.y) < 4.5) {
          cr.corHits.push({ cor, s: bestS });
        }
      }
    }
  }

  // 5) 매 프레임 열차 감지 → 차단기 회전 · 경보등 점멸 · 전광판 전환 · 경보음
  const AHEAD_RAW = 340; // 열차 앞머리 340m 전부터 차단 시작 (~6~7초 예고)
  const BEHIND_RAW = 28; // 열차 꼬리 28m 통과 후 열림
  let lastLedWarn = new WeakMap();

  function update(dt, playerWorldPos = null, sfxVolume = 0.7) {
    if (!crossings.length) return;
    const trains = boundTrainSys?.trains || [];
    const safeDt = Math.min(0.1, Math.max(0, dt || 0));

    for (const cr of crossings) {
      let wantClose = false;
      for (const hit of cr.corHits) {
        for (const tr of trains) {
          if (tr.cor !== hit.cor || tr.mode === "parked") continue;
          const halfLen = (tr.totalLen || 120) * 0.5;
          const leadS = tr.s + tr.dir * halfLen;
          const tailS = tr.s - tr.dir * halfLen;
          // 열차 진행방향 기준: 건널목이 앞머리 앞 AHEAD_RAW 이내 ~ 꼬리 뒤 BEHIND_RAW 이내
          const distAhead = (hit.s - leadS) * tr.dir;   // > 0 이면 열차 앞머리가 건널목에 다가오는 중
          const distPastTail = (tailS - hit.s) * tr.dir; // > 0 이면 꼬리가 이미 건널목을 지남
          if (distAhead <= AHEAD_RAW && distPastTail <= BEHIND_RAW) {
            wantClose = true;
            break;
          }
        }
        if (wantClose) break;
      }

      cr.wantClose = wantClose;
      const target = wantClose ? 1 : 0;
      const speed = wantClose ? 1.05 : 0.85;
      if (cr.gateProgress < target) cr.gateProgress = Math.min(1, cr.gateProgress + safeDt * speed);
      else if (cr.gateProgress > target) cr.gateProgress = Math.max(0, cr.gateProgress - safeDt * speed);

      cr.blocking = wantClose || cr.gateProgress > 0.12;

      // 차단봉 회전 (0 = 열림 수직, 1 = 닫힘 수평)
      const angle = OPEN_ANGLE * (1 - cr.gateProgress);
      for (const piv of cr.gatePivots) piv.rotation.z = angle;

      // 경보등 교대 점멸 & LED 전광판 전환
      const active = cr.blocking;
      if (active) cr.flashPhase += safeDt * 3.2;
      else cr.flashPhase = 0;
      const phaseA = active && Math.sin(cr.flashPhase * Math.PI) >= 0;
      const phaseB = active && !phaseA;

      for (const m of cr.lampL) {
        m.color.setHex(phaseA ? 0xff2b2b : 0x3b1010);
        m.emissive.setHex(phaseA ? 0xff1e1e : 0x000000);
      }
      for (const m of cr.lampR) {
        m.color.setHex(phaseB ? 0xff2b2b : 0x3b1010);
        m.emissive.setHex(phaseB ? 0xff1e1e : 0x000000);
      }
      for (const m of cr.barLedMats) {
        m.color.setHex(active ? 0xff3030 : 0x4a1414);
        m.emissive.setHex(phaseA ? 0xff2222 : 0x000000);
      }

      if (lastLedWarn.get(cr) !== active) {
        lastLedWarn.set(cr, active);
        for (const m of cr.ledMats) {
          m.map = active ? tex.ledWarn : tex.ledIdle;
          m.emissiveMap = m.map;
          m.emissive.setHex(active ? 0xff2c24 : 0x22aa44);
          m.needsUpdate = true;
        }
      }

      // 근거리 경보음("땡땡땡땡")
      if (active && playerWorldPos) {
        cr.bellTimer -= safeDt;
        if (cr.bellTimer <= 0) {
          cr.bellTimer = 0.48;
          const distRaw = Math.hypot(playerWorldPos.x / W - cr.cx, playerWorldPos.z / W - cr.cz);
          if (distRaw < 220) {
            const atten = Math.max(0, 1 - distRaw / 220);
            playCrossingBell(atten * atten * sfxVolume);
          }
        }
      } else {
        cr.bellTimer = 0;
      }
    }
  }

  console.log(`[철도건널목] 평면 교차 건널목 ${crossings.length}곳 자동 생성`);
  return { crossings, bySeg, bindTrains, update };
}
