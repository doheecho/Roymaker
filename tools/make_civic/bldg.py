# 건물들. 층수·창 배치는 거리뷰 사진, 자리는 스카이뷰 윤곽. 높이 단위는 모델 m(실제와 같음)
# ══ 성동구청 본관 ══
PART[0] = '성동구청'; y = FL['tower']; yb = y - 1.2; PH = 17.4; TH = 57.0; NH = 49.5; FH = 3.95
SW, NW, NE, SE = [np.array(D(*p)) for p in ((1382.5, 724.6), (1390, 666.8), (1496, 680), (1490, 735))]      # 유리 탑 아래쪽 모서리(서쪽 면은 위로 갈수록 휘어 들어간다)
wv = (NE - NW) / np.hypot(*(NE - NW)); lean = lambda h: 4.6 * S * max(0, (h - PH) / (TH - PH)) ** 1.9
def sweep(sw, nw, ne, se, y0, y1, m, faces, ln, step=FH):   # 층마다 잘라 휘는 서쪽 면
    n = round((y1 - y0) / step); H_ = np.linspace(y0, y1, n + 1); t = TX[m][1]
    for i in range(n):
        a, b = H_[i], H_[i + 1]; A, B = ln(a), ln(b); v = ((n - i) , (n - i - 1)); lw = dist(sw, nw) / S
        if 'w' in faces: quad(m, V3(nw + wv * A, y + a), V3(sw + wv * A, y + a), V3(sw + wv * B, y + b), V3(nw + wv * B, y + b), ((0, v[0]), (lw / t[0], v[0]), (lw / t[0], v[1]), (0, v[1])))
        for f, w0, e0, sg in (('s', sw, se, 1), ('n', nw, ne, -1)):
            if f not in faces: continue
            L_ = dist(w0, e0) / S; ua, ub = A / S / t[0], B / S / t[0]; ue = L_ / t[0]; q = [V3(w0 + wv * A, y + a), V3(e0, y + a), V3(e0, y + b), V3(w0 + wv * B, y + b)]; u = ((ua, v[0]), (ue, v[0]), (ue, v[1]), (ub, v[1])); oriented(m, q, (0, 0, sg), u)
sweep(SW, NW, NE, SE, PH, TH, 'cw', 'wsn', lean); Lt = lean(TH); cap(Polygon([SW + wv * Lt, NW + wv * Lt, NE, SE]), y + TH - .9, 'grnrf')
S_ = Wall(SW, SE); E_ = Wall(SE, NE); E_ = E_ if E_.n[0] > 0 else Wall(NE, SE); W0 = Wall(NW, SW)
for i in range(11):                                       # 흰 모서리 살(남서·북서)
    a, b = PH + (TH - PH) * i / 11, PH + (TH - PH) * (i + 1) / 11
    for c in (SW, NW): bar('paint', V3(c + wv * lean(a), y + a), V3(c + wv * lean(b), y + b), .34, '#dfe3e2')
