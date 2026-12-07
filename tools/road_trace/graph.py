import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize, disk
from collections import defaultdict
N8=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
def build(sk):
    """skeleton -> (nodes, edges) edges = list of pixel paths [(y,x),...] between nodes (deg!=2)"""
    ys,xs=np.nonzero(sk); S=set(zip(ys.tolist(),xs.tolist()))
    def nb(p): return [(p[0]+dy,p[1]+dx) for dy,dx in N8 if (p[0]+dy,p[1]+dx) in S]
    deg={p:len(nb(p)) for p in S}
    nodes={p for p,d in deg.items() if d!=2}
    seen=set(); edges=[]
    for n in nodes:
        for q in nb(n):
            if (n,q) in seen: continue
            path=[n,q]; seen.add((n,q)); prev=n; cur=q
            while cur not in nodes:
                nx=[r for r in nb(cur) if r!=prev and r not in path[-3:]]
                if not nx: break
                prev,cur=cur,nx[0]; path.append(cur)
            seen.add((path[-1],path[-2]))
            edges.append(path)
    # loops without nodes
    return nodes,edges
def prune(sk,minlen,iters=4):
    sk=sk.copy()
    for _ in range(iters):
        nodes,edges=build(sk)
        ys,xs=np.nonzero(sk); S=set(zip(ys.tolist(),xs.tolist()))
        deg=defaultdict(int)
        for e in edges: deg[e[0]]+=1; deg[e[-1]]+=1
        removed=0
        for e in edges:
            a,b=e[0],e[-1]
            end_a=deg[a]==1; end_b=deg[b]==1
            if (end_a!=end_b) and len(e)<minlen:
                for p in (e[1:] if end_b else e[:-1]) if False else e:
                    if p!=(b if end_a else a): sk[p]=False
                removed+=1
        if not removed: break
    return sk
