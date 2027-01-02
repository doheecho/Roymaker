# 백범김구기념관: 화강석 전시관(앞 기둥 여섯), 현관 안 좌상, 컨벤션홀과 줄기둥 복도, 흰 마당과 계단, 표지
from kit import *
PC6 = (np.array(D(1219, 842)) + D(1193, 890)) / 2; HW = np.hypot(*(np.array(D(1219, 842)) - D(1193, 890))) / 2 / S; DEP = np.hypot(*(np.array(D(1219, 842)) - D(1154, 808))) / S
E_ = Fr(PC6, MFW, HMUS, G); TH = 12.2; PD_ = 6.2; CH = 8.6       # 지붕 높이, 현관 깊이, 기둥 높이
E_.box('granw', -HW, HW, -DEP, -PD_ - 9, -3, TH, None, 'rlk'); E_.side('granw', HW, -PD_ - 9, 0, -3, TH, True); E_.side('granw', -HW, -PD_ - 9, 0, -3, TH, False)
# 현관 뒷벽(가운데는 유리 문)과 안쪽 홀
DW, DH = 5.4, 3.5; b = -PD_; E_.face('granw', -HW + 1.4, -DW, b, 0, CH); E_.face('granw', DW, HW - 1.4, b, 0, CH); E_.face('granw', -DW, DW, b, DH + .5, CH); E_.box('paint', -DW - .2, DW + .2, b - .1, b + 1.2, DH, DH + .5, '#3a3f43'); E_.sign('s_musd', 0, b + 1.24, DH + .25, .42)
[E_.face('glassc', a, a + 1.72, b, .05, DH) for a in np.linspace(-DW, DW - 1.8, 6) if abs(a + .9) > 1]; [E_.box('paint', a - .05, a + .05, b - .06, b + .06, 0, DH, '#2e3336', 'frlk') for a in np.linspace(-DW, DW, 7) if abs(a) > .1]; [E_.box('paint', s * 2.0 - .03, s * 2.0 + .03, b + .05, b + .12, .8, 1.9, '#c9ced0') for s in (-1, 1)]
LB = -PD_ - 13; E_.box('paint', -7.5, 7.5, LB, b - .02, 0, 6.6, '#d9d3c6', 'b'); E_.top('granl', -7.5, 7.5, LB, b, .02); E_.face('granl', -7.5, 7.5, LB, 0, 6.6); E_.side('granl', -7.5, LB, b, 0, 6.6, True); E_.side('granl', 7.5, LB, b, 0, 6.6, False); E_.top('paint', -7.5, 7.5, LB, b, 6.6, '#f4f2ea', False); [E_.face('granl', s0, s1, b - .05, 0, 6.6, back=True) for s0, s1 in ((-7.5, -DW), (DW, 7.5))]; E_.face('granl', -DW, DW, b - .05, DH, 6.6, back=True); E_.top('paint', -2.6, 2.6, LB + .6, LB + 6, 6.55, '#fffdf2', False)
E_.box('gran', -2.6, 2.6, LB + .5, LB + 4.2, 0, .3, '#dedad0'); E_.box('gran', -1.7, 1.7, LB + .9, LB + 3.6, .3, 1.15, '#e9e5dc'); statue(G, 'kim', E_, 0, LB + 2.2, 1.17, 1.75, '#f1eee6', 'marble'); E_.face('s_taeg', -3.3, 3.3, LB + .06, 1.5, 5.9); [(E_.cyl('gran', s * 3.3, LB + 3.2, 0, .8, .32, .42, 10, '#c9c4b8'), G.ico(E_.p(s * 3.3, LB + 3.2, 1.15), .5, '#e8d9b4', 3)) for s in (-1, 1)]; [(E_.cyl('metal', a, LB + 5.4, 0, .95, .04, n=6), E_.cyl('metal', a, LB + 5.4, 0, .04, .18, n=10)) for a in (-3, -1, 1, 3)]; [E_.bar('paint', (a, LB + 5.4, .88), (a + 2, LB + 5.4, .88), .03, '#8a2430', 5) for a in (-3, -1, 1)]
# 현관 천장과 바닥, 큰 이마돌, 기둥 여섯
E_.top('granl', -HW, HW, b - 0, 0, CH, up=False); E_.top('granl', -HW, HW, b, .1, .02); E_.box('granw', -HW, HW, b, .15, CH, TH, None, 'f'); E_.box('granl', -HW - .12, HW + .12, -.5, .32, TH - .55, TH + .12, None, 'frltb'); E_.box('granl', -HW, HW, -.2, .22, CH - .02, CH + .22, None, 'frltb')
for s in (-1, 1): E_.box('granw', min(s * HW, s * (HW - 1.5)), max(s * HW, s * (HW - 1.5)), b, .0, 0, CH, None, 'frlk')
CX = np.linspace(-HW + 4.2, HW - 4.2, 6)
for a in CX: E_.cyl('gran', a, -1.15, 0, .22, 1.0, n=20, col='#d9d5cb'); E_.cyl('colm', a, -1.15, .22, CH - .25, .78, .74, 20, cap=False); E_.cyl('gran', a, -1.15, CH - .25, CH, .9, n=20, col='#e2ded4')
# 옆면·뒷면 창과 돌림띠
for s in (-1, 1): [E_.side('dglass', s * (HW + .04), q, q + 2.2, 4.6, 8.4, s > 0) for q in np.arange(-DEP + 3, -PD_ - 4, 4.4)]; E_.box('granl', min(s * HW, s * (HW + .14)), max(s * HW, s * (HW + .14)), -DEP, 0, TH - .55, TH + .12, None, 'frltb')
E_.box('granl', -HW, HW, -DEP - .14, -DEP, TH - .55, TH + .12, None, 'kt'); [E_.face('dglass', a, a + 2.2, -DEP - .04, 5.2, 8.4, back=True) for a in np.arange(-HW + 3, HW - 4, 4.6)]
flat(G, 'roofw', MUS.buffer(-.4), C(HMUS + (TH - .25) * S), 0)
RF_ = PG((1162, 826), (1198, 845), (1187, 870), (1149, 850)); prism(G, RF_, HMUS + (TH - .3) * S, HMUS + (TH + 2.2) * S, 'paint', 'roofb', '#a8a49c'); SKY_ = PG((1160, 838), (1180, 848), (1177, 855), (1156, 845)); prism(G, SKY_, HMUS + (TH + 2.2) * S, HMUS + (TH + 2.9) * S, 'tglass', 'tglass', cap=False); flat(G, 'glassc', SKY_, C(HMUS + (TH + 2.9) * S), 0); flat(G, 'paint', SKY_, C(HMUS + (TH + 2.4) * S), 0, '#9fb9bd')
# ── 앞 계단 가운데 난간, 마당 깃대와 화분 ──
for a in (-HW + .8, HW - .8, 0): E_.bar('steel', (a, .2, .95), (a, 6.2, -.9), .04); [E_.bar('steel', (a, q, -.1 - (q - .2) * .31), (a, q, .95 - (q - .2) * .31), .035) for q in (.2, 3.2, 6.2)]
# ── 컨벤션홀(한 층 낮다)과 줄기둥 복도 ──
HC = 8.0; HT_ = HLWN + HC * S
for c, n, hw in walls(MUH):
    f = Fr(c, n, HLWN, G)
    if hw > .3: f.face('granw', -hw, hw, 0, -2, HC); f.box('granl', -hw, hw, -.1, .14, HC - .5, HC + .35, None, 'frltb')
