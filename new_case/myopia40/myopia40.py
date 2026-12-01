# myopia40：Mode Designs Envoy（65%）の写真と公式の資料から読み取った形を、40%（12×4 キー）に当てはめたデザイン検討用のケース（2026-11-30）
#   本人の指示：今までの設計データ（ACUITY47 の step1〜13・envoy_step1）とは関係なく、渡した画像と Claude が調べた Envoy の資料をもとに作る。
#               大事なのはデザイン。PCB・プレート・スイッチ・キーキャップは不要
#   使い方：python new_case/myopia40/myopia40.py <出力フォルダ>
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
if os.environ.get('MYOPIA40_BZ'):                # 比較用：MYOPIA40_BZ="左右,手前奥" で縁の幅を上書き
    BZ_SIDE, BZ_FB = (float(v) for v in os.environ['MYOPIA40_BZ'].split(','))
W, D = GRID_W + 2 * BZ_SIDE, GRID_D + 2 * BZ_FB  # 240.6 × 90.2
OPEN_W, OPEN_D, OPEN_R = 229.6, 77.2, 1.5     # 内径（ベースと同じ。キーの並び＋1、内の角 R1.5）
TILT = 7.0                                     # 上面の傾き［°］（本人決定：ベースと同じ）
CAV_DEPTH = 16.1                               # 上の縁から床の上面まで（上面に垂直）。【本人決定 2026-11-30】ベースの 15.6 から 1.0 深く（床の上面 z'1.0 → 0.0）。【本人決定 2026-11-30】さらに 0.5 浅く 16.1（床の上面 z'0.5。スナップの足の底 z'1.0 と 0.5。万一当たれば足を少し切って対応＝本人）。
                                               # PCB スナップの脚の底（z'1.0）と床の間に、打鍵で沈む分のすき間 1.0 を作るため（ケースを高くして床を下げる）
# マウントポスト（【本人決定 2026-11-30】PCB スナップを載せる。bakeneko60 を参考）：PCB の切り欠き8か所（手前・奥 X±38.1・±95.25）
#   形：PCB の切り欠きを内側へ 0.4 ずらした形。切り欠きは奥が丸い U 字（KiCad の基板外形：幅 5.84、奥の円弧 半径 約3.358・中心は PCB の縁から外へ 0.853、深さ 2.5）
#       → ポストは幅 5.04（片側 0.4）、先は半径 2.958 の円弧（切り欠きの奥と 0.4）、手前・奥の内壁から内側へ 約3.13
#   上面 z'5.6：スナップの中央の上の部分の下面（＝PCB の上面の高さ。bakeneko60 と同じ）。PCB はスナップの溝につり下がり、スナップの中央がポストに乗る
#   （はじめ 四角・上面 z'6.0 で作ったが、干渉チェックでスナップに 0.4・PCB の切り欠きの丸みに当たったので直した）
POST_X = (-95.25, -38.1, 38.1, 95.25); POST_TOP = 5.6
NOTCH_HW, NOTCH_R, NOTCH_CY, POST_CLR = 2.92, 3.358, 38.428, 0.4   # 切り欠きの半幅・円弧の半径・円弧の中心の Y（PCB 中心から）・すき間
POST_R, POST_IN = 2.864, 0.161   # ポストの円の半径と、円の中心の内壁からの距離（17-7 v2 から実測。本人の指示 2026-11-30 で 17-7 の形に合わせた）
POST_FIL = 1.5   # ポストと壁の入隅の R（本人決定 2026-11-30。⌀3 の刃物＝空洞の角 R1.5 と同じ）。スナップの脚の内側はポストの側面から 0.997：R1.0 で 0.13、R0.8 で 0.28、R1.5 で 0.006（実測）
H_FRONT = 18.5                                 # 手前の高さ。【本人の指示 2026-12-01】「前面の高さを 18.5 にしたうえでチルト角を 7 度に」
                                               # （それまでは 床の上面から 2.0＝ベースの決まりで決まる 18.22。中の空洞は上面からの深さのまま変えないので、床が 0.28 厚くなる）
