# 로딩 화면에서 보이는 모습 확인판: python scripts/loading_art/city/check_view.py <그림.png> [배경확대 1.08]
# LoadingView 와 같은 규칙: 화면을 꽉 채우고 넘치는 쪽은 잘림, 천천히 1.04 → 1.12 배, 어두운 덮개 = (0, 1) (0.4, 1) (0.78, 0.15) (1, 0) 투명도, 바탕색 (11, 10, 9)
import sys
import numpy as np
from PIL import Image, ImageDraw
im = Image.open(sys.argv[1]).convert("RGB"); z = float(sys.argv[2]) if len(sys.argv) > 2 else 1.08; W, H = im.size; out = []
for name, ar in (("20:9", 20 / 9), ("16:9", 16 / 9), ("4:3", 4 / 3)):
    h = 480; w = int(h * ar); s = max(w / W, h / H) * z; q = im.resize((round(W * s), round(H * s)), Image.LANCZOS); x, y = (q.width - w) // 2, (q.height - h) // 2; q = q.crop((x, y, x + w, y + h))
    t = np.interp((np.arange(h) + .5) / h, [0, .4, .78, 1], [1, 1, .15, 0])[:, None, None]; a = np.asarray(q).astype(float) * t + np.array([11, 10, 9]) * (1 - t); d = Image.fromarray(a.astype(np.uint8)); g = ImageDraw.Draw(d); k = h / 720
    g.rectangle((72 * k, h - 240 * k, 72 * k + 300 * k, h - 170 * k), outline=(190, 184, 172))        # 제목 글자 자리
    out.append((q, d))
S = Image.new("RGB", (max(a.width for a, _ in out) * 2 + 10, 3 * 490), (255, 255, 255))
for i, (a, b) in enumerate(out):
    S.paste(a, (0, i * 490)); S.paste(b, (S.width // 2 + 5, i * 490))
p = r"D:\god\exports\loading_art_city\view.jpg"; S.save(p, quality=90)
g = np.asarray(im.convert("L")).astype(float); top = g[:int(H * .6)]; print(p, "밝기 평균 %.0f, 위 60%% 평균 %.0f, 위 60%% 대비 %.0f" % (g.mean(), top.mean(), top.std()))
Image.fromarray(np.asarray(im.convert("L").resize((200, 100), Image.LANCZOS))).resize((800, 400), Image.NEAREST).save(r"D:\god\exports\loading_art_city\gray200.png")
