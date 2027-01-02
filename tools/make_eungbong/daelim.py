# 대림1차아파트 동(build.py가 이어서 돌린다). 2026년 7월 로드뷰: 흰·연회색 벽에 베이지 칸, 청록 유리, 짙은 회색 끝벽에 흰 글씨. 8~11동은 복도식, 1~7동은 계단식
NF, FH = 12, 2.8
def bay(w, m, s0, s1, o, y, nf=NF, n=1): quad(m, w.P(s0, o, y), w.P(s1, o, y), w.P(s1, o, y + nf * FH), w.P(s0, o, y + nf * FH), ((0, nf / 4), (n, nf / 4), (n, 0), (0, 0)))
MW = dict(bal=4.4, win=3.0, wg=2.6, st=2.8, dk=3.4, cor=6.6)
def row(w, pat, a, b_, o, y, nf=NF, seed=0):            # a~b_ 사이를 칸 무늬로 채운다. 거실 칸은 앞으로, 나머지는 안으로
    T = sum(MW[p] for p in pat); k = (b_ - a) / T; s = a; r = random.Random(seed)
    for p in pat:
        e = s + MW[p] * k; H = nf * FH; d = dict(bal=0, win=-.9, wg=-.9, st=.7, dk=-.25, cor=-.25)[p]; m = dict(bal=r.choice(['dl_bal', 'dl_bal2']), win='dl_win', wg='dl_wg', st='dl_st', dk='dl_dk', cor='dl_cor')[p]; bay(w, m, s, e, o + d, y, nf)
        if d != -.9 or 1:                                # 옆 꺾임
            for q, f in ((s, w.lt), (e, w.rt)): d > -.9 and f('dl_side' if p != 'st' else 'dl_side', q, o - .95, o + d, y, y + H)
        if p == 'bal':
            for i in range(nf): w.box('paint', s, e, o, o + .14, y + i * FH - .02, y + i * FH + .32, '#e6e8e8', 'ftb')
            w.top('paint', s, e, o - .95, o + .02, y + H, '#d8dada')
            for i in range(nf):                          # 실외기
                if r.random() < .3: c = s + (e - s) * r.choice([.22, .78]); w.box('paint', c - .4, c + .4, o + .05, o + .42, y + i * FH + .36, y + i * FH + .96, '#dadddd', 'frltb')
        if p == 'cor': [w.box('paint', s, e, o - .25, o - .12, y + i * FH - .02, y + i * FH + .14, '#a4a8ab', 'ftb') for i in range(nf)]
        if p == 'st': w.top('paint', s, e, o - .9, o + .7, y + H, '#c9cccc')
        s = e
