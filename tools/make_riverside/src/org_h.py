import numpy as np,cv2,pickle
from vec import *
m=cv2.imread('hx.png');h=cv2.cvtColor(m,cv2.COLOR_BGR2HSV);H,S,V=[h[...,i].astype(np.int16) for i in range(3)]
print('주황',m[1500+275,2950+0+ 60] if 0 else '',h[980+350,2950+300],h[2150+600,4750+900],'노랑',h[980+700,2950+520],'물',h[2000,3700],'풀',h[1500+700,3950+150])
org=((H>=11)&(H<=20)&(S>=70)&(S<165)&(V>=225)).astype(np.uint8);lab=((H>=6)&(H<=20)&(S>90)&(V>=70)&(V<225)).astype(np.uint8)
big=cv2.morphologyEx(org,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
g=(lab&big)|org
wat=((H>=100)&(H<=108)&(S>=60)&(S<130)&(V>=215)).astype(np.uint8);yel=((H>=21)&(H<=30)&(S>=45)&(V>=235)).astype(np.uint8);grn=((H>=33)&(H<=52)&(S>=18)&(S<80)&(V>=215)).astype(np.uint8)
np.savez_compressed('h_masks.npz',org=org,wat=wat,yel=yel,grn=grn)
g=cv2.morphologyEx(g,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
n,l,st,_=cv2.connectedComponentsWithStats(1-g,connectivity=4)
for i in np.nonzero(st[:,4]<40)[0]: x,y,w,hh=st[i,:4];g[y:y+hh,x:x+w][l[y:y+hh,x:x+w]==i]=1
n,l,st,_=cv2.connectedComponentsWithStats(g);k=np.zeros(n,np.uint8)
for i in range(1,n): k[i]=max(st[i,2],st[i,3])>28 and st[i,4]>180
g=k[l];cv2.imwrite('h_org.png',g*255)
