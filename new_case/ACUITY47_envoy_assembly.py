# new_case 組立データ（output/ACUITY47_assembly.py を写して、new_case のケースとネジの位置に合わせたもの）
#   python new_case/ACUITY47_envoy_assembly.py <リポジトリのルート> <段階名 例: envoy_step1> [desk]
#   ケース：new_case/ACUITY47_<段階名>_top.step・_bottom.step・_weight.step。出力：new_case/ACUITY47_<段階名>_assembly(.step|_desk.step)
#   部品・ネジは step13 と同じ扱い（REAL_SCREWS、ウェイトのネジ M3×4、ウェイトは奥へ7.4）
#   変更：ケース締結ネジの位置 X ±102.5・±25、Y ±40.6（envoy_step1 の本人決定）。ゴム足は入れない（本人の指示 2026-11-30）
# ACUITY47 組立データ（全スイッチ・全キーキャップ・スタビライザー付き）
# 各段階のスクリプト（ACUITY47_stepN.py）で上下のケースを作ってから実行する
#   python output/ACUITY47_assembly.py <リポジトリのルート> <段階名 例: step2> [desk]
# 出力：output/ACUITY47_<段階名>_assembly.step（プレート基準の向き）
#       desk を付けると output/ACUITY47_<段階名>_assembly_desk.step（机に置いた向き：底面がZ=0の水平面、手前の外側の端の下辺がY≈-46.1）
import sys, re
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
STAGE = sys.argv[2] if len(sys.argv) > 2 else 'envoy_step1'
DESK = len(sys.argv) > 3 and sys.argv[3] == 'desk'
# ⑩以降：ネジをウィルコの実物の寸法にする（本人決定 2026-11-29。寸法は wilco.jp の商品ページの表による）
#   M2なべ小ねじ U-0205／U-0210：頭 φ3.5×高さ1.3。M3皿小ねじ UF-0305：頭 φ6×高さ1.75（角度はページに記載なし。90°と仮定＝推測）
REAL_SCREWS = True
W_SCREW_L = 4.0     # ⑪：ウェイトのネジ M3×5 → M3×4（ウィルコ UF-0304）

SW_SHOULDER = 16.985        # スイッチの軸の肩（キーキャップが乗る高さ）
STAB_SHOULDER = 17.1005     # スタビライザー（モデル）の軸の肩。STEP実測
CAP_SKIRT = 15.985          # 1Uキーキャップのスカート下端（叩き台どおり）
STAB_X = 11.9               # スタビの左右の位置（KiCadの穴位置。モデルの11.938ではなく基板に合わせる）

src = import_step(f'{ROOT}/base/top_mount_case_v3.step')
kids = list(src.children)
pcb = [c for c in kids if c.label.startswith('PCB')][0]
plate = [c for c in kids if c.label.startswith('TopPlate')][0]
fly = [c for c in kids if 'Fly' in c.label][0]
if True:
    # ⑤以降：角を R1.0 にしたプレート（output/ACUITY47_TopPlate_R1.step、元の座標 Z 0〜1.5）を z'=9.1〜10.6 に置く
    _p = import_step(f'{ROOT}/output/ACUITY47_TopPlate_R1.step').moved(Location((0, 0, 9.1)))
    _p.label = 'TopPlate_R1'; _p.color = plate.color
    plate = _p
# ④以降はFlyを最終位置へ（v3の仮置きから z' を +1.545：基板のコネクタ側の面 z'=0.095）
FLY_DZ = 1.545
sw_src = [c for c in kids if c.label.startswith('MX_Switch')]
cap_src = [c for c in kids if re.match(r'R\d_1u', c.label)]
top = import_step(f'{ROOT}/new_case/ACUITY47_{STAGE}_top.step'); top.label = 'Top_case'; top.color = Color(0.56, 0.70, 0.85)
bot = import_step(f'{ROOT}/new_case/ACUITY47_{STAGE}_bottom.step'); bot.label = 'Bottom_case'; bot.color = Color(0.90, 0.69, 0.48)

def row_of(shape):
    y = shape.bounding_box().center().Y
    return min((28.575, 9.525, -9.525, -28.575), key=lambda r: abs(r - y))

# スイッチの位置：KiCadのフットプリント（基板中心を原点、+Yが奥）
COLS = [-104.775 + 19.05 * i for i in range(12)]
ROWS = [28.575, 9.525, -9.525, -28.575]
positions = [(x, y) for y in ROWS for x in COLS if not (y == -28.575 and abs(x) < 10)]
positions.append((0.0, -28.575))   # 最下段中央の2U（スイッチは中央に1個）
assert len(positions) == 47

