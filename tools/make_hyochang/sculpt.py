# 동상 셋(원효대사·이봉창 의사·백범 좌상): 거리 함수로 빚어 삼각형으로 뽑는다. 사람 키 1.8 기준, 앞 = +z, 사람의 왼쪽 = +x
# python3 sculpt.py → statues.npz (이름_v 꼭짓점, 이름_f 면)
import os, numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
HERE = os.path.dirname(os.path.abspath(__file__)); L = lambda *a: np.linalg.norm(np.stack(a), axis=0)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
class F:
    def __init__(s, lo, hi, d): s.lo, s.d = np.array(lo, float), d; s.x, s.y, s.z = np.meshgrid(*[np.arange(a, b, d, dtype=np.float32) for a, b in zip(lo, hi)], indexing='ij'); s.v = np.full(s.x.shape, 9., np.float32)
    def add(s, d, k=.03): s.v = smin(s.v, d, k) if k else np.minimum(s.v, d)
    def cut(s, d, k=.02): s.v = smax(s.v, -d, k)
    def ell(s, c, r, rot=0, tilt=0):                    # 타원체. rot = y축 돌림(도), tilt = x축 기울임
        x, y, z = s.x - c[0], s.y - c[1], s.z - c[2]; a, b = np.radians(rot), np.radians(tilt); x, z = x * np.cos(a) - z * np.sin(a), x * np.sin(a) + z * np.cos(a); y, z = y * np.cos(b) + z * np.sin(b), -y * np.sin(b) + z * np.cos(b); k = L(x / r[0], y / r[1], z / r[2]); return (k - 1) * min(r)
    def cap(s, a, b, ra, rb, sq=None):                  # 굵기가 변하는 막대
        a, b = np.array(a, float), np.array(b, float); p = [s.x - a[0], s.y - a[1], s.z - a[2]]; w = b - a; t = np.clip((p[0] * w[0] + p[1] * w[1] + p[2] * w[2]) / (w @ w), 0, 1); q = [p[i] - w[i] * t for i in range(3)]
        if sq: q = [q[i] / sq[i] for i in range(3)]
        return L(*q) - (ra + (rb - ra) * t)
    def tube(s, ys, a, b, cx=None, cz=None, fold=None): # 높이별 타원 단면 몸통(y 목록, 가로 반폭, 앞뒤 반폭, 가운데), fold(θ, y) = 주름
        I = lambda v: np.interp(s.y, ys, v).astype(np.float32); A, B = I(a), I(b); x = s.x - (I(cx) if cx else 0); z = s.z - (I(cz) if cz else 0); th = np.arctan2(x / A, z / B); k = L(x / A, z / B); m = np.minimum(A, B); d = (k - 1) * m
        if fold is not None: d = d - fold(th, s.y)
        return np.maximum(d, np.maximum(ys[0] - s.y, s.y - ys[-1]))
    def mesh(s, n):
        v, f, _, _ = marching_cubes(s.v, 0, spacing=(s.d,) * 3); v = v + s.lo; f = f[:, ::-1]; v, f = fs.simplify(v.astype(np.float32), f.astype(np.int32), target_reduction=max(0, 1 - n / len(f)))
        t = v[f]; vol = np.einsum('ij,ij->i', t[:, 0], np.cross(t[:, 1], t[:, 2])).sum(); return v, (f if vol > 0 else f[:, ::-1])
