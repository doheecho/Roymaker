# 한남더힐과 맞닿는 자리 자료를 다시 뽑는다: 독서당로39길 높이·남쪽 가장자리 → ../make_thehill/gil39.json
from layout import *
r = RBY['r39']; R = []
for d in np.arange(0, r.line.length, 1.5):
    p = r.line.interpolate(d); q = L2R(p.x, p.y)
    if q[0] > -1900 and q[1] > 2580: R.append([round(float(q[0]), 2), round(float(q[1]), 2), round(float(r.f(d)), 2)])
json.dump(dict(road=R, div=[[round(float(a), 2), round(float(b), 2)] for a, b in DIV], note='tools/make_oksudong/seam.py로 만든 독서당로39길 남쪽(raw x, z, 높이)과 그 남쪽 가장자리 — 한남더힐 부지의 북쪽 경계'), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_thehill/gil39.json'), 'w'), ensure_ascii=False); print(len(R), len(DIV))
