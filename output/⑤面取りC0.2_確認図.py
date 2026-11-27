# モデリング⑤ 外側の面取り C0.2 を入れたstep5のデータで、右手前の角・継ぎ目・底面の縁を描いた図（pyvista）
import sys, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pyvista as pv
from build123d import import_step, Box, Location
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT = sys.argv[1]
top = import_step(f'{ROOT}/output/ACUITY47_step5_top.step'); bot = import_step(f'{ROOT}/output/ACUITY47_step5_bottom.step')
def poly(shape, tol=0.004):
    pts, faces, n0 = [], [], 0
    for f in shape.faces():
        try: v, t = f.tessellate(tol, 0.1)
        except Exception: continue
        if not t: continue
        pts += [[p.X, p.Y, p.Z] for p in v]; faces += [[3, a + n0, b + n0, c + n0] for a, b, c in t]; n0 += len(v)
    return pv.PolyData(np.array(pts), np.array(faces).ravel())
def render(items, cam, scale, size=(900, 760)):
    p = pv.Plotter(off_screen=True, window_size=size); p.set_background('white')
    for s, col in items:
        m = poly(s).clean()
        p.add_mesh(m, color=col, smooth_shading=False, specular=0.5, specular_power=20)
        p.add_mesh(m.extract_feature_edges(20, boundary_edges=False, non_manifold_edges=False), color='#333333', line_width=1)
    p.camera_position = cam; p.enable_parallel_projection(); p.camera.parallel_scale = scale
    img = p.screenshot(return_img=True); p.close(); return img
C = Box(10, 10, 40).moved(Location((113.8, -41.6, 2)))        # 右手前の角 X 108.8〜118.8、Y -46.6〜-36.6
T, B = top & C, bot & C
views = [('1. 右手前の角を斜め上から（上面の外の縁・内の縁、外の縦の角）', [(T, '#9cb9d9'), (B, '#d9a066')], [(140, -70, 40), (116, -44, 14), (0, 0, 1)], 4.0),
         ('2. 継ぎ目（分割面 z\'=6.6）を横から拡大：上下の C0.2 で小さなV溝', [(T, '#9cb9d9'), (B, '#d9a066')], [(116, -120, 6.6), (116, -46.6, 6.6), (0, 0, 1)], 1.6),
         ('3. 右手前の角を斜め下から（底面の縁、縦の角）', [(T, '#9cb9d9'), (B, '#d9a066')], [(140, -75, -40), (116, -44, -1.5), (0, 0, 1)], 4.0),
         ('4. 継ぎ目の角を斜めから拡大', [(T, '#9cb9d9'), (B, '#d9a066')], [(140, -70, 14), (118.8, -46.6, 6.6), (0, 0, 1)], 1.6)]
fig, axs = plt.subplots(2, 2, figsize=(15, 13))
for ax, (t, items, cam, sc) in zip(axs.ravel(), views):
    ax.imshow(render(items, cam, sc)); ax.set_title(t, loc='left', fontsize=12); ax.axis('off')
fig.suptitle('外側の面取り C0.2（step5のデータ。青＝トップ、橙＝ボトム）', fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(sys.argv[2], dpi=90)
