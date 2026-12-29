#!/usr/bin/env python3
"""
busstops.csv(39개 노선) 기반 도로망 보정·구축 및 버스정류장 자동 배치 도구
- 서울 BMS 노선 경로(bms_cache.json) + OSM 도로 중심선(seoul_roads.geojsonseq) + 네이버 일반지도(img/editor_naver/map_*.webp) 기준
- 기존 수작업·인프라 도로(금호·왕십리·종로·용산·한강/중랑천/청계천 다리·고속화도로·램프 등)는 100% 보존
- 99a391c(build_gangbuk_roads.py)에서 생성된 어긋난 외곽 직선 도로만 선별 제거 후 네이버 일반지도 기준 도로로 교체
- OSM 편도 분리 복선(oneway=yes 쌍)은 하천(청계천 등)이 사이에 없는 한 단일 왕복 중심선으로 병합
- busstops.csv의 모든 지도 범위 내 정류장(stopId)을 진행 방향 우측 도로 가장자리(+2.5m, 도로 정면 방향)에 자동 배치

사용법:
  python3 tools/build_bus_network.py --preview   # 검증 오버레이 + 통계 출력 (map_data.js 미수정)
  python3 tools/build_bus_network.py --apply     # map_data.js 적용 (실행 전 backup/에 원본 자동 백업)
"""

import collections
import json
import math
import os
import re
import shutil
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MAP_DATA = os.path.join(REPO, "map_data.js")
BUSSTOPS_CSV = os.path.join(REPO, "busstops.csv")
RIVER_DATA = os.path.join(REPO, "river_data.js")
SCR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/c1cca6e0-a5dc-4c6d-9fb7-5523cc2f9003/scratch"
BMS_CACHE = os.path.join(SCR, "bms_cache.json")
OSM_GEOJSON = os.path.join(SCR, "seoul_roads.geojsonseq")

# ── 네이버 일반지도(map_wide.webp / map_west.webp / map_core.webp) 보정 좌표 변환 ──
SCALE, OFFX, OFFZ = 1.2367, 227.09, -302.86
R_EARTH = 6378137.0
WM_OX, WM_OY = 14140452.565, 4516947.625
# naver_mosaic_layout.json shift_px 보정(전국 4개 방면 실측 검증 <3~10m)
NAVER_DX, NAVER_DZ = 4.0, -23.0

BUS_STOP_EDGE_OFFSET = 2.5
BUS_STOP_MODEL = "models/asset_버스정류장.glb"


def latlng_to_raw(lat, lon):
    mx = R_EARTH * math.radians(lon)
    my = R_EARTH * math.log(math.tan(math.pi / 4.0 + math.radians(lat) / 2.0))
    return (mx - WM_OX) * SCALE + OFFX + NAVER_DX, -(my - WM_OY) * SCALE + OFFZ + NAVER_DZ


def fmt_num(v):
    r = round(float(v), 1)
    if abs(r - round(r)) < 1e-6:
        return str(int(round(r)))
    return f"{r:.1f}"


def seg_dist_pt(px, pz, ax, az, bx, bz):
    dx, dz = bx - ax, bz - az
    l2 = dx * dx + dz * dz
    if l2 < 1e-9:
        return math.hypot(px - ax, pz - az), 0.0, ax, az
    t = max(0.0, min(1.0, ((px - ax) * dx + (pz - az) * dz) / l2))
    qx, qz = ax + t * dx, az + t * dz
    return math.hypot(px - qx, pz - qz), t, qx, qz


def seg_intersect(a, b, c, d, eps=1e-4):
    """Proper/touching intersection between segments AB and CD. Returns (t_ab, t_cd, x, z) or None."""
    ax, az = a; bx, bz = b; cx, cz = c; dx, dz = d
    if max(ax, bx) < min(cx, dx) - eps or max(cx, dx) < min(ax, bx) - eps:
        return None
    if max(az, bz) < min(cz, dz) - eps or max(cz, dz) < min(az, bz) - eps:
        return None
    r_x, r_z = bx - ax, bz - az
    s_x, s_z = dx - cx, dz - cz
    denom = r_x * s_z - r_z * s_x
    if abs(denom) < 1e-8:
        return None
    qpx, qpz = cx - ax, cz - az
    t = (qpx * s_z - qpz * s_x) / denom
    u = (qpx * r_z - qpz * r_x) / denom
    if -eps <= t <= 1.0 + eps and -eps <= u <= 1.0 + eps:
        t = max(0.0, min(1.0, t))
        u = max(0.0, min(1.0, u))
        return t, u, ax + t * r_x, az + t * r_z
    return None


def douglas_peucker(pts, tol):
    if len(pts) <= 2:
        return list(pts)
    ax, az = pts[0]
    bx, bz = pts[-1]
    best_d = -1.0
    best_i = -1
    for i in range(1, len(pts) - 1):
        d, _, _, _ = seg_dist_pt(pts[i][0], pts[i][1], ax, az, bx, bz)
        if d > best_d:
            best_d = d
            best_i = i
    if best_d > tol:
        left = douglas_peucker(pts[:best_i + 1], tol)
        right = douglas_peucker(pts[best_i:], tol)
        return left[:-1] + right
    return [pts[0], pts[-1]]


def load_naver_bounds():
    idx = json.load(open(os.path.join(REPO, "img/editor_naver/index.json"), encoding="utf-8"))
    x0 = min(L["minX"] * SCALE + OFFX for L in idx["layers"]["map"]) + 160
    x1 = max((L["minX"] + L["width"]) * SCALE + OFFX for L in idx["layers"]["map"]) - 160
    z0 = min(L["minZ"] * SCALE + OFFZ for L in idx["layers"]["map"]) + 160
    z1 = max((L["minZ"] + L["depth"]) * SCALE + OFFZ for L in idx["layers"]["map"]) - 160
    return x0, x1, z0, z1


def load_water_polygons():
    """Load water ('k':'w') polygons from river_data.js as [(bbox, [(x,z),...])] with spatial grid."""
    src = open(RIVER_DATA, encoding="utf-8").read()
    polys = []
    for m in re.finditer(r'\{[^\n]*"k":"w"[^\n]*\}', src):
        try:
            obj = json.loads(m.group(0))
        except Exception:
            continue
        p = obj.get("p", [])
        if len(p) < 9:
            continue
        pts = [(p[i], p[i + 1]) for i in range(0, len(p) - 2, 3)]
        xs = [q[0] for q in pts]; zs = [q[1] for q in pts]
        polys.append(((min(xs), max(xs), min(zs), max(zs)), pts, obj.get("n", "")))
    grid = collections.defaultdict(list)
    CELL = 400.0
    for idx, (bb, _, _) in enumerate(polys):
        for gx in range(int(math.floor(bb[0] / CELL)), int(math.floor(bb[1] / CELL)) + 1):
            for gz in range(int(math.floor(bb[2] / CELL)), int(math.floor(bb[3] / CELL)) + 1):
                grid[(gx, gz)].append(idx)
    return polys, grid, CELL


def point_in_poly(x, z, pts):
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, zi = pts[i]; xj, zj = pts[j]
        if ((zi > z) != (zj > z)) and (x < (xj - xi) * (z - zi) / (zj - zi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def in_water(x, z, water_data):
    polys, grid, cell = water_data
    for idx in grid.get((int(math.floor(x / cell)), int(math.floor(z / cell))), ()):
        bb, pts, name = polys[idx]
        if bb[0] <= x <= bb[1] and bb[2] <= z <= bb[3]:
            if point_in_poly(x, z, pts):
                return name or "water"
    return None


def parse_existing_roads(txt):
    i0 = txt.index("export const ROAD_SEGMENTS = [")
    i1 = txt.index("\n];", i0)
    roads = []
    for line in txt[i0:i1].splitlines():
        s = line.strip()
        if not s.startswith("{"):
            continue
        am = re.search(r"\ba:\s*\[\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\]", s)
        bm = re.search(r"\bb:\s*\[\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\]", s)
        if not (am and bm):
            continue
        a = (float(am.group(1)), float(am.group(2)))
        b = (float(bm.group(1)), float(bm.group(2)))
        cm = re.search(r"\bcurve:\s*\[\s*(-?[\d.]+)\s*,\s*(-?[\d.]+)\s*\]", s)
        curve = (float(cm.group(1)), float(cm.group(2))) if cm else None
        wm = re.search(r"\bwidth:\s*([\d.]+)", s)
        w = float(wm.group(1)) if wm else 10.0
        km = re.search(r'\bkind:\s*"([^"]+)"', s)
        kind = km.group(1) if km else "car"
        om = re.search(r"\boneway:\s*(-?1)\b", s)
        oneway = int(om.group(1)) if om else 0
        lm = re.search(r"\blanes:\s*(\d+)", s)
        lanes = int(lm.group(1)) if lm else 0
        swm = re.search(r"\bsidewalk:\s*([\d.]+)", s)
        sw = float(swm.group(1)) if swm else 0.0
        bridge = bool(re.search(r"\bbridge:\s*true", s))
        elev = bool(re.search(r"\belev[AB]:\s*[1-9]", s)) or bool(re.search(r"\bnoPier:\s*true", s))
        ramp = bool(re.search(r"\bramp:\s*true", s))
        town_gate = bool(re.search(r"\btownGate:\s*true", s))
        # Build polyline for curved roads
        if curve:
            pts = []
            for k in range(13):
                t = k / 12.0; u = 1.0 - t
                pts.append((u*u*a[0] + 2*u*t*curve[0] + t*t*b[0], u*u*a[1] + 2*u*t*curve[1] + t*t*b[1]))
        else:
            pts = [a, b]
        roads.append({
            "idx": len(roads), "a": a, "b": b, "curve": curve, "pts": pts,
            "width": w, "kind": kind, "oneway": oneway, "lanes": lanes, "sidewalk": sw,
            "bridge": bridge, "elev": elev, "ramp": ramp, "townGate": town_gate,
            "raw": line,
        })
    return roads


def parse_existing_places(txt):
    i0 = txt.index("export const PLACES = [")
    i1 = txt.index("\n];", i0)
    places = []
    max_id = 0
    for line in txt[i0:i1].splitlines():
        s = line.strip()
        if not s.startswith("{"):
            continue
        idm = re.search(r"\bid:\s*(\d+)", s)
        pid = int(idm.group(1)) if idm else 0
        if pid > max_id:
            max_id = pid
        tm = re.search(r'\btype:\s*"([^"]*)"', s)
        xm = re.search(r"\bx:\s*(-?[\d.]+)", s)
        zm = re.search(r"\bz:\s*(-?[\d.]+)", s)
        sm = re.search(r'\bstopId:\s*"?(\d+)"?', s)
        rm = re.search(r"\brotationDeg:\s*(-?[\d.]+)", s)
        places.append({
            "id": pid,
            "type": tm.group(1) if tm else "",
            "x": float(xm.group(1)) if xm else 0.0,
            "z": float(zm.group(1)) if zm else 0.0,
            "stopId": sm.group(1).zfill(5) if sm else "",
            "rotationDeg": float(rm.group(1)) if rm else 0.0,
            "raw": line,
        })
    return places, max_id


def parse_busstops_csv():
    raw = open(BUSSTOPS_CSV, "rb").read().decode("utf-8-sig")
    stops = {}
    routes = collections.defaultdict(list)
    seen = set()
    for l in raw.splitlines()[1:]:
        if not l.strip():
            continue
        c = l.split("\t" if "\t" in l else ",")
        if len(c) < 3:
            continue
        bno = c[0].strip()
        sname = c[1].strip()
        sid = c[2].strip().zfill(5) if c[2].strip().isdigit() else c[2].strip()
        prev_s = c[3].strip().zfill(5) if len(c) > 3 and c[3].strip().isdigit() else (c[3].strip() if len(c) > 3 else "")
        next_s = c[4].strip().zfill(5) if len(c) > 4 and c[4].strip().isdigit() else (c[4].strip() if len(c) > 4 else "")
        if sid not in stops:
            stops[sid] = {"name": sname, "routes": []}
        if bno not in stops[sid]["routes"]:
            stops[sid]["routes"].append(bno)
        tk = (bno, sid, prev_s, next_s)
        if tk not in seen:
            seen.add(tk)
            if not routes[bno] or routes[bno][-1] != sid:
                routes[bno].append(sid)
    return stops, routes


def find_gangbuk_car_indices(head_roads):
    """Identify ground car segments in HEAD that originated from commit 99a391c (build_gangbuk_roads.py)."""
    def seg_key(r):
        p1 = (round(r["a"][0]), round(r["a"][1]))
        p2 = (round(r["b"][0]), round(r["b"][1]))
        return (p1, p2) if p1 <= p2 else (p2, p1)

    r_before = parse_existing_roads(subprocess.check_output(["git", "show", "99a391c~1:map_data.js"], cwd=REPO).decode("utf-8"))
    r_after = parse_existing_roads(subprocess.check_output(["git", "show", "99a391c:map_data.js"], cwd=REPO).decode("utf-8"))
    bkeys = set(seg_key(r) for r in r_before)
    gb_car = [r for r in r_after if seg_key(r) not in bkeys and r["kind"] == "car" and not r["elev"] and not r["bridge"]]

    def on_seg(p, a, b, tol=3.5):
        dx, dz = b[0] - a[0], b[1] - a[1]
        l2 = dx * dx + dz * dz
        if l2 < 1e-6:
            return False
        t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / l2
        if t < -0.02 or t > 1.02:
            return False
        return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dz)) <= tol

    gb_idx = set()
    for r in head_roads:
        if r["kind"] != "car" or r["bridge"] or r["elev"] or r["ramp"] or r["curve"]:
            continue
        for g in gb_car:
            if on_seg(r["a"], g["a"], g["b"]) and on_seg(r["b"], g["a"], g["b"]):
                gb_idx.add(r["idx"])
                break
    return gb_idx


