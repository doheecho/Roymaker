# 간판 편집기(cheonggye_shop_editor.html) 만들기: python3 make_editor.py 상가.glb editor.bundle.js
# 묶음: npx esbuild editor/editor.js --bundle --minify --format=iife --outfile=editor.bundle.js (three 필요)
import sys, os, base64
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: open(p, encoding='utf8').read(); s = rd(os.path.join(H, 'editor/page.html'))
s = s.replace('/*SLOTS*/', rd(os.path.join(H, 'shop_slots.json')).replace('</', '<\\/')).replace('/*GLB*/', base64.b64encode(open(sys.argv[1], 'rb').read()).decode()).replace('/*JS*/', rd(sys.argv[2]).replace('</script', '<\\/script'))
open(os.path.join(H, '../../cheonggye_shop_editor.html'), 'w', encoding='utf8').write(s); print(len(s) // 1024, 'KB')
