# envoy40：Mode Designs Envoy（65%）の写真と公式の資料から読み取った形を、40%（12×4 キー）に当てはめたデザイン検討用のケース（2026-11-30）
#   本人の指示：今までの設計データ（ACUITY47 の step1〜13・envoy_step1）とは関係なく、渡した画像と Claude が調べた Envoy の資料をもとに作る。
#               大事なのはデザイン。PCB・プレート・スイッチ・キーキャップは不要
#   使い方：python new_case/envoy40/envoy40.py <出力フォルダ>
#   座標：机に置いた向き。Z＝机からの高さ、Y＋が奥、X＋が右。単位 mm
#   形の読み取り（すべて写真からの推測。Mode の資料には寸法がない）：
#     ・上から見た縁の幅（envoy_01、キーの並びの外から）：左右 約6.3、手前・奥 約7.9（画素で測った。1U＝約80画素）
#     ・奥の面（envoy_24、真後ろ）：上の薄い縁 約1／飾りの帯 約7／その下の面 約5／斜めの削り 約7（約45°）→ 奥の高さ 約20
#       （横幅を 65% の 16U＋縁＝約317 と推測して換算）
#     ・斜めの削りは四方、角は斜めの面どうしがピン角で突き合わさる（envoy_19・18・12）
#     ・左右の端は、上の縁の細い帯を残してほとんどが斜め（envoy_16・18・19。本人の指摘 2026-11-30）
#     ・外から見える継ぎ目はない（1つのケースに見える）。Envoy の奥の面には横いっぱいの飾りの帯（木・銅など）があるが、本人の指示でなくした（2026-11-30）
#     ・底面：Envoy には細長いウェイトと点のゴム足があるが、本人の指示でなくした（2026-11-30）
#     ・USB は奥の面の中央、飾りの帯の下（envoy_24）
#   【本人決定 2026-11-30】このデザインを基本とする。PCB が入る大きさにする：
#     ・内径はベース（1つ目のケース）と同じ 229.6×77.2（キーの並び＋1。PCB は 227.55×75.15＝KiCad の基板外形で確認、片側 1.0 あく）
#     ・傾きはベースと同じ 7°
#     ・中の空洞：ベースと同じ縦の並び＝上の縁から床の上面まで 15.6（上面に垂直に測る）。床の上面は上面に平行
#       床の厚さ：ベースの決まり「手前の外側の端で 2.0」に合わせて、床の上面を延ばした面が手前の外の端で底面から 2.0（机に垂直に測る）→ 手前の高さが決まる
#     ・内の縦の角 R1.5（ベースと同じ）
#   外形の角・縁はすべてピン角（本人の指示「角は R をつけない」「面取りなし」を引き継ぐ）
import sys, math, os
from build123d import *
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
U = 19.05
COLS, ROWS = 12, 4
GRID_W, GRID_D = COLS * U, ROWS * U            # 228.6 × 76.2
BZ_SIDE, BZ_FB = 6.0, 7.0                      # 縁の幅（キーの並びの外から）。【本人決定 2026-11-30】左右 6.0・手前と奥 7.0（6.1・7.4 は中途半端な値のため）。はじめは 6.3・7.9 → 6.1・7.4
if os.environ.get('ENVOY40_BZ'):                # 比較用：ENVOY40_BZ="左右,手前奥" で縁の幅を上書き
    BZ_SIDE, BZ_FB = (float(v) for v in os.environ['ENVOY40_BZ'].split(','))
W, D = GRID_W + 2 * BZ_SIDE, GRID_D + 2 * BZ_FB  # 240.6 × 90.2
OPEN_W, OPEN_D, OPEN_R = 229.6, 77.2, 1.5     # 内径（ベースと同じ。キーの並び＋1、内の角 R1.5）
TILT = 7.0                                     # 上面の傾き［°］（本人決定：ベースと同じ）
CAV_DEPTH = 15.6                               # 上の縁から床の上面まで（上面に垂直。ベースと同じ）
FLOOR_FRONT = 2.0                              # 床の厚さ（手前の外の端で。ベースの決まり）
H_FRONT = CAV_DEPTH / math.cos(math.radians(TILT)) + FLOOR_FRONT
H_BACK = H_FRONT + D * math.tan(math.radians(TILT))
BEV_F, BEV_B = 7.0, 10.0                       # 手前・奥の斜めの削り（45°、底面の幅＝外の面の高さ）。【本人決定 2026-11-30】奥は 10（案V1。envoy_24 で斜めは奥の高さの約30%）
SIDE_BAND, SIDE_ANGLE = 4.0, 76.0              # 左右の端の斜め：上の縁から垂直に残す帯の幅・その下の平らな斜めの角度［°、水平から］
                                               # 【本人決定 2026-11-30】案B（envoy_16・18・19：左右の端は細い帯を残してほとんどが斜め）
Z_USB = 12.5                                   # USB の口の中心の高さ：奥の斜めの上の縁（10）の 2.5 上（前は斜め 7＋2.5＝9.5）。見た目だけの仮の位置
USB_W, USB_H, USB_R, USB_DEPTH = 10.0, 4.0, 1.8, 3.0   # USB の口（見た目だけ。中の部品は作らない）

