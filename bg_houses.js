// ── 한국형 배경 주택 InstancedMesh 모듈 ──
// 원형 6종(붉은 벽돌 빌라·석재 필로티 신축 빌라·1층 상가 근생·박공지붕 단독주택·
// 옥탑방+파란 물탱크 다가구·골목 연립주택)을 단일 공용 1024×1024 아틀라스 +
// 야간 창문 발광 맵(emissiveMap)으로 묶어, 청크 단위 InstancedMesh로 초경량 렌더링한다.
// 추후 models/bg_houses.glb(house_0~house_5)를 준비하면 glbUrl 옵션만 넘겨 그대로 교체 가능하다.

import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

const BG_HOUSE_CHUNK = 90; // 월드 단위(약 600m) 구역 청크 — 모바일 드로우콜 최소화 + 원거리 컬링 균형
const BG_HOUSE_VIEW_RANGE = 58; // 월드 단위(약 387m) 가시 반경 (라벨 범위 300m 바깥·안개 구간)
const SKIRT_DEPTH = 6.0;
// 한국 필로티 빌라 GLB(models/villas_kr.glb, tools/make_villas로 생성): 메시 villa_<형태 0~2>_<외벽 0~3>
const VILLA_TYPE_FIRST = 6; // 자동 배치의 5층 다세대 필로티 빌라 자리(6~8)
const VILLA_GLB_FIRST = 9; // 수동 BG_HOUSES에서 변종을 직접 고를 때 9 + 형태×4 + 외벽
const VILLA_GLB_COUNT = 12;
const VILLA_GLB_W = 13.0, VILLA_GLB_D = 9.5; // GLB 바닥 크기(m)
const WHITE = new THREE.Color(0xffffff); // 경사지 부유 방지용 지하 기단 깊이 (raw m)

export const BG_HOUSE_TYPES = [
  { id: 0, name: "붉은 벽돌 구형 빌라", w: 10.0, d: 8.0, h: 12.0 },
  { id: 1, name: "베이지·회색 석재 신축 빌라", w: 12.0, d: 9.0, h: 15.0 },
  { id: 2, name: "1층 상가+주택 근생", w: 11.0, d: 9.0, h: 10.0 },
  { id: 3, name: "박공지붕 단독주택", w: 9.0, d: 8.0, h: 7.5 },
  { id: 4, name: "옥탑방+파란 물탱크 다가구", w: 10.0, d: 9.0, h: 11.0 },
  { id: 5, name: "좁고 긴 골목 연립주택", w: 14.0, d: 7.0, h: 9.5 },
  { id: 6, name: "5층 다세대 필로티 빌라(우측 엘베홀)", w: 13.0, d: 9.6, h: 15.0 },
  { id: 7, name: "5층 다세대 필로티 빌라(좌측 엘베홀)", w: 11.6, d: 9.2, h: 15.0 },
  { id: 8, name: "5층 다세대 필로티 빌라(중앙 엘베홀)", w: 14.4, d: 9.6, h: 15.0 },
];

const ATLAS_COLS = 8;
const ATLAS_ROWS = 4;

