# 워커힐 건물 GLB들: python3 build.py 출력폴더 → 건물마다 한 파일 + 간판(signs) + places.json
# 모양은 카카오 로드뷰(2026-06)와 스카이뷰. 로드뷰가 없는 애스톤하우스·피자힐·빌라·포레스트파크는 위에서 본 모양으로 어림했다.
import sys
from layout import *
from mesh import *
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); MOD, LAB = [], []; GL = {}
WH, CR, GR = '#efece4', '#dcd6c8', '#a7a7a4'; rng = random.Random(5)
SG = M((11930, LOB, -60)); FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; SER = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def new(key, name, file, o): m = M(o); GL[key] = m; MOD.append([name, file, o[0], o[2], o[1], key]); return m
def lab(n, x, z, ty='기타', fl=1): LAB.append([n, x, z, ty, fl])
def sign(name, txt, w, u, y, h, fg=(40, 40, 42), bg=None, font=FONT, d=.3, L=None, sub=None):      # 벽 w의 u 자리 가운데에 글자판(재질 이름 = 간판 편집기 이름)
    if name not in SG.extra:
        f = ImageFont.truetype(font, 96, index=1); tw = int(f.getlength(txt)) + 40; hh = 190 if sub else 130; im = Image.new('RGBA', (tw, hh), (bg or fg) + ((255,) if bg else (0,))); dr = ImageDraw.Draw(im); dr.text((tw / 2, 62), txt, font=f, fill=fg + (255,), anchor='mm')
        if sub: dr.text((tw / 2, 148), sub, font=ImageFont.truetype(font, 44, index=1), fill=fg + (255,), anchor='mm')
        SG.extra[name] = im.convert('RGB') if bg else im
    im = SG.extra[name]; L = L or h * im.size[0] / im.size[1]; a, b = u - L / 2, u + L / 2; SG.poly(name, (w.at(a, y, d), w.at(b, y, d), w.at(b, y + h, d), w.at(a, y + h, d)), uv=((0, 1), (1, 1), (1, 0), (0, 0))); return L
def logo(w, u, y, h, name='s_logo', d=.3):        # 로고 그림을 넣을 빈 자리(투명)
    if name not in SG.extra: SG.extra[name] = Image.new('RGBA', (256, 256), (255, 255, 255, 0))
    SG.poly(name, (w.at(u - h / 2, y, d), w.at(u + h / 2, y, d), w.at(u + h / 2, y + h, d), w.at(u - h / 2, y + h, d)), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
def ribbon(w, y0, nf, fh, sill=.34, head=.16, mat='dglass', wall='beige', mull=5.2, d=.12):       # 층마다 가로로 긴 창
    for k in range(nf):
        y = y0 + k * fh; w.face(mat, .8, w.L - .8, y + fh * sill, y + fh * (1 - head), d)
        n = max(1, int(w.L / mull)); [w.box('paint', .8 + (w.L - 1.6) * i / n - .22, .8 + (w.L - 1.6) * i / n + .22, y + fh * sill, y + fh * (1 - head), 0, .4, CR) for i in range(n + 1)]
def railing(m, pts, y, h=1.7, col='#8b8f92'):
    for a, b in zip(pts, pts[1:]):
        L = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, int(L / 3)); y0, y1 = (y(*a), y(*b)) if callable(y) else (y, y); [m.bar('steel', (*(a[0], y0 + h * k, a[1]),), (b[0], y1 + h * k, b[1]), .1, col, 4) for k in (.55, 1)]
        for i in range(n): t = i / n; x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; yy = y0 + (y1 - y0) * t; m.bar('steel', (x, yy, z), (x, yy + h, z), .1, col, 4)
ell = lambda cx, cz, a, b, r=0, n=36: Polygon([(cx + a * cos(t) * cos(r) - b * sin(t) * sin(r), cz + a * cos(t) * sin(r) + b * sin(t) * cos(r)) for t in np.linspace(0, 2 * pi, n, endpoint=False)])
# ═════ 그랜드 워커힐 ═════
m = new('grand', '그랜드 워커힐 서울', '그랜드워커힐', (11870, LOB, -130)); FH, NFL, Y0 = 4.75, 14, LOB + 6; YT = Y0 + FH * NFL
def tower(poly):
    m.walls('granite', poly, LOB - 6, Y0); m.walls('brick', poly, Y0, YT)
    for w in sides(m, poly):
        if w.L > 35:       # 객실 면: 벽돌 바탕에 흰 창틀 상자
            nb = round(w.L / 6.15); bw = w.L / nb
            for i in range(nb):
                u = (i + .5) * bw
                for k in range(NFL):
                    y = Y0 + k * FH; w.face('dglass', u - 1.75, u + 1.75, y + 1.55, y + 3.7, .1, uv=((0, 1), (.5, 1), (.5, 0), (0, 0))); w.box('paint', u - 2.05, u + 2.05, y + .7, y + 1.6, 0, 1.05, WH); w.box('paint', u - 2.05, u + 2.05, y + 3.65, y + 3.95, 0, .5, WH, under=False)
                    for s_ in (-1, 1): w.box('paint', u + s_ * 1.9 - .16, u + s_ * 1.9 + .16, y + 1.6, y + 3.65, 0, .45, WH, under=False)
            w.box('granite', -1, w.L + 1, YT, YT + 9.5, -1, 1.5); [w.face('dglass', (i + .5) * bw - 2.1, (i + .5) * bw + 2.1, YT + 2, YT + 7.2, 1.62) for i in range(nb)]; w.box('paint', -1, w.L + 1, YT + 8.6, YT + 9.6, 1.5, 2.2, CR)
        else:              # 옆벽: 회백색 돌판과 좁은 창
            w.box('granite', -.2, w.L + .2, LOB - 6, YT + 9.5, 0, .5)
            for k in range(NFL): [w.face('dglass', w.L * f - 1.2, w.L * f + 1.2, Y0 + k * FH + 1.9, Y0 + k * FH + 3, .62) for f in (.3,)]
    m.flat('seamw', poly.buffer(1, join_style=2), YT + 9.5)
tower(B['grandA']); tower(B['grandB']); co = B['core']; m.prism('granite', 'seamw', co, LOB - 6, YT + 21, para=1)
for w in sides(m, co):
    w.face('dglass', 2, w.L - 2, YT + 11.5, YT + 15.5, .12)
# 가운데 둥근 발코니 계단
c0 = V(11838, -165); u_ = V(.39, .92); nrm = V(-.92, .39)
for k in range(NFL + 1):
    y = Y0 + k * FH; g = Polygon([tuple(c0 + u_ * 9.5 * cos(t) + nrm * 9 * max(0, sin(t))) for t in np.linspace(0, pi, 11)] + [tuple(c0 - u_ * 9.5 - nrm * 4), tuple(c0 + u_ * 9.5 - nrm * 4)]).buffer(0); m.prism('granite', 'paint', g, y, y + 1.9, rcol=CR); m.flat('paint', g, y, up=False, col='#8d8a84'); k < NFL and m.walls('paint', g.buffer(-2.2), y + 1.9, y + FH, '#4a4d50')
