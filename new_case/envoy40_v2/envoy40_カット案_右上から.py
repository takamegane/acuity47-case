# envoy40 のカット案（envoy40_カット案_比較.py の V0〜V3）を、右手前の斜め上から見た俯瞰図（2026-11-30 本人の依頼）
#   色：左右の斜め＝オレンジ、手前・奥の斜め＝青（垂直な面から切り替わる所から）。全体を明るめに（本人の依頼）
#   使い方：python new_case/envoy40_v2/envoy40_カット案_右上から.py <リポジトリのルート> <出力png> [カメラの向き x,y,z（既定 1,-1.25,0.95＝右手前の上から）]
import sys, os, shutil, importlib.util
import pyvista as pv
import numpy as np
from build123d import *
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
VEC = tuple(float(v) for v in sys.argv[3].split(',')) if len(sys.argv) > 3 else (1.0, -1.25, 0.95)
spec = importlib.util.spec_from_file_location('cut', f'{ROOT}/new_case/envoy40_v2/envoy40_カット案_比較.py'); cut = importlib.util.module_from_spec(spec); spec.loader.exec_module(cut)
def colored(m):
    # 切り替わりから色分け：左右の斜め＝オレンジ、手前・奥の斜め＝青、それ以外＝ケースの色
    #   中の奥の壁（上面に垂直なので nz≒−0.12）は斜めと間違えないよう、nz＜−0.18 だけを斜めとする（76° の斜めは nz≒−0.24）
    mm = m.compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=True)
    n = mm.cell_data['Normals']
    col = np.tile(np.array([175, 185, 192], dtype=np.uint8), (mm.n_cells, 1))   # 明るめ（本人の依頼）
    down = n[:, 2] < -0.18
    col[down & (np.abs(n[:, 0]) > 0.3) & (np.abs(n[:, 1]) < 0.3)] = (255, 165, 80)
    col[down & (np.abs(n[:, 1]) > 0.3) & (np.abs(n[:, 0]) < 0.3)] = (120, 180, 245)
    mm.cell_data['face'] = col
    return mm
TMP = os.path.join(os.path.dirname(OUTPNG), '_tmpR'); os.makedirs(TMP, exist_ok=True)
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
caps = [ch for ch in asm.children if ch.label == 'Keycaps'][0].moved(Location((0, 0, -16.6))).moved(cut.TOP.location)
pk = os.path.join(TMP, 'caps.stl'); export_stl(Compound(caps.solids()), pk, tolerance=0.03, angular_tolerance=0.2); mk = pv.read(pk)
pl = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(2400, 1700), border=False)
for j, (lab, sp) in enumerate(cut.CASES):
    c, mw = cut.make(sp)
    p = os.path.join(TMP, f'{j}.stl'); export_stl(c, p, tolerance=0.01, angular_tolerance=0.1)
    pl.subplot(j // 2, j % 2)
    pl.add_mesh(colored(pv.read(p)), scalars='face', rgb=True, smooth_shading=False, specular=0.2, ambient=0.35, diffuse=0.75)
    pl.add_mesh(mk.copy(), color='#f2efe8', smooth_shading=True, split_sharp_edges=True, specular=0.15, ambient=0.25)
    pl.add_text(f'{lab}  (min wall {mw:.2f})', font_size=11, color='black')
    pl.view_vector(VEC, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(1.3); pl.set_background('#ffffff')
pl.enable_anti_aliasing('ssaa')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
