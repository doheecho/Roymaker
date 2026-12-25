// 청계벽산상가 간판 편집기 — 간판을 골라 이미지를 넣고 GLB로 내려받는다
import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
const $ = (q) => document.querySelector(q), SLOTS = JSON.parse($("#slots").textContent);
const b64 = $("#glb").textContent.trim(); let glb = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)).buffer;
const DB = "cheonggye-shop-signs"; let state = {}, sel = null, pages = [], base = [], sceneRoot = null;
// ── 3D ──
const view = $("#view"), R = new T.WebGLRenderer({ antialias: true }); R.setPixelRatio(Math.min(2, devicePixelRatio)); R.toneMapping = T.ACESFilmicToneMapping; view.append(R.domElement);
const S = new T.Scene(); S.background = new T.Color(0xb9d3ea); S.add(new T.HemisphereLight(0xf2f6ff, 0x9a9a8c, 2.5)); const sun = new T.DirectionalLight(0xfff4e2, 1.5); S.add(sun, sun.target);
const cam = new T.PerspectiveCamera(50, 1, 0.1, 900), ctl = new OrbitControls(cam, R.domElement); ctl.enableDamping = true; ctl.maxPolarAngle = 1.62;
const ring = new T.LineLoop(new T.BufferGeometry(), new T.LineBasicMaterial({ color: 0xff5a1f, depthTest: false })); ring.renderOrder = 9; ring.visible = false; S.add(ring);
function size() { const w = view.clientWidth, h = view.clientHeight; R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); } new ResizeObserver(size).observe(view);
let goal = null;
function look([x, y, z, nx, nz], d, snap) { const t = new T.Vector3(x, y, z), p = new T.Vector3(x + nx * d, y + Math.min(2, d * 0.12), z + nz * d); goal = { p, t, k: snap ? 1 : 0.14 }; sun.position.set(x + nx * 40 + 20, y + 50, z + nz * 40); sun.target.position.copy(t); }
R.setAnimationLoop(() => { if (goal) { cam.position.lerp(goal.p, goal.k); ctl.target.lerp(goal.t, goal.k); if (cam.position.distanceTo(goal.p) < 0.02) goal = null; } ctl.update(); R.render(S, cam); });
ctl.addEventListener("start", () => (goal = null));
const shopView = (n) => { const l = Object.values(SLOTS).filter((s) => s.shop === n).flatMap((s) => s.at), main = l[0], f = l.filter((a) => a[3] * main[3] + a[4] * main[4] > 0.9), m = (i) => (Math.min(...f.map((a) => a[i])) + Math.max(...f.map((a) => a[i]))) / 2, w = Math.hypot(Math.max(...f.map((a) => a[0])) - Math.min(...f.map((a) => a[0])), Math.max(...f.map((a) => a[2])) - Math.min(...f.map((a) => a[2]))); look([m(0), m(1) + 0.5, m(2), main[3], main[4]], Math.max(12, (w * 0.62) / Math.min(1.4, Math.max(0.7, cam.aspect)) + 4)); };
// ── GLB 읽기 ──
const parse = (buf) => { const v = new DataView(buf), n = v.getUint32(12, true); return { json: JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 20, n))), bin: new Uint8Array(buf, 28 + n, v.getUint32(20 + n, true)) }; };
async function open(buf) {
  const { json, bin } = parse(buf), im = (json.images || []).map((i, k) => [i, k]).filter(([i]) => /^shopsign\d+$/.test(i.name || "") && i.bufferView != null).sort((a, b) => +a[0].name.slice(8) - +b[0].name.slice(8));
  if (!im.length) throw new Error("이 편집기에서 받은 상가 GLB가 아니에요. 게임에 올라가 압축된 파일은 열 수 없으니, 내려받아 둔 원본을 골라 주세요.");
  const cv = await Promise.all(im.map(async ([i]) => { const b = json.bufferViews[i.bufferView], bmp = await createImageBitmap(new Blob([bin.slice(b.byteOffset || 0, (b.byteOffset || 0) + b.byteLength)], { type: i.mimeType }), { premultiplyAlpha: "default" }), c = document.createElement("canvas"); c.width = c.height = 1024; c.getContext("2d").drawImage(bmp, 0, 0, 1024, 1024); return c; }));
  const g = await new GLTFLoader().parseAsync(buf.slice(0), ""); if (sceneRoot) S.remove(sceneRoot); sceneRoot = g.scene; S.add(sceneRoot); glb = buf; base = cv; pages = cv.map((c) => { const d = document.createElement("canvas"); d.width = d.height = 1024; d.getContext("2d").drawImage(c, 0, 0); return d; });
  sceneRoot.traverse((o) => { if (!o.isMesh) return; const m = /^shopsign(\d+)$/.exec(o.name); if (o.material.map) o.material.map.anisotropy = 8; if (m) { const t = new T.CanvasTexture(pages[+m[1]]); t.flipY = false; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; o.material.map = t; o.userData.page = +m[1]; } });
}
const pageTex = (n) => sceneRoot.traverse((o) => { if (o.userData.page === n) o.material.map.needsUpdate = true; });
// ── 간판 그리기 ── 칸(px)과 실제 크기(m)의 비율이 달라서, 실제 비율로 계산한 뒤 칸에 맞춰 눌러 그린다
function draw(k) {
  const s = SLOTS[k], [n, x, y, w, h] = s.cell, c = pages[n].getContext("2d"), st = state[k]; c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.clearRect(x, y, w, h);
  if (!st || !st.img) c.drawImage(base[n], x, y, w, h, x, y, w, h);
  else {
    if (st.bg === "keep") c.drawImage(base[n], x, y, w, h, x, y, w, h); else if (st.bg !== "none") { c.fillStyle = st.color; c.fillRect(x, y, w, h); }
    const iw = st.img.width, ih = st.img.height; let dw = s.w, dh = s.h; if (st.fit !== "stretch") { const r = (st.fit === "cover" ? Math.max : Math.min)(s.w / iw, s.h / ih); dw = iw * r; dh = ih * r; } dw *= st.size; dh *= st.size;
    c.imageSmoothingQuality = "high"; c.drawImage(st.img, x + ((s.w - dw) / 2 + (st.x * s.w) / 2) * (w / s.w), y + ((s.h - dh) / 2 + (st.y * s.h) / 2) * (h / s.h), dw * (w / s.w), dh * (h / s.h));
  }
  c.restore(); pageTex(n); thumb(k); count();
}
function thumb(k) { const el = document.querySelector(`[data-k="${k}"] canvas`); if (!el) return; const [n, x, y, w, h] = SLOTS[k].cell, s = SLOTS[k], c = el.getContext("2d"), r = Math.min(el.width / s.w, el.height / s.h) * 0.92, a = s.w * r, b = s.h * r; c.clearRect(0, 0, el.width, el.height); c.drawImage(pages[n], x, y, w, h, (el.width - a) / 2, (el.height - b) / 2, a, b); el.parentElement.classList.toggle("on", !!state[k]?.img); }
function count() { const n = Object.values(state).filter((s) => s.img).length; $("#count").textContent = n ? `이미지 ${n}개 넣음` : `간판 ${Object.keys(SLOTS).length}개`; }
// ── 고르기 ──
function pick(k, move = true, i = 0) {
  sel = k; const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0]; document.querySelectorAll(".slot").forEach((e) => e.setAttribute("aria-pressed", e.dataset.k === k)); document.querySelector(`[data-k="${k}"]`)?.scrollIntoView({ block: "nearest", inline: "center", behavior: "smooth" });
  $("#panel").hidden = false; $("#name").textContent = s.name; $("#dim").textContent = `가로 ${s.w}m × 세로 ${s.h}m` + (s.at.length > 1 ? ` · 같은 간판 ${s.at.length}곳에 함께 적용` : ""); $("#opts").hidden = !st?.img; $("#reset").hidden = !st?.img; $("#putl").textContent = st?.img ? "다른 이미지로 바꾸기" : "이미지 넣기";
  if (st?.img) { for (const b of document.querySelectorAll("#fit button")) b.setAttribute("aria-pressed", b.value === st.fit); for (const b of document.querySelectorAll("#bg button")) b.setAttribute("aria-pressed", b.value === st.bg); $("#color").value = st.color; $("#color").hidden = st.bg !== "color"; $("#size").value = st.size; $("#px").value = st.x; $("#py").value = st.y; }
  const [x, y, z, nx, nz] = a, tx = nz, tz = -nx, hw = s.w / 2 + 0.06, hh = s.h / 2 + 0.06, e = 0.45; ring.geometry.setFromPoints([[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) => new T.Vector3(x + tx * u * hw + nx * e, y + v * hh, z + tz * u * hw + nz * e))); ring.visible = true;
  if (move) look(a, Math.max(4.5, s.w * (cam.aspect < 1 ? 1.9 : 1.25), s.h * 2.2));
}
let down = null; R.domElement.addEventListener("pointerdown", (e) => (down = [e.clientX, e.clientY]));
R.domElement.addEventListener("pointerup", (e) => {
  if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 8) return; const b = R.domElement.getBoundingClientRect(), ray = new T.Raycaster(); ray.setFromCamera(new T.Vector2(((e.clientX - b.left) / b.width) * 2 - 1, 1 - ((e.clientY - b.top) / b.height) * 2), cam);
  const h = ray.intersectObject(sceneRoot, true).slice(0, 3).find((q) => q.object.userData.page != null); if (!h) return; const u = h.uv.x * 1024, v = h.uv.y * 1024, k = Object.keys(SLOTS).find((n) => { const c = SLOTS[n].cell; return c[0] === h.object.userData.page && u >= c[1] - 1 && u <= c[1] + c[3] + 1 && v >= c[2] - 1 && v <= c[2] + c[4] + 1; });
  if (k) { const at = SLOTS[k].at, i = at.map((a) => Math.hypot(a[0] - h.point.x, a[1] - h.point.y, a[2] - h.point.z)).reduce((m, d, j, l) => (d < l[m] ? j : m), 0); tab(SLOTS[k].shop, false); pick(k, false, i); }
});
// ── 목록 ──
const SHOPS = [...new Set(Object.values(SLOTS).map((s) => s.shop))];
function tab(n, move = true) { document.querySelectorAll("#tabs button").forEach((b) => b.setAttribute("aria-pressed", b.textContent === n)); if ($("#list").dataset.n !== n) { $("#list").dataset.n = n; $("#list").replaceChildren(...Object.entries(SLOTS).filter(([, s]) => s.shop === n).map(([k, s]) => { const b = document.createElement("button"), c = document.createElement("canvas"), t = document.createElement("span"); b.className = "slot"; b.dataset.k = k; c.width = 200; c.height = 76; t.textContent = s.name; b.append(c, t); b.onclick = () => pick(k); return b; })); Object.keys(SLOTS).forEach((k) => SLOTS[k].shop === n && thumb(k)); } if (move) { ring.visible = false; shopView(n); } }
$("#tabs").append(...SHOPS.map((n) => { const b = document.createElement("button"); b.textContent = n; b.onclick = () => { tab(n); $("#panel").hidden = true; sel = null; }; return b; }));
// ── 이미지·설정 ──
const say = (t, bad) => { const e = $("#msg"); e.textContent = t; e.className = bad ? "bad" : ""; e.hidden = false; clearTimeout(say.t); say.t = setTimeout(() => (e.hidden = true), bad ? 9000 : 4000); };
async function toImg(blob) { const u = URL.createObjectURL(blob), i = new Image(); i.src = u; await i.decode(); const w = i.naturalWidth || 1024, h = i.naturalHeight || 512, r = Math.min(1, 2048 / Math.max(w, h)), c = document.createElement("canvas"); c.width = Math.max(1, Math.round(w * r)); c.height = Math.max(1, Math.round(h * r)); c.getContext("2d").drawImage(i, 0, 0, c.width, c.height); URL.revokeObjectURL(u); return c; }
async function put(blob) { if (!sel) return say("먼저 간판을 골라 주세요.", true); try { const img = await toImg(blob), old = state[sel]; state[sel] = { fit: "contain", bg: "color", color: "#ffffff", size: 1, x: 0, y: 0, ...(old || {}), img, blob }; draw(sel); pick(sel, false); save(sel); } catch { say("이 이미지를 열 수 없어요. PNG나 JPG로 넣어 주세요.", true); } }
$("#file").onchange = (e) => { const f = e.target.files[0]; e.target.value = ""; if (f) put(f); };
addEventListener("paste", (e) => { const f = [...(e.clipboardData?.files || [])].find((q) => q.type.startsWith("image/")); if (f) put(f); });
view.addEventListener("dragover", (e) => e.preventDefault()); view.addEventListener("drop", (e) => { e.preventDefault(); const f = e.dataTransfer.files[0]; if (f && /\.glb$/i.test(f.name)) load(f); else if (f) put(f); });
const set = (o) => { Object.assign(state[sel], o); draw(sel); save(sel); };
$("#fit").onclick = (e) => { if (e.target.value) { set({ fit: e.target.value }); pick(sel, false); } }; $("#bg").onclick = (e) => { if (e.target.value) { set({ bg: e.target.value }); pick(sel, false); } };
$("#color").oninput = (e) => set({ color: e.target.value }); $("#size").oninput = (e) => set({ size: +e.target.value }); $("#px").oninput = (e) => set({ x: +e.target.value }); $("#py").oninput = (e) => set({ y: +e.target.value });
$("#reset").onclick = () => { delete state[sel]; draw(sel); pick(sel, false); save(sel); };
// ── 내려받기: 간판 그림만 새 것으로 바꿔 끼운다(모양·좌표는 그대로) ──
export async function build() {
  const { json, bin } = parse(glb), parts = [bin]; let off = bin.byteLength; const add = (u) => { const p = (4 - (off % 4)) % 4; if (p) { parts.push(new Uint8Array(p)); off += p; } json.bufferViews.push({ buffer: 0, byteOffset: off, byteLength: u.byteLength }); parts.push(u); off += u.byteLength; return json.bufferViews.length - 1; };
  for (let i = 0; i < json.images.length; i++) { const m = /^shopsign(\d+)$/.exec(json.images[i].name || ""); if (!m) continue; const png = new Uint8Array(await (await new Promise((r) => pages[+m[1]].toBlob(r, "image/png"))).arrayBuffer()); json.images[i] = { name: json.images[i].name, mimeType: "image/png", bufferView: add(png) }; for (const t of json.textures) if (t.extensions?.EXT_texture_webp?.source === i) { delete t.extensions; t.source = i; } }
  // 안 쓰게 된 예전 그림은 빼고 다시 담는다
  const all = new Uint8Array(off); let o = 0; for (const p of parts) { all.set(p, o); o += p.byteLength; } const used = new Set([...json.accessors.map((a) => a.bufferView), ...json.images.map((i) => i.bufferView)]), map = {}, bv = [], out = []; let q = 0;
  json.bufferViews.forEach((v, i) => { if (!used.has(i)) return; const p = (4 - (q % 4)) % 4; if (p) { out.push(new Uint8Array(p)); q += p; } map[i] = bv.length; out.push(all.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength)); bv.push({ ...v, byteOffset: q }); q += v.byteLength; });
  json.accessors.forEach((a) => (a.bufferView = map[a.bufferView])); json.images.forEach((i) => (i.bufferView = map[i.bufferView])); json.bufferViews = bv; const pb = (4 - (q % 4)) % 4; if (pb) { out.push(new Uint8Array(pb)); q += pb; } json.buffers = [{ byteLength: q }];
  let j = new TextEncoder().encode(JSON.stringify(json)); const jp = (4 - (j.length % 4)) % 4, head = new DataView(new ArrayBuffer(20)), bh = new DataView(new ArrayBuffer(8)); head.setUint32(0, 0x46546c67, true); head.setUint32(4, 2, true); head.setUint32(8, 28 + j.length + jp + q, true); head.setUint32(12, j.length + jp, true); head.setUint32(16, 0x4e4f534a, true); bh.setUint32(0, q, true); bh.setUint32(4, 0x004e4942, true);
  return new Blob([head.buffer, j, new Uint8Array(jp).fill(32), bh.buffer, ...out], { type: "model/gltf-binary" });
}
$("#down").onclick = async () => { $("#down").disabled = true; try { const b = await build(), a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = "place_청계벽산상가.glb"; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); say("내려받았어요. 저장소의 models 폴더에 같은 이름으로 올리면 게임에 적용돼요."); } catch (e) { say("GLB를 만들지 못했어요: " + e.message, true); } $("#down").disabled = false; };
async function load(f) { try { const b = await f.arrayBuffer(); await open(b); state = {}; clear(); $("#list").dataset.n = ""; tab(SHOPS[0]); $("#panel").hidden = true; count(); say("불러왔어요. 이어서 바꾸면 돼요."); } catch (e) { say(e.message, true); } }
$("#open").onchange = (e) => { const f = e.target.files[0]; e.target.value = ""; if (f) load(f); };
// ── 자동 저장(이 브라우저에만) ──
const db = () => new Promise((r, j) => { const q = indexedDB.open(DB, 1); q.onupgradeneeded = () => q.result.createObjectStore("s"); q.onsuccess = () => r(q.result); q.onerror = () => j(q.error); });
let tm = {}; function save(k) { clearTimeout(tm[k]); tm[k] = setTimeout(async () => { try { const d = await db(), s = d.transaction("s", "readwrite").objectStore("s"), v = state[k]; if (v) { const { img, ...o } = v; s.put(o, k); } else s.delete(k); } catch {} }, 250); }
async function clear() { try { (await db()).transaction("s", "readwrite").objectStore("s").clear(); } catch {} }
async function restore() { try { const s = (await db()).transaction("s").objectStore("s"), get = (q) => new Promise((r) => (q.onsuccess = () => r(q.result))), ks = await get(s.getAllKeys()), vs = await get(s.getAll()); for (let i = 0; i < ks.length; i++) if (SLOTS[ks[i]] && vs[i].blob) { state[ks[i]] = { ...vs[i], img: await toImg(vs[i].blob) }; draw(ks[i]); } if (ks.length) say("지난번에 넣은 이미지를 그대로 불러왔어요."); } catch {} }
size(); open(glb).then(async () => { tab(SHOPS[0]); if (goal) goal.k = 1; count(); await restore(); $("#load").hidden = true; window.__ready = { build, pick, put, state, draw, SLOTS }; }).catch((e) => { $("#load").textContent = "모델을 열지 못했어요: " + e.message; });
