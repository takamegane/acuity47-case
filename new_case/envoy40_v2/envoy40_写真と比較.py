# envoy40 と Envoy の写真（envoy_24：真後ろ、envoy_19：裏返した奥の角、envoy_16：右奥の上から）を並べる
#   使い方：python new_case/envoy40_v2/envoy40_写真と比較.py <リポジトリのルート> <出力png>
#   モデルのカメラの向きは目で合わせた
import sys, os, shutil
import pyvista as pv
from build123d import *
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
DIR = f'{ROOT}/new_case/envoy40_v2'; PH = f'{ROOT}/new_case/参考_Envoy/写真'
TMP = os.path.join(DIR, '_tmp2'); os.makedirs(TMP, exist_ok=True)
COL = {'case': '#3a4a50'}
meshes = []
for nm in COL:
    s = import_step(os.path.join(DIR, f'envoy40_{nm}.step'))
    p = os.path.join(TMP, nm + '.stl'); export_stl(s, p, tolerance=0.01, angular_tolerance=0.1)
    meshes.append((pv.read(p), COL[nm]))
rows = [('envoy_24.jpg', (0.0, 1.0, 0.18), 1.35), ('envoy_19.jpg', (-0.9, 0.8, -1.0), 1.15), ('envoy_16.jpg', (0.55, 1.0, 0.45), 1.15)]   # 19 は裏返した奥の角、16 は右奥の上から
pl = pv.Plotter(off_screen=True, shape=(3, 2), window_size=(2000, 2000), border=False)
for r, (ph, vec, zm) in enumerate(rows):
    pl.subplot(r, 0)
    img = pv.read(os.path.join(PH, ph)); w, h = img.dimensions[0], img.dimensions[1]
    plane = pv.Plane(i_size=w, j_size=h); plane.texture_map_to_plane(inplace=True)
    pl.add_mesh(plane, texture=pv.read_texture(os.path.join(PH, ph))); pl.view_xy(); pl.reset_camera(); pl.camera.zoom(1.4)
    pl.add_text('Envoy: ' + ph, font_size=11, color='black')
    pl.subplot(r, 1)
    for m, col in meshes:
        pl.add_mesh(m.copy(), color=col, smooth_shading=True, split_sharp_edges=True, specular=0.25)
    pl.add_text('envoy40', font_size=11, color='black')
    pl.view_vector(vec, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(zm)
for i in range(3):
    for j in range(2):
        pl.subplot(i, j); pl.set_background('#f2f0ec')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
