import cv2,numpy as np,pickle,sys;from nav import raw2h
D=pickle.load(open('net_h.pkl','rb'));P=pickle.load(open('park_h.pkl','rb'));m=cv2.imread('hx.png');o=cv2.addWeighted(m,.6,m,0,90)
f=lambda p:np.int32(raw2h(np.asarray(p,float))*4)
col=dict(e=(0,90,255),r=(200,0,200),b=(0,130,0),s=(120,80,0))
for g,c in((D['K0'],(60,170,60)),(D['KE'],(60,170,60)),(D['WE'],(200,90,0)),(D['W0'],(200,90,0))):
    for q in (g.geoms if hasattr(g,'geoms') else [g]): cv2.polylines(o,[f(q.exterior.coords)],True,c,1,cv2.LINE_AA,2)
for k,R in D['RD'].items(): cv2.polylines(o,[f(R.P)],False,col[R.cls],2 if R.cls!='e' else 3,cv2.LINE_AA,2)
for r in D['ND']:
    cv2.polylines(o,[f(r['Pc'])],False,(0,0,0),3,cv2.LINE_AA,2)
    if r['link']: cv2.polylines(o,[f([r['b'],r['link'][1]])],False,(90,90,90),2,cv2.LINE_AA,2)
for b in P['BIKE']: cv2.polylines(o,[f(b)],False,(30,30,200),1,cv2.LINE_AA,2)
for L in P['LOTS']+P['COURT']:
    x,z,w,d,a=L[:5];u=np.array([np.cos(a),np.sin(a)]);v=np.array([-u[1],u[0]]);c=np.array([x,z]);cv2.fillPoly(o,[f([c+u*i*w/2+v*j*d/2 for i,j in((1,1),(1,-1),(-1,-1),(-1,1))])],(60,60,60) if len(L)==5 else (0,140,255),cv2.LINE_AA,2)
cv2.imwrite('h_new.jpg',o)
J=[(3230,1300),(3550,1750),(3950,2250),(4600,2100),(4600,2650),(5300,2800),(5950,2900),(6600,2500),(7300,2250),(7950,2250),(8450,2450),(8950,2450),(9350,2150),(9700,1650),(10100,900),(10850,700)]
S=[cv2.resize(o[max(0,y-380):max(0,y-380)+760,max(0,x-400):max(0,x-400)+800],(500,475),interpolation=cv2.INTER_AREA) for x,y in J]
cv2.imwrite('/tmp/n1.jpg',np.vstack([np.hstack(S[i:i+4]) for i in range(0,8,4)]));cv2.imwrite('/tmp/n2.jpg',np.vstack([np.hstack(S[i:i+4]) for i in range(8,16,4)]))
