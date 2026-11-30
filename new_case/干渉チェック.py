# new_case 全体の干渉チェック（output/⑥干渉チェック.py を写して、読むフォルダを選べるようにしたもの）
#   すべての部品の組み合わせで、重なり（体積）と最小のすき間を調べる
#   使い方：python new_case/干渉チェック.py <ROOT> [組立データ名 既定 envoy_step1] [フォルダ 既定 new_case]
import sys, itertools, time
from build123d import *
ROOT = sys.argv[1]; STAGE = sys.argv[2] if len(sys.argv) > 2 else 'envoy_step1'
DIR = sys.argv[3] if len(sys.argv) > 3 else 'new_case'   # step13 と比べるときは output
a = import_step(f'{ROOT}/{DIR}/ACUITY47_{STAGE}_assembly.step')
G = {c.label: c.solids() for c in a.children}
def bbox_hit(b1, b2, m=0.0):
    return not (b1.max.X + m < b2.min.X or b2.max.X + m < b1.min.X or b1.max.Y + m < b2.min.Y or b2.max.Y + m < b1.min.Y or b1.max.Z + m < b2.min.Z or b2.max.Z + m < b1.min.Z)
BB = {k: [s.bounding_box() for s in v] for k, v in G.items()}
def vol(x):
    if x is None: return 0.0
    return sum(s.volume for s in x.solids())
t0 = time.time()
rows = []
for A, B in itertools.combinations(G, 2):
    v = 0.0; gap = None; n = 0
    for sa, ba in zip(G[A], BB[A]):
        for sb, bb in zip(G[B], BB[B]):
            if not bbox_hit(ba, bb, 3.0): continue
            n += 1
            if bbox_hit(ba, bb):
                v += vol(sa & sb)
            d = sa.distance_to(sb)
            gap = d if gap is None else min(gap, d)
    if n: rows.append((A, B, v, gap))
for A, B, v, gap in sorted(rows, key=lambda r: (-r[2], r[3] if r[3] is not None else 99)):
    print(f'{A:32s} {B:32s} overlap {v:9.4f}  min gap {gap:.4f}')
print('time', round(time.time() - t0, 1))
