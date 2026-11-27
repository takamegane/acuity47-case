# モデリング⑥ USBの窓（内側 9.34×3.56）とポケットBの角R1.5の境目にできた、0.01の小さな段差（step4から）
#   窓の切り抜きを Y 38.59（壁の内面 38.6 より 0.01 手前）から始めたため、ポケットBの角R1.5の外側に幅約0.2・奥行0.01の切り欠きが残っている
#   断面 z'=-2.65（窓の高さの中央）を上から見た図
import sys, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from build123d import *
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUT = sys.argv[1:3]
b = import_step(f'{ROOT}/output/ACUITY47_step5_bottom.step')
sl = b & Box(30, 20, 0.002).moved(Location((0, 38, -2.65)))
fig, axs = plt.subplots(1, 2, figsize=(16, 6.5))
for ax, (xl, yl, t) in zip(axs, (((-9, 9), (35.5, 41.5), 'USBの窓のまわり（z\'=-2.65の断面）'), ((4.2, 4.9), (38.45, 38.75), '右側の境目の拡大'))):
    for f in sl.faces():
        if abs(f.normal_at().Z) < 0.9: continue
        P = [f.outer_wire().position_at(t / 2000) for t in range(2001)]
        ax.fill([p.X for p in P], [p.Y for p in P], fc='#f0c9a0', ec='k', lw=0.8)
    ax.axhline(38.6, color='tab:blue', ls=':', lw=0.8); ax.text(xl[0] + 0.02 * (xl[1] - xl[0]), 38.6, '壁の内面 Y=38.6', color='tab:blue', fontsize=9, va='bottom')
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal'); ax.grid(alpha=.25); ax.set_title(t, loc='left'); ax.set_xlabel('X'); ax.set_ylabel('Y')
axs[1].annotate('0.01の切り欠き（X 4.47から4.67）', xy=(4.57, 38.593), xytext=(4.22, 38.70), arrowprops=dict(arrowstyle='->', color='tab:red'), color='tab:red', fontsize=10)
axs[1].annotate('ポケットBの角R1.5と窓の間の薄い肉\n（X 4.3から4.67、厚さ0から約0.05）', xy=(4.5, 38.58), xytext=(4.22, 38.47), arrowprops=dict(arrowstyle='->', color='tab:purple'), color='tab:purple', fontsize=10)
fig.suptitle('橙＝ボトムケース。USBの窓（X±4.67）の内側の端で、ポケットB（X±5.8、角R1.5）の丸みとの間に、薄い肉と0.01の切り欠きが残っている（左右対称）', fontsize=12)
fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig(OUT, dpi=100)
