# ACUITY47 モデリング⑦ ゴム足を半球形（ドーム形）に変更（本人指示、2026-11-28）
# 基準：モデリング⑥の上下のケース（output/ACUITY47_step6_top.step / _bottom.step）。⑥のデータはそのまま残す
# 座標はプレート基準（Z＝z'）
# ゴム足：本人が示した 3M しっかりつくクッションゴム CS-101（Amazon B00V5MQQB4）
#   寸法は商品名の「7.9x2.2mm」による：底面の直径7.9・高さ2.2（Amazonのページは読めなかったため、形の詳細は未確認）
# 変更（ボトムだけ。トップは⑥のまま）：
#   ⑤の座繰り ⌀10.5×深さ0.5 を一度埋めてから、新しい座繰り ⌀8.4×深さ0.5 を掘る
#   ⌀8.4 ＝ ゴム足の直径7.9＋0.5（⑤の ⌀10＋0.5 と同じ考え方）、深さ0.5は⑤と同じ → ゴム足は底面から1.7出る
#   中心は⑤の決定（案C）のまま X±108.7・Y±36.5、底面（机に置く面）に垂直に掘る
import sys, math
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'

FEET = [(x, y) for x in (-108.7, 108.7) for y in (-36.5, 36.5)]
OLD_D, NEW_D, DEPTH = 10.5, 8.4, 0.5
S7, C7 = math.sin(math.radians(7)), math.cos(math.radians(7))
def zb(y): return -1.0 - math.tan(math.radians(7)) * (y + 46.6)   # 底面（机に置く面）

top = import_step(f'{OUT}/ACUITY47_step6_top.step')
bottom = import_step(f'{OUT}/ACUITY47_step6_bottom.step')
v0 = bottom.volume
for (x, y) in FEET:
    pl = Plane(origin=(x, y, zb(y)), x_dir=(1, 0, 0), z_dir=(0, S7, C7))
    bottom = bottom + pl * Cylinder(OLD_D / 2, DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
bottom = bottom.clean()
v1 = bottom.volume
for (x, y) in FEET:
    pl = Plane(origin=(x, y, zb(y)), x_dir=(1, 0, 0), z_dir=(0, S7, C7))
    bottom = bottom - pl * Pos(0, 0, -1.0) * Cylinder(NEW_D / 2, 1.0 + DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
bottom = bottom.clean()
fill_exp = 4 * math.pi * (OLD_D / 2) ** 2 * DEPTH
cut_exp = 4 * math.pi * (NEW_D / 2) ** 2 * DEPTH
print('filled', round(v1 - v0, 3), 'expected', round(fill_exp, 3), '/ cut', round(v1 - bottom.volume, 3), 'expected', round(cut_exp, 3))
print('solids', len(bottom.solids()), 'valid', bottom.is_valid,
      'small faces', len([f for f in bottom.faces() if f.area < 0.01]), 'short edges', len([e for e in bottom.edges() if e.length < 0.02]))

top.label, bottom.label = 'Top_case', 'Bottom_case'
top.color, bottom.color = Color(0.56, 0.70, 0.85), Color(0.90, 0.69, 0.48)
export_step(top, f'{OUT}/ACUITY47_step7_top.step')
export_step(bottom, f'{OUT}/ACUITY47_step7_bottom.step')
print('top vol', round(top.volume, 1), '/ bottom vol', round(bottom.volume, 1))
