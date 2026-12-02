#!/usr/bin/env python3
"""국토정보맵 수치표고모델(.img) → 게임 지형 모델(models/GameMap_ngii.glb) 만들기.

국토정보플랫폼 국토정보맵(https://map.ngii.go.kr)에서 받은 수치표고모델(ERDAS Imagine .img,
KGD2002 / UTM-K 좌표)을 읽어서, 예전 Blender GIS 지형(models/GameMap.glb)과 **똑같은 범위·좌표·위성사진
텍스처**를 가진 지형 모델을 새로 만든다. 높이만 국토지리정보원 값으로 바뀐다.
그래서 terrain_align.js의 TERRAIN_ALIGN 값을 다시 맞출 필요가 없다.

사용법 (저장소 맨 위 폴더에서):
  python tools/ngii_dem_to_glb.py                                   # 기본값으로 다시 만들기
  python tools/ngii_dem_to_glb.py --dem data/terrain/새파일.img      # 다른 수치표고 파일로
  python tools/ngii_dem_to_glb.py --grid 145 113                     # 격자를 더 촘촘하게(약 15m)

필요한 것: Python 3 + numpy (GDAL 없이 .img를 직접 읽는다).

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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dem", default=os.path.join(ROOT, "data", "terrain", "ngii_dem90_seoul_east.img"))
    ap.add_argument("--out", default=os.path.join(ROOT, "models", "GameMap_ngii.glb"))
    ap.add_argument("--grid", type=int, nargs=2, default=[73, 57], metavar=("NX", "NZ"),
                    help="꼭짓점 개수(가로 세로). 기본 73×57 ≈ 30m 간격")
    a = ap.parse_args()

    dem, info = read_hfa(a.dem)
    box, img, mime, samplers, materials = old_glb_parts()
    NX, NZ = a.grid
    xs = np.linspace(box[0], box[1], NX); zs = np.linspace(box[2], box[3], NZ)
    X, Z = np.meshgrid(xs, zs)
    lat, lon = wm_to_latlon(WM_ORIGIN[0] + X, WM_ORIGIN[1] - Z)
    E, N = utmk(lat, lon)
    H = bicubic(dem, info, E, N)
    Y = H / math.cos(math.radians(LAT_REF))
    pos = np.stack([X, Y, Z], -1).reshape(-1, 3).astype(np.float32)
    # 예전 모델과 같은 텍스처 좌표(범위 전체에 위성사진 한 장)
    u = (X - box[0]) / (box[1] - box[0]); v = (Z - box[2]) / (box[3] - box[2])
    uv = np.stack([u, v], -1).reshape(-1, 2).astype(np.float32)
    tris = []
    for jz in range(NZ - 1):
        for ix in range(NX - 1):
            p = jz * NX + ix
            tris += [p, p + NX, p + 1, p + 1, p + NX, p + NX + 1]
    idx = np.array(tris, np.uint32 if len(pos) > 65535 else np.uint16)
    P = pos.astype(np.float64); t3 = idx.reshape(-1, 3).astype(np.int64)
    fn = np.cross(P[t3[:, 1]] - P[t3[:, 0]], P[t3[:, 2]] - P[t3[:, 0]])
    nrm = np.zeros_like(P)
    for k in range(3):
        np.add.at(nrm, t3[:, k], fn)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    if nrm[:, 1].mean() < 0:
        nrm = -nrm
    write_glb(a.out, pos, nrm.astype(np.float32), uv, idx, img, mime, samplers, materials)
    sp = (xs[1] - xs[0]) * math.cos(math.radians(LAT_REF))
    print(f"완료: {os.path.relpath(a.out, ROOT)} — 꼭짓점 {len(pos)}개, 삼각형 {idx.size // 3}개, "
          f"간격 약 {sp:.0f}m, 높이 {H.min():.1f}~{H.max():.1f}m (수치표고 격자 {info['px']:.0f}m)")


if __name__ == "__main__":
    main()
