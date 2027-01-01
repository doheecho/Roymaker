#!/usr/bin/env python3
"""최적화 전 원본 GLB를 깃허브 기록에서 모아 Cloudflare Pages용 폴더를 만든다.

깃허브에는 최적화한 GLB만 남지만, 올렸던 원본은 수정 기록에 그대로 있다.
경로는 깃허브와 같다: models/… , trains/…  (.github/workflows/originals-to-cloudflare.yml 이 돌린다)

  python3 tools/originals/collect.py 출력폴더      # 전체 기록이 있는 저장소에서 (git fetch --unshallow)
  python3 tools/originals/collect.py --list        # 파일은 만들지 않고 집계만

고르는 기준
  - 지금 파일이 최적화본이 아니면 그대로 원본이다.
  - 최적화본이면 기록에서 가장 최근의 "최적화 전" 판을 찾되, 모델의 크기·위치가 지금과 같은 것만 쓴다.
  - 기록에 원본이 없거나 크기가 달라진 모델은 올리지 않고 originals.json 의 missing 에 이유를 적는다.
  - 한 파일이 25MiB를 넘으면 Cloudflare Pages에 못 올리므로 missing 에 적는다.
"""
import collections
import json
import os
import struct
import subprocess
import sys

LIMIT = 25 * 2**20
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GIT = ["git", "-C", os.environ.get("ORIGINALS_GIT", ROOT), "-c", "core.quotepath=off"]
OPTIMIZED = {"EXT_meshopt_compression", "KHR_meshopt_compression", "KHR_texture_basisu"}
HEADERS = """/*
  Access-Control-Allow-Origin: *
  X-Robots-Tag: noindex
"""


def git(*args):
    return subprocess.run(GIT + list(args), capture_output=True, text=True, check=True).stdout


cat = subprocess.Popen(GIT + ["cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)


def read(blob):
    cat.stdin.write((blob + "\n").encode())
    cat.stdin.flush()
    size = int(cat.stdout.readline().split()[2])
    data = cat.stdout.read(size)
    cat.stdout.read(1)
    return data


memo = {}


def info(blob):
    """(크기, 최적화본인가, 경계상자) — 읽을 수 없는 파일은 (크기, None, None)"""
    if blob not in memo:
        data = read(blob)
        try:
            length = struct.unpack("<I", data[12:16])[0]
            doc = json.loads(data[20:20 + length])
            memo[blob] = (len(data), bool(OPTIMIZED & set(doc.get("extensionsUsed", []))), bbox(doc))
        except Exception:
            memo[blob] = (len(data), None, None)
    return memo[blob]


def mul(a,b): return [sum(a[k*4+r]*b[c*4+k] for k in range(4)) for c in range(4) for r in range(4)]
def loc(n):
    if 'matrix' in n: return n['matrix']
    x,y,z,w=n.get('rotation',[0,0,0,1]); s=n.get('scale',[1,1,1]); t=n.get('translation',[0,0,0])
    return [(1-2*(y*y+z*z))*s[0],2*(x*y+z*w)*s[0],2*(x*z-y*w)*s[0],0,2*(x*y-z*w)*s[1],(1-2*(x*x+z*z))*s[1],2*(y*z+x*w)*s[1],0,2*(x*z+y*w)*s[2],2*(y*z-x*w)*s[2],(1-2*(x*x+y*y))*s[2],0,t[0],t[1],t[2],1]
DIV={5120:127,5121:255,5122:32767,5123:65535}
def bbox(j):
    lo=[1e18]*3;hi=[-1e18]*3
    nodes=j.get('nodes',[])
    st=[(r,[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]) for r in j['scenes'][j.get('scene',0)].get('nodes',[])]
    while st:
        i,m=st.pop(); n=nodes[i]; m=mul(m,loc(n))
        if 'mesh' in n:
            for pr in j['meshes'][n['mesh']]['primitives']:
                a=j['accessors'][pr['attributes']['POSITION']]
                mn,mx=a['min'],a['max']
                if a.get('normalized'):
                    d=DIV[a['componentType']]; mn=[v/d for v in mn]; mx=[v/d for v in mx]
                for c in range(8):
                    v=[(mx if c>>k&1 else mn)[k] for k in range(3)]
                    for r in range(3):
                        q=m[r]*v[0]+m[4+r]*v[1]+m[8+r]*v[2]+m[12+r]
                        lo[r]=min(lo[r],q);hi[r]=max(hi[r],q)
        st+= [(c,m) for c in n.get('children',[])]
    return lo+hi


def history():
    hist = collections.defaultdict(dict)
    for extra in ([], ["-m", "--first-parent"]):
        when = ""
        for line in git("log", "HEAD", "--no-renames", "--raw", "--no-abbrev", *extra, "--format=C%cI", "--",
                        "models", "trains").splitlines():
            if line.startswith("C"):
                when = line[1:]
            elif line.startswith(":"):
                meta, path = line.split("\t", 1)
                blob = meta.split()[3]
                if path.endswith(".glb") and set(blob) != {"0"}:
                    hist[path][blob] = min(when, hist[path].get(blob, when))
    return hist


def same_box(a, b):
    if not a or not b:
        return False
    size = max(a[k + 3] - a[k] for k in range(3))
    return max(abs(x - y) for x, y in zip(a, b)) <= max(0.02 * size, 0.02)


def choose(blob, versions):
    _, optimized, box = info(blob)
    if optimized is None:
        return None, "GLB를 읽지 못함"
    if not optimized:
        return blob, ""
    reason = "깃허브 기록에 원본이 없음"
    for old in sorted(versions, key=versions.get, reverse=True):
        if info(old)[1] is False:
            if same_box(box, info(old)[2]):
                return old, ""
            reason = "기록의 원본과 지금 모델의 크기·위치가 다름"
    return None, reason


def main():
    out = None if "--list" in sys.argv else sys.argv[1]
    if git("rev-parse", "--is-shallow-repository").strip() == "true":
        raise SystemExit("전체 기록이 필요해요: git fetch --unshallow")
    hist = history()
    files, missing = {}, {}
    for line in git("ls-tree", "-r", "HEAD", "models", "trains").splitlines():
        meta, path = line.split("\t", 1)
        if not path.endswith(".glb"):
            continue
        blob, reason = choose(meta.split()[2], hist[path])
        if blob and info(blob)[0] > LIMIT:
            blob, reason = None, f"25MiB 초과({info(blob)[0] / 1e6:.0f}MB)"
        if not blob:
            missing[path] = reason
            continue
        files[path] = info(blob)[0]
        if out:
            os.makedirs(os.path.dirname(os.path.join(out, path)), exist_ok=True)
            with open(os.path.join(out, path), "wb") as f:
                f.write(read(blob))
    summary = f"원본 {len(files)}개 {sum(files.values()) / 1e6:.0f}MB, 못 올린 것 {len(missing)}개"
    print(summary)
    for reason, n in collections.Counter(missing.values()).most_common():
        print(f"  {reason}: {n}개")
    if out:
        with open(os.path.join(out, "originals.json"), "w", encoding="utf-8") as f:
            json.dump({"files": files, "missing": missing}, f, ensure_ascii=False, indent=1)
        with open(os.path.join(out, "_headers"), "w") as f:
            f.write(HEADERS)
        with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
            f.write(f'<!doctype html><html lang="ko"><meta charset="utf-8"><title>이로이 Maker 원본 GLB</title>'
                    f'<p>{summary}</p><p><a href="originals.json">목록 보기</a></p></html>')


if __name__ == "__main__":
    main()
