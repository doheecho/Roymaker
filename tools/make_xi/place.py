# 기존 동 GLB를 놓는 자리: 이름 → (x, z raw, 회전°(위에서 시계 반대), 가로배율, 세로배율)  — 배율은 모델 m에 대한 값(raw = ×S)
from layout import *
_x = 0.985; _r = 8
PL = {'xi101': (*R_(812, 597), _r, _x, 1), 'xi102': (*R_(1022, 657), _r, _x, 1), 'xi103': (*R_(1252, 716), _r, _x, 1), 'xi104': (*R_(1482, 782), 4, _x, 1),
      'hr201': (*R_(1357, 1230), 0, 1.0, 1), 'hr202': (*R_(1357, 1228), 0, 1.0, 1), 'house': (*R_(1346, 1215), 0, .9, .95), 'jm': (*R_(618, 493), -46.5, .86, .9)}
def T(k, x, z):
    X0, Z0, r, s, _ = PL[k]; r = radians(r); x, z = x * s * S, z * s * S; return X0 + x * cos(r) + z * sin(r), Z0 - x * sin(r) + z * cos(r)
_f = json.load(open(os.path.join(HERE, 'foot.json'))) if os.path.exists(os.path.join(HERE, 'foot.json')) else None
def foot(k):
    src = 'hr' if k in ('hr201', 'hr202', 'house') else k; pre = {'hr201': 'B201', 'hr202': 'B202', 'house': 'House'}.get(k, '')
    from shapely.geometry import MultiPoint
    return unary_union([MultiPoint([T(k, *p) for p in P]).convex_hull for n, P in _f[src] if n.startswith(pre)])
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from PIL import Image; from ground import REG
    f, ax = plt.subplots(1, 2, figsize=(24, 13))
    for a, fn in zip(ax, ('b01aa27f', '4519b6cc')):
        im = Image.open(f'/mnt/user-data/uploads/{fn}-image.png').convert('RGB').resize((2408, 1525)); w, h = im.size; a.imshow(im, extent=[R_(0, 0)[0], R_(w, 0)[0], R_(0, h)[1], R_(0, 0)[1]])
        for k in PL:
            g = foot(k)
            for q in (g.geoms if hasattr(g, 'geoms') else [g]): a.plot(*q.exterior.xy, 'r-', lw=1.5)
        for n, g, *_ in REG:
            if n != 'free': a.plot(*g.exterior.xy, 'm-', lw=.6)
        for r in ROADS: a.plot(*r.line.xy, 'k--', lw=1)
        a.plot(*SITE.exterior.xy, 'b-', lw=1); a.set_xlim(-480, -50); a.set_ylim(620, 160)
    plt.tight_layout(); plt.savefig('/home/claude/w/place.png', dpi=75)
