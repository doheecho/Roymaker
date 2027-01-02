#!/usr/bin/env python3
"""게임 사이트(Cloudflare Pages)에 올릴 폴더를 만든다. 경로는 깃허브와 같다.

  python3 tools/cloud_site/build.py 출력폴더

게임에 필요 없는 폴더(제작 도구·문서 등)는 빼고, Pages 한도(파일당 25MiB)를 넘는 파일은 건너뛰며 이름을 알린다.
.github/workflows/site-to-cloudflare.yml 이 돌린다.
"""
import json
import os
import shutil
import subprocess
import sys

LIMIT = 25 * 2**20
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIP_DIRS = ("tools/", "modeling_code/", "docs/", "backup/", "scripts/", ".")
SKIP_EXTS = (".md", ".py", ".bat")
# 404.html이 없으면 Pages는 없는 주소에도 index.html을 200으로 준다 — 그림·모델이 있는지 확인하는 코드가 속으므로 꼭 둔다
NOT_FOUND = '<!doctype html><html lang="ko"><meta charset="utf-8"><title>없는 주소</title><p>없는 주소예요. <a href="/">게임으로 가기</a></p></html>\n'
HEADERS = "/*\n  X-Robots-Tag: noindex\n"


def main():
    out = sys.argv[1]
    names = subprocess.run(["git", "-C", ROOT, "ls-files", "-z"], capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    count = total = 0
    glb_sizes = {}  # 시작 화면(title_screen.js)이 받을 용량을 미리 안다 — Pages는 HEAD 응답에 크기를 안 알려 준다
    for name in filter(None, names):
        if name.startswith(SKIP_DIRS) or name.lower().endswith(SKIP_EXTS):
            continue
        src = os.path.join(ROOT, name)
        size = os.path.getsize(src)
        if size > LIMIT:
            print(f"::warning::25MiB를 넘어 올리지 않음: {name} ({size / 1e6:.0f}MB)")
            continue
        dst = os.path.join(out, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        count, total = count + 1, total + size
        if name.lower().endswith(".glb"):
            glb_sizes[name] = size
    with open(os.path.join(out, "glb_sizes.json"), "w", encoding="utf-8") as f:
        json.dump(glb_sizes, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(out, "404.html"), "w", encoding="utf-8") as f:
        f.write(NOT_FOUND)
    with open(os.path.join(out, "_headers"), "w") as f:
        f.write(HEADERS)
    print(f"파일 {count}개, {total / 1e6:.0f}MB")


if __name__ == "__main__":
    main()
