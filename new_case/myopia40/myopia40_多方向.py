# myopia40（本体 myopia40_case.step）の多方向の図（2026-11-30 本人の依頼）：上・下・前・後・左・右（平行投影）と、斜めからの透視
#   2026-12-01 本人の依頼「なるべく多角からの画像」：周り 8 方向（45° おき）× 目の高さ（仰角 8°）・上から（35°）・下から（−30°）の 24 枚に増やした
#   使い方：python new_case/myopia40/myopia40_多方向.py <リポジトリのルート> <出力png>
#   キーキャップ付き（output/ACUITY47_step13_assembly.step の「Keycaps」を上面の座標へ移した）。ケースは明るい灰色
import sys, os, math, shutil
import pyvista as pv
from build123d import *
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.path.dirname(OUTPNG), '_tmpV'); os.makedirs(TMP, exist_ok=True)
case = import_step(f'{ROOT}/new_case/myopia40/myopia40_case.step')
bb = case.bounding_box(); D = bb.size.Y
T = math.radians(7); HB = case.bounding_box().max.Z; HF = HB - D * math.tan(T)   # 高さはケースの bbox から求める（床の深さが変わっても合うように）
TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
caps = [ch for ch in asm.children if ch.label == 'Keycaps'][0].moved(Location((0, 0, -16.6))).moved(TOP.location)
pc = os.path.join(TMP, 'c.stl'); export_stl(case, pc, tolerance=0.01, angular_tolerance=0.1)
pk = os.path.join(TMP, 'k.stl'); export_stl(Compound(caps.solids()), pk, tolerance=0.03, angular_tolerance=0.2)
mc, mk = pv.read(pc), pv.read(pk)
ORTHO = [('Top', (0, 0, 1), (0, 1, 0)), ('Bottom', (0, 0, -1), (0, -1, 0)), ('Front', (0, -1, 0), (0, 0, 1)),
         ('Back', (0, 1, 0), (0, 0, 1)), ('Left', (-1, 0, 0), (0, 0, 1)), ('Right', (1, 0, 0), (0, 0, 1))]
DIAG = []
AZ = [('Front', 0), ('Front-right', 45), ('Right', 90), ('Back-right', 135), ('Back', 180), ('Back-left', 225), ('Left', 270), ('Front-left', 315)]
for zlab, e in (('eye level 8deg', 8), ('above 35deg', 35), ('below -30deg', -30)):
    for lab, az in AZ:
        ea, aa = math.radians(e), math.radians(az)
        DIAG.append((f'{lab}, {zlab}', (math.cos(ea) * math.sin(aa), -math.cos(ea) * math.cos(aa), math.sin(ea)), (0, 0, 1)))
slots = [(0, c) for c in range(6)] + [(r, c) for r in (1, 2, 3) for c in range(8)]
pl = pv.Plotter(off_screen=True, shape=(4, 8), window_size=(6400, 2800), border=False)
for (lab, vec, up), (r, c) in zip(ORTHO + DIAG, slots):
    pl.subplot(r, c)
    pl.add_mesh(mc.copy(), color='#c4cbd0', smooth_shading=True, split_sharp_edges=True, specular=0.3, specular_power=20, ambient=0.3, diffuse=0.8)
    pl.add_mesh(mk.copy(), color='#f2efe8', smooth_shading=True, split_sharp_edges=True, specular=0.15, ambient=0.25)
    pl.add_text(('Ortho ' if (lab, vec, up) in ORTHO else '') + lab, font_size=10, color='black')
    pl.view_vector(vec, viewup=up); pl.reset_camera()
    if (lab, vec, up) in ORTHO:
        pl.enable_parallel_projection(); pl.camera.parallel_scale = 50 if lab in ('Left', 'Right') else 125   # 外形が枠に収まる大きさ
    else:
        pl.camera.zoom(1.0)
    pl.set_background('#ffffff')
pl.subplot(0, 6); pl.add_text(f'myopia40\nouter {bb.size.X:.1f} x {D:.1f}\nheight front {HF:.2f} / back {HB:.2f}\nbezel L/R 6.0  F/B 7.0\nbevel line z F 8 / B 13 (from desk)\nbevel angle F 75 / B 70 / L/R 60 deg (flat)\nFly: parallel to top (base orientation)', font_size=12, color='black', position='upper_left'); pl.set_background('#ffffff')
pl.subplot(0, 7); pl.set_background('#ffffff')
pl.enable_anti_aliasing('ssaa')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
