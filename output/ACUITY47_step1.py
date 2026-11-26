# ACUITY47 モデリング① 上下の分割＋タブのポケット／ネジ座
# 基準：base/top_mount_case_v3.step（傾斜はまだ付けない。Z＝プレートに平行な高さ z'）
# 決定事項：基本要件_v1.5.md（分割 z'=6.6、縁 z'=16.6、ワッシャーはタブ上面のみ＝ポケット天井 z'=11.1）
# 仮の値（報告して確認を受けるもの）：POCKET_GAP, TAP_D, TAP_DEPTH, 参考ネジ・ワッシャーの寸法
import sys
from build123d import *

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'

# ---- 決定値 ----
OUT_X, OUT_Y = 237.6, 93.2        # 外形
IN_X, IN_Y = 229.6, 77.2          # 内径
FLOOR_TOP = 1.0                   # 床の上面（②で変更予定）
SPLIT = 6.6                       # 分割面
RIM = 16.6                        # 縁の高さ
POCKET_CEIL = 11.1                # タブのポケットの天井（プレート上面10.6＋ワッシャー0.5）
# ---- 仮の値 ----
POCKET_GAP = 0.5                  # タブ外形からポケットまでの逃げ（片側）
TAP_D = 1.6                       # M2タップ下穴
TAP_DEPTH = 4.0                   # ポケット天井からの下穴深さ（ネジ山3.5相当）

src = import_step(f'{ROOT}/base/top_mount_case_v3.step')
kids = list(src.children)
plate = [c for c in kids if c.label.startswith('TopPlate')][0]
others = [c for c in kids if c.label != 'SOLID']

# ---- 上下の箱 ----
top = (Box(OUT_X, OUT_Y, RIM - SPLIT, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, SPLIT)))
       - Box(IN_X, IN_Y, 40, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, SPLIT - 1))))
bottom = (Box(OUT_X, OUT_Y, SPLIT, align=(Align.CENTER, Align.CENTER, Align.MIN))
          - Box(IN_X, IN_Y, 40, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, FLOOR_TOP))))

# ---- タブの外形をプレートSTEPから取り出し、ポケットとネジ穴を作る ----
TABS_X = [-95.25, -38.1, 38.1, 95.25]
pockets, taps, hole_centers = [], [], []
for sy in (-1, 1):
    for tx in TABS_X:
        # 内壁(Y=±38.6)より少し内側(|Y|=38.0)から外側のタブ部分
        region = Box(16, 8, 4, align=(Align.CENTER, Align.MIN if sy > 0 else Align.MAX, Align.CENTER)).moved(Location((tx, sy * 38.0, 9.85)))
        chunk = plate.intersect(region)
        face = sorted(chunk.faces(), key=lambda f: f.center().Z)[-1]          # タブ上面（Z=10.6）
        outline = Face(face.outer_wire())                                      # 穴を除いた外形
        grown = offset(outline, POCKET_GAP, kind=Kind.ARC)
        grown = grown.moved(Location((0, 0, SPLIT - grown.center().Z)))
        pockets.append(extrude(grown, POCKET_CEIL - SPLIT))
        # タブのネジ穴中心：円の中心（arc_center）を使う。Wire.center() は円周上の点を返すので使わない
        hc = [e for e in face.inner_wires()[0].edges() if e.geom_type == GeomType.CIRCLE][0].arc_center
        hole_centers.append((round(hc.X, 3), round(hc.Y, 3)))
        taps.append(Cylinder(TAP_D / 2, TAP_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((hc.X, hc.Y, POCKET_CEIL))))
for p in pockets + taps:
    top = top - p

top.label, bottom.label = 'Top_case', 'Bottom_case'
top.color, bottom.color = Color(0.56, 0.70, 0.85), Color(0.90, 0.69, 0.48)
export_step(top, f'{OUT}/ACUITY47_step1_top.step')
export_step(bottom, f'{OUT}/ACUITY47_step1_bottom.step')
# 組立データは output/ACUITY47_step1_assembly.py で作る（全スイッチ・キーキャップ・スタビ、ネジ・ワッシャーは各1部品）
print('hole centers', hole_centers)
