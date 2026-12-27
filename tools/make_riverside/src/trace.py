import numpy as np,cv2,json
from skimage.graph import route_through_array
from vec import smooth,rdp
from kgeo import K2R
F=json.load(open('fj.json'));X0,Y1=504800,1165200
def f(i,x,y): return ((F[i][0]+(x-605.5)*2560/1211-X0)/2,(Y1-F[i][1]+(y-454)*2560/1211)/2)
def px2k(P): P=np.asarray(P,float);return np.stack([X0+P[:,0]*2,Y1-P[:,1]*2],1)
def px2raw(P): return K2R(px2k(P))
def trace(mask,W,snap=26,out=14.0,sm=9):
    """W: 모자이크 px 길잡이점 → 색 띠 가운데를 따라가는 선"""
    W=[list(w) for w in W];R=[]
    for w in W[1:-1] if len(W)>2 else []:
        x,y=int(w[0]),int(w[1]);a=mask[max(0,y-snap):y+snap+1,max(0,x-snap):x+snap+1]
        if a.any():
            d=cv2.distanceTransform(a.astype(np.uint8),cv2.DIST_L2,5);yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]];c=np.minimum(d,7)*1.5-np.hypot(yy-(y-max(0,y-snap)),xx-(x-max(0,x-snap)));c[a==0]=-1e9
            j=np.unravel_index(c.argmax(),c.shape);w[0]=max(0,x-snap)+j[1];w[1]=max(0,y-snap)+j[0]
    for p,q in zip(W[:-1],W[1:]):
        x0,x1=sorted((p[0],q[0]));y0,y1=sorted((p[1],q[1]));x0,y0,x1,y1=int(max(0,x0-60)),int(max(0,y0-60)),int(min(mask.shape[1],x1+60)),int(min(mask.shape[0],y1+60))
        a=(mask[y0:y1,x0:x1]>0).astype(np.uint8);d=cv2.distanceTransform(np.pad(a,1),cv2.DIST_L2,5)[1:-1,1:-1]
        c=np.where(a>0,1+7/(d+.6),out)
        P,_=route_through_array(c,(min(int(p[1])-y0,y1-y0-1),min(int(p[0])-x0,x1-x0-1)),(min(int(q[1])-y0,y1-y0-1),min(int(q[0])-x0,x1-x0-1)),fully_connected=True,geometric=True)
        P=np.array(P)[:,::-1]+[x0,y0];R.append(P if not R else P[1:])
    return smooth(np.vstack(R).astype(float),sm)
