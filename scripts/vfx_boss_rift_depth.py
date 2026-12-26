# 셔터 갑각 등장 "차원 균열"의 깊이 겹 (2026-12-26, 기획: docs/보스등장연출_개선_계획서.md 10절)
# 틈 속은 그림 한 장이라 평평해 보였음 → 틈 뒤로 이어지는 찢긴 벽 세 겹 + 맨 안쪽 불빛을 따로 그리고,
#   게임(Rift/Depth.lua)에서 카메라 눈 기준으로 겹마다 다르게 줄이고 밀어 진짜 뒤에 있는 것처럼 보이게 한다.
# 시트: 1024, 2x2 칸(512) = 같은 겹의 반복 4칸(이음매 없음). 칸 = 틈 판 전체 PW x PH 스터드 (vfx_boss_rift.py 와 같음)
#   Wall1~3  가운데가 뚫린 그을린 벽 (안쪽 끝만 달궈짐). 바깥은 앞 틈 윤곽 안에서 옅어져 틈 밖으로 안 나감
#   Far      맨 안쪽 불빛과 그 앞을 지나는 연기
# 먼저 vfx_boss_rift.py 로 RiftMask·RiftLoop·RiftOpen·RiftRimLoop·RiftRimOpen.png 를 구워 둘 것 (exports/vfx/boss_rift)
# 실행 (겹마다 따로, 동시에 돌려도 됨):
#   python scripts/vfx_boss_rift_depth.py wall1 | wall2 | wall3 | far
#   python scripts/vfx_boss_rift_depth.py rim      가장자리 그림(RiftRimOpen·Loop) 다듬기
#   python scripts/vfx_boss_rift_depth.py mock     카메라 자리 넷에서 겹친 모습 + 틈 밖으로 새는 양
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "exports", "vfx", "boss_rift")
PW, PH = 27.6, 31.8
C = 512
SX, SY = PW / C, PH / C
U, V = np.meshgrid((np.arange(C) + 0.5) * SX - PW / 2, PH / 2 - (np.arange(C) + 0.5) * SY)

# 겹: 틈 뒤 깊이(스터드), 앞 윤곽에서 안쪽으로 들어온 정도, 뜯김 크기, 불빛 세기, 벽 밝기  (깊이는 게임 Depth.lua 와 같아야 함)
WALLS = {
    "wall1": dict(depth=3.0, inset=0.75, jag=1.25, out=0.1, heat=0.8, lit=1.0, haze=0.0, seed=11),
    "wall2": dict(depth=8.0, inset=1.25, jag=1.6, out=0.5, heat=0.5, lit=0.8, haze=0.35, seed=23),
    "wall3": dict(depth=16.0, inset=1.7, jag=1.9, out=0.9, heat=0.3, lit=0.6, haze=0.8, seed=37),
}
FAR_DEPTH = 30.0
CLAMP_X, CLAMP_Y = 7.5, 11.0  # 눈이 옆·위로 벗어난 정도의 한계 (Depth.lua 와 같게)


def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def field(rng, su, sv):
    """부드러운 무작위 결, 결 크기 su x sv 스터드, 평균 0 표준편차 1"""
    f = ndi.gaussian_filter(rng.standard_normal((C, C)), (sv / SY, su / SX), mode="wrap")
    return (f - f.mean()) / f.std()


def fbm(rng, su, sv, octaves=5, gain=0.55):
    out, a = 0, 1.0
    for _ in range(octaves):
        out = out + a * field(rng, su, sv)
        a, su, sv = a * gain, su / 2, sv / 2
    return out / out.std()


def looped(a, b, phase):
    return np.cos(phase) * a + np.sin(phase) * b


def cells(rng, n):
    """각진 조각 경계까지의 거리 (스터드)"""
    p = np.stack([rng.uniform(-PW / 2, PW / 2, n), rng.uniform(-PH / 2, PH / 2, n)], 1)
    d = np.sqrt((U[..., None] - p[:, 0]) ** 2 + ((V[..., None] - p[:, 1]) * 0.7) ** 2)
    d.partition(1, axis=-1)
    return d[..., 1] - d[..., 0]


def inside_depth():
    """앞 틈 윤곽에서 안쪽으로 들어온 거리 (스터드, 밖은 음수)"""
    a = np.asarray(Image.open(os.path.join(OUT, "RiftMask.png")).convert("RGBA").resize((C, C), Image.LANCZOS))[..., 3] > 127
    d = ndi.distance_transform_edt(a, sampling=(SY, SX)) - ndi.distance_transform_edt(~a, sampling=(SY, SX))
    return d


