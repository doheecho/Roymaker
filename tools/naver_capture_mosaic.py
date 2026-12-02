#!/usr/bin/env python3
"""네이버 지도 캡처(일반지도+위성지도 쌍) → 위치를 맞춘 한 장짜리 모자이크 + 좌표 정보.

캡처 규칙(2026-12-03 사용자가 66장으로 만든 방식):
  · 같은 확대 단계에서 화면을 옮겨 가며 찍고, 옆 캡처와 10~30% 겹치게.
  · 파일 이름 끝 번호 기준 홀수 = 일반지도, 짝수 = 바로 앞 홀수와 같은 자리의 위성지도
    (예: naver_map_1.png ↔ naver_map_2.png). 모든 캡처는 같은 픽셀 크기.

하는 일:
  1. 일반지도끼리 겹치는 곳을 찾아(위상 상관 + 정규상관) 캡처마다 위치(px)를 정한다 — 최소제곱으로 한꺼번에.
  2. 위성지도를 같은 위치에 붙여 큰 모자이크를 만든다(겹치는 곳은 캡처 가장자리에서 먼 쪽 우선).
  3. 역(驛) 표시 같은 기준점(--anchors)으로 모자이크 픽셀 → UTM-K 변환(아핀)을 구한다.
  4. (선택) 예전 GameMap.glb 위성사진과 비교해 금호동 일대를 게임 좌표에 딱 맞추는 이동량을 구한다.

사용법 (저장소 맨 위에서):
  python tools/naver_capture_mosaic.py 캡처폴더/ --anchors data/terrain/naver_anchors.json
  → build/naver_sat.jpg, build/naver_map.jpg (크다, 저장소에 안 올림)
  → data/terrain/naver_mosaic_layout.json (작다, 올림 — 다음엔 --layout으로 1번을 건너뛴다)
  이어서: python tools/ngii_dem_to_glb.py --sat build/naver_sat.jpg

필요한 것: Python 3 + numpy + Pillow + scipy
"""
import argparse
import glob
import io
import itertools
import json
import math
import os
import re
import struct
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ngii_dem_to_glb import utmk, WM_ORIGIN, old_glb_parts  # noqa: E402


def list_captures(folder):
    files = {}
    for p in glob.glob(os.path.join(folder, "*.png")) + glob.glob(os.path.join(folder, "*.jpg")):
        m = re.search(r"(\d+)\.(png|jpg)$", os.path.basename(p))
        if m:
            files[int(m.group(1))] = p
    maps = sorted(n for n in files if n % 2 == 1 and n + 1 in files)
    if not maps:
        raise SystemExit("홀수(일반지도)·짝수(위성) 쌍을 못 찾았어요")
    return files, maps


