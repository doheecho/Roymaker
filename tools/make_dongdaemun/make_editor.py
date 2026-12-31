# 동대문 간판 편집기(dongdaemun_sign_editor.html) 만들기 — tools/make_cheonggye/editor를 바꿔 쓴다
# 쓰는 법: NODE_MODULES=… python3 make_editor.py 출력폴더   (build.py를 돌린 다음)
import sys, os, base64, subprocess, tempfile, json, shutil
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, '../..'); E = os.path.join(H, '../make_cheonggye/editor'); O = os.path.abspath(sys.argv[1])
NM = os.environ.get('NODE_MODULES', os.path.join(ROOT, 'node_modules')); rd = lambda p: open(p, encoding='utf8').read(); b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
def rep(s, L):
    for a, b in L:
        assert a in s, a[:60]; s = s.replace(a, b)
    return s
from layout import X, Z, Y, D
C_ = json.load(open(H + '/centers.json')); c0 = C_['tong']; P = [[t + '.glb', X(c[0]) - X(c0[0]), 0, Z(c[1]) - Z(c0[1])] for t, c in C_.items()] + [[n + '.glb', X(p[0]) - X(c0[0]), Y(p[1]), Z(p[2]) - Z(c0[1])] for n, p in json.load(open(H + '/fit_places.json')).items()]
js = rep(rd(E + '/editor.js'), [('"cheonggye-shop-signs"', '"dongdaemun-shop-signs"'), ('place_청계벽산상가.glb', 'place_동대문_간판.glb'),
    ('const shopView = (n) => {', 'const shopView = (n) => { { const l = Object.values(SLOTS).filter((s) => s.shop === n && !s.name.startsWith("빈 자리")).flatMap((s) => s.at.map((a) => [s.w, a])).sort((a, b) => b[0] - a[0])[0]; return look(l[1], Math.max(16, l[0] * 2.4)); }'),
    ('const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0];', 'const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0]; $("#sizev").textContent = Math.round((st?.size || 1) * 100) + "%";'),
    ('set({ size: +e.target.value })', '{ set({ size: +e.target.value }); $("#sizev").textContent = Math.round(e.target.value * 100) + "%"; }'),
    ('size(); open(glb).then(async () => {', 'size(); open(glb).then(async () => { const cg = await new GLTFLoader().parseAsync(Uint8Array.from(atob($("#ctx").textContent.trim()), (c) => c.charCodeAt(0)).buffer, ""); S.add(cg.scene); cg.scene.traverse((o) => { if (o.isMesh) { o.material.polygonOffset = true; o.material.polygonOffsetFactor = 2; o.material.polygonOffsetUnits = 2; } });')])
html = rep(rd(E + '/page.html'), [('<h1>상가 간판 바꾸기</h1>', '<h1>동대문 평화시장 일대 간판 바꾸기</h1>'), ('청계벽산상가 간판 바꾸기', '동대문 평화시장 일대 간판 바꾸기'), ('id="size" min=".2" max="3" step=".01">', 'id="size" min=".1" max="4" step=".01"><span id="sizev" style="flex:none;width:46px;text-align:right;font-size:13px;font-variant-numeric:tabular-nums"></span>'),
    ('<script type="text/plain" id="glb">', '<script type="text/plain" id="ctx">/*CTX*/</script><script type="text/plain" id="glb">')])
with tempfile.TemporaryDirectory() as t:
    os.symlink(os.path.abspath(NM), t + '/node_modules'); open(t + '/ctx.mjs', 'w', encoding='utf8').write(rep(rd(H + '/../make_tenshill/ctx.mjs'), [('if (!t) continue;', 'm.setEmissiveTexture(null).setNormalTexture(null).setOcclusionTexture(null).setMetallicRoughnessTexture(null).setEmissiveFactor([0, 0, 0]); if (!t) continue; if (/ktx/.test(t.getMimeType())) { m.setBaseColorTexture(null).setBaseColorFactor([.5, .51, .5, 1]); continue; }'), ('await io.write(out, d)', 'd.getRoot().listExtensionsUsed().filter((x) => /basisu|webp/i.test(x.extensionName)).forEach((x) => x.dispose()); await io.write(out, d)')])); subprocess.run(['node', t + '/ctx.mjs', O, t + '/ctx.glb', json.dumps(P)], check=True); open(t + '/editor.js', 'w', encoding='utf8').write(js)
    subprocess.run([NM + '/.bin/esbuild', t + '/editor.js', '--bundle', '--minify', '--format=iife', '--log-level=error', '--outfile=' + t + '/out.js'], check=True); js = rd(t + '/out.js'); ctx = b64(t + '/ctx.glb')
for a, b in [('/*SLOTS*/', rd(H + '/shop_slots.json').replace('</', '<\\/')), ('/*CTX*/', ctx), ('/*GLB*/', b64(O + '/signs.glb')), ('/*JS*/', js.replace('</script', '<\\/script'))]: html = html.replace(a, b, 1)
open(ROOT + '/dongdaemun_sign_editor.html', 'w', encoding='utf8').write(html); print('dongdaemun_sign_editor.html', len(html) // 1024, 'KB')
