# ACUITY47 モデリング⑪ 再確認（step10）で見つかった問題を直した最終形（Claude判断、2026-11-29。本人の指示「最もよい方法で最後まで」による）
# 基準：モデリング⑦の上下のケース（output/ACUITY47_step7_top.step / _bottom.step）。⑧〜⑩のデータはそのまま残す
# 座標はプレート基準（Z＝z'）。底面（机に置く面）は zb(y) = -1 - tan7°·(y+46.6)、内向きの法線 n=(0, sin7°, cos7°)
# ⑨（奥へ7.4・窓R1.6）からの変更：
#   1. 耳の前後のすき間 0.25 → 0.5（棚は同じ。耳を前後0.25ずつ小さく）
#      理由：窓の壁は底面に垂直、耳と棚の壁はプレートに垂直なので、⑨⑩の形ではどの向きでもほぼ入らなかった
#      （底面に垂直に入れると耳の奥の下の角が棚の縁に約0.06引っかかる。入るのは約5.2〜5.7°の向きだけ）。
#      0.5にすると底面に垂直（窓の壁と平行）に入れたとき、棚の壁まで約0.19の余裕が残る
#   2. ウェイトのネジ M3×5 → M3×4（ウィルコ UF-0304、+皿 D6・H1.75）。ケースの下穴の深さ 3.0 → 2.8
#      理由：M3×5ではケースに入る長さが2.605で、下穴3.0のうちネジ山を切れる深さ（底の手前1〜1.5ピッチ＝0.5〜0.75を除く2.25〜2.5）より長かった
#      M3×4：入る長さ1.605（頭が0.1沈むとして）。ネジの長さの誤差（推測±0.24）を足しても1.85 → ネジ山の深さ2.2を図面で指示
#      下穴2.8＝ネジ山2.2＋底の余裕0.6（1.2ピッチ）。手前の穴の下は平らな底で約2.1〜2.26（床2.0以上を平らな底で満たす）
#   3. ウェイトの裏の外周の縁に C0.2（⑤の「外形の縁はC0.2」に合わせる。窓の縁は⑤の決まりどおり開口としてJLCCNCの標準のバリ取り）
# 変えていないもの（⑨のまま）：窓 175.0×31.3・角R1.6・底面に沿って奥へ7.4（余白 左右31.3・手前38.7・奥23.9）、
#   ウェイト 174.6×30.9・角R1.4・裏面0.5引っ込み、耳の張り出し12・厚み2.495、棚 X 87.5〜99.7（R1.5）、ネジ位置 X±93.5・耳の中心±9.5、皿 φ6.7・90°、通し穴φ3.4、下穴φ2.5
import sys, math
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'

S7, C7 = math.sin(math.radians(7)), math.cos(math.radians(7))
def zb(y): return -1.0 - math.tan(math.radians(7)) * (y + 46.6)
PW, PH, PR = 175.0, 31.3, 1.6          # 窓（角R：奥の壁の深さ最大10.61 → 目安 R1.56）
GAP, GAP_Y = 0.2, 0.5                  # ウェイトと窓・棚のすき間（耳の前後は0.5）
REC = 0.5                              # ウェイトの裏面の引っ込み
OV = 12.0                              # 耳の張り出し
FLOOR_TOP, LEDGE_Z = 1.0, -1.495
SHIFT = 7.4
O = SHIFT * C7
pl = Plane(origin=(0, O, zb(O)), x_dir=(1, 0, 0), z_dir=(0, S7, C7))
def wall_y(yb, z): return yb + ((z - zb(yb)) / C7) * S7
Y0 = wall_y(O - PH / 2 * C7, FLOOR_TOP)
Y1 = wall_y(O + PH / 2 * C7, LEDGE_Z)
XI = PW / 2 - 4.0
XO = PW / 2 + OV + GAP
CH = 0.2

def block(x0, x1, y0, y1, z0, z1, r):
    xo = x1 if abs(x1) > abs(x0) else x0
    x0, x1 = min(x0, x1), max(x0, x1)
    s = Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN)).moved(Location((x0, y0, z0)))
    return fillet([e for e in s.edges().filter_by(Axis.Z) if abs(e.position_at(0).X - xo) < 1e-6], radius=r)
cap = lambda z: Box(300, 300, 40, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((0, 0, z)))

top = import_step(f'{OUT}/ACUITY47_step7_top.step')
bottom = import_step(f'{OUT}/ACUITY47_step7_bottom.step')
win = extrude(pl * Pos(0, 0, -1) * RectangleRounded(PW, PH, PR), 25) & cap(FLOOR_TOP + 0.01)
bottom = bottom - win
for s in (1, -1):
    bottom = bottom - block(s * XI, s * XO, Y0, Y1, LEDGE_Z, FLOOR_TOP + 0.01, 1.5)
