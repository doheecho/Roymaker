#!/usr/bin/env python3
"""맵 에디터 배경용 네이버 지도·위성 그림 만들기.

tools/naver_capture_mosaic.py가 만든 build/naver_map.jpg, build/naver_sat.jpg를 지형 모델 좌표(위=북쪽, 축 정렬)로
다시 펴서 img/editor_naver/ 아래에 둔다. 그림마다 범위(지형 모델 좌표 minX·minZ·width·depth — gamemap_topdown.json과
같은 형식)를 img/editor_naver/index.json에 적는다. 맵 에디터가 terrain_align.js 값으로 raw 좌표에 맞춰 깐다.

  · wide: 게임 지형과 같은 직사각형 전체(약 3m/px) — 멀리 볼 때
  · core: 우리집 둘레 약 5km(모자이크 원래 해상도, 약 1.5m/px) — 가까이 볼 때, wide 위에 겹쳐 깐다
  캡처가 없는 곳은 투명.

사용법 (저장소 맨 위에서): python tools/make_editor_maps.py
필요한 것: Python 3 + numpy + Pillow + scipy
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import map_coordinates

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ngii_dem_to_glb import utmk, utmk_inv, wm_to_latlon, latlon_to_wm, WM_ORIGIN, LAT_REF, HOME_LOCAL  # noqa: E402
from naver_capture_mosaic import utmk_to_px  # noqa: E402


def render(src, lay, box, mpp, k):
    """box(지형 모델 좌표 x0,x1,z0,z1)를 mpp(m/px)로 — RGBA(캡처 밖 투명)."""
    tw = int(round((box[1] - box[0]) * k / mpp)); th = int(round((box[3] - box[2]) * k / mpp))
    g = 97
    gx = np.linspace(box[0], box[1], g); gz = np.linspace(box[2], box[3], g)
    GX, GZ = np.meshgrid(gx, gz)
    la, lo = wm_to_latlon(WM_ORIGIN[0] + GX, WM_ORIGIN[1] - GZ)
    MX, MY = utmk_to_px(lay, *utmk(la, lo))
    uu = np.linspace(0, 1, g)
    fx = RegularGridInterpolator((uu, uu), MX); fy = RegularGridInterpolator((uu, uu), MY)
    out = np.zeros((th, tw, 4), np.uint8)
    H, W = src.shape[:2]
    for r0 in range(0, th, 1024):  # 메모리 아끼려고 띠로 나눠서
        r1 = min(th, r0 + 1024)
        tv = (np.arange(r0, r1) + 0.5) / th; tu = (np.arange(tw) + 0.5) / tw
        TV, TU = np.meshgrid(tv, tu, indexing="ij"); pts = np.stack([TV.ravel(), TU.ravel()], -1)
        cx = fx(pts).reshape(r1 - r0, tw); cy = fy(pts).reshape(r1 - r0, tw)
        for c in range(3):
            out[r0:r1, :, c] = map_coordinates(src[..., c], [cy, cx], order=1, mode="constant", cval=0).clip(0, 255)
        inside = (cx >= 0) & (cy >= 0) & (cx <= W - 1) & (cy <= H - 1) & (out[r0:r1, :, :3].astype(int).sum(-1) > 6)
        out[r0:r1, :, 3] = np.where(inside, 255, 0)
    return Image.fromarray(out, "RGBA")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--layout", default=os.path.join(ROOT, "data", "terrain", "naver_mosaic_layout.json"))
    ap.add_argument("--build", default=os.path.join(ROOT, "build"))
    ap.add_argument("--out", default=os.path.join(ROOT, "img", "editor_naver"))
    ap.add_argument("--wide-mpp", type=float, default=3.0)
    ap.add_argument("--core-mpp", type=float, default=1.5)
    ap.add_argument("--core-km", type=float, default=5.0)
    a = ap.parse_args()
    lay = json.load(open(a.layout, encoding="utf-8"))
    k = math.cos(math.radians(LAT_REF))
    os.makedirs(a.out, exist_ok=True)
    # 범위 = 게임 지형과 같은 직사각형(models/GameMap_ngii.json, tools/ngii_dem_to_glb.py --sat이 정한 범위)
    wide = tuple(json.load(open(os.path.join(ROOT, "models", "GameMap_ngii.json"), encoding="utf-8"))["local_box_xz"])
    half = a.core_km * 500 / k
    core = (HOME_LOCAL[0] - half, HOME_LOCAL[0] + half, HOME_LOCAL[1] - half, HOME_LOCAL[1] + half)
    index = {"note": "맵 에디터 배경 — 범위는 지형 모델 좌표(terrain_align.js로 raw에 맞춤). tools/make_editor_maps.py가 만든다", "layers": {}}
    for kind in ("map", "sat"):
        print(f"{kind} 읽는 중...")
        src = np.asarray(Image.open(os.path.join(a.build, f"naver_{kind}.jpg")).convert("RGB"))
        for lv, box, mpp in (("wide", wide, a.wide_mpp), ("core", core, a.core_mpp)):
            im = render(src, lay, box, mpp, k)
            name = f"{kind}_{lv}.webp"
            im.save(os.path.join(a.out, name), "WEBP", quality=82 if kind == "map" else 78, method=4)
            index["layers"].setdefault(kind, []).append({"file": name, "minX": box[0], "minZ": box[2],
                                                          "width": box[1] - box[0], "depth": box[3] - box[2]})
            print(f"  {name}: {im.size[0]}×{im.size[1]}px, {os.path.getsize(os.path.join(a.out, name)) / 1e6:.1f}MB")
        del src
    with open(os.path.join(a.out, "index.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    print("완료: img/editor_naver/index.json")


if __name__ == "__main__":
    main()