m.prism('granite', 'seamw', Polygon([tuple(c0 + u_ * 10.5 * cos(t) + nrm * 10 * max(0, sin(t))) for t in np.linspace(0, pi, 11)] + [tuple(c0 - u_ * 10.5 - nrm * 4), tuple(c0 + u_ * 10.5 - nrm * 4)]).buffer(0), YT + FH, YT + 14)
wa = max(sides(m, B['grandB']), key=lambda w: (w.L > 35) * (-w.p[0])); sign('s_grand', 'GRAND WALKERHILL', wa, wa.L / 2, YT + 2.6, 4, (44, 46, 50), d=1.9); logo(wa, wa.L / 2 - 22.5, YT + 2.2, 5, d=1.95)
# 아래층: 옥상 정원이 있는 연결동
g = B['link'].difference(unary_union([B['grandA'], B['grandB'], co])); m.prism('granite', 'pav', g, LOB - 6, LOB + 12, para=1.4)
for cx, cz in ((11878, -222), (11884, -205), (11891, -188), (11893, -150), (11903, -154), (11908, -142), (11898, -136), (11913, -130), (11900, -127)): m.box('paint', (cx, cz), (.39, .92), 5.5, 5.5, LOB + 12, LOB + 13.2, '#b6ada0'); m.box('lawn', (cx, cz), (.39, .92), 4.6, 4.6, LOB + 12, LOB + 13.6)
for k in range(8): m.box('paint', (11886 + k * 2.55, -184 + k * 5.6), (.92, -.39), 9, 1.1, LOB + 16, LOB + 16.7, WH); [m.bar('steel', (11886 + k * 2.55 + s_ * 4, LOB + 12, -184 + k * 5.6 - s_ * 1.7), (11886 + k * 2.55 + s_ * 4, LOB + 16, -184 + k * 5.6 - s_ * 1.7), .22, WH, 5) for s_ in (-1, 1)]
for k, hh, mt in (('thA', 15, 'seamg'), ('thB', 22, 'striproof'), ('thC', 27, 'striproof')):
    p = B[k]; m.prism('beige', mt, p, LOB - 9, LOB + hh)
    for w in sides(m, p):
        n = max(1, int(w.L / 7)); [w.box('granite', w.L * i / n - .5, w.L * i / n + .5, LOB - 9, LOB + hh + .6, 0, .7) for i in range(n + 1)]; w.box('paint', 0, w.L, LOB + hh - 1.2, LOB + hh + .6, 0, .9, CR)
for k, t in (('thB', .5), ('thC', .5)):     # 지붕 환기 등마루
    r = B[k].minimum_rotated_rectangle; c = list(r.exterior.coords); a, b = max(((c[i], c[i + 1]) for i in range(2)), key=lambda e: hypot(e[0][0] - e[1][0], e[0][1] - e[1][1])); u = V(b[0] - a[0], b[1] - a[1]); q = r.centroid; hh = dict(thB=22, thC=27)[k]
    for s_ in (-10, 0, 10): n_ = V(-u[1], u[0]) / np.hypot(*u); m.box('seamw', (q.x + n_[0] * s_, q.y + n_[1] * s_), u, np.hypot(*u) * .82, 1.6, LOB + hh, LOB + hh + 1.4)
h1, h2 = B['hall'], B['hallup']; m.prism('beige', 'seamw', h1, LOB - 13, LOB + 19, para=1); m.prism('granite', 'seamw', h2, LOB + 19, LOB + 27, para=.8)
m.prism('granite', 'seamw', ell(12012, -170, 15, 15), LOB - 13, LOB + 22, para=.6)
for w in sides(m, h1):
    c = (w.p + w.q) / 2
    if w.L > 20 and w.n[0] > .3:            # 강 쪽: 창이 줄지어 난 뒷면
        for yy in (-9, -2, 5): w.face('dglass', 3, w.L - 3, LOB + yy, LOB + yy + 3.6, .1); [w.box('paint', 3 + (w.L - 6) * i / 12 - .25, 3 + (w.L - 6) * i / 12 + .25, LOB + yy, LOB + yy + 3.6, 0, .4, CR) for i in range(13)]
    if w.L > 30 and w.n[0] < -.5 and c[1] > -80:      # 앞마당 쪽 베이지 돌벽: 위층 유리와 포스터 진열창
        w.box('granite', -.1, w.L, LOB + 8.5, LOB + 19.4, 0, .8); w.face('vglass', w.L * .06, w.L * .33, LOB + 9.3, LOB + 18, .9); w.box('paint', -.1, w.L, LOB, LOB + 8.5, 0, .25, '#3a3835'); w.face('dglass', w.L * .08, w.L * .31, LOB + .2, LOB + 7, .4); [w.box('paint', w.L * f, w.L * f + 7, LOB + 2, LOB + 7, .2, .7, '#e9e6de') for f in (.42, .57, .72, .87)]
        sign('s_lobby', 'WALKERHILL', w, w.L * .195, LOB + 7.3, 1.5, (225, 222, 214), d=.95, font=SER); [sign(f's_ad{i}', f'안내 {i}', w, w.L * f + 3.5, LOB + 2.4, 4.2, (90, 90, 92), (222, 226, 228), d=.78, L=6.4) for i, f in ((1, .42), (2, .57), (3, .72))]
# 로비 유리벽
lw = [(11897, -101), (11899, -111), (11908, -120), (11923, -125), (11938, -121), (11948, -111), (11950, -99)]; lg = Polygon(lw + [(11952, -130), (11925, -140), (11890, -118)]).buffer(0); m.flat('seamw', lg, LOB + 14); m.flat('paint', lg, LOB + .25, col='#4b4a48')
for a, b in zip(lw, lw[1:]):
    w = Wall(m, a, b); w = w if w.n @ (V(11923, -90) - (w.p + w.q) / 2) > 0 else Wall(m, b, a); w.face('vglass', 0, w.L, LOB, LOB + 14, 0); n = max(2, int(w.L / 3.2)); [w.box('paint', w.L * i / n - .2, w.L * i / n + .2, LOB, LOB + 14, 0, .55, '#c9cccd') for i in range(n + 1)]; w.box('paint', 0, w.L, LOB + 6, LOB + 6.6, 0, .6, '#c9cccd')
w = Wall(m, lw[2], lw[4]); w = w if w.n[1] > 0 else Wall(m, lw[4], lw[2]); w.box('dglass', w.L / 2 - 4.5, w.L / 2 + 4.5, LOB, LOB + 5.2, 0, 2.6); w.box('paint', w.L / 2 - 5, w.L / 2 + 5, LOB + 5.2, LOB + 6.4, 0, 3, '#55524e'); sign('s_gate', 'GRAND WALKERHILL', w, w.L / 2, LOB + 5.3, 1, (230, 226, 216), d=3.1, font=SER)
# 떠 있는 둥근 지붕: 아래로 볼록한 접시 + 타원 천창 + 기운 크롬 기둥
CC, R0 = V(11923.5, -94), 28.5; prof = [(0, 11.5), (.35, 11.2), (.7, 12), (.9, 13.4), (1, 15)]; N_ = 44; ang = np.linspace(0, 2 * pi, N_ + 1); P3 = lambda r, y, t: V(CC[0] + R0 * r * cos(t), LOB + y, CC[1] + R0 * r * sin(t))
for (r0, y0), (r1_, y1) in zip(prof, prof[1:]):
    for t0, t1 in zip(ang, ang[1:]): (m.poly('paint', (P3(r0, y0, t0), P3(r1_, y1, t0), P3(r1_, y1, t1)), col='#c6c8ca') if r0 == 0 else m.quad('paint', P3(r0, y0, t0), P3(r1_, y1, t0), P3(r1_, y1, t1), P3(r0, y0, t1), col='#c6c8ca'))
for t0, t1 in zip(ang, ang[1:]): m.quad('paint', P3(1, 15, t1), P3(1, 15, t0), P3(1, 16.2, t0), P3(1, 16.2, t1), col='#d5d8da'); m.quad('paint', P3(1, 16.2, t1), P3(1, 16.2, t0), P3(.5, 17.2, t0), P3(.5, 17.2, t1), col=WH); m.poly('paint', (P3(.5, 17.2, t1), P3(.5, 17.2, t0), P3(0, 17.5, 0)), col=WH)
for x, z, a, b in ((11923, -91, 8.5, 2.1), (11919, -104, 4.5, 1.2), (11931, -99, 4, 1.1), (11905, -87, 6, 1.6), (11916, -78, 7.5, 1.9), (11937, -81, 3, 1), (11939, -92, 2.6, .9), (11926, -115, 3, .9), (11935, -107, 3, .9)):
    g = ell(x, z, a, b, .32, 16); m.flat('bglass', g, LOB + 17.75); rr = hypot(x - CC[0], z - CC[1]) / R0; m.flat('aglass', g, LOB + float(np.interp(rr, [p[0] for p in prof], [p[1] for p in prof])) - .35, up=False)
