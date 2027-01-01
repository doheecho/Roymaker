# 아파트 15개 동 — 동마다 GLB 하나. 2026년 6월 거리뷰대로: 남쪽은 남색-흰 발코니-베이지-흰 발코니-남색, 북쪽은 작은 창과 옥상 위로 솟은 진회색 계단실,
# 옆벽은 흰 벽 + 남색 띠(또는 남색 로고 벽 + 옥상 틀), 114·115동 금호로 쪽은 띠창 + 화강석 저층부
import skin
CW = skin.WD
F = skin.FH
BLK = {'Bw': 'pw', 'Bg': 'pg', 'Bn': 'pn', 'Bd': 'pd', 'Bt': 'pt'}
SIDE = {'N': 'pn', 'L': 'pn', 'V': 'pn', 'Bn': 'pn', 'E': 'pg', 'G': 'pg', 'W': 'pg', 'Sb': 'pg', 'Bg': 'pg', 'R3': 'pt', 'R5': 'pt', 'Bt': 'pt', 'K': 'pd', 'Bd': 'pd'}
OFF = {'N': .35, 'L': .3, 'V': .35, 'A': .75, 'Am': .75, 'E': .15, 'G': 0, 'W': .1, 'Ww': .35, 'T': .35, 'H': .45, 'K': 1.3, 'Sb': .15, 'Bw': .35, 'Bg': .2, 'Bn': .45, 'Bd': .3, 'Bt': .15}
TOPH = {'N': .7, 'L': .6, 'V': .8, 'A': 1.35, 'Am': 1.35, 'E': .35, 'G': .35, 'W': .4, 'Ww': .9, 'T': .9, 'H': .9, 'Sb': .5, 'Bw': 1.3, 'Bg': .9, 'Bn': 1.3, 'Bd': .9, 'Bt': .6, 'R3': .4, 'R5': .4, 'Q3': .5, 'Q5': .5}
def _fit(C, L):                                            # 칸 폭을 벽 길이에 맞춘다(숫자를 준 칸도 함께)
    t = [(c, CW[c]) if isinstance(c, str) else c for c in C]; k = L / sum(w for _, w in t); return [(a, w * k) for a, w in t]
def front(L):
    if L > 30: n = max(1, round((L - 25.2) / 3.0)); return ['N', 'A', 'E'] + ['G'] * n + ['E', 'Am', 'N']
    if L > 19: return ['N', 'A', 'E', 'G', 'E', 'N']
    return ['N', 'A', 'E', 'N'] if L > 14 else ['N', 'Ww', 'E', 'N']
def rear(L):
    if L > 30: return ['L', 'W', 'T', 'K', 'T', 'W', 'W', 'T', 'K', 'T', 'L']
    if L > 19: return ['L', 'W', 'T', 'K', 'T', 'W', 'L']
    return ['L', 'T', 'K', 'T', 'L'] if L > 14 else ['L', 'T', 'K', 'T']
