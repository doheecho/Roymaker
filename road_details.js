// ── 도로 디테일(게임 전용) ── 아스팔트 질감·길가장자리 선·측구, 노면 화살표/숫자, 갈림목 안전지대, 교통섬
// 어디에 무엇을 그릴지는 road_markings.js가 정하고(맵 에디터와 같은 계산), 여기서는 모양만 만든다.
// 참고: 카카오맵 스카이뷰(왕십리역 오거리·성동지하차도·광화문), 교통노면표시 설치·관리 매뉴얼의 모양과 비례.

// ① 아스팔트: 도로 면에 삼각형을 더하지 않고 셰이더로 그린다(휴대폰에서도 그리는 양이 늘지 않게).
// 정점마다 aRoad = (중심선에서 옆으로 잰 거리, 반폭, 가장자리 선 종류, 도로를 따라 잰 거리) — 전부 raw.
//   가장자리 선: 0 없음(교차로·골목 입구) · 1 콘크리트 측구 + 황색 실선(보도가 있는 시내 도로) · 2 흰 실선(고속화도로·다리·보도 없는 길)
//   반폭이 0이면(교차로 메움판 등) 알갱이·얼룩만 그린다.
export function applyAsphaltShader(mat, worldScale) {
  const inv = (1 / worldScale).toFixed(6);
  mat.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace("#include <common>", "#include <common>\nattribute vec4 aRoad;\nvarying vec4 vRoad;\nvarying vec2 vRoadP;")
      .replace("#include <begin_vertex>", `#include <begin_vertex>\nvRoad = aRoad;\nvRoadP = (modelMatrix * vec4(transformed, 1.0)).xz * ${inv};`);
    sh.fragmentShader = sh.fragmentShader
      .replace("#include <common>", `#include <common>
varying vec4 vRoad;
varying vec2 vRoadP;
float rdHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float rdNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(rdHash(i), rdHash(i + vec2(1.0, 0.0)), f.x), mix(rdHash(i + vec2(0.0, 1.0)), rdHash(i + vec2(1.0, 1.0)), f.x), f.y); }`)
      .replace("#include <color_fragment>", `#include <color_fragment>
{
  vec2 P = vRoadP;
  float fw = max(max(length(dFdx(P)), length(dFdy(P))), 1e-4); // 화면 한 점이 덮는 길이(raw m)
  float nearK = 1.0 - smoothstep(0.08, 0.5, fw);
  float k = 1.0 + (rdNoise(P * 0.09) - 0.5) * 0.16 + (rdNoise(P * 0.55) - 0.5) * 0.09;
  if (nearK > 0.0) k += (rdHash(floor(P * 7.0)) - 0.5) * 0.2 * nearK;
  float rh = vRoad.y;
  if (rh > 1.0) {
    float rx = vRoad.x, n = max(1.0, floor(2.0 * rh / 3.3 + 0.35)), lw = 2.0 * rh / n;
    float la = (rx + rh) / lw, li = floor(la), u = fract(la);
    float tr = exp(-pow((u - 0.25) / 0.1, 2.0)) + exp(-pow((u - 0.75) / 0.1, 2.0)); // 바퀴 자국(차로마다 두 줄)
    k *= 1.0 - 0.07 * tr + 0.03 * exp(-pow((u - 0.5) / 0.12, 2.0));
    float s = vRoad.w, c1 = floor(s / 27.0), h1 = rdHash(vec2(c1, li) + floor(rh * 7.0)); // 덧씌운 자리
    if (h1 > 0.86) {
      float a = (fract(s / 27.0) - 0.15) * 27.0, L = 5.0 + 50.0 * (h1 - 0.86);
      float m = smoothstep(-fw, fw, a) * smoothstep(-fw, fw, L - a) * smoothstep(0.04 - fw, 0.04 + fw, u) * smoothstep(-fw, fw, 0.94 - u);
      k *= 1.0 - 0.17 * m;
    }
    float c2 = floor(s / 41.0), h2 = rdHash(vec2(c2, 17.0) + floor(rh * 3.0)); // 맨홀
    if (h2 > 0.45) {
      vec2 d = vec2(rx - (h2 * 9.0 - 6.0) * min(1.0, rh / 7.0), (fract(s / 41.0) - 0.5) * 41.0);
      float r = length(d);
      k *= mix(1.0, 0.62, 1.0 - smoothstep(0.42, 0.42 + fw, r));
      k *= mix(1.0, 1.35, (1.0 - smoothstep(0.05, 0.09 + fw, abs(r - 0.36))) * nearK);
    }
  }
  diffuseColor.rgb *= k;
  if (rh > 1.0 && vRoad.z > 0.5) {
    float e = rh - abs(vRoad.x);
    float a0 = vRoad.z > 1.5 ? 0.45 : 0.62, lineW = 0.16;
    if (vRoad.z < 1.5) { // 콘크리트 측구(L형)와 이음 줄눈
      float g = 1.0 - smoothstep(0.42 - fw, 0.42 + fw, e);
      float j = (1.0 - smoothstep(0.02, 0.05 + fw, abs(fract(vRoad.w / 2.0) - 0.5) * 2.0)) * nearK;
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.34, 0.335, 0.32) * (1.0 - 0.3 * j), g);
    }
    float m = smoothstep(a0 - fw, a0 + fw * 0.2, e) * (1.0 - smoothstep(a0 + lineW - fw * 0.2, a0 + lineW + fw, e));
    m *= min(1.0, lineW / fw + 0.25) * (0.82 + 0.18 * rdNoise(P * 3.0)); // 멀어지면 옅게(깜빡임 방지) + 닳은 얼룩
    diffuseColor.rgb = mix(diffuseColor.rgb, vRoad.z > 1.5 ? vec3(0.78) : vec3(0.80, 0.50, 0.045), m);
  }
}`);
  };
  mat.customProgramCacheKey = () => "roy-asphalt-1";
  return mat;
}

