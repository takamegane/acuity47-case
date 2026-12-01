# envoy40 の組立の図（PCB スナップ8個・タブなしのプレート。Fly なし）（2026-11-30）
#   使い方：python new_case/envoy40_v2/envoy40_組立_図.py <リポジトリのルート> <出力png>
#   1 外観（右手前の上から）／2 ケースを半透明、キーキャップとスイッチを外して（スナップ・プレート・PCB が見える）
#   3 スナップの所（X=95.25）で切った断面を右から／4 右奥のスナップの拡大（ケース半透明）
#   色：ケース＝灰、PCB＝緑、プレート＝青灰、スナップ＝オレンジ、スイッチ＝黒、キーキャップ＝クリーム
import sys, os, math, shutil
import pyvista as pv
from build123d import *
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
TMP = os.path.join(os.path.dirname(OUTPNG), '_tmpAs'); os.makedirs(TMP, exist_ok=True)
case = import_step(f'{ROOT}/new_case/envoy40_v2/envoy40_case.step')
D = case.bounding_box().size.Y
T = math.radians(7); HB = case.bounding_box().max.Z; HF = HB - D * math.tan(T)   # 高さはケースの bbox から求める（床の深さが変わっても合うように）
TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
def to_desk(s): return s.moved(Location((0, 0, -16.6))).moved(TOP.location)
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
parts = {'case': [case]}
for ch in asm.children:
    if ch.label == 'PCB_v1':
        sols = ch.solids(); board = max(sols, key=lambda s: s.volume)
        parts['pcb'] = [to_desk(board)]; parts['pcbparts'] = [to_desk(s) for s in sols if s is not board]
    if ch.label == 'Switches': parts['sw'] = [to_desk(s) for s in ch.solids()]
    if ch.label == 'Keycaps': parts['caps'] = [to_desk(s) for s in ch.solids()]
    if ch.label == 'Stabilizer_2U': parts['stab'] = [to_desk(s) for s in ch.solids()]
plate = import_step(f'{ROOT}/new_case/envoy40_v2/envoy40_plate_タブなし.step')
parts['plate'] = [to_desk(plate.moved(Location((0, 0, 9.1 - plate.bounding_box().min.Z))))]
snap = import_step(f'{ROOT}/new_case/envoy40_v2/支給/PCBsnap.step'); sb = snap.bounding_box()
snap = snap.moved(Location((-sb.center().X, -sb.center().Y, -sb.min.Z))).moved(Location((0, -0.25, 1.0)))
parts['snap'] = [to_desk(snap.moved(Location((x, sy * 37.575, 0), (0, 0, 0 if sy > 0 else 180)))) for x in (-95.25, -38.1, 38.1, 95.25) for sy in (1, -1)]
M = {}
for k, v in parts.items():
    p = os.path.join(TMP, k + '.stl'); export_stl(Compound(v), p, tolerance=0.02, angular_tolerance=0.15); M[k] = pv.read(p)
COL = {'case': '#c4cbd0', 'pcb': '#3f8f4f', 'pcbparts': '#2b2b2b', 'plate': '#8fa3b8', 'snap': '#ff8c1a', 'sw': '#303030', 'caps': '#f2efe8', 'stab': '#555555'}
def add(pl, keys, case_opacity=1.0, clip=None):
    for k in keys:
        m = M[k]
        if clip is not None: m = m.clip(normal=clip[0], origin=clip[1], invert=True)   # 切った面より −X 側を残す（右から断面を見る）
        if m.n_points == 0: continue
        pl.add_mesh(m, color=COL[k], smooth_shading=True, split_sharp_edges=True, specular=0.2, ambient=0.3, diffuse=0.8,
                    opacity=case_opacity if k == 'case' else 1.0)
# スナップ（右奥 X=95.25）の机の向きでの中心
sx, sy = 95.25, 37.575
p_snap = TOP.from_local_coords(Vector(sx, sy, 3.0 - 16.6))
pl = pv.Plotter(off_screen=True, shape=(2, 2), window_size=(2600, 1800), border=False)
pl.subplot(0, 0); add(pl, ['case', 'plate', 'caps', 'sw']); pl.add_text('1  Assembled (front-right, above)', font_size=11, color='black')
pl.view_vector((1.0, -1.25, 0.95), viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(1.25)
pl.subplot(0, 1); add(pl, ['case', 'pcb', 'pcbparts', 'plate', 'snap', 'stab'], case_opacity=0.25)
pl.add_text('2  Case transparent, no keycaps/switches: plate (blue-grey), PCB (green), 8 snaps (orange)', font_size=10, color='black')
pl.view_vector((0.6, -1.0, 1.3), viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(1.25)
pl.subplot(1, 0); add(pl, ['case', 'pcb', 'pcbparts', 'plate', 'snap', 'sw', 'caps', 'stab'], clip=((1, 0, 0), (p_snap.X, 0, 0)))
pl.add_text('3  Section at X=95.25 (snap), seen from the right', font_size=11, color='black')
pl.view_vector((1, 0, 0), viewup=(0, 0, 1)); pl.reset_camera(); pl.enable_parallel_projection(); pl.camera.parallel_scale = 32
pl.subplot(1, 1); add(pl, ['case', 'pcb', 'pcbparts', 'plate', 'snap'], case_opacity=0.3)
pl.add_text('4  Back-right snap (case transparent)', font_size=11, color='black')
pl.camera.focal_point = (p_snap.X, p_snap.Y, p_snap.Z); pl.camera.position = (p_snap.X + 35, p_snap.Y + 45, p_snap.Z + 40); pl.camera.up = (0, 0, 1)
for i in range(2):
    for j in range(2):
        pl.subplot(i, j); pl.set_background('#ffffff')
pl.enable_anti_aliasing('ssaa')
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
