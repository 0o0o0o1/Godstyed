# A안 거리에 까는 것 (thumb_a.py 가 불러 씀). 좌표 = 길 기준: x 는 가운데 줄에서 옆으로, y 는 앞으로 (카메라 y = -30, 사람 0, 보스 18)
rg = random.Random(7)
RD1, RD2 = kit(r"roaddmg\RoadDamage_Kit1.fbx"), kit(r"roaddmg\RoadDamage_Kit2.fbx")
PD, RP, NG, WR = kit(r"puddle\Puddle_Kit11.fbx"), kit(r"roadpaint\RoadPaint_Kit6.fbx"), kit(r"nature\Nature_Kit10.fbx"), kit(r"wallrubble\WallRubble_Kit12.fbx")
m1 = alpha_mat("k_rd1", t1("rd1_c"), t1("rd1_n"), 0.85, tint=(0.85, 0.83, 0.86)); m2 = alpha_mat("k_rd2", t1("rd2_c"), t1("rd2_n"), 0.85, tint=(0.85, 0.83, 0.86))
mp = alpha_mat("k_pud", t1("pud_c"), t1("pud_n"), 0.05, rtex=t1("pud_r"), spec=0.9)
my = alpha_mat("k_payel", t1("paint_c"), rough=0.7, tint=rgb(232, 176, 60)); mw = alpha_mat("k_pawhite", t1("paint_c"), rough=0.7, tint=rgb(225, 220, 205))
mr = material("k_wr", tex=t1("wr_c"), nor=t1("wr_n"), rough=0.9); gr = [material("k_grass%d" % i, srgb(h), rough=0.7) for i, h in enumerate(("7c7a40", "8f8550", "5f6a38"))]

# 차선: 노란 가운데 실선, 흰 가장자리 실선 (닳은 판 원본)
mids = [n for n in RP if "Mid" in n] or [n for n in RP if "EndS" in n]
for x, m in ((0, my), (-26.55, mw), (26.55, mw)):
    y = -38.0
    while y < 420:
        if not (x < 0 and CROSS[0] - 6 < y < CROSS[1]):
            place(RP[rg.choice(mids)], m, x, y + 6, 0.025, rg.choice((0, 180)), (1.15, 1, 1))
        y += 11.9
# 균열·포트홀·맨홀
for n, K, m, x, y, r, s in [("RD_Crack_D", RD2, m2, -4, -13, 20, 1.5), ("RD_Crack_A", RD2, m2, 6, -8, 70, 1.6), ("RD_Pothole_C", RD1, m1, -15, -6, 10, 1.2), ("RD_Crack_C", RD2, m2, -11, 6, 120, 1.7),
                          ("RD_Pothole_B", RD1, m1, 3, 4, 0, 1.3), ("RD_Crack_D", RD2, m2, 5, 13, 45, 1.8), ("RD_Crack_F", RD2, m2, 14, 12, 160, 1.8), ("RD_Crack_A", RD2, m2, 11, 20, 10, 2.0),
                          ("RD_Debris_B", RD2, m2, 13, 9, 40, 1.4), ("RD_Debris_D", RD2, m2, 2, 14, 100, 1.4), ("RD_Gravel_D", RD2, m2, -3, 9, 0, 1.4), ("RD_Manhole_C", RD1, m1, 11, -7, 0, 0.8),
                          ("RD_Gravel_B", RD2, m2, -9, -9, 30, 1.2), ("RD_Debris_A", RD2, m2, 8, -15, 0, 1.0), ("RD_Pothole_D", RD1, m1, -6, 28, 0, 1.6), ("RD_Drain_B", RD2, m2, 24.5, 6, 90, 1.0)]:
    if n in K:
        place(K[n], m, x, y, 0.03, r, s)
