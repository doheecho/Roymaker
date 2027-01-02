# signs.py 출력폴더: signs_w/e/s.glb를 간판 GLB 하나로 합치고, 간판 편집기(grandpark_sign_editor.html)를 만든다
import sys, json, struct, base64, re, os
O = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); J = None; B = b''
for k in 'wes':
    d = open(f'{O}/signs_{k}.glb', 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + n]); b = d[28 + n:]
    if J is None: J = j; B = b[:j['buffers'][0]['byteLength']]; continue
    B += b'\0' * (-len(B) % 4); off = len(B); B += b[:j['buffers'][0]['byteLength']]; L = {q: len(J.get(q, [])) for q in ('bufferViews', 'accessors', 'images', 'textures', 'samplers', 'materials', 'meshes', 'nodes')}
    for v in j['bufferViews']: v['byteOffset'] = v.get('byteOffset', 0) + off
    for a in j['accessors']: a['bufferView'] += L['bufferViews']
    for a in j['images']: a['bufferView'] += L['bufferViews']
    for a in j['textures']:
        a['source'] += L['images']
        if 'sampler' in a: a['sampler'] += L['samplers']
    def tx(o):
        if isinstance(o, dict):
            for q, v in o.items():
                if q.endswith('Texture'): v['index'] += L['textures']
                else: tx(v)
    for a in j['materials']: tx(a)
    for a in j['meshes']:
        for p in a['primitives']:
            p['attributes'] = {q: v + L['accessors'] for q, v in p['attributes'].items()}; p['material'] += L['materials']
            if 'indices' in p: p['indices'] += L['accessors']
    for a in j['nodes']:
        if 'mesh' in a: a['mesh'] += L['meshes']
        if 'children' in a: a['children'] = [c + L['nodes'] for c in a['children']]
    for q in L:
        if q in j: J.setdefault(q, []).extend(j[q])
    J['scenes'][0]['nodes'] += [q + L['nodes'] for q in j['scenes'][0]['nodes']]
B += b'\0' * (-len(B) % 4); J['buffers'] = [{'byteLength': len(B)}]; js = json.dumps(J, ensure_ascii=False, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out = struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(B)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(B), b'BIN\0') + B
open(f'{O}/signs.glb', 'wb').write(out); NAME = {}
for k in 'wes': NAME.update(json.load(open(f'{O}/signs_{k}.json', encoding='utf8')))
t = open(f'{H}/../make_theater/editor.html', encoding='utf8').read(); t = re.sub(r'const NAME=\{.*?\};', lambda m: 'const NAME=' + json.dumps(NAME, ensure_ascii=False) + ';', t, count=1, flags=re.S)
t = t.replace('국립극장 간판·포스터', '어린이대공원 간판').replace('place_국립극장간판.glb', 'place_어린이대공원_간판.glb'); assert '국립극장' not in t, t[t.index('국립극장') - 60:][:120]
open(f'{H}/../../grandpark_sign_editor.html', 'w', encoding='utf8').write(t.replace('/*GLB*/', base64.b64encode(out).decode())); print('간판', len(J['materials']), 'KB', len(out) // 1024, '이름 없음', [m['name'] for m in J['materials'] if m['name'] not in NAME])