// ── 1) 공용 2048×1024 텍스처 아틀라스 + 야간 발광 아틀라스 (8×4 타일, 타일당 256×256) ──
// 기존 주택 타일 (col 0~3, row 0~3):
// (0,0) 붉은 벽돌 빌라 창문 파사드   (1,0) 베이지 석재 신축 빌라 창문   (2,0) 연회색 스투코 연립/다가구 창문  (3,0) 벽돌 2~3층 주거 창문
// (0,1) 1층 동네 상가 유리·간판·셔터 (1,1) 1층 필로티 주차장 어두운 벽  (2,1) 붉은 벽돌 측면/난간/계단실   (3,1) 밝은 석재/크림 측면/옥탑벽
// (0,2) 옥상 초록 우레탄 방수 바닥   (1,2) 지하 회색 콘크리트 기단      (2,2) 박공 적갈색 기와/슁글 지붕   (3,2) 상가 어닝 줄무늬/캐노피
// (0,3) 파란 플라스틱 물탱크         (1,3) 콘크리트 난간 두겁/옥상바닥  (2,3) 어두운 스투코 측벽+배관      (3,3) 단독주택 따뜻한 벽돌+창문
// 5층 다세대 필로티 빌라 전용 타일 (col 4~7, row 0~1):
// (4,0) 2~5층 정면(우측 계단실 유리띠) (5,0) 2~5층 정면(좌측 계단실 유리띠) (6,0) 1층 유리 엘베홀 전면(야간 로비등) (7,0) 1층 필로티 주차장 벽(주차선+LED)
// (4,1) 1층 주차장 전면 캐노피 지붕   (5,1) 2~5층 중립 석재 측벽+배관     (6,1) 1층 어두운 화강석 기둥·코어     (7,1) 옥탑 엘리베이터 기계실 외벽
function createBgHouseAtlases() {
  const T = 256;
  const W_PX = ATLAS_COLS * T; // 2048
  const H_PX = ATLAS_ROWS * T; // 1024
  const colCanvas = document.createElement("canvas");
  colCanvas.width = W_PX;
  colCanvas.height = H_PX;
  const g = colCanvas.getContext("2d");

  const emCanvas = document.createElement("canvas");
  emCanvas.width = W_PX;
  emCanvas.height = H_PX;
  const eg = emCanvas.getContext("2d");
  eg.fillStyle = "#000000";
  eg.fillRect(0, 0, W_PX, H_PX);

  let seed = 918273;
  const rnd = () => {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  };

  const tileOrigin = (col, row) => [col * T, row * T];

  // 벽돌 패턴 채우기
  function fillBrick(ox, oy, baseHex, mortarHex, palette) {
    g.fillStyle = mortarHex;
    g.fillRect(ox, oy, T, T);
    const rows = 24;
    const cols = 8;
    const rh = T / rows;
    const bw = T / cols;
    for (let r = 0; r < rows; r++) {
      const off = (r % 2) * (bw * 0.5);
      for (let c = -1; c <= cols; c++) {
        const bx = ox + c * bw + off;
        const by = oy + r * rh;
        const x0 = Math.max(ox, bx + 1);
        const x1 = Math.min(ox + T, bx + bw - 1);
        if (x1 <= x0) continue;
        g.fillStyle = palette[Math.floor(rnd() * palette.length)] || baseHex;
        g.fillRect(x0, by + 1, x1 - x0, rh - 1.5);
      }
    }
    // 은은한 상하 풍화 그라데이션
    const grad = g.createLinearGradient(ox, oy, ox, oy + T);
    grad.addColorStop(0, "rgba(0,0,0,0.12)");
    grad.addColorStop(0.15, "rgba(0,0,0,0)");
    grad.addColorStop(0.88, "rgba(0,0,0,0)");
    grad.addColorStop(1, "rgba(0,0,0,0.16)");
    g.fillStyle = grad;
    g.fillRect(ox, oy, T, T);
  }

  // 석재/스투코 타일 패턴 채우기
  function fillStone(ox, oy, baseHex, seamColor, rows = 12, cols = 6) {
    g.fillStyle = baseHex;
    g.fillRect(ox, oy, T, T);
    const rh = T / rows;
    const cw = T / cols;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const d = (rnd() - 0.5) * 14;
        g.fillStyle = d > 0 ? `rgba(255,255,255,${(d / 180).toFixed(3)})` : `rgba(0,0,0,${(-d / 180).toFixed(3)})`;
        g.fillRect(ox + c * cw, oy + r * rh, cw, rh);
      }
    }
    g.strokeStyle = seamColor;
    g.lineWidth = 1;
    for (let r = 1; r < rows; r++) {
      g.beginPath();
      g.moveTo(ox, oy + r * rh);
      g.lineTo(ox + T, oy + r * rh);
      g.stroke();
    }
    for (let c = 1; c < cols; c++) {
      g.beginPath();
      g.moveTo(ox + c * cw, oy);
      g.lineTo(ox + c * cw, oy + T);
      g.stroke();
    }
  }

  // 한국식 미닫이 창문 + 에어컨 실외기 + 야간 불빛 그리기
  function drawWindows(ox, oy, floors, cols, opts = {}) {
    const padX = opts.padX ?? 14;
    const padTop = opts.padTop ?? 12;
    const padBot = opts.padBot ?? 12;
    const usableW = T - padX * 2;
    const usableH = T - padTop - padBot;
    const cellW = usableW / cols;
    const cellH = usableH / floors;
    const winW = cellW * (opts.winRatioW ?? 0.62);
    const winH = cellH * (opts.winRatioH ?? 0.56);
    const frameCol = opts.frameCol || "#363b42";
    const sillCol = opts.sillCol || "#c8c5be";
    const litChance = opts.litChance ?? 0.45;
    const withBalcony = !!opts.balcony;

    for (let f = 0; f < floors; f++) {
      // 층간 수평 몰딩/줄눈
      if (opts.floorBand && f > 0) {
        g.fillStyle = opts.floorBand;
        g.fillRect(ox, oy + padTop + f * cellH - 2, T, 4);
      }
      for (let c = 0; c < cols; c++) {
        const wx = ox + padX + c * cellW + (cellW - winW) * 0.5;
        const wy = oy + padTop + f * cellH + (cellH - winH) * 0.45;

        // 창틀 외곽 그림자 + 창대
        g.fillStyle = "rgba(0,0,0,0.22)";
        g.fillRect(wx - 2, wy - 2, winW + 4, winH + 4);
        g.fillStyle = frameCol;
        g.fillRect(wx, wy, winW, winH);

        // 유리면 (낮에는 어두운 청회색 반사)
        const glassGrad = g.createLinearGradient(wx, wy, wx, wy + winH);
        glassGrad.addColorStop(0, "#3b4c5e");
        glassGrad.addColorStop(0.55, "#2a3745");
        glassGrad.addColorStop(1, "#445466");
        g.fillStyle = glassGrad;
        g.fillRect(wx + 2.5, wy + 2.5, winW - 5, winH - 5);

        // 실내 커튼/블라인드 암시
        if (rnd() < 0.55) {
          g.fillStyle = "rgba(235, 232, 224, 0.22)";
          g.fillRect(wx + 3, wy + 3, (winW - 6) * 0.35, winH - 6);
        }

        // 미닫이 중간 창살
        g.fillStyle = frameCol;
        g.fillRect(wx + winW * 0.5 - 1, wy + 2, 2, winH - 4);
        if (winW > 38) {
          g.fillRect(wx + winW * 0.25 - 0.6, wy + 2, 1.2, winH - 4);
          g.fillRect(wx + winW * 0.75 - 0.6, wy + 2, 1.2, winH - 4);
        }

        // 베란다 난간
        if (withBalcony) {
          g.fillStyle = "rgba(50,58,66,0.75)";
          g.fillRect(wx - 2, wy + winH * 0.65, winW + 4, 2.5);
          for (let rx = wx; rx <= wx + winW; rx += 6) {
            g.fillRect(rx, wy + winH * 0.65, 1.2, winH * 0.35 + 2);
          }
        }

        // 창틀 밑 실(sill)
        g.fillStyle = sillCol;
        g.fillRect(wx - 2, wy + winH, winW + 4, 3);

        // 가끔 창 옆에 에어컨 실외기 박스
        if (opts.acUnits && rnd() < 0.28 && wx + winW + 10 < ox + T - 4) {
          g.fillStyle = "#d9d6ce";
          g.fillRect(wx + winW + 3, wy + winH - 12, 9, 11);
          g.fillStyle = "#5a5e63";
          g.beginPath();
          g.arc(wx + winW + 7.5, wy + winH - 6.5, 3, 0, Math.PI * 2);
          g.fill();
        }

        // 야간 발광 맵 (일부 세대만 따뜻한 전구색·주광색으로 점등)
        if (rnd() < litChance) {
          const warmPal = ["#ffd27d", "#ffe39f", "#ffca66", "#fff0c8"];
          eg.fillStyle = warmPal[Math.floor(rnd() * warmPal.length)];
          eg.fillRect(wx + 3, wy + 3, winW - 6, winH - 6);
          // 창살 그림자 유지
          eg.fillStyle = "#1a140c";
          eg.fillRect(wx + winW * 0.5 - 1, wy + 2, 2, winH - 4);
        }
      }
    }
  }

  // (0,0) 붉은 벽돌 구형 빌라 (4층 창문)
  {
    const [ox, oy] = tileOrigin(0, 0);
    fillBrick(ox, oy, "#8d4332", "#4e342c", ["#8f4434", "#9e4d3a", "#7c392a", "#a75540", "#853f2f"]);
    drawWindows(ox, oy, 4, 3, { winRatioW: 0.62, winRatioH: 0.56, balcony: true, acUnits: true, litChance: 0.48 });
  }

  // (1,0) 베이지·회색 석재 신축 빌라 (4층분 상부 창문)
  {
    const [ox, oy] = tileOrigin(1, 0);
    fillStone(ox, oy, "#ded7cb", "rgba(95,90,82,0.28)", 16, 6);
    drawWindows(ox, oy, 4, 3, {
      winRatioW: 0.72, winRatioH: 0.60, frameCol: "#2b3036",
      floorBand: "rgba(120,115,108,0.35)", balcony: true, litChance: 0.52,
    });
  }

  // (2,0) 연회색 스투코 골목 연립/다가구 (3층 규칙 베란다 창)
  {
    const [ox, oy] = tileOrigin(2, 0);
    fillStone(ox, oy, "#d4d2cc", "rgba(110,110,106,0.22)", 12, 5);
    drawWindows(ox, oy, 3, 4, {
      winRatioW: 0.68, winRatioH: 0.58, frameCol: "#434950",
      floorBand: "rgba(155,152,145,0.45)", balcony: true, acUnits: true, litChance: 0.44,
    });
  }

  // (3,0) 벽돌 2~3층 주거 파사드 (근생 상부 및 옥탑용)
  {
    const [ox, oy] = tileOrigin(3, 0);
    fillBrick(ox, oy, "#a66447", "#6a4c3d", ["#a8674b", "#b67254", "#985a40", "#be7b5c"]);
    drawWindows(ox, oy, 2, 3, { winRatioW: 0.60, winRatioH: 0.52, acUnits: true, litChance: 0.50 });
  }

  // (0,1) 1층 동네 상가 유리창 + 간판 띠 + 출입문
  {
    const [ox, oy] = tileOrigin(0, 1);
    fillStone(ox, oy, "#cbc6bc", "rgba(80,80,80,0.25)", 8, 6);
    // 상단 간판 띠 (한국 동네 상가 특유의 2~3분할 컬러 간판)
    const signY = oy + 16;
    const signH = 44;
    const signColors = ["#1e5aa8", "#c94034", "#2a7c5a"];
    const segW = (T - 20) / 3;
    for (let i = 0; i < 3; i++) {
      const sx = ox + 10 + i * segW;
      g.fillStyle = signColors[i];
      g.fillRect(sx + 2, signY, segW - 4, signH);
      // 간판 글씨 느낌의 흰색 블록 스트로크
      g.fillStyle = "rgba(255,255,255,0.88)";
      g.fillRect(sx + 10, signY + 14, segW - 22, 8);
      g.fillRect(sx + 16, signY + 27, segW - 34, 5);
      // 야간 간판 은은한 점등
      eg.fillStyle = i === 0 ? "#8fc0ff" : i === 1 ? "#ffae88" : "#99e5be";
      eg.fillRect(sx + 5, signY + 5, segW - 10, signH - 10);
    }
    // 하단 통유리 쇼윈도 + 출입문
    const shopY = oy + 78;
    const shopH = T - 90;
    for (let i = 0; i < 3; i++) {
      const sx = ox + 12 + i * segW;
      g.fillStyle = "#2b3036";
      g.fillRect(sx + 2, shopY, segW - 6, shopH);
      const gl = g.createLinearGradient(sx, shopY, sx, shopY + shopH);
      gl.addColorStop(0, "#506478");
      gl.addColorStop(0.5, "#364758");
      gl.addColorStop(1, "#25303b");
      g.fillStyle = gl;
      g.fillRect(sx + 6, shopY + 6, segW - 14, shopH - 12);
      // 유리문 손잡이/중간바
      g.fillStyle = "#cfd5dc";
      g.fillRect(sx + 6, shopY + shopH * 0.52, segW - 14, 2);
      // 야간 상가 실내등
      if (i !== 2) {
        eg.fillStyle = "#ffe5a8";
        eg.fillRect(sx + 7, shopY + 8, segW - 16, shopH - 16);
      }
    }
  }

  // (1,1) 1층 필로티 주차장 어두운 벽 & 진입구
  {
    const [ox, oy] = tileOrigin(1, 1);
    g.fillStyle = "#363a40";
    g.fillRect(ox, oy, T, T);
    // 어두운 콘크리트 기둥/벽면 + 공동현관 유리문
    g.fillStyle = "#484d54";
    g.fillRect(ox, oy, T, 28);
    g.fillRect(ox, oy + T - 20, T, 20);
    // 좌측 주차 공간 그림자 아치
    g.fillStyle = "#23262b";
    g.fillRect(ox + 16, oy + 42, 130, T - 62);
    // 우측 공동현관(현관문 + 인터폰)
    g.fillStyle = "#5f6670";
    g.fillRect(ox + 164, oy + 42, 74, T - 62);
    g.fillStyle = "#3b4c5e";
    g.fillRect(ox + 172, oy + 52, 58, T - 82);
    eg.fillStyle = "#ffdf9e";
    eg.fillRect(ox + 174, oy + 54, 54, T - 86);
  }

  // (2,1) 붉은 벽돌 단색 (측면·난간·계단실)
  {
    const [ox, oy] = tileOrigin(2, 1);
    fillBrick(ox, oy, "#8d4332", "#4e342c", ["#8c4232", "#9a4b39", "#7f3b2c", "#a3523e"]);
  }

  // (3,1) 밝은 베이지/석재 단색 (측면·필로티 기둥·옥탑)
  {
    const [ox, oy] = tileOrigin(3, 1);
    fillStone(ox, oy, "#dfd9ce", "rgba(105,100,92,0.22)", 10, 5);
  }

  // (0,2) 한국식 옥상 초록 우레탄 방수 바닥
  {
    const [ox, oy] = tileOrigin(0, 2);
    g.fillStyle = "#2f7e58";
    g.fillRect(ox, oy, T, T);
    for (let i = 0; i < 420; i++) {
      g.fillStyle = rnd() < 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,0,0,0.06)";
      g.fillRect(ox + rnd() * T, oy + rnd() * T, 6 + rnd() * 24, 6 + rnd() * 24);
    }
    // 옥상 가장자리 배수구·이음새
    g.strokeStyle = "rgba(22,68,46,0.45)";
    g.lineWidth = 4;
    g.strokeRect(ox + 10, oy + 10, T - 20, T - 20);
    g.fillStyle = "#224d39";
    g.fillRect(ox + T - 36, oy + T - 36, 16, 16);
  }

  // (1,2) 지하 회색 콘크리트/돌 기단 (-6m)
  {
    const [ox, oy] = tileOrigin(1, 2);
    fillStone(ox, oy, "#6c7075", "rgba(38,40,44,0.35)", 8, 4);
    const grad = g.createLinearGradient(ox, oy, ox, oy + T);
    grad.addColorStop(0, "rgba(0,0,0,0.05)");
    grad.addColorStop(1, "rgba(0,0,0,0.32)");
    g.fillStyle = grad;
    g.fillRect(ox, oy, T, T);
  }

  // (2,2) 박공지붕 기와/슁글 (적갈색)
  {
    const [ox, oy] = tileOrigin(2, 2);
    g.fillStyle = "#7a382c";
    g.fillRect(ox, oy, T, T);
    const rows = 14;
    const rh = T / rows;
    for (let r = 0; r < rows; r++) {
      const y = oy + r * rh;
      g.fillStyle = r % 2 ? "#843e31" : "#703227";
      g.fillRect(ox, y, T, rh - 1.5);
      g.fillStyle = "rgba(0,0,0,0.22)";
      g.fillRect(ox, y + rh - 2, T, 2);
      for (let x = ox + (r % 2) * 14; x < ox + T; x += 28) {
        g.fillRect(x, y, 1.5, rh);
      }
    }
  }

  // (3,2) 상가 어닝 줄무늬 (빨강/크림 스트라이프)
  {
    const [ox, oy] = tileOrigin(3, 2);
    const stripes = 12;
    const sw = T / stripes;
    for (let i = 0; i < stripes; i++) {
      g.fillStyle = i % 2 === 0 ? "#c84638" : "#f1eadf";
      g.fillRect(ox + i * sw, oy, sw + 0.5, T);
    }
    const grad = g.createLinearGradient(ox, oy, ox, oy + T);
    grad.addColorStop(0, "rgba(255,255,255,0.12)");
    grad.addColorStop(1, "rgba(0,0,0,0.22)");
    g.fillStyle = grad;
    g.fillRect(ox, oy, T, T);
  }

  // (0,3) 파란 플라스틱 물탱크 (수평 리브)
  {
    const [ox, oy] = tileOrigin(0, 3);
    g.fillStyle = "#1f6ec4";
    g.fillRect(ox, oy, T, T);
    for (let y = oy + 24; y < oy + T; y += 36) {
      g.fillStyle = "rgba(255,255,255,0.22)";
      g.fillRect(ox, y, T, 5);
      g.fillStyle = "rgba(10,38,76,0.28)";
      g.fillRect(ox, y + 5, T, 5);
    }
  }

  // (1,3) 콘크리트 난간 두겁/회색 옥상
  {
    const [ox, oy] = tileOrigin(1, 3);
    fillStone(ox, oy, "#a9aba8", "rgba(70,72,70,0.22)", 6, 6);
  }

  // (2,3) 어두운 스투코 측벽 + 수직 배수관
  {
    const [ox, oy] = tileOrigin(2, 3);
    fillStone(ox, oy, "#b6b2a8", "rgba(75,72,68,0.24)", 10, 4);
    g.fillStyle = "#6c7278";
    g.fillRect(ox + T - 32, oy, 8, T);
    g.fillStyle = "rgba(0,0,0,0.22)";
    g.fillRect(ox + T - 24, oy, 4, T);
  }

  // (3,3) 단독주택 따뜻한 벽돌 + 2층 창문 + 하부 화강석 걸레받이
  {
    const [ox, oy] = tileOrigin(3, 3);
    fillBrick(ox, oy, "#b36c49", "#694a3a", ["#b8704d", "#a66242", "#c27a56", "#9c593b"]);
    // 하단 20% 회색 화강석 걸레받이
    g.fillStyle = "#8a8984";
    g.fillRect(ox, oy + T * 0.82, T, T * 0.18);
    drawWindows(ox, oy, 2, 2, { padTop: 18, padBot: 54, winRatioW: 0.56, winRatioH: 0.54, acUnits: false, litChance: 0.55 });
  }

  // ── 5층 한국형 다세대 필로티 빌라 전용 타일 (col 4~7, row 0~1) ──
  // 2~5층 중립 석재 외벽 + 계단실 수직 유리띠 헬퍼 (instanceColor 틴트로 동마다 자연스럽게 색상 변형)
  function drawPilotiVillaFacade(ox, oy, stairCol) {
    fillStone(ox, oy, "#eeece7", "rgba(95,92,88,0.22)", 16, 6);
    const padX = 12, floors = 4, cols = 4;
    const cellH = T / floors, cellW = (T - padX * 2) / cols;
    for (let f = 0; f < floors; f++) {
      const fy = oy + f * cellH;
      if (f > 0) {
        g.fillStyle = "rgba(110,108,104,0.34)";
        g.fillRect(ox, fy - 1.5, T, 3.5);
      }
      for (let c = 0; c < cols; c++) {
        const cx = ox + padX + c * cellW;
        if (c === stairCol) {
          const sx = cx + cellW * 0.24, sw = cellW * 0.52;
          g.fillStyle = "#262b32";
          g.fillRect(sx, fy + 2, sw, cellH - 3);
          g.fillStyle = "#485d72";
          g.fillRect(sx + 2.5, fy + 4, sw - 5, cellH - 7);
          g.fillStyle = "#262b32";
          g.fillRect(sx + 2, fy + cellH * 0.5, sw - 4, 2);
          eg.fillStyle = "#e6effa";
          eg.fillRect(sx + 3.5, fy + 6, sw - 7, cellH - 12);
          continue;
        }
        const winW = cellW * 0.72, winH = cellH * 0.58;
        const wx = cx + (cellW - winW) * 0.5, wy = fy + (cellH - winH) * 0.44;
        g.fillStyle = "rgba(0,0,0,0.22)";
        g.fillRect(wx - 2, wy - 2, winW + 4, winH + 4);
        g.fillStyle = "#292e35";
        g.fillRect(wx, wy, winW, winH);
        const gl = g.createLinearGradient(wx, wy, wx, wy + winH);
        gl.addColorStop(0, "#3f5368");
        gl.addColorStop(0.55, "#283645");
        gl.addColorStop(1, "#46596d");
        g.fillStyle = gl;
        g.fillRect(wx + 2.5, wy + 2.5, winW - 5, winH - 5);
        if (rnd() < 0.55) {
          g.fillStyle = "rgba(238,236,228,0.22)";
          g.fillRect(wx + 3, wy + 3, (winW - 6) * 0.36, winH - 6);
        }
        g.fillStyle = "#292e35";
        g.fillRect(wx + winW * 0.5 - 1, wy + 2, 2, winH - 4);
        g.fillStyle = "rgba(45,52,60,0.78)";
        g.fillRect(wx - 1, wy + winH * 0.66, winW + 2, 2.2);
        for (let rx = wx + 2; rx < wx + winW - 2; rx += 7) g.fillRect(rx, wy + winH * 0.66, 1.2, winH * 0.34);
        g.fillStyle = "#cbc8c0";
        g.fillRect(wx - 2, wy + winH, winW + 4, 3);
        if (rnd() < 0.3 && wx + winW + 10 < ox + T - 4) {
          g.fillStyle = "#d9d7d0";
          g.fillRect(wx + winW + 3, wy + winH - 11, 8, 10);
        }
        if (rnd() < 0.52) {
          const warmPal = ["#ffd27d", "#ffe39f", "#ffca66", "#fff0c8"];
          eg.fillStyle = warmPal[Math.floor(rnd() * warmPal.length)];
          eg.fillRect(wx + 3, wy + 3, winW - 6, winH - 6);
          eg.fillStyle = "#1a140c";
          eg.fillRect(wx + winW * 0.5 - 1, wy + 2, 2, winH - 4);
        }
      }
    }
  }
  // (4,0) 2~5층 정면 (우측 수직 계단실 유리띠)
  { const [ox, oy] = tileOrigin(4, 0); drawPilotiVillaFacade(ox, oy, 3); }
  // (5,0) 2~5층 정면 (좌측 수직 계단실 유리띠)
  { const [ox, oy] = tileOrigin(5, 0); drawPilotiVillaFacade(ox, oy, 0); }
  // (6,0) 1층 유리 엘베홀 전면 (자동 유리문 + 다크 프레임 + 인터폰/우편함 + 야간 로비 조명)
  {
    const [ox, oy] = tileOrigin(6, 0);
    g.fillStyle = "#2c3138";
    g.fillRect(ox, oy, T, T);
    g.fillStyle = "#1e2228";
    g.fillRect(ox + 8, oy + 8, T - 16, 36);
    g.fillStyle = "#cfd5dd";
    g.fillRect(ox + 56, oy + 20, T - 112, 10);
    const gx = ox + 16, gy = oy + 52, gw = T - 32, gh = T - 62;
    const lobbyGrad = g.createLinearGradient(gx, gy, gx, gy + gh);
    lobbyGrad.addColorStop(0, "#6c849c");
    lobbyGrad.addColorStop(0.45, "#465b70");
    lobbyGrad.addColorStop(1, "#2a3542");
    g.fillStyle = lobbyGrad;
    g.fillRect(gx, gy, gw, gh);
    g.strokeStyle = "#1f242b";
    g.lineWidth = 6;
    g.strokeRect(gx + 34, gy + 12, gw - 68, gh - 14);
    g.fillStyle = "#1f242b";
    g.fillRect(ox + T * 0.5 - 2, gy + 12, 4, gh - 14);
    g.fillStyle = "rgba(235,242,250,0.45)";
    g.fillRect(gx + 36, gy + gh * 0.52, gw - 72, 12);
    g.fillStyle = "#48505a";
    g.fillRect(gx + gw - 28, gy + 44, 22, 68);
    g.fillStyle = "#9fb4c8";
    g.fillRect(gx + gw - 24, gy + 50, 14, 16);
    eg.fillStyle = "#ffe5a8";
    eg.fillRect(gx + 6, gy + 6, gw - 12, gh - 12);
    eg.fillStyle = "#221a10";
    eg.fillRect(ox + T * 0.5 - 2.5, gy + 10, 5, gh - 12);
    eg.fillRect(gx + 32, gy + 10, 5, gh - 12);
    eg.fillRect(gx + gw - 37, gy + 10, 5, gh - 12);
  }
  // (7,0) 1층 필로티 주차장 내부 벽 (어두운 콘크리트 + 주차선 + 안전띠 + 천장 LED 센서등)
  {
    const [ox, oy] = tileOrigin(7, 0);
    g.fillStyle = "#2b2f35";
    g.fillRect(ox, oy, T, T);
    g.fillStyle = "#3c4149";
    g.fillRect(ox, oy, T, 26);
    g.fillStyle = "#e6eef8";
    g.fillRect(ox + 42, oy + 14, 56, 7);
    g.fillRect(ox + 158, oy + 14, 56, 7);
    eg.fillStyle = "#dceaff";
    eg.fillRect(ox + 42, oy + 14, 56, 7);
    eg.fillRect(ox + 158, oy + 14, 56, 7);
    g.fillStyle = "#1f2328";
    g.fillRect(ox + 14, oy + 36, T - 28, T - 58);
    g.fillStyle = "#c99b2e";
    g.fillRect(ox, oy + T - 38, T, 8);
    g.fillStyle = "rgba(235,238,242,0.75)";
    g.fillRect(ox + T * 0.34, oy + T - 26, 4, 24);
    g.fillRect(ox + T * 0.67, oy + T - 26, 4, 24);
  }
  // (4,1) 1층 주차장 전면 캐노피 (다크 차콜 알루미늄 프레임 + 반투명 유리 리브)
  {
    const [ox, oy] = tileOrigin(4, 1);
    g.fillStyle = "#262b33";
    g.fillRect(ox, oy, T, T);
    const panes = 6, pw = (T - 20) / panes;
    for (let i = 0; i < panes; i++) {
      const px = ox + 10 + i * pw;
      const cg = g.createLinearGradient(px, oy + 14, px, oy + T - 14);
      cg.addColorStop(0, "#4c5d6e");
      cg.addColorStop(0.5, "#364454");
      cg.addColorStop(1, "#2a3542");
      g.fillStyle = cg;
      g.fillRect(px + 3, oy + 14, pw - 6, T - 28);
    }
    g.fillStyle = "#5b6470";
    g.fillRect(ox, oy + T - 12, T, 12);
  }
  // (5,1) 2~5층 중립 석재 측벽 + 수직 배수관
  {
    const [ox, oy] = tileOrigin(5, 1);
    fillStone(ox, oy, "#e8e6e0", "rgba(95,92,88,0.22)", 14, 4);
    g.fillStyle = "#6c727a";
    g.fillRect(ox + T - 30, oy, 7, T);
    g.fillStyle = "rgba(0,0,0,0.2)";
    g.fillRect(ox + T - 23, oy, 3, T);
  }
  // (6,1) 1층 어두운 화강석 필로티 기둥·코어 외벽
  {
    const [ox, oy] = tileOrigin(6, 1);
    fillStone(ox, oy, "#474c54", "rgba(32,35,40,0.32)", 10, 4);
  }
  // (7,1) 옥탑 엘리베이터 기계실 외벽 (환기 루버 포함)
  {
    const [ox, oy] = tileOrigin(7, 1);
    fillStone(ox, oy, "#dfddd7", "rgba(95,92,88,0.22)", 8, 4);
    g.fillStyle = "#3c434d";
    g.fillRect(ox + 48, oy + 52, T - 96, 48);
    for (let y = oy + 58; y < oy + 94; y += 8) {
      g.fillStyle = "#5f6874";
      g.fillRect(ox + 52, y, T - 104, 3);
    }
  }

  const map = new THREE.CanvasTexture(colCanvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;
  map.needsUpdate = true;

  const emissiveMap = new THREE.CanvasTexture(emCanvas);
  emissiveMap.colorSpace = THREE.SRGBColorSpace;
  emissiveMap.anisotropy = 4;
  emissiveMap.needsUpdate = true;

  return { map, emissiveMap };
}

