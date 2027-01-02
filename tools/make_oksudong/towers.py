# 아파트 동 — 동마다 GLB 하나. 자리는 스카이뷰 지붕 네 귀퉁이에서 잰 가운데선(px)과 폭, 앞면은 a→b로 갈 때 오른쪽
from layout import *
from textures import *
import zlib
PADH = {n: h for n, g, h, m in PD}
# 단지별 모양: 앞 무늬, 뒤 무늬, 계단칸 무늬, 복도 무늬, 옆벽(무늬, 색), 지붕, 기둥색, 현관, 표시 글자
ST = dict(
    kd=dict(f='kd_f', b='kd_b', s='kd_s', c='kd_c', side=('plainw', '#f4f1e8'), roof='roof_g', pop='#ece9df', fin='#efece3', can='tile', trim='#e7dfc8'),
    gr=dict(f='gr_f', b='gr_b', s='gr_s', c=None, side=('plainw', '#dedad5'), roof='roof_w', pop='#dcd8d3', fin='#e4e1dd', can='gable', low=('gr_l', 5, '#a89587'), trim='#f0f0ee'),
    ss=dict(f='ss_f', b='ss_b', s='ss_s', c='ss_c', side=('flute', '#ffffff'), roof='roof_r', pop='#ddd6c3', fin='#e1dac7', can='arch', trim='#eeeae0'),
    hh=dict(f='hh_f', b='hh_b', s='hh_s', c='hh_c', side=('plainw', '#d5b78f'), roof='roof_g', pop='#c9ad86', fin='#e9e5db', can='flat', trim='#ecebe6'),
    oh=dict(f='oh_f', b='oh_b', s='oh_s', c='kd_c', side=('plainw', '#eee9de'), roof='roof_c', pop='#dfd8c9', fin='#f3f1eb', can='slab', trim='#efece4', lift=1),
    sy=dict(f='sb_yf', b='sb_b', s='sb_s', c=None, side=('stucco', '#cfc9ae'), roof='roof_g', pop='#dcd8b4', fin='#dedbcb', can=None, trim='#d9d5c2'),
    sp=dict(f='sb_pf', b='sb_b', s='sb_s', c=None, side=('stucco', '#d3a791'), roof='roof_g', pop='#dfa68e', fin='#ead9cd', can=None, trim='#d9d5c2'),
    vh=dict(f='vh_f', b='vh_b', s='vh_b', c=None, side=('ystone', '#ffffff'), roof='vtile', pop='#e6e2c8', fin='#dcd8b8', can='vbrick', trim='#d6d2b2'),
    go=dict(f='go_f', b='oh_b', s='kd_s', c='kd_c', side=('plainw', '#f6f5f0'), roof='roof_g', pop='#f0f0ec', fin='#f2f1ec', can='flat', trim='#efeee9', strip='#3f9c86'))
