# 묘역(백범·삼의사·임정요인), 의열사와 의열문, 창열문, 동상 둘, 북한반공투사위령탑
from kit import *
ST_, SD_ = '#d8d5cc', '#3d4350'
def stele(f, a, b, k, h=1.55, w=.56, t=.2, bw=1.15, plate=True, y=0., dark='#2f3440'):      # 비석: 받침 두 단 + 검은 몸돌
    f.box('gran', a - bw / 2, a + bw / 2, b - .42, b + .42, y - .3, y + .32, ST_); f.box('gran', a - bw * .4, a + bw * .4, b - .33, b + .33, y + .32, y + 1.0, '#cfccc3'); plate and f.face('s_bt', a - bw * .32, a + bw * .32, b + .335, y + .4, y + .92); f.box('gran', a - w * .68, a + w * .68, b - .24, b + .24, y + 1.0, y + 1.16, '#e2dfd6'); f.box('paint', a - w / 2, a + w / 2, b - t / 2, b + t / 2, y + 1.16, y + 1.16 + h, dark); hh = min(h * .94, w * .8 / AS[k]); f.face(k, a - hh * AS[k] / 2, a + hh * AS[k] / 2, b + t / 2 + .012, y + 1.16 + (h - hh) / 2, y + 1.16 + (h + hh) / 2)
def altar(f, b, w=1.9, d=1.05, y=0., h=.52):                # 상석과 향로석
    [f.box('gran', s * w * .34 - .16, s * w * .34 + .16, b - d * .36, b + d * .36, y - .2, y + h - .2, '#c9c5bb', 'frlk') for s in (-1, 1)]; f.box('gran', -w / 2, w / 2, b - d / 2, b + d / 2, y + h - .2, y + h + .06, '#dcd9d0'); f.box('gran', -.24, .24, b + d / 2 + .25, b + d / 2 + .7, y - .2, y + .42, '#d2cec4'); f.cyl('bronze', 0, b + d / 2 + .47, y + .42, y + .62, .12, .16, 10, '#8a6a34')
def kerb(f, half, b, y0, y1, step=2.6):                     # 봉분 앞 화강석 단
    n = max(2, round(2 * half / step)); [f.box('gran', -half + 2 * half * i / n + .015, -half + 2 * half * (i + 1) / n - .015, b - .18, b + .18, y0, y1, ('#d9d6cd', '#d2cec4', '#dedbd2')[i % 3], 'frlkt') for i in range(n)]
def tree_guard(): pass
# ── 백범 김구 선생 묘 ──
T_ = TKIM; f = Fr(T_.c, T_.f, T_.hb, H_); dt = (T_.hb - T_.ht) / S; kerb(f, T_.half, T_.cb - .15, -dt - .3, .14)
f.cyl('gran', 0, 0, -.2, .32, 3.55, n=28, col='#d6d2c8'); f.dome('lawnt', 0, 0, .3, 3.4, 3.4, 1.75, 28, 8); altar(f, 2.9 + .55 * 0 + .1, 2.2, 1.1); f.dome('lawnt', 0, -5.2, -.3, 9.5, 3.6, 1.0, 24, 4)
def lantern(f, a, b, k=1.):                                # 장명등
    P = lambda *z: f.cyl('gran', a, b, *[v * k for v in z[:2]], *[v * k for v in z[2:4]], n=8, col=z[4], ph=pi / 8); P(-.2, .28, .62, .62, '#d4d0c6'); P(.28, .46, .5, .4, '#dad6cc'); P(.46, 1.2, .24, .24, '#d0ccc2'); P(1.2, 1.38, .32, .5, '#dad6cc'); P(1.38, 1.9, .34, .34, '#d6d2c8'); P(1.9, 2.02, .72, .68, '#c9c5bb'); P(2.02, 2.36, .66, .16, '#d2cec4'); P(2.36, 2.62, .12, .05, '#d8d4ca'); [f.at(a, b, 0, r).face('paint', -.13 * k, .13 * k, .318 * k, 1.47 * k, 1.8 * k, col='#3a3732') for r in (0, 90, 180, 270)]
