import numpy as np, pygltflib, io, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1], sys.argv[2]
# 4번째: 차 길이(m, 기본 4.64) · 5번째: 원본의 앞 방향("-x" 기본, "+x") · 6번째: 모델 이름(기본 KoreanCar_K3)
length = float(sys.argv[4]) if len(sys.argv) > 4 else 4.64
front = sys.argv[5] if len(sys.argv) > 5 else "-x"
NAME = sys.argv[6] if len(sys.argv) > 6 else "KoreanCar_K3"
d = np.load(src)
V = d["V"]; VN = d["VN"]; uv = d["UV"].astype(np.float32); idx = d["F"].reshape(-1).astype(np.uint32)
# 앞 = -X인 원본을 앞 = +Z로(Y축 +90도): x' = z, z' = -x  (앞 = +X면 반대로 x' = -z, z' = x)
if front == "+x":
    V = np.stack([-V[:, 2], V[:, 1], V[:, 0]], 1); VN = np.stack([-VN[:, 2], VN[:, 1], VN[:, 0]], 1)
else:
    V = np.stack([V[:, 2], V[:, 1], -V[:, 0]], 1); VN = np.stack([VN[:, 2], VN[:, 1], -VN[:, 0]], 1)
bb0, bb1 = V.min(0), V.max(0)
s = length / (bb1[2] - bb0[2])
pos = ((V - [(bb0[0] + bb1[0]) / 2, bb0[1], (bb0[2] + bb1[2]) / 2]) * s).astype(np.float32)
normals = VN.astype(np.float32)
print("verts", len(pos), "tris", len(idx) // 3, "size", (pos.max(0) - pos.min(0)).round(3))
# 텍스처: 밑색(1024, 알파 = 도색 마스크) · 금속/거칠기(512)
tag = sys.argv[3]
b = np.asarray(Image.open(f"bake_base_{tag}.png").convert("RGB")).astype(np.float32) / 255
mx, mn = b.max(2), b.min(2)
lum = b @ np.array([0.299, 0.587, 0.114])
sat = (mx - mn) / (mx + 1e-6)
# 흰 차체 = 밝고 색이 거의 없는 곳 → 1(게임에서 차 색으로 칠한다), 유리·타이어·램프·그릴 → 0(원래 색)
mask = np.clip((lum - 0.70) / 0.10, 0, 1) * np.clip((0.12 - sat) / 0.06, 0, 1)  # 은색 휠·크롬(더 어둡다)은 빼고 흰 차체만
mimg = Image.fromarray((mask * 255).astype(np.uint8))
from PIL import ImageFilter
mimg = mimg.filter(ImageFilter.MedianFilter(3))
# 알파 0인 픽셀은 WebP가 색을 버려서(유리·바퀴가 깨진다) 최소 8로 둔다 — 게임 셰이더는 0.05(=13) 아래를 "칠 안 함"으로 본다
mimg = mimg.point(lambda v: 8 + v * 247 // 255)
rgba = Image.fromarray((b * 255).astype(np.uint8)).convert("RGBA"); rgba.putalpha(mimg)
mimg.save("mask_preview.png")
def png(img):
    bio = io.BytesIO(); img.save(bio, "PNG"); return bio.getvalue()
imgs = [png(rgba), png(Image.open(f"bake_mr_{tag}.png").convert("RGB"))]
# GLB 쓰기
chunks, views = [], []
def add(data, target=None):
    off = sum(len(c) for c in chunks)
    chunks.append(data + b"\0" * ((4 - len(data) % 4) % 4))
    views.append(pygltflib.BufferView(buffer=0, byteOffset=off, byteLength=len(data), target=target))
    return len(views) - 1
bp = add(pos.tobytes(), 34962); bn = add(normals.tobytes(), 34962); bu = add(uv.tobytes(), 34962); bi = add(idx.tobytes(), 34963)
bimg = [add(d) for d in imgs]
A = pygltflib.Accessor
g = pygltflib.GLTF2(
    scene=0, scenes=[pygltflib.Scene(nodes=[0])],
    nodes=[pygltflib.Node(name=NAME, mesh=0)],
    meshes=[pygltflib.Mesh(name=NAME, primitives=[pygltflib.Primitive(attributes=pygltflib.Attributes(POSITION=0, NORMAL=1, TEXCOORD_0=2), indices=3, material=0)])],
    accessors=[A(bufferView=bp, componentType=5126, count=len(pos), type="VEC3", min=pos.min(0).tolist(), max=pos.max(0).tolist()),
               A(bufferView=bn, componentType=5126, count=len(pos), type="VEC3"),
               A(bufferView=bu, componentType=5126, count=len(pos), type="VEC2"),
               A(bufferView=bi, componentType=5125, count=len(idx), type="SCALAR")],
    images=[pygltflib.Image(bufferView=bimg[0], mimeType="image/png"), pygltflib.Image(bufferView=bimg[1], mimeType="image/png")],
    samplers=[pygltflib.Sampler(magFilter=9729, minFilter=9987)],
    textures=[pygltflib.Texture(source=0, sampler=0), pygltflib.Texture(source=1, sampler=0)],
    materials=[pygltflib.Material(name=f"{NAME}_PaintMaskMat", alphaMode="OPAQUE", doubleSided=True,
        pbrMetallicRoughness=pygltflib.PbrMetallicRoughness(baseColorTexture=pygltflib.TextureInfo(index=0), metallicRoughnessTexture=pygltflib.TextureInfo(index=1), metallicFactor=1.0, roughnessFactor=1.0))],
    buffers=[pygltflib.Buffer(byteLength=sum(len(c) for c in chunks))],
    bufferViews=views,
)
g.set_binary_blob(b"".join(chunks)); g.save_binary(out)
print("wrote", out)
