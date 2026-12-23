# 보라 무기: 보랏빛 번짐(게임의 블룸 자리)을 얹고 사용자 사진과 나란히.  python glow_cmp.py <사진 png> <나온 jpg> <렌더 png…>
import sys, os
import numpy as np
from PIL import Image, ImageFilter
def bloom(f, k=1.):
    g = f.replace('.png', '_g.png'); i = Image.open(f).convert('RGB'); a = np.asarray(i, float) / 255; m = np.clip((a[..., 2] - a[..., 1] - .22) * 1.8, 0, 1); M = Image.fromarray((m * 255).astype('uint8')); s = i.height / 1000
    if os.path.exists(g):                                          # 흰빛 무기(배틀엑스): 빛만 따로 그린 장으로 번짐
        q = np.asarray(Image.open(g).convert('RGB'), float).reshape(-1, 3); q = q[q.max(1) > 90]; t_ = q.mean(0) / max(1., q.mean(0).max()) if len(q) else np.ones(3); T = np.array([.62, .82, 1.]) if t_.min() > .85 else t_; M = Image.fromarray(np.asarray(Image.open(g).convert('RGB')).max(2))      # T = 번지는 빛의 색 (흰빛 / 잉걸불)
        for r, w in ((2, .5), (8, .6), (26, .55)): b = np.asarray(M.filter(ImageFilter.GaussianBlur(r * s)), float)[..., None] / 255; a = 1 - (1 - a) * (1 - np.clip(b * w * k * T, 0, 1))
        return Image.fromarray((a * 255).astype('uint8'))
    for r, w in ((3, .35), (12, .45), (45, .60)): b = np.asarray(M.filter(ImageFilter.GaussianBlur(r * s)), float)[..., None] / 255; a = 1 - (1 - a) * (1 - np.clip(b * w * k * np.array([.50, .20, 1.]), 0, 1))
    return Image.fromarray((a * 255).astype('uint8'))
if __name__ == '__main__':
    I = [Image.open(sys.argv[1]).convert('RGB')] + [bloom(f) for f in sys.argv[3:]]; h = 1000; I = [i.resize((round(i.width * h / i.height), h), 3) for i in I]; o = Image.new('RGB', (sum(i.width for i in I), h)); x = 0
    for i in I: o.paste(i, (x, 0)); x += i.width
    o.save(sys.argv[2], quality=90); print(o.size)
