# ── 상가·주택·교회 ── 벽 S축은 바깥에서 보아 왼→오른
RT = random.Random(9)
def bld(k, n, fh, mat, col=None, win='nwin', g=0, par=.7, roof='#6f8f7a', cap='#c9c7c0', ww=1.7, hh=1.4, gap=1.8, base=None, sill=1.0, skip=(), hut=True):      # n층, 1층 높이 g(0이면 fh)
    P = B[k]; y = Y(BY[k]); g = g or fh; h = g + (n - 1) * fh; ws = shell(P, y, h, mat, col, par, roof, cap)
    for i, w in enumerate(ws):
        if w.L < 2.2 or i in skip: continue
        for f in range(1, n): wins(w, y + g + (f - 1) * fh, win, ww, hh, gap, sill)
        if base: w.face(base, 0, w.L, .04, y - 1.6, y + g - .1)
    if hut and P.area > 90:
        c = P.representative_point(); f = Fr(c.x, c.y, atan2(-ws[0].u[1], ws[0].u[0])); box3(mat if col is None else 'paint', f, -1.7, 1.7, -1.4, 1.4, y + h, y + h + 2.3, col, 'nsew'); box3('paint', f, -1.9, 1.9, -1.6, 1.6, y + h + 2.3, y + h + 2.45, cap, 'nsewtb'); cyl('paint', *(lambda q: (q[0], q[2]))(f(2.7, 0, 0)), y + h, y + h + 1.3, .55, n=8, col=RT.choice(['#e0c23a', '#4a7ab8', '#c9ced2']))
    return ws, y, h
def low(ws, y, g=3.2, but=(), door=True):                 # 가게 없는 1층: 창과 문
    for w in ws:
        if w in but or w.L < 2.4: continue
        wins(w, y, 'nwin', 1.4, 1.2, 2.2, 1.1, 1.6 if door and w.L > 4 else .6); door and w.L > 4 and w.pic('dwin', .4, 1.35, .05, y + .02, y + 2.1)
def row(w, y, items, g=2.55, sh=.95, s0=0, s1=None, pil=None, h=None):      # (간판, 폭 비율, 간판 바탕, 차양, 유리)
    s1 = w.L if s1 is None else s1; t = sum(i[1] for i in items); s = s0
    for j, it in enumerate(items): k, r, bg, aw, tex = (*it, None, None, None)[:5]; e = s + (s1 - s0) * r / t; shop(w, s, e, y, k, g, sh, bg, aw, tex, j, pil); s = e
def ac(w, y, n=2):                                        # 실외기
    for _ in range(n): s = RT.uniform(.8, max(.9, w.L - 1.6)); w.box('paint', s, s + .8, .06, .42, y, y + .62, '#d9d9d4', 'frltb')
def vs(w, k, s, wd, y0_, y1_, d=.12):                     # 돌출 세로 간판(벽에 붙인다)
    w.box('paint', s - .04, s + wd + .04, 0, d, y0_ - .04, y1_ + .04, '#55585c', 'frltb'); w.sg(k, s, s + wd, d + .03, y0_, y1_)
def wsg(w, k, s0, wd, y0_, h_, o=.12): s0 + wd <= w.L + .05 and w.sg(k, s0, s0 + wd, o, y0_, y0_ + h_)
def stairs_out(w, s0, y, rise, col='#b0aca4'):            # 벽에 붙은 바깥 계단
    n = int(rise / .19)
    for i in range(n): w.box('conc', s0 + i * .26, s0 + (i + 1) * .26, .02, 1.05, y + max(0, i * .19 - .5), y + (i + 1) * .19, None, 'frltb')
    a, b_ = w.P(s0, 1.05, y + .19), w.P(s0 + n * .26, 1.05, y + n * .19); [bar('paint', (a[0], a[1] + h_, a[2]), (b_[0], b_[1] + h_, b_[2]), .05, '#6a7a88') for h_ in (.5, 1.0)]
