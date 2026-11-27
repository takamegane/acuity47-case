# ACUITY47 モデリング⑤ ケースを留めるネジ（トップとボトムの締結、8本）
# 基準：モデリング④の上下のケース（output/ACUITY47_step4_top.step / _bottom.step）。④のデータはそのまま残す
# 座標はプレート基準（Z＝z'）。ネジの軸は z' 方向（プレートに垂直）、底から入れてトップに直接ねじ込む
# 本人決定（2026-11-27）：
#   位置 X ±25・±114.8（四隅）、Y ±42.6（前後の壁＝厚さ8の中央）。四隅は左右・前後の外面からそれぞれ4.0（座繰りの周りに1.75残る）
#   （当初 X ±107。2026-11-27 本人決定で四隅へ：角の継ぎ目を直接押さえ、見た目のバランスも良い）
#   ネジ：手前 M2×10、奥 M2×16。頭は鍋・バインド・ボタンボルト（頭の直径4.2以下・高さ1.6以下）
#   ボトム：座繰り⌀4.5（底面が7°傾いているので、プレートに垂直な平らな座面を作る）、通し穴⌀2.4
#   トップ：下穴⌀1.6 深さ6.5（分割面から、ドリル先端118°は含まない）、有効ネジ深さ5.0（M2×0.4-6H、2D図面で指示）
#   トップにかかる長さ4.0 → ネジ先 z'=10.6。頭の座面 z' = 10.6 - ネジの長さ
#   ゴム足の座繰り（本人決定 案C、2026-11-27）：⌀10.5×深さ0.5、中心 X±108.7・Y±36.5（プレート基準のXY）。
#     底面（机に置く面）に垂直に掘る。左右の縁・前後の縁から同じ10.1内側、四隅のネジの中心から8.63、座繰りの上の床は最小約2.48
import sys, math
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'

SPLIT = 6.6
T7 = math.tan(math.radians(7))
zb = lambda y: -1.0 - T7 * (y + 46.6)          # ボトムの底面の z'
XS, YS = (-114.8, -25.0, 25.0, 114.8), (-42.6, 42.6)
LEN = {-42.6: 10.0, 42.6: 16.0}                 # 手前 M2×10、奥 M2×16
ENG = 4.0                                       # トップにかかる長さ
CB_D, THRU_D = 4.5, 2.4
TAP_D, TAP_DRILL, TAP_THREAD = 1.6, 6.5, 5.0     # 下穴の径・深さ、有効ネジ深さ（モデルでは下穴のみ。ネジ山は2D図面で指示）
TIP = SPLIT + ENG                               # ネジ先 z'=10.6

top = import_step(f'{OUT}/ACUITY47_step4_top.step')
bottom = import_step(f'{OUT}/ACUITY47_step4_bottom.step')

def cyl(r, z0, z1, x, y):
    return Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, z0)))

for y in YS:
    seat = TIP - LEN[y]                          # 頭の座面（座繰りの底）
    for x in XS:
        # ボトム：座繰り（底面の一番低い所より下から座面まで）＋通し穴（座面から分割面の上まで）
        bottom = bottom - cyl(CB_D / 2, zb(y + CB_D / 2) - 1.0, seat, x, y)
        bottom = bottom - cyl(THRU_D / 2, seat - 0.01, SPLIT + 0.01, x, y)
        # トップ：下穴（分割面から6.5）＋ドリル先端の円すい（118°）
        cone_h = (TAP_D / 2) / math.tan(math.radians(59))
        drill = cyl(TAP_D / 2, SPLIT - 0.01, SPLIT + TAP_DRILL, x, y)
        cone = Cone(TAP_D / 2, 0, cone_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, SPLIT + TAP_DRILL)))
        top = top - drill.fuse(cone)

# ゴム足の座繰り：底面の法線（内向き）＝(0, sin7°, cos7°)
FEET = [(x, y) for x in (-108.7, 108.7) for y in (-36.5, 36.5)]
FOOT_D, FOOT_DEPTH = 10.5, 0.5
S7, C7 = math.sin(math.radians(7)), math.cos(math.radians(7))
for (x, y) in FEET:
    pl = Plane(origin=(x, y, zb(y)), x_dir=(1, 0, 0), z_dir=(0, S7, C7))
    bottom = bottom - pl * Pos(0, 0, -1.0) * Cylinder(FOOT_D / 2, 1.0 + FOOT_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN))

top.label, bottom.label = 'Top_case', 'Bottom_case'
top.color, bottom.color = Color(0.56, 0.70, 0.85), Color(0.90, 0.69, 0.48)
export_step(top, f'{OUT}/ACUITY47_step5_top.step')
export_step(bottom, f'{OUT}/ACUITY47_step5_bottom.step')
print('top vol', round(top.volume, 1), 'solids', len(top.solids()), '/ bottom vol', round(bottom.volume, 1), 'solids', len(bottom.solids()))
for y in YS:
    seat = TIP - LEN[y]
    print(f'Y={y}: M2x{LEN[y]:.0f} seat z\'={seat:.1f}  counterbore depth at center {seat - zb(y):.2f} '
          f'(edge {seat - zb(y - CB_D/2):.2f} - {seat - zb(y + CB_D/2):.2f})  thru-hole {SPLIT - seat:.1f}')
