# 모노레일: 궤도·승강장·옆 계단 난간(정적 GLB) + 차량 GLB + monorail_data.js. build.py가 읽어 실행한다
G.clear(); PT = SITE
RG_ = [(n, g, f, m) for n, g, f, m in REG if n in ('stair', 'mono', 'station') and MZ.buffer(4).contains(g)]; ground()
STEEL, OLIVE, PANEL, GREY = '#3c4448', '#7b7a3c', '#a9b3ba', '#5f7284'
P3 = lambda s, d, h: V3(sd(s, d), Y(h))                  # 레일 자리 s, 계단 쪽으로 d(raw), 높이 h(raw)
rh = lambda s: float(fRF(s)) - RAILD
def sweep(m, s0, s1, st, sec, col=None, hf=rh, shut=True):   # 단면 sec=[(d, 높이차)…]을 궤도를 따라 민다(양면)
    n = max(1, round((s1 - s0) / st)); S_ = np.linspace(s0, s1, n + 1)
    for a, b_ in zip(S_, S_[1:]):
        for (d0, h0), (d1, h1) in zip(sec, sec[1:] + (sec[:1] if shut else [])): q = [P3(a, d0, hf(a) + h0), P3(b_, d0, hf(b_) + h0), P3(b_, d1, hf(b_) + h1), P3(a, d1, hf(a) + h1)]; quad(m, *q, None, col); quad(m, *q[::-1], None, col)
L_ = ML.length
sweep('paint', .3, L_ - .3, 1.5, [(-.16, 0), (.16, 0), (.16, -.34), (-.16, -.34)], '#8d979c'); sweep('paint', .3, L_ - .3, 1.5, [(-.1, -.34), (.1, -.34), (.1, -.95), (-.1, -.95)], '#23282a'); sweep('paint', 12, L_ - 1, 1.5, [(-1.1, -.9), (-.45, -.9), (-.45, -1.0), (-1.1, -1.0)], OLIVE)
for s in np.arange(3, L_ - 1, 3.1): bar('paint', P3(s, -1.2, rh(s) - .98), P3(s, 1.5, rh(s) - .98), .16, STEEL); bar('paint', P3(s, .85, rh(s) - .7), P3(s, .85, rh(s) - .72 + .02), .1, STEEL)
sweep('paint', 12, L_ - 2, 3, [(.62, -.55), (.7, -.55), (.7, -.63), (.62, -.63)], '#1b1e20')
for i, s in enumerate(np.arange(8, L_ - 4, 9.4)): c = P3(s, 0, 0); cyl('paint', c[0], c[2], Y(rh(s) - 2.6), Y(rh(s) - .9), .26, n=7, col='#2b3134', cap=False)
# 왼쪽 점검 통로: 철망 바닥, 다리, 옆 가림판
W0, W1 = MS[1] + 5, MS[2] - 4; dk = lambda s: rh(s) + .5
sweep('paint', W0, W1, 3, [(-3.3, 0), (-2.0, 0), (-2.0, -.14), (-3.3, -.14)], '#4b565a', dk); s_ = np.arange(W0, W1, 6)
for s in s_: [bar('paint', P3(s, d, dk(s)), P3(s, d, dk(s) - 3.2), .1, STEEL) for d in (-3.2, -2.1)]
for a, b_ in zip(np.arange(W0, W1, 3), np.arange(W0 + 3, W1 + 3, 3)):
    b_ = min(b_, W1); q = [P3(a, -3.35, dk(a)), P3(b_, -3.35, dk(b_)), P3(b_, -3.35, dk(b_) + 1.9), P3(a, -3.35, dk(a) + 1.9)]; m_ = (a - W0) < (W1 - W0) * .62
    if m_: quad('paint', *q, None, PANEL); quad('paint', *q[::-1], None, PANEL)
    else: [bar('paint', P3(a, -3.35, dk(a) + h), P3(b_, -3.35, dk(b_) + h), .05, STEEL) for h in (.6, 1.2, 1.8)]
    bar('paint', P3(a, -3.35, dk(a)), P3(a, -3.35, dk(a) + 1.95), .07, STEEL)
