# モデリング⑥ USBの窓の横の薄い肉：場所が分かる全体図（ボトムケース全体 → 奥の中央 → 現状と案2）
#   案2：ポケットB（USBシェルの下のポケット）を X±5.8 → X±6.2（角R1.5のまま）
#   使い方：python 'output/⑥USB窓_全体図.py' <ROOT> <出力png> <作業フォルダ>
import sys, pyvista as pv, matplotlib
from build123d import *
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG, TMP = sys.argv[1:4]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
bot = D['Bottom_case']
fly = Compound(D['TheFly_DaughterBoard_V4_2_v1'].solids())
def rr(x0, x1, y0, y1, r, z0, z1):
    return extrude(Plane.XY.offset(z0) * Pos((x0 + x1) / 2, (y0 + y1) / 2) * RectangleRounded(x1 - x0, y1 - y0, r), z1 - z0)
bot2 = bot - rr(-6.2, 6.2, 33.0, 38.6, 1.5, -5.305, 1.01)
clip = Box(40, 22, 30).moved(Location((0, 38, -2)))
def mesh(shp, n):
    f = f'{TMP}/ov_{n}.stl'; export_stl(shp, f, tolerance=0.01, angular_tolerance=0.1); return pv.read(f)
cut = Box(40, 22, 20).moved(Location((0, 38, -2.65 - 10)))     # 窓の高さの中央 z'=-2.65 より下だけ残す（断面を見せる）
M = dict(bot=mesh(bot, 'bot'), fly=mesh(fly, 'fly'), botc=mesh(bot & clip, 'botc'),
         cut1=mesh(bot & cut, 'cut1'), cut2=mesh(bot2 & cut, 'cut2'))
ORANGE, GREEN = '#e6b07a', '#2f6b3a'
def shot(items, cam, marks=(), box=None, size=(1000, 760)):
    pl = pv.Plotter(off_screen=True, window_size=size); pl.set_background('white')
    for m, col, op in items: pl.add_mesh(m, color=col, opacity=op)
    for (x, y, z) in marks:
        pl.add_mesh(pv.Sphere(radius=0.35, center=(x, y, z)), color='red')
    if box is not None:
        pl.add_mesh(pv.Box(box).extract_all_edges(), color='red', line_width=4)
    pos, foc, up, par = cam
    pl.camera.position = pos; pl.camera.focal_point = foc; pl.camera.up = up
    if par: pl.enable_parallel_projection(); pl.camera.parallel_scale = par
    img = pl.screenshot(None, return_img=True); pl.close(); return img
P = [(4.55, 38.58, -2.65), (-4.55, 38.58, -2.65)]
CW = ((0, 18, 26), (0, 38.5, -3.5), (0, 0, 1), None)                 # 断面を手前の上から
CZ = ((3.2, 35.0, 3.0), (4.6, 38.6, -2.9), (0, 0, 1), None)          # 右側の窓の端の拡大
imgs = [
    ('① ボトムケース全体。赤い枠＝該当する場所（奥の中央、USBの開口のすぐ内側）',
     shot([(M['bot'], ORANGE, 1.0)], ((90, -150, 170), (0, 8, -4), (0, 0, 1), None), box=(-16, 16, 26, 47, -6, 2))),
    ('② 赤い枠の中。Flyを付けた状態（緑＝Fly、半透明）。窓は奥の壁の下の方',
     shot([(M['botc'], ORANGE, 1.0), (M['fly'], GREEN, 0.55)], ((0, 8, 32), (0, 37, -2.5), (0, 0, 1), None))),
    ('③ 現状：窓の高さ（z\'=-2.65）で水平に切った断面。赤い点＝薄い肉の場所（左右）',
     shot([(M['cut1'], ORANGE, 1.0)], CW, marks=P)),
    ('④ 案2：同じ断面。ポケットBを左右に0.4ずつ広げる',
     shot([(M['cut2'], ORANGE, 1.0)], CW, marks=P)),
    ('⑤ 現状：右側の窓の端の拡大。ポケットBの丸い角の端が、窓の横で刃のように薄く残る',
     shot([(M['cut1'], ORANGE, 1.0)], CZ)),
    ('⑥ 案2：同じ拡大。丸い角が窓の外側から始まるので、薄い肉がない',
     shot([(M['cut2'], ORANGE, 1.0)], CZ)),
]
fig, axs = plt.subplots(3, 2, figsize=(20, 23))
for ax, (t, img) in zip(axs.flat, imgs):
    ax.imshow(img); ax.axis('off'); ax.set_title(t, loc='left', fontsize=12.5)
fig.suptitle('USBの開口の内側（ボトムケースの奥の中央）。窓＝USBプラグが通る穴（仕切り壁 厚さ1.0）、ポケットB＝USBの金属部分の下の掘り込み', fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.975)); fig.savefig(OUTPNG, dpi=80)
