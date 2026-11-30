# new_case ① Envoy 風の「側面の下の斜めの削り」を入れたとき、今のケース（step13）のどこと当たるかを断面で比べる図
#   使い方：python new_case/①斜めの削り_断面比較.py <断面データ.pkl>（step13 の断面。作成は同じフォルダの説明を参照）
#   斜めの削り：外の面を底から高さ h、底面を外の縁から幅 d 削る。図は d＝h（ほぼ45°）の 1・2・4・6 を重ねた
import sys, math, pickle
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
R = pickle.load(open(sys.argv[1], 'rb'))
T7, C7, S7 = math.tan(math.radians(7)), math.cos(math.radians(7)), math.sin(math.radians(7))
zb = lambda y: -1.0 - T7 * (y + 46.6)
COL = {'top': '#4a78a8', 'bot': '#c07a30', 'wgt': '#666'}
SIZES = [(1, '#2a9d4b'), (2, '#1f77b4'), (4, '#9467bd'), (6, '#d62728')]

def draw(ax, key, title, xlim, ylim, bevel):
    for nm in ('top', 'bot', 'wgt'):
        for pl in R[(nm,) + key]:
            ax.plot([p[0] for p in pl], [p[1] for p in pl], color=COL[nm], lw=1.0)
    for d, c in SIZES:
        xs, zs = bevel(d)
        ax.plot(xs, zs, color=c, lw=1.6, ls='--', label=f'd=h={d}')
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect('equal'); ax.grid(alpha=0.25)
    ax.set_title(title, fontsize=11)

def front(d):   # 断面 X=一定、手前の下の角
    y0 = -46.6; return [y0, y0 + d * C7], [zb(y0) + d, zb(y0 + d * C7)]
def back(d):
    y0 = 46.6; return [y0, y0 - d * C7], [zb(y0) + d, zb(y0 - d * C7)]
def side(d):    # 断面 Y=一定、右の下の角（底の高さはYで決まる）
    def f(d, y):
        x0 = 118.8; return [x0, x0 - d], [zb(y) + d, zb(y)]
    return f
fig, axs = plt.subplots(2, 2, figsize=(15, 12))
draw(axs[0, 0], ('x', 25), '手前の壁（X=25 の断面、ケース締結ネジ M2×10 の所）', (-48, -34), (-3, 9), front)
draw(axs[0, 1], ('x', 25), '奥の壁（X=25 の断面、ケース締結ネジ M2×16 の所）', (34, 48), (-13.5, 9), back)
draw(axs[1, 0], ('x', 0), '奥の壁の中央（X=0 の断面、USB の座繰り）', (34, 48), (-13.5, 9), back)
draw(axs[1, 1], ('y', -36.5), '右の壁（Y=-36.5 の断面、手前のゴム足の所）', (104, 120), (-3, 9), lambda d: side(d)(d, -36.5))
axs[0, 0].legend(loc='upper right', fontsize=10)
for ax in axs[0]: ax.set_xlabel('Y'); ax.set_ylabel("z'")
axs[1, 0].set_xlabel('Y'); axs[1, 1].set_xlabel('X')
fig.suptitle('Envoy 風の斜めの削り：d＝底面を外の縁から削る幅、h＝外の面を底から削る高さ（破線＝削った後の外形）\n'
             '青＝トップ、橙＝ボトム、灰＝ウェイト（step13 の断面。外の面に垂直な断面）', fontsize=13)
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=110)
print('saved')