# 이름: (모양, 단 이름, 층수, 복도식?, 표시(단지, 동), [(ax, ay, bx, by, 폭px, 들쭉날쭉)…])
T = {
 '극동1동': ('kd', 'k1', 15, 0, ('극동', '1'), [(551, 716, 723, 541, 37, (0, 1.2, 0))]), '극동2동': ('kd', 'k2', 15, 0, ('극동', '2'), [(874, 385, 1044, 210, 38, (0, -1.2, 1.0))]),
 '극동3동': ('kd', 'k3', 15, 0, ('극동', '3'), [(692, 859, 854.5, 691, 38, (0, 1.2, 0))]), '극동4동': ('kd', 'k4', 15, 0, ('극동', '4'), [(991, 550, 1154.5, 382, 39, (0, 1.2, -.6))]),
 '극동5동': ('kd', 'k5', 15, 0, ('극동', '5'), [(787, 603, 915, 474, 36, (0, 1.0, 0))]), '극동6동': ('kd', 'k6', 15, 0, ('극동', '6'), [(922, 744, 1049, 614, 35, (0, 1.0, 0))]),
 '극동7동': ('kd', 'k7', 13, 1, ('극동', '7'), [(1124.5, 675, 1206, 625, 34, (0,)), (1206, 625, 1315, 512, 34, (0,)), (1315, 512, 1364, 424, 34, (0,))]), '극동8동': ('kd', 'k8', 13, 1, ('극동', '8'), [(801, 1003, 836.5, 972, 34, (0,)), (836.5, 972, 928, 883, 34, (0,)), (928, 883, 949, 850, 34, (0,))]),
 '극동그린101동': ('gr', 'g101', 16, 0, ('극동그린', '101'), [(384, 1133, 371, 908, 37, (0, .8, 0)), (380, 885, 452, 805, 35, (0,))]), '극동그린102동': ('gr', 'g102', 18, 0, ('극동그린', '102'), [(573, 1085, 570, 976, 38, (0,)), (562, 966, 595, 936, 35, (0,))]),
 '극동그린103동': ('gr', 'g103', 17, 0, ('극동그린', '103'), [(419, 1150, 528, 1150, 32, (0,))]), '극동그린104동': ('gr', 'g104', 18, 0, ('극동그린', '104'), [(599, 1243, 597, 1153, 37, (0,))]), '극동그린105동': ('gr', 'g105', 18, 0, ('극동그린', '105'), [(638, 1130, 758, 1127, 38, (0,))]),
 '옥수삼성101동': ('ss', 'm101', 15, 1, ('삼성', '101'), [(1172, 994, 1284, 920, 33, (0,)), (1302, 905, 1312, 822, 33, (0,)), (1310, 930, 1357, 964, 33, (0,))]), '옥수삼성102동': ('ss', 'm102', 17, 1, ('삼성', '102'), [(1435, 930, 1500, 1030, 33, (0,))]),
 '옥수삼성103동': ('ss', 'm103', 20, 1, ('삼성', '103'), [(1439, 1145, 1549, 1072, 33, (0,))]), '옥수삼성104동': ('ss', 'm104', 20, 1, ('삼성', '104'), [(1580, 1094, 1668, 1229, 33, (0,))]),
 '옥수삼성105동': ('ss', 'm105', 19, 0, ('삼성', '105'), [(1431, 846, 1553, 765, 34, (0, .8)), (1578, 762, 1660, 898, 34, (0, .8))]), '옥수삼성106동': ('ss', 'm106', 18, 0, ('삼성', '106'), [(1608, 735, 1708, 669, 33, (0,)), (1560, 686, 1579, 726, 32, (0,))]),
 '옥수삼성107동': ('ss', 'm107', 15, 0, ('삼성', '107'), [(1829, 791, 1751, 668, 33, (0, .8)), (1749, 638, 1827, 590, 30, (0,))]), '옥수삼성108동': ('ss', 'm108', 20, 0, ('삼성', '108'), [(1569, 1029, 1706, 941, 32, (0, .8))]),
 '옥수삼성109동': ('ss', 'm109', 20, 0, ('삼성', '109'), [(1735, 924, 1871, 835, 32, (0, .8))]), '옥수삼성110동': ('ss', 'm110', 18, 0, ('삼성', '110'), [(1740, 965, 1784, 1032, 33, (0,))]), '옥수삼성111동': ('ss', 'm111', 12, 1, ('삼성', '111'), [(1430, 1345, 1648, 1372, 30, (0, .8)), (1538, 1346, 1542, 1301, 33, (0,))]),
 '한남하이츠1동': ('hh', 'a1', 12, 1, ('한남하이츠', '1'), [(1918, 2129, 1898, 1969, 41, (0,))]), '한남하이츠2동': ('hh', 'a2', 13, 0, ('한남하이츠', '2'), [(1744, 1982, 1726, 1740, 41, (0, .9, 0))]), '한남하이츠3동': ('hh', 'a3', 12, 1, ('한남하이츠', '3'), [(1533, 1922, 1523, 1772, 40, (0,))]),
 '한남하이츠5동': ('hh', 'a5', 12, 0, ('한남하이츠', '5'), [(1540, 1732, 1692, 1720, 36, (0,))]), '한남하이츠6동': ('hh', 'a6', 13, 1, ('한남하이츠', '6'), [(1861, 1698, 1850, 1552, 40, (0,))]), '한남하이츠7동': ('hh', 'a7', 12, 0, ('한남하이츠', '7'), [(1696, 1537, 1816, 1525, 32, (0,))]),
 '한남하이츠8동': ('hh', 'a8', 12, 1, ('한남하이츠', '8'), [(1261, 1720, 1485, 1703, 38, (0, .6, 0))]), '한남하이츠9동': ('hh', 'a9', 12, 1, ('한남하이츠', '9'), [(1092, 1684, 1243, 1675, 34, (0,))]),
 '옥수하이츠101동': ('oh', 'h101', 13, 0, ('옥수하이츠', '101'), [(2076, 2217, 2174, 2004, 33, (0, .7))]), '옥수하이츠102동': ('oh', 'h102', 14, 0, ('옥수하이츠', '102'), [(2228, 1928, 2227, 1854, 35, (0,)), (2242, 1851, 2241, 1792, 33, (0,)), (2256, 1790, 2255, 1714, 34, (0,))]),
 '옥수하이츠103동': ('oh', 'h_e', 14, 0, ('옥수하이츠', '103'), [(2269, 1614, 2332, 1612, 34, (0,)), (2332, 1599, 2406, 1597, 34, (0,))]), '옥수하이츠104동': ('oh', 'h_e', 15, 0, ('옥수하이츠', '104'), [(2450, 1536, 2450, 1460, 37, (0,))]), '옥수하이츠105동': ('oh', 'h_e', 14, 0, ('옥수하이츠', '105'), [(2343, 1444, 2343, 1375, 37, (0,))]),
 '옥수하이츠106동': ('oh', 'h106', 15, 0, ('옥수하이츠', '106'), [(2096, 1985, 2094, 1830, 36, (0,))]), '옥수하이츠107동': ('oh', 'h107', 16, 0, ('옥수하이츠', '107'), [(1998, 1742, 2180, 1736, 36, (0,))]), '옥수하이츠108동': ('oh', 'h108', 16, 0, ('옥수하이츠', '108'), [(2000, 1580, 2181, 1572, 35, (0,))]),
 '옥수하이츠109동': ('oh', 'h109', 15, 0, ('옥수하이츠', '109'), [(2261, 1559, 2259, 1484, 36, (0,))]), '옥수하이츠110동': ('oh', 'h110', 14, 1, ('옥수하이츠', '110'), [(2010, 1410, 2200, 1402, 32, (0,))]),
 '시범1동': ('sp', 's1', 5, 0, ('시범', '1'), [(1367, 2063, 1265, 1927, 25, (0,))]), '시범2동': ('sp', 's2', 5, 0, ('시범', '2'), [(1309, 2093, 1213, 1988, 23, (0,))]), '시범3동': ('sy', 's3', 5, 0, ('시범', '3'), [(1258, 2143, 1163, 2030, 22, (0,))]), '시범4동': ('sy', 's4', 5, 0, ('시범', '4'), [(1105, 1953, 1250, 1904, 22, (0,))]),
 '한남하이츠빌라1동': ('vh', 'v1', 3, 0, ('한남하이츠', '1'), [(716, 1810, 591, 1696, 40, (0,))]), '한남하이츠빌라2동': ('vh', 'v2', 3, 0, ('한남하이츠', '2'), [(570, 1670, 476, 1525, 42, (0,))]), '한남하이츠빌라3동': ('vh', 'v3', 3, 0, ('한남하이츠', '3'), [(615, 1576, 802, 1759, 40, (0,))]),
 '극동옥정아파트': ('go', 'gd', 8, 1, ('극동옥정', ''), [(1443, 1502, 1588, 1520, 32, (0,)), (1463, 1504, 1461, 1470, 34, (0,))]),
}
def label(name, t, n, c='#4a4f58'):                       # 옆벽 글자
    k = 'lbl_' + name
    @tex(k, (1, 1), .8, 0, 'mask', q=90)
    def _():
        i = Image.new('RGBA', (512, 512), hx(c) + (0,)); d = D(i); col = hx(c) + (255,); s = 150 if len(t) < 4 else 108 if len(t) < 6 else 92; d.text((256, 130), t, font=font(s, FB), fill=col, anchor='mm'); d.text((256, 350), n, font=font(300 if len(n) < 2 else 225, FK), fill=col, anchor='mm'); return i.resize((256, 256), Image.LANCZOS)
    return k
