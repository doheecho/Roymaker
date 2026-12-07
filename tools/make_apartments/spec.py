# 극동미라주~신당역 길가 아파트 — 위성사진(지형 GLB 우리집 조각, 약 1.9 raw/px)에서 따낸 배치. 단위 raw.
# 각 동: 가운데(x,z), 긴 축 방향(ang: (cos a, sin a) in x-z, 도), 모양, 크기, 층수
import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity

def slab(L, W, cores=True):
    g = box(-L/2, -W/2, L/2, W/2)
    if cores:  # 뒤쪽(-z) 계단실 돌출
        n = max(2, round(L/30))
        for i in range(n):
            cx = -L/2 + L*(i+0.5)/n
            g = g.union(box(cx-3.5, -W/2-3.5, cx+3.5, -W/2+0.5))
        # 앞쪽 발코니 들쭉날쭉(세대 경계 오목)
        k = max(2, round(L/12))
        for i in range(1, k):
            x = -L/2 + L*i/k
            g = g.difference(box(x-0.9, W/2-1.6, x+0.9, W/2+0.1))
    return g
def rowtower(L, W):
    # 탑상형 여러 동을 이어 붙인 줄(지그재그)
    n = max(2, round(L/22)); u = L/n; parts = []
    for i in range(n):
        cx = -L/2 + u*(i+0.5); dz = 2.5 if i % 2 else -2.5
        parts.append(box(cx-u/2-0.5, -W/2+dz, cx+u/2+0.5, W/2+dz))
    return unary_union(parts).buffer(1.2, join_style=2).buffer(-1.2, join_style=2)
def ytower(S, rot=0):
    # 래미안식 Y자(세 갈래) 탑상형
    arm = box(0, -6.8, S/2, 6.8); parts = [Polygon([(math.cos(math.radians(a))*8, math.sin(math.radians(a))*8) for a in range(0,360,60)])]
    for k in range(3): parts.append(affinity.rotate(arm, rot + 90 + k*120, origin=(0,0)))
    return unary_union(parts).buffer(2.5).buffer(-2.5)
def point(S):
    # 모서리를 깎은 정사각 탑상형
    c = S*0.18
    return Polygon([(-S/2+c,-S/2),(S/2-c,-S/2),(S/2,-S/2+c),(S/2,S/2-c),(S/2-c,S/2),(-S/2+c,S/2),(-S/2,S/2-c),(-S/2,-S/2+c)])

STY = {
  "raemian": dict(wall=[0.95,0.94,0.91], base=[0.80,0.78,0.74], top=[0.55,0.60,0.66], roof=[0.62,0.63,0.62], crown=True),
  "green":   dict(wall=[0.91,0.87,0.79], base=[0.74,0.70,0.62], top=[0.86,0.82,0.74], roof=[0.33,0.62,0.53], crown=False),
  "xi":      dict(wall=[0.94,0.93,0.90], base=[0.70,0.70,0.70], top=[0.36,0.38,0.41], roof=[0.60,0.60,0.60], crown=True),
  "yubora":  dict(wall=[0.93,0.91,0.87], base=[0.72,0.68,0.62], top=[0.42,0.44,0.47], roof=[0.60,0.60,0.60], crown=True),
}
B = []
def add(cx, name, style, x, z, shape, ang, floors, label=False):
    B.append(dict(cx=cx, name=name, style=style, x=x, z=z, poly=list(shape.exterior.coords)[:-1], ang=ang, floors=floors, label=label))

# 래미안신당하이베르 — 탑상형 Y자 동(T) + 탑상형을 이은 줄(R)
R = "래미안신당하이베르"
for i,(x,z,ang,L,W) in enumerate([(-340,-1248,-8,76,24),(-235,-1240,0,69,24),(-350,-1155,0,95,22),(-273,-1136,0,47,22),(-224,-1138,0,43,20)]):
    add("raemian", R, "raemian", x, z, rowtower(L, W), ang, 15)
add("raemian", R, "raemian", -283, -1215, rowtower(89, 24), 90, 15)
for (x,z,rot) in [(-420,-1222,0),(-425,-1127,20),(-69,-1402,0),(-60,-1344,10),(-55,-1271,0),(-65,-1211,-10),(-108,-1274,30),(-136,-1219,0),(-158,-1133,15)]:
    add("raemian", R, "raemian", x, z, ytower(42, rot), 0, 20)
# 라벨은 단지 가운데 동 하나만
B[[i for i,b in enumerate(B) if b['x']==-136][0]]['label'] = True

# 초록 지붕 판상형 단지(이름은 지도에서 확인 못 함)
G = ""
for (x,z,ang,L,W) in [(-349,-1036,0,91,22),(-230,-1035,0,82,22),(-163,-966,90,108,20),(-431,-969,0,82,22),(-375,-931,90,65,20),
                      (-288,-970,90,56,20),(-219,-934,0,100,22),(-338,-895,0,78,22),(-280,-877,90,50,20),(-498,-915,90,91,22),
                      (-560,-970,90,47,24),(-430,-864,0,65,20)]:
    add("green", G, "green", x, z, slab(L, W), ang, 15)

# 왕십리자이 — 판상형(사선 배치)
X = "왕십리자이"
for (x,z,ang,L) in [(61,-1206,-40,86),(42,-1115,-33,87),(42,-1027,-24,97),(119,-981,30,102),(187,-950,-20,75),(30,-897,30,70),(120,-882,-20,70)]:
    add("xi", X, "xi", x, z, slab(L, 20), ang, 20)
B[[i for i,b in enumerate(B) if b['x']==42 and b['z']==-1115][0]]['label'] = True

# 신당파인힐하나유보라 — 탑상형 4동(2호선 길가)
Y = "신당파인힐하나유보라"
for (x,z) in [(-45,-1935),(-16,-1935),(38,-1915),(70,-1915)]:
    add("yubora", Y, "yubora", x, z, point(24), 0, 23)
B[-2]['label'] = True

PRE = {"raemian": "신당하이베르", "green": "신당판상", "xi": "왕십리자이", "yubora": "신당유보라"}
cnt = {}
for b in B:
    cnt[b['cx']] = cnt.get(b['cx'], 0) + 1
    b['fileName'] = f"{PRE[b['cx']]}_{cnt[b['cx']]:02d}"
json.dump(dict(styles=STY, buildings=B), open('spec.json','w'), ensure_ascii=False)
print(len(B))