SQ_F, SQ_R, SQ_E, SQ_W = ['Ww', 'W', 'V', 'E', 'Ww', 'H'], [('Bw', 4.4), ('Bt', 3.0), 'K', ('Bg', 2.4), 'T', 'L'], ['T', 'V', 'W', 'Ww', 'H'], ['L', 'W', 'T', 'Ww', ('Bw', 4.0)]
LOGO_ = {'102': (0, 'w'), '103': (0, 'w'), '113': (0, 'w'), '114': (0, 's'), '115': (0, 'n')}      # 로고 벽: 부분 번호, 바라보는 쪽
CORE = []
def col_(w, k, a, b, y0, yb, y1, tower):                   # 한 칸: 저층부 + 위층 + 옆면 + 파라펫
    o = OFF.get(k, .1); blank = k in BLK; sd = SIDE.get(k, 'pw'); ht = y1 + (2 * F + 1.2 if k == 'K' else TOPH[k]); H4 = F * skin.RW
    def uv(y): return -(y - y0) / H4
    for m, lo, hi in (('pb' if blank else 'f' + k + 'b', y0 - .6, yb), (BLK[k] if blank else 'f' + k, yb, y1 if k != 'K' else ht - 1.2)):
        u = (b - a) / TX[m][1][0] if blank else 1; w.face(m, a, b, o, lo, hi, ((0, uv(lo)), (u, uv(lo)), (u, uv(hi)), (0, uv(hi))))
    if ht > y1 + .01: w.face(sd if k != 'K' else 'pd', a, b, o, y1 if k != 'K' else ht - 1.2, ht)
    for fn, q in ((w.lt, a), (w.rt, b)): fn('pb', q, 0, o, y0 - .6, yb); fn(sd, q, 0, o, yb, ht)
    if k == 'K':
        D_ = 5.2; w.back('pd', a, b, -D_, y1, ht); w.lt('pd', a, -D_, 0, y1, ht); w.rt('pd', b, -D_, 0, y1, ht); w.top('hsroof', a, b, -D_, o, ht - .25); w.box('pd', a - .12, b + .12, -D_ - .12, o + .12, ht - .25, ht, None, 'frltk'); CORE.append((w, a, b))
        c = (a + b) / 2; g = y0                             # 공동 현관
        w.box('pbd', c - 2.0, c + 2.0, o, o + 2.3, g + 2.75, g + 3.2, None, 'frltb'); [w.box('pbd', q, q + .4, o, o + 2.1, g - .5, g + 2.75, None, 'frl') for q in (c - 2.0, c + 1.6)]; w.face('paint', c - 1.6, c + 1.6, o + .05, g, g + 2.7, None, '#232c31')
        for q in (c - 1.55, c - .75, c + .03, c + .8): w.face('paint', q + .06, q + .7, o + .07, g + .12, g + 2.15, None, '#5c7178')
        w.box('paint', c - 1.6, c + 1.6, o + .05, o + .12, g + 2.18, g + 2.28, '#aeb4b7', 'f')
    else: w.back(sd, a, b, o - .32, y1, ht); w.top('conc', a - .03, b + .03, o - .36, o + .06, ht + .01); w.lt(sd, a, o - .32, 0, y1, ht) if o > .32 else 0
    if k in ('A', 'Am'):                                    # 발코니 바닥·난간은 살짝 튀어나온다
        n = round((y1 - y0) / F); x = ((.42, 2.38), (2.92, 7.03)) if k == 'A' else ((CW[k] - 2.38, CW[k] - .42), (CW[k] - 7.03, CW[k] - 2.92)); r = (b - a) / CW[k]
        for j in range(n):
            for p, q in x: y_ = y0 + j * F; w.box('paint', a + p * r, a + q * r, o, o + .1, y_ + .46, y_ + .56, '#dfe2e5' if y_ >= yb - .1 else '#a9a8ad', 'ftb'); w.box('paint', a + p * r, a + q * r, o + .05, o + .1, y_ + 1.36, y_ + 1.41, '#c9ced2', 'ftb')
def bands(w, C, y0, y1):                                   # 베이지 구역을 가로지르는 흰 띠(위에서 네 층·아홉 층째)
    s = 0; R_ = []
    for k, wd in C:
        if k in ('E', 'G'): R_ and abs(R_[-1][1] - s) < .01 and R_[-1].__setitem__(1, s + wd) or R_.append([s, s + wd])
        s += wd
    n = round((y1 - y0) / F)
    for a, b in R_:
        for j in (n - 4, n - 9):
            if j > 3: w.box('pw', a, b, .05, .24, y0 + j * F - .28, y0 + j * F + .2, None, 'ftb')
def numsign(w, tower, c, y, h, gold):
    m = f'signN{tower}{"g" if gold else ""}'; r = 2.3; w.pic(m, c - h * r / 2, c + h * r / 2, .56, y, y + h)