def save_sheet(name, frames):
    sheet = np.zeros((C * 2, C * 2, 4))
    for i, f in enumerate(frames):
        r, c = divmod(i, 2)
        sheet[r * C:(r + 1) * C, c * C:(c + 1) * C] = f
    Image.fromarray((np.clip(sheet, 0, 1) * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))
    print("saved", name)


def wall(key):
    w = WALLS[key]
    rng = np.random.default_rng(w["seed"])
    e = inside_depth()
    soft = ndi.gaussian_filter(e, (0.7 / SY, 0.7 / SX))
    tear = fbm(rng, 2.0, 3.0, 6, 0.5)
    chip = cells(rng, 150)
    # 구멍 가장자리까지 (+ = 벽). 큰 뜯김 + 각진 조각
    q = w["inset"] - soft + w["jag"] * (0.42 * tear + 0.35 * (0.6 - np.minimum(chip, 1.4)))
    q = ndi.gaussian_filter(q, 1.0)
    # 구멍은 하나로: 벽 속 작은 구멍은 메우고, 구멍 가운데 떠 있는 벽 조각은 지움
    lab, n = ndi.label(q < 0)
    big = 1 + np.argmax(ndi.sum(q < 0, lab, range(1, n + 1)))
    q = np.where((q < 0) & (lab != big), 0.6, q)
    lab, n = ndi.label(q >= 0)
    edge = set(np.unique(np.r_[lab[0], lab[:, 0], lab[:, -1]])) - {0}
    q = np.where((q >= 0) & ~np.isin(lab, list(edge)), -0.6, q)
    q = ndi.distance_transform_edt(q >= 0, sampling=(SY, SX)) - ndi.distance_transform_edt(q < 0, sampling=(SY, SX))
    q = ndi.gaussian_filter(q, 1.2)
    gy, gx = np.gradient(q, SY, SX)
    floor = ss(V + PH / 2, 0.4, 5.0)  # 아래는 판 끝에서 잘리므로 어둠에 잠기게
    trim = ss(e, w["out"], w["out"] + 0.8) * floor
    solid = ss(q, -0.05, 0.08) * trim
    grain = fbm(rng, 0.5, 1.6, 5, 0.65)
    relief = np.clip(0.5 + 0.35 * (gx * 0.4 - gy * 0.6) * 0.25 + 0.27 * grain, 0, 1.6)  # 안쪽 불빛을 받는 결
    crack = np.exp(-(chip / 0.09) ** 2) * ss(fbm(rng, 3, 3, 2), 0.2, 1.0)
    ha, hb = fbm(rng, 2.6, 3.4, 3), fbm(rng, 2.6, 3.4, 3)
    frames = []
    for i in range(4):
        hot = ss(looped(ha, hb, i * np.pi / 2), -0.5, 0.9)
        near = np.exp(-np.maximum(q, 0) / 0.95)
        rgb = np.zeros((C, C, 3))
        rgb += (relief ** 1.3 * (0.42 + 0.9 * np.exp(-np.maximum(q, 0) / 1.8)) * w["lit"])[..., None] * np.array([0.36, 0.105, 0.08])
        rgb += w["haze"] * (0.6 + 0.4 * relief)[..., None] * np.array([0.17, 0.018, 0.03])  # 깊을수록 붉은 안개에 잠김
        rgb += (near ** 2.2 * hot * w["heat"])[..., None] * np.array([0.85, 0.2, 0.05])
        core = np.exp(-(np.maximum(q, 0) / 0.16) ** 2) * hot * w["heat"]
        rgb += core[..., None] * np.array([0.9, 0.55, 0.28])
        rgb += (crack * near * hot * w["heat"] * 0.8)[..., None] * np.array([0.9, 0.3, 0.08])
        # 구멍 쪽으로 번지는 열기 (아주 옅게)
        halo = np.where(q < 0, np.exp(np.minimum(q, 0) / 0.55), 0) * hot * w["heat"] * 0.3 * trim
        a = np.maximum(solid, halo)
        rgb = np.where((halo > solid)[..., None], np.array([0.8, 0.2, 0.06]), rgb)
        frames.append(np.dstack([rgb, a]))
    save_sheet("Rift" + key.capitalize(), frames)