def parts_global(node):
    """部品(親)の子を、それぞれ独立した形状（全体座標）として取り出す。copyは使わない（子の共有で構造が壊れるため）"""
    if node.children:
        return [(ch.label, ch.color, Compound(ch.solids()).moved(node.location)) for ch in node.children]
    return [(node.label, node.color, Compound(node.solids()))]

if FLY_DZ:
    fly_parts = []
    for lab, col, shp in parts_global(fly):
        k = shp.moved(Location((0, 0, FLY_DZ))); k.label = lab
        if col is not None: k.color = col
        fly_parts.append(k)
    fly = Compound(label=fly.label, children=fly_parts)

_proto = {}
def instance(node, dx, label):
    # 同じ部品は形を1回だけ作り（_proto）、位置だけ変えて配置する → STEPでは形を共有して書き出される
    key = id(node)
    if key not in _proto:
        _proto[key] = parts_global(node)
    kids = []
    for lab, col, shp in _proto[key]:
        k = shp.moved(Location((dx, 0, 0))); k.label = lab
        if col is not None: k.color = col
        kids.append(k)
    return Compound(label=label, children=kids)

sw_by_row = {row_of(s): s for s in sw_src}
cap_by_row = {}
for c in cap_src: cap_by_row.setdefault(row_of(c), c)
X0 = -104.775
switches, caps = [], []
for i, (x, y) in enumerate(sorted(positions, key=lambda p: (-p[1], p[0]))):
    switches.append(instance(sw_by_row[y], x - X0, f'SW_{i+1:02d}'))
    if not (y == -28.575 and x == 0.0):
        c = cap_by_row[y]
        if ('cap', id(c)) not in _proto:
            _proto[('cap', id(c))] = Compound(c.solids())
        k = _proto[('cap', id(c))].moved(Location((x - X0, 0, 0)))
        k.label = c.label.split('_v')[0]; k.color = c.color   # 同じ形は同じ部品として書き出されるため、名前は種類名（R2_1u等）にする
        caps.append(k)

# 2Uキーキャップ（Convex_2u）：中央の軸穴をスイッチ中心に合わせ、スタビの肩に乗る高さに置く
k2 = import_step(f'{ROOT}/data/step/Convex_2u.step')
kb = k2.bounding_box()
cyl = [f for f in k2.faces() if f.geom_type == GeomType.CYLINDER and abs(f.radius - 2.75) < 0.01]
cx = sorted({round(f.bounding_box().center().X, 3) for f in cyl}); cy = round(cyl[0].bounding_box().center().Y, 3)
mid = cx[len(cx) // 2]
lift = max(0.0, STAB_SHOULDER - SW_SHOULDER)
k2 = k2.moved(Location((0 - mid, -28.575 - cy, CAP_SKIRT + lift - kb.min.Z)))
k2.label = 'Convex_2u'; k2.color = Color(0.83, 0.835, 0.83)
caps.append(k2)

# スタビライザー：PCB上面(Z=5.6)基準、180°回転（KiCadの穴：⌀4.0がY=-20.335、⌀3.05がY=-35.575）
st = import_step(f'{ROOT}/data/step/stabilizer_2u.step')
base_loc = Location((0, -28.575, 5.6)) * Location((0, 0, 0), (0, 0, 180))
stab_parts = []
for side in st.children:
    group = []
    for lab, col, shp in parts_global(side):
        g = shp.moved(base_loc); g.label = lab
        if col is not None: g.color = col
        group.append(g)
    if side.label in ('left', 'right'):
        cxm = Compound([g for g in group]).bounding_box().center().X
        target = STAB_X if cxm > 0 else -STAB_X
        moved = []
        for g in group:
            h = g.moved(Location((target - cxm, 0, 0))); h.label = g.label; h.color = g.color; moved.append(h)
        stab_parts.append(Compound(label=side.label, children=moved))
    else:
        stab_parts.extend(group)
stab = Compound(label='Stabilizer_2U', children=stab_parts)

# タブのネジ・ワッシャー：それぞれ1つのコンポーネント（8個の形状を1部品にまとめる）
holes = [(x, y) for y in (-41.1, 41.1) for x in (-95.25, -38.1, 38.1, 95.25)]
_th_r, _th_h = (1.75, 1.3) if REAL_SCREWS else (1.9, 2.0)      # ⑩：ウィルコ U-0205（M2×5 なべ）
screws = Compound([Cylinder(_th_r, _th_h, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((x, y, 9.1)))
                   .fuse(Cylinder(1.0, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, 9.1)))) for x, y in holes])