off = Lt / S; S_.box('louvg', off, S_.L, -.05, .08, y + TH - 4.3, y + TH - 2.4, None, 'ft'); S_.box('gstl', off, S_.L, -.4, .1, y + TH - .2, y + TH + .25, None, 'frltk')
lab(S_, 'gu_s', S_.L * .52, y + TH - 4.5, 2.2, .22); S_.sg('lg_gs', S_.L * .52 - 8.2, S_.L * .52 - 5.8, .22, y + TH - 4.6, y + TH - 2.2, False)
for i in range(9): yy = y + PH + FH * (i + 1) - .3; S_.box('paint', S_.L - 8.2, S_.L + .3, .1, 1.0, yy, yy + .1, '#cfd5d5', 'frltb'); [S_.box('paint', s, s + .08, .1, 1.0, yy - .3, yy, '#aab2b3', 'frlb') for s in (S_.L - 8.0, S_.L - 4, S_.L - .2)]
for s, h in ((6, 5), (10, 8), (13, 3), (17, 6), (21, 2), (24, 7), (9, 2), (27, 4)): S_.box('paint', s, s + 1.4, .05, .3, y + PH + FH * h + 1.5, y + PH + FH * h + 1.62, '#2f4c50', 'fltb')      # 열린 창
CORE = P_((1464, 676), (1497, 680), (1491, 736), (1486, 735), (1488, 712), (1460, 708)); prism(CORE, y - 1, y + TH + 2.4, 'gst', 'grnrf', .5)
E1 = Wall(D(1491.2, 736), D(1497.2, 680)); [wins(E1, 'w_sq', 1.6, 14, 2, y + PH + FH * i + 1.0, y + PH + FH * i + 2.4, 1.1) for i in range(1, 10)]
cyl('paint', *V3(D(1478, 694), 0)[::2], y + TH + 2.4, y + TH + 6, .08, n=5, col='#d5d8d8')
# 북쪽 낮은 유리동
n0, n1_, n2, n3 = [np.array(D(*p)) for p in ((1412, 670), (1412, 647), (1498, 658), (1496, 680))]; TN = prism(Polygon([n0, n1_, n2, n3]), y + 8, y + NH, 'cw', 'whtrf', 1.1, parm='gstl'); w = side(TN, 'n'); lab(w, 'gu_n', w.L * .5, y + NH - 2.9, 2.0, .16); w.sg('lg_gn', w.L * .5 - 7.4, w.L * .5 - 5.2, .16, y + NH - 3.0, y + NH - .8, False); w = side(TN, 'e'); w.face('gst', 0, w.L, .06, y + 8, y + NH)
# 저층부(화강석 벽 + 어두운 유리)
POD = P_((1390, 645), (1413, 647), (1412, 665), (1496, 676), (1490, 735), (1382.5, 726)); PW = prism(POD, yb, y + PH, None, 'gran1', 0)
w = Wall(D(1390, 645), D(1382.5, 726)); w = w if w.n[0] < 0 else Wall(D(1382.5, 726), D(1390, 645)); L = w.L; c = 6.4      # 서쪽 면: 왼쪽(북) 화강석 벽과 현관, 오른쪽 위 화강석 띠·아래 유리
w.face('gst', 0, 13, 0, yb, y + PH); w.face('gst', 13, L, 0, y + 11.4, y + PH); w.face('cwg', 13, L, -.9, yb, y + 11.4); w.bot('gst', 13, L, -.9, 0, y + 11.4); w.rt('gst', 13, -.9, 0, yb, y + 11.4)
w.box('gstl', 13.2, L, 0, .35, y + 11.1, y + 11.5, None, 'frltb'); lab(w, 'gu_w', c + 1.6, y + 12.6, 1.35); w.sg('lg_gw', c - 4.0, c - 2.0, .06, y + 12.3, y + 14.3, False); lab(w, 'live', c + 3.0, y + 14.9, 1.7); lab(w, 'book', c + .4, y + 8.2, 1.9); w.sg('lg_book', c + 4.3, c + 5.8, .06, y + 8.5, y + 10.0, False)
w.pic('w_store', c - 4.6, c + 4.6, .06, y, y + 3.7, 2); w.box('paint', c - 5.4, c + 5.6, 0, 3.4, y + 4.0, y + 4.35, '#c5cbcc', 'frltb'); [w.box('gstl', s, s + .5, 2.6, 3.1, yb, y + 4, None, 'frl') for s in (c - 5.0, c + 4.7)]; w.sg('bill', 14.2, L - 1.0, .1, y + 12.1, y + 16.9, False); w.box('paint', 14.0, L - .8, 0, .06, y + 11.9, y + 17.1, '#dcdfdd', 'frltb')
w.box('paint', 12.2, 12.9, .05, .1, y + .6, y + 3.2, '#2f7a4a', 'f'); BAY = (9.2, 12.8); nw_ = Wall(D(1390, 667), D(1384, 700)); nw_ = nw_ if nw_.n[0] < 0 else Wall(D(1384, 700), D(1390, 667))
nw_.box('paint', .3, 5.0, -.2, .28, y + PH, y + PH + 6.6, '#24302f', 'frltb'); pc = nw_.P(2.6, .7, 0); cyl('gstl', pc[0], pc[2], y + PH, y + PH + 6.4, .55, n=10); nw_.box('gst', .1, 5.2, -.2, .9, y + PH + 6.4, y + PH + 7.0, None, 'frltb')      # 5층 테라스 뚫린 자리와 기둥
w = Wall(D(1382.5, 726), D(1490, 735)); L = w.L; w.face('cwg', 0, L - 5, -.6, yb, y + PH); w.face('gst', L - 5, L, 0, yb, y + PH); w.lt('gst', L - 5, -.6, 0, yb, y + PH); w.box('gst', 0, 1.6, -.9, .02, yb, y + PH, None, 'frltk')      # 남쪽 면
b0, b1 = 2.0, L * .73; q = lambda s, o, h: w.P(s, o, y + h); quad('cwd', q(b0, .3, 8.6), q(b1, .3, 8.6), q(b1, 1.9, 17.8), q(b0, 1.9, 17.8), ((0, 3), ((b1 - b0) / 6, 3), ((b1 - b0) / 6, 0), (0, 0)))      # 앞으로 기운 유리 상자
[quad(m_, *z) for m_, z in (('cwd', [q(b1, .3, 8.6), q(b1, -.6, 8.6), q(b1, -.6, 17.8), q(b1, 1.9, 17.8)]), ('cwd', [q(b0, -.6, 8.6), q(b0, .3, 8.6), q(b0, 1.9, 17.8), q(b0, -.6, 17.8)]), ('gstl', [q(b0, 1.9, 17.8), q(b1, 1.9, 17.8), q(b1, -.6, 17.8), q(b0, -.6, 17.8)]), ('gstl', [q(b0, -.6, 8.6), q(b1, -.6, 8.6), q(b1, .3, 8.6), q(b0, .3, 8.6)]))]
w.box('gstl', b0 - .1, b1 + .1, .1, .5, y + 8.3, y + 8.75, None, 'frltb'); lab(w, 'edu9', b0 + (b1 - b0) * .6, y + 8.9, 1.5, .72); w.sg('lg_edu9', b0 + (b1 - b0) * .6 - 7.3, b0 + (b1 - b0) * .6 - 5.8, .72, y + 8.9, y + 10.4, False); w.sg('ban1', 3.0, 11.6, -.4, y + 5.0, y + 7.3, False)
e = L * .56; w.box('paint', e - 3.6, e + 3.8, -.6, 3.0, y + 3.7, y + 4.0, '#c9cfcf', 'frltb'); w.pic('w_store', e - 3.0, e + 3.2, -.5, y, y + 3.5, 2); [w.box('gstl', s, s + .45, 2.3, 2.8, yb, y + 3.7, None, 'frl') for s in (e - 3.4, e + 3.2)]
AT = prism(FP['atr'], yb, y + 15.6, 'cwd', 'solar', .5, parm='gstl'); w = side(AT, 'n'); w.box('gst', 0, 1.2, 0, .5, yb, y + 15.6, None, 'frlt')
# ══ 구청 별관(무지개도서관) ══
PART[0] = '구청 별관·무지개도서관'; y = FL['annex']; yb = y - 1.6; AH, AH2 = 13.6, 17.4; ANN = FP['annex']; AW = prism(ANN, yb, y + AH, 'gst', 'greenrf', 1.0)
nb = P_((1498, 602), (1566, 602), (1560, 684), (1497, 676)); NB = prism(nb.buffer(-1.2, join_style=2), y + AH, y + AH2, 'gst', 'conc', .8); prism(FP['annst'], yb, y + 22, 'gst', 'conc', .6)
v = side(prism(FP['annst'], y + 21.9, y + 22, None, None, 0), 'n'); v.pic('w_slot', v.L * .42, v.L * .62, .06, y + 1.5, y + 20.4); prism(P_((1540, 690), (1563, 692), (1561, 715), (1538, 713)).intersection(ANN.buffer(2.2)), yb, y + 20.2, 'gst', 'grnrf', .5)
def eastrow(w, s0, s1, n):                                # 동쪽·북쪽 면: 1층 띠창+환기 석축, 2·3층 네모창
    for i in range(n):
        a = s0 + (s1 - s0) * i / n; b = s0 + (s1 - s0) * (i + 1) / n; w.pic('w_store', a + .5, b - .5, .05, y + 1.5, y + 4.0, max(1, round((b - a) / 5))); w.box('gstl', a + .2, b - .2, 0, .75, y + 4.5, y + 4.75, None, 'frltb'); w.box('gst', a + .3, b - .3, 0, .9, yb - 1.5, y + 1.2, None, 'frlt'); w.face('louvg', a + .5, b - .5, .93, y - .4, y + .95)
