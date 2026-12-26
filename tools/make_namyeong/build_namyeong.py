#!/usr/bin/env python3
"""
남영역 (1호선 경부선 고가역사) 3D 모델 생성기 → models/place_남영역.glb

실제 네이버 지도 위성/거리뷰 기준 구성:
  - 원점 O = [-7312, 2480], 지반 BASE = -44.2m (rotationDeg = 0)
  - 고가 선로 6선 (DECK_Y = 7.40m, 레일 윗면 RAIL_Y = 8.02m):
      서쪽 4선(0~3: KTX·ITX-마음·1호선 급행) 직통 통과
      동쪽 2선(4~5: 1호선 완행) 섬식 승강장(x=+11.75..+21.25, z=-115..+145) 정차
  - 남영역 굴다리(한강대로77길↔청파로, z=-154..-124):
      초록색 철제 거더 교량(y=5.6..8.8m, 통과높이 3.8m) + 동·서 양면 KORAIL 남영역(민주화운동기념관) 간판
      + 통과높이 확인철저 / 3.8m 표지판 + 방호벽
  - 서쪽 청파로 옹벽(담쟁이덩굴 + 석재/콘크리트 옹벽 + 방음벽 + 버스정류장 쉘터)
  - 동쪽 한강대로71길 옹벽(크림색 콘크리트 옹벽 + 방음벽)
  - 동쪽 1번 출구 맞이방(y=0) → 보행 가능한 2단 계단 → 섬식 승강장(y=9.7635m) + 파란 지붕 캐노피 + PSD 프레임 + 역명판
"""

import io
import json
import math
import os
import random
import struct
from PIL import Image, ImageDraw, ImageFont

OUT_GLB = os.path.join(os.path.dirname(__file__), "..", "..", "models", "place_남영역.glb")
OUT_META = os.path.join(os.path.dirname(__file__), "namyeong_rails.json")

# ── 기준 치수 (raw m, O = [-7312, 2480], BASE = -44.2) ──
O_X, O_Z = -7312.0, 2480.0
BASE_Y = -44.2

Z_NORTH = -240.0
Z_SOUTH = 240.0
UNDER_Z0 = -154.0   # 남영역 굴다리 북측
UNDER_Z1 = -124.0   # 남영역 굴다리 남측 (도로 중심 z=-139 → 세계 z=2341)

WALL_W = -29.0      # 서쪽 청파로 옹벽면
WALL_E = 30.0       # 동쪽 한강대로71길 옹벽면

DECK_Y = 7.40       # 고가 선로 바닥 높이
RAIL_TOP_OFF = 0.62
RAIL_Y = DECK_Y + RAIL_TOP_OFF  # 8.02
K_EB = 1.585
PF_Y = RAIL_Y + 1.1 * K_EB      # 9.7635 (trains.js STATION_PSD base와 정확 일치)

PF_X0 = 11.75       # 섬식 승강장 서측 끝 (Track 4 x=9.0 → PSD x=12.00)
PF_X1 = 21.25       # 섬식 승강장 동측 끝 (Track 5 x=24.0 → PSD x=21.00)
PF_Z0 = -115.0      # 승강장 북단
PF_Z1 = 145.0       # 승강장 남단 (길이 260m, 중심 z=+15.0)
PF_CENTER_Z = (PF_Z0 + PF_Z1) / 2.0

RAIL_GAUGE = 2.1
BASE_TRACK_X = [-15.0, -9.0, -3.0, 3.0, 9.0, 15.0]


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def track_x(idx, z):
    """i번 선로(0~5, 서→동)의 z에서의 로컬 X 좌표."""
    if idx < 5:
        return BASE_TRACK_X[idx]
    # 5번 선로(최동측): 승강장 구간(-125..+155)에서 x=+24.0으로 부드럽게 S-곡선 확장
    if z <= -235.0 or z >= 235.0:
        return 15.0
    if z < -125.0:
        return 15.0 + 9.0 * smoothstep((z - (-235.0)) / 110.0)
    if z <= 155.0:
        return 24.0
    return 24.0 - 9.0 * smoothstep((z - 155.0) / 80.0)


# ── 폰트 로더 ──
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"


def get_font(size, bold=True):
    path = FONT_BOLD if bold else FONT_REG
    # index=1 is Noto Sans CJK KR in NotoSansCJK-*.ttc
    for idx in (1, 0):
        try:
            return ImageFont.truetype(path, size, index=idx)
        except Exception:
            pass
    return ImageFont.load_default()


