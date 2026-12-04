# The Shutterback 등장 포효 (보스 등장 연출 ④ 히어로 샷) → exports/anims/ShutterbackRoar.rbxmx
# 실행: python scripts/shutterback_roar_anim.py          (rbxmx 생성)
#       python scripts/shutterback_roar_anim.py --lua    (Studio 미리보기용 Lua 표 출력)
# 리그: 왼팔이 거대한 너클 팔(비대칭). 축: +X = 몸 뒤로 젖힘 / 팔 앞으로 들기, 왼팔 바깥 = -Z, 오른팔 바깥 = +Z.
# 흐름: 0~0.40 웅크림(힘 모음) → 0.58 "Roar" 젖히며 두 팔 벌림 → 1.70까지 떨며 더 젖힘 → 2.25 숨 고르며 숙임 → 2.70 쉬는 자세
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import anim_kit

Z = (0, 0, 0)

# 1) 웅크림: 상체를 말고 고개 숙임, 팔을 몸 쪽으로 당기며 팔꿈치 굽힘, 무릎 굽힘
CROUCH = {"LowerTorso": ((0, -0.55, -0.2), Z), "UpperTorso": (Z, (-20, 0, 0)), "Head": (Z, (-12, 0, 0)),
          "LeftUpperArm": (Z, (25, 0, 8)), "LeftLowerArm": (Z, (45, 0, 0)), "LeftHand": (Z, (10, 0, 0)),
          "RightUpperArm": (Z, (20, 0, -8)), "RightLowerArm": (Z, (50, 0, 0)), "RightHand": (Z, (10, 0, 0)),
          "LeftUpperLeg": (Z, (28, 0, 0)), "LeftLowerLeg": (Z, (-40, 0, 0)), "LeftFoot": (Z, (8, 0, 0)),
          "RightUpperLeg": (Z, (22, 0, 0)), "RightLowerLeg": (Z, (-36, 0, 0)), "RightFoot": (Z, (10, 0, 0))}


# 2) 포효: 가슴(코어)을 내밀며 뒤로 젖히고 하늘을 봄, 두 팔을 옆·위로 벌림, 다리는 벌려 버팀
def roar(back, head, spread, lift):
    return {"LowerTorso": ((0, 0.15, 0.15), (-4, 0, 0)), "UpperTorso": (Z, (back, 0, 0)), "Head": (Z, (head, 0, 0)),
            "LeftUpperArm": (Z, (lift, 0, -spread)), "LeftLowerArm": (Z, (25, 0, 0)), "LeftHand": (Z, (-10, 0, 0)),
            "RightUpperArm": (Z, (lift, 0, spread - 5)), "RightLowerArm": (Z, (30, 0, 0)), "RightHand": (Z, (-10, 0, 0)),
            "LeftUpperLeg": (Z, (4, 0, -6)), "LeftLowerLeg": (Z, (-8, 0, 0)), "LeftFoot": (Z, (4, 0, 6)),
            "RightUpperLeg": (Z, (4, 0, 6)), "RightLowerLeg": (Z, (-8, 0, 0)), "RightFoot": (Z, (4, 0, -6))}


ROAR = roar(20, 28, 60, 25)        # 터지는 순간 (조금 넘침)
ROAR_HOLD = roar(17, 24, 55, 22)   # 받쳐 듦
ROAR_PEAK = roar(24, 32, 62, 28)   # 끝으로 갈수록 더 젖힘


def tremble(base, i):
    # 울부짖는 동안 상체·머리·팔이 잘게 떨림 (몸 전체가 아니라 위쪽만)
    s = 1 if i % 2 == 0 else -1
    p = dict(base)
    for part, dx, dz in (("UpperTorso", 1.5, 1.0), ("Head", 2.5, 1.5), ("LeftUpperArm", 2.0, 2.0), ("RightUpperArm", 2.0, -2.0)):
        (pos, (x, y, z)) = p[part]
        p[part] = (pos, (x + s * dx, y, z + s * dz))
    return p


def lerp_pose(a, b, k):
    out = {}
    for part in set(a) | set(b):
        pa, ra = a.get(part, (Z, Z))
        pb, rb = b.get(part, (Z, Z))
        out[part] = (tuple(pa[i] + (pb[i] - pa[i]) * k for i in range(3)), tuple(ra[i] + (rb[i] - ra[i]) * k for i in range(3)))
    return out


# 3) 숨 고르기: 상체를 앞으로 떨구고 팔을 내림, 살짝 웅크림
EXHALE = {"LowerTorso": ((0, -0.25, -0.1), Z), "UpperTorso": (Z, (-10, 0, 0)), "Head": (Z, (4, 0, 0)),
          "LeftUpperArm": (Z, (12, 0, -10)), "LeftLowerArm": (Z, (20, 0, 0)),
          "RightUpperArm": (Z, (10, 0, 10)), "RightLowerArm": (Z, (25, 0, 0)),
          "LeftUpperLeg": (Z, (12, 0, 0)), "LeftLowerLeg": (Z, (-18, 0, 0)), "LeftFoot": (Z, (6, 0, 0)),
          "RightUpperLeg": (Z, (10, 0, 0)), "RightLowerLeg": (Z, (-16, 0, 0)), "RightFoot": (Z, (6, 0, 0))}

# (시간, 포즈, EasingStyle, EasingDirection, 마커)  Linear 0, Constant 1, Cubic 3 / In 0, Out 1, InOut 2
KEYS = [(0.00, {}, 3, 2, None),
        (0.40, CROUCH, 3, 0, None),          # 웅크림 → 터짐은 가속(In)
        (0.58, ROAR, 3, 1, "Roar"),          # 터짐: 빠르게 도달 후 감속(Out)
        (0.75, ROAR_HOLD, 3, 2, None)]
t, n = 0.75, 0
while t < 1.62:
    t = round(t + 0.09, 2)
    n += 1
    k = min(1, (t - 0.75) / (1.70 - 0.75))
    KEYS.append((t, tremble(lerp_pose(ROAR_HOLD, ROAR_PEAK, k), n), 0, 0, None))
KEYS += [(1.75, ROAR_PEAK, 3, 2, "RoarEnd"),
         (2.25, EXHALE, 3, 2, None),
         (2.70, {}, 3, 2, None)]


def lua_dump():
    def v(t3):
        return "{%s}" % ",".join("%g" % x for x in t3)
    lines = ["return {"]
    for t, poses, style, direc, marker in KEYS:
        parts = ",".join('["%s"]={%s,%s}' % (p, v(pr[0]), v(pr[1])) for p, pr in sorted(poses.items()))
        lines.append('{t=%g,s=%d,d=%d,m=%s,p={%s}},' % (t, style, direc, '"%s"' % marker if marker else "nil", parts))
    lines.append("}")
    return "\n".join(lines)


if __name__ == "__main__":
    if "--lua" in sys.argv:
        print(lua_dump())
    else:
        d = os.path.join(os.path.dirname(__file__), "..", "exports", "anims")
        print("wrote", anim_kit.write("ShutterbackRoar", KEYS, os.path.join(d, "ShutterbackRoar.rbxmx")))