# 계단 난간: 레일 쪽 = 나무 살 가림벽, 바깥쪽 = 나무 기둥 난간
sth = lambda s: shs(min(max(s, 15.4), MS[2] - 6.2)) + (MF[1] - .05 - shs(s)) * (MS[1] - 6.6 < s < MS[1] + 6.6)
WALLS = []
def wall(P, H): [WALLS.append([round(float(v), 2) for v in (*a, *b_, h, g)]) for a, b_, h, g in zip(P, P[1:], H, H[1:])]
for r0, r1 in ((15.0, MS[1] - 5), (MS[1] + 5, MS[2] - 5)):
    n_ = max(1, round((r1 - r0) / 2.4)); e_ = np.linspace(r0, r1, n_ + 1)
    for a, b_ in zip(e_, e_[1:]):
        ha, hb = sth(a), sth(b_)
        q = [P3(a, 2.85, ha - .3), P3(b_, 2.85, hb - .3), P3(b_, 2.85, hb + 1.7), P3(a, 2.85, ha + 1.7)]; [quad('wood', *(q if e else q[::-1]), ((0, 1), (1.5, 1), (1.5, 0), (0, 0))) for e in (0, 1)]; bar('paint', P3(a, 2.85, ha + 1.75), P3(b_, 2.85, hb + 1.75), .12, STEEL); bar('paint', P3(a, 2.85, ha - .3), P3(a, 2.85, ha + 1.75), .1, STEEL)
        bar('paint', P3(a, 6.5, ha - .4), P3(a, 6.5, ha + 1.75), .14, '#5a3a28'); [bar('paint', P3(a, 6.5, ha + h), P3(b_, 6.5, hb + h), .09, '#6b4630') for h in (.4, .85, 1.3, 1.65)]
    for d in (2.85, 6.5): S9 = np.arange(r0, r1 + 1.4, 1.4).clip(max=r1); wall([sd(t, d) for t in S9], [sth(t) for t in S9])
def close(P, h):                                         # 짧은 이음 난간
    wall(P, [h] * len(P))
    for a, b_ in zip(P, P[1:]): [bar('paint', V3(a, Y(h + v)), V3(b_, Y(h + v)), .09, '#6b4630') for v in (.4, .85, 1.3, 1.65)]; [bar('paint', V3(c, Y(h - .4)), V3(c, Y(h + 1.75)), .14, '#5a3a28') for c in (a, b_)]
for s, d1, h in ((MS[1] - 5, 7.4, MF[1] - .05), (MS[1] + 5, 7.4, MF[1] - .05), (MS[2] - 5, 7.8, PK)): close([sd(s, 6.5), sd(s, d1)], h); close([sd(s, 2.0), sd(s, 2.85)], h)
close([sd(11.2, 2.0), sd(15.0, 2.0), sd(15.0, 2.85)], YL); close([sd(15.0, 6.5), sd(15.0, 9.4)], YL)
for k_, (s0, s1, d1, h) in enumerate(((1.2, 11.2, 7.8, YL), (MS[1] - 5, MS[1] + 5, 7.4, MF[1] - .05), (MS[2] - 5, MS[2] + 4.6, 7.8, PK))):      # 승강장: 레일 쪽은 문 자리만 비우고, 뒷벽은 막는다
    m_ = (s0 + s1) / 2; wall([sd(s0, 2.0), sd(m_ - 1.55, 2.0)], [h, h]); wall([sd(m_ + 1.55, 2.0), sd(s1, 2.0)], [h, h]); wall([sd(s0, d1), sd(s1, d1)], [h, h])
