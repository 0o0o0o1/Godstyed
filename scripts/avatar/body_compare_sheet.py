# 체형 견본 세 장(옷만·방어구 앞·방어구 뒤)을 이름표 붙여 한 장으로: python scripts/avatar/body_compare_sheet.py [이름=final]
import os, sys
from PIL import Image, ImageDraw, ImageFont
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
tag = sys.argv[1] if len(sys.argv) > 1 else "final"
ims = [Image.open(os.path.join(R, "exports", "avatar", f"{tag}_{i}.png")).convert("RGB") for i in (1, 2, 3)]
W, H = ims[0].size
f = lambda s, b=False: ImageFont.truetype(r"C:\Windows\Fonts\malgun%s.ttf" % ("bd" if b else ""), s)
top, bar = 92, 54
out = Image.new("RGB", (W, top + (H + bar) * 3), (24, 25, 27))
d = ImageDraw.Draw(out)
XS = [[0.215, 0.50, 0.785], [0.255, 0.565, 0.87], [0.19, 0.50, 0.80]]     # 줄마다 세 사람의 가로 자리
for x, t in zip((0.18, 0.5, 0.82), ("네모 (지금 게임 몸)", "중간형 (추천)", "현실 체형")):
    d.text((W * x, top / 2), t, font=f(38, True), fill=(255, 196, 92) if "추천" in t else (235, 235, 235), anchor="mm")
for i, (im, t) in enumerate(zip(ims, ("옷만 입은 모습", "지금 게임 방어구와 검을 그대로 입힌 모습", "플레이할 때 주로 보이는 뒷모습"))):
    y = top + i * (H + bar)
    d.text((28, y + bar / 2), t, font=f(27), fill=(200, 200, 200), anchor="lm")
    out.paste(im, (0, y + bar))
p = os.path.join(R, "docs", "아바타_체형_견본.jpg")
out.save(p, quality=91)
print(p, out.size, os.path.getsize(p) // 1024, "KB")
