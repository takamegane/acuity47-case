# モデリング⑫ 提出版の確認図（形は⑪と同じ）（⑨の確認図と同じ並び。分解図はウェイトを入れる向き＝底面に垂直）
#   使い方：python 'output/⑫提出版_確認図.py' <ROOT> <出力png>
import sys, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pyvista as pv
from build123d import *
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
S7, C7 = math.sin(math.radians(7)), math.cos(math.radians(7))
N = np.array([0, S7, C7]); U = np.array([0, C7, -S7])
def zb(y): return -1.0 - math.tan(math.radians(7)) * (y + 46.6)

A = {c.label: c for c in import_step(f'{ROOT}/output/ACUITY47_step12_assembly.step').children}
def get(prefix): return Compound(next(v for k, v in A.items() if k.startswith(prefix)).solids())
def mesh(s, tol=0.05):
    v, f = s.tessellate(tol, 0.3)
    return pv.PolyData(np.array([[p.X, p.Y, p.Z] for p in v]), np.hstack([[3, *t] for t in f]))
def desk(m):
    z0 = (-46.6) * S7 + (-1.0) * C7
    m = m.copy(); m.rotate_x(7.0, point=(0, 0, 0), inplace=True); m.translate((0, 0, -z0 + 1.7), inplace=True); return m
M = {'bot': mesh(get('Bottom_case'), 0.03), 'w': mesh(get('Weight'), 0.02), 'sc': mesh(get('WeightScrews'), 0.02),
     'f': mesh(get('RubberFeet'), 0.02), 'top': mesh(get('Top_case')), 'caps': mesh(get('Keycaps'), 0.2)}
BOT, WC, SC, FC, TOP, CAP = '#e9c49a', '#9ea3a8', '#3a3a3a', '#262626', '#8fb3d9', '#d4d5d4'
def shot(actors, cam, size=(1600, 760), zoom=1.0, par=True):
    p = pv.Plotter(off_screen=True, window_size=size, lighting='three lights'); p.set_background('#ffffff')
    for m, c in actors:
        p.add_mesh(m, color=c, specular=0.2); p.add_mesh(m.extract_feature_edges(35), color='#333333', line_width=1)
    p.camera_position = cam
    if par: p.enable_parallel_projection()
    p.camera.zoom(zoom); img = p.screenshot(return_img=True); p.close(); return img
ctr = np.array([0, 0, zb(0)])
wu, su = M['w'].copy(), M['sc'].copy(); wu.translate(tuple(30 * N), inplace=True); su.translate((0, 0, 55), inplace=True)
I = [('① 全体：裏から（左右が逆、上が奥）。175.0×31.3・角R1.6\n    余白：左右31.3・手前38.7・奥23.9（黄金比）。ネジは見えない',
      shot([(M['bot'], BOT), (M['w'], WC), (M['f'], FC)], [tuple(ctr - 500 * N), tuple(ctr), tuple(U)], zoom=1.6)),
     ('② 全体：机に置いた状態・右斜め前から（キーキャップ付き）',
      shot([(desk(M[k]), c) for k, c in (('bot', BOT), ('w', WC), ('f', FC), ('top', TOP), ('caps', CAP))], [(330, -300, 120), (0, 0, 10), (0, 0, 1)], zoom=1.0, par=False)),
     ('③ 全体：分解図（ウェイトは底面に垂直な向きに入れる＝窓の壁と平行。30ずらした。ネジは55上）',
      shot([(M['bot'], BOT), (wu, WC), (su, SC)], [(170, -260, 260), (0, 0, 0), (0, 0, 1)], zoom=1.05, par=False)),
     ('④ 全体：ケースの中（上から）。ウェイトの上の面＝中の床、ケーブル溝はウェイトに続く',
      shot([(M['bot'], BOT), (M['w'], WC), (M['sc'], SC)], [(0, 0, 500), (0, 0, 0), (0, 1, 0)], zoom=1.6)),
     ('⑤ 詳細：右の耳（上から）。M3×4皿ネジ×2。耳の前後のすき間0.5（⑩は0.25）',
      shot([(M['bot'], BOT), (M['w'], WC), (M['sc'], SC)], [(90, 8.25, 300), (90, 8.25, 0), (0, 1, 0)], (900, 760), zoom=4.2)),
     ('⑥ 詳細：右手前の角（斜め手前の下から）。引っ込み0.5、すき間0.2',
      shot([(M['bot'], BOT), (M['w'], WC)], [tuple(np.array([80.0, -8.2, zb(-8.2)]) + np.array([22, -30, -22])), (80.0, -8.2, zb(-8.2)), (0, 0, 1)], (900, 760), zoom=1.0, par=False))]
fig = plt.figure(figsize=(22, 40))
gs = fig.add_gridspec(6, 2, height_ratios=[1, 1, 1, 0.75, 0.75, 0.75])
for (t, im), g in zip(I, [gs[0, 0], gs[0, 1], gs[1, 0], gs[1, 1], gs[2, 0], gs[2, 1]]):
    ax = fig.add_subplot(g); ax.imshow(im); ax.axis('off'); ax.set_title(t, loc='left', fontsize=13)
def sec(ax, normal, origin, h, xl, yl, title):
    for k, col, lw in (('bot', '#b5651d', 1.4), ('w', '#333333', 2.0), ('sc', 'tab:blue', 1.6)):
        s = M[k].slice(normal=normal, origin=origin)
        for i in range(s.n_cells):
            c = s.get_cell(i).points; ax.plot(c[:, h], c[:, 2], color=col, lw=lw)
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal'); ax.grid(alpha=.3); ax.set_ylabel("z'"); ax.set_title(title, loc='left', fontsize=13)
ax = fig.add_subplot(gs[3, :]); sec(ax, 'x', (-60, 0, 0), 1, (-48, 48), (-13, 8), '⑦ 断面 X=-60（前後方向）。茶＝ボトム、黒＝ウェイト。ウェイトは中の床（z\'1.0）から、底面の0.5手前まで'); ax.set_xlabel('Y（奥が+）')
ax = fig.add_subplot(gs[4, :]); sec(ax, 'x', (93.5, 0, 0), 1, (-48, 48), (-13, 8), '⑧ 断面 X=93.5（右の耳の2本のネジを通る）。青＝M3×4皿ネジ。下穴2.8・ネジ山2.2（手前の穴の下：平らな底で2.10–2.26）'); ax.set_xlabel('Y（奥が+）')
ax = fig.add_subplot(gs[5, :]); sec(ax, 'y', (0, -1.25, 0), 0, (60, 120), (-8, 3), '⑨ 断面 Y=-1.25（左右方向、右手前のネジを通る）。耳（厚み2.495・張り出し12）がケースの棚に載る'); ax.set_xlabel('X')
fig.suptitle('モデリング12 提出版（形は11と同じ）：ウェイト約336 g（密度7.9とした推測）。耳の前後のすき間0.5、ウェイトのネジ M3×4、下穴2.8、ウェイトの裏の縁C0.2\n'
             'ネジはウィルコ UF-0304（+皿 φ6×1.75、皿の角度90°は推測）。窓・ウェイトの公差は2D図面で指定', fontsize=16)
fig.tight_layout(rect=(0, 0, 1, 0.975)); fig.savefig(OUTPNG, dpi=66)
