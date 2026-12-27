from trace import *;import pickle
from masks import masks
from scipy.ndimage import median_filter,gaussian_filter1d
m=np.load('mj.npy',mmap_mode='r');z=np.load('mj_masks.npz');sh=tuple(z['shape']);U=lambda k:np.unpackbits(z[k])[:sh[0]*sh[1]].reshape(sh)
wat=U('wat');grn=U('grn')
# 흐린 판(0·1번 화면) 물·풀 색
h=cv2.cvtColor(np.array(m[19000:]),cv2.COLOR_BGR2HSV);H,S,V=[h[...,i].astype(int) for i in range(3)]
wat[19000:]|=((H>=92)&(H<=106)&(S>=14)&(V>=215)).astype(np.uint8);grn[19000:]|=((H>=28)&(H<=55)&(S>=9)&(S<75)&(V>=200)).astype(np.uint8)
def L(*a): return [f(i,x,y) for i,x,y in a]
C=L((0,960,470),(0,1130,200),(1,330,800),(1,640,480),(1,800,330),(1,1000,190),(2,300,560),(2,700,500),(2,1000,500),(3,300,400),(3,600,560),(3,1000,690),(4,200,780),(4,450,740),(4,620,500),(4,760,250),(4,900,60),(5,480,650),(5,760,290),(5,880,60),(6,560,640),(6,700,300),(6,820,60),(7,600,700),(7,720,430),(7,770,170),(8,680,700),(8,640,400),(8,600,100),(9,720,700),(9,600,430),(9,470,250),(9,350,70),(10,700,750),(10,540,560),(10,400,350),(10,360,100),(11,600,700),(11,560,400),(11,500,100),(12,520,700),(12,640,430),(12,780,250),(12,840,60),(13,690,700),(13,640,400),(13,590,100),(14,670,700),(14,660,400),(14,655,100),(15,650,700),(15,640,400),(15,630,100),(16,680,700),(16,620,400),(16,520,150),(17,880,750),(17,700,600),(17,520,430),(17,400,250),(17,390,70),(18,780,750),(18,690,560),(18,540,400),(18,380,220),(18,280,60),(19,830,700),(19,650,540),(19,480,360),(19,370,160),(20,590,850),(20,630,600),(20,690,350),(20,670,150),(21,660,800),(21,590,620),(21,555,400),(21,540,100),(22,690,800),(22,670,560),(22,590,350),(22,480,100),(23,740,830),(23,690,600),(23,680,350),(23,610,100),(24,750,800),(24,640,550),(24,590,200),(25,580,800),(25,610,430),(25,680,200),(26,560,850),(26,630,480),(26,660,250),(26,700,60),(27,930,800),(27,940,560),(27,850,300),(27,760,100),(28,950,820),(28,900,500),(28,850,150),(28,830,2))
P=trace(wat,C,snap=16,out=4,sm=22)
def res(P,st):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t=np.arange(0,d[-1],st);return np.stack([np.interp(t,d,P[:,i]) for i in(0,1)],1)
P=res(P,12.5);P=np.stack([gaussian_filter1d(P[:,i],8,mode='nearest') for i in(0,1)],1)
def scan(P,R=230):
    T=np.gradient(P,axis=0);T/=np.hypot(*T.T)[:,None];N=np.stack([-T[:,1],T[:,0]],1)  # 상류로 갈 때 +N = 오른쪽(동·남)
    off=np.arange(-R,R+1);XY=P[:,None]+N[:,None]*off[None,:,None];xi=np.clip(XY[...,0].round().astype(int),0,sh[1]-1);yi=np.clip(XY[...,1].round().astype(int),0,sh[0]-1)
    return N,off,wat[yi,xi]>0,grn[yi,xi]>0
for it in range(3):
    N,off,w,g=scan(P);n=len(P);a=np.full(n,np.nan);b=a.copy()
    for i in range(n):
        k=np.nonzero(w[i]&(abs(off)<95))[0]
        if len(k)>25:
            # 가장 긴 덩어리(끊김 14px까지 이음)
            c=np.split(k,np.nonzero(np.diff(k)>14)[0]+1);c=max(c,key=len);a[i],b[i]=off[c[0]],off[c[-1]]
    ok=~np.isnan(a);I=np.arange(n);a=median_filter(np.interp(I,I[ok],a[ok]),15);b=median_filter(np.interp(I,I[ok],b[ok]),15)
    if it<2: P=res(np.stack([gaussian_filter1d((P+N*((a+b)/2)[:,None])[:,i],8,mode='nearest') for i in(0,1)],1),12.5)
# 자동차전용도로 자리(법선과 만나는 곳)
M=pickle.load(open('main_j.pkl','rb'));X={}
for k,Q in M.items():
    Q=Q[::4];r=np.full(n,np.nan)
    for i in range(n):
        d=Q-P[i];u=d@N[i];t=d[:,0]*N[i][1]-d[:,1]*N[i][0]
        c=np.nonzero((np.sign(t[1:])!=np.sign(t[:-1]))&(abs(u[1:])<230))[0]
        if len(c): r[i]=u[c+1][abs(u[c+1]).argmin()]
    X[k]=r
gl=np.zeros(n);gr=np.zeros(n)
for i in range(n):
    for s,ar,e in((-1,gl,a[i]),(1,gr,b[i])):
        lim=min([abs(X[k][i]-e)-(24 if k in 'NT' else 11) for k in X if not np.isnan(X[k][i]) and np.sign(X[k][i]-e)==s] or [200])
        j0=int(230+e);last=0
        for o in range(1,int(min(200,max(lim,1)))):
            j=j0+s*o
            if not 0<=j<461: break
            if g[i,j] or w[i,j]: last=o
            elif o-last>12: break
        ar[i]=min(last,max(lim,0))
gl=median_filter(gl,11);gr=median_filter(gr,11)
gl=gaussian_filter1d(gl,2);gr=gaussian_filter1d(gr,2);a=gaussian_filter1d(a,1.5);b=gaussian_filter1d(b,1.5)
np.savez('sec_j.npz',P=P,N=N,a=a,b=b,gl=gl,gr=gr,**{'x'+k:v for k,v in X.items()})
print(n,n*10,'m');
for i in range(0,n,60): print(i,*[int(v[i]) if not np.isnan(v[i]) else '-' for v in(a,b,gl,gr,X['A'],X['B'],X['N'],X['T'])],end=' | ')
o=cv2.addWeighted(np.load('mj.npy'),.75,np.zeros(sh+(3,),np.uint8),0,50)
for v,c in((a,(255,0,0)),(b,(255,0,0)),(a-gl,(0,0,230)),(b+gr,(0,0,230)),(0*a,(0,0,0))): cv2.polylines(o,[np.int32(P+N*v[:,None])],False,c,4)
for i in range(0,n,20): cv2.putText(o,str(i),tuple(np.int32(P[i])),0,1.3,(200,0,200),4)
cv2.imwrite('sec_ov.jpg',o)
Q=[]
for y in list(range(0,17500,2500)):
    s=P[(P[:,1]>y)&(P[:,1]<y+2500)];c=int(s[:,0].mean());x=min(max(0,c-450),sh[1]-900);Q.append(o[y:y+2500,x:x+900])
cv2.imwrite('/tmp/s1.jpg',cv2.resize(np.hstack(Q),None,fx=.3,fy=.3,interpolation=cv2.INTER_AREA));cv2.imwrite('/tmp/s2.jpg',cv2.resize(o[17000:21000,0:6750],None,fx=.28,fy=.28,interpolation=cv2.INTER_AREA))
