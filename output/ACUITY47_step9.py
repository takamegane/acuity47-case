# ACUITY47 モデリング⑨ ウェイトを奥へ7.4ずらす・ケースの下穴を浅く（本人決定 2026-11-29）
# 基準：モデリング⑦の上下のケース（output/ACUITY47_step7_top.step / _bottom.step）。⑧と同じ作り方で、位置と下穴の深さだけ変える。⑧のデータはそのまま残す
# 変更の理由：⑧では手前のネジの下穴の底から底面まで0.65〜0.80しかなく、普通のドリル（先が118°）だと先のとがりで約0.05まで薄くなるため
#   ・ウェイト（窓・棚・耳・ネジ）を底面に沿って奥へ 7.4 ずらす（案B 黄金比：手前の余白38.7／奥23.9 ＝ 1.618：1。左右の余白31.3はそのまま）
#       奥へずらせる上限は約8.3（窓の手前の縁とケーブル溝の手前の縁の間に0.8を残す範囲。これを超えると窓の縁が溝の角の丸みを横切り、細い肉ができる）
#   ・ケースの下穴の深さ 3.35 → 3.0（4つとも同じ）。ネジの先（M3×5、耳の厚み2.495）から穴の底まで0.5＝1ピッチ（JLCCNCの目安1〜1.5ピッチの下限）
#   ・手前の穴の下に残る厚み（底面に垂直）：平らな底で1.91〜2.06、ドリルの先まで約1.31。穴の底に残す厚みの決まりは未定（2D図面のときに決める）
# 以下は⑧と同じ
# 座標はプレート基準（Z＝z'）。底面（机に置く面）は zb(y) = -1 - tan7°·(y+46.6)、内向きの法線 n=(0, sin7°, cos7°)
# 形（参考：本人提示の bakeneko のケース派生のウェイト）
#   ボトムの床をくり抜き、ステンレスのウェイトが床の一部になる。ウェイトはケースの中から入れ、
#   左右の耳（タブ）をケースの棚に載せ、ケースの中からM3皿ネジ4本で棚に留める（ネジは外から見えない）
#   ・窓（裏から見える外形）：175.0×31.3（底面に沿った長さ）、角R1.6、壁は底面に垂直。左右の余白31.3、手前38.7・奥23.9（⑧の案G2から奥へ7.4）
#       窓の壁の深さ（底面から中の床 z'1.0 まで）は最大10.61（奥へずらして⑧の9.70より深くなった）→ JLCCNCの目安 R=(10.61/10)+0.5=1.56 → ⑧のR1.5では足りないので R1.6
#   ・ウェイトの本体：窓より片側0.2小さい 174.6×30.9、角R1.4（窓のR1.6より0.2小さい）。上の面＝中の床と同じ z'1.0、裏面は底面から0.5引っ込む
#   ・ケーブル溝：④と同じL字を、ウェイトの上の面にも掘る（深さ・幅は今と同じ）
#   ・耳：窓の左右の端から12張り出す。厚み2.495（棚の面 z'-1.495 ＝ ケーブル溝の底と同じ高さ。0.005の細い段を作らないため）
#       棚（ケース）：X 87.5〜99.7、Y は Y0〜Y1（棚の高さのどこでも窓の内側に入る範囲。窓の中に細い段を作らない）、外側の角R1.5
#         棚の切り込みの深さ：分割面 z'6.6 から 8.1 → JLCCNCの目安 R1.31 → R1.5
#       耳（ウェイト）：棚より左右の端で0.2、前後で0.25小さい（前後は本体の面と線で重ならないよう0.05増やした）、外側の角R1.3
#   ・ネジ：M3×5 皿ネジ ×4（左右の耳に2本ずつ、耳の中心から前後に9.5）。4本とも同じ長さ（入れ間違いを防ぐ）
#       ウェイト：通し穴φ3.4、皿φ6.7・90°（ネジの寸法は仮の値＝推測。実物のネジに合わせて直す）
#       ケース：下穴φ2.5、深さ3.0（4つとも同じ）
import sys, math
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'

S7, C7 = math.sin(math.radians(7)), math.cos(math.radians(7))
def zb(y): return -1.0 - math.tan(math.radians(7)) * (y + 46.6)
PW, PH, PR = 175.0, 31.3, 1.6          # 窓
GAP, GAP_Y = 0.2, 0.25
REC = 0.5                              # ウェイトの裏面の引っ込み
OV = 12.0                              # 耳の張り出し
FLOOR_TOP, LEDGE_Z = 1.0, -1.495
SHIFT = 7.4                            # 底面に沿って奥へ
O = SHIFT * C7                         # 窓の中心のY（底面の上）
pl = Plane(origin=(0, O, zb(O)), x_dir=(1, 0, 0), z_dir=(0, S7, C7))
def wall_y(yb, z): return yb + ((z - zb(yb)) / C7) * S7     # 窓の壁（底面に垂直）が高さ z' に届く所のY
Y0 = wall_y(O - PH / 2 * C7, FLOOR_TOP)   # 窓の手前の壁の、棚の高さの範囲で一番奥（z'1.0）
Y1 = wall_y(O + PH / 2 * C7, LEDGE_Z)      # 窓の奥の壁の、棚の高さの範囲で一番手前（z'-1.495）
XI = PW / 2 - 4.0                      # 棚・耳の内側の端（窓・本体の中に入れる）
XO = PW / 2 + OV + GAP                 # 棚の外側の端 99.7

