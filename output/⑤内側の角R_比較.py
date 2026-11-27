# モデリング⑤ ケースの内側の角4か所（縦の入隅）の丸み R1.5／R1.75／R2 の比較
#   トップの枠の内側（z' 6.6〜16.6、深さ10）とボトムの空洞（z' 1.0〜6.6、深さ5.6）の角（X±114.8、Y±38.6）
#   近くの部品：プレート（z' 9.1〜10.6）、PCB（z' 1.755〜5.6、基板の断面は z'=4.8）、一番外側のキーキャップ（枠の中に入るのは z' 15.985〜16.6）
#   参考：JLCCNCの設計ガイドの内側の角の目安 R=(深さ/10)+0.5 → トップの枠（深さ10）R1.5、ボトムの空洞（深さ5.6）R1.06
#   使い方：python 'output/⑤内側の角R_比較.py' <ROOT> <出力png>
import sys, math, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
from build123d import *
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT = sys.argv[1]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
IX, IY = 114.8, 38.6
RS = [(1.5, 'tab:green'), (1.75, 'tab:orange'), (2.0, 'tab:red')]
PARTS = [('プレート', D['TopPlate_v2'], 6.6, 16.6, 10.0, 'tab:blue'),
         ('PCB', D['PCB_v1'], 1.0, 6.6, 4.8, 'tab:purple'),
         ('キーキャップ', D['Keycaps'], 15.985, 16.6, 16.3, 'tab:gray')]

def fill(R, sx, sy, z0, z1):
    # 角を丸めたときに増える肉（角の正方形 − 円）
    cx, cy = sx * (IX - R), sy * (IY - R)
    sq = Box(R, R, z1 - z0, align=(Align.MIN if sx > 0 else Align.MAX, Align.MIN if sy > 0 else Align.MAX, Align.MIN)).moved(Location((cx, cy, z0)))
    return sq - Cylinder(R, z1 - z0 + 0.2, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((cx, cy, z0 - 0.1)))

res = {}
for R, _ in RS:
    for name, shp, z0, z1, _, _ in PARTS:
        g = min(shp.distance_to(fill(R, sx, sy, z0, z1)) for sx in (-1, 1) for sy in (-1, 1))
        res[(R, name)] = g
        print(f'R{R} {name}: min gap {g:.3f}')
base = {name: min(shp.distance_to(Box(0.001, 0.001, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((sx * IX, sy * IY, z0))))
                  for sx in (-1, 1) for sy in (-1, 1)) for name, shp, z0, z1, _, _ in PARTS}
print('distance to sharp corner point', base)

def outline(shp, z):
    sl = shp & Box(40, 30, 0.002).moved(Location((105, -32, z)))
    segs = []
    if sl is None: return segs
    for e in sl.edges():
        if abs(e.position_at(0).Z - (z + 0.001)) < 1e-4 and abs(e.position_at(1).Z - (z + 0.001)) < 1e-4:
            segs.append([e.position_at(t / 20) for t in range(21)])
    return segs

fig, axs = plt.subplots(1, 3, figsize=(19, 7.2))
for ax, (name, shp, z0, z1, zs, col) in zip(axs, PARTS):
    # 壁（角のまわり）
    ax.add_patch(mp.Rectangle((IX, -46.6), 6, 46.6 - 30, fc='#e8d2b8', ec='none'))
    ax.add_patch(mp.Rectangle((100, -46.6), 20, 46.6 - IY, fc='#e8d2b8', ec='none'))
    for seg in outline(shp, zs):
        ax.plot([p.X for p in seg], [p.Y for p in seg], color=col, lw=1.4)
    ax.plot([IX, IX], [-30, -IY], color='k', lw=0.8, ls='--'); ax.plot([100, IX], [-IY, -IY], color='k', lw=0.8, ls='--')
    for R, c in RS:
        cx, cy = IX - R, -(IY - R)
        th = [math.radians(t) for t in range(270, 361)]
        ax.plot([cx + R * math.cos(t) for t in th], [cy + R * math.sin(t) for t in th], color=c, lw=2.0, label=f'R{R}：すき間 {res[(R, name)]:.2f}')
    ax.set_xlim(109, 116.5); ax.set_ylim(-40.3, -34.5); ax.set_aspect('equal'); ax.grid(alpha=.25)
    ax.legend(loc='upper left', fontsize=10, title=f'丸めた角から{name}まで', title_fontsize=10)
    ax.set_title(f"{name}（z'={zs} の断面）\n直角の角のときの角までの距離 {base[name]:.2f}", loc='left', fontsize=11)
    ax.text(114.9, -36.0, '壁', fontsize=10); ax.set_xlabel('X'); ax.set_ylabel('Y')
fig.suptitle('ケースの内側の角（右手前、上から見た図）の丸み R1.5／R1.75／R2。破線＝今の直角の角、色の線＝丸めた角\n'
             'JLCCNCの設計ガイドの目安 R=(深さ/10)+0.5：トップの枠（深さ10）R1.5、ボトムの空洞（深さ5.6）R1.06', fontsize=12.5)
fig.tight_layout(rect=(0, 0, 1, 0.92)); fig.savefig(sys.argv[2], dpi=100)
