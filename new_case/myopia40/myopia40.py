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
BEV_AF, BEV_AB, BEV_AS = 75.0, 75.0, 60.0      # 削りの角度（水平から）：前・奥・左右。左右は【本人の指示 2026-12-01】55° → 60°（一番薄い所 1.62 → 2.25）
                                               # 奥は【本人決定 2026-12-01】50° → 70°（深さ 10.91 → 4.73）：Fly をベースの位置（USB が内壁に付く）のまま入れるため（本人：厚さ 1.5 まで許容）
                                               # 【本人決定 2026-12-01】さらに 75°（深さ 3.48）＋ Fly を 1.6 下げる：USB の座繰りを奥の削りの線 13 の下に収めるため（上の端 14.49 → 12.87）。Fly まわりの一番薄い所 1.83
BEV_DF = BEV_ZF / math.tan(math.radians(BEV_AF))            # 底の縁の深さ：前 2.14
BEV_DB = BEV_ZB / math.tan(math.radians(BEV_AB))            # 奥 3.48（50° のとき 10.91、70° のとき 4.73）
BEV_DS = (BEV_ZF + BEV_ZB) / 2 / math.tan(math.radians(BEV_AS))   # 左右（前後の中央 Y=0 で）6.06（55° のとき 7.35）
Z_USB = 12.5                                   # USB の口の中心の高さ（見た目だけの仮の位置）。2026-12-01 の削りの作り直しで、奥の削りの線（13）にかかっている。Fly・USB の検討で決め直す
USB_W, USB_H, USB_R, USB_DEPTH = 10.0, 4.0, 1.8, 3.0   # USB の口（見た目だけ。中の部品は作らない）
# ---- Fly（ドーターボード）・USB・ケーブル溝（2026-12-01 検討中。ブランチ myopia40-resin＝レジン用） ----
#   【本人決定 2026-12-01】A：Fly を上面（PCB）と平行に置く（ベースと同じ向き）。手前へはずらさない（ベースの位置。USB が内壁に付く）
#     （はじめ B＝机と平行で作ったが、本人は A・70° を指定したつもりだった＝本人。B の設定 dict(d=0, tilt=True, dz=-1.1) も残す）
#     【本人決定 2026-12-01】Fly を 1.6 下げる（dz=−1.6、座の面 z′−1.495 → −3.095）：USB の座繰りを奥の削りの線の下に収めるため。奥の削りは 75°
#   加工の形はベース（output/ACUITY47_step4.py・step6.py、17-7 と同じ寸法）：裏返しの Fly を M2 で床に固定。
#     基板座＝基板の外形＋全周0.5（座の面 z'−1.495）＋奥へまっすぐ X±12.286、ポケット X±7.5・Y 29.57〜38.6・R2・底 z'−5.305、M2 下穴 ⌀1.6 深さ4.5、
#     USB の窓 9.34×3.56 R1.45（厚さ1.0）、外の座繰り 14.34×8.56 R3.95、ケーブル溝 L字（底 z'−1.495）。座・ポケット・穴・窓・座繰りは Fly と一緒に回す
#   経緯：奥の削り 50° のままだとポケットが削りの面から突き抜ける。手前へずらす案（A：上面と平行・4.0、B：机と平行・4.5）は、
#     ケースの奥と Fly の間が空くので不採用（本人）→ 奥の削りを 70° に立て、厚さは 1.5 まで許容（本人）
FLY_PLAN = 'A'
# 材料【本人の指示 2026-12-01】レジン（JLC3DP）で試作。アルミで再利用するかもしれないので、アルミ用のデータも別に残す
#   環境変数 MYOPIA40_MAT=alu で アルミ用（Fly の M2 はタップ：下穴 ⌀1.6・深さ 4.5＝ベースと同じ）→ ファイル名の後ろに「_アルミ」
#   なし（レジン）：Fly の M2 はインサートの予定（穴の寸法は検討中。今はアルミと同じ下穴）
MAT = os.environ.get('MYOPIA40_MAT', 'resin')
assert MAT in ('resin', 'alu')
FLY_SET = {'A': dict(d=0.0, tilt=False, dz=-1.6), 'B': dict(d=0.0, tilt=True, dz=-1.1)}
REPO = os.path.abspath(os.path.join(os.path.dirname(globals().get('__file__', 'new_case/myopia40/x')), '..', '..'))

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
if FLY_PLAN is None:
    # USB の口（仮。見た目だけで、空洞にはつながっていない）
    z_usb = Z_USB
    usb_pl = Plane(origin=(0, D / 2 + 0.01, z_usb), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    case = case - extrude(usb_pl * RectangleRounded(USB_W, USB_H, USB_R), USB_DEPTH)
else:
    fs = FLY_SET[FLY_PLAN]
    _asm = import_step(os.path.join(REPO, 'output/ACUITY47_step13_assembly.step'))
    _P = {c.label: c for c in _asm.children}
    FLY_SRC, FLYS_SRC = _P['TheFly_DaughterBoard_V4_2_v1'], _P['FlyScrews_M2x5_pan_U0205']
    BOARD_BOTTOM, POCKET_FLOOR, WALL_IN = -1.495, -5.305, 38.6
    FLOOR_Z = 16.6 - CAV_DEPTH
    TOPZ = FLOOR_Z + 0.6 + max(0.0, -fs['dz'])   # 座・ポケットは床の上面より上まで削る（空洞につながる）。下げる分（dz）だけ高くしておく（下げたあとも床の上面より上に届くように）
    def rrect(x0, x1, y0, y1, r, z0, z1):
        return extrude(Plane.XY.offset(z0) * Pos((x0 + x1) / 2, (y0 + y1) / 2) * RectangleRounded(x1 - x0, y1 - y0, r), z1 - z0)
    board = max(FLY_SRC.solids(), key=lambda s_: s_.volume if s_.bounding_box().size.X > 20 else 0)
    bf_ = sorted([f for f in board.faces() if f.geom_type == GeomType.PLANE and f.normal_at().Z < -0.99], key=lambda f: -f.area)[0]
    ear = offset(Face(bf_.outer_wire()), 0.5, kind=Kind.ARC)
    ear = ear.moved(Location((0, 0, BOARD_BOTTOM - ear.center().Z)))
    inner = extrude(ear, TOPZ - BOARD_BOTTOM, dir=(0, 0, 1))
    inner = inner + rrect(-7.5, 7.5, 28.07, 31.0, 0.01, BOARD_BOTTOM, TOPZ)
    with BuildSketch(Plane.XY.offset(BOARD_BOTTOM)) as sk_:
        with Locations((0, (33.722 + WALL_IN) / 2)): Rectangle(2 * 12.286, WALL_IN - 33.722)
        fillet([v for v in sk_.vertices() if abs(v.Y - WALL_IN) < 1e-6], 1.5)
    inner = inner + extrude(sk_.sketch, TOPZ - BOARD_BOTTOM)
    inner = inner + rrect(-7.5, 7.5, 29.57, WALL_IN, 2.0, POCKET_FLOOR, TOPZ)
    for hx in (-9.5, 9.5):
        inner = inner + Cylinder(0.8, 4.5, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((hx, 33.722, BOARD_BOTTOM - 4.5)))
    def rxz(w, h_, r, y0, y1):
        pl_ = Plane(origin=(0, y0, -2.655), x_dir=(1, 0, 0), z_dir=(0, 1, 0)); return extrude(pl_ * RectangleRounded(w, h_, r), y1 - y0)
    win = rxz(9.34, 3.56, 1.45, WALL_IN - 0.01, WALL_IN + 1.01)
    rec = rxz(14.34, 8.56, 3.95, WALL_IN + 1.0, WALL_IN + 30)
    def place(s_):   # ベースの位置 → 案の位置（プレート基準 z'）
        s_ = s_.moved(Location((0, -fs['d'], 0)))
        if fs['tilt']:
            py, pz = 38.1, -2.655                # 回す中心：ベースの USB の中心（手前へずらしたあとに、この点のまわりに回す）
            s_ = s_.moved(Location((0, -py, -pz))).moved(Location((0, 0, 0), (1, 0, 0), -TILT)).moved(Location((0, py, pz)))
        return s_.moved(Location((0, 0, fs['dz'])))
    def to_desk(s_): return s_.moved(Location((0, 0, -16.6))).moved(TOP.location)
    seat_front = 28.07 - fs['d']
    with BuildSketch(Plane.XY.offset(BOARD_BOTTOM)) as ch_:
        for (x0, x1, y0, y1) in ((-7.5, 73.367, -5.923, 7.677), (-7.5, 7.5, -5.923, seat_front + 1.0)):
            with Locations(((x0 + x1) / 2, (y0 + y1) / 2)): Rectangle(x1 - x0, y1 - y0)
        def near(x, y): return [v for v in ch_.vertices() if abs(v.X - x) < 1e-3 and abs(v.Y - y) < 1e-3]
        fillet(near(73.367, -5.923) + near(73.367, 7.677), radius=1.5)
        fillet(near(-7.5, -5.923), radius=3.0)
        fillet(near(7.5, 7.677), radius=3.0)
    chan = extrude(ch_.sketch, FLOOR_Z + 0.01 - BOARD_BOTTOM)
    FLY_INNER = to_desk(place(inner)); FLY_WIN = to_desk(place(win)); FLY_REC = to_desk(place(rec)); FLY_CH = to_desk(chan)
    # 回した座・ポケットの上（床の上面との間）に床の薄い縁が残らないよう、座とポケットの平面形（ベースの位置）を上面に垂直に z'−1.0 から床の上面の上まで削る
    #   （回すと座の面は z'−1.37〜−2.6 になる。−1.0 より上だけを削るので、基板を受ける面は減らない。最初これがなく Fly のコネクタが縁と 0.36 mm³ 重なった）
    with BuildSketch(Plane.XY.offset(-1.0)) as fp_:
        add(ear.moved(Location((0, 0, -1.0 - ear.center().Z))))
        with Locations((0, (28.07 + 31.0) / 2)): Rectangle(15.0, 31.0 - 28.07)
        with Locations((0, (33.722 + WALL_IN) / 2)): Rectangle(2 * 12.286, WALL_IN - 33.722)
        with Locations((0, (29.57 + WALL_IN) / 2)): RectangleRounded(15.0, WALL_IN - 29.57, 2.0)
    if fs['tilt']: FLY_INNER = FLY_INNER + to_desk(extrude(fp_.sketch, TOPZ + 1.0))   # 回したとき（案B）だけ要る
    case = case - FLY_INNER - FLY_WIN - FLY_REC - FLY_CH
    FLY_PART = to_desk(place(Compound(FLY_SRC.solids()))); FLYS_PART = to_desk(place(Compound(FLYS_SRC.solids())))
# 底面のウェイトは、本人の指示（2026-11-30「ゴム足やウェイトを取ってください」）でなくした
# ゴム足【本人決定 2026-12-01】4 点、底面（机に触れる面）の各角に置く。種類はベース（ACUITY47 ⑦の本人決定）と同じ 3M CS-101（ドーム形 φ7.9×高さ2.2）、
#   座繰り φ8.4×深さ0.5（ゴム足は底面から 1.7 出る）。位置：座繰りの縁が底面の縁から FOOT_EDGE 内側（前・奥の縁と、横の斜めの縁の両方から）＝Claude の仮の値
FOOT_D, FOOT_CB_D, FOOT_CB_H, FOOT_EDGE = 7.9, 8.4, 0.5, 2.0
_bf = [f for f in case.faces() if f.normal_at().Z < -0.999 and abs(f.center().Z) < 1e-6]
assert len(_bf) == 1
_in = offset(Face(_bf[0].outer_wire()), -(FOOT_EDGE + FOOT_CB_D / 2), kind=Kind.INTERSECTION)
FEET = sorted([(v.X, v.Y) for v in _in.vertices()])
assert len(FEET) == 4
FOOT_CB = [Cylinder(FOOT_CB_D / 2, FOOT_CB_H + 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((fx, fy, -1.0))) for fx, fy in FEET]
for cb in FOOT_CB: case = case - cb

parts = [(case, 'Case', (0.20, 0.25, 0.27))]
SFX = '_アルミ' if MAT == 'alu' else ''
os.makedirs(OUT, exist_ok=True)
for s, lab, col in parts:
    s.label = lab; s.color = Color(*col)
    export_step(s, os.path.join(OUT, f'myopia40_{lab.lower()}{SFX}.step'))
asm = Compound(children=[p[0] for p in parts], label='myopia40')
export_step(asm, os.path.join(OUT, f'myopia40_assembly{SFX}.step'))
if FLY_PLAN:   # 干渉チェック用：Fly とネジ（机の向き）
    FLY_PART.label, FLYS_PART.label = 'Fly', 'FlyScrews'
    export_step(Compound(children=[FLY_PART, FLYS_PART], label='fly'), os.path.join(OUT, f'myopia40_fly{SFX}.step'))
print(f'outer {W:.1f} x {D:.1f}, height front {H_FRONT:.2f} / back {H_BACK:.2f}, top tilt {TILT} deg')
k = BEV_DS / z_bev(0)
print(f'bevel line z front {BEV_ZF} / back {BEV_ZB}; depth front {BEV_DF} ({math.degrees(math.atan2(BEV_ZF, BEV_DF)):.1f} deg) / back {BEV_DB} ({math.degrees(math.atan2(BEV_ZB, BEV_DB)):.1f} deg) / side {BEV_DS} at Y0 ({math.degrees(math.atan2(1, k)):.1f} deg), side depth at bottom ends {k * z_bev(-D / 2 + BEV_DF):.2f} / {k * z_bev(D / 2 - BEV_DB):.2f}')
print(f'case valid {case.is_valid} solids {len(case.solids())} vol {case.volume:.0f}')
print(f'fly plan {FLY_PLAN}; front vertical face above bevel {H_FRONT - BEV_ZF:.2f}, back {H_BACK - BEV_ZB:.2f}')
print(f'posts: {len(POST_X) * 2} x  R{POST_R} (17-7 shape) + fillet R{POST_FIL}, reach {POST_R + POST_IN:.3f} top z\'{POST_TOP}; floor z\'{16.6 - CAV_DEPTH:.1f}')
print(f'floor top z: front edge of cavity {z_floor(-OPEN_D / 2):.2f}, back {z_floor(OPEN_D / 2):.2f}; floor at outer front (extended) {z_floor(-D / 2):.2f}')
# 一番薄い所：空洞（上の開口から床まで）と、ケースの外（外の面・斜めの面・底面）の最短距離
cav = extrude(TOP * Pos(0, 0, -0.01) * RectangleRounded(OPEN_W, OPEN_D, OPEN_R), -(CAV_DEPTH - 0.01))
outside = Box(W + 40, D + 40, H_BACK + 40, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -20))) - env
outside = outside - (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MIN)))   # 上面より上（開口の上）は除く
print(f'min wall (cavity to outside, excluding the top opening): {cav.distance_to(outside):.2f}')
print('feet (3M CS-101) centres:', ', '.join(f'({x:.2f}, {y:.2f})' for x, y in FEET))
_cbs = FOOT_CB[0]
for cb in FOOT_CB[1:]: _cbs = _cbs + cb
print(f'feet counterbore to cavity: {_cbs.distance_to(cav):.2f}')
if FLY_PLAN:
    print(f'min wall Fly seat/pocket/holes to outside (USB opening excluded): {FLY_INNER.distance_to(outside):.3f}; cable channel: {FLY_CH.distance_to(outside):.3f}')
    uc = to_desk(place(Pos(0, 38.1, -2.655) * Sphere(0.01))).center()
    print(f'USB centre (connector front) desk Y {uc.Y:.2f} Z {uc.Z:.2f}')
