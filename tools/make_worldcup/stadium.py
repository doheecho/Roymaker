# 서울월드컵경기장: 지붕(천막), 기둥 16개, 2층 관람석, 잔디, 바깥 벽, 2층 바닥과 나선 램프
# 자리는 스카이뷰(지붕 팔각형·기둥 16개·안쪽 구멍), 생김새는 사진, 높이는 공개된 값(가장 높은 곳 49.4m)과 사진 비율로 잡았다
from mk import *
G0 = (GS + LIFT) / S; YD = G0 + DKH; FP = (GS - 2.4 + LIFT) / S + .04            # 1층 바닥, 2층 바닥, 운동장
def P(u, v, y): return (u * _c - v * _s, y, u * _s + v * _c)
_c, _s = cos(AL), sin(AL)
_uv = lambda px, py: UVi(*D(px, py))
# ── 관람석 무늬 ──
def seat_img():
    im = Image.new('RGB', (128, 64), '#8a8c8e'); d = ImageDraw.Draw(im)
    for i in range(4): d.rounded_rectangle((i * 32 + 3, 5, i * 32 + 28, 50), 5, fill='#f2f2f2'); d.rectangle((i * 32 + 3, 44, i * 32 + 28, 54), fill='#dcdcdc'); d.line((i * 32 + 6, 26, i * 32 + 25, 26), fill='#cfcfcf')
    return im
tx('seat', seat_img(), (2.1, .62), 84); tx('memb', noise('#f3f4f3', 2, 128), (8, 8), two=True, glow=.22)
def glz(a, b, nx, ny, z=256, fr_='#c9ced1'):
    im = Image.new('RGB', (z, z), fr_); d = ImageDraw.Draw(im); w, h = z / nx, z / ny
    for i in range(nx):
        for j in range(ny): k = .9 + .2 * _rr.random(); c = tuple(int(int(a[q:q + 2], 16) * (1 - j / ny) * k + int(b[q:q + 2], 16) * j / ny * k) for q in (1, 3, 5)); d.rectangle((i * w + 3, j * h + 3, (i + 1) * w - 3, (j + 1) * h - 3), fill=tuple(min(255, v) for v in c))
    return im
_rr = random.Random(5)
tx('glass', glz('#5d7480', '#3d4f5a', 4, 3), (6, 4.5), rough=.35); tx('panel', pavers(['#c4c6c6', '#bfc1c1', '#c9cbcb'], '#9fa2a3', 3, 4, a=2), (6, 4)); tx('under', pavers(['#b9babb', '#b5b6b7'], '#9b9d9f', 2, 4, a=2), (8, 8)); tx('louver', pavers(['#8f9598', '#899093'], '#5f6669', 1, 16, a=3), (4, 4))
PROP['paint'] = dict(rough=.7)
# ── 잔디 ──
def fl(m, g, y, col='#ffffff'): flat(m, Polygon([UV(*p) for p in g]), y, col)
bowl = lambda d, n, N_=128, off=0: [sel(44 + d, 69 + d, n, (i + off) * 2 * pi / N_) for i in range(N_)]
w = 41.5; h = 66.5; flat('granl', Polygon([UV(*p) for p in bowl(.6, 5)]).difference(Polygon([UV(*p) for p in ((-w, -h), (w, -h), (w, h), (-w, h))])), FP - .05); fl('pitch', [(-w, -h), (w, -h), (w, h), (-w, h)], FP + .02)
T_ = M_['pitch'][2]                                          # 잔디 줄무늬를 운동장 방향에 맞춘다
for k_, (p, u) in enumerate(zip(M_['pitch'][0], T_)): a = (p[:, 0] * _c + p[:, 2] * _s, -p[:, 0] * _s + p[:, 2] * _c); M_['pitch'][2][k_] = np.stack([a[1] / 11.7, a[0] / 11.7], 1).astype(np.float32)
def ln(a, b, wd=.14, y=.05):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); n = np.array((-d[1], d[0])) * wd / 2; q = [a - n, b - n, b + n, a + n]; quad('line', *[P(*p, FP + y) for p in q[::-1]], '#f4f6f2')
PROP['line'] = dict(rough=.9)
def pitchlines(W_, H_, k=1, y=.05, ln=ln):
    w, h = W_ / 2, H_ / 2
    for a, b in (((-w, -h), (w, -h)), ((w, -h), (w, h)), ((w, h), (-w, h)), ((-w, h), (-w, -h)), ((-w, 0), (w, 0))): ln(a, b)
    c = [(9.15 * k * cos(i * pi / 16), 9.15 * k * sin(i * pi / 16)) for i in range(33)]; [ln(a, b) for a, b in zip(c, c[1:])]
    for s in (-1, 1):
        for a, b in ((20.16 * k, 16.5 * k), (9.16 * k, 5.5 * k)): ln((-a, s * h), (-a, s * (h - b))); ln((a, s * h), (a, s * (h - b))); ln((-a, s * (h - b)), (a, s * (h - b)))
        t = acos(5.5 / 9.15); c = [(9.15 * k * sin(t * (i / 6 - 1)), s * (h - 11 * k - 9.15 * k * cos(t * (i / 6 - 1)))) for i in range(13)]; [ln(a, b) for a, b in zip(c, c[1:])]
