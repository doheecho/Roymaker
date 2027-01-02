// ── 🚇 지하철 일반 이동 (subway_scene.js) ──
// - 승강장: 벨 → 열차 진입 → 스크린도어와 열차 문이 함께 열림 → 이로이가 직접 걸어 들어가면 탑승(타고 내리는 어른 승객 포함)
// - 터널: 역 사이를 달리고, 위쪽 객실 화면에 지난역·다음역·2역 후·3역 후가 나온다. 역마다 진짜 승강장에 서고 문이 열린다
// - 계단(정면)을 올라가면 나가기·환승·노선도, 지상역 앞에서는 오르막을 올라 바로 지상 열차로 이어진다
// 모형은 subway_world.js, 열차는 trains/*.glb, 사람은 models/char_*.glb
import * as THREE from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { KTX2Loader } from "three/addons/loaders/KTX2Loader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { clone as cloneSkinned } from "three/addons/utils/SkeletonUtils.js";
import { DIM, platformFloorY, createKit, buildStation, buildTunnel, rampY } from "./subway_world.js?v=20270317a";
import { signFontReady } from "./metro_signs.js?v=20270317a";
import { CABIN, buildCabin, poseSeated } from "./subway_cabin.js?v=20270317a";

const TRAIN_ASSET_VER = "20261228a";
const CHAR_ASSET_VER = "20261222a"; // neighborhood3d.js CHAR_ASSET_VERSION과 같게(이미 받은 파일을 다시 쓴다)
const { PY, TX, HALF, STAIR_Z0, STAIR_HW, PILLAR_X, PILLAR_Z } = DIM;

// 시간(초) — 한곳에서 고친다
const HOP_SEC = 12.6; // 역 사이 터널 주행(X1). 예전 4.2초의 3배
const BELL_SEC = 3.4; // 벨이 울리고 열차가 보이기까지
const DOOR_SEC = 11; // 문 열려 있는 시간
const RIDE_DOOR_SEC = 8; // 타고 가는 중 역에 섰을 때
const RIDE_IN_Z = 74; // 타고 역에 들어올 때 이만큼 앞에서부터 보인다

const LINE_TO_TRAIN_GLB = {
  "1호선": "line1", "2호선": "line2", "3호선": "line3", "4호선": "line4", "5호선": "line5", "6호선": "line6", "7호선": "line7", "8호선": "line8",
  "수인·분당선": "suin", "경의·중앙선": "gj", "동북선": "dongbuk", "경춘선": "itx", "GTX-A": "gtx", "GTX-B": "ktx", "GTX-C": "ktx",
  "9호선": "line9", "9호선(급행)": "line9", "신분당선": "sbd", "인천국제공항철도": "arex", "우이신설선": "ui", "경강선": "gyeonggang",
};
const OUTFIT_MODELS = {
  set_01: "char_roy_rise1.glb", set_02: "char_roy_white.glb", set_03: "char_roy_mell.glb", set_06: "char_roy_gray.glb", set_07: "char_roy_nike.glb",
  set_08: "char_roy_newjeans1.glb", set_09: "char_roy_gentleman.glb", set_10: "char_roy_secret1.glb", set_11: "char_roy_brucelee.glb",
  set_12: "char_roy_police.glb", set_14: "char_roy_soccer.glb", set_15: "char_roy_taekwon1.glb",
};
// 승강장 어른 승객 [파일, 키(m)]
const ADULTS = [
  ["char_man.glb", 1.76], ["char_woman5_glasses.glb", 1.64], ["char_man2_gentleman.glb", 1.78], ["char_woman1_newjeans.glb", 1.66],
  ["char_man1.glb", 1.73], ["char_woman2_50s.glb", 1.58], ["char_woman3_dongtan.glb", 1.65], ["char_woman5_sh.glb", 1.62],
];
const NPC_COUNT = 16;
const TINTS = [0xffffff, 0xffeedd, 0xe4ecff, 0xf4ffe8];

// ── 소리(파일 없이 그때그때 만든다) ──
let ac = null, master = null, rumble = null;
const soundOn = () => (typeof window.isNbSoundOn === "function" ? window.isNbSoundOn() : true);
function audio() {
  if (!soundOn()) return null;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return null;
  if (!ac) { ac = new AC(); master = ac.createGain(); master.gain.value = 0.9; master.connect(ac.destination); }
  if (ac.state === "suspended") ac.resume().catch(() => {});
  return ac;
}
function tone(f, at, dur, vol = 0.08, type = "sine", f2 = 0) {
  const c = audio(); if (!c) return;
  const t = c.currentTime + at, o = c.createOscillator(), g = c.createGain();
  o.type = type; o.frequency.setValueAtTime(f, t); if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + dur);
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.008); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(g).connect(master); o.start(t); o.stop(t + dur + 0.03);
}
function hiss(at, dur, vol, freq) {
  const c = audio(); if (!c) return;
  const n = Math.floor(c.sampleRate * dur), buf = c.createBuffer(1, n, c.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 1.5);
  const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
  s.buffer = buf; f.type = "bandpass"; f.frequency.value = freq; f.Q.value = 0.7; g.gain.value = vol;
  s.connect(f).connect(g).connect(master); s.start(c.currentTime + at);
}
const SFX = {
  bell(side) { // 따르르르릉 — 방향마다 높이가 조금 다르다
    const f = side === "prev" ? 1180 : 1320;
    for (let i = 0; i < 34; i++) { const at = i * 0.07; tone(i % 2 ? f : f * 0.84, at, 0.085, 0.05, "triangle"); tone((i % 2 ? f : f * 0.84) * 2.76, at, 0.05, 0.012, "sine"); }
  },
  open() { tone(784, 0, 0.32, 0.08); tone(1046, 0.2, 0.42, 0.08); hiss(0, 0.6, 0.12, 2600); },
  close() { for (let i = 0; i < 4; i++) tone(988, i * 0.24, 0.13, 0.055, "square"); hiss(1.0, 0.55, 0.11, 2300); },
  tick() { tone(880, 0, 0.12, 0.06, "triangle"); tone(1175, 0.12, 0.2, 0.06, "triangle"); },
};
// 바퀴 구르는 소리: 빠르기에 맞춰 커지고 높아진다
function setRumble(speed, loud) {
  const c = speed > 0.2 ? audio() : ac;
  if (!c) return;
  if (!rumble) {
    const n = c.sampleRate * 2, buf = c.createBuffer(1, n, c.sampleRate), d = buf.getChannelData(0);
    let v = 0;
    for (let i = 0; i < n; i++) { v = (v + 0.03 * (Math.random() * 2 - 1)) / 1.02; const e = i % 24000; d[i] = v * 3.2 + (e < 900 || (e > 3200 && e < 4000) ? (Math.random() * 2 - 1) * 0.12 : 0); }
    const s = c.createBufferSource(), f = c.createBiquadFilter(), g = c.createGain();
    s.buffer = buf; s.loop = true; f.type = "lowpass"; g.gain.value = 0;
    s.connect(f).connect(g).connect(master); s.start(); rumble = { s, f, g };
  }
  const k = soundOn() ? Math.min(1, speed / 24) : 0;
  rumble.g.gain.setTargetAtTime(0.34 * k * loud, c.currentTime, 0.12);
  rumble.f.frequency.setTargetAtTime(180 + 900 * k, c.currentTime, 0.12);
  rumble.s.playbackRate.setTargetAtTime(0.7 + 0.5 * k, c.currentTime, 0.2);
}

// ── 모델 받기(씬을 다시 열어도 재사용) ──
const gltfLoader = new GLTFLoader();
gltfLoader.setMeshoptDecoder(MeshoptDecoder);
const ktx2Loader = new KTX2Loader().setTranscoderPath("https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/basis/");
gltfLoader.setKTX2Loader(ktx2Loader);
const trainCache = new Map(), charCache = new Map();

// 열차: 칸을 꺼내 앞(+Z)부터 이어 붙이고, 문 자리와 문짝을 찾아 둔다
function loadTrain(lineName) {
  const key = LINE_TO_TRAIN_GLB[lineName] || "line5";
  if (trainCache.has(key)) return trainCache.get(key);
  const p = gltfLoader.loadAsync(`trains/${key}.glb?v=${TRAIN_ASSET_VER}`).then((gltf) => {
    const raw = [];
    gltf.scene.traverse((o) => { const m = /^Car_(\d+)$/.exec(o.name); if (m) raw.push([+m[1], o]); });
    raw.sort((a, b) => a[0] - b[0]);
    if (!raw.length) throw new Error("칸 구조가 없는 열차");
    const all = raw.map((r) => r[1]);
    const cars = all.length > 4 ? [all[0], all[1], all[2], all[all.length - 1]] : all; // 승강장 길이(84m)에 맞춘 4칸
    const root = new THREE.Group(), doors = [], infos = [];
    const seen = new Set();
    cars.forEach((src) => {
      const car = src.clone(true);
      car.position.set(0, 0, 0); car.rotation.set(0, 0, 0); car.updateMatrixWorld(true);
      const bx = new THREE.Box3().setFromObject(car);
      infos.push({ car, z0: bx.min.z, z1: bx.max.z, minY: bx.min.y, w: bx.max.x });
      car.traverse((o) => {
        if (!o.isMesh || seen.has(o.material)) return;
        seen.add(o.material);
        const m = o.material;
        m.envMapIntensity = 0.75;
        if (m.metalness > 0.6) m.metalness = 0.55;
        if (m.name === "Lamp_Head_On") m.emissiveIntensity = 3.2;
        else if (m.name === "Lamp_Tail_On") m.emissiveIntensity = 1.8;
        else if (m.name === "LED_Destination") m.emissiveIntensity = 1.7;
        else if (/Interior/.test(m.name)) { m.emissive?.set(0xffffff); m.emissiveMap = m.map; m.emissiveIntensity = 0.55; } // 객실 불
      });
    });
    const total = infos.reduce((s, c) => s + c.z1 - c.z0, 0);
    let cur = total / 2;
    const v = new THREE.Vector3();
    infos.forEach(({ car, z0, z1, minY }) => {
      // 문짝(왼쪽 = +X쪽) 자리: 앞 문짝 안쪽 모서리가 문 한가운데다
      const zs = [], solo = []; // solo = 한 짝 문(GTX-A, 문짝 노드가 Rear만 있다): 문짝 한가운데가 문 자리
      let two = false; car.traverse((o) => { if (/_Door_L_Front$/.test(o.name)) two = true; });
      car.traverse((o) => {
        if (!o.isMesh || !(two ? /_Door_L_Front$/ : /_Door_L_Rear$/).test(o.parent?.name || "")) return;
        const a = o.geometry.attributes.position, out = two ? zs : solo;
        for (let i = 0; i < a.count; i++) out.push(v.fromBufferAttribute(a, i).applyMatrix4(o.matrixWorld).z);
      });
      zs.sort((a, b) => a - b); solo.sort((a, b) => a - b);
      for (let i = 0, j = 0; i < solo.length; i++) if (i === solo.length - 1 || solo[i + 1] - solo[i] > 0.5) { zs.push((solo[i] + solo[j]) / 2); j = i + 1; }
      const at = cur - z1;
      car.position.set(0, -minY, at);
      zs.forEach((z, i) => { if (i === 0 || z - zs[i - 1] > 0.5) doors.push(z + at); });
      car.traverse((o) => { o.updateMatrix(); if (!/_Door_[LR]_/.test(o.name)) o.matrixAutoUpdate = false; });
      root.add(car);
      cur -= z1 - z0;
    });
    doors.sort((a, b) => b - a); // 앞칸부터
    root.userData = { half: total / 2, doors, shift: infos[0].w < 1.45 ? 1.56 - infos[0].w : 0, cars: infos.map((c) => c.car.position.z + (c.z0 + c.z1) / 2), carHalfs: infos.map((c) => (c.z1 - c.z0) / 2) };
    return root;
  }).catch((err) => {
    console.warn("지하철 열차를 못 불러왔어요 — 간단한 모양으로 대신합니다", key, err);
    trainCache.delete(key);
    return fallbackTrain();
  });
  trainCache.set(key, p);
  return p;
}
function fallbackTrain() {
  const root = new THREE.Group(), doors = [];
  const body = new THREE.MeshStandardMaterial({ color: 0xd5dbe1, roughness: 0.4, metalness: 0.4 }), win = new THREE.MeshStandardMaterial({ color: 0x1d2a38, emissive: 0xffe4a8, emissiveIntensity: 0.4 });
  for (let i = 0; i < 4; i++) {
    const c = new THREE.Group(); c.position.z = (1.5 - i) * 20;
    const a = new THREE.Mesh(new THREE.BoxGeometry(3, 2.9, 19.6), body); a.position.y = 2.5;
    const w = new THREE.Mesh(new THREE.BoxGeometry(3.03, 0.9, 18), win); w.position.y = 2.75;
    c.add(a, w); root.add(c);
    [7.2, 2.4, -2.4, -7.2].forEach((z) => doors.push(c.position.z + z));
  }
  root.userData = { half: 40, doors, cars: [30, 10, -10, -30], carHalfs: [10, 10, 10, 10] };
  return root;
}
// 문짝을 모은다. side = 칸의 왼쪽(+X)만 연다 — 승강장은 늘 진행 방향 왼쪽
function doorNodes(train) {
  const out = [];
  train.traverse((o) => { if (/_Door_L_(Front|Rear)$/.test(o.name) && o.userData.open) out.push([o, o.position.z, o.userData.open[2]]); });
  return out;
}