lantern(f, -3.6, 4.3 - 1.4, 1.05)                          # 앞에서 볼 때 왼쪽
a, b = 4.6, 1.6; f.box('gran', a - .8, a + .8, b - .55, b + .55, -.3, .35, ST_); f.box('gran', a - .62, a + .62, b - .42, b + .42, .35, .75, '#c7c3b9'); f.box('gran', a - .42, a + .42, b - .2, b + .2, .75, 2.75, '#e2dfd6'); f.sign('s_bk', a, b + .212, 1.75, 1.85)
f.box('gran', a - .75, a + .75, b - .48, b + .48, 2.75, 2.9, '#cdc9bf'); [f.quad('gran', *q, col='#c3bfb5') for q in (((a - .8, b + .52, 2.9), (a + .8, b + .52, 2.9), (a + .45, b, 3.32), (a - .45, b, 3.32)), ((a + .8, b - .52, 2.9), (a - .8, b - .52, 2.9), (a - .45, b, 3.32), (a + .45, b, 3.32)))]; [H_.tri('gran', [f.p(*q) for q in z], col='#bcb8ae') for z in (((a + .8, b + .52, 2.9), (a + .8, b - .52, 2.9), (a + .45, b, 3.32)), ((a - .8, b - .52, 2.9), (a - .8, b + .52, 2.9), (a - .45, b, 3.32)))]; f.box('gran', a - .5, a + .5, b - .08, b + .08, 3.26, 3.42, '#b9b5ab')
for s in (-1, 1):                                          # 망주석
    a, b = s * 7.2, 2.0; f.cyl('gran', a, b, -.3, .3, .55, n=8, col='#cfcbc1', ph=pi / 8); f.cyl('gran', a, b, .3, .52, .44, .34, 8, '#d8d4ca', ph=pi / 8); f.cyl('gran', a, b, .52, 2.3, .24, .2, 8, '#d2cec4', ph=pi / 8); f.cyl('gran', a, b, 1.95, 2.1, .29, n=8, col='#dad6cc', ph=pi / 8); f.cyl('gran', a, b, 2.3, 2.44, .3, .26, 8, '#dad6cc', ph=pi / 8); f.cyl('gran', a, b, 2.44, 2.85, .2, .04, 8, '#d2cec4', ph=pi / 8)
# ── 삼의사 묘(왼쪽부터 안중근 빈 무덤·이봉창·윤봉길·백정기), 임정 요인 묘(왼쪽부터 조성환·이동녕·차리석) ──
def rowtomb(T_, names, chars=None, flags=False, R=1.28):
    f = Fr(T_.c, T_.f, T_.hb, H_); dt = (T_.hb - T_.ht) / S; n = len(names); kerb(f, T_.half, T_.cb - .15, -dt - .35, .12); altar(f, T_.cb + 1.5, 2.3, 1.1, -dt + .0)
    f.dome('lawnt', 0, -4.6, -.3, T_.half * .92, 3.4, .95, 24, 4)
    for i, k in enumerate(names):
        c = (i - (n - 1) / 2) * T_.gap - .35; f.dome('lawnt', c, 0, -.06, R, R * 1.12, 1.25, 20, 6)
        f.box('gran', c - 1.12, c + .5, R * 1.02, R * 1.02 + .42, -.2, .56, ST_); f.box('gran', c + .5, c + 1.0, R * 1.02 + .04, R * 1.02 + .38, -.2, .46, '#b7b3a9'); [f.face('paint', c + .58 + j * .12, c + .64 + j * .12, R * 1.02 + .385, .06, .34, col='#8f8b82') for j in range(3)]
        if chars: f.sign(chars[i], c - .3, R * 1.02 + .43, .2, .46)
        if k == 's_b1': f.box('gran', c + .98, c + 1.98, R * .55, R * .55 + .8, -.2, .3, ST_); f.quad('paint', (c + 1.05, R * .55 + .72, .42), (c + 1.91, R * .55 + .72, .42), (c + 1.91, R * .55 + .1, .86), (c + 1.05, R * .55 + .1, .86), col='#26282c'); f.box('paint', c + 1.05, c + 1.91, R * .55 + .1, R * .55 + .72, .3, .42, '#26282c', 'frlk'); f.sign(k, c + 1.48, R * .55 + .05, .6, .05) if 0 else None
        else: stele(f, c + 1.5, R * .62, k)
        if flags and k != 's_b1': f.box('paint', c + .1, c + .86, R * .9, R * .9 + .05, .55, 1.1, '#e9e7e0'); f.face('s_taeg', c + .12, c + .84, R * .9 + .06, .59, 1.07)
