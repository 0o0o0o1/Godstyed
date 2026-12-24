# 들어 보는 화면(index.html)에 쓸 폭발 그림: 견본 GIF 의 '게임 시점 · 어두운 곳' 칸을 한 장짜리 조각 그림으로
#   python scripts/rapier_fx/sound_page/frames.py   → exports/rapier_sound/u.jpg, d.jpg
import math, os
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")
W, H, C = 440, 268, 8
for n, k in (("언커먼", "u"), ("데이사이드", "d")):
    im = Image.open(os.path.join(R, "docs/handoff/레이피어사진/터짐_%s.gif" % n)); N = im.n_frames - 25
    sh = Image.new("RGB", (W * C, H * math.ceil((N + 1) / C)))
    for j in range(N + 1):  # 0번 = 다 끝난 빈 장면, 1번 = 번쩍임(GIF 25번째 장)
        im.seek(24 + j if j else im.n_frames - 1)
        sh.paste(im.convert("RGB").crop((4, 62, 556, 398)).resize((W, H), Image.LANCZOS), (W * (j % C), H * (j // C)))
    sh.save(os.path.join(R, "exports/rapier_sound", k + ".jpg"), quality=76); print(k, N)