// ── 2) UV 매핑된 저폴리 지오메트리 조립 유틸 ──
const UV_PAD_U = 3 / (ATLAS_COLS * 256);
const UV_PAD_V = 3 / (ATLAS_ROWS * 256);
function tileUVRect(tile) {
  const [col, row] = tile;
  const su = 1 / ATLAS_COLS;
  const sv = 1 / ATLAS_ROWS;
  return {
    u0: col * su + UV_PAD_U,
    u1: (col + 1) * su - UV_PAD_U,
    v0: 1 - (row + 1) * sv + UV_PAD_V,
    v1: 1 - row * sv - UV_PAD_V,
  };
}

// BoxGeometry 면 순서: 0:+X(우), 1:-X(좌), 2:+Y(위), 3:-Y(아래), 4:+Z(앞), 5:-Z(뒤)
function makeBoxPart(w, h, d, cx, cy, cz, faceTiles) {
  const geo = new THREE.BoxGeometry(w, h, d);
  const uv = geo.attributes.uv;
  // BoxGeometry는 면당 정점 4개씩(총 24개)
  for (let f = 0; f < 6; f++) {
    const tile = Array.isArray(faceTiles[0]) ? faceTiles[f] : faceTiles;
    const { u0, u1, v0, v1 } = tileUVRect(tile);
    for (let k = 0; k < 4; k++) {
      const idx = f * 4 + k;
      const u = uv.getX(idx);
      const v = uv.getY(idx);
      uv.setXY(idx, u0 + u * (u1 - u0), v0 + v * (v1 - v0));
    }
  }
  geo.translate(cx, cy, cz);
  const nonIdx = geo.toNonIndexed();
  geo.dispose();
  return nonIdx;
}

