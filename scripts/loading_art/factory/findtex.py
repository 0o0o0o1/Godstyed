# Studio 기록(SWT| 줄: 그림 번호·크기·점 6개)과 같은 PNG 를 이 PC 의 Roblox 저장 폴더에서 찾아 exports/loading_factory/tex/<번호>.png 로 저장
import glob, io, os, struct, sys
from multiprocessing import Pool
from PIL import Image
OUT = r"D:\god\exports\loading_factory\tex"
ROOT = os.path.expandvars(r"%LOCALAPPDATA%\Roblox\rbx-storage")


def wanted():
    W = {}
    for log in sorted(glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Roblox\logs\*Studio*last.log")), key=os.path.getmtime)[::-1][:4]:
        for line in open(log, encoding="utf-8", errors="replace"):
            i = line.find("SWT|")
            if i < 0:
                continue
            f = line[i:].split("|")
            if len(f) >= 7 and not os.path.exists(os.path.join(OUT, f[2] + ".png")):
                ps = [tuple(map(int, q.split(","))) for q in f[5].split(";")]
                W.setdefault((int(f[3]), int(f[4])), {})[f[2]] = ps
    return W


def job(a):
    d, W = a; out = []
    for f in os.scandir(os.path.join(ROOT, d)):
        try:
            with open(f.path, "rb") as fh:
                hd = fh.read(4096); i = hd.find(b"\x89PNG\r\n")
                if i < 0:
                    continue
                wh = struct.unpack(">II", hd[i + 16:i + 24])
                if wh not in W:
                    continue
                fh.seek(i); data = fh.read()
            im = Image.open(io.BytesIO(data)).convert("RGBA")
            for k, ps in W[wh].items():
                e = max(max(abs(p - q) for p, q in zip(im.getpixel((x, y))[:3], c)) if al else 0 for x, y, *c, al in ps)
                if e <= 3:
                    out.append((k, e, data))
        except Exception:
            pass
    return out


if __name__ == "__main__":
    W = wanted(); n = sum(len(v) for v in W.values()); print("찾을 그림", n, list(W), flush=True)
    ds = [d for d in os.listdir(ROOT) if len(d) == 2]; best = {}
    with Pool(5) as p:
        for i, r in enumerate(p.imap_unordered(job, [(d, W) for d in ds]), 1):
            for k, e, data in r:
                if k not in best or e < best[k]:
                    best[k] = e; open(os.path.join(OUT, k + ".png"), "wb").write(data)
            print(f"{i}/{len(ds)} 찾음 {len(best)}", flush=True)
    miss = [k for v in W.values() for k in v if k not in best]; print("못 찾음", len(miss), miss)
