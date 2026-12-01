# envoy40 のケース周りのカット（斜めの削り）の案の比較（2026-11-30）
#   前提（本人決定 2026-11-30）：マウントは gummy o-ring（PCB スナップ）に変更。上下の分割はやめて1つの部品。ケース締結ネジは不要。
#   ベゼルは当初の幅（左右 6.3・手前と奥 7.9＝壁 5.8・7.4、外形 241.2×92.0）。内径 229.6×77.2、空洞の深さ 15.6、傾き 7° はそのまま（マウントは後で決める）
#   使い方：python new_case/envoy40_v2/envoy40_カット案_比較.py <リポジトリのルート> <出力フォルダ>
#   面ごとの削り方：('ch', d, h)＝底の縁を底面の幅 d・外の面の高さ h で斜めに削る／('band', b, θ)＝上の縁から b だけ垂直に残し、その下を θ°（水平から）の平らな面で削る
#   一番薄い所（空洞からケースの外まで。上の開口は除く）を計算して図に書く
import sys, math, os, shutil
import pyvista as pv
import numpy as np
from build123d import *
T = math.radians(7); OPEN_W, OPEN_D = 229.6, 77.2; W, D = 241.2, 92.0
HF = 15.6 / math.cos(T) + 2.0; HB = HF + D * math.tan(T); ZM = (HF + HB) / 2
TOP = Plane(origin=(0, 0, ZM), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
def band_cut(c, side, b, theta):
    th = math.radians(theta)
    if side in ('L', 'R'):
        sx = 1 if side == 'R' else -1
        u = Vector(0, math.cos(T), math.sin(T)); v = Vector(-sx * math.cos(th), 0, -math.sin(th))
        p0 = Vector(sx * W / 2, 0, ZM - b); out = Vector(sx, 0, -1)
    else:
        sy = 1 if side == 'B' else -1
        y0 = sy * D / 2; z0 = ZM + y0 * math.tan(T) - b
        u = Vector(1, 0, 0); v = Vector(0, -sy * math.cos(th), -math.sin(th))
        p0 = Vector(0, y0, z0); out = Vector(0, sy, -1)
    n = u.cross(v).normalized()
    if n.dot(out) < 0: n = -n
    return c - (Plane(origin=p0, x_dir=u, z_dir=n) * Box(3000, 3000, 300, align=(Align.CENTER, Align.CENTER, Align.MIN)))
def make(spec):
    c = extrude(Rectangle(W, D), HB + 10) & (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MAX)))
    for side, s in spec.items():
        if s[0] == 'band': c = band_cut(c, side, s[1], s[2])
    for side, s in spec.items():
        if s[0] == 'ch':
            bf = [f for f in c.faces() if f.normal_at().Z < -0.999][0]
            if side in ('F', 'B'):
                sy = 1 if side == 'B' else -1
                es = [e for e in bf.outer_wire().edges() if sy * e.center().Y > D / 2 - 15 and abs(e.tangent_at(0.5).X) > 0.99]
            else:
                sx = 1 if side == 'R' else -1
                es = [e for e in bf.outer_wire().edges() if sx * e.center().X > W / 2 - 15 and abs(e.tangent_at(0.5).Y) > 0.9]
            c = chamfer(es, length=s[1], length2=s[2], reference=bf)
    env = c
    c = c - extrude(TOP * Pos(0, 0, 1.0) * RectangleRounded(OPEN_W, OPEN_D, 1.5), -16.6)
    cav = extrude(TOP * Pos(0, 0, -0.01) * RectangleRounded(OPEN_W, OPEN_D, 1.5), -15.59)
    outside = Box(W + 40, D + 40, HB + 40, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -20))) - env
    outside = outside - (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return c, cav.distance_to(outside)
SIDE = ('band', 4.0, 76.0)
CASES = [('V0 now: F/B 45deg 7, L/R band4 76deg', {'L': SIDE, 'R': SIDE, 'F': ('ch', 7.0, 7.0), 'B': ('ch', 7.0, 7.0)}),
         ('V1: back 45deg 10 (bigger)', {'L': SIDE, 'R': SIDE, 'F': ('ch', 7.0, 7.0), 'B': ('ch', 10.0, 10.0)}),
         ('V2: all sides band4 76deg (taper)', {'L': SIDE, 'R': SIDE, 'F': ('band', 4.0, 76.0), 'B': ('band', 4.0, 76.0)}),
         ('V3: F/B band4 76deg + L/R 45deg 5', {'L': ('ch', 5.0, 5.0), 'R': ('ch', 5.0, 5.0), 'F': ('band', 4.0, 76.0), 'B': ('band', 4.0, 76.0)})]
def main(ROOT, OUT):
    TMP = os.path.join(OUT, '_tmpC'); os.makedirs(TMP, exist_ok=True)
    asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
    caps = [ch for ch in asm.children if ch.label == 'Keycaps'][0].moved(Location((0, 0, -16.6))).moved(TOP.location)
    pk = os.path.join(TMP, 'caps.stl'); export_stl(Compound(caps.solids()), pk, tolerance=0.03, angular_tolerance=0.2); mk = pv.read(pk)
    def colored(m):
        mm = m.compute_normals(cell_normals=True, point_normals=False, auto_orient_normals=True)
        n = mm.cell_data['Normals']
        col = np.tile(np.array([58, 74, 80], dtype=np.uint8), (mm.n_cells, 1))
        down = n[:, 2] < -0.05
        col[down & (np.abs(n[:, 0]) > 0.3) & (np.abs(n[:, 1]) < 0.3)] = (205, 110, 45)
        col[(n[:, 2] < -0.05) & (np.abs(n[:, 1]) > 0.3) & (np.abs(n[:, 0]) < 0.3) & ~((np.abs(n[:, 2]) < 0.2) & (np.abs(n[:, 1]) > 0.95))] = (70, 130, 200)
        mm.cell_data['face'] = col
        return mm
    meshes = []
    for lab, spec in CASES:
        c, mw = make(spec)
        p = os.path.join(TMP, f'{len(meshes)}.stl'); export_stl(c, p, tolerance=0.01, angular_tolerance=0.1)
        meshes.append((f'{lab}\nmin wall {mw:.2f}', pv.read(p)))
        print(lab, 'min wall', round(mw, 2), 'valid', c.is_valid)
    views = [((-0.8, -1.5, 0.9), 1.2), ((0.0, -1.0, 0.12), 0.95), ((1.0, 0.0, 0.05), 1.9), ((0.0, 1.0, 0.12), 0.95), ((-0.6, -0.9, -0.9), 1.15)]   # 左手前の上から／正面／右の端から真横／真後ろ／裏
    pl = pv.Plotter(off_screen=True, shape=(len(views), len(CASES)), window_size=(2800, 2900), border=False)
    for j, (lab, mc) in enumerate(meshes):
        for i, (vec, zm) in enumerate(views):
            pl.subplot(i, j)
            pl.add_mesh(colored(mc), scalars='face', rgb=True, smooth_shading=False, specular=0.25)
            pl.add_mesh(mk.copy(), color='#e9e5db', smooth_shading=True, split_sharp_edges=True, specular=0.15)
            if i == 0: pl.add_text(lab, font_size=10, color='black')
            pl.view_vector(vec, viewup=(0, 0, 1)); pl.reset_camera(); pl.camera.zoom(zm); pl.set_background('#f2f0ec')
    pl.enable_anti_aliasing('ssaa')
    pl.screenshot(os.path.join(OUT, 'envoy40_カット案_比較.png')); shutil.rmtree(TMP); print('saved')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