def dong(name, no, C, kind, h0, front, nf=NF, ends=(1, 1), zig=True):      # C: 네 귀퉁이(raw, 0-1 긴 변). front: 거실 쪽 방향(raw)
    PART[0] = f'대림1차 {no}동'; C = [np.array(c, float) for c in C]; c0 = sum(C) / 4; u = (C[1] - C[0]) / np.hypot(*(C[1] - C[0])); v = np.array((-u[1], u[0])); v = v if v @ np.array(front) > 0 else -v; L2, W2 = dist(C[0], C[1]) / 2, dist(C[1], C[2]) / 2; y = Y(h0) + .05; H = nf * FH; r = random.Random(no * 7 + len(name)); yb = Y(min(float(t) for t in gha(*np.array([c0 + u * a * L2 + v * b_ * W2 for a in (-1, 0, 1) for b_ in (-1, 1)]).T))) - 1.2
    P = lambda a, b_: tuple(c0 + u * a + v * b_); mod = 14.4 if kind == 's' else None; n = max(2, round(2 * L2 / S / 14.4)) if kind == 's' else 1
    for i in range(n):
        a0, a1 = -L2 + 2 * L2 * i / n, -L2 + 2 * L2 * (i + 1) / n; z = (.75 * S * (1 if i % 2 else -1) if zig and kind == 's' else 0) * .5; fl_, bk_ = W2 - .9 + z, -W2 + .9 + z
        wf, wb = fw(P(a0, fl_), P(a1, fl_), P((a0 + a1) / 2, 99)), fw(P(a0, bk_), P(a1, bk_), P((a0 + a1) / 2, -99)); L = wf.L
        for w in (wf, wb): w.box('dl_gr' if 0 else 'hora', 0, L, -1.4, -.86, yb, y + .02, None, 'f')
        if kind == 's':
            row(wf, ['bal', 'win', 'bal', 'wg'] if i % 2 else ['wg', 'bal', 'win', 'bal'], 0, L, 0, y, nf, no * 10 + i); row(wb, ['win', 'wg', 'st', 'wg', 'win'], 0, L, 0, y, nf, no * 10 + i + 5)
            f = Fr(*P((a0 + a1) / 2, bk_ + 4.2), -atan2(u[1], u[0])); box_(f, -2.6, 2.6, -2.1, 2.1, y + H, y + H + 2.9, 'dl_side'); box_(f, -2.8, 2.8, -2.3, 2.3, y + H + 2.9, y + H + 3.1, 'paint', '#d4d7d7', 'nsewtb'); box_(f, 3.2, 5.4, -1.2, 1.2, y + H, y + H + 1.5, 'paint', '#d9dcdb')
        else:
            m_ = max(2, round(L / 9)); row(wf, (['wg', 'bal', 'bal'] * m_)[:3 * max(2, round(L / 11.4))] + ['wg'], 0, L, 0, y, nf, no); k = max(2, round((L - 6.8) / 6.6)); row(wb, ['dk'] + ['cor'] * k + ['dk'], 0, L, 0, y, nf, no + 3); t = .48 * L; d = 2.6      # 가운데 승강기·계단 탑
            wb.box('dl_side', t - 1.9, t + 1.9, -.3, d, yb, y + H + 4.4, None, 'rl'); bay(wb, 'dl_st', t - 1.9, t + 1.9, d, y, nf); wb.face('dl_side', t - 1.9, t + 1.9, d, y + H, y + H + 4.4); wb.face('hora', t - 1.9, t + 1.9, d, yb, y); f = Fr(*P((a0 + a1) / 2 + (-.0) * L2, bk_ + 1.2), -atan2(u[1], u[0])); q = wb.P(t, d - 2.9, 0); f = Fr(q[0] * S + OX, q[2] * S + OZ, -atan2(u[1], u[0])); box_(f, -1.9, 1.9, -2.9, 2.9, y + H, y + H + 4.4, 'dl_side', None, 'nsewt'); wb.pic('sf_grey', t - 1.2, t + 1.2, d + .03, Y(h0), Y(h0) + 2.3)
        for s_, e_, o_ in ((a0, fl_, -1),):
            pass
        # 지붕과 난간
        g = Polygon([P(a0, fl_), P(a1, fl_), P(a1, bk_), P(a0, bk_)]); flat_('whroof' if no != 1 else 'groof', g, y + H)
        for w in (wf, wb): w.box('paint', 0, L, -.24, .12, y + H, y + H + .95, '#e3e5e5', 'frltk')
        for j, a in enumerate((a0, a1)):                # 끝벽(바깥 끝은 짙은 회색 판과 글씨, 사이 어긋난 곳은 흰 벽)
            sd = -1 if j == 0 else 1; w = fw(P(a, fl_), P(a, bk_), P(a + sd * 50, 0)); edge = (i == 0 and j == 0) or (i == n - 1 and j == 1); w.face('hora', 0, w.L, 0, yb, y); w.face('dl_side', 0, w.L, 0, y, y + H + .95); w.back('dl_side', 0, w.L, -.24, y + H, y + H + .95); w.top('paint', 0, w.L, -.24, .05, y + H + .95, '#dfe1e1')
            if edge and ends[j]:
                t0, t1 = .55, w.L - .55; w.box('dl_sideK', t0, t1, 0, .07, y + H * .42, y + H + .95, None, 'frltb'); k = (t1 - t0); w.box('dl_sideB', t0, t0 + .9, 0, .05, y, y + H * .42, None, 'f'); tx_(w, 'dlogo', (t0 + t1) / 2, y + H - 4.4, min(1.9, k * .36), .12); tx_(w, 'dn%d' % no, (t0 + t1) / 2, y + H - 7.6, min(2.4, k * .4), .12)
    # 1층 현관 차양(계단식은 뒤쪽)
    if kind == 's':
        for i in range(n):
            a = -L2 + 2 * L2 * (i + .5) / n; w = fw(P(a - 4, -W2 + .2), P(a + 4, -W2 + .2), P(a, -99)); m = w.L / 2; w.box('paint', m - 1.7, m + 1.7, -.6, 2.0, y + 2.5, y + 2.75, '#8f9498', 'frltb'); w.pic('sf_grey', m - 1.1, m + 1.1, .86, y, y + 2.4); [w.box('paint', m + s - .12, m + s + .12, 1.7, 1.94, y - .6, y + 2.5, '#b9bcbe', 'frlk') for s in (-1.5, 1.5)]
for no, (P_9, kd, nf) in DONG.items(): dong('', no, DR[no], kd, BH['D%d' % no], {1: (1, .55), 2: (.3, 1), 3: (1, -.35), 5: (.35, 1), 6: (.35, 1), 7: (.25, 1), 8: (.2, 1), 10: (1, .55), 11: (1, .55)}[no], nf); out('d%d' % no, 'DaelimD%d' % no, tuple(sum(np.array(c) for c in DR[no]) / 4))
dong('a', 9, DR['9a'], 'h', BH['D9a'], (.2, 1), 12, (1, 0)); dong('b', 9, DR['9b'], 'h', BH['D9b'], (-1, .3), 12, (1, 0)); out('d9', 'DaelimD9', tuple(sum(np.array(c) for c in DR['9a'] + DR['9b']) / 8))