def far():
    rng = np.random.default_rng(5)
    e = inside_depth()
    g = np.exp(-((U - 0.2) / 7.5) ** 2 - ((V + 1.0) / 13.0) ** 2)
    heart = np.exp(-((U - 0.4) / 2.6) ** 2 - ((V + 1.5) / 6.5) ** 2)
    wa, wb = field(rng, 3, 4), field(rng, 3, 4)
    na, nb = fbm(rng, 1.5, 3.6, 6, 0.62), fbm(rng, 1.5, 3.6, 6, 0.62)
    fade = ss(np.minimum(PW / 2 - abs(U), (PH / 2 - abs(V))), 0.3, 3.5)
    yy, xx = np.mgrid[0:C, 0:C]
    frames = []
    for i in range(4):
        ph = i * np.pi / 2
        w = looped(wa, wb, ph)
        n = ndi.map_coordinates(looped(na, nb, ph), [yy + w * 22, xx + w * 16], order=1, mode="wrap")
        smoke = ss(n, -0.9, 1.5) ** 1.5  # 불빛 앞을 지나는 검은 연기가 또렷하게
        lum = g * (0.13 + 0.62 * smoke) + heart * (0.1 + 1.0 * smoke)
        lum = 0.86 * (1 - np.exp(-lum / 0.8))  # 가운데가 노랗게 타지 않게
        rgb = np.dstack([np.clip(0.92 * lum, 0, 1), np.clip(0.07 * lum + 0.46 * lum ** 2.4, 0, 1), np.clip(0.11 * lum + 0.10 * lum ** 3, 0, 1)])
        frames.append(np.dstack([rgb, np.clip(g * 1.7, 0, 1) * fade * ss(e, 0.4, 2.2)]))
    save_sheet("RiftFar", frames)


def rim_fix():
    """가장자리 그림에서 틈 밖의 검은 그을음을 뺌: 밑에 깔린 바탕 시트에도 있어 두 번 겹치면 진해지고 판 끝이 잘려 보임"""
    for k in ("Loop", "Open"):
        full = np.asarray(Image.open(os.path.join(OUT, "Rift%s.png" % k)).convert("RGBA")) / 255.0
        path = os.path.join(OUT, "RiftRim%s.png" % k)
        raw = path.replace(".png", "_raw.png")
        if not os.path.exists(raw):
            os.replace(path, raw)
        rim = np.asarray(Image.open(raw).convert("RGBA")) / 255.0
        w = ss(full[..., 3], 0.85, 0.97)
        a = rim[..., 3] * (w + (1 - w) * np.clip(rim[..., :3].max(-1) / 0.4, 0, 1))
        Image.fromarray((np.dstack([rim[..., :3], a]) * 255 + 0.5).astype(np.uint8)).save(path)
        print("saved", os.path.basename(path))


def load(name, grid, i):
    s = Image.open(os.path.join(OUT, name + ".png")).convert("RGBA")
    c = s.width // grid
    r, k = divmod(i, grid)
    return np.asarray(s.crop((k * c, r * c, (k + 1) * c, (r + 1) * c)).resize((C, C), Image.BICUBIC)) / 255.0


def project(img, eye, depth):
    """눈 (x, y, 거리) 에서 본 깊이 depth 의 겹을 틈 판 위로"""
    ex, ey = CLAMP_X * np.tanh(eye[0] / CLAMP_X), CLAMP_Y * np.tanh(eye[1] / CLAMP_Y)
    k = eye[2] / (eye[2] + depth)
    x, y = (U - ex * (1 - k)) / k, (V - ey * (1 - k)) / k
    co = [(PH / 2 - y) / SY - 0.5, (x + PW / 2) / SX - 0.5]
    return np.dstack([ndi.map_coordinates(img[..., c], co, order=1, cval=0) for c in range(4)])


def over(bg, im, tint=1.0):
    a = im[..., 3:]
    return bg * (1 - a) + im[..., :3] * tint * a


def mock(i=0):
    eyes = {"BURST+0.3": (7, -8, 40), "RISE-": (5.4, -9, 34), "RISE+1": (-13.5, 6, 32), "HERO": (-22, -12, 34)}
    e = inside_depth()
    base, rim = load("RiftLoop", 4, i), load("RiftRimLoop", 4, i)
    row = [over(np.full((C, C, 3), 0.33), base)]
    for name, eye in eyes.items():
        img = over(np.full((C, C, 3), 0.33), base, 0.12)
        line = [name]
        for key, d in [("Far", FAR_DEPTH)] + [(k.capitalize(), WALLS[k]["depth"]) for k in ("wall3", "wall2", "wall1")]:
            p = project(load("Rift" + key, 2, i % 4), eye, d)
            leak = p[..., 3] * (e < -0.5)
            line.append("%s leak max %.2f area %.2f" % (key, leak.max(), leak.sum() * SX * SY))
            img = over(img, p)
        row.append(over(img, rim))
        print(" | ".join(line))
    out = Image.fromarray((np.clip(np.hstack(row), 0, 1) * 255).astype(np.uint8)).resize((5 * 400, int(400 * PH / PW)), Image.LANCZOS)
    out.save(os.path.join(OUT, "mock.png"))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd in WALLS:
        wall(cmd)
    elif cmd == "far":
        far()
    elif cmd == "rim":
        rim_fix()
    else:
        mock(*[int(x) for x in sys.argv[2:3]])
