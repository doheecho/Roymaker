# 로고·간판을 끼우는 자리 → models/place_서강대_간판.glb와 편집기 sogang_sign_editor.html. 로고를 넣은 뒤에는 다시 돌리지 않는다(덮어써진다)
import json, struct, io, base64, re, os; from layout import *; from PIL import Image, ImageDraw, ImageFont
KB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; SG = {n: (w, u, y, a, h) for n, w, u, y, a, h in json.load(open(os.path.join(HERE, 'signs.json'), encoding='utf8'))}
def img(w, h, bg=None, t=None, c='#ffffff', k=.6):
    im = Image.new('RGBA', (w, h), bg or (0, 0, 0, 0))
    if t: d = ImageDraw.Draw(im); f = ImageFont.truetype(KB, int(h * k), index=1); b = d.textbbox((0, 0), t, font=f); d.text(((w - b[2] - b[0]) / 2, (h - b[3] - b[1]) / 2), t, font=f, fill=c)
    return im
def wallq(n, off=.3):
    w, u, y, a, h = SG[n]; p, q = np.array(w[:2]), np.array(w[2:]); t = (q - p) / np.hypot(*(q - p)); N = np.array((-t[1], t[0])); c = p + t * u + N * off; l, r = c - t * a / 2, c + t * a / 2; return [(l[0], y, l[1]), (r[0], y, r[1]), (r[0], y + h, r[1]), (l[0], y + h, l[1])], (N[0], 0, N[1]), a / h
c = Ar['청년광장'].centroid; P = np.array(pts('-896,1579 -1020,1257')); t = P[0] - P[1]; t /= np.hypot(*t); r = np.array((-t[1], t[0])); yy = PADY['청년광장'] + .12; C = np.array((c.x, c.y)); q = [C - r * 7 - t * 7, C + r * 7 - t * 7, C + r * 7 + t * 7, C - r * 7 + t * 7]
SL = [('s_turf', '청년광장 잔디 한가운데 로고(14m)', ([(p[0], yy, p[1]) for p in q], (0, 1, 0), 1), img(512, 512)), ('s_gate', '정문 돌벽 현판(바깥쪽)', wallq('정문 현판', .06), img(1024, 205)), ('s_tower', '성당 종탑 세로 걸개', wallq('종탑 걸개', .24), img(313, 1024)),
      ('s_mary', '메리홀 현관 위 글자', wallq('메리홀', .12), img(1024, 154)), ('s_adam', '아담샬관 현관 차양', wallq('AS', 2.4), img(1024, 85)), ('s_bank', '아루페관 1층 은행 간판', wallq('은행', .56), img(1024, 84, '#1f5fa8', '은행'))]
J = dict(asset=dict(version='2.0', generator='make_sogang'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='서강대_간판', children=[])], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], accessors=[], bufferViews=[]); B_ = bytearray()
def view(b):
    while len(B_) % 4: B_.append(0)
    J['bufferViews'].append(dict(buffer=0, byteOffset=len(B_), byteLength=len(b))); B_.extend(b); return len(J['bufferViews']) - 1
def acc(a, ty, ct): a = np.ascontiguousarray(a); d = dict(bufferView=view(a.tobytes()), componentType=ct, count=len(a), type=ty); ty == 'VEC3' and d.update(min=a.min(0).tolist(), max=a.max(0).tolist()); J['accessors'].append(d); return len(J['accessors']) - 1
al = np.array([p for _, _, (q, _, _), _ in SL for p in q]); o = [round(float((al[:, k].min() + al[:, k].max()) / 2), 2) for k in (0, 2)]
for i, (n, t_, (q, N, _), im) in enumerate(SL):
    b = io.BytesIO(); im.save(b, 'PNG'); J['images'].append(dict(bufferView=view(b.getvalue()), mimeType='image/png', name=n)); J['textures'].append(dict(sampler=0, source=i)); J['materials'].append(dict(name=n, alphaMode='MASK', alphaCutoff=.4, doubleSided=n == 's_turf', pbrMetallicRoughness=dict(baseColorTexture=dict(index=i), metallicFactor=0, roughnessFactor=.8)))
    J['meshes'].append(dict(name=n, primitives=[dict(material=i, attributes=dict(POSITION=acc((np.array(q) - (o[0], 0, o[1])).astype('f4'), 'VEC3', 5126), NORMAL=acc(np.array([N] * 4, 'f4'), 'VEC3', 5126), TEXCOORD_0=acc(np.array([(0, 1), (1, 1), (1, 0), (0, 0)], 'f4'), 'VEC2', 5126)), indices=acc(np.array([0, 1, 2, 0, 2, 3], 'u2'), 'SCALAR', 5123))])); J['nodes'].append(dict(name=n, mesh=i)); J['nodes'][0]['children'].append(i + 1)
while len(B_) % 4: B_.append(0)
J['buffers'] = [dict(byteLength=len(B_))]; js = json.dumps(J, ensure_ascii=False, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); g = struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(B_)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(B_), b'BIN\0') + bytes(B_)
open(ROOT + 'models/place_서강대_간판.glb', 'wb').write(g); json.dump(dict(c=o), open(os.path.join(HERE, 'sign_c.json'), 'w'))
h = open(os.path.join(HERE, '../make_walkerhill/editor.html'), encoding='utf8').read().replace('워커힐 간판 바꾸기', '서강대 로고·간판 넣기').replace('place_워커힐간판', 'place_서강대_간판'); h = re.sub(r'const NAME=\{.*?\};', lambda m: 'const NAME=' + json.dumps({n: t_ + (' — 비어 있음, 배경이 투명한 PNG 권장' if n != 's_bank' else '') for n, t_, *_ in SL}, ensure_ascii=False) + ';', h, flags=re.S)
open(ROOT + 'sogang_sign_editor.html', 'w', encoding='utf8').write(h.replace('/*GLB*/', base64.b64encode(g).decode())); print('간판 자리', len(SL), len(g) // 1024, 'KB')