def granite_west(w, y0, yb, L):                            # 114동 금호로 쪽 저층부: 갤러리 띠, 길쭉한 창, 모서리 창
    o = .1; f = lambda u: u * L
    w.face('pb', 0, L, o, y0 - .6, yb); w.lt('pb', 0, -.1, o, y0 - .6, yb); w.rt('pb', L, -.1, o, y0 - .6, yb)
    for a, b, lo, hi in ((.02, .30, 2.6, 3.25), (.32, .66, 3.0, 3.75)): w.box('paint', f(a), f(b), o - .5, o + .02, y0 + lo * F, y0 + hi * F, '#2e3136', 'f'); [w.box('paint', f(a), f(b), o + .02, o + .06, y, y + .05, '#5b5f66', 'ft') for y in np.arange(y0 + lo * F + .1, y0 + hi * F, .16)]
    for i in range(6): a = f(.40) + i * 1.25; w.box('paint', a - .06, a + .56, o, o + .05, y0 + 1.25 * F, y0 + 2.15 * F, '#8d8d92', 'f'); w.face('paint', a, a + .5, o + .07, y0 + 1.3 * F, y0 + 2.1 * F, None, '#c9d2d6'); w.face('paint', a + .06, a + .44, o + .08, y0 + 1.42 * F, y0 + 2.05 * F, None, '#5f7178'); w.face('paint', a, a + .5, o + .07, y0 + .32 * F, y0 + .55 * F, None, '#3b4247')
    for a, j in ((.07, 1.3), (.16, 1.3), (.25, 1.45), (.09, .25), (.24, .3)): a = f(a); w.box('paint', a - .07, a + 1.15, o, o + .05, y0 + j * F - .07, y0 + (j + .55) * F + .07, '#e3e5e6', 'f'); w.face('paint', a, a + .52, o + .07, y0 + j * F, y0 + (j + .55) * F, None, '#4d5a60'); w.face('paint', a + .58, a + 1.08, o + .07, y0 + j * F, y0 + (j + .55) * F, None, '#8ea5aa')
    for j in (2.0, 3.2): a = f(.84); w.box('paint', a - .07, a + 2.0, o, o + .05, y0 + j * F - .07, y0 + (j + .6) * F, '#4a4d52', 'f'); w.face('paint', a, a + .9, o + .07, y0 + j * F, y0 + (j + .56) * F, None, '#aab9bc'); w.face('paint', a + .98, a + 1.92, o + .07, y0 + j * F, y0 + (j + .56) * F, None, '#39464d')
    w.box('pbl', f(.665), f(.665) + .55, o, o + .35, y0 - .6, yb + .3, None, 'frlt'); w.box('conc', 0, L, o, o + .22, yb - .1, yb + .12, None, 'ftb')
def logo_end(w, y0, yb, y1, tower, lo=1.1, ro=1.8):         # 남색 로고 벽: 양옆 베이지 기둥, 옥상 위로 뚫린 틀
    L = w.L; o = .45; yt = y1 + 4.3; H4 = F * 4; a, b = lo, L - ro
    w.face('pb', 0, L, o, y0 - .6, yb); w.face('pbl', L * .2, L * .72, o + .03, y0 - .6, yb - .05); w.lt('pb', 0, 0, o, y0 - .6, yb); w.rt('pb', L, 0, o, y0 - .6, yb); w.box('conc', -.04, L + .04, o, o + .1, yb - .12, yb + .06, None, 'ftb')
    w.face('pn', a, b, o, yb, y1 + .7); w.top('conc', a, b, -.4, o, y1 + .7); w.back('pg', a, b, -.4, y1, y1 + .7)
    for p, q in ((0, a), (b, L)): w.box('pg', p, q, -2.0, o, yb, yt, None, 'frltk')
    w.box('pg', a, b, -2.0, o, y1 + 3.2, yt, None, 'ftbk'); w.top('conc', -.1, L + .1, -2.1, o + .1, yt + .02)
    h = 4.2; PART[0] = '힐스테이트'; c = (a + b) / 2; lab(w, 'hstower', c, y1 - 6.4, 5.0, o + .06, min((b - a) * .62, 5.6)); numsign(w, tower, c - (b - a) * .06, yb + 2.2, 1.7, True)
