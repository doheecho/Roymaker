#!/usr/bin/env python3
"""국토정보맵 수치표고모델(.img) → 게임 지형 모델(models/GameMap_ngii.glb) 만들기.

국토정보플랫폼 국토정보맵(https://map.ngii.go.kr)에서 받은 수치표고모델(ERDAS Imagine .img,
KGD2002 / UTM-K 좌표)을 읽어서, 예전 Blender GIS 지형(models/GameMap.glb)과 **똑같은 범위·좌표·위성사진
텍스처**를 가진 지형 모델을 새로 만든다. 높이만 국토지리정보원 값으로 바뀐다.
그래서 terrain_align.js의 TERRAIN_ALIGN 값을 다시 맞출 필요가 없다.

사용법 (저장소 맨 위 폴더에서):
  python tools/ngii_dem_to_glb.py                          # 기본값: 왕십리역 중심 10km × 10km, 40m 간격
  python tools/ngii_dem_to_glb.py --size-km 6              # 범위를 바꿔서
  python tools/ngii_dem_to_glb.py --texture img/캡처합본.png  # 범위 전체를 덮는 지도 그림(위=북쪽)을 입혀서
  python tools/ngii_dem_to_glb.py --old-extent             # 예전처럼 금호동 주변(약 2.2km)만

수치표고 파일은 data/terrain/*.img를 전부 이어 붙여 쓴다(도엽 경계를 넘는 범위도 OK).
지도 그림(--texture)이 없으면 높낮이 색칠 그림을 깔고, 예전 GameMap.glb 위성사진을 원래 자리에 붙인다.
범위·그림 자리는 models/GameMap_ngii.json에도 적어 둔다(지도 캡처를 맞춰 붙일 때 쓴다).

필요한 것: Python 3 + numpy + Pillow (GDAL 없이 .img를 직접 읽는다).

좌표 맞추는 방법(2026-12-02):
  · 예전 GameMap.glb는 Web Mercator(EPSG:3857) 위성사진·지형을 원점만 옮겨서 내보낸 모델이다.
    그 원점(WM_ORIGIN)은 place.csv의 위도·경도와 map_data.js PLACES의 raw 좌표가 둘 다 있는 장소 9곳
    (우리집·금호119안전센터·금호도서관·금북초·대현산배수지공원·신금호역 등)으로 구했다(장소마다 오차 약 20m).
  · 지형 모델 좌표 (x, z) → Web Mercator (WM_ORIGIN.x + x, WM_ORIGIN.y − z) → 위도·경도 → UTM-K
    → 수치표고 격자에서 높이(m)를 bicubic으로 읽는다.
  · 높이 단위는 예전 모델과 같게 Web Mercator 단위(실제 m ÷ cos(위도))로 넣는다. 게임은 우리집 자리
    높이를 0으로 맞춰 쓰니 절대 높이는 상관없다.
"""
import argparse
import glob
import io
import json
import math
import os
import struct

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WM_ORIGIN = (14140452.565, 4516947.625)  # 예전 GameMap.glb 원점(Web Mercator m)
OLD_GLB = os.path.join(ROOT, "models", "GameMap.glb")  # 범위·텍스처를 가져올 예전 지형
LAT_REF = 37.555  # 동네 위도 — Web Mercator 축척 보정용


