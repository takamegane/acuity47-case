# モデリング⑤ 外側の面取りの大きさの比較（エッジ感を残す薄い面取り）
#   上段：トップの枠の右手前の角（外の縦の角・上面の外と内の縁）に面取りを付けた見え方（pyvista）
#   下段：分割面（トップとボトムの継ぎ目）の断面。ネジ穴の余裕（片側0.2）で上下が最大0.2ずれたときの見え方
import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
import pyvista as pv
from build123d import *
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False

def corner(c, kind='C'):
    blk = Box(14, 14, 10, align=(Align.MAX, Align.MIN, Align.MIN)).moved(Location((118.8, -46.6, 6.6)))
    hole = Box(20, 20, 12, align=(Align.MAX, Align.MIN, Align.MIN)).moved(Location((114.8, -38.6, 6.0)))
    s = blk - hole
    if c > 0:
        es = [e for e in s.edges() if (abs(e.center().Z - 16.6) < 1e-6) or
              (e.geom_type == GeomType.LINE and abs(e.center().X - 118.8) < 1e-6 and abs(e.center().Y + 46.6) < 1e-6)]
        # 内の縁の縦の角（内側の入隅）は面取りしない＝凹の角なので除く
        es = [e for e in es if not (abs(e.center().X - 114.8) < 1e-6 and abs(e.center().Y + 38.6) < 1e-6 and e.length > 5)]
        s = chamfer(es, c) if kind == 'C' else fillet(es, c)
    return s

def poly(shape, tol=0.005):
    pts, faces, n0 = [], [], 0
    for f in shape.faces():
        try: v, t = f.tessellate(tol, 0.1)
        except Exception: continue
        pts += [[p.X, p.Y, p.Z] for p in v]; faces += [[3, a + n0, b + n0, c + n0] for a, b, c in t]; n0 += len(v)
    return pv.PolyData(np.array(pts), np.array(faces).ravel())

def render(shape, size=(700, 600)):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background('white')
    m = poly(shape).clean()
    p.add_mesh(m, color='#c8ccd0', smooth_shading=False, specular=0.6, specular_power=20)
    p.add_mesh(m.extract_feature_edges(20, boundary_edges=False, non_manifold_edges=False), color='#333333', line_width=1)
    f = (116.0, -43.0, 14.0)
    p.camera_position = [(f[0] + 30, f[1] - 40, f[2] + 32), f, (0, 0, 1)]
    p.enable_parallel_projection(); p.camera.parallel_scale = 7.5
    img = p.screenshot(return_img=True); p.close(); return img

OPTS = [('面取りなし（ピン角）', 0, 'C'), ('C0.2（糸面）', 0.2, 'C'), ('C0.3', 0.3, 'C'), ('C0.5', 0.5, 'C'), ('R0.5（丸み）', 0.5, 'R')]
fig = plt.figure(figsize=(20, 11))
gs = fig.add_gridspec(2, 5, height_ratios=[1.0, 0.85])
for i, (t, c, k) in enumerate(OPTS):
    ax = fig.add_subplot(gs[0, i]); ax.imshow(render(corner(c, k))); ax.axis('off'); ax.set_title(t, fontsize=13)

# 下段：分割面の断面（外の壁、拡大）。左＝分割面に面取りなし、右＝分割面に C0.3
def seam(ax, c, title, shift=0.2):
    # ボトム（下）とトップ（上）の外面、トップが外へ shift ずれた場合
    yb, yt = 0.0, shift
    bot = [(yb - 3, -2), (yb, -2), (yb, -c), (yb - c, 0), (yb - 3, 0)] if c else [(yb - 3, -2), (yb, -2), (yb, 0), (yb - 3, 0)]
    top = [(yt - 3, 0), (yt - c, 0), (yt, c), (yt, 2), (yt - 3, 2)] if c else [(yt - 3, 0), (yt, 0), (yt, 2), (yt - 3, 2)]
    ax.add_patch(mp.Polygon(bot, fc='#f0c9a0', ec='k')); ax.add_patch(mp.Polygon(top, fc='#bcd3ea', ec='k'))
    ax.set_xlim(-1.6, 1.4); ax.set_ylim(-1.3, 1.3); ax.set_aspect('equal'); ax.grid(alpha=.2)
    ax.set_title(title, loc='left', fontsize=12)
    ax.text(0.45, 0.9, 'トップ', fontsize=10); ax.text(0.45, -1.0, 'ボトム', fontsize=10)
    ax.annotate('', xy=(0, 0.55 if not c else 0.6), xytext=(shift, 0.55 if not c else 0.6), arrowprops=dict(arrowstyle='<->', lw=0.9, color='tab:red'))
    ax.text(0.25, 0.45, f'ずれ {shift}', fontsize=9, color='tab:red')
    ax.set_xlabel('外側 →（mm）')
seam(fig.add_subplot(gs[1, 0:2]), 0, '継ぎ目に面取りなし：上下が0.2ずれると段差がそのまま見える／ずれがなければ一本の線')
seam(fig.add_subplot(gs[1, 2:4]), 0.3, '継ぎ目の両側に C0.3：小さなV溝になり、0.2のずれは溝の中に隠れる')
ax = fig.add_subplot(gs[1, 4]); ax.axis('off')
ax.text(0, 0.95, '見る場所（上段）', fontsize=11, fontweight='bold', va='top')
ax.text(0, 0.86, 'トップの枠の右手前の角\n・外の縦の角\n・上面の外の縁\n・上面の内の縁（キーキャップ側）\nを同じ大きさで面取り', fontsize=10, va='top')
ax.text(0, 0.40, '大きさの目安（実寸）', fontsize=11, fontweight='bold', va='top')
ax.text(0, 0.31, 'C0.2：光が当たると細い線に見える程度\nC0.3：細い光の線。触ると角が当たらない\nC0.5：はっきりした斜めの面\nR0.5：やわらかい丸み（エッジ感は弱まる）', fontsize=10, va='top')
fig.suptitle('外側の面取りの大きさの比較（上段は角の約15mm四方を拡大。下段は継ぎ目の断面を拡大）', fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(sys.argv[1], dpi=90)
