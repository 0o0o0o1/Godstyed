# 5등급: 여섯 단계 견본에서 하나씩 뺀 다섯 자루를 무기마다 사진 한 장으로.   python five.py [무기 이름… | 전부] (없으면 쓰기로 한 세 종 USE) → exports/weapons/5등급_<이름>.jpg
#   FIVE = 이름: (뺀 단계, 사용자가 정했는지, 1~6단계 그림 이름). 그림·만드는 코드는 지우지 않음 → 번호만 바꾸면 되돌아감
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from glow_cmp import bloom
W = 'D:/god/exports/weapons/'; n = lambda p: [f'{p}{t}_0' for t in range(1, 7)]; m = lambda p, q: n(p)[:4] + [f'ln_sword_{q}_{t}' for t in (5, 6)]
FIVE = {'대검': (3, False, m('low', 'great')), '낫창': (3, False, m('scy', 'scythe')), '배틀엑스': (3, True, n('axe')), '망치': (3, False, m('ham', 'hammer')),
        '불타는 재': (2, True, n('em')), '늑대 갈기': (4, False, n('wf')), '은빛 조각': (4, False, n('sv')), '레이피어': (6, True, n('rap')), '사슬검': (3, False, n('whp')), '철퇴': (3, False, n('mac'))}
USE = ['배틀엑스', '레이피어', '불타는 재']      # 2026-12-23 사용자: 이 셋만 씀, 나머지는 안 씀
def sheet(name, H=1500, gap=70):
    out, _, F = FIVE[name]; I = []; BG = None; f = lambda s: ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', s)
    for t, g in enumerate(F, 1):
        if t == out: continue
        i = bloom(W + g + '.png', 1. if t > 3 or g[:2] in ('em', 'wf', 'sv') else 0.); a = np.asarray(i, int); BG = BG or tuple(int(v) for v in a[4, 4]); k = np.abs(a - a[4, 4]).max(2) > 9; xs = np.where(k.any(0))[0]; i = Image.fromarray(np.maximum(a, np.array(BG)).astype('uint8')).crop((max(0, xs.min() - 14), 0, min(i.width, xs.max() + 14), i.height)); I.append(i.resize((round(i.width * H / i.height), H), 3))
    w = [max(i.width, 230) for i in I]; o = Image.new('RGB', (sum(w) + gap * 6, H + 210), BG); d = ImageDraw.Draw(o); d.text((44, 26), name, font=f(62), fill=(240, 236, 228)); x = gap
    for t, (i, v) in enumerate(zip(I, w), 1): o.paste(i, (x + (v - i.width) // 2, 90)); d.text((x + v / 2, H + 112), f'{t}등급', font=f(50), fill=(214, 208, 224), anchor='ma'); x += v + gap
    o.save(f"{W}5등급_{name.replace(' ', '')}.jpg", quality=92); return o
if __name__ == '__main__':
    L = list(FIVE) if sys.argv[1:] == ['전부'] else sys.argv[1:] or USE
    for q in L: print(q, sheet(q).size)
