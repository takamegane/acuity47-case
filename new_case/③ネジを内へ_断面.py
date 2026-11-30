# new_case ③ ケース締結ネジ8本を前後の壁の内側寄り（Y±40.6）へ移し、座繰りを φ4.0 にしたときの、斜めの削りの大きさの確認図
#   使い方：python new_case/③ネジを内へ_断面.py <断面データ.pkl> <出力png>（断面データは①と同じ）
#   今のネジ：Y±42.6、座繰りφ4.5・通し穴φ2.4、座面 手前 z'0.6（M2×10）・奥 z'-5.4（M2×16）
#   案　　　：Y±40.6、座繰りφ4.0（頭 D3.5 とのすき間 片側0.25）・通し穴φ2.4、座面は同じ
import sys, math, pickle
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
R = pickle.load(open(sys.argv[1], 'rb'))
T7, C7 = math.tan(math.radians(7)), math.cos(math.radians(7))
zb = lambda y: -1.0 - T7 * (y + 46.6)
COL = {'top': '#4a78a8', 'bot': '#c07a30', 'wgt': '#666'}
NEW_Y, CB, TH, SEAT = 40.6, 4.0, 2.4, {-1: 0.6, 1: -5.4}
BEV = [((3.5, 3.5), '#1f77b4', 'd3.5・h3.5（45°）'), ((3.5, 5.0), '#9467bd', 'd3.5・h5.0'), ((5.0, 5.0), '#d62728', 'd5・h5（ネジに当たる）')]
fig, axs = plt.subplots(1, 2, figsize=(15, 7.5))
for ax, s in zip(axs, (-1, 1)):
    for nm in ('top', 'bot', 'wgt'):
        for pl in R[(nm, 'x', 25)]:
            ax.plot([p[0] for p in pl], [p[1] for p in pl], color=COL[nm], lw=0.8, alpha=0.45)
    y = s * NEW_Y; seat = SEAT[s]
    # 案の座繰り・通し穴・トップの下穴（φ1.6 深さ6.5）
    lo = min(zb(y - CB / 2), zb(y + CB / 2)) - 0.3
    ax.add_patch(plt.Rectangle((y - CB / 2, lo), CB, seat - lo, fc='#ffd27f', ec='k', lw=1.0))
    ax.add_patch(plt.Rectangle((y - TH / 2, seat), TH, 6.6 - seat, fc='#ffe9bf', ec='k', lw=1.0))
    ax.add_patch(plt.Rectangle((y - 0.8, 6.6), 1.6, 6.5, fc='#dfe8f5', ec='k', lw=1.0))
    ax.axvline(s * 38.6, color='k', lw=0.6, ls=':')
    y0 = s * 46.6
    for (d, h), c, lab in BEV:
        ax.plot([y0, y0 - s * d * C7], [zb(y0) + h, zb(y0 - s * d * C7)], color=c, lw=1.8, ls='--', label=lab)
    ax.set_xlim(*((-48, -33) if s < 0 else (33, 48))); ax.set_ylim(*((-3, 14) if s < 0 else (-13.5, 14)))
    ax.set_aspect('equal'); ax.grid(alpha=0.25); ax.set_xlabel('Y'); ax.set_ylabel("z'")
    ax.set_title(('手前の壁' if s < 0 else '奥の壁') + '（X=25 の断面）', fontsize=12)
    m = (46.6 - NEW_Y - CB / 2)
    ax.text(y0 - s * 0.2, (zb(y0) + 9 if s < 0 else zb(y0) + 17), f'座繰りから外の面まで {m:.1f}\n通し穴から空洞の壁まで {NEW_Y - TH / 2 - 38.6:.1f}\n下穴から枠の内の面まで {NEW_Y - 0.8 - 38.6:.1f}',
            ha='right' if s > 0 else 'left', fontsize=9.5)
axs[0].legend(loc='upper right', fontsize=10)
fig.suptitle('案：ケース締結ネジ8本を Y±40.6 へ（座繰りφ4.0）。うすい線＝今の step13（ネジ Y±42.6・座繰りφ4.5）\n'
             '黄＝案の座繰りと通し穴、水色＝トップの下穴、点線＝空洞・枠の内の面（Y±38.6）、破線＝斜めの削りの案', fontsize=12.5)
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110); print('saved')