def osm_way_lanes_width(hw, lanes_tag, is_oneway):
    l = 0
    if lanes_tag:
        m = re.search(r"\d+", str(lanes_tag))
        if m:
            l = int(m.group(0))
    if l <= 0:
        if is_oneway:
            l = {"motorway": 3, "trunk": 3, "primary": 3, "secondary": 2, "tertiary": 2}.get(hw, 1)
        else:
            l = {"motorway": 6, "trunk": 6, "primary": 6, "secondary": 4, "tertiary": 4}.get(hw, 2)
    if not is_oneway:
        l = max(2, l + (l % 2))
        l = min(10, l)
        width_map = {2: 13, 4: 19, 6: 26, 8: 34, 10: 40}
        return l, width_map.get(l, 19)
    else:
        l = max(1, min(5, l))
        width_map = {1: 8, 2: 11, 3: 15, 4: 19, 5: 23}
        return l, width_map.get(l, 11)


def build_spatial_grid(segs, cell=80.0):
    """segs: list of objects having 'a','b' or 'pts'. Returns grid dict."""
    grid = collections.defaultdict(list)
    for idx, s in enumerate(segs):
        pts = s["pts"] if "pts" in s else [s["a"], s["b"]]
        xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
        for gx in range(int(math.floor(min(xs) / cell)), int(math.floor(max(xs) / cell)) + 1):
            for gz in range(int(math.floor(min(zs) / cell)), int(math.floor(max(zs) / cell)) + 1):
                grid[(gx, gz)].append(idx)
    return grid, cell


EXPRESSWAY_KEYWORDS = (
    "내부순환", "북부간선", "동부간선", "강변북로", "올림픽대로",
    "경부고속", "인천국제공항고속", "자유로", "강남순환", "서부간선", "수도권제1순환",
)
LINK_HW = ("motorway", "motorway_link", "trunk_link", "primary_link", "secondary_link", "tertiary_link")


def load_osm_ways_for_buses(bms_cache, bounds):
    """
    Load Seoul OSM roads and extract ONLY the exact contiguous sub-polylines traversed by
    the 39 BMS bus routes (eliminating dead-end spurs, highway slip-lanes, and overhead viaducts).
    """
    x0, x1, z0, z1 = bounds
    # Expand road clipping box by 140m so stops near the map edge still have full road geometry
    rx0, rx1, rz0, rz1 = x0 - 140.0, x1 + 140.0, z0 - 140.0, z1 + 140.0

    # 1. Build BMS route trace segments & spatial grid
    bms_segs = []  # (ax, az, bx, bz, ux, uz)
    bms_pts_grid = collections.defaultdict(list)
    BCELL = 60.0
    for bno, data in bms_cache.items():
        pts = []
        for p in data["path"]:
            rx, rz = latlng_to_raw(float(p["gpsY"]), float(p["gpsX"]))
            if rx0 <= rx <= rx1 and rz0 <= rz <= rz1:
                if not pts or math.hypot(rx - pts[-1][0], rz - pts[-1][1]) >= 4.0:
                    pts.append((rx, rz))
            else:
                if len(pts) >= 2:
                    for i in range(len(pts) - 1):
                        ax, az = pts[i]; bx, bz = pts[i + 1]
                        L = math.hypot(bx - ax, bz - az)
                        if L < 2.0 or L > 400.0:
                            continue
                        bms_segs.append((ax, az, bx, bz, (bx - ax) / L, (bz - az) / L))
                pts = []
        if len(pts) >= 2:
            for i in range(len(pts) - 1):
                ax, az = pts[i]; bx, bz = pts[i + 1]
                L = math.hypot(bx - ax, bz - az)
                if L < 2.0 or L > 400.0:
                    continue
                bms_segs.append((ax, az, bx, bz, (bx - ax) / L, (bz - az) / L))

    for idx, (ax, az, bx, bz, ux, uz) in enumerate(bms_segs):
        for gx in range(int(math.floor(min(ax, bx) / BCELL)), int(math.floor(max(ax, bx) / BCELL)) + 1):
            for gz in range(int(math.floor(min(az, bz) / BCELL)), int(math.floor(max(az, bz) / BCELL)) + 1):
                bms_pts_grid[(gx, gz)].append(idx)

    # Build BMS stop grid so short terminal/apartment spurs right at a stop are kept
    stop_pts = []
    for bno, data in bms_cache.items():
        for st in data["stations"]:
            if not st.get("gpsX"):
                continue
            rx, rz = latlng_to_raw(float(st["gpsY"]), float(st["gpsX"]))
            if x0 <= rx <= x1 and z0 <= rz <= z1:
                stop_pts.append((rx, rz))
    stop_grid = collections.defaultdict(list)
    for idx, (rx, rz) in enumerate(stop_pts):
        stop_grid[(int(math.floor(rx / BCELL)), int(math.floor(rz / BCELL)))].append(idx)

    # 2. Stream OSM ways, convert to Naver raw coords, clip strictly to bus-traversed runs
    matched_ways = []
    all_osm_arterials = []
    with open(OSM_GEOJSON, encoding="utf-8") as f:
        for line in f:
            line = line.strip().lstrip("\x1e")
            if not line:
                continue
            obj = json.loads(line)
            geom = obj.get("geometry", {})
            if geom.get("type") != "LineString":
                continue
            props = obj.get("properties", {})
            hw = props.get("highway", "")
            coords = geom["coordinates"]
            if len(coords) < 2:
                continue
            pts = [latlng_to_raw(c[1], c[0]) for c in coords]
            xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
            if max(xs) < rx0 or min(xs) > rx1 or max(zs) < rz0 or min(zs) > rz1:
                continue

            name = props.get("name") or props.get("name:ko") or ""
            if hw in ("primary", "secondary", "tertiary", "trunk"):
                all_osm_arterials.append({"pts": pts, "hw": hw})

            # Skip urban expressways/viaducts (already in map_data.js or overhead above bus streets)
            if any(k in name for k in EXPRESSWAY_KEYWORDS):
                continue
            # Skip highway slip-lanes / motorway ramps (game intersections are direct junctions)
            if hw in LINK_HW:
                continue
            # Skip dedicated busway duplicates or private/parking service alleys
            if hw == "busway":
                continue
            if hw == "service" and props.get("service") in ("parking_aisle", "driveway", "alley", "emergency_access"):
                continue

            is_bridge = str(props.get("bridge", "")).lower() not in ("", "no", "false")
            is_tunnel = str(props.get("tunnel", "")).lower() not in ("", "no", "false")
            layer = 0
            try:
                layer = int(str(props.get("layer", "0")).split(";")[0])
            except Exception:
                layer = 0
            # Skip elevated trunk viaducts without a surface arterial name (e.g. unnamed Naebu/Bukbu ramps)
            if hw == "trunk" and (is_bridge or layer >= 1) and not name:
                continue

            tol = 13.0 if hw == "service" else 21.0
            ow_raw = str(props.get("oneway", "")).lower()
            is_oneway = ow_raw in ("yes", "1", "true")
            is_rev = ow_raw == "-1"
            if is_rev:
                pts.reverse()
                is_oneway = True

            n_edges = len(pts) - 1
            edge_hit = [False] * n_edges
            edge_lens = [0.0] * n_edges
            edge_dirs = [[False, False] for _ in range(n_edges)]

            for i in range(n_edges):
                ax, az = pts[i]; bx, bz = pts[i + 1]
                # Skip edges completely outside map bounds
                if max(ax, bx) < rx0 or min(ax, bx) > rx1 or max(az, bz) < rz0 or min(az, bz) > rz1:
                    continue
                L = math.hypot(bx - ax, bz - az)
                edge_lens[i] = L
                if L < 0.5:
                    continue
                ux, uz = (bx - ax) / L, (bz - az) / L
                # Test 1..3 sample points along long edges so 200m edges don't miss a trace
                n_samp = max(1, min(5, int(math.ceil(L / 45.0))))
                for si_k in range(n_samp):
                    frac = (si_k + 0.5) / n_samp
                    mx, mz = ax + (bx - ax) * frac, az + (bz - az) * frac
                    gx, gz = int(math.floor(mx / BCELL)), int(math.floor(mz / BCELL))
                    found = False
                    for dx_g in (-1, 0, 1):
                        for dz_g in (-1, 0, 1):
                            for bi in bms_pts_grid.get((gx + dx_g, gz + dz_g), ()):
                                bax, baz, bbx, bbz, bux, buz = bms_segs[bi]
                                dot = ux * bux + uz * buz
                                if abs(dot) < 0.74:
                                    continue
                                if is_oneway and dot < 0.74:
                                    continue
                                d, _, _, _ = seg_dist_pt(mx, mz, bax, baz, bbx, bbz)
                                if d <= tol:
                                    edge_hit[i] = True
                                    if dot > 0:
                                        edge_dirs[i][0] = True
                                    else:
                                        edge_dirs[i][1] = True
                                    found = True
                                    break
                            if found:
                                break
                        if found:
                            break
                    if found:
                        break
                # Also keep short residential/service edges right next to a BMS bus stop (<=22m)
                if not edge_hit[i] and hw in ("residential", "service", "unclassified", "living_street"):
                    mx, mz = (ax + bx) * 0.5, (az + bz) * 0.5
                    gx, gz = int(math.floor(mx / BCELL)), int(math.floor(mz / BCELL))
                    for dx_g in (-1, 0, 1):
                        for dz_g in (-1, 0, 1):
                            for spi in stop_grid.get((gx + dx_g, gz + dz_g), ()):
                                spx, spz = stop_pts[spi]
                                d, _, _, _ = seg_dist_pt(spx, spz, ax, az, bx, bz)
                                if d <= 22.0:
                                    edge_hit[i] = True
                                    break
                            if edge_hit[i]:
                                break
                        if edge_hit[i]:
                            break

            if not any(edge_hit):
                continue

            # Bridge tiny 1-edge gaps between two hit edges (e.g. intersection box or sharp turn)
            dilated = list(edge_hit)
            for i in range(1, n_edges - 1):
                if not dilated[i] and edge_hit[i - 1] and edge_hit[i + 1] and edge_lens[i] <= 45.0:
                    dilated[i] = True
            # Extend each hit run by 1 short edge (<=35m) at each end so junctions weld cleanly
            for i in range(n_edges):
                if not dilated[i] and edge_lens[i] <= 35.0:
                    if (i > 0 and edge_hit[i - 1]) or (i + 1 < n_edges and edge_hit[i + 1]):
                        dilated[i] = True

            # Extract contiguous True runs as clean sub-polylines!
            lanes, width = osm_way_lanes_width(hw, props.get("lanes"), is_oneway)
            if hw == "service":
                lanes, width = max(2, lanes), max(10, width)
            i = 0
            while i < n_edges:
                if not dilated[i]:
                    i += 1
                    continue
                j = i
                run_len = 0.0
                d0 = False; d1 = False
                while j < n_edges and dilated[j]:
                    run_len += edge_lens[j]
                    d0 = d0 or edge_dirs[j][0]
                    d1 = d1 or edge_dirs[j][1]
                    j += 1
                if run_len >= 2.0:
                    sub = pts[i:j + 1]
                    matched_ways.append({
                        "pts": sub,
                        "hw": hw,
                        "name": name,
                        "oneway": 1 if is_oneway else 0,
                        "lanes": lanes,
                        "width": width,
                        "bridge": is_bridge,
                        "tunnel": is_tunnel,
                        "both_dirs": d0 and d1,
                    })
                i = j

    matched_ways = stitch_osm_ways(matched_ways)
    print(f"Matched {len(matched_ways)} stitched OSM bus-corridor polylines (arterial index: {len(all_osm_arterials)})")
    return matched_ways, all_osm_arterials


