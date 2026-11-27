# モデリング⑤ ケースを留めるネジ（8本）を、step5のデータから描いた立体図（Fusionで見られないとき用）
#   使い方：python 'output/⑤ケース締結ネジ_立体図.py' <ROOT> <出力png>   描画は pyvista（VTK）、文字入れは matplotlib
import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pyvista as pv
from build123d import import_step, Box, Location
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT = sys.argv[1]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
top, bot = D['Top_case'], D['Bottom_case']
scr = list(D['CaseScrews_M2x10_front'].solids()) + list(D['CaseScrews_M2x16_back'].solids())
feet = list(D['RubberFeet_ref_D10'].solids())

def poly(shape, tol=0.03):
    pts, faces, n0 = [], [], 0
    for f in shape.faces():
        try: v, t = f.tessellate(tol, 0.2)
        except Exception: continue
        if not t: continue
        pts += [[p.X, p.Y, p.Z] for p in v]
        faces += [[3, a + n0, b + n0, c + n0] for a, b, c in t]; n0 += len(v)
    return pv.PolyData(np.array(pts), np.array(faces).ravel()) if pts else None
def cut(shapes, box):
    out = []
    for s in shapes:
        r = s & box
        if r and r.volume > 1e-6: out.append(r)
    return out

TOPC, BOTC, SCR = '#9cb9d9', '#d9a066', '#333333'
def render(items, cam, parallel=False, size=(1100, 820)):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background('white')
    for shapes, col, op in items:
        for s in shapes:
            m = poly(s)
            if m is None: continue
            m = m.clean()
            p.add_mesh(m, color=col, opacity=op, smooth_shading=False, specular=0.2)
            if col != SCR:
                p.add_mesh(m.extract_feature_edges(25, boundary_edges=False, non_manifold_edges=False, manifold_edges=False), color='black', line_width=1)
    p.camera_position = cam
    if parallel:
        p.enable_parallel_projection(); p.camera.parallel_scale = parallel
    img = p.screenshot(return_img=True); p.close(); return img
def at(d, f, up=(0, 0, 1)): return [tuple(np.add(f, d)), f, up]

# 奥の右側のネジ（X=25）まわりと、X=25 で切った断面（X≥25 側を残して -X 側から見る）
CR = Box(24, 22, 40).moved(Location((107, -35.6, 2)))           # 右手前の角 X 95〜119、Y -46.6〜-24.6
RB = Box(16, 14, 40).moved(Location((25, 41.6, 2)))           # 奥 X 17〜33、Y 34.6〜48.6
RF = Box(16, 14, 40).moved(Location((25, -41.6, 2)))          # 手前
HX = Box(8, 14, 40).moved(Location((29, 41.6, 2)))            # 奥 X 25〜33（断面）
HXF = Box(8, 14, 40).moved(Location((29, -41.6, 2)))          # 手前 X 25〜33（断面）
views = [
    ('1. 全体を下から（ボトムの底面。ネジの座繰り8か所、ゴム足の座繰り φ10.5 4か所）', [([bot], BOTC, 1)], at((0, -60, -260), (0, 0, -6), up=(0, 1, 0)), 92),
    ('2. 下から：ネジとゴム足を入れた状態（黒＝鍋ネジ φ4.0、ゴム足 φ10 は仮）', [([bot], BOTC, 1), (scr, SCR, 1), (feet, SCR, 1)], at((0, -60, -260), (0, 0, -6), up=(0, 1, 0)), 92),
    ('3. 右手前の角を斜め下から：四隅のネジの座繰り φ4.5 とゴム足の座繰り φ10.5', [([bot & CR], BOTC, 1), ([top & CR], TOPC, 1)], at((25, -45, -40), (110, -40, -2))),
    ('4. 奥のネジの断面（X=25で切って左から見る）', [([bot & HX], BOTC, 1), ([top & HX], TOPC, 1), (cut(scr, HX), SCR, 1)], at((-80, 0, 0), (25, 42.6, 1.5), up=(0, 0, 1)), 16),
    ('5. 手前のネジの断面（X=25、M2×10）', [([bot & HXF], BOTC, 1), ([top & HXF], TOPC, 1), (cut(scr, HXF), SCR, 1)], at((-80, 0, 0), (25, -42.6, 4), up=(0, 0, 1)), 10),
    ('6. 奥のネジの断面（ネジなし：座繰り・通し穴 φ2.4・下穴 φ1.6 深さ6.5）', [([bot & HX], BOTC, 1), ([top & HX], TOPC, 1)], at((-80, 0, 0), (25, 42.6, 1.5), up=(0, 0, 1)), 16),
]
fig, axs = plt.subplots(3, 2, figsize=(16, 19))
for ax, v in zip(axs.ravel(), views):
    title, items, cam = v[0], v[1], v[2]
    ax.imshow(render(items, cam, v[3] if len(v) > 3 else False)); ax.set_title(title, loc='left', fontsize=13); ax.axis('off')
fig.suptitle('モデリング⑤ ケースを留めるネジ（青＝トップ、橙＝ボトム、黒＝ネジ）\nネジ X±25・±114.8（四隅）、手前 M2×10・奥 M2×16、座繰り φ4.5／ゴム足の座繰り φ10.5×0.5、X±108.7・Y±36.5', fontsize=15)
fig.tight_layout(rect=(0, 0, 1, 0.965)); fig.savefig(sys.argv[2], dpi=90)
