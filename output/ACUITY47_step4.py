# ACUITY47 モデリング④ Fly・USB・ケーブル経路（下側パーツの加工）
# 基準：モデリング②の上下のケース（output/ACUITY47_step2_top.step / _bottom.step）。座標はプレート基準（Z＝z'）
# 決定事項：Flyは裏返し・ボトムに直接M2で固定、USB開口は17-7の寸法、奥の角は削らない、ケーブル100mm
# 仮の値（報告して確認を受けるもの）：ケーブル溝の経路・幅・深さ、基板座／ポケットの逃げ、Fly固定ネジの種類
import sys
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'

FLOOR_TOP = 1.0
# ---- Fly（裏返し）の最終位置：基板のコネクタ側の面 z'=0.095、プラグ上端 z'=1.645（背面行ソケット下面2.145の0.5下）----
FLY_DZ = 1.545                         # v3の仮置き位置からの持ち上げ量
BOARD_BOTTOM = 0.095 - 1.59            # 基板の下面（USB側）z'=-1.495 ＝ 基板座の高さ
USB_C = (0.0, -2.655)                  # USBコネクタ中心（X, z'）
FLY_HOLES = [(-9.5, 33.722), (9.5, 33.722)]   # Flyの取付穴（STEPの円の中心）
# ---- 仮の値 ----
SEAT_X, SEAT_Y0, SEAT_Y1, SEAT_R = 12.5, 28.07, 38.6, 1.5      # 基板座（17-7と同じ：基板外形＋左右0.7／手前1.5）
POCKET_X, POCKET_Y0, POCKET_R = 7.5, 29.57, 1.5                # USBと裏面部品のポケット（17-7と同じ幅）
POCKET_FLOOR = -4.805 - 0.5            # USBシェル下面の0.5下
TAP_D, TAP_BOTTOM = 1.6, BOARD_BOTTOM - 4.5     # Fly固定用M2下穴（17-7と同じ深さ4.5）
CH_W, CH_BOTTOM = 12.0, FLOOR_TOP - 1.5         # ケーブル溝の幅・底（床から1.5）
CH_PATH = [(67.4, 2.38), (0.0, 24.0), (0.0, 28.5)]   # J2の下 → 斜めに → Flyのコネクタ手前
# ---- USB開口（17-7と同じ、確定）----
WIN_W, WIN_H, WIN_R = 9.34, 3.56, 1.45
REC_W, REC_H, REC_R = 14.34, 8.56, 3.95
WALL_IN, WIN_T, WALL_OUT = 38.6, 1.0, 46.6

top = import_step(f'{OUT}/ACUITY47_step2_top.step')
bottom = import_step(f'{OUT}/ACUITY47_step2_bottom.step')

def rrect_xy(x0, x1, y0, y1, r, z0, z1):
    sk = RectangleRounded(x1 - x0, y1 - y0, r)
    return extrude(Plane.XY.offset(z0) * Pos((x0 + x1) / 2, (y0 + y1) / 2) * sk, z1 - z0)

cuts = []
# 基板座（床の上面から基板の下面まで）
cuts.append(rrect_xy(-SEAT_X, SEAT_X, SEAT_Y0, SEAT_Y1, SEAT_R, BOARD_BOTTOM, FLOOR_TOP + 0.01))
# USB・裏面部品のポケット
cuts.append(rrect_xy(-POCKET_X, POCKET_X, POCKET_Y0, SEAT_Y1, POCKET_R, POCKET_FLOOR, BOARD_BOTTOM + 0.01))
# Fly固定用M2下穴
for (hx, hy) in FLY_HOLES:
    cuts.append(Cylinder(TAP_D / 2, BOARD_BOTTOM - TAP_BOTTOM, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((hx, hy, TAP_BOTTOM))))
# ケーブル溝：経路に沿った幅CH_Wの溝（端は丸）
for (a, b) in zip(CH_PATH[:-1], CH_PATH[1:]):
    seg = Vector(b[0] - a[0], b[1] - a[1]); L = seg.length
    import math
    ang = math.degrees(math.atan2(seg.Y, seg.X))
    sk = Plane.XY.offset(CH_BOTTOM) * Pos((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) * Rot(0, 0, ang) * SlotCenterToCenter(L, CH_W)
    cuts.append(extrude(sk, FLOOR_TOP + 0.01 - CH_BOTTOM))
# USB開口：仕切り壁の窓と外側の座繰り（XZ面の角丸長方形をY方向に押し出し）
def rrect_xz(w, h, r, y0, y1):
    pl = Plane(origin=(USB_C[0], y0, USB_C[1]), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return extrude(pl * RectangleRounded(w, h, r), y1 - y0)
cuts.append(rrect_xz(WIN_W, WIN_H, WIN_R, WALL_IN - 0.01, WALL_IN + WIN_T + 0.01))
cuts.append(rrect_xz(REC_W, REC_H, REC_R, WALL_IN + WIN_T, WALL_OUT + 1.0))

for c in cuts:
    bottom = bottom - c

top.label, bottom.label = 'Top_case', 'Bottom_case'
top.color, bottom.color = Color(0.56, 0.70, 0.85), Color(0.90, 0.69, 0.48)
export_step(top, f'{OUT}/ACUITY47_step4_top.step')
export_step(bottom, f'{OUT}/ACUITY47_step4_bottom.step')
print('bottom vol', round(bottom.volume, 1), 'solids', len(bottom.solids()))
