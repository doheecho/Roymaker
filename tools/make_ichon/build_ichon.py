#!/usr/bin/env python3
"""
이촌역 (경의중앙선 지상 상대식 역사) + 이촌건널목 관리초소 3D 모델 생성기
→ models/place_이촌역.glb
→ models/place_이촌건널목_초소.glb  (도로·선로 미포함, 건널목 주변 초소·표지·울타리 양식만 구움)

실제 네이버 지도 위성/거리뷰 기준 구성:
  - 이촌역 원점 O = [-6970, 5603], 지반 BASE = -46.5m (rotationDeg = 0)
  - 선로 방향 D = [0.9382, 0.3461] (서→동), 남측 법선 R = [-0.3461, 0.9382] (이촌로65가길 쪽 +u, 서빙고로 쪽 -u)
  - 지상 2선(u = -3.0, +3.0, RAIL_Y = 0.62) + 남·북 상대식 승강장(PF_Y = 2.3635m, 길이 264m)
  - 초록색 골강판 캐노피 지붕 + 중앙 유리 환승홀(4호선 갈아타는 곳 / 나가는 곳) + 서빙고로 측 '이촌역' 큰 간판
  - 이촌로65가길 측 꽃무늬 스테인리스 난간 + 반투명 유리 방풍벽 + 남·북 유리 엘리베이터 + 4·5번 출구 보행 계단
  - 이촌건널목 관리초소: 붉은 벽돌 건널목 초소 + 관측창 + 기차 주의 삼각 표지 + 안전울타리(도로/철도는 map_data.js 사용)
"""

import io
import json
import math
import os
import random
import struct
from PIL import Image, ImageDraw, ImageFont

OUT_ICHON = os.path.join(os.path.dirname(__file__), "..", "..", "models", "place_이촌역.glb")
OUT_GUARD = os.path.join(os.path.dirname(__file__), "..", "..", "models", "place_이촌건널목_초소.glb")
OUT_META = os.path.join(os.path.dirname(__file__), "ichon_rails.json")

# ── 이촌역 기준 좌표 ──
O_X, O_Z = -6970.0, 5603.0
BASE_Y = -46.5
DX, DZ = 0.9382, 0.3461   # 서 → 동 (+s)
RX, RZ = -0.3461, 0.9382  # 남쪽 (+u, 이촌로65가길 방향), 북쪽 = -u (서빙고로 방향)

S_WEST = -170.0
S_EAST = 170.0
PF_S0 = -132.0
PF_S1 = 132.0

RAIL_Y = 0.62
K_EB = 1.585
PF_Y = RAIL_Y + 1.1 * K_EB  # 2.3635 (trains.js STATION_PSD base 일치)
RAIL_GAUGE = 2.1

# ── 폰트 로더 ──
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def get_font(size, bold=True):
    path = FONT_BOLD if bold else FONT_REG
    for idx in (1, 0):
        try:
            return ImageFont.truetype(path, size, index=idx)
        except Exception:
            pass
    return ImageFont.load_default()


def img_to_png(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def hex_to_linear(h):
    r = int(h[1:3], 16) / 255.0
    g = int(h[3:5], 16) / 255.0
    b = int(h[5:7], 16) / 255.0
    def lin(v):
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b))


