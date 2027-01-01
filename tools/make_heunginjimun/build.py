# 흥인지문(동대문) GLB — python3 build.py 출력폴더 → heungin.glb.  기와·공포·서까래·단청 부재는 ../make_seoulstation_front/sungnye.py 것을 쓴다
# 자리표 u = 밖(동쪽)에서 보아 왼→오른(남→북), v = 밖(동쪽) +, y = 육축 바닥 0. 단위 m. 자리·방향은 ../make_jonghap/layout.py의 GT와 같다
import sys, os
H_ = os.path.dirname(os.path.abspath(__file__)); SF = os.path.join(H_, '../make_seoulstation_front'); sys.path.insert(0, SF); _b = open(SF + '/build.py', encoding='utf8').read(); __file__ = SF + '/build.py'; exec(_b[:_b.index('# ── 세종대로 동쪽: 그랜드센트럴')]); G.clear(); SQ.clear(); R0.seed(3); RG.seed(1869)
GT = (-2028., -2878.); ROT = 9.; GF_ = Fr(GT[0] + .3, GT[1] + 2.0, radians(90 + ROT));      # 북쪽 계단이 종로 보도에 걸치지 않게 1.3m 남쪽
GY = 0.; HB = 7.4; HL, HD = 16.6, 6.0; DV = -3.7; STAIRS = False; SLIT = True; gh = lambda x, z: np.zeros(np.shape(np.atleast_1d(x)))
# ── 색: 오래된 단청, 갈색 도는 기와, 밝은 화강석 ──
def retone(k, c, a, g=1.): im = Image.open(_io.BytesIO(TX[k][0])).convert('RGB'); im = Image.blend(im, Image.new('RGB', im.size, HX(c)), a); im = im.point(lambda v: min(255, int(v * g))); _put(k, im, TX[k][1])
for k in ('sn_beam', 'sn_beam2', 'sn_cheom', 'sn_soro', 'sn_po', 'sn_pyung', 'sn_end'): retone(k, '#5f5238', .3, .92)
retone('sn_wood', '#6a3a28', .25); retone('sn_tile', '#6a5648', .5); retone('sn_rib', '#7a6454', .55, 1.02); retone('sn_plas', '#d8d2c2', .25)
LT = ['#cfc3ac', '#c4b69c', '#d6ccb8', '#bcae94', '#cabda4', '#c0b299', '#d2c6b0', '#b5a78e']; RB = ['#8f887c', '#7d766a', '#a09889', '#6f695f', '#958c7c', '#857d70', '#a8a092', '#6a645a']
_put('sn_base', _grain(_stain(_ashlar(3072, 704, 10, (90, 230), LT, 31, None, 2), .07, 32), 5, 1, 33), (33.8, 7.4), 94); _put('sn_side', _grain(_stain(_ashlar(1536, 704, 10, (90, 230), LT, 34, None, 2), .07, 35), 5, 1, 36), (16.9, 7.4)); _put('sn_arch', _grain(_stain(Image.new('RGB', (512, 512), HX('#cabfa9')), .07, 37, True), 7, 1, 38), (3, 3))
def rubble(w, h, rows, lens, pal, seed, gap):              # 막 다듬은 돌: 모서리가 둥글고 줄이 물결친다
    r = random.Random(seed); im = Image.new('RGB', (w, h), HX('#3b372f')); d = ImageDraw.Draw(im); hs = [r.uniform(.75, 1.3) for _ in range(rows)]; t = sum(hs); y = 0
    for c in hs:
        ht = c / t * h; x = -r.uniform(0, lens[1])
        while x < w:
            l = r.uniform(*lens); q = HX(r.choice(pal)); k = r.uniform(.82, 1.14); q = tuple(min(255, int(v * k)) for v in q); a = (x + gap + r.uniform(-2, 2), y + gap + r.uniform(-2, 2), x + l - gap + r.uniform(-2, 2), y + ht - gap + r.uniform(-2, 2)); R_ = min(ht, l) * r.uniform(.14, .3)
            for s in (0, w) if x < 0 else (0,): b_ = (a[0] + s, a[1], a[2] + s, a[3]); d.rounded_rectangle(b_, R_, fill=tuple(int(v * .72) for v in q)); d.rounded_rectangle((b_[0], b_[1], b_[2] - 3, b_[3] - 4), R_, fill=q); d.rounded_rectangle((b_[0] + 3, b_[1] + 2, b_[2] - 9, b_[1] + (b_[3] - b_[1]) * .42), R_ * .8, fill=tuple(min(255, int(v * 1.1)) for v in q))
            x += l
        y += ht
    return im
