// ── 🚆 서울 지하철 · KTX 열차 운행 시스템 (neighborhood3d.js에서 사용) ──
// - map_data.js의 RAILWAYS(railPlans)와 railway.js의 역 선로 앵커(RAIL_ANCHORS)를 읽어
//   역 구내(왕십리역·서울역 등)를 통과하는 연속 선로(코리더)로 자동 연결한다.
// - 맵 에디터에서 새 선로를 그리면 별도 설정 없이도 자동으로 서울 지하철·KTX가 달린다.
// - 각 차량은 앞·뒤 대차(bogie) 두 점을 선로 곡선 위에서 따로 샘플링해 곡선과 경사를 부드럽게 따른다.
// - 멀리 있는 열차는 위치 값(s)만 갱신하고 메시를 숨겨(visible = false) 과부하 없이 동작한다.

import { RAIL_TOP, railSide } from "./railway.js?v=20261224b";

const CAR_GAP = 0.85; // 량 사이 연결 통로 간격(raw m)
const SUBWAY_CAR_LEN = 20.5; // 지하철 1량 길이(raw m)
const KTX_CAR_LEN = 21.5; // KTX 1량 길이(raw m)
const TRAIN_W = 3.85; // 폭(raw m) — 궤간 2.1m, 최소 선로간격 4.4m 안에 넉넉히 들어감
const TRAIN_BODY_H = 4.35; // 차체 높이(raw m)
const TRAIN_FLOOR_Y = 0.72; // 레일 윗면 → 차체 바닥(대차 높이, raw m)
const WIRE_H_ABOVE_RAIL = 6.75; // 전차선 높이(7.4 - RAIL_TOP 0.62 ≈ 6.78)

const SUBWAY_CRUISE = 23.0; // raw m/s (체감 약 65~75km/h)
const KTX_CRUISE = 37.0; // raw m/s (체감 약 115~130km/h)
const TRAIN_ACCEL = 4.2; // raw m/s²
const TRAIN_DECEL = 4.8; // raw m/s²

