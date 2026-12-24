# 터지는 장면 합치기: burst_render 결과 → 움직이는 그림·펼친 그림 (docs/handoff/레이피어사진/터짐_*).
#   python burst_sheet.py key <u|d> <장 목록> <out.jpg> [배율]   확인용 (줄 = 게임/옆 × 어두운 곳/밝은 낮)
#   python burst_sheet.py gif <u|d>     python burst_sheet.py sheet <u|d>
import os, sys, math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from burst_time import *
H = os.path.dirname(os.path.abspath(__file__)); I = os.path.join(H, '..', '..', 'exports', 'rapier_fx', 'burst'); O = os.path.join(H, '..', '..', 'docs', 'handoff', '레이피어사진')
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', s); W, HH, M = 700, 480, 15; NM = {'u': '언커먼', 'd': '데이사이드'}
@lru_cache(64)
def plate(n): return np.asarray(Image.open(os.path.join(I, n + '.png')).convert('RGB'), 'f4') / 255
def rgba(n): p = np.asarray(Image.open(os.path.join(I, n + '.png')).convert('RGBA'), 'f4') / 255; return p[..., :3], p[..., 3:]
def blur(x, r): return np.asarray(Image.fromarray((np.clip(x, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(r)), 'f4') / 255
def shake(g, v, t):                                                 # 화면 흔들림 (게임 시점만): 터질 때 아주 짧게
    if v != 'game': return 0, 0
    x = y = 0.
    for t0, a in ((0., 7. if g == 'u' else 10.),) + (((BIG_BREAK, 5.),) if g == 'd' else ()):
        if t >= t0 - 1e-6: k = t - t0; d = a * math.exp(-k / .075); x += d * math.cos(k * 95 + .6); y += d * math.sin(k * 80 + 1.2)
    return int(round(max(-M, min(M, x)))), int(round(max(-M, min(M, y))))
def comp(g, v, l, f):
    t = tm(g, f); k = key(g, f); L = light(g, t); x = plate(f'{g}_{v}_{l}_{k}') + plate(f'{g}_{v}_spill_{k}') * L * (.95 if l == 'dark' else .60)
    c, a = rgba(f'{g}_{v}_mist_{f:03d}'); a = np.asarray(Image.fromarray((a[..., 0] * 255).astype('u1')).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1.3)), 'f4')[..., None] / 255; c = 1.; lit = np.array((.17, .22, .31)) + np.array((.40, .72, 1.)) * min(1.1, L * 1.3) * .75 if l == 'dark' else np.array((.90, .95, 1.)); x = x * (1 - a * .92) + lit * c * a * .92
    c, a = rgba(f'{g}_{v}_fx_{f:03d}'); x = x * (1 - a) + c * a; h = c * a * np.clip(c.max(-1, keepdims=True) * 1.7 - .75, 0, 1); b = sum(blur(h, r) * w for r, w in ((2.5, .55), (8, .75), (24, .8))) * (.62 if l == 'dark' else .30); x = 1 - (1 - np.clip(x, 0, 1)) * (1 - np.clip(b, 0, 1))
    dx, dy = shake(g, v, t); return Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype('u1')).crop((M + dx, M + dy, M + dx + W, M + dy + HH))
def write_gif(n, G, D_, pal):                                         # 255번 = 앞 장 그대로 (Pillow 가 안 바뀐 점을 비워 주지 않아 직접 씀)
    from PIL.GifImagePlugin import getdata
    p = bytes(pal.getpalette()); p = (p + bytes(768))[:768]; w, h = G[0].size
    with open(n, 'wb') as f:
        f.write(b'GIF89a' + w.to_bytes(2, 'little') + h.to_bytes(2, 'little') + bytes((0xF7, 0, 0)) + p + bytes((0x21, 0xFF, 11)) + b'NETSCAPE2.0' + bytes((3, 1, 0, 0, 0)))
        for i, (im, d) in enumerate(zip(G, D_)): im.putpalette(p); [f.write(x) for x in getdata(im, (0, 0), duration=d, disposal=1, **({'transparency': 255} if i else {}))]
        f.write(b';')
