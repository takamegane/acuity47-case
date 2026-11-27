# モデリング⑥ 案4（USBの窓をケースに垂直にまっすぐ0.3内側へ延ばす）の全体図
#   ① ボトムケース全体 ② その場所（Flyあり） ③ Flyなし ④ 窓の口を内側から正面に ⑤ 窓の高さの断面 ⑥ 外側（背面）から見たUSBの開口
#   使い方：python 'output/⑥USB窓_案4_全体図.py' <ROOT> <出力png> <作業フォルダ>
import sys, pyvista as pv, matplotlib
from build123d import *
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG, TMP = sys.argv[1:4]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
bot = D['Bottom_case']; top = D['Top_case']
fly = Compound(D['TheFly_DaughterBoard_V4_2_v1'].solids())
pl0 = Plane(origin=(0, 38.3, -2.655), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
bot = bot - extrude(pl0 * RectangleRounded(9.34, 3.56, 1.45), 39.6 - 38.3)
clip = Box(40, 22, 30).moved(Location((0, 38, -2)))
cut = Box(40, 22, 20).moved(Location((0, 38, -2.655 - 10)))
back = Box(40, 14, 40).moved(Location((0, 42, 0)))
def mesh(shp, n):
    f = f'{TMP}/a4_{n}.stl'; export_stl(shp, f, tolerance=0.01, angular_tolerance=0.1); return pv.read(f)
M = dict(bot=mesh(bot, 'bot'), top=mesh(top, 'top'), fly=mesh(fly, 'fly'), botc=mesh(bot & clip, 'botc'), cut=mesh(bot & cut, 'cut'),
         back=mesh(bot & back, 'back'), topb=mesh(top & back, 'topb'))
OR, BL, GR = '#e6b07a', '#8fb3d9', '#2f6b3a'
def shot(items, cam, box=None):
    p = pv.Plotter(off_screen=True, window_size=(1000, 760)); p.set_background('white')
    for m, col, op in items: p.add_mesh(m, color=col, opacity=op)
    if box is not None: p.add_mesh(pv.Box(box).extract_all_edges(), color='red', line_width=4)
    p.camera.position, p.camera.focal_point, p.camera.up = cam
    img = p.screenshot(None, return_img=True); p.close(); return img
imgs = [
    ('① ボトムケース全体。赤い枠＝USBの開口のすぐ内側（奥の中央）', shot([(M['bot'], OR, 1)], ((90, -150, 170), (0, 8, -4), (0, 0, 1)), box=(-16, 16, 26, 47, -6, 2))),
    ('② 赤い枠の中。Flyを付けた状態（緑＝Fly、半透明）', shot([(M['botc'], OR, 1), (M['fly'], GR, 0.55)], ((0, 8, 32), (0, 37, -2.5), (0, 0, 1)))),
    ('③ 同じ場所、Flyを外した状態。奥の壁の下に窓（楕円）', shot([(M['botc'], OR, 1)], ((0, 8, 32), (0, 37, -2.5), (0, 0, 1)))),
    ('④ 窓を内側から正面に見た図。楕円の口がそのまま抜ける', shot([(M['botc'], OR, 1)], ((0, 26, 4.0), (0, 39.0, -2.6), (0, 0, 1)))),
    ('⑤ 窓の高さ（z\'=-2.65）で水平に切った断面。窓の左右の端に薄い肉がない', shot([(M['cut'], OR, 1)], ((0, 18, 26), (0, 38.5, -3.5), (0, 0, 1)))),
    ('⑥ 外側（背面）から見たUSBの開口（青＝トップケース）。外から見た形は今と同じ', shot([(M['back'], OR, 1), (M['topb'], BL, 1)], ((0, 85, 8), (0, 46.6, -1.0), (0, 0, 1)))),
]
fig, axs = plt.subplots(3, 2, figsize=(20, 23))
for ax, (t, img) in zip(axs.flat, imgs):
    ax.imshow(img); ax.axis('off'); ax.set_title(t, loc='left', fontsize=12.5)
fig.suptitle('案4：USBの窓（9.34×3.56 角R1.45）をケースに垂直にまっすぐ0.3内側へ延ばす（ポケットB・Flyの基板座は変えない）', fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.975)); fig.savefig(OUTPNG, dpi=80)
