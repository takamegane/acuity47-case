# envoy40：PCB スナップの配置案の図（2026-11-30）。置ける範囲は envoy40_スナップ置ける範囲.csv（envoy40_スナップ置ける範囲.py の結果）
#   使い方：python new_case/envoy40_v2/envoy40_スナップ配置案.py <リポジトリのルート> <出力png>
#   スナップ：縁に沿って幅 17.0、PCB の内側へ 1.7（溝）・外側へ 1.12（突起まで 1.20）
#   案（2026-11-30 本人：左右の縁は PCB に切り欠きがないので使えない → スナップは PCB の切り欠きの位置に付ける）：
#     N8 8個：切り欠き全部（手前・奥 X±38.1・±95.25）／N4o 4個：外側 X±95.25／N4i 4個：内側 X±38.1
#   （前の案 P1〜P3 は左右や切り欠きのない所を使っていたので取りやめ）
import sys, csv
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG = sys.argv[1], sys.argv[2]
HX, HY = 113.775, 37.575; U = 19.05
rows = list(csv.DictReader(open(f'{ROOT}/new_case/envoy40_v2/envoy40_スナップ置ける範囲.csv')))
L, IN, OUT = 17.0, 1.7, 1.12
def snap_rect(edge, t):
    if edge == 'front': return (t - L / 2, -HY - OUT, L, IN + OUT)
    if edge == 'back':  return (t - L / 2, HY - IN, L, IN + OUT)
    if edge == 'left':  return (-HX - OUT, t - L / 2, IN + OUT, L)
    if edge == 'right': return (HX - IN, t - L / 2, IN + OUT, L)
NOTCH_X = (-95.25, -38.1, 38.1, 95.25)   # PCB の切り欠き（KiCad の基板外形：手前・奥の縁、深さ 2.5、幅 縁で約8.5・奥で5.84）
PLANS = [('N8：8個（切り欠き全部：手前・奥 X±38.1・±95.25）', [(e, x) for e in ('front', 'back') for x in NOTCH_X]),
         ('N4o：4個（外側の切り欠き：手前・奥 X±95.25）', [(e, x) for e in ('front', 'back') for x in (-95.25, 95.25)]),
         ('N4i：4個（内側の切り欠き：手前・奥 X±38.1）', [(e, x) for e in ('front', 'back') for x in (-38.1, 38.1)])]
fig, axs = plt.subplots(len(PLANS), 1, figsize=(16, 6 * len(PLANS)))
for ax, (title, snaps) in zip(axs, PLANS):
    ax.add_patch(plt.Rectangle((-114.8, -38.6), 229.6, 77.2, fc='none', ec='#999', lw=1, ls='--'))
    ax.add_patch(plt.Rectangle((-HX, -HY), 2 * HX, 2 * HY, fc='#dfe9df', ec='#585', lw=1.2))
    for nx in NOTCH_X:   # 切り欠き（白で抜く）
        for sy in (-1, 1):
            ax.add_patch(plt.Rectangle((nx - 2.92, sy * HY - (2.5 if sy > 0 else 0)), 5.84, 2.5, fc='white', ec='#585', lw=0.8))
    for r in range(4):
        for c in range(12):
            if r == 0 and c in (5, 6): continue   # 手前の段の真ん中は 2U のスペースバー
            ax.add_patch(plt.Rectangle((-114.3 + c * U + 2.525, -38.1 + r * U + 2.525), 14, 14, fc='none', ec='#bbb', lw=0.6))
    ax.add_patch(plt.Rectangle((-114.3 + 5 * U + 2.525, -38.1 + 2.525), U + 14, 14, fc='none', ec='#bbb', lw=0.6))
    # 置けない所（スナップの中心がそこに来ると何かに当たる範囲）を縁に赤で
    for x in rows:
        if x['hits']:
            t = int(x['pos']); e = x['edge']
            if e in ('front', 'back'):
                y = -HY - 3.2 if e == 'front' else HY + 2.2
                ax.add_patch(plt.Rectangle((t - 0.5, y), 1, 1.0, fc='#e55', ec='none'))
            else:
                xx = -HX - 3.2 if e == 'left' else HX + 2.2
                ax.add_patch(plt.Rectangle((xx, t - 0.5), 1.0, 1, fc='#e55', ec='none'))
    for e, t in snaps:
        x0, y0, w, h = snap_rect(e, t)
        ax.add_patch(plt.Rectangle((x0, y0), w, h, fc='#3c7dd9', ec='k', lw=0.8))
        ax.text(x0 + w / 2, y0 + h / 2 + (4 if e == 'back' else -4 if e == 'front' else 0) + 0,
                f'{t:g}', ha='center', va='center', fontsize=9, color='#1d4f99')
    ax.set_xlim(-125, 125); ax.set_ylim(-46, 46); ax.set_aspect('equal'); ax.grid(alpha=0.2)
    ax.set_title(title + '　（青＝スナップ、赤＝その位置にスナップの中心を置くと部品に当たる範囲、緑＝PCB、点線＝今の内径）', fontsize=11)
fig.tight_layout(); fig.savefig(OUTPNG, dpi=100); print('saved')