const loadChar = (f) => {
  if (!charCache.has(f)) charCache.set(f, gltfLoader.loadAsync(`models/${f}?v=${CHAR_ASSET_VER}`).catch((e) => { charCache.delete(f); console.warn("지하철 인물 모델을 못 불러왔어요", f, e); return null; }));
  return charCache.get(f);
};
// 동작 묶음: 기본(걷기·서기) + rise3(여러 서기·전화) — 모두 같은 뼈대라 어른에게도 쓴다
const loadClips = async () => {
  const [a, b] = await Promise.all([loadChar("char_roy_rise1.glb"), loadChar("char_roy_rise3.glb")]);
  const m = new Map();
  [a, b].forEach((g) => g?.animations.forEach((c) => { if (!m.has(c.name)) m.set(c.name, c); }));
  return m;
};
class Actor {
  constructor(gltf, clips, height, tint = 0xffffff) {
    this.root = new THREE.Group();
    const model = cloneSkinned(gltf.scene);
    model.position.set(0, 0, 0); model.rotation.set(0, 0, 0); model.scale.setScalar(1);
    model.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = true; o.frustumCulled = false;
      o.material = o.material.clone();
      if (tint !== 0xffffff) o.material.color.setHex(tint);
      if (o.material.metalness > 0.3) o.material.metalness = 0.1;
      o.material.envMapIntensity = 0.45;
    });
    this.root.add(model);
    this.mixer = new THREE.AnimationMixer(model);
    this.clips = clips; this.acts = {}; this.cur = null; this.name = "";
    this.play("Idle"); this.mixer.update(0.01);
    // 실제 키로 맞추기: 선 자세에서 머리끝 뼈까지 잰다
    model.updateMatrixWorld(true);
    let top = 0, low = 9; const v = new THREE.Vector3();
    model.traverse((o) => { if (o.isBone) { o.getWorldPosition(v); top = Math.max(top, v.y); low = Math.min(low, v.y); } });
    const h = top - Math.min(low, 0);
    if (h > 0.05 && h < 50) model.scale.setScalar(height / h);
    this.model = model;
  }
  // 객실·터널처럼 조명이 약한 데서 제 색으로 보이게 한다
  glow(v) { this.root.traverse((o) => { if (o.isMesh && o.material.emissive) { if (v && !o.material.emissiveMap) { o.material.emissiveMap = o.material.map; o.material.needsUpdate = true; } o.material.emissive.setHex(v ? 0xffffff : 0); o.material.emissiveIntensity = v; } }); }
  play(n, speed = 1) {
    if (!this.clips.has(n)) n = this.clips.has("Idle") ? (n === "Walking" ? "Walking" : "Idle") : [...this.clips.keys()][0];
    if (n === this.name) { if (this.cur) this.cur.timeScale = speed; return; }
    const clip = this.clips.get(n); if (!clip) return;
    const to = (this.acts[n] ||= this.mixer.clipAction(clip));
    to.reset().setEffectiveWeight(1).play(); to.timeScale = speed;
    to.time = Math.random() * clip.duration;
    if (this.cur) to.crossFadeFrom(this.cur, 0.22, false);
    this.cur = to; this.name = n;
  }
}

function hostEl() {
  const fs = document.fullscreenElement || document.webkitFullscreenElement;
  return fs && fs !== document.documentElement && fs !== document.body ? fs : document.body;
}
const syncHost = (w) => { const h = hostEl(); if (w.parentElement !== h) h.appendChild(w); };

let ui = null, world = null;
function ensureOverlay() {
  if (ui) { syncHost(ui.wrap); return ui; }
  const wrap = document.createElement("div");
  wrap.id = "subway-3d-overlay"; wrap.className = "subway-3d-overlay"; wrap.hidden = true;
  wrap.innerHTML = `
    <canvas class="sw3-canvas"></canvas>
    <div class="sw3-top-hud">
      <div class="sw3-line-pill"><span class="sw3-line-dot"></span><b class="sw3-station-title"></b></div>
      <div class="sw3-clock"></div>
    </div>
    <div class="sw3-lcd" hidden aria-live="polite">
      <div class="sw3-lcd-head"><span class="sw3-lcd-op"></span><span class="sw3-lcd-dir"></span></div>
      <div class="sw3-lcd-label">이번역</div>
      <div class="sw3-lcd-main"><i></i><b></b></div>
      <div class="sw3-lcd-bar"></div>
    </div>
    <div class="sw3-guide" hidden><b>🎯</b><span></span><button type="button" aria-label="길안내 그만하기">✕</button></div>
    <div class="sw3-banner" hidden></div>
    <div class="sw3-platform-controls">
      <div class="sw3-joystick" aria-label="이동 조이스틱"><div class="sw3-joy-knob"></div></div>
      <div class="sw3-quick-actions"><button type="button" class="sw3-act-btn sw3-btn-map">🗺️ 노선도 · 길안내</button></div>
    </div>
    <div class="sw3-tunnel-controls" hidden>
      <div class="sw3-speed-group">
        <button type="button" class="sw3-spd active" data-spd="1">X1</button>
        <button type="button" class="sw3-spd" data-spd="2">X2</button>
        <button type="button" class="sw3-spd" data-spd="4">X4</button>
      </div>
      <button type="button" class="sw3-cam-btn">🎥 시점</button>
      <button type="button" class="sw3-voice-btn" aria-label="안내방송 켜기·끄기">🔊</button>
      <button type="button" class="sw3-alight-btn">🔔 다음 역에서 내리기</button>
    </div>
    <div class="sw3-choice-backdrop" hidden>
      <div class="sw3-choice-card" role="dialog" aria-modal="true"><h3 class="sw3-choice-title"></h3><p class="sw3-choice-body"></p><div class="sw3-choice-list"></div></div>
    </div>
    <div class="sw3-fade" hidden><span></span></div>`;
  syncHost(wrap);
  const q = (s) => wrap.querySelector(s);
  const canvas = q(".sw3-canvas");
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance", preserveDrawingBuffer: !!window.__subwayKeepFrame });
  renderer.debug.checkShaderErrors = false;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.5));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  try { ktx2Loader.detectSupport(renderer); } catch (e) { console.warn("지하철 씬 KTX2 지원 확인 실패", e); }
  ui = {
    wrap, canvas, renderer, dot: q(".sw3-line-dot"), title: q(".sw3-station-title"), clock: q(".sw3-clock"), lcd: q(".sw3-lcd"), guide: q(".sw3-guide"), guideT: q(".sw3-guide span"), guideX: q(".sw3-guide button"), banner: q(".sw3-banner"),
    hud: q(".sw3-top-hud"), plat: q(".sw3-platform-controls"), tun: q(".sw3-tunnel-controls"), joy: q(".sw3-joystick"), knob: q(".sw3-joy-knob"), map: q(".sw3-btn-map"),
    spd: [...wrap.querySelectorAll(".sw3-spd")], cam: q(".sw3-cam-btn"), voice: q(".sw3-voice-btn"), alight: q(".sw3-alight-btn"),
    choice: q(".sw3-choice-backdrop"), cTitle: q(".sw3-choice-title"), cBody: q(".sw3-choice-body"), cList: q(".sw3-choice-list"), fade: q(".sw3-fade"), fadeT: q(".sw3-fade span"),
  };
  return ui;
}
// 승강장·터널 모형은 한 번만 만들어 계속 쓴다
function ensureWorld() {
  if (!world) {
    const kit = createKit(ui.renderer);
    const st = buildStation(kit), tun = buildTunnel(kit);
    const holder = { prev: new THREE.Group(), next: new THREE.Group(), ride: new THREE.Group(), opp: new THREE.Group() };
    holder.prev.position.x = -TX; holder.next.position.x = TX;
    holder.next.rotation.y = Math.PI; // 앞머리가 -z로
    st.scene.add(holder.prev, holder.next);
    holder.opp.position.set(tun.OPP_X, 0.22, 400); holder.opp.rotation.y = Math.PI;
    tun.scene.add(holder.ride, holder.opp);
    const roy = new THREE.Group(); st.scene.add(roy);
    world = { kit, st, tun, holder, roy, royActor: null, npcs: [], npcLoading: null, line: null, tpl: null, doors: { prev: [], next: [] }, cabins: new Map(), cabin: null };
  }
  return world;
}