E0_ = MF[1] - .05; _m = MS[1]                            # 신당현대 아파트 쪽(동쪽) 승강장 둘레: 문 자리와 다리만 비운다
for P in ([sd(_m - 1.55, -2.0), sd(_m - 6.4, -2.0), sd(_m - 6.4, -9.4), sd(_m - 3.3, -9.4)], [sd(_m + 1.55, -2.0), sd(_m + 3.9, -2.0), sd(_m + 3.9, -9.4), sd(_m + 3.3, -9.4)]): fenc(P, 'srail', 1.05, [E0_] * len(P)); wall(P, [E0_] * len(P))
for s in np.arange(24, MS[2] - 8, 26): p = sd(s, 7.6); IN_.contains(Point(p)) and (cyl('paint', X(p[0]), Z(p[1]), Y(sth(s)) - 1, Y(sth(s)) + 4.6, .09, n=6, col='#4a2f24', cap=False), box3('paint', FR(p, 0), -.25, .5, -.2, .2, Y(sth(s)) + 4.5, Y(sth(s)) + 4.8, '#2a2d30', 'nsewtb'))
# 승강장: 회청색 금속판 상자 + 유리. 레일 쪽과 들어오는 쪽은 트여 있다
def station(k, s0, s1, d0, d1, fl, solid=(), sign_=('mono',), hgt=3.1):
    y = Y(fl); A, B, C, E = sd(s0, d0), sd(s1, d0), sd(s1, d1), sd(s0, d1); R = Polygon([A, B, C, E]); poly('paint', R.buffer(.35, join_style=2), y + hgt + .55, True, '#76879a'); poly('paint', R.buffer(.35, join_style=2), y + hgt, False, '#d9dee1'); poly('paver', R, y + .02)
    for w in ringw(R.buffer(.35, join_style=2)): w.face('paint', 0, w.L, 0, y + hgt, y + hgt + .55, None, GREY)
    for p in (A, B, C, E): f = FR(p, 0); box3('paint', f, -.2, .2, -.2, .2, y - .5, y + hgt, GREY, 'nsew')
    sides = {'rail': (A, B), 'up': (B, C), 'back': (C, E), 'low': (E, A)}; O = {}
    for n_, (p, q) in sides.items():
        w = Wall(p, q); w = w if not R.contains(Point((np.array(p) + q) / 2 + w.n * .3)) else Wall(q, p); O[n_] = w
        if n_ == 'rail': [w.box('paint', *t, -.06, .06, y, y + 1.7, '#dfe2d6', 'frltk') for t in ((0, w.L * .5 - 1.55), (w.L * .5 + 1.55, w.L))]; [w.box('paint', t - .05, t + .05, -.06, .06, y, y + hgt, '#aab2b6', 'frlk') for t in (w.L * .5 - 1.55, w.L * .5 + 1.55)]; continue
        if n_ in solid: w.face('paint', 0, w.L, .02, y - 1.5, y + hgt, None, GREY); w.back('paint', 0, w.L, -.05, y, y + hgt, '#c9d0d4'); continue
        door = (w.L / 2 - .01 if n_ in thru_[k] else 1.3) if n_ in entry_[k] else 0      # 계단이 지나는 쪽은 벽 없이 튼다
        for t0, t1 in () if n_ in thru_[k] else (((0, w.L / 2 - door), (w.L / 2 + door, w.L)) if door else ((0, w.L),)): uv = ((0, 1), (1, 1), (1, 0), (0, 0)); q_ = [w.P(t0, 0, y + .1), w.P(t1, 0, y + .1), w.P(t1, 0, y + hgt), w.P(t0, 0, y + hgt)]; quad('signgls', *q_, uv); quad('signgls', *q_[::-1], uv); w.box('paint', t0, t1, -.05, .05, y - .3, y + .12, '#8f999e', 'frltk')
        door and w.box('paint', w.L / 2 - 1.6, w.L / 2 + 1.6, 0, 1.2, y + hgt - .25, y + hgt + .35, GREY, 'frltb')
    f = FR(tuple((np.array(C) + E) / 2 * .86 + (np.array(A) + B) / 2 * .14), atan2(C[1] - E[1], C[0] - E[0])); box3('wood', f, -1.4, 1.4, -.25, .25, y + .42, y + .5, None, 'nsewtb'); [box3('paint', f, t - .05, t + .05, -.2, .2, y, y + .42, STEEL, 'nsew') for t in (-1.1, 1.1)]
    lab(O['rail'], k, O['rail'].L * .5 - 1.4, O['rail'].L * .5 + 1.4, .1, y + hgt - .1 - .5, y + hgt - .1); return O