// 박공지붕(삼각 프리즘: 용마루가 X축 방향, 경사면이 +Z/-Z, 삼각 박공면이 +X/-X)
function makeGableRoofPart(w, h, d, cx, baseY, cz, roofTile, wallTile) {
  const hw = w * 0.5;
  const hd = d * 0.5;
  const y0 = baseY;
  const y1 = baseY + h;
  const pos = [];
  const uvs = [];
  const rR = tileUVRect(roofTile);
  const wR = tileUVRect(wallTile);

  const pushTri = (a, b, c, ua, ub, uc) => {
    pos.push(a[0], a[1], a[2], b[0], b[1], b[2], c[0], c[1], c[2]);
    uvs.push(ua[0], ua[1], ub[0], ub[1], uc[0], uc[1]);
  };
  const pushQuad = (p0, p1, p2, p3, rect) => {
    const t0 = [rect.u0, rect.v0];
    const t1 = [rect.u1, rect.v0];
    const t2 = [rect.u1, rect.v1];
    const t3 = [rect.u0, rect.v1];
    pushTri(p0, p1, p2, t0, t1, t2);
    pushTri(p0, p2, p3, t0, t2, t3);
  };

  // 앞 경사면 (+Z)
  pushQuad([cx - hw, y0, cz + hd], [cx + hw, y0, cz + hd], [cx + hw, y1, cz], [cx - hw, y1, cz], rR);
  // 뒤 경사면 (-Z)
  pushQuad([cx + hw, y0, cz - hd], [cx - hw, y0, cz - hd], [cx - hw, y1, cz], [cx + hw, y1, cz], rR);
  // 우측 삼각 박공 (+X)
  pushTri(
    [cx + hw, y0, cz + hd], [cx + hw, y0, cz - hd], [cx + hw, y1, cz],
    [wR.u0, wR.v0], [wR.u1, wR.v0], [(wR.u0 + wR.u1) * 0.5, wR.v1]
  );
  // 좌측 삼각 박공 (-X)
  pushTri(
    [cx - hw, y0, cz - hd], [cx - hw, y0, cz + hd], [cx - hw, y1, cz],
    [wR.u0, wR.v0], [wR.u1, wR.v0], [(wR.u0 + wR.u1) * 0.5, wR.v1]
  );
  // 처마 아랫면 (-Y)
  pushQuad([cx - hw, y0, cz - hd], [cx + hw, y0, cz - hd], [cx + hw, y0, cz + hd], [cx - hw, y0, cz + hd], wR);

  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uvs, 2));
  geo.computeVertexNormals();
  return geo;
}

// 파란 물탱크용 원기둥
function makeCylinderPart(radius, h, segs, cx, cy, cz, tile) {
  const geo = new THREE.CylinderGeometry(radius, radius, h, segs);
  const { u0, u1, v0, v1 } = tileUVRect(tile);
  const uv = geo.attributes.uv;
  for (let i = 0; i < uv.count; i++) {
    uv.setXY(i, u0 + uv.getX(i) * (u1 - u0), v0 + uv.getY(i) * (v1 - v0));
  }
  geo.translate(cx, cy, cz);
  const nonIdx = geo.toNonIndexed();
  geo.dispose();
  return nonIdx;
}

// 옥상 4면 난간(파라펫) 공통 생성
function addParapet(parts, w, d, roofY, h, t, wallTile, capTile) {
  const faces = [wallTile, wallTile, capTile, wallTile, wallTile, wallTile];
  parts.push(makeBoxPart(w, h, t, 0, roofY + h * 0.5, d * 0.5 - t * 0.5, faces));
  parts.push(makeBoxPart(w, h, t, 0, roofY + h * 0.5, -d * 0.5 + t * 0.5, faces));
  parts.push(makeBoxPart(t, h, d - t * 2, w * 0.5 - t * 0.5, roofY + h * 0.5, 0, faces));
  parts.push(makeBoxPart(t, h, d - t * 2, -w * 0.5 + t * 0.5, roofY + h * 0.5, 0, faces));
}

// ── 3) 한국형 주택 원형 6종 지오메트리 생성 ──
const T_BRICK_WIN = [0, 0];
const T_STONE_WIN = [1, 0];
const T_STUCCO_WIN = [2, 0];
const T_BRICK2_WIN = [3, 0];
const T_SHOP_1F = [0, 1];
const T_PILOTI = [1, 1];
const T_BRICK = [2, 1];
const T_STONE = [3, 1];
const T_GREEN_ROOF = [0, 2];
const T_CONCRETE = [1, 2];
const T_SHINGLE = [2, 2];
const T_AWNING = [3, 2];
const T_WATER_TANK = [0, 3];
const T_CAP = [1, 3];
const T_SIDE_DARK = [2, 3];
const T_HOUSE_WIN = [3, 3];
// 5층 다세대 필로티 빌라 전용 타일 (col 4~7)
const T_VILLA_WIN_R = [4, 0];
const T_VILLA_WIN_L = [5, 0];
const T_VILLA_LOBBY = [6, 0];
const T_VILLA_PARK = [7, 0];
const T_VILLA_CANOPY = [4, 1];
const T_VILLA_SIDE = [5, 1];
const T_VILLA_DARK = [6, 1];
const T_VILLA_PENT = [7, 1];