# ── ERDAS Imagine(.img, HFA) 읽기 ──
def read_hfa(path):
    b = open(path, "rb").read()
    if not b.startswith(b"EHFA_HEADER_TAG"):
        raise SystemExit(f"{path}: ERDAS Imagine(.img) 파일이 아니에요")
    rd = lambda o, f: struct.unpack_from("<" + f, b, o)
    hp, = rd(16, "I")
    root = rd(hp, "iIIhI")[2]
    ents = []

    def walk(p):
        while p:
            nxt, _, _, child, data, size = rd(p, "IIIIIi")
            typ = b[p + 88:p + 120].split(b"\0")[0].decode()
            ents.append((typ, data))
            if child:
                walk(child)
            p = nxt

    walk(root)
    info = {}
    for typ, d in ents:
        if typ == "Eimg_Layer" and "w" not in info:
            info["w"], info["h"], _, info["pt"], info["bw"], info["bh"] = rd(d, "iiHHii")
        elif typ == "Edms_State" and "blocks" not in info:
            info["comp"] = rd(d, "iiiH")[3]
            cnt, _ = rd(d + 14, "II")
            o = d + 22
            info["blocks"] = []
            for _ in range(cnt):
                _, off, sz, valid, comp = rd(o, "hIiHH")
                info["blocks"].append((off, valid, comp))
                o += 14
        elif typ == "Eprj_MapInfo":
            o = d
            cnt, _ = rd(o, "II"); o += 8 + cnt                 # 투영 이름
            o += 8; info["ulx"], info["uly"] = rd(o, "dd"); o += 16  # 왼쪽 위 픽셀 중심
            o += 8; o += 16                                     # 오른쪽 아래 픽셀 중심
            o += 8; info["px"], info["py"] = rd(o, "dd")
    if info.get("pt") != 9:
        raise SystemExit("float32 높이 자료만 읽을 수 있어요")
    if any(c for _, _, c in info["blocks"]):
        raise SystemExit("압축된 .img는 아직 못 읽어요")
    w, h, bw, bh = info["w"], info["h"], info["bw"], info["bh"]
    nbx = (w + bw - 1) // bw
    a = np.full(((h + bh - 1) // bh * bh, nbx * bw), np.nan, np.float32)
    for k, (off, valid, _) in enumerate(info["blocks"]):
        by, bx = divmod(k, nbx)
        if valid:
            a[by * bh:(by + 1) * bh, bx * bw:(bx + 1) * bw] = np.frombuffer(b, "<f4", bw * bh, off).reshape(bh, bw)
    return a[:h, :w].astype(np.float64), info


# ── 좌표 변환 ──
def utmk(lat, lon):
    """위도·경도(GRS80) → UTM-K(EPSG:5179) — numpy 배열 그대로 받는다."""
    a = 6378137.0; f = 1 / 298.257222101; e2 = f * (2 - f); ep2 = e2 / (1 - e2)
    k0, lat0, lon0, FE, FN = 0.9996, math.radians(38), math.radians(127.5), 1e6, 2e6

    def M(phi):
        return a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * phi
                    - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * np.sin(2 * phi)
                    + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * np.sin(4 * phi)
                    - (35 * e2 ** 3 / 3072) * np.sin(6 * phi))
    phi = np.radians(lat); lam = np.radians(lon)
    N = a / np.sqrt(1 - e2 * np.sin(phi) ** 2); T = np.tan(phi) ** 2; C = ep2 * np.cos(phi) ** 2
    A = (lam - lon0) * np.cos(phi)
    x = FE + k0 * N * (A + (1 - T + C) * A ** 3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * ep2) * A ** 5 / 120)
    y = FN + k0 * (M(phi) - M(lat0) + N * np.tan(phi) * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A ** 4 / 24
                                                      + (61 - 58 * T + T * T + 600 * C - 330 * ep2) * A ** 6 / 720))
    return x, y


def wm_to_latlon(x, y):
    R = 6378137.0
    return np.degrees(2 * np.arctan(np.exp(y / R)) - np.pi / 2), np.degrees(x / R)


def bicubic(dem, info, E, N):
    c = (E - info["ulx"]) / info["px"]; r = (info["uly"] - N) / info["py"]
    c0 = np.floor(c).astype(int); r0 = np.floor(r).astype(int); fc = c - c0; fr = r - r0
    if c0.min() < 1 or r0.min() < 1 or c0.max() > dem.shape[1] - 3 or r0.max() > dem.shape[0] - 3:
        raise SystemExit("수치표고 파일이 동네 범위를 다 덮지 못해요 — 다른 도엽 파일이 필요해요")

    def cub(p0, p1, p2, p3, t):
        return p1 + 0.5 * t * (p2 - p0 + t * (2 * p0 - 5 * p1 + 4 * p2 - p3 + t * (3 * (p1 - p2) + p3 - p0)))
    rows = [cub(*[dem[r0 + dr, c0 + dc] for dc in (-1, 0, 1, 2)], fc) for dr in (-1, 0, 1, 2)]
    return cub(*rows, fr)