// 도로 면 한 줄의 단면 자리들: 원래 점 + 가장자리 선이 시작·끝나는 자리. 반환 [{ p:[x,z], s, fl(오른쪽 선), fr(왼쪽 선) }]
//   cuts: 양쪽을 비울 구간 [s0, s1][], sideCuts: 한쪽만 { s0, s1, side }
//   style: [왼쪽, 오른쪽] 선 종류(a→b 진행 기준)
export function roadStations(pts, [styleL, styleR], cuts, sideCuts) {
  const style = styleL || styleR;
  const cum = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = cum[cum.length - 1], EPS = 0.04, ss = cum.map((s, i) => [s, i]);
  if (style) [...cuts, ...sideCuts.map((c) => [c.s0, c.s1])].forEach((c) => c.forEach((s) => { if (s > EPS * 2 && s < L - EPS * 2) ss.push([s - EPS, -1], [s + EPS, -1]); }));
  ss.sort((a, b) => a[0] - b[0]);
  const out = [];
  let k = 0;
  for (const [s, i] of ss) {
    if (out.length && s - out[out.length - 1].s < 0.01 && i !== pts.length - 1) continue;
    while (k < cum.length - 2 && cum[k + 1] < s) k++;
    const t = i >= 0 ? 0 : (s - cum[k]) / (cum[k + 1] - cum[k] || 1);
    const p = i >= 0 ? pts[i] : [pts[k][0] + (pts[k + 1][0] - pts[k][0]) * t, pts[k][1] + (pts[k + 1][1] - pts[k][1]) * t];
    const all = !style || cuts.some(([a, b]) => s > a && s < b), sd = (d) => all || sideCuts.some((c) => c.side === d && s > c.s0 && s < c.s1);
    out.push({ p, s, fr: sd(1) ? 0 : styleR, fl: sd(-1) ? 0 : styleL });
  }
  return out;
}

