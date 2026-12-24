# 자세 목표 값 — 고칠 때는 이 파일만 고친다 (pose.py 가 읽어서 관절 각도로 푼다). 앞 = -Z, 오른쪽 = +X, 돌림 + = 왼쪽.
#   hip (좌우, 바닥에서 다리 관절까지 높이 — 똑바로 서면 2.19, 앞뒤) / pelvis·chest·head = (돌림, 앞으로 기움, 오른쪽으로 기움) 모두 바닥 기준
#   grip (어깨에서 쥔 곳까지 거리 — 최대 약 1.65, 위 각도, 왼쪽 각도) / bladeAim 칼끝 방향(위 각도, 왼쪽 각도) / elbow 팔꿈치가 향할 쪽
#   back 쥔 곳에서 손목이 있는 쪽 (날개 장식이 눕는 방향을 정함. 없으면 팔에 맞춰 자동)
#   rightFoot·leftFoot x·z 발 가운데, yaw 발끝 방향, pitch 뒤꿈치(-)·발끝(+) 들기, up 공중 높이, knee 무릎 방향
#   left hipHand = 골반 기준 왼 손목 자리(허리에 얹기), 또는 arm = 어깨 기준(거리, 위, 왼쪽)
REAR1 = dict(x=-.42, z=1.05, yaw=52, pitch=-14, knee=42)      # 준비·1타 내내 붙어 있는 뒷발(왼발)
REAR2 = dict(x=-.42, z=.9, yaw=50, pitch=-8, knee=40)      # 2타 내내 붙어 있는 뒷발(왼발)
REAR3 = dict(x=.42, z=1.1, yaw=-24, pitch=-14, knee=-16)     # 3타 내내 붙어 있는 뒷발(오른발)
def waist(x=-1.49, y=.17, z=-.02, ex=-1, ey=0, ez=.45): return dict(hipHand=(x, y, z), elbow=(ex, ey, ez), wrist=(0, 0, 0))

POSES = {
    "준비": dict(hip=(0, 1.86, -.28), pelvis=(38, -2, 2), chest=(52, -5, -3), head=(8, 0, 2),
        rightFoot=dict(x=.35, z=-1.3, yaw=4), leftFoot=REAR1,
        grip=(1.42, -36, 0), bladeAim=(27, 6), elbow=(.6, -1, .3), left=waist()),
    "1타당김": dict(hip=(.05, 1.62, .35), pelvis=(26, -2, -5), chest=(4, -4, 8), head=(4, 2, -2),
        rightFoot=dict(x=.35, z=-1.3, yaw=4, pitch=18), leftFoot=REAR1,
        grip=(1.1, -45, -10), bladeAim=(7, 6), elbow=(.5, -.1, 1), left=waist(x=-1.44, y=.61, z=.1, ey=-.3, ez=.7)),
    "1타찌름": dict(hip=(.02, 1.62, -.62), pelvis=(46, 3, 3), chest=(66, 4, -5), head=(12, 2, 4),
        rightFoot=dict(x=.35, z=-1.75, yaw=0), leftFoot=dict(REAR1, pitch=-26),
        grip=(1.55, 2, -8), bladeAim=(9, 5), back=(1, .2, 0), elbow=(.6, -1, 0), left=waist()),
    "2타당김": dict(hip=(-.05, 2.02, .68), pelvis=(26, -4, -4), chest=(16, -10, 6), head=(4, -3, -2),
        rightFoot=dict(x=.3, z=.1, yaw=4, pitch=-28, up=.05), leftFoot=REAR2,
        grip=(1.25, 36, -16), bladeAim=(62, 10), elbow=(1, -.6, .2), left=waist(x=-1.47, y=.5, z=-.05, ey=-.1, ez=.6)),
    "2타찌름": dict(hip=(0, 1.82, -.6), pelvis=(38, 5, 4), chest=(52, 9, -8), head=(12, 5, 5),
        rightFoot=dict(x=.32, z=-1.6, yaw=0), leftFoot=dict(REAR2, pitch=-20),
        grip=(1.62, 38, -20), bladeAim=(1, 4), back=(1, -.5, 0), elbow=(1, -.2, 0), left=waist(y=.13, z=.1)),
    "3타당김": dict(hip=(.05, 1.6, .62), pelvis=(-4, 10, 4), chest=(-20, 16, 5), head=(2, 4, 0),
        rightFoot=REAR3, leftFoot=dict(x=-.45, z=.05, yaw=4, pitch=-20, up=.4),
        grip=(1.05, -24, -28), bladeAim=(5, 4), elbow=(.35, .1, 1), left=waist(x=-1.45, y=.62, z=.35, ey=.1, ez=.3)),
    "3타찌름": dict(hip=(.02, 1.12, -1.0), pelvis=(-8, 14, -2), chest=(36, 30, -4), head=(6, 8, 3),
        rightFoot=dict(REAR3, pitch=-48), leftFoot=dict(x=-.42, z=-2.15, yaw=0),
        grip=(1.53, 12, -16), bladeAim=(3, 2), back=(1, -.35, 0), elbow=(1, -.4, 0),
        left=dict(arm=(1.5, -8, 160), elbow=(-1, .3, 0), wrist=(-20, 0, 0))),
}
