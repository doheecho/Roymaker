# 삼성본관 일대 모델: python3 build.py 출력폴더 [묶음…] → 묶음마다 GLB 하나(PARTS), signs.glb(바꿔 끼우는 간판), shop_slots.json
# 건물은 bld.py·bld2.py(입체 입면 relief.py), 바닥과 길가 시설은 여기와 street.py
import sys, os, time
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); sys.path.append(os.path.join(H_, '../make_xi'))
import ground as GR, tex as TXM
O_ = sys.argv[1]; only = sys.argv[2:]; os.makedirs(O_, exist_ok=True)
from bld2 import *
import relief
for k_, v_ in TXM.webp().items(): kit.TX.setdefault(k_, v_)
_q = random.Random(11); im = TXM.noise(TXM.Image.new('RGB', (128, 128), (238, 238, 238)), 16, 60); _b = TXM.io.BytesIO(); im.save(_b, 'WEBP'); kit.TX['leaf'] = (_b.getvalue(), (1, 1))
PARTS = {}
def part(n):
    def f(fn): PARTS[n] = fn; return fn
    return f
from street import *
@part('land')
def land():
    # ── 바닥 ──
    for m, T_, f in tiles():
        w, h = kit.TX[m][1]; p = T_.reshape(-1, 2); hh = np.asarray(f(p[:, 0], p[:, 1])).reshape(-1, 3)
        for t, v in zip(T_, hh):
            P = [(X(a), Y(c), Z(b)) for (a, b), c in zip(t, v)]
            if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[1] < 0: P = P[::-1]
            tri(m, *P, [(q[0] / w, q[2] / h) for q in P])
    yard(); garden(); roads(); subway()
