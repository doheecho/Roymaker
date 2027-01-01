// ── 서울 성동구 느낌 "도시 자동 채움" ──
// 맵을 하나하나 설정하지 않아도 실제 동네처럼 보이게, 캐릭터 주변 구역(300m 칸)만 그때그때 만들어 붙이고
// 멀어지면 치운다(로딩 시간·메모리 그대로). 모든 배치는 위치 해시로 정해져서 다시 와도 똑같다.
//   1) 저층 주택가: 맵 에디터 "🏘️ 자동 주택가 구역"(map_data.js FILL_ZONES, style "town")으로 그린 다각형 안만
//      필로티 빌라(4·5층 GLB 12종)·다가구·단독·연립으로 촘촘히 채운다. 구역마다 shops면 큰길가 첫 줄은 간판 단
//      근생 상가 빌딩·1층 가게 주택, apts면 사이사이 5층 소규모 아파트(앞마당 주차). 위성사진 마스크의 저층 주택가는
//      이제 쓰지 않는다(숲 칸만 쓴다). 아파트 단지·산·강·학교·공원·기존 건물·도로는 자동으로 피한다.
//   2) 숲: 마스크의 "숲·녹지" 칸(응봉산·매봉산·서울숲·단지 녹지)에 활엽수·소나무.
//   3) 가로수: 보도 있는 큰길 양옆에 은행나무·플라타너스.
//   4) 전봇대 + 전깃줄: 주택가 골목·이면도로에 콘크리트 전주, 전선 늘어짐, 길 건너 집으로 들어가는 인입선.
//   5) 주차된 차: 차가 다니지 않는 좁은 골목 가장자리, 필로티 빌라 1층 주차장.
//   0) 골목길: 큰길에서 주택가 안으로 뻗는 골목과 거기서 갈라지는 옆 골목(콘크리트 포장). 집은 골목을 바라보고
//      늘어서고, 골목 한쪽엔 전봇대·전선, 넓은 골목엔 주차 차. 처음 한 번 맵 전체를 계산한다(수십 ms, 쉬어 가며).
//   6) 주택가 바닥: 위성사진의 옥상·마당 무늬 대신 저층 주택가 칸에 콘크리트 바닥(가장자리는 흐리게).
//   7) 골목 바닥 표시: 노란 실선·정지선·"천천히"·맨홀·빗물받이·과속방지턱·땜질 자국, 학교 앞 골목은 빨간 포장.
//   8) 거리 디테일(street_detail.js): 캐릭터 둘레 110m 집에만 실외기·가스 배관·물탱크·쓰레기봉투·화분·오토바이·셔터.
//   9) 사무 구역(FILL_ZONES style "office"): 큰길을 따라 사무 건물(office_types.js 20종, models/offices_kr.glb)을 늘어세우고
//      안쪽 빈자리도 채운다. floors: [최저, 최고](3~30층) 범위에서 큰길가는 높게, 안쪽은 낮게 고른다(예전 tall 값도 읽음).
//      주택가 구역에 offices("few"·"some"·"many")를 켜면 폭 10m 넘는 큰길가·안쪽 빈자리에 사무 빌딩을 띄엄띄엄 섞는다.
//      모델 층수와 다르면 가운데 기준층을 빼거나 끼워 넣어 층수를 맞춘다(officeVariant).
//      칸마다 사무 건물 전부를 한 메시로 합쳐 그린다(그리기 호출 1번), 바닥은 주택가처럼 콘크리트.
// 집은 bg_houses.js(placeHouses)에 넘겨 같은 재질·인스턴싱·빌라 정밀/간이 모델 전환을 그대로 쓴다.
import * as THREE from "three";
import { createStreetDetail } from "./street_detail.js?v=20261211e";
import { OFFICE_TYPES, officeFloorVariant, OFFICE_FLOORS_MIN, OFFICE_FLOORS_MAX, OFFICE_TALL_FLOORS } from "./office_types.js?v=20261212b";

const CH = 300; // raw m — 채움 칸 크기
const SUB = 60; // raw m — 집 줄 방향을 정하는 작은 칸
const PU = 15.5, PN = 14.0; // 집 배치 격자(길 방향 / 길과 수직)
const LOWRISE = 120, FOREST = 240, OFFICE = 160; // OFFICE = 사무 구역 칸(골목·주택은 안 들어가고 바닥만 깐다)
const VILLA_W = 13.0, VILLA_D = 9.5; // bg_houses.js VILLA_GLB_W/D와 같은 값
// 단순형(삼각형 250개) 차종만 — 그랜저는 1.2만 개짜리 정밀 모델로 바뀌어서 골목마다 세우면 심하게 버벅인다
const CAR_TYPES = ["ray", "avante", "sorento", "avante"];
const CAR_COLORS = [
  [0xf2f2f0, 34], [0xd9dadc, 12], [0xa9adb2, 12], [0x2b2d31, 18], [0x55585e, 7], [0x1f3550, 5], [0x8c1c22, 4], [0xcfc2a2, 4], [0x3c5a44, 2], [0x6f4a32, 2],
];

function hash3(a, b, c) {
  let h = Math.imul(a | 0, 0x27d4eb2d) ^ Math.imul(b | 0, 0x165667b1) ^ Math.imul(c | 0, 0x9e3779b1);
  h = Math.imul(h ^ (h >>> 15), 0x85ebca6b);
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
function rngFrom(a, b, c) {
  let s = (hash3(a, b, c) * 4294967296) >>> 0 || 1;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}
function pickW(r, pairs) {
  let tot = 0;
  for (const p of pairs) tot += p[1];
  let v = r * tot;
  for (const p of pairs) { v -= p[1]; if (v <= 0) return p[0]; }
  return pairs[pairs.length - 1][0];
}
function pointInPoly(x, z, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], zi = poly[i][1], xj = poly[j][0], zj = poly[j][1];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) inside = !inside;
  }
  return inside;
}
function segDist2(px, pz, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az, l2 = dx * dx + dz * dz;
  let t = l2 > 1e-9 ? ((px - ax) * dx + (pz - az) * dz) / l2 : 0;
  t = t < 0 ? 0 : t > 1 ? 1 : t;
  const cx = ax + t * dx - px, cz = az + t * dz - pz;
  return cx * cx + cz * cz;
}
function makeObb(cx, cz, hw, hd, rot) {
  const c = Math.cos(rot), s = Math.sin(rot);
  // 로컬 x축 = (c, -s), 로컬 z축 = (s, c) — three.js rotation.y와 같은 방향
  return {
    cx, cz, hw, hd, c, s, r: Math.hypot(hw, hd),
    corners: [
      [cx - hw * c - hd * s, cz + hw * s - hd * c],
      [cx + hw * c - hd * s, cz - hw * s - hd * c],
      [cx + hw * c + hd * s, cz - hw * s + hd * c],
      [cx - hw * c + hd * s, cz + hw * s + hd * c],
    ],
  };
}
function obbHit(a, b) {
  const dx = a.cx - b.cx, dz = a.cz - b.cz, rr = a.r + b.r;
  if (dx * dx + dz * dz > rr * rr) return false;
  const axes = [[a.c, -a.s], [a.s, a.c], [b.c, -b.s], [b.s, b.c]];
  for (const [ax, az] of axes) {
    let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
    for (const p of a.corners) { const v = p[0] * ax + p[1] * az; if (v < a0) a0 = v; if (v > a1) a1 = v; }
    for (const p of b.corners) { const v = p[0] * ax + p[1] * az; if (v < b0) b0 = v; if (v > b1) b1 = v; }
    if (a1 < b0 || b1 < a0) return false;
  }
  return true;
}

// 격자 공간 색인(raw m) — 칸마다 항목 목록
class Grid {
  constructor(cell) { this.cell = cell; this.map = new Map(); }
  key(i, j) { return i * 100003 + j; }
  add(item, x0, z0, x1, z1) {
    const c = this.cell;
    for (let i = Math.floor(x0 / c); i <= Math.floor(x1 / c); i++) {
      for (let j = Math.floor(z0 / c); j <= Math.floor(z1 / c); j++) {
        const k = this.key(i, j);
        let l = this.map.get(k);
        if (!l) this.map.set(k, (l = []));
        l.push(item);
      }
    }
  }
  // (x,z) 둘레 r 안의 칸들에 든 항목(중복 제거 안 함 — 호출하는 쪽이 stamp로 거른다)
  query(x, z, r, out) {
    const c = this.cell;
    out.length = 0;
    for (let i = Math.floor((x - r) / c); i <= Math.floor((x + r) / c); i++) {
      for (let j = Math.floor((z - r) / c); j <= Math.floor((z + r) / c); j++) {
        const l = this.map.get(this.key(i, j));
        if (l) for (let k = 0; k < l.length; k++) out.push(l[k]);
      }
    }
    return out;
  }
}

async function loadLanduse(url, metaUrl) {
  const [meta, img] = await Promise.all([
    fetch(metaUrl).then((r) => r.json()),
    new Promise((res, rej) => {
      const im = new Image();
      im.onload = () => res(im);
      im.onerror = rej;
      im.src = url;
    }),
  ]);
  const c = document.createElement("canvas");
  c.width = img.width;
  c.height = img.height;
  const g = c.getContext("2d", { willReadFrequently: true });
  g.drawImage(img, 0, 0);
  const rgba = g.getImageData(0, 0, img.width, img.height).data;
  const data = new Uint8Array(img.width * img.height);
  for (let i = 0; i < data.length; i++) {
    const v = rgba[i * 4];
    data[i] = v > 180 ? FOREST : v > 60 ? LOWRISE : 0;
  }
  const { cu, cv, cell } = meta;
  const W = img.width, H = img.height;
  const f = (x, z) => {
    const col = Math.floor((cu[0] * x + cu[1] * z + cu[2]) / cell);
    const row = Math.floor((cv[0] * x + cv[1] * z + cv[2]) / cell);
    if (col < 0 || row < 0 || col >= W || row >= H) return 0;
    return data[row * W + col];
  };
  // 칸 번호로 직접 읽기 / 칸 좌표(열·행, 소수 가능) → raw 좌표
  f.at = (col, row) => (col < 0 || row < 0 || col >= W || row >= H ? 0 : data[row * W + col]);
  const det = cu[0] * cv[1] - cu[1] * cv[0];
  f.toRaw = (col, row) => {
    const u = col * cell - cu[2], v = row * cell - cv[2];
    return [(u * cv[1] - cu[1] * v) / det, (cu[0] * v - cv[0] * u) / det];
  };
  f.toCell = (x, z) => [(cu[0] * x + cu[1] * z + cu[2]) / cell, (cv[0] * x + cv[1] * z + cv[2]) / cell];
  f.data = data; f.W = W; f.H = H;
  return f;
}

// ── 공용 지오메트리 ──
function mergeParts(parts) {
  // 색 없는 단순 합치기(위치·법선만) — 인덱스 없는 형태로 맞춘다
  const geos = parts.map((g) => (g.index ? g.toNonIndexed() : g));
  let n = 0;
  for (const g of geos) n += g.attributes.position.count;
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3);
  let o = 0;
  for (const g of geos) {
    pos.set(g.attributes.position.array, o * 3);
    nor.set(g.attributes.normal.array, o * 3);
    o += g.attributes.position.count;
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  out.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
  out.computeBoundingSphere();
  return out;
}
// 덩어리 수관은 면마다 꺾인 법선 대신 '공 바깥쪽' 법선을 줘서, 같은 삼각형 수로 둥글고 부드럽게 보이게 한다
function blobNormals(geo, cx, cy, cz) {
  const p = geo.attributes.position, n = geo.attributes.normal;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i) - cx, y = p.getY(i) - cy, z = p.getZ(i) - cz;
    const L = Math.hypot(x, y, z) || 1;
    n.setXYZ(i, x / L, y / L, z / L);
  }
  return geo;
}
function makeTreeGeos() {
  // 줄기(5각 원통, 높이 1·밑동 0, 위로 가늘어짐) — 인스턴스 배율로 키운다
  const trunk = new THREE.CylinderGeometry(0.13, 0.24, 1, 5, 1, true);
  trunk.translate(0, 0.5, 0);
  // 활엽수 수관: 20면체 두 덩이(지름 1 기준) — 숲(멀리서 보는 것)용
  const a = blobNormals(new THREE.IcosahedronGeometry(0.5, 0), 0, 0, 0);
  const b = new THREE.IcosahedronGeometry(0.36, 0);
  b.translate(0.22, 0.2, -0.12);
  blobNormals(b, 0.22, 0.2, -0.12);
  const broad = mergeParts([a, b]);
  // 가로수(가까이서 보는 것)용 — 한 단계 더 둥근 20면체 세 덩이
  const h1 = new THREE.IcosahedronGeometry(0.46, 1);
  h1.translate(0, -0.04, 0);
  blobNormals(h1, 0, -0.04, 0);
  const h2 = new THREE.IcosahedronGeometry(0.33, 1);
  h2.translate(0.24, 0.18, -0.1);
  blobNormals(h2, 0.24, 0.18, -0.1);
  const h3 = new THREE.IcosahedronGeometry(0.3, 1);
  h3.translate(-0.2, 0.16, 0.16);
  blobNormals(h3, -0.2, 0.16, 0.16);
  const broadHi = mergeParts([h1, h2, h3]);
  // 소나무: 원뿔 두 단
  const c1 = new THREE.ConeGeometry(0.5, 0.75, 6);
  c1.translate(0, 0.0, 0);
  const c2 = new THREE.ConeGeometry(0.36, 0.6, 6);
  c2.translate(0, 0.42, 0);
  const pine = mergeParts([c1, c2]);
  // 한국 소나무(궁궐·공원 조경): 납작한 솔잎 덩이가 층층이 어긋난다
  const kpine = mergeParts([[0, 0.34, 0, 0.3], [0.2, 0.12, 0.08, 0.32], [-0.22, -0.04, -0.1, 0.33], [0.06, -0.24, -0.2, 0.3]].map(([x, y, z, r]) => {
    const g = new THREE.IcosahedronGeometry(r, 0);
    g.scale(1, 0.5, 1);
    g.translate(x, y, z);
    return blobNormals(g, x, y - 0.1, z);
  }));
  // 관목(회양목·철쭉): 낮고 둥근 덩이 둘
  const s1 = blobNormals(new THREE.IcosahedronGeometry(0.5, 0), 0, -0.2, 0);
  const s2 = new THREE.IcosahedronGeometry(0.34, 0);
  s2.translate(0.36, -0.12, 0.2);
  const shrub = mergeParts([s1, blobNormals(s2, 0.36, -0.3, 0.2)]);
  // 조경 활엽수: 가까이서도 둥글게 보이는 수관 세 덩이(120면)
  const m1 = blobNormals(new THREE.IcosahedronGeometry(0.46, 1), 0, 0, 0);
  const mids = [[0.26, 0.2, -0.1, 0.32], [-0.2, 0.16, 0.18, 0.3]].map(([x, y, z, r]) => { const g = new THREE.IcosahedronGeometry(r, 0); g.translate(x, y, z); return blobNormals(g, x, y, z); });
  const broadMid = mergeParts([m1, ...mids]);
  return { trunk, broad, broadHi, pine, kpine, shrub, broadMid };
}
// 골목 콘크리트 포장 무늬(256², 반복) — 잔 얼룩·아스팔트 땜질·금
function makeAlleyTexture() {
  const c = document.createElement("canvas");
  c.width = c.height = 256;
  const g = c.getContext("2d");
  let seed = 9173;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  g.fillStyle = "#807f7b";
  g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 3000; i++) {
    const v = (100 + rnd() * 70) | 0;
    g.fillStyle = `rgba(${v},${v},${v - 3},0.22)`;
    g.fillRect(rnd() * 256, rnd() * 256, 1 + rnd() * 3, 1 + rnd() * 3);
  }
  for (let i = 0; i < 2; i++) {
    g.fillStyle = `rgba(70,70,72,${0.12 + rnd() * 0.12})`;
    g.fillRect(24 + rnd() * 160, 24 + rnd() * 160, 16 + rnd() * 40, 12 + rnd() * 28);
  }
  g.lineWidth = 1;
  for (let i = 0; i < 6; i++) {
    g.strokeStyle = `rgba(48,48,48,${0.18 + rnd() * 0.2})`;
    g.beginPath();
    let x = 20 + rnd() * 216, y = 20 + rnd() * 216;
    g.moveTo(x, y);
    for (let k = 0; k < 5; k++) { x += (rnd() - 0.5) * 34; y += (rnd() - 0.5) * 34; g.lineTo(x, y); }
    g.stroke();
  }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
  tex.anisotropy = 4;
  return tex;
}
// 골목 바닥 표시 그림 한 장(512²) — 칸마다 노면 표시를 메시 하나로 모아 이 그림의 조각을 붙인다
//  [0,0,64,64] 노란 실선 · [64,0,128,64] 흰 선 · [128,0,192,64] 맨홀 · [192,0,256,64] 빗물받이
//  [256,0,384,64] 과속방지턱(노랑·검정 빗금) · [384,0,512,64] 빨간 보호구역 포장
//  [0,64,256,128] 아스팔트 땜질 · [0,128,256,384] "어린이 보호구역" · [256,128,512,256] "천천히"
const MARK_RECT = {
  yellow: [8, 8, 56, 56], white: [72, 8, 120, 56], manhole: [130, 2, 190, 62], grate: [194, 6, 254, 58],
  bump: [258, 4, 382, 60], red: [392, 8, 504, 56], patch: [2, 66, 254, 126], school: [4, 132, 252, 380], slow: [260, 132, 508, 252],
};
function makeMarkAtlas() {
  const c = document.createElement("canvas");
  c.width = c.height = 512;
  const g = c.getContext("2d");
  let seed = 4421;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const speck = (x0, y0, w, h, n, a) => {
    for (let i = 0; i < n; i++) {
      g.fillStyle = `rgba(0,0,0,${a * rnd()})`;
      g.fillRect(x0 + rnd() * w, y0 + rnd() * h, 1 + rnd() * 2, 1 + rnd() * 2);
    }
  };
  // 노란 실선·흰 선(살짝 닳은)
  g.fillStyle = "#e2b326"; g.fillRect(0, 0, 64, 64); speck(0, 0, 64, 64, 120, 0.35);
  g.fillStyle = "#eeeeea"; g.fillRect(64, 0, 64, 64); speck(64, 0, 64, 64, 120, 0.3);
  // 맨홀: 무쇠 뚜껑 + 동심원·격자 무늬
  {
    const cx = 160, cy = 32;
    g.fillStyle = "#3b3a38"; g.beginPath(); g.arc(cx, cy, 30, 0, Math.PI * 2); g.fill();
    g.strokeStyle = "#5c5a55"; g.lineWidth = 3; g.beginPath(); g.arc(cx, cy, 27, 0, Math.PI * 2); g.stroke();
    g.lineWidth = 1.5;
    for (const r of [8, 15, 21]) { g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.stroke(); }
    for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2; g.beginPath(); g.moveTo(cx + Math.cos(a) * 8, cy + Math.sin(a) * 8); g.lineTo(cx + Math.cos(a) * 25, cy + Math.sin(a) * 25); g.stroke(); }
    g.fillStyle = "#6d6a63"; g.beginPath(); g.arc(cx, cy, 4, 0, Math.PI * 2); g.fill();
  }
  // 빗물받이: 철 격자
  g.fillStyle = "#2c2b29"; g.fillRect(194, 6, 60, 52);
  g.fillStyle = "#57544e";
  for (let k = 0; k < 9; k++) g.fillRect(198 + k * 6.3, 10, 2.6, 44);
  g.fillRect(194, 6, 60, 4); g.fillRect(194, 54, 60, 4);
  // 과속방지턱: 노랑·검정 빗금
  g.fillStyle = "#1e1e1e"; g.fillRect(256, 0, 128, 64);
  g.fillStyle = "#e6b417";
  for (let k = -4; k < 12; k++) { g.beginPath(); g.moveTo(256 + k * 16, 64); g.lineTo(256 + k * 16 + 8, 64); g.lineTo(256 + k * 16 + 8 + 32, 0); g.lineTo(256 + k * 16 + 32, 0); g.closePath(); g.fill(); }
  speck(256, 0, 128, 64, 160, 0.4);
  // 빨간 보호구역 포장(미끄럼 방지 알갱이)
  g.fillStyle = "#a9413a"; g.fillRect(384, 0, 128, 64);
  for (let i = 0; i < 500; i++) { const v = rnd(); g.fillStyle = v < 0.5 ? "rgba(60,15,12,0.35)" : "rgba(220,140,130,0.3)"; g.fillRect(384 + rnd() * 128, rnd() * 64, 1.5, 1.5); }
  // 아스팔트 땜질: 가장자리가 흐린 짙은 회색
  {
    for (let k = 0; k < 6; k++) { g.fillStyle = `rgba(66,66,68,${0.05 + k * 0.05})`; g.fillRect(k * 3, 64 + k * 3, 256 - k * 6, 64 - k * 6); }
    speck(0, 64, 256, 64, 300, 0.25);
  }
  // 글씨(흰색, 진행 방향으로 길쭉하게)
  g.fillStyle = "#f2f2ee"; g.textAlign = "center"; g.textBaseline = "middle";
  const tx = (text, x, y, size, sy) => { g.save(); g.translate(x, y); g.scale(1, sy); g.font = `bold ${size}px sans-serif`; g.fillText(text, 0, 0); g.restore(); };
  tx("어린이", 128, 196, 74, 1.4);
  tx("보호구역", 128, 318, 60, 1.4);
  tx("천천히", 384, 192, 72, 1.35);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}