def head(s, c, turn=0, tilt=0, r=1., hair=None, glasses=False, ears=1.):
    a = np.radians(turn); R = lambda x, y, z: (c[0] + r * (x * np.cos(a) + z * np.sin(a)), c[1] + r * y, c[2] + r * (-x * np.sin(a) + z * np.cos(a))); q = lambda p, rr, k=.02, ro=0: s.add(s.ell(R(*p), [v * r for v in rr], turn + ro, tilt), k)
    q((0, .02, -.008), (.082, .102, .098), .03); q((0, -.04, .02), (.07, .08, .08), .03); q((0, -.084, .055), (.036, .03, .034), .03); [q((e * .046, -.052, .034), (.03, .038, .044), .025) for e in (-1, 1)]            # 머리통·턱
    q((0, .024, .084), (.056, .014, .02), .016); q((0, -.012, .097), (.0115, .03, .016), .011); q((0, -.03, .103), (.018, .012, .014), .009)            # 눈썹뼈·코
    for e in (-1, 1): s.cut(s.ell(R(e * .032, .005, .106), (.017 * r, .009 * r, .014 * r), turn), .01); q((e * .032, .004, .086), (.0145, .0085, .012), .003); q((e * .047, -.03, .062), (.022, .022, .022), .02); q((e * .084, -.008, -.004), (.011, .034 * ears, .02), .008)
    q((0, -.058, .088), (.025, .007, .012), .006); q((0, -.069, .085), (.02, .007, .012), .006); s.cut(s.ell(R(0, -.0635, .1), (.024 * r, .0025 * r, .012 * r), turn), .004)
    if hair == 'part':                                  # 옆으로 넘긴 머리
        q((.004, .052, -.016), (.089, .083, .102), .008); q((-.03, .108, .04), (.05, .026, .05), .014, 20); q((.035, .098, .045), (.04, .024, .04), .014)
    if hair == 'short': q((0, .048, -.02), (.087, .08, .098), .008)
    if glasses:
        for e in (-1, 1):
            p = R(e * .033, .004, .104); x, y, z = s.x - p[0], s.y - p[1], s.z - p[2]; s.add(np.hypot(np.hypot(x, y) - .0265 * r, z) - .006 * r, .002); s.add(s.cap(R(e * .06, .006, .1), R(e * .088, .006, .01), .0055 * r, .0055 * r), .002)
        s.add(s.cap(R(-.008, .006, .107), R(.008, .006, .107), .0055 * r, .0055 * r), .002)
def cat(a, b): return np.vstack([a[0], b[0]]), np.vstack([a[1], b[1] + len(a[0])])
def hmesh(c, n=6500, neck=.062, r=1., **k):             # 머리는 더 곱게 따로 뽑아 몸에 겹친다
    h = F((c[0] - .17 * r, c[1] - .2 * r, c[2] - .17 * r), (c[0] + .17 * r, c[1] + .2 * r, c[2] + .19 * r), .0038 * r); h.add(h.cap((c[0], c[1] - .3, c[2] - .012), (c[0], c[1] - .09, c[2] - .008), neck, neck * .93), .02); head(h, c, r=r, **k); h.v = np.maximum(h.v, (c[1] - .185 * r) - h.y); return h.mesh(n)
def fist(s, c, r=.042, d=(0, 0, 1)): s.add(s.ell(c, (r, r * .95, r * 1.05)), .02); u = np.array(d, float); [s.add(s.ell(np.array(c) + u * r * .75 + np.array((0, (i - 1.5) * .02, 0)), (.022, .0105, .016)), .004) for i in range(4)]
def wonhyo():
    s = F((-.62, -.02, -.42), (.62, 1.84, .5), .0088); th = lambda t, n, p: np.sin(n * t + p)
    fold = lambda t, y: np.interp(y, [0, .15, .8, 1.15, 1.4], [.021, .019, .013, .006, .002]) * (th(t, 17, 2.2 * np.sin(y * 3.1)) * .6 + th(t, 9, 1.7 * y) * .6) * np.clip(1.25 - .5 * np.cos(t), .5, 1.5)
    s.add(s.tube([.05, .2, .6, .95, 1.12, 1.3, 1.4, 1.47], [.335, .32, .285, .262, .262, .258, .205, .085], [.27, .245, .2, .178, .172, .165, .125, .075], cz=[.03, .025, .01, 0, 0, 0, -.005, -.005], fold=fold), 0)
    # 어깨에서 비스듬히 걸친 가사: 왼쪽 어깨 → 오른쪽 허리
    u = (s.y - 1.06 - .82 * s.x); k = s.tube([.34, .7, .98, 1.16, 1.32, 1.42, 1.46], [.325, .3, .282, .28, .275, .222, .12], [.262, .228, .204, .196, .186, .146, .095], cz=[.02, .01, 0, 0, 0, -.005, -.005], fold=lambda t, y: .0095 * np.sin(38 * (.62 * y + .5 * s.x)) + .004 * np.sin(13 * t)); s.add(smax(k, np.where(s.z > -.02, -(u + .02), -.2 + 0 * u), .012), .006)
    for e, el, ha in ((-1, (-.36, 1.1, .05), (-.05, 1.2, .255)), (1, (.365, 1.07, .04), (.06, 1.12, .27))):
        s.add(s.cap((e * .2, 1.385, -.01), el, .085, .095), .05); s.add(s.cap(el, ha, .095, .062), .04)
        # 길게 늘어진 소매
        x, y, z = s.x - e * .375, s.y - .86, s.z - .085; w = np.interp(s.y, [.5, .62, .9, 1.15], [.1, .105, .085, .06]); dz = np.interp(s.y, [.5, .7, 1.15], [.15, .165, .09]); q = (L(x / w, z / dz) - 1) * w - .008 * np.sin(55 * z + 9 * y); s.add(np.maximum(q, np.maximum(.52 + .25 * np.abs(z) - s.y, s.y - 1.14)), .03)
        s.add(s.ell(ha, (.05, .032, .045), 0, 20), .02); [s.add(s.cap((ha[0] - e * .02, ha[1] + .012 - i * .016, ha[2] + .02), (ha[0] - e * .085, ha[1] + .02 - i * .016, ha[2] + .03), .0105, .008), .004) for i in range(4)]
    for e in (-1, 1): s.add(s.cap((e * .03, 1.49, .07), (e * .1 * (.4 if e < 0 else 1), 1.2, .19), .016, .012), .008)                               # 깃
    s.add(s.cap((0, 1.42, -.01), (0, 1.55, .005), .064, .058), .03);
    for e in (-1, 1): s.add(s.ell((e * .12, .045, .245), (.062, .045, .11)), .02)
    for t in np.linspace(0, np.pi, 17): s.add(s.ell((.005 + .055 * np.cos(t), 1.14 - .2 * np.sin(t), .3 - .012 * np.sin(t)), (.0125,) * 3), .002)        # 염주
    s.v = np.maximum(s.v, .0 - s.y); return cat(s.mesh(10000), hmesh((0, 1.665, .015), ears=1.45, r=1.17))
