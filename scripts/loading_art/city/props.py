# 소품 (city.py 가 full 일 때 불러 씀). 전부 게임 원본 조각. x = 길 가운데에서 옆으로, y = 카메라 앞으로
rg = random.Random(24)
RD1, RD2 = kit(r"roaddmg\RoadDamage_Kit1.fbx"), kit(r"roaddmg\RoadDamage_Kit2.fbx")
PD, RP, NG, WR = kit(r"puddle\Puddle_Kit11.fbx"), kit(r"roadpaint\RoadPaint_Kit6.fbx"), kit(r"nature\Nature_Kit10.fbx"), kit(r"wallrubble\WallRubble_Kit12.fbx")
gt = (0.78, 0.80, 0.76)
m1 = alpha_mat("k_rd1", t1("rd1_c"), t1("rd1_n"), 0.8, tint=gt); m2 = alpha_mat("k_rd2", t1("rd2_c"), t1("rd2_n"), 0.8, tint=gt)
mp = alpha_mat("k_pud", t1("pud_c"), t1("pud_n"), 0.04, rtex=t1("pud_r"), spec=0.9)
my = alpha_mat("k_payel", t1("paint_c"), rough=0.7, tint=rgb(176, 150, 88)); mw = alpha_mat("k_pawhite", t1("paint_c"), rough=0.7, tint=rgb(178, 178, 166))
mr = grime("k_wr", t1("wr_c"), srgb("8d897e"), nor=t1("wr_n"), amount=0.5); GRS = [material("k_grass%d" % i, srgb(h), rough=0.7) for i, h in enumerate(("8a966c", "a09d6c", "74845b", "aca177"))]
for m in GRS:                               # 뒤에서 오는 빛이 비치는 풀
    nt = m.node_tree; b_ = bsdf(m); tr, mx = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader"); tr.inputs[0].default_value = b_.inputs["Base Color"].default_value; mx.inputs[0].default_value = 0.45
    o_ = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); nt.links.new(b_.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs[0])
UP = 0.5                                    # 보도 윗면


def free(x, y, r=0.0):
    return not any(a - r < y < b + r for a, b in CROSS)


# 차선
mids = [n for n in RP if "Mid" in n] or [n for n in RP if "EndS" in n]
for x, m in ((-0.6, my), (0.6, my), (-25.8, mw), (25.8, mw)):
    y = -20.0
    while y < 700:
        if free(x, y, 7):
            place(RP[rg.choice(mids)], m, x, y, 0.004, rg.choice((0, 180)), (1.1, 1, 1))
        y += 11.9
for x in (-13.4, 13.4):                     # 가운데 끊어진 흰 줄
    y = -8.0
    while y < 420:
        if free(x, y, 8):
            place(RP[rg.choice(mids)], mw, x, y, 0.004, rg.choice((0, 180)), (1.0, 0.85, 1))
        y += 25
# 균열·포트홀·맨홀·자갈
K = [n for n in RD2 if "Crack" in n]; PH = [n for n in RD1 if "Pothole" in n]; DB = [n for n in RD2 if "Debris" in n or "Gravel" in n]
for i in range(34):                         # 가까이는 안 깖 (낮은 눈높이에서는 도톰한 테두리가 줄처럼 보임)
    x, y = rg.uniform(-24, 24), 84 + (rg.random() ** 1.3) * 200
    place(RD2[rg.choice(K)], m2, x, y, 0.006 + 0.0001 * i, rg.uniform(0, 360), rg.uniform(1.2, 2.2))
for i in range(9):
    place(RD1[rg.choice(PH)], m1, rg.uniform(-22, 22), rg.uniform(90, 175), 0.011 + 0.0001 * i, rg.uniform(0, 360), rg.uniform(1.0, 1.8))
for i in range(26):
    place(RD2[rg.choice(DB)], m2, rg.uniform(-25, 25), rg.uniform(14, 200), 0.013 + 0.0001 * i, rg.uniform(0, 360), rg.uniform(1.0, 1.7))
