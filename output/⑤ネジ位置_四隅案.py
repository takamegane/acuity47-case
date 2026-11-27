# モデリング⑤ ケースを留めるネジの外側4本の位置：今（X±107）と四隅（X±114.8）の比較（上から透かして見た図）
#   四隅：ネジの中心を左右の外面・前後の外面からそれぞれ4.0（座繰り⌀4.5の周りに1.75残る）＝ X±114.8、Y±42.6
#   ゴム足は案A（X±110.5、Y±34.8）を重ねて、ネジからの距離を示す
import sys, math, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
OX, OY, IX, IY = 118.8, 46.6, 114.8, 38.6
PLATE = (114.3, 38.1)                   # プレートの本体（タブを除く）の外形の目安
TABS = [(x, y) for x in (-95.25, -38.1, 38.1, 95.25) for y in (-41.1, 41.1)]
FOOT = (110.5, 34.8)
CASES = [('今：X±25、±107', 107.0, 'tab:gray'), ('四隅案：X±25、±114.8', 114.8, 'tab:red')]

fig = plt.figure(figsize=(18, 11))
gs = fig.add_gridspec(2, 3, width_ratios=[1, 1, 0.6])
for row, (title, xo, col) in enumerate(CASES):
    screws = [(x, y) for x in (-xo, -25, 25, xo) for y in (-42.6, 42.6)]
    for k, (ax, zoom) in enumerate(((fig.add_subplot(gs[row, 0:2]), False), (fig.add_subplot(gs[row, 2]), True))):
        ax.add_patch(mp.Rectangle((-OX, -OY), 2 * OX, 2 * OY, fc='#f0c9a0', ec='k', lw=1.2))
        ax.add_patch(mp.Rectangle((-IX, -IY), 2 * IX, 2 * IY, fc='#fbeee0', ec='#8a6a4a', ls='--', lw=0.8))
        ax.add_patch(mp.Rectangle((-PLATE[0], -PLATE[1]), 2 * PLATE[0], 2 * PLATE[1], fc='none', ec='tab:blue', ls=':', lw=0.9))
        for tx, ty in TABS:
            ax.add_patch(mp.Rectangle((tx - 5, ty - 3), 10, 6, fc='none', ec='tab:blue', ls=':', lw=0.9))
        for sx, sy in screws:
            ax.add_patch(mp.Circle((sx, sy), 2.25, fc='white', ec=col, lw=1.6))
            ax.add_patch(mp.Circle((sx, sy), 1.2, fc=col, ec=col))
        for fx in (-FOOT[0], FOOT[0]):
            for fy in (-FOOT[1], FOOT[1]):
                ax.add_patch(mp.Circle((fx, fy), 5.25, fc='tab:green', alpha=0.35, ec='tab:green'))
        if not zoom:
            # ネジの間隔
            xs = [-xo, -25, 25, xo]
            for a, b_ in zip(xs, xs[1:]):
                ax.annotate('', xy=(a, -51), xytext=(b_, -51), arrowprops=dict(arrowstyle='<->', lw=0.9, color=col))
                ax.text((a + b_) / 2, -52.2, f'{b_ - a:.1f}', ha='center', va='top', fontsize=10, color=col)
            ax.annotate('', xy=(xo, -46.9), xytext=(OX, -46.9), arrowprops=dict(arrowstyle='<->', lw=0.9, color=col))
            ax.text(OX + 1, -48.5, f'角まで\n{OX - xo:.1f}', fontsize=9, color=col, va='top')
            ax.text(0, 0, 'タブ（青い点線）とプレートの外形の目安、ゴム足（緑）は案A', ha='center', fontsize=9.5, color='dimgray')
            ax.set_xlim(-124, 128); ax.set_ylim(-58, 50); ax.axis('off')
            ax.set_title(title, loc='left', fontsize=13, color=col)
        else:
            d = math.hypot(xo - FOOT[0], 42.6 - FOOT[1])
            ax.plot([xo, FOOT[0]], [-42.6, -FOOT[1]], color='k', lw=0.8)
            ax.text((xo + FOOT[0]) / 2 + 0.6, (-42.6 - FOOT[1]) / 2, f'ゴム足まで {d:.2f}', fontsize=9)
            if xo > 110:
                ax.annotate('', xy=(xo + 2.25, -42.6), xytext=(OX, -42.6), arrowprops=dict(arrowstyle='<->', lw=0.8))
                ax.text(OX + 0.3, -41.6, '1.75', fontsize=9)
                ax.annotate('', xy=(xo, -42.6 - 2.25), xytext=(xo, -OY), arrowprops=dict(arrowstyle='<->', lw=0.8))
                ax.text(xo - 0.3, -OY - 1.0, '1.75', fontsize=9, ha='right', va='top')
                ax.text(97, -27, 'プレートまで 4.1\nPCBまで 4.8\n座繰り・通し穴・下穴の周りの肉 1.75以上', fontsize=9.5, va='top', color=col)
            ax.set_xlim(95, 125); ax.set_ylim(-51, -25); ax.set_aspect('equal'); ax.grid(alpha=.2)
            ax.set_title('右手前の角の拡大', loc='left', fontsize=11)
        ax.set_aspect('equal')
fig.suptitle('ケースを留めるネジの外側4本の位置（上から透かして見た図）。橙＝ボトムの外形、破線＝内側の空洞、丸＝ネジの座繰り φ4.5', fontsize=13)
fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(sys.argv[1], dpi=100)
