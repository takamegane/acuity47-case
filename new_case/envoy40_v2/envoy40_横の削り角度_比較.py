# envoy40 横の削りの角度 55° と 60° の比較図（2026-12-01。本人：「60 にしてみて。比較図を出してください」）
#   使い方：python new_case/envoy40_v2/envoy40_横の削り角度_比較.py <リポジトリのルート> <出力png>
#   envoy40.py を BEV_AS だけ変えて実行し、外形・一番薄い所・断面を比べる（ファイルは出力しない）
import sys, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from build123d import *
for f in ('Hiragino Sans', 'Hiragino Kaku Gothic ProN'):
    if any(f in x.name for x in font_manager.fontManager.ttflist): plt.rcParams['font.family'] = f; break
ROOT, OUT = sys.argv[1], sys.argv[2]
base = open(f'{ROOT}/new_case/envoy40_v2/envoy40.py').read().split("parts = [")[0].replace("OUT = sys.argv[1] if len(sys.argv) > 1 else '.'", "OUT = None")
import re
R = {}
for a in (55.0, 60.0):
    src = re.sub(r'BEV_AF, BEV_AB, BEV_AS = ([\d.]+), ([\d.]+), [\d.]+', lambda m: f'BEV_AF, BEV_AB, BEV_AS = {m.group(1)}, {m.group(2)}, {a}', base)
    g = {}; exec(src, g)
    case, env, TOP, W, D = g['case'], g['env'], g['TOP'], g['W'], g['D']
    HB = case.bounding_box().max.Z
    cav = extrude(TOP * Pos(0, 0, -0.01) * RectangleRounded(g['OPEN_W'], g['OPEN_D'], 1.5), -(g['CAV_DEPTH'] - 0.01))
    out = Box(W + 40, D + 40, HB + 40, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -20))) - env
    out = out - (TOP * Box(1000, 1000, 100, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    d, p1, p2 = cav.distance_to_with_closest_points(out)
    if p1.X < 0: p1, p2 = Vector(-p1.X, p1.Y, p1.Z), Vector(-p2.X, p2.Y, p2.Z)
    k = g['BEV_DS'] / g['z_bev'](0)
    R[a] = dict(case=case, d=d, p1=p1, p2=p2, W=W, D=D, ds=g['BEV_DS'], df=k * g['z_bev'](-D / 2 + g['BEV_DF']), db=k * g['z_bev'](D / 2 - g['BEV_DB']), vol=case.volume)
    print(a, f"min {d:.3f} at {p1}  depth mid {g['BEV_DS']:.2f} ends {R[a]['df']:.2f}/{R[a]['db']:.2f}")
W, D = R[55.0]['W'], R[55.0]['D']
COL = {55.0: ('#2c6fbb', '55°（前）'), 60.0: ('#c0392b', '60°（今）')}
def section(ax, case, y, col, lw=1.4, ls='-'):
    sec = case.intersect(Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Rectangle(400, 200))
    for e in sec.edges():
        pts = [e.position_at(t / 10) for t in range(11)]
        ax.plot([p.X for p in pts], [p.Z for p in pts], color=col, lw=lw, ls=ls)
fig, axs = plt.subplots(2, 2, figsize=(16, 12))
# 1. 一番薄い所の断面
yT = R[55.0]['p1'].Y
ax = axs[0, 0]
for a in (55.0, 60.0):
    section(ax, R[a]['case'], yT, COL[a][0], ls='-' if a == 60 else '--')
    r = R[a]; ax.plot([r['p1'].X, r['p2'].X], [r['p1'].Z, r['p2'].Z], color=COL[a][0], lw=3)
    ax.plot([], [], color=COL[a][0], label=f"{COL[a][1]}：一番薄い所 {r['d']:.2f}")
ax.axhline(0, color='0.5', lw=0.6); ax.set_xlim(100, W / 2 + 3); ax.set_ylim(-2, 16); ax.set_aspect('equal'); ax.legend(loc='upper left', fontsize=10)
ax.set_title(f'一番薄い所の断面（Y {yT:.1f}、右の端。太い線＝一番薄い所）', fontsize=11); ax.set_xlabel('X'); ax.set_ylabel('机から')
# 2. 中央 Y0 の断面
ax = axs[0, 1]
for a in (55.0, 60.0):
    section(ax, R[a]['case'], 0.0, COL[a][0], ls='-' if a == 60 else '--')
    ax.plot([], [], color=COL[a][0], label=f"{COL[a][1]}：深さ {R[a]['ds']:.2f}")
ax.axhline(0, color='0.5', lw=0.6); ax.set_xlim(100, W / 2 + 3); ax.set_ylim(-2, 26); ax.set_aspect('equal'); ax.legend(loc='upper left', fontsize=10)
ax.set_title('前後の中央（Y0）の断面（右の端）', fontsize=11); ax.set_xlabel('X'); ax.set_ylabel('机から')
# 3. 右側面から（外形の輪郭）と底から
ax = axs[1, 0]
for a in (55.0, 60.0):
    v, h = R[a]['case'].project_to_viewport((0, 0, -1000), (0, 1, 0), (0, 0, 0))
    for e in v:
        pts = [e.position_at(t / 20) for t in range(21)]
        ax.plot([-p.X for p in pts], [p.Y for p in pts], color=COL[a][0], lw=1.2, ls='-' if a == 60 else '--')
    ax.plot([], [], color=COL[a][0], label=f"{COL[a][1]}：底の縁の深さ 前の端 {R[a]['df']:.2f}・中央 {R[a]['ds']:.2f}・奥の端 {R[a]['db']:.2f}")
ax.set_xlim(80, W / 2 + 5); ax.set_aspect('equal'); ax.legend(loc='lower left', fontsize=9, bbox_to_anchor=(0, -0.35))
ax.set_title('底から見た右の端（上が奥。机に触れる面の縁）', fontsize=11)
# 4. 正面から（右の端）
ax = axs[1, 1]
for a in (55.0, 60.0):
    v, h = R[a]['case'].project_to_viewport((0, -1000, 15), (0, 0, 1), (0, 0, 15))
    for e in v:
        pts = [e.position_at(t / 20) for t in range(21)]
        ax.plot([p.X for p in pts], [p.Y + 15 for p in pts], color=COL[a][0], lw=1.2, ls='-' if a == 60 else '--')
    ax.plot([], [], color=COL[a][0], label=COL[a][1])
ax.set_xlim(90, W / 2 + 5); ax.set_ylim(-2, 32); ax.set_aspect('equal'); ax.legend(loc='upper left', fontsize=10)
ax.set_title('正面図（手前から）の右の端', fontsize=11)
dv = R[60.0]['vol'] - R[55.0]['vol']
fig.suptitle(f'envoy40 横の削りの角度 55° と 60°（線の高さ 手前 8・奥 13 は同じ）　一番薄い所 {R[55.0]["d"]:.2f} → {R[60.0]["d"]:.2f}、体積 {dv:+.0f} mm³', fontsize=13)
fig.tight_layout(); fig.savefig(OUT, dpi=120); print('saved')