function buildProceduralHouseGeometries() {
  const geos = [];

  // Type 0: 붉은 벽돌 구형 빌라 (4층, 10 × 8 × 12m)
  {
    const p = [];
    p.push(makeBoxPart(9.92, SKIRT_DEPTH, 7.92, 0, -SKIRT_DEPTH * 0.5, 0, T_CONCRETE));
    p.push(makeBoxPart(10.0, 12.0, 8.0, 0, 6.0, 0, [T_BRICK, T_BRICK, T_GREEN_ROOF, T_CONCRETE, T_BRICK_WIN, T_BRICK_WIN]));
    addParapet(p, 10.0, 8.0, 12.0, 0.85, 0.36, T_BRICK, T_CAP);
    // 계단실 돌출부
    p.push(makeBoxPart(3.1, 2.5, 3.2, 2.4, 13.25, -1.6, [T_BRICK, T_BRICK, T_CAP, T_BRICK, T_BRICK, T_BRICK]));
    geos.push(mergeGeometries(p, false));
    p.forEach((g) => g.dispose());
  }

  // Type 1: 베이지·회색 석재 신축 빌라 (5층, 12 × 9 × 15m, 1층 필로티 기둥)
  {
    const p = [];
    p.push(makeBoxPart(11.92, SKIRT_DEPTH, 8.92, 0, -SKIRT_DEPTH * 0.5, 0, T_CONCRETE));
    // 1층 필로티 코어(뒤쪽으로 들어감) + 전면 기둥 4개
    p.push(makeBoxPart(11.4, 3.1, 5.2, 0, 1.55, -1.8, [T_SIDE_DARK, T_SIDE_DARK, T_CAP, T_CONCRETE, T_PILOTI, T_SIDE_DARK]));
    for (const px of [-5.4, -1.8, 1.8, 5.4]) {
      p.push(makeBoxPart(0.66, 3.1, 0.66, px, 1.55, 3.9, T_STONE));
    }
    // 2~5층 본체
    p.push(makeBoxPart(12.0, 11.9, 9.0, 0, 3.1 + 11.9 * 0.5, 0, [T_STONE, T_STONE, T_GREEN_ROOF, T_CAP, T_STONE_WIN, T_STONE_WIN]));
    addParapet(p, 12.0, 9.0, 15.0, 0.9, 0.36, T_STONE, T_CAP);
    p.push(makeBoxPart(3.3, 2.6, 3.2, -2.6, 16.3, -1.9, [T_STONE, T_STONE, T_CAP, T_STONE, T_STONE, T_STONE]));
    geos.push(mergeGeometries(p, false));
    p.forEach((g) => g.dispose());
  }

  // Type 2: 1층 상가 + 2~3층 주택 근생 (3층, 11 × 9 × 10m)
  {
    const p = [];
    p.push(makeBoxPart(10.92, SKIRT_DEPTH, 8.92, 0, -SKIRT_DEPTH * 0.5, 0, T_CONCRETE));
    // 1층 상가
    p.push(makeBoxPart(11.0, 3.5, 9.0, 0, 1.75, 0, [T_SIDE_DARK, T_SIDE_DARK, T_CAP, T_CONCRETE, T_SHOP_1F, T_SIDE_DARK]));
    // 1층 어닝 캐노피 돌출
    p.push(makeBoxPart(10.6, 0.42, 1.15, 0, 2.55, 4.95, [T_AWNING, T_AWNING, T_AWNING, T_CAP, T_AWNING, T_AWNING]));
    // 2~3층 주거부
    p.push(makeBoxPart(11.0, 6.5, 9.0, 0, 3.5 + 6.5 * 0.5, 0, [T_BRICK, T_BRICK, T_GREEN_ROOF, T_CAP, T_BRICK2_WIN, T_BRICK2_WIN]));
    addParapet(p, 11.0, 9.0, 10.0, 0.8, 0.34, T_BRICK, T_CAP);
    p.push(makeBoxPart(2.8, 2.1, 2.8, 2.6, 11.05, -2.0, [T_BRICK, T_BRICK, T_CAP, T_BRICK, T_BRICK, T_BRICK]));
    geos.push(mergeGeometries(p, false));
    p.forEach((g) => g.dispose());
  }

  // Type 3: 빨간·갈색 박공지붕 단독주택 (2층, 9 × 8 × 7.5m)
  {
    const p = [];
    p.push(makeBoxPart(8.92, SKIRT_DEPTH, 7.92, 0, -SKIRT_DEPTH * 0.5, 0, T_CONCRETE));
    p.push(makeBoxPart(9.0, 5.4, 8.0, 0, 2.7, 0, [T_BRICK, T_BRICK, T_CAP, T_CONCRETE, T_HOUSE_WIN, T_HOUSE_WIN]));
    // 박공지붕 (처마 돌출)
    p.push(makeGableRoofPart(9.8, 2.35, 8.9, 0, 5.35, 0, T_SHINGLE, T_BRICK));
    // 작은 현관 캐노피 + 대문 기둥 2개
    p.push(makeBoxPart(2.6, 0.28, 1.1, 0, 2.55, 4.45, T_CAP));
    p.push(makeBoxPart(0.42, 2.4, 0.42, -1.1, 1.2, 4.75, T_BRICK));
    p.push(makeBoxPart(0.42, 2.4, 0.42, 1.1, 1.2, 4.75, T_BRICK));
    geos.push(mergeGeometries(p, false));
    p.forEach((g) => g.dispose());
  }

  // Type 4: 옥탑방 + 파란 물탱크 다가구 주택 (3층+옥탑, 10 × 9 × 11m)
  {
    const p = [];
    p.push(makeBoxPart(9.92, SKIRT_DEPTH, 8.92, 0, -SKIRT_DEPTH * 0.5, 0, T_CONCRETE));
    p.push(makeBoxPart(10.0, 8.8, 9.0, 0, 4.4, 0, [T_SIDE_DARK, T_SIDE_DARK, T_GREEN_ROOF, T_CONCRETE, T_STUCCO_WIN, T_STUCCO_WIN]));
    addParapet(p, 10.0, 9.0, 8.8, 0.85, 0.34, T_STONE, T_CAP);
    // 옥탑방 + 지붕 판
    p.push(makeBoxPart(4.8, 2.35, 4.4, -1.7, 8.8 + 1.175, -1.2, [T_STONE, T_STONE, T_CAP, T_STONE, T_BRICK2_WIN, T_STONE]));
    p.push(makeBoxPart(5.2, 0.24, 4.8, -1.7, 11.27, -1.2, T_CAP));
    // 파란 물탱크 + 받침대
    p.push(makeBoxPart(1.4, 0.55, 1.4, 2.7, 9.075, -2.1, T_CONCRETE));
    p.push(makeCylinderPart(0.72, 1.45, 8, 2.7, 9.35 + 0.725, -2.1, T_WATER_TANK));
    geos.push(mergeGeometries(p, false));
    p.forEach((g) => g.dispose());
  }

  // Type 5: 좁고 긴 골목 연립주택 (3층, 14 × 7 × 9.5m)
  {
    const p = [];
    p.push(makeBoxPart(13.92, SKIRT_DEPTH, 6.92, 0, -SKIRT_DEPTH * 0.5, 0, T_CONCRETE));
    p.push(makeBoxPart(14.0, 9.5, 7.0, 0, 4.75, 0, [T_BRICK, T_BRICK, T_GREEN_ROOF, T_CONCRETE, T_STUCCO_WIN, T_STUCCO_WIN]));
    // 2·3층 베란다 수평 돌출 띠
    p.push(makeBoxPart(13.7, 0.22, 0.42, 0, 3.2, 3.62, T_CAP));
    p.push(makeBoxPart(13.7, 0.22, 0.42, 0, 6.35, 3.62, T_CAP));
    addParapet(p, 14.0, 7.0, 9.5, 0.8, 0.34, T_STONE, T_CAP);
    p.push(makeBoxPart(3.1, 2.2, 2.7, 0, 10.6, -1.5, [T_STONE, T_STONE, T_CAP, T_STONE, T_STONE, T_STONE]));
    geos.push(mergeGeometries(p, false));
    p.forEach((g) => g.dispose());
  }

  // Types 6~8: 한국형 5층 다세대 필로티 빌라 3종 (1층 개방형 필로티 주차장 + 전면 주차 캐노피 + 유리 엘베홀 + 2~5층 + 옥탑 엘베실)
  function addPilotiVillaType(w, d, lobbyMode, frontTile) {
    const p = [];
    const h1 = 3.2;   // 1층 필로티 주차장·엘베홀
    const h25 = 11.8; // 2~5층 주거부 (총 15.0m)
    const topY = h1 + h25;

    // 지하 콘크리트 기단 (-6m)
    p.push(makeBoxPart(w - 0.12, SKIRT_DEPTH, d - 0.12, 0, -SKIRT_DEPTH * 0.5, 0, T_CONCRETE));

    // 1층 필로티 주차장 뒤쪽 코어벽 (주차 베이 공간 확보)
    const coreD = d * 0.48;
    const coreZ = -d * 0.5 + coreD * 0.5;
    p.push(makeBoxPart(w - 0.4, h1, coreD, 0, h1 * 0.5, coreZ, [T_VILLA_DARK, T_VILLA_DARK, T_CAP, T_CONCRETE, T_VILLA_PARK, T_VILLA_DARK]));

    // 1층 유리 엘베홀 코어 (우측 / 좌측 / 중앙)
    const lobbyW = 3.3, lobbyD = d * 0.46;
    const lobbyX = lobbyMode === "right" ? (w * 0.5 - lobbyW * 0.5 - 0.35)
                 : lobbyMode === "left"  ? (-w * 0.5 + lobbyW * 0.5 + 0.35)
                 : 0;
    const lobbyZ = d * 0.5 - lobbyD * 0.5 - 0.55;
    p.push(makeBoxPart(lobbyW, h1, lobbyD, lobbyX, h1 * 0.5, lobbyZ, [T_VILLA_DARK, T_VILLA_DARK, T_CAP, T_CONCRETE, T_VILLA_LOBBY, T_VILLA_DARK]));

    // 1층 전면 필로티 기둥 (주차 공간 앞쪽 개방 + 어두운 화강석 기둥)
    const colZ = d * 0.5 - 0.55;
    const colXs = lobbyMode === "center"
      ? [-w * 0.5 + 0.45, -w * 0.26, w * 0.26, w * 0.5 - 0.45]
      : [-w * 0.5 + 0.45, -w * 0.16, w * 0.16, w * 0.5 - 0.45];
    for (const cx of colXs) {
      if (Math.abs(cx - lobbyX) < lobbyW * 0.5 + 0.25) continue;
      p.push(makeBoxPart(0.56, h1, 0.56, cx, h1 * 0.5, colZ, T_VILLA_DARK));
    }

    // 1층 주차장 + 엘베홀 전면 돌출 캐노피 (다크 프레임 + 반투명 유리 리브 지붕 + 슬림 지지 기둥)
    const canD = 1.45;
    const canZ = d * 0.5 + canD * 0.5 - 0.05;
    p.push(makeBoxPart(w - 0.2, 0.22, canD, 0, h1 - 0.12, canZ, [T_VILLA_DARK, T_VILLA_DARK, T_VILLA_CANOPY, T_VILLA_DARK, T_VILLA_DARK, T_VILLA_DARK]));
    p.push(makeBoxPart(w - 0.14, 0.26, 0.14, 0, h1 - 0.14, d * 0.5 + canD - 0.08, T_VILLA_DARK));
    for (const sx of [-w * 0.5 + 0.45, lobbyX - lobbyW * 0.46, lobbyX + lobbyW * 0.46, w * 0.5 - 0.45]) {
      p.push(makeBoxPart(0.16, h1 - 0.22, 0.16, sx, (h1 - 0.22) * 0.5, d * 0.5 + canD - 0.16, T_VILLA_DARK));
    }

    // 2~5층 주거부 본체 (instanceColor 틴트로 동마다 은은하게 색상 변형)
    p.push(makeBoxPart(w, h25, d, 0, h1 + h25 * 0.5, 0, [T_VILLA_SIDE, T_VILLA_SIDE, T_GREEN_ROOF, T_VILLA_DARK, frontTile, T_STONE_WIN]));
    // 2층 하부·5층 상부 수평 석재 몰딩 띠
    p.push(makeBoxPart(w + 0.18, 0.22, d + 0.18, 0, h1 + 0.11, 0, T_CAP));
    p.push(makeBoxPart(w + 0.22, 0.24, d + 0.22, 0, topY - 0.12, 0, T_CAP));

    addParapet(p, w, d, topY, 0.85, 0.34, T_VILLA_SIDE, T_CAP);

    // 옥탑 엘리베이터 기계실 (1층 엘베홀 바로 위 수직 정렬)
    p.push(makeBoxPart(3.2, 2.5, 3.1, lobbyX, topY + 1.25, Math.min(0, lobbyZ - 1.2), [T_VILLA_PENT, T_VILLA_PENT, T_CAP, T_CAP, T_VILLA_PENT, T_VILLA_PENT]));
    p.push(makeBoxPart(3.5, 0.22, 3.4, lobbyX, topY + 2.61, Math.min(0, lobbyZ - 1.2), T_CAP));

    geos.push(mergeGeometries(p, false));
    p.forEach((g) => g.dispose());
  }
  addPilotiVillaType(13.0, 9.6, "right",  T_VILLA_WIN_R); // Type 6: 우측 엘베홀 5층 다세대 빌라
  addPilotiVillaType(11.6, 9.2, "left",   T_VILLA_WIN_L); // Type 7: 좌측 엘베홀 5층 다세대 빌라
  addPilotiVillaType(14.4, 9.6, "center", T_VILLA_WIN_R); // Type 8: 중앙 엘베홀 5층 다세대 빌라

  return geos;
}