class MeshBuilder:
    def __init__(self, mat_defs):
        self.mat_defs = mat_defs
        self.groups = {}

    def _g(self, mat):
        if mat not in self.groups:
            self.groups[mat] = {"p": [], "n": [], "u": [], "c": [], "i": []}
        return self.groups[mat]

    def quad(self, mat, a, b, c, d, uv=None, col="#ffffff"):
        g = self._g(mat)
        e1 = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        e2 = (d[0] - b[0], d[1] - b[1], d[2] - b[2])
        nx = e1[1] * e2[2] - e1[2] * e2[1]
        ny = e1[2] * e2[0] - e1[0] * e2[2]
        nz = e1[0] * e2[1] - e1[1] * e2[0]
        nl = math.sqrt(nx * nx + ny * ny + nz * nz)
        if nl < 1e-7:
            return
        n = (nx / nl, ny / nl, nz / nl)
        if uv is None:
            tile = self.mat_defs[mat].get("tile", (4.0, 4.0))
            w = math.dist(a, b) / tile[0]
            h = math.dist(a, d) / tile[1]
            uv = ((0.0, h), (w, h), (w, 0.0), (0.0, 0.0))
        rgb = hex_to_linear(col)
        o = len(g["p"]) // 3
        for pt, t in zip((a, b, c, d), uv):
            g["p"].extend(pt)
            g["n"].extend(n)
            g["u"].extend(t)
            g["c"].extend(rgb)
        g["i"].extend((o, o + 1, o + 2, o, o + 2, o + 3))

    def quad_out(self, mat, a, b, c, d, center, col="#ffffff", uv=None):
        e1 = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
        e2 = (d[0] - b[0], d[1] - b[1], d[2] - b[2])
        nx = e1[1] * e2[2] - e1[2] * e2[1]
        ny = e1[2] * e2[0] - e1[0] * e2[2]
        nz = e1[0] * e2[1] - e1[1] * e2[0]
        mx = (a[0] + b[0] + c[0] + d[0]) / 4.0 - center[0]
        my = (a[1] + b[1] + c[1] + d[1]) / 4.0 - center[1]
        mz = (a[2] + b[2] + c[2] + d[2]) / 4.0 - center[2]
        if nx * mx + ny * my + nz * mz >= 0:
            self.quad(mat, a, b, c, d, uv, col)
        else:
            uv2 = (uv[1], uv[0], uv[3], uv[2]) if uv else None
            self.quad(mat, b, a, d, c, uv2, col)

    def su_pt(self, s, u, y):
        return (DX * s + RX * u, y, DZ * s + RZ * u)

    def su_box(self, mat, s0, s1, u0, u1, y0, y1, col="#ffffff", faces="nsewbt"):
        if s1 < s0: s0, s1 = s1, s0
        if u1 < u0: u0, u1 = u1, u0
        if y1 < y0: y0, y1 = y1, y0
        p = self.su_pt
        cen = p((s0 + s1) / 2, (u0 + u1) / 2, (y0 + y1) / 2)
        if "e" in faces:  # +s (동)
            self.quad_out(mat, p(s1, u0, y0), p(s1, u1, y0), p(s1, u1, y1), p(s1, u0, y1), cen, col)
        if "w" in faces:  # -s (서)
            self.quad_out(mat, p(s0, u1, y0), p(s0, u0, y0), p(s0, u0, y1), p(s0, u1, y1), cen, col)
        if "s" in faces:  # +u (남, 이촌로65가길)
            self.quad_out(mat, p(s0, u1, y0), p(s1, u1, y0), p(s1, u1, y1), p(s0, u1, y1), cen, col)
        if "n" in faces:  # -u (북, 서빙고로)
            self.quad_out(mat, p(s1, u0, y0), p(s0, u0, y0), p(s0, u0, y1), p(s1, u0, y1), cen, col)
        if "t" in faces:  # +y
            self.quad_out(mat, p(s0, u0, y1), p(s0, u1, y1), p(s1, u1, y1), p(s1, u0, y1), cen, col)
        if "b" in faces:  # -y
            self.quad_out(mat, p(s0, u1, y0), p(s0, u0, y0), p(s1, u0, y0), p(s1, u1, y0), cen, col)

    def atlas_quad(self, a, b, c, d, px_rect, mat="signs"):
        u0, v0, u1, v1 = [v / 1024.0 for v in px_rect]
        uv = ((u0, v1), (u1, v1), (u1, v0), (u0, v0))
        self.quad(mat, a, b, c, d, uv, "#ffffff")

    def export_glb(self, path, tex_pngs, name="Mesh"):
        bin_chunks, buffer_views, accessors, images, textures, materials, primitives = [], [], [], [], [], [], []

        def add_bytes(data, target=None):
            pad = (4 - (len(data) % 4)) % 4
            offset = sum(len(c) for c in bin_chunks)
            bin_chunks.append(data + b"\x00" * pad)
            bv = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
            if target is not None:
                bv["target"] = target
            idx = len(buffer_views)
            buffer_views.append(bv)
            return idx

        tex_idx_map = {}
        for tname, png_bytes in tex_pngs.items():
            bv_idx = add_bytes(png_bytes)
            img_idx = len(images)
            images.append({"bufferView": bv_idx, "mimeType": "image/png"})
            t_idx = len(textures)
            textures.append({"source": img_idx, "sampler": 0})
            tex_idx_map[tname] = t_idx

        for mat_name, grp in self.groups.items():
            if not grp["i"]:
                continue
            md = self.mat_defs[mat_name]
            pbr = {
                "baseColorFactor": md.get("baseColor", [1, 1, 1, 1]),
                "roughnessFactor": md.get("roughness", 0.85),
                "metallicFactor": md.get("metallic", 0.05),
            }
            if md.get("tex") in tex_idx_map:
                pbr["baseColorTexture"] = {"index": tex_idx_map[md["tex"]]}
            mat_obj = {"name": mat_name, "pbrMetallicRoughness": pbr}
            if md.get("doubleSided"):
                mat_obj["doubleSided"] = True
            if md.get("alphaMode"):
                mat_obj["alphaMode"] = md["alphaMode"]
            if md.get("alphaCutoff") is not None:
                mat_obj["alphaCutoff"] = md["alphaCutoff"]
            m_idx = len(materials)
            materials.append(mat_obj)

            n_verts = len(grp["p"]) // 3
            xs, ys, zs = grp["p"][0::3], grp["p"][1::3], grp["p"][2::3]
            bv_p = add_bytes(struct.pack(f"<{len(grp['p'])}f", *grp["p"]), 34962)
            bv_n = add_bytes(struct.pack(f"<{len(grp['n'])}f", *grp["n"]), 34962)
            bv_u = add_bytes(struct.pack(f"<{len(grp['u'])}f", *grp["u"]), 34962)
            bv_c = add_bytes(struct.pack(f"<{len(grp['c'])}f", *grp["c"]), 34962)
            bv_i = add_bytes(struct.pack(f"<{len(grp['i'])}I", *grp["i"]), 34963)

            def add_acc(bv, comp_type, count, atype, mn=None, mx=None):
                a = {"bufferView": bv, "componentType": comp_type, "count": count, "type": atype}
                if mn is not None: a["min"] = mn
                if mx is not None: a["max"] = mx
                idx = len(accessors)
                accessors.append(a)
                return idx

            primitives.append({
                "attributes": {
                    "POSITION": add_acc(bv_p, 5126, n_verts, "VEC3", [min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]),
                    "NORMAL": add_acc(bv_n, 5126, n_verts, "VEC3"),
                    "TEXCOORD_0": add_acc(bv_u, 5126, n_verts, "VEC2"),
                    "COLOR_0": add_acc(bv_c, 5126, n_verts, "VEC3"),
                },
                "indices": add_acc(bv_i, 5125, len(grp["i"]), "SCALAR"),
                "material": m_idx,
            })

        bin_blob = b"".join(bin_chunks)
        gltf = {
            "asset": {"version": "2.0", "generator": "Roymaker make_ichon"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"name": name, "mesh": 0}],
            "meshes": [{"name": name + "Mesh", "primitives": primitives}],
            "materials": materials,
            "textures": textures,
            "images": images,
            "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
            "buffers": [{"byteLength": len(bin_blob)}],
            "bufferViews": buffer_views,
            "accessors": accessors,
        }
        j_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        j_bytes += b" " * ((4 - (len(j_bytes) % 4)) % 4)
        total_len = 12 + 8 + len(j_bytes) + 8 + len(bin_blob)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, total_len))
            f.write(struct.pack("<I4s", len(j_bytes), b"JSON"))
            f.write(j_bytes)
            f.write(struct.pack("<I4s", len(bin_blob), b"BIN\x00"))
            f.write(bin_blob)
        print(f"Wrote {path} ({total_len / 1024:.1f} KB, {len(primitives)} materials)")


