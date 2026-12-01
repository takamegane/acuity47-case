# envoy40 のマウントの検討図（2026-11-30）：ケースの断面に、ベースのプレート・PCB・タブのポケット・分割位置の候補・ネジの置き場所を重ねる
#   使い方：python new_case/envoy40_v2/envoy40_マウント_断面.py <リポジトリのルート> <出力png>
#   座標はプレート基準（z'＝上面に垂直、上の縁 z'16.6、ベースと同じ縦の並び：床の上面 1.0、PCB 4.0〜5.6、プレート 9.1〜10.6、タブのポケットの天井 11.1）
#   プレート：output/ACUITY47_TopPlate_R1.step（本体 Y±38.1、タブ Y±44.1、タブのネジ穴 Y±41.1）。PCB：Y±37.575（KiCad）
#   ポケット：ベースと同じ（タブの外形＋0.5＝Y±44.6、z' 分割面〜11.1）
import sys, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build123d import *
from build123d.topology import Shape
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
T = math.radians(7); W, D = 241.2, 92.0; HF = 15.6 / math.cos(T) + 2.0; HB = HF + D * math.tan(T)
TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
case = import_step(f'{ROOT}/new_case/envoy40_v2/envoy40_case.step')
loc = TOP.to_local_coords(case)           # 上面の座標へ（z_local＝0 が上の縁）
def sec(shape, x):
    s = BRepAlgoAPI_Section(shape.wrapped, gp_Pln(gp_Pnt(x, 0, 0), gp_Dir(1, 0, 0))); s.Build()
    out = []
    for e in Shape.cast(s.Shape()).edges():
        n = max(2, int(e.length / 0.05)); out.append([(e.position_at(i / n).Y, e.position_at(i / n).Z + 16.6) for i in range(n + 1)])
    return out
def zp_desk(y, zp):   # プレート基準 (y, z') → 机からの高さ（手前の外の端の目安に使う）
    return None
fig, axs = plt.subplots(1, 2, figsize=(16, 8.5))
for ax, (x, lab) in zip(axs, ((38.1, 'タブの所（X=38.1）'), (25.0, 'タブの間（X=25）'))):
    for pl_ in sec(loc, x): ax.plot([p[0] for p in pl_], [p[1] for p in pl_], color='#333', lw=1.2)
    tab = abs(x - 38.1) < 5
    ax.add_patch(plt.Rectangle((-38.1, 9.1), 76.2, 1.5, fc='#9ab', ec='k', lw=0.6, label='プレート（ベースのまま）'))
    if tab:
        for s in (-1, 1):
            ax.add_patch(plt.Rectangle((s * 38.1, 9.1), s * 6.0, 1.5, fc='#9ab', ec='k', lw=0.6))
            ax.add_patch(plt.Rectangle((s * 38.6, 6.6), s * 6.0, 4.5, fc='none', ec='#c33', lw=1.0, ls='--', label='タブのポケット（ベースと同じ）' if s < 0 else None))
            ax.plot([s * 41.1] * 2, [6.6, 15.1], color='#c33', lw=0.8, ls=':')
    ax.add_patch(plt.Rectangle((-37.575, 4.0), 75.15, 1.6, fc='#7a7', ec='k', lw=0.6, label='PCB'))
    for zp, c, l in ((6.6, '#1f77b4', "分割 z'6.6（ベース）"), (5.96, '#d62728', "分割 z'5.96（手前の継ぎ目を斜めの折れ目に合わせる）")):
        ax.axhline(zp, color=c, lw=1.0, ls='-.', label=l)
    ax.set_aspect('equal'); ax.grid(alpha=0.25); ax.set_title(lab, fontsize=12); ax.set_xlabel("Y（プレート基準）"); ax.set_ylabel("z'")
    ax.set_xlim(-50, 50); ax.set_ylim(-14, 19)
axs[0].legend(loc='lower center', fontsize=9, ncol=2)
fig.suptitle('envoy40 の断面（プレート基準の向き）。黒＝ケース（今は1つの部品）。手前が左、奥が右', fontsize=13)
fig.tight_layout(); fig.savefig(OUTPNG, dpi=110); print('saved')
