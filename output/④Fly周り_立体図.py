# モデリング④ Flyの基板座まわりを、いくつかの角度から見た立体図（Fusionで見られないとき用）
#   使い方：python 'output/④Fly周り_立体図.py' <ROOT> <出力png>   描画は pyvista（VTK）、文字入れは matplotlib
import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pyvista as pv
from build123d import import_step, Box, Location
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT = sys.argv[1]
a = import_step(f'{ROOT}/output/ACUITY47_step4_assembly.step'); D = {c.label: c for c in a.children}
bot = D['Bottom_case']
fly = list(D[[k for k in D if 'Fly' in k and 'Screw' not in k][0]].solids())
scr = list(D['FlyScrews_M2x5_button'].solids())
def cut(shapes, box):
    out = []
    for s in shapes:
        r = s & box
        if r and r.volume > 1e-6: out.append(r)
    return out
REG = Box(50, 34, 30).moved(Location((0, 32, -2)))                     # X±25、Y 15〜49
XPOS = Box(25, 34, 30).moved(Location((12.5, 32, -2)))                 # X≥0（X=0の断面）
YBACK = Box(50, 49 - 33.722, 30).moved(Location((0, (49 + 33.722) / 2, -2)))   # Y≥33.722（取付穴の中心の断面）
chunk = bot & REG

def poly(shape, tol=0.02):
    pts, faces, n0 = [], [], 0
    for f in shape.faces():
        try: v, t = f.tessellate(tol, 0.2)
        except Exception: continue
        if not t: continue
        pts += [[p.X, p.Y, p.Z] for p in v]
        faces += [[3, a + n0, b + n0, c + n0] for a, b, c in t]; n0 += len(v)
    return pv.PolyData(np.array(pts), np.array(faces).ravel()) if pts else None

CASE, FLY, SCR = '#d9a066', '#3c8c50', '#333333'
def render(items, cam, parallel=False, size=(1100, 820)):   # parallel：False か 平行投影の半分の高さ(mm)
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background('white')
    for shapes, col, op in items:
        for s in shapes:
            m = poly(s)
            if m is None: continue
            m = m.clean()
            p.add_mesh(m, color=col, opacity=op, smooth_shading=False, specular=0.2)
            if col == CASE:
                p.add_mesh(m.extract_feature_edges(25, boundary_edges=False, non_manifold_edges=False, manifold_edges=False), color='black', line_width=1)
    p.camera_position = cam
    if parallel:
        p.enable_parallel_projection(); p.camera.parallel_scale = parallel
    img = p.screenshot(return_img=True); p.close(); return img

F = (0, 33, -2)
def at(d, f=F, up=(0, 0, 1)): return [tuple(np.add(f, d)), f, up]
views = [
    ('1. Flyなし：手前の斜め上から', [([chunk], CASE, 1)], at((-35, -55, 55))),
    ('2. Flyあり：同じ角度（緑＝Fly、黒＝固定ネジ）', [([chunk], CASE, 1), (fly, FLY, 1), (scr, SCR, 1)], at((-35, -55, 55))),
    ('3. Flyなし：真上から（耳の形に沿った基板座の壁）', [([chunk], CASE, 1)], at((0, 0, 120), f=(0, 33, -2), up=(0, 1, 0)), 11),
    ('4. Flyあり：真上から（Flyを半透明。基板と壁の隙間0.5）', [([chunk], CASE, 1), (fly, FLY, 0.55), (scr, SCR, 1)], at((0, 0, 120), f=(0, 33, -2), up=(0, 1, 0)), 11),
    ('5. Flyあり：右の耳の拡大（手前の斜め上から）', [([chunk], CASE, 1), (fly, FLY, 1), (scr, SCR, 1)], at((-14, -26, 24), f=(9, 32, -1))),
    ('6. Flyあり：中央（X=0）で切った断面（左から見る）', [([bot & XPOS & REG], CASE, 1), (cut(fly, XPOS), FLY, 1), (cut(scr, XPOS), SCR, 1)], at((-80, -8, 12), f=(0, 36, -4)), 9),
    ('7. Flyあり：取付穴の中心（Y=33.7）で切った断面（手前から見る）', [([bot & YBACK & REG], CASE, 1), (cut(fly, YBACK), FLY, 1), (cut(scr, YBACK), SCR, 1)], at((0, -80, 8), f=(0, 34, -3)), 10),
    ('8. ケースの外、奥の斜めから（USBの座繰りと窓）', [([chunk], CASE, 1), (fly, FLY, 1)], at((25, 60, 15), f=(0, 40, -3))),
]
fig, axs = plt.subplots(4, 2, figsize=(18, 27))
for ax, v in zip(axs.ravel(), views):
    title, items, cam = v[:3]; par = v[3] if len(v) > 3 else False
    ax.imshow(render(items, cam, par)); ax.set_axis_off(); ax.set_title(title, fontsize=13, loc='left')
fig.suptitle('ACUITY47 モデリング④ Flyの基板座のまわり（当て面：基板の外形から全周0.5）  切り出し範囲 X±25・Y 15-49', fontsize=15)
fig.tight_layout(rect=(0, 0, 1, 0.985)); fig.savefig(sys.argv[2], dpi=90)
