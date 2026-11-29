# ACUITY47 モデリング⑩ ネジをウィルコ（株式会社ウィルコ、wilco.jp）の実物にする（本人決定 2026-11-29）
# ケース・ウェイトの形は⑨のまま（このスクリプトは⑨のSTEPを⑩の名前で書き出すだけ）。ネジの形は output/ACUITY47_assembly.py の REAL_SCREWS
# 寸法は wilco.jp の商品ページの表による（D＝頭の直径、H＝頭の高さ）。材質はステンレス（SUSXM7）
#   ウェイト    M3×5 +皿小ねじ  UF-0305 ×4：D6・H1.75（本人決定：プラス皿）。皿の角度はページに記載なし → 90°と仮定（推測）
#               ウェイトの皿 φ6.7・90° はそのまま：90°の円すいで φ6→φ3 は高さ1.5なので、頭の上に高さ0.25の縁があると考えると（推測）、
#               頭の上の面はウェイトの上の面より0.1沈む。ネジの先は z'-4.1、下穴の底（z'-4.495）まで0.395
#   ケース手前 M2×10 +なべ小ねじ U-0210 ×4：D3.5・H1.3（条件：頭φ4.2以下・高さ1.6以下）
#   ケース奥   M2×16 ×4：ウィルコはM2が長さ12までのため、別の店で買う（本人決定）。頭の条件は今まで通り φ4.2以下・高さ1.6以下
#   Fly固定    M2×5 +なべ小ねじ U-0205 ×2：D3.5・H1.3（条件：頭の高さ1.5以下）
#   タブ固定   M2×5 +なべ小ねじ U-0205 ×8：D3.5・H1.3
import sys
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'
for part, lab, col in (('top', 'Top_case', (0.56, 0.70, 0.85)), ('bottom', 'Bottom_case', (0.90, 0.69, 0.48)), ('weight', 'Weight_SUS', (0.62, 0.64, 0.66))):
    s = import_step(f'{OUT}/ACUITY47_step9_{part}.step'); s.label = lab; s.color = Color(*col)
    export_step(s, f'{OUT}/ACUITY47_step10_{part}.step')
    print(part, 'vol', round(s.volume, 1))
