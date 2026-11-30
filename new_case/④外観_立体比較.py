# new_case ④ Envoy 風の外観の比較（立体図）：外の角の丸み R、上面の外の縁の丸み、側面の下の斜めの削り（d＝底面の幅・h＝外の面の高さ）
#   使い方：python new_case/④外観_立体比較.py <出力フォルダ>
#   外形だけの簡単なモデル（237.6×93.2、縁の高さ z'16.6、底面は7°）。中は上面の開口（内径229.6×77.2・R1.5）とプレート面（z'10.6）だけ
#   机に置いた向き（底面を水平）で描く。継ぎ目（分割 z'6.6）は線で示す
import sys, math, os
import pyvista as pv
from build123d import *
from build123d.topology import Shape
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
OUTDIR = sys.argv[1]; TMP = os.path.join(OUTDIR, '_tmp'); os.makedirs(TMP, exist_ok=True)
S7, C7 = math.sin(math.radians(7)), math.cos(math.radians(7))
BOT = Plane(origin=(0, -46.6, -1.0), x_dir=(1, 0, 0), z_dir=(0, S7, C7))
NB = Vector(0, -S7, -C7)

def case(rc, re, d, h):
    body = extrude(Plane.XY.offset(-20) * RectangleRounded(237.6, 93.2, rc), 36.6)
    env = body & (BOT * Box(600, 600, 100, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    bf = [f for f in env.faces() if (f.normal_at() - NB).length < 1e-4][0]
    env = chamfer(bf.outer_wire().edges(), length=d, length2=h, reference=bf)
    tf = [f for f in env.faces() if f.normal_at().Z > 0.999 and abs(f.center().Z - 16.6) < 1e-6][0]
    env = fillet(tf.outer_wire().edges(), re)
    hole = extrude(Plane.XY.offset(10.6) * RectangleRounded(229.6, 77.2, 1.5), 10)
    env = env - hole
    rim = [e for e in env.edges() if all(abs(e.position_at(t).Z - 16.6) < 1e-6 for t in (0, .5, 1))
           and all(abs(e.position_at(t).X) < 114.81 and abs(e.position_at(t).Y) < 38.61 for t in (0, .5, 1))]
    env = chamfer(rim, 0.2)                       # 上面の内の縁（キーキャップの周り）は1つ目と同じ C0.2
    s = BRepAlgoAPI_Section(env.wrapped, gp_Pln(gp_Pnt(0, 0, 6.6), gp_Dir(0, 0, 1))); s.Build()
    seam = [e for e in Shape.cast(s.Shape()).edges() if max(abs(e.position_at(t).X) for t in (0, .5, 1)) > 116 or max(abs(e.position_at(t).Y) for t in (0, .5, 1)) > 40]
    return env, seam


def mesh_of(shape, name):
    shape = shape.rotate(Axis.X, 7)
    p = os.path.join(TMP, name + '.stl'); export_stl(shape, p, tolerance=0.02, angular_tolerance=0.1)
    return pv.read(p)
def seam_lines(seam):
    pts = []
    for e in seam:
        e = e.rotate(Axis.X, 7); n = max(2, int(e.length / 0.3))
        q = [e.position_at(i / n) for i in range(n + 1)]
        pts += [pv.Line((a.X, a.Y, a.Z), (b.X, b.Y, b.Z)) for a, b in zip(q, q[1:])]
    return pts

def render(variants, cam, fname, title, zoom=1.0, size=(1700, 520)):
    cams = cam if isinstance(cam, list) and isinstance(cam[0], tuple) and len(cam[0]) == 2 and not isinstance(cam[0][0], (int, float)) else [cam]
    zooms = zoom if isinstance(zoom, list) else [zoom] * len(cams)
    pl = pv.Plotter(off_screen=True, shape=(len(cams), len(variants)), window_size=size, border=False)
    for i, (lab, args) in enumerate(variants):
      env, seam = case(*args)
      m = mesh_of(env, f'{fname}_{i}')
      for r, (cam, zoom) in enumerate(zip(cams, zooms)):
        pl.subplot(r, i)
        pl.add_mesh(m.copy(), color='#c9ccd1', smooth_shading=True, split_sharp_edges=True, specular=0.4, specular_power=20)
        for ln in seam_lines(seam): pl.add_mesh(ln, color='#555555', line_width=1.2)
        pl.add_text(lab, font_size=11, color='black', font='courier')
        if isinstance(cam, tuple):   # (向きのベクトル, 注視点 or None)
            pl.view_vector(cam[0], viewup=(0, 0, 1)); pl.reset_camera()
            if cam[1] is not None: pl.camera.focal_point = cam[1]
        else:
            pl.camera_position = cam
        pl.camera.zoom(zoom)
        pl.set_background('white')
    pl.screenshot(os.path.join(OUTDIR, fname + '.png'))
    print('saved', fname)

ISO = ((-1.0, -1.3, 0.9), None)
LOW = [((-1.0, 0.0, 0.02), None), ((-0.6, -1.0, 0.12), None)]   # 左の端から真横／左手前の低い所から
CORNER = [(-175, -110, 40), (-112, -40, 8), (0, 0, 1)]
# 1. 外の角 R（斜め d3.5・h3.5、縁 R1）
render([('Corner R8', (8, 1.0, 3.5, 3.5)), ('Corner R12', (12, 1.0, 3.5, 3.5)), ('Corner R15', (15, 1.0, 3.5, 3.5))],
       ISO, '④-1_外の角R', '', zoom=1.15)
# 2. 斜めの削り（角 R12、縁 R1）。低い所から見る
render([('No bevel (C0.2)', (12, 1.0, 0.2, 0.2)), ('Y41.0  d3.1 h3.1', (12, 1.0, 3.1, 3.1)), ('Y40.6  d3.5 h3.5', (12, 1.0, 3.5, 3.5)), ('Y40.6  d3.5 h5.0', (12, 1.0, 3.5, 5.0))],
       LOW, '④-2_斜めの削り', '', zoom=[1.9, 1.05], size=(2000, 900))
# 3. 上面の外の縁の丸み（角 R12、斜め d3.5・h3.5）。左手前の角の拡大
render([('Edge R0.5', (12, 0.5, 3.5, 3.5)), ('Edge R1', (12, 1.0, 3.5, 3.5)), ('Edge R2', (12, 2.0, 3.5, 3.5))],
       CORNER, '④-3_縁の丸み', '', zoom=1.0, size=(1800, 600))
import shutil; shutil.rmtree(TMP)   # 作業用の STL を消す
