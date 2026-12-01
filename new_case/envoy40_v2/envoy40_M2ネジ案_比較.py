# envoy40 の M2 ネジ（下から留めて見せない）を置くための案の比較図（2026-11-30）
#   使い方：python new_case/envoy40_v2/envoy40_M2ネジ案_比較.py <出力png>
#   案：今／A 手前・奥のベゼルを太く（壁 7.4→11.5、外形の奥行き 92.0→100.2）／B 手前・奥の斜めを小さく（底の幅 7→2.9、高さ 7）／C ネジを斜めの面に出す
#   ネジの座繰り φ4.0（頭 D3.5）を底から描いた（位置の目安：X±25・±104、Y はベースと同じ考え方で内の面から 2.0＝Y±40.6）
#   色：左右の斜め＝オレンジ、手前・奥の斜め＝青、ネジの座繰り＝赤、空洞の床＝暗い灰色、それ以外＝灰色
import sys, math, os, shutil
import numpy as np
import pyvista as pv
from build123d import *
OUTPNG = sys.argv[1]; TMP = os.path.join(os.path.dirname(OUTPNG), '_tmpM'); os.makedirs(TMP, exist_ok=True)
T = math.radians(7); OPEN_W, OPEN_D = 229.6, 77.2; W = 241.2
HF = 15.6 / math.cos(T) + 2.0
def make(wall_fb, fb_d, fb_h, screws):
    D = OPEN_D + 2 * wall_fb; HB = HF + D * math.tan(T)
    TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
    zt0 = (HF + HB) / 2
    c = extrude(Rectangle(W, D), HB + 10) & (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MAX)))
    th = math.radians(76.0)
    for sx in (1, -1):
        u = Vector(0, math.cos(T), math.sin(T)); v = Vector(-sx * math.cos(th), 0, -math.sin(th))
        n = u.cross(v).normalized()
        if n.dot(Vector(sx, 0, -1)) < 0: n = -n
        c = c - (Plane(origin=(sx * W / 2, 0, zt0 - 4.0), x_dir=u, z_dir=n) * Box(2000, 2000, 200, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    bf = [f for f in c.faces() if f.normal_at().Z < -0.999][0]
    c = chamfer([e for e in bf.outer_wire().edges() if abs(e.center().Y) > D / 2 - 8 and abs(e.tangent_at(0.5).X) > 0.99], length=fb_d, length2=fb_h, reference=bf)
    c = c - extrude(TOP * Pos(0, 0, 1.0) * RectangleRounded(OPEN_W, OPEN_D, 1.5), -16.6)
    holes = []
    if screws:
        for sy in (-1, 1):
            for x in (-104, -25, 25, 104):
                y = sy * (OPEN_D / 2 + 2.0)
                holes.append(Cylinder(2.0, 3.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, -0.5))))
        for h in holes: c = c - h
    return c, D
def colored(m, D):
    mm = m.compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=True)
    n = mm.cell_data['Normals']; ctr = mm.cell_centers().points
    col = np.tile(np.array([200, 204, 210], dtype=np.uint8), (mm.n_cells, 1))
    down = n[:, 2] < -0.05
    col[down & (np.abs(n[:, 0]) > 0.3) & (np.abs(n[:, 1]) < 0.3)] = (235, 120, 40)
    col[(n[:, 2] < -0.3) & (np.abs(n[:, 1]) > 0.3) & (np.abs(n[:, 0]) < 0.3)] = (70, 130, 200)
    hole = (ctr[:, 2] < 3.0) & (np.abs(n[:, 2]) < 0.99) & (np.abs(np.abs(ctr[:, 1]) - (OPEN_D / 2 + 2.0)) < 2.2) & \
           np.any([np.abs(np.abs(ctr[:, 0]) - xx) < 2.2 for xx in (25, 104)], axis=0) & (ctr[:, 2] > -0.6)
    hole |= (np.abs(n[:, 2]) > 0.99) & (np.abs(ctr[:, 2] - 2.5) < 0.01)
    col[hole] = (210, 40, 40)
    zt = HF + (ctr[:, 1] + D / 2) * math.tan(T)
    col[(n[:, 2] > 0.9) & (ctr[:, 2] < zt - 2.0)] = (85, 88, 94)   # 空洞の床（上から見たときにベゼルと見分けるため暗く）
    mm.cell_data['face'] = col
    return mm
CASES = [('Now: bezel 7.9, bevel d7 (no screw)', (7.4, 7.0, 7.0, False)),
         ('A: front/back bezel 12 (wall 11.5)', (11.5, 7.0, 7.0, True)),
         ('B: front/back bevel d2.9 h7', (7.4, 2.9, 7.0, True)),
         ('C: screws on the bevel (d7)', (7.4, 7.0, 7.0, True))]
views = [((0, 0, 1), 1.0), ((-0.9, -1.4, 0.9), 1.2), ((-1.0, 0.0, 0.0), 1.9), ((-0.6, -0.8, -1.0), 1.2)]   # 真上／左手前の上から／左の端から真横／裏
pl = pv.Plotter(off_screen=True, shape=(len(views), len(CASES)), window_size=(2800, 2000), border=False)
for j, (lab, args) in enumerate(CASES):
    shp, D = make(*args)
    p = os.path.join(TMP, f'{j}.stl'); export_stl(shp, p, tolerance=0.01, angular_tolerance=0.1); m = colored(pv.read(p), D)
    for i, (vec, zm) in enumerate(views):
        pl.subplot(i, j)
        pl.add_mesh(m.copy(), scalars='face', rgb=True, smooth_shading=False, specular=0.2)
        if i == 0: pl.add_text(f'{lab}\nouter {W:.1f} x {D:.1f}', font_size=10, color='black')
        up = (0, 1, 0) if vec == (0, 0, 1) else (0, 0, 1)
        pl.view_vector(vec, viewup=up); pl.reset_camera(); pl.camera.zoom(zm); pl.set_background('#f2f0ec')
        if vec == (0, 0, 1): pl.enable_parallel_projection()
pl.screenshot(OUTPNG); shutil.rmtree(TMP); print('saved')
