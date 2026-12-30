# 차량 앞판 그림(img/monorail_front.webp): 직접 그린 산·모노레일 도안. 다른 그림으로 바꾸려면 640x384 투명 그림으로 덮어쓴다
from PIL import Image, ImageDraw, ImageFont
import os
K=3; W,H=640*K,384*K; im=Image.new('RGBA',(W,H),(238,240,241,0)); d=ImageDraw.Draw(im); k=lambda *p:[v*K for v in p]
def F(w,s):
    for i in range(12):
        f=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-%s.ttc'%w,s*K,index=i)
        if 'KR' in f.getname()[0] and 'Mono' not in f.getname()[0]: return f
d.polygon(k(60,214,190,70,262,146,340,40,470,150,520,110,590,214),fill='#5f9b62'); d.polygon(k(60,214,150,140,250,190,360,120,480,186,590,214),fill='#7fb56b')
d.line(k(70,218,330,176,585,104),fill='#2f3b44',width=9*K,joint='curve')
d.rounded_rectangle(k(262,104,372,172),radius=20*K,fill='#c8322c'); d.rounded_rectangle(k(274,114,312,142),radius=6*K,fill='#dff0f7'); d.rounded_rectangle(k(322,114,360,142),radius=6*K,fill='#dff0f7'); d.rectangle(k(262,150,372,157),fill='#ffffff')
for x in (290,344): d.ellipse(k(x-9,164,x+9,182),fill='#2f3b44')
d.text((W/2,300*K),'대현산 모노레일',font=F('Black',78),fill='#22405e',anchor='mm')
im.resize((640,384),Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../img/monorail_front.webp'),lossless=True)
