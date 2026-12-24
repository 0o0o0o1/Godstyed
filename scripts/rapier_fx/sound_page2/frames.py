# 2번 스킬 소리를 들어 보는 화면(index.html)에 쓸 움직이는 그림: thorn_make.py 의 빨리 보기를 촘촘한 시각으로 돌려 한 장짜리 조각 그림으로
#   python scripts/rapier_fx/sound_page2/frames.py   → exports/rapier_sound/page2/E.jpg L.jpg D.jpg (얼음 가시, 초당 30장) + be.jpg bd.jpg (나비 폭발만 남긴 것, 겹쳐 그림)
import inspect, math, os, re, sys
import numpy as np
from PIL import Image
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")); sys.path.insert(0, os.path.join(R, "scripts", "rapier_fx"))
import thorn_make as T
OUT = os.path.join(R, "exports", "rapier_sound", "page2"); os.makedirs(OUT, exist_ok=True)
N, C, W, H = 45, 8, 380, 330
src = inspect.getsource(T.look)
src = re.sub(r"times = \[[^\]]*\]", "times = [i / 30 + 1e-4 for i in range(%d)]" % N, src)
src = src.replace('cv2.putText(im, f"{t:.2f}", (8, 22), 0, .6, (255, 255, 255), 1, cv2.LINE_AA); ', "")
src = re.sub(r"    o = np\.concatenate\(\[np\.concatenate.*", "    return ims\n", src, flags=re.S)
ns = dict(vars(T)); exec(src, ns)


def sheet(ims, name, w, h, q=80):
    sh = Image.new("RGB", (w * C, h * math.ceil(len(ims) / C)))
    for i, im in enumerate(ims): sh.paste(im.resize((w, h), Image.LANCZOS), (w * (i % C), h * (i // C)))
    p = os.path.join(OUT, name + ".jpg"); sh.save(p, quality=q); print(name, len(ims), sh.size, os.path.getsize(p) // 1024, "KB")


if __name__ == "__main__":
    for g in ("Epic", "Legendary", "Deicide"): sheet([Image.fromarray(i) for i in ns["look"](g, "back")], g[0], W, H)
    for n, k in (("언커먼", "be"), ("데이사이드", "bd")):  # 폭발: 빈 장면을 빼서 빛나는 것만 남김 → 화면에서 더해 그림
        im = Image.open(os.path.join(R, "docs/handoff/레이피어사진/터짐_%s.gif" % n)); M = min(im.n_frames - 25, 40); a = []
        im.seek(im.n_frames - 1); z = np.asarray(im.convert("RGB"), "f4")
        for j in range(M):
            im.seek(25 + j); a.append(Image.fromarray(np.uint8(np.clip((np.asarray(im.convert("RGB"), "f4") - z) * 1.15 - 8, 0, 255))).crop((4, 62, 556, 398)))
        sheet(a, k, 440, 268, 74)
