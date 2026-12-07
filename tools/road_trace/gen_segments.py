import numpy as np, json, sys
from scipy.spatial import cKDTree
from scipy import ndimage as ndi
sys.path.insert(0, '.')

W, H = 4980, 6780
MINX, MINZ = -6412.02098471807, -17263.143044925593
WD, DP = 18845.34767148555, 25656.919119010447
S, OX, OZ = 1.2367, 227.09, -302.86
def px2raw(p): return np.stack([(MINX + p[:, 0] / W * WD) * S + OX, (MINZ + p[:, 1] / H * DP) * S + OZ], 1)

kind = np.load('../river/dbg/kind.npy')  # 1 water, 2 bank
river = (kind > 0)

named = json.load(open('named_paths.json'))
generic = json.load(open('generic_paths.json'))

def arclen(p): return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
def resample(p, step):
    s = arclen(p); L = s[-1]
    n = max(2, int(round(L / step)) + 1)
    t = np.linspace(0, L, n)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)
def smooth(p, win=9):
    if len(p) < win * 2: return p
    k = np.ones(win) / win
    x = np.convolve(np.pad(p[:, 0], win // 2, mode='edge'), k, 'valid')
    y = np.convolve(np.pad(p[:, 1], win // 2, mode='edge'), k, 'valid')
    q = np.stack([x, y], 1); q[0] = p[0]; q[-1] = p[-1]
    return q

# ---------- 1. polylines with attributes ----------
EXP = dict(kind="expressway")
lines = []  # dict(name, px (N,2), width, lanes, oneway, elev, cls)
def add(name, pts, **kw):
    p = smooth(resample(np.array(pts, float), 2.0), 9)
    lines.append(dict(name=name, px=p, **kw))

add("내부순환로", named["내부순환로"][0], width=16, lanes=4, elev=15, cls="exp")
add("북부간선도로", named["북부간선도로"][0], width=16, lanes=4, elev=15, cls="exp")
add("강변북로", named["강변북로"][0], width=30, lanes=8, cls="exp")
add("올림픽대로", named["올림픽대로"][0], width=30, lanes=8, cls="exp")
add("수도권제1순환고속도로", named["수도권제1순환고속도로"][0], width=30, lanes=8, cls="exp")
add("구리포천고속도로", named["구리포천고속도로"][0], width=22, lanes=6, cls="exp")
# 동부간선: shared stretches (one carriageway drawn) -> two-way; split stretches -> one-way each bank
sb = resample(np.array(named["동부간선도로_하행"][0], float), 2.0)
nb = resample(np.array(named["동부간선도로_상행"][0], float), 2.0)
dsb, _ = cKDTree(nb).query(sb)
shared = dsb < 12
# clean short flips
lab, n = ndi.label(~shared)
for i in range(1, n + 1):
    if (lab == i).sum() < 40: shared[lab == i] = True
lab, n = ndi.label(shared)
for i in range(1, n + 1):
    if (lab == i).sum() < 40: shared[lab == i] = False
def runs(mask):
    lab, n = ndi.label(mask)
    return [np.nonzero(lab == i)[0] for i in range(1, n + 1)]
for r in runs(shared):
    add("동부간선도로", sb[r[0]:r[-1] + 1], width=22, lanes=6, cls="exp")
for r in runs(~shared):
    seg = sb[max(0, r[0] - 1):r[-1] + 2]
    add("동부간선도로(하행)", seg, width=12, lanes=3, oneway=1, cls="exp")
    # matching northbound run: nb points nearest to this sb run's ends
    t = cKDTree(nb)
    i0 = t.query(seg[0])[1]; i1 = t.query(seg[-1])[1]
    a, b = sorted((i0, i1))
    if b - a > 20:
        add("동부간선도로(상행)", nb[a:b + 1], width=12, lanes=3, oneway=1, cls="exp")
for c in generic["orange"]:
    add("고속화도로", c, width=22, lanes=6, cls="exp")
# yellow arterials
for c in generic["yellow"]:
    add("간선도로", c, width=25, lanes=6, sidewalk=5, cls="art")

# ---------- 2. junction snapping (polyline end -> nearest point of another line of same class) ----------
breaks = [set() for _ in lines]   # indices into px where a segment boundary must fall
for i, L in enumerate(lines):
    for end in (0, -1):
        p = L["px"][end]
        best = None
        for j, M in enumerate(lines):
            if j == i or M["cls"] != L["cls"]: continue
            d, k = cKDTree(M["px"]).query(p)
            if d < 45 and (best is None or d < best[0]): best = (d, j, k)
        if best:
            d, j, k = best
            q = lines[j]["px"][k].copy()
            if k not in (0, len(lines[j]["px"]) - 1): breaks[j].add(int(k))
            if d > 0.5:
                if end == 0: L["px"] = np.vstack([q, L["px"]]); breaks[i] = {b + 1 for b in breaks[i]}
                else: L["px"] = np.vstack([L["px"], q])
            L.setdefault("snapped", []).append(end)

# ---------- 3. bridge runs (crossing water/bank) ----------
def on_river(p):
    x = np.clip(p[:, 0].round().astype(int), 0, W - 1); y = np.clip(p[:, 1].round().astype(int), 0, H - 1)
    return river[y, x]

# ---------- 4. split into segments ----------
TARGET_PX = 250 / 4.68  # ~250 m
segs = []
stats = dict(bridge=0, total=0)
for i, L in enumerate(lines):
    p = L["px"]
    n = len(p)
    cuts = {0, n - 1} | set(breaks[i])
    if not L.get("elev"):
        x = np.clip(p[:, 0].round().astype(int), 0, W - 1); y = np.clip(p[:, 1].round().astype(int), 0, H - 1)
        water = kind[y, x] == 1
        wet = kind[y, x] > 0
        lab, m = ndi.label(water)
        for r in range(1, m + 1):
            idx = np.nonzero(lab == r)[0]
            if len(idx) < 10: continue
            # 물을 실제로 가로지르는지: 물 구간 양쪽으로 둔치(wet)를 지나 마른 땅까지 넓힌 두 끝이 물 중심선의 반대편이어야 한다
            a0 = idx[0]
            while a0 > 0 and wet[a0 - 1]: a0 -= 1
            a1 = idx[-1]
            while a1 < n - 1 and wet[a1 + 1]: a1 += 1
            a0 = max(0, a0 - 4); a1 = min(n - 1, a1 + 4)
            if a0 == 0 or a1 == n - 1: continue
            if wet[a0] or wet[a1]: continue
            straight = np.hypot(*(p[a1] - p[a0])) / max(1e-6, arclen(p[a0:a1 + 1])[-1])
            if straight < 0.9: continue  # 물가를 따라 휘어 도는 구간은 다리가 아니다
            # 물 폭 방향으로 건너는지(물 구간이 길쭉하게 물길을 따라가면 다리 아님): 물 위 길이가 짧아야
            if arclen(p[idx[0]:idx[-1] + 1])[-1] > 400: continue
            cuts |= {a0, a1}
            L.setdefault("bridges", []).append((a0, a1))
    cuts = sorted(cuts)
    # subdivide long pieces
    final = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        s = arclen(p[a:b + 1]); Lp = s[-1]
        k = max(1, int(round(Lp / TARGET_PX)))
        for q in range(k + 1):
            final.append(a + int(np.searchsorted(s, Lp * q / k).clip(0, b - a)))
    final = sorted(set(final))
    raw = px2raw(p)
    br = L.get("bridges", [])
    for si, (a, b) in enumerate(zip(final[:-1], final[1:])):
        if b - a < 2: continue
        A, B = raw[a], raw[b]
        s = arclen(raw[a:b + 1]); mid = raw[a + int(np.searchsorted(s, s[-1] / 2))]
        C = 2 * mid - (A + B) / 2
        chord = B - A; cl = np.hypot(*chord)
        u = chord / max(cl, 1e-6); dv = mid - A; dev = abs(u[0] * dv[1] - u[1] * dv[0])
        seg = dict(a=A, b=B, width=L["width"], name=L["name"])
        if dev > 1.5: seg["curve"] = C
        if L.get("sidewalk"): seg["sidewalk"] = L["sidewalk"]
        if L["cls"] == "exp": seg["kind"] = "expressway"
        if L.get("oneway"): seg["oneway"] = 1
        seg["lanes"] = L["lanes"]
        if any(a >= x0 and b <= x1 for x0, x1 in br):
            seg["bridge"] = True; stats["bridge"] += 1
            if L["cls"] == "art": seg["railing"] = True
        if L.get("elev"):
            ea = eb = L["elev"]
            last = si == len(final) - 2; first = si == 0
            # 땅 위 도로(동부간선·강변북로)와 맞닿는 끝은 땅으로 내려온다 — 지도 끝·다른 고가와 닿는 끝은 그대로
            if first and 0 in L.get("snapped", []) and L["name"] == "내부순환로" and False: ea = 0
            if last and -1 in L.get("snapped", []) and L["name"] == "내부순환로": eb = 0
            seg["elevA"] = ea; seg["elevB"] = eb
        segs.append(seg)
        stats["total"] += 1

# ---------- 5. unify nearby endpoints (raw, 4 m) ----------
E = np.array([s[k] for s in segs for k in ("a", "b")])
t = cKDTree(E)
groups = t.query_ball_point(E, 4.0)
rep = np.arange(len(E))
for i, g in enumerate(groups):
    m = min(g)
    rep[i] = rep[m] if rep[m] != m else m
for i in range(len(E)):
    r = i
    while rep[r] != r: r = rep[r]
    rep[i] = r
centers = {}
for i, r in enumerate(rep): centers.setdefault(r, []).append(E[i])
for i, s in enumerate(segs):
    for kk, k in enumerate(("a", "b")):
        r = rep[i * 2 + kk]
        s[k] = np.mean(centers[r], 0)

def f(v): return f"{round(float(v), 1):g}"
out = []
for s in segs:
    t = f"  {{ a: [{f(s['a'][0])}, {f(s['a'][1])}], b: [{f(s['b'][0])}, {f(s['b'][1])}], width: {f(s['width'])}"
    if "curve" in s: t += f", curve: [{f(s['curve'][0])}, {f(s['curve'][1])}]"
    if "sidewalk" in s: t += f", sidewalk: {s['sidewalk']}"
    if s.get("railing"): t += ", railing: true"
    if "kind" in s: t += f', kind: "{s["kind"]}"'
    if "oneway" in s: t += f", oneway: {s['oneway']}"
    t += f", lanes: {s['lanes']}"
    if s.get("bridge"): t += ", bridge: true"
    if "elevA" in s and (s["elevA"] or s["elevB"]): t += f", elevA: {f(s['elevA'])}, elevB: {f(s['elevB'])}"
    t += " },"
    out.append(t)
open('segments.txt', 'w').write("\n".join(out) + "\n")
by = {}
for s in segs: by[s["name"]] = by.get(s["name"], 0) + 1
print(stats, by)
json.dump([{k: (v.tolist() if hasattr(v, 'tolist') else v) for k, v in s.items()} for s in segs], open('segments.json', 'w'))
