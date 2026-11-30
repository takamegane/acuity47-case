# envoy40 のベゼル幅の比較（2026-11-30 本人の依頼）：左右・手前奥（キーの並びの外から）＝ 6・7（本体）／5.5・6.5／5・8／4・8
#   使い方：python new_case/envoy40/envoy40_ベゼル幅_比較.py <リポジトリのルート> <出力png>
#   envoy40.py を ENVOY40_BZ で縁の幅だけ変えて作り、キーキャップを載せて、真上（平行投影）と右手前の上から描く
#   注意：左右の斜め（帯4・76°）は同じなので、左右を細くすると左右の壁が薄くなる（一番薄い所を図に書く）
import sys, os, math, shutil, subprocess, re
import numpy as np
import pyvista as pv
from build123d import *
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.path.dirname(OUTPNG), '_tmpBZ'); os.makedirs(TMP, exist_ok=True)
VARS = [('6,7', 'L/R 6.0  F/B 7.0 (main)'), ('5.5,6.5', 'L/R 5.5  F/B 6.5'), ('5,8', 'L/R 5.0  F/B 8.0'), ('4,8', 'L/R 4.0  F/B 8.0')]
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
caps0 = [ch for ch in asm.children if ch.label == 'Keycaps'][0].moved(Location((0, 0, -16.6)))
T = math.radians(7); HF = 15.6 / math.cos(T) + 2.0
def colored(m):
    m = m.compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=True)
    n = m.cell_data['Normals']; col = np.tile(np.array([175, 185, 192], dtype=np.uint8), (m.n_cells, 1))
    down = n[:, 2] < -0.18
    col[down & (np.abs(n[:, 0]) > 0.3) & (np.abs(n[:, 1]) < 0.3)] = (255, 165, 80)
    col[down & (np.abs(n[:, 1]) > 0.3) & (np.abs(n[:, 0]) < 0.3)] = (120, 180, 245)
    m.cell_data['face'] = col
    return m
rows = []
for bz, lab in VARS:
    d = os.path.join(TMP, bz.replace(',', '_').replace('.', 'p')); os.makedirs(d, exist_ok=True)
    out = subprocess.run([sys.executable, f'{ROOT}/new_case/envoy40/envoy40.py', d], env=dict(os.environ, ENVOY40_BZ=bz), capture_output=True, text=True).stdout
    mw = re.search(r'min wall .*?: ([\d.]+)', out).group(1)
    case = import_step(os.path.join(d, 'envoy40_case.step')); bb = case.bounding_box(); D = bb.size.Y
    HB = HF + D * math.tan(T)
    TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
    pc = os.path.join(d, 'c.stl'); export_stl(case, pc, tolerance=0.01, angular_tolerance=0.1)
    pk = os.path.join(d, 'k.stl'); export_stl(Compound(caps0.moved(TOP.location).solids()), pk, tolerance=0.03, angular_tolerance=0.2)
    rows.append((f'{lab}   outer {bb.size.X:.1f} x {D:.1f}   min wall {mw}', colored(pv.read(pc)), pv.read(pk)))
    print(rows[-1][0])
pl = pv.Plotter(off_screen=True, shape=(len(rows), 2), window_size=(2400, 2900), border=False)
for i, (lab, m, mk) in enumerate(rows):
    for j, vec in enumerate(((0, 0, 1), (1.0, -1.25, 0.95))):
        pl.subplot(i, j)
        pl.add_mesh(m.copy(), scalars='face', rgb=True, smooth_shading=False, specular=0.2, ambient=0.35, diffuse=0.75)
        pl.add_mesh(mk.copy(), color='#f2efe8', smooth_shading=True, split_sharp_edges=True, specular=0.15, ambient=0.25)
        if j == 0: pl.add_text(lab, font_size=11, color='black')
        pl.view_vector(vec, viewup=(0, 1, 0) if vec == (0, 0, 1) else (0, 0, 1)); pl.reset_camera()
        if vec == (0, 0, 1):
            pl.enable_parallel_projection(); pl.camera.parallel_scale = 82   # 3案とも同じ縮尺（左右の端まで入る大きさ）
        else:
            pl.camera.zoom(1.3)
        pl.set_background('#ffffff')
pl.enable_anti_aliasing('ssaa')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
