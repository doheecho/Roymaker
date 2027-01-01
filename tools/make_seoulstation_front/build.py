# 서울역 앞(서울스퀘어 둘레) — python3 build.py 출력폴더 [묶음,묶음]   (좌표 layout.py, 윤곽·바닥 ground.py, 무늬·간판 btex.py)
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi')); sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_byeoksan'))
from kit import *; import btex, shapely.ops
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('bfence', 'wire', 'snd', 'brail', 'urail', 'gfen', 'wpick', 'krail', 'fan', 'trel', 'glrail')); OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True)
_dd = open(os.path.join(HERE, '../make_dongdaemun/build.py'), encoding='utf8').read(); _dd = _dd[_dd.index('_src = open('):_dd.index('def gable(P4')]; assert 'exec(_g);' in _dd
exec(_dd.replace('exec(_g);', "exec(_g.replace('for ring in [g.exterior, *g.interiors]:', 'for ring in ([] if n == \"road\" else [g.exterior, *g.interiors]):'));"))      # 아스팔트 가장자리에는 턱을 세우지 않는다
CARS_AT = []
def tower(k, h, tex, rows=None, lob=None, lobh=0, roof='#b4b7b9', par=1.2, cap='#c9ccce', crown=None, mech=True, y=None):      # 고층: 한 무늬로 두르고 1층 띠만 따로
    P = B[k] if isinstance(k, str) else k; y = Y(BY[k]) if y is None else y; top = y + h
    for w in walls(P):
        if lobh: w.face(lob or 'f_lob', 0, w.L, 0, y - 4, y + lobh)
        w.face(tex, 0, w.L, 0, y + lobh, top); w.box('paint', 0, w.L, -.3, .12, top, top + par, crown or cap, 'ftk')
    poly('paint', P, top + .02, True, roof)
    if mech: mech_(P, top)
    return y, top
def mech_(P, top, f=.34, h=4.2, c='#c3c6c8'):
    R = P.minimum_rotated_rectangle; q = shapely.affinity.scale(R, f, f) if R.area < 9000 else shapely.affinity.scale(R, .2, .3); q = q.intersection(P.buffer(-2))
    for g in geoms(q, 15): shell(g, top, h, 'louv' if 'louv' in TX else 'paint', None, .3, c, skirt=0)
import shapely.affinity
def long_(k, dx, dz): P = B[k] if isinstance(k, str) else k; return max(walls(P), key=lambda w: w.L * max(0, float(w.n @ (np.array((dx, dz)) / hypot(dx, dz)))) ** 3)
def mid(w, k, y0, h, o=.15, f=.5, wd=None): v = btex.b.SIGNS[k]; l = min(w.L - .6, h * v[0] / v[1]); c = w.L * f; c = min(max(c, l / 2 + .2), w.L - l / 2 - .2); w.sg(k, c - l / 2, c + l / 2, o, y0, y0 + h)
def trees(L, kinds=('round',), s=1): [tree(*D(*q), R0.choice(kinds), s) for q in L]
def planter(q, r=2.2, h=.7): p = D(*q); y = YG(*p); cyl('conc', X(p[0]), Z(p[1]), y - .3, y + h, r, r, 14, None); blob(X(p[0]), y + h + .2, Z(p[1]), r * .85, .6, r * .85, R0.choice(GREENS))
def gate_sub(q, ang, n, L=8.5):                           # 지하철 출입구: 유리 벽 + 평지붕 + 노란 번호판
    p = D(*q); f = Fr(p[0], p[1], ang); y = YG(*p); box3('conc', f, -L / 2, L / 2, -2, 2, y - .6, y + .4, None, 'nsewt'); box3('paint', f, -L / 2 + .3, L / 2 - .1, -1.6, 1.6, y + .4, y + .42, '#24262a', 't')
    for s in (1, -1): box3('glrail', f, -L / 2, L / 2, s * 1.85 - .02, s * 1.85 + .02, y + .4, y + 1.9, None, 'n' if s < 0 else 's')
    [box3('paint', f, a - .1, a + .1, b - .1, b + .1, y, y + 2.9, '#8d9498', 'nsew') for a in (-L / 2 + .3, 0, L / 2 - .3) for b in (-1.8, 1.8)]; box3('paint', f, -L / 2 - .3, L / 2 + .5, -2.2, 2.2, y + 2.9, y + 3.2, '#5d6468', 'nsewtb')
    a, b = f(L / 2 + .55, 1.9, 0), f(L / 2 + .55, -1.9, 0); sign('subx', (a[0], a[2]), (b[0], b[2]), y + 2.55, y + 3.35, 0); a, b = f(-1, 2.25, 0), f(.2, 2.25, 0); sign(f'x{n}', (a[0], a[2]), (b[0], b[2]), y + 2.3, y + 3.5, 0); a, b = f(.2, -2.25, 0), f(-1, -2.25, 0); sign(f'x{n}', (a[0], a[2]), (b[0], b[2]), y + 2.3, y + 3.5, 0)
def signpost(q, ang, k, w=5.2, h=2, y0=5.2, arm=True):   # 도로 표지 기둥
    p = D(*q); f = Fr(p[0], p[1], ang); y = YG(*p); cyl('paint', f(0, 0, 0)[0], f(0, 0, 0)[2], y - .3, y + y0 + h + .4, .17, n=8, col='#8c9296'); bar('paint', f(0, 0, y + y0 + h + .1), f(w + .8, 0, y + y0 + h + .1), .2, '#8c9296')
    for s in (1, -1): a, b = (f(.8, .1, 0), f(w + .8, .1, 0)) if s > 0 else (f(w + .8, -.1, 0), f(.8, -.1, 0)); sign(k, (a[0], a[2]), (b[0], b[2]), y + y0, y + y0 + h, 0)
