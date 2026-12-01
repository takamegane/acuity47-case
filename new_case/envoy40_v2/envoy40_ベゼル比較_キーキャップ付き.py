# envoy40 の手前・奥のベゼルの比較（キーキャップ付き、中身なし。2026-11-30 本人の依頼）
#   使い方：python new_case/envoy40_v2/envoy40_ベゼル比較_キーキャップ付き.py <リポジトリのルート> <出力フォルダ>
#   手前・奥の壁の厚さ＝ネジの通し穴まで 2.0＋座繰りの半径 2.0＋肉 0.5＋斜めの底の幅 d（ネジは Y＝内の面から 2.0、座繰りφ4.0）
#     A：d7（45°）→ 壁 11.5・ベゼル 12・外形 241.2×100.2
#     A2：d5（高さ7、約54°）→ 壁 9.5・ベゼル 10・外形 241.2×96.2
#     A3：d3.5（高さ7、約63°）→ 壁 8.0・ベゼル 8.5・外形 241.2×93.2
#   左右は帯4・76°、傾き7°、内径 229.6×77.2 はどれも同じ。キーキャップは output/ACUITY47_step13_assembly.step の「Keycaps」を上面の座標へ移した
#   出力：envoy40_ベゼル比較_キーキャップ付き.png、案ごとの STEP（envoy40_A2_キーキャップ付き.step など）
import sys, math, os, shutil
import pyvista as pv
from build123d import *
ROOT, OUT = sys.argv[1], sys.argv[2]
TMP = os.path.join(OUT, '_tmpB'); os.makedirs(TMP, exist_ok=True)
T = math.radians(7); OPEN_W, OPEN_D = 229.6, 77.2; W = 241.2
HF = 15.6 / math.cos(T) + 2.0
def make(fb_d, fb_h=7.0):
    wall = 2.0 + 2.0 + 0.5 + fb_d; D = OPEN_D + 2 * wall; HB = HF + D * math.tan(T)
    TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
    c = extrude(Rectangle(W, D), HB + 10) & (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MAX)))
    th = math.radians(76.0)
    for sx in (1, -1):
        u = Vector(0, math.cos(T), math.sin(T)); v = Vector(-sx * math.cos(th), 0, -math.sin(th))
        n = u.cross(v).normalized()
        if n.dot(Vector(sx, 0, -1)) < 0: n = -n
        c = c - (Plane(origin=(sx * W / 2, 0, (HF + HB) / 2 - 4.0), x_dir=u, z_dir=n) * Box(2000, 2000, 200, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    bf = [f for f in c.faces() if f.normal_at().Z < -0.999][0]
    c = chamfer([e for e in bf.outer_wire().edges() if abs(e.center().Y) > D / 2 - 8 and abs(e.tangent_at(0.5).X) > 0.99], length=fb_d, length2=fb_h, reference=bf)
    c = c - extrude(TOP * Pos(0, 0, 1.0) * RectangleRounded(OPEN_W, OPEN_D, 1.5), -16.6)
    return c, TOP, wall, D, HB
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
caps0 = [ch for ch in asm.children if ch.label == 'Keycaps'][0].moved(Location((0, 0, -16.6)))
CASES = [('A', 7.0), ('A2', 5.0), ('A3', 3.5)]
meshes = []
for name, d in CASES:
    case, TOP, wall, D, HB = make(d)
    caps = caps0.moved(TOP.location)
    case.label = f'Case_envoy40_{name}'; case.color = Color(0.23, 0.29, 0.31); caps.label = 'Keycaps'
    if name != 'A':
        export_step(Compound(children=[case, caps], label=f'envoy40_{name}_with_keycaps'), os.path.join(OUT, f'envoy40_{name}_キーキャップ付き.step'))
    pc = os.path.join(TMP, f'{name}_c.stl'); export_stl(case, pc, tolerance=0.01, angular_tolerance=0.1)
    pk = os.path.join(TMP, f'{name}_k.stl'); export_stl(Compound(caps.solids()), pk, tolerance=0.03, angular_tolerance=0.2)
    ang = math.degrees(math.atan2(7.0, d))
    lab = f'{name}: front/back bevel d{d:g} h7 ({ang:.0f} deg)\nbezel {wall + 0.5:.1f}  outer {W} x {D:.1f}  back H {HB:.1f}'
    meshes.append((lab, pv.read(pc), pv.read(pk)))
    print(lab.replace('\n', ' | '))
views = [((-0.8, -1.5, 1.0), 1.2), ((0, 0, 1), 1.1), ((1.0, 0.0, 0.05), 1.9), ((-0.6, -0.9, -0.9), 1.15)]   # 左手前の上から／真上／右の端から真横／裏
pl = pv.Plotter(off_screen=True, shape=(len(views), len(CASES)), window_size=(2700, 2300), border=False)
for j, (lab, mc, mk) in enumerate(meshes):
    for i, (vec, zm) in enumerate(views):
        pl.subplot(i, j)
        pl.add_mesh(mc.copy(), color='#3a4a50', smooth_shading=True, split_sharp_edges=True, specular=0.3, specular_power=20)
        pl.add_mesh(mk.copy(), color='#e9e5db', smooth_shading=True, split_sharp_edges=True, specular=0.15)
        if i == 0: pl.add_text(lab, font_size=10, color='black')
        up = (0, 1, 0) if vec == (0, 0, 1) else (0, 0, 1)
        pl.view_vector(vec, viewup=up); pl.reset_camera(); pl.camera.zoom(zm); pl.set_background('#f2f0ec')
        if vec == (0, 0, 1): pl.enable_parallel_projection()
pl.enable_anti_aliasing('ssaa')
pl.screenshot(os.path.join(OUT, 'envoy40_ベゼル比較_キーキャップ付き.png')); shutil.rmtree(TMP); print('saved')
