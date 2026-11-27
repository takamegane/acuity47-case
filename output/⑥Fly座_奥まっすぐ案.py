# モデリング⑥ 案5（本人提案）：Flyの基板座の奥側を、基板の外形（S字の丸み）に沿わせず、耳の外側からケースに垂直（Y方向）にまっすぐ奥の壁まで削る
#   直線：X±12.286（耳の外形＋0.5の一番外側、Y 33.722 で耳の丸みに接する）から Y 38.6（奥の内壁）まで。奥の角 R1.5
#   深さは基板座と同じ（z' -1.495 から 1.0）→ 基板を支える座の面は減らない
#   ＋案4（USBの窓をまっすぐ0.3内側へ延ばす。ポケットBの深い所の薄い肉を消す）
#   使い方：python 'output/⑥Fly座_奥まっすぐ案.py' <ROOT> <出力png> <作業フォルダ>
import sys, pyvista as pv, matplotlib
from build123d import *
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG, TMP = sys.argv[1:4]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
bot = D['Bottom_case']
fly = Compound(D['TheFly_DaughterBoard_V4_2_v1'].solids())
BOARD_BOTTOM, FLOOR_TOP = -1.495, 1.0
win = extrude(Plane(origin=(0, 38.3, -2.655), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * RectangleRounded(9.34, 3.56, 1.45), 1.3)
bot4 = bot - win
XS, Y0, Y1, R = 12.286, 33.722, 38.6, 1.5
with BuildSketch(Plane.XY.offset(BOARD_BOTTOM)) as sk:
    with Locations((0, (Y0 + Y1) / 2)): Rectangle(2 * XS, Y1 - Y0)
    fillet([v for v in sk.vertices() if abs(v.Y - Y1) < 1e-6], R)
rect = extrude(sk.sketch, FLOOR_TOP + 0.01 - BOARD_BOTTOM)
bot5 = bot4 - rect
print('removed by straight cut', round(bot4.volume - bot5.volume, 3), 'solids', len(bot5.solids()))
# 基板座の面（z'=-1.495 の面）のうち、基板の真下の部分の面積が変わらないこと
src = import_step(f'{ROOT}/base/top_mount_case_v3.step')
_fl = [c for c in src.children if 'Fly' in c.label][0]
_bd = max(_fl.solids(), key=lambda s: s.bounding_box().size.X * s.bounding_box().size.Y if s.bounding_box().size.Z < 1.7 else 0)
_bf = sorted([f for f in _bd.faces() if f.geom_type == GeomType.PLANE and f.normal_at().Z < -0.99], key=lambda f: -f.area)[0]
board_fp = extrude(_bf.moved(Location((0, 0, BOARD_BOTTOM - 0.05 - _bf.center().Z))), 0.1)
def seat_area(b):
    fs = [f for f in b.faces() if f.geom_type == GeomType.PLANE and abs(f.bounding_box().min.Z - BOARD_BOTTOM) < 1e-3
          and abs(f.bounding_box().max.Z - BOARD_BOTTOM) < 1e-3 and f.bounding_box().min.Y > 25]
    return sum((f & board_fp).area if (f & board_fp) else 0 for f in fs)
# Flyとのすき間
print('Fly gap now', round(fly.distance_to(bot4), 3), 'case5', round(fly.distance_to(bot5), 3))
clip = Box(40, 22, 30).moved(Location((0, 38, -2)))
def mesh(shp, n):
    f = f'{TMP}/c5_{n}.stl'; export_stl(shp, f, tolerance=0.01, angular_tolerance=0.1); return pv.read(f)
M = dict(b4=mesh(bot4 & clip, 'b4'), b5=mesh(bot5 & clip, 'b5'), fly=mesh(fly, 'fly'))
def shot(items, cam, par=None):
    p = pv.Plotter(off_screen=True, window_size=(1000, 700)); p.set_background('white')
    for m, col, op in items:
        p.add_mesh(m, color=col, opacity=op)
        if col == OR: p.add_mesh(m.extract_feature_edges(35), color='#222222', line_width=1.5)
    p.camera.position, p.camera.focal_point, p.camera.up = cam
    if par: p.enable_parallel_projection(); p.camera.parallel_scale = par
    img = p.screenshot(None, return_img=True); p.close(); return img
OR, GR = '#e6b07a', '#2f6b3a'
TOPV = ((0, 33.5, 80), (0, 33.5, 0), (0, 1, 0))
OBL = ((0, 8, 32), (0, 37, -2.5), (0, 0, 1))
rows = [('真上から（Flyなし）', [], TOPV, 9.5), ('真上から（Flyあり、緑＝半透明）', [('fly', GR, 0.45)], TOPV, 9.5), ('手前の上から（Flyなし）', [], OBL, None)]
fig, axs = plt.subplots(3, 2, figsize=(20, 21))
for r, (t, extra, cam, par) in enumerate(rows):
    for c, (k, name) in enumerate((('b4', '今の形（＋案4）：奥の丸みが基板の外形に沿う'), ('b5', '案5（＋案4）：耳の外側からまっすぐ奥の壁まで'))):
        items = [(M[k], OR, 1.0)] + [(M[e], col, op) for e, col, op in extra]
        axs[r, c].imshow(shot(items, cam, par)); axs[r, c].axis('off'); axs[r, c].set_title(f'{name}\n{t}', loc='left', fontsize=12.5)
fig.suptitle('Flyの基板座の奥側：基板の外形に沿わせず、ケースに垂直にまっすぐ削る案（深さは基板座と同じ。基板を支える面は減らない）', fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.975)); fig.savefig(OUTPNG, dpi=80)