for (x, z), (x2, z2) in (((11914, -69), (11908, -82)), ((11935, -69), (11940, -83))): m.bar('chrome', (x, LOB - 1, z), (x2, LOB + 14, z2), 1.35, '#dfe3e6', 12); m.prism('paint', 'paint', ell(x, z, 2.6, 2.6, 0, 14), LOB - .5, LOB + .7, '#6d6b67')
isl = ell(11924.5, -69.5, 17, 3.6, 0, 24); m.prism('granite', 'pav', isl.difference(Polygon([(11900, -66), (11950, -66), (11950, -50), (11900, -50)])), LOB - .5, LOB + .5)
# 카지노 낮은 동(빛의 시어터 들머리)
p = B['casino']; m.prism('granite', 'seamw', p, LOB - 3, LOB + 11.5, para=1); ws = sides(m, p); w = max((w for w in ws if w.n[1] > .5), key=lambda w: w.L)
n = 16; [w.box('paint', w.L * (.4 + .6 * i / n) - .45, w.L * (.4 + .6 * i / n) + .45, LOB, LOB + 11, 0, 1.6, '#c9ccce') for i in range(n + 1)]; w.face('bglass', w.L * .4, w.L, LOB, LOB + 11, .2); w.box('paint', -2, w.L * .36, LOB + 6, LOB + 9, 0, 7, WH); [w.box('paint', w.L * f, w.L * f + 1, LOB, LOB + 6, 5, 6, WH) for f in (.02, .3)]; w.face('dglass', 1, w.L * .34, LOB + .2, LOB + 5.8, .2)
sign('s_casino', 'PARADISE CASINO', w, w.L * .17, LOB + 9.4, 2.4, (232, 226, 150), (44, 70, 56), d=6.4, L=13); w2 = max((w for w in ws if w.n[0] < -.2 and w.L > 5), key=lambda w: w.L); w2.box('paint', -4, w2.L + 4, LOB + 11.6, LOB + 15.4, -.5, .3, '#1f2022'); sign('s_lumi', 'THÉÂTRE DES LUMIÈRES', w2, w2.L / 2, LOB + 12, 3, (240, 240, 238), d=.45, L=w2.L + 7)
# 분수대 섬: 잔디·연못·하얀 글자
pond = ell(11917.5, -22, 27, 11, pi / 2 - .05); m.prism('paint', 'lawn', ell(11918, -12, 47, 24, pi / 2 - .04).intersection(Polygon([(11893, -62), (11943, -62), (11944, 40), (11895, 40)])).buffer(-1), LOB - .6, LOB + .55, '#c9c5bb'); m.prism('granite', 'water', pond, LOB, LOB + 1.0); rim = pond.buffer(1).difference(pond); m.walls('granite', Polygon(rim.exterior), LOB, LOB + 1.5); m.flat('granite', rim, LOB + 1.5)
w = Wall(m, (11906, 12), (11930, 12)); w = w if w.n[1] > 0 else Wall(m, (11930, 12), (11906, 12)); w.box('granite', 1, w.L - 1, LOB, LOB + 1.6, -.6, .6); sign('s_pond', 'WALKERHILL', w, w.L / 2, LOB + 1.6, 3.2, (246, 246, 244), d=0, font=SER)
lab('그랜드 워커힐 서울', 11856, -165, '숙박', 17); lab('빛의 시어터·파라다이스 카지노', 11868, -92)
# ═════ 비스타 워커힐 ═════
m = new('vista', '비스타 워커힐 서울', '비스타워커힐', (11978, LOB, 10)); p = B['vista']; ring = list(p.exterior.coords)[:-1]; ring = ring if p.exterior.is_ccw else ring[::-1]; cen = V(p.centroid.x, p.centroid.y); HT = 78.
def flare(q, t):           # 위로 갈수록 바깥으로 휘는 유리면(남쪽·앞마당 쪽이 더 크게)
    d = V(*q) - cen; k = 9.5 if q[1] > 30 else 5 if q[0] < 11975 else 2.5; return V(*q) + d / np.hypot(*d) * k * t ** 2.1
for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
    L = hypot(a[0] - b[0], a[1] - b[1]); nr = 9; top = lambda q: LOB + HT + (5 if q[0] < 11975 else 0)
    for r in range(nr):
        t0, t1 = r / nr, (r + 1) / nr; A0, B0, A1_, B1 = flare(a, t0), flare(b, t0), flare(a, t1), flare(b, t1); ya = lambda t, q: LOB + (top(q) - LOB) * t; mat = 'frit' if r < 3 and b[1] > 20 else 'vglass'; uvs = [(L / S / 8 * (1 - 0), 0)]
        k = TEX[mat][1]; u1 = L / S / k; m.quad(mat, V(B0[0], ya(t0, b), B0[1]), V(A0[0], ya(t0, a), A0[1]), V(A1_[0], ya(t1, a), A1_[1]), V(B1[0], ya(t1, b), B1[1]), uv=((0, -ya(t0, b) / S / k), (u1, -ya(t0, a) / S / k), (u1, -ya(t1, a) / S / k), (0, -ya(t1, b) / S / k)))
    A, Bq = flare(a, 1), flare(b, 1); m.quad('paint', V(Bq[0], top(b), Bq[1]), V(A[0], top(a), A[1]), V(A[0], top(a) + 1.6, A[1]), V(Bq[0], top(b) + 1.6, Bq[1]), col=WH)
tp = Polygon([tuple(flare(q, 1)) for q in ring]); m.flat('seamw', tp, LOB + HT + .3); m.prism('paint', 'seamg', tp.buffer(-6), LOB + HT, LOB + HT + 4.5, '#c4c7c8'); m.walls('bglass', p, LOB - 14, LOB + .2)
s_ = sorted(ring, key=lambda q: -q[1])[:2]; w = Wall(m, *s_); w = w if w.n[1] > 0 else Wall(m, s_[1], s_[0])      # 남쪽 면 세로 홈과 구리색 환기창
for r in range(12): t = (r + 3) / 14; o = 9.5 * t ** 2.1 * .9; w.box('paint', w.L * .6, w.L * .6 + 1.5, LOB + HT * t, LOB + HT * (t + 1 / 14), o - 1, o + .7, '#1d3a46')
[w.box('paint', w.L * f, w.L * f + 9, LOB + 11, LOB + 17, -.5, .7, '#8c7c6c') for f in (.06, .66)]
ww = [w_ for w_ in sides(m, p) if w_.n[0] < -.6]; e = max(ww, key=lambda w_: (w_.p[1] + w_.q[1])); m.poly('paint', [V(*q) for q in ((11948, LOB + 15.5, 66), (11959, LOB + 12, 56), (11970, LOB + 12, -4), (11956, LOB + 15.5, 2))][::-1], col=WH); m.poly('paint', [V(*q) for q in ((11948, LOB + 15, 66), (11959, LOB + 11.5, 56), (11970, LOB + 11.5, -4), (11956, LOB + 15, 2))], col='#dadcdc'); [m.bar('steel', (x, LOB, z), (x + 2, LOB + 15, z), .45, WH, 7) for x, z in ((11957, 50), (11963, 15))]
sign('s_vista', 'VISTA', e, e.L * .5, LOB + 66, 6, (250, 250, 250), d=7.2); sign('s_vgate', 'VISTA WALKERHILL SEOUL', e, e.L * .5, LOB + 9.2, 1.7, (246, 246, 244), d=.5); logo(e, e.L * .5 - 13, LOB + 66, 6, d=7.2)
q = B['vistalow']; m.prism('bglass', 'bglass', q, LOB - 6, LOB + 33); m.prism('stone', 'pav', q.buffer(.5, join_style=2), LOB - 20, LOB - 6); b_ = PG((12028, 46), (12038, 47), (12031, 73), (12024, 70)); m.prism('paint', 'lawn', b_, LOB + 33, LOB + 34.5, WH)
q = B['vistaterr'].difference(B['vista']).difference(B['vistalow'].buffer(.1)); m.prism('granite', 'pav', q, LOB - 20, LOB + 7, para=1.6)
for w in sides(m, B['vistaterr']):
    if w.n[0] > .5: [w.face('dglass', 2, w.L - 2, LOB + yy, LOB + yy + 4, .12) for yy in (-9, -2)]
