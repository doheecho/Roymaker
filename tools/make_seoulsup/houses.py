# 서울숲길 주택가·가게 거리: 집마다 벽돌·창·옥상을 다르게, 이름난 가게는 지도 자리에 간판까지. python3 houses.py 출력폴더
from bld import *
SKY = cv2.imread('/home/claude/w/Sky.png') if os.path.exists('/home/claude/w/Sky.png') else None
ROOFC = os.path.join(HERE, 'roofs.json')
def roofcols(hs):
    if os.path.exists(ROOFC) and len(json.load(open(ROOFC))) == len(hs): return json.load(open(ROOFC))
    o = []
    for h in hs:
        b = h.buffer(-1.5); b = h if b.is_empty else b; x0, z0, x1, z1 = b.bounds; gx, gz = np.meshgrid(np.arange(x0, x1, .7), np.arange(z0, z1, .7)); k = shapely.contains_xy(b, gx, gz); j, i = ((gx[k] - CX) / CQ).astype(int), ((gz[k] - CZ) / CQ).astype(int); c = np.median(SKY[i, j][:, ::-1].astype(float) * 1.45 + 10, 0); o.append([int(min(255, v)) for v in c])
    json.dump(o, open(ROOFC, 'w')); return o
LIM = Polygon([(2052, 1040), (2100, 1060), (2120, 1140), (2230, 1146), (2235, 1150), (2240, 1205), (2330, 1222), (2352, 1180), (2354, 1146), (2392, 1126), (2480, 1010), (2500, 985), (2640, 1020), (2720, 1040), (2780, 1040), (2806, 1440), (2680, 1490), (2040, 1310)])
EXTRA = [Polygon([(2692, 1072), (2738, 1060), (2749, 1066), (2748, 1100), (2692, 1104)])]      # 무신사 스탠다드
ALLH = HOUSES + [e for e in EXTRA if not any(h.intersects(e.buffer(-3)) for h in HOUSES)]; 
def clean(L):                                             # 골목·필지 선이 잘못 잡힌 것, 부스러기를 뺀다
    o = []
    for h in L:
        if not LIM.contains(h.centroid): o.append(h); continue
        if h.intersection(ROAD_).area > h.area * .12: h = h.difference(ROAD_.buffer(.8)); h = max(geoms(h, .1) or [Polygon()], key=lambda g: g.area)
        if h.area < 75 or shapely.box(2715, 1182, 2790, 1236).contains(h.centroid) or h.buffer(-3.2).is_empty: continue
        if h.area / h.minimum_rotated_rectangle.area < .6 and h.area < 330: continue
        _, _, l_, w_ = frame(h)
        if (w_ < 13 and l_ > w_ * 3.6) or (h.area > 200 and h.buffer(-4.6).is_empty): continue
        if any(h.intersection(q).area > min(h.area, q.area) * .3 for q in o if q.intersects(h)): continue
        o.append(h)
    return o
ROAD_ = unary_union([r.line.buffer(r.w / 2 + r.sw) for r in GRADED]); n0 = len(ALLH); ALLH = clean(sorted(ALLH, key=lambda h: h.area if h.area < 900 else 1)); print('윤곽', n0, '→', len(ALLH))
FZ = Polygon([(2050 + x / 2, 1030 + y / 2) for x, y in ((135, 205), (560, 250), (800, 190), (870, 0), (1100, 0), (1240, 30), (1420, 560), (1430, 810), (1290, 800), (1240, 900), (1130, 872), (1010, 832), (880, 792), (800, 747), (740, 727), (640, 706), (440, 642), (330, 612), (200, 562), (58, 482))])
def fillers():                                            # 지도 글자에 가려 윤곽을 못 딴 빈 필지: 옆집 방향에 맞춰 보통 크기 집으로 채운다
    o = []; r = random.Random(12); T0 = shapely.STRtree(ALLH); big = unary_union([h.buffer(1.3, join_style=2) for h in ALLH])
    for p in PIECES:
        z = p.intersection(FZ).difference(HYUN.buffer(3)).difference(HY3.buffer(3)).difference(Polygon([(2376, 1000), (2492, 1000), (2492, 1126), (2376, 1126)])).difference(Polygon([(2700, 1180), (2790, 1180), (2790, 1262), (2716, 1262)])).difference(Polygon([(2640, 1440), (2810, 1440), (2810, 1620), (2640, 1620)])).buffer(-1.5)
        for g in geoms(z.difference(big), 120):
            hs = [ALLH[i] for i in T0.query(g.buffer(25))]
            if not hs: continue
            h = min(hs, key=lambda h: h.distance(g)); c = np.array(h.minimum_rotated_rectangle.exterior.coords); a = atan2(c[1][1] - c[0][1], c[1][0] - c[0][0]); q = affinity.rotate(g, -a, origin=(0, 0), use_radians=True); free = q; b = q.bounds
            for w, d in ((17, 15), (15, 17), (13, 14), (11, 13)):
                z_ = b[1]
                while z_ + d <= b[3]:
                    x = b[0]
                    while x + w <= b[2]:
                        t = shapely.box(x, z_, x + w, z_ + d)
                        if free.contains(t): o.append(affinity.rotate(t, a, origin=(0, 0), use_radians=True)); free = free.difference(t.buffer(1.3, join_style=2)); x += w
                        x += 1
                    z_ += 1
    return o
