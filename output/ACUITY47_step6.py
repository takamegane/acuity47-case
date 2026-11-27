# ACUITY47 モデリング⑥ Flyの下のポケットの形を簡単にする（本人の案、2026-11-28）
# 基準：モデリング⑤の上下のケース（output/ACUITY47_step5_top.step / _bottom.step）。⑤のデータはそのまま残す
# 座標はプレート基準（Z＝z'）
# 変更（ボトムだけ。トップは⑤のまま）：
#   1. 中央の深いポケット（④のA：X±7.5・Y 29.57〜37.2、B：X±5.8・Y 33〜38.6 の2段）を、
#      長方形1つ X±7.5・Y 29.57〜38.6（奥の内壁まで）・角R2 にする。深さは今と同じ z' -5.305（USBシェル下面の0.5下）から床の上面 1.0 まで
#      → X±7.5 はケーブル溝と同じ幅。角の丸みの始まり（X±5.5）がUSBの窓の端（X±4.67）より外になり、窓の横の薄い肉（厚さ0〜0.05）がなくなる
#   2. 基板座の奥側を、基板の外形（S字の丸み）に沿わせず、耳の外側 X±12.286 からケースに垂直にまっすぐ奥の内壁（Y 38.6）まで削る。奥の角R1.5
#      深さは基板座と同じ z' -1.495 から 1.0（座の面より上だけを削るので、基板を支える面は減らない）
#      直線は Y 33.722 で耳の丸み（基板の外形＋0.5、R2.786、中心 X±9.5・Y 33.722）に接する → つなぎ目に段差や細い肉ができない
#      → 案6だけだと、ポケットの角R1.5と基板座のS字の曲線の間に、先のとがった細い肉が残るため（④でBをX±5.8に絞った理由）
#   3. 0.01の切り欠き（④で窓の切り抜きを Y 38.59 から始めた分）は、1の長方形が Y 38.6 までの範囲で窓の幅を含むので消える
import sys
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'

FLOOR_TOP = 1.0
BOARD_BOTTOM = -1.495                 # Flyの基板座の面
POCKET_FLOOR = -5.305                 # USBシェル下面 -4.805 の0.5下（④と同じ）
WALL_IN = 38.6                        # 奥の内壁
POCKET = (-7.5, 7.5, 29.57, WALL_IN)  # 中央の深いポケット
EAR_X, EAR_Y = 12.286, 33.722         # 耳の外形＋0.5 の一番外側（X）と、その点のY（耳の丸みの中心と同じY）
R = 1.5                               # 基板座の奥の角（深さ：分割面 z'6.6 から座の面 -1.495 まで 8.1 → JLCCNCの目安 R=(8.1/10)+0.5=1.31）
R_POCKET = 2.0                        # 深いポケットの角（深さ：分割面 z'6.6 から底 -5.305 まで 11.9 → 目安 R1.69。④⑤のR1.5は目安より小さかったので R2 に）
                                      #   R2 でも角の丸みの始まり X±5.5 は窓の端 X±4.67 より外

top = import_step(f'{OUT}/ACUITY47_step5_top.step')
bottom = import_step(f'{OUT}/ACUITY47_step5_bottom.step')

def rrect(x0, x1, y0, y1, r, z0, z1):
    return extrude(Plane.XY.offset(z0) * Pos((x0 + x1) / 2, (y0 + y1) / 2) * RectangleRounded(x1 - x0, y1 - y0, r), z1 - z0)

# 1. 中央の深いポケット（長方形1つ）
pocket = rrect(*POCKET, R_POCKET, POCKET_FLOOR, FLOOR_TOP + 0.01)
# 2. 基板座の奥側をまっすぐ（手前の辺は耳の丸みに接する所 Y 33.722。手前の角は丸めない＝耳の丸みの内側に入る）
with BuildSketch(Plane.XY.offset(BOARD_BOTTOM)) as sk:
    with Locations((0, (EAR_Y + WALL_IN) / 2)):
        Rectangle(2 * EAR_X, WALL_IN - EAR_Y)
    fillet([v for v in sk.vertices() if abs(v.Y - WALL_IN) < 1e-6], R)
seat_back = extrude(sk.sketch, FLOOR_TOP + 0.01 - BOARD_BOTTOM)

v0 = bottom.volume
# ④のポケットAの手前の角（R1.5）は新しいポケット（R2）より外に削れているので、手前の角の部分（X±7.5・Y 29.57〜31.8・深さ z' -5.305〜-1.495）を一度埋めてから削り直す
bottom = bottom + Box(15.0, 31.8 - 29.57, BOARD_BOTTOM - POCKET_FLOOR, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(Location((0, 29.57, POCKET_FLOOR)))
bottom = bottom - pocket - seat_back
bottom = bottom.clean()
# 4. 基板座の輪郭（④で基板の外形を0.5外へずらした形）の、耳の手前の2か所にできていた、ごく小さな面（面積 約0.00004、角度0.002°）を取り除く
#    CAMで読み込んだときのつまずきを防ぐため。形は変わらない（体積の差 1e-7 以下）
from OCP.ShapeFix import ShapeFix_FixSmallFace
from build123d.topology import Shape
_fx = ShapeFix_FixSmallFace(); _fx.Init(bottom.wrapped); _fx.SetPrecision(1e-3); _fx.Perform()
_v = bottom.volume
bottom = Shape.cast(_fx.FixShape()).solids()[0]
assert abs(bottom.volume - _v) < 1e-4
print('small faces left', len([f for f in bottom.faces() if f.area < 0.01]), 'short edges left', len([e for e in bottom.edges() if e.length < 0.02]))
print('removed', round(v0 - bottom.volume, 3), 'solids', len(bottom.solids()), 'valid', bottom.is_valid)

top.label, bottom.label = 'Top_case', 'Bottom_case'
top.color, bottom.color = Color(0.56, 0.70, 0.85), Color(0.90, 0.69, 0.48)
export_step(top, f'{OUT}/ACUITY47_step6_top.step')
export_step(bottom, f'{OUT}/ACUITY47_step6_bottom.step')
print('top vol', round(top.volume, 1), '/ bottom vol', round(bottom.volume, 1))
