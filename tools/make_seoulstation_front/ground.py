# 건물 윤곽(K)과 바닥. 길은 게임 도로가 그리고, 여기서는 길 사이 보도·교통섬·광장·공원만 만든다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
OUT = lambda x, z: outer(x, z) + .45
ASP = lambda x, z: outer(x, z) + .24                       # 찻길 사이 넓은 아스팔트(게임 도로 노면과 거의 같은 높이)
ISLH = lambda x, z: outer(x, z) + .62
reg = []; add = lambda n, g, f, m: reg.append((n, g, f if callable(f) else (lambda x, z: np.full(np.shape(x), float(f))), m))
B = dict(
 sev=[(690, -59), (698, -52), (708, -56), (715, -49), (740, -16), (750, 4), (759, 9), (758, 14), (755, 21), (759, 26), (747, 38), (727, 52), (722, 47), (712, 48), (690, 18), (660, -16), (665, -19), (658, -32), (667, -44)],
 gs=[(816, -4), (850, -19), (865, 9), (832, 28)], manu=[(860, -11), (897, -27), (903, -11), (868, 8)],
 gcp=[(722, -134), (732, -146), (758, -131), (768, -152), (780, -166), (808, -207), (817, -201), (827, -204), (900, -142), (858, -82), (848, -66), (740, -116)],
 hw=[(955, -96), (997, -112), (1022, -62), (980, -36), (973, -50)], gd=[(1005, -112), (1018, -119), (1033, -82), (1013, -71)],
 mt=[(757, 134), (833, 97), (861, 154), (790, 187), (775, 172)], sp=[(860, 122), (882, 111), (906, 157), (884, 168)], ct=[(888, 83), (942, 59), (947, 64), (952, 63), (962, 98), (907, 124), (902, 119), (892, 99)],
 sk=[(1002, 46), (1023, 38), (1022, 29), (1042, 24), (1076, 126), (1055, 133), (1052, 126), (1030, 132), (1010, 71)], ch=[(811, 184), (843, 168), (852, 183), (862, 181), (872, 204), (853, 214), (840, 201), (820, 203)],
 hil=[(850, 264), (874, 235), (885, 244), (888, 241), (938, 278), (925, 294), (912, 311), (907, 319), (892, 307), (897, 301)],
 fi=[(728, 471), (787, 445), (813, 508), (796, 516), (778, 534), (757, 533), (737, 521), (727, 508), (736, 489)], lg=[(845, 525), (927, 528), (926, 564), (917, 568), (917, 585), (873, 584), (833, 569), (825, 561), (832, 554), (844, 544)],
 tt=[(968, 522), (1023, 523), (1013, 563), (1003, 576), (961, 574), (962, 528)], tp=[(1030, 549), (1049, 549), (1050, 564), (1063, 568), (1062, 613), (1012, 608), (1013, 576), (1023, 573), (1024, 564), (1030, 564)],
 cj=[(1011, 423), (1021, 423), (1022, 413), (1066, 414), (1066, 428), (1068, 428), (1068, 452), (1066, 452), (1066, 464), (1021, 464), (1021, 453), (1012, 453)], hd=[(798, 374), (849, 349), (855, 384), (802, 404)], pt=[(650, 638), (683, 614), (697, 613), (720, 621), (748, 644), (727, 666), (657, 659), (649, 651)])
NAMED = list(B); B = {k: G_(*v).intersection(SITE.buffer(1.5)) for k, v in B.items()}; B = {k: Polygon(max(geoms(g), key=lambda q: q.area).exterior) for k, g in B.items()}
SQG = box(-7029, -246, -6879, -10)                         # 서울스퀘어·남대문경찰서 GLB(주인 것) 자리
_u = unary_union(list(B.values())).buffer(1); _gate = Point(-6728.9, -947.2).buffer(46)
_n0 = 0
for q in sorted(FT['small'], key=lambda q: -Polygon(q).area):
    g = G_(*q)
    if g.geom_type != 'Polygon' or g.area < 45 or not SITE.buffer(-.5).contains(g.centroid) or g.intersection(_u).area > .2 * g.area or g.intersects(SQG) or g.intersects(_gate): continue
    g = g.intersection(SITE.buffer(-.8)); g = geoms(g.difference(_u.buffer(-.9)), 40)
    if not g: continue
    g = Polygon(max(g, key=lambda q: q.area).simplify(.5).exterior); B[f's{_n0}'] = g; _u = _u.union(g.buffer(.25)); _n0 += 1
