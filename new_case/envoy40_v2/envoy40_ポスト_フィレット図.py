# envoy40 マウントポストと壁の入隅のフィレット R1.5 の確認図（2026-11-30）
#   使い方：python new_case/envoy40_v2/envoy40_ポスト_フィレット図.py <リポジトリのルート> <出力 png>
#   ケース（机の向き）を上面の座標（z'）に戻し、奥の右から2つ目のポスト（X 38.1）の所を z'3.0 で水平に切って、上から見る。スナップ（オレンジ）も同じ高さで切る
import sys, math
from build123d import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
for f in ('Hiragino Sans', 'Hiragino Maru Gothic Pro', 'AppleGothic'):
    if any(f in x.name for x in font_manager.fontManager.ttflist): plt.rcParams['font.family'] = f; break
ROOT, OUT = sys.argv[1], sys.argv[2]
case = import_step(f'{ROOT}/new_case/envoy40_v2/envoy40_case.step')
bb = case.bounding_box(); D = bb.size.Y
T = math.radians(7); HB = bb.max.Z; HF = HB - D * math.tan(T)
TOP = Plane(origin=(0, 0, (HF + HB) / 2), x_dir=(1, 0, 0), z_dir=(0, -math.sin(T), math.cos(T)))
local = case.moved(TOP.location.inverse()).moved(Location((0, 0, 16.6)))   # z' に戻す
snap = import_step(f'{ROOT}/new_case/envoy40_v2/支給/PCBsnap.step'); sb = snap.bounding_box()
snap = snap.moved(Location((-sb.center().X, -sb.center().Y, -sb.min.Z))).moved(Location((0, -0.25, 1.0))).moved(Location((38.1, 37.575, 0)))
PX, Y0 = 38.1, 38.6
fig, axs = plt.subplots(1, 2, figsize=(13, 4.2))
for ax, z, ttl in ((axs[0], 3.0, "z'3.0（スナップの脚の高さ）で水平に切った断面"), (axs[1], 1.5, "z'1.5 で切った断面")):
    box = Box(24, 10, 0.02, align=(Align.CENTER, Align.CENTER, Align.CENTER)).moved(Location((PX, 36, z)))
    for shp, col, lab in ((local & box, '#b8bec6', 'ケース'), (snap & box, '#f28c28', 'PCB スナップ')):
        first = True
        for fc in shp.faces():
            if fc.normal_at().Z < 0.99: continue
            for w in [fc.outer_wire()] + list(fc.inner_wires()):
                pts = [w.position_at(t / 400) for t in range(401)]
                ax.fill([p.X - PX for p in pts], [p.Y for p in pts], color=col, alpha=0.9, lw=0.6, ec='k', label=lab if first else None); first = False
    ax.set_xlim(-10, 10); ax.set_ylim(34.5, 39.6); ax.set_aspect('equal'); ax.grid(alpha=0.3)
    ax.set_xlabel('ポスト中心からの X (mm)'); ax.set_ylabel('Y (mm)'); ax.set_title(ttl, fontsize=11)
    ax.legend(loc='lower right', fontsize=9)
axs[0].annotate('入隅 R1.5\n脚と 0.013 mm³ 重なる\n（17-7 と同じ）', xy=(-2.52 - 0.45, Y0 - 0.45), xytext=(-8.5, 35.0), arrowprops=dict(arrowstyle='->'), fontsize=10)
fig.suptitle('envoy40 マウントポスト（奥 X 38.1）：17-7 と同じ形（円 R2.864 ＋ 入隅 R1.5）', fontsize=13)
fig.tight_layout(); fig.savefig(OUT, dpi=150); print('saved')
