// ── 🚇 지하철 일반 이동 전용 경량 3D 씬 (subway_scene.js) ──
// - 공통 지하 역사(섬식 승강장 + 스크린도어 + 전광판 + 계단 + 승객 NPC + 이로이 3D 보행)
// - 양방향 열차 도착 애니메이션(실제 trains/*.glb 노선별 모델) → 탄다 / 안 탄다 선택
// - 지하 터널 주행 애니메이션(무한 스크롤 터널·레일·조명 위를 실제 노선 열차가 주행) + 배속 + 도중 하차
// - 계단 앞 상호작용: 지상으로 나간다 / 환승한다(노선별) / 노선도를 본다
// - 지상역 진입 시 터널 출구 상승 컷신 후 기존 3D 지상 맵 열차로 자연스럽게 바통 터치

import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { KTX2Loader } from "three/addons/loaders/KTX2Loader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";

const TRAIN_ASSET_VER = "20261228a";
const CHAR_ASSET_VER = "20261228a";

// 노선명 → trains/*.glb 파일 매핑 (없는 노선은 기본 전동차 + 노선색 강조)
const LINE_TO_TRAIN_GLB = {
  "1호선": "line1",
  "2호선": "line2",
  "3호선": "line3",
  "4호선": "line4",
  "5호선": "line5",
  "6호선": "line6",
  "7호선": "line7",
  "8호선": "line8",
  "수인·분당선": "suin",
  "경의·중앙선": "gj",
  "동북선": "dongbuk",
  "경춘선": "itx",
  "GTX-A": "ktx",
  "GTX-B": "ktx",
  "GTX-C": "ktx",
};

const OUTFIT_MODELS = {
  set_01: "char_roy_rise1.glb",
  set_02: "char_roy_white.glb",
  set_03: "char_roy_mell.glb",
  set_06: "char_roy_gray.glb",
  set_07: "char_roy_nike.glb",
  set_08: "char_roy_newjeans1.glb",
  set_09: "char_roy_gentleman.glb",
  set_10: "char_roy_secret1.glb",
  set_11: "char_roy_brucelee.glb",
  set_12: "char_roy_police.glb",
  set_14: "char_roy_soccer.glb",
  set_15: "char_roy_taekwon1.glb",
};

// 간단한 Web Audio 멜로디 (지하철 출입문 차임 / 도착 알림음)
let audioCtx = null;
function playChime(kind = "door") {
  try {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    if (!audioCtx) audioCtx = new AC();
    if (audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
    const now = audioCtx.currentTime;
    const notes = kind === "arrive"
      ? [[659.25, 0, 0.16], [523.25, 0.16, 0.16], [783.99, 0.34, 0.28]]
      : kind === "bell"
        ? [[880, 0, 0.14], [1174.66, 0.14, 0.22]]
        : [[587.33, 0, 0.13], [783.99, 0.14, 0.22]];
    notes.forEach(([freq, dt, dur]) => {
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(freq, now + dt);
      gain.gain.setValueAtTime(0.001, now + dt);
      gain.gain.exponentialRampToValueAtTime(0.09, now + dt + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0008, now + dt + dur);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start(now + dt);
      osc.stop(now + dt + dur + 0.02);
    });
  } catch (_) {}
}

// 캔버스 텍스처로 선명한 서울 지하철 역명판 / 전광판 / 계단 안내판 생성
function makeCanvasTex(w, h, drawFn) {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d");
  drawFn(ctx, w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.needsUpdate = true;
  return tex;
}

function makeStationSignTexture({ lineShort, lineColor, name, prevName, nextName }) {
  return makeCanvasTex(512, 160, (ctx, w, h) => {
    ctx.fillStyle = "#f4f6fa";
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = lineColor;
    ctx.fillRect(0, 0, w, 26);
    ctx.fillRect(0, h - 18, w, 18);
    // 노선 원형 배지
    ctx.beginPath();
    ctx.arc(72, 86, 36, 0, Math.PI * 2);
    ctx.fillStyle = lineColor;
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 30px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(lineShort.slice(0, 3), 72, 87);
    // 현재 역명
    ctx.fillStyle = "#161b26";
    ctx.font = "bold 46px sans-serif";
    ctx.fillText(name, w * 0.56, 82);
    // 이전/다음 역
    ctx.font = "600 18px sans-serif";
    ctx.fillStyle = "#4c566a";
    ctx.textAlign = "left";
    if (prevName) ctx.fillText(`◀ ${prevName}`, 128, 130);
    ctx.textAlign = "right";
    if (nextName) ctx.fillText(`${nextName} ▶`, w - 18, 130);
  });
}

function makeLedBoardTexture({ toward, status, lineColor, sideLabel }) {
  return makeCanvasTex(512, 128, (ctx, w, h) => {
    ctx.fillStyle = "#11161f";
    ctx.fillRect(0, 0, w, h);
    ctx.strokeStyle = lineColor;
    ctx.lineWidth = 8;
    ctx.strokeRect(4, 4, w - 8, h - 8);
    ctx.fillStyle = lineColor;
    ctx.fillRect(10, 10, w - 20, 38);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 24px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(`${sideLabel} · ${toward} 방면`, w / 2, 29);
    ctx.fillStyle = status.includes("도착") || status.includes("정차") || status.includes("진입") ? "#ffe066" : "#7ee787";
    ctx.font = "bold 34px sans-serif";
    ctx.fillText(status, w / 2, 86);
  });
}

function makeStairsSignTexture(hasTransfer) {
  return makeCanvasTex(512, 128, (ctx, w, h) => {
    ctx.fillStyle = "#1b2434";
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = "#f2c94c";
    ctx.fillRect(0, 0, w, 14);
    ctx.fillStyle = "#ffffff";
    ctx.font = "bold 34px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(hasTransfer ? "↑ 나가는 곳 · 환승 통로" : "↑ 나가는 곳 (지상 출구)", w / 2, 66);
    ctx.fillStyle = "#ffd166";
    ctx.font = "600 20px sans-serif";
    ctx.fillText("계단 앞으로 가면 메뉴가 열려요", w / 2, 104);
  });
}

// ── 공유 로더 및 캐시 (씬을 여러 번 열고 닫아도 재사용) ──
const gltfLoader = new GLTFLoader();
gltfLoader.setMeshoptDecoder(MeshoptDecoder);
const ktx2Loader = new KTX2Loader().setTranscoderPath("https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/basis/");
gltfLoader.setKTX2Loader(ktx2Loader);
let ktx2Detected = false;
const trainGlbCache = new Map(); // glbKey -> Promise<THREE.Group>
const charGlbCache = new Map(); // file -> Promise<gltf>

function loadTrainTemplate(lineName) {
  const key = LINE_TO_TRAIN_GLB[lineName] || "line5";
  if (!trainGlbCache.has(key)) {
    const p = gltfLoader.loadAsync(`trains/${key}.glb?v=${TRAIN_ASSET_VER}`).then((gltf) => {
      const root = new THREE.Group();
      const src = gltf.scene;
      // trains/*.glb는 각 칸(Car_0..N)이 export 시 z=499.9 원점에 겹쳐져 있으므로
      // 개별 칸을 꺼내 원점 정렬한 뒤 앞칸(+Z)→뒷칸(-Z) 순으로 실제 편성처럼 이어 붙인다!
      const rawCars = [];
      src.traverse((o) => {
        const m = /^Car_(\d+)$/.exec(o.name);
        if (m) rawCars.push({ idx: Number(m[1]), obj: o });
      });
      rawCars.sort((a, b) => a.idx - b.idx);

      if (!rawCars.length) return null;
      // 지하 승강장/터널 연출에 딱 맞는 3량 편성(선두칸 + 중간칸 + 후미칸, 약 60m — 승강장 전체를 가득 채우고 가볍다)
      const picked = rawCars.length >= 3
        ? [rawCars[0], rawCars[1], rawCars[rawCars.length - 1]]
        : rawCars;

      // 지하 조명에서도 선명하고 전조등/행선판이 빛나게 머티리얼 정리
      const tuneMaterials = (obj) => {
        obj.traverse((o) => {
          if (!o.isMesh || !o.material) return;
          const m = o.material;
          if (m.metalness != null && m.metalness > 0.42) m.metalness = 0.32;
          if (m.roughness != null && m.roughness < 0.25) m.roughness = 0.28;
          if (m.name === "Lamp_Head_On") m.emissiveIntensity = 2.6;
          else if (m.name === "Lamp_Tail_On") m.emissiveIntensity = 1.4;
          else if (m.name === "LED_Destination") m.emissiveIntensity = 1.7;
        });
      };

      const GAP = 0.42;
      const carInfos = picked.map((entry) => {
        const car = entry.obj.clone(true);
        car.position.set(0, 0, 0);
        car.rotation.set(0, 0, 0);
        car.updateMatrixWorld(true);
        tuneMaterials(car);
        const box = new THREE.Box3().setFromObject(car);
        const size = new THREE.Vector3();
        const center = new THREE.Vector3();
        box.getSize(size);
        box.getCenter(center);
        return { car, len: Math.max(12, size.z), minY: box.min.y, cx: center.x, cz: center.z };
      });

      const totalLen = carInfos.reduce((s, c) => s + c.len, 0) + GAP * Math.max(0, carInfos.length - 1);
      // 선두칸(Car_0)이 +Z 쪽 앞머리에 오도록 배치!
      let cursorZ = totalLen * 0.5;
      carInfos.forEach((info) => {
        const targetCenterZ = cursorZ - info.len * 0.5;
        info.car.position.set(-info.cx, -info.minY, targetCenterZ - info.cz);
        info.car.traverse((c) => { c.updateMatrix(); c.matrixAutoUpdate = false; });
        root.add(info.car);
        cursorZ -= info.len + GAP;
      });

      root.userData.halfLen = totalLen * 0.5;
      return root;
    }).catch((err) => {
      console.warn("지하철 열차 GLB 로드 실패, 대체 모델 사용:", key, err);
      return null;
    });
    trainGlbCache.set(key, p);
  }
  return trainGlbCache.get(key);
}

// 대체용 프로시저럴 전동차 (GLB 로딩 중이거나 없을 때 즉시 표시)
function buildFallbackTrain(lineColorHex) {
  const g = new THREE.Group();
  const bodyMat = new THREE.MeshStandardMaterial({ color: 0xdce2ea, roughness: 0.4, metalness: 0.3 });
  const stripeMat = new THREE.MeshStandardMaterial({ color: lineColorHex, roughness: 0.35 });
  const winMat = new THREE.MeshStandardMaterial({ color: 0x223247, emissive: 0xffe4a8, emissiveIntensity: 0.35, roughness: 0.2 });
  const darkMat = new THREE.MeshStandardMaterial({ color: 0x22262e, roughness: 0.8 });
  const carLen = 17.5, gap = 0.6;
  for (let i = 0; i < 4; i++) {
    const cz = (i - 1.5) * (carLen + gap);
    const car = new THREE.Group();
    car.position.z = cz;
    const body = new THREE.Mesh(new THREE.BoxGeometry(3.1, 3.2, carLen), bodyMat);
    body.position.y = 2.0;
    car.add(body);
    const stripe = new THREE.Mesh(new THREE.BoxGeometry(3.14, 0.42, carLen + 0.02), stripeMat);
    stripe.position.y = 1.65;
    car.add(stripe);
    const win = new THREE.Mesh(new THREE.BoxGeometry(3.13, 1.0, carLen - 1.6), winMat);
    win.position.y = 2.55;
    car.add(win);
    const under = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.65, carLen - 0.8), darkMat);
    under.position.y = 0.45;
    car.add(under);
    g.add(car);
  }
  return g;
}

