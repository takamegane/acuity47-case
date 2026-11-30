# 3Dプリント試作データの確認図：A1 mini のベッド（180×180）に置いた各部品（上から見た図）と、分割の位置
#   使い方：python output/3Dprinter/ACUITY47_3Dprint_確認図.py <ルート>  → output/3Dprinter/ACUITY47_3Dprint_確認図.png
import sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
D = f'{ROOT}/output/3Dprinter'
def draw(ax, s, origin, up, lw=0.5, color='k'):
    vis, hid = s.project_to_viewport(origin, up, (0, 0, 0)) if False else s.project_to_viewport(origin, up)
    for e in vis:
        pts = [e.position_at(t) for t in [i / 16 for i in range(17)]] if e.geom_type != GeomType.LINE else [e.position_at(0), e.position_at(1)]
        ax.plot([p.X for p in pts], [p.Y for p in pts], lw=lw, color=color)
fig, axs = plt.subplots(2, 3, figsize=(16, 11))
names = [('top_L', 'Top L (top face down)'), ('top_R', 'Top R (top face down)'), ('weight', 'Weight (top face down, 45 deg)'),
         ('bottom_L', 'Bottom L (bottom face down)'), ('bottom_R', 'Bottom R (bottom face down)')]
for ax, (n, title) in zip(axs.flat, names):
    s = import_step(f'{D}/ACUITY47_3Dprint_{n}.step')
    bb = s.bounding_box()
    ax.add_patch(plt.Rectangle((-90, -90), 180, 180, fill=False, lw=1.2, ec='#2a6fdb'))
    draw(ax, s, (0, 0, 500), (0, 1, 0))
    ax.set_title(f'{title}\n{bb.size.X:.1f} x {bb.size.Y:.1f} x height {bb.size.Z:.1f} mm', fontsize=9)
    ax.set_xlim(-95, 95); ax.set_ylim(-95, 95); ax.set_aspect('equal'); ax.tick_params(labelsize=6)
ax = axs.flat[5]
t = import_step(f'{ROOT}/output/ACUITY47_step13_top.step'); b = import_step(f'{ROOT}/output/ACUITY47_step13_bottom.step')
draw(ax, b, (0, 0, 500), (0, 1, 0), 0.3, '#888')
draw(ax, t, (0, 0, 500), (0, 1, 0), 0.6, 'k')
ax.axvline(18, color='#c00000', lw=1.2); ax.axvline(-18, color='#2a6fdb', lw=1.2, ls='--')
ax.text(19, 50, 'top split X=+18', color='#c00000', fontsize=8); ax.text(-19, 50, 'bottom split X=-18', color='#2a6fdb', fontsize=8, ha='right')
for y, c in ((-42.6, '#c00000'), (42.6, '#c00000')): ax.plot(18, y, 'o', color=c, ms=4)
for y in (-42.6, 42.6): ax.plot(-18, y, 's', color='#2a6fdb', ms=4)
ax.set_title('Split positions (view from above). dots = pin holes d2.0 x 4 (both sides)', fontsize=9)
ax.set_xlim(-125, 125); ax.set_ylim(-60, 60); ax.set_aspect('equal'); ax.tick_params(labelsize=6)
fig.suptitle('ACUITY47 3D print test (Bambu Lab A1 mini, bed 180 x 180 shown in blue)', fontsize=12)
fig.tight_layout(); fig.savefig(f'{D}/ACUITY47_3Dprint_確認図.png', dpi=110)