def block(x0, x1, y0, y1, z0, z1, r):
    # 角を丸めるのは外側の端（窓から遠い側）の2つだけ。内側の端は窓（ウェイトでは本体）の中に入る
    xo = x1 if abs(x1) > abs(x0) else x0
    x0, x1 = min(x0, x1), max(x0, x1)
    s = Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN, Align.MIN, Align.MIN)).moved(Location((x0, y0, z0)))
    return fillet([e for e in s.edges().filter_by(Axis.Z) if abs(e.position_at(0).X - xo) < 1e-6], radius=r)
cap = lambda z: Box(300, 300, 40, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((0, 0, z)))

top = import_step(f'{OUT}/ACUITY47_step7_top.step')
bottom = import_step(f'{OUT}/ACUITY47_step7_bottom.step')
v0 = bottom.volume
# ケース：窓＋左右の棚
win = extrude(pl * Pos(0, 0, -1) * RectangleRounded(PW, PH, PR), 25) & cap(FLOOR_TOP + 0.01)
bottom = bottom - win
for s in (1, -1):
    bottom = bottom - block(s * XI, s * XO, Y0, Y1, LEDGE_Z, FLOOR_TOP + 0.01, 1.5)
# ウェイト：本体＋左右の耳−ケーブル溝
weight = extrude(pl * Pos(0, 0, REC) * RectangleRounded(PW - 2 * GAP, PH - 2 * GAP, PR - GAP), 25) & cap(FLOOR_TOP)
for s in (1, -1):
    weight = weight + block(s * XI, s * (XO - GAP), Y0 + GAP_Y, Y1 - GAP_Y, LEDGE_Z, FLOOR_TOP, PR - GAP)
CH_H = (-7.5, 73.367, -5.923, 7.677); CH_V = (-7.5, 7.5, -5.923, 28.08)    # ④のケーブル溝（L字）
with BuildSketch(Plane.XY.offset(LEDGE_Z)) as ch:
    for (x0, x1, y0, y1) in (CH_H, CH_V):
        with Locations(((x0 + x1) / 2, (y0 + y1) / 2)): Rectangle(x1 - x0, y1 - y0)
    def near(x, y): return [v for v in ch.vertices() if abs(v.X - x) < 1e-3 and abs(v.Y - y) < 1e-3]
    fillet(near(CH_H[1], CH_H[2]) + near(CH_H[1], CH_H[3]), radius=1.5)
    fillet(near(CH_H[0], CH_H[2]), radius=3.0)
    fillet(near(CH_V[1], CH_H[3]), radius=3.0)
weight = weight - extrude(ch.sketch, FLOOR_TOP + 0.01 - LEDGE_Z)
# ネジ穴
CS, CLR, TAP = 6.7, 3.4, 2.5
SX = PW / 2 + OV / 2                   # 93.5
YC = (Y0 + Y1) / 2
SCREWS = [(sx, YC + dy) for sx in (-SX, SX) for dy in (-9.5, 9.5)]
TAP_DEPTH = 3.0                        # 4つとも同じ。ネジの先から穴の底まで0.5
for (sx, sy) in SCREWS:
    weight = weight - Cylinder(CLR / 2, 10, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((sx, sy, FLOOR_TOP + 0.01)))
    weight = weight - Cone(0, CS / 2, CS / 2, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((sx, sy, FLOOR_TOP)))
    weight = weight - Cylinder(CS / 2, 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((sx, sy, FLOOR_TOP)))
    bottom = bottom - Cylinder(TAP / 2, TAP_DEPTH + 0.01, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((sx, sy, LEDGE_Z + 0.01)))
bottom, weight = bottom.clean(), weight.clean()

# 確認
print('ledge Y', round(Y0, 3), round(Y1, 3), 'screws', [(round(x, 2), round(y, 2)) for x, y in SCREWS], 'tap depth', round(TAP_DEPTH, 3))
for (sx, sy) in SCREWS:
    print('  screw', round(sx, 1), round(sy, 2), 'ledge thickness', round((LEDGE_Z - zb(sy)) * C7, 3), 'left under hole', round((LEDGE_Z - TAP_DEPTH - zb(sy)) * C7, 3))
for nm, s in (('bottom', bottom), ('weight', weight)):
    print(nm, 'solids', len(s.solids()), 'valid', s.is_valid, 'small faces', len([f for f in s.faces() if f.area < 0.01]),
          'short edges', len([e for e in s.edges() if e.length < 0.02]), 'vol', round(s.volume, 1))
i = bottom & weight
print('overlap', 0 if i is None else round(sum(x.volume for x in i.solids()), 6), 'gap', round(bottom.distance_to(weight), 4))
print('weight mass g (SUS 7.9, 推測)', round(weight.volume / 1000 * 7.9, 1), 'top z', round(weight.bounding_box().max.Z, 4))

top.label, bottom.label, weight.label = 'Top_case', 'Bottom_case', 'Weight_SUS'
top.color, bottom.color, weight.color = Color(0.56, 0.70, 0.85), Color(0.90, 0.69, 0.48), Color(0.62, 0.64, 0.66)
export_step(top, f'{OUT}/ACUITY47_step9_top.step')
export_step(bottom, f'{OUT}/ACUITY47_step9_bottom.step')
export_step(weight, f'{OUT}/ACUITY47_step9_weight.step')