# 웅덩이 (상가 맵은 3배 크기로 깖)
for n, x, y, r, s in [("PD_Large_A", 5.5, -9.5, 14, 1.9), ("PD_Mid_B", -4.0, -4.5, 60, 1.5), ("PD_Mid_A", -15, -13, 20, 1.3), ("PD_Rut_A", 9, 4.5, 4, 2.0), ("PD_Gutter_B", 24.4, 30, 90, 2.4), ("PD_Large_A", -14, 24, 170, 2.6),
                      ("PD_Mid_A", 0, 34, 0, 2.6), ("PD_Small_A", 16, -6, 0, 1.4)]:
    place(PD[n], mp, x, y, 0.045, r, (s, s, 1))
# 폐차: 가장자리와 먼 안개 속에만 (사람·칼 뒤는 비움)
for a in [("Hatch", "Side", "Yellow", -27.0, 20.0, 82), ("Sedan", "Crash", "Red", 25.0, 24.0, 118), ("Van", "Rust", "Beige", 21.5, 64.0, 96), ("Pickup", "Front", "Blue", -46, 84, 24),
          ("Sedan", "Rear", "White", -6, 96, 60), ("Hatch", "Rust", "Green", 12, 118, 20), ("Van", "Crash", "White", -18, 170, 110), ("Pickup", "Rust", "Gray", 8, 176, 80), ("Sedan", "Rust", "Blue", -70, 112, 10)]:
    wreck(*a)
# 가로등
for x, y, sd, le, sp in [(-29.8, 46, -1, 4, 4), (29.8, 40, 1, 0, 0), (29.8, 98, 1, -9, 6), (-29.8, 172, -1, 0, 0), (29.8, 156, 1, 3, 0), (-29.8, 226, -1, -6, 0), (29.8, 220, 1, 0, 0)]:
    lamp(x, y, sd, le, sp)
# 건물 밑 잔해, 보스 발밑 부서진 길
for n, x, y, z, r, s in [("WR_Heap_L", 33, 58, 1, 90, 1.5), ("WR_Heap_M", 32, 76, 1, 60, 1.6), ("WR_Heap_L", -33, 40, 1, 80, 1.3), ("WR_Heap_M", -32, 172, 1, 0, 2.0), ("WR_Scat_A", 14.5, 13.5, 0, 30, 1.0), ("WR_Scat_B", 3.5, 15.5, 0, 200, 1.0),
                         ("WR_Heap_S", 17.5, 18, 0, 80, 1.0), ("WR_Scat_B", 9, 8, 0, 100, 0.8), ("WR_Scat_A", -19, 4, 0, 10, 0.8)]:
    place(WR[n], mr, x, y, z, r, s)
# 풀: 연석 밑·갈라진 틈·앞쪽 구석
for i in range(300):
    sd = rg.choice((-1, 1)); y = rg.uniform(-26, 150)
    if sd < 0 and CROSS[0] < y < CROSS[1]:
        continue
    k = rg.choice(["RG_Line_A", "RG_Line_B", "RG_Patch_A", "RG_Tuft_A", "RG_Tuft_C", "RG_Tuft_B"])
    x, z = (sd * (26.6 + rg.uniform(-0.8, .2)), 0) if rg.random() < 0.6 else (sd * rg.uniform(33, 36), 0.98)
    place(NG[k], rg.choice(gr), x, y, z, rg.uniform(0, 360), rg.uniform(0.9, 1.9))
for k, x, y, s in [("RG_Tuft_A", -13.4, -17.5, 0.8), ("RG_Tuft_C", -12.2, -16.6, 0.7), ("RG_Patch_A", 13.2, -14, 0.8), ("RG_Tuft_C", 12.2, -13.2, 0.75), ("RG_Dand_A", -3.2, -12.6, 0.6), ("RG_Tuft_B", 4.6, 5.2, 1), ("RG_Line_A", -5, 7, 1)]:
    place(NG[k], rg.choice(gr), x, y, 0, rg.uniform(0, 360), s)