def stitch_osm_ways(ways):
    """
    Merge fragmented OSM sub-polylines that share an endpoint within 2.5m and have compatible
    direction / oneway / road class, eliminating 5-15m crosswalk/intersection gaps before simplification.
    """
    if not ways:
        return []
    # Index endpoints by 4m spatial cells
    CELL = 4.0
    alive = [True] * len(ways)
    ep_grid = collections.defaultdict(list)  # (gx,gz) -> [(wi, 0_or_1)]

    def add_eps(wi):
        pts = ways[wi]["pts"]
        for end_idx, p in ((0, pts[0]), (1, pts[-1])):
            ep_grid[(int(math.floor(p[0] / CELL)), int(math.floor(p[1] / CELL)))].append((wi, end_idx))

    for wi in range(len(ways)):
        add_eps(wi)

    def end_tan(pts, end_idx):
        if end_idx == 0:
            dx, dz = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        else:
            dx, dz = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        L = math.hypot(dx, dz) or 1.0
        return dx / L, dz / L

    for wi in range(len(ways)):
        if not alive[wi]:
            continue
        merged_any = True
        while merged_any:
            merged_any = False
            w = ways[wi]
            for end_idx in (1, 0):
                p = w["pts"][-1] if end_idx == 1 else w["pts"][0]
                t_w = end_tan(w["pts"], end_idx)
                gx, gz = int(math.floor(p[0] / CELL)), int(math.floor(p[1] / CELL))
                best = None
                for dgx in (-1, 0, 1):
                    for dgz in (-1, 0, 1):
                        for oi, o_end in ep_grid.get((gx + dgx, gz + dgz), ()):
                            if oi == wi or not alive[oi]:
                                continue
                            ow = ways[oi]
                            if ow["oneway"] != w["oneway"] or ow["bridge"] != w["bridge"]:
                                continue
                            # For oneway, tail(1) must connect to head(0) only
                            if w["oneway"] == 1 and end_idx == o_end:
                                continue
                            op = ow["pts"][-1] if o_end == 1 else ow["pts"][0]
                            d = math.hypot(p[0] - op[0], p[1] - op[1])
                            if d > 2.5:
                                continue
                            t_o = end_tan(ow["pts"], o_end)
                            # Compute continuation alignment dot
                            if end_idx == 1 and o_end == 0:
                                dot = t_w[0] * t_o[0] + t_w[1] * t_o[1]
                            elif end_idx == 0 and o_end == 1:
                                dot = t_o[0] * t_w[0] + t_o[1] * t_w[1]
                            elif end_idx == 1 and o_end == 1:
                                dot = -(t_w[0] * t_o[0] + t_w[1] * t_o[1])
                            else:
                                dot = -(t_w[0] * t_o[0] + t_w[1] * t_o[1])
                            if dot < 0.55:
                                continue
                            same_name = 1 if (w["name"] and w["name"] == ow["name"]) else 0
                            same_w = 1 if abs(w["width"] - ow["width"]) <= 4 else 0
                            score = same_name * 2.0 + same_w * 0.5 + dot
                            if not best or score > best[0]:
                                best = (score, oi, o_end)
                if best:
                    _, oi, o_end = best
                    ow = ways[oi]
                    opts = list(ow["pts"])
                    if end_idx == 1:
                        if o_end == 1:
                            opts.reverse()
                        w["pts"] = w["pts"] + opts[1:]
                    else:
                        if o_end == 0:
                            opts.reverse()
                        w["pts"] = opts[:-1] + w["pts"]
                    w["width"] = max(w["width"], ow["width"])
                    w["lanes"] = max(w["lanes"], ow["lanes"])
                    w["both_dirs"] = w["both_dirs"] or ow["both_dirs"]
                    if not w["name"] and ow["name"]:
                        w["name"] = ow["name"]
                    alive[oi] = False
                    add_eps(wi)
                    merged_any = True
                    break

    out = []
    for wi, w in enumerate(ways):
        if not alive[wi]:
            continue
        pts = w["pts"]
        total_l = sum(math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]) for k in range(len(pts) - 1))
        if total_l >= 8.0:
            out.append(w)
    return out


def collapse_dual_carriageways(ways, water_data):
    """
    Collapse OSM opposing oneway=yes dual-carriageway pairs (4..48m apart, not separated by river water)
    into a single two-way centerline with combined lanes and width.
    """
    ow_edges = []  # (way_idx, ax, az, bx, bz, ux, uz, name, hw, lanes)
    for wi, w in enumerate(ways):
        if w["oneway"] != 1:
            continue
        pts = w["pts"]
        for i in range(len(pts) - 1):
            ax, az = pts[i]; bx, bz = pts[i + 1]
            L = math.hypot(bx - ax, bz - az)
            if L < 1.5:
                continue
            ow_edges.append((wi, ax, az, bx, bz, (bx - ax) / L, (bz - az) / L, w["name"], w["hw"], w["lanes"]))

    CELL = 55.0
    grid = collections.defaultdict(list)
    for ei, (_, ax, az, bx, bz, *_) in enumerate(ow_edges):
        for gx in range(int(math.floor(min(ax, bx) / CELL)), int(math.floor(max(ax, bx) / CELL)) + 1):
            for gz in range(int(math.floor(min(az, bz) / CELL)), int(math.floor(max(az, bz) / CELL)) + 1):
                grid[(gx, gz)].append(ei)

    collapsed_count = 0
    out_ways = []
    for wi, w in enumerate(ways):
        if w["oneway"] != 1:
            out_ways.append(w)
            continue
        pts = w["pts"]
        name = w["name"]
        hw = w["hw"]
        shifted_pts = []
        opp_hits = 0
        opp_lanes_sum = 0
        for vi, (px, pz) in enumerate(pts):
            p_prev = pts[max(0, vi - 1)]
            p_next = pts[min(len(pts) - 1, vi + 1)]
            dx, dz = p_next[0] - p_prev[0], p_next[1] - p_prev[1]
            L = math.hypot(dx, dz) or 1.0
            ux, uz = dx / L, dz / L
            lx, lz = uz, -ux
            gx, gz = int(math.floor(px / CELL)), int(math.floor(pz / CELL))
            best_d = 48.0
            best_mid = None
            best_lanes = 0
            for dgx in (-1, 0, 1):
                for dgz in (-1, 0, 1):
                    for ei in grid.get((gx + dgx, gz + dgz), ()):
                        owi, eax, eaz, ebx, ebz, eux, euz, ename, ehw, elanes = ow_edges[ei]
                        if owi == wi:
                            continue
                        dot = ux * eux + uz * euz
                        if dot > -0.78:
                            continue
                        d, _, qx, qz = seg_dist_pt(px, pz, eax, eaz, ebx, ebz)
                        if not (3.5 <= d < best_d):
                            continue
                        if name and ename and name != ename and (d > 34.0 or dot > -0.88):
                            continue
                        side_l = (qx - px) * lx + (qz - pz) * lz
                        if side_l < 2.0:
                            continue
                        mx, mz = (px + qx) * 0.5, (pz + qz) * 0.5
                        if in_water(mx, mz, water_data):
                            continue
                        best_d = d
                        best_mid = (mx, mz)
                        best_lanes = elanes
            if best_mid is not None:
                shifted_pts.append(best_mid)
                opp_hits += 1
                opp_lanes_sum += best_lanes
            else:
                shifted_pts.append((px, pz))

        if opp_hits >= max(1, int(len(pts) * 0.40)):
            collapsed_count += 1
            avg_opp = max(1, round(opp_lanes_sum / opp_hits))
            comb_lanes = min(10, w["lanes"] + avg_opp)
            comb_lanes = max(2, comb_lanes + (comb_lanes % 2))
            _, comb_w = osm_way_lanes_width(hw, str(comb_lanes), False)
            nw = dict(w)
            nw["pts"] = shifted_pts
            nw["oneway"] = 0
            nw["lanes"] = comb_lanes
            nw["width"] = comb_w
            nw["collapsed"] = True
            out_ways.append(nw)
        else:
            nw = dict(w)
            if w["both_dirs"]:
                nw["oneway"] = 0
                nw["lanes"], nw["width"] = osm_way_lanes_width(hw, str(max(2, w["lanes"])), False)
            out_ways.append(nw)

    print(f"Collapsed {collapsed_count} dual-carriageway oneway ways onto shared medians.")
    return out_ways


def dedup_and_clip_against_existing(osm_ways, retained_roads, water_data):
    """
    Break OSM ways into elementary segments, drop segments already covered by retained existing roads
    (ground roads checked ONLY against retained ground roads so overhead expressways never block ground
    streets; bridges/water-crossings checked against retained bridges/expressways with wide tolerance)
    or already-accepted OSM segments, and return clean new segments.
    """
    ret_ground = [
        r for r in retained_roads
        if r["kind"] in ("car", "school") and not r["townGate"] and not r["elev"] and not r["bridge"] and not r["ramp"]
    ]
    ret_bridge_expy = [
        r for r in retained_roads
        if (r["kind"] == "expressway" or r["bridge"] or r["elev"] or r["ramp"]) and not r["townGate"]
    ]
    g_grid, GCELL = build_spatial_grid(ret_ground, cell=80.0)
    b_grid, BCELL = build_spatial_grid(ret_bridge_expy, cell=100.0)

    def covered_by_list(ax, az, bx, bz, seg_list, grid, cell, tol_base, check_same_dir=False, ow=0, min_dot=0.72):
        L = math.hypot(bx - ax, bz - az)
        if L < 1e-3:
            return True
        ux, uz = (bx - ax) / L, (bz - az) / L
        samples = [
            (ax + (bx - ax) * 0.25, az + (bz - az) * 0.25),
            (ax + (bx - ax) * 0.50, az + (bz - az) * 0.50),
            (ax + (bx - ax) * 0.75, az + (bz - az) * 0.75),
        ]
        hits = 0
        for sx, sz in samples:
            gx, gz = int(math.floor(sx / cell)), int(math.floor(sz / cell))
            found = False
            for dgx in (-1, 0, 1):
                for dgz in (-1, 0, 1):
                    for ri in grid.get((gx + dgx, gz + dgz), ()):
                        r = seg_list[ri]
                        rpts = r["pts"] if "pts" in r else [r["a"], r["b"]]
                        tol = tol_base
                        if r.get("width", 12) >= 24:
                            tol = max(tol, tol_base + 5.0)
                        for k in range(len(rpts) - 1):
                            rax, raz = rpts[k]; rbx, rbz = rpts[k + 1]
                            rl = math.hypot(rbx - rax, rbz - raz)
                            if rl < 1e-3:
                                continue
                            rux, ruz = (rbx - rax) / rl, (rbz - raz) / rl
                            dot = ux * rux + uz * ruz
                            if abs(dot) < min_dot:
                                continue
                            if check_same_dir and ow == 1 and r.get("oneway") == 1 and dot < min_dot:
                                continue
                            d, _, _, _ = seg_dist_pt(sx, sz, rax, raz, rbx, rbz)
                            if d <= tol:
                                found = True
                                break
                        if found:
                            break
                    if found:
                        break
                if found:
                    break
            if found:
                hits += 1
        return hits >= 2

    accepted = []
    acc_grid = collections.defaultdict(list)
    ACELL = 70.0

    hw_rank = {"primary": 0, "trunk": 1, "secondary": 2, "tertiary": 3, "unclassified": 4, "residential": 5, "living_street": 6, "service": 7}
    ordered = sorted(osm_ways, key=lambda w: (0 if w["oneway"] == 0 else 1, hw_rank.get(w["hw"], 9), -w["width"], 0 if w.get("collapsed") else 1))

    for w in ordered:
        pts = douglas_peucker(w["pts"], 4.8)
        sub_pts = [pts[0]]
        for i in range(len(pts) - 1):
            ax, az = pts[i]; bx, bz = pts[i + 1]
            L = math.hypot(bx - ax, bz - az)
            if L < 2.0:
                continue
            n_div = max(1, int(math.ceil(L / 210.0)))
            for k in range(1, n_div + 1):
                t = k / n_div
                sub_pts.append((ax + (bx - ax) * t, az + (bz - az) * t))

        for i in range(len(sub_pts) - 1):
            ax, az = sub_pts[i]; bx, bz = sub_pts[i + 1]
            L = math.hypot(bx - ax, bz - az)
            if L < 5.0:
                continue
            mx, mz = (ax + bx) * 0.5, (az + bz) * 0.5
            crosses_water = bool(
                in_water(mx, mz, water_data)
                or in_water(ax + (bx - ax) * 0.25, az + (bz - az) * 0.25, water_data)
                or in_water(ax + (bx - ax) * 0.75, az + (bz - az) * 0.75, water_data)
            )
            is_bridge = w["bridge"] or crosses_water

            # 1) Check against retained GROUND roads (wider 33m guard inside hand-built core neighborhood)
            in_core = (-1400.0 <= mx <= 2000.0 and -1600.0 <= mz <= 1900.0)
            g_tol = 33.0 if in_core else 24.0
            if covered_by_list(ax, az, bx, bz, ret_ground, g_grid, GCELL, g_tol):
                continue
            # 2) If this OSM segment is a bridge or crosses water, check against retained bridges/expressways (wide 78m tol)
            if is_bridge and covered_by_list(ax, az, bx, bz, ret_bridge_expy, b_grid, BCELL, 78.0, min_dot=0.60):
                continue
            # 3) Check against already-accepted new bus roads (eliminates collapsed twins & parallel BRT/oneway duplicates)
            dup_tol = 24.0 if w["oneway"] == 0 else 20.0
            if covered_by_list(ax, az, bx, bz, accepted, acc_grid, ACELL, dup_tol, check_same_dir=True, ow=w["oneway"]):
                continue

            sw = 0 if is_bridge else (6 if w["width"] >= 26 else 5 if w["width"] >= 18 else 4)
            seg = {
                "a": (round(ax, 1), round(az, 1)),
                "b": (round(bx, 1), round(bz, 1)),
                "width": w["width"],
                "lanes": w["lanes"],
                "sidewalk": sw,
                "kind": "car",
                "oneway": w["oneway"],
                "bridge": is_bridge,
                "name": w["name"] or w["hw"],
                "hw": w["hw"],
            }
            idx = len(accepted)
            accepted.append(seg)
            for gx in range(int(math.floor(min(ax, bx) / ACELL)), int(math.floor(max(ax, bx) / ACELL)) + 1):
                for gz in range(int(math.floor(min(az, bz) / ACELL)), int(math.floor(max(az, bz) / ACELL)) + 1):
                    acc_grid[(gx, gz)].append(idx)

    print(f"New bus road segments after dedup & existing-road clipping: {len(accepted)}")
    return accepted