def make_ichon_textures():
    rng = random.Random(20261227)
    tex = {}

    # 1) 자갈
    im = Image.new("RGB", (256, 256), (136, 130, 122))
    d = ImageDraw.Draw(im)
    for _ in range(4200):
        v = int(92 + rng.random() * 108)
        x, y = rng.randrange(256), rng.randrange(256)
        d.rectangle([x, y, x + rng.randint(2, 5), y + rng.randint(2, 5)], fill=(v, int(v * 0.96), int(v * 0.92)))
    tex["ballast"] = img_to_png(im)

    # 2) 승강장 타일
    im = Image.new("RGB", (256, 256), (202, 204, 206))
    d = ImageDraw.Draw(im)
    for r in range(0, 256, 32):
        for c in range(0, 256, 32):
            t = rng.randint(-6, 6)
            d.rectangle([c + 1, r + 1, c + 30, r + 30], fill=(200 + t, 202 + t, 205 + t))
        d.line([(0, r), (256, r)], fill=(172, 175, 178), width=1)
        d.line([(r, 0), (r, 256)], fill=(172, 175, 178), width=1)
    tex["platform_tile"] = img_to_png(im)

    # 3) 이촌역 시그니처 꽃무늬 스테인리스 난간 (투명 PNG, image_4~7 재현!)
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    st = (168, 174, 180, 255)
    st_hi = (205, 210, 215, 255)
    # 상·하 가로 파이프 + 양끝 수직 기둥
    d.rectangle([0, 8, 256, 22], fill=st_hi)
    d.rectangle([0, 232, 256, 246], fill=st)
    d.rectangle([0, 0, 12, 256], fill=st)
    d.rectangle([244, 0, 256, 256], fill=st)
    # 반복 꽃잎/클로버 곡선 격자 3칸
    for k in range(3):
        cx = 44 + k * 84
        d.line([(cx, 22), (cx, 232)], fill=st, width=5)
        for cy in (76, 178):
            d.rounded_rectangle([cx - 34, cy - 38, cx + 34, cy + 38], radius=24, outline=st_hi, width=6)
        d.ellipse([cx - 18, 108, cx + 18, 146], outline=st, width=5)
    tex["floral_rail"] = img_to_png(im)

    # 4) 초록 골강판 지붕 (image_3, image_7 재현)
    im = Image.new("RGB", (256, 256), (52, 102, 72))
    d = ImageDraw.Draw(im)
    for x in range(0, 256, 16):
        d.rectangle([x, 0, x + 7, 256], fill=(42, 86, 60))
        d.rectangle([x + 7, 0, x + 11, 256], fill=(68, 122, 88))
    tex["green_roof"] = img_to_png(im)

    # 5) 이촌역 간판 아틀라스 (1024x1024)
    atlas = Image.new("RGB", (1024, 1024), (242, 245, 248))
    ad = ImageDraw.Draw(atlas)

    # (0, 0, 768, 224) 서빙고로 북측 외벽 '이촌역' 대형 간판 (image_10 재현)
    ad.rectangle([0, 0, 768, 224], fill=(190, 214, 210))
    ad.rectangle([8, 8, 760, 216], outline=(110, 146, 142), width=4)
    ad.text((384, 88), "이  촌  역", fill=(22, 54, 118), font=get_font(96, True), anchor="mm")
    ad.text((384, 174), "Ichon Station  二村驛  (국립중앙박물관)", fill=(26, 64, 126), font=get_font(30, True), anchor="mm")

    # (0, 224, 768, 416) 4호선 갈아타는 곳 | 나가는 곳 ↓ (image_6 재현!)
    ad.rectangle([0, 224, 468, 416], fill=(32, 68, 138))
    ad.rectangle([468, 224, 768, 416], fill=(242, 198, 24))
    ad.ellipse([28, 266, 136, 374], fill=(0, 165, 222), outline=(255, 255, 255), width=6)
    ad.text((82, 320), "4", fill=(255, 255, 255), font=get_font(62, True), anchor="mm")
    ad.text((302, 296), "갈아타는 곳", fill=(255, 255, 255), font=get_font(48, True), anchor="mm")
    ad.text((302, 358), "Transfer 换乘 のりかえ", fill=(210, 232, 255), font=get_font(22, False), anchor="mm")
    ad.text((618, 296), "나가는 곳 ↓", fill=(24, 26, 28), font=get_font(44, True), anchor="mm")
    ad.text((618, 358), "Way out  出口", fill=(44, 46, 48), font=get_font(24, True), anchor="mm")

    # (0, 416, 512, 592) 남측 승강장(동행) 역명판: ← 용산 | 이촌 | 서빙고 →
    # (512, 416, 1024, 592) 북측 승강장(서행) 역명판: ← 서빙고 | 이촌 | 용산 →
    def draw_gj_board(x0, y0, lkr, len_, rkr, ren):
        w, h = 512, 176
        ad.rectangle([x0, y0, x0 + w, y0 + h], fill=(250, 250, 252))
        ad.rectangle([x0, y0 + 76, x0 + w, y0 + 112], fill=(119, 196, 163))  # 경의중앙선 옥색 띠
        ad.rounded_rectangle([x0 + 162, y0 + 24, x0 + 350, y0 + 150], radius=38, fill=(255, 255, 255), outline=(119, 196, 163), width=10)
        ad.text((x0 + 256, y0 + 70), "이  촌", fill=(20, 32, 46), font=get_font(46, True), anchor="mm")
        ad.text((x0 + 256, y0 + 118), "Ichon", fill=(48, 66, 82), font=get_font(22, True), anchor="mm")
        ad.text((x0 + 80, y0 + 94), f"← {lkr}", fill=(255, 255, 255), font=get_font(22, True), anchor="mm")
        ad.text((x0 + 432, y0 + 94), f"{rkr} →", fill=(255, 255, 255), font=get_font(22, True), anchor="mm")
        ad.text((x0 + 80, y0 + 50), len_, fill=(72, 82, 92), font=get_font(16, False), anchor="mm")
        ad.text((x0 + 432, y0 + 50), ren, fill=(72, 82, 92), font=get_font(16, False), anchor="mm")

    draw_gj_board(0, 416, "용산", "Yongsan", "서빙고", "Seobinggo")
    draw_gj_board(512, 416, "서빙고", "Seobinggo", "용산", "Yongsan")

    # (0, 608, 512, 768) 4번 출구 간판 / (512, 608, 1024, 768) 5번 출구 간판
    for x0, num in ((0, "4"), (512, "5")):
        ad.rectangle([x0, 608, x0 + 512, 768], fill=(22, 62, 78))
        ad.ellipse([x0 + 24, 634, x0 + 132, 742], fill=(119, 196, 163), outline=(255, 255, 255), width=6)
        ad.text((x0 + 78, 688), num, fill=(255, 255, 255), font=get_font(64, True), anchor="mm")
        ad.text((x0 + 324, 668), f"이촌역  {num}번 출구", fill=(255, 255, 255), font=get_font(44, True), anchor="mm")
        ad.text((x0 + 324, 726), f"Ichon Station  Exit {num}", fill=(210, 236, 228), font=get_font(24, False), anchor="mm")

    tex["signs"] = img_to_png(atlas)
    return tex


