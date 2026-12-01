# myopia40 の組立（PCB スナップ8個・タブなしのプレート）と全部品の干渉チェック（2026-11-30）
#   使い方：python new_case/myopia40/myopia40_組立_干渉チェック.py <リポジトリのルート> <出力 txt> [案の後ろ（例 _A）]
#   ケース：new_case/myopia40/myopia40_case.step（机の向き）。中の部品はプレート基準 z'（1つ目のケースと同じ縦の並び：床の上面 1.0、PCB 4.0〜5.6、プレート 9.1〜10.6、上の縁 16.6）で置き、
#          上面の座標（上の縁＝0）へ移してから机の向きへ
#   部品：PCB（output/ACUITY47_step13_assembly.step の PCB_v1）、スイッチ、スタビ、キーキャップ、タブなしのプレート（myopia40_plate_タブなし.step）、
#         PCB スナップ8個（支給 PCBsnap.step。PCB の切り欠き 手前・奥 X±38.1・±95.25。溝で PCB をはさみ、底は z'1.0）
#   Fly（ドーターボード）とそのネジ：myopia40.py が書き出す myopia40_fly.step（机の向き）を入れる（2026-12-01〜）
#   すべての組み合わせで、重なり（体積）と最小のすき間を出す（bbox が 3 mm 以内に近い組み合わせだけ）
import sys, math, itertools, time
from build123d import *
ROOT, OUT = sys.argv[1], sys.argv[2]
SFX = sys.argv[3] if len(sys.argv) > 3 else ''   # 案のファイル名の後ろ（例 _A）。Fly の案は myopia40_fly_A.step の Fly とネジも入れる
case = import_step(f'{ROOT}/new_case/myopia40/myopia40_case{SFX}.step')
bb = case.bounding_box(); D = bb.size.Y
T = math.radians(7); HB = case.bounding_box().max.Z; HF = HB - D * math.tan(T)   # 高さはケースの bbox から求める（床の深さが変わっても合うように）
TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
def to_desk(s): return s.moved(Location((0, 0, -16.6))).moved(TOP.location)
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
G = {'Case': [case]}
for ch in asm.children:
    if ch.label in ('PCB_v1', 'Switches', 'Stabilizer_2U', 'Keycaps'):
        G[ch.label] = [to_desk(s) for s in ch.solids()]
plate = import_step(f'{ROOT}/new_case/myopia40/myopia40_plate_タブなし.step')
pb = plate.bounding_box()
G['Plate_no_tabs'] = [to_desk(plate.moved(Location((0, 0, 9.1 - pb.min.Z))))]
snap = import_step(f'{ROOT}/new_case/myopia40/支給/PCBsnap.step')
sb = snap.bounding_box()
snap = snap.moved(Location((-sb.center().X, -sb.center().Y, -sb.min.Z))).moved(Location((0, -0.25, 1.0)))
HY = 37.575
snaps = []
for x in (-95.25, -38.1, 38.1, 95.25):
    snaps.append(snap.moved(Location((x, HY, 0))))
    snaps.append(snap.moved(Location((x, -HY, 0), (0, 0, 180))))
G['PCBsnap_x8'] = [to_desk(s) for s in snaps]
import os
if os.path.exists(f'{ROOT}/new_case/myopia40/myopia40_fly{SFX}.step'):
    fl = import_step(f'{ROOT}/new_case/myopia40/myopia40_fly{SFX}.step')
    for ch in fl.children:
        G[ch.label] = list(ch.solids())
BB = {k: [s.bounding_box() for s in v] for k, v in G.items()}
def near(a, b, m):
    return not (a.max.X + m < b.min.X or b.max.X + m < a.min.X or a.max.Y + m < b.min.Y or b.max.Y + m < a.min.Y or a.max.Z + m < b.min.Z or b.max.Z + m < a.min.Z)
t0 = time.time(); lines = []
for A, B in itertools.combinations(G, 2):
    v = 0.0; gap = None; n = 0
    for sa, ba in zip(G[A], BB[A]):
        for sb_, bb_ in zip(G[B], BB[B]):
            if not near(ba, bb_, 3.0): continue
            n += 1
            if near(ba, bb_, 0.0):
                x = sa & sb_
                if x is not None: v += sum(s.volume for s in x.solids())
            d = sa.distance_to(sb_); gap = d if gap is None else min(gap, d)
    if n: lines.append((A, B, v, gap))
with open(OUT, 'w') as f:
    for A, B, v, gap in sorted(lines, key=lambda r: (-r[2], r[3])):
        s = f'{A:16s} {B:16s} overlap {v:10.4f}  min gap {gap:.4f}'
        print(s); f.write(s + '\n')
    f.write(f'time {time.time() - t0:.0f}s\n')
print('time', round(time.time() - t0))