N_, S_, E_, W_ = (0, -1), (0, 1), (1, 0), (-1, 0)
# 행당로 상가 — 동쪽부터 b1 b2 b3 b4
GRP[0] = '행당로 상가 (무학중 옆 흰 건물)'; ws, y, h = bld('b1', 3, 3.3, 'wtile', win='nwin', g=3.7); f = face_(ws, -.2, -1)
band(f, y + 3.65, y + 4.75, 'corrb', 0, None, .3); row(f, y, [('coffee', 3.4, '#1f5a48', '#1f5a48', 'shop2'), ('myung', 3.6, '#24201e'), ('flower', 3.8, '#e9e7de'), (None, 1.2, '#8a8780', None, 'dwin'), ('muin', 4.6, '#f0c81e'), ('oryx', 3.6, '#b07f70'), ('pizza', 4.4, '#2a2a2d', '#b8342c')]); vs(f, 'cofv', .1, .7, y + 4.9, y + 8.0); wsg(f, 'math0', 3.2, 4.6, y + 3.75, .92, .34); wsg(f, 'micurl', 10.6, 7.6, y + 3.75, .92, .34); low(ws, y, but=(f,)); ac(face_(ws, .1, 1), y + 3.6, 3)
GRP[0] = '행당로 상가 (지엔영어·매쓰랩)'; ws, y, h = bld('b2', 3, 3.4, 'stile', win='dwin', g=3.6, ww=2.3); f = face_(ws, -.2, -1); fs = sorted([w for w in ws if w.n[1] < -.4], key=lambda w: -w.L)[:2]
f0 = max(fs, key=lambda w: w.a[0]); f1 = min(fs, key=lambda w: w.a[0]); row(f0, y, [('knit', 3.4, '#9fc4bb', '#c9c2ae'), ('gnd', 1.7, '#22355a', None, 'dwin')] + ([('may', 2.4, '#ddd6ba')] if f1 is f0 else [])); f1 is not f0 and row(f1, y, [('may', 1, '#ddd6ba')])
f0.box('paint', 0, f0.L, 0, .2, y + 3.65, y + 4.4, '#22355a', 'frltb'); f0.sg('gn', .2, f0.L - .2, .24, y + 3.67, y + 4.38); wsg(f0, 'gnw', .3, f0.L - .6, y + 4.9, .85, .09); wsg(f0, 'labw', 2.6 if f1 is f0 else .3, f0.L - (2.9 if f1 is f0 else .6), y + 8.2, .85, .09); wsg(f0, 'lab', .4, f0.L - .8, y + h - .15, .75, .1); wsg(f1, 'labw2', .2, min(2.2, f1.L - .4), y + 8.2, .85, .1 if f1 is f0 else .09); low(ws, y, but=fs)
GRP[0] = '행당로 상가 (화강석 5층)'; ws, y, h = bld('b3', 5, 3.2, 'gran', win='dwin', g=3.6, ww=2.2); fs = sorted([w for w in ws if w.n[1] < -.4], key=lambda w: -w.L)[:2]; f0 = max(fs, key=lambda w: w.a[0]); f1 = min(fs, key=lambda w: w.a[0])
row(f0, y, [('otd', 1, '#3a3fa8')]); row(f1, y, [(None, .8, '#8a8780', None, 'dwin'), ('tteok', 2.4, '#efeee6', '#c0442c')]); f1.pic('tglass', .2, 1.3, .07, y + 3.8, y + h - .6); wsg(f0, 'yoga', .4, f0.L - .8, y + 3.75, .8); wsg(f0, 'code', .4, f0.L - .8, y + 7.0, .75); low(ws, y, but=fs)
GRP[0] = '행당로 상가 (행당역 앞)'; ws, y, h = bld('b4', 3, 3.1, 'wtile', win='nwin', g=3.6); f = face_(ws, -.3, -1); fw = face_(ws, -1, .3)
row(f, y, [('elec', 3, '#cfd6da', '#4a78a8', 'shutter'), ('rapra', 3, '#efeeea'), ('tworld', 5.4, '#dfe3dc'), ('atomy', 3.4, '#2f5a52')]); wsg(f, 'multi', 3.4, 3.2, y + 2.2, .3, .3); wsg(f, 'twban', 6.7, 5.2, y + 3.62, .5, .2); wsg(f, 'flute', 1, 7, y + 6.4, .7); shop(fw, .1, fw.L - .1, y, 'atomw', bg='#2f5a52'); low(ws, y, but=(f, fw))
# 8길 모퉁이 pk
GRP[0] = '마포갈비 건물'; ws, y, h = bld('pk', 3, 3.5, 'gsid', win='dwin', g=3.8, ww=2.4, gap=.9); [w.face('obrick', 0, w.L, .04, y - 1.4, y + 3.7) for w in ws]
fw, fs_ = face_(ws, -1, .3), face_(ws, 0, 1); fn = face_(ws, -.1, -1)
row(fw, y, [('mapo', 2, '#c9a86a', '#8a3a2c'), (None, 1, '#4a4d52', None, 'fitg')]); row(fs_, y, [(None, 1, '#4a4d52'), ('mapo', 1.4, '#c9a86a', '#8a3a2c'), (None, .7, '#4a4d52', None, 'dwin')]); band(fw, y + 3.9, y + 4.9, 'paint', 0, None, .14, '#eceef0'); wsg(fw, 'pkb', .6, min(8, fw.L - 1), y + 3.95, .9, .18); vs(fw, 'pkv', fw.L - .9, .75, y + 5.0, y + 9.6); vs(fs_, 'mapov', .15, .75, y + 4.2, y + 8.0)
for i, k in enumerate(('pk', 'pk2', 'idea', 'idea2')): wsg(fs_, k, 2.2 + i * 3.3, 1.9, y + (5.0 if i < 2 else 8.5), 1.35, .1)
wsg(fs_, 'stcafe', 12, 4, y + 7.3, .7); shop(fn, .4, fn.L - .4, y, None, bg='#4a4d52'); low(ws, y, but=(fw, fs_, fn))
# 주택가 ─ 붉은 벽돌·흰 타일 다가구
HS = dict(h1=(3, 'obrick', '#4f9a72'), h2=(3, 'cbrick', '#5f9478'), h3=(3, 'wtile', '#4f9a72'), h4=(3, 'obrick', '#b9b8b2'), h5=(2, 'wbrick', '#5f9478'), h6=(2, 'obrick', '#4f9a72'), h7=(3, 'cbrick', '#4f9a72'), h8=(2, 'bbrick', '#8a6a4a'), h9=(3, 'bbrick', '#4a74a8'), h10=(3, 'cbrick', '#b9b8b2'), h11=(2, 'obrick', '#4f9a72'), h12=(2, 'obrick', '#5f9478'), h13=(1, 'wbrick', '#8a5a48'), h14=(2, 'wtile', '#4f9a72'))
HW = {}
for k, (n, m, r) in HS.items():
    GRP[0] = '주택가'; ws, y, h = bld(k, n, 2.9, m, win='nwin', g=2.9, roof=r, ww=1.5, hh=1.2, gap=2.2, par=.8, hut=n > 2); HW[k] = (ws, y, h)
    for w in ws: [w.box('paint', 0, w.L, 0, .14, y + 2.9 * i - .12, y + 2.9 * i + .06, '#cfcac0', 'frltb') for i in range(1, n + 1)]
    for w in sorted(ws, key=lambda w: -w.L)[:2]: ac(w, y + 2.9 * (n - 1) + .1, 1)
