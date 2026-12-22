# 기존 헤비 성유물과 같은 새김: 굵기 22px 의 둥근 선(가운데가 아주 조금 두꺼움) · 룬 색 (254,231,167) · 빛 (255,178,84), 빛 세기는 기존 그림에서 잰 값
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runes, finish
arc = lambda cx, cy, rx, ry, a0, a1: [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 40)]
LINES = {   # −1..1
    'ground_slam': [[(0, 1), (0, -.38)], [(-.38, .02), (0, -.42), (.38, .02)], [(-1, -.62), (1, -.62)], [(-.62, -.3), (-.78, .1)], [(.62, -.3), (.78, .1)], [(-.3, -.92), (-.5, -.92)], [(.3, -.92), (.5, -.92)]],
    'execution_slam': [[(0, 1), (0, -.5)], [(-.86, .28), (0, -.56), (.86, .28)], [(-.46, .84), (0, .38), (.46, .84)], [(-.9, -.9), (-.26, -.9)], [(.26, -.9), (.9, -.9)], [(-.72, -.36), (-.5, -.56)], [(.72, -.36), (.5, -.56)]],
}
def linemask(name, k, cx, cy, w=22, n=1024):
    S = 3; im = Image.new('L', (n * S, n * S)); d = ImageDraw.Draw(im)
    for P in LINES[name]:
        q = [(cx + x * k, cy - y * k) for x, y in P]; seg = [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(q, q[1:])]; L = sum(seg); s = 0; m = max(60, int(L)); cum = np.r_[0, np.cumsum(seg)]
        for t in np.linspace(0, L, m): x, y = np.interp(t, cum, [p[0] for p in q]), np.interp(t, cum, [p[1] for p in q]); r = w / 2 * (.78 + .22 * math.sin(math.pi * t / L)); d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255)
    return np.asarray(im.resize((n, n), Image.BOX), float) / 255
CORE, GLOW = np.array([254, 231, 167]) / 255, np.array([255, 178, 84]) / 255
def engrave(base, f, core=CORE, glow=GLOW):       # 기존 그림에서 잰 빛 세기 b(거리)
    d = nd.distance_transform_edt(f < .5); b = np.interp(d, [0, 2, 4, 9, 14, 20, 30, 42], [.80, .70, .60, .35, .21, .12, .04, 0]); b = finish.G(b * np.maximum(1, 0), 1.0)[..., None]; k = np.clip(f, 0, 1)[..., None]; c = base * (1 - b) + glow * b; return c * (1 - k) + core * k


if __name__ == '__main__':
    B = finish.load(finish.HC); a = B[..., 3]; s = (a > .97)[..., None]; font = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 30); c = 440; W = Image.new('RGB', (c * 5, c + 130), (24, 26, 32)); D = ImageDraw.Draw(W); its = [(Image.open(finish.HB).convert('RGBA'), '지금 게임')]
    for nme in LINES: o = np.where(s, engrave(B[..., :3], linemask(nme, 205, 512, 560)), B[..., :3]); its.append((Image.fromarray((np.dstack([o, a]) * 255).astype('uint8')), '가: 둥근 선'))
    for nme in LINES: f = np.zeros((1024, 1024)); k = 430; f[566 - 215:566 + 215, 512 - 215:512 + 215] = runes.field(nme, k, 1.12); o = np.where(s, engrave(B[..., :3], f), B[..., :3]); its.append((Image.fromarray((np.dstack([o, a]) * 255).astype('uint8')), '나: 칼날'))
    for i, (im, t) in enumerate(its): q = im.crop((90, 90, 940, 940)).resize((c - 10, c - 10), Image.LANCZOS); W.paste(q, (i * c + 5, 5), q); D.text((i * c + 30, c + 45), t, font=font, fill=(255, 226, 140)); q = im.resize((90, 90), Image.LANCZOS); W.paste(q, (i * c + c - 110, c + 15), q)
    W.save(os.path.join(finish.OUT, '_heavy_ab.png'))