flat(G, 'roofb', MUH.buffer(-.5), C(HT_ + .1), 0); flat(G, 'roofw', PG((1071, 946), (1078, 932), (1094, 940), (1086, 955)), C(HT_ + .3), 0)
for q in (((1146, 884), (1111, 951)), ((1133, 909), (1149, 918))): prism(G, LN(*q).buffer(1.5, cap_style=2), HT_, HT_ + 1.0, 'paint', 'glassc', '#cfd3d2'); flat(G, 'paint', LN(*q).buffer(1.4, cap_style=2), C(HT_ + .5), 0, '#a9c3c8')
p0, p1 = np.array(D(1175, 882)), np.array(D(1126, 979)); d = U_(p1 - p0); nL = np.array((-d[1], d[0])); nL = nL if nL @ MFW > 0 else -nL; L = np.hypot(*(p1 - p0)) / S; K_ = Fr((p0 + p1) / 2, nL, HLWN + .25, G); HG = 5.7; GW = 4.6
K_.box('granl', -L / 2, L / 2, -GW, .5, HG, HG + .75, None, 'frltb', 'roofw'); K_.top('paint', -L / 2, L / 2, -GW, .5, HG - .01, '#f0eee6', False); n = 11
for i in range(n + 1): a = -L / 2 + .6 + (L - 1.2) * i / n; K_.cyl('colm', a, -.15, -.3, HG, .32, n=14, cap=False); i < n and (K_.face('dglass', a, a + (L - 1.2) / n, -2.6, 0, HG, uv=((0, 1), (1, 1), (1, 0), (0, 0))))
K_.face('granw', -L / 2, -L / 2 + .6, -2.6, 0, HG); K_.face('granw', L / 2 - .6, L / 2, -2.6, 0, HG); [K_.side('granw', s * L / 2, -GW, -2.6, 0, HG, s > 0) for s in (-1, 1)]; sg = 1 if K_.r @ d > 0 else -1; K_.face('paint', sg * (L / 2 - 6) - 3, sg * (L / 2 - 6) + 3, -2.55, 0, 2.9, col='#2f3538'); K_.face('glassc', sg * (L / 2 - 6) - 2.8, sg * (L / 2 - 6) + 2.8, -2.5, .1, 2.7); K_.sign('s_conv', sg * (L / 2 - 6), .54, HG + .38, .6)
# ── 표지 돌담 "백범김구기념관"(남쪽 들머리)과 차단기 ──
q = np.array(D(1214, 1010)); t_ = U_(np.array(D(1222, 1030)) - q); W1 = Fr(q, t_, max(gh(*q), gh(*(q + t_ * 6))) - .6, G); W1.box('granw', -7.5, 7.5, -.3, .3, -3, 2.3, None, 'frlk'); W1.box('granl', -7.7, 7.7, -.42, .42, 2.3, 2.5); W1.sign('s_mus', 0, .33, 1.35, 1.5)
q = PT['기념관 남쪽 들머리']['L'].interpolate(14); q = np.array((q.x, q.y)); u = U_(np.array(PT['기념관 남쪽 들머리']['L'].interpolate(16).coords[0]) - q); w = np.array((-u[1], u[0])); f = Fr(q + w * 5.6, -u, gh(*(q + w * 5.6)), G); f.box('paint', -.25, .25, -.2, .2, -.3, 1.1, '#e0a92e'); s = 1 if f.r @ -w > 0 else -1; f.bar('paint', (0, 0, 1.0), (s * 5.6, 0, 1.0), .05, '#f2efe8'); [f.bar('paint', (s * (1 + i * 1.5), 0, 1.0), (s * (1.7 + i * 1.5), 0, 1.0), .054, '#c8342e') for i in range(3)]
# ── 동쪽 정문의 파란 표지탑(백범김구기념관·효창공원) ──
q = np.array(D(1540, 989)); f = Fr(q, (.75, .66), gh(*q), G)
for k, a, h, w, y in (('s_tow1', -.9, 7.6, 1.5, 0), ('s_tow2', .75, 4.9, 1.1, 0)):
    c = '#2c7ab0' if k == 's_tow1' else '#1a2232'; f.box('paint', a - w / 2, a + w / 2, -.35, .35, -.4, h, c); u = .39 if k == 's_tow1' else .43; z = w * 2 * u / AS[k]; [f.face(k, a - w * u, a + w * u, e * .37, h - .4 - z, h - .4, back=e < 0) for e in (1, -1)]
f.box('grand', -1.9, 1.6, -.7, .7, -.5, .15)
