import json,struct,numpy as np
T={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
    def __init__(s,p):
        b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];s.j=json.loads(b[20:20+n]);s.b=b[28+n:]
    def acc(s,i):
        a=s.j['accessors'][i];v=s.j['bufferViews'][a['bufferView']];k=N[a['type']];t=np.dtype(T[a['componentType']]);o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0) or t.itemsize*k
        r=np.ndarray((a['count'],k),t,s.b,o,(st,t.itemsize));return r.copy()
    def nodes(s):
        o=[]
        def M(n):
            if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
            t=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);t[:3,:3]=R*np.array(n.get('scale',[1,1,1]));t[:3,3]=n.get('translation',[0,0,0]);return t
        def w(i,m,par):
            n=s.j['nodes'][i];m=m@M(n);nm=n.get('name','')
            if 'mesh' in n:
                for p in s.j['meshes'][n['mesh']]['primitives']:
                    P=s.acc(p['attributes']['POSITION']);P=P@m[:3,:3].T+m[:3,3];Nn=s.acc(p['attributes']['NORMAL']) if 'NORMAL' in p['attributes'] else None
                    if Nn is not None: Nn=Nn@np.linalg.inv(m[:3,:3]);Nn/=np.maximum(np.linalg.norm(Nn,axis=1,keepdims=True),1e-9)
                    uv=s.acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else None
                    I=s.acc(p['indices']).ravel() if 'indices' in p else np.arange(len(P))
                    if np.linalg.det(m[:3,:3])<0: I=I.reshape(-1,3)[:,::-1].ravel()
                    o.append(dict(name=nm,path=par+[nm],P=P,N=Nn,uv=uv,I=I,mat=p.get('material'),attr=list(p['attributes'])))
            for c in n.get('children',[]): w(c,m,par+[nm])
        for r in s.j['scenes'][0]['nodes']: w(r,np.eye(4),[])
        return o
