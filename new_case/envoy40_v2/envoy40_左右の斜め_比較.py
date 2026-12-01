# envoy40 の左右の端の斜めの比較（2026-11-30）。前後の斜めは 7（45°）のまま、左右だけ変える
#   使い方：python new_case/envoy40_v2/envoy40_左右の斜め_比較.py <出力png>
#   d＝底面を外の縁から削る幅、h＝外の面を底から削る高さ。左右の壁は 5.8 なので d を大きくすると空洞に当たる → d は 4 前後で h を大きくする
import sys, math, os, shutil
import pyvista as pv
from build123d import *
OUTPNG = sys.argv[1]; TMP = os.path.join(os.path.dirname(OUTPNG), '_tmpS'); os.makedirs(TMP, exist_ok=True)
W, D = 241.2, 92.0; T = math.radians(7); HF = 15.6 / math.cos(T) + 2.0; HB = HF + D * math.tan(T)
TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
def make(sd, sh, fb=7.0):
    c = extrude(Rectangle(W, D), HB + 10) & (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MAX)))
    bf = [f for f in c.faces() if f.normal_at().Z < -0.999][0]
    c = chamfer([e for e in bf.outer_wire().edges() if abs(abs(e.center().X) - W / 2) < 1e-6], length=sd, length2=sh, reference=bf)
    bf = [f for f in c.faces() if f.normal_at().Z < -0.999][0]
    c = chamfer([e for e in bf.outer_wire().edges() if abs(abs(e.center().Y) - D / 2) < 1e-6], fb)
    return c - extrude(TOP * Pos(0, 0, 1.0) * RectangleRounded(229.6, 77.2, 1.5), -(15.6 + 1.0))
CASES = [('Now: side d7 h7', (7, 7)), ('Side d4 h12', (4, 12)), ('Side d3.8 h16.7', (3.8, HF - 1.0))]
views = [((0.55, 1.0, 0.45), 1.15), ((1.0, 0.0, 0.0), 2.0), ((-0.6, -1.0, 0.15), 1.1)]   # 右奥の上から（envoy_16 に近い）／右の端から真横／左手前の低い所から
pl = pv.Plotter(off_screen=True, shape=(len(views), len(CASES)), window_size=(2100, 1500), border=False)
for j, (lab, args) in enumerate(CASES):
    p = os.path.join(TMP, f'{j}.stl'); export_stl(make(*args), p, tolerance=0.01, angular_tolerance=0.1); m = pv.read(p)
    for i, (vec, zm) in enumerate(views):
        pl.subplot(i, j)
        pl.add_mesh(m.copy(), color='#d9dadc', smooth_shading=True, split_sharp_edges=True, specular=0.3)
        pl.add_mesh(m.extract_feature_edges(feature_angle=30, boundary_edges=False, non_manifold_edges=False, manifold_edges=False), color='#555555', line_width=1)
        if i == 0: pl.add_text(lab, font_size=12, color='black')
        pl.view_vector(vec, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(zm); pl.set_background('#f2e3dc')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
