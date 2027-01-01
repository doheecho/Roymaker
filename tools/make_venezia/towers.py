# 101~106동: 아래 1/3 베이지, 위 흰색, 청록 유리창. 남쪽 날개는 상가 밖으로 나와 분홍 기둥 위에 선다
YS = YU + 1.6; FLH = 2.9; NF = int((YT - YS) / FLH); YT_ = YS + NF * FLH
def skin(g, nb, tip=None, core=False, k='103'):          # g 둘레 벽. nb = 베이지 층수
    yb_ = YS + nb * FLH
    for w in walls(g):
        for p_, y0, y1, n in (('b', YS, yb_, nb), ('w', yb_, YT_, NF - nb)):
            if core: w.face('bgl', 0, w.L, y0, y1, 0, 0, None, max(1, round(w.L / 1.2)), YS); continue
            m = 'ap' + p_
            if w.L < 3.4 or (tip and tip(w)): w.face(m + 'p', 0, w.L, y0, y1, 0, 0, None, None, YS); (tip and tip(w) and w.L > 6) and [w.face('bgl', s, s + 1.1, y0 + .9 + i * FLH, y0 + 2.3 + i * FLH, .03) for i in range(n) for s in (1.1,)]
            else:
                c = max(1, round((w.L - 1.0) / 3.6)); b = min(w.L - .3, c * 3.6); a = (w.L - b) / 2; w.face(m + 'p', 0, a, y0, y1, 0, 0, None, None, YS); w.face(m + 'p', w.L - a, w.L, y0, y1, 0, 0, None, None, YS); w.face(m, a, w.L - a, y0, y1, 0, -a, None, c / 2, YS)
        w.box('paint', 0, w.L, 0, .18, yb_ - .15, yb_ + .15, '#cfc4b2', 'ftb')
def top(g, y=None, par=1.4):
    y = y or YT_; flat('roofc', g, y); q = g.buffer(.55 * S, join_style=2)
    for w in walls(g): w.face('apwp', 0, w.L, y, y + par); w.back('apwp', 0, w.L, y, y + par, -.3); w.box('paint', 0, w.L, -.32, .05, y + par, y + par + .1, '#e4e4e1', 'ft')
    for i, e in enumerate((0, -FLH, -2 * FLH)):           # 꼭대기 얇은 처마 세 겹
        for w in walls(q): w.face('paint', 0, w.L, y + e - .1, y + e + .18, 0, 0, '#f4f4f2')
        flat('paint', q.difference(g), y + e + .18, '#f4f4f2'); flat('paint', q.difference(g), y + e - .1, '#dcdcd9', down=True)
def under(g, y):                                         # 상가 밖으로 나온 밑면
    o = g.difference(POD.buffer(-.2))
    if o.area > 3: flat('sof', o, y, down=True, cell=16)