@part('small')
def small_(): small()
@part('con')
def construction():
    # 서소문구역 공사장: 가림막·타워크레인·흙더미·굴착기
    r = orient(max(geoms(CS.buffer(-3), 0), key=lambda q: q.area), -1); P_ = [tuple(p) for p in np.array(r.exterior.segmentize(8).coords)]; s0 = 0
    for a, b in zip(P_, P_[1:]):
        A, B2 = pl(a), pl(b); L = dist(A, B2); ya, yb = YG(*a), YG(*b)
        for p, q, yp, yq in ((A, B2, ya, yb), (B2, A, yb, ya)): quad('hoard', (p[0], yp - .4, p[1]), (q[0], yq - .4, q[1]), (q[0], yq + 4, q[1]), (p[0], yp + 4, p[1]), ((s0 / 4.8, 1), ((s0 + L) / 4.8, 1), ((s0 + L) / 4.8, 0), (s0 / 4.8, 0)))
        s0 += L
    L_ = r.exterior.length; rs = r.simplify(3)
    for d, ks in (((-.3, -1), ('fnM', 'fnA', 'fnM')), ((-.84, .5), ('fnA', 'fnM')), ((.5, .84), ('fnM', 'fnA')), ((.95, -.3), ('fnM', 'fnA'))):
        w = toward(Ws(rs), d, 15)
        for j, k in enumerate(ks):
            t = (j + .5) / len(ks); p = w.P(w.L * t, 0, 0); put(k, w, t, YG(p[0] * S + OX, p[2] * S + OZ) + (.5 if k == 'fnM' else 1.2), h=2.9 if k == 'fnM' else 1.5, o=.9, shop='공사장 가림막')
    def crane(p, h, jib, ang):
        f = Fr(*p, ang); y = YG(*p); R_ = '#d8892a'
        for a in (-.9, .9): [bar('paint', f(a, b, y), f(a, b, y + h), .2, R_) for b in (-.9, .9)]
        for j in range(int(h // 3)): yy = y + j * 3; s = 1 if j % 2 else -1; [bar('paint', f(-.9 * s, b, yy), f(.9 * s, b, yy + 3), .1, R_) for b in (-.9, .9)]; [bar('paint', f(b, -.9 * s, yy), f(b, .9 * s, yy + 3), .1, R_) for b in (-.9, .9)]
        T_ = y + h; bar('paint', f(-14, 0, T_ + .6), f(jib, 0, T_ + .6), .5, R_); bar('paint', f(0, 0, T_), f(0, 0, T_ + 7), .5, R_); bar('paint', f(0, 0, T_ + 7), f(jib * .7, 0, T_ + .8), .09, '#55585a'); bar('paint', f(0, 0, T_ + 7), f(-13, 0, T_ + .8), .09, '#55585a'); box3('paint', f, -14, -10.5, -1, 1, T_ - 1.6, T_ + .3, '#8a8f92', 'nsewtb'); box3('paint', f, .9, 2.8, -2.2, -.9, T_ - 2, T_ + .2, '#e9ecee', 'nsewtb'); bar('paint', f(jib * .6, 0, T_ + .5), f(jib * .6, 0, T_ - 18), .06, '#333638')
    crane(D(-20, -40), 52, 42, .5); crane(D(-130, 90), 44, 36, -2.2)
    for p, s in (((20, 30), 5), ((-60, 130), 6), ((90, -60), 4), ((-190, -60), 5)): blob(X(D(*p)[0]), YG(*D(*p)) - .4, Z(D(*p)[1]), s, s * .42, s * .9, '#a98a62')
    for p, a in (((-20, 70), .4), ((60, 20), 2.4)): f = Fr(*D(*p), a); y = YG(*D(*p)); box3('paint', f, -1.9, 1.9, -1.4, 1.4, y, y + .9, '#33363a', 'nsewt'); box3('paint', f, -1.7, 1.5, -1.3, 1.3, y + 1, y + 2.6, '#e0a82a', 'nsewtb'); bar('paint', f(1.2, 0, y + 2), f(4.6, 0, y + 4.8), .5, '#e0a82a'); bar('paint', f(4.6, 0, y + 4.8), f(6.8, 0, y + 1.6), .4, '#e0a82a'); box3('paint', f, 6.3, 7.3, -.6, .6, y + .7, y + 1.7, '#4a4d50', 'nsewtb')
    for j in range(7): f = Fr(*D(-150 + j * 34, -18 + j * -6), .2); y = YG(f.o[0] * S + OX, f.o[1] * S + OZ); box3('paint', f, -2.6, 2.6, -.5, .5, y, y + .5 + .3 * (j % 3), '#6f7478', 'nsewt')

for n_, f_ in dict(kcci=kcci, shin=lambda: (shinhan(), booyoung()), main=lambda: (samsung(), taepyeong()), bt=bytaepyeong, seo=lambda: (cityhall2(), ena(), yuwon()), west=lambda: (pacific(), west())).items(): PARTS[n_] = f_
NAMES = dict(land='삼성본관일대', small='삼성본관일대_골목', con='삼성본관일대_공사장', kcci='삼성본관일대_상공회의소', shin='삼성본관일대_신한은행부영', main='삼성본관일대_본관태평로빌딩', bt='삼성본관일대_부영태평빌딩', seo='삼성본관일대_서소문로', west='삼성본관일대_서쪽')
def corners():                                           # 묶음마다 블록 네 귀퉁이에 손톱만 한 삼각형: 게임이 건물 묶음을 블록 전체 크기로 재서, 멀리서도 다 같이 보이고 간판만 떠 있지 않는다
    b = unary_union(SITE).bounds
    for x, z in ((b[0], b[1]), (b[2], b[3])): p = (X(x), YG(x, z) - 2, Z(z)); tri('corner', p, (p[0] + .05, p[1], p[2]), (p[0], p[1], p[2] + .05), ((0, 0),) * 3)
if __name__ == '__main__':
    tot = 0
    for n_, f_ in PARTS.items():
        if only and n_ not in only: continue
        t0 = time.time(); kit.G.clear(); f_(); corners(); bad = [m for m in kit.G if m not in kit.TX and m not in ('paint', 'corner')]; k_ = sum(len(v[4]) for v in kit.G.values()) // 3; tot += k_; relief.save(f'{O_}/{n_}.glb', 'Bongwan_' + n_); print(n_, k_, '삼각형', round(time.time() - t0, 1), '초', bad or '')
    print('모두', tot)
    if not only or 'signs' in only:
        kit.G.clear(); SL = {}
        for n, b in enumerate(SBYTES): kit.TX['shopsign%d' % n] = (b, (1, 1))
        for k, x, y, z, w, h, nx, nz, shop in SQ:
            p, u, v, cw, ch = CELLS[k]; tx, tz = nz * w / 2, -nx * w / 2; quad('shopsign%d' % p, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u / 1024, (v + ch) / 1024), ((u + cw) / 1024, (v + ch) / 1024), ((u + cw) / 1024, v / 1024), (u / 1024, v / 1024)))
            SL.setdefault(k, dict(name=SG.name(k), shop='로고 모음' if '로고' in SG.name(k) else shop, cell=[p, u, v, cw, ch], w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(float(q), 2) for q in (x, y + h / 2, z, nx, nz)])
        SL = dict(sorted(SL.items(), key=lambda t: t[1]['shop'] != '로고 모음')); relief.save(O_ + '/signs.glb', 'BongwanSigns'); only or json.dump(SL, open(H_ + '/shop_slots.json', 'w'), ensure_ascii=False); print('간판', len(SL), '자리', len(SQ), '안 쓴 간판', set(SG.S) - set(SL))
