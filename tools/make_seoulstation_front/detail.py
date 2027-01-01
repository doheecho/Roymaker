# 사진과 나란히 놓고 고친 건물별 세부 — build.py에서 exec (front.py·relief.py 다음)
def sgr(w, k, a, b, o, y, h): w.sg(k, w.L * a, w.L * b, o, y, y + h)
def opening(w, s0, s1, y0, y1, d=1.1, tex='rv_lob', fc='#4a4542', n=3):      # 벽에서 튀어나온 돌 틀 + 안쪽 유리
    w.box('stn', s0 - .5, s0, 0, d, y0, y1 + .5, None, 'frltb'); w.box('stn', s1, s1 + .5, 0, d, y0, y1 + .5, None, 'frltb'); w.box('stn', s0, s1, 0, d, y1, y1 + .5, None, 'ftb'); (lobby(w, s0, s1, .05, y0, y1) if tex == 'rv_lob' else w.pic(tex, s0, s1, .05, y0, y1))
def furniture():
    def along(n, sd, off, step, h0=6): 
        r = RD[n]; l = r.line.parallel_offset(r.w / 2 + off, 'right' if sd > 0 else 'left'); l = max(getattr(l, 'geoms', [l]), key=lambda g: g.length); return [l.interpolate(d) for d in np.arange(h0, l.length - h0, step * S)]
    def light(p, q):                                       # 가로등: 회색 기둥, 길 쪽으로 굽은 팔
        y = YG(p.x, p.y); d = np.array((q.x - p.x, q.y - p.y)); d /= np.hypot(*d); c = V3((p.x, p.y), 0); cyl('paint', c[0], c[2], y - .2, y + .9, .17, n=10, col='#8d9397'); cyl('paint', c[0], c[2], y + .9, y + 9, .1, .07, 10, '#a3a9ad', False); a = (c[0], y + 8.9, c[2]); b = (c[0] + d[0] * 1.4, y + 9.7, c[2] + d[1] * 1.4); e = (c[0] + d[0] * 2.7, y + 9.9, c[2] + d[1] * 2.7); bar('paint', a, b, .09, '#a3a9ad'); bar('paint', b, e, .08, '#a3a9ad'); g = (e[0] + d[0] * .75, e[1] - .02, e[2] + d[1] * .75); bar('paint', e, g, .24, '#c9ced1')
    for n in ('세종대로 1-2', '세종대로 2', '세종대로 3', '세종대로 4'):
        for sd in (1, -1):
            for p in along(n, sd, 1.3, 28): light(p, RD[n].line.interpolate(RD[n].line.project(p)))
    for n in ('세종대로 1-2', '세종대로 3'):                # 볼라드
        for p in along(n, 1, 2.2, 6, 3) + along(n, -1, 2.2, 6, 3): c = V3((p.x, p.y), 0); y = YG(p.x, p.y); cyl('paint', c[0], c[2], y - .1, y + .85, .07, n=10, col='#2b2d30'); cyl('paint', c[0], c[2], y + .7, y + .78, .075, n=10, col='#d9dcde', cap=False)
def pot(p, t=True):                                        # 둥근 콘크리트 화분 + 나무
    c = V3(p, 0); y = YG(*p); cyl('conc', c[0], c[2], y - .2, y + .75, 1.25, 1.35, 20, None); disc(p, y + .76, 1.15, '#5a4a3a', 16); [blob(c[0] + cos(a) * .7, y + .9, c[2] + sin(a) * .7, .5, .32, .5, '#5f8a3c') for a in (0, 2.1, 4.2)]; t and _tree0(p[0], p[1], 'round', .72)
def gantry(q, ang, w=6.4, h=3.0):                          # 도로표지판(뒷면 은색, 앞면 파랑)
    p = D(*q); f = Fr(p[0], p[1], ang); y = YG(*p); c = f(0, 0, 0); cyl('paint', c[0], c[2], y - .3, y + 7.6, .2, n=12, col='#a9aeb1')
    for yy in (4.6, 6.9): bar('paint', f(0, 0, y + yy), f(w + 1.2, 0, y + yy), .16, '#a9aeb1')
    box3('paint', f, 1.2, w + 1.2, .14, .22, y + 4.2, y + 4.2 + h, '#d9dcde', 'nsewtb'); a, b = f(1.25, .24, 0), f(w + 1.15, .24, 0); sign('sejong', (a[0], a[2]), (b[0], b[2]), y + 4.25, y + 4.15 + h, 0)
