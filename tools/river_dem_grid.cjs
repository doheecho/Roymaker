#!/usr/bin/env node
// 하천 생성기(tools/make_rivers.py)가 쓰는 지형 높이 격자를 게임에서 뽑아낸다.
//
// 지형 GLB(GameMap_ngii.glb)는 meshopt로 압축돼 있어 파이썬으로 직접 읽기 번거롭다. 그래서 게임을 헤드리스
// 브라우저로 띄워 게임이 실제로 쓰는 rawTerrainY(하천·구역 보정 전의 순수 지형 높이)를 지도 그림 4px마다 잰다.
//
// 사용법(저장소 폴더에서):
//   node tools/river_dem_grid.cjs        # → tools/.cache/dem_grid.f32 (+ dem_grid.json)
//   python3 tools/make_rivers.py         # → river_data.js
//
// 필요한 것: make_terrain_topdown.cjs와 같음 — Playwright + three.js. 처음 한 번만:
//   npm install playwright three@0.160.0
//   npx playwright install chromium
const fs = require("fs");
const path = require("path");
const http = require("http");

const ROOT = path.resolve(__dirname, "..");
const OUT_DIR = path.join(__dirname, ".cache");
const STRIDE = 4; // 지도 그림(4980×6780px) 몇 px마다 한 점 — make_rivers.py가 이 값을 json에서 읽는다

let chromium;
try {
  ({ chromium } = require("playwright"));
} catch (err) {
  console.error("Playwright가 없어요. 저장소 폴더에서 먼저 아래 두 줄을 실행하세요:\n  npm install playwright three@0.160.0\n  npx playwright install chromium");
  process.exit(1);
}
let THREE_DIR = null;
try {
  THREE_DIR = path.dirname(path.dirname(require.resolve("three", { paths: [ROOT, process.cwd()] })));
} catch (err) {
  THREE_DIR = null; // 없으면 CDN에서 받는다
}

const types = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".png": "image/png", ".glb": "model/gltf-binary", ".json": "application/json", ".csv": "text/csv", ".webp": "image/webp" };
const server = http.createServer((req, res) => {
  const f = path.join(ROOT, decodeURIComponent(req.url.split("?")[0]));
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": types[path.extname(f)] || "application/octet-stream" });
  fs.createReadStream(f).pipe(res);
});

// 게임 모듈 끝에 붙여 rawTerrainY를 밖에서 부를 수 있게 한다. 좌표 변환은 make_rivers.py의 px_to_raw와 같다.
const PROBE = `
window.__riverDemGrid = (stride) => {
  const W = 4980, H = 6780, minX = -6412.02098471807, minZ = -17263.143044925593, wd = 18845.34767148555, dp = 25656.919119010447;
  const S = 1.2367, OX = 227.09, OZ = -302.86;
  const nx = Math.ceil(W / stride), nz = Math.ceil(H / stride);
  const out = new Float32Array(nx * nz);
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
    const px = i * stride + stride / 2, py = j * stride + stride / 2;
    const x = (minX + (px / W) * wd) * S + OX, z = (minZ + (py / H) * dp) * S + OZ;
    out[j * nx + i] = rawTerrainY(x * WORLD_SCALE, z * WORLD_SCALE) / WORLD_SCALE;
  }
  let s = "";
  const u8 = new Uint8Array(out.buffer);
  for (let k = 0; k < u8.length; k += 8192) s += String.fromCharCode.apply(null, u8.subarray(k, k + 8192));
  return { nx, nz, b64: btoa(s) };
};`;

server.listen(0, "127.0.0.1", async () => {
  const browser = await chromium.launch({ args: ["--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  try {
    const page = await browser.newPage({ viewport: { width: 1100, height: 750 } });
    const errs = [];
    page.on("pageerror", (e) => errs.push(e.message));
    if (THREE_DIR) {
      await page.route("https://cdn.jsdelivr.net/npm/three@0.160.0/**", (route) =>
        route.fulfill({ path: path.join(THREE_DIR, route.request().url().split("three@0.160.0/")[1]), contentType: "text/javascript" }));
    }
    await page.route(/neighborhood3d\.js/, (route) =>
      route.fulfill({ body: fs.readFileSync(path.join(ROOT, "neighborhood3d.js"), "utf8") + PROBE, contentType: "text/javascript" }));
    await page.goto(`http://127.0.0.1:${server.address().port}/index.html`);
    await page.waitForTimeout(3000);
    await page.evaluate(() => {
      document.querySelectorAll(".view").forEach((v) => (v.hidden = v.id !== "view-neighborhood"));
      const mv = document.getElementById("main-view");
      if (mv) mv.dataset.view = "neighborhood";
      window.initNeighborhood3D?.();
    });
    console.log("게임 지형 불러오는 중…");
    await page.waitForFunction(() => window.__nbDebug && window.__nbDebug.getCharacter && window.__nbDebug.getCharacter(), null, { timeout: 600000 });
    const g = await page.evaluate((s) => window.__riverDemGrid(s), STRIDE);
    fs.mkdirSync(OUT_DIR, { recursive: true });
    fs.writeFileSync(path.join(OUT_DIR, "dem_grid.json"), JSON.stringify({ nx: g.nx, nz: g.nz, stride: STRIDE }));
    fs.writeFileSync(path.join(OUT_DIR, "dem_grid.f32"), Buffer.from(g.b64, "base64"));
    console.log(`저장: tools/.cache/dem_grid.f32 (${g.nx}×${g.nz})`);
    const bad = errs.filter((e) => !/kakao/i.test(e));
    if (bad.length) console.warn("페이지 오류:", bad.slice(0, 5));
  } finally {
    await browser.close();
    server.close();
  }
});
