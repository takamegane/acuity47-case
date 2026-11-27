# ACUITY47 トッププレート：本体の外形の角4か所を R2.5 → R1.0 に変更（本人決定 2026-11-27）
#   元データ data/step/TopPlate.step はそのまま残す。座標も元と同じ（X±114.3・Y±44.1、Z 0〜1.5）
#   角の円弧：元 中心 X±111.8・Y±35.6 R2.5 → 新 中心 X±113.3・Y±37.1 R1.0
#   ケースの内側の角 R1.5（X±114.8・Y±38.6）と同心になり、すき間 0.5 が角まで一定
#   板金（レーザー切断）のため面取りは入れない
#   使い方：python output/ACUITY47_TopPlate_R1.py <ROOT>
import sys, math
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
src = import_step(f'{ROOT}/data/step/TopPlate.step')
PX, PY, R0, R1, T = 114.3, 38.1, 2.5, 1.0, 1.5
p = src
for sx in (-1, 1):
    for sy in (-1, 1):
        al = lambda s: Align.MIN if s > 0 else Align.MAX
        # 元の丸みの部分を直角に埋める（2.5×2.5）→ R1.0 で丸め直す
        p = p + Box(R0, R0, T, align=(al(sx), al(sy), Align.MIN)).moved(Location((sx * (PX - R0), sy * (PY - R0), 0)))
        cx, cy = sx * (PX - R1), sy * (PY - R1)
        sq = Box(R1, R1, T + 0.2, align=(al(sx), al(sy), Align.MIN)).moved(Location((cx, cy, -0.1)))
        p = p - (sq - Cylinder(R1, T + 0.4, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((cx, cy, -0.2))))
p = p.solids()[0] if len(p.solids()) == 1 else p
dv = p.volume - src.volume
exp = 4 * T * ((R0**2 - math.pi * R0**2 / 4) - (R1**2 - math.pi * R1**2 / 4))
print('solids', len(p.solids()), 'vol', round(src.volume, 3), '->', round(p.volume, 3), 'diff', round(dv, 4), 'expected', round(exp, 4))
bb = p.bounding_box(); print('bbox', [round(v, 3) for v in (bb.min.X, bb.max.X, bb.min.Y, bb.max.Y, bb.min.Z, bb.max.Z)])
arcs = sorted({(round(e.arc_center.X, 3), round(e.arc_center.Y, 3), round(e.radius, 3)) for e in p.edges()
               if e.geom_type == GeomType.CIRCLE and abs(e.position_at(0).Z) < 1e-6 and abs(abs(e.arc_center.X) - (PX - R1)) < 1e-3})
print('corner arcs', arcs)
p.label = 'TopPlate_R1'
export_step(p, f'{ROOT}/output/ACUITY47_TopPlate_R1.step')