rowtomb(T3, ('s_b1', 's_b2', 's_b3', 's_b4'), ('s_y1', 's_y2', 's_y3', 's_y4'), True); rowtomb(TIM, ('s_b5', 's_b6', 's_b7'), R=1.4)
for T_, k, n in ((TKIM, 's_i1', '백범 묘 길'), (T3, 's_i2', '삼의사 묘 길'), (TIM, 's_i3', '임정요인 묘 길')):   # 길 들머리의 안내석과 돌기둥 문
    L = PT[n]['L']; d = {'백범 묘 길': 14, '삼의사 묘 길': 5, '임정요인 묘 길': 80}[n]; c, e = [np.array(L.interpolate(d + q).coords[0]) for q in (0, 1)]; u = U_(e - c); w = np.array((-u[1], u[0])); hw = PT[n]['w'] / 2; plate(c + w * (hw + 2.4) - u * 1.5, -u, k)
    for s in (-1, 1): q = c + w * s * (hw + .7) + u * 2; g = Fr(q, -u, gh(*q), H_); g.box('rock', -.35, .35, -.35, .35, -.5, 1.75); g.box('gran', -.42, .42, -.42, .42, 1.75, 1.92); gt = Fr(q + w * s * .2, -u * .5 + w * s * .8, gh(*q), H_); [gt.bar('paint', (a, 0, .1), (a, 0, 1.5), .025, '#23282a', 4) for a in np.linspace(.2, 1.5, 6) * (1 if gt.r @ u > 0 else -1)]; [gt.bar('paint', (.15 * (1 if gt.r @ u > 0 else -1), 0, y), (1.55 * (1 if gt.r @ u > 0 else -1), 0, y), .03, '#23282a', 4) for y in (.15, 1.45)]
