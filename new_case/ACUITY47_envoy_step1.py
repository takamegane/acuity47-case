# new_case モデリング① Envoy 風の外観（2026-11-30）
#   使い方：python new_case/ACUITY47_envoy_step1.py <リポジトリのルート>
#   元データ：1つ目のケースの提出版 step13（output/ACUITY47_step13_top.step・_bottom.step・_weight.step）。step13 のデータは変えない
#   座標はプレート基準（Z＝z'）。底面（机に置く面）は zb(y) = -1 - tan7°·(y+46.6)、内向きの法線 n=(0, sin7°, cos7°)
# 本人決定（2026-11-30）：
#   ・側面の下の斜めの削り：四方全部。底面を外の縁から d=3.5、外の面を底の縁から h=5.0（外の面に沿って）
#   ・上面の外の縁：R なし（鋭角）。はじめ R1 としたが、写真（ほぼ鋭角）を見て本人が R なしに変更（2026-11-30）
#   ・ケース締結ネジ8本：前後の壁の内側寄り Y±40.6 へ（今まで Y±42.6）。座繰り φ4.5 → φ4.0（頭 D3.5 とのすき間 片側0.25）
#     四隅の4本は、左右の斜め（d3.5）と座繰りが当たらないよう X±114.8 → X±102.5 へ
#     （トップのタブのポケット X 約99.5 とゴム足の座繰り φ8.4・中心 X±108.7・Y±36.5 の間。Claude判断）
#   ・外の角（上から見た縦の角）：R をつけない（鋭角）。本人の指示（2026-11-30）：まず Envoy に近い形を再現することから始める
#   ・ゴム足（座繰り）はなくす（本人の指示 2026-11-30。位置はあとで決め直す）
# 変えていないもの：外形 237.6×93.2、縁の高さ z'16.6、分割 z'6.6、傾き7°、中の形（空洞・Fly・USB・ケーブル溝・窓・棚）、ウェイト
# 縁の扱い：本人の指示（2026-11-30）「ケース全ての角を面取りなしで作成すること」
#   ・面取りは一つも入れない。step13 から引き継いだ面取りも埋め戻す：
#     外形の縁の C0.2（⑤）、上面の内の縁＝キーキャップの周りの C0.2（⑤）、底面の窓の縁の C0.8（⑬）
#   ・継ぎ目・斜めの削りの上下の縁・外の縦の角も、面取りなし（ピン角）
#   ・上面の外の縁も R なし（ピン角）。外形の角はすべてピン角
import sys, math
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'
NEW = f'{ROOT}/new_case'
NAME = 'ACUITY47_envoy_step1'

S7, C7, T7 = math.sin(math.radians(7)), math.cos(math.radians(7)), math.tan(math.radians(7))
def zb(y): return -1.0 - T7 * (y + 46.6)
NB = Vector(0, -S7, -C7)                          # 底面の外向きの法線
BOT = Plane(origin=(0, -46.6, -1.0), x_dir=(1, 0, 0), z_dir=(0, S7, C7))
OXH, OYH = 118.8, 46.6                            # 外形の半分
SPLIT, RIM = 6.6, 16.6
R_CORNER = 0.0                                    # 外の縦の角：R なし（鋭角）。本人の指示 2026-11-30「まず Envoy に近い形を再現する。角は R をつけない」
R_EDGE = 0.0                                      # 上面の外の縁（0 のときは丸めない）
BEV_D, BEV_H = 3.5, 5.0                           # 斜めの削り（d：底面の幅、h：外の面の高さ）
# 窓（output/ACUITY47_step11.py と同じ。⑬で底面側の縁に C0.8）
PW, PH, PR, SHIFT = 175.0, 31.3, 1.6, 7.4
WIN_CH = 0.8
# ケース締結ネジ
OLD_XS, OLD_Y = (-114.8, -25.0, 25.0, 114.8), 42.6
NEW_XS, NEW_Y = (-102.5, -25.0, 25.0, 102.5), 40.6
LEN = {-1: 10.0, 1: 16.0}                         # 手前 M2×10、奥 M2×16（step13 と同じ）
TIP = SPLIT + 4.0                                 # ネジ先 z'10.6
OLD_CB, NEW_CB, THRU = 4.5, 4.0, 2.4
TAP_D, TAP_DRILL = 1.6, 6.5
# USB の外側の座繰り（output/ACUITY47_step4.py と同じ）
USB_C = (0.0, -2.655); REC_W, REC_H, REC_R = 14.34, 8.56, 3.95; WALL_IN, WIN_T = 38.6, 1.0

top = import_step(f'{OUT}/ACUITY47_step13_top.step')
bot = import_step(f'{OUT}/ACUITY47_step13_bottom.step')
wgt = import_step(f'{OUT}/ACUITY47_step13_weight.step')
v_top0, v_bot0 = top.volume, bot.volume

def cyl(r, z0, z1, x, y):
    return Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, z0)))
def slab(z0, z1, inset):   # 外形の外周の厚み inset の帯（角は直角）
    outer = Box(2 * OXH + 2, 2 * OYH + 2, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, z0)))
    inner = Box(2 * (OXH - inset), 2 * (OYH - inset), z1 - z0 + 2, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, z0 - 1)))
    return outer - inner

