# 지하차도·무지개터널·굴 입구·파인 길 옹벽. python3 struct_.py
from bld import *
TEX['tunw'] = (TEX['tilew'][0], TEX['tilew'][1]); PROP['tunw'] = dict(rough=.5, emis=.32); TEX['tunc'] = TEX['pconc']; PROP['tunc'] = dict(rough=.9, emis=.38); PROP['tunl'] = dict(rough=.9, emis=1.)
def sect(l, a, b, st=5.): d = np.unique(np.r_[np.arange(a, b, st), b]); P = np.array([l.interpolate(v).coords[0][:2] for v in d]); t = np.array([np.subtract(l.interpolate(min(l.length, v + .4)).coords[0][:2], l.interpolate(max(0, v - .4)).coords[0][:2]) for v in d]); t /= np.linalg.norm(t, axis=1)[:, None]; return d, P, np.c_[-t[:, 1], t[:, 0]], t
def strip(M, m, A, ya, B, yb, flip=False, col=None, uvs=None):            # 두 줄 사이 면
    a, b = np.c_[X(A[:, 0]), Y(ya), Z(A[:, 1])], np.c_[X(B[:, 0]), Y(yb), Z(B[:, 1])]; q = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1); tw, th = TEX[m][1] if m in TEX else (1, 1); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a[:, [0, 2]], axis=0), axis=1))]; h = np.linalg.norm(b - a, axis=1); uv = np.stack([np.c_[d[:-1] / tw, h[:-1] / th], np.c_[d[1:] / tw, h[1:] / th], np.c_[d[1:] / tw, 0 * h[1:]], np.c_[d[:-1] / tw, 0 * h[:-1]]], 1); M.quads(m, q[:, ::-1] if flip else q, uv[:, ::-1] if flip else uv, col)
def tube(M, r, a, b, H_, skip=(0, 0)):
    d, P, n, t = sect(r.line, a, b); hw = r.w / 2 + r.sw + .9; f = np.asarray(r.f(d), float); L_, R_ = P - n * hw, P + n * hw
    strip(M, 'tunw', R_, f - .4, R_, f + 2.6, True); strip(M, 'tunc', R_, f + 2.6, R_, f + H_, True); strip(M, 'tunw', L_, f - .4, L_, f + 2.6); strip(M, 'tunc', L_, f + 2.6, L_, f + H_); strip(M, 'tunc', L_, f + H_, R_, f + H_, False, '#d8d8d4')
    for s in (-1, 1): strip(M, 'tunl', P + n * s * (hw - 1.1), f + H_ - .12, P + n * s * (hw - 1.7), f + H_ - .12, s > 0, '#fff3cf'); strip(M, 'paint', P + n * s * (hw - .03), f + 2.55, P + n * s * (hw - .03), f + 2.85, s > 0, '#d98a2c')