def build_ichon_station():
    tex = make_ichon_textures()
    mat_defs = {
        "paint":         {"roughness": 0.84, "metallic": 0.05, "tile": (4.0, 4.0)},
        "metal":         {"roughness": 0.42, "metallic": 0.65, "tile": (4.0, 4.0)},
        "glass":         {"roughness": 0.14, "metallic": 0.18, "baseColor": [0.76, 0.89, 0.88, 0.46], "alphaMode": "BLEND", "doubleSided": True},
        "frosted":       {"roughness": 0.35, "metallic": 0.10, "baseColor": [0.88, 0.91, 0.92, 0.62], "alphaMode": "BLEND", "doubleSided": True},
        "ballast":       {"tex": "ballast", "roughness": 0.96, "metallic": 0.0, "tile": (5.0, 5.0)},
        "platform_tile": {"tex": "platform_tile", "roughness": 0.78, "metallic": 0.02, "tile": (4.5, 4.5)},
        "floral_rail":   {"tex": "floral_rail", "roughness": 0.38, "metallic": 0.62, "alphaMode": "MASK", "alphaCutoff": 0.4, "doubleSided": True, "tile": (3.2, 1.55)},
        "green_roof":    {"tex": "green_roof", "roughness": 0.62, "metallic": 0.25, "tile": (4.0, 6.0)},
        "signs":         {"tex": "signs", "roughness": 0.38, "metallic": 0.05, "doubleSided": True},
    }
    M = MeshBuilder(mat_defs)

    # 1. 지상 선로 바닥(자갈 + 2선 레일 + 침목 + 양단 전철주 가대)
    M.su_box("ballast", S_WEST, S_EAST, -6.2, 6.2, -0.25, 0.06, faces="t")
    for u_tr in (-3.0, 3.0):
        for sgn in (-1, 1):
            ru = u_tr + sgn * (RAIL_GAUGE / 2.0)
            M.su_box("metal", S_WEST, S_EAST, ru - 0.12, ru + 0.12, 0.22, RAIL_Y, col="#8e949c", faces="nswt")
        for s_sl in range(int(S_WEST) + 2, int(S_EAST), 3):
            M.su_box("paint", s_sl - 0.22, s_sl + 0.22, u_tr - 1.85, u_tr + 1.85, 0.04, 0.24, col="#9b968e", faces="t")
    # 역 양끝 문형 전철주 (image_2 재현)
    for s_pole in (-158, -138, 138, 158):
        M.su_box("metal", s_pole - 0.25, s_pole + 0.25, -6.4, -5.9, 0.0, 8.6, col="#7e888c")
        M.su_box("metal", s_pole - 0.25, s_pole + 0.25, 5.9, 6.4, 0.0, 8.6, col="#7e888c")
        M.su_box("metal", s_pole - 0.22, s_pole + 0.22, -6.4, 6.4, 7.6, 8.3, col="#8a9498")

    # 2. 남·북 상대식 승강장 (북: u=-11.4..-5.95, 남: u=+5.95..+11.4, y=0..PF_Y)
    for side in (-1, 1):
        u_in = side * 5.95
        u_out = side * 11.4
        u0, u1 = (u_out, u_in) if side < 0 else (u_in, u_out)
        # 콘크리트 하부 기단 + 타일 상판
        M.su_box("paint", PF_S0, PF_S1, u0, u1, -0.3, PF_Y - 0.15, col="#a2a099")
        M.su_box("platform_tile", PF_S0, PF_S1, u0, u1, PF_Y - 0.15, PF_Y, faces="t")
        # 경의중앙선 옥색 승강장 띠 + 노랑 점자 안전선
        trim_u0, trim_u1 = (u_in - 0.05, u_in + 0.05)
        M.su_box("paint", PF_S0, PF_S1, trim_u0, trim_u1, PF_Y - 0.36, PF_Y, col="#77c4a3")
        safe_u = u_in + side * 0.65
        M.su_box("paint", PF_S0 + 1, PF_S1 - 1, safe_u - 0.20, safe_u + 0.20, PF_Y, PF_Y + 0.03, col="#f0c419", faces="t")

        # PSD 상단 헤더 + 고정 기둥 (trains.js STATION_PSD가 가동문 그림!)
        psd_u = side * 6.02
        psd_h = 2.05 * K_EB
        psd_top = PF_Y + psd_h
        psd_s0, psd_s1 = -4 * 18.94 * K_EB, 4 * 18.94 * K_EB  # -120.08..+120.08
        M.su_box("paint", psd_s0, psd_s1, psd_u - 0.13, psd_u + 0.13, psd_top, psd_top + 0.55, col="#e8eceb")
        M.su_box("paint", psd_s0, psd_s1, psd_u - 0.16, psd_u + 0.16, psd_top + 0.12, psd_top + 0.42, col="#77c4a3")
        M.su_box("metal", PF_S0, psd_s0, psd_u - 0.08, psd_u + 0.08, PF_Y, PF_Y + 1.4, col="#7e888e")
        M.su_box("metal", psd_s1, PF_S1, psd_u - 0.08, psd_u + 0.08, PF_Y, PF_Y + 1.4, col="#7e888e")
        pitch = 18.94 * K_EB
        for ci in range(9):
            gs = psd_s0 + ci * pitch
            M.su_box("metal", gs - 0.35, gs + 0.35, psd_u - 0.14, psd_u + 0.14, PF_Y, psd_top + 0.1, col="#aeb6bc")

        # 바깥쪽 꽃무늬 스테인리스 난간 + 반투명 유리 방풍벽 (출구 계단 입구만 개방!)
        # 남측 출구(4번): s = +4..+18, 북측 출구(5번): s = -18..-4
        gap_s0, gap_s1 = (4.0, 18.0) if side > 0 else (-18.0, -4.0)
        for seg_a, seg_b in ((PF_S0, gap_s0), (gap_s1, PF_S1)):
            # 꽃무늬 난간 (유리홀 바깥 구간)
            M.su_box("floral_rail", seg_a, seg_b, u_out - 0.06, u_out + 0.06, PF_Y, PF_Y + 1.65, faces="ns")
            # 상단 반투명 유리 방풍벽 (image_5, image_6 재현)
            M.su_box("frosted", seg_a, seg_b, u_out - 0.04, u_out + 0.04, PF_Y + 0.85, PF_Y + 1.55, faces="ns")

        # 지붕 캐노피 (서측 -132..-28 & 동측 +32..+132 = 초록 골강판, 중앙 -28..+32 = 유리 천창 환승홀!)
        roof_y = PF_Y + 4.65  # 7.01m
        u_mid = side * 8.7
        for s_col in range(-124, 125, 18):
            M.su_box("metal", s_col - 0.28, s_col + 0.28, u_mid - 0.28, u_mid + 0.28, PF_Y, roof_y - 0.1, col="#6f7880")
            M.su_box("metal", s_col - 0.20, s_col + 0.20, u0 - 0.8, u1 + 0.8, roof_y - 0.42, roof_y - 0.06, col="#87919a")

        for ca, cb in ((PF_S0 - 2.0, -28.0), (32.0, PF_S1 + 2.0)):
            M.su_box("green_roof", ca, cb, u0 - 1.1, u1 + 1.1, roof_y - 0.08, roof_y + 0.36)
            # 은회색 지붕 측판(image_3, image_4 재현)
            M.su_box("paint", ca, cb, u_out + side * 0.9, u_out + side * 1.18, roof_y - 0.32, roof_y + 0.42, col="#c6ccd0")
            M.su_box("paint", ca, cb, u_in - side * 1.18, u_in - side * 0.9, roof_y - 0.32, roof_y + 0.42, col="#c6ccd0")

        # 중앙 유리 천창 + 유리 외벽 (s = -28..+32, image_5, image_6, image_10 재현!)
        M.su_box("glass", -28.0, 32.0, u0 - 1.1, u1 + 1.1, roof_y - 0.05, roof_y + 0.25)
        for gs in range(-28, 33, 6):
            M.su_box("metal", gs - 0.14, gs + 0.14, u0 - 1.1, u1 + 1.1, roof_y - 0.18, roof_y + 0.32, col="#b6bec4")
        # 중앙부 바깥쪽 유리 커튼월 (출구 입구 제외)
        for ga, gb in ((-28.0, gap_s0), (gap_s1, 32.0)):
            if gb > ga + 0.5:
                M.su_box("glass", ga, gb, u_out - 0.08, u_out + 0.08, PF_Y + 1.65, roof_y - 0.1)
                for gm in range(int(ga), int(gb) + 1, 6):
                    M.su_box("metal", gm - 0.1, gm + 0.1, u_out - 0.14, u_out + 0.14, PF_Y, roof_y, col="#9ea8ae")

        # 승강장 매달린 역명판 4개 + 4호선 갈아타는 곳 안내판 2개
        p = M.su_pt
        for bs in (-90, -45, 50, 95):
            M.su_box("paint", bs - 2.4, bs + 2.4, u_mid - 0.12, u_mid + 0.12, roof_y - 1.75, roof_y - 0.55, col="#dde4e2")
            rect = (0, 416, 512, 592) if side > 0 else (512, 416, 1024, 592)
            # 승강장 안쪽(선로 쪽) & 바깥쪽 양면 부착
            M.atlas_quad(p(bs - 2.3, u_mid - side * 0.15, roof_y - 1.70), p(bs + 2.3, u_mid - side * 0.15, roof_y - 1.70),
                         p(bs + 2.3, u_mid - side * 0.15, roof_y - 0.60), p(bs - 2.3, u_mid - side * 0.15, roof_y - 0.60), rect)
            M.atlas_quad(p(bs + 2.3, u_mid + side * 0.15, roof_y - 1.70), p(bs - 2.3, u_mid + side * 0.15, roof_y - 1.70),
                         p(bs - 2.3, u_mid + side * 0.15, roof_y - 0.60), p(bs + 2.3, u_mid + side * 0.15, roof_y - 0.60), rect)
        # 4호선 갈아타는 곳 | 나가는 곳 ↓ 표지판 (중앙 유리홀 양옆, image_4·6·7 재현)
        for ts in (-16, 18):
            M.su_box("paint", ts - 0.14, ts + 0.14, u_mid - 2.2, u_mid + 2.2, roof_y - 1.75, roof_y - 0.65, col="#223a6c")
            M.atlas_quad(p(ts - 0.17, u_mid + 2.1, roof_y - 1.70), p(ts - 0.17, u_mid - 2.1, roof_y - 1.70),
                         p(ts - 0.17, u_mid - 2.1, roof_y - 0.70), p(ts - 0.17, u_mid + 2.1, roof_y - 0.70), (0, 224, 768, 416))
            M.atlas_quad(p(ts + 0.17, u_mid - 2.1, roof_y - 1.70), p(ts + 0.17, u_mid + 2.1, roof_y - 1.70),
                         p(ts + 0.17, u_mid + 2.1, roof_y - 0.70), p(ts + 0.17, u_mid - 2.1, roof_y - 0.70), (0, 224, 768, 416))

        # 보행 가능한 거리→승강장 출입 계단 (4번 출구 남 / 5번 출구 북)
        # 계단 8단: 단높이 0.295m, 디딤판 0.75m (거리 u = side*17.4 → 승강장 u = side*11.4, 완벽한 보행 충돌!)
        n_st = 8
        for k in range(n_st):
            ua = side * (17.4 - (6.0 * k) / n_st)
            ub = side * (17.4 - (6.0 * (k + 1)) / n_st)
            yb = PF_Y * (k + 1) / n_st
            M.su_box("platform_tile", gap_s0 + 0.5, gap_s1 - 0.5, ua, ub, 0.0, yb)
        # 출구 캐노피 + 간판 (4번 / 5번 출구)
        ex_u = side * 17.8
        M.su_box("paint", gap_s0, gap_s1, side * 11.4, ex_u, 4.8, 6.2, col="#194456")
        for sc in (gap_s0 + 0.4, gap_s1 - 0.4):
            M.su_box("metal", sc - 0.22, sc + 0.22, ex_u - 0.25, ex_u + 0.25, 0.0, 4.85, col="#5a646c")
        ex_rect = (0, 608, 512, 768) if side > 0 else (512, 608, 1024, 768)
        ex_face_u = ex_u + side * 0.28
        if side > 0:
            M.atlas_quad(p(gap_s0 + 1.0, ex_face_u, 4.9), p(gap_s1 - 1.0, ex_face_u, 4.9),
                         p(gap_s1 - 1.0, ex_face_u, 6.1), p(gap_s0 + 1.0, ex_face_u, 6.1), ex_rect)
        else:
            M.atlas_quad(p(gap_s1 - 1.0, ex_face_u, 4.9), p(gap_s0 + 1.0, ex_face_u, 4.9),
                         p(gap_s0 + 1.0, ex_face_u, 6.1), p(gap_s1 - 1.0, ex_face_u, 6.1), ex_rect)

    # 3. 북측 서빙고로 대형 '이촌역' 외벽 간판 (image_10 재현!)
    p = M.su_pt
    M.atlas_quad(p(14.0, -11.65, 4.4), p(-10.0, -11.65, 4.4), p(-10.0, -11.65, 6.9), p(14.0, -11.65, 6.9), (0, 0, 768, 224))

    # 4. 남·북 유리 엘리베이터 타워 (image_5, image_9 재현)
    for es, eu in ((-22.0, 13.0), (22.0, -13.0)):
        M.su_box("metal", es - 2.1, es + 2.1, eu - 1.9, eu + 1.9, 0.0, 7.2, col="#7e8c88", faces="tb")
        M.su_box("glass", es - 2.0, es + 2.0, eu - 1.8, eu + 1.8, 0.3, 6.9)
        for cs in (es - 2.0, es + 2.0):
            for cu in (eu - 1.8, eu + 1.8):
                M.su_box("metal", cs - 0.16, cs + 0.16, cu - 0.16, cu + 0.16, 0.0, 7.3, col="#768480")

    # 5. 양끝 소형 역무실/장비실 건물 (image_2, image_3, image_8 재현)
    M.su_box("paint", PF_S0, PF_S0 + 14.0, 7.2, 11.3, PF_Y, PF_Y + 3.2, col="#d6d4c8")
    M.su_box("paint", PF_S1 - 12.0, PF_S1, 7.2, 11.3, PF_Y, PF_Y + 3.4, col="#cfd2d4")

    # 6. 북측 서빙고로 버스정류장 쉘터 (image_10 재현)
    M.su_box("paint", -56.0, -44.0, -17.2, -14.2, 3.1, 3.45, col="#2a486e")
    M.su_box("glass", -55.5, -44.5, -14.6, -14.4, 0.4, 3.1)
    for bs in (-55.4, -44.6):
        M.su_box("metal", bs - 0.14, bs + 0.14, -17.0, -16.7, 0.0, 3.2, col="#4c545c")
        M.su_box("metal", bs - 0.14, bs + 0.14, -14.6, -14.3, 0.0, 3.2, col="#4c545c")

    M.export_glb(OUT_ICHON, tex, name="IchonStation")

    # railway.js STATION_RAILS JSON 저장
    def loc(s, u):
        return [round(DX * s + RX * u, 2), round(DZ * s + RZ * u, 2)]

    meta = {
        "origin": [O_X, O_Z],
        "baseY": BASE_Y,
        "railY": RAIL_Y,
        "westAnchorWorld": [round(O_X + DX * S_WEST, 2), round(O_Z + DZ * S_WEST, 2)],
        "eastAnchorWorld": [round(O_X + DX * S_EAST, 2), round(O_Z + DZ * S_EAST, 2)],
        "ends": [
            {"name": "서쪽 선로", "dir": [round(-DX, 4), round(-DZ, 4)], "tracks": [loc(S_WEST, -3.0), loc(S_WEST, 3.0)]},
            {"name": "동쪽 선로", "dir": [round(DX, 4), round(DZ, 4)], "tracks": [loc(S_EAST, -3.0), loc(S_EAST, 3.0)]},
        ],
        "routes": [
            {"from": 0, "to": 0, "side": "left",  "stopFrac": 0.5, "path": [loc(S_WEST, -3.0), loc(0.0, -3.0), loc(S_EAST, -3.0)]},
            {"from": 1, "to": 1, "side": "right", "stopFrac": 0.5, "path": [loc(S_WEST, 3.0),  loc(0.0, 3.0),  loc(S_EAST, 3.0)]},
        ],
    }
    with open(OUT_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"Wrote {OUT_META}")


