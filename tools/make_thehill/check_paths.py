# 산책길 점검: 1 raw마다 높이가 0.7 넘게 뛰는 자리와 동에 너무 붙은 자리를 찍는다
from ground import *
for i, l in enumerate(PA):
    q = np.array([l.interpolate(d).coords[0] for d in np.arange(0, l.length, 1.)]); h = gha(q[:, 0], q[:, 1]); dd = np.diff(h); k = np.nonzero(np.abs(dd) > .7)[0]; near = {n: round(d['ft'].distance(l), 1) for n, d in DONG.items() if d['ft'].distance(l) < 5}
    print(i, len(h), near, [(int(t), round(float(dd[t]), 1), [round((q[t][0] + 2662.6) / .5199), round((q[t][1] - 2613.3) / .5199)]) for t in k][:8])
