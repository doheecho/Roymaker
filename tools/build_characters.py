#!/usr/bin/env python3
"""model_meshy의 캐릭터 zip을 전부 게임용 GLB로 굽는다.

규칙(2026-12-12 사장님 지시):
  - roy1 / roy2 = 동작 표준. 이 둘만 동작을 가지고 있고(각 20개), RISE 유니폼(기본 옷)이다.
  - 나머지 옷·엄마·행인 = 동작 0개. 뼈대가 같은 믹사모 리그라 roy의 동작을 그대로 재생한다.
    (그래서 "엄마가 로이와 같은 포즈로 춤추기"도 같은 클립을 틀어 주면 끝난다.)
  - 옷 모델이 없는 코디는 게임에서 RISE 유니폼으로 대체한다.

단계: zip → (Blender) GLB → optimize_glb.py(텍스처 webp·중복제거) → 메시 단순화

사용법:
  python tools/build_characters.py              # 전부
  python tools/build_characters.py roy1 mom     # 고른 것만
  python tools/build_characters.py --ratio 0.12 # 메시를 덜 줄이고 싶을 때
"""
import argparse
import os
import subprocess
import sys

SRC = r"C:\조도희\이로이Maker\model_meshy"
OUT = "models"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# 이름 → (zip 이름, 동작 포함 여부, 결과 파일명)
CHARACTERS = [
    # 동작 표준 — 이 둘만 동작을 들고 있다
    ("roy1", "3d_roy1", True, "char_roy_rise1.glb"),
    ("roy2", "3d_roy2", True, "char_roy_rise2.glb"),
    # 2026-12-13 추가 동작 묶음 — 모델은 roy1과 같은 RISE 유니폼이고 동작만 다르다.
    # animations.csv의 "묶음" 번호 n이 char_roy_rise{n}.glb를 가리키므로 파일 이름을 지키는 게 중요하다.
    ("roy3", "3d_roy_rise3", True, "char_roy_rise3.glb"),
    ("roy4", "3d_roy_rise4", True, "char_roy_rise4.glb"),
    ("roy5", "3d_roy_rise5", True, "char_roy_rise5.glb"),
    # 이로이 옷 변장 — 동작 없음
    ("white", "3d_roy_white", False, "char_roy_white.glb"),
    ("mell", "3d_roy_mell", False, "char_roy_mell.glb"),
    ("gray", "3d_roy_gray", False, "char_roy_gray.glb"),
    ("nike", "3d_roy_nike", False, "char_roy_nike.glb"),
    ("newjeans1", "3d_roy_newjeans1", False, "char_roy_newjeans1.glb"),
    ("newjeans2", "3d_roy_newjeans2", False, "char_roy_newjeans2.glb"),
    ("gentleman", "3d_roy_gentleman", False, "char_roy_gentleman.glb"),
    ("secret1", "3d_roy_secret1", False, "char_roy_secret1.glb"),
    ("brucelee", "3d_roy_brucelee", False, "char_roy_brucelee.glb"),
    ("police", "3d_roy_police", False, "char_roy_police.glb"),
    ("soccer", "3d_roy_soccer", False, "char_roy_soccer.glb"),
    ("taekwon1", "3d_roy_taekwon1", False, "char_roy_taekwon1.glb"),
    ("taekwon2", "3d_roy_taekwon2", False, "char_roy_taekwon2.glb"),
    # 가족 — 동작 없음(로이 동작 공유)
    ("mom", "3d_mom", False, "char_mom.glb"),
    ("dad", "3d_dad", False, "char_dad.glb"),
    # 길 가는 사람들 / 친구들 — 동작 없음(걷기만 쓰면 된다)
    ("gf1", "3d_gf1", False, "char_gf1.glb"),
    ("gf2", "3d_gf2", False, "char_gf2.glb"),
    ("gf3", "3d_gf3", False, "char_gf3.glb"),
    ("bf1", "3d_bf1", False, "char_bf1.glb"),
    ("bf2", "3d_bf2", False, "char_bf2.glb"),
    ("bf3", "3d_bf3", False, "char_bf3.glb"),
    ("bf4", "3d_bf4", False, "char_bf4.glb"),
    ("gf0", "3d_gf0", False, "char_gf0.glb"),
    ("man1", "3d_man1_50s", False, "char_man1.glb"), # 일반 어른 남성(zip 이름이 3d_man1 → 3d_man1_50s로 바뀌었다)
    # 2026-12-13 추가분 — 어른 행인·아기. glb 이름은 받은 zip 이름을 그대로 따른다(어느 zip에서 나왔는지 바로 보이게).
    ("babyman", "3d_babyman", False, "char_babyman.glb"),
    ("karina", "3d_karina", False, "char_karina.glb"),
    ("man", "3d_man", False, "char_man.glb"),
    ("man2", "3d_man2_gentleman", False, "char_man2_gentleman.glb"),
    ("woman1", "3d_woman3_newjeans", False, "char_woman1_newjeans.glb"),
    ("woman2", "3d_woman2_40s", False, "char_woman2_50s.glb"),
    ("woman3", "3d_woman4_dongtan", False, "char_woman3_dongtan.glb"),
    ("woman5glasses", "3d_woman5_glasses", False, "char_woman5_glasses.glb"),
    ("woman5sh", "3d_woman5_sh", False, "char_woman5_sh.glb"),
    # 3d_man3_univ.zip은 3d_man.zip과 fbx가 바이트까지 같아서(md5 동일) 넣지 않는다 — char_man.glb 하나로 쓴다.
]