# 웅덩이: 하늘빛을 받아 길을 갈라 줌
for n, x, y, r, s in [("PD_Large_A", 11.5, 27, 20, 2.0), ("PD_Mid_B", -4, 38, 70, 2.2), ("PD_Large_A", -13, 58, 165, 2.9), ("PD_Mid_A", 5, 72, 10, 2.8), ("PD_Rut_A", 16, 92, 3, 3.0), ("PD_Large_A", 2, 112, 40, 3.4),
                      ("PD_Gutter_B", -24.4, 84, 90, 2.4), ("PD_Mid_B", -17, 142, 0, 3.0), ("PD_Large_A", 10, 205, 90, 4.5), ("PD_Mid_A", -40, 206, 0, 4.0), ("PD_Gutter_B", 24.4, 60, 90, 2.4)]:
    place(PD[n], mp, x, y, 0.018, r, (s, s, 1))

# 버려진 차: 막힌 길. 가운데는 눈길이 지나가게 비움
CARS = [("Sedan", "Rust", "Blue", -18.5, 50, 97), ("Van", "Rust", "Beige", 19.0, 108, 85), ("Pickup", "Rust", "Gray", -17.5, 92, 266), ("Hatch", "Crash", "Green", 20.5, 70, 101), ("Sedan", "Rust", "White", -2.5, 136, 118),
        ("Van", "Crash", "Sky", -20.5, 128, 92), ("Sedan", "Crash", "Red", 18.0, 146, 262), ("Pickup", "Front", "Blue", 6.5, 166, 76), ("Hatch", "Rust", "White", -20, 162, 274), ("Sedan", "Rust", "White", -58, 198, 4), ("Van", "Rust", "White", 56, 216, 176),
        ("Sedan", "Rust", "Blue", -14, 268, 95), ("Pickup", "Rust", "Red", 17, 276, 88), ("Van", "Rust", "Beige", -18, 310, 98), ("Sedan", "Rust", "Red", 8, 322, 104), ("Hatch", "Rust", "Yellow", 20, 350, 92), ("Sedan", "Rust", "White", -7, 372, 262)]
for a in CARS:
    wreck(*a)
bus(-4, 208, 22)                             # 네거리에 비스듬히 선 버스

# 가로등·신호등
for x, y, sd, le, sp in [(-31, 70, -1, 11, 6), (31, 88, 1, 0, 0), (-31, 128, -1, 0, 0), (31, 146, 1, -8, 8), (-31, 262, -1, 0, 0), (31, 252, 1, 4, 0), (-31, 316, -1, -8, 0), (31, 312, 1, 0, 0), (-31, 372, -1, 0, 0), (31, 376, 1, 3, 0)]:
    j = lamp(x, y, sd, le, sp)
signal("Droop", -30.5, 170, 0, 1.15, UP); signal("", 30.5, 170, 180, 1.15, UP); signal("", -30.5, 242, 0, 1.15, UP)

# 잔해: 백화점 뚫린 벽 밑, 사무실 밑, 소방서 앞, 고가 끊긴 자리
for n, x, y, r, s in [("WR_Heap_L", DSX + 2.4, 300, -90, 2.2), ("WR_Heap_L", DSX + 2.4, 328, -90, 2.4), ("WR_Heap_M", DSX + 2.4, 276, -90, 2.0), ("WR_Heap_S", DSX + 20, 312, 10, 1.4), ("WR_Heap_L", 71.0, 140, 90, 1.8), ("WR_Heap_M", 71.0, 88, 90, 1.7),
                      ("WR_Heap_L", DSX - 24, 244.6, 180, 1.0), ("WR_Heap_M", DSX - 46, 244.6, 180, 1.2), ("WR_Heap_S", 56, 122, 40, 1.4)]:      # 원점 = 벽에 닿는 쪽
    place(WR[n], mr, x, y, UP, r, s)
