# ACUITY47 モデリング⑫ 仕様書（基本要件v1.5・依頼書）にもとづく再確認の結果を反映した提出版（2026-11-30）
# 形は⑪のまま（⑪のSTEPを⑫の名前で書き出すだけ）。⑪のデータはそのまま残す
# 再確認で形の問題は見つからなかった。⑫で直したのは図面と報告書：
#   ・図面：底面に沿った寸法 U の基準を「手前の底の縁（C0.2の面取りの前の、理論上の角）」と明記
#   ・報告書：仕様（§8）が求める「手前の床の厚み」と「ポケット・溝を掘った後に残る肉厚」を提示、ケーブルはデータがないため干渉チェックの対象外であることを明記
import sys
from build123d import *
ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = f'{ROOT}/output'
for part, lab, col in (('top', 'Top_case', (0.56, 0.70, 0.85)), ('bottom', 'Bottom_case', (0.90, 0.69, 0.48)), ('weight', 'Weight_SUS', (0.62, 0.64, 0.66))):
    s = import_step(f'{OUT}/ACUITY47_step11_{part}.step'); s.label = lab; s.color = Color(*col)
    export_step(s, f'{OUT}/ACUITY47_step12_{part}.step')
    print(part, 'vol', round(s.volume, 1), 'valid', s.is_valid, 'solids', len(s.solids()))
