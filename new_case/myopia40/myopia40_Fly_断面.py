# myopia40 Fly（ドーターボード）まわりの断面図（2026-12-01。本人決定：案A＝上面と平行・ベースの位置から 1.6 下げ、奥の削り 75°、厚さ 1.5 まで許容）
#   使い方：python new_case/myopia40/myopia40_Fly_断面.py <リポジトリのルート> <出力png>
#   ケース：myopia40_case.step、Fly：myopia40_fly.step（どちらも myopia40.py が書き出す、机の向き）
import sys, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from build123d import *
for f in ('Hiragino Sans', 'Hiragino Kaku Gothic ProN'):
    if any(f in x.name for x in font_manager.fontManager.ttflist): plt.rcParams['font.family'] = f; break
ROOT, OUT = sys.argv[1], sys.argv[2]
DIR = f'{ROOT}/new_case/myopia40'
case = import_step(f'{DIR}/myopia40_case.step'); fl = import_step(f'{DIR}/myopia40_fly.step')
fly = [c for c in fl.children if c.label == 'Fly'][0]
bb = case.bounding_box(); D = bb.size.Y; HB = bb.max.Z; T = math.radians(7); HF = HB - D * math.tan(T)
TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
asm = import_step(f'{ROOT}/output/ACUITY47_step13_assembly.step')
pcb = [c for c in asm.children if c.label == 'PCB_v1'][0].moved(Location((0, 0, -16.6))).moved(TOP.location)
fig, axs = plt.subplots(1, 2, figsize=(18, 8))
for ax, x, ttl in ((axs[0], 0.0, '中央 X0（USB の窓と座繰りを通る）'), (axs[1], 5.5, 'X 5.5（一番薄い所 1.83 の近く）')):
    SEC = Plane(origin=(x, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0)) * Rectangle(400, 200)
    for shp, kw in ((case, dict(color='k', lw=1.4)), (fly, dict(color='tab:green', lw=0.9)), (pcb, dict(color='tab:olive', lw=0.8))):
        sct = shp.intersect(SEC)
        if sct is None: continue
        for e in sct.edges():
            pts = [e.position_at(t / 12) for t in range(13)]
            ax.plot([p.Y for p in pts], [p.Z for p in pts], **kw)
    ax.axhline(0, color='0.6', lw=0.6); ax.axhline(13, color='tab:blue', lw=0.5, ls=':')
    ax.text(19, 13.3, '奥の削りの線 13', color='tab:blue', fontsize=8)
    ax.set_xlim(18, 48); ax.set_ylim(-2, 31); ax.set_aspect('equal'); ax.set_xlabel('Y（奥＋）'); ax.set_ylabel('机から')
    ax.set_title(ttl, fontsize=12)
axs[1].annotate('一番薄い所 1.83\n（ポケットの奥の下の角 ↔ 奥の削り 75°）', (41.2, 5.4), (22, 2), fontsize=10, color='red', arrowprops=dict(arrowstyle='->', color='red'))
fig.suptitle('myopia40 Fly まわり：上面と平行（ベースと同じ向き）・USB が内壁に付く・ベースより 1.6 下、奥の削り 75°（緑＝Fly、黄緑＝PCB）', fontsize=13)
fig.tight_layout(); fig.savefig(OUT, dpi=110); print('saved')
