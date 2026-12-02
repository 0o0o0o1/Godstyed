# XP 아이콘 (2026-12-02) — 화폐 아이콘(Gold_Icon 도트 동전, Crystal_Icon 도트 수정)과 같은 도트 스타일.
# 사용자: 퀘스트 보상 XP·골드·아이템을 이미지로 보여 줄 것 → XP 만 아이콘이 없어서 새로 만듦.
# 모양: 초록 도트 동전(두께·홈 있는 테두리·안쪽 고리) + 가운데 크림색 "XP" 도트 글자(그림자), 왼쪽 위 반짝임.
# (중간에 매끈한 구슬·녹슨 계급장 안도 만들어 봤으나 사용자가 이 첫 안(도트 "XP" 동전)으로 결정)
# 64x64 도트 격자를 칸당 8px 로 늘려 512x512 투명 PNG 로 저장 (Blender 이미지 API).
# 실행: D:\blender.exe -b --factory-startup --python D:\god\scripts\xp_icon.py → exports/icons/Currency_xp.png
import bpy, math, os

OUT = r"D:\god\exports\icons"
os.makedirs(OUT, exist_ok=True)
N, S = 64, 8  # 격자 칸 수, 칸당 픽셀

INK = (20, 14, 10)
EDGE_D = (22, 82, 44)     # 동전 두께(아래) 어두운 홈
EDGE_L = (38, 122, 62)    # 동전 두께 밝은 홈
FACE_D = (44, 146, 72)    # 바깥 테두리 띠
FACE = (72, 192, 92)      # 앞면
FACE_L = (128, 228, 118)  # 앞면 밝은 쪽
RING = (34, 112, 58)      # 안쪽 고리
SHINE = (214, 255, 190)
TXT = (244, 250, 214)
TXT_SH = (20, 78, 40)

# 5x7 도트 글자
FONT = {
    "X": ["10001", "11011", "01110", "00100", "01110", "11011", "10001"],  # 대각선이 끊기지 않게 굵게
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
}

grid = [[None] * N for _ in range(N)]  # grid[y][x], y=0 위


def put(x, y, c):
    if 0 <= x < N and 0 <= y < N:
        grid[y][x] = c


def disk(cx, cy, r, fn):
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            d = math.hypot(dx, dy)
            if d <= r:
                c = fn(x, y, dx, dy, d)
                if c:
                    put(x, y, c)


CX, CY, R, TH = 32, 29.5, 26, 4  # 중심, 앞면 반지름, 두께

# 1) 외곽선 (앞면 + 두께 전체를 감쌈)
disk(CX, CY, R + 1.6, lambda *a: INK)
disk(CX, CY + TH, R + 1.6, lambda *a: INK)
# 2) 두께 (아래로 TH 칸, 세로 홈 무늬)
for k in range(TH, 0, -1):
    disk(CX, CY + k, R, lambda x, y, dx, dy, d: EDGE_L if x % 3 == 0 else EDGE_D)


# 3) 앞면: 바깥 띠 → 안쪽 고리 → 가운데
def face(x, y, dx, dy, d):
    if d > R - 3:
        return FACE_D if (dx + dy) > -R * 0.9 else FACE
    if d > R - 5:
        return RING
    # 왼쪽 위 안쪽 가장자리에만 초승달 모양 빛 (가운데를 가르는 선이 생기지 않게)
    light = (-dx - dy) / max(d, 0.01)
    if d > R - 10 and light > 0.75:
        return FACE_L
    return FACE


disk(CX, CY, R, face)
# 앞면 테두리 위쪽 밝은 선 (동전 금속 느낌)
for y in range(N):
    for x in range(N):
        dx, dy = x + 0.5 - CX, y + 0.5 - CY
        d = math.hypot(dx, dy)
        if R - 1 < d <= R and dx + dy < -6:
            put(x, y, FACE_L)

# 4) "XP" 글자: 칸당 3, 글자 사이 3 → 폭 33, 높이 21. 그림자(오른쪽 아래 2칸) 먼저
SC, GAP = 3, 3
W = 2 * 5 * SC + GAP
x0 = round(CX - W / 2)
y0 = round(CY - 7 * SC / 2)
for ox, oy, col in ((2, 2, TXT_SH), (0, 0, TXT)):
    for li, ch in enumerate("XP"):
        for r, row in enumerate(FONT[ch]):
            for c, bit in enumerate(row):
                if bit == "1":
                    bx = x0 + li * (5 * SC + GAP) + c * SC + ox
                    by = y0 + r * SC + oy
                    for yy in range(SC):
                        for xx in range(SC):
                            put(bx + xx, by + yy, col)

# 5) 반짝임 (왼쪽 위 작은 십자 + 점)
for (x, y) in [(15, 11), (14, 12), (15, 12), (16, 12), (15, 13), (19, 9)]:
    put(x, y, SHINE)

# 저장 (512x512, 칸당 8px)
size = N * S
img = bpy.data.images.new("Currency_xp", size, size, alpha=True)
px = [0.0] * (size * size * 4)
for gy in range(N):
    for gx in range(N):
        c = grid[gy][gx]
        if not c:
            continue
        r, g, b = c[0] / 255, c[1] / 255, c[2] / 255
        for yy in range(S):
            row = size - 1 - (gy * S + yy)  # Blender 이미지는 아래가 0
            base = (row * size + gx * S) * 4
            for xx in range(S):
                i = base + xx * 4
                px[i], px[i + 1], px[i + 2], px[i + 3] = r, g, b, 1.0
img.pixels = px
path = os.path.join(OUT, "Currency_xp.png")
img.filepath_raw = path
img.file_format = "PNG"
img.save()
print("saved", path)