def gray(path, s):
    im = Image.open(path).convert("L")
    return np.asarray(im.resize((im.width // s, im.height // s), Image.BILINEAR) if s > 1 else im, np.float64)


def phase_peaks(a, b, k=6):
    H, W = a.shape
    P = np.zeros((2 * H, 2 * W)); Q = np.zeros((2 * H, 2 * W))
    P[:H, :W] = a - a.mean(); Q[:H, :W] = b - b.mean()
    R = np.fft.fft2(P) * np.conj(np.fft.fft2(Q)); R /= np.abs(R) + 1e-9
    r = np.fft.ifft2(R).real; out = []
    for _ in range(k):
        i, j = np.unravel_index(r.argmax(), r.shape)
        out.append((i if i < H else i - 2 * H, j if j < W else j - 2 * W))
        r[max(0, i - 3):i + 4, max(0, j - 3):j + 4] = 0
    return out


def ncc(a, b, dy, dx, min_px=40):
    H, W = a.shape
    y0 = max(0, dy); x0 = max(0, dx); y1 = min(H, dy + H); x1 = min(W, dx + W)
    if y1 - y0 < min_px or x1 - x0 < min_px:
        return -1, 0
    A = a[y0:y1, x0:x1]; B = b[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
    A = A - A.mean(); B = B - B.mean(); d = np.sqrt((A * A).sum() * (B * B).sum())
    return ((A * B).sum() / d if d > 0 else -1), (y1 - y0) * (x1 - x0) / (H * W)


def refine(A, B, dx, dy, iters=3):
    """B의 왼쪽 위가 A 좌표 (dx, dy)에 올 때 — 겹친 부분만 다시 위상 상관해서 1px 단위로 다듬는다."""
    H, W = A.shape
    for _ in range(iters):
        x0 = max(0, dx); y0 = max(0, dy); x1 = min(W, dx + W); y1 = min(H, dy + H)
        if x1 - x0 < 24 or y1 - y0 < 24:
            return dx, dy
        a = A[y0:y1, x0:x1]; b = B[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
        a = a - a.mean(); b = b - b.mean()
        w = np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))
        R = np.fft.fft2(a * w) * np.conj(np.fft.fft2(b * w)); R /= np.abs(R) + 1e-9
        r = np.fft.ifft2(R).real; i, j = np.unravel_index(r.argmax(), r.shape)
        if i > r.shape[0] // 2: i -= r.shape[0]
        if j > r.shape[1] // 2: j -= r.shape[1]
        dy += i; dx += j
        if i == 0 and j == 0:
            break
    return dx, dy


def register(files, maps, s=4):
    print(f"일반지도 {len(maps)}장 위치 맞추는 중(쌍 {len(maps) * (len(maps) - 1) // 2}개)...")
    G = {n: gray(files[n], s) for n in maps}
    links = []
    for a, b in itertools.combinations(maps, 2):
        best = (-1,)
        for dy, dx in phase_peaks(G[a], G[b]):
            c, ov = ncc(G[a], G[b], dy, dx, 20)
            if c > best[0]:
                best = (c, dy, dx, ov)
        if best[0] > 0.8 and best[3] > 0.03:
            links.append((a, b, best[2] * s, best[1] * s))
    full = {}
    for a, b, dx, dy in links:
        A = full.setdefault(a, gray(files[a], 1)); B = full.setdefault(b, gray(files[b], 1))
        links[links.index((a, b, dx, dy))] = (a, b) + refine(A, B, dx, dy)
    # 연결 확인
    adj = {n: set() for n in maps}
    for a, b, _, _ in links:
        adj[a].add(b); adj[b].add(a)
    seen, st = set(), [maps[0]]
    while st:
        x = st.pop()
        if x not in seen:
            seen.add(x); st += list(adj[x])
    if len(seen) != len(maps):
        raise SystemExit(f"겹침을 못 찾은 캡처가 있어요: {sorted(set(maps) - seen)} — 옆 캡처와 더 겹치게 다시 찍어 주세요")
    idx = {n: i for i, n in enumerate(maps)}
    M = []; bx = []; by = []
    for a, b, dx, dy in links:
        row = np.zeros(len(maps)); row[idx[b]] = 1; row[idx[a]] = -1; M.append(row); bx.append(dx); by.append(dy)
    row = np.zeros(len(maps)); row[0] = 1; M.append(row); bx.append(0); by.append(0)
    M = np.array(M); X = np.linalg.lstsq(M, bx, rcond=None)[0]; Y = np.linalg.lstsq(M, by, rcond=None)[0]
    res = max(np.abs(M @ X - bx).max(), np.abs(M @ Y - by).max())
    print(f"  연결 {len(links)}개, 맞춘 뒤 남는 어긋남 최대 {res:.1f}px")
    return {str(n): [float(X[idx[n]]), float(Y[idx[n]])] for n in maps}


def paint(files, pos, offset, size):
    xs = [p[0] for p in pos.values()]; ys = [p[1] for p in pos.values()]
    X0 = int(math.floor(min(xs))); Y0 = int(math.floor(min(ys)))
    w, h = size
    W = int(math.ceil(max(xs))) + w - X0; H = int(math.ceil(max(ys))) + h - Y0
    C = np.zeros((H, W, 3), np.uint8); B = np.zeros((H, W), np.float16)
    yy, xx = np.mgrid[0:h, 0:w]
    d = (np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) + 1).astype(np.float16)
    for n, (px, py) in pos.items():
        im = np.asarray(Image.open(files[int(n) + offset]).convert("RGB"))
        x = int(round(px)) - X0; y = int(round(py)) - Y0
        sub = B[y:y + h, x:x + w]; m = d > sub
        C[y:y + h, x:x + w][m] = im[m]; sub[m] = d[m]
    return C, X0, Y0


def fit_anchors(anchors, pos):
    M = []; b = []
    for a in anchors:
        X = pos[str(a["tile"])][0] + a["px"][0]; Y = pos[str(a["tile"])][1] + a["px"][1]
        e, n = utmk(np.array(a["lat"]), np.array(a["lon"]))
        M += [[X, Y, 1, 0, 0, 0], [0, 0, 0, X, Y, 1]]; b += [float(e), float(n)]
    s = np.linalg.lstsq(np.array(M, float), np.array(b), rcond=None)[0]
    r = (np.array(M, float) @ s - np.array(b)).reshape(-1, 2)
    for a, (ex, ny) in zip(anchors, r):
        print(f"  기준점 {a['name']}: 어긋남 동 {ex:+.0f}m 북 {ny:+.0f}m")
    return s.tolist()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", help="캡처 폴더")
    ap.add_argument("--anchors", default=os.path.join(ROOT, "data", "terrain", "naver_anchors.json"))
    ap.add_argument("--layout", help="이미 맞춘 위치 파일(있으면 위치 맞추기를 건너뜀)")
    ap.add_argument("--out-layout", default=os.path.join(ROOT, "data", "terrain", "naver_mosaic_layout.json"))
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "build"))
    ap.add_argument("--no-match-old", action="store_true", help="예전 GameMap.glb 위성사진에 맞추는 단계 건너뛰기")
    a = ap.parse_args()
    files, maps = list_captures(a.folder)
    size = Image.open(files[maps[0]]).size
    if a.layout:
        lay = json.load(open(a.layout, encoding="utf-8")); pos = lay["positions"]
    else:
        pos = register(files, maps)
    os.makedirs(a.out_dir, exist_ok=True)
    print("모자이크 그리는 중...")
    for kind, off in (("map", 0), ("sat", 1)):
        C, X0, Y0 = paint(files, pos, off, size)
        Image.fromarray(C).save(os.path.join(a.out_dir, f"naver_{kind}.jpg"), quality=92)
        if kind == "sat":
            Csat = C
    print(f"  {C.shape[1]}×{C.shape[0]}px → {a.out_dir}/naver_map.jpg, naver_sat.jpg")
    anchors = json.load(open(a.anchors, encoding="utf-8"))
    aff = fit_anchors(anchors, pos)
    shift = [0.0, 0.0]
    if not a.no_match_old:
        shift = match_old(Csat, X0, Y0, aff)
        print(f"  금호동 일대를 예전 지형 위성사진에 맞춤: 모자이크 {shift[0]:+.0f}, {shift[1]:+.0f}px")
    lay = {"note": "네이버 캡처 모자이크 위치 — tools/naver_capture_mosaic.py가 만든다",
           "capture_size": list(size), "positions": pos, "mosaic_origin": [X0, Y0],
           "affine_px_to_utmk": aff, "shift_px": shift, "anchors": anchors}
    with open(a.out_layout, "w", encoding="utf-8") as f:
        json.dump(lay, f, ensure_ascii=False, indent=1)
    print(f"완료: {os.path.relpath(a.out_layout, ROOT)}")