thru_ = dict(st1=('up',), st2=('low', 'up'), st3=('low',)); entry_ = dict.fromkeys(('st1', 'st2', 'st3'), ('low', 'up'))
O1 = station('st1', 1.2, 11.2, 2.0, 7.8, YL, solid=('back',)); w = O1['back']; lab(w, 'mono', w.L * .15, w.L * .85, .06, Y(YL) + .9, Y(YL) + 2.9); w = O1['low']; lab(w, 'st1', w.L / 2 - 1.5, w.L / 2 + 1.5, 1.24, Y(YL) + 2.9, Y(YL) + 3.42)
O2 = station('st2', MS[1] - 5, MS[1] + 5, 2.0, 7.4, MF[1] - .05, solid=()); O3 = station('st3', MS[2] - 5, MS[2] + 4.6, 2.0, 7.8, PK, solid=()); w = O3['up']; lab(w, 'st3', w.L / 2 - 1.5, w.L / 2 + 1.5, 1.24, Y(PK) + 2.85, Y(PK) + 3.4)
# 중간역 옆 짙은 회색 승강기 건물, 아파트 쪽 다리
T_ = Polygon([sd(MS[1] - 5, 8.6), sd(MS[1] + 5.5, 8.6), sd(MS[1] + 5.5, 14.6), sd(MS[1] - 5, 14.6)]); yb = Y(MF[1])
for w in ringw(T_):
    w.face('paint', 0, w.L, 0, yb - 8, yb + 8.6, None, '#4a5058'); [w.box('paint', 0, w.L, 0, .03, yb + h, yb + h + .05, '#3a3f46', 'f') for h in np.arange(-6, 8.6, 1.3)]; w.L > 5 and (w.box('paint', w.L * .24, w.L * .34, 0, .05, yb - 1, yb + 7.4, '#7fb0c4', 'frlt'), w.box('paint', w.L * .6, w.L, 0, .06, yb - 8, yb + 3.6, '#a7aaa8', 'frlt'))
poly('paint', T_, yb + 8.6, True, '#5a6068')
f0 = sd(MS[1], -9.3); e = R_ = min((l for l, h in RDL), key=lambda l: l.distance(Point(f0))); q = e.interpolate(e.project(Point(f0))); hw = next(h for l, h in RDL if l is e); u = np.array((q.x - f0[0], q.y - f0[1])); D9 = np.hypot(*u); u = u / D9; a, b_ = np.array(sd(MS[1], -2.2)), np.array(f0) + u * max(1.5, D9 - hw + 1.0); h1 = float(outer(*b_)[0]) + .45; v = np.array((-u[1], u[0]))
print('중간역 다리', [round(float(t), 1) for t in (*a, *b_, h1)], '길까지', round(float(D9), 1))
BRG = LineString([tuple(a), f0, tuple(b_)]); bh = lambda x, z: (MF[1] - .02) + (h1 - MF[1]) * np.clip((shapely.line_locate_point(BRG, shapely.points(x, z)) - 2.9) / (BRG.length - 2.9), 0, 1)
strip('conc', BRG, 6.4, 0, 2, 0, bh, None); [fenc([tuple(p) for p in along(BRG.parallel_offset(3.2, s), 3)], 'srail', 1.05, None if 0 else [float(bh(*p)) for p in along(BRG.parallel_offset(3.2, s), 3)]) for s in ('left', 'right')]
for s in ('left', 'right'): P = [tuple(p) for p in along(BRG.parallel_offset(3.2, s), 3)]; wall(P, [float(bh(*p)) for p in P])
[(lambda P, H: [quad('conc', V3(p, Y(h) - 1.2), V3(q_, Y(g_) - 1.2), V3(q_, Y(g_)), V3(p, Y(h))) or quad('conc', V3(q_, Y(g_) - 1.2), V3(p, Y(h) - 1.2), V3(p, Y(h)), V3(q_, Y(g_))) for p, q_, h, g_ in zip(P, P[1:], H, H[1:])])(P := along(BRG.parallel_offset(3.2, s), 3), [float(bh(*p)) for p in P]) for s in ('left', 'right')]
# 시점 승강장 앞: 안내판, 앞 턱, 궤도 끝 막음, 조경
boardc('minfo', sd(-.5, 9.4), atan2(*(np.array(sd(0, 0)) - sd(0, 5))[::-1]), 1.7, 2.2, .5); boardc('minfo', sd(L_ - 1.0, 9.2), atan2(*(np.array(sd(L_, 0)) - sd(L_, 5))[::-1]), 1.7, 2.2, .5)
for s, e in ((.1, -1), (L_ - .1, 1)): bar('paint', P3(s, -.6, rh(s) + .4), P3(s, .6, rh(s) + .4), .3, '#c23a30'); [bar('paint', P3(s, d, rh(s) - 1), P3(s, d, rh(s) + .4), .16, STEEL) for d in (-.5, .5)]
for s in np.arange(10, L_ - 12, 1.9):
    for d in (R0.uniform(-6, -4.2), R0.uniform(7.4, 9)): p = sd(s, d); IN_.contains(Point(p)) and not BRG.buffer(4).contains(Point(p)) and not T_.buffer(.6).contains(Point(p)) and not any(r[0] == 'station' and r[1].buffer(.8).contains(Point(p)) for r in REG) and shrub(p, R0.uniform(.4, .7), ['#b39a5e', '#a88f55', '#8a9a55', '#c2aa6e'])
