# モデリング⑥ キーを一番下まで押したときの干渉チェック
#   仮定：押し込み量 4.0（MX互換スイッチの一般的な値。支給データからは確認していない）
#   キーキャップ全47個を z' 方向に -4.0 動かし、トップケース・プレート・タブのネジ・ワッシャーとの重なりと最小すき間を調べる
#   （スイッチ・スタビはキーと一緒に動く部分があるため対象外）
#   使い方：python 'output/⑥キー押下時_干渉チェック.py' <ROOT> [押し込み量] [段階名 既定 step5]
import sys
from build123d import *
ROOT = sys.argv[1]; TRAVEL = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0; STAGE = sys.argv[3] if len(sys.argv) > 3 else 'step5'
a = import_step(f'{ROOT}/output/ACUITY47_{STAGE}_assembly.step'); D = {c.label: c for c in a.children}
caps = [s.moved(Location((0, 0, -TRAVEL))) for s in D['Keycaps'].solids()]
for name in ('Top_case', 'TopPlate_R1', 'TabScrews_M2x5', 'NylonWashers_0_5', 'Bottom_case'):
    others = D[name].solids()
    v = 0.0; g = 99.0
    for c in caps:
        for o in others:
            x = c & o
            if x is not None: v += sum(s.volume for s in x.solids())
            g = min(g, c.distance_to(o))
    print(f'pressed {TRAVEL}: Keycaps vs {name:18s} overlap {v:.4f}  min gap {g:.3f}')
lo = min(c.bounding_box().min.Z for c in caps)
print(f'lowest keycap point z\'={lo:.3f}  (plate top 10.6 -> {lo - 10.6:.3f} above)')
