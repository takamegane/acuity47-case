# モデリング⑤ ゴム足の座繰り（⌀10.5×深さ0.5）の位置案。ケースを留めるネジ（座繰り⌀4.5、四隅 X±114.8・中央 X±25、Y±42.6）の中心から8.5以上離す
#   ゴム足は外の縁から3以上（外側の面取りの分の仮の余裕）。角のネジを避けて、横・斜め・前後のどちらへ逃がすかの3案
#   8.5 ＝ ゴム足の座繰りの半径5.25 ＋ ネジの座繰りの半径2.25 ＋ 間の肉1.0
#   図は上から透かして見た向き（X・Yはケースと同じ。下から見ると左右が逆になる）
import sys, math, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
OX, OY, IX, IY = 118.8, 46.6, 114.8, 38.6
T7 = math.tan(math.radians(7)); zb = lambda y: -1.0 - T7 * (y + 46.6)
SCREWS = [(x, y) for x in (-114.8, -25, 25, 114.8) for y in (-42.6, 42.6)]
FOOT_R, CB_R, KEEP = 5.25, 2.25, 8.5
KEY_X, KEY_Y = 104.78, 28.57            # 一番外側のキーの中心（スイッチの位置、叩き台v3）
OPTS = [('案A：左右寄り（X±110.5、Y±35.2）', 110.5, 35.2, 'tab:green'),
        ('案C：斜め（X±108.7、Y±36.5）＝左右の縁・前後の縁から同じ10.1内側', 108.7, 36.5, 'tab:orange'),
        ('案B：前後寄り（X±107.4、Y±38.3）', 107.4, 38.3, 'tab:purple')]
def info(fx, fy):
    d = min(math.hypot(fx - abs(sx), fy - abs(sy)) for sx, sy in SCREWS)    # 一番近いネジの中心まで
    ex, ey = OX - fx - FOOT_R, OY - fy - FOOT_R                              # 外の縁まで（左右、前後）
    y_lo = max(-fy - FOOT_R, -IY)                                            # 手前のゴム足のうち、空洞の下にある一番手前の位置
    t = (1.0 - zb(y_lo)) - 0.5                                               # そこの床の厚み（床の上面 z'=1.0、座繰りの分0.5を引く）
    return d, ex, ey, t

fig = plt.figure(figsize=(18, 16.5))
gs = fig.add_gridspec(3, 3, width_ratios=[1, 1, 0.62])
for row, (title, fx, fy, col) in enumerate(OPTS):
    ax = fig.add_subplot(gs[row, 0:2])
    ax.add_patch(mp.Rectangle((-OX, -OY), 2 * OX, 2 * OY, fc='#f0c9a0', ec='k', lw=1.2))
    ax.add_patch(mp.Rectangle((-IX, -IY), 2 * IX, 2 * IY, fc='none', ec='#8a6a4a', ls='--', lw=0.8))
    ax.add_patch(mp.Rectangle((-KEY_X, -KEY_Y), 2 * KEY_X, 2 * KEY_Y, fc='none', ec='tab:blue', ls=':', lw=1.0))
    ax.text(-KEY_X + 1, KEY_Y - 4, 'キーの中心が並ぶ範囲\n（一番外側のキーの中心 X±104.8、Y±28.6）', fontsize=8.5, color='tab:blue', va='top')
    for sx, sy in SCREWS:
        ax.add_patch(mp.Circle((sx, sy), KEEP, fc='#d62728', alpha=0.10, ec='#d62728', ls=':', lw=0.8))
        ax.add_patch(mp.Circle((sx, sy), CB_R, fc='white', ec='k', lw=0.8))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ax.add_patch(mp.Circle((sx * fx, sy * fy), FOOT_R, fc=col, alpha=0.55, ec=col, lw=1.2))
    # 支える範囲（ゴム足を結んだ四角）
    ax.add_patch(mp.Rectangle((-fx, -fy), 2 * fx, 2 * fy, fc='none', ec=col, lw=1.4))
    d, ex, ey, t = info(fx, fy)
    ax.text(0, 0, f'ゴム足の中心の間隔\n左右 {2*fx:.1f}、前後 {2*fy:.1f}（囲む面積 {4*fx*fy/100:.0f} 平方cm）\n外の縁からゴム足の中心まで 左右 {OX-fx:.1f}、前後 {OY-fy:.1f}', ha='center', va='center', fontsize=11, color=col, fontweight='bold')
    ax.text(0, -OY - 3.5, '手前', ha='center', va='top', fontsize=10); ax.text(0, OY + 1.5, '奥', ha='center', fontsize=10)
    ax.set_xlim(-124, 124); ax.set_ylim(-53, 52); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title, loc='left', fontsize=13, color=col)
    # 右下の角の拡大
    az = fig.add_subplot(gs[row, 2])
    az.add_patch(mp.Rectangle((-OX, -OY), 2 * OX, 2 * OY, fc='#f0c9a0', ec='k', lw=1.2))
    az.add_patch(mp.Rectangle((-IX, -IY), 2 * IX, 2 * IY, fc='none', ec='#8a6a4a', ls='--', lw=0.8))
    for sx, sy in SCREWS:
        az.add_patch(mp.Circle((sx, sy), KEEP, fc='#d62728', alpha=0.10, ec='#d62728', ls=':', lw=0.8))
        az.add_patch(mp.Circle((sx, sy), CB_R, fc='white', ec='k', lw=0.8))
    az.add_patch(mp.Circle((fx, -fy), FOOT_R, fc=col, alpha=0.55, ec=col, lw=1.2))
    az.plot([fx, 114.8], [-fy, -42.6], color='k', lw=0.8)
    az.text((fx + 114.8) / 2 + 0.6, (-fy - 42.6) / 2 - 0.3, f'{d:.2f}', fontsize=9)
    az.annotate('', xy=(fx + FOOT_R, -fy), xytext=(OX, -fy), arrowprops=dict(arrowstyle='<->', lw=0.9))
    az.text(OX + 0.4, -fy, f'外の縁まで\n{ex:.2f}', fontsize=9, va='center')
    az.annotate('', xy=(fx, -fy - FOOT_R), xytext=(fx, -OY), arrowprops=dict(arrowstyle='<->', lw=0.9))
    az.text(fx - 0.5, -OY - 1.6, f'手前の縁まで {ey:.2f}', fontsize=9, ha='center', va='top')
    az.set_xlim(90, 126); az.set_ylim(-52, -24); az.set_aspect('equal'); az.grid(alpha=.2)
    az.set_title('右手前の角の拡大', loc='left', fontsize=11)
    az.text(91, -25.5, f'ネジの中心まで {d:.2f}（8.5以上）\n座繰りの上の床の厚み 約{t:.2f}（2.0以上）', fontsize=9.5, va='top', color=col)
fig.suptitle('ゴム足の座繰り φ10.5×深さ0.5 の位置案（上から透かして見た図）\n'
             '橙＝ボトムの外形、破線＝内側の空洞、白丸＝ネジの座繰り φ4.5、赤い点線の円＝ネジから8.5の範囲（ここにゴム足の中心を置かない）、青い点線＝キーの中心の範囲', fontsize=12.5)
fig.tight_layout(rect=(0, 0, 1, 0.965)); fig.savefig(sys.argv[1], dpi=100)
for title, fx, fy, col in OPTS:
    print(title, [round(v, 2) for v in info(fx, fy)])
