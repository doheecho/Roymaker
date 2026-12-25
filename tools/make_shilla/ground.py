import json,numpy as np,shapely,gzip,base64,cv2,trimesh,scipy.ndimage as nd,sys
sys.path.insert(0,'/home/claude/sl')
from prof import *
exec(open('/home/claude/hn/gen.py').read().split('def segs(')[1].join(['def segs(','']).split('\ndef ')[0] if 0 else 'def segs('+open('/home/claude/hn/gen.py').read().split('def segs(')[1].split('    return out\n')[0]+'    return out\n')
J,D,W,N=[np.load(n+'.npy') for n in('cJ','cD','cW','cN')]
ND=np.array([-2552.,-786.]);AY=np.array([-1875,-43.3]);SE=np.array([-2988.,222.]);NW=np.array([-2983.3,-1483.8]);NN=np.array([-2347.6,-1668.1])
sel=lambda Q,c:[tuple(q) for q in Q[c(Q)]]
cJ=smooth(resamp(np.array([ND,(-2559,-740)]+sel(J,lambda Q:(Q[:,1]>-690)&(Q[:,1]<-175)&(abs(Q[:,1]+332)>25))[::2]+[(-2804,-158),(-2833,-112),(-2862,-69),(-2890,-25),(-2917,12),(-2942,55),(-2962,110),(-2978,170),tuple(SE)]),4),4)
s=lambda q:q[:,0]
east=smooth(resamp(np.array([AY]+sel(D,lambda Q:(s(Q)<-1925)&(s(Q)>-2480))[::2]+[(-2515,-783),ND]),4),6)
west=smooth(resamp(np.array([ND,(-2600,-785.5),(-2650,-784),(-2700,-780),(-2750,-776),(-2795,-773)]+sel(W,lambda Q:(s(Q)<-2805)&(Q[:,1]>-1380))[::3]+[tuple(NW)]),4),6)
cN=smooth(resamp(np.array([ND,(-2562,-850)]+sel(N,lambda Q:(Q[:,1]<-905)&(Q[:,1]>-1500))[::3]+[(-2383,-1557),tuple(NN)]),4),5)
gA=(-2496.2,-731.7);ia=int(np.argmin(np.hypot(*(east-[-2492,-781]).T)))
gS=np.array(m2r(*px(1888,446)));gd=np.array([.365,-.93]);k=np.argmin([shapely.LineString([gS,gS+gd*80]).distance(shapely.Point(q)) for q in east]);iS=int(k)
RO=[]
def add(P,cuts,note,step=150,**kw):
    for a,b,p,q,c in segs(P,cuts,step):RO.append((p,q,c,dict(kw,c=note)))
add(east,(ia,iS),'동호로(장충체육관 앞)',width=40,sidewalk=8,lanes=8)
add(west,(),'동호로(동대입구역~퇴계로5가)',width=40,sidewalk=8,lanes=8)
i1=near(cJ,(-2804,-158));i2=near(cJ,(-2917,12))
add(cJ[:i1+1],(),'장충단로(신라호텔 앞)',width=36,sidewalk=6,lanes=6)
for n_,w_ in enumerate((33,30,27,24)):
    a_,b_=[i1+round((i2-i1)*k/4) for k in(n_,n_+1)];add(cJ[a_:b_+1],(),'장충단로(남산2호터널 입구 앞, 차츰 좁아짐)',width=w_,sidewalk=5,lanes=4)
add(cJ[i2:],(),'장충단로(남산 쪽)',width=22,sidewalk=5,lanes=4)
add(cN,(),'장충단로(장충동~광희동사거리)',width=34,sidewalk=7,lanes=6)
RO.append((east[ia],np.array(gA),None,dict(width=28,sidewalk=0,townGate=True,c='신라호텔 진입로 입구')))
RO.append((east[iS],gS,None,dict(width=16,sidewalk=0,townGate=True,c='신라면세점 쪽 샛길 입구')))
# ── 도로 높이 ──
def profJ():
    c=cum(cJ);y=np.array([float(nat(*q)) for q in cJ]);w=np.zeros(len(cJ))
    for i,q in enumerate(cJ):
        p=shapely.Point(q)
        if q[1]>-150 or p.distance(U)>45:continue
        e=U.exterior.interpolate(U.exterior.project(p));y[i]=Y0+K*float(hRaw(e.x,e.y))-.1;w[i]=1
    k=np.where(w)[0];a=[(c[0],-29.0)]+[(c[i],y[i]) for i in k if cJ[i][1]>-690]
    e=near(cJ,(-2890,-25));a+=[(c[i],y[i]) for i in range(e,len(cJ))];a=np.array(a);y=np.interp(c,a[:,0],a[:,1]);return nd.gaussian_filter1d(y,8,mode='nearest')
