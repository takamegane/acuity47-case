# モデリング⑥ 案6（本人のスケッチ）：中央の深いポケット（今はAとBの2段）を、X±7.5（ケーブル溝と同じ幅）のまっすぐな長方形1つにして奥の壁（Y 38.6）まで削る
#   長方形 X±7.5、Y 29.57〜38.6、角R1.5、深さ z' -5.305（今のポケットの底）から 1.0（床の上面）
#   比較：今／案6／案6＋案5（耳の外側からまっすぐ奥の壁まで、基板座と同じ深さ）
#   使い方：python 'output/⑥Flyポケット_まっすぐ案.py' <ROOT> <出力png> <作業フォルダ>
import sys, pyvista as pv, matplotlib
from build123d import *
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG, TMP = sys.argv[1:4]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
bot = D['Bottom_case']
fly = Compound(D['TheFly_DaughterBoard_V4_2_v1'].solids())
BB, FT, PF = -1.495, 1.0, -5.305
def rr(x0, x1, y0, y1, r, z0, z1):
    return extrude(Plane.XY.offset(z0) * Pos((x0 + x1) / 2, (y0 + y1) / 2) * RectangleRounded(x1 - x0, y1 - y0, r), z1 - z0)
b6 = bot - rr(-7.5, 7.5, 29.57, 38.6, 1.5, PF, FT + 0.01)
with BuildSketch(Plane.XY.offset(BB)) as sk:
    with Locations((0, (33.722 + 38.6) / 2)): Rectangle(2 * 12.286, 38.6 - 33.722)
    fillet([v for v in sk.vertices() if abs(v.Y - 38.6) < 1e-6], 1.5)
b65 = b6 - extrude(sk.sketch, FT + 0.01 - BB)
for n, b in (('今', bot), ('案6', b6), ('案6+案5', b65)):
    print(n, 'vol', round(b.volume, 2), 'solids', len(b.solids()), 'Fly gap', round(fly.distance_to(b), 3))
# 窓の横の薄い肉（X 4.6, Y 38.58, 窓の高さ）
for n, b in (('今', bot), ('案6', b6), ('案6+案5', b65)):
    print(n, 'thin wedge at window present:', b.is_inside(Vector(4.6, 38.58, -2.655)))
clip = Box(40, 22, 30).moved(Location((0, 38, -2)))
def mesh(shp, n):
    f = f'{TMP}/p6_{n}.stl'; export_stl(shp, f, tolerance=0.01, angular_tolerance=0.1); return pv.read(f)
M = {k: mesh(b & clip, k) for k, b in (('now', bot), ('c6', b6), ('c65', b65))}
MF = mesh(fly, 'fly')
OR, GR = '#e6b07a', '#2f6b3a'
def shot(m, cam, par=None, withfly=False):
    p = pv.Plotter(off_screen=True, window_size=(1000, 700)); p.set_background('white')
    p.add_mesh(m, color=OR); p.add_mesh(m.extract_feature_edges(35), color='#222222', line_width=1.5)
    if withfly: p.add_mesh(MF, color=GR, opacity=0.45)
    p.camera.position, p.camera.focal_point, p.camera.up = cam
    if par: p.enable_parallel_projection(); p.camera.parallel_scale = par
    img = p.screenshot(None, return_img=True); p.close(); return img
TOPV = ((0, 33.5, 80), (0, 33.5, 0), (0, 1, 0))
ZOOM = ((8.0, 37.0, 80), (8.0, 37.0, 0), (0, 1, 0))
OBL = ((0, 8, 32), (0, 37, -2.5), (0, 0, 1))
cols = [('now', '今'), ('c6', '案6（スケッチ）：中央のポケットをX±7.5の長方形1つに'), ('c65', '案6＋案5：さらに耳の外側からまっすぐ奥の壁まで')]
rows = [('真上から', TOPV, 9.5, False), ('真上から（Flyあり）', TOPV, 9.5, True), ('右奥の拡大（真上から）', ZOOM, 2.6, False), ('手前の上から', OBL, None, False)]
fig, axs = plt.subplots(4, 3, figsize=(27, 26))
for r, (t, cam, par, wf) in enumerate(rows):
    for c, (k, name) in enumerate(cols):
        axs[r, c].imshow(shot(M[k], cam, par, wf)); axs[r, c].axis('off'); axs[r, c].set_title(f'{name}\n{t}', loc='left', fontsize=13)
fig.suptitle('Flyの下のポケットを、ケースに垂直なまっすぐの壁で削る案', fontsize=16)
fig.tight_layout(rect=(0, 0, 1, 0.98)); fig.savefig(OUTPNG, dpi=70)