// ── 4) 도로 설정(r.houses) 기반 실시간 자동 배치 생성기 ──
// 맵 에디터에서 도로의 "🏘️ 주변 주택 자동생성"(houses: true | "left" | "right", houseRows?: 1 | 2)을
// 켠 도로 주변에만 한국형 배경 주택을 결정론적으로 자동 배치한다.
// 기존 건물(PLACES)·모든 도로/보도·공원·평지/경사 구역·교차로·울타리·금파힐 단지·급경사를 자동 회피한다.
function makeRoadRng(r) {
  let s =
    (Math.round((r.a?.[0] || 0) * 10) * 73856093) ^
    (Math.round((r.a?.[1] || 0) * 10) * 19349663) ^
    (Math.round((r.b?.[0] || 0) * 10) * 83492791) ^
    (Math.round((r.b?.[1] || 0) * 10) * 2971215073);
  s = (s >>> 0) || 20261203;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

function sampleRoadPoly(r) {
  const ax = r.a[0], az = r.a[1], bx = r.b[0], bz = r.b[1];
  if (!r.curve) return [[ax, az], [bx, bz]];
  const cx = r.curve[0], cz = r.curve[1];
  const len = Math.hypot(cx - ax, cz - az) + Math.hypot(bx - cx, bz - cz);
  const steps = Math.max(4, Math.min(24, Math.ceil(len / 10)));
  const pts = [];
  for (let i = 0; i <= steps; i++) {
    const t = i / steps;
    const u = 1 - t;
    pts.push([
      u * u * ax + 2 * u * t * cx + t * t * bx,
      u * u * az + 2 * u * t * cz + t * t * bz,
    ]);
  }
  return pts;
}

function pointInPoly2DLocal(x, z, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], zi = poly[i][1];
    const xj = poly[j][0], zj = poly[j][1];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) inside = !inside;
  }
  return inside;
}

function distPtSegSq(px, pz, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az;
  const lenSq = dx * dx + dz * dz;
  if (lenSq < 1e-9) return (px - ax) ** 2 + (pz - az) ** 2;
  let t = ((px - ax) * dx + (pz - az) * dz) / lenSq;
  if (t < 0) t = 0; else if (t > 1) t = 1;
  const cx = ax + t * dx, cz = az + t * dz;
  return (px - cx) ** 2 + (pz - cz) ** 2;
}

function makeHouseObb(cx, cz, hw, hd, rotRad) {
  const c = Math.cos(rotRad), s = Math.sin(rotRad);
  return {
    cx, cz, hw, hd, rot: rotRad, c, s,
    radius: Math.hypot(hw, hd),
    corners: [
      [cx + (-hw) * c + (-hd) * s, cz - (-hw) * s + (-hd) * c],
      [cx + hw * c + (-hd) * s, cz - hw * s + (-hd) * c],
      [cx + hw * c + hd * s, cz - hw * s + hd * c],
      [cx + (-hw) * c + hd * s, cz - (-hw) * s + hd * c],
    ],
  };
}

function obbIntersects(a, b) {
  const dx = a.cx - b.cx, dz = a.cz - b.cz;
  const rr = a.radius + b.radius;
  if (dx * dx + dz * dz > rr * rr) return false;
  const axes = [
    [a.c, -a.s], [a.s, a.c],
    [b.c, -b.s], [b.s, b.c],
  ];
  for (let i = 0; i < 4; i++) {
    const ax = axes[i][0], az = axes[i][1];
    let minA = Infinity, maxA = -Infinity;
    for (let k = 0; k < 4; k++) {
      const p = a.corners[k][0] * ax + a.corners[k][1] * az;
      if (p < minA) minA = p;
      if (p > maxA) maxA = p;
    }
    let minB = Infinity, maxB = -Infinity;
    for (let k = 0; k < 4; k++) {
      const p = b.corners[k][0] * ax + b.corners[k][1] * az;
      if (p < minB) minB = p;
      if (p > maxB) maxB = p;
    }
    if (maxA < minB || maxB < minA) return false;
  }
  return true;
}