def profD():
    c=cum(east);y=np.array([float(nat(*q)) for q in east]);i0=near(east,(-2099,-445));i1=near(east,(-2290,-668))
    f=[(c[i],y[i]) for i in range(i0+1)];f.append((c[i1],-26.2));f+=[(c[near(east,(-2373,-720))],-27.2),(c[near(east,(-2441,-761))],-28.0),(c[-1],-29.0)]
    f=np.array(f);z=np.interp(c,f[:,0],f[:,1]);return nd.gaussian_filter1d(z,8,mode='nearest')
yJ,yD=profJ(),profD()
wst=west[:near(west,(-2795,-773))+1];yW=np.array([float(nat(*q)) for q in wst]);yW[:14]=np.interp(np.arange(14),[0,13],[-29,yW[13]]);yW=nd.gaussian_filter1d(yW,6,mode='nearest')
if __name__=='__main__':
    ring=shapely.union_all([U.buffer(48),shapely.LineString(cJ[:near(cJ,(-2942,55))]).buffer(60,cap_style='flat'),shapely.LineString(east[near(east,(-2099,-445)):]).buffer(70,cap_style='flat'),shapely.LineString(wst[:50]).buffer(60,cap_style='flat')]).buffer(25).buffer(-25)
    ring=shapely.Polygon(ring.exterior);b=ring.bounds;C=3;ox,oz=np.floor(b[0])-18,np.floor(b[1])-18;nx=int((b[2]+18-ox)/C)+2;nz=int((b[3]+18-oz)/C)+2
    X,Z=np.meshgrid(ox+C*np.arange(nx),oz+C*np.arange(nz));NT=nat(X,Z);inr=shapely.contains_xy(ring,X,Z);inu=shapely.contains_xy(U.buffer(1),X,Z)
    H=NT.copy();fx=~inr
    def road(P,Y,w):
        T=shapely.STRtree([shapely.Point(p) for p in P]);pts=shapely.points(X.ravel(),Z.ravel());(ii,jj),d=T.query_nearest(pts,return_distance=True,all_matches=False);d=d.reshape(X.shape);jj=jj.reshape(X.shape);m=(d<=w)&inr&~inu&~fxr;H[m]=Y[jj][m];fxr[m]=1
    fxr=np.zeros(X.shape,bool)
    road(east,yD,29);road(cJ,yJ,26);road(wst,yW,29)
    fx|=fxr;H[inu]=(Y0+K*hRaw(X,Z))[inu];fx|=inu
    # 비탈: 라플라스
    H[~fx]=NT[~fx]
    e,o=[((np.add.outer(np.arange(nz),np.arange(nx))%2)==k)&~fx for k in(0,1)]
    for it in range(1500):
        for m in(e,o):
            A_=np.zeros_like(H);A_[1:-1,1:-1]=(H[:-2,1:-1]+H[2:,1:-1]+H[1:-1,:-2]+H[1:-1,2:])/4;H[m]+=1.9*(A_-H)[m]
    db=shapely.distance(ring.exterior,shapely.points(X,Z));wb=np.clip(db/36,0,1);wb=wb*wb*(3-2*wb);H=np.where(inr&~inu,NT+(H-NT)*np.where(shapely.distance(U,shapely.points(X,Z))<12,1,wb),H)
    g=np.hypot(*np.gradient(H,C));print('격자',nx,nz,'최대 기울기(부지 밖)',g[inr&~inu].max().round(2),'변화',(H-NT)[~inu].min().round(1),(H-NT)[~inu].max().round(1))
    # ── 부지 안쪽: GLB 바닥 밑 ──
    x0,z0,x1,z1=[int(v) for v in(-203,-215,204,227)];q=1;T_,S_=np.meshgrid(np.arange(x0,x1+1,q),np.arange(z0,z1+1,q))
    UM=shapely.transform(U,lambda a:(a-[OX,OZ])/K);inm=shapely.contains_xy(UM,T_,S_);HG=hAt(T_,S_)
    low=np.full(HG.shape,99.);s_=trimesh.load('/home/claude/shilla/out/place_신라호텔_장충체육관.glb',process=False)
    for n in s_.graph.nodes_geometry:
        M,gn=s_.graph[n];me=s_.geometry[gn];v=trimesh.transform_points(me.vertices,M);t=v[me.faces];nr=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);ln=np.linalg.norm(nr,axis=1);ok=(abs(nr[:,1])>.6*ln)&(ln>.2)
        for tr in t[ok]:
            a=max(x0,int(np.floor(tr[:,0].min())));b_=min(x1,int(np.ceil(tr[:,0].max())));c=max(z0,int(np.floor(tr[:,2].min())));d=min(z1,int(np.ceil(tr[:,2].max())))
            if a>b_ or c>d:continue
            XX,ZZ=np.meshgrid(np.arange(a,b_+1),np.arange(c,d+1));(ax,ay,az),(bx,by,bz),(cx,cy,cz)=tr;dt=(bz-cz)*(ax-cx)+(cx-bx)*(az-cz)
            l1=((bz-cz)*(XX-cx)+(cx-bx)*(ZZ-cz))/dt;l2=((cz-az)*(XX-cx)+(ax-cx)*(ZZ-cz))/dt;l3=1-l1-l2;m=(l1>=-.02)&(l2>=-.02)&(l3>=-.02)
            sub=low[c-z0:d-z0+1,a-x0:b_-x0+1];y=l1*ay+l2*by+l3*cy;sub[m]=np.minimum(sub[m],y[m])
    print('지하 칸',((low<HG-1)&inm).sum(),low[inm].min())
    idx=tuple(nd.distance_transform_edt(~inm,return_distances=False,return_indices=True))
    I=np.where(inm,np.minimum(HG,low),99);I=nd.minimum_filter(I,5);I=np.where(I>90,HG,I)
    di=nd.distance_transform_edt(inm);I=np.where(di<3,np.minimum(HG,I),I)[idx];I=Y0+K*(I-np.clip(.08+di*.08,.08,.32))
    f=2;mk=np.zeros((HG.shape[0]*f,HG.shape[1]*f),np.uint8);cv2.fillPoly(mk,[np.round((np.array(UM.exterior.coords)-[x0,z0])*f).astype(np.int32)],1);mk0=mk.copy();mk=cv2.dilate(mk,np.ones((3,3),np.uint8))
    bb=lambda a:base64.b64encode(gzip.compress(a,9,mtime=0)).decode()
    def pack(a):a=np.round(a*100).astype(np.int16);return bb(np.diff(a,axis=1,prepend=0).astype(np.int16).tobytes())
    rd=lambda L:[[round(float(a),1),round(float(b),1)] for a,b in L]
    out=dict(i=[x0,z0,1,HG.shape[1],HG.shape[0]],m=[x0,z0,.5,mk.shape[1],mk.shape[0]],fit=[OX,OZ,K],F=bb(np.packbits(mk0).tobytes()),M=bb(np.packbits(mk).tobytes()),I=pack(I),J=pack(Y0+K*(np.where(inm,HG,HG[idx])+.08)),
      edge=np.round(np.array(shapely.segmentize(UM.simplify(.1),4).exterior.coords)[:-1],2).tolist(),o=[ox,oz,C,nx,nz],O=pack(H),ring=rd(ring.simplify(1).exterior.coords[:-1]))
    open('/home/claude/roymaker/shilla_ground_data.js','w').write('// 신라호텔·장충체육관(place_신라호텔_장충체육관.glb) 땅 높이 — tools/make_shilla/ground.py로 만든 파일(손으로 고치지 않는다)\n// i: GLB 바로 밑 높이(모델 1m), m: 부지 안/밖(모델 0.5m), J: 부지 바닥(걷고 달리는 면)\n// o/O: 부지 둘레와 장충단로·동호로의 땅 높이(raw 3m 격자). ring 밖은 원래 지형 그대로다\nexport const SHILLA_GROUND = '+json.dumps(out,separators=(',',':'))+';\n')
    import os;print(os.path.getsize('/home/claude/roymaker/shilla_ground_data.js')//1024,'KB')
    json.dump(dict(R=[[list(map(float,p)),list(map(float,q)),None if c is None else list(map(float,c)),d] for p,q,c,d in RO],U=rd(U.exterior.coords[:-1]),ring=rd(ring.exterior.coords[:-1])),open('gen.json','w'),ensure_ascii=False)
    np.savez('dbg.npz',H=H,NT=NT,X=X,Z=Z)
    for r in RO:print(r[3]['c'],np.round(r[0],1),np.round(r[1],1),None if r[2] is None else np.round(r[2],1))
    print('yJ',yJ[::10].round(1));print('yD',yD[::12].round(1))