# ── 예전 GameMap.glb에서 범위·텍스처·재질 가져오기 ──
def old_glb_parts():
    ob = open(OLD_GLB, "rb").read()
    L, = struct.unpack_from("<I", ob, 12)
    j = json.loads(ob[20:20 + L]); bo = 20 + L + 8
    node = j["nodes"][0]; s = node["scale"][0]; t = node["translation"]
    acc = j["accessors"][j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
    lo = [v / 32767 for v in acc["min"]]; hi = [v / 32767 for v in acc["max"]]
    box = (t[0] + s * lo[0], t[0] + s * hi[0], t[2] + s * lo[2], t[2] + s * hi[2])
    iv = j["bufferViews"][j["images"][0]["bufferView"]]
    img = ob[bo + iv.get("byteOffset", 0):bo + iv.get("byteOffset", 0) + iv["byteLength"]]
    return box, img, j["images"][0].get("mimeType", "image/webp"), j.get("samplers", [{}]), j["materials"]


def write_glb(path, pos, nrm, uv, idx, img, mime, samplers, materials):
    chunks, views = [], []

    def add(data, target=None):
        off = sum(len(c) for c in chunks)
        v = {"buffer": 0, "byteOffset": off, "byteLength": len(data)}
        if target:
            v["target"] = target
        chunks.append(data + b"\0" * ((-len(data)) % 4)); views.append(v)
        return len(views) - 1
    vi = add(idx.tobytes(), 34963); vp = add(pos.tobytes(), 34962); vn = add(nrm.tobytes(), 34962)
    vt = add(uv.tobytes(), 34962); vimg = add(img)
    webp = mime == "image/webp"
    j = {
        "asset": {"version": "2.0", "generator": "roymaker tools/ngii_dem_to_glb.py"},
        "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"name": "NGII_DEM_TERRAIN", "mesh": 0}],
        "meshes": [{"name": "NGII_DEM_TERRAIN", "primitives": [{"attributes": {"POSITION": 1, "NORMAL": 2, "TEXCOORD_0": 3},
                                                               "indices": 0, "material": 0, "mode": 4}]}],
        "accessors": [
            {"bufferView": vi, "componentType": 5125 if idx.dtype == np.uint32 else 5123, "count": int(idx.size), "type": "SCALAR"},
            {"bufferView": vp, "componentType": 5126, "count": len(pos), "type": "VEC3",
             "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
            {"bufferView": vn, "componentType": 5126, "count": len(nrm), "type": "VEC3"},
            {"bufferView": vt, "componentType": 5126, "count": len(uv), "type": "VEC2"}],
        "bufferViews": views, "buffers": [{"byteLength": sum(len(c) for c in chunks)}],
        "images": [{"name": "EXPORT_GOOGLE_SAT_WM", "mimeType": mime, "bufferView": vimg}],
        "samplers": samplers,
        "textures": [{"sampler": 0, "extensions": {"EXT_texture_webp": {"source": 0}}} if webp else {"sampler": 0, "source": 0}],
        "materials": materials,
    }
    if webp:
        j["extensionsUsed"] = ["EXT_texture_webp"]
    js = json.dumps(j, separators=(",", ":")).encode(); js += b" " * ((-len(js)) % 4)
    binb = b"".join(chunks)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(binb)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(binb), 0x004E4942) + binb)