for c, l, d_ in (((12022, -35), 30, 10), ((12020, 8), 24, 9)): m.box('paint', c, (.35, .94), l, d_, LOB + 7, LOB + 8.2, '#5d554c'); m.box('lawn', c, (.35, .94), l - 1, d_ - 1, LOB + 7, LOB + 8.8)
for k in range(4): m.prism('paint', 'paint', ell(12012 + k * 1.6, -44 + k * 7, 2.3, 2.3, 0, 8), LOB + 11, LOB + 11.5, ('#d98aa0', '#f2f0ea')[k % 2]); m.bar('steel', (12012 + k * 1.6, LOB + 7, -44 + k * 7), (12012 + k * 1.6, LOB + 11, -44 + k * 7), .15, WH, 4)
lab('비스타 워커힐 서울', 11975, 5, '숙박', 18)
# ═════ 더글라스 하우스 ═════
m = new('doug', '더글라스 하우스', '더글라스하우스', (11735, 53, -275)); p = B['doug']; DY, DF, DN = 53, 5, 4
m.walls('stone', p, DY - 30, DY - DF); m.walls('beige', p, DY - DF, DY + DF * (DN - 1)); m.flat('pave' if 'pave' in TEX else 'beige', p, DY + DF * (DN - 1) + .6); m.prism('paint', 'beige', p.buffer(1.3, join_style=2), DY + DF * (DN - 1) - .2, DY + DF * (DN - 1) + 1, CR); m.flat('paint', p.buffer(1.3, join_style=2), DY + DF * (DN - 1) - .2, up=False, col='#9b9486')
for w in sides(m, p):
    if w.L < 7: continue
    south = w.n[1] > .25; n = max(1, round(w.L / 6)); bw = w.L / n
    for k in range(-1, DN - 1):
        y = DY + k * DF; w.face('dglass', .5, w.L - .5, y + 1.5, y + 4.2, .1)
        if south: w.box('paint', -.3, w.L + .3, y, y + .5, 0, 3, CR); w.box('wood', .2, w.L - .2, y + .5, y + 1.7, 2.6, 2.9); [w.box('brick', i * bw - .35, i * bw + .35, y + .5, y + DF, 0, 2.9) for i in range(n + 1)]
        else: [w.box('brick', i * bw - .9, i * bw + .9, y + .4, y + DF - .3, 0, .5) for i in range(n + 1)]
m.box('paint', (11693, -292), (.9, -.4), 14, 9, DY + 5, DY + 6.2, CR, bot=True); [m.box('brick', (11693 + a, -292 + b), (1, 0), 1.2, 1.2, DY - 1, DY + 5) for a, b in ((-6, 2), (5, -5), (-7, -2), (4, -1))]; w = Wall(m, (11700, -299), (11686, -293)); w = w if w.n[1] < 0 else Wall(m, (11686, -293), (11700, -299)); sign('s_doug', 'DOUGLAS HOUSE', w, w.L / 2, DY + 6.3, 1.8, (70, 58, 46), d=.4)
lab('더글라스 하우스', 11730, -270, '숙박', 4)
# ═════ 주차타워 ═════
m = new('park', '워커힐 주차타워', '워커힐주차타워', (11730, 12.5, -165)); p = B['park'].difference(PG((11740, -216), (11770, -208), (11772, -198), (11764, -191), (11741, -201))); p = max(p.geoms, key=lambda g: g.area) if hasattr(p, 'geoms') else p; PY = 12.5; m.walls('paint', p.buffer(-2), PY - 4, PY + 31, '#55524d'); m.flat('lawn', p, PY + 33)
for k in range(6): r = p.difference(p.buffer(-1.2)); m.walls('granite' if k % 2 else 'beige', p, PY + k * 6 - (4 if k == 0 else 0), PY + k * 6 + 2.4); m.flat('granite', r, PY + k * 6 + 2.4); k and m.flat('paint', p, PY + k * 6, up=False, col='#8e8a84')
for w in sides(m, p): n = max(1, round(w.L / 11)); [w.box('paint', w.L * i / n - .5, w.L * i / n + .5, PY, PY + 33.5, -.4, .7, '#8f9294') for i in range(n + 1)]; w.box('paint', 0, w.L, PY + 33, PY + 35, -.6, .8, '#8f9294')
e = max(sides(m, p), key=lambda w: w.n[0] * 10 + w.L * .05); e.box('beige', 0, e.L * .45, PY + 7, PY + 33, 0, 2.2); [e.box('paint', 3, e.L * .42, PY + 10 + k * 2.2, PY + 11.2 + k * 2.2, 2.2, 3, '#5c5148') for k in range(7)]; e.face('asph', e.L * .5, e.L * .8, PY, PY + 5, .75); sign('s_parking', 'P  주차장', e, e.L * .65, PY + 5.4, 2.6, (255, 255, 255), (36, 84, 150), d=1)
m.prism('vglass', 'seamw', PG((11758, -206), (11768, -201), (11765, -193), (11755, -198)), PY, PY + 40, para=.5); m.prism('granite', 'seamw', PG((11745, -213), (11758, -206), (11754, -196), (11742, -202)), PY, PY + 38, para=.6)
for k in range(11): u = V(.5, -.87); c = V(11688, -165) + u * k * 6; m.box('paint', c, (.87, .5), 9, 3.2, PY + 33, PY + 34.8, '#3a3d40')
m.box('solar', (11750, -195), (.87, .5), 26, 6, PY + 33, PY + 34.4); m.box('seamw', (11700, -170), (.5, -.87), 92, 13, PY + 33, PY + 34); lab('워커힐 주차타워', 11725, -170, '주차장', 5)
# ═════ 테니스파크 · 빌라동 · 아카데미 · 야외 수영장 ═════
m = new('tennis', '테니스파크·아카데미', '워커힐테니스파크', (12018, 5, -365)); p = B['dome']; c = list(p.exterior.coords)[:-1]; a, b = V(*c[0]), V(*c[3]); a2, b2 = V(*c[1]), V(*c[2]); n = 14; pf = [(0, 0), (0, 5), (.06, 8.5), (.2, 12.5), (.38, 14.6), (.5, 15), (.62, 14.6), (.8, 12.5), (.94, 8.5), (1, 5), (1, 0)]
for i in range(n):
    f = lambda t, k: (lambda q: V(q[0], 5 + pf[k][1] * (1 if 0 < t < 1 else .82), q[1]))((a + (b - a) * t) * (1 - pf[k][0]) + (a2 + (b2 - a2) * t) * pf[k][0])
    for k in range(len(pf) - 1):
        P = (f(i / n, k), f((i + 1) / n, k), f((i + 1) / n, k + 1), f(i / n, k + 1)); nn = np.cross(P[1] - P[0], P[2] - P[0]); mid = sum(P) / 4; o = mid - V(p.centroid.x, 4, p.centroid.y); m.poly('paint', P if nn @ o > 0 else P[::-1], col='#f4f5f5')
    k_ = f(i / n, 3); [m.bar('paint', f(i / n, j), f(i / n, j + 1), .25, '#cfd4d6', 4) for j in range(len(pf) - 1)] if i % 2 == 0 else None
