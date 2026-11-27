# モデリング⑦ ゴム足（3M CS-101 ドーム形 φ7.9×2.2）の確認図：全体図と、変更前（⑥ φ10×2.0）との比較
#   使い方：python 'output/⑦ゴム足_確認図.py' <ROOT> <出力png>
import sys, math, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pyvista as pv
from build123d import *
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
TH = math.radians(7)

def load(stage):
    a = import_step(f'{ROOT}/output/ACUITY47_{stage}_assembly.step')
    return {c.label: c for c in a.children}

def mesh(shape, tol=0.05):
    v, f = shape.tessellate(tol, 0.3)
    pts = np.array([[p.X, p.Y, p.Z] for p in v])
    faces = np.hstack([[3, *t] for t in f])
    return pv.PolyData(pts, faces)

def desk(m):
    # 机に置いた向き：X軸まわりに+7°、底面（y=-46.6, z'=-1.0 を通る面）をZ=0へ
    z0 = (-46.6) * math.sin(TH) + (-1.0) * math.cos(TH)
    m = m.copy(); m.rotate_x(7.0, point=(0, 0, 0), inplace=True); m.translate((0, 0, -z0), inplace=True)
    return m

D6, D7 = load('step6'), load('step7')
feet6 = [v for k, v in D6.items() if k.startswith('RubberFeet')][0]
feet7 = [v for k, v in D7.items() if k.startswith('RubberFeet')][0]
M = {}
M['bot7'] = mesh(D7['Bottom_case'], 0.03); M['bot6'] = mesh(D6['Bottom_case'], 0.03)
M['top7'] = mesh(D7['Top_case'])
M['f7'] = mesh(feet7, 0.01); M['f6'] = mesh(feet6, 0.01)
M['caps'] = mesh(D7['Keycaps'], 0.2); M['plate'] = mesh(D7['TopPlate_R1'])

BOT, TOP, FOOT, CAP = '#e6b07a', '#8fb3d9', '#262626', '#d4d5d4'
imgs = []
def shot(actors, cam, size=(1400, 800), zoom=1.0, par=True):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background('#ffffff')
    for m, col, op in actors:
        p.add_mesh(m, color=col, opacity=op, smooth_shading=False, specular=0.2)
        p.add_mesh(m.extract_feature_edges(35), color='#333333', line_width=1)
    p.camera_position = cam
    if par: p.enable_parallel_projection()
    p.camera.zoom(zoom)
    img = p.screenshot(return_img=True); p.close(); return img

# ① 全体：下から見た図（⑦）
imgs.append(('① 全体：裏から見た図（⑦）。黒＝ゴム足 4か所（中心 X±108.7・Y±36.5、⑤で決めた位置のまま）',
             shot([(M['bot7'], BOT, 1), (M['f7'], FOOT, 1)], [(0, 0, -600), (0, 0, 0), (0, 1, 0)], (1400, 700), zoom=2.4)))
# ② 全体：机に置いた状態を斜め下から
imgs.append(('② 全体：机に置いた向き・斜め後ろの下から',
             shot([(desk(M['bot7']), BOT, 1), (desk(M['top7']), TOP, 1), (desk(M['f7']), FOOT, 1)],
                  [(250, 260, -160), (0, 0, 10), (0, 0, 1)], zoom=1.3, par=False)))
# ③ 全体：机に置いた状態の横から（キーキャップ付き）
side = [(desk(M['bot7']), BOT, 1), (desk(M['top7']), TOP, 1), (desk(M['f7']), FOOT, 1), (desk(M['caps']), CAP, 1)]
imgs.append(('③ 全体：机に置いた向き・右から（キーキャップ付き）', shot(side, [(600, 0, 12), (0, 0, 12), (0, 0, 1)], (1400, 500), zoom=4.5)))

