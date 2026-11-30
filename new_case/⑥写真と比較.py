# new_case ⑥ Envoy の写真（本人提供 2026-11-30、参考_Envoy/写真/）と envoy_step1 を同じ向きで並べる
#   使い方：python new_case/⑥写真と比較.py <リポジトリのルート> <出力png>
#   写真：envoy_24（真後ろ・少し上から）、envoy_19（裏・左手前の角）。モデルは机に置いた向きで、近い向きから描く（カメラの位置は目で合わせた）
import sys, os, shutil
import pyvista as pv
from build123d import *
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.path.dirname(OUTPNG), '_tmp6'); os.makedirs(TMP, exist_ok=True)
meshes = []
for nm, col in (('top', '#3a3d42'), ('bottom', '#34373c'), ('weight', '#b07a5a')):
    s = import_step(f'{ROOT}/new_case/ACUITY47_envoy_step1_{nm}.step').rotate(Axis.X, 7)
    p = os.path.join(TMP, nm + '.stl'); export_stl(s, p, tolerance=0.02, angular_tolerance=0.1)
    meshes.append((pv.read(p), col))
photos = [f'{ROOT}/new_case/参考_Envoy/写真/envoy_24.jpg', f'{ROOT}/new_case/参考_Envoy/写真/envoy_19.jpg']
views = [((0.0, 1.0, 0.12), 1.35), ((-0.55, -0.35, -0.75), 1.0)]
pl = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(2000, 1400), border=False)
for r, (ph, (vec, zm)) in enumerate(zip(photos, views)):
    pl.subplot(r, 0)
    tex = pv.read_texture(ph); im = pv.read(ph); w, h = im.dimensions[0], im.dimensions[1]
    plane = pv.Plane(i_size=w, j_size=h); plane.texture_map_to_plane(inplace=True)
    pl.add_mesh(plane, texture=tex); pl.view_xy(); pl.reset_camera(); pl.camera.zoom(1.4)
    pl.add_text('Envoy photo: ' + os.path.basename(ph), font_size=11, color='black')
    pl.subplot(r, 1)
    for m, col in meshes:
        pl.add_mesh(m.copy(), color=col, smooth_shading=True, split_sharp_edges=True, specular=0.2)
        pl.add_mesh(m.extract_feature_edges(feature_angle=35, boundary_edges=False, non_manifold_edges=False, manifold_edges=False), color='#999999', line_width=1)
    pl.add_text('envoy_step1 (d3.5 h5.0)', font_size=11, color='black')
    pl.view_vector(vec, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(zm)
for i in range(2):
    for j in range(2):
        pl.subplot(i, j); pl.set_background('white')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
