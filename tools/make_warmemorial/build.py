# 전쟁기념관·삼각지 모델: python3 build.py 출력폴더 [묶음…] → 묶음마다 GLB 하나, signs.glb(바꿔 끼우는 간판), shop_slots.json
import time, sys
from mk import *
import relief
O_ = sys.argv[1]; only = sys.argv[2:]; os.makedirs(O_, exist_ok=True); PARTS = {}
import museum as MU
def p_museum(): MU.museum()
def p_gallery(): MU.gallery(-1); MU.gallery(1)
def p_monument(): MU.plaza(); MU.tower(); MU.brothers(); MU.others()
PARTS.update(museum=p_museum, gallery=p_gallery, monument=p_monument)
for m_ in ('landm', 'exhibits', 'westm', 'town', 'towers'):
    try: M_ = __import__(m_)
    except ModuleNotFoundError as e:
        if e.name != m_: raise
        continue
    PARTS.update(M_.PARTS)
def corners():                                           # 묶음마다 블록 네 귀퉁이에 손톱만 한 삼각형: 묶음이 블록 전체 크기로 재어져 멀리서도 함께 보인다
    b = unary_union(SITE).bounds
    for x, z in ((b[0], b[1]), (b[2], b[3])): p = (X(x), YG(x, z) - 2, Z(z)); tri('corner', p, (p[0] + .05, p[1], p[2]), (p[0], p[1], p[2] + .05), ((0, 0),) * 3)
if __name__ == '__main__':
    tot = 0
    for n_, f_ in PARTS.items():
        if only and n_ not in only: continue
        t0 = time.time(); kit.G.clear(); f_(); corners(); bad = [m for m in kit.G if m not in kit.TX and m not in ('paint', 'corner')]; k_ = sum(len(v[4]) for v in kit.G.values()) // 3; tot += k_; relief.save(f'{O_}/{n_}.glb', 'WarMemorial_' + n_); print(n_, k_, '삼각형', round(os.path.getsize(f'{O_}/{n_}.glb') / 1e6, 1), 'MB', round(time.time() - t0, 1), '초', bad or '', flush=True)
    print('모두', tot)
    kit.G.clear(); SL = {}
    for n, b in enumerate(SBYTES): kit.TX['shopsign%d' % n] = (b, (1, 1))
    for k, x, y, z, w, h, nx, nz, shop in SQ:
        l = hypot(nx, nz); nx, nz = nx / l, nz / l; p, u, v, cw, ch = CELLS[k]; tx_, tz = nz * w / 2, -nx * w / 2; quad('shopsign%d' % p, (x - tx_, y, z - tz), (x + tx_, y, z + tz), (x + tx_, y + h, z + tz), (x - tx_, y + h, z - tz), ((u / 1024, (v + ch) / 1024), ((u + cw) / 1024, (v + ch) / 1024), ((u + cw) / 1024, v / 1024), (u / 1024, v / 1024)))
        SL.setdefault(k, dict(name=SG.name(k), shop=shop, cell=[p, u, v, cw, ch], w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(float(q), 2) for q in (x, y + h / 2, z, nx, nz)])
    relief.save(O_ + '/signs.glb', 'WarMemorialSigns'); only or json.dump(SL, open(H_ + '/shop_slots.json', 'w'), ensure_ascii=False); print('간판', len(SL), '자리', len(SQ), '' if only else '안 쓴 간판 %s' % (set(SG.S) - set(SL)))
