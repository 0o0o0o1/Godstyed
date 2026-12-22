# 추락한 헬기 글자 가면 (Blender 에 PIL 이 없어서 따로: crashed_heli_build.py 의 bake 가 부름)
TEX = r"D:\god\exports\textures\heli"


def livery():                                                              # 글자 가면 (왼쪽·오른쪽), x -42~22, z 1~20. 빨강 = 흰 글자, 초록 = 노란 글자
    from PIL import Image, ImageDraw, ImageFont
    s = 40; F = lambda h: ImageFont.truetype(r"C:\Windows\Fonts\impact.ttf", int(h * s)); Z = lambda z: (20 - z) * s
    for side in ("L", "R"):
        im = Image.new("RGB", (64 * s, 19 * s)); d = ImageDraw.Draw(im); X = (lambda x: (22 - x) * s) if side == "L" else (lambda x: (x + 42) * s)
        text = lambda t, x, z, h, c: d.text((X(x), Z(z)), t, font=F(h), fill=c, anchor="mm")
        text("207", -24.5, 8.35, 1.9, (255, 0, 0)); text("207", -36.9, 13.4, 1.5, (255, 0, 0)); text("DANGER", -31.3, 8.6, .55, (0, 255, 0))
        for k in range(3): d.line([X(-33.0 - .5 * k), Z(9.2), X(-33.5 - .5 * k), Z(8.7), X(-33.0 - .5 * k), Z(8.2)], fill=(0, 255, 0), width=5)
        text("RESCUE", 4.2 if side == "R" else -5.2, 5.0, 1.15 if side == "R" else .8, (255, 0, 0))
        cx, cz = X(11.9), Z(5.2); d.polygon([(cx, cz - 1.1 * s), (cx + .95 * s, cz), (cx, cz + 1.1 * s), (cx - .95 * s, cz)], outline=(0, 255, 0), width=8); text("7", 11.9, 5.2, 1.0, (0, 255, 0))
        im.save(TEX + "\\_livery_%s.png" % side)


livery()
