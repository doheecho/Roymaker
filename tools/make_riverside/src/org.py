import numpy as np,cv2,pickle
from masks import masks;from vec import *
m=np.load('mj.npy',mmap_mode='r');M=masks(m)
np.savez_compressed('mj_masks.npz',**{k:np.packbits(v) for k,v in M.items()},shape=m.shape[:2])
o=M['org'].astype(np.uint8);pass
# 글자는 주황 길 위에 있을 때만 메운다: 주황을 크게 닫은 안쪽
big=cv2.morphologyEx(o,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19)))
g=((M['lab']&big)|o)
g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
# 작은 구멍 메움
inv=1-g;n,l,st,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
for i in np.nonzero(st[:,4]<260)[0]: 
    x,y,w,h=st[i,:4];g[y:y+h,x:x+w][l[y:y+h,x:x+w]==i]=1
n,l,st,_=cv2.connectedComponentsWithStats(g);k=np.zeros(n,np.uint8)
for i in range(1,n):
    if max(st[i,2],st[i,3])>90 and st[i,4]>900: k[i]=1
g=k[l];cv2.imwrite('org.png',g*255);E=graph(g);pickle.dump(E,open('org.pkl','wb'));print(len(E))
m=np.load('mj.npy');o=cv2.addWeighted(m,.5,m,0,110);del m
rng=np.random.default_rng(1)
for i,e in enumerate(E):
    c=tuple(int(v) for v in rng.integers(0,200,3));P=smooth(e['P']);cv2.polylines(o,[np.int32(P)],False,c,4);q=P[len(P)//2];cv2.putText(o,f"{i}:{np.median(e['w'])*.8:.0f}",(int(q[0])+6,int(q[1])),0,.9,(0,0,200),2)
cv2.imwrite('org_ov.jpg',o)
