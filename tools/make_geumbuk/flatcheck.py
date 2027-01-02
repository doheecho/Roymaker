# 운동장·교사동·농구코트·주차장이 같은 높이인지 확인: python3 flatcheck.py 모델.glb
import sys, trimesh
from ground import *
Z={'본관':C([(645,418),(985,355),(1138,345),(1138,437),(988,440),(655,500)]),'뒤 교사동':C([(682,263),(1112,197),(1120,275),(690,338)]),'서쪽 건물':C([(555,522),(648,512),(685,722),(605,737)]),'운동장':C([(692,519),(888,489),(952,777),(745,808)]),'농구코트':C([(784,822),(917,806),(925,870),(792,884)]),'주차장':C([(940,450),(1090,440),(1040,700),(975,715)])}
if __name__=='__main__':
    s=trimesh.load(sys.argv[1],process=False);V=[]
    for nn in s.graph.nodes_geometry:
        T,k=s.graph.get(nn);m=s.geometry[k]
        if not hasattr(m,'faces') or not any(q in nn for q in('gb_','금북초')):continue
        f=trimesh.transform_points(m.vertices,T)[m.faces];n=np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]);l=np.linalg.norm(n,axis=1)+1e-9;up=n[:,1]/l>.9;V.append(np.c_[f[up].mean(1)*1.585+[-107,0,-388],l[up]/2*2.5])
    V=np.vstack(V)
    for k,p in Z.items():
        P=Polygon(p);m=shapely.contains_xy(P.buffer(-.5),gx,gz);q=V[shapely.contains_xy(P,V[:,0],V[:,2])&(V[:,1]<23.5)&(V[:,1]>15)]
        print(k,'| 걷는 바닥',F[m].min().round(2),'~',F[m].max().round(2),'| 모델 바닥',[(float(a),int(b)) for a,b in sorted(((h,q[np.abs(q[:,1]-h)<.05][:,3].sum()) for h in np.unique(q[:,1].round(1))),key=lambda t:-t[1])[:4]])