def stretch(F, m, L0, H_, W, FH, w, u0=0., y0=0., x0=0., x1=None, ph=0):   # 외벽 무늬를 폭 W 단위로 늘려 붙인다. 세대 무늬의 x0~x1만
    x1 = W if x1 is None else x1; p = -ph / NF; q = p - H_ / (NF * FH); F.face(m, u0, u0 + L0, y0, y0 + H_, w, [(x0 / W, p), (x1 / W, p), (x1 / W, q), (x0 / W, q)])
def canopy(F, u, st, wd=3.6):
    k = st['can']; G = F.sub(u)
    if k == 'tile':
        w = 4.4; G.box('stucco', -w / 2, w / 2, 0, 2.7, 0, 2.5, '#efece3'); G.face('win', -.1, 1.5, .1, 2.35, 2.52, wuv('gdoor')); G.face('win', -1.9, -.3, .9, 2.3, 2.52, wuv('w1'))
        a, b, h0, h1 = w / 2 + .45, 3.0, 2.68, 3.75; A_, B_, C_, D_ = (-a, h0, b), (a, h0, b), (a, h0, -.1), (-a, h0, -.1); R0, R1 = (-a + 1.3, h1, 1.1), (a - 1.3, h1, 1.1); t = TEX['tile'][1]
        q = lambda P, n: G.M.add('tile', [G.p(*p) for p in P], [((p[0] if abs(P[0][0] - P[1][0]) > .1 else p[2]) / t[0], -(p[1] + abs(p[2]) * .3) / t[1]) for p in P], W1, [(0, 1, 2), (0, 2, 3)][:n]); q([A_, B_, R1, R0], 2); q([B_, C_, R1], 1); q([C_, D_, R0, R1], 2); q([D_, A_, R0], 1); G.box('stucco', -a, a, h0 - .22, h0, -.1, b, '#e9e5da', 'flrd')
    elif k == 'gable':
        for s_ in (-1, 1): x = s_ * 1.9; G.box('stucco', x - .18, x + .18, 0, 2.9, 0, 3.4, '#c9bfb4')
        G.face('win', -1.1, 1.1, .1, 2.4, .05, wuv('gdoor')); G.quad('paint', (-2.3, 2.9, 3.6), (0, 3.7, 3.6), (0, 3.7, 0), (-2.3, 2.9, 0), col='#7c4a40'); G.quad('paint', (0, 3.7, 3.6), (2.3, 2.9, 3.6), (2.3, 2.9, 0), (0, 3.7, 0), col='#874f43'); G.M.add('paint', [G.p(-2.3, 2.9, 3.6), G.p(2.3, 2.9, 3.6), G.p(0, 3.7, 3.6)], [(0, 0)] * 3, lin('#d5cdc4'), [(0, 1, 2)])
    elif k == 'arch':
        G.face('win', -1.2, 1.2, .1, 2.5, .05, wuv('gdoor')); [G.cyl('paint', s_ * 1.7, 1.7, 0, 3.1, .17, n=8, col='#3c86b8') for s_ in (-1, 1)]
        P = [(1.9 * sin(a), 2.9 + 1.1 * cos(a)) for a in np.linspace(0, pi / 2, 6)]; [G.quad('metal', (-2.1, b[1], b[0]), (2.1, b[1], b[0]), (2.1, a[1], a[0]), (-2.1, a[1], a[0]), col='#2f7d78') for a, b in zip(P, P[1:])]; [G.M.add('metal', [G.p(s_ * 2.1, 2.9, 0)] + [G.p(s_ * 2.1, p[1], p[0]) for p in P], [(0, 0)] * 7, lin('#2a6b68'), [((0, i + 2, i + 1) if s_ > 0 else (0, i + 1, i + 2)) for i in range(5)]) for s_ in (-1, 1)]
    elif k in ('flat', 'slab'):
        c = '#3d6ea3' if k == 'flat' else '#b07a4c'; G.face('win', -1.1, 1.1, .1, 2.4, .05, wuv('gdoor')); G.box('paint', -2.0, 2.0, 2.65, 2.95, 0, 2.2, c, 'flrtd'); [G.box('stucco', x - .12, x + .12, 0, 2.65, 1.8, 2.05, '#e6e3da', 'flrb') for x in (-1.8, 1.8)]
    elif k == 'vbrick':
        G.box('br_r', -1.7, 1.7, 0, 2.8, 0, 1.5); G.face('win', -.8, .8, .05, 2.3, 1.52, wuv('gdoor')); G.box('tile', -1.95, 1.95, 2.8, 3.05, 0, 1.8, None, 'flrt')
