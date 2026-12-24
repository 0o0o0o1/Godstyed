# 1·2·3타를 이어서 보여 줄 그림 묶기.   python scripts/rapier/combo_sheet.py → docs/handoff/레이피어사진/ 의 3연타_실제빠르기.gif · 3연타_느리게.gif · 2·3타_펼친그림.jpg
#   재료 (exports/anim_ref/rapier/cap/, 화면 1449×788, 모두 NOTEXT): 1타 = motion_side1~3·motion_game1~3 의 앞 30칸, 2·3타 = combo_side1~5 (4×3칸), combo_game1~5 (6×2칸),
#          combo_tall (4×2칸, i = 32~39 — 칼을 세워 위로 잘리는 장면만 옆모습 카메라 가운데 높이를 -.7 → 1.3 으로 올려 찍음). 시각 = (.4 + 1.2 × i) / 60 초, 1·2·3타 맞는 순간 = i 13·43·73
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): src = open(__file__.replace("combo_sheet", "motion_sheet"), encoding="utf-8").read().replace("gif(); sheet(); ab()", ""); exec(src)
A, B, C_ = list(range(30, 42)), [42, 43, 44, 45, 46, 47, 49, 51, 53, 55, 57, 59], list(range(60, 72)); IDX = list(range(30)) + A + B + C_ + [72, 73, 74, 75, 76, 77, 79, 81, 83, 85, 87, 89] + list(range(91, 114, 2)); BG = (176, 182, 188)
def cut(name, cols, rows, w, h): im = Image.open(os.path.join(CAP, name + ".jpg")).convert("RGB"); return [im.crop((c * w, r * h, c * w + w, r * h + h)) for r in range(rows) for c in range(cols)]
def tall(im): o = Image.new("RGB", (362, 388), BG); o.paste(im, (0, 126)); return o
S = [tall(x) for x in cells("motion_side", 4, 3, 362, 262)[:30] + [y for k in range(1, 6) for y in cut(f"combo_side{k}", 4, 3, 362, 262)]]
for i, x in zip(range(32, 40), cut("combo_tall", 4, 2, 362, 394)): S[IDX.index(i)] = x.crop((0, 0, 362, 388))
S, Gm = still([x.crop((0, 18, 360, 352)) for x in S]), still(cells("motion_game", 6, 2, 241, 394)[:30] + [y for k in range(1, 6) for y in cut(f"combo_game{k}", 6, 2, 241, 394)]); at = lambda i: (.4 + 1.2 * i) / 60; END3 = 2.3
def name(i):
    n = min(i // 30, 2); u = at(i) - .6 * n; ph = "당김" if u < .14 else "찌름" if u < HIT - 1e-6 else "맞는 순간" if u < .28 else "잠깐 멈춤" if u < (.35, .35, .43)[n] else "돌아옴" if u < (.6, .6, .95)[n] else "준비"; return n + 1, u, ph


def frame3(k, tag):
    i = IDX[k]; n, u, ph = name(i); K = 1.25; s = S[k].resize((round(360 * K), round(334 * K)), Image.LANCZOS); g = Gm[k].resize((round(241 * s.height / 394), s.height), Image.LANCZOS)
    im = Image.new("RGB", (s.width + g.width + 6, s.height + 62), (28, 30, 36)); im.paste(s, (0, 34)); im.paste(g, (s.width + 6, 34)); d = ImageDraw.Draw(im)
    d.text((8, 5), f"{n}타", font=F(19), fill=(255, 235, 170)); d.text((56, 6), f"{u:.2f}초  {ph}", font=F(17), fill=(255, 120, 100) if i % 30 == 13 and i < 90 else (255, 255, 255)); d.text((s.width - 100, 6), tag, font=F(17), fill=(255, 235, 170)); d.text((s.width + 14, 6), "게임 시점 (등 뒤)", font=F(17), fill=(140, 200, 235))
    y = im.height - 22; x = lambda q: 8 + (im.width - 16) * q / END3; d.rectangle((x(0), y + 2, x(END3), y + 8), fill=(80, 84, 94)); d.rectangle((x(0), y + 2, x(at(i)), y + 8), fill=(90, 190, 235))
    for q in (0, 1, 2): d.rectangle((x(q * .6 + HIT) - 2, y - 3, x(q * .6 + HIT) + 2, y + 13), fill=(255, 90, 80))
    return im


def gif3():
    step = [b - a for a, b in zip(IDX, IDX[1:])] + [1]
    for tag, d, out in (("실제 빠르기", 20, "3연타_실제빠르기.gif"), ("4배 느리게", 80, "3연타_느리게.gif")):
        fr = [frame3(k, tag) for k in range(len(IDX))]; ms = [d * step[k] + (500 if k in (0, len(IDX) - 1) else 0) for k in range(len(IDX))]; h = fr[0].height; w = fr[0].width
        base = Image.new("RGB", (w, h * 5)); [base.paste(fr[k], (0, j * h)) for j, k in enumerate((0, 13, 36, 66))]; blade = Gm[36].crop((100, 90, 230, 190)).resize((w, h), Image.NEAREST); base.paste(blade, (0, 4 * h)); base.paste((255, 90, 80), (0, 0, 90, 34))      # 칼만 크게 한 번 더 넣어 파란빛이 색 줄이기에서 빠지지 않게
        pal = base.quantize(128, method=Image.Quantize.MEDIANCUT); q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in fr]; p = os.path.join(OUT, out)
        q[0].save(p, save_all=True, append_images=q[1:], duration=ms, loop=0, optimize=True, disposal=1); print(out, fr[0].size, len(fr), "장", sum(ms) / 1000, "초", round(os.path.getsize(p) / 1e6, 2), "MB")


def sheet3():
    W, SH, GH, HD = 226, 210, 330, 28; rows = ((31, 34, 36, 39, 41, 43, 46, 53), (61, 64, 66, 69, 71, 73, 77, 87)); im = Image.new("RGB", (8 * (W + 5) + 5, 50 + 2 * (HD + SH + GH + 14)), (28, 30, 36)); d = ImageDraw.Draw(im); d.text((10, 8), "서리날개 레이피어 2타(위)·3타(아래) — 펼친 장면 (각각 위 = 옆, 아래 = 게임 시점)", font=F(24), fill=(255, 255, 255))
    for r, L in enumerate(rows):
        for c, i in enumerate(L):
            k = IDX.index(i); n, u, ph = name(i); x, y = 5 + c * (W + 5), 48 + r * (HD + SH + GH + 14); d.text((x + 4, y + 2), f"{n}타 {u:.2f}초 {ph}", font=F(17), fill=(255, 120, 100) if i % 30 == 13 else (255, 235, 170))
            im.paste(S[k].resize((W, SH), Image.LANCZOS), (x, y + HD)); im.paste(Gm[k].crop((0, 42, 241, 394)).resize((W, GH), Image.LANCZOS), (x, y + HD + SH + 3))
    im.save(os.path.join(OUT, "2·3타_펼친그림.jpg"), quality=88); print("2·3타_펼친그림.jpg", im.size)


gif3(); sheet3()
