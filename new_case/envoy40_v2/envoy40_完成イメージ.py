# envoy40（今の本体 envoy40_case.step）にキーキャップを載せた完成イメージ（右手前の上から・右奥の上から。中身なし）
#   使い方：python new_case/envoy40_v2/envoy40_完成イメージ.py <リポジトリのルート> <出力png>
#   色：ケース＝明るい灰色、左右の斜め＝オレンジ、手前・奥の斜め＝青（垂直な面から切り替わる所から）
#   キーキャップ：output/ACUITY47_step13_assembly.step の「Keycaps」を上面の座標へ移した（上の縁 z'16.6 → 上面）
import sys, os, math, shutil
import numpy as np
import pyvista as pv
from build123d import *
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.path.dirname(OUTPNG), '_tmpF'); os.makedirs(TMP, exist_ok=True)
case = import_step(f'{ROOT}/new_case/envoy40_v2/envoy40_case.step')
bb = case.bounding_box(); D = bb.size.Y
T = math.radians(7); HB = case.bounding_box().max.Z; HF = HB - D * math.tan(T)   # 高さはケースの bbox から求める（床の深さが変わっても合うように）
TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
caps = [ch for ch in asm.children if ch.label == 'Keycaps'][0].moved(Location((0, 0, -16.6))).moved(TOP.location)
pc = os.path.join(TMP, 'c.stl'); export_stl(case, pc, tolerance=0.01, angular_tolerance=0.1)
pk = os.path.join(TMP, 'k.stl'); export_stl(Compound(caps.solids()), pk, tolerance=0.03, angular_tolerance=0.2)
m = pv.read(pc).compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=True)
n = m.cell_data['Normals']; col = np.tile(np.array([175, 185, 192], dtype=np.uint8), (m.n_cells, 1))
down = n[:, 2] < -0.18
col[down & (np.abs(n[:, 0]) > 0.3) & (np.abs(n[:, 1]) < 0.3)] = (255, 165, 80)
col[down & (np.abs(n[:, 1]) > 0.3) & (np.abs(n[:, 0]) < 0.3)] = (120, 180, 245)
m.cell_data['face'] = col
mk = pv.read(pk)
pl = pv.Plotter(off_screen=True, shape=(1, 2), window_size=(2400, 900), border=False)
for j, (lab, vec) in enumerate((('Front-right, above', (1.0, -1.25, 0.95)), ('Back-right, above', (0.9, 1.3, 1.0)))):
    pl.subplot(0, j)
    pl.add_mesh(m.copy(), scalars='face', rgb=True, smooth_shading=False, specular=0.2, ambient=0.35, diffuse=0.75)
    pl.add_mesh(mk.copy(), color='#f2efe8', smooth_shading=True, split_sharp_edges=True, specular=0.15, ambient=0.25)
    pl.add_text(f'envoy40  {bb.size.X:.1f} x {D:.1f}  ({lab})', font_size=11, color='black')
    pl.view_vector(vec, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(1.3); pl.set_background('#ffffff')
pl.enable_anti_aliasing('ssaa')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
