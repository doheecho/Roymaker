# 위성사진(core.webp) → 토지 이용 마스크 img/landuse_core.png (1024×1024, 칸 하나 = 위성 4px ≈ raw 7.6m)
#   0   = 그 밖(아파트 단지·도로·강·공터 등 — 자동 채움 안 함)
#   120 = 저층 주택가(빌라·다가구·단독·근생이 촘촘한 곳)
#   240 = 숲·녹지(산, 공원 숲, 단지 안 나무)
# 판별(24px 창 평균): 저층가 = 그림자 적음(넓은 창에서도) + 녹지 적음 + 잔무늬(작은 지붕들) 많음 + 밝음.
#   아파트 단지는 긴 그림자 때문에 넓은 창 그림자 비율이 높아 빠지고, 산은 어두운 녹색이라 숲이 된다.
# 사용법: python3 classify.py <작업폴더(core.webp, core_fit.json)> <저장소 img 폴더>
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
S, OUT = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(f"{S}/core.webp").convert("RGB")).astype(np.float32)
fit = json.load(open(f"{S}/core_fit.json"))
R, G, B = im[..., 0], im[..., 1], im[..., 2]
lum = 0.299 * R + 0.587 * G + 0.114 * B
CELL = 4
q = lambda a: a[CELL // 2::CELL, CELL // 2::CELL]
W = 24
darkp = (lum < 48).astype(np.float32)
dark, darkL = q(nd.uniform_filter(darkp, W)), q(nd.uniform_filter(darkp, 72))
vegp = ((lum < 80) & (G - R > 17) & (B - R < 13) & (lum > 25)).astype(np.float32)
veg = q(nd.uniform_filter(vegp, W))
fine = q(nd.uniform_filter(np.abs(lum - nd.uniform_filter(lum, 3)), W))
ml = q(nd.uniform_filter(lum, W))
low = (dark < 0.12) & (darkL < 0.11) & (veg < 0.22) & (fine > 2.6) & (ml > 58)
low = nd.binary_opening(low, iterations=1)
low = nd.binary_closing(low, iterations=2)
low = nd.binary_opening(low, iterations=1)
forest = (veg >= 0.5) & (fine > 0.5)
forest = nd.binary_opening(forest, iterations=1)
out = np.zeros(low.shape, np.uint8)
out[forest] = 240
out[low] = 120
Image.fromarray(out, "L").save(f"{OUT}/landuse_core.png", optimize=True)
meta = {
    "note": "landuse_core.png 칸(col,row) = floor((cu·[x,z,1]) / cell), floor((cv·[x,z,1]) / cell), x·z = raw 좌표. 값 120 저층 주택가, 240 숲",
    "cell": CELL, "size": list(out.shape[::-1]), "cu": fit["cu"], "cv": fit["cv"],
}
json.dump(meta, open(f"{OUT}/landuse_core.json", "w"), ensure_ascii=False, indent=1)
print("lowrise", round(float(low.mean()), 3), "forest", round(float(forest.mean()), 3))
