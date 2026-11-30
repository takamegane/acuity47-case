# ACUITY47 モデリング⑬ 底面の窓の縁の面取りとウェイトのくぼみ（2026-11-30、本人決定）
#   使い方：python output/ACUITY47_step13.py <リポジトリのルート>
#   元データ：step12（形は⑪と同じ）。step12 のデータはそのまま残す
#   変更：
#     ・ボトム：ウェイトの窓の、底面側の縁を C0.8（今までは面取りなし＝JLCCNCの標準のバリ取りだけ）
#     ・ウェイト：裏面の引っ込みを 0.5 → 1.0（裏面を底面に平行なまま 0.5 削る）。裏の外周の縁は C0.2 のまま
#   比較図：output/⑬窓の面取り_ウェイトの窪み_比較図.png（くぼみ0.5/1.0/1.5）、output/⑬窓の縁_比較図2.png（くぼみ1.0で C0.5/C0.8/C1.0/R1.0）
#   トップは変更なし
import sys, math
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'
S7, C7 = math.sin(math.radians(7)), math.cos(math.radians(7))
n = Vector(0, S7, C7)                 # 底面の内向きの法線
P0 = Vector(0, -46.6, -1.0)           # 底面の上の点（手前の底の縁＝理論上の角）
RECESS = 1.0                          # ウェイトの裏面の引っ込み（底面から）
WIN_CH = 0.8                          # 窓の底面側の縁の面取り
W_CH = 0.2                            # ウェイトの裏の外周の縁の面取り

top = import_step(f'{OUT}/ACUITY47_step12_top.step')
bot = import_step(f'{OUT}/ACUITY47_step12_bottom.step')
wgt = import_step(f'{OUT}/ACUITY47_step12_weight.step')

def plane_faces(shape, off):
    """底面から off だけ内側にある、外向きが -n の平らな面"""
    return [f for f in shape.faces() if f.geom_type == GeomType.PLANE and (f.normal_at() + n).length < 1e-4
            and abs((f.center() - P0).dot(n) - off) < 1e-3]

# ---- ボトム：窓の縁 C0.8 ----
bf = [f for f in plane_faces(bot, 0.0) if f.area > 1000]
assert len(bf) == 1
win = [w for w in bf[0].inner_wires() if w.bounding_box().size.X > 170]
assert len(win) == 1
bot13 = chamfer(win[0].edges(), WIN_CH)

# ---- ウェイト：裏面を 1.0 引っ込める ----
assert len(plane_faces(wgt, 0.5)) == 1                    # step12 の裏面（0.5）
keep = Plane(origin=P0 + n * RECESS, z_dir=n) * Box(600, 600, 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
w = wgt & keep
wf = plane_faces(w, RECESS)
assert len(wf) == 1
wgt13 = chamfer(wf[0].outer_wire().edges(), W_CH)

for s, name, lab, col in ((top, 'top', 'Top_case', (0.56, 0.70, 0.85)), (bot13, 'bottom', 'Bottom_case', (0.90, 0.69, 0.48)),
                          (wgt13, 'weight', 'Weight', (0.62, 0.64, 0.66))):
    s.label = lab; s.color = Color(*col)
    assert s.is_valid and len(s.solids()) == 1, name
    export_step(s, f'{OUT}/ACUITY47_step13_{name}.step')
    print(name, 'vol', round(s.volume, 1), 'valid', s.is_valid, 'solids', len(s.solids()))

# 確認：ウェイトの裏面の位置、窓の面取りの大きさ、ケースとウェイトの重なり
print('weight bottom offset from case bottom', [round((f.center() - P0).dot(n), 4) for f in plane_faces(wgt13, RECESS)])
ov = bot13 & wgt13
print('bottom x weight overlap', 0.0 if ov is None else round(ov.volume, 6))
print('weight mass SUS304 %.0f g / H59 %.0f g' % (wgt13.volume / 1000 * 7.9, wgt13.volume / 1000 * 8.5))