save_at(os.path.join(OUTD, 'mono.glb'), 'DaehyunMonorail', ORG['mono'])
# ══════════ 차량: 바닥 = y 0, 앞뒤 = z축(+z가 올라가는 쪽), 문 = 계단 쪽 ══════════
G.clear(); from PIL import Image; import io
_u = io.BytesIO(); Image.new('RGBA', (16, 16), (38, 52, 62, 96)).save(_u, 'WEBP', lossless=True, exact=True); TX['signcar'] = (_u.getvalue(), [1, 1]); UV = ((0, 1), (1, 1), (1, 0), (0, 0)); WH, DKG_, RD_ = '#eef0f1', '#23272b', '#c8322c'
def q2(m, *p, col=None): quad(m, *p, UV if m == 'signcar' else None, col); quad(m, *p[::-1], UV if m == 'signcar' else None, col)
hw = 1.12; DOOR = box(-.78, 0, .78, 2.02); prof = [(-1.25, -.92), (-1.98, .22), (-2.08, .95), (-1.62, 2.12), (-1.2, 2.42), (1.2, 2.42), (1.62, 2.12), (2.08, .95), (1.98, .22), (1.25, -.92)]
for (z0, y0), (z1, y1) in zip(prof, prof[1:] + prof[:1]):
    glass = min(y0, y1) >= .2 and max(y0, y1) <= 2.2 and abs(z0 - z1) < .6; m = 'signcar' if glass else 'paint'; q2(m, (-hw, y0, z0), (hw, y0, z0), (hw, y1, z1), (-hw, y1, z1), col=None if glass else (WH if y0 != y1 or y0 > 0 else '#8b9298'))
for s in (-1, 1):
    x = hw * s
    def side(P, col, m='paint'):                         # 옆면: 문 자리(DOOR)를 뚫는다. 문짝은 게임이 만들어 여닫는다
        for g in geoms(Polygon(P).difference(DOOR), .001):
            V, T_ = earcut(g); [tri(m, *(t if e else t[::-1]), ((0, 0), (1, 0), (1, 1)), col) for i in T_ for e in (0, 1) for t in ([(x, V[k][1], V[k][0]) for k in i],)]
    side([(-1.25, -.92), (1.25, -.92), (1.98, .22), (-1.98, .22)], WH); side([(-1.62, 2.12), (1.62, 2.12), (1.2, 2.42), (-1.2, 2.42)], WH); side([(-1.98, .22), (1.98, .22), (2.02, .5), (-2.02, .5)], DKG_); side([(-1.4, .3), (1.4, .3), (1.55, .46), (-1.55, .46)], RD_) if 0 else None
    side([(-2.02, .5), (2.02, .5), (2.08, .95), (1.62, 2.12), (-1.62, 2.12), (-2.08, .95)], None, 'signcar')
    [q2('paint', (x * 1.005, .22, z - .05), (x * 1.005, .22, z + .05), (x * 1.005, 2.12, z + .05), (x * 1.005, 2.12, z - .05), col=DKG_) for z in (-.83, .83)]; [q2('paint', (x * 1.008, .3, a), (x * 1.008, .3, b_), (x * 1.008, .46, b_), (x * 1.008, .46, a), col=RD_) for a, b_ in ((-1.5, -.88), (.88, 1.5))]; q2('paint', (x * 1.02, -.12, -.95), (x * 1.02, -.12, .95), (x * 1.02, -.02, .95), (x * 1.02, -.02, -.95), col='#b9bfc2'); q2('paint', (x * 1.03, 2.04, -1.4), (x * 1.03, 2.04, 1.4), (x * 1.03, 2.3, 1.3), (x * 1.03, 2.3, -1.3), col='#dfe3e5')
