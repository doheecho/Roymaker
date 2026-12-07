#!/usr/bin/env python3
"""하천(물·고수부지) 구역 만들기 — river_data.js 생성기.

에디터용 네이버 지도(img/editor_naver/map_wide.webp)에서 물 색을 뽑아 한강·중랑천·청계천 등 하천을 찾고,
물 옆 공원(연두색) 띠를 고수부지로 잡은 뒤, 게임 지형(GameMap_ngii.glb) 높이로 수면 높이를 정해
게임이 바로 쓰는 다각형 조각들(RIVERS)을 만든다.

  · 물   : 수면 높이 L(꼭짓점마다, 하류로 갈수록 낮아짐) — 강바닥은 그보다 1.6m 아래
  · 고수부지: 수면 바로 위 L + 1m (사용자 요청: "물 바로 위에 1m 높이로만 떠있게")
  · 조각은 지도 칸(한강 512px·하천 320px)으로 잘라 서로 꼭짓점을 공유한다(틈이 없다).

높이 격자는 게임에서 뽑는다(지형 GLB는 meshopt로 압축돼 있어 파이썬으로 직접 읽기 번거롭다):
    node tools/river_dem_grid.cjs        # → tools/.cache/dem_grid.f32 (+ .json)
    python3 tools/make_rivers.py         # → river_data.js
필요한 패키지: numpy pillow scipy scikit-image shapely(>=2.1) rasterio
"""
import json, os, sys, time
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.morphology import disk, skeletonize
import rasterio.features
import shapely
from shapely.geometry import shape as to_shape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP = os.path.join(ROOT, "img/editor_naver/map_wide.webp")
DEM = os.environ.get("RIVER_DEM", os.path.join(ROOT, "tools/.cache/dem_grid.f32"))
OUT = os.path.join(ROOT, "river_data.js")
DEBUG_DIR = os.environ.get("RIVER_DEBUG")  # 지정하면 확인용 그림을 저장한다

# 지도 이미지(px) → 게임 raw 좌표 — tools/make_editor_maps.py · terrain_align.js와 같은 값
W_PX, H_PX = 4980, 6780
MIN_X, MIN_Z = -6412.02098471807, -17263.143044925593
WD, DP = 18845.34767148555, 25656.919119010447
S, OX, OZ = 1.2367, 227.09, -302.86


def px_to_raw(px, py):
    return (MIN_X + px / W_PX * WD) * S + OX, (MIN_Z + py / H_PX * DP) * S + OZ


BANK_ABOVE = 1.0      # 고수부지 = 수면 + 1m
BED_BELOW = 1.6       # 강바닥 = 수면 - 1.6m (게임의 WATER_BED_DROP_RAW와 같음)
STREAM_DROP = 3.0     # 좁은 하천 수면은 주변 낮은 땅(하위 10%)보다 이만큼 아래(지형 DEM이 하천 골을 못 담는다)
TILE_WIDE, TILE_NARROW = 512, 320
SIMPLIFY_PX = 2.5

# 이름 붙이기용 기준점(지도 px) — 가까운 기준점의 이름을 쓴다. 넓은 물(한강)은 따로 판정
NAMED = {
    "중랑천": [(2440, 400), (2560, 1400), (3040, 2400), (3040, 3200), (3240, 3800), (2900, 4700)],
    "청계천": [(400, 4080), (1100, 4060), (1700, 4000), (2200, 4040), (2420, 4500)],
    "우이천": [(1360, 1000), (1700, 1200), (2100, 1800), (2600, 2280)],
    "당현천": [(2800, 1200), (2980, 900), (3040, 760)],
    "탄천": [(2940, 6100), (2960, 6500), (3200, 6700)],
}


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


T0 = time.time()


# ─────────────────────────────── 1) 물 찾기 ───────────────────────────────
def find_water():
    im = np.array(Image.open(MAP).convert("RGB")).astype(np.int16)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    strict = (abs(r - 166) < 28) & (abs(g - 210) < 22) & (abs(b - 242) < 16)  # 한강·중랑천 물색
    loose = (b - r >= 28) & (g - r >= 18) & (r >= 120) & (r <= 205) & (b >= 190)  # 좁은 하천 선(조금 더 짙거나 흐림)
    line4 = (r >= 70) & (r <= 125) & (g >= 125) & (g <= 178) & (b >= 145) & (b <= 200) & (b - r >= 40)  # 지하철 4호선
    teal = (g - r >= 45) & (g - b >= 8) & (r <= 170)  # 경의중앙선·경춘선 같은 청록 철도선
    rails = ndi.binary_dilation(line4 | teal, structure=disk(3))
    park = (abs(r - 224) < 10) & (abs(g - 237) < 8) & (abs(b - 208) < 12)
    road = (r > 235) & (g > 190) & (g < 230) & (b > 120) & (b < 185)
    water = (strict | loose) & ~rails
    del im, r, g, b
    # 다리·글자 틈 메우기 + 작은 구멍 메우기
    w = ndi.binary_closing(np.pad(water, 12), structure=disk(9))[12:-12, 12:-12] | water
    holes = ndi.binary_fill_holes(w) & ~w
    hl, hn = ndi.label(holes)
    hs = ndi.sum(holes, hl, range(1, hn + 1))
    small = np.zeros(hn + 1, bool)
    small[1:] = hs < 4000
    w |= small[hl]
    log("water mask", int(w.sum()))
    return w, park, road


