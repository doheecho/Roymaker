# 광화문광장 블록 간판 편집기(gwanghwamun_sign_editor.html) 만들기 — 청계벽산상가 간판 편집기(tools/make_cheonggye/editor)를 광화문광장 블록에 맞게 바꿔 쓴다
# 쓰는 법: CTX=/tmp/ctx.glb node tools/make_gwanghwamun/build.mjs  →  python3 tools/make_gwanghwamun/make_editor.py /tmp/ctx.glb
# (esbuild·three가 든 node_modules 폴더를 NODE_MODULES로 알려 준다)
import sys, os, base64, subprocess, tempfile
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(H, '../..'); E = os.path.join(H, '../make_cheonggye/editor')
NM = os.environ.get('NODE_MODULES', os.path.join(ROOT, 'node_modules')); rd = lambda p: open(p, encoding='utf8').read(); b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode()
def rep(s, L):
    for a, b in L:
        assert a in s, a[:60]; s = s.replace(a, b)
    return s
js = rep(rd(E + '/editor.js'), [
    ('"cheonggye-shop-signs"', '"gwanghwamun-block-signs-2"'), ('place_청계벽산상가.glb', 'place_광화문광장블록_간판.glb'), ('이 편집기에서 받은 상가 GLB가', '이 편집기에서 받은 광화문 간판 GLB가'),
    ('new T.PerspectiveCamera(50, 1, 0.1, 900)', 'new T.PerspectiveCamera(50, 1, 0.5, 2500)'),
    ('o.material.map = t; o.userData.page', 'o.material.map = t; if (o.material.emissiveMap) o.material.emissiveMap = t; o.userData.page'), # 스스로 빛나는 간판이라 빛나는 그림도 같이 바꾼다
    ('const SHOPS = [...new Set(Object.values(SLOTS).map((s) => s.shop))];', 'const SHOPS = ["세종문화회관", "정부청사", "광장·세종대로", "새문안로·포시즌스", "새문안로5길(서쪽)", "세종대로23길(북쪽)"];'),
    # 묶음(탭)을 고르면 첫 간판 앞으로 간다(같은 간판이 곳곳에 있어 가운데로 가면 벽 속이다)
    ('const shopView = (n) => {', 'const shopView = (n) => { const s0 = Object.values(SLOTS).find((s) => s.shop === n); look(s0.at[0], Math.max(14, s0.w * (cam.aspect < 1 ? 2.6 : 1.7))); }; const shopView0 = (n) => {'),
    ('const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0];', 'const s = SLOTS[k], st = state[k], a = s.at[i] || s.at[0]; $("#sizev").textContent = Math.round((st?.size || 1) * 100) + "%";'),
    ('set({ size: +e.target.value })', '{ set({ size: +e.target.value }); $("#sizev").textContent = Math.round(e.target.value * 100) + "%"; }'),
    # 배경(건물 큰 덩어리)은 보기만 한다 — GLB에는 안 들어간다
    ('size(); open(glb).then(async () => {', 'size(); open(glb).then(async () => { const cg = await new GLTFLoader().parseAsync(Uint8Array.from(atob($("#ctx").textContent.trim()), (c) => c.charCodeAt(0)).buffer, ""); S.add(cg.scene); cg.scene.traverse((o) => { if (o.isMesh) { o.material.polygonOffset = true; o.material.polygonOffsetFactor = 2; o.material.polygonOffsetUnits = 2; } });'),
])
html = rep(rd(E + '/page.html'), [('청계벽산상가 간판 바꾸기', '광화문광장 간판 바꾸기'), ('상가 간판 바꾸기', '광화문광장 간판 바꾸기'), ('상가를 불러오는', '광화문광장을 불러오는'),
    ('id="size" min=".2" max="3" step=".01">', 'id="size" min=".1" max="4" step=".01"><span id="sizev" style="flex:none;width:46px;text-align:right;font-size:13px;font-variant-numeric:tabular-nums"></span>'),
    ('<script type="text/plain" id="glb">', '<script type="text/plain" id="ctx">/*CTX*/</script><script type="text/plain" id="glb">')])
with tempfile.TemporaryDirectory() as t:
    open(t + '/editor.js', 'w', encoding='utf8').write(js); os.symlink(os.path.abspath(NM), t + '/node_modules')
    subprocess.run([NM + '/.bin/esbuild', t + '/editor.js', '--bundle', '--minify', '--format=iife', '--log-level=error', '--outfile=' + t + '/out.js'], check=True); js = rd(t + '/out.js')
for a, b in [('/*SLOTS*/', rd(H + '/sign_slots.json').replace('</', '<\\/')), ('/*CTX*/', b64(sys.argv[1])), ('/*GLB*/', b64(ROOT + '/models/place_광화문광장블록_간판.glb')), ('/*JS*/', js.replace('</script', '<\\/script'))]: html = html.replace(a, b, 1)
open(ROOT + '/gwanghwamun_sign_editor.html', 'w', encoding='utf8').write(html); print('gwanghwamun_sign_editor.html', len(html) // 1024, 'KB')
