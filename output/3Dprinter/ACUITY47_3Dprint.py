# ACUITY47 3Dプリント試作用データ（Bambu Lab A1 mini、PLA）。元データ：step13 のトップ・ボトム・ウェイト（形は変えない。2026-11-30 に step12 → step13）
#   使い方：python output/3Dprinter/ACUITY47_3Dprint.py <リポジトリのルート> [段階名 既定 step13]
#   出力：output/3Dprinter/ に部品ごとの STEP と STL（印刷する向きに置き、底を Z=0 にしたもの）
# 方針（本人の指示 2026-11-30：A1 miniで無理なく印刷できる位置で分割、ネジ止めは考えなくてよい）
#   - A1 mini の造形サイズは 180×180×180（販売店・仕様書の値）。ケースは長さ237.6なので左右に2分割、ウェイト（耳まで199.0）は斜めに置けば1つで入る
#   - 分割の位置は、断面が外壁と床だけになる所（ネジ・Fly・USB・タブ・棚に掛からない所）：ボトムは X=-18、トップは X=+18
#     （|X| 14〜22 が、ケースのネジの座繰り X±25 と Flyまわりの X±13 の間で断面が単純な範囲。上下で継ぎ目をずらし、重ねたときに継ぎ目が揃わないようにする）
#   - 位置合わせ：切り口にフィラメント（φ1.75）を差す穴 φ2.0×深さ4 を前後の壁に1つずつ（両側の部品に同じ位置）。接着は瞬間接着剤などを想定
#   - 印刷の向き：トップは上の面を下、ボトムは底面を下（7°傾けて底面を水平に）、ウェイトは上の面を下にして45°回す。どれもサポートなしで印刷できる向き
import sys, math
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
STAGE = sys.argv[2] if len(sys.argv) > 2 else 'step13'
OUT = f'{ROOT}/output/3Dprinter'
top = import_step(f'{ROOT}/output/ACUITY47_{STAGE}_top.step')
bot = import_step(f'{ROOT}/output/ACUITY47_{STAGE}_bottom.step')
wgt = import_step(f'{ROOT}/output/ACUITY47_{STAGE}_weight.step')
T7 = math.tan(math.radians(7))
def zb(y): return -1.0 - T7 * (y + 46.6)          # ボトムの底面の高さ（プレート基準）

XS_BOT, XS_TOP = -18.0, 18.0
PIN_D, PIN_DEPTH = 2.0, 4.0     # 深さ4：ケースのネジ穴（X±25）まで0.75以上残す
BED = 180.0

def split(shape, xs):
    L = shape & Box(400, 400, 400, align=(Align.MAX, Align.CENTER, Align.CENTER)).moved(Location((xs, 0, 0)))
    R = shape & Box(400, 400, 400, align=(Align.MIN, Align.CENTER, Align.CENTER)).moved(Location((xs, 0, 0)))
    return L, R

def pins(xs, pts):
    """切り口 X=xs に、両側へ深さ PIN_DEPTH の穴（Y,Z の位置）"""
    c = None
    for (y, z) in pts:
        p = Cylinder(PIN_D / 2, 2 * PIN_DEPTH, rotation=(0, 90, 0)).moved(Location((xs, y, z)))
        c = p if c is None else c + p
    return c

# ピンの位置：前後の壁（厚さ8）の真ん中。高さは壁の上下の真ん中
TOP_PINS = [(-42.6, 11.6), (42.6, 11.6)]
BOT_PINS = [(-42.6, (zb(-42.6) + 6.6) / 2), (42.6, (zb(42.6) + 6.6) / 2)]

def check_pins_inside(shape, xs, pts):
    """ピン穴が完全に材料の中にあるか（穴の体積＝部品と重なる体積）"""
    for (y, z) in pts:
        p = Cylinder(PIN_D / 2 + 0.7, 2 * PIN_DEPTH + 1.4, rotation=(0, 90, 0)).moved(Location((xs, y, z)))   # 穴の周りと奥に0.7以上の肉が残るか
        ov = (shape & p).volume
        assert abs(ov - p.volume) < 1e-3, f'pin at {(xs, y, z)}: wall < 0.7 around the hole ({ov:.3f} / {p.volume:.3f})'

check_pins_inside(top, XS_TOP, TOP_PINS)
check_pins_inside(bot, XS_BOT, BOT_PINS)

topL, topR = split(top - pins(XS_TOP, TOP_PINS), XS_TOP)
botL, botR = split(bot - pins(XS_BOT, BOT_PINS), XS_BOT)

# ---- 印刷する向き ----
def to_bed(shape):
    bb = shape.bounding_box()
    return shape.moved(Location((-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z)))

def orient_top(s):      # 上の面（z'16.6）を下に
    return to_bed(s.rotate(Axis.X, 180))
def orient_bot(s):      # 底面を下に：底面の法線 -n=(0,-sin7,-cos7) を -Z へ（X軸まわりに +7°）
    return to_bed(s.rotate(Axis.X, 7))
def orient_wgt(s):      # 上の面（z'1.0）を下にして、斜めに置く
    return to_bed(s.rotate(Axis.X, 180).rotate(Axis.Z, 45))

parts = {
    'top_L': orient_top(topL), 'top_R': orient_top(topR),
    'bottom_L': orient_bot(botL), 'bottom_R': orient_bot(botR),
    'weight': orient_wgt(wgt),
}
for name, s in parts.items():
    bb = s.bounding_box()
    sz = (bb.size.X, bb.size.Y, bb.size.Z)
    # 斜めに置いたウェイトは外接箱では大きく見えるので、ベッドの正方形に入るかを頂点で確かめる
    ok = max(sz[0], sz[1]) <= BED - 5 and sz[2] <= BED
    assert ok, f'{name} does not fit: {sz}'
    assert len(s.solids()) == 1, f'{name}: {len(s.solids())} solids'
    # 底（Z=0）に接する面の面積（ベッドに乗る面）
    base = sum(f.area for f in s.faces() if abs(f.normal_at().Z + 1) < 1e-4 and abs(f.center().Z) < 1e-3)
    print(f'{name:9s} size {sz[0]:6.1f} x {sz[1]:6.1f} x {sz[2]:5.1f}  volume {s.volume/1000:6.1f} cm3  PLA approx. {s.volume/1000*1.24:5.1f} g (100% infill)  bed contact {base:6.0f} mm2')
    s.label = name
    export_step(s, f'{OUT}/ACUITY47_3Dprint_{name}.step')
    export_stl(s, f'{OUT}/ACUITY47_3Dprint_{name}.stl', tolerance=0.01, angular_tolerance=0.1)

# 分割したものを元に戻すと元の形（ピン穴を除く）と同じになるか
for name, whole, (a, b), xs, pts in (('top', top, (topL, topR), XS_TOP, TOP_PINS), ('bottom', bot, (botL, botR), XS_BOT, BOT_PINS)):
    ref = whole - pins(xs, pts)
    d = abs((a.volume + b.volume) - ref.volume)
    print(f'{name}: L+R volume {a.volume + b.volume:.3f} vs original-with-pin-holes {ref.volume:.3f} (diff {d:.4f})')
    assert d < 1e-2
print('pins top', TOP_PINS, 'bottom', [(y, round(z, 3)) for y, z in BOT_PINS])