small = lambda ks, seed: None
ALLEY = ['a%d' % i for i in range(3, 36) if i not in (4, 14, 15, 29, 30, 31, 32)]
def smalls(area, skip=()):
    r = random.Random(11); ks = ALLEY[:]; r.shuffle(ks); i = 0
    for k in B:
        if k in NAMED or not area.contains(B[k].centroid): continue
        A = B[k].area / S ** 2; n = (r.choice([2, 3, 3, 4]) if A < 110 else r.choice([3, 4, 5, 5]) if A < 260 else r.choice([6, 7, 9]) if A < 600 else r.choice([10, 12, 14])); z = int(k[1:])
        if A > 420:
            y, top = tower(k, 3.5 * n + 1.5, f'f_g{z % 6}', lob='f_lob', lobh=4.6); w = street(k)[0]; w = w[0] if w else long_(k, 0, 1); ksn = [ks[(i + j) % len(ks)] for j in range(max(1, int(w.L / 9)))]; i += len(ksn); [w.sg(q, w.L * (j + .08) / len(ksn), w.L * (j + .92) / len(ksn), .1, y + 3.3, y + 4.4) for j, q in enumerate(ksn)]
        else:
            m = ('rbrick', 'wtile', 'gsid', 'dbrick', 'cbrick', 'wsid', 'stile', 'dsid')[z % 8]; kk = [ks[(i + j) % len(ks)] for j in range(2)]; i += 2; st = bool(street(k, 9)[0])
            bld(k, n, m, fh=3.2, g1=3.6, keys=[kk] if st else None, win=('dwin', 2.0, 1.5, .9), awn=('#3a5a4a', '#8a2f2a', '#3a3a3e')[z % 3:z % 3 + 1] if z % 2 else None, sides=1, vs=(['v%d' % (z % 8 + 1)] if st and n > 2 else ()), mech=A > 120)
def curbtrees(names, step=17, off=2.6, kinds=('round',), s=.95, sides=(1, -1), h0=8, area=None):      # 길가 가로수(보도 안쪽 끝)
    for n in names:
        r = RD[n]
        for sd in sides:
            l = r.line.parallel_offset(r.w / 2 + r.sw + off, 'right' if sd > 0 else 'left')
            if l.geom_type != 'LineString' or l.length < 2 * h0: continue
            for d in np.arange(h0, l.length - h0, step * S):
                p = l.interpolate(d)
                if (area or SITE).contains(p) and SITE.buffer(-1).contains(p) and not any(B[k].distance(p) < 4.5 for k in B) and not SQG.contains(p): tree(p.x, p.y, R0.choice(kinds), s)
