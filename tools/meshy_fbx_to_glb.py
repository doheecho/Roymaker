#!/usr/bin/env python3
"""Meshy에서 받은 캐릭터 zip(FBX + PNG 텍스처)을 게임이 쓰는 GLB로 바꾼다.

Meshy는 FBX와 큰 PNG(베이스컬러·노멀·러프니스·메탈릭)를 따로 주는데, 게임은 GLB만
읽는다. 게다가 캐릭터마다 40개 동작이 60fps로 들어 있어서 그대로 쓰면 한 명에 수십 MB다.

이 스크립트는 Blender를 불러 FBX를 읽고 GLB로 내보낸다. 동작을 뺄지(--no-anim)
남길지 고를 수 있다 — 뼈대가 모두 같은 믹사모 리그라 동작은 한 캐릭터 것만 있으면
나머지가 공유해 쓸 수 있기 때문이다(옷만 갈아입는 이로이 변장들이 특히 그렇다).

사용법:
  python tools/meshy_fbx_to_glb.py <zip경로> <출력.glb> [--no-anim] [--keep 걷기,달리기]

변환 뒤에는 optimize_glb.py를 돌려 텍스처를 webp로 줄이는 것까지 해야 한다.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

BLENDER = os.environ.get("BLENDER_EXE", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")

# Blender 안에서 돌 스크립트 — FBX를 읽고 glTF(GLB)로 내보낸다.
BLENDER_SCRIPT = r'''
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:]
fbx_path, out_path, mode, keep = argv[0], argv[1], argv[2], argv[3]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx_path, automatic_bone_orientation=True)

# 동작 정리: mode=none이면 전부 지우고, keep 목록이 있으면 그것만 남긴다
acts = list(bpy.data.actions)
if mode == "none":
    for a in acts:
        bpy.data.actions.remove(a)
elif mode == "keep" and keep:
    want = [k.strip().lower() for k in keep.split(",") if k.strip()]
    for a in acts:
        if not any(w in a.name.lower() for w in want):
            bpy.data.actions.remove(a)

# Blender의 FBX 임포트는 동작 이름을 "Armature|Walking"처럼 만든다. 게임 코드는 "Walking"으로
# 찾으므로 앞의 "리그이름|"을 떼어낸다(이름이 맞아야 다른 캐릭터와 동작을 공유할 수 있다).
for a in bpy.data.actions:
    if "|" in a.name:
        a.name = a.name.split("|")[-1]

print("ACTIONS_LEFT:", len(bpy.data.actions))
for a in bpy.data.actions:
    print("  CLIP:", a.name)

bpy.ops.export_scene.gltf(
    filepath=out_path,
    export_format="GLB",
    export_animations=(mode != "none"),
    export_animation_mode="ACTIONS",
    export_apply=False,
    export_skins=True,
    export_morph=False,
    export_yup=True,
)
print("EXPORT_DONE")
'''


def find_fbx(folder):
    for root, _dirs, files in os.walk(folder):
        for f in files:
            if f.lower().endswith(".fbx"):
                return os.path.join(root, f)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("zip_path")
    ap.add_argument("out_glb")
    ap.add_argument("--no-anim", action="store_true", help="동작을 전부 빼고 메시만 내보낸다")
    ap.add_argument("--keep", default="", help="이 이름이 들어간 동작만 남긴다(쉼표로 구분)")
    args = ap.parse_args()

    if not os.path.exists(BLENDER):
        print(f"[오류] Blender를 못 찾았다: {BLENDER}\n  BLENDER_EXE 환경변수로 경로를 지정해라.")
        return 1

    tmp = tempfile.mkdtemp(prefix="meshy_")
    try:
        with zipfile.ZipFile(args.zip_path) as z:
            z.extractall(tmp)
        fbx = find_fbx(tmp)
        if not fbx:
            print("[오류] zip 안에서 .fbx를 못 찾았다")
            return 1
        print(f"[1/2] FBX 찾음: {os.path.basename(fbx)} ({os.path.getsize(fbx)/1048576:.1f}MB)")

        mode = "none" if args.no_anim else ("keep" if args.keep else "all")
        script = os.path.join(tmp, "_conv.py")
        with open(script, "w", encoding="utf-8") as f:
            f.write(BLENDER_SCRIPT)

        os.makedirs(os.path.dirname(os.path.abspath(args.out_glb)) or ".", exist_ok=True)
        cmd = [BLENDER, "--background", "--factory-startup", "--python", script, "--",
               fbx, os.path.abspath(args.out_glb), mode, args.keep]
        print(f"[2/2] Blender로 변환 중 (동작: {mode}{' · ' + args.keep if args.keep else ''}) …")
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out = (r.stdout or "") + (r.stderr or "")
        for line in out.splitlines():
            if line.startswith(("ACTIONS_LEFT:", "  CLIP:", "EXPORT_DONE")):
                print("   " + line)
        if not os.path.exists(args.out_glb):
            print("[오류] 변환 실패 — Blender 출력 마지막 부분:")
            print("\n".join(out.splitlines()[-25:]))
            return 1
        mb = os.path.getsize(args.out_glb) / 1048576
        print(f"[완료] {args.out_glb} = {mb:.2f}MB")
        print("   이어서 'python optimize_glb.py %s' 로 텍스처까지 줄이면 된다." % args.out_glb)
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
