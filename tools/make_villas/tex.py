# 한국 필로티 빌라 12종 공용 아틀라스(1024×1024, 256px 타일 4×4) + 야간 발광 아틀라스.
# 그림 규칙은 "한국 필로티 빌라 초경량 3D 모델러" HTML의 캔버스 텍스처를 그대로 옮겼다.
#   행0: 외벽 4종(화이트 파벽돌 · 그레이 화강석 · 웜 베이지 벽돌 · 크림·차콜 투톤)
#   행1: 창(조명 유리) · 실외기 · 단색 2×2(진철·유리·로비 스테인리스·옥상 녹색) · 단색 2×2(안전띠 노랑·LED·회색·여분)
#   행2: 스타일별 포인트색 2×2 · 스타일별 필로티 석재색 2×2 · 필로티 주차장 바닥(주차선)
#   행3: 먼 거리 간이 모델용 외벽 4종(한 층 × 창 2개를 그려 넣은 면)
import random, sys
from PIL import Image, ImageDraw
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
T = 256
random.seed(20261209)
A = Image.new("RGB", (1024, 1024), (128, 128, 128))
E = Image.new("RGB", (1024, 1024), (0, 0, 0))
da, de = ImageDraw.Draw(A), ImageDraw.Draw(E)
def tile(c, r): return c * T, r * T
def clamp(v): return max(0, min(255, int(v)))

def brick(c, white, row=0):
    ox, oy = tile(c, row)
    da.rectangle([ox, oy, ox + T - 1, oy + T - 1], fill=(203, 199, 190) if white else (138, 108, 88))
    rows, cols = 16, 8
    rh, cw = T // rows, T // cols
    for r in range(rows):
        off = (r % 2) * cw // 2
        for k in range(-1, cols + 1):
            x, y = k * cw + off, r * rh
            v = (random.random() - 0.5) * 18
            col = (clamp(227 + v), clamp(224 + v), clamp(216 + v)) if white else (clamp(182 + v), clamp(137 + v * .8), clamp(107 + v * .7))
            x0, x1 = max(0, x + 1), min(T - 1, x + cw - 2)
            if x1 > x0: da.rectangle([ox + x0, oy + y + 1, ox + x1, oy + y + rh - 2], fill=col)

def stone(c, gray, row=0):
    ox, oy = tile(c, row)
    da.rectangle([ox, oy, ox + T - 1, oy + T - 1], fill=(174, 179, 186) if gray else (229, 221, 200))
    rows, cols = 8, 4
    rh, cw = T // rows, T // cols
    for r in range(rows):
        for k in range(cols):
            v = (random.random() - 0.5) * 10
            col = (clamp(180 + v), clamp(184 + v), clamp(190 + v)) if gray else (clamp(232 + v), clamp(224 + v), clamp(205 + v))
            da.rectangle([ox + k * cw + 1, oy + r * rh + 1, ox + k * cw + cw - 2, oy + r * rh + rh - 2], fill=col)
    for _ in range(1600):
        x, y = random.randrange(T), random.randrange(T)
        p = A.getpixel((ox + x, oy + y))
        d = 22 if random.random() > .5 else -18
        A.putpixel((ox + x, oy + y), tuple(clamp(q + d) for q in p))

