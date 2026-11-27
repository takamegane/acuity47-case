# ④ Flyの基板座：当て面の3案を、その部分だけ切り出して並べた3Dデータ（確認用）
#   左：案1（耳の外形に沿って全周0.2）／中：案2（耳の手前半分だけ0.2、奥は今の逃げ）／右：案3（当て面なし＝長方形の座）
#   各案：ボトムケースの Fly 周り（X±22、Y18〜奥の外面）＋ Fly（最終位置）＋ Fly固定ネジ。案ごとに X 方向へ 60mm ずらして配置
import sys
from build123d import *
#   部品名は英字（STEPに日本語名を入れるとFusionで文字化けするため）：Option1＝案1、Option2＝案2、Option3＝案3
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'
FLOOR_TOP, BOARD_BOTTOM = 1.0, 0.095 - 1.59
FLY_HOLES = [(-9.5, 33.722), (9.5, 33.722)]
SEAT_X, SEAT_Y0, SEAT_Y1 = 12.5, 28.07, 38.6
STOP_GAP = 0.2
POCKET_X, POCKET_Y0, POCKET_R, POCKET_FLOOR = 7.5, 29.57, 1.5, -5.305
TAP_D, TAP_BOTTOM = 1.6, BOARD_BOTTOM - 4.5
CH_V = (-7.5, 7.5, -5.923, SEAT_Y0 + 0.01)
WIN_W, WIN_H, WIN_R, REC_W, REC_H, REC_R = 9.34, 3.56, 1.45, 14.34, 8.56, 3.95
WALL_IN, WIN_T, WALL_OUT, USB_C = 38.6, 1.0, 46.6, (0.0, -2.655)
DX = 60.0

bottom = import_step(f'{OUT}/ACUITY47_step2_bottom.step')
asm = import_step(f'{OUT}/ACUITY47_step4_assembly.step')
D = {c.label: c for c in asm.children}
fly = [v for k, v in D.items() if 'Fly' in k and 'Screw' not in k][0]
fscr = D['FlyScrews_M2x5_button']
board = max(fly.solids(), key=lambda s: s.bounding_box().size.X * s.bounding_box().size.Y if s.bounding_box().size.Z < 1.7 else 0)
bf = sorted([f for f in board.faces() if f.geom_type == GeomType.PLANE and f.normal_at().Z < -0.99], key=lambda f: -f.area)[0]
bface = Face(bf.outer_wire())

H = FLOOR_TOP + 0.01 - BOARD_BOTTOM
def ext(face):
    face = face.moved(Location((0, 0, BOARD_BOTTOM - face.center().Z)))
    return extrude(face, H, dir=(0, 0, 1))    # 基板の下面は法線が下向きなので、上向きを指定
def box(x0, x1, y0, y1):
    return Box(x1 - x0, y1 - y0, H, align=(Align.MIN, Align.MIN, Align.MIN)).moved(Location((x0, y0, BOARD_BOTTOM)))
ear = ext(offset(bface, STOP_GAP, kind=Kind.ARC))
cen = box(-7.5, 7.5, SEAT_Y0, SEAT_Y1)                  # ケーブルが通る中央（今のまま）
seats = {
    'Option1_all_around_0.2': ear.fuse(cen).clean(),
    'Option2_front_half_0.2': ear.fuse(cen).fuse(box(-SEAT_X, SEAT_X, FLY_HOLES[0][1], SEAT_Y1)).clean(),
    'Option3_no_stop': box(-SEAT_X, SEAT_X, SEAT_Y0, SEAT_Y1),
}
seats['Option3_no_stop'] = fillet(seats['Option3_no_stop'].edges().filter_by(Axis.Z).filter_by(lambda e: e.center().Y > SEAT_Y0 + 1), 1.5)

def rrect_xy(x0, x1, y0, y1, r, z0, z1):
    return extrude(Plane.XY.offset(z0) * Pos((x0 + x1) / 2, (y0 + y1) / 2) * RectangleRounded(x1 - x0, y1 - y0, r), z1 - z0)
def rrect_xz(w, h, r, y0, y1):
    pl = Plane(origin=(USB_C[0], y0, USB_C[1]), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
    return extrude(pl * RectangleRounded(w, h, r), y1 - y0)
common = [rrect_xy(-POCKET_X, POCKET_X, POCKET_Y0, SEAT_Y1, POCKET_R, POCKET_FLOOR, BOARD_BOTTOM + 0.01),
          Box(15, CH_V[3] - 15, H, align=(Align.CENTER, Align.MIN, Align.MIN)).moved(Location((0, 15, BOARD_BOTTOM))),  # 溝の縦の帯（切り出し範囲内）
          rrect_xz(WIN_W, WIN_H, WIN_R, WALL_IN - 0.01, WALL_IN + WIN_T + 0.01),
          rrect_xz(REC_W, REC_H, REC_R, WALL_IN + WIN_T, WALL_OUT + 1.0)]
common += [Cylinder(TAP_D / 2, BOARD_BOTTOM - TAP_BOTTOM, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, TAP_BOTTOM))) for x, y in FLY_HOLES]

chunk0 = bottom & Box(44, 30, 60, align=(Align.CENTER, Align.MIN, Align.CENTER)).moved(Location((0, 18, 0)))
kids = []
for i, (name, seat) in enumerate(seats.items()):
    c = chunk0 - seat
    for k in common:
        c = c - k
    # 基板と座のすき間を測る
    gaps = [round(board.distance_to(f), 3) for f in c.faces() if abs(f.normal_at().Z) < 0.01 and f.bounding_box().min.Z < BOARD_BOTTOM + 0.5 and f.bounding_box().max.Z > BOARD_BOTTOM + 0.5 and f.bounding_box().max.Y > 27]
    print(name, 'min gap board-wall', min(gaps), 'interf', round((c & board).volume, 4) if (c & board) else 0)
    loc = Location((-DX + i * DX, 0, 0))
    c = c.moved(loc); c.label = f'{name}_Bottom'; c.color = Color(0.90, 0.69, 0.48)
    f = Compound([s for s in fly.solids()]).moved(loc); f.label = f'{name}_Fly'; f.color = Color(0.2, 0.5, 0.25)
    s = Compound(fscr.solids()).moved(loc); s.label = f'{name}_Screws'; s.color = Color(0.3, 0.3, 0.3)
    kids.append(Compound(children=[c, f, s], label=name))
out = Compound(children=kids, label='Fly_seat_3_options')
export_step(out, f'{OUT}/④当て面_3案_部分モデル.step')
