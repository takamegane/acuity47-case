# モデリング⑥ Flyの下のポケットの変更（step5 → step6）の確認図：全体図と詳細図
#   使い方：python 'output/⑥Flyポケット_確認図.py' <ROOT> <出力png> <作業フォルダ>
import sys, pyvista as pv, matplotlib
from build123d import *
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG, TMP = sys.argv[1:4]
A = {}
for st in ('step5', 'step6'):
    a = import_step(f'{ROOT}/output/ACUITY47_{st}_assembly.step'); A[st] = {c.label: c for c in a.children}
fly = Compound(A['step6']['TheFly_DaughterBoard_V4_2_v1'].solids())
clip = Box(40, 22, 30).moved(Location((0, 38, -2)))
cut = Box(40, 22, 20).moved(Location((0, 38, -2.655 - 10)))
back = Box(40, 14, 40).moved(Location((0, 42, 0)))
def mesh(shp, n):
    f = f'{TMP}/fin6_{n}.stl'; export_stl(shp, f, tolerance=0.01, angular_tolerance=0.1); return pv.read(f)
M = {}
for st in ('step5', 'step6'):
    b = A[st]['Bottom_case']
    M[st + 'c'] = mesh(b & clip, st + 'c'); M[st + 's'] = mesh(b & cut, st + 's')
M['all'] = mesh(A['step6']['Bottom_case'], 'all'); M['fly'] = mesh(fly, 'fly')
M['back'] = mesh(A['step6']['Bottom_case'] & back, 'back'); M['topb'] = mesh(A['step6']['Top_case'] & back, 'topb')
OR, GR, BL = '#e6b07a', '#2f6b3a', '#8fb3d9'
def shot(items, cam, par=None, box=None, edges=True):
    p = pv.Plotter(off_screen=True, window_size=(1000, 720)); p.set_background('white')
    for k, col, op in items:
        p.add_mesh(M[k], color=col, opacity=op)
        if edges and col == OR: p.add_mesh(M[k].extract_feature_edges(35), color='#222222', line_width=1.3)
    if box: p.add_mesh(pv.Box(box).extract_all_edges(), color='red', line_width=4)
    p.camera.position, p.camera.focal_point, p.camera.up = cam
    if par: p.enable_parallel_projection(); p.camera.parallel_scale = par
    img = p.screenshot(None, return_img=True); p.close(); return img
OBL = ((0, 8, 32), (0, 37, -2.5), (0, 0, 1)); TOPV = ((0, 33.5, 80), (0, 33.5, 0), (0, 1, 0))
SEC = ((0, 18, 26), (0, 38.5, -3.5), (0, 0, 1)); ZM = ((3.2, 35.0, 3.0), (4.6, 38.6, -2.9), (0, 0, 1))
P = [
    ('① 全体：ボトムケース（step6）。赤い枠＝変更した場所（奥の中央、Flyの下）', shot([('all', OR, 1)], ((90, -150, 170), (0, 8, -4), (0, 0, 1)), box=(-16, 16, 26, 47, -6, 2), edges=False)),
    ('② 全体：赤い枠の中にFlyを付けた状態（緑＝Fly、半透明）', shot([('step6c', OR, 1), ('fly', GR, 0.5)], OBL)),
    ('③ 変更前（step5）：手前の上から', shot([('step5c', OR, 1)], OBL)),
    ('④ 変更後（step6）：中央は X±7.5 の長方形1つ（角R2）、奥は耳の外側からまっすぐ（角R1.5）', shot([('step6c', OR, 1)], OBL)),
    ('⑤ 変更前：真上から（Flyあり）', shot([('step5c', OR, 1), ('fly', GR, 0.45)], TOPV, 9.5)),
    ('⑥ 変更後：真上から（Flyあり）。耳の外側と手前の当て面（すき間0.5）はそのまま', shot([('step6c', OR, 1), ('fly', GR, 0.45)], TOPV, 9.5)),
    ('⑦ 変更前：窓の高さの断面、右側の窓の端の拡大（刃のような薄い肉）', shot([('step5s', OR, 1)], ZM)),
    ('⑧ 変更後：同じ所。薄い肉はなく、窓の口がポケットの平らな奥の壁に開く', shot([('step6s', OR, 1)], ZM)),
    ('⑨ 変更後：窓の高さ（z\'=-2.65）の断面、手前の上から', shot([('step6s', OR, 1)], SEC)),
    ('⑩ 変更後：外側（背面）から見たUSBの開口。外から見た形は変わらない', shot([('back', OR, 1), ('topb', BL, 1)], ((0, 85, 8), (0, 46.6, -1.0), (0, 0, 1)), edges=False)),
]
fig, axs = plt.subplots(5, 2, figsize=(20, 36))
for ax, (t, img) in zip(axs.flat, P):
    ax.imshow(img); ax.axis('off'); ax.set_title(t, loc='left', fontsize=12.5)
fig.suptitle('モデリング⑥：Flyの下のポケットをまっすぐな壁で削る形（step5 → step6）', fontsize=15)
fig.tight_layout(rect=(0, 0, 1, 0.985)); fig.savefig(OUTPNG, dpi=70)
