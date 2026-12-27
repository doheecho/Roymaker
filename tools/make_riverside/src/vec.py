import numpy as np,cv2
from skimage.morphology import skeletonize
from scipy import ndimage as ndi
from kgeo import K2R
def graph(mask,minlen=14):
    """마스크 → 뼈대 그래프. edges: [(점들 px, 폭들)], 끝점은 갈림목 가운데로 모은다"""
    dt=cv2.distanceTransform(mask.astype(np.uint8),cv2.DIST_L2,5)
    sk=skeletonize(mask>0);sk=np.pad(sk,1)
    nb=cv2.filter2D(sk.astype(np.uint8),-1,np.ones((3,3),np.float32),borderType=cv2.BORDER_CONSTANT);nb=np.where(sk,nb-1,0).astype(np.uint8)
    J=sk&(nb>=3);nj,lab,_,cc=cv2.connectedComponentsWithStats(J.astype(np.uint8),connectivity=8);cen=cc[1:,::-1]
    seg=sk&~J;ns,sl,sst,_=cv2.connectedComponentsWithStats(seg.astype(np.uint8),connectivity=8);del seg,J,nb;obj=[(slice(t[1],t[1]+t[3]),slice(t[0],t[0]+t[2])) for t in sst[1:]];E=[]
    for i,o in enumerate(obj):
        ys,xs=np.nonzero(sl[o]==i+1);ys+=o[0].start;xs+=o[1].start
        S=set(zip(ys.tolist(),xs.tolist()))
        def nbs(p): return [(p[0]+a,p[1]+b) for a in(-1,0,1) for b in(-1,0,1) if (a or b) and (p[0]+a,p[1]+b) in S]
        ends=[p for p in S if len(nbs(p))<=1];p=ends[0] if ends else next(iter(S));path=[p];seen={p}
        while True:
            q=[r for r in nbs(p) if r not in seen]
            if not q: break
            q.sort(key=lambda r:abs(r[0]-p[0])+abs(r[1]-p[1]));p=q[0];path.append(p);seen.add(p)
        def jn(p):
            w=lab[p[0]-1:p[0]+2,p[1]-1:p[1]+2];w=w[w>0];return int(w[0]) if len(w) else 0
        a,b=jn(path[0]),jn(path[-1])
        P=np.array(path,float)[:,::-1]-1
        w=dt[np.clip(P[:,1].astype(int),0,mask.shape[0]-1),np.clip(P[:,0].astype(int),0,mask.shape[1]-1)]*2
        if (a==0 or b==0) and len(P)<minlen+np.median(w)*.7 and (a or b): continue  # 잔가지
        ca=np.array(cen[a-1])[::-1]-1 if a else None;cb=np.array(cen[b-1])[::-1]-1 if b else None
        if a: P=np.vstack([ca,P]);w=np.r_[w[:1],w]
        if b: P=np.vstack([P,cb]);w=np.r_[w,w[-1:]]
        E.append(dict(P=P,w=w,a=a,b=b))
    # 가지가 둘뿐인 갈림목은 잇는다
    while True:
        deg={}
        for k,e in enumerate(E):
            for s in 'ab':
                if e[s]: deg.setdefault(e[s],[]).append((k,s))
        t=next((v for v in deg.values() if len(v)==2 and v[0][0]!=v[1][0]),None)
        if not t: break
        (i,s),(j,r)=t;A,B=E[i],E[j];PA,wA=(A['P'],A['w']) if s=='b' else (A['P'][::-1],A['w'][::-1]);PB,wB=(B['P'],B['w']) if r=='a' else (B['P'][::-1],B['w'][::-1])
        n=dict(P=np.vstack([PA,PB[1:]]),w=np.r_[wA,wB[1:]],a=A['a' if s=='b' else 'b'],b=B['b' if r=='a' else 'a'])
        E=[e for k,e in enumerate(E) if k not in(i,j)]+[n]
    return E
def smooth(P,s=6):
    if len(P)<8: return P
    from scipy.ndimage import gaussian_filter1d
    Q=np.stack([gaussian_filter1d(P[:,i],min(s,len(P)/4),mode='nearest') for i in(0,1)],1);Q[0]=P[0];Q[-1]=P[-1];return Q
def rdp(P,eps):
    if len(P)<3: return P
    d=P[-1]-P[0];L=np.hypot(*d)
    h=np.abs(d[0]*(P[:,1]-P[0,1])-d[1]*(P[:,0]-P[0,0]))/L if L>1e-6 else np.hypot(*(P-P[0]).T)
    i=int(h.argmax())
    return np.vstack([P[[0]],P[[-1]]]) if h[i]<eps else np.vstack([rdp(P[:i+1],eps)[:-1],rdp(P[i:],eps)])
