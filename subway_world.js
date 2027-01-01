// ── 🚇 지하철 일반 이동: 지하 승강장·터널 3D 모형 (subway_world.js) ──
// subway_scene.js가 가져다 쓴다. 그림 파일 없이 모양·무늬를 모두 코드로 만든다(광고판은 지어낸 가게·행사).
// 단위 1 = 실제 1m. 승강장은 가운데 섬식, z축을 따라 길고 -z 쪽 정면에 나가는 계단이 있다.
import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import * as SG from "./metro_signs.js?v=20270317a";

// 승강장 치수
export const DIM = {
  PY: 1.2, // 승강장 바닥 높이
  HW: 5.4, // 승강장 절반 폭
  PSD_X: 5.26, // 스크린도어 자리
  TX: 7.05, // 선로 가운데
  HALF: 42, // 승강장 절반 길이
  CEIL: 3.9, // 바닥에서 천장까지
  STAIR_Z0: -13, // 계단 첫 단
  STAIR_Z1: -21.4, // 계단 끝(대합실 바닥 시작)
  STAIR_RISE: 4.6,
  STAIR_HW: 2.15,
  PILLAR_X: 2.55,
  PILLAR_Z: [-35.2, -28, -8.4, 6.2, 15.6, 28, 35.2],
};
export function platformFloorY(x, z) {
  const { PY, STAIR_Z0, STAIR_Z1, STAIR_RISE, STAIR_HW } = DIM;
  if (Math.abs(x) < STAIR_HW + 0.1 && z < STAIR_Z0 && z > -31) {
    return PY + STAIR_RISE * Math.min(1, (STAIR_Z0 - z) / (STAIR_Z0 - STAIR_Z1));
  }
  return PY;
}

const FONT = '"SeoulNamsan","Pretendard","Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif';
let ANISO = 4;

export function canvasTex(w, h, draw, { repeat = false, srgb = true } = {}) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  draw(c.getContext("2d"), w, h);
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = ANISO;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  else SG.onSignFont(() => { const g = c.getContext("2d"); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, w, h); draw(g, w, h); t.needsUpdate = true; }); // 안내판 글꼴이 늦게 오면 다시 그린다
  return t;
}
function rng(seed) {
  let s = seed >>> 0 || 1;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}
const hash = (str) => [...String(str)].reduce((h, c) => (h * 31 + c.codePointAt(0)) >>> 0, 7);
function speckle(g, w, h, n, r, a = 0.06) {
  for (let i = 0; i < n; i++) {
    g.fillStyle = r() < 0.5 ? `rgba(0,0,0,${a * r()})` : `rgba(255,255,255,${a * r()})`;
    g.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2);
  }
}
function fitText(g, text, x, y, maxW, size, weight = 700) {
  let s = size;
  do { g.font = `${weight} ${s}px ${FONT}`; s -= 2; } while (g.measureText(text).width > maxW && s > 10);
  g.fillText(text, x, y);
}
function roundRect(g, x, y, w, h, r) {
  g.beginPath();
  g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}
// 역번호 동그라미
function numBadge(g, cx, cy, r, color, text, dim = false) {
  g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fillStyle = color; g.globalAlpha = dim ? 0.45 : 1; g.fill();
  g.globalAlpha = 1;
  g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle";
  fitText(g, text, cx, cy + r * 0.06, r * 1.7, Math.round(r * 1.05), 800);
}

// 같은 재질끼리 한 덩어리로 합쳐 그리기 횟수를 줄인다
class Batch {
  constructor() { this.map = new Map(); }
  add(geo, mat, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) {
    const m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz)).setPosition(x, y, z);
    const g = geo.clone().applyMatrix4(m);
    if (!this.map.has(mat)) this.map.set(mat, []);
    this.map.get(mat).push(g);
    return this;
  }
  build(parent, { receive = false } = {}) {
    for (const [mat, list] of this.map) {
      const g = mergeGeometries(list, false);
      list.forEach((x) => x.dispose());
      const mesh = new THREE.Mesh(g, mat);
      mesh.receiveShadow = receive;
      mesh.matrixAutoUpdate = false;
      parent.add(mesh);
    }
    return parent;
  }
}
// 실제 크기(m)에 맞춰 무늬가 되풀이되는 상자·판. tile = 무늬 한 장의 크기(m)
function box(w, h, d, tile = 1) {
  const g = new THREE.BoxGeometry(w, h, d), uv = g.attributes.uv;
  const s = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) {
    const i = f * 4 + k;
    uv.setXY(i, (uv.getX(i) * s[f][0]) / tile, (uv.getY(i) * s[f][1]) / tile);
  }
  return g;
}
function plane(w, h, tile = 0) {
  const g = new THREE.PlaneGeometry(w, h), uv = g.attributes.uv;
  if (tile) for (let i = 0; i < 4; i++) uv.setXY(i, (uv.getX(i) * w) / tile, (uv.getY(i) * h) / tile);
  return g;
}
const cyl = (r, h, n = 10) => new THREE.CylinderGeometry(r, r, h, n);