def bongchang():
    s = F((-.7, -.02, -.52), (.72, 1.9, .5), .009)
    for hip, kn, an, toe in (((-.085, .92, 0), (-.175, .5, .07), (-.225, .07, -.02), (-.27, .035, .08)), ((.09, .92, 0), (.165, .5, .1), (.215, .07, .12), (.25, .035, .23))):
        s.add(s.cap(hip, kn, .108, .083), .04); s.add(s.cap(kn, an, .083, .068), .03); s.add(s.cap((an[0], .05, an[2] - .03), toe, .05, .042), .02); [s.add(s.cap(np.array(kn) * (1 - t) + np.array(an) * t + (-.05, .012, .03), np.array(kn) * (1 - t) + np.array(an) * t + (.05, -.012, .03), .036, .03), .03) for t in (.06, .5, .88)]
    s.add(s.tube([.84, .95, 1.1, 1.28, 1.4, 1.46], [.17, .172, .168, .2, .185, .07], [.118, .12, .118, .135, .11, .065], fold=lambda t, y: .004 * np.sin(23 * y + 3 * t)), .03)             # 웃옷
    for e in (-1, 1): s.add(s.cap((e * .075, 1.44, .075), (e * .012, 1.13, .128), .03, .014, (1, 1, .5)), .006)
    s.add(s.cap((0, 1.43, .082), (0, 1.16, .125), .014, .024, (1, 1, .5)), .004)                                               # 넥타이
    # 바람에 날리는 외투: 앞이 열린 껍데기
    ys = [.36, .6, .85, 1.1, 1.3, 1.41, 1.47]; A = [.45, .385, .315, .262, .25, .215, .1]; B = [.34, .29, .235, .195, .178, .145, .09]; cx = [.085, .055, .025, .005, 0, 0, 0]; cz = [-.11, -.08, -.05, -.025, -.01, -.005, -.005]
    fo = lambda t, y: np.interp(y, [.36, .8, 1.3, 1.45], [.034, .02, .006, 0]) * (np.sin(8 * t + 2.2 * y) * .7 + np.sin(13 * t - 3 * y) * .5)
    d = s.tube(ys, A, B, cx, cz, fo); d = np.maximum(d, -(d + .036)); I = lambda v: np.interp(s.y, ys, v); t = np.degrees(np.arctan2((s.x - I(cx)) / I(A), (s.z - I(cz)) / I(B))); op = np.interp(s.y, [.36, .8, 1.1, 1.3, 1.42], [72, 58, 42, 30, 20]); g = (op - np.abs(t - np.interp(s.y, [.36, 1.1, 1.4], [-10, -4, 0]))) * .0038; d = smax(d, g, .012); hem = .4 + .05 * np.sin(t * .05 + 1); s.add(np.maximum(d, hem - s.y), .012)
    for e in (-1, 1): s.add(s.cap((e * .1, 1.47, .055), (e * .165, 1.2, .135), .036, .022, (1, 1, .55)), .01)                         # 외투 깃
    s.add(s.cap((-.19, 1.385, 0), (-.43, 1.27, .0), .09, .078), .04); s.add(s.cap((-.43, 1.27, .0), (-.505, 1.5, .075), .078, .06), .03); [s.add(s.cap((-.43 - .05 * k, 1.28 + .2 * k - .045, .02 * k + .02), (-.43 - .05 * k - .02, 1.28 + .2 * k + .045, .02 * k + .05), .062, .06), .02) for k in (.1, .6)]
    fist(s, (-.52, 1.575, .09), .047, (-.3, 0, 1)); s.add(s.ell((-.522, 1.632, .095), (.034, .045, .034)), .004); s.add(s.cap((-.522, 1.67, .095), (-.522, 1.69, .095), .012, .012), .003)                                                 # 수류탄
    s.add(s.cap((.19, 1.385, 0), (.375, 1.14, .03), .09, .08), .04); s.add(s.cap((.375, 1.14, .03), (.25, 1.2, .25), .08, .06), .03); fist(s, (.225, 1.215, .295), .046, (-.4, 0, 1))
    s.add(s.cap((0, 1.42, -.005), (-.01, 1.55, .01), .06, .055), .025);
    return cat(s.mesh(11500), hmesh((-.018, 1.66, .02), turn=-32, tilt=-5, hair='part', r=1.16))
