# 금호삼성래미안 11개 동 자리. 모델은 사용자가 만든 GLB(models/place_금호신당래미안NNN.glb, 1.56배)를 그대로 쓴다
# 축(px 두 점, 스카이뷰 지붕)의 가운데에 놓고, 102·302동만 모델이 그려진 방향과 실제 방향이 달라 90도 돌린다. dong_foot.json = 모델 밑면(m)
AX = {101: ((699, 834), (832, 727)), 102: ((869, 722), (955, 827)), 103: ((804, 967), (937, 864)), 104: ((717, 893), (759, 945)), 201: ((656, 1083), (759, 1002)), 202: ((521, 998), (591, 1086)), 203: ((535, 966), (640, 882)), 204: ((590, 790), (632, 844)), 301: ((562, 671), (628, 760)), 302: ((561, 634), (644, 565)), 303: ((717, 608), (786, 698))}
ROT = {102: 90, 302: 90}; SHIFT = {}                   # 도(위에서 보아 반시계), 자리 미세조정(raw)
_ft = json.load(open(os.path.join(HERE, 'dong_foot.json'))); TW = {}
for k, (a, b_) in AX.items():
    c = (np.array(D(*a)) + D(*b_)) / 2 + SHIFT.get(k, (0, 0)); t = radians(ROT.get(k, 0)); P = np.array(_ft[str(k)]) * S; x, z = P.T; TW[k] = dict(c=r1_(c), rot=ROT.get(k, 0), foot=Polygon(np.c_[c[0] + x * cos(t) + z * sin(t), c[1] - x * sin(t) + z * cos(t)]).buffer(0))
FOOT = unary_union([t['foot'] for t in TW.values()])
