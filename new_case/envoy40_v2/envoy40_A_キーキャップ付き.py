# envoy40 案A（手前・奥のベゼル 12＝壁 11.5、外形 241.2×100.2）にキーキャップを載せた完成イメージ（2026-11-30、本人の依頼。中身はなし）
#   使い方：python new_case/envoy40_v2/envoy40_A_キーキャップ付き.py <リポジトリのルート> <出力フォルダ>
#   ケース：envoy40 の形（左右は帯4・76°、手前・奥は 45°・7、傾き 7°、内径 229.6×77.2）で、手前・奥の壁だけ 11.5 にしたもの（ネジ・分割・USB は描かない）
#   キーキャップ：1つ目のケースの組立データ output/ACUITY47_step13_assembly.step の「Keycaps」（47個、プレート基準 z'。上の縁 z'16.6）を、
#                envoy40 の上面の座標（上の縁＝z_local 0）へそのまま移した（キーの並びと高さの関係はベースと同じ）
#   出力：envoy40_A_キーキャップ付き.png（画像）、envoy40_A_キーキャップ付き.step（ケース＋キーキャップ）
import sys, math, os, shutil
import numpy as np
import pyvista as pv
from build123d import *
ROOT, OUT = sys.argv[1], sys.argv[2]
TMP = os.path.join(OUT, '_tmpA'); os.makedirs(TMP, exist_ok=True)
T = math.radians(7); OPEN_W, OPEN_D = 229.6, 77.2; W = 241.2
WALL_FB = 11.5; D = OPEN_D + 2 * WALL_FB
HF = 15.6 / math.cos(T) + 2.0; HB = HF + D * math.tan(T)
TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
c = extrude(Rectangle(W, D), HB + 10) & (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MAX)))
th = math.radians(76.0)
for sx in (1, -1):
    u = Vector(0, math.cos(T), math.sin(T)); v = Vector(-sx * math.cos(th), 0, -math.sin(th))
    n = u.cross(v).normalized()
    if n.dot(Vector(sx, 0, -1)) < 0: n = -n
    c = c - (Plane(origin=(sx * W / 2, 0, (HF + HB) / 2 - 4.0), x_dir=u, z_dir=n) * Box(2000, 2000, 200, align=(Align.CENTER, Align.CENTER, Align.MIN)))
bf = [f for f in c.faces() if f.normal_at().Z < -0.999][0]
c = chamfer([e for e in bf.outer_wire().edges() if abs(e.center().Y) > D / 2 - 8 and abs(e.tangent_at(0.5).X) > 0.99], 7.0)
case = c - extrude(TOP * Pos(0, 0, 1.0) * RectangleRounded(OPEN_W, OPEN_D, 1.5), -16.6)
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
caps = [ch for ch in asm.children if ch.label == 'Keycaps'][0]
caps = caps.moved(Location((0, 0, -16.6))).moved(TOP.location)     # プレート基準 → 上面の座標 → 机の向き
case.label, caps.label = 'Case_envoy40_A', 'Keycaps'
case.color = Color(0.23, 0.29, 0.31)
export_step(Compound(children=[case, caps], label='envoy40_A_with_keycaps'), os.path.join(OUT, 'envoy40_A_キーキャップ付き.step'))
print(f'outer {W} x {D}, front {HF:.2f} / back {HB:.2f}')
pc = os.path.join(TMP, 'case.stl'); export_stl(case, pc, tolerance=0.01, angular_tolerance=0.1)
pk = os.path.join(TMP, 'caps.stl'); export_stl(Compound(caps.solids()), pk, tolerance=0.03, angular_tolerance=0.2)
mc, mk = pv.read(pc), pv.read(pk)
views = [('Front-left, above', (-0.8, -1.5, 1.0), 1.25), ('Front', (0.0, -1.0, 0.35), 1.3),
         ('Back-right, above', (0.7, 1.2, 0.8), 1.25), ('Right end', (1.0, 0.0, 0.05), 2.0),
         ('Top', (0, 0, 1), 1.15), ('Back (low)', (0.0, 1.0, 0.12), 1.3)]
pl = pv.Plotter(off_screen=True, shape=(3, 2), window_size=(2400, 2100), border=False)
for i, (lab, vec, zm) in enumerate(views):
    pl.subplot(i // 2, i % 2)
    pl.add_mesh(mc.copy(), color='#3a4a50', smooth_shading=True, split_sharp_edges=True, specular=0.3, specular_power=20)
    pl.add_mesh(mk.copy(), color='#e9e5db', smooth_shading=True, split_sharp_edges=True, specular=0.15)
    pl.add_text(lab, font_size=12, color='black')
    up = (0, 1, 0) if vec == (0, 0, 1) else (0, 0, 1)
    pl.view_vector(vec, viewup=up); pl.reset_camera(); pl.camera.zoom(zm); pl.set_background('#f2f0ec')
pl.enable_anti_aliasing('ssaa')
pl.screenshot(os.path.join(OUT, 'envoy40_A_キーキャップ付き.png')); shutil.rmtree(TMP); print('saved')
