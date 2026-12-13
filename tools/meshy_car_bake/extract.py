# 원본 GLB → 정점/UV/면 + 텍스처 3장 저장
import pygltflib, numpy as np, sys, io
g = pygltflib.GLTF2().load(sys.argv[1]); blob = g.binary_blob()
def acc(i):
    a = g.accessors[i]; bv = g.bufferViews[a.bufferView]
    n = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}[a.type]
    dt = {5126:np.float32,5125:np.uint32,5123:np.uint16}[a.componentType]
    off = (bv.byteOffset or 0) + (a.byteOffset or 0)
    return np.frombuffer(blob, dt, a.count*n, off).reshape(a.count, n) if n>1 else np.frombuffer(blob, dt, a.count, off)
p = g.meshes[0].primitives[0]
P = acc(p.attributes.POSITION); UV = acc(p.attributes.TEXCOORD_0); I = acc(p.indices).reshape(-1,3)
print(P.shape, UV.shape, I.shape, "nodes", [(n.matrix, n.rotation, n.scale) for n in g.nodes])
np.savez("raw.npz", P=P, UV=UV, I=I)
m = g.materials[0]; pbr = m.pbrMetallicRoughness
for name, ti in [("base", pbr.baseColorTexture.index), ("mr", pbr.metallicRoughnessTexture.index), ("normal", m.normalTexture.index)]:
    img = g.images[g.textures[ti].source]; bv = g.bufferViews[img.bufferView]
    data = blob[(bv.byteOffset or 0):(bv.byteOffset or 0)+bv.byteLength]
    open(f"tex_{name}." + ("jpg" if "jpeg" in img.mimeType else "png"), "wb").write(data)
print("factors", pbr.baseColorFactor, pbr.metallicFactor, pbr.roughnessFactor)
