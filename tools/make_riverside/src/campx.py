# python3 campx.py 시트 '이름:px,py,dy>px,py,dy,fov' — 지도 그림 좌표로 캡처
import sys,subprocess,numpy as np;sys.path.insert(0,'han')
from nav import h2raw
o=[]
for a in sys.argv[2:]:
    n,r=a.split(':');q=[]
    for t in r.split('>'):
        t=t.split(',');x,z=h2raw(np.array([float(t[0]),float(t[1])]));q.append(','.join([f'{x:.1f}',f'{z:.1f}']+t[2:]))
    o.append(n+':'+'>'.join(q))
subprocess.run(['python3','camr.py',sys.argv[1]]+o)