def portal(M, r, d0, sgn_, H_, top, name=None, wing=7., col=None, mat='stone'):      # 굴 입구 벽: sgn_ = 밖을 보는 방향(+1 길 끝쪽)
    p = np.array(r.line.interpolate(d0).coords[0][:2]); q = np.array(r.line.interpolate(d0 + (.5 if d0 < .5 else -.5)).coords[0][:2]); t = (q - p) / np.linalg.norm(q - p) * (1 if d0 < .5 else -1); t = t * sgn_; u = np.array((-t[1], t[0])); f = float(r.f(np.array([d0]))[0]); hw = r.w / 2 + r.sw + .9; a, b = p - u * (hw + wing), p + u * (hw + wing); e = Edge(mc_(b), mc_(a), float(Y(f))); e = e if e.n @ t > 0 else Edge(mc_(a), mc_(b), float(Y(f))); k = wing / S; W_ = e.L; h = H_ / S; T_ = (top - f) / S; lo = -1.2
    e.rect(M, mat, 0, k, lo, T_, 0, col); e.rect(M, mat, W_ - k, W_, lo, T_, 0, col); e.rect(M, mat, k, W_ - k, h, T_, 0, col); [e.box(M, 'conc', a_, b_, c, d_, -.7, .25, '#e8e6e0', 'ftblr') for a_, b_, c, d_ in ((k - .35, k, lo, h + .35), (W_ - k, W_ - k + .35, lo, h + .35), (k, W_ - k, h, h + .35), (-.1, W_ + .1, T_ - .1, T_ + .25))]
    M.quads(mat, [[e.p(0, T_, -1.5), e.p(0, T_, 0), e.p(0, lo, 0), e.p(0, lo, -1.5)][::s] for s in (1, -1)] + [[e.p(W_, T_, -1.5), e.p(W_, T_, 0), e.p(W_, lo, 0), e.p(W_, lo, -1.5)][::s] for s in (1, -1)], None, col); g_ = [(tuple(e.p(u_, 0, -.15)[[0, 2]])) for u_ in (0, W_)]; railing(M, g_, float(Y(f)) + T_ + .25, 1.05, '#8a9498', .2)
    if name: s = name[1]; w = min(W_ - 2 * k, name[2]); hh = min(1.2, T_ - h - .45); hh > .3 and s.add(name[0], name[0], '터널', signim(w, hh, None, [(name[0], 'black', '#3a3f44', (0, 0, 1, 1))]), w, hh, e, W_ / 2 - w / 2, h + .38, .08)
    return e, k, h
mc_ = lambda p: np.array((X(p[0]), Z(p[1])))
def trench(M, r, a, b, mat='pconc', par=1.0):             # 파인 길 양옆 옹벽
    d, P, n, t = sect(r.line, a, b, 4.); hw = r.w / 2 + .9; f = np.asarray(r.f(d), float)
    for s in (-1, 1):
        A = P + n * s * hw; o = P + n * s * (hw + 1.8); top = np.maximum(H(o[:, 0], o[:, 1]) + .35, f + .3); strip(M, mat, A, f - .6, A, top + par, s > 0); B = P + n * s * (hw + .7); strip(M, mat, B, top - 1.5, B, top + par, s < 0); strip(M, 'conc', A, top + par, B, top + par, s > 0, '#dedcd6')
def under(M, r, a, b, el=1.1, er=1.1, dy=-.3):             # 길 가장자리와 옹벽 사이 틈을 막는 좁은 바닥(el·er = 왼쪽·오른쪽 너비)
    d, P, n, t = sect(r.line, a, b, 4.); f = np.asarray(r.f(d), float) + dy
    for s, e in ((-1, el), (1, er)):
        if e: A, B = P + n * s * (r.w / 2 - .5), P + n * s * (r.w / 2 + e); [(strip(M, 'asphalt', A, f, B, f, k, '#b8b8b8'), strip(M, 'pconc', B, f - 3, B, f, k)) for k in (False, True)]
def abut(M, r):                                           # 다리 끝 교대: 이어지는 길 밑으로 하늘이 비치지 않게 막는 벽
    for i in (0, -1):
        J = Point(r.line.coords[i][:2])
        for q in GRADED:
            for j in (0, -1):
                if Point(q.line.coords[j][:2]).distance(J) > 3 or q.w < 20: continue
                a, b = (0, min(34, q.L)) if j == 0 else (max(0, q.L - 34), q.L); d, P, n, t = sect(q.line, a, b, 4.); f = np.asarray(q.f(d), float); h = q.w / 2 + q.sw - .2
                for s in (-1, 1): [strip(M, 'pconc', P + n * s * h, f - 9, P + n * s * h, f - .1, k) for k in (False, True)]
                e = 0 if j == 0 else -1; L_, R_ = P[e] - n[e] * h, P[e] + n[e] * h; A = np.array([L_, R_]); y = np.array([f[e], f[e]]); [strip(M, 'pconc', A, y - 9, A, y - .1, k) for k in (False, True)]
