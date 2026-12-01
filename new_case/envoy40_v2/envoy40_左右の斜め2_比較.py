# envoy40 の左右の斜めの比較・その2：今（h12 一定）と、上の縁から帯を残して下を全部斜めにする案（envoy40_左右の斜め2_形.py）
#   色：左右の斜め＝オレンジ（垂直な面から切り替わる所から下）、手前・奥の斜め＝青、それ以外＝灰色（本人の依頼 2026-11-30）
#   使い方：python new_case/envoy40_v2/envoy40_左右の斜め2_比較.py <リポジトリのルート> <出力png>
import sys, os, shutil, importlib.util
import pyvista as pv
from build123d import *
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.path.dirname(OUTPNG), '_tmpS2'); os.makedirs(TMP, exist_ok=True)
spec = importlib.util.spec_from_file_location('s2', f'{ROOT}/new_case/envoy40_v2/envoy40_左右の斜め2_形.py'); s2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(s2)
import numpy as np
def colored(m):
    # 面の向きで色分け：左右の斜め＝オレンジ、手前・奥の斜め＝青、それ以外＝明るい灰色
    mm = m.compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=True)
    n = mm.cell_data['Normals']
    col = np.tile(np.array([228, 230, 234], dtype=np.uint8), (mm.n_cells, 1))
    down = n[:, 2] < -0.05
    side = down & (np.abs(n[:, 0]) > 0.3) & (np.abs(n[:, 1]) < 0.3)
    fb = (n[:, 2] < -0.3) & (np.abs(n[:, 1]) > 0.3) & (np.abs(n[:, 0]) < 0.3)   # 中の奥の壁（7°傾き、nz≒−0.12）は除く
    col[side] = (235, 120, 40); col[fb] = (70, 130, 200)
    mm.cell_data['face'] = col
    return mm
cases = [('Now: side h12 (const)', import_step(f'{ROOT}/new_case/envoy40_v2/envoy40_case.step')),
         ('Band 3 + 74 deg', s2.make(3, 74)[0]), ('Band 4 + 76 deg', s2.make(4, 76)[0])]
PH = f'{ROOT}/new_case/参考_Envoy/写真'
views = [((0.75, 0.9, -0.9), 1.1), ((0.55, 1.0, 0.45), 1.15), ((1.0, 0.0, 0.0), 2.0)]   # 裏返した右奥の角（envoy_18 に近い）／右奥の上から（envoy_16）／右の端から真横
pl = pv.Plotter(off_screen=True, shape=(len(views), len(cases) + 1), window_size=(2400, 1500), border=False)
for i, ph in enumerate(('envoy_18.jpg', 'envoy_16.jpg', None)):
    pl.subplot(i, 0); pl.set_background('#f2f0ec')
    if ph:
        img = pv.read(os.path.join(PH, ph)); w, h = img.dimensions[0], img.dimensions[1]
        plane = pv.Plane(i_size=w, j_size=h); plane.texture_map_to_plane(inplace=True)
        pl.add_mesh(plane, texture=pv.read_texture(os.path.join(PH, ph))); pl.view_xy(); pl.reset_camera(); pl.camera.zoom(1.4)
        pl.add_text('Envoy: ' + ph, font_size=10, color='black')
for j, (lab, shp) in enumerate(cases):
    p = os.path.join(TMP, f'{j}.stl'); export_stl(shp, p, tolerance=0.01, angular_tolerance=0.1); m = pv.read(p)
    for i, (vec, zm) in enumerate(views):
        pl.subplot(i, j + 1)
        pl.add_mesh(colored(m), scalars='face', rgb=True, smooth_shading=False, specular=0.2)
        pl.add_mesh(m.extract_feature_edges(feature_angle=30, boundary_edges=False, non_manifold_edges=False, manifold_edges=False), color='#666666', line_width=1)
        if i == 0: pl.add_text(lab, font_size=11, color='black')
        pl.view_vector(vec, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(zm); pl.set_background('#f2f0ec')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
