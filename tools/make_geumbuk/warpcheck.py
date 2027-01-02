from layout import *
from layout import _o,_n
import numpy as np
g=np.stack(np.meshgrid(np.arange(-325,64,3.),np.arange(-571,-175,3.)),-1).reshape(-1,2)
e=.5;f=fwd;J=(f(g+[e,0])-f(g-[e,0]))/(2*e),(f(g+[0,e])-f(g-[0,e]))/(2*e);d=J[0][:,0]*J[1][:,1]-J[0][:,1]*J[1][:,0]
q=Polygon([(-237,-205),(-282,-176),(-297,-193),(-313,-223),(-322,-268),(-327,-330),(-283,-346),(-230,-358),(-207,-376),(-194,-423),(-195,-503),(-187,-548),(-185,-569.6),(-1,-571.9),(25,-549),(49,-492),(63,-448),(62,-227),(-167,-227)])
import shapely;m=shapely.contains_xy(q,g[:,0],g[:,1]);print('접힘',(d[m]<.1).sum(),'최소',d[m].min().round(2),'최대',d[m].max().round(2)); print(g[m][d[m]<.25][:20])
r=f(_o)-_n;print('제어점 오차',np.abs(r).max(0).round(1)); b=np.hypot(*(f(back(g[m]))-g[m]).T);print('역변환 오차',b.max().round(2)); print('E',E.is_valid,E.area)
