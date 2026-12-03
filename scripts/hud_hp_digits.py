# 체력 숫자용 작은 도트 글자 (0~9, /) — 5x7 글자 + 어두운 테두리 1칸 = 7x9, 4배로 키워 PNG 로 저장
# 글자 몸통은 흰색이라 Studio 에서 ImageColor3 로 색을 입히고, 테두리(거의 검정)는 색이 입혀져도 검정으로 남는다.
# 실행: python scripts/hud_hp_digits.py <출력 폴더>   → hp_0.png ~ hp_9.png, hp_slash.png
import sys
from pathlib import Path
from PIL import Image

GLYPHS = {
    "0": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": ["..##.", ".#...", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "...#.", ".##.."],
    "slash": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
}
BODY = (255, 255, 255, 255)
EDGE = (16, 8, 8, 235)
UPSCALE = 4


def render(rows):
    w, h = len(rows[0]) + 2, len(rows) + 2
    on = {(x + 1, y + 1) for y, row in enumerate(rows) for x, c in enumerate(row) if c == "#"}
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    for y in range(h):
        for x in range(w):
            if (x, y) in on:
                img.putpixel((x, y), BODY)
            elif any((x + dx, y + dy) in on for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                img.putpixel((x, y), EDGE)
    return img.resize((w * UPSCALE, h * UPSCALE), Image.NEAREST)


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in GLYPHS.items():
        render(rows).save(out / f"hp_{name}.png")
    print("saved", len(GLYPHS), "glyphs to", out)