// ── 절차적 텍스처(캔버스) 캐시 — 모델 GLB 없이도 한국 지하철·KTX 외관을 선명하게 그린다 ──
function makeSubwaySideTexture(THREE, { stripeMain, stripeSub, bodyColor = "#d6dbe0", nightGlow = false }) {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 128;
  const g = c.getContext("2d");

  // 스테인리스 차체 바탕 + 은은한 금속 그라데이션
  const bg = g.createLinearGradient(0, 0, 0, 128);
  bg.addColorStop(0, "#eef1f4");
  bg.addColorStop(0.18, bodyColor);
  bg.addColorStop(0.82, "#c3c9d0");
  bg.addColorStop(1, "#9aa2ab");
  g.fillStyle = bg;
  g.fillRect(0, 0, 512, 128);

  // 상단 얇은 노선 띠 + 하단 메인 노선 띠 (한국 전동차 시그니처)
  g.fillStyle = stripeMain;
  g.fillRect(0, 6, 512, 9);
  g.fillRect(0, 84, 512, 18);
  if (stripeSub) {
    g.fillStyle = stripeSub;
    g.fillRect(0, 102, 512, 7);
  }

  // 4개 출입문 + 3개 넓은 객실 창문
  const doors = [44, 168, 296, 420];
  doors.forEach((dx) => {
    // 문짝 테두리
    g.fillStyle = "#b5bcc4";
    g.fillRect(dx, 18, 46, 104);
    g.strokeStyle = "#6e7680";
    g.lineWidth = 2;
    g.strokeRect(dx + 1, 19, 44, 102);
    // 양쪽 문 틈새
    g.beginPath();
    g.moveTo(dx + 23, 19);
    g.lineTo(dx + 23, 121);
    g.stroke();
    // 문 유리창 2칸
    g.fillStyle = nightGlow ? "#ffeaad" : "#253240";
    g.fillRect(dx + 5, 28, 15, 42);
    g.fillRect(dx + 26, 28, 15, 42);
    if (!nightGlow) {
      g.fillStyle = "rgba(180,215,245,0.22)";
      g.fillRect(dx + 6, 30, 13, 10);
      g.fillRect(dx + 27, 30, 13, 10);
    }
  });

  // 객실 큰 창문 (문 사이 3개 + 양 끝 소창)
  const wins = [
    [8, 28],
    [100, 58],
    [224, 62],
    [352, 58],
    [476, 28],
  ];
  wins.forEach(([wx, ww]) => {
    g.fillStyle = "#313a45";
    g.fillRect(wx - 2, 26, ww + 4, 46);
    g.fillStyle = nightGlow ? "#fff0be" : "#1f2c3a";
    g.fillRect(wx, 28, ww, 42);
    if (!nightGlow) {
      g.fillStyle = "rgba(165,205,240,0.2)";
      g.fillRect(wx + 2, 30, ww - 4, 11);
    }
    // 창틀 중간 바
    g.fillStyle = "#505a65";
    g.fillRect(wx, 52, ww, 2);
  });

  // 하단 검정 스커트 라인
  g.fillStyle = "#525860";
  g.fillRect(0, 120, 512, 8);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

function makeKtxSideTexture(THREE, { stripeMain, stripeSub, bodyColor = "#f3f6fa", nightGlow = false }) {
  const c = document.createElement("canvas");
  c.width = 512;
  c.height = 128;
  const g = c.getContext("2d");

  // 유선형 화이트/실버 차체
  const bg = g.createLinearGradient(0, 0, 0, 128);
  bg.addColorStop(0, "#ffffff");
  bg.addColorStop(0.25, bodyColor);
  bg.addColorStop(0.78, "#dce3ec");
  bg.addColorStop(1, "#8c96a4");
  g.fillStyle = bg;
  g.fillRect(0, 0, 512, 128);

  // KTX 블랙 파노라마 윈도우 벨트
  g.fillStyle = "#18212c";
  g.fillRect(28, 30, 456, 36);

  // 개별 KTX 창문 (은은한 반사 또는 야간 조명)
  for (let i = 0; i < 8; i++) {
    const wx = 44 + i * 54;
    g.fillStyle = nightGlow ? "#ffefc2" : "#223346";
    g.fillRect(wx, 34, 40, 28);
    if (!nightGlow) {
      g.fillStyle = "rgba(175,215,250,0.22)";
      g.fillRect(wx + 2, 36, 36, 8);
    }
  }

  // KTX 코레일 블루 물결 스트라이프
  g.fillStyle = stripeMain;
  g.fillRect(0, 74, 512, 18);
  if (stripeSub) {
    g.fillStyle = stripeSub;
    g.fillRect(0, 92, 512, 6);
  }

  // 양 끝 승강문
  [10, 474].forEach((dx) => {
    g.fillStyle = "#cbd4df";
    g.fillRect(dx, 22, 26, 94);
    g.strokeStyle = "#6b7785";
    g.lineWidth = 1.5;
    g.strokeRect(dx, 22, 26, 94);
    g.fillStyle = nightGlow ? "#ffeaad" : "#1f2e3e";
    g.fillRect(dx + 6, 34, 14, 28);
  });

  // 하단 공기역학 스커트
  g.fillStyle = "#48515c";
  g.fillRect(0, 114, 512, 14);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 4;
  return tex;
}

function makeSubwayFrontTexture(THREE, { stripeMain, destText, lineLabel }) {
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const g = c.getContext("2d");

  const bg = g.createLinearGradient(0, 0, 0, 256);
  bg.addColorStop(0, "#e9edf2");
  bg.addColorStop(0.55, "#cfd6de");
  bg.addColorStop(1, "#9aa3ae");
  g.fillStyle = bg;
  g.fillRect(0, 0, 256, 256);

  // 상단 검정 LED 행선판 박스
  g.fillStyle = "#12161c";
  g.fillRect(28, 18, 200, 34);
  g.fillStyle = "#ffaa22";
  g.font = "bold 20px sans-serif";
  g.textAlign = "center";
  g.textBaseline = "middle";
  g.fillText(`${lineLabel} ${destText}`, 128, 36);

  // 넓은 운전실 앞유리 + 비상문 분할선
  g.fillStyle = "#16202b";
  g.fillRect(22, 60, 212, 92);
  g.fillStyle = "rgba(160,205,245,0.18)";
  g.fillRect(28, 66, 200, 24);
  g.strokeStyle = "#414c58";
  g.lineWidth = 4;
  g.strokeRect(22, 60, 212, 92);

  // 노선 컬러 전면 띠
  g.fillStyle = stripeMain;
  g.fillRect(10, 166, 236, 30);

  // 하단 연결기/스커트
  g.fillStyle = "#2b3038";
  g.fillRect(0, 214, 256, 42);
  g.fillStyle = "#525a64";
  g.fillRect(104, 218, 48, 24);

  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

// ── 공유 지오메트리 & 열차 1량 조립기 ──
function createTrainAssets(THREE) {
  const shared = {
    darkMetal: new THREE.MeshStandardMaterial({ color: 0x2a2f36, roughness: 0.75, metalness: 0.35 }),
    bogieMat: new THREE.MeshStandardMaterial({ color: 0x1e2228, roughness: 0.85, metalness: 0.3 }),
    roofMat: new THREE.MeshStandardMaterial({ color: 0xb4bcc4, roughness: 0.65, metalness: 0.25 }),
    ktxRoofMat: new THREE.MeshStandardMaterial({ color: 0xe6ebf2, roughness: 0.4, metalness: 0.2 }),
    acMat: new THREE.MeshStandardMaterial({ color: 0xd0d6dc, roughness: 0.6, metalness: 0.2 }),
    glassMat: new THREE.MeshStandardMaterial({ color: 0x131d28, roughness: 0.15, metalness: 0.6 }),
    bellowMat: new THREE.MeshStandardMaterial({ color: 0x22252a, roughness: 0.95 }),
    pantoMat: new THREE.MeshStandardMaterial({ color: 0x555e68, roughness: 0.5, metalness: 0.6 }),
    headLightMat: new THREE.MeshStandardMaterial({ color: 0xfff8dc, emissive: 0xfff2b8, emissiveIntensity: 1.6, roughness: 0.2 }),
    tailLightMat: new THREE.MeshStandardMaterial({ color: 0xff2828, emissive: 0xff1e1e, emissiveIntensity: 1.6, roughness: 0.2 }),
  };

  const subwaySideMats = {};
  const ktxSideMats = {};

  function getSubwayLivery(spec) {
    if (subwaySideMats[spec.key]) return subwaySideMats[spec.key];
    const sideTex = makeSubwaySideTexture(THREE, spec);
    const sideNightTex = makeSubwaySideTexture(THREE, { ...spec, nightGlow: true });
    const frontTex = makeSubwayFrontTexture(THREE, spec);
    const sideMat = new THREE.MeshStandardMaterial({
      map: sideTex,
      emissiveMap: sideNightTex,
      emissive: new THREE.Color(0xffe7a8),
      emissiveIntensity: 0.08,
      roughness: 0.42,
      metalness: 0.35,
    });
    const frontMat = new THREE.MeshStandardMaterial({ map: frontTex, roughness: 0.38, metalness: 0.3 });
    const endMat = new THREE.MeshStandardMaterial({ color: 0xa6aeb6, roughness: 0.6, metalness: 0.3 });
    const entry = { sideMat, frontMat, endMat, stripeMat: new THREE.MeshStandardMaterial({ color: spec.stripeMain, roughness: 0.45 }) };
    subwaySideMats[spec.key] = entry;
    return entry;
  }

  function getKtxLivery(spec) {
    if (ktxSideMats[spec.key]) return ktxSideMats[spec.key];
    const sideTex = makeKtxSideTexture(THREE, spec);
    const sideNightTex = makeKtxSideTexture(THREE, { ...spec, nightGlow: true });
    const sideMat = new THREE.MeshStandardMaterial({
      map: sideTex,
      emissiveMap: sideNightTex,
      emissive: new THREE.Color(0xffecb8),
      emissiveIntensity: 0.08,
      roughness: 0.32,
      metalness: 0.28,
    });
    const noseMat = new THREE.MeshStandardMaterial({ color: spec.bodyColor || "#f3f6fa", roughness: 0.28, metalness: 0.25 });
    const stripeMat = new THREE.MeshStandardMaterial({ color: spec.stripeMain, roughness: 0.35, metalness: 0.2 });
    const endMat = new THREE.MeshStandardMaterial({ color: 0xc2cbd6, roughness: 0.55 });
    const entry = { sideMat, noseMat, stripeMat, endMat };
    ktxSideMats[spec.key] = entry;
    return entry;
  }

  // 공용 지오메트리
  const bogieGeo = new THREE.BoxGeometry(2.65, 0.72, 3.4);
  const wheelPodGeo = new THREE.BoxGeometry(3.2, 0.58, 12.0);
  const acGeo = new THREE.BoxGeometry(2.4, 0.46, 4.2);
  const bellowGeo = new THREE.BoxGeometry(2.9, 3.4, CAR_GAP + 0.3);
  const lampGeo = new THREE.BoxGeometry(0.46, 0.26, 0.14);
  const pantoBaseGeo = new THREE.BoxGeometry(1.7, 0.14, 1.5);
  const pantoArmGeo = new THREE.BoxGeometry(0.11, 1.45, 0.11);
  const pantoHeadGeo = new THREE.BoxGeometry(2.2, 0.09, 0.32);

  const subBodyGeo = new THREE.BoxGeometry(TRAIN_W, TRAIN_BODY_H, SUBWAY_CAR_LEN);
  const ktxMidGeo = new THREE.BoxGeometry(TRAIN_W, TRAIN_BODY_H * 0.94, KTX_CAR_LEN);
  const ktxLeadMainGeo = new THREE.BoxGeometry(TRAIN_W, TRAIN_BODY_H * 0.94, KTX_CAR_LEN - 5.2);

  // KTX 유선형 기수(코) 지오메트리: 뒤쪽(z=0)은 차체 단면, 앞쪽(z=5.6)은 날렵한 오리주둥이형 노즈
  function makeKtxNoseGeo() {
    const hw = TRAIN_W * 0.5, h = TRAIN_BODY_H * 0.94;
    // 4개 단면(z = 0, 2.2, 4.2, 5.8)을 이어 부드러운 유선형 프로파일 생성
    const rings = [
      { z: 0.0, x: hw, y0: 0.0, y1: h },
      { z: 2.3, x: hw * 0.92, y0: 0.08, y1: h * 0.76 },
      { z: 4.3, x: hw * 0.68, y0: 0.18, y1: h * 0.42 },
      { z: 5.7, x: hw * 0.32, y0: 0.30, y1: h * 0.20 },
    ];
    const pos = [], idx = [];
    const pushRing = (r) => {
      // 반시계 4꼭짓점: 좌하, 우하, 우상, 좌상 (y는 중심 기준 -h/2 .. +h/2)
      const y0 = r.y0 - h * 0.5, y1 = r.y1 - h * 0.5;
      pos.push(-r.x, y0, r.z, r.x, y0, r.z, r.x, y1, r.z, -r.x, y1, r.z);
    };
    rings.forEach(pushRing);
    for (let i = 0; i < rings.length - 1; i++) {
      const a = i * 4, b = (i + 1) * 4;
      for (let k = 0; k < 4; k++) {
        const k2 = (k + 1) % 4;
        idx.push(a + k, b + k2, b + k, a + k, a + k2, b + k2);
      }
    }
    // 앞 코 끝 캡 (+Z 방향 외향 법선)
    const last = (rings.length - 1) * 4;
    idx.push(last, last + 1, last + 2, last, last + 2, last + 3);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    return geo;
  }
  const ktxNoseGeo = makeKtxNoseGeo();
  const ktxVisorGeo = new THREE.BoxGeometry(TRAIN_W * 0.74, 0.82, 2.4);
  const ktxNoseStripeGeo = new THREE.BoxGeometry(TRAIN_W * 0.88, 0.58, 3.2);

  function addBogies(group, carLen) {
    const bo = carLen * 0.33;
    for (const z of [-bo, bo]) {
      const b = new THREE.Mesh(bogieGeo, shared.bogieMat);
      b.position.set(0, TRAIN_FLOOR_Y * 0.52, z);
      group.add(b);
    }
    const pod = new THREE.Mesh(wheelPodGeo, shared.darkMetal);
    pod.position.set(0, TRAIN_FLOOR_Y * 0.58, 0);
    group.add(pod);
  }

  function addPantograph(group, roofY, zOff = 0) {
    const p = new THREE.Group();
    p.position.set(0, roofY, zOff);
    const base = new THREE.Mesh(pantoBaseGeo, shared.pantoMat);
    base.position.y = 0.08;
    p.add(base);
    const rise = Math.max(0.9, WIRE_H_ABOVE_RAIL - roofY);
    const a1 = new THREE.Mesh(pantoArmGeo, shared.pantoMat);
    a1.position.set(0, rise * 0.32, -0.35);
    a1.rotation.x = 0.52;
    p.add(a1);
    const a2 = new THREE.Mesh(pantoArmGeo, shared.pantoMat);
    a2.position.set(0, rise * 0.72, -0.35);
    a2.rotation.x = -0.52;
    p.add(a2);
    const head = new THREE.Mesh(pantoHeadGeo, shared.pantoMat);
    head.position.set(0, rise, 0.02);
    p.add(head);
    group.add(p);
  }

  function buildSubwayCar(spec, role, hasPanto, addRearBellow) {
    const liv = getSubwayLivery(spec);
    const g = new THREE.Group();
    const isFront = role === "front";
    const isRear = role === "rear";
    // BoxGeometry material order: +x, -x, +y, -y, +z(앞), -z(뒤)
    const mats = [
      liv.sideMat,
      liv.sideMat,
      shared.roofMat,
      shared.darkMetal,
      isFront ? liv.frontMat : liv.endMat,
      isRear ? liv.frontMat : liv.endMat,
    ];
    const body = new THREE.Mesh(subBodyGeo, mats);
    body.position.y = TRAIN_FLOOR_Y + TRAIN_BODY_H * 0.5;
    body.castShadow = true;
    body.receiveShadow = true;
    g.add(body);

    const roofY = TRAIN_FLOOR_Y + TRAIN_BODY_H;
    // 지붕 에어컨 유닛 2대
    for (const z of [-4.8, 4.8]) {
      const ac = new THREE.Mesh(acGeo, shared.acMat);
      ac.position.set(0, roofY + 0.23, z);
      g.add(ac);
    }
    if (hasPanto) addPantograph(g, roofY, 0);
    addBogies(g, SUBWAY_CAR_LEN);

    if (addRearBellow) {
      const bel = new THREE.Mesh(bellowGeo, shared.bellowMat);
      bel.position.set(0, TRAIN_FLOOR_Y + TRAIN_BODY_H * 0.48, -(SUBWAY_CAR_LEN + CAR_GAP) * 0.5);
      g.add(bel);
    }

    // 전조등/후미등 (역방향 전환 시 켜고 끌 수 있게 참조 보관)
    const lamps = [];
    if (isFront || isRear) {
      const z = (isFront ? 1 : -1) * (SUBWAY_CAR_LEN * 0.5 + 0.06);
      for (const sx of [-1.25, 1.25]) {
        const lm = new THREE.Mesh(lampGeo, isFront ? shared.headLightMat : shared.tailLightMat);
        lm.position.set(sx, TRAIN_FLOOR_Y + 0.95, z);
        g.add(lm);
        lamps.push(lm);
      }
    }
    return { group: g, lamps };
  }

  function buildKtxCar(spec, role, hasPanto, addRearBellow) {
    const liv = getKtxLivery(spec);
    const g = new THREE.Group();
    const bodyH = TRAIN_BODY_H * 0.94;
    const roofY = TRAIN_FLOOR_Y + bodyH;
    const lamps = [];

    if (role === "mid") {
      const mats = [liv.sideMat, liv.sideMat, shared.ktxRoofMat, shared.darkMetal, liv.endMat, liv.endMat];
      const body = new THREE.Mesh(ktxMidGeo, mats);
      body.position.y = TRAIN_FLOOR_Y + bodyH * 0.5;
      body.castShadow = true;
      body.receiveShadow = true;
      g.add(body);
    } else {
      // 선두/후미 동력차: 본체 + 유선형 노즈
      const dirZ = role === "front" ? 1 : -1;
      const bodyShift = -dirZ * 2.6;
      const mats = [liv.sideMat, liv.sideMat, shared.ktxRoofMat, shared.darkMetal, liv.endMat, liv.endMat];
      const main = new THREE.Mesh(ktxLeadMainGeo, mats);
      main.position.set(0, TRAIN_FLOOR_Y + bodyH * 0.5, bodyShift);
      main.castShadow = true;
      main.receiveShadow = true;
      g.add(main);

      const nose = new THREE.Mesh(ktxNoseGeo, liv.noseMat);
      nose.position.set(0, TRAIN_FLOOR_Y + bodyH * 0.5, dirZ * (KTX_CAR_LEN * 0.5 - 5.2));
      if (dirZ < 0) nose.rotation.y = Math.PI;
      nose.castShadow = true;
      g.add(nose);

      // 운전실 블랙 경사 유리 바이저
      const visor = new THREE.Mesh(ktxVisorGeo, shared.glassMat);
      visor.position.set(0, TRAIN_FLOOR_Y + bodyH * 0.72, dirZ * (KTX_CAR_LEN * 0.5 - 3.35));
      visor.rotation.x = dirZ * 0.52;
      g.add(visor);

      // 노즈 측면 코레일 블루 라인
      const nStripe = new THREE.Mesh(ktxNoseStripeGeo, liv.stripeMat);
      nStripe.position.set(0, TRAIN_FLOOR_Y + bodyH * 0.34, dirZ * (KTX_CAR_LEN * 0.5 - 3.3));
      g.add(nStripe);

      // 전조등/후미등 (유선형 노즈 앞쪽에 밀착)
      const lz = dirZ * (KTX_CAR_LEN * 0.5 - 0.55);
      for (const sx of [-0.62, 0.62]) {
        const lm = new THREE.Mesh(lampGeo, role === "front" ? shared.headLightMat : shared.tailLightMat);
        lm.position.set(sx, TRAIN_FLOOR_Y + 0.96, lz);
        g.add(lm);
        lamps.push(lm);
      }
    }

    if (hasPanto) addPantograph(g, roofY, role === "front" ? -4.2 : role === "rear" ? 4.2 : 0);
    addBogies(g, KTX_CAR_LEN);

    if (addRearBellow) {
      const bel = new THREE.Mesh(bellowGeo, shared.bellowMat);
      bel.position.set(0, TRAIN_FLOOR_Y + bodyH * 0.48, -(KTX_CAR_LEN + CAR_GAP) * 0.5);
      g.add(bel);
    }

    return { group: g, lamps };
  }

  function setNight(nightAmt) {
    const glow = 0.08 + Math.max(0, Math.min(1, nightAmt)) * 0.85;
    Object.values(subwaySideMats).forEach((l) => { l.sideMat.emissiveIntensity = glow; });
    Object.values(ktxSideMats).forEach((l) => { l.sideMat.emissiveIntensity = glow; });
    shared.headLightMat.emissiveIntensity = 1.4 + nightAmt * 2.2;
    shared.tailLightMat.emissiveIntensity = 1.4 + nightAmt * 1.6;
  }

  return { buildSubwayCar, buildKtxCar, shared, setNight };
}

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

    if (ta.length === tb.length) {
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

// ── 열차 종류 프리셋 ──
const TRAIN_PRESETS = {
  ktx_sancheon: {
    key: "ktx_sancheon",
    kind: "ktx",
    label: "KTX-산천",
    cars: 6,
    carLen: KTX_CAR_LEN,
    cruise: KTX_CRUISE,
    bodyColor: "#f3f6fa",
    stripeMain: "#004a98",
    stripeSub: "#2d87d8",
  },
  ktx_eum: {
    key: "ktx_eum",
    kind: "ktx",
    label: "KTX-이음",
    cars: 6,
    carLen: KTX_CAR_LEN,
    cruise: KTX_CRUISE * 0.94,
    bodyColor: "#ebeff5",
    stripeMain: "#14376d",
    stripeSub: "#d6942a",
  },
  subway_gyeongui: {
    key: "subway_gyeongui",
    kind: "subway",
    label: "경의·중앙선",
    lineLabel: "경의중앙",
    destText: "용산·왕십리",
    cars: 6,
    carLen: SUBWAY_CAR_LEN,
    cruise: SUBWAY_CRUISE,
    stripeMain: "#77c4a3",
    stripeSub: "#0052a4",
  },
  subway_line1: {
    key: "subway_line1",
    kind: "subway",
    label: "1호선",
    lineLabel: "1호선",
    destText: "서울역·청량리",
    cars: 6,
    carLen: SUBWAY_CAR_LEN,
    cruise: SUBWAY_CRUISE * 1.05,
    stripeMain: "#0052a4",
    stripeSub: "#d62828",
  },
  subway_line2: {
    key: "subway_line2",
    kind: "subway",
    label: "2호선",
    lineLabel: "2호선",
    destText: "왕십리·성수",
    cars: 6,
    carLen: SUBWAY_CAR_LEN,
    cruise: SUBWAY_CRUISE * 0.95,
    stripeMain: "#00a84d",
    stripeSub: "#0b6e37",
  },
};

// ── 메인 API: 열차 시스템 생성 ──
export function createTrainSystem({ THREE, scene, worldScale: W, railPlans, anchors, places }) {
  const corridors = buildPolylinesAndStitch(railPlans, anchors, places);
  if (!corridors.length) return { corridors: [], trains: [], update() {}, setNight() {} };

  const assets = createTrainAssets(THREE);
  const trains = [];
  const rootGroup = new THREE.Group();
  rootGroup.name = "서울_열차시스템";
  scene.add(rootGroup);

  function spawnTrain(cor, preset, { dir = 1, startS = 0, mode = "loop", skipStations = null }) {
    const nCars = preset.cars;
    const pitch = preset.carLen + CAR_GAP;
    const totalLen = nCars * preset.carLen + (nCars - 1) * CAR_GAP;
    const cars = [];
    const frontLamps = [];
    const rearLamps = [];

    for (let i = 0; i < nCars; i++) {
      const role = i === 0 ? "front" : i === nCars - 1 ? "rear" : "mid";
      const hasPanto = preset.kind === "ktx" ? (i === 0 || i === nCars - 1) : (i === 1 || i === nCars - 2);
      const addRearBellow = i < nCars - 1;
      const built = preset.kind === "ktx"
        ? assets.buildKtxCar(preset, role, hasPanto, addRearBellow)
        : assets.buildSubwayCar(preset, role, hasPanto, addRearBellow);
      built.group.scale.setScalar(W);
      built.group.rotation.order = "YXZ";
      built.group.visible = false;
      rootGroup.add(built.group);
      cars.push(built.group);
      if (role === "front") frontLamps.push(...built.lamps);
      if (role === "rear") rearLamps.push(...built.lamps);
    }

    const train = {
      cor,
      preset,
      dir, // +1 또는 -1 (코리더 s 증가/감소 방향)
      s: startS, // 선두 차(진행방향 기준 맨 앞 중심) 위치가 아니라 편성 전체 중심 위치
      speed: preset.cruise * 0.7,
      dwell: 0,
      lastStopIdx: -1,
      mode, // "loop" (끝 지나면 반대편 끝에서 재진입) | "shuttle" (끝에서 회차)
      skipStations,
      cars,
      frontLamps,
      rearLamps,
      pitch,
      totalLen,
      bogieHalf: preset.carLen * 0.34,
      visible: false,
    };
    syncLampDirection(train);
    trains.push(train);
    return train;
  }

  function syncLampDirection(tr) {
    // dir === 1이면 cars[0]이 선두(백색 전조등), cars[last]가 후미(적색 후미등); dir === -1이면 반전
    const fMat = tr.dir > 0 ? assets.shared.headLightMat : assets.shared.tailLightMat;
    const rMat = tr.dir > 0 ? assets.shared.tailLightMat : assets.shared.headLightMat;
    tr.frontLamps.forEach((m) => { m.material = fMat; });
    tr.rearLamps.forEach((m) => { m.material = rMat; });
  }

  // 코리더 성격에 맞게 서울 지하철 & KTX 자동 배치
  // 1) 왕십리~서울역을 잇는 긴 간선 코리더(길이 > 3000m)를 가로 순서로 정렬 → 바깥쪽 2선 = 서울 지하철, 안쪽 2선 = KTX
  const longCors = corridors.filter((c) => c.total > 3000);
  const shortCors = corridors.filter((c) => c.total <= 3000);

  if (longCors.length) {
    // 중간 지점의 위치로 좌우 정렬해 바깥쪽(지하철)과 안쪽(KTX)을 깔끔하게 나눈다
    const midPt = (c) => c.pts[c.pts.length >> 1];
    longCors.sort((a, b) => {
      const pa = midPt(a), pb = midPt(b);
      return (pa.x + pa.z) - (pb.x + pb.z);
    });
    longCors.forEach((cor, idx) => {
      const isInner = longCors.length >= 4 && (idx === 1 || idx === 2);
      // 종착 승강장으로 끝나는 선로는 승강장에서 출발하는 방향으로 운행해 건물 벽을 뚫지 않게 한다
      const dir = cor.termEnd ? -1 : cor.termStart ? 1 : (idx % 2 === 0 ? 1 : -1);
      const presets = isInner
        ? [TRAIN_PRESETS.ktx_sancheon, TRAIN_PRESETS.ktx_eum]
        : [TRAIN_PRESETS.subway_gyeongui, TRAIN_PRESETS.subway_line1];
      const count = 4;
      for (let k = 0; k < count; k++) {
        const frac = ((k + (idx * 0.19)) % count) / count;
        const startS = Math.max(120, Math.min(cor.total - 140, frac * cor.total));
        spawnTrain(cor, presets[k % presets.length], { dir, startS, mode: "loop" });
      }
    });
  }

  // 2) 역 구내 전용선(왕십리역 외선 2호선·경의선, 서울역 KTX 시종착 홈) 및 향후 에디터 추가 선로
  shortCors.forEach((cor, idx) => {
    const hasSeoul = cor.stations.some((n) => n.includes("서울역")) || cor.names.some((n) => n.includes("서울역"));
    const hasWang = cor.stations.some((n) => n.includes("왕십리")) || cor.names.some((n) => n.includes("왕십리"));
    let preset;
    if (hasSeoul) {
      preset = idx % 2 === 0 ? TRAIN_PRESETS.ktx_sancheon : TRAIN_PRESETS.ktx_eum;
    } else if (hasWang) {
      preset = idx % 2 === 0 ? TRAIN_PRESETS.subway_line2 : TRAIN_PRESETS.subway_gyeongui;
    } else {
      preset = idx % 3 === 0 ? TRAIN_PRESETS.ktx_sancheon : TRAIN_PRESETS.subway_line1;
    }
    const dir = idx % 2 === 0 ? 1 : -1;
    const isShuttle = cor.total < 2400; // 짧은 시종착/단독 선로는 양 끝에서 부드럽게 회차
    const startS = Math.max(80, Math.min(cor.total - 80, cor.total * (0.28 + (idx % 3) * 0.22)));
    spawnTrain(cor, preset, { dir, startS, mode: isShuttle ? "shuttle" : "loop" });
  });

  const pMid = { x: 0, y: 0, z: 0 };
  const pF = { x: 0, y: 0, z: 0 };
  const pR = { x: 0, y: 0, z: 0 };

  function update(dt, focusWorldX, focusWorldZ, viewRangeRaw = 700) {
    if (!dt || dt <= 0) return;
    const fx = focusWorldX / W, fz = focusWorldZ / W;
    const visR = Math.max(580, viewRangeRaw + 260);
    const visR2 = visR * visR;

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
        let targetSpeed = preset.cruise;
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
      const show = dxC * dxC + dzC * dzC <= visR2;
      if (!show) {
        if (tr.visible) {
          tr.cars.forEach((c) => { c.visible = false; });
          tr.visible = false;
        }
        continue;
      }

      tr.visible = true;
      const nCars = tr.cars.length;
      const halfSpan = ((nCars - 1) * tr.pitch) * 0.5;
      for (let i = 0; i < nCars; i++) {
        // cars[0]은 항상 +s(dir=+1) 쪽 선두, cars[n-1]은 -s 쪽 후미로 배치해 곡선에서 차순이 뒤집히지 않는다
        const carS = tr.s + (halfSpan - i * tr.pitch);
        const carMesh = tr.cars[i];
        // 선로 양 끝 바깥에 완전히 나가 있는 량은 숨긴다
        if (carS < -tr.preset.carLen * 0.6 || carS > cor.total + tr.preset.carLen * 0.6) {
          carMesh.visible = false;
          continue;
        }
        sampleCorridor(cor, carS + tr.bogieHalf, pF);
        sampleCorridor(cor, carS - tr.bogieHalf, pR);
        const mx = (pF.x + pR.x) * 0.5;
        const my = (pF.y + pR.y) * 0.5;
        const mz = (pF.z + pR.z) * 0.5;
        const ddx = pF.x - pR.x, ddy = pF.y - pR.y, ddz = pF.z - pR.z;
        const horiz = Math.hypot(ddx, ddz) || 1e-5;
        carMesh.position.set(mx * W, my * W, mz * W);
        carMesh.rotation.y = Math.atan2(ddx, ddz);
        carMesh.rotation.x = -Math.atan2(ddy, horiz);
        carMesh.visible = true;
      }
    }
  }

  return { corridors, trains, update, setNight: assets.setNight };
}