screws.label = 'TabScrews_M2x5_pan_U0205' if REAL_SCREWS else 'TabScrews_M2x5'; screws.color = Color(0.3, 0.3, 0.3)
washers = Compound([(Cylinder(2.5, 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN)) - Cylinder(1.1, 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN))).moved(Location((x, y, 10.6))) for x, y in holes])
washers.label = 'NylonWashers_0.5'; washers.color = Color(0.95, 0.85, 1.0)

extra = []
if FLY_DZ:
    # Fly固定ネジ（参考）：M2ボタンボルト（頭 φ3.5×高さ1.1と仮定）×5、2本で1部品
    _fh = 1.3 if REAL_SCREWS else 1.1                            # ⑩：ウィルコ U-0205（M2×5 なべ、頭 φ3.5×1.3）
    fs = Compound([Cylinder(1.75, _fh, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, 33.722, 0.095)))
                   .fuse(Cylinder(1.0, 5.0, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((x, 33.722, 0.095)))) for x in (-9.5, 9.5)])
    fs.label = 'FlyScrews_M2x5_pan_U0205' if REAL_SCREWS else 'FlyScrews_M2x5_button'; fs.color = Color(0.3, 0.3, 0.3)
    extra.append(fs)
if True:
    # ⑤以降：ケースを留めるネジ（参考）。鍋ネジ（頭 φ4.0×高さ1.6）、ネジ先 z'=10.6、軸はプレートに垂直
    #   手前 M2×10（座面 z'=0.6）、奥 M2×16（座面 z'=-5.4）。手前4本・奥4本でそれぞれ1部品
    for y, L, lab in ((-40.6, 10.0, 'CaseScrews_M2x10_front'), (40.6, 16.0, 'CaseScrews_M2x16_back')):
        seat = 10.6 - L
        # ⑩：手前はウィルコ U-0210（なべ φ3.5×1.3）。奥のM2×16はウィルコにないため別の店で買う（本人決定）→ 頭は条件の上限に近い φ4.0×1.6 のまま（仮）
        _cr, _ch = (1.75, 1.3) if (REAL_SCREWS and L == 10.0) else (2.0, 1.6)
        cs = Compound([Cylinder(_cr, _ch, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((x, y, seat)))
                       .fuse(Cylinder(1.0, L, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((x, y, seat))))
                       for x in (-102.5, -25.0, 25.0, 102.5)])
        cs.label = (lab + '_pan_U0210' if (REAL_SCREWS and L == 10.0) else lab); cs.color = Color(0.3, 0.3, 0.3)
        extra.append(cs)
    # ゴム足（参考）：⑤⑥は⌀10・厚さ2.0（座繰り0.5に入り、底面から1.5出る）と仮定。⑦以降は下のドーム形。底面に垂直、中心 X±108.7・Y±36.5
    import math as _m
    _s7, _c7 = _m.sin(_m.radians(7)), _m.cos(_m.radians(7))
    feet = []
    for fx in (-108.7, 108.7):
        for fy in (-36.5, 36.5):
            pl = Plane(origin=(fx, fy, -1.0 - _m.tan(_m.radians(7)) * (fy + 46.6)), x_dir=(1, 0, 0), z_dir=(0, _s7, _c7))
            if False:
                feet.append(pl * Pos(0, 0, 0.5) * Cylinder(5.0, 2.0, align=(Align.CENTER, Align.CENTER, Align.MAX)))
            else:
                # ⑦以降：半球形（ドーム形）のゴム足 3M CS-101（商品名の「7.9x2.2mm」：底面の直径7.9・高さ2.2）
                #   形は球の一部と仮定（球の半径 (3.95²+2.2²)/(2×2.2)≈4.646）。底面を座繰りの底（底面から0.5内側）に貼る → 1.7出る
                _a, _h = 7.9 / 2, 2.2
                _R = (_a ** 2 + _h ** 2) / (2 * _h)
                dome = Pos(0, 0, -_h + _R) * Sphere(_R) & Box(10, 10, _h, align=(Align.CENTER, Align.CENTER, Align.MAX))
                feet.append(pl * Pos(0, 0, 0.5) * dome)
    rf = Compound(feet); rf.color = Color(0.15, 0.15, 0.15)
    rf.label = 'RubberFeet_3M_CS101_D7.9x2.2'
    # extra.append(rf)   # new_case：ゴム足はなくした（本人の指示 2026-11-30）