# ── 세종대로 동쪽: 그랜드센트럴 · 세브란스빌딩 · 에너지플러스 · 호텔마누 · 한화생명 ──
def draw_sev():
    y, top = tower('sev', 100, 'f_sev', lobh=5, crown='#eef1f3', par=2); w = long_('sev', -.5, .85); mid(w, 'sevv', y + 5.2, 1.5)
    for a in (('sev', .6, .8), ('sev', -.9, -.3)): w = long_(*a); w.box('paint', 0, w.L, 0, 2.6, y + 4.6, y + 5, '#e4e7e9', 'frltb')
    w = long_('sev', .8, .6); w.box('f_sev', w.L * .1, w.L * .9, 0, 7, y + 4.4, y + 5.2, None, 'frltb'); [w.box('paint', s - .3, s + .3, 6, 6.6, y - 1, y + 4.4, '#cfd3d5', 'frlk') for s in (w.L * .14, w.L * .5, w.L * .86)]; w = long_('sev', 0, 1); w.sg('atm', 1, min(8, w.L - 1), .2, y + 1, y + 2.2)
    # 에너지플러스: 돌 틀 + 큰 유리, 3~4층 뚫린 마당, 서울로와 이어지는 다리
    y = Y(BY['gs']); H = 52; P = B['gs']; top = y + H
    for w in walls(P): w.face('stn', 0, w.L, 0, y - 4, y + 9.2); w.face('f_gs', 0, w.L, 0, y + 9.2, top - 2); w.box('paint', 0, w.L, -.3, .5, top - 2, top + .8, '#3a3634', 'ftbk')
    poly('paint', P, top, True, '#a9abac'); mech_(P, top); w = long_('gs', .4, .9); w.box('paint', w.L * .06, w.L * .44, 0, .2, y + .2, y + 4, '#2a3236', 'frlt'); w.box('paint', w.L * .56, w.L * .92, 0, .15, y - .2, y + 4.2, '#1f2427', 'frlt'); w.box('paint', w.L * .34, w.L * .62, 0, .25, y + 10, y + 23, '#20262a', 'frltb'); w.box('wood', w.L * .5, w.L * .62, .2, 1.4, y + 14, y + 17, None, 'frltb')
    mid(w, 'eplus', top - 1.9, 2.4, .6); mid(w, 'eplus2', y + 4.6, .8, .2, .25); mid(w, 'eplus3', y + 4.6, .8, .2, .76); w.sg('eplus3', w.L * .36, w.L * .6, .3, y + 18, y + 19.6)
    # 호텔마누: 베이지 타일 + 비스듬히 튀어나온 창
    P = B['manu']; y = Y(BY['manu']); top = y + 60; r = random.Random(4)
    for w in walls(P):
        w.face('f_lob', 0, w.L, 0, y - 4, y + 8); w.face('tile', 0, w.L, 0, y + 8, top); w.box('paint', 0, w.L, -.3, .1, top, top + 1.2, '#e6dac4', 'ftk')
        if w.L < 6: continue
        n = max(2, int(w.L / 3.1))
        for j in range(15):
            for i in range(n):
                if r.random() < .16: continue
                s = (i + .5) * w.L / n + r.uniform(-.25, .25); v = y + 9.4 + j * 3.3; ww, hh, d = 1.05, .85, .85; a, b_ = s - ww, s + ww
                if r.random() < .5: quad('f_manu', w.P(a, .04, v), w.P(b_, d, v), w.P(b_, d, v + 1.5), w.P(a, .04, v + 1.5), ((0, 1), (.33, 1), (.33, .75), (0, .75))); w.rt('paint', b_, 0, d, v, v + 1.5, '#2a3138'); [tri('paint', *(q if f_ else q[::-1]), ((0, 0),) * 3, '#8d8676') for f_, q in ((1, (w.P(a, .04, v + 1.5), w.P(b_, d, v + 1.5), w.P(b_, .04, v + 1.5))), (0, (w.P(a, .04, v), w.P(b_, d, v), w.P(b_, .04, v))))]
                else: quad('f_manu', w.P(a, d, v), w.P(b_, .04, v), w.P(b_, .04, v + 1.5), w.P(a, d, v + 1.5), ((.33, 1), (.66, 1), (.66, .75), (.33, .75))); w.lt('paint', a, 0, d, v, v + 1.5, '#2a3138'); [tri('paint', *(q if f_ else q[::-1]), ((0, 0),) * 3, '#8d8676') for f_, q in ((1, (w.P(a, d, v + 1.5), w.P(b_, .04, v + 1.5), w.P(a, .04, v + 1.5))), (0, (w.P(a, d, v), w.P(b_, .04, v), w.P(a, .04, v))))]
    poly('paint', P, top, True, '#b5b0a6'); mech_(P, top, .5, 5); [cyl('paint', X(c.x) + dx, Z(c.y), top + 5, top + 11, .07, .04, 5, '#d5d8da') for c in [P.centroid] for dx in (-2, 0, 2)]
    for a in ((.4, .9), (1, -.3)): w = long_('manu', *a); mid(w, 'manu', top - 3, 1.6)
    w = long_('manu', .4, .9); mid(w, 'manu2', y + 6.2, 1.3, .1)
    # 그랜드센트럴: 낮은 몸통 + 두 타워
    P = B['gcp']; y = Y(BY['gcp']); ph = 9
    for w in walls(P): w.face('f_lob', 0, w.L, 0, y - 5, y + 5); w.face('f_lob', 0, w.L, 0, y + 5, y + ph); w.box('paint', 0, w.L, 0, .5, y + ph - .6, y + ph + .6, '#4b4e53', 'ftb')
    poly('paver2', P, y + ph, True); T1 = G_((770, -149), (809, -203), (845, -175), (806, -121)); T2 = G_((813, -116), (852, -169), (893, -139), (856, -87))
    for T, h in ((T1, 118), (T2, 124)):
        T = T.intersection(P.buffer(-.5)); T = max(geoms(T), key=lambda g: g.area)
        for w in walls(T): w.face('f_gc' if w.L > 12 else 'f_gcs', 0, w.L, 0, y + ph, y + h); w.box('paint', 0, w.L, -.4, .1, y + h, y + h + 1.6, '#5d6064', 'ftk')
        poly('paint', T, y + h, True, '#9da0a3'); mech_(T, y + h)
    w = long_('gcp', .6, .8); mid(w, 'gc', y + 5.4, 1.2, .2); mid(w, 'gnd', y + 3, 1.2, .2, .2)
    # 공원: 분홍 고리 조형물, 소나무
    c = D(938, -62); yy = YG(*c); cx, cz = X(c[0]), Z(c[1])
    for k0, rr in ((0, 3.4), (1, 2.8)): [bar('paint', (cx + (k0 * 5 - 2) + rr * cos(a), yy + rr * 1.15 * sin(a), cz + k0 * 1.5), (cx + (k0 * 5 - 2) + rr * cos(a + pi / 14), yy + rr * 1.15 * sin(a + pi / 14), cz + k0 * 1.5), .5, '#e07ab4') for a in np.arange(0, pi, pi / 14)]
    trees([(925, -90), (932, -84), (940, -92), (950, -80), (958, -66), (963, -52), (905, -46), (912, -52), (900, -52)], ('pine',), 1.15); trees([(930, -38), (948, -36), (920, -70)], ('maple', 'round'), .7)
    # 한화생명: 은색 띠 + 굵은 기둥과 계단
    P = B['hw']; y = Y(BY['hw']); top = y + 52
    for w in walls(P):
        w.face('f_lob', 0, w.L, 0, y - 4, y + 5.4); w.face('f_hw', 0, w.L, 0, y + 5.4, top); w.box('paint', 0, w.L, -.3, .3, top, top + 1.4, '#c3c8ca', 'ftbk'); w.L > 12 and [w.box('paint', s - .5, s + .5, 0, .9, y - 2, y + 13, '#b9bec1', 'frlt') for s in np.linspace(.6, w.L - .6, max(3, round(w.L / 7)))]
    poly('paint', P, top, True, '#b0b4b6'); mech_(P, top); w = long_('hw', .45, .9); [w.box('conc', w.L * .1, w.L * .9, 0, 3.6 - i * .55, y - 2, y + .15 - i * .2, None, 'frlt') for i in range(6)]; mid(w, 'hanwha', y + 5.5, 1.3, .95); mid(w, 'hanwha2', top - 1.9, 2, .35)
    P = B['gd']; y = Y(BY['gd']); top = y + 42
    for w in walls(P): w.face('f_gdg' if w.n[0] > .5 or w.n[1] > .8 else 'f_gd', 0, w.L, 0, y - 4, top); w.box('paint', 0, w.L, -.3, .1, top, top + 1, '#e4c8be', 'ftk')
    poly('paint', P, top, True, '#b9a9a2'); mech_(P, top, .5); w = long_('gd', .45, .9); mid(w, 'gaudin', y + 5.5, 4.6, .3); mid(w, 'gaudin2', y + 3.4, 1.3, .3)
    smalls(PART['sev']); gate_sub((637, -72), 2.2, 4); gate_sub((646, 14), 1.25, 5); gate_sub((672, 44), 2.5, 6); gate_sub((702, 60), 2.9, 7)
    trees([(640 + i * 9, -18 + i * 11) for i in range(6)] + [(652 + i * 9, -14 + i * 11) for i in range(5)] + [(700 + i * 12, 62 - i * 1.2) for i in range(6)] + [(706 + i * 12, 54) for i in range(4)] + [(765, 30), (772, 42), (782, 20), (790, 34)], ('ginkgo',), 1.1); curbtrees(['세종대로 3', '세종대로 4', '퇴계로 서행 3', '퇴계로 서행 1'], sides=(1, -1), kinds=('round', 'ginkgo'), area=PART['sev']); curbtrees(['세종대로2길'], 22, 2, ('round', 'pine'), .7, area=PART['sev']); [bush(*D(905 + i * 5, -40 + i * 2.6), .8) for i in range(6)]
