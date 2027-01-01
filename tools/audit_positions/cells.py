import json,sys,numpy as np; sys.path.insert(0,'/home/claude/roymaker/tools'); from basemap import raw_latlon,latlon
W=json.load(open('/home/claude/w/walls.json')); P=[]
for w in W:
    if len(w['w'])<4: continue
    a=np.array(w['w'],float); P.append(np.c_[(a[:,0]+a[:,2])/2,(a[:,1]+a[:,3])/2][::max(1,len(a)//60)])
P=np.vstack(P); print(len(P),latlon(37.5551875,127.0245625))
R=1.2367*156543.03392804097/2**17; w,h=(1600-30)*R-40,(992-50)*R-60; print('1px',R,'칸',w,h); left=P.copy(); C=[]
while len(left):
    best=None
    for i in range(0,len(left),max(1,len(left)//150)):
        for ax in(0,.25,.5,.75,1):
            x0=left[i,0]-w*ax; k=(left[:,0]>=x0)&(left[:,0]<=x0+w); q=left[k]
            for az in(0,.25,.5,.75,1):
                z0=left[i,1]-h*az; n=((q[:,1]>=z0)&(q[:,1]<=z0+h)).sum()
                if best is None or n>best[0]: best=(n,x0,z0)
    n,x0,z0=best; k=(left[:,0]>=x0)&(left[:,0]<=x0+w)&(left[:,1]>=z0)&(left[:,1]<=z0+h); q=left[k]; cx,cz=(q.min(0)+q.max(0))/2; left=left[~k]
    if n<60: continue
    ox=cx; la,lo=raw_latlon(ox,cz); C.append(dict(n=int(n),cx=float(ox),cz=float(cz),la=la,lo=lo))      # 지도 가운데 = 보이는 부분 가운데보다 왼쪽 160px
print(len(C),sum(c['n'] for c in C)); json.dump(C,open('/home/claude/w/cells.json','w')); [print(i,c['n'],round(c['cx']),round(c['cz']),f"#map=17/{c['la']:.6f}/{c['lo']:.6f}") for i,c in enumerate(C)]
print('----')
for i,c in enumerate(C):
    a=raw_latlon(c['cx']-1400/2*R,c['cz']+800/2*R); b=raw_latlon(c['cx']+1400/2*R,c['cz']-800/2*R); c['url']=f"https://www.openstreetmap.org/export/embed.html?bbox={a[1]:.6f}%2C{a[0]:.6f}%2C{b[1]:.6f}%2C{b[0]:.6f}&layer=mapnik"; print(i,c['n'],c['url'])
json.dump(C,open('/home/claude/w/cells.json','w'))