pitchlines(68, 105)
def goal(f, w=7.32, h=2.44, d=2.0):                            # f(u, v, y), v가 골문 안쪽(+)
    for a in (-w / 2, w / 2): bar(f(a, 0, 0), f(a, 0, h), .12, '#ffffff'); bar(f(a, 0, h), f(a, d, 0), .05, '#e6e8e8'); bar(f(a, 0, 0), f(a, d, 0), .05, '#e6e8e8')
    bar(f(-w / 2, 0, h), f(w / 2, 0, h), .12, '#ffffff'); bar(f(-w / 2, d, 0), f(w / 2, d, 0), .05, '#e6e8e8')
    for i in range(1, 12): a = -w / 2 + w * i / 12; bar(f(a, 0, h), f(a, d, 0), .018, '#dfe3e4', n=3)
    for i in range(1, 5): t = i / 5; bar(f(-w / 2, d * t, h * (1 - t)), f(w / 2, d * t, h * (1 - t)), .018, '#dfe3e4', n=3)
for s in (-1, 1): goal(lambda u, v, y, s=s: P(u, s * (52.5 + v), FP + y))
for s in (-1, 1):                                             # 광고판, 벤치
    for v0 in range(-54, 54, 9): a, b = (s * 39.2, v0 + .3), (s * 39.2, v0 + 8.7); q = (P(*a, FP), P(*b, FP), P(*b, FP + .95), P(*a, FP + .95)); both('paint', *(q if s < 0 else (q[1], q[0], q[3], q[2])), rq.choice(['#1d4f91', '#c9302c', '#f4f4f2', '#1f2a36', '#2e7d4f']))
for s in (-1, 1):
    f = lambda a, b, y, s=s: P(-42.4 + b, s * 14 + a, FP + y); box_('glass', f, -5, 5, -.9, .1, 0, .35); quad('glass', f(-5, -.9, .3), f(5, -.9, .3), f(5, -.6, 2.1), f(-5, -.6, 2.1)); both('glass', f(5, -.6, 2.1), f(-5, -.6, 2.1), f(-5, .9, 2.4), f(5, .9, 2.4))
