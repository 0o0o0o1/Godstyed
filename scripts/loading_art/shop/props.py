# 거리에 까는 것 (scene.py 가 불러 씀): 차선·건널목·균열, 신호등·가로등, 폐차, 잔해, 풀, 전선. 거의 다 게임에 깔린 우리 원본.
rg = random.Random(7)
RD1, RD2, RP = kit(r"roaddmg\RoadDamage_Kit1.fbx"), kit(r"roaddmg\RoadDamage_Kit2.fbx"), kit(r"roadpaint\RoadPaint_Kit6.fbx"); NG, WR, SF = kit(r"nature\Nature_Kit10.fbx"), kit(r"wallrubble\WallRubble_Kit12.fbx"), kit(r"furniture\StreetFurniture_Kit9.fbx")
m1 = wet_ground("k_rd1", tx("rd1_c"), tx("rd1_n"), (0.42, 0.42, 0.44), 0.7, PUD, alpha=True); m2 = wet_ground("k_rd2", tx("rd2_c"), tx("rd2_n"), (0.42, 0.42, 0.44), 0.7, PUD, alpha=True)
my = wet_ground("k_payel", tx("paint_c"), None, [c * 0.55 for c in rgb(226, 166, 52)], 0.55, PUD, alpha=True); mw = wet_ground("k_pawhite", tx("paint_c"), None, [c * 0.55 for c in rgb(214, 210, 200)], 0.55, PUD, alpha=True)
mids = [n for n in RP if "Mid" in n]; cros = [n for n in RP if "Cross" in n]
for x, m in ((0, my), (-26.2, mw), (26.2, mw)):                                    # 큰길 차선
    y = 8.0
    while y < 520:
        place(RP[rg.choice(mids)], m, x, y + 6, 0.02, rg.choice((0, 180)), (1.15, 1, 1)); y += 11.9
x = 58.0
while x < 200:                                                                     # 옆길 가운데 줄
    place(RP[rg.choice(mids)], my, x + 6, -36, 0.02, rg.choice((90, 270)), (1.15, 1, 1)); x += 11.9
for i in range(11):                                                                # 건널목 둘 (큰길 건너기 · 가게에서 카메라 쪽으로)
    place(RP[rg.choice(cros)], mw, -23 + i * 4.6, -2.6, 0.022, rg.choice((0, 180)))
for i in range(11):
    place(RP[rg.choice(cros)], mw, 41.0, -13.2 - i * 4.6, 0.022, rg.choice((90, 270)))
for n, K, m, x, y, r, s in [("RD_Crack_D", RD2, m2, 20, -44, 20, 1.6), ("RD_Crack_A", RD2, m2, 29, -26, 70, 1.8), ("RD_Pothole_C", RD1, m1, 9, -27, 10, 1.3), ("RD_Crack_C", RD2, m2, 53, -34, 120, 1.9), ("RD_Pothole_B", RD1, m1, 60, -22, 0, 1.3),
                          ("RD_Crack_D", RD2, m2, 12, -52, 45, 1.6), ("RD_Crack_F", RD2, m2, 33, -47, 160, 1.8), ("RD_Crack_A", RD2, m2, 4, -14, 10, 2.0), ("RD_Debris_B", RD2, m2, 32, -15, 40, 1.4), ("RD_Debris_D", RD2, m2, 27, -20, 100, 1.2),
                          ("RD_Gravel_D", RD2, m2, 50, -15, 0, 1.2), ("RD_Manhole_C", RD1, m1, 17, -33, 0, 0.8), ("RD_Drain_B", RD2, m2, 50, -10.8, 0, 1.0), ("RD_Crack_D", RD2, m2, 8, 22, 0, 2.0), ("RD_Pothole_D", RD1, m1, -8, 34, 0, 1.6), ("RD_Crack_C", RD2, m2, 14, 46, 0, 2.2)]:
    place(K[n], m, x, y, 0.028, r, s)
# 신호등(처진 것): 모퉁이에서 큰길 위로 팔을 뻗음. 소화전.
k9 = material("k_k9", tex=tx("kit9_c"), nor=tx("kit9_n"), rough=0.45, metal=0.2)
iron = material("k_iron", tex=tx("rust_c"), rough=0.5, metal=0.3, tint=(0.30, 0.27, 0.26)); k9m = lambda t: k9 if t == "Kit" else iron
group(SF, "Signal_Droop", k9m, 29.6, -8.4, HZ, 2, (-1, 1, 1)); group(SF, "Hydrant", k9m, 85.5, -7.0, HZ, 200)
# 가로등 (팔은 차도 쪽)
for x, y, sp, le in [(30.4, 44, 180, 2), (-30.4, 38, 0, 3), (30.4, 98, 180, -7), (-30.4, 104, 0, 0), (30.4, 158, 180, 3), (-30.4, 172, 0, -5), (30.4, 224, 180, 0), (-30.4, 236, 0, 0), (62.5, -6.2, 270, 2)]:
    lamp(x, y, sp, le)
# 폐차
for a in [("Sedan", "Crash", "Blue", -5.0, 26.0, 62), ("Van", "Rust", "Beige", 9.0, 74.0, 96), ("Sedan", "Front", "Red", 74.0, -16.0, 97, 0.0, (0, 0), 0.5), ("Sedan", "Rear", "White", -17, 78, 20), ("Pickup", "Rust", "Gray", -9, 128, 80), ("Hatch", "Side", "Green", 17, 122, 30),
          ("Van", "Crash", "White", -14, 186, 110), ("Sedan", "Rust", "Red", 12, 176, 80)]:
    wreck(*a)