// 간단한 승객 NPC (지하 승강장에 서서 열차를 기다리는 사람들)
function buildCommuterNPC(shirtColor, pantsColor, hairColor) {
  const g = new THREE.Group();
  const skinMat = new THREE.MeshStandardMaterial({ color: 0xf4cfa8, roughness: 0.7 });
  const shirtMat = new THREE.MeshStandardMaterial({ color: shirtColor, roughness: 0.75 });
  const pantsMat = new THREE.MeshStandardMaterial({ color: pantsColor, roughness: 0.85 });
  const hairMat = new THREE.MeshStandardMaterial({ color: hairColor, roughness: 0.8 });
  const legL = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.1, 0.72, 8), pantsMat);
  legL.position.set(-0.12, 0.36, 0);
  const legR = legL.clone();
  legR.position.x = 0.12;
  const torso = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.62, 0.26), shirtMat);
  torso.position.y = 1.02;
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.17, 12, 10), skinMat);
  head.position.y = 1.5;
  const hair = new THREE.Mesh(new THREE.SphereGeometry(0.18, 12, 10, 0, Math.PI * 2, 0, Math.PI * 0.58), hairMat);
  hair.position.y = 1.53;
  const armL = new THREE.Mesh(new THREE.CylinderGeometry(0.065, 0.06, 0.52, 8), shirtMat);
  armL.position.set(-0.3, 1.0, 0);
  const armR = armL.clone();
  armR.position.x = 0.3;
  g.add(legL, legR, torso, head, hair, armL, armR);
  return g;
}

// 이로이 3D 캐릭터(GLB 로드 전 즉시 보여줄 귀여운 임시 캐릭터 + 실제 GLB 교체)
function buildFallbackIroi() {
  const g = new THREE.Group();
  const body = buildCommuterNPC(0xff7aa8, 0x3a4d7a, 0x2b1e1a);
  body.scale.setScalar(0.86);
  g.add(body);
  return g;
}

function loadIroiModel() {
  const outfit = typeof window.getEquippedOutfit === "function" ? window.getEquippedOutfit() : null;
  const file = OUTFIT_MODELS[outfit] || "char_roy_rise1.glb";
  const animFile = "char_roy_rise1.glb";
  const loadOne = (f) => {
    if (!charGlbCache.has(f)) {
      charGlbCache.set(
        f,
        gltfLoader.loadAsync(`models/${f}?v=${CHAR_ASSET_VER}`).catch((err) => {
          console.warn("지하철 이로이 캐릭터 GLB 로드 실패:", f, err);
          charGlbCache.delete(f);
          return null;
        })
      );
    }
    return charGlbCache.get(f);
  };
  return Promise.all([loadOne(file), loadOne(animFile)]).then(([charGltf, animGltf]) => {
    const picked = charGltf || animGltf;
    if (!picked) return null;
    return { charGltf: picked, clips: (picked.animations?.length ? picked.animations : animGltf?.animations) || [] };
  });
}

function syncSubwayOverlayHost(wrap) {
  if (!wrap) return;
  const fs = document.fullscreenElement || document.webkitFullscreenElement;
  const host = fs && fs !== document.documentElement && fs !== document.body ? fs : document.body;
  if (wrap.parentElement !== host) host.appendChild(wrap);
}

// ── 싱글턴 오버레이 컨테이너 + WebGLRenderer ──
let singleton = null;

function ensureOverlay() {
  if (singleton) {
    syncSubwayOverlayHost(singleton.wrap);
    return singleton;
  }
  const wrap = document.createElement("div");
  wrap.id = "subway-3d-overlay";
  wrap.className = "subway-3d-overlay";
  wrap.hidden = true;
  wrap.innerHTML = `
    <canvas class="sw3-canvas"></canvas>
    <div class="sw3-top-hud">
      <div class="sw3-line-pill"><span class="sw3-line-dot"></span><b class="sw3-station-title"></b></div>
      <div class="sw3-clock"></div>
    </div>
    <div class="sw3-route-strip" hidden></div>
    <div class="sw3-banner" hidden></div>
    <div class="sw3-platform-controls">
      <div class="sw3-joystick" aria-label="이동 조이스틱"><div class="sw3-joy-knob"></div></div>
      <div class="sw3-quick-actions">
        <button type="button" class="sw3-act-btn sw3-btn-stairs">🪜 계단 (나가기·환승)</button>
        <button type="button" class="sw3-act-btn sw3-btn-map">🗺️ 노선도</button>
      </div>
    </div>
    <div class="sw3-tunnel-controls" hidden>
      <div class="sw3-speed-group">
        <button type="button" class="sw3-spd active" data-spd="1">X1</button>
        <button type="button" class="sw3-spd" data-spd="2">X2</button>
        <button type="button" class="sw3-spd" data-spd="4">X4</button>
      </div>
      <button type="button" class="sw3-cam-btn">🎥 시점</button>
      <button type="button" class="sw3-alight-btn">🔔 다음 역에서 내리기</button>
    </div>
    <div class="sw3-board-float" hidden>
      <button type="button" class="sw3-board-now-btn"></button>
    </div>
    <div class="sw3-choice-backdrop" hidden>
      <div class="sw3-choice-card" role="dialog" aria-modal="true">
        <h3 class="sw3-choice-title"></h3>
        <p class="sw3-choice-body"></p>
        <div class="sw3-choice-list"></div>
      </div>
    </div>
    <div class="sw3-fade" hidden><span></span></div>
  `;
  syncSubwayOverlayHost(wrap);

  const canvas = wrap.querySelector(".sw3-canvas");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  if (!ktx2Detected) {
    try { ktx2Loader.detectSupport(renderer); ktx2Detected = true; } catch (err) { console.warn("지하철 씬 KTX2 지원 확인 실패:", err); }
  }

  singleton = {
    wrap,
    canvas,
    renderer,
    lineDot: wrap.querySelector(".sw3-line-dot"),
    stationTitle: wrap.querySelector(".sw3-station-title"),
    clockEl: wrap.querySelector(".sw3-clock"),
    routeStrip: wrap.querySelector(".sw3-route-strip"),
    bannerEl: wrap.querySelector(".sw3-banner"),
    platformCtrls: wrap.querySelector(".sw3-platform-controls"),
    tunnelCtrls: wrap.querySelector(".sw3-tunnel-controls"),
    joystick: wrap.querySelector(".sw3-joystick"),
    joyKnob: wrap.querySelector(".sw3-joy-knob"),
    btnStairs: wrap.querySelector(".sw3-btn-stairs"),
    btnMap: wrap.querySelector(".sw3-btn-map"),
    spdBtns: [...wrap.querySelectorAll(".sw3-spd")],
    camBtn: wrap.querySelector(".sw3-cam-btn"),
    alightBtn: wrap.querySelector(".sw3-alight-btn"),
    boardFloat: wrap.querySelector(".sw3-board-float"),
    boardNowBtn: wrap.querySelector(".sw3-board-now-btn"),
    choiceBackdrop: wrap.querySelector(".sw3-choice-backdrop"),
    choiceTitle: wrap.querySelector(".sw3-choice-title"),
    choiceBody: wrap.querySelector(".sw3-choice-body"),
    choiceList: wrap.querySelector(".sw3-choice-list"),
    fadeEl: wrap.querySelector(".sw3-fade"),
    fadeSpan: wrap.querySelector(".sw3-fade span"),
  };
  return singleton;
}