for t in (0, 1): P = [(lambda q: V(q[0], 5 + h_ * .82, q[1]))((a + (b - a) * t) * (1 - s_) + (a2 + (b2 - a2) * t) * s_) for s_, h_ in pf]; nn = np.cross(P[3] - P[0], P[6] - P[0]); m.poly('paint', P if nn @ (P[0] - V(p.centroid.x, 5, p.centroid.y)) > 0 else P[::-1], col='#e9ebeb')
def villa(p, y, nf, base, fh=5.2):
    m.walls('stone', p, base, y); m.walls('beige', p, y, y + nf * fh); m.prism('paint', 'beige', p.buffer(1.1, join_style=2), y + nf * fh, y + nf * fh + 1.1, CR); m.flat('paint', p.buffer(1.1, join_style=2), y + nf * fh, up=False, col='#8f887a')
    for w in sides(m, p):
        if w.L > 8: ribbon(w, y, nf, fh, .36, .2)
villa(B['villaA'], 10.5, 3, 4); villa(B['villaB'], 10.5, 3, 4); villa(B['acad'], 11.5, 3, 4); m.prism('beige', 'seamw', B['shed'], 6, 14)
p = B['pool']; PL = PG((12068, -462), (12130, -516), (12156, -492), (12098, -434)); m.prism('granite', 'pave' if 'pave' in TEX else 'deck', p.difference(PL.buffer(-5)), -14, 9); m.flat('water', PL.buffer(-5), 8.2); m.walls('water', PL.buffer(-5), 5, 9); u = V(62, -54) / hypot(62, 54); nn = V(-u[1], u[0]); q0 = V(12083, -448)
for k in range(1, 8): a = q0 + nn * (k * 4.6 - 18) + u * -4; b = a + u * 74; ln = LineString([a, b]).intersection(PL.buffer(-5.5)); ln.length > 5 and m.bar('paint', (ln.coords[0][0], 8.4, ln.coords[0][1]), (ln.coords[-1][0], 8.4, ln.coords[-1][1]), .22, '#e7574a' if k % 2 else '#f2f2f0', 4)
rl = list(p.exterior.coords); railing(m, rl, 9, 2.0, '#dfe3e4'); m.prism('granite', 'seamw', PG((12063, -407), (12074, -430), (12094, -427), (12090, -401)), 9, 18, para=.6); m.box('paint', (12096, -494), (.75, -.66), 22, 4, 9, 14, '#d8593c')
lab('그랜드 워커힐 테니스파크', 12018, -365, '체육관'); lab('워커힐 아카데미', 12080, -505); lab('워커힐 야외수영장', 12112, -475)
# ═════ 아카디아 ═════
m = new('arc', '아카디아', '워커힐아카디아', (12195, 19, -585)); u_, l_ = B['arcU'], B['arcL']; A0 = 19.
m.walls('granite', u_.union(l_.buffer(.05)), A0 - 16, A0); m.prism('dglass', 'pav', l_, A0, A0 + 7, para=1.2); m.walls('dglass', u_.buffer(-1.5), A0, A0 + 6.5); m.flat('paint', u_, A0 + 6.5, up=False, col='#3c3f42'); m.prism('aglass', 'seamg', u_, A0 + 6.5, A0 + 24, para=1.3, pcol=WH)
for w in sides(m, u_): [w.box('paint', 0, w.L, A0 + y, A0 + y + .5, 0, .45, '#8a9499') for y in (6.5, 9, 11.5, 16, 20, 21.2, 22.4)]
for k in range(8): x, z = 12199 + k * 5.6 - (k > 4) * .8, -578 - k * 4.9; m.prism('paint', 'aglass', ell(x, z, 1.9, 1.9, 0, 12), A0 + 24, A0 + 25.3, '#d5dadb')
m.box('paint', (12227, -620), (.68, -.73), 10, 9, A0 + 24, A0 + 27, WH); e = min(sides(m, l_), key=lambda w: w.n[0]); sign('s_arc', 'ARCADIA', e, e.L / 2, A0 + 4.4, 2, (236, 236, 232), d=.4); lab('아카디아', 12195, -585)
# ═════ 리버파크 ═════
m = new('river', '그랜드 워커힐 리버파크', '워커힐리버파크', (12050, -1, -240)); ov = Polygon([(12022, -281), (12040, -289), (12058, -284), (12067, -262), (12085, -226), (12093, -205), (12086, -194), (12070, -191), (12046, -203), (12029, -226), (12019, -255)]).buffer(-6).buffer(12).buffer(-6); inn = ov.buffer(-8); RY = -1
m.prism('granite', 'pav', ov.buffer(5), RY - 8, RY + .6); m.flat('water', ov, RY + 1.0); [m.walls('paint', g, RY, RY + 1.5, '#e8ecec') for g in (ov.buffer(.6),)]; m.flat('paint', ov.buffer(.6).difference(ov), RY + 1.5, col='#e8ecec'); m.prism('paint', 'pav', inn, RY, RY + 1.6, '#e8ecec')
pl = [unary_union([Point(12041, -264).buffer(5.5), Point(12047, -252).buffer(6)]).buffer(1).buffer(-1), box(-9, -5, 9, 5)]; c_, s__ = cos(1.0), sin(1.0); pl[1] = Polygon([(12064 + x * c_ - z * s__, -219 + x * s__ + z * c_) for x, z in box(-9, -5.5, 9, 5.5).exterior.coords]).buffer(-1).buffer(1)
for g in pl: m.prism('paint', 'water', g, RY + 1, RY + 1.9, '#e8ecec')
for i in range(-9, 10):
    for j in range(-5, 6):
        q = V(12053, -238) + V(.42, .9) * i * 4.6 + V(.9, -.42) * j * 4.2
        if inn.buffer(-2.6).contains(Point(q)) and not any(g.buffer(2.2).contains(Point(q)) for g in pl) and i % 3: m.box('paint', q, (.9, -.42), 3, 1.1, RY + 1.6, RY + 2.3, ('#f5f2ea', '#d8cfbc')[i % 2])
for k in range(7): x, z = ov.exterior.interpolate(k / 7, True).coords[0]; m.bar('steel', (x, RY, z), (x, RY + 6.5, z), .18, WH, 4); m.poly('paint', (V(x - 3, RY + 6, z - 3), V(x - 3, RY + 6, z + 3), V(x + 3, RY + 6.6, z + 3), V(x + 3, RY + 6.6, z - 3)), col=('#3d7fb0', '#f2efe6')[k % 2]); m.poly('paint', (V(x + 3, RY + 6.5, z - 3), V(x + 3, RY + 6.5, z + 3), V(x - 3, RY + 5.9, z + 3), V(x - 3, RY + 5.9, z - 3)), col='#c9c6bd')
lab('그랜드 워커힐 리버파크', 12050, -240)
# ═════ 피자힐 ═════ 역피라미드 + W자 콘크리트 골조
m = new('pizza', '피자힐', '워커힐피자힐', (11730, 40, 88)); p = B['pizza']; c = V(p.centroid.x, p.centroid.y); ring = list(p.exterior.coords)[:-1]; ring = ring if p.exterior.is_ccw else ring[::-1]; ZY = 40.; sc = lambda q, k: c + (V(*q) - c) * k
m.prism('dglass', 'paint', Polygon([tuple(sc(q, .42)) for q in ring]), ZY - 3, ZY + 9, rcol=CR)
for a, b in zip(ring, ring[1:] + ring[:1]):       # 기운 벽면: 아래가 좁고 위가 넓다
    lo, hi = .46, 1.; A, B_, C_, D_ = sc(b, lo), sc(a, lo), sc(a, hi), sc(b, hi); T = lambda q, y: V(q[0], y, q[1]); y0, y1 = ZY + 1.5, ZY + 12
    m.quad('conc', T(A, y0), T(B_, y0), T(C_, y1), T(D_, y1)); W0 = lambda t, h_: (lambda k: V(*(lambda l, r: (l[0] + (r[0] - l[0]) * t, y0 + (y1 - y0) * h_, l[1] + (r[1] - l[1]) * t))(sc(b, k), sc(a, k))))(lo + (hi - lo) * h_ + .02)
    for t0, h0, t1, h1_ in ((0, 1, .25, 0), (.25, 0, .5, 1), (.5, 1, .75, 0), (.75, 0, 1, 1)): m.bar('conc', W0(t0, h0), W0(t1, h1_), .85, None, 5)
    w = Wall(m, b, a); w.box('dglass', .6, w.L - .6, ZY + 12, ZY + 17, -1, -.4); [w.box('conc', w.L * i / 8 - .35, w.L * i / 8 + .35, ZY + 12, ZY + 17, -1, 0) for i in range(9)]; w.box('conc', -.5, w.L + .5, ZY + 11, ZY + 12.4, -1, .8)