def build_ichon_crossing_guardhouse():
    """이촌건널목 주변 붉은 벽돌 관리초소 & 주의 표지·울타리 GLB (도로·철도는 map_data.js, 차단기는 rail_crossings.js 담당!)"""
    rng = random.Random(20261228)
    # 붉은 벽돌 텍스처
    brick = Image.new("RGB", (256, 256), (126, 58, 44))
    bd = ImageDraw.Draw(brick)
    for row in range(0, 256, 16):
        off = 16 if (row // 16) % 2 else 0
        bd.line([(0, row), (256, row)], fill=(86, 78, 72), width=2)
        for col in range(off, 256, 32):
            bd.line([(col, row), (col, row + 16)], fill=(86, 78, 72), width=2)
            t = rng.randint(-14, 14)
            bd.rectangle([col + 2, row + 2, col + 30, row + 14], fill=(124 + t, 56 + t // 2, 42 + t // 2))

    # 기차 주의 삼각 표지판 (image.png 왼쪽 노란 삼각형)
    warn = Image.new("RGB", (256, 256), (242, 200, 22))
    wd = ImageDraw.Draw(warn)
    wd.polygon([(128, 16), (240, 236), (16, 236)], fill=(246, 206, 24), outline=(206, 28, 32), width=16)
    # 간결한 기차 실루엣
    wd.rectangle([68, 148, 188, 198], fill=(24, 24, 26))
    wd.rectangle([140, 118, 184, 152], fill=(24, 24, 26))
    wd.rectangle([82, 126, 98, 152], fill=(24, 24, 26))
    for wx in (86, 124, 166):
        wd.ellipse([wx - 12, 192, wx + 12, 216], fill=(24, 24, 26))

    tex = {"brick": img_to_png(brick), "warn": img_to_png(warn)}
    mat_defs = {
        "brick": {"tex": "brick", "roughness": 0.90, "metallic": 0.0, "tile": (2.5, 2.5)},
        "paint": {"roughness": 0.80, "metallic": 0.06, "tile": (4.0, 4.0)},
        "metal": {"roughness": 0.45, "metallic": 0.60, "tile": (4.0, 4.0)},
        "glass": {"roughness": 0.15, "metallic": 0.20, "baseColor": [0.32, 0.44, 0.52, 0.72], "alphaMode": "BLEND", "doubleSided": True},
        "warn":  {"tex": "warn", "roughness": 0.45, "metallic": 0.05, "doubleSided": True},
    }
    M = MeshBuilder(mat_defs)

    # 붉은 벽돌 관리초소 본체 (로컬 X: -4..+4, Z: -2.4..+2.4, Y: 0..3.6, image.png 정면 재현!)
    M.su_box("brick", -4.0, 4.0, -2.4, 2.4, 0.0, 3.4)
    # 평지붕 베이지 처마 슬래브 (돌출 0.6m)
    M.su_box("paint", -4.7, 4.7, -3.1, 3.1, 3.35, 3.85, col="#d8b98c")
    # 건널목 방향 관측창 (동측 +s & 북측 -u)
    M.su_box("metal", 3.92, 4.10, -1.6, 1.6, 1.35, 2.75, col="#2d3238")
    M.su_box("glass", 4.05, 4.12, -1.45, 1.45, 1.48, 2.62)
    M.su_box("metal", -2.2, 2.2, -2.50, -2.35, 1.35, 2.75, col="#2d3238")
    M.su_box("glass", -2.05, 2.05, -2.52, -2.45, 1.48, 2.62)
    # 출입문 (남측 +u)
    M.su_box("paint", -0.8, 0.8, 2.35, 2.48, 0.0, 2.65, col="#eceae4")
    # 주황 라바콘 2개
    for cx, cz in ((4.9, 1.8), (4.9, -1.8)):
        M.su_box("paint", cx - 0.35, cx + 0.35, cz - 0.35, cz + 0.35, 0.0, 0.12, col="#d64018")
        M.su_box("paint", cx - 0.22, cx + 0.22, cz - 0.22, cz + 0.22, 0.12, 0.95, col="#ef541c")
    # 기차 주의 노란 삼각 표지판 (초소 서측 앞, image.png 재현!)
    M.su_box("metal", -6.6, -6.4, 1.6, 1.8, 0.0, 2.6, col="#788088")
    p = M.su_pt
    M.quad("warn", p(-7.2, 1.9, 1.6), p(-5.8, 1.9, 1.6), p(-5.8, 1.9, 3.0), p(-7.2, 1.9, 3.0), uv=((0, 1), (1, 1), (1, 0), (0, 0)))

    # 노랑-검정 보행자 안전 가드레일 (초소 남측 보도 가장자리, image.png 재현!)
    for gs in range(-9, 7, 2):
        M.su_box("metal", gs - 0.08, gs + 0.08, 3.6, 3.76, 0.0, 1.25, col="#2c3034")
    M.su_box("paint", -9.2, 5.4, 3.58, 3.78, 1.05, 1.22, col="#e8b81e")
    M.su_box("paint", -9.2, 5.4, 3.58, 3.78, 0.55, 0.68, col="#34383c")

    M.export_glb(OUT_GUARD, tex, name="IchonCrossingGuardhouse")


if __name__ == "__main__":
    build_ichon_station()
    build_ichon_crossing_guardhouse()
