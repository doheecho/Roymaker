import json,numpy as np,shapely,sys
sys.path.insert(0,'.')
from gen_h import *;from meas import ext,A,B
P=json.load(open('/home/claude/sl/poly.json'));OX,OZ,K=-2478,-425,1.585
m2r=lambda x,z:(OX+K*x,OZ+K*z);px=lambda u,v:((u-1520)/3.22,(v-870)/3.22);f=lambda a:[m2r(*px(u,v)) for u,v in a]
U=shapely.union_all([shapely.Polygon(f(P['HS'])).buffer(0),shapely.Polygon(f(P['AS'])).buffer(0)]).buffer(.3).buffer(-.3);U=shapely.Polygon(U.exterior)
HT=np.array(json.load(open('/home/claude/sl/ht.json'))).reshape(225,207)
def bil(F,u,v):
    u=np.clip(u,0,F.shape[1]-1.001);v=np.clip(v,0,F.shape[0]-1.001);i=u.astype(int);j=v.astype(int);p=u-i;q=v-j
    return (F[j,i]*(1-p)+F[j,i+1]*p)*(1-q)+(F[j+1,i]*(1-p)+F[j+1,i+1]*p)*q
hAt=lambda x,z:bil(HT,(np.asarray(x,float)+207)/2,(np.asarray(z,float)+219)/2)  # 모델 m
hRaw=lambda x,z:hAt((np.asarray(x)-OX)/K,(np.asarray(z)-OZ)/K)
G=np.array(json.load(open('/home/claude/sl/ground.json'))[0]).reshape(251,261)
nat=lambda x,z:bil(G,(np.asarray(x,float)+3150)/5,(np.asarray(z,float)+1000)/5)
Y0=-28.5
if __name__=='__main__':
    for n in('cJ','cD'):
        Q=np.load(n+'.npy')
        for q in Q[::2]:
            p=shapely.Point(q);c=U.exterior.interpolate(U.exterior.project(p));d=p.distance(U);print(n,[round(float(v)) for v in q],'d',round(d),'nat',round(float(nat(*q)),1),'model',round(float(Y0+K*hRaw(c.x,c.y)),1) if d<60 else '')
    Q,w=ext([[-2795,-773],[-2860,-790],[-2925,-860],[-2950,-940],[-2970,-1200],[-2983,-1484]],B);np.save('cW.npy',Q);print([[round(float(v)) for v in q] for q in Q[::3]],w[::3])
    E=np.array(shapely.segmentize(U,40).exterior.coords)
    for e in E:print([round(float(v)) for v in e],'nat',round(float(nat(*e)),1),'mod',round(float(Y0+K*hRaw(*e)),1),end='; ')