// ② 노면 글자·그림 한 장(1024×512, 8×2칸). 칸 위쪽 = 차가 달려가는 쪽
const DECAL_CELLS = ["S", "L", "R", "SL", "SR", "LR", "SLR", "dia", "50", "30"];
let decalTex = null;
export function roadDecalTexture(THREE) {
  if (decalTex) return decalTex;
  const c = document.createElement("canvas");
  c.width = 1024; c.height = 512;
  const g = c.getContext("2d");
  const head = (x, y, ang, w, h) => { // 꼭짓점이 (x,y)이고 ang 쪽을 보는 세모
    g.save(); g.translate(x, y); g.rotate(ang);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(-w / 2, h); g.lineTo(w / 2, h); g.closePath(); g.fill(); g.restore();
  };
  const arrow = (S, L, R) => {
    const sh = 15, x0 = S && L && !R ? 76 : S && R && !L ? 52 : 64;
    g.lineWidth = sh; g.lineCap = "butt"; g.lineJoin = "miter";
    g.fillRect(x0 - sh / 2, S ? 84 : 118, sh, 248 - (S ? 84 : 118));
    if (S) head(x0, 8, 0, 54, 92);
    const turn = (d) => { // 옆으로 꺾이는 가지: 살짝 위로 휘어 나가 옆을 보는 세모
      const y = S ? 176 : 128;
      g.beginPath(); g.moveTo(x0, y + 34); g.quadraticCurveTo(x0 + d * 2, y - 18, x0 + d * 24, y - 22); g.stroke();
      g.beginPath(); g.moveTo(x0 + d * (S ? 50 : 58), y - 26); g.lineTo(x0 + d * 20, y - 72); g.lineTo(x0 + d * 20, y + 24); g.closePath(); g.fill();
    };
    if (L) turn(-1);
    if (R) turn(1);
  };
  DECAL_CELLS.forEach((k, i) => {
    g.save();
    g.translate((i % 8) * 128, Math.floor(i / 8) * 256);
    g.beginPath(); g.rect(2, 2, 124, 252); g.clip();
    g.fillStyle = g.strokeStyle = "#f4f4f0";
    if (k === "dia") { g.lineWidth = 15; g.beginPath(); g.moveTo(64, 14); g.lineTo(112, 128); g.lineTo(64, 242); g.lineTo(16, 128); g.closePath(); g.stroke(); }
    else if (/\d/.test(k)) { g.translate(64, 130); g.scale(0.62, 1.9); g.font = "bold 108px Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(k, 0, 0); }
    else arrow(k.includes("S"), k.includes("L"), k.includes("R"));
    g.restore();
  });
  // 바퀴에 닳은 자국
  let seed = 9173;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  g.globalCompositeOperation = "destination-out";
  for (let i = 0; i < 2600; i++) { g.globalAlpha = 0.1 + rnd() * 0.35; g.fillRect(rnd() * 1024, rnd() * 512, 1 + rnd() * 3, 2 + rnd() * 9); }
  decalTex = new THREE.CanvasTexture(c);
  decalTex.colorSpace = THREE.SRGBColorSpace;
  decalTex.anisotropy = 8;
  return decalTex;
}
export function buildDecalGeometry(THREE, list, W) {
  const pos = [], uv = [], idx = [];
  list.forEach((d) => {
    const i = DECAL_CELLS.indexOf(d.kind);
    if (i < 0) return;
    const u0 = (i % 8) / 8, u1 = u0 + 1 / 8, v1 = 1 - Math.floor(i / 8) / 2, v0 = v1 - 0.5, rx = -d.fz, rz = d.fx, b = pos.length / 3;
    [[-1, -1, u0, v0], [-1, 1, u1, v0], [1, 1, u1, v1], [1, -1, u0, v1]].forEach(([a, o, u, v]) => {
      pos.push((d.x + d.fx * a * d.l / 2 + rx * o * d.w / 2) * W, 0, (d.z + d.fz * a * d.l / 2 + rz * o * d.w / 2) * W);
      uv.push(u, v);
    });
    idx.push(b, b + 2, b + 1, b, b + 3, b + 2);
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

// ③ 갈림목 안전지대: 본선과 옆길 사이 벌어진 자리. strip = [[본선 쪽 점, 옆길 쪽 점, 폭, 본선이 굴인가]…](1m 간격)
export function goreQuads(strip) {
  const quads = [], mix = (t, f) => [t[0][0] + (t[1][0] - t[0][0]) * f, t[0][1] + (t[1][1] - t[0][1]) * f];
  for (let k = 0; k + 1 < strip.length; k++) { // 흰 테두리 두 줄
    const a = strip[k], b = strip[k + 1], wa = Math.min(0.5, 0.15 / Math.max(0.01, a[2])), wb = Math.min(0.5, 0.15 / Math.max(0.01, b[2]));
    quads.push([mix(a, 0), mix(a, wa), mix(b, wb), mix(b, 0)], [mix(a, 1 - wa), mix(a, 1), mix(b, 1), mix(b, 1 - wb)]);
  }
  for (let k = 0; k + 3 < strip.length; k += 2) { // 빗금
    const a = strip[k], b = strip[k + 1], c = strip[k + 2], d = strip[k + 3];
    if (a[2] < 0.45) continue;
    const half = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
    quads.push([mix(a, 0.06), mix(c, 0.94), half(mix(c, 0.94), mix(d, 0.94)), half(mix(a, 0.06), mix(b, 0.06))]);
  }
  return quads;
}

// ④ 교통섬: 연석을 두른 낮은 단. pts(raw 다각형)를 안쪽으로 d만큼 줄인다
export function insetPolygon(pts, d) {
  const n = pts.length;
  let A = 0;
  for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; A += a[0] * b[1] - b[0] * a[1]; }
  const sg = A > 0 ? 1 : -1;
  return pts.map((p, i) => {
    const a = pts[(i + n - 1) % n], b = pts[(i + 1) % n];
    const e1 = [p[0] - a[0], p[1] - a[1]], e2 = [b[0] - p[0], b[1] - p[1]], l1 = Math.hypot(...e1) || 1, l2 = Math.hypot(...e2) || 1;
    const n1 = [(-e1[1] / l1) * sg, (e1[0] / l1) * sg], n2 = [(-e2[1] / l2) * sg, (e2[0] / l2) * sg];
    const k = d / Math.max(0.35, 1 + n1[0] * n2[0] + n1[1] * n2[1]);
    return [p[0] + (n1[0] + n2[0]) * k, p[1] + (n1[1] + n2[1]) * k];
  });
}
// 다각형 안을 흰 빗금과 테두리로(안전지대). dir = 빗금 방향(도, x축 기준)
export function hatchQuads(pts, dir) {
  const quads = [], a = (dir * Math.PI) / 180, ux = Math.cos(a), uz = Math.sin(a), nx = -uz, nz = ux;
  const inn = insetPolygon(pts, 0.15);
  pts.forEach((p, i) => { const j = (i + 1) % pts.length; quads.push([p, pts[j], inn[j], inn[i]]); });
  const os = pts.map((p) => p[0] * nx + p[1] * nz), lo = Math.min(...os), hi = Math.max(...os);
  const cut = (o) => { // 그 줄이 다각형을 지나는 두 끝
    const t = [];
    inn.forEach((p, i) => {
      const q = inn[(i + 1) % inn.length], a0 = p[0] * nx + p[1] * nz - o, b0 = q[0] * nx + q[1] * nz - o;
      if ((a0 > 0) !== (b0 > 0)) { const k = a0 / (a0 - b0); t.push((p[0] + (q[0] - p[0]) * k) * ux + (p[1] + (q[1] - p[1]) * k) * uz); }
    });
    return t.sort((x, y) => x - y);
  };
  for (let o = lo + 0.8; o < hi - 0.8; o += 2.1) {
    const A = cut(o), B = cut(o + 0.5);
    if (A.length < 2 || B.length < 2) continue;
    const P = (o2, t) => [nx * o2 + ux * t, nz * o2 + uz * t];
    quads.push([P(o, A[0]), P(o, A[A.length - 1]), P(o + 0.5, B[B.length - 1]), P(o + 0.5, B[0])]);
  }
  return quads;
}