def snap_and_intersect_roads(new_segs, retained_roads):
    """
    1. Snap nearby free endpoints of new_segs to retained_roads (<=30m) and to other new_segs endpoints (<=16m)
    2. Split new_segs at crossing intersections among ground new_segs (so carNodes links every junction)
    3. Split retained non-elevated straight car segments where new_segs form T-junctions or crossings,
       returning (updated_retained_roads, final_new_segs).
    """
    # Build endpoint list for retained drivable roads
    ret_drivable = [r for r in retained_roads if r["kind"] in ("car", "school", "expressway") and not r["townGate"]]
    ret_grid, RCELL = build_spatial_grid(ret_drivable, cell=80.0)

    # 1. Snap endpoints of new_segs that are near a retained road onto that retained road!
    #    First count degree of each rounded endpoint in new_segs so we mainly snap degree-1 loose ends (or junctions within 18m)
    ep_counts = collections.Counter()
    for s in new_segs:
        ep_counts[(round(s["a"][0] / 4), round(s["a"][1] / 4))] += 1
        ep_counts[(round(s["b"][0] / 4), round(s["b"][1] / 4))] += 1

    # Track T-junction split points on retained roads: retained_idx -> [t_values]
    ret_splits = collections.defaultdict(list)

    def snap_pt_to_retained(px, pz, max_d):
        gx, gz = int(math.floor(px / RCELL)), int(math.floor(pz / RCELL))
        best = None
        for dgx in (-1, 0, 1):
            for dgz in (-1, 0, 1):
                for ri in ret_grid.get((gx + dgx, gz + dgz), ()):
                    r = ret_drivable[ri]
                    if r["kind"] == "expressway" or r["elev"]:
                        continue
                    # First check exact endpoints of r (prefer snapping to existing endpoint, including car bridges!)
                    for ep in (r["a"], r["b"]):
                        de = math.hypot(px - ep[0], pz - ep[1])
                        if de <= max_d and (not best or de - 4.0 < best[0]):
                            best = (de - 4.0, ep[0], ep[1], r["idx"], None)
                    if not r["curve"] and not r["bridge"] and not r["ramp"]:
                        d, t, qx, qz = seg_dist_pt(px, pz, r["a"][0], r["a"][1], r["b"][0], r["b"][1])
                        if d <= max_d and (not best or d < best[0]):
                            best = (d, qx, qz, r["idx"], t)
        return best

    for s in new_segs:
        for key in ("a", "b"):
            px, pz = s[key]
            deg = ep_counts[(round(px / 4), round(pz / 4))]
            max_d = 34.0 if deg <= 1 else 16.0
            hit = snap_pt_to_retained(px, pz, max_d)
            if hit:
                _, qx, qz, ridx, t = hit
                s[key] = (round(qx, 1), round(qz, 1))
                if t is not None and 0.04 < t < 0.96:
                    ret_splits[ridx].append(t)

    # 2. Cluster close endpoints among new_segs (<= 11.5m) so OSM junctions / collapsed medians weld tightly
    pts_all = []
    for si, s in enumerate(new_segs):
        pts_all.append([s["a"][0], s["a"][1], si, "a"])
        pts_all.append([s["b"][0], s["b"][1], si, "b"])
    CCELL = 14.0
    cgrid = collections.defaultdict(list)
    for pi, (x, z, _, _) in enumerate(pts_all):
        cgrid[(int(math.floor(x / CCELL)), int(math.floor(z / CCELL)))].append(pi)
    visited = [False] * len(pts_all)
    for pi in range(len(pts_all)):
        if visited[pi]:
            continue
        cluster = [pi]
        visited[pi] = True
        queue = [pi]
        while queue:
            cur = queue.pop()
            cx, cz = pts_all[cur][0], pts_all[cur][1]
            gx, gz = int(math.floor(cx / CCELL)), int(math.floor(cz / CCELL))
            for dgx in (-1, 0, 1):
                for dgz in (-1, 0, 1):
                    for ni in cgrid.get((gx + dgx, gz + dgz), ()):
                        if not visited[ni]:
                            nx, nz = pts_all[ni][0], pts_all[ni][1]
                            if math.hypot(nx - cx, nz - cz) <= 11.5:
                                visited[ni] = True
                                cluster.append(ni)
                                queue.append(ni)
        if len(cluster) > 1:
            mx = round(sum(pts_all[k][0] for k in cluster) / len(cluster), 1)
            mz = round(sum(pts_all[k][1] for k in cluster) / len(cluster), 1)
            for k in cluster:
                _, _, si, which = pts_all[k]
                new_segs[si][which] = (mx, mz)

    # Remove collapsed zero-length segments
    new_segs = [s for s in new_segs if math.hypot(s["b"][0] - s["a"][0], s["b"][1] - s["a"][1]) >= 7.0]

    # 3. Split ground new_segs at mutual intersections AND at crossings with retained ground car roads
    new_splits = collections.defaultdict(list)
    ngrid, NCELL = build_spatial_grid(new_segs, cell=80.0)

    # 3a) new x new intersections
    for i, s1 in enumerate(new_segs):
        if s1["kind"] == "expressway" or s1["bridge"]:
            continue
        ax, az = s1["a"]; bx, bz = s1["b"]
        cand = set()
        for gx in range(int(math.floor(min(ax, bx) / NCELL)), int(math.floor(max(ax, bx) / NCELL)) + 1):
            for gz in range(int(math.floor(min(az, bz) / NCELL)), int(math.floor(max(az, bz) / NCELL)) + 1):
                cand.update(ngrid.get((gx, gz), ()))
        for j in cand:
            if j <= i:
                continue
            s2 = new_segs[j]
            if s2["kind"] == "expressway" or s2["bridge"]:
                continue
            hit = seg_intersect(s1["a"], s1["b"], s2["a"], s2["b"])
            if hit:
                t1, t2, ix, iz = hit
                if 0.03 < t1 < 0.97:
                    new_splits[i].append(t1)
                if 0.03 < t2 < 0.97:
                    new_splits[j].append(t2)

    # 3b) new x retained ground roads intersections
    for i, s1 in enumerate(new_segs):
        if s1["kind"] == "expressway" or s1["bridge"]:
            continue
        ax, az = s1["a"]; bx, bz = s1["b"]
        cand = set()
        for gx in range(int(math.floor(min(ax, bx) / RCELL)), int(math.floor(max(ax, bx) / RCELL)) + 1):
            for gz in range(int(math.floor(min(az, bz) / RCELL)), int(math.floor(max(az, bz) / RCELL)) + 1):
                cand.update(ret_grid.get((gx, gz), ()))
        for ri in cand:
            r = ret_drivable[ri]
            if r["kind"] == "expressway" or r["elev"] or r["bridge"] or r["curve"]:
                continue
            hit = seg_intersect(s1["a"], s1["b"], r["a"], r["b"])
            if hit:
                t1, t2, ix, iz = hit
                if 0.03 < t1 < 0.97:
                    new_splits[i].append(t1)
                if 0.03 < t2 < 0.97:
                    ret_splits[r["idx"]].append(t2)

    # Apply splits to new_segs (keep minimum chunk >= 9m so bus stops have valid stoppable length)
    final_new = []
    for i, s in enumerate(new_segs):
        ts = sorted(set([0.0, 1.0] + new_splits.get(i, [])))
        L = math.hypot(s["b"][0] - s["a"][0], s["b"][1] - s["a"][1])
        clean_ts = [0.0]
        for t in ts[1:-1]:
            if (t - clean_ts[-1]) * L >= 9.0 and (1.0 - t) * L >= 9.0:
                clean_ts.append(t)
        clean_ts.append(1.0)
        ax, az = s["a"]; bx, bz = s["b"]
        for k in range(len(clean_ts) - 1):
            t0, t1 = clean_ts[k], clean_ts[k + 1]
            p0 = (round(ax + (bx - ax) * t0, 1), round(az + (bz - az) * t0, 1))
            p1 = (round(ax + (bx - ax) * t1, 1), round(az + (bz - az) * t1, 1))
            if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 6.0:
                continue
            ns = dict(s)
            ns["a"] = p0
            ns["b"] = p1
            final_new.append(ns)

    # Apply T-junction / crossing splits to retained straight ground roads (preserving all attributes!)
    final_retained = []
    split_ret_count = 0
    for r in retained_roads:
        ts_raw = ret_splits.get(r["idx"])
        if not ts_raw or r["curve"] or r["elev"] or r["bridge"] or r["ramp"]:
            final_retained.append(r)
            continue
        ax, az = r["a"]; bx, bz = r["b"]
        L = math.hypot(bx - ax, bz - az)
        clean_ts = [0.0]
        for t in sorted(ts_raw):
            if (t - clean_ts[-1]) * L >= 10.0 and (1.0 - t) * L >= 10.0:
                clean_ts.append(t)
        clean_ts.append(1.0)
        if len(clean_ts) <= 2:
            final_retained.append(r)
            continue
        split_ret_count += 1
        for k in range(len(clean_ts) - 1):
            t0, t1 = clean_ts[k], clean_ts[k + 1]
            p0 = (round(ax + (bx - ax) * t0, 1), round(az + (bz - az) * t0, 1))
            p1 = (round(ax + (bx - ax) * t1, 1), round(az + (bz - az) * t1, 1))
            line = r["raw"]
            line = re.sub(r"\ba:\s*\[[^\]]+\]", f"a: [{fmt_num(p0[0])}, {fmt_num(p0[1])}]", line, count=1)
            line = re.sub(r"\bb:\s*\[[^\]]+\]", f"b: [{fmt_num(p1[0])}, {fmt_num(p1[1])}]", line, count=1)
            nr = dict(r)
            nr["a"] = p0; nr["b"] = p1; nr["pts"] = [p0, p1]; nr["raw"] = line
            final_retained.append(nr)

    print(f"Intersection splitting done: retained split={split_ret_count}, final_new={len(final_new)}")
    return final_retained, final_new