function makePoleGeos() {
  // 콘크리트 전주(높이 11m) + 완금(가로대) + 애자, A형은 변압기 둘
  const pole = new THREE.CylinderGeometry(0.15, 0.24, 11, 6, 1, true);
  pole.translate(0, 5.5, 0);
  const arm = new THREE.BoxGeometry(2.6, 0.14, 0.14);
  arm.translate(0, 10.1, 0);
  const arm2 = new THREE.BoxGeometry(1.6, 0.12, 0.12);
  arm2.translate(0, 9.2, 0);
  const base = [pole, arm, arm2];
  const plain = mergeParts(base);
  const t1 = new THREE.CylinderGeometry(0.42, 0.42, 1.15, 7);
  t1.translate(0, 7.7, 0.55);
  const t2 = new THREE.CylinderGeometry(0.36, 0.36, 1.0, 7);
  t2.translate(0, 7.7, -0.55);
  const trans = mergeParts([pole, arm, arm2, t1, t2]);
  return { plain, trans };
}

export async function createCityFill(opts) {
  const {
    scene, bgHouses, getTerrainY, worldScale: W, landuseUrl, landuseMetaUrl,
    roads = [], places = [], parks = [], intersectionZones = [], fences = [], aptComplexes = [],
    staticHouses = [], isForbidden = null, isShapeArea = null, isWater = null, buildingFootprints = {}, typeStyles = {},
    getCarModel = null, viewRange = 58, noFillZones = [], fillZones = [], getAptKit = null,
    timeListeners = null, getHour = null, officeKit: officeKitP = null, garden = null,
  } = opts;
  let landuse;
  try {
    landuse = await loadLanduse(landuseUrl, landuseMetaUrl);
  } catch (e) {
    console.warn("[cityFill] 토지 이용 마스크를 못 불러와서 자동 채움을 끕니다", e);
    return null;
  }
  const TYPES = bgHouses.types;

  // 사무 빌딩 층수 범위: floors: [최저, 최고](없으면 예전 tall 값 → 범위, 그것도 없으면 def)
  function officeFloorRange(z, def) {
    const f = Array.isArray(z.floors) && z.floors.length >= 2 ? z.floors : OFFICE_TALL_FLOORS[z.tall] || def;
    let a = Math.round(+f[0]), b = Math.round(+f[1]);
    if (!Number.isFinite(a) || !Number.isFinite(b)) [a, b] = def;
    a = Math.min(OFFICE_FLOORS_MAX, Math.max(OFFICE_FLOORS_MIN, a));
    b = Math.min(OFFICE_FLOORS_MAX, Math.max(OFFICE_FLOORS_MIN, b));
    return a <= b ? [a, b] : [b, a];
  }
  // 주택가에 사무 빌딩 섞는 양: front = 큰길가(폭 10m 이상) 자리마다 세울 확률, inner = 안쪽 34m 칸마다 세울 확률
  const OFFICE_MIX = { few: { front: 0.2, inner: 0.03 }, some: { front: 0.45, inner: 0.08 }, many: { front: 0.75, inner: 0.16 } };
  // ── 주택가 구역(FILL_ZONES "town"): 위성사진의 저층 주택가 칸은 지우고, 그린 구역을 그 칸들에 칠한다(숲 칸은 그대로).
  //    sat: true(🛰️ 위성 초안)인 구역은 구역 안에서도 위성사진상 주택가였던 칸만 다시 칠한다 ──
  const townZones = (Array.isArray(fillZones) ? fillZones : [])
    .filter((z) => z && Array.isArray(z.pts) && z.pts.length >= 3 && (!z.style || z.style === "town"))
    .map((z, i) => ({
      id: i + 1, name: z.name || "", pts: z.pts.map((p) => [+p[0], +p[1]]), shops: z.shops !== false, apts: !!z.apts, sat: !!z.sat,
      // offices: 주택 사이에 사무 빌딩 섞기("few"·"some"·"many", true = "some"), floors: 그 사무 빌딩 층수 범위
      offices: z.offices === true ? "some" : OFFICE_MIX[z.offices] ? z.offices : null, floors: officeFloorRange(z, [5, 15]),
    }));
  const zoneGrid = new Grid(80);
  {
    const d = landuse.data, GW = landuse.W, GH = landuse.H;
    const satLow = townZones.some((zn) => zn.sat) ? new Uint8Array(d.length) : null;
    for (let i = 0; i < d.length; i++) if (d[i] === LOWRISE) { d[i] = 0; if (satLow) satLow[i] = 1; }
    let cells = 0;
    for (const zn of townZones) {
      let c0 = Infinity, c1 = -Infinity, r0 = Infinity, r1 = -Infinity, x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
      for (const [x, z] of zn.pts) {
        const [c, r] = landuse.toCell(x, z);
        c0 = Math.min(c0, c); c1 = Math.max(c1, c); r0 = Math.min(r0, r); r1 = Math.max(r1, r);
        x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z);
      }
      zn.box = [x0, z0, x1, z1];
      zoneGrid.add(zn, x0, z0, x1, z1);
      for (let r = Math.max(0, Math.floor(r0)); r <= Math.min(GH - 1, Math.ceil(r1)); r++) {
        for (let c = Math.max(0, Math.floor(c0)); c <= Math.min(GW - 1, Math.ceil(c1)); c++) {
          const [x, z] = landuse.toRaw(c + 0.5, r + 0.5);
          if (!pointInPoly(x, z, zn.pts)) continue;
          if (zn.sat && !satLow[r * GW + c]) continue;
          d[r * GW + c] = LOWRISE;
          cells++;
        }
      }
    }
    if (townZones.length) console.log(`[cityFill] 자동 주택가 구역 ${townZones.length}곳 · ${cells}칸`);
  }
  // ── 사무 구역(FILL_ZONES "office"): 칸을 OFFICE로 칠한다(주택가 구역과 겹치면 사무 구역이 이긴다) ──
  const officeZones = (Array.isArray(fillZones) ? fillZones : [])
    .filter((z) => z && z.style === "office" && Array.isArray(z.pts) && z.pts.length >= 3)
    .map((z, i) => ({ id: 5000 + i, name: z.name || "", pts: z.pts.map((p) => [+p[0], +p[1]]), floors: officeFloorRange(z, OFFICE_TALL_FLOORS.mix) }));
  for (const zn of officeZones) {
    const d = landuse.data, GW = landuse.W, GH = landuse.H;
    let c0 = Infinity, c1 = -Infinity, r0 = Infinity, r1 = -Infinity, x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const [x, z] of zn.pts) {
      const [c, r] = landuse.toCell(x, z);
      c0 = Math.min(c0, c); c1 = Math.max(c1, c); r0 = Math.min(r0, r); r1 = Math.max(r1, r);
      x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z);
    }
    zn.box = [x0, z0, x1, z1];
    for (let r = Math.max(0, Math.floor(r0)); r <= Math.min(GH - 1, Math.ceil(r1)); r++) {
      for (let c = Math.max(0, Math.floor(c0)); c <= Math.min(GW - 1, Math.ceil(c1)); c++) {
        const [x, z] = landuse.toRaw(c + 0.5, r + 0.5);
        if (pointInPoly(x, z, zn.pts)) d[r * GW + c] = OFFICE;
      }
    }
  }
  const zTmp = [];
  // 이 자리가 든 주택가 구역(없으면 null) — 다각형으로 정확히
  function townZoneAt(x, z) {
    zoneGrid.query(x, z, 0, zTmp);
    for (const zn of zTmp) if (pointInPoly(x, z, zn.pts)) return zn;
    return null;
  }
  // 집 종류 비율(빌라 "v" = 필로티 4·5층 GLB 12종 중 무작위). shops가 꺼진 구역은 상가·1층 가게 주택(2) 없이
  const MIX_FRONT_SHOPS = [[9, 26], [10, 20], [11, 10], [2, 26], [1, 8], ["v", 10]];
  const MIX_FRONT_HOMES = [[1, 14], [0, 10], [4, 12], [5, 8], ["v", 42]];
  const MIX_INNER_SHOPS = [[0, 15], [1, 9], [2, 6], [3, 10], [4, 16], [5, 8], ["v", 36]];
  const MIX_INNER_HOMES = [[0, 15], [1, 9], [3, 10], [4, 16], [5, 8], ["v", 40]];
  const MIX_ALLEY_SHOPS = [[0, 13], [1, 9], [2, 5], [3, 10], [4, 16], [5, 9], ["v", 38]];
  const MIX_ALLEY_HOMES = [[0, 13], [1, 9], [3, 10], [4, 16], [5, 9], ["v", 42]];

  // ── 정적 색인 ──
  const stampOf = new WeakMap();
  let stamp = 1;
  const roadGrid = new Grid(40);
  const roadSegs = [];
  roads.forEach((r, ri) => {
    const pts = r.pts;
    if (!pts || pts.length < 2) return;
    const clearHouse = r.w * 0.5 + Math.max(r.sw, r.w >= 20 ? 3.0 : 1.0) + 1.2 + (r.deck ? 3 : 0);
    let cum = 0;
    for (let i = 0; i < pts.length - 1; i++) {
      const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
      const len = Math.hypot(bx - ax, bz - az);
      if (len < 1e-6) continue;
      const seg = { ri, ax, az, bx, bz, len, s0: cum, ux: (bx - ax) / len, uz: (bz - az) / len, w: r.w, sw: r.sw, clear: clearHouse, deck: r.deck, kind: r.kind };
      cum += len;
      roadSegs.push(seg);
      const e = clearHouse + 2;
      roadGrid.add(seg, Math.min(ax, bx) - e, Math.min(az, bz) - e, Math.max(ax, bx) + e, Math.max(az, bz) + e);
    }
    r.len = cum;
  });
  const polyGrid = new Grid(80);
  const addPoly = (pts, pad = 0) => {
    if (!pts || pts.length < 3) return;
    const poly = pts.map((p) => [p[0], p[1]]);
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const [x, z] of poly) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
    polyGrid.add({ poly, pad }, x0 - pad, z0 - pad, x1 + pad, z1 + pad);
  };
  intersectionZones.forEach((z) => addPoly(z.pts));
  aptComplexes.forEach((c) => addPoly(c.pts || c.poly));
  for (const pk of parks) {
    if (pk?.pts?.length >= 3) addPoly(pk.pts);
    else if (pk && pk.x != null && pk.w != null) {
      const hw = pk.w * 0.5 + 5, hd = (pk.d ?? pk.w) * 0.5 + 5;
      addPoly([[pk.x - hw, pk.z - hd], [pk.x + hw, pk.z - hd], [pk.x + hw, pk.z + hd], [pk.x - hw, pk.z + hd]]);
    }
  }
  const obbGrid = new Grid(60);
  const addObb = (o) => obbGrid.add(o, o.cx - o.r, o.cz - o.r, o.cx + o.r, o.cz + o.r);
  const busStops = [];
  for (const p of places) {
    if (!p || !Number.isFinite(p.x) || !Number.isFinite(p.z)) continue;
    if (p.type === "버스정류장") { busStops.push([p.x, p.z]); continue; }
    const fo = buildingFootprints[p.id];
    const st = typeStyles[p.type];
    const sr = p.scaleRatio ?? 1;
    let w = fo ? fo[0] : (st?.w ?? 14) * sr;
    let d = fo ? fo[1] : (st?.d ?? 12) * sr;
    // 모델이 있는 아파트·학교는 실제 덩치가 기본 크기보다 큰 경우가 많아 넉넉히 비운다
    const pad = p.type === "아파트" ? (p.model ? 14 : 8) : p.type === "학교" ? 10 : 5;
    const rot = p.rotationDeg != null ? (p.rotationDeg * Math.PI) / 180 : p.diagonal ? Math.PI / 4 : 0;
    const po = makeObb(p.x, p.z, w * 0.5 + pad, d * 0.5 + pad, rot);
    po.place = true;
    addObb(po);
  }
  for (const e of staticHouses) {
    const t = TYPES[e[0] | 0] || TYPES[6];
    addObb(makeObb(e[1], e[2], (t.w * (e[4] ?? 1)) * 0.5 + 1.5, (t.d * (e[6] ?? 1)) * 0.5 + 1.5, ((e[3] || 0) * Math.PI) / 180));
  }
  const fenceGrid = new Grid(60);
  for (const f of fences) {
    if (!f?.a || !f?.b) continue;
    const s = { ax: f.a[0], az: f.a[1], bx: f.b[0], bz: f.b[1] };
    fenceGrid.add(s, Math.min(s.ax, s.bx) - 4, Math.min(s.az, s.bz) - 4, Math.max(s.ax, s.bx) + 4, Math.max(s.az, s.bz) + 4);
  }
  // 맵 에디터 "🚫 자동건물 지우기" 구역: clear "houses" = 집만 안 세움, 그 밖(기본 "all") = 집·골목·전봇대·주택가 바닥까지 비움
  const noFillGrid = new Grid(80);
  for (const z of Array.isArray(noFillZones) ? noFillZones : []) {
    if (!z || !Array.isArray(z.pts) || z.pts.length < 3) continue;
    const poly = z.pts.map((p) => [+p[0], +p[1]]);
    let x0 = Infinity, x1 = -Infinity, z0 = Infinity, z1 = -Infinity;
    for (const [x, zz] of poly) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, zz); z1 = Math.max(z1, zz); }
    noFillGrid.add({ poly, level: z.clear === "houses" ? 1 : 2 }, x0, z0, x1, z1);
  }
  const nfTmp = [];
  // 0 = 구역 밖, 1 = 집만 지우는 구역, 2 = 다 지우는 구역
  function noFillAt(x, z) {
    noFillGrid.query(x, z, 0, nfTmp);
    let lv = 0;
    for (const it of nfTmp) if (it.level > lv && pointInPoly(x, z, it.poly)) lv = it.level;
    return lv;
  }
  const tmp = [];
  const fresh = () => ++stamp;

  function blockedByPolys(x, z) {
    polyGrid.query(x, z, 0, tmp);
    for (const it of tmp) if (pointInPoly(x, z, it.poly)) return true;
    return false;
  }
  // 도로(+보도·여유) 위인지: extra만큼 더 띄운다
  function nearRoad(x, z, extra = 0, scale = "house") {
    roadGrid.query(x, z, 0, tmp);
    for (const s of tmp) {
      const c = scale === "house" ? s.clear + extra : s.w * 0.5 + s.sw + extra;
      if (segDist2(x, z, s.ax, s.az, s.bx, s.bz) < c * c) return true;
    }
    return false;
  }
  function obbBlocked(o) {
    const st = fresh();
    obbGrid.query(o.cx, o.cz, o.r, tmp);
    for (const b of tmp) {
      if (stampOf.get(b) === st) continue;
      stampOf.set(b, st);
      if (obbHit(o, b)) return true;
    }
    return false;
  }
  function nearFence(x, z, r) {
    fenceGrid.query(x, z, r, tmp);
    for (const s of tmp) if (segDist2(x, z, s.ax, s.az, s.bx, s.bz) < r * r) return true;
    return false;
  }
  // 가장 가까운 도로 선분(반경 안) — { seg, d, tx, tz(도로 쪽 방향) }
  const nearTmp = [];
  function nearestRoad(x, z, maxR) {
    roadGrid.query(x, z, maxR, nearTmp);
    let best = null, bd = maxR * maxR;
    for (const s of nearTmp) {
      if (s.kind === "walk") continue;
      const d2 = segDist2(x, z, s.ax, s.az, s.bx, s.bz);
      if (d2 < bd) { bd = d2; best = s; }
    }
    if (!best) return null;
    const dx = best.bx - best.ax, dz = best.bz - best.az, l2 = dx * dx + dz * dz;
    let t = ((x - best.ax) * dx + (z - best.az) * dz) / l2;
    t = t < 0 ? 0 : t > 1 ? 1 : t;
    const px = best.ax + t * dx, pz = best.az + t * dz;
    const d = Math.sqrt(bd);
    return { seg: best, d, tx: d > 1e-6 ? (px - x) / d : 0, tz: d > 1e-6 ? (pz - z) / d : 0 };
  }
  const isFree = (x, z) => !(isForbidden && isForbidden(x * W, z * W)) && !(isShapeArea && isShapeArea(x, z)) && !blockedByPolys(x, z);

  // ── 0) 골목길: 큰길에서 주택가 안쪽으로 수직 골목(1차)을 뻗고, 그 골목에서 다시 옆 골목(2차)을 낸다 ──
  // 처음 한 번 맵 전체를 만든다(잘게 나눠 쉬어 가며). 골목은 다른 길·골목에 닿으면 T자로 이어지고,
  // 주택가를 벗어나거나 아파트·학교·기존 건물·강에 막히면 막다른 골목이 된다. 집은 골목을 바라보고 늘어선다.
  const A_STEP = 3; // raw m — 골목을 뻗는 걸음
  const A_PAVE = 0.6; // 골목 폭 바깥으로 집 앞까지 더 까는 포장
  const A_PARALLEL = 22; // 나란한 골목끼리 이보다 가까우면(사이에 집 두 줄이 안 들어가면) 더 안 뻗는다
  const alleys = [];
  const alleyGrid = new Grid(30);
  const aTmp = [];
  // 도로(보도 바깥선 + pad 안)에 닿는지 — 고가 도로는 밑으로 지나갈 수 있어 뺀다
  function roadHit(x, z, exclRi, pad) {
    roadGrid.query(x, z, 0, tmp);
    for (const s of tmp) {
      if (s.ri === exclRi || s.deck) continue;
      const c = s.w * 0.5 + s.sw + pad;
      if (segDist2(x, z, s.ax, s.az, s.bx, s.bz) < c * c) return s;
    }
    return null;
  }
  // 앞쪽(또는 옆)의 다른 골목: 가로지르는 골목에 닿았는지(cross), 너무 가까이 나란히 가는지(parallel)
  function alleyAhead(x, z, dx, dz, hw, selfId, skipId) {
    alleyGrid.query(x, z, A_PARALLEL + 4, aTmp);
    let cross = null, cd = Infinity, par = false;
    for (const s of aTmp) {
      if (s.ai === selfId || s.ai === skipId) continue;
      const ex = s.bx - s.ax, ez = s.bz - s.az, l2 = ex * ex + ez * ez;
      let t = l2 > 1e-9 ? ((x - s.ax) * ex + (z - s.az) * ez) / l2 : 0;
      t = t < 0 ? 0 : t > 1 ? 1 : t;
      const qx = s.ax + ex * t - x, qz = s.az + ez * t - z;
      const d = Math.hypot(qx, qz);
      const along = Math.abs(dx * s.ux + dz * s.uz);
      if (along < 0.6) {
        if (d < s.w * 0.5 + hw + 1.2 && d < cd) { cd = d; cross = s; }
      } else if (along > 0.8 && d < A_PARALLEL && qx * dx + qz * dz > -2) par = true;
    }
    return cross ? { cross } : par ? { par: true } : null;
  }
  // (x,z)에서 (dx,dz)로 쏜 반직선이 골목 선분 s의 가운데선과 만나는 점
  function rayHitSeg(x, z, dx, dz, s) {
    const ex = s.bx - s.ax, ez = s.bz - s.az;
    const den = dx * ez - dz * ex;
    if (Math.abs(den) < 1e-6) return null;
    const t = ((s.ax - x) * ez - (s.az - z) * ex) / den;
    const u = ((s.ax - x) * dz - (s.az - z) * dx) / den;
    if (t < 0 || t > 12 || u < -0.05 || u > 1.05) return null;
    return [x + dx * t, z + dz * t];
  }
  function corridorFree(x, z, dx, dz, hw) {
    if (noFillAt(x, z) === 2) return false;
    if (!isFree(x, z) || !isFree(x - dz * hw, z + dx * hw) || !isFree(x + dz * hw, z - dx * hw)) return false;
    if (nearFence(x, z, hw + 0.5)) return false;
    return !obbBlocked(makeObb(x, z, hw + 0.4, A_STEP * 0.5, Math.atan2(dx, dz)));
  }
  function growAlley(x0, z0, dx, dz, w, level, maxLen, exclRi, parent, seed) {
    const r = rngFrom(seed, level, 4711);
    const id = alleys.length;
    const hw = w * 0.5;
    const pts = [[x0, z0, 0]];
    let x = x0, z = z0, L = 0, off = 0, lowL = 0, low = [x0, z0];
    let nextBend = 16 + r() * 22;
    let end = null;
    const skipParentL = parent ? parent.w * 0.5 + hw + 3 : 0;
    while (L < maxLen) {
      const nx = x + dx * A_STEP, nz = z + dz * A_STEP;
      // 큰길·이면도로에 닿으면 보도 바깥선에서 끝
      const ex = L < 14 ? exclRi : -1;
      if (roadHit(nx, nz, ex, 0.1)) {
        let ax = x, az = z, bx = nx, bz = nz;
        for (let k = 0; k < 4; k++) {
          const mx = (ax + bx) * 0.5, mz = (az + bz) * 0.5;
          if (roadHit(mx, mz, ex, 0.1)) { bx = mx; bz = mz; } else { ax = mx; az = mz; }
        }
        end = [bx, bz];
        lowL = L; low = [x, z];
        break;
      }
      const ah = alleyAhead(nx, nz, dx, dz, hw, id, L < skipParentL ? parent.id : -1);
      if (ah) {
        if (ah.cross) {
          const ip = rayHitSeg(x, z, dx, dz, ah.cross);
          if (ip && off === 0) { end = ip; lowL = L; low = [x, z]; }
        }
        break;
      }
      if (landuse(nx, nz) !== LOWRISE) { off += A_STEP; if (off > 9) break; } else off = 0;
      if (!corridorFree(nx, nz, dx, dz, hw)) break;
      x = nx; z = nz; L += A_STEP;
      if (off === 0) { lowL = L; low = [x, z]; }
      if (L >= nextBend) {
        pts.push([x, z, L]);
        const a = (r() - 0.5) * 0.16;
        const c = Math.cos(a), s = Math.sin(a);
        const ndx = dx * c - dz * s, ndz = dx * s + dz * c;
        dx = ndx; dz = ndz;
        nextBend += 18 + r() * 25;
      }
    }
    // 주택가를 벗어난 꼬리는 자른다
    const keep = pts.filter((p) => p[2] < lowL - 0.01);
    if (!keep.length) keep.push(pts[0]);
    keep.push([low[0], low[1], lowL]);
    if (end) keep.push([end[0], end[1], lowL + Math.hypot(end[0] - low[0], end[1] - low[1])]);
    const line = [];
    for (const p of keep) {
      const q = line[line.length - 1];
      if (!q || Math.hypot(p[0] - q[0], p[1] - q[1]) > 0.5) line.push([p[0], p[1]]);
    }
    let len = 0;
    const cum = [0];
    for (let i = 1; i < line.length; i++) { len += Math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]); cum.push(len); }
    if (line.length < 2 || len < (level === 1 ? 20 : 14)) return null;
    const al = { id, key: (Math.imul(Math.round(x0 * 7), 73856093) ^ Math.imul(Math.round(z0 * 7), 19349663)) >>> 1, pts: line, cum, len, w, level, joined: !!end, parent: parent ? parent.id : -1 };
    al.at = (d) => {
      let i = 0;
      while (i < line.length - 2 && cum[i + 1] < d) i++;
      const Ls = cum[i + 1] - cum[i] || 1e-6, t = (d - cum[i]) / Ls;
      const ux = (line[i + 1][0] - line[i][0]) / Ls, uz = (line[i + 1][1] - line[i][1]) / Ls;
      return { x: line[i][0] + (line[i + 1][0] - line[i][0]) * t, z: line[i][1] + (line[i + 1][1] - line[i][1]) * t, ux, uz };
    };
    alleys.push(al);
    for (let i = 0; i < line.length - 1; i++) {
      const [ax, az] = line[i], [bx, bz] = line[i + 1];
      const l = Math.hypot(bx - ax, bz - az) || 1e-6;
      const s = { ai: id, ax, az, bx, bz, ux: (bx - ax) / l, uz: (bz - az) / l, w };
      const e = w * 0.5 + 8;
      alleyGrid.add(s, Math.min(ax, bx) - e, Math.min(az, bz) - e, Math.max(ax, bx) + e, Math.max(az, bz) + e);
    }
    return al;
  }
  // 구역 계산을 잘게 나눠 화면이 멈추지 않게 쉬어 간다
  let sliceT = performance.now(), fillBusy = 0;
  async function breathe() {
    const now = performance.now();
    if (now - sliceT > 10) { fillBusy += now - sliceT; await new Promise((res) => setTimeout(res, 0)); sliceT = performance.now(); }
  }
  async function buildAlleys(zn) {
    const [zx0, zz0, zx1, zz1] = zn.box;
    const from = alleys.length;
    // 1차: 도로 양옆에서 52~72m마다, 안쪽이 저층 주택가면 도로와 수직으로
    const SHIFTS = [0, 4, -4, 8, -8, 12, -12];
    for (const r of roads) {
      if (!r.at || r.deck || r.kind === "expressway" || r.kind === "walk" || r.w < 3.5) continue;
      const bb = (r.bb ||= [Math.min(...r.pts.map((p) => p[0])), Math.min(...r.pts.map((p) => p[1])), Math.max(...r.pts.map((p) => p[0])), Math.max(...r.pts.map((p) => p[1]))]), pd = r.w + 40;
      if (bb[2] < zx0 - pd || bb[0] > zx1 + pd || bb[3] < zz0 - pd || bb[1] > zz1 + pd) continue;
      for (const side of [1, -1]) {
        const rr = rngFrom(r.ri, side, 2024);
        for (let d0 = 14 + rr() * 30; d0 < r.len - 14; d0 += 52 + rr() * 20) {
          const w = 5.0 + rr() * 1.6;
          for (const sh of SHIFTS) {
            const d = d0 + sh;
            if (d < 10 || d > r.len - 10) continue;
            if (r.gaps.some(([g0, g1]) => d > g0 - 10 && d < g1 + 10)) continue;
            const p = r.at(d);
            const nx = -p.uz * side, nz = p.ux * side; // 도로 → 안쪽
            const e = r.w * 0.5 + r.sw - 0.2;
            const sx = p.x + nx * e, sz = p.z + nz * e;
            if (townZoneAt(sx + nx * 10, sz + nz * 10) !== zn) break;
            if (landuse(sx + nx * 10, sz + nz * 10) !== LOWRISE || landuse(sx + nx * 22, sz + nz * 22) !== LOWRISE) break;
            let ok = true;
            for (const k of [3, 9, 15, 21]) if (!corridorFree(sx + nx * k, sz + nz * k, nx, nz, w * 0.5)) { ok = false; break; }
            if (!ok) continue;
            if (growAlley(sx, sz, nx, nz, w, 1, 240, r.ri, null, r.ri * 131 + Math.round(d))) break;
          }
        }
      }
      await breathe();
    }
    // 2차: 1차 골목에서 30~42m마다 양옆으로(도로와 나란히)
    const firstCount = alleys.length;
    for (let ai = from; ai < firstCount; ai++) {
      const a = alleys[ai];
      const rr = rngFrom(a.key, 3, 777);
      for (let d = 20 + rr() * 10; d < a.len - 10; d += 30 + rr() * 12) {
        const p = a.at(d);
        for (const side of [1, -1]) {
          if (rr() < 0.22) continue;
          const nx = -p.uz * side, nz = p.ux * side;
          if (landuse(p.x + nx * 12, p.z + nz * 12) !== LOWRISE) continue;
          growAlley(p.x, p.z, nx, nz, 4.0 + rr() * 1.3, 2, 120, -1, a, a.key % 1000003 * 97 + Math.round(d) * 3 + side);
        }
      }
      await breathe();
    }
  }
  // 집(OBB)이 골목 포장에 걸리는지 — 선분을 집 좌표계로 옮겨 넓힌 상자와 자르기 판정
  function obbOnAlley(o, pad) {
    alleyGrid.query(o.cx, o.cz, o.r + 4, aTmp);
    for (const s of aTmp) {
      const e = s.w * 0.5 + pad;
      const hw = o.hw + e, hd = o.hd + e;
      const ax = s.ax - o.cx, az = s.az - o.cz, bx = s.bx - o.cx, bz = s.bz - o.cz;
      // 로컬 x = (c, -s), 로컬 z = (s, c)
      const p0x = ax * o.c - az * o.s, p0z = ax * o.s + az * o.c;
      const p1x = bx * o.c - bz * o.s, p1z = bx * o.s + bz * o.c;
      let t0 = 0, t1 = 1;
      const dX = p1x - p0x, dZ = p1z - p0z;
      const clip = (p, q) => {
        if (Math.abs(p) < 1e-9) return q >= 0;
        const t = q / p;
        if (p < 0) { if (t > t1) return false; if (t > t0) t0 = t; }
        else { if (t < t0) return false; if (t < t1) t1 = t; }
        return true;
      };
      if (clip(-dX, p0x + hw) && clip(dX, hw - p0x) && clip(-dZ, p0z + hd) && clip(dZ, hd - p0z) && t0 <= t1) return true;
    }
    return false;
  }
  function nearAlley(x, z, pad) {
    alleyGrid.query(x, z, 0, aTmp);
    for (const s of aTmp) {
      const c = s.w * 0.5 + pad;
      if (segDist2(x, z, s.ax, s.az, s.bx, s.bz) < c * c) return true;
    }
    return false;
  }

  // ── 1) 저층 주택가: 작은 칸(60m)마다 "후보"(정적 조건만 통과)를 만들고, 겹치면 해시가 큰 쪽만 남긴다 ──
  const candCache = new Map(); // "i,j" → 후보 배열 (최근 것만 유지)
  function subCandidates(si, sj) {
    const key = si * 100003 + sj;
    let c = candCache.get(key);
    if (c) return c;
    c = [];
    const x0 = si * SUB, z0 = sj * SUB, x1 = x0 + SUB, z1 = z0 + SUB;
    const mx = x0 + SUB * 0.5, mz = z0 + SUB * 0.5;
    // 이 칸에서 집이 늘어설 방향 = 가장 가까운 도로 방향(없으면 해시)
    const nr = nearestRoad(mx, mz, 170);
    let th = nr ? Math.atan2(nr.seg.uz, nr.seg.ux) : hash3(si, sj, 7) * Math.PI;
    th = ((th % Math.PI) + Math.PI) % Math.PI; // 방향(앞뒤 구분 없음)
    const ux = Math.cos(th), uz = Math.sin(th), nx = -uz, nz = ux;
    const thKey = Math.round(th * 1000);
    // 칸 꼭짓점을 (u, n)축에 투영해 격자 범위를 잡는다
    let s0 = Infinity, s1 = -Infinity, t0 = Infinity, t1 = -Infinity;
    for (const [px, pz] of [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]) {
      const s = px * ux + pz * uz, t = px * nx + pz * nz;
      s0 = Math.min(s0, s); s1 = Math.max(s1, s); t0 = Math.min(t0, t); t1 = Math.max(t1, t);
    }
    for (let i = Math.floor(s0 / PU); i <= Math.ceil(s1 / PU); i++) {
      for (let j = Math.floor(t0 / PN); j <= Math.ceil(t1 / PN); j++) {
        const r = rngFrom(i, j, thKey);
        const s = i * PU + (r() - 0.5) * 2.4, t = j * PN + (r() - 0.5) * 1.6;
        const x = s * ux + t * nx, z = s * uz + t * nz;
        if (x < x0 || x >= x1 || z < z0 || z >= z1) continue;
        if (landuse(x, z) !== LOWRISE) continue;
        const zn = townZoneAt(x, z);
        if (!zn) continue;
        // 종류: 큰길(14m↑) 첫 줄은 근생 상가 빌딩 위주(상가 섞는 구역), 안쪽은 빌라·다가구·단독
        const near = nearestRoad(x, z, 40);
        const wide = near && near.seg.w >= 14 && near.seg.kind !== "expressway" && !near.seg.deck && near.d - near.seg.w * 0.5 < 24;
        const tr = r();
        let ty;
        if (wide) ty = pickW(tr, zn.shops ? MIX_FRONT_SHOPS : MIX_FRONT_HOMES);
        else ty = pickW(tr, zn.shops ? MIX_INNER_SHOPS : MIX_INNER_HOMES);
        if (ty === "v") ty = 100 + Math.floor(r() * 12);
        const T = ty >= 100 ? { w: VILLA_W, d: VILLA_D } : TYPES[ty];
        const isCom = ty >= 9 && ty <= 11;
        const sx = 0.88 + r() * 0.22, sz = 0.88 + r() * 0.2;
        const sy = ty >= 100 ? 0.97 + r() * 0.06 : isCom ? 0.85 + r() * 0.4 : 0.9 + r() * 0.24;
        // 앞면은 가까운 길 쪽(n축 ±)
        let fs;
        if (near) fs = near.tx * nx + near.tz * nz >= 0 ? 1 : -1;
        else fs = j % 2 ? 1 : -1;
        const fx = nx * fs, fz = nz * fs;
        const rot = Math.atan2(fx, fz) + (r() - 0.5) * 0.04;
        const hw = (T.w * sx) * 0.5, hd = (T.d * sz) * 0.5;
        const o = makeObb(x, z, hw, hd, rot);
        const wy = houseFits(o);
        if (wy == null) continue;
        c.push({ t: ty, x, z, rot, sx, sy, sz, o, wy, pri: hash3(i * 7 + 3, j * 13 + 5, thKey), tint: Math.floor(r() * 8) });
      }
    }
    // 골목을 바라보고 늘어선 집(격자 집보다 우선)
    alleyGrid.query(mx, mz, SUB * 0.75 + 18, aTmp);
    const ids = new Set();
    for (const sg of aTmp) ids.add(sg.ai); // (aTmp는 아래 계산이 다시 쓰니 먼저 옮겨 둔다)
    for (const id of ids) {
      for (const h of alleyFrontage(alleys[id])) if (h.x >= x0 && h.x < x1 && h.z >= z0 && h.z < z1) c.push(h);
    }
    candCache.set(key, c);
    if (candCache.size > 600) candCache.delete(candCache.keys().next().value);
    return c;
  }
  // 집 자리 정적 조건(땅·도로·골목·울타리·기존 건물·경사) — 통과하면 바닥 높이(월드), 아니면 null
  function houseFits(o) {
    const x = o.cx, z = o.cz;
    if (!isFree(x, z) || nearRoad(x, z) || noFillAt(x, z)) return null;
    for (const [qx, qz] of o.corners) if (noFillAt(qx, qz)) return null;
    const zn = townZoneAt(x, z);
    if (!zn) return null;
    let inCorners = 0; // 구역 밖으로 크게 삐져나가지 않게(모서리 3개 이상이 구역 안)
    for (const [qx, qz] of o.corners) {
      if (!isFree(qx, qz) || nearRoad(qx, qz)) return null;
      if (pointInPoly(qx, qz, zn.pts) || townZoneAt(qx, qz)) inCorners++;
    }
    if (inCorners < 3) return null;
    const cs = o.corners;
    for (let k = 0; k < 4; k++) {
      const a = cs[k], b = cs[(k + 1) % 4];
      if (nearRoad((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5)) return null;
    }
    if (obbOnAlley(o, A_PAVE + 0.05)) return null;
    if (nearFence(x, z, o.r + 2)) return null;
    if (obbBlocked(o)) return null;
    // 경사: 모서리 높이 차가 지하 기단(6m) 안이어야
    let lo = Infinity, hi = -Infinity;
    for (const [qx, qz] of o.corners) { const y = getTerrainY(qx * W, qz * W); lo = Math.min(lo, y); hi = Math.max(hi, y); }
    if ((hi - lo) / W > 5.0) return null;
    return getTerrainY(x * W, z * W) + 0.15 * W;
  }
  // 골목 양옆에 골목을 바라보는 집을 차례로 세운다(골목마다 한 번 계산해 잠시 기억)
  const frontCache = new Map();
  function alleyFrontage(a) {
    let list = frontCache.get(a.id);
    if (list) return list;
    list = [];
    for (const side of [1, -1]) {
      const r = rngFrom(a.key, side, 811);
      let s = 0.5 + r() * 2;
      while (s < a.len - 3) {
        const tr = r();
        const az = townZoneAt(a.at(Math.min(s + 6, a.len - 1)).x, a.at(Math.min(s + 6, a.len - 1)).z);
        let ty = pickW(tr, az && !az.shops ? MIX_ALLEY_HOMES : MIX_ALLEY_SHOPS);
        if (ty === "v") ty = 100 + Math.floor(r() * 12);
        const T = ty >= 100 ? { w: VILLA_W, d: VILLA_D } : TYPES[ty];
        const sx = 0.88 + r() * 0.2, sz = 0.88 + r() * 0.2;
        const sy = ty >= 100 ? 0.97 + r() * 0.06 : 0.9 + r() * 0.24;
        const setback = A_PAVE + 0.1 + r() * 0.9;
        const gap = 0.3 + r() * 1.3;
        const tint = Math.floor(r() * 8);
        const hw = T.w * sx * 0.5, hd = T.d * sz * 0.5;
        const sc = s + hw;
        if (sc > a.len - 1) break;
        const p = a.at(sc);
        const nx = -p.uz * side, nz = p.ux * side; // 골목 → 집 쪽
        const off = a.w * 0.5 + setback + hd;
        const x = p.x + nx * off, z = p.z + nz * off;
        // 큰길 바로 옆(첫 줄)은 큰길을 보는 상가 자리라 비워 둔다
        const near = nearestRoad(x, z, 40);
        const wide = near && near.seg.w >= 14 && near.seg.kind !== "expressway" && !near.seg.deck && near.d - near.seg.w * 0.5 < 24;
        const rot = Math.atan2(-nx, -nz) + (r() - 0.5) * 0.03;
        const o = makeObb(x, z, hw, hd, rot);
        const wy = wide || landuse(x, z) !== LOWRISE ? null : houseFits(o);
        if (wy == null) { s += 3; continue; }
        list.push({ t: ty, x, z, rot, sx, sy, sz, o, wy, pri: 1 + hash3(a.key, Math.round(s * 4), side), tint });
        s += hw * 2 + gap;
      }
    }
    frontCache.set(a.id, list);
    if (frontCache.size > 500) frontCache.delete(frontCache.keys().next().value);
    return list;
  }
  function housesForChunk(ci, cj) {
    const n = CH / SUB;
    const out = [];
    for (let a = 0; a < n; a++) {
      for (let b = 0; b < n; b++) {
        const si = ci * n + a, sj = cj * n + b;
        const mine = subCandidates(si, sj);
        if (!mine.length) continue;
        // 이웃 칸 후보(겹침 판정용)
        const others = [];
        for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) others.push(...subCandidates(si + di, sj + dj));
        for (const h of mine) {
          let lose = false;
          for (const q of others) {
            if (q === h || q.pri <= h.pri) continue;
            if (obbHit(h.o, q.o)) { lose = true; break; }
          }
          if (!lose) out.push(h);
        }
      }
    }
    return out;
  }

  // ── 2) 숲 나무 / 3) 가로수 ──
  const TREE_P = 9.5;
  const FOREST_KEEP = 0.25; // 나무는 배경 — 빽빽하면 시야를 가리고 무겁다(예전 0.86)
  function forestForChunk(ci, cj, trees) {
    const x0 = ci * CH, z0 = cj * CH;
    for (let i = Math.floor(x0 / TREE_P); i < Math.ceil((x0 + CH) / TREE_P); i++) {
      for (let j = Math.floor(z0 / TREE_P); j < Math.ceil((z0 + CH) / TREE_P); j++) {
        const r = rngFrom(i, j, 4242);
        const x = i * TREE_P + (r() - 0.5) * 7, z = j * TREE_P + (r() - 0.5) * 7;
        if (x < x0 || x >= x0 + CH || z < z0 || z >= z0 + CH) continue;
        if (r() > FOREST_KEEP) continue;
        if (landuse(x, z) !== FOREST) continue;
        if (!isFree(x, z) || noFillAt(x, z) === 2 || nearRoad(x, z, 6, "edge") || nearAlley(x, z, A_PAVE + 1.2)) continue;
        // 토지 마스크는 칸이 커서 물가 숲 칸이 수면까지 걸친다 — 나무 밑동 둘레가 물이면 심지 않는다
        if (isWater && (isWater(x, z) || isWater(x + 3, z) || isWater(x - 3, z) || isWater(x, z + 3) || isWater(x, z - 3))) continue;
        const o = makeObb(x, z, 1.5, 1.5, 0);
        if (obbBlocked(o)) continue;
        const pine = r() < 0.3;
        const s = 0.8 + r() * 0.55;
        trees.push({ x, z, kind: pine ? "pine" : "broad", s, rot: r() * 6.28, col: r() });
      }
    }
  }
  const SIGN_VIEW = [[-6710, -1505, 26]]; // 건물 이름을 가리는 자리에는 가로수를 세우지 않는다: 서소문2청사 [x, z, 반지름]
  function streetTreesForChunk(ci, cj, trees, segsInChunk) {
    const x0 = ci * CH, z0 = cj * CH;
    for (const r of segsInChunk) {
      if ((r.w < 14 && !r.bike) || r.sw < 2 || r.deck || r.kind === "expressway" || r.kind === "walk") continue;
      const ginkgo = hash3(r.ri, 1, 77) < 0.55;
      const off0 = r.w * 0.5 + Math.min(r.sw * 0.45, 2.4);
      for (const side of [-1, 1]) {
        const off = (side > 0 ? "R" : "L") === r.bike ? r.w * 0.5 + 4.2 : off0; // 자전거길이 있는 쪽은 물가 쪽 띠에 심는다
        // 42m마다(예전 14m의 1/3) — 양쪽은 엇갈리게
        for (let d = 9 + (side > 0 ? 21 : 0); d < r.len - 5; d += 42) {
          if (r.gaps.some(([g0, g1]) => d > g0 - 4 && d < g1 + 4)) continue;
          if (side === r.lightSide) { const m = (d - 4) % 20; if (m < 1.6 || m > 18.4) continue; }
          const p = r.at(d);
          const x = p.x - p.uz * off * side, z = p.z + p.ux * off * side;
          if (x < x0 || x >= x0 + CH || z < z0 || z >= z0 + CH) continue;
          if (busStops.some(([bx, bz]) => (bx - x) ** 2 + (bz - z) ** 2 < 64)) continue;
          if (SIGN_VIEW.some(([vx, vz, vr]) => (vx - x) ** 2 + (vz - z) ** 2 < vr * vr)) continue;
          if (blockedByPolys(x, z) || (isForbidden && isForbidden(x * W, z * W))) continue;
          // 다른 도로의 차도 위면 안 된다
          roadGrid.query(x, z, 0, tmp);
          if (tmp.some((s) => s.ri !== r.ri && segDist2(x, z, s.ax, s.az, s.bx, s.bz) < (s.w * 0.5 + 0.6) ** 2)) continue;
          const rr = rngFrom(r.ri, Math.round(d), side);
          trees.push({ x, z, kind: ginkgo ? "ginkgo" : "plane", s: 0.78 + rr() * 0.2, rot: rr() * 6.28, col: rr() });
        }
      }
    }
  }

  // ── 4) 전봇대 + 전깃줄 / 5) 골목 주차 ──
  function polesForChunk(ci, cj, poles, wires, cars, segsInChunk, alleysInChunk) {
    const x0 = ci * CH, z0 = cj * CH;
    const inChunk = (x, z) => x >= x0 && x < x0 + CH && z >= z0 && z < z0 + CH;
    for (const r of segsInChunk) {
      if (r.deck || r.kind === "expressway" || r.kind === "walk" || r.w > 12 || r.w < 3.5) continue;
      const side = -r.lightSide;
      const off = r.w * 0.5 + (r.sw > 0 ? Math.min(r.sw * 0.5, 1.2) : 0.5);
      const SP = 38;
      let prev = null;
      for (let d = 10, k = 0; d < r.len - 4; d += SP, k++) {
        const p = r.at(d);
        const x = p.x - p.uz * off * side, z = p.z + p.ux * off * side;
        const inGap = r.gaps.some(([g0, g1]) => d > g0 - 3 && d < g1 + 3);
        const low = landuse(x, z) === LOWRISE || landuse(x + p.uz * 12 * side, z - p.ux * 12 * side) === LOWRISE;
        const ok = !inGap && low && !blockedByPolys(x, z) && !(isForbidden && isForbidden(x * W, z * W));
        const cur = ok ? { x, z, ux: p.ux, uz: p.uz, k } : null;
        if (cur && inChunk(x, z)) {
          const rr = rngFrom(r.ri, k, 31);
          poles.push({ x, z, rot: Math.atan2(p.ux, p.uz), trans: rr() < 0.3 });
          // 길 건너 집으로 들어가는 인입선
          if (rr() < 0.55) {
            const ox = p.uz * side, oz = -p.ux * side; // 전주 → 길 건너 방향
            const far = r.w + (r.sw > 0 ? r.sw : 1) + 2.2;
            const tx = x + ox * far + p.ux * (rr() - 0.5) * 8, tz = z + oz * far + p.uz * (rr() - 0.5) * 8;
            wires.push({ ax: x, az: z, ay: 7.2, bx: tx, bz: tz, by: 5.6 + rr() * 1.6, sag: 0.35 });
          }
        }
        // 앞 전주와 잇는 전선(앞 전주가 있는 칸이 갖는다)
        if (cur && prev && prev.k === k - 1 && inChunk(prev.x, prev.z)) {
          const lx = -prev.uz, lz = prev.ux; // 길과 수직(가로대 방향)
          for (const [lo, y, sag] of [[-1.15, 10.2, 0.7], [0, 10.25, 0.75], [1.15, 10.2, 0.7], [0.45, 9.2, 0.8], [0, 7.4, 0.9], [0.25, 7.0, 1.0]]) {
            wires.push({ ax: prev.x + lx * lo, az: prev.z + lz * lo, ay: y, bx: x + lx * lo, bz: z + lz * lo, by: y, sag });
          }
        }
        prev = cur;
      }
    }
    // 골목 주차: 차가 안 다니는 좁은 길(폭 8m 미만) 한쪽 가장자리
    for (const r of segsInChunk) {
      if (r.deck || r.kind === "walk" || r.w >= 8 || r.w < 4) continue;
      const rr = rngFrom(r.ri, 5, 99);
      const side = rr() < 0.5 ? 1 : -1;
      const off = r.w * 0.5 - 1.25;
      for (let d = 5 + rr() * 6; d < r.len - 5; d += 7.5 + rr() * 9) {
        // 난수는 칸과 상관없이 매번 같은 순서로 뽑는다(어느 칸에서 계산해도 같은 자리·같은 차)
        const skip = rr() < 0.32, flip = rr() < 0.5 ? 0 : Math.PI, type = CAR_TYPES[Math.floor(rr() * 4)], col = pickW(rr(), CAR_COLORS);
        if (skip) continue;
        if (r.gaps.some(([g0, g1]) => d > g0 - 5 && d < g1 + 5)) continue;
        const p = r.at(d);
        const x = p.x - p.uz * off * side, z = p.z + p.ux * off * side;
        if (!inChunk(x, z) || landuse(x, z) !== LOWRISE || blockedByPolys(x, z)) continue;
        cars.push({ x, z, rot: Math.atan2(p.ux, p.uz) + flip, type, col });
      }
    }
    // 골목길: 한쪽 가장자리에 전봇대(32~40m마다) + 전선, 넓은 골목은 반대쪽에 주차 차
    for (const a of alleysInChunk) {
      const ar = rngFrom(a.key, 9, 515);
      const side = ar() < 0.5 ? 1 : -1;
      const off = a.w * 0.5 + 0.35;
      let prev = null;
      for (let d = 4 + ar() * 8, k = 0; d < a.len - 3; d += 32 + ar() * 8, k++) {
        const p = a.at(d);
        const x = p.x - p.uz * off * side, z = p.z + p.ux * off * side;
        const ok = isFree(x, z) && !roadHit(x, z, -1, 0.6) && !onOtherAlley(x, z, a.id, 0.5);
        const cur = ok ? { x, z, ux: p.ux, uz: p.uz, k } : null;
        if (cur && inChunk(x, z)) {
          const rr = rngFrom((a.key % 1000003) * 3 + 1, k, 31);
          poles.push({ x, z, rot: Math.atan2(p.ux, p.uz), trans: rr() < 0.25 });
          // 골목 건너 집 벽으로 들어가는 인입선(건너편에 집이 있을 때만)
          if (rr() < 0.65) {
            const ox = p.uz * side, oz = -p.ux * side;
            const sh = (rr() - 0.5) * 7;
            const tx = x + ox * (a.w + 1.25) + p.ux * sh, tz = z + oz * (a.w + 1.25) + p.uz * sh;
            const by = 5.0 + rr() * 1.8;
            if (alleyFrontage(a).some((h) => (h.x - tx) ** 2 + (h.z - tz) ** 2 < h.o.r * h.o.r)) {
              wires.push({ ax: x, az: z, ay: 7.2, bx: tx, bz: tz, by, sag: 0.3 });
            }
          }
        }
        if (cur && prev && prev.k === k - 1 && inChunk(prev.x, prev.z)) {
          const lx = -prev.uz, lz = prev.ux;
          for (const [lo, y, sag] of [[-1.15, 10.2, 0.6], [0, 10.25, 0.65], [1.15, 10.2, 0.6], [0.45, 9.2, 0.7], [0, 7.4, 0.8]]) {
            wires.push({ ax: prev.x + lx * lo, az: prev.z + lz * lo, ay: y, bx: x + lx * lo, bz: z + lz * lo, by: y, sag });
          }
        }
        prev = cur;
      }
      if (a.w >= 5.4) {
        const coff = a.w * 0.5 - 1.15;
        for (let d = 8 + ar() * 6; d < a.len - 8; d += 9 + ar() * 10) {
          const skip = ar() < 0.55, flip = ar() < 0.5 ? 0 : Math.PI, type = CAR_TYPES[Math.floor(ar() * 4)], col = pickW(ar(), CAR_COLORS);
          if (skip) continue;
          const p = a.at(d);
          const x = p.x + p.uz * coff * side, z = p.z - p.ux * coff * side; // 전봇대 반대쪽
          if (!inChunk(x, z) || onOtherAlley(x, z, a.id, 3) || roadHit(x, z, -1, 3)) continue;
          cars.push({ x, z, rot: Math.atan2(p.ux, p.uz) + flip, type, col });
        }
      }
    }
  }
  // 자기 골목 말고 다른 골목 포장(+pad) 위인지
  function onOtherAlley(x, z, selfId, pad) {
    alleyGrid.query(x, z, 0, aTmp);
    for (const s of aTmp) {
      if (s.ai === selfId) continue;
      const c = s.w * 0.5 + A_PAVE + pad;
      if (segDist2(x, z, s.ax, s.az, s.bx, s.bz) < c * c) return true;
    }
    return false;
  }

  // 도로마다 거리 → 위치
  for (const r of roads) {
    const pts = r.pts;
    if (!pts || pts.length < 2) continue;
    const cum = [0];
    for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    r.at = (d) => {
      let i = 0;
      while (i < pts.length - 2 && cum[i + 1] < d) i++;
      const L = cum[i + 1] - cum[i] || 1e-6, t = (d - cum[i]) / L;
      const ux = (pts[i + 1][0] - pts[i][0]) / L, uz = (pts[i + 1][1] - pts[i][1]) / L;
      return { x: pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, z: pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t, ux, uz };
    };
  }

  // ── 사무 건물 자리(사무 구역 + 사무 빌딩 섞은 주택가) — 큰길가를 따라 먼저, 그다음 안쪽 빈자리.
  //    아파트·골목·집보다 먼저 잡아 두면 골목·집·나무가 알아서 피해 간다 ──
  const officeSites = [];
  const officeSiteGrid = new Grid(CH);
  // 층수(구역 범위 안): 큰길가(넓은 길)는 범위 위쪽, 안쪽은 아래쪽이 많게 → 그 층수에 가까운 종류(모양·폭)를 고른다.
  // 모델 층수와 다르면 그리기 직전에 가운데 기준층을 빼거나 끼워 넣어 맞춘다(officeVariant)
  function pickOffice(r, floors, wide, inner) {
    const [a, b] = floors;
    const n = a + Math.round((b - a) * Math.pow(r(), inner ? 1.7 : wide ? 0.65 : 1.0));
    // 층수 차이가 n의 1/4(최소 2층) 안이면 똑같이 후보 — 20층 넘게도 한 종류만 반복되지 않게
    const tol = Math.max(2, n * 0.25);
    let t = 0, best = Infinity;
    for (let i = 0; i < OFFICE_TYPES.length; i++) {
      const sc = Math.max(0, Math.abs(OFFICE_TYPES[i].floors - n) - tol) + r() * 3;
      if (sc < best) { best = sc; t = i; }
    }
    return { t, n };
  }
  // 자리가 맞으면 true — 경사는 지하 기단(6m)·1층 파묻힘(3m) 안에서만. 주택가에 섞는 건 주택가 칸 위, 골목 밖에만
  function officeFits(o, zn, fx, fz, mix) {
    const cs = o.corners;
    const pts = [[o.cx, o.cz], ...cs];
    for (let k = 0; k < 4; k++) pts.push([(cs[k][0] + cs[(k + 1) % 4][0]) * 0.5, (cs[k][1] + cs[(k + 1) % 4][1]) * 0.5]);
    for (const [x, z] of pts) {
      if (!pointInPoly(x, z, zn.pts)) return false;
      if (mix && landuse(x, z) !== LOWRISE) return false;
      if (!isFree(x, z) || nearRoad(x, z) || noFillAt(x, z)) return false;
    }
    if (nearFence(o.cx, o.cz, o.r + 1)) return false;
    if (obbBlocked(o)) return false;
    if (mix && obbOnAlley(o, 1.0)) return false;
    const fy = getTerrainY(fx * W, fz * W) / W;
    for (const [x, z] of cs) {
      const y = getTerrainY(x * W, z * W) / W - fy;
      if (y < -5.5 || y > 3.0) return false;
    }
    return true;
  }
  function addOfficeSite(t, n, x, z, rot, sx, sz, fx, fz) {
    const T = OFFICE_TYPES[t];
    const site = { t, n, x, z, rot, sx, sz, fx, fz, w: T.w * sx, d: T.d * sz };
    officeSites.push(site);
    officeSiteGrid.add(site, x, z, x, z);
    addObb(makeObb(x, z, site.w * 0.5 + 1.5, site.d * 0.5 + 1.5, rot));
  }
  const officeMixZones = townZones.filter((zn) => zn.offices);
  // 사무 구역은 여기서(아파트·골목보다 먼저), 주택가에 섞는 사무 빌딩은 골목을 다 낸 뒤에(골목 입구를 막지 않게) 놓는다
  async function placeOffices(areas) {
    for (const { zn, mix } of areas) {
      const [bx0, bz0, bx1, bz1] = zn.box;
      // 1) 큰길가: 구역에 걸친 도로 양옆을 따라 걸으며 정면을 길로 향해 늘어세운다(주택가에 섞을 땐 폭 10m 이상 길만, 띄엄띄엄)
      for (const s of roadSegs) {
        if (s.deck || s.kind === "walk" || s.len < 14 || (mix && s.w < 10)) continue;
        if (Math.max(s.ax, s.bx) < bx0 - 60 || Math.min(s.ax, s.bx) > bx1 + 60 || Math.max(s.az, s.bz) < bz0 - 60 || Math.min(s.az, s.bz) > bz1 + 60) continue;
        await breathe();
        for (const side of [1, -1]) {
          const nx = -s.uz * side, nz = s.ux * side; // 건물 쪽
          const rot = Math.atan2(-nx, -nz); // 정면(+Z)이 길을 본다
          let along = 1.5, k = 0;
          while (along < s.len - 8) {
            const r = rngFrom(Math.round(s.ax * 3) + side, Math.round(s.az * 3), zn.id * 131 + k++);
            if (mix && r() > mix.front) { along += 12 + r() * 16; continue; } // 이 자리는 상가·주택 몫
            let placed = false;
            for (let attempt = 0; attempt < 3 && !placed; attempt++) {
              const { t, n } = pickOffice(r, zn.floors, s.w >= 20, attempt > 0);
              const T = OFFICE_TYPES[t];
              const sx = 0.92 + r() * 0.14, sz = 0.92 + r() * 0.14;
              const w = T.w * sx, d = T.d * sz;
              if (along + w > s.len + 3) continue;
              const off = s.clear + 1.5 + r() * 3.5 + d * 0.5;
              const ax = s.ax + s.ux * (along + w * 0.5), az = s.az + s.uz * (along + w * 0.5);
              const x = ax + nx * off, z = az + nz * off;
              const fx = x - nx * d * 0.5, fz = z - nz * d * 0.5;
              if (!officeFits(makeObb(x, z, w * 0.5 + 1.0, d * 0.5 + 1.0, rot), zn, fx, fz, mix)) continue;
              addOfficeSite(t, n, x, z, rot, sx, sz, fx, fz);
              along += w + 2.5 + r() * 4.5;
              placed = true;
            }
            if (!placed) along += 5;
          }
        }
      }
      // 2) 안쪽 빈자리: 격자 칸마다 몇 번 던져 보고, 가장 가까운 길을 바라보게(주택가에 섞을 땐 일부 칸만)
      const STEP = 34;
      for (let gi = Math.floor(bx0 / STEP); gi <= Math.floor(bx1 / STEP); gi++) {
        await breathe();
        for (let gj = Math.floor(bz0 / STEP); gj <= Math.floor(bz1 / STEP); gj++) {
          const r = rngFrom(gi, gj, 7177 + zn.id * 31);
          if (mix && r() > mix.inner) continue;
          for (let tries = 0; tries < 4; tries++) {
            const x = (gi + 0.5) * STEP + (r() - 0.5) * STEP * 0.8, z = (gj + 0.5) * STEP + (r() - 0.5) * STEP * 0.8;
            if (!pointInPoly(x, z, zn.pts)) continue;
            const nr = nearestRoad(x, z, 140);
            let nx = 0, nz = 1;
            if (nr) { nx = -nr.tx; nz = -nr.tz; }
            const rot = Math.atan2(-nx, -nz);
            const { t, n } = pickOffice(r, zn.floors, false, true);
            const T = OFFICE_TYPES[t];
            const sx = 0.92 + r() * 0.14, sz = 0.92 + r() * 0.14;
            const w = T.w * sx, d = T.d * sz;
            const fx = x - nx * d * 0.5, fz = z - nz * d * 0.5;
            if (!officeFits(makeObb(x, z, w * 0.5 + 1.0, d * 0.5 + 1.0, rot), zn, fx, fz, mix)) continue;
            addOfficeSite(t, n, x, z, rot, sx, sz, fx, fz);
            break;
          }
        }
      }
    }
  }
  // 사무 건물 모델(GLB)은 따로 불러오니 준비되면 이미 만든 칸에도 붙인다
  let officeKit = null; // 아래 칸 관리(live)가 생긴 뒤에 기다리기 시작한다

  // ── 5층 소규모 아파트(apts 켠 주택가 구역) — 골목보다 먼저 자리를 잡아 두면 골목·집·나무가 알아서 피해 간다 ──
  const aptSites = [];
  const aptSiteGrid = new Grid(CH); // 칸 = 채움 칸(300m)과 같은 격자라 칸 하나만 물으면 된다
  function aptSiteFits(o, zn) {
    const cs = o.corners;
    const pts = [[o.cx, o.cz], ...cs];
    for (let k = 0; k < 4; k++) pts.push([(cs[k][0] + cs[(k + 1) % 4][0]) * 0.5, (cs[k][1] + cs[(k + 1) % 4][1]) * 0.5]);
    for (const [x, z] of pts) {
      if (!pointInPoly(x, z, zn.pts)) return false;
      if (!isFree(x, z) || nearRoad(x, z) || noFillAt(x, z)) return false;
    }
    if (nearFence(o.cx, o.cz, o.r + 2)) return false;
    if (obbBlocked(o)) return false; // 기존 건물·다른 아파트 자리
    let lo = Infinity, hi = -Infinity;
    for (const [x, z] of pts) { const y = getTerrainY(x * W, z * W); lo = Math.min(lo, y); hi = Math.max(hi, y); }
    return (hi - lo) / W <= 7.0; // 지하 기단(9m) 안
  }
  async function placeLowApts(zn) {
    const LOW_APT = [{ k: 2, w: 30.0, d: 12.8 }, { k: 1, w: 42.0, d: 12.2 }]; // apt_complexes 원형의 소형(2라인)·중형(복도식)
    const STEP = 80, FRONT = 7.5, BACK = 2.0, SIDE = 2.5; // 앞마당(주차)·뒤·옆 여유
    {
      if (!zn.apts) return;
      const [bx0, bz0, bx1, bz1] = zn.box;
      let axis = 0, best = -1; // 길이 멀면 구역의 가장 긴 변과 나란히
      for (let i = 0; i < zn.pts.length; i++) {
        const a = zn.pts[i], b = zn.pts[(i + 1) % zn.pts.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]);
        if (L > best) { best = L; axis = Math.atan2(b[1] - a[1], b[0] - a[0]); }
      }
      for (let gi = Math.floor(bx0 / STEP); gi <= Math.floor(bx1 / STEP); gi++) {
        await breathe();
        for (let gj = Math.floor(bz0 / STEP); gj <= Math.floor(bz1 / STEP); gj++) {
          const r = rngFrom(gi, gj, 9091 + zn.id * 31);
          if (r() > 0.6) continue;
          const proto = r() < 0.62 ? LOW_APT[0] : LOW_APT[1];
          const col = r();
          for (let tries = 0; tries < 6; tries++) {
            const cx = (gi + 0.5) * STEP + (r() - 0.5) * STEP * 0.7, cz = (gj + 0.5) * STEP + (r() - 0.5) * STEP * 0.7;
            if (!pointInPoly(cx, cz, zn.pts)) continue;
            const nr = nearestRoad(cx, cz, 110);
            const th = nr ? Math.atan2(nr.seg.uz, nr.seg.ux) : axis;
            let nx = -Math.sin(th), nz = Math.cos(th);
            if (nr && nr.tx * nx + nr.tz * nz < 0) { nx = -nx; nz = -nz; } // 앞면(현관·주차)은 길 쪽
            const shift = (FRONT - BACK) * 0.5;
            const rot = Math.atan2(nx, nz);
            const o = makeObb(cx + nx * shift, cz + nz * shift, proto.w * 0.5 + SIDE, (proto.d + FRONT + BACK) * 0.5, rot);
            if (!aptSiteFits(o, zn)) continue;
            const site = { x: cx, z: cz, rot, k: proto.k, w: proto.w, d: proto.d, col, seed: (gi * 7919 + gj * 104729 + zn.id) | 0 };
            aptSites.push(site);
            aptSiteGrid.add(site, cx, cz, cx, cz);
            addObb(o);
            break;
          }
        }
      }
    }
  }

  // ── 구역은 로이에게 가까운 것부터 하나씩 계산한다(사무 건물 → 소규모 아파트 → 골목 → 섞는 사무 빌딩) ──
  // 서울 곳곳으로 구역이 늘어 한꺼번에 계산하면 첫 집이 뜰 때까지 폰에서 1분 가까이 걸린다. 다 된 구역의 칸부터 짓는다.
  const pendingZones = new Set([...officeZones, ...townZones]);
  let lastPos = null; // 로이 자리(raw)
  const boxDist = (b, x, z) => Math.hypot(Math.max(b[0] - x, 0, x - b[2]), Math.max(b[1] - z, 0, z - b[3]));
  function chunkWaiting(ci, cj) {
    const x0 = ci * CH - 90, z0 = cj * CH - 90, x1 = x0 + CH + 180, z1 = z0 + CH + 180;
    for (const zn of pendingZones) if (zn.box[0] < x1 && zn.box[2] > x0 && zn.box[1] < z1 && zn.box[3] > z0) return true;
    return false;
  }
  async function processZones() {
    const t0 = performance.now(), n = pendingZones.size;
    const FAR = 2500; // raw — 이보다 먼 구역은 가까이 갈 때 계산한다
    let done = 0;
    while (pendingZones.size) {
      let best = null, bd = Infinity;
      if (lastPos) for (const zn of pendingZones) { const d = boxDist(zn.box, lastPos[0], lastPos[1]) - (zn.id >= 5000 ? 0.5 : 0); if (d < bd) { bd = d; best = zn; } }
      if (!best || bd > FAR) { await new Promise((res) => setTimeout(res, 1000)); sliceT = performance.now(); continue; }
      const office = officeZones.includes(best);
      if (office) await placeOffices([{ zn: best, mix: null }]);
      else {
        await placeLowApts(best);
        await buildAlleys(best);
        if (best.offices) await placeOffices([{ zn: best, mix: OFFICE_MIX[best.offices] }]); // 골목 입구를 막지 않게 골목 뒤에
      }
      pendingZones.delete(best);
      if (++done === 1 || !pendingZones.size) console.info(`[cityFill] 구역 ${done}/${n} · 골목 ${alleys.length} · 소규모 아파트 ${aptSites.length} · 사무 건물 ${officeSites.length} (계산 ${fillBusy.toFixed(0)}ms, 지금까지 ${(performance.now() - t0).toFixed(0)}ms)`);
      await breathe();
    }
  }

  // 🌳 자리를 정해 둔 조경(경복궁 경내 등, garden: [x×10, z×10, 종류, 크기×100] 반복) — 칸마다 나눠 두었다가 숲 나무와 함께 그린다
  let gardenChunks = null;
  if (garden && garden.length) {
    const KIND = ["garden", "kpine", "shrub", "azalea"];
    gardenChunks = new Map();
    for (let i = 0; i + 3 < garden.length; i += 4) {
      if (garden[i + 2] < 2 && ((i / 4) * 7919) % 100 < 45) continue; // 큰 나무는 절반쯤만 — 전각이 잘 보이게
      const x = garden[i] / 10, z = garden[i + 1] / 10, key = Math.floor(x / CH) + "," + Math.floor(z / CH);
      if (!gardenChunks.has(key)) gardenChunks.set(key, []);
      gardenChunks.get(key).push({ x, z, kind: KIND[garden[i + 2]], s: garden[i + 3] / 100, rot: (i * 2.399) % 6.28, col: ((i * 7919) % 997) / 997 });
    }
  }

  // ── 메시 자원 ──
  const treeGeos = makeTreeGeos();
  const poleGeos = makePoleGeos();
  const trunkMat = new THREE.MeshStandardMaterial({ color: 0x66574a, roughness: 0.95 });
  const leafMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 });
  const poleMat = new THREE.MeshStandardMaterial({ color: 0xa3a39d, roughness: 0.85 });
  const wireMat = new THREE.LineBasicMaterial({ color: 0x1c1d20, transparent: true, opacity: 0.85 });
  const LEAF = {
    broad: [new THREE.Color(0x45733a), new THREE.Color(0x527f3e), new THREE.Color(0x3b6534), new THREE.Color(0x5f8742)],
    pine: [new THREE.Color(0x2c4f33), new THREE.Color(0x355a3a), new THREE.Color(0x29452d)],
    ginkgo: [new THREE.Color(0x6f9a3e), new THREE.Color(0x7aa344), new THREE.Color(0x86a84a)],
    plane: [new THREE.Color(0x4f7d3c), new THREE.Color(0x5a8a43), new THREE.Color(0x47713a)],
    garden: [new THREE.Color(0x4b7a3c), new THREE.Color(0x5a8a42), new THREE.Color(0x416b36), new THREE.Color(0x6a9448), new THREE.Color(0x537f3b)],
    kpine: [new THREE.Color(0x35593a), new THREE.Color(0x2e5034), new THREE.Color(0x3f6641)],
    shrub: [new THREE.Color(0x4d7a3f), new THREE.Color(0x5b8a45), new THREE.Color(0x416c38)],
    azalea: [new THREE.Color(0xc7638b), new THREE.Color(0xb9527c), new THREE.Color(0xd9809f)],
  };
  // 크기(raw m): 줄기 높이·굵기, 수관 지름·높이·중심 높이
  const SHAPE = {
    broad: { th: 3.2, tw: 1.25, cw: 7.0, ch: 5.6, cy: 6.0, geo: "broad" },
    pine: { th: 2.2, tw: 1.0, cw: 5.2, ch: 9.5, cy: 6.4, geo: "pine" },
    ginkgo: { th: 3.8, tw: 0.95, cw: 4.6, ch: 7.8, cy: 7.4, geo: "broadHi" },
    plane: { th: 3.4, tw: 1.25, cw: 6.8, ch: 5.6, cy: 6.8, geo: "broadHi" },
    garden: { th: 3.6, tw: 1.2, cw: 7.2, ch: 6.0, cy: 6.6, geo: "broadMid" },
    kpine: { th: 6.4, tw: 0.95, cw: 7.6, ch: 5.6, cy: 7.6, geo: "kpine" },
    shrub: { th: 0.5, tw: 0.7, cw: 3.0, ch: 2.3, cy: 0.9, geo: "shrub" },
    azalea: { th: 0.5, tw: 0.7, cw: 2.8, ch: 2.0, cy: 0.8, geo: "shrub" },
  };
  const carGeo = {}; // type → { geo, mat }
  function ensureCarGeo(type) {
    if (carGeo[type] !== undefined) return carGeo[type];
    const model = getCarModel ? getCarModel(type) : null;
    if (!model) return null;
    model.updateMatrixWorld(true);
    let found = null;
    model.traverse((o) => { if (!found && o.isMesh) found = o; });
    if (!found) { carGeo[type] = null; return null; }
    // 차 GLB는 CI가 int16으로 압축(KHR_mesh_quantization)해 둔다 — 그대로 행렬을 곱하면 값이 넘쳐 모양이 깨지니 실수로 바꾼 뒤 곱한다
    const geo = new THREE.BufferGeometry();
    const get = ["getX", "getY", "getZ", "getW"];
    for (const name of Object.keys(found.geometry.attributes)) {
      const a = found.geometry.attributes[name], k = a.itemSize, arr = new Float32Array(a.count * k);
      for (let i = 0; i < a.count; i++) for (let c = 0; c < k; c++) arr[i * k + c] = a[get[c]](i);
      geo.setAttribute(name, new THREE.BufferAttribute(arr, k));
    }
    if (found.geometry.index) geo.setIndex(new THREE.BufferAttribute(Uint32Array.from(found.geometry.index.array), 1));
    geo.applyMatrix4(found.matrixWorld);
    geo.computeBoundingSphere();
    const mat = found.material.clone();
    mat.color = new THREE.Color(0xffffff);
    carGeo[type] = { geo, mat };
    return carGeo[type];
  }

  const root = new THREE.Group();
  root.name = "CityFill";
  scene.add(root);
  const street = createStreetDetail({ root, worldScale: W, getTerrainY, timeListeners, getHour });
  let streetDirty = true, streetT = 0;
  // 캐릭터 둘레 R(raw) 안의 집과 큰길 쪽 골목 입구
  const nearHouses = [], nearMouths = [], nmTmp = [];
  function streetNear(px, pz, R) {
    nearHouses.length = 0;
    nearMouths.length = 0;
    for (const ch of live.values()) {
      if (!ch.houses) continue;
      const dx = Math.max(ch.ci * CH - px, 0, px - (ch.ci + 1) * CH), dz = Math.max(ch.cj * CH - pz, 0, pz - (ch.cj + 1) * CH);
      if (Math.hypot(dx, dz) > R) continue;
      for (const h of ch.houses) nearHouses.push(h);
    }
    alleyGrid.query(px, pz, R, nmTmp);
    const seen = new Set();
    for (const sg of nmTmp) {
      if (seen.has(sg.ai)) continue;
      seen.add(sg.ai);
      const a = alleys[sg.ai];
      if (a.level !== 1 || !markInfo(a).mouth) continue;
      const p = a.at(0);
      nearMouths.push({ x: p.x, z: p.z, ux: p.ux, uz: p.uz, w: a.w });
    }
    return { houses: nearHouses, mouths: nearMouths };
  }
  const tmpM = new THREE.Matrix4(), tmpQ = new THREE.Quaternion(), tmpV = new THREE.Vector3(), tmpS = new THREE.Vector3(), yAxis = new THREE.Vector3(0, 1, 0);
  const tmpC = new THREE.Color();
  function instanced(geo, mat, items, fill) {
    if (!items.length) return null;
    const m = new THREE.InstancedMesh(geo, mat, items.length);
    items.forEach((it, i) => fill(it, i, m));
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
    m.computeBoundingSphere();
    m.matrixAutoUpdate = false;
    return m;
  }
  const setTRS = (m, i, x, y, z, rot, sx, sy, sz) => {
    tmpQ.setFromAxisAngle(yAxis, rot);
    tmpM.compose(tmpV.set(x, y, z), tmpQ, tmpS.set(sx, sy, sz));
    m.setMatrixAt(i, tmpM);
  };

  // 골목 포장: 골목 전체를 같은 간격(약 3m)으로 잘라, 가운데가 이 칸에 든 토막만 띠로 잇는다
  // (이웃 칸과 경계 단면을 똑같이 계산하니 이음매가 없다). 무늬는 평면 좌표라 골목끼리 겹쳐도 티가 안 난다.
  const alleyMat = new THREE.MeshStandardMaterial({ map: makeAlleyTexture(), roughness: 0.96, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  const ALLEY_TILE = 11; // raw m — 무늬 한 장
  function alleyMesh(alist, x0, z0) {
    const pos = [], uv = [], idx = [];
    const tan = (a, d) => {
      const p0 = a.at(Math.max(0, d - 0.8)), p1 = a.at(Math.min(a.len, d + 0.8));
      const dx = p1.x - p0.x, dz = p1.z - p0.z, l = Math.hypot(dx, dz) || 1;
      return [dx / l, dz / l];
    };
    for (const a of alist) {
      const n = Math.max(1, Math.ceil(a.len / 3));
      const half = a.w * 0.5 + A_PAVE;
      const lift = (a.level === 1 ? 0.034 : 0.037) + (a.id % 5) * 0.0004;
      let prevIn = false;
      const row = (d) => {
        const p = a.at(d);
        const [tx, tz] = tan(a, d);
        const lx = -tz, lz = tx;
        for (const f of [1, 0, -1]) {
          const x = p.x + lx * half * f, z = p.z + lz * half * f;
          pos.push(x * W, getTerrainY(x * W, z * W) + lift, z * W);
          uv.push(x / ALLEY_TILE, z / ALLEY_TILE);
        }
      };
      for (let k = 0; k < n; k++) {
        const d0 = (a.len * k) / n, d1 = (a.len * (k + 1)) / n;
        const pm = a.at((d0 + d1) * 0.5);
        if (!(pm.x >= x0 && pm.x < x0 + CH && pm.z >= z0 && pm.z < z0 + CH)) { prevIn = false; continue; }
        if (!prevIn) row(d0);
        row(d1);
        const c = pos.length / 3 - 3, b = c - 3;
        idx.push(b, c, b + 1, b + 1, c, c + 1, b + 1, c + 1, b + 2, b + 2, c + 1, c + 2);
        prevIn = true;
      }
    }
    if (!idx.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.computeVertexNormals();
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, alleyMat);
    m.receiveShadow = true;
    m.matrixAutoUpdate = false;
    m.userData.ownGeo = true;
    return m;
  }

  // ── 골목 바닥 표시: 가장자리 노란 실선(주정차 금지)·정지선·"천천히"·맨홀·빗물받이·과속방지턱·땜질 자국,
  //    학교 앞 골목 입구는 빨간 보호구역 포장 + "어린이 보호구역". 칸마다 메시 하나(그림 한 장)로 모은다 ──
  const markMat = new THREE.MeshStandardMaterial({
    map: makeMarkAtlas(), vertexColors: true, transparent: true, depthWrite: false, roughness: 0.9,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  });
  const MARK_LIFT = 0.045;
  let markMs = 0; // 점검용: 바닥 표시를 만드는 데 쓴 시간 합
  const mTmp = [];
  function onOtherAlley(x, z, selfId, pad) {
    alleyGrid.query(x, z, 0, mTmp);
    for (const s of mTmp) {
      if (s.ai === selfId) continue;
      const c = s.w * 0.5 + A_PAVE + pad;
      if (segDist2(x, z, s.ax, s.az, s.bx, s.bz) < c * c) return true;
    }
    return false;
  }
  let schoolSegs = null;
  const alleyMarkInfo = new Map(); // 골목 id → { school, mouth(큰길 입구) } — 칸이 바뀌어도 같게
  function markInfo(a) {
    let inf = alleyMarkInfo.get(a.id);
    if (inf) return inf;
    if (!schoolSegs) schoolSegs = roadSegs.filter((sg) => sg.kind === "school");
    const p0 = a.at(0);
    const mouth = a.level === 1 ? roadHit(p0.x - p0.ux * 0.5, p0.z - p0.uz * 0.5, -1, 0.6) : null;
    let school = false;
    if (a.level === 1) {
      if (mouth && mouth.kind === "school") school = true;
      else for (const sg of schoolSegs) if (segDist2(p0.x, p0.z, sg.ax, sg.az, sg.bx, sg.bz) < 120 * 120) { school = true; break; }
    }
    inf = { school, mouth: !!mouth };
    alleyMarkInfo.set(a.id, inf);
    return inf;
  }
  function markMesh(alist, x0, z0) {
    const pos = [], uv = [], col = [], idx = [];
    const own = (x, z) => x >= x0 && x < x0 + CH && z >= z0 && z < z0 + CH;
    const R = (k) => { const r = MARK_RECT[k]; return [r[0] / 512, r[2] / 512, 1 - r[1] / 512, 1 - r[3] / 512]; }; // u0, u1, v앞, v뒤
    // 가운데 (cx,cz), 앞 방향 (fx,fz), 반길이 hl·반폭 hw(raw). 그림 위쪽 = 앞, 왼쪽 = 앞을 볼 때 왼쪽
    const quad = (cx, cz, fx, fz, hl, hw, k, tint = 1, hump = 0, lift = MARK_LIFT) => {
      const [u0, u1, vF, vB] = R(k);
      const rx = -fz, rz = fx;
      const rows = hump ? [0, 0.5, 1] : [0, 1];
      const base = pos.length / 3;
      for (const t of rows) {
        const al = -hl + 2 * hl * t, h = hump && t === 0.5 ? hump : 0;
        for (const sg of [-1, 1]) {
          const x = cx + fx * al + rx * hw * sg, z = cz + fz * al + rz * hw * sg;
          pos.push(x * W, getTerrainY(x * W, z * W) + lift + h, z * W);
          uv.push(sg < 0 ? u0 : u1, vB + (vF - vB) * t);
          col.push(tint, tint, tint);
        }
      }
      for (let q = 0; q < rows.length - 1; q++) {
        const b = base + q * 2;
        idx.push(b, b + 1, b + 3, b, b + 3, b + 2);
      }
    };
    const tanAt = (a, d) => {
      const p0 = a.at(Math.max(0, d - 0.8)), p1 = a.at(Math.min(a.len, d + 0.8));
      const dx = p1.x - p0.x, dz = p1.z - p0.z, l = Math.hypot(dx, dz) || 1;
      return [dx / l, dz / l];
    };
    // 골목을 따라가는 띠 한 토막(d0~d1, 가운데선에서 off만큼 옆, 반폭 hw)
    const strip = (a, d0, d1, off, hw, k, tint = 1) => {
      const [u0, u1, vF, vB] = R(k);
      const base = pos.length / 3;
      for (const [d, v] of [[d0, vB], [d1, vF]]) {
        const p = a.at(d);
        const [tx, tz] = tanAt(a, d);
        const rx = -tz, rz = tx;
        for (const sg of [-1, 1]) {
          const o = off + hw * sg;
          const x = p.x + rx * o, z = p.z + rz * o;
          pos.push(x * W, getTerrainY(x * W, z * W) + MARK_LIFT, z * W);
          uv.push(sg < 0 ? u0 : u1, v);
          col.push(tint, tint, tint);
        }
      }
      idx.push(base, base + 1, base + 3, base, base + 3, base + 2);
    };
    const sideOf = (a, d, off) => {
      const p = a.at(d);
      const [tx, tz] = tanAt(a, d);
      return [p.x - tz * off, p.z + tx * off, tx, tz];
    };
    let n = 0;
    for (const a of alist) {
      const r = rngFrom(a.key, 7, 3131);
      const inf = markInfo(a);
      const pw = a.w * 0.5 + A_PAVE - 0.1;
      // 빨간 보호구역 포장(입구~26m) + 글씨
      if (inf.school) {
        const L = Math.min(26, a.len - 2);
        const m = Math.max(1, Math.ceil(L / 3));
        for (let k = 0; k < m; k++) {
          const d0 = 0.4 + ((L - 0.4) * k) / m, d1 = 0.4 + ((L - 0.4) * (k + 1)) / m;
          const pm = a.at((d0 + d1) * 0.5);
          if (own(pm.x, pm.z)) { strip(a, d0, d1, 0, pw, "red"); n++; }
        }
        const pt = a.at(Math.min(10, L * 0.45));
        if (own(pt.x, pt.z)) {
          const [tx, tz] = tanAt(a, Math.min(10, L * 0.45));
          const hw = Math.min(a.w * 0.42, 1.8);
          quad(pt.x, pt.z, tx, tz, hw * 1.35, hw, "school", 1, 0, MARK_LIFT + 0.002);
          n++;
        }
      }
      // 큰길 입구: 흰 정지선 + "천천히"(골목에서 큰길로 나가는 차가 보게)
      if (inf.mouth && !inf.school) {
        const p = a.at(1.6);
        if (own(p.x, p.z)) {
          const [tx, tz] = tanAt(a, 1.6);
          quad(p.x, p.z, tx, tz, 0.2, a.w * 0.5 - 0.2, "white");
          n++;
        }
        if (r() < 0.6 && a.len > 24) {
          const q = a.at(6.5);
          if (own(q.x, q.z)) {
            const [tx, tz] = tanAt(a, 6.5);
            const hw = Math.min(a.w * 0.4, 1.6);
            quad(q.x, q.z, -tx, -tz, hw * 1.05, hw, "slow");
            n++;
          }
        }
      }
      // 가장자리 노란 실선(주정차 금지) — 다른 골목·큰길과 만나는 곳은 끊는다
      if ((a.level === 1 || r() < 0.45) && a.w >= 4.3) {
        const off = a.w * 0.5 - 0.32;
        const m = Math.max(1, Math.ceil(a.len / 1.5));
        for (const sg of [-1, 1]) {
          for (let k = 0; k < m; k++) {
            const d0 = (a.len * k) / m, d1 = (a.len * (k + 1)) / m;
            const dm = (d0 + d1) * 0.5;
            if (dm < 2.2 || (a.joined && dm > a.len - 2)) continue;
            const [x, z] = sideOf(a, dm, off * sg);
            if (!own(x, z)) continue;
            if (onOtherAlley(x, z, a.id, 0.3) || roadHit(x, z, -1, 0.3)) continue;
            strip(a, d0, d1, off * sg, 0.075, "yellow", 0.9 + ((k * 7 + a.id) % 5) * 0.03);
            n++;
          }
        }
      }
      // 과속방지턱(큰길에서 들어와 14~20m)
      if (a.level === 1 && a.len > 45 && r() < 0.6) {
        const d = 14 + r() * 6;
        const p = a.at(d);
        if (own(p.x, p.z) && !onOtherAlley(p.x, p.z, a.id, 1)) {
          const [tx, tz] = tanAt(a, d);
          quad(p.x, p.z, tx, tz, 0.8, a.w * 0.5 - 0.05, "bump", 1, 0.016);
          n++;
        }
      }
      // 맨홀(가운데 근처)
      for (let d = 8 + r() * 14; d < a.len - 4; d += 22 + r() * 26) {
        const [x, z, tx, tz] = sideOf(a, d, (r() - 0.5) * a.w * 0.35);
        if (!own(x, z)) continue;
        quad(x, z, tx, tz, 0.36, 0.36, "manhole", 0.9 + r() * 0.2);
        n++;
      }
      // 빗물받이(가장자리)
      for (let d = 5 + r() * 10, sg = r() < 0.5 ? 1 : -1; d < a.len - 3; d += 16 + r() * 20, sg = -sg) {
        const [x, z, tx, tz] = sideOf(a, d, (a.w * 0.5 - 0.3) * sg);
        if (!own(x, z) || onOtherAlley(x, z, a.id, 0.2)) continue;
        quad(x, z, tx, tz, 0.45, 0.2, "grate");
        n++;
      }
      // 아스팔트 땜질 자국 + 가끔 길게 판 배관 공사 자국
      const np = Math.floor((a.len / 40) * (0.4 + r()));
      for (let k = 0; k < np; k++) {
        const d = 3 + r() * (a.len - 6);
        const [x, z, tx, tz] = sideOf(a, d, (r() - 0.5) * a.w * 0.5);
        if (!own(x, z)) continue;
        const yaw = (r() - 0.5) * 0.25, c = Math.cos(yaw), s = Math.sin(yaw);
        quad(x, z, tx * c - tz * s, tx * s + tz * c, 0.6 + r() * 1.2, 0.4 + r() * Math.min(0.7, a.w * 0.25), "patch", 0.8 + r() * 0.35);
        n++;
      }
      if (r() < 0.35 && a.len > 20) {
        const hl = 3 + r() * 4, d = hl + 1 + r() * Math.max(0, a.len - 2 * hl - 2);
        const [x, z, tx, tz] = sideOf(a, d, (r() - 0.5) * a.w * 0.45);
        if (own(x, z)) { quad(x, z, tx, tz, hl, 0.3 + r() * 0.15, "patch", 0.75 + r() * 0.2); n++; }
      }
    }
    if (!idx.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, markMat);
    m.receiveShadow = true;
    m.renderOrder = 1;
    m.matrixAutoUpdate = false;
    m.userData.ownGeo = true;
    m.userData.marks = n;
    return m;
  }

  // 주택가 바닥: 위성사진에 찍힌 옥상(초록 방수페인트)·마당 무늬가 3D 집 사이 땅에 그대로 보이면 어색해서
  // 저층 주택가 마스크 칸 위에 콘크리트 바닥을 한 겹 깐다. 마스크 가장자리는 한 칸에 걸쳐 흐리게 사라진다.
  // 칸(약 7.6m)을 2×2로 나눠 지형을 따라가고, 도로·보도·골목·집이 모두 그 위에 그려진다.
  const groundMat = new THREE.MeshStandardMaterial({
    map: alleyMat.map, color: 0xd6d8da, roughness: 0.97, vertexColors: true, transparent: true, depthWrite: false,
    polygonOffset: true, polygonOffsetFactor: -0.5, polygonOffsetUnits: -0.5,
  });
  const GROUND_LIFT = 0.022;
  function inPlace(x, z) {
    obbGrid.query(x, z, 0, tmp);
    for (const o of tmp) {
      if (!o.place) continue;
      const dx = x - o.cx, dz = z - o.cz;
      if (Math.abs(dx * o.c - dz * o.s) <= o.hw && Math.abs(dx * o.s + dz * o.c) <= o.hd) return true;
    }
    return false;
  }
  function groundMesh(ci, cj) {
    const x0 = ci * CH, z0 = cj * CH, x1 = x0 + CH, z1 = z0 + CH;
    let c0 = Infinity, c1 = -Infinity, r0 = Infinity, r1 = -Infinity;
    for (const [x, z] of [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]) {
      const [c, r] = landuse.toCell(x, z);
      c0 = Math.min(c0, c); c1 = Math.max(c1, c); r0 = Math.min(r0, r); r1 = Math.max(r1, r);
    }
    c0 = Math.floor(c0) - 2; c1 = Math.ceil(c1) + 2; r0 = Math.floor(r0) - 2; r1 = Math.ceil(r1) + 2;
    const NC = c1 - c0 + 1, NR = r1 - r0 + 1;
    // 칸마다 덮을지(저층 + 막힌 곳·장소 마당 아님) — 이웃 칸까지 같은 규칙이라 칸 경계에서 이어진다
    const cov = new Uint8Array(NC * NR);
    let any = false;
    for (let r = 0; r < NR; r++) {
      for (let c = 0; c < NC; c++) {
        const lu = landuse.at(c0 + c, r0 + r);
        if (lu !== LOWRISE && lu !== OFFICE) continue;
        const [x, z] = landuse.toRaw(c0 + c + 0.5, r0 + r + 0.5);
        if (!isFree(x, z) || inPlace(x, z) || noFillAt(x, z) === 2) continue;
        cov[r * NC + c] = 1;
        any = true;
      }
    }
    if (!any) return null;
    const covAt = (c, r) => (c < 0 || r < 0 || c >= NC || r >= NR ? 0 : cov[r * NC + c]);
    // 꼭짓점(칸 모서리) 진하기: 둘레 네 칸 평균을 0.5~1 → 0~1로
    const alphaAt = (c, r) => {
      const v = (covAt(c - 1, r - 1) + covAt(c, r - 1) + covAt(c - 1, r) + covAt(c, r)) * 0.25;
      return v <= 0.5 ? 0 : (v - 0.5) * 2;
    };
    const pos = [], col = [], uv = [], idx = [];
    const yCache = new Map();
    for (let r = 1; r < NR - 1; r++) {
      for (let c = 1; c < NC - 1; c++) {
        if (!cov[r * NC + c]) continue;
        const [cx, cz] = landuse.toRaw(c0 + c + 0.5, r0 + r + 0.5);
        if (cx < x0 || cx >= x1 || cz < z0 || cz >= z1) continue; // 가운데가 이 칸에 든 것만
        const a00 = alphaAt(c, r), a10 = alphaAt(c + 1, r), a01 = alphaAt(c, r + 1), a11 = alphaAt(c + 1, r + 1);
        if (a00 + a10 + a01 + a11 === 0) continue;
        const base = pos.length / 3;
        for (let j = 0; j <= 2; j++) {
          for (let i = 0; i <= 2; i++) {
            const fu = i * 0.5, fv = j * 0.5;
            const [x, z] = landuse.toRaw(c0 + c + fu, r0 + r + fv);
            const key = (c * 2 + i) * 100003 + (r * 2 + j);
            let y = yCache.get(key);
            if (y === undefined) { y = getTerrainY(x * W, z * W) + GROUND_LIFT; yCache.set(key, y); }
            pos.push(x * W, y, z * W);
            uv.push(x / ALLEY_TILE, z / ALLEY_TILE);
            const a = (a00 * (1 - fu) + a10 * fu) * (1 - fv) + (a01 * (1 - fu) + a11 * fu) * fv;
            col.push(1, 1, 1, a);
          }
        }
        for (let j = 0; j < 2; j++) {
          for (let i = 0; i < 2; i++) {
            const a = base + j * 3 + i, b = a + 1, d = a + 3, e = d + 1;
            idx.push(a, d, b, b, d, e);
          }
        }
      }
    }
    if (!idx.length) return null;
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 4));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.computeVertexNormals();
    g.computeBoundingSphere();
    const m = new THREE.Mesh(g, groundMat);
    m.receiveShadow = true;
    m.matrixAutoUpdate = false;
    m.userData.ownGeo = true;
    return m;
  }

  function buildCars(ch) {
    if (!ch.carItems.length || ch.carsBuilt) return;
    const byType = new Map();
    for (const c of ch.carItems) {
      if (!byType.has(c.type)) byType.set(c.type, []);
      byType.get(c.type).push(c);
    }
    for (const [type, list] of byType) {
      if (!ensureCarGeo(type)) return; // 아직 차 모델 로드 전 — 다음에 다시
    }
    for (const [type, list] of byType) {
      const cg = carGeo[type];
      const m = instanced(cg.geo, cg.mat, list, (c, i, mm) => {
        const y = c.y != null ? c.y : getTerrainY(c.x * W, c.z * W) + 0.05 * W;
        setTRS(mm, i, c.x * W, y, c.z * W, c.rot, W, W, W);
        mm.setColorAt(i, tmpC.setHex(c.col));
      });
      if (m) { m.castShadow = false; ch.group.add(m); ch.meshes.push(m); ch.carMeshes.push(m); }
    }
    ch.carsBuilt = true;
  }

  const aptTmp = [];
  // 한 칸을 여러 프레임에 나눠 만든다(yield마다 쉬어 갈 수 있다) — 다 되면 한꺼번에 장면에 붙인다
  function* buildChunk(ci, cj) {
    const ch = { ci, cj, key: ci * 100003 + cj, group: new THREE.Group(), meshes: [], houseHandle: null, carItems: [], carsBuilt: false, trunks: null, carMeshes: [] };
    ch.cx = (ci + 0.5) * CH * W;
    ch.cz = (cj + 0.5) * CH * W;
    ch.r = CH * 0.7072 * W;
    // 이 칸에 걸친 도로
    const segsInChunk = [];
    const seen = new Set();
    roadGrid.query((ci + 0.5) * CH, (cj + 0.5) * CH, CH * 0.5 + 10, tmp);
    for (const s of tmp) if (!seen.has(s.ri)) { seen.add(s.ri); segsInChunk.push(roads[s.ri]); }

    // 집
    const houses = housesForChunk(ci, cj);
    ch.houses = houses;
    yield;
    if (houses.length) {
      ch.houseHandle = bgHouses.placeHouses(houses.map((h) => [h.t, h.x, h.z, (h.rot * 180) / Math.PI, h.sx, h.sy, h.sz, h.tint, h.wy]));
      // 필로티 빌라 1층 주차장에 차 1~2대
      for (const h of houses) {
        if (h.t < 100) continue;
        const r = rngFrom(Math.round(h.x * 3), Math.round(h.z * 3), 55);
        const n = r() < 0.25 ? 0 : r() < 0.55 ? 1 : 2;
        const c = Math.cos(h.rot), s = Math.sin(h.rot);
        for (let k = 0; k < n; k++) {
          const lx = (k === 0 ? 1.35 : 4.05) * h.sx, lz = 0.7 * h.sz;
          ch.carItems.push({ x: h.x + lx * c + lz * s, z: h.z - lx * s + lz * c, y: h.wy + 0.02 * W, rot: h.rot + (r() < 0.8 ? 0 : Math.PI), type: CAR_TYPES[Math.floor(r() * 4)], col: pickW(r(), CAR_COLORS) });
        }
      }
    }
    yield;
    // 사무 건물(칸 안 전부를 한 메시로)
    addOffices(ch);
    yield;
    // 5층 소규모 아파트 + 앞마당 주차
    const apts = [];
    aptSiteGrid.query((ci + 0.5) * CH, (cj + 0.5) * CH, 0, aptTmp);
    for (const st of aptTmp) apts.push(st);
    const kit = apts.length && getAptKit ? getAptKit() : null;
    if (kit) {
      const pals = [kit.palettes.classic, kit.palettes.classic, kit.palettes.warm, kit.palettes.mint];
      for (const k of [1, 2]) {
        const list = apts.filter((a) => a.k === k);
        const m = instanced(kit.geos[k], kit.mat, list, (a, i, mm) => {
          const y = getTerrainY(a.x * W, a.z * W) + 0.25 * W;
          setTRS(mm, i, a.x * W, y, a.z * W, a.rot, W, W, W);
          const pal = pals[Math.floor(a.col * pals.length)];
          mm.setColorAt(i, tmpC.setHex(pal[Math.floor(((a.col * 97) % 1) * pal.length)]));
        });
        if (m) { m.castShadow = true; m.receiveShadow = true; ch.group.add(m); ch.meshes.push(m); }
      }
      for (const a of apts) {
        const r = rngFrom(a.seed, 3, 77);
        const c = Math.cos(a.rot), s = Math.sin(a.rot);
        const lz = a.d * 0.5 + 3.3; // 건물 앞 주차열(차 머리를 건물 쪽으로)
        for (let lx = -a.w * 0.5 + 2.2; lx <= a.w * 0.5 - 2.2; lx += 2.7) {
          const skip = r() < 0.35, flip = r() < 0.75 ? Math.PI : 0, type = CAR_TYPES[Math.floor(r() * 4)], col = pickW(r(), CAR_COLORS);
          if (skip) continue;
          ch.carItems.push({ x: a.x + lx * c + lz * s, z: a.z - lx * s + lz * c, rot: a.rot + flip, type, col, apt: true });
        }
      }
    }
    yield;
    // 나무
    const trees = [];
    forestForChunk(ci, cj, trees);
    streetTreesForChunk(ci, cj, trees, segsInChunk);
    if (gardenChunks) for (const t of gardenChunks.get(ci + "," + cj) || []) trees.push(t);
    if (trees.length) {
      const ys = trees.map((t) => getTerrainY(t.x * W, t.z * W));
      const trunks = instanced(treeGeos.trunk, trunkMat, trees, (t, i, m) => {
        const S = SHAPE[t.kind];
        setTRS(m, i, t.x * W, ys[i] - 0.3 * W, t.z * W, t.rot, S.tw * t.s * W, (S.th + 0.6) * t.s * W, S.tw * t.s * W);
      });
      ch.group.add(trunks); ch.meshes.push(trunks); ch.trunks = trunks;
      for (const g of ["broad", "broadHi", "pine", "kpine", "shrub", "broadMid"]) {
        const list = [], idx = [];
        trees.forEach((t, i) => { if (SHAPE[t.kind].geo === g) { list.push(t); idx.push(i); } });
        const m = instanced(treeGeos[g], leafMat, list, (t, k, mm) => {
          const S = SHAPE[t.kind];
          setTRS(mm, k, t.x * W, ys[idx[k]] + S.cy * t.s * W, t.z * W, t.rot, S.cw * t.s * W, S.ch * t.s * W, S.cw * t.s * W);
          const pal = LEAF[t.kind];
          mm.setColorAt(k, pal[Math.floor(t.col * pal.length)]);
        });
        if (m) { if (g !== "shrub") m.userData.noCollide = true; ch.group.add(m); ch.meshes.push(m); } // 머리 위 잎은 안 막는다
      }
    }
    yield;
    // 전봇대·전선·골목 주차
    const poles = [], wires = [];
    // 골목길 포장 + 골목 전봇대·주차
    const alleysInChunk = [];
    {
      const ids = new Set();
      alleyGrid.query((ci + 0.5) * CH, (cj + 0.5) * CH, CH * 0.5 + 4, aTmp);
      for (const sg of aTmp) ids.add(sg.ai);
      for (const id of [...ids].sort((a, b) => a - b)) alleysInChunk.push(alleys[id]);
    }
    const am = alleyMesh(alleysInChunk, ci * CH, cj * CH);
    if (am) { am.userData.flat = true; ch.group.add(am); ch.meshes.push(am); }
    yield;
    const tMk = performance.now();
    const mk = markMesh(alleysInChunk, ci * CH, cj * CH);
    markMs += performance.now() - tMk;
    if (mk) { mk.userData.flat = true; ch.group.add(mk); ch.meshes.push(mk); }
    yield;
    const gm = groundMesh(ci, cj);
    if (gm) { gm.userData.flat = true; ch.group.add(gm); ch.meshes.push(gm); }
    yield;
    polesForChunk(ci, cj, poles, wires, ch.carItems, segsInChunk, alleysInChunk);
    for (const kind of ["plain", "trans"]) {
      const list = poles.filter((p) => (kind === "trans") === p.trans);
      const m = instanced(poleGeos[kind], poleMat, list, (p, i, mm) => {
        const y = getTerrainY(p.x * W, p.z * W);
        setTRS(mm, i, p.x * W, y - 0.4 * W, p.z * W, p.rot, W, W, W);
      });
      if (m) { ch.group.add(m); ch.meshes.push(m); }
    }
    if (wires.length) {
      const SEG = 6;
      const arr = new Float32Array(wires.length * SEG * 6);
      let o = 0;
      for (const w of wires) {
        const ya = getTerrainY(w.ax * W, w.az * W) - 0.4 * W + w.ay * W;
        const yb = getTerrainY(w.bx * W, w.bz * W) - 0.4 * W + w.by * W;
        let px = w.ax * W, py = ya, pz = w.az * W;
        for (let k = 1; k <= SEG; k++) {
          const t = k / SEG;
          const x = (w.ax + (w.bx - w.ax) * t) * W, z = (w.az + (w.bz - w.az) * t) * W;
          const y = ya + (yb - ya) * t - 4 * w.sag * W * t * (1 - t);
          arr[o++] = px; arr[o++] = py; arr[o++] = pz; arr[o++] = x; arr[o++] = y; arr[o++] = z;
          px = x; py = y; pz = z;
        }
      }
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(arr, 3));
      g.computeBoundingSphere();
      const lines = new THREE.LineSegments(g, wireMat);
      lines.matrixAutoUpdate = false;
      ch.group.add(lines); ch.meshes.push(lines); ch.wires = lines;
    }
    yield;
    buildCars(ch);
    ch.group.matrixAutoUpdate = false;
    root.add(ch.group);
    ch.counts = { houses: houses.length, apts: apts.length, trees: trees.length, poles: poles.length, cars: ch.carItems.length, alleys: alleysInChunk.length, marks: mk ? mk.userData.marks : 0 };
    // 점검용 표본(상가·전주·골목 차 위치 하나씩)
    const com = houses.find((h) => h.t >= 9 && h.t <= 11), pole = poles.find((p) => p.trans) || poles[0], car = ch.carItems.find((c) => c.y == null && !c.apt);
    const al = alleysInChunk.find((q) => q.level === 1 && q.len > 60);
    const ap = al && al.at(al.len * 0.35);
    const sa = alleysInChunk.find((q) => alleyMarkInfo.get(q.id)?.school), ma = alleysInChunk.find((q) => alleyMarkInfo.get(q.id)?.mouth && !alleyMarkInfo.get(q.id)?.school && q.len > 40);
    const sp = sa && sa.at(Math.min(18, sa.len - 1)), mp = ma && ma.at(14);
    const vl = houses.find((h) => h.t >= 100 && h.t < 104);
    ch.sample = { apt: apts[0] && [apts[0].x, apts[0].z, apts[0].rot], com: com && [com.x, com.z, com.rot], pole: pole && [pole.x, pole.z, pole.rot], car: car && [car.x, car.z, car.rot], alley: ap && [ap.x, ap.z, Math.atan2(ap.ux, ap.uz)], school: sp && [sp.x, sp.z, Math.atan2(sp.ux, sp.uz)], mouth: mp && [mp.x, mp.z, Math.atan2(mp.ux, mp.uz)], villa: vl && [vl.x, vl.z, vl.rot] };
    return ch;
  }

  // 층수 맞춘 모델(종류·층수마다 한 번 만들어 둔다 — office_types.js officeFloorVariant)
  const offVar = new Map();
  function officeVariant(t, n) {
    const key = t * 100 + n;
    let v = offVar.get(key);
    if (!v) {
      const g = officeKit.geos[t];
      v = officeFloorVariant(OFFICE_TYPES[t], g.attributes.position.array, g.attributes.normal.array, g.attributes.uv.array, g.index.array, n);
      offVar.set(key, v);
    }
    return v;
  }
  // 칸 안 사무 건물을 한 지오메트리로 합친다(정면 가운데 땅 높이에 세움)
  const offTmp = [];
  function addOffices(ch) {
    if (!officeKit || ch.officesDone) return;
    ch.officesDone = true;
    officeSiteGrid.query((ch.ci + 0.5) * CH, (ch.cj + 0.5) * CH, 0, offTmp);
    const list = offTmp.filter((s) => officeKit.geos[s.t]);
    ch.counts && (ch.counts.offices = list.length);
    ch.officeCount = list.length;
    if (!list.length) return;
    let nv = 0, ni = 0;
    for (const s of list) { const v = officeVariant(s.t, s.n); nv += v.n; ni += v.I.length; }
    const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), idx = new Uint32Array(ni);
    let vo = 0, io = 0;
    for (const s of list) {
      const { P, N, UV: UVa, I, n } = officeVariant(s.t, s.n);
      const c = Math.cos(s.rot), sn = Math.sin(s.rot);
      const y0 = getTerrainY(s.fx * W, s.fz * W);
      for (let i = 0; i < n; i++) {
        const lx = P[i * 3] * s.sx, ly = P[i * 3 + 1], lz = P[i * 3 + 2] * s.sz, o = (vo + i) * 3;
        pos[o] = (s.x + lx * c + lz * sn) * W; pos[o + 1] = y0 + ly * W; pos[o + 2] = (s.z - lx * sn + lz * c) * W;
        const ax = N[i * 3], az = N[i * 3 + 2];
        nor[o] = ax * c + az * sn; nor[o + 1] = N[i * 3 + 1]; nor[o + 2] = -ax * sn + az * c;
        uv[(vo + i) * 2] = UVa[i * 2]; uv[(vo + i) * 2 + 1] = UVa[i * 2 + 1];
      }
      for (let k = 0; k < I.length; k++) idx[io + k] = I[k] + vo;
      vo += n; io += I.length;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    geo.setAttribute("normal", new THREE.BufferAttribute(nor, 3));
    geo.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
    geo.setIndex(new THREE.BufferAttribute(idx, 1));
    geo.computeBoundingSphere();
    const m = new THREE.Mesh(geo, officeKit.mat);
    m.name = "offices";
    m.castShadow = true;
    m.receiveShadow = true;
    m.userData.ownGeo = true;
    ch.group.add(m);
    ch.meshes.push(m);
  }

  function disposeChunk(ch) {
    if (ch.houseHandle) bgHouses.removeHouses(ch.houseHandle);
    root.remove(ch.group);
    for (const m of ch.meshes) {
      if (m.isInstancedMesh) m.dispose();
      else if (m.isLineSegments || m.userData.ownGeo) m.geometry.dispose();
    }
  }

  // ── 칸 관리: 캐릭터 둘레 칸을 하나씩(프레임당 시간 예산 안에서) 만든다 ──
  const live = new Map();
  let building = null; // { i, j, gen } 만드는 중인 칸
  if ((officeZones.length || officeMixZones.length) && officeKitP) {
    Promise.resolve(officeKitP).then((kit) => {
      if (!kit) return;
      officeKit = kit;
      for (const ch of live.values()) addOffices(ch);
    });
  }
  let range = viewRange; // 월드 단위
  let enabled = true;

  // ── 먼 동네 실루엣 ──
  // 집은 보기 거리 안 칸만 짓는다 → 그 너머가 빈 초록 땅이라 서울 같지 않았다. 주택가·사무 구역 칸이면 안개에 묻힐 때까지
  // 창문 무늬만 있는 상자를 세운다. 전부 한 InstancedMesh라 그리기 명령 1번, 상자 하나가 삼각형 10개다.
  const FAR_R = 1150, FAR_STEP = 23, FAR_MAX = 7000; // raw m, 상자 개수 상한
  const farCells = new Map(); // 칸 → Float32Array(상자마다 x, y, z, 폭, 높이, 깊이, 방향, 색 번호)
  const FAR_COL = [0xd9d2c3, 0xcfc9bd, 0xb98a73, 0xa8a49c, 0xe2ddd2, 0x9c5f4c, 0xc4bba8, 0xb7bcc0].map((c) => new THREE.Color(c));
  let farMesh = null, farSig = "", farT = 0;
  function makeFarMesh() {
    const c = document.createElement("canvas");
    c.width = c.height = 64;
    const g = c.getContext("2d");
    g.fillStyle = "#ffffff"; g.fillRect(0, 0, 64, 64);
    g.fillStyle = "#6d7b88";
    for (let r = 0; r < 4; r++) for (let q = 0; q < 4; q++) g.fillRect(4 + q * 15, 6 + r * 14, 9, 7);
    const map = new THREE.CanvasTexture(c);
    map.colorSpace = THREE.SRGBColorSpace;
    const box = new THREE.BoxGeometry(1, 1, 1);
    box.translate(0, 0.5, 0);
    // 바닥면은 빼고, 옥상은 창문 없는 자리 + 서울 주택가다운 초록 방수 페인트 빛
    const idx = [...box.index.array], keep = [];
    box.groups.forEach((gr, i) => { if (i !== 3) keep.push(...idx.slice(gr.start, gr.start + gr.count)); });
    box.setIndex(keep); box.clearGroups();
    const col = new Float32Array(24 * 3).fill(1), uv = box.attributes.uv;
    for (let i = 8; i < 12; i++) { col[i * 3] = 0.55; col[i * 3 + 1] = 0.82; col[i * 3 + 2] = 0.62; uv.setXY(i, 0.01, 0.99); }
    box.setAttribute("color", new THREE.BufferAttribute(col, 3));
    const m = new THREE.InstancedMesh(box, new THREE.MeshLambertMaterial({ map, vertexColors: true }), FAR_MAX);
    m.setColorAt(0, FAR_COL[0]);
    m.name = "farCity"; m.count = 0; m.frustumCulled = false; m.matrixAutoUpdate = false; m.castShadow = m.receiveShadow = false;
    m.userData.noCollide = true;
    root.add(m);
    return m;
  }
  function farCell(ci, cj) {
    const out = [];
    for (let a = 0; a < CH / FAR_STEP - 0.01; a++) for (let b = 0; b < CH / FAR_STEP - 0.01; b++) {
      const r = rngFrom(ci * 64 + a, cj * 64 + b, 3307);
      const x = ci * CH + (a + 0.5) * FAR_STEP + (r() - 0.5) * 6, z = cj * CH + (b + 0.5) * FAR_STEP + (r() - 0.5) * 6;
      const lu = landuse(x, z);
      if (lu !== LOWRISE && lu !== OFFICE) continue;
      if (r() < 0.1 || !isFree(x, z) || nearRoad(x, z) || noFillAt(x, z)) continue;
      const w = 12 + r() * 7, d = 10 + r() * 6;
      if (obbBlocked(makeObb(x, z, w * 0.5, d * 0.5, 0))) continue;
      const nr = nearestRoad(x, z, 90), rot = nr ? Math.atan2(nr.tx, nr.tz) : hash3(ci, cj, 9) * 3.1;
      const h = lu === OFFICE ? 18 + Math.pow(r(), 1.6) * 45 : 8.5 + r() * 8.5;
      out.push(x, getTerrainY(x * W, z * W) / W - 1.5, z, lu === OFFICE ? w * 1.25 : w, h + 1.5, lu === OFFICE ? d * 1.3 : d, rot, Math.floor(r() * FAR_COL.length));
    }
    return new Float32Array(out);
  }
  function updateFar(px, pz) {
    const now = performance.now();
    if (now - farT < 250) return;
    farT = now;
    const k = Math.ceil(FAR_R / CH), pci = Math.floor(px / CH), pcj = Math.floor(pz / CH), list = [];
    let left = 3; // 한 번에 새 칸 세 개까지만 계산
    for (let i = pci - k; i <= pci + k; i++) for (let j = pcj - k; j <= pcj + k; j++) {
      const d = Math.hypot((i + 0.5) * CH - px, (j + 0.5) * CH - pz);
      if (d > FAR_R + CH * 0.5) continue;
      const key = i * 100003 + j;
      if (live.get(key)?.group.visible) continue;
      // 바로 곁 칸은 진짜 집이 지어질 때까지 비워 둔다(상자 속에 서 있지 않게)
      if (Math.hypot(Math.max(i * CH - px, 0, px - (i + 1) * CH), Math.max(j * CH - pz, 0, pz - (j + 1) * CH)) < 25) continue;
      list.push([d, key, i, j]);
    }
    list.sort((a, b) => a[0] - b[0]);
    let sig = "";
    const use = [];
    for (const [, key, i, j] of list) {
      let c = farCells.get(key);
      if (!c) { if (left <= 0) continue; left--; farCells.set(key, (c = farCell(i, j))); }
      if (c.length) { use.push(c); sig += key + ","; }
    }
    if (farCells.size > 400) for (const key of farCells.keys()) { if (farCells.size <= 250) break; if (!list.some((l) => l[1] === key)) farCells.delete(key); }
    if (sig === farSig) return;
    farSig = sig;
    farMesh ||= makeFarMesh();
    let n = 0;
    for (const c of use) for (let i = 0; i < c.length && n < FAR_MAX; i += 8, n++) {
      setTRS(farMesh, n, c[i] * W, c[i + 1] * W, c[i + 2] * W, c[i + 6], c[i + 3] * W, c[i + 4] * W, c[i + 5] * W);
      farMesh.setColorAt(n, FAR_COL[c[i + 7]]);
    }
    farMesh.count = n;
    farMesh.instanceMatrix.needsUpdate = true;
    farMesh.instanceColor.needsUpdate = true;
  }
  function update(pos) {
    if (!pos) return;
    const px = pos.x / W, pz = pos.z / W; // raw
    lastPos = [px, pz];
    const loadR = range / W + 40, dropR = loadR + 160;
    const pci = Math.floor(px / CH), pcj = Math.floor(pz / CH);
    const k = Math.ceil(loadR / CH) + 1;
    const want = [];
    for (let i = pci - k; i <= pci + k; i++) {
      for (let j = pcj - k; j <= pcj + k; j++) {
        const dx = Math.max(i * CH - px, 0, px - (i + 1) * CH), dz = Math.max(j * CH - pz, 0, pz - (j + 1) * CH);
        const d = Math.hypot(dx, dz);
        if (d < loadR && !live.has(i * 100003 + j) && !(pendingZones.size && chunkWaiting(i, j))) want.push([d, i, j]);
      }
    }
    want.sort((a, b) => a[0] - b[0]);
    const t0 = performance.now();
    // 만들기 시작한 칸은 끝까지 만든다(멀어졌으면 다음에 치운다)
    for (const [, i, j] of !enabled ? [] : building ? [[0, building.i, building.j], ...want] : want) {
      if (live.has(i * 100003 + j)) continue;
      building ||= { i, j, gen: buildChunk(i, j) };
      let r;
      do r = building.gen.next(); while (!r.done && performance.now() - t0 < 4);
      if (!r.done) break;
      building = null;
      live.set(r.value.key, r.value);
      streetDirty = true;
      if (performance.now() - t0 > 4) break;
    }
    for (const [key, ch] of live) {
      const dx = Math.max(ch.ci * CH - px, 0, px - (ch.ci + 1) * CH), dz = Math.max(ch.cj * CH - pz, 0, pz - (ch.cj + 1) * CH);
      const d = Math.hypot(dx, dz);
      if (d > dropR) { disposeChunk(ch); live.delete(key); streetDirty = true; continue; }
      const vis = enabled && d * W < range;
      ch.group.visible = vis;
      if (vis) {
        // 가까운 칸만 줄기·전선까지 그린다(먼 칸은 수관·전주만)
        const near = d * W < range * 0.45;
        if (ch.trunks) ch.trunks.visible = near;
        for (const cm of ch.carMeshes) cm.visible = near; // 주차 차(필로티 아래가 대부분)는 멀리선 안 보여서 가까운 칸만
        if (ch.wires) ch.wires.visible = d * W < range * 0.6;
        if (!ch.carsBuilt) buildCars(ch);
      }
    }
    // 거리 디테일: 15m 넘게 움직였거나, 칸이 바뀌고 0.5초 지났을 때만 다시 채운다
    if (enabled) {
      const now = performance.now();
      const force = streetDirty && now - streetT > 500;
      if (street.update(px, pz, force, (R) => streetNear(px, pz, R))) { streetDirty = false; streetT = now; }
    }
    street.setVisible(enabled);
    if (enabled) updateFar(px, pz);
  }

  const api = {
    root,
    update,
    setViewRange(r) { range = r; },
    setEnabled(v) { enabled = !!v; root.visible = enabled; },
    stats() {
      let houses = 0, apts = 0, trees = 0, poles = 0, cars = 0, draws = 0, marks = 0;
      for (const ch of live.values()) {
        marks += ch.counts.marks || 0;
        houses += ch.counts.houses; apts += ch.counts.apts; trees += ch.counts.trees; poles += ch.counts.poles; cars += ch.counts.cars;
        if (ch.group.visible) ch.group.traverse((o) => { if ((o.isMesh || o.isLineSegments) && o.visible) draws++; });
      }
      let offices = 0;
      for (const ch of live.values()) offices += ch.officeCount || 0;
      return { street: street.stats(), chunks: live.size, houses, apts, offices, officeSitesTotal: officeSites.length, officeZones: officeZones.length, officeMixZones: officeMixZones.length, aptSitesTotal: aptSites.length, townZones: townZones.length, trees, poles, cars, marks, markMs: Math.round(markMs), fillDraws: draws, alleysTotal: alleys.length };
    },
    samples() { return [...live.values()].map((ch) => ch.sample); },
    nearHouses() { return nearHouses.map((h) => [h.t, +h.x.toFixed(1), +h.z.toFixed(1)]); }, // 점검용

  };
  if (typeof window !== "undefined") window.__cityFill = api;
  processZones().catch((e) => console.warn("[cityFill] 구역 계산", e));
  return api;
}
