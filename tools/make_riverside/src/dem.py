import json,numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
_D=json.load(open('/home/claude/gw/han/dem.json'));G={}
for k,d in _D.items():
    nx=int(round((d['x1']-d['x0'])/d['s']))+1;a=np.array([np.nan if v is None else v for v in d['r']],float).reshape(-1,nx);G[k]=(d,a)
def ground(P,k='j'):
    d,a=G[k];P=np.asarray(P,float);i=np.clip((P[...,1]-d['z0'])/d['s'],0,a.shape[0]-1);j=np.clip((P[...,0]-d['x0'])/d['s'],0,a.shape[1]-1)
    return map_coordinates(np.nan_to_num(a,nan=-40),[i,j],order=1)