def bridge_route_gaps(retained_roads, new_roads, bms_cache, water_data, bounds):
    """
    Close remaining road-graph breaks so all 39 bus routes form a continuous drivable network
    under neighborhood3d.js JOIN_RAW = 14m:
      Pass 1: Weld loose degree-1 endpoints of ground new_roads onto nearby roads (<= 42m)
      Pass 2: Walk each of the 39 BMS route polylines; wherever consecutive matched road components
              differ across an in-bounds span, bridge the exact gap along the BMS trace
      Pass 3: For any in-bounds BMS bus stop still > 32m from any drivable ground road, insert
              the local BMS road segment through that stop and weld both ends to the network.
    """
    JOIN_RAW = 14.0
    x0, x1, z0, z1 = bounds

    def build_graph_state(ret_list, new_list):
        driv = []  # (is_ret, orig_idx, pts, w, ow, kind, bridge, elev, ramp, curve)
        for idx, r in enumerate(ret_list):
            if r["kind"] in ("walk", "bike", "palace") or r["townGate"]:
                continue
            w = r["width"]; ow = r["oneway"]
            if not (w >= 8.0 or (ow != 0 and w >= 3.5)):
                continue
            driv.append((True, idx, r["pts"], w, ow, r["kind"], r["bridge"], r["elev"], r["ramp"], r["curve"] is not None))
        for idx, s in enumerate(new_list):
            w = s["width"]; ow = s["oneway"]
            if not (w >= 8.0 or (ow != 0 and w >= 3.5)):
                continue
            driv.append((False, idx, [s["a"], s["b"]], w, ow, s["kind"], s["bridge"], False, False, False))

        parent = list(range(len(driv)))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        def union(a, b):
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb

        ends = []
        eg = collections.defaultdict(list)
        for di, drec in enumerate(driv):
            pts = drec[2]
            for which, pt in ((0, pts[0]), (1, pts[-1])):
                ei = len(ends)
                ends.append((di, which, pt[0], pt[1]))
                eg[(int(math.floor(pt[0] / JOIN_RAW)), int(math.floor(pt[1] / JOIN_RAW)))].append(ei)

        deg = [[0, 0] for _ in range(len(driv))]
        for ei, (di, wi, x, z) in enumerate(ends):
            gx, gz = int(math.floor(x / JOIN_RAW)), int(math.floor(z / JOIN_RAW))
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for oj in eg.get((gx + dx, gz + dz), ()):
                        if oj <= ei:
                            continue
                        dj, wj, ox, oz = ends[oj]
                        if (ox - x) ** 2 + (oz - z) ** 2 < JOIN_RAW * JOIN_RAW:
                            union(di, dj)
                            if di != dj:
                                deg[di][wi] += 1
                                deg[dj][wj] += 1

        # Spatial grid of drivable roads
        CELL = 80.0
        sgrid = collections.defaultdict(list)
        for di, drec in enumerate(driv):
            pts = drec[2]
            xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
            for gx in range(int(math.floor(min(xs) / CELL)), int(math.floor(max(xs) / CELL)) + 1):
                for gz in range(int(math.floor(min(zs) / CELL)), int(math.floor(max(zs) / CELL)) + 1):
                    sgrid[(gx, gz)].append(di)
        return driv, find, union, deg, sgrid, CELL

    def make_conn_seg(p0, p1, ref_w=19, ref_lanes=4, tag="bus_connector"):
        ax, az = round(p0[0], 1), round(p0[1], 1)
        bx, bz = round(p1[0], 1), round(p1[1], 1)
        L = math.hypot(bx - ax, bz - az)
        if L < 4.5:
            return None
        mx, mz = (ax + bx) * 0.5, (az + bz) * 0.5
        crosses = bool(
            in_water(mx, mz, water_data)
            or in_water(ax + (bx - ax) * 0.25, az + (bz - az) * 0.25, water_data)
            or in_water(ax + (bx - ax) * 0.75, az + (bz - az) * 0.75, water_data)
        )
        w = max(13, ref_w)
        lanes = max(2, ref_lanes)
        return {
            "a": (ax, az), "b": (bx, bz),
            "width": w, "lanes": lanes,
            "sidewalk": 0 if crosses else (5 if w >= 18 else 4),
            "kind": "car", "oneway": 0, "bridge": crosses,
            "name": tag, "hw": "secondary",
        }

    # --- Pass 1: Weld loose degree-1 endpoints of ground new_roads within 42m ---
    driv, find, union, deg, sgrid, CELL = build_graph_state(retained_roads, new_roads)
    extra_conns = []
    ret_splits = collections.defaultdict(list)
    new_splits = collections.defaultdict(list)
    weld_snaps = 0
    weld_conns = 0

    for di, (is_ret, oidx, pts, w, ow, kind, br, elev, ramp, is_curve) in enumerate(driv):
        if is_ret or br:
            continue
        s = new_roads[oidx]
        for end_i, key in ((0, "a"), (1, "b")):
            if deg[di][end_i] > 0:
                continue
            px, pz = s[key]
            gx, gz = int(math.floor(px / CELL)), int(math.floor(pz / CELL))
            best = None
            for dgx in (-1, 0, 1):
                for dgz in (-1, 0, 1):
                    for oj in sgrid.get((gx + dgx, gz + dgz), ()):
                        if oj == di:
                            continue
                        o_is_ret, o_oidx, opts, ow2, oow, okind, obr, oelev, oramp, ocurve = driv[oj]
                        if okind == "expressway" or oelev or oramp:
                            continue
                        # Prefer connecting to a different component or nearby endpoint
                        diff_comp = find(di) != find(oj)
                        # Check endpoints first (bonus -5m)
                        for ep in (opts[0], opts[-1]):
                            de = math.hypot(px - ep[0], pz - ep[1])
                            if de <= 42.0:
                                sc = de - (6.0 if diff_comp else 0.0) - 4.0
                                if not best or sc < best[0]:
                                    best = (sc, de, ep[0], ep[1], oj, None)
                        if not ocurve and not obr:
                            d, t, qx, qz = seg_dist_pt(px, pz, opts[0][0], opts[0][1], opts[-1][0], opts[-1][1])
                            if d <= 38.0:
                                sc = d - (6.0 if diff_comp else 0.0)
                                if not best or sc < best[0]:
                                    best = (sc, d, qx, qz, oj, t)
            if best:
                _, dist_real, qx, qz, oj, t = best
                o_is_ret, o_oidx, opts, ow2, oow, okind, obr, oelev, oramp, ocurve = driv[oj]
                if dist_real <= 20.0:
                    s[key] = (round(qx, 1), round(qz, 1))
                    weld_snaps += 1
                else:
                    cs = make_conn_seg((px, pz), (qx, qz), ref_w=min(w, ow2), ref_lanes=max(2, s["lanes"]))
                    if cs:
                        extra_conns.append(cs)
                        weld_conns += 1
                if t is not None and 0.05 < t < 0.95:
                    if o_is_ret:
                        ret_splits[o_oidx].append(t)
                    else:
                        new_splits[o_oidx].append(t)
                union(di, oj)

    def apply_pending_splits(ret_l, new_l, r_sp, n_sp):
        out_ret = []
        for idx, r in enumerate(ret_l):
            ts_raw = r_sp.get(idx)
            if not ts_raw or r["curve"] or r["elev"] or r["bridge"] or r["ramp"]:
                out_ret.append(r)
                continue
            ax, az = r["a"]; bx, bz = r["b"]
            L = math.hypot(bx - ax, bz - az)
            clean_ts = [0.0]
            for t in sorted(ts_raw):
                if (t - clean_ts[-1]) * L >= 9.0 and (1.0 - t) * L >= 9.0:
                    clean_ts.append(t)
            clean_ts.append(1.0)
            if len(clean_ts) <= 2:
                out_ret.append(r)
                continue
            for k in range(len(clean_ts) - 1):
                t0, t1 = clean_ts[k], clean_ts[k + 1]
                p0 = (round(ax + (bx - ax) * t0, 1), round(az + (bz - az) * t0, 1))
                p1 = (round(ax + (bx - ax) * t1, 1), round(az + (bz - az) * t1, 1))
                line = r["raw"]
                line = re.sub(r"\ba:\s*\[[^\]]+\]", f"a: [{fmt_num(p0[0])}, {fmt_num(p0[1])}]", line, count=1)
                line = re.sub(r"\bb:\s*\[[^\]]+\]", f"b: [{fmt_num(p1[0])}, {fmt_num(p1[1])}]", line, count=1)
                nr = dict(r)
                nr["a"] = p0; nr["b"] = p1; nr["pts"] = [p0, p1]; nr["raw"] = line
                out_ret.append(nr)

        out_new = []
        for idx, s in enumerate(new_l):
            ts_raw = n_sp.get(idx)
            if not ts_raw or s["bridge"]:
                out_new.append(s)
                continue
            ax, az = s["a"]; bx, bz = s["b"]
            L = math.hypot(bx - ax, bz - az)
            clean_ts = [0.0]
            for t in sorted(ts_raw):
                if (t - clean_ts[-1]) * L >= 9.0 and (1.0 - t) * L >= 9.0:
                    clean_ts.append(t)
            clean_ts.append(1.0)
            if len(clean_ts) <= 2:
                out_new.append(s)
                continue
            for k in range(len(clean_ts) - 1):
                t0, t1 = clean_ts[k], clean_ts[k + 1]
                p0 = (round(ax + (bx - ax) * t0, 1), round(az + (bz - az) * t0, 1))
                p1 = (round(ax + (bx - ax) * t1, 1), round(az + (bz - az) * t1, 1))
                if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) < 5.0:
                    continue
                ns = dict(s)
                ns["a"] = p0; ns["b"] = p1
                out_new.append(ns)
        return out_ret, out_new

    retained_roads, new_roads = apply_pending_splits(retained_roads, new_roads, ret_splits, new_splits)
    new_roads.extend(extra_conns)

    # --- Pass 2: BMS route-guided component bridging (closes all remaining bus-corridor breaks) ---
    driv, find, union, deg, sgrid, CELL = build_graph_state(retained_roads, new_roads)
    bms_conns = []
    ret_splits2 = collections.defaultdict(list)
    new_splits2 = collections.defaultdict(list)

    def nearest_road_for_pt(px, pz, max_d=42.0, allow_expy=True):
        gx, gz = int(math.floor(px / CELL)), int(math.floor(pz / CELL))
        best = None
        for dgx in (-1, 0, 1):
            for dgz in (-1, 0, 1):
                for di in sgrid.get((gx + dgx, gz + dgz), ()):
                    is_ret, oidx, pts, w, ow, kind, br, elev, ramp, is_curve = driv[di]
                    if not allow_expy and (kind == "expressway" or elev or ramp):
                        continue
                    pen = 18.0 if (kind == "expressway" or elev or ramp) else 0.0
                    # Check endpoints first for bridges/curves/expressways
                    if br or is_curve or kind == "expressway" or elev or ramp:
                        for ep in (pts[0], pts[-1]):
                            de = math.hypot(px - ep[0], pz - ep[1])
                            if de <= max_d + 12.0 and (not best or de + pen < best[0]):
                                best = (de + pen, de, di, ep[0], ep[1], None)
                        # Still check interior for matching along the bridge/expy so we know the trace IS on it
                        for k in range(len(pts) - 1):
                            d, _, qx, qz = seg_dist_pt(px, pz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1])
                            if d <= max_d and (not best or d + pen + 4.0 < best[0]):
                                # Snap endpoint if we end up anchoring here
                                d0 = math.hypot(qx - pts[0][0], qz - pts[0][1])
                                d1 = math.hypot(qx - pts[-1][0], qz - pts[-1][1])
                                ep = pts[0] if d0 <= d1 else pts[-1]
                                best = (d + pen + 4.0, d, di, ep[0], ep[1], None)
                    else:
                        d, t, qx, qz = seg_dist_pt(px, pz, pts[0][0], pts[0][1], pts[-1][0], pts[-1][1])
                        if d <= max_d and (not best or d + pen < best[0]):
                            # If very close to endpoint, snap to exact endpoint
                            L = math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) or 1.0
                            if t * L <= 10.0:
                                qx, qz, t_out = pts[0][0], pts[0][1], None
                            elif (1.0 - t) * L <= 10.0:
                                qx, qz, t_out = pts[-1][0], pts[-1][1], None
                            else:
                                t_out = t
                            best = (d + pen, d, di, qx, qz, t_out)
        return best

    # Pre-index existing bridges/elevated decks so Pass 2 never draws duplicate bridges over Han River
    ex_bridges = [r for r in retained_roads if r["bridge"] or r["elev"] or r["kind"] == "expressway"]
    eb_grid, EBCELL = build_spatial_grid(ex_bridges, cell=100.0)

    def near_existing_bridge(p0, p1):
        mx, mz = (p0[0] + p1[0]) * 0.5, (p0[1] + p1[1]) * 0.5
        if not in_water(mx, mz, water_data):
            return False
        gx, gz = int(math.floor(mx / EBCELL)), int(math.floor(mz / EBCELL))
        for dgx in (-1, 0, 1):
            for dgz in (-1, 0, 1):
                for ri in eb_grid.get((gx + dgx, gz + dgz), ()):
                    pts = ex_bridges[ri]["pts"]
                    for k in range(len(pts) - 1):
                        d, _, _, _ = seg_dist_pt(mx, mz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1])
                        if d <= 65.0:
                            return True
        return False

    bridges_added = 0
    for bno, data in sorted(bms_cache.items()):
        # Split path into in-bounds runs
        runs = []
        cur = []
        for p in data["path"]:
            rx, rz = latlng_to_raw(float(p["gpsY"]), float(p["gpsX"]))
            if x0 - 60 <= rx <= x1 + 60 and z0 - 60 <= rz <= z1 + 60:
                if not cur or math.hypot(rx - cur[-1][0], rz - cur[-1][1]) >= 8.0:
                    cur.append((rx, rz))
            else:
                if len(cur) >= 2:
                    runs.append(cur)
                cur = []
        if len(cur) >= 2:
            runs.append(cur)

        for run in runs:
            hits = [nearest_road_for_pt(px, pz, max_d=40.0, allow_expy=True) for (px, pz) in run]
            # Walk through matched indices and bridge any jump between different components!
            last_i = None
            for i, h in enumerate(hits):
                if h is None:
                    continue
                if last_i is not None:
                    h0 = hits[last_i]
                    di0, di1 = h0[2], h[2]
                    if find(di0) != find(di1):
                        # Compute path length between last_i and i
                        span_pts = [(h0[3], h0[4])] + run[last_i + 1:i] + [(h[3], h[4])]
                        span_len = sum(math.hypot(span_pts[k + 1][0] - span_pts[k][0], span_pts[k + 1][1] - span_pts[k][1]) for k in range(len(span_pts) - 1))
                        if 4.0 <= span_len <= 1400.0:
                            simp = douglas_peucker(span_pts, 4.5)
                            # Subdivide long spans > 180m
                            sub = [simp[0]]
                            for k in range(len(simp) - 1):
                                ax, az = simp[k]; bx, bz = simp[k + 1]
                                L = math.hypot(bx - ax, bz - az)
                                nd = max(1, int(math.ceil(L / 180.0)))
                                for m in range(1, nd + 1):
                                    sub.append((ax + (bx - ax) * (m / nd), az + (bz - az) * (m / nd)))
                            # Skip if this span duplicates an existing river bridge
                            if not any(near_existing_bridge(sub[k], sub[k + 1]) for k in range(len(sub) - 1)):
                                added_any = False
                                w_ref = min(driv[di0][3], driv[di1][3])
                                for k in range(len(sub) - 1):
                                    cs = make_conn_seg(sub[k], sub[k + 1], ref_w=min(26, max(13, w_ref)), ref_lanes=4 if w_ref >= 18 else 2, tag="bus_bridge")
                                    if cs:
                                        bms_conns.append(cs)
                                        added_any = True
                                if added_any:
                                    bridges_added += 1
                                    union(di0, di1)
                                    for hx in (h0, h):
                                        if hx[5] is not None:
                                            t_is_ret, t_oidx = driv[hx[2]][0], driv[hx[2]][1]
                                            if t_is_ret:
                                                ret_splits2[t_oidx].append(hx[5])
                                            else:
                                                new_splits2[t_oidx].append(hx[5])
                last_i = i

    # --- Pass 3: Ensure every in-bounds BMS bus stop has a ground bus road edge within 30m ---
    def has_ground_road_edge(px, pz, max_edge_d=30.0):
        gx, gz = int(math.floor(px / CELL)), int(math.floor(pz / CELL))
        for dgx in (-1, 0, 1):
            for dgz in (-1, 0, 1):
                for di in sgrid.get((gx + dgx, gz + dgz), ()):
                    is_ret, oidx, pts, w, ow, kind, br, elev, ramp, is_curve = driv[di]
                    if kind == "expressway" or elev or ramp:
                        continue
                    half = w * 0.5
                    for k in range(len(pts) - 1):
                        d, _, _, _ = seg_dist_pt(px, pz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1])
                        if d - half <= max_edge_d:
                            return True
        return False

    stop_spurs = 0
    seen_sids = set()
    for bno, data in sorted(bms_cache.items()):
        path_pts = [latlng_to_raw(float(p["gpsY"]), float(p["gpsX"])) for p in data["path"]]
        if len(path_pts) < 2:
            continue
        for st in data["stations"]:
            aid = str(st.get("arsId", "")).strip()
            if not aid or aid == "0" or not st.get("gpsX"):
                continue
            aid = aid.zfill(5) if aid.isdigit() else aid
            if aid in seen_sids:
                continue
            rx, rz = latlng_to_raw(float(st["gpsY"]), float(st["gpsX"]))
            if not (x0 <= rx <= x1 and z0 <= rz <= z1):
                continue
            seen_sids.add(aid)
            # Check edge distance (d - w/2 <= 30m) so wide 30-40m boulevards are never duplicated!
            if has_ground_road_edge(rx, rz, max_edge_d=30.0):
                continue
            if any(seg_dist_pt(rx, rz, c["a"][0], c["a"][1], c["b"][0], c["b"][1])[0] - c["width"] * 0.5 <= 30.0 for c in bms_conns):
                continue
            best_k = -1; best_d = 90.0
            for k in range(len(path_pts) - 1):
                d, _, _, _ = seg_dist_pt(rx, rz, path_pts[k][0], path_pts[k][1], path_pts[k + 1][0], path_pts[k + 1][1])
                if d < best_d:
                    best_d = d; best_k = k
            if best_k < 0:
                continue
            i0 = best_k; acc = 0.0
            while i0 > 0 and acc < 160.0:
                acc += math.hypot(path_pts[i0][0] - path_pts[i0 - 1][0], path_pts[i0][1] - path_pts[i0 - 1][1])
                i0 -= 1
                if has_ground_road_edge(path_pts[i0][0], path_pts[i0][1], max_edge_d=20.0):
                    break
            i1 = best_k + 1; acc = 0.0
            while i1 < len(path_pts) - 1 and acc < 160.0:
                acc += math.hypot(path_pts[i1 + 1][0] - path_pts[i1][0], path_pts[i1 + 1][1] - path_pts[i1][1])
                i1 += 1
                if has_ground_road_edge(path_pts[i1][0], path_pts[i1][1], max_edge_d=20.0):
                    break
            strip = douglas_peucker(path_pts[i0:i1 + 1], 4.0)
            for end_idx in (0, -1):
                he = nearest_road_for_pt(strip[end_idx][0], strip[end_idx][1], max_d=42.0, allow_expy=False)
                if he:
                    strip[end_idx] = (he[3], he[4])
                    if he[5] is not None:
                        t_is_ret, t_oidx = driv[he[2]][0], driv[he[2]][1]
                        if t_is_ret:
                            ret_splits2[t_oidx].append(he[5])
                        else:
                            new_splits2[t_oidx].append(he[5])
            for k in range(len(strip) - 1):
                cs = make_conn_seg(strip[k], strip[k + 1], ref_w=19, ref_lanes=4)
                if cs:
                    bms_conns.append(cs)
            stop_spurs += 1

    retained_roads, new_roads = apply_pending_splits(retained_roads, new_roads, ret_splits2, new_splits2)
    new_roads.extend(bms_conns)

    # --- Final Overlap Scrub: remove any new segment running parallel right on top of a wider/earlier ground road ---
    # Sort wider/non-connector roads first so main OSM/retained roads always win over connectors!
    ret_ground = [
        r for r in retained_roads
        if r["kind"] in ("car", "school") and not r["townGate"] and not r["elev"] and not r["bridge"] and not r["ramp"]
    ]
    rg_grid, RGCELL = build_spatial_grid(ret_ground, cell=80.0)
    new_ordered = sorted(new_roads, key=lambda s: (1 if s.get("name") == "bus_connector" else 0, -s["width"], 0 if s["oneway"] == 0 else 1))
    scrubbed_new = []
    sn_grid = collections.defaultdict(list)
    SNCELL = 70.0
    dropped_overlaps = 0

    def overlaps_parallel(s, pool, grid, cell):
        ax, az = s["a"]; bx, bz = s["b"]
        L = math.hypot(bx - ax, bz - az)
        if L < 1.0:
            return True
        ux, uz = (bx - ax) / L, (bz - az) / L
        samples = [
            (ax + (bx - ax) * 0.25, az + (bz - az) * 0.25),
            (ax + (bx - ax) * 0.50, az + (bz - az) * 0.50),
            (ax + (bx - ax) * 0.75, az + (bz - az) * 0.75),
        ]
        hits = 0
        for sx, sz in samples:
            gx, gz = int(math.floor(sx / cell)), int(math.floor(sz / cell))
            found = False
            for dgx in (-1, 0, 1):
                for dgz in (-1, 0, 1):
                    for ri in grid.get((gx + dgx, gz + dgz), ()):
                        r = pool[ri]
                        if s["bridge"] != r.get("bridge", False):
                            continue
                        # Overlap tolerance: only drop connectors stacked right inside another road's asphalt!
                        tol = max(8.0, (r.get("width", 12.0) + s["width"]) * 0.35)
                        rpts = r["pts"] if "pts" in r else [r["a"], r["b"]]
                        for k in range(len(rpts) - 1):
                            rax, raz = rpts[k]; rbx, rbz = rpts[k + 1]
                            rl = math.hypot(rbx - rax, rbz - raz)
                            if rl < 1.0:
                                continue
                            dot = ux * ((rbx - rax) / rl) + uz * ((rbz - raz) / rl)
                            if abs(dot) < 0.85:
                                continue
                            if s["oneway"] == 1 and r.get("oneway") == 1 and dot < 0.85:
                                continue
                            d, t_proj, _, _ = seg_dist_pt(sx, sz, rax, raz, rbx, rbz)
                            if t_proj <= 0.02 or t_proj >= 0.98:
                                continue
                            if d <= tol:
                                found = True
                                break
                        if found:
                            break
                    if found:
                        break
                if found:
                    break
            if found:
                hits += 1
        return hits == 3

    for s in new_ordered:
        if s.get("name") == "bus_connector":
            if overlaps_parallel(s, ret_ground, rg_grid, RGCELL) or overlaps_parallel(s, scrubbed_new, sn_grid, SNCELL):
                dropped_overlaps += 1
                continue
        idx = len(scrubbed_new)
        scrubbed_new.append(s)
        ax, az = s["a"]; bx, bz = s["b"]
        for gx in range(int(math.floor(min(ax, bx) / SNCELL)), int(math.floor(max(ax, bx) / SNCELL)) + 1):
            for gz in range(int(math.floor(min(az, bz) / SNCELL)), int(math.floor(max(az, bz) / SNCELL)) + 1):
                sn_grid[(gx, gz)].append(idx)

    print(f"Gap bridging done: loose snaps={weld_snaps}, loose conns={weld_conns}, BMS bridges={bridges_added} (+{len(bms_conns)} segs), stop spurs={stop_spurs}, overlap scrub dropped={dropped_overlaps}")
    return retained_roads, scrubbed_new