def mosaic(paths):
    """여러 도엽(같은 90m 격자)을 하나로 잇는다 — 겹치는 칸은 값이 같다(국토정보맵 도엽끼리 확인함)."""
    tiles = [read_hfa(p) for p in paths]
    px = tiles[0][1]["px"]
    E0 = min(i["ulx"] for _, i in tiles); N0 = max(i["uly"] for _, i in tiles)
    E1 = max(i["ulx"] + (a.shape[1] - 1) * px for a, i in tiles); N1 = min(i["uly"] - (a.shape[0] - 1) * px for a, i in tiles)
    W = int(round((E1 - E0) / px)) + 1; H = int(round((N0 - N1) / px)) + 1
    M = np.full((H, W), np.nan)
    for a, i in tiles:
        c = int(round((i["ulx"] - E0) / px)); r = int(round((N0 - i["uly"]) / px))
        h = min(a.shape[0], H - r); w = min(a.shape[1], W - c)
        sub = M[r:r + h, c:c + w]
        M[r:r + h, c:c + w] = np.where(np.isnan(sub), a[:h, :w], sub)
    return M, {"ulx": E0, "uly": N0, "px": px, "py": px}


def latlon_to_wm(lat, lon):
    R = 6378137.0
    return R * math.radians(lon), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))


