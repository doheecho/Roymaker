#!/usr/bin/env python3
"""천변길을 실제 자리로 옮기며 따라 옮긴 것들(여러 번 돌려도 같은 값)."""
import re
from layout import *
from roads import cu,wid,SW,MD
s=open(MD,encoding='utf8').read()
def mv(i,x,z,rot=None):
    global s
    m=re.search(r'\{ id: %d, [^\n]*'%i,s);l=m[0];n=re.sub(r'x: [-\d.]+, z: [-\d.]+',f'x: {x:g}, z: {z:g}',l,count=1)
    if rot is not None: n=re.sub(r'rotationDeg: [-\d.]+',f'rotationDeg: {rot:g}',n)
    s=s.replace(l,n);print(i,l[:90],'→',x,z)
mv(546,-2477.8,-2549.1);mv(544,-1846.9,-2465.2);mv(560,-3065.9,-2827.5)
def stop(i,S,rot): p=pt(S,cu('S',S)+wid('S',S)/2+3.0);mv(i,round(p[0],1),round(p[1],1),rot)
stop(421,5132,-137.5)
from kakao import PT,K2R
import numpy as np
p=K2R([PT[12][0]+(168-605.5)*1.05698,PT[12][1]-(420-454)*1.05698]);mv(422,round(float(p[0]),1),round(float(p[1])+4,1))
for a in ('-6718.5, -3392.8','-6620, -3402','-6464.1, -3416.6'):
    m=re.search(r'\{ a: \[%s\][^\n]*?\}'%re.escape(a),s)
    if m and 'noLamp' not in m[0]: s=s.replace(m[0],m[0][:-2].rstrip()+', noLamp: true }');print('noLamp',a)
open(MD,'w',encoding='utf8').write(s)
