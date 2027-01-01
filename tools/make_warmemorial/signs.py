# 간판 그림. 글·색은 카카오 로드뷰(2026.07)와 지도 상호, 글자는 비슷한 공개 글꼴. 회사 로고 도안은 넣지 않고 편집기에서 이미지로 넣는다
import os, io, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('xi_signs', os.path.join(H_, '../make_xi/signs.py')); X_ = importlib.util.module_from_spec(_s); _s.loader.exec_module(X_)
T, W = X_.T, '#ffffff'
C = lambda s, col, w=.96, f='g9', W_=None, H=110, **k: (W_ or round(len(s) * 92 + 30), H, None, [T(s, f, col, .5, .5, w, None, **k)], [])
def G(s, bg, fg, f='g9', w=.84, H=92, W_=None, sp=()):
    W1 = W_ or min(1000, max(200, round(len(s) * 72 + 70))); A = X_.glyphs(s, T(s, f, fg, .5, .5, w)[1])[0]; w = min(w, .7 * H * A.width / A.height / W1); return (W1, H, bg, [T(s, f, fg, .5, .5, w)], list(sp))
def G2(a, b, bg, fg, fg2, f='g9', H=120, W_=640): return (W_, H, bg, [T(a, f, fg, .5, .38, .7, .5), T(b, 'g7', fg2, .5, .8, .6, .2)], [])
V = lambda s, bg, fg, f='g9': (84, 84 * len(s) + 20, bg, [T(s, f, fg, .5, .5, .6, .9, v=1)], [])
S = {
 'wmStele': (420, 260, None, [T('전쟁기념관', 'g9', '#f3f3f0', .5, .6, .92), T('THE WAR MEMORIAL OF KOREA', 'g8', '#e08a2a', .5, .82, .92)], [('e', '#e0702a', .5, .22, .1)]),
 'wmName': C('전쟁기념관', '#6f6a60', f='mjb', W_=620), 'wmEng': C('THE WAR MEMORIAL OF KOREA', '#6f6a60', f='mo6', W_=900, H=80),
 'wmGate': (560, 130, '#3a3d40', [T('전쟁기념관', 'g9', W, .5, .38, .6), T('WAR MEMORIAL OF KOREA', 'mo6', '#e8a24a', .5, .78, .74)], []), 'wmOut': (200, 240, '#33363a', [T('출구', 'g9', W, .62, .2, .44), T('WAY OUT', 'mo6', '#c8ccce', .62, .38, .4), T('사전정산', 'g8', W, .55, .6, .5), T('미정산', 'g8', W, .55, .84, .4)], [('r', '#2f8f86', .1, .5, .92, .7), ('r', '#c83a4a', .1, .74, .92, .94), ('l', W, .03, [(.28, .2), (.1, .2), (.2, .12)])]),
 'wmBig': (760, 120, '#f2c31c', [T('여기는 대형주차 전용구역입니다.', 'g9', '#2a2a2a', .5, .32, .84), T('소형차량은 지하 & 소형주차장에 주차바랍니다.', 'g8', '#a8281e', .5, .72, .9)], []), 'cafeB': G('봉스디', '#2e2a26', '#f0e6d2', 'jua'), 'cu': G('CU', '#5f2a8a', '#c2dc52', 'mo6', .4, W_=320), 'gift': G('기념품점', '#3f5f8a', '#f4f6f8', 'g8'),
 'rpC': C('ROYAL PARK CONVENTION', '#4f5357', f='mo5', W_=900, H=80), 'rpP': (760, 440, '#8fb6c2', [T('Catch', 'mo5', '#f6f9f8', .34, .46, .36), T('the Wave', 'mo5', '#f6f9f8', .42, .68, .5)], [('r', '#c9a27c', 0, 0, 1, .3), ('r', '#e9eef0', 0, .3, 1, .34)]), 'kidM': C('어린이박물관', '#f4f0e6', f='jua', W_=560), 'ship': C('357', '#f4f6f6', f='mo6', W_=260, H=120), 'usaf': C('U.S. AIR FORCE', '#23262a', f='mo6', W_=760, H=80), 'rokaf': C('공군', '#23262a', W_=200, H=90), 'rokaf2': C('대한민국공군', '#2a3a6a', W_=620, H=90), 'navy': C('해군', '#23262a', W_=200, H=90),
 'bohun': C('서울지방보훈청', '#4a5660', f='g9'), 'nam': G2('NAMSAN TONKATSU', '남산돈까스', '#e2502a', '#fff6ea', '#fff0d8', 'mo6', 110, 760), 'nam2': G('돈까스', '#3a2a22', '#fff0d8', 'jua'), 'watch': G2('WATCH TECH', '시계 · 휴대폰 수리', '#f0b81e', '#1f1f1f', '#3a2f12', 'mo6', 110, 680), 'uhak': G('용산유학원', '#4fa6d8', '#f8fbfc'),
 'dream': (620, 120, '#2f3f9a', [T('드림디포', 'g9', W, .6, .46, .46), T('용산점', 'g8', '#dfe4f6', .9, .3, .12)], [('r', '#f2dc3a', .06, .2, .3, .8)]), 'dreamL': C('드림디포', '#f2e8c8', W_=520), 'teenB': G('텐티북스', '#2f58a8', '#f4f7fc', 'dh'),
 'pol': (420, 110, '#2a55b8', [T('경찰', 'g9', W, .55, .5, .34), T('POLICE', 'mo6', W, .84, .52, .24)], [('e', '#f0c84a', .2, .5, .2)]), 'polV': V('경찰', '#2a55b8', W), 'boy': C('한국소년탐험대', '#c8423a', f='g9'), 'mosa': C('모사교육', '#2f4f9a', f='g9', W_=420), 'mosa2': C('한국요양보호사교육원', '#c8423a', f='g8'), 'goldB': G('골드부동산', '#2a2624', '#e03a2e', 'g9'), 'nasan': G2('나산아트', '그림 · 액자', '#f4f4f0', '#2a2a2a', '#6a6a6a', 'g9', 100, 520),
 'woori': G('우리은행', '#2f7fd0', '#f6fafd'), 'wooriR': C('우리은행', '#2f6fc4'), 'church1': (90, 360, None, [T('순명교회', 'mjb', '#d8a84a', .5, .5, .6, .94, v=1)], []), 'mam': G('맘맘분식', '#f2c21e', '#2a2420', 'jua'), 'restel': C('국방레스텔', '#e8ecee', f='g9'), 'cath': C('천주교 삼각지교회', '#5a5048', f='mjb'), 'church2': C('용산교회', '#4a4a4a', f='mjb'),
 'pb': G('PARIS BAGUETTE', '#16345f', '#f4f6f8', 'mo6', .8, W_=640), 'mongD': (260, 110, None, [T('몽탄', 'mjb', '#e8dcc4', .5, .5, .8)], []), 'pjip': G('빼앗긴고기집', '#f4efe4', '#b8302a', 'g9'), 'manN': G('배단집', '#efe2c4', '#b8402a', 'yeon'), 'changhwa': G('창화돈', '#8a2f22', '#f6e6c8', 'yeon'),
 'scSign': C('서울용산초등학교', '#e9edf0', f='g9'), 'xiL': C('용산파크자이', '#eef2f2', f='g8'), 'xiB': G('자이부동산', '#1f2f4a', '#f4f6f8'), 'gs25': G('GS25', '#1f8fd0', '#f8fcfe', 'mo6', .5, W_=340), 'wm': (420, 200, None, [T('WORLDMARK', 'mo6', '#d8b86a', .5, .6, .92), T('CENTRAL', 'mo5', '#d8b86a', .5, .84, .4)], [('e', '#d8b86a', .5, .24, .09)]), 'verd': C('VERTIUM FRIENDS', '#55595c', f='mo6', W_=760), 'emart24': G('emart24', '#f2b81c', '#2a2a2a', 'mo6', W_=420),
 'dae': (620, 110, '#8a2a22', [T('삼각지 대구탕골목', 'g9', '#fff2d8', .5, .5, .86)], []), 'samS': G('삼각맨션', '#d8b04a', '#3a2a1a', 'g9'), 'cafeD': G('카페돌삼', '#2a2624', '#f0e2c8', 'yeon'), 'mart': G('돌삼고메마켓', '#f2c81e', '#3a2a1a', 'bhs'), 'yet': G('옛집국수', '#f2ead8', '#8a2f22', 'mjb'), 'sub4': (150, 360, '#2f9a8a', [T('삼각지', 'g9', W, .5, .62, .6, .5, v=1)], [('e', '#38a0dc', .5, .16, .36)]), 'sub6': (150, 360, '#2f9a8a', [T('삼각지', 'g9', W, .5, .62, .6, .5, v=1)], [('e', '#c8682a', .5, .16, .36)]), 'samC': G('삼각지성당', '#4a4038', '#f0e6d2', 'mjb'),
}
PAL = [('#f4efe4', '#8a2f22', 'yeon'), ('#2a2624', '#f0e2c8', 'g9'), ('#b8302a', '#fff4e4', 'bhs'), ('#1f4a3a', '#f3f0e0', 'dh'), ('#f2c21e', '#2a2018', 'jua'), ('#23406e', '#f4f7fb', 'g9'), ('#eef1f3', '#2f4f7a', 'g8'), ('#5a3a24', '#f6ead0', 'mjb'), ('#f6f2e6', '#c8282e', 'mjb'), ('#3a3f48', '#f0eee8', 'g8')]
SHOPK = {}
ALIAS = {'WATCH TECH': 'watch', '용산유학원': 'uhak', 'GS25': 'gs25'}
def shop(n):
    if n in ALIAS: return ALIAS[n]
    if n not in SHOPK: b, f, t = PAL[len(SHOPK) % len(PAL)]; k = 'h%d' % len(SHOPK); SHOPK[n] = k; S[k] = G(n, b, f, t, .84, 96)
    return SHOPK[n]
NAME = {'rpP': '컨벤션 큰 현수막', 'dream': '드림디포 간판', 'pol': '삼각지파출소', 'wmStele': '전쟁기념관 표지석', 'mongD': '몽탄', 'pb': '파리바게뜨', 'cu': 'CU', 'gs25': 'GS25', 'emart24': '이마트24', 'woori': '우리은행', 'wooriR': '우리은행(옥상)', 'wm': '월드마크'}
def name(k): return NAME.get(k) or ' '.join(t[0] for t in S[k][3])
def atlas():
    for k in ('dae', 'yet', 'pjip', 'manN', 'cafeD', 'mart', 'goldB', 'samC', 'navy', 'rokaf', 'rokaf2', 'wmEng'): S.pop(k, None)
    X_.S.clear(); X_.S.update(S); p, c = X_.shop_atlas(1024, 1.0); o = []
    for i in p: b = io.BytesIO(); i.save(b, 'PNG'); o.append(b.getvalue())
    return p, o, c
