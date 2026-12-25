import cv2,numpy as np,sys;pass
from gen_h import *
S=1.98125
def raw2px(p,g):return (g[0]+(p[0]+2404.5)/S,g[1]+(p[1]+631)/S)
def mask(f):
    im=cv2.imread(f).astype(int);b,g,r=im[...,0],im[...,1],im[...,2];m=((r>235)&(g>225)&(b<225)&(r-b>30)).astype(np.uint8);return cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
A=(mask('/home/claude/sl/ref/m3.jpg'),(968,312.5));B=(mask('/home/claude/sl/ref/m3n.jpg'),(936,616.5))
def ext(P,M,it=4,R=45):
    m,g=M;P=resamp(np.array(P,float),20)
    for _ in range(it):
        N=nor(P);c=[];w=[]
        for p,n in zip(P,N):
            t=np.arange(-R,R+.1,.5);q=[raw2px(p+n*a,g) for a in t];v=np.array([m[int(round(y)),int(round(x))] if 0<=int(round(y))<m.shape[0] and 0<=int(round(x))<m.shape[1] else 0 for x,y in q])
            i=np.where(v)[0]
            if len(i)<6:c.append(0);w.append(0);continue
            c.append((t[i[0]]+t[i[-1]])/2);w.append(t[i[-1]]-t[i[0]])
        P=smooth(P+N*np.array(c)[:,None],2)
    return P,np.array(w)
if __name__=='__main__':
    J=[[-2550,-781],[-2580,-700],[-2620,-590],[-2660,-480],[-2710,-350],[-2776,-188],[-2842,-69],[-2928,50],[-2965,120]]
    D=[[-1925,-130],[-2051.1,-340.7],[-2103.7,-460],[-2190,-590],[-2287.7,-690],[-2400,-755],[-2550.6,-789],[-2795.3,-775]]
    N=[[-2553,-793],[-2579,-861],[-2575,-980],[-2545,-1108],[-2476,-1287],[-2406.5,-1485],[-2361,-1653]]
    for n,P,M in(('장충단로',J,A),('동호로',D,A),('북쪽',N,B)):
        Q,w=ext(P,M);print(n);print([(round(float(a),0),round(float(b),0),round(float(c))) for (a,b),c in zip(Q[::2],w[::2])])
        np.save({'장충단로':'cJ','동호로':'cD','북쪽':'cN'}[n]+'.npy',Q)