def canopy(w, s0, s1, y1, d=2.3):                          # 옥상 산책 지붕: 둥근 끝의 얇은 판 + 둥근 기둥
    P = [w.P(s0, -.3, 0), w.P(s1, -.3, 0)]; n = 8; top_, yb_ = y1 + 3.35, y1 + 2.95; r = d / 2; c = -.3 - r; pts = [(s0 + r - r * sin(t), c + r * cos(t)) for t in np.linspace(0, pi, n)] + [(s1 - r + r * sin(t), c - r * cos(t)) for t in np.linspace(0, pi, n)]
    Q = [w.P(s, o, 0) for s, o in pts]; m = ((sum(q[0] for q in Q) / len(Q)), (sum(q[2] for q in Q) / len(Q)))
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]; A_ = lambda p, y: (p[0], y, p[2])
        for p, q in ((a, b), (b, a)): quad('paint', A_(p, yb_), A_(q, yb_), A_(q, top_), A_(p, top_), None, '#c9c9c4')
        for y, cc in ((top_, '#dadad6'), (yb_, '#a3a39e')): [tri('paint', p, q, (m[0], y, m[1]), ((0, 0),) * 3, cc) for p, q in ((A_(a, y), A_(b, y)), (A_(b, y), A_(a, y)))]
    for s in np.linspace(s0 + 1.3, s1 - 1.3, max(2, round((s1 - s0) / 5))): p = w.P(s, c, 0); cyl('paint', p[0], p[2], y1, yb_, .3, n=9, col='#cfcfca', cap=False)
def tower_(name):
    parts = T_[name]; y0 = Y(TH[name]); all_ = AF[name]; W_ALL = []
    for pi_, (x, z, l, wd, ang, n) in enumerate(parts):
        r = rect(x, z, l, wd, ang); C = list(r.exterior.coords)[:4]; rest = all_.difference(r.buffer(.3, join_style=2)).buffer(-.5); sq = l / wd < 1.6; longm = l / S; y1 = y0 + n * F; logo = None; kinds = {}
        walls_ = [outw(C[i], C[(i + 1) % 4], r) for i in range(4)]
        for i, w in enumerate(walls_):
            lng = i % 2 == (0 if dist(C[0], C[1]) >= dist(C[1], C[2]) else 1); nx, nz = w.n; south = nz + nx * .25 > 0; side_ = 'e' if nx > 0 else 'w'; L = w.L; base = 3; hid = rest.contains(Point(*(lambda p: (p[0] * S + OX, p[2] * S + OZ))(w.P(L / 2, 1, 1))))
            lg = LOGO_.get(name); is_logo = lg and lg[0] == pi_ and not lng and not hid and {'w': nx < -.3, 's': nz > .3, 'n': nz < -.3}[lg[1]]
            if is_logo: bs = {'114': 5, '115': 3}.get(name, 3); logo_end(w, y0, y0 + bs * F, y1, name); kinds[i] = 'logo'; continue
            num = None
            if name == '114' and lng and not south:        # 금호로 쪽: 저층 화강석 + 회갈색·흰색 띠창, 남쪽 끝은 로고 벽 옆면
                yb = y0 + 5 * F; granite_west(w, y0, yb, L); cs = _fit([('Bg', 1.0), 'R5', 'R5', 'Q5', 'Q5', ('Bg', 1.6)], L); s = 0
                for k, d in cs: col_(w, k, s, s + d, yb, yb, y1, name); s += d
                continue
            if name == '115' and pi_ == 0 and lng and not south: base = 2; cs = [('Sb', 2.4), ('R3', 3.9), ('R5', 6.6), ('R5', 6.6), ('Ww', 2.6)]; cs.append(('Bw', max(.2, L - sum(c[1] for c in cs))))
            elif name == '115' and pi_ == 1 and not lng and side_ == 'w': cs = _fit([('Bw', 8.0), ('Bn', 2.2)], L); num = 'd'
            elif name == '115' and pi_ == 1 and lng and not south: cs = _fit(['V', 'Ww', 'V'], L)
            elif sq: cs = _fit((SQ_F if south else SQ_R) if lng else (SQ_E if side_ == 'e' else SQ_W), L)
            elif lng: cs = _fit(front(L) if south else rear(L), L)
            elif name == '101' and side_ == 'w': cs = _fit([('Bn', 10)], L); num = 'g'
            else:                                          # 옆벽: 흰 벽 + 앞쪽 남색 띠
                navyR = (side_ == 'w') ; cs = _fit([('Bw', 8.6), ('Bn', 2.3)][::1 if navyR else -1], L); num = 'd' if pi_ == 0 and name not in LOGO_ and not any(k == 'num' for k in kinds.values()) else None
                if name in ('112', '113', '114') and not navyR and pi_ == 0: num = 'd'
            if name == '114' and not lng: base = 5
            s = 0
            for k, d in cs: col_(w, k, s, s + d, y0, y0 + base * F, y1, name); s += d
            bands(w, cs, y0, y1)
            if num and not hid: kinds[i] = 'num'; p = 0; [(numsign(w, name, p + d * (.62 if num == 'd' else .5), y0 + base * F + 1.6, 1.5, num == 'g'), 0) for p, d, k in [(sum(c[1] for c in cs[:j]), cs[j][1], cs[j][0]) for j in range(len(cs))] if k in ('Bw', 'Bn') and d > 4]
            W_ALL.append((w, lng, south, pi_))
        if sq and name not in LOGO_ and not any(k == 'num' for k in kinds.values()) and pi_ == 0:      # 네모난 동: 흰 빈 벽에 번호
            for w, lng, south, p_ in W_ALL:
                if p_ == 0 and lng and not south: numsign(w, name, 2.3, y0 + 3 * F + 1.6, 1.5, False); break
        top('hsroof', r, y1 + .05); ir = r.buffer(-3.4, join_style=2); walls('conc', ir, y1, y1 + .3); top('conc', ir, y1 + .3)
        fence(along(LineString(list(r.buffer(-.9).exterior.coords)), 4), 'prail', 1.2, None, [(y1 + .1) * S] * 99)
        for w in walls_:
            if name == '114' and w.n[0] < -.5 and w.L > 20: canopy(w, w.L * .62, w.L - 2.2, y1)
            if name == '115' and pi_ == 0 and w.n[0] < -.5 and w.L > 20: canopy(w, 4.5, w.L * .74, y1)
            if name in ('106', '108') and pi_ == 0 and w.n[1] > .5: canopy(w, 3, w.L - 3, y1)
