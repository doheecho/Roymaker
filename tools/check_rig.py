#!/usr/bin/env python3
"""GLB 두 개(이상)의 뼈대가 같은지 비교한다.

뼈 이름이 같으면 한 캐릭터의 동작(AnimationClip)을 다른 캐릭터에 그대로 재생할 수 있다
(three.js는 뼈 "이름"으로 트랙을 붙이기 때문). 캐릭터마다 동작 40개를 굽지 않고
한 벌만 만들어 공유하려면 이게 맞아야 한다.

사용법: python tools/check_rig.py models/walk.glb models/새캐릭터.glb [...]
"""
import json
import struct
import sys


def parse(path):
    with open(path, "rb") as f:
        b = f.read()
    if struct.unpack_from("<I", b, 0)[0] != 0x46546C67:
        raise ValueError("GLB가 아니다")
    off, js = 12, None
    while off < len(b):
        ln, ty = struct.unpack_from("<II", b, off)
        if ty == 0x4E4F534A:
            js = json.loads(b[off + 8:off + 8 + ln].decode("utf-8"))
            break
        off += 8 + ln
    return js, len(b)


def rig(path):
    js, size = parse(path)
    names = [n.get("name") for n in js.get("nodes", [])]
    joints = []
    for sk in js.get("skins", []):
        joints += [names[i] for i in sk.get("joints", [])]
    anims = [a.get("name") for a in js.get("animations", [])]
    verts = tris = 0
    acc = js.get("accessors", [])
    for m in js.get("meshes", []):
        for p in m.get("primitives", []):
            pi = p.get("attributes", {}).get("POSITION")
            if pi is not None:
                verts += acc[pi].get("count", 0)
            if p.get("indices") is not None:
                tris += acc[p["indices"]].get("count", 0) // 3
    return {"path": path, "MB": size / 1048576, "joints": joints, "anims": anims,
            "verts": verts, "tris": tris, "mats": len(js.get("materials", []))}


def main():
    paths = sys.argv[1:]
    if len(paths) < 1:
        print(__doc__)
        return 1
    infos = [rig(p) for p in paths]
    base = infos[0]
    print(f"기준: {base['path']}")
    print(f"  {base['MB']:.2f}MB  /  정점 {base['verts']:,}  /  삼각형 {base['tris']:,}  /  뼈 {len(base['joints'])}  /  재질 {base['mats']}  /  동작 {len(base['anims'])}")
    ok_all = True
    for info in infos[1:]:
        # three.js는 뼈 "이름"으로 트랙을 붙인다 - 순서는 상관없으니 집합으로 비교한다
        missing = [j for j in base["joints"] if j not in set(info["joints"])]
        same = not missing
        print(f"\n{info['path']}")
        print(f"  {info['MB']:.2f}MB  /  정점 {info['verts']:,}  /  삼각형 {info['tris']:,}  /  뼈 {len(info['joints'])}  /  재질 {info['mats']}  /  동작 {len(info['anims'])}")
        print(f"  뼈 이름 / 순서 동일: {'예 (동작 공유 가능)' if same else '아니오'}")
        if not same:
            ok_all = False
            if missing:
                print(f"  기준에 있는데 여기 없는 뼈 {len(missing)}개: {', '.join(missing[:8])}")
            extra = [j for j in info["joints"] if j not in set(base["joints"])]
            if extra:
                print(f"  여기에만 있는 뼈 {len(extra)}개: {', '.join(extra[:8])}")
    print("\n결론:", "전부 같은 뼈대 - 동작 한 벌을 모두가 공유할 수 있다." if ok_all else "뼈대가 다른 모델이 있다 - 그 모델은 자기 동작이 필요하다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