for n, x, y, r, s in [("WR_Scat_A", -20, 104, 20, 1.3), ("WR_Scat_B", 13, 126, 80, 1.3), ("WR_Heap_S", 23.0, 92, 90, 1.0), ("WR_Heap_M", 24, 436, 70, 3.0), ("WR_Heap_S", -36, 434, 20, 4.0)]:
    place(WR[n], mr, x, y, 0, r, s)
# 버리고 간 짐
for k, parts, x, y, z, r in [("AB_Cart", ("Metal", "Soft"), 36, 58, UP, 35), ("AB_StrollerFallen", ("Metal", "Soft"), -34, 88, UP, 60), ("AB_Case", ("Metal",), 39.5, 63, UP, 200)]:
    for t in parts:
        place(kit(r"abandoned\Abandoned_Kit16.fbx")["%s_%s" % (k, t)], material("k_k16" + t, tex=t1("k16m_c" if t == "Metal" else "k16s_c"), rough=0.6 if t == "Metal" else 0.9, gain=0.55), x, y, z, r, 1.15)

# 풀·어린 나무
KS = ["RG_Line_A", "RG_Line_B", "RG_Patch_A", "RG_Tuft_A", "RG_Tuft_C", "RG_Tuft_B"]
def grass(x, y, z, s):
    s *= 0.40 + 0.60 * min(1, max(0, (y - 25) / 130))
    place(NG[rg.choice(KS)], rg.choice(GRS), x, y, z, rg.uniform(0, 360), s)
for i in range(900):                         # 연석 밑 줄
    sd = rg.choice((-1, 1)); y = 14 + (rg.random() ** 1.3) * 380
    if free(0, y):
        grass(sd * (26.6 + rg.uniform(-1.0, .2)), y, 0, rg.uniform(1.0, 2.3))
for c in range(52):                          # 보도·광장에 무더기로
    sd = rg.choice((-1, 1)); x0, y0 = sd * rg.uniform(33, 66), 24 + rg.random() ** 1.3 * 370
    for i in range(rg.randint(8, 22)):
        x, y = x0 + rg.gauss(0, 3.2), y0 + rg.gauss(0, 5)
        if free(x, y) and 29.5 < abs(x) < 68:
            grass(x, y, UP, rg.uniform(1.1, 2.6))
for c in range(16):                          # 갈라진 차도 틈
    x0, y0 = rg.uniform(-22, 22), 30 + rg.random() * 200
    for i in range(rg.randint(4, 10)):
        grass(x0 + rg.gauss(0, 1.6), y0 + rg.gauss(0, 2.6), 0, rg.uniform(0.8, 1.7))
for k, x, y, s in [("B", -38, 98, 2.3), ("B", 40, 118, 2.0), ("D", -36, 60, 2.0), ("A", 37, 72, 2.2), ("C", -45, 150, 2.4), ("B", 46, 160, 2.6), ("B", -44, 272, 3.0), ("D", 44, 330, 3.0), ("B", -48, 390, 3.4), ("A", -58, 118, 2.6), ("B", 52, 380, 3.2)]:
    sapling(k, x, y, UP, rg.uniform(0, 360), s)

# 새 떼 (멀리, 작게)
bg_ = Geo(); bm = CM["dark"][0]
for i in range(13):
    c = Vector((-40 + rg.gauss(0, 34), 560, 214 + rg.gauss(0, 13))); s = rg.uniform(1.6, 2.6); a = rg.uniform(-0.5, 0.5); f = rg.uniform(0.15, 0.75)
    d = Vector((math.cos(a), 0, math.sin(a))) * s; u = Vector((0, 0, f * s)); t = Vector((0, 0, 0.34 * s))
    bg_.quad(bm, [c, c + d * .5 + u, c + d * 1.15 + u * .55, c + d * .5 + u - t]); bg_.quad(bm, [c, c - d * .5 + u - t, c - d * 1.15 + u * .55, c - d * .5 + u]); bg_.quad(bm, [c + t * .3 - d * .16, c - t * .5, c + t * .3 + d * .16])
bg_.flush("birds", Matrix.Identity(4), "Fx")
