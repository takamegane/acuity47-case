# new_case ⑤ envoy_step1 の確認図（机に置いた向き）：左手前の上から／左の端から真横／左手前の低い所から／裏から
#   使い方：python new_case/⑤envoy_step1_確認図.py <リポジトリのルート> <出力png>
import sys, os, shutil
import pyvista as pv
from build123d import *
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.path.dirname(OUTPNG), '_tmp5'); os.makedirs(TMP, exist_ok=True)
parts = [('top', '#b9c4d0'), ('bottom', '#d9c2a8'), ('weight', '#8d9096')]
meshes = []
for nm, col in parts:
    s = import_step(f'{ROOT}/new_case/ACUITY47_envoy_step1_{nm}.step').rotate(Axis.X, 7)
    p = os.path.join(TMP, nm + '.stl'); export_stl(s, p, tolerance=0.02, angular_tolerance=0.1)
    meshes.append((pv.read(p), col))
views = [('Front-left, above', (-1.0, -1.3, 0.9), 1.15), ('Left end (side profile)', (-1.0, 0.0, 0.0), 1.9),
         ('Front-left, low', (-0.6, -1.0, 0.10), 1.1), ('Bottom', (-0.5, -0.6, -1.0), 1.15)]
pl = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(2000, 1300), border=False)
for i, (lab, vec, zm) in enumerate(views):
    pl.subplot(i // 2, i % 2)
    for m, col in meshes:
        pl.add_mesh(m.copy(), color=col, smooth_shading=True, split_sharp_edges=True, specular=0.3)
        pl.add_mesh(m.extract_feature_edges(feature_angle=35, boundary_edges=False, non_manifold_edges=False, manifold_edges=False), color='#333333', line_width=1)
    pl.add_text(lab, font_size=12, color='black')
    pl.view_vector(vec, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(zm)
    pl.set_background('white')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
