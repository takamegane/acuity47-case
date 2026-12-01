# envoy40 用のプレート：1つ目のケースのプレート（output/ACUITY47_TopPlate_R1.step、厚さ 1.5、本体 228.6×76.2・角 R1.0、タブ Y±44.1）からタブを取った形（2026-11-30 本人決定「プレートあり（タブなし）」）
#   使い方：python new_case/envoy40_v2/envoy40_plate_タブなし.py <リポジトリのルート>
#   本体の外形（228.6×76.2、角 R1.0）で切り取る。キーの穴などはそのまま
import sys
from build123d import *
ROOT = sys.argv[1]
pl = import_step(f'{ROOT}/output/ACUITY47_TopPlate_R1.step')
bb = pl.bounding_box()
body = extrude(Plane.XY.offset(bb.min.Z - 1) * RectangleRounded(228.6, 76.2, 1.0), bb.size.Z + 2)
p2 = pl & body
p2 = p2.solids()[0] if len(p2.solids()) == 1 else p2
p2.label = 'Plate_no_tabs'
export_step(p2, f'{ROOT}/new_case/envoy40_v2/envoy40_plate_タブなし.step')
b2 = p2.bounding_box()
print('before', round(bb.size.X, 2), round(bb.size.Y, 2), 'after', round(b2.size.X, 2), round(b2.size.Y, 2), round(b2.size.Z, 2),
      'solids', len(p2.solids()), 'valid', p2.is_valid, 'removed volume', round(pl.volume - p2.volume, 1))