for z, e in ((-1.98, -1), (1.98, 1)):
    zz = lambda y: e * (1.98 + (.1 if y > .22 else -.0)) if 0 else e * np.interp(y, [-.92, .22], [1.25, 1.98]) + e * .06
    q2('paint', (-hw, .22, z + e * .02), (hw, .22, z + e * .02), (hw, .42, z + e * .04), (-hw, .42, z + e * .04), col=RD_); [q2('paint', (a, y, zz(y)), (a + .16, y, zz(y)), (a + .16, y + .14, zz(y + .14)), (a, y + .14, zz(y + .14)), col='#ff5a48' if e < 0 else '#fff3cf') for a in (-hw + .12, hw - .28) for y in (-.12, -.38)]
q2('paint', (-hw, 0, -1.8), (hw, 0, -1.8), (hw, 0, 1.8), (-hw, 0, 1.8), col='#6d7478')
f = lambda a, b_, y: (a, y, b_)
for z in (-1.35, 1.35): box3('paint', f, -.8, .8, z - .2, z + .2, .02, .48, '#39424c', 'nsewt'); box3('paint', f, -.8, .8, *sorted((z + .2 * np.sign(z), z + .28 * np.sign(z))), .48, .95, '#39424c', 'nsewt')
for x in (-.55, .55): bar('paint', (x, 2.05, -1.2), (x, 2.05, 1.2), .04, '#c9ced1'); [bar('paint', (x, 0, z), (x, 2.4, z), .045, '#c9ced1') for z in (-.98, .98)]
box3('paint', f, -.55, .55, -.95, -.15, 2.42, 2.5, '#e3e7e9', 'nsewt'); box3('paint', f, -.55, .55, .15, .95, 2.42, 2.5, '#e3e7e9', 'nsewt'); box3('paint', f, -.34, .34, -.7, .7, -1.12, -.9, '#23282a', 'nsewtb')
save(os.path.join(OUTD, 'car.glb'), 'MonorailCar')
# ── 게임이 읽는 노선 자료 ──
s_ = np.linspace(0, L_, 85); r2 = lambda v: round(float(v), 2)
st = [dict(name=n, s=r2(MS[i]), x=r2(sd(MS[i], 4.6)[0]), z=r2(sd(MS[i], 4.6)[1]), y=r2(MF[i]), inX=r2(sd(MS[i], 1.2)[0]), inZ=r2(sd(MS[i], 1.2)[1])) for i, n in enumerate(('시점 승강장', '신당현대아파트', '대현산배수지공원'))]
open(ROOT + 'monorail_data.js', 'w', encoding='utf8').write('// 대현산배수지공원 모노레일 노선(tools/make_daehyun/mono.py가 만든 파일 — 손으로 고치지 않는다)\n// path: 레일 가운데 줄을 따라 같은 간격의 [x, 차 바닥 높이, z](raw), len: 길이(raw), stations: s = 노선 위 자리, x·z·y = 승강장에서 서는 곳, walls: 난간 [x1, z1, x2, z2, 바닥1, 바닥2]\nexport const MONORAIL = ' + json.dumps(dict(len=r2(L_), path=[[r2(ML.interpolate(s).x), r2(fRF(s)), r2(ML.interpolate(s).y)] for s in s_], stations=st, minutes=[1, 2], walls=WALLS), ensure_ascii=False, separators=(',', ':')) + ';\n'); print(st)