FIL = fillers(); print('채운 필지', len(FIL)); ALLH = ALLH + FIL
RC = roofcols(ALLH); ID = [i for i, h in enumerate(ALLH) if SITE.contains(h.centroid) and LIM.contains(h.centroid) and h.area / S / S > 18 and not HYUN.intersects(h.centroid) and not HY3.contains(h.centroid)]
# ── 가게: 이름, raw x, z, 종류(c 카페·빵, f 밥집, s 옷·잡화, v 편의점, x 그 밖), 간판 (글자, 글꼴, 바탕, 글자색), 가림막 색 ──
SH = [('묘사서울', 2126, 1164, 'c', '묘사', 'hahm', '#3a322b', '#f0e6d2'), ('메리노', 2159, 1156, 'c', 'merino', 'play', '#f2efe6', '#2f4a3a'), ('위켄드피크닉', 2097, 1217, 'c', 'WEEKEND PICNIC', 'osw', '#f4d35e', '#2b2b2b', '#e8b93a'), ('클레멘타인', 2130, 1213, 'c', 'Clementine', 'play', '#e9793a', '#fff6e8', '#e9793a'), ('미쁘동', 2177, 1211, 'f', '미쁘동', 'pen', '#2c2420', '#f5ead6'), ('암암리', 2176, 1250, 'f', '암암리', 'hahm', '#1f1f1f', '#e8d9b0'), ('라프레플루트', 2083, 1264, 'c', 'La Fraise Flûte', 'play', '#f6e4e2', '#b13a4a', '#d9727d'), ('플래드카페', 2143, 1292, 'c', 'PLAID', 'osw', '#1f3d35', '#f4efe2', '#1f3d35'), ('라시트포 안경원', 2194, 1280, 's', 'LASITPO', 'mont', '#f4f4f2', '#1c1c1c'), ('유즈풀아뜰리에', 2225, 1309, 's', 'USEFUL ATELIER', 'mont', '#e8e2d6', '#3a342c'), ('스페셜땡스투', 2238, 1225, 'c', 'special thanks to', 'play', '#ffffff', '#3b5ba5', '#3b5ba5'), ('피리어드', 2297, 1229, 'c', 'PERIOD.', 'mont', '#1b1b1b', '#ffffff'), ('엘몰리노', 2321, 1232, 'f', 'El Molino', 'play', '#c5382e', '#fff3d6', '#c5382e'), ('포토이즘박스', 2262, 1276, 's', 'photoism', 'mont', '#111111', '#ffffff'), ('아틀리에길', 2285, 1284, 's', '아틀리에 길', 'gowun', '#efe9dc', '#463b30'), ('픽베이크', 2288, 1313, 'c', 'PICK BAKE', 'osw', '#f0c9a8', '#5a2f1c', '#c98a5a'), ('어라운드데이', 2335, 1330, 'c', 'around day', 'play', '#dfe7dc', '#35523d', '#6c8c70'), ('포레스트서울숲', 2260, 1341, 'c', 'FOREST', 'mont', '#244534', '#f3efe2', '#244534'), ('차만다 성수', 2355, 1375, 'f', '차만다', 'bhs', '#f6f1e4', '#a8322a'), ('더커피 성수', 2401, 1329, 'c', 'THE COFFEE', 'mont', '#ffffff', '#111111'), ('맥코이 서울숲', 2416, 1288, 'c', 'McCOY', 'osw', '#20324a', '#f4e9cf'), ('연남토마', 2476, 1300, 'f', '연남토마', 'dohyeon', '#8c1f1f', '#fff2dc', '#8c1f1f'), ('밀카페우프', 2502, 1309, 'c', 'MILL CAFE OUF', 'play', '#f5efe0', '#6a4a2c'), ('핍스', 2495, 1326, 'f', "Pip's", 'play', '#2f5d8a', '#fff'), ('루에브르', 2442, 1338, 's', 'LOEUVRE', 'play', '#f7f5f0', '#1f1f1f'), ('크림라벨', 2477, 1383, 'c', 'CREAM LABEL', 'mont', '#fbf3df', '#a3622e', '#e5c48a'), ('성수한양교회', 2486, 1416, 'x', '성수한양교회', 'sans', '#ffffff', '#1d4a8c'), ('포셋 성수', 2342, 1159, 's', 'POSET', 'mont', '#f2f2ee', '#222222'), ('이구키즈 서울숲', 2390, 1153, 's', '29CM KIDS', 'mont', '#f6d9df', '#2a2a2a'), ('낫저스트북스', 2480, 1149, 's', 'NOT JUST BOOKS', 'mont', '#2b2b2b', '#f4f4f4'), ('제제', 2513, 1156, 'f', 'JEJE', 'bhs', '#1e6b45', '#fff6df', '#1e6b45'), ('아카이브앱크 아뜰리에', 2409, 1183, 's', 'ARCHIVEPKE', 'mont', '#efece4', '#2b2b2b'), ('소여름 전시회', 2500, 1191, 'x', '소여름', 'hahm', '#f3efe6', '#3f5f4a'), ('제스티살룬 성수', 2496, 1209, 'f', 'ZESTY SALOON', 'osw', '#f2b632', '#1e1e1e', '#f2b632'), ('어썸플러스', 2442, 1233, 'x', 'AWESOME PLUS', 'mont', '#26262a', '#f4f4f4'), ('작당모의 성수', 2485, 1280, 'c', '작당모의', 'hahm', '#4b3526', '#f2e4c8'), ('메쉬커피', 2497, 1114, 'c', 'mesh coffee', 'mont', '#f3f3ef', '#1d1d1d'), ('띠서울 플래그십스토어', 2497, 1054, 's', 'THEE SEOUL', 'mont', '#ffffff', '#202020'), ('퍼머넌트해비탯', 2566, 1047, 'c', 'PERMANENT HABITAT', 'mont', '#ddd8cc', '#33302a'), ('포도빵집', 2569, 1065, 'c', '포도빵집', 'jua', '#6b3f7a', '#fff4e0', '#6b3f7a'), ('씨엠엘앤코', 2524, 1069, 'x', 'CML&CO', 'mont', '#f2f2f2', '#222'), ('와드', 2592, 1095, 's', 'WARD', 'mont', '#1d1d1d', '#fff'), ('굿러너컴퍼니 서울숲점', 2546, 1110, 's', 'GOOD RUNNER COMPANY', 'osw', '#ffffff', '#e2442c'), ('아트오피스텔', 2528, 1108, 'x', '아트오피스텔', 'sans', '#e8e8e4', '#333333'), ('어데케이드', 2572, 1107, 's', 'A.DECADE', 'mont', '#2a2a2a', '#f4f4f4'), ('아오내순대', 2618, 1104, 'f', '아오내순대', 'bhs', '#b32020', '#ffffff', '#b32020'), ('발루토커피', 2637, 1103, 'c', 'VALUTO COFFEE', 'mont', '#234034', '#f5f0e0'), ('세인트폴 성수', 2649, 1062, 'c', 'SAINT PAUL', 'play', '#22365a', '#f5e8c8', '#22365a'), ('잔스포츠 플래그십스토어', 2647, 1080, 's', 'JANSPORT', 'osw', '#1f2a5a', '#ffffff'), ('무신사 스탠다드', 2721, 1084, 's', 'MUSINSA STANDARD', 'mont', '#ffffff', '#111111'), ('선므', 2525, 1168, 'f', '선므', 'hahm', '#22302a', '#efe6cf'), ('스시도쿠 더성수', 2580, 1186, 'f', '스시도쿠', 'bhs', '#1f2530', '#f0d9a8'), ('리치무드 성수쇼룸', 2622, 1199, 's', 'RICHMOOD', 'mont', '#efe8de', '#4a3a2c'), ('이든나인', 2647, 1217, 'x', 'EDEN9', 'mont', '#252a36', '#ffffff'), ('슈퍼말차 성수', 2670, 1218, 'c', 'SUPER MATCHA', 'mont', '#3f7d4e', '#ffffff', '#3f7d4e'), ('짬뽕위에더짬뽕', 2705, 1237, 'f', '짬뽕위에더짬뽕', 'bhs', '#c3261f', '#ffe9a8', '#c3261f'), ('이노웰', 2604, 1150, 'x', 'INNOWELL', 'mont', '#ffffff', '#2c6aa5'), ('프로젝트렌트 2호점', 2568, 1152, 's', 'PROJECT RENT 2', 'mont', '#ffffff', '#111111'), ('서울숲사우나 참숯가마', 2653, 1149, 'x', '서울숲사우나 참숯가마', 'bhs', '#d9412a', '#ffffff'), ('숯골', 2660, 1183, 'f', '숯골', 'bhs', '#2a211d', '#f29b3a'), ('성수상가', 2680, 1177, 'x', '성수상가', 'sans', '#2d5d9c', '#ffffff'), ('플필', 2727, 1149, 's', 'plfil', 'mont', '#1a1a1a', '#ffffff'), ('폭스빈티지', 2530, 1201, 's', 'FOX VINTAGE', 'osw', '#9a4a24', '#f6e7cd'), ('최가네샤브버섯칼국수', 2558, 1212, 'f', '최가네 샤브버섯칼국수', 'dohyeon', '#f5e6b8', '#7a1f16', '#7a1f16'), ('너즐', 2577, 1217, 'c', 'nuzzle', 'play', '#f0e3da', '#a0523a'), ('카페마트리', 2559, 1239, 'c', 'CAFE MATRI', 'play', '#e7ddcb', '#5a3c28', '#8a6a4a'), ('슈퍼이야이야 성수점', 2520, 1254, 'f', 'Super IYAIYA', 'osw', '#2f6fb0', '#ffffff', '#2f6fb0'), ('타크', 2540, 1260, 'c', 'TARK', 'mont', '#f6f3ea', '#1f1f1f'), ('베이바이허슬기 서울숲', 2497, 1244, 's', 'BABY HEOSEULGI', 'mont', '#f4e6ea', '#5a3a44'), ('미소빌딩', 2603, 1231, 'x', '미소빌딩', 'sans', '#d8d5cc', '#333333'), ('메종플레장', 2624, 1236, 's', 'Maison Plaisant', 'play', '#f4efe6', '#3a3a3a'), ('파사드서울숲', 2647, 1241, 'x', 'FACADE', 'mont', '#2c2c2c', '#f4f4f4'), ('금마철물', 2597, 1246, 'x', '금마철물', 'bhs', '#1e57a4', '#ffffff'), ('브이엔디 성수본점', 2687, 1258, 'f', 'V&D', 'play', '#402018', '#f2d7a0'), ('매니지먼트길', 2627, 1261, 'x', 'MANAGEMENT GHIL', 'mont', '#ffffff', '#1c1c1c'), ('메이드포독스', 2651, 1270, 's', 'MADE FOR DOGS', 'osw', '#f3c84a', '#2b2b2b'), ('호호식당', 2690, 1277, 'f', '호호식당', 'gowun', '#f6f0e2', '#3a2a1e'), ('콩카세 성수', 2709, 1268, 'f', 'CONCASSÉ', 'play', '#b8322a', '#fff1da', '#b8322a'), ('이마트24', 2713, 1292, 'v', 'emart24', 'mont', '#ffb81c', '#3b3b3b'), ('리브르티하우스 성수', 2573, 1274, 'c', 'LIVRE TEA HOUSE', 'play', '#33463a', '#efe4c8'), ('이리데센트', 2594, 1280, 'c', 'iridescent', 'play', '#eceaf4', '#5b5590'), ('우이즈 윤슬점', 2567, 1293, 's', 'WOOIZ', 'mont', '#1f2f3a', '#f4f4f4'), ('룩캐스트 서울숲아뜰리에', 2619, 1288, 's', 'LOOKAST', 'mont', '#f6f6f4', '#1a1a1a'), ('트롤비즈코리아', 2645, 1304, 's', 'TROLLBEADS', 'play', '#1b1b1b', '#e5cf9a'), ('이오김밥', 2611, 1310, 'f', '이오김밥', 'jua', '#f08a24', '#ffffff', '#f08a24'), ('안다미로팬케이크 성수', 2667, 1309, 'c', '안다미로 팬케이크', 'jua', '#fff3d2', '#a8561e', '#e0a040'), ('동빙고', 2687, 1315, 'c', '동빙고', 'hahm', '#f4f7fa', '#2a5a8c'), ('플레이버타운', 2564, 1315, 'f', 'FLAVOUR TOWN', 'osw', '#1f1f1f', '#f2c12e', '#c8322a'), ('난포', 2529, 1304, 'f', '난포', 'hahm', '#f1ebdd', '#2a2a2a'), ('다반', 2529, 1321, 'f', '다반', 'hahm', '#5a3d28', '#f3e6cc'), ('온량', 2632, 1323, 'f', '온량', 'hahm', '#24313a', '#f2e7d0'), ('성수스테이', 2515, 1335, 'x', '성수스테이', 'gowun', '#f5f2ea', '#3a3a3a'), ('샌드카베', 2573, 1335, 'c', 'SAND CAVE', 'osw', '#d9b98a', '#4a2f1a', '#b98a54'), ('틈결', 2603, 1329, 's', '틈결', 'gowun', '#ecebe6', '#3b3b3b'), ('유르트포레스트', 2710, 1327, 's', 'YURT FOREST', 'mont', '#ffffff', '#234a33'), ('블랙하우스 블랙컴뱃', 2506, 1355, 's', 'BLACK HOUSE', 'osw', '#0f0f0f', '#ffffff'), ('퍼먼트', 2538, 1370, 'c', 'FERMENT', 'mont', '#e8dcc4', '#5a3a20'), ('이구홈 서울숲', 2559, 1376, 's', '29CM HOME', 'mont', '#f3f3f0', '#222222'), ('밸류메이커스미디어', 2583, 1384, 'x', 'VALUE MAKERS', 'mont', '#1f3a6a', '#fff'), ('타입스', 2612, 1372, 'c', 'TYPES', 'mont', '#1c1c1c', '#f3f3ee'), ('GS25 서울숲', 2604, 1391, 'v', 'GS25', 'mont', '#0073cf', '#ffffff'), ('바넷리', 2679, 1360, 'c', 'BANNET LEE', 'play', '#f5ecec', '#8a3244'), ('버섯집', 2718, 1358, 'f', '버섯집', 'jua', '#f3ead4', '#7a4a24', '#a8703a'), ('성수지앵', 2744, 1362, 'c', '성수지앵', 'hahm', '#20304a', '#f6eed8'), ('소녀방앗간', 2718, 1381, 'f', '소녀방앗간', 'pen', '#f5efe0', '#3a3026'), ('이모나리', 2690, 1390, 'f', '이모나리', 'jua', '#d8482c', '#fff4dc', '#d8482c'), ('호과당', 2659, 1407, 'c', '호과당', 'hahm', '#f7f1e2', '#9a3a2a'), ('파르코', 2623, 1426, 'f', 'PARCO', 'play', '#1f5a3a', '#ffffff', '#1f5a3a'), ('하우스오브아프리콧', 2562, 1441, 's', 'HOUSE OF APRICOT', 'play', '#f5d2b0', '#6a3a20'), ('할머니의레시피', 2584, 1449, 'f', '할머니의 레시피', 'pen', '#fbf6e8', '#5a3a28', '#c8a070'), ('5TO7', 2616, 1465, 'c', '5TO7', 'osw', '#ffffff', '#1f1f1f'), ('성수베이킹스튜디오', 2676, 1446, 'c', 'SEONGSU BAKING STUDIO', 'mont', '#efe5d2', '#4a3020'), ('아트매틱컴퍼니', 2685, 1412, 'x', 'ARTMATIC', 'mont', '#20242c', '#fff'), ('리치안경원', 2743, 1278, 's', '리치안경원', 'sans', '#ffffff', '#1c4f9c'), ('수원원조갈비', 2753, 1293, 'f', '수원 원조갈비', 'bhs', '#8a1a14', '#ffe7b0', '#8a1a14'), ('서울숲누룽지통닭구이', 2764, 1314, 'f', '서울숲 누룽지통닭구이', 'bhs', '#e0731c', '#ffffff', '#e0731c'), ('GS더프레시', 2758, 1244, 'v', 'GS THE FRESH', 'mont', '#3c9a46', '#ffffff'), ('서프림', 2542, 1235, 's', '서프림', 'sans', '#2a86c8', '#fff'), ('장미맨숀', 2211, 1180, 's', '장미맨숀', 'bhs', '#f2e7d4', '#a8323a'), ('프레임몬타나', 2250, 1262, 's', 'FRAME MONTANA', 'mont', '#1d2a24', '#e8d6a8'), ('나바호', 2320, 1290, 's', 'NAVAHO', 'osw', '#7a3a22', '#f6e2bc'), ('포르트레', 2205, 1230, 's', 'Portré', 'play', '#f7f4ee', '#2a2a2a'), ('화포엠', 2425, 1365, 's', '화포엠', 'hahm', '#e9e4d8', '#3a3a34'), ('해브어웨일', 2362, 1318, 's', 'haveawhale', 'mont', '#e4eef4', '#1f4a6a')]
ST = dict(villa=(['br_red', 'br_red', 'br_org', 'br_brn', 'br_tan'], [None]), remodel=(['br_wht', 'stucco', 'conc', 'br_gry', 'br_drk', 'panelw', 'br_red', 'tilew'], [None]), metal=(['stucco', 'conc'], ['#e6e3d8', '#d4d8d6']))
GL = ('#8fa3b0', '#a3b6c1', '#7e929f', '#b3c6d0')
SG = Signs()
def shopfront(M, e, u0, u1, h, sh, r, wall, col):          # 1층 가게 앞(유리·문·간판·가림막)
    w = u1 - u0; k = sh[3] if sh else 'x'; fc = r.choice(['#2a2a2a', '#3a3a38', '#e9e6de', '#5a4232', '#2f4438']) if k != 'v' else '#e8e8e8'; it = {'c': r.choice((0, 3)), 'f': r.choice((0, 2)), 's': r.choice((1, 2, 3)), 'v': 1, 'x': 1}[k]; sb = .62 if w > 2.4 else .45; top = h - sb - .16; a, b = u0 + .18, u1 - .18; dr = min(1.0, (b - a) * .4); left = r.random() < .5; d0, d1 = (a, a + dr) if left else (b - dr, b); g0, g1 = (d1 + .08, b) if left else (a, d0 - .08); base = r.choice((.12, .45, .7)) if k != 'v' else .1
    e.rect(M, wall, u0, a, 0, h, 0, col); e.rect(M, wall, b, u1, 0, h, 0, col); e.rect(M, wall, a, b, top, h, 0, col); z = -.28
    e.rect(M, 'paint', a, b, 0, .04, z, '#77736a'); M.quads('pconc', [[e.p(a, .03, 0), e.p(b, .03, 0), e.p(b, .03, z), e.p(a, .03, z)], [e.p(a, top, z), e.p(b, top, z), e.p(b, top, 0), e.p(a, top, 0)], [e.p(a, 0, 0), e.p(a, 0, z), e.p(a, top, z), e.p(a, top, 0)], [e.p(b, 0, z), e.p(b, 0, 0), e.p(b, top, 0), e.p(b, top, z)]])
    if g1 - g0 > .3: e.rect(M, wall if base > .3 else 'paint', g0, g1, 0, base, z + .05, col if base > .3 else fc); n = max(1, round((g1 - g0) / 1.7)); U = np.linspace(g0, g1, n + 1); s0 = r.random(); uv = [[(s0 + (U[i] - g0) / 5, 1), (s0 + (U[i + 1] - g0) / 5, 1), (s0 + (U[i + 1] - g0) / 5, .02), (s0 + (U[i] - g0) / 5, .02)] for i in range(n)]; M.quads(f'shop{it}', np.stack([e.p(U[:-1], base, z), e.p(U[1:], base, z), e.p(U[1:], top, z), e.p(U[:-1], top, z)], 1), uv); e.box(M, 'paint', U - .03, U + .03, base, top, z, z + .07, fc, 'flr'); e.box(M, 'paint', g0, g1, [base - .03, top - .07], [base + .04, top], z, z + .08, fc, 'ftb')
    M.quads(f'shop{it}', [[e.p(d0, .05, z), e.p(d1, .05, z), e.p(d1, 2.15, z), e.p(d0, 2.15, z)]], [[(.4, .98), (.6, .98), (.6, .12), (.4, .12)]]); e.rect(M, 'glass', d0, d1, 2.15, top, z, GL[0]); e.box(M, 'paint', [d0 - .02, d1 - .05], [d0 + .05, d1 + .02], 0, top, z, z + .08, fc, 'flr'); e.box(M, 'paint', d0, d1, [.03, 2.1, top - .07], [.12, 2.2, top], z, z + .08, fc, 'ftb'); e.box(M, 'paint', (d1 - .16) if left else (d0 + .1), (d1 - .12) if left else (d0 + .14), .9, 1.5, z + .06, z + .14, '#c9a860', 'flr')
    if not sh: 
        if r.random() < .35: e.box(M, 'paint', a, b, top + .05, top + .05 + sb * .7, 0, .08, r.choice(['#3a3a38', '#e6e2d8', '#6a4a36', '#39564a']))
        return
    nm, _, _, _, tx, fo, bg, fg = sh[:8]; aw = sh[8] if len(sh) > 8 else None; sw = min(b - a, max(2.0, min(5.2, (b - a) * .92))); c = (a + b) / 2; grp = {'c': '카페·빵집', 'f': '식당', 's': '옷·잡화', 'v': '편의점', 'x': '그 밖'}[k]
    if aw:
        y1 = top + .1; D_ = 1.0; M.quads('metal', [[e.p(a, y1 - .45, D_), e.p(b, y1 - .45, D_), e.p(b, y1, .02), e.p(a, y1, .02)]], None, aw); M.quads('metal', [[e.p(b, y1 - .47, D_), e.p(a, y1 - .47, D_), e.p(a, y1 - .02, .02), e.p(b, y1 - .02, .02)]], None, mul(aw, .7)); e.rect(M, 'paint', a, b, y1 - .67, y1 - .45, D_, mul(aw, .92)); e.rect(M, 'paint', a, b, y1 - .67, y1 - .45, D_ - .01, mul(aw, .6), flip=True)
    y = top + .14; im = signim(sw, sb, bg, [(tx, fo, fg, (.03, .1, .97, .9))] if nm == tx or sw < 3 or any('가' <= q <= '힣' for q in tx) else [(tx, fo, fg, (.03, .08, .74, .92), 'l'), (nm, 'med', fg, (.74, .3, .98, .72), 'r')]); e.box(M, 'paint', c - sw / 2, c + sw / 2, y, y + sb, 0, .1, bg); SG.add(nm, nm, grp, im, sw, sb, e, c - sw / 2, y, .115)
    if r.random() < .75:                                  # 돌출 간판
        q = r.choice((.5, .6, .7)); ux = a - .05 if left else b + .05; v = h + .25; im2 = signim(q, q, bg, [(nm.split()[0][:3] if len(nm.split()[0]) > 4 else nm.split()[0], 'sans' if fo in ('mont', 'osw', 'play') else fo, fg, (.08, .15, .92, .85))], fg); A, B_ = e.p(ux, v, .25), e.p(ux, v, .25 + q); e1 = Edge((A[0], A[2]), (B_[0], B_[2]), e.y); e2 = Edge((B_[0], B_[2]), (A[0], A[2]), e.y); M.box('paint', ((A[0] + B_[0]) / 2, (A[2] + B_[2]) / 2), (e.n[0], e.n[1]), q, .1, e.y + v, e.y + v + q, bg); M.bar('paint', tuple(e.p(ux, v + q * .8, 0)), tuple(e.p(ux, v + q * .8, .26)), .04, '#333333'); SG.add(nm + ' 돌출', nm + ' 돌출 간판', grp, im2, q, q, e1, 0, v, .06); SG.add(nm + ' 돌출', nm + ' 돌출 간판', grp, im2, q, q, e2, 0, v, .06)
    if k in 'cf' and r.random() < .7:                     # 입간판·화분·의자
        x = e.p(g0 + .4 if left else g1 - .4, 0, .55); M.box('paint', (x[0], x[2]), e.t, .5, .06, x[1], x[1] + .85, '#2c2c2a'); M.box('paint', (x[0], x[2]), e.t, .42, .08, x[1] + .12, x[1] + .78, r.choice(['#3f4a44', '#f0ead8']))
    if r.random() < .6: x = e.p(a + .15 if not left else b - .15, 0, .4); M.cyl('paint', x[0], x[2], x[1], x[1] + .42, .16, .22, 8, r.choice(['#b0603c', '#d8d4ca', '#4a4a48'])); M.bush(x[0], x[2], x[1] + .4, .32)