export function generateBgHousesFromRoads({
  roads = [],
  places = [],
  parks = [],
  terrainShapes = [],
  intersectionZones = [],
  fences = [],
  getTerrainY = null,
  isForbidden = null,
  worldScale = 0.15,
  buildingFootprints = {},
  typeStyles = {},
  tintsCount = 8,
}) {
  const flaggedRoads = roads.filter(
    (r) => r && r.a && r.b && (r.houses === true || r.houses === "both" || r.houses === "left" || r.houses === "right")
  );
  if (!flaggedRoads.length) return [];

  // 1) 회피 다각형: 공원 · 평지/경사 구역 · 교차로 구역
  const exclusionPolys = [];
  for (const sh of terrainShapes) {
    if (sh?.pts?.length >= 3) exclusionPolys.push(sh.pts.map((p) => [p[0], p[1]]));
  }
  for (const iz of intersectionZones) {
    if (iz?.pts?.length >= 3) exclusionPolys.push(iz.pts.map((p) => [p[0], p[1]]));
  }
  for (const pk of parks) {
    if (pk?.pts?.length >= 3) {
      exclusionPolys.push(pk.pts.map((p) => [p[0], p[1]]));
    } else if (pk && pk.x != null && pk.w != null) {
      const hw = pk.w * 0.5 + 5, hd = (pk.d ?? pk.w) * 0.5 + 5;
      exclusionPolys.push([
        [pk.x - hw, pk.z - hd], [pk.x + hw, pk.z - hd],
        [pk.x + hw, pk.z + hd], [pk.x - hw, pk.z + hd],
      ]);
    }
  }

  // 2) 모든 도로/보도 회피 선분
  const roadSegs = [];
  for (const r of roads) {
    if (!r?.a || !r?.b) continue;
    const pts = sampleRoadPoly(r);
    const w = r.width || 10;
    const sw = r.sidewalk || 0;
    const clearHalf = w * 0.5 + Math.max(sw, w >= 20 ? 3.0 : 1.0) + 1.4;
    for (let i = 0; i < pts.length - 1; i++) {
      roadSegs.push({ ax: pts[i][0], az: pts[i][1], bx: pts[i + 1][0], bz: pts[i + 1][1], clearHalf });
    }
  }

  // 3) 울타리 회피 선분
  const fenceSegs = fences
    .filter((f) => f?.a && f?.b)
    .map((f) => ({ ax: f.a[0], az: f.a[1], bx: f.b[0], bz: f.b[1], clearHalf: 4.0 }));

  // 4) 기존 건물(PLACES) 회피 OBB
  const placeObbs = [];
  for (const p of places) {
    if (!p || !Number.isFinite(p.x) || !Number.isFinite(p.z)) continue;
    const fo = buildingFootprints[p.id];
    const st = typeStyles[p.type];
    const sr = p.scaleRatio ?? 1;
    let w = fo ? fo[0] : (st?.w ?? (p.type === "버스정류장" ? 6 : 14));
    let d = fo ? fo[1] : (st?.d ?? (p.type === "버스정류장" ? 5 : 12));
    if (!fo) {
      w *= sr;
      d *= sr;
    }
    const pad = p.type === "버스정류장" ? 4.0 : (p.type === "아파트" || p.type === "학교" ? 6.5 : 4.5);
    const rotRad = p.rotationDeg != null ? (p.rotationDeg * Math.PI) / 180 : (p.diagonal ? Math.PI / 4 : 0);
    placeObbs.push(makeHouseObb(p.x, p.z, w * 0.5 + pad, d * 0.5 + pad, rotRad));
  }

  const placedObbs = [];
  const generated = [];
  const W = worldScale;
  const MAX_SLOPE_WORLD = 5.2 * W; // 지하 기단(-6m) 안에 항상 잠기도록

  function canPlace(cx, cz, hw, hd, rotRad) {
    const obb = makeHouseObb(cx, cz, hw, hd, rotRad);
    const c = obb.corners;
    const testPts = [[cx, cz], c[0], c[1], c[2], c[3]];

    // 보호 구역 콜백 (금파힐 단지 등)
    if (isForbidden) {
      for (let i = 0; i < testPts.length; i++) {
        if (isForbidden(testPts[i][0] * W, testPts[i][1] * W)) return false;
      }
    }

    // 다각형 회피 (공원·평지/경사 구역·교차로)
    for (let pi = 0; pi < exclusionPolys.length; pi++) {
      const poly = exclusionPolys[pi];
      for (let i = 0; i < testPts.length; i++) {
        if (pointInPoly2DLocal(testPts[i][0], testPts[i][1], poly)) return false;
      }
    }

    // 도로·보도 회피 (중심 + 4모서리 + 4변 중점)
    const allPts = [
      ...testPts,
      [(c[0][0] + c[1][0]) * 0.5, (c[0][1] + c[1][1]) * 0.5],
      [(c[1][0] + c[2][0]) * 0.5, (c[1][1] + c[2][1]) * 0.5],
      [(c[2][0] + c[3][0]) * 0.5, (c[2][1] + c[3][1]) * 0.5],
      [(c[3][0] + c[0][0]) * 0.5, (c[3][1] + c[0][1]) * 0.5],
    ];
    for (let i = 0; i < roadSegs.length; i++) {
      const seg = roadSegs[i];
      const maxD = seg.clearHalf + obb.radius + 1;
      if (distPtSegSq(cx, cz, seg.ax, seg.az, seg.bx, seg.bz) > maxD * maxD) continue;
      const cSq = seg.clearHalf * seg.clearHalf;
      for (let k = 0; k < allPts.length; k++) {
        if (distPtSegSq(allPts[k][0], allPts[k][1], seg.ax, seg.az, seg.bx, seg.bz) < cSq) return false;
      }
    }

    // 울타리 회피
    for (let i = 0; i < fenceSegs.length; i++) {
      const seg = fenceSegs[i];
      const maxD = seg.clearHalf + obb.radius + 1;
      if (distPtSegSq(cx, cz, seg.ax, seg.az, seg.bx, seg.bz) > maxD * maxD) continue;
      const cSq = seg.clearHalf * seg.clearHalf;
      for (let k = 0; k < testPts.length; k++) {
        if (distPtSegSq(testPts[k][0], testPts[k][1], seg.ax, seg.az, seg.bx, seg.bz) < cSq) return false;
      }
    }

    // 기존 건물(PLACES) 회피
    for (let i = 0; i < placeObbs.length; i++) {
      if (obbIntersects(obb, placeObbs[i])) return false;
    }

    // 이미 놓인 배경 주택 회피 (+1.3m 골목 간격)
    const padded = makeHouseObb(cx, cz, hw + 1.3, hd + 1.3, rotRad);
    for (let i = 0; i < placedObbs.length; i++) {
      if (obbIntersects(padded, placedObbs[i])) return false;
    }

    // 실제 지형 경사 검증 (급경사 절벽 부유 방지)
    if (getTerrainY) {
      let minY = Infinity, maxY = -Infinity;
      for (let i = 0; i < testPts.length; i++) {
        const y = getTerrainY(testPts[i][0] * W, testPts[i][1] * W);
        if (!Number.isFinite(y)) return false;
        if (y < minY) minY = y;
        if (y > maxY) maxY = y;
      }
      if (maxY - minY > MAX_SLOPE_WORLD) return false;
    }

    return true;
  }

  function pickWeighted(rnd, pairs) {
    let sum = 0;
    for (const [, weight] of pairs) sum += weight;
    let v = rnd() * sum;
    for (const [val, weight] of pairs) {
      v -= weight;
      if (v <= 0) return val;
    }
    return pairs[pairs.length - 1][0];
  }

  for (const r of flaggedRoads) {
    const rnd = makeRoadRng(r);
    const randRange = (a, b) => a + (b - a) * rnd();
    const pts = sampleRoadPoly(r);
    const w = r.width || 10;
    const sw = r.sidewalk || 0;
    const isMain = w >= 20;
    const isVillaOnly = r.houseStyle === "villa";
    const sides = r.houses === "left" ? [-1] : r.houses === "right" ? [1] : [-1, 1];
    const maxTier = r.houseRows === 2 ? 2 : 1;

    for (let tier = 1; tier <= maxTier; tier++) {
      const stepBase = isVillaOnly ? 15.2 : (isMain ? 16.0 : 13.5);
      let carry = randRange(3.0, 7.0);
      for (let i = 0; i < pts.length - 1; i++) {
        const [ax, az] = pts[i], [bx, bz] = pts[i + 1];
        const segLen = Math.hypot(bx - ax, bz - az);
        if (segLen < 1) continue;
        const ux = (bx - ax) / segLen;
        const uz = (bz - az) / segLen;
        // A→B 기준 오른쪽(+1) 법선 = (-uz, +ux), 왼쪽(-1) 법선 = (+uz, -ux) (map_editor.html과 동일)
        const nx = -uz, nz = ux;

        for (let s = carry; s < segLen - 2.5; s += stepBase + randRange(-1.5, 2.8)) {
          const rx = ax + ux * s;
          const rz = az + uz * s;

          for (const side of sides) {
            if (tier === 2 && rnd() > 0.72) continue;
            const typeIdx = isVillaOnly
              ? pickWeighted(rnd, [[6, 0.42], [7, 0.36], [8, 0.22]])
              : isMain
                ? pickWeighted(rnd, [[2, 0.36], [6, 0.20], [7, 0.14], [1, 0.14], [0, 0.11], [5, 0.05]])
                : pickWeighted(rnd, [[0, 0.20], [1, 0.11], [2, 0.12], [3, 0.14], [4, 0.15], [5, 0.10], [6, 0.10], [7, 0.08]]);
            const T = BG_HOUSE_TYPES[typeIdx];
            const isPilotiVilla = typeIdx >= 6;
            const sx = Number(randRange(isPilotiVilla ? 0.92 : 0.86, isPilotiVilla ? 1.08 : 1.14).toFixed(2));
            // 5층 다세대 필로티 빌라는 1층 주차장+2~5층 비례가 망가지지 않도록 높이를 5층 규격 근처로 유지
            const sy = Number(randRange(isPilotiVilla ? 0.97 : 0.88, isPilotiVilla ? 1.03 : 1.16).toFixed(2));
            const sz = Number(randRange(isPilotiVilla ? 0.92 : 0.88, isPilotiVilla ? 1.06 : 1.12).toFixed(2));
            const hw = (T.w * sx) * 0.5;
            const hd = (T.d * sz) * 0.5;

            const canopyPad = isPilotiVilla ? 1.0 : 0;
            const baseOff = w * 0.5 + Math.max(sw, isMain ? 3.0 : 1.0) + hd + canopyPad + randRange(1.8, 3.4);
            const off = tier === 1 ? baseOff : baseOff + randRange(isVillaOnly ? 13.5 : 12.0, isVillaOnly ? 16.5 : 15.5);
            const cx = rx + nx * side * off;
            const cz = rz + nz * side * off;
            // 앞면(+Z)이 도로를 바라보도록 회전
            const rotRad = Math.atan2(-nx * side, -nz * side) + randRange(-0.04, 0.04);

            if (canPlace(cx, cz, hw, hd, rotRad)) {
              placedObbs.push(makeHouseObb(cx, cz, hw, hd, rotRad));
              generated.push([
                typeIdx,
                Number(cx.toFixed(1)),
                Number(cz.toFixed(1)),
                Math.round((rotRad * 180) / Math.PI),
                sx,
                sy,
                sz,
                Math.floor(rnd() * tintsCount),
              ]);
            }
          }
        }
        carry = Math.max(2.0, carry - segLen);
      }
    }
  }
  return generated;
}