# ── 절차적 텍스처 + 간판 아틀라스 생성 ──
def img_to_png_bytes(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def make_textures():
    rng = random.Random(20261226)
    tex = {}

    # 1) 자갈 + 콘크리트 침목 (ballast)
    im = Image.new("RGB", (256, 256), (138, 131, 121))
    d = ImageDraw.Draw(im)
    for _ in range(4200):
        v = int(95 + rng.random() * 105)
        c = (v, int(v * 0.96), int(v * 0.91))
        x, y = rng.randrange(256), rng.randrange(256)
        w, h = rng.randint(2, 5), rng.randint(2, 5)
        d.rectangle([x, y, x + w, y + h], fill=c)
    tex["ballast"] = img_to_png_bytes(im)

    # 2) 서쪽 청파로 옹벽 + 담쟁이덩굴 (ivy_wall)
    im = Image.new("RGB", (512, 256), (176, 173, 166))
    d = ImageDraw.Draw(im)
    # 콘크리트/석재 블록 줄눈
    for row in range(0, 256, 32):
        d.line([(0, row), (512, row)], fill=(138, 134, 126), width=2)
        off = 32 if (row // 32) % 2 else 0
        for col in range(off, 512, 64):
            d.line([(col, row), (col, row + 32)], fill=(142, 138, 130), width=2)
            tint = rng.randint(-10, 10)
            c = (176 + tint, 173 + tint, 166 + tint)
            d.rectangle([col + 2, row + 2, col + 62, row + 30], fill=c)
    # 상단~중단 풍성한 초록 담쟁이덩굴 (거리뷰 첨부4~6 재현)
    for _ in range(4500):
        x = rng.randrange(512)
        # 위쪽(y=0)이 빽빽하고 아래쪽으로 자연스럽게 드리워짐
        wave = 155 + 48 * math.sin(x * 0.025) + 28 * math.cos(x * 0.06)
        y = int(rng.random() * wave)
        if y < 235:
            g = rng.randint(68, 128)
            r = int(g * rng.uniform(0.42, 0.64))
            b = int(g * rng.uniform(0.32, 0.50))
            sz = rng.randint(3, 8)
            d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=(r, g, b))
    tex["ivy_wall"] = img_to_png_bytes(im)

    # 3) 동쪽 한강대로71길 크림색 콘크리트 옹벽 (east_wall)
    im = Image.new("RGB", (256, 256), (221, 216, 205))
    d = ImageDraw.Draw(im)
    for _ in range(2400):
        v = rng.randint(-8, 8)
        x, y = rng.randrange(256), rng.randrange(256)
        d.rectangle([x, y, x + 3, y + 3], fill=(221 + v, 216 + v, 205 + v))
    for col in range(0, 256, 64):
        d.line([(col, 0), (col, 256)], fill=(192, 187, 176), width=2)
    # 하단 미세한 비얼룩/바닥 경계
    for y in range(220, 256):
        k = (y - 220) / 36.0
        c = (int(221 - 36 * k), int(216 - 35 * k), int(205 - 33 * k))
        d.line([(0, y), (256, y)], fill=c)
    tex["east_wall"] = img_to_png_bytes(im)

    # 4) 승강장 바닥 타일 (platform_tile)
    im = Image.new("RGB", (256, 256), (206, 208, 210))
    d = ImageDraw.Draw(im)
    for r in range(0, 256, 32):
        for c in range(0, 256, 32):
            t = rng.randint(-6, 6)
            d.rectangle([c + 1, r + 1, c + 30, r + 30], fill=(204 + t, 206 + t, 209 + t))
        d.line([(0, r), (256, r)], fill=(176, 179, 183), width=1)
        d.line([(r, 0), (r, 256)], fill=(176, 179, 183), width=1)
    tex["platform_tile"] = img_to_png_bytes(im)

    # 5) 초록색 철제 거더(리벳/패널 질감) (green_girder)
    im = Image.new("RGB", (512, 256), (82, 172, 58))
    d = ImageDraw.Draw(im)
    # 상하 플랜지 음영
    d.rectangle([0, 0, 512, 16], fill=(64, 142, 44))
    d.rectangle([0, 240, 512, 256], fill=(54, 122, 36))
    for x in range(0, 512, 64):
        d.rectangle([x, 16, x + 5, 240], fill=(66, 146, 46))
        d.rectangle([x + 5, 16, x + 8, 240], fill=(102, 192, 76))
        for ry in range(28, 236, 24):
            d.ellipse([x + 1, ry, x + 4, ry + 3], fill=(46, 108, 32))
    tex["green_girder"] = img_to_png_bytes(im)

    # 6) 남영역 간판 아틀라스 (1024x1024)
    #   UV 영역 (px 기준, 상단=0):
    #     sign_east : (0,   0, 768, 256)  동쪽 굴다리 메인 간판 ("← KORAIL")
    #     sign_west : (0, 256, 768, 512)  서쪽 굴다리 메인 간판 ("KORAIL →")
    #     warn_38   : (768, 0, 1024, 256) 통과높이 확인철저 + 3.8m 표지
    #     exit1     : (0, 512, 640, 704)  남영역 1번 출구 간판
    #     pf_board  : (0, 704, 768, 928)  승강장 역명판 ("← 서울역 | 남영 Namyeong | 용산 →")
    #     stripe_yb : (768, 256, 1024, 384) 노랑-검정 통과높이 줄무늬 바
    #     limit_38  : (768, 384, 1024, 640) 3.8m 원형 표지판
    atlas = Image.new("RGB", (1024, 1024), (240, 242, 245))
    ad = ImageDraw.Draw(atlas)

    def draw_korail_main(x0, y0, arrow_left=True):
        w, h = 768, 256
        # 진한 코레일 남색 상단 + 연회색 하단 바
        ad.rectangle([x0, y0, x0 + w, y0 + 196], fill=(38, 66, 128))
        ad.rectangle([x0, y0 + 196, x0 + w, y0 + h], fill=(182, 187, 192))
        ad.rectangle([x0, y0, x0 + w - 1, y0 + h - 1], outline=(235, 240, 246), width=4)
        f_title = get_font(86, True)
        f_sub = get_font(34, True)
        f_eng = get_font(26, False)
        f_kor = get_font(34, True)
        ad.text((x0 + w / 2, y0 + 52), "남  영  역", fill=(255, 255, 255), font=f_title, anchor="mm")
        ad.text((x0 + w / 2, y0 + 122), "(민주화운동기념관)", fill=(235, 242, 255), font=f_sub, anchor="mm")
        ad.text((x0 + w / 2, y0 + 166), "Namyeong Station  南營驛", fill=(225, 234, 250), font=f_eng, anchor="mm")
        txt = "←   KORAIL" if arrow_left else "KORAIL   →"
        ad.text((x0 + w / 2, y0 + 226), txt, fill=(28, 42, 76), font=f_kor, anchor="mm")

    draw_korail_main(0, 0, arrow_left=True)
    draw_korail_main(0, 256, arrow_left=False)

    # 통과높이 확인철저 (768, 0, 1024, 256)
    ad.rectangle([768, 0, 1024, 256], fill=(232, 212, 212))
    ad.rectangle([776, 8, 1016, 248], outline=(196, 62, 62), width=5)
    f_w = get_font(42, True)
    f_w2 = get_font(50, True)
    ad.text((896, 56), "통 과 높 이", fill=(186, 40, 44), font=f_w, anchor="mm")
    ad.text((896, 114), "확 인 철 저", fill=(186, 40, 44), font=f_w, anchor="mm")
    ad.ellipse([834, 146, 958, 240], fill=(255, 255, 255), outline=(210, 32, 36), width=10)
    ad.text((896, 193), "3.8m", fill=(20, 20, 20), font=get_font(34, True), anchor="mm")

    # 노랑-검정 경고 줄무늬 (768, 256, 1024, 384) — 별도 캔버스에 그려 인접 간판 침범 방지
    stripe_im = Image.new("RGB", (256, 128), (244, 206, 28))
    sd = ImageDraw.Draw(stripe_im)
    for sx in range(-64, 320, 44):
        sd.polygon([(sx, 128), (sx + 22, 128), (sx + 48, 0), (sx + 26, 0)], fill=(26, 26, 28))
    atlas.paste(stripe_im, (768, 256))

    # 3.8m 원형 표지판 (768, 384, 1024, 640)
    ad.rectangle([768, 384, 1024, 640], fill=(82, 172, 58))
    ad.ellipse([786, 402, 1006, 622], fill=(255, 255, 255), outline=(212, 32, 36), width=22)
    ad.text((896, 512), "3.8m", fill=(20, 20, 20), font=f_w2, anchor="mm")

    # 남영역 1번 출구 간판 (0, 512, 640, 704)
    ad.rectangle([0, 512, 640, 704], fill=(16, 44, 102))
    ad.ellipse([28, 542, 152, 666], fill=(0, 82, 164), outline=(255, 255, 255), width=6)
    ad.text((90, 604), "1", fill=(255, 255, 255), font=get_font(76, True), anchor="mm")
    ad.text((385, 582), "남영역  1번 출구", fill=(255, 255, 255), font=get_font(54, True), anchor="mm")
    ad.text((385, 650), "Namyeong Station  Exit 1", fill=(215, 230, 252), font=get_font(28, False), anchor="mm")

    # 승강장 역명판 서측면(Track 4 쪽): 왼쪽=북(서울역), 오른쪽=남(용산) (0, 704, 512, 864)
    # 승강장 역명판 동측면(Track 5 쪽): 왼쪽=남(용산), 오른쪽=북(서울역) (512, 704, 1024, 864)
    def draw_pf_board(x0, y0, left_kr, left_en, right_kr, right_en):
        w, h = 512, 160
        ad.rectangle([x0, y0, x0 + w, y0 + h], fill=(250, 250, 252))
        ad.rectangle([x0, y0 + 70, x0 + w, y0 + 102], fill=(0, 82, 164))
        ad.rounded_rectangle([x0 + 162, y0 + 22, x0 + 350, y0 + 138], radius=36, fill=(255, 255, 255), outline=(0, 82, 164), width=9)
        ad.text((x0 + 256, y0 + 64), "남  영", fill=(18, 28, 48), font=get_font(44, True), anchor="mm")
        ad.text((x0 + 256, y0 + 108), "Namyeong", fill=(48, 62, 88), font=get_font(20, True), anchor="mm")
        ad.text((x0 + 80, y0 + 86), f"← {left_kr}", fill=(255, 255, 255), font=get_font(21, True), anchor="mm")
        ad.text((x0 + 432, y0 + 86), f"{right_kr} →", fill=(255, 255, 255), font=get_font(21, True), anchor="mm")
        ad.text((x0 + 80, y0 + 46), left_en, fill=(70, 80, 96), font=get_font(16, False), anchor="mm")
        ad.text((x0 + 432, y0 + 46), right_en, fill=(70, 80, 96), font=get_font(16, False), anchor="mm")

    draw_pf_board(0, 704, "서울역", "Seoul Station", "용산", "Yongsan")
    draw_pf_board(512, 704, "용산", "Yongsan", "서울역", "Seoul Station")

    tex["signs"] = img_to_png_bytes(atlas)
    return tex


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

    def box(self, mat, x0, x1, y0, y1, z0, z1, col="#ffffff", faces="nsewbt"):
        if x1 < x0: x0, x1 = x1, x0
        if y1 < y0: y0, y1 = y1, y0
        if z1 < z0: z0, z1 = z1, z0
        cen = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        if "e" in faces:  # +x
            self.quad_out(mat, (x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), cen, col)
        if "w" in faces:  # -x
            self.quad_out(mat, (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), cen, col)
        if "s" in faces:  # +z
            self.quad_out(mat, (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), cen, col)
        if "n" in faces:  # -z
            self.quad_out(mat, (x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), cen, col)
        if "t" in faces:  # +y
            self.quad_out(mat, (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0), cen, col)
        if "b" in faces:  # -y
            self.quad_out(mat, (x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), cen, col)

    def atlas_quad(self, a, b, c, d, px_rect):
        # px_rect = (x0, y0, x1, y1) in 1024x1024 top-left pixel coords
        u0, v0, u1, v1 = [v / 1024.0 for v in px_rect]
        # a=bottom-left, b=bottom-right, c=top-right, d=top-left
        uv = ((u0, v1), (u1, v1), (u1, v0), (u0, v0))
        self.quad("signs", a, b, c, d, uv, "#ffffff")

    def export_glb(self, path, tex_pngs):
        bin_chunks = []
        buffer_views = []
        accessors = []
        images = []
        textures = []
        materials = []
        primitives = []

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

        # Textures
        tex_idx_map = {}
        for name, png_bytes in tex_pngs.items():
            bv_idx = add_bytes(png_bytes)
            img_idx = len(images)
            images.append({"bufferView": bv_idx, "mimeType": "image/png"})
            t_idx = len(textures)
            textures.append({"source": img_idx, "sampler": 0})
            tex_idx_map[name] = t_idx

        # Materials & primitives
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
            m_idx = len(materials)
            materials.append(mat_obj)

            n_verts = len(grp["p"]) // 3
            xs = grp["p"][0::3]
            ys = grp["p"][1::3]
            zs = grp["p"][2::3]
            p_bytes = struct.pack(f"<{len(grp['p'])}f", *grp["p"])
            n_bytes = struct.pack(f"<{len(grp['n'])}f", *grp["n"])
            u_bytes = struct.pack(f"<{len(grp['u'])}f", *grp["u"])
            c_bytes = struct.pack(f"<{len(grp['c'])}f", *grp["c"])
            i_bytes = struct.pack(f"<{len(grp['i'])}I", *grp["i"])

            bv_p = add_bytes(p_bytes, 34962)
            bv_n = add_bytes(n_bytes, 34962)
            bv_u = add_bytes(u_bytes, 34962)
            bv_c = add_bytes(c_bytes, 34962)
            bv_i = add_bytes(i_bytes, 34963)

            def add_acc(bv, comp_type, count, atype, mn=None, mx=None):
                a = {"bufferView": bv, "componentType": comp_type, "count": count, "type": atype}
                if mn is not None: a["min"] = mn
                if mx is not None: a["max"] = mx
                idx = len(accessors)
                accessors.append(a)
                return idx

            acc_p = add_acc(bv_p, 5126, n_verts, "VEC3", [min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)])
            acc_n = add_acc(bv_n, 5126, n_verts, "VEC3")
            acc_u = add_acc(bv_u, 5126, n_verts, "VEC2")
            acc_c = add_acc(bv_c, 5126, n_verts, "VEC3")
            acc_i = add_acc(bv_i, 5125, len(grp["i"]), "SCALAR")

            primitives.append({
                "attributes": {"POSITION": acc_p, "NORMAL": acc_n, "TEXCOORD_0": acc_u, "COLOR_0": acc_c},
                "indices": acc_i,
                "material": m_idx,
            })

        bin_blob = b"".join(bin_chunks)
        gltf = {
            "asset": {"version": "2.0", "generator": "Roymaker make_namyeong"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"name": "NamyeongStation", "mesh": 0}],
            "meshes": [{"name": "NamyeongStationMesh", "primitives": primitives}],
            "materials": materials,
            "textures": textures,
            "images": images,
            "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}],
            "buffers": [{"byteLength": len(bin_blob)}],
            "bufferViews": buffer_views,
            "accessors": accessors,
        }
        j_bytes = json.dumps(gltf, separators=(",", ":")).encode("utf-8")
        j_pad = (4 - (len(j_bytes) % 4)) % 4
        j_bytes += b" " * j_pad

        total_len = 12 + 8 + len(j_bytes) + 8 + len(bin_blob)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, total_len))
            f.write(struct.pack("<I4s", len(j_bytes), b"JSON"))
            f.write(j_bytes)
            f.write(struct.pack("<I4s", len(bin_blob), b"BIN\x00"))
            f.write(bin_blob)
        print(f"Wrote {path} ({total_len / 1024:.1f} KB, {len(primitives)} materials)")


