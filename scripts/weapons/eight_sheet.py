# 8자루 콘셉트 이름표: python eight_sheet.py <레전더리 all_.jpg (1 3 5 7)> <데이사이드 all_.jpg (2 4 6 8)> <나온 이름 앞부분>
import sys
from PIL import Image, ImageDraw, ImageFont
F = lambda s, b=1: ImageFont.truetype('C:/Windows/Fonts/malgun%s.ttf' % ('bd' if b else ''), int(s)); W4 = ('검', '창', '단검', '헤비'); X = [a.split(',') for a in sys.argv[4:6]]     # 이름을 넷씩 줄 수도 있음
for f, g, N in ((sys.argv[1], '레전더리', ('칼날 고리', '세 갈래', '세 발톱', '전기톱')), (sys.argv[2], '데이사이드', ('가시덩굴', '나선 송곳', '전갈 꼬리', '짐승 턱'))):
    N = X[g == '데이사이드'] if X else N; i = Image.open(f).convert('RGB'); w = i.width // 4; T = int(w * .26); o = Image.new('RGB', (i.width, i.height + T), (40, 42, 46)); o.paste(i, (0, T)); d = ImageDraw.Draw(o)
    for t in range(4): x = t * w + w / 2; d.text((x, T * .34), N[t], font=F(w * .088), fill=(238, 236, 230), anchor='mm'); d.text((x, T * .76), f'{W4[t]} · {g}', font=F(w * .052, 0), fill=(172, 170, 164), anchor='mm')
    o.save(f'{sys.argv[3]}_{g}.jpg', quality=93); print(o.size)
