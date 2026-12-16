# -*- coding: utf-8 -*-
"""把 4 张立面贴图里「窗带占层高比例」归一化（原图在 orig/，可重跑）

背景：AI 生成的贴图里，居住贴图窗带只占 18%、公共贴图暗色玻璃占 75%，
按 1 张贴图 = 1 层楼平铺后，窗户变成细黑线 / 整层玻璃，比例失真。
做法：居住把窗带从 18% 拉到 40%；公共每个周期（2 层）里把暗色玻璃从 75% 压到 45%。
工业（4 层/张）和商业（幕墙网格）比例本来正常，不动。
"""
from PIL import Image
import numpy as np, os

base = os.path.dirname(os.path.abspath(__file__))

def prof(path):
    return np.asarray(Image.open(path).convert('L')).astype(float).mean(axis=1)

def save_residential():
    src = os.path.join(base, 'orig', 'facade_residential_tile.png')
    im = Image.open(src).convert('RGB'); W, H = im.size
    p = prof(src); dark = p < p.mean() * 0.8
    segs = []; cur = False
    for i, d in enumerate(dark):
        if d and not cur: s = i; cur = True
        if not d and cur: segs.append((s, i)); cur = False
    if cur: segs.append((s, len(dark)))
    a, b = max(segs, key=lambda t: t[1] - t[0])
    top = im.crop((0, 0, W, a)); band = im.crop((0, a, W, b)); conc = im.crop((0, b, W, H))
    h_top, h_band = int(H * 0.06), int(H * 0.40)
    out = Image.new('RGB', (W, H))
    out.paste(top.resize((W, h_top)), (0, 0))
    out.paste(band.resize((W, h_band)), (0, h_top))
    out.paste(conc.resize((W, H - h_top - h_band)), (0, h_top + h_band))
    out.save(os.path.join(base, 'facade_residential_tile.png'))
    print('residential: band %d -> %d (%.0f%%)' % (b - a, h_band, h_band / H * 100))

def save_civic():
    src = os.path.join(base, 'orig', 'facade_civic_tile.png')
    im = Image.open(src).convert('RGB'); W, H = im.size
    p = prof(src); period = H // 2
    out = Image.new('RGB', (W, H))
    for k in range(2):
        y0 = k * period
        seg = p[y0:y0 + period]
        idx = np.where(seg < seg.mean() * 0.85)[0]
        a, b = (int(idx.min()), int(idx.max()) + 1) if len(idx) else (0, period)
        part = im.crop((0, y0, W, y0 + period))
        dk = part.crop((0, a, W, b))
        br1 = part.crop((0, 0, W, a)); br2 = part.crop((0, b, W, period))
        hd = int(period * 0.45); rest = period - hd
        tot = max(1, a + (period - b))
        h1 = int(round(rest * a / tot)); h2 = rest - h1
        if a > 0: out.paste(br1.resize((W, max(1, h1))), (0, y0))
        out.paste(dk.resize((W, hd)), (0, y0 + h1))
        if period - b > 0: out.paste(br2.resize((W, max(1, h2))), (0, y0 + h1 + hd))
        print('civic period %d: dark %d -> %d' % (k, b - a, hd))
    out.save(os.path.join(base, 'facade_civic_tile.png'))

if __name__ == '__main__':
    save_residential()
    save_civic()
