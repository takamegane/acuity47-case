# モデリング⑥ ケースの内側の縦の角（エンドミルで削る入隅）の丸みの一覧
#   対象：z' 方向（プレートに垂直）の入隅。①丸みのない入隅（直角など）②部分的な円筒面（角の丸み）。穴（一周の円筒）は除く
#   参考：JLCCNCの設計ガイドの目安 R=(深さ/10)+0.5、深さ≦3ならR0.5まで可
#   深さ＝工具を入れる側の部品の面からその角の一番深い所まで（ボトム：分割面 z'6.6 から。トップ：上面16.6 または分割面6.6 の近い方から）
#   使い方：python 'output/⑥内側の角_一覧.py' <ROOT> [段階名 既定 step5]
import sys, math
from build123d import *
ROOT = sys.argv[1]; STAGE = sys.argv[2] if len(sys.argv) > 2 else 'step5'
Z = Vector(0, 0, 1)
def scan(name, shp):
    out = []
    for f in shp.faces():
        if f.geom_type != GeomType.CYLINDER: continue
        ax = f.axis_of_rotation.direction if hasattr(f, 'axis_of_rotation') else None
        if ax is None or abs(abs(ax.dot(Z)) - 1) > 1e-6: continue
        bb = f.bounding_box()
        c = f.center(CenterOf.BOUNDING_BOX)
        p = f.position_at(0.5, 0.5); n = f.normal_at(p)
        o = f.axis_of_rotation.position
        radial = Vector(p.X - o.X, p.Y - o.Y, 0)
        if radial.dot(n) > 0: continue          # 外向き（凸）
        # 一周の穴は除く：面の幅が直径に近い（両方向）
        r = f.radius
        if bb.size.X > 1.9 * r and bb.size.Y > 1.9 * r: continue
        out.append(('R', round(r, 3), round(bb.min.Z, 2), round(bb.max.Z, 2), round(o.X, 2), round(o.Y, 2)))
    return out
def sharp_concave(shp):
    res = []
    owner = {}
    for f in shp.faces():
        for e in f.edges():
            owner.setdefault(hash(e), [e, []])[1].append(f)
    for e, fl in owner.values():
        if e.geom_type != GeomType.LINE: continue
        d = e.position_at(1) - e.position_at(0)
        if d.length < 1e-6 or abs(abs(d.normalized().dot(Z)) - 1) > 1e-6: continue
        if len(fl) != 2 or any(f.geom_type != GeomType.PLANE for f in fl): continue
        m = e.position_at(0.5)
        n1, n2 = fl[0].normal_at(m), fl[1].normal_at(m)
        if abs(n1.dot(n2)) > 0.999: continue
        eps = 0.02
        q = m + (n1 - n2) * eps
        if shp.is_inside(q):
            ang = math.degrees(math.acos(max(-1, min(1, n1.dot(n2)))))
            z0, z1 = sorted((e.position_at(0).Z, e.position_at(1).Z))
            res.append((round(m.X, 2), round(m.Y, 2), round(z0, 2), round(z1, 2), round(180 - ang, 1)))
    return res
for name in ('top', 'bottom'):
    shp = import_step(f'{ROOT}/output/ACUITY47_{STAGE}_{name}.step')
    print(f'===== {name}')
    rs = sorted({x[1:] for x in scan(name, shp) if x[0] == 'R'})
    for r, z0, z1, x, y in rs:
        h = (6.6 - z0) if name == 'bottom' else min(16.6 - z0, z1 - 6.6)
        need = 0.5 if h <= 3 else h / 10 + 0.5
        print(f'  R{r:<6} z\' {z0:6.2f}〜{z1:6.2f} 深さ{h:5.2f}  中心({x:8.2f},{y:7.2f})  目安R{need:.2f}  {"OK" if r >= need - 1e-3 else "目安より小"}')
    sc = sharp_concave(shp)
    print(f'  丸みのない縦の入隅: {len(sc)}')
    for s in sorted(sc): print('   ', s)