def parapet(F, L0, W, y, h, c, m='plainw', back=0., t=.22):
    F.box(m, 0, L0, y, y + h, -t, 0, c, 'fbt'); F.box(m, 0, L0, y, y + h, -W, -W + t, c, 'fbt'); F.box(m, 0, t, y, y + h, -W, 0, c, 'lrt'); F.box(m, L0 - t, L0, y, y + h, -W, 0, c, 'lrt')
def block(F, L0, W, nf, st, cor, seed, name, ends=(1, 1), jog=(0,), lab=None):
    """한 줄기: F는 앞면 왼쪽 아래(앞 = 밖). 안쪽 깊이 W"""
    r = random.Random(seed); U, FH, pops, base = FAC[st['f']]; Sw = 2.6; villa = st['can'] == 'vbrick'; H_ = nf * FH; sm, sc = st['side']; low = st.get('low'); D0 = -2.6      # 땅 밑으로 더 내린 벽
    if cor: n = max(1, round(L0 / U)); groups = [(i, 1) for i in range(n)]; k = L0 / (n * U); gl = [U * k] * n; sw = 0
    else: n = max(1, round(L0 / (2 * U + Sw))); k = L0 / (n * (2 * U + Sw)); gl = [(2 * U + Sw) * k] * n; sw = Sw * k
    if L0 < 1.5 * U and not cor: n = 1; sw = Sw; k = (L0 - Sw) / (2 * U); gl = [L0]
    u = 0.; J = [jog[int(i * len(jog) / n)] for i in range(n)]
    for i in range(n):
        g = gl[i]; j = J[i]; G = F.sub(u, 0, j); prevj = J[i - 1] if i else None; nxt = J[i + 1] if i + 1 < n else None
        units = [(0., g)] if cor else [(0., (g - sw) / 2), ((g + sw) / 2, (g - sw) / 2)]
        for a, w_ in units:
            ph = r.randrange(NF); q = w_ / U; parts = [(0, H_, st['f'], sc if sm != 'ystone' else None)] if not low else [(0, low[1] * FH, low[0], None), (low[1] * FH, H_ - low[1] * FH, st['f'], None)]
            for y0, h, m, _ in parts:
                stretch(G, m, w_, h, U, FH, 0, a, y0, ph=ph)
                pc = low[2] if low and m == low[0] else st['pop']
                for x0, x1 in pops:                       # 발코니 칸은 .45m 튀어나온다
                    stretch(G, m, (x1 - x0) * q, h, U, FH, .45, a + x0 * q, y0, x0, x1, ph); G.box('paint', a + x0 * q, a + x1 * q, y0, y0 + h, 0, .45, pc, 'lr' + ('t' if y0 + h > H_ - .1 else '') + ('d' if y0 == 0 else ''))
            rl, rc = {'kd_f': ('rail_y2', '#b99a45'), 'hh_f': ('rail_d', None), 'ss_f': ('rail_w', None), 'gr_f': ('rail_w', '#aab2b0'), 'oh_f': ('rail_y2', '#a48d60'), 'vh_f': ('rail_d', '#b09070'), 'go_f': ('rail_w', None)}.get(st['f'], (None, None))
            for f_ in range(nf):                          # 층마다 바닥판 끝과 난간, 더러 실외기
                y = f_ * FH
                for x0, x1 in pops:
                    u0, u1 = a + x0 * q, a + x1 * q
                    if f_: G.box('paint', u0 - .05, u1 + .05, y - .14, y + .06, .45, .62, st['pop'], 'ftd')
                    if rl: G.face(rl, u0 + .05, u1 - .05, y + .24, y + 1.2, .6, [(0, 1), (round((u1 - u0) / 2), 1), (round((u1 - u0) / 2), 0), (0, 0)], rc)
                if r.random() < .5 and not villa: x = a + (pops[0][1] + .5) * q; G.box('acbox', x, x + .8, y + .3, y + .95, .06, .4, None, 'flrt')
        if not cor:                                        # 계단칸: 앞으로 나온 기둥 둘 사이에 들어간 벽
            a = (g - sw) / 2; stretch(G, st['s'], sw, H_, FAC[st['s']][0], FH, -.5, a, 0); fc = st['fin']
            if st.get('lift'): G.box('plainw', a, a + sw, 0, H_ + 4.2, -3.2, .9, '#f4f2ec', 'flrbt'); stretch(G, st['s'], sw * .9, H_, FAC[st['s']][0], FH, .92, a + sw * .05, 0)
            else: [G.box('plainw', x - .22, x + .22, 0, H_ + 1.1, -.5, .55, fc, 'flrt') for x in (a, a + sw)]; G.box('plainw', a - .6, a + sw + .6, H_, H_ + 3.1, -5.8, -1.2, st['trim'], 'flrbt', 'roof_c') if not villa else None
            canopy(G.sub(0, 0, .95 if st.get('lift') else 0), a + sw / 2, st)
        else:
            G.box('plainw', -.2, .2, 0, H_ + 1.1, 0, .6, st['fin'], 'flrt')
            if i == n - 1: G.box('plainw', g - .2, g + .2, 0, H_ + 1.1, 0, .6, st['fin'], 'flrt')
        # 뒤
        B = Frame(G.M, G.p(g, 0, -W), tuple(-G.r))
        if cor:
            stretch(B, st['c'], g, H_, 8 * max(1, round(g / 8)) and 8, FH, -1.35, 0, 0) if 0 else B.face(st['c'], 0, g, 0, H_, -1.35, [(0, 0), (round(g / 8), 0), (round(g / 8), -H_ / (NF * FH)), (0, -H_ / (NF * FH))])
            for f_ in range(nf): y = f_ * FH; B.box('plainw', 0, g, y - .18, y + 1.12, -.16, 0, '#efece4' if f_ else '#dcd8cc', 'fbt'); B.box('paint', 0, g, y + FH - .2, y + FH - .05, -1.35, -.1, '#b7b0a0', 'd')
            B.box('plainw', g - .25, g + .25, 0, H_ + 1.1, -.2, .35, st['fin'], 'flrt')
        else:
            for a, w_ in ((0., g / 2), (g / 2, g / 2)): stretch(B, st['b'], w_, H_, U, FH, 0, a, 0)
        # 옆: 어긋난 만큼 드러나는 벽
        if prevj is not None and j > prevj: Frame(G.M, G.p(0, 0, prevj - j), (G.n[0], G.n[1])).face(sm, 0, j - prevj, 0, H_, 0, col=sc)
        if nxt is not None and j > nxt: Frame(G.M, G.p(g, 0, 0), (-G.n[0], -G.n[1])).face(sm, 0, j - nxt, 0, H_, 0, col=sc)
        if prevj is not None and j < prevj: Frame(G.M, G.p(0, 0, -W), (G.n[0], G.n[1])).face(sm, 0, prevj - j, 0, H_, 0, col=sc)
        if nxt is not None and j < nxt: Frame(G.M, G.p(g, 0, -W + nxt - j), (-G.n[0], -G.n[1])).face(sm, 0, nxt - j, 0, H_, 0, col=sc)
        # 지붕
        if villa:
            e = .7; yr = H_ + 2.6; t = TEX['vtile'][1]; l0, l1 = (-e if i == 0 else 0), (g + e if i == n - 1 else g)
            for s_, (wa, wb) in ((1, (e, -W / 2)), (-1, (-W - e, -W / 2))): P = [(l0, H_ - .15, wa), (l1, H_ - .15, wa), (l1, yr, wb), (l0, yr, wb)]; P = P if s_ > 0 else [P[1], P[0], P[3], P[2]]; sl = hypot(W / 2 + e, 2.75); G.M.add('vtile', [G.p(*p) for p in P], [(p[0] / t[0], 0 if p[1] > H_ + 1 else sl / t[1]) for p in P], W1, [(0, 1, 2), (0, 2, 3)])
            G.box('paint', l0, l1, H_ - .4, H_ - .15, -W - e, e, '#8a5a44', 'flrbd')
            [G.box('br_r', x, x + .8, H_ + 1.2, H_ + 3.0, -W / 2 + s_ * 2.6 - .4, -W / 2 + s_ * 2.6 + .4, None, 'flrbt') for x, s_ in ((g * .3, 1), (g * .7, -1))]
        else:
            G.box(st['roof'], 0, g, H_, H_ + .05, -W, 0, None, 't'); parapet(G, g, W, H_, 1.1, st['trim'] if st['roof'] != 'roof_r' else '#e9e5da')
            if st['roof'] == 'roof_r': G.box('roof_r', .3, g - .3, H_ + .05, H_ + 1.25, -W + .6, -.6, None, 'flrbt')      # 삼성: 테두리 안이 붉은 경사판으로 덮여 있다
            if cor and i % 2 == 0: G.box('plainw', g * .35, g * .35 + 4.4, H_, H_ + 3.0, -W + .4, -W + 5, st['trim'], 'flrbt', 'roof_c')
            [G.cyl('metal', r.uniform(1, g - 1), r.uniform(-W + 1, -1), H_ + 1.1, H_ + 2.0, .28, n=7, col='#c9cdcd') for _ in range(2)]
        # 아래(기단)
        G.box('conc0', 0, g, D0, .12, -W, .1, '#a7a195', 'fb'); u += g
    # 양 끝 옆벽
    for e, on in enumerate(ends):
        if not on: continue
        j = J[0] if e == 0 else J[-1]; Sd = Frame(F.M, F.p(0 if e == 0 else L0, 0, j - W if e == 0 else j), (F.n[0], F.n[1]) if e == 0 else (-F.n[0], -F.n[1]))
        if low: Sd.face(sm, 0, W, D0, low[1] * FH, 0, col=low[2]); Sd.face(sm, 0, W, low[1] * FH, H_, 0, col=sc)
        else: Sd.face(sm, 0, W, D0, H_, 0, col=sc)
        if villa: Sd.M.add(sm, [Sd.p(0, H_, 0), Sd.p(W, H_, 0), Sd.p(W / 2, H_ + 2.55, 0)], [(0, 0), (W / 2.4, 0), (W / 4.8, -1.06)], W1, [(0, 1, 2)]); Sd.box('stucco', W / 2 - .7, W / 2 + .7, 0, H_ + 1.6, 0, .5, '#d8cfa0', 'flrt')
        if st['f'] == 'hh_f': [Sd.face('win', x - .5, x + .5, f_ * FH + 1.1, f_ * FH + 2.1, .02, wuv('w1')) for f_ in range(nf - 3) for x in (W * .36, W * .64)]
        if st['f'] == 'gr_f': Sd.cyl('paint', W * .5, .32, 0, H_, .34, n=8, col='#cdc6bf', cap=False)
        if lab and nf > 4: z = min(W * .62, 7.5); Sd.face(lab, W / 2 - z / 2, W / 2 + z / 2, H_ - z - 1.2, H_ - 1.2, .06, (0, 1, 0, 1)); 
        elif lab: Sd.face(lab, W / 2 - 1.5, W / 2 + 1.5, H_ - 3.4, H_ - .4, .55 if villa else .06, (0, 1, 0, 1))
    return H_