for w in sorted([w for w in AW if w.n[0] > .8 and w.L > 4], key=lambda w: w.a[1]): k = max(1, round(w.L / 8)); eastrow(w, .4, w.L - .4, k); [wins(w, 'w_sq', .6, w.L - .6, round(w.L / 4.2), y + h, y + h + 2.0, 2.0) for h in (6.2, 9.9)]
w = side(AW, 'n'); eastrow(w, .4, w.L - 9, 2); [wins(w, 'w_sq', .8, w.L - 9, 3, y + h, y + h + 2.0, 2.4) for h in (6.2, 9.9)]
for w in [w for w in AW if w.n[0] < -.8 and w.L > 8]: w.pic('w_store', 1.0, w.L - 1, .05, y + .6, y + 3.4, round(w.L / 6)); w.face('cwg', 1.6, w.L - 1.6, .05, y + 4.2, y + 9.8); [wins(w, 'w_rib', 1.6, w.L - 1.6, round(w.L / 5), y + 11, y + 12.6, 3.6)]
w = side(AW, 's'); [wins(w, 'w_sq', 1, w.L - 1, 3, y + h, y + h + 1.8, 1.8) for h in (6.2, 9.9)]; w.box('paint', w.L * .3, w.L * .7, 0, 3.2, y + 4.1, y + 4.5, '#b9bdbd', 'frltb'); w.pic('w_store', w.L * .34, w.L * .66, .06, y, y + 3.4, 2); lab(w, 'lib', w.L * .5, y + 4.9, .85, .08)
G2 = P_((1493, 692), (1560, 694), (1552, 796), (1475, 787))      # 옥상정원 둘레 뼈대 난간
C = [np.array(p) for p in list(G2.exterior.coords)[:-1]]
for a, b in zip(C, C[1:] + C[:1]):
    n = max(2, round(dist(a, b) / S / 6.4)); bar('gst', V3(a, y + 16.4), V3(b, y + 16.4), .95); [bar('gst', V3(a + (b - a) * i / n, y + AH), V3(a + (b - a) * i / n, y + 16.4), .8) for i in range(n)]