NEAR = shapely.STRtree(ALLH)
def regular(h):                                           # 지도에서 딴 윤곽의 잘린 모서리를 반듯하게(직각) 편다
    m = h.minimum_rotated_rectangle; c = np.array(m.exterior.coords); a = atan2(c[1][1] - c[0][1], c[1][0] - c[0][0]); q = affinity.rotate(h, -a, origin=(0, 0), use_radians=True)
    if h.area / m.area > .84: f = sqrt(h.area / m.area); return affinity.scale(m, f ** .5, f ** .5)
    P = list(q.simplify(1.7).exterior.coords); E = []
    for p, w in zip(P, P[1:]):
        dx, dz = w[0] - p[0], w[1] - p[1]; k = 'h' if abs(dx) >= abs(dz) else 'v'; l = max(abs(dx), abs(dz)); v = (p[1] + w[1]) / 2 if k == 'h' else (p[0] + w[0]) / 2
        if E and E[-1][0] == k: E[-1] = (k, (E[-1][1] * E[-1][2] + v * l) / (E[-1][2] + l), E[-1][2] + l)
        else: E.append((k, v, l))
    if len(E) > 1 and E[0][0] == E[-1][0]: a_, b_ = E[0], E.pop(); E[0] = (a_[0], (a_[1] * a_[2] + b_[1] * b_[2]) / (a_[2] + b_[2]), a_[2] + b_[2])
    V = [((w[1], p[1]) if p[0] == 'h' else (p[1], w[1])) for p, w in zip(E, E[1:] + E[:1])]
    if len(V) >= 4:
        o = Polygon(V).buffer(0)
        if o.geom_type == 'Polygon' and o.is_valid and o.intersection(q).area / max(1e-6, o.union(q).area) > .78: return affinity.rotate(o.simplify(.05), a, origin=(0, 0), use_radians=True)
    return h.simplify(1.7)
