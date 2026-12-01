# myopia40 ゴム足（4 点・底面の各角。3M CS-101 φ7.9×2.2、座繰り φ8.4×0.5）の位置の図（2026-12-01）
#   使い方：python new_case/myopia40/myopia40_ゴム足.py <リポジトリのルート> <出力png>
#   底から見た図（机に触れる面の縁・削りの縁・ゴム足）と、ゴム足を通る断面
import sys, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle as Cir
from build123d import *
for f in ('Hiragino Sans', 'Hiragino Kaku Gothic ProN'):
    if any(f in x.name for x in font_manager.fontManager.ttflist): plt.rcParams['font.family'] = f; break
ROOT, OUT = sys.argv[1], sys.argv[2]
case = import_step(f'{ROOT}/new_case/myopia40/myopia40_case.step')
bf = [f for f in case.faces() if f.normal_at().Z < -0.999 and abs(f.center().Z) < 1e-6][0]
holes = [w for w in bf.inner_wires()]
feet = sorted([(w.bounding_box().center().X, w.bounding_box().center().Y) for w in holes])   # 円の中心＝外接箱の中心
fig, axs = plt.subplots(1, 2, figsize=(19, 6.5), gridspec_kw=dict(width_ratios=[2.7, 1]))
ax = axs[0]
v, h = case.project_to_viewport((0, 0, -1000), (0, 1, 0), (0, 0, 0))
for es, kw in ((h, dict(color='0.75', lw=0.4, ls=(0, (3, 3)))), (v, dict(color='k', lw=0.9))):
    for e in es:
        pts = [e.position_at(t / 16) for t in range(17)]
        ax.plot([-p.X for p in pts], [p.Y for p in pts], **kw)
for x, y in feet:
    ax.add_patch(Cir((x, y), 7.9 / 2, color='#e3a33c', alpha=0.8))
    ax.text(x, y + (6 if y > 0 else -8.5), f'({x:.1f}, {y:.1f})', ha='center', fontsize=9)
xs = sorted({round(x, 2) for x, y in feet}); ys = sorted({round(y, 2) for x, y in feet})
ax.set_aspect('equal'); ax.set_xlim(-132, 132); ax.set_ylim(-56, 56)
ax.set_title('上から透かして見た底面（座標は上から見た向き。X 右・Y 上が奥）。橙＝ゴム足 φ7.9', fontsize=11)
fx = [x for x, y in feet if y < 0]; bx = [x for x, y in feet if y > 0]; fy = [y for x, y in feet if y < 0][0]; by = [y for x, y in feet if y > 0][0]
ax.text(-128, -52, f'左右の間隔：手前 {max(fx) - min(fx):.1f}・奥 {max(bx) - min(bx):.1f}　前後の間隔 {by - fy:.1f}　'
        f'（座繰り φ8.4 の縁が底面の縁から 2.0 内側。ベース ACUITY47 は X±108.7・Y±36.5）', fontsize=9)
# 断面（右手前のゴム足を通る X 断面）
ax = axs[1]
x0, y0 = [p for p in feet if p[0] > 0 and p[1] < 0][0]
sec = case.intersect(Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Rectangle(400, 200))
for e in sec.edges():
    pts = [e.position_at(t / 10) for t in range(11)]
    ax.plot([p.Y for p in pts], [p.Z for p in pts], 'k', lw=1.2)
r = 7.9 / 2; R = r ** 2 / (2 * 2.2) + 2.2 / 2   # ドーム（球の一部）
import numpy as np
t = np.linspace(-r, r, 60); zz = np.sqrt(np.maximum(R ** 2 - t ** 2, 0)) - (R - 2.2)   # ドームの高さ（中心 2.2、縁 0）
ax.fill_between(y0 + t, 0.5, 0.5 - zz, color='#e3a33c', alpha=0.8)
ax.axhline(-1.7, color='0.5', lw=0.6, ls='--'); ax.text(y0 + 5, -1.6, '机（ゴム足が 1.7 出る）', fontsize=8)
ax.set_xlim(y0 - 12, y0 + 14); ax.set_ylim(-4, 14); ax.set_aspect('equal')
ax.set_title(f'右手前のゴム足を通る断面（X {x0:.1f}）', fontsize=11); ax.set_xlabel('Y'); ax.set_ylabel('Z（ケースの底面＝0）')
fig.suptitle('myopia40 ゴム足 4 点（3M CS-101 φ7.9×2.2、座繰り φ8.4×深さ0.5）', fontsize=13)
fig.tight_layout(); fig.savefig(OUT, dpi=110); print('saved', feet)