_put('hi_wall', _grain(_stain(rubble(2048, 1024, 13, (70, 150), RB, 41, 3), .12, 42), 9, 1, 43), (15, 7.2), 92); _put('hi_big', _grain(_stain(rubble(2048, 1024, 10, (130, 240), [*LT[3:], *RB[:3]], 44, 3), .1, 45), 8, 1, 46), (15, 7.2), 92); _put('hi_rub', _grain(_stain(rubble(1024, 512, 6, (36, 90), RB + ['#9a8f7a'], 47, 4), .1, 48), 9, 1, 49), (4, 1.6), 92)
_put('sn_cap', _grain(_stain(Image.new('RGB', (512, 512), HX('#a39c8d')), .1, 50, True), 9, 1, 51), (2.4, 2.4)); _put('sn_wall', _I.open(_io.BytesIO(TX['hi_wall'][0])), (15, 7.2))
im = Image.new('RGB', (256, 256), HX('#6e2f22')); d = ImageDraw.Draw(im); d.rectangle((18, 18, 238, 238), fill=HX('#8f8256')); d.rectangle((28, 28, 228, 228), fill=HX('#4f5f48'))
for a0, c in ((0, '#a7a383'), (pi, '#8a4a34')): d.polygon([(128 + cos(a0 + t) * (16 + 70 * (t / 4.2) ** .5), 128 + sin(a0 + t) * (16 + 70 * (t / 4.2) ** .5)) for t in np.linspace(0, 4.2, 40)] + [(128 + cos(a0 + t) * (4 + 46 * (t / 4.2)), 128 + sin(a0 + t) * (4 + 46 * (t / 4.2))) for t in np.linspace(4.2, 0, 40)], fill=HX(c))
_put('sn_tae', _grain(im, 6, 1, 52), (1, 1))
im = Image.new('RGB', (900, 760), HX('#4a2420')); d = ImageDraw.Draw(im)                  # 현판 興仁之門: 흰 널에 검은 글씨, 두 줄 오른쪽부터
def fl(x, y): d.ellipse((x - 27, y - 27, x + 27, y + 27), fill=HX('#e6dcc0')); [d.line((x, y, x + cos(a) * 20, y + sin(a) * 20), fill=HX('#b06a2c'), width=6) for a in np.linspace(0, 2 * pi, 7)[:-1]]
[fl(x, y) for x in np.linspace(60, 840, 11) for y in (42, 718)]; [fl(x, y) for y in np.linspace(118, 642, 7) for x in (42, 858)]; d.rectangle((84, 84, 816, 676), fill=HX('#dcd5c4')); [d.line((x, 84, x, 676), fill=HX('#8f8672'), width=3) for x in (230, 377, 523, 670)]; F_ = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc', 262, index=1); [d.text(p, t, font=F_, fill=HX('#22242c'), anchor='mm', stroke_width=7, stroke_fill=HX('#22242c')) for t, p in zip('興仁之門', ((632, 222), (632, 524), (268, 222), (268, 524)))]; _put('hi_sign', im, (1, 1), 95)
# ── 문루 ──
PN = lambda L_: {7: 5, 8: 5, 5: 3, 4: 2, 3: 2}.get(int(round(L_)), max(2, int(L_ / 1.4)))
def pavilion2():
    y0 = HB + .3; bx('sn_cap', -14.1, 14.1, -5.1, 5.1, HB - .1, y0); A1 = [-13.2, -8.9, -3.9, 3.9, 8.9, 13.2]; Z1 = [-4.2, 0, 4.2]; bx('sn_wood', -13.1, 13.1, -4.1, 4.1, y0, y0 + .12, None, 't')
    storey(13.2, 4.2, A1, Z1, y0, HB + 2.6, .48, 3, 1.35, 1.35, True); R1 = Roof(17.5, 8.5, 12.1, 3.3, HB + 4.7, HB + 6.85, 1.5, .45); tiles(R1); ridges(R1, 7, False); eaves(R1, 13.2, 4.2, HB + 5.05)
    bx('sn_wood', -12.8, 12.8, -4, 4, HB + 4.5, HB + 4.6, None, 'tb'); [bx('sn_beam', x - .17, x + .17, -4.2, 4.2, HB + 3.15, HB + 3.6, None, 'ewb') for x in A1[1:-1]]
    A2 = [-11.8, -8.2, -3.8, 3.8, 8.2, 11.8]; Z2 = [-3.0, 0, 3.0]; y2 = HB + 6.7; storey(11.8, 3.0, A2, Z2, y2, HB + 8.35, .45, 4, 1.65, 1.3, False); R2 = Roof(16.7, 7.9, 8.6, 0., HB + 10.5, HB + 13.6, 1.75, .5); tiles(R2); ridges(R2, 9, True); eaves(R2, 11.8, 3.0, HB + 10.9); bx('sn_wood', -11.8, 11.8, -3, 3, HB + 10.6, HB + 10.7, None, 'tb')
    w, h = 1.35, 2.2; a0, a1 = (5.0, HB + 8.55), (5.75, HB + 8.55 + h); P = [(-w, a0[0], a0[1]), (w, a0[0], a0[1]), (w, a1[0], a1[1]), (-w, a1[0], a1[1])]; Q4('hi_sign', *P, ((0, 1), (1, 1), (1, 0), (0, 0))); B2 = [(x, v - .16, y) for x, v, y in P]; Q4('paint', *B2[::-1], None, '#4a2420'); [Q4('paint', B2[i], B2[(i + 1) % 4], P[(i + 1) % 4], P[i], None, '#4a2420') for i in range(4)]