FLOOR_FRONT = H_FRONT - CAV_DEPTH / math.cos(math.radians(TILT))   # 床の厚さ（手前の外の端で。床の上面を延ばした面から底面まで）＝ 2.28
H_BACK = H_FRONT + D * math.tan(math.radians(TILT))
# 下の斜めの削り（四方）【本人計測・本人決定 2026-12-01】本人の Envoy を定規で測った値（縁が立っていないので、おおよその値＝本人）：
#   削りの線（外の面と削りの境）は机から 前 8・奥 13（本人：前の高さ 19・線は上面から 11、奥の高さ 29・線は上面から 16。高さの基準は「机から」＝本人決定）
#   横の線は前の角と奥の角をまっすぐつなぐ（本人）。底の縁の深さ（外の面から内側へ、机の高さで）：前 2・奥 10・左右 7（本人）
#   横の削りは案A（本人決定）：1枚の平らな面（角度一定 約56°）。深さは中央で 7、前の端 約5.4・奥の端 約8.3 と少し変わる
#   （深さ 7 一定にすると面がねじれるため。比較図は本人に提示済み）
#   今までの形（前 45°×7・奥 45°×10・左右は上の縁から 4 下より 76°）は、写真の読み違いだったので置き換えた（本人の指摘 2026-12-01）
#   【本人決定 2026-12-01】削りの角度を 5° 単位にする（深さがずれるのは許容＝本人）：計測からの角度 前 76.0°・奥 52.4°・左右 56.3° → 前 75°・奥 50°・左右 55°
#   削りの線の高さ（8・13）はそのままで、深さを角度から決める
BEV_ZF, BEV_ZB = 8.0, 13.0                     # 削りの線の高さ（机から）：前・奥
BEV_AF, BEV_AB, BEV_AS = 75.0, 50.0, 60.0      # 削りの角度（水平から）：前・奥・左右。左右は【本人の指示 2026-12-01】55° → 60°（一番薄い所 1.62 → 2.25）
BEV_DF = BEV_ZF / math.tan(math.radians(BEV_AF))            # 底の縁の深さ：前 2.14
BEV_DB = BEV_ZB / math.tan(math.radians(BEV_AB))            # 奥 10.91
BEV_DS = (BEV_ZF + BEV_ZB) / 2 / math.tan(math.radians(BEV_AS))   # 左右（前後の中央 Y=0 で）6.06（55° のとき 7.35）
Z_USB = 12.5                                   # USB の口の中心の高さ（見た目だけの仮の位置）。2026-12-01 の削りの作り直しで、奥の削りの線（13）にかかっている。Fly・USB の検討で決め直す
USB_W, USB_H, USB_R, USB_DEPTH = 10.0, 4.0, 1.8, 3.0   # USB の口（見た目だけ。中の部品は作らない）

ang = math.radians(TILT)
n_top = Vector(0, -math.sin(ang), math.cos(ang))
TOP = Plane(origin=(0, 0, (H_FRONT + H_BACK) / 2), x_dir=(1, 0, 0), z_dir=n_top)   # 上面
def z_top(y): return (H_FRONT + H_BACK) / 2 + y * math.tan(ang)
def z_floor(y): return z_top(y) - CAV_DEPTH / math.cos(ang)

# ---- ケース（1つの部品） ----
case = extrude(Rectangle(W, D), H_BACK + 10)
case = case & (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MAX)))
def cut_plane(case, p0, p1, p2, out):          # 3点を通る平らな面で、out の向きの側を削る
    n = (p1 - p0).cross(p2 - p0).normalized()
    if n.dot(out) < 0: n = -n
    return case - (Plane(origin=p0, z_dir=n) * Box(3000, 3000, 500, align=(Align.CENTER, Align.CENTER, Align.MIN)))
def z_bev(y): return BEV_ZF + (BEV_ZB - BEV_ZF) * (y + D / 2) / D   # 削りの線の高さ（外の面の上で）
case = cut_plane(case, Vector(0, -D / 2, BEV_ZF), Vector(1, -D / 2, BEV_ZF), Vector(0, -D / 2 + BEV_DF, 0), Vector(0, -1, -1))   # 前
case = cut_plane(case, Vector(0, D / 2, BEV_ZB), Vector(1, D / 2, BEV_ZB), Vector(0, D / 2 - BEV_DB, 0), Vector(0, 1, -1))     # 奥
for sx in (1, -1):                                                                                                              # 左右（案A：平らな面）
    case = cut_plane(case, Vector(sx * W / 2, -D / 2, BEV_ZF), Vector(sx * W / 2, D / 2, BEV_ZB), Vector(sx * (W / 2 - BEV_DS), 0, 0), Vector(sx, 0, -1))