def comp_stats(w):
    lab, n = ndi.label(w, structure=np.ones((3, 3)))
    A = np.zeros(n + 1)
    SK = np.zeros(n + 1)
    skel = np.zeros(w.shape, bool)
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        m = lab[sl] == i
        A[i] = m.sum()
        if A[i] < 60:
            continue
        s = skeletonize(m)
        SK[i] = s.sum()
        skel[sl] |= s
    return lab, n, A, SK, skel


def select(lab, A, SK):
    """하천만 남긴다: 아주 넓은 물(한강) 또는 길쭉한 것(뼈대 길이² / 넓이가 큼). 호수·연못은 뼈대가 짧다."""
    EL = SK * SK / np.maximum(A, 1)
    keep = (A > 200000) | ((SK >= 110) & (EL >= 10))
    keep[0] = False
    for _ in range(6):  # 남긴 하천 근처의 길쭉한 조각(글자·도로에 끊긴 토막)도 잇달아 남긴다
        near = ndi.binary_dilation(keep[lab], structure=disk(1), iterations=45)
        for c in np.unique(lab[near]):
            if c and not keep[c] and SK[c] >= 12 and EL[c] >= 5:
                keep[c] = True
    return keep


def link_gaps(w, lab, A, SK, skel, keep):
    """끊긴 하천 잇기: 뼈대 끝점끼리 방향이 맞으면(또는 끝점이 다른 줄기 옆구리를 향하면) 선을 그어 잇는다."""
    H, W = w.shape
    edt = ndi.distance_transform_edt(w)
    nb = ndi.convolve(skel.astype(np.uint8), np.ones((3, 3), np.uint8), mode="constant") - 1
    EL = SK * SK / np.maximum(A, 1)
    linkable = (A <= 200000) & (SK >= 15) & (EL >= 6)
    linkable[0] = False
    target = linkable | keep
    eys, exs = np.nonzero(skel & (nb == 1) & linkable[lab])

    def walk_dir(y, x, depth=14):
        seen = {(y, x)}
        front = [(y, x)]
        last = (y, x)
        for _ in range(depth):
            nf = []
            for cy, cx in front:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        p = (cy + dy, cx + dx)
                        if p not in seen and 0 <= p[0] < H and 0 <= p[1] < W and skel[p]:
                            seen.add(p)
                            nf.append(p)
            if not nf:
                break
            front = nf
            last = nf[0]
        v = np.array([y - last[0], x - last[1]], float)
        L = np.hypot(*v)
        return (v / L if L > 0 else None), float(np.median([edt[p] for p in seen])), len(seen)

    eps = []
    for y, x in zip(eys, exs):
        d, wd, cnt = walk_dir(y, x)
        if d is not None and cnt >= 8:
            eps.append((y, x, d, wd, lab[y, x]))
    links, used = [], set()
    if eps:
        P = np.array([(e[0], e[1]) for e in eps], float)
        cands = []
        for i, j in cKDTree(P).query_pairs(90):
            a, b = eps[i], eps[j]
            if a[4] == b[4]:
                continue
            v = np.array([b[0] - a[0], b[1] - a[1]], float)
            L = np.hypot(*v)
            v /= L
            ca, cb = np.dot(a[2], v), np.dot(b[2], -v)
            if ca > 0.82 and cb > 0.82:
                cands.append((L * (2.2 - ca - cb), i, j))
        for _, i, j in sorted(cands):
            if i in used or j in used:
                continue
            used |= {i, j}
            links.append((eps[i], eps[j]))
        sk_pts = np.array(np.nonzero(skel & target[lab])).T
        sk_lab = lab[skel & target[lab]]
        stree = cKDTree(sk_pts)
        for k, e in enumerate(eps):
            if k in used:
                continue
            y, x, d, wd, lb = e
            best = None
            for t in stree.query_ball_point((y, x), 55):
                if sk_lab[t] == lb:
                    continue
                v = sk_pts[t] - np.array([y, x])
                L = np.hypot(*v)
                if L >= 1 and np.dot(d, v / L) > 0.8 and (best is None or L < best[0]):
                    best = (L, t)
            if best:
                used.add(k)
                q = sk_pts[best[1]]
                links.append((e, (q[0], q[1], None, wd, sk_lab[best[1]])))
    img = Image.fromarray((w * 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    for a, b in links:
        dr.line([(a[1], a[0]), (b[1], b[0])], fill=255, width=max(2, int(round(2 * min(a[3], b[3])))))
    log("gap links", len(links))
    return np.array(img) > 0


def fill_bridge_notches(wk, park, road):
    """지도에서 다리·고가도로가 물을 덮은 자리를 물로 메운다.
    · 한강 가장자리에 다리 폭만큼 파인 홈(공원 연두는 메우지 않는다)
    · 강변북로·올림픽대로가 지류 하구를 가로질러 물이 끊긴 곳(주황 도로 자리만)"""
    lab, n = ndi.label(wk, structure=np.ones((3, 3)))
    sizes = ndi.sum(wk, lab, range(1, n + 1))
    big = np.isin(lab, 1 + np.nonzero(sizes > 200000)[0])
    closed = ndi.binary_closing(np.pad(big, 20), structure=disk(16))[20:-20, 20:-20]
    add = closed & ~wk & ~park
    closed_all = ndi.binary_closing(np.pad(wk, 20), structure=disk(16))[20:-20, 20:-20]
    add |= closed_all & ~wk & ~park & ndi.binary_dilation(road, structure=disk(3))
    log("notch/bridge fill px", int(add.sum()))
    big = big | add
    wk = wk | add
    # 넓은 물(한강 본류)만 골라낸다 — 지류는 한강과 이어져 있어도 폭이 좁으니 큰 원으로 열면(opening) 떨어져 나간다
    body = ndi.binary_opening(big, structure=disk(25))
    wide = ndi.binary_dilation(body, structure=disk(3), iterations=8) & big
    return wk, wide


# ─────────────────────────────── 2) 고수부지 ───────────────────────────────
CROSS = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])