import os
_wf = f'{ROOT}/new_case/ACUITY47_{STAGE}_weight.step'
if os.path.exists(_wf):
    # ⑧以降：ウェイト（ステンレス、床をくり抜いた窓に入り、左右の耳をケースの棚にM3皿ネジ4本で留める）
    _w = import_step(_wf); _w.label = 'Weight_SUS'; _w.color = Color(0.62, 0.64, 0.66)
    extra.append(_w)
    # ウェイトを留めるネジ（参考）：M3 皿ネジ、軸はプレートに垂直
    #   位置は output/ACUITY47_step8.py〜step11.py と同じ計算（X±93.5、Y＝棚の前後の中心±9.5。⑧ -8.705／10.295、⑨以降 -1.249／17.751）
    import math as _mm
    _s7, _c7 = _mm.sin(_mm.radians(7)), _mm.cos(_mm.radians(7))
    _zb = lambda y: -1.0 - _mm.tan(_mm.radians(7)) * (y + 46.6)
    _wy = lambda yb, z: yb + ((z - _zb(yb)) / _c7) * _s7
    _o = 7.4 * _c7          # ⑨：ウェイトを底面に沿って奥へ7.4
    _yc = (_wy(_o - 31.3 / 2 * _c7, 1.0) + _wy(_o + 31.3 / 2 * _c7, -1.495)) / 2
    _ws = []
    for _x in (-93.5, 93.5):
        for _y in (_yc - 9.5, _yc + 9.5):
            if REAL_SCREWS:
                # ⑩：ウィルコ UF-0305（頭 φ6×高さ1.75）。90°の円すいなら φ6→φ3 の高さは1.5なので、上に高さ0.25の円筒の縁があると考える（推測）
                #   ウェイトの皿（φ6.7・90°、上の面 z'1.0）では、φ6 の所が z'0.65 → 頭の上の面は z'0.9（0.1沈む）。長さ5は頭を含む
                _top = 1.0 - 0.35 + 0.25
                _h = Cylinder(3.0, 0.25, align=(Align.CENTER, Align.CENTER, Align.MAX)).moved(Location((0, 0, 0.25)))
                _h = _h.fuse(Cone(1.5, 3.0, 1.5, align=(Align.CENTER, Align.CENTER, Align.MAX)))
                _h = _h.fuse(Cylinder(1.5, W_SCREW_L - 0.25, align=(Align.CENTER, Align.CENTER, Align.MAX)))
                _ws.append(_h.moved(Location((_x, _y, _top - 0.25))))
            else:
                _h = Cone(0, 3.35, 3.35, align=(Align.CENTER, Align.CENTER, Align.MAX)) & Cylinder(3.35, 3.35, align=(Align.CENTER, Align.CENTER, Align.MAX))
                _h = _h.fuse(Cylinder(1.5, 5.0, align=(Align.CENTER, Align.CENTER, Align.MAX))) & Cylinder(3.35, 5.0, align=(Align.CENTER, Align.CENTER, Align.MAX))
                _ws.append(_h.moved(Location((_x, _y, 1.0))))
    _wsc = Compound(_ws); _wsc.label = ('WeightScrews_M3x4_flat_UF0304' if W_SCREW_L == 4.0 else 'WeightScrews_M3x5_flat_UF0305') if REAL_SCREWS else 'WeightScrews_M3x5_flat'; _wsc.color = Color(0.3, 0.3, 0.3)
    extra.append(_wsc)
asm =Compound(label=f'ACUITY47_{STAGE}', children=[
    top, bot, pcb, plate, fly,
    Compound(label='Switches', children=switches),
    Compound(label='Keycaps', children=caps),
    stab, screws, washers] + extra)
if DESK:
    # 机に置いた向き：X軸まわりに+7°回し（奥が上がる）、底面（手前の外側の端 y=-46.6, z'=-1.0 を通る面）をZ=0に合わせる
    import math
    th = math.radians(7.0)
    z0 = (-46.6) * math.sin(th) + (-1.0) * math.cos(th)
    asm.location = Location((0, 0, -z0)) * Location((0, 0, 0), (7.0, 0, 0))
    asm.label = f'ACUITY47_{STAGE}_desk'
    export_step(asm, f'{ROOT}/new_case/ACUITY47_{STAGE}_assembly_desk.step')
else:
    export_step(asm, f'{ROOT}/new_case/ACUITY47_{STAGE}_assembly.step')
print('switches', len(switches), 'keycaps', len(caps), '2U lift', round(lift, 4))