// ── 무늬 ──
function texFloor() {
  // 회색 석재 타일(0.3m) — 물결처럼 밝고 어두운 줄이 엇갈린다
  return canvasTex(1024, 1024, (g, w) => {
    const r = rng(11), n = 8, s = w / n;
    const tones = ["#a6a5a1", "#acaba7", "#9a9996", "#b3b2ad"];
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
      const zig = (x + (y % 4 < 2 ? y % 4 : 4 - (y % 4))) % 4;
      g.fillStyle = tones[zig]; g.fillRect(x * s, y * s, s, s);
      for (let k = 0; k < 90; k++) {
        g.fillStyle = r() < 0.5 ? "rgba(40,40,42,.10)" : "rgba(255,255,255,.14)";
        g.fillRect(x * s + r() * s, y * s + r() * s, 1 + r() * 3, 1 + r() * 3);
      }
      g.strokeStyle = "rgba(60,60,62,.55)"; g.lineWidth = 2; g.strokeRect(x * s + 1, y * s + 1, s - 2, s - 2);
    }
  }, { repeat: true });
}
function texTactile() {
  return canvasTex(256, 256, (g, w) => {
    g.fillStyle = "#e0a91c"; g.fillRect(0, 0, w, w);
    for (let y = 0; y < 6; y++) for (let x = 0; x < 6; x++) {
      const cx = (x + 0.5) * (w / 6), cy = (y + 0.5) * (w / 6);
      const gr = g.createRadialGradient(cx - 4, cy - 4, 2, cx, cy, 15);
      gr.addColorStop(0, "#ffdb6b"); gr.addColorStop(0.75, "#eab52c"); gr.addColorStop(1, "#a97a0c");
      g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, 14, 0, 7); g.fill();
    }
    g.strokeStyle = "rgba(90,60,0,.5)"; g.lineWidth = 3; g.strokeRect(0, 0, w, w);
  }, { repeat: true });
}
function texWallTile() {
  return canvasTex(512, 512, (g, w) => {
    const r = rng(5), nx = 4, ny = 8;
    for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
      const l = 236 + Math.round(r() * 14);
      const gr = g.createLinearGradient(0, (y * w) / ny, 0, ((y + 1) * w) / ny);
      gr.addColorStop(0, `rgb(${l},${l},${l - 3})`); gr.addColorStop(1, `rgb(${l - 14},${l - 14},${l - 17})`);
      g.fillStyle = gr; g.fillRect((x * w) / nx, (y * w) / ny, w / nx, w / ny);
      g.strokeStyle = "rgba(120,120,118,.6)"; g.lineWidth = 2.5; g.strokeRect((x * w) / nx, (y * w) / ny, w / nx, w / ny);
    }
  }, { repeat: true });
}
function texCeiling() {
  return canvasTex(512, 512, (g, w) => {
    const r = rng(9);
    g.fillStyle = "#d3d5d6"; g.fillRect(0, 0, w, w);
    speckle(g, w, w, 5000, r, 0.1);
    g.strokeStyle = "rgba(70,74,80,.75)"; g.lineWidth = 5;
    for (let k = 0; k <= 2; k++) { g.beginPath(); g.moveTo(0, k * 256); g.lineTo(w, k * 256); g.stroke(); }
    g.beginPath(); g.moveTo(0, 0); g.lineTo(0, w); g.stroke();
  }, { repeat: true });
}
function texConcrete(dark = false) {
  return canvasTex(1024, 1024, (g, w) => {
    const r = rng(dark ? 21 : 33);
    g.fillStyle = dark ? "#6b6a66" : "#8d8c87"; g.fillRect(0, 0, w, w);
    for (let i = 0; i < 90; i++) { // 얼룩
      const x = r() * w, y = r() * w, rad = 40 + r() * 170;
      const gr = g.createRadialGradient(x, y, 0, x, y, rad), d = r() < 0.55;
      gr.addColorStop(0, d ? "rgba(40,38,34,.16)" : "rgba(205,203,196,.13)"); gr.addColorStop(1, "rgba(0,0,0,0)");
      g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
    }
    speckle(g, w, w, 16000, r, 0.16);
    for (let i = 0; i < 26; i++) { // 물 자국
      const x = r() * w, y = r() * w * 0.5, l = 120 + r() * 480, ww = 5 + r() * 22;
      const gr = g.createLinearGradient(0, y, 0, y + l);
      gr.addColorStop(0, r() < 0.35 ? "rgba(225,222,210,.24)" : "rgba(28,26,22,.26)"); gr.addColorStop(1, "rgba(0,0,0,0)");
      g.fillStyle = gr; g.fillRect(x, y, ww, l);
    }
    g.strokeStyle = "rgba(28,28,26,.55)"; g.lineWidth = 4; // 거푸집 이음매
    for (const y of [0, 512]) { g.beginPath(); g.moveTo(0, y + 2); g.lineTo(w, y + 2); g.stroke(); }
    g.beginPath(); g.moveTo(2, 0); g.lineTo(2, w); g.stroke();
    g.fillStyle = "rgba(25,24,22,.6)";
    for (let y = 128; y < w; y += 256) for (let x = 128; x < w; x += 256) { g.beginPath(); g.arc(x, y, 6, 0, 7); g.fill(); }
  }, { repeat: true });
}
function texSteel() {
  return canvasTex(256, 256, (g, w) => {
    const r = rng(3);
    g.fillStyle = "#c9cdd1"; g.fillRect(0, 0, w, w);
    for (let y = 0; y < w; y++) { g.fillStyle = `rgba(${r() < 0.5 ? "255,255,255" : "90,96,104"},${r() * 0.12})`; g.fillRect(0, y, w, 1); }
  }, { repeat: true });
}
function texGlow() {
  return canvasTex(128, 128, (g, w) => {
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, "rgba(255,255,255,.95)"); gr.addColorStop(0.35, "rgba(255,255,255,.35)"); gr.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = gr; g.fillRect(0, 0, w, w);
  });
}
// 지어낸 광고 8장을 한 장에 담는다(가로 4 × 세로 2, 칸마다 세로 광고)
function texAds() {
  const ads = [
    ["#0f4c81", "#7fd1ff", "한강 달빛 마라톤", "가을밤, 함께 달려요", "🌙"],
    ["#fff4e2", "#d9480f", "왕왕 떡볶이", "매콤달콤 딱 한 그릇", "🍢"],
    ["#1b4332", "#b7e4c7", "서울숲 나비정원", "봄 나들이는 숲으로", "🦋"],
    ["#fdf0f5", "#c2255c", "꽃길 사진관", "가족사진 예약 받아요", "📷"],
    ["#22223b", "#ffd166", "별빛 과학관", "우주 특별전 열림", "🔭"],
    ["#e7f5ff", "#1864ab", "튼튼 어린이치과", "양치는 하루 세 번!", "🦷"],
    ["#2b2d42", "#ef8354", "골목 책방", "이달의 그림책 100권", "📚"],
    ["#f8f9fa", "#2b8a3e", "초록 우리 마트", "제철 과일이 왔어요", "🍓"],
  ];
  return canvasTex(2048, 1536, (g, w, h) => {
    ads.forEach(([bg, fg, t1, t2, ic], i) => {
      const cw = w / 4, ch = h / 2, x = (i % 4) * cw, y = Math.floor(i / 4) * ch;
      g.save(); g.beginPath(); g.rect(x, y, cw, ch); g.clip();
      g.fillStyle = bg; g.fillRect(x, y, cw, ch);
      const gr = g.createRadialGradient(x + cw / 2, y + ch * 0.58, 20, x + cw / 2, y + ch * 0.58, cw * 0.62);
      gr.addColorStop(0, fg + "66"); gr.addColorStop(1, fg + "00");
      g.fillStyle = gr; g.fillRect(x, y, cw, ch);
      g.strokeStyle = fg + "55"; g.lineWidth = 6;
      for (let k = 0; k < 4; k++) { g.beginPath(); g.arc(x + cw / 2, y + ch * 0.58, 90 + k * 46, 0, 7); g.stroke(); }
      g.textAlign = "center"; g.textBaseline = "middle";
      g.font = `190px ${FONT}`; g.fillStyle = "#000"; g.fillText(ic, x + cw / 2, y + ch * 0.59);
      g.fillStyle = fg; fitText(g, t1, x + cw / 2, y + 110, cw - 60, 66, 900);
      fitText(g, t2, x + cw / 2, y + 180, cw - 80, 34, 600);
      g.fillRect(x + 40, y + ch - 92, cw - 80, 3);
      fitText(g, "이로이네 동네 소식", x + cw / 2, y + ch - 52, cw - 80, 26, 600);
      g.restore();
    });
  });
}
function adPlane(w, h, i) {
  const g = new THREE.PlaneGeometry(w, h), uv = g.attributes.uv;
  const cx = i % 4, cy = 1 - (Math.floor(i / 4) % 2);
  // 칸 비율(2:3)과 판 비율이 다르면 가운데를 잘라 쓴다
  const cell = 512 / 768, a = w / h, sx = a < cell ? a / cell : 1, sy = a > cell ? cell / a : 1;
  for (let k = 0; k < 4; k++) {
    uv.setXY(k, (cx + 0.5 + (uv.getX(k) - 0.5) * sx) / 4, (cy + 0.5 + (uv.getY(k) - 0.5) * sy) / 2);
  }
  return g;
}

export function createKit(renderer) {
  ANISO = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const pm = new THREE.PMREMGenerator(renderer);
  const env = pm.fromScene(new RoomEnvironment(renderer), 0.04).texture;
  pm.dispose();
  const S = (o) => new THREE.MeshStandardMaterial(o);
  const steelT = texSteel(), concT = texConcrete(), concD = texConcrete(true), glow = texGlow(), ads = texAds();
  return {
    env, glow, ads,
    floor: S({ map: texFloor(), roughness: 0.3, metalness: 0.02, envMapIntensity: 0.38 }),
    tactile: S({ map: texTactile(), roughness: 0.6, envMapIntensity: 0.3 }),
    wall: S({ map: texWallTile(), roughness: 0.28, envMapIntensity: 0.5 }),
    ceil: S({ map: texCeiling(), roughness: 0.85, envMapIntensity: 0.25 }),
    ceilDark: S({ color: 0x3b3f45, roughness: 0.9, envMapIntensity: 0.15 }),
    concrete: S({ map: concT, roughness: 0.95, envMapIntensity: 0.12 }),
    concreteDark: S({ map: concD, roughness: 0.96, envMapIntensity: 0.08 }),
    steel: S({ map: steelT, roughness: 0.34, metalness: 0.75, envMapIntensity: 0.9 }),
    steelDark: S({ color: 0x4a4f57, roughness: 0.45, metalness: 0.6, envMapIntensity: 0.6 }),
    rail: S({ color: 0xaeb4ba, roughness: 0.22, metalness: 0.9, envMapIntensity: 0.9 }),
    white: S({ color: 0xf4f6f6, roughness: 0.38, envMapIntensity: 0.5, emissive: 0xffffff, emissiveIntensity: 0.1 }),
    black: S({ color: 0x14161a, roughness: 0.5, envMapIntensity: 0.4 }),
    rubber: S({ color: 0x1b1c1f, roughness: 0.75, envMapIntensity: 0.2 }),
    stone: S({ color: 0xd8d5cd, roughness: 0.3, envMapIntensity: 0.5 }),
    red: S({ color: 0xc92a2a, roughness: 0.4, envMapIntensity: 0.4 }),
    glass: S({ color: 0x9fb8bd, transparent: true, opacity: 0.17, roughness: 0.04, metalness: 0.1, envMapIntensity: 1.5, depthWrite: false, side: THREE.DoubleSide }),
    lamp: new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }),
    adLit: new THREE.MeshBasicMaterial({ map: ads, color: 0xe9e9e9 }),
    glowFloor: new THREE.MeshBasicMaterial({ map: glow, color: 0xf4f8ff, transparent: true, opacity: 0.2, blending: THREE.AdditiveBlending, depthWrite: false }),
    line: S({ color: 0x00a84d, roughness: 0.35, envMapIntensity: 0.4 }), // 노선색(역마다 바꾼다)
    theme: S({ color: 0x9db4c0, roughness: 0.3, envMapIntensity: 0.5 }), // 역마다 다른 벽 색
  };
}