def house(M, i, shops, r):
    h = regular(ALLH[i]).buffer(-.25, join_style=2); h = max(geoms(h, 1), key=lambda g: g.area); A = h.area / S / S; P = mring(h); c = h.representative_point(); y0 = gy(c.x, c.y); rc = RC[i]; R_, G_, B_ = rc; green = G_ > R_ + 9 and G_ > B_ - 4; blue = B_ > R_ + 18; white = min(rc) > 176; red = R_ > B_ + 42
    if A > 320: nf = r.choice((4, 5, 5, 6))
    elif A > 130: nf = r.choice((3, 4, 4, 5))
    elif A > 70: nf = r.choice((2, 3, 3, 4))
    else: nf = r.choice((1, 2, 2, 3))
    big = next((s for s in shops if s[0] in BIGH), None)
    if big: nf = BIGH[big[0]]
    st = 'villa' if (green or red or r.random() < .48) else 'metal' if blue and A < 200 else 'remodel'; wm = r.choice(ST[st][0]); wc = r.choice(ST[st][1]); wc = r.choice(['#ffffff', '#e8e2d4', '#d8dcd8', '#cfc8ba', '#b8bcbb']) if wm in ('stucco',) else wc; f1 = 3.3 if shops or A > 200 else 2.9; fh = 2.85 if A < 320 else 3.3; sill = '#d9d4c8' if st == 'villa' else None; fr = r.choice(['#e9e9e5', '#d8d8d4']) if st == 'villa' else r.choice(['#2c2e30', '#3a3c3e', '#eceae4']); W_ = r.choice((1.5, 1.8, 2.1)) if st == 'villa' else r.choice((1.6, 2.2, 2.8)); E = ring_edges(P, y0 - .1); H_ = f1 + (nf - 1) * fh; inf = []
    for e in E:
        m = e.p(e.L / 2, 0, 0); mx, mz = m[0] * S + OX, m[2] * S + OZ; nx, nz = e.n; L_ = LineString([(mx + nx * .7, mz + nz * .7), (mx + nx * 2.2, mz + nz * 2.2)]); blk = any(j != i and ALLH[j].intersects(L_) for j in NEAR.query(L_)); d = Point(mx + nx * 1.5, mz + nz * 1.5).distance(ROAD_); inf.append((e, blk, d))
    face = sorted([(e.L - d * .55 + (0 if d < 5 else -20), k) for k, (e, b, d) in enumerate(inf) if not b and e.L > 1.6], reverse=True); fk = [k for v, k in face if inf[k][2] < 7] or [k for v, k in face[:1]]; cafe = {}
    if shops:                                             # 가게를 앞면에 나눠 넣는다
        for s in shops:
            p = np.array((X(s[1]), Z(s[2]))); q = sorted(fk[:3], key=lambda k: np.linalg.norm((inf[k][0].a + inf[k][0].b) / 2 - p) - inf[k][0].L * .5); cafe.setdefault(q[0] if q else 0, []).append(s)
    elif fk and r.random() < .6 and inf[fk[0]][2] < 5 and nf > 1: cafe[fk[0]] = [None]
    dk = fk[0] if fk else 0
    for k, (e, blk, d) in enumerate(inf):
        if k in cafe:
            L_ = cafe[k]; n = len(L_); pad = 1.3 if (k == dk and e.L > 5.5) else .15; w = (e.L - pad - .15) / n; w = min(w, 8.); e.rect(M, wm, 0, .15, 0, f1, 0, wc); [shopfront(M, e, .15 + j * w, .15 + (j + 1) * w, f1, s, r, wm, wc) for j, s in enumerate(sorted(L_, key=lambda s: 0 if s is None else (X(s[1]) - e.a[0]) * e.t[0] + (Z(s[2]) - e.a[1]) * e.t[1]))]; u = .15 + n * w
            if e.L - u > 1.1: e.holes(M, wm, [(u + .1, u + 1.05)], [(0.02, 2.2)], 0, f1, wc, .2, ('#3a3f42',), '#4a4a48', .06, 0, u=(u, e.L))
            else: e.rect(M, wm, u, e.L, 0, f1, 0, wc)
        elif blk or e.L < 1.7: e.rect(M, wm, 0, e.L, 0, f1, 0, wc)
        elif k == dk and e.L > 2.2: q = e.L * r.uniform(.3, .6); e.rect(M, wm, 0, q - .7, 0, f1, 0, wc); e.holes(M, wm, [(q - .5, q + .5)], [(.02, 2.15)], 0, f1, wc, .25, (r.choice(['#6a4a36', '#3a4a44', '#8a8f92']),), '#50504c', .07, 0, u=(q - .7, q + .7)); e.holes(M, wm, [(q + .7 + a, q + .7 + b) for a, b in bays(e.L - q - .7, 1.3, 1.1)], [(1.0, 2.2)], 0, f1, wc, .14, GL, fr, sill=sill, u=(q + .7, e.L))
        else: e.holes(M, wm, bays(e.L, min(W_, 1.5), 1.2), [(1.0, 2.2)], 0, f1, wc, .14, GL, fr, sill=sill)
        if nf > 1:
            if blk or e.L < 1.5: e.rect(M, wm, 0, e.L, f1, H_, 0, wc)
            else: big_ = st == 'remodel' and k in fk[:1]; v0, v1 = (.35, 2.45) if big_ else (.85, 2.25); e.holes(M, wm, bays(e.L, W_, r.choice((.9, 1.3)) if not big_ else .5, .45), [(f1 + j * fh + v0, f1 + j * fh + v1) for j in range(nf - 1)], f1, H_, wc, .16, GL, fr, mull=1, rail=.3 if big_ else 0, sill=sill)
        if st == 'villa' and e.L > 1: e.box(M, 'paint', -.03, e.L + .03, [f1 + j * fh - .1 for j in range(nf)], [f1 + j * fh + .08 for j in range(nf)], 0, .05, '#cfc8ba', 'ftb')
        if k in fk[:1] and st == 'villa' and nf > 2 and e.L > 6 and r.random() < .5:            # 발코니
            a, b = e.L * .5, e.L - .5
            for j in range(1, nf): v = f1 + (j - 1) * fh; e.box(M, 'paint', a, b, v - .02, v + .1, 0, 1.1, '#cfc8ba'); q = [e.p(a + .05, 0, .05), e.p(a + .05, 0, 1.05), e.p(b - .05, 0, 1.05), e.p(b - .05, 0, .05)]; railing(M, [(t[0], t[2]) for t in q], e.y + v + .1, .95, '#b9bdbd', .22)
        if not blk and e.L > 3 and r.random() < .5:       # 실외기·가스관
            v = f1 + (r.randint(0, max(0, nf - 2))) * fh + .1; u = r.uniform(.3, e.L - 1.2); e.box(M, 'paint', u, u + .8, v, v + .58, .05, .36, '#e2e2dc'); e.rect(M, 'paint', u + .12, u + .56, v + .08, v + .5, .365, '#8b8f90'); u = r.choice((.25, e.L - .25)); M.bar('paint', tuple(e.p(u, .3, .08)), tuple(e.p(u, H_ - .4, .08)), .05, '#c9b04a' if st == 'villa' else '#b0b0ac')
    hp = 1.0 if nf > 1 else .5; [e.rect(M, wm, 0, e.L, H_, H_ + hp, 0, wc) for e in E]; rf = ('roofg', '#%02x%02x%02x' % tuple(int(min(255, 150 + v * .5)) for v in rc)) if green else ('tile', '#%02x%02x%02x' % tuple(rc)) if (blue or red) else ('roofw', '#%02x%02x%02x' % tuple(int(min(255, 70 + v * .8)) for v in rc)); parapet(M, P, y0 - .1 + H_, hp, wm, wc, '#d6d2c8', .2, rf); g = Polygon(P).buffer(0); yt = y0 - .1 + H_
    if nf > 1 and A > 45:
        q = g.buffer(-1.2); e = max(E, key=lambda e: e.L)
        if not q.is_empty:
            c_ = np.array(q.representative_point().coords[0]); w = min(3.2, sqrt(A) * .33); t = c_ - e.n * 0; b = shapely.box(-w / 2, -w * .4, w / 2, w * .4); M.box(wm, t, e.t, w, w * .8, yt, yt + 2.5, wc); M.box('paint', t, e.t, w + .3, w * .8 + .3, yt + 2.5, yt + 2.65, '#cfccc4'); d = t + e.n * (w * .4 + .02); M.box('paint', d, e.t, .85, .04, yt + .05, yt + 2.05, '#7a8487')
            if r.random() < .5 and A > 70: u = t + e.t * (w / 2 + .9); (M.cyl('paint', u[0], u[1], yt + .1, yt + 1.5, .55, .5, 10, r.choice(['#e0b93c', '#3f74b0', '#d8dadb'])) if g.contains(Point(u).buffer(.6)) else None)
    if white and st != 'metal' and A > 80 and r.random() < .5:
        for _ in range(4):
            x, z_ = r.uniform(*sorted((g.bounds[0], g.bounds[2]))), r.uniform(*sorted((g.bounds[1], g.bounds[3])))
            if g.buffer(-1.3).contains(Point(x, z_)): M.box('paint', (x, z_), E[0].t, 1.0, .8, yt + .1, yt + 1.1, '#dcdcd6')
