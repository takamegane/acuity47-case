# モデリング⑤ トップのネジ穴（タップ）の深さ：変更前（下穴5.5）と変更後（下穴6.5・ネジ山5.0）の比較図
#   奥のネジ M2×16 の位置（Y=42.6）、トップの壁の断面。高さは分割面からの距離（分割面 z'=6.6）
#   ネジの長さの誤差 ±0.35（M2×16）→ ネジ先は分割面から 4.0（呼び）〜 4.35（一番長いとき）
#   タップの先端はネジ山が浅い（食いつき部）。完全なネジ山は下穴の底より約1.0手前まで（実際は0.8〜1.2、タップによる）として描く
import sys, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False

WALL_IN, WALL_OUT, Y, TOP_H = 38.6, 46.6, 42.6, 10.0      # トップの壁（分割面から縁の上面まで10.0）
CASES = [('変更前：下穴の深さ5.5（ネジ山の深さは指定なし）', 5.5, 4.5, 'tab:red'),
         ('変更後：下穴の深さ6.5、ネジ山の深さ5.0', 6.5, 5.0, 'tab:green')]

fig, axs = plt.subplots(1, 2, figsize=(15, 8.2))
for ax, (title, drill, full, col) in zip(axs, CASES):
    # トップの壁とボトムの壁（一部）
    ax.add_patch(mp.Rectangle((WALL_IN, 0), WALL_OUT - WALL_IN, TOP_H, fc='#bcd3ea', ec='k'))
    ax.add_patch(mp.Rectangle((WALL_IN, -3.5), WALL_OUT - WALL_IN, 3.5, fc='#f0c9a0', ec='k'))
    # 下穴（ドリルの先端は118°の円すい）
    r = 0.8
    ax.add_patch(mp.Polygon([(Y - r, 0), (Y + r, 0), (Y + r, drill), (Y, drill + r / 1.664), (Y - r, drill)], fc='white', ec='k', lw=0.8))
    ax.add_patch(mp.Rectangle((Y - 1.2, -3.5), 2.4, 3.5, fc='white', ec='k', lw=0.8))   # ボトムの通し穴
    # ネジ山：完全なネジ山（濃い）と浅いネジ山（薄い）
    ax.add_patch(mp.Rectangle((Y - 1.0, 0), 2.0, full, fc='none', ec='#555', hatch='----', lw=0))
    ax.add_patch(mp.Rectangle((Y - 1.0, full), 2.0, drill - full, fc='none', ec='#bbb', hatch='- ', lw=0))
    # ネジ：呼びの長さ（実線）と一番長いとき（破線）
    ax.add_patch(mp.Rectangle((Y - 0.95, -3.5), 1.9, 4.0 + 3.5, fc='#777', ec='k', alpha=0.85))
    ax.add_patch(mp.Rectangle((Y - 0.95, 4.0), 1.9, 0.35, fc='none', ec='k', ls='--', lw=1.0))
    # 寸法線
    def dim(x, z0, z1, txt, c='tab:blue', side=1):
        ax.annotate('', xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle='<->', lw=1.0, color=c))
        ax.text(x + 0.2 * side, (z0 + z1) / 2, txt, fontsize=10, color=c, va='center', ha='left' if side > 0 else 'right')
    dim(53.0, 0, drill, f'下穴の深さ {drill}')
    dim(53.0, drill + r / 1.664, TOP_H, f'上面までの肉 約{TOP_H - drill - r / 1.664:.1f}\n（ドリル先端まで）')
    dim(38.2, 0, full, f'完全なネジ山 約{full}', c='#333', side=-1)
    dim(38.2, full, drill, '浅いネジ山\n（タップの先端）', c='#999', side=-1)
    margin = full - 4.35
    for z, t in ((4.0, 'ネジ先（呼び）4.0'), (4.35, 'ネジ先（一番長いとき）4.35')):
        ax.plot([Y + 1.0, 47.2], [z, z], color='k', lw=0.6, ls=':')
    ax.text(47.3, 3.8, 'ネジ先（呼び）4.0', fontsize=8.5, va='center')
    ax.text(47.3, 4.55, 'ネジ先（一番長いとき）4.35', fontsize=8.5, va='center')
    ax.plot([Y - 1.0, Y + 1.0], [full, full], color=col, lw=2.2)
    mtxt = f'ネジ先から完全なネジ山の端まで\n余裕 {margin:+.2f}' if margin > 0.3 else 'ネジ先から完全なネジ山の端まで\n余裕 -0.05 から +0.35（タップしだい）→ ほぼ余裕なし'
    ax.text(30.5, 12.6, mtxt, fontsize=10.5, color=col, va='center', fontweight='bold')
    ax.annotate('', xy=(Y + 1.0, (full + 4.35) / 2), xytext=(37.0, 11.7), arrowprops=dict(arrowstyle='->', color=col, lw=1.2))
    ax.axhline(0, color='gray', ls=':', lw=0.8); ax.text(30.3, 0.15, '分割面（0）', color='gray', fontsize=9)
    ax.text(30.3, TOP_H + 0.15, '縁の上面（10.0）', color='gray', fontsize=9)
    ax.set_xlim(30, 60); ax.set_ylim(-6.0, 13.8); ax.set_aspect('equal'); ax.grid(alpha=.15)
    ax.set_title(title, loc='left', fontsize=12, color=col)
    ax.set_xlabel('Y（奥の壁、ネジは Y=42.6）'); ax.set_ylabel('分割面からの高さ')

axs[0].text(30.3, -5.6, 'ネジが長めに作られていると、ネジ先が浅いネジ山に届き、\n頭が座る前に締まりきるおそれがある', fontsize=10, color='tab:red')
axs[1].text(30.3, -5.6, 'ネジが一番長くても、ネジ先は完全なネジ山の中で止まる\n（ネジ山がかかる長さは4.0で変わらない）', fontsize=10, color='tab:green')
fig.suptitle('トップのネジ穴（タップ）の深さ：変更前と変更後（奥のネジ M2×16。手前の M2×10 もネジ先の位置は同じ）\n'
             '灰色の棒＝ネジ（破線＝長さの誤差+0.35）　濃い横線＝完全なネジ山　薄い横線＝タップの先端の浅いネジ山', fontsize=12)
fig.tight_layout(); fig.savefig(sys.argv[1], dpi=120)
