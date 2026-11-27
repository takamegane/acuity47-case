# ACUITY47 モデリング④ Fly・USB・ケーブル経路（下側パーツの加工）
# 基準：モデリング②の上下のケース（output/ACUITY47_step2_top.step / _bottom.step）。座標はプレート基準（Z＝z'）
# 決定事項：Flyは裏返し・ボトムに直接M2で固定、USB開口は17-7の寸法、奥の角は削らない、ケーブル100mm
# 本人決定（2026-11-27）：当て面は案1（基板の外形に沿って全周0.5）、ケーブル溝の深さ2.5（底を基板座にそろえる）、溝の内側の角R3
# ケーブル溝：17-7と同じL字（本人了承）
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
SEAT_Y0, SEAT_Y1 = 28.07, 38.6       # 中央の手前の端（溝とつながる）と、奥の内壁
# 当て面（本人決定 案1、2026-11-27）：基板座の輪郭を Flyの基板の外形（耳つきの形）から全周0.5の位置に置く（当初0.2。ネジ穴のガタ0.1より大きいので壁はふだん力を受けず保険の役割＝公差に強い0.5に広げた。0.5はUSBプラグが窓に当たらない範囲）。
#   ただしケーブルが通る中央の手前 X±7.5 は今のまま開けておく。奥はUSBポケットのB（X±5.8）が仕切り壁まで届く。
#   基板の外形はなめらかな曲線のつながりで、座の内側の丸みは耳の周りR2.786、USBポケットの角R1.5→ ⌀3のエンドミルで削れる
#   基板の外形は叩き台（base/top_mount_case_v3.step）のFlyのSTEPから取る（外形の正はSTEP。Flyは基板外形のKiCadデータがないため）
STOP_GAP = 0.5
POCKET_X, POCKET_Y0, POCKET_R = 7.5, 29.57, 1.5                # USBと裏面部品のポケット（17-7と同じ幅）
POCKET_FLOOR = -4.805 - 0.5            # USBシェル下面の0.5下
TAP_D, TAP_BOTTOM = 1.6, BOARD_BOTTOM - 4.5     # Fly固定用M2下穴（17-7と同じ深さ4.5）
# ケーブル溝：17-7（同じPCB・Fly・100mmケーブルで実績あり）と同じL字の平面形
#   横の帯 X -7.5〜73.367、Y -5.923〜7.677（幅13.6）／縦の帯 X ±7.5（幅15）、Y -5.923〜基板座まで
#   角：J2側の端 R1.5、外側の角 R3.0、内側の角 R3.0（17-7と同じ）
#   深さ：床から2.495（底 z'=-1.495＝基板座と同じ）。溝の上で一番低いPCB裏の部品はソケット（下面 z'=2.145）→ 溝の底から3.64の空間
CH_BOTTOM = BOARD_BOTTOM                 # 溝の深さ2.495（本人決定）：底を基板座と同じ z'=-1.495 にそろえる
CH_H = (-7.5, 73.367, -5.923, 7.677)
CH_V = (-7.5, 7.5, -5.923, SEAT_Y0 + 0.01)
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
# 基板座（床の上面から基板の下面まで）：Flyの基板の外形＋全周0.5 ∪ 中央 X±7.5
src = import_step(f'{ROOT}/base/top_mount_case_v3.step')
fly_src = [c for c in src.children if 'Fly' in c.label][0]
board = max(fly_src.solids(), key=lambda s: s.bounding_box().size.X * s.bounding_box().size.Y if s.bounding_box().size.Z < 1.7 else 0)
bf = sorted([f for f in board.faces() if f.geom_type == GeomType.PLANE and f.normal_at().Z < -0.99], key=lambda f: -f.area)[0]
ear = offset(Face(bf.outer_wire()), STOP_GAP, kind=Kind.ARC)
ear = ear.moved(Location((0, 0, BOARD_BOTTOM - ear.center().Z)))
H_SEAT = FLOOR_TOP + 0.01 - BOARD_BOTTOM
ear_cut = extrude(ear, H_SEAT, dir=(0, 0, 1))          # 基板の下面は法線が下向きなので、上向きを指定
# 中央の手前（ケーブルの通り道）：X±7.5、Y 28.07〜31.0（奥の角は基板外形＋0.5の内側に隠れる）
cuts.append(ear_cut.fuse(rrect_xy(-POCKET_X, POCKET_X, SEAT_Y0, 31.0, 0.01, BOARD_BOTTOM, FLOOR_TOP + 0.01)).clean())
# USB・裏面部品のポケット（2つの角丸長方形の和）
#   A：裏面部品の範囲（X±6.578、Y 30.86〜36.58）を囲む X±7.5、Y 29.57〜37.2、R1.5
#   B：USBシェル（X±4.47、奥の端 Y 38.1）を囲み、仕切り壁（Y 38.6）まで届く X±5.8、R1.5（USBの角とのすき間0.49）
#   Bを X±7.5 にすると、奥の角R1.5が基板の奥の縁の丸み（X 5.75〜7.59）に0.03まで近づくため、幅を絞った（X±5.8なら角の丸みが基板の奥のまっすぐな縁 X±5.746 の範囲で外形＋隙間の線と交わり、隙間を保てる）。
#   Bは基板座の高さでもそのまま壁になる（ポケットの輪郭が基板座の輪郭からはみ出さないように＝上から削れるように）
POCKET_A = (-POCKET_X, POCKET_X, POCKET_Y0, 37.2)
POCKET_B = (-5.8, 5.8, 33.0, SEAT_Y1)
cuts.append(rrect_xy(*POCKET_A, POCKET_R, POCKET_FLOOR, BOARD_BOTTOM + 0.01))
cuts.append(rrect_xy(*POCKET_B, POCKET_R, POCKET_FLOOR, FLOOR_TOP + 0.01))
# Fly固定用M2下穴
for (hx, hy) in FLY_HOLES:
    cuts.append(Cylinder(TAP_D / 2, BOARD_BOTTOM - TAP_BOTTOM, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((hx, hy, TAP_BOTTOM))))
# ケーブル溝（L字）
with BuildSketch(Plane.XY.offset(CH_BOTTOM)) as ch:
    for (x0, x1, y0, y1) in (CH_H, CH_V):
        with Locations(((x0 + x1) / 2, (y0 + y1) / 2)):
            Rectangle(x1 - x0, y1 - y0)
    def near(x, y):   # 角丸めのたびに形が変わるので、頂点はその都度取り直す
        return [v for v in ch.vertices() if abs(v.X - x) < 1e-3 and abs(v.Y - y) < 1e-3]
    fillet(near(CH_H[1], CH_H[2]) + near(CH_H[1], CH_H[3]), radius=1.5)        # J2側の端
    fillet(near(CH_H[0], CH_H[2]), radius=3.0)                                   # 外側の角
    fillet(near(CH_V[1], CH_H[3]), radius=3.0)                                   # 内側の角
cuts.append(extrude(ch.sketch, FLOOR_TOP + 0.01 - CH_BOTTOM))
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