def placeholder_texture(H, box, old_box, old_img, size, spacing_m):
    """지도 그림이 없을 때: 높낮이 색 + 음영, 한강 같은 낮은 곳은 물색, 예전 위성사진은 원래 자리에."""
    from PIL import Image
    nz, nx = H.shape
    tw = size; th = max(1, int(round(size * (box[3] - box[2]) / (box[1] - box[0]))))
    gy, gx = np.gradient(H, spacing_m)  # 경사(m/m)
    shade = np.clip(0.92 + 1.2 * (-gx + gy) / np.sqrt(1 + gx ** 2 + gy ** 2), 0.7, 1.08)
    t = np.clip(H / 140.0, 0, 1)[..., None]
    low = np.array([196, 214, 168]); mid = np.array([166, 190, 128]); high = np.array([142, 128, 104])
    col = np.where(t < 0.5, low + (mid - low) * (t / 0.5), mid + (high - mid) * ((t - 0.5) / 0.5)) * shade[..., None]
    water = H < 9.0
    col[water] = [150, 190, 220]
    img = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).resize((tw, th), Image.BICUBIC)
    if old_img is not None:
        o = Image.open(io.BytesIO(old_img)).convert("RGB")
        x0 = (old_box[0] - box[0]) / (box[1] - box[0]) * tw; x1 = (old_box[1] - box[0]) / (box[1] - box[0]) * tw
        y0 = (old_box[2] - box[2]) / (box[3] - box[2]) * th; y1 = (old_box[3] - box[2]) / (box[3] - box[2]) * th
        o = o.resize((int(round(x1 - x0)), int(round(y1 - y0))), Image.LANCZOS)
        img.paste(o, (int(round(x0)), int(round(y0))))
    buf = io.BytesIO(); img.save(buf, "WEBP", quality=88)
    return buf.getvalue(), (tw, th)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dem", nargs="+", default=sorted(glob.glob(os.path.join(ROOT, "data", "terrain", "*.img"))))
    ap.add_argument("--out", default=os.path.join(ROOT, "models", "GameMap_ngii.glb"))
    ap.add_argument("--center", type=float, nargs=2, default=[37.553, 127.037], metavar=("LAT", "LON"),
                    help="범위 가운데(기본: 왕십리역 부근)")
    ap.add_argument("--size-km", type=float, default=10.0, help="범위 한 변 길이(km)")
    ap.add_argument("--spacing-m", type=float, default=40.0, help="꼭짓점 간격(m) — 원본이 90m라 30~45면 충분")
    ap.add_argument("--old-extent", action="store_true", help="예전 GameMap.glb 범위(금호동 주변)만 만든다")
    ap.add_argument("--texture", help="범위 전체를 덮는 지도 그림(위=북쪽). 없으면 높낮이 색칠 + 예전 위성사진")
    ap.add_argument("--tex-size", type=int, default=4096, help="색칠 그림 가로 픽셀")
    a = ap.parse_args()
    if not a.dem:
        raise SystemExit("data/terrain/에 .img 파일이 없어요")

    dem, info = mosaic(a.dem)
    old_box, old_img, mime, samplers, materials = old_glb_parts()
    k = math.cos(math.radians(LAT_REF))
    if a.old_extent:
        box = old_box
    else:
        cx, cy = latlon_to_wm(*a.center)
        cx -= WM_ORIGIN[0]; cz = WM_ORIGIN[1] - cy
        half = a.size_km * 500 / k  # m → Web Mercator 단위
        box = (cx - half, cx + half, cz - half, cz + half)
    step = a.spacing_m / k
    NX = int(round((box[1] - box[0]) / step)) + 1; NZ = int(round((box[3] - box[2]) / step)) + 1
    xs = np.linspace(box[0], box[1], NX); zs = np.linspace(box[2], box[3], NZ)
    X, Z = np.meshgrid(xs, zs)
    lat, lon = wm_to_latlon(WM_ORIGIN[0] + X, WM_ORIGIN[1] - Z)
    E, N = utmk(lat, lon)
    H = bicubic(dem, info, E, N)
    if np.isnan(H).any():
        raise SystemExit("수치표고 파일이 범위를 다 덮지 못해요 — 옆 도엽 .img를 data/terrain/에 더 넣어 주세요")
    Y = H / k
    pos = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32)
    u = (X - box[0]) / (box[1] - box[0]); v = (Z - box[2]) / (box[3] - box[2])
    uv = np.stack([u, v], -1).reshape(-1, 2).astype(np.float32)
    jz, ix = np.meshgrid(np.arange(NZ - 1), np.arange(NX - 1), indexing="ij")
    p = (jz * NX + ix).ravel()
    idx = np.stack([p, p + NX, p + 1, p + 1, p + NX, p + NX + 1], -1).ravel()
    idx = idx.astype(np.uint32 if len(pos) > 65535 else np.uint16)
    P = pos.astype(np.float64); t3 = idx.reshape(-1, 3).astype(np.int64)
    fn = np.cross(P[t3[:, 1]] - P[t3[:, 0]], P[t3[:, 2]] - P[t3[:, 0]])
    nrm = np.zeros_like(P)
    for kk in range(3):
        np.add.at(nrm, t3[:, kk], fn)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    if nrm[:, 1].mean() < 0:
        nrm = -nrm
    if a.old_extent and not a.texture:
        img = old_img; texinfo = "예전 위성사진"
    elif a.texture:
        from PIL import Image
        im = Image.open(a.texture).convert("RGB")
        buf = io.BytesIO(); im.save(buf, "WEBP", quality=88); img = buf.getvalue(); mime = "image/webp"
        texinfo = f"{os.path.basename(a.texture)} {im.size[0]}×{im.size[1]}"
    else:
        img, ts = placeholder_texture(H, box, old_box, old_img, a.tex_size, a.spacing_m); mime = "image/webp"
        texinfo = f"높낮이 색칠 {ts[0]}×{ts[1]} + 예전 위성사진"
    write_glb(a.out, pos, nrm.astype(np.float32), uv, idx, img, mime, samplers, materials)
    # 범위 기록 — 지도 캡처를 붙일 때 쓴다
    corners = {nm: dict(zip(("lat", "lon"), [float(c) for c in wm_to_latlon(WM_ORIGIN[0] + x, WM_ORIGIN[1] - z)]))
               for nm, x, z in (("nw", box[0], box[2]), ("ne", box[1], box[2]), ("sw", box[0], box[3]), ("se", box[1], box[3]))}
    meta = {"note": "GameMap_ngii.glb 범위 — 텍스처 (0,0)=북서, (1,1)=남동, Web Mercator로 균일", "wm_origin": WM_ORIGIN,
            "local_box_xz": [float(b) for b in box], "corners": corners, "spacing_m": a.spacing_m}
    with open(os.path.splitext(a.out)[0] + ".json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(f"완료: {os.path.relpath(a.out, ROOT)} — 꼭짓점 {len(pos)}개, 삼각형 {idx.size // 3}개, 간격 약 {a.spacing_m:.0f}m, "
          f"범위 {(box[1] - box[0]) * k / 1000:.1f}×{(box[3] - box[2]) * k / 1000:.1f}km, 높이 {H.min():.1f}~{H.max():.1f}m, 그림: {texinfo}")


if __name__ == "__main__":
    main()