LOWK = lowoff(LW + .8)
for k, t in TW.items():
    PART[0] = k + '동'; nb = 9
    skin(t['R'], nb); skin(t['L'], nb); CO = t['C']
    skin(CO.difference(unary_union([t['R'], t['L'], t['S']]).buffer(.05)) if False else CO, 0, core=True)
    sd = lambda w, k=k: abs(w.L - 70 * K / S) < 1.0      # 남쪽 날개의 옆벽(동 번호가 붙는 벽)
    skin(t['S'], nb, sd)
    for w in walls(t['S']):
        if sd(w): sign('n' + k, w, w.L / 2 + .8, YT_ - 6.2, .06); sign('n' + k, w, w.L / 2 + .8, YS + nb * FLH - 4, .06)
    for g in (t['R'], t['L'], t['S']): top(g)
    yc = YT_ + 3.4                                       # 가운데 헬기장
    for w in walls(CO): w.face('apwp', 0, w.L, YT_, yc); w.box('paint', 0, w.L, -.3, .08, yc, yc + .5, '#eceeed', 'ftk')
    flat('paint', CO, yc, '#6f9c86'); P = lambda x, y: loc(k, x, y); sq = [P(-36, -36), P(36, -36), P(36, 50), P(-36, 50), P(-36, -36)]
    for a, b in zip(sq, sq[1:]): line(LineString([a, b]), .5, '#f2f4f2', lambda *q: yc, .04)
    line(LineString([P(22 * cos(a), 6 + 22 * sin(a)) for a in np.linspace(0, 2 * pi, 25)]), .5, '#f2f4f2', lambda *q: yc, .05)
    for a, b in (((-9, -6), (-9, 18)), ((9, -6), (9, 18)), ((-9, 6), (9, 6))): line(LineString([P(*a), P(*b)]), .6, '#f2f4f2', lambda *q: yc, .05)
    for sgn, y0 in ((-1, -52), (1, 66)):                 # 둥근 고리 구조물
        A = np.linspace(0, pi, 15); R0 = [P(52 * cos(a), y0 + sgn * 50 * sin(a)) for a in A]; R1_ = [P(30 * cos(a), y0 + sgn * 28 * sin(a)) for a in A]
        for Q in (R0, R1_): [beam('paint', V3(a, yc + 2.4), V3(b, yc + 2.4), .5, .55, '#f1f2f0') for a, b in zip(Q, Q[1:])]
        for a, b in list(zip(R0, R1_))[1:-1:2]: beam('paint', V3(a, yc + 2.35), V3(b, yc + 2.35), .25, .35, '#e6e8e6')
        for i in (0, 4, 10, 14): post('paint', R0[i], 0, .35, .35, YT_ if sgn > 0 else yc - .2, yc + 1.9, '#e4e6e4')
    for s in np.linspace(-28, 28, 7): beam('paint', V3(P(s, 76), YT_ + 3.0), V3(P(s, 126), YT_ + 3.0), .3, .45, '#f1f2f0')
    for v in (76, 92, 109, 126): beam('paint', V3(P(-30, v), YT_ + 3.0), V3(P(30, v), YT_ + 3.0), .3, .45, '#f1f2f0')
    for a in ((-28, 76), (28, 76), (-28, 126), (28, 126)): post('paint', P(*a), 0, .3, .3, YT_, YT_ + 2.6, '#e4e6e4')
    for g in t.values(): under(g, YS)
    o = unary_union([t['S'], t['C']]).difference(POD)     # 상가 밖으로 나온 부분: 돌 띠·기둥·보
    if o.area > 60:
        ang = -radians(TOWN[k][1]) * -1
        for w in walls(t['S']):
            m_ = w.raw(w.L / 2)
            if not POD.buffer(1).contains(Point(m_)): w.box('pg', -.3, w.L + .3, -.2, .5, YS - 1.6, YS + .3, None, 'frltb'); w.box('paint', -.35, w.L + .35, -.2, .7, YS + .3, YS + .65, '#d9c0b2')
        C_ = []
        for x_ in (-76, -30, 30, 76):
            for y_ in (78, 108, 135):
                p = P(x_, y_); q = Point(p)
                if POD.buffer(1.5).contains(q) or LOWK.buffer(1.0).contains(q) or R_U.edge(np.array([q]))[0] < 1.0: continue
                C_.append((x_, y_, p)); b0 = gh(*p) / S - .3; b0 = max(b0, DY(*p) - .3) if SLAB.contains(q) else b0
                if SLAB.contains(q): post('pgc', p, ang, 1.7, 1.7, HY(LH, p) - .2, DY(*p) - .7)
                post('pgc', p, ang, 1.7, 1.7, b0, YS - 1.5); [post('pg', p, ang, 2.1, 2.1, v, v + 1.0) for v in (DK / S + 6.3, DK / S + 13.4) if v < YS - 3]; post('pg', p, ang, 2.1, 2.1, b0, b0 + 1.0)
        for i, a in enumerate(C_):                       # 기둥 사이 보 두 단, 대각 보
            for b in C_[i + 1:]:
                if (a[0] == b[0]) != (a[1] == b[1]) and abs(a[0] - b[0]) < 70 and abs(a[1] - b[1]) < 60:
                    for v in (DK / S + 7.3, DK / S + 14.4): v < YS - 2.5 and beam('pgd', V3(a[2], v), V3(b[2], v), .95, 1.15)
        for s0 in (-76, 76):                             # 기둥에서 상가 벽으로 건너가는 보
            q = [c for c in C_ if c[0] == s0]
            if q:
                a = min(q, key=lambda c: c[1])[2]; d_ = np.array(P(s0, 0)) - P(s0, 100); d_ = d_ / np.hypot(*d_); h_ = podhit(a, d_)
                if h_ and h_ < 28: [beam('pgd', V3(a, v), V3(np.array(a) + d_ * (h_ + .5), v), .95, 1.15) for v in (DK / S + 7.3, DK / S + 14.4)]; e_ = np.array(P(s0 * .4, 100)) - P(s0, 100); beam('pgd', V3(a, DK / S + 10.5), V3(np.array(a) + d_ * (h_ + .5) * .8 + e_ * .5, DK / S + 10.5), .8, .9)
PART[0] = '106동'; t = T106; skin(t['W'], 9); _s = 0; _L = sum(w.L for w in walls(t['C'])); _n = round(_L / 7.2) * 7.2 / _L
for w in walls(t['C']):                                 # 둥근 쪽은 창 무늬를 이어 두른다
    for m, y0, y1 in (('apb', YS, YS + 9 * FLH), ('apw', YS + 9 * FLH, YT_)): v = (y1 - y0) / 5.8; a, b = _s * _n / 7.2, (_s + w.L) * _n / 7.2; quad(m, w.P(0, 0, y0), w.P(w.L, 0, y0), w.P(w.L, 0, y1), w.P(0, 0, y1), ((a, v), (b, v), (b, 0), (a, 0)))
    _s += w.L
top(t['W']); CO = t['C']; yc = YT_ + 2.6
for w in walls(CO): w.face('apwp', 0, w.L, YT_, yc); w.box('paint', 0, w.L, -.3, .08, yc, yc + .5, '#eceeed', 'ftk')
flat('paint', CO, yc, '#8fb89a'); c_ = D(1200, 645); line(LineString([(c_[0] + 6 * cos(a), c_[1] + 6 * sin(a)) for a in np.linspace(0, 2 * pi, 25)]), .5, '#f2f4f2', lambda *q: yc, .05)
for a, b in (((1191, 633), (1191, 657)), ((1209, 633), (1209, 657)), ((1191, 645), (1209, 645))): line(LineString([D(*a), D(*b)]), .6, '#f2f4f2', lambda *q: yc, .05)
w = max(walls(t['W']), key=lambda w: (-w.n[0]) * w.L); sign('n106', w, w.L / 2, YT_ - 6.2, .06)
for s in np.linspace(1045, 1140, 7): beam('paint', V3(D(s, 570), YT_ + 2.4), V3(D(s, 682), YT_ + 2.4), .3, .4, '#f1f2f0')
for p in ((1045, 575), (1045, 680), (1140, 575), (1140, 680)): post('paint', D(*p), 0, .35, .35, YT_, YT_ + 2.2, '#e4e6e4')
