# 간판 그림. 저장소 주인이 준 로고 이미지(img/*.webp)와 사진에서 확인한 글자만 둔다. 사진·지도에 없는 간판은 만들지 않는다(주인 요청).
# 회사 로고 도안은 코드로 그리지 않는다. HSBC 로고는 투명한 빈 자리만 있고 bongwan_sign_editor.html에서 이미지로 넣는다
import os, sys, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('xi_signs', os.path.join(H_, '../make_xi/signs.py')); X_ = importlib.util.module_from_spec(_s); _s.loader.exec_module(X_)
from PIL import Image, ImageFont as _IF
_ft = X_.ft; X_.ft = lambda k, s, z: _IF.truetype(os.path.join(H_, 'webfonts/tinos-latin-700-normal.woff2'), z) if k == 'ti' else _ft(k, s, z)
T, W = X_.T, '#ffffff'
C = lambda s, col, w=.96, f='g9', W_=None, H=110, **k: (W_ or round(len(s) * 92 + 30), H, None, [T(s, f, col, .5, .5, w, None, **k)], [])      # 벽에 붙은 글자(바탕 없음)
def G(s, bg, fg, f='g9', w=.84, H=92, W_=None):
    W1 = W_ or min(1000, max(200, round(len(s) * 72 + 70))); A = X_.glyphs(s, T(s, f, fg, .5, .5, w)[1])[0]; w = min(w, .7 * H * A.width / A.height / W1); return (W1, H, bg, [T(s, f, fg, .5, .5, w)], [])
L = lambda c, c2='#eef2f5': (130, 130, None, [T('로고', 'g7', c2, .5, .5, .42)], [('e', c, .5, .5, .47)])
V = lambda s, bg, fg, f='g9': (84, 84 * len(s) + 20, bg, [T(s, f, fg, .5, .5, .6, .9, v=1)], [])
S = {
 'kcR': C('대한상공회의소', '#f7f9fa', ol='#aab4bb', ow=.018),
 'tpE': (760, 80, None, [T('TAEPYEONGRO', 'mo5', '#f2f4f5', .5, .5, .96, sp=.06)], []),
 'ctE': (1000, 190, None, [T('서울특별시청 서소문2청사', 'g9', '#fbfcfd', .5, .3, .97), T('Seoul City Hall Seosomun II', 'mo6', '#eef2f4', .5, .78, .66)], []),
 'hsR': (560, 150, None, [T('HSBC', 'ti', '#33363b', .5, .5, .96)], []), 'hsL': (130, 130, None, [], []), 'hsK': C('은행', '#33363b', W_=230),
 'jmE': (760, 96, '#f4f6f7', [T('소공동주민센터', 'g9', '#2a4c8c', .5, .5, .8)], []),
 'mjV': (110, 300, '#f6f5f0', [T('만', 'yeon', '#2f9a3a', .5, .2, .66), T('족', 'yeon', '#d8322a', .5, .48, .66), T('오향족발', 'yeon', '#26282c', .5, .74, .8), T('753-4755', 'g9', '#d8322a', .5, .9, .8)], []),
 'fnM': (980, 250, '#eef1f6', [T('언제나 든든한', 'g7', '#3a4250', .24, .36, .3), T('내편', 'bhs', '#2f8fd8', .58, .3, .16), T('중구', 'bhs', '#d8343c', .58, .72, .16)], [('l', '#9aa4b8', .012, [(.74, .8), (.74, .46), (.7, .46), (.8, .28), (.9, .46), (.86, .46), (.86, .8)]), ('l', '#9aa4b8', .012, [(.7, .8), (.96, .8)])]),
}
IMG = dict(btR='booyoung_taepyeong', cu='cu', mnP='samsung_main', shR='shinhan_top', shE='shinhan_gate', byR='booyoung', ctP='paul', emE='emart', kcL='kcci')      # 주인이 준 이미지 간판
for k, f in IMG.items():
    w, h = Image.open(os.path.join(H_, 'img', f + '.webp')).size; q = min(1010 / w, 700 / h); S[k] = (round(w * q), round(h * q), None, [], [])