# ── 양 끝 돌계단(서쪽)과 성벽 이음부 ──
def blockw(m, u0, u1, v0, v1, top, bt=.05, cap='sn_cap'):  # 조금 들여 쌓은 돌 덩이
    k = bt * top; B_ = [(u0 - k, v1 + k), (u1 + k, v1 + k), (u1 + k, v0 - k), (u0 - k, v0 - k)]; T_ = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
    for i in range(4): j = (i + 1) % 4; Q4(m, (*B_[i], -2), (*B_[j], -2), (*T_[j], top), (*T_[i], top))
    Q4(cap, *[(*p, top) for p in T_])
def ends():
    n = 25; L_ = 9.0; w0, w1 = -HD, -1.75
    for s in (1, -1):
        for i in range(n): u0 = s * (HL + L_ * i / n); u1 = s * (HL + L_ * (i + 1) / n); bx('sn_cap', *sorted((u0, u1)), w0 + .55, w1, -1.5, HB * (1 - (i + .35) / n), None, 'nsewt')
        extr('sn_side', [(0, -2), (L_ + .6, -2), (L_ + .6, .35), (0, HB + .1)], (s * HL, -HD + .02, 0), (s, 0), (0, 1), .62, '#c6baa2', 'sn_arch')      # 계단 소맷돌(서쪽 벽과 이어진다)
        for v0 in (w0 + .6, w1 - .1):                       # 계단 아래 철문
            pass
        for i in range(9): v = w0 + .7 + i * (w1 - w0 - .8) / 8; bar('paint', gp(s * (HL + L_ + .9), v, 0), gp(s * (HL + L_ + .9), v, 2.3), .05, '#4a4744')
        for y in (.25, 1.2, 2.2): bar('paint', gp(s * (HL + L_ + .9), w0 + .6, y), gp(s * (HL + L_ + .9), w1, y), .07, '#4a4744')
        for v in (w0 + .3, w1 + .1): bx('sn_cap', *sorted((s * (HL + L_ + .7), s * (HL + L_ + 1.15))), v - .25, v + .25, -.5, 2.7)
    blockw('hi_big', -HL - 8.6, -HL, w1, 4.2, HB - 1.5, .05, 'lawn'); blockw('hi_big', HL, HL + 8.4, w1, 12.6, HB - 1.3)
    t = HB - 1.3
    for a, b, k in (((HL + 8.4, 12.6), (HL + 8.4, 4.9), (1, 0)), ((HL + 8.4, 4.9), (HL + 8.4, -1.75), (1, 0)), ((HL + 4.2, 12.6), (HL + 8.4, 12.6), (0, 1)), ((HL, 12.6), (HL + 4.2, 12.6), (0, 1)), ((HL, 6.3), (HL, 12.6), (-1, 0))): merlon(a, b, t, t, k, 1.35, .8, 'hi_big')
    for i in range(6): bx('sn_cap', HL + 2.2, HL + 5.8, 1.5 + i * .5, 2.0 + i * .5, t, t + .2 * (i + 1), None, 'nsewt')
