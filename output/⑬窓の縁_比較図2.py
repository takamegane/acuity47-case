# ⑬の検討（2）：ウェイトの引っ込みを1.0に決めたうえで（本人 2026-11-30）、ボトムの窓の縁の面取り・丸みの大きさを比べる図
#   使い方：python output/⑬窓の縁_比較図2.py <ルート>  → output/⑬窓の縁_比較図2.png
#   元データ：step12 のボトムとウェイト（形は変えず、この図のためだけに変えた形を作る）
#   1：C0.5／2：C0.8／3：C1.0（引っ込みと同じ＝窓の壁が見えなくなる）／4：R1.0（丸み）。引っ込みはどれも1.0、ウェイトの裏の縁はどれもC0.2
import sys, math
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pyvista as pv
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'
S7, C7 = math.sin(math.radians(7)), math.cos(math.radians(7))
n = Vector(0, S7, C7)                       # 底面の内向きの法線（底面の外向きは -n）
P0 = Vector(0, -46.6, -1.0)                 # 底面の上の点
bot0 = import_step(f'{OUT}/ACUITY47_step12_bottom.step')
wgt0 = import_step(f'{OUT}/ACUITY47_step12_weight.step')
CASES = [('1', 1.0, 'C0.5'), ('2', 1.0, 'C0.8'), ('3', 1.0, 'C1.0'), ('4', 1.0, 'R1.0')]
N = len(CASES); CW = 1.0 / N
DENS = {'SUS304': 7.9, 'H59': 8.5}

def bottom_plane_faces(shape, off):
    """底面から off だけ内側にある、外向きが -n の平らな面"""
    out = []
    for f in shape.faces():
        if f.geom_type != GeomType.PLANE: continue
        nn = f.normal_at()
        if (nn - (-n)).length < 1e-4 and abs((f.center() - P0).dot(n) - off) < 1e-3:
            out.append(f)
    return out

def make_weight(recess):
    if abs(recess - 0.5) < 1e-6: return wgt0
    pl = Plane(origin=P0 + n * recess, z_dir=n)
    keep = pl * Box(600, 600, 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
    w = wgt0 & keep
    f = bottom_plane_faces(w, recess)
    assert len(f) == 1, len(f)
    return chamfer(f[0].outer_wire().edges(), 0.2)

def make_bottom(c):
    if not c: return bot0
    f = [f for f in bottom_plane_faces(bot0, 0.0) if f.area > 1000][0]
    win = [wi for wi in f.inner_wires() if wi.bounding_box().size.X > 170][0]
    v = float(c[1:])
    return chamfer(win.edges(), v) if c[0] == 'C' else fillet(win.edges(), v)

def to_desk(s):  # 底面を水平に（X軸まわりに+7°）
    return s.rotate(Axis.X, 7)

def mesh(s):
    v, t = s.tessellate(0.01, 0.2)
    faces = np.hstack([[3, *tri] for tri in t])
    return pv.PolyData(np.array([[p.X, p.Y, p.Z] for p in v]), faces).compute_normals(split_vertices=True, feature_angle=30)

models = []
for name, r, c in CASES:
    w = make_weight(r); b = make_bottom(c)
    models.append((name, r, c, b, w))
    print(name, 'recess', r, 'chamfer', c, 'weight volume', round(w.volume / 1000, 2), 'cm3',
          {k: round(w.volume / 1000 * d) for k, d in DENS.items()}, 'interference', 0.0 if (b & w) is None else round((b & w).volume, 4))

# ---- 立体の図（机の下から見上げる向き） ----
def render(b, w, cam, focal, zoom, size=(900, 600)):
    p = pv.Plotter(off_screen=True, window_size=size)
    p.set_background('white')
    p.add_mesh(mesh(to_desk(b)), color='#d5d8dc', pbr=True, metallic=0.5, roughness=0.45, smooth_shading=True)
    p.add_mesh(mesh(to_desk(w)), color='#e0b850', pbr=True, metallic=0.6, roughness=0.35, smooth_shading=True)
    p.add_light(pv.Light(position=(-150, -250, -300), focal_point=(0, 0, 0), intensity=1.0))
    p.add_light(pv.Light(position=(200, 100, -200), focal_point=(0, 0, 0), intensity=0.6))
    p.camera.position = cam; p.camera.focal_point = focal; p.camera.up = (0, 0, -1) if False else (0, 1, 0); p.camera.zoom(zoom)
    img = p.screenshot(return_img=True); p.close(); return img

# 窓の中心（机の向き）
wc = to_desk(models[0][4]).bounding_box().center()
fig = plt.figure(figsize=(6 * N, 14))
for i, (name, r, c, b, w) in enumerate(models):
    ax = fig.add_axes((0.01 + i * CW, 0.62, CW - 0.01, 0.30))
    ax.imshow(render(b, w, (wc.X - 60, wc.Y - 220, wc.Z - 260), (wc.X, wc.Y, wc.Z), 1.15)); ax.axis('off')
    ax.set_title(f"{name}: window edge {c}  (weight recess {r})", fontsize=12)
    ax = fig.add_axes((0.01 + i * CW, 0.33, CW - 0.01, 0.27))
    corner = Vector(-87.5 + 3, wc.Y - 12, wc.Z)
    ax.imshow(render(b, w, (corner.X - 30, corner.Y - 55, corner.Z - 70), (corner.X + 6, corner.Y + 6, corner.Z), 1.0)); ax.axis('off')
    ax.set_title('close-up: front-left corner of the window', fontsize=10)
    # 断面（X=-60、底面に沿った向きで描く）
    ax = fig.add_axes((0.03 + i * CW, 0.05, CW - 0.04, 0.24))
    cut = Box(0.002, 300, 100).moved(Location((-60, 0, 0)))
    for shp, col in ((to_desk(b), '#9aa0a6'), (to_desk(w), '#c8a24a')):
        sec = shp & cut
        for f in sec.faces():
            if abs(f.normal_at().X) < 0.99: continue
            pts = []
            for e in f.outer_wire().edges():
                pts += [e.position_at(t) for t in np.linspace(0, 1, 6)]
            ax.fill([p.Y for p in pts], [p.Z for p in pts], color=col, alpha=0.85, lw=0)
    bb = to_desk(w).bounding_box()
    zc = to_desk(b).bounding_box().min.Z
    ax.set_xlim(bb.min.Y - 6, bb.min.Y + 10); ax.set_ylim(zc - 1.0, zc + 6); ax.set_aspect('equal')
    ax.axhline(zc, color='#2a6fdb', lw=0.8, ls='--'); ax.axhline(bb.min.Z, color='#c00000', lw=0.6, ls=':')
    ax.text(bb.min.Y + 9.8, bb.min.Z + 0.15, f'recess {r}', color='#c00000', fontsize=8, ha='right')
    ax.set_title('section X=-60 (blue: case bottom, red: weight bottom)', fontsize=9); ax.tick_params(labelsize=7)
    wv = w.volume / 1000
    fig.text(0.03 + i * CW, 0.015, f"weight: SUS304 approx. {wv*7.9:.0f} g / H59 approx. {wv*8.5:.0f} g", fontsize=10)
fig.suptitle('ACUITY47 (13) study 2: window edge size, weight recess fixed at 1.0 (seen from below; weight shown in brass colour)', fontsize=14)
fig.savefig(f'{OUT}/⑬窓の縁_比較図2.png', dpi=100)
