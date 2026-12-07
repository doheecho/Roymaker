import numpy as np, json, sys
sys.path.insert(0,'.')
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize, disk, remove_small_objects
from graph import prune
from chains import chains_from_skeleton
from PIL import Image, ImageDraw
named=json.load(open('named_paths.json'))
NP=np.concatenate([np.array(p) for v in named.values() for p in v])
sk=np.load('sk_main.npy')
ys,xs=np.nonzero(sk)
d,_=cKDTree(NP).query(np.stack([xs,ys],1))
rest=sk.copy(); rest[ys[d<20],xs[d<20]]=False
rest=prune(rest,40)
orange_chains=chains_from_skeleton(rest,min_len=200)
print("orange leftover chains",len(orange_chains),[int(np.sum(np.hypot(*np.diff(c,axis=0).T))) for c in orange_chains])
# yellow arterials
y=np.load('yellow.npy')
yc=ndi.binary_closing(y,structure=disk(6))
yc=remove_small_objects(yc,max_size=150)
ysk=skeletonize(yc)
ysk=prune(ysk,40)
# existing user roads (raw) -> px
import subprocess
segs=json.loads(subprocess.check_output(['node','--input-type=module','-e','const m=await import("/home/user/Roymaker/map_data.js"); const {roadPolylineRaw}=await import("/home/user/Roymaker/road_markings.js"); console.log(JSON.stringify(m.ROAD_SEGMENTS.filter(s=>s.kind!=="expressway").map(s=>roadPolylineRaw(s))))']))
W,H=4980,6780; MINX,MINZ=-6412.02098471807,-17263.143044925593; WD,DP=18845.34767148555,25656.919119010447; S,OX,OZ=1.2367,227.09,-302.86
def raw2px(x,z): return ((x-OX)/S-MINX)/WD*W, ((z-OZ)/S-MINZ)/DP*H
ex=[]
for pl in segs:
    for (x,z) in pl: ex.append(raw2px(x,z))
ex=np.array(ex)
yy,yx=np.nonzero(ysk)
d1,_=cKDTree(ex).query(np.stack([yx,yy],1))
d2,_=cKDTree(NP).query(np.stack([yx,yy],1))
allor=np.stack(np.nonzero(sk)[::-1],1)
d3,_=cKDTree(allor).query(np.stack([yx,yy],1))
drop=(d1<35)|(d2<14)|(d3<14)
ysk[yy[drop],yx[drop]]=False
ysk=prune(ysk,30)
yellow_chains=chains_from_skeleton(ysk,min_len=60)
# join chains end-to-end across gaps (subway overlays / labels) when directions agree
def endinfo(c,front):
    p=c[0] if front else c[-1]; q=c[min(15,len(c)-1)] if front else c[max(-16,-len(c))]
    v=p-q; n=np.hypot(*v); return p,(v/n if n else v)
changed=True
while changed:
    changed=False; best=None
    for i in range(len(yellow_chains)):
        for j in range(len(yellow_chains)):
            if i==j: continue
            for fi in (False,True):
                for fj in (False,True):
                    ci=yellow_chains[i][::-1] if fi else yellow_chains[i]
                    cj=yellow_chains[j][::-1] if fj else yellow_chains[j]
                    pi,vi=endinfo(ci,False); pj,vj=endinfo(cj,True)
                    g=pj-pi; L=np.hypot(*g)
                    if L>200 or L<1: continue
                    gu=g/L
                    if np.dot(vi,gu)>0.85 and np.dot(-vj,gu)>0.85 and (best is None or L<best[0]): best=(L,i,j,fi,fj)
    if best:
        _,i,j,fi,fj=best
        ci=yellow_chains[i][::-1] if fi else yellow_chains[i]
        cj=yellow_chains[j][::-1] if fj else yellow_chains[j]
        yellow_chains[i]=np.concatenate([ci,cj]); yellow_chains.pop(j); changed=True
yellow_chains=[c for c in yellow_chains if np.sum(np.hypot(*np.diff(c,axis=0).T))>=350]
print("yellow chains",len(yellow_chains),int(sum(np.sum(np.hypot(*np.diff(c,axis=0).T)) for c in yellow_chains)))
json.dump({"orange":[c.tolist() for c in orange_chains],"yellow":[c.tolist() for c in yellow_chains],"existing_px":ex.tolist()},open('generic_paths.json','w'))
im=Image.open('/home/user/Roymaker/img/editor_naver/map_wide.webp').convert('RGB')
a=(np.asarray(im)*0.55+110).astype(np.uint8); I=Image.fromarray(a); dr=ImageDraw.Draw(I)
for p in ex: dr.point(tuple(p),fill=(120,120,120))
for v in named.values():
    for p in v: dr.line([tuple(q) for q in p],fill=(220,0,0),width=10)
for c in orange_chains: dr.line([tuple(q) for q in c],fill=(255,140,0),width=10)
for c in yellow_chains: dr.line([tuple(q) for q in c],fill=(0,140,0),width=10)
I.resize((996,1356)).save('all_small.png')
