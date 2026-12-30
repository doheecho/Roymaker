# 왕십리로 상가·주택 줄(build.py가 이어서 돌린다). s = 길에서 보아 왼쪽(북) → 오른쪽(남)
ROOFC = {}
def walls(k): Q = ST[k]; return [Wall(Q[0], Q[1]), Wall(Q[1], Q[2]), Wall(Q[2], Q[3]), Wall(Q[3], Q[0])]
def shell(k, nf, wm_, win=None, f1=3.7, fh=3.2, roof='groof', side=None, back=None, par=.7, bw=None):      # 몸통: 옆·뒤는 벽(뒤에는 창), 앞은 따로
    W4 = walls(k); y = Y(HB[k]); H = f1 + fh * (nf - 1); lv = [0] + [f1 + fh * i for i in range(nf)]
    for i, w in enumerate(W4):
        m = wm_ if i in (0,) else (back or wm_) if i == 2 else (side or wm_); w.face(m, 0, w.L, 0, y - 1.6, y + H + par)
        if i in (1, 2, 3) and bw and w.L > 4:
            for f in range(nf):
                n = max(1, int(w.L // (7 if i != 2 else 5)))
                for j in range(n): c = (j + .5) * w.L / n; w.pic(bw, c - 1.1, c + 1.1, .04, y + lv[f] + 1.0, y + lv[f] + 2.3)
        w.back(m, 0, w.L, -.2, y + H, y + H + par); w.top('paint', 0, w.L, -.22, .04, y + H + par, '#c9c6bf')
    a = [V3(p, y + H) for p in ST[k]]; quad(roof, *a[::1]) if np.cross(np.subtract(a[1], a[0]), np.subtract(a[2], a[0]))[1] > 0 else quad(roof, *a[::-1]); return W4, y, H, lv
def top_(k, y, H, box_=True, tank='#3f7fc4', seed=0):     # 옥상 계단실·물탱크·실외기
    Q = np.array(ST[k]); c = Q.mean(0); u = (Q[1] - Q[0]) / dist(Q[0], Q[1]); f = Fr(*c, -atan2(u[1], u[0])); r = random.Random(seed + len(k)); box_ and box3('conc', f, -1.8, 1.2, -1.6, 1.2, y + H, y + H + 2.4); p = f(2.8, 0, 0); tank and cyl('paint', p[0], p[2], y + H, y + H + 1.5, .8, n=10, col=tank); [box3('paint', f, 2 + i * 1.1, 2.8 + i * 1.1, 1.5, 1.9, y + H, y + H + .75, '#dfe1e1') for i in range(2)]
def shop(w, s0, s1, y, m, h=2.75, n=1, d=.18): w.pic(m, s0, s1, .03, y, y + h, n); w.box('paint', s0, s1, 0, .5, y + h, y + h + .1, '#8a8d8e', 'frltb')
def awn(w, s0, s1, y, d, col, h=.7):                      # 천막 차양
    q = [w.P(s0, d, y), w.P(s1, d, y), w.P(s1, .02, y + h), w.P(s0, .02, y + h)]; quad('paint', *q, None, col); quad('paint', *q[::-1], None, '#8a8a88'); quad('paint', w.P(s0, d, y - .22), w.P(s1, d, y - .22), w.P(s1, d, y), w.P(s0, d, y), None, col)
def bd(w, k, s0, s1, y0, y1, o=.22, fit=True, back='#d5d7d7'):      # 간판 상자 + 간판
    if fit: v = btex.b.SIGNS[k]; h = min(y1 - y0, (s1 - s0) * v[1] / v[0]); b = h * v[0] / v[1]; c, m = (s0 + s1) / 2, (y0 + y1) / 2; s0, s1, y0, y1 = c - b / 2, c + b / 2, m - h / 2, m + h / 2
    btex.b.SIGNS[k][2] and w.box('paint', s0 - .03, s1 + .03, 0, o - .02, y0 - .03, y1 + .03, back, 'frltb'); w.sg(k, s0, s1, o, y0, y1, False)
def proj(w, k, s, y0, h, o=.25, col='#d5d7d7'):           # 튀어나온 세로 간판(양면)
    v = btex.b.SIGNS[k]; b = h * v[0] / v[1]; w.box('paint', s - .09, s + .09, o, o + b, y0, y0 + h, col, 'frltbk'); p, q = w.P(s - .11, o, 0), w.P(s - .11, o + b, 0); sign(k, (p[0], p[2]), (q[0], q[2]), y0, y0 + h, 0); p, q = w.P(s + .11, o + b, 0), w.P(s + .11, o, 0); sign(k, (p[0], p[2]), (q[0], q[2]), y0, y0 + h, 0)
def rows(w, m, lv, y, fs, s0, s1, n=1, a=0, b=None, o=.05): [w.pic(m, s0, s1, o, y + lv[f] + a, y + (lv[f + 1] if b is None else lv[f] + b), n) for f in fs]
# B0 흰 타일 2층
PART[0] = '오거리 흰 타일 건물'; W4, y, H, lv = shell('b0', 2, 'tilew', roof='groofc', bw='w_tile'); w = W4[0]; rows(w, 'w_tile', lv, y, [1], .3, w.L - .3); shop(w, .5, w.L - .5, y, 'sf_grey'); v = W4[3]; rows(v, 'w_tile', lv, y, [1], .4, v.L - .4, 1); shop(v, .6, v.L - .6, y, 'sf_grey'); top_('b0', y, H, False)
# B1 솔바이올린(3층, 연두 창틀·짙은 초록 띠)
PART[0] = '솔바이올린 건물'; W4, y, H, lv = shell('sol', 3, 'greyb', bw='w_gry', back='redb'); w = W4[0]; L = w.L; rows(w, 'w_lime', lv, y, [1, 2], 1.2, L - 1.2, 2, .75, 2.75); [w.box('redb', a, b, 0, .3, y - 1, y + H + .1, None, 'frlt') for a, b in ((0, .95), (L - .95, L))]; w.box('paint', 0, L, 0, .36, y + H - .1, y + H + .95, '#1f4a30', 'frltb')
for a, b, m in ((1.0, 4.0, 'sf_blu'), (4.1, 6.6, 'sf_red'), (6.7, 8.4, 'sf_blk'), (8.5, L - 1, 'sf_sol')): shop(w, a, b, y, m)
bd(w, 'solv', 1.2, L - 1.2, y + H + .02, y + H + .85, .42); bd(w, 'hp', 1.0, 4.0, y + 2.85, y + 3.5); bd(w, 'lotto', 4.1, 6.6, y + 2.85, y + 3.5); bd(w, 'hak', 6.7, 8.45, y + 2.85, y + 3.5); bd(w, 'printit', 8.5, L - 1.0, y + 2.85, y + 3.5); bd(w, 'artei', 1.4, 5.0, y + lv[1] + 1.1, y + lv[1] + 2.6, .16); bd(w, 'open24', L - 2.6, L - 1.2, y + 2.1, y + 2.6, .12); proj(w, 'hakv', 8.45, y + 3.7, 2.4); top_('sol', y, H)
# B2 파인만학원(5층, 회색 판 + 파란 띠창, 뒤는 붉은 벽돌)
PART[0] = '파인만학원'; W4, y, H, lv = shell('fine', 5, 'alu', f1=4.0, back='redb', bw='w_red', roof='groof')
for i, w in enumerate((W4[0], W4[3], W4[1])):
    L = w.L; w.face('gran', 0, L, .03, y - 1.2, y + 3.95); rows(w, 'w_blue', lv, y, [1, 2, 3, 4], .5, L - .5, max(1, round(L / 7)), .85, 2.55, .06); [w.box('paint', .3, L - .3, 0, .12, y + lv[f] + .72, y + lv[f] + .85, '#2a62b4', 'frltb') for f in (1, 2, 3, 4)]
w = W4[0]; L = w.L; shop(w, .8, 5.4, y, 'sf_blk', 3.0); w.pic('shutter', 6.0, 9.4, .05, y, y + 2.9, 3); shop(w, 10.0, 15.0, y, 'sf_grey', 3.0); shop(w, 15.6, L - .8, y, 'sf_blk', 3.0); bd(w, 'feinh', .8, L / 2 - .2, y + 3.12, y + 3.95); bd(w, 'feinm', L / 2 + .2, L - .8, y + 3.12, y + 3.95); bd(w, 'fein', L * .2, L * .8, y + H - .55, y + H + 1.1, .3); v = W4[3]; bd(v, 'feinw', .6, v.L - .6, y + lv[4] - .75, y + lv[4] + .5, .2); v = W4[1]; bd(v, 'fein', 1.5, v.L - 1.5, y + H - .75, y + H + .7, .2); top_('fine', y, H, True, None)
# 전주식당(하늘색 골판 움막)
PART[0] = '전주식당'; W4, y, H, lv = shell('jeon', 1, 'corr', f1=2.9, roof='blroof', par=.12); w = W4[0]; shop(w, .5, w.L - .4, y, 'sf_wood', 2.2); bd(w, 'jeon', .4, w.L - .4, y + 2.25, y + 3.05, .18); v = W4[3]; bd(v, 'jeonb', .5, 2.6, y + 1.0, y + 2.6, .1)
# B3 쾌한의원(짙은 유리 5층 + 남쪽 회색 타일 탑)
PART[0] = '쾌한의원 건물'; W4, y, H, lv = shell('kwae', 5, 'gtile', bw='w_gry', roof='groofc'); w = W4[0]; L = w.L; c = L * .7; rows(w, 'w_dark', lv, y, [1, 2, 3, 4], .3, c, 2); w.box('paint', .1, c + .2, 0, .5, y + H, y + H + .5, '#2b2420', 'frltb'); rows(w, 'w_gry', lv, y, [1, 2, 3, 4], c + .5, L - .4, 1); v = W4[1]; v.box('gtile', 0, 5.2, -4.2, .02, y + H, y + H + 3.4, None, 'frltk'); v.pic('w_gry', .8, 4.4, .05, y + H + .4, y + H + 2.9)
for a, b, m in ((.4, 4.2, 'sf_wood'), (4.4, c, 'sf_wh'), (c + .4, L - .4, 'sf_blk')): shop(w, a, b, y, m)
awn(w, .4, 4.2, y + 2.7, 1.2, '#6b2f2a'); bd(w, 'osorok', .5, 4.1, y + 3.45, y + 4.2, .2); bd(w, 'hermo', 4.5, c, y + 2.88, y + 3.6); bd(w, 'diu', .7, c - .6, y + lv[2] - .45, y + lv[2] + .45); bd(w, 'chuna', c + .4, L - .3, y + lv[3], y + lv[3] + 2, .2); bd(w, 'kwae', .6, c - .3, y + lv[4] - .55, y + lv[4] + .55); top_('kwae', y, H, False)
# B4 GACHA SHOP · QANTO(1층)
PART[0] = 'GACHA SHOP · QANTO'; W4, y, H, lv = shell('gacha', 1, 'w_' and 'tilew', f1=3.6, roof='groofc', par=.5); w = W4[0]; L = w.L; shop(w, .4, L * .62, y, 'sf_wh', 2.7, 2); w.box('seam', L * .65, L, 0, .1, y - .6, y + 4.1, None, 'frltb'); shop(w, L * .68, L - .3, y, 'sf_blk', 2.6, 1); w.pic('sf_blk', L * .68, L - .3, .14, y, y + 2.6); bd(w, 'gacha', .4, L * .62, y + 2.85, y + 3.95); bd(w, 'qanto', L * .68, L - .3, y + 2.8, y + 3.8, .24)
# B5 뒤쪽 베이지 2층 집
PART[0] = '뒤쪽 집'; W4, y, H, lv = shell('beige', 2, 'beigew', bw='w_beige', roof='groof'); rows(W4[0], 'w_beige', lv, y, [0, 1], .8, W4[0].L - .8, 2, .6, 3.0); top_('beige', y, H, False, '#d9b43a')
# B6 라임 LED조명
PART[0] = '라임 LED조명 인테리어'; W4, y, H, lv = shell('lime', 2, 'cpanel', bw='w_wht', roof='groofc'); w = W4[0]; L = w.L; rows(w, 'w_wht', lv, y, [1], .3, L - .3, 2, .5, 3.1); shop(w, .4, L - .4, y, 'sf_blu', 2.6, 2); bd(w, 'lime', .2, L - .2, y + 2.72, y + 4.15, .28); top_('lime', y, H, False, None)
# B7 보금사 · PRINT CAFE
PART[0] = '보금사 · PRINT CAFE'; W4, y, H, lv = shell('print', 2, 'cpanel', bw='w_wht', roof='blroof'); w = W4[0]; L = w.L; w.box('paint', 0, L, 0, .12, y + 3.6, y + H + .3, '#2468b8', 'frltb'); rows(w, 'w_blue', lv, y, [1], 1, L - 1, 1, .9, 2.4, .15); shop(w, .4, L * .42, y, 'sf_grey', 2.6); shop(w, L * .45, L - .4, y, 'sf_blu', 2.6); bd(w, 'bogeum', .4, L * .42, y + 2.75, y + 3.6); bd(w, 'pcafe', L * .45, L - .4, y + 2.75, y + 3.6)
# B7b 검은 골판 + 노란 테
PART[0] = '검은 골판 집'; W4, y, H, lv = shell('black', 2, 'seam', roof='groofc'); w = W4[0]; L = w.L; shop(w, .6, L - .6, y, 'sf_blk', 2.6); w.pic('w_dark', 1.2, L - 1.2, .08, y + 4.2, y + 6.0); [w.box('paint', *t, '#e3b92e', 'frltb') for t in ((.1, .4, 0, .2, y, y + H + .5), (L - .4, L - .1, 0, .2, y, y + H + .5), (.1, L - .1, 0, .2, y + H + .2, y + H + .5), (.1, L - .1, 0, .2, y + 2.95, y + 3.2))]
# B8 갈색 벽돌 4층
PART[0] = '화실 숨 · 스쿨룩스 건물'; W4, y, H, lv = shell('soom', 4, 'brnb', bw='w_brn', roof='groof'); w = W4[0]; L = w.L; rows(w, 'w_brn', lv, y, [1, 2, 3], .6, L - .6, 2); shop(w, .5, L * .58, y, 'sf_blu', 2.7, 2); shop(w, L * .61, L - .5, y, 'sf_blk', 2.7); bd(w, 'skool', .4, L * .59, y + 2.85, y + 3.85); bd(w, 'drawy', L * .61, L - .4, y + 2.85, y + 3.7); bd(w, 'soom', 1.0, L - 1, y + lv[2] - .35, y + lv[2] + .5, .12); bd(w, 'hwasil', 1.6, L - 1.6, y + lv[3] - .4, y + lv[3] + .5); top_('soom', y, H)
# B9 284스테이(회색 4층 + 붉은 벽돌 계단탑)
PART[0] = '284스테이 건물'; W4, y, H, lv = shell('s284', 4, 'greyb', bw='w_gry', roof='groof'); w = W4[0]; L = w.L; w.box('redb', L - 3.0, L, -2.5, .25, y - 1, y + H + 2.6, None, 'frltk'); [w.pic('w_red', L - 2.4, L - .6, .29, y + lv[f] + .8, y + lv[f] + 2.4) for f in (1, 2, 3)]; rows(w, 'w_gry', lv, y, [1, 2, 3], .4, L - 3.2, 2); shop(w, .4, L * .4, y, 'sf_blk', 2.7); shop(w, L * .42, L - 3.2, y, 'sf_wood', 2.7); w.pic('sf_grey', L - 2.5, L - .5, .3, y, y + 2.4, .5); awn(w, L * .42, L - 3.2, y + 2.68, 1.0, '#8f2f24'); bd(w, 'root', .4, L * .4, y + 2.85, y + 3.7); bd(w, 'iro', L * .42, L - 3.2, y + 3.45, y + 4.3); bd(w, 'izaka', L * .42, L * .42 + 2.2, y + 4.45, y + 5.6, .18); bd(w, 'stay', .8, L - 3.6, y + lv[3] - .4, y + lv[3] + .6); proj(w, 'stayv', .2, y + 4.4, 3.2); top_('s284', y, H, False)
# B10 분홍 2층 긴 건물
PART[0] = '치킨팩토리 · CU 줄'; W4, y, H, lv = shell('pink', 2, 'pinkw', bw='w_pink', roof='groof'); w = W4[0]; L = w.L; rows(w, 'w_pink', lv, y, [1], .3, L - .3, 4); c = [0, L * .19, L * .43, L * .58, L * .73, L]
for i, (k, m) in enumerate((('happy', 'sf_wh'), ('chick', 'sf_wood'), ('calli', 'sf_grey'), ('angel', 'sf_wh'), ('cu', 'sf_pur'))): shop(w, c[i] + .2, c[i + 1] - .2, y, m, 2.65); bd(w, k, c[i] + .2, c[i + 1] - .2, y + (3.35 if k == 'chick' else 2.8), y + (4.4 if k == 'chick' else 3.7))
awn(w, c[1] + .1, c[2] - .1, y + 2.55, 1.3, '#1f56a8'); w.box('paint', c[4], L, 0, .16, y + 2.72, y + 3.78, '#6a3a96', 'frltb'); top_('pink', y, H, False, '#3f7fc4'); Q = np.array(ST['pink'])
# B11 한양동물메디컬센터 3층 + 뒤 파란 지붕
PART[0] = '한양동물메디컬센터'; W4, y, H, lv = shell('vet', 3, 'cpanel', f1=4.0, fh=3.4, bw='w_conc', roof='groofc'); w = W4[0]; L = w.L; [(rows(v, 'w_dark', lv, y, [1, 2], .8, v.L - .8, round(v.L / 5), .7, 2.6), v.box('paint', .6, v.L - .6, 0, .16, y + lv[f] + .5, y + lv[f] + .66, '#3a3f43', 'frltb')) for v in (w, W4[1]) for f in (1, 2)]; shop(w, .6, L - .6, y, 'sf_grey', 3.0, 3); bd(w, 'vet', .8, L - .8, y + H - .5, y + H + .7, .14); bd(w, 'vete', 1.2, L - 1.2, y + 3.2, y + 3.95, .14); v = W4[1]; bd(v, 'vet', .8, v.L - .8, y + H - .5, y + H + .7, .14); proj(w, 'vetv', .3, y + 4.2, 4.6)
f = Fr(1775, -903, radians(-42)); y2 = YG(1775, -903); box3('corr', f, -4.2, 4.2, -2.6, 2.6, y2 - .4, y2 + 2.8); q = [f(-4.6, 3, y2 + 2.8), f(4.6, 3, y2 + 2.8), f(4.6, 0, y2 + 4), f(-4.6, 0, y2 + 4), f(4.6, -3, y2 + 2.8), f(-4.6, -3, y2 + 2.8)]; quad('blroof', q[0], q[1], q[2], q[3]); quad('blroof', q[4], q[5], q[3], q[2]); [tri('corr', *t, ((0, 0), (1, 0), (.5, 1))) for t in ((f(4.2, 2.6, y2 + 2.8), f(4.2, -2.6, y2 + 2.8), f(4.2, 0, y2 + 3.9)), (f(-4.2, -2.6, y2 + 2.8), f(-4.2, 2.6, y2 + 2.8), f(-4.2, 0, y2 + 3.9)))]
save(os.path.join(OUTD, 'shops.glb'), 'WangsimniroShops'); G.clear()
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'WangsimniroSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))