# ④⑤ 詳細：手前右の足のまわり 斜め下から（⑥と⑦）
cam = [(108.7 + 25, -36.5 - 30, -60), (108.7, -36.5, -6), (0, 0, 1)]
def clip(m): return m.clip_box([95, 122, -50, -24, -20, 10], invert=False)
imgs.append(('④ 変更前（⑥）：φ10×厚さ2.0（円柱形、仮のモデル）・座繰りφ10.5×0.5',
             shot([(clip(M['bot6']), BOT, 1), (M['f6'].clip_box([95, 122, -50, -24, -20, 10], invert=False), FOOT, 1)], cam, (900, 700), 1.0, False)))
imgs.append(('⑤ 変更後（⑦）：ドーム形 φ7.9×高さ2.2・座繰りφ8.4×0.5',
             shot([(clip(M['bot7']), BOT, 1), (M['f7'].clip_box([95, 122, -50, -24, -20, 10], invert=False), FOOT, 1)], cam, (900, 700), 1.0, False)))
# ⑥ 座繰りだけ（ゴム足なし）⑦
imgs.append(('⑥ 変更後（⑦）の座繰り（ゴム足を外した状態）', shot([(clip(M['bot7']), BOT, 1)], cam, (900, 700), 1.0, False)))

# ⑦ 断面：X=108.7 の断面（机に置いた向き）手前の足、⑥と⑦を重ねて
def sec(m, x=108.7):
    s = desk(m).slice(normal='x', origin=(x, 0, 0))
    return s
fig = plt.figure(figsize=(20, 26))
gs = fig.add_gridspec(5, 6, height_ratios=[1.0, 1.15, 0.6, 0.95, 1.1])
pos = [gs[0, 0:6], gs[1, 0:6], gs[2, 0:6], gs[3, 0:2], gs[3, 2:4], gs[3, 4:6]]
for (t, im), g in zip(imgs, pos):
    ax = fig.add_subplot(g); ax.imshow(im); ax.axis('off'); ax.set_title(t, loc='left', fontsize=13)

for k, (yl, title) in enumerate([((-50, -22), '⑦ 断面（X=108.7、机に置いた向き）手前の足'), ((22, 50), '⑧ 断面（X=108.7、机に置いた向き）奥の足')]):
    ax = fig.add_subplot(gs[4, 3 * k:3 * k + 3])
    for m, col, lw, lab in ((M['bot6'], '#c8c8c8', 1.0, None), (M['bot7'], '#b5651d', 1.6, 'ボトム（⑦）'),
                            (M['f6'], '#7fa7d9', 1.2, '⑥ ゴム足 φ10×2.0（仮）'), (M['f7'], '#111111', 1.8, '⑦ ゴム足 φ7.9×2.2')):
        s = sec(m)
        first = True
        for i in range(s.n_cells):
            c = s.get_cell(i).points
            ax.plot(c[:, 1], c[:, 2], color=col, lw=lw, label=lab if first else None); first = False
    ax.axhline(-1.5, color='#7fa7d9', lw=1, ls='--', label='⑥ 机の面（底面から1.5下）')
    ax.axhline(-1.7, color='#2a7', lw=1.2, ls='--', label='⑦ 机の面（底面から1.7下）')
    ax.set_xlim(*([-48, -30] if k == 0 else [28, 47])); ax.set_ylim(-2.5, 9 if k == 0 else 15); ax.set_aspect('equal'); ax.grid(alpha=.3)
    ax.set_xlabel('机の上での前後（Y）'); ax.set_ylabel('高さ（Z、ケースの底面＝0）'); ax.legend(loc='upper left', fontsize=10)
    ax.set_title(title + '。薄い灰色＝⑥の座繰り', loc='left', fontsize=13)
fig.suptitle('モデリング⑦ ゴム足を3M CS-101（ドーム形 φ7.9×高さ2.2）に変更。座繰り φ10.5→φ8.4、深さ0.5のまま。ゴム足の出る量 1.5→1.7', fontsize=16)
fig.tight_layout(rect=(0, 0, 1, 0.975)); fig.savefig(OUTPNG, dpi=80)