# ── 옹성 ──
def ongseong():
    from scipy.interpolate import CubicSpline
    C_ = np.array(ONG); q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]); cs = CubicSpline(q, C_); N_ = 34; tt = np.linspace(0, q[-1], N_ + 1); P = cs(tt); D1 = cs(tt, 1); D1 /= np.linalg.norm(D1, axis=1)[:, None]; n = np.stack([D1[:, 1], -D1[:, 0]], 1); n *= np.sign((n[N_ // 2] @ (P[N_ // 2] - (0, 8)))); W_ = 6.2; top = lambda i: HB - 1.0 + .25 * sin(i * .21); S_ = 0
    for i in range(N_):
        a, b, na, nb = P[i], P[i + 1], n[i], n[i + 1]; ha, hb = top(i), top(i + 1); l = float(np.hypot(*(b - a))); fl = cr2(b - a, na) > 0; m = 'hi_wall' if i < N_ * .56 else 'hi_big'
        def q4(m_, W4, uv=None, c=None): Q4(m_, *(W4 if fl else W4[::-1]), (uv if fl else uv[::-1]) if uv else None, c)
        for k in range(3): z0, z1 = (3 - k) * .2, (2 - k) * .2; f0, f1 = k / 3, (k + 1) / 3; lo = -2 if k == 0 else 0; q4(m, [(*(a + na * z0), lo or ha * f0), (*(b + nb * z0), lo or hb * f0), (*(b + nb * z1), hb * f1), (*(a + na * z1), ha * f1)], [(S_ / 15, -(lo or ha * f0) / 7.2), ((S_ + l) / 15, -(lo or hb * f0) / 7.2), ((S_ + l) / 15, -hb * f1 / 7.2), (S_ / 15, -ha * f1 / 7.2)])
        ia, ib = a - na * W_, b - nb * W_; q4('hi_big', [(*(ib + nb * -.3), -2), (*(ia + na * -.3), -2), (*ia, ha), (*ib, hb)]); q4('sn_bak', [(*a, ha), (*b, hb), (*ib, hb), (*ia, ha)])
        if i % 2 == 0 and i + 2 <= N_: merlon(a + (P[i + 2] - a) * .035, P[i + 2] - (P[i + 2] - a) * .035, ha, top(i + 2), na * .5 + n[i + 2] * .5, 1.45, .85, 'hi_rub' if i < N_ * .42 else 'sn_brick')
        q_ = lambda p, n_, z, y: (*(p - n_ * (W_ - z)), y)      # 안쪽 낮은 담
        q4('hi_rub', [q_(b, nb, 0, hb), q_(a, na, 0, ha), q_(a, na, 0, ha + .75), q_(b, nb, 0, hb + .75)]); q4('hi_rub', [q_(a, na, .5, ha), q_(b, nb, .5, hb), q_(b, nb, .5, hb + .75), q_(a, na, .5, ha + .75)]); q4('sn_cap', [q_(a, na, .55, ha + .75), q_(b, nb, .55, hb + .75), q_(b, nb, -.05, hb + .75), q_(a, na, -.05, ha + .75)]); S_ += l
    for i, s in ((N_, 1), (0, -1)):                         # 잘린 끝
        p, na = P[i], n[i]; h = top(i); W4 = [(*(p + na * .6), -2), (*(p - na * (W_ + .3)), -2), (*(p - na * W_), h), (*p, h)]; f = cr2(D1[i] * s, na) > 0; Q4('hi_big', *(W4[::-1] if f else W4)); merlon(p, p - na * W_, h, h, D1[i] * s, 1.45, .8, 'hi_big') if s > 0 else None
    return P, n
ONG = [(-HL - 8.2, 3.6), (-25.6, 10), (-24, 18.5), (-18.8, 27), (-10.5, 32.8), (-.5, 34.8), (9, 33), (16.4, 27.6), (20.2, 21.4)]
GR = Polygon([(-a, -b) for a, b in ((2050, 2911), (2041, 2915), (2015, 2918), (2000, 2923), (1985, 2921), (1976, 2912), (1967, 2898), (1963, 2884), (1966, 2870), (1978, 2850), (1995, 2838), (2010, 2834), (2028, 2833), (2036, 2840), (2040, 2855), (2043, 2872), (2047, 2882), (2050, 2895))])
raw = lambda u, v: (lambda c: (c[0] * S + OX, c[2] * S + OZ))(gp(u, v, 0))
if __name__ == '__main__':
    base_gate(); pavilion2(); ends(); P, n = ongseong(); print('울타리 밖으로 나간 점', [(round(u, 1), round(v, 1), round(GR.exterior.distance(Point(raw(u, v))) / S, 1)) for u, v in list(map(tuple, P)) + [(HL + 10.2, -HD), (-HL - 10.2, -HD), (HL + 8.4, 12.6)] if not GR.contains(Point(raw(u, v)))])
    inn = Polygon([raw(*(p - m * 6.3)) for p, m in zip(P, n)] + [raw(HL + 8, 13), raw(HL, 6.2), raw(-HL, 6.2)]).buffer(0); poly('sn_soil', inn, .42); poly('sn_bak', Polygon([raw(*q) for q in ((-3, 6), (3, 6), (3.5, 20), (16, 24), (19, 17), (21, 14), (24, 24), (14, 31), (-3.5, 24))]).buffer(0).intersection(inn), .47); poly('sn_bak', Polygon([raw(*q) for q in ((-2.9, -8.5), (2.9, -8.5), (2.9, 6.6), (-2.9, 6.6))]), .46)
    for i in range(3, len(P) - 2, 3): q = P[i] + n[i] * 2.0; c = gp(*q, 0); cyl('paint', c[0], c[2], 0, .25, .16, .2, 10, '#2f3133')      # 바닥 조명
    for k in list(G): G[k] = list(G[k])
    def old(c):                                            # 오래된 단청: 초록은 누렇고 어둡게, 붉은색은 가라앉게
        r, g, b_ = c; t = np.array(lin('#4a4430')); u = np.array(lin('#6e3324')); v = np.array(c)
        return tuple(v * .5 + t * .5) if g > r * 1.5 else tuple(v * .6 + u * .4) if r > g * 3 else c
    memo = {}; G['paint'][3] = [memo.setdefault(c, old(c)) for c in map(tuple, G['paint'][3])]
    c0 = (X(GT[0]), 0, Z(GT[1])); [s.__setitem__(0, [(p[0] - c0[0], p[1], p[2] - c0[2]) for p in s[0]]) for s in G.values()]; save(os.path.join(sys.argv[1], 'heungin.glb'), 'Heunginjimun')