def build(name):
    sty, pad, nf, cor, lb, parts = T[name]; st = ST[sty]; h = PADH[pad]; c = np.mean([L((p[0], p[1])) for p in parts] + [L((p[2], p[3])) for p in parts], 0); M = Mesh((c[0], 0, c[1])); lab = label(name, lb[0], lb[1], {'vh': '#5b4630', 'hh': '#6b5b47', 'kd': '#6f6c66', 'gr': '#4d5560', 'ss': '#2c4f8f'}.get(sty, '#4a5568'))
    for i, (ax, ay, bx, by, w, jog) in enumerate(parts):
        a, b = np.array(L((ax, ay))), np.array(L((bx, by))); W = w * K / S; d = (b - a) / np.hypot(*(b - a)); n = np.array((-d[1], d[0])); joined0 = i > 0 and hypot(parts[i - 1][2] - ax, parts[i - 1][3] - ay) < 2; joined1 = i + 1 < len(parts) and hypot(parts[i + 1][0] - bx, parts[i + 1][1] - by) < 2
        if joined0: a = a - d * W * .12
        if joined1: b = b + d * W * .12
        o = a + n * W / 2; F = Frame(M, (o[0], 0, o[1]), tuple(d)); block(F, float(np.hypot(*(b - a))), W, nf, st, cor, zlib.crc32(name.encode()) % 1000 + i, name, (not joined0, not joined1), jog, lab)
    return M, tuple(c), h
if __name__ == '__main__':
    import sys
    for n in T:
        if sys.argv[2:] and not any(a in n for a in sys.argv[2:]): continue
        M, c, h = build(n); t, b = M.save(f'{sys.argv[1]}/{n}.glb', n); print(n, t, '삼각형', round(b / 1e6, 2), 'MB', len(M.g))
