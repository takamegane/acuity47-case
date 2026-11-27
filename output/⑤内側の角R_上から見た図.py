# モデリング⑤ ケースの内側の角の丸み：上から見たときのプレート（R2.5）・キーキャップとの見え方
#   比較：R1.5（JLCCNCの目安の下限、トップの枠の深さ10）／R2／R3（プレートR2.5と同心＝すき間0.5が角まで一定）
#   使い方：python 'output/⑤内側の角R_上から見た図.py' <ROOT> <出力png>
import sys, math, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
from build123d import *
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT = sys.argv[1]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
IX, IY = 114.8, 38.6
PC, PR = (111.8, -35.6), 2.5            # プレートの角の円弧（TopPlate.step）

def outline(shp, z):
    sl = shp & Box(40, 30, 0.002).moved(Location((105, -32, z)))
    segs = []
    if sl is None: return segs
    for e in sl.edges():
        if abs(e.position_at(0).Z - (z + 0.001)) < 1e-4 and abs(e.position_at(1).Z - (z + 0.001)) < 1e-4:
            segs.append([e.position_at(t / 20) for t in range(21)])
    return segs
plate = outline(D['TopPlate_v2'], 10.0); cap = outline(D['Keycaps'], 16.3)

fig, axs = plt.subplots(1, 3, figsize=(19, 7.0))
for ax, R in zip(axs, (1.5, 2.0, 3.0)):
    cx, cy = IX - R, -(IY - R)
    # 壁（丸めた角を含む）
    th = [math.radians(t) for t in range(360, 269, -1)]
    arc = [(cx + R * math.cos(t), cy + R * math.sin(t)) for t in th]
    wall = [(IX, -30), (120, -30), (120, -47), (100, -47), (100, -IY), (cx, -IY)] + arc[::-1] + [(IX, cy)]
    ax.add_patch(mp.Polygon(wall, fc='#e8d2b8', ec='k', lw=1.2))
    for seg in plate: ax.plot([p.X for p in seg], [p.Y for p in seg], color='tab:blue', lw=1.5)
    for seg in cap: ax.plot([p.X for p in seg], [p.Y for p in seg], color='dimgray', lw=1.2)
    # 角の斜め45°のすき間（プレートの円弧 → 壁の円弧）
    g = math.sqrt(2) * (3.0 - R) + R - PR
    u = (math.cos(math.radians(-45)), math.sin(math.radians(-45)))
    p0 = (PC[0] + PR * u[0], PC[1] + PR * u[1]); p1 = (PC[0] + (PR + g) * u[0], PC[1] + (PR + g) * u[1])
    ax.annotate('', xy=p1, xytext=p0, arrowprops=dict(arrowstyle='<->', color='tab:red', lw=1.3))
    ax.text(p1[0] - 2.2, p1[1] - 0.55, f'角（斜め）のすき間 {g:.2f}', color='tab:red', fontsize=10)
    ax.text(114.85, -34.0, '壁', fontsize=10)
    ax.text(109.2, -38.1, '直線部のすき間 0.5', fontsize=9, color='tab:blue')
    ax.set_xlim(108.5, 116.5); ax.set_ylim(-40.5, -33.0); ax.set_aspect('equal'); ax.grid(alpha=.2)
    t = {1.5: 'R1.5（JLCCNCの目安の下限）', 2.0: 'R2', 3.0: 'R3（参考：プレートと同心）'}[R]
    ax.set_title(f'{t}\n直線部0.5 → 角 {g:.2f}（差 {g - 0.5:+.2f}）', loc='left', fontsize=11.5)
    ax.set_xlabel('X')
fig.suptitle('右手前の角を上から見た図。橙＝ケースの壁（上面の縁）、青＝プレートの外形（R2.5）、灰＝キーキャップの外形（z\'=16.3）', fontsize=12.5)
fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(sys.argv[2], dpi=100)
