# oksudong_sign_editor.html 만들기: python3 make_editor.py 굽은폴더   (build.py 다음. 틀은 ../make_theater/editor.html)
import sys, os, re, json, base64
H = os.path.dirname(os.path.abspath(__file__)); O = sys.argv[1]; s = open(H + '/../make_theater/editor.html', encoding='utf8').read(); N = json.load(open(O + '/manifest.json', encoding='utf8'))['names']
def rep(a, b, n=1):
    global s; assert s.count(a) >= 1, a; s = s.replace(a, b)
rep('국립극장 간판·포스터 바꾸기', '옥수동 간판 바꾸기'); rep('place_국립극장간판.glb', 'place_옥수동_간판.glb'); s = re.sub(r'const NAME=\{.*?\};', lambda m: 'const NAME=' + json.dumps(N, ensure_ascii=False, separators=(',', ':')) + ';', s, count=1, flags=re.S)
rep('if(!t)continue;', 'if(!t||!m.name.startsWith("s_"))continue;'); rep('<div id="list"></div>', '<input id="find" placeholder="간판 이름 찾기" style="width:100%;box-sizing:border-box;padding:10px;font:inherit;border:1px solid #cfc8ba;border-radius:8px;margin-bottom:12px"><div id="list"></div>')
rep('$("#save").onclick=', '$("#find").oninput=(e)=>{for(const d of document.querySelectorAll(".c"))d.style.display=d.querySelector("b").textContent.includes(e.target.value.trim())?"":"none"};$("#save").onclick='); rep('/*GLB*/', base64.b64encode(open(O + '/place_옥수동_간판.glb', 'rb').read()).decode())
open(H + '/../../oksudong_sign_editor.html', 'w', encoding='utf8').write(s); print('oksudong_sign_editor.html', len(s) // 1024, 'KB', len(N), '칸')