weight = extrude(pl * Pos(0, 0, REC) * RectangleRounded(PW - 2 * GAP, PH - 2 * GAP, PR - GAP), 25) & cap(FLOOR_TOP)
# 裏の外周の縁 C0.2（ネジ穴・溝を掘る前に。裏面＝法線が -n の一番大きい面）
wb = max([f for f in weight.faces() if f.normal_at().Z < -0.9], key=lambda f: f.area)
weight = chamfer(wb.outer_wire().edges(), CH)
for s in (1, -1):
    weight = weight + block(s * XI, s * (XO - GAP), Y0 + GAP_Y, Y1 - GAP_Y, LEDGE_Z, FLOOR_TOP, PR - GAP)
CH_H = (-7.5, 73.367, -5.923, 7.677); CH_V = (-7.5, 7.5, -5.923, 28.08)
with BuildSketch(Plane.XY.offset(LEDGE_Z)) as ch:
    for (x0, x1, y0, y1) in (CH_H, CH_V):
        with Locations(((x0 + x1) / 2, (y0 + y1) / 2)): Rectangle(x1 - x0, y1 - y0)
    def near(x, y): return [v for v in ch.vertices() if abs(v.X - x) < 1e-3 and abs(v.Y - y) < 1e-3]
    fillet(near(CH_H[1], CH_H[2]) + near(CH_H[1], CH_H[3]), radius=1.5)
    fillet(near(CH_H[0], CH_H[2]), radius=3.0)
    fillet(near(CH_V[1], CH_H[3]), radius=3.0)
weight = weight - extrude(ch.sketch, FLOOR_TOP + 0.01 - LEDGE_Z)
CS, CLR, TAP = 6.7, 3.4, 2.5
SX = PW / 2 + OV / 2
YC = (Y0 + Y1) / 2
SCREWS = [(sx, YC + dy) for sx in (-SX, SX) for dy in (-9.5, 9.5)]
TAP_DEPTH = 2.8                        # ケースの下穴（棚の面から）。ネジ山の深さ2.2は2D図面で指示
for (sx, sy) in SCREWS:
    weight = weight - Cylinder(CLR / 2, 10, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((sx, sy, FLOOR_TOP + 0.01)))
    weight = weight - Cone(0, CS / 2, CS / 2, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((sx, sy, FLOOR_TOP)))
    weight = weight - Cylinder(CS / 2, 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((sx, sy, FLOOR_TOP)))
    bottom = bottom - Cylinder(TAP / 2, TAP_DEPTH + 0.01, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((sx, sy, LEDGE_Z + 0.01)))
bottom, weight = bottom.clean(), weight.clean()

print('ledge Y', round(Y0, 3), round(Y1, 3), 'ear Y', round(Y0 + GAP_Y, 3), round(Y1 - GAP_Y, 3), 'screws', [(round(x, 2), round(y, 3)) for x, y in SCREWS])
cone = 1.25 / math.tan(math.radians(59))
for (sx, sy) in SCREWS[:2]:
    hb = LEDGE_Z - TAP_DEPTH
    print('  screw y', round(sy, 3), 'skin flat', round((hb - zb(sy - 1.25)) * C7, 3), '-', round((hb - zb(sy)) * C7, 3), 'to drill tip', round((hb - cone - zb(sy)) * C7, 3))
for nm, s in (('bottom', bottom), ('weight', weight)):
    print(nm, 'solids', len(s.solids()), 'valid', s.is_valid, 'small faces', len([f for f in s.faces() if f.area < 0.01]),
          'short edges', len([e for e in s.edges() if e.length < 0.02]), 'vol', round(s.volume, 1))
i = bottom & weight
print('overlap', 0 if i is None else round(sum(x.volume for x in i.solids()), 6), 'gap', round(bottom.distance_to(weight), 4))
print('weight mass g (SUS 7.9, 推測)', round(weight.volume / 1000 * 7.9, 1))
top.label, bottom.label, weight.label = 'Top_case', 'Bottom_case', 'Weight_SUS'
top.color, bottom.color, weight.color = Color(0.56, 0.70, 0.85), Color(0.90, 0.69, 0.48), Color(0.62, 0.64, 0.66)
export_step(top, f'{OUT}/ACUITY47_step11_top.step')
export_step(bottom, f'{OUT}/ACUITY47_step11_bottom.step')
export_step(weight, f'{OUT}/ACUITY47_step11_weight.step')
