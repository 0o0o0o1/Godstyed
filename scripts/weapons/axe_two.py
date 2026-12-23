# 배틀엑스 5·6단계 한 장: 위 = 앞모습, 아래 = 머리 확대.   python axe_two.py <나온 jpg>      (그림: SRC=sword_axe PRE=axe bash great_low.sh "0 3" 1.1 28 "5 6")
import sys
from PIL import Image, ImageDraw, ImageFont
from glow_cmp import bloom
W = 'D:/god/exports/weapons/'; N = (('백야의 배틀엑스', '5단계 · 레전더리'), ('단죄의 배틀엑스', '6단계 · 데이사이드')); o = None; F = lambda s, b=True: ImageFont.truetype('C:/Windows/Fonts/' + ('malgunbd.ttf' if b else 'malgun.ttf'), s)
for i, t in enumerate((5, 6)):
    a = bloom(f'{W}axe{t}_0.png'); b = bloom(f'{W}axe{t}_3.png'); CW = 1180; b = b.resize((1130, round(b.height * 1130 / b.width)), 3)
    if o is None: o = Image.new('RGB', (CW * 2, a.height + b.height + 170), a.getpixel((4, 4))); d = ImageDraw.Draw(o)
    x = i * CW; o.paste(a, (x + (CW - a.width) // 2, 0)); d.text((x + CW // 2, a.height + 4), N[i][0], font=F(52), fill=(240, 234, 224), anchor='ma'); d.text((x + CW // 2, a.height + 76), N[i][1], font=F(36, False), fill=(172, 176, 190), anchor='ma'); o.paste(b, (x + 25, a.height + 150))
o.save(sys.argv[1], quality=91); print(o.size)
