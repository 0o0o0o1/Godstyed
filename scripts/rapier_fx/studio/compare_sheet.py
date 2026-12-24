# 견본(Blender)과 게임 녹화를 같은 순간끼리 위아래로 붙인 비교 그림
#   python compare_sheet.py <녹화 폴더> <out.jpg> <u|d> <제목> <장면...>
#   장면 = 이름:어두움(dark|day):카메라(game|side):터지는 순간의 녹화 시각(초)      예) "밤 · 게임 시점:dark:game:9.34"
#   터지는 순간 = 가슴의 큰 번쩍임이 처음 나온 장 (밝기가 가장 크게 바뀐 장이 아님, 한 장도 빼지 말고 잘라서 고를 것)
#   견본 칸은 burst_sheet.comp 로 그 장을 바로 합성 (exports/rapier_fx/burst 의 렌더가 있어야 함)
import sys, os, glob, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding='utf-8'); H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
d, out, g, title, shots = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], [s.rsplit(':', 3) for s in sys.argv[5:]]
KEEP, sys.argv = sys.argv, ['x']  # burst_sheet 는 불러올 때 인자를 봄
import burst_sheet as B
from burst_time import tm, N
F = lambda z: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', z)
c = cv2.VideoCapture(glob.glob(d + '/*.mp4')[0]); T, V = [], []
while True:
    ok, f = c.read()
    if not ok: break
    T.append(c.get(cv2.CAP_PROP_POS_MSEC) / 1000); V.append(f)
T = np.array(T)
WHEN = {'d': [-.12, .03, .09, .3, .54, .75, 1.02, 1.6], 'u': [-.12, .03, .09, .15, .3, .5, .75, 1.05]}[g]
w, h = 400, 274; S = Image.new('RGB', (w * len(WHEN) + 6 * (len(WHEN) - 1), 58 + len(shots) * (2 * h + 44)), (10, 11, 16)); D = ImageDraw.Draw(S); D.text((14, 12), title, font=F(26), fill=(235, 242, 250)); y = 58
times = np.array([tm(g, i) for i in range(N[g])])
for name, l, v, t0 in shots:
    D.text((14, y + 4), name + '   (위 = 견본, 아래 = 마을 게임 화면)', font=F(19), fill=(150, 205, 255)); y += 34
    for i, q in enumerate(WHEN):
        x = i * (w + 6); k = int(np.abs(times - q).argmin()); r = B.comp(g, v, l, k); a = r.height / r.width; r = r.resize((w, int(w * a)), Image.LANCZOS); o = max(0, (r.height - h) // 2); S.paste(r.crop((0, o, w, o + h)), (x, y))
        f = V[int(np.abs(T - float(t0) - q).argmin())]; H_, W_ = f.shape[:2]; m = Image.fromarray(f[:, :, ::-1])
        if v == 'game': m = m.crop((int(W_ * .5 - H_ * .42 * w / h), int(H_ * .06), int(W_ * .5 + H_ * .42 * w / h), int(H_ * .9)))
        else: ww = W_; hh = ww * h / w; m = m.crop((0, int(H_ - hh) if hh < H_ else 0, W_, H_))
        S.paste(m.resize((w, h), Image.LANCZOS), (x, y + h)); D.text((x + 9, y + 5), '%+.2f초' % q, font=F(15), fill=(255, 220, 120) if l == 'dark' else (120, 62, 0))
    y += 2 * h + 10
S.save(out, quality=88); print('OK', S.size)
