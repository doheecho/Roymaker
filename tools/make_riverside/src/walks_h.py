import pickle,json,numpy as np
from net import *;from shapely.geometry import LineString,Point
D=pickle.load(open('net_h.pkl','rb'));K=pickle.load(open('park_h.pkl','rb'));T=[]
def d(P,st=.8): return [[round(float(a),2),round(float(b),2)] for a,b in res(np.asarray(P,float),st)]
for i in (0,1,3,6,8,12,14,17,20,23,25,28,30,33,36):
    r=D['ND'][i];P=[r['Pc'][0],r['s0'],r['b']] if r['side']!='Y' else [r['Pc'][-1],r['b']]
    if r['link']: P=P+[r['link'][1]]
    T.append([f'나들목{i}{r["side"]}',d(P)])
for k in ['성산대교','양화대교','서강대교','마포대교','한강대교','동작대교','한남대교남','영동대교','잠실대교','올림픽대교','천호대교','광진교','구리암사대교']:
    R=D['RD'][k];up=np.nonzero(R.y-R.g>.6)[0];n=R.P;t=np.gradient(n,axis=0);t/=np.hypot(*t.T)[:,None];o=R.w/2+R.sw/2;S=n+np.stack([-t[:,1],t[:,0]],1)*o
    for nm,i in (('북끝',slice(0,60)),('남끝',slice(-60,None))): T.append([k+nm,d(S[i])])
B=[LineString(b) for b in K['BIKE']]
for k in ['성산대교','양화대교','서강대교','마포대교','원효대교','한강대교','동작대교','영동대교','청담대교','잠실대교','올림픽대교','천호대교']:
    for b,l in zip(K['BIKE'],B):
        g=l.intersection(D['RD'][k].line)
        if g.is_empty: continue
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            s=l.project(q);c=cum(b);i=(c>s-45)&(c<s+45)
            if i.sum()>4: T.append([k+' 밑',d(b[i])])
json.dump(T,open('../walks.json','w'),ensure_ascii=False);print(len(T))