export function openUndergroundExperience(opts) {
  ensureOverlay();
  const H = opts.helpers, W = ensureWorld(), { st: stn, tun, holder, roy } = W;

  return new Promise((resolveSession) => {
    let closed = false, raf = 0, paused = false;
    let mode = opts.initialMode === "tunnel" ? "tunnel" : "platform"; // platform | tunnel | portal
    let curId = opts.startStationId;
    let rideDir = opts.initialDir || "next", rideNext = opts.initialNextId || null;
    let rideSpeed = 1, wantAlight = false, camMode = 0, cabYaw = 0, prompt = false, choiceDone = null, stairsArmed = false;
    let minutes = 0, transfers = 0;
    const visited = [H.getStation(curId)?.name].filter(Boolean);
    const camera = new THREE.PerspectiveCamera(58, 1, 0.18, 260);
    const S = (id) => (id ? H.getStation(id) : null);
    const stName = (n) => (/역$/.test(n) ? n : `${n}역`);

    // ── 이로이 ──
    const P = { x: 0, z: -1.2, yaw: Math.PI, inside: null, auto: null, relZ: 0 }; // inside: 타고 있는 쪽("prev"|"next")
    let camYaw = 0, camPitch = 0; // 화면을 끌어 둘러보기(걸을 때)
    let lookYaw = 0, lookPitch = 0, zoomTo = 1; // 타고 가는 동안 둘러보기, 확대(휠·두 손가락)
    const UP = new THREE.Vector3(0, 1, 0);
    const lookAround = (k = 1) => { if (lookYaw || lookPitch) { camera.rotateOnWorldAxis(UP, lookYaw * k); camera.rotateX(lookPitch * k); } };
    const loadRoy = (async () => {
      const file = OUTFIT_MODELS[window.getEquippedOutfit?.() || ""] || "char_roy_rise1.glb";
      if (W.royFile === file) return;
      const [g, clips] = await Promise.all([loadChar(file), loadClips()]);
      const gl = g || (await loadChar("char_roy_rise1.glb"));
      if (!gl || !clips.size) return;
      roy.clear(); W.royActor = new Actor(gl, clips, 1.34); roy.add(W.royActor.root); W.royFile = file;
    })();

    // ── 어른 승객 ──
    if (!W.npcLoading) W.npcLoading = (async () => {
      const clips = await loadClips();
      for (let i = 0; i < NPC_COUNT; i++) {
        const [f, h] = ADULTS[i % ADULTS.length];
        const g = await loadChar(f);
        if (!g || !clips.size) continue;
        const a = new Actor(g, clips, h * (0.97 + ((i * 7) % 5) * 0.013), TINTS[Math.floor(i / ADULTS.length) % TINTS.length]);
        a.root.visible = false; stn.scene.add(a.root);
        W.npcs.push({ a, i, state: "new", x: 0, z: 0, yaw: 0, path: [], speed: 1.15 + (i % 5) * 0.07, stand: ["Idle", "Idle_02", "Idle_3", "Idle_6", "Phone_Conversation"][i % 5], wait: 0, side: i % 2 ? "next" : "prev", woman: /woman/.test(f) });
      }
    })();
    const sideS = (s) => (s === "prev" ? -1 : 1);
    const lane = (s) => sideS(s) * 3.95;
    // 줄 자리: 문마다 양옆으로 두 명씩
    function takeSlot(n, side) {
      const ds = W.doors[side].filter((d) => Math.abs(d.z) < 26);
      const free = [];
      ds.forEach((d, di) => { for (let k = 0; k < 4; k++) { const key = `${side}${di}-${k}`; if (!W.npcs.some((o) => o !== n && o.slot === key)) free.push([d, k, key]); } });
      if (!free.length) return false;
      // 앞줄부터, 이로이가 있는 가운데 가까운 문을 더 자주 고른다
      free.sort((p, q) => (p[1] >> 1) - (q[1] >> 1) + (Math.abs(p[0].z) - Math.abs(q[0].z)) * 0.03 + (Math.random() - 0.5) * 0.9);
      const [d, k, key] = free[0];
      n.side = side; n.slot = key; n.door = d.z; n.rank = k >> 1;
      n.sx = sideS(side) * (4.05 - (k >> 1) * 0.75); n.sz = d.z + (k % 2 ? 0.78 : -0.78);
      return true;
    }
    const stairsWay = (s) => [[sideS(s) * 3.7, -11.2], [-1.2, -11.6]];
    function goQueue(n, fromStairs) {
      if (!takeSlot(n, Math.random() < 0.5 ? "prev" : "next") && !takeSlot(n, n.side === "prev" ? "next" : "prev")) { n.state = "away"; n.wait = 5; n.a.root.visible = false; return; }
      n.state = "queue"; n.a.root.visible = true;
      if (fromStairs) {
        n.x = -1.2 + Math.random() * 0.8; n.z = -20.5;
        n.path = [[n.x, STAIR_Z0 + 1], ...stairsWay(n.side).slice(0, 1), [lane(n.side) * 0.9, n.sz < -11 ? n.sz : n.sz], [n.sx, n.sz]];
      } else { n.x = n.sx; n.z = n.sz; n.path = []; n.yaw = (sideS(n.side) * Math.PI) / 2; }
    }
    function seedNpcs() { // 역이 바뀌면 자리를 새로 잡는다
      W.npcs.forEach((n) => { n.slot = null; n.rel = null; });
      W.npcs.forEach((n, i) => {
        if (i % 8 < 5) goQueue(n, false);
        else if (i % 8 < 7) { n.state = "away"; n.wait = 1 + Math.random() * 9; n.a.root.visible = false; }
        else { n.state = "rider"; n.side = i % 16 < 8 ? "prev" : "next"; n.a.root.visible = false; } // 다음 열차에서 내릴 사람
      });
    }
    function stepNpcs(dt) {
      for (const n of W.npcs) {
        const a = n.a, T = tracks[n.side];
        if (n.state === "new") { goQueue(n, false); if (n.i % 8 >= 5) { n.slot = null; n.state = "away"; n.wait = 2 + n.i * 0.6; a.root.visible = false; } }
        if (n.state === "away") { n.wait -= dt; if (n.wait <= 0) goQueue(n, true); continue; }
        if (n.state === "rider") {
          if (T.state === "coming" || T.state === "open") {
            if (!n.rel) { // 열차 안 문 앞에 서 있다가 문이 열리면 내린다
              const ds = W.doors[n.side].filter((d) => Math.abs(d.z) < 26 && Math.abs(d.z - P.z) > 1.2); const d = ds[Math.floor(Math.random() * ds.length)];
              if (!d) continue;
              n.door = d.z; n.rel = d.z; n.x = sideS(n.side) * (TX - 0.35); n.yaw = -sideS(n.side) * Math.PI / 2;
            }
            n.z = n.rel + T.z; a.root.visible = Math.abs(T.z) < 60;
            a.play("Idle"); 
            if (T.state === "open" && T.open > 0.85) {
              n.state = "leave"; n.rel = null;
              n.path = [[sideS(n.side) * 3.9, n.door], [sideS(n.side) * 3.75, n.door < -11 ? -11.4 : -10.6], [-1.3 + Math.random() * 0.9, STAIR_Z0 + 1.2], [-1.0, -20.8]];
            }
          }
        } else if (n.state === "queue" && !n.path.length && T.state === "open" && T.open > 0.9 && T.timer < T.hold - 1.6 - n.rank * 0.8 - (n.i % 3) * 0.25 && T.timer > 1.6) {
          n.state = "board"; n.slot = null;
          n.path = [[sideS(n.side) * 4.6, n.door + (n.sz > n.door ? 0.2 : -0.2)], [sideS(n.side) * (TX - 0.25), n.door + (n.sz > n.door ? 0.25 : -0.25)], [sideS(n.side) * (TX + 0.15), n.door + (n.sz > n.door ? 1.7 : -1.7) + (n.rank ? 0.5 : 0)]];
        }
        if (n.state === "aboard") {
          n.z = n.rel + T.z; 
          if (T.state === "wait" || T.state === "bell") { n.rel = null; if (Math.random() < 0.35) { n.state = "rider"; } else { n.state = "away"; n.wait = 2 + Math.random() * 10; } a.root.visible = false; continue; }
        }
        // 길 따라 걷기
        if (n.path.length) {
          const [tx, tz] = n.path[0], dx = tx - n.x, dz = tz - n.z, d = Math.hypot(dx, dz), hurry = n.state === "board" ? 1.25 : 1, step = n.speed * hurry * dt;
          if (d <= step + 0.02) { n.x = tx; n.z = tz; n.path.shift(); } else { n.x += (dx / d) * step; n.z += (dz / d) * step; turn(n, Math.atan2(dx, dz), dt, 9); }
          if (!n.path.length) {
            if (n.state === "leave") { n.state = "away"; n.wait = 3 + Math.random() * 8; a.root.visible = false; continue; }
            if (n.state === "board") { n.state = "aboard"; n.rel = n.z - T.z; }
          }
          a.play("Walking", n.speed * hurry * 0.92);
        } else if (n.state === "queue") { turn(n, (sideS(n.side) * Math.PI) / 2, dt, 5); a.play(n.stand); } else if (n.state === "aboard") { turn(n, -(sideS(n.side) * Math.PI) / 2, dt, 4); a.play("Idle"); }
        const inTrain = Math.abs(n.x) > 5.5;
        a.root.position.set(n.x, inTrain ? PY + 0.06 : platformFloorY(n.x, n.z), n.z);
        a.root.rotation.y = n.yaw;
        if (a.root.visible) a.mixer.update(dt);
        a.model.visible = Math.hypot(n.x - camera.position.x, n.z - camera.position.z) > 2.1; // 화면을 가리면 잠깐 숨긴다
      }
    }
    function turn(o, yaw, dt, k) {
      let d = yaw - o.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
      o.yaw += d * Math.min(1, dt * k);
    }

    // ── 두 선로의 열차 ── (state: wait → bell → coming → open → closing → leaving)
    const mk = (side, dir) => ({ side, dir, state: "wait", timer: 1, z: -dir * 130, v: 0, open: 0, hold: DOOR_SEC, enabled: true, nodes: [], led: "" });
    const tracks = { prev: mk("prev", 1), next: mk("next", -1) };
    const speedNow = () => (P.inside ? rideSpeed : 1);

    function setTrainModel(tpl) {
      if (W.tpl === tpl) return;
      W.tpl = tpl;
      for (const k of ["prev", "next", "ride", "opp"]) {
        holder[k].clear();
        const c = tpl.clone(true); holder[k].add(c);
        if (k === "prev" || k === "next") c.position.x = tpl.userData.shift || 0; // 폭이 좁은 열차(우이신설선)는 승강장 쪽으로 붙인다
        if (k === "opp") c.traverse((o) => { if (o.isMesh) { o.material = tun.bendable(o.material.clone()); o.frustumCulled = false; } });
      }
      W.nodes = { prev: doorNodes(holder.prev), next: doorNodes(holder.next) };
      for (const side of ["prev", "next"]) {
        const f = side === "prev" ? 1 : -1;
        W.doors[side] = tpl.userData.doors.map((z, i) => ({ z: z * f, label: { i: Math.min(15, i) } }));
        stn.setDoors(side, W.doors[side]);
      }
    }

    // 행선지: 갈라지는 노선(5호선 하남검단산행·마천행, 1호선 인천행·신창행…)은 열차마다 종착역이 다르고, 탄 열차는 그 종착역까지 간다
    const svcs = (id, side) => (H.getServices ? H.getServices(id, side) : (S(id)?.[side] || []).slice(0, 1).map((x) => ({ ids: [x], name: S(x).name, w: 1 })));
    const lastSvc = {};
    function pickSvc(side) { // 다음에 들어올 열차의 행선지를 고른다
      const list = svcs(curId, side); if (!list.length) return null;
      const key = `${curId}${side}`, g = !P.inside && H.getGuide?.(curId), prev = lastSvc[key], fits = (v) => g.legIds.slice(1).every((x, i) => v.ids[i] === x);
      let v = null;
      if (g?.kind === "board" && g.side === side && prev && !fits(prev)) v = list.find(fits); // 길안내 중이면 두 대 안에는 꼭 맞는 열차가 온다
      if (!v) { const pool = prev && list.length > 1 ? list.filter((x) => x.ids[0] !== prev.ids[0] || (x.name !== prev.name && list.every((y) => y.ids[0] === prev.ids[0]))) : list, q = pool.length ? pool : list; let r = Math.random() * q.reduce((a, x) => a + x.w, 0); v = q.find((x) => (r -= x.w) <= 0) || q[0]; }
      lastSvc[key] = v; return { ...v, ids: [...v.ids], split: list.length > 1 };
    }
    const dirLabel = (st, side, svc) => {
      if (svc && !svc.ids.length) return "당역 종착";
      if (st.line === "2호선" && /^2\d\d$/.test(st.id) && !/-/.test(svc?.ids[0] || "")) return side === "next" ? "내선순환" : "외선순환";
      if (svc && !svc.loop) return svc.split ? `${svc.name}행` : `${svc.name} 방면`;
      const nb = st[side]?.[0];
      return nb ? `${H.getToward(st.id, nb, side)} 방면` : "종착역";
    };
    function led(side, status, hot = false) {
      const st = S(curId), t = tracks[side], key = `${curId}|${status}|${t.svc?.name}`;
      if (!st || t.led === key) return;
      t.led = key;
      stn.setLed(side, { lineColor: H.getLineColor(st.line), title: dirLabel(st, side, t.svc), status, hot });
    }
    const brief = (s) => s && { name: s.name, num: s.id };
    const briefs = (st, d) => { const l = [...new Set(svcs(st.id, d).map((v) => v.ids[0]))].map(S); return l.length > 1 ? { name: l.map((x) => x.name).join(" · "), num: l[0].id } : brief(l[0] || S(st[d]?.[0])); }; // 갈라지는 역은 다음 역이 둘
    async function setStation(id, riding = null) {
      curId = id;
      const st = S(id), grp = H.getGroup(st.g);
      setTrainModel(await loadTrain(st.line));
      if (closed) return;
      stn.setStation({
        color: H.getLineColor(st.line), cur: brief(st), prev: briefs(st, "prev"), next: briefs(st, "next"),
        transfers: (grp?.lines || []).filter((l) => l !== st.line && !/급행/.test(l)).map((l) => ({ line: l, color: H.getLineColor(l), short: H.getLineShort(l) })),
      });
      tun.setColor(H.getLineColor(st.line));
      for (const s of ["prev", "next"]) {
        const t = tracks[s];
        t.svc = riding?.side === s ? riding.svc : pickSvc(s); t.enabled = !!st[s]?.[0] && svcs(id, s).length > 0; t.state = "wait"; t.timer = s === "prev" ? 3.5 : 12; t.z = -t.dir * 130; t.v = 0; t.open = 0; t.led = ""; t.hold = DOOR_SEC;
        led(s, t.enabled ? "잠시 후 도착" : "이 역이 종착역입니다");
      }
      if (!tracks.prev.enabled) tracks.next.timer = 3.5;
      seedNpcs();
    }

    // 설 때: 일정하게 줄이다가 마지막 3m는 충격 없이 살며시 멎는다
    const stopCurve = (d) => (d > 3 ? Math.sqrt(2 * 2.05 * (d - 0.75)) : 3.04 * Math.pow(d / 3, 2 / 3));
    function stepTracks(dt) {
      for (const side of ["prev", "next"]) {
        const t = tracks[side], mine = P.inside === side;
        if (t.enabled || mine || t.state !== "wait") {
          if (t.state === "wait") {
            t.timer -= dt;
            if (t.timer <= 0 && !prompt) { // 벨이 먼저 울린다
              t.state = "bell"; t.timer = BELL_SEC; if (!t.svc?.ids.length) t.svc = pickSvc(side); led(side, "열차가 들어오고 있습니다", true); SFX.bell(side);
            }
          } else if (t.state === "bell") { t.timer -= dt; if (t.timer <= 0) { t.state = "coming"; t.z = -t.dir * 126; } }
          else if (t.state === "coming") {
            const d = Math.abs(t.z); t.v = Math.min(21, Math.max(0.03, stopCurve(d))); t.a = 0;
            t.z += t.dir * t.v * dt;
            if (t.z * t.dir >= -0.015) { t.z = 0; t.v = 0; t.state = "open"; t.pre = 0.7; t.hold = mine ? RIDE_DOOR_SEC : DOOR_SEC; t.timer = t.hold; led(side, "문이 열립니다", true); if (mine) arrivedAboard(); }
          } else if (t.state === "open") {
            if (t.pre > 0) { t.pre -= dt; if (t.pre <= 0) SFX.open(); } else {
              t.open = Math.min(1, t.open + dt / 1.25); // 스크린도어와 열차 문이 같은 값으로 함께 움직인다
              const hold = prompt || (mine && !t.svc?.ids.length) || (P.auto && P.auto.side === side);
              if (t.open >= 1 && !hold) t.timer -= dt;
              if (t.timer < 2.2) led(side, "문이 닫힙니다", true);
              if (t.timer <= 0) { t.state = "closing"; SFX.close(); t.pre = 1; }
            }
          } else if (t.state === "closing") {
            if (t.pre > 0) t.pre -= dt; else t.open = Math.max(0, t.open - dt / 1.25);
            if (t.open <= 0 && t.pre <= 0) { t.state = "leaving"; t.v = 0; t.a = 0; t.gone = 0; led(side, "열차 출발"); if (P.inside === side) departAboard(side); }
          } else if (t.state === "leaving") {
            t.gone += dt; if (t.gone > 0.8) { t.a = Math.min(2.7 * (1 - t.v / 34), (t.a || 0) + 1.9 * dt); t.v = Math.min(21, t.v + t.a * dt); } // 힘이 천천히 들어간다
            t.z += t.dir * t.v * dt;
            if (mine && t.gone > 5 && !switching) toTunnel();
            else if (!mine && Math.abs(t.z) > 128) { t.state = "wait"; t.timer = 9 + Math.random() * 6; t.v = 0; t.svc = pickSvc(side); led(side, t.enabled ? "다음 열차 준비 중" : "이 역이 종착역입니다"); }
          }
        }
        const h = holder[side];
        h.visible = t.state !== "wait" && t.state !== "bell";
        h.position.set(sideS(side) * TX, 0.22, t.z);
        for (const [o, z0, dz] of W.nodes?.[side] || []) o.position.z = z0 + dz * t.open;
      }
    }

    // ── 타고 내리기 ──
    let switching = false, rideSvc = null;
    function departAboard(side) {
      const st = S(curId);
      if (mode !== "platform" || !st) return;
      if (!tracks[side].svc?.ids.length) return;
      rideDir = side; rideSvc = tracks[side].svc; rideNext = rideSvc.ids[0]; wantAlight = false;
      hud();
    }
    async function toTunnel() {
      switching = true;
      await fade("", false, 260);
      if (closed) return;
      startTunnel(); switching = false; clearFade();
    }
    let tunA = 0, leanZ = 0, leanX = 0, prog = 0, scroll = 0, tunV = 0, oppT = 6, curve = 0, curveTo = 0, curveT = 2, portal = null, portalP = 0, tunT = 0;
    function startTunnel() {
      if (!rideSvc || rideSvc.ids[0] !== rideNext) { const l = svcs(curId, rideDir), v = l.find((x) => x.ids[0] === rideNext) || { ids: [rideNext], name: S(rideNext).name }; rideSvc = { ...v, ids: [...v.ids], split: l.length > 1 }; }
      enterCabinTunnel();
      mode = "tunnel"; prog = 0; tunV = 9.5; tunA = 1.9; leanZ = leanX = 0; tunT = 0; oppT = 3 + Math.random() * 4; holder.opp.position.z = 500;
      tun.bend.uRampZ.value = 9999; tun.bend.uRampS.value = 0; tun.setPortal(null); tun.showAll();
      holder.ride.rotation.set(0, 0, 0); holder.ride.position.set(0, 0.22, 0);
      layRide(0);
      portal = H.getSurfacePortal ? H.getSurfacePortal(curId, rideNext, rideDir) : null;
      if (portal) H.onApproachSurface?.(portal); // 지상 열차 모델을 미리 받아 둔다
      const nx = S(rideNext), line = S(curId).line; // 다음 역 안내방송(지상 구간과 같은 문구)은 터널 화면이 나온 뒤에
      setTimeout(() => { if (!closed && mode !== "platform") window.announceSubwayStop?.(nx.name, "left", line); }, 900);
      hud();
    }
    function addHop() {
      const m = Math.round(H.getHopMin(curId, rideNext)); H.onAdvanceClock?.(m); minutes += m;
    }
    let arriving = false;
    let lastId = null; // 방금 떠나온 역
    async function arriveStation() { // 터널 → 진짜 승강장으로 들어간다
      if (arriving) return; arriving = true;
      addHop();
      const id = rideNext, side = rideDir; lastId = curId;
      await fade("", false, 220);
      if (closed) return;
      const svc = { ...rideSvc, ids: rideSvc.ids.slice(1) }, loc = cabinLoc();
      if (svc.loop && svc.ids.length < 6) { const v = svcs(id, side).find((x) => x.loop); if (v) svc.ids = [...v.ids]; } // 순환선은 계속 돈다
      await setStation(id, { side, svc });
      if (closed) return;
      if (visited[visited.length - 1] !== S(id).name) visited.push(S(id).name);
      const t = tracks[side], o = tracks[side === "prev" ? "next" : "prev"];
      t.state = "coming"; t.z = -t.dir * RIDE_IN_Z; led(side, "열차가 들어오고 있습니다", true); o.timer = 14;
      const d = W.doors[side].reduce((a, b) => (Math.abs(b.z + 3) < Math.abs(a.z + 3) ? b : a));
      P.inside = side; pickInsideCam(d.z); P.relZ = d.z; P.x = sideS(side) * (TX - 0.1); P.z = P.relZ + t.z; P.yaw = -sideS(side) * Math.PI / 2; P.auto = null;
      stn.scene.add(roy);
      if (loc) { const f = side === "prev" ? 1 : -1; P.x = sideS(side) * TX + loc.x * f; P.relZ = loc.z * f; P.z = P.relZ + t.z; P.yaw = loc.yaw + (f < 0 ? Math.PI : 0); } // 객실에서 서 있던 자리 그대로
      rideNext = svc.ids[0] || null; rideSvc = svc;
      mode = "platform"; camYaw = camPitch = lookYaw = lookPitch = 0; camSnap = true; arriving = false;
      hud(); clearFade();
    }
    function arrivedAboard() {
      const st = S(curId);
      const last = !tracks[P.inside].svc?.ids.length;
      if (wantAlight || last) { const d = nearDoor(P.inside, P.z); P.auto = { side: P.inside, pts: [[sideS(P.inside) * TX, d.z], [sideS(P.inside) * 3.6, d.z]] }; }
      banner(last ? `🚉 <b>${stName(st.name)}</b> — 종착역이에요. 모두 내려요` : wantAlight ? `🚉 <b>${stName(st.name)}</b>에 내려요` : `🚉 <b>${stName(st.name)}</b> — 내리려면 열린 문으로 걸어 나가세요`, 3200);
      hud();
    }
    const nearDoor = (side, z) => W.doors[side].reduce((a, b) => (Math.abs(b.z - z) < Math.abs(a.z - z) ? b : a));
    function stepOut() { // 승강장으로 나왔다
      camSnap = camMode === 0; camYaw = camPitch = 0; W.royActor?.glow(0);
      P.inside = null; wantAlight = false; lookYaw = lookPitch = 0;
      const st = S(curId), x = (H.getGroup(st.g)?.lines || []).filter((l) => l !== st.line);
      banner(x.length ? `🚉 <b>${stName(st.name)}</b> — 앞쪽 계단에서 <b>${x.join("·")}</b> 환승 · 나가기` : `🚉 <b>${stName(st.name)}</b> — 앞쪽 계단으로 나가요`, 3400);
      hud();
    }

    // ── 화면 글자 ──
    let bannerT = 0;
    function banner(html, ms = 2600) {
      clearTimeout(bannerT); ui.banner.hidden = !html; if (!html) return;
      ui.banner.innerHTML = html; bannerT = setTimeout(() => { ui.banner.hidden = true; }, ms);
    }
    function fade(text, light, ms) {
      ui.fade.classList.toggle("light", !!light); ui.fadeT.textContent = text || ""; ui.fade.hidden = false; void ui.fade.offsetWidth; ui.fade.classList.add("show");
      return new Promise((r) => setTimeout(r, ms));
    }
    function clearFade() { ui.fade.classList.remove("show"); setTimeout(() => { if (!ui.fade.classList.contains("show")) ui.fade.hidden = true; }, 280); }
    const LCD_OP = (l) => (/^[1-8]호선$/.test(l) ? "서울교통공사" : l);
    function hud() {
      const riding = !!P.inside || mode !== "platform", st = S(curId), t = P.inside ? tracks[P.inside] : null;
      const atStop = mode === "platform" && t && t.state !== "leaving"; // 이미 도착한(들어서는) 역이면 그 역이 "이번역"
      ui.plat.hidden = mode !== "platform"; ui.tun.hidden = !riding || mode === "portal"; ui.lcd.hidden = !riding; ui.hud.hidden = riding; ui.wrap.classList.toggle("riding", riding);
      ui.map.hidden = riding; if (mode !== "platform") ui.plat.hidden = !inCabin();
      guideUi();
      const col = H.getLineColor(st.line);
      ui.dot.style.background = col; ui.title.textContent = `${st.line} ${stName(st.name)}`;
      if (!riding) return;
      const dir = P.inside || rideDir;
      const back = dir === "next" ? "prev" : "next";
      const now = atStop ? st : S(rideNext), last = atStop ? S(lastId && S(lastId)?.line === st.line ? lastId : st[back]?.[0]) : st;
      if (!now) return;
      const ahead = atStop ? t.svc?.ids || [] : (rideSvc?.ids || [rideNext]).slice(1), n2 = S(ahead[0]), n3 = S(ahead[1]), svcNow = atStop ? t.svc : rideSvc;
      const G = guideNow(); ui.alight.classList.toggle("here", G?.alightId === now.id && !wantAlight);
      const toward = dirLabel(now[dir]?.[0] ? now : st, dir, svcNow && { ...svcNow, ids: ahead.length ? ahead : [] });
      W.cabin?.setLcd({ color: col, label: atStop ? "이번 역" : "다음 역", now: now.name, num: now.id, toward, list: [last, now, n2, n3] });
      ui.lcd.style.setProperty("--c", col);
      const key = [col, now.id, last?.id, dir, toward, n2?.id].join("|");
      if (ui.lcd.dataset.key !== key) {
        ui.lcd.dataset.key = key;
        ui.lcd.querySelector(".sw3-lcd-op").textContent = LCD_OP(st.line);
        ui.lcd.querySelector(".sw3-lcd-dir").textContent = toward;
        ui.lcd.querySelector(".sw3-lcd-main i").textContent = now.id;
        const nm = ui.lcd.querySelector(".sw3-lcd-main b"); nm.textContent = now.name; nm.style.fontSize = now.name.length > 6 ? `${(27 / now.name.length).toFixed(2)}em` : "";
        ui.lcd.querySelector(".sw3-lcd-bar").innerHTML = [last, now, n2, n3].map((s, i) => `<span class="${i === 1 ? "on" : ""}${s ? "" : " none"}"><i>${s ? s.id : ""}</i><em${s && s.name.length > 6 ? ` style="font-size:${(8.4 / s.name.length).toFixed(2)}em"` : ""}>${s ? s.name : ""}</em></span>${i === 0 ? '<u aria-hidden="true">▶▶</u>' : ""}`).join("");
      }
      const open = t?.state === "open";
      ui.alight.hidden = mode === "platform" && t?.state === "leaving";
      ui.alight.classList.toggle("ready", !!open); ui.alight.classList.toggle("active", !open && wantAlight);
      ui.alight.textContent = open ? "🚪 지금 내리기" : wantAlight ? `🔔 ${now.name}에서 내려요 (취소)` : `🔔 ${now.name}에서 내리기`;
    }
    // ── 🎯 길안내 ──
    function guideNow() {
      if (!H.getGuide) return null;
      if (P.inside && mode === "platform") { const t = tracks[P.inside]; 
        if (t.state !== "leaving" && lastId) { const g = H.getGuide(lastId, [curId, ...(t.svc?.ids || [])]); if (g?.alightId === curId) return { ...g, text: g.kind === "wrong" ? "반대로 왔어요 — 여기서 내려 건너편 열차를 타요" : `이번 역에서 내려요 — ${g.then}` }; }
        return H.getGuide(curId, t.svc?.ids); }
      return mode === "platform" ? H.getGuide(curId) : H.getGuide(curId, rideSvc?.ids || [rideNext]);
    }
    function guideUi() {
      const g = guideNow(); ui.guide.hidden = !g; if (!g) return;
      let txt = g.text;
      if (g.kind === "board") { // 어느 쪽 승강장인지, 지금 들어온 열차가 맞는지까지
        const t = tracks[g.side], ok = t.svc && g.legIds.slice(1).every((x, i) => t.svc.ids[i] === x), here = ["bell", "coming", "open"].includes(t.state);
        txt = `${g.side === "prev" ? "⬅️ 왼쪽" : "➡️ 오른쪽"} · ${here && t.svc?.split ? (ok ? `지금 온 ${t.svc.name}행을 타요 · ` : `이번 ${t.svc.name}행은 보내고 다음 열차를 타요 · `) : ""}${g.text}`;
      }
      ui.guide.dataset.kind = g.kind; ui.guideT.innerHTML = `<b>${g.goal}</b> ${txt}`;
    }
    ui.guideX.onclick = () => { H.clearGuide?.(); hud(); };
    let guideState = "";
    function guideTick() { const k = [curId, mode, P.inside, tracks.prev.state, tracks.next.state, tracks.prev.svc?.name, tracks.next.svc?.name].join(); if (k !== guideState) { guideState = k; guideUi(); } }

    function ask(title, body, list) {
      prompt = true; keys.u = keys.d = keys.l = keys.r = 0; joy.x = joy.y = 0; ui.knob.style.transform = "";
      ui.cTitle.textContent = title; ui.cBody.textContent = body; ui.cList.innerHTML = ""; ui.choice.hidden = false;
      return new Promise((res) => {
        choiceDone = (v) => { choiceDone = null; prompt = false; ui.choice.hidden = true; res(v); };
        list.forEach((o) => {
          const b = document.createElement("button");
          b.type = "button"; b.className = `sw3-choice-btn${o.primary ? " primary" : ""}${o.accent ? " accent" : ""}${o.pick ? " pick" : ""}`;
          if (o.color) b.style.borderLeft = `6px solid ${o.color}`;
          b.textContent = o.label; b.onclick = () => choiceDone?.(o.value); ui.cList.appendChild(b);
        });
      });
    }

    // ── 계단: 올라가면 나가기·환승 ──
    async function stairsMenu() {
      const st = S(curId), grp = H.getGroup(st.g), others = (grp?.lines || []).filter((l) => l !== st.line);
      const list = [{ label: `🚪 밖으로 나간다 (${stName(st.name)} 출구)`, value: { act: "exit" }, primary: true }];
      const G = H.getGuide?.(curId); if (G?.kind === "goal") list[0].pick = true; else list[0].primary = !G;
      others.sort((a, b) => (G?.line === b) - (G?.line === a)).forEach((line) => { const surf = H.getSurfaceTransferTarget?.(st.name, line); list.push({ label: `🔁 ${line} 타러 간다${surf ? " (지상 승강장)" : ""}`, value: { act: "xfer", line, surf }, color: H.getLineColor(line), pick: G?.kind === "transfer" && G.line === line }); });
      if (G?.kind === "transfer") list.push(list.shift()); // 갈아탈 노선이 맨 위
      list.forEach((o) => { if (o.pick) o.label = `🎯 ${o.label.replace(/^\S+ /, "")}`; });
      list.push({ label: "🗺️ 노선도 · 길안내", value: { act: "map" }, accent: true }, { label: "🚶 승강장으로 내려간다", value: null });
      const pick = await ask(`${stName(st.name)} 대합실`, G ? `${G.goal}까지 길안내 중이에요. 🎯 표시한 쪽으로 가면 돼요.` : others.length ? "밖으로 나가거나 다른 노선으로 갈아탈 수 있어요." : "밖으로 나갈까요?", list);
      if (closed) return;
      const back = () => { P.auto = { pts: [[-0.9, STAIR_Z0 + 1.6]] }; };
      if (!pick) return back();
      if (pick.act === "map") { await openMap(); return back(); }
      if (pick.act === "exit") { if (G?.kind === "goal") H.clearGuide?.(); await fade("", true, 380); finish({ action: "exit", stationId: curId, groupIndex: st.g, visitedStations: visited, transfers, totalMinutes: minutes }); return; }
      transfers++; minutes += 3; H.onAdvanceClock?.(3);
      if (pick.surf) {
        await fade("", true, 420);
        finish({ action: "surface-transfer", line: pick.line, stationName: st.name, stationId: curId, groupIndex: st.g, surfaceTarget: pick.surf, visitedStations: visited, transfers, totalMinutes: minutes });
        return;
      }
      const id = grp.ids.find((x) => S(x)?.line === pick.line);
      if (!id) return back();
      await fade(`${pick.line} 타는 곳으로`, false, 420);
      await setStation(id);
      if (closed) return;
      spawnPlayer(); hud(); clearFade();
      banner(`🔁 <b>${pick.line} ${stName(S(id).name)}</b> 승강장이에요`, 2600);
    }
    async function openMap() {
      if (!H.openMapViewer) return;
      prompt = true; await H.openMapViewer(S(curId).g); prompt = false; syncHost(ui.wrap); resize(); hud();
      const g = guideNow(); if (g) banner(`🎯 <b>${g.goal}</b> 길안내 시작 — ${g.text}`, 4200);
    }
    function spawnPlayer() { stn.scene.add(roy); W.royActor?.glow(0); lastId = null; Object.assign(P, { x: 0, z: -1.2, yaw: Math.PI, inside: null, auto: null }); camYaw = camPitch = 0; camSnap = true; stairsArmed = false; }

    // ── 입력 ──
    const keys = { u: 0, d: 0, l: 0, r: 0 }, joy = { x: 0, y: 0 };
    let joyId = null, dragId = null, dragX = 0, dragY = 0, pinch = 0;
    const touches = new Map();
    const zoomBy = (k) => { zoomTo = Math.max(0.75, Math.min(3, zoomTo * k)); };
    const KEY = { ArrowUp: "u", KeyW: "u", ArrowDown: "d", KeyS: "d", ArrowLeft: "l", KeyA: "l", ArrowRight: "r", KeyD: "r" };
    const onKey = (e) => { const k = KEY[e.code] || KEY[e.key]; if (k) { keys[k] = e.type === "keydown" ? 1 : 0; if (!prompt) e.preventDefault(); } };
    window.addEventListener("keydown", onKey); window.addEventListener("keyup", onKey);
    const joyMove = (e) => {
      if (e.pointerId !== joyId) return;
      const r = ui.joy.getBoundingClientRect(), m = r.width * 0.36; let dx = e.clientX - r.left - r.width / 2, dy = e.clientY - r.top - r.height / 2; const d = Math.hypot(dx, dy);
      if (d > m) { dx *= m / d; dy *= m / d; }
      ui.knob.style.transform = `translate(${dx}px,${dy}px)`; joy.x = dx / m; joy.y = dy / m;
    };
    const joyDown = (e) => { e.preventDefault(); joyId = e.pointerId; ui.joy.setPointerCapture?.(joyId); joyMove(e); };
    const joyUp = (e) => { if (e.pointerId !== joyId) return; joyId = null; joy.x = joy.y = 0; ui.knob.style.transform = ""; };
    const J = [["pointerdown", joyDown], ["pointermove", joyMove], ["pointerup", joyUp], ["pointercancel", joyUp]];
    J.forEach(([n, f]) => ui.joy.addEventListener(n, f));
    const pinchLen = () => { const [a, b] = [...touches.values()]; return Math.hypot(a[0] - b[0], a[1] - b[1]); };
    const cDown = (e) => {
      touches.set(e.pointerId, [e.clientX, e.clientY]); ui.canvas.setPointerCapture?.(e.pointerId);
      if (touches.size === 2) { pinch = pinchLen(); dragId = null; return; }
      if (touches.size === 1) { dragId = e.pointerId; dragX = e.clientX; dragY = e.clientY; }
    };
    const cMove = (e) => {
      if (!touches.has(e.pointerId)) return;
      touches.set(e.pointerId, [e.clientX, e.clientY]);
      if (touches.size === 2) { const l = pinchLen(); if (pinch > 0) zoomBy(l / pinch); pinch = l; return; } // 두 손가락으로 확대
      if (e.pointerId !== dragId) return;
      const dx = (e.clientX - dragX) / camera.zoom, dy = (e.clientY - dragY) / camera.zoom; dragX = e.clientX; dragY = e.clientY;
      if (mode === "platform" && !P.inside) { camYaw -= dx * 0.005; camPitch = Math.max(-0.35, Math.min(0.45, camPitch + dy * 0.003)); }
      else if (inCabin()) { cabYaw -= dx * 0.005; lookPitch = Math.max(-0.4, Math.min(0.5, lookPitch - dy * 0.003)); } // 객실 안: 이로이 둘레로 돌려 본다
      else { lookYaw -= dx * 0.005; lookPitch = Math.max(-0.75, Math.min(0.75, lookPitch - dy * 0.004)); } // 타고 가는 동안: 그 자리에서 고개를 돌린다
    };
    const cUp = (e) => { touches.delete(e.pointerId); pinch = 0; if (e.pointerId === dragId) dragId = null; };
    const cWheel = (e) => { e.preventDefault(); zoomBy(e.deltaY < 0 ? 1.12 : 1 / 1.12); };
    ui.canvas.addEventListener("wheel", cWheel, { passive: false });
    const C = [["pointerdown", cDown], ["pointermove", cMove], ["pointerup", cUp], ["pointercancel", cUp]];
    C.forEach(([n, f]) => ui.canvas.addEventListener(n, f));
    ui.map.onclick = () => openMap();
    ui.spd.forEach((b) => { b.classList.toggle("active", b.dataset.spd === "1"); b.onclick = () => { rideSpeed = +b.dataset.spd || 1; ui.spd.forEach((x) => x.classList.toggle("active", x === b)); }; });
    ui.cam.onclick = () => { lookYaw = lookPitch = 0; zoomTo = 1; if (mode === "portal") return; camMode = (camMode + 1) % 4; camSnap = true; hud(); banner(`🎥 ${["객실 안", "앞쪽 옆 시점", "기관실 시점", "뒤쪽 옆 시점"][camMode]}`, 1100); };
    const voiceUi = () => { ui.voice.textContent = window.isTransitVoiceOn?.() === false ? "🔇" : "🔊"; };
    ui.voice.onclick = () => { window.toggleTransitVoice?.(); voiceUi(); }; voiceUi();
    ui.alight.onclick = () => {
      SFX.tick();
      if (mode === "platform" && P.inside && tracks[P.inside].state === "open") { const d = nearDoor(P.inside, P.z); P.auto = { side: P.inside, pts: [[sideS(P.inside) * TX, d.z], [sideS(P.inside) * 3.6, d.z]] }; return; }
      wantAlight = !wantAlight; hud();
    };
    const resize = () => {
      const w = ui.wrap.clientWidth || innerWidth, h = ui.wrap.clientHeight || innerHeight;
      camera.aspect = w / Math.max(1, h); camera.fov = camera.aspect < 0.8 ? 72 : 58; camera.updateProjectionMatrix(); ui.renderer.setSize(w, h, false);
    };
    const onFs = () => { syncHost(ui.wrap); resize(); };
    window.addEventListener("resize", resize); document.addEventListener("fullscreenchange", onFs); document.addEventListener("webkitfullscreenchange", onFs);

    function finish(result) {
      if (closed) return;
      closed = true; cancelAnimationFrame(raf); setRumble(0, 0); clearTimeout(bannerT);
      window.removeEventListener("keydown", onKey); window.removeEventListener("keyup", onKey); window.removeEventListener("resize", resize);
      document.removeEventListener("fullscreenchange", onFs); document.removeEventListener("webkitfullscreenchange", onFs);
      J.forEach(([n, f]) => ui.joy.removeEventListener(n, f)); C.forEach(([n, f]) => ui.canvas.removeEventListener(n, f)); ui.canvas.removeEventListener("wheel", cWheel);
      ui.choice.hidden = ui.banner.hidden = ui.wrap.hidden = true; ui.lcd.dataset.key = ""; clearFade();
      resolveSession(result);
    }

    // ── 이로이 걷기 ──
    const BLOCKS = [[-STAIR_HW - 0.45, STAIR_HW + 0.45, -31, STAIR_Z0 + 0.1], [-1.35, 1.35, 20.1, 22.9]]; // 계단 덩어리, 엘리베이터
    function blocked(x, z) {
      if (Math.abs(z) > HALF - 0.6) return true;
      for (const [x0, x1, z0, z1] of BLOCKS) if (x > x0 && x < x1 && z > z0 && z < z1) {
        if (z0 === -31 && Math.abs(x) < STAIR_HW - 0.25 && z > -21.5 && (Math.abs(P.x) < STAIR_HW - 0.2 || P.z > STAIR_Z0)) continue; // 정면 계단으로는 들어간다
        return true;
      }
      for (const pz of PILLAR_Z) if (Math.abs(z - pz) < 0.54 && Math.abs(Math.abs(x) - PILLAR_X) < 0.54) return true;
      for (const [bx, bz] of [[-PILLAR_X, 10.8], [PILLAR_X, 10.8], [-PILLAR_X, -3.9], [PILLAR_X, -3.9], [PILLAR_X, -31.6], [-PILLAR_X, -31.6]]) if (Math.abs(x - bx) < 0.5 && Math.abs(z - bz) < 1.35) return true;
      return false;
    }
    function movePlayer(dt) {
      if (P.inside) P.z = P.relZ + tracks[P.inside].z;
      let mx = joy.x + keys.r - keys.l, mz = joy.y + keys.d - keys.u, sp = 3.9, len = Math.hypot(mx, mz);
      if (prompt || switching) len = 0;
      if (len > 0.12 && P.auto && !P.auto.side) P.auto = null;
      if (P.auto) {
        const [tx, tz] = P.auto.pts[0], dx = tx - P.x, dz = tz - P.z, d = Math.hypot(dx, dz);
        if (P.auto.side && tracks[P.auto.side].open < 0.9) len = 0;
        else if (d < 0.08 + 3 * dt) { P.auto.pts.shift(); if (!P.auto.pts.length) P.auto = null; len = 1; mx = dx; mz = dz; const l = Math.hypot(mx, mz) || 1; mx /= l; mz /= l; }
        else { mx = dx / d; mz = dz / d; len = 1; sp = 2.6; }
      } else if (len > 0.12 && inCabin()) { // 객실 카메라 기준
        const k = 1 / Math.max(1, len), c = Math.cos(cabYaw), s = Math.sin(cabYaw), f = P.inside === "prev" ? 1 : -1, a = mx * k, b = -mz * k; mx = (-c * a + s * b) * f; mz = (s * a + c * b) * f; sp = 2.6;
      } else if (len > 0.12) { const k = 1 / Math.max(1, len), c = Math.cos(camYaw), s = Math.sin(camYaw), a = mx * k, b = mz * k; mx = a * c + b * s; mz = -a * s + b * c; }
      const go = len > 0.12;
      if (go) {
        const stairs = P.z < STAIR_Z0 && Math.abs(P.x) < STAIR_HW ? 0.62 : 1;
        let nx = P.x + mx * sp * stairs * dt, nz = P.z + mz * sp * stairs * dt;
        // 스크린도어: 문이 열린 자리로만 드나든다
        const lim = (x, z) => {
          const s = x < 0 ? "prev" : "next", t = tracks[s], ax = Math.abs(x);
          if (ax <= 4.92) return x;
          const d = nearDoor(s, z), ok = t.state === "open" && t.open > 0.72 && Math.abs(z - d.z) < 0.62;
          if (Math.abs(P.x) > 5.62) { // 열차 안
            const z0 = W.tpl.userData.cars.map((c) => c * (s === "prev" ? 1 : -1)).reduce((a, b) => (Math.abs(b + t.z - P.z) < Math.abs(a + t.z - P.z) ? b : a));
            const carLim = Math.max(2.5, (W.cabin?.half ?? W.tpl.userData.carHalfs?.[0] ?? 9.8) - 0.5);
            const zc = z0 + t.z; nz = Math.max(zc - carLim, Math.min(zc + carLim, nz));
            const wide = Math.abs(nz - t.z - nearDoor(s, nz - t.z).z) < 0.62 ? 1.1 : Math.abs(P.x) - TX > 0.62 || TX - Math.abs(P.x) > 0.62 ? (nz = P.z, 1.1) : 0.6; // 의자 앞은 좁다
            const lo = ok ? 0 : TX - wide;
            return Math.sign(x) * Math.max(lo, Math.min(TX + wide, ax));
          }
          return ok ? Math.sign(x) * Math.min(TX + 0.9, ax) : Math.sign(x) * (Math.abs(P.x) > 5 ? Math.abs(P.x) : 4.92);
        };
        nx = lim(nx, nz);
        if (Math.abs(P.x) > 4.95 && Math.abs(P.x) < 5.62) nz = P.z + (nearDoor(P.x < 0 ? "prev" : "next", P.z).z - P.z) * Math.min(1, dt * 8); // 문틀을 지날 땐 가운데로
        if (Math.abs(nx) > 4.92) { P.x = nx; P.z = nz; } else {
          if (!blocked(nx, P.z)) P.x = nx;
          if (!blocked(P.x, nz)) P.z = nz;
        }
        turn(P, Math.atan2(mx, mz), dt, 12);
      }
      // 문틈에 선 채로 닫히면 가까운 쪽으로
      const s = P.x < 0 ? "prev" : "next", t = tracks[s], ax = Math.abs(P.x);
      if (ax > 4.95 && ax < 6 && t.state === "closing") P.x += Math.sign(P.x) * (ax > 5.45 ? 1 : -1) * dt * 2.2;
      if (!P.inside && ax > 5.75) { P.inside = s; pickInsideCam(nearDoor(s, P.z).z); camSnap = camMode === 0; lastId = null;
        { ensureCabin(); const l = platLoc(); cabIdx = nearestCar(l.z); cabYaw = l.z > carZ() ? Math.PI - 0.12 : 0.12; } /* 칸이 길게 보이는 쪽을 본다 */ rideSvc = t.svc; rideNext = t.svc?.ids[0] || null; rideDir = s; wantAlight = false; banner("🚇 탔어요! 문이 닫히면 출발해요", 2200); hud(); }
      else if (P.inside && ax < 4.95) stepOut();
      if (P.inside) {
        const tt = tracks[P.inside];
        P.relZ = P.z - tt.z;
      }
      const actor = W.royActor;
      if (actor) { actor.play(go ? "Walking" : "Idle", go ? 1.35 * (sp / 3.9) : 1); actor.mixer.update(dt); }
      roy.position.set(P.x, ax > 5.4 ? PY + 0.06 : platformFloorY(P.x, P.z), P.z); roy.rotation.set(0, P.yaw, 0);
      // 메뉴는 정면 계단 입구에 올라섰을 때만 뜬다. 한 번 뜨면 계단에서 내려왔다가 다시 가야 또 뜬다(계단 뒤쪽·옆길에서는 안 뜬다)
      const onStairs = !P.inside && Math.abs(P.x) < STAIR_HW && P.z < STAIR_Z0 - 0.7 && P.z > STAIR_Z0 - 9;
      if (!onStairs && P.z > STAIR_Z0 + 0.3) stairsArmed = true;
      if (onStairs && stairsArmed && !prompt && !P.auto && !switching) { stairsArmed = false; stairsMenu(); }
    }

    // ── 카메라 ── camMode 0 객실 안, 1 앞쪽 옆, 2 기관실, 3 뒤쪽 옆 (지상으로 올라갈 때는 늘 바깥에서 본다)
    const outCam = () => (camMode === 0 ? 0 : camMode - 1);
    let camSnap = true; const cp = new THREE.Vector3(), cl = new THREE.Vector3(), look = new THREE.Vector3(0, PY + 1.3, 0);
    let insideCam = [0.55, 3.6];
    function pickInsideCam(z) { // 기둥·계단이 가리지 않는 자리를 고른다
      insideCam = [[0.55, 3.6], [0.55, -3.6], [0.55, 5.2], [3.1, 4.4], [3.1, -4.4]].find(([x, dz]) => {
        for (let k = 0; k <= 12; k++) {
          const px = x + (4.9 - x) * (k / 12), pz = z + dz * (1 - k / 12) + Math.sign(dz) * 0.3 * (1 - k / 12);
          if (pz < STAIR_Z0 + 0.4 && pz > -31.5 && px < STAIR_HW + 0.6) return false;
          for (const q of PILLAR_Z) if (Math.abs(pz - q) < 0.85 && Math.abs(px - PILLAR_X) < 0.75) return false;
          if (Math.abs(pz) > HALF - 1.5) return false;
        }
        return true;
      }) || [3.4, 3];
    }
    function platformCam(dt) {
      if (inCabin() && W.cabin) { const l = platLoc(); cabinCam(dt, l, holder[P.inside], 0); return; }
      roy.visible = true;
      const fy = platformFloorY(P.x, P.z);
      if (P.inside) { // 승강장에 남아 열린 문 너머 이로이를 본다
        const s = sideS(P.inside), t = tracks[P.inside], door = t.state === "open" || t.state === "closing" ? P.z : P.relZ;
        const follow = t.state === "leaving" ? Math.max(-7, Math.min(7, t.z * 0.45)) : 0;
        cp.set(s * insideCam[0], PY + 1.95, Math.max(-HALF + 1.5, Math.min(HALF - 1.5, door + insideCam[1] + follow)));
        cl.set(s * TX, PY + 1.25, t.state === "coming" ? door + t.z * 0.25 : t.state === "leaving" ? door + t.z * 0.6 : P.z);
      } else {
        const d = camera.aspect < 0.8 ? 5.6 : 4.9, h = 2.12 + camPitch * 2.4, yaw = camYaw;
        cp.set(P.x + Math.sin(yaw) * d, fy + h, P.z + Math.cos(yaw) * d);
        cp.x = Math.max(-4.1, Math.min(4.1, cp.x)); cp.z = Math.max(-HALF + 0.8, Math.min(HALF - 0.8, cp.z));
        if (P.z < STAIR_Z0 + 5 && Math.abs(P.x) < STAIR_HW) cp.x *= 0.9;
        if (cp.z < STAIR_Z0 && cp.z > -31 && Math.abs(P.x) > STAIR_HW) cp.x = Math.sign(P.x) * Math.max(2.8, Math.abs(cp.x));
        cl.set(P.x - Math.sin(yaw) * 2.4, fy + 1.5 - camPitch * 1.4, P.z - Math.cos(yaw) * 2.4);
      }
      const k = camSnap ? 1 : Math.min(1, dt * (P.inside ? 3.2 : 7)); camSnap = false;
      camera.position.lerp(cp, k); look.lerp(cl, k); camera.up.set(Math.sin(leanX) * 0.1, 1, 0); camera.lookAt(look); camera.up.set(0, 1, 0); if (P.inside) lookAround();
    }

    // ── 객실 안 ── 이로이가 탄 칸만 속이 있는 객실 모형으로 바꿔 놓고 그 안을 걸어 다닌다
    const CY = PY + 0.06 - 0.22; // 열차 좌표에서 객실 바닥
    let cabIdx = 1, cab = null; // cab = 터널에서 이로이 자리(열차 좌표 x, z, 방향)
    const inCabin = () => camMode === 0 && (mode === "tunnel" || (mode === "platform" && !!P.inside));
    function ensureCabin() {
      const u = W.tpl?.userData; if (!u || !u.cars?.length) return null;
      const key = W.tpl.uuid;
      if (!W.cabins.has(key)) {
        // 2량 경전철(동북선 등)은 u.cars가 2칸뿐이므로 u.cars[2] 참조 시 NaN이 되던 버그를 방지
        const ci = u.cars.length > 2 ? 1 : 0;
        const c = u.cars[ci];
        const rawHalf = u.carHalfs?.[ci] || (u.cars.length >= 2 ? Math.abs(u.cars[0] - u.cars[1]) / 2 : u.half || 9.8);
        const half = Math.max(3.5, rawHalf - 0.12);
        W.cabins.set(key, buildCabin({ doors: u.doors.filter((z) => Math.abs(z - c) < half).map((z) => z - c), half }));
      }
      const C = W.cabins.get(key);
      if (W.cabin !== C) { W.cabin?.group.removeFromParent(); W.cabin = C; seatPeople(C); }
      return C;
    }
    function seatPeople(C) {
      if (!W.people) W.people = (async () => {
        await W.npcLoading; const clips = await loadClips(), out = [];
        for (let i = 0; i < 9; i++) {
          const [f, h] = ADULTS[(i * 3 + 1) % ADULTS.length], g = await loadChar(f); if (!g || !clips.size) continue;
          const a = new Actor(g, clips, h, TINTS[(i + 1) % TINTS.length]); a.glow(0.42); a.root.traverse((o) => { o.castShadow = false; });
          if (i < 7) a.sit = poseSeated(a.model);
          out.push(a);
        }
        return out;
      })();
      W.people.then((list) => {
        if (W.cabin !== C) return;
        list.forEach((a, i) => {
          const seat = i < 7 ? C.seats[(i * 5 + 2) % C.seats.length] : C.stands[(i - 7) % C.stands.length]; if (!seat) return;
          a.root.position.set(seat[0], a.sit ? 0.53 - a.sit : 0, seat[1]); a.root.rotation.y = seat[2]; if (!a.sit) a.play(i % 2 ? "Phone_Conversation" : "Idle_3"); C.group.add(a.root);
        });
        W.crowd = list;
      });
    }
    const carZ = () => W.tpl.userData.cars[Math.min(cabIdx, W.tpl.userData.cars.length - 1)] ?? 0;
    function nearestCar(lz) { let b = 0; W.tpl.userData.cars.forEach((c, i) => { if (Math.abs(c - lz) < Math.abs(W.tpl.userData.cars[b] - lz)) b = i; }); return b; }
    // 객실 모형을 그 열차에 끼우고(보일 때만) 원래 칸은 숨긴다
    function showCabin(holderName) {
      for (const k of ["prev", "next", "ride"]) holder[k].children[0]?.children.forEach((c, i) => { c.visible = !(k === holderName && i === cabIdx); });
      if (!W.cabin) return;
      if (!holderName) { W.cabin.group.visible = false; return; }
      if (W.cabin.group.parent !== holder[holderName]) holder[holderName].add(W.cabin.group);
      W.cabin.group.visible = true; W.cabin.group.position.set(0, CY, carZ()); W.cabin.group.rotation.set(0, 0, 0);
    }
    function platLoc() { const f = P.inside === "prev" ? 1 : -1; return { x: (P.x - sideS(P.inside) * TX) * f, z: P.relZ * f, yaw: P.yaw - (f < 0 ? Math.PI : 0) }; }
    const cabinLoc = () => (cab ? { ...cab } : null);
    function enterCabinTunnel() {
      cab = P.inside && mode !== "tunnel" ? platLoc() : null;
      ensureCabin();
      if (!cab) { cabIdx = Math.min(1, W.tpl.userData.cars.length - 1); cab = { x: 0.1, z: carZ() - 2.4, yaw: 0 }; cabYaw = 0; } // 지상에서 내려왔을 때
      cabIdx = nearestCar(cab.z); P.inside = null; tun.scene.add(roy); W.royActor?.glow(0.3);
    }
    function walkCabin(dt) {
      let mx = joy.x + keys.r - keys.l, mz = -(joy.y + keys.d - keys.u); const len = Math.hypot(mx, mz), go = len > 0.12 && !switching && inCabin();
      if (go) {
        const k = 1 / Math.max(1, len), c = Math.cos(cabYaw), s = Math.sin(cabYaw), dx = (-c * mx + s * mz) * k, dz = (s * mx + c * mz) * k;
        const near = (z) => W.cabin?.doors.some((d) => Math.abs(z - carZ() - d) < 0.55), nz = Math.max(carZ() - W.cabin.half + 0.5, Math.min(carZ() + W.cabin.half - 0.5, cab.z + dz * 2.6 * dt)), wide = near(nz) ? 1.1 : CABIN.AISLE;
        if (near(nz) || Math.abs(cab.x) <= CABIN.AISLE + 0.01) cab.z = nz;
        cab.x = Math.max(-1.1, Math.min(1.1, cab.x + dx * 2.6 * dt)); if (!near(cab.z)) cab.x = Math.max(-wide, Math.min(wide, cab.x));
        turn(cab, Math.atan2(dx, dz), dt, 12);
      }
      const a = W.royActor; if (a) { a.play(go ? "Walking" : "Idle", go ? 1.0 : 1); a.mixer.update(dt); }
      const f = rampY(carZ() + 7), r = rampY(carZ() - 7);
      roy.position.set(cab.x, 0.22 + CY + (f + r) / 2, cab.z); roy.rotation.set(0, cab.yaw, 0);
    }
    const cabP = new THREE.Vector3(), cabL = new THREE.Vector3();
    function cabinCam(dt, loc, h, sway) {
      const y = cabYaw, dx = Math.sin(y), dz = Math.cos(y), c = carZ(), lim = W.cabin.half - 0.3, D = 2.35;
      let k = 1; // 벽·끝에 닿으면 이로이 쪽으로 당긴다
      for (; k > 0.2; k -= 0.05) { const x = loc.x - dx * D * k, z = loc.z - dz * D * k - c; if (Math.abs(x) < 1.12 && Math.abs(z) < lim) break; }
      const mid = Math.abs(dz) * 0.85; // 길이 방향으로 볼 땐 통로 가운데에서 본다
      cabP.set((loc.x - dx * D * k) * (1 - mid), CY + 1.62 + Math.sin(sway * 11) * 0.004 - lookPitch * 0.5, loc.z - dz * D * k); cabL.set(loc.x * (1 - mid * 0.6) + dx * 1.5, CY + 1.16 + lookPitch * 2.2, loc.z + dz * 1.5);
      h.updateMatrixWorld(true); h.localToWorld(cabP); h.localToWorld(cabL);
      const q = camSnap ? 1 : Math.min(1, dt * 12); if (camSnap || camera.position.distanceTo(cabP) > 6) { camera.position.copy(cabP); look.copy(cabL); } else { camera.position.lerp(cabP, q); look.lerp(cabL, q); } camSnap = false;
      camera.up.set(0, 1, 0); camera.lookAt(look);
      roy.visible = k > 0.42;
      for (const a of W.crowd || []) { a.root.getWorldPosition(probe); a.model.visible = probe.setY(camera.position.y).distanceTo(camera.position) > 0.62; }
    }
    function cabinTick(dt, t, moving, open) { const C = W.cabin; if (!C) return; C.setOpen(open); { const a = mode === "platform" ? (P.inside ? (tracks[P.inside].state === "coming" ? -1.9 * Math.min(1, tracks[P.inside].v / 2) : tracks[P.inside].a || 0) : 0) : tunA, k = Math.min(1, dt * 3.2); leanZ += (a * 0.075 - leanZ) * k; leanX += ((mode === "platform" ? 0 : curve * 60) - leanX) * k; C.update(t, moving, [leanZ, leanX]); } (W.crowd || []).forEach((a) => { if (!a.sit) a.mixer.update(dt); }); }

    // ── 터널 달리기 ──
    function layRide(t) { // 칸마다 오르막 높이에 맞춰 놓는다
      const tr = holder.ride.children[0]; if (!tr) return;
      tr.children.forEach((c) => {
        const base = (c.userData.y0 ??= c.position.y), f = rampY(c.position.z + 7), r = rampY(c.position.z - 7);
        const k = Math.min(1, tunV / 22), z = c.position.z; // 칸마다 따로 출렁이고, 굽이에서는 안쪽으로 기운다
        c.position.y = base + (f + r) / 2 + Math.sin(t * 7.3 + z * 0.31) * 0.006 * k; c.rotation.x = -Math.atan2(f - r, 14) - tunA * 0.0006; c.rotation.z = -curve * 5.5 + (Math.sin(t * 2.6 + z * 0.19) * 0.0045 + Math.sin(t * 6.1 + z * 0.4) * 0.0018) * k; c.updateMatrix();
      });
      holder.ride.position.y = 0.22 + Math.sin(t * 13) * 0.008; holder.ride.rotation.z = Math.sin(t * 3.1) * 0.0035;
    }
    function stepTunnel(dt, t) {
      const e = dt * rideSpeed, half = W.tpl?.userData.half || 40; tunT += dt;
      if (mode === "portal") {
        // 1초쯤 위로 올라간 뒤 0.5초 번쩍 → 지상
        portalP += dt; const p = Math.min(1, portalP / 1.05);
        tunV += (26 - tunV) * Math.min(1, dt * 2); scroll += tunV * dt;
        tun.bend.uRampS.value = 0.2; tun.bend.uRampZ.value = half + 14 - p * 46;
        tun.setPortal(half + 62 - p * 48, p);
        if (p >= 1 && portal) { const info = portal; portal = null; flashOut(info); }
      } else {
        prog += e / HOP_SEC;
        // 빠르게 밀어 올리다 → 힘을 빼고 미끄러지다(타행) → 굽은 곳에서는 조금 늦추고 → 역 앞에서 천천히 줄인다
        const want = prog > 0.8 ? 27 - 18 * Math.min(1, (prog - 0.8) / 0.18) : (prog > 0.5 ? 25 : 27.5) - Math.abs(curve) * 1500;
        const aw = Math.max(-2.6, Math.min(2.7 * (1 - tunV / 44), (want - tunV) * 0.9)); tunA += Math.max(-2.2 * e, Math.min(2.2 * e, aw - tunA));
        tunV = Math.max(7, tunV + tunA * e); scroll += tunV * e;
        curveT -= e; if (curveT <= 0) { curveT = 2.5 + Math.random() * 3; curveTo = Math.random() < 0.3 ? 0 : (Math.random() - 0.5) * 0.0042; }
        curve += ((prog > 0.85 ? 0 : curveTo) - curve) * Math.min(1, e * 0.7);
        // 맞은편 열차
        oppT -= e; const o = holder.opp;
        if (oppT <= 0 && prog < 0.7) { o.position.z = 210; oppT = 99; }
        o.position.z -= (tunV + 24) * e; o.visible = o.position.z < 215 && o.position.z > -190;
        if (portal && prog >= 0.84) { mode = "portal"; portalP = 0; curve = 0; o.visible = false; hud(); }
        else if (prog >= 1 && !arriving) arriveStation();
      }
      tun.bend.uCurve.value = curve;
      tun.update(scroll, half, -half); layRide(t);
      const sh = Math.sin(t * 11) * 0.006 * Math.min(1, tunV / 20), inner = inCabin() && W.cabin;
      walkCabin(dt); showCabin(inner ? "ride" : null); roy.visible = !!inner;
      if (inner) { cabinTick(dt, t, Math.min(1, tunV / 20), 0); cabinCam(dt, cab, holder.ride, t); return; }
      const camMode = Math.max(0, outCam());
      if (camMode === 0) { camera.position.set(2.05, 2.3 + sh + rampY(half + 9), half + 9.5); camera.lookAt(-0.2, 1.75 + rampY(half - 12), half - 13); }
      else if (camMode === 1) { camera.position.set(0.25, 2.55 + sh + rampY(half + 0.6), half + 0.6); const f = half + 36; camera.lookAt(curve * 34 * 34 * 0.9 + 0.3, 1.9 + rampY(f), f); }
      else { camera.position.set(2.1, 2.9 + sh + rampY(half - 24), half - 24); camera.lookAt(0.7, 2.0 + rampY(half + 10), half + 10); }
      if (mode === "portal" && camMode === 0) { const k = Math.min(1, portalP * 2.2); camera.position.set(2.6, 2.6 + rampY(half - 13), half + 9.5 - k * 23); camera.lookAt(0.6 * k, 2 + rampY(half - 13 + 22 * k), half - 13 + k * 45); }
      if (mode === "portal") { const k = 1 - Math.min(1, portalP * 2.2); lookAround(k); zoomTo += (1 - zoomTo) * Math.min(1, dt * 6); } else lookAround();
    }
    function flashOut({ ...info }) {
      const from = S(curId), to = S(rideNext); addHop();
      const f = document.createElement("div"); f.className = "sw3-flash"; hostEl().appendChild(f);
      void f.offsetWidth; f.classList.add("on");
      setTimeout(() => {
        finish({ action: "surface-ride", line: from.line, fromStationId: from.id, toStationId: to.id, fromName: from.name, toName: to.name, dir: rideDir, portalInfo: { ...info, fromName: from.name }, visitedStations: visited, transfers, totalMinutes: minutes });
        setTimeout(() => { f.classList.remove("on"); setTimeout(() => f.remove(), 330); }, 60);
      }, 160);
    }

    // ── 프레임 ──
    let last = performance.now(), slowT = 0, frames = 0, tuned = 0;
    function tick(now) {
      if (closed || paused) return;
      raf = requestAnimationFrame(tick);
      const raw = (now - last) / 1000; last = now;
      const dt = Math.min(0.1, Math.max(0.001, raw)), t = now / 1000;
      // 느린 기기에서는 해상도 → 그림자 차례로 줄인다
      frames++; slowT += raw;
      if (slowT > 3) { const fps = frames / slowT; slowT = frames = 0; if (fps < 27 && tuned < 2 && document.visibilityState === "visible") { if (tuned++ === 0) { ui.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.15)); resize(); } else stn.sun.castShadow = false; } }
      step(dt, t);
      if (!closed) ui.renderer.render(mode === "platform" ? stn.scene : tun.scene, camera);
    }
    // 객실 화면은 내가 탄 열차의 반대쪽에 띄우고, 장면은 열차 쪽으로 조금 밀어 열차가 가리지 않게 한다
    let shX = 0, shY = 0, lcdSide = "";
    const probe = new THREE.Vector3();
    function layLcd(dt) {
      const w = ui.wrap.clientWidth || innerWidth, h = ui.wrap.clientHeight || innerHeight, tall = w < h * 0.95;
      camera.zoom += (zoomTo - camera.zoom) * Math.min(1, dt * 10);
      let trainRight = lcdSide === "left";
      if (mode === "platform" && P.inside) { const v = probe.set(1, 0, 0).applyQuaternion(camera.quaternion).x * sideS(P.inside); if (Math.abs(v) > 0.12) trainRight = v > 0; if (inCabin()) trainRight = true; }
      else if (mode !== "platform") {
        if (inCabin()) trainRight = true; else if (outCam() === 1 && mode === "tunnel") trainRight = false;
        else { const v = probe.set(1, 0, 0).applyQuaternion(camera.quaternion).x * -Math.sign(camera.position.x); if (Math.abs(v) > 0.12) trainRight = v > 0; } // 열차(x=0)가 카메라의 어느 쪽인가
      }
      const side = tall ? "mid" : trainRight ? "left" : "right";
      if (side !== lcdSide) { lcdSide = side; ui.lcd.dataset.side = side; }
      const on = !ui.lcd.hidden, k = Math.min(1, dt * 5);
      shX += ((on && !tall && !inCabin() ? (trainRight ? -0.1 : 0.1) : 0) - shX) * k; shY += ((on && tall && !inCabin() ? 0.15 : 0) - shY) * k;
      if (Math.abs(shX) + shY < 0.003) { camera.clearViewOffset(); camera.updateProjectionMatrix(); } else camera.setViewOffset(w, h, shX * w, -shY * h, w, h);
    }
    function step(dt, t) {
      layLcd(dt);
      if (mode === "platform") {
        const n = P.inside && !prompt ? speedNow() : 1; // 타고 있을 때는 배속이 역에서도 먹는다
        for (let i = 0; i < n; i++) { const before = P.inside; stepTracks(dt); movePlayer(i ? dt * 0.999 : dt); if (closed || mode !== "platform") break; if (i === 0 || before) stepNpcs(dt); }
        if (closed) return;
        if (mode === "platform") {
          const T = tracks;
          stn.setClock(H.getClockText?.() || ""); ui.clock.textContent = H.getClockText?.() || "";
          stn.update(dt, t, P, { prev: T.prev.open, next: T.next.open }, { prev: ["bell", "coming", "closing"].includes(T.prev.state), next: ["bell", "coming", "closing"].includes(T.next.state) });
          if (P.inside) { ensureCabin(); const l = platLoc(); cabIdx = nearestCar(l.z); }
          showCabin(inCabin() ? P.inside : null); if (inCabin()) cabinTick(dt, t, Math.min(1, T[P.inside].v / 20), T[P.inside].open);
          platformCam(dt); guideTick();
          const near = Math.max(...["prev", "next"].map((s) => (["coming", "leaving"].includes(T[s].state) ? T[s].v * Math.max(0.15, 1 - Math.max(0, Math.abs(T[s].z) - 40) / 90) : 0)));
          setRumble(near, 1);
          if (P.inside) hudTick();
          return;
        }
      }
      stepTunnel(dt, t); if (closed) return;
      setRumble(tunV, 0.8);
    }
    let hudState = "";
    function hudTick() { const k = tracks[P.inside].state + wantAlight; if (k !== hudState) { hudState = k; hud(); } }

    // ── 시작 ──
    window.__subwayDbg = { P, tracks, W, camera, get mode() { return mode; }, get prog() { return prog; }, set prog(v) { prog = v; }, set camMode(v) { camMode = v; }, get camMode() { return camMode; }, set cabYaw(v) { cabYaw = v; }, get cab() { return cab; }, get svc() { return rideSvc; }, guide: () => guideNow(), npcs: W.npcs, get cur() { return curId; }, step, draw() { ui.renderer.render(mode === "platform" ? stn.scene : tun.scene, camera); return ui.renderer.info.render; }, hold(v) { paused = v; if (!v) { last = performance.now(); raf = requestAnimationFrame(tick); } } }; // 점검용
    (async () => {
      syncHost(ui.wrap); ui.wrap.hidden = false; resize();
      ui.plat.hidden = ui.tun.hidden = ui.lcd.hidden = true; ui.hud.hidden = false; ui.title.textContent = ""; ui.clock.textContent = "";
      await fade(mode === "tunnel" ? "" : "승강장으로 내려가는 중…", false, 60);
      const cap = (p, ms) => Promise.race([p, new Promise((r) => setTimeout(r, ms))]);
      await cap(signFontReady, 2500);
      await setStation(curId);
      await cap(loadRoy, 7000);
      if (mode === "platform") await cap(W.npcLoading, 3500);
      if (closed) return;
      ui.renderer.compile(stn.scene, camera); ui.renderer.compile(tun.scene, camera);
      if (mode === "tunnel") startTunnel();
      else { spawnPlayer(); const st = S(curId); hud(); banner(`<b>${st.line} ${stName(st.name)}</b> — 열차가 서면 열린 문으로 걸어 들어가세요`, 4200); }
      clearFade(); last = performance.now(); raf = requestAnimationFrame(tick);
    })().catch((err) => { console.warn("지하철 화면을 열지 못했다", err); finish(null); });
  });
}
