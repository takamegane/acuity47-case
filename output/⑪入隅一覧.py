# モデリング⑪ 入隅（凹の角）の一覧：軸が z'（プレートに垂直）または n（底面に垂直）の、部分円筒（角R）と丸みのない縦の入隅
#   使い方：python 'output/⑪入隅一覧.py' <STEPファイル>
import sys, math
from build123d import *
f = sys.argv[1]
shp = import_step(f)
S7, C7 = math.sin(math.radians(7)), math.cos(math.radians(7))
AX = {"z'": Vector(0, 0, 1), 'n': Vector(0, S7, C7)}
for f_ in shp.faces():
    if f_.geom_type != GeomType.CYLINDER: continue
    ax = f_.axis_of_rotation.direction
    k = [nm for nm, a in AX.items() if abs(abs(ax.dot(a)) - 1) < 1e-6]
    if not k: continue
    p = f_.position_at(0.5, 0.5); n = f_.normal_at(p); o = f_.axis_of_rotation.position
    v = p - o; radial = v - ax * v.dot(ax)
    if radial.dot(n) > 0: continue
    bb = f_.bounding_box(); r = f_.radius
    # 一周の穴を除く：面の面積が 2πr×長さ に近いもの
    L = max(abs((Vector(bb.max.X, bb.max.Y, bb.max.Z) - Vector(bb.min.X, bb.min.Y, bb.min.Z)).dot(ax)), 1e-9)
    if f_.area > 0.9 * 2 * math.pi * r * L: continue
    print(f'R {r:.3f} axis {k[0]}  center({o.X:.2f},{o.Y:.2f})  z\' {bb.min.Z:.2f}..{bb.max.Z:.2f}')
owner = {}
for fc in shp.faces():
    for e in fc.edges():
        owner.setdefault(hash(e), [e, []])[1].append(fc)
cnt = 0
for e, fl in owner.values():
    if e.geom_type != GeomType.LINE or len(fl) != 2: continue
    d = e.position_at(1) - e.position_at(0)
    if d.length < 1e-6: continue
    k = [nm for nm, a in AX.items() if abs(abs(d.normalized().dot(a)) - 1) < 1e-4]
    if not k: continue
    m = e.position_at(0.5)
    n1, n2 = fl[0].normal_at(m), fl[1].normal_at(m)
    if abs(n1.dot(n2)) > 0.999: continue
    q = m + (n1 - n2) * 0.02
    if shp.is_inside(q):
        cnt += 1
        print(f'SHARP axis {k[0]} at ({m.X:.2f},{m.Y:.2f},{m.Z:.2f}) len {d.length:.3f} angle {180 - math.degrees(math.acos(max(-1, min(1, n1.dot(n2))))):.1f}')
print('sharp concave count', cnt)
