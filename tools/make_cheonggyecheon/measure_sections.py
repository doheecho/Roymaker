# 참고용: 카카오맵 화면을 이어 붙인 그림(m.png)에서 물·둔치 폭을 읽어 sections.npz의 바탕을 만든 스크립트. 다시 돌리려면 화면 캡처가 필요하다.
import cv2,numpy as np,json
from cgeo import PT
from scipy.ndimage import median_filter,gaussian_filter1d
im=cv2.imread('m.png').astype(int);X0,Y1=494250,1131720;u=1.05698
def sp(n,x,y): return (PT[n][0]+(x-605.5)*u-X0, Y1-PT[n][1]+(y-454)*u)
C=[sp(*q) for q in [(0,720,484),(0,900,495),(0,960,503),(0,1105,515),(1,150,430),(1,300,442),(1,450,462),(1,600,470),(1,743,480),(1,900,505),(1,1050,540),(1,1200,575),
 (2,260,470),(2,400,510),(2,560,533),(2,680,540),(2,850,540),(2,1100,530),(3,105,502),(3,300,482),(3,578,457),(3,800,430),(3,1050,410),(3,1190,403),(4,60,545),(4,150,535),(4,350,505),(4,560,475),(4,652,457),(4,800,430),(4,1000,380),(4,1115,350),(5,100,490),(5,300,440),(5,415,424),(5,600,422),(5,946,422),(5,1200,420),(6,150,493),(6,300,490),(6,500,475),(6,750,463),(6,930,462),(6,1150,462),(7,100,460),(7,421,456),(7,800,452),(7,1130,450),(8,60,695),(8,180,675),(8,300,625),(8,450,540),(8,600,440),(8,720,360),(8,850,275),(8,1000,200),(8,1150,162),(9,50,350),(9,200,337),(9,350,345),(9,520,385),(9,700,440),(9,900,515),(9,1100,585),(9,1190,618),(10,110,295),(10,300,360),(10,500,430),(10,700,505),(10,887,565),(10,1050,570),(10,1180,560),(11,60,705),(11,200,645),(11,300,610),(11,400,530),(11,510,435),(11,650,325),(11,800,215),(11,950,120),(11,1100,60),(12,30,365),(12,150,315),(12,300,305),(12,400,305),(12,600,320),(12,800,335),(12,1000,365),(12,1200,410),(13,30,70),(13,200,115),(13,400,195),(13,600,300),(13,800,430),(13,1000,590),(13,1120,730),(13,1190,880),(14,420,20),(14,500,180),(14,600,430),(14,700,640),(14,800,870),(15,470,20),(15,560,240),(15,700,570),(15,840,870),(16,510,60),(16,640,380),(16,750,650),(16,850,880),(17,540,60),(17,650,340),(17,740,560),(17,780,750),(17,790,890),(18,565,60),(18,560,300),(18,530,500),(18,490,700),(18,440,900)]]
P=np.array(C,float)
# 매끈하게 재표본(5 wcong=2m)
def res(P,st):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t=np.arange(0,d[-1],st);return np.stack([np.interp(t,d,P[:,i]) for i in(0,1)],1)
def smooth(P,s):
    return np.stack([gaussian_filter1d(P[:,i],s,mode='nearest') for i in(0,1)],1)
Q=smooth(res(P,5),12);H,W=im.shape[:2]
isw=lambda c:(abs(c-np.array([235,214,161])).max(-1)<14)
isg=lambda c:((c[...,1]-c[...,0]>14)&(c[...,1]-c[...,2]>4)&(c[...,1]>190))
def scan(Q):
    T=np.gradient(Q,axis=0);T/=np.hypot(*T.T)[:,None];N=np.stack([-T[:,1],T[:,0]],1)  # 화면 기준 +N = 오른쪽(남)
    off=np.arange(-170,171);XY=Q[:,None]+N[:,None]*off[None,:,None];xi=np.clip(XY[...,0].round().astype(int),0,W-1);yi=np.clip(XY[...,1].round().astype(int),0,H-1)
    c=im[yi,xi];return N,off,isw(c),isg(c),c
for it in range(3):
    N,off,w,g,c=scan(Q)
    lim=np.where(np.arange(len(Q))*5>np.hypot(*np.diff(P[:83],axis=0).T).sum(),60,28)
    a=np.full(len(Q),np.nan);b=a.copy()
    for i in range(len(Q)):
        k=np.where(w[i]&(abs(off)<lim[i]))[0]
        if len(k)>6: a[i],b[i]=off[k[0]],off[k[-1]]
    ok=~np.isnan(a);I=np.arange(len(Q));a=np.interp(I,I[ok],a[ok]);b=np.interp(I,I[ok],b[ok])
    a=median_filter(a,31);b=median_filter(b,31)
    if it<2: Q=smooth(Q+N*((a+b)/2)[:,None],10);Q=res(Q,5)
gl=np.zeros(len(Q));gr=gl.copy()
for i in range(len(Q)):
    m=(w[i]|g[i])
    for s,arr in((-1,gl),(1,gr)):
        last=0;j=170
        o=0
        while 0<=j+s*o<341 and o<170:
            if m[j+s*o]: last=o
            elif o-last>13: break
            o+=1
        arr[i]=s*last
gl=median_filter(gl,41);gr=median_filter(gr,41)
np.savez('sec.npz',Q=Q,N=N,a=a,b=b,gl=gl,gr=gr)
o=im.astype(np.uint8).copy()
for v,col in((a,(255,0,0)),(b,(255,0,0)),(gl,(0,0,255)),(gr,(0,0,255)),(0*a,(0,0,0))): cv2.polylines(o,[np.int32(Q+N*v[:,None])],False,col,3)
L=np.arange(len(Q))*5*.4
for i in range(0,len(Q),50): 
    p=tuple(np.int32(Q[i]-N[i]*70));cv2.putText(o,str(int(L[i])),p,0,.9,(200,0,200),3)
cv2.imwrite('sec.png',o)
print(len(Q),L[-1]);
for i in range(0,len(Q),50): print(int(L[i]),a[i],b[i],gl[i],gr[i],end=' | ')
xs=[(0,1100),(1000,3500),(3400,5900),(5800,8300),(8200,10700),(10600,13100),(13000,15500),(15400,18000)]
for j,(x0,x1) in enumerate(xs):
    s=Q[(Q[:,0]>x0)&(Q[:,0]<x1)];y0,y1=int(max(0,s[:,1].min()-220)),int(s[:,1].max()+220);cv2.imwrite(f'sec{j}.jpg',o[y0:y1,x0:x1] if y1-y0<1500 else cv2.resize(o[y0:y1,x0:x1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