const THEMES = [0x8fa9b8, 0xb9a48c, 0x9fb59a, 0xb39aa8, 0xa7a9b5, 0xc2b27f, 0x86aeb0, 0xb58f7f];

// ── 승강장 ──
export function buildStation(kit) {
  const { PY, HW, PSD_X, TX, HALF, CEIL, STAIR_Z0, STAIR_Z1, STAIR_RISE, STAIR_HW, PILLAR_X, PILLAR_Z } = DIM;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0a0c10);
  scene.fog = new THREE.Fog(0x0a0c10, 60, 150);
  scene.environment = kit.env;

  scene.add(new THREE.HemisphereLight(0xf2f6ff, 0xa39e95, 0.82));
  const sun = new THREE.DirectionalLight(0xffffff, 1.05); // 천장 조명 그림자(이로이를 따라다닌다)
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -9, right: 9, top: 13, bottom: -13, near: 1, far: 30 });
  sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; sun.shadow.radius = 5;
  scene.add(sun, sun.target);
  const hall = new THREE.PointLight(0xfff2dc, 26, 22, 1.6); // 계단 위 대합실 불빛
  hall.position.set(0, PY + STAIR_RISE + 2.4, STAIR_Z1 - 3.5);
  scene.add(hall);

  const b = new Batch(), TL = 132; // 선로·터널 절반 길이
  const floorMeshes = new Batch(); // 그림자를 받는 바닥

  // 승강장 바닥(계단 자리도 바닥이 있다)
  floorMeshes.add(box(HW * 2 - 1.5, 0.3, HALF * 2, 2.4), kit.floor, 0, PY - 0.15, 0);
  for (const s of [-1, 1]) {
    floorMeshes.add(box(0.36, 0.312, HALF * 2, 0.36), kit.tactile, s * (HW - 0.93), PY - 0.15, 0);
    floorMeshes.add(box(0.75, 0.3, HALF * 2, 2.4), kit.floor, s * (HW - 0.375), PY - 0.15, 0);
    b.add(box(0.1, 0.32, HALF * 2), kit.steel, s * (HW + 0.02), PY - 0.135, 0); // 가장자리 쇠테
    b.add(box(0.25, PY - 0.3, HALF * 2, 4), kit.concreteDark, s * (HW - 0.2), (PY - 0.3) / 2, 0);
  }
  floorMeshes.build(scene, { receive: true });

  // 선로 바닥·레일·침목·도상
  for (const s of [-1, 1]) {
    const x = s * TX;
    b.add(box(4.4, 0.2, TL * 2, 4), kit.concreteDark, x, -0.1, 0);
    for (const o of [-0.75, 0.75]) b.add(box(0.075, 0.17, TL * 2), kit.rail, x + o, 0.14, 0);
    for (let z = -TL; z < TL; z += 0.75) if (Math.abs(z) < 75) b.add(box(2.3, 0.09, 0.24), kit.concrete, x, 0.03, z);
    b.add(box(0.12, 0.1, TL * 2), kit.rail, x, 5.32, 0); // 천장 전차선(강체)
    for (let z = -TL + 3; z < TL; z += 6) b.add(cyl(0.05, 0.32, 6), kit.white, x, 5.52, z);
    // 선로 건너편 벽
    b.add(box(0.4, 6, TL * 2, 4), kit.concrete, s * 9.3, 2.9, 0);
    b.add(box(0.06, 2.5, HALF * 2, 1.2), kit.wall, s * 9.07, PY + 1.15, 0);
    b.add(box(0.08, 0.34, HALF * 2), kit.line, s * 9.05, PY + 2.55, 0);
    b.add(box(0.05, 0.3, HALF * 2), kit.theme, s * 9.05, PY - 0.2, 0);
    for (let k = 0; k < 4; k++) b.add(cyl(0.035, TL * 2, 6), kit.rubber, s * 9.0, PY + 3.0 + k * 0.13, 0, Math.PI / 2, 0, 0);
    for (let z = -36; z <= 36; z += 12) { // 벽 광고
      b.add(box(0.1, 1.72, 2.5), kit.steelDark, s * 9.02, PY + 1.25, z + 6);
      b.add(adPlane(2.34, 1.56, Math.abs(Math.round(z / 12 + (s > 0 ? 3 : 0))) % 8), kit.adLit, s * 8.96, PY + 1.25, z + 6, 0, -s * Math.PI / 2, 0);
    }
    // 선로 위 천장과 그 등
    b.add(box(4.2, 0.4, TL * 2, 4), kit.ceilDark, s * 7.4, 5.95, 0);
    for (let z = -HALF + 3; z < HALF; z += 7) b.add(box(0.12, 0.06, 1.5), kit.lamp, s * 8.7, 5.7, z);
    // 터널로 이어지는 양 끝 (승강장 쪽 벽)
    for (const e of [-1, 1]) {
      b.add(box(0.4, 6, TL - HALF, 4), kit.concrete, s * (HW - 0.35), 2.9, e * (HALF + (TL - HALF) / 2));
      for (let z = HALF + 8; z < TL; z += 14) b.add(box(0.1, 0.1, 0.9), kit.lamp, s * 9.05, 3.6, e * z);
    }
  }

  // 천장: 계단 구멍을 남기고 네 조각
  const cy = PY + CEIL, hz0 = STAIR_Z0 + 0.1, hz1 = STAIR_Z1 - 9.2, hx = STAIR_HW + 0.12;
  const cw = HW * 2 + 0.2;
  b.add(box(cw, 0.3, HALF - hz0, 1.2), kit.ceil, 0, cy + 0.15, (HALF + hz0) / 2);
  b.add(box(cw, 0.3, HALF + hz1, 1.2), kit.ceil, 0, cy + 0.15, (-HALF + hz1) / 2);
  for (const s of [-1, 1]) b.add(box(cw / 2 - hx, 0.3, hz0 - hz1, 1.2), kit.ceil, s * (hx + (cw / 2 - hx) / 2), cy + 0.15, (hz0 + hz1) / 2);
  // 길게 이어진 형광등 줄 + 바닥에 비친 빛
  for (const [x, stop] of [[-3.95, false], [3.95, false], [-1.25, true], [1.25, true]]) {
    for (let z = -HALF + 1.2; z < HALF; z += 2.5) {
      if (stop && z < hz0 + 1.2 && z > hz1 - 1.2) continue;
      b.add(box(0.34, 0.09, 2.42), kit.white, x, cy - 0.04, z);
      for (const o of [-0.075, 0.075]) b.add(box(0.045, 0.045, 2.3), kit.lamp, x + o, cy - 0.105, z);
    }
    for (let z = -HALF + 3; z < HALF; z += 5) {
      if (stop && z < hz0 + 2 && z > hz1 - 2) continue;
      b.add(plane(1.5, 6.5), kit.glowFloor, x, PY + 0.012, z, -Math.PI / 2, 0, 0);
    }
  }
  // 천장 배관·스프링클러·환기구·CCTV
  for (let z = -HALF + 5; z < HALF; z += 6.5) {
    if (z < hz0 + 1 && z > hz1 - 1) continue;
    b.add(cyl(0.035, 0.14, 6), kit.steel, 0.35, cy - 0.07, z);
    b.add(box(0.7, 0.03, 0.7), kit.steelDark, -0.4, cy - 0.01, z + 2.5);
  }

  // 기둥: 돌판 + 노선색 띠 + 아래 쇠판
  for (const z of PILLAR_Z) for (const s of [-1, 1]) {
    b.add(box(0.58, CEIL, 0.58, 1), kit.stone, s * PILLAR_X, PY + CEIL / 2, z);
    b.add(box(0.61, 0.16, 0.61), kit.steel, s * PILLAR_X, PY + 0.08, z);
    b.add(box(0.605, 0.12, 0.605), kit.line, s * PILLAR_X, PY + 2.92, z);
    if (s > 0) { // 소화기함
      b.add(box(0.36, 0.62, 0.14), kit.red, s * PILLAR_X, PY + 0.75, z + 0.36);
      b.add(box(0.24, 0.3, 0.02), kit.white, s * PILLAR_X, PY + 0.82, z + 0.44);
    }
  }

  // ── 정면 계단 + 에스컬레이터 ──
  const run = STAIR_Z0 - STAIR_Z1, N = 28, sh = STAIR_RISE / N, sd = run / N;
  const sx0 = -STAIR_HW, sx1 = 0.42; // 계단 폭
  for (let i = 0; i < N; i++) {
    const z = STAIR_Z0 - (i + 0.5) * sd, y = PY + (i + 1) * sh;
    b.add(box(sx1 - sx0, sh, sd + 0.03, 1.2), kit.stone, (sx0 + sx1) / 2, y - sh / 2, z);
    b.add(box(sx1 - sx0, 0.012, 0.055), kit.rubber, (sx0 + sx1) / 2, y + 0.004, z + sd / 2 - 0.04);
    b.add(box(sx1 - sx0, 0.02, 0.012), kit.rubber, (sx0 + sx1) / 2, y - 0.012, z + sd / 2 + 0.016);
  }
  const ang = Math.atan2(STAIR_RISE, run), slope = Math.hypot(run, STAIR_RISE);
  const midY = PY + STAIR_RISE / 2, midZ = (STAIR_Z0 + STAIR_Z1) / 2;
  // 계단 밑 막음 · 양옆 벽(구멍 위로 대합실까지)
  b.add(box(STAIR_HW * 2, 0.25, slope, 1.2), kit.concrete, 0, midY - 0.42, midZ, ang, 0, 0);
  const wallTop = PY + STAIR_RISE + 3.2, wallLen = STAIR_Z0 - hz1;
  for (const s of [-1, 1]) {
    b.add(box(0.22, wallTop - PY, wallLen, 1.2), kit.wall, s * (STAIR_HW + 0.12), (wallTop + PY) / 2, STAIR_Z0 - wallLen / 2);
    b.add(box(0.24, 0.3, wallLen), kit.line, s * (STAIR_HW + 0.12), PY + 2.75, STAIR_Z0 - wallLen / 2);
    b.add(box(0.3, CEIL, 0.16), kit.steel, s * (STAIR_HW + 0.12), PY + CEIL / 2, STAIR_Z0 + 0.06); // 모서리 쇠기둥
    // 손잡이
    b.add(cyl(0.028, slope, 8), kit.steel, s < 0 ? sx0 + 0.09 : sx1 - 0.06, midY + 0.92, midZ, Math.PI / 2 + ang, 0, 0);
    b.add(cyl(0.028, slope, 8), kit.steel, s < 0 ? sx0 + 0.09 : sx1 - 0.06, midY + 0.68, midZ, Math.PI / 2 + ang, 0, 0);
    // 바깥 벽면 광고
    for (let k = 0; k < 3; k++) {
      const z = STAIR_Z0 - 3 - k * 5.4;
      b.add(box(0.1, 1.95, 1.4), kit.steelDark, s * (STAIR_HW + 0.26), PY + 1.4, z);
      b.add(adPlane(1.24, 1.8, (k + (s > 0 ? 4 : 0)) % 8), kit.adLit, s * (STAIR_HW + 0.32), PY + 1.4, z, 0, (s * Math.PI) / 2, 0);
    }
  }
  b.add(box(STAIR_HW * 2 + 0.4, wallTop - PY, 0.22, 1.2), kit.wall, 0, (wallTop + PY) / 2, hz1); // 대합실 뒷벽
  b.add(box(STAIR_HW * 2, 0.3, STAIR_Z1 - hz1, 2.4), kit.floor, 0, PY + STAIR_RISE - 0.15, (STAIR_Z1 + hz1) / 2);
  b.add(box(STAIR_HW * 2 + 0.4, 0.25, wallLen, 1.2), kit.ceil, 0, wallTop, STAIR_Z0 - wallLen / 2);
  for (const x of [-0.9, 0.9]) b.add(box(0.16, 0.06, wallLen - 1), kit.lamp, x, wallTop - 0.16, STAIR_Z0 - wallLen / 2);
  // 에스컬레이터 옆판·손잡이
  const ex = 1.28;
  for (const s of [-1, 1]) {
    b.add(box(0.07, 0.95, slope + 0.6), kit.glass, ex + s * 0.62, midY + 0.55, midZ, ang, 0, 0);
    b.add(box(0.11, 0.07, slope + 0.9), kit.rubber, ex + s * 0.62, midY + 1.05, midZ, ang, 0, 0);
    b.add(box(0.2, 0.34, slope + 0.5), kit.steel, ex + s * 0.68, midY + 0.06, midZ, ang, 0, 0);
  }
  b.add(box(1.5, 0.03, 1.1), kit.steel, ex, PY + 0.02, STAIR_Z0 + 0.35);
  b.add(box(1.02, 0.02, 0.09), kit.tactile, ex, PY + 0.045, STAIR_Z0 - 0.1);
  const escN = 34, escSteps = new THREE.InstancedMesh(new THREE.BoxGeometry(1.06, 0.2, 0.34), kit.steelDark, escN);
  const escLips = new THREE.InstancedMesh(new THREE.BoxGeometry(1.02, 0.012, 0.03), kit.tactile, escN);
  escSteps.frustumCulled = escLips.frustumCulled = false;
  scene.add(escSteps, escLips);

  // 벤치
  const bench = (x, z) => {
    b.add(box(0.5, 0.07, 2.2), kit.steel, x, PY + 0.44, z);
    for (const o of [-0.8, 0, 0.8]) { b.add(box(0.42, 0.42, 0.06), kit.steelDark, x, PY + 0.21, z + o); b.add(box(0.05, 0.2, 0.05), kit.steelDark, x, PY + 0.56, z + o - 0.27); }
  };
  for (const [x, z] of [[-PILLAR_X, 10.8], [PILLAR_X, 10.8], [-PILLAR_X, -3.9], [PILLAR_X, -3.9], [PILLAR_X, -31.6], [-PILLAR_X, -31.6]]) bench(x, z);
  // 자판기 2대·휴지통(계단 뒤쪽)
  for (const [x, c] of [[-1.1, kit.red], [0.1, kit.line]]) {
    b.add(box(1, 1.9, 0.8), c, x, PY + 0.95, hz1 - 0.6);
    b.add(adPlane(0.7, 1.1, x < 0 ? 1 : 7), kit.adLit, x - 0.08, PY + 1.25, hz1 - 1.01, 0, Math.PI, 0);
  }
  for (const s of [-1, 1]) for (const o of [0, 0.5]) b.add(cyl(0.2, 0.75, 14), o ? kit.steel : kit.steelDark, s * PILLAR_X, PY + 0.38, 16.9 + o);
  // 유리 엘리베이터(뒤쪽)
  const ez = 21.5;
  b.add(box(2.3, CEIL, 0.1), kit.steel, 0, PY + CEIL / 2, ez + 1.15);
  for (const s of [-1, 1]) {
    b.add(box(0.05, CEIL, 2.2), kit.glass, s * 1.1, PY + CEIL / 2, ez);
    b.add(box(0.14, CEIL, 0.14), kit.steel, s * 1.1, PY + CEIL / 2, ez - 1.1);
    b.add(box(0.98, 2.15, 0.05), kit.steel, s * 0.5, PY + 1.08, ez - 1.1);
  }
  b.add(box(2.3, 0.5, 0.14), kit.line, 0, PY + 2.45, ez - 1.12);
  // 승강장 양 끝 벽
  for (const e of [-1, 1]) {
    b.add(box(HW * 2, CEIL, 0.3, 1.2), kit.wall, 0, PY + CEIL / 2, e * (HALF + 0.1));
    b.add(box(1.1, 2.1, 0.08), kit.steelDark, 0, PY + 1.05, e * (HALF - 0.08));
    b.add(box(HW * 2, 0.3, 0.32), kit.line, 0, PY + 2.75, e * (HALF + 0.09));
  }
  b.build(scene);

  // ── 글자판(역마다 다시 그린다) ──
  const basic = (o = {}) => new THREE.MeshBasicMaterial({ color: 0xffffff, ...o });
  const setMap = (mat, tex) => { mat.map?.dispose(); mat.map = tex; mat.needsUpdate = true; };
  const leafMat = [-1, 1].map((m) => basic({ map: canvasTex(384, 704, (g, w, h) => SG.paintLeaf(g, w, h, { m, frame: "rgba(0,0,0,0)", glass: "rgba(40,56,62,.16)" })), transparent: true, depthWrite: false })); // 문짝 유리에 붙은 주의 딱지
  const pushMat = basic({ map: canvasTex(768, 72, SG.paintPush) }), mapMat = basic(), pillMat = basic({ transparent: true }), bandMat = { nL: basic(), nR: basic(), pL: basic(), pR: basic() };
  const signRoot = new THREE.Group(); scene.add(signRoot);
  const addSign = (mat, w, h, x, y, z, ry = 0, back = true, d = 0.12) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
    m.position.set(x, y, z); m.rotation.y = ry; m.translateZ(d / 2 + 0.006); signRoot.add(m);
    if (back) {
      const f = new THREE.Mesh(new THREE.BoxGeometry(w + 0.06, h + 0.06, d), kit.black);
      f.position.set(x, y, z); f.rotation.y = ry; signRoot.add(f);
    }
    return m;
  };
  const rods = new Batch();
  const hang = (x, y, z, w) => { for (const o of [-w / 2 + 0.2, w / 2 - 0.2]) rods.add(cyl(0.018, cy - y, 6), kit.steel, x + o, (cy + y) / 2, z); };
  // 정면 "나가는 곳"
  const exitMat = basic(), exitBackMat = basic();
  addSign(exitMat, 5.6, 0.9, 0, PY + 3.2, STAIR_Z0 + 0.35, 0);
  hang(0, PY + 3.65, STAIR_Z0 + 0.35, 5.6);
  const exit2 = basic();
  addSign(exit2, 2.9, 0.46, 0, PY + 3.36, 6.6, 0); hang(0, PY + 3.6, 6.6, 2.9);
  addSign(exitBackMat, 2.9, 0.46, 0, PY + 3.36, -33, Math.PI); hang(0, PY + 3.6, -33, 2.9);
  // 대합실 뒷벽 안내판(계단 아래에서 올려다보인다)
  const hallMat = basic();
  addSign(hallMat, 3.6, 1.8, 0, PY + STAIR_RISE + 1.55, hz1 + 0.16, 0);
  // 행선지 전광판
  const ledMat = { prev: basic(), next: basic() };
  for (const [side, s] of [["prev", -1], ["next", 1]]) for (const z of [-5.2, 9.6, -29]) {
    addSign(ledMat[side], 2.05, 0.62, s * 3.72, PY + 3.2, z, z < -20 ? Math.PI : 0); hang(s * 3.72, PY + 3.5, z, 2.05);
  }
  // 기둥 역명(세로) + 선로 건너편 벽 큰 역명
  const pillarMat = basic(), pillarGeo = new Batch();
  for (const z of PILLAR_Z) for (const s of [-1, 1]) {
    for (const [ry, dx, dz] of [[0, 0, 0.295], [Math.PI, 0, -0.295], [(s * Math.PI) / 2, s * 0.295, 0]]) pillarGeo.add(plane(0.42, 1.25), pillarMat, s * PILLAR_X + dx, PY + 2.05, z + dz + (s > 0 && ry === 0 ? 0.003 : 0), 0, ry, 0);
  }
  pillarGeo.build(signRoot);
  const wallGeo = new Batch();
  for (const s of [-1, 1]) for (let z = -36; z <= 36; z += 12) {
    const ry = -s * Math.PI / 2; wallGeo.add(box(0.05, 0.36, 7.4), kit.steelDark, s * 9.0, PY + 2.28, z);
    for (const k of [-1, 1]) wallGeo.add(plane(2.6, 0.34), bandMat[s > 0 ? (k < 0 ? "nL" : "pR") : k > 0 ? "pL" : "nR"], s * 8.965, PY + 2.28, z + k * 2.4, 0, ry, 0);
    wallGeo.add(box(0.04, 0.3, 1.9), kit.white, s * 8.97, PY + 2.28, z); wallGeo.add(plane(2.3, 0.72), pillMat, s * 8.94, PY + 2.28, z, 0, ry, 0);
  }
  wallGeo.build(signRoot);
  rods.build(scene);
  // 시계
  const clockMat = basic();
  addSign(clockMat, 0.95, 0.34, 0, PY + 3.4, -1.6, 0); hang(0, PY + 3.55, -1.6, 0.95);

  // ── 스크린도어: 열차 문 자리에 맞춰 짓는다 ──
  const psd = { prev: null, next: null };
  const headMat = { prev: basic({ transparent: true }), next: basic({ transparent: true }) };
  const numMat = basic({ transparent: true }), markMat = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false });
  const lampRed = new THREE.MeshBasicMaterial({ color: 0x5a1712, toneMapped: false });
  const lampMat = { prev: lampRed, next: lampRed.clone() };
  function buildPsd(side, doors) {
    const s = side === "prev" ? -1 : 1, X = s * PSD_X, face = -s * Math.PI / 2, inX = X - s * 0.075;
    if (psd[side]) { scene.remove(psd[side].root); psd[side].root.traverse((o) => o.geometry?.dispose()); }
    const root = new THREE.Group(), fix = new Batch(), A = new Batch(), B = new Batch();
    const OP = 1.0, LH = 2.12;
    const zs = [...doors].sort((p, q) => p.z - q.z);
    // 위쪽 머리띠(흰 판 + 노선색 줄) + 천장까지 비스듬한 판
    fix.add(box(0.34, 0.92, HALF * 2), kit.white, X, PY + LH + 0.56, 0);
    fix.add(box(0.36, 0.09, HALF * 2), kit.line, X, PY + LH + 0.2, 0);
    fix.add(box(0.37, 0.045, HALF * 2), kit.steelDark, X, PY + LH + 0.09, 0);
    fix.add(box(0.12, CEIL - LH - 0.95, HALF * 2), kit.white, X + s * 0.05, PY + (CEIL + LH + 1) / 2, 0, 0, 0, s * 0.18);
    const nums = [], marks = [];
    // 문
    zs.forEach((d, i) => {
      for (const e of [-1, 1]) {
        fix.add(box(0.16, LH, 0.13, 1), kit.steel, X, PY + LH / 2, d.z + e * (OP + 0.075));
        const T = e < 0 ? A : B, c = d.z + (e * OP) / 2;
        T.add(box(0.05, 0.09, OP - 0.01, 1), kit.steel, X, PY + LH - 0.05, c);
        T.add(box(0.05, 0.2, OP - 0.01, 1), kit.steel, X, PY + 0.1, c);
        for (const o of [-1, 1]) T.add(box(0.05, LH, 0.055, 1), kit.steel, X, PY + LH / 2, c + o * (OP / 2 - 0.03));
        T.add(box(0.02, LH - 0.28, OP - 0.1), kit.glass, X, PY + LH / 2 + 0.05, c);
        T.add(plane(OP - 0.1, LH - 0.28), leafMat[e * s > 0 ? 1 : 0], X - s * 0.014, PY + LH / 2 + 0.05, c, 0, face, 0);
        T.add(box(0.055, 0.035, OP - 0.1), kit.line, X, PY + 1.12, c);
      }
      fix.add(box(0.14, 0.02, OP * 2 + 0.3, 1), kit.steel, X, PY + 0.008, d.z);
      fix.add(box(0.07, 0.05, 0.34), lampMat[side], inX - s * 0.13, PY + LH + 0.13, d.z);
      nums.push([d.z + (OP + 0.075), d.label]);
      marks.push(d.z);
    });
    // 문 사이 고정벽: 유리 또는 불 켜진 광고
    let prev = -HALF;
    const spans = [];
    zs.forEach((d) => { spans.push([prev, d.z - OP - 0.14]); prev = d.z + OP + 0.14; });
    spans.push([prev, HALF]);
    spans.forEach(([a, c], i) => {
      let len = c - a;
      if (len < 0.15) return;
      const n = Math.max(1, Math.round(len / 1.5));
      for (let k = 0; k < n; k++) {
        const w = len / n, z = a + (k + 0.5) * w;
        const ad = i > 0 && i < spans.length - 1 && w > 1 && (i * 2 + k) % 3 === 0;
        fix.add(box(0.09, 0.07, w), kit.steel, X, PY + LH - 0.035, z);
        fix.add(box(0.09, 0.24, w, 1), kit.steel, X, PY + 0.12, z);
        for (const o of [-1, 1]) fix.add(box(0.09, LH, 0.05), kit.steel, X, PY + LH / 2, z + o * (w / 2 - 0.02));
        if (ad) {
          fix.add(box(0.12, LH - 0.3, w - 0.08), kit.black, X, PY + LH / 2 + 0.08, z);
          fix.add(adPlane(w - 0.16, LH - 0.38, (i * 3 + k + (s > 0 ? 2 : 0)) % 8), kit.adLit, inX, PY + LH / 2 + 0.08, z, 0, face, 0);
        } else {
          fix.add(box(0.02, LH - 0.3, w - 0.08), kit.glass, X, PY + LH / 2 + 0.08, z);
          if (len > 2.6 && k === 0 && i % 4 === 1) { fix.add(box(0.03, 1.02, 1.02), kit.white, inX, PY + 1.36, z); fix.add(plane(0.98, 0.98), mapMat, inX - s * 0.018, PY + 1.36, z, 0, face, 0); }
          else { fix.add(box(0.05, 0.1, w - 0.12), kit.steel, inX + s * 0.02, PY + 1.0, z); fix.add(plane(w - 0.14, 0.095), pushMat, inX - s * 0.008, PY + 1.0, z, 0, face, 0); } // 비상문 밀대
        }
      }
    });
    // 스크린도어 위 역명 띠: 문 두 칸마다 한 번
    const every = zs.length > 9 ? 2 : 1;
    zs.forEach((d, i) => { if (i % every === 0) fix.add(plane(6.4, 0.74), headMat[side], X - s * 0.176, PY + LH + 0.62, d.z + (zs[i + 1] && every === 2 ? (zs[i + 1].z - d.z) / 2 : 0), 0, face, 0); });
    // 기울어진 광고 화면
    for (let z = -33; z < 40; z += 22) {
      const zz = z + (s > 0 ? 6 : 0);
      if (Math.abs(zz) > 38) continue;
      fix.add(box(0.08, 0.66, 4.3), kit.steelDark, X - s * 0.42, PY + LH + 1.2, zz, 0, 0, s * 0.42);
      for (let k = 0; k < 4; k++) {
        const p = adPlane(1.0, 0.56, (k + Math.abs(Math.round(z / 11))) % 8);
        p.applyMatrix4(new THREE.Matrix4().makeRotationY(face));
        fix.add(p, kit.adLit, X - s * (0.42 + 0.046 * Math.cos(0.42)), PY + LH + 1.2 - 0.046 * Math.sin(0.42), zz + (k - 1.5) * 1.05, 0, 0, s * 0.42);
      }
    }
    // 문 번호(4-2)와 바닥 줄서기 표시
    nums.forEach(([z, label], i) => {
      const g = new THREE.PlaneGeometry(0.13, 0.13), uv = g.attributes.uv, col = label.i % 4, row = Math.floor(label.i / 4);
      for (let k = 0; k < 4; k++) uv.setXY(k, (col + uv.getX(k)) / 4, 1 - (row + 1 - uv.getY(k)) / 4);
      fix.add(g, numMat, X - s * 0.082, PY + 1.62, z, 0, face, 0);
    });
    marks.forEach((z) => fix.add(plane(2.4, 1.5), markMat, X - s * 1.62, PY + 0.014, z, -Math.PI / 2, 0, s > 0 ? -Math.PI / 2 : Math.PI / 2));
    const ga = new THREE.Group(), gb = new THREE.Group();
    fix.build(root); A.build(ga); B.build(gb);
    root.add(ga, gb); scene.add(root);
    psd[side] = { root, ga, gb, doors: zs };
  }
  numMat.map = canvasTex(256, 256, (g) => {
    for (let i = 0; i < 16; i++) {
      const x = (i % 4) * 64, y = Math.floor(i / 4) * 64;
      g.fillStyle = "#fff"; roundRect(g, x + 2, y + 2, 60, 60, 8); g.fill();
      g.fillStyle = "#212529"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = `800 30px ${FONT}`;
      g.fillText(`${Math.floor(i / 4) + 1}-${(i % 4) + 1}`, x + 32, y + 34);
    }
  });

  // ── 역 글자 다시 그리기 ──
  function headTexture({ color, cur, prev, next }) {
    // 실제 역처럼: 지나온 역은 옅은 회색, 지금 역은 크게, 다음 역은 진하게 + 화살표
    // 이 승강장은 두 방향 모두 열차가 보는 사람의 왼쪽으로 떠난다 → 다음 역이 왼쪽
    const S = (o) => o && { name: o.name, no: o.num, en: SG.EN_NAMES[o.name] || "" };
    return canvasTex(2048, 236, (g, w, h) => { g.clearRect(0, 0, w, h); SG.paintStrip(g, w, h, { color, cur: S(cur), prev: S(prev), next: S(next), flip: true }); });
  }
  const arrowUp = (g, x, y, r) => {
    g.fillStyle = "#1a1d21"; g.beginPath(); g.moveTo(x, y - r); g.lineTo(x + r * 0.95, y + r * 0.1); g.lineTo(x + r * 0.36, y + r * 0.1); g.lineTo(x + r * 0.36, y + r); g.lineTo(x - r * 0.36, y + r); g.lineTo(x - r * 0.36, y + r * 0.1); g.lineTo(x - r * 0.95, y + r * 0.1); g.closePath(); g.fill();
  };
  function exitTexture(transfers, big) {
    return canvasTex(1024, big ? 164 : 162, (g, w, h) => {
      const t = transfers.slice(0, 4), half = t.length ? w * 0.5 : w;
      g.fillStyle = "#f7c600"; g.fillRect(0, 0, half, h);
      arrowUp(g, 78, h / 2, 46);
      g.fillStyle = "#1a1d21"; g.textAlign = "left"; g.textBaseline = "middle"; SG.ko(g, "나가는 곳", 142, h / 2 + 2, 78, { bold: 0.9, max: half - 270 }); SG.en(g, "Exit", half - 104, h / 2 - 22, 32); SG.en(g, "出口", half - 104, h / 2 + 24, 27, { weight: 500, cjk: true }); g.strokeStyle = "#17181a"; g.lineWidth = 14; g.strokeRect(0, 0, w, h);
      if (t.length) {
        g.fillStyle = "#f4f5f2"; g.fillRect(half, 0, w - half, h);
        SG.ko(g, "갈아타는 곳", half + 24, h / 2 - 18, 48, { bold: 0.8, max: 215 }); SG.en(g, "Transfer", half + 24, h / 2 + 34, 24);
        const r = t.length > 3 ? 30 : 38;
        t.forEach((x, i) => numBadge(g, half + 280 + i * (r * 2 + 8), h / 2, r, x.color, x.short));
      }
    });
  }
  function setStation(info) {
    // info: { color, theme, cur:{name,num}, prev, next, transfers:[{color,short,line}], lineName }
    kit.line.color.set(info.color);
    kit.theme.color.setHex(THEMES[hash(info.cur.name) % THEMES.length]);
    kit.wall.color.setHex(THEMES[hash(info.cur.name) % THEMES.length]).lerp(new THREE.Color(0xffffff), 0.62);
    setMap(headMat.prev, headTexture({ color: info.color, cur: info.cur, prev: info.next, next: info.prev }));
    setMap(headMat.next, headTexture({ color: info.color, cur: info.cur, prev: info.prev, next: info.next }));
    setMap(exitMat, exitTexture(info.transfers, true));
    setMap(exit2, exitTexture(info.transfers, false));
    setMap(exitBackMat, exitTexture(info.transfers, false));
    setMap(hallMat, canvasTex(1024, 512, (g, w, h) => {
      g.fillStyle = "#fbfbf8"; g.fillRect(0, 0, w, h);
      g.fillStyle = info.color; g.fillRect(0, 0, w, 40);
      numBadge(g, 150, 180, 84, info.color, info.cur.num);
      g.fillStyle = "#1a1d21"; g.textAlign = "left"; g.textBaseline = "middle"; fitText(g, `${info.cur.name}${/역$/.test(info.cur.name) ? "" : "역"}`, 265, 184, 720, 128, 900);
      for (let i = 0; i < 4; i++) { g.fillStyle = "#f7c600"; roundRect(g, 60 + i * 235, 330, 200, 120, 14); g.fill(); g.fillStyle = "#1a1d21"; g.textAlign = "center"; g.font = `900 84px ${FONT}`; g.fillText(String(i + 1), 160 + i * 235, 396); }
    }));
    setMap(pillarMat, canvasTex(256, 762, (g, w, h) => {
      g.fillStyle = "#fbfbf8"; g.fillRect(0, 0, w, h); g.fillStyle = info.color; g.fillRect(0, 0, w, 26); g.fillRect(0, h - 26, w, 26);
      numBadge(g, w / 2, 130, 72, info.color, info.cur.num);
      const ch = [...info.cur.name].slice(0, 9), st = Math.min(132, 500 / ch.length);
      g.fillStyle = "#1a1d21"; g.textAlign = "center"; g.textBaseline = "middle"; g.font = `800 ${Math.min(112, st * 0.9)}px ${FONT}`;
      ch.forEach((c, i) => g.fillText(c, w / 2, 230 + (500 - st * ch.length) / 2 + st * (i + 0.5)));
    }));
    const S = (o) => o && { name: o.name, no: o.num, en: SG.EN_NAMES[o.name] || "" };
    setMap(pillMat, canvasTex(1024, 320, (g, w, h) => SG.paintPill(g, w, h, { color: info.color, cur: S(info.cur) })));
    for (const [k, nb, left] of [["nL", info.next, true], ["pR", info.prev, false], ["pL", info.prev, true], ["nR", info.next, false]]) setMap(bandMat[k], canvasTex(1024, 134, (g, w, h) => SG.paintBand(g, w, h, { color: info.color, nb: S(nb), left })));
    const ln = /^([1-9])호선/.exec(info.lineName || "")?.[1];
    setMap(mapMat, canvasTex(1024, 1024, (g, w, h) => { if (["2", "4", "7"].includes(ln)) return SG.paintMap(g, w, h, { color: info.color, lineNo: +ln, cur: info.cur.name });
      g.fillStyle = "#f7f8f6"; g.fillRect(0, 0, w, h); g.fillStyle = info.color; g.fillRect(0, 0, w, 120); SG.ko(g, `${info.lineName || ""} 이용 안내`, w / 2, 62, 62, { align: "center", color: "#fff", bold: 0.8 });
      [["①", "내리는 사람이 먼저 내린 뒤에 타요"], ["②", "문이 닫힐 때는 뛰어들지 않아요"], ["③", "안전문에 기대지 않아요"], ["④", "어르신께 자리를 양보해요"], ["⑤", "비상문은 정말 급할 때만 밀어요"]].forEach(([a, b], i) => { SG.numDot(g, 110, 240 + i * 148, 44, i + 1, info.color); void a; SG.ko(g, b, 185, 240 + i * 148, 50, { bold: 0.5, max: w - 220 }); }); }));
    setMap(markMat, canvasTex(384, 240, (g, w, h) => {
      // 양옆은 타는 줄(노선색 화살표), 가운데는 내리는 길
      g.clearRect(0, 0, w, h); g.lineJoin = "round";
      const arrow = (x, up, c) => { g.fillStyle = c; g.beginPath(); const y0 = up ? 60 : 200, d = up ? 1 : -1; g.moveTo(x, y0 - 30 * d); g.lineTo(x + 34, y0 + 14 * d); g.lineTo(x + 13, y0 + 14 * d); g.lineTo(x + 13, y0 + 100 * d); g.lineTo(x - 13, y0 + 100 * d); g.lineTo(x - 13, y0 + 14 * d); g.lineTo(x - 34, y0 + 14 * d); g.fill(); };
      arrow(56, true, info.color); arrow(w - 56, true, info.color); arrow(w / 2, false, "rgba(247,198,0,.95)");
    }));
  }
  function setLed(side, { lineColor, title, status, hot }) {
    setMap(ledMat[side], canvasTex(1024, 310, (g, w, h) => {
      g.fillStyle = "#07090c"; g.fillRect(0, 0, w, h);
      g.fillStyle = lineColor; g.fillRect(0, 0, w, 92);
      g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle"; fitText(g, title, w / 2, 48, w - 50, 60, 800);
      g.fillStyle = hot ? "#ff922b" : "#8ce99a"; fitText(g, status, w / 2, 202, w - 60, 92, 800);
      g.fillStyle = "rgba(0,0,0,.28)"; for (let y = 96; y < h; y += 6) g.fillRect(0, y, w, 2);
    }));
  }
  let clockText = "";
  function setClock(t) {
    if (t === clockText) return;
    clockText = t;
    setMap(clockMat, canvasTex(512, 184, (g, w, h) => { g.fillStyle = "#07090c"; g.fillRect(0, 0, w, h); g.fillStyle = "#ff6b4a"; g.textAlign = "center"; g.textBaseline = "middle"; fitText(g, t, w / 2, h / 2 + 4, w - 40, 124, 800); }));
  }

  const m4 = new THREE.Matrix4();
  function update(dt, t, focus, open, busy) {
    // 에스컬레이터는 쉬지 않고 올라간다
    for (let i = 0; i < escN; i++) {
      const f = ((i + t * 1.6) % escN) / escN, z = STAIR_Z0 + 0.25 - f * (run + 0.6), k = Math.max(0, Math.min(1, (STAIR_Z0 - z) / run));
      m4.makeTranslation(ex, PY + k * STAIR_RISE - 0.08, z); escSteps.setMatrixAt(i, m4);
      m4.setPosition(ex, PY + k * STAIR_RISE + 0.024, z + 0.15); escLips.setMatrixAt(i, m4);
    }
    escSteps.instanceMatrix.needsUpdate = escLips.instanceMatrix.needsUpdate = true;
    for (const side of ["prev", "next"]) {
      const p = psd[side]; if (!p) continue;
      p.ga.position.z = -open[side] * 0.96; p.gb.position.z = open[side] * 0.96;
      const on = busy[side] && Math.sin(t * 11) > 0;
      lampMat[side].color.setHex(on ? 0xff3b22 : open[side] > 0.9 ? 0x35d06a : 0x5a1712);
    }
    sun.position.set(focus.x * 0.4 + 1.5, PY + 13, focus.z + 2.5);
    sun.target.position.set(focus.x * 0.4, PY, focus.z - 3.5);
  }
  return { scene, sun, setStation, setLed, setClock, setDoors: (side, d) => buildPsd(side, d), update, headMat };
}