# ── 숭례문 마당과 세종대로4길 안쪽 ──
def draw_north():
    smalls(PART['north']); trees([(862 + i * 11, -400 + (i % 3) * 16 - i * 8) for i in range(8)] + [(930 + i * 10, -372 + (i % 2) * 14) for i in range(6)] + [(990, -430), (992, -452), (988, -406), (870, -440), (874, -462)], ('pine', 'round', 'pine'), .95); p = D(958, -462); f = Fr(p[0], p[1], .3); y = YG(*p); box3('stn', f, -2, 2, -.3, .3, y - .3, y + 1.3); a, b = f(-1.8, .33, 0), f(1.8, .33, 0); sign('sl', (a[0], a[2]), (b[0], b[2]), y + .1, y + 1.2, 0)
    curbtrees(['세종대로 1', '세종대로 2', '소월로 1', '소월로 2'], kinds=('ginkgo', 'round'), area=PART['north']); signpost((1002, -372), 3.3, 'toegye', 4.2, 1.5)
def draw_west():
    smalls(PART['west']); curbtrees(['세종대로 1', '세종대로 2', '세종대로 3', '통일로 1'], 19, kinds=('ginkgo', 'round'), area=PART['west']); gate_sub((571, -107), .5, 3)
# ── 퇴계로 남쪽: 메트로타워 · 서울로플라자 · 시티타워 · SK남산그린 · 남대문교회 · 힐튼 공사장 ──
def draw_toe():
    y, top = tower('mt', 80, 'f_mt', lob='stn', lobh=6, crown='#d9d3c8', par=3)
    for a in ((-.45, -.9), (1, -.4), (.45, .9), (-1, .3)): w = long_('mt', *a); [w.box('paint', s - .5, s + .5, 0, .6, top - 14, top + 2, '#d9d3c8', 'frlt') for s in np.linspace(.8, w.L - .8, max(3, round(w.L / 6)))]; w.box('paint', -.3, w.L + .3, 0, 1, top - 15, top - 14, '#e4dfd5', 'frltb')
    for a in ((-.45, -.9), (1, -.4)): mid(long_('mt', *a), 'metro', top - 2.6, 3.4, .75)
    w = long_('mt', -.45, -.9); w.box('stn', w.L * .1, w.L * .42, 0, 5, y - 2, y + 3.4, None, 'frlt'); w.sg('a31', w.L * .14, w.L * .38, 5.1, y + 2, y + 3.3)
    P = B['sp']; y = Y(BY['sp']); top = y + 24
    for w in walls(P):
        w.face('f_sp', 0, w.L, 0, y + 6, top); w.face('conc', 0, w.L, -3, y - 3, y + 6); w.box('paint', 0, w.L, -.2, .8, y + 5.6, y + 6.3, '#e9ebec', 'ftb'); w.box('paint', 0, w.L, -.2, .4, top + 2.4, top + 3, '#f0f1f1', 'ftbk'); [w.box('paint', s, s + .22, .05, .45, y + 6 + (j % 2) * 9, y + 15 + (j % 2) * 9, '#f4f5f5', 'frl') for j, s in enumerate(np.arange(.5, w.L - .4, .9)) if (j // 5) % 2 == 0]; [w.box('paint', s - .7, s + .7, -1.4, .1, y - 3, y + 6, '#e6e8e8', 'frlk') for s in (1, w.L - 1)]
    poly('paint', P, top, True, '#c9cccd'); w = long_('sp', -.45, -.9); mid(w, 'plaza', y + 6.3, 1.1, .85); w.face('paint', 2, w.L - 2, -2.9, y - .2, y + 4.6, None, '#23272b')
    y, top = tower('ct', 92, 'f_ct', lobh=9, crown='#4a4b50', par=2.4); w = long_('ct', -.4, -.9); w.box('f_lob', w.L * .05, w.L * .95, 0, 5, y - 2, y + 10, None, 'frlt'); mid(w, 'terr', y + 8, 1.5, 5.1); mid(w, 'city', top - .2, 2.2, .2); w = long_('ct', 1, -.2); [w.box('paint', s - .8, s + .8, 0, .8, y + 9, top, '#2f3136', 'frlt') for s in (w.L * .3, w.L * .7)]
    P = B['sk']; y = Y(BY['sk']); top = y + 86
    for w in walls(P): w.face('f_sk', 0, w.L, 0, y + 9, top); w.face('f_lob', 0, w.L, .7, y - 4, y + 9); w.box('paint', 0, w.L, -.3, .8, y + 9, y + 9.5, '#dfe3e6', 'ftb'); w.box('paint', 0, w.L, -.3, .1, top, top + 1.4, '#eceef1', 'ftk')
    poly('paint', P, top, True, '#c3c6c8'); mech_(P, top); w = long_('sk', -.3, -.95); w.box('paint', w.L * .44, w.L * .56, 0, .1, y + 9, top, '#2e3a48', 'frlt'); mid(w, 'skg', y + 7.2, 1.3, .8); w = long_('sk', -1, .3); mid(w, 'skb', top - 2.2, 2, .2)
    # 남대문교회: 회색 돌벽 고딕풍, 종탑 + 십자가
    P = B['ch']; y = Y(BY['ch']); shell(P, y, 11, 'lgran', roof='#8a8f94', par=.5, skirt=3); [wins(w, y + 2.2, 'f_manu', 1, 5.5, 1.6, .6) for w in walls(P) if w.L > 6]; p = D(817, 189); f = Fr(p[0], p[1], .46); box3('lgran', f, -2.6, 2.6, -2.6, 2.6, y - 2, y + 22); T_ = f(0, 0, y + 31); Q = [f(a, b, y + 22) for a, b in ((-2.7, 2.7), (2.7, 2.7), (2.7, -2.7), (-2.7, -2.7))]; [tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, '#5d6b74') for i in range(4)]; bar('paint', T_, (T_[0], T_[1] + 3, T_[2]), .18, '#e9e6da'); bar('paint', (T_[0] - .8, T_[1] + 2.1, T_[2]), (T_[0] + .8, T_[1] + 2.1, T_[2]), .18, '#e9e6da'); w = long_('ch', -.45, -.9); mid(w, 'church', y + 8.6, 1.4)
    # 옛 힐튼 자리: 가림막, 흙, 타워크레인, 컨테이너
    P = B['hil']; y = Y(BY['hil']); shell(P, y, 16, 'f_g1', roof='#c9ccce', skirt=5); ring = list(CONS.intersection(SITE.buffer(-1)).buffer(-.5).exterior.coords) if CONS.intersection(SITE.buffer(-1)).geom_type == 'Polygon' else list(max(geoms(CONS.intersection(SITE.buffer(-1))), key=lambda g: g.area).exterior.coords)
    L_ = LineString(ring).segmentize(7); C_ = [tuple(c) for c in L_.coords]; H_ = gha([c[0] for c in C_], [c[1] for c in C_])
    for (a, b_), (h0, h1) in zip(zip(C_, C_[1:]), zip(H_, H_[1:])):
        if dist(a, b_) < .2: continue
        q = [V3(a, Y(h0) - .8), V3(b_, Y(h1) - .8), V3(b_, Y(h1) + 4), V3(a, Y(h0) + 4)]; l = dist(a, b_) / S / 8; quad('hoard', *q, ((0, 1), (l, 1), (l, 0), (0, 0))); quad('hoard', *q[::-1], ((0, 0), (l, 0), (l, 1), (0, 1))[::1])
    for q, hh, a0 in (((985, 290), 62, .5), ((1020, 350), 54, 2.3)):
        p = D(*q); y = YG(*p); f = Fr(p[0], p[1], a0); [bar('paint', f(a, b, y - 1), f(a, b, y + hh), .28, '#e8a020') for a in (-.9, .9) for b in (-.9, .9)]; [bar('paint', f(-.9 if i % 2 else .9, s, y + i * 3), f(.9 if i % 2 else -.9, s, y + i * 3 + 3), .14, '#e8a020') for i in range(hh // 3) for s in (-.9, .9)]
        box3('paint', f, -1.3, 1.3, -1.3, 1.3, y + hh, y + hh + 2.4, '#f2f2f0'); [bar('paint', f(-14, s, y + hh + 2.6), f(44, s, y + hh + 2.6), .24, '#e8a020') for s in (-.7, .7)]; bar('paint', f(-14, 0, y + hh + 4), f(44, 0, y + hh + 3.4), .24, '#e8a020'); [bar('paint', f(s, -.7, y + hh + 2.6), f(s + 1.5, 0, y + hh + 3.9), .1, '#e8a020') for s in range(-13, 43, 3)]; box3('conc', f, -14, -11, -1, 1, y + hh + .4, y + hh + 2.6); bar('paint', f(0, 0, y + hh + 2.4), f(0, 0, y + hh + 9), .3, '#e8a020'); bar('paint', f(0, 0, y + hh + 9), f(30, 0, y + hh + 3.6), .08, '#50555a'); bar('paint', f(0, 0, y + hh + 9), f(-12, 0, y + hh + 3.6), .08, '#50555a')
    r = random.Random(6)
    for i in range(7): p = D(r.uniform(915, 990), r.uniform(415, 455)); y = YG(*p); box3('paint', Fr(p[0], p[1], .1 + i), -3, 3, -1.2, 1.2, y - .2, y + 2.5, r.choice(['#3a6ab0', '#dfe2e4', '#d8742c', '#4a8a5a']))
    L = LineString(D_((1003, 232), (992, 205), (985, 186))); w = Wall(D(962, 207), D(1040, 207))
    rest(); smalls(PART['toe']); curbtrees(['퇴계로 동행 1', '퇴계로 동행 2', '퇴계로 동행 3'], 15, kinds=('pine',), s=1.05, sides=(1,), area=PART['toe']); curbtrees(['퇴계로2길'], 14, 2, ('round', 'maple', 'pine'), .7, area=PART['toe']); trees([(1060 + (i % 4) * 9, 20 + i * 8) for i in range(15)] + [(1092, 160), (1104, 176), (1116, 190), (1080, 190), (1094, 214), (1110, 226), (1080, 236), (1120, 214), (1064, 180)], ('pine', 'round', 'pine'), 1.1); gate_sub((684, 166), .7, 8); gate_sub((662, 206), 1.5, 9)
    for i in range(16): p = D(1046 + i * 1.5, 12 + i * 4.2)      # 남산 오르막 돌계단(SK 옆)
# ── 후암로 쪽 ──
def draw_huam():
    y, top = tower('fi', 62, 'f_fi', lobh=5, par=2); mid(long_('fi', -.4, .9), 'fisp', y + 5.1, 1.5); mid(long_('fi', -.9, .3), 'fisp', top - 1, 2.2, .2)
    y, top = tower('lg', 92, 'f_lg', lobh=6, par=2); w = long_('lg', .1, 1); mid(w, 'lgs', y + 6.2, 1.7); w.sg('lgb', w.L * .08, w.L * .36, .2, y + 3.2, y + 4.9); mid(long_('lg', 0, -1), 'lgs', top - 1, 2.4, .2); w.box('paint', w.L * .4, w.L * .7, 0, 4, y + 5, y + 5.5, '#e9ebec', 'frltb')
    y, top = tower('tt', 116, 'f_tt', lobh=6, par=2.4); mid(long_('tt', 0, -1), 'ttow', top - .4, 2.4, .2); mid(long_('tt', -1, 0), 'ttow', y + 6.2, 1.8, .2)
    y, top = tower('tp', 66, 'f_tp', lobh=4.6, lob='stn'); mid(long_('tp', .1, 1), 'tra', y + 4.7, 1.3, .2); w = long_('tp', .1, 1); w.sg('a32', w.L * .1, w.L * .5, .15, y + 3, y + 4.3)
    y, top = tower('cj', 76, 'f_cj', lobh=6, par=2); mid(long_('cj', 0, 1), 'cjg', y + 6.2, 1.8); mid(long_('cj', 1, 0), 'cjg', top - .4, 2.2, .2); y, top = tower('hd', 27, 'f_g2', lobh=4, par=1); mid(long_('hd', -.2, 1), 'haeden', y + 4.1, 1.2)
    smalls(PART['huam']); gate_sub((716, 512), 2.5, 10); curbtrees(['후암로 2', '후암로 3', '후암로 4', '후암로58길 3', '소월로 6', '소월로 5', '소월로 4'], 16, kinds=('round', 'ginkgo'), area=PART['huam']); trees([(1075, 405), (1082, 420), (1078, 440), (1086, 455), (1000, 480), (985, 412), (830, 592), (850, 594), (870, 596), (890, 598), (910, 600), (1078, 550), (1080, 570), (1082, 590), (1076, 610)], ('pine', 'round'), .95)
    [car(*D(980 + (i % 2) * 14, 412 + (i // 2) * 7), 0) for i in range(12)]; [car(*D(1062 + (i % 2) * 18, 275 + (i // 2) * 8), 0) for i in range(18)]; signpost((700, 498), .4, 'huam', 4.2, 1.5)
# ── 환승센터와 역 앞 ──
def canopy(L, hw, s0, s1, h=3.5):                         # 굽은 유리 지붕: 가운데 줄 흰 기둥에서 두 팔이 뻗는다
    n = max(2, round((s1 - s0) / 3)); Q = []
    for i in range(n + 1):
        d = s0 + (s1 - s0) * i / n; p = np.array(L.interpolate(d * S).coords[0]); q = np.array(L.interpolate(min(L.length, d * S + .5)).coords[0]); q = q if dist(p, q) > .1 else p + (p - np.array(L.interpolate(d * S - .5).coords[0])); u = (q - p) / dist(p, q); nn = np.array((-u[1], u[0])); y = YG(*p); Q.append([V3(p + nn * a * hw * S, y + h + b) for a, b in ((-1, .55), (-.5, .12), (0, 0), (.5, .12), (1, .55))])
        if i % 2 == 0: c = V3(p, 0); cyl('paint', c[0], c[2], y - .2, y + h - .1, .11, n=7, col='#eef0f1', cap=False); [bar('paint', (c[0], y + h - .9, c[2]), Q[-1][j], .1, '#eef0f1') for j in (0, 4)]
    for a, b in zip(Q, Q[1:]):
        for j in range(4): q = (a[j], b[j], b[j + 1], a[j + 1]); v = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); q = q if v[1] > 0 else q[::-1]; quad('canopy', *q); quad('canopy', *q[::-1])
        [bar('paint', a[j], b[j], .12, '#e4e7e8') for j in (0, 4)]
def draw_cen():
    lines = dict(P1=((513, 314), (513, 420)), P2=((545.5, 228), (547, 392)), P3=((556.5, 226), (558, 388)), P4=((583, 186), (587, 250), (588, 372)), P5=((609, 180), (613.5, 240), (616, 340))); cv = dict(P1=((2, 22), (40, 64)), P2=((4, 34), (40, 70), (76, 98)), P3=((4, 40), (64, 98)), P4=((6, 30), (52, 66), (88, 112)), P5=((4, 34), (60, 94)))
    for i, (k, v) in enumerate(lines.items()):
        L = LineString(D_(*v)); hw = {'P1': 2.5, 'P2': 2.4, 'P3': 1.9, 'P4': 2.4, 'P5': 2.5}[k]; [canopy(L, hw, a, b_) for a, b_ in cv[k] if b_ <= L.length / S - 1]
        for a, b_ in cv[k]:
            if b_ > L.length / S - 1: continue
            for d in np.arange(a + 3, b_ - 2, 9): p = L.interpolate(d * S); q = L.interpolate(d * S + 1); f = Fr(p.x, p.y, atan2(-(q.y - p.y), q.x - p.x)); y = YG(p.x, p.y); box3('wood', f, -1.3, 1.3, -.22, .22, y + .4, y + .48, None, 'nsewt'); [box3('paint', f, x - .05, x + .05, -.2, .2, y, y + .4, '#6b7074', 'nsew') for x in (-1, 1)]
        for e, d in ((i + 1, 1.5), (i + 1, L.length / S - 1.5)):       # 번호 표지
            p = L.interpolate(d * S); q = L.interpolate(min(L.length, d * S + 1)) if d < 5 else L.interpolate(d * S - 1); f = Fr(p.x, p.y, atan2(-(q.y - p.y), q.x - p.x)); y = YG(p.x, p.y); box3('paint', f, -.09, .09, -.75, .75, y, y + 3.2, '#3a4046')
            for s in (1, -1): a, b = (f(.11, .7, 0), f(.11, -.7, 0)) if s > 0 else (f(-.11, -.7, 0), f(-.11, .7, 0)); sign(f'n{e}', (a[0], a[2]), (b[0], b[2]), y + 1.3, y + 3.1, 0)
        if k in ('P2', 'P4'): p = L.interpolate(L.length * .36); q = L.interpolate(L.length * .36 + 1); f = Fr(p.x, p.y, atan2(-(q.y - p.y), q.x - p.x)); y = YG(p.x, p.y); [(lambda a, b: sign('tc', (a[0], a[2]), (b[0], b[2]), y + 2.3, y + 3.1, 0))(*((f(-2.4, .1, 0), f(2.4, .1, 0)) if s > 0 else (f(2.4, -.1, 0), f(-2.4, -.1, 0)))) for s in (1, -1)]
    a_, b__ = D(551.2, 232), D(552.6, 386); L = LineString((a_, b__)).segmentize(8); C_ = list(L.coords)      # 2·3번 사이 울타리
    for a, b in zip(C_, C_[1:]): q = [V3(a, YG(*a)), V3(b, YG(*b)), V3(b, YG(*b) + 1.1), V3(a, YG(*a) + 1.1)]; l = dist(a, b) / S / 2; quad('glrail', *q, ((0, 1), (l, 1), (l, 0), (0, 0)))
    # 화살표·빗금: 넓은 아스팔트 위 안전지대
    def hatch(P, step=3.2, w=.45):
        P = G_(*P).intersection(shapely.ops.unary_union([g for n, g, f, m in REG if m == 'asph']).buffer(-.6)); bd = P.bounds
        for c in np.arange(bd[0] + bd[1], bd[2] + bd[3], step * S):
            for g in geoms(P.intersection(Polygon([(c - bd[3], bd[3]), (c - bd[3] + w * S * 1.4, bd[3]), (c - bd[1] + w * S * 1.4, bd[1]), (c - bd[1], bd[1])])), .4):
                E, T_ = earcut(g); [tri('paint', *[V3(E[i], Y(float(ASP(*E[i])[0])) + .05) for i in ((a, b, c_) if (E[b][0] - E[a][0]) * (E[c_][1] - E[a][1]) - (E[b][1] - E[a][1]) * (E[c_][0] - E[a][0]) < 0 else (a, c_, b))], ((0, 0),) * 3, '#e9e9e4') for a, b, c_ in T_]
    for P in (((512, 30), (535, 62), (520, 110), (504, 70)), ((560, 60), (583, 60), (585, 110), (556, 130)), ((606, 60), (640, 92), (640, 118), (606, 105)), ((575, 480), (592, 490), (575, 590), (560, 560)), ((625, 556), (660, 580), (625, 620), (606, 600)), ((560, -10), (590, -60), (600, -30), (582, 6))): hatch(P)
    trees([(505, 130), (504, 160), (498, 230), (497, 260), (496, 290), (495, 330), (495, 360)], ('round', 'pine'), .9); [planter(q) for q in ((484, 150), (484, 180), (482, 250), (482, 300), (668, 118 - 34), (650, 96))]; signpost((664, 118), 2.9, 'sejong', 6.4, 2.5); signpost((493, 150), 0, 'hangang', 4.6, 1.5); y, top = tower('pt', 96, 'f_pt', lobh=6, par=2); mid(long_('pt', -.5, -.8), 'kcc', y + 6.1, 1.5); mid(long_('pt', .6, -.7), 'pent', y + 6.1, 1.4); gate_sub((622, 660), 1.2, 11); trees([(655, 626), (700, 604), (720, 612), (738, 628), (756, 650), (740, 668)], ('round', 'ginkgo'), .9); smalls(PART['cen'])
# ── 서울로7017 동쪽 끝 쉼터 ── (상판·기둥·계단은 서울역 GLB(place_서울역.glb)에 이미 들어 있어서 여기서는 만들지 않는다)
def rest():
    for q, rr, h in (((962, -13), 2.2, 6.5), ((1005, -34), 1.9, 4)):
        p = D(*q); c = V3(p, 0); g = float(outer(*p)[0]) / S; cyl('conc', c[0], c[2], g - 1, g + h, rr, n=26); sign('s7017', (c[0] - 1.9, c[2] + rr + .05), (c[0] + 1.9, c[2] + rr + .05), g + h - 1.3, g + h - .3, 0)
    trees([(985, -22), (1022, -41), (1040, -50)], ('round',), .8)
# ── 묶음 ──
PART = dict(north=G_((850, -600), (1200, -600), (1200, -100), (1030, -100), (1000, -122), (950, -140), (905, -190), (868, -216), (770, -266), (700, -300)), west=G_((380, -520), (870, -560), (790, -330), (690, -190), (600, -60), (440, -60)), toe=G_((690, 138), (800, 88), (1000, -12), (1200, -110), (1200, 400), (1095, 404), (1003, 404), (1003, 480), (900, 480), (862, 345), (800, 330), (795, 215), (660, 215), (652, 180)), huam=G_((655, 455), (786, 360), (862, 345), (900, 480), (1003, 480), (1003, 404), (1200, 404), (1200, 700), (700, 700)))
PART['cen'] = G_((380, -62), (600, -62), (640, 90), (720, 110), (655, 178), (655, 455), (700, 560), (770, 640), (780, 700), (600, 780), (400, 780)).union(G_((600, 560), (790, 560), (790, 700), (600, 700)))
_done = PART['north'].union(PART['west']); PART['toe'] = PART['toe'].difference(_done); _done = _done.union(PART['toe']); PART['cen'] = PART['cen'].difference(_done); _done = _done.union(PART['cen']); PART['huam'] = PART['huam'].difference(_done); _done = _done.union(PART['huam']); PART['sev'] = SITE.buffer(20).difference(_done)
for k in B:                                               # 건물은 한 묶음에만
    if k in NAMED: o = max(PART, key=lambda p: PART[p].intersection(B[k]).area); [PART.__setitem__(p, PART[p].union(B[k].buffer(.02)) if p == o else PART[p].difference(B[k].buffer(.02))) for p in PART]
AT = dict(north=(930, -330), west=(600, -290), sev=(800, -60), toe=(950, 170), huam=(930, 500), cen=(570, 260)); GF = dict(north=draw_north, west=draw_west, sev=draw_sev, toe=draw_toe, huam=draw_huam, cen=draw_cen); SNAME = dict(north='숭례문 남쪽', west='세종대로 서쪽', sev='세브란스빌딩~한화생명', toe='메트로타워~SK', huam='후암로', cen='환승센터')
ALLREG = REG
def shift(c): ox, oz = X(c[0]), Z(c[1]); [s.__setitem__(slice(0, 5), ([(p[0] - ox, p[1], p[2] - oz) for p in s[0]], s[1], s[2], s[3], s[4])) for s in G.values()]
SLOT = {}; CEN = {}; ALLSQ = []; _only = sys.argv[2].split(',') if len(sys.argv) > 2 else list(AT)
for t in _only:
    G.clear(); SQ.clear(); GRP[0] = SNAME[t]; R0.seed(7)
    REG = [(n, q, f, m) for n, g, f, m in ALLREG for q in geoms(g.intersection(PART[t]), .3)]; ground()
    GF[t](); c = D(*AT[t]); CEN[t] = [round(c[0], 1), round(c[1], 1)]
    for k in list(G): G[k] = list(G[k])
    shift(c); save(os.path.join(OUTD, f'{t}.glb'), 'SeoulStationFront_' + t); G.clear(); ALLSQ += SQ
c = D(*AT['cen']); ox, oz = X(c[0]), Z(c[1])
for pt, k, x, y, z, w, h, nx, nz in ALLSQ:
    x -= ox; z -= oz; tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'SeoulStationFrontSigns')
if len(_only) == len(AT): json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); print('간판', len(SLOT), '안 쓴 간판', sorted(set(btex.SHOPC) - set(SLOT)))
