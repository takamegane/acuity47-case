# モデリング⑤ プレートの角の丸みを小さくする案（ケースの内側の角は R1.5）：上から見た図
#   プレート本体 X±114.3・Y±38.1（TopPlate.step、今の角 R2.5）、ケースの内側 X±114.8・Y±38.6
#   角（斜め45°）のすき間 = √2×(Rp+0.5-Rc) + Rc - Rp（Rp=プレートの角、Rc=ケースの角）
import sys, math, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
from build123d import *
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT = sys.argv[1]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
sl = D['Keycaps'] & Box(40, 30, 0.002).moved(Location((105, -32, 16.3)))
cap = [[e.position_at(t / 20) for t in range(21)] for e in sl.edges()
       if abs(e.position_at(0).Z - 16.301) < 1e-4 and abs(e.position_at(1).Z - 16.301) < 1e-4]
IX, IY, PX, PY = 114.8, 38.6, 114.3, 38.1
def corner(X, Y, R):
    cx, cy = X - R, -(Y - R)
    return cx, cy, [(cx + R * math.cos(math.radians(t)), cy + R * math.sin(math.radians(t))) for t in range(270, 361)]
fig, axs = plt.subplots(1, 3, figsize=(19, 7.0))
for ax, (Rp, Rc, t) in zip(axs, ((2.5, 1.5, '今のプレート R2.5 ＋ ケース R1.5'), (1.5, 1.5, 'プレート R1.5 ＋ ケース R1.5'), (1.0, 1.5, 'プレート R1.0 ＋ ケース R1.5（同心）'))):
    _, _, ca = corner(IX, IY, Rc)
    ax.add_patch(mp.Polygon([(IX, -30), (120, -30), (120, -47), (100, -47), (100, -IY)] + ca + [(IX, -30)], fc='#e8d2b8', ec='k', lw=1.2))
    pcx, pcy, pa = corner(PX, PY, Rp)
    ax.plot([100, pa[0][0]] + [p[0] for p in pa] + [PX, PX], [-PY, -PY] + [p[1] for p in pa] + [pa[-1][1], -30], color='tab:blue', lw=1.6)
    for seg in cap: ax.plot([p.X for p in seg], [p.Y for p in seg], color='dimgray', lw=1.2)
    g = math.sqrt(2) * (Rp + 0.5 - Rc) + Rc - Rp
    u = (math.sqrt(.5), -math.sqrt(.5))
    p0 = (pcx + Rp * u[0], pcy + Rp * u[1]); p1 = (p0[0] + g * u[0], p0[1] + g * u[1])
    ax.annotate('', xy=p1, xytext=p0, arrowprops=dict(arrowstyle='<->', color='tab:red', lw=1.3))
    ax.text(110.0, -39.6, f'角（斜め）のすき間 {g:.2f}', color='tab:red', fontsize=10.5)
    ax.text(114.85, -34.0, '壁', fontsize=10)
    ax.set_xlim(108.5, 116.5); ax.set_ylim(-40.5, -33.0); ax.set_aspect('equal'); ax.grid(alpha=.2)
    ax.set_title(f'{t}\n直線部0.5 → 角 {g:.2f}', loc='left', fontsize=11.5); ax.set_xlabel('X')
fig.suptitle("右手前の角を上から見た図。橙＝ケースの壁、青＝プレートの外形、灰＝キーキャップの外形（z'=16.3）", fontsize=12.5)
fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(sys.argv[2], dpi=100)
