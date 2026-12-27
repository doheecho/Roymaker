import pickle,numpy as np,cv2
from trace import *
from scipy.ndimage import gaussian_filter1d,uniform_filter1d
z=np.load('mj_masks.npz');sh=tuple(z['shape']);U=lambda k:np.unpackbits(z[k])[:sh[0]*sh[1]].reshape(sh)
wht=U('wht').astype(np.float32);grn=U('grn').astype(np.float32);org=(cv2.imread('org.png',0)>0)
s=np.load('sec_j.npz');P,N,a,b,gl,gr=[s[k] for k in('P','N','a','b','gl','gr')];n=len(P)
cap=np.full(n,400.);cap[:110]=75;cap[110:240]=70;gl=np.minimum(gl,cap)
off=np.arange(-230,231);XY=P[:,None]+N[:,None]*off[None,:,None];xi=np.clip(XY[...,0].round().astype(int),0,sh[1]-1);yi=np.clip(XY[...,1].round().astype(int),0,sh[0]-1)
w=wht[yi,xi];g=grn[yi,xi];w3=uniform_filter1d(w,3,axis=1)
def shift(A,k): B=np.roll(A,k,1);return B
gin=np.minimum(uniform_filter1d(shift(g,6),5,axis=1),uniform_filter1d(shift(g,-6),5,axis=1))
sc=w3*(.35+gin)   # 양옆이 풀밭인 흰 띠
sc=uniform_filter1d(sc,3,axis=0)
R={}
for side,lo,hi in(('L',a-gl+5,a-5),('R',b+5,b+gr-5)):
    bad=(off[None]<lo[:,None])|(off[None]>hi[:,None]);mid=(lo+hi)/2
    c=-3*sc+np.where(bad,3.,0)+.004*abs(off[None]-mid[:,None])
    D=np.zeros_like(c);B=np.zeros(c.shape,int);D[0]=c[0];m=4
    for i in range(1,n):
        best=np.full(len(off),1e9);arg=np.zeros(len(off),int)
        for k in range(-m,m+1):
            v=np.roll(D[i-1],k)+.12*abs(k);t=v<best;best[t]=v[t];arg[t]=k
        D[i]=best+c[i];B[i]=arg
    j=int(D[-1].argmin());o=np.zeros(n)
    for i in range(n-1,-1,-1): o[i]=off[j];j=(j-B[i,j])%len(off)
    hit=np.array([sc[i,int(o[i]+230)]>.5 for i in range(n)]);o=np.clip(o,np.minimum(lo,mid),np.maximum(hi,mid));R[side]=gaussian_filter1d(o,2.5);print(side,'찾은 비율',hit.mean().round(2))
pickle.dump(R,open('paths_j.pkl','wb'))
o=cv2.addWeighted(np.load('mj.npy'),.8,np.zeros(sh+(3,),np.uint8),0,30)
for k in R: cv2.polylines(o,[np.int32(P+N*R[k][:,None])],False,(0,0,230),4)
cv2.imwrite('/tmp/s2.jpg',cv2.resize(np.hstack([o[y:y+1500,x:x+1000] for y,x in((18600,3500),(16500,5300),(13300,4900),(9900,4800),(7100,3400),(4200,3000),(1100,2300))]),None,fx=.38,fy=.38,interpolation=cv2.INTER_AREA))
