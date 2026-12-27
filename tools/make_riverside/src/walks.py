import pickle,json,numpy as np,sys
from net import *
from shapely.geometry import LineString,Point
D=pickle.load(open('net_j.pkl','rb'));K=pickle.load(open('park_j.pkl','rb'));T=[]
def d(P,st=.8): return [[round(float(a),2),round(float(b),2)] for a,b in res(np.asarray(P),st)]
B=[(np.asarray(b),LineString(b)) for b in K['BIKE']]
for k in ['성동교','가람교','A','군자교','A돌아B1','장안교','중랑교','월릉교','북부간선','월계1교','창동교','상계교','노원교','상도교']:
    R=D['RD'][k]
    for j,(b,l) in enumerate(B):
        g=l.intersection(R.line)
        if g.is_empty: continue
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            s=l.project(q);c=cum(b);i=(c>s-45)&(c<s+45)
            if i.sum()>4: T.append([f'{k} 밑 {j}',d(b[i])])
for k in ['살곶이다리','방학보행교','녹천보행교','경춘철교','도봉보행교']: T.append([k,d(D['RD'][k].P)])
for q in K['FB']: T.append(['작은다리',d(q)])
R=D['RD']['장평교'];i=(R.y-R.g>.6);P=R.P[np.nonzero(i)[0][0]-6:np.nonzero(i)[0][-1]+7];t=np.gradient(P,axis=0);t/=np.hypot(*t.T)[:,None];T.append(['장평교 보도',d(P+np.stack([-t[:,1],t[:,0]],1)*14)])
T.sort(key=lambda t:t[1][0][1]);json.dump(T,open('../walks.json','w'),ensure_ascii=False);print(len(T))