a, b = np.array(D(1474, 784)), np.array(D(1549, 793)); w = Wall(a, b); quad('solar', w.P(0, .8, y + 16.9), w.P(w.L, .8, y + 16.9), w.P(w.L, -1.7, y + 17.8), w.P(0, -1.7, y + 17.8)); w.box('gstl', 0, w.L, -1.7, .8, y + 16.6, y + 16.88, None, 'frltbk')
for px, py in ((1511, 728), (1528, 735), (1505, 760), (1535, 770), (1520, 712), (1512, 778)): blob(*V3(D(px, py), y + AH + .7), .9, .7, .9, R0.choice(GREENS))
gx, _, gz = V3(D(1516, 748), 0); cyl('gran1', gx, gz, y + AH, y + AH + .1, 3.4, n=16); cyl('paint', gx, gz, y + AH, y + AH + 2.6, .1, n=6, col='#6b5a49'); cyl('paint', gx, gz, y + AH + 2.6, y + AH + 3.5, 1.9, .05, 8, '#8d9a9c')
for i in range(4): p = V3(D(1532, 648 + i * 10), 0); cyl('paint', p[0], p[2], y + AH2, y + AH2 + 1.5, 1.35, n=12, col='#d3d7d8'); cyl('paint', p[0], p[2], y + AH2 + 1.5, y + AH2 + 1.55, 1.0, n=12, col='#3a3f42')
br = Wall(D(1476, 788), D(1474, 822)); br.box('gst', 0, br.L, -1.1, 1.1, y + 7.2, y + 10.6, None, 'fktb'); br.face('cwd', .5, br.L - .5, 1.13, y + 7.8, y + 10.1); br.back('cwd', .5, br.L - .5, -1.13, y + 7.8, y + 10.1)      # 구의회로 건너는 다리
# ══ 성동구의회(반타원) + 긴 날개 ══
PART[0] = '성동구의회'; y = FL['council']; yb = y - 1.6; CH = 17.6; prism(FP['council'], yb, y + CH, 'gst', 'greenrf', .7, .45); cv = [D(*p) for p in ((1404, 852), (1409, 868), (1418, 880), (1430, 891), (1443, 900), (1443, 884))]
C2 = Polygon(cv).difference(FP['council']).buffer(0); prism(_big(C2), yb, y + 12.4, 'gst', 'conc', .6)
sw_ = Wall(D(1408, 866), D(1413, 873)); sw_.pic('w_slot', .4, sw_.L - .4, .5, y + 1, y + 13.6); sw_.box('gst', -.6, .3, -.5, 1.1, yb, y + 15.2, None, 'frltk')      # 세로 유리 틈
ww = Wall(D(1402.6, 846), D(1404.4, 856)); ww = ww if ww.n[0] < 0 else Wall(D(1404.4, 856), D(1402.6, 846)); lab(ww, 'coue', ww.L / 2, y + 7.2, .7, .55); ww.pic('w_store', -.4, ww.L + .4, .55, y, y + 3.0, 1)
WG = FP['wing']; WW = prism(WG, yb, y + 9.6, 'gst', 'greenrf', .7); T1_ = P_((1476, 820), (1489, 821), (1486, 843), (1473, 842)); T1W = prism(T1_, yb, y + 18.4, 'gst', 'greenrf', .5); T2_ = FP['wing'].intersection(P_((1481, 864), (1501, 864), (1498, 890), (1479, 889))); T2W = prism(T2_, yb, y + 14.6, 'gst', 'grnrf', .5)
w = side(T1W, 'e'); [w.pic('w_sq', 1.0, 2.4, .05, y + h, y + h + 1.3) for h in (4.6, 8.4, 12.0, 15.4)]; g_ = Wall(D(1482, 866), D(1485, 842)); g_.face('cwg', 0, g_.L, .3, yb, y + 13.6); g_.box('gst', -.4, g_.L + .4, -1.8, 1.4, y + 13.6, y + 15.2, None, 'frltbk')
w = side(T2W, 'e'); [w.pic('w_sq', s, s + .8, .05, y + h, y + h + 1.3) for h in (4.4, 7.8, 11.2) for s in (1.6, 6.2)]; w = side(WW, 'e'); wins(w, 'w_sq', 1, w.L - 1, 6, y + 5.2, y + 6.5, 1.1); wins(w, 'w_sq', 1, w.L - 1, 6, y + .8, y + 2.4, 1.1)
w = side(WW, 'w'); L = w.L; [w.pic('w_store', .8, L - .8, .05, y + h, y + h + 1.3, 5) for h in (4.0, 7.4)]; w.box('gst', 0, L, -.4, .02, y + 9.6, y + 12.6, None, 'ftk'); lab(w, 'cou', L * .56, y + 10.5, 1.25); w.sg('lg_cou', L * .56 - 5.1, L * .56 - 3.5, .06, y + 10.4, y + 12.0, False); w.pic('w_store', L * .35, L * .75, .06, y, y + 2.8, 3)
w = side(WW, 's'); wins(w, 'w_sq', 1, w.L - 1, 3, y + 5.2, y + 6.5, 1.2)
for px, py in ((1455, 905), (1470, 915), (1450, 930), (1462, 940), (1474, 935)): blob(*V3(D(px, py), y + 10.4), 1.2, .8, 1.2, R0.choice(['#4d7a45', '#6d9a43', '#b5566f']))
# ══ 구립왕십리어린이집 ══
PART[0] = '어린이집'; y = FL['kid']; yb = y - 1.8; KW = prism(FP['kid'], yb, y + 8.6, 'creamw' if 0 else 'wall', 'whtrf', .4); w = side(KW, 's'); [tri('wall', w.P(0, 0, y + 9.0), w.P(w.L, 0, y + 9.0), w.P(w.L * .52, 0, y + 11.6), ((0, 0), (2, 0), (1, 1)))]
r0, r1 = w.P(w.L * .52, .3, y + 11.7), w.P(w.L * .52, -6, y + 11.7)
for a in (w.P(-.2, .3, y + 8.95), w.P(w.L + .2, .3, y + 8.95)): bk = tuple(np.add(a, np.subtract(r1, r0))); oriented('whtrf', [a, r0, r1, bk], (0, 1, 0)); oriented('whtrf', [a, r0, r1, bk], (0, -1, 0))
wins(w, 'w_teal', 1, w.L - 1, 4, y + 4.8, y + 6.8, 1.5); w.pic('w_store', 1, w.L * .5, .05, y + .2, y + 2.6, 2); w.box('paint', 1, w.L * .5, 0, 1.2, y + 2.8, y + 3.0, '#6fae9c', 'frltb'); e = side(KW, 'e'); wins(e, 'w_teal', 1, e.L - 1, 2, y + 4.8, y + 6.6, 1.4)
f = Fr(*D(1487, 999), radians(-6)); yk = YG(*D(1487, 1001)); box3('wall', f, -5, 5, -1.8, 1.8, yk - .5, yk + 4.4); quad('paint', f(-3, 1.83, yk + 4.3), f(4.9, 1.83, yk + .9), f(4.9, 1.83, yk + 4.3), f(4.9, 1.83, yk + 4.3), None, '#b5cf74')
# ══ 시립성동청소년센터 ══
PART[0] = '시립성동청소년센터'; y = FL['youth']; yb = y - 2.4; YH = 18.6; YP_ = FP['youth']; w = Wall(D(1321, 968), D(1290, 1080)); L = w.L; NW2, NE2, SE2, SW2 = [np.array(D(*p)) for p in ((1342, 970), (1402, 983), (1390, 1085), (1290, 1080))]
YW = prism(YP_, yb, y + YH, None, 'greenrf', 0)
for v in YW:
    if v.n[0] > -.8 or v.L < 10: v.face('gst', 0, v.L, 0, yb, y + YH)
    v.box('signgr', 0, v.L, -.3, -.28, y + YH, y + YH + 1.3, None, 'fk')