ang = math.radians(TILT)
n_top = Vector(0, -math.sin(ang), math.cos(ang))
TOP = Plane(origin=(0, 0, (H_FRONT + H_BACK) / 2), x_dir=(1, 0, 0), z_dir=n_top)   # 上面
def z_top(y): return (H_FRONT + H_BACK) / 2 + y * math.tan(ang)
def z_floor(y): return z_top(y) - CAV_DEPTH / math.cos(ang)

# ---- ケース（1つの部品） ----
case = extrude(Rectangle(W, D), H_BACK + 10)
case = case & (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MAX)))
bf = [f for f in case.faces() if f.normal_at().Z < -0.999 and abs(f.center().Z) < 1e-6][0]
# 左右：上の縁から SIDE_BAND 下の線（上の縁に平行）を通り、SIDE_ANGLE で内側へ下がる平らな面で削る
#   上面が傾いているので、斜めの高さは手前で低く奥で高い（底面の幅も手前で細く奥で太い）
th = math.radians(SIDE_ANGLE)
for sx in (1, -1):
    u = Vector(0, math.cos(ang), math.sin(ang))
    v = Vector(-sx * math.cos(th), 0, -math.sin(th))
    nrm = u.cross(v).normalized()
    if nrm.dot(Vector(sx, 0, -1)) < 0: nrm = -nrm
    case = case - (Plane(origin=(sx * W / 2, 0, z_top(0) - SIDE_BAND), x_dir=u, z_dir=nrm) * Box(2000, 2000, 200, align=(Align.CENTER, Align.CENTER, Align.MIN)))
bf = [f for f in case.faces() if f.normal_at().Z < -0.999 and abs(f.center().Z) < 1e-6][0]
case = chamfer([e for e in bf.outer_wire().edges() if e.center().Y < -D / 2 + 8 and abs(e.tangent_at(0.5).X) > 0.99], BEV_F)   # 手前（45°）
bf = [f for f in case.faces() if f.normal_at().Z < -0.999 and abs(f.center().Z) < 1e-6][0]
case = chamfer([e for e in bf.outer_wire().edges() if e.center().Y > D / 2 - 15 and abs(e.tangent_at(0.5).X) > 0.99], BEV_B)   # 奥（45°）
env = case                                     # 外形（空洞を掘る前）
case = case - extrude(TOP * Pos(0, 0, 1.0) * RectangleRounded(OPEN_W, OPEN_D, OPEN_R), -(CAV_DEPTH + 1.0))   # 中の空洞（上は開いている）
# 奥の飾りの帯は、本人の指示（2026-11-30「背面の色が変わっている部分もなくしてください」）でなくした。奥の面は平ら
# USB の口（奥の面の中央。高さは前のまま z9.5＝斜めの上の縁の少し上。見た目だけで、空洞にはつながっていない。Fly の位置が決まったら直す）
z_usb = Z_USB
usb_pl = Plane(origin=(0, D / 2 + 0.01, z_usb), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
case = case - extrude(usb_pl * RectangleRounded(USB_W, USB_H, USB_R), USB_DEPTH)
# 底面のウェイトとゴム足は、本人の指示（2026-11-30「ゴム足やウェイトを取ってください」）でなくした。底面は平ら

parts = [(case, 'Case', (0.20, 0.25, 0.27))]
os.makedirs(OUT, exist_ok=True)
for s, lab, col in parts:
    s.label = lab; s.color = Color(*col)
    export_step(s, os.path.join(OUT, f'envoy40_{lab.lower()}.step'))
asm = Compound(children=[p[0] for p in parts], label='envoy40')
export_step(asm, os.path.join(OUT, 'envoy40_assembly.step'))
print(f'outer {W:.1f} x {D:.1f}, height front {H_FRONT:.2f} / back {H_BACK:.2f}, top tilt {TILT} deg, bevel front {BEV_F} / back {BEV_B} (45 deg)')
print(f'case valid {case.is_valid} solids {len(case.solids())} vol {case.volume:.0f}')
print(f'usb center z {z_usb:.2f}, front vertical face above bevel {H_FRONT - BEV_F:.2f}')
print(f'floor top z: front edge of cavity {z_floor(-OPEN_D / 2):.2f}, back {z_floor(OPEN_D / 2):.2f}; floor at outer front (extended) {z_floor(-D / 2):.2f}')
# 一番薄い所：空洞（上の開口から床まで）と、ケースの外（外の面・斜めの面・底面）の最短距離
cav = extrude(TOP * Pos(0, 0, -0.01) * RectangleRounded(OPEN_W, OPEN_D, OPEN_R), -(CAV_DEPTH - 0.01))
outside = Box(W + 40, D + 40, H_BACK + 40, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -20))) - env
outside = outside - (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MIN)))   # 上面より上（開口の上）は除く
print(f'min wall (cavity to outside, excluding the top opening): {cav.distance_to(outside):.2f}')
