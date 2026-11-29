# モデリング⑩ ネジをウィルコの実物の寸法にした確認図（断面）。使い方：python 'output/⑩ネジ_確認図.py' <ROOT> <出力png>
import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build123d import *
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
A = {c.label: c for c in import_step(f'{ROOT}/output/ACUITY47_step10_assembly.step').children}
def get(p): return Compound(next(v for k, v in A.items() if k.startswith(p)).solids())
COL = {'Bottom_case': '#b5651d', 'Top_case': '#3a78c2', 'Weight_SUS': '#333333', 'PCB_v1': '#2a9d3a', 'TopPlate_R1': '#8a8a8a',
       'TheFly': '#9b4dca', 'NylonWashers': '#e377c2', 'WeightScrews': '#d62728', 'FlyScrews': '#d62728', 'TabScrews': '#d62728', 'CaseScrews_M2x10': '#d62728'}
def sec(ax, plane, h, xl, yl, title):
    for k, c in COL.items():
        s = get(k) & plane
        if s is None: continue
        for e in s.edges():
            pts = np.array([[p.X, p.Y, p.Z] for p in (e.position_at(t / 40) for t in range(41))])
            ax.plot(pts[:, h], pts[:, 2], color=c, lw=1.6 if 'Screws' in k else 1.1)
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_title(title, loc='left', fontsize=12); ax.set_ylabel("z'")
thin = lambda n, o: Box(400, 0.001, 100).moved(Location(o)) if n == 'y' else Box(0.001, 400, 100).moved(Location(o))
fig, axs = plt.subplots(2, 2, figsize=(18, 13))
sec(axs[0, 0], thin('x', (93.5, 0, 0)), 1, (-5, 22), (-6, 3), 'ウェイト：M3×5 +皿 UF-0305（φ6×1.75）。断面 X=93.5\n頭の上の面は0.1沈む（縁0.25と仮定）。ネジの先から下穴の底まで0.395')
sec(axs[0, 1], thin('y', (0, 33.722, 0)), 0, (3, 16), (-7, 5), 'Fly：M2×5 +なべ U-0205（φ3.5×1.3）。断面 Y=33.722\nPCBとのすき間 0.95→0.75')
sec(axs[1, 0], thin('y', (0, -41.1, 0)), 0, (88, 102), (5, 16), 'タブ：M2×5 +なべ U-0205（φ3.5×1.3）。断面 Y=-41.1')
sec(axs[1, 1], thin('y', (0, -42.6, 0)), 0, (18, 32), (-5, 12), 'ケース手前：M2×10 +なべ U-0210（φ3.5×1.3）。断面 Y=-42.6\n（奥のM2×16は別の店で買う。頭は φ4.0×1.6 の仮のまま）')
for a in axs.flat: a.set_xlabel('')
fig.suptitle('モデリング⑩ ネジをウィルコの実物の寸法に（赤＝ネジ、茶＝ボトム、青＝トップ、黒＝ウェイト、緑＝PCB、紫＝Fly）\n寸法は wilco.jp の商品ページの表による。皿の角度はページに記載がなく90°と仮定（推測）', fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(OUTPNG, dpi=70)
