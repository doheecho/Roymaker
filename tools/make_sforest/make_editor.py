# 서울숲푸르지오 1·2차 간판 편집기(sforest_sign_editor.html) 만들기 — tools/make_cheonggye/editor를 바꿔 쓴다
# 쓰는 법: NODE_MODULES=… python3 make_editor.py 출력폴더   (build.py를 돌린 다음)
import sys, os, base64, subprocess, tempfile, json, shutil
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, '../..'); E = os.path.join(H, '../make_cheonggye/editor'); O = os.path.abspath(sys.argv[1])
NM = os.environ.get('NODE_MODULES', os.path.join(ROOT, 'node_modules')); rd = lambda p: open(p, encoding='utf8').read(); b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
sys.path.insert(0, H); from layout import S, SB, OX, OZ, DONG, D1O, D2O; LG = json.load(open(H + '/logos.json'))
def rep(s, L):
    for a, b in L:
        assert a in s, a[:60]; s = s.replace(a, b)
    return s
P = [['danji1.glb', (D1O[0] - OX) / S, 0, (D1O[1] - OZ) / S, 1], ['danji2.glb', (D2O[0] - OX) / S, 0, (D2O[1] - OZ) / S, 1]] + [[f'd{k}.glb', (d['c'][0] - OX) / S, d['h'] / S, (d['c'][1] - OZ) / S, SB / S] for k, d in DONG.items() if str(k) in LG]
js = rep(rd(E + '/editor.js'), [('"cheonggye-shop-signs"', '"sforest-shop-signs"'), ('place_청계벽산상가.glb', 'place_서울숲푸르지오간판.glb'),
    ('const shopView = (n) => {', 'const shopView = (n) => { { const l = Object.values(SLOTS).filter((s) => s.shop === n).flatMap((s) => s.at.map((a) => [s.w, a])).sort((a, b) => b[0] - a[0])[0]; return look(l[1], Math.max(16, l[0] * 2.4)); }'),
    ('const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0];', 'const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0]; $("#sizev").textContent = Math.round((st?.size || 1) * 100) + "%";'),
    ('set({ size: +e.target.value })', '{ set({ size: +e.target.value }); $("#sizev").textContent = Math.round(e.target.value * 100) + "%"; }'),
    ('size(); open(glb).then(async () => {', 'size(); open(glb).then(async () => { const cg = await new GLTFLoader().parseAsync(Uint8Array.from(atob($("#ctx").textContent.trim()), (c) => c.charCodeAt(0)).buffer, ""); S.add(cg.scene); cg.scene.traverse((o) => { if (o.isMesh) { o.material.polygonOffset = true; o.material.polygonOffsetFactor = 2; o.material.polygonOffsetUnits = 2; } });')])
html = rep(rd(E + '/page.html'), [('청계벽산상가 간판 바꾸기', '서울숲푸르지오 간판 바꾸기'), ('id="size" min=".2" max="3" step=".01">', 'id="size" min=".1" max="4" step=".01"><span id="sizev" style="flex:none;width:46px;text-align:right;font-size:13px;font-variant-numeric:tabular-nums"></span>'),
    ('<script type="text/plain" id="glb">', '<script type="text/plain" id="ctx">/*CTX*/</script><script type="text/plain" id="glb">')])
with tempfile.TemporaryDirectory() as t:
    os.symlink(os.path.abspath(NM), t + '/node_modules'); shutil.copy(H + '/ctx.mjs', t + '/ctx.mjs'); subprocess.run(['node', t + '/ctx.mjs', O, t + '/ctx.glb', json.dumps(P)], check=True); open(t + '/editor.js', 'w', encoding='utf8').write(js)
    subprocess.run([NM + '/.bin/esbuild', t + '/editor.js', '--bundle', '--minify', '--format=iife', '--log-level=error', '--outfile=' + t + '/out.js'], check=True); js = rd(t + '/out.js'); ctx = b64(t + '/ctx.glb')
for a, b in [('/*SLOTS*/', rd(H + '/shop_slots.json').replace('</', '<\\/')), ('/*CTX*/', ctx), ('/*GLB*/', b64(O + '/signs.glb')), ('/*JS*/', js.replace('</script', '<\\/script'))]: html = html.replace(a, b, 1)
open(ROOT + '/sforest_sign_editor.html', 'w', encoding='utf8').write(html); print('sforest_sign_editor.html', len(html) // 1024, 'KB')