def west_detail():
    # 신한라이프: 층마다 튀어나온 청동색 선반 + 가는 가로살 + 굵은 세로살
    P = B['shn']; y = Y(BY['shn']); top = y + 88
    for w in walls(P):
        if w.n[0] < -.3 and w.n[1] > 0: [w.box('paint', 0, w.L, 0, .03, y + 9 + i * 3.95, y + 9.05 + i * 3.95, '#948a70', 'f') for i in range(20)]; continue
        for i in range(21):
            yy = y + 9 + i * 3.95
            if yy > top: break
            w.box('paint', 0, w.L, .1, .62, yy - .05, yy + .07, BRONZE, 'frltb'); [w.box('paint', 0, w.L, .16, .24, yy + e, yy + e + .05, BRONZE, 'ft') for e in (.75, 1.5, 2.7) if yy + e < top]
        m = max(2, round(w.L / 3)); [w.box('paint', w.L * i / m - .07, w.L * i / m + .07, .1, .5, y + 9, top, BRONZE, 'frl') for i in range(m + 1)]
    w = front('shn'); [w.box('paint', w.L * a - .8, w.L * a + .8, -.2, 1.0, y - 2, y + 8.7, '#8a7f52', 'frl') for a in (.5, .8)]
    # 세븐일레븐 건물: 세로 간판들, 유리창 안내문
    y = Y(BY['se7']); w = front('se7'); fh = 3.35; sgr(w, 'maum', .28, .66, .1, y + 15.6, .8); [blade(w, .25, y + 4.6 + i * 4.6, 'jsb', 3.6, 1.0) for i in range(4)]; w.sg('jinr', w.L * .12, w.L * .28, -.2, y + 8.9, y + 10.2)
    blade(front('grn'), .3, y + 7.4, 'wel', 4.2, 1.0); sgr(front('grn'), 'hjs', .6, .94, .12, Y(BY['grn']) + 13.4, 1.0)
    # 흰 띠 건물: 창 안내글, 간판, 1층 기둥과 차양, 국기 게양대
    y = Y(BY['bnd']); w = front('bnd'); sgr(w, 'gun', .04, .97, .1, y + 14.0, 1.0); sgr(w, 'chk', .18, .97, .12, y + 5.55, .75); sgr(w, 'tel', .2, .46, .17, y + 16.9, .7); sgr(w, 'jy', .48, .78, .18, y + 7.4, .8); sgr(w, 'take', .27, .46, .36, y + 2.1, .75)
    awning(w, w.L * .27, w.L * .5, y + 2.95, '#a08a78', 1.3); awning(w, w.L * .52, w.L * .76, y + 2.95, '#2a4fb0', 1.3)
    for i in range(3): p = D(716 - i * 4, -322 + i * 5); c = V3(p, 0); yy = YG(*p); cyl('paint', c[0], c[2], yy, yy + 11, .08, .05, 8, '#e2e4e5'); cyl('paint', c[0], c[2], yy + 11, yy + 11.2, .12, n=8, col='#d8b040')
    # 세종대로 서쪽 보도: 화분 나무, 볼라드, 표지판
    L_ = LineString(D_((642, -178), (664, -203), (686, -229))); [pot(L_.interpolate(t).coords[0]) for t in np.arange(8, L_.length, 15)]; gantry((668, -196), 2.35); furniture()
    # 메리츠 강북타워: 돌 기둥면에 네모 창
    y = Y(BY['mrz']); w = long_('mrz', .3, 1)
    for i in range(20): [w.box('paint', w.L * a - .75, w.L * a + .75, 1.18, 1.23, y + 7.5 + i * 3.9, y + 9.3 + i * 3.9, '#2c3844', 'f') for a in (.47, .57)]
def sev_detail():
    # 에너지플러스: 돌 틀 속 입구와 계단, 3~4층 뚫린 마당
    y = Y(BY['gs']); w = long_('gs', .4, .9); opening(w, w.L * .06, w.L * .42, y - .1, y + 4.4); opening(w, w.L * .56, w.L * .93, y - .1, y + 6.2); opening(w, w.L * .34, w.L * .62, y + 10, y + 23, 1.3); n = 12
    for i in range(n): w.box('conc', w.L * .6, w.L * .74, .1, .25 + (n - i) * .09, y + i * .2, y + .2 + i * .2, None, 'frt')
    [w.box('wood', w.L * .46 + i * .28, w.L * .46 + i * .28 + .16, .2, 1.5 + .25 * sin(i * .5), y + 13.6, y + 16.2, None, 'frltb') for i in range(int(w.L * .15 / .28))]; w.box('glrail', w.L * .34, w.L * .62, 1.2, 1.25, y + 10.2, y + 11.3, None, 'f')
    # 세브란스 입구: 회전문·유리문 틀, 층 사이 유리 안전난간, 광장 가로등
    f = Fr(*D(*svp(0, -30)), 0)
    for a in (-30, -18, 18, 30): p = D(*svp(a, -44)); lamp(*p, True)
    for i, u in enumerate((-26, -14, 14, 27)): pot(D(*svp(u, -54)), True)
    # 길가 은색 난간(교차로 쪽)
    rails([D(*svp(u, -62)) for u in np.linspace(-34, 20, 8)], hs=(.45, .9), step=2.4, col='#dfe2e2', pcol='#6f767a', r=.07, h=.95)