def run(cmd, cwd=ROOT, shell=False):
    # Windows에서 npx는 .cmd라 shell 없이는 실행되지 않는다
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", shell=shell)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("only", nargs="*", help="고를 캐릭터 이름(비우면 전부)")
    ap.add_argument("--ratio", type=float, default=0.08, help="메시 단순화 비율(작을수록 가벼움)")
    ap.add_argument("--skip-existing", action="store_true", help="이미 만들어진 건 건너뛴다")
    args = ap.parse_args()

    todo = [c for c in CHARACTERS if not args.only or c[0] in args.only]
    if not todo:
        print("해당하는 캐릭터가 없다. 이름:", ", ".join(c[0] for c in CHARACTERS))
        return 1

    print(f"총 {len(todo)}개 변환 (단순화 비율 {args.ratio})")
    results = []
    for i, (name, zipname, keep_anim, outname) in enumerate(todo, 1):
        zip_path = os.path.join(SRC, zipname + ".zip")
        out_path = os.path.join(ROOT, OUT, outname)
        print(f"\n[{i}/{len(todo)}] {name}  ({'동작 포함' if keep_anim else '동작 없음'})")
        if not os.path.exists(zip_path):
            print(f"   [건너뜀] zip 없음: {zip_path}")
            results.append((name, None, "zip 없음"))
            continue
        if args.skip_existing and os.path.exists(out_path):
            print("   [건너뜀] 이미 있음")
            results.append((name, os.path.getsize(out_path) / 1048576, "기존"))
            continue

        raw = os.path.join(ROOT, f"_raw_{name}.glb")
        cmd = [sys.executable, os.path.join("tools", "meshy_fbx_to_glb.py"), zip_path, raw]
        if not keep_anim:
            cmd.append("--no-anim")
        code, out = run(cmd)
        if not os.path.exists(raw):
            print("   [실패] 변환 안 됨")
            print("   " + "\n   ".join(out.splitlines()[-6:]))
            results.append((name, None, "변환 실패"))
            continue
        print(f"   변환됨 {os.path.getsize(raw)/1048576:.1f}MB")

        # 텍스처 webp·중복 제거
        code, out = run([sys.executable, "optimize_glb.py", raw, "--force"])
        print(f"   최적화 {os.path.getsize(raw)/1048576:.2f}MB")

        # 메시 단순화
        code, out = run(f'npx --yes @gltf-transform/cli simplify "{raw}" "{out_path}" '
                        f'--ratio {args.ratio} --error 0.001', shell=True)
        if not os.path.exists(out_path):
            # 단순화가 실패하면 최적화본이라도 쓴다
            os.replace(raw, out_path)
            print("   [주의] 단순화 실패 - 최적화본을 그대로 썼다")
        else:
            os.remove(raw)
        mb = os.path.getsize(out_path) / 1048576
        print(f"   => {OUT}/{outname}  {mb:.2f}MB")
        results.append((name, mb, "완료"))

    print("\n" + "=" * 52)
    total = 0
    for name, mb, note in results:
        if mb:
            total += mb
            print(f"  {name:12s} {mb:6.2f}MB  {note}")
        else:
            print(f"  {name:12s}    --     {note}")
    print(f"  {'합계':12s} {total:6.2f}MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
