"""Town2 외관 기획 지도: 표면 지도 위에 채울 구역을 번호로 그림 (map_grid_view.py 가 만든 exports/map_scan/표면.png 필요)."""
from PIL import Image, ImageDraw, ImageFont
S, K, X0, Z0 = 8, 6, -900, -2180
base = Image.open('exports/map_scan/표면.png').convert('RGB')
base = Image.eval(base, lambda v: int(v * 0.72))
P = lambda x, z: ((x - X0) / S * K, (z - Z0) / S * K)
# 번호, 이름, x0, z0, x1, z1, 색
RED, YEL, BLU, GRN = (235, 80, 70), (240, 190, 60), (90, 170, 240), (110, 200, 110)
Z = [(1, '군 대피소', 60, -1104, 400, -790, RED), (2, '백화점 주차장·하역장', -400, -1104, -50, -790, RED), (3, '추모 앞마당', -130, -1872, 100, -1670, RED),
     (4, '모퉁이 주유소', -140, -1404, -46, -1214, RED), (5, '상가 뒷골목', 70, -1404, 404, -1366, RED), (6, '로터리 기념탑', -40, -1200, 40, -1120, RED),
     (7, '남쪽 봉쇄선', -900, -800, 900, -780, BLU), (8, '무너진 터널 (서)', -900, -1200, -850, -1120, BLU), (8, '무너진 터널 (동)', 860, -1200, 900, -1120, BLU),
     (9, '압수차 보관소', -900, -1010, -800, -790, YEL), (10, '공사장 넓히기', -900, -1560, -770, -1215, YEL), (11, '병원·시청 뒷마당', -480, -1872, -135, -1800, YEL), (11, '', 105, -1872, 430, -1790, YEL),
     (12, '무선 철탑 기지', 380, -2040, 780, -1905, GRN), (13, '폐 놀이공원', -900, -2175, -560, -1945, GRN), (14, '절벽 산책로·마른 숲', 70, -2040, 375, -1905, GRN)]
im = base.copy(); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
F = lambda s: ImageFont.truetype('malgunbd.ttf', s)
for n, t, a, b, c, e, col in Z:
    d.rectangle([P(a, b), P(c, e)], fill=col + (95,), outline=col + (255,), width=4)
im = Image.alpha_composite(im.convert('RGBA'), ov); d = ImageDraw.Draw(im)
for n, t, a, b, c, e, col in Z:
    x, y = P((a + c) / 2, (b + e) / 2)
    x = min(max(x, 70), im.width - 80); y = min(max(y, 24), im.height - 26)
    d.ellipse([x - 17, y - 32, x + 17, y + 2], fill=col, outline=(0, 0, 0)); d.text((x, y - 15), str(n), font=F(20), fill=(0, 0, 0), anchor='mm')
    if t: d.text((x, y + 15), t, font=F(19), fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0))
for t, x, z in [('병원', -310, -1680), ('시청', 230, -1670), ('사무실', 560, -1665), ('주차 빌딩', 555, -1820), ('창고', -620, -1820), ('빌라', -190, -1995), ('전망대', 0, -1945), ('성당·묘지', -430, -2080), ('백화점', -320, -900), ('HT 탑', -146, -1010), ('PS 건물', 160, -915), ('마트', 636, -960), ('경찰서', -650, -890), ('작은 상가', -690, -1070), ('BK 건물', -270, -1300), ('상가 4채', 226, -1300), ('소방서', 580, -1300), ('카페', 730, -1310), ('보스 옥상', -660, -1440), ('CC 건물', -770, -1660)]:
    d.text(P(x, z), t, font=F(15), fill=(255, 235, 170), anchor='mm', stroke_width=2, stroke_fill=(40, 20, 10))
leg = Image.new('RGB', (im.width, im.height + 44), (20, 20, 22)); leg.paste(im.convert('RGB'), (0, 44)); d = ImageDraw.Draw(leg)
x = 12
for col, t in [(RED, '1단계: 가장 휑한 곳'), (BLU, '2단계: 맵 끝 막기'), (YEL, '3단계: 건물 뒤·옆'), (GRN, '4단계: 언덕 위')]:
    d.rectangle([x, 12, x + 22, 32], fill=col); d.text((x + 30, 22), t, font=F(18), fill=(255, 255, 255), anchor='lm'); x += 300
leg.save('exports/map_scan/기획지도.png'); print(leg.size)
