# 힐스테이트 서울숲리버 간판·로고 편집기(hillstate_sign_editor.html) 만들기 — tools/make_cheonggye/editor를 바꿔 쓴다
# 쓰는 법: NODE_MODULES=… python3 make_editor.py 출력폴더   (build.py를 돌린 다음)
import sys, os, base64, subprocess, tempfile, json, shutil
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, '../..'); E = os.path.join(H, '../make_cheonggye/editor'); O = os.path.abspath(sys.argv[1])
NM = os.environ.get('NODE_MODULES', os.path.join(ROOT, 'node_modules')); rd = lambda p: open(p, encoding='utf8').read(); b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
def rep(s, L):
    for a, b in L:
        assert a in s, a[:60]; s = s.replace(a, b)
    return s
P = [['danji.glb', 0, 0, 0], ['west.glb', 0, 0, 0]] + [[k + '.glb', (x - 290) / 1.55, h / 1.55, (z - 1380) / 1.55] for k, (x, z, h, *_) in json.load(open(H + '/pieces.json')).items() if k != 'gate']
js = rep(rd(E + '/editor.js'), [('"cheonggye-shop-signs"', '"hillstate-shop-signs"'), ('place_청계벽산상가.glb', 'place_힐스테이트서울숲리버간판.glb'),
    ('const shopView = (n) => {', 'const shopView = (n) => { { const l = Object.values(SLOTS).filter((s) => s.shop === n && !s.name.startsWith("빈 자리")).flatMap((s) => s.at.map((a) => [s.w, a])).sort((a, b) => b[0] - a[0])[0]; return look(l[1], Math.max(16, l[0] * 2.4)); }'),
    ('const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0];', 'const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0]; $("#sizev").textContent = Math.round((st?.size || 1) * 100) + "%";'),
    ('set({ size: +e.target.value })', '{ set({ size: +e.target.value }); $("#sizev").textContent = Math.round(e.target.value * 100) + "%"; }'),
    ('size(); open(glb).then(async () => {', 'size(); open(glb).then(async () => { const cg = await new GLTFLoader().parseAsync(Uint8Array.from(atob($("#ctx").textContent.trim()), (c) => c.charCodeAt(0)).buffer, ""); S.add(cg.scene); cg.scene.traverse((o) => { if (o.isMesh) { o.material.polygonOffset = true; o.material.polygonOffsetFactor = 2; o.material.polygonOffsetUnits = 2; } });')])
html = rep(rd(E + '/page.html'), [('<h1>상가 간판 바꾸기</h1>', '<h1>힐스테이트 서울숲리버 간판 바꾸기</h1>'), ('청계벽산상가 간판 바꾸기', '힐스테이트 서울숲리버 간판 바꾸기'), ('id="size" min=".2" max="3" step=".01">', 'id="size" min=".1" max="4" step=".01"><span id="sizev" style="flex:none;width:46px;text-align:right;font-size:13px;font-variant-numeric:tabular-nums"></span>'),
    ('<script type="text/plain" id="glb">', '<script type="text/plain" id="ctx">/*CTX*/</script><script type="text/plain" id="glb">')])
with tempfile.TemporaryDirectory() as t:
    os.symlink(os.path.abspath(NM), t + '/node_modules'); shutil.copy(H + '/../make_tenshill/ctx.mjs', t + '/ctx.mjs'); subprocess.run(['node', t + '/ctx.mjs', O, t + '/ctx.glb', json.dumps(P)], check=True); open(t + '/editor.js', 'w', encoding='utf8').write(js)
    subprocess.run([NM + '/.bin/esbuild', t + '/editor.js', '--bundle', '--minify', '--format=iife', '--log-level=error', '--outfile=' + t + '/out.js'], check=True); js = rd(t + '/out.js'); ctx = b64(t + '/ctx.glb')
for a, b in [('/*SLOTS*/', json.dumps(dict(sorted(json.load(open(H + '/shop_slots.json', encoding='utf8')).items(), key=lambda q: q[1]['shop'] != '힐스테이트')), ensure_ascii=False).replace('</', '<\\/')), ('/*CTX*/', ctx), ('/*GLB*/', b64(O + '/signs.glb')), ('/*JS*/', js.replace('</script', '<\\/script'))]: html = html.replace(a, b, 1)
open(ROOT + '/hillstate_sign_editor.html', 'w', encoding='utf8').write(html); print('hillstate_sign_editor.html', len(html) // 1024, 'KB')