LOWS = {  # 골목 가게(지도에 있는 식당·가게만): 이름 → (바탕, 글자색, 글꼴)
 '그릭팩토리': ('#f2f4f8', '#2f5fa8', 'dh'), '잼배옥': ('#4a2a1e', '#f4e2c0', 'mjb'), 'VIP참치': ('#1f2f5a', '#f6d86a', 'bhs'), 'ENA스위트호텔': ('#3a3f48', '#f0eee8', 'g8'), '히바리': ('#2a2422', '#f2e6d6', 'yeon'), '진주회관': ('#f6f2e6', '#c8282e', 'mjb'), '할머니의부뚜막': ('#6a3a22', '#f6e6c8', 'yeon'), '누구나홀딱반한닭': ('#e8a02a', '#3a2010', 'jua'), 'KFC': ('#b8202a', '#ffffff', 'mo6'), '만족반점': ('#a8221e', '#ffe6a0', 'mjb'), '만족오향족발': ('#20242c', '#f4f4f0', 'yeon'), '슬로우캘리': ('#e9efe2', '#3f6a3a', 'dh'), '타코라붐': ('#e8b82e', '#7a2018', 'bhs'), '교동전선생': ('#5a3a24', '#f6ead0', 'mjb'), '가배도': ('#2a3a34', '#efe6d2', 'mjb'), '담원순대': ('#8a2a20', '#fff0d8', 'mjb'), '가락': ('#f0e4c8', '#6a2a1a', 'yeon'), '고모네': ('#e87a2a', '#fff6e4', 'jua'), '오리마당': ('#3f6a3a', '#fbf4d8', 'jua'), '우림정': ('#7a2a2a', '#f8e8c8', 'mjb'), '파리바게뜨': ('#1f3f8a', '#f8f8fa', 'g9')}
SHOW = {'고모네': '고모네분식'}
for i, (k, (b, f, t)) in enumerate(LOWS.items()): S['lw%d' % i] = G(SHOW.get(k, k), b, f, t, .82, 96)
S['lw%d' % list(LOWS).index('만족오향족발')] = (620, 100, '#20242c', [T('만', 'yeon', '#f2d23a', .1, .5, .1), T('·', 'g9', '#f4f4f0', .19, .5, .02), T('족', 'yeon', '#e8382c', .27, .5, .1), T('오향족발', 'yeon', '#f4f4f0', .64, .5, .42)], [])      # 사진대로
S.update(x9=(230, 110, '#3ba84a', [T('시청역', 'g9', W, .67, .5, .5), T('9', 'mo6', '#3ba84a', .17, .52, .12)], [('e', '#ffe04a', .17, .5, .36)]), x8=(230, 110, '#3ba84a', [T('시청역', 'g9', W, .67, .5, .5), T('8', 'mo6', '#3ba84a', .17, .52, .12)], [('e', '#ffe04a', .17, .5, .36)]))
X_.S.clear(); X_.S.update(S)
NAME = {'btR': '부영태평빌딩 꼭대기', 'cu': 'CU', 'mnP': '삼성본관빌딩 표지석', 'shR': '신한은행 꼭대기', 'shE': '신한은행 입구', 'byR': '부영 본사 꼭대기', 'ctP': 'PAUL BASSETT', 'emE': '이마트 본사', 'kcL': '대한상공회의소 로고', 'kcR': '대한상공회의소(옥상)', 'ctE': '서울시청 서소문2청사', 'hsR': 'HSBC(옥상)', 'hsL': 'HSBC 로고(빈 자리)', 'hsK': '은행(HSBC)', 'jmE': '소공동주민센터', 'mjV': '만족오향족발 세로 간판', 'fnM': '공사장 가림막(내편 중구)', 'x8': '시청역 8번 출구', 'x9': '시청역 9번 출구'}
def name(k): return NAME.get(k) or ' '.join(t[0] for t in S[k][3])
PX = 2048; _dr = X_.draw
def _draw(k, k2=1.5, q=2):                               # 이미지 간판은 그대로 줄여 넣는다(투명한 곳의 색은 글자색으로 채워 테두리가 어둡지 않게)
    if k not in IMG: return _dr(k, k2, q)
    import numpy as np; from scipy.ndimage import distance_transform_edt
    w, h = int(S[k][0] * k2), int(S[k][1] * k2); im = Image.open(os.path.join(H_, 'img', IMG[k] + '.webp')).convert('RGBA'); im = im.convert('RGBa').resize((w, h), Image.LANCZOS).convert('RGBA'); a = np.array(im)
    if a[..., 3].min() < 200: i = distance_transform_edt(a[..., 3] < 120, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][tuple(i)]
    return Image.fromarray(a)
X_.draw = _draw
def atlas():
    import io; p, c = X_.shop_atlas(PX, 2.0); o = []
    for i in p: b = io.BytesIO(); i.save(b, 'PNG'); o.append(b.getvalue())
    return p, o, c
if __name__ == '__main__':
    from PIL import Image
    p, _, _ = atlas(); n_ = len(p); R = Image.new('RGB', (1030 * n_, 1030), '#5a6268'); [R.paste(i.resize((1024, 1024)), (n * 1030, 0), i.resize((1024, 1024))) for n, i in enumerate(p)]; R.save('/home/claude/w/signs.png'); print(len(p), len(S))