def baekbeom():                                          # 앉은 좌상(흰 대리석): 두루마기, 둥근 안경
    s = F((-.6, -.02, -.5), (.6, 1.5, .62), .009); y0 = -.36
    Y = lambda p: (p[0], p[1] + y0, p[2])
    s.add(s.tube([.42, .6, .8, .95, 1.02], [.27, .25, .265, .22, .08], [.2, .185, .175, .13, .07], cz=[-.05, -.06, -.06, -.06, -.05], fold=lambda t, y: .006 * np.sin(11 * t + 4 * y)), 0)
    for e in (-1, 1):
        s.add(s.cap((e * .12, .5, -.02), (e * .17, .5, .36), .125, .12), .05); s.add(s.cap((e * .17, .47, .36), (e * .165, .1, .36), .125, .15), .05); s.add(s.ell((e * .15, .05, .46), (.055, .045, .1)), .02)
        s.add(s.cap((e * .22, .93, -.06), (e * .33, .68, .03), .09, .1), .04); s.add(s.cap((e * .33, .68, .03), (e * .2, .625, .3), .1, .075), .04); s.add(s.ell((e * .19, .635, .37), (.045, .03, .062)), .015); [s.add(s.cap((e * .19 + (i - 1.5) * .02, .64, .4), (e * .185 + (i - 1.5) * .021, .622, .455), .011, .009), .004) for i in range(4)]
    d = s.tube([.02, .2, .45, .6], [.34, .32, .3, .24], [.2, .2, .2, .16], cz=[.26, .25, .2, .1], fold=lambda t, y: .016 * np.sin(12 * t + 2 * y)); s.add(d, .05)
    for e in (-1, 1): s.add(s.cap((e * .05, 1.04, .02), (-.03 if e > 0 else -.02, .78, .125), .018, .016, (1, 1, .6)), .008)
    s.add(s.cap((-.05, .8, .13), (-.09, .6, .14), .02, .026, (1, 1, .5)), .008)                                               # 고름
    s.add(s.cap((0, .98, -.05), (0, 1.1, -.03), .062, .058), .03);
    bx = lambda a, b, c, e, f, g: np.maximum(np.maximum(np.abs(s.x - (a + b) / 2) - (b - a) / 2, np.abs(s.y - (c + e) / 2) - (e - c) / 2), np.abs(s.z - (f + g) / 2) - (g - f) / 2)
    s.add(bx(-.4, .4, 0, .44, -.34, .22), .01); s.add(bx(-.4, .4, .4, 1.0, -.36, -.27), .01); [s.add(bx(*(sorted((e * .33, e * .41))), .4, .66, -.34, .2), .01) for e in (-1, 1)]; return cat(s.mesh(9000), hmesh((0, 1.2, -.02), hair='short', glasses=True, r=1.17))
if __name__ == '__main__':
    o = {}
    for n, f in (('won', wonhyo), ('lee', bongchang), ('kim', baekbeom)): v, t = f(); o[n + '_v'] = np.round(v, 4).astype(np.float32); o[n + '_f'] = t.astype(np.int32); print(n, len(v), len(t), v.min(0), v.max(0))
    np.savez_compressed(os.path.join(HERE, 'statues.npz'), **o)