w = side(YW, 'w'); L = w.L; r = [L * k for k in (.10, .30, .44, .58, .66, .80)]      # 서쪽 면: 기둥 세 칸 우묵한 현관 → 유리 벽 → 남쪽 계단탑
w.face('gst', 0, r[0], 0, yb, y + YH); w.face('gst', r[0], r[4], 0, y + 11.4, y + YH); w.face('gst', r[4], L, 0, yb, y + YH); w.box('gst', r[0], r[4], -3.4, -3.3, yb, y + 6.2, None, 'ft'); w.face('cwg', r[0], r[4], -3.4, y + 6.2, y + 11.4); w.bot('gstl', r[0], r[4], -3.4, 0, y + 11.4); w.rt('gst', r[0], -3.4, 0, yb, y + 11.4); w.lt('gst', r[4], -3.4, 0, yb, y + 11.4); w.top('brickg', r[0], r[4], -3.4, .1, y + .06)
[w.box('gst', s - .55, s + .55, -1.2, 0, yb, y + 11.4, None, 'frlk') for s in r[1:4]]; [w.face('louvg', L * a, L * b, .05, y + 15.4, y + 16.5) for a, b in ((.12, .25), (.31, .43), (.48, .6))]; lab(w, 'yo_w', L * .36, y + 12.2, 1.9); w.sg('lg_yow', L * .36 - 6.8, L * .36 - 4.8, .06, y + 12.4, y + 14.4, False)
w.face('cwg', r[4] + 1.2, r[5], .05, y + .4, y + 15.4); [w.pic('w_sq', L * .87, L * .87 + 1.3, .05, y + h, y + h + 1.3) for h in (4, 9, 13)]; w.pic('w_store', r[3] + .8, r[4] - .3, -3.2, y, y + 3.6, 1); w.sg('yo_p', r[2] + .8, r[2] + 3.9, -3.2, y + 1.2, y + 2.9, False)
fr = w.P(r[4] + .6, 1.4, 0); pv = Wall((fr[0] * S + OX - .1, fr[2] * S + OZ - 1), (fr[0] * S + OX - .1, fr[2] * S + OZ + 1)); pv = pv if pv.n @ w.n > 0 else Wall((fr[0] * S + OX - .1, fr[2] * S + OZ + 1), (fr[0] * S + OX - .1, fr[2] * S + OZ - 1)); pv.box('paint', 0, pv.L, -.2, 0, y - .3, y + 4.6, '#cf2f38', 'frltk'); pv.sg('yo_v', .2, pv.L - .2, .03, y + .8, y + 4.4)
ST = P_((1297, 1054), (1328, 1058), (1327, 1080), (1290, 1078)); SW3 = prism(ST.intersection(YP_.buffer(.3)), y + YH - .1, y + YH + 3.6, 'gst', 'whtrf', .5)
s2 = side(YW, 's'); [s2.box('cwb', a, b, .02, .12, y + 1, y + YH + 2.8, None, 'frlt') for a, b in ((.1, 1.1),)]; L = s2.L; lab(s2, 'yo_s', L * .72, y + 14.6, 1.8); s2.sg('lg_yos', L * .72 - 6.4, L * .72 - 4.5, .06, y + 14.8, y + 16.7, False); [s2.pic('w_store', L * a, L * b, .05, y + h, y + h + 2.0, 2) for h in (6.4, 10.2) for a, b in ((.52, .66), (.72, .92))]; [s2.pic('w_sq', L * a, L * a + .8, .05, y + h, y + h + 1.1) for a, h in ((.2, 12), (.34, 8), (.42, 14), (.24, 4))]
s2.box('paint', L * .64, L - .2, -.1, .12, yb, y + 4.4, '#33393a', 'f'); [s2.box('gst', L * k, L * k + 1.0, -.1, .3, yb, y + 4.6, None, 'frlt') for k in (.63, .81, .965)]      # 남동쪽 필로티
e = side(YW, 'e'); L = e.L; e.face('cwg', L * .24, L - .8, .06, y + 2.6, y + 13.6); wins(e, 'w_teal', L * .24, L - 1, 10, y + 14.6, y + 16.6, 1.5); e.box('paint', .3, L * .22, -.1, .1, yb, y + 4.4, '#33393a', 'f'); e.box('gst', L * .11, L * .11 + 1, 0, .3, yb, y + 4.6, None, 'frlt'); wins(e, 'w_store', L * .3, L - 1.5, 3, y - .4, y + 2.0, 5)
v = [q for q in YW if q.n[1] < -.8][0]; v = max([q for q in YW if q.n[1] < -.8], key=lambda q: q.L); wins(v, 'w_teal', 1, v.L - 1, 5, y + 14.4, y + 16.2, 1.5); v.face('cwg', v.L * .2, v.L * .8, .05, y + 4, y + 13)
PH_ = P_((1333, 1000), (1385, 1006), (1384, 1030), (1331, 1026)).buffer(-1); cap(PH_, y + YH + .06, 'court')
# ══ 성동광진교육지원청 ══
PART[0] = '성동광진교육지원청'; y = FL['edu']; yb = y - 1.6; EH_ = 20.6; EP = FP['edu']; EW = prism(EP, yb, y + EH_, 'gst', 'greenrf', 1.0); cap(P_((1386, 442), (1422, 444), (1417, 495), (1381, 492)), y + EH_ + .05, 'grnrf'); cap(P_((1461, 505), (1484, 508), (1478, 556), (1457, 554)), y + EH_ + .05, 'grnrf')
prism(P_((1372, 492), (1416, 497), (1411, 525), (1368, 521)), y + EH_, y + EH_ + 3.8, 'gst', 'conc', .6); prism(FP['edustair'], yb, y + EH_ - 3, 'gst', 'conc', .5); bw = Wall(D(1387, 408), D(1386, 440)); bw.box('gst', 0, bw.L, -.4, .4, yb, y + EH_ + 4.6, None, 'frltk')
for i in range(4): p = V3(D(1382 + i * 8, 506), 0); cyl('paint', p[0], p[2], y + EH_ + 3.8, y + EH_ + 5.2, 1.0, n=10, col='#d5d9da')
w = side(EW, 'w', 0); w2 = [q for q in EW if q.n[0] < -.8 and q.L > 5]; w = max(w2, key=lambda q: -q.a[1]); L = w.L
gy = [y + 3.8 + 3.0 * i for i in range(6)]; w.face('cwd', .6, L - .5, .06, y + 3.9, y + 17.6); [w.box('paint', .4, L - .4, .06, 1.0, h, h + .28, '#8f8d8a', 'frltb') for h in gy]; [w.box('paint', s, s + .3, .06, .95, y + 3.8, y + 18.9, '#9a9793', 'frl') for s in np.linspace(.4, L - .7, 9)]; w.face('louvg', .4, L - .4, .3, y + 2.6, y + 3.8); w.pic('w_store', 1, L - 1, .05, y + .5, y + 2.4, 6)
w.box('paint', -1.0, L + .6, -.5, 3.4, y + 20.0, y + 20.6, '#8d9191', 'frltb'); w.box('paint', -1.0, L + .6, 2.6, 3.4, y + 20.6, y + 20.9, '#777c7d', 'frltk'); w3 = min(w2, key=lambda q: -q.a[1]); lab(w, 'ed_w', L - 5.8, y + 18.9, .95, 1.06); w.sg('lg_ed', L - 13.6, L - 12.2, 1.06, y + 18.7, y + 20.0, False)
[w3.pic('w_sq', w3.L * .4, w3.L * .4 + 1.4, .05, y + h, y + h + 1.5) for h in (5, 9, 13, 17)]; w3.face('cwd', w3.L - 1.2, w3.L - .3, .06, y + 2, y + 20)
S4 = [q for q in EW if q.n[1] > .75 and q.L > 6]; S4.sort(key=lambda q: q.a[0])
for i, v in enumerate(S4): [wins(v, 'w_rib', .6, v.L - .4, max(1, round(v.L / 2.9)), y + h, y + h + 1.5, 2.5) for h in (4.6, 8.2, 11.8, 15.4)]; v.pic('w_store', .8, v.L - .8, .05, y + .6, y + 2.6, max(1, round(v.L / 5)))
v = S4[0]; lab(v, 'ed_s', v.L * .62, y + 17.7, 1.7, .1); v.box('paint', .6, 6.6, .05, .4, y + 10.4, y + 13.6, '#20242a', 'frltb'); v.sg('ed_led', .8, 6.4, .43, y + 10.6, y + 13.4, False)
GB = P_((1390, 545), (1414, 550), (1411, 561), (1388, 557)); prism(GB, yb, y + 14.6, 'cwd', 'conc', .4, parm='gstl'); cn = Wall(D(1387, 559), D(1412, 563)); cn.box('gstl', 0, cn.L, -.4, 3.0, y + 3.8, y + 4.2, None, 'frltb'); [cn.box('gstl', s, s + .5, 2.2, 2.7, yb, y + 3.8, None, 'frl') for s in (.4, cn.L - .9)]; cn.pic('w_store', .6, cn.L - .6, -.0, y, y + 3.4, 2)
E4 = [q for q in EW if q.n[0] > .8 and q.L > 6]
for v in E4: [wins(v, 'w_rib', .8, v.L - .8, round(v.L / 3), y + h, y + h + 1.5, 2.5) for h in (4.8, 8.6, 12.4, 16.2)]; v.pic('w_store', 1, v.L - 1, .05, y + .4, y + 2.8, round(v.L / 6))
v = max([q for q in EW if q.n[1] < -.8], key=lambda q: q.L); v.face('cwg', 2, v.L - 6, .06, y + 3.4, y + 14.2); wins(v, 'w_rib', 2, v.L - 5, 3, y + 16, y + 17.4, 3)
# ══ 서울성동경찰서 ══
PART[0] = '서울성동경찰서'; y = FL['police']; yb = y - 1; PL = FP['police']; PH2 = 20.4; W1 = prism(PL, yb, y + PH2, 'wtile', 'whtrf', .8); w = side(W1, 's'); L = w.L; bw_ = L - 0
[wins(w, 'w_pol', 3.4, L - 1, 14, y + h, y + h + 1.45, 1.7) for h in (4.6, 8.4, 12.0)]; [w.pic('w_pol', .8, 2.2, .05, y + h, y + h + 1.4) for h in (4.6, 8.4, 12.0, 15.8)]
w.box('paint', 2.8, L - .4, 0, .75, y + 14.9, y + 18.3, '#3a3d40', 'frltb'); wins(w, 'w_ledb', 3.0, L - .6, 16, y + 15.4, y + 17.8, 2.1, .78); [w.box('paint', s, s + .16, .7, 1.25, y + 14.2, y + 18.8, '#2c2e30', 'frltb') for s in np.linspace(2.9, L - .7, 17)]
lab(w, 'po_s', 9.0, y + 19.0, 1.5, .12); w.sg('lg_pos', 1.0, 3.0, .12, y + 19.05, y + 20.4, False); ex = P_((1386, 1238), (1404, 1240), (1400, 1263), (1384, 1262)); X1 = prism(ex, yb, y + 23.2, 'wtile', 'whtrf', .5); v = side(X1, 's'); [v.pic('w_pol', v.L * .5, v.L * .5 + 1.7, .05, y + h, y + h + 1.5) for h in (4, 8, 12, 16, 19.6)]
prism(P_((1306, 1192), (1358, 1197), (1355, 1221), (1303, 1216)), y + PH2, y + PH2 + 3.0, 'wtile', 'whtrf', .3); prism(P_((1330, 1186), (1340, 1187), (1338, 1209), (1328, 1208)), y + PH2 + 3, y + PH2 + 5.2, 'wtile', 'conc', .2)
v = side(W1, 'w'); lab(v, 'po_w', v.L * .5, y + 17.4, 2.0, .08); [wins(v, 'w_pol', 1, v.L - 1, 4, y + h, y + h + 1.4, 1.6) for h in (4.6, 8.4, 12.0)]; v = side(W1, 'n'); [wins(v, 'w_pol', 1, v.L - 1, 14, y + h, y + h + 1.5, 1.8) for h in (4.6, 8.4, 12.0, 15.8)]
bx_ = P_((1405, 1196), (1412, 1197), (1410, 1216), (1402, 1215)); B2 = prism(P_((1392, 1188), (1409, 1190), (1406, 1222), (1389, 1220)), yb, y + 23.0, 'wtile', 'whtrf', .5); v = side(B2, 'e'); v.box('paint', .4, v.L - .8, .02, .1, y + 9.4, y + 22, '#e3c3b6', 'ft'); c = v.L / 2 - .2; [v.sg(k, c - 3.0, c + 3.0, .14, y + h, y + h + 5.4) for k, h in (('p112', 16.2), ('p110', 9.8))]
B3 = prism(FP['polback'], yb, y + 6.8, 'wtile', 'conc', .9); v = side(B3, 'e'); wins(v, 'w_teal', .5, v.L - .5, 4, y + 3.8, y + 5.4, 1.0); LO = prism(FP['pollow'], yb, y + 4.4, 'gtile2', 'whtrf', .4); v = side(LO, 's'); wins(v, 'w_polb', 3, v.L - 2, 2, y + .9, y + 2.8, 2.0)
v = side(W1, 's'); po = Wall(D(1346, 1262), D(1384, 1266)); po.box('conc', 0, po.L * .55, -5, 0, y + 3.6, y + 4.2, None, 'frltbk'); [po.box('wtile', s, s + .6, -.8, -.2, yb, y + 3.6, None, 'frlk') for s in (.2, po.L * .5)]
RD2 = prism(FP['round'].difference(PL.buffer(.1)), yb, y + 10.4, 'wtile', 'greenrf', .9); [cyl('paint', *V3(D(1390 + 20 * cos(t), 1172 - 14 * abs(sin(t))), 0)[::2], y + 10.4, y + 10.9, .7, n=8, col='#cfd3d3') for t in (.7, 1.3, 1.9)]
gx, _, gz = V3(D(1373, 1202), 0); cyl('paint', gx, gz, y + PH2, y + PH2 + 2.6, 2.2, n=14, col='#dfe2e2'); cyl('paint', gx, gz, y + PH2 + 2.6, y + PH2 + 2.65, 1.7, n=14, col='#3b3f41')
ax, _, az = V3(D(1331, 1200), 0); a0 = y + PH2 + 5.2; H_ = [0, 2.6, 5.0, 7.2, 9.2, 11.0]; rd = lambda h: 1.5 - .085 * h      # 철탑
for i, h in enumerate(H_):
    c4 = lambda h: [(ax + sx * rd(h), a0 + h, az + sz * rd(h)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; q = c4(h); [bar('paint', q[j], q[(j + 1) % 4], .09, '#b9bfc3') for j in range(4)]
    if i: p = c4(H_[i - 1]); [(bar('paint', p[j], q[j], .13, '#c4c9cc'), bar('paint', p[j], q[(j + 1) % 4], .07, '#b0b6ba')) for j in range(4)]
cyl('paint', ax, az, a0 + 11, a0 + 11.15, 1.3, n=8, col='#c4c9cc'); bar('paint', (ax, a0 + 11, az), (ax, a0 + 19, az), .1, '#c9ced1'); [bar('paint', (ax - s, a0 + h, az), (ax + s, a0 + h, az), .06, '#b9bfc3') for h, s in ((9.5, 2.8), (12.5, 1.6), (6.2, 2.4))]
# 기동대·낮은 채·별관
PART[0] = '경찰서 기동대·별관'; R1W = prism(FP['riot'], yb - 1, y + 19.4, 'wtile', 'whtrf', .9); v = side(R1W, 'n'); L = v.L; [v.box('creamw', s, s + .7, 0, .6, yb - 1, y + 20.3, None, 'frlt') for s in np.linspace(0, L - .7, 6)]; [wins(v, 'w_polb', .4, L - .4, 5, y + h, y + h + 1.8, 2.6) for h in (2.2, 5.6, 9.0, 12.4, 15.8)]
v = side(R1W, 's'); [wins(v, 'w_pol', .6, v.L - .6, 7, y + h, y + h + 1.6, 2.0) for h in (1.2, 5.4, 8.8, 12.2, 15.6)]; v = side(R1W, 'w'); v.box('creamw', 0, v.L, 0, .3, y + 3.4, y + 5.4, None, 'frltb'); [v.pic('w_polb', v.L * .4, v.L * .4 + 2.6, .05, y + h, y + h + 1.7) for h in (7, 11, 15)]; v.box('creamw', v.L * .08, v.L * .08 + .8, 0, .8, y, y + 21.6, None, 'frlt'); v = side(R1W, 'e'); [v.pic('w_pol', v.L * .3, v.L * .3 + 2, .05, y + h, y + h + 1.6) for h in (9, 13, 16.4)]
LW = prism(FP['riotlow'], yb - 1, y + 6.4, 'creamw', 'whtrf', .5); v = side(LW, 'n'); wins(v, 'w_polb', 1, v.L - 1, 4, y + 1.6, y + 3.2, 2.2)
BP = FP['annexp']; BW = prism(BP, yb, y + 14.6, 'wtile', 'grnrf', 1.0)
for v in BW: g0 = min(float(outer(*[(q[0] * S + OX) if i == 0 else (q[2] * S + OZ) for i in (0, 1)])[0]) for q in (v.P(0, 1, 0), v.P(v.L, 1, 0))); v.face('wtile', 0, v.L, 0, Y(g0) - .8, yb)
v = side(BW, 's'); [wins(v, 'w_pol', .6, v.L - .6, 4, y + h, y + h + 1.9, 1.3) for h in (2.4, 6.2, 10.2)]; v = side(BW, 'e'); [wins(v, 'w_pol', .6, v.L - .6, 7, y + h, y + h + 1.9, 1.2) for h in (2.4, 6.2, 10.2)]; ge = Y(float(outer(*D(1441, 1312))[0])) + .4; v.box('paint', .8, 7.4, -.1, .06, ge, ge + 3.3, '#5a5c58', 'f'); v.box('paint', 1.0, 7.2, 0, .08, ge, ge + 1.4, '#5fa08a', 'f'); v.box('louvg', .7, 7.5, 0, .3, ge + 3.3, ge + 3.8, None, 'frltb')
v = side(BW, 'w'); [wins(v, 'w_pol', .6, v.L - .6, 6, y + h, y + h + 1.8, 1.3) for h in (2.4, 6.2, 10.2)]; mx = P_((1404, 1281), (1429, 1284), (1424, 1318), (1399, 1315)); prism(mx, y + 14.6, y + 16.6, 'whtrf', None, 0); C = [np.array(p) for p in ((1404, 1281), (1429, 1284), (1424, 1318), (1399, 1315))]; Q = [V3(D(*c), y + 16.6) for c in C]; r0, r1 = [V3(D(*((a + b) / 2)), y + 19.0) for a, b in ((C[0], C[1]), (C[3], C[2]))]
oriented('whtrf', [Q[0], Q[3], r1, r0], (-.2, 1, 0)); oriented('whtrf', [Q[1], Q[2], r1, r0], (.2, 1, 0)); [(tri('whtrf', *t, ((0, 0), (1, 0), (.5, 1))), tri('whtrf', *t[::-1], ((0, 0), (1, 0), (.5, 1)))) for t in ((Q[0], Q[1], r0), (Q[3], Q[2], r1))]
print('건물', sum(len(s[4]) // 3 for s in G.values()))