for s_ in STRS[:3]:                                         # 돌계단 옆 낮은 돌
    for sd in ('left', 'right'):
        l = s_['L'].parallel_offset((2.2 if s_ is not STRS[0] else 2.6) + .35, sd)
        if l.geom_type == 'LineString' and l.length > 4: n = max(2, round(l.length / 3)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; Y_ = [float(s_['lin'](*p)[0]) for p in P]; [H_.box('gran', ((X(a[0]) + X(b[0])) / 2, (Z(a[1]) + Z(b[1])) / 2), b - a, np.hypot(*(b - a)) / 2 / S + .02, .2, min(y0, y1) / S - .5, y0 / S + .32, y1b=y1 / S + .32) for a, b, y0, y1 in zip(P, P[1:], Y_, Y_[1:])]
# ── 의열사 ──
f = Fr(SHC, SHF, HSHR, H_); f.box('gran', -9.6, 9.6, -4.9, 3.62, -.5, .78, '#cbc6ba'); f.box('gran', -9.75, 9.75, -5.05, 3.75, .66, .8, '#dcd8ce')
for a0, a1 in ((-5.2, -3.0), (-1.3, 1.3), (3.0, 5.2)):        # 기단에 오르는 계단(높이 0.32 → 0.8m)
    f.box('gran', a0, a1, 3.75, 4.35, .2, .64, '#d6d2c8', 'frlt'); f.box('gran', a0, a1, 4.35, 4.95, .2, .48, '#d6d2c8', 'frlt')
hanok(f.at(0, -.6), 8.0, 3.1, 7, 3.25, 1.95, 3.5, '팔작', .8, ['문'] * 7, True, ['벽'] * 7, .2, 2, 's_sa')
g = Fr(SHG, SHF, HSHR, H_); hanok(g, 4.5, 1.75, 3, 3.3, 1.45, 2.2, '맞배', .05, None, False, None, .2, 2, 's_mun')
for i, a in enumerate((-3.0, 0, 3.0)): g.face('plank', a - 1.35, a + 1.35, .02, .1, 2.75); g.face('plank', a - 1.35, a + 1.35, -.03, .1, 2.75, back=True); g.box('paint', a - 1.4, a + 1.4, -.08, .08, 2.7, 2.86, '#8c2d26'); [g.box('paint', q, q + .06, -.05, .03, 2.86, 3.3, '#8c2d26', 'frlk') for q in np.arange(a - 1.3, a + 1.3, .2)]
[H_.ico(g.p(a, 7.4 if 0 else 5.2, .0), 1.0, '#4f7a3a', 5, .8) for a in (-6.6, 6.6)]; [(g.box('gran', a - .22, a + .22, 2.9, 6.2, -1.95, .35 - .55, '#cbc6ba') if 0 else g.bar('steel', (a, 3.0, .9), (a, 6.1, -1.1), .035)) for a in (-5.0, -1.7, 1.7, 5.0)]
sh = np.array(SHR.exterior.coords)[:-1]; gw = [g.xz(a, 0) for a in (-6.1, 6.1)]; fr_edge = None
sc = [np.array(D(*q)) for q in ((1270, 703), (1329, 681), (1357, 748), (1297, 769))]; sci = [q + U_(sum(sc) / 4 - q) * 1.2 for q in sc]
pr = lambda q: (lambda t: sci[3] + (sci[2] - sci[3]) * t)(np.clip((q - sci[3]) @ (sci[2] - sci[3]) / ((sci[2] - sci[3]) @ (sci[2] - sci[3])), 0, 1)); wl = C(HSHR)
for a, b in ((sci[0], sci[1]), (sci[1], sci[2]), (sci[0], sci[3]), (sci[3], pr(gw[0]) if np.hypot(*(pr(gw[0]) - sci[3])) < np.hypot(*(pr(gw[1]) - sci[3])) else pr(gw[1])), (sci[2], pr(gw[1]) if np.hypot(*(pr(gw[1]) - sci[2])) < np.hypot(*(pr(gw[0]) - sci[2])) else pr(gw[0]))): dolwall(H_, [tuple(a), tuple(b)], 1.75, .42, wl, lv=True)
plate(g.xz(-7.4, 7.2), SHF, 's_i4'); [lamp(f.xz(a, 12), 3.2, H_) for a in (-6, 6)]
# ── 창열문 ──
g = Fr(CYG, CYF, HCG, H_); hanok(g, 5.0, 2.1, 3, 3.5, 1.9, 2.9, '팔작', .05, None, False, None, .22, 2, 's_chang')
for i, a in enumerate((-3.33, 0, 3.33)): g.face('plank', a - 1.48, a + 1.48, .02, .1, 2.9); g.face('plank', a - 1.48, a + 1.48, -.03, .1, 2.9, back=True); g.box('paint', a - 1.5, a + 1.5, -.08, .08, 2.86, 3.02, '#8c2d26'); [g.box('paint', q, q + .06, -.05, .03, 3.02, 3.5, '#8c2d26', 'frlk') for q in np.arange(a - 1.4, a + 1.4, .2)]
for s in (-1, 1): dolwall(H_, [tuple(g.xz(s * 7.0, -.2)), tuple(g.xz(s * 15.5, -.6))], 1.9, .42)
# ── 이봉창 의사 동상 ──
f = Fr(LEE, LEF, -9.9, H_)
for i, (r, y) in enumerate(((6.2, .17), (5.5, .34), (4.8, .51))): f.cyl('gran', 0, 0, y - .5, y, r, n=8, col=('#cfcabd', '#d8d3c6', '#dedacf')[i], ph=pi / 8)
f.cyl('gran', 0, 0, .51, .86, 1.95, 1.9, 8, '#cdc8bb', ph=pi / 8); f.cyl('granl', 0, 0, .86, 3.5, 1.62, 1.42, 8, '#ece8de', ph=pi / 8); f.cyl('gran', 0, 0, 3.5, 3.78, 1.55, 1.58, 8, '#d9d4c8', ph=pi / 8); f.cyl('bronze', 0, 0, 3.78, 3.92, 1.15, 1.12, 20, '#3f4a42'); statue(H_, 'lee', f, 0, 0, 3.9, 1.85, '#56645a'); q = f; q.quad('s_lee', (-.3, 1.5 + .02, 1.25), (.3, 1.5 + .02, 1.25), (.3, 1.36 + .02, 3.15), (-.3, 1.36 + .02, 3.15), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
for a in (-3.6, 3.6): w = f.at(a, 1.0, .51, 18 if a < 0 else -18); w.box('gran', -1.0, 1.0, -.5, .45, 0, .35, '#d2cdc0'); w.quad('paint', (-.95, .42, .4), (.95, .42, .4), (.95, -.3, 1.15), (-.95, -.3, 1.15), col='#3b424c'); w.quad('paint', (.95, -.32, 1.15), (-.95, -.32, 1.15), (-.95, -.45, .35), (.95, -.45, .35), col='#c9c4b7'); [w.quad('paint', (-.8, .42 - .72 * t + .012, .4 + .75 * t + .012), (.7 - .2 * (j % 3), .42 - .72 * t + .012, .4 + .75 * t + .012), (.7 - .2 * (j % 3), .42 - .72 * (t + .035) + .012, .4 + .75 * (t + .035) + .012), (-.8, .42 - .72 * (t + .035) + .012, .4 + .75 * (t + .035) + .012), col='#a9a694') for j, t in enumerate(np.linspace(.12, .85, 7))]
plate(f.xz(5.6, 7.5), LEF, 's_i5')
# ── 원효대사 동상 ──
f = Fr(WON, WOF, -11.0, H_)
for w, d, y in ((5.6, 4.6, .17), (4.9, 3.9, .34), (4.2, 3.2, .51)): f.box('gran', -w, w, -d, d, y - .6, y, '#cfcabd')
def taper(f, m, w0, d0, w1, d1, y0, y1, col): [f.at(0, 0, 0, r).quad(m, (-(w0 if r % 180 == 0 else d0), (d0 if r % 180 == 0 else w0), y0), ((w0 if r % 180 == 0 else d0), (d0 if r % 180 == 0 else w0), y0), ((w1 if r % 180 == 0 else d1), (d1 if r % 180 == 0 else w1), y1), (-(w1 if r % 180 == 0 else d1), (d1 if r % 180 == 0 else w1), y1), uv=((0, (y1 - y0) / 4.8), (2 * w0 / 4.8, (y1 - y0) / 4.8), (2 * w0 / 4.8, 0), (0, 0)), col=col) for r in (0, 90, 180, 270)]
f.box('gran', -2.0, 2.0, -1.9, 1.9, .5, 1.0, '#c6c1b4'); taper(f, 'gran', 1.75, 1.65, 1.6, 1.5, 1.0, 1.75, '#cdc8bb'); taper(f, 'granw', 1.45, 1.35, 1.12, 1.05, 1.75, 7.5, '#e4e0d6'); f.box('gran', -1.25, 1.25, -1.16, 1.16, 7.5, 7.75, '#d3cec1'); f.box('gran', -1.05, 1.05, -.98, .98, 7.75, 8.1, '#dcd7cb'); f.box('bronze', -.85, .85, -.75, .8, 8.1, 8.24, '#443f33'); statue(H_, 'won', f, 0, 0, 8.22, 2.1, '#5d594a')
bf = lambda y: 1.35 - .3 * (y - 1.75) / 5.75 + .012
for i in range(5): y = 5.1 - i * .72; f.quad(f's_w{i}', (-.26, bf(y - .27) + .02, y - .27), (.26, bf(y - .27) + .02, y - .27), (.26, bf(y + .27) + .02, y + .27), (-.26, bf(y + .27) + .02, y + .27), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
for a, h, x in ((0, .62, 0), (-28, .56, -.02), (28, .56, .02), (-55, .48, 0), (55, .48, 0)):                  # 연꽃 돋을새김
    t = radians(a); y0 = 6.05; P = [(0, 0), (.17, .25), (.15, .6), (0, 1), (-.15, .6), (-.17, .25)]; Q = [(x + (u * cos(t) + v * h * sin(t)), y0 + v * h * cos(t) - u * sin(t)) for u, v in P]; m_ = (sum(q[0] for q in Q) / 6, sum(q[1] for q in Q) / 6); [H_.tri('gran', [f.p(m_[0], bf(m_[1]) + .1, m_[1]), f.p(*(lambda q: (q[0], bf(q[1]) + .01, q[1]))(Q[i])), f.p(*(lambda q: (q[0], bf(q[1]) + .01, q[1]))(Q[(i + 1) % 6]))], col='#f0ece2') for i in range(6)]
plate(f.xz(4.4, 6.6), WOF, 's_i6'); [(f.cyl('grand', s * 4.6, 3.9, .1, .75, .55, .7, 12, '#a8a296'), [H_.ico(f.p(s * 4.6 + .3 * cos(t), 3.9 + .3 * sin(t), .95), .28, c, 2) for t, c in ((0, '#c8588a'), (2, '#e0c24a'), (4, '#b0507c'))]) for s in (-1, 1)]
# ── 북한반공투사위령탑 ──
f = Fr(BAN, BAF, HBAN, H_); f.box('gran', -5.2, 5.2, -4.0, 4.0, -.8, .8, '#cfcabd'); f.box('gran', -5.35, 5.35, -4.15, 4.15, .68, .86, '#dcd8cc')
for i in range(3): f.box('gran', -1.6, 1.6, 4.15, 4.15 + .36 * (3 - i), -.3, .215 * (i + 1), '#d6d1c4', 'frlt')
f.box('granw', -2.15, 2.15, -1.95, 1.95, .86, 1.95, '#e6e2d8'); taper(f, 'granw', 1.7, 1.55, .95, .85, 1.95, 12.6, '#f0ede4'); taper(f, 'gran', .95, .85, .7, .62, 12.6, 13.1, '#dedace'); f.top('gran', -.7, .7, -.62, .62, 13.1, '#d3cfc3'); bf = lambda y: 1.55 - .7 * (y - 1.95) / 10.65
y1, hs = 10.9, 7.4; w = hs * AS['s_ban'] / 2; f.quad('s_ban', (-w, bf(y1 - hs) + .03, y1 - hs), (w, bf(y1 - hs) + .03, y1 - hs), (w, bf(y1) + .03, y1), (-w, bf(y1) + .03, y1), uv=((0, 1), (1, 1), (1, 0), (0, 0))); f.face('paint', -1.5, 1.5, 1.97, 1.15, 1.7, col='#c6c1b4')
for s in (-1, 1): f.box('granw', s * 6.9 - 1.1, s * 6.9 + 1.1, -.5, .3, -.5, 1.9, '#dcd8cc'); f.face('paint', s * 6.9 - .85, s * 6.9 + .85, .32, .35, 1.65, col='#2f3338')
