# 금호센트럴자이 상가 간판 편집기(geumhoxi_shop_editor.html) 만들기 — tools/make_cheonggye/editor를 바꿔 쓴다
# 쓰는 법: NODE_MODULES=… python3 make_editor.py ctx.glb shops.glb
import sys, os, base64, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, '../..'); E = os.path.join(H, '../make_cheonggye/editor')
NM = os.environ.get('NODE_MODULES', os.path.join(ROOT, 'node_modules')); rd = lambda p: open(p, encoding='utf8').read(); b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
def rep(s, L):
    for a, b in L:
        assert a in s, a[:60]; s = s.replace(a, b)
    return s
js = rep(rd(E + '/editor.js'), [('"cheonggye-shop-signs"', '"geumhoxi-shop-signs"'), ('place_청계벽산상가.glb', 'place_금호센트럴자이상가.glb'),
    ('const shopView = (n) => {', 'const shopView = (n) => { if (!/금호로/.test(n)) { const s0 = Object.values(SLOTS).find((s) => s.shop === n); return look(s0.at[0], Math.max(12, s0.w * (cam.aspect < 1 ? 2.6 : 1.7))); }'),
    ('const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0];', 'const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0]; $("#sizev").textContent = Math.round((st?.size || 1) * 100) + "%";'),
    ('set({ size: +e.target.value })', '{ set({ size: +e.target.value }); $("#sizev").textContent = Math.round(e.target.value * 100) + "%"; }'),
    ('size(); open(glb).then(async () => {', 'size(); open(glb).then(async () => { const cg = await new GLTFLoader().parseAsync(Uint8Array.from(atob($("#ctx").textContent.trim()), (c) => c.charCodeAt(0)).buffer, ""); S.add(cg.scene); cg.scene.traverse((o) => { if (o.isMesh) { o.material.polygonOffset = true; o.material.polygonOffsetFactor = 2; o.material.polygonOffsetUnits = 2; } });')])
html = rep(rd(E + '/page.html'), [('청계벽산상가 간판 바꾸기', '금호센트럴자이 상가 간판 바꾸기'), ('id="size" min=".2" max="3" step=".01">', 'id="size" min=".1" max="4" step=".01"><span id="sizev" style="flex:none;width:46px;text-align:right;font-size:13px;font-variant-numeric:tabular-nums"></span>'),
    ('<script type="text/plain" id="glb">', '<script type="text/plain" id="ctx">/*CTX*/</script><script type="text/plain" id="glb">')])
with tempfile.TemporaryDirectory() as t:
    open(t + '/editor.js', 'w', encoding='utf8').write(js); os.symlink(os.path.abspath(NM), t + '/node_modules')
    subprocess.run([NM + '/.bin/esbuild', t + '/editor.js', '--bundle', '--minify', '--format=iife', '--log-level=error', '--outfile=' + t + '/out.js'], check=True); js = rd(t + '/out.js')
for a, b in [('/*SLOTS*/', rd(H + '/shop_slots.json').replace('</', '<\\/')), ('/*CTX*/', b64(sys.argv[1])), ('/*GLB*/', b64(sys.argv[2])), ('/*JS*/', js.replace('</script', '<\\/script'))]: html = html.replace(a, b, 1)
open(ROOT + '/geumhoxi_shop_editor.html', 'w', encoding='utf8').write(html); print('geumhoxi_shop_editor.html', len(html) // 1024, 'KB')