// ── 터널 ──
// 곡선·오르막은 정점 셰이더에서 휘어 만든다(열차가 있는 구간은 곧게 둔다)
const bend = { uCurve: { value: 0 }, uNose: { value: 40 }, uTail: { value: -42 }, uRampZ: { value: 9999 }, uRampS: { value: 0 } };
export function rampY(z) {
  const d = z - bend.uRampZ.value, s = bend.uRampS.value;
  return d <= 0 ? 0 : d < 24 ? (s * d * d) / 48 : s * (d - 12);
}
function bendable(mat) {
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, bend);
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nuniform float uCurve,uNose,uTail,uRampZ,uRampS;")
      .replace("#include <project_vertex>", `
        vec4 bw = modelMatrix * vec4(transformed, 1.0);
        float bd = bw.z > uNose ? bw.z - uNose : (bw.z < uTail ? uTail - bw.z : 0.0);
        bw.x += uCurve * bd * bd;
        float rd = bw.z - uRampZ;
        bw.y += rd <= 0.0 ? 0.0 : (rd < 24.0 ? uRampS * rd * rd / 48.0 : uRampS * (rd - 12.0));
        vec4 mvPosition = viewMatrix * bw;
        gl_Position = projectionMatrix * mvPosition;`);
  };
  mat.customProgramCacheKey = () => "subway-bend";
  return mat;
}
export function buildTunnel(kit) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x040506);
  scene.fog = new THREE.Fog(0x040506, 26, 150);
  scene.environment = kit.env;
  scene.add(new THREE.HemisphereLight(0xb8c6d8, 0x3a3630, 0.42));
  const M = {};
  for (const k of ["concrete", "concreteDark", "rail", "steel", "steelDark", "rubber", "white", "red", "black"]) { M[k] = bendable(kit[k].clone()); M[k].envMapIntensity = (kit[k].envMapIntensity || 0.2) * 0.35; }
  M.line = bendable(kit.line.clone());
  const lampM = bendable(new THREE.MeshBasicMaterial({ color: 0xfff1cf, toneMapped: false }));
  const greenM = bendable(new THREE.MeshBasicMaterial({ color: 0x3dff8b, toneMapped: false }));
  const redM = bendable(new THREE.MeshBasicMaterial({ color: 0xff4030, toneMapped: false }));
  const poolM = bendable(new THREE.MeshBasicMaterial({ map: kit.glow, color: 0xffdf9e, transparent: true, opacity: 0.42, blending: THREE.AdditiveBlending, depthWrite: false, fog: true }));
  const exitM = bendable(new THREE.MeshBasicMaterial({ map: canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = "#0b8f4d"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; g.textAlign = "center"; g.textBaseline = "middle"; fitText(g, "비상구 →", w / 2, h / 2, 220, 62, 900);
  }) }));
  const kmM = bendable(new THREE.MeshBasicMaterial({ map: canvasTex(128, 128, (g, w, h) => { g.fillStyle = "#f1f3f5"; g.fillRect(0, 0, w, h); g.fillStyle = "#1a1d21"; g.textAlign = "center"; g.font = `900 52px ${FONT}`; g.fillText("12", w / 2, 54); g.fillText("400", w / 2, 108); }) }));

  // 단면: 두 줄 선로를 함께 덮는 말굽 모양. 우리 선로 x=0, 맞은편 x=4.2
  const CX = 2.1, RX = 5.1, SEG = 12, COUNT = 20;
  const prof = [[CX - RX, -0.25], [CX - RX, 1.2], [CX - RX, 2.3]];
  for (let i = 1; i <= 14; i++) { const a = Math.PI - (i / 15) * Math.PI; prof.push([CX + Math.cos(a) * RX, 2.3 + Math.sin(a) * 3.75]); }
  prof.push([CX + RX, 2.3], [CX + RX, 1.2], [CX + RX, -0.25]);
  const shell = (() => {
    const pos = [], nor = [], uv = [], idx = [];
    let u = 0;
    prof.forEach((p, i) => {
      if (i) u += Math.hypot(p[0] - prof[i - 1][0], p[1] - prof[i - 1][1]);
      const a = prof[Math.max(0, i - 1)], c = prof[Math.min(prof.length - 1, i + 1)], tx = c[0] - a[0], ty = c[1] - a[1], l = Math.hypot(tx, ty);
      for (const k of [0, 1, 2, 3, 4]) { pos.push(p[0], p[1], (k / 4 - 0.5) * SEG); nor.push(ty / l, -tx / l, 0); uv.push((k / 4) * (SEG / 4), u / 4); }
      if (i) for (let k = 0; k < 4; k++) { const o = (i - 1) * 5 + k, q = i * 5 + k; idx.push(o, o + 1, q, q, o + 1, q + 1); }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    return g;
  })();
  M.concrete.side = THREE.DoubleSide;
  // 길쭉한 물건은 잘게 나눠야 곡선에서 자연스럽게 휜다
  const long = (w, h) => new THREE.BoxGeometry(w, h, SEG, 1, 1, 4);
  const pipe = (r) => new THREE.CylinderGeometry(r, r, SEG, 7, 4);
  const L = CX - RX, R = CX + RX;
  function makeSeg(kind) {
    const b = new Batch();
    b.add(shell, M.concrete);
    b.add(new THREE.BoxGeometry(RX * 2, 0.2, SEG, 1, 1, 4), M.concreteDark, CX, -0.1, 0);
    for (const tx of [0, 4.2]) {
      for (const o of [-0.75, 0.75]) b.add(long(0.075, 0.17), M.rail, tx + o, 0.14, 0);
      for (let z = -SEG / 2 + 0.375; z < SEG / 2; z += 0.75) {
        b.add(new THREE.BoxGeometry(2.3, 0.11, 0.26), M.concrete, tx, 0.03, z);
        for (const o of [-0.75, 0.75]) b.add(new THREE.BoxGeometry(0.26, 0.05, 0.1), M.steelDark, tx + o, 0.1, z);
      }
      b.add(long(0.1, 0.1), M.steel, tx, 5.32, 0); // 강체 전차선
      for (const z of [-3, 3]) { b.add(new THREE.BoxGeometry(0.06, 0.45, 0.06), M.steelDark, tx, 5.62, z); b.add(cyl(0.07, 0.16, 8), M.red, tx, 5.44, z); }
    }
    b.add(long(0.5, 0.05), M.black, CX, 0.02, 0); // 가운데 배수로
    for (const [x, s] of [[L, 1], [R, -1]]) {
      // 비상 통로 + 난간, 벽 케이블
      b.add(long(0.62, 0.75), M.concreteDark, x + s * 0.31, 0.37, 0);
      b.add(new THREE.CylinderGeometry(0.02, 0.02, SEG, 6, 4), M.steel, x + s * 0.1, 1.75, 0, Math.PI / 2, 0, 0);
      [1.95, 2.1, 2.25, 2.42, 2.62].forEach((y, i) => b.add(pipe(i === 4 ? 0.055 : 0.034), i === 3 ? M.red : M.rubber, x + s * (0.12 + (i % 2) * 0.02), y, 0, Math.PI / 2, 0, 0));
      for (let z = -5; z < 6; z += 2) b.add(new THREE.BoxGeometry(0.05, 0.85, 0.05), M.steelDark, x + s * 0.06, 2.3, z);
      b.add(long(0.03, 0.09), M.line, x + s * 0.03, 1.3, 0); // 노선색 유도선
      for (const z of [-3, 3]) { // 벽등 + 벽에 번진 빛
        b.add(new THREE.BoxGeometry(0.14, 0.14, 1.15), M.white, x + s * 0.3, 3.35, z);
        b.add(new THREE.BoxGeometry(0.09, 0.09, 1.05), lampM, x + s * 0.36, 3.29, z);
        b.add(plane(4.6, 4.2), poolM, x + s * 0.2, 2.75, z, 0, (s * Math.PI) / 2, 0);
        b.add(plane(3.4, 4), poolM, x + s * 1.35, 0.13, z, -Math.PI / 2, 0, 0);
      }
    }
    if (kind === 1) { // 소화전·전화·신호등
      b.add(new THREE.BoxGeometry(0.2, 0.8, 0.6), M.red, L + 0.12, 1.25, 1.2);
      b.add(new THREE.BoxGeometry(0.24, 1.1, 0.8), M.steelDark, L + 0.13, 1.35, -1.2);
      b.add(new THREE.BoxGeometry(0.22, 0.75, 0.26), M.black, L + 0.42, 3.0, 5.4);
      for (const [i, m] of [[0.22, M.steelDark], [0, M.steelDark], [-0.22, greenM]].entries()) b.add(cyl(0.075, 0.04, 14), m[1], L + 0.42, 3.0 + m[0], 5.24, Math.PI / 2, 0, 0);
      b.add(plane(0.42, 0.42), kmM, L + 0.05, 1.75, 4, 0, Math.PI / 2, 0);
    } else if (kind === 2) { // 옆 터널로 가는 비상구
      b.add(new THREE.BoxGeometry(0.1, 2.15, 1.3), M.steel, L + 0.06, 1.85, 0);
      b.add(plane(0.9, 0.42), exitM, L + 0.14, 3.02, 0, 0, Math.PI / 2, 0);
      b.add(new THREE.BoxGeometry(0.1, 2.15, 1.3), M.steel, R - 0.06, 1.85, 0);
      b.add(plane(0.9, 0.42), exitM, R - 0.14, 3.02, 0, 0, -Math.PI / 2, 0);
      b.add(cyl(0.06, 0.1, 10), redM, L + 0.16, 3.4, 0);
    }
    const root = new THREE.Group();
    b.build(root);
    root.traverse((o) => { o.frustumCulled = false; });
    return root;
  }
  const protos = [makeSeg(0), makeSeg(1), makeSeg(2)];
  const segs = [];
  for (let i = 0; i < COUNT; i++) { const s = protos[[0, 1, 0, 2, 0][i % 5]].clone(true); scene.add(s); segs.push(s); }
  const pts = [0, 1, 2].map(() => { const p = new THREE.PointLight(0xffe2ae, 22, 15, 1.7); scene.add(p); return p; });
  const head = new THREE.SpotLight(0xfff3d6, 260, 110, 0.42, 0.65, 1.55);
  scene.add(head, head.target);
  // 오르막 끝에서 쏟아지는 바깥 빛
  const day = new THREE.Mesh(new THREE.PlaneGeometry(10.6, 7.4), new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, fog: false }));
  day.visible = false; scene.add(day);
  const dayGlow = new THREE.Mesh(new THREE.PlaneGeometry(34, 26), new THREE.MeshBasicMaterial({ map: kit.glow, color: 0xeaf5ff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false }));
  dayGlow.visible = false; scene.add(dayGlow);

  function update(scroll, nose, tail) {
    bend.uNose.value = nose + 2; bend.uTail.value = tail - 2;
    const T = SEG * COUNT, z0 = -108;
    segs.forEach((s, i) => { s.position.z = z0 + ((((i * SEG - scroll) % T) + T) % T); });
    // 진짜 조명은 셋뿐 — 앞쪽 벽등 자리를 옮겨 다닌다
    const base = -(scroll % 6);
    pts.forEach((p, i) => { const z = Math.ceil(nose / 6) * 6 + base + 3 + (i - 1) * 12 + (i === 0 ? -6 : 0); p.position.set(i % 2 ? L + 0.7 : R - 0.7, 3.2 + rampY(z), z); });
    head.position.set(0, 1.9 + rampY(nose), nose + 0.3);
    head.target.position.set(0, 0.6 + rampY(nose + 40), nose + 40);
  }
  function setPortal(z, k) { // 출구가 다가온다(k 0→1 밝기)
    day.visible = dayGlow.visible = z != null;
    if (z == null) return;
    day.position.set(CX, 3 + rampY(z), z); day.rotation.y = Math.PI;
    dayGlow.position.set(CX, 3 + rampY(z), z - 1); dayGlow.rotation.y = Math.PI;
    dayGlow.scale.setScalar(0.7 + k * 1.5);
    segs.forEach((s) => { s.visible = s.position.z < z; });
  }
  const showAll = () => segs.forEach((s) => { s.visible = true; });
  return { scene, bend, bendable, update, setPortal, showAll, setColor: (c) => M.line.color.set(c), OPP_X: 4.2 };
}