m.prism('conc', 'seamw', p.buffer(1.6, join_style=2), ZY + 17, ZY + 18.8, para=.5); m.flat('conc', p.buffer(1.6, join_style=2), ZY + 17, up=False); m.prism('beige', 'deck', B['pizza2'], ZY - 3, ZY + 9, para=1.3); w = max(sides(m, p), key=lambda w: w.n[0]); sign('s_pizza', 'PIZZA HILL', w, w.L / 2, ZY + 17.1, 2.2, (196, 58, 40), d=2.6); lab('피자힐', 11729, 84, '식당', 3)
# ═════ 명월관 ═════
m = new('myeong', '명월관', '워커힐명월관', (11905, 20, 250)); p = B['myeong']; MY = 20.; m.walls('stone', p, MY - 10, MY + 4); m.walls('beige', p, MY + 4, MY + 14); m.prism('paint', 'seamw', p.buffer(2, join_style=2), MY + 14, MY + 15.6, WH); m.flat('wood', p.buffer(2, join_style=2), MY + 14, up=False)
for w in sides(m, p): ribbon(w, MY + 4, 2, 5, .2, .12, mull=4); w.box('wood', 0, w.L, MY + 8.7, MY + 9.3, 0, 1.2)
m.box('paint', (11905, 250), (.42, .9), 46, 5, MY + 15.6, MY + 18, '#5b6a72'); gate = V(11862, 269); gu = V(.9, -.42); gn = V(.42, .9)
for s_ in (-1, 1):
    for k in (0, 1): q = gate + gn * 7 * s_ + gu * 8 * k; m.box('granite', q, gu, 2.2, 2.2, MY - 1, MY + 8)
for i in range(8): f = lambda t: (gate + gn * 9 * cos(t), MY + 8 + 5 * sin(t)); t0, t1 = pi * i / 8, pi * (i + 1) / 8; (qa, ya), (qb, yb) = f(t0), f(t1); P = [V(qa[0] - gu[0] * 2, ya, qa[1] - gu[1] * 2), V(qb[0] - gu[0] * 2, yb, qb[1] - gu[1] * 2), V(qb[0] + gu[0] * 12, yb, qb[1] + gu[1] * 12), V(qa[0] + gu[0] * 12, ya, qa[1] + gu[1] * 12)]; n_ = np.cross(P[1] - P[0], P[2] - P[0]); P = P if n_[1] > 0 else P[::-1]; m.poly('paint', P, col='#e4e2da'); m.poly('paint', P[::-1], col='#c9c5ba')
w = Wall(m, gate - gu * 2 - gn * 9, gate - gu * 2 + gn * 9); w = w if w.n @ -gu > 0 else Wall(m, w.q, w.p); w.box('granite', 0, w.L, MY + 6.6, MY + 8.6, -.6, .4); sign('s_myeong', '명 월 관', w, w.L / 2, MY + 6.8, 1.6, (60, 50, 40), d=.6, font=SER); lab('명월관', 11905, 250, '식당', 2)
# ═════ 골프클럽 ═════
m = new('golf', '워커힐 골프클럽', '워커힐골프클럽', (11920, 20, -850)); GY = 20.; fA = PG((11826, -850), (11889, -884), (11932, -806), (11912, -781), (11868, -774)); fB = PG((11903, -884), (12022, -937), (12033, -906), (12010, -842), (11990, -842), (11946, -815)); m.flat('turf', fA, GY + .35); m.flat('dnet', fB, GY + .35); m.flat('lawn', PG((11872, -768), (11912, -779), (11946, -813), (11990, -838), (12006, -830), (11990, -800), (11940, -776), (11890, -763)), GY + .3)
for x, z, r in ((11852, -822, 6), (11880, -845, 5), (11896, -815, 7), (11960, -860, 6), (11985, -885, 6)): m.flat('lawn', ell(x, z, r, r * .7, .5), GY + .45); m.bar('steel', (x, GY, z), (x, GY + 4, z), .12, WH, 4); m.poly('paint', (V(x, GY + 4, z), V(x, GY + 2.8, z), V(x + 2, GY + 3.4, z)), col='#d8362c'); m.poly('paint', (V(x + 2, GY + 3.4, z), V(x, GY + 2.8, z), V(x, GY + 4, z)), col='#d8362c')
p = B['golfclub']; n = 3
for k in range(n + 1): q = p.buffer(1.5 if k == n else 0, join_style=2); m.prism('paint', 'seamw' if k == n else 'deck', q, GY + k * 6.2 - 1, GY + k * 6.2 + (1.4 if k == n else .2), WH); k and m.flat('paint', q, GY + k * 6.2 - 1, up=False, col='#b9bab6')
for w in sides(m, p):
    front = w.n[0] > .5; nb = max(1, round(w.L / 6.4))
    for k in range(n):
        y = GY + k * 6.2 + .2
        if front: [w.box('paint', w.L * i / nb - .2, w.L * i / nb + .2, y, y + 5, -.6, 0, '#c9cccb') for i in range(nb + 1)]; [w.box('gnet' if 0 else 'turf', w.L * (i + .15) / nb, w.L * (i + .85) / nb, y, y + .18, -3.5, -.8) for i in range(nb)]; w.face('dglass', 0, w.L, y, y + 5, -9)
        else: w.box('beige', 0, w.L, y - .2, y + 5, -.5, 0)
N = [(11822, -852), (11846, -865), (11868, -876), (11893, -887), (11918, -895), (11944, -906), (11968, -917), (11995, -928), (12023, -940)]; Ss = [(11876, -762), (11892, -764), (11914, -773), (11939, -788), (11964, -803), (11986, -817), (12010, -833), (12034, -903)]; HP = 60.
def mast(x, z, h=HP):       # 네모 트러스 기둥
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): m.bar('steel', (x + a, GY - 1, z + b), (x + a * .7, GY + h, z + b * .7), .2, '#b9c0c5', 4)
    for k in range(10):
        y0, y1 = GY + h * k / 10, GY + h * (k + 1) / 10
        for i, (a, b) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): a2, b2 = ((1, -1), (1, 1), (-1, 1), (-1, -1))[i]; m.bar('steel', (x + a, y0, z + b), (x + a2 * .9, y1, z + b2 * .9), .12, '#b9c0c5', 3)
[mast(*q) for q in N + Ss]
def nets(L):
    for a, b in zip(L, L[1:]):
        for m_, y0, y1 in (('gnet', 1.5, 13), ('wnet', 13, HP)): P = [V(a[0], GY + y0, a[1]), V(b[0], GY + y0, b[1]), V(b[0], GY + y1, b[1]), V(a[0], GY + y1, a[1])]; m.poly(m_, P)
        for y in (HP, HP * .6): m.bar('steel', (a[0], GY + y, a[1]), (b[0], GY + y, b[1]), .3, '#b9c0c5', 4)