def utmk_to_px(lay, E, N):
    """UTM-K → 모자이크 jpg 픽셀(x, y)."""
    s = lay["affine_px_to_utmk"]
    A = np.array([[s[0], s[1]], [s[3], s[4]]]); Ai = np.linalg.inv(A)
    dx = E - s[2]; dy = N - s[5]
    X = Ai[0, 0] * dx + Ai[0, 1] * dy; Y = Ai[1, 0] * dx + Ai[1, 1] * dy
    return X - lay["mosaic_origin"][0] + lay["shift_px"][0], Y - lay["mosaic_origin"][1] + lay["shift_px"][1]


def mosaic_bbox_local(lay, size):
    """모자이크 네 모서리를 감싸는 상자(지형 모델 좌표 x0,x1,z0,z1)."""
    from ngii_dem_to_glb import utmk_inv, latlon_to_wm
    s = lay["affine_px_to_utmk"]; X0, Y0 = lay["mosaic_origin"]; sh = lay["shift_px"]
    cs = []
    for px, py in ((0, 0), (size[0], 0), (0, size[1]), (size[0], size[1])):
        X = px + X0 - sh[0]; Y = py + Y0 - sh[1]
        la, lo = utmk_inv(s[0] * X + s[1] * Y + s[2], s[3] * X + s[4] * Y + s[5])
        wx, wy = latlon_to_wm(la, lo); cs.append((wx - WM_ORIGIN[0], WM_ORIGIN[1] - wy))
    return (min(c[0] for c in cs), max(c[0] for c in cs), min(c[1] for c in cs), max(c[1] for c in cs))


