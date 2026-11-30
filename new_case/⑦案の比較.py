# new_case ⑦ 斜めの削りを大きくする案の比較（ゴム足なし、2026-11-30）
#   使い方：python new_case/⑦案の比較.py <出力png>
#   外形だけの簡単なモデル（角・縁はピン角、上面の開口＝内径229.6×77.2・R1.5、z'10.6まで）。机に置いた向き
#   内径・縁の高さ z'16.6・傾き7°・底面の面（y=-46.6 で z'=-1.0 を通る面）は同じ。壁を厚くする案は外の面だけ外へ出す
#   斜めの大きさの上限（Claude の計算）：
#     前後：ネジ（Y±40.6、座繰りφ4.0）の座繰りの外の端は内の面から4.0 → d ≦ 前後の壁の厚さ − 4.5
#     左右：空洞の手前の端（Y−38.6）の床は2.98、床2.0以上 → 内の面（X±114.8）での斜めの高さ h·(1 − 左右の壁/d) ≦ 0.98
#     奥の中央：USB の外の座繰りの下の端 z'−6.935 → 奥の底の縁から h ＜ その高さ
import sys, math, os, shutil
import pyvista as pv
from build123d import *
OUTPNG = sys.argv[1]; TMP = os.path.join(os.path.dirname(OUTPNG), '_tmp7'); os.makedirs(TMP, exist_ok=True)
S7, C7, T7 = math.sin(math.radians(7)), math.cos(math.radians(7)), math.tan(math.radians(7))
BOT = Plane(origin=(0, -46.6, -1.0), x_dir=(1, 0, 0), z_dir=(0, S7, C7)); NB = Vector(0, -S7, -C7)
def case(ts, tf, d, h):
    W, D = 229.6 + 2 * ts, 77.2 + 2 * tf
    env = extrude(Plane.XY.offset(-30) * Rectangle(W, D), 46.6) & (BOT * Box(800, 800, 100, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    bf = [f for f in env.faces() if (f.normal_at() - NB).length < 1e-6][0]
    env = chamfer(bf.outer_wire().edges(), length=d, length2=h, reference=bf)
    return env - extrude(Plane.XY.offset(10.6) * RectangleRounded(229.6, 77.2, 1.5), 10), W, D
CASES = [('A: now 237.6x93.2  d3.5 h5.0', (4, 8, 3.5, 5.0)),
         ('B: 239.6x97.2  d5.5 h5.5', (5, 10, 5.5, 5.5)),
         ('C: 241.6x100.2  d7 h5.5', (6, 11.5, 7.0, 5.5))]
for lab, (ts, tf, d, h) in CASES:
    yb = 38.6 + tf; zback = -1.0 - T7 * (yb + 46.6)
    print(lab, '| front/back d max', tf - 4.5, '| side h at inner face', round(h * max(0, 1 - ts / d), 2), '(<=0.98)',
          '| USB margin', round(-6.935 - (zback + h), 2))
views = [((-1.0, 0.0, 0.0), 1.9), ((-0.6, -1.0, 0.10), 1.1), ((0.0, 1.0, 0.10), 1.3)]
pl = pv.Plotter(off_screen=True, shape=(len(views), len(CASES)), window_size=(2100, 1500), border=False)
for j, (lab, args) in enumerate(CASES):
    env, W, D = case(*args)
    p = os.path.join(TMP, f'{j}.stl'); export_stl(env.rotate(Axis.X, 7), p, tolerance=0.02, angular_tolerance=0.1); m = pv.read(p)
    for i, (vec, zm) in enumerate(views):
        pl.subplot(i, j)
        pl.add_mesh(m.copy(), color='#c9ccd1', smooth_shading=True, split_sharp_edges=True, specular=0.3)
        pl.add_mesh(m.extract_feature_edges(feature_angle=35, boundary_edges=False, non_manifold_edges=False, manifold_edges=False), color='#444444', line_width=1)
        if i == 0: pl.add_text(lab, font_size=11, color='black')
        pl.view_vector(vec, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(zm); pl.set_background('white')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
