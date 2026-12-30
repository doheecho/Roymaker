# 풀어 놓은 GLB의 정점을 파이썬에서 읽고 고쳐 쓰는 작은 도구
import json, struct, numpy as np
class Glb:
    TY = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def __init__(s, f): b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.J = json.loads(b[20:20 + n]); s.B = bytearray(b[28 + n:])
    def view(s, i):                                       # 고치면 바로 파일 내용이 바뀌는 배열
        a = s.J['accessors'][i]; v = s.J['bufferViews'][a['bufferView']]; t = np.dtype(s.TY[a['componentType']]); n = s.N[a['type']]; return np.ndarray((a['count'], n), t, s.B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', n * t.itemsize), t.itemsize))
    def prims(s):
        for m in s.J['meshes']:
            for p in m['primitives']: A = p['attributes']; yield m.get('name', ''), p, s.view(A['POSITION']), s.view(p['indices'])[:, 0], (s.view(A['NORMAL']) if 'NORMAL' in A else None), (s.view(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else None)
    def put(s, A, t):                                     # 새 배열을 덧붙이고 번호를 돌려준다
        A = np.ascontiguousarray(A); s.B += b'\0' * (-len(s.B) % 4); s.J['bufferViews'].append(dict(buffer=0, byteOffset=len(s.B), byteLength=A.nbytes)); s.B += A.tobytes(); s.J['accessors'].append(dict(bufferView=len(s.J['bufferViews']) - 1, componentType={'f': 5126, 'I': 5125}[A.dtype.char], count=len(A), type=t)); s.J['buffers'][0]['byteLength'] = len(s.B); return len(s.J['accessors']) - 1
    def put_prim(s, p, P, I, U=None): A = p['attributes']; A['POSITION'] = s.put(P.astype(np.float32), 'VEC3'); A['NORMAL'] = s.put(normals(P, I), 'VEC3'); p['indices'] = s.put(I.astype(np.uint32)[:, None], 'SCALAR'); [A.pop(k) for k in list(A) if k not in ('POSITION', 'NORMAL', 'TEXCOORD_0')]; A.pop('TEXCOORD_0', 0); A.update(dict(TEXCOORD_0=s.put(U.astype(np.float32), 'VEC2')) if U is not None else {})
    def save(s, f):
        for m in s.J['meshes']:
            for p in m['primitives']: a = s.J['accessors'][p['attributes']['POSITION']]; q = s.view(p['attributes']['POSITION']); a['min'], a['max'] = q.min(0).tolist(), q.max(0).tolist()
        j = json.dumps(s.J, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); B = bytes(s.B) + b'\0' * (-len(s.B) % 4);  open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B)
def comps(P, I):                                         # 자리가 같은 정점으로 이어진 조각 번호
    _, w = np.unique(np.round(P, 3), axis=0, return_inverse=True); w = w.ravel(); r = np.arange(w.max() + 1)
    T = w[I.reshape(-1, 3)]
    while True:
        m = r[T].min(1); n = r.copy(); np.minimum.at(n, T.ravel(), np.repeat(m, 3)); n = n[n]
        if (n == r).all(): break
        r = n
    return r[w]
def normals(P, I):
    T = I.reshape(-1, 3); n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); o = np.zeros((len(P), 3)); [np.add.at(o, T[:, k], n) for k in range(3)]; return (o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)).astype(np.float32)
