# 이동장과 잘라낼 구역을 warp.json으로 — python3 warp_json.py 출력.json
import sys, json, shapely
from shapely.ops import triangulate
from layout import *
from layout import _o
from ground import OLDG, samp, gh
def ears(P):
    g = shapely.constrained_delaunay_triangles(P); return [list(t.exterior.coords)[:3] for t in g.geoms]
T = ears(E); print('자를 삼각형', len(T), round(sum(Polygon(t).area for t in T) - E.area, 3))
mv = lambda re_, b, c, s, d, f0, f1: dict(re=re_, b=b, c=c, s=s, d=d, y=[float(samp(OLDG['F'], *f0)) - 21, gh(*f1) - 21])      # 이름, 옛 범위, 옛 가운데, 배율, 새 가운데, 높이를 맞출 앞마당(옛·새)
MOVES = [mv('^산마을', [-99, -516, 99, -504.6], [33.2, -510.2], [1.2, 1, 1.05], [21.3, -507.2], (41.5, -510), (31, -507)), mv('^산마을', [-99, -528.3, 99, -516], [29.2, -521.3], [1.15, 1, 1], [20.9, -520.2], (37.5, -521), (30, -520)), mv('^산마을', [-99, -560, 26.4, -533.7], [20.9, -538.8], [.9, 1, 1], [-2.7, -557.0], (27.5, -540), (3.5, -557)), mv('^산마을', [-99, -540, 99, -528.3], [25.5, -531.2], [1.4, 1, 1.12], [-.2, -544], (33, -531), (10, -544)),
    mv('^베이글', [-99, -999, 9.8, 0], [2.95, -241], [1.08, 1, 1.18], [-9.5, -237.6], (3, -227.2), (-9.5, -221.5)), mv('^베이글', [24.3, -999, 99, 0], [31.8, -240.3], [.92, 1, 1], [21.9, -241.2], (31.8, -227.2), (21.9, -228)), mv('^베이글', [9.8, -999, 24.3, -243.5], [17, -250.5], [1.25, 1, 1.2], [6, -246], (17, -227.2), (8.6, -221.5)), mv('^베이글', [9.8, -243.5, 24.3, 0], [17.05, -235], [.92, 1, .98], [8.6, -228.4], (17, -227.2), (8.6, -221.5)), mv('^메가커피', [-999, -999, 999, 999], [50, -237.8], [.78, .78, .78], [50.2, -231.2], (47, -228), (48, -222)),
    dict(re='LittlePrinceBlueMural', b=[-99, -999, 99, 0], c=[-73.5, -274.3], s=[1, 1.34, 1.34], d=[-78.42, -265.15], y=[-9.0, -9.45])]      # 파란 벽화: 저장소 주인이 넣은 원래 벽면을 그대로 옮긴다(다시 그리지 말 것)
json.dump(dict(fit=[-107, -21, -388, 1.585], P=_o.tolist(), C=WF.tolist(), rig=RIG, band=BAND_R, tris=T, moves=MOVES, drop='^(리드앤톡|스윗메르헨(?!_SouthAnnex_LittlePrinceBlueMural)|산마을_(Merged_)?B1_(South|Annie|WoodDeck|WoodFascia|1F_Glass|2F_SouthBand|3F_TealPergola))', skip={'gb_signs': [0, 5, 27]}), open(sys.argv[1], 'w'))
