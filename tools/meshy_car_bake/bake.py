# 줄인 형상(geo_*.npz)에 새 UV를 펴고, 원본 고해상도 모델의 색·금속/거칠기를 그대로 옮겨 굽는다
import numpy as np, xatlas, sys, time, glob
from PIL import Image
from scipy.spatial import cKDTree
Image.MAX_IMAGE_PIXELS = None
tgt, RES = sys.argv[1], 1024
t = time.time()
g = np.load(f"geo_{tgt}.npz"); V = g["V"]; F = g["F"]
def vnormals(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    n = np.zeros_like(V); [np.add.at(n, F[:, k], fn) for k in range(3)]
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
NL = vnormals(V, F)
atlas = xatlas.Atlas(); atlas.add_mesh(V.astype(np.float32), F.astype(np.uint32))
po = xatlas.PackOptions(); po.resolution = RES; po.padding = 4; po.bilinear = True; po.bruteForce = False
co = xatlas.ChartOptions()
atlas.generate(co, po)
vmap, idx, uvs = atlas[0]
print("atlas", len(vmap), "verts", round(time.time() - t), "s", flush=True)
# 텍셀마다 표면 위 위치·법선
px = uvs * RES
pos_list, nrm_list, pix_list = [], [], []
for f in idx:
    a, b, c = px[f]
    x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int) - 1
    x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int) + 1
    xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1, RES)), np.arange(max(y0, 0), min(y1, RES)))
    q = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
    d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
    if abs(d) < 1e-12: continue
    l1 = ((b[1] - c[1]) * (q[:, 0] - c[0]) + (c[0] - b[0]) * (q[:, 1] - c[1])) / d
    l2 = ((c[1] - a[1]) * (q[:, 0] - c[0]) + (a[0] - c[0]) * (q[:, 1] - c[1])) / d
    l3 = 1 - l1 - l2
    ok = (l1 >= -0.02) & (l2 >= -0.02) & (l3 >= -0.02)
    if not ok.any(): continue
    L = np.stack([l1[ok], l2[ok], l3[ok]], 1)
    vi = vmap[f]
    pos_list.append(L @ V[vi]); nrm_list.append(L @ NL[vi]); pix_list.append(q[ok].astype(int))
POS = np.concatenate(pos_list); NRM = np.concatenate(nrm_list); PIX = np.concatenate(pix_list)
NRM /= np.linalg.norm(NRM, axis=1, keepdims=True) + 1e-12
print("texels", len(POS), round(time.time() - t), "s", flush=True)
# 원본(고해상도) — 텍셀마다 바깥에서 법선 반대로 광선을 쏴서 맞은 원본 면의 UV를 쓴다(표준 굽기 방식)
import trimesh
from trimesh.ray.ray_pyembree import RayMeshIntersector
r = np.load("raw.npz"); HP = r["P"].astype(np.float64); HUV = r["UV"].astype(np.float64); HI = r["I"].astype(np.int64)
hm = trimesh.Trimesh(HP, HI, process=False)
rmi = RayMeshIntersector(hm)
D = float(sys.argv[2]) if len(sys.argv) > 2 else 0.02  # 원본 단위(차 길이 1.9) — 0.02 ≈ 5cm
SUV = np.full((len(POS), 2), np.nan)
def cast(orig, dirs, maxd):
    tri, ray, loc = rmi.intersects_id(orig, dirs, multiple_hits=False, return_locations=True)
    d = np.linalg.norm(loc - orig[ray], axis=1)
    ok = d <= maxd
    return tri[ok], ray[ok], loc[ok], d[ok]
todo = np.arange(len(POS))
for orig, dirs, maxd in [(POS + NRM * D, -NRM, 2 * D), (POS, NRM, D), (POS + NRM * 4 * D, -NRM, 8 * D)]:
    if not len(todo): break
    tri, ray, loc, _ = cast(orig[todo], dirs[todo], maxd)
    ids = todo[ray]
    bc = trimesh.triangles.points_to_barycentric(HP[HI[tri]], loc)
    SUV[ids] = np.einsum("nk,nkd->nd", bc, HUV[HI[tri]])
    todo = np.where(np.isnan(SUV[:, 0]))[0]
    print("hit pass, left", len(todo), round(time.time() - t), "s", flush=True)
if len(todo):
    _, nb = cKDTree(HP).query(POS[todo], k=1, workers=-1); SUV[todo] = HUV[nb]
print("matched", round(time.time() - t), "s", flush=True)
def sample(img, uv):
    a = np.asarray(img).astype(np.float32); H, W = a.shape[:2]
    x = np.clip(uv[:, 0] * W - 0.5, 0, W - 1.001); y = np.clip(uv[:, 1] * H - 0.5, 0, H - 1.001)
    x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return (a[y0, x0] * (1 - fx) * (1 - fy) + a[y0, x0 + 1] * fx * (1 - fy) + a[y0 + 1, x0] * (1 - fx) * fy + a[y0 + 1, x0 + 1] * fx * fy)
def bake(img, ch):
    out = np.zeros((RES, RES, ch), np.float32); w = np.zeros((RES, RES), np.float32)
    s = sample(img, SUV)
    np.add.at(out, (PIX[:, 1], PIX[:, 0]), s); np.add.at(w, (PIX[:, 1], PIX[:, 0]), 1)
    filled = w > 0; out[filled] /= w[filled][:, None]
    # 빈 텍셀은 옆에서 번져 채운다(가장자리 실밥 방지)
    for _ in range(16):
        if filled.all(): break
        acc = np.zeros_like(out); cnt = np.zeros((RES, RES), np.float32)
        for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            sh = np.roll(np.roll(out * filled[..., None], dy, 0), dx, 1); sf = np.roll(np.roll(filled, dy, 0), dx, 1)
            acc += sh; cnt += sf
        new = (~filled) & (cnt > 0)
        out[new] = acc[new] / cnt[new][:, None]; filled |= new
    return out
base = bake(Image.open(glob.glob("tex_base.*")[0]).convert("RGB"), 3)  # 원본이 jpg든 png든
mr = bake(Image.open(glob.glob("tex_mr.*")[0]).convert("RGB"), 3)
Image.fromarray(base.clip(0, 255).astype(np.uint8)).save(f"bake_base_{tgt}.png")
Image.fromarray(mr.clip(0, 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f"bake_mr_{tgt}.png")
np.savez(f"baked_{tgt}.npz", V=V[vmap], F=idx, UV=uvs, VN=NL[vmap])
print("done", round(time.time() - t), "s")