def holes():                                              # 게임 땅을 뚫을 자리(k 좌표)
    o = []
    for r, a, b, h in TUBES:
        for d, s in ((a, 1), (b, -1)):
            lo, hi = (max(0, d - 3), min(r.line.length, d + 8)) if s > 0 else (max(0, d - 8), min(r.line.length, d + 3)); l = substring(r.line, lo, hi); l = extl(l, 3) if (d < .5 or d > r.line.length - .5) else l; o.append(l.buffer(r.w / 2 + r.sw + .8, cap_style=2, join_style=2))
    o += [extl(substring(r.line, a, b), 2).buffer(r.w / 2 + .8, cap_style=2, join_style=1) for r, a, b in TRENCH]; return [max(geoms(q.simplify(.15), .1), key=lambda g: g.area) for q in o]
def run():
    s = Signs(); M = Mesh(61); tube(M, *T4_()); [abut(M, r) for r in DECKS if r.name == '서울숲다리']; e0 = [portal(M, T4, 0, -1, 7.6, NHILL + 1.2, ('무지개터널', s, 7), 9, '#e9e6dc'), portal(M, T4, T4.L, 1, 7.6, NHILL + 1.2, ('무지개터널 ', s, 7), 9, '#e9e6dc')]
    for (e, k, h), cs in zip(e0, (1, 1)):                  # 입구의 둥근 흰 파이프 아치
        for i in range(6):
            o = .8 + i * 1.5; c = (k + e.L - k) / 2; rw = (e.L - 2 * k) / 2 + 1.6; t = np.linspace(0, pi, 15); P = [tuple(e.p(c + cos(a) * rw, sin(a) ** .8 * (h + 1.3), o)) for a in t]; [M.bar('paint', p, q, .22, ('#f4f5f3', '#f4f5f3')[i % 2]) for p, q in zip(P, P[1:])]
        for a in np.linspace(.25, pi - .25, 9): c = e.L / 2; M.bar('paint', tuple(e.p(c + cos(a) * rw, sin(a) ** .8 * (h + 1.3), .5)), tuple(e.p(c + cos(a) * rw, sin(a) ** .8 * (h + 1.3), 8.6)), .14, '#f4f5f3')
    s.build(M, 80); save(M, '무지개터널', T4.line.interpolate(T4.L / 2).coords[0])
    M = Mesh(62); [tube(M, *q) for q in TUBES[1:4]]; a = lambda r, d, sg, h, top, w: portal(M, r, d, sg, h, top, None, w, None, 'pconc'); a(RNc, 0, -1, 7.2, -38.4, 1.1); a(RNc, RNc.L, 1, 7.2, -38.4, 1.1); a(RSb, 0, -1, 7.2, -38.4, 1.6); a(RSb, RSb.L, 1, 7.2, -38.4, 1.6); a(RNe, 0, -1, 7.2, -39, 5); a(RNe, TUBES[3][2], 1, 7.2, -38.8, 1.2); trench(M, *TRENCH[1]); under(M, *TRENCH[1]); save(M, '성수대교북단지하차도', (1497, 2000) if SITE.contains(Point(1497, 2000)) else (1480, 1990))
    M = Mesh(63); tube(M, *TUBES[4]); trench(M, *TRENCH[0]); under(M, *TRENCH[0]); under(M, UA, UA.d((1703, 1541)), UA.L, 5.5, .8); a = lambda r, d, sg, h, top, w: portal(M, r, d, sg, h, top, None, w, None, 'pconc'); a(UB, 0, -1, 6.9, -37.4, 2.5); a(UB, UB.L, 1, 6.9, -39.4, 4); save(M, '응봉교교차로지하차도', UB.line.interpolate(UB.L / 2).coords[0])
    M = Mesh(64); tube(M, *TUBES[5]); a = lambda r, d, sg, h, top, w: portal(M, r, d, sg, h, top, None, w, None, 'pconc'); a(RSd, TUBES[5][1], -1, 7.0, -44.2, 2); a(RSd, TUBES[5][2], 1, 7.0, -44.2, 2); [(trench(M, *q), under(M, *q)) for q in TRENCH[2:]]; save(M, '강변북로지하차도', (2150, 2640) if SITE.contains(Point(2150, 2640)) else (2120, 2600))
def T4_(): return TUBES[0]
if __name__ == '__main__': run(); print(len(holes()))
