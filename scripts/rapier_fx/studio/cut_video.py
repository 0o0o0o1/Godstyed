# video_capture 로 녹화한 폴더에서 장면을 잘라 바둑판 한 장으로 (왼쪽 위 숫자 = 녹화 시각)
#   시작초에 쉼표로 여러 시각(1.6,1.9,2.4)을 주면 그 시각만 (끝초·장 수는 무시)
#   python cut_video.py <녹화 폴더> <out.jpg> <시작초> <끝초> <장 수> <가로 칸> [자르기 x0,y0,x1,y1 (0~1)] [한 칸 폭]
import sys, glob, cv2, numpy as np
d, out, t0, t1, n, cols = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6])
x0, y0, x1, y1 = [float(x) for x in sys.argv[7].split(',')] if len(sys.argv) > 7 else (0, 0, 1, 1); W = int(sys.argv[8]) if len(sys.argv) > 8 else 480
c = cv2.VideoCapture(glob.glob(d + '/*.mp4')[0]); F, T = [], []
while True:
    ok, f = c.read()
    if not ok: break
    T.append(c.get(cv2.CAP_PROP_POS_MSEC) / 1000); F.append(f)
T = np.array(T); ims = []; print(len(F), F[0].shape, round(T[-1], 2))
for t in ([float(x) for x in t0.split(',')] if ',' in t0 else np.linspace(float(t0), t1, n)):
    i = int(np.abs(T - t).argmin()); h, w = F[i].shape[:2]; f = F[i][int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    f = cv2.resize(f, (W, int(f.shape[0] * W / f.shape[1])), interpolation=cv2.INTER_AREA); cv2.putText(f, '%.2f' % T[i], (6, 18), 0, .55, (120, 220, 255), 1); ims.append(f)
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imencode('.jpg', np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]), [1, 88])[1].tofile(out)