def place_bus_stops(csv_stops, bms_cache, existing_places, max_place_id, all_roads, bounds):
    """
    Place every stopId in busstops.csv within map bounds onto the nearest aligned drivable road's
    right-hand curb (+2.5m from road edge, facing the road via alignBusStopToRoad convention).
    """
    x0, x1, z0, z1 = bounds
    placed_ids = {p["stopId"] for p in existing_places if p["type"] == "버스정류장" and p["stopId"]}

    bms_info = {}
    for bno, data in bms_cache.items():
        path_pts = [latlng_to_raw(float(p["gpsY"]), float(p["gpsX"])) for p in data["path"]]
        sts = data["stations"]
        for si, st in enumerate(sts):
            aid = str(st.get("arsId", "")).strip()
            if not aid or aid == "0":
                continue
            aid = aid.zfill(5) if aid.isdigit() else aid
            if aid in bms_info or not st.get("gpsX"):
                continue
            rx, rz = latlng_to_raw(float(st["gpsY"]), float(st["gpsX"]))
            if not (x0 <= rx <= x1 and z0 <= rz <= z1):
                continue
            tx, tz = 0.0, 0.0
            best_d = 45.0
            for k in range(len(path_pts) - 1):
                ax, az = path_pts[k]; bx, bz = path_pts[k + 1]
                L = math.hypot(bx - ax, bz - az)
                if L < 1.0:
                    continue
                d, _, _, _ = seg_dist_pt(rx, rz, ax, az, bx, bz)
                if d < best_d:
                    best_d = d
                    tx, tz = (bx - ax) / L, (bz - az) / L
            if math.hypot(tx, tz) < 0.1:
                p_prev = sts[si - 1] if si > 0 and sts[si - 1].get("gpsX") else None
                p_next = sts[si + 1] if si + 1 < len(sts) and sts[si + 1].get("gpsX") else None
                if p_prev and p_next:
                    x_a, z_a = latlng_to_raw(float(p_prev["gpsY"]), float(p_prev["gpsX"]))
                    x_b, z_b = latlng_to_raw(float(p_next["gpsY"]), float(p_next["gpsX"]))
                elif p_next:
                    x_a, z_a = rx, rz
                    x_b, z_b = latlng_to_raw(float(p_next["gpsY"]), float(p_next["gpsX"]))
                elif p_prev:
                    x_a, z_a = latlng_to_raw(float(p_prev["gpsY"]), float(p_prev["gpsX"]))
                    x_b, z_b = rx, rz
                else:
                    x_a, z_a, x_b, z_b = 0, 0, 1, 0
                L = math.hypot(x_b - x_a, z_b - z_a) or 1.0
                tx, tz = (x_b - x_a) / L, (z_b - z_a) / L
            bms_info[aid] = (rx, rz, tx, tz, st.get("stationNm", ""))

    # Build spatial grid of all drivable bus-eligible ground roads
    elig_roads = []
    for r in all_roads:
        if r.get("kind") in ("walk", "bike", "palace", "expressway") or r.get("ramp") or r.get("townGate") or r.get("elev"):
            continue
        w = r.get("width", 10.0)
        ow = r.get("oneway", 0)
        if not (w >= 8.0 or (ow != 0 and w >= 4.0)):
            continue
        pts = r["pts"] if "pts" in r else [r["a"], r["b"]]
        cum = [0.0]
        for k in range(len(pts) - 1):
            cum.append(cum[-1] + math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]))
        if cum[-1] < 10.0:
            continue
        elig_roads.append({"pts": pts, "cum": cum, "L": cum[-1], "w": w, "oneway": ow, "bridge": r.get("bridge", False)})

    rgrid, RCELL = build_spatial_grid(elig_roads, cell=80.0)

    def snap_stop(rx, rz, tx, tz, max_dist=60.0, strict_oneway=True):
        gx, gz = int(math.floor(rx / RCELL)), int(math.floor(rz / RCELL))
        best = None
        for dgx in (-1, 0, 1):
            for dgz in (-1, 0, 1):
                for ri in rgrid.get((gx + dgx, gz + dgz), ()):
                    r = elig_roads[ri]
                    pts = r["pts"]
                    half = r["w"] * 0.5
                    for k in range(len(pts) - 1):
                        ax, az = pts[k]; bx, bz = pts[k + 1]
                        sl = math.hypot(bx - ax, bz - az)
                        if sl < 1.0:
                            continue
                        dx, dz = (bx - ax) / sl, (bz - az) / sl
                        d, t, qx, qz = seg_dist_pt(rx, rz, ax, az, bx, bz)
                        edge_d = d - half
                        if edge_d > max_dist:
                            continue
                        dot = dx * tx + dz * tz
                        if strict_oneway and r["oneway"] != 0 and dot * r["oneway"] < 0.25:
                            continue
                        align_pen = (1.0 - abs(dot)) * 38.0
                        bridge_pen = 14.0 if r["bridge"] else 0.0
                        # Strongly prefer segments >= 28m so buildBusStops (L - gapA - gapB >= 8) always attaches!
                        short_pen = 24.0 if r["L"] < 26.0 else (8.0 if r["L"] < 34.0 else 0.0)
                        score = max(0.0, edge_d) + align_pen + bridge_pen + short_pen
                        if not best or score < best[0]:
                            s_abs = r["cum"][k] + t * sl
                            margin = min(14.0, r["L"] * 0.30)
                            s_clamped = max(margin, min(r["L"] - margin, s_abs))
                            ck = 0
                            while ck < len(pts) - 2 and r["cum"][ck + 1] < s_clamped:
                                ck += 1
                            cax, caz = pts[ck]; cbx, cbz = pts[ck + 1]
                            csl = math.hypot(cbx - cax, cbz - caz) or 1.0
                            ct = max(0.0, min(1.0, (s_clamped - r["cum"][ck]) / csl))
                            cx, cz = cax + (cbx - cax) * ct, caz + (cbz - caz) * ct
                            cdx, cdz = (cbx - cax) / csl, (cbz - caz) / csl
                            if r["oneway"] != 0:
                                travel_dir = r["oneway"]
                            else:
                                travel_dir = 1 if (cdx * tx + cdz * tz) >= 0 else -1
                            tdx, tdz = cdx * travel_dir, cdz * travel_dir
                            nx, nz = -tdz, tdx
                            off = half + BUS_STOP_EDGE_OFFSET
                            px = cx + nx * off
                            pz = cz + nz * off
                            rot = math.degrees(math.atan2(-nx, -nz))
                            best = (score, px, pz, rot, ri, s_clamped, travel_dir, tdx, tdz, nx, nz, off, cx, cz)
        return best

    used_pos = [(p["x"], p["z"]) for p in existing_places if p["type"] == "버스정류장"]
    new_places = []
    unmatched = []
    next_id = max_place_id + 1

    for sid in sorted(csv_stops.keys()):
        if sid in placed_ids or sid not in bms_info:
            continue
        rx, rz, tx, tz, sname = bms_info[sid]
        hit = snap_stop(rx, rz, tx, tz, max_dist=60.0, strict_oneway=True)
        if not hit:
            hit = snap_stop(rx, rz, tx, tz, max_dist=72.0, strict_oneway=False)
        if not hit:
            unmatched.append((sid, sname, rx, rz))
            continue
        _, px, pz, rot, ri, s_clamped, tdir, tdx, tdz, nx, nz, off, cx, cz = hit
        for shift_try in (0.0, 8.0, -8.0, 16.0, -16.0):
            cand_x = px + tdx * shift_try
            cand_z = pz + tdz * shift_try
            if all(math.hypot(cand_x - ux, cand_z - uz) >= 7.5 for ux, uz in used_pos):
                px, pz = cand_x, cand_z
                break
        px = round(px, 1); pz = round(pz, 1); rot = round(rot, 1)
        used_pos.append((px, pz))
        new_places.append({
            "id": next_id,
            "name": "",
            "floors": 1,
            "type": "버스정류장",
            "x": px,
            "z": pz,
            "model": BUS_STOP_MODEL,
            "rotationDeg": rot,
            "stopId": sid,
            "stopName": sname,
            "raw": f'  {{ id: {next_id}, name: "", floors: 1, type: "버스정류장", x: {fmt_num(px)}, z: {fmt_num(pz)}, model: "{BUS_STOP_MODEL}", rotationDeg: {fmt_num(rot)}, stopId: "{sid}" }},',
        })
        next_id += 1

    print(f"Placed {len(new_places)} new bus stops (already placed: {len(placed_ids)}, unmatched: {len(unmatched)})")
    if unmatched:
        print("  Unmatched:", [(u[0], u[1], round(u[2], 1), round(u[3], 1)) for u in unmatched])
    return new_places, unmatched