LABEL = {'소녀방앗간', '제제', '아오내순대', '메쉬커피', '난포', '호호식당', '버섯집', '무신사 스탠다드', '포도빵집', '브이엔디 성수본점', '세인트폴 성수', '슈퍼말차 성수', '이오김밥', '다반', '최가네샤브버섯칼국수', '할머니의레시피', '수원원조갈비', '서울숲누룽지통닭구이', '밀카페우프', '묘사서울', '맥코이 서울숲', '성수한양교회'}      # 지도 이름표를 다는 곳(나머지는 간판만)
BIGH = {'무신사 스탠다드': 4, '플필': 6, '서울숲사우나 참숯가마': 6, '성수상가': 4, '프로젝트렌트 2호점': 4, '이노웰': 5, '성수한양교회': 4}
def assign():
    O_ = {i: [] for i in ID}; hs = [ALLH[i] for i in ID]; t = shapely.STRtree(hs); cnt = {}
    for s in SH:
        p = Point(s[1], s[2]); d = sorted([(hs[j].distance(p) + cnt.get(ID[j], 0) * 3.5 + (3 if hs[j].distance(ROAD_) > 5 else 0) + (2 if hs[j].area < 90 else 0), ID[j]) for j in t.query(p.buffer(34))]); 
        if not d or d[0][0] > 30: print('못 놓은 가게', s[0]); continue
        O_[d[0][1]].append(s); cnt[d[0][1]] = cnt.get(d[0][1], 0) + 1
    return O_
