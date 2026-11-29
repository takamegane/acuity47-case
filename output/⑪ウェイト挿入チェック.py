# モデリング⑪ ウェイトを入れられるかのチェック
#   最終位置から、方向 (0, a, 1)（z'1あたりYにa。底面に垂直は a=tan7°=0.1228）でウェイトを引き上げ、各位置でボトムとの重なり体積を調べる
#   使い方：python 'output/⑪ウェイト挿入チェック.py' <段階名 例 step11> <a> [<a> ...]（作業フォルダはリポジトリの直下）
import math, sys
from build123d import *
STAGE = sys.argv[1]
b = import_step(f'output/ACUITY47_{STAGE}_bottom.step'); w = import_step(f'output/ACUITY47_{STAGE}_weight.step')
bb = w.bounding_box()
crop = Box(bb.size.X + 4, bb.size.Y + 10, 30).moved(Location((bb.center().X, bb.center().Y, bb.center().Z)))
bc = b & crop
for a in [float(x) for x in sys.argv[2:]]:
    worst = (0, 0)
    for i in list(range(1, 81)) + [k for k in range(81, 400, 4)]:
        t = i * 0.03125
        wi = w.moved(Location((0, a * t, t)))
        x = bc & wi
        v = 0 if x is None else sum(s.volume for s in x.solids())
        if v > worst[0]: worst = (v, t)
    print(f'a={a:.4f}  max overlap {worst[0]:.4f} mm3 at lift {worst[1]}')
