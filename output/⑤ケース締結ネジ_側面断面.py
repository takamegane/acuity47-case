# モデリング⑤ ケースを留めるネジ（8本、X±25・±107、Y±42.6）の側面断面
#   断面 X=25（手前と奥のネジを通る）。座標はプレート基準（z'）、ネジの軸は z' 方向（プレートに垂直）
#   決定値：座繰り⌀4.5、通し穴⌀2.4、トップのタップ下穴⌀1.6 深さ6.5・有効ネジ深さ5.0（分割面から）、トップにかかる長さ4.0
#   頭は鍋ネジ（⌀4.0×1.6）で描く（鍋・バインド・ボタンボルトのいずれも可）
#   案：手前 M2×10、奥 M2×16
import sys, math, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mp
from build123d import import_step, Box, Location
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT = sys.argv[1]
top = import_step(f'{ROOT}/output/ACUITY47_step5_top.step')
bot = import_step(f'{ROOT}/output/ACUITY47_step5_bottom.step')
SPLIT, T7 = 6.6, math.tan(math.radians(7))
zb = lambda y: -1.0 - T7 * (y + 46.6)            # 底面の z'
ENG, HEAD_H, HEAD_D, CB_D, THRU_D, TAP_D, TAP_DEPTH = 4.0, 1.6, 4.0, 4.5, 2.4, 1.6, 6.5

def section(ax, shp, col):
    sl = shp & Box(0.001, 200, 80).moved(Location((25, 0, 0)))
    for f in sl.faces():
        if abs(f.normal_at().X) < 0.9: continue
        P = [f.outer_wire().position_at(t / 600) for t in range(601)]
        ax.fill([p.Y for p in P], [p.Z for p in P], fc=col, ec='k', lw=0.6)
        for w in f.inner_wires():
            Q = [w.position_at(t / 200) for t in range(201)]
            ax.fill([q.Y for q in Q], [q.Z for q in Q], fc='white', ec='k', lw=0.6)

def screw(ax, y, L, label=True):
    tip = SPLIT + ENG; seat = tip - L
    r = CB_D / 2
    ax.add_patch(mp.Polygon([(y - r, seat), (y + r, seat), (y + r, zb(y + r) - 0.3), (y - r, zb(y - r) - 0.3)], fc='white', ec='tab:red', lw=0.8))
    ax.add_patch(mp.Rectangle((y - THRU_D/2, seat), THRU_D, SPLIT - seat, fc='white', ec='tab:red', lw=0.8))
    ax.add_patch(mp.Rectangle((y - TAP_D/2, SPLIT), TAP_D, TAP_DEPTH, fc='white', ec='tab:red', lw=0.8))
    ax.add_patch(mp.FancyBboxPatch((y - HEAD_D/2 + 0.3, seat - HEAD_H), HEAD_D - 0.6, HEAD_H, boxstyle='round,pad=0,rounding_size=0.3', fc='#333', ec='k'))
    ax.add_patch(mp.Rectangle((y - 1.0, seat), 2.0, L, fc='#777', ec='k'))
    return seat, tip

fig, axs = plt.subplots(1, 2, figsize=(18, 6.2), gridspec_kw=dict(width_ratios=[1.55, 1]))
# 左：全体（X=25の断面）
ax = axs[0]
section(ax, bot, '#f0c9a0'); section(ax, top, '#bcd3ea')
for y, L in ((-42.6, 10), (42.6, 16)):
    seat, tip = screw(ax, y, L)
    ax.annotate(f'M2×{L}\n座繰りの深さ 約{seat - zb(y):.1f}（中心で）', xy=(y, seat - HEAD_H), xytext=((14 if y > 0 else -34), 2.6), fontsize=9.5, arrowprops=dict(arrowstyle='->'))
ax.axhline(SPLIT, color='gray', ls=':', lw=0.8); ax.text(-20, SPLIT + 0.3, "分割面 z'=6.6", color='gray', fontsize=8)
ax.set_aspect('equal'); ax.set_xlim(-50, 50); ax.set_ylim(-15, 19); ax.grid(alpha=.2)
ax.set_title('X=25 の断面：手前 M2×10、奥 M2×16', loc='left', fontsize=11)
ax.set_xlabel('Y（手前 → 奥）'); ax.set_ylabel("z'（プレート基準）")
ax.text(-48, 17.4, '青＝トップ　橙＝ボトム　赤線＝座繰りφ4.5・通し穴φ2.4・タップ下穴φ1.6 深さ6.5（有効ネジ深さ5.0）', fontsize=8.5)

# 右：奥のM2×16の拡大と寸法
ax = axs[1]
section(ax, bot, '#f0c9a0'); section(ax, top, '#bcd3ea')
y = 42.6; seat, tip = screw(ax, y, 16)
def dim(x, z0, z1, txt, side=1):
    ax.annotate('', xy=(x, z0), xytext=(x, z1), arrowprops=dict(arrowstyle='<->', lw=0.9, color='tab:blue'))
    ax.text(x + 0.25 * side, (z0 + z1) / 2, txt, fontsize=9, color='tab:blue', va='center', ha='left' if side > 0 else 'right')
dim(47.6, SPLIT, tip, 'トップにかかる長さ 4.0')
dim(47.6, tip, SPLIT + TAP_DEPTH, '下穴の余り 2.5\n（うち完全なネジ山 1.0）')
dim(47.6, seat, SPLIT, 'ボトムを通る長さ 12.0\n（通し穴φ2.4）')
dim(37.6, zb(y), seat, '座繰り 約6.6\n（中心で）', side=-1)
for z, t in ((tip, f"ネジ先 z'={tip:.1f}"), (SPLIT + TAP_DEPTH, f"下穴の底 z'={SPLIT + TAP_DEPTH:.1f}"), (seat, f"頭の座面 z'={seat:.1f}"), (SPLIT, "分割面 z'=6.6")):
    ax.plot([y - 2.6, 47.3], [z, z], color='gray', lw=0.5, ls=':')
    ax.text(y - 2.7, z, t, fontsize=8, color='dimgray', ha='right', va='center')
ax.text(27.0, 17.8, "縁の上面 z'=16.6（下穴の底から3.5残る）", fontsize=8, color='dimgray')
ax.text(27.0, -15.6, '座繰りの両側の壁は 1.75 ずつ（壁の厚さ8、ネジは中央）', fontsize=8, color='dimgray')
ax.set_aspect('equal'); ax.set_xlim(26, 57); ax.set_ylim(-16.5, 19); ax.grid(alpha=.2)
ax.set_title('奥の M2×16 の拡大', loc='left', fontsize=11); ax.set_xlabel('Y')
fig.suptitle('ケースを留めるネジ（8本のうち X=25 の手前と奥の2本）。頭は鍋ネジ φ4.0×1.6 で描画、ネジの軸はプレートに垂直', fontsize=12)
fig.tight_layout(); fig.savefig(sys.argv[2], dpi=120)