def verify_connectivity(all_roads, all_places, csv_routes):
    """
    Simulate neighborhood3d.js buildCarNetwork (JOIN_RAW=14) + buildBusStops (BUS_STOP_ATTACH_RAW=30)
    and check stop attachment + consecutive stop reachability across all 39 routes.
    """
    JOIN_RAW = 14.0
    ATTACH_RAW = 30.0
    car_roads = []
    for i, r in enumerate(all_roads):
        if r.get("kind") in ("walk", "bike", "palace") or r.get("townGate"):
            continue
        w = r.get("width", 10.0)
        ow = r.get("oneway", 0)
        if not (w >= 8.0 or (ow != 0 and w >= 3.5)):
            continue
        pts = r["pts"] if "pts" in r else [r["a"], r["b"]]
        cum = [0.0]
        for k in range(len(pts) - 1):
            cum.append(cum[-1] + math.hypot(pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1]))
        if cum[-1] <= 4.0:
            continue
        car_roads.append({"i": len(car_roads), "pts": pts, "cum": cum, "L": cum[-1], "w": w, "oneway": ow})

    # Cluster endpoints within JOIN_RAW=14 using union-find
    ends = []
    eg = collections.defaultdict(list)
    for r in car_roads:
        for which, pt in (("a", r["pts"][0]), ("b", r["pts"][-1])):
            ei = len(ends)
            ends.append((r["i"], which, pt[0], pt[1]))
            eg[(int(math.floor(pt[0] / JOIN_RAW)), int(math.floor(pt[1] / JOIN_RAW)))].append(ei)

    parent = list(range(len(car_roads)))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for ei, (ri, _, x, z) in enumerate(ends):
        gx, gz = int(math.floor(x / JOIN_RAW)), int(math.floor(z / JOIN_RAW))
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for oj in eg.get((gx + dx, gz + dz), ()):
                    if oj <= ei:
                        continue
                    rj, _, ox, oz = ends[oj]
                    if (ox - x) ** 2 + (oz - z) ** 2 < JOIN_RAW * JOIN_RAW:
                        union(ri, rj)

    # Attach bus stops
    rgrid, RCELL = build_spatial_grid(car_roads, cell=80.0)
    stop_seg = {}
    attached = 0
    total_stops = 0
    for p in all_places:
        if p["type"] != "버스정류장":
            continue
        total_stops += 1
        px, pz = p["x"], p["z"]
        gx, gz = int(math.floor(px / RCELL)), int(math.floor(pz / RCELL))
        best = None
        for dgx in (-1, 0, 1):
            for dgz in (-1, 0, 1):
                for ri in rgrid.get((gx + dgx, gz + dgz), ()):
                    r = car_roads[ri]
                    if r["L"] < 10.0:
                        continue
                    for k in range(len(r["pts"]) - 1):
                        d, _, _, _ = seg_dist_pt(px, pz, r["pts"][k][0], r["pts"][k][1], r["pts"][k + 1][0], r["pts"][k + 1][1])
                        ed = d - r["w"] * 0.5
                        if ed < ATTACH_RAW and (not best or ed < best[0]):
                            best = (ed, ri)
        if best:
            attached += 1
            if p["stopId"] and p["stopId"] not in stop_seg:
                stop_seg[p["stopId"]] = best[1]

    # Check component sizes & consecutive stop connectivity across all 39 routes
    comp_counts = collections.Counter(find(seg) for seg in stop_seg.values())
    main_comp, main_cnt = comp_counts.most_common(1)[0] if comp_counts else (-1, 0)
    ok_pairs = 0
    tot_pairs = 0
    broken_routes = []
    for bno, ids in sorted(csv_routes.items()):
        placed_seq = [sid for sid in ids if sid in stop_seg]
        r_ok = 0; r_tot = 0
        for k in range(len(placed_seq) - 1):
            r_tot += 1
            tot_pairs += 1
            if find(stop_seg[placed_seq[k]]) == find(stop_seg[placed_seq[k + 1]]):
                r_ok += 1
                ok_pairs += 1
        if r_tot > 0 and r_ok < r_tot:
            broken_routes.append((bno, r_ok, r_tot))
    print(f"\n[Connectivity Check] Stops attached: {attached}/{total_stops} ({attached/max(1,total_stops)*100:.1f}%)")
    print(f"  Stops in main connected component: {main_cnt}/{len(stop_seg)} ({main_cnt/max(1,len(stop_seg))*100:.1f}%), total components with stops: {len(comp_counts)}")
    print(f"  Consecutive route stop pairs connected: {ok_pairs}/{tot_pairs} ({ok_pairs/max(1,tot_pairs)*100:.2f}%)")
    if broken_routes:
        print(f"  Routes with any component break ({len(broken_routes)}):", broken_routes[:15])


