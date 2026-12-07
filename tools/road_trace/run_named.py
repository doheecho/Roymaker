import numpy as np, sys, json
sys.path.insert(0,'.')
from trace import route, signed_side, P, densify
from routes import ROUTES
from PIL import Image, ImageDraw
out={}
for name,r in ROUTES.items():
    path,via=route(r['via'])
    L=np.sum(np.hypot(*np.diff(path,axis=0).T))
    out[name]=[path.tolist()]
    print(name,len(path),"len px",round(L),"via len",round(np.sum(np.hypot(*np.diff(via,axis=0).T))))
c=np.load('jungnang_center.npy')
sb,_=route(c.tolist(), sidefn=-signed_side(P,densify(c)), wrong_pen=1.5)
cr=c[::-1].copy()
nb,_=route(cr.tolist(), sidefn=-signed_side(P,densify(cr)), wrong_pen=1.5)
out["동부간선도로_하행"]=[sb.tolist()]; out["동부간선도로_상행"]=[nb.tolist()]
for k in ("동부간선도로_하행","동부간선도로_상행"): print(k,len(out[k][0]),round(np.sum(np.hypot(*np.diff(np.array(out[k][0]),axis=0).T))))
json.dump(out,open('named_paths.json','w'))
im=Image.open('/home/user/Roymaker/img/editor_naver/map_wide.webp').convert('RGB')
a=(np.asarray(im)*0.55+110).astype(np.uint8); I=Image.fromarray(a); d=ImageDraw.Draw(I)
cols={"내부순환로":(220,0,0),"북부간선도로":(160,0,200),"강변북로":(0,120,255),"올림픽대로":(0,170,60),"수도권제1순환고속도로":(120,80,0),"구리포천고속도로":(255,120,0),"동부간선도로_하행":(255,0,150),"동부간선도로_상행":(0,200,200)}
for k,v in out.items():
    for p in v: d.line([tuple(q) for q in p],fill=cols[k],width=9)
I.resize((996,1356)).save('named_small.png')
for k,v in out.items():
    J=Image.fromarray(a.copy()); dj=ImageDraw.Draw(J)
    for p in v: dj.line([tuple(q) for q in p],fill=(220,0,0),width=14)
    J.resize((498,678)).save('one_'+k+'.png')