nets(N); nets(N[-1:] + Ss[::-1]); [m.bar('steel', (a[0], GY + HP, a[1]), (b[0], GY + HP, b[1]), .3, '#b9c0c5', 4) for a, b in zip(N[2:], Ss[1:])]
m.box('solar', (11930, -834), (.45, .9), 22, 7, GY, GY + 3.2); m.box('paint', (11914, -852), (.5, .86), 9, 5, GY, GY + 5, '#4a4d50'); w = max(sides(m, p), key=lambda w: w.n[1]); sign('s_golf', 'WALKERHILL GOLF CLUB', w, w.L / 2, GY + 12, 2.4, (40, 74, 56), d=.4, L=17); gs = Wall(m, (11994, -742), (12006, -748)); gs = gs if gs.n[1] > 0 else Wall(m, gs.q, gs.p); yy = g1(12000, -742); gs.box('granite', 0, gs.L, yy - 1, yy + 3.4, -.5, .5); sign('s_golf2', '워커힐 골프클럽', gs, gs.L / 2, yy + .9, 1.7, (40, 74, 56), d=.65, L=11); lab('워커힐 골프클럽', 11900, -840, '체육관', 3)
# ═════ 애스톤하우스와 빌라 ═════
m = new('aston', '애스톤하우스', '애스톤하우스', (12290, 24.5, -965)); AY = 24.5; p = B['aston']; m.walls('stone', p, AY - 8, AY + 2.5); m.walls('beige', p, AY + 2.5, AY + 13)
for w in sides(m, p):
    if w.L < 20: n = 3
    n = max(2, round(w.L / 7)); [(w.face('dglass', w.L * (i + .5) / n - 2, w.L * (i + .5) / n + 2, AY + 1.5, AY + 10.5, .12), w.box('paint', w.L * (i + .5) / n - 2.4, w.L * (i + .5) / n + 2.4, AY + 10.5, AY + 11.3, 0, .7, WH), w.box('paint', w.L * i / n - .5, w.L * i / n + .5, AY - .5, AY + 13, 0, .8, WH)) for i in range(n)]; w.box('paint', w.L - .5, w.L + .5, AY - .5, AY + 13, 0, .8, WH)
m.hip('seamb', p, AY + 13, 11, 2.2); wing = PG((12261, -957), (12271, -962), (12278, -951), (12264, -944)); m.prism('beige', 'seamb', wing, AY - 2, AY + 7); m.hip('seamb', wing, AY + 7, 4.5, 1.2); m.box('paint', (12262, -978), (.5, .86), 9, 6, AY - 1, AY + 6, WH)
terr = PG((12292, -998), (12302, -1001), (12325, -946), (12318, -943)); m.prism('granite', 'granite', terr, AY - 8, AY + .8); lawn = PG((12302, -1001), (12324, -1009), (12345, -980), (12338, -958), (12319, -957)); m.prism('stone', 'dry', lawn, AY - 9, AY + .7); railing(m, [(12302, -1002), (12324, -1010), (12346, -980), (12339, -956), (12326, -945)], AY + .7, 1.9, '#e6e6e2')
for q in ((12322, -1003), (12334, -990), (12341, -977)): m.prism('paint', 'lawn', ell(*q, 2.2, 2.2, 0, 10), AY, AY + 3.2, '#5c7c40')
w = min(sides(m, p), key=lambda w: w.n[0]); w.box('paint', w.L / 2 - 6, w.L / 2 + 6, AY + 6.2, AY + 7.4, 0, 8, WH); [w.box('paint', w.L / 2 + s_ - .5, w.L / 2 + s_ + .5, AY - 1, AY + 6.2, 6.6, 7.6, WH) for s_ in (-5, 5)]; sign('s_aston', 'ASTON HOUSE', w, w.L / 2, AY + 7.5, 1.9, (90, 70, 46), d=7.9, font=SER)
p = B['astonhall']; m.prism('beige', 'seamr', p, AY - 2, AY + 8); m.hip('seamr', p, AY + 8, 6, 1.4); [w.face('dglass', 2, w.L - 2, AY + 2, AY + 6.5, .12) for w in sides(m, p) if w.L > 12]
ring_ = ell(12252, -943, 7.5, 9, .2); m.prism('granite', 'lawn', ring_, AY - .5, AY + 1); lab('애스톤하우스', 12288, -965, '기타', 2)
m = new('villas', '워커힐 빌라', '워커힐빌라', (12182, 31.5, -823))
def vil(k, y, fl, roof='seamw', wm='beige'):
    p = B[k]; m.walls('stone', p, y - 9, y); m.prism(wm, roof, p, y, y + 5.4 * fl, para=.8, pcol=WH); m.prism('paint', roof, p.buffer(1.3, join_style=2), y + 5.4 * fl, y + 5.4 * fl + 1, WH); m.flat('paint', p.buffer(1.3, join_style=2), y + 5.4 * fl, up=False, col='#a9a498')
    for w in sides(m, p): w.L > 5 and [w.face('dglass', w.L * .12, w.L * .88, y + f * 5.4 + 1, y + f * 5.4 + 4.4, .12) for f in range(fl)]; w.L > 10 and [w.box('wood', w.L * .1, w.L * .9, y + f * 5.4 + .1, y + f * 5.4 + .6, 0, 1.6) for f in range(1, fl)]
for k, y, fl in (('v1', 27.5, 2), ('v2', 31.5, 2), ('v3', 25.5, 1), ('v4', 32, 2), ('v5', 35.5, 2), ('pearl', 37, 2)): vil(k, y, fl)
vil('sapph', 38, 2, 'seamg', 'granite'); lab('사파이어빌라', 12078, -752, '숙박', 2); lab('펄빌라', 12061, -656, '숙박', 2)
# ═════ 포레스트파크 · 서쪽 집 ═════
m = new('forest', '그랜드 워커힐 포레스트파크', '워커힐포레스트파크', (11795, 44, -600)); p = B['forest']; FY = 44.; m.prism('stone', 'rpav', p, FY - 6, FY + .5); lw_ = PG((11778, -590), (11808, -636), (11842, -606), (11812, -575), (11800, -562)); m.flat('lawn', lw_, FY + .7)
for x, z, r in ((11737, -588, 5.5), (11742, -597, 6), (11750, -606, 6), (11759, -613, 6), (11768, -621, 6), (11780, -629, 8.5), (11791, -642, 6), (11801, -652, 5.5), (11744, -578, 6)): [m.poly('paint', (V(x + r * cos(t1), FY + .5, z + r * sin(t1)), V(x + r * cos(t0), FY + .5, z + r * sin(t0)), V(x, FY + .5 + r * 1.7, z)), col='#f1ede2') for t0, t1 in zip(np.linspace(0, 2 * pi, 9), np.linspace(0, 2 * pi, 9)[1:])]; m.poly('paint', (V(x + r * .80, FY + .6, z + 1.9), V(x + r * .80 + .2, FY + .6, z - 1.9), V(x + r * .42, FY + .5 + r * .9, z)), col='#6f5b44'); [m.bar('wood', (x, FY + r * 1.6, z), (x + cos(t) * .9, FY + 1.3 + r * 1.95, z + sin(t) * .9), .12, None, 4) for t in (0, 2, 4)]
for x, z in ((11752, -587), (11766, -573)):
    for j in range(4):
        for t0, t1 in zip(np.linspace(0, 2 * pi, 13), np.linspace(0, 2 * pi, 13)[1:]): a0, a1 = j * pi / 8, (j + 1) * pi / 8; f = lambda t, a: V(x + 5.5 * cos(a) * cos(t), FY + .5 + 5.5 * sin(a), z + 5.5 * cos(a) * sin(t)); m.quad('paint', f(t1, a0), f(t0, a0), f(t0, a1), f(t1, a1), col='#eceff0')