def find_banks(wk, wide, park, road):
    H, W = wk.shape
    edt = ndi.distance_transform_edt(wk)
    hw = ndi.maximum_filter(edt, size=41)  # 근처 물 폭의 절반(px)
    # 물에서 멀어질 수 있는 최대 거리: 물 반폭의 3배(한강 90px≈420m, 중랑천 ~30px, 청계천 12px)
    _, (iy, ix) = ndi.distance_transform_edt(~wk, return_indices=True)
    dmax = np.clip(3.0 * hw[iy, ix], 12, 90)
    park_c = ndi.binary_closing(park, structure=disk(3)) & ~road  # 공원 속 흰 산책로·글자 틈 메우기
    strip = ndi.binary_dilation(wk, structure=disk(2)) & ~road  # 공원이 없어도 물가에 2px(≈9m) 둔치는 둔다
    allowed = (park_c | strip) & ~wk
    bank = np.zeros_like(wk)
    front = wk.copy()
    reach = wk.copy()
    for k in range(1, 91):
        front = ndi.binary_dilation(front, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & allowed & ~reach & (dmax >= k)
        if not front.any():
            break
        reach |= front
    bank = reach & ~wk
    # 들쭉날쭉한 공원 경계·실오라기 정리(꼭짓점 수를 줄인다)
    bank = ndi.binary_closing(ndi.binary_opening(bank, structure=CROSS), structure=disk(2)) & ~wk
    bl, bn = ndi.label(bank, structure=CROSS)
    bs = ndi.sum(bank, bl, range(1, bn + 1))
    big_enough = np.zeros(bn + 1, bool)
    big_enough[1:] = bs >= 60
    bank &= big_enough[bl]
    # 고수부지·물로 둘러싸인 작은 땅(건물 자리·섬)은 고수부지로 메운다
    area = wk | bank
    holes = ndi.binary_fill_holes(area) & ~area
    hl, hn = ndi.label(holes)
    hs = ndi.sum(holes, hl, range(1, hn + 1))
    pk = ndi.sum(park, hl, range(1, hn + 1))
    fill = np.zeros(hn + 1, bool)
    fill[1:] = (hs < 2500) | ((hs < 60000) & (pk > 0.5 * hs))  # 작은 구멍 또는 대부분 공원인 섬(밤섬 등)
    bank |= fill[hl]
    # 넓은 강(한강)에 딸린 고수부지 표시 — 조각 크기를 다르게 자른다
    _, (iy2, ix2) = ndi.distance_transform_edt(~wk, return_indices=True)
    wide_all = wide | (bank & wide[iy2, ix2])
    log("bank px", int(bank.sum()))
    return bank, wide_all


# ─────────────────────────── 2b) 남길 하천만, 부드럽게 ───────────────────────────
# 사용자 요청(2026-12-07): 한강·탄천·중랑천·청계천·당현천·우이천만 남기고, 지도를 꼼꼼히 따라가기보다 물길이
# 비뚤거리지 않게 매끈하게. 한강(넓은 강)은 지도 모양을 쓰되 가장자리를 둥글게 다듬고, 나머지 지류는
# 「중심선 + 폭」으로 다시 그린다 — 지도 물길을 따라 중심선을 찾고(경유점 사이 최소 비용 경로), 중심선과
# 물 폭·고수부지 폭을 길이 방향으로 크게 평균 내 원을 이어 칠한다.
# 경유점(지도 px)은 상류 → 하류 순서. 마지막은 합류하는 강(None이면 끝점 그대로)
KEEP_STREAMS = {
    "중랑천": {"via": [(2420, 10), (2440, 400), (2560, 1400), (3040, 2400), (3040, 3200), (3240, 3800), (2900, 4700)], "into": "한강"},
    "우이천": {"via": [(1360, 690), (1360, 1000), (1700, 1200), (2100, 1800), (2600, 2280)], "into": "중랑천"},
    "당현천": {"via": [(3045, 760), (2980, 900), (2800, 1200)], "into": "중랑천"},
    "청계천": {"via": [(345, 4088), (1100, 4060), (1700, 4000), (2200, 4040), (2420, 4500)], "into": "중랑천"},
    "탄천": {"via": [(2960, 6500), (2940, 6100)], "into": "한강", "head": [(3760, 6760), (3200, 6700)]},
}
STREAM_SMOOTH_PX = 31   # 중심선 이동 평균 창(≈145m)
WIDTH_SMOOTH_PX = 81    # 폭 이동 평균 창(≈380m)


def _route(cost, a, b=None, ends_mask=None, margin=900):
    """a에서 b까지(또는 ends_mask 중 가장 싸게 닿는 점까지) 최소 비용 경로 — 물길이 크게 돌아가도 되게 넉넉한 창에서"""
    from skimage.graph import MCP_Geometric
    if b is None:
        margin = max(margin, 1600)  # 끝점을 모르면(가장 가까운 큰 강까지) 창을 더 넓게
    bx = [a[0]] + ([b[0]] if b else []); by = [a[1]] + ([b[1]] if b else [])
    y0 = max(0, min(by) - margin); y1 = min(cost.shape[0], max(by) + margin)
    x0 = max(0, min(bx) - margin); x1 = min(cost.shape[1], max(bx) + margin)
    sub = cost[y0:y1, x0:x1]
    m = MCP_Geometric(sub, fully_connected=True)
    if b is not None:
        ends = [(b[1] - y0, b[0] - x0)]
    else:
        ys, xs = np.nonzero(ends_mask[y0:y1, x0:x1])
        if not len(ys):
            return [a]
        ends = list(zip(ys[::7], xs[::7]))
    costs, _ = m.find_costs([(a[1] - y0, a[0] - x0)], ends, find_all_ends=False)
    e = min(ends, key=lambda q: costs[q])
    path = m.traceback(e)
    return [(x + x0, y + y0) for y, x in path]


def _snap(mask, p, r=120):
    x, y = p
    y0, x0 = max(0, y - r), max(0, x - r)
    sub = mask[y0:y + r, x0:x + r]
    ys, xs = np.nonzero(sub)
    if not len(ys):
        return p
    k = np.argmin((xs + x0 - x) ** 2 + (ys + y0 - y) ** 2)
    return (int(xs[k] + x0), int(ys[k] + y0))


def _movavg(v, win):
    if len(v) < 3:
        return v
    win = max(3, min(win, (len(v) // 2) * 2 - 1))
    k = np.ones(win) / win
    pad = win // 2
    return np.convolve(np.pad(v, pad, mode="edge"), k, "valid")


def simplify_rivers(wk, bank, wide_all):
    H, W = wk.shape
    area = wk | bank
    # ① 한강: 지도 모양을 둥글게 — 물·고수부지 각각 가우시안으로 흐리게 한 뒤 큰 쪽을 고른다
    big = ndi.binary_dilation(wide_all, iterations=6)
    wsm = ndi.gaussian_filter((wk & big).astype(np.float32), 5) > 0.5
    asm = ndi.gaussian_filter((area & big).astype(np.float32), 11) > 0.5
    han_w = wsm & big
    # 둔치가 끊기지 않게 물가를 따라 최소 6px(≈28m) 띠는 둔다
    han_a = (asm | ndi.binary_dilation(han_w, structure=disk(6)) | han_w) & ndi.binary_dilation(big, iterations=6)
    # 작은 부스러기 지우기
    lab, n = ndi.label(han_a)
    if n:
        sz = ndi.sum(han_a, lab, range(1, n + 1))
        han_a &= np.isin(lab, 1 + np.nonzero(sz >= 3000)[0])
        han_w &= han_a
    # ② 지류: 중심선 + 폭
    edt_w = ndi.distance_transform_edt(wk)
    # 물 한가운데일수록 싸게 — 최단 경로가 물가에 붙지 않고 물길 가운데를 따라가게
    cost = np.where(wk, 0.3 + 1.0 / np.maximum(edt_w, 1.0), np.where(bank, 6.0, 80.0)).astype(np.float64)
    edt_a = ndi.distance_transform_edt(area)
    out_w = np.zeros((H, W), bool)
    out_a = np.zeros((H, W), bool)
    centre = {}
    img_w = Image.new("1", (W, H), 0)
    img_a = Image.new("1", (W, H), 0)
    dw, da = ImageDraw.Draw(img_w), ImageDraw.Draw(img_a)
    for name in ["중랑천", "우이천", "당현천", "청계천", "탄천"]:
        cfg = KEEP_STREAMS[name]
        via = [_snap(wk, v) for v in cfg.get("head", []) + cfg["via"]]
        pts = []
        for a, b in zip(via[:-1], via[1:]):
            seg = _route(cost, a, b)
            pts += seg if not pts else seg[1:]
        # 하구: 합류하는 강의 가장 가까운 물(중심선) 점까지
        if cfg["into"] == "한강":
            pts += _route(cost, pts[-1], ends_mask=ndi.binary_erosion(han_w, iterations=12))[1:]
        else:
            em = np.zeros((H, W), bool)
            c = centre[cfg["into"]]
            em[c[:, 1].clip(0, H - 1), c[:, 0].clip(0, W - 1)] = True
            pts += _route(cost, pts[-1], ends_mask=em)[1:]
        P = np.array(pts, float)
        # 2px 간격으로 다시 찍고 이동 평균
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        t = np.arange(0, d[-1], 2.0)
        P = np.stack([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], 1)
        ix = np.clip(P[:, 0].round().astype(int), 0, W - 1); iy = np.clip(P[:, 1].round().astype(int), 0, H - 1)
        hw = edt_w[iy, ix]
        ha = edt_a[iy, ix]
        Ps = np.stack([_movavg(P[:, 0], STREAM_SMOOTH_PX), _movavg(P[:, 1], STREAM_SMOOTH_PX)], 1)
        Ps[0], Ps[-1] = P[0], P[-1]
        # 폭: 물이 끊긴(다리·복개) 자리는 0이라 큰 쪽 위주로 — 이동 최대 후 평균
        hw = _movavg(ndi.maximum_filter1d(hw, 15), WIDTH_SMOOTH_PX)
        ha = _movavg(ndi.maximum_filter1d(ha, 15), WIDTH_SMOOTH_PX)
        hw = np.clip(hw, 2.5, None)
        hb = np.clip(ha - hw, np.maximum(3.0, 0.7 * hw), 25.0)  # 고수부지 폭(px): 14~115m — 물 폭에 비례해 최소 둔치
        hb = _movavg(hb, WIDTH_SMOOTH_PX)
        for (x, y), r1, r2 in zip(Ps, hw, hw + hb):
            dw.ellipse([x - r1, y - r1, x + r1, y + r1], fill=1)
            da.ellipse([x - r2, y - r2, x + r2, y + r2], fill=1)
        centre[name] = Ps.round().astype(int)
        log("stream", name, "length px", int(d[-1]), "half width", round(float(np.median(hw)), 1))
    out_w = np.array(img_w, bool)
    out_a = np.array(img_a, bool)
    water = han_w | out_w
    allarea = han_a | out_a | water
    bank2 = allarea & ~water
    wide2 = (han_a & ~out_a) | (han_w & ~out_w)
    wide2 |= bank2 & ndi.binary_dilation(han_w, iterations=40) & ~out_a
    log("kept water px", int(water.sum()), "bank px", int(bank2.sum()))
    return water, bank2, wide2


# ─────────────────────────────── 3) 수면 높이 ───────────────────────────────
def water_levels(wk, wide):
    meta = json.load(open(DEM.replace(".f32", ".json")))
    nx, nz, st = meta["nx"], meta["nz"], meta["stride"]
    D = np.fromfile(DEM, dtype=np.float32).reshape(nz, nx).astype(np.float64)

    def to_grid(m):
        pad = np.zeros((nz * st, nx * st), bool)
        pad[: m.shape[0], : m.shape[1]] = m
        return pad.reshape(nz, st, nx, st).any(axis=(1, 3))

    wg = to_grid(wk)
    wideg = to_grid(wk & wide) & wg
    # 한강(넓은 물): 지형 DEM이 수면을 그대로 담고 있다(서쪽 -57.3, 잠실수중보 위 -53.8) — 가장자리 칸이 둔치 높이를
    # 섞지 않게 주변 7칸 최솟값을 쓴다.
    dem_min7 = ndi.minimum_filter(D, size=7)
    # 좁은 하천: 90m DEM이 하천 골을 못 담아 물 칸 값이 둑 높이다 — 주변 낮은 땅(물 칸 뺀 하위 10%)보다 STREAM_DROP 아래로
    Dm = np.where(wg, np.inf, D)
    g10 = ndi.percentile_filter(Dm, 10, size=25)
    dem_w = ndi.minimum_filter(D, size=3)
    L_stream = np.where(np.isfinite(g10), np.minimum(dem_w - 0.3, g10 - STREAM_DROP), dem_w - 0.3)
    sig = 5.0

    def smooth_on(vals, mask):  # mask 칸끼리만 가중 평균
        num = ndi.gaussian_filter(np.where(mask, vals, 0.0), sig)
        den = ndi.gaussian_filter(mask.astype(float), sig)
        return np.where(den > 1e-6, num / np.maximum(den, 1e-6), 0.0)

    # 한강 수면: 물 한가운데 칸(가장자리에서 4칸 이상 안쪽)의 DEM만 믿고, 나머지 칸은 가장 가까운 한가운데 칸 값을 쓴다
    core = ndi.binary_erosion(wideg, iterations=4)
    if not core.any():
        core = wideg
    if wideg.any():
        LHc = smooth_on(D - 0.2, core)
        _, (cy, cx) = ndi.distance_transform_edt(~core, return_indices=True)
        LH = LHc[cy, cx]
    else:
        LH = np.full(D.shape, -1e9)
    # 모든 하천은 한강으로 흘러든다 — 지류 수면이 가장 가까운 한강 수면보다 낮아지지 않게
    if wideg.any():
        _, (hy, hx) = ndi.distance_transform_edt(~wideg, return_indices=True)
        L_stream = np.maximum(L_stream, LH[hy, hx])
    L0 = np.where(wideg, LH, L_stream)
    Ls = smooth_on(L0, wg)  # 지류는 한강과 만나는 곳에서 한강 수면으로 자연스럽게 이어진다
    Ls = np.where(wideg, LH, np.minimum(Ls, dem_w - 0.3))
    # 물 밖(고수부지 꼭짓점)은 가장 가까운 물 칸 값을 쓴 뒤 살짝 다듬는다
    _, (iy, ix) = ndi.distance_transform_edt(~wg, return_indices=True)
    Lf = Ls[iy, ix]
    Lf = np.where(wg, Ls, ndi.gaussian_filter(Lf, 1.5))
    log("levels: water cells", int(wg.sum()), "han", round(float(np.percentile(Ls[wideg], 2)), 1), round(float(np.percentile(Ls[wideg], 98)), 1),
        "all", round(float(Ls[wg].min()), 1), round(float(Ls[wg].max()), 1))
    return Lf, st, D


def sample_grid(F, st, px, py):
    gx = (px - st / 2) / st
    gy = (py - st / 2) / st
    nz, nx = F.shape
    gx = np.clip(gx, 0, nx - 1.001)
    gy = np.clip(gy, 0, nz - 1.001)
    i0 = np.floor(gx).astype(int)
    j0 = np.floor(gy).astype(int)
    fx, fy = gx - i0, gy - j0
    return (F[j0, i0] * (1 - fx) * (1 - fy) + F[j0, i0 + 1] * fx * (1 - fy)
            + F[j0 + 1, i0] * (1 - fx) * fy + F[j0 + 1, i0 + 1] * fx * fy)


# ─────────────────────────────── 4) 조각 나누기 ───────────────────────────────
def make_pieces(kind, wide):
    """kind: 0 없음 / 1 물 / 2 고수부지. 같은 종류·같은 칸 안에서 이어진 덩어리 하나가 조각 하나.
    조각에 구멍이 있으면(섬 등) 칸을 4등분해 구멍을 가른다 — 게임 구역은 구멍 없는 단순 다각형만 다룬다."""
    H, W = kind.shape
    piece = np.zeros((H, W), np.int32)
    info = [None]  # id → (kind, wide)

    def process(m, y0, x0, size, k, wd):
        lab, n = ndi.label(m, structure=CROSS)
        for c, sl in enumerate(ndi.find_objects(lab), 1):
            if sl is None:
                continue
            mc = lab[sl] == c
            hole = (ndi.binary_fill_holes(mc) & ~mc).any()
            if hole and size > 8:
                h2 = size // 2
                for qy in (0, h2):
                    for qx in (0, h2):
                        sub = np.zeros_like(m)
                        sub[qy:qy + h2, qx:qx + h2] = (lab == c)[qy:qy + h2, qx:qx + h2]
                        if sub.any():
                            process(sub[qy:qy + h2, qx:qx + h2], y0 + qy, x0 + qx, h2, k, wd)
                continue
            ys, xs = sl
            tgt = piece[y0 + ys.start:y0 + ys.stop, x0 + xs.start:x0 + xs.stop]
            tgt[mc] = len(info)
            info.append((k, wd))

    for k in (1, 2):
        for wd, T in ((True, TILE_WIDE), (False, TILE_NARROW)):
            mk = (kind == k) & (wide == wd)
            if not mk.any():
                continue
            for ty in range(0, H, T):
                for tx in range(0, W, T):
                    sub = mk[ty:ty + T, tx:tx + T]
                    if sub.any():
                        full = np.zeros((T, T), bool)
                        full[: sub.shape[0], : sub.shape[1]] = sub
                        process(full, ty, tx, T, k, wd)
    log("pieces", len(info) - 1)
    return piece, info


def polygonize(piece):
    geoms = {}
    for g, v in rasterio.features.shapes(piece, mask=piece > 0, connectivity=4):
        v = int(v)
        poly = to_shape(g)
        if v in geoms:  # 한 조각에서 여러 다각형이 나오면(대각선으로만 닿는 픽셀) 큰 것만 쓴다
            if poly.area > geoms[v].area:
                geoms[v] = poly
        else:
            geoms[v] = poly
    ids = sorted(geoms)
    polys = [geoms[i] for i in ids]
    simp = shapely.coverage_simplify(polys, tolerance=SIMPLIFY_PX)
    out = {}
    bad = 0
    for i, p0, p in zip(ids, polys, simp):
        if p.is_empty or not p.is_valid or p.geom_type != "Polygon" or p.area < 0.5:
            bad += 1
            p = p0  # 단순화가 망가뜨리면 원본(계단 모양)을 쓴다
        if len(p.interiors):
            p = shapely.Polygon(p.exterior)
        out[i] = p
    log("polygons", len(out), "fallback", bad)
    return out


# ─────────────────────── 4b) 벡터 조각(계단 없는 매끈한 물가) ───────────────────────
# 픽셀 경계를 그대로 다각형으로 만들면 거의 곧은 물가가 계단 모양이 된다(사용자 지적, 2026-12-07). 그래서
# ① 물·하천 영역(물+고수부지) 전체 윤곽을 먼저 다각형으로 만들고 Chaikin으로 둥글게 다듬은 뒤
# ② 고수부지 = 영역 − 물(차집합이라 물과 고수부지 경계가 정확히 같은 선)
# ③ 일정한 칸(TILE_VEC px)의 곧은 선으로 잘라 조각을 만든다. 구멍(섬)이 있는 조각은 구멍을 지나는 선으로 가른다.
TILE_VEC = 400
CHAIKIN_ITERS = 3
SMOOTH_SIGMA = 2.6   # 경계를 흐리는 정도(px) — 클수록 둥글다
SIMPLIFY_VEC = 0.35  # 꼭짓점 줄이기 허용 오차(px≈1.6m)


def _chaikin(coords, iters):
    P = np.asarray(coords, float)
    if len(P) > 1 and np.allclose(P[0], P[-1]):
        P = P[:-1]
    for _ in range(iters):
        Q = np.roll(P, -1, axis=0)
        P = np.stack([0.75 * P + 0.25 * Q, 0.25 * P + 0.75 * Q], 1).reshape(-1, 2)
    return P


def _smooth_geom(mask, min_area):
    """마스크 → 매끈한 다각형: 살짝 흐린 값의 0.5 등고선(서브픽셀)을 따고, 고리들을 홀짝(XOR)으로 합쳐 구멍까지 살린다"""
    from skimage.measure import find_contours
    f = ndi.gaussian_filter(mask.astype(np.float32), SMOOTH_SIGMA)
    f = np.pad(f, 1)
    rings = [c[:, ::-1] - 1 for c in find_contours(f, 0.5) if len(c) >= 8]
    polys = []
    for r in rings:
        q = shapely.make_valid(shapely.Polygon(r))
        if q.area >= min_area:
            polys.append(q)
    polys.sort(key=lambda q: -q.area)
    g = shapely.GeometryCollection()
    for q in polys:
        g = shapely.symmetric_difference(g, q)
    g = shapely.make_valid(g)
    return shapely.simplify(g, SIMPLIFY_VEC, preserve_topology=True)


def _explode(g):
    if g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [q for part in getattr(g, "geoms", []) for q in _explode(part)]


def _split_holes(p, depth=0):
    if not len(p.interiors) or depth > 12:
        return [shapely.Polygon(p.exterior)] if len(p.interiors) else [p]
    hx, hy = shapely.Polygon(p.interiors[0]).representative_point().coords[0]
    x0, y0, x1, y1 = p.bounds
    blade = shapely.LineString([(hx, y0 - 1), (hx, y1 + 1)]) if (x1 - x0) >= (y1 - y0) or True else None
    from shapely.ops import split
    out = []
    for q in _explode(split(p, blade)):
        out += _split_holes(q, depth + 1)
    return out


def vector_pieces(kind, wide_all):
    water = kind == 1
    area = kind > 0
    Ws = _smooth_geom(water, 4.0)
    As = shapely.union(_smooth_geom(area, 8.0), Ws)
    Bs = shapely.difference(As, Ws)
    shapely.prepare(Ws); shapely.prepare(Bs)
    H, W = kind.shape
    pieces = []
    for k, G in ((1, Ws), (2, Bs)):
        for ty in range(0, H, TILE_VEC):
            for tx in range(0, W, TILE_VEC):
                box = shapely.box(tx, ty, tx + TILE_VEC, ty + TILE_VEC)
                part = shapely.intersection(G, box)
                for q in _explode(part):
                    for r in _split_holes(q):
                        r = shapely.simplify(r, 0.05)
                        if r.is_empty or r.area < 1.0 or r.geom_type != "Polygon":
                            continue
                        pieces.append((k, r))
    log("vector pieces", len(pieces))
    return pieces, Ws, Bs


# ─────────────────────────────── 5) 내보내기 ───────────────────────────────
def name_pieces(piece, info, wide, kind):
    seeds, names = [], []
    for nm, pts in NAMED.items():
        for p in pts:
            seeds.append(p)
            names.append(nm)
    tree = cKDTree(np.array(seeds, float))
    objs = ndi.find_objects(piece)
    out = {}
    for pid, sl in enumerate(objs, 1):
        if sl is None:
            continue
        k, wd = info[pid]
        if wd:
            out[pid] = "한강"
            continue
        ys, xs = sl
        cy, cx = (ys.start + ys.stop) / 2, (xs.start + xs.stop) / 2
        d, j = tree.query((cx, cy))
        out[pid] = names[j] if d < 900 else "하천"
    return out


def main():
    w, park, road = find_water()
    lab, n, A, SK, skel = comp_stats(w)
    keep = select(lab, A, SK)
    w2 = link_gaps(w, lab, A, SK, skel, keep)
    lab, n, A, SK, skel = comp_stats(w2)
    keep = select(lab, A, SK)
    wk = keep[lab]
    log("river components", int(keep.sum()))
    wk, wide = fill_bridge_notches(wk, park, road)
    bank, wide_all = find_banks(wk, wide, park, road)
    wk, bank, wide_all = simplify_rivers(wk, bank, wide_all)
    kind = np.zeros(wk.shape, np.uint8)
    kind[bank] = 2
    kind[wk] = 1
    if DEBUG_DIR:
        vis = np.full(kind.shape + (3,), 255, np.uint8)
        vis[kind == 2] = (120, 200, 90)
        vis[kind == 1] = (40, 120, 230)
        Image.fromarray(vis).save(os.path.join(DEBUG_DIR, "kind_full.png"))
        Image.fromarray(vis).resize((W_PX // 4, H_PX // 4), Image.BOX).save(os.path.join(DEBUG_DIR, "kind_small.png"))
        np.save(os.path.join(DEBUG_DIR, "kind.npy"), kind)
    Lf, st, D = water_levels(wk, wide_all)
    vp, Ws, Bs = vector_pieces(kind, wide_all)
    seeds, snames = [], []
    for nm, pts in NAMED.items():
        for q in pts:
            seeds.append(q)
            snames.append(nm)
    stree = cKDTree(np.array(seeds, float))
    pieces_out = []
    nv = 0
    for k, poly in vp:
        ring = list(poly.exterior.coords)[:-1]
        if not poly.exterior.is_ccw:  # px→raw는 두 축 모두 양의 배율이라 방향이 그대로 간다 — three.js가 뒤집지 않게 반시계로
            ring = ring[::-1]
        arr = np.array(ring)
        rp = poly.representative_point().coords[0]
        ry, rx = int(min(H_PX - 1, max(0, rp[1]))), int(min(W_PX - 1, max(0, rp[0])))
        wd = bool(wide_all[ry, rx])
        if wd:
            name = "한강"
        else:
            d, jj = stree.query(rp)
            name = snames[jj] if d < 900 else "하천"
        L = sample_grid(Lf, st, arr[:, 0], arr[:, 1])
        xs, zs = px_to_raw(arr[:, 0], arr[:, 1])
        # 변마다: 변 가운데에서 바깥쪽으로 살짝 나간 점이 같은 종류 영역 안이면 0(옹벽 없음), 아니면 1
        same = Ws if k == 1 else Bs
        a = arr; b = np.roll(arr, -1, axis=0)
        mid = (a + b) / 2
        dv = b - a
        ln = np.hypot(dv[:, 0], dv[:, 1]) + 1e-9
        out_n = np.stack([dv[:, 1], -dv[:, 0]], 1) / ln[:, None]  # 반시계 링의 바깥쪽 법선(y 아래 방향 좌표)
        probe = mid + out_n * 0.15
        probe2 = mid - out_n * 0.15
        inside = shapely.contains_xy(same, probe[:, 0], probe[:, 1])
        inside2 = shapely.contains_xy(same, probe2[:, 0], probe2[:, 1])
        # 법선 방향을 몰라도 되게: 양쪽 다 같은 종류면 이웃 조각과 맞닿은 변
        ew = [0 if (i1 and i2) else 1 for i1, i2 in zip(inside, inside2)]
        flat = []
        for x, z, l in zip(xs, zs, L):
            flat += [round(float(x), 1), round(float(z), 1), round(float(l), 1)]
        pieces_out.append({"n": name, "k": "w" if k == 1 else "b", "wide": 1 if wd else 0, "p": flat, "ew": "".join(map(str, ew))})
        nv += len(ring)
    log("vertices", nv)

    lines = [
        "// 자동 생성 파일 — tools/make_rivers.py가 네이버 지도(img/editor_naver/map_wide.webp)와 게임 지형 높이로 만든다.",
        "// 손으로 고치지 말고 생성기를 다시 돌린다. 한강·탄천·중랑천·청계천·당현천·우이천의 물·고수부지 구역(지류는 매끈한 중심선+폭으로).",
        "// p: [x, z, L, x, z, L, ...] (raw m) — L = 그 꼭짓점 자리 수면 높이(우리집 = 0). k: \"w\" 물(강바닥은 L - RIVER_BED_BELOW) / \"b\" 고수부지(땅 = L + RIVER_BANK_ABOVE)",
        "// ew: 변마다 한 글자 — i번째 변(꼭짓점 i → i+1)이 다른 종류 구역이나 바깥과 맞닿으면 1(옹벽 후보), 같은 종류 조각끼리면 0",
        "// wide: 1이면 한강(넓은 물)과 그 고수부지",
        f"export const RIVER_BANK_ABOVE = {BANK_ABOVE};",
        f"export const RIVER_BED_BELOW = {BED_BELOW};",
        "export const RIVERS = [",
    ]
    for p in pieces_out:
        lines.append(json.dumps(p, ensure_ascii=False, separators=(",", ":")) + ",")
    lines.append("];")
    open(OUT, "w").write("\n".join(lines) + "\n")
    log("wrote", OUT, os.path.getsize(OUT), "bytes,", len(pieces_out), "pieces")


if __name__ == "__main__":
    main()
