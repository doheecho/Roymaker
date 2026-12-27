# 간판 편집기(nongol_sign_editor.html) 만들기 — 청계벽산상가 간판 편집기(tools/make_cheonggye/editor)를 바꿔 쓴다
# 쓰는 법: node build.mjs 로 GLB를 만든 바로 뒤(최적화 전)에  NODE_MODULES=/…/node_modules python3 tools/make_nongol/make_editor.py [원본.glb]
import sys, os, base64, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, '../..'); E = os.path.join(H, '../make_cheonggye/editor')
NM = os.environ.get('NODE_MODULES', os.path.join(ROOT, 'node_modules')); rd = lambda p: open(p, encoding='utf8').read(); GLB = sys.argv[1] if len(sys.argv) > 1 else ROOT + '/models/place_논골상가.glb'
def rep(s, L):
    for a, b in L:
        assert a in s, a[:70]; s = s.replace(a, b)
    return s
js = rd(E + '/editor.js')
i, j = js.index('function draw(k) {'), js.index('function count()')
js = js[:i] + '''const full = {}, orig = {}; // 간판마다 한 장으로 이은 그림(긴 간판은 두 칸에 나눠 담겨 있다)
function whole(k, src) { const s = SLOTS[k], W = Math.max(...s.cells.map((c) => Math.round(c[3] / (c[6] - c[5])))), h = s.cells[0][4], c = document.createElement("canvas"); c.width = W; c.height = h; const g = c.getContext("2d"); for (const [n, x, y, w, hh, u] of s.cells) g.drawImage(src[n], x, y, w, hh, Math.round(u * W), 0, w, h); return c; }
function clear_(k) { const o = (orig[k] ||= whole(k, base)), d = o.getContext("2d", { willReadFrequently: true }).getImageData(0, 0, o.width, o.height).data; let n = 0, t = 0; for (let i = 3; i < d.length; i += 40) { t++; if (d[i] > 128) n++; } return n / t < 0.85; } // 바탕이 비치는 간판(입체 글자·로고)인가
function draw(k) {
  const s = SLOTS[k], st = state[k], o = (orig[k] ||= whole(k, base)), F = (full[k] ||= Object.assign(document.createElement("canvas"), { width: o.width, height: o.height })), c = F.getContext("2d"), w = o.width, h = o.height; c.clearRect(0, 0, w, h);
  if (!st || !st.img) c.drawImage(o, 0, 0);
  else {
    if (st.bg === "keep") c.drawImage(o, 0, 0); else if (st.bg !== "none") { c.fillStyle = st.color; c.fillRect(0, 0, w, h); }
    const iw = st.img.width, ih = st.img.height; let dw = s.w, dh = s.h; if (st.fit !== "stretch") { const r = (st.fit === "cover" ? Math.max : Math.min)(s.w / iw, s.h / ih); dw = iw * r; dh = ih * r; } dw *= st.size; dh *= st.size;
    c.imageSmoothingQuality = "high"; c.drawImage(st.img, ((s.w - dw) / 2 + (st.x * s.w) / 2) * (w / s.w), ((s.h - dh) / 2 + (st.y * s.h) / 2) * (h / s.h), dw * (w / s.w), dh * (h / s.h));
  }
  for (const [n, x, y, cw, ch, u] of s.cells) { const g = pages[n].getContext("2d"); g.clearRect(x, y, cw, ch); const o0 = Math.round(u * w); if (s.cells.length > 1) { g.clearRect(x - 2, y, cw + 4, ch); g.drawImage(F, o0, 0, 1, ch, x - 2, y, 2, ch); g.drawImage(F, o0 + cw - 1, 0, 1, ch, x + cw, y, 2, ch); } g.drawImage(F, o0, 0, cw, ch, x, y, cw, ch); pageTex(n); }
  thumb(k); count();
}
function thumb(k) { const el = document.querySelector(`[data-k="${k}"] canvas`); if (!el) return; const s = SLOTS[k], f = full[k] || (orig[k] ||= whole(k, base)), c = el.getContext("2d"), r = Math.min(el.width / s.w, el.height / s.h) * 0.92, a = s.w * r, b = s.h * r; c.clearRect(0, 0, el.width, el.height); c.drawImage(f, (el.width - a) / 2, (el.height - b) / 2, a, b); el.parentElement.classList.toggle("on", !!state[k]?.img); }
''' + js[j:]
js = rep(js, [
    ('"cheonggye-shop-signs"', '"nongol-shop-signs"'), ('청계벽산상가 간판 편집기', '논골사거리 상가 간판 편집기'), ('place_청계벽산상가.glb', 'place_논골상가.glb'),
    ('/^shopsign\\d+$/', '/^nongolsign\\d+$/'), ('.name.slice(8) - +b[0].name.slice(8)', '.name.slice(10) - +b[0].name.slice(10)'),
    ('/^shopsign(\\d+)$/.exec(o.name)', '/^nongolsign(\\d+)b?$/.exec(o.name)'), ('/^shopsign(\\d+)$/.exec(json', '/^nongolsign(\\d+)$/.exec(json'),
    ('if (o.material.map) o.material.map.anisotropy = 8;', 'o.material.vertexColors = true; if (o.material.map) o.material.map.anisotropy = 8;'),
    ('`가로 ${s.w}m × 세로 ${s.h}m`', '`실제 크기 약 ${(s.w / 1.65).toFixed(1)}m × ${(s.h / 1.6).toFixed(1)}m · 이미지 비율 ${(s.w / s.h).toFixed(1)} : 1`'),
    ('Object.keys(SLOTS).find((n) => { const c = SLOTS[n].cell; return c[0] === h.object.userData.page && u >= c[1] - 1 && u <= c[1] + c[3] + 1 && v >= c[2] - 1 && v <= c[2] + c[4] + 1; })', 'Object.keys(SLOTS).find((n) => SLOTS[n].cells.some((c) => c[0] === h.object.userData.page && u >= c[1] - 1 && u <= c[1] + c[3] + 1 && v >= c[2] - 1 && v <= c[2] + c[4] + 1))'),
    ('ray.intersectObject(sceneRoot, true).slice(0, 3)', 'ray.intersectObject(sceneRoot, true).slice(0, 8)'),
    ('{ fit: "contain", bg: "color", color: "#ffffff",', '{ fit: "contain", bg: clear_(sel) ? "none" : "color", color: "#ffffff",'),
    ('const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0];', 'const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0]; $("#sizev").textContent = Math.round((st?.size || 1) * 100) + "%";'),
    ('set({ size: +e.target.value })', '{ set({ size: +e.target.value }); $("#sizev").textContent = Math.round(e.target.value * 100) + "%"; }'),
    ('await open(b); state = {};', 'await open(b); state = {}; for (const k in full) { delete full[k]; } for (const k in orig) delete orig[k];'),
    ('const SHOPS = [...new Set(Object.values(SLOTS).map((s) => s.shop))];', 'const SHOPS = ["성산교회 건물 · 난계로 쪽", "성산교회 건물 · 1층 가게", "성산교회 건물 · 수협 쪽", "성산교회 건물 · 북쪽 벽", "홍일빌딩 · 난계로 쪽", "홍일빌딩 · 사거리 쪽", "홍일빌딩 · 뒤와 옆", "벽산아파트 담"];'),
    ('look(a, Math.max(4.5,', 'look(a, Math.max(5.5,'),
])
html = rep(rd(E + '/page.html'), [('청계벽산상가 간판 바꾸기', '논골사거리 상가 간판 바꾸기'), ('<h1>상가 간판 바꾸기', '<h1>논골 상가 간판 바꾸기'),
    ('id="size" min=".2" max="3" step=".01">', 'id="size" min=".1" max="4" step=".01"><span id="sizev" style="flex:none;width:46px;text-align:right;font-size:13px;font-variant-numeric:tabular-nums"></span>')])
with tempfile.TemporaryDirectory() as t:
    open(t + '/editor.js', 'w', encoding='utf8').write(js); os.symlink(os.path.abspath(NM), t + '/node_modules')
    subprocess.run([NM + '/.bin/esbuild', t + '/editor.js', '--bundle', '--minify', '--format=iife', '--log-level=error', '--outfile=' + t + '/out.js'], check=True); out = rd(t + '/out.js')
for a, b in [('/*SLOTS*/', rd(H + '/sign_slots.json').replace('</', '<\\/')), ('/*GLB*/', base64.b64encode(open(GLB, 'rb').read()).decode()), ('/*JS*/', out.replace('</script', '<\\/script'))]: html = html.replace(a, b, 1)
open(ROOT + '/nongol_sign_editor.html', 'w', encoding='utf8').write(html); print('nongol_sign_editor.html', len(html) // 1024, 'KB')