ROWS = [('game', 'dark'), ('game', 'day'), ('side', 'dark'), ('side', 'day')]; LB = {('game', 'dark'): '게임 시점 · 어두운 곳', ('game', 'day'): '게임 시점 · 밝은 낮', ('side', 'dark'): '옆 · 어두운 곳', ('side', 'day'): '옆 · 밝은 낮'}
if __name__ == '__main__':
    if sys.argv[1] == 'key':
        g, fs, out = sys.argv[2], [int(x) for x in sys.argv[3].split(',')], sys.argv[4]; z = float(sys.argv[5]) if len(sys.argv) > 5 else .5; rows = [r for r in ROWS if len(sys.argv) < 7 or '%s-%s' % r in sys.argv[6]]; w, h = int(W * z), int(HH * z); S = Image.new('RGB', (w * len(fs), h * len(rows)))
        for i, f in enumerate(fs):
            for j, (v, l) in enumerate(rows): S.paste(comp(g, v, l, f).resize((w, h), Image.LANCZOS), (i * w, j * h)); ImageDraw.Draw(S).text((i * w + 6, j * h + 4), '%.2f' % tm(g, f), font=F(13), fill=(255, 220, 120))
        S.save(out, quality=92)
    PH = {'u': [(14, '칼 둘레에 다섯 마리'), (21, '여섯 번째 맞힘 → 적에게'), (25, '번쩍임'), (28, '깨진 얼음 고리'), (33, '나선으로 퍼짐'), (39, '떼가 넓어짐'), (46, '끝에서부터 가루로'), (60, '찬 김만 남음')], 'd': [(21, '세 번째 맞힘 → 적에게'), (25, '번쩍임'), (28, '큰 나비가 펼쳐짐'), (35, '숨 고르기'), (43, '내려치며 떼로 흩어짐'), (50, '나선으로 퍼짐'), (59, '끝에서부터 가루로'), (85, '찬 김만 남음')]}
    TT = {'u': '언커먼 — 작은 폭발', 'd': '데이사이드 — 큰 나비가 펼쳐졌다가 떼로'}
    def text(d, xy, s, z, c=(235, 242, 250), l='dark'):             # 밝은 칸에는 어두운 글씨
        if l == 'day': d.text(xy, s, font=F(z), fill=(24, 34, 52) if c[2] > 200 else (120, 62, 0)); return
        d.text((xy[0] + 1, xy[1] + 1), s, font=F(z), fill=(0, 0, 0)); d.text(xy, s, font=F(z), fill=c)
    if sys.argv[1] == 'gif':                                        # 네 칸 한 장: python burst_sheet.py gif <u|d> [slow]
        from concurrent.futures import ThreadPoolExecutor
        g, slow = sys.argv[2], 'slow' in sys.argv; R = ROWS[:2] if slow else ROWS; hh = 44; w, h = W * 2 + 6, hh + (HH + 6) * (len(R) // 2) - 6
        def one(f):
            S = Image.new('RGB', (w, h), (10, 11, 16)); d = ImageDraw.Draw(S); text(d, (14, 8), TT[g] + ('  (3배 느리게)' if slow else ''), 22); t = tm(g, f); a, b = TIME[g]; X = lambda q: int(w - 420 + 400 * (q - a) / (b - a)); d.rectangle([X(a), 21, X(b), 23], fill=(52, 60, 76)); d.rectangle([X(a), 21, X(t), 23], fill=(120, 190, 240)); d.rectangle([X(0) - 1, 15, X(0) + 1, 29], fill=(255, 220, 120))
            for i, (v, l) in enumerate(R): x, y = (i % 2) * (W + 6), hh + (i // 2) * (HH + 6); S.paste(comp(g, v, l, f), (x, y)); text(d, (x + 12, y + 8), LB[v, l], 17, l=l)
            return S
        Z = 1120; h2 = int(h * Z / w)
        with ThreadPoolExecutor(6) as ex: G = list(ex.map(lambda f: one(f).resize((Z, h2), Image.LANCZOS), range(N[g])))
        k = [int(round(x)) for x in np.linspace(0, N[g] - 1, 9)] + [25, 26, 28, 31]; pal = Image.fromarray(np.vstack([np.asarray(G[i].resize((Z // 2, h2 // 2))) for i in k])).quantize(250, method=Image.Quantize.MEDIANCUT, kmeans=1); shown = None; Q = []
        for x in G:                                                  # 거의 안 바뀐 점은 앞 장 것을 그대로 둠 → 파일이 훨씬 작아짐 (눈에는 안 띔)
            q = np.asarray(x.quantize(palette=pal, dither=0)); c = np.asarray(x, 'i2')
            if shown is not None: same = np.abs(c - shown).max(-1) <= np.where(c.max(-1) < 110, 3, 7); q = np.where(same, 255, q); shown = np.where(same[..., None], shown, c)
            else: shown = c
            im = Image.fromarray(q.astype('u1'), 'P'); im.putpalette(pal.getpalette()); Q.append(im)
        G = Q; n = os.path.join(O, '터짐_%s%s.gif' % (NM[g], '_느리게' if slow else '')); D_ = [90 if slow else 30] * len(G); D_[-1] = 700; write_gif(n, G, D_, pal); print('OK', os.path.basename(n), round(os.path.getsize(n) / 1e6, 1), 'MB', flush=True)
    if sys.argv[1] == 'sheet':                                      # 주요 순간 여덟 칸 × 두 줄(게임 시점 어두운 곳 · 밝은 낮) + 옆
        g = sys.argv[2]; P_ = PH[g]; w, h = 560, 384; S = Image.new('RGB', (w * 4 + 18, 54 + 4 * (h + 6) + 20), (10, 11, 16)); d = ImageDraw.Draw(S); text(d, (16, 10), '%s   (%s)' % (TT[g], '위 두 줄 = 게임 시점, 아래 두 줄 = 옆에서'), 26); y = 54
        for v in ('game', 'side'):
            for r in (0, 1):
                l = ('dark', 'day')[r]; q = P_[r::2] if v == 'side' else P_[r * 4:r * 4 + 4]
                for i, (f, s) in enumerate(q): l = 'dark' if (v == 'game' and i % 2 == 0) or (v == 'side' and r == 0) else 'day'; x = i * (w + 6); S.paste(comp(g, v, l, f).resize((w, h), Image.LANCZOS), (x, y)); text(d, (x + 12, y + 8), s, 20, l=l); text(d, (x + 12, y + 36), '%+.2f초' % tm(g, f), 15, (255, 220, 120), l)
                y += h + 6
            y += 20
        S.save(os.path.join(O, '터짐_%s_펼친그림.jpg' % NM[g]), quality=90); print('OK sheet', g, flush=True)
