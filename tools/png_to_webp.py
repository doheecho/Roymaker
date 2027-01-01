#!/usr/bin/env python3
"""저장소의 PNG 그림을 WebP로 바꾼다 (크기·투명 배경은 그대로, 파일만 작아짐).

사용법:
  python3 tools/png_to_webp.py          # 저장소 안의 PNG를 모두 WebP로 바꾸고 PNG는 지운다
  python3 tools/png_to_webp.py --dry    # 얼마나 줄어드는지만 본다

필요한 것: pip install pillow
그림 코드는 .webp를 먼저 찾고 없으면 .png를 찾는다(옷·이로이 사진·캐릭터). 새 PNG를 올린 뒤 이 도구를 돌리면 된다.
"""
import io
import subprocess
import sys
from pathlib import Path

from PIL import Image, UnidentifiedImageError

ROOT = Path(__file__).resolve().parent.parent
QUALITY = 90
# PNG로 두는 것: 앱 아이콘(아이폰 홈 화면·설치 아이콘이 PNG를 요구), 색이 곧 자료인 땅 마스크(도구들이 읽고 쓴다)
KEEP = {
    "icon-128x128.png", "icon-192x192.png", "icon-512x512.png", "playground/icon-512x512.png",
    "img/landuse_seoul.png", "img/landuse_core.png", "img/ground/gyeongbok.png",
}


def main():
    dry = "--dry" in sys.argv
    names = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                           capture_output=True, check=True).stdout.decode("utf-8").split("\0")
    before = after = count = 0
    for name in names:
        if not name.lower().endswith(".png") or name in KEEP or name.startswith("tools/"):
            continue
        src = ROOT / name
        if not src.exists():
            continue
        dst = src.with_suffix(".webp")
        if dst.exists():
            print(f"건너뜀(같은 이름의 webp가 이미 있음): {name}")
            continue
        try:
            im = Image.open(src)
        except UnidentifiedImageError:
            print(f"건너뜀(그림 파일이 아님): {name}")
            continue
        with im:
            im = im.convert("RGBA" if "A" in im.getbands() or "transparency" in im.info else "RGB")
            buf = io.BytesIO()
            im.save(buf, "WEBP", quality=QUALITY, alpha_quality=100, method=6)
            size = im.size
        with Image.open(io.BytesIO(buf.getvalue())) as check:
            if check.size != size:
                raise SystemExit(f"크기가 달라짐: {name}")
        old = src.stat().st_size
        if len(buf.getvalue()) >= old:
            print(f"건너뜀(안 줄어듦): {name}")
            continue
        before, after, count = before + old, after + len(buf.getvalue()), count + 1
        if not dry:
            dst.write_bytes(buf.getvalue())
            src.unlink()
    print(f"{count}장: {before / 1e6:.1f}MB → {after / 1e6:.1f}MB")


if __name__ == "__main__":
    main()