def run(o=OUT):
    O_ = assign(); M0 = {}; GRP = {}
    for i in ID: c = ALLH[i].centroid; k = ('서' if c.x < 2290 else '가운데' if c.x < 2490 else '동') + ('북' if c.y < 1115 else '중' if c.y < 1255 + (c.x - 2490) * .0 else '남'); k = '가운데중' if k == '가운데북' else '서중' if k == '서북' else k; GRP.setdefault(k, []).append(i)
    for k, L_ in GRP.items():
        M = Mesh(len(k) * 7 + len(L_)); r = random.Random(len(L_) * 31 + 7); [house(M, i, O_[i], r) for i in L_]; u = unary_union([ALLH[i] for i in L_]); save(M, '서울숲길집_' + k, orig(PIECE_of(u.centroid)))
    M = Mesh(1); SG.build(M); ox = save(M, '서울숲길간판', orig(piece(2540, 1290) or PIECES[5])); cv = lambda a: [*[round(float(q), 2) for q in (k2v((a[0] * S + OX, a[2] * S + OZ)) - ox) / SV], round(a[1] * S / SV, 2)]
    for s in SG.slots.values(): s['at'] = [[(c := cv(a))[0], c[2], c[1], a[3], a[4]] for a in s['at']]
    json.dump(SG.slots, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False)
def PIECE_of(c): return min((p for p in PIECES if p.area > 2000), key=lambda p: p.distance(c) + p.area * 1e-6)
if __name__ == '__main__': run()
