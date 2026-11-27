# モデリング⑥ 薄い肉のチェック：水平の断面（いくつかの高さ）を細かい格子にして、厚さ T より細い材料の部分を探す
#   方法：断面の材料を 0.01 の格子にし、半径 T/2 の円で「縮めて戻す」（モルフォロジーのオープニング）。消えた部分のうち、長さ0.17を超えるものを「薄い肉」として出す
#   （直角などの外向きの角の先は、縮めて戻すと少し欠けるが、長さ0.15程度なので除く）
#   使い方：python 'output/⑥薄い肉チェック.py' <ROOT> <段階名> <bottom|top> <x0> <x1> <y0> <y1> <z1,z2,...> [T 既定0.3]
import sys, numpy as np
from build123d import *
from matplotlib.path import Path
from scipy import ndimage
ROOT, STAGE, PART = sys.argv[1:4]
x0, x1, y0, y1 = map(float, sys.argv[4:8]); ZS = [float(z) for z in sys.argv[8].split(',')]
T = float(sys.argv[9]) if len(sys.argv) > 9 else 0.3
RES = 0.01
shp = import_step(f'{ROOT}/output/ACUITY47_{STAGE}_{PART}.step')
xs = np.arange(x0, x1, RES) + RES / 2; ys = np.arange(y0, y1, RES) + RES / 2
X, Y = np.meshgrid(xs, ys); P = np.column_stack([X.ravel(), Y.ravel()])
rr = int(round(T / 2 / RES)); yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]; disk = xx**2 + yy**2 <= rr**2
found = 0
for z in ZS:
    sl = shp & Box(x1 - x0 + 2, y1 - y0 + 2, 0.002).moved(Location(((x0 + x1) / 2, (y0 + y1) / 2, z)))
    mask = np.zeros(X.shape, bool)
    if sl is not None:
        for f in sl.faces():
            if abs(f.normal_at().Z) < 0.9 or abs(f.center().Z - (z + 0.001)) > 1e-3: continue
            def poly(w): 
                pts = [w.position_at(t / 1500) for t in range(1501)]
                return Path([(p.X, p.Y) for p in pts])
            m = poly(f.outer_wire()).contains_points(P).reshape(X.shape)
            for w in f.inner_wires(): m &= ~poly(w).contains_points(P).reshape(X.shape)
            mask |= m
    pad = np.pad(mask, rr + 2, mode='edge')
    opened = ndimage.binary_dilation(ndimage.binary_erosion(pad, disk), disk)[rr + 2:-rr - 2, rr + 2:-rr - 2]
    thin = mask & ~opened
    lab, n = ndimage.label(thin)
    hits = []
    for i, sl_ in enumerate(ndimage.find_objects(lab), 1):
        h = (sl_[0].stop - sl_[0].start) * RES; w = (sl_[1].stop - sl_[1].start) * RES
        if max(h, w) > 0.17:
            cy = ys[(sl_[0].start + sl_[0].stop) // 2]; cx = xs[(sl_[1].start + sl_[1].stop) // 2]
            hits.append((round(cx, 2), round(cy, 2), round(w, 2), round(h, 2), round((lab[sl_] == i).sum() * RES * RES, 4)))
    found += len(hits)
    print(f"z'={z:7.3f}: 材料 {mask.sum() * RES * RES:8.2f}  薄い肉（厚さ{T}未満、長さ0.17超） {len(hits)}", *[f'\n    中心({h[0]},{h[1]}) 幅{h[2]}×{h[3]} 面積{h[4]}' for h in hits])
print('合計', found)
