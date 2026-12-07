"""Generic chains from a skeleton: merge graph edges into long, straight-continuing polylines."""
import numpy as np, sys
sys.path.insert(0, '.')
from graph import build


def chains_from_skeleton(sk, min_len=150):
    nodes, edges = build(sk)
    # dedupe edges (each traced twice)
    seen = set(); E = []
    for e in edges:
        key = (e[0], e[-1], len(e)) if e[0] <= e[-1] else (e[-1], e[0], len(e))
        if key in seen: continue
        seen.add(key); E.append([(x, y) for (y, x) in e])
    # adjacency by endpoint
    from collections import defaultdict
    at = defaultdict(list)
    for i, e in enumerate(E):
        at[e[0]].append(i); at[e[-1]].append(i)
    used = [False] * len(E)

    def direction(e, from_end):
        pts = np.array(e if not from_end else e[::-1], float)
        k = min(len(pts) - 1, 12)
        v = pts[k] - pts[0]
        n = np.hypot(*v)
        return v / n if n else v

    def extend(chain, end_pt, incoming_dir):
        while True:
            best = None
            for j in at[end_pt]:
                if used[j]: continue
                e = E[j]
                fwd = e[0] == end_pt
                d = direction(e, not fwd)
                cos = float(np.dot(d, incoming_dir))
                if cos > 0.75 and (best is None or cos > best[0]): best = (cos, j, fwd)
            if best is None: return chain
            _, j, fwd = best
            used[j] = True
            e = E[j] if fwd else E[j][::-1]
            chain = chain + e[1:]
            end_pt = chain[-1]
            pts = np.array(chain[-13:], float)
            v = pts[-1] - pts[0]; n = np.hypot(*v)
            incoming_dir = v / n if n else incoming_dir

    out = []
    order = sorted(range(len(E)), key=lambda i: -len(E[i]))
    for i in order:
        if used[i]: continue
        used[i] = True
        c = list(E[i])
        pts = np.array(c[-13:], float); v = pts[-1] - pts[0]; n = np.hypot(*v)
        c = extend(c, c[-1], v / n if n else v)
        r = c[::-1]
        pts = np.array(r[-13:], float); v = pts[-1] - pts[0]; n = np.hypot(*v)
        r = extend(r, r[-1], v / n if n else v)
        L = np.sum(np.hypot(*np.diff(np.array(r, float), axis=0).T))
        if L >= min_len: out.append(np.array(r, float))
    return out
