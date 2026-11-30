# new_case ② 上から見た外の角の丸み（R）と、四隅のケース締結ネジを内側へ移す位置の比較図（右奥の角）
#   使い方：python new_case/②角の丸み_上面比較.py <出力png>
#   step13 のトップ（z'=8 の水平断面：枠・タブのポケット・ネジの下穴）と、ボトムの底面すぐ上の断面（ゴム足・ネジの座繰り）を重ねる
import sys, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build123d import *
from build123d.topology import Shape
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
S7, C7, T7 = math.sin(math.radians(7)), math.cos(math.radians(7)), math.tan(math.radians(7))
top = import_step('output/ACUITY47_step13_top.step'); bot = import_step('output/ACUITY47_step13_bottom.step')
def sec(shape, pnt, nrm):
    s = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(*pnt), gp_Dir(*nrm))); s.Build()
    out = []
    for e in Shape.cast(s.Shape()).edges():
        n = max(2, int(e.length / 0.05)); out.append([e.position_at(i / n) for i in range(n + 1)])
    return out
st = sec(top, (0, 0, 8.0), (0, 0, 1))
sb = sec(bot, (0, -46.6, -1.0 + 0.3 / C7), (0, S7, C7))   # 底面から 0.3 内側（底面に平行）
OX, OY = 118.8, 46.6
RS = [(4, '#2a9d4b'), (8, '#1f77b4'), (12, '#9467bd'), (16, '#d62728')]
fig, ax = plt.subplots(figsize=(13, 9))
for pl in st: ax.plot([p.X for p in pl], [p.Y for p in pl], color='#4a78a8', lw=1.0)
for pl in sb: ax.plot([p.X for p in pl], [p.Y for p in pl], color='#c07a30', lw=1.0)
for r, c in RS:
    t = [i / 40 * math.pi / 2 for i in range(41)]
    xs = [OX - r + r * math.cos(a) for a in t]; ys = [OY - r + r * math.sin(a) for a in t]
    ax.plot([OX] + xs + [80], [30] + ys + [OY], color=c, lw=1.6, ls='--', label=f'外の角 R{r}')
# 今の四隅のネジ（X114.8）と、昔の位置 X107（⑤で四隅へ移す前）
for x, lab in ((114.8, '今の四隅のネジ X114.8'), (107.0, '⑤より前の位置 X107')):
    ax.add_patch(plt.Circle((x, 42.6), 2.25, fill=False, ls=':', color='k'))
    ax.annotate(lab, (x, 42.6), (x - 9, 50.5 if x > 110 else 49.0), fontsize=9, arrowprops=dict(arrowstyle='-', lw=0.6))
ax.set_xlim(84, 121); ax.set_ylim(28, 52); ax.set_aspect('equal'); ax.grid(alpha=0.25)
ax.legend(loc='lower left', fontsize=10)
ax.set_title('右奥の角を上から見た図（左右・前後とも同じ形）\n青＝トップ z\'8 の断面（枠・タブのポケット・下穴）、橙＝ボトムの底面の近く（座繰り・ゴム足の座繰り）、点線の円＝ネジの座繰りφ4.5', fontsize=12)
fig.tight_layout(); fig.savefig(sys.argv[1], dpi=110); print('saved')
