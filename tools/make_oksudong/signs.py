# 간판·글자 — 간판 GLB 하나(재질 s_… 하나가 간판 하나). 상호는 카카오맵·로드뷰에서 읽은 글자, 로고 도안은 그리지 않고 비워 둔다(편집기에서 그림을 넣는다)
from landmarks import *
SG = Mesh(); NAMES = {}
def mk(k, title, lines, bg, fg, w, h, fnt=FB, sub_=None, mask=False, left=None):
    """w×h m 간판 그림. lines: 글자. left: 왼쪽 로고 자리 너비 비율(비워 둔다)"""
    n = 's_' + k; NAMES[n] = title; px = 128 if w < 5 else 96; W_, H_ = min(1024, int(w * px)), int(min(1024, w * px) * h / w)
    @tex(n, (1, 1), .55, 0, 'mask' if mask else None, q=101)
    def _():
        i = Image.new('RGBA' if mask else 'RGB', (W_, H_), (hx(fg) + (0,)) if mask else hx(bg)); d = D(i); x0 = W_ * (left or 0); av = W_ - x0
        if lines and H_ > W_ * 1.4:                     # 세로 푯말
            f = font(min(W_ * .6, H_ * .9 / len(lines)), fnt); [d.text((W_ / 2, H_ * (.05 + .9 * (i_ + .5) / len(lines))), c_, font=f, fill=hx(fg), anchor='mm') for i_, c_ in enumerate(lines)]
        elif lines:
            s_ = H_ * (.66 if not sub_ else .5)
            while font(s_, fnt).getlength(lines) > av * .9: s_ *= .95
            f = font(s_, fnt); y = H_ * (.48 if not sub_ else .38); d.text((x0 + av / 2, y), lines, font=f, fill=hx(fg) + ((255,) if mask else ()), anchor='mm')
            if sub_: d.text((x0 + av / 2, H_ * .8), sub_, font=font(H_ * .22, FB), fill=hx(fg) + ((255,) if mask else ()), anchor='mm')
        if not mask and bg != fg: d.rectangle((0, 0, W_ - 1, H_ - 1), outline=shade(bg, .7), width=max(1, H_ // 40))
        return i
    return n
def put(F, n, c, y, w, h, off=.08, back=True, two=False):
    F.face(n, c - w / 2, c + w / 2, y, y + h, off, (0, 1, 0, 1))
    if back and MAT[n]['alpha'] is None: F.box('conc0', c - w / 2, c + w / 2, y, y + h, 0, off - .01, '#4c4d4e', 'lrtd')
    if two: G = Frame(F.M, F.p(c + w / 2, 0, -.0), tuple(-F.r)); G.face(n, 0, w, y, y + h, off, (0, 1, 0, 1))
USED = {}
def _fix(B):                                              # 앞벽이 너무 짧으면 길에서 가까운 긴 벽으로
    el = lambda e: hypot(e[0][0] - e[1][0], e[0][1] - e[1][1])
    if el(B['E'][B['f']]) < 2.6:
        c = [i for i, e in enumerate(B['E']) if el(e) > 3.2]
        if c: B['f'] = min(c, key=lambda i: ROADS_.distance(Point((B['E'][i][0][0] + B['E'][i][1][0]) / 2, (B['E'][i][0][1] + B['E'][i][1][1]) / 2)))
def shop(k, title, txt, p, bg, fg, fl=1, w=None, h=.62, sub_=None, fnt=FB, t=d1, left=None):      # 지도 이름표에서 가장 가까운 집의 길 쪽 벽에 단다
    B = near_b(t(*p)); u = USED.setdefault(B['i'], []); _fix(B) if not u else None; a, b = B['E'][B['f']]; F = wall(SG, a, b, B['h'] / S + .12); w = w or min(4.6, max(2.2, .62 * len(txt) + .9)); w = min(w, F.L - .3); ps = L(t(*p)); c = float(np.clip((ps[0] - a[0]) * F.r[0] + (ps[1] - a[1]) * F.r[1], w / 2 + .15, F.L - w / 2 - .15)); y = 2.72 if fl == 1 else 2.85 * (fl - 1) - .08
    while any(abs(c - c_) < (w + w_) / 2 + .1 and abs(y - y_) < .7 for c_, w_, y_ in u):
        y += .72
    u.append((c, w, y)); n = mk(k, title, txt, bg, fg, w, h, fnt, sub_, left=left); put(F, n, c, y, w, h, .2 if fl == 1 and y < 3.4 else .16)
    if fl == 1: B['shops'].append(k)
def free(k, title, txt, p0, p1, y, h, bg, fg, mask=False, fnt=FB, sub_=None, off=.1, post=False, ys=None, left=None, two=False):        # px 두 점 사이(밖에서 볼 때 왼→오른쪽)
    a, b = L(p0), L(p1); gy = (g1(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) if ys is None else ys) / S; F = wall(SG, a, b, gy); n = mk(k, title, txt, bg, fg, F.L, h, fnt, sub_, mask, left); put(F, n, F.L / 2, y, F.L, h, off, two=two)
    if post: [F.cyl('metal', x, 0, -.3, y + h, .07, n=6, col='#70767a') for x in (.15, F.L - .15)]
def onwall(k, title, txt, g, toward, y, h, w, bg, fg, mask=True, yb=0., off=.14, c=.5, fnt=FB, left=None):     # 건물 윤곽에서 toward(px)를 보는 벽
    q = L(toward); best = max(edges(g), key=lambda e: (lambda F: (F.n @ (np.array(q) - ((e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2)) / hypot(*(np.array(q) - ((e[0][0] + e[1][0]) / 2, (e[0][1] + e[1][1]) / 2)))) * min(F.L, 12))(wall(SG, e[0], e[1]))); F = wall(SG, best[0], best[1], yb / S); w = min(w, F.L - .4); n = mk(k, title, txt, bg, fg, w, h, fnt, None, mask, left); put(F, n, min(max(F.L * c, w / 2 + .2), F.L - w / 2 - .2), y, w, h, off)
def all_signs():
    W_, K_ = '#ffffff', '#1f2022'
    # 한림말3길·한림말1길·5길 가게
    for q in (('oaje', '오아제', '오아제', (1844, 408), '#f1ede2', '#3a332c'), ('chak', '착한몸한의원', '착한몸한의원', (1809, 413), '#2e6b4f', W_, 2), ('gimbap', '옥정김밥', '옥정김밥', (1880, 491), '#e3b62c', '#4a1f12'), ('pizza', '옥수동화덕피자', '옥수동화덕피자', (1805, 507), '#7b2f22', '#f5e6c4'), ('jade', '제이드앤워터', 'JADE & WATER', (1845, 683), '#23433c', '#e5ddc6'), ('nub', '누브아', '누브아', (1936, 717), '#ece6df', '#5a4038'), ('bean', '빈플래토', 'BEAN PLATEAU', (2102, 659), '#2c2825', '#e9d7b4'), ('bake', '베이크베이크', 'bake bake', (1858, 717), '#f4e7cf', '#8a4b2a'), ('dong', '동보성', '동보성', (2039, 745), '#a3261f', '#f6dc7a'), ('cu2', 'CU(한림말1길)', 'CU', (2128, 730), '#6f4a9a', W_), ('sev1', '세븐일레븐(한림말3길)', '7-ELEVEN', (1970, 795), '#f4f4f0', '#1f7a4a'), ('phar', '어울림온누리약국', '어울림온누리약국', (2112, 784), '#2b8a52', W_), ('daham', '다함피지컬', '다함피지컬', (2145, 860), '#2b2f38', W_, 2), ('cham', '옥수참치', '옥수참치', (2057, 859), '#1f2f4a', '#f0d27a'), ('umma', '엄마밥상', '엄마밥상', (1878, 870), '#c75a26', W_), ('chika', '치카이라멘', '치카이라멘', (1836, 876), '#2a2624', '#f0e0c0'),
              ('pila', 'ST PT 앤 필라테스', 'ST PT & PILATES', (2068, 924), '#33373d', W_, 2), ('corner', '더코너키친', 'THE CORNER KITCHEN', (2121, 1010), '#3a2a20', '#f2dfb6'), ('lotto', '옥수역복권방', '복권 로또', (2149, 1096), '#f2c61f', '#b0281f'), ('pari', '파리바게뜨', 'PARIS BAGUETTE', (2228, 1066), '#1f3f7a', W_), ('hana', '하나은행', '하나은행', (2207, 1111), '#0f8a7c', W_), ('yg', '영광교회', '영광교회', (2106, 612), '#f4f2ec', '#3a3f58', 2), ('climb', '손정준스포츠클라이밍연구소', '손정준 스포츠클라이밍', (2099, 510), '#2b3a4a', '#f2c24a', 2), ('jongno', '종로계기산업', '종로계기산업', (2095, 370), '#e9e9e5', '#27406a'), ('pt', '뭉트니스PT', '뭉트니스 PT', (1934, 329), '#1d1d20', '#f0c531', 2), ('barber', '대성이발관', '대성이발관', (1979, 270), '#e9ece9', '#1f4a8a'), ('seed', '씥', '씥', (2023, 245), '#332c26', '#efe2c6'), ('bans', '반석교회', '반석교회', (2003, 775), '#8a4aa0', '#e9f2d0'), ('ediya', '이디야커피', 'EDIYA COFFEE', (2210, 992), '#e9ecef', '#26407a'), ('gold', '금빛부동산', '금빛부동산', (1850, 470), '#2b2b2b', '#f0c94a')):
        shop(q[0], q[1], q[2], q[3], q[4], q[5], *(q[6:7] or (1,)))
    # 한림말길
    for q in (('takgu', '옥수행복탁구장', '옥수행복탁구장', (1635, 1230), '#2a6ab0', W_, 3), ('bareun', '경희바른몸한의원', '경희바른몸한의원', (1811, 1249), '#3f6b3a', W_, 1), ('carsa', '차사랑카센타', '차사랑 카센타', (1798, 1326), '#d8b520', '#1f2022', 1), ('emart', '이마트24', 'emart24', (2042, 1262), '#3d3a36', '#f2c21f', 1), ('jian', 'Jian PET Salon', 'Jian PET Salon', (1858, 1348), '#f6f6f4', '#1f2022', 1), ('dclick', '디클릭스튜디오', '디클릭 스튜디오', (1120, 1290), '#e9e6df', '#2b2b2b', 2), ('rise', '라이즈어학원', '라이즈어학원', (1257, 1375), '#1f4f9a', W_, 2), ('hank', '한국타이어', 'HANKOOK TIRE', (1385, 1352), '#dcdcd8', '#e2661f', 1), ('bokji', '옥수종합사회복지관', '옥수종합사회복지관', (1187, 1420), '#f4f4f0', '#1f6a4a', 3), ('hill', '옥수동힐사이드빌라', '힐사이드빌라', (1120, 1400), '#e9e4d8', '#4a3a2a', 2), ('bella', '벨라1', '벨라1', (1017, 1336), '#f0ede4', '#5a3a2a', 2), ('seosup', '서숲', '서숲', (1292, 1470), '#3a4a3a', '#efe8d2', 1)):
        shop(*q[:6], q[6])
    # 독서당로 가게 줄
    for q in (('pin', '디핀옥수', 'DEEPIN OKSU', (1159, 747), '#2b2b2c', '#e6d2a4', 1), ('blue', '블루클럽', '블루클럽', (1185, 725), '#1f4f9f', W_, 1), ('myung', '옥수명가부동산', '옥수명가부동산', (1172, 738), '#2c2c2c', '#f2d24a', 1), ('skin', '맑은체형관리(2층)', '맑은 체형관리', (1160, 740), '#d9d5cb', '#4a4038', 3), ('kit', 'Kitchen42', 'Kitchen42', (1105, 790), '#2b2522', '#d8442e', 1), ('brut', '브루틸더스크', 'BRUTAL DUSK', (1036, 882), '#2f2b28', '#efe4d0', 1), ('aoi', '에이오엠지', 'AOMG', (1251, 667), '#1c1c1e', W_, 1), ('star', '스타벅스', 'STARBUCKS', (1335, 660), '#2c2d2f', W_, 1), ('sie', '에스아이이센트럴', 'SIE CENTRAL', (1402, 600), '#2c2d2f', '#e0b45a', 1), ('aer', '아에르스터디카페', '아에르 스터디카페', (1487, 552), '#e9e6de', '#2f4a42', 2), ('cu1', 'CU(독서당로)', 'CU', (1548, 538), '#6f4a9a', W_, 1), ('kia', '기아오토큐', 'KIA AUTO Q', (1600, 510), '#e9ebec', '#a3201f', 1), ('goc', '고찌소', '고찌소', (1725, 462), '#3a2418', '#f0d9a8', 1), ('jumin', '옥수동주민센터', '옥수동 주민센터', (1352, 480), '#f4f4f0', '#1f5a8a', 3)):
        shop(*q[:6], q[6])
    onwall('nh', '중앙농협', '중앙농협', near_b(d1(984, 949))['g'], (930, 980), 6.4, 1.0, 5.5, '#1f7a48', W_, False, near_b(d1(984, 949))['h'])
    # 서쪽
    for q in (('pal', '팔구장어', '팔구장어', (600, 1270), '#4a2a1c', '#f2c65a', 1), ('ssum', '썸엘스', 'SOME ELSE', (620, 1329), '#2c2a28', '#efe2c8', 1), ('don', '이상진돈까스', '이상진 돈까스', (732, 1410), '#8a2f22', '#f6e4b4', 1), ('ilbu', '옥수동일부동산', '옥수동일부동산', (795, 1290), '#c8302a', W_, 1), ('bud2', '가게 줄(독서당로39길)', '돈까스', (770, 1300), '#2b2624', '#f2e2c0', 1), ('post', '서울옥수동우편취급국', '우편취급국', (700, 1215), '#d9342b', W_, 1), ('gsang', '극동그린아파트상가', '극동그린아파트 상가', (715, 1180), '#f4f2ec', '#2f7a4a', 2), ('hnch', '한남교회', '한남교회', (775, 1580), '#f4f2ec', '#3a3a5a', 2), ('white', '화이트캐슬아파트', 'WHITE CASTLE', (434, 1305), '#f4f4f0', '#3a3a3a', 3), ('podo', '한남포도빌', '한남포도빌', (545, 1402), '#6b5a78', W_, 2), ('green', '그린빌라', '그린빌라', (648, 1410), '#e9e6dc', '#2f6a44', 2), ('royal', '로얄팰리스', '로얄팰리스', (700, 1465), '#efe6d2', '#7a5a24', 2), ('palace', '한남궁전빌라', '한남궁전빌라', (742, 1550), '#efe6d2', '#7a3a24', 2)):
        shop(*q[:6], q[6])
    shop('sinja', '신자금성', '신자금성', (1003, 1600), '#8a1f1a', '#f4d878', t=t0); shop('samwon', '삼원옥수해천탕', '삼원옥수해천탕', (965, 1572), '#1f4a6a', W_, t=t0)
    shop('byuk', '강변벽산빌라트', '강변벽산빌라트', (2465, 1370), '#efe6d8', '#5a3a2a', 3, t=t0); shop('oksuapt', '옥수아파트', '옥수아파트', (1990, 600), '#f4f4f0', '#3a4a5a', 3, t=t0)
    # 큰 건물 글자와 로고 자리
    G1 = PG((1050, 722), (1089, 780), (1007, 854), (959, 812)); onwall('kb', '은행(옥수극동상가 1층)', '국민은행', G1, (1120, 850), 3.05, .8, 6, '#6b5b4b', '#f5c12e', False, -7.2, .24, .3, left=.2); onwall('kbs', '옥수극동아파트 상가', '옥수극동상가', G1, (1120, 850), 14.5, 1.5, 8, '#f1efe9', '#4a4f55', False, -7.2, c=.35)
    onwall('jm', '옥정중학교(강당 벽)', '옥정중학교', LMB[0], (820, 1230), 9.4, 1.5, 9, W_, '#5b4a36', True, -5.6); onwall('es', '서울옥정초등학교(본관)', '서울옥정초등학교', LMB[3], (2060, 1160), 9.75, 1.05, 11, W_, '#3a6a9a', True, -41.4, c=.3); onwall('gymt', '옥정교육문화관', '옥정교육문화관', PG((1863, 1186), (1917, 1154), (1969, 1232), (1917, 1264), (1880, 1236)), (1960, 1330), 9.2, 1.0, 7, W_, '#4a4f55', True, -43.8)
    onwall('cath', '옥수동성당', '옥수동 성당', LMB[5], (1610, 500), 3.35, .9, 6, '#6b3a2c', '#f4efe2', False, PADH2['e_cath'])
    onwall('off', '한남더리버(벽 글자)', '한남더리버', LMB[6], (840, 1500), 27, 1.8, 9, W_, '#7a4a44', True, -3.4); onwall('offs', '한남더리버 1층 가게', '편의점 · 부동산 · 카페', LMB[6], (840, 1500), 3.55, .6, 8, '#2f3f5f', W_, False, -3.4, .56)
    onwall('lem', '레미테지', "L'HERMITAGE", LMB[9], (960, 1830), 11.5, .9, 6, W_, '#4a4038', True, PADH2['lem'])
    free('gs', 'GS칼텍스 지붕 띠', 'GS칼텍스', (866.6, 1341), (874.6, 1382), 4.62, .8, '#1f8f8c', W_, ys=PADH2['gs'], off=.16)
    free('gspole', 'GS칼텍스 길가 기둥간판', 'GS칼텍스', (868, 1398), (866, 1386), 4.2, 2.4, '#16706e', W_, post=True, two=True)
    free('ggate', '극동그린아파트 길가 세로 푯말', '극동그린아파트', (806, 1144), (801, 1137), 2.6, 4.2, '#2f8a4a', W_, post=True, two=True)
    # 단지 어귀 글자(옹벽·담)
    onw = lambda k, t, s_, a, b, y, h, fg, ys: free(k, t, s_, a, b, y, h, W_, fg, True, ys=ys, off=.1)
    onw('kgate', '옥수극동아파트(정문 안 옹벽)', '옥 수 극 동 아 파 트', (1040, 676), (1068, 645), 1.7, 1.0, '#d9b23a', -4)
    free('mgate', '옥수삼성아파트 정문', '옥수삼성아파트', (1642, 1395), (1662, 1393), .8, 1.3, '#5c5a56', '#f0ece2', post=True, left=.24, two=True); free('hgate', '옥수하이츠아파트 어귀', '옥수하이츠아파트', (2276, 1300), (2292, 1297), .7, 1.2, '#8a8478', '#f6f2e6', post=True, two=True)
    free('agate', '한남하이츠아파트 어귀', '한남하이츠아파트', (988, 1706), (1004, 1700), .7, 1.2, '#7a6a50', '#f6eeda', post=True, two=True); free('vgate', '한남하이츠 벽돌담', '한남하이츠', (552, 1712), (566, 1726), .6, .9, '#7a4434', '#e9dcc0', post=True); free('sib', '시범아파트 안내', '시범아파트', (1126, 2030), (1134, 2020), .9, .9, '#3f6a5a', W_, post=True, two=True)
    _w = [q for q in E_WALL if 2652 < q[1] < 2674]; free('wall', '독서당로 옹벽 글자', '#성동에 살아요', P_(*_w[0]), P_(*_w[-1]), .9, 1.7, '#e9e8e2', '#8fa3a0', True, ys=7.0, off=.1)      # 로드뷰의 옹벽 꾸밈
    # 극동옥정 옹벽 밑 가게 둘
    for k, t, s_, d, bg, fg in (('oksuyeok', '옥수역부동산', '옥수역부동산', 1500, '#2b2b2c', '#f08a3a'), ('pasta', 'Pasta', 'Pasta', 1526, '#2a1f1c', '#e8482a'), ('side', '극동옥정 옹벽 가게', '세탁소', 1552, '#e9e6de', '#2f5a8a')):
        r_ = HAN; q = r_.line.project(Point(L((d, 1434)))); p, p2 = np.array(r_.line.interpolate(q - 2.4).coords[0]), np.array(r_.line.interpolate(q + 2.4).coords[0]); u = (p2 - p) / np.hypot(*(p2 - p)); n_ = np.array((-u[1], u[0])) * (r_.hw + r_.sw + .2); n_ = n_ if L((1500, 1500))[1] > (p + n_)[1] - 20 and (p + n_)[1] > p[1] else -n_; a, b = p2 + n_, p + n_; y = float(r_.at(*p)[0]) / S; F = wall(SG, a, b, y); F.box('rwall', -.3, F.L + .3, -.6, 3.6, -3.2, 0, '#d9d4c8', 'flrbt'); F.face('win', .2, F.L - .2, .1, 2.45, .04, wuv('shop')); nm = mk(k, t, s_, bg, fg, F.L, .8); put(F, nm, F.L / 2, 2.6, F.L, .8, .14)
    return SG
all_signs()
if __name__ == '__main__': print(len(NAMES), SG.tris(), SG.save('/home/claude/w/o/h_sign.glb'))