brick(0, True); stone(1, True); brick(2, False); stone(3, False)
brick(0, True, 3); stone(1, True, 3); brick(2, False, 3); stone(3, False, 3)
# 행3: 간이 모델 외벽 — 한 층(2.85m) × 6.5m 면에 창 2개 + 난간 + 가끔 실외기
for c in range(4):
    ox, oy = tile(c, 3)
    for k in range(2):
        wx0, wx1 = ox + 22 + k * 124, ox + 22 + k * 124 + 90
        wy0, wy1 = oy + 60, oy + 200
        da.rectangle([wx0 - 6, wy0 - 6, wx1 + 6, wy1 + 6], fill=(34, 39, 46))
        for y in range(wy0, wy1):
            t = (y - wy0) / (wy1 - wy0)
            col = (clamp(90 - 50 * t), clamp(126 - 64 * t), clamp(148 - 70 * t))
            da.line([wx0, y, wx1, y], fill=col)
        da.rectangle([(wx0 + wx1) // 2 - 3, wy0, (wx0 + wx1) // 2 + 3, wy1], fill=(30, 36, 44))
        da.rectangle([wx0 - 8, wy1 - 50, wx1 + 8, wy1 - 44], fill=(34, 39, 46))
        for x in range(wx0, wx1 + 1, 30):
            da.rectangle([x - 2, wy1 - 50, x + 2, wy1 + 4], fill=(34, 39, 46))
        if random.random() < 0.6:
            de.rectangle([wx0 + 4, wy0 + 4, wx1 - 4, wy1 - 4], fill=random.choice([(255, 214, 140), (255, 232, 180), (240, 236, 220)]))
            de.rectangle([(wx0 + wx1) // 2 - 4, wy0, (wx0 + wx1) // 2 + 4, wy1], fill=(0, 0, 0))
        if random.random() < 0.4:
            ax = wx1 - 40
            da.rectangle([ax, wy1 - 40, ax + 36, wy1 - 8], fill=(216, 220, 224))
            da.ellipse([ax + 4, wy1 - 36, ax + 26, wy1 - 12], fill=(60, 66, 74))

# 창: 진철 테두리 + 반사 유리 그라데이션 + 커튼 줄 + 가운데 미서기 문틀
ox, oy = tile(0, 1)
da.rectangle([ox, oy, ox + T - 1, oy + T - 1], fill=(34, 39, 46))
for y in range(10, T - 10):
    t = (y - 10) / (T - 20)
    a, b = ((90, 126, 148), (53, 82, 100)) if t < .55 else ((53, 82, 100), (36, 58, 71))
    tt = t / .55 if t < .55 else (t - .55) / .45
    col = tuple(clamp(a[i] + (b[i] - a[i]) * tt) for i in range(3))
    da.line([ox + 10, oy + y, ox + T - 11, oy + y], fill=col)
for x in range(10, T - 10, 24):
    for y in range(10, T - 10):
        p = A.getpixel((ox + x, oy + y)); A.paste(tuple(clamp(q + 20) for q in p), (ox + x, oy + y, ox + min(x + 10, T - 10), oy + y + 1))
da.rectangle([ox + 124, oy, ox + 131, oy + T - 1], fill=(30, 36, 44))
for y in range(14, T - 14):
    t = (y - 14) / (T - 28)
    col = (clamp(255 - 43 * t), clamp(223 - 69 * t), clamp(163 - 81 * t))
    de.line([ox + 14, oy + y, ox + T - 15, oy + y], fill=col)
de.rectangle([ox + 120, oy, ox + 135, oy + T - 1], fill=(0, 0, 0))

# 실외기
ox, oy = tile(1, 1)
da.rectangle([ox, oy, ox + T - 1, oy + T - 1], fill=(216, 220, 224))
da.ellipse([ox + 24, oy + 56, ox + 168, oy + 200], fill=(44, 51, 59))
for r in range(18, 70, 16):
    da.ellipse([ox + 96 - r, oy + 128 - r, ox + 96 + r, oy + 128 + r], outline=(148, 163, 184), width=4)
for y in range(40, 220, 16):
    da.rectangle([ox + 188, oy + y, ox + 236, oy + y + 6], fill=(148, 163, 184))

def sw(c, r, cells, emis=None):
    ox, oy = tile(c, r)
    for i, col in enumerate(cells):
        x, y = ox + (i % 2) * 128, oy + (i // 2) * 128
        da.rectangle([x, y, x + 127, y + 127], fill=col)
        if emis and emis[i]: de.rectangle([x, y, x + 127, y + 127], fill=emis[i])
def hx(h): return ((h >> 16) & 255, (h >> 8) & 255, h & 255)
sw(2, 1, [hx(0x22272e), hx(0x3f6f78), hx(0xd0d7de), hx(0x3a6e4c)])
sw(3, 1, [hx(0xfacc15), hx(0xf3f1e8), hx(0x8a8f96), hx(0x6b7078)], [None, (255, 245, 214), None, None])
sw(0, 2, [hx(0x32373e), hx(0x565d68), hx(0x3b3532), hx(0x2f353d)])  # 포인트색: 스타일 순서
sw(1, 2, [hx(0x9ca1a6), hx(0x868c94), hx(0x9c9288), hx(0x4b515a)])  # 필로티 석재색

# 필로티 주차장 바닥: 콘크리트 + 흰 주차선 4칸(타일 = 바닥 슬래브 위면 전체)
ox, oy = tile(2, 2)
da.rectangle([ox, oy, ox + T - 1, oy + T - 1], fill=(120, 124, 128))
for _ in range(2500):
    x, y = random.randrange(T), random.randrange(T)
    p = A.getpixel((ox + x, oy + y)); d = random.choice((-10, 8))
    A.putpixel((ox + x, oy + y), tuple(clamp(q + d) for q in p))
# 바닥 x: -6.5..6.5 → u 0..1, z: -4.75(뒤)..4.75(앞) → v 0..1 (v=0이 뒤)
for i in range(4):
    sx = -0.3 + i * 2.15
    u = int((sx + 6.5) / 13 * T)
    v0, v1 = int((0.8 - 2.4 + 4.75) / 9.5 * T), int((0.8 + 2.4 + 4.75) / 9.5 * T)
    da.rectangle([ox + u - 1, oy + v0, ox + u + 1, oy + v1], fill=(226, 228, 230))

A.save(f"{OUT}/villa_atlas.jpg", quality=86)
E.save(f"{OUT}/villa_emissive.jpg", quality=80)
print("ok")