# ---- 1. 今の外周の面取り（C0.2）と、ケース締結ネジの穴を埋める ----
top = top + slab(SPLIT, RIM, 0.5)                 # 上面より上・外形より外は、次の 2 の外形で切り落とす
bot = bot + slab(-20.0, SPLIT, 0.5)
for s in (-1, 1):
    for x in OLD_XS:
        bot = bot + cyl(OLD_CB / 2 + 0.05, -20.0, SPLIT, x, s * OLD_Y)
        top = top + cyl(TAP_D / 2 + 0.05, SPLIT, SPLIT + TAP_DRILL + 1.5, x, s * OLD_Y)

# ゴム足の座繰り（φ8.4×深さ0.5、中心 X±108.7・Y±36.5、底面に垂直。⑦）を埋める：本人の指示（2026-11-30）「ゴム足の位置は変更できるので、ゴム足は削除してよい」
for fx in (-108.7, 108.7):
    for fy in (-36.5, 36.5):
        fpl = Plane(origin=(fx, fy, zb(fy)), x_dir=(1, 0, 0), z_dir=(0, S7, C7))
        bot = bot + fpl * Pos(0, 0, -1.0) * Cylinder(8.4 / 2 + 0.05, 1.0 + 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
# 上面の内の縁（キーキャップの周り）の C0.2 を埋める：内径 229.6×77.2・R1.5 の外側 0.5 の帯、z' 16.0〜16.6
rim = extrude(Plane.XY.offset(RIM - 0.6) * (RectangleRounded(229.6 + 1.0, 77.2 + 1.0, 2.0) - RectangleRounded(229.6, 77.2, 1.5)), 0.6)
top = top + rim
# 底面の窓の縁の C0.8 を埋める：窓の外側 1.0 の帯、底面から 1.0（窓の壁は底面に垂直）
O = SHIFT * C7
wpl = Plane(origin=(0, O, zb(O)), x_dir=(1, 0, 0), z_dir=(0, S7, C7))
bot = bot + extrude(wpl * Pos(0, 0, -0.5) * (RectangleRounded(PW + 2.0, PH + 2.0, PR + 1.0) - RectangleRounded(PW, PH, PR)), 1.5)

# ---- 2. 新しい外形（角 R なし、斜めの削り、上面の外の縁 R なし）で切る ----
_rect = RectangleRounded(2 * OXH, 2 * OYH, R_CORNER) if R_CORNER > 0 else Rectangle(2 * OXH, 2 * OYH)
env = extrude(Plane.XY.offset(-20) * _rect, RIM + 20)
env = env & (BOT * Box(600, 600, 100, align=(Align.CENTER, Align.CENTER, Align.MIN)))
bf = [f for f in env.faces() if (f.normal_at() - NB).length < 1e-6]
assert len(bf) == 1
env = chamfer(bf[0].outer_wire().edges(), length=BEV_D, length2=BEV_H, reference=bf[0])
tf = [f for f in env.faces() if f.normal_at().Z > 1 - 1e-9 and abs(f.center().Z - RIM) < 1e-6]
assert len(tf) == 1
if R_EDGE > 0:
    env = fillet(tf[0].outer_wire().edges(), R_EDGE)
top = top & env
bot = bot & env

# ---- 3. USB の外側の座繰りを掘り直す（1 で外周を埋めたため） ----
pl = Plane(origin=(USB_C[0], WALL_IN + WIN_T, USB_C[1]), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
bot = bot - extrude(pl * RectangleRounded(REC_W, REC_H, REC_R), OYH + 1.0 - WALL_IN - WIN_T)

# ---- 4. 新しいケース締結ネジの穴 ----
for s in (-1, 1):
    y = s * NEW_Y
    seat = TIP - LEN[s]
    for x in NEW_XS:
        bot = bot - cyl(NEW_CB / 2, zb(y + NEW_CB / 2) - 1.0, seat, x, y)
        bot = bot - cyl(THRU / 2, seat - 0.01, SPLIT + 0.01, x, y)
        cone_h = (TAP_D / 2) / math.tan(math.radians(59))
        drill = cyl(TAP_D / 2, SPLIT - 0.01, SPLIT + TAP_DRILL, x, y)
        cone = Cone(TAP_D / 2, 0, cone_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, SPLIT + TAP_DRILL)))
        top = top - drill.fuse(cone)

top, bot = top.clean(), bot.clean()
for s, nm, lab, col in ((top, 'top', 'Top_case', (0.56, 0.70, 0.85)), (bot, 'bottom', 'Bottom_case', (0.90, 0.69, 0.48)),
                        (wgt, 'weight', 'Weight', (0.62, 0.64, 0.66))):
    s.label = lab; s.color = Color(*col)
    assert s.is_valid and len(s.solids()) == 1, nm
    export_step(s, f'{NEW}/{NAME}_{nm}.step')
    print(nm, 'vol', round(s.volume, 1), 'valid', s.is_valid, 'solids', len(s.solids()),
          'small faces', len([f for f in s.faces() if f.area < 0.01]), 'short edges', len([e for e in s.edges() if e.length < 0.02]))
print('volume change: top', round(top.volume - v_top0, 1), '/ bottom', round(bot.volume - v_bot0, 1))
print('mass 6061 (2.70): top %.0f g / bottom %.0f g' % (top.volume / 1000 * 2.70, bot.volume / 1000 * 2.70))