def build():
    tex_pngs = make_textures()
    mat_defs = {
        "paint":         {"roughness": 0.82, "metallic": 0.06, "tile": (4.0, 4.0)},
        "metal":         {"roughness": 0.42, "metallic": 0.65, "tile": (4.0, 4.0)},
        "glass":         {"roughness": 0.14, "metallic": 0.20, "baseColor": [0.76, 0.88, 0.96, 0.48], "alphaMode": "BLEND", "doubleSided": True},
        "ballast":       {"tex": "ballast", "roughness": 0.96, "metallic": 0.0, "tile": (5.0, 5.0)},
        "ivy_wall":      {"tex": "ivy_wall", "roughness": 0.92, "metallic": 0.0, "tile": (18.0, 7.6)},
        "east_wall":     {"tex": "east_wall", "roughness": 0.88, "metallic": 0.0, "tile": (12.0, 7.6)},
        "platform_tile": {"tex": "platform_tile", "roughness": 0.78, "metallic": 0.02, "tile": (4.5, 4.5)},
        "green_girder":  {"tex": "green_girder", "roughness": 0.52, "metallic": 0.35, "tile": (14.0, 3.2)},
        "signs":         {"tex": "signs", "roughness": 0.38, "metallic": 0.05, "doubleSided": True},
    }
    M = MeshBuilder(mat_defs)

    # ================================================================
    # 1. 고가 제방(옹벽 + 자갈 상판) — 북측(z=-240..-154) & 남측(z=-124..+240)
    # ================================================================
    # 서쪽(청파로) 담쟁이 옹벽 & 동쪽(한강대로71길) 크림색 옹벽
    # 북측 제방(z=-240..-154): x = -29..+30, y = 0..DECK_Y
    M.box("ivy_wall", WALL_W, WALL_W + 1.2, -1.0, DECK_Y, Z_NORTH, UNDER_Z0, faces="wnst")
    M.box("east_wall", WALL_E - 1.2, WALL_E, -1.0, DECK_Y, Z_NORTH, UNDER_Z0, faces="enst")
    M.box("paint", WALL_W + 1.2, WALL_E - 1.2, -1.0, DECK_Y, Z_NORTH, UNDER_Z0, col="#9d9991", faces="ns")
    # 북측 자갈 상판 윗면
    M.box("ballast", WALL_W, WALL_E, DECK_Y - 0.15, DECK_Y, Z_NORTH, UNDER_Z0, faces="t")

    # 남측 제방(z=-124..+240) — 단 동쪽 1번 출구 맞이방 홀(x=11..30, z=-124..-92, y=0..6.8)은 비워 둔다!
    # 서쪽 제방 전체(x=-29..+11.5, z=-124..+240)
    M.box("ivy_wall", WALL_W, WALL_W + 1.2, -1.0, DECK_Y, UNDER_Z1, Z_SOUTH, faces="wnst")
    M.box("paint", WALL_W + 1.2, 11.5, -1.0, DECK_Y, UNDER_Z1, Z_SOUTH, col="#9d9991", faces="ns")
    # 동쪽 제방 남측(z=-92..+240, x=11.5..+30)
    M.box("east_wall", WALL_E - 1.2, WALL_E, -1.0, DECK_Y, -92.0, Z_SOUTH, faces="enst")
    M.box("paint", 11.5, WALL_E - 1.2, -1.0, DECK_Y, -92.0, Z_SOUTH, col="#9d9991", faces="ns")
    # 맞이방 홀 천장 슬래브(z=-124..-92, x=11.5..+30, y=6.8..DECK_Y — Track 5 하부 지지, 계단홀 x=14.6..18.4 z=-106..-92 제외!)
    M.box("paint", 18.4, WALL_E, 6.8, DECK_Y, UNDER_Z1, -92.0, col="#8c8a85", faces="nsewbt")
    M.box("paint", 11.5, 18.4, 6.8, DECK_Y, UNDER_Z1, -106.0, col="#8c8a85", faces="nsewbt")
    M.box("paint", 11.5, 14.6, 6.8, DECK_Y, -106.0, -92.0, col="#8c8a85", faces="nsewbt")
    # 남측 자갈 상판 윗면 (승강장 아래 구간은 승강장 박스가 덮지만 0~4, 5번 선로 자갈은 노출)
    M.box("ballast", WALL_W, PF_X0 + 0.3, DECK_Y - 0.15, DECK_Y, UNDER_Z1, Z_SOUTH, faces="t")
    M.box("ballast", PF_X1 - 0.3, WALL_E, DECK_Y - 0.15, DECK_Y, UNDER_Z1, Z_SOUTH, faces="t")
    M.box("ballast", PF_X0, PF_X1, DECK_Y - 0.15, DECK_Y, PF_Z1, Z_SOUTH, faces="t")

    # 상부 방음벽 / 난간 (서쪽 청파로 + 동쪽 한강대로71길)
    for z0, z1 in ((Z_NORTH, UNDER_Z0), (UNDER_Z1, Z_SOUTH)):
        # 서쪽 방음벽 (회색 패널 + 파란 상단 띠 — 거리뷰 첨부4 재현)
        M.box("paint", WALL_W, WALL_W + 0.55, DECK_Y, DECK_Y + 1.85, z0, z1, col="#b8bec4")
        M.box("paint", WALL_W - 0.05, WALL_W + 0.6, DECK_Y + 1.85, DECK_Y + 2.25, z0, z1, col="#1d5b9e")
        # 동쪽 방음벽
        M.box("paint", WALL_E - 0.55, WALL_E, DECK_Y, DECK_Y + 1.75, z0, z1, col="#cfd4d9")
        M.box("paint", WALL_E - 0.6, WALL_E + 0.05, DECK_Y + 1.75, DECK_Y + 2.1, z0, z1, col="#2a68a8")

    # 서쪽 청파로 쪽 파란 버스정류장 쉘터 (거리뷰 첨부4 재현, z=-76..-64)
    M.box("paint", WALL_W - 3.2, WALL_W - 0.3, 3.3, 3.6, -76.0, -64.0, col="#1c5496")
    for bz in (-75.2, -64.8):
        M.box("metal", WALL_W - 2.9, WALL_W - 2.65, 0.0, 3.35, bz - 0.15, bz + 0.15, col="#505860")
        M.box("metal", WALL_W - 0.8, WALL_W - 0.55, 0.0, 3.35, bz - 0.15, bz + 0.15, col="#505860")
    M.box("glass", WALL_W - 0.65, WALL_W - 0.55, 0.5, 3.2, -75.0, -65.0)
    M.box("paint", WALL_W - 2.2, WALL_W - 1.2, 0.65, 0.82, -74.0, -66.0, col="#7c848c")

    # ================================================================
    # 2. 남영역 굴다리 (초록 철제 거더 교량, z = -154..-124, 한강대로77길 ↔ 청파로)
    # ================================================================
    GIRDER_BOT = 5.60   # 통과높이 5.6m raw ≈ 3.83m 실측!
    GIRDER_TOP = 8.90
    # 굴다리 상판 (자갈 + 강판 슬래브)
    M.box("paint", WALL_W, WALL_E, GIRDER_BOT, DECK_Y - 0.05, UNDER_Z0, UNDER_Z1, col="#365c32")
    M.box("ballast", WALL_W, WALL_E, DECK_Y - 0.12, DECK_Y, UNDER_Z0, UNDER_Z1, faces="t")

    # 동·서 양면 시그니처 초록색 강판 거더 파사드
    M.box("green_girder", WALL_E - 0.8, WALL_E + 0.15, GIRDER_BOT, GIRDER_TOP, UNDER_Z0 - 2.5, UNDER_Z1 + 2.5)
    M.box("green_girder", WALL_W - 0.15, WALL_W + 0.8, GIRDER_BOT, GIRDER_TOP, UNDER_Z0 - 2.5, UNDER_Z1 + 2.5)

    # 굴다리 내부 진초록 강철 교대/기둥 + 천장 보 (차도 z=-151..-132, 남측 보도터널 z=-132..-125)
    for px in range(int(WALL_W) + 2, int(WALL_E) + 1, 10):
        # 북측 교대 기둥 & 차도-보도 사이 중간 강철 기둥 & 남측 교대 기둥
        M.box("metal", px - 0.5, px + 0.5, 0.0, GIRDER_BOT + 0.1, UNDER_Z0, UNDER_Z0 + 1.2, col="#255420")
        M.box("metal", px - 0.45, px + 0.45, 0.0, GIRDER_BOT + 0.1, -132.5, -131.5, col="#255420")
        M.box("metal", px - 0.5, px + 0.5, 0.0, GIRDER_BOT + 0.1, UNDER_Z1 - 1.2, UNDER_Z1, col="#255420")
        # 천장 가로 I-빔 리브
        M.box("metal", px - 0.35, px + 0.35, GIRDER_BOT - 0.45, GIRDER_BOT + 0.05, UNDER_Z0, UNDER_Z1, col="#2d6326")
    # 굴다리 아스팔트 바닥 & 남측 보도
    M.box("paint", WALL_W - 2.0, WALL_E + 2.0, -0.05, 0.06, UNDER_Z0, -132.0, col="#3b3e42", faces="t")
    M.box("paint", WALL_W - 2.0, WALL_E + 2.0, -0.02, 0.24, -132.0, UNDER_Z1, col="#c6c4be", faces="t")
    # 차도 중앙 노란 실선 2줄
    for dy in (-0.28, 0.28):
        M.box("paint", WALL_W - 2.0, WALL_E + 2.0, 0.06, 0.09, -142.0 + dy - 0.1, -142.0 + dy + 0.1, col="#e5b822", faces="t")

    # 동·서 양면 KORAIL 남영역 간판 + 통과높이 확인철저 + 3.8m 표지판 (거리뷰 첨부2·3 재현)
    # 동쪽 면 (x = WALL_E + 0.28, +X 방향 바라봄 → 왼쪽=-Z(북), 오른쪽=+Z(남))
    ex = WALL_E + 0.28
    # 메인 남영역 간판 (z = -145..-134, y = 5.75..8.70)
    M.atlas_quad((ex, 5.75, -134.0), (ex, 5.75, -145.0), (ex, 8.70, -145.0), (ex, 8.70, -134.0), (0, 0, 768, 256))
    # 통과높이 확인철저 (북측 옆 z = -151..-146.5)
    M.atlas_quad((ex, 6.0, -146.5), (ex, 6.0, -151.0), (ex, 8.6, -151.0), (ex, 8.6, -146.5), (768, 0, 1024, 256))
    # 3.8m 원형 표지판
    M.atlas_quad((ex + 0.05, 5.15, -145.3), (ex + 0.05, 5.15, -146.9), (ex + 0.05, 6.75, -146.9), (ex + 0.05, 6.75, -145.3), (768, 384, 1024, 640))
    # 서쪽 면 (x = WALL_W - 0.28, -X 방향 바라봄 → 왼쪽=+Z(남), 오른쪽=-Z(북))
    wx = WALL_W - 0.28
    M.atlas_quad((wx, 5.75, -145.0), (wx, 5.75, -134.0), (wx, 8.70, -134.0), (wx, 8.70, -145.0), (0, 256, 768, 512))
    M.atlas_quad((wx, 6.0, -132.5), (wx, 6.0, -128.0), (wx, 8.6, -128.0), (wx, 8.6, -132.5), (768, 0, 1024, 256))
    M.atlas_quad((wx - 0.05, 5.15, -134.2), (wx - 0.05, 5.15, -132.6), (wx - 0.05, 6.75, -132.6), (wx - 0.05, 6.75, -134.2), (768, 384, 1024, 640))

    # 노랑-검정 통과높이 경고 바 + 주황/흰 방호벽(거리뷰 특징!)
    for sx_bar, sign_dir in ((WALL_E + 0.6, 1), (WALL_W - 0.6, -1)):
        M.atlas_quad((sx_bar, 5.25, -150.0), (sx_bar, 5.25, -133.0), (sx_bar, 5.60, -133.0), (sx_bar, 5.60, -150.0), (768, 256, 1024, 384))
        for bi in range(6):
            bx = sx_bar + sign_dir * (1.2 + bi * 2.2)
            col = "#e85a24" if bi % 2 == 0 else "#eaece8"
            M.box("paint", bx - 0.9, bx + 0.9, 0.0, 1.05, -132.6, -131.9, col=col)
            M.box("paint", bx - 0.9, bx + 0.9, 0.0, 1.05, -151.8, -151.1, col=col)

    # ================================================================
    # 3. 1호선 동쪽 1번 출구 맞이방 + 보행 가능 2단 계단 (street y=0 → platform y=9.7635)
    # ================================================================
    # 맞이방 바닥 (x = 12..30.5, z = -124..-92, y = 0.0..0.15)
    M.box("platform_tile", 12.0, WALL_E + 1.5, -0.2, 0.15, UNDER_Z1, -92.0, faces="t")
    # 맞이방 외벽 (북측 z=-124, 서측 x=12, 남측 z=-92, 동측 출입구 프레임 x=30)
    M.box("paint", 12.0, WALL_E, 0.0, 6.8, UNDER_Z1, UNDER_Z1 + 0.6, col="#d8dce0")
    M.box("paint", 12.0, 12.6, 0.0, 6.8, UNDER_Z1, -92.0, col="#cfd5dc")
    M.box("paint", 12.0, WALL_E, 0.0, 6.8, -92.6, -92.0, col="#d8dce0")
    # 동쪽 출입구 파사드 (개방된 출입구 z=-114..-102, 양옆 유리벽 + 상단 남색 1번 출구 캐노피)
    M.box("east_wall", WALL_E - 0.8, WALL_E, 0.0, 6.8, UNDER_Z1, -114.0)
    M.box("east_wall", WALL_E - 0.8, WALL_E, 0.0, 6.8, -102.0, -92.0)
    M.box("paint", WALL_E - 0.8, WALL_E + 3.2, 4.4, 6.5, -116.0, -100.0, col="#12306b")
    # 1번 출구 간판 (동쪽 정면 x = WALL_E + 3.28)
    M.atlas_quad((WALL_E + 3.28, 4.5, -101.0), (WALL_E + 3.28, 4.5, -115.0), (WALL_E + 3.28, 6.4, -115.0), (WALL_E + 3.28, 6.4, -101.0), (0, 512, 640, 704))
    # 캐노피 기둥 2개
    for cz in (-115.2, -100.8):
        M.box("metal", WALL_E + 2.6, WALL_E + 3.0, 0.0, 4.45, cz - 0.25, cz + 0.25, col="#3b4450")
    # 장식 개찰구 (양옆에 배치, 가운데 4.5m는 자유 통행!)
    for gz in (-112.5, -110.8, -105.2, -103.5):
        M.box("metal", 26.2, 27.8, 0.15, 1.35, gz - 0.22, gz + 0.22, col="#2a5896")

    # 계단 Flight 1: 동→서 (x = 25.0 → 15.0, z = -110.0..-104.5, y = 0.15 → 4.95)
    # 16계단: 단높이 0.30m, 디딤판 0.625m (>=0.56m로 플레이어 충돌 보행 완벽 통과!)
    n1 = 16
    for k in range(n1):
        xa = 25.0 - (10.0 * k) / n1
        xb = 25.0 - (10.0 * (k + 1)) / n1
        ya = 0.15 + (4.80 * k) / n1
        yb = 0.15 + (4.80 * (k + 1)) / n1
        M.box("paint", xb, xa, max(0.0, ya - 0.4), yb, -109.8, -104.8, col="#8e949b")
        # 논슬립 노랑/진회색 줄
        M.box("paint", xa - 0.08, xa, yb, yb + 0.03, -109.8, -104.8, col="#d9b232", faces="t")
    # 중간 계단참 (x = 14.4..18.6, z = -110.2..-104.2, y = 4.95)
    M.box("platform_tile", 14.4, 18.6, 4.55, 4.95, -110.2, -104.2)

    # 계단 Flight 2: 북→남 (z = -104.2 → -91.4, x = 14.8..18.2, y = 4.95 → PF_Y=9.7635)
    # 16계단: 단높이 0.301m, 디딤판 0.80m (매우 넓고 부드러운 보행!)
    n2 = 16
    for k in range(n2):
        za = -104.2 + (12.8 * k) / n2
        zb = -104.2 + (12.8 * (k + 1)) / n2
        ya = 4.95 + ((PF_Y - 4.95) * k) / n2
        yb = 4.95 + ((PF_Y - 4.95) * (k + 1)) / n2
        M.box("paint", 14.8, 18.2, ya - 0.5, yb, za, zb, col="#8e949b")
        M.box("paint", 14.8, 18.2, yb, yb + 0.03, za, za + 0.08, col="#d9b232", faces="t")
    # 계단통 난간 (승강장 위 안전 유리 난간, x=14.6..18.4, z=-106..-91.4)
    M.box("glass", 14.6, 14.75, PF_Y, PF_Y + 1.5, -106.0, -91.4)
    M.box("glass", 18.25, 18.4, PF_Y, PF_Y + 1.5, -106.0, -91.4)
    M.box("glass", 14.6, 18.4, PF_Y, PF_Y + 1.5, -106.0, -105.85)
    M.box("metal", 14.55, 14.8, PF_Y + 1.48, PF_Y + 1.62, -106.0, -91.4, col="#c8cdd4")
    M.box("metal", 18.2, 18.45, PF_Y + 1.48, PF_Y + 1.62, -106.0, -91.4, col="#c8cdd4")
    M.box("metal", 14.55, 18.45, PF_Y + 1.48, PF_Y + 1.62, -106.05, -105.8, col="#c8cdd4")

    # ================================================================
    # 4. 1호선 섬식 승강장 (x = 11.75..21.25, z = -115..+145, y = PF_Y = 9.7635)
    # ================================================================
    # 계단 개구부(x=14.6..18.4, z=-106.0..-91.4)를 깔끔하게 비운 4조각 상판!
    M.box("platform_tile", PF_X0, PF_X1, DECK_Y, PF_Y, PF_Z0, -106.0)
    M.box("platform_tile", PF_X0, 14.6, DECK_Y, PF_Y, -106.0, -91.4)
    M.box("platform_tile", 18.4, PF_X1, DECK_Y, PF_Y, -106.0, -91.4)
    M.box("platform_tile", PF_X0, PF_X1, DECK_Y, PF_Y, -91.4, PF_Z1)

    # 승강장 양쪽 안전선 (노란 점자블록 띠) + 1호선 남색 측벽 띠
    for ex_s in (PF_X0 + 0.45, PF_X1 - 0.85):
        M.box("paint", ex_s, ex_s + 0.40, PF_Y, PF_Y + 0.03, PF_Z0 + 0.5, PF_Z1 - 0.5, col="#f0c419", faces="t")
    M.box("paint", PF_X0 - 0.03, PF_X0 + 0.02, PF_Y - 0.35, PF_Y, PF_Z0, PF_Z1, col="#0052a4", faces="w")
    M.box("paint", PF_X1 - 0.02, PF_X1 + 0.03, PF_Y - 0.35, PF_Y, PF_Z0, PF_Z1, col="#0052a4", faces="e")

    # 스크린도어(PSD) 상단 헤더 + 고정 기둥 (가동문 자리는 trains.js STATION_PSD가 그려서 열차 문과 함께 여닫힘!)
    PSD_H = 2.05 * K_EB       # 3.249m
    PSD_TOP = PF_Y + PSD_H    # 13.01m
    PSD_Z0 = PF_CENTER_Z - 4 * 18.94 * K_EB  # -105.08
    PSD_Z1 = PF_CENTER_Z + 4 * 18.94 * K_EB  # +135.08
    for px_psd in (PF_X0 + 0.25, PF_X1 - 0.25):
        # 상단 파란색 1호선 헤더 빔
        M.box("paint", px_psd - 0.14, px_psd + 0.14, PSD_TOP, PSD_TOP + 0.55, PSD_Z0, PSD_Z1, col="#e8ecf0")
        M.box("paint", px_psd - 0.16, px_psd + 0.16, PSD_TOP + 0.12, PSD_TOP + 0.42, PSD_Z0, PSD_Z1, col="#0052a4")
        # 양끝 안전 난간 (PSD 바깥쪽)
        M.box("metal", px_psd - 0.08, px_psd + 0.08, PF_Y, PF_Y + 1.4, PF_Z0, PSD_Z0, col="#7e8892")
        M.box("metal", px_psd - 0.08, px_psd + 0.08, PF_Y, PF_Y + 1.4, PSD_Z1, PF_Z1, col="#7e8892")
        # 고정 칸막이 기둥 (차량 경계마다)
        pitch = 18.94 * K_EB
        for ci in range(9):
            gz = PSD_Z0 + ci * pitch
            M.box("metal", px_psd - 0.14, px_psd + 0.14, PF_Y, PSD_TOP + 0.1, gz - 0.35, gz + 0.35, col="#aeb6be")

    # 승강장 지붕 캐노피 (위성/거리뷰의 옅은 파랑/하늘빛 박공/아치형 캐노피!)
    ROOF_Y = PF_Y + 5.05  # 14.81m
    PF_MID_X = (PF_X0 + PF_X1) / 2.0  # 16.50
    # 중앙 V-기둥 열 (계단통 구간 -108..-88 피해서 배치)
    col_zs = [z for z in range(-110, 146, 20) if not (-107 <= z <= -90)]
    for cz in col_zs:
        M.box("metal", PF_MID_X - 0.30, PF_MID_X + 0.30, PF_Y, ROOF_Y - 0.2, cz - 0.30, cz + 0.30, col="#768494")
        # 가로 지붕 들보
        M.box("metal", PF_X0 - 1.2, PF_X1 + 1.2, ROOF_Y - 0.45, ROOF_Y - 0.08, cz - 0.22, cz + 0.22, col="#8e9ba8")
    # 캐노피 지붕판 (약간 경사진 하늘빛/은회색 강판 지붕)
    M.box("paint", PF_X0 - 1.4, PF_MID_X, ROOF_Y - 0.08, ROOF_Y + 0.32, PF_Z0 - 2.0, PF_Z1 + 2.0, col="#8fb8d6")
    M.box("paint", PF_MID_X, PF_X1 + 1.4, ROOF_Y - 0.08, ROOF_Y + 0.32, PF_Z0 - 2.0, PF_Z1 + 2.0, col="#86b0cf")
    M.box("paint", PF_MID_X - 0.6, PF_MID_X + 0.6, ROOF_Y + 0.25, ROOF_Y + 0.55, PF_Z0 - 2.0, PF_Z1 + 2.0, col="#c8d8e4")
    # 지붕 양측 파란색 처마 테두리
    M.box("paint", PF_X0 - 1.5, PF_X0 - 1.2, ROOF_Y - 0.28, ROOF_Y + 0.36, PF_Z0 - 2.0, PF_Z1 + 2.0, col="#19599c")
    M.box("paint", PF_X1 + 1.2, PF_X1 + 1.5, ROOF_Y - 0.28, ROOF_Y + 0.36, PF_Z0 - 2.0, PF_Z1 + 2.0, col="#19599c")

    # 승강장 매달린 역명판 ("← 서울역 | 남영 Namyeong | 용산 →") 6곳
    for bz in (-70, -25, 20, 65, 110):
        # 양면(서·동 방향)으로 보이게 배치
        M.box("paint", PF_MID_X - 0.14, PF_MID_X + 0.14, ROOF_Y - 1.85, ROOF_Y - 0.55, bz - 2.4, bz + 2.4, col="#dce2e8")
        # 동쪽(+X) 면 (왼쪽=남 용산, 오른쪽=북 서울역)
        M.atlas_quad((PF_MID_X + 0.16, ROOF_Y - 1.80, bz + 2.3), (PF_MID_X + 0.16, ROOF_Y - 1.80, bz - 2.3), (PF_MID_X + 0.16, ROOF_Y - 0.60, bz - 2.3), (PF_MID_X + 0.16, ROOF_Y - 0.60, bz + 2.3), (512, 704, 1024, 864))
        # 서쪽(-X) 면 (왼쪽=북 서울역, 오른쪽=남 용산)
        M.atlas_quad((PF_MID_X - 0.16, ROOF_Y - 1.80, bz - 2.3), (PF_MID_X - 0.16, ROOF_Y - 1.80, bz + 2.3), (PF_MID_X - 0.16, ROOF_Y - 0.60, bz + 2.3), (PF_MID_X - 0.16, ROOF_Y - 0.60, bz - 2.3), (0, 704, 512, 864))
        # 지붕 매달림 봉
        for hz in (bz - 1.7, bz + 1.7):
            M.box("metal", PF_MID_X - 0.05, PF_MID_X + 0.05, ROOF_Y - 0.60, ROOF_Y - 0.05, hz - 0.05, hz + 0.05, col="#6c747c")

    # 승강장 벤치
    for bz in (-50, 0, 50, 100):
        M.box("paint", PF_MID_X - 0.9, PF_MID_X + 0.9, PF_Y + 0.55, PF_Y + 0.72, bz - 1.8, bz + 1.8, col="#3e6ea6")
        M.box("metal", PF_MID_X - 0.7, PF_MID_X + 0.7, PF_Y, PF_Y + 0.55, bz - 1.4, bz - 1.2, col="#5a626a")
        M.box("metal", PF_MID_X - 0.7, PF_MID_X + 0.7, PF_Y, PF_Y + 0.55, bz + 1.2, bz + 1.4, col="#5a626a")

    # ================================================================
    # 5. 역 구내 6선 레일 + 침목 + 전철주 문형가대
    # ================================================================
    z_steps = [Z_NORTH + i * 12.0 for i in range(int((Z_SOUTH - Z_NORTH) / 12.0) + 1)]
    for ti in range(6):
        for k in range(len(z_steps) - 1):
            za, zb = z_steps[k], z_steps[k + 1]
            xa, xb = track_x(ti, za), track_x(ti, zb)
            # 두 가닥 강철 레일 (궤간 2.1m)
            for sgn in (-1, 1):
                off = sgn * (RAIL_GAUGE / 2.0)
                dx = xb - xa
                dz = zb - za
                ln = math.hypot(dx, dz) or 1.0
                nx, nz = dz / ln, -dx / ln  # 오른쪽 법선
                rw = 0.14
                for side_y0, side_y1 in ((DECK_Y + 0.22, RAIL_Y),):
                    pa = (xa + off, side_y1, za)
                    pb = (xb + off, side_y1, zb)
                    # 레일 상면 + 양측면 간단 박스 스트립
                    M.quad("metal", (pa[0] - rw, side_y1, pa[2]), (pa[0] + rw, side_y1, pa[2]), (pb[0] + rw, side_y1, pb[2]), (pb[0] - rw, side_y1, pb[2]), col="#9ea4ac")
                    M.quad("metal", (pa[0] - rw, side_y0, pa[2]), (pa[0] - rw, side_y1, pa[2]), (pb[0] - rw, side_y1, pb[2]), (pb[0] - rw, side_y0, pb[2]), col="#66584e")
                    M.quad("metal", (pb[0] + rw, side_y0, pb[2]), (pb[0] + rw, side_y1, pb[2]), (pa[0] + rw, side_y1, pa[2]), (pa[0] + rw, side_y0, pa[2]), col="#66584e")
            # 침목 (2m 간격)
            n_sl = 4
            for si in range(n_sl):
                zm = za + (zb - za) * (si + 0.5) / n_sl
                xm = track_x(ti, zm)
                M.box("paint", xm - 1.85, xm + 1.85, DECK_Y, DECK_Y + 0.24, zm - 0.22, zm + 0.22, col="#9c9890", faces="t")

    # 서쪽 4선 구간 전철주 문형 가대 (40m 간격)
    for pz in range(-220, 221, 44):
        M.box("metal", WALL_W + 1.2, WALL_W + 1.7, DECK_Y, DECK_Y + 8.6, pz - 0.25, pz + 0.25, col="#7e8890")
        M.box("metal", 6.2, 6.7, DECK_Y, DECK_Y + 8.6, pz - 0.25, pz + 0.25, col="#7e8890")
        M.box("metal", WALL_W + 1.2, 6.7, DECK_Y + 7.6, DECK_Y + 8.3, pz - 0.22, pz + 0.22, col="#8a949c")
        # 승강장 바깥(북·남측)은 동쪽 2선까지 가대 연장
        if pz < PF_Z0 - 4 or pz > PF_Z1 + 4:
            M.box("metal", WALL_E - 1.7, WALL_E - 1.2, DECK_Y, DECK_Y + 8.6, pz - 0.25, pz + 0.25, col="#7e8890")
            M.box("metal", 6.5, WALL_E - 1.2, DECK_Y + 7.6, DECK_Y + 8.3, pz - 0.22, pz + 0.22, col="#8a949c")

    # ================================================================
    # 6. GLB 내보내기 + railway.js용 STATION_RAILS 좌표 JSON 저장
    # ================================================================
    M.export_glb(OUT_GLB, tex_pngs)

    # railway.js STATION_RAILS용 정확한 경로 생성
    sample_zs = list(range(-240, -110, 20)) + [-115, 15, 145] + list(range(160, 241, 20))
    sample_zs = sorted(set(sample_zs))
    routes = []
    for ti in range(6):
        pts = [[round(track_x(ti, z), 2), round(float(z), 2)] for z in sample_zs]
        # Track 4(x=9) -> platform East(+X) = side "left", Track 5(x=24) -> platform West(-X) = side "right"
        if ti < 4:
            routes.append({"from": ti, "to": ti, "pass": True, "psd": False, "path": pts})
        elif ti == 4:
            routes.append({"from": ti, "to": ti, "side": "left", "stopFrac": round((PF_CENTER_Z - Z_NORTH) / (Z_SOUTH - Z_NORTH), 5), "path": pts})
        else:
            routes.append({"from": ti, "to": ti, "side": "right", "stopFrac": round((PF_CENTER_Z - Z_NORTH) / (Z_SOUTH - Z_NORTH), 5), "path": pts})

    meta = {
        "origin": [O_X, O_Z],
        "baseY": BASE_Y,
        "railY": round(RAIL_Y, 3),
        "northAnchorWorld": [O_X, O_Z + Z_NORTH],
        "southAnchorWorld": [O_X, O_Z + Z_SOUTH],
        "ends": [
            {"name": "북쪽 선로", "dir": [0, -1], "tracks": [[x, Z_NORTH] for x in BASE_TRACK_X]},
            {"name": "남쪽 선로", "dir": [0, 1], "tracks": [[x, Z_SOUTH] for x in BASE_TRACK_X]},
        ],
        "routes": routes,
    }
    with open(OUT_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print(f"Wrote {OUT_META}")

    # 간판 아틀라스 미리보기 저장(검증용)
    preview_path = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/f623513b-1986-483a-b624-66e731f899d1/scratch/namyeong_signs_preview.png"
    with open(preview_path, "wb") as f:
        f.write(tex_pngs["signs"])
    print("Preview signs:", preview_path)


if __name__ == "__main__":
    build()
