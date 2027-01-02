import json,gzip,numpy as np,collections,math
from scipy.spatial import cKDTree
O=json.load(gzip.open('/home/claude/w/osm.json.gz')); M=1.56
BIG=('motorway','trunk','primary','secondary','tertiary')
def dens(g,st=8):
    g=np.array(g,float); d=np.hypot(*np.diff(g,axis=0).T); k=d>.05; P=[];U=[]
    for a,b,l in zip(g[:-1][k],g[1:][k],d[k]):
        n=max(1,round(l/st)); t=(np.arange(n)+.5)/n; P.append(a+(b-a)*t[:,None]); U.append(np.repeat([(b-a)/l],n,0))
    return (np.vstack(P),np.vstack(U)) if P else (np.zeros((0,2)),np.zeros((0,2)))
def build():
    P=[];U=[];A=[]
    for i,w in enumerate(O['hw']):
        p,u=dens(w['g']); P.append(p);U.append(u); big=w['h'].startswith(BIG); link='link' in w['h']; A.append(np.repeat([[big,bool(w['o']) and not link,link,i,w['b']=='t']],len(p),0))
    P,U,A=np.vstack(P),np.vstack(U),np.vstack(A).astype(int)
    # 상하행이 따로 그려진 길은 가운데 선을 만든다
    H=np.nonzero(A[:,1])[0]; T=cKDTree(P[H]); mid=[];mu=[];ma=[];used=np.zeros(len(P),bool)
    nb=T.query_ball_point(P[H],60)
    for q,js in zip(H,nb):
        j=H[js]; c=(U[j]@U[q])<-.94; j=j[c]
        if not len(j): continue
        d=P[j]-P[q]; al=abs(d@U[q]); pe=d@np.array([-U[q][1],U[q][0]]); k=al<6
        if not k.any(): continue
        e=pe[k][np.argmin(abs(pe[k]))]; mid.append(P[q]+np.array([-U[q][1],U[q][0]])*e/2); mu.append(U[q]); ma.append([*A[q][:1],0,0,A[q][3],A[q][4],round(abs(e))]); used[q]=1
    A=np.c_[A,np.zeros(len(A),int)]
    return dict(P=P,U=U,A=A,used=used,MP=np.array(mid),MU=np.array(mu),MA=np.array(ma))
if __name__=='__main__':
    print({k:len(v) if hasattr(v,'__len__') and not isinstance(v,str) else v for k,v in O.items()}); print(collections.Counter(w['h'] for w in O['hw'])); print(collections.Counter((r['k'],r['t']) for r in O['rw'])); R=build(); np.savez_compressed('osmr.npz',**R); print({k:v.shape for k,v in R.items()})
    print(len(O['bl']))
