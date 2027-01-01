# 입체 글자 윤곽 → glyphs.json: {이름: {w, p: [[바깥, 구멍…]…]}} 글자 높이 1 기준, 왼쪽 아래 원점
import json, os, glob, sys
from shapely.geometry import Polygon
from shapely import affinity
from fontTools.ttLib import TTCollection, TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
H = os.path.dirname(os.path.abspath(__file__)); NM = os.environ['NODE_MODULES']; F = {}
def font(k):
    if k in F: return F[k]
    if ':' in k: a, w = k.split(':'); F[k] = [next(f for f in TTCollection(f'/usr/share/fonts/opentype/noto/Noto{a}CJK-{w}.ttc') if 'KR' in f['name'].getDebugName(1) and 'Mono' not in f['name'].getDebugName(1))]
    else: F[k] = [TTFont(p) for p in sorted(glob.glob(f'{NM}/@fontsource/{k}/files/*-400-normal.woff2'))]
    return F[k]
def glyph(ch, k):
    for f in font(k):
        m = f.getBestCmap()
        if ord(ch) in m: break
    else: raise SystemExit(f'{k}에 {ch} 없음')
    U = f['head'].unitsPerEm; S = f.getGlyphSet(); p = DecomposingRecordingPen(S); S[m[ord(ch)]].draw(p); R, c = [], []
    for o, a in p.value:
        if o == 'moveTo': c = [a[0]]
        elif o == 'lineTo': c.append(a[0])
        elif o == 'curveTo': q = c[-1]; c += [tuple((1-t)**3*q[i]+3*(1-t)**2*t*a[0][i]+3*(1-t)*t*t*a[1][i]+t**3*a[2][i] for i in (0, 1)) for t in (.25, .5, .75, 1)]
        elif o == 'qCurveTo':
            P = list(a); Q = [P[i] if i % 2 == 0 else None for i in range(0)]; pts = P[:-1]; end = P[-1]
            for i, b in enumerate(pts):
                e = end if i == len(pts) - 1 else ((b[0] + pts[i+1][0]) / 2, (b[1] + pts[i+1][1]) / 2); q = c[-1]; c += [tuple((1-t)**2*q[j]+2*(1-t)*t*b[j]+t*t*e[j] for j in (0, 1)) for t in (.34, .67, 1)]
        elif o in ('closePath', 'endPath'): R.append(c)
    g = None
    for q in sorted((Polygon(r).buffer(0) for r in R if len(r) > 2), key=lambda q: -q.area): g = q if g is None else (g.difference(q) if g.contains(q.representative_point()) else g.union(q))
    return affinity.scale(g, 1 / U, 1 / U, origin=(0, 0)), S[m[ord(ch)]].width / U
def text(s, k, vert=False, sp=0.):
    x, G = 0., []
    for ch in s:
        if ch == ' ': x += .32; continue
        g, w = glyph(ch, k); b = g.bounds; G.append(affinity.translate(g, (.5 - (b[0] + b[2]) / 2) if vert else x, -x if vert else 0)); x += (1.0 if vert else w) + sp
    x0, y0 = min(g.bounds[0] for g in G), min(g.bounds[1] for g in G); x1, y1 = max(g.bounds[2] for g in G), max(g.bounds[3] for g in G); k_ = 1 / ((x1 - x0) if vert else (y1 - y0)); out = []
    for g in G:
        g = affinity.scale(affinity.translate(g, -x0, -y0), k_, k_, origin=(0, 0)).simplify(.004)
        for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]): out.append([[[round(a, 4), round(b, 4)] for a, b in r.coords[:-1]] for r in [p.exterior, *p.interiors]])
    return dict(w=round((x1 - x0) * k_, 4), h=round((y1 - y0) * k_, 4), p=out)
SB, SS, SE, BH = 'Sans:Black', 'Sans:Bold', 'Serif:Bold', 'black-han-sans'
T = {'hills': ('평창힐스', SE), 'bs': ('벽산', SS), '101': ('101', SE), '102': ('102', SE), '103': ('103', SE), 'hyung': ('형우럭스빌', 'jua', True), 'chung': ('청기와타운', SB, True), 'chung2': ('청기와타운', SE), 'guibin': ('귀빈빌라', SS), 'summit': ('SUMMIT39', SS), 'arena': ('ARENA', SS), 'sscript': ('Summit', 'nanum-pen-script'), 'bluev': ('BLUESCAPE', SB, True), 'corner': ('THE CORNER KITCHEN', BH), 'sema': ('SeMA CAFE', SS), 'semak': ('서울시립미술아카이브 배움동', SS),
     'oj': ('오징어볶음', SB), 'jy': ('제육볶음', SB), 'bd': ('부대찌개', SB), 'pcd': ('평창동', SS), 'tel': ('T.379-2233', SS), 'sense': ('센스', SE), 'win': ('위닝복싱', SB), 'pt': ('PT', SB), 'cf': ('CrossFit', SB), 'jung': ('중앙부동산', SB), 'green': ('그린', SB), 'pch': ('PYEONG CHANG HILLS', SE), 'pch2': ('벽산평창힐스', SS), 'box': ('복싱', SB, True)}
json.dump({k: text(*v) for k, v in T.items()}, open(os.path.join(H, 'glyphs.json'), 'w'), separators=(',', ':')); print(len(T), os.path.getsize(os.path.join(H, 'glyphs.json')) >> 10, 'KB')
