# myopia40 の一番薄い所（空洞からケースの外まで）の場所を示す図（2026-12-01）
#   使い方：python new_case/myopia40/myopia40_一番薄い所.py <リポジトリのルート> <出力png>
#   空洞＝上の開口から床の上面まで、外＝外形の外（myopia40.py の min wall と同じ作り方）。ケースの外＝外形の外側（上の開口より上は除く）。その最短距離と2点を出す
import sys, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from build123d import *
for f in ('Hiragino Sans', 'Hiragino Kaku Gothic ProN'):
    if any(f in x.name for x in font_manager.fontManager.ttflist): plt.rcParams['font.family'] = f; break
ROOT, OUT = sys.argv[1], sys.argv[2]
# 外形（空洞を掘る前の env）と空洞は myopia40.py をそのまま実行して作る（出力はしない）
src = open(f'{ROOT}/new_case/myopia40/myopia40.py').read().split("parts = [")[0].replace("OUT = sys.argv[1] if len(sys.argv) > 1 else '.'", "OUT = None")
g = {}; exec(src, g)
case, env, TOP, W, D, OW, OD, CAV = g['case'], g['env'], g['TOP'], g['W'], g['D'], g['OPEN_W'], g['OPEN_D'], g['CAV_DEPTH']
HB = case.bounding_box().max.Z
cav = extrude(TOP * Pos(0, 0, -0.01) * RectangleRounded(OW, OD, 1.5), -(CAV - 0.01))
outside = Box(W + 40, D + 40, HB + 40, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -20))) - env
outside = outside - (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MIN)))
d, p1, p2 = cav.distance_to_with_closest_points(outside)
print(f'min {d:.3f}  cavity {p1}  outside {p2}')
fig, axs = plt.subplots(1, 2, figsize=(17, 7), gridspec_kw=dict(width_ratios=[2.2, 1]))
# 左：平面図（上から）で場所
ax = axs[0]
v, h = case.project_to_viewport((0, 0, 1000), (0, 1, 0), (0, 0, 0))
for es, kw in ((h, dict(color='0.6', lw=0.5, ls=(0, (4, 3)))), (v, dict(color='k', lw=0.9))):
    for e in es:
        pts = [e.position_at(t / 20) for t in range(21)]
        ax.plot([p.X for p in pts], [p.Y for p in pts], **kw)
for sx in (1, -1):
    ax.plot(sx * p1.X, p1.Y, 'o', ms=14, mfc='none', mec='red', mew=2)
ax.annotate(f'一番薄い所 {d:.2f}\n（左も同じ）', (p1.X, p1.Y), (p1.X - 70, p1.Y - 30), color='red', fontsize=11, arrowprops=dict(arrowstyle='->', color='red'))
ax.set_aspect('equal'); ax.axis('off'); ax.set_title(f'平面図（上から）：右の手前寄り X {p1.X:.1f}・Y {p1.Y:.1f}（手前の内壁から {p1.Y + OD / 2:.1f} 奥）', fontsize=11)
# 右：その Y で切った断面（右の端）
ax = axs[1]
sec = case.intersect(Plane(origin=(0, p1.Y, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Rectangle(400, 200))
for e in sec.edges():
    pts = [e.position_at(t / 10) for t in range(11)]
    ax.plot([p.X for p in pts], [p.Z for p in pts], color='k', lw=1.2)
ax.plot([p1.X, p2.X], [p1.Z, p2.Z], color='red', lw=2.5)
ax.annotate(f'{d:.2f}', ((p1.X + p2.X) / 2, (p1.Z + p2.Z) / 2), ((p1.X + p2.X) / 2 - 9, (p1.Z + p2.Z) / 2 - 5), color='red', fontsize=13, arrowprops=dict(arrowstyle='->', color='red'))
ax.text(p1.X - 17, p1.Z + 3.5, '空洞（床の上面）', fontsize=9); ax.text(p1.X + 0.5, p1.Z + 9, '横の壁', fontsize=9)
ax.text(p2.X - 4, -3.5, '横の削り（55°）', fontsize=9)
ax.axhline(0, color='0.5', lw=0.6)
ax.set_xlim(p1.X - 20, W / 2 + 4); ax.set_ylim(-6, 22); ax.set_aspect('equal')
ax.set_xlabel('X（mm）'); ax.set_ylabel('机からの高さ（mm）')
ax.set_title(f'Y {p1.Y:.1f} で切った断面（右の端）\n空洞の床と横の壁の角 ↔ 横の削り', fontsize=11)
fig.suptitle(f'myopia40 一番薄い所（空洞からケースの外まで）：{d:.2f} mm', fontsize=13)
fig.tight_layout(); fig.savefig(OUT, dpi=120); print('saved')
