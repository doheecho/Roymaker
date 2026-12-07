# 아파트 외벽 텍스처: 한 장 = 한 층 × 창 2칸(가로 6m) — 흰 바탕(재질 색으로 물들인다)
from PIL import Image, ImageDraw, ImageFilter
def facade(path, balcony=True):
    W,H=256,180; im=Image.new('RGB',(W,H),(250,249,246)); d=ImageDraw.Draw(im)
    for k in range(2):
        x0=k*128
        # 창(유리) — 발코니 확장형 큰 창
        d.rectangle([x0+14,40,x0+114,150],fill=(88,112,132))
        d.rectangle([x0+14,40,x0+114,150],outline=(205,205,200),width=4)
        d.line([x0+64,40,x0+64,150],fill=(205,205,200),width=4)
        d.line([x0+14,95,x0+114,95],fill=(150,165,175),width=2)
        # 유리 반사
        d.polygon([(x0+20,46),(x0+50,46),(x0+28,90),(x0+20,90)],fill=(110,135,155))
        if balcony:
            d.rectangle([x0+10,128,x0+118,152],fill=(222,222,218))
            d.line([x0+10,128,x0+118,128],fill=(180,180,176),width=3)
        # 칸 사이 벽 줄눈
        d.line([x0+126,0,x0+126,H],fill=(214,214,208),width=3)
    d.line([0,H-6,W,H-6],fill=(205,205,200),width=6)  # 층 슬래브 띠
    im.save(path)
def base(path):
    W,H=256,180; im=Image.new('RGB',(W,H),(225,222,215)); d=ImageDraw.Draw(im)
    for y in range(0,H,30): d.line([0,y,W,y],fill=(200,196,188),width=2)
    for k in range(2):
        x0=k*128; d.rectangle([x0+20,30,x0+108,170],fill=(60,72,84)); d.rectangle([x0+20,30,x0+108,170],outline=(170,166,160),width=5)
        d.line([x0+64,30,x0+64,170],fill=(170,166,160),width=4)
    im.save(path)
def roof(path):
    im=Image.new('RGB',(128,128),(230,230,230)); d=ImageDraw.Draw(im)
    for i in range(0,128,32): d.line([i,0,i,128],fill=(210,210,210),width=2); d.line([0,i,128,i],fill=(210,210,210),width=2)
    im.save(path)
facade('facade.png'); base('base.png'); roof('roof.png')
print('ok')
