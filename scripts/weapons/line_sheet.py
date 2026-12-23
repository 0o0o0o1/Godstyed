# 원래 커먼·언커먼(게임에서 찍은 옆 사진, 초록 배경 지움) + 새 레어~데이사이드 렌더를 한 장으로.
#   python line_sheet.py <old_side.jpg> <all_전체.jpg(FR=2.45,7.7)> <all_손잡이.jpg(0.95,3.1)> <나온 이름 앞부분> [레어,에픽,레전더리,데이사이드 이름]
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
old, full, hilt = [Image.open(p).convert('RGB') for p in sys.argv[1:4]]; o = old.rotate(-90, expand=True); PX = 1914 / 7.708; ZC = 2.45
a = np.asarray(o, float) / 255; key = np.clip((a[..., 1] - np.maximum(a[..., 0], a[..., 2]) - .22) / .5, 0, 1); al = Image.fromarray(((1 - key) * 255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.7)); al = np.asarray(al, float)[..., None] / 255
sp = a.copy(); sp[..., 1] = np.where(al[..., 0] < .98, np.minimum(sp[..., 1], np.maximum(sp[..., 0], sp[..., 2])), sp[..., 1]); lin = np.clip(sp, 0, 1) ** 2.2 * .72; sp = lin ** (1 / 2.2)
CX = (o.width - 1 - 580, o.width - 1 - 205)                        # 손잡이 가운데 (커먼, 언커먼)


def cell(i, z, h, W, H, bg):
    k = PX * h / H; w = W * k; cy = o.height / 2 - (z - ZC) * PX; box = (CX[i] - w / 2, cy - H * k / 2, CX[i] + w / 2, cy + H * k / 2)
    rgba = Image.fromarray((np.concatenate([sp, al], 2) * 255).astype('uint8'), 'RGBA'); g = Image.new('RGBA', (int(w) + 2, int(H * k) + 2), (0, 0, 0, 0)); g.paste(rgba, (int(-box[0]), int(-box[1])))
    if i == 0: gg = np.asarray(g).copy(); gg[:, int(w * .5 + 215):, 3] = 0; g = Image.fromarray(gg)
    else: gg = np.asarray(g).copy(); gg[:, :max(0, int(w * .5 - 190)), 3] = 0; g = Image.fromarray(gg)
    b = Image.new('RGB', (W, H), bg); g = g.resize((W, H), Image.LANCZOS); b.paste(g, (0, 0), g); return b


F = lambda s, b=1: ImageFont.truetype('C:/Windows/Fonts/malgun%s.ttf' % ('bd' if b else ''), int(s))
N = (('커먼', '원래 검 그대로'), ('언커먼', '원래 검 그대로'), ('레어', '톱등 장검'), ('에픽', '뼈대 검'), ('레전더리', '두 날 검'), ('데이사이드', '이어 붙인 검'))
if len(sys.argv) > 5: N = N[:2] + tuple((a[0], b) for a, b in zip(N[2:], sys.argv[5].split(',')))   # 다른 안의 이름 넷
for src, z, h, c, tag in ((full, 2.45, 7.7, 6, '전체'), (hilt, float(sys.argv[6]) if len(sys.argv) > 6 else .95, 3.1, 3, '손잡이')):
    W = src.width // 4; H = src.height; bg = tuple(int(v) for v in np.median(np.asarray(src)[4:30, 4:60].reshape(-1, 3), 0)); T = int(W * (.23 if c == 6 else .15)); r = 6 // c; out = Image.new('RGB', (W * c, (H + T) * r), (40, 42, 46)); d = ImageDraw.Draw(out)
    for t in range(6):
        x, y = t % c * W, t // c * (H + T); out.paste(cell(t, z, h, W, H, bg) if t < 2 else src.crop(((t - 2) * W, 0, (t - 1) * W, H)), (x, y + T)); q = W / 470 if c == 6 else W / 700
        d.text((x + W / 2, y + T * .36), N[t][0], font=F(42 * q), fill=(236, 234, 228), anchor='mm'); d.text((x + W / 2, y + T * .78), N[t][1], font=F(26 * q, 0), fill=(170, 168, 162), anchor='mm')
    out.save(f'{sys.argv[4]}_{tag}.jpg', quality=93); print(out.size)