// ── 5) 청크 기반 InstancedMesh 조립 & 가시성 컬링 ──
// 기본(방식 B): 프로시저럴 6종 원형 + 공용 1024×1024 아틀라스 + 야간 창문 발광 맵으로 즉시 렌더링.
// 방식 A 업그레이드: gltfLoader와 glbUrl("models/bg_houses.glb")를 넘기면 내부 house_0~house_5 메시로
// 교체할 수 있으며, 도로 자동 배치 및 수동 BG_HOUSES와 청크 컬링 로직은 그대로 재사용된다.
export function buildBgHouses({
  scene,
  getTerrainY,
  worldScale,
  timeListeners,
  bgHousesData = [],
  roads = [],
  places = [],
  parks = [],
  terrainShapes = [],
  intersectionZones = [],
  fences = [],
  isForbidden = null,
  buildingFootprints = {},
  typeStyles = {},
  tints = [0xffffff],
  gltfLoader = null,
  glbUrl = null,
  villaGlbUrl = null,
}) {
  const autoFromRoads = roads.length
    ? generateBgHousesFromRoads({
        roads,
        places,
        parks,
        terrainShapes,
        intersectionZones,
        fences,
        getTerrainY,
        isForbidden,
        worldScale,
        buildingFootprints,
        typeStyles,
        tintsCount: tints.length || 1,
      })
    : [];
  const allHouses = [...autoFromRoads, ...(Array.isArray(bgHousesData) ? bgHousesData : [])];

  if (!scene || !allHouses.length) {
    const emptyApi = {
      updateVisibility() {},
      setVisible() {},
      getStats: () => ({ totalHouses: 0, autoFromRoads: 0, totalChunks: 0, visibleDrawCalls: 0, visibleHouses: 0 }),
    };
    if (typeof window !== "undefined") window.__bgHouses = emptyApi;
    return emptyApi;
  }

  const W = worldScale;
  const { map, emissiveMap } = createBgHouseAtlases();
  const sharedMat = new THREE.MeshStandardMaterial({
    map,
    emissive: new THREE.Color(0xffcf7a),
    emissiveMap,
    emissiveIntensity: 0,
    roughness: 0.86,
    metalness: 0.04,
  });

  const geometries = buildProceduralHouseGeometries();
  geometries.forEach((geo) => geo.computeBoundingSphere());
  const group = new THREE.Group();
  group.name = "BgHousesGroup";
  scene.add(group);

  // (typeIdx, chunkX, chunkZ) 단위로 묶음
  const buckets = new Map();
  const tmpObj = new THREE.Object3D();
  const tintColors = tints.map((hex) => new THREE.Color(hex));

  // 5층 다세대 필로티 빌라 자리(type 6~8)는 villas_kr.glb의 12종(지붕 형태 3 × 외벽 4) 중 하나로 채운다.
  // 변종은 위치 해시로 정해 매번 같은 자리에 같은 빌라가 선다. 수동 BG_HOUSES에서 typeIdx 9~20을 쓰면 변종을 직접 고른다.
  const villaEntries = [];
  const useVillaGlb = !!(gltfLoader && villaGlbUrl);

  for (let i = 0; i < allHouses.length; i++) {
    const entry = allHouses[i];
    const typeIdx = entry[0] | 0;
    if (useVillaGlb && typeIdx >= VILLA_TYPE_FIRST && typeIdx < VILLA_GLB_FIRST + VILLA_GLB_COUNT) {
      villaEntries.push(entry);
      continue;
    }
    if (typeIdx < 0 || typeIdx >= geometries.length) continue;
    const rawX = entry[1];
    const rawZ = entry[2];
    const rotDeg = entry[3] || 0;
    const sx = entry[4] ?? 1;
    const sy = entry[5] ?? 1;
    const sz = entry[6] ?? 1;
    const tintIdx = (entry[7] ?? 0) % tintColors.length;

    const wx = rawX * W;
    const wz = rawZ * W;
    // 경사지에서는 중심 고도보다 아주 살짝(+0.15m) 올려 1층 현관이 언덕에 덜 파묻히고
    // 아래쪽은 내장 -6m 콘크리트 기단이 자연스럽게 드러나도록 처리
    const wy = getTerrainY(wx, wz) + 0.15 * W;

    tmpObj.position.set(wx, wy, wz);
    tmpObj.rotation.set(0, THREE.MathUtils.degToRad(rotDeg), 0);
    tmpObj.scale.set(sx * W, sy * W, sz * W);
    tmpObj.updateMatrix();

    const cx = Math.floor(wx / BG_HOUSE_CHUNK);
    const cz = Math.floor(wz / BG_HOUSE_CHUNK);
    const key = `${typeIdx}:${cx},${cz}`;
    let list = buckets.get(key);
    if (!list) {
      list = { typeIdx, items: [] };
      buckets.set(key, list);
    }
    list.items.push({ matrix: tmpObj.matrix.clone(), color: tintColors[tintIdx] });
  }

  const chunks = [];
  const addChunkMesh = (geo, mat, typeIdx, items) => {
    const mesh = new THREE.InstancedMesh(geo, mat, items.length);
    for (let i = 0; i < items.length; i++) {
      mesh.setMatrixAt(i, items[i].matrix);
      mesh.setColorAt(i, items[i].color);
    }
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.computeBoundingSphere();
    mesh.castShadow = false;
    mesh.receiveShadow = true;
    mesh.matrixAutoUpdate = false;
    mesh.updateMatrix();
    group.add(mesh);
    chunks.push({
      mesh,
      typeIdx,
      count: items.length,
      x: mesh.boundingSphere.center.x,
      z: mesh.boundingSphere.center.z,
      r: mesh.boundingSphere.radius,
    });
  };
  buckets.forEach(({ typeIdx, items }) => addChunkMesh(geometries[typeIdx], sharedMat, typeIdx, items));

  // ── 한국 필로티 빌라 GLB 12종: 파일 하나·재질 하나(아틀라스)라 변종×청크마다 드로우콜 1번 ──
  let villaMat = null;
  if (villaEntries.length) {
    const placeVillas = (geos, mat) => {
      const vb = new Map();
      for (const entry of villaEntries) {
        const typeIdx = entry[0] | 0;
        const rawX = entry[1], rawZ = entry[2];
        let variant;
        if (typeIdx >= VILLA_GLB_FIRST) variant = typeIdx - VILLA_GLB_FIRST;
        else {
          let hsh = (Math.imul(Math.round(rawX * 10), 73856093) ^ Math.imul(Math.round(rawZ * 10), 19349663)) >>> 0;
          hsh = Math.imul(hsh ^ (hsh >>> 15), 2246822519) >>> 0;
          variant = ((hsh ^ (hsh >>> 13)) >>> 0) % VILLA_GLB_COUNT;
        }
        const geo = geos ? geos[variant] : null;
        // GLB가 없으면(로드 실패) 원래 프로시저럴 6~8형으로 대신 세운다
        const fbType = typeIdx >= VILLA_GLB_FIRST ? VILLA_TYPE_FIRST + (variant % 3) : typeIdx;
        const T = BG_HOUSE_TYPES[typeIdx >= VILLA_GLB_FIRST ? VILLA_TYPE_FIRST : typeIdx];
        const sx = entry[4] ?? 1, sy = entry[5] ?? 1, sz = entry[6] ?? 1;
        const wx = rawX * W, wz = rawZ * W;
        tmpObj.position.set(wx, getTerrainY(wx, wz) + 0.15 * W, wz);
        tmpObj.rotation.set(0, THREE.MathUtils.degToRad(entry[3] || 0), 0);
        if (geo) tmpObj.scale.set(((T.w * sx) / VILLA_GLB_W) * W, sy * W, ((T.d * sz) / VILLA_GLB_D) * W); // 배치 계획 때 잡은 땅 크기에 맞춤
        else tmpObj.scale.set(sx * W, sy * W, sz * W);
        tmpObj.updateMatrix();
        const key = `${geo ? "v" + variant : "t" + fbType}:${Math.floor(wx / BG_HOUSE_CHUNK)},${Math.floor(wz / BG_HOUSE_CHUNK)}`;
        let list = vb.get(key);
        if (!list) vb.set(key, (list = { geo: geo || geometries[fbType], mat: geo ? mat : sharedMat, typeIdx: geo ? VILLA_GLB_FIRST + variant : fbType, items: [] }));
        list.items.push({ matrix: tmpObj.matrix.clone(), color: WHITE });
      }
      vb.forEach((b) => addChunkMesh(b.geo, b.mat, b.typeIdx, b.items));
      if (lastCharPos) updateVisibility(lastCharPos);
    };
    gltfLoader.load(
      villaGlbUrl,
      (gltf) => {
        const geos = new Array(VILLA_GLB_COUNT).fill(null);
        gltf.scene.traverse((obj) => {
          const m = obj.isMesh && /^villa_(\d)_(\d)$/.exec(obj.name || "");
          if (!m) return;
          const v = Number(m[1]) * 4 + Number(m[2]);
          if (v < VILLA_GLB_COUNT) {
            geos[v] = obj.geometry;
            if (!villaMat) villaMat = obj.material;
          }
        });
        if (!villaMat || geos.some((g) => !g)) return placeVillas(null, null);
        geos.forEach((g) => g.computeBoundingSphere());
        villaMat.emissive = new THREE.Color(0xffcf7a);
        villaMat.emissiveIntensity = sharedMat.emissiveIntensity;
        villaMat.envMapIntensity = sharedMat.envMapIntensity;
        placeVillas(geos, villaMat);
      },
      undefined,
      () => placeVillas(null, null)
    );
  }

  // 방식 A 선택적 교체: 블렌더 원형 GLB(house_0~house_5)가 지정된 경우 비동기로 지오메트리·재질 스왑
  if (gltfLoader && glbUrl) {
    gltfLoader.load(
      glbUrl,
      (gltf) => {
        const swapped = new Map();
        gltf.scene.traverse((obj) => {
          if (!obj.isMesh) return;
          const m = /^house_(\d+)$/i.exec(obj.name || "");
          if (m) swapped.set(Number(m[1]), { geo: obj.geometry, mat: obj.material });
        });
        if (!swapped.size) return;
        for (const c of chunks) {
          const rep = swapped.get(c.typeIdx);
          if (!rep) continue;
          c.mesh.geometry = rep.geo;
          if (rep.mat) c.mesh.material = rep.mat;
          c.mesh.computeBoundingSphere();
          c.x = c.mesh.boundingSphere.center.x;
          c.z = c.mesh.boundingSphere.center.z;
          c.r = c.mesh.boundingSphere.radius;
        }
      },
      undefined,
      () => { /* GLB가 아직 없으면 방식 B 프로시저럴 원형 그대로 유지 */ }
    );
  }

  // 시간대 연동: 해가 지면 창문·상가 불빛이 부드럽게 켜진다
  const applyNight = (_h, nightLevel) => {
    const glow = nightLevel > 0.15 ? Math.min(1, (nightLevel - 0.15) / 0.75) * 1.15 : 0;
    sharedMat.emissiveIntensity = glow;
    if (villaMat) villaMat.emissiveIntensity = glow;
  };
  if (Array.isArray(timeListeners)) {
    timeListeners.push(applyNight);
  }

  let enabled = true;
  let lastVisibleMeshes = chunks.length;
  let lastVisibleHouses = allHouses.length;

  let lastCharPos = null;
  function updateVisibility(charPos) {
    if (charPos) lastCharPos = charPos;
    if (!enabled) {
      group.visible = false;
      lastVisibleMeshes = 0;
      lastVisibleHouses = 0;
      return;
    }
    group.visible = true;
    if (!charPos) return;
    let visMeshes = 0;
    let visHouses = 0;
    for (let i = 0; i < chunks.length; i++) {
      const c = chunks[i];
      const vis = Math.hypot(c.x - charPos.x, c.z - charPos.z) - c.r < BG_HOUSE_VIEW_RANGE;
      c.mesh.visible = vis;
      if (vis) {
        visMeshes++;
        visHouses += c.count;
      }
    }
    lastVisibleMeshes = visMeshes;
    lastVisibleHouses = visHouses;
  }

  const api = {
    group,
    chunks,
    updateVisibility,
    setVisible(v) {
      enabled = !!v;
      group.visible = enabled;
    },
    getStats() {
      return {
        totalHouses: allHouses.length,
        autoFromRoads: autoFromRoads.length,
        totalChunks: chunks.length,
        visibleDrawCalls: lastVisibleMeshes,
        visibleHouses: lastVisibleHouses,
      };
    },
  };

  // 콘솔 점검용 (window.__bgHouses.stats() / setVisible(false))
  if (typeof window !== "undefined") {
    window.__bgHouses = api;
  }
  return api;
}