# ── 관람석: 한 단씩 계단 모양. 통로(밝은 줄)는 32군데 ──
SEC = 32; TT = []
for i in range(SEC): a = i * 2 * pi / SEC; da = 2 * pi / SEC; TT += [a + da * .0, a + da * .085, a + da * .39, a + da * .695]
TT = np.array(TT); NT = len(TT)
def pol(a, b, n, t): r = (abs(cos(t) / a) ** n + abs(sin(t) / b) ** n) ** (-1 / n); return r * cos(t), r * sin(t)
_q = np.linspace(0, 2 * pi, 1441); _m = np.array([pol(70, 95, 3.8, t) for t in _q]); _l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(_m, axis=0).T))]); _w = 1.5 / _l[-1]      # 둘레 길이로 고르게 나눈다
TT = np.interp([v * _l[-1] for i in range(SEC) for v in (i / SEC, i / SEC + _w, i / SEC + _w + (1 / SEC - _w) / 3, i / SEC + _w + (1 / SEC - _w) * 2 / 3)], _l, _q)
def curve(off, n): return np.array([pol(44 + off, 69 + off, n, t) for t in TT])
def expn(off): return 5 - 2.3 * min(1, off / 58)
def scol(i, up):                                              # 회색 좌석, 남북 위층에 빨강·검정 줄
    v = sin(TT[i // 4 * 4] + pi / SEC)
    if up and abs(v) > .8: return '#b3262b' if (i // 4) % 2 else '#3a3c40'
    return '#a9adb0' if (i // 4) % 2 else '#a3a7aa'
def tier(o0, y0, rows, run, rise, up):
    for r in range(rows):
        a, b = curve(o0 + r * run, expn(o0 + r * run)), curve(o0 + (r + 1) * run, expn(o0 + (r + 1) * run)); ya, yb = y0 + r * rise, y0 + (r + 1) * rise
        for i in range(NT):
            j = (i + 1) % NT; A, B, C_, D__ = a[i], a[j], b[j], b[i]; aisle = i % 4 == 0; q = (P(*A, ya), P(*B, ya), P(*B, yb), P(*A, yb))
            if aisle:
                quad('paint', *q, '#c8c4b4'); m_ = [(A + D__) / 2, (B + C_) / 2]
            else: w = np.hypot(*(B - A)); n = max(1, round(w / .525)); quad('seat', *q, scol(i, up), ((0, 1), (n / 4, 1), (n / 4, 0), (0, 0)))
            quad('paint', P(*B, yb), P(*C_, yb), P(*D__, yb), P(*A, yb), '#d3cfbf' if aisle else '#8f9294')
L0, LN, LR_, LH = .6, 24, .85, (YD - FP - 1.1) / 24
LO_ = L0 + LN * LR_; U0, UN, UR_, UH = 24.4, 40, .84, .5; UY = YD + 3.9; UO = U0 + UN * UR_; UT = UY + UN * UH
def band(m, o, y0, y1, out, col='#ffffff', n=None, pick=None):   # 둘레를 도는 벽. out=True면 바깥에서 보인다
    a = curve(o, n or expn(o)); t = tsz(m); s_ = 0
    for i in range(NT):
        j = (i + 1) % NT; l = np.hypot(*(a[j] - a[i])); u = ((s_ / t[0], -y0 / t[1]), ((s_ + l) / t[0], -y0 / t[1]), ((s_ + l) / t[0], -y1 / t[1]), (s_ / t[0], -y1 / t[1])); s_ += l
        if pick and not pick(i): continue
        q = [P(*a[i], y0), P(*a[j], y0), P(*a[j], y1), P(*a[i], y1)]
        if out: q = [q[1], q[0], q[3], q[2]]
        quad(m, *q, col, u)
def lid(m, o0, o1, y, up=True, col='#ffffff', y1=None):          # 둘레를 도는 바닥·천장
    a, b = curve(o0, expn(o0)), curve(o1, expn(o1)); y1 = y if y1 is None else y1; t = tsz(m)
    for i in range(NT):
        j = (i + 1) % NT; q = [P(*a[i], y), P(*a[j], y), P(*b[j], y1), P(*b[i], y1)]; q = q if up else q[::-1]; quad(m, *q, col, [(p[0] / t[0], p[2] / t[1]) for p in q])
band('paint', L0, FP - .1, FP + 1.1, False, '#e9e9e6'); tier(L0, FP + 1.1, LN, LR_, LH, False); lid('conc', LO_, 41.2, YD)
band('paint', LO_ + .1, YD, YD + .95, False, '#dfe1e0'); band('paint', LO_ + .25, YD, YD + .95, True, '#dfe1e0')
band('paint', U0, YD + 2.9, UY + 1.0, False, '#eceeed'); band('paint', U0 + .2, UY, UY + 1.0, True, '#eceeed'); tier(U0 + .2, UY, UN, UR_, UH, True)
# 위층 밑면(매끈한 회색 경사)과 등벽
lid('under', U0, U0 + 9, YD + 2.9, False, y1=YD + 4.6); lid('under', U0 + 9, UO + 2.2, YD + 4.6, False, y1=UT - 1.4); band('panel', UO + 2.2, UT - 1.4, UT + 1.5, True); lid('paint', UO, UO + 2.2, UT, True, '#a7aaab'); band('paint', UO + 2.0, UT, UT + 1.5, False, '#c6c8c8')
# 2층 복도 바깥벽: 문 32개
WO = 41.2; uy = lambda o: YD + 4.6 + (o - U0 - 9) / (UO + 2.2 - U0 - 9) * (UT - 1.4 - YD - 4.6)
gate = lambda i: i % 4 == 2 and (i // 4) % 2 == 0
band('panel', WO, YD, YD + 3.6, True, pick=lambda i: not gate(i)); band('panel', WO - .5, YD, YD + 3.6, False, '#dfe0df', pick=lambda i: not gate(i)); band('louver', WO, YD + 3.6, uy(WO), True); band('paint', WO - .5, YD + 3.6, uy(WO - .5), False, '#9a9d9f'); lid('paint', WO - .5, WO, YD + 3.6, False, '#8f9294')
a_ = curve(WO, expn(WO)); b_ = curve(WO - .5, expn(WO - .5))
for i in range(NT):
    if gate(i):
        j = (i + 1) % NT; both('paint', P(*a_[i], YD), P(*b_[i], YD), P(*b_[i], YD + 3.6), P(*a_[i], YD + 3.6), '#c9302c'); both('paint', P(*b_[j], YD), P(*a_[j], YD), P(*a_[j], YD + 3.6), P(*b_[j], YD + 3.6), '#c9302c')
# 복도 안 매점·화장실 덩어리(문 사이)
for i in range(NT):
    if i % 8 == 6: c, d_ = curve(WO - 5.2, expn(WO - 5))[[i, (i + 1) % NT]], curve(WO - .6, expn(WO))[[i, (i + 1) % NT]]; q = [c[0], c[1], d_[1], d_[0]]; [quad('paint', P(*q[k], YD), P(*q[(k + 1) % 4], YD), P(*q[(k + 1) % 4], YD + 3), P(*q[k], YD + 3), ['#dedfdc', '#c5c8c9', '#dedfdc', '#c5c8c9'][k]) for k in range(4)]; quad('paint', *[P(*p, YD + 3) for p in q], '#b9bcbd')
# 경사 기둥 64개: 2층 바닥에서 관람석 등까지
ca, cb = [np.array([sel(44 + o, 69 + o, expn(o), (i + .5) * 2 * pi / 64) for i in range(64)]) for o in (WO + 3.2, UO + 1.6)]
for i in range(64):
    t = (UO + 1.6 - WO - 3.2); A, B = np.array(P(*ca[i], YD)), np.array(P(*cb[i], UT - 1.6)); K = np.array(P(*(ca[i] + (cb[i] - ca[i]) * .18), YD + 6.4)); bar(A, K, .95, '#b4b6b7', 'paint'); bar(K, B, .75, '#b4b6b7', 'paint')
# ── 지붕 ──
OCT = [_uv(1225 + x / 4, 565 + y / 4) for x, y in ((470, 130), (880, 235), (972, 400), (835, 925), (680, 1010), (265, 905), (170, 740), (308, 215))]; OCP = Polygon(OCT)
MAST = [_uv(1225 + x / 4, 565 + y / 4) for x, y in ((345, 265), (483, 182), (592, 212), (727, 247), (836, 278), (917, 417), (875, 580), (840, 713), (795, 877), (655, 957), (546, 930), (412, 893), (303, 865), (222, 725), (264, 562), (300, 428))]
MA = np.unwrap([atan2(v, u) for u, v in MAST]); IA, IB = 84., 93.; RC = np.array(_uv(1225 + 572 / 4, 565 + 572 / 4))
def rout(t): return OCP.exterior.intersection(LineString([(0, 0), (400 * cos(t), 400 * sin(t))])).distance(Point(0, 0))
IOT = Polygon([(float(a), float(b)) for a, b in [_uv(1225 + 572 / 4 + 63.2 * cos(i * pi / 48), 565 + 572 / 4 + 70 * sin(i * pi / 48)) for i in range(96)]])
def rin(t): return IOT.exterior.intersection(LineString([(0, 0), (400 * cos(t), 400 * sin(t))])).distance(Point(0, 0))
YR = G0 + 36.5; FOLD = 3; SUB = 4                                # 기둥 사이마다 주름 3개
AN = []; PH = []
for k in range(16):
    a, b = MA[k], MA[k + 1] if k < 15 else MA[0] + 2 * pi
    for j in range(FOLD * SUB): AN.append(a + (b - a) * j / (FOLD * SUB)); PH.append((j % SUB) / SUB)
AN = np.array(AN); PH = np.array(PH); NA = len(AN); rg = np.abs(PH * 2 - 1)   # 1 = 마루, 0 = 골
RO = np.array([rout(t) for t in AN]); RI = np.array([rin(t) for t in AN])
def roofpt(i, f, dy=0, ext=0):                                 # f = 0 안쪽 끝 … 1 바깥 끝
    r = RI[i] + (RO[i] - RI[i]) * f - ext; am = 1.5 + 1.1 * sin(pi * min(1, f * 1.05)); y = YR + 2.0 * (1 - f) ** 1.5 - 4.6 * max(0, f - .55) ** 1.4 * 2 + (rg[i] - .5) * am; return P(r * cos(AN[i]), r * sin(AN[i]), y + dy)
fs = [0, .25, .5, .75, .9, 1]; ROOF = np.array([[roofpt(i, f, ext=(4.2 + (1 - rg[i]) * 1.6) if f == 1 else 0) for f in fs] for i in range(NA)]); RCOL = np.array([[hx('#ffffff') if rg[i] > .4 else hx('#d5dadc')] * 6 for i in range(NA)]); sheet('memb', ROOF, RCOL, flip=True, smooth=False, closed=True)
# 둘레 트러스: 바깥은 둥글게 감싼 진회색 판
def ringprof(pts, m, col, flip=False):                          # pts: [(반지름 더하기, 높이)]
    R_ = np.array([[P((RO[i] + d) * cos(AN[i]), (RO[i] + d) * sin(AN[i]), YR + y) for d, y in pts] for i in range(NA)]); sheet(m, R_, col, flip=flip, closed=True)
ringprof([(-4.8, -2.6), (-1.2, -2.2), (.5, -3.0), (1.0, -4.2), (.5, -5.4), (-1.2, -6.1)], 'paint', '#8d979f', True); E_ = np.array([[ROOF[i][-1], P((RO[i] - 4.7) * cos(AN[i]), (RO[i] - 4.7) * sin(AN[i]), YR - 4.4)] for i in range(NA)]); sheet('paint', E_, '#8a9299', flip=True, closed=True); sheet('paint', E_, '#8a9299', closed=True)
ringprof([(-1.2, -6.1), (-5.2, -5.6), (-5.2, -2.7)], 'paint', '#565c63', True)
for i in range(0, NA, 2):                                       # 지붕 밑 트러스(기둥 자리와 주름 마루마다)
    main = i % (FOLD * SUB) == 0
    if not main and i % SUB: continue
    a, b, c = roofpt(i, .03, -.5), roofpt(i, .55, -.5), roofpt(i, .88, -1.2); lo = [roofpt(i, .1, -2.2), roofpt(i, .55, -4.2 if main else -3.0), roofpt(i, .88, -3.0)]; w = .42 if main else .22
    bar(a, b, w, '#e4e6e6'); bar(b, c, w, '#e4e6e6')
    if main: bar(a, lo[0], .2, '#e4e6e6'); bar(a, lo[1], w, '#e4e6e6'); bar(lo[1], c, w, '#e4e6e6'); [bar(roofpt(i, f, -.5), roofpt(i, g, -3.4 + abs(g - .55) * 3.4), .16, '#d6d9da') for f, g in ((.2, .3), (.4, .3), (.4, .5), (.7, .6), (.7, .8), (.88, .8))]
for dy, rr, w in ((-.25, .004, .5), (-2.4, .03, .36)):              # 안쪽 고리
    [bar(roofpt(i, rr, dy - (rg[i] - .5) * 1.5), roofpt((i + 2) % NA, rr, dy - (rg[(i + 2) % NA] - .5) * 1.5), w, '#dfe2e3') for i in range(0, NA, 2)]
[bar(roofpt(i, .004, -.3), roofpt((i + 2) % NA, .03, -2.3), .14, '#dfe2e3', n=3) for i in range(0, NA, 2)]
for i in range(0, NA, 8): x, y, z = roofpt(i, .035, -2.6); box_('paint', Fr(x, z, AN[i] + AL), -.5, .5, -2.6, 2.6, y - .9, y, '#3c4146', 'nsewb')      # 조명
# 기둥과 당김줄
for k, (u, v) in enumerate(MAST):
    i = k * FOLD * SUB; x, _, z = P(u, v, 0); yt = G0 + 49.4; r = hypot(u, v); f = (r - RI[i]) / (RO[i] - RI[i]); y1 = roofpt(i, f)[1]
    cyl(x, z, YD, y1 - 3, .95, .8, 12, '#dfe1e1'); cyl(x, z, y1 - 3, yt - 2, .8, .42, 10, '#f0f1f0'); cyl(x, z, yt - 2, yt, .42, .1, 8, '#f0f1f0', cap=False)
    for g, off in ((.02, 0), (.45, 0), (.45, 4), (.45, -4), (1, 0), (.97, 6), (.97, -6)): bar((x, yt - 1.6, z), roofpt((i + off) % NA, g, .1), .11, '#c9cdcf', n=3)
# 전광판 두 개(남북)
for s in (-1, 1):
    f = lambda a, b, y, s=s: P(a * -s, s * (96.5 + b), y); y0 = YR - 13.5; box_('paint', f, -13.5, 13.5, -.2, 1.6, y0, y0 + 10, '#2a2d31'); both('screen', f(13, -.24, y0 + .5), f(-13, -.24, y0 + .5), f(-13, -.24, y0 + 9.5), f(13, -.24, y0 + 9.5), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
    for a in (-10, 10): bar(f(a, .8, y0 + 10), f(a, .8, YR - 1.5), .3, '#8f9496')
im = Image.new('RGB', (512, 180), '#10261a'); d = ImageDraw.Draw(im); FNT = lambda z: ImageFont.truetype(FONT_, z)
import glob as _g
FONT_ = next((p for p in _g.glob('/usr/share/fonts/**/*', recursive=True) if re.search(r'(NanumGothicBold|NotoSansCJK-Bold|NotoSansKR-Bold|NanumGothic|NotoSansCJK)', p)), None) if 're' in globals() else None
d.rectangle((0, 0, 511, 179), outline='#2e6b45', width=6); [d.rectangle((i * 32, 60, i * 32 + 15, 179), fill='#1b4a2c') for i in range(16)]; d.ellipse((226, 82, 286, 142), outline='#e9f2ea', width=3); d.line((256, 60, 256, 179), fill='#e9f2ea', width=3); tx('screen', im, None, glow=.8); TEX['screen'] = (TEX['screen'][0], (1., 1.))
# ── 2층 바닥(데크)과 1층 ──
inn_ = Polygon([UV(*p) for p in curve(WO - .3, expn(WO))]); RP = [(1321, 606), (1460, 642), (1277, 771), (1415, 806)]; RH = [circ(x, y, 14.6) for x, y in RP]
DECK_ = RING.difference(inn_); slab = DECK_.difference(unary_union([g.buffer(-.3 * S) for g in RH])); flat('paver', slab, YD); flat('under', slab, YD - .9, up=False)
plz = T  # 광장(북쪽)과 맞닿은 둘레는 난간을 세우지 않는다
lowside = lambda x, z: gh(x, z) < PLN - 2.5
def rail(a, b, y, h=1.1, col='#c3c8ca'):                         # 유리 난간
    both('railg', (a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + h, b[1]), (a[0], y + h, a[1]), '#a9bcc4'); bar((a[0], y + h, a[1]), (b[0], y + h, b[1]), .08, col)
PROP['railg'] = dict(alpha='BLEND', op=.38, two=False, rough=.3)
ST = []                                                       # 계단: (가운데 각, 폭)
SAng = [radians(3), radians(184), radians(-38)]
BR = G_((1305, 815), (1282.5, 922), (1340, 942), (1369, 820)).buffer(4)          # 남쪽 다리가 붙는 자리
NB = G_((1384, 566), (1418, 572), (1414, 606), (1380, 600)).buffer(3)
def dpt(t, d=0): return ((RING_A + d) * cos(t), (RING_B + d) * sin(t))
n = 180; col_ = []
for i in range(n):
    t0, t1 = i * 2 * pi / n, (i + 1) * 2 * pi / n; p, q = dpt(t0), dpt(t1); A, B = UV(*p), UV(*q); mx, mz = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2; o = UV(*dpt((t0 + t1) / 2, 2.5)); low = lowside(*o)
    a, b = P(*p, 0), P(*q, 0)
    if low or BR.contains(Point(mx, mz)): quad('panel', (b[0], YD - 1.1, b[2]), (a[0], YD - 1.1, a[2]), (a[0], YD, a[2]), (b[0], YD, b[2]), '#d2d3d1')
    st = any(abs((t0 + t1) / 2 - s % (2 * pi)) < .052 for s in SAng); rp = any(g.buffer(.5 * S).contains(Point(mx, mz)) for g in RH)
    if low and not st and not rp and not BR.contains(Point(mx, mz)): rail((a[0], a[2]), (b[0], b[2]), YD)
    if i % 3 == 0 and low and not rp: x, _, z = P(*dpt(t0, -2.2), 0); cyl(x, z, G0 - .1, YD - .9, .42, n=8, col='#b9bbba', cap=False)
# 1층 벽(월드컵몰): 데크 가장자리에서 15m 안쪽
for i in range(n):
    t0, t1 = i * 2 * pi / n, (i + 1) * 2 * pi / n; a, b = P(*dpt(t0, -15), 0), P(*dpt(t1, -15), 0); o = UV(*dpt((t0 + t1) / 2, -8))
    if gh(*o) > PLN - 2.5: continue
    k = i % 6; quad('glass' if k not in (0, 5) else 'panel', (b[0], G0, b[2]), (a[0], G0, a[2]), (a[0], YD - .9, a[2]), (b[0], YD - .9, b[2]))
def stairs(f, w, y0, y1, run=.32, rise=.16, m='conc', rails=True, landing=0):        # f(a, b): b = 0 위쪽 끝 → 아래로 내려간다
    k = max(1, round((y1 - y0) / rise)); dh = (y1 - y0) / k
    for i in range(k):
        y = y1 - i * dh; b0 = i * run; quad(m, f(-w / 2, b0 + run, y - dh), f(w / 2, b0 + run, y - dh), f(w / 2, b0 + run, y), f(-w / 2, b0 + run, y), '#dcdad4'); quad(m, f(-w / 2, b0 + run, y), f(w / 2, b0 + run, y), f(w / 2, b0, y), f(-w / 2, b0, y))
    L = k * run
    for s in (-1, 1):
        a = s * w / 2; q = [f(a, 0, y0 - .2), f(a, L, y0 - .2), f(a, L, y0 + .02), f(a, 0, y1)]; both('panel', *q)
        if rails: bar(f(a, 0, y1 + .95), f(a, L, y0 + .95), .07, '#aeb4b6'); [bar(f(a, L * t, y1 + (y0 - y1) * t), f(a, L * t, y1 + (y0 - y1) * t + .95), .05, '#aeb4b6') for t in np.linspace(0, 1, max(2, int(L / 2.4)))]
    return L
for s in SAng:
    u, v = dpt(s); x, _, z = P(u, v, 0); nrm = atan2(v / RING_B ** 2, u / RING_A ** 2) + AL; f = Fr(x, z, nrm - pi / 2); stairs(lambda a, b, y, f=f: f(a, b - .1, y), 13, G0, YD)
# 나선 램프 네 개
for (px, py), g in zip(RP, RH):
    cx, cz = D(px, py); u, v = X(cx), Z(cz); ph = atan2(-v, -u); N_ = 60; sg = 1
    yb = Y(gh(cx, cz)); TH = [ph + sg * 2 * pi * i / N_ for i in range(N_ + 1)]; H = [YD - .02 - (YD - yb) * min(1, max(0, (i - 2) / (N_ - 4))) for i in range(N_ + 1)]; up = yb > YD - 2
    if up: H = [YD - .02] * (N_ + 1)
    at = lambda r, i, y=0: (u + r * cos(TH[i]), H[i] + y, v + r * sin(TH[i]))
    G = np.array([[at(r, i) for r in (6.4, 14.6)] for i in range(N_ + 1)]); sheet('granl', G, '#ffffff', flip=True); sheet('under', G - (0, .45, 0), '#e6e6e4')
    for r, fo in ((14.6, False), (6.4, True)):
        for d0, fl_ in ((0, fo), (-.22 if r > 10 else .22, not fo)): sheet('panel', np.array([[at(r + d0, i, -.45), at(r + d0, i, 1.05)] for i in range(4 if r > 10 else 0, N_ + (-3 if r > 10 else 1))]), '#e7e8e6', flip=fl_)
        for i in range(4 if r > 10 else 0, N_ - (4 if r > 10 else 0)): d0 = -.22 if r > 10 else .22; q = (at(r, i, 1.05), at(r, i + 1, 1.05), at(r + d0, i + 1, 1.05), at(r + d0, i, 1.05)); quad('paint', *(q if r > 10 else q[::-1]), '#eceeec')
    if not up: [cyl(u + 10.5 * cos(TH[i]), v + 10.5 * sin(TH[i]), yb, H[i] - .4, .4, n=8, col='#bdbfbe', cap=False) for i in range(6, N_ - 14, 8)]
if __name__ == '__main__': print(save(HERE + '/build/stadium.glb', '서울월드컵경기장'), {k: round(TEX[k][1][0], 1) for k in TEX if k in M_})