for k in range(8): x, z = 11786 + k * 4.2, -580 - k * 0.5; x, z = 11773 + k * 4.5, -596 - k * 5.2; m.prism('paint', 'paint', ell(x, z, 2.1, 2.1, 0, 8), FY + 4, FY + 4.5, '#4c4b48'); m.bar('steel', (x, FY, z), (x, FY + 4, z), .14, '#4c4b48', 4); m.box('wood', (x + 2.4, z + 1), (.6, .8), 2.2, 1.6, FY + .5, FY + 1.7)
m.box('seamr', (11838, -631), (.75, .66), 27, 7, FY, FY + 6); m.box('paint', (11838, -631), (.75, .66), 27.6, 7.6, FY + 6, FY + 6.6, WH); p = B['fhouse']; m.prism('granite', 'seamg', p, 36, 51, para=.8); [w.face('dglass', 2, w.L - 2, 43, 48.5, .12) for w in sides(m, p) if w.L > 10]; w = max(sides(m, B['forest']), key=lambda w: w.n[0] - w.n[1]); sign('s_forest', 'FOREST PARK', Wall(m, (11812, -652), (11822, -642)) if Wall(m, (11812, -652), (11822, -642)).n[0] > 0 else Wall(m, (11822, -642), (11812, -652)), 7, FY + 5.5, 2, (70, 96, 62), d=.2); [m.bar('wood', (x, FY - 1, z), (x, FY + 8, z), .35, None, 6) for x, z in ((11812, -652), (11822, -642))]; m.bar('wood', (11812, FY + 8, -652), (11822, FY + 8, -642), .4, None, 6)
p = B['west']; WY = 52.; m.prism('rbrick', 'seamb', p, WY - 6, WY + 11); m.hip('seamb', p, WY + 11, 7, 1.8); [(ribbon(w, WY, 2, 5.3, .3, .2), w.L > 30 and w.n[0] > 0 and w.box('paint', 0, w.L, WY + 5, WY + 5.8, 0, 2.2, WH)) for w in sides(m, p) if w.L > 8]; m.flat('dry', PG((11626, -575), (11655, -598), (11660, -546), (11608, -546)), WY + .3); lab('그랜드 워커힐 포레스트파크', 11795, -600, '공원')
# ═════ 아차산로 아래 강변 시설 ═════
m = new('lower', '강변 시설', '워커힐강변시설', (12240, -31, -230))
for k, y, h_, wm, rm in (('f1', -31, 9, 'conc', 'greenf'), ('f2', -31, 12, 'conc', 'teal'), ('f3', -27.5, 6, 'conc', 'seamw'), ('f4', -30, 5, 'beige', 'seamb')):
    p = B[k]; m.prism(wm, rm, p, y - 5, y + h_, para=.8); [(w.face('dglass', 1.5, w.L - 1.5, y + h_ * .5, y + h_ * .8, .12), [w.box('paint', w.L * i / max(1, round(w.L / 8)) - .3, w.L * i / max(1, round(w.L / 8)) + .3, y, y + h_, 0, .4, CR) for i in range(max(1, round(w.L / 8)) + 1)]) for w in sides(m, p) if w.L > 10]
m.prism('conc', 'pav', PG((12182, -403), (12228, -397), (12216, -304), (12180, -307)), -34, -28.7); m.box('solar', (12206, -410), (1, .1), 24, 8, -29, -24); m.box('paint', (12240, -396), (1, .15), 26, 9, -29, -23, '#5f8fc0')
# ═════ 옹벽·난간·바위 ═════
m = new('wall', '아차산로 옹벽', '워커힐옹벽', (12120, -22, -250))
for key, a, b, hw in WALLS:
    r = RD[key]; d0, d1 = r.line.project(Point(a)), r.line.project(Point(b)); off = r.w / 2 + r.sw + 1.7; ds = np.arange(d0, d1 + .1, 6); tall = hw > 12; prev = None
    for d in ds:
        p, n, t = side(r, d, off); e_ = min(1, (d - d0) / 14 + .15, (d1 - d) / 14 + .15); y = float(r.h(*p)[0]); q = (p, n, y, hw * max(e_, .1) + .9)
        if prev is not None:
            (p0, n0, y0, h0), (p1, n1, y1, h1_) = prev, q; T = lambda p, n, k, y: V(p[0] + n[0] * k, y, p[1] + n[1] * k); mt = 'conc' if tall else 'stone'; st = 3 if tall else 1
            for s_ in range(st): k0 = s_ * 1.3; f0, f1 = s_ / st, (s_ + 1) / st; m.quad(mt, T(p0, n0, k0, y0 - 3 * (s_ == 0) + h0 * f0), T(p1, n1, k0, y1 - 3 * (s_ == 0) + h1_ * f0), T(p1, n1, k0, y1 + h1_ * f1), T(p0, n0, k0, y0 + h0 * f1)) if np.cross(T(p1, n1, 0, 0) - T(p0, n0, 0, 0), V(0, 1, 0)) @ V(n0[0], 0, n0[1]) < 0 else m.quad(mt, T(p1, n1, k0, y1 - 3 * (s_ == 0) + h1_ * f0), T(p0, n0, k0, y0 - 3 * (s_ == 0) + h0 * f0), T(p0, n0, k0, y0 + h0 * f1), T(p1, n1, k0, y1 + h1_ * f1)); k1 = (k0 + 1.3) if s_ < st - 1 else k0 + 4.2; P = [T(p0, n0, k0, y0 + h0 * f1), T(p1, n1, k0, y1 + h1_ * f1), T(p1, n1, k1, y1 + h1_ * f1), T(p0, n0, k1, y0 + h0 * f1)]; P = P if np.cross(P[1] - P[0], P[2] - P[0])[1] > 0 else P[::-1]; m.poly('paint', P, col='#b9b3a6')
            m.bar('steel', T(p0, n0, .8 + (st - 1) * 1.3, y0 + h0 + 1.8), T(p1, n1, .8 + (st - 1) * 1.3, y1 + h1_ + 1.8), .12, '#7f9a88', 4); m.bar('steel', T(p0, n0, .8 + (st - 1) * 1.3, y0 + h0), T(p0, n0, .8 + (st - 1) * 1.3, y0 + h0 + 1.9), .12, '#7f9a88', 4)
        prev = q
def low(key, d0, d1, s_, h_=1.7, mat='stone'):       # 단지 길 위쪽 낮은 돌담
    r = RD[key]; L = [side(r, d, s_ * (r.w / 2 + r.sw + 1.6)) for d in np.arange(d0, d1, 7)]; c = [tuple(q[0]) for q in L]
    for a, b in zip(c, c[1:]): u = V(b[0] - a[0], b[1] - a[1]); y = max(g1(*a), g1(*b)); m.box(mat, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), u, np.hypot(*u) + .4, 1.1, y - 4, y + h_)
low('D1', 30, 330, 1); low('D1', 60, 300, -1, 1.1); low('D2', 40, 470, 1); low('GO', 30, 215, -1, 2.2); low('S1', 70, 190, 1, 1.8); low('S2', 10, 180, 1, 1.4); low('DG', 130, 620, 1, 1.5)
def rock(c, r, seed):      # 리버파크 아래 바위
    R = np.random.default_rng(seed); ph = (1 + 5 ** .5) / 2; P = np.array([(a, b, 0) for a in (-1, 1) for b in (-ph, ph)] + [(0, a, b) for a in (-1, 1) for b in (-ph, ph)] + [(b, 0, a) for a in (-1, 1) for b in (-ph, ph)], float); P /= np.linalg.norm(P[0]); P = P * R.uniform(.75, 1.2, (12, 1)) * r * V(1, .7, 1)
    from scipy.spatial import ConvexHull
    for t in ConvexHull(P).simplices: a, b, d = P[t]; a, b, d = (a, b, d) if np.cross(b - a, d - a) @ (a + b + d) > 0 else (a, d, b); m.poly('paint', (a + c, b + c, d + c), col=rng.choice(('#c3b295', '#b3a184', '#a89a82')))
for i in range(26): x, z = 12100 + rng.uniform(-9, 22) * .8 + i * .55, -178 + i * 3.6; r = rng.uniform(4, 7.5); rock(V(x, g1(x, z) + r * .1, z), r, i)
# ── 쓰기 ──
MOD.append(['워커힐 간판', '워커힐간판', 11930, -60, LOB, 'signs']); GL['signs'] = SG
for q in MOD: GL[q[5]].write(f'{OUT}/{q[1]}.glb')
json.dump(dict(models=MOD, labels=LAB), open(os.path.join(HERE, 'places.json'), 'w'), ensure_ascii=False, indent=0)