def covered_rect(lay, sat, extra_ok=None, res_m=40.0, need=0.995):
    """캡처가 빈틈없이 덮는 가장 큰 축 정렬 직사각형(지형 모델 좌표). extra_ok(E, N) → bool 배열로 조건 추가(수치표고 범위 등)."""
    from ngii_dem_to_glb import wm_to_latlon, LAT_REF
    k = math.cos(math.radians(LAT_REF))
    b = mosaic_bbox_local(lay, (sat.shape[1], sat.shape[0]))
    st = res_m / k
    xs = np.arange(b[0], b[1], st); zs = np.arange(b[2], b[3], st)
    X, Z = np.meshgrid(xs, zs)
    la, lo = wm_to_latlon(WM_ORIGIN[0] + X, WM_ORIGIN[1] - Z)
    E, N = utmk(la, lo); cx, cy = utmk_to_px(lay, E, N)
    H, W = sat.shape[:2]
    ok = (cx >= 0) & (cy >= 0) & (cx <= W - 1) & (cy <= H - 1)
    ix = np.clip(cx.round().astype(int), 0, W - 1); iy = np.clip(cy.round().astype(int), 0, H - 1)
    ok &= sat[iy, ix].astype(int).sum(-1) > 6
    if extra_ok is not None:
        ok &= extra_ok(E, N)
    r0, r1, c0, c1 = 0, ok.shape[0], 0, ok.shape[1]
    while r1 - r0 > 2 and c1 - c0 > 2:  # 덮이지 않은 칸이 가장 많은 가장자리부터 한 줄씩 깎는다
        edges = {"t": ok[r0, c0:c1].mean(), "b": ok[r1 - 1, c0:c1].mean(), "l": ok[r0:r1, c0].mean(), "r": ok[r0:r1, c1 - 1].mean()}
        e, v = min(edges.items(), key=lambda kv: kv[1])
        if v >= need:
            break
        if e == "t": r0 += 1
        elif e == "b": r1 -= 1
        elif e == "l": c0 += 1
        else: c1 -= 1
    return (float(xs[c0]), float(xs[c1 - 1]), float(zs[r0]), float(zs[r1 - 1]))


def match_old(Csat, X0, Y0, aff):
    from scipy.ndimage import gaussian_filter, map_coordinates
    from ngii_dem_to_glb import wm_to_latlon, LAT_REF  # noqa
    box, img, *_ = old_glb_parts()
    old = np.asarray(Image.open(io.BytesIO(img)).convert("L"), float)
    h, w = old.shape
    ii, jj = np.mgrid[0:h, 0:w]
    X = box[0] + (jj + 0.5) / w * (box[1] - box[0]); Z = box[2] + (ii + 0.5) / h * (box[3] - box[2])
    lat, lon = wm_to_latlon(WM_ORIGIN[0] + X, WM_ORIGIN[1] - Z)
    E, N = utmk(lat, lon)
    lay = {"affine_px_to_utmk": aff, "mosaic_origin": [X0, Y0], "shift_px": [0, 0]}
    cx, cy = utmk_to_px(lay, E, N)
    y0 = max(0, int(cy.min()) - 60); x0 = max(0, int(cx.min()) - 60)
    sub = Csat[y0:int(cy.max()) + 60, x0:int(cx.max()) + 60].mean(2)
    ed = lambda a: np.log1p(np.hypot(*np.gradient(gaussian_filter(a, 1.0))))
    O = ed(old); O = O - O.mean()

    def score(dx, dy):
        Nn = ed(map_coordinates(sub, [cy - y0 + dy, cx - x0 + dx], order=1)); Nn = Nn - Nn.mean()
        return (O * Nn).sum() / np.sqrt((O * O).sum() * (Nn * Nn).sum())
    best = max(((score(dx, dy), dx, dy) for dy in range(-30, 31, 3) for dx in range(-30, 31, 3)))
    _, bx, by = best
    best = max(((score(dx, dy), dx, dy) for dy in range(by - 3, by + 4) for dx in range(bx - 3, bx + 4)))
    return [float(best[1]), float(best[2])]


if __name__ == "__main__":
    main()
