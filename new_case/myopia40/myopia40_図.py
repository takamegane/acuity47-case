# myopia40 の確認図：左手前の上から／真後ろ（envoy_24 と同じ向き）／左の端から真横／裏（envoy_19 と同じような向き）
#   色：左右の斜め＝オレンジ、手前・奥の斜め＝青、それ以外＝灰色
#   使い方：python new_case/myopia40/myopia40_図.py <myopia40 のフォルダ> <出力png>
import sys, os, shutil
import pyvista as pv
from build123d import *
DIR, OUTPNG = sys.argv[1], sys.argv[2]
TMP = os.path.join(DIR, '_tmp'); os.makedirs(TMP, exist_ok=True)
COL = {'case': '#3a4a50'}
import numpy as np
def colored(m):
    # 面の向きで色分け（本人の依頼 2026-11-30）：左右の斜め＝オレンジ、手前・奥の斜め＝青、それ以外＝灰色
    mm = m.compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=True)
    n = mm.cell_data['Normals']
    col = np.tile(np.array([200, 204, 210], dtype=np.uint8), (mm.n_cells, 1))
    down = n[:, 2] < -0.05
    col[down & (np.abs(n[:, 0]) > 0.3) & (np.abs(n[:, 1]) < 0.3)] = (235, 120, 40)
    col[(n[:, 2] < -0.3) & (np.abs(n[:, 1]) > 0.3) & (np.abs(n[:, 0]) < 0.3)] = (70, 130, 200)   # 中の奥の壁（7°傾き、nz≒−0.12）は除く
    mm.cell_data['face'] = col
    return mm
meshes = []
for nm in COL:
    s = import_step(os.path.join(DIR, f'myopia40_{nm}.step'))
    p = os.path.join(TMP, nm + '.stl'); export_stl(s, p, tolerance=0.01, angular_tolerance=0.1)
    meshes.append((pv.read(p), COL[nm]))
views = [('Front-left, above', (-0.9, -1.4, 1.0), 1.25), ('Back (like envoy_24)', (0.0, 1.0, 0.18), 1.35),
         ('Left end', (-1.0, 0.0, 0.0), 2.2), ('Bottom (like envoy_19)', (-0.6, -0.9, -0.9), 1.2)]
pl = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(2200, 1400), border=False)
for i, (lab, vec, zm) in enumerate(views):
    pl.subplot(i // 2, i % 2)
    for m, col in meshes:
        pl.add_mesh(colored(m), scalars='face', rgb=True, smooth_shading=False, specular=0.2)
    pl.add_text(lab, font_size=12, color='black')
    pl.view_vector(vec, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(zm)
    pl.set_background('#f2f0ec')
pl.enable_anti_aliasing('ssaa')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
