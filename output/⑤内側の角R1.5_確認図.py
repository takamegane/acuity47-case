# モデリング⑤ 確定：ケースの内側の角 R1.5 ＋ プレートの角 R1.0 の確認図（step5、右手前の角）
#   使い方：python 'output/⑤内側の角R1.5_確認図.py' <ROOT> <出力png> <作業フォルダ>
import sys, pyvista as pv, matplotlib
from build123d import *
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'
ROOT, OUTPNG, TMP = sys.argv[1:4]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
clip = Box(30, 26, 60).moved(Location((106, -34, 5)))
parts = dict(top=('Top_case', '#8fb3d9'), bot=('Bottom_case', '#e6b07a'), plate=('TopPlate_R1', '#9aa0a6'),
             pcb=('PCB_v1', '#2f6b3a'), sw=('Switches', '#3a3a3a'), kc=('Keycaps', '#d4d5d4'))
M = {}
for k, (lab, col) in parts.items():
    f = f'{TMP}/fin_{k}.stl'; export_stl(Compound(D[lab].solids()) & clip, f, tolerance=0.01, angular_tolerance=0.1); M[k] = (pv.read(f), col)
VIEWS = [('真上から（キーキャップあり）', 'top bot plate pcb sw kc', 'up'), ('真上から（キーキャップを外した状態）', 'top bot plate pcb sw', 'up'),
         ('斜めから（スイッチ・キーキャップを外した状態、角の面取りC0.2）', 'top bot plate pcb', 'obl')]
fig, axs = plt.subplots(1, 3, figsize=(20, 7.4))
for ax, (t, keys, cam) in zip(axs, VIEWS):
    pl = pv.Plotter(off_screen=True, window_size=(900, 800)); pl.set_background('white')
    for k in keys.split(): pl.add_mesh(M[k][0], color=M[k][1])
    if cam == 'up':
        pl.camera.focal_point = (111.2, -35.3, 16); pl.camera.position = (111.2, -35.3, 90); pl.camera.up = (0, 1, 0)
        pl.enable_parallel_projection(); pl.camera.parallel_scale = 5.2
    else:
        pl.camera.focal_point = (113.5, -37.3, 12.5); pl.camera.position = (104, -27, 30); pl.camera.up = (0, 0, 1)
    ax.imshow(pl.screenshot(None, return_img=True)); pl.close(); ax.axis('off'); ax.set_title(t, loc='left', fontsize=12)
fig.suptitle('確定：ケースの内側の角 R1.5 ＋ プレートの角 R1.0（右手前）。すき間：プレート 0.50（角まで一定）／PCB 1.03／キーキャップ 0.91', fontsize=13.5)
fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(OUTPNG, dpi=80)