// ── 메인 진입 함수: 일반 이동(지하 공통 역사 + 터널 주행 + 환승 + 지상 전환) 실행 ──
export function openUndergroundExperience(opts) {
  const ui = ensureOverlay();
  const H = opts.helpers;

  return new Promise((resolveSession) => {
    let closed = false;
    let rafId = 0;
    let mode = opts.initialMode === "tunnel" ? "tunnel" : "platform"; // "platform" | "tunnel" | "portal"
    let curStationId = opts.startStationId;
    let rideDir = opts.initialDir || "next";
    let rideNextId = opts.initialNextId || null;
    let rideSpeed = 1;
    let alightRequested = false;
    let tunnelCamMode = 0; // 0: 측면 추격, 1: 전면 기관실, 2: 원경 측면
    let promptOpen = false;
    let choiceResolver = null;
    let stairsCooldown = 0;
    let totalMinutes = 0;
    let transferCount = 0;
    const visitedStations = [H.getStation(curStationId)?.name].filter(Boolean);

    // Three.js 씬 2개(공통 역사 / 터널 주행)를 같은 렌더러로 전환 렌더링
    const platScene = new THREE.Scene();
    platScene.background = new THREE.Color(0x161a24);
    platScene.fog = new THREE.Fog(0x161a24, 34, 92);

    const tunScene = new THREE.Scene();
    tunScene.background = new THREE.Color(0x0b0e15);
    tunScene.fog = new THREE.Fog(0x0b0e15, 22, 95);

    const camera = new THREE.PerspectiveCamera(56, window.innerWidth / window.innerHeight, 0.2, 220);

    // ── 공통 역사(섬식 승강장) 지오메트리 구축 ──
    const platLightAmb = new THREE.AmbientLight(0xdce6ff, 0.85);
    const platLightTop = new THREE.DirectionalLight(0xffffff, 0.85);
    platLightTop.position.set(6, 18, 10);
    const platLightFill = new THREE.PointLight(0xfff1d6, 1.4, 48);
    platLightFill.position.set(0, 5.2, 0);
    const platLightStairs = new THREE.PointLight(0xffe17d, 1.8, 22);
    platLightStairs.position.set(0, 5.0, 18);
    platScene.add(platLightAmb, platLightTop, platLightFill, platLightStairs);

    // 선로 바닥 + 자갈 + 양쪽 레일(x = -6.1, +6.1)
    const pitFloor = new THREE.Mesh(
      new THREE.PlaneGeometry(26, 180),
      new THREE.MeshStandardMaterial({ color: 0x262930, roughness: 0.95 })
    );
    pitFloor.rotation.x = -Math.PI / 2;
    platScene.add(pitFloor);

    const railMat = new THREE.MeshStandardMaterial({ color: 0x9aa4b2, roughness: 0.35, metalness: 0.7 });
    const tieMat = new THREE.MeshStandardMaterial({ color: 0x4b4640, roughness: 0.95 });
    const tieGeo = new THREE.BoxGeometry(2.4, 0.12, 0.26);
    const railGeo = new THREE.BoxGeometry(0.1, 0.14, 180);
    [-6.1, 6.1].forEach((tx) => {
      [-0.75, 0.75].forEach((ox) => {
        const r = new THREE.Mesh(railGeo, railMat);
        r.position.set(tx + ox, 0.16, 0);
        platScene.add(r);
      });
      for (let z = -72; z <= 72; z += 1.6) {
        const t = new THREE.Mesh(tieGeo, tieMat);
        t.position.set(tx, 0.06, z);
        platScene.add(t);
      }
    });

    // 외벽(터널 벽면) + 천장
    const wallMat = new THREE.MeshStandardMaterial({ color: 0x2c3240, roughness: 0.85 });
    const ceilMat = new THREE.MeshStandardMaterial({ color: 0x232834, roughness: 0.9 });
    [-9.6, 9.6].forEach((wx) => {
      const wall = new THREE.Mesh(new THREE.BoxGeometry(0.6, 7.6, 180), wallMat);
      wall.position.set(wx, 3.8, 0);
      platScene.add(wall);
    });
    const ceil = new THREE.Mesh(new THREE.BoxGeometry(20, 0.5, 180), ceilMat);
    ceil.position.set(0, 7.5, 0);
    platScene.add(ceil);

    // 섬식 승강장 본체 (x ∈ [-4.4, 4.4], z ∈ [-26, 26], top y = 1.15)
    const PLAT_Y = 1.15;
    const platDeck = new THREE.Mesh(
      new THREE.BoxGeometry(8.8, PLAT_Y, 52),
      new THREE.MeshStandardMaterial({ color: 0xc9ced6, roughness: 0.75 })
    );
    platDeck.position.set(0, PLAT_Y * 0.5, 0);
    platScene.add(platDeck);

    // 노란 점자블록(양쪽 안전선)
    const yellowMat = new THREE.MeshStandardMaterial({ color: 0xf4c430, roughness: 0.65 });
    [-3.65, 3.65].forEach((yx) => {
      const strip = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.03, 48), yellowMat);
      strip.position.set(yx, PLAT_Y + 0.015, 0);
      platScene.add(strip);
    });

    // 노선 색상 띠(동적으로 색상 변경)
    const lineAccentMat = new THREE.MeshStandardMaterial({ color: 0x996cac, emissive: 0x996cac, emissiveIntensity: 0.25, roughness: 0.4 });
    [-4.32, 4.32].forEach((sx) => {
      const header = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.36, 48), lineAccentMat);
      header.position.set(sx, PLAT_Y + 2.85, 0);
      platScene.add(header);
    });

    // 스크린도어(PSD) — 양쪽 각각 움직이는 유리문 쌍
    const psdGlassMat = new THREE.MeshStandardMaterial({ color: 0x9ad1ff, transparent: true, opacity: 0.28, roughness: 0.15 });
    const psdFrameMat = new THREE.MeshStandardMaterial({ color: 0xadb5c2, roughness: 0.4, metalness: 0.5 });
    const psdDoors = { prev: [], next: [] };
    [["prev", -4.28], ["next", 4.28]].forEach(([side, sx]) => {
      for (let z = -20; z <= 12; z += 8) {
        // 고정 유리벽
        const fix = new THREE.Mesh(new THREE.BoxGeometry(0.08, 2.6, 5.2), psdGlassMat);
        fix.position.set(sx, PLAT_Y + 1.35, z - 4);
        platScene.add(fix);
        const post = new THREE.Mesh(new THREE.BoxGeometry(0.14, 2.75, 0.18), psdFrameMat);
        post.position.set(sx, PLAT_Y + 1.38, z - 1.3);
        platScene.add(post);
        // 열리는 좌/우 문짝
        const leafA = new THREE.Mesh(new THREE.BoxGeometry(0.07, 2.35, 1.18), psdGlassMat);
        const leafB = new THREE.Mesh(new THREE.BoxGeometry(0.07, 2.35, 1.18), psdGlassMat);
        leafA.position.set(sx, PLAT_Y + 1.22, z - 0.6);
        leafB.position.set(sx, PLAT_Y + 1.22, z + 0.6);
        platScene.add(leafA, leafB);
        psdDoors[side].push({ a: leafA, b: leafB, z0: z });
      }
    });

    // 양측 기둥(중앙 통로 시야 확보!) + 천장 중앙 역명판 + 천장 조명
    const pillarMat = new THREE.MeshStandardMaterial({ color: 0xd9dde5, roughness: 0.55 });
    const lampMat = new THREE.MeshBasicMaterial({ color: 0xf4f8ff });
    const stationSignMeshes = [];
    const signGeo = new THREE.PlaneGeometry(3.1, 0.96);
    [-16, -4, 8].forEach((pz) => {
      [-3.85, 3.85].forEach((px) => {
        const pil = new THREE.Mesh(new THREE.BoxGeometry(0.42, 6.4, 0.42), pillarMat);
        pil.position.set(px, PLAT_Y + 3.2, pz);
        platScene.add(pil);
      });
    });
    // 중앙 천장에 매달린 선명한 서울 지하철 역명판 (앞뒤 양면)
    const hangerMat = new THREE.MeshStandardMaterial({ color: 0x6b7280, metalness: 0.6, roughness: 0.4 });
    [-6.5, -17.5].forEach((sz) => {
      const sm = new THREE.Mesh(signGeo, new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide }));
      sm.position.set(0, PLAT_Y + 4.45, sz);
      platScene.add(sm);
      stationSignMeshes.push(sm);
      [-1.1, 1.1].forEach((hx) => {
        const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1.5, 6), hangerMat);
        rod.position.set(hx, PLAT_Y + 5.65, sz);
        platScene.add(rod);
      });
    });
    for (let z = -22; z <= 22; z += 5.5) {
      const lamp = new THREE.Mesh(new THREE.BoxGeometry(4.6, 0.1, 0.45), lampMat);
      lamp.position.set(0, 7.15, z);
      platScene.add(lamp);
    }

    // 양쪽 행선지 전광판(LED)
    const ledGeo = new THREE.PlaneGeometry(3.4, 0.85);
    const ledMatPrev = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide });
    const ledMatNext = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide });
    const ledPrev = new THREE.Mesh(ledGeo, ledMatPrev);
    ledPrev.position.set(-2.35, PLAT_Y + 3.8, -2);
    ledPrev.rotation.y = Math.PI * 0.12;
    const ledNext = new THREE.Mesh(ledGeo, ledMatNext);
    ledNext.position.set(2.35, PLAT_Y + 3.8, -2);
    ledNext.rotation.y = -Math.PI * 0.12;
    platScene.add(ledPrev, ledNext);

    // 계단 구역 (z = +15.5 ~ +24.5)
    const stairsGroup = new THREE.Group();
    const stepMat = new THREE.MeshStandardMaterial({ color: 0x9aa3b2, roughness: 0.7 });
    const stairRailMat = new THREE.MeshStandardMaterial({ color: 0xd0d7e2, metalness: 0.6, roughness: 0.3 });
    for (let s = 0; s < 14; s++) {
      const step = new THREE.Mesh(new THREE.BoxGeometry(3.6, 0.32, 0.62), stepMat);
      step.position.set(0, PLAT_Y + 0.16 + s * 0.28, 16.0 + s * 0.56);
      stairsGroup.add(step);
    }
    [-1.85, 1.85].forEach((rx) => {
      const wall = new THREE.Mesh(new THREE.BoxGeometry(0.18, 1.2, 8.2), stairRailMat);
      wall.position.set(rx, PLAT_Y + 2.4, 19.6);
      wall.rotation.x = -0.45;
      stairsGroup.add(wall);
    });
    const stairsSignMat = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide });
    const stairsSign = new THREE.Mesh(new THREE.PlaneGeometry(3.8, 0.96), stairsSignMat);
    stairsSign.position.set(0, PLAT_Y + 3.9, 15.6);
    stairsSign.rotation.y = Math.PI;
    stairsGroup.add(stairsSign);
    // 바닥 발광 계단 존 표시
    const stairsRingMat = new THREE.MeshBasicMaterial({ color: 0xffd166, transparent: true, opacity: 0.65, side: THREE.DoubleSide });
    const stairsRing = new THREE.Mesh(new THREE.RingGeometry(1.1, 1.5, 28), stairsRingMat);
    stairsRing.rotation.x = -Math.PI / 2;
    stairsRing.position.set(0, PLAT_Y + 0.04, 14.4);
    stairsGroup.add(stairsRing);
    platScene.add(stairsGroup);

    // 승강장 대기 승객 NPC 7명
    const npcConfigs = [
      { x: -2.85, z: -12.2, ry: -Math.PI / 2, c: [0x3b6ea5, 0x2c3442, 0x1e1a18] },
      { x: -2.9, z: -3.4, ry: -Math.PI / 2, c: [0xd96c5b, 0x3b3d4a, 0x362419] },
      { x: -2.75, z: 5.0, ry: -Math.PI / 2, c: [0x4c956c, 0x2a2d36, 0x1c1c1e] },
      { x: 2.85, z: -10.0, ry: Math.PI / 2, c: [0xe9c46a, 0x2f3b52, 0x2b1d14] },
      { x: 2.9, z: -1.8, ry: Math.PI / 2, c: [0x7b68ee, 0x272a33, 0x1f1a18] },
      { x: 2.8, z: 7.4, ry: Math.PI / 2, c: [0xf4a261, 0x353b48, 0x38281c] },
      { x: -1.2, z: 10.2, ry: 0.4, c: [0x52b788, 0x333845, 0x221c1a] },
    ];
    const npcs = npcConfigs.map((cfg, idx) => {
      const m = buildCommuterNPC(...cfg.c);
      m.position.set(cfg.x, PLAT_Y, cfg.z);
      m.rotation.y = cfg.ry;
      platScene.add(m);
      return { mesh: m, baseY: PLAT_Y, phase: idx * 1.1 };
    });

    // 이로이 플레이어 캐릭터
    const playerGroup = new THREE.Group();
    playerGroup.position.set(0, PLAT_Y, 2.5);
    playerGroup.rotation.y = Math.PI;
    let playerMesh = buildFallbackIroi();
    playerGroup.add(playerMesh);
    platScene.add(playerGroup);
    let playerMixer = null, idleAct = null, walkAct = null, activeAct = null;

    loadIroiModel().then((res) => {
      if (closed || !res || !res.charGltf) return;
      const model = res.charGltf.scene;
      model.position.set(0, 0, 0);
      model.rotation.set(0, 0, 0);
      model.scale.setScalar(1);
      model.traverse((o) => {
        if (o.isMesh) {
          o.frustumCulled = false;
          if (o.material && o.material.metalness != null && o.material.metalness > 0.4) o.material.metalness = 0.25;
        }
      });
      model.updateMatrixWorld(true);
      const b = new THREE.Box3().setFromObject(model);
      const h = b.max.y - b.min.y;
      const s = Number.isFinite(h) && h > 0.2 && h < 20 ? 1.44 / h : 0.9;
      model.scale.setScalar(s);
      model.updateMatrixWorld(true);
      const b2 = new THREE.Box3().setFromObject(model);
      const minY = Number.isFinite(b2.min.y) ? b2.min.y : 0;
      model.position.set(0, -minY, 0);
      playerGroup.remove(playerMesh);
      playerMesh = model;
      playerGroup.add(playerMesh);
      if (res.clips.length) {
        playerMixer = new THREE.AnimationMixer(model);
        const findClip = (re) => res.clips.find((c) => re.test(c.name));
        const ic = findClip(/^idle$/i) || findClip(/idle/i) || res.clips[0];
        const wc = findClip(/^walking$/i) || findClip(/walk/i) || findClip(/run/i) || ic;
        idleAct = playerMixer.clipAction(ic);
        walkAct = playerMixer.clipAction(wc);
        activeAct = idleAct;
        idleAct.reset().play();
      }
    });

    // 양쪽 선로 열차 홀더
    const trackTrains = {
      prev: {
        side: "prev", x: -6.1, moveDir: 1, // -z -> +z 방향으로 진입/출발
        holder: new THREE.Group(),
        state: "waiting", timer: 1.5, z: -85, speed: 0, doorOpen: 0, declined: false, enabled: true,
      },
      next: {
        side: "next", x: 6.1, moveDir: -1, // +z -> -z 방향으로 진입/출발
        holder: new THREE.Group(),
        state: "waiting", timer: 4.5, z: 85, speed: 0, doorOpen: 0, declined: false, enabled: true,
      },
    };
    ["prev", "next"].forEach((s) => {
      trackTrains[s].holder.position.set(trackTrains[s].x, 0.22, trackTrains[s].z);
      platScene.add(trackTrains[s].holder);
    });

    // ── 지하 터널 주행 씬 구축 (무한 스크롤 터널 세그먼트 + 지상 출구 포털 램프) ──
    const tunAmb = new THREE.AmbientLight(0xb2c6e8, 1.25);
    const tunHemi = new THREE.HemisphereLight(0xdce8ff, 0x2a3140, 0.75);
    const tunHeadLight = new THREE.SpotLight(0xfff4d6, 5.5, 95, Math.PI * 0.34, 0.45, 1.1);
    tunHeadLight.position.set(0, 3.0, 36);
    tunHeadLight.target.position.set(0, 1.0, 88);
    const tunSideLight = new THREE.DirectionalLight(0xeaf2ff, 1.35);
    tunSideLight.position.set(10, 12, 24);
    tunScene.add(tunAmb, tunHemi, tunHeadLight, tunHeadLight.target, tunSideLight);

    const TUN_SEG_LEN = 12;
    const TUN_SEG_COUNT = 18;
    const tunSegments = [];
    const tunWallMat = new THREE.MeshStandardMaterial({ color: 0x2d3340, roughness: 0.88 });
    const tunArchMat = new THREE.MeshStandardMaterial({ color: 0x414a5c, roughness: 0.82 });
    const tunLampMat = new THREE.MeshBasicMaterial({ color: 0xfff3d4 });
    const tunAccentMat = new THREE.MeshBasicMaterial({ color: 0x996cac });

    for (let i = 0; i < TUN_SEG_COUNT; i++) {
      const seg = new THREE.Group();
      // 바닥
      const fl = new THREE.Mesh(new THREE.BoxGeometry(10.0, 0.3, TUN_SEG_LEN), tunWallMat);
      fl.position.y = -0.15;
      seg.add(fl);
      // 좌/우 벽 + 천장 (열차와 추격 카메라가 여유 있게 들어오는 폭 9.6m)
      const wl = new THREE.Mesh(new THREE.BoxGeometry(0.5, 6.6, TUN_SEG_LEN), tunWallMat);
      wl.position.set(-4.95, 3.2, 0);
      const wr = wl.clone();
      wr.position.x = 4.95;
      const roof = new THREE.Mesh(new THREE.BoxGeometry(10.4, 0.5, TUN_SEG_LEN), tunWallMat);
      roof.position.y = 6.5;
      // 콘크리트 아치 리브(속도감 강조)
      const ribL = new THREE.Mesh(new THREE.BoxGeometry(0.35, 6.2, 0.45), tunArchMat);
      ribL.position.set(-4.6, 3.1, 0);
      const ribR = ribL.clone();
      ribR.position.x = 4.6;
      const ribT = new THREE.Mesh(new THREE.BoxGeometry(9.5, 0.4, 0.45), tunArchMat);
      ribT.position.set(0, 6.1, 0);
      // 노선색 유도 띠 + 천장 조명
      const stripeL = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.24, TUN_SEG_LEN * 0.72), tunAccentMat);
      stripeL.position.set(-4.65, 2.35, 0);
      const stripeR = stripeL.clone();
      stripeR.position.x = 4.65;
      const lamp = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.12, 0.75), tunLampMat);
      lamp.position.set(0, 6.22, 0);
      // 레일 & 침목
      [-0.75, 0.75].forEach((rx) => {
        const r = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.14, TUN_SEG_LEN), railMat);
        r.position.set(rx, 0.14, 0);
        seg.add(r);
      });
      for (let tz = -TUN_SEG_LEN / 2 + 0.8; tz < TUN_SEG_LEN / 2; tz += 1.5) {
        const tie = new THREE.Mesh(tieGeo, tieMat);
        tie.position.set(0, 0.05, tz);
        seg.add(tie);
      }
      seg.add(wl, wr, roof, ribL, ribR, ribT, stripeL, stripeR, lamp);
      seg.position.z = (i - 5) * TUN_SEG_LEN;
      tunScene.add(seg);
      tunSegments.push(seg);
    }

    // 지상 출구 포털(지하 → 지상 전환 컷신 시 전방에 나타나는 밝은 하늘빛 출구!)
    const portalGroup = new THREE.Group();
    const portalGlow = new THREE.Mesh(
      new THREE.PlaneGeometry(14, 10),
      new THREE.MeshBasicMaterial({ color: 0xe8f6ff })
    );
    portalGlow.position.set(0, 4.2, 0);
    portalGlow.rotation.y = Math.PI;
    portalGroup.add(portalGlow);
    portalGroup.visible = false;
    tunScene.add(portalGroup);

    const tunTrainHolder = new THREE.Group();
    tunTrainHolder.position.set(0, 0.22, 0);
    tunTrainHolder.userData.halfLen = 36;
    tunScene.add(tunTrainHolder);

    let loadedLineForTrains = null;
    function applyTrainModelsForLine(lineName, lineColorHex) {
      if (loadedLineForTrains === lineName) return;
      loadedLineForTrains = lineName;
      const setFallback = () => {
        ["prev", "next"].forEach((s) => {
          trackTrains[s].holder.clear();
          const fb = buildFallbackTrain(lineColorHex);
          fb.rotation.y = trackTrains[s].moveDir > 0 ? 0 : Math.PI;
          trackTrains[s].holder.add(fb);
        });
        tunTrainHolder.clear();
        tunTrainHolder.add(buildFallbackTrain(lineColorHex));
        tunTrainHolder.userData.halfLen = 36;
      };
      setFallback();
      loadTrainTemplate(lineName).then((tpl) => {
        if (closed || !tpl || loadedLineForTrains !== lineName) return;
        ["prev", "next"].forEach((s) => {
          trackTrains[s].holder.clear();
          const cl = tpl.clone(true);
          cl.rotation.y = trackTrains[s].moveDir > 0 ? 0 : Math.PI;
          trackTrains[s].holder.add(cl);
        });
        tunTrainHolder.clear();
        tunTrainHolder.add(tpl.clone(true));
        tunTrainHolder.userData.halfLen = tpl.userData.halfLen || 38;
      });
    }

    // ── 선택창 헬퍼 (지하 씬 위에 깔끔하게 표시) ──
    function askChoice(title, body, options) {
      promptOpen = true;
      ui.boardFloat.hidden = true;
      ui.choiceTitle.textContent = title;
      ui.choiceBody.textContent = body || "";
      ui.choiceBody.hidden = !body;
      ui.choiceList.innerHTML = "";
      ui.choiceBackdrop.hidden = false;
      return new Promise((res) => {
        choiceResolver = (val) => {
          choiceResolver = null;
          promptOpen = false;
          ui.choiceBackdrop.hidden = true;
          res(val);
        };
        options.forEach((opt) => {
          const b = document.createElement("button");
          b.type = "button";
          b.className = "sw3-choice-btn" + (opt.primary ? " primary" : "") + (opt.accent ? " accent" : "");
          if (opt.color) b.style.borderLeft = `6px solid ${opt.color}`;
          b.textContent = opt.label;
          b.onclick = () => choiceResolver?.(opt.value);
          ui.choiceList.appendChild(b);
        });
      });
    }

    let bannerTimer = 0;
    function showBanner(html, ms = 2600) {
      clearTimeout(bannerTimer);
      if (!html) { ui.bannerEl.hidden = true; return; }
      ui.bannerEl.innerHTML = html;
      ui.bannerEl.hidden = false;
      if (ms > 0) {
        bannerTimer = setTimeout(() => { ui.bannerEl.hidden = true; }, ms);
      }
    }

    function playFade(text, light = false, holdMs = 450) {
      ui.fadeEl.classList.toggle("light", !!light);
      ui.fadeSpan.textContent = text || "";
      ui.fadeEl.hidden = false;
      ui.fadeEl.classList.add("show");
      return new Promise((res) => setTimeout(res, holdMs));
    }
    function clearFade() {
      ui.fadeEl.classList.remove("show");
      setTimeout(() => { if (!ui.fadeEl.classList.contains("show")) ui.fadeEl.hidden = true; }, 280);
    }

    // ── 현재 역 정보로 승강장 UI·표지판·열차 동기화 ──
    let lastLedKey = { prev: "", next: "" };
    function updateLed(side, statusText) {
      const st = H.getStation(curStationId);
      if (!st) return;
      const lineColor = H.getLineColor(st.line);
      const nb = st[side]?.[0];
      const toward = nb ? H.getToward(st.id, nb, side) : "종착역";
      const key = `${st.id}|${toward}|${statusText}`;
      if (lastLedKey[side] === key) return;
      lastLedKey[side] = key;
      const tex = makeLedBoardTexture({
        toward,
        status: statusText,
        lineColor,
        sideLabel: side === "prev" ? "◀ 상행/내선" : "하행/외선 ▶",
      });
      const mat = side === "prev" ? ledMatPrev : ledMatNext;
      if (mat.map) mat.map.dispose();
      mat.map = tex;
      mat.needsUpdate = true;
    }

    function syncStationVisuals() {
      const st = H.getStation(curStationId);
      if (!st) return;
      const grp = H.getGroup(st.g);
      const colorHex = H.getLineColor(st.line);
      const colorNum = new THREE.Color(colorHex).getHex();
      lineAccentMat.color.setHex(colorNum);
      lineAccentMat.emissive.setHex(colorNum);
      tunAccentMat.color.setHex(colorNum);
      ui.lineDot.style.background = colorHex;
      ui.stationTitle.textContent = `${st.line} ${st.name}역`;
      ui.clockEl.textContent = H.getClockText ? H.getClockText() : "";

      const prevSt = st.prev?.[0] ? H.getStation(st.prev[0]) : null;
      const nextSt = st.next?.[0] ? H.getStation(st.next[0]) : null;
      const signTex = makeStationSignTexture({
        lineShort: H.getLineShort(st.line),
        lineColor: colorHex,
        name: st.name,
        prevName: prevSt?.name || "",
        nextName: nextSt?.name || "",
      });
      stationSignMeshes.forEach((m) => {
        if (m.material.map) m.material.map.dispose();
        m.material.map = signTex;
        m.material.needsUpdate = true;
      });

      const hasXfer = (grp?.lines?.length || 0) > 1;
      const stTex = makeStairsSignTexture(hasXfer);
      if (stairsSignMat.map) stairsSignMat.map.dispose();
      stairsSignMat.map = stTex;
      stairsSignMat.needsUpdate = true;

      trackTrains.prev.enabled = !!prevSt;
      trackTrains.next.enabled = !!nextSt;
      ["prev", "next"].forEach((s) => {
        const tt = trackTrains[s];
        tt.state = "waiting";
        tt.timer = s === "prev" ? 1.0 : 3.2;
        tt.z = tt.moveDir > 0 ? -64 : 64;
        tt.speed = 0;
        tt.doorOpen = 0;
        tt.declined = false;
        tt.holder.visible = tt.enabled;
        tt.holder.position.z = tt.z;
        updateLed(s, tt.enabled ? "곧 열차 도착" : "종착역 (운행 종료)");
      });

      applyTrainModelsForLine(st.line, colorNum);
    }

    function syncHudMode() {
      const isPlat = mode === "platform";
      ui.platformCtrls.hidden = !isPlat;
      ui.tunnelCtrls.hidden = isPlat;
      ui.routeStrip.hidden = isPlat;
      if (!isPlat) ui.boardFloat.hidden = true;
    }

    // ── 계단 메뉴 열기 (나가기 / 환승 / 노선도) ──
    async function openStairsMenu() {
      if (promptOpen || mode !== "platform") return;
      const st = H.getStation(curStationId);
      const grp = H.getGroup(st.g);
      const optsList = [
        { label: `🚪 지상으로 나간다 (${st.name}역 출구)`, value: { act: "exit" }, primary: true },
      ];
      // 환승 가능한 노선 목록 자동 추가
      const otherLines = (grp?.lines || []).filter((l) => l !== st.line);
      otherLines.forEach((line) => {
        const surfaceTarget = H.getSurfaceTransferTarget ? H.getSurfaceTransferTarget(st.name, line) : null;
        optsList.push({
          label: surfaceTarget
            ? `🔁 환승한다 (${line} · ☀️ 지상 승강장)`
            : `🔁 환승한다 (${line})`,
          value: { act: "transfer", line, surfaceTarget },
          color: H.getLineColor(line),
        });
      });
      optsList.push({ label: "🗺️ 노선도를 본다", value: { act: "map" }, accent: true });
      optsList.push({ label: "🚶 승강장으로 돌아간다", value: { act: "cancel" } });

      const pick = await askChoice(
        `🪜 ${st.name}역 계단 (${st.line})`,
        otherLines.length
          ? `지상으로 나가거나 ${otherLines.join(" · ")} 승강장으로 환승할 수 있어요.`
          : `${st.name}역 출입구로 나가거나 노선도를 확인할 수 있어요.`,
        optsList
      );
      if (!pick || pick.act === "cancel") {
        playerGroup.position.z = Math.min(playerGroup.position.z, 11.5);
        stairsCooldown = 1.2;
        return;
      }
      if (pick.act === "exit") {
        await playFade(`🚪 ${st.name}역 지상으로 올라가는 중…`, true, 420);
        finish({ action: "exit", stationId: curStationId, groupIndex: st.g, visitedStations, transfers: transferCount, totalMinutes });
        return;
      }
      if (pick.act === "map") {
        await openMapFromUnderground();
        playerGroup.position.z = Math.min(playerGroup.position.z, 11.5);
        stairsCooldown = 1.0;
        return;
      }
      if (pick.act === "transfer") {
        if (pick.surfaceTarget) {
          await playFade(`☀️ ${pick.line} 지상 승강장으로 환승 중…`, true, 520);
          H.onAdvanceClock?.(3);
          totalMinutes += 3;
          transferCount++;
          finish({
            action: "surface-transfer",
            line: pick.line,
            stationName: st.name,
            stationId: curStationId,
            groupIndex: st.g,
            surfaceTarget: pick.surfaceTarget,
            visitedStations,
            transfers: transferCount,
            totalMinutes,
          });
          return;
        }
        // 지하 노선 환승: 같은 환승 그룹 안에서 선택한 노선의 stationId로 전환
        const targetId = grp.ids.find((id) => H.getStation(id)?.line === pick.line);
        if (!targetId) return;
        await playFade(`🔁 ${st.name}역 ${pick.line} 승강장으로 환승 중…`, false, 560);
        curStationId = targetId;
        H.onAdvanceClock?.(3);
        totalMinutes += 3;
        transferCount++;
        playerGroup.position.set(0, PLAT_Y, 2.5);
        playerGroup.rotation.y = Math.PI;
        stairsCooldown = 1.0;
        syncStationVisuals();
        clearFade();
        showBanner(`🔁 <b>${pick.line} ${st.name}역</b> 승강장에 도착했어요!`, 2600);
      }
    }

    async function openMapFromUnderground() {
      if (!H.openMapViewer) return;
      const st = H.getStation(curStationId);
      promptOpen = true;
      await H.openMapViewer(st.g);
      promptOpen = false;
      syncSubwayOverlayHost(ui.wrap);
      onResize();
    }

    // ── 열차 탑승 선택 → 터널 주행 시작 ──
    let boardingInProgress = false;
    let boardingPromptTrain = null;
    async function promptBoardTrain(tt) {
      if (promptOpen || boardingInProgress || mode !== "platform" || !tt || tt.state !== "door_open") return;
      const st = H.getStation(curStationId);
      const nextId = st?.[tt.side]?.[0];
      if (!nextId) return;
      const toward = H.getToward(st.id, nextId, tt.side);
      const nextSt = H.getStation(nextId);
      boardingPromptTrain = tt;
      const board = await askChoice(
        `🚇 ${st.line} 열차가 도착했어요!`,
        `${toward} 방면 (다음 역: ${nextSt?.name || ""}) · 문이 열렸습니다.`,
        [
          { label: `🚇 탄다 (${toward} 방면)`, value: true, primary: true, color: H.getLineColor(st.line) },
          { label: "🚶 안 탄다 (다음 열차 기다리기)", value: false },
        ]
      );
      boardingPromptTrain = null;
      if (!board) {
        tt.declined = true;
        tt.timer = Math.min(tt.timer, 1.0);
        return;
      }
      // 탑승 확정 즉시 중복 탑승 팝업·플로팅 버튼을 완전히 차단!
      boardingInProgress = true;
      tt.declined = true;
      ui.boardFloat.hidden = true;
      ui.choiceBackdrop.hidden = true;
      await startTunnelRide(tt.side, nextId);
    }

    // ── 터널 주행 루프 (역 → 역 이동, 도중 하차, 지상 포털 전환) ──
    let tunPhase = "cruise"; // "cruise" | "arrive" | "dwell" | "portal"
    let tunProgress = 0;
    let tunDwellTimer = 0;
    let tunScrollZ = 0;
    let tunTrainZ = 0;
    let tunTrainSpeed = 38;
    let portalTargetInfo = null;

    function updateTunnelHud() {
      const curSt = H.getStation(curStationId);
      const nxtSt = rideNextId ? H.getStation(rideNextId) : null;
      const afterId = nxtSt?.[rideDir]?.[0] || null;
      const afterSt = afterId ? H.getStation(afterId) : null;
      const col = H.getLineColor(curSt.line);
      const toward = rideNextId ? H.getToward(curSt.id, rideNextId, rideDir) : "종착역";
      ui.lineDot.style.background = col;
      ui.stationTitle.textContent = `${curSt.line} · ${toward} 방면`;
      ui.clockEl.textContent = H.getClockText ? H.getClockText() : "";
      ui.routeStrip.innerHTML = `
        <span class="sw3-rs-node done">${curSt.name}</span>
        <span class="sw3-rs-arrow" style="color:${col}">━━▶</span>
        <span class="sw3-rs-node cur" style="border-color:${col}">🚇 ${nxtSt ? nxtSt.name : "종착"}</span>
        ${afterSt ? `<span class="sw3-rs-arrow">──▶</span><span class="sw3-rs-node">${afterSt.name}</span>` : `<span class="sw3-rs-end">종착</span>`}
      `;
      if (tunPhase === "dwell") {
        ui.alightBtn.textContent = `🚪 지금 내리기 (${nxtSt?.name || curSt.name}역)`;
        ui.alightBtn.classList.add("ready");
      } else if (alightRequested) {
        ui.alightBtn.textContent = `🔔 하차 예약됨 (${nxtSt?.name || "다음 역"})`;
        ui.alightBtn.classList.add("active");
        ui.alightBtn.classList.remove("ready");
      } else {
        ui.alightBtn.textContent = `🔔 다음 역에서 내리기 (${nxtSt?.name || "다음 역"})`;
        ui.alightBtn.classList.remove("active", "ready");
      }
    }

    async function startTunnelRide(dir, nextId) {
      boardingInProgress = true;
      if (choiceResolver) {
        const prevResolve = choiceResolver;
        choiceResolver = null;
        promptOpen = false;
        prevResolve(false);
      }
      ui.choiceBackdrop.hidden = true;
      ui.boardFloat.hidden = true;
      await playFade("🚇 열차에 탑승했어요…", false, 360);
      mode = "tunnel";
      boardingInProgress = false;
      rideDir = dir;
      rideNextId = nextId;
      alightRequested = false;
      tunPhase = "cruise";
      tunProgress = 0;
      tunDwellTimer = 0;
      tunTrainZ = 0;
      tunTrainSpeed = 38;
      portalGroup.visible = false;
      portalTargetInfo = null;
      syncHudMode();
      updateTunnelHud();
      clearFade();
      const nxtSt = H.getStation(nextId);
      showBanner(`🚇 출발! 다음 역은 <b>${nxtSt?.name || ""}역</b>입니다`, 2400);
    }

    async function alightToPlatform(stationId) {
      const st = H.getStation(stationId);
      await playFade(`🚉 ${st.name}역 승강장에 내리는 중…`, false, 380);
      curStationId = stationId;
      if (visitedStations[visitedStations.length - 1] !== st.name) visitedStations.push(st.name);
      mode = "platform";
      alightRequested = false;
      playerGroup.position.set(0, PLAT_Y, 1.5);
      playerGroup.rotation.y = Math.PI;
      stairsCooldown = 0.8;
      syncStationVisuals();
      syncHudMode();
      clearFade();
      const grp = H.getGroup(st.g);
      const xferLines = (grp?.lines || []).filter((l) => l !== st.line);
      showBanner(
        xferLines.length
          ? `🚉 <b>${st.name}역</b> 하차! 계단에서 <b>${xferLines.join("·")} 환승</b> 또는 지상으로 나갈 수 있어요`
          : `🚉 <b>${st.name}역</b> 승강장에 내렸어요! 계단 앞으로 가면 지상으로 올라갈 수 있어요`,
        3600
      );
    }

    function beginPortalAscent(fromId, toId, portalInfo) {
      mode = "portal";
      tunPhase = "portal";
      tunProgress = 0;
      portalTargetInfo = { fromId, toId, portalInfo };
      portalGroup.visible = true;
      portalGroup.position.set(0, 0, 72);
      ui.tunnelCtrls.hidden = true;
      playChime("arrive");
      const toSt = H.getStation(toId);
      showBanner(`☀️ <b>지상 구간 진입!</b> ${toSt?.name || ""}역 방면으로 올라갑니다…`, 2600);
    }

    // ── 입력 처리 (키보드 WASD/화살표 + 터치 조이스틱 + 버튼) ──
    const keys = { up: false, down: false, left: false, right: false };
    let joyVec = { x: 0, y: 0 };
    let joyPid = null;

    const onKeyDown = (ev) => {
      if (closed) return;
      if (ev.key === "ArrowUp" || ev.code === "KeyW") keys.up = true;
      if (ev.key === "ArrowDown" || ev.code === "KeyS") keys.down = true;
      if (ev.key === "ArrowLeft" || ev.code === "KeyA") keys.left = true;
      if (ev.key === "ArrowRight" || ev.code === "KeyD") keys.right = true;
      if (ev.key === "Escape" && !promptOpen && mode === "platform") openStairsMenu();
    };
    const onKeyUp = (ev) => {
      if (ev.key === "ArrowUp" || ev.code === "KeyW") keys.up = false;
      if (ev.key === "ArrowDown" || ev.code === "KeyS") keys.down = false;
      if (ev.key === "ArrowLeft" || ev.code === "KeyA") keys.left = false;
      if (ev.key === "ArrowRight" || ev.code === "KeyD") keys.right = false;
    };
    window.addEventListener("keydown", onKeyDown);
    window.addEventListener("keyup", onKeyUp);

    const onJoyDown = (ev) => {
      ev.preventDefault();
      joyPid = ev.pointerId;
      ui.joystick.setPointerCapture?.(joyPid);
      updateJoy(ev);
    };
    const updateJoy = (ev) => {
      if (joyPid !== ev.pointerId) return;
      const r = ui.joystick.getBoundingClientRect();
      const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
      const maxR = r.width * 0.36;
      let dx = ev.clientX - cx, dy = ev.clientY - cy;
      const d = Math.hypot(dx, dy);
      if (d > maxR) { dx = (dx / d) * maxR; dy = (dy / d) * maxR; }
      ui.joyKnob.style.transform = `translate(${dx.toFixed(1)}px, ${dy.toFixed(1)}px)`;
      joyVec.x = dx / maxR;
      joyVec.y = dy / maxR;
    };
    const onJoyUp = (ev) => {
      if (joyPid !== ev.pointerId) return;
      joyPid = null;
      joyVec.x = 0; joyVec.y = 0;
      ui.joyKnob.style.transform = "";
    };
    ui.joystick.addEventListener("pointerdown", onJoyDown);
    ui.joystick.addEventListener("pointermove", updateJoy);
    ui.joystick.addEventListener("pointerup", onJoyUp);
    ui.joystick.addEventListener("pointercancel", onJoyUp);

    ui.btnStairs.onclick = () => openStairsMenu();
    ui.btnMap.onclick = () => openMapFromUnderground();
    ui.spdBtns.forEach((b) => {
      b.onclick = () => {
        rideSpeed = Number(b.dataset.spd) || 1;
        ui.spdBtns.forEach((x) => x.classList.toggle("active", x === b));
      };
    });
    ui.camBtn.onclick = () => {
      tunnelCamMode = (tunnelCamMode + 1) % 3;
      const names = ["측면 추격 시점", "기관실 전방 시점", "원경 측면 시점"];
      showBanner(`🎥 ${names[tunnelCamMode]}`, 1200);
    };
    ui.alightBtn.onclick = () => {
      if (mode !== "tunnel") return;
      playChime("bell");
      if (tunPhase === "dwell") {
        alightToPlatform(curStationId);
        return;
      }
      alightRequested = !alightRequested;
      updateTunnelHud();
    };

    const onResize = () => {
      const w = ui.wrap.clientWidth || window.innerWidth;
      const h = ui.wrap.clientHeight || window.innerHeight;
      camera.aspect = w / Math.max(1, h);
      camera.updateProjectionMatrix();
      ui.renderer.setSize(w, h, false);
    };
    const onFsChange = () => {
      syncSubwayOverlayHost(ui.wrap);
      onResize();
    };
    window.addEventListener("resize", onResize);
    document.addEventListener("fullscreenchange", onFsChange);
    document.addEventListener("webkitfullscreenchange", onFsChange);

    // ── 종료 정리 ──
    function finish(result) {
      if (closed) return;
      closed = true;
      cancelAnimationFrame(rafId);
      window.removeEventListener("keydown", onKeyDown);
      window.removeEventListener("keyup", onKeyUp);
      window.removeEventListener("resize", onResize);
      document.removeEventListener("fullscreenchange", onFsChange);
      document.removeEventListener("webkitfullscreenchange", onFsChange);
      ui.joystick.removeEventListener("pointerdown", onJoyDown);
      ui.joystick.removeEventListener("pointermove", updateJoy);
      ui.joystick.removeEventListener("pointerup", onJoyUp);
      ui.joystick.removeEventListener("pointercancel", onJoyUp);
      ui.choiceBackdrop.hidden = true;
      ui.boardFloat.hidden = true;
      ui.bannerEl.hidden = true;
      ui.wrap.hidden = true;
      clearFade();
      resolveSession(result);
    }

    // ── 프레임 업데이트 루프 ──
    let lastT = performance.now();
    function tick(now) {
      if (closed) return;
      rafId = requestAnimationFrame(tick);
      const dt = Math.min(0.12, Math.max(0.001, (now - lastT) / 1000));
      lastT = now;

      if (mode === "platform") {
        updatePlatform(dt, now * 0.001);
        ui.renderer.render(platScene, camera);
      } else {
        updateTunnel(dt, now * 0.001);
        ui.renderer.render(tunScene, camera);
      }
    }

    function updatePlatform(dt, tSec) {
      // NPC 가벼운 호흡 애니메이션
      npcs.forEach((n) => {
        n.mesh.position.y = n.baseY + Math.sin(tSec * 2.1 + n.phase) * 0.025;
      });
      stairsRingMat.opacity = 0.45 + 0.3 * Math.sin(tSec * 4.0);

      // 이로이 이동 (선택창 닫혀 있을 때만)
      let mx = joyVec.x + (keys.right ? 1 : 0) - (keys.left ? 1 : 0);
      let mz = joyVec.y + (keys.down ? 1 : 0) - (keys.up ? 1 : 0);
      const mlen = Math.hypot(mx, mz);
      let moving = false;
      if (!promptOpen && mlen > 0.08) {
        moving = true;
        const speed = 5.4;
        const nx = mx / Math.max(1, mlen), nz = mz / Math.max(1, mlen);
        // 카메라가 +Z 쪽을 바라보므로 화면 위(-mz) = -Z? 아니, 카메라는 +Z 뒤에서 -Z를 바라보게 배치
        // 화면 위(up, mz<0) -> z 감소, 화면 오른쪽(mx>0) -> x 증가
        playerGroup.position.x = Math.max(-3.35, Math.min(3.35, playerGroup.position.x + nx * speed * dt));
        playerGroup.position.z = Math.max(-21.5, Math.min(15.2, playerGroup.position.z + nz * speed * dt));
        const targetYaw = Math.atan2(nx, nz);
        let dy = targetYaw - playerGroup.rotation.y;
        while (dy > Math.PI) dy -= Math.PI * 2;
        while (dy < -Math.PI) dy += Math.PI * 2;
        playerGroup.rotation.y += dy * Math.min(1, dt * 12);
      }
      if (playerMixer) {
        const want = moving ? walkAct : idleAct;
        if (want && want !== activeAct) {
          activeAct?.fadeOut(0.15);
          want.reset().fadeIn(0.15).play();
          activeAct = want;
        }
        playerMixer.update(dt);
      }

      // 계단 존 진입 시 자동 메뉴 오픈
      if (stairsCooldown > 0) stairsCooldown = Math.max(0, stairsCooldown - dt);
      if (!promptOpen && stairsCooldown <= 0 && playerGroup.position.z >= 13.6 && Math.abs(playerGroup.position.x) < 2.4) {
        openStairsMenu();
      }

      // 양쪽 선로 열차 도착·문열림·출발 시뮬레이션
      let boardableTrain = null;
      ["prev", "next"].forEach((side) => {
        const tt = trackTrains[side];
        if (!tt.enabled) return;
        const dir = tt.moveDir;
        if (tt.state === "waiting") {
          tt.timer -= dt;
          if (tt.timer <= 0) {
            tt.state = "approaching";
            tt.z = dir > 0 ? -64 : 64;
            tt.speed = 26;
            tt.declined = false;
            updateLed(side, "열차 진입 중");
            playChime("arrive");
          }
        } else if (tt.state === "approaching") {
          const dist = Math.abs(0 - tt.z);
          tt.speed = Math.max(2.6, Math.min(26, Math.sqrt(dist * 10.5)));
          tt.z += dir * tt.speed * dt;
          if ((dir > 0 && tt.z >= 0) || (dir < 0 && tt.z <= 0)) {
            tt.z = 0;
            tt.speed = 0;
            tt.state = "door_open";
            tt.timer = 7.5;
            updateLed(side, "정차 중 · 문 열림");
            playChime("door");
          }
        } else if (tt.state === "door_open") {
          tt.doorOpen = Math.min(1, tt.doorOpen + dt * 1.6);
          if (!promptOpen) tt.timer -= dt;
          // 플레이어가 문 앞(같은 쪽 승강장)에 서 있으면 자동 탑승 선택창 표시
          const nearSide = side === "prev" ? playerGroup.position.x < -1.6 : playerGroup.position.x > 1.6;
          if (tt.doorOpen >= 0.85 && tt.timer > 0.2 && !tt.declined && !promptOpen && !boardingInProgress) {
            boardableTrain = tt;
            if (nearSide && playerGroup.position.z < 12) {
              promptBoardTrain(tt);
            }
          }
          if (tt.timer <= 0 && !promptOpen) {
            tt.state = "door_close";
            updateLed(side, "문 닫힘 · 곧 출발");
          }
        } else if (tt.state === "door_close") {
          if (boardingPromptTrain === tt && choiceResolver) choiceResolver(false);
          tt.doorOpen = Math.max(0, tt.doorOpen - dt * 1.8);
          if (tt.doorOpen <= 0.01) {
            tt.state = "departing";
            tt.speed = 1.5;
            updateLed(side, "열차 출발");
          }
        } else if (tt.state === "departing") {
          if (boardingPromptTrain === tt && choiceResolver) choiceResolver(false);
          tt.speed = Math.min(30, tt.speed + 9.5 * dt);
          tt.z += dir * tt.speed * dt;
          if (Math.abs(tt.z) > 76) {
            tt.state = "waiting";
            tt.timer = 4.8 + Math.random() * 2.2;
            updateLed(side, "곧 열차 도착");
          }
        }
        tt.holder.visible = tt.enabled && tt.state !== "waiting";
        tt.holder.position.z = tt.z;
        // 스크린도어 슬라이딩 동기화
        const openOff = tt.doorOpen * 1.05;
        psdDoors[side].forEach((d) => {
          d.a.position.z = d.z0 - 0.6 - openOff;
          d.b.position.z = d.z0 + 0.6 + openOff;
        });
      });

      // 승강장 반대쪽에 있더라도 열차가 문 열고 서 있으면 바로 탈 수 있게 퀵 버튼 노출
      if (boardableTrain && boardableTrain.state === "door_open" && !promptOpen && !boardingInProgress) {
        const st = H.getStation(curStationId);
        const nxt = st?.[boardableTrain.side]?.[0];
        const toward = nxt ? H.getToward(st.id, nxt, boardableTrain.side) : "";
        const targetTrain = boardableTrain;
        ui.boardNowBtn.textContent = `🚇 지금 정차 중인 [${toward} 방면] 열차 타기`;
        ui.boardNowBtn.onclick = () => {
          if (targetTrain.state === "door_open" && !boardingInProgress) promptBoardTrain(targetTrain);
        };
        ui.boardFloat.hidden = false;
      } else {
        ui.boardFloat.hidden = true;
      }

      // 3인칭 부드러운 팔로우 카메라 (양쪽 선로와 계단, 이로이가 한눈에 들어오게)
      const wantCamX = playerGroup.position.x * 0.45;
      const wantCamY = PLAT_Y + 4.3;
      const wantCamZ = playerGroup.position.z + 9.2;
      camera.position.x += (wantCamX - camera.position.x) * Math.min(1, dt * 6);
      camera.position.y += (wantCamY - camera.position.y) * Math.min(1, dt * 6);
      camera.position.z += (wantCamZ - camera.position.z) * Math.min(1, dt * 6);
      camera.lookAt(playerGroup.position.x * 0.35, PLAT_Y + 1.35, playerGroup.position.z - 5.5);
    }

    function updateTunnel(dt, tSec) {
      const effDt = dt * rideSpeed;
      const noseZ = tunTrainHolder.userData.halfLen || 36;
      tunHeadLight.position.set(0, 2.8, noseZ + 1);
      tunHeadLight.target.position.set(0, 1.0, noseZ + 54);

      // 지상 포털 상승 컷신
      if (tunPhase === "portal" && portalTargetInfo) {
        tunProgress += dt * 0.56; // 약 1.8초
        const p = Math.min(1, tunProgress);
        const speed = 34;
        tunScrollZ += speed * dt;
        tunSegments.forEach((seg, idx) => {
          const z = ((idx * TUN_SEG_LEN - (tunScrollZ % (TUN_SEG_LEN * TUN_SEG_COUNT))) + TUN_SEG_LEN * TUN_SEG_COUNT) % (TUN_SEG_LEN * TUN_SEG_COUNT) - TUN_SEG_LEN * 5;
          seg.position.z = z;
          // 포털 너머는 숨겨서 밝은 하늘빛이 터널 끝에서 쏟아지게
          seg.visible = z < portalGroup.position.z - 2;
        });
        portalGroup.position.z = noseZ + 52 - p * 44;
        tunTrainHolder.position.y = 0.22 + Math.pow(p, 1.5) * 3.8;
        tunTrainHolder.rotation.x = -p * 0.12;
        camera.position.set(3.25, 2.75 + p * 1.6, noseZ - 14);
        camera.lookAt(0, 2.1 + p * 2.1, noseZ + 28);
        if (p >= 1) {
          const { fromId, toId, portalInfo } = portalTargetInfo;
          portalTargetInfo = null;
          const fromSt = H.getStation(fromId);
          const toSt = H.getStation(toId);
          playFade(`☀️ ${toSt?.name || ""}역 지상 구간으로 나왔어요!`, true, 320).then(() => {
            finish({
              action: "surface-ride",
              line: fromSt.line,
              fromStationId: fromId,
              toStationId: toId,
              fromName: fromSt.name,
              toName: toSt.name,
              dir: rideDir,
              portalInfo,
              visitedStations,
              transfers: transferCount,
              totalMinutes,
            });
          });
        }
        return;
      }

      if (tunPhase === "cruise") {
        // 한 정거장 주행(X1 기준 약 4.2초)
        const hopSec = 4.2;
        tunProgress += effDt / hopSec;
        const speed = tunProgress > 0.78 ? 38 * Math.max(0.15, (1 - tunProgress) / 0.22) : 38;
        tunTrainSpeed = speed;
        tunScrollZ += speed * effDt;
        tunSegments.forEach((seg, idx) => {
          seg.visible = true;
          const z = ((idx * TUN_SEG_LEN - (tunScrollZ % (TUN_SEG_LEN * TUN_SEG_COUNT))) + TUN_SEG_LEN * TUN_SEG_COUNT) % (TUN_SEG_LEN * TUN_SEG_COUNT) - TUN_SEG_LEN * 5;
          seg.position.z = z;
        });
        // 열차 미세 흔들림
        tunTrainHolder.position.y = 0.22 + Math.sin(tSec * 14) * 0.015;
        tunTrainHolder.rotation.z = Math.sin(tSec * 4.5) * 0.008;
        tunTrainHolder.rotation.x = 0;

        // 다음 역이 3D 지상역이고 지상 포털이 연결돼 있으면 65% 지점에서 지상 상승 컷신으로 전환!
        if (tunProgress >= 0.65 && rideNextId) {
          const portalInfo = H.getSurfacePortal ? H.getSurfacePortal(curStationId, rideNextId, rideDir) : null;
          if (portalInfo) {
            const hopMin = Math.round(H.getHopMin(curStationId, rideNextId));
            H.onAdvanceClock?.(hopMin);
            totalMinutes += hopMin;
            beginPortalAscent(curStationId, rideNextId, portalInfo);
            return;
          }
        }

        if (tunProgress >= 1) {
          // 다음 역 도착!
          const hopMin = Math.round(H.getHopMin(curStationId, rideNextId));
          H.onAdvanceClock?.(hopMin);
          totalMinutes += hopMin;
          curStationId = rideNextId;
          const arrivedSt = H.getStation(curStationId);
          if (arrivedSt && visitedStations[visitedStations.length - 1] !== arrivedSt.name) {
            visitedStations.push(arrivedSt.name);
          }
          const nextAfter = arrivedSt?.[rideDir]?.[0] || null;
          playChime("arrive");

          // 하차 예약했거나 종착역이면 바로 승강장으로 하차
          if (alightRequested || !nextAfter) {
            alightToPlatform(curStationId);
            return;
          }
          // 아니면 잠시 정차(2.4초, 정차 중에도 즉시 하차 가능) 후 다음 역 출발
          tunPhase = "dwell";
          tunDwellTimer = 2.4;
          rideNextId = nextAfter;
          updateTunnelHud();
          showBanner(`🚉 <b>${arrivedSt.name}역</b> 도착 — 내리려면 아래 '지금 내리기'를 누르세요`, 2300);
        }
      } else if (tunPhase === "dwell") {
        tunTrainSpeed = 0;
        tunTrainHolder.position.y = 0.22;
        tunTrainHolder.rotation.z = 0;
        tunDwellTimer -= effDt;
        if (tunDwellTimer <= 0) {
          tunPhase = "cruise";
          tunProgress = 0;
          updateTunnelHud();
          const nxt = H.getStation(rideNextId);
          showBanner(`🚇 출발! 다음 역은 <b>${nxt?.name || ""}역</b>`, 1800);
        }
      }

      // 터널 카메라 시점 3종 (열차 선두부 noseZ 기준)
      if (tunnelCamMode === 0) {
        camera.position.set(3.55, 2.55, noseZ + 10.5);
        camera.lookAt(0, 1.85, noseZ - 14);
      } else if (tunnelCamMode === 1) {
        camera.position.set(0, 2.55, noseZ + 0.9);
        camera.lookAt(0, 2.0, noseZ + 58);
      } else {
        camera.position.set(-3.65, 3.0, noseZ - 26);
        camera.lookAt(0, 1.85, noseZ + 12);
      }
    }

    // ── 시작 초기화 ──
    syncSubwayOverlayHost(ui.wrap);
    ui.wrap.hidden = false;
    onResize();
    syncStationVisuals();
    syncHudMode();
    if (mode === "tunnel") {
      updateTunnelHud();
      const nxt = H.getStation(rideNextId);
      showBanner(`🚇 지하 구간 진입! 다음 역은 <b>${nxt?.name || ""}역</b>`, 2600);
    } else {
      const st = H.getStation(curStationId);
      showBanner(`🚉 <b>${st.line} ${st.name}역</b> 승강장 — 열차를 기다려 타거나 계단에서 환승·나가기`, 3200);
    }
    rafId = requestAnimationFrame(tick);
  });
}