env = case                                     # 外形（空洞を掘る前）
case = case - extrude(TOP * Pos(0, 0, 1.0) * RectangleRounded(OPEN_W, OPEN_D, OPEN_R), -(CAV_DEPTH + 1.0))   # 中の空洞（上は開いている）
# マウントポスト（上面の座標：z_local＝z'−16.6。床 z'0.0 の 0.1 下から上面 z'6.0 まで。壁へ 0.1 食い込ませてつなぐ）
h = POST_TOP - (16.6 - CAV_DEPTH) + 0.1
for px in POST_X:
    for sy in (-1, 1):
        # 形は 17-7 v2（本人の実績。支給/17-7_v2.step から実測）に合わせる（本人の指示 2026-11-30「形は17-7に合わせてください」）：
        #   半径 POST_R の円（中心は内壁から POST_IN 内）を、R POST_FIL のフィレットで直接壁につなげる。まっすぐな側面はない
        cy = sy * (OPEN_D / 2 - POST_IN)
        sk = Pos(px, cy) * Circle(POST_R) + Pos(px, sy * (OPEN_D / 2 + 0.05)) * Rectangle(2 * POST_R + 2 * POST_FIL + 4, 0.1)   # 壁の中の帯（入隅の頂点を作るため）
        sk = sk & Pos(px, sy * (OPEN_D / 2 + 0.1) / 2) * Rectangle(40, OPEN_D / 2 + 0.1)   # 円の壁の外へはみ出す分を落とす
        xw = math.sqrt(POST_R ** 2 - POST_IN ** 2)
        vs = [v for v in sk.vertices() if abs(abs(v.Y) - OPEN_D / 2) < 1e-3 and abs(abs(v.X - px) - xw) < 1e-3]
        assert len(vs) == 2, len(vs)
        sk = fillet(vs, POST_FIL)
        case = case + extrude(TOP * Pos(0, 0, (POST_TOP - 16.6) - h) * sk, h)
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
    export_step(s, os.path.join(OUT, f'myopia40_{lab.lower()}.step'))
asm = Compound(children=[p[0] for p in parts], label='myopia40')
export_step(asm, os.path.join(OUT, 'myopia40_assembly.step'))
print(f'outer {W:.1f} x {D:.1f}, height front {H_FRONT:.2f} / back {H_BACK:.2f}, top tilt {TILT} deg')
k = BEV_DS / z_bev(0)
print(f'bevel line z front {BEV_ZF} / back {BEV_ZB}; depth front {BEV_DF} ({math.degrees(math.atan2(BEV_ZF, BEV_DF)):.1f} deg) / back {BEV_DB} ({math.degrees(math.atan2(BEV_ZB, BEV_DB)):.1f} deg) / side {BEV_DS} at Y0 ({math.degrees(math.atan2(1, k)):.1f} deg), side depth at bottom ends {k * z_bev(-D / 2 + BEV_DF):.2f} / {k * z_bev(D / 2 - BEV_DB):.2f}')
print(f'case valid {case.is_valid} solids {len(case.solids())} vol {case.volume:.0f}')
print(f'usb center z {z_usb:.2f} (placeholder), front vertical face above bevel {H_FRONT - BEV_ZF:.2f}, back {H_BACK - BEV_ZB:.2f}')
print(f'posts: {len(POST_X) * 2} x  R{POST_R} (17-7 shape) + fillet R{POST_FIL}, reach {POST_R + POST_IN:.3f} top z\'{POST_TOP}; floor z\'{16.6 - CAV_DEPTH:.1f}')
print(f'floor top z: front edge of cavity {z_floor(-OPEN_D / 2):.2f}, back {z_floor(OPEN_D / 2):.2f}; floor at outer front (extended) {z_floor(-D / 2):.2f}')
# 一番薄い所：空洞（上の開口から床まで）と、ケースの外（外の面・斜めの面・底面）の最短距離
cav = extrude(TOP * Pos(0, 0, -0.01) * RectangleRounded(OPEN_W, OPEN_D, OPEN_R), -(CAV_DEPTH - 0.01))
outside = Box(W + 40, D + 40, H_BACK + 40, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -20))) - env
outside = outside - (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MIN)))   # 上面より上（開口の上）は除く
print(f'min wall (cavity to outside, excluding the top opening): {cav.distance_to(outside):.2f}')
