# 무늬와 글자(대현산배수지공원·모노레일). 왕십리자이 btex.py의 무늬를 그대로 쓰고 글자만 바꾼다. 상징 도안은 넣지 않는다
import os, importlib.util
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('wx_btex', os.path.join(H_, '../make_wxi/btex.py')); wx = importlib.util.module_from_spec(_s); _s.loader.exec_module(wx)
b, N, W = wx.b, wx.N, wx.W; K = '#1b1d20'
_info = lambda: [N('대현산배수지공원', '#e9ebec', .8, 'g9', cy=.1), N('모노레일 시설 안내', '#e9ebec', .8, 'g9', cy=.2), N('연장 110m · 15인승', '#d5d8da', .66, 'g7', cy=.38), N('자동 무인 운전 및 버튼', '#d5d8da', .7, 'g7', cy=.47), N('시점 승강장', '#d5d8da', .26, 'g7', cx=.19, cy=.72), N('신당현대아파트', '#d5d8da', .3, 'g7', cx=.5, cy=.72), N('대현산배수지공원', '#d5d8da', .3, 'g7', cx=.81, cy=.72)]
b.SIGNS = {
 'mono': (760, 260, None, [N('대현산 배수지공원', '#f2f4f5', .94, 'g9', cy=.28), N('모노레일', '#f2f4f5', .5, 'g9', cy=.74)], []), 'minfo': (420, 560, K, _info(), [('r', '#c9ccce', .16, .605, .84, .615), ('r', '#c0433c', .17, .59, .21, .63), ('r', '#c0433c', .48, .59, .52, .63), ('r', '#c0433c', .79, .59, .83, .63)]),
 'st1': (560, 110, '#2c3c56', [N('시점 승강장', W, .72, 'g8')], []), 'st2': (560, 110, '#2c3c56', [N('신당현대아파트', W, .82, 'g8')], []), 'st3': (560, 110, '#2c3c56', [N('대현산배수지공원', W, .9, 'g8')], []),
 'park': (760, 170, None, [N('대현산배수지공원', '#efe6d2', .94, 'g9', sh='#2c2620')], []), 'gym': (620, 120, None, [N('대현산체육관', '#c8342c', .9, 'g9')], []), 'water': (620, 100, '#e8eaea', [N('중부수도사업소', '#1f4f8a', .84, 'g8')], []),
 'pmap': (520, 380, '#4a3524', [N('공원 안내', '#f0e8d8', .4, 'g8', cy=.12), N('잔디운동장 · 원형광장', '#e6dcc8', .7, 'g7', cy=.36), N('게이트볼장 · 테니스장', '#e6dcc8', .7, 'g7', cy=.52), N('어린이놀이터 · 정원', '#e6dcc8', .66, 'g7', cy=.68), N('모노레일 타는 곳 ↖', '#f2cf6a', .6, 'g8', cy=.86)], []),
 'jog': (300, 120, None, [N('100m', '#f0f0ec', .8, 'g8')], []), 'caut': (300, 160, '#e2c02c', [N('레일 출입금지', K, .84, 'g9')], [])}
b.SIGN2 = {}; b.FIXED = set(b.SIGNS); _w0 = wx.textures
def textures():
    import io
    o, c = _w0(); f = lambda h: wx.Image.new('RGB', (256, 256), wx.hx(h))
    for k, h, z in (('jgreen', '#6f9685', 6), ('tgreen', '#4f9a7c', 7), ('fgreen', '#3f7d4c', 6)): u = io.BytesIO(); wx.noise(wx.noise(f(h), 8, z), 6, z + 3, 4).save(u, 'WEBP', quality=84); o[k] = (u.getvalue(), [6, 6])
    return o, c
MASKS = wx.MASKS
