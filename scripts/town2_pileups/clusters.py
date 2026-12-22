# Town2 추돌 더미 자리표 (2026-12-22). 좌표는 Studio 기준. ang = 길 방향(0 = +X, 90 = +Z), L·W = 길이·폭 절반
# n 대수, core 처음 엇갈려 선 차, roll 뒤집힘, side 옆누움, climb 올라탐, burn 불탐, frm 들어오는 쪽 (+ 는 길 방향으로 달려옴), wall 옆 벽(True 면 난간 안쪽만)
# keep = 비워 둘 네모 [x0, x1, z0, z1] (트럭·사람 지나갈 자리)
C = [
    # 아래 거리 (y 0.6)
    dict(name="W1", x=-640, z=-1166, y=0.6, ang=0, L=62, W=26, n=20, core=4, roll=2, side=1, climb=3, burn=3, frm="+-", keep=[[-760, -520, -1148, -1128]]),
    dict(name="W2", x=-300, z=-1174, y=0.6, ang=0, L=34, W=17, n=6, core=2, roll=1, side=0, climb=1, burn=0, frm="+", keep=[]),
    dict(name="R1", x=-14, z=-1090, y=1.1, ang=-8, L=58, W=22, n=15, core=4, roll=2, side=1, climb=2, burn=2, frm="+s", keep=[[45, 130, -1175, -1060]]),
    dict(name="R2", x=-74, z=-1224, y=1.1, ang=-45, L=24, W=13, n=4, core=1, roll=1, side=0, climb=0, burn=0, frm="+", keep=[]),
    dict(name="N1", x=6, z=-1434, y=0.6, ang=0, L=48, W=18, n=13, core=3, roll=1, side=1, climb=2, burn=1, frm="+-s", keep=[]),
    dict(name="N2", x=-428, z=-1430, y=0.6, ang=60, L=32, W=15, n=7, core=2, roll=1, side=0, climb=1, burn=1, frm="+-", keep=[]),
    dict(name="N3", x=640, z=-1436, y=0.6, ang=0, L=30, W=15, n=5, core=1, roll=1, side=0, climb=1, burn=0, frm="-", keep=[]),
    dict(name="E1", x=440, z=-1010, y=0.6, ang=90, L=42, W=17, n=9, core=2, roll=1, side=1, climb=1, burn=1, frm="+-", keep=[]),
    dict(name="S1", x=-440, z=-985, y=0.6, ang=90, L=30, W=16, n=6, core=1, roll=1, side=0, climb=1, burn=0, frm="-", keep=[]),
    dict(name="A1", x=0, z=-980, y=0.6, ang=90, L=30, W=20, n=6, core=2, roll=0, side=1, climb=1, burn=0, frm="+", keep=[]),
    # L1 (y 24)
    dict(name="L1a", x=-250, z=-1536, y=24.6, ang=0, L=48, W=19, n=11, core=3, roll=1, side=0, climb=2, burn=1, frm="+-", keep=[]),
    dict(name="L1b", x=330, z=-1536, y=24.6, ang=0, L=56, W=19, n=14, core=3, roll=2, side=1, climb=2, burn=2, frm="+-", keep=[]),
    dict(name="L1c", x=640, z=-1536, y=24.6, ang=0, L=26, W=17, n=4, core=1, roll=1, side=0, climb=0, burn=0, frm="-", keep=[]),
    # L2 (y 104)
    dict(name="L2a", x=250, z=-2080, y=104.6, ang=0, L=60, W=16, n=14, core=3, roll=2, side=0, climb=3, burn=2, frm="+-", keep=[]),
    dict(name="L2b", x=620, z=-2080, y=104.6, ang=0, L=32, W=16, n=6, core=2, roll=0, side=1, climb=1, burn=0, frm="+", keep=[]),
    dict(name="L2c", x=20, z=-2080, y=104.6, ang=0, L=24, W=15, n=3, core=1, roll=1, side=0, climb=0, burn=0, frm="-", keep=[]),
    # 구불구불한 언덕길 (폭 21)
    dict(name="H1", x=-648, z=-1580, y=24.6, ang=45, L=22, W=10, n=3, core=1, roll=1, side=0, climb=0, burn=0, frm="-", keep=[]),
    dict(name="H2", x=-790, z=-1756, y=36, ang=0, L=30, W=8.5, n=3, core=1, roll=0, side=1, climb=0, burn=0, frm="+", keep=[], wall=True),
    dict(name="H3", x=-876, z=-1776, y=46.7, ang=90, L=20, W=9.5, n=3, core=1, roll=1, side=0, climb=1, burn=1, frm="+", keep=[], wall=True),
    dict(name="H4", x=-800, z=-1836, y=73.7, ang=0, L=26, W=8.5, n=2, core=1, roll=1, side=0, climb=0, burn=0, frm="-", keep=[], wall=True),
    dict(name="H5", x=-790, z=-1876, y=92, ang=0, L=24, W=8.5, n=3, core=1, roll=0, side=0, climb=1, burn=0, frm="-", keep=[], wall=True),
    dict(name="H6", x=-470, z=-1916, y=104.6, ang=0, L=42, W=8.5, n=6, core=2, roll=1, side=0, climb=1, burn=1, frm="+-", keep=[], wall=True),
    dict(name="H7", x=-313, z=-2000, y=104.6, ang=90, L=26, W=8.5, n=3, core=1, roll=0, side=1, climb=0, burn=0, frm="+", keep=[], wall=True),
    dict(name="H8", x=-205, z=-2080, y=104.6, ang=0, L=26, W=8.5, n=3, core=1, roll=1, side=0, climb=0, burn=0, frm="-", keep=[], wall=True),
    # 고가
    dict(name="O1", x=840, z=-1690, y=79, ang=90, L=56, W=17, n=13, core=3, roll=1, side=1, climb=2, burn=2, frm="+-", keep=[], wall=True),
    dict(name="O2", x=840, z=-1330, y=52, ang=90, L=34, W=17, n=6, core=2, roll=1, side=0, climb=1, burn=0, frm="+", keep=[], wall=True),
    dict(name="O3", x=840, z=-1060, y=40.5, ang=90, L=30, W=17, n=5, core=1, roll=1, side=0, climb=1, burn=0, frm="-", keep=[], wall=True),
    dict(name="O4", x=480, z=-1160, y=40.5, ang=0, L=48, W=17, n=11, core=3, roll=1, side=1, climb=2, burn=1, frm="+-", keep=[], wall=True),
    dict(name="O5", x=-330, z=-1536, y=68, ang=0, L=36, W=17, n=7, core=2, roll=1, side=0, climb=1, burn=0, frm="+", keep=[], wall=True),
    dict(name="O6", x=560, z=-1536, y=68, ang=0, L=46, W=17, n=10, core=2, roll=1, side=1, climb=2, burn=1, frm="+-", keep=[], wall=True),
    dict(name="O7", x=200, z=-1536, y=68, ang=0, L=28, W=17, n=4, core=1, roll=0, side=0, climb=1, burn=0, frm="-", keep=[], wall=True),
    # 주차장 길
    dict(name="P1", x=718, z=-1690, y=24.6, ang=90, L=26, W=14, n=3, core=1, roll=1, side=0, climb=0, burn=0, frm="+", keep=[]),
]
