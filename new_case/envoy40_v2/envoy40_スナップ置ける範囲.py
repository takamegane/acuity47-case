# envoy40：PCB スナップ（支給 new_case/envoy40_v2/支給/PCBsnap.step）を PCB の縁のどこに付けられるか（2026-11-30）
#   使い方：python new_case/envoy40_v2/envoy40_スナップ置ける範囲.py <リポジトリのルート> <出力 csv>
#   部品の位置は 1つ目のケースの組立データ output/ACUITY47_step13_assembly.step（プレート基準 z'：PCB 4.0〜5.6、プレート 9.1〜10.6）を使う
#   スナップの置き方：溝（スナップの底から 3.0〜4.6）に PCB をはさむ → スナップの底は z'1.0。溝の奥（スナップの Y=+0.25）を PCB の縁に合わせる
#   縁に沿って 1 mm ずつ動かし、スイッチ・スタビライザー・PCB の部品（基板そのものは除く）・Fly と重なるか（体積 > 0.001 mm³）を調べる
import sys, csv
from build123d import *
ROOT, OUTCSV = sys.argv[1], sys.argv[2]
PCB_HX, PCB_HY = 113.775, 37.575
snap = import_step(f'{ROOT}/new_case/envoy40_v2/支給/PCBsnap.step')
bb = snap.bounding_box()
snap = snap.moved(Location((-bb.center().X, -bb.center().Y, -bb.min.Z)))       # X 中心、Y 中心、底 Z=0
snap = snap.moved(Location((0, -0.25, 1.0)))                                    # 溝の奥 → Y=0、底 → z'1.0（PCB は Y<0 側）
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
obst = []
for ch in asm.children:
    if ch.label in ('Switches', 'Stabilizer_2U', 'TheFly_DaughterBoard_V4_2_v1'):
        obst += [(ch.label, s) for s in ch.solids()]
    elif ch.label == 'PCB_v1':
        sols = ch.solids(); board = max(sols, key=lambda s: s.volume)
        obst += [('PCB_parts', s) for s in sols if s is not board]
OB = [(lab, s, s.bounding_box()) for lab, s in obst]
def place(edge, t):
    if edge == 'back':  return snap.moved(Location((t, PCB_HY, 0)))
    if edge == 'front': return snap.moved(Location((t, -PCB_HY, 0), (0, 0, 180)))
    if edge == 'right': return snap.moved(Location((PCB_HX, t, 0), (0, 0, -90)))
    if edge == 'left':  return snap.moved(Location((-PCB_HX, t, 0), (0, 0, 90)))
def hits(s):
    b = s.bounding_box(); out = set()
    for lab, o, ob in OB:
        if ob.max.X < b.min.X or ob.min.X > b.max.X or ob.max.Y < b.min.Y or ob.min.Y > b.max.Y or ob.max.Z < b.min.Z or ob.min.Z > b.max.Z: continue
        v = s & o
        if v is not None and sum(x.volume for x in v.solids()) > 1e-3: out.add(lab)
    return out
rows = []
for edge, lo, hi in (('front', -105, 105), ('back', -105, 105), ('left', -29, 29), ('right', -29, 29)):
    for t in range(lo, hi + 1):
        h = hits(place(edge, t)); rows.append((edge, t, ';'.join(sorted(h))))
    print(edge, 'free', sum(1 for r in rows if r[0] == edge and not r[2]), flush=True)
with open(OUTCSV, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['edge', 'pos', 'hits']); w.writerows(rows)
print('saved')
