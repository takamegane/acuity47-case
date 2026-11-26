# ACUITY47 モデリング② 底面の厚み（ウェッジ形の下側）
# 基準：モデリング①の上下のケース（output/ACUITY47_step1_top.step / _bottom.step）
# 座標はプレート基準のまま（Z＝z'）。机に置いた向き（傾斜）とフロント高さの確認は③で行う
# 決定事項：床厚 案A ＝ 手前の外側の端で2.0mm、床の厚み T(y)=2.0+(y+46.6)·tan7°（床の上面 z'=1.0 は変えない）
#           底面（机に接する面）は机と平行 ＝ プレートに対して7°傾いた平面
import sys, math
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'

TILT = 7.0
FLOOR_TOP = 1.0
T_FRONT = 2.0                 # 手前の外側の端での床の厚み（案A）
OUT_Y = 93.2
t = math.tan(math.radians(TILT))
Y_FRONT = -OUT_Y / 2
Z_BOTTOM_FRONT = FLOOR_TOP - T_FRONT          # 手前の外側の端での底面の高さ（z'=-1.0）

top = import_step(f'{OUT}/ACUITY47_step1_top.step')
bot1 = import_step(f'{OUT}/ACUITY47_step1_bottom.step')

# ①の下側（z' 0〜6.6）の外形を下に延長してから、机と平行な底面で切る
OUT_X = 237.6
ext = Box(OUT_X, OUT_Y, 20, align=(Align.CENTER, Align.CENTER, Align.MAX))      # z' -20〜0
bottom = bot1.fuse(ext).clean()
# 底面：手前の外側の端（y=-46.6, z'=-1.0）を通り、奥ほど下がる平面（法線は上向き＝材料側）
n = Vector(0, math.sin(math.radians(TILT)), math.cos(math.radians(TILT)))
bottom = split(bottom, bisect_by=Plane(origin=(0, Y_FRONT, Z_BOTTOM_FRONT), z_dir=n), keep=Keep.TOP)
bottom = bottom.solids()[0] if hasattr(bottom, 'solids') and len(bottom.solids()) == 1 else bottom

top.label, bottom.label = 'Top_case', 'Bottom_case'
top.color, bottom.color = Color(0.56, 0.70, 0.85), Color(0.90, 0.69, 0.48)
export_step(top, f'{OUT}/ACUITY47_step2_top.step')
export_step(bottom, f'{OUT}/ACUITY47_step2_bottom.step')
bb = bottom.bounding_box()
print('bottom z range', round(bb.min.Z, 3), round(bb.max.Z, 3), 'vol', round(bottom.volume, 1))
