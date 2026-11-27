# モデリング⑥ 案4（本人提案）：USBの窓（楕円 9.34×3.56 角R1.45）を、ケースに垂直（Y方向）にまっすぐ内側へ延ばして切る
#   今：窓は仕切り壁の中（Y 38.59〜39.6）だけ → ポケットBの丸い角と窓の境目に薄い肉が残る
#   案4：窓の切り始めを Y 38.3 にする（0.3 内側へ）。延びた部分はポケットBの中の空間を通るので、削れるのは薄い肉だけ
#   ポケットB・Flyの基板座は今のまま
#   使い方：python 'output/⑥USB窓_まっすぐ延長案.py' <ROOT> <出力png> <作業フォルダ>
import sys, math, pyvista as pv, matplotlib
from build123d import *
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Hiragino Sans GB'; plt.rcParams['axes.unicode_minus'] = False
ROOT, OUTPNG, TMP = sys.argv[1:4]
a = import_step(f'{ROOT}/output/ACUITY47_step5_assembly.step'); D = {c.label: c for c in a.children}
bot = D['Bottom_case']
WIN_W, WIN_H, WIN_R, USB_Z, Y0 = 9.34, 3.56, 1.45, -2.655, 38.3
pl = Plane(origin=(0, Y0, USB_Z), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
ext = extrude(pl * RectangleRounded(WIN_W, WIN_H, WIN_R), 39.6 - Y0)
bot4 = bot - ext
removed = bot.volume - bot4.volume
print('removed volume', round(removed, 5))
# 残る薄い肉の確認：窓の高さの断面で、窓の端 X±4.67 の横に材料があるか
for y in (38.56, 38.58, 38.595):
    for b, n in ((bot, '今'), (bot4, '案4')):
        p = Vector(4.6, y, USB_Z); print(n, 'point', (4.6, y), 'inside material', b.is_inside(p))
# Fly・USBプラグとの関係は変わらない（削るだけ）。他の部品との干渉は増えない
cut = Box(40, 22, 20).moved(Location((0, 38, USB_Z - 10)))
clip = Box(40, 22, 30).moved(Location((0, 38, -2)))
def mesh(shp, n):
    f = f'{TMP}/ext_{n}.stl'; export_stl(shp, f, tolerance=0.005, angular_tolerance=0.05); return pv.read(f)
M = dict(c1=mesh(bot & cut, 'c1'), c4=mesh(bot4 & cut, 'c4'), f1=mesh(bot & clip, 'f1'), f4=mesh(bot4 & clip, 'f4'))
def shot(m, cam):
    p = pv.Plotter(off_screen=True, window_size=(1000, 760)); p.set_background('white'); p.add_mesh(m, color='#e6b07a')
    p.camera.position, p.camera.focal_point, p.camera.up = cam; img = p.screenshot(None, return_img=True); p.close(); return img
CF = ((0, 26, 4.0), (0, 39.0, -2.6), (0, 0, 1))          # 手前から窓を正面に見る
CW = ((0, 18, 26), (0, 38.5, -3.5), (0, 0, 1))            # 断面を手前の上から
CZ = ((3.2, 35.0, 3.0), (4.6, 38.6, -2.9), (0, 0, 1))     # 右側の窓の端の拡大
rows = [('窓を手前から正面に見た図（窓の口の形）', CF, 'f'), ('窓の高さ z\'=-2.65 で切った断面', CW, 'c'), ('右側の窓の端の拡大（断面）', CZ, 'c')]
fig, axs = plt.subplots(3, 2, figsize=(20, 23))
for r, (t, cam, k) in enumerate(rows):
    for c, (key, name) in enumerate((('1', '今'), ('4', '案4：窓をケースに垂直にまっすぐ0.3内側へ延ばす'))):
        axs[r, c].imshow(shot(M[k + key], cam)); axs[r, c].axis('off'); axs[r, c].set_title(f'{name}\n{t}', loc='left', fontsize=12.5)
fig.suptitle('USBの窓をケースに垂直にまっすぐ延ばす案（ポケットB・Flyの基板座は変えない）', fontsize=14)
fig.tight_layout(rect=(0, 0, 1, 0.975)); fig.savefig(OUTPNG, dpi=80)