def num_tex():                                             # 동 번호(흰 벽은 남색, 남색 벽은 금색)
    from PIL import Image, ImageDraw, ImageFont
    import io
    from signs import ft
    f = ft('mo6', 'latin', 176) or ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 176)
    for n in range(101, 116):
        for g, c in (('', '#2b2f5e'), ('g', '#d8c79a')):
            im = Image.new('RGBA', (460, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            b = d.textbbox((0, 0), str(n), font=f); d.text((230 - (b[0] + b[2]) / 2 + 4, 100 - (b[1] + b[3]) / 2 + 4), str(n), font=f, fill=(40, 42, 50, 130)); d.text((230 - (b[0] + b[2]) / 2, 100 - (b[1] + b[3]) / 2), str(n), font=f, fill=c); u = io.BytesIO(); im.save(u, 'WEBP', quality=90); TX[f'signN{n}{g}'] = (u.getvalue(), [1, 1]); MASK.add(f'signN{n}{g}')
def grp_of(n): return next(k for k, v in layout.GRP.items() if v.covers(AF[n].centroid) or v.intersection(AF[n]).area > AF[n].area * .9)
TORG = {n: tuple(round(a + b, 1) for a, b in zip((AF[n].centroid.x, AF[n].centroid.y), layout.SHF[grp_of(n)])) for n in T_}      # 동마다 원점(새 좌표 raw), 바닥이 y=0
def apts():
    num_tex()
    for n in T_:
        CORE.clear(); tower_(n); dx, dz = layout.SHF[grp_of(n)]; ox, oz = TORG[n]; y0 = Y(TH[n])
        for s_ in G.values(): s_[0][:] = [(p[0] + (dx + OX - ox) / S, p[1] - y0, p[2] + (dz + OZ - oz) / S) for p in s_[0]]
        WD[0] = 1; save(os.path.join(OUTD, f't{n}.glb'), f'Hillstate{n}'); G.clear()