def base(k):
    c = np.array(LineString(B[k].exterior).segmentize(6).coords); h = OUT(*c.T); d = np.min([shapely.distance(r.buf(), shapely.points(*c.T)) for r in ROADS], axis=0); return round(float(np.average(h, weights=1 / (d + 3) ** 2)), 2)
BY = {k: base(k) for k in B}
for k in B: add('bld', B[k].buffer(-.3), BY[k] - .15, 'conc')
# ── 숭례문 마당 · 서울로 쉼터 · 교통섬 ──
SQ = BLK_GATE = max(geoms(SITE), key=lambda g: g.intersection(G_((880, -540), (990, -540), (990, -380), (860, -390))).area)
add('plaza', SQ.intersection(G_((900, -560), (1000, -560), (1000, -470), (985, -400), (965, -400), (950, -470), (895, -490))), OUT, 'dplaza'); add('path', LineString(D_((880, -480), (905, -430), (900, -390), (930, -360), (985, -352))).buffer(4), OUT, 'tpave'); add('lawn', SQ.intersection(G_((850, -560), (1010, -560), (1010, -349), (935, -345), (895, -366), (845, -388))), OUT, 'lawn')
for k, g in ISL.items(): add('isl', g, ISLH, 'paver2')
GP = G_((940, -12), (880, -36), (925, -106), (945, -106), (968, -58), (973, -40)); add('path', LineString(D_((888, -38), (915, -60), (938, -52), (960, -46))).buffer(2.6), OUT, 'tpave'); add('lawn', GP.intersection(SITE.buffer(-4)), OUT, 'lawn')                # 그랜드센트럴 앞 공원
CONS = G_((895, 205), (1055, 205), (1050, 250), (1035, 300), (1040, 385), (1095, 392), (1090, 402), (1000, 402), (1000, 470), (905, 470), (893, 420), (868, 330), (915, 325), (945, 275), (890, 232)); add('soil', CONS, OUT, 'soil')
SQY = round(float(outer(-7030, -110)[0]) + .45, 2); add('sq', SQG.intersection(SITE), SQY - .25, 'paver2'); add('lot', G_((1055, 265), (1090, 265), (1090, 375), (1052, 375)), OUT, 'asphalt'); add('lot', G_((975, 405), (1008, 405), (1008, 470), (975, 470)), OUT, 'asphalt')
add('lawn', unary_union([G_((1068, 400), (1090, 400), (1095, 470), (1072, 470)), G_((1085, -20), (1092, 20), (1120, 100), (1140, 170), (1105, 190), (1092, 140), (1060, 20), (1052, 10)), G_((1062, 150), (1135, 200), (1130, 250), (1090, 255), (1060, 210))]), OUT, 'lawn')
for q in (((820, 590), (925, 596), (925, 606), (822, 598)), ((1068, 540), (1092, 540), (1090, 625), (1068, 620)), ((706, 540), (722, 530), (765, 552), (760, 566))): add('lawn', G_(*q), OUT, 'lawn')
_y = YEL.intersection(G_((380, -128), (640, -128), (690, -40), (790, 60), (780, 140), (700, 200), (700, 520), (790, 590), (740, 660), (560, 730), (380, 500))).difference(unary_union([r.buf() for r in ROADS if r.sw > 0])).buffer(-.8).buffer(.8)
add('sev', B['sev'].buffer(34).intersection(SITE).difference(_y), OUT, 'paver2')
add('road', _y, ASP, 'asph')
WEST = G_((390, -500), (880, -560), (860, -470), (690, -150), (600, -60), (455, -60)); add('front', WEST, OUT, 'conc'); add('front', SITE, OUT, 'paver2')
_e = open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read(); exec(_e[_e.index('used = None; REG = []'):])
gh0 = gh
if __name__ == '__main__': print(len(REG), 'free', len(FREE), '작은 건물', _n0, {k: BY[k] for k in NAMED})