ws, y, h = HW['h9']; f = face_(ws, -.2, 1); GRP[0] = '진 미용실'; row(f, y, [('jin', 3, '#a6c83a', None, 'shopw'), (None, 1, '#6a4b40', None, 'dwin')], 2.2, .9); low(ws, y, but=(f,))
ws, y, h = HW['h5']; f = face_(ws, -.1, 1); GRP[0] = '청춘극장'; row(f, y, [('young', 2, '#4a9a98', '#3a8a88'), (None, 1, '#4a9a98', None, 'shutter')], 2.1, .7); low(ws, y, but=(f,))
ws, y, h = HW['h6']; f = face_(ws, 1, .1); GRP[0] = '헤어갤러리'; row(f, y, [('hairg', 1.2, '#f3f1ee', '#c02f4a'), (None, 1, '#8a4a38', None, 'shutter')], 2.1, .7); low(ws, y, but=(f,))
for k, d in (('h11', S_), ('h12', S_), ('h3', W_), ('h4', S_), ('h2', E_), ('h14', S_)): ws, y, h = HW[k]; f = face_(ws, *d); f.L > 4.4 and stairs_out(f, f.L - 4.1, y, 2.8); low(ws, y)
for k in ('h1', 'h7', 'h8', 'h10', 'h13'): low(*HW[k][:2])
GRP[0] = '아틀리에세실'; ws, y, h = bld('at', 3, 3.1, 'wtile', win='dwin', g=3.3, roof='#8aa07a'); f = max(ws, key=lambda w: w.L * (w.n[1] > .1)); f2 = max([w for w in ws if w is not f and w.n[0] < 0], key=lambda w: w.L); row(f, y, [('atel', 1.3, '#f3f3f1', None, 'shopw'), (None, 1, '#e6e5df', None, 'fitg')], 2.3, .95); vs(f, 'atelv', .1, .7, y + 3.6, y + 6.2); low(ws, y, but=(f,)); [blob(*f.P(s, .5, y + .35), .4, .45, .35, '#5f8a3c') for s in np.arange(1, f.L - 1, 1.3)]
GRP[0] = '살구나무 길'; ws, y, h = bld('gar', 1, 2.8, 'white', win='dwin', g=2.8, hut=False, par=.2); f = face_(ws, 0, 1); f = f if f.L > 3 else max(ws, key=lambda w: w.L); f.sg('apri', .4, min(f.L - .3, 4.6), .08, y + .9, y + 2.4)
# 8길 북쪽 쐐기 블록
GRP[0] = '행당역 5번 출구 앞 CU 건물'; ws, y, h = bld('w1', 5, 3.3, 'pink', win='dwin', g=3.8, ww=2.3, gap=.8); fe, fw = face_(ws, 1, -.35), face_(ws, -1, 0); fn = min((w for w in ws if w.n[1] < -.55), key=lambda w: w.a[1])      # 길모퉁이 쪽(가장 북쪽) 벽
band(fn, y + 3.8, y + h - .4, 'tglass', .3, fn.L - .3, .3); shop(fn, 0, fn.L, y, 'cu', bg='#e9ecea', tex='shop3'); row(fe, y, [('cu', 1, '#e9ecea', None, 'shop3'), (None, .5, '#8a6a68', None, 'dwin'), ('jini', 1.3, '#d9702e', '#d9702e', 'shop1')]); wsg(fn, 'kes', .4, fn.L - .8, y + 7.9, .85, .34)
for i, (k, wd, s) in enumerate((('lineup', 5, .5), ('daum', 5.4, .5), ('prep', 5, .5))): wsg(fe, k, s, wd, y + 3.85 + 3.3 * (i + (i > 1)), .75)
wsg(fe, 'daumb', 6.4, 4.2, y + 7.9, .8, .1); wsg(fe, 'prepb', 6.2, 4.2, y + 14.5, .85, .1); wsg(fe, 'susi', 7.4, 1.9, y + 11.3, 1.1, .1); low(ws, y, but=(fe, fn)); [wsg(w, 'jiniw', 1, 1.1, y + .3, 2.0, .1) for w in sorted([w for w in ws if w.n[1] > .5], key=lambda w: -w.L)[:1]]
GRP[0] = '하나공인중개사 건물'; ws, y, h = bld('w2', 4, 3.2, 'cbrick', win='nwin', g=3.6, ww=2.1, gap=1.1); fs = sorted([w for w in ws if w.n[1] < -.4], key=lambda w: -w.L)[:2]; f0 = max(fs, key=lambda w: w.a[0]); f1 = min(fs, key=lambda w: w.a[0]); two_ = f1 is not f0
row(f0, y, [('hanag', 1, '#33373d'), ('gsd', .9, '#2b2a2c')]); two_ and row(f1, y, [('tstore', 1, '#e9e9ec')])
for i, (w, k) in enumerate(((f0, 'yeokji'), (f1, 'jam'), (f0, 'hangol'), (f1, 'ganga'))): wsg(w, k, .3, min(w.L - .6, 5.4), y + 3.65 + 3.2 * (i // 2) + (0 if two_ else 3.2 * (i % 2)), .72)
low(ws, y, but=fs)
GRP[0] = '우원통신·골드축산'; ws, y, h = bld('w3', 1, 3.6, 'wbrick', g=3.7, roof='#8a8f94', hut=False, par=.5); fs = sorted([w for w in ws if w.n[1] < -.6 and w.L > 2.5], key=lambda w: -w.L)[:3]; fs.sort(key=lambda w: -w.a[0]); [row(w, y, [(k, 1, bg, aw)]) for w, k, bg, aw in zip(fs, ('skt', 'gold', None), ('#eceae6', '#23211f', '#4a4d52'), (None, '#8a2c3a', None))]; wsg(fs[0], 'sktb', .3, fs[0].L - .6, y + 2.0, .45, .3); low(ws, y, but=fs)
for k, sk, g_, bg, m, n in (('w4', 'lotto', '복권판매점', '#5a5660', 'wbrick', 1), ('w5', 'reason', 'The Reason Cafe', '#17161a', 'dbrick', 1), ('w6', 'fbask', '과일바구니·이파닉스', '#fbf6ee', 'wtile', 3)):
    GRP[0] = g_; ws, y, h = bld(k, n, 3.1, m, win='dwin', g=3.5, hut=False, par=.4, ww=1.3); f = max((w for w in ws if w.n[1] < -.3), key=lambda w: w.L); row(f, y, [(sk, 1, bg, '#c0302a' if k == 'w4' else None)]); f2 = max((w for w in ws if w.n[1] > .2), key=lambda w: w.L); shop(f2, .1, f2.L - .1, y, None, bg=bg)
    if k == 'w6': wsg(f, 'modo', .2, f.L - .4, y + 3.6, .55); wsg(f, 'epho', .3, 1.8, y + 7.6, .85); wsg(f2, 'modow', .3, 1.8, y + 4.6, .85)
for k, sk, g_, bg, aw, m in (('s1', 'mill', '예천방앗간', '#dba81e', '#e07a2a', 'cbrick'), ('s2', 'sinsa', '신사', '#1a1a1c', None, 'dbrick'), ('s3', 'neul', '늘푸른건강원', '#3a9a68', '#3a7a58', 'obrick')):
    GRP[0] = g_; ws, y, h = bld(k, 2 if k == 's3' else 1, 3.0, m, g=3.7, hut=False, par=.5, roof='#7a8a80'); f = face_(ws, .05, 1); row(f, y, [(sk, 1, bg, aw)], 2.4, 1.2); k == 's3' and vs(f, 'goat', f.L - .8, .7, y + 3.8, y + 5.9); low(ws, y, but=(f,))
# 성광교회
GRP[0] = '성광교회'; P = B['ch']; ws, y, h = bld('ch', 4, 3.6, 'obrick', win='dwin', g=4.0, roof='#8a8f8a', ww=1.5, hh=1.9, gap=2.0, hut=False); fn = face_(ws, -.25, -1); fe = face_(ws, 1, 0)
fn.box('tglass', fn.L * .32, fn.L * .68, 0, .5, y + 3.6, y + h - .4, None, 'frltb'); fn.pic('fitg', fn.L * .36, fn.L * .64, .08, y, y + 3.2); fn.box('nstone', fn.L * .28, fn.L * .72, 0, 2.6, y + 3.2, y + 4.4, None, 'frltb'); [fn.box('nstone', s - .3, s + .3, 1.9, 2.5, y - .6, y + 3.2, None, 'frlk') for s in (fn.L * .3, fn.L * .7)]; fn.sg('chb', fn.L * .38, fn.L * .62, 2.65, y + 3.25, y + 4.35); wsg(fn, 'chn', 1, 5.4, y + h - 1.0, 1.2); wsg(fn, 'chw', fn.L - 5, 3.8, y + .6, 1.6)
c = np.array(fn.P(1.8, -2.4, 0)); fT = Fr(c[0] * S + OX, c[2] * S + OZ, atan2(-fn.u[1], fn.u[0])); box3('obrick', fT, -2.3, 2.3, -2.3, 2.3, y + h, y + h + 9.5, None, 'nsew'); [box3('dwin', fT, -1.1, 1.1, s * 2.33 - .01, s * 2.33 + .01, y + h + 6, y + h + 8.4, None, 'n' if s < 0 else 's') for s in (1, -1)]; box3('paint', fT, -2.6, 2.6, -2.6, 2.6, y + h + 9.5, y + h + 10, '#e9e9e6', 'nsewtb')
for i in range(4): A_ = [fT(*q, y + h + 10) for q in ((-2.3, -2.3), (2.3, -2.3), (2.3, 2.3), (-2.3, 2.3))]; T3 = [A_[i], A_[(i + 1) % 4], fT(0, 0, y + h + 15)]; tri('paint', *T3, ((0, 0),) * 3, '#eceeee'); tri('paint', *T3[::-1], ((0, 0),) * 3, '#eceeee')
box3('paint', fT, -.09, .09, -.09, .09, y + h + 14.8, y + h + 17.6, '#f4f4f2', 'nsewt'); box3('paint', fT, -.75, .75, -.09, .09, y + h + 16.3, y + h + 16.5, '#f4f4f2', 'nsewtb')
_v = Wall((fT(-2.3, 2.36, 0)[0] * S + OX, fT(-2.3, 2.36, 0)[2] * S + OZ), (fT(2.3, 2.36, 0)[0] * S + OX, fT(2.3, 2.36, 0)[2] * S + OZ)); _v = _v if _v.n @ fn.n > 0 else Wall((fT(2.3, -2.36, 0)[0] * S + OX, fT(2.3, -2.36, 0)[2] * S + OZ), (fT(-2.3, -2.36, 0)[0] * S + OX, fT(-2.3, -2.36, 0)[2] * S + OZ)); _v.sg('chv', _v.L / 2 - .55, _v.L / 2 + .55, .06, y + h + .3, y + h + 5.6); low(ws, y, but=(fn,))
GRP[0] = '아지트 파티룸'; ws, y, h = bld('ag', 3, 3.2, 'dbrick', win='dwin', g=3.5, roof='#7a7d80', hut=False); f = face_(ws, 0, -1); [w.face('white', 0, w.L, .04, y - 1.2, y + 3.4) for w in ws]; row(f, y, [('agit', 1, '#eef0f2', None, 'fitg')], 2.4, 1.0); vs(f, 'maru', f.L - .8, .7, y + 3.7, y + 6.2); low(ws, y, but=(f,))
GRP[0] = '무학한의원'; ws, y, h = bld('hb', 4, 3.4, 'dsid', win='dwin', g=3.8, ww=2.4, gap=.7, roof='#8a8f94'); fs = sorted([w for w in ws if w.n[1] < -.3 or w.n[0] < -.5], key=lambda w: -w.L)[:2]; row(fs[0], y, [('herb', 1.3, '#202428'), (None, 1, '#202428')]); wsg(fs[0], 'mathp', .6, 4.6, y + 7.5, .95); len(fs) > 1 and shop(fs[1], .1, fs[1].L - .1, y, 'herb' if fs[1].L < 9 else None, bg='#202428'); low(ws, y, but=fs)
# 새마을금고·세종빌딩
GRP[0] = '새마을금고 건물'; ws, y, h = bld('mg', 4, 3.5, 'wtile', win='bwin', g=4.0, ww=2.4, gap=.7, roof='#9aa0a4'); fs = sorted([w for w in ws if w.n[1] < -.3], key=lambda w: -w.L)[:3]; fs.sort(key=lambda w: -w.a[0]); fs2 = face_(ws, 0, 1); fe = face_(ws, 1, 0); L_n = max(fs, key=lambda w: w.L)
for w, it in zip(fs, ([('mg365', 1, '#2b6cb8', None, 'fitg'), ('shine', 1, '#f1efe8')], [('mg1', 1, '#24427f', None, 'fitg')], [('mg1', 1, '#24427f', None, 'fitg')])): row(w, y, it, 2.7, 1.1)
row(fe, y, [('mg1', 1.2, '#24427f', None, 'fitg'), (None, 1, '#24427f', None, 'fitg')], 2.7, 1.1); row(fs2, y, [('shine2', 1, '#e9e9f3'), (None, 1, '#4a4d52', None, 'dwin'), ('gil', 1, '#2b2a28')], 2.7, 1.1)
for w, ks in ((fs[0], ('bareun', 'edu', 'sci')), (fs[1 % len(fs)], ('kungfu', 'awon', 'law')), (fe, ('bareun', 'studyc', 'aone')), (fs2, ('law', 'edu', 'studyc'))):
    for i, k in enumerate(ks): wsg(w, k, .5, min(w.L - 1, 5.6), y + 4.02 + 3.5 * i, .8)
for w, k, s, i in ((fs2, 'eduw', 5.4, 1), (fs2, 'lawm', 7.6, 0), (fe, 'kfw', 7, 0)): wsg(w, k, s, 1.9, y + 5.2 + 3.5 * i, 1.1, .1)
low(ws, y, but=(*fs, fe, fs2))
GRP[0] = '세종빌딩'; ws, y, h = bld('sj', 5, 3.5, 'stile', win='dwin', g=4.0, ww=2.6, gap=.5, roof='#8a9094'); fw, fe, fn, fs_ = face_(ws, -1, 0), face_(ws, 1, 0), face_(ws, 0, -1), face_(ws, 0, 1)
row(fw, y, [('mom', 5, '#cf3b45', None, 'shop3'), ('fruit', 5, '#eee3a8'), (None, 2, '#6d6f72', None, 'fitg'), ('uplus', 5, '#4a4d52'), ('bok', 5, '#f1f0ee')], 2.8, 1.1); row(fe, y, [('uplus', 1, '#4a4d52'), (None, 1, '#6d6f72', None, 'dwin'), ('mom', 1, '#cf3b45', None, 'shop3')], 2.8, 1.1); wsg(fw, 'sejong', 10.4, 2, y + 3.95, .4)
for i, ks in enumerate((('ria', 'hsd'), ('edu2t', 'sugar'), ('cow', 'apg'), ('edu2t',))):
    for w in (fw, fe): [wsg(w, k, 1 + j * 11, 7.0 if k in ('hsd', 'cow', 'apg') else 5, y + 4.05 + 3.5 * i, .82) for j, k in enumerate(ks)]
for k, s, wd, i in (('riaw', 2, 5, 0), ('hsdw', 12.6, 6, 0), ('edu2', 2, 2.6, 1), ('sugarv', 12.6, 2.4, 1), ('coww', 2, 6, 2), ('apgw', 12.6, 6, 2), ('apgs', 2, 3.6, 3)): wsg(fw, k, s, wd, y + 5.6 + 3.5 * i, .8, .1)
shop(fs_, .2, fs_.L - .2, y, None, 2.8, 1.1, '#6d6f72', tex='fitg'); low(ws, y, but=(fw, fe, fs_))
# 고산자로·8길 모퉁이
GRP[0] = '바르미 필라테스 건물'; ws, y, h = bld('pil', 6, 3.3, 'dsid', win='dwin', g=3.8, ww=2.3, gap=.7, roof='#7a7d80'); a = sorted(ws, key=lambda w: -w.L); fe = max((w for w in a[:4]), key=lambda w: w.n[0]); fw = max((w for w in a if w is not fe), key=lambda w: w.L)
row(fe, y, [('gym0', 1, '#d9a52a'), (None, 1.6, '#3a3c40')]); row(fw, y, [(None, 1, '#3a3c40', None, 'fitg'), ('ibc', 1.6, '#e4ecf6'), (None, 1, '#3a3c40', None, 'shutter')])
for w in (fe, fw): [wsg(w, k, .4, min(w.L - .8, 6.4), y + 3.85 + 3.3 * i, .8) for i, k in enumerate(('nail', 'brain', 'pila'))]
wsg(fw, 'pilas', 7.4, 3.6, y + 14.4, 1.3, .1); low(ws, y, but=(fe, fw))
GRP[0] = '달빛정원 건물'; ws, y, h = bld('moon', 2, 3.7, 'gsid', win='dwin', g=4.0, ww=2.6, gap=.6, roof='#8a8f94'); fe = face_(ws, 1, 0); fw = face_(ws, -1, 0); row(fe, y, [('salad', 2.6, '#f3f3f1', '#5fae3c'), ('orange', 9, '#f1f0ee', None, 'fitg'), (None, 2, '#55585c', None, 'dwin'), ('sams', 8, '#e94b9a', '#2f8a5a', 'shop0')], 2.8, 1.05); wsg(fe, 'moon', 5, 10, y + 4.1, .95); [wsg(fe, 'moonw', s, 1.5, y + 5.6, 1.3, .1) for s in (2, 17)]; wsg(fe, 'samw', fe.L - 2.6, 1.9, y + .6, 1.4, .1); low(ws, y, but=(fe,))
# ── 구둣방·정류장 쉼터·전봇대·세운 차·나무 ──
GRP[0] = '길가'
f = Fr(*D(1329, 64), .1); yy = YG(*D(1329, 64)); box3('paint', f, -1.2, 1.2, -.9, .9, yy - .2, yy + 2.3, '#8a9a90', 'nsew'); box3('paint', f, -1.4, 1.4, -1.1, 1.1, yy + 2.3, yy + 2.45, '#5f6f66', 'nsewtb'); box3('shutter', f, -1, 1, .91, .93, yy + .3, yy + 1.9, None, 's'); box3('shutter', f, -1, 1, -.93, -.91, yy + .3, yy + 1.9, None, 'n')
def pole(px, py):                                         # 전봇대
    x, z = D(px, py); yy = YG(x, z); cyl('conc', X(x), Z(z), yy - .4, yy + 9.5, .16, .11, n=7); f = Fr(x, z, RT.uniform(0, 3)); box3('paint', f, -.8, .8, -.05, .05, yy + 8.6, yy + 8.7, '#8a8f92', 'nsewtb'); RT.random() < .5 and cyl('paint', *(lambda q: (q[0], q[2]))(f(.42, 0, 0)), yy + 7.2, yy + 8.2, .24, n=7, col='#9aa0a4')
_blk = shapely.ops.unary_union([v for v in BLK.values() if v is not None]) if isinstance(BLK, dict) else shapely.ops.unary_union(list(BLK)); _bl = shapely.ops.unary_union([v for k, v in B.items() if v is not None])
ok = lambda x, z, r=1.4: _blk.buffer(-.6).contains(Point(x, z)) and not _bl.buffer(r).contains(Point(x, z))
def put(L, kind=None, s=1, r=1.6):
    n = 0
    for px, py in L:
        x, z = D(px, py)
        if ok(x, z, r): tree(x, z, kind, s); n += 1
    return n
HARD = [g for g in (SAND_ if 'SAND_' in globals() else None,) if g]
put([(600, y_) for y_ in range(215, 400, 26)], 'pine', .7, .8)                            # 골목 담 안쪽 소나무
put([(x, 168 - (x - 610) * .2) for x in range(612, 790, 30)], 'round', .55, 1)
put([(1392 - i * 13, 222 - i * 15) for i in range(7)], 'ginkgo', 1.0, 1)                   # 17길 은행나무
put([(1466, y_) for y_ in range(400, 690, 36)], 'round', .85, 1.5); put([(1090 + i * 22, 478 - i * 4) for i in range(3)], 'round', .7, 1.2); put([(1262, 460), (1290, 462), (1330, 446), (1385, 436), (1410, 440), (1440, 420), (1428, 330), (1420, 350)], 'pine', .8, 1.2)
put([(1050, 330), (1052, 370), (1058, 410), (1062, 450), (1000, 540), (960, 560)], 'round', .8, 1.2)
put([(668 + i * 34, 548 + i * 17.4) for i in range(20)], 'round', .62, 1.2)                # 8길 살구나무
put([(1150, 640), (1200, 640), (1250, 655), (1330, 640), (1440, 600), (1440, 640)], 'maple', .7, 1.4)
put([(1395, 850), (1470, 850), (1475, 940), (1440, 950), (1465, 990)], 'round', .8, 1.2)
[pole(*p) for p in ((296, 392), (470, 440), (585, 492), (450, 345), (512, 330), (580, 345))]
def lot(P, ang):                                          # 세운 차
    for p in P: x, z = D(*p); ok(x, z, 1.2) and car(x, z, ang)
lot([(1337 + i * 2.6, 246 + i * 10.6) for i in range(14)], -.22); lot([(1124 + i * 27, 240 - i * 6.2) for i in range(6)], -.24); lot([(1440, 535), (1440, 548), (1440, 560)], .1)
# ── 교차로 모퉁이: 게임이 보도를 좁은 쪽 폭으로 돌리는 자리의 빈틈을 보도블록으로 메운다(보도 윗면보다 살짝 아래) ──
_car = unary_union([r.line.buffer(r.w / 2 + .15) for r in ROADS] + [LineString(bez(a, b_, c, 24)).buffer(w / 2 + .15) for a, b_, c, w, sw, ln in HD]); _car = _car.buffer(6.5).buffer(-6.5)
_side = unary_union([r.buf() for r in ROADS] + [l.buffer(h) for l, h in KEEP]).difference(_car)
_side = _side.intersection(unary_union([Point(J[k]).buffer(30 if k in ('XX', 'G17', 'GC') else 24) for k in ('CN', 'N17', 'XX', 'G17', 'GC', 'W6', 'CX', 'A8', 'S59', 'W0')])).intersection(SITE.buffer(10.5)).difference(SITE)
for g in geoms(_side, .6):
    m_ = 'paver'; t = TX[m_][1]; g = g.segmentize(2.0).simplify(.02); g = g if g.geom_type == 'Polygon' else None
    if g is None: continue
    b0 = g.bounds
    for x0 in np.arange(b0[0], b0[2], 3.):                # 3 raw 격자로 잘라 길 비탈을 따라가게
        for z0 in np.arange(b0[1], b0[3], 3.):
            for q in geoms(g.intersection(shapely.box(x0, z0, x0 + 3, z0 + 3)), .02):
                E_, T3 = earcut(q); h_ = OUT(np.array([p[0] for p in E_]), np.array([p[1] for p in E_])) - .07
                for a, b_, c in T3:
                    if (E_[b_][0] - E_[a][0]) * (E_[c][1] - E_[a][1]) - (E_[b_][1] - E_[a][1]) * (E_[c][0] - E_[a][0]) > 0: b_, c = c, b_
                    tri(m_, *[V3(E_[i], Y(h_[i])) for i in (a, b_, c)], [(X(E_[i][0]) / t[0], Z(E_[i][1]) / t[1]) for i in (a, b_, c)])
