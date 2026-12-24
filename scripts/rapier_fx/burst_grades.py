# 진짜 공격으로 녹화한 다섯 등급을 같은 순간끼리 나란히 붙인 비교 그림
#   python burst_grades.py <out.jpg> "언커먼:<녹화 폴더>:<터지는 순간의 녹화 시각>" ...  [--when .03,.12,...] [--side] [--w 한 칸 폭]
#   터지는 순간 = 가슴의 큰 번쩍임이 처음 나온 장 (한 장도 빼지 말고 잘라 보고 고를 것). 오른쪽 아래에 4분의 1로 줄인 같은 그림도 붙임 (줄여도 등급이 갈리는지 보려고)
import sys, glob, argparse, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
P = argparse.ArgumentParser(); P.add_argument('out'); P.add_argument('rows', nargs='+'); P.add_argument('--when', default='.03,.12,.21,.33,.48,.63,.80,1.0'); P.add_argument('--w', type=int, default=300); P.add_argument('--title', default=''); P.add_argument('--side', action='store_true'); A = P.parse_args()
WHEN = [float(x) for x in A.when.split(',')]; W, H = A.w, int(A.w * .8); X0, Y0, X1, Y1 = (.10, .02, .90, .98) if A.side else (.14, .13, .80, .79)      # 자르는 자리 (화면 높이 = 1, 가로는 가운데가 .5)
def load(row):                                                      # 필요한 장만 풀어서 빠르게
    name, d, t0 = row.split(':') if row.count(':') == 2 else (row.split(':')[0], ':'.join(row.split(':')[1:-1]), row.split(':')[-1]); f0 = glob.glob(d + '/*.mp4')[0]; c = cv2.VideoCapture(f0); T = []
    while c.grab(): T.append(c.get(cv2.CAP_PROP_POS_MSEC) / 1000)
    want = [int(np.abs(np.array(T) - float(t0) - q).argmin()) for q in WHEN]; c = cv2.VideoCapture(f0); got = {}; i = 0
    while c.grab():
        if i in want: got[i] = c.retrieve()[1]
        i += 1
        if i > max(want): break
    out = []
    for k in want: f = got[k]; h, w = f.shape[:2]; f = f[int(Y0 * h):int(Y1 * h), int(w / 2 + (X0 - .47) * h * 1.2):int(w / 2 + (X1 - .47) * h * 1.2)]; out.append(Image.fromarray(f[:, :, ::-1]).resize((W, H), Image.LANCZOS))
    return name, out
with ThreadPoolExecutor(5) as p: R = list(p.map(load, A.rows))
F = lambda z: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', z); L, top, g = 126, 70 if A.title else 34, 4
S = Image.new('RGB', (L + (W + g) * len(WHEN), top + (H + g) * len(R)), (10, 11, 16)); D = ImageDraw.Draw(S)
if A.title: D.text((14, 8), A.title, font=F(22), fill=(235, 242, 250))
for i, q in enumerate(WHEN): D.text((L + i * (W + g) + 8, top - 26), '+%.2f초' % q, font=F(16), fill=(255, 220, 120))
for j, (n, ims) in enumerate(R):
    D.text((10, top + j * (H + g) + H // 2 - 14), n, font=F(20), fill=(190, 225, 255))
    for i, im in enumerate(ims): S.paste(im, (L + i * (W + g), top + j * (H + g)))
S.save(A.out, quality=88); S.resize((S.width // 4, S.height // 4), Image.LANCZOS).save(A.out.replace('.jpg', '_작게.jpg'), quality=90); print(S.size)