# 잔해: 무너진 모퉁이 밑, 건물 밑
wr = material("k_wr", tex=tx("wr_c"), nor=tx("wr_n"), rough=0.7, tint=(0.62, 0.61, 0.60))
for n, x, y, z, r, s in [("WR_Heap_M", 33.2, 5.0, HZ, 92, 1.0), ("WR_Heap_S", 31.6, -3.6, HZ, 80, 0.7), ("WR_Scat_B", 86.8, -4.6, HZ, 60, 0.7), ("WR_Scat_A", 26.0, -4.0, 0, 30, 0.9), ("WR_Heap_L", 33, 66, HZ, 90, 1.4), ("WR_Heap_L", -31.0, 86, HZ, 90, 1.0), ("WR_Heap_M", -31.4, 70, HZ, 90, 1.1),
                         ("WR_Heap_M", 32, 150, HZ, 0, 1.8), ("WR_Scat_A", -20, 60, 0, 100, 1.2)]:
    place(WR[n], wr, x, y, z, r, s)
# 풀·어린 나무: 연석 밑, 벽 밑, 보도 틈
gr = [material("k_grass%d" % i, srgb(h), rough=0.5) for i, h in enumerate(("5f6234", "6d6a3c", "47552e"))]; GN = ["RG_Line_A", "RG_Line_B", "RG_Patch_A", "RG_Tuft_A", "RG_Tuft_C", "RG_Tuft_B"]
for i in range(420):
    q = rg.random(); k = rg.choice(GN); s = rg.uniform(0.7, 1.7); r = rg.uniform(0, 360)
    if q < 0.45:
        sd = rg.choice((-1, 1)); y = rg.uniform(-6, 190); x, z = (sd * (26.7 + rg.uniform(-0.7, .1)), 0) if rg.random() < 0.55 else (sd * rg.uniform(34.2, 35.6), HZ)
    elif q < 0.80:
        x = rg.uniform(28, 140); y, z = (-9.3 + rg.uniform(-0.5, 0.1), 0) if rg.random() < 0.6 else (rg.uniform(-1.3, -0.4), HZ)
        if OPEN[0] - 1 < x < OPEN[1] + 1 and (z or rg.random() < 0.75):
            continue
    else:
        x, y, z = rg.uniform(28.6, 100), rg.uniform(-8.6, -1), HZ; s *= 0.55
        if OPEN[0] - 1 < x < OPEN[1] + 1:
            continue
    place(NG[k], rg.choice(gr), x, y, z, r, s)
bark = material("k_bark", srgb("4b3d31"), rough=0.8)
for pre, x, y, z, r, s in [("Sap_B", 31.4, 26, HZ, 40, 1.9), ("Sap_D", -31.2, 58, HZ, 0, 2.4), ("Sap_B", -31.4, 128, HZ, 200, 2.6), ("Sap_A", 86.5, -2.2, HZ, 0, 1.6), ("Sap_B", 31.6, 132, HZ, 100, 2.4)]:
    group(NG, pre, lambda t: bark if t in ("Bark", "Chunks") else MT["leaf"] if t == "Leaves" else gr[0], x, y, z, r, s)
# 전선: 건물 사이를 가로지름
wg = Geo(); W_M = MT["wire"]
for a, b, sg_, r_ in [((36, 16, 37), (-36, 30, 41), 6.0, .10), ((36, 18, 36), (-36, 32, 38), 7.5, .08), ((36, 70, 58), (-36, 62, 39), 6, .11), ((36, 118, 38), (-36, 130, 58), 7, .12), ((36, 121, 36), (-36, 133, 55), 9, .10), ((36, 196, 60), (-36, 190, 40), 7, .15), ((62.5, -6.4, 19.6), (36.4, -0.6, 17.6), 2.4, .06), ((62.5, -6.4, 19.6), (118, -0.6, 24), 5, .06)]:
    wg.cable(W_M, a, b, sg_, r_)
wg.flush("wires", Matrix.Identity(4), "Props")
# 길 끝 먼 건물들의 실루엣 (안개 속)
fg = Geo(); fr_ = random.Random(21); sm = MT["slab"]; x = -330.0
while x < 330:
    w_ = fr_.uniform(28, 62); h_ = fr_.uniform(38, 92) * (0.42 if -75 < x < 55 else 1.1); y_ = fr_.uniform(640, 860); fg.box(sm, (x, y_, 0), (x + w_, y_ + 40, h_), 20)
    for _ in range(fr_.randint(1, 3)):                                              # 옥상 층계·물탱크·안테나, 군데군데 무너진 위층
        a_ = x + fr_.uniform(0, w_ * 0.7); fg.box(sm, (a_, y_, h_), (a_ + fr_.uniform(5, 14), y_ + 20, h_ + fr_.uniform(4, 16)), 20)
    if fr_.random() < 0.5:
        a_ = x + fr_.uniform(4, w_ - 4); fg.cyl(MT["wire"], (a_, y_, h_), (a_ + 1, y_, h_ + fr_.uniform(18, 34)), 0.35, 5)
    x += w_ + fr_.uniform(-4, 16)
fg.flush("far", Matrix.Identity(4), "Street")