def serialize_new_road(s):
    parts = [
        f"a: [{fmt_num(s['a'][0])}, {fmt_num(s['a'][1])}]",
        f"b: [{fmt_num(s['b'][0])}, {fmt_num(s['b'][1])}]",
        f"width: {fmt_num(s['width'])}",
    ]
    if s["sidewalk"] > 0:
        parts.append(f"sidewalk: {fmt_num(s['sidewalk'])}")
    if s["kind"] != "car":
        parts.append(f'kind: "{s["kind"]}"')
    if s["oneway"] in (-1, 1):
        parts.append(f"oneway: {s['oneway']}")
    if s["lanes"] > 0:
        parts.append(f"lanes: {s['lanes']}")
    if s["bridge"]:
        parts.append("bridge: true")
    return f"  {{ {', '.join(parts)} }},"


def render_preview_overlays(retained_roads, removed_roads, new_roads, existing_places, new_places, bms_cache):
    from PIL import Image, ImageDraw
    idx = json.load(open(os.path.join(REPO, "img/editor_naver/index.json"), encoding="utf-8"))
    layers = {}
    core_layer = None
    for L in idx["layers"]["map"]:
        entry = (
            L["minX"] * SCALE + OFFX, L["minZ"] * SCALE + OFFZ,
            L["width"] * SCALE, L["depth"] * SCALE,
            Image.open(os.path.join(REPO, "img/editor_naver", L["file"])).convert("RGBA"),
        )
        if "core" in L["file"]:
            core_layer = entry
        else:
            layers[L["file"]] = entry

    def draw_sector(out_name, rx0, rx1, rz0, rz1, out_w=1600, use_core=False):
        out_h = int(round(out_w * (rz1 - rz0) / (rx1 - rx0)))
        canvas = Image.new("RGBA", (out_w, out_h), (242, 242, 242, 255))
        draw_layers = list(layers.values()) + ([core_layer] if use_core and core_layer else [])
        for ix0, iz0, iw, ih, im in draw_layers:
            ix1, iz1 = ix0 + iw, iz0 + ih
            ox0, ox1 = max(rx0, ix0), min(rx1, ix1)
            oz0, oz1 = max(rz0, iz0), min(rz1, iz1)
            if ox1 <= ox0 or oz1 <= oz0:
                continue
            W, H = im.size
            crop = im.crop((max(0, int((ox0 - ix0) / iw * W)), max(0, int((oz0 - iz0) / ih * H)),
                            min(W, int((ox1 - ix0) / iw * W)), min(H, int((oz1 - iz0) / ih * H))))
            dx0, dx1 = int((ox0 - rx0) / (rx1 - rx0) * out_w), int((ox1 - rx0) / (rx1 - rx0) * out_w)
            dz0, dz1 = int((oz0 - rz0) / (rz1 - rz0) * out_h), int((oz1 - rz0) / (rz1 - rz0) * out_h)
            if dx1 > dx0 and dz1 > dz0:
                canvas.paste(crop.resize((dx1 - dx0, dz1 - dz0), Image.Resampling.BILINEAR), (dx0, dz0))
        to_px = lambda x, z: ((x - rx0) / (rx1 - rx0) * out_w, (z - rz0) / (rz1 - rz0) * out_h)
        ov = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)

        for r in removed_roads:
            ax, az = r["a"]; bx, bz = r["b"]
            if max(ax, bx) < rx0 or min(ax, bx) > rx1 or max(az, bz) < rz0 or min(az, bz) > rz1:
                continue
            d.line([to_px(ax, az), to_px(bx, bz)], fill=(180, 70, 210, 110), width=2)
        for r in retained_roads:
            pts = r["pts"]
            xs = [p[0] for p in pts]; zs = [p[1] for p in pts]
            if max(xs) < rx0 or min(xs) > rx1 or max(zs) < rz0 or min(zs) > rz1:
                continue
            for k in range(len(pts) - 1):
                d.line([to_px(*pts[k]), to_px(*pts[k + 1])], fill=(30, 100, 240, 165), width=2)
        for s in new_roads:
            ax, az = s["a"]; bx, bz = s["b"]
            if max(ax, bx) < rx0 or min(ax, bx) > rx1 or max(az, bz) < rz0 or min(az, bz) > rz1:
                continue
            col = (240, 110, 0, 240) if s["bridge"] else (0, 175, 65, 235)
            d.line([to_px(ax, az), to_px(bx, bz)], fill=col, width=3 if s["width"] >= 19 else 2)
        for p in existing_places:
            if p["type"] != "버스정류장":
                continue
            if rx0 <= p["x"] <= rx1 and rz0 <= p["z"] <= rz1:
                px, pz = to_px(p["x"], p["z"])
                d.ellipse([px - 3, pz - 3, px + 3, pz + 3], fill=(0, 190, 240, 230), outline=(0, 40, 80, 255))
        for p in new_places:
            if rx0 <= p["x"] <= rx1 and rz0 <= p["z"] <= rz1:
                px, pz = to_px(p["x"], p["z"])
                d.ellipse([px - 3, pz - 3, px + 3, pz + 3], fill=(255, 220, 0, 245), outline=(200, 20, 0, 255))

        out_p = os.path.join(SCR, out_name)
        Image.alpha_composite(canvas, ov).convert("RGB").save(out_p, quality=88)
        print("Saved preview:", out_p)

    draw_sector("bus_preview_core.jpg", -1600, 2400, -1800, 2200, 1500, use_core=True)
    draw_sector("bus_preview_seongsu_gwangjin.jpg", 1200, 9600, -3200, 4500, 1500)
    draw_sector("bus_preview_dongdaemun_jungnang.jpg", -1200, 11500, -11000, -1500, 1500)
    draw_sector("bus_preview_nowon_gangbuk.jpg", -3500, 9500, -21000, -9000, 1500)
    draw_sector("bus_preview_eunpyeong_mapo.jpg", -21000, -5500, -12500, 3500, 1500)
    draw_sector("bus_preview_central_yongsan.jpg", -11500, 2500, -4500, 6800, 1500)
    draw_sector("bus_preview_gangnam_south.jpg", -5500, 9500, 2200, 9900, 1500)


def apply_to_map_data(retained_roads, new_roads, existing_places, new_places):
    backup_dir = os.path.join(REPO, "backup")
    os.makedirs(backup_dir, exist_ok=True)
    backup_path = os.path.join(backup_dir, "map_data_before_bus_network.js")
    if not os.path.exists(backup_path):
        shutil.copy2(MAP_DATA, backup_path)
        print("Saved full backup:", backup_path)

    src = open(MAP_DATA, encoding="utf-8").read()

    pi0 = src.index("export const PLACES = [")
    pi1 = src.index("\n];", pi0)
    places_header = src[:pi0]
    places_body = "\n".join([p["raw"] for p in existing_places] + [p["raw"] for p in new_places])
    places_block = f"export const PLACES = [\n{places_body}\n];"

    ri0 = src.index("export const ROAD_SEGMENTS = [", pi1)
    ri1 = src.index("\n];", ri0)
    between = src[pi1 + 3:ri0]
    roads_body = "\n".join([r["raw"] for r in retained_roads] + [serialize_new_road(s) for s in new_roads])
    roads_block = f"export const ROAD_SEGMENTS = [\n{roads_body}\n];"
    tail = src[ri1 + 3:]

    out = places_header + places_block + between + roads_block + tail
    with open(MAP_DATA, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"Updated {MAP_DATA}: PLACES={len(existing_places)}+{len(new_places)}, ROAD_SEGMENTS={len(retained_roads)}+{len(new_roads)}")


def main():
    bounds = load_naver_bounds()
    print(f"Naver map working bounds: X=[{bounds[0]:.0f}, {bounds[1]:.0f}], Z=[{bounds[2]:.0f}, {bounds[3]:.0f}]")
    water_data = load_water_polygons()
    csv_stops, csv_routes = parse_busstops_csv()
    bms_cache = json.load(open(BMS_CACHE, encoding="utf-8"))

    md_txt = open(MAP_DATA, encoding="utf-8").read()
    existing_roads = parse_existing_roads(md_txt)
    existing_places, max_place_id = parse_existing_places(md_txt)
    gb_indices = find_gangbuk_car_indices(existing_roads)
    print(f"Loaded existing map_data.js: {len(existing_places)} places (max_id={max_place_id}), {len(existing_roads)} roads ({len(gb_indices)} from 99a391c car)")

    osm_ways, osm_arterials = load_osm_ways_for_buses(bms_cache, bounds)
    osm_ways = collapse_dual_carriageways(osm_ways, water_data)

    art_grid, ART_CELL = build_spatial_grid(osm_arterials, cell=100.0)
    bus_grid, BUS_CELL = build_spatial_grid(osm_ways, cell=120.0)

    def min_dist_to_osm(px, pz, ways_list, grid, cell, cap=120.0):
        gx, gz = int(math.floor(px / cell)), int(math.floor(pz / cell))
        best = cap
        for dgx in (-1, 0, 1):
            for dgz in (-1, 0, 1):
                for wi in grid.get((gx + dgx, gz + dgz), ()):
                    pts = ways_list[wi]["pts"]
                    for k in range(len(pts) - 1):
                        d, _, _, _ = seg_dist_pt(px, pz, pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1])
                        if d < best:
                            best = d
        return best

    retained_roads = []
    removed_roads = []
    for r in existing_roads:
        if r["idx"] in gb_indices:
            ax, az = r["a"]; bx, bz = r["b"]
            mx, mz = (ax + bx) * 0.5, (az + bz) * 0.5
            d_art = max(
                min_dist_to_osm(ax + (bx - ax) * 0.25, az + (bz - az) * 0.25, osm_arterials, art_grid, ART_CELL, 150.0),
                min_dist_to_osm(mx, mz, osm_arterials, art_grid, ART_CELL, 150.0),
                min_dist_to_osm(ax + (bx - ax) * 0.75, az + (bz - az) * 0.75, osm_arterials, art_grid, ART_CELL, 150.0),
            )
            d_bus = min(
                min_dist_to_osm(mx, mz, osm_ways, bus_grid, BUS_CELL, 300.0),
                min_dist_to_osm(ax, az, osm_ways, bus_grid, BUS_CELL, 300.0),
                min_dist_to_osm(bx, bz, osm_ways, bus_grid, BUS_CELL, 300.0),
            )
            # Replace misaligned 99a391c roads along/near bus corridors (keep untouched far from bus routes)
            if d_art > 30.0 and d_bus <= 260.0:
                removed_roads.append(r)
                continue
        retained_roads.append(r)

    print(f"99a391c crooked car segments removed near bus corridors: {len(removed_roads)} / {len(gb_indices)} (kept {len(gb_indices) - len(removed_roads)})")

    new_roads = dedup_and_clip_against_existing(osm_ways, retained_roads, water_data)
    final_retained, final_new = snap_and_intersect_roads(new_roads, retained_roads)
    final_retained, final_new = bridge_route_gaps(final_retained, final_new, bms_cache, water_data, bounds)

    all_roads = final_retained + final_new
    new_places, unmatched = place_bus_stops(csv_stops, bms_cache, existing_places, max_place_id, all_roads, bounds)
    verify_connectivity(all_roads, existing_places + new_places, csv_routes)

    all_stop_ids = {p["stopId"] for p in existing_places if p["type"] == "버스정류장" and p["stopId"]} | {p["stopId"] for p in new_places}
    print("\nRoute stop coverage summary (all 39 routes):")
    for bno in sorted(csv_routes.keys()):
        ids = csv_routes[bno]
        on_map = sum(1 for sid in set(ids) if sid in all_stop_ids)
        print(f"  {bno:8s}: {on_map:3d} / {len(set(ids)):3d} unique stops placed")

    if "--preview" in sys.argv:
        render_preview_overlays(final_retained, removed_roads, final_new, existing_places, new_places, bms_cache)
    if "--apply" in sys.argv:
        apply_to_map_data(final_retained, final_new, existing_places, new_places)


if __name__ == "__main__":
    main()
