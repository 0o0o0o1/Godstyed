# 합격 검사 3번: 비슷한 게임 그림들(exports/thumbnail/compare/sheet_sim.jpg, 저장소에 안 올림) 사이에 우리 그림을 같은 크기로 끼워 봄
# python scripts/thumbnail/compare.py <그림.png> → exports/thumbnail/render/compare.jpg
import sys
from PIL import Image
D = r"D:\god\exports\thumbnail"
s = Image.open(D + r"\compare\sheet_sim.jpg").convert("RGB"); a = Image.open(sys.argv[1]).convert("RGB")
for c, r in ((4, 4), (2, 1)):       # 빈 칸 하나, 한가운데 하나 (The Last Train 옆 / Deepwoken 자리)
    s.paste(a.resize((384, 216), Image.LANCZOS), (c * 388, r * 240))
s.resize((s.width // 2, s.height // 2), Image.LANCZOS).save(D + r"\render\compare_small.jpg", quality=92); s.save(D + r"\render\compare.jpg", quality=90)
