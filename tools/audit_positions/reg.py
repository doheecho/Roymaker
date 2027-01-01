import json,re,sys,collections,numpy as np; from PIL import Image; from scipy import ndimage as nd
sys.path.insert(0,'/home/claude/roymaker/tools'); from basemap import latlon,M as RM
D='/tmp/claude-tool-results/08b8464e-d739-565b-8e81-5cea32144186/mcp-remote-browser-blob-'
F={'1798836269938-ss4646-2b839a60':(37.567026,127.026144),'1798836269939-298fms-e3d16bb0':(37.557385,127.023894),'1798836269939-ae1xuc-92302dc3':(37.549745,127.027241),'1798836314590-58971k-fd92c824':(37.560090,127.030116),'1798836314592-v47tar-17e68c55':(37.567155,127.003846),'1798836314592-4mxfrq-1f8a5c2b':(37.542862,127.021571),'1798836314593-00rjg9-4f3f8d92':(37.559613,126.976256),'1798836314593-12o0ms-5036dd96':(37.576811,126.979399),'1798836314593-ahrrke-cfa7713b':(37.533705,126.971306),'1798836343032-8ufyiw-858409e3':(37.569334,127.017675),'1798836343032-yjx3if-4dabc76c':(37.560299,127.013577),'1798836343032-wzr43q-c6b3bb0d':(37.543229,126.964647),'1798836343032-5h6sb0-4ac44a80':(37.566069,126.987875),'1798836343033-vrb93q-11dba806':(37.552445,126.972712),'1798836343033-50o1un-f6af604b':(37.607588,126.972911),'1798836371293-r2iu5w-3d13a324':(37.577732,127.043671),'1798836371293-xym6kz-4d646f6a':(37.525991,126.968446),'1798836371293-tnfuhs-1e25ea20':(37.572392,127.031574),'1798836371294-mr9xlg-cc2f492a':(37.560751,126.999836),'1798836371294-matp35-164c6d04':(37.539809,126.997408),'1798836371294-1w1v9w-91135a10':(37.654551,127.081885)}
R=1.2367*156543.03392804097/2**17; IM=[]
for k,(la,lo) in F.items():
    im=np.array(Image.open(D+k+'.jpg').convert('RGB')).astype(int); s=im.shape[1]/1600; K=R/s; cx,cz=latlon(la,lo); ox,oz=cx-800*s*K,cz-(55+(992-55)/2)*s*K
    r,g,b=im[...,0],im[...,1],im[...,2]; m=(abs(r-g-9)<7)&(abs(g-b-7)<7)&(r>175)&(r<226); m=nd.binary_opening(nd.binary_closing(m,iterations=1),iterations=1); H=m.shape; v=np.zeros(H,bool); v[int(58*s):,:]=1; v[:int(105*s),:int(352*s)]=0; v[:, int(1555*s):]&=False
    e=m^nd.binary_erosion(m); dt=nd.distance_transform_edt(~e)*K; IM.append(dict(ox=ox,oz=oz,K=K,dt=np.minimum(dt,9),m=m,v=v,c=(cx,cz)))
def reg(W,rng=70):
    W=np.array(W,float); L=np.hypot(W[:,2]-W[:,0],W[:,3]-W[:,1]); P=[];w=[]
    for q,l in zip(W,L):
        n=max(2,int(l/3)); t=(np.arange(n)+.5)/n; P.append(np.c_[q[0]+(q[2]-q[0])*t,q[1]+(q[3]-q[1])*t])
    P=np.vstack(P); c=np.median(P,0); best=None
    for I in IM:
        q=((P-(I['ox'],I['oz']))/I['K']); ok=(q[:,0]>40)&(q[:,1]>90)&(q[:,0]<I['m'].shape[1]-90)&(q[:,1]<I['m'].shape[0]-40)
        if ok.mean()>(best[0] if best else .6): best=(ok.mean(),I,q[ok])
    if not best: return None
    f,I,q=best; K=I['K']; N=int(rng/K); S=np.zeros((2*N+1,2*N+1)); H=I['m'].shape
    if len(q)>6000: q=q[np.random.default_rng(0).choice(len(q),6000,False)]
    for a in range(-N,N+1):
        for b in range(-N,N+1):
            x=np.clip((q[:,0]+b).astype(int),0,H[1]-1); y=np.clip((q[:,1]+a).astype(int),0,H[0]-1); S[a+N,b+N]=I['dt'][y,x].mean()
    a,b=np.unravel_index(S.argmin(),S.shape); mn=S.min(); far=S.copy(); yy,xx=np.ogrid[:2*N+1,:2*N+1]; far[(yy-a)**2+(xx-b)**2<(12/K)**2]=99
    k=S<mn+.25*(np.median(S)-mn)*.3; return dict(dx=(b-N)*K,dz=(a-N)*K,mn=mn,z=S[N,N],md=np.median(S),alt=far.min(),n=len(q))
if __name__=='__main__':
    W=json.load(open('/home/claude/w/walls.json')); G=collections.OrderedDict()
    for w in W:
        if len(w['w'])<3: continue
        k=re.sub(r'(단지|땅|상가|정문|간판|동)$','',re.sub(r'[\d_(].*$','',w['model'])) or w['model']; G.setdefault(k,[]).append(w)
    out=[]
    for k,v in G.items():
        A=sum((q['w'] for q in v),[]); 
        if len(A)<8: continue
        a=np.array(A); 
        if np.ptp(a[:,0])>2500 or np.ptp(a[:,1])>1500: continue
        r=reg(A)
        if r: out.append((k,len(v),r,np.median(a[:,0]),np.median(a[:,1])))
    json.dump(out,open('/home/claude/w/reg.json','w'),default=float)
    out.sort(key=lambda t:-np.hypot(t[2]['dx'],t[2]['dz']))
    for k,n,r,x,z in out:
        conf=(r['md']-r['mn'])/max(.3,r['md']); sep=(r['alt']-r['mn'])/max(.1,r['md']-r['mn']); print(f"{k[:18]:18s} {n:3d} ({x:6.0f},{z:6.0f}) 동{r['dx']/1.56:+6.1f}m 남{r['dz']/1.56:+6.1f}m  맞음{r['mn']:.1f} 지금{r['z']:.1f} 보통{r['md']:.1f} 또렷{conf:.2f}/{sep:.2f} n{r['n']}")
