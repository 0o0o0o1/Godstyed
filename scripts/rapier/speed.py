# 부위마다 빠르기를 그려 출발·멈춤이 어긋나는지, 중간에 덜컥거리는지 본다.   python scripts/rapier/speed.py → exports/anim_ref/rapier/빠르기.png  (빨간 선 = 맞는 순간)
from motion import *
from PIL import Image, ImageDraw, ImageFont
N = 240; fr = [(i / N, *pose_at(i / N)) for i in range(int(END * N) + 1)]; F = [fk(s) for _, s, _ in fr]; tm = np.array([f[0] + .5 / N for f in fr[1:]]) - 1 / N; W = "HumanoidRootPart"
pos = lambda f: np.linalg.norm(np.diff(np.array([f(P, R) for P, R in F]), axis=0), axis=1) * N
rot = lambda n, p: np.array([ang2(a[1][p].T @ a[1][n], b[1][p].T @ b[1][n]) for a, b in zip(F, F[1:])]) * N
ROWS = [("자리 (스터드/초)", {"앞발": pos(lambda P, R: P["RightFoot"]), "골반": pos(lambda P, R: P["LowerTorso"]), "오른어깨": pos(lambda P, R: P["RightUpperArm"]), "손": pos(lambda P, R: P["RightHand"]), "칼끝": pos(lambda P, R: tipof(P, R)[1])}),
        ("몸 돌기 (도/초)", {"골반": rot("LowerTorso", W), "가슴": rot("UpperTorso", W), "머리": rot("Head", W), "칼·손": rot("RightHand", W)}),
        ("관절 (도/초)", {"어깨": rot("RightUpperArm", "UpperTorso"), "팔꿈치": rot("RightLowerArm", "RightUpperArm"), "손목": rot("RightHand", "RightLowerArm"), "왼어깨": rot("LeftUpperArm", "UpperTorso"), "왼무릎": rot("LeftLowerLeg", "LeftUpperLeg"), "오른무릎": rot("RightLowerLeg", "RightUpperLeg")})]
C = [(214, 90, 60), (50, 130, 200), (60, 160, 90), (150, 90, 190), (220, 160, 40), (90, 90, 90)]; w, h, x0 = 1100, 290, 60; im = Image.new("RGB", (w, h * 3), "white"); d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf", 15)
X = lambda t: x0 + (w - x0 - 130) * t / END
for r, (t, S) in enumerate(ROWS):
    m = max(v.max() for v in S.values()); Y = lambda v: h * r + h - 28 - (h - 50) * v / m
    for k in range(15): d.line((X(k * .05), Y(0), X(k * .05), Y(m)), fill=(225, 225, 225)); d.text((X(k * .05) - 14, Y(0) + 4), f"{k * .05:.2f}", fill=(90, 90, 90), font=f)
    d.line((X(HIT), Y(0), X(HIT), Y(m)), fill=(255, 0, 0), width=2); d.text((x0, h * r + 2), f"{t}  최대 {m:.0f}", fill=(0, 0, 0), font=f)
    for c, (n, v) in zip(C, S.items()): d.line([(X(a), Y(b)) for a, b in zip(tm, v)], fill=c, width=3)
    for i, (c, n) in enumerate(zip(C, S)): d.text((w - 120, h * r + 24 + i * 22), "● " + n, fill=c, font=f)
im.save(os.path.join(ROOT, "exports", "anim_ref", "rapier", "빠르기.png"))
